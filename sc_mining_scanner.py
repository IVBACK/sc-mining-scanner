import tkinter as tk
from tkinter import ttk
import os, re

# ── Tema ─────────────────────────────────────────────────────────────────────
BG     = "#0d1117"
BG2    = "#161b22"
ORANGE = "#e8a020"
GOLD   = "#f0c040"
WHITE  = "#e0e0e0"
GRAY   = "#666680"
GREEN  = "#4ccc70"
RED    = "#e04040"
CYAN   = "#44aadd"
RARE_CLR = {
    "Common":    "#888899",
    "Uncommon":  "#44aadd",
    "Rare":      "#aa44ff",
    "Epic":      "#ff8800",
    "Legendary": "#ffdd00",
}

# ── Veri ─────────────────────────────────────────────────────────────────────
RARITIES = ("Common", "Uncommon", "Rare", "Epic", "Legendary")

def load_rocks(path):
    rocks = []
    if not os.path.exists(path):
        return rocks
    with open(path, encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line or line.startswith("─") or line.startswith("RockName"):
                continue
            rarity = None
            for r in RARITIES:
                if f" {r} " in f" {line} ":
                    rarity = r
                    break
            if not rarity:
                continue
            idx  = line.index(rarity)
            name = line[:idx].strip()
            rest = line[idx + len(rarity):].split()
            if len(rest) < 6:
                continue
            try:
                vals = list(map(int, rest[:6]))
            except ValueError:
                continue
            rocks.append({"name": name, "rarity": rarity, "vals": vals})
    return rocks

BASE_DIR  = os.path.dirname(os.path.abspath(__file__))
DATA_FILE = os.path.join(BASE_DIR, "star_citizen_mining_rocks.txt")
ROCKS     = load_rocks(DATA_FILE)
LEVELS    = ["1", "2", "3", "4", "5", "6"]

# ── Arama ─────────────────────────────────────────────────────────────────────
def search(signal_raw, tolerance):
    try:
        signal = int(re.sub(r"[^\d]", "", signal_raw))
    except (ValueError, TypeError):
        return []
    results = []
    for rock in ROCKS:
        for i, val in enumerate(rock["vals"]):
            diff = abs(val - signal)
            pct  = diff / val * 100 if val else 0
            if pct <= tolerance:
                results.append({
                    "name": rock["name"], "rarity": rock["rarity"],
                    "level": i + 1, "val": val, "diff": diff, "pct": pct,
                })
    results.sort(key=lambda x: x["diff"])
    return results

# ── Ana uygulama ──────────────────────────────────────────────────────────────
class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("SC Mining Scanner")
        self.geometry("680x560")
        self.configure(bg=BG)
        self.resizable(True, True)

        self._build_header()
        self._build_input()
        self._build_results()
        self._build_footer()

    def _build_header(self):
        f = tk.Frame(self, bg=BG, pady=12)
        f.pack(fill=tk.X)
        tk.Label(f, text="◈  SC MINING SCANNER  ◈",
                 font=("Courier", 16, "bold"), fg=ORANGE, bg=BG).pack()
        tk.Label(f, text="Enter the INST signal value to identify the mineral",
                 font=("Courier", 8), fg=GRAY, bg=BG).pack()

    def _build_input(self):
        outer = tk.Frame(self, bg=BG2, pady=12)
        outer.pack(fill=tk.X, padx=20, pady=(0, 8))

        row1 = tk.Frame(outer, bg=BG2)
        row1.pack(pady=(0, 8))
        tk.Label(row1, text="INST:", font=("Courier", 13, "bold"),
                 fg=GOLD, bg=BG2).pack(side=tk.LEFT, padx=(14, 8))
        self.entry_var = tk.StringVar()
        e = tk.Entry(row1, textvariable=self.entry_var,
                     font=("Courier", 18, "bold"), fg=WHITE,
                     bg="#1e2530", insertbackground=ORANGE,
                     relief=tk.FLAT, width=11, justify=tk.CENTER)
        e.pack(side=tk.LEFT)
        e.bind("<Return>", lambda _: self._do_search())
        e.focus_set()
        tk.Button(row1, text="SCAN ▶",
                  font=("Courier", 11, "bold"), fg=BG, bg=ORANGE,
                  activebackground=GOLD, relief=tk.FLAT, padx=14, pady=6,
                  command=self._do_search).pack(side=tk.LEFT, padx=(12, 0))

        row2 = tk.Frame(outer, bg=BG2)
        row2.pack()
        tk.Label(row2, text="TOLERANCE:", font=("Courier", 9),
                 fg=GRAY, bg=BG2).pack(side=tk.LEFT, padx=(14, 6))
        self.tol_var   = tk.IntVar(value=5)
        self.tol_label = tk.Label(row2, text="5%", font=("Courier", 9, "bold"),
                                   fg=ORANGE, bg=BG2, width=4)
        self.tol_label.pack(side=tk.RIGHT, padx=(0, 14))
        tk.Scale(row2, from_=0, to=20, orient=tk.HORIZONTAL,
                 variable=self.tol_var, showvalue=False,
                 bg=BG2, fg=ORANGE, troughcolor="#333355",
                 highlightthickness=0, length=220,
                 command=lambda v: self.tol_label.config(text=f"{v}%")
                 ).pack(side=tk.LEFT)

    def _build_results(self):
        f = tk.Frame(self, bg=BG)
        f.pack(fill=tk.BOTH, expand=True, padx=20, pady=(0, 6))

        style = ttk.Style(self)
        style.theme_use("default")
        style.configure("SC.Treeview", background=BG2, foreground=WHITE,
                        rowheight=27, fieldbackground=BG2, font=("Courier", 10))
        style.configure("SC.Treeview.Heading", background="#1a2030",
                        foreground=GOLD, font=("Courier", 10, "bold"), relief=tk.FLAT)
        style.map("SC.Treeview",
                  background=[("selected", "#2a3550")],
                  foreground=[("selected", ORANGE)])

        cols = ("mineral", "nadirlik", "boyut", "deger", "fark")
        self.tree = ttk.Treeview(f, columns=cols, show="headings", style="SC.Treeview")
        hdrs = [("MINERAL", 178), ("RARITY", 110), ("SIZE", 70), ("VALUE", 90), ("DIFF", 110)]
        for col, (txt, w) in zip(cols, hdrs):
            self.tree.heading(col, text=txt)
            self.tree.column(col, width=w, anchor=tk.CENTER)

        sb = tk.Scrollbar(f, orient=tk.VERTICAL, command=self.tree.yview, bg=BG2)
        self.tree.configure(yscrollcommand=sb.set)
        sb.pack(side=tk.RIGHT, fill=tk.Y)
        self.tree.pack(fill=tk.BOTH, expand=True)

        for rarity, color in RARE_CLR.items():
            self.tree.tag_configure(rarity, foreground=color)
        self.tree.tag_configure("best", background="#1a2a1a")

    def _build_footer(self):
        self.status = tk.Label(self, text=f"{len(ROCKS)} minerals loaded.",
                               font=("Courier", 9), fg=GRAY, bg=BG, pady=6)
        self.status.pack()

    def _do_search(self):
        raw = self.entry_var.get().strip()
        if not raw:
            self.status.config(text="⚠  Enter a signal value.", fg=RED)
            return
        tol     = self.tol_var.get()
        results = search(raw, tol)

        for item in self.tree.get_children():
            self.tree.delete(item)

        if not results:
            self.status.config(
                text=f"✗  {raw} → no match within ±{tol}%", fg=RED)
            return

        for i, r in enumerate(results):
            tags = (r["rarity"], "best") if i == 0 else (r["rarity"],)
            self.tree.insert("", tk.END,
                values=(r["name"], r["rarity"], r["level"],
                        f"{r['val']:,}", f"±{r['diff']} ({r['pct']:.1f}%)"),
                tags=tags)

        best = results[0]
        self.status.config(
            text=f"✔  {best['name']} ({best['rarity']})  —  "
                 f"Size {best['level']}  —  Value {best['val']:,}",
            fg=GREEN)

if __name__ == "__main__":
    App().mainloop()
