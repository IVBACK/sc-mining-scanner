"""
Full-screen region selector.

Captures a screenshot (multi-backend: mss → grim → spectacle), shows it in a
fullscreen overlay window, then lets the user drag-select the scan signal rectangle.

Returns a region_pct dict (coordinates as fractions of the monitor) or None.
Works on X11, Wayland (wlroots/grim), and KDE Wayland (spectacle).
"""

import tkinter as tk
from tkinter import messagebox
from typing import Optional

try:
    from PIL import ImageTk
    from sc_mining.scanner._grab import active_backend, grab_fullscreen, no_backend_message
    _DEPS_AVAILABLE = True
except ImportError:
    _DEPS_AVAILABLE = False


class RegionSelector:
    """
    Opens a fullscreen drag-select overlay (screenshot as background).

    Usage::

        region = RegionSelector(root).select()
        # region = {"x_pct": …, "y_pct": …, "w_pct": …, "h_pct": …, "monitor": 1}
        # or None if the user cancelled.
    """

    def __init__(self, parent: tk.Misc) -> None:
        if not _DEPS_AVAILABLE:
            raise ImportError(
                "Region selector dependencies missing. "
                "Run:  pip install mss opencv-python Pillow"
            )
        self._parent = parent
        self._result: Optional[dict] = None

    def select(self) -> Optional[dict]:
        """Block until the user finishes selecting. Returns region_pct or None."""
        backend = active_backend()
        if backend == "none":
            messagebox.showerror("No screen capture backend", no_backend_message())
            return None

        try:
            pil_img, sw, sh = grab_fullscreen()
        except Exception as exc:
            messagebox.showerror("Screen capture failed", str(exc))
            return None

        win = tk.Toplevel(self._parent)
        win.overrideredirect(True)          # no window decorations
        win.attributes("-topmost", True)
        win.geometry(f"{sw}x{sh}+0+0")

        canvas = tk.Canvas(win, bg="black", highlightthickness=0,
                           cursor="crosshair")
        canvas.pack(fill=tk.BOTH, expand=True)

        # Screenshot as background
        tk_img = ImageTk.PhotoImage(pil_img)
        canvas.create_image(0, 0, anchor=tk.NW, image=tk_img)
        canvas.tk_img = tk_img  # prevent garbage collection

        # Semi-transparent dark overlay (stipple simulates 50% alpha)
        canvas.create_rectangle(0, 0, sw, sh,
                                 fill="black", stipple="gray50", outline="")

        # Instructions
        canvas.create_text(
            sw // 2, sh // 2 - 20,
            text="Drag to select the scan signal area",
            fill="white", font=("Courier", 18, "bold"),
        )
        canvas.create_text(
            sw // 2, sh // 2 + 16,
            text="Press Esc to cancel",
            fill="#aaaaaa", font=("Courier", 13),
        )

        _start: list[Optional[tuple[int, int]]] = [None]
        _rect_id: list[Optional[int]]           = [None]
        self._result = None

        def on_press(e: tk.Event) -> None:
            _start[0] = (e.x, e.y)
            if _rect_id[0] is not None:
                canvas.delete(_rect_id[0])
                _rect_id[0] = None

        def on_drag(e: tk.Event) -> None:
            if _start[0] is None:
                return
            if _rect_id[0] is not None:
                canvas.delete(_rect_id[0])
            _rect_id[0] = canvas.create_rectangle(
                _start[0][0], _start[0][1], e.x, e.y,
                outline="#e8a020", width=2, fill="",
            )

        def on_release(e: tk.Event) -> None:
            if _start[0] is None:
                return
            x1, y1 = _start[0]
            x2, y2 = e.x, e.y
            win.destroy()
            # Ignore tiny accidental clicks
            if abs(x2 - x1) < 10 or abs(y2 - y1) < 10:
                return
            lx, rx = sorted([x1, x2])
            ty, by = sorted([y1, y2])
            self._result = {
                "x_pct":   lx / sw,
                "y_pct":   ty / sh,
                "w_pct":   (rx - lx) / sw,
                "h_pct":   (by - ty) / sh,
                "monitor": 1,
                # Store exact dimensions so auto_reader uses the same reference
                "screen_w": sw,
                "screen_h": sh,
            }

        def on_cancel(e: Optional[tk.Event] = None) -> None:
            win.destroy()
            self._result = None

        canvas.bind("<ButtonPress-1>",   on_press)
        canvas.bind("<B1-Motion>",       on_drag)
        canvas.bind("<ButtonRelease-1>", on_release)
        win.bind("<Escape>",             on_cancel)

        self._parent.wait_window(win)
        return self._result
