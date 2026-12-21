#!/usr/bin/env python3
"""Several shots on one screen: bands or quarters that appear one after another. For a chain of attempts, work, waiting; not for lines with visible lips.

  python split_screen.py bands.json shot.mp4

{"size": [1080, 1920], "fps": 24, "seconds": 3.2, "layout": "bands", "gap": 8,
 "panels": [{"src": "a.mp4", "in": 1.0, "at": 0.0, "place": 2}, {"src": "b.mp4", "in": 0.4, "at": 0.5, "place": 1},
            {"src": "c.png", "at": 1.0, "place": 3, "zoom": 1.2, "centre": [0.5, 0.35]}]}

layout  bands (three, one above another), halves (two), quarters (four: 1 2 above, 3 4 below)
at      second at which the panel appears; a good order for bands is the middle one first, then above, then below
zoom, centre  which part of the source fills the panel. The result has no sound: lay it in the cut."""
import argparse
import json

from _media import COLOUR, MARKS, ffmpeg, probe

LAYOUT = {"halves": [(0, 0, 1, .5), (0, .5, 1, .5)], "bands": [(0, i / 3, 1, 1 / 3) for i in range(3)],
          "quarters": [(0, 0, .5, .5), (.5, 0, .5, .5), (0, .5, .5, .5), (.5, .5, .5, .5)]}


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("config")
    p.add_argument("out")
    a = p.parse_args()
    c = json.load(open(a.config, encoding="utf-8"))
    (W, H), fps, sec, gap = c.get("size", [1080, 1920]), c.get("fps", 24), c["seconds"], c.get("gap", 8)
    args, graph, last = [], [f"color=black:s={W}x{H}:r={fps}:d={sec}[v0]"], "v0"
    for i, q in enumerate(c["panels"]):
        fx, fy, fw, fh = LAYOUT[c.get("layout", "bands")][q["place"] - 1]
        x, y, w, h = (round(n / 2) * 2 for n in (fx * W + (gap / 2 if fx else 0), fy * H + (gap / 2 if fy else 0), fw * W - (gap / 2 if fw < 1 else 0), fh * H - gap * .75))
        w, h, at, still = min(w, W - x), min(h, H - y), q.get("at", 0), str(q["src"]).lower().endswith((".png", ".jpg", ".jpeg", ".webp"))
        m = probe(q["src"])
        if not still and m["duration"] < q.get("in", 0) + sec - at - .05:
            print(f"LOOK  {q['src']} ends before the panel does; its last frame stays")
        args += (["-loop", 1, "-framerate", fps, "-t", sec] if still else ["-ss", q.get("in", 0), "-t", sec]) + ["-i", q["src"]]
        z, (cx, cy) = q.get("zoom", 1), q.get("centre", [.5, .5])
        graph.append(f"[{i}:v]fps={fps},scale={round(w * z / 2) * 2}:{round(h * z / 2) * 2}:force_original_aspect_ratio=increase:flags=lanczos,"
                     f"crop={w}:{h}:'min(max(iw*{cx}-{w}/2,0),iw-{w})':'min(max(ih*{cy}-{h}/2,0),ih-{h})',setsar=1,setpts=PTS-STARTPTS+{at}/TB,format=yuv420p[p{i}]")
        graph.append(f"[{last}][p{i}]overlay={x}:{y}:enable='gte(t,{at})':eof_action=repeat[v{i + 1}]")
        last = f"v{i + 1}"
    graph.append(f"[{last}]{MARKS}[done]")
    ffmpeg(*args, "-filter_complex", ";".join(graph), "-map", "[done]", "-t", sec, "-c:v", "libx264", "-crf", 14, "-preset", "medium", "-pix_fmt", "yuv420p",
           *COLOUR, "-movflags", "+faststart", a.out)
    print(f"{a.out}: {probe(a.out)['duration']:.2f} s, {len(c['panels'])} panels, no sound")


if __name__ == "__main__":
    main()
