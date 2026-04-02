import tkinter as tk
from sc_mining.ui import theme as T
from sc_mining.data.companions import COMPANION_MAP, MINERAL_TO_TYPES

_ASTEROID_TYPES = list(COMPANION_MAP.keys())

_RES_SHORT = {"Low": "Low", "Med": "Med", "Med-High": "MdH", "High": "High"}


class CompanionPanel(tk.Frame):
    """Asteroid type selector — split view: table left, live detail right."""

    def __init__(self, parent, **kw):
        super().__init__(parent, bg=T.BG2, **kw)
        self._candidates: list[str] = _ASTEROID_TYPES[:]
        self._sel_idx: int = 0
        # (atype, row_frame, marker_lbl, name_lbl) — populated during table build
        self._row_widgets: list[tuple[str, tk.Frame, tk.Label, tk.Label]] = []
        self._detail_frame: tk.Frame | None = None
        self._key_bound = False
        self._build()

    # ── Build ─────────────────────────────────────────────────────────────────

    def _build(self):
        title_row = tk.Frame(self, bg=T.BG2)
        title_row.pack(fill=tk.X, padx=T.PAD_H, pady=(T.PAD_V, 2))
        tk.Label(title_row, text="▸  COMPANION MINERALS",
                 font=T.FONT_MONO_BOLD, fg=T.GOLD, bg=T.BG2).pack(side=tk.LEFT)

        tk.Frame(self, bg=T.BORDER, height=1).pack(fill=tk.X, padx=T.PAD_H)

        # Hint row
        hint_row = tk.Frame(self, bg=T.BG2)
        hint_row.pack(fill=tk.X, padx=T.PAD_H, pady=(T.PAD_V // 2, 0))
        self._hint_var = tk.StringVar(value="")
        tk.Label(hint_row, textvariable=self._hint_var,
                 font=T.FONT_MONO_SM, fg=T.GRAY, bg=T.BG2).pack(side=tk.LEFT)

        # Dynamic content area
        self._info_frame = tk.Frame(self, bg=T.BG2)
        self._info_frame.pack(fill=tk.BOTH, expand=True,
                              padx=T.PAD_H, pady=(T.PAD_V // 2, T.PAD_V))

        self._render_detail_full(_ASTEROID_TYPES[0])

    # ── Rendering helpers ──────────────────────────────────────────────────────

    def _clear_info(self):
        for w in self._info_frame.winfo_children():
            w.destroy()
        self._row_widgets = []
        self._detail_frame = None
        self._unbind_keys()

    def _render_detail_full(self, atype: str):
        """Full-width single-type detail (used when only 1 candidate)."""
        self._clear_info()
        self._fill_detail(self._info_frame, atype)

    def _fill_detail(self, frame: tk.Frame, atype: str):
        """Populate a frame with the detail of a given asteroid type."""
        for w in frame.winfo_children():
            w.destroy()

        data = COMPANION_MAP.get(atype, {})
        res  = data.get("resistance", "—")
        inst = data.get("instability", "—")

        # Title
        tk.Label(frame, text=f"◆  {atype}", font=T.FONT_MONO_BOLD,
                 fg=T.ORANGE, bg=T.BG2).pack(anchor=tk.W, pady=(0, 4))

        res_med  = data.get("resistance_med", None)
        inst_med = data.get("instability_med", None)
        res_str  = f"{res}  ({res_med}%)"  if res_med  is not None else res
        inst_str = f"{inst}  ({inst_med})" if inst_med is not None else inst

        props = tk.Frame(frame, bg=T.BG2)
        props.pack(anchor=tk.W, pady=(0, 4))
        for label, value, color in [
            ("Resistance",  res_str,  T.RESISTANCE_LEVEL_COLORS.get(res, T.WHITE)),
            ("Instability", inst_str, T.RESISTANCE_LEVEL_COLORS.get(inst, T.WHITE)),
            ("Cluster",     data.get("cluster", "—"), T.WHITE),
            ("Notes",       data.get("notes", "—"), T.GRAY),
        ]:
            r = tk.Frame(props, bg=T.BG2)
            r.pack(anchor=tk.W)
            tk.Label(r, text=f"{label}:", font=T.FONT_MONO_SM,
                     fg=T.GRAY, bg=T.BG2, width=12, anchor=tk.W).pack(side=tk.LEFT)
            tk.Label(r, text=value, font=T.FONT_MONO_BOLD if label != "Notes" else T.FONT_MONO_SM,
                     fg=color, bg=T.BG2, wraplength=260, justify=tk.LEFT).pack(side=tk.LEFT)

        tk.Frame(frame, bg=T.BORDER, height=1).pack(fill=tk.X, pady=(2, 4))

        tk.Label(frame, text="Main minerals:", font=T.FONT_MONO_SM, fg=T.GRAY, bg=T.BG2).pack(anchor=tk.W)
        tk.Label(frame, text=",  ".join(data.get("main", [])),
                 font=T.FONT_MONO_SM, fg=T.WHITE, bg=T.BG2,
                 justify=tk.LEFT, wraplength=280).pack(anchor=tk.W, padx=(T.PAD, 0))

        tk.Label(frame, text="Trace minerals:", font=T.FONT_MONO_SM,
                 fg=T.GRAY, bg=T.BG2).pack(anchor=tk.W, pady=(4, 0))
        tk.Label(frame, text=",  ".join(data.get("trace", [])),
                 font=T.FONT_MONO_SM, fg=T.GOLD, bg=T.BG2,
                 justify=tk.LEFT).pack(anchor=tk.W, padx=(T.PAD, 0))



    # ── Split-view table ───────────────────────────────────────────────────────

    def _render_split(self, candidates: list[str]):
        """Left: navigable table  |  Right: live detail panel."""
        self._clear_info()

        if self._type_var_exists() and self._type_var.get() in candidates:
            self._sel_idx = candidates.index(self._type_var.get())
        else:
            self._sel_idx = 0

        # ── Left: table ────────────────────────────────────────────
        left = tk.Frame(self._info_frame, bg=T.BG2)
        left.pack(side=tk.LEFT, fill=tk.Y, padx=(0, 0))

        # header
        hdr = tk.Frame(left, bg=T.BG2)
        hdr.pack(fill=tk.X, pady=(0, 1))
        for text, w in [("" , 2), ("Type", 8), ("Res", 5), ("Inst", 5)]:
            tk.Label(hdr, text=text, font=T.FONT_MONO_SM, fg=T.GRAY, bg=T.BG2,
                     width=w, anchor=tk.W).pack(side=tk.LEFT)
        tk.Frame(left, bg=T.BORDER, height=1).pack(fill=tk.X, pady=(0, 2))

        for i, atype in enumerate(candidates):
            data = COMPANION_MAP[atype]
            res  = data.get("resistance", "—")
            inst = data.get("instability", "—")
            res_color  = T.RESISTANCE_LEVEL_COLORS.get(res, T.WHITE)
            inst_color = T.RESISTANCE_LEVEL_COLORS.get(inst, T.WHITE)

            is_sel = (i == self._sel_idx)
            row_bg = T.BG3 if is_sel else T.BG2

            row = tk.Frame(left, bg=row_bg, cursor="hand2")
            row.pack(fill=tk.X, pady=1)

            marker = tk.Label(row, text="▶" if is_sel else "  ",
                              font=T.FONT_MONO_SM, fg=T.ORANGE, bg=row_bg, width=2)
            marker.pack(side=tk.LEFT)
            name_lbl = tk.Label(row, text=atype, font=T.FONT_MONO_BOLD,
                                fg=T.ORANGE if is_sel else T.WHITE,
                                bg=row_bg, width=7, anchor=tk.W)
            name_lbl.pack(side=tk.LEFT)
            tk.Label(row, text=_RES_SHORT.get(res, res), font=T.FONT_MONO_SM,
                     fg=res_color, bg=row_bg, width=5, anchor=tk.W).pack(side=tk.LEFT)
            tk.Label(row, text=_RES_SHORT.get(inst, inst), font=T.FONT_MONO_SM,
                     fg=inst_color, bg=row_bg, width=5, anchor=tk.W).pack(side=tk.LEFT)

            self._row_widgets.append((atype, row, marker, name_lbl))

            for widget in (row, marker, name_lbl) + tuple(row.winfo_children()):
                widget.bind("<Button-1>", lambda e, idx=i: self._nav_to(idx))

        # ── Separator ───────────────────────────────────────────────
        tk.Frame(self._info_frame, bg=T.BORDER, width=1).pack(
            side=tk.LEFT, fill=tk.Y, padx=(T.PAD, T.PAD))

        # ── Right: detail panel ─────────────────────────────────────
        right = tk.Frame(self._info_frame, bg=T.BG2)
        right.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        self._detail_frame = right

        self._fill_detail(right, candidates[self._sel_idx])
        self._bind_keys(candidates)
        self._hint_var.set(f"↑↓ arrow keys to navigate  •  {len(candidates)} possible types")

    # ── Navigation ────────────────────────────────────────────────────────────

    def _nav_to(self, idx: int):
        candidates = self._candidates
        if not candidates or not self._row_widgets:
            return
        idx = max(0, min(idx, len(candidates) - 1))

        # Unhighlight old row
        old = self._sel_idx
        if 0 <= old < len(self._row_widgets):
            _, old_row, old_marker, old_name = self._row_widgets[old]
            old_row.config(bg=T.BG2)
            old_marker.config(bg=T.BG2, text="  ")
            old_name.config(bg=T.BG2, fg=T.WHITE)
            for w in old_row.winfo_children():
                w.config(bg=T.BG2)

        self._sel_idx = idx
        atype, row, marker, name_lbl = self._row_widgets[idx]

        # Highlight new row
        row.config(bg=T.BG3)
        marker.config(bg=T.BG3, text="▶")
        name_lbl.config(bg=T.BG3, fg=T.ORANGE)
        for w in row.winfo_children():
            w.config(bg=T.BG3)

        # Update detail panel
        if self._detail_frame:
            self._fill_detail(self._detail_frame, atype)

        self._hint_var.set(f"▶ {atype}  •  ↑↓ to navigate  ({len(candidates)} types)")

    def _bind_keys(self, candidates: list[str]):
        if self._key_bound:
            return
        root = self.winfo_toplevel()
        root.bind("<Up>",   lambda e: self._nav_to(self._sel_idx - 1), add="+")
        root.bind("<Down>", lambda e: self._nav_to(self._sel_idx + 1), add="+")
        self._key_bound = True

    def _unbind_keys(self):
        if not self._key_bound:
            return
        try:
            root = self.winfo_toplevel()
            root.unbind("<Up>")
            root.unbind("<Down>")
        except Exception:
            pass
        self._key_bound = False

    def _type_var_exists(self) -> bool:
        return hasattr(self, "_type_var")

    # ── Public API ────────────────────────────────────────────────────────────

    def set_mineral(self, mineral_name: str) -> None:
        if not hasattr(self, "_type_var"):
            self._type_var = tk.StringVar(value=_ASTEROID_TYPES[0])

        candidates = MINERAL_TO_TYPES.get(mineral_name, [])

        if not candidates:
            self._candidates = _ASTEROID_TYPES[:]
            self._hint_var.set(f"'{mineral_name}' not found in asteroid data")
            self._render_detail_full(self._type_var.get())
            return

        self._candidates = candidates
        if self._type_var.get() not in candidates:
            self._type_var.set(candidates[0])

        if len(candidates) == 1:
            self._hint_var.set(f"✓ only {candidates[0]}")
            self._render_detail_full(candidates[0])
        else:
            self._render_split(candidates)

    def reset_filter(self) -> None:
        self._candidates = _ASTEROID_TYPES[:]
        self._hint_var.set("")
        self._render_detail_full(_ASTEROID_TYPES[0])
