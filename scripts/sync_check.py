#!/usr/bin/env python3
"""How far the laid voice is from the clip's own speech, phrase by phrase. The lips follow the clip's own speech.

  python sync_check.py clip_speech.wav laid_voice.wav [--phrases 0.4-1.9 2.3-4.0] [--max-shift 300] [--ok 50]

Both files must be on the film's timeline (cut the clip's speech the same way as the picture first).
Without --phrases the phrases are found in the laid voice. A positive shift means that the voice is late.
Low correlation means other words or another rhythm: look at the lips there, the number says little."""
import argparse
import sys

import numpy as np

from _media import load_audio, window
from voice_check import RATE, levels, phrases


def shift(clip, voice, start, end, reach=0.3):
    """(ms the voice is late, correlation) for one phrase."""
    pad = reach + 0.1
    def envelope(x):
        x = np.pad(x, (int(pad * RATE), int((pad + 1) * RATE)))
        e = np.sqrt(levels(x[int(start * RATE):int((end + 2 * pad) * RATE)]))
        return (e - e.mean()) / (e.std() + 1e-9)
    a, b = envelope(clip), envelope(voice)
    n = min(len(a), len(b))
    a, b, best = a[:n], b[:n], (0, -9.0)
    steps = int(reach * 100)
    for k in range(-steps, steps + 1):
        c = float(np.mean(a[max(0, -k):n - max(0, k)] * b[max(0, k):n - max(0, -k)]))
        if c > best[1]:
            best = (k * 10, c)
    return best


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("clip_speech")
    p.add_argument("laid_voice")
    p.add_argument("--phrases", nargs="+", type=window)
    p.add_argument("--max-shift", type=int, default=300, help="search range, ms")
    p.add_argument("--ok", type=int, default=50, help="shift that still passes, ms")
    a = p.parse_args()
    clip, voice = load_audio(a.clip_speech, RATE), load_audio(a.laid_voice, RATE)
    late = 0
    for s, e in a.phrases or phrases(voice, join_gap=0.25):
        ms, c = shift(clip, voice, s, e, a.max_shift / 1000)
        bad = abs(ms) > a.ok or c < 0.5
        late += bad
        print(f"{s:7.2f} - {e:7.2f}  voice {'late ' if ms > 0 else 'early' if ms < 0 else 'exact'} {abs(ms):3d} ms  correlation {c:.2f}" + ("   <-- look" if bad else ""))
    print(f"{late} phrase(s) to look at" if late else "all phrases inside the limit")
    sys.exit(1 if late else 0)


if __name__ == "__main__":
    main()
