"""Net stat summary for a mining laser + module loadout.

All values are direct sums of verified game data (modifier %).
No invented scoring formulas — raw numbers only so the player
can make their own judgement.

Stat fields (all in %):
  resistance   – rock resistance modifier  (negative = easier)
  instability  – laser instability         (negative = stabler)
  charge_rate  – optimal charge rate       (positive = fills faster)
  charge_size  – optimal charge window     (positive = wider window)
  inert        – inert material filter     (negative = less inert)
  power        – laser power modifier      (positive = more power, passive only)
  window       – optimal charge window     (same as charge_size on modules)
  shatter      – shatter damage risk       (negative = safer)
"""

from sc_mining.data.equipment import LASERS, MODULES

_STAT_KEYS = ("resistance", "instability", "charge_rate", "charge_size",
              "power", "window", "inert", "shatter")


def net_stats(laser_name: str, module_names: list[str]) -> dict:
    """Compute net stat modifiers for the given loadout.

    Passive modules always apply.  Active modules are listed separately
    so the UI can show them as situational.

    Returns:
        laser        – laser stats dict
        modules      – list of (name, mod_dict) for all modules
        passive_net  – dict of summed stats (laser + passive mods)
        active_mods  – list of (name, mod_dict) for active modules
        power_max    – laser.power_max
    """
    laser = LASERS.get(laser_name)
    if laser is None:
        raise KeyError(f"Unknown laser: {laser_name!r}")

    module_list = [(n, MODULES[n]) for n in module_names if n in MODULES]
    passive = [(n, m) for n, m in module_list if m["type"] == "passive"]
    active  = [(n, m) for n, m in module_list if m["type"] == "active"]

    # Net from laser + passive mods (always active)
    pnet: dict[str, float] = {}
    for key in _STAT_KEYS:
        base = laser.get(key, 0.0)
        pnet[key] = base + sum(m.get(key, 0.0) for _, m in passive)

    return {
        "laser":       laser,
        "modules":     module_list,
        "passive_net": pnet,
        "active_mods": active,
        "power_max":   laser["power_max"],
    }


def slot_limit(laser_name: str) -> int:
    """Return the number of module slots for the given laser."""
    laser = LASERS.get(laser_name)
    return laser["slots"] if laser else 0
