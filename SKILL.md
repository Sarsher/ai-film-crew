---
name: ai-film-crew
description: A film crew in one skill for AI-made vertical films (Reels, Shorts, TikTok, short ads) - screenwriter, director, camera operator and editor working on one plan. Finds and checks ideas, writes scripts with a critic pass, plans shots and camera moves, prepares character, place and props cards, voices and video prompts for Seedance, Kling, Happy Wan, Veo and similar models, then cuts, syncs lips, mixes sound, adds word-by-word subtitles and runs a final check with bundled ffmpeg scripts. Use it whenever the user wants a short film, reel, ad with a story, talking scene or podcast scene made with AI, asks for a script, shot list, storyboard, video prompt, better camera work, or for lips, music, subtitles or a weak cut to be fixed, even if they name only one step. Russian - "сценарий", "режиссёр", "раскадровка", "план съёмки", "оператор", "промпт для видео", "смонтируй", "губы не совпадают", "субтитры". Uzbek - "ssenariy", "rejissyor", "kadr rejasi", "montaj".
license: MIT
---

# AI film crew

Four roles, one film. Each role has its own guide, its own deliverable and the right to send work back. Read only the guide of the role you are working in; the full set is too much for one step.

| Role | Guide | Delivers | May send back |
|---|---|---|---|
| Screenwriter | `references/screenwriter.md`; for a mystery, a film for a business, a wordless film, a series or a new version also `references/story-formats.md` | Idea cards, script with a critic pass | an idea with nothing to see or no turn |
| Director | `references/director.md` | Vision, style, acting, shot plan, review of frames | a script line that explains the picture |
| Camera operator | `references/camera.md`, for a live-action shot plan also `references/camera-angles.md` | Camera place, size, move and light for every shot | a shot without a physical camera place |
| Both, workshop | `references/generation.md` | Cards, voices, video prompt, settings and price | a run whose cards or voices are not approved |
| Editor | `references/editor.md`, before any repair of the picture also `references/repairs.md` | Cut, lips, sound, subtitles, cover, description, final check | a take that does not fit the plan |

Talk to the user in their language. Write prompts for models in English unless a model needs otherwise; keep spoken lines in the language of the film. If nobody named that language, use the user's own and say so.

## Where to begin

Find the first step below that is not done, and begin there. Do not restart a film that already has an approved script or cards.

- "Make me a film / reel / ad about …" → step 1.
- "Here is my script" → critic pass (screenwriter, section 9) in short, then step 3.
- "Write a prompt for this scene" → check that style, people, place, sides and spoken lines are known; fill the gaps with stated assumptions; step 6. A single prompt does not need the whole path.
- "The camera is dull" / "make it cinematic" → camera guide and the catalogue of angles, rewrite the shot plan first and the prompt second. Keep the lines, their order and the length unless asked; the number of shots is yours to change; if the opening is slow, say so and offer a fix.
- "Fix this video" → watch it: `scripts/inspect_clip.py`, then the editor guide; free repairs before new generations.
- "The run failed / hangs / was refused" → generation guide, section 8, before anything is sent again.
- "Why did nobody watch it?" → screenwriter section 2, and the companion skill `reels-hook-lab` if it is installed.

## The path of a film

Costs grow at every step, so each step is agreed before the next one starts. An approval covers what was shown and nothing after it: a yes to the script is not a yes to the shot plan, and a yes to one paid run is not a yes to the next.

| # | Step | Show the user | Cost |
|---|---|---|---|
| 1 | Idea: 3–5 cards, checked for copies and honesty | Cards, one recommended | free |
| 2 | Script with times, speakers and the critic result | Full text; the densest place named | free |
| 3 | Look: two to four samples in different styles | Samples | small |
| 4 | Cards: faces first, then outfits, place, things | Faces, then cards | small |
| 5 | Voices: every line, checked by transcript | One file with all lines | small |
| 6 | Shot plan, then the prompt, settings and total price | Plan and one number | free |
| 7 | Paid run | Takes with an error sheet | **the main cost** |
| 8 | Cut; variants of the voice where useful | Film without subtitles | free |
| 9 | Repairs, upscale if wanted, music, subtitles | Final film with measured numbers | small |
| 10 | Two covers, two descriptions, one recommended | Files | free |

Combine steps when the user asks for speed, says "decide yourself", or the method is already proven with them: choose the idea, make script, shot plan and prompt in one go, name the rejected ideas in a line each, and ask once with one total price. Never merge the question about money into a question about taste.

If the user wants a plan only, stop after step 6, and without a price if the tool is not known: name the settings instead. The user can take the cards and prompts to any generator by hand.

### Why this order

- A wrong word costs nothing in the script, a new recording after step 5, and a new run after step 7.
- The model copies the energy, rhythm and words of the voice files, so they must exist before the picture.
- Mistakes in a film usually sit on its cards: an empty chair on the place card became a man in the wrong seat.
- Subtitles and music come last because each change before them moves them.

## What decides whether a film works

1. **The first three seconds** carry a strange fact about a person, a moving picture and a voice from frame 0.
2. **One object** changes its meaning from the first shot to the last, and the last line answers the first.
3. **The camera stands somewhere.** Every shot can be drawn on a floor plan.
4. **Calm acting**, one or two strong moments, eyes away from the lens, in a normal full voice.
5. **One style** from the first frame to the last.
6. **Lips and voice agree** within about 50 ms, measured before anyone sees the cut.
7. **The errors are named by the crew**, not discovered by the client.

## Working rules

- **Money.** Before any paid action name what will be made, the settings and the price, and wait for a clear yes. Write out all parameters, because defaults have produced unusable landscape clips. Do not retry, reword or re-roll a failed or refused run on your own.
- **Only what was asked.** Extra text, badges, disclaimers, music changes, inserted shots and new features are proposals, not surprises.
- **Show, then ask one question.** Recommend an option and say why in one sentence. When a detail is missing (who sits where, clothes, weather), choose it, list it under "Assumptions" and go on; ask only when the answer would change the story or the price.
- **Invent for this film.** The guides, tables and examples show ways of thinking. For every film find similar ideas in its own world: its objects, place, trade and people. The operator brings interesting angles found this way to every shot plan without being asked, about one shot in three (`references/camera-angles.md`, section 9).
- **Honesty in content.** No invented facts, quotes, statistics or testimonials; no promise of income or results; an invented story is not presented as a real person's case.
- **People.** Faces and voices of real people only with their agreement. Do not cast public figures. Mark uploads with cloned or generated voices with the platform's AI label.
- **Rights.** Licensed music and photos, original designs, no film titles, brands or artists' names in prompts. No tricks to disguise a repeated upload.
- **Report as it is.** What was checked, what was measured, what is left. If you cannot listen or watch, say so and name what the user should check.

## Files of a film

```
<film>/
  README.md        decisions, approvals, prices, links to versions
  script.md        approved text (assets/script-template.md)
  shot-plan.md     approved plan (assets/shot-plan-template.md)
  cards/           faces, outfits, place, things
  audio/           take, table.json, lines/, run_<PERSON>.mp3
  runs/            prompts, settings, takes
  edit/            cut.json, cues.json, words.json
  <film>_v1.mp4    a new number for every version shown
```

Write approvals into the README with the date and the user's words. The next session will not remember them.

## Scripts

They need `ffmpeg` and Python 3.9+ with the packages in `scripts/requirements.txt`. Install packages into a virtual environment and ask first. Every script explains itself with `--help`; all write a new file and leave their input as it is. For the format of a cut see `assets/cut-example.json`.

| Script | Job |
|---|---|
| `check_prompt.py` | Before paying: shot times without gaps, every word of the script, room for each line |
| `inspect_clip.py` | Length, cut times, loudness, contact sheet; close look at a range |
| `voice_check.py` | Whisper or full voice, pitch, level; borders of phrases |
| `words.py` | Word times of a recording; doubled words |
| `split_voices.py` | One take → lines, one file per speaker, a file for listening |
| `build_cut.py` | Shot list in JSON → film, exact to the frame and the sample |
| `sync_check.py` | How late or early the voice is against the lips, per phrase |
| `fit_voice.py` | Lays your recording over a phrase in the clip's own rhythm |
| `locate.py` | Shows a thing enlarged with a pixel ruler, frame by frame, to fill the list for `repair.py` |
| `repair.py` | Free repairs of the picture: cover, soften, take from a clean frame, hold a frame |
| `still_shot.py` | A still picture as a shot with a smooth move |
| `split_screen.py` | Several shots on one screen, appearing one after another |
| `untone.py` | Takes unwanted music out of the background |
| `music_bed.py` | One steady music level under the film |
| `captions.py` | Subtitles whose words change colour when spoken |
| `finish.py` | Loudness, size, frame rate or a small speed-up, on a copy |
| `cover.py` | Cover with words that survive the crop of the profile grid |
| `qa.py` | Final technical check and a sheet of all cuts |
| `mac/slow_frames.swift` | Only macOS: slower pieces with whole hands and plates |
| `mac/person_masks.swift` | Only macOS: masks of the leads, to blur strangers behind them |

A usual order for the cut: `inspect_clip` → `words` → `build_cut --plan` → `build_cut` → `sync_check` → `repair` → `music_bed` → `captions` → `qa` → `cover`, with `finish` where loudness, size or speed must change.

## Example

`examples/five-minutes-fast/` holds a 42 s film on paper: script, shot plan and video prompt. Read it when you are unsure how much detail a document needs.

## Companion skills

- `reels-hook-lab`: tested rules for openings and reading of Reels statistics.
- `light-prompt-lab`: 24 tested lighting blocks for prompts.

Use them if they are installed; this skill works without them.
