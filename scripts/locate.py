#!/usr/bin/env python3
"""Find the place of a thing in a clip, frame by frame: enlarged pictures with a ruler in pixels of the clip. For the "at" lists of repair.py.

  python locate.py clip.mp4 places.jpg --frames 20-112 [--step 8] [--box 180,640,130,120]

--frames  first and last frame, counted from 0 as in repair.py
--box     left, top, width, height of the part to enlarge; leave it out for the first look at the whole picture
Read centre and half sizes from the ruler. At the borders of a shot take a frame of its own: the camera jumps there."""
import argparse
import subprocess
import sys

from PIL import Image, ImageDraw

from _media import probe


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("clip")
    p.add_argument("out")
    p.add_argument("--frames", required=True)
    p.add_argument("--step", type=int, default=8)
    p.add_argument("--box")
    a = p.parse_args()
    first, _, last = a.frames.partition("-")
    first, last = int(first), int(last or first)
    w, h = probe(a.clip)["size"]
    x, y, bw, bh = map(int, a.box.split(",")) if a.box else (0, 0, w, h)
    want = sorted(set(range(first, last + 1, a.step)) | {last})[:40]
    r = subprocess.Popen(["ffmpeg", "-nostdin", "-v", "error", "-i", a.clip, "-map", "0:v:0", "-fps_mode", "passthrough", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
    zoom, tiles, f = 420 / max(bw, bh * .75), [], 0
    tick = next(t for t in (1, 2, 5, 10, 20, 50, 100, 200, 500, 1000) if t * zoom >= 38)
    while f <= last and len(raw := r.stdout.read(w * h * 3)) == w * h * 3:
        if f in want:
            t = Image.frombytes("RGB", (w, h), raw).crop((x, y, x + bw, y + bh)).resize((round(bw * zoom), round(bh * zoom)), Image.LANCZOS)
            d = ImageDraw.Draw(t, "RGBA")
            for n in range(-(-x // tick) * tick, x + bw, tick):
                d.line([((n - x) * zoom, 0), ((n - x) * zoom, t.height)], fill=(255, 255, 255, 70))
                d.text(((n - x) * zoom + 2, 0), str(n), fill="yellow", stroke_width=1, stroke_fill="black")
            for n in range(-(-y // tick) * tick, y + bh, tick):
                d.line([(0, (n - y) * zoom), (t.width, (n - y) * zoom)], fill=(255, 255, 255, 70))
                d.text((2, (n - y) * zoom + 1), str(n), fill="cyan", stroke_width=1, stroke_fill="black")
            d.text((t.width - 90, t.height - 14), f"frame {f}", fill="white", stroke_width=2, stroke_fill="black")
            tiles.append(t)
        f += 1
    r.kill()
    if not tiles:
        sys.exit(f"the clip has {f} frames, none of {a.frames}")
    cols = min(4, len(tiles))
    tw, th = tiles[0].size
    sheet = Image.new("RGB", (cols * (tw + 6), -(-len(tiles) // cols) * (th + 6)), "white")
    for i, t in enumerate(tiles):
        sheet.paste(t, (i % cols * (tw + 6), i // cols * (th + 6)))
    sheet.save(a.out)
    print(f"{a.out}: {len(tiles)} frames, one line every {tick} px; yellow = across (x), blue = down (y)")


if __name__ == "__main__":
    main()
