#!/usr/bin/env python3
"""Firebase Cloud Functions (2nd gen, Python) for the wavebreak8 live dashboard.

Event-driven, not polled:

  eBay Platform Notification (sale / revise / end / list)
        |  POST SOAP
        v
  ebay_notify()  -- verifies eBay's signature, then re-pulls a snapshot and
        |            writes it to Firestore  store/current
        v
  Firestore  ->  browser's onSnapshot listener repaints instantly

Functions:
  * store        GET /api/store        signed-in initial load / manual "Sync"
  * ebay_notify  POST /api/ebay-notify eBay's webhook (no user auth; verified by
                                       eBay signature instead)

Secrets (Secret Manager): EBAY_REFRESH_TOKEN, EBAY_APP_ID, EBAY_CERT_ID, EBAY_DEV_ID
"""

import base64
import hashlib
import json
import os
import re
from datetime import datetime, timezone

import requests
from firebase_admin import auth, firestore, initialize_app
from firebase_functions import https_fn

initialize_app()

# ---- eBay config (identifiers, not secrets) ----
EBAY_HOST = "https://api.ebay.com"
TRADING_URL = "https://api.ebay.com/ws/api.dll"
MARKETPLACE = "EBAY_US"
OAUTH_SCOPE = ("https://api.ebay.com/oauth/api_scope/sell.inventory"
               " https://api.ebay.com/oauth/api_scope/sell.account")

ACTIVE_FULFILLMENT = os.environ.get("EBAY_FULFILLMENT_POLICY_ID", "417882274022")
ACTIVE_PAYMENT = os.environ.get("EBAY_PAYMENT_POLICY_ID", "417870063022")
ACTIVE_RETURN = os.environ.get("EBAY_RETURN_POLICY_ID", "417870064022")
ACTIVE_LOCATION = os.environ.get("EBAY_MERCHANT_LOCATION_KEY", "WB8IL1")

ALLOWED_EMAILS = {e.strip().lower() for e in
                  os.environ.get("ALLOWED_EMAILS", "hugi.liron@gmail.com").split(",")
                  if e.strip()}

DOC = ("store", "current")  # Firestore collection/document


# ---------- eBay access ----------

def mint_token():
    basic = base64.b64encode(
        f"{os.environ['EBAY_APP_ID']}:{os.environ['EBAY_CERT_ID']}".encode()).decode()
    r = requests.post(
        f"{EBAY_HOST}/identity/v1/oauth2/token",
        headers={"Authorization": f"Basic {basic}",
                 "Content-Type": "application/x-www-form-urlencoded"},
        data={"grant_type": "refresh_token",
              "refresh_token": os.environ["EBAY_REFRESH_TOKEN"],
              "scope": OAUTH_SCOPE},
        timeout=30)
    r.raise_for_status()
    return r.json()["access_token"]


def rest(method, path, token):
    r = requests.request(method, f"{EBAY_HOST}{path}",
                         headers={"Authorization": f"Bearer {token}",
                                  "Content-Type": "application/json"}, timeout=30)
    return (r.status_code < 300,
            r.json() if r.text and "json" in r.headers.get("content-type", "") else {})


def trading(call, token, xml_inner):
    headers = {"X-EBAY-API-CALL-NAME": call, "X-EBAY-API-SITEID": "0",
               "X-EBAY-API-COMPATIBILITY-LEVEL": "1155",
               "X-EBAY-API-IAF-TOKEN": token, "Content-Type": "text/xml"}
    body = (f'<?xml version="1.0" encoding="utf-8"?>'
            f'<{call}Request xmlns="urn:ebay:apis:eBLBaseComponents">'
            f'<ErrorLanguage>en_US</ErrorLanguage><WarningLevel>High</WarningLevel>'
            f'{xml_inner}</{call}Request>')
    return requests.post(TRADING_URL, headers=headers,
                         data=body.encode("utf-8"), timeout=30).text


# ---------- parsing ----------

def xt(block, name):
    m = re.search(rf"<{name}\b[^>]*>(.*?)</{name}>", block, re.S)
    return m.group(1) if m else None


def unescape(s):
    if not s:
        return s
    return (s.replace("&amp;", "&").replace("&lt;", "<").replace("&gt;", ">")
             .replace("&quot;", '"').replace("&#39;", "'"))


def fetch_listings(token):
    inner = ("<ActiveList><Include>true</Include>"
             "<Pagination><EntriesPerPage>200</EntriesPerPage>"
             "<PageNumber>1</PageNumber></Pagination></ActiveList>")
    xml = trading("GetMyeBaySelling", token, inner)
    items = []
    for it in re.findall(r"<Item>(.*?)</Item>", xml, re.S):
        head = it.split("<Variations>")[0]
        sm = re.search(r"<SellingStatus>(.*?)</SellingStatus>", head, re.S)
        sell = sm.group(1) if sm else ""
        price = xt(sell, "CurrentPrice") or xt(head, "BuyItNowPrice") or "0"
        items.append({
            "id": xt(head, "ItemID"),
            "title": unescape(xt(head, "Title") or ""),
            "sku": xt(head, "SKU") or "",
            "price": float(price),
            "qty": int(xt(head, "QuantityAvailable") or xt(head, "Quantity") or 0),
            "sold": int(xt(sell, "QuantitySold") or 0),
            "watch": int(xt(head, "WatchCount") or 0),
            "nvar": len(re.findall(r"<Variation>", it)),
            "thumb": xt(head, "GalleryURL") or "",
            "url": xt(head, "ViewItemURL") or "",
            "has_sku": bool(xt(head, "SKU")),
        })
    return items


def fetch_policies(token):
    out = {}
    for path, key, idk, active in (
        ("fulfillment_policy", "fulfillmentPolicies", "fulfillmentPolicyId", ACTIVE_FULFILLMENT),
        ("payment_policy", "paymentPolicies", "paymentPolicyId", ACTIVE_PAYMENT),
        ("return_policy", "returnPolicies", "returnPolicyId", ACTIVE_RETURN),
    ):
        ok, resp = rest("GET", f"/sell/account/v1/{path}?marketplace_id={MARKETPLACE}", token)
        rows = [{"name": p.get("name"), "id": p.get(idk), "active": p.get(idk) == active}
                for p in (resp.get(key, []) if ok else [])]
        rows.sort(key=lambda r: not r["active"])
        out[path] = rows
    return out


def fetch_location(token):
    ok, resp = rest("GET", "/sell/inventory/v1/location?limit=100", token)
    out = []
    for l in (resp.get("locations", []) if ok else []):
        addr = (l.get("location") or {}).get("address") or {}
        out.append({"key": l.get("merchantLocationKey"),
                    "status": l.get("merchantLocationStatus"),
                    "city": addr.get("city"), "country": addr.get("country")})
    return out


def snapshot(reason="manual"):
    token = mint_token()
    listings = fetch_listings(token)
    return {
        "env": "production",
        "synced": datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC"),
        "reason": reason,                       # what triggered this refresh
        "active_location": ACTIVE_LOCATION,
        "listings": listings,
        "policies": fetch_policies(token),
        "location": fetch_location(token),
        "totals": {
            "count": len(listings),
            "sold": sum(i["sold"] for i in listings),
            "watch": sum(i["watch"] for i in listings),
            "inventory_value": round(sum(i["price"] * i["qty"] for i in listings), 2),
            "needs_sku": sum(0 if i["has_sku"] else 1 for i in listings),
        },
    }


def write_snapshot(reason):
    """Compute a fresh snapshot and push it to Firestore (fans out to browsers)."""
    snap = snapshot(reason)
    firestore.client().collection(DOC[0]).document(DOC[1]).set(snap)
    return snap


# ---------- helpers ----------

def _json(obj, status=200):
    return https_fn.Response(json.dumps(obj), status=status,
                             headers={"Content-Type": "application/json",
                                      "Cache-Control": "no-store"})


# ---------- HTTP: signed-in load / manual sync ----------

@https_fn.on_request(secrets=["EBAY_REFRESH_TOKEN", "EBAY_APP_ID", "EBAY_CERT_ID"])
def store(req: https_fn.Request) -> https_fn.Response:
    authz = req.headers.get("Authorization", "")
    if not authz.startswith("Bearer "):
        return _json({"error": "missing bearer token"}, 401)
    try:
        decoded = auth.verify_id_token(authz.split(" ", 1)[1])
    except Exception:
        return _json({"error": "invalid token"}, 401)
    if (decoded.get("email") or "").lower() not in ALLOWED_EMAILS:
        return _json({"error": "forbidden"}, 403)
    try:
        return _json(write_snapshot("manual"))
    except Exception as e:
        return _json({"error": f"snapshot failed: {e}"}, 500)


# ---------- HTTP: eBay Platform Notification webhook ----------

def verify_ebay_signature(soap_xml: str) -> bool:
    """Trading notification signature = Base64(MD5(Timestamp+DevID+AppID+CertID))."""
    ts = xt(soap_xml, "Timestamp")
    sig = xt(soap_xml, "NotificationSignature")
    if not ts or not sig:
        return False
    raw = f"{ts}{os.environ['EBAY_DEV_ID']}{os.environ['EBAY_APP_ID']}{os.environ['EBAY_CERT_ID']}"
    expect = base64.b64encode(hashlib.md5(raw.encode()).digest()).decode()
    # sig may carry namespace prefix text; compare the trailing token
    return sig.strip().endswith(expect)


@https_fn.on_request(secrets=["EBAY_REFRESH_TOKEN", "EBAY_APP_ID",
                              "EBAY_CERT_ID", "EBAY_DEV_ID"])
def ebay_notify(req: https_fn.Request) -> https_fn.Response:
    if req.method != "POST":
        return https_fn.Response("ok", status=200)   # health / validation ping
    body = req.get_data(as_text=True) or ""
    if not verify_ebay_signature(body):
        return https_fn.Response("bad signature", status=401)
    event = xt(body, "EventName") or "ebay-event"
    try:
        write_snapshot(f"ebay:{event}")
    except Exception as e:
        # still 200 so eBay doesn't spam-retry; log for inspection
        print(f"snapshot after {event} failed: {e}")
    return https_fn.Response("ok", status=200)
