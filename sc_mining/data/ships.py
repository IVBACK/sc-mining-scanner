"""Mining ship definitions for the equipment panel.

Each ship has one or more laser arms.  An arm specifies:
  name       – display name for the arm / turret
  laser_size – "S1" | "S2"  (constrains the laser dropdown to matching sizes)

Silhouette drawing data (top-down view) lives in equipment_panel.py as it
depends on Tkinter Canvas — we keep pure data here.
"""

SHIPS: dict[str, dict] = {
    "Prospector": {
        "manufacturer": "MISC",
        "description": "Solo  ·  1× S1 laser",
        "arms": [
            {"name": "Nose", "laser_size": "S1"},
        ],
    },
    "Golem": {
        "manufacturer": "DRAK",
        "description": "Solo  ·  1× S1 laser (Pitman, bespoke)",
        "arms": [
            {"name": "Bow", "laser_size": "S1", "bespoke": "Pitman"},
        ],
    },
    "MOLE": {
        "manufacturer": "Argo",
        "description": "1–4 crew  ·  3× S2 lasers",
        "arms": [
            {"name": "Center",    "laser_size": "S2"},
            {"name": "Port",      "laser_size": "S2"},
            {"name": "Starboard", "laser_size": "S2"},
        ],
    },
}

SHIP_NAMES: list[str] = list(SHIPS.keys())
