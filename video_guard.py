#!/usr/bin/env python3
"""video_guard.py - stop a full-replace PUT from silently dropping a listing's video.

THE PROBLEM. createOrReplaceInventoryItem and the item-group equivalent are FULL REPLACES:
any key absent from the body is erased. Nearly every *_apply.py here does GET-then-PUT, which
looks safe because it echoes the live resource forward. It is not reliably safe, because
`videoIds` does NOT dependably round-trip on GET. Measured 2026-08-02 across all 16 tracked
listings, only two resources returned a videoId at all (beach-dry-set-v4-grp, which was
attached through the API, and KIT-adv-drybag, which was NOT) while video_audit.py proves 15
of the 16 listings carry video. So for most listings the GET hands back None, the echo omits
videoIds, and the PUT can take the video with it.

HONEST STATUS: THE DROP IS UNPROVEN, NOT OBSERVED. No run in this repo has been caught
removing a video. The one time it looked like it had (adventure-drybag, 2026-08-02) the
cause turned out to be Trading GetItem flaking on two consecutive reads, and CLAUDE.md now
carries an explicit warning not to rebuild a detach narrative without a miss that survives a
re-query. This module is therefore a CHEAP INSURANCE POLICY against a plausible failure, not
a fix for a confirmed one. Injecting a videoId the listing already has is a no-op; omitting
one it needs may cost a video that has to be rebuilt and re-attached. The asymmetry is the
whole argument.

It also corrects a claim CLAUDE.md still makes, that "all 12 Seller-Hub-attached videos read
None". KIT-adv-drybag is a Seller Hub attach and DOES read its videoId back. Round-tripping
is inconsistent and cannot be used to infer how a video was attached, nor whether one exists.

WHERE IT HOOKS IN. list.api() calls this on every PUT to an inventory item or item group, so
all 66 scripts that route through it are covered by one edit rather than 66 divergent
patches (re-counted 2026-09-22). The two scripts that use requests directly (video_attach.py,
aspects_apply.py) already handle videoIds themselves.

SOURCE OF TRUTH is product data/video_ids.json joined to listings.json on itemId, never on
key: video_ids keys are short (beach_v4) and listings.json keys are long (beach-dry-set-v4),
so a key join silently matches nothing. video_audit.py learned that the hard way.
"""
import json
from pathlib import Path

HERE = Path(__file__).parent


def _load(rel):
    p = HERE / rel
    if not p.exists():
        return None
    return json.loads(p.read_text(encoding="utf-8"))


def _rows():
    d = _load("listings.json")
    if not d:
        return []
    return d["listings"] if isinstance(d, dict) else d


def item_id_for(sku=None, group_key=None):
    """Resolve an inventory resource to the live ItemID it belongs to, or None.

    None is the correct answer for a SKU that is not in listings.json yet, which is exactly
    the pre-publish create case. No listing means no video to preserve.
    """
    for r in _rows():
        if group_key and str(r.get("groupKey") or "") == str(group_key):
            return str(r.get("itemId") or "") or None
        if sku:
            for t in r.get("tiers") or []:
                if sku in (t.get("skus") or []):
                    return str(r.get("itemId") or "") or None
    return None


def staged_video(item_id):
    """videoId the local registry says this listing carries, or None."""
    reg = _load(Path("product data") / "video_ids.json") or {}
    for v in reg.values():
        if isinstance(v, dict) and str(v.get("itemId")) == str(item_id):
            return v.get("videoId")
    return None


def parse_path(path):
    """('item', sku) | ('group', key) | (None, None) for anything else."""
    p = str(path).split("?")[0].rstrip("/")
    for marker, kind in (("/inventory_item_group/", "group"), ("/inventory_item/", "item")):
        if marker in p:
            tail = p.split(marker, 1)[1]
            # Only the resource itself. Sub-resources (bulk*, offers) are not full replaces.
            return (kind, tail) if tail and "/" not in tail else (None, None)
    return None, None


def carry_video_forward(path, body):
    """(body, note). Inject the staged videoId into a full-replace body if it is missing.

    Never raises on unexpected shapes and never overwrites a DIFFERENT video already in the
    body: replacing one video with another is a decision, not a repair, so it warns instead.
    """
    if not isinstance(body, dict):
        return body, None
    kind, ident = parse_path(path)
    if not kind:
        return body, None

    item_id = item_id_for(sku=ident) if kind == "item" else item_id_for(group_key=ident)
    if not item_id:
        return body, None
    vid = staged_video(item_id)
    if not vid:
        return body, None

    # A group holds videoIds at the top level (no product wrapper). An item holds it under
    # product, next to imageUrls and aspects.
    if kind == "group":
        container = body
        field = "videoIds"
    else:
        container = body.get("product")
        if not isinstance(container, dict):
            container = {}
            body["product"] = container
        field = "product.videoIds"

    cur = container.get("videoIds")
    if cur:
        if vid in cur:
            return body, None
        return body, (f"VIDEO GUARD: body already carries {cur!r} but the registry stages "
                      f"{vid!r} for item {item_id}. Leaving the body alone. Resolve this "
                      f"deliberately, do not let a revise pick a video.")

    container["videoIds"] = [vid]
    return body, (f"VIDEO GUARD: {field} was absent from this full-replace body; injected "
                  f"{vid} (item {item_id}) so the PUT cannot drop the listing's video.")


if __name__ == "__main__":
    import sys
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except (AttributeError, OSError):
        pass
    print("resource -> resolved itemId -> staged videoId\n")
    for r in _rows():
        grp = (r.get("groupKey") or "").strip()
        skus = [s for t in (r.get("tiers") or []) for s in (t.get("skus") or [])]
        ident = grp or (skus[0] if skus else "")
        kind = "group" if grp else "item"
        iid = item_id_for(group_key=grp) if grp else item_id_for(sku=ident)
        print(f"  {kind:<6} {ident[:34]:<36} {iid or '-':<14} {staged_video(iid) or '-'}")
