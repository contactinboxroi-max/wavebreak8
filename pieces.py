"""A piece is one film or one still for a brand account. It moves through six stages, each a numbered file in the
piece's own folder, experts/brands/<brand>/pieces/<piece>/: 1-idea.md, 2-chain.md, 3-shots.md, 4-cut.md,
5-check.md, 6-yes.md. What each stage must hold, and why: experts/CONTEXT.md. Blank starters: experts/_templates/piece/.

This tool checks form only: a stage's file is there and filled, and a cut uses only the shots its stage 3 passed.
Taste is the owner's eye and the posted numbers. Owner, 2026-11-22, "Yes" to building it where Jake Van Clief's
method (each stage's output is the next stage's input) and Kem's (a check decides, in code) meet. So:
  - the film tool (brand/reels/machine.py) and the stills tool (brand/reels/stills.py) refuse to cut a piece whose
    stages 1 to 3 are not done, or that uses a shot its 3-shots.md does not list; when the cut passes their check,
    they write 4-cut.md themselves;
  - brand_post.py refuses to post a piece whose six stages are not done.
Pieces made before that day are listed in experts/brands/<brand>/pieces/before-stages.txt and pass as they are.

    python pieces.py                        where every piece stands
    python pieces.py new <brand> <piece>    copy the blank stage files into a new piece folder
    python pieces.py check <brand> <piece>  what is missing, stage by stage, files on disk included
    python pieces.py --selftest"""
import datetime as dt
import re
import shutil
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE / "experts" / "brands"
TEMPLATE = HERE / "experts" / "_templates" / "piece"
STAGES = ("1-idea.md", "2-chain.md", "3-shots.md", "4-cut.md", "5-check.md", "6-yes.md")
DASHES = (chr(8211), chr(8212))
QUOTED = re.compile(r'"[^"\n]{2,}"|“[^”\n]{2,}”')
DATED = re.compile(r"20\d\d-\d\d-\d\d")
BLANK = re.compile(r"\{[^{}\n]*\}")
RESEARCH_FROM = "2026-11-23"


def folder(brand, piece):
    return ROOT / brand / "pieces" / piece


def before(brand):
    """The pieces made before the stages began: they cut and post as they are."""
    f = ROOT / brand / "pieces" / "before-stages.txt"
    if not f.exists():
        return set()
    return {ln.strip() for ln in f.read_text(encoding="utf-8").splitlines() if ln.strip() and not ln.startswith("#")}


def sections(text):
    out, name = {}, None
    for line in text.splitlines():
        if line.startswith("## "):
            name = line[3:].strip()
            out[name] = []
        elif name is not None:
            out[name].append(line)
    return {k: "\n".join(v).strip() for k, v in out.items()}


def rows(text):
    """A file's table body as lists of cells: the header row and the --- row left out."""
    cells = [[c.strip() for c in ln.strip().strip("|").split("|")] for ln in text.splitlines() if ln.strip().startswith("|")]
    return [c for c in cells[1:] if not all(set(x) <= set("-: ") for x in c)]


def stage_problems(brand, piece, n, on_disk=True):
    """What stage n of a piece still lacks, as a list (empty: the stage is done). on_disk=False checks the words
    only: in a cloud run the footage the stages name is not there (footage/ is kept out of git)."""
    name = STAGES[n - 1]
    f = folder(brand, piece) / name
    if not f.exists():
        return [f"{name} is missing"]
    text = f.read_text(encoding="utf-8")
    bad = []
    if BLANK.search(text):
        bad.append(f"{name} still holds a blank to fill: {BLANK.search(text).group(0)[:50]}")
    if any(c in text for c in DASHES):
        bad.append(f"{name} holds a dash")
    s = sections(text)

    def need(*heads):
        bad.extend(f"{name}: '{h}' is empty" for h in heads if not s.get(h))

    if n == 1:
        need("Tests", "Proven reference", "Research", "Go")
        ref = s.get("Proven reference", "")
        if ref and not (re.search(r"\d", ref) or ref.lower().startswith("new idea")):
            bad.append(f"{name}: the proven reference carries no numbers (or say 'New idea' and why)")
        # The best content stems from the research (owner, 2026-11-22): from 2026-11-23 a new piece names the
        # finding it rests on (python research.py for films). Pieces dated before then pass as they are.
        made = re.search(r"^date: *(20\d\d-\d\d-\d\d)", text, re.M)
        if made and made.group(1) >= RESEARCH_FROM and "research/findings/" not in s.get("Research", ""):
            bad.append(f"{name}: 'Research' names no research/findings/ file (python research.py for films)")
        go = s.get("Go", "")
        if go and not (QUOTED.search(go) and DATED.search(go)):
            bad.append(f"{name}: the go is not the owner's words, quoted and dated")
    elif n == 2:
        beats = rows(text)
        if len(beats) < 3:
            bad.append(f"{name}: fewer than three beats")
        if any(len(b) < 4 or not all(b[:4]) for b in beats):
            bad.append(f"{name}: a beat with an empty cell (shown, answers, leaves open)")
        read = s.get("Read off the chain", "")
        for k in ("Joke", "Hook", "Payoff", "Proven hook"):
            if not re.search(rf"^- {k}[^:\n]*:\s*\S", read, re.M):
                bad.append(f"{name}: '{k}' is not read off the chain")
    elif n == 3:
        shots = rows(text)
        if not shots:
            bad.append(f"{name}: no shot listed")
        for c in shots:
            if len(c) < 4 or not all(c[:4]):
                bad.append(f"{name}: a shot with an empty cell (file, checked against, seen)")
            elif on_disk and not (HERE / c[1].strip("`")).exists():
                bad.append(f"{name}: the shot's file is not on disk: {c[1]}")
    elif n == 4:
        if "check passes" not in text:
            bad.append(f"{name} does not say the tool's check passes")
    elif n == 5:
        need("Seen", "Guessed")
        sheets = re.findall(r"`([^`\n]+\.(?:jpg|png))`", s.get("Seen", ""))
        if not sheets:
            bad.append(f"{name}: 'Seen' names no frame sheet")
        elif on_disk and not any((HERE / p).exists() for p in sheets):
            bad.append(f"{name}: none of the frame sheets 'Seen' names is on disk")
    elif n == 6:
        if not (QUOTED.search(text) and DATED.search(text)):
            bad.append(f"{name}: the owner's words are not quoted and dated")
    return bad


def gate(brand, piece, upto, on_disk=True):
    """Every problem in stages 1 to `upto`, each stage named; empty when they are all done or the piece was made
    before the stages began."""
    if piece in before(brand):
        return []
    if not folder(brand, piece).is_dir():
        return [f"no piece folder: experts/brands/{brand}/pieces/{piece}/ (python pieces.py new {brand} {piece})"]
    return [p for n in range(1, upto + 1) for p in stage_problems(brand, piece, n, on_disk)]


def unlisted(brand, piece, files):
    """The files a cut uses that the piece's 3-shots.md does not list: a cut may use only the shots stage 3 passed."""
    if piece in before(brand):
        return []
    f = folder(brand, piece) / "3-shots.md"
    listed = {Path(c[1].strip("`")).name for c in rows(f.read_text(encoding="utf-8"))} if f.exists() else set()
    return [f"the cut uses {Path(x).name}, which 3-shots.md does not list" for x in files if Path(x).name not in listed]


def write_cut(brand, piece, tool, out, problems, note=""):
    """Stage 4, written by the tool that made the cut: a passing check writes it, a failing one removes it."""
    f = folder(brand, piece) / "4-cut.md"
    if piece in before(brand) or not f.parent.is_dir():
        return
    if problems:
        f.unlink(missing_ok=True)
        return
    rel = Path(out).resolve()
    rel = rel.relative_to(HERE).as_posix() if rel.is_relative_to(HERE) else str(out)
    f.write_text(f"# 4. Cut: {piece}\n\nWritten by `{tool}` on {dt.date.today().isoformat()}: `{rel}`"
                 f"{(', ' + note) if note else ''}. The tool's check passes.\n", encoding="utf-8")


def new(brand, piece):
    dest = folder(brand, piece)
    if dest.exists():
        raise SystemExit(f"{dest.relative_to(HERE)} already exists")
    dest.mkdir(parents=True)
    for src in sorted(TEMPLATE.glob("*.md")):
        if src.name in STAGES:
            text = src.read_text(encoding="utf-8").replace("{brand}", brand).replace("{piece}", piece)
            (dest / src.name).write_text(text.replace("{date}", dt.date.today().isoformat()), encoding="utf-8")
    print(f"{dest.relative_to(HERE)}: fill 1-idea.md first; what each stage needs: experts/CONTEXT.md")


def reached(brand, piece, on_disk=True):
    """The last stage done in a row from 1 (0: none), and the first stage's problems after it."""
    for n in range(1, 7):
        bad = stage_problems(brand, piece, n, on_disk)
        if bad:
            return n - 1, bad
    return 6, []


def status():
    for b in sorted(p for p in ROOT.iterdir() if (p / "pieces").is_dir()):
        pieces = sorted(p.name for p in (b / "pieces").iterdir() if p.is_dir())
        print(f"{b.name}: {len(pieces)} piece(s) in stages, {len(before(b.name))} made before the stages")
        for p in pieces:
            n, bad = reached(b.name, p)
            print(f"  {p:<18} stage {n} of 6 done" + (f"; next: {bad[0]}" if bad else ""))


def selftest():
    """Every handoff check, on a piece written into a scratch folder."""
    import tempfile
    global ROOT, HERE
    ok = True

    def want(label, cond):
        nonlocal ok
        print(f"  {label} {'OK' if cond else 'FAIL'}")
        ok = ok and bool(cond)

    real = ROOT, HERE
    with tempfile.TemporaryDirectory() as tmp:
        HERE = Path(tmp)
        ROOT = HERE / "experts" / "brands"
        d = folder("b", "p")
        d.mkdir(parents=True)
        (HERE / "clip.mp4").write_text("x")
        (HERE / "sheet.jpg").write_text("x")
        good = {
            "1-idea.md": '## Tests\nA\n\n## Proven reference\npeek-a, 1,499 views\n\n## Research\n"for my friends" (reviews)\n\n'
                         '## Go\n"go" (owner, 2026-11-22)\n',
            "2-chain.md": "| Beat | Shown | Answers | Leaves open |\n|---|---|---|---|\n| 0 s | a | opens | why? |\n"
                          "| 1 s | b | why: c | who? |\n| 2 s | d | who: e | send it |\n\n## Read off the chain\n"
                          "- Joke: j\n- Hook: h\n- Payoff on the product: p\n- Proven hook, moved: m\n",
            "3-shots.md": "| Shot | File | Checked against | Seen |\n|---|---|---|---|\n| one | `clip.mp4` | the photo | the face holds |\n",
            "5-check.md": "## Seen\n`sheet.jpg`, 4 a second\n\n## Guessed\nthe sound\n",
            "6-yes.md": '"Yes" (owner, 2026-11-22)\n',
        }
        for k, v in good.items():
            (d / k).write_text(v, encoding="utf-8")
        want("stages 1 to 3 of a filled piece are done", gate("b", "p", 3) == [])
        want("stage 4 is missing until a tool writes it", "4-cut.md is missing" in gate("b", "p", 6))
        write_cut("b", "p", "tool", HERE / "clip.mp4", [])
        want("a passing cut writes 4-cut.md, and then all six stages are done", gate("b", "p", 6) == [])
        write_cut("b", "p", "tool", HERE / "clip.mp4", ["a jump"])
        want("a failing cut removes 4-cut.md", not (d / "4-cut.md").exists())
        want("a cut may use a listed shot", unlisted("b", "p", [HERE / "clip.mp4"]) == [])
        want("a cut may not use a shot 3-shots.md does not list", unlisted("b", "p", [HERE / "other.mp4"]) != [])

        def broken(fname, text, upto=3, on_disk=True):
            keep = (d / fname).read_text(encoding="utf-8")
            (d / fname).write_text(text, encoding="utf-8")
            res = gate("b", "p", upto, on_disk)
            (d / fname).write_text(keep, encoding="utf-8")
            return res != []

        want("a blank left to fill fails", broken("1-idea.md", good["1-idea.md"] + "{the candidate}\n"))
        want("a dash fails", broken("1-idea.md", good["1-idea.md"] + "a " + DASHES[1] + " b\n"))
        want("a go not quoted and dated fails", broken("1-idea.md", good["1-idea.md"].replace('"go" (owner, 2026-11-22)', "go")))
        want("a reference without numbers fails", broken("1-idea.md", good["1-idea.md"].replace("1,499 views", "a hit")))
        want("'New idea' needs no numbers", not broken("1-idea.md", good["1-idea.md"].replace("peek-a, 1,499 views", "New idea: x")))
        want("a piece dated from 2026-11-23 must cite a finding", broken("1-idea.md", "date: 2026-11-23\n" + good["1-idea.md"]))
        want("citing a finding passes", not broken("1-idea.md", "date: 2026-11-23\n" + good["1-idea.md"].replace(
            "(reviews)", "(reviews, research/findings/2026-11-22-q-0001.md)")))
        want("an older piece needs no finding", not broken("1-idea.md", "date: 2026-11-22\n" + good["1-idea.md"]))
        want("two beats are too few", broken("2-chain.md", good["2-chain.md"].replace("| 2 s | d | who: e | send it |\n", "")))
        want("a beat with an empty cell fails", broken("2-chain.md", good["2-chain.md"].replace("| who: e |", "|  |")))
        want("a chain with no hook read off it fails", broken("2-chain.md", good["2-chain.md"].replace("- Hook: h\n", "")))
        want("a shot whose file is not on disk fails on the laptop", broken("3-shots.md", good["3-shots.md"].replace("clip.mp4", "gone.mp4")))
        want("in the cloud only the words are checked", not broken("3-shots.md", good["3-shots.md"].replace("clip.mp4", "gone.mp4"), on_disk=False))
        write_cut("b", "p", "tool", HERE / "clip.mp4", [])
        want("a check naming no frame sheet fails", broken("5-check.md", "## Seen\nlooked\n\n## Guessed\nx\n", upto=6))
        want("a yes without the owner's quoted words fails", broken("6-yes.md", "yes\n", upto=6))
        (ROOT / "b" / "pieces" / "before-stages.txt").write_text("# made before\nold\n", encoding="utf-8")
        want("a piece made before the stages passes as it is", gate("b", "old", 6) == [] and unlisted("b", "old", ["x.mp4"]) == [])
        want("a new piece with no folder is refused", gate("b", "nofolder", 3) != [])
    ROOT, HERE = real
    tpl = sorted(p.name for p in TEMPLATE.glob("*.md"))
    want("the blank starters are all there (stage 4 is written by the tools)",
         tpl == sorted(set(STAGES) - {"4-cut.md"}) or set(STAGES) - {"4-cut.md"} <= set(tpl))
    print(f"pieces selftest: {'all pass' if ok else 'FAILED'}")
    return ok


if __name__ == "__main__":
    a = sys.argv[1:]
    if "--selftest" in a:
        sys.exit(0 if selftest() else 1)
    if a[:1] == ["new"] and len(a) == 3:
        new(a[1], a[2])
    elif a[:1] == ["check"] and len(a) == 3:
        bad = gate(a[1], a[2], 6)
        print("\n".join(bad) if bad else f"{a[2]}: all six stages done")
    else:
        status()
