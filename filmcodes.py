"""filmcodes.py: a three digit code for every Up Again Reel, so a link sent for a film can carry the film's own tag.

    python filmcodes.py             give a code to every Reel without one and print the codes added
    python filmcodes.py --sync      write every code to Cloudflare KV (the lead's step, on the owner's yes)
    python filmcodes.py --selftest  check the numbering, the KV switch and gift_counts, with no network

The Reels are the `up-again` rows of product data/brand_posts.json that brand_post.kind_of calls "reel". The first
posted (by the row's `at`) is 001, the next 002, and so on. A code once given never changes: a new Reel gets the
next number after the highest code given. The codes live in product data/upagain_filmcodes.json, a JSON list of
{film, id, code} where id is the Instagram media id.

The hourly runner (reel_schedule.py run) calls assign() on every run. assign() writes KV key code|<media id> = code
for each new code into the Up Again counts namespace (gift_counts.UP_AGAIN) only when env UPAGAIN_FILMCODES_KV is
"1"; otherwise it makes no network call."""
import sys, os, json, datetime, tempfile, io, contextlib
from pathlib import Path
from unittest import mock
from urllib.parse import quote
import brand_post as b
import gift_counts as gc

HERE = Path(__file__).resolve().parent
BRAND = "up-again"
CODES = HERE / "product data" / "upagain_filmcodes.json"
FLAG = "UPAGAIN_FILMCODES_KV"
KEY = "code|"


def _t(s):
    return datetime.datetime.fromisoformat(s.replace("Z", "+00:00"))


def codes(rows, existing):
    """Every Up Again Reel's code: the codes in existing kept as they are, and each Reel without one given the next
    number after the highest, in posting order by `at`. Returns the whole list of {film, id, code}, by code."""
    out = [dict(c) for c in existing]
    have = {c["id"] for c in out}
    n = max((int(c["code"]) for c in out), default=0)
    reels = [r for r in rows if r.get("id") and b.kind_of(r) == "reel"]
    for r in sorted(reels, key=lambda r: (_t(r["at"]), r["id"])):
        if r["id"] not in have:
            n += 1
            out.append({"film": r.get("film"), "id": r["id"], "code": f"{n:03d}"})
            have.add(r["id"])
    return out


def kv_put(key, value):
    """Write one key to the Up Again counts namespace, the way gift_counts.counts reads it."""
    import requests
    a, t = os.environ["CLOUDFLARE_ACCOUNT_ID"], os.environ["CLOUDFLARE_API_TOKEN"]
    url = f"https://api.cloudflare.com/client/v4/accounts/{a}/storage/kv/namespaces/{gc.UP_AGAIN}/values/{quote(key, safe='')}"
    r = requests.put(url, headers={"Authorization": f"Bearer {t}"}, data=value.encode(), timeout=30).json()
    if not r.get("success"):
        raise RuntimeError(f"Cloudflare refused the write of {key}: {r.get('errors')}")


def _load(path):
    return json.loads(path.read_text(encoding="utf-8")) if path.exists() else []


def assign(row=None, record=None, path=None, put=None):
    """Give a code to every Up Again Reel without one and write the codes file. row, when given, is an Up Again
    row just posted, counted even if the record file does not hold it yet. With env UPAGAIN_FILMCODES_KV=1 each new
    code is also written to KV; a failed write is printed and left for --sync. Returns the new codes."""
    record, path = Path(record or b.RECORD), Path(path or CODES)
    rows = json.loads(record.read_text(encoding="utf-8")).get(BRAND, [])
    if row and row.get("id") not in {r.get("id") for r in rows}:
        rows = rows + [row]
    existing = _load(path)
    every = codes(rows, existing)
    new = every[len(existing):]
    if not new:
        print("FILM CODES: none new")
        return []
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(json.dumps(every, indent=1, ensure_ascii=False) + "\n")
    for c in new:
        print(f"FILM CODE {c['code']} {c['film']} ({c['id']})")
    if os.environ.get(FLAG) == "1":
        put = put or kv_put
        for c in new:
            try:
                put(KEY + c["id"], c["code"])
                print(f"FILM CODE {c['code']} written to KV")
            except Exception as ex:
                print(f"FILM CODE {c['code']} not written to KV ({ex}); python filmcodes.py --sync writes it")
    return new


def sync(path=None, put=None):
    """Write every code in the codes file to KV. Returns the number written."""
    every, put = _load(Path(path or CODES)), put or kv_put
    for c in every:
        put(KEY + c["id"], c["code"])
    print(f"FILM CODES: {len(every)} written to KV")
    return len(every)


def selftest():
    ok = True

    def want(label, cond):
        nonlocal ok
        print(f"  {label} {'OK' if cond else 'FAIL'}")
        ok = ok and bool(cond)

    def reel(rid, at, **kw):
        return {"film": "film-" + rid, "id": rid, "at": at, **kw}

    rows = [reel("m3", "2026-12-03T10:00:00+00:00"), reel("m1", "2026-12-01T10:00:00Z"),
            reel("s1", "2026-12-01T11:00:00+00:00", kind="still"), reel("m2", "2026-12-02T10:00:00.5+00:00")]
    first = codes(rows, [])
    got = [c["code"] for c in first]
    want("codes are unique and three digits", len(set(got)) == len(got) and all(len(x) == 3 and x.isdigit() for x in got))
    want("codes follow the posting time: m1 001, m2 002, m3 003",
         [(c["id"], c["code"]) for c in first] == [("m1", "001"), ("m2", "002"), ("m3", "003")])
    want("a still gets no code", "s1" not in {c["id"] for c in first})
    want("a rerun gives the same codes", codes(rows, first) == first)
    later = rows + [reel("m4", "2026-12-04T10:00:00+00:00"), reel("m0", "2026-11-30T10:00:00+00:00")]
    second = codes(later, first)
    want("new Reels get the next numbers (m0, dated before all, 004; m4 005) and old codes do not move",
         second[:3] == first and [(c["id"], c["code"]) for c in second[3:]] == [("m0", "004"), ("m4", "005")])

    calls = []

    def stub(key, value):
        calls.append((key, value))

    with tempfile.TemporaryDirectory() as d:
        rec, path = Path(d) / "brand_posts.json", Path(d) / "upagain_filmcodes.json"
        rec.write_text(json.dumps({BRAND: rows, "old-man-winter": [reel("w1", "2026-11-01T10:00:00+00:00")]}), encoding="utf-8")
        with mock.patch.dict(os.environ, {FLAG: "0"}), contextlib.redirect_stdout(io.StringIO()):
            new = assign(record=rec, path=path, put=stub)
        stored = json.loads(path.read_text(encoding="utf-8"))
        want("assign, flag off: 3 codes written, the network function never called", len(new) == 3 and calls == [])
        want("assign: the file holds the list of {film, id, code}, indent 1",
             stored == first and path.read_text(encoding="utf-8") == json.dumps(first, indent=1) + "\n")
        want("assign: another brand's Reel gets no code", "w1" not in {c["id"] for c in stored})
        rec.write_text(json.dumps({BRAND: rows + [reel("m4", "2026-12-04T10:00:00+00:00")]}), encoding="utf-8")
        with mock.patch.dict(os.environ, {FLAG: "1"}), contextlib.redirect_stdout(io.StringIO()):
            new = assign(record=rec, path=path, put=stub)
            new2 = assign(row=reel("m5", "2026-12-05T10:00:00+00:00"), record=rec, path=path, put=stub)
            new3 = assign(record=rec, path=path, put=stub)
        want("assign, flag on: called once per new code (m4 004, then the passed row m5 005), none on a rerun",
             [c["code"] for c in new + new2] == ["004", "005"] and new3 == []
             and calls == [("code|m4", "004"), ("code|m5", "005")])
        want("assign: old codes did not move", json.loads(path.read_text(encoding="utf-8"))[:3] == first)
        calls.clear()
        with mock.patch.dict(os.environ, {FLAG: "1"}), contextlib.redirect_stdout(io.StringIO()):
            assign(record=rec, path=Path(d) / "fails.json", put=lambda k, v: (_ for _ in ()).throw(RuntimeError("stubbed")))
        want("assign: a failed KV write does not stop it, the file is still written", len(_load(Path(d) / "fails.json")) == 4)
        with contextlib.redirect_stdout(io.StringIO()):
            n = sync(path=path, put=stub)
        want("--sync writes every code", n == 5 and calls == [("code|" + c["id"], c["code"]) for c in _load(path)])

    keys = ["2026-12-14|visit||dm", "code|M1"]
    reads = []

    class R:
        def __init__(self, body=None, text=""):
            self.body, self.text = body, text

        def json(self):
            return self.body

    def get(url, **kw):
        if url.endswith("/keys"):
            return R({"success": True, "result": [{"name": k} for k in keys], "result_info": {}})
        reads.append(url.rsplit("/", 1)[1])
        return R(text="7")

    with mock.patch.dict(os.environ, {"CLOUDFLARE_ACCOUNT_ID": "x", "CLOUDFLARE_API_TOKEN": "x"}), \
            mock.patch.object(gc, "requests", mock.Mock(get=get)):
        found = gc.counts("", gc.UP_AGAIN)
    want("gift_counts.counts leaves out a code|M1 key and never reads it",
         found == {"2026-12-14|visit||dm": 7} and reads == ["2026-12-14|visit||dm"])
    print("filmcodes selftest: " + ("all pass" if ok else "FAILED"))
    return ok


if __name__ == "__main__":
    a = sys.argv[1:]
    if a == ["--selftest"]:
        sys.exit(0 if selftest() else 1)
    elif a == ["--sync"]:
        sync()
    elif not a:
        assign()
    else:
        sys.exit(__doc__)
