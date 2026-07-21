#!/usr/bin/env python3
"""policies.py - create the sandbox merchant location + business policies that an
eBay offer requires, then write their IDs into .env.

An offer (list.py step 2) needs four things that live on the seller account, not
the item:
  - merchantLocationKey       (where it ships from)
  - fulfillmentPolicyId       (shipping: carrier, cost, handling time)
  - paymentPolicyId           (how buyers pay)
  - returnPolicyId            (returns window / who pays return shipping)

This script creates each once and is idempotent: locations use PUT (create/replace),
policies use POST and, on a duplicate-name error, fall back to GET-by-name so re-runs
just reuse the existing IDs. Everything targets EBAY_ENV (sandbox by default).

Run:  python policies.py         # creates everything, writes IDs into .env
"""

import sys
from pathlib import Path

from dotenv import dotenv_values

import list as L  # reuse mint_access_token(), api(), base_url()

ENV_PATH = Path(__file__).with_name(".env")
MARKETPLACE = "EBAY_US"
CATEGORY_TYPES = [{"name": "ALL_EXCLUDING_MOTORS_VEHICLES"}]

LOCATION_KEY = "WB8IL1"


def scoped_key(key):
    # Prod writes EBAY_PRODUCTION_<x>; sandbox keeps plain key.
    if L.env_name() == "production" and key.startswith("EBAY_"):
        return f"EBAY_PRODUCTION_{key[len('EBAY_'):]}"
    return key


def env_update(pairs: dict):
    """Set/replace KEY=value lines in .env, preserving the rest."""
    lines = ENV_PATH.read_text(encoding="utf-8").splitlines()
    remaining = {scoped_key(k): v for k, v in pairs.items()}
    out = []
    for ln in lines:
        key = ln.split("=", 1)[0] if "=" in ln else None
        if key in remaining:
            out.append(f"{key}={remaining.pop(key)}")
        else:
            out.append(ln)
    for k, v in remaining.items():
        out.append(f"{k}={v}")
    ENV_PATH.write_text("\n".join(out) + "\n", encoding="utf-8")


def existing_location_key(token):
    """Return the merchantLocationKey of the first ENABLED location, else None."""
    ok, resp = L.api("GET", "/sell/inventory/v1/location?limit=100", token)
    if not ok:
        return None
    locs = resp.get("locations", [])
    for l in locs:
        if l.get("merchantLocationStatus") == "ENABLED":
            return l.get("merchantLocationKey")
    return locs[0].get("merchantLocationKey") if locs else None


def ensure_location(token):
    # Sandbox quirk: the create PUT can return a bogus 400 while the location is
    # actually created. So prefer an existing location; only PUT if none exist.
    key = existing_location_key(token)
    if key:
        print(f"    using existing location {key}")
        return key
    body = {
        "location": {"address": {
            "addressLine1": "HaMelacha St 1",
            "city": "Rosh Haayin",
            "stateOrProvince": "Center",
            "postalCode": "4853308",
            "country": "IL",
        }},
        "name": "wavebreak8 primary",
        "phone": "+972584016667",
        "locationInstructions": "Ships in 1-3 days",
        "merchantLocationStatus": "ENABLED",
        "locationTypes": ["WAREHOUSE"],
    }
    L.api("POST", f"/sell/inventory/v1/location/{LOCATION_KEY}", token, body)
    # ignore the (possibly bogus) status; re-read the list to confirm
    key = existing_location_key(token)
    if not key:
        sys.exit("Could not create or find merchant location.")
    return key


def get_policy_id(token, path, list_key, id_key, name):
    """GET existing policies for the marketplace, return id matching name."""
    ok, resp = L.api("GET", f"{path}?marketplace_id={MARKETPLACE}", token)
    if not ok:
        return None
    for p in resp.get(list_key, []):
        if p.get("name") == name:
            return p.get(id_key)
    return None


def ensure_policy(token, path, list_key, id_key, name, body):
    ok, resp = L.api("POST", path, token, body)
    if ok:
        return resp.get(id_key)
    # duplicate name or already exists -> look it up
    pid = get_policy_id(token, path, list_key, id_key, name)
    if pid:
        print(f"    reusing existing {id_key}")
        return pid
    sys.exit(f"Failed to create {name}: {resp}")


def main():
    token = L.mint_access_token()
    print(f"ENV {L.env_name()}")

    print("\n[location]")
    loc_key = ensure_location(token)

    print("\n[fulfillment policy]")
    ful_name = "WB8 Intl Free"
    ful_id = ensure_policy(
        token, "/sell/account/v1/fulfillment_policy",
        "fulfillmentPolicies", "fulfillmentPolicyId", ful_name,
        {
            "name": ful_name,
            "marketplaceId": MARKETPLACE,
            "categoryTypes": CATEGORY_TYPES,
            "handlingTime": {"unit": "DAY", "value": 5},
            "shippingOptions": [{
                "optionType": "DOMESTIC",
                "costType": "FLAT_RATE",
                "shippingServices": [{
                    "sortOrder": 1,
                    "shippingServiceCode": "EconomyShippingFromOutsideUS",
                    "shippingCost": {"value": "0.00", "currency": "USD"},
                    "freeShipping": True,
                }],
            }],
        })

    print("\n[payment policy]")
    pay_name = "WB8 Payment"
    pay_id = ensure_policy(
        token, "/sell/account/v1/payment_policy",
        "paymentPolicies", "paymentPolicyId", pay_name,
        {
            "name": pay_name,
            "marketplaceId": MARKETPLACE,
            "categoryTypes": CATEGORY_TYPES,
            "immediatePay": True,
        })

    print("\n[return policy]")
    ret_name = "WB8 Returns"
    ret_id = ensure_policy(
        token, "/sell/account/v1/return_policy",
        "returnPolicies", "returnPolicyId", ret_name,
        {
            "name": ret_name,
            "marketplaceId": MARKETPLACE,
            "categoryTypes": CATEGORY_TYPES,
            "returnsAccepted": True,
            "returnPeriod": {"unit": "DAY", "value": 30},
            "returnShippingCostPayer": "SELLER",
        })

    env_update({
        "EBAY_MERCHANT_LOCATION_KEY": loc_key,
        "EBAY_FULFILLMENT_POLICY_ID": ful_id,
        "EBAY_PAYMENT_POLICY_ID": pay_id,
        "EBAY_RETURN_POLICY_ID": ret_id,
    })

    print("\nWrote to .env:")
    print(f"  EBAY_MERCHANT_LOCATION_KEY = {loc_key}")
    print(f"  EBAY_FULFILLMENT_POLICY_ID = {ful_id}")
    print(f"  EBAY_PAYMENT_POLICY_ID     = {pay_id}")
    print(f"  EBAY_RETURN_POLICY_ID      = {ret_id}")


if __name__ == "__main__":
    main()
