#!/usr/bin/env python3
"""Build a cut from a shot list kept in a JSON file.

  python build_cut.py cut.json out.mp4 [--plan] [--preview]

--plan     print the timeline and stop      --preview  half size, fast, to look at timing

cut.json (paths are relative to it):
{"fps": 24, "size": [1080, 1920], "voice_lufs": -16, "master_lufs": -14.5, "clip_sound_db": -2,
 "shots":  [{"id": "s01", "src": "clips/a.mp4", "in": 0.71, "out": 2.0,           cut points in the clip, seconds
             "speed": 1, "crop": 1.0, "x": 0.5, "y": 0.45, "push": 1.06,          crop 1.3 = closer; push = slow zoom over the shot
             "sound_db": 0, "sound_from": "clips/a_no_speech.wav", "mute": [[1.1, 1.8]]},
            {"id": "s02", "src": "stills/letter.png", "seconds": 2.5, "push": 1.05}],
 "voices": [{"src": "audio/01.wav", "shot": "s01", "clip_time": 0.95, "in": 0, "out": 1.4, "gain_db": 0, "tempo": 1},
            {"src": "audio/02.wav", "at": 6.2}],                                  at = second of the film
 "sounds": [{"src": "fx/bell.wav", "shot": "s02", "after": 0.3, "gain_db": -12}], after = seconds after the shot begins
 "bed":    {"src": "audio/room.wav", "gain_db": -6}}

A voice tied to a shot by clip_time stays on the lips when earlier shots change length.
Cut points are moved to the frame grid. All sound is mixed in one sample-exact track over the whole film."""
import argparse
import json
import sys
import tempfile
from pathlib import Path

import numpy as np

from _media import db, ffmpeg, load_audio, loudness, probe, save_audio

SR = 48000
STILLS = {".png", ".jpg", ".jpeg", ".webp"}
COLOUR = ["-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-color_range", "tv"]


def fade(x, start=0.012, end=0.015):
    x = x.copy()
    a, b = min(int(start * SR), len(x) // 2), min(int(end * SR), len(x) // 2)
    if a:
        x[:a] *= np.linspace(0, 1, a)[:, None]
    if b:
        x[-b:] *= np.linspace(1, 0, b)[:, None]
    return x


def lay(track, x, at):
    i = int(round(at * SR))
    if i < 0:
        x, i = x[-i:], 0
    n = min(len(x), len(track) - i)
    if n > 0:
        track[i:i + n] += x[:n]


def plan(cut, root):
    """Frame-exact places of all shots."""
    fps, at, shots = cut.get("fps", 24), 0, []
    for n, s in enumerate(cut["shots"], 1):
        s = dict(s)
        s.setdefault("id", f"s{n:02d}")
        s["path"] = root / s["src"]
        if not s["path"].exists():
            sys.exit(f"{s['id']}: no file {s['path']}")
        s["still"] = s["path"].suffix.lower() in STILLS
        speed = s.get("speed", 1)
        if s["still"]:
            s["a"], s["frames"] = 0, round(s["seconds"] * fps)
        else:
            s["a"], b = round(s["in"] * fps) / fps, round(s["out"] * fps) / fps
            s["frames"] = round((b - s["a"]) / speed * fps)
            s["info"] = probe(s["path"])
            if b > s["info"]["duration"] + 1.5 / fps:
                sys.exit(f"{s['id']}: the clip ends at {s['info']['duration']:.2f} s, before {b:.2f} s")
        if s["frames"] < 1:
            sys.exit(f"{s['id']}: the shot is empty")
        s["f0"], at = at, at + s["frames"]
        shots.append(s)
    if len({s["id"] for s in shots}) != len(shots):
        sys.exit("shot ids repeat")
    return fps, shots, at


def place(item, shots, fps):
    """Film second at which a voice or sound begins."""
    if "at" in item:
        return item["at"]
    s = next((s for s in shots if s["id"] == item.get("shot")), None)
    if s is None:
        sys.exit(f"{item['src']}: give \"at\", or \"shot\" with \"clip_time\" or \"after\"")
    if "clip_time" in item:
        return s["f0"] / fps + (item["clip_time"] - s["a"]) / s.get("speed", 1)
    return s["f0"] / fps + item.get("after", 0)


def picture(s, fps, size, out, preview):
    w, h = size
    zoom, push, x, y = s.get("crop", 1), s.get("push", 1), s.get("x", 0.5), s.get("y", 0.5)
    chain = [] if s["still"] else [f"setpts=(PTS-STARTPTS)/{s.get('speed', 1)}", f"fps={fps}", "tpad=stop_mode=clone:stop_duration=2"]
    if push == 1:
        cw, ch = round(w * zoom / 2) * 2, round(h * zoom / 2) * 2
        chain += [f"scale={cw}:{ch}:force_original_aspect_ratio=increase:flags=lanczos", f"crop={w}:{h}:(iw-{w})*{x}:(ih-{h})*{y}"]
    else:                                                     # drawn at double size first, or the slow zoom trembles
        k = 1 if preview else 2
        last = max(1, s["frames"] - 1)
        z = f"{zoom}*(1+({push}-1)*on/{last})" if push > 1 else f"{zoom}*(1/{push})*(1-(1-{push})*on/{last})"
        chain += [f"scale={w * k}:{h * k}:force_original_aspect_ratio=increase:flags=lanczos", f"crop={w * k}:{h * k}",
                  f"zoompan=z='{z}':x='(iw-iw/zoom)*{x}':y='(ih-ih/zoom)*{y}':d=1:s={w}x{h}:fps={fps}"]
    chain += ["scale=out_range=tv:out_color_matrix=bt709", "setsar=1", "format=yuv420p"]
    source = ["-loop", 1, "-framerate", fps, "-i", s["path"]] if s["still"] else ["-ss", max(0, s["a"] - 0.25 / fps), "-i", s["path"]]
    ffmpeg(*source, "-an", "-vf", ",".join(chain), "-frames:v", s["frames"], "-c:v", "libx264", "-preset", "ultrafast",
           "-crf", 28 if preview else 6, *COLOUR, out)


def clip_sound(s, fps, root):
    if s["still"] or s.get("sound_db", 0) is None:
        return None
    src = root / s["sound_from"] if s.get("sound_from") else s["path"]
    if not probe(src)["audio"]:
        return None
    speed, need = s.get("speed", 1), int(s["frames"] / fps * SR)
    x = load_audio(src, SR, 2, s["a"], s["a"] + s["frames"] / fps * speed)
    for a, b in s.get("mute", []):                            # seconds of the clip, soft edges
        t = s["a"] + np.arange(len(x)) / SR
        edge = 0.02
        x *= 1 - np.clip(np.minimum((t - a) / edge + 1, (b - t) / edge + 1), 0, 1)[:, None]
    if speed != 1:
        with tempfile.TemporaryDirectory() as tmp:
            save_audio(Path(tmp) / "x.wav", x)
            x = load_audio(Path(tmp) / "x.wav", SR, 2, filters=f"atempo={speed}")
    return fade(x[:need]) * db(s.get("sound_db", 0))


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("cut")
    p.add_argument("out")
    p.add_argument("--plan", action="store_true")
    p.add_argument("--preview", action="store_true")
    a = p.parse_args()
    root, cut = Path(a.cut).resolve().parent, json.loads(Path(a.cut).read_text(encoding="utf-8"))
    fps, shots, frames = plan(cut, root)
    size = [v // 4 * 2 for v in cut.get("size", [1080, 1920])] if a.preview else cut.get("size", [1080, 1920])
    length = frames / fps

    voices = sorted(({**v, "start": place(v, shots, fps)} for v in cut.get("voices", [])), key=lambda v: v["start"])
    for v in voices:
        d = probe(root / v["src"])["duration"]
        v["b"] = min(v.get("out", d), d)
        v["end"] = v["start"] + (v["b"] - v.get("in", 0)) / v.get("tempo", 1)
    rows = [(s["f0"] / fps, 0, f"{s['f0'] / fps:7.2f}  {s['frames'] / fps:5.2f} s  {s['id']:<6} {s['src']}  {s['a']:.2f}+") for s in shots]
    rows += [(v["start"], 1, f"{v['start']:7.2f}  {v['end'] - v['start']:5.2f} s     voice {v['src']}") for v in voices]
    print("\n".join(r[2] for r in sorted(rows, key=lambda r: r[:2])))
    print(f"film: {length:.2f} s, {frames} frames, {len(shots)} shots")
    for one, two in zip(voices, voices[1:]):
        if two["start"] < one["end"] - 0.05:
            print(f"overlap: {two['src']} starts {one['end'] - two['start']:.2f} s before {one['src']} ends")
    for v in voices:
        if v["end"] > length + 0.05:
            print(f"cut off: {v['src']} ends {v['end'] - length:.2f} s after the film")
    if a.plan:
        return

    mix, speech = np.zeros((round(length * SR), 2)), np.zeros((round(length * SR), 2))
    for s in shots:
        x = clip_sound(s, fps, root)
        if x is not None and len(x):
            lay(mix, x * db(cut.get("clip_sound_db", 0)), s["f0"] / fps)
    if cut.get("bed"):
        x = load_audio(root / cut["bed"]["src"], SR, 2) * db(cut["bed"].get("gain_db", 0))
        lap = min(SR, len(x) // 4)                            # the room repeats with a crossfade
        at = 0
        while at < len(mix):
            lay(mix, fade(x, lap / SR if at else 0.3, lap / SR), at / SR)
            at += max(1, len(x) - lap)
    for v in voices:
        tempo = v.get("tempo", 1)
        x = load_audio(root / v["src"], SR, 2, v.get("in", 0), v["b"], f"atempo={tempo}" if tempo != 1 else None)
        gain = v.get("gain_db", 0)
        if cut.get("voice_lufs") is not None:
            gain += max(-15, min(15, cut["voice_lufs"] - loudness(root / v["src"])[0]))
        lay(speech, fade(x, 0.008, 0.03) * db(gain), v["start"])
    for f in cut.get("sounds", []):
        x = load_audio(root / f["src"], SR, 2, f.get("in"), f.get("out"))
        lay(mix, fade(x, 0.005, 0.05) * db(f.get("gain_db", 0)), place(f, shots, fps))

    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        for n, s in enumerate(shots):
            picture(s, fps, size, tmp / f"{n:03d}.mp4", a.preview)
        (tmp / "list.txt").write_text("".join(f"file '{n:03d}.mp4'\n" for n in range(len(shots))))
        save_audio(tmp / "mix.wav", mix + speech)
        chain = "anull"
        now, _ = loudness(tmp / "mix.wav")
        if cut.get("master_lufs") is not None and np.isfinite(now) and now > -65:
            chain = f"volume={cut['master_lufs'] - now:.2f}dB"
        ffmpeg("-f", "concat", "-safe", 0, "-i", tmp / "list.txt", "-i", tmp / "mix.wav", "-map", "0:v", "-map", "1:a",
               "-r", fps, "-frames:v", frames, "-c:v", "libx264", "-preset", "ultrafast" if a.preview else "medium", "-crf", 28 if a.preview else 16,
               "-pix_fmt", "yuv420p", *COLOUR, "-af", chain + ",alimiter=limit=0.84:level=false", "-ar", SR, "-c:a", "aac", "-b:a", "256k",
               "-t", length, "-movflags", "+faststart", a.out)
    i, peak = loudness(a.out)
    timeline = Path(a.out).with_suffix(".timeline.json")
    timeline.write_text(json.dumps({"fps": fps, "frames": frames,
                                    "shots": [{"id": s["id"], "start": round(s["f0"] / fps, 4), "end": round((s["f0"] + s["frames"]) / fps, 4), "src": s["src"]} for s in shots],
                                    "voices": [{"src": v["src"], "start": round(v["start"], 3), "end": round(v["end"], 3)} for v in voices]}, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"{a.out}: {i:.1f} LUFS, true peak {peak:.1f} dBTP; timeline in {timeline.name}")


if __name__ == "__main__":
    main()
