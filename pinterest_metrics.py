#!/usr/bin/env python3
"""pinterest_metrics.py - read the store's Pinterest numbers. READ-ONLY.

One home for the reads the repo needs:
  totals(start, end)    account-level views/saves/clicks in ONE call (the daily gauge).
  pin_rows(start, end)  every pin, every board, with its own metrics (the experiment read).
  batch_start()         the date of the first pin posted through the API, for the goal floor.

Measured 2026-09-26 on this app (Standard access under review):
  GET /user_account/analytics answers 200 with {"all": {"summary_metrics": {...}}}, where
  IMPRESSION is the "views" the owner's goal counts.
  GET /pins/{id}/analytics answers 200 per pin with the same shape. The per-pin walk is slower
  (a request per pin) and is used only for the pin-layout experiment read, not daily.
NO em dashes anywhere (project rule).
"""
import datetime as dt
import json
from pathlib import Path

HERE = Path(__file__).parent
STATE = HERE / "docs" / "marketing" / "pinterest_posted.json"
API = "https://api.pinterest.com/v5"
METRICS = "IMPRESSION,SAVE,OUTBOUND_CLICK"


def _headers():
    from pinterest_auth import access_token
    return {"Authorization": "Bearer " + access_token()}


def totals(start, end):
    """Account summary between two dates. Raises on any HTTP failure, so the caller reads
    unknown rather than zero."""
    import requests
    r = requests.get(f"{API}/user_account/analytics", headers=_headers(),
                     params={"start_date": start.isoformat(), "end_date": end.isoformat(),
                             "metric_types": METRICS}, timeout=30)
    if r.status_code != 200:
        raise RuntimeError(f"user_account/analytics HTTP {r.status_code}: {r.text[:120]}")
    m = (r.json().get("all") or {}).get("summary_metrics") or {}
    return {"views": int(m.get("IMPRESSION") or 0), "saves": int(m.get("SAVE") or 0),
            "clicks": int(m.get("OUTBOUND_CLICK") or 0)}


def pin_rows(start, end):
    """[{board, pin, title, link, imp, save, click, error}] for every pin on every board.
    One request per board plus one per pin: fine for the experiment read, too slow for daily."""
    import requests
    h = _headers()
    bs = requests.get(f"{API}/boards", headers=h, params={"page_size": 100}, timeout=30)
    if bs.status_code != 200:
        raise RuntimeError(f"/boards HTTP {bs.status_code}: {bs.text[:120]}")
    rows = []
    for b in bs.json().get("items", []):
        pins = requests.get(f"{API}/boards/{b['id']}/pins", headers=h,
                            params={"page_size": 100}, timeout=30)
        if pins.status_code != 200:
            continue
        for p in pins.json().get("items", []):
            row = {"board": b.get("name") or "", "pin": p.get("id"),
                   "title": p.get("title") or "", "link": p.get("link"),
                   "imp": None, "save": None, "click": None, "error": ""}
            a = requests.get(f"{API}/pins/{p['id']}/analytics", headers=h,
                             params={"start_date": start.isoformat(),
                                     "end_date": end.isoformat(), "metric_types": METRICS},
                             timeout=30)
            if a.status_code == 200:
                m = (a.json().get("all") or {}).get("summary_metrics") or {}
                row.update(imp=int(m.get("IMPRESSION") or 0), save=int(m.get("SAVE") or 0),
                           click=int(m.get("OUTBOUND_CLICK") or 0))
            else:
                row["error"] = f"analytics HTTP {a.status_code}: {a.text[:80]}"
            rows.append(row)
    return rows


def batch_start():
    """The date of the first pin posted through the API (state entry via 'api-designs'), or
    None while no batch has run. The goal's 28-day exposure floor starts here."""
    try:
        posted = json.loads(STATE.read_text(encoding="utf-8"))["posted"]
    except (OSError, ValueError, KeyError):
        return None
    ts = [v.get("ts") for v in posted.values()
          if v.get("via") == "api-designs" and v.get("ts")]
    return dt.datetime.fromtimestamp(min(ts)).date() if ts else None
