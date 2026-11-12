"""Cut the 3 pack film: the moving clips on the cut times in animatic.py, the real masks at the end, the music.

A rough cut for the owner's eye, not a post: no voice yet, and nothing is uploaded. The cut times, the track and
the ending picture all come from animatic.py, their single home. Each clip is trimmed from its start to its
shot's length, or from a later point when the pick ends in @seconds (@start:end also sets how long it
runs, for two clips that are one continuous move across a bar line); +0.6 after a pick mixes in that clip's
own sound at that volume (the video tool makes sound with every clip); voice=bill@16.4 lays the spoken
line from voice.py over the film from that second (+2.2 after it sets its loudness), with the music lowered
under it; endtext="Three faces.|One for you..." writes words on the ending picture. ffmpeg must be on PATH.

    python reels/ads/balaclava-3pack/film.py shot1=shot1_kling40_t1 shot4=shot4_kling40_t1@0.35 ... [out name]
"""
import subprocess
import sys
import tempfile
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE))
picks = dict(a.split("=", 1) for a in sys.argv[1:] if "=" in a)
name = next((a for a in sys.argv[1:] if "=" not in a), "rough_cut")
sys.argv = sys.argv[:1]                         # animatic reads its take from argv
import animatic as A

CLIPS = HERE / "clips"
W, H, FPS = A.W, A.H, A.FPS
ORDER = ["shot1", "shot2", "shot3", "shot4", "shot5"]


def overlay(words, label, top=240):
    """Words in white on black boxes (a | starts a new line), and the small corner label."""
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    f = ImageFont.truetype("arialbd.ttf", 58)
    for k, line in enumerate([w for w in words.split("|") if w]):
        tw = d.textlength(line, font=f)
        y = top + k * 96
        d.rectangle([(W - tw) / 2 - 24, y, (W + tw) / 2 + 24, y + 84], fill=(0, 0, 0, 255))
        d.text(((W - tw) / 2, y + 10), line, font=f, fill="white")
    f = ImageFont.truetype("arial.ttf", 34)
    tw = d.textlength(label, font=f)
    d.rectangle([40, H - 150, 40 + tw + 28, H - 96], fill=(0, 0, 0, 255))
    d.text((54, H - 144), label, font=f, fill="white")
    return im


def main():
    cuts = A.CUTS
    total = sum(c[2] for c in cuts) * A.BAR
    with tempfile.TemporaryDirectory() as td:
        td = Path(td)
        cmd, filt, labels = ["ffmpeg", "-loglevel", "error", "-y"], [], []
        sounds, slabels = [], []
        n = 0
        t = 0.0
        for i, (cname, _path, bars, words, label) in enumerate(cuts):
            dur = bars * A.BAR
            ov = td / f"ov{i}.png"
            if i < len(ORDER):
                pick, _, vol = picks[ORDER[i]].partition("+")       # name+0.6 mixes in the clip's own sound
                pick, _, off = pick.partition("@")                  # name@seconds starts the clip later;
                off, _, end = off.partition(":")                    # name@start:end also sets its length, for two
                off = float(off or 0)                               # clips that are one move across a bar line
                if end:
                    dur = float(end) - off
                if vol:
                    keep = min(dur, 3.0)                            # the clips' own sound drifts after 3 seconds
                    sounds.append(f"[{n}:a]atrim={off:.3f}:{off + keep:.3f},asetpts=PTS-STARTPTS,volume={float(vol)},"
                                  f"afade=t=in:d=0.15,afade=t=out:st={keep - 0.4:.2f}:d=0.4,"
                                  f"adelay={round(t * 1000)}:all=1[s{i}]")
                    slabels.append(f"[s{i}]")
                clip = CLIPS / (pick + ".mp4")
                overlay(words, label).save(ov)
                cmd += ["-i", str(clip), "-loop", "1", "-t", f"{dur:.3f}", "-i", str(ov)]
                filt.append(f"[{n}:v]trim={off:.3f}:{off + dur:.3f},setpts=PTS-STARTPTS,fps={FPS},scale={W}:{H}:force_original_aspect_ratio=increase,"
                            f"crop={W}:{H}[b{i}];[b{i}][{n + 1}:v]overlay=0:0:shortest=1,setsar=1,format=yuv420p[v{i}]")
                n += 2
            else:                                   # the ending: the three real masks over the party, no caption
                dur = total - t                     # it takes whatever the pieces before it left of the film
                end = td / "end.png"
                frame = A.ending(caption=False)
                ov_end = overlay(picks.get("endtext", ""), label, top=1440)     # endtext=Three faces.|One for you...
                frame.paste(ov_end, (0, 0), ov_end)
                frame.save(end)
                cmd += ["-loop", "1", "-t", f"{dur:.3f}", "-i", str(end)]
                filt.append(f"[{n}:v]fps={FPS},scale={W}:{H},setsar=1,format=yuv420p[v{i}]")
                n += 1
            labels.append(f"[v{i}]")
            print(f"{t:5.2f} {cname}: {dur:.2f} s")
            t += dur
        cmd += ["-ss", f"{A.START}", "-t", f"{total:.3f}", "-i", str(A.TRACK)]
        filt.append("".join(labels) + f"concat=n={len(labels)}:v=1:a=0[v]")
        filt += sounds
        music = f"[{n}:a]"
        if "voice" in picks:                        # voice=bill@16.4: the spoken line, the music lowered under it
            vname, _, vat = picks["voice"].partition("@")      # voice=bill@16.4+2.2: name, start, loudness
            vat, _, vvol = vat.partition("+")
            vat, vvol = float(vat or 0), float(vvol or 1.6)
            raw = HERE.parents[1] / "voice" / f"3pack_close_{vname}.mp3"
            tight = td / "voice.wav"                # the take with the silence cut off both ends
            cut = "silenceremove=start_periods=1:start_threshold=-45dB:start_silence=0.02"
            subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", str(raw), "-af",
                            f"{cut},areverse,{cut},areverse", str(tight)], check=True)
            import wave
            with wave.open(str(tight)) as wv:
                vlen = wv.getnframes() / wv.getframerate()
            print(f"voice {vname}: {vlen:.2f} s, from {vat:.2f} to {vat + vlen:.2f} s")
            if vat + vlen > total - 0.2:
                print("  the line runs past the end of the film: start it earlier or use a shorter take")
            cmd += ["-i", str(tight)]
            filt.append(f"[{n + 1}:a]volume={vvol},alimiter=limit=0.95:level=disabled,adelay={round(vat * 1000)}:all=1[vo]")
            filt.append(f"{music}volume=0.33:enable='between(t,{vat - 0.15:.2f},{vat + vlen + 0.15:.2f})'[duck]")
            music = "[duck]"
            slabels.append("[vo]")
        filt.append(f"{music}afade=t=out:st={total - 1.2:.2f}:d=1.2[m]")      # only the music fades: a spoken line
        filt.append("[m]" + "".join(slabels) + f"amix=inputs={len(slabels) + 1}:duration=first:normalize=0,volume=0.75,alimiter=limit=0.95:level=disabled[a]"
                    if slabels else "[m]anull[a]")                                # must not fade with it
        out = HERE / f"{name}.mp4"
        cmd += ["-filter_complex", ";".join(filt), "-map", "[v]", "-map", "[a]", "-c:v", "libx264", "-crf", "19",
                "-c:a", "aac", "-b:a", "160k", "-t", f"{total:.3f}", str(out)]
        subprocess.run(cmd, check=True)
    print(f"total {total:.2f} s -> {out}")


if __name__ == "__main__":
    main()
