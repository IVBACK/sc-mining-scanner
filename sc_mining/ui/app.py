"""Main application window."""

import threading
import tkinter as tk
from tkinter import messagebox, ttk

from sc_mining.ui import theme as T
from sc_mining.ui.panels.header import HeaderPanel
from sc_mining.ui.panels.input_panel import InputPanel
from sc_mining.ui.panels.result_card import ResultCard
from sc_mining.ui.panels.companion_panel import CompanionPanel
from sc_mining.ui.panels.equipment_panel import EquipmentPanel
from sc_mining.data.loader import load_rocks
from sc_mining.core.search import find_best
from sc_mining.api import uex
from sc_mining import config as cfg
from sc_mining.scanner import auto_reader as ar
from sc_mining.scanner._grab import active_backend as _grab_backend, no_backend_message as _grab_msg


class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self._config = cfg.load()
        self._rocks  = load_rocks()
        self._auto_reader: ar.AutoReader | None = None

        self.title("SC Mining Scanner")
        self.geometry("900x660")
        self.minsize(760, 560)
        self.configure(bg=T.BG)
        self._apply_topmost(self._config.get("always_on_top", False))

        self._build_ui()
        self.protocol("WM_DELETE_WINDOW", self._on_close)

    # ── Layout ────────────────────────────────────────────────────────────────

    def _build_ui(self):
        # Header
        self._header = HeaderPanel(
            self,
            on_topmost_change=self._on_topmost_toggle,
            initial_topmost=self._config.get("always_on_top", False),
            pady=T.PAD_V,
        )
        self._header.pack(fill=tk.X, padx=T.PAD_H, pady=(T.PAD_V, 0))

        # Notebook — two tabs
        style = ttk.Style(self)
        style.theme_use("default")
        style.configure("SC.TNotebook", background=T.BG, borderwidth=0)
        style.configure("SC.TNotebook.Tab",
                        background=T.BG2, foreground=T.GRAY,
                        font=T.FONT_MONO_SM, padding=(12, 6))
        style.map("SC.TNotebook.Tab",
                  background=[("selected", T.BG3)],
                  foreground=[("selected", T.ORANGE)])

        nb = ttk.Notebook(self, style="SC.TNotebook")
        nb.pack(fill=tk.BOTH, expand=True, padx=T.PAD_H, pady=T.PAD_V)

        # ── Tab 1: Scanner ────────────────────────────────────────────────────
        tab1 = tk.Frame(nb, bg=T.BG)
        nb.add(tab1, text="  Scanner  ")

        self._input_panel = InputPanel(
            tab1,
            on_scan=self._do_scan,
            on_auto_toggle=self._on_auto_toggle,
            on_set_region=self._on_set_region,
            on_preview=self._on_preview,
        )
        self._input_panel.pack(fill=tk.X, pady=(0, T.PAD_V))

        self._result_card = ResultCard(tab1)
        self._result_card.pack(fill=tk.X, pady=(0, T.PAD_V))

        self._companion_panel = CompanionPanel(tab1)
        self._companion_panel.pack(fill=tk.X)

        status_frame = tk.Frame(tab1, bg=T.BG)
        status_frame.pack(fill=tk.X, pady=(T.PAD_V, 0))
        self._status_lbl = tk.Label(
            status_frame,
            text=f"{len(self._rocks)} minerals loaded.  "
                 f"UEX API: {'enabled' if self._config.get('uex_api_token') else 'disabled (no token)'}",
            font=T.FONT_MONO_SM,
            fg=T.GRAY,
            bg=T.BG,
        )
        self._status_lbl.pack()

        # ── Tab 2: Equipment (hidden) ─────────────────────────────────────────
        tab2 = tk.Frame(nb, bg=T.BG)
        # nb.add(tab2, text="  Equipment  ")  # hidden for now

        self._equipment_panel = EquipmentPanel(tab2)
        self._equipment_panel.pack(fill=tk.BOTH, expand=True, padx=T.PAD_H, pady=T.PAD_V)

    # ── Callbacks ─────────────────────────────────────────────────────────────

    def _do_scan(self, raw: str) -> None:
        if not raw:
            self._result_card.set_error("Enter a signal value.")
            return

        result = find_best(raw, self._rocks)
        if result is None:
            self._result_card.set_error(f"Could not parse '{raw}'.")
            return

        # Show result immediately; fetch price in background
        self._result_card.update_match(result, price=None)

        # Auto-detect asteroid type from mineral name
        self._companion_panel.set_mineral(result["name"])

        token = self._config.get("uex_api_token", "")
        if token:
            threading.Thread(
                target=self._fetch_price_async,
                args=(result, token),
                daemon=True,
            ).start()

    def _fetch_price_async(self, result: dict, token: str) -> None:
        price = uex.get_price(result["name"], token)
        # Update UI from main thread
        self.after(0, self._result_card.update_match, result, price)

    def _on_topmost_toggle(self, value: bool) -> None:
        self._apply_topmost(value)
        self._config["always_on_top"] = value
        cfg.save(self._config)

    def _apply_topmost(self, value: bool) -> None:
        self.wm_attributes("-topmost", value)

    # ── Auto-read ─────────────────────────────────────────────────────────────

    def _on_set_region(self) -> None:
        """Open fullscreen region selector; saves region to config on success."""
        if not ar.deps_available() or _grab_backend() == "none":
            messagebox.showerror(
                "Screen capture unavailable",
                _grab_msg(),
            )
            return

        from sc_mining.scanner.region_selector import RegionSelector
        # Stop the reader temporarily so it doesn't interfere with the overlay
        was_running = self._auto_reader is not None and self._auto_reader.is_running
        if was_running:
            self._auto_reader.stop()

        region = RegionSelector(self).select()

        if region:
            self._config["scan_region"] = region
            cfg.save(self._config)
            self._input_panel.set_status(
                f"Region saved  ({region['w_pct']*100:.1f}% × {region['h_pct']*100:.1f}%)",
                color=T.GREEN,
            )
            if self._auto_reader:
                self._auto_reader.update_region(region)
        else:
            self._input_panel.set_status("Region selection cancelled.", color=T.GRAY)

        if was_running:
            self._auto_reader.start()

    def _on_auto_toggle(self, activate: bool) -> None:
        """Start or stop the AutoReader."""
        if activate:
            if not ar.deps_available() or _grab_backend() == "none":
                messagebox.showerror(
                    "Screen capture unavailable",
                    _grab_msg(),
                )
                self._input_panel.set_auto_state(False)
                return

            region = self._config.get("scan_region")
            if not region:
                self._input_panel.set_auto_state(False, region_set=False)
                return

            if self._auto_reader is None:
                self._auto_reader = ar.AutoReader(
                    region_pct=region,
                    on_value=self._on_auto_signal,
                    rocks=self._rocks,
                    on_status=self._on_auto_status,
                    on_nothing=self._on_auto_nothing,
                )
            else:
                self._auto_reader.update_region(region)

            self._auto_reader.start()
            self._input_panel.set_auto_state(True)
        else:
            if self._auto_reader:
                self._auto_reader.stop()
            self._input_panel.set_auto_state(False)

    def _on_auto_signal(self, value: str) -> None:
        """Called from AutoReader background thread — bridge to main thread."""
        self.after(0, self._handle_auto_signal, value)

    def _on_auto_nothing(self) -> None:
        """Called when OCR reads nothing for RESET_AFTER polls — clear SIG field."""
        self.after(0, self._input_panel.clear_value)

    def _on_auto_status(self, text: str) -> None:
        """Live status updates from the reader thread — bridge to main thread."""
        self.after(0, self._input_panel.set_status, text)

    def _handle_auto_signal(self, value: str) -> None:
        self._input_panel.set_value(value)
        self._input_panel.set_status(f"● Auto read: {value}", color=T.GREEN)
        self._do_scan(value)

    def _on_close(self) -> None:
        if self._auto_reader:
            self._auto_reader.stop()
        self.destroy()

    def _on_preview(self) -> None:
        """Capture region once, save images to /tmp, show OCR result in status."""
        region = self._config.get("scan_region")
        if not region:
            self._input_panel.set_status("No region set — click SELECT REGION first.", T.GRAY)
            return

        import re, cv2, numpy as np
        from sc_mining.scanner._grab import grab_region_bgr

        sw = int(region.get("screen_w", 0)) or 1920
        sh = int(region.get("screen_h", 0)) or 1080
        x = int(sw * region["x_pct"])
        y = int(sh * region["y_pct"])
        w = max(8, int(sw * region["w_pct"]))
        h = max(8, int(sh * region["h_pct"]))

        self._input_panel.set_status(f"Capturing {w}×{h}px…", T.GRAY)
        self.update()

        img = grab_region_bgr(x, y, w, h)
        if img is None:
            self._input_panel.set_status("Preview failed: capture returned None.", T.RED)
            return

        cv2.imwrite("/tmp/sc_preview_raw.png", img)

        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        scale = 400 / max(gray.shape[0], 1)
        new_w = max(4, int(gray.shape[1] * scale))
        gray = cv2.resize(gray, (new_w, 400), interpolation=cv2.INTER_LANCZOS4)
        blur = cv2.GaussianBlur(gray, (0, 0), 3)
        gray = cv2.addWeighted(gray, 1.5, blur, -0.5, 0)
        _, gray = cv2.threshold(gray, 150, 255, cv2.THRESH_BINARY)
        if np.mean(gray) > 127:
            gray = cv2.bitwise_not(gray)
        gray = cv2.copyMakeBorder(gray, 20, 20, 20, 20, cv2.BORDER_CONSTANT, value=0)
        cv2.imwrite("/tmp/sc_preview_proc.png", gray)

        try:
            import pytesseract
            raw_text = pytesseract.image_to_string(
                gray, config="--psm 11 --oem 1 -c tessedit_char_whitelist=0123456789,"
            ).strip()
            digits_all = re.sub(r"[^\d]", "", raw_text)
            digits = ""
            for length in (5, 4):
                for i in range(len(digits_all) - length + 1):
                    chunk = digits_all[i:i + length]
                    if 3000 <= int(chunk) <= 26000:
                        digits = chunk
                        break
                if digits:
                    break
        except Exception as e:
            raw_text, digits = str(e), ""

        msg = f"Preview {w}×{h}px | OCR raw: '{raw_text}' → {digits or 'not found'}"
        color = T.GREEN if digits else T.YELLOW
        self._input_panel.set_status(msg, color)

        import subprocess, sys
        try:
            if sys.platform == "linux":
                subprocess.Popen(["xdg-open", "/tmp/sc_preview_proc.png"])
        except Exception:
            pass
