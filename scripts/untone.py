#!/usr/bin/env python3
"""Take unwanted music out of a clip's background: steady tones are pressed down to their neighbours, noises stay.

  python untone.py background.wav clean.wav [--range 12.9-30.4 --range 40.9-44.0]

Run it on the background only, after a stem separator has taken the speech away: a sung or spoken vowel is a steady tone as well.
Without --range the whole file is treated. Drums and other short sounds are not music to this script."""
import argparse

import numpy as np

from _media import load_audio, save_audio, window

SR = 48000


def untone(x, size=8192, hop=2048, neighbours=24, lasting=9):
    """One channel. A partial is music when it stands out from its neighbours in pitch and lasts in time."""
    w = np.hanning(size + 1)[:-1]
    n = len(x)
    x = np.pad(x, size)
    starts = range(0, len(x) - size, hop)
    spec = np.array([np.fft.rfft(x[i:i + size] * w) for i in starts])
    mag = np.abs(spec) + 1e-9
    slide = np.lib.stride_tricks.sliding_window_view
    around = np.median(slide(np.pad(mag, ((0, 0), (neighbours, neighbours)), "reflect"), 2 * neighbours + 1, axis=1), axis=2)
    steady = np.median(slide(np.pad(mag, ((lasting // 2, lasting // 2), (0, 0)), "edge"), lasting, axis=0), axis=2)
    press = np.minimum(1, 1.1 * around / mag)
    music = np.clip((steady / around - 1.3) / 1.2, 0, 1)
    spec *= 1 - music * (1 - press)
    out, norm = np.zeros(len(x)), np.zeros(len(x))
    for frame, i in zip(spec, starts):
        out[i:i + size] += np.fft.irfft(frame, size) * w
        norm[i:i + size] += w * w
    return (out / np.maximum(norm, 0.1))[size:size + n]


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("source")
    p.add_argument("out")
    p.add_argument("--range", type=window, action="append")
    p.add_argument("--passes", type=int, default=2)
    a = p.parse_args()
    x = load_audio(a.source, SR, 2)
    y, total, fade = x.copy(), len(x), int(0.15 * SR)
    for s, e in a.range or [(0, total / SR)]:
        i, j = int(s * SR), min(total, int(e * SR))
        lead = max(0, i - SR)
        z = x[lead:j + SR].copy()
        for _ in range(a.passes):
            z = np.stack([untone(z[:, c]) for c in range(2)], 1)
        z = z[i - lead:i - lead + j - i]
        mix = np.ones(j - i)
        if i > 0:
            mix[:fade] = np.linspace(0, 1, fade)
        if j < total:
            mix[-fade:] = np.linspace(1, 0, fade)
        y[i:j] = x[i:j] * (1 - mix[:, None]) + z * mix[:, None]
        print(f"{s:.2f}-{j / SR:.2f} s: level {20 * np.log10((np.sqrt(np.mean(y[i:j] ** 2)) + 1e-9) / (np.sqrt(np.mean(x[i:j] ** 2)) + 1e-9)):+.1f} dB")
    save_audio(a.out, y, SR)


if __name__ == "__main__":
    main()
