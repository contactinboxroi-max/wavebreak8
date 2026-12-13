"""Prove that the two versions of a drawn film differ only inside the opening-line box.

    python who_diff.py <story>      takes-her-pillow, first-night-up or wont-use-steps
    python who_diff.py --selftest   fixture arrays only, nothing is rendered

The story's reel script (reel_<story with underscores>.py) must export frame(t, version), sound() and LINE_BOX
(x0, y0, x1, y1). FPS and DUR are read from the module when present; FPS falls back to studio.FPS and DUR to the
module's END. The pre-encode frames are compared exactly outside the box and the waveforms exactly; the two mp4 files
on disk (if both exist) are checked for equal length and a mean grey difference outside the box no larger than the encoder's own error (each mp4 against its own drawn frames, every 20th frame).
Exit 0 when everything holds, 1 otherwise."""
import importlib
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent))



def as_array(img):
    return np.asarray(img.convert("RGB") if hasattr(img, "convert") else img)


def outside_diff(a, b, box):
    """None when the two frames are equal outside the box, else (x0, y0, x1, y1) around every differing pixel."""
    a, b = as_array(a), as_array(b)
    if a.shape != b.shape:
        return (0, 0, a.shape[1], a.shape[0])
    bad = (a != b).any(axis=2)
    x0, y0, x1, y1 = box
    bad[y0:y1, x0:x1] = False
    ys, xs = np.nonzero(bad)
    return None if ys.size == 0 else (int(xs.min()), int(ys.min()), int(xs.max()) + 1, int(ys.max()) + 1)


def inside_differs(a, b, box):
    x0, y0, x1, y1 = box
    return bool((as_array(a)[y0:y1, x0:x1] != as_array(b)[y0:y1, x0:x1]).any())


def wave_equal(a, b):
    a, b = np.asarray(a), np.asarray(b)
    return a.shape == b.shape and bool((a == b).all())


def grey_outside(box, ga, gb):
    """Sum of absolute grey differences outside the box, and the number of pixels counted."""
    d = np.abs(ga.astype(np.int16) - gb.astype(np.int16))
    x0, y0, x1, y1 = box
    return int(d.sum() - d[y0:y1, x0:x1].sum()), d.size - (y1 - y0) * (x1 - x0)


def compare_mp4(pa, pb, box):
    """(frame counts, fps pair, mean grey difference outside the box) for two mp4 files."""
    import cv2
    caps = [cv2.VideoCapture(str(p)) for p in (pa, pb)]
    total = pix = 0
    counts = [0, 0]
    while True:
        got = [c.read() for c in caps]
        for i, (ok, _) in enumerate(got):
            counts[i] += bool(ok)
        if not all(ok for ok, _ in got):
            break
        s, n = grey_outside(box, *[cv2.cvtColor(f, cv2.COLOR_BGR2GRAY) for _, f in got])
        total, pix = total + s, pix + n
    fps = tuple(round(c.get(cv2.CAP_PROP_FPS), 3) for c in caps)
    return counts, fps, (total / pix if pix else 0.0)


def encoder_error(mod, mp4, version, box, fps, dur):
    """Mean absolute grey difference outside the box between an mp4 and the frames it was coded from (every 20th frame)."""
    import cv2
    x0, y0, x1, y1 = box
    cap = cv2.VideoCapture(str(mp4))
    total = pix = 0
    for i in range(0, int(dur * fps), 20):
        cap.set(cv2.CAP_PROP_POS_FRAMES, i)
        ok, f = cap.read()
        if not ok:
            continue
        a = cv2.cvtColor(f, cv2.COLOR_BGR2GRAY)
        b = cv2.cvtColor(np.asarray(mod.frame(i / fps, version))[:, :, :3], cv2.COLOR_RGB2GRAY)
        s, n = grey_outside(box, a, b)
        total, pix = total + s, pix + n
    return total / pix if pix else 0.0


def load(story):
    mod = importlib.import_module("reel_" + story.replace("-", "_"))
    import studio
    fps = getattr(mod, "FPS", studio.FPS)
    dur = getattr(mod, "DUR", None) or getattr(mod, "END")
    return mod, fps, dur


def get_wave(mod, version):
    import studio
    studio.RNG.bit_generator.state = np.random.default_rng(8).bit_generator.state   # the sound's noise starts from the same seed each call
    try:
        s = mod.sound(version)
    except TypeError:
        s = mod.sound()
    return s.wave() if hasattr(s, "wave") else s


def run(story):
    mod, fps, dur = load(story)
    box = tuple(int(v) for v in mod.LINE_BOX)
    n = int(dur * fps)
    differs = False
    for i in range(n):
        t = i / fps
        a, b = mod.frame(t, "owner"), mod.frame(t, "child")
        area = outside_diff(a, b, box)
        if area:
            print(f"FAIL frame {i} (second {t:.2f}): versions differ outside the line box {box}, in the area {area}")
            return 1
        differs = differs or inside_differs(a, b, box)
    print(f"frames: {n} at {fps} fps, equal outside the box")
    if not differs:
        print("FAIL versions identical: the line box never differs, so this test proves nothing")
        return 1
    if not wave_equal(get_wave(mod, "owner"), get_wave(mod, "child")):
        print("FAIL the sound differs between the versions")
        return 1
    print("sound: equal")
    pa, pb = (HERE / f"{story}-{v}.mp4" for v in ("owner", "child"))
    if not (pa.exists() and pb.exists()):
        print("mp4s not found, skipped")
        return 0
    counts, rates, mean = compare_mp4(pa, pb, box)
    if counts[0] != counts[1] or rates[0] != rates[1]:
        print(f"FAIL mp4 length: frames {counts}, fps {rates}")
        return 1
    limit = max(encoder_error(mod, p, v, box, fps, dur) for p, v in ((pa, "owner"), (pb, "child")))
    if mean > limit:
        print(f"FAIL mp4 mean grey difference outside the box is {mean:.3f}, more than the encoder's own error {limit:.3f}")
        return 1
    print(f"encoder's own error {limit:.3f}")
    print(f"mp4: {counts[0]} frames each, mean grey difference outside the box {mean:.3f}")
    return 0


def selftest():
    box = (100, 200, 300, 260)
    base = np.zeros((400, 500, 3), np.uint8)
    wave = np.linspace(-1, 1, 1000)
    outside, inside = base.copy(), base.copy()
    outside[10, 10] = 1
    inside[220, 150] = 255
    cases = [
        ("equal inputs pass", outside_diff(base, base.copy(), box) is None and wave_equal(wave, wave.copy())),
        ("one changed pixel outside the box fails", outside_diff(base, outside, box) == (10, 10, 11, 11)),
        ("a changed sample in the waveform fails", not wave_equal(wave, np.where(np.arange(1000) == 500, 0.0, wave))),
        ("a change inside the box passes", outside_diff(base, inside, box) is None and inside_differs(base, inside, box)),
        ("identical everywhere fails the versions-must-differ rule", not inside_differs(base, base.copy(), box)),
        ("a grey change inside the box adds nothing outside", grey_outside(box, base[..., 0], inside[..., 0])[0] == 0),
        ("a grey change outside the box is counted", grey_outside(box, base[..., 0], outside[..., 0])[0] == 1),
    ]
    for name, ok in cases:
        print(("ok   " if ok else "FAIL ") + name)
    return 0 if all(ok for _, ok in cases) else 1


if __name__ == "__main__":
    if "--selftest" in sys.argv:
        sys.exit(selftest())
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    sys.exit(run(sys.argv[1]))
