import pytesseract, cv2, numpy as np, re

WHITELIST = '0123456789,'
raw = cv2.imread('/tmp/sc_preview_raw.png')
proc = cv2.imread('/tmp/sc_preview_proc.png', cv2.IMREAD_GRAYSCALE)
gray = cv2.cvtColor(raw, cv2.COLOR_BGR2GRAY)
hsv_full = cv2.cvtColor(raw, cv2.COLOR_BGR2HSV)

print(f"Raw image: {raw.shape}, proc image: {proc.shape}")
print("Expected: 15,480  (digits: 15480)")

# Test directly on the already-processed image (from preview button)
print("\n=== Test on sc_preview_proc.png (already processed by app) ===")
for psm in [6, 7, 8, 13, 11]:
    r = pytesseract.image_to_string(proc, config=f'--psm {psm} --oem 1 -c tessedit_char_whitelist={WHITELIST}').strip()
    d = re.sub(r'[^\d]', '', r)
    print(f"  psm={psm}: {repr(r):<22s} digits={d}")

# Test WITHOUT whitelist (let Tesseract read freely)  
print("\n=== Without whitelist (psm 7) ===")
r = pytesseract.image_to_string(proc, config='--psm 7 --oem 1').strip()
print(f"  psm7 free: {repr(r)}")
r = pytesseract.image_to_string(proc, config='--psm 6 --oem 1').strip()
print(f"  psm6 free: {repr(r)}")

# Crop out the pin icon — only keep the right 60% which has the number
print("\n=== Crop (right 60%): just the number area ===")
h_p, w_p = proc.shape
crop60 = proc[:, int(w_p * 0.35):]
cv2.imwrite('/tmp/test_crop60.png', crop60)
for psm in [6, 7, 8, 13]:
    r = pytesseract.image_to_string(crop60, config=f'--psm {psm} --oem 1 -c tessedit_char_whitelist={WHITELIST}').strip()
    d = re.sub(r'[^\d]', '', r)
    print(f"  psm={psm}: {repr(r):<22s} digits={d}")


print(f"Raw image: {raw.shape}, gray mean={gray.mean():.1f}")
print("Expected: 15,480  (digits: 15480)")
bright = gray > 100
print(f"Bright pixels (>100): {bright.sum()}")
if bright.sum() > 0:
    bgr_b = raw[bright]
    hsv_b = hsv_full[bright]
    print(f"BGR bright: B={bgr_b[:,0].min()}-{bgr_b[:,0].max()} G={bgr_b[:,1].min()}-{bgr_b[:,1].max()} R={bgr_b[:,2].min()}-{bgr_b[:,2].max()}")
    print(f"HSV bright: H={hsv_b[:,0].min()}-{hsv_b[:,0].max()} S={hsv_b[:,1].min()}-{hsv_b[:,1].max()} V={hsv_b[:,2].min()}-{hsv_b[:,2].max()}")
    sample_idx = np.argsort(gray[bright])[::-1][:6]
    for i in sample_idx:
        print(f"  BGR={bgr_b[i].tolist()} HSV={hsv_b[i].tolist()}")

def ocr(img, psm=7):
    t = cv2.copyMakeBorder(img, 20, 20, 20, 20, cv2.BORDER_CONSTANT, value=0)
    cfg = f'--psm {psm} --oem 1 -c tessedit_char_whitelist={WHITELIST}'
    r = pytesseract.image_to_string(t, config=cfg).strip()
    d = re.sub(r'[^\d]', '', r)
    return r, d

def upscale(g, h=400):
    s = h / max(g.shape[0], 1)
    nw = max(4, int(g.shape[1] * s))
    return cv2.resize(g, (nw, h), interpolation=cv2.INTER_LANCZOS4)

def sharpen(img):
    blur = cv2.GaussianBlur(img, (0, 0), 3)
    return cv2.addWeighted(img, 1.5, blur, -0.5, 0)

def thr_fixed(img, thr):
    _, t = cv2.threshold(img, thr, 255, cv2.THRESH_BINARY)
    if np.mean(t) > 127: t = cv2.bitwise_not(t)
    return t

def thr_otsu(img):
    tv, t = cv2.threshold(img, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
    if np.mean(t) > 127: t = cv2.bitwise_not(t)
    return t, int(tv)

# A: old pipeline
print("\nA (old): gray->upscale->sharpen->thr150->psm6")
img = sharpen(upscale(gray))
t = thr_fixed(img, 150)
print(f"  {ocr(t, 6)}")

# B: HSV yellow isolation
print("\nB: HSV yellow isolation->upscale->sharpen->otsu")
mask1 = cv2.inRange(hsv_full, (10, 60, 80), (40, 255, 255))
mask2 = cv2.inRange(hsv_full, (0, 60, 180), (15, 255, 255))
yellow_mask = cv2.bitwise_or(mask1, mask2)
print(f"  Yellow pixels: {yellow_mask.sum() // 255}")
val_ch = hsv_full[:,:,2]
text_only = cv2.bitwise_and(val_ch, val_ch, mask=yellow_mask)
up_b = sharpen(upscale(text_only, 400))
t_b, tv_b = thr_otsu(up_b)
print(f"  otsu={tv_b}, psm7: {ocr(t_b, 7)}, psm6: {ocr(t_b, 6)}")
cv2.imwrite('/tmp/test_hsv_mask.png', yellow_mask)
cv2.imwrite('/tmp/test_hsv_proc.png', t_b)

# C: saturation-boosted gray
print("\nC: saturation-boosted gray->upscale->sharpen->thr150")
hsv2 = hsv_full.copy().astype(np.float32)
hsv2[:,:,1] = np.clip(hsv2[:,:,1] * 2.5, 0, 255)
hsv2 = hsv2.astype(np.uint8)
gray_b = cv2.cvtColor(cv2.cvtColor(hsv2, cv2.COLOR_HSV2BGR), cv2.COLOR_BGR2GRAY)
img_c = sharpen(upscale(gray_b, 400))
t_c = thr_fixed(img_c, 150)
print(f"  psm7: {ocr(t_c, 7)}, psm6: {ocr(t_c, 6)}")

# E: wider HSV range based on actual pixel stats
print("\nE: wide HSV range isolation (H 15-50, S>30, V>80)")
wm = cv2.inRange(hsv_full, (15, 30, 80), (50, 255, 255))
print(f"  Wide-mask pixels: {wm.sum()//255}")
text_e = cv2.bitwise_and(hsv_full[:,:,2], hsv_full[:,:,2], mask=wm)
up_e = sharpen(upscale(text_e, 400))
t_e, tv_e = thr_otsu(up_e)
print(f"  otsu={tv_e}, psm7: {ocr(t_e, 7)}, psm6: {ocr(t_e, 6)}")
cv2.imwrite('/tmp/test_wide_mask.png', wm)
cv2.imwrite('/tmp/test_wide_proc.png', t_e)

# D: multi-threshold vote
print("\nD: multi-threshold vote (thr 130..170, psm7)")
base = sharpen(upscale(gray))
votes = {}
for thr in [130, 140, 150, 160, 170]:
    r, d = ocr(thr_fixed(base, thr), 7)
    print(f"  thr={thr}: raw={repr(r):<18s} digits={d}")
    if 4 <= len(d) <= 6:
        votes[d] = votes.get(d, 0) + 1
print(f"  winner: {max(votes, key=votes.get) if votes else 'none'}  votes={votes}")
