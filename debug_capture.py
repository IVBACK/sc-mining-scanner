import json, cv2, numpy as np, re, sys, traceback

out = []
try:
    cfg = json.load(open('/home/daijin/Desktop/SCMining/config.json'))
    r = cfg['scan_region']
    out.append(f"region: {r}")

    import mss
    with mss.mss() as sct:
        mon = sct.monitors[1]
        sw, sh = mon['width'], mon['height']
    out.append(f"mss monitor: {sw}x{sh}")

    x = int(sw * r['x_pct'])
    y = int(sh * r['y_pct'])
    w = max(8, int(sw * r['w_pct']))
    h = max(8, int(sh * r['h_pct']))
    out.append(f"pixels: x={x} y={y} w={w} h={h}")

    sys.path.insert(0, '/home/daijin/Desktop/SCMining')
    from sc_mining.scanner._grab import grab_region_bgr, active_backend
    backend = active_backend()
    out.append(f"backend: {backend}")

    img = grab_region_bgr(x, y, w, h)
    if img is None:
        out.append("ERROR: grab_region_bgr returned None")
    else:
        cv2.imwrite('/tmp/sc_cap_raw.png', img)
        out.append(f"raw saved: /tmp/sc_cap_raw.png  shape={img.shape}")

        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        target_h = 80
        scale = target_h / max(gray.shape[0], 1)
        new_w = max(4, int(gray.shape[1] * scale))
        gray2 = cv2.resize(gray, (new_w, target_h), interpolation=cv2.INTER_CUBIC)
        _, gray2 = cv2.threshold(gray2, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
        if np.mean(gray2) > 127:
            gray2 = cv2.bitwise_not(gray2)
        gray2 = cv2.copyMakeBorder(gray2, 10, 10, 10, 10, cv2.BORDER_CONSTANT, value=0)
        cv2.imwrite('/tmp/sc_cap_proc.png', gray2)
        out.append(f"processed saved: /tmp/sc_cap_proc.png")

        import ddddocr
        ocr = ddddocr.DdddOcr(det=False, show_ad=False)
        _, buf = cv2.imencode('.png', gray2)
        raw_text = ocr.classification(buf.tobytes())
        digits = re.sub(r'[^\d]', '', raw_text)
        out.append(f"OCR raw: '{raw_text}'  digits: '{digits}'")
        if digits:
            out.append(f"Value: {int(digits)}  (range 3000-26000)")

except Exception as e:
    out.append(f"EXCEPTION: {traceback.format_exc()}")

with open('/tmp/sc_debug.txt', 'w') as f:
    f.write('\n'.join(out) + '\n')
print('\n'.join(out))
