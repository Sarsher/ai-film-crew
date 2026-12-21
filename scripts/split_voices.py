#!/usr/bin/env python3
"""Cut one recorded dialogue into lines and build one file per speaker for a video run.

  python split_voices.py table.json out_dir

table.json:
  {"source": "take.wav", "gap": 0.2, "lufs": -18, "limit": 45,
   "lines": [{"who": "MASTER", "in": 0.02, "out": 4.64, "text": "..."}, ...]}

Writes lines/01_MASTER.wav ..., run_MASTER.mp3 per speaker, and listen.mp3 with all lines in order for approval.
Find "in" and "out" with voice_check.py --phrases. Paths in the table are relative to the table."""
import argparse
import json
from pathlib import Path

from _media import ffmpeg, loudness, probe


def join(files, gap, out):
    """Files one after another with a pause between them."""
    n = len(files)
    pads = "".join(f"[{i}]apad=pad_dur={gap if i < n - 1 else 0}[a{i}];" if gap and i < n - 1 else f"[{i}]anull[a{i}];" for i in range(n))
    graph = pads + "".join(f"[a{i}]" for i in range(n)) + f"concat=n={n}:v=0:a=1[a]"
    ffmpeg(*[x for f in files for x in ("-i", f)], "-filter_complex", graph, "-map", "[a]", "-b:a", "192k", out)


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("table")
    p.add_argument("out_dir")
    a = p.parse_args()
    t = json.loads(Path(a.table).read_text(encoding="utf-8"))
    src = Path(a.table).parent / t["source"]
    gap, target, limit = t.get("gap", 0.2), t.get("lufs", -18), t.get("limit", 45)
    out = Path(a.out_dir)
    (out / "lines").mkdir(parents=True, exist_ok=True)
    total_in = probe(src)["duration"]

    made, by_speaker = [], {}
    for n, line in enumerate(t["lines"], 1):
        s, e = line["in"], line["out"]
        if not 0 <= s < e <= total_in + 0.05:
            p.error(f"line {n}: {s}-{e} is outside the recording ({total_in:.2f} s)")
        f = out / "lines" / f"{n:02d}_{line['who']}.wav"
        raw = f.with_suffix(".raw.wav")
        ffmpeg("-ss", s, "-t", e - s, "-i", src, "-ac", 1, "-ar", 48000, raw)
        gain = max(-20, min(20, target - loudness(raw)[0]))
        d = e - s
        ffmpeg("-i", raw, "-af", f"volume={gain:.2f}dB,alimiter=limit=0.85:level=false,afade=t=in:d=0.02,afade=t=out:st={max(0, d - 0.05):.3f}:d=0.05",
               "-ar", 48000, f)
        raw.unlink()
        made.append(f)
        by_speaker.setdefault(line["who"], []).append(f)
        print(f"{n:02d} {line['who']:<12} {d:5.2f} s  gain {gain:+.1f} dB  {line.get('text', '')}")

    total = 0
    for who, files in by_speaker.items():
        f = out / f"run_{who}.mp3"
        join(files, gap, f)
        d = probe(f)["duration"]
        total += d
        print(f"{f.name}: {len(files)} lines, {d:.2f} s")
    join(made, 0.45, out / "listen.mp3")
    print(f"all voice files together: {total:.2f} s (limit {limit} s)" + ("   <-- TOO LONG: shorten the gaps or split the run" if total >= limit else ""))
    print("check the first and last word of every file before uploading: some words contain a silent gap")


if __name__ == "__main__":
    main()
