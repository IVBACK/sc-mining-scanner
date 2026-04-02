"""
Multi-backend screen capture utility.

Priority (fastest → most compatible):
  1. mss        — X11 / XWayland  (instant)
  2. grim       — Wayland wlroots  (instant, pipe)
  3. spectacle  — KDE Wayland      (~300 ms, subprocess)

Use active_backend() to detect which one works at runtime.
"""

import io
import os
import subprocess
import tempfile
from typing import Optional

try:
    import cv2
    import mss
    import numpy as np
    from PIL import Image
    _DEPS = True
except ImportError:
    _DEPS = False

_cached_backend: Optional[str] = None   # set after first successful probe


# ── Public API ────────────────────────────────────────────────────────────────

def active_backend() -> str:
    """
    Probe and return the name of the first working backend:
    'mss', 'grim', 'spectacle', or 'none'.
    Result is cached after the first call.
    """
    global _cached_backend
    if _cached_backend is not None:
        return _cached_backend
    _cached_backend = _probe()
    return _cached_backend


def grab_fullscreen() -> tuple:
    """
    Capture the primary monitor.
    Returns (PIL.Image, screen_width, screen_height).
    Raises RuntimeError if all backends fail.
    """
    backend = active_backend()
    if backend == "mss":
        return _fullscreen_mss()
    if backend == "grim":
        return _fullscreen_grim()
    if backend == "spectacle":
        return _fullscreen_spectacle()
    raise RuntimeError(_no_backend_message())


def grab_region_bgr(x: int, y: int, w: int, h: int) -> Optional["np.ndarray"]:
    """
    Capture a screen region.
    Returns numpy BGR array or None on failure.
    """
    backend = active_backend()
    try:
        if backend == "mss":
            return _region_mss(x, y, w, h)
        if backend == "grim":
            return _region_grim(x, y, w, h)
        if backend == "spectacle":
            return _region_spectacle(x, y, w, h)
    except Exception:
        pass
    return None


def no_backend_message() -> str:
    return _no_backend_message()


# ── Backend probing ───────────────────────────────────────────────────────────

def _probe() -> str:
    # 1. mss — try a tiny 4×4 grab
    try:
        with mss.mss() as sct:
            sct.grab({"left": 0, "top": 0, "width": 4, "height": 4})
        return "mss"
    except Exception:
        pass

    # 2. grim — Wayland wlroots (sway, river, …)
    try:
        r = subprocess.run(
            ["grim", "-t", "png", "-"],
            capture_output=True, timeout=3,
        )
        if r.returncode == 0 and len(r.stdout) > 8:
            return "grim"
    except (FileNotFoundError, subprocess.TimeoutExpired):
        pass

    # 3. spectacle — KDE Wayland
    try:
        tmp = tempfile.mktemp(suffix=".png")
        r = subprocess.run(
            ["spectacle", "-b", "-f", "-n", "-o", tmp],
            capture_output=True, timeout=5,
        )
        if r.returncode == 0 and os.path.exists(tmp):
            os.unlink(tmp)
            return "spectacle"
    except (FileNotFoundError, subprocess.TimeoutExpired):
        pass

    return "none"


# ── mss ───────────────────────────────────────────────────────────────────────

def _fullscreen_mss():
    with mss.mss() as sct:
        mon = sct.monitors[1]
        shot = sct.grab(mon)
        img = np.array(shot)[:, :, :3]
        pil = Image.fromarray(cv2.cvtColor(img, cv2.COLOR_BGR2RGB))
        return pil, mon["width"], mon["height"]


def _region_mss(x, y, w, h):
    with mss.mss() as sct:
        shot = sct.grab({"left": x, "top": y, "width": w, "height": h})
        img = np.array(shot)[:, :, :3]
        return img   # BGR already from mss


# ── grim ──────────────────────────────────────────────────────────────────────

def _fullscreen_grim():
    r = subprocess.run(
        ["grim", "-t", "png", "-"],
        capture_output=True, timeout=3,
    )
    if r.returncode != 0:
        raise RuntimeError("grim failed")
    pil = Image.open(io.BytesIO(r.stdout))
    return pil, pil.width, pil.height


def _region_grim(x, y, w, h):
    r = subprocess.run(
        ["grim", "-g", f"{x},{y} {w}x{h}", "-t", "png", "-"],
        capture_output=True, timeout=3,
    )
    if r.returncode != 0:
        raise RuntimeError("grim region failed")
    pil = Image.open(io.BytesIO(r.stdout))
    return cv2.cvtColor(np.array(pil), cv2.COLOR_RGB2BGR)


# ── spectacle ─────────────────────────────────────────────────────────────────

def _fullscreen_spectacle():
    tmp = tempfile.mktemp(suffix=".png")
    r = subprocess.run(
        ["spectacle", "-b", "-f", "-n", "-o", tmp],
        capture_output=True, timeout=6,
    )
    if r.returncode != 0 or not os.path.exists(tmp):
        raise RuntimeError("spectacle failed")
    try:
        pil = Image.open(tmp).copy()
    finally:
        try:
            os.unlink(tmp)
        except OSError:
            pass
    return pil, pil.width, pil.height


def _region_spectacle(x, y, w, h):
    """Full screen grab then crop — spectacle has no CLI region arg."""
    pil, _, _ = _fullscreen_spectacle()
    crop = pil.crop((x, y, x + w, y + h))
    return cv2.cvtColor(np.array(crop), cv2.COLOR_RGB2BGR)


# ── Error message ─────────────────────────────────────────────────────────────

def _no_backend_message() -> str:
    return (
        "No screen capture backend found.\n\n"
        "• X11:          pip install mss  (already installed)\n"
        "• Wayland (wlroots / Sway):  install grim\n"
        "• KDE Wayland:  install spectacle  (sudo pacman -S spectacle)\n\n"
        "Or run the app under XWayland:\n"
        "  DISPLAY=:0 .venv/bin/python main.py"
    )
