#!/usr/bin/env python3
"""A free shot from one still picture: a smooth move of the frame over it. For letters, documents, phone screens, drawn plates, endings.

  python still_shot.py picture.png shot.mp4 --seconds 3 --from 0.5,0.5,1.0 --to 0.62,0.4,1.35 [--ease both] [--size 1080x1920] [--fps 24]

--from, --to  centre of the frame in the picture (0..1 across, 0..1 down) and zoom; 1.0 = the largest frame of this shape that fits
--ease        both (starts and stops softly), out (stops softly), none
The picture should have at least the size of the film multiplied by the largest zoom, otherwise it gets soft; the script says so."""
import argparse
import subprocess
import sys

from PIL import Image, ImageOps

from _media import COLOUR, MARKS

EASE = {"both": lambda t: t * t * (3 - 2 * t), "out": lambda t: 1 - (1 - t) ** 3, "none": lambda t: t}


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("picture")
    p.add_argument("out")
    p.add_argument("--seconds", type=float, default=3)
    p.add_argument("--from", dest="start", default="0.5,0.5,1.0")
    p.add_argument("--to", dest="end", default="0.5,0.5,1.12")
    p.add_argument("--ease", choices=EASE, default="both")
    p.add_argument("--size", default="1080x1920")
    p.add_argument("--fps", type=int, default=24)
    a = p.parse_args()
    A, B = ([float(x) for x in s.split(",")] for s in (a.start, a.end))
    if len(A) != 3 or len(B) != 3 or min(A[2], B[2]) < 1:
        p.error("--from and --to need x,y,zoom with a zoom of 1 or more")
    W, H = map(int, a.size.split("x"))
    im = ImageOps.exif_transpose(Image.open(a.picture)).convert("RGB")
    pw, ph = im.size
    full = min(pw, ph * W / H)                                     # width of the frame at zoom 1, in picture pixels
    if full / max(A[2], B[2]) < W * 0.8:
        print(f"LOOK  at the closest point the picture has {full / max(A[2], B[2]):.0f} pixels for {W}: it will be soft")
    n = max(2, round(a.seconds * a.fps))
    out = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(a.fps), "-i", "-",
                            "-vf", "scale=out_range=tv:out_color_matrix=bt709,format=yuv420p," + MARKS, "-c:v", "libx264", "-crf", "14", "-preset", "medium",
                            *COLOUR, "-movflags", "+faststart", a.out], stdin=subprocess.PIPE)
    for i in range(n):
        k = EASE[a.ease](i / (n - 1))
        w = full / (A[2] * (B[2] / A[2]) ** k)                     # equal steps of enlargement look even
        h = w * H / W
        x = min(max((A[0] + (B[0] - A[0]) * k) * pw, w / 2), pw - w / 2) - w / 2
        y = min(max((A[1] + (B[1] - A[1]) * k) * ph, h / 2), ph - h / 2) - h / 2
        out.stdin.write(im.resize((W, H), Image.LANCZOS, box=(x, y, min(x + w, pw), min(y + h, ph))).tobytes())     # box takes fractions: no jitter
    out.stdin.close()
    if out.wait():
        sys.exit("ffmpeg could not write the shot")
    print(f"{a.out}: {n} frames, {n / a.fps:.2f} s, no sound")


if __name__ == "__main__":
    main()
