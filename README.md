# AI Film Crew

A Claude skill that works like a small film crew: screenwriter, director, camera operator and editor on one plan. It takes a vertical film (Reels, Shorts, TikTok, a story ad) from an idea to a checked file, with the money spent only after the words, voices and pictures are agreed.

[Русская версия](README.ru.md)

By [@sarvar.rasulev](https://www.instagram.com/sarvar.rasulev/). Companion skills: [reels-hook-lab](https://github.com/Sarsher/reels-hook-lab) for openings and statistics, [light-prompt-lab](https://github.com/Sarsher/light-prompt-lab) for lighting.

```mermaid
flowchart LR
  A[Idea] --> B[Script + critic] --> C[Look + cards] --> D[Voices] --> E[Shot plan + prompt + price]
  E -->|your yes| F[Paid run] --> G[Cut + lips] --> H[Sound + subtitles] --> I[Final check]
```

## Why

AI video goes wrong in repeatable ways: the camera stands nowhere, faces drift, people shout instead of talking, lips miss the voice by a quarter of a second, and the budget goes into re-rolls. Most of it is decided before the generation. The skill holds the order of work, the checks and the repairs that came out of making these films, with the reason for each rule.

## What is inside

| File | What it holds |
|---|---|
| `SKILL.md` | The path of a film, who does what, working rules |
| `references/screenwriter.md` | Ideas, first line, structures from 7 s to 3 min, dialogue, critic checklist |
| `references/story-formats.md` | Mystery, films for a business, wordless films, endings, series and new versions |
| `references/director.md` | Vision, style, acting, staging, shot plan, review of frames |
| `references/camera.md` | Real and unexpected camera places, moves, lens, light, vertical frame |
| `references/camera-angles.md` | About thirty unusual angles with prompt sentences and their real results, and a method to invent similar ones for each new film |
| `references/generation.md` | Character, place and props cards, voices, video prompt, settings and price, failed and refused runs, model notes |
| `references/editor.md` | Cut, lips, sound, subtitles, cover and description, final check |
| `references/repairs.md` | Free repairs of the picture: removing things, signs, strangers out of focus, slower pieces, brightness |
| `assets/` | Templates for the script, shot plan, video prompt, cut and subtitles |
| `examples/five-minutes-fast/` | A 42 s film on paper: script, 19 shots, full prompt |
| `scripts/` | Eighteen command-line tools and two small ones for macOS |

## Scripts

| Script | Job |
|---|---|
| `check_prompt.py` | A video prompt before paying: times, words of the script, room for each line |
| `inspect_clip.py` | Length, cut times, loudness, contact sheet |
| `voice_check.py` | Whisper or full voice, pitch, borders of phrases |
| `words.py` | Word times, doubled words |
| `split_voices.py` | One take into lines and one file per speaker |
| `build_cut.py` | Shot list in JSON into a film, exact to the frame |
| `sync_check.py` | Voice against lips, per phrase, in milliseconds |
| `fit_voice.py` | Your recording laid over a phrase in the clip's rhythm |
| `locate.py` | Where a thing is in each frame, with a pixel ruler |
| `repair.py` | Free repairs of the picture over a range of frames |
| `still_shot.py` | A still picture as a moving shot |
| `split_screen.py` | Several shots on one screen |
| `untone.py` | Unwanted music out of the background |
| `music_bed.py` | One steady music level under the film |
| `captions.py` | Subtitles whose words change colour when spoken |
| `finish.py` | Loudness, size, frame rate or a small speed-up, on a copy |
| `cover.py` | Cover whose words survive the crop of the profile grid |
| `qa.py` | Final technical check and a sheet of all cuts |
| `mac/slow_frames.swift`, `mac/person_masks.swift` | Slow motion without torn hands; masks of people. Need a Mac with macOS 15.4 or newer and Xcode's command-line tools |

They need `ffmpeg` and Python 3.9 or newer:

```bash
python3 -m venv .venv && .venv/bin/pip install -r scripts/requirements.txt
```

The guides work without the scripts.

## Install

For all your projects:

```bash
git clone https://github.com/Sarsher/ai-film-crew.git ~/.claude/skills/ai-film-crew
```

Then ask Claude in plain words:

- "Make a 40-second story ad for my bakery, no filming, only the plan and prompts."
- "Here is my script. Turn it into a shot plan with a better camera."
- "The lips do not match the voice in this clip, fix it."

## Limits

- The rules come from one creator's films, mostly Uzbek and Russian, vertical, 15 s to 3 min. Several rest on one or two films; the guides say so where it matters.
- The skill has no generator of its own. It writes for the video, image and voice tools you use, and Claude can run them only if you have connected them. It asks before anything paid.
- Notes about models and prices age quickly. Check them before a large run.
- Scripts were tested on macOS with ffmpeg 8, word times with openai-whisper. Linux should work the same way; Windows and faster-whisper are untested.
- `evals/` holds four trial tasks with their pass criteria. The skill was tried once on each, with plans and test clips only; no video was generated for these trials.
- `qa.py` measures the file. It does not see a sixth finger, so watch the film.

## People and rights

Use faces and voices only with their owners' agreement, music with a licence, and the platform's AI label for cloned or generated voices.

## Contributing

Reports from other models and languages are welcome as issues, especially when they contradict a rule: what was asked, what came out, model and date.

## License

MIT. See `LICENSE`. Sources: `CREDITS.md`.
