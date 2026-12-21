#!/usr/bin/env python3
"""Check a many-shot video prompt before paying: times without gaps, every line of the script once and in order, room for each line.

  python check_prompt.py prompt.txt [--script script.md] [--length 43] [--rate 2.4] [--say "nova ey ay=nova ai"]

prompt    a line per shot: Shot 3 [4.5-6.5 s]: ... "spoken words" ...   (also «...» and curly quotes; an "Opening [0.0-1.0 s]:" line may come first)
--script  the approved script: a table with a column "Line", or plain text with the lines in quotes; every difference is listed
--length  seconds you will ask the generator for
--rate    words per second of this language and voice, for the check that a line fits its shot
--say     spelling used only for the voice = the spelling of the script; may be given several times
Lettering in quotes after "reads", "sign" or "title" is not counted as speech.
REPAIR = must be corrected, ends with an error code. LOOK = your decision, for example a tight line. It cannot judge the picture, only the arithmetic and the words."""
import argparse
import re
import sys
import unicodedata
from difflib import SequenceMatcher

QUOTED = re.compile(r'"([^"]+)"|«([^»]+)»|“([^”]+)”')
SIGN = re.compile(r"\b(reads?|reading|sign|letters|lettering|title|inscription|written|named|called)\b[\s:,]*$", re.I)      # quoted, but nobody says it
SHOT = re.compile(r"^\s*(?:[-*]\s*)?(Shot\s+(\d+)|Opening)\s*[\[(]\s*([\d.]+)\s*[-–—]\s*([\d.]+)\s*s?\s*[\])]\s*:?(.*)$", re.I | re.M)


def words(text, swaps=()):
    t = unicodedata.normalize("NFKC", text).lower().replace("ё", "е")
    t = re.sub(r"\[[^\]]*\]", " ", t)                               # emotion tags
    t = " ".join(re.sub(r"[ʻʼ’‘`´']", "'", t).replace("-", " ").split())
    t = " ".join(re.findall(r"[^\W_]+(?:'[^\W_]+)*'?", t))
    for a, b in swaps:
        t = re.sub(rf"\b{re.escape(a)}\b", b, t)
    return t.split()


def script_lines(path):
    """Cells of the column 'Line' from the first table that has one."""
    col, out = None, []
    for row in open(path, encoding="utf-8"):
        if not row.lstrip().startswith("|"):
            if out:
                break
            col = None
            continue
        cells = [c.strip().replace("**", "") for c in row.strip().strip("|").split("|")]
        if col is None:
            names = [c.lower() for c in cells]
            col = next((i for i, n in enumerate(names) if n in ("line", "реплика", "replika", "line (words)")), None)
            continue
        if col < len(cells) and cells[col] and not set(cells[col]) <= set("-: "):
            out.append(cells[col])
    return out or ["".join(g or "" for g in q) for q in QUOTED.findall(open(path, encoding="utf-8").read())]


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("prompt")
    p.add_argument("--script")
    p.add_argument("--length", type=float)
    p.add_argument("--rate", type=float, default=2.4)
    p.add_argument("--say", action="append", default=[])
    a = p.parse_args()
    if any("=" not in s for s in a.say):
        p.error('--say needs "voice spelling=script spelling"')
    text = open(a.prompt, encoding="utf-8").read()
    swaps = [(" ".join(words(x)), " ".join(words(y))) for x, y in (s.split("=", 1) for s in a.say)]
    shots = [(m[1], int(m[2]) if m[2] else 0, float(m[3]), float(m[4]), m[5]) for m in SHOT.finditer(text)]
    if not shots:
        sys.exit("no shots found: each needs its own line, for example  Shot 3 [4.5-6.5 s]: ...")
    bad, look, said = [], [], []
    if shots[0][2] != 0:
        bad.append(f"the first shot begins at {shots[0][2]} s, not at 0")
    for x, y in zip(shots, shots[1:]):
        if abs(x[3] - y[2]) > 0.001:
            bad.append(f"{x[0]} ends at {x[3]}, {y[0]} begins at {y[2]}")
    numbers = [n for _, n, *_ in shots if n]
    if numbers != list(range(1, len(numbers) + 1)):
        bad.append(f"shot numbers are not 1, 2, 3 …: {numbers}")
    if a.length and abs(shots[-1][3] - a.length) > 0.001:
        bad.append(f"the last shot ends at {shots[-1][3]} s, the run is {a.length} s long")
    for name, n, t0, t1, body in shots:
        if t1 - t0 < 0.7:
            look.append(f"{name}: only {t1 - t0:.1f} s, short shots are often dropped")
        if body.count('"') % 2:
            bad.append(f"{name}: a quotation mark is not closed; give every shot its own pair")
        w = [k for q in QUOTED.finditer(body) if not SIGN.search(body[:q.start()]) for k in words("".join(g or "" for g in q.groups()), swaps)]
        said += w
        need = len(w) / a.rate
        if w and need > t1 - t0 + 0.05:
            look.append(f"{name}: {len(w)} words need about {need:.1f} s, the shot has {t1 - t0:.1f} s")
        if n and not re.search(r"no (background )?music", body, re.I):
            look.append(f"{name}: no ban on background music")
    if a.script:
        want = [k for l in script_lines(a.script) for k in words(l, swaps)]
        if not want:
            bad.append(f"no column 'Line' and no quoted lines found in {a.script}")
        for tag, i, j, x, y in SequenceMatcher(None, want, said, autojunk=False).get_opcodes() if want else []:
            if tag != "equal":
                bad.append(f"after «{' '.join(want[max(0, i - 4):i]) or 'the beginning'}»: script «{' '.join(want[i:j]) or 'nothing'}», prompt «{' '.join(said[x:y]) or 'nothing'}»")
    print(f"{len(numbers)} shots, {shots[-1][3]:.1f} s, {len(said)} spoken words, {len(text)} characters")
    print("lengths:", " ".join(f"{y - x:.1f}" for _, _, x, y, _ in shots))
    for t in look:
        print("LOOK  ", t)
    for t in bad:
        print("REPAIR", t)
    if bad:
        sys.exit(1)
    print("times" + (" and words" if a.script else "") + " agree" + ("" if a.script else "; give --script to compare the words"))


if __name__ == "__main__":
    main()
