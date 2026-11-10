#!/usr/bin/env python3
"""reconcile.py - one daily consistency check: does everything outside match the product files?
READ-ONLY (owner, 2026-10-01: "do all 4", item 3).

Ten checks used to report separately, each comparing one place with the records. This runs them
side by side and answers per listing: "matches everywhere", or what is off and where.

  registry   listings.json and fulfillment.json are what the product files build (registry.py)
  ebay       price, status, title, bid, sku, fees, landed floor against live eBay (verify.py)
  untracked  live eBay listings no record knows about (coverage_audit.py)
  record     each product file against the registry and live eBay (products.py check all)
  orders     every listing and variation resolves to a supplier and option (order_path_audit.py)
  suppliers  every part a live listing uses, alive at its last read (suppliers.py)
  crosslinks every live listing carries its cross-link block (cross_links_audit.py)
  social     no post up about a product no longer live (social_sync.py)
  video      a listing whose supplier clip qualifies has its video, or a diary item for it

    python reconcile.py          # one line per listing with anything off; exit 10 if any,
                                 # 1 if a check could not run (never read as clean), else 0
    python reconcile.py --selftest
"""
import json
import re
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).parent
TIMEOUT = 900


def _run(args):
    try:
        p = subprocess.run([sys.executable, *args], cwd=HERE, capture_output=True, text=True,
                           timeout=TIMEOUT)
        return p.returncode, p.stdout + p.stderr
    except subprocess.TimeoutExpired:
        return None, f"timed out after {TIMEOUT}s"


def _lines(text):
    return [l for l in text.splitlines() if l.strip() and not l.strip().startswith(("GET /", "PUT /", "POST /"))]


# Each parser: (exit code, output) -> (could_run, [issue lines]).
def p_ebay(code, out):
    if code == 0 and "IN SYNC" in out:
        return True, []
    return code in (0, 1), [l.strip() for l in _lines(out) if re.search(r"\b(DRIFT|FLAKY)\b", l)] or \
        ([] if code == 0 else [_lines(out)[-1].strip()])


def p_untracked(code, out):
    m = re.search(r"(\d+) UNTRACKED", out)
    if code != 0 or not m:
        return False, [f"could not read: {(_lines(out) or ['no output'])[-1].strip()}"]
    rows = re.findall(r"^(\d{12})\s+\d+\s+\d+\s+[\d.]+\s+\d+\s+\d+\s+\S+\s+\S+\s+\S+\s+\S+\s+(.+)$", out, re.M)
    return True, [f"live eBay listing {i} is in no record ({t.strip()[:40]}): bring it in or end it"
                  for i, t in rows]


def p_record(code, out):
    if code not in (0, 10):
        unread = [l.strip() for l in out.splitlines() if "COULD NOT READ" in l]
        return False, ["; ".join(unread) or "could not read every listing"]
    # A record's differences are the two-space lines right under its "CHECK <key>:" line; any
    # other line (the next record's reads, a shipping note) ends them.
    issues, key = [], None
    for l in out.splitlines():
        m = re.match(r"CHECK (\S+):", l)
        if m:
            key = m.group(1)
        elif l.strip() and not re.match(r"  \S", l):
            key = None
        elif key and l.strip() and not l.strip().startswith(("GET /", "PUT /", "POST /", "python")):
            issues.append(f"{key}: {l.strip()}")
    return True, issues


def p_orders(code, out):
    if code == 0 and "all clear" in out:
        return True, []
    return code in (0, 1), [l.strip() for l in _lines(out) if ":" in l and not l.startswith(("NOT COVERED", "all clear"))][:40]


def p_suppliers(code, out):
    if code not in (0, 10):
        return False, ["could not read the supplier records"]
    issues, section, part = [], None, None
    for l in out.splitlines():
        m = re.match(r"^([A-Z][A-Z ]+?) \((\d+)\)", l)
        if m:
            section = m.group(1)
            continue
        if section and section != "ALIVE":
            u = re.search(r"used by: (.+)$", l)
            if u:
                issues.append(f"{u.group(1).strip()}: supplier part {part} is {section}")
            elif l.startswith("  ") and l.strip():
                part = " ".join(l.split()[:1])
    return True, issues


def p_crosslinks(code, out):
    if code not in (0, 10):
        return False, ["could not read the listings"]
    return True, ([f"{l.split()[2]}: no cross-link block" for l in _lines(out)
                   if l.strip().startswith("no block") and len(l.split()) > 2] if code == 10 else [])


def video_issues(records, calendar, video_ids):
    """A live listing whose supplier clip qualifies has a video on record or an open diary item."""
    have = {str(v.get("itemId")) for v in video_ids.values() if isinstance(v, dict)}
    due = {o["id"][6:] for o in calendar.get("obligations", [])
           if o["id"].startswith("video-") and not o.get("done")}
    out = []
    for k, r in records.items():
        item = str(((r.get("registry") or {}).get("listing") or {}).get("itemId") or "")
        if (r.get("status") == "live" and (r.get("supplierVideo") or {}).get("showsWhatShips") is True
                and item not in have and k not in due):
            out.append(f"{k}: its supplier clip qualifies, but it has no video and no diary item for one")
    return out


CHECKS = {
    "ebay": (["verify.py"], p_ebay),
    "untracked": (["coverage_audit.py"], p_untracked),
    "record": (["products.py", "check", "all"], p_record),
    "orders": (["order_path_audit.py"], p_orders),
    "suppliers": (["suppliers.py"], p_suppliers),
    "crosslinks": (["cross_links_audit.py"], p_crosslinks),
}


def index():
    """{word that names a listing (key, itemId, sku, groupKey): key} for every live listing."""
    out = {}
    for l in json.loads((HERE / "listings.json").read_text(encoding="utf-8"))["listings"]:
        out[l["key"]] = l["key"]
        out[str(l["itemId"])] = l["key"]
        if l.get("groupKey"):
            out[l["groupKey"]] = l["key"]
        for t in l.get("tiers", []):
            for s in t.get("skus", []):
                out[s] = l["key"]
    return out


def attribute(lines, idx):
    """[(key or None, line)]: the listing each line names, longest name first."""
    names = sorted(idx, key=len, reverse=True)
    out = []
    for line in lines:
        hit = next((idx[n] for n in names if re.search(rf"(?<![\w-]){re.escape(n)}(?![\w-])", line)), None)
        out.append((hit, line))
    return out


def reconcile():
    import registry
    import social_sync
    results = {}
    with ThreadPoolExecutor(len(CHECKS)) as pool:
        futs = {name: pool.submit(_run, args) for name, (args, _) in CHECKS.items()}
        for name, f in futs.items():
            code, out = f.result()
            results[name] = CHECKS[name][1](code, out) if code is not None else (False, [out])
    results["registry"] = (True, registry.check())
    results["social"] = (True, social_sync.read())
    cal = json.loads((HERE / "product data" / "autonomy" / "calendar.json").read_text(encoding="utf-8"))
    vids = json.loads((HERE / "product data" / "video_ids.json").read_text(encoding="utf-8"))
    results["video"] = (True, video_issues(registry.records(), cal, vids))
    return results


def render(results, idx):
    live = sorted({v for v in idx.values()})
    per, store, failed = {}, [], []
    for name, (ran, lines) in results.items():
        if not ran:
            failed.append(f"{name}: {lines[0] if lines else 'could not run'}")
            continue
        for key, line in attribute(lines, idx):
            (per.setdefault(key, []) if key else store).append(f"{name}: {line}")
    head = (f"CONSISTENCY  {len(live)} live listings: {len(live) - len(per)} match everywhere, "
            f"{len(per)} with something off" + (f"; {len(failed)} check(s) COULD NOT RUN" if failed else ""))
    body = [f"  {k}: {'; '.join(v)}" for k, v in sorted(per.items())]
    body += [f"  store-wide: {s}" for s in store]
    body += [f"  COULD NOT CHECK (not a pass): {f}" for f in failed]
    return head, body, failed


def selftest():
    idx = {"mop-holder-6-colors": "mop-holder-6-colors", "158370028128": "mop-holder-6-colors",
           "MOP-HOLD-6C-GREY": "mop-holder-6-colors", "mop-holder-6": "mop-holder-6"}
    att = dict((l, k) for k, l in attribute(
        ["x MOP-HOLD-6C-GREY y", "pin for mop-holder-6 z", "item 158370028128 drift", "nothing here"], idx))
    checks = [
        ("a sku names its listing", att["x MOP-HOLD-6C-GREY y"] == "mop-holder-6-colors"),
        ("a shorter key inside a longer one is not confused", att["pin for mop-holder-6 z"] == "mop-holder-6"),
        ("an itemId names its listing", att["item 158370028128 drift"] == "mop-holder-6-colors"),
        ("a line naming nothing is store-wide", att["nothing here"] is None),
        ("verify's all-clear reads clean", p_ebay(0, "IN SYNC (production...)") == (True, [])),
        ("a check that could not run is never clean", p_record(1, "")[0] is False),
        ("an unread listing is named", p_record(1, "CHECK turtle: COULD NOT READ the live item")
         == (False, ["CHECK turtle: COULD NOT READ the live item"])),
        ("the next record's error reply is not put on the last one",
         p_record(10, "CHECK a: 1 difference(s)\n  LIVE x\n  GET /y -> 500\n    {\"errors\"}\n"
                      "SHIPPING CHECK OK\nCHECK b: 0 difference(s)\n") == (True, ["a: LIVE x"])),
        ("a dead supplier part is put on its listing", p_suppliers(10, "DEAD (1)\n  123  pouch\n      used by: cruise-kit\n")
         == (True, ["cruise-kit: supplier part 123 is DEAD"])),
        ("a qualifying clip with no video and no diary item is reported",
         video_issues({"a": {"status": "live", "supplierVideo": {"showsWhatShips": True},
                             "registry": {"listing": {"itemId": "1"}}}}, {"obligations": []}, {})
         == ["a: its supplier clip qualifies, but it has no video and no diary item for one"]),
    ]
    for label, ok in checks:
        print(f"  {label} {'OK' if ok else 'FAIL'}")
    return all(ok for _, ok in checks)


def main():
    if "--selftest" in sys.argv[1:]:
        return 0 if selftest() else 1
    import products as P
    before = P._reads_left()          # the daily consistency read spends about one eBay read a listing
    head, body, failed = render(reconcile(), index())
    P._reads_spent("reconcile", before)
    print(head)
    print("\n".join(body))
    return 1 if failed else (10 if body else 0)


if __name__ == "__main__":
    sys.exit(main())
