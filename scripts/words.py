#!/usr/bin/env python3
"""Word times of a recording: [{"w": "hello", "a": 0.42, "b": 0.80}, ...]

  python words.py voice.wav words.json --language uz [--model medium]

Give it clean speech without music: speech recognition invents words on music or hangs. Needs faster-whisper or openai-whisper;
the model is downloaded on the first run. Compare the printed text with the script: doubled first words and missing words show here.
It does not notice accents, and it writes numbers as digits, so listen to those yourself."""
import argparse
import json
import sys
from pathlib import Path


def recognise(path, language, model):
    try:
        from faster_whisper import WhisperModel
        parts, _ = WhisperModel(model, compute_type="int8").transcribe(path, language=language, word_timestamps=True, condition_on_previous_text=False)
        return [(w.word, w.start, w.end) for s in parts for w in s.words]
    except ImportError:
        pass
    try:
        import whisper
    except ImportError:
        sys.exit("install faster-whisper or openai-whisper")
    r = whisper.load_model(model).transcribe(path, language=language, word_timestamps=True, condition_on_previous_text=False, fp16=False)
    return [(w["word"], w["start"], w["end"]) for s in r["segments"] for w in s["words"]]


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("sound")
    p.add_argument("out")
    p.add_argument("--language")
    p.add_argument("--model", default="medium")
    a = p.parse_args()
    words = [{"w": w.strip(), "a": round(float(s), 3), "b": round(float(e), 3)} for w, s, e in recognise(a.sound, a.language, a.model) if w.strip()]
    Path(a.out).write_text(json.dumps(words, ensure_ascii=False, indent=0), encoding="utf-8")
    print(" ".join(w["w"] for w in words))
    for x, y in zip(words, words[1:]):
        if x["w"].lower().strip(".,!?…") == y["w"].lower().strip(".,!?…"):
            print(f"doubled? «{x['w']}» at {x['a']:.2f} s")
    print(f"{len(words)} words -> {a.out}")


if __name__ == "__main__":
    main()
