"""One line under the buy button's three steps on the mask page and the necklace page: a buyer needs no PayPal
account (owner: "Draft it", 2026-11-14). PayPal's first screen is headed "Log in to your PayPal account" and the
card button sits below it; on 2026-11-14 the two ad runs had 10 buy taps and 0 payments.

    python cloudflare/pages/card_line.py draft     writes cloudflare/pages/drafts/masks.html and daughter.html
                                                   (preview server pages-draft, /drafts/masks.html)
    python cloudflare/pages/card_line.py apply     the same edit to public/masks and public/daughter (owner's yes only)

The quoted words are PayPal's own button, read on all four buttons on 2026-11-14. "Pay with PayPal or a card." is
taken off the refund line, since step 2 and the new line both say it. Each edit must match exactly once.
Delete this file once the line is live or dropped.
"""
import sys
from pathlib import Path

HERE = Path(__file__).parent
STEPS_END = "<li>It comes to your door</li></ol>"
LINE = ('\n      <p class="fine"><b>No PayPal account needed.</b> On the next screen, tap '
        "&ldquo;Pay with Debit or Credit Card&rdquo;.</p>")


def once(text, old, new, what):
    if text.count(old) != 1:
        raise SystemExit(f"STOP: '{what}' matches {text.count(old)} times, not 1")
    return text.replace(old, new)


def main():
    mode = sys.argv[1] if len(sys.argv) > 1 else ""
    if mode not in ("draft", "apply"):
        raise SystemExit(__doc__)
    for page in ("masks", "daughter"):
        src = HERE / "public" / page / "index.html"
        t = once(src.read_text(encoding="utf-8"), STEPS_END, STEPS_END + LINE, "end of the three steps")
        t = once(t, "</b> Pay with PayPal or a card.</p>", "</b></p>", "refund line's tail")
        out = src
        if mode == "draft":
            t = once(t, "<head>", f'<head>\n<base href="/public/{page}/">\n<meta name="robots" content="noindex">', "head")
            out = HERE / "drafts" / f"{page}.html"
            out.parent.mkdir(exist_ok=True)
        out.write_text(t, encoding="utf-8", newline="\n")
        print("wrote", out.relative_to(HERE))


if __name__ == "__main__":
    main()
