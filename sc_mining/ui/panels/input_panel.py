import tkinter as tk
from sc_mining.ui import theme as T


class InputPanel(tk.Frame):
    """Scan signal entry + Scan button + Auto-read toggle."""

    def __init__(self, parent, on_scan, on_auto_toggle=None, on_set_region=None,
                 on_preview=None, **kw):
        super().__init__(parent, bg=T.BG2, pady=T.PAD_V, **kw)
        self._on_scan         = on_scan
        self._on_auto_toggle  = on_auto_toggle
        self._on_set_region   = on_set_region
        self._on_preview      = on_preview
        self._auto_active     = False

        row = tk.Frame(self, bg=T.BG2)
        row.pack(pady=(T.PAD_V, 0))

        tk.Label(
            row,
            text="SIG:",
            font=T.FONT_MONO_LABEL,
            fg=T.GOLD,
            bg=T.BG2,
        ).pack(side=tk.LEFT, padx=(T.PAD_H, T.PAD))

        self._entry_var = tk.StringVar()
        entry = tk.Entry(
            row,
            textvariable=self._entry_var,
            font=T.FONT_MONO_XL,
            fg=T.WHITE,
            bg=T.BG3,
            insertbackground=T.ORANGE,
            relief=tk.FLAT,
            width=10,
            justify=tk.CENTER,
        )
        entry.pack(side=tk.LEFT)
        entry.bind("<Return>", lambda _: self._fire())
        entry.focus_set()

        tk.Button(
            row,
            text="SCAN ▶",
            font=T.FONT_MONO_BOLD,
            fg=T.BG,
            bg=T.ORANGE,
            activebackground=T.GOLD,
            relief=tk.FLAT,
            padx=14,
            pady=6,
            command=self._fire,
        ).pack(side=tk.LEFT, padx=(T.PAD, 0))

        # ── Auto-read controls ─────────────────────────────────────────────
        self._auto_btn = tk.Button(
            row,
            text="AUTO: OFF",
            font=T.FONT_MONO_BOLD,
            fg=T.GRAY,
            bg=T.BG3,
            activebackground=T.BG3,
            relief=tk.FLAT,
            padx=10,
            pady=6,
            command=self._toggle_auto,
        )
        self._auto_btn.pack(side=tk.LEFT, padx=(T.PAD, 0))

        self._region_btn = tk.Button(
            row,
            text="⊹ SELECT REGION",
            font=T.FONT_MONO_SM,
            fg=T.GRAY,
            bg=T.BG3,
            activebackground=T.BG3,
            relief=tk.FLAT,
            padx=8,
            pady=6,
            command=self._select_region,
        )
        self._region_btn.pack(side=tk.LEFT, padx=(T.PAD, 0))

        tk.Button(
            row,
            text="⊡ PREVIEW",
            font=T.FONT_MONO_SM,
            fg=T.GRAY,
            bg=T.BG3,
            activebackground=T.BG3,
            relief=tk.FLAT,
            padx=8,
            pady=6,
            command=self._preview,
        ).pack(side=tk.LEFT, padx=(T.PAD, 0))

        # Status row
        status_row = tk.Frame(self, bg=T.BG2)
        status_row.pack(pady=(4, T.PAD_V))
        self._auto_status_var = tk.StringVar(value="")
        tk.Label(
            status_row,
            textvariable=self._auto_status_var,
            font=T.FONT_MONO_SM,
            fg=T.GRAY,
            bg=T.BG2,
        ).pack()

    # ── Internal ──────────────────────────────────────────────────────────────

    def _fire(self):
        self._on_scan(self._entry_var.get().strip())

    def _toggle_auto(self):
        if self._on_auto_toggle:
            self._on_auto_toggle(not self._auto_active)

    def _select_region(self):
        if self._on_set_region:
            self._on_set_region()

    def _preview(self):
        if self._on_preview:
            self._on_preview()

    # ── Public API ────────────────────────────────────────────────────────────

    def set_value(self, value: str) -> None:
        """Fill the entry field (called by AutoReader on stable read)."""
        self._entry_var.set(value)

    def clear_value(self) -> None:
        """Clear the entry field (called when OCR loses the signal)."""
        self._entry_var.set("")

    def get_value(self) -> str:
        return self._entry_var.get().strip()

    def set_auto_state(self, active: bool, region_set: bool = True) -> None:
        """Update AUTO button appearance and status label."""
        self._auto_active = active
        if active:
            self._auto_btn.config(text="AUTO: ON", fg=T.BG, bg=T.GREEN,
                                  activebackground=T.GREEN)
            self._auto_status_var.set("● Monitoring screen region…")
        else:
            self._auto_btn.config(text="AUTO: OFF", fg=T.GRAY, bg=T.BG3,
                                  activebackground=T.BG3)
            if not region_set:
                self._auto_status_var.set("⚠  No region selected — click SELECT REGION first.")
            else:
                self._auto_status_var.set("")

    def set_status(self, text: str, color: str | None = None) -> None:
        """Set arbitrary status text (e.g. 'Reading: 12810')."""
        self._auto_status_var.set(text)
        if color:
            for child in self.winfo_children():
                if isinstance(child, tk.Frame):
                    for lbl in child.winfo_children():
                        if isinstance(lbl, tk.Label) and \
                                lbl.cget("textvariable") == str(self._auto_status_var):
                            lbl.config(fg=color)
