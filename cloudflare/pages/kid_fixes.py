"""The three fixes from the 5th grader test of 2026-11-13 (owner: "Yes, draft them"), as one set of edits that can
be applied to a draft copy or to the live files.

    python cloudflare/pages/kid_fixes.py draft     writes cloudflare/pages/drafts/masks.html and daughter.html
                                                   (preview server pages-draft, /drafts/masks.html)
    python cloudflare/pages/kid_fixes.py apply     the same edits to public/masks and public/daughter (owner's yes only)

1. Fewer numbers: one price for each pack on the mask page; "About the ratings" folded behind a tap on both pages.
2. No print under 14 px (the sticky bar's own text is left as it is: a bigger size would break its one line).
3. Three steps under the main buy button: what happens after the tap.
Each edit must match exactly once, or the script stops and writes nothing.
"""
import re
import sys
from pathlib import Path

HERE = Path(__file__).parent
STEPS_CSS = ("  .next { list-style: none; display: flex; gap: 8px; padding: 0; margin: 14px 0 0; counter-reset: n; "
             "font-family: Arial, Helvetica, sans-serif; font-size: 14px; color: var(--ink); }\n"
             "  .next li { flex: 1; text-align: center; counter-increment: n; line-height: 1.3; }\n"
             "  .next li::before { content: counter(n); display: block; width: 28px; height: 28px; line-height: 28px; "
             "margin: 0 auto 5px; border-radius: 50%; background: var(--deep); color: #fff; font-weight: bold; }\n"
             "  details.fine summary { cursor: pointer; text-decoration: underline; }\n")
STEPS = ('\n      <ol class="next"><li>Tap the button</li><li>Pay with PayPal or a card</li>'
         '<li>It comes to your door</li></ol>')


def once(text, old, new, what):
    if text.count(old) != 1:
        raise SystemExit(f"STOP: '{what}' matches {text.count(old)} times, not 1")
    return text.replace(old, new)


def fix(page, t):
    t = t.replace("font-size: 12px", "font-size: 14px")
    t = t.replace(".fine { font-size: 13.5px;", ".fine { font-size: 14px;")
    t = once(t, "color: var(--soft); font-size: 13px; }", "color: var(--soft); font-size: 14px; }", "footer size")
    t = once(t, "</style>", STEPS_CSS + "</style>", "style end")
    m = re.search(r'<p class="fine">About the ratings:(.*?)</p>', t, flags=re.S)
    if not m:
        raise SystemExit("STOP: no ratings paragraph")
    t = t.replace(m.group(0), '<details class="fine"><summary>About the ratings</summary><p class="fine">'
                  + m.group(1).strip() + "</p></details>")
    if page == "masks":
        t = once(t, ".opt small { font-size: 13px;", ".opt small { font-size: 14px;", "pack detail size")
        t = once(t, "$39.99<small>$13.33 a mask</small>", "$39.99", "3 pack per mask price")
        t = once(t, "$59.99<small>just under $12.00 a mask</small>", "$59.99", "5 pack per mask price")
        b = re.search(r'<a class="buy" id="buy"[^>]*>.*?</a>', t, flags=re.S)
    else:
        b = re.search(r'<a class="buy" id="buy1"[^>]*>.*?</a>', t, flags=re.S)
    if not b:
        raise SystemExit("STOP: no main buy button")
    return t.replace(b.group(0), b.group(0) + STEPS)


def main():
    mode = sys.argv[1] if len(sys.argv) > 1 else ""
    if mode not in ("draft", "apply"):
        raise SystemExit(__doc__)
    out = {}
    for page in ("masks", "daughter"):
        src = HERE / "public" / page / "index.html"
        t = fix(page, src.read_text(encoding="utf-8"))
        if mode == "draft":
            t = once(t, "<head>", f'<head>\n<base href="/public/{page}/">\n<meta name="robots" content="noindex">', "head")
            out[HERE / "drafts" / f"{page}.html"] = t
        else:
            out[src] = t
    for p, t in out.items():
        p.parent.mkdir(exist_ok=True)
        p.write_text(t, encoding="utf-8", newline="\n")
        print("wrote", p.relative_to(HERE))


if __name__ == "__main__":
    main()
