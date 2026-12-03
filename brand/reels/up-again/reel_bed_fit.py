"""Up Again film 4, "bed-fit" (stage 4, product aware): experts/brands/up-again/briefs/2026-12-03-funnel-batch.md.
Motion graphics made in code (owner, 2026-12-02: "I don't mind motion graphics, code only films", after the first
cut of flat cards was "so bad"). Brand colours from the live page. The steps are the supplier's own photo
(cloudflare/upagain/public/img/steps-grey.jpg), cut out and drawn to true scale against a 23 in bed; the sizes are
the supplier's (top step 18 in, beds up to about 23 in); "dogs up to 25 lb" is the owner's limit. Music: Mixkit
"Happy Spring" (reels/music/README.md). Words through studio.caption, so studio.check lists any outside the safe zone.

    python brand/reels/up-again/reel_bed_fit.py          the film and a sheet of eight frames
    python brand/reels/up-again/reel_bed_fit.py --sheet  only the sheet
    --piece=bed-fit-mine   the same film opening on the buyer's own question (the twin test, 1-idea.md)"""
import sys
from pathlib import Path
import numpy as np
import cv2
from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from studio import REPO, W, H, Sound, _note, caption, check, ease, font, music, render, sequence  # noqa: E402

HERE = Path(__file__).parent
SLATE, NIGHT, RUST, AMBER, PAPER, WOOD = (46, 58, 74), (24, 31, 41), (180, 99, 46), (236, 160, 84), (247, 244, 238), (138, 90, 59)
FLOOR, TOP = 1290, 690                      # the floor and the mattress top: a 23 in bed
PX = (FLOOR - TOP) / 23.0                   # pixels per inch
BED_X = 600                                 # the bed's front edge


def cutout():
    """The supplier's steps photo with its white background removed, trimmed, scaled so the top step is 18 in."""
    im = np.asarray(Image.open(REPO / "cloudflare/upagain/public/img/steps-grey.jpg").convert("RGB"))
    fg = (im.min(axis=2) < 232).astype(np.uint8)
    fg = cv2.morphologyEx(fg, cv2.MORPH_CLOSE, np.ones((9, 9), np.uint8))
    n, lab, stats, _ = cv2.connectedComponentsWithStats(fg)
    keep = 1 + int(np.argmax(stats[1:, cv2.CC_STAT_AREA]))
    a = cv2.GaussianBlur(((lab == keep) * 255).astype(np.uint8), (3, 3), 0)
    rgba = Image.fromarray(np.dstack([im, a]))
    rgba = rgba.crop(rgba.getbbox())
    h = int(18 * PX)
    return rgba.resize((int(rgba.width * h / rgba.height), h), Image.LANCZOS)


STEPS = cutout()
BUYER = Image.open(REPO / "cloudflare/upagain/public/img/buyer-bed-dogs.jpg").convert("RGB")
LOOK = None
# piece: (opening lines, size of each, seed shift). The twin moves the grain and the light's drift so no frame repeats.
VARIANTS = {"bed-fit": ((("Before you buy", 96), ("dog stairs,", 128), ("measure this.", 104)), 0),
            "bed-fit-mine": ((("Will dog stairs", 96), ("fit my bed?", 128), ("Measure this.", 104)), 500)}
PIECE = next((a.split("=", 1)[1] for a in sys.argv if a.startswith("--piece=")), "bed-fit")
OPEN, SHIFT = VARIANTS.get(PIECE, VARIANTS["bed-fit"])


def backdrop(t):
    """A deep slate gradient with a warm light that drifts, so no frame is ever still."""
    y = np.linspace(0, 1, H)[:, None, None]
    base = np.array(SLATE)[None, None] * (1 - y) + np.array(NIGHT)[None, None] * y
    t = t + SHIFT / 100.0
    gx, gy = 760 + 60 * np.sin(t * 0.7), 520 + 40 * np.cos(t * 0.5)
    xs, ys = np.meshgrid(np.arange(W), np.arange(H))
    glow = np.exp(-(((xs - gx) / 520.0) ** 2 + ((ys - gy) / 620.0) ** 2))[..., None]
    return np.clip(base + glow * np.array([70, 42, 18]) * 0.55, 0, 255)


def bed(d):
    d.ellipse([-120, FLOOR - 40, W + 120, FLOOR + 230], fill=(52, 63, 79))                  # a rug, so the floor is a room
    d.line([(0, FLOOR), (W, FLOOR)], fill=(92, 104, 120), width=4)
    d.rounded_rectangle([W - 36, TOP - 330, W + 40, FLOOR - 120], 18, fill=WOOD)            # the headboard
    for x in (BED_X + 20, W - 60):
        d.rectangle([x, TOP + 200, x + 30, FLOOR], fill=WOOD)                               # short legs under the duvet
    d.rectangle([BED_X, TOP + 120, W, TOP + 200], fill=(112, 72, 46))                       # the frame, mostly hidden
    d.rounded_rectangle([BED_X - 4, TOP - 6, W + 40, TOP + 60], 30, fill=(250, 247, 240))  # the mattress top
    hem = [(BED_X - 10, TOP + 20)] + [(x, TOP + 205 + 14 * np.sin((x - BED_X) / 38.0)) for x in range(BED_X - 10, W + 41, 12)] + [(W + 40, TOP + 20)]
    d.polygon(hem, fill=(236, 228, 214))                                                  # the duvet hanging over the side
    for x in range(BED_X + 60, W, 110):
        d.line([(x, TOP + 40), (x - 6, TOP + 190)], fill=(222, 212, 196), width=4)          # soft folds
    d.polygon([(BED_X + 230, TOP - 4), (BED_X + 360, TOP - 4), (BED_X + 372, TOP + 212), (BED_X + 238, TOP + 200)], fill=RUST)  # a throw
    d.rounded_rectangle([W - 280, TOP - 74, W - 46, TOP + 8], 36, fill=(255, 253, 248))     # a pillow


def tape(d, grow, t):
    """An amber tape measure rising from the floor beside the bed, inch marks and numbers on it."""
    x, top = BED_X - 70, FLOOR - (FLOOR - TOP) * grow
    d.rectangle([x, top, x + 46, FLOOR], fill=AMBER)
    for k in range(0, 24):
        y = FLOOR - k * PX
        if y < top:
            break
        d.line([(x, y), (x + (24 if k % 2 == 0 else 14), y)], fill=NIGHT, width=3)
        if k % 4 == 0 and k:
            d.text((x + 30, y), str(k), font=font("InterDisplay-Bold.otf", 22), fill=NIGHT, anchor="lm")
    d.rounded_rectangle([x - 20, FLOOR - 36, x + 66, FLOOR + 6], 10, fill=RUST)          # the tape's case
    inch = int(round(23 * grow))
    bx, by = x - 30, max(top - 20, TOP + 40)
    d.rounded_rectangle([bx - 150, by - 46, bx, by + 30], 22, fill=PAPER)
    d.text((bx - 75, by - 8), f"{inch} in", font=font("InterDisplay-Black.otf", 44), fill=NIGHT, anchor="mm")


def picture(t, draw):
    im = Image.fromarray(backdrop(t).astype(np.uint8)).convert("RGBA")
    d = ImageDraw.Draw(im)
    bed(d)
    draw(im, d)
    grain = np.random.default_rng(int(t * 1000) + SHIFT).normal(0, 3.2, (H, W, 1))     # a light film grain, new each frame
    return np.clip((np.asarray(im.convert("RGB")).astype(np.float32) + grain) / 255, 0, 1)


def place_steps(im, x, y, alpha=1.0):
    shadow = Image.new("RGBA", im.size, (0, 0, 0, 0))
    ImageDraw.Draw(shadow).ellipse([x + 10, FLOOR - 18, x + STEPS.width - 10, FLOOR + 22], fill=(0, 0, 0, int(110 * alpha)))
    im.alpha_composite(shadow.filter(ImageFilter.GaussianBlur(12)))
    s = STEPS if alpha >= 1 else Image.fromarray(np.dstack([np.asarray(STEPS)[..., :3], (np.asarray(STEPS)[..., 3] * alpha).astype(np.uint8)]), "RGBA")
    im.alpha_composite(s, (int(x), int(y)))


def pill(d, text, cx, cy, fill=RUST, ink=PAPER, size=46):
    f = font("InterDisplay-Bold.otf", size)
    w = d.textlength(text, font=f)
    _note(text, cx - w / 2 - 34, cy - size * 0.85, cx + w / 2 + 34, cy + size * 0.85)      # pills count for the safe zone too
    d.rounded_rectangle([cx - w / 2 - 34, cy - size * 0.85, cx + w / 2 + 34, cy + size * 0.85], int(size * 0.85), fill=fill)
    d.text((cx, cy), text, font=f, fill=ink, anchor="mm")


def lift(t, start, dur=0.35, dist=40):
    k = ease((t - start) / dur)
    return k, (1 - k) * dist


def build():
    def hook(t, over):
        (l1, s1), (l2, s2), (l3, s3) = OPEN
        caption(over, l1, 190, size=s1, name="InterDisplay-Black.otf")
        caption(over, l2, 310, size=s2, name="InterDisplay-Black.otf")
        k, dy = lift(t, 0.85)
        if k > 0:
            caption(over, l3, 470 + dy, size=s3, name="InterDisplay-Black.otf", fill=AMBER, alpha=k)
        return picture(t, lambda im, d: None)

    def measure(t, over):
        k, dy = lift(t, 0.0)
        caption(over, "Floor to the top", 190 + dy, size=96, name="InterDisplay-Black.otf", alpha=k)
        caption(over, "of your mattress.", 310 + dy, size=96, name="InterDisplay-Black.otf", alpha=k)
        grow = ease((t - 0.25) / 1.7)
        return picture(t, lambda im, d: tape(d, grow, t))

    def fit(t, over):
        caption(over, "Up to about 23 in?", 190, size=96, name="InterDisplay-Black.otf")
        k, dy = lift(t, 0.55)
        if k > 0:
            caption(over, "These fit.", 310 + dy, size=110, name="InterDisplay-Black.otf", fill=AMBER, alpha=k)
        land = ease(t / 0.6)
        x = (BED_X - STEPS.width + 20) - (1 - land) * 700
        bob = 4 * np.sin(t * 2.2) if t > 0.6 else 0
        def draw(im, d):
            place_steps(im, x, FLOOR - STEPS.height + bob)
            if t > 0.9:                                   # the true height, read off the supplier's guide
                a = ease((t - 0.9) / 0.4)
                lx = x - 46
                d.line([(lx, FLOOR), (lx, FLOOR - (FLOOR - (FLOOR - STEPS.height)) * a)], fill=AMBER, width=8)
                if a > 0.95:
                    d.line([(lx - 18, FLOOR - STEPS.height), (lx + 18, FLOOR - STEPS.height)], fill=AMBER, width=8)
                    pill(d, "Top step 18 in", x + STEPS.width * 0.55, FLOOR - STEPS.height - 58, fill=PAPER, ink=NIGHT, size=40)
            if t > 1.7:
                pill(d, "Dogs up to 25 lb", W / 2, 520, size=50)
        return picture(t, draw)

    def end(t, over):
        """The real thing: a buyer's own photo of the same 4 step unit (owner, 2026-12-02: "In the end show the best
        buyer photos so people know what it looks like in real life"). Labelled as the page labels it (owner,
        2026-11-12 and 2026-12-01); the photos of the 5 step version and those whose steps cannot be counted stay out."""
        k = ease(t / 0.35)
        z = 1.0 + 0.05 * min(t / 2.8, 1.0)
        bw = int(760 * z); bh = int(BUYER.height * bw / BUYER.width)
        photo = BUYER.resize((bw, bh), Image.LANCZOS)
        mask = Image.new("L", photo.size, 0)
        ImageDraw.Draw(mask).rounded_rectangle([0, 0, bw, bh], 36, fill=255)
        def draw(im, d):
            place_steps(im, BED_X - STEPS.width + 20, FLOOR - STEPS.height + 4 * np.sin((t + 3.4) * 2.2))   # the last shot, under the fade
            veil = Image.new("RGBA", im.size, NIGHT + (int(235 * k),))
            im.alpha_composite(veil)
            card = Image.new("RGBA", photo.size, (0, 0, 0, 0)); card.paste(photo, (0, 0), mask)
            if k < 1:
                card.putalpha(Image.fromarray((np.asarray(mask) * k).astype(np.uint8)))
            im.alpha_composite(card, (int(W / 2 - bw / 2), int(330 + (1 - k) * 60 - (bh - 1013) / 2)))
            pill(d, "A buyer's own photo", W / 2, 230, fill=PAPER, ink=NIGHT, size=44)
            if t > 1.3:
                kk = ease((t - 1.3) / 0.3)
                pill(d, "Link in bio", W / 2, 1210 + (1 - kk) * 30, size=60)
        return picture(t, draw)

    return sequence([(2.3, hook), (2.2, measure), (3.4, fit), (2.8, end)])


def sound(starts, total):
    s = Sound(total)
    music(s, REPO / "reels/music/mixkit-happy-spring-535.mp3", start=28.5, vol=0.30, fade_in=0.2, fade_out=1.2)
    s.thump(0.85, vol=0.35)
    for k in range(12):                                   # the tape ticking up
        s.tick(starts[1] + 0.25 + k * 0.14, hz=1800 + 40 * k, vol=0.05)
    s.thump(starts[2] + 0.55, vol=0.45)                   # the steps land
    s.tick(starts[2] + 0.55, hz=900, vol=0.08)
    s.thump(starts[3] + 0.05, vol=0.25)
    s.bell(starts[3] + 1.3, 783.99, vol=0.06, decay=0.8)
    return s


if __name__ == "__main__":
    frame, starts, total = build()
    out = HERE / f"{PIECE}.mp4"
    render(out, total, frame, sound(starts, total), [0.05, 1.2, starts[1] + 0.6, starts[1] + 1.9, starts[2] + 0.3, starts[2] + 1.2, starts[2] + 2.6, starts[3] + 2.2])
    if "--sheet" not in sys.argv:
        print(check(out, cuts=starts[1:]) or "check: ok")
