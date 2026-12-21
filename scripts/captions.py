#!/usr/bin/env python3
"""Subtitles in which every word changes colour at the moment it is spoken.

  python captions.py film.mp4 cues.json words.json out.mp4 [--sound clean_voice.wav] [--plan]

cues.json: {"font": "/path/font.ttf", "size": 66, "y": 1450, "spoken": "FFC83D", "colour": "FFFFFF", "outline": 6,
            "cues": [{"t": "This watch is broken."}, {"t": "Five minutes/fast.", "y": 1300}, {"t": "...", "a": 6.1, "b": 7.4}]}
           "/" breaks the line; "y" is the centre of the text, pixels from the top; "a"/"b" (film seconds) override the times
words.json: from words.py, made from the same timeline as the film
--sound     clean voice on the film's timeline: starts and ends are moved to the real edges of speech
--plan      print the times and stop

The words come from the cues (your approved text), the times from the recognised speech. Lines marked DIFF were heard differently:
check the time there. Fonts: use one that has the letters of your language and a licence for video."""
import argparse
import json
import re
import subprocess
import sys
import unicodedata
from difflib import SequenceMatcher
from pathlib import Path

from _media import count_frames, probe

FONTS = ["/System/Library/Fonts/Supplemental/Arial Rounded Bold.ttf", "/System/Library/Fonts/Supplemental/Arial Bold.ttf",
         "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", "C:/Windows/Fonts/arialbd.ttf"]
SPACES = re.compile(r"[ \t\n/]+")                             # a non-breaking space keeps a brand name together as one word


def plain(s):
    return re.sub(r"[\W_]", "", unicodedata.normalize("NFKC", s).lower().replace("ё", "е"))


def match(cues, words):
    """Give every written word the time of the heard word."""
    heard = []
    for w in words:
        k = plain(w["w"])
        if not k:
            continue
        if w["w"].startswith("-") and heard:                  # "forty" "-two"
            heard[-1] = (heard[-1][0] + k, heard[-1][1], w["b"])
        else:
            heard.append((k, w["a"], w["b"]))
    written = [(plain(x), i) for i, c in enumerate(cues) for x in SPACES.split(c["t"]) if plain(x)]
    hit = {}
    for tag, i1, i2, j1, j2 in SequenceMatcher(None, [w for w, _ in written], [h[0] for h in heard], autojunk=False).get_opcodes():
        if tag == "equal" or (tag == "replace" and i2 - i1 == j2 - j1):
            hit.update({i1 + k: j1 + k for k in range(i2 - i1)})
        if tag != "equal":
            print("DIFF written", [w for w, _ in written[i1:i2]], "heard", [h[0] for h in heard[j1:j2]])
    for i, c in enumerate(cues):
        mine = [k for k, (_, n) in enumerate(written) if n == i]
        c["times"] = [heard[hit[k]][1:] if k in hit else None for k in mine]
        c["letters"] = [len(written[k][0]) + 1 for k in mine]
        known = [t for t in c["times"] if t]
        if not known and not ("a" in c and "b" in c):
            sys.exit(f"no time found for «{c['t']}»: give it \"a\" and \"b\"")
        c.setdefault("a", known[0][0] if known else 0)
        c.setdefault("b", known[-1][1] if known else 0)


def snap(cues, edges):
    """Recognisers stretch words into the silence around them: move the times to the real edges of speech."""
    for c in cues:
        def forward(t, limit):
            inside = next((s for s, e in edges if s <= t < e - 0.05), None)
            if inside is not None:
                return inside if t - inside < 0.2 else t
            return next((s for s, _ in edges if t <= s <= limit), t)
        c["a"] = forward(c["a"], c["b"] - 0.05)
        ends = [e for _, e in edges if c["a"] < e and abs(e - c["b"]) < 0.5]
        if ends:
            c["b"] = min(ends, key=lambda e: abs(e - c["b"]))
        c["times"] = [None if t is None else (next((s for s, e in edges if t[0] <= s < t[1] - 0.04 and not any(s2 <= t[0] < e2 - 0.05 for s2, e2 in edges)), t[0]), t[1]) for t in c["times"]]


def schedule(cues, fps, frames):
    for c in cues:                                            # start of every word inside the phrase
        t = [None if x is None else x[0] for x in c["times"]]
        if t:
            t[0] = c["a"]
        for j in range(1, len(t)):
            if t[j] is None:
                r = next((k for k in range(j + 1, len(t)) if t[k] is not None), None)
                end = t[r] if r else c["b"]
                t[j] = t[j - 1] + (end - t[j - 1]) * c["letters"][j - 1] / sum(c["letters"][j - 1:r])
            t[j] = max(t[j], t[j - 1] + 0.06)
        c["starts"] = t
    for i, c in enumerate(cues):                              # a touch early, long enough to read, no overlap, no one-frame gaps
        limit = cues[i + 1]["a"] - 0.06 if i + 1 < len(cues) else frames / fps
        end = max(c["b"] + 0.3, c["a"] + 0.9)
        if limit - end < 0.25:
            end = limit
        c["f0"], c["f1"] = max(0, round((c["a"] - 0.06) * fps)), min(frames, round(min(end, limit) * fps))
        if c["f1"] <= c["f0"]:
            sys.exit(f"«{c['t']}» has no time on screen: check the order of the cues")
        d = (c["f1"] - c["f0"]) / fps
        speed = len(c["t"]) / d
        print(f"{c['f0'] / fps:7.2f} - {c['f1'] / fps:7.2f}  {speed:4.1f} letters/s  {c['t']}" + ("   <-- fast to read" if speed > 21 else ""))


def missing(path, index, text):
    """Letters that the font would draw as empty boxes."""
    from PIL import ImageFont
    font = ImageFont.truetype(path, 40, index=index)
    box = bytes(font.getmask("\U0010FFFF"))
    return sorted({ch for ch in text if not ch.isspace() and ch != "/" and bytes(font.getmask(ch)) == box})


def painter(style, width):
    from PIL import Image, ImageDraw, ImageFilter, ImageFont
    text = "".join(c["t"] for c in style["cues"])
    if style.get("font"):
        path, lost = style["font"], missing(style["font"], style.get("font_index", 0), text)
        if lost:
            sys.exit(f"{path} has no letters {' '.join(lost)}: choose another font")
    else:
        path = next((f for f in FONTS if Path(f).exists() and not missing(f, 0, text)), None)
        if not path:
            sys.exit("no default font has all letters of these subtitles: give \"font\" in cues.json")
        print(f"font: {path}")
    size, stroke = style.get("size", 66), style.get("outline", 6)
    font, step = ImageFont.truetype(path, size, index=style.get("font_index", 0)), round(size * 1.22)
    rgb = lambda h: tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))
    rest, spoken = rgb(style.get("colour", "FFFFFF")), rgb(style.get("spoken", "FFC83D"))
    cache = {}

    def draw(cue, fills):
        key = (cue["t"], fills)
        if key in cache:
            return cache[key]
        lines = cue["t"].split("/")
        h = step * len(lines) + stroke * 2 + 60
        letters, shadow = Image.new("RGBA", (width, h)), Image.new("RGBA", (width, h))
        d, ds, n = ImageDraw.Draw(letters), ImageDraw.Draw(shadow), -1
        todo = []
        for row, line in enumerate(lines):
            w = font.getlength(line)
            if w > width * 0.86:
                sys.exit(f"too wide: «{line}» is {w:.0f} px; break the line with / or use a smaller size")
            x0, y = (width - w) / 2, 30 + stroke + row * step
            at = 0
            for word in re.split("( )", line):
                if word.strip():
                    n += bool(plain(word))
                    k = fills[n] if 0 <= n < len(fills) else 0
                    todo.append((x0 + font.getlength(line[:at]), y, word, tuple(round(a + (b - a) * k) for a, b in zip(rest, spoken))))
                at += len(word)
        for x, y, word, _ in todo:
            ds.text((x, y + 4), word, font=font, fill=(0, 0, 0, 150), stroke_width=stroke, stroke_fill=(0, 0, 0, 150))
        for x, y, word, _ in todo:                            # all outlines first, so that none covers a neighbour
            d.text((x, y), word, font=font, fill=(18, 13, 10, 255), stroke_width=stroke, stroke_fill=(18, 13, 10, 255))
        for x, y, word, colour in todo:
            d.text((x, y), word, font=font, fill=(*colour, 255))
        cache[key] = Image.alpha_composite(shadow.filter(ImageFilter.GaussianBlur(7)), letters)
        return cache[key]
    return draw


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("film")
    p.add_argument("cues")
    p.add_argument("words")
    p.add_argument("out")
    p.add_argument("--sound")
    p.add_argument("--plan", action="store_true")
    a = p.parse_args()
    if Path(a.film).resolve() == Path(a.out).resolve():
        p.error("write to a new file, keep the version without subtitles")
    style = json.loads(Path(a.cues).read_text(encoding="utf-8"))
    cues, words = style["cues"], json.loads(Path(a.words).read_text(encoding="utf-8"))
    m = probe(a.film)
    fps, frames, (w, h) = float(m["fps"]), count_frames(a.film), m["size"]
    match(cues, words)
    if a.sound:
        from voice_check import RATE, phrases
        from _media import load_audio
        snap(cues, phrases(load_audio(a.sound, RATE), join_gap=0.12))
    schedule(cues, fps, frames)
    if a.plan:
        return

    from PIL import Image
    draw, y0 = painter(style, w), style.get("y", round(h * 0.75))
    tall = max(draw(c, (0,) * len(c["starts"])).height for c in cues)
    centres = [c.get("y", y0) for c in cues]
    top = max(0, min(centres) - tall // 2)
    bottom = min(h, max(centres) + tall // 2 + 2)
    top, bottom = top // 2 * 2, (bottom + 1) // 2 * 2
    empty = bytes(w * (bottom - top) * 4)
    enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-i", a.film, "-f", "rawvideo", "-pix_fmt", "rgba", "-s", f"{w}x{bottom - top}", "-r", str(m["fps"]), "-i", "-",
                            "-filter_complex", f"[0:v][1:v]overlay=0:{top}:format=yuv420:eof_action=pass[v]", "-map", "[v]", "-map", "0:a?",
                            "-c:v", "libx264", "-crf", "17", "-preset", "medium", "-pix_fmt", "yuv420p", "-colorspace", "bt709", "-color_primaries", "bt709",
                            "-color_trc", "bt709", "-color_range", "tv", "-c:a", "copy", "-movflags", "+faststart", a.out], stdin=subprocess.PIPE)
    last, data = None, empty
    for f in range(frames):
        c = next((c for c in cues if c["f0"] <= f < c["f1"]), None)
        fills = tuple(round(min(1, max(0, (f - round(t * fps) + 2) / 3)), 2) for t in c["starts"]) if c else ()   # a word turns over three frames
        if (id(c), fills) != last:
            last, data = (id(c), fills), empty
            if c:
                band, text = Image.new("RGBA", (w, bottom - top)), draw(c, fills)
                band.paste(text, (0, c.get("y", y0) - text.height // 2 - top))
                data = band.tobytes()
        try:
            enc.stdin.write(data)
        except BrokenPipeError:
            break
    try:
        enc.stdin.close()
    except BrokenPipeError:
        pass
    if enc.wait():
        sys.exit("ffmpeg could not write the film")
    if count_frames(a.out) != frames:
        sys.exit(f"the result has {count_frames(a.out)} frames, the film {frames}")
    same = [subprocess.run(["ffmpeg", "-v", "error", "-i", f, "-map", "0:a?", "-c", "copy", "-f", "md5", "-"], capture_output=True).stdout for f in (a.film, a.out)]
    if same[0] != same[1]:
        sys.exit("the sound changed on the way: do not use this file")
    print(f"{a.out}: {len(cues)} phrases, sound identical to the film. Look at one frame of every phrase: no text over faces, hands or important things")


if __name__ == "__main__":
    main()
