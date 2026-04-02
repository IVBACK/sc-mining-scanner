"""UEX Corp API client with a simple 1-hour in-memory cache.

API reference: https://api.uexcorp.space/2.0/
Auth: Bearer token (set in config.json → "uex_api_token").

If the token is absent or the API call fails, all functions return None
silently so the rest of the UI degrades gracefully.
"""

import time
from typing import Optional

try:
    import requests as _requests
    _REQUESTS_AVAILABLE = True
except ImportError:
    _REQUESTS_AVAILABLE = False

_BASE_URL = "https://api.uexcorp.space/2.0"
_CACHE_TTL = 3600  # seconds

# { commodity_name_lower: {"id": int, "fetched": float} }
_id_cache: dict[str, dict] = {}
_id_cache_time: float = 0.0

# { commodity_id: {"price": float | None, "fetched": float} }
_price_cache: dict[int, dict] = {}


def _headers(token: str) -> dict:
    return {"Authorization": f"Bearer {token}", "Accept": "application/json"}


def _fetch_commodity_map(token: str) -> dict[str, int]:
    """Return {lowercase_name: id} for all commodities."""
    global _id_cache, _id_cache_time
    now = time.time()
    if _id_cache and (now - _id_cache_time) < _CACHE_TTL:
        return {k: v["id"] for k, v in _id_cache.items()}

    try:
        resp = _requests.get(
            f"{_BASE_URL}/commodities/",
            headers=_headers(token),
            timeout=10,
        )
        resp.raise_for_status()
        data = resp.json().get("data", [])
        result = {}
        for item in data:
            name = item.get("name", "")
            cid = item.get("id")
            if name and cid:
                result[name.lower()] = cid
        _id_cache = {k: {"id": v} for k, v in result.items()}
        _id_cache_time = now
        return result
    except Exception:
        return {}


def _fetch_price(token: str, commodity_id: int) -> Optional[float]:
    """Return the best sell price (aUEC/unit) for a commodity id."""
    now = time.time()
    cached = _price_cache.get(commodity_id)
    if cached and (now - cached["fetched"]) < _CACHE_TTL:
        return cached["price"]

    try:
        resp = _requests.get(
            f"{_BASE_URL}/commodities_prices/",
            params={"id_commodity": commodity_id},
            headers=_headers(token),
            timeout=10,
        )
        resp.raise_for_status()
        terminals = resp.json().get("data", [])
        prices = [
            t.get("price_sell", 0)
            for t in terminals
            if t.get("price_sell", 0) > 0
        ]
        price = max(prices) if prices else None
        _price_cache[commodity_id] = {"price": price, "fetched": now}
        return price
    except Exception:
        _price_cache[commodity_id] = {"price": None, "fetched": now}
        return None


def get_price(mineral_name: str, token: str) -> Optional[float]:
    """Return best sell price for a mineral name, or None on any failure.

    Args:
        mineral_name: Display name (e.g. "Quantainium").
        token: UEX API Bearer token.

    Returns:
        Float price in aUEC/unit, or None.
    """
    if not _REQUESTS_AVAILABLE or not token:
        return None

    commodity_map = _fetch_commodity_map(token)
    if not commodity_map:
        return None

    cid = commodity_map.get(mineral_name.lower())
    if cid is None:
        return None

    return _fetch_price(token, cid)


def clear_cache() -> None:
    """Flush all cached data (useful for testing or manual refresh)."""
    global _id_cache, _id_cache_time, _price_cache
    _id_cache = {}
    _id_cache_time = 0.0
    _price_cache = {}
