# Mining equipment data.
# Source: starcitizen.tools (July 2025), finder.cstone.space
#
# Laser modifier fields (resistance, instability, charge_rate):
#   Raw wiki values divided by 100 → stored as actual %.
#   e.g., wiki "-3,000" → -30.0 (percent modifier to base stat)
#   Positive resistance = makes rock harder. Negative = easier.
#
# Module modifier fields: stored directly as % (wiki already shows plain %).
#   "power"      = % change to laser max power during effect
#   "resistance" = % change to deposit resistance during effect
#   "charge_rate"= % change to optimal charge rate
#   "instability"= % change to laser instability
#   "inert"      = % change to inert material filter
#   "shatter"    = % change to shatter damage risk
#   "window"     = % change to optimal charge window size
#
# Values marked with # EST are community-estimated; not confirmed from wiki infobox.

LASERS: dict[str, dict] = {
    # ── Size 1 ────────────────────────────────────────────────────────────────
    "Arbor MH1": {
        "size": "S1", "power_min": 94, "power_max": 1890, "slots": 1,
        "resistance": 25.0, "instability": -35.0, "charge_rate": 0.0,
        "charge_size": 40.0, "inert": 30.0,
    },
    "Lancet MH1": {
        "size": "S1", "power_min": 504, "power_max": 2520, "slots": 1,
        "resistance": 0.0, "instability": -10.0, "charge_rate": 40.0,
        "charge_size": -60.0, "inert": 30.0,
    },
    "Hofstede-S1": {
        "size": "S1", "power_min": 105, "power_max": 2100, "slots": 1,
        "resistance": -30.0, "instability": 10.0, "charge_rate": 20.0,
        "charge_size": 60.0, "inert": 30.0,
    },
    "Impact I": {
        "size": "S1", "power_min": 420, "power_max": 2100, "slots": 2,
        "resistance": 10.0, "instability": -10.0, "charge_rate": -40.0,
        "charge_size": 20.0, "inert": 30.0,
    },
    "Pitman": {
        "size": "S1", "power_min": 630, "power_max": 3150, "slots": 2,  # bespoke – Golem only, not sold separately
        "resistance": 25.0, "instability": 35.0, "charge_rate": -40.0,
        "charge_size": 40.0, "inert": 40.0,
    },
    "Helix I": {
        "size": "S1", "power_min": 630, "power_max": 3150, "slots": 2,
        "resistance": -30.0, "instability": 0.0, "charge_rate": 0.0,
        "charge_size": -40.0, "inert": 30.0,
    },
    "Klein-S1": {
        "size": "S1", "power_min": 378, "power_max": 2520, "slots": 0,
        "resistance": -45.0, "instability": 35.0, "charge_rate": 0.0,
        "charge_size": 20.0, "inert": 30.0,
    },
    # ── Size 2 ────────────────────────────────────────────────────────────────
    "Arbor MH2": {
        "size": "S2", "power_min": 120, "power_max": 2400, "slots": 2,
        "resistance": 25.0, "instability": -35.0, "charge_rate": 0.0,
        "charge_size": 40.0, "inert": 40.0,
    },
    "Lancet MH2": {
        "size": "S2", "power_min": 900, "power_max": 3600, "slots": 2,
        "resistance": 0.0, "instability": -10.0, "charge_rate": 40.0,
        "charge_size": -60.0, "inert": 40.0,
    },
    "Hofstede-S2": {
        "size": "S2", "power_min": 336, "power_max": 3360, "slots": 2,
        "resistance": -30.0, "instability": 10.0, "charge_rate": 20.0,
        "charge_size": 60.0, "inert": 40.0,
    },
    "Impact II": {
        "size": "S2", "power_min": 840, "power_max": 3360, "slots": 3,
        "resistance": 10.0, "instability": -10.0, "charge_rate": -40.0,
        "charge_size": 20.0, "inert": 40.0,
    },
    "Helix II": {
        "size": "S2", "power_min": 1020, "power_max": 4080, "slots": 3,
        "resistance": -30.0, "instability": 0.0, "charge_rate": 0.0,
        "charge_size": -40.0, "inert": 40.0,
    },
    "Klein-S2": {
        "size": "S2", "power_min": 720, "power_max": 3600, "slots": 1,
        "resistance": -45.0, "instability": 35.0, "charge_rate": 0.0,
        "charge_size": 20.0, "inert": 40.0,
    },
    # ── Size 0 (ROC / ATLS / ROC-DS — excluded from feasibility score) ────────
    "Arbor MHV": {
        "size": "S0", "power_min": 0, "power_max": 0, "slots": 1,
        "resistance": 0.0, "instability": -40.0, "charge_rate": 0.0,
    },
    "S0 Helix": {
        "size": "S0", "power_min": 0, "power_max": 1, "slots": 1,
        "resistance": 0.0, "instability": 0.0, "charge_rate": 20.0,
    },
    "S00 Hofstede": {
        "size": "S0", "power_min": 0, "power_max": 0, "slots": 1,
        "resistance": -40.0, "instability": 30.0, "charge_rate": 20.0,
    },
}

MODULES: dict[str, dict] = {
    # ── Active modules ─────────────────────────────────────────────────────────
    "Surge": {
        "type": "active", "uses": 7, "duration": 15,
        "resistance": -15.5, "power": 50.0,
        "instability": 0.0, "charge_rate": 0.0, "inert": 0.0, "shatter": 0.0, "window": 10.0,
    },
    "Rime": {
        "type": "active", "uses": 10, "duration": 20,
        "resistance": -24.8, "power": -15.0,
        "instability": 0.0, "charge_rate": 0.0, "inert": 0.0, "shatter": -10.0, "window": 0.0,
    },
    "Lifeline": {
        "type": "active", "uses": 3, "duration": 15,
        "resistance": 0.0, "power": 0.0,
        "instability": -20.0, "charge_rate": 60.0, "inert": 0.0, "shatter": 0.0, "window": 0.0,
    },
    "Brandt": {
        "type": "active", "uses": 5, "duration": 60,
        "resistance": 15.5, "power": 35.0,
        "instability": 0.0, "charge_rate": 0.0, "inert": 0.0, "shatter": -30.0, "window": 0.0,
    },
    "Forel": {
        "type": "active", "uses": 6, "duration": 60,
        "resistance": 15.5, "power": 0.0,
        "instability": 0.0, "charge_rate": 0.0, "inert": 0.0, "shatter": -60.0, "window": 0.0,
    },
    "Stampede": {
        "type": "active", "uses": 6, "duration": 30,
        "resistance": 0.0, "power": 35.0,
        "instability": -10.0, "charge_rate": 0.0, "inert": 0.0, "shatter": -10.0, "window": 0.0,
    },
    "Optimum": {
        "type": "active", "uses": 5, "duration": 60,
        "resistance": 0.0, "power": -15.0,
        "instability": -10.0, "charge_rate": 0.0, "inert": 0.0, "shatter": -80.0, "window": 0.0,
    },
    "Torpid": {
        "type": "active", "uses": 5, "duration": 60,
        "resistance": 0.0, "power": 0.0,
        "instability": 0.0, "charge_rate": -60.0, "inert": 0.0, "shatter": 0.0, "window": 60.0,
    },
    # ── Passive modules ────────────────────────────────────────────────────────
    "Rieger": {
        "type": "passive", "uses": None, "duration": None,
        "resistance": 0.0, "power": 15.0, "instability": 0.0,
        "charge_rate": 0.0, "inert": 0.0, "shatter": 0.0, "window": -10.0,
    },
    "Rieger-C2": {
        "type": "passive", "uses": None, "duration": None,
        "resistance": 0.0, "power": 20.0, "instability": 0.0,
        "charge_rate": 0.0, "inert": 0.0, "shatter": 0.0, "window": -3.0,
    },
    "Rieger-C3": {
        "type": "passive", "uses": None, "duration": None,
        "resistance": 0.0, "power": 25.0, "instability": 0.0,
        "charge_rate": 0.0, "inert": 0.0, "shatter": 0.0, "window": -1.0,
    },
    "Vaux": {
        "type": "passive", "uses": None, "duration": None,
        "resistance": 0.0, "power": 0.0, "instability": 0.0,
        "charge_rate": -20.0, "inert": 0.0, "shatter": 0.0, "window": 0.0,
    },
    "Vaux-C2": {
        "type": "passive", "uses": None, "duration": None,
        "resistance": 0.0, "power": 0.0, "instability": 0.0,
        "charge_rate": -15.0, "inert": 0.0, "shatter": 0.0, "window": 0.0,
    },
    "Vaux-C3": {
        "type": "passive", "uses": None, "duration": None,
        "resistance": 0.0, "power": 0.0, "instability": 0.0,
        "charge_rate": -5.0, "inert": 0.0, "shatter": 0.0, "window": 0.0,
    },
    "Torrent": {
        "type": "passive", "uses": None, "duration": None,
        "resistance": 0.0, "power": 0.0, "instability": -10.0,
        "charge_rate": 0.0, "inert": 0.0, "shatter": 0.0, "window": 30.0,
    },
    "Torrent II": {
        "type": "passive", "uses": None, "duration": None,
        "resistance": 0.0, "power": 0.0, "instability": -3.0,
        "charge_rate": 0.0, "inert": 0.0, "shatter": 0.0, "window": 35.0,
    },
    "Torrent III": {
        "type": "passive", "uses": None, "duration": None,
        "resistance": 0.0, "power": 0.0, "instability": -1.0,
        "charge_rate": 0.0, "inert": 0.0, "shatter": 0.0, "window": 45.0,
    },
    "Focus": {
        "type": "passive", "uses": None, "duration": None,
        "resistance": -15.0, "power": 0.0,
        "instability": 0.0, "charge_rate": 0.0, "inert": 0.0, "shatter": 0.0, "window": 30.0,
    },
    "Focus II": {
        "type": "passive", "uses": None, "duration": None,
        "resistance": -10.0, "power": 0.0,
        "instability": 0.0, "charge_rate": 0.0, "inert": 0.0, "shatter": 0.0, "window": 37.0,
    },
    "Focus III": {
        "type": "passive", "uses": None, "duration": None,
        "resistance": -5.0, "power": 0.0,
        "instability": 0.0, "charge_rate": 0.0, "inert": 0.0, "shatter": 0.0, "window": 40.0,
    },
    "XTR": {
        "type": "passive", "uses": None, "duration": None,
        "resistance": 0.0, "power": -15.0, "instability": 0.0,
        "charge_rate": 0.0, "inert": -5.0, "shatter": 0.0, "window": 15.0,
    },
    "XTR-L": {
        "type": "passive", "uses": None, "duration": None,
        "resistance": 0.0, "power": -10.0, "instability": 0.0,
        "charge_rate": 0.0, "inert": -5.75, "shatter": 0.0, "window": 22.0,
    },
    "XTR-XL": {
        "type": "passive", "uses": None, "duration": None,
        "resistance": 0.0, "power": -5.0, "instability": 0.0,
        "charge_rate": 0.0, "inert": -6.0, "shatter": 0.0, "window": 25.0,
    },
    "FLTR": {
        "type": "passive", "uses": None, "duration": None,
        "resistance": 0.0, "power": 0.0, "instability": 0.0,
        "charge_rate": 0.0, "inert": -20.0, "shatter": 0.0, "window": 0.0,
    },
    "FLTR-L": {
        "type": "passive", "uses": None, "duration": None,
        "resistance": 0.0, "power": 0.0, "instability": 0.0,
        "charge_rate": 0.0, "inert": -23.0, "shatter": 0.0, "window": 0.0,
    },
    "FLTR-XL": {
        "type": "passive", "uses": None, "duration": None,
        "resistance": 0.0, "power": 0.0, "instability": 0.0,
        "charge_rate": 0.0, "inert": -24.0, "shatter": 0.0, "window": 0.0,
    },
}

# Ordered name lists for UI dropdowns
LASER_NAMES_S1 = [n for n, d in LASERS.items() if d["size"] == "S1"]
LASER_NAMES_S2 = [n for n, d in LASERS.items() if d["size"] == "S2"]
LASER_NAMES_S0 = [n for n, d in LASERS.items() if d["size"] == "S0"]
ALL_LASER_NAMES = LASER_NAMES_S1 + LASER_NAMES_S2 + LASER_NAMES_S0

# Keyed by size string for arm-specific dropdown filtering
LASER_NAMES_BY_SIZE: dict[str, list[str]] = {
    "S0": LASER_NAMES_S0,
    "S1": LASER_NAMES_S1,
    "S2": LASER_NAMES_S2,
}

ACTIVE_MODULE_NAMES = [n for n, d in MODULES.items() if d["type"] == "active"]
PASSIVE_MODULE_NAMES = [n for n, d in MODULES.items() if d["type"] == "passive"]
ALL_MODULE_NAMES = ACTIVE_MODULE_NAMES + PASSIVE_MODULE_NAMES
