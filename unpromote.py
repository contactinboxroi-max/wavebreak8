#!/usr/bin/env python3
"""unpromote.py - remove a listing's ad from the Promoted Listings General campaign.

Dry-run by default. OWNER runs --commit (campaign changes are owner-side).

WHY THIS EXISTS (2026-07-29): the USB neck fan 156815585795 has no working supplier.
Its original AliExpress item is dead and the listing photos are scraped images of that
exact unit, so a sale cannot be sourced faithfully. The owner chose to leave the
listing LIVE anyway (docs/strategy.md, decision B) because it is the store's largest
traffic source. But it was also still PROMOTED at 12%, which does not follow from that
decision: Promoted General is COST_PER_SALE, so the ad costs nothing while it fails to
sell, yet its entire function is to raise the odds of the one outcome decision B is
exposed to, a sale that cannot be shipped. The listing earns nothing under B either
way, so the ad buys nothing and risks feedback on an 85.7% account.

REVERSIBLE. This removes an AD, not a listing. The itemId, watchers, search history
and organic impressions are untouched, and the listing can be re-enrolled later with
    python promoted_apply.py "<name>" --commit
That reversibility is the whole reason this is a safe move where ending is not.

Note the trade being made: some unknown share of the listing's impressions is promoted
placement, so the store's headline traffic number will likely drop. That number is
evidence (the account is not Cassini-suppressed), not income, and the evidence is
already recorded. Do not re-read a post-removal dip as the account degrading.

    python unpromote.py                          # dry-run, default target
    python unpromote.py --item 156815585795      # dry-run, explicit
    python unpromote.py --commit                 # OWNER
"""
import sys

import list as L

CAMPAIGN_ID = "92119803014"          # Promoted Listings General, COST_PER_SALE
DEFAULT_ITEM = "156815585795"        # USB Neck Fan, unsourceable by design

# Legacy titles carry an en dash (U+2013) that the default Windows cp1252 console
# cannot encode. Never let a print fault abort a script that mutates live campaign state.
try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except (AttributeError, OSError):
    pass


def opt(argv, name):
    if name in argv:
        try:
            return argv[argv.index(name) + 1]
        except IndexError:
            sys.exit(f"{name} needs a value")
    return None


def campaign_ads(token):
    """listingId -> ad record. Measured live, never assumed from local files."""
    ok, d = L.api("GET", f"/sell/marketing/v1/ad_campaign/{CAMPAIGN_ID}/ad?limit=200", token)
    if not ok:
        sys.exit("could not read campaign ads")
    return {a.get("listingId"): a for a in d.get("ads", []) if a.get("listingId")}


def main():
    argv = sys.argv[1:]
    commit = "--commit" in argv
    item = opt(argv, "--item") or DEFAULT_ITEM

    token = L.mint_access_token()
    print(f"ENV {L.env_name()}   mode={'COMMIT' if commit else 'DRY-RUN'}   "
          f"campaign={CAMPAIGN_ID}\n")

    ads = campaign_ads(token)
    print(f"{len(ads)} listing(s) currently advertised in this campaign.")

    ad = ads.get(item)
    if not ad:
        print(f"\n{item} is NOT advertised in this campaign. Nothing to do.")
        return

    ad_id = ad.get("adId")
    print(f"\n  listing {item}")
    print(f"  adId    {ad_id}")
    print(f"  bid     {ad.get('bidPercentage')}%")

    if not commit:
        print("\nDRY-RUN. Nothing changed.")
        print("Removing this ad stops promoted placement for the listing. The LISTING")
        print("stays live: itemId, watchers, history and organic impressions are untouched.")
        print("Re-enroll later with: python promoted_apply.py \"<name>\" --commit")
        print("\nOWNER runs --commit.")
        return

    ok, _ = L.api("DELETE", f"/sell/marketing/v1/ad_campaign/{CAMPAIGN_ID}/ad/{ad_id}", token)
    print(f"\n  {'REMOVED' if ok else 'FAILED'}  ad {ad_id} for listing {item}")
    if ok:
        after = campaign_ads(token)
        print(f"  campaign now advertises {len(after)} listing(s) "
              f"(was {len(ads)}).")
        print("\nListing is still LIVE and still pulls organic impressions. Expect the")
        print("30d impression count to fall; that is the promoted share going away, not")
        print("the account degrading. See docs/strategy.md 'Living with option B'.")


if __name__ == "__main__":
    main()
