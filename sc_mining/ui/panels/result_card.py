import tkinter as tk
from sc_mining.ui import theme as T


class ResultCard(tk.Frame):
    """Displays the best mineral match and its UEX sell price."""

    def __init__(self, parent, **kw):
        super().__init__(parent, bg=T.BG2, **kw)
        self._build()

    def _build(self):
        title_row = tk.Frame(self, bg=T.BG2)
        title_row.pack(fill=tk.X, padx=T.PAD_H, pady=(T.PAD_V, 2))
        tk.Label(
            title_row,
            text="▸  BEST MATCH",
            font=T.FONT_MONO_BOLD,
            fg=T.GOLD,
            bg=T.BG2,
        ).pack(side=tk.LEFT)

        sep = tk.Frame(self, bg=T.BORDER, height=1)
        sep.pack(fill=tk.X, padx=T.PAD_H)

        grid = tk.Frame(self, bg=T.BG2)
        grid.pack(fill=tk.X, padx=T.PAD_H, pady=T.PAD_V)

        self._name_var   = tk.StringVar(value="—")
        self._rarity_var = tk.StringVar(value="—")
        self._size_var   = tk.StringVar(value="—")
        self._val_var    = tk.StringVar(value="—")
        self._diff_var   = tk.StringVar(value="—")
        self._price_var  = tk.StringVar(value="—")

        fields = [
            ("Mineral",  self._name_var,   T.WHITE),
            ("Rarity",   self._rarity_var, T.CYAN),
            ("Size",     self._size_var,   T.WHITE),
            ("INST Val", self._val_var,    T.WHITE),
            ("Diff",     self._diff_var,   T.GRAY),
            ("Price",    self._price_var,  T.GREEN),
        ]
        for row_idx, (label, var, color) in enumerate(fields):
            tk.Label(
                grid,
                text=f"{label}:",
                font=T.FONT_MONO_SM,
                fg=T.GRAY,
                bg=T.BG2,
                anchor=tk.W,
                width=9,
            ).grid(row=row_idx, column=0, sticky=tk.W, pady=1)
            self._labels_map = getattr(self, "_labels_map", {})
            lbl = tk.Label(
                grid,
                textvariable=var,
                font=T.FONT_MONO_BOLD,
                fg=color,
                bg=T.BG2,
                anchor=tk.W,
            )
            lbl.grid(row=row_idx, column=1, sticky=tk.W, padx=(4, 0), pady=1)
            self._labels_map[label] = lbl

        self._status_lbl = tk.Label(
            self,
            text="",
            font=T.FONT_MONO_SM,
            fg=T.GRAY,
            bg=T.BG2,
            pady=4,
        )
        self._status_lbl.pack(fill=tk.X, padx=T.PAD_H)

    def update_match(self, result: dict | None, price: float | None = None) -> None:
        """Populate the card with a search result."""
        if result is None:
            for var in (self._name_var, self._rarity_var, self._size_var,
                        self._val_var, self._diff_var, self._price_var):
                var.set("—")
            self._status_lbl.config(text="No result.", fg=T.GRAY)
            return

        rarity = result["rarity"]
        rarity_color = T.RARITY_COLORS.get(rarity, T.WHITE)

        self._name_var.set(result["name"])
        self._rarity_var.set(rarity)
        self._size_var.set(str(result["level"]))
        self._val_var.set(f"{result['val']:,}")
        self._diff_var.set(f"±{result['diff']}")

        if price is not None:
            self._price_var.set(f"{price:,.2f} aUEC/unit")
            self._labels_map["Price"].config(fg=T.GREEN)
        else:
            self._price_var.set("N/A (no API token)")
            self._labels_map["Price"].config(fg=T.GRAY)

        self._labels_map["Rarity"].config(fg=rarity_color)
        self._status_lbl.config(
            text=f"✔  {result['name']} ({rarity})  —  "
                 f"Size {result['level']}  —  {result['val']:,}",
            fg=T.GREEN,
        )

    def set_error(self, message: str) -> None:
        for var in (self._name_var, self._rarity_var, self._size_var,
                    self._val_var, self._diff_var, self._price_var):
            var.set("—")
        self._status_lbl.config(text=f"✗  {message}", fg=T.RED)
