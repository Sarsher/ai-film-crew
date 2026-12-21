#!/usr/bin/env python3
"""Put your own recording over a phrase of a talking clip so that it follows the clip's lips.

  python fit_voice.py --clip speech.wav --at 3.62-4.39 --take line01.wav [--use 0.10-0.95] --out fitted.wav [--full full.wav]

--at   where the phrase is spoken in the clip, seconds; from pause to pause works best
--use  the same words in the recording (default: the whole file)
--full also writes the whole clip speech with the phrase replaced

The same words must be spoken in both. The recording is stretched unevenly, without a change of pitch, along a path found by
dynamic time warping, then matched to the clip in loudness and tone. The report names the reading speed: outside about 0.75-1.35
it stops sounding natural, so use a wider phrase or keep the clip's own word."""
import argparse
import sys

import numpy as np

from _media import load_audio, save_audio, window

SR, HOP = 48000, 480                                          # 10 ms steps


def features(x):
    """Cepstral features every 10 ms, mean and variance removed, so that two different voices can be compared."""
    x = np.convolve(x, np.hanning(9) / np.hanning(9).sum(), "same")[::3]          # 16 kHz
    n, size, hop = 1024, 640, 160
    x = np.pad(x, (size // 2, size // 2))
    mel = lambda f: 2595 * np.log10(1 + f / 700)
    points = 700 * (10 ** (np.linspace(mel(80), mel(7600), 42) / 2595) - 1)
    f = np.fft.rfftfreq(n, 1 / 16000)
    bank = np.array([np.clip(np.minimum((f - points[i]) / (points[i + 1] - points[i]), (points[i + 2] - f) / (points[i + 2] - points[i + 1])), 0, None) for i in range(40)])
    s = np.array([np.abs(np.fft.rfft(x[i:i + size] * np.hanning(size), n)) ** 2 for i in range(0, len(x) - size, hop)]) @ bank.T
    log = np.log(s + 1e-7)
    log = np.maximum(log, log.max() - 9)
    c = log @ np.cos(np.pi / 40 * (np.arange(40) + 0.5)[None] * np.arange(14)[:, None]).T
    c = np.hstack([c, 2 * np.gradient(c, axis=0)])
    return (c - c.mean(0)) / (c.std(0) + 1e-6)


def align(take, clip):
    """Dynamic time warping with tied ends: for every clip step, the matching step of the take."""
    n, k = len(take), len(clip)
    cost = np.sqrt(((take[:, None] - clip[None]) ** 2).mean(-1))
    total, came = np.full((n + 1, k + 1), 1e9), np.zeros((n, k), int)
    total[0, 0] = 0
    for i in range(n):
        for j in range(k):
            options = (total[i, j], total[i, j + 1] + 0.25, total[i + 1, j] + 0.25)
            came[i, j] = int(np.argmin(options))
            total[i + 1, j + 1] = cost[i, j] + options[came[i, j]]
    i, j, sums, counts = n - 1, k - 1, np.zeros(k), np.zeros(k)
    while i >= 0 and j >= 0:
        sums[j] += i
        counts[j] += 1
        q = came[i, j]
        i -= q in (0, 1)
        j -= q in (0, 2)
    return sums / np.maximum(counts, 1)


def even(path, weight, strength=60.0):
    """The closest path with an even reading speed; loud steps count more."""
    n = len(path)
    d = np.diff(np.eye(n), axis=0)
    a = np.diag(weight) + strength * d.T @ d
    b = weight * path + strength * d.T @ np.full(n - 1, (path[-1] - path[0]) / (n - 1))
    for i in (0, -1):
        a[i, i] += 1e3
        b[i] += 1e3 * path[i]
    return np.maximum.accumulate(np.linalg.solve(a, b))


def stretch(x, where, length, size=1440, search=480):
    """Overlap-add with a waveform search: output sample o is taken from input sample where(o), pitch unchanged."""
    hop, w = size // 2, np.hanning(size + 1)[:-1]
    out, norm = np.zeros(length + 2 * size), np.zeros(length + 2 * size)
    x = np.pad(x, (size + search, 2 * size + search))
    last = None
    for o in range(0, length + hop, hop):
        c = int(where(min(o, length - 1))) + size + search - hop
        c = min(max(c, search), len(x) - size - search - 1)
        if last is not None:
            want = x[last + hop:last + hop + size]
            if len(want) == size:
                seg = x[c - search:c + search + size]
                score = np.correlate(seg, want, "valid") / np.sqrt(np.convolve(seg ** 2, np.ones(size), "valid") + 1e-9)
                c = c - search + int(np.argmax(score))
        out[o:o + size] += x[c:c + size] * w
        norm[o:o + size] += w
        last = c
    return (out / np.maximum(norm, 1e-3))[hop:hop + length]


def level(x):
    """RMS of the louder parts only, so that pauses do not count."""
    e = np.array([np.sqrt(np.mean(x[i:i + 2400] ** 2)) for i in range(0, max(1, len(x) - 2400), 1200)])
    return float(np.sqrt(np.mean(e[e >= e.max() * 0.25] ** 2)))


def tone_filter(src, dst, cap=5.0, n=4096):
    """A gentle filter that moves the average tone of src towards dst, at most `cap` dB."""
    def average(x):
        x = np.pad(x, (0, max(0, n - len(x))))
        f = [x[i:i + n] for i in range(0, len(x) - n + 1, n // 2)]
        e = np.array([np.mean(q ** 2) for q in f])
        return np.mean([np.abs(np.fft.rfft(q * np.hanning(n))) ** 2 for q, keep in zip(f, e >= np.percentile(e, 55)) if keep], 0)
    f, a, b = np.fft.rfftfreq(n, 1 / SR), average(src), average(dst)
    centres = np.geomspace(90, 14000, 22)
    g = np.array([10 * np.log10((b[(f > c / 1.26) & (f < c * 1.26)].mean() + 1e-14) / (a[(f > c / 1.26) & (f < c * 1.26)].mean() + 1e-14)) for c in centres])
    g = np.clip(np.convolve(np.pad(g - np.median(g), 1, "edge"), [0.25, 0.5, 0.25], "valid"), -cap, cap)
    h = np.fft.irfft(10 ** (np.interp(np.log(np.maximum(f, 20)), np.log(centres), g) / 20))
    return np.roll(h, 1024)[:2048] * np.hanning(2048)


def fit(take, clip, match_tone=True):
    """The take, retimed to the clip. Returns samples and the local reading speed (1 = as recorded)."""
    if match_tone:
        take = np.convolve(take, tone_filter(take, clip), "full")[1024:1024 + len(take)]
    path = align(features(take), features(clip))
    energy = np.sqrt(np.array([np.mean(clip[i * HOP:(i + 1) * HOP] ** 2) if i * HOP < len(clip) else 0 for i in range(len(path))]))
    path = even(path, 0.02 + energy / (energy.max() + 1e-9))
    out = stretch(take, lambda o: np.interp(o, np.arange(len(path)) * HOP, path * HOP), len(clip))
    out *= level(clip) / (level(out) + 1e-9)
    fade = int(0.012 * SR)
    ramp = np.linspace(0, 1, fade)
    out[:fade] *= ramp
    out[-fade:] *= ramp[::-1]
    return out, np.gradient(path)[energy > energy.max() * 0.1]


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--clip", required=True)
    p.add_argument("--at", required=True, type=window)
    p.add_argument("--take", required=True)
    p.add_argument("--use", type=window)
    p.add_argument("--out", required=True)
    p.add_argument("--full")
    p.add_argument("--no-tone", action="store_true", help="keep the recording's own tone")
    a = p.parse_args()
    speech = load_audio(a.clip, SR)
    s, e = (int(t * SR) for t in a.at)
    clip = speech[s:e]
    take = load_audio(a.take, SR, 1, *(a.use or (None, None)))
    if min(len(clip), len(take)) < 0.12 * SR:
        sys.exit("a phrase needs at least 0.12 s on both sides")
    if len(clip) > 15 * SR:
        sys.exit("fit phrases, not whole scenes: 15 s is the limit")
    out, speed = fit(take, clip, not a.no_tone)
    save_audio(a.out, out, SR)
    lo, mid, hi = np.percentile(speed, [10, 50, 90])
    print(f"{a.out}: {len(out) / SR:.2f} s; reading speed {lo:.2f} / {mid:.2f} / {hi:.2f} (slow, middle, fast parts)" + ("   <-- listen: strongly stretched" if lo < 0.75 or hi > 1.35 else ""))
    if a.full:
        fade = int(0.012 * SR)
        keep = np.ones(len(speech))
        keep[s:e] = 0
        keep[s:s + fade] = np.linspace(1, 0, fade)
        keep[e - fade:e] = np.linspace(0, 1, len(keep[e - fade:e]))
        full = speech * keep
        full[s:s + len(out)] += out
        save_audio(a.full, full, SR)
        print(f"{a.full}: the whole track with the phrase replaced")


if __name__ == "__main__":
    main()
