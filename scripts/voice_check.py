#!/usr/bin/env python3
"""Check recorded lines before they are used: whispering, pitch, level, and where speech really starts and ends.

  python voice_check.py line1.wav line2.wav ...        one row per file
  python voice_check.py --phrases take.wav             borders of every phrase, seconds

Voiced share: normal speech usually measures 0.5-0.9, a whisper about 0.1. Compare files of the same voice."""
import argparse

import numpy as np

from _media import load_audio

RATE = 16000


def levels(x, size=320, hop=160):
    """RMS level every 10 ms."""
    if len(x) < size:
        x = np.pad(x, (0, size - len(x)))
    frames = np.lib.stride_tricks.sliding_window_view(x, size)[::hop]
    return np.sqrt(np.mean(frames ** 2, axis=1))


def voicing(x):
    """Share of voiced frames, median pitch (Hz), mean level (dBFS)."""
    size, hop, pitches, spoken, loud = 640, 160, [], 0, []
    floor = np.sqrt(np.mean(x ** 2)) * 0.25
    for i in range(0, len(x) - size, hop):
        w = x[i:i + size]
        rms = np.sqrt(np.mean(w ** 2))
        if rms <= floor or rms == 0:
            continue
        spoken += 1
        loud.append(rms)
        w = w - w.mean()
        ac = np.correlate(w, w, "full")[size - 1:]
        ac = ac / (ac[0] + 1e-9)
        lo, hi = RATE // 350, RATE // 70
        k = lo + int(ac[lo:hi].argmax())
        if ac[k] > 0.45:
            pitches.append(RATE / k)
    if not spoken:
        return 0.0, 0.0, float("-inf")
    return len(pitches) / spoken, float(np.median(pitches)) if pitches else 0.0, float(20 * np.log10(np.mean(loud)))


def phrases(x, below_peak_db=32, join_gap=0.09, shortest=0.05):
    """Stretches of speech separated by pauses: [(start, end), ...] in seconds."""
    e = 20 * np.log10(levels(x) + 1e-9)
    on = e > e.max() - below_peak_db
    out = []
    for i in np.flatnonzero(on):
        if out and (i - out[-1][1]) * 0.01 <= join_gap:
            out[-1][1] = i + 1
        else:
            out.append([i, i + 1])
    return [(round(a * 0.01, 2), round(b * 0.01 + 0.01, 2)) for a, b in out if (b - a) * 0.01 >= shortest]


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("files", nargs="+")
    p.add_argument("--phrases", action="store_true")
    p.add_argument("--pause", type=float, default=0.09, help="a gap shorter than this does not split a phrase, seconds")
    p.add_argument("--min-voiced", type=float, default=0.35, help="mark files below this as whispered")
    a = p.parse_args()
    for f in a.files:
        x = load_audio(f, RATE)
        if a.phrases:
            print(f)
            for n, (s, e) in enumerate(phrases(x, join_gap=a.pause), 1):
                print(f"  {n:3d}  {s:7.2f} - {e:7.2f}   {e - s:5.2f} s")
            continue
        v, hz, level = voicing(x)
        print(f"{f}: {len(x) / RATE:.2f} s, voiced {v:.2f}, pitch {hz:.0f} Hz, level {level:.1f} dBFS" + ("   <-- WHISPER?" if v < a.min_voiced else ""))


if __name__ == "__main__":
    main()
