#!/usr/bin/env python3
"""First look at a generated clip: length, size, cut times, loudness and a contact sheet.

  python inspect_clip.py clip.mp4 [--fps 2] [--columns 8] [--threshold 0.25] [--range 3.0-5.5] [--sheet out.jpg]

Tiles run left to right, top to bottom; tile n shows second (n - 1) / fps from the start of the range.
Use a high --fps on a short --range to read lips or to look for torn frames."""
import argparse
import math
import re
from pathlib import Path

from _media import ffmpeg, ffmpeg_log, loudness, probe, window


def cuts(path, threshold=0.25):
    """Times of hard cuts, seconds."""
    log = ffmpeg_log("-i", path, "-an", "-vf", f"select='gt(scene,{threshold})',showinfo", "-f", "null", "-")
    return [float(t) for t in re.findall(r"pts_time:([\d.]+)", log)]


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("clip")
    p.add_argument("--fps", type=float, default=2)
    p.add_argument("--columns", type=int, default=8)
    p.add_argument("--width", type=int, default=240, help="width of one tile")
    p.add_argument("--threshold", type=float, default=0.25, help="scene change that counts as a cut")
    p.add_argument("--range", type=window)
    p.add_argument("--sheet")
    a = p.parse_args()

    m = probe(a.clip)
    if not m["video"]:
        p.error("no picture in this file")
    w, h = m["size"]
    print(f"{a.clip}: {m['duration']:.2f} s, {w}x{h}, {float(m['fps']):.3f} fps, sound: {'yes' if m['audio'] else 'NO'}")
    found = cuts(a.clip, a.threshold)
    edges = [0.0, *found, m["duration"]]
    print(f"cuts ({len(found)}):", " ".join(f"{t:.2f}" for t in found) or "none")
    print("shot lengths:", " ".join(f"{y - x:.2f}" for x, y in zip(edges, edges[1:])))
    if m["audio"]:
        i, peak = loudness(a.clip)
        print(f"loudness {i:.1f} LUFS, true peak {peak:.1f} dBTP")

    start, end = a.range or (0, m["duration"])
    n = max(1, math.floor((end - start) * a.fps + 0.001))
    rows = math.ceil(n / a.columns)
    sheet = a.sheet or str(Path(a.clip).with_suffix("")) + "_sheet.jpg"
    ffmpeg("-ss", start, "-t", end - start, "-i", a.clip, "-an",
           "-vf", f"fps={a.fps}:round=up,scale={a.width}:-2,tile={a.columns}x{rows}:padding=4:margin=4", "-frames:v", 1, "-q:v", 3, sheet)
    print(f"sheet: {sheet} ({n} tiles, {rows} rows, one every {1 / a.fps:.3f} s from {start:.2f} s)")


if __name__ == "__main__":
    main()
