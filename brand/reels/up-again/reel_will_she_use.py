"""Up Again film 3, "will-she-use" (stage 3, solution aware): experts/brands/up-again/briefs/2026-12-03-funnel-batch.md.
Motion graphics in the same look as reel_bed_fit.py (owner, 2026-12-02: "make them good"). The steps are the
supplier's own photo, cut out; the plan is the live page's first three days plan (cloudflare/upagain/public/thanks.html):
a treat on step 1, then step 2, short tries a few times a day. No dog is drawn and no result is claimed. It ends on a
buyer's own photo of the same unit (owner: "In the end show the best buyer photos", "One is enough").

    python brand/reels/up-again/reel_will_she_use.py          the film and a sheet of eight frames
    python brand/reels/up-again/reel_will_she_use.py --sheet  only the sheet
    --piece=will-she-use-teach   the same film opening on our instruction, not the buyer's doubt (the twin test, 1-idea.md)"""
import sys
from pathlib import Path
import numpy as np
import cv2
from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
sys.path.insert(0, str(Path(__file__).resolve().parent))
from studio import REPO, W, H, Sound, caption, check, ease, music, render, sequence  # noqa: E402
from reel_bed_fit import AMBER, BUYER, NIGHT, PAPER, RUST, backdrop, pill  # noqa: E402

HERE = Path(__file__).parent
SRC = REPO / "cloudflare/upagain/public/img/steps-grey.jpg"
TREADS = [(185, 470), (262, 362)]          # step 1 and step 2, in the supplier photo's own pixels (640 x 640)
SIZE, CX, BASE = 640, W // 2, 1330          # the steps' height on screen, their centre, the floor they stand on
# piece: (the two opening lines, seed shift). The twin moves the grain and the light's drift so no frame repeats.
VARIANTS = {"will-she-use": (("Old dog won't", "use the steps?"), 0),
            "will-she-use-teach": (("Teach an old dog", "to use the steps."), 500)}
PIECE = next((a.split("=", 1)[1] for a in sys.argv if a.startswith("--piece=")), "will-she-use")
OPEN, SHIFT = VARIANTS[PIECE]


def cut():
    im = np.asarray(Image.open(SRC).convert("RGB"))
    fg = (im.min(axis=2) < 232).astype(np.uint8)
    fg = cv2.morphologyEx(fg, cv2.MORPH_CLOSE, np.ones((9, 9), np.uint8))
    n, lab, stats, _ = cv2.connectedComponentsWithStats(fg)
    keep = 1 + int(np.argmax(stats[1:, cv2.CC_STAT_AREA]))
    a = cv2.GaussianBlur(((lab == keep) * 255).astype(np.uint8), (3, 3), 0)
    rgba = Image.fromarray(np.dstack([im, a]))
    box = rgba.getbbox()
    s = SIZE / (box[3] - box[1])
    out = rgba.crop(box)
    return out.resize((int(out.width * s), SIZE), Image.LANCZOS), box, s


STEPS, BOX, S = cut()
X0, Y0 = CX - STEPS.width // 2, BASE - SIZE


def tread(i, bob):
    x, y = TREADS[i]
    return X0 + (x - BOX[0]) * S, Y0 + (y - BOX[1]) * S + bob


def bone(d, x, y, scale=1.0):
    """A small treat, drawn as a bone."""
    r, l = 16 * scale, 34 * scale
    for sx in (-l, l):
        for sy in (-r * 0.8, r * 0.8):
            d.ellipse([x + sx - r, y + sy - r, x + sx + r, y + sy + r], fill=PAPER)
    d.rounded_rectangle([x - l, y - r * 0.9, x + l, y + r * 0.9], int(r), fill=PAPER)


def scene(t, extra):
    im = Image.fromarray(backdrop(t + SHIFT / 100.0).astype(np.uint8)).convert("RGBA")
    d = ImageDraw.Draw(im)
    d.ellipse([-120, BASE - 50, W + 120, BASE + 240], fill=(52, 63, 79))
    bob = 5 * np.sin(t * 2.0)
    sh = Image.new("RGBA", im.size, (0, 0, 0, 0))
    ImageDraw.Draw(sh).ellipse([X0 + 20, BASE - 24, X0 + STEPS.width - 20, BASE + 30], fill=(0, 0, 0, 120))
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(14)))
    im.alpha_composite(STEPS, (X0, int(Y0 + bob)))
    extra(im, ImageDraw.Draw(im), bob)
    grain = np.random.default_rng(int(t * 1000) + 7 + SHIFT).normal(0, 3.2, (H, W, 1))
    return np.clip((np.asarray(im.convert("RGB")).astype(np.float32) + grain) / 255, 0, 1)


def drop(d, i, t, start, bob):
    """A treat falls onto tread i and settles with a small bounce."""
    if t < start:
        return
    x, y = tread(i, bob)
    k = min((t - start) / 0.45, 1.0)
    fall = (1 - ease(k)) * 420
    bounce = 10 * np.sin(min((t - start - 0.45) / 0.25, 1.0) * np.pi) if t > start + 0.45 else 0
    bone(d, x, y - 26 - fall - bounce)


def build():
    def hook(t, over):
        caption(over, OPEN[0], 170, size=110, name="InterDisplay-Black.otf")
        caption(over, OPEN[1], 300, size=110, name="InterDisplay-Black.otf")
        k = ease((t - 0.85) / 0.35)
        if k > 0:
            caption(over, "A 3 day plan.", 460 + (1 - k) * 40, size=104, name="InterDisplay-Black.otf", fill=AMBER, alpha=k)
        return scene(t, lambda im, d, bob: None)

    def step1(t, over):
        k = ease(t / 0.3)
        caption(over, "Treat on step 1", 220 + (1 - k) * 40, size=110, name="InterDisplay-Black.otf", alpha=k)
        return scene(t, lambda im, d, bob: drop(d, 0, t, 0.2, bob))

    def step2(t, over):
        k = ease(t / 0.3)
        caption(over, "Then step 2", 220 + (1 - k) * 40, size=110, name="InterDisplay-Black.otf", alpha=k)
        def extra(im, d, bob):
            drop(d, 0, 9.0, 0.0, bob)            # the first treat stays where it fell
            drop(d, 1, t, 0.2, bob)
        return scene(t, extra)

    def tries(t, over):
        k = ease(t / 0.3)
        caption(over, "Short tries,", 170 + (1 - k) * 40, size=104, name="InterDisplay-Black.otf", alpha=k)
        caption(over, "a few times a day.", 290 + (1 - k) * 40, size=96, name="InterDisplay-Black.otf", alpha=k)
        def extra(im, d, bob):
            drop(d, 0, 9.0, 0.0, bob); drop(d, 1, 9.0, 0.0, bob)
            for i in range(3):
                if t > 0.35 + 0.35 * i:
                    pill(d, f"Day {i + 1}", W / 2 + (i - 1) * 250, 480, fill=RUST if i < 2 else AMBER, ink=PAPER if i < 2 else NIGHT, size=46)
        return scene(t, extra)

    def end(t, over):
        k = ease(t / 0.35)
        z = 1.0 + 0.05 * min(t / 2.6, 1.0)
        bw = int(760 * z); bh = int(BUYER.height * bw / BUYER.width)
        photo = BUYER.resize((bw, bh), Image.LANCZOS)
        mask = Image.new("L", photo.size, 0)
        ImageDraw.Draw(mask).rounded_rectangle([0, 0, bw, bh], 36, fill=255)
        def extra(im, d, bob):
            drop(d, 0, 9.0, 0.0, bob); drop(d, 1, 9.0, 0.0, bob)
            im.alpha_composite(Image.new("RGBA", im.size, NIGHT + (int(235 * k),)))
            card = Image.new("RGBA", photo.size, (0, 0, 0, 0)); card.paste(photo, (0, 0), mask)
            card.putalpha(Image.fromarray((np.asarray(mask) * k).astype(np.uint8)))
            im.alpha_composite(card, (int(W / 2 - bw / 2), int(330 + (1 - k) * 60 - (bh - 1013) / 2)))
            pill(d, "A buyer's own photo", W / 2, 230, fill=PAPER, ink=NIGHT, size=44)
            if t > 1.2:
                kk = ease((t - 1.2) / 0.3)
                pill(d, "Link in bio", W / 2, 1210 + (1 - kk) * 30, size=60)
        return scene(t, extra)

    return sequence([(2.2, hook), (1.6, step1), (1.6, step2), (1.8, tries), (2.6, end)])


def sound(starts, total):
    s = Sound(total)
    music(s, REPO / "reels/music/mixkit-happy-spring-535.mp3", start=28.5, vol=0.30, fade_in=0.2, fade_out=1.2)
    s.thump(0.85, vol=0.35)
    for k in (1, 2):
        s.tick(starts[k] + 0.65, hz=1500, vol=0.09)        # a treat lands
        s.thump(starts[k] + 0.65, hz=120, vol=0.15, decay=0.05)
    for i in range(3):
        s.tick(starts[3] + 0.35 + 0.35 * i, hz=1900 + 200 * i, vol=0.07)
    s.thump(starts[4] + 0.05, vol=0.25)
    s.bell(starts[4] + 1.2, 783.99, vol=0.06, decay=0.8)
    return s


if __name__ == "__main__":
    frame, starts, total = build()
    out = HERE / f"{PIECE}.mp4"
    render(out, total, frame, sound(starts, total), [0.05, 1.3, starts[1] + 0.3, starts[1] + 1.2, starts[2] + 1.2, starts[3] + 1.4, starts[4] + 0.6, starts[4] + 2.2])
    if "--sheet" not in sys.argv:
        print(check(out, cuts=starts[1:]) or "check: ok")
