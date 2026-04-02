import tkinter as tk
from sc_mining.ui import theme as T


class HeaderPanel(tk.Frame):
    """Title bar with always-on-top toggle."""

    def __init__(self, parent, on_topmost_change, initial_topmost: bool = False, **kw):
        super().__init__(parent, bg=T.BG, **kw)
        self._on_topmost_change = on_topmost_change

        tk.Label(
            self,
            text="◈  SC MINING SCANNER  ◈",
            font=T.FONT_MONO_TITLE,
            fg=T.ORANGE,
            bg=T.BG,
        ).pack(side=tk.LEFT, padx=(T.PAD_H, T.PAD))

        tk.Label(
            self,
            text="Scan signal identifier",
            font=T.FONT_MONO_SM,
            fg=T.GRAY,
            bg=T.BG,
        ).pack(side=tk.LEFT)

        self._topmost_var = tk.BooleanVar(value=initial_topmost)
        cb = tk.Checkbutton(
            self,
            text="Always on top",
            variable=self._topmost_var,
            font=T.FONT_MONO_SM,
            fg=T.GRAY,
            bg=T.BG,
            selectcolor=T.BG2,
            activebackground=T.BG,
            activeforeground=T.ORANGE,
            command=self._toggle_topmost,
        )
        cb.pack(side=tk.RIGHT, padx=T.PAD_H)

    def _toggle_topmost(self):
        self._on_topmost_change(self._topmost_var.get())
