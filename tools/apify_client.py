import re
import time
from typing import Any

import httpx

API = "https://api.apify.com/v2"
RUN_SECONDS = 240
WAIT_SECONDS = 280
PAGE_SIZE = 1000
DEFAULT_MAX_CHARGE_USD = 0.5
TERMINAL = {"SUCCEEDED", "FAILED", "ABORTED", "TIMED-OUT"}
STOPPED_EARLY = re.compile(
    r"[1-9][\d,]* not (processed|started)|not finished|not looked up|were not (crawled|used)|not pushed|stopped (before|\d+ s before)|raise the timeout",
    re.I,
)
STOPPED_AT_CAP = re.compile(r"stopped at", re.I)
CAP_HIT_ON_LAST_ITEM = re.compile(r"\b0 not (processed|started)|\b(\d+) of \2 names looked up", re.I)
TEAM_ACTOR = "datagleaner~team-page-contacts"
DEFAULT_PEOPLE_PER_DOMAIN = 25
SITES_NAMED = 20


def split_list(value: Any) -> list[str]:
    if not value:
        return []
    out: list[str] = []
    for part in str(value).replace(",", "\n").splitlines():
        part = part.strip()
        if part and part not in out:
            out.append(part)
    return out


def charge_cap(value: Any) -> float:
    try:
        cap = float(value)
    except (TypeError, ValueError):
        return DEFAULT_MAX_CHARGE_USD
    return cap if cap > 0 else DEFAULT_MAX_CHARGE_USD


def ended_early(message: str) -> bool:
    if STOPPED_EARLY.search(message):
        return True
    return bool(STOPPED_AT_CAP.search(message)) and not CAP_HIT_ON_LAST_ITEM.search(message)


def _people_held_back(client: httpx.Client, run: dict[str, Any], run_input: dict[str, Any]) -> bool:
    try:
        domains = _request(client, "GET", f"/key-value-stores/{run['defaultKeyValueStoreId']}/records/DOMAIN_SUMMARY")
        per_domain = run_input.get("maxPeoplePerDomain", DEFAULT_PEOPLE_PER_DOMAIN) or float("inf")
        return any((d.get("peoplePushed") or 0) < min(d.get("peopleFound") or 0, per_domain) for d in domains)
    except (RuntimeError, KeyError, TypeError, AttributeError, ValueError):
        return True


def _request(client: httpx.Client, method: str, path: str, **kwargs: Any) -> Any:
    try:
        response = client.request(method, f"{API}{path}", **kwargs)
    except httpx.HTTPError as exc:
        raise RuntimeError(f"Could not reach Apify: {type(exc).__name__}") from exc
    if response.status_code == 401:
        raise RuntimeError(
            "Apify rejected the API token. Copy it again from https://console.apify.com/settings/integrations."
        )
    if response.status_code in (402, 403):
        raise RuntimeError(
            "Apify refused to start the run. Check the account's plan and usage limit at "
            "https://console.apify.com/billing."
        )
    if response.status_code >= 400:
        raise RuntimeError(f"Apify returned HTTP {response.status_code}.")
    return response.json()


def run_actor(token: str, actor: str, run_input: dict[str, Any], max_charge_usd: float) -> tuple[list[dict[str, Any]], str]:
    page_url = f"https://apify.com/{actor.replace('~', '/')}"
    with httpx.Client(headers={"Authorization": f"Bearer {token}"}, timeout=90) as client:
        run = _request(
            client,
            "POST",
            f"/acts/{actor}/runs",
            params={"timeout": RUN_SECONDS, "maxTotalChargeUsd": max_charge_usd, "waitForFinish": 60},
            json=run_input,
        )["data"]
        run_url = f"https://console.apify.com/view/runs/{run['id']}"
        deadline = time.monotonic() + WAIT_SECONDS
        while run["status"] not in TERMINAL:
            if time.monotonic() > deadline:
                raise RuntimeError(f"The run is still going. Read its results at {run_url}")
            run = _request(client, "GET", f"/actor-runs/{run['id']}", params={"waitForFinish": 30})["data"]
        rows: list[dict[str, Any]] = []
        while True:
            page = _request(
                client,
                "GET",
                f"/datasets/{run['defaultDatasetId']}/items",
                params={"skipHidden": "true", "format": "json", "limit": PAGE_SIZE, "offset": len(rows)},
            )
            rows.extend(page)
            if len(page) < PAGE_SIZE:
                break
        reason = str(run.get("statusMessage") or "").split(" Next: ")[0].strip()
        cut = run["status"] != "SUCCEEDED" or ended_early(reason)
        if not cut and actor == TEAM_ACTOR and STOPPED_AT_CAP.search(reason):
            cut = _people_held_back(client, run, run_input)
    if not cut:
        return rows, ""
    if not rows:
        raise RuntimeError(f"The run gave no results. {reason} See {run_url}")
    return rows, f"The list was not finished. {reason} For long lists run it on Apify: {page_url}"


def summary(rows: list[dict[str, Any]], note: str) -> str:
    return f"{len(rows)} result row(s). {note}".strip()


def split_people(rows: list[dict[str, Any]]) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    people = [row for row in rows if row.get("personName")]
    missed = [
        {"site": row.get("domain") or row.get("input"), "status": row.get("status"), "reason": row.get("failureReason")}
        for row in rows
        if not row.get("personName")
    ]
    return people, missed


def team_summary(people: list[dict[str, Any]], missed: list[dict[str, Any]], note: str) -> str:
    text = summary(people, note)
    if not missed:
        return text
    named = ", ".join(str(m["site"]) for m in missed[:SITES_NAMED])
    more = f" and {len(missed) - SITES_NAMED} more" if len(missed) > SITES_NAMED else ""
    return f"{text} No person from {len(missed)} site(s), not billed: {named}{more}."
