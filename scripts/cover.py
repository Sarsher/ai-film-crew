#!/usr/bin/env python3
"""A cover from a frame of the film or a picture, with two to five words that survive the crop of the profile grid.

  python cover.py film.mp4 cover_A.png --at 3.2 --text "Whose watch/*is wrong?" --y 1250 [--size 120] [--shift 120] [--shade dark] [--font F.ttf] [--guide]

--text   "/" breaks the line, a line that begins with * takes the accent colour; too long lines are made smaller, never cut off
--y      centre of the text; it is kept inside 240..1680 of 1920, because the grid shows only the middle 3:4
--shift  moves the picture down by so many pixels when a head is cut in the grid; the top is filled with its mirror image
--shade  a soft band behind the text: dark for dark pictures, light for pale ones, none
--guide  also writes <out>_grid.png: what the profile grid shows"""
import argparse
import subprocess
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageOps

from _media import probe
from captions import FONTS

W, H, TOP, BOTTOM, SIDE = 1080, 1920, 240, 1680, 70


def frame(src, at):
    if Path(src).suffix.lower() in (".png", ".jpg", ".jpeg", ".webp"):
        return ImageOps.exif_transpose(Image.open(src)).convert("RGB")
    w, h = probe(src)["size"]
    r = subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-ss", str(at), "-i", src, "-frames:v", "1", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True)
    if len(r.stdout) != w * h * 3:
        sys.exit(f"no frame at {at} s")
    return Image.frombytes("RGB", (w, h), r.stdout)


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("source")
    p.add_argument("out")
    p.add_argument("--at", type=float, default=0)
    p.add_argument("--text", default="")
    p.add_argument("--y", type=int, default=1300)
    p.add_argument("--size", type=int, default=120)
    p.add_argument("--shift", type=int, default=0)
    p.add_argument("--shade", choices=["dark", "light", "none"], default="dark")
    p.add_argument("--colour", default="FFFFFF")
    p.add_argument("--accent", default="FFC83D")
    p.add_argument("--font")
    p.add_argument("--guide", action="store_true")
    a = p.parse_args()
    im = frame(a.source, a.at)
    if im.width < W * .8:
        print(f"LOOK  the source is only {im.width} px wide: the cover will be soft, take it from the enlarged film")
    im = ImageOps.fit(im, (W, H), Image.LANCZOS)
    if a.shift:
        moved = Image.new("RGB", (W, H))
        moved.paste(im, (0, a.shift))
        moved.paste(ImageOps.flip(im.crop((0, 0, W, a.shift))), (0, 0))
        im = moved
    if a.text:
        font = a.font or next((f for f in FONTS if Path(f).exists()), None)
        if not font:
            p.error("no font found, give --font")
        rows, draw = [], ImageDraw.Draw(im)
        for t in a.text.split("/"):
            size, body = a.size, t.lstrip("*").strip()
            while draw.textlength(body, ImageFont.truetype(font, size)) > W - 2 * SIDE:
                size -= 2
            if size < a.size:
                print(f"LOOK  «{body}» is {len(body)} letters long and was made smaller: {a.size} -> {size}")
            rows.append((body, size, "#" + (a.accent if t.strip().startswith("*") else a.colour)))
        high = sum(s * 1.18 for _, s, _ in rows)
        y0 = min(max(a.y - high / 2, TOP + 20), BOTTOM - 20 - high)
        if abs(y0 - (a.y - high / 2)) > 1:
            print(f"LOOK  the text was moved to stay inside the grid: its centre is now {y0 + high / 2:.0f}")
        if a.shade != "none":
            mask = Image.new("L", (W, H))
            ImageDraw.Draw(mask).rectangle((-200, y0 - 10, W + 200, y0 + high + 10), fill=150)
            im.paste(Image.new("RGB", (W, H), "black" if a.shade == "dark" else "white"), mask=mask.filter(ImageFilter.GaussianBlur(70)))
        draw, y = ImageDraw.Draw(im), y0
        for body, size, colour in rows:
            draw.text((W / 2, y + size * .59), body, font=ImageFont.truetype(font, size), fill=colour, anchor="mm", stroke_width=max(2, size // 24), stroke_fill="black" if a.shade != "light" else "white")
            y += size * 1.18
    im.save(a.out)
    print(f"{a.out}: {W}x{H}")
    if a.guide:
        g = Path(a.out).with_name(Path(a.out).stem + "_grid.png")
        im.crop((0, TOP, W, BOTTOM)).resize((540, 720), Image.LANCZOS).save(g)
        print(f"{g}: what the profile grid shows")


if __name__ == "__main__":
    main()
