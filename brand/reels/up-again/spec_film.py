"""spec_film: a film from a spec, with no new film script.

A spec is JSON:
    {"film": "slug", "piece": "slug", "seconds": 9.8,
     "beats": [{"scene": "waits-by-bed", "from": 0.0, "to": 2.3, "words": ["line one", "line two"], "params": {}}],
     "end_card": true, "sound": {"ticks": true, "bell_at": 8.1}}

- film names the mp4 (brand/reels/up-again/<film>.mp4); piece is the piece folder under experts/brands/up-again/pieces/
  whose stages 1 to 3 must be done. Neither may be her-back, bed-days or his-chew: those films exist.
- seconds is the story's length. With end_card (default true) the 2.4 s buyer-photo card follows it, so the film is
  seconds + 2.4 long (4 to 20 in all). The beats run from 0 to seconds, one after the other with no gap or overlap.
- a beat is a scene of scenes.SCENES drawn from `from` to `to`, its own clock starting at 0 at `from`; words are 0 to 2
  rows ([] for none), shown over the whole beat and faded out in its last 0.3 s; params change the scene's defaults
  (a name the scene does not have is refused).
- sound: a soft pad under everything; ticks adds a small tick at every cut; bell_at rings one bell at that second of
  the film's own clock (it may fall on the end card, after seconds).
- every cut is passed to studio.check as planned: each beat start after the first, the start of the end card, and the
  cuts inside a scene (scene.cuts on its action clock, placed by scene.span across the beat).

    python brand/reels/up-again/spec_film.py <spec.json>          gate, render, check, write the piece's 4-cut.md
    python brand/reels/up-again/spec_film.py <spec.json> --at 2.0 one still at that second, in the scratch folder
    python brand/reels/up-again/spec_film.py <spec.json> --sheet  one still per beat on one sheet
    python brand/reels/up-again/spec_film.py <spec.json> --cuts   the frame before and the frame after every cut, on one sheet
    python brand/reels/up-again/spec_film.py --selftest           a 6 s film from a stub scene library, then the refusals

Stills and sheets go to $WB8_SCRATCH (else the temp folder) under anim/<film>. The scene library is
scenes.py beside this file, imported only when a spec's beats need it."""
import argparse
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path
from types import SimpleNamespace

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

HERE = Path(__file__).resolve().parent
REPO = HERE.parent.parent.parent
sys.path.insert(0, str(HERE.parent))
sys.path.insert(0, str(HERE))
from studio import FPS, H, W, Sound, caption, font, _note  # noqa: E402

BRAND = "up-again"
SCRATCH = Path(os.environ.get("WB8_SCRATCH", tempfile.gettempdir())) / "anim"
BUYER_PHOTO = REPO / "cloudflare/upagain/public/img/buyer-bed-dogs.jpg"
FORBIDDEN = {"her-back", "bed-days", "his-chew"}
SPEC_KEYS = {"film", "piece", "seconds", "beats", "end_card", "sound"}
BEAT_KEYS = {"scene", "from", "to", "words", "params"}
SOUND_KEYS = {"ticks", "bell_at"}
CARD_S = 2.4                                    # how long the buyer-photo card stays
WORD_Y, WORD_STEP, WORD_SIZE, FADE_OUT = 300, 86, 72, 0.3
NIGHT, RUST, PAPER = (24, 31, 41), (180, 99, 46), (247, 244, 238)


class SpecError(Exception):
    """A spec that cannot be made into a film: the message is one plain line."""


# ---- reading and checking a spec ----

def _num(v):
    return isinstance(v, (int, float)) and not isinstance(v, bool)


def _slug(spec, key):
    v = spec[key]
    if not isinstance(v, str) or not v or v != v.lower() or not all(c.isalnum() or c == "-" for c in v) \
            or v.startswith("-") or v.endswith("-") or "--" in v:
        raise SpecError(f"{key} must be a lowercase slug like 'my-film', not {v!r}")
    if v in FORBIDDEN:
        raise SpecError(f"{key} '{v}' is refused: that film already exists and rendering would overwrite it and its 4-cut.md")


def _unknown(got, allowed, where):
    extra = sorted(set(got) - allowed)
    if extra:
        raise SpecError(f"unknown key {extra[0]!r} in {where} (allowed: {', '.join(sorted(allowed))})")


def library():
    """The real scene library, imported only when asked for."""
    try:
        import scenes
    except ImportError as e:
        raise SpecError(f"the scene library brand/reels/up-again/scenes.py could not be loaded ({e})")
    return scenes


def _inner_cuts(b):
    """Film times of the cuts a scene makes inside its own beat. A scene's cuts are on its action clock; the beat plays
    the action seconds t0 to t1 (scene.span) across from to to."""
    sc = b["scene"]
    t0, t1 = sc.span(b["params"]) if hasattr(sc, "span") else (0.0, b["to"] - b["from"])
    return [b["from"] + (c - t0) * (b["to"] - b["from"]) / (t1 - t0) for c in getattr(sc, "cuts", ()) if t0 < c < t1]


def parse(raw, get_library=library):
    """A spec (a dict) checked and filled in: a Film. Keys, slugs and numbers are checked before the scene library is
    asked for; every refusal is a SpecError with one plain line."""
    if not isinstance(raw, dict):
        raise SpecError("the spec must be one JSON object")
    _unknown(raw, SPEC_KEYS, "the spec")
    for k in ("film", "piece", "seconds", "beats"):
        if k not in raw:
            raise SpecError(f"the spec has no {k!r}")
    _slug(raw, "film")
    _slug(raw, "piece")
    secs = raw["seconds"]
    if not _num(secs) or secs <= 0:
        raise SpecError(f"seconds must be a number above 0, not {secs!r}")
    end_card = raw.get("end_card", True)
    if not isinstance(end_card, bool):
        raise SpecError("end_card must be true or false")
    total = secs + (CARD_S if end_card else 0.0)
    if not 4 <= total <= 20:
        raise SpecError(f"the film would be {total:.1f} s long (4 to 20 wanted, the end card included)")
    snd = raw.get("sound", {})
    if not isinstance(snd, dict):
        raise SpecError("sound must be an object like {\"ticks\": true, \"bell_at\": 8.1}")
    _unknown(snd, SOUND_KEYS, "sound")
    ticks, bell = snd.get("ticks", False), snd.get("bell_at")
    if not isinstance(ticks, bool):
        raise SpecError("sound.ticks must be true or false")
    if bell is not None and (not _num(bell) or not 0 <= bell < total):
        raise SpecError(f"sound.bell_at must be a second inside the film (0 to {total:.1f}), not {bell!r}")
    beats = raw["beats"]
    if not isinstance(beats, list) or not beats:
        raise SpecError("beats must be a list with at least one beat")
    for i, b in enumerate(beats, 1):
        if not isinstance(b, dict):
            raise SpecError(f"beat {i} must be an object")
        _unknown(b, BEAT_KEYS, f"beat {i}")
        for k in ("scene", "from", "to"):
            if k not in b:
                raise SpecError(f"beat {i} has no {k!r}")
        if not _num(b["from"]) or not _num(b["to"]) or not 0 <= b["from"] < b["to"]:
            raise SpecError(f"beat {i}: from and to must be numbers with 0 <= from < to")
        words = b.get("words", [])
        if not isinstance(words, list) or len(words) > 2 or not all(isinstance(w, str) for w in words):
            raise SpecError(f"beat {i}: words must be a list of up to 2 strings ([] for none)")
        if not isinstance(b.get("params", {}), dict):
            raise SpecError(f"beat {i}: params must be an object")
    if abs(beats[0]["from"]) > 1e-6:
        raise SpecError("the first beat must start at 0")
    for i in range(1, len(beats)):
        if abs(beats[i]["from"] - beats[i - 1]["to"]) > 1e-6:
            kind = "a gap" if beats[i]["from"] > beats[i - 1]["to"] else "an overlap"
            raise SpecError(f"{kind} between beats {i} and {i + 1}: beat {i + 1} must start where beat {i} ends "
                            f"({beats[i - 1]['to']}), not at {beats[i]['from']}")
    if abs(beats[-1]["to"] - secs) > 1e-6:
        raise SpecError(f"the last beat must end at seconds ({secs}), not at {beats[-1]['to']}")
    lib = get_library()
    full = []
    for i, b in enumerate(beats, 1):
        if b["scene"] not in lib.SCENES:
            raise SpecError(f"unknown scene {b['scene']!r} in beat {i} (scenes: {', '.join(sorted(lib.SCENES))})")
        sc = lib.SCENES[b["scene"]]
        bad = sorted(set(b.get("params", {})) - set(sc.params))
        if bad:
            raise SpecError(f"beat {i}: scene {b['scene']!r} has no param {bad[0]!r} (it has: {', '.join(sorted(sc.params)) or 'none'})")
        full.append({"scene": sc, "name": b["scene"], "from": float(b["from"]), "to": float(b["to"]),
                     "words": list(b.get("words", [])), "params": {**sc.params, **b.get("params", {})}})
    cuts = [b["from"] for b in full[1:]] + ([float(secs)] if end_card else [])
    for b in full:
        cuts += _inner_cuts(b)
    cuts = sorted({round(c, 4) for c in cuts})
    return SimpleNamespace(film=raw["film"], piece=raw["piece"], seconds=float(secs), total=total, beats=full,
                           end_card=end_card, t_end=float(secs), ticks=ticks, bell_at=bell, cuts=cuts, lib=lib)


def read(path):
    """A spec file as a dict; a path is taken as given, else from the repo root."""
    p = Path(path)
    if not p.exists() and (REPO / path).exists():
        p = REPO / path
    if not p.exists():
        raise SpecError(f"no spec file {path}")
    try:
        return json.loads(p.read_text(encoding="utf-8"))
    except ValueError as e:
        raise SpecError(f"{p.name} is not valid JSON ({e})")


# ---- drawing ----

def grain(im, t):
    """A fine grain, new on every frame, over a finished picture: no two frames alike."""
    rng = np.random.default_rng(int(round(t * FPS)) + 3)
    return np.clip(np.asarray(im, np.float32) + rng.normal(0, 2.0, (H, W, 1)), 0, 255).astype(np.uint8)


def _smooth(x):
    x = min(max(x, 0.0), 1.0)
    return x * x * (3 - 2 * x)


def _pill(d, text, cx, cy, fill=RUST, ink=PAPER, size=46):
    f = font("InterDisplay-Bold.otf", size)
    w = d.textlength(text, font=f)
    _note(text, cx - w / 2 - 34, cy - size * 0.85, cx + w / 2 + 34, cy + size * 0.85)
    d.rounded_rectangle([cx - w / 2 - 34, cy - size * 0.85, cx + w / 2 + 34, cy + size * 0.85], int(size * 0.85), fill=fill)
    d.text((cx, cy), text, font=f, fill=ink, anchor="mm")


_card = {}


def end_card(tau):
    """The buyer's own photo of the steps, laid onto the page, then the link line. tau is seconds into the card."""
    if not _card:
        from sketch import INK, paper_grain
        _card.update(grain=paper_grain(W, H), ink=INK, photo=Image.open(BUYER_PHOTO).convert("RGB"))
    page = np.empty((H, W, 3), np.float32)
    page[:] = np.array(PAPER, np.float32) * _card["grain"][..., None]
    im = Image.fromarray(page.astype(np.uint8)).convert("RGBA")
    z = 1.0 + 0.04 * min(tau / 2.3, 1.0)
    photo = _card["photo"].crop((0, 90, _card["photo"].width, _card["photo"].height - 60))
    bw = int(740 * z)
    bh = int(photo.height * bw / photo.width)
    card = Image.new("RGBA", (bw + 36, bh + 36), (255, 255, 255, 255))
    card.paste(photo.resize((bw, bh), Image.LANCZOS), (18, 18))
    drop = 1 - _smooth(tau / 0.28)
    card = card.rotate(-2.0 + 4 * drop, resample=Image.BICUBIC, expand=True)
    sh = Image.new("RGBA", im.size, (0, 0, 0, 0))
    cx, cy = W // 2, int(682 - 70 * drop)
    ImageDraw.Draw(sh).rectangle([cx - card.width // 2 + 10, cy - card.height // 2 + 16,
                                  cx + card.width // 2 + 10, cy + card.height // 2 + 16], fill=(60, 50, 40, 70))
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(14)))
    im.alpha_composite(card, (cx - card.width // 2, cy - card.height // 2))
    tape = Image.new("RGBA", (190, 54), (236, 226, 196, 170))
    for x, y, a in ((cx - card.width // 2 + 40, cy - card.height // 2 - 20, 8), (cx + card.width // 2 - 220, cy - card.height // 2 - 14, -6)):
        im.alpha_composite(tape.rotate(a, expand=True, resample=Image.BICUBIC), (int(x), int(y)))
    d = ImageDraw.Draw(im)
    _pill(d, "A buyer's own photo", W / 2, 180, fill=NIGHT, ink=PAPER, size=54)
    _pill(d, "Bed steps for small old dogs", W / 2, 1160, fill=PAPER, ink=_card["ink"], size=56)
    if tau > 0.35:
        k = _smooth((tau - 0.35) / 0.3)
        _pill(d, "Link in bio", W / 2, 1262 - (1 - k) * 18, size=58)
    return np.asarray(im.convert("RGB"))


def make_frame(film):
    """frame(t) -> an RGB array for the film's second t. Drawings are held two frames each, but never past a cut."""
    def frame(t):
        if film.end_card and t + 1e-9 >= film.t_end:
            return grain(end_card(t - film.t_end), t)
        b = [x for x in film.beats if x["from"] <= t + 1e-9][-1]
        held = max(np.floor(t * FPS / 2) * 2 / FPS, b["from"])
        shapes, cam = b["scene"].draw(held - b["from"], b["to"] - b["from"], b["params"])
        arr = film.lib.frame(shapes, cam, t - b["from"])
        left = b["to"] - t
        if b["words"] and left > 0:
            over = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            for i, line in enumerate(b["words"]):
                caption(over, line, WORD_Y + i * WORD_STEP, size=WORD_SIZE, alpha=min(1.0, left / FADE_OUT))
            arr = np.asarray(Image.alpha_composite(Image.fromarray(arr).convert("RGBA"), over).convert("RGB"))
        return arr
    return frame


def make_sound(film):
    s = Sound(film.total)
    s.pad(0.0, film.total, [174.6, 220.0, 261.6], vol=0.024, attack=0.4, release=1.2)
    if film.ticks:
        for c in film.cuts:
            s.tick(c, hz=900, vol=0.05, decay=0.012)
    if film.bell_at is not None:
        s.bell(film.bell_at, 783.99, vol=0.06, decay=0.8)
    return s


def sheet_times(film):
    """Up to eight moments for the render's sheet: the middle of each beat, and of the end card."""
    mids = [(b["from"] + b["to"]) / 2 for b in film.beats] + ([film.t_end + CARD_S / 2] if film.end_card else [])
    if len(mids) > 8:
        mids = [mids[i] for i in sorted({int(i) for i in np.linspace(0, len(mids) - 1, 8)})]
    return sorted({min(round(m * FPS) / FPS, film.total - 2 / FPS) for m in mids})


# ---- running ----

def stills(film, frame, at, sheet):
    out = SCRATCH / film.film
    out.mkdir(parents=True, exist_ok=True)
    if at is not None:
        if not 0 <= at < film.total:
            raise SpecError(f"--at must be inside the film (0 to {film.total})")
        Image.fromarray(frame(at)).save(out / f"at-{at}.png")
        print(out / f"at-{at}.png")
        return
    times = [(b["from"] + b["to"]) / 2 for b in film.beats] + ([film.t_end + CARD_S / 2] if film.end_card else [])
    cols = min(4, len(times))
    rows = -(-len(times) // cols)
    page = Image.new("RGB", (cols * 280 + 10, rows * 490 + 10), "white")
    for k, t in enumerate(times):
        page.paste(Image.fromarray(frame(t)).resize((270, 480), Image.LANCZOS), (10 + (k % cols) * 280, 10 + (k // cols) * 490))
    page.save(out / "beats-sheet.jpg", quality=88)
    print(out / "beats-sheet.jpg")


def cut_pairs(film):
    """For each cut, the times of the last frame of the old shot and the first frame of the new one."""
    first, last = 1 / FPS, film.total - 1 / FPS
    return [(max(0.0, round(c * FPS) / FPS - first), min(round(c * FPS) / FPS, last)) for c in film.cuts]


def cut_strip(film, frame, out):
    """One sheet with, for every cut, the frame before it and the frame after it side by side, so a change of size or
    style across the cut (the same dog drawn two ways) shows without playing the film."""
    if not film.cuts:
        raise SpecError("the film has no cuts to show")
    cw, ch, per_row = 270, 480, 2
    cell = 2 * cw + 30
    rows = -(-len(film.cuts) // per_row)
    page = Image.new("RGB", (per_row * cell + 10, rows * (ch + 40) + 10), "white")
    draw = ImageDraw.Draw(page)
    for k, (cut, pair) in enumerate(zip(film.cuts, cut_pairs(film))):
        x, y = 10 + (k % per_row) * cell, 10 + (k // per_row) * (ch + 40)
        draw.text((x, y), f"cut at {cut:.2f} s: last frame before, first frame after", fill="black")
        for j, t in enumerate(pair):
            page.paste(Image.fromarray(frame(t)).resize((cw, ch), Image.LANCZOS), (x + j * (cw + 4), y + 20))
    page.save(out, quality=88)


def make(film, frame, mp4, gate):
    """Render, check and print the problems; with the gate, refuse first and write the piece's 4-cut.md after."""
    from studio import check, render
    pieces = None
    if gate:
        sys.path.insert(0, str(REPO))
        import pieces
        used = [HERE / "scenes.py"] + ([BUYER_PHOTO] if film.end_card else [])
        stop = pieces.gate(BRAND, film.piece, 3) + pieces.unlisted(BRAND, film.piece, used)
        if stop:
            raise SystemExit("not made: " + "; ".join(stop))
    render(mp4, film.total, frame, make_sound(film), sheet_times(film))
    problems = check(mp4, cuts=film.cuts)
    print("\n".join(problems) if problems else "no check problems")
    if pieces:
        pieces.write_cut(BRAND, film.piece, f"brand/reels/up-again/spec_film.py ({film.film} spec)", mp4, problems)
    return problems


# ---- the selftest: a stub scene library, no scenes.py ----

def _stub_library():
    def scene(bg, bar, cuts=(), flip=None):
        def draw(t_local, dur, params):
            a = t_local * 3.0 / dur                                   # the action clock, span (0, 3)
            return {"t": t_local, "bg": flip if cuts and a >= cuts[0] - 1e-9 else params["bg"], "bar": bar}, None
        return SimpleNamespace(params={"bg": bg}, draw=draw, cuts=cuts, span=lambda p=None: (0.0, 3.0))

    def frame(shapes, cam, t):
        im = np.empty((H, W, 3), np.uint8)
        im[:] = shapes["bg"]
        x = int(100 + (shapes["t"] * 240) % 700)
        im[800:1000, x:x + 160] = shapes["bar"]
        return grain(im, t)

    return SimpleNamespace(SCENES={"stub-light": scene((236, 232, 224), (40, 60, 90)),
                                   "stub-dark": scene((22, 28, 38), (230, 170, 90)),
                                   "stub-inner": scene((236, 232, 224), (40, 60, 90), cuts=(1.0,), flip=(22, 28, 38))}, frame=frame)


def _refused(raw, lib=None):
    try:
        parse(raw, lambda: lib or _stub_library())
    except SpecError as e:
        return str(e)
    return None


def _cli(spec, tmp):
    f = Path(tmp) / "bad.json"
    f.write_text(json.dumps(spec), encoding="utf-8")
    r = subprocess.run([sys.executable, str(Path(__file__).resolve()), str(f)], capture_output=True, text=True, cwd=REPO)
    return r.returncode, r.stdout + r.stderr


def selftest():
    from studio import check
    good = {"film": "selftest", "piece": "selftest", "seconds": 6, "end_card": True,
            "sound": {"ticks": True, "bell_at": 6.7},
            "beats": [{"scene": "stub-inner", "from": 0, "to": 2.0, "words": ["Stub line one", "stub line two"]},
                      {"scene": "stub-light", "from": 2.0, "to": 3.5},
                      {"scene": "stub-dark", "from": 3.5, "to": 6.0, "words": ["Third beat"], "params": {"bg": [20, 26, 36]}}]}
    bad = []
    for name, raw, want in (
            ("unknown key", {**good, "colour": "red"}, "unknown key 'colour'"),
            ("unknown beat key", {**good, "beats": [{**good["beats"][0], "extra": 1}] + good["beats"][1:]}, "unknown key 'extra'"),
            ("unknown scene", {**good, "beats": [{**good["beats"][0], "scene": "no-such-scene"}] + good["beats"][1:]}, "unknown scene"),
            ("unknown param", {**good, "beats": [{**good["beats"][0], "params": {"nope": 1}}] + good["beats"][1:]}, "no param 'nope'"),
            ("gap between beats", {**good, "beats": [good["beats"][0], {**good["beats"][1], "from": 2.3}] + good["beats"][2:]}, "a gap between beats 1 and 2"),
            ("overlap between beats", {**good, "beats": [good["beats"][0], {**good["beats"][1], "from": 1.5}] + good["beats"][2:]}, "an overlap between beats 1 and 2"),
            ("three word rows", {**good, "beats": [{**good["beats"][0], "words": ["a", "b", "c"]}] + good["beats"][1:]}, "up to 2 strings"),
            ("beats short of seconds", {**good, "seconds": 7}, "must end at seconds"),
            *[(f"slug {s} as {k}", {**good, k: s}, "refused") for k in ("film", "piece") for s in sorted(FORBIDDEN)]):
        msg = _refused(raw)
        ok = bool(msg) and want in msg and "\n" not in msg
        print(f"refuses {name}: {'ok' if ok else 'FAILED'}" + (f" ({msg})" if msg else " (it was accepted)"))
        if not ok:
            bad.append(f"refusal: {name}")
    with tempfile.TemporaryDirectory() as tmp:
        for name, raw in (("unknown key", {**good, "colour": "red"}), ("forbidden slug", {**good, "film": "her-back"})):
            code, text = _cli(raw, tmp)
            ok = code == 1 and "Traceback" not in text and len(text.strip().splitlines()) == 1
            print(f"command line refuses {name}: exit {code}, {'ok' if ok else 'FAILED: ' + text.strip()[:200]}")
            if not ok:
                bad.append(f"command line: {name}")
    film = parse(good, _stub_library)
    SCRATCH.mkdir(parents=True, exist_ok=True)
    work = tempfile.TemporaryDirectory(prefix="spec-film-selftest-", dir=SCRATCH)   # its own folder: two runs never share a file
    mp4 = Path(work.name) / "selftest.mp4"
    problems = make(film, make_frame(film), mp4, gate=False)
    if problems:
        bad.append("check problems on the selftest film")
    inner = [c for c in film.cuts if abs(c - 2.0 / 3) < 0.01]
    print(f"cuts passed to check: {film.cuts} (the stub scene's inner cut is {inner})")
    if len(inner) != 1 or len(film.cuts) != 4:
        bad.append("the scene's inner cut is not among the planned cuts")
    for c in film.cuts:
        if not check(mp4, cuts=[x for x in film.cuts if x != c]):
            print(f"check with the cut at {c} left out: FAILED, it passed")
            bad.append(f"check did not notice a dropped cut at {c}")
    print("check with any one cut left out: " + ("flags it, ok" if not any(b.startswith("check did not") for b in bad) else "FAILED"))
    frame = make_frame(film)
    strip = Path(work.name) / "cuts.jpg"
    cut_strip(film, frame, strip)
    jumps = [float(np.abs(frame(a).astype(int) - frame(b).astype(int)).mean()) for a, b in cut_pairs(film)]
    ok = strip.exists() and Image.open(strip).size == (2 * (2 * 270 + 30) + 10, 2 * 520 + 10) and min(jumps) > 30
    print(f"cut strip: {len(jumps)} cuts, smallest change across a cut {min(jumps):.0f}, " + ("ok" if ok else "FAILED"))
    if not ok:
        bad.append("the cut strip did not show every cut")
    work.cleanup()
    print("selftest: " + ("FAILED " + "; ".join(bad) if bad else "ok"))
    return 1 if bad else 0


def main(argv):
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("spec", nargs="?", help="a spec JSON file, from the repo root or as given")
    ap.add_argument("--at", type=float, help="write one still at this second and stop")
    ap.add_argument("--sheet", action="store_true", help="write one still per beat on one sheet and stop")
    ap.add_argument("--cuts", action="store_true", help="write the frame before and after every cut on one sheet and stop")
    ap.add_argument("--no-gate", action="store_true", help="skip the piece gate (the selftest only)")
    ap.add_argument("--selftest", action="store_true")
    a = ap.parse_args(argv)
    try:
        if a.selftest:
            return selftest()
        if a.no_gate:
            raise SpecError("--no-gate is only for --selftest")
        if not a.spec:
            raise SpecError("give a spec file, or --selftest")
        film = parse(read(a.spec))
        frame = make_frame(film)
        if a.cuts:
            out = SCRATCH / film.film
            out.mkdir(parents=True, exist_ok=True)
            cut_strip(film, frame, out / "cuts-sheet.jpg")
            print(out / "cuts-sheet.jpg")
            return 0
        if a.at is not None or a.sheet:
            stills(film, frame, a.at, a.sheet)
            return 0
        return 1 if make(film, frame, HERE / f"{film.film}.mp4", gate=True) else 0
    except SpecError as e:
        print(f"spec_film: {e}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
