# Companion mineral data per asteroid type.
# Source: starcitizen.tools/Asteroid + regolith.rocks/survey/rock_class community survey
#
# resistance / instability         : qualitative level confirmed by official wiki.
# resistance_med / instability_med : rough community average (Stanton baseline).
#                                    Used only for loadout difficulty estimation.
# cluster                          : rock count range per asteroid.
# main                             : minerals that can appear as primary or common companion.
# trace                            : rare/Epic minerals occasionally found in this type.

COMPANION_MAP: dict[str, dict] = {
    "C-Type": {
        "resistance":    "Low",
        "instability":   "Low",
        "resistance_med":  7,
        "instability_med": 27,
        "cluster": "1 – 12",
        "main":  ["Hephaestanite", "Bexalite", "Taranite", "Tungsten", "Titanium",
                  "Aluminum", "Corundum", "Copper", "Quartz", "Iron"],
        "trace": ["Quantainium", "Gold"],
        "notes": "Largest clusters (up to 12 rocks). Hephaestanite dominant.",
    },
    "E-Type": {
        "resistance":    "Med",
        "instability":   "Med",
        "resistance_med":  22,
        "instability_med": 34,
        "cluster": "1 – 5",
        "main":  ["Beryl", "Gold", "Tungsten", "Aluminum", "Titanium",
                  "Corundum", "Bexalite", "Taranite", "Quartz", "Copper", "Iron"],
        "trace": ["Quantainium"],
        "notes": "Beryl and Gold dominant.",
    },
    "I-Type": {
        "resistance":    "Low",
        "instability":   "Med",
        "resistance_med":  10,
        "instability_med": 34,
        "cluster": "1 – 5",
        "main":  ["Ice", "Hephaestanite", "Agricium", "Borase", "Taranite"],
        "trace": ["Bexalite", "Gold", "Riccite", "Stileron"],
        "notes": "Pyro only. Ice dominant. Agricium and Hephaestanite are economic targets.",
    },
    "M-Type": {
        "resistance":    "Med-High",
        "instability":   "High",
        "resistance_med":  20,
        "instability_med": 45,
        "cluster": "1 – 5",
        "main":  ["Agricium", "Gold", "Corundum", "Aluminum", "Titanium",
                  "Iron", "Copper", "Tungsten", "Quartz", "Ouratite"],
        "trace": ["Quantainium", "Bexalite", "Taranite", "Torite", "Lindinium", "Savrilium"],
        "notes": "Agricium dominant. High resistance and instability.",
    },
    "P-Type": {
        "resistance":    "Med",
        "instability":   "High",
        "resistance_med":  20,
        "instability_med": 41,
        "cluster": "1 – 5",
        "main":  ["Laranite", "Taranite", "Bexalite", "Aluminum", "Corundum",
                  "Copper", "Tungsten", "Titanium", "Iron", "Quartz"],
        "trace": ["Quantainium"],
        "notes": "Laranite dominant.",
    },
    "Q-Type": {
        "resistance":    "Low",
        "instability":   "Med",
        "resistance_med":  17,
        "instability_med": 31,
        "cluster": "1 – 5",
        "main":  ["Borase", "Laranite", "Corundum", "Aluminum", "Copper",
                  "Tungsten", "Titanium", "Bexalite", "Gold", "Taranite", "Quartz", "Iron"],
        "trace": ["Quantainium"],
        "notes": "Borase and Laranite dominant. Easy to crack.",
    },
    "S-Type": {
        "resistance":    "Med",
        "instability":   "Med",
        "resistance_med":  23,
        "instability_med": 28,
        "cluster": "1 – 5",
        "main":  ["Beryl", "Aluminum", "Laranite", "Iron", "Titanium",
                  "Taranite", "Tungsten", "Bexalite", "Quartz", "Copper"],
        "trace": ["Quantainium", "Gold"],
        "notes": "Beryl and Laranite dominant.",
    },
}

# Reverse lookup: mineral name → ordered list of asteroid types that contain it.
# Built automatically from COMPANION_MAP so it never drifts.
MINERAL_TO_TYPES: dict[str, list[str]] = {}
for _atype, _data in COMPANION_MAP.items():
    for _min in _data.get("main", []) + _data.get("trace", []):
        MINERAL_TO_TYPES.setdefault(_min, []).append(_atype)
