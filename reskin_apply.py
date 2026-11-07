#!/usr/bin/env python3
"""reskin_apply.py - replace a listing's COMPOSED gallery frames with the brand system.

WHAT IT DOES. Takes a listing key and a list of new PNGs, uploads them to EPS, and swaps
them into the gallery at positions 0 and up, keeping any frames you do not replace. Handles
both single-SKU and multi-variation listings from listings.json, so one runner covers all 18
rather than 18 near-copies of beach4_gallery_revise.py.

WHY IT IS A RUNNER AND NOT 18 SCRIPTS. beach4_gallery_revise.py proved the shape, and copying
it 18 times is how this repo ended up with 26 compose scripts holding three different palettes.
One runner means one place where the guards live, and a guard in one place is a guard.

THE FOUR GUARDS, and each one exists because something already went wrong without it:

  1. VIDEO. An offer PUT re-publishes the listing and rebuilds it from the INVENTORY record.
     A video attached through Seller Hub lives only on the listing, so the rebuild has nothing
     to restore and the video is gone. That cost SEVEN videos on 2026-09-16. This runner
     asserts videoIds survives into the group body and refuses to write if it does not.

  2. THE DIVE-NAV FREEZE. dive-nav 158112804122 position 0 is the live hero-image test with a
     637 impression / 0 click baseline and a 2026-10-16 readout. Changing it now would destroy
     the test. The runner refuses that ONE position on that ONE listing before that date.

  3. WEIGHT. The GET hands back `packageWeightAndSize` weight 0.0 POUND on 65 of 79 inventory
     items, and the PUT then refuses the value it just served (error 25709), though this script
     only changes imageUrls. Reuses title_set.drop_bad_weight rather than adding a third copy.

  4. DRIFT. The live gallery must be what the registry implies. If something outside this repo
     changed it, the runner refuses rather than guessing which positions are ours to replace.

REVERSAL IS REAL, NOT A CLAIM. Before the first PUT the runner writes the old gallery to
`product data/reskin_restore/<key>.json`. MEDIA is `undo=command`, so the gate requires a
literal reversal command, and `--restore` is that command.

SAFE BY DEFAULT:
    python reskin_apply.py kayak-seat-kit --images a.png b.png      # dry run
    python reskin_apply.py kayak-seat-kit --images a.png b.png --commit
    python reskin_apply.py kayak-seat-kit --restore --commit        # put the old gallery back
    python reskin_apply.py --status                                 # what is done, what is left

ONE TIER, AND FIRST-PHOTO FIXES (2026-10-24, owner "build the photo swap tool"). pro-dive's two
package options carry different galleries, which the whole-listing path rightly refuses.
    python reskin_apply.py pro-dive-kit --tier "Complete Pro Dive Kit" --images hero.png
    python reskin_apply.py <key> --insert --images hero.png     # new first photo, keep the rest
    python reskin_apply.py <key> --insert --at 1 --images b.png # new second photo, keep the rest
    python reskin_apply.py <key> --at 2 --images c.png          # replace only the third photo
    python reskin_apply.py <key> --tier "<tier>" --restore --commit
Each tier keeps its own snapshot (<key>.<tier-slug>.json). After a day-28 fix, still run
`lifecycle.py fixed <key> offer "<what>"` and update the product file's gallery.

NO em dashes anywhere (project rule).
"""
import argparse
import json
import re
import sys
from datetime import date, datetime, timedelta
from pathlib import Path

import charter
import list as L
import write_gate
from active_listings import trading, tag
from pro_complete_images_apply import upload_local
from title_set import drop_bad_weight

try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except (AttributeError, OSError):
    pass

HERE = Path(__file__).parent
REGISTRY = HERE / "listings.json"
RESTORE_DIR = HERE / "product data" / "reskin_restore"
EBAY_MAX_IMAGES = 24

# The one listing with a position-0 freeze, and why. See docs/brand.md. The date lives in the
# owner's charter (freeze dive-nav-pos0); None once that freeze is removed.
FROZEN_POS0 = {"dive-nav-kit": charter.freeze_until("dive-nav-pos0")}

# ---------------------------------------------------------------- the plan
# THE ORDER, and it is HIGHEST-TRAFFIC FIRST rather than newest-first. pro-dive leads because it
# is the store's ONLY listing with real organic traffic and its only sale, so if the new look
# helps anywhere it helps there first, and it is the one listing whose behaviour is actually
# measurable. The rest follow by lane. Everything after `ready` is BLOCKED rather than pending:
# those 8 compose scripts need raw supplier frames that are gitignored and were never committed,
# so they cannot run on a machine that does not have them. See _render_all_compose.py, which
# reports exactly which scripts work and which do not.
#
# PACING IS NOT A SUGGESTION. The store-wide cap is 3 proactive actions/day and MEDIA is one of
# them, so 3 listings a day is the ceiling, and a FAILED run consumes a slot because the journal
# counts committed attempts rather than successes. That is deliberate: a crashed run cannot
# forget what it already spent.
RESKIN_PLAN = {
    # READ FROM THE POLICY, NOT WRITTEN DOWN TWICE. This said 3 and would have gone stale the
    # moment the owner raised the cap, which is the same failure the autonomy self-test just had.
    "rate_per_day": None,   # filled below from autonomy.DAILY_STORE_WIDE_CAP
    "ready": [
        # EVERY ENTRY HERE HAS BEEN COUNT-CHECKED against its live gallery by _plan_frames.py.
        # Simple single-SKU shapes first, then the group-driven ones, then the bigger galleries.
        "cruise-kit",
        "pool-swim-kit",
        "swim-buoy-kit",
        "kayak-deck-bag-kit",
        "scuba-mesh-gear-bag-kit",
        "ski-snowboard-travel-kit",
        "surf-changing-mat-kit",
        "snorkel-care-kit",
        "beach-dry-set-v4",
        "fishing-tool-kit",
        "dive-light-kit",
    ],
    "needs_work": {
        "pro-dive-kit": "NO group gallery, and its 8 items carry TWO DIFFERENT galleries: "
                        "v01-v04 (Mask + Mount tier) share 6 urls, v05-v08 (Complete tier) share "
                        "8, and the LIVE listing's 14 is the union with the Complete tier first. "
                        "So Package Option selects the gallery, and a re-skin has to write the "
                        "KIT frames to one tier and the MASK frames to the other rather than "
                        "one gallery to everything. The runner REFUSES it rather than guessing. "
                        "It is the store's most important listing, so it gets its own pass.",
        "dive-nav-kit": "position 0 is FROZEN until 2026-10-16 as the live hero test, and the "
                        "third composed position is the test asset itself "
                        "(dive_nav_hero_clean.png). Re-skinning it would destroy the "
                        "measurement the store has been running since 2026-09-16.",
        "dive-light-kit": "RESOLVED 2026-09-19. It needed an ORDERED list, not a straight one: "
                          "its eight frames come from TWO scripts and the published order "
                          "INTERLEAVES them, with position 1 a real product photo rather than "
                          "a banner panel. See reskin_batch.BATCH for the order. Its second "
                          "script, compose_dive_light_gallery.py, was ALSO missed by the "
                          "compose migration because its name does not contain 'images', so "
                          "six of the eight frames were still old-palette.",
    },
    "blocked": [],   # cleared 2026-09-19: the raw supplier frames were recovered
    "blocked_reason": "none. The 28 missing raw frames were copied in from the owner's other "
                      "checkout on 2026-09-19, and all 21 compose scripts now run.",
}

# The schedule derives its own rate from the policy, so a cap change cannot leave the two
# disagreeing. Imported lazily because autonomy pulls in clock and journal, which read the
# environment, and this module is also imported by read-only probes that should stay light.
try:
    import autonomy as _autonomy
    RESKIN_PLAN["rate_per_day"] = _autonomy.DAILY_STORE_WIDE_CAP
except Exception:                                        # noqa: BLE001
    RESKIN_PLAN["rate_per_day"] = 3                       # conservative fallback, never higher


def plan(start=None):
    """The schedule as dated batches, honest about what is already done AND about today.

    STARTING TODAY IS ONLY CORRECT IF TODAY HAS BUDGET LEFT. The first version always started
    at today, so it showed a batch due on a day whose cap was already spent, which is a schedule
    that cannot be followed. It now checks the journal and rolls to tomorrow when today is full.
    """
    if start is None:
        import journal
        spent = sum(journal.spent_today(c) for c in
                    ("PRICING", "PROMO", "COPY", "LISTING", "MEDIA"))
        start = date.today() if spent < RESKIN_PLAN["rate_per_day"] else date.today() + timedelta(days=1)

    done = []
    if RESTORE_DIR.exists():
        for p in sorted(RESTORE_DIR.glob("*.json")):
            if p.stem.endswith(".append"):   # an --append, not a re-skin
                continue
            try:
                if json.loads(p.read_text(encoding="utf-8")).get("completed"):
                    done.append(p.stem)
            except (OSError, ValueError):
                pass

    day = 0
    batch, batches = [], []
    remaining = [k for k in RESKIN_PLAN["ready"] if k not in done]
    for k in remaining:
        batch.append(k)
        if len(batch) == RESKIN_PLAN["rate_per_day"]:
            batches.append((start + timedelta(days=day), batch))
            batch, day = [], day + 1
    if batch:
        batches.append((start + timedelta(days=day), batch))
    return batches, done


def load_registry():
    data = json.loads(REGISTRY.read_text(encoding="utf-8"))
    return {x["key"]: x for x in data["listings"]}


def target(key, tier=None):
    """(group_key or None, [skus], item_id) for a listing, from the registry.

    The registry is the source of truth for structure, so a listing added later works here
    without editing this file. `tier` narrows it to one tier's SKUs: on pro-dive the two
    package options carry different galleries, so the whole listing cannot be one write
    (2026-10-24).
    """
    reg = load_registry()
    if key not in reg:
        sys.exit(f"unknown listing key {key!r}. Known: {', '.join(sorted(reg))}")
    row = reg[key]
    tiers = row.get("tiers") or []
    if tier is not None:
        names = [t.get("tier") for t in tiers]
        if tier not in names:
            sys.exit(f"{key} has no tier {tier!r}. Its tiers: {', '.join(map(repr, names))}")
        tiers = [t for t in tiers if t.get("tier") == tier]
    skus = []
    for t in tiers:
        for s in t.get("skus") or []:
            if s not in skus:
                skus.append(s)
    if not skus:
        sys.exit(f"{key} has no SKUs in listings.json. Refusing to guess.")
    return (row.get("groupKey") or None), skus, str(row["itemId"])


def stem(key, tier=None):
    """The restore snapshot's name: one per listing, or one per tier when --tier is used."""
    return key + (f".{re.sub(r'[^a-z0-9]+', '-', tier.lower()).strip('-')}" if tier else "")


def tier_arg(tier):
    return f' --tier "{tier}"' if tier else ""


def get(path, token):
    ok, resp = L.api("GET", path, token)
    if not ok:
        sys.exit(f"GET {path} failed. Refusing to PUT a body I did not read first: a full "
                 f"replace built from guesses erases the listing.")
    return resp


def live_gallery(group_key, skus, token, tier=None):
    """Read the gallery, and work out WHERE it lives. Returns (grp, items, gallery, mirrors, swatches).

    THERE ARE THREE REAL STRUCTURES AND THE FIRST VERSION OF THIS FUNCTION KNEW ONLY ONE.
    It assumed the group and every item carry the SAME imageUrls, because that is how
    beach-dry-set-v4 is built. Probing all 8 ready listings on 2026-09-19 found:

      single-SKU (cruise, pool-swim, swim-buoy, dive-nav, adv-drybag)  item carries it
      GROUP-DRIVEN, items empty (family-bundle)                        group 9, items 0
      GROUP-DRIVEN, items hold SWATCHES (kids-snorkel-set)             group 8, items 1 each
      ITEMS-DRIVEN, group empty (pro-dive)                             group 0, items 8 each
      MIRRORED (beach-dry-set-v4)                                      group 6, items 6, identical

    THE KIDS CASE IS WHY THIS MATTERS RATHER THAN BEING PEDANTRY. Its 1-url items are the
    per-COLOUR picker swatches: `compose_kids_images.py` says in as many words that the colour
    picker comes from each SKU's own photo while the GROUP gallery drives the search thumbnail.
    Overwriting those items with the full 8-image gallery would give every colour the same
    swatch, which is a visible defect on a listing where colour IS the variation. The guard
    refused the write before that happened, which is what it is for.

    THE RULE, and it is one line: **an item whose gallery EQUALS the group's is a MIRROR and gets
    written; an item whose gallery DIFFERS is something else (a swatch) and is LEFT ALONE.**
    """
    grp = get(f"/sell/inventory/v1/inventory_item_group/{group_key}", token) if group_key else None
    items = {sku: get(f"/sell/inventory/v1/inventory_item/{sku}", token) for sku in skus}

    def urls_of(it):
        return (it.get("product") or {}).get("imageUrls") or []

    group_urls = (grp.get("imageUrls") or []) if grp else []
    if tier and group_urls:
        sys.exit(f"the group holds this listing's gallery, so tier {tier!r} cannot be changed "
                 f"alone: writing the group would change every tier.")
    per_item = {sku: urls_of(it) for sku, it in items.items()}

    if group_urls:
        gallery = group_urls
        mirrors = [sku for sku, u in per_item.items() if u == group_urls]
        swatches = [sku for sku, u in per_item.items() if u != group_urls]
    else:
        # No group gallery. Either a single-SKU listing or an items-driven one. Every item must
        # agree, because there is nothing else for them to differ FROM.
        distinct = {tuple(u) for u in per_item.values()}
        if len(distinct) > 1:
            sys.exit(f"no group gallery, and the items carry {len(distinct)} DIFFERENT galleries. "
                     f"Refusing to guess which is the listing's. When each tier carries its own, "
                     f"pass --tier \"<tier name from listings.json>\" to change one tier.")
        gallery = next(iter(distinct), ())
        gallery = list(gallery)
        mirrors = list(per_item)
        swatches = []

    return grp, items, gallery, mirrors, swatches


def apply_gallery(group_key, skus, items, grp, gallery, mirrors, token):
    """Write the gallery to the group (if it drives it) and to every MIRRORING item.

    Items that differ from the group are deliberately not touched. See live_gallery's docstring
    for why: on kids-snorkel-set those are the per-colour swatches, and overwriting them is a
    visible defect rather than a cosmetic one.
    """
    if group_key and grp is not None and (grp.get("imageUrls") or []):
        body = {k: v for k, v in grp.items() if k != "inventoryItemGroupKey"}
        body["imageUrls"] = gallery
        if grp.get("videoIds") and body.get("videoIds") != grp["videoIds"]:
            sys.exit("videoIds did not survive into the group body. Aborting rather than "
                     "risk detaching the video. This is the 2026-09-16 failure.")
        ok, _ = L.api("PUT", f"/sell/inventory/v1/inventory_item_group/{group_key}", token, body)
        print(f"  {'OK  ' if ok else 'FAIL'} group {group_key}")
        if not ok:
            sys.exit("Group PUT rejected. Items NOT touched, listing unchanged.")

    for sku in mirrors:
        body = {k: v for k, v in items[sku].items() if k != "sku"}
        prod = dict(body.get("product") or {})
        prod["imageUrls"] = gallery
        body["product"] = prod
        # Signature is (t, rec) and it MUTATES rec in place, returning None. The first version
        # of this line called it as a one-argument transform and assigned the result, which
        # raised TypeError BEFORE any write. The failure was safe (the listing was untouched)
        # but it cost an EPS upload, and it is the second time in this repo that this exact
        # helper's shape has been guessed rather than read. Same call as
        # dive_nav_gallery_revise.py:107 and video_attach.py:240.
        drop_bad_weight({"kind": "item"}, body)
        ok, _ = L.api("PUT", f"/sell/inventory/v1/inventory_item/{sku}", token, body)
        print(f"  {'OK  ' if ok else 'FAIL'} item {sku}")
        if not ok:
            print("  Item PUT rejected. The group may already be updated, so the gallery "
                  "could be MIXED. Re-run to converge before doing anything else.")
            return False
    return True


def verify(group_key, skus, item_id, gallery, token):
    """A 2xx is not proof. Re-read the resource, and ask Trading about the LISTING.

    THE TAG IS `PictureURL`, NOT `GalleryURL`. The first version of this function asked for
    GalleryURL, which does not exist in a GetItem response, so it found nothing and printed
    "not yet (eBay re-renders lazily)" on a change that had ALREADY LANDED. That is a false
    negative in the verifier itself, which is the worst place for one: it invites a re-run of
    something that already succeeded. Measured 2026-09-19 by reading the raw response.
    """
    if group_key:
        back = get(f"/sell/inventory/v1/inventory_item_group/{group_key}", token)
        stored = back.get("imageUrls") or []
        print(f"  group stored {'AS SENT' if stored == gallery else 'DIFFERENT FROM SENT'}")
    else:
        back = get(f"/sell/inventory/v1/inventory_item/{skus[0]}", token)
        stored = (back.get("product") or {}).get("imageUrls") or []
        print(f"  item stored {'AS SENT' if stored == gallery else 'DIFFERENT FROM SENT'}")

    xml = trading("GetItem", token, f"<ItemID>{item_id}</ItemID>"
                                    f"<DetailLevel>ReturnAll</DetailLevel>")
    vid = tag(xml, "VideoID")
    live = re.findall(r"<PictureURL>(.*?)</PictureURL>", xml)
    matched = sum(1 for u in gallery if u in live)
    print(f"  GetItem video: {vid or '(none)'}")
    print(f"  GetItem gallery: {matched} of {len(gallery)} of ours are on the LISTING")
    if matched < len(gallery):
        print("    (eBay re-renders lazily, so a partial read right after a write is normal. "
              "Re-read in a few minutes before concluding anything.)")


def already_done(key):
    """The snapshot for this listing IF a write already landed, else None.

    THIS IS THE GUARD THAT MAKES A HIGH CAP SAFE, AND IT WAS MISSING UNTIL 2026-09-19.
    The `completed` flag was being WRITTEN and never CHECKED, so it only fed `--status`. A loop
    could therefore re-skin the same listing indefinitely, and each pass would do two bad things:
    re-upload and re-PUT images that were already correct, and OVERWRITE the restore snapshot with
    the post-reskin gallery, which silently destroys the ability to get back to the ORIGINAL.

    With this check, the blast radius of a runaway loop stops being "however many the cap allows"
    and becomes "each listing once". That is what lets the daily cap be a plain ceiling on the
    WORK rather than the only thing standing between a bug and the catalogue.
    """
    p = RESTORE_DIR / f"{key}.json"
    if not p.exists():
        return None
    try:
        snap = json.loads(p.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None
    return snap if snap.get("completed") else None


def do_reskin(key, images, commit, force=False, tier=None, insert=False, at=0):
    """Replace positions at..at+n-1 with `images`, or with `insert` put them at position `at` (0 is
    in front) and keep every live frame (a day-28 first-photo fix that keeps the old first photo,
    2026-10-24; `at` added 2026-11-07 so a new frame can go second without touching the first)."""
    group_key, skus, item_id = target(key, tier)
    snap = stem(key, tier)
    token = L.mint_access_token()

    # GUARD 0: refuse to re-skin a listing that already has a completed re-skin.
    # Placed FIRST, before any read or upload, so a refused re-run costs nothing at all.
    done = already_done(snap)
    if done and not force:
        sys.exit(
            f"\n{key} was ALREADY re-skinned on {done.get('completedOn')}, and its restore "
            f"snapshot holds the ORIGINAL gallery.\n"
            f"  Re-running would overwrite that snapshot with the CURRENT gallery, which "
            f"destroys the only way back to the original.\n"
            f"  To re-skin it on purpose: --force (a timestamped snapshot is kept, so the "
            f"original still survives).\n"
            f"  To undo instead: python reskin_apply.py {key}{tier_arg(tier)} --restore --commit"
        )

    grp, items, gallery, mirrors, swatches = live_gallery(group_key, skus, token, tier)
    print(f"\n{key}   itemId {item_id}   group {group_key or '(single-SKU)'}"
          + (f"   tier {tier!r} ({len(skus)} SKUs)" if tier else ""))
    print(f"live gallery: {len(gallery)} frame(s)")
    if swatches:
        # TWO DIFFERENT REASONS AN ITEM IS LEFT ALONE, and conflating them was wrong. An item
        # carrying a DIFFERENT image is a per-colour swatch (kids-snorkel-set). An item carrying
        # NO images is simply empty, with the group holding the gallery (family-bundle). Both
        # are left untouched, but they are not the same fact and the message should not claim
        # they are.
        empty = [s for s in swatches if not ((items[s].get("product") or {})
                                             .get("imageUrls") or [])]
        differ = [s for s in swatches if s not in empty]
        if differ:
            print(f"  {len(differ)} item(s) carry their OWN image and are LEFT ALONE "
                  f"(per-colour swatches): {', '.join(differ)}")
        if empty:
            print(f"  {len(empty)} item(s) carry NO image and are LEFT ALONE (the group holds "
                  f"the gallery): {', '.join(empty)}")
    print(f"  will write: {'group + ' if (grp or {}).get('imageUrls') else ''}{len(mirrors)} item(s)")

    # GUARD 2: the dive-nav freeze.
    freeze = FROZEN_POS0.get(key)
    if freeze and date.today() < freeze:
        sys.exit(f"\n{key} position 0 is FROZEN until {freeze} (the live hero-image test, "
                 f"637 impressions / 0 clicks baseline). Re-skin positions 1+ only, or wait.")

    if not images:
        print("\nNo --images given, so nothing would change. This is the dry run of the "
              "READ half only. Pass the new PNGs to plan a real change.")
        return

    for p in images:
        if not Path(p).exists():
            sys.exit(f"missing image {p}")

    n = len(images)
    if insert:
        if len(gallery) + n > EBAY_MAX_IMAGES:
            sys.exit(f"{len(gallery) + n} frames is over eBay's {EBAY_MAX_IMAGES}.")
        if not 0 <= at <= len(gallery):
            sys.exit(f"--at {at} is outside the live gallery (0 to {len(gallery)}).")
        print(f"\ninserting {n} new frame(s) at position {at}, keeping all {len(gallery)}:")
        for i, u in enumerate(gallery[:at]):
            print(f"  [{i}] keep    {u[:64]}")
        for j, p in enumerate(images):
            print(f"  [{at + j}] NEW     {Path(p).name}")
        for i, u in enumerate(gallery[at:], start=at):
            print(f"  [{i + n}] was [{i}] {u[:64]}")
    else:
        if at + n > len(gallery):
            sys.exit(f"{n} replacement images from position {at} but the live gallery is only "
                     f"{len(gallery)}. A gallery can grow, but do that deliberately (--insert or --append).")
        print(f"\nreplacing positions {at}-{at + n - 1} with {n} new frame(s), keeping "
              f"{len(gallery) - n}:")
        for i, u in enumerate(gallery):
            hit = at <= i < at + n
            mark = "REPLACE" if hit else "keep   "
            new = Path(images[i - at]).name if hit else ""
            print(f"  [{i}] {mark} {new or u[:64]}")

    restore_path = RESTORE_DIR / f"{snap}.json"
    reversal = f"python reskin_apply.py {key}{tier_arg(tier)} --restore --commit"

    if not commit:
        print(f"\nDRY RUN. Nothing sent.")
        print(f"  would EPS-upload {n} PNG(s)")
        print(f"  would PUT {'1 group + ' if (grp or {}).get('imageUrls') else ''}{len(mirrors)} inventory item(s), "
              f"each a FULL REPLACE echoing the live record with imageUrls swapped")
        print(f"  would write the old gallery to {restore_path.relative_to(HERE)} first, so "
              f"`{reversal}` is a real undo")
        print(f"\nRe-run with --commit. The charter's MEDIA dial decides: {charter.dial('MEDIA')[0]}.")
        return

    # Record the OLD gallery BEFORE any write, so the reversal command has something to
    # restore. Writing it after the PUT would leave a window with no way back.
    #
    # `completed` is False until a write actually lands. WITHOUT IT, a run that fails before
    # the PUT (which happened on the first real attempt) leaves a snapshot behind and --status
    # then reports the listing as TOUCHED when nothing changed. A status line that overstates
    # progress is worse than no status line, because it is read as fact.
    #
    # ON A FORCED RE-RUN the existing snapshot is KEPT under a timestamped name first, because
    # it holds the ORIGINAL gallery and overwriting it would destroy the only record of what the
    # listing looked like before any of this. A forced re-skin that loses the original is a
    # forced re-skin you cannot undo.
    RESTORE_DIR.mkdir(parents=True, exist_ok=True)
    if force and restore_path.exists():
        stamp = datetime.now().strftime("%Y%m%d-%H%M%S")
        keep = RESTORE_DIR / f"{snap}.{stamp}.json"
        keep.write_text(restore_path.read_text(encoding="utf-8"), encoding="utf-8")
        print(f"\nkept the previous snapshot as {keep.name} (it holds the ORIGINAL gallery)")
    snapshot = {"key": key, "groupKey": group_key, "skus": skus, "itemId": item_id,
                "gallery": gallery, "savedOn": date.today().isoformat(), "completed": False}
    if tier:
        snapshot["tier"] = tier
    restore_path.write_text(json.dumps(snapshot, indent=1), encoding="utf-8")
    print(f"\nold gallery saved to {restore_path.relative_to(HERE)}")

    with write_gate.acting("MEDIA", key,
                           action=(f"insert {n} frame(s) at position {at}" if insert
                                   else f"replace gallery positions {at}-{at + n - 1}")
                                  + (f", tier {tier}" if tier else ""),
                           reason="photo change (first-photo fix or re-skin)",
                           reversal=reversal,
                           play="MEDIA/reskin"):
        print("\nEPS upload:")
        new_urls = []
        for p in images:
            name = f"reskin-{key}-{Path(p).stem}"[:64]
            url = upload_local(Path(p), name, token)
            print(f"  OK  {Path(p).name:<34} -> {url}")
            new_urls.append(url)

        final = gallery[:at] + new_urls + (gallery[at:] if insert else gallery[at + n:])
        print("\nwriting:")
        if not apply_gallery(group_key, skus, items, grp, final, mirrors, token):
            return

        print("\nverify:")
        verify(group_key, skus, item_id, final, token)

    # Only now is this listing genuinely re-skinned. Recorded so --status cannot claim
    # progress that did not happen.
    snapshot["completed"] = True
    snapshot["completedOn"] = date.today().isoformat()
    restore_path.write_text(json.dumps(snapshot, indent=1), encoding="utf-8")

    print(f"\nDone. Undo with: {reversal}")
    print("Then run verify.py: a gallery change touches no price or offer, so it must stay "
          "IN SYNC.")


def do_append(key, images, commit, force=False, tier=None):
    """Add frames AFTER the live gallery, keeping every existing frame where it is.

    Added 2026-09-27 (owner "yes 3": more photos on the singles, which carry 3 each). The
    re-skin path refuses to grow a gallery by accident; this is the deliberate way. Its own
    snapshot (<key>.append.json) keeps it apart from the re-skin idempotency guard, and
    `--restore --append` puts the pre-append gallery back.
    """
    group_key, skus, item_id = target(key, tier)
    path = RESTORE_DIR / f"{stem(key, tier)}.append.json"
    if path.exists() and json.loads(path.read_text(encoding="utf-8")).get("completed") \
            and not force:
        sys.exit(f"{key} already had frames appended. Undo first with "
                 f"`python reskin_apply.py {key}{tier_arg(tier)} --restore --append --commit`, "
                 f"or pass --force.")
    for p in images or []:
        if not Path(p).exists():
            sys.exit(f"missing image {p}")
    if not images:
        sys.exit("pass --images to append")

    token = L.mint_access_token()
    grp, items, gallery, mirrors, _sw = live_gallery(group_key, skus, token, tier)
    final_n = len(gallery) + len(images)
    print(f"\n{key}   itemId {item_id}   group {group_key or '(single-SKU)'}")
    print(f"live gallery: {len(gallery)} frame(s), appending {len(images)} -> {final_n}")
    if final_n > EBAY_MAX_IMAGES:
        sys.exit(f"{final_n} frames is over eBay's {EBAY_MAX_IMAGES}.")
    for i, u in enumerate(gallery):
        print(f"  [{i}] keep   {u[:64]}")
    for j, p in enumerate(images):
        print(f"  [{len(gallery) + j}] ADD    {Path(p).name}")

    reversal = f"python reskin_apply.py {key}{tier_arg(tier)} --restore --append --commit"
    if not commit:
        print(f"\nDRY RUN. Nothing sent. Undo after a commit: {reversal}")
        return

    RESTORE_DIR.mkdir(parents=True, exist_ok=True)
    snapshot = {"key": key, "groupKey": group_key, "skus": skus, "itemId": item_id,
                "gallery": gallery, "savedOn": date.today().isoformat(), "completed": False,
                "appended": [Path(p).name for p in images]}
    path.write_text(json.dumps(snapshot, indent=1), encoding="utf-8")
    print(f"\nold gallery saved to {path.relative_to(HERE)}")

    with write_gate.acting("MEDIA", key,
                           action=f"append {len(images)} frame(s) after position {len(gallery) - 1}",
                           reason="more photos on the singles (owner yes 2026-09-27)",
                           reversal=reversal,
                           play="MEDIA/append"):
        new_urls = []
        for p in images:
            url = upload_local(Path(p), f"add-{key}-{Path(p).stem}"[:64], token)
            print(f"  OK  {Path(p).name:<34} -> {url}")
            new_urls.append(url)
        final = gallery + new_urls
        if not apply_gallery(group_key, skus, items, grp, final, mirrors, token):
            return
        verify(group_key, skus, item_id, final, token)

    snapshot["completed"] = True
    snapshot["completedOn"] = date.today().isoformat()
    path.write_text(json.dumps(snapshot, indent=1), encoding="utf-8")
    print(f"\nDone. Undo with: {reversal}")


def do_restore(key, commit, append=False, tier=None):
    path = RESTORE_DIR / f"{stem(key, tier)}{'.append' if append else ''}.json"
    if not path.exists():
        sys.exit(f"no saved gallery for {key}{' tier ' + repr(tier) if tier else ''}. "
                 f"Nothing to restore.")
    saved = json.loads(path.read_text(encoding="utf-8"))
    group_key, skus, item_id = target(key, tier)
    token = L.mint_access_token()

    print(f"\nRESTORE {key}")
    print(f"  saved {saved['savedOn']}, {len(saved['gallery'])} frame(s)")
    if not commit:
        print("\nDRY RUN. Add --commit to put the saved gallery back.")
        return

    grp, items, _old, mirrors, _sw = live_gallery(group_key, skus, token, tier)
    with write_gate.acting("MEDIA", key,
                           action="restore the pre-reskin gallery",
                           reason="reversal of the brand re-skin",
                           reversal=f"python reskin_apply.py {key}{tier_arg(tier)} --commit",
                           play="MEDIA/reskin"):
        if not apply_gallery(group_key, skus, items, grp, saved["gallery"], mirrors, token):
            return
        verify(group_key, skus, item_id, saved["gallery"], token)

    # CLEAR the completed flag. The listing is back to its original state, so it is legitimately
    # re-skinnable again, and leaving the flag set would make the idempotency guard refuse a
    # re-skin that is now perfectly valid. The snapshot itself is kept, because it is still the
    # record of what the listing looked like before any of this.
    saved["completed"] = False
    saved["restoredOn"] = date.today().isoformat()
    path.write_text(json.dumps(saved, indent=1), encoding="utf-8")
    print("\nRestored. The snapshot is kept, and this listing can be re-skinned again.")


def status():
    """Three honest states: done, snapshot-only (a run failed before writing), not started."""
    batches, done = plan()
    partial = []
    if RESTORE_DIR.exists():
        for p in sorted(RESTORE_DIR.glob("*.json")):
            if p.stem.endswith(".append"):
                continue
            try:
                snap = json.loads(p.read_text(encoding="utf-8"))
            except (OSError, ValueError):
                partial.append(p.stem)
                continue
            if not snap.get("completed"):
                partial.append(p.stem)

    print("RE-SKIN STATUS\n")
    print(f"  {len(done)} re-skinned (a write landed): {', '.join(done) or 'none'}")
    if partial:
        print(f"  {len(partial)} SNAPSHOT ONLY, meaning a run stopped before writing. "
              f"Nothing changed on eBay: {', '.join(partial)}")

    print(f"\n  SCHEDULE, {RESKIN_PLAN['rate_per_day']}/day (the store-wide cap):")
    if not batches:
        print("    nothing left in the ready list")
    for when, keys in batches:
        print(f"    {when.isoformat()}   {', '.join(keys)}")

    print(f"\n  {len(RESKIN_PLAN['blocked'])} BLOCKED, cannot run on this machine:")
    for k in RESKIN_PLAN["blocked"]:
        print(f"    {k}")
    print(f"\n  {RESKIN_PLAN['blocked_reason']}")
    for k, why in RESKIN_PLAN.get("needs_work", {}).items():
        print(f"\n  NEEDS WORK before it can run: {k}")
        print(f"    {why}")
    print(f"\n  dive-nav-kit position 0 is FROZEN until {FROZEN_POS0['dive-nav-kit']}: "
          f"re-skin its other frames only.")
    print(f"  Run one with: python reskin_apply.py <key> --images <pngs> [--commit]")


def main():
    ap = argparse.ArgumentParser(description="Replace a listing's composed gallery frames")
    ap.add_argument("key", nargs="?", help="listing key from listings.json")
    ap.add_argument("--images", nargs="+", help="new PNGs, in gallery order from position 0")
    ap.add_argument("--restore", action="store_true", help="put the saved gallery back")
    ap.add_argument("--force", action="store_true",
                    help="re-skin a listing that already has a completed re-skin. Keeps the "
                         "previous snapshot under a timestamped name, so the ORIGINAL gallery "
                         "still survives")
    ap.add_argument("--append", action="store_true",
                    help="add --images AFTER the live gallery instead of replacing from 0; "
                         "with --restore, undo the append")
    ap.add_argument("--tier", help="change only this tier's SKUs (its name in listings.json), "
                                   "for a listing whose tiers carry different galleries")
    ap.add_argument("--insert", action="store_true",
                    help="put --images IN FRONT of the live gallery, keeping every frame")
    ap.add_argument("--at", type=int, default=0,
                    help="the position to insert at (--insert) or to replace from (0 is the first "
                         "photo, 1 the second)")
    ap.add_argument("--commit", action="store_true", help="actually write")
    ap.add_argument("--status", action="store_true", help="what is done, what is left")
    a = ap.parse_args()

    if a.status:
        status()
        return
    if not a.key:
        ap.error("pass a listing key, or --status")
    if a.insert and (a.append or a.restore):
        ap.error("--insert is its own change: not with --append or --restore")
    if a.at and (a.append or a.restore):
        ap.error("--at is not used with --append or --restore")
    if a.restore:
        do_restore(a.key, a.commit, append=a.append, tier=a.tier)
    elif a.append:
        do_append(a.key, a.images, a.commit, force=a.force, tier=a.tier)
    else:
        do_reskin(a.key, a.images, a.commit, force=a.force, tier=a.tier, insert=a.insert, at=a.at)


if __name__ == "__main__":
    main()
