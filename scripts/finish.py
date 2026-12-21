#!/usr/bin/env python3
"""Bring a finished film to upload form on a copy: loudness, size, constant frame rate, colour marks; a small speed-up if wanted.

  python finish.py film_v3.mp4 film_v4.mp4 [--lufs -14.5] [--size 1080x1920] [--speed 1.08]

--speed  1.08 makes the whole film 8 % shorter and keeps the pitch of the voices; ask first, it changes the film
When size, frame rate and speed already fit, the picture is copied without loss. A smaller picture is enlarged, which adds pixels
and no detail. Black gaps, frozen shots and holes in the sound are not touched: they are decisions about the cut."""
import argparse
from pathlib import Path

from _media import ffmpeg, loudness, probe


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("film")
    p.add_argument("out")
    p.add_argument("--lufs", type=float, default=-14.5)
    p.add_argument("--size", default="1080x1920")
    p.add_argument("--speed", type=float, default=1)
    a = p.parse_args()
    if Path(a.out).exists() or Path(a.film).resolve() == Path(a.out).resolve():
        p.error(f"{a.out} exists already: give a new version number")
    if not 0.8 <= a.speed <= 1.25:
        p.error("--speed is for small corrections, 0.8 to 1.25")
    m, (w, h) = probe(a.film), map(int, a.size.split("x"))
    v, (w0, h0) = m["video"], m["size"]
    if (w0 > h0) != (w > h):
        p.error(f"the film is {w0}x{h0}: turning it into {a.size} needs a new framing, not a resize")
    same = (w0, h0) == (w, h) and a.speed == 1 and v["avg_frame_rate"] == v["r_frame_rate"] and v["codec_name"] == "h264" and v.get("pix_fmt") == "yuv420p"
    picture = ["-c:v", "copy"] if same else [
        "-vf", f"setpts=PTS/{a.speed},fps={m['fps']},scale={w}:{h}:force_original_aspect_ratio=increase:flags=lanczos:out_range=tv:out_color_matrix=bt709,crop={w}:{h},setsar=1,format=yuv420p",
        "-c:v", "libx264", "-crf", 16, "-preset", "medium", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-color_range", "tv"]
    sound = []
    if m["audio"]:
        now, _ = loudness(a.film)
        if now > -65:
            sound = ["-af", f"atempo={a.speed},volume={a.lufs - now:.2f}dB,alimiter=limit=0.84:level=false"]
        sound += ["-c:a", "aac", "-b:a", "256k", "-ar", 48000]
    ffmpeg("-i", a.film, "-map", "0:v:0", "-map", "0:a:0?", *picture, *sound, "-movflags", "+faststart", a.out)
    d, n = probe(a.out), loudness(a.out) if m["audio"] else None
    print(f"{a.out}: {m['duration']:.2f} -> {d['duration']:.2f} s, {w0}x{h0} -> {d['size'][0]}x{d['size'][1]}, picture {'copied without loss' if same else 'encoded once'}" + (f", {now:.1f} -> {n[0]:.1f} LUFS, true peak {n[1]:.1f} dBTP" if n else ", no sound"))
    print("now run qa.py on the new file")


if __name__ == "__main__":
    main()
