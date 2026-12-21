#!/usr/bin/env python3
"""Free repairs of a finished clip over a range of frames: blur a place, cover it with the surface beside it, take it from a clean frame, hold a frame.

  python repair.py clip.mp4 repairs.json out.mp4 [--look sheet.jpg] [--frames 40-72]

repairs.json: a list, carried out in order. Frames count from 0, places are pixels of the clip.
  {"do": "patch", "frames": "40-72", "from": [-46, 10], "at": {"40": [310, 520, 22, 18], "56": [322, 511, 22, 18], "72": [330, 498, 24, 18]}}
      covers an ellipse (centre x, y, half width, half height) with what lies at the distance "from"; take it from the same surface, beyond the shadow.
      Two distances, "from": [[-18, -5], [18, 5]], blend both sides into each other: best for a ring on a finger or a sign on a cup
  {"do": "plate", "frames": "40-72", "frame": 12, "at": {...}}     the same place out of a clean frame; only for a camera that stands still
  {"do": "blur", "frames": "0-90", "strength": 14, "at": {...}, "keep": "masks/%05d.png"}
      soft like a lens; "keep" is optional: one picture per frame, white = stays sharp (the people in front)
  {"do": "hold", "frames": "84-85"}      replaces smeared frames by the nearest good neighbour; three or more in a row look frozen
"at" needs one place or several; between them it moves evenly. "soft" (0..1, default 0.35) is the width of the soft edge, "tilt" turns the
ellipse by degrees, clockwise.
--look  a sheet: every repaired place before and after, enlarged. Always look at it.
The picture is encoded once at high quality; outside the repaired places nothing else changes. Find the places with locate.py. Repair the small clip before upscaling, blur strangers after it (upscalers sharpen faces again)."""
import argparse
import json
import subprocess
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

from _media import probe


def span(text):
    a, _, b = str(text).partition("-")
    return int(a), int(b or a)


def place(at, f):
    k = sorted(map(int, at))
    return [float(np.interp(f, k, [at[str(i)][j] for i in k])) for j in range(4)]


def ellipse(shape, x, y, rx, ry, soft, tilt=0):
    yy, xx = np.ogrid[:shape[0], :shape[1]]
    c, n = np.cos(np.radians(tilt)), np.sin(np.radians(tilt))
    d = np.hypot(((xx - x) * c + (yy - y) * n) / max(rx, .5), ((yy - y) * c - (xx - x) * n) / max(ry, .5))
    t = np.clip((1 + soft - d) / (soft + 1e-6), 0, 1)             # full inside the ellipse, fading outside it
    return t * t * (3 - 2 * t)


def split(raw, w, h):
    a, n, c = np.frombuffer(raw, np.uint8), w * h, ((h + 1) // 2, (w + 1) // 2)
    m = c[0] * c[1]
    return [a[:n].reshape(h, w).copy(), a[n:n + m].reshape(c).copy(), a[n + m:n + 2 * m].reshape(c).copy()]


def shifted(p, dx, dy):
    """The plane moved so that every pixel shows what lies at (dx, dy) from it; edges repeat."""
    h, w = p.shape
    return p[np.clip(np.arange(h) + round(dy), 0, h - 1)][:, np.clip(np.arange(w) + round(dx), 0, w - 1)]


def beside(p, job, x, y, rx, ry, s):
    """The surface beside the place; with two distances one side melts into the other across the place."""
    d = job["from"] if isinstance(job["from"][0], list) else [job["from"]]
    new = [shifted(p, dx / s, dy / s).astype(np.float32) for dx, dy in d]
    if len(new) == 1:
        return new[0]
    (ax, ay), (bx, by) = d
    vx, vy = bx - ax, by - ay
    long = max(np.hypot(vx, vy), 1e-6)
    reach = np.hypot(rx * vx / long, ry * vy / long) + 1e-6       # half width of the place in the direction from one side to the other
    yy, xx = np.ogrid[:p.shape[0], :p.shape[1]]
    t = np.clip((((xx - x) * vx + (yy - y) * vy) / long / reach + 1) / 2, 0, 1)
    t = t * t * (3 - 2 * t)
    return new[0] * (1 - t) + new[1] * t


def apply(job, f, planes, clean):
    x, y, rx, ry = place(job["at"], f)
    soft, keep, out = job.get("soft", .35), None, []
    if job.get("keep"):
        keep = Image.open(job["keep"] % f if "%" in job["keep"] else job["keep"]).convert("L")
    for i, p in enumerate(planes):
        s = 1 if i == 0 else 2                                     # colour planes have half the size
        m = ellipse(p.shape, x / s, y / s, rx / s, ry / s, soft, job.get("tilt", 0))
        if keep is not None:
            m = m * (1 - np.asarray(keep.resize((p.shape[1], p.shape[0]), Image.BILINEAR), np.float32) / 255)
        if job["do"] == "patch":
            new = beside(p, job, x / s, y / s, rx / s, ry / s, s)
        elif job["do"] == "plate":
            new = clean[job["frame"]][i]
        else:
            new = np.asarray(Image.fromarray(p).filter(ImageFilter.GaussianBlur(job.get("strength", 12) / s)))
        q = p.copy()
        on = m > 0
        q[on] = np.clip(p[on] * (1 - m[on]) + new[on] * m[on] + .5, 0, 255).astype(np.uint8)
        out.append(q)
    return out


def rgb(planes, w, h):
    y, u, v = planes
    up = lambda c: Image.fromarray(c).resize((w, h), Image.BILINEAR)
    y = Image.fromarray(np.clip((y.astype(np.float32) - 16) * 255 / 219, 0, 255).astype(np.uint8))
    return Image.merge("YCbCr", (y, up(u), up(v))).convert("RGB")


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("clip")
    p.add_argument("repairs")
    p.add_argument("out")
    p.add_argument("--look")
    p.add_argument("--frames", help="only for --look: show these frames")
    a = p.parse_args()
    jobs, m = json.load(open(a.repairs, encoding="utf-8")), probe(a.clip)
    (w, h), hold, need = m["size"], {}, set()
    for j in jobs:
        j["a"], j["b"] = span(j["frames"])
        if j["do"] not in ("patch", "plate", "blur", "hold") or (j["do"] != "hold" and "at" not in j):
            p.error(f"cannot read {j}")
        if j["do"] == "hold":
            mid = (j["a"] + j["b"]) / 2
            for f in range(j["a"], j["b"] + 1):
                hold[f] = j["a"] - 1 if f <= mid and j["a"] > 0 else j["b"] + 1
        if j["do"] == "plate":
            need.add(j["frame"])
    need |= set(hold.values())
    size = w * h + 2 * ((w + 1) // 2) * ((h + 1) // 2)
    read = lambda: subprocess.Popen(["ffmpeg", "-nostdin", "-v", "error", "-i", a.clip, "-map", "0:v:0", "-fps_mode", "passthrough", "-f", "rawvideo", "-pix_fmt", "yuv420p", "-"], stdout=subprocess.PIPE)
    clean, total = {}, 0
    if need:
        r = read()
        while len(raw := r.stdout.read(size)) == size:
            if total in need:
                clean[total] = split(raw, w, h)
            total += 1
        r.wait()
        if need - set(clean):
            sys.exit(f"the clip has {total} frames, frame {max(need)} does not exist")
    v = m["video"]
    known = [(k, n, v[k]) for k, n in (("color_range", "range"), ("color_primaries", "color_primaries"), ("color_transfer", "color_trc"), ("color_space", "colorspace")) if v.get(k, "unknown") != "unknown"]
    marks = ["-vf", "setparams=" + ":".join(f"{n}={x}" for _, n, x in known)] if known else []
    marks += [x for k, o in (("color_space", "-colorspace"), ("color_primaries", "-color_primaries"), ("color_transfer", "-color_trc"), ("color_range", "-color_range")) if v.get(k) and v[k] != "unknown" for x in (o, v[k])]
    enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "yuv420p", "-s", f"{w}x{h}", "-r", str(m["fps"]), "-i", "-", "-i", a.clip,
                            "-map", "0:v:0", "-map", "1:a:0?", "-c:v", "libx264", "-crf", "12", "-preset", "medium", "-pix_fmt", "yuv420p", *marks, "-c:a", "copy", "-movflags", "+faststart", a.out], stdin=subprocess.PIPE)
    r, f, changed, tiles = read(), 0, 0, []
    show = span(a.frames) if a.frames else None
    while len(raw := r.stdout.read(size)) == size:
        old = split(raw, w, h)
        new = [x.copy() for x in clean[hold[f]]] if f in hold else old
        here = [j for j in jobs if j["do"] != "hold" and j["a"] <= f <= j["b"]]
        for j in here:
            new = apply(j, f, new, clean)
        changed += bool(here) or f in hold
        if a.look and (here or f in hold) and (not show or show[0] <= f <= show[1]):
            first = here[0] if here else None
            step = 1 if show else max(1, ((first["b"] - first["a"] + 1) if first else 1) // 8)
            if not first or (f - first["a"]) % step == 0:
                x, y, rx, ry = place(first["at"], f) if first else (w / 2, h / 2, w / 4, h / 4)
                s = max(rx, ry, 12) * 2.2
                box = (int(x - s), int(y - s), int(x + s), int(y + s))
                tiles.append((f, rgb(old, w, h).crop(box).resize((220, 220), Image.LANCZOS), rgb(new, w, h).crop(box).resize((220, 220), Image.LANCZOS)))
        enc.stdin.write(b"".join(x.tobytes() for x in new))
        f += 1
    r.wait()
    enc.stdin.close()
    if enc.wait():
        sys.exit("ffmpeg could not write the clip")
    late = [j for j in jobs if j["b"] >= f]
    print(f"{a.out}: {f} frames, {changed} repaired" + (f"; LOOK some repairs reach beyond the last frame {f - 1}" if late else ""))
    if a.look and tiles:
        tiles = tiles[:: max(1, len(tiles) // 24 + 1)] if len(tiles) > 24 else tiles
        cols = 8
        sheet = Image.new("RGB", (cols * 224, -(-len(tiles) // cols) * 462), "white")
        d = ImageDraw.Draw(sheet)
        for i, (n, x, y) in enumerate(tiles):
            ox, oy = i % cols * 224, i // cols * 462
            sheet.paste(x, (ox, oy + 14))
            sheet.paste(y, (ox, oy + 238))
            d.text((ox + 4, oy + 1), f"frame {n}: before, after", fill="black")
        sheet.save(a.look)
        print(f"{a.look}: before above, after below")


if __name__ == "__main__":
    main()
