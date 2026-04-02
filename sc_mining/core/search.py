import re


def find_best(signal_raw: str, rocks: list[dict]) -> dict | None:
    """Return the single closest mineral match for a given scan signal value.

    Args:
        signal_raw: Raw string from the input field (e.g. "12810" or "12,810").
        rocks: List of rock dicts as returned by loader.load_rocks().

    Returns:
        Dict with keys: name, rarity, level, val, diff
        or None if rocks list is empty or signal cannot be parsed.
    """
    digits = re.sub(r"[^\d]", "", signal_raw)
    if not digits:
        return None

    signal = int(digits)
    best = None
    best_diff = float("inf")

    for rock in rocks:
        for i, val in enumerate(rock["vals"]):
            diff = abs(val - signal)
            if diff < best_diff:
                best_diff = diff
                best = {
                    "name": rock["name"],
                    "rarity": rock["rarity"],
                    "level": i + 1,
                    "val": val,
                    "diff": diff,
                }

    return best
