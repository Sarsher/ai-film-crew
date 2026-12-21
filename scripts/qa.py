#!/usr/bin/env python3
"""Technical check of a finished vertical film. Exit code 1 when something fails.

  python qa.py film.mp4 [--size 1080x1920] [--max-seconds 179] [--lufs -14.5] [--sheet cuts.jpg]

Also writes a sheet with the frame before and after every cut, where flashes of a wrong shot hide.
It measures; it does not see bad hands or wrong faces. Watch the film as well."""
import argparse
import math
import re
import sys
from pathlib import Path

from _media import count_frames, ffmpeg, ffmpeg_log, loudness, probe
from inspect_clip import cuts


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("film")
    p.add_argument("--size", default="1080x1920")
    p.add_argument("--max-seconds", type=float, default=179)
    p.add_argument("--lufs", type=float, default=-14.5)
    p.add_argument("--sheet")
    a = p.parse_args()
    m, failed = probe(a.film), []

    def row(name, ok, text, warn=False):
        state = "ok  " if ok else "WARN" if warn else "FAIL"
        if not ok and not warn:
            failed.append(name)
        print(f"{state}  {name:<14} {text}")

    v, s = m["video"], m["audio"]
    if not v:
        sys.exit("no picture in this file")
    fps, frames = m["fps"], count_frames(a.film)
    row("length", m["duration"] <= a.max_seconds, f"{m['duration']:.2f} s, {frames} frames (limit {a.max_seconds:g} s)")
    row("size", "x".join(map(str, m["size"])) == a.size, f"{m['size'][0]}x{m['size'][1]}, expected {a.size}")
    row("frame rate", v["avg_frame_rate"] == v["r_frame_rate"], f"{float(fps):.3f} fps" + ("" if v["avg_frame_rate"] == v["r_frame_rate"] else f", average {v['avg_frame_rate']}: not constant"), warn=True)
    row("picture codec", v["codec_name"] == "h264" and v.get("pix_fmt") == "yuv420p", f"{v['codec_name']} {v.get('pix_fmt')}")
    row("colour", v.get("color_space") == "bt709" and v.get("color_range", "tv") == "tv", f"{v.get('color_space', 'not marked')}, range {v.get('color_range', 'not marked')}", warn=True)

    log = ffmpeg_log("-i", a.film, "-an", "-vf", "blackdetect=d=0.08:pix_th=0.06,freezedetect=n=0.0008:d=1.2", "-f", "null", "-")
    black = re.findall(r"black_start:([\d.]+) black_end:([\d.]+)", log)
    row("black", not black, ", ".join(f"{x}-{y} s" for x, y in black) or "none", warn=True)
    freezes = re.findall(r"freeze_start: ([\d.]+)", log)
    row("frozen", not freezes, "from " + ", ".join(f"{float(x):.2f}" for x in freezes) + " s: planned stills?" if freezes else "none", warn=True)

    if not s:
        row("sound", False, "no sound track", warn=True)
    else:
        row("sound codec", s["codec_name"] == "aac" and s["sample_rate"] == "48000", f"{s['codec_name']} {s['sample_rate']} Hz, {s['channels']} ch", warn=True)
        i, peak = loudness(a.film)
        row("loudness", abs(i - a.lufs) <= 1.5, f"{i:.1f} LUFS, wanted about {a.lufs:g}")
        row("true peak", peak <= -0.5, f"{peak:.1f} dBTP, wanted -1 or lower")
        quiet = ffmpeg_log("-i", a.film, "-vn", "-af", "silencedetect=n=-55dB:d=0.4", "-f", "null", "-")
        gaps = [(max(0.0, float(x)), float(y)) for x, y in re.findall(r"silence_start: (-?[\d.]+)[\s\S]*?silence_end: ([\d.]+)", quiet)]
        row("silence", not gaps, ", ".join(f"{x:.2f}-{y:.2f} s" for x, y in gaps) + ": holes in the background?" if gaps else "no holes", warn=True)
        difference = abs(float(v.get("duration") or m["duration"]) - float(s.get("duration") or m["duration"]))
        row("sound length", difference < 0.1, f"{difference * 1000:.0f} ms from the picture")

    found = cuts(a.film)
    row("first cut", bool(found) and found[0] <= 3, f"{found[0]:.2f} s" if found else "no cuts found", warn=True)
    short = [f"{x:.2f}" for x, y in zip([0.0, *found], [*found, m["duration"]]) if y - x < 0.25]
    row("flashes", not short, "very short shots at " + ", ".join(short) + " s" if short else "none", warn=True)
    if found:
        sheet = a.sheet or str(Path(a.film).with_suffix("")) + "_cuts.jpg"
        pick = "+".join(f"eq(n,{max(0, round(t * fps) + d)})" for t in found for d in (-1, 0))
        rows = math.ceil(len(found) * 2 / 10)
        ffmpeg("-i", a.film, "-an", "-vf", f"select='{pick}',scale=200:-2,tile=10x{rows}:padding=4:margin=4", "-fps_mode", "passthrough", "-frames:v", 1, "-q:v", 3, sheet)
        print(f"      pairs of frames before and after {len(found)} cuts: {sheet}")
    print("FAILED: " + ", ".join(failed) if failed else "technical check passed; now watch it once at normal speed")
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
