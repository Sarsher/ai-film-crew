"""ffmpeg helpers shared by the scripts in this folder."""
import json
import re
import subprocess
import sys
from fractions import Fraction


# At the end of a filter chain. The encoder's own -color_* options are overruled by unmarked frames in ffmpeg 8, so the frames are marked too.
MARKS = "setparams=range=tv:color_primaries=bt709:color_trc=bt709:colorspace=bt709"
COLOUR = ["-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-color_range", "tv"]


def ffmpeg(*args):
    """Run ffmpeg quietly, overwrite outputs, stop with its message on an error."""
    r = subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", *map(str, args)], capture_output=True, text=True)
    if r.returncode:
        sys.exit(f"ffmpeg failed: {r.stderr.strip()[-1500:]}")


def ffmpeg_log(*args):
    """Run ffmpeg for its log (measuring filters) and return the log."""
    return subprocess.run(["ffmpeg", "-nostdin", "-hide_banner", *map(str, args)], capture_output=True, text=True).stderr


def probe(path):
    r = subprocess.run(["ffprobe", "-v", "error", "-show_format", "-show_streams", "-of", "json", str(path)],
                       capture_output=True, text=True)
    if r.returncode:
        sys.exit(f"cannot read {path}: {r.stderr.strip()}")
    d = json.loads(r.stdout)
    v = next((s for s in d["streams"] if s["codec_type"] == "video" and not s.get("disposition", {}).get("attached_pic")), None)
    a = next((s for s in d["streams"] if s["codec_type"] == "audio"), None)
    out = {"duration": float(d["format"].get("duration", 0)), "video": v, "audio": a}
    if v:
        out["fps"] = Fraction(v["r_frame_rate"])
        out["size"] = (int(v["width"]), int(v["height"]))
    return out


def count_frames(path):
    r = subprocess.run(["ffprobe", "-v", "error", "-count_packets", "-select_streams", "v:0", "-show_entries",
                        "stream=nb_read_packets", "-of", "csv=p=0", str(path)], capture_output=True, text=True)
    return int(r.stdout.strip().strip(","))


def loudness(path):
    """Integrated loudness (LUFS) and true peak (dBTP). Short files are padded so that the meter has enough to read."""
    log = ffmpeg_log("-i", path, "-vn", "-af", "apad=pad_dur=1,ebur128=peak=true:framelog=quiet", "-f", "null", "-")
    i, p = re.findall(r"I:\s+(-?[\d.]+|-inf) LUFS", log), re.findall(r"Peak:\s+(-?[\d.]+|-inf) dBFS", log)
    if not i:
        return float("-inf"), float("-inf")
    return float(i[-1]), float(p[-1]) if p else float("-inf")


def load_audio(path, rate=48000, channels=1, start=None, end=None, filters=None):
    """Samples as a float array: (n,) for mono, (n, channels) otherwise."""
    import numpy as np
    cmd = ["ffmpeg", "-nostdin", "-v", "error"]
    if start is not None:
        cmd += ["-ss", str(start)]
    if end is not None:
        cmd += ["-t", str(end - (start or 0))]
    cmd += ["-i", str(path), "-vn"] + (["-af", filters] if filters else [])
    cmd += ["-ac", str(channels), "-ar", str(rate), "-f", "f32le", "-"]
    r = subprocess.run(cmd, capture_output=True)
    if r.returncode:
        sys.exit(f"cannot read the sound of {path}: {r.stderr.decode().strip()}")
    x = np.frombuffer(r.stdout, np.float32).astype(np.float64)
    return x if channels == 1 else x.reshape(-1, channels)


def save_audio(path, x, rate=48000):
    """Write float samples as 24-bit wav."""
    import numpy as np
    x = np.asarray(x, np.float32)
    ch = 1 if x.ndim == 1 else x.shape[1]
    r = subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(rate), "-ac", str(ch), "-i", "-",
                        "-c:a", "pcm_s24le", str(path)], input=x.tobytes(), capture_output=True)
    if r.returncode:
        sys.exit(f"cannot write {path}: {r.stderr.decode().strip()}")


def db(x):
    return 10 ** (x / 20)


def window(text):
    """'1.5-3.2' -> (1.5, 3.2)"""
    m = re.fullmatch(r"\s*([\d.]+)\s*-\s*([\d.]+)\s*", text)
    if not m or float(m[2]) <= float(m[1]):
        raise ValueError(f"expected start-end in seconds, got {text!r}")
    return float(m[1]), float(m[2])
