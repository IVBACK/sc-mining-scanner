"""
Background scan-signal reader.

Captures a user-defined screen region every POLL_INTERVAL seconds, runs OCR,
and fires on_value(digits) when the same value has been read STABLE_NEEDED times
in a row.

Coordinates are stored as percentages of the monitor, so the reader works at
any game resolution and on both Windows and Linux.

Dependencies (all pure-Python / ONNX, no system binary required):
    pip install mss opencv-python ddddocr
"""

import re
import threading
import time
from collections import deque
from typing import Callable, Optional

try:
    import cv2
    import numpy as np
    import pytesseract
    from sc_mining.scanner._grab import active_backend, grab_region_bgr

    # Windows: auto-detect Tesseract binary in default install location
    import sys, os
    if sys.platform == "win32":
        _WIN_TESS = r"C:\Program Files\Tesseract-OCR\tesseract.exe"
        if os.path.exists(_WIN_TESS):
            pytesseract.pytesseract.tesseract_cmd = _WIN_TESS

    _DEPS_AVAILABLE = True
except ImportError:
    _DEPS_AVAILABLE = False

# Tesseract config: sparse text mode finds digits regardless of pin icon / layout
_TESS_CFG = "--psm 11 --oem 1 -c tessedit_char_whitelist=0123456789,"

# Minimum sleep between polls.
# spectacle already takes ~200-400 ms per call (subprocess + full-screen grab),
# so no extra wait is needed — keeping a tiny floor avoids a busy-spin.
_POLL_BY_BACKEND = {
    "mss":       0.15,
    "grim":      0.15,
    "spectacle": 0.05,   # spectacle itself throttles; no need to sleep extra
    "none":      1.00,
}

# Fallback range used when no rock list is provided
_MIN_SIGNAL_DEFAULT = 3_000
_MAX_SIGNAL_DEFAULT = 26_000


def deps_available() -> bool:
    return _DEPS_AVAILABLE


class AutoReader:
    """
    Polls a screen region and fires a callback when a stable scan signal is read.

    Parameters
    ----------
    region_pct : dict
        Keys: x_pct, y_pct, w_pct, h_pct  (0.0–1.0, relative to monitor)
              monitor  (int, 1-based mss monitor index, default 1)
    on_value : Callable[[str], None]
        Called from the background thread with the stable digit string.
        Use root.after(0, ...) on the receiving side to update the UI safely.
    """

    POLL_INTERVAL  = 0.15   # seconds between screen grabs
    STABLE_NEEDED  = 2      # identical consecutive readings needed
    RESET_AFTER    = 12     # unstable polls before last_fired is cleared

    def __init__(self, region_pct: dict, on_value: Callable[[str], None],
                 rocks: list | None = None,
                 on_status: Callable[[str], None] | None = None,
                 on_nothing: Callable[[], None] | None = None) -> None:
        if not _DEPS_AVAILABLE:
            raise ImportError(
                "Auto-reader dependencies missing. "
                "Run:  pip install mss opencv-python ddddocr"
            )
        self._region_pct   = region_pct
        self._on_value     = on_value
        # Build valid range dynamically from rock data so it stays in sync
        # with star_citizen_mining_rocks.txt automatically.
        if rocks:
            all_vals = [v for r in rocks for v in r["vals"]]
            margin = 200
            self._min_signal = max(0, min(all_vals) - margin)
            self._max_signal = max(all_vals) + margin
        else:
            self._min_signal = _MIN_SIGNAL_DEFAULT
            self._max_signal = _MAX_SIGNAL_DEFAULT
        self._running      = False
        self._thread: Optional[threading.Thread] = None
        self._buffer: deque[str] = deque(maxlen=5)
        self._last_fired: Optional[str] = None
        self._unstable_streak = 0
        self._poll_interval    = _POLL_BY_BACKEND.get(active_backend(), 0.80)
        self._on_status        = on_status   # optional: fn(str) to push live status
        self._on_nothing       = on_nothing  # optional: fn() called when reading goes blank

    # ── Lifecycle ─────────────────────────────────────────────────────────────

    def start(self) -> None:
        if self._running:
            return
        self._running = True
        self._buffer.clear()
        self._last_fired = None
        self._unstable_streak = 0
        self._thread = threading.Thread(target=self._loop, daemon=True)
        self._thread.start()

    def stop(self) -> None:
        self._running = False

    def update_region(self, region_pct: dict) -> None:
        """Hot-swap the capture region without stopping the reader."""
        self._region_pct = region_pct
        self._buffer.clear()
        self._last_fired = None

    @property
    def is_running(self) -> bool:
        return self._running

    # ── Main loop ─────────────────────────────────────────────────────────────

    def _loop(self) -> None:
        while self._running:
            try:
                value, raw_text = self._capture_and_read()
                if value:
                    self._buffer.append(value)
                    self._unstable_streak = 0
                    if self._on_status:
                        self._on_status(f"● Reading: {value}  (buffer {len(self._buffer)}/{self.STABLE_NEEDED})")
                    self._check_stable()
                else:
                    self._unstable_streak += 1
                    if self._on_status:
                        if raw_text:
                            self._on_status(f"● OCR: '{raw_text}' → out of range ({self._min_signal}–{self._max_signal})")
                        else:
                            self._on_status("● Monitoring… (OCR read nothing)")
                    if self._unstable_streak >= self.RESET_AFTER:
                        self._last_fired = None
                        self._unstable_streak = 0
                        self._buffer.clear()
                        if self._on_nothing:
                            self._on_nothing()
            except Exception as exc:
                if self._on_status:
                    self._on_status(f"⚠ Capture error: {exc}")
            time.sleep(self._poll_interval)

    def _check_stable(self) -> None:
        if len(self._buffer) < self.STABLE_NEEDED:
            return
        counts: dict[str, int] = {}
        for v in self._buffer:
            counts[v] = counts.get(v, 0) + 1
        best = max(counts, key=counts.get)
        if counts[best] >= self.STABLE_NEEDED and best != self._last_fired:
            self._last_fired = best
            self._on_value(best)

    # ── Capture + OCR ─────────────────────────────────────────────────────────

    def _capture_and_read(self) -> tuple[Optional[str], str]:
        """Returns (valid_digits_or_None, raw_ocr_text)."""
        # Use saved screen dimensions if available (set during region selection),
        # otherwise fall back to mss monitor size. This ensures coords are
        # consistent with the backend that was used to select the region.
        sw = int(self._region_pct.get("screen_w", 0))
        sh = int(self._region_pct.get("screen_h", 0))

        if sw < 1 or sh < 1:
            try:
                import mss as _mss
                with _mss.mss() as sct:
                    mon = sct.monitors[max(1, int(self._region_pct.get("monitor", 1)))]
                    sw, sh = mon["width"], mon["height"]
            except Exception:
                sw, sh = 1920, 1080

        x = int(sw * self._region_pct["x_pct"])
        y = int(sh * self._region_pct["y_pct"])
        w = max(8, int(sw * self._region_pct["w_pct"]))
        h = max(8, int(sh * self._region_pct["h_pct"]))

        raw = grab_region_bgr(x, y, w, h)
        if raw is None:
            return None, ""

        # BGR → grayscale
        img = cv2.cvtColor(raw, cv2.COLOR_BGR2GRAY)

        # Upscale to 400px tall for reliable Tesseract reading
        target_h = 400
        scale    = target_h / max(img.shape[0], 1)
        new_w    = max(4, int(img.shape[1] * scale))
        img = cv2.resize(img, (new_w, target_h), interpolation=cv2.INTER_LANCZOS4)

        # Unsharp mask — recover sharpness lost during upscale
        blur = cv2.GaussianBlur(img, (0, 0), 3)
        img = cv2.addWeighted(img, 1.5, blur, -0.5, 0)

        # Threshold — fixed 150 tuned for SC HUD (amber/white text on dark space bg).
        # OTSU fails on small regions where background pixels dominate the histogram.
        _, img = cv2.threshold(img, 150, 255, cv2.THRESH_BINARY)
        if np.mean(img) > 127:
            img = cv2.bitwise_not(img)

        img = cv2.copyMakeBorder(img, 20, 20, 20, 20,
                                 cv2.BORDER_CONSTANT, value=0)

        raw_text = pytesseract.image_to_string(
            img, config=_TESS_CFG
        ).strip()

        # All digit characters from OCR output (strips icon noise)
        digits_all = re.sub(r"[^\d]", "", raw_text)
        if not digits_all:
            return None, raw_text

        # Scan all 4-5 digit substrings — handles OCR prefix/suffix noise
        # e.g. "715480" → finds "15480" even if icon read as "7"
        for length in (5, 4):
            for i in range(len(digits_all) - length + 1):
                chunk = digits_all[i:i + length]
                val = int(chunk)
                if self._min_signal <= val <= self._max_signal:
                    return chunk, raw_text
        return None, raw_text
