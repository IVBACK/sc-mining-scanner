import tkinter as tk

from sc_mining.ui import theme as T
from sc_mining.data.equipment import (
    LASERS, MODULES, ALL_MODULE_NAMES, LASER_NAMES_BY_SIZE,
)
from sc_mining.data.ships import SHIPS, SHIP_NAMES

_NONE_SLOT = "(empty)"


# ── Helpers ───────────────────────────────────────────────────────────────────

def _make_option_menu(parent, var, options, command=None, width=16):
    menu = tk.OptionMenu(parent, var, *options,
                         command=command or (lambda _: None))
    menu.config(font=T.FONT_MONO_SM, fg=T.WHITE, bg=T.BG3,
                activebackground=T.BG2, activeforeground=T.ORANGE,
                relief=tk.FLAT, highlightthickness=0, width=width)
    menu["menu"].config(font=T.FONT_MONO_SM, fg=T.WHITE, bg=T.BG3,
                        activebackground=T.ORANGE, activeforeground=T.BG)
    return menu


def _hline(parent, padx=0, pady=0):
    tk.Frame(parent, bg=T.BORDER, height=1).pack(
        fill=tk.X, padx=padx, pady=pady)


class EquipmentPanel(tk.Frame):
    """Ship selector + per-arm laser/module loadout cards."""

    def __init__(self, parent, **kw):
        super().__init__(parent, bg=T.BG2, **kw)
        self._ship_var  = tk.StringVar(value=SHIP_NAMES[0])
        self._ship_btns: dict = {}
        self._arm_configs: list = []
        self._sel_arm = 0
        self._build()

    def _build(self):
        # Title
        hdr = tk.Frame(self, bg=T.BG2)
        hdr.pack(fill=tk.X, padx=T.PAD_H, pady=(T.PAD_V, 2))
        tk.Label(hdr, text="\u25b8  EQUIPMENT LOADOUT",
                 font=T.FONT_MONO_BOLD, fg=T.GOLD, bg=T.BG2).pack(side=tk.LEFT)
        _hline(self, padx=T.PAD_H)

        # Ship selector row
        ship_row = tk.Frame(self, bg=T.BG2)
        ship_row.pack(fill=tk.X, padx=T.PAD_H, pady=(T.PAD_V, 0))
        tk.Label(ship_row, text="Ship:", font=T.FONT_MONO_SM,
                 fg=T.GRAY, bg=T.BG2, width=5, anchor=tk.W).pack(side=tk.LEFT)
        for name in SHIP_NAMES:
            wrap = tk.Frame(ship_row, bg=T.BG2)
            wrap.pack(side=tk.LEFT, padx=(0, 4))
            btn = tk.Button(
                wrap, text=name, font=T.FONT_MONO_SM,
                relief=tk.FLAT, bd=0, padx=10, pady=4, cursor="hand2",
                fg=T.GRAY, bg=T.BG2,
                command=lambda n=name: self._on_ship_change(n),
            )
            btn.pack(padx=1, pady=1)
            self._ship_btns[name] = (btn, wrap)

        self._ship_desc_var = tk.StringVar()
        tk.Label(ship_row, textvariable=self._ship_desc_var,
                 font=T.FONT_MONO_SM, fg=T.GRAY, bg=T.BG2).pack(
                     side=tk.LEFT, padx=(T.PAD, 0))

        _hline(self, padx=T.PAD_H, pady=(T.PAD_V // 2, 0))

        # Arms area (rebuilt per ship)
        self._arms_outer = tk.Frame(self, bg=T.BG2)
        self._arms_outer.pack(fill=tk.BOTH, expand=False,
                              padx=T.PAD_H, pady=(T.PAD_V, 0))

        # Stats strip
        _hline(self, padx=T.PAD_H, pady=(T.PAD_V, 0))
        sh = tk.Frame(self, bg=T.BG2)
        sh.pack(fill=tk.X, padx=T.PAD_H, pady=(4, 0))
        tk.Label(sh, text="\u25f8  LOADOUT STATS",
                 font=T.FONT_MONO_BOLD, fg=T.GOLD, bg=T.BG2).pack(side=tk.LEFT)
        self._stats_frame = tk.Frame(self, bg=T.BG2)
        self._stats_frame.pack(fill=tk.X, padx=T.PAD_H, pady=(2, T.PAD_V))

        self._on_ship_change(SHIP_NAMES[0])

    # ── Ship change ───────────────────────────────────────────────────────────

    def _on_ship_change(self, ship_name: str):
        self._ship_var.set(ship_name)
        self._sel_arm = 0
        self._arm_configs.clear()

        for name, (btn, wrap) in self._ship_btns.items():
            if name == ship_name:
                wrap.config(bg=T.ORANGE); btn.config(bg=T.BG3, fg=T.ORANGE)
            else:
                wrap.config(bg=T.BG2);   btn.config(bg=T.BG2, fg=T.GRAY)

        ship = SHIPS[ship_name]
        self._ship_desc_var.set(
            f"[{ship['manufacturer']}]  {ship['description']}")

        for arm in ship["arms"]:
            names = LASER_NAMES_BY_SIZE.get(arm["laser_size"], [])
            bespoke = arm.get("bespoke")
            default = bespoke if (bespoke and bespoke in names) else (names[0] if names else "")
            self._arm_configs.append({
                "laser_var":         tk.StringVar(value=default),
                "slot_vars":         [],
                "slot_enabled_vars": [],
            })

        self._rebuild_arm_cards()

    # ── Arm cards ─────────────────────────────────────────────────────────────

    def _rebuild_arm_cards(self):
        for w in self._arms_outer.winfo_children():
            w.destroy()
        ship_name = self._ship_var.get()
        for i, arm_data in enumerate(SHIPS[ship_name]["arms"]):
            self._build_arm_card(self._arms_outer, i, arm_data, ship_name)

    def _build_arm_card(self, parent, arm_idx, arm_data, ship_name):
        is_sel  = (arm_idx == self._sel_arm)
        arm_cfg = self._arm_configs[arm_idx]
        size    = arm_data["laser_size"]
        laser_names = LASER_NAMES_BY_SIZE.get(size, [])

        border_col = T.ORANGE if is_sel else T.BORDER
        card_wrap  = tk.Frame(parent, bg=border_col)
        card_wrap.pack(side=tk.LEFT, fill=tk.Y,
                       padx=(0, T.PAD), pady=0, anchor=tk.N)
        card = tk.Frame(card_wrap, bg=T.BG3, padx=8, pady=6)
        card.pack(padx=1, pady=1)

        # Header
        hdr = tk.Frame(card, bg=T.BG3)
        hdr.pack(fill=tk.X, pady=(0, 2))

        arm_lbl = tk.Label(
            hdr, text=f"\u25c6  {arm_data['name'].upper()}",
            font=T.FONT_MONO_BOLD,
            fg=T.ORANGE if is_sel else T.WHITE,
            bg=T.BG3, cursor="hand2",
        )
        arm_lbl.pack(side=tk.LEFT)
        tk.Label(hdr, text=f" [{size}]",
                 font=T.FONT_MONO_SM, fg=T.GRAY, bg=T.BG3).pack(side=tk.LEFT)

        if len(SHIPS[ship_name]["arms"]) > 1:
            use_btn = tk.Button(
                hdr,
                text="\u25c9 USE" if is_sel else "\u25cb USE",
                font=("Courier", 8, "bold") if is_sel else ("Courier", 8),
                fg=T.ORANGE if is_sel else T.GRAY,
                bg=T.BG3, activebackground=T.BG3, activeforeground=T.ORANGE,
                relief=tk.FLAT, bd=0, padx=4, cursor="hand2",
                command=lambda idx=arm_idx: self._select_arm(idx),
            )
            use_btn.pack(side=tk.RIGHT)

        arm_lbl.bind("<Button-1>",
                     lambda e, idx=arm_idx: self._select_arm(idx))

        tk.Frame(card, bg=T.ORANGE if is_sel else T.BORDER,
                 height=1).pack(fill=tk.X, pady=(2, 6))

        # Laser row
        is_bespoke = "bespoke" in arm_data
        laser_row = tk.Frame(card, bg=T.BG3)
        laser_row.pack(fill=tk.X, pady=(0, 2))
        tk.Label(laser_row, text="Laser", font=T.FONT_MONO_SM,
                 fg=T.GRAY, bg=T.BG3, width=6, anchor=tk.W).pack(side=tk.LEFT)

        if arm_cfg["laser_var"].get() not in laser_names and laser_names:
            arm_cfg["laser_var"].set(laser_names[0])

        if is_bespoke:
            tk.Label(laser_row, text=arm_data["bespoke"],
                     font=T.FONT_MONO_SM, fg=T.GRAY, bg=T.BG3,
                     width=14, anchor=tk.W).pack(side=tk.LEFT)
            tk.Label(laser_row, text="[fixed]",
                     font=("Courier", 8), fg=T.BORDER, bg=T.BG3).pack(side=tk.LEFT, padx=(4, 0))
        else:
            lm = _make_option_menu(
                laser_row, arm_cfg["laser_var"], laser_names, width=14,
                command=lambda _, idx=arm_idx: self._on_laser_change(idx),
            )
            lm.config(bg=T.BG2)
            lm.pack(side=tk.LEFT)

        laser_stat_var = tk.StringVar()
        tk.Label(card, textvariable=laser_stat_var,
                 font=("Courier", 8), fg=T.GRAY, bg=T.BG3,
                 anchor=tk.W).pack(fill=tk.X, pady=(0, 4))

        slots_frame = tk.Frame(card, bg=T.BG3)
        slots_frame.pack(fill=tk.X)

        arm_cfg["_laser_stat_var"] = laser_stat_var
        arm_cfg["_slots_frame"]    = slots_frame

        self._rebuild_slots_for(arm_idx)

    def _select_arm(self, idx):
        self._sel_arm = idx
        self._rebuild_arm_cards()

    def _on_laser_change(self, arm_idx):
        self._rebuild_slots_for(arm_idx)

    def _rebuild_slots_for(self, arm_idx):
        arm_cfg    = self._arm_configs[arm_idx]
        laser_name = arm_cfg["laser_var"].get()
        laser      = LASERS.get(laser_name, {})
        slots      = laser.get("slots", 0)
        pmax       = laser.get("power_max", 0)
        res        = laser.get("resistance", 0.0)
        inst       = laser.get("instability", 0.0)
        chg        = laser.get("charge_rate", 0.0)

        def s(v): return "+" if v >= 0 else ""

        lsv = arm_cfg.get("_laser_stat_var")
        if lsv:
            lsv.set(
                f"  {pmax:,} kW"
                f"  \u00b7  {slots} slot{'s' if slots != 1 else ''}"
                f"  \u00b7  Res {s(res)}{res:.0f}%"
                f"  \u00b7  Inst {s(inst)}{inst:.0f}%"
                f"  \u00b7  Chg {s(chg)}{chg:.0f}%"
            )

        sf = arm_cfg.get("_slots_frame")
        if sf is None:
            return

        old_vals    = [v.get() for v in arm_cfg["slot_vars"]]
        old_enabled = [v.get() for v in arm_cfg["slot_enabled_vars"]]
        arm_cfg["slot_vars"].clear()
        arm_cfg["slot_enabled_vars"].clear()
        for w in sf.winfo_children():
            w.destroy()

        if slots == 0:
            tk.Label(sf, text="  No module slots",
                     font=("Courier", 8), fg=T.GRAY,
                     bg=T.BG3).pack(anchor=tk.W)
            self._recalculate()
            return

        options = [_NONE_SLOT] + ALL_MODULE_NAMES

        for i in range(slots):
            row = tk.Frame(sf, bg=T.BG3)
            row.pack(fill=tk.X, pady=1)

            badge = tk.Label(row, text=f"S{i+1}",
                             font=("Courier", 8, "bold"),
                             fg=T.BG3, bg=T.GRAY, width=2, padx=2)
            badge.pack(side=tk.LEFT, padx=(0, 4))

            var = tk.StringVar(
                value=old_vals[i] if i < len(old_vals) else _NONE_SLOT)
            arm_cfg["slot_vars"].append(var)

            m = _make_option_menu(row, var, options, width=14,
                                  command=lambda _: self._recalculate())
            m.config(bg=T.BG2)
            m.pack(side=tk.LEFT)

            type_lbl = tk.Label(row, text="", font=("Courier", 8),
                                fg=T.GRAY, bg=T.BG3, width=8, anchor=tk.W)
            type_lbl.pack(side=tk.LEFT, padx=(4, 0))

            enabled_var = tk.BooleanVar(
                value=old_enabled[i] if i < len(old_enabled) else True)
            arm_cfg["slot_enabled_vars"].append(enabled_var)

            chk = tk.Checkbutton(
                row, variable=enabled_var, text="on",
                font=("Courier", 8), bg=T.BG3, activebackground=T.BG3,
                selectcolor=T.BG2, fg=T.ORANGE, cursor="hand2",
                command=self._recalculate,
            )

            def _update(*_, chk=chk, type_lbl=type_lbl,
                        badge=badge, var=var):
                mod = MODULES.get(var.get())
                if mod:
                    if mod["type"] == "active":
                        type_lbl.config(text=" active", fg=T.ORANGE)
                        badge.config(bg=T.ORANGE, fg=T.BG3)
                        chk.pack(side=tk.LEFT, padx=(4, 0))
                    else:
                        type_lbl.config(text=" passive", fg="#44aadd")
                        badge.config(bg="#44aadd", fg=T.BG3)
                        chk.pack_forget()
                else:
                    type_lbl.config(text="")
                    badge.config(bg=T.GRAY, fg=T.BG3)
                    chk.pack_forget()
                self._recalculate()

            var.trace_add("write", _update)
            _update()

        self._recalculate()

    def _recalculate(self):
        for w in self._stats_frame.winfo_children():
            w.destroy()
        if not self._arm_configs:
            return

        def stat_row(label, val, fg=T.WHITE):
            r = tk.Frame(self._stats_frame, bg=T.BG2)
            r.pack(anchor=tk.W)
            tk.Label(r, text=label, font=T.FONT_MONO_SM,
                     fg=T.GRAY, bg=T.BG2, width=26,
                     anchor=tk.W).pack(side=tk.LEFT)
            tk.Label(r, text=val, font=T.FONT_MONO_SM,
                     fg=fg, bg=T.BG2).pack(side=tk.LEFT)

        arm_cfg    = self._arm_configs[self._sel_arm]
        laser_name = arm_cfg["laser_var"].get()
        laser      = LASERS.get(laser_name)
        ship_name  = self._ship_var.get()
        arm_name   = SHIPS[ship_name]["arms"][self._sel_arm]["name"]

        tk.Label(self._stats_frame,
                 text=f"Arm: {arm_name}",
                 font=("Courier", 8), fg=T.ORANGE, bg=T.BG2).pack(anchor=tk.W)

        if laser:
            def s(v): return "+" if v >= 0 else ""
            stat_row(
                f"  {laser_name}  [{laser['size']}]",
                f"Pwr {laser['power_min']:,}\u2013{laser['power_max']:,} kW"
                f"  \u00b7  {laser['slots']} slots"
                f"  \u00b7  Res {s(laser['resistance'])}{laser['resistance']:.1f}%"
                f"  \u00b7  Inst {s(laser['instability'])}{laser['instability']:.1f}%",
                fg=T.GOLD,
            )

        net_res  = laser["resistance"]  if laser else 0.0
        net_inst = laser.get("instability", 0.0) if laser else 0.0
        net_chg  = laser.get("charge_rate", 0.0) if laser else 0.0
        net_chs  = laser.get("charge_size", 0.0) if laser else 0.0
        net_pwr  = 0.0
        net_win  = 0.0
        net_ine  = laser.get("inert", 0.0) if laser else 0.0
        net_sha  = 0.0

        for i, var in enumerate(arm_cfg["slot_vars"]):
            mod_name = var.get()
            if mod_name == _NONE_SLOT:
                continue
            mod = MODULES.get(mod_name)
            if not mod:
                continue
            is_active = mod["type"] == "active"
            ev        = arm_cfg["slot_enabled_vars"]
            enabled   = ev[i].get() if i < len(ev) else True
            dimmed    = is_active and not enabled

            parts = []
            for key, tag in (("power","Pwr"),("resistance","Res"),
                             ("instability","Inst"),("charge_rate","Chg"),
                             ("charge_size","ChgSz"),("window","Win"),
                             ("inert","Inert"),("shatter","Shatter")):
                v = mod.get(key, 0.0)
                if v != 0.0:
                    parts.append(f"{tag} {'+' if v>=0 else ''}{v:.1f}%")
            if mod.get("uses"):
                parts.append(f"{mod['uses']}\u00d7 {mod['duration']}s")
            val_str = "  \u00b7  ".join(parts) if parts else "\u2014"
            if dimmed:
                val_str += "  [off]"

            stat_row(
                f"  Slot {i+1}  {mod_name}"
                + (" (active)" if is_active else " (passive)"),
                val_str,
                fg=T.GRAY if dimmed else T.WHITE,
            )

            if not dimmed and not is_active:
                net_res  += mod.get("resistance", 0.0)
                net_inst += mod.get("instability", 0.0)
                net_chg  += mod.get("charge_rate", 0.0)
                net_chs  += mod.get("charge_size", 0.0)
                net_pwr  += mod.get("power", 0.0)
                net_win  += mod.get("window", 0.0)
                net_ine  += mod.get("inert", 0.0)
                net_sha  += mod.get("shatter", 0.0)

        tk.Frame(self._stats_frame, bg=T.BORDER, height=1).pack(
            fill=tk.X, pady=(4, 2))

        def _net_label(parent, label, val, good_neg=True):
            """Render a net stat with colour: green=good, red=bad, white=neutral."""
            if val == 0.0:
                return
            if good_neg:
                fg = T.GREEN if val < 0 else T.ORANGE
            else:
                fg = T.GREEN if val > 0 else T.ORANGE
            sign = "+" if val >= 0 else ""
            tk.Label(parent, text=f"  {label} {sign}{val:.1f}%",
                     font=T.FONT_MONO_SM, fg=fg, bg=T.BG2).pack(side=tk.LEFT)

        tk.Label(self._stats_frame, text="Net (laser + passive):",
                 font=T.FONT_MONO_SM, fg=T.GRAY, bg=T.BG2).pack(anchor=tk.W)

        row1 = tk.Frame(self._stats_frame, bg=T.BG2)
        row1.pack(anchor=tk.W)
        _net_label(row1, "Pwr",    net_pwr,  good_neg=False)
        _net_label(row1, "Res",    net_res,  good_neg=True)
        _net_label(row1, "Inst",   net_inst, good_neg=True)
        _net_label(row1, "ChgRate",net_chg,  good_neg=False)

        row2 = tk.Frame(self._stats_frame, bg=T.BG2)
        row2.pack(anchor=tk.W)
        _net_label(row2, "ChgSz", net_chs, good_neg=False)
        _net_label(row2, "Win",   net_win, good_neg=False)
        _net_label(row2, "Inert", net_ine, good_neg=True)
        _net_label(row2, "Shatter", net_sha, good_neg=True)

        if (net_pwr == 0 and net_res == 0 and net_inst == 0 and net_chg == 0
                and net_chs == 0 and net_win == 0 and net_ine == 0 and net_sha == 0):
            tk.Label(self._stats_frame, text="  —",
                     font=T.FONT_MONO_SM, fg=T.GRAY, bg=T.BG2).pack(anchor=tk.W)

    def get_loadout(self) -> tuple:
        if not self._arm_configs:
            from sc_mining.data.equipment import ALL_LASER_NAMES
            return ALL_LASER_NAMES[0], []
        cfg = self._arm_configs[self._sel_arm]
        modules = []
        for i, var in enumerate(cfg["slot_vars"]):
            name = var.get()
            if name == _NONE_SLOT:
                continue
            mod = MODULES.get(name)
            if mod and mod["type"] == "active":
                ev = cfg["slot_enabled_vars"]
                if i < len(ev) and not ev[i].get():
                    continue
            modules.append(name)
        return cfg["laser_var"].get(), modules
