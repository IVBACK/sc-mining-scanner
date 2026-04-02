import json, cv2, numpy as np, re, sys
sys.path.insert(0, "/home/daijin/Desktop/SCMining")

cfg = json.load(open("/home/daijin/Desktop/SCMining/config.json"))
r = cfg.get("scan_region")
print("Region:", r)

import mss
with mss.mss() as sct:
    mon = sct.monitors[1]
    sw, sh = mon["width"], mon["height"]
print(f"Screen via mss: {sw}x{sh}")

x = int(sw * r["x_pct"])
y = int(sh * r["y_pct"])
w = max(8, int(sw * r["w_pct"]))
h = max(8, int(sh * r["h_pct"]))
print(f"Pixel coords: x={x} y={y} w={w} h={h}")

from sc_mining.scanner._grab import active_backend, grab_region_bgr
print(f"Active backend: {active_backend()}")

img = grab_region_bgr(x, y, w, h)
if img is None:
    print("ERROR: grab_region_bgr returned None")
    sys.exit(1)

cv2.imwrite("/tmp/sc_raw.png", img)
print(f"Raw: /tmp/sc_raw.png  shape={img.shape}")

gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
target_h = 80
scale = target_h / max(gray.shape[0], 1)
new_w = max(4, int(gray.shape[1] * scale))
gray = cv2.resize(gray, (new_w, target_h), interpolation=cv2.INTER_CUBIC)
_, gray = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
if np.mean(gray) > 127:
    gray = cv2.bitwise_not(gray)
gray = cv2.copyMakeBorder(gray, 10, 10, 10, 10, cv2.BORDER_CONSTANT, value=0)
cv2.imwrite("/tmp/sc_processed.png", gray)
print(f"Processed: /tmp/sc_processed.png")

import ddddocr
ocr = ddddocr.DdddOcr(det=False, show_ad=False)
_, buf = cv2.imencode(".png", gray)
raw_text = ocr.classification(buf.tobytes())
digits = re.sub(r"[^\d]", "", raw_text)
print(f"OCR raw output: '{raw_text}'")
print(f"Digits only:    '{digits}'")
if digits:
    print(f"Value: {int(digits)}  (valid range: 3000-26000)")
print("Done. Open /tmp/sc_raw.png and /tmp/sc_processed.png to see what was captured.")
