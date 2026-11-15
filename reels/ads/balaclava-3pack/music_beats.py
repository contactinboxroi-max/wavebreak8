"""Beat times of the 3 pack film's track (owner "Yes, use D", 2026-11-11): "Happy Spring", Mixkit 535.

Reads the stretch used (about 0:28 to 0:47), finds the tempo from the jumps in the sound's spectrum, fits a beat
grid to it, and prints the beat times, the loudness every quarter second and the strongest jumps. Numpy and
scipy only. A measurement, not an ear.

    python reels/ads/balaclava-3pack/music_beats.py [start] [end] [another track's file]
"""
import sys
from pathlib import Path

import numpy as np
from scipy.signal import stft

REPO = Path(__file__).parents[3]
sys.path.insert(0, str(REPO))
import hear

TRACK = Path(sys.argv[3]) if len(sys.argv) > 3 else REPO / "reels" / "music" / "mixkit-happy-spring-535.mp3"
A = float(sys.argv[1]) if len(sys.argv) > 1 else 28.0
B = float(sys.argv[2]) if len(sys.argv) > 2 else 47.0
SR = hear.SR
HOP = 480            # 10 ms


def main():
    x = hear.load(str(TRACK))
    x = x[int(A * SR):int(B * SR)]
    _, _, z = stft(x, fs=SR, nperseg=2048, noverlap=2048 - HOP, boundary=None)
    mag = np.log1p(50 * np.abs(z))
    flux = np.maximum(0, np.diff(mag, axis=1)).sum(axis=0)
    flux = flux - np.convolve(flux, np.ones(50) / 50, mode="same")       # remove the slow swell
    flux = np.maximum(0, flux)
    t0 = A + 1024 / SR                                                    # centre of the first frame
    hs = HOP / SR

    # tempo: autocorrelation of the jump curve, 60 to 200 beats a minute
    f = flux - flux.mean()
    ac = np.correlate(f, f, mode="full")[len(f) - 1:]
    ac /= ac[0]
    cands = []
    for bpm in np.arange(60, 200.01, 0.25):
        lag = 60 / bpm / hs
        i = int(lag)
        v = ac[i] * (1 - (lag - i)) + ac[i + 1] * (lag - i)
        cands.append((v, bpm))
    cands.sort(reverse=True)
    top = []
    for v, bpm in cands:
        if all(abs(bpm - b) > 3 for _, b in top):
            top.append((v, bpm))
        if len(top) == 5:
            break
    print("tempo candidates (strength, beats a minute):", ", ".join(f"{v:.2f} @ {b:.2f}" for v, b in top))

    def grid(bpm):
        period = 60 / bpm / hs
        best = (-1, 0)
        for ph in np.arange(0, period, 0.5):
            idx = np.round(np.arange(ph, len(flux) - 1, period)).astype(int)
            s = flux[idx].sum() + flux[np.clip(idx - 1, 0, None)].sum() * 0.5 + flux[np.clip(idx + 1, None, len(flux) - 1)].sum() * 0.5
            if s > best[0]:
                best = (s, ph)
        idx = np.arange(best[1], len(flux) - 1, period)
        return [t0 + i * hs for i in idx], best[0] / len(idx)

    for v, bpm in top[:3]:
        beats, fit = grid(bpm)
        print(f"\n{bpm:.2f} a minute (beat {60 / bpm:.3f} s), fit {fit:.1f}: " + " ".join(f"{b:.2f}" for b in beats))

    print("\nloudness every 0.25 s (dB):")
    n = int(0.25 * SR)
    row = []
    for a in range(0, len(x) - n + 1, n):
        row.append(f"{A + a / SR:.2f}:{20 * np.log10(np.sqrt(np.mean(x[a:a + n] ** 2)) + 1e-9):.0f}")
    for i in range(0, len(row), 12):
        print("  " + "  ".join(row[i:i + 12]))

    print("\nthe 24 strongest jumps (time, strength against the strongest):")
    peaks = [i for i in range(2, len(flux) - 2) if flux[i] == flux[i - 2:i + 3].max() and flux[i] > 0]
    peaks.sort(key=lambda i: -flux[i])
    keep = []
    for i in peaks:
        if all(abs(i - k) > 12 for k in keep):
            keep.append(i)
        if len(keep) == 24:
            break
    mx = flux[keep[0]]
    print("  " + "  ".join(f"{t0 + i * hs:.2f}({flux[i] / mx:.2f})" for i in sorted(keep)))


if __name__ == "__main__":
    main()
