"""Shared visual constants for the SC Mining Scanner UI."""

# ── Colours ────────────────────────────────────────────────────────────────────
BG       = "#0d1117"   # main window background
BG2      = "#161b22"   # card / panel background
BG3      = "#1c2330"   # input field, treeview row background
BORDER   = "#2a3548"   # subtle border tint

ORANGE   = "#e8a020"   # primary accent (buttons, highlights)
GOLD     = "#f0c040"   # secondary accent (headings, labels)
WHITE    = "#e0e0e0"   # primary text
GRAY     = "#666680"   # muted / label text
GREEN    = "#4ccc70"   # success / Easy
YELLOW   = "#f0c040"   # warning / Medium
RED      = "#e04040"   # error / Hard
CYAN     = "#44aadd"   # info / Uncommon rarity

RARITY_COLORS = {
    "Common":    "#888899",
    "Uncommon":  "#44aadd",
    "Rare":      "#aa44ff",
    "Epic":      "#ff8800",
    "Legendary": "#ffdd00",
}

FEASIBILITY_COLORS = {
    "Easy":   GREEN,
    "Medium": YELLOW,
    "Hard":   RED,
}

RESISTANCE_LEVEL_COLORS = {
    "Low":      GREEN,
    "Med":      YELLOW,
    "Med-High": "#f08020",
    "High":     RED,
}

# ── Fonts ─────────────────────────────────────────────────────────────────────
FONT_MONO        = ("Courier", 10)
FONT_MONO_SM     = ("Courier", 9)
FONT_MONO_LG     = ("Courier", 12)
FONT_MONO_XL     = ("Courier", 18, "bold")
FONT_MONO_TITLE  = ("Courier", 15, "bold")
FONT_MONO_BOLD   = ("Courier", 10, "bold")
FONT_MONO_LABEL  = ("Courier", 11, "bold")

# ── Layout ────────────────────────────────────────────────────────────────────
PAD   = 10
PAD_H = 12
PAD_V = 8
