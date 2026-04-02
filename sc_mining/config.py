import json
import os

_BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
_CONFIG_PATH = os.path.join(_BASE, "config.json")

_defaults = {"uex_api_token": "", "always_on_top": False, "scan_region": None}


def load() -> dict:
    if not os.path.exists(_CONFIG_PATH):
        return dict(_defaults)
    try:
        with open(_CONFIG_PATH, encoding="utf-8") as f:
            data = json.load(f)
        return {**_defaults, **data}
    except (json.JSONDecodeError, OSError):
        return dict(_defaults)


def save(cfg: dict) -> None:
    with open(_CONFIG_PATH, "w", encoding="utf-8") as f:
        json.dump(cfg, f, indent=4)
