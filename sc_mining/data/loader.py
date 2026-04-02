import os
import re

RARITIES = ("Common", "Uncommon", "Rare", "Epic", "Legendary")

_BASE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def _find_data_file() -> str:
    candidates = [
        os.path.join(_BASE, "star_citizen_mining_rocks.txt"),
        os.path.join(_BASE, "data", "rocks.txt"),
    ]
    for p in candidates:
        if os.path.exists(p):
            return p
    return candidates[0]


def load_rocks() -> list[dict]:
    path = _find_data_file()
    if not os.path.exists(path):
        return []

    rocks = []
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
            idx = line.index(rarity)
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
