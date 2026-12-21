# Editor

Owns the cut, the lips, the sound, the subtitles, the free repairs and the final check. Works from the shot plan and the real recordings, never from guessed times.

Contents: 1 Order · 2 Cutting · 3 Timing from the voice · 4 Whose voice stays · 5 Lips · 6 Sound · 7 Speed and slow motion · 8 Free repairs · 9 Subtitles · 10 Cover, description, upload · 11 Final check · 12 Traps

The methods of repair are in `repairs.md`.

## 1. Order of work

If the file came from the user, compare it first with what they said about it: `inspect_clip.py` found three shots in a clip described as one. Then:

Transcript and lip times → shot list in a file → picture cut → voices → clip sounds and room → fixes → review at full size → client → upscale (if any) → fixes that must come after it (blur, lettering) → music → subtitles → loudness → final check. Subtitles last, because each earlier change would move them.

Keep the cut as data (`assets/cut-example.json`) and build it with `scripts/build_cut.py`. A cut that exists only as a command history cannot be corrected by one frame.

Name files after the project with a new version for every change: `lost-key_v3.mp4`. Never overwrite a version somebody has seen.

## 2. Cutting

- Snap all cuts and source points to the frame grid. Rounding each shot up by itself made a film drift 0.9 s over 57 shots.
- Cut on the action or in the pause before a line, not inside the first syllable.
- Leave the viewer 0.3–0.5 s after a strong line.
- Neighbouring shots differ in size. If they do not, crop one (up to 1.3–1.35×) or remove it.
- Crop magnifies movement as well as faces. A tight crop of a lively face looks sped up.
- The last frame of a generated clip and the first are the weakest; trim both.
- Do not add a cut, insert or text that was not in the approved plan. Propose it.
- A line may end on a detail (hands, an object, the listener). This hides weak lips and keeps the pace.
- A still picture can be a shot: a letter, a map, a phone, a drawn plate. Give it a slow move with a start and an end (`scripts/still_shot.py`).
- Several shots on one screen suit a chain of attempts, work or waiting. In three bands show the middle one first, then the upper, then the lower, or fill quarters one after another (`scripts/split_screen.py`). Never for lines with visible lips. An idea that has not been tested on an audience yet.
- Whole-film speed-up of 8–9 % with pitch kept was accepted several times (`scripts/finish.py --speed 1.08`, before the subtitles). Keep young or fast speakers at normal speed.

## 3. Timing from the voice

Whisper word times are the base; the edges come from the sound itself. Guessed times from line length put lines up to 2.4 s late and took three rounds of complaints to find.

1. Transcribe the clean voice without music, with word times.
2. Find where each recorded phrase really starts and ends (`scripts/voice_check.py --phrases`).
3. Place the shot so the mouth opens where the phrase starts.
4. Keep one time map for the whole film: place in the clip → place in the cut. When a cut moves or a piece is slowed, voices, effects, subtitles and lettering read the same map. Lists corrected by hand drift apart.

## 4. Whose voice stays

A generated clip already speaks. For the first cut build **a choice per line** and let the owner hear it before the upscale. The other two ways are free as well, so have them ready:

- **A choice per line.** The clip's own voice where word, sound and person are right; our recording where a word is wrong or blurred, or where the second person sounds like the first.
- **Our recordings over everything.** Right voice and words, more work on lips.
- **The clip's own voice**, with only wrong words replaced. Lips fit best.

The same owner may choose differently from film to film, and nobody can guess it from the script, so do not decide it silently.

- Clip voices often sound duller than recordings. Lifting 2.6–7 kHz by 3–4 dB brought them together. Then set all lines to the same loudness and check it by ear, not by the meter alone.
- A minor character's clip voice may sound more like its own person than a shifted copy of the lead.
- Very short lines ("Why?", "Yes.") land on the wrong person more often than long ones. Move the line onto another shot or off screen.
- Where a clip word was removed, a hole of dead silence remains. Fill it with the clip's own room sound from a quiet second nearby.

When replacing a word: use a phrase from pause to pause where possible, match loudness and tone of the neighbours, and prefer places where the mouth is small, turned or hidden. An extra word is removed together with its picture.

## 5. Lips

- Measure, then show. `scripts/sync_check.py` compares the clip's own speech, which the lips follow, with the laid voice, phrase by phrase. Aim for 0–50 ms.
- For clips without speech of their own, look at frames at 12 fps around the start of each line, or measure mouth opening (about 3 % of face height counts as open). Automatic lip detectors fail on drawn faces; use the eye there.
- Fix in this order: move the voice a few frames; shorten a pause; stretch the picture 5–25 %; repeat closed-mouth frames in a pause; start the line on the previous insert and bring the face in later; drop the close-up.
- Correct milliseconds with a wrong rhythm still look wrong. Trust the eye over the number.

## 6. Sound

- Voices close and dry; a quiet bed of the place under them, continuous across cuts. Silence between lines sounds like an error.
- Take the clip's own effects where they are good. They usually beat hand-placed library sounds. Use a clip's sound only when its peak is above about −30 dBFS; below that it is noise.
- Separate speech from the rest with a stem separator, so words can be replaced and the place kept. The cleaned rest may come out about 14 dB quieter; bring it back.
- Unwanted music under a clip: press steady tones down to their neighbours and leave noises alone (`scripts/untone.py`).
- The background a model invents may be almost silent (−41 to −54 dB) or carry music. In both cases take it out and lay one bed of the place under the whole film.
- A voice behind a door or in a crowd: cut the lows below about 120 Hz, lift around 400 Hz, lower everything above 3 kHz by 9 dB, add a short echo.
- Clicks and booms at cuts: fades of 10–20 ms on every sound piece.
- Music: one steady level for the whole film, about 18 dB under the voice, no ducking (`scripts/music_bed.py`). Ducking makes the bed breathe between lines. Start the track so that its own ending falls on the last picture; find that ending by measuring loudness in ten-second steps, since the file is often longer than the music. A track shorter than the film is continued with itself over a crossfade of about 3 s, on the same beat.
- One instrument or motif may come back at the turn and at the end. The turn itself often works best without music.
- Finished level about −14 to −15 LUFS, true peak at or below −1 dBTP.

## 7. Speed and slow motion

- Slow only calm parts, factor 1.05–1.25. Fast pans and things flying past the camera tear or leave ghosts.
- In-between frames smear hands and faces. Look at them at full size. Which tools held, and how to replace a bad frame: `repairs.md`, sections 5 and 6.
- Never slow a shot just to reach a length. Shorten the film.

## 8. Free repairs before paying for a new shot

| Problem | Repair |
|---|---|
| Extra spout, ring, logo, junk letters | Cover with the surface beside it, or take the place from a clean frame (`scripts/repair.py`) |
| Tiny invented writing far away | Soften it (`repair.py`, `blur`) |
| Wrong text on a paper or phone | Track the approved picture into the frames, or use a still with a move |
| Sharp strangers behind | Lens-like blur with a person mask, after upscaling |
| One or two smeared frames | Hold the nearest good frame |
| Wrong hand or side in a shot without faces and text | Mirror the shot. This is for continuity inside your own film, not for disguising a repeated upload |
| Colour of a sleeve or wall jumps | Match it to the neighbouring shot |
| Bad half-second inside a good shot | Cut around it with an insert that is in the plan |
| Clip opens on the reference sheet | Trim or reframe the first 2 s |

Read `repairs.md` before the first repair: what is done before the upscale and what after it, how a patch stays invisible, how brightness survives. State openly what was repaired and what was left.

## 9. Subtitles

- Two to five words at a time, two lines at most, 900 px wide in a 1080 frame.
- Every word turns from white to a warm colour when it is spoken and keeps it until the phrase ends (`scripts/captions.py`). Suit the typeface to the picture: a handwritten one for a drawn film, a plain bold one for live action.
- Take the words from the approved script and the times from the voice. Recognised text contains errors.
- Keep brand names together with a non-breaking space.
- Place them away from mouths and important objects; the height may differ per phrase. At chest height, around y 1340 of 1920, they were rarely in the way. Check one frame of every phrase.
- The first line may stand large on a calm part of the picture (sky, wall, ceiling) from frame 0 for 1.6 to 3 s. It must be the spoken line, not a second text.
- Ask whether subtitles are wanted, and in which language.

## 10. Cover, description, upload

**Cover**

- One face with a feeling or one object, plus two to five words. Text inside y 240–1680 of 1920, because the profile crops to 3:4.
- Put the words on a calm part of the picture, away from eyes, hands and the object.
- Use a frame of the finished, enlarged film (a frame of the small draft becomes soft) and compare it with its neighbours: one of them has open eyes and a still hand. A cover put together from two versions of the film showed a seam.
- `scripts/cover.py` writes the words, makes too long lines smaller and shows what the profile grid will cut off. If the head is cut, move the picture down by 80–150 px.
- About 17 characters fit in one line at a size that can be read on a phone. Pale picture: a light band and dark letters instead of a black outline.
- Use the film's own words. Two covers, one recommended, unless the user asked for one. No sums of money on the cover.

**Description**, two versions, one recommended

1. The first line is a thought that makes sense without the video.
2. One or two lines of intrigue. Do not tell the ending.
3. An honest line: story, picture and voices were made with AI.
4. One question that can be answered in a word.
5. About five exact hashtags. The author of a licensed photo or track, if one is used.

No prices, no promises, no links that were not agreed.

**Upload packet**: video, cover and description side by side, named alike. Remind the user of the platform's AI label when a voice is cloned or the people are generated. After the upload write down the description and hashtags that were really used: the next film must not repeat them.

A new version of a published film needs new pictures **and** new words. A changed file name, music, crop or speed does not make it new, and hidden tricks to look new are out.

## 11. Final check

What you may correct at once, on a copy with a new version number: loudness, size, frame rate, colour marks (`scripts/finish.py`). What is a decision about the cut and needs a word from the user: removing a black gap or a frozen shot, filling a hole in the sound, changing the speed. Name each with its second and offer the repair.

Run `scripts/qa.py`, then watch the whole film once at normal speed, and once as contact sheets with no more than twelve frames each, opened at full size. On a sheet of forty small pictures a third hand is not seen.

- Length: 179 s or less for reels, matching the plan.
- 1080×1920, constant frame rate, H.264 yuv420p, bt709, AAC 48 kHz.
- No black frames, no frozen pictures except planned stills.
- Loudness and peak within section 6.
- First frame: face or object, voice, caption if any.
- One frame before and after every cut: no flash of a wrong shot.
- All words of the script present, once.
- Every shot at full size after upscaling: a torn edge and a guest's sharp face were visible only then.
- When only subtitles or picture changed, the sound must be identical to the approved version.
- The mean brightness equals that of the upscaled original (`repairs.md`, section 7).

Report with numbers, and name what is left.

## 12. Traps

- `trim` in ffmpeg may drop the last frame; end the trim slightly late and cut to an exact frame count.
- Stills in full-range YUV joined to clips in TV range break stream copy and shift colour. Convert and encode once.
- An AAC encoder can lift one loud attack above the limit. Measure the peak in the finished file, not in the mix.
- Repeated encoding darkens and softens the picture. Work from the originals and encode at the end.
- Join audio in one sample-exact track over the whole film, not per shot.
- `ffmpeg` inside a shell loop swallows the loop's input; add `-nostdin`.
- In zsh `$name:a` is a modifier; write `${name}`.
- Many ffmpeg builds have no `drawtext`. The caption script draws with Pillow instead.
- Speech recognition hangs or invents words on music. Give it the clean voice.
- Render bundles can copy a large media folder every time. Watch the disk.
