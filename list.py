#!/usr/bin/env python3
"""list.py - publish a scored product/kit JSON to eBay via the Sell Inventory API.

SAFETY: dry-run by default. Prints every payload and the exact requests it WOULD
send, and touches the network zero times. Pass --live to actually call eBay.
Even --live defaults to SANDBOX (EBAY_ENV); production requires EBAY_ENV=production
AND --i-understand-production, so nothing hits the rehabilitated live account by
accident.

Flow (Inventory API):
  1) PUT  /sell/inventory/v1/inventory_item/{sku}   (create/replace SKU)
  2) POST /sell/inventory/v1/offer                  (create offer for SKU)
  3) POST /sell/inventory/v1/offer/{offerId}/publish

Creds come from .env (never hardcode). Sell APIs need a USER OAuth token; we mint a
short-lived access token from EBAY_REFRESH_TOKEN, or reuse EBAY_OAUTH_TOKEN if set.

Usage:
    python list.py snorkel_care_kit.json                 # dry-run (default)
    python list.py snorkel_care_kit.json --live          # sandbox, real calls
    python list.py snorkel_care_kit.json --sku KIT-SNORKEL-01 --qty 1
"""

import argparse
import base64
import json
import os
import sys
import time
from pathlib import Path

from dotenv import dotenv_values


# ---------- env / config ----------

def _load_cfg(path):
    """Config from the process environment, then .env layered on top.

    Why both: on the Windows box the credentials live in .env. In a cloud
    session there IS no .env (it is gitignored, and the container is
    rebuilt from a fresh clone every time), so the only way to supply
    credentials is real environment variables. Reading dotenv_values()
    alone meant every script died with "Missing EBAY_APP_ID" in any
    environment that had the credentials configured properly but no file.

    .env wins where it sets a NON-EMPTY value, so the local machine keeps
    behaving exactly as before. Blank entries in .env (EBAY_OAUTH_TOKEN=)
    are skipped rather than blanking out a real environment variable.
    """
    cfg = {k: v for k, v in os.environ.items()}
    for k, v in dotenv_values(path).items():
        if v not in (None, ""):
            cfg[k] = v
    _expand_b64(cfg)
    return cfg


def _expand_b64(cfg):
    """Let any credential be supplied base64-encoded as <NAME>_B64.

    WHY THIS EXISTS, and it is not convenience. An eBay refresh token looks like
    `v^1.1#i^1#p^3#...` and carries six '#' characters. Claude Code's cloud
    environment-variable box parses in .env format, where an unquoted '#' starts a
    comment, so the stored value was silently truncated to `v^1.1`, 5 characters of 96.
    eBay then answers `400: invalid_grant`, which reads exactly like an expired or
    revoked token rather than a delivery failure, and cost a full debugging session.

    Quoting is the documented fix and it did not stick in that UI. So stop fighting the
    parser: base64's alphabet is A-Za-z0-9+/= and contains no '#', no quote and no
    whitespace, which means there is nothing left for ANY .env-style parser to mangle.

    Rules, deliberately narrow:
      * SCOPED TO EBAY_* ON PURPOSE. cfg starts as the WHOLE process environment, so an
        unrelated tool's FOO_B64 must never be able to hard-exit every script in this
        repo. Caught by the cloud session's independent implementation of this same
        function on 2026-08-05; the first version here was unscoped and would have taken
        the store offline over some other program's environment variable.
      * <NAME> already set to a non-empty value wins, with ONE evidence-based exception
        below. The encoded form is a fallback for environments that cannot carry the raw
        value, never a general override.
      * THE EXCEPTION, added 2026-09-22 after this rule took the store offline: if the
        raw value is a STRICT TRUNCATED PREFIX of the decoded one, the decoded one wins
        and a warning is printed. "Non-empty" was standing in for "good", and a value
        mangled by the parser this function exists to defeat is non-empty and bad.
        MEASURED, not hypothetical: EBAY_PRODUCTION_REFRESH_TOKEN held `v^1.1`, 5 chars
        of 96, while EBAY_PRODUCTION_REFRESH_TOKEN_B64 beside it held the whole token.
        The broken value won, every user-token script in the repo died on
        `400: invalid_grant`, and store_status.py reported UNKNOWN across all three
        lines. The cure was already in the environment and this rule was refusing it.
        The test is deliberately narrow so it CANNOT misfire: a healthy raw value is
        never a strict prefix of the same credential, a different credential is not a
        prefix either, and where no _B64 exists nothing changes. The Windows .env path
        is untouched.
      * A _B64 that does not decode is a hard exit, not a skip. A silently ignored
        credential reproduces the exact failure mode this function exists to end: a
        missing token wearing the costume of a wrong one.
      * The decoded value is stripped, because a trailing newline survives base64 and
        would be sent to eBay verbatim.
    """
    for k in [k for k in cfg if k.endswith("_B64") and k.startswith("EBAY_")]:
        base = k[: -len("_B64")]
        existing = (cfg.get(base) or "").strip()
        raw = (cfg.get(k) or "").strip()
        if not raw:
            continue
        try:
            decoded = base64.b64decode(raw, validate=True).decode("utf-8").strip()
        except Exception as e:
            sys.exit(f"{k} is set but does not decode as base64 utf-8: {e}. "
                     f"Refusing to continue with {base} unset, because a skipped "
                     f"credential looks identical to a wrong one.")
        if existing:
            if not (decoded.startswith(existing) and len(decoded) > len(existing)):
                continue                      # a real raw value: unchanged, it wins
            print(f"WARNING: {base} is set to {len(existing)} characters which are a "
                  f"truncated prefix of the {len(decoded)}-character value in {k}. That "
                  f"is the .env '#' truncation {k} exists to defeat, so {k} is being "
                  f"used. Fix the environment variable at source.", file=sys.stderr)
        cfg[base] = decoded


CFG = _load_cfg(Path(__file__).with_name(".env"))

HOSTS = {
    "sandbox":    "https://api.sandbox.ebay.com",
    "production": "https://api.ebay.com",
}
# Refresh grant narrows the token to the scopes requested here, so list BOTH:
# sell.inventory (create/publish listings) + sell.account (business policies).
OAUTH_SCOPE = ("https://api.ebay.com/oauth/api_scope/sell.inventory"
               " https://api.ebay.com/oauth/api_scope/sell.account"
               " https://api.ebay.com/oauth/api_scope/sell.analytics.readonly"
               " https://api.ebay.com/oauth/api_scope/sell.marketing")


def env_name():
    # Read EBAY_ENV directly (never env-scoped) to avoid recursion with cfg().
    return (CFG.get("EBAY_ENV") or "sandbox").strip().lower()


def cfg(key, required=False, default=None):
    """Env-scoped config: for env=production, EBAY_APP_ID resolves to
    EBAY_PRODUCTION_APP_ID if set, else falls back to plain EBAY_APP_ID.
    Lets one .env hold both sandbox (plain keys) and production (prefixed) so
    prod setup never clobbers the working sandbox creds."""
    v = ""
    if key.startswith("EBAY_") and key != "EBAY_ENV":
        scoped = f"EBAY_{env_name().upper()}_{key[len('EBAY_'):]}"
        v = (CFG.get(scoped) or "").strip()
    if not v:
        v = (CFG.get(key) or "").strip()
    if not v and required:
        sys.exit(f"Missing {key} in .env (copy .env.example -> .env and fill it).")
    return v or default


def base_url():
    e = env_name()
    if e not in HOSTS:
        sys.exit(f"EBAY_ENV must be sandbox|production, got '{e}'.")
    return HOSTS[e]


def fees_model():
    """Return (fvfPct, fvfFixed) from listings.json feesModel. NEVER hardcode these.

    WHY THIS EXISTS. Three scripts hardcoded 0.135 + 0.40 instead of reading the
    registry, so when the model was corrected to 0.1554 on 2026-08-03 the registry
    edit alone would have been cosmetic and every one of them would have kept
    computing margins 2 percentage points too generously. watchers_prep.py was the
    dangerous one: it evaluates the CLAUDE.md 6% offers-to-buyers floor, so a stale
    constant there authorizes discounts the store cannot actually afford.

    fvfPct is an EFFECTIVE rate on PRICE, not eBay's headline 13.5%. It folds in the
    tax-inclusive FVF basis and the INTERNATIONAL_FEE. Full derivation and the
    measurement caveats live in the feesModel `_note`. `python verify.py` re-measures
    it against Sell Finances and flags drift.

    Hard-exits rather than defaulting. A silent fallback to a wrong number is the
    exact failure this function was written to end.
    """
    p = Path(__file__).with_name("listings.json")
    try:
        m = json.loads(p.read_text(encoding="utf-8"))["feesModel"]
        return float(m["fvfPct"]), float(m["fvfFixed"])
    except (OSError, ValueError, KeyError, TypeError) as e:
        sys.exit(f"Cannot read feesModel from {p}: {e}. Refusing to guess a fee rate.")


def fees_basis(cat=None):
    """(fvf, intl, fixed_small, fixed, small_max) on eBay's TAX-INCLUSIVE fee basis.

    fees_model() folds one past average buyer tax (5.04%) into a rate on price. That is fine for
    a total, but it cannot say what ONE buyer costs, and a buyer's tax moves two things at once:
    the supplier's charge and eBay's fee basis. These are the unaveraged rates. Hard-exits
    rather than defaulting, for the same reason fees_model() does.

    cat: the listing's eBay category id. A category in feesModel.categoryFvf takes that rate
    instead of fvfBasisPct (Jewelry & Watches 15%, owner "yes" 2026-11-08). None gives the
    general rate, so a caller that cannot name the category reads the lower fee: pass it.
    """
    p = Path(__file__).with_name("listings.json")
    try:
        m = json.loads(p.read_text(encoding="utf-8"))["feesModel"]
        fvf = float(m["fvfBasisPct"])
        for c in m.get("categoryFvf") or []:
            if cat is not None and str(cat) in c["ids"]:
                fvf = float(c["fvfBasisPct"])
        return (fvf, float(m["intlFeeBasisPct"]), float(m["fvfFixedSmall"]),
                float(m["fvfFixed"]), float(m["smallOrderMax"]))
    except (OSError, ValueError, KeyError, TypeError) as e:
        sys.exit(f"Cannot read the fee basis from {p}: {e}. Refusing to guess a fee rate.")


def category_of(key_or_item):
    """A listing's eBay category id from its product file, by product key or eBay item id; None
    when no product file names one (the kits). For fees_basis(cat)."""
    d = Path(__file__).parent / "product data" / "products"
    p = d / f"{key_or_item}.json"
    files = [p] if p.exists() else sorted(d.glob("*.json"))
    for f in files:
        e = json.loads(f.read_text(encoding="utf-8")).get("ebay") or {}
        if f == p or str(e.get("itemId")) == str(key_or_item):
            return e.get("categoryId")
    return None


def net_at_tax(price, cost, tax, ad, qty=1, cat=None):
    """Net on ONE order of `qty` units at `price` each, when this buyer pays sales tax at `tax`
    (0.07 = 7%).

    cost is the supplier's item plus shipping BEFORE sales tax, per unit. The buyer's tax is
    added to it (AliExpress taxes the parcel by where it goes, and it goes to the buyer) and to
    eBay's fee basis, which is the order total plus that tax; the ad fee is charged on the same
    basis. The per-order fee is charged once per order. Every listing here ships free, so price
    is the whole sale. cat: the eBay category id (fees_basis).
    """
    fvf, intl, small, fixed, small_max = fees_basis(cat)
    sale = float(price) * qty
    basis = sale * (1 + tax)
    per_order = small if basis <= small_max else fixed
    return sale - (fvf + intl + float(ad)) * basis - per_order - float(cost) * qty * (1 + tax)


# ---------- SKU / payload builders (pure, no network) ----------

def make_sku(kit, override=None):
    if override:
        return override
    slug = "".join(c if c.isalnum() else "-" for c in kit.get("title", "item").lower())
    slug = "-".join(p for p in slug.split("-") if p)[:40].strip("-")
    return f"KIT-{slug}" if kit.get("type") == "bundle" else slug


def build_description(kit):
    """Minimal HTML from components; real copy lives in the drafted listing.
    Kept here so a headless publish still ships a sane description."""
    parts = kit.get("components") or []
    lis = "".join(f"<li>{c.get('title','')[:80]}</li>" for c in parts)
    color = kit.get("mouthpieceColor")
    note = f"<p>Mouthpiece color: {color}.</p>" if color else ""
    return (f"<h2>{kit.get('title','')}</h2>"
            f"<ul>{lis}</ul>{note}"
            "<p>Ships fast. Universal fit. Skin-safe silicone.</p>")


def build_inventory_item(kit, qty):
    imgs = [u for u in (kit.get("imageUrls") or []) if u.startswith("https://")]
    return {
        "availability": {"shipToLocationAvailability": {"quantity": qty}},
        "condition": "NEW",
        "product": {
            "title": kit.get("title", "")[:80],
            "description": build_description(kit),
            "aspects": {
                "Brand": ["Unbranded"],
                "MPN": ["Does Not Apply"],
                "Country/Region of Manufacture": ["China"],
            },
            "imageUrls": imgs[:24],
        },
    }


def build_offer(kit, sku, qty):
    price = (kit.get("score") or {}).get("plannedPrice")
    if price is None:
        sys.exit("kit.score.plannedPrice missing - score it first.")
    return {
        "sku": sku,
        "marketplaceId": "EBAY_US",
        "format": "FIXED_PRICE",
        "availableQuantity": qty,
        "categoryId": cfg("EBAY_CATEGORY_ID", default="1300"),
        "listingDescription": build_description(kit),
        "pricingSummary": {"price": {"value": f"{price:.2f}", "currency": "USD"}},
        "listingPolicies": {
            "fulfillmentPolicyId": cfg("EBAY_FULFILLMENT_POLICY_ID"),
            "paymentPolicyId": cfg("EBAY_PAYMENT_POLICY_ID"),
            "returnPolicyId": cfg("EBAY_RETURN_POLICY_ID"),
        },
        "merchantLocationKey": cfg("EBAY_MERCHANT_LOCATION_KEY"),
    }


# ---------- network (only reached on --live) ----------

_MINTED = {}   # one refresh per run: the daily message minted 5 at about 3.5 s each (2026-10-17)


def mint_access_token():
    import requests
    tok = cfg("EBAY_OAUTH_TOKEN")
    if tok:
        return tok
    tok, at = _MINTED.get("user", (None, 0))
    if tok and time.time() - at < 3600:   # eBay's user token lives 7200 s
        return tok
    refresh = cfg("EBAY_REFRESH_TOKEN", required=True)
    app = cfg("EBAY_APP_ID", required=True)
    cert = cfg("EBAY_CERT_ID", required=True)
    basic = base64.b64encode(f"{app}:{cert}".encode()).decode()
    r = requests.post(
        f"{base_url()}/identity/v1/oauth2/token",
        headers={"Authorization": f"Basic {basic}",
                 "Content-Type": "application/x-www-form-urlencoded"},
        data={"grant_type": "refresh_token", "refresh_token": refresh,
              "scope": OAUTH_SCOPE},
        timeout=30,
    )
    if r.status_code != 200:
        sys.exit(f"Token refresh failed {r.status_code}: {r.text}")
    _MINTED["user"] = (r.json()["access_token"], time.time())
    return _MINTED["user"][0]


def app_token():
    """APPLICATION token (client_credentials). Browse needs this, NOT the user token.

    Passing the user token to Browse returns 403, which reads exactly like the Akamai
    blocks documented elsewhere in this repo and sends you hunting a permissions problem
    that does not exist.

    Kept here rather than in each caller because the same twelve lines had been
    copy-pasted into six scripts. That is not just untidy: it meant a fix to one copy
    would never reach the other five, and three of the six were scratch probes nobody
    would think to update.
    """
    import requests
    app = cfg("EBAY_APP_ID", required=True)
    cert = cfg("EBAY_CERT_ID", required=True)
    basic = base64.b64encode(f"{app}:{cert}".encode()).decode()
    r = requests.post(
        f"{base_url()}/identity/v1/oauth2/token",
        headers={"Authorization": f"Basic {basic}",
                 "Content-Type": "application/x-www-form-urlencoded"},
        data={"grant_type": "client_credentials",
              "scope": "https://api.ebay.com/oauth/api_scope"},
        timeout=30,
    )
    if r.status_code != 200:
        sys.exit(f"client_credentials token failed {r.status_code}: {r.text[:200]}")
    return r.json()["access_token"]


def api(method, path, token, body=None):
    import requests

    # AUTONOMY WRITE GATE. Hooked here for the same reason video_guard is: this is where
    # the writes physically leave, so one edit covers every script that routes through
    # api() instead of 100 that each have to remember. See write_gate.py.
    #
    # INERT UNLESS UNATTENDED. The env check is first and costs nothing, so with a human
    # at the keyboard this function behaves byte-for-byte as it did before the gate
    # existed. That is deliberate: a feature for a future date must not add regression
    # risk to a live store today.
    #
    # AND IT FAILS CLOSED, WHICH IS THE OPPOSITE OF THE VIDEO GUARD ONE LINE BELOW. That
    # one is wrapped so it can never break a call, because the worst it prevents is a
    # re-attachable video. This one refuses the write if it cannot run, because an
    # unattended write whose margin and copy checks did not execute is precisely the
    # write that must not go out.
    if os.environ.get("WAVEBREAK_UNATTENDED", "").lower() in ("1", "true", "yes", "on"):
        import write_gate
        write_gate.check_call(method, path)

    # VIDEO GUARD. A PUT to an inventory item or group is a FULL REPLACE, and videoIds does
    # not dependably round-trip on GET, so the usual GET-then-PUT echo can omit a video the
    # listing actually carries. Hooking in here covers all 66 scripts that route through
    # api() with one edit instead of 66 divergent patches (re-counted 2026-09-22). It is
    # never allowed to break a call: a guard that can fail a publish is worse than the drop
    # it prevents. See
    # video_guard.py for why this is insurance against an UNPROVEN failure, not a fix for an
    # observed one.
    if str(method).upper() == "PUT" and body is not None:
        try:
            import video_guard
            body, note = video_guard.carry_video_forward(path, body)
            if note:
                print(f"  {note}")
        except Exception as e:
            print(f"  WARN video guard skipped ({type(e).__name__}: {e}). "
                  f"Re-check with video_audit.py after this run.")

    url = f"{base_url()}{path}"
    headers = {"Authorization": f"Bearer {token}",
               "Content-Type": "application/json",
               "Content-Language": "en-US"}
    # A read that times out or meets an eBay 5xx is tried twice more (2026-10-08: one 30s
    # timeout turned the whole morning's pricing check into "could not check"). Writes are
    # never retried: a write that timed out may have landed.
    tries = 3 if str(method).upper() == "GET" else 1
    for i in range(tries):
        try:
            r = requests.request(method, url, headers=headers,
                                 data=json.dumps(body) if body is not None else None,
                                 timeout=30)
        except (requests.Timeout, requests.ConnectionError):
            if i == tries - 1:
                raise
            time.sleep(5 * (i + 1))
            continue
        if r.status_code < 500 or i == tries - 1:
            break
        time.sleep(5 * (i + 1))
    ok = r.status_code < 300
    print(f"  {method} {path} -> {r.status_code}")
    if not ok:
        print(f"    {r.text[:500]}")
    return ok, (r.json() if r.text and r.headers.get("content-type","").startswith("application/json") else {})


# ---------- orchestration ----------

def main():
    ap = argparse.ArgumentParser(description="Publish a scored JSON to eBay (dry-run default)")
    ap.add_argument("kit", help="scored product/kit .json")
    ap.add_argument("--sku", default=None)
    ap.add_argument("--qty", type=int, default=1)
    ap.add_argument("--live", action="store_true", help="actually call eBay (else dry-run)")
    ap.add_argument("--i-understand-production", action="store_true",
                    help="required guard to allow EBAY_ENV=production")
    args = ap.parse_args()

    kit = json.loads(Path(args.kit).read_text(encoding="utf-8"))

    if (kit.get("score") or {}).get("verdict") != "GREEN":
        print(f"WARN verdict={ (kit.get('score') or {}).get('verdict') } (not GREEN).")

    sku = make_sku(kit, args.sku)
    item = build_inventory_item(kit, args.qty)
    offer = build_offer(kit, sku, args.qty)

    print(f"ENV     {env_name()}")
    print(f"SKU     {sku}")
    print(f"PRICE   ${(kit.get('score') or {}).get('plannedPrice')}")
    print(f"IMAGES  {len(item['product']['imageUrls'])}")

    if not args.live:
        print("\n--- DRY RUN (no network). Payloads below. Pass --live to send. ---")
        print("\n[1] PUT /sell/inventory/v1/inventory_item/%s" % sku)
        print(json.dumps(item, indent=2, ensure_ascii=False))
        print("\n[2] POST /sell/inventory/v1/offer")
        print(json.dumps(offer, indent=2, ensure_ascii=False))
        print("\n[3] POST /sell/inventory/v1/offer/{offerId}/publish")
        sys.exit(0)

    # live guards
    if env_name() == "production" and not args.i_understand_production:
        sys.exit("Refusing production without --i-understand-production.")

    token = mint_access_token()

    print("\n[1] create/replace inventory item")
    ok, _ = api("PUT", f"/sell/inventory/v1/inventory_item/{sku}", token, item)
    if not ok:
        sys.exit("Stopped: inventory_item failed.")

    print("[2] create offer")
    ok, resp = api("POST", "/sell/inventory/v1/offer", token, offer)
    if not ok:
        sys.exit("Stopped: offer create failed.")
    offer_id = resp.get("offerId")

    print(f"[3] publish offer {offer_id}")
    ok, resp = api("POST", f"/sell/inventory/v1/offer/{offer_id}/publish", token)
    if not ok:
        sys.exit("Stopped: publish failed.")

    print(f"\nPUBLISHED. listingId={resp.get('listingId')}  (env={env_name()})")


if __name__ == "__main__":
    main()
