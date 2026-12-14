"""upagain_reads.py: one stored insights read of every Up Again Reel, taken 24 to 30 hours after it posted.

    python upagain_reads.py run          read every Reel that is due and append its line to product data/upagain_reads.jsonl
    python upagain_reads.py --selftest   check the window, the late rule and the stored line, with no network

The hourly runner (reel_schedule.py run) calls run() on every run. A Reel row of `up-again` in
product data/brand_posts.json (its posting time is the row's `at`) is due once, when the reads file has no line with
its id, and either:
- it posted 24 to 30 hours ago (on time), or
- it posted on or after READS_FROM and is past 30 hours (late: a missed hour, stored with its real hours and
  "late": true, never as a 24 hour read).
A Reel posted before READS_FROM and past 30 hours is history and is never read. Under 24 hours it is not due yet.

One JSON line per Reel: film, id (the Instagram media id), at (when it posted), read_at, hours (real, one decimal),
late, views, reach, skip_rate (percent), avg_watch (milliseconds, as Meta gives it), saves, shares, comments,
fb_plays (the Facebook copy's plays, null when the row has no Facebook copy). A metric Meta does not return is
stored as null. When only the Facebook read fails, the line is still stored, with fb_plays null and the reason in
fb_error. When the Instagram read fails, nothing is stored for that Reel, so the next run tries it again."""
import sys, json, datetime, tempfile, io, contextlib
from pathlib import Path
import brand_post as b

HERE = Path(__file__).resolve().parent
BRAND = "up-again"
READS = HERE / "product data" / "upagain_reads.jsonl"
READS_FROM = datetime.datetime(2026, 12, 14, 0, 0, 0, tzinfo=datetime.timezone.utc)
ON_TIME = (24, 30)          # hours after posting, both ends included
METRICS = "views,reach,shares,saved,likes,comments,ig_reels_avg_watch_time,reels_skip_rate"   # brand_post.status, for a Reel
FIELDS = {"views": "views", "reach": "reach", "skip_rate": "reels_skip_rate", "avg_watch": "ig_reels_avg_watch_time",
          "saves": "saved", "shares": "shares", "comments": "comments"}       # stored name: Meta's metric name


def _t(s):
    return datetime.datetime.fromisoformat(s.replace("Z", "+00:00"))


def _hours(row, now):
    return (now - _t(row["at"])).total_seconds() / 3600


def due(rows, done_ids, now, reads_from=READS_FROM):
    """The Reel rows to read now, as (row, late) pairs: on time at 24 to 30 hours, late past 30 hours only when the
    row posted on or after reads_from. A row whose id is in done_ids, or that is not a Reel, is never picked."""
    out = []
    for r in rows:
        if not r.get("id") or r["id"] in done_ids or b.kind_of(r) != "reel":
            continue
        h = _hours(r, now)
        if ON_TIME[0] <= h <= ON_TIME[1]:
            out.append((r, False))
        elif h > ON_TIME[1] and _t(r["at"]) >= reads_from:
            out.append((r, True))
    return out


def _values(got):
    return {d["name"]: (d.get("values") or [{}])[0].get("value") for d in got.get("data", [])}


def read_ids(reads):
    """The ids that already have a line in the reads file (a missing file means no reads yet)."""
    if not reads.exists():
        return set()
    return {json.loads(x)["id"] for x in reads.read_text(encoding="utf-8").splitlines() if x.strip()}


def run(now=None, record=None, reads=None, call=None):
    """Read every due Up Again Reel and append one line each to the reads file. Returns the number of lines written."""
    now = now or datetime.datetime.now(datetime.timezone.utc)
    record, reads, call = Path(record or b.RECORD), Path(reads or READS), call or b.call
    rows = json.loads(record.read_text(encoding="utf-8")).get(BRAND, [])
    todo = sorted(due(rows, read_ids(reads), now), key=lambda x: _t(x[0]["at"]))
    n = 0
    for r, late in todo:
        try:
            ig = _values(call(BRAND, "GET", f"{r['id']}/insights", metric=METRICS))
            line = {"film": r.get("film"), "id": r["id"], "at": r["at"], "read_at": now.isoformat(),
                    "hours": round(_hours(r, now), 1), "late": late}
            line.update({k: ig.get(m) for k, m in FIELDS.items()})
            line["fb_plays"] = None
            if r.get("fb"):
                try:
                    line["fb_plays"] = _values(call(BRAND, "GET", f"{r['fb']}/video_insights")).get("fb_reels_total_plays")
                except Exception as ex:
                    line["fb_error"] = str(ex)
        except Exception as ex:
            print(f"UP AGAIN READ FAILED {r.get('film')} ({r['id']}): {ex}")
            continue
        with open(reads, "a", encoding="utf-8", newline="\n") as f:
            f.write(json.dumps(line, ensure_ascii=False) + "\n")
        n += 1
        print(f"UP AGAIN READ {line['film']} at {line['hours']} hours{' (late)' if late else ''}: views {line['views']}, "
              f"reach {line['reach']}, skip {line['skip_rate']}%, saves {line['saves']}, shares {line['shares']}, "
              f"Facebook plays {line['fb_plays']}" + (f" (Facebook read failed: {line['fb_error']})" if "fb_error" in line else ""))
    if not todo:
        print("UP AGAIN READS: none due")
    return n


def selftest():
    ok = True

    def want(label, cond):
        nonlocal ok
        print(f"  {label} {'OK' if cond else 'FAIL'}")
        ok = ok and bool(cond)

    H = datetime.timedelta(hours=1)
    now = datetime.datetime(2026, 12, 20, 12, 0, 0, tzinfo=datetime.timezone.utc)

    def row(h, rid, **kw):
        return {"film": "film-" + rid, "id": rid, "at": (now - h * H).isoformat(), **kw}

    rows = [row(23, "a23"), row(25, "a25"), row(31, "a31")]
    got = due(rows, set(), now, now - 26 * H)
    want("case 1: of rows at 23, 25 and 31 hours (reads_from 26 hours ago) only the 25 hour row is picked",
         [r["id"] for r, _ in got] == ["a25"])
    want("case 1: the 25 hour row is on time (late false)", [late for _, late in got] == [False])
    got = due([row(40, "b40")], set(), now, now - 48 * H)
    want("case 2: a 40 hour row posted after reads_from (48 hours ago) is picked, late true",
         [(r["id"], late) for r, late in got] == [("b40", True)])
    want("a 25 hour row already in the reads file is not picked again", due(rows, {"a25"}, now, now - 26 * H) == [])
    want("a 40 hour late row already in the reads file is not picked again",
         due([row(40, "b40")], {"b40"}, now, now - 48 * H) == [])
    want("a still at 25 hours is not picked", due([row(25, "s25", kind="still")], set(), now, now - 26 * H) == [])

    ig_full = {"views": 120, "reach": 100, "shares": 1, "saved": 3, "likes": 4, "comments": 2,
               "ig_reels_avg_watch_time": 6519, "reels_skip_rate": 34.9}
    calls = []

    def fake(brand, method, path, **params):
        calls.append((brand, method, path, params))
        if method != "GET":
            raise AssertionError("the selftest stub only answers GET")
        if path == "bad/insights" or path == "fbad/video_insights":
            raise RuntimeError("Meta GET " + path + ": stubbed failure")
        if path.endswith("/video_insights"):
            return {"data": [{"name": "fb_reels_total_plays", "values": [{"value": 77}]}]}
        ig = dict(ig_full)
        if path == "r25/insights":
            del ig["reels_skip_rate"]
        return {"data": [{"name": k, "values": [{"value": v}]} for k, v in ig.items()]}

    assert now - 40 * H >= READS_FROM and now - 200 * H < READS_FROM
    record = {BRAND: [row(200, "old"), row(40, "r40"), row(27, "r27", fb="fbad"), row(26, "bad"),
                      row(25, "r25", fb="f25"), row(23, "r23")],
              "old-man-winter": [row(25, "omw25")]}
    with tempfile.TemporaryDirectory() as d:
        rec, reads = Path(d) / "brand_posts.json", Path(d) / "upagain_reads.jsonl"
        rec.write_text(json.dumps(record), encoding="utf-8")
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            n = run(now=now, record=rec, reads=reads, call=fake)
        lines = {x["id"]: x for x in map(json.loads, reads.read_text(encoding="utf-8").splitlines())}
        want("stubbed run: 3 lines written (r40, r27, r25), the failed row skipped", n == 3 and sorted(lines) == ["r25", "r27", "r40"])
        want("stubbed run: the failed row printed a plain line and did not stop the others",
             "UP AGAIN READ FAILED film-bad (bad)" in out.getvalue())
        want("stubbed run: no read of a row at 23 hours, a history row, or another brand",
             not any(c[2].split("/")[0] in ("r23", "old", "omw25") for c in calls))
        want("stubbed run: Instagram read with brand_post.status's metric list",
             ("up-again", "GET", "r25/insights", {"metric": METRICS}) in calls)
        want("stubbed run: Facebook plays read from the copy's video_insights",
             ("up-again", "GET", "f25/video_insights", {}) in calls)
        want("stubbed run: the 25 hour line holds exactly the expected fields and values", lines.get("r25") == {
            "film": "film-r25", "id": "r25", "at": (now - 25 * H).isoformat(), "read_at": now.isoformat(),
            "hours": 25.0, "late": False, "views": 120, "reach": 100, "skip_rate": None, "avg_watch": 6519,
            "saves": 3, "shares": 1, "comments": 2, "fb_plays": 77})
        want("stubbed run: the 40 hour line is late, hours 40.0, fb_plays null (no Facebook copy)",
             {k: lines.get("r40", {}).get(k) for k in ("late", "hours", "fb_plays", "skip_rate")} ==
             {"late": True, "hours": 40.0, "fb_plays": None, "skip_rate": 34.9})
        want("stubbed run: a failed Facebook read keeps the line, fb_plays null with the reason",
             lines.get("r27", {}).get("fb_plays") is None and "stubbed failure" in lines.get("r27", {}).get("fb_error", ""))
        with contextlib.redirect_stdout(io.StringIO()):
            n2 = run(now=now, record=rec, reads=reads, call=fake)
        want("second run: nothing read again, the file still holds 3 lines",
             n2 == 0 and len(reads.read_text(encoding="utf-8").splitlines()) == 3)
    print("upagain_reads selftest: " + ("all pass" if ok else "FAILED"))
    return ok


if __name__ == "__main__":
    a = sys.argv[1:]
    if a == ["--selftest"]:
        sys.exit(0 if selftest() else 1)
    elif a == ["run"]:
        run()
    else:
        sys.exit(__doc__)
