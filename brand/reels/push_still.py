"""A phone-like push-in on the full-size still of the open box: 2.2 s, 30 a second, 1080 x 1920.
Starts on the whole picture (the framing the clip's last frame has) and ends with the three masks filling the width."""
import math, subprocess, sys
import cv2, numpy as np, imageio_ffmpeg

src, out = sys.argv[1], sys.argv[2]
im = cv2.imread(src)
h, w = im.shape[:2]
W, H, FPS, SEC = 1080, 1920, 30, 2.2
n = int(SEC * FPS)
cx0, cy0, cx1, cy1, z1 = 0.5, 0.5, 0.505, 0.47, 1.75
ff = imageio_ffmpeg.get_ffmpeg_exe()
p = subprocess.Popen([ff, "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(FPS),
                      "-i", "-", "-c:v", "libx264", "-crf", "14", "-pix_fmt", "yuv420p", out], stdin=subprocess.PIPE)
for i in range(n):
    u = i / (n - 1)
    e = 1 - (1 - u) ** 2.2                      # fast at first, settling: a hand moving a phone closer
    z = 1 + (z1 - 1) * e
    cx = (cx0 + (cx1 - cx0) * e) * w + 5 * math.sin(i * 0.31) * (1 - 0.5 * e)      # a little hand shake
    cy = (cy0 + (cy1 - cy0) * e) * h + 6 * math.sin(i * 0.23 + 1.0) * (1 - 0.5 * e)
    vw, vh = w / z, h / z
    x0, y0 = min(max(cx - vw / 2, 0), w - vw), min(max(cy - vh / 2, 0), h - vh)
    m = np.float32([[W / vw, 0, -x0 * W / vw], [0, H / vh, -y0 * H / vh]])
    p.stdin.write(cv2.warpAffine(im, m, (W, H), flags=cv2.INTER_LANCZOS4).tobytes())
p.stdin.close()
p.wait()
print(out, n, "frames")
