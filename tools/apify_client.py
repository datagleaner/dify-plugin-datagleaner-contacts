"""Shared run-sync call: runs one Data Gleaner Actor on the user's own Apify account."""
from typing import Any

import httpx

API = "https://api.apify.com/v2/acts/{actor}/run-sync-get-dataset-items"
MAX_ITEMS = 200
DEFAULT_MAX_CHARGE_USD = 0.5


def split_list(value: Any) -> list[str]:
    """Newline- or comma-separated text to a de-duplicated list, order kept."""
    if not value:
        return []
    out: list[str] = []
    for part in str(value).replace(",", "\n").splitlines():
        part = part.strip()
        if part and part not in out:
            out.append(part)
    return out


def charge_cap(value: Any) -> float:
    """The user's spend cap for one run; missing or invalid falls back to the default."""
    try:
        cap = float(value)
    except (TypeError, ValueError):
        return DEFAULT_MAX_CHARGE_USD
    return cap if cap > 0 else DEFAULT_MAX_CHARGE_USD


def run_actor(token: str, actor: str, run_input: dict[str, Any], max_charge_usd: float) -> list[dict[str, Any]]:
    """Run the Actor and return its rows. Raises RuntimeError with a short message on failure."""
    try:
        response = httpx.post(
            API.format(actor=actor),
            params={"timeout": 240, "maxTotalChargeUsd": max_charge_usd, "limit": MAX_ITEMS},
            headers={"Authorization": f"Bearer {token}", "Content-Type": "application/json"},
            json=run_input,
            timeout=280,
        )
    except httpx.HTTPError as exc:
        raise RuntimeError(f"Could not reach Apify: {type(exc).__name__}") from exc
    if response.status_code in (401, 403):
        raise RuntimeError("Apify rejected the API token.")
    if response.status_code == 402:
        raise RuntimeError("Apify says the account has no credit or the spend cap was reached.")
    if response.status_code >= 400:
        raise RuntimeError(f"Apify returned HTTP {response.status_code}.")
    rows = response.json()
    return rows if isinstance(rows, list) else []
