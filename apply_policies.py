#!/usr/bin/env python3
"""apply_policies.py - stamp our business policies + merchant location onto
existing offers (created by bulk_migrate_listing, which leaves listingPolicies
empty and invents its own location).

For each offerId:
  GET  /sell/inventory/v1/offer/{id}          # fetch current offer
  PUT  /sell/inventory/v1/offer/{id}          # merge in our policies + location
  POST /sell/inventory/v1/offer/{id}/publish  # republish (unless --no-publish)

Policy/location IDs come from .env (env-scoped): EBAY_FULFILLMENT_POLICY_ID,
EBAY_PAYMENT_POLICY_ID, EBAY_RETURN_POLICY_ID, EBAY_MERCHANT_LOCATION_KEY.

Run:  python apply_policies.py 208951241011 [more offer ids...]
      python apply_policies.py --no-publish 208951241011
"""

import sys

import list as L

# read-only fields returned by GET offer that updateOffer (PUT) rejects
READ_ONLY = ("offerId", "sku", "listing", "status")


def apply(token, offer_id, publish=True):
    ok, offer = L.api("GET", f"/sell/inventory/v1/offer/{offer_id}", token)
    if not ok:
        print(f"  SKIP {offer_id}: could not fetch")
        return False

    for k in READ_ONLY:
        offer.pop(k, None)

    offer["merchantLocationKey"] = L.cfg("EBAY_MERCHANT_LOCATION_KEY", required=True)
    offer["listingPolicies"] = {
        "fulfillmentPolicyId": L.cfg("EBAY_FULFILLMENT_POLICY_ID", required=True),
        "paymentPolicyId": L.cfg("EBAY_PAYMENT_POLICY_ID", required=True),
        "returnPolicyId": L.cfg("EBAY_RETURN_POLICY_ID", required=True),
    }

    ok, _ = L.api("PUT", f"/sell/inventory/v1/offer/{offer_id}", token, offer)
    if not ok:
        print(f"  FAIL {offer_id}: updateOffer rejected")
        return False

    if not publish:
        print(f"  OK {offer_id}: policies applied (not republished)")
        return True

    ok, resp = L.api("POST", f"/sell/inventory/v1/offer/{offer_id}/publish", token)
    if not ok:
        print(f"  FAIL {offer_id}: republish rejected")
        return False
    print(f"  OK {offer_id}: republished listingId={resp.get('listingId')}")
    return True


def main():
    args = sys.argv[1:]
    publish = True
    if "--no-publish" in args:
        publish = False
        args = [a for a in args if a != "--no-publish"]
    if not args:
        sys.exit("usage: python apply_policies.py [--no-publish] <offerId> [...]")

    token = L.mint_access_token()
    print(f"ENV {L.env_name()}")
    print(f"LOC {L.cfg('EBAY_MERCHANT_LOCATION_KEY', required=True)}  "
          f"FUL {L.cfg('EBAY_FULFILLMENT_POLICY_ID', required=True)}  "
          f"PAY {L.cfg('EBAY_PAYMENT_POLICY_ID', required=True)}  "
          f"RET {L.cfg('EBAY_RETURN_POLICY_ID', required=True)}")

    for oid in args:
        print(f"\n[offer {oid}]")
        apply(token, oid, publish)


if __name__ == "__main__":
    main()
