#!/usr/bin/env python3
"""Lay one steady music bed under a finished film: evened out, one level from start to end, no ducking.

  python music_bed.py film.mp4 track.mp3 out.mp4 [--start 12.0] [--under 18] [--film-lufs -14.5]

--start  second of the track that falls on the first frame; choose it so that the track's own ending meets the last picture
--under  how far the music lies below the film, dB
The picture is copied untouched. Use a track that you have a licence for."""
import argparse
import sys
import tempfile
from pathlib import Path

from _media import ffmpeg, loudness, probe


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("film")
    p.add_argument("track")
    p.add_argument("out")
    p.add_argument("--start", type=float, default=0)
    p.add_argument("--under", type=float, default=18)
    p.add_argument("--film-lufs", type=float, default=-14.5)
    p.add_argument("--fade-in", type=float, default=1.2)
    p.add_argument("--fade-out", type=float, default=2.5)
    a = p.parse_args()
    if Path(a.film).resolve() == Path(a.out).resolve():
        p.error("write to a new file, keep the approved one")
    m = probe(a.film)
    if not m["audio"]:
        p.error("the film has no sound to compare the music with")
    length, track = float(m["video"].get("duration") or m["duration"]), probe(a.track)["duration"]
    if a.start + length > track + 0.05:
        sys.exit(f"the track is too short: {track:.1f} s, needed {a.start + length:.1f} s")
    now, _ = loudness(a.film)
    gain = a.film_lufs - now
    with tempfile.TemporaryDirectory() as tmp:
        bed = Path(tmp) / "bed.wav"
        ffmpeg("-ss", a.start, "-t", length, "-i", a.track, "-vn", "-af",
               "aresample=48000,dynaudnorm=f=500:g=31:p=0.9:m=10,acompressor=threshold=-24dB:ratio=4:attack=50:release=400,"
               f"afade=t=in:d={a.fade_in},afade=t=out:st={max(0, length - a.fade_out)}:d={a.fade_out}", "-ac", 2, bed)
        level = a.film_lufs - a.under
        music = level - loudness(bed)[0]
        ffmpeg("-i", a.film, "-i", bed, "-filter_complex",
               f"[0:a]aresample=48000,volume={gain:.2f}dB[f];[1:a]volume={music:.2f}dB[m];"
               "[f][m]amix=inputs=2:normalize=0:duration=first,alimiter=limit=0.84:level=false[a]",
               "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "256k", "-ar", 48000, "-movflags", "+faststart", a.out)
    after, peak = loudness(a.out)
    print(f"{a.out}: film {now:.1f} -> {after:.1f} LUFS, music {level:.1f} LUFS ({a.under:.0f} dB under), true peak {peak:.1f} dBTP")


if __name__ == "__main__":
    main()
