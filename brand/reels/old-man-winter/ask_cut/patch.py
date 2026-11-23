"""One-off: cut the end card off a queued film and put the ask over its last live scene."""
import sys, types, json, subprocess, os
S = os.environ.get("ASK_CUT_OUT") or os.path.dirname(os.path.abspath(__file__)); R = "/home/user/wavebreak8"
sys.modules['soundfile'] = types.ModuleType('soundfile')
sys.path.insert(0, R + '/brand/reels'); sys.path.insert(0, R)
import machine, studio, brand_post
from PIL import Image
FPS = 30
ASK = {"A": ['Comment "MASK" if', 'you want yours'], "B": ['Want one?', 'Comment "MASK"'], "C": ['Comment "MASK"', 'to get yours']}
F = {f['name']: f for f in machine.FILMS['old-man-winter']}

def plan(name):
    f = F[name]; beat = machine.beat_of(f); mark = [0]
    for p in f['parts']: mark.append(mark[-1] + p['beats'])
    edge = [round(b * beat * FPS) for b in mark]
    n = edge[-1]; s = max(min(edge[-2], n - 45), n // 3)
    return n, s, f

def run(name, var, y=1120, one=False):
    n, s, f = plan(name)
    src = f"{S}/orig/{name}.mp4"
    if not os.path.exists(src):
        r = subprocess.run(["git", "-C", R, "show", f"c9590138^:brand/reels/old-man-winter/films/{name}.mp4"], capture_output=True)
        open(src, "wb").write(r.stdout if r.returncode == 0 and r.stdout else open(f"{R}/brand/reels/old-man-winter/films/{name}.mp4", "rb").read())
    over = Image.new("RGBA", (1080, 1920), (0, 0, 0, 0))
    if one:        # one smaller line, low: for close-ups and white-band films, where two lines covered the mask's mouth
        studio.caption(over, " ".join(ASK[var]), y, size=58)
    else:
        for j, t in enumerate(ASK[var]): studio.caption(over, t, y + j * 92, size=76)
    ov = f"{S}/ov/{name}.png"; over.save(ov)
    out = f"{S}/new/{name}.mp4"; T, st = n / FPS, s / FPS
    fc = (f"[0:v]trim=end_frame={n},setpts=PTS-STARTPTS[v];[1:v]format=rgba,fade=in:st={st}:d=0.15:alpha=1[o];"
          f"[v][o]overlay=0:0:enable='gte(t,{st})',format=yuv420p[vo];[0:a]atrim=end={T},afade=t=out:st={T-0.12}:d=0.12[ao]")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", src, "-loop", "1", "-framerate", "30", "-t", str(T), "-i", ov, "-filter_complex", fc,
                    "-map", "[vo]", "-map", "[ao]", "-r", "30", "-c:v", "libx264", "-preset", "slow", "-crf", "15", "-c:a", "aac", "-b:a", "192k",
                    "-movflags", "+faststart", "-t", str(T), out], check=True)
    return n, s

if __name__ == "__main__":
    print(sys.argv[1], run(sys.argv[1], sys.argv[2], *(int(a) for a in sys.argv[3:])))
