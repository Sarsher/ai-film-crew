# Editor

Owns the cut, the lips, the sound, the subtitles, the free repairs and the final check. Works from the shot plan and the real recordings, never from guessed times.

Contents: 1 Order · 2 Cutting · 3 Timing from the voice · 4 Whose voice stays · 5 Lips · 6 Sound · 7 Speed and slow motion · 8 Free repairs · 9 Subtitles · 10 Cover and text · 11 Final check · 12 Traps

## 1. Order of work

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
- Whole-film speed-up of 8–9 % with pitch kept was accepted several times (`scripts/finish.py --speed 1.08`, before the subtitles). Keep young or fast speakers at normal speed.

## 3. Timing from the voice

Whisper word times are the base; the edges come from the sound itself. Guessed times from line length put lines up to 2.4 s late and took three rounds of complaints to find.

1. Transcribe the clean voice without music, with word times.
2. Find where each recorded phrase really starts and ends (`scripts/voice_check.py --phrases`).
3. Place the shot so the mouth opens where the phrase starts.

## 4. Whose voice stays

A generated clip already speaks. There are three ways, and people chose differently each time, so build the free variants and let them listen:

- **The clip's own voice**, with only wrong words replaced. Lips fit best. Default when the clip's voice is close to the person.
- **Our recordings over everything.** Right voice and words, more work on lips.
- **A choice per line.** Often the best result: important lines and wide shots from the recordings, close-ups from the clip.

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
- Clicks and booms at cuts: fades of 10–20 ms on every sound piece.
- Music: one steady level for the whole film, about 18 dB under the voice, no ducking (`scripts/music_bed.py`). Ducking makes the bed breathe between lines. Start the track so that its own ending falls on the last picture.
- One instrument or motif may come back at the turn and at the end. The turn itself often works best without music.
- Finished level about −14 to −15 LUFS, true peak at or below −1 dBTP.

## 7. Speed and slow motion

- Slow only calm parts, factor 1.05–1.25. Fast pans and things flying past the camera tear or leave ghosts.
- Generated in-between frames smear hands and faces. Look at them at full size; replace bad ones with the nearest real frame. A neural frame-rate converter keeps edges better than optical flow.
- Never slow a shot just to reach a length. Shorten the film.

## 8. Free repairs before paying for a new shot

| Problem | Repair |
|---|---|
| Extra spout, ring, logo, junk letters | Paint out over the range of frames, patch taken beyond the shadow |
| Wrong text on a paper or phone | Track the approved picture into the frames |
| Sharp strangers behind | Lens-like blur with a person mask, after upscaling |
| Wrong hand or side in a shot without faces and text | Mirror the shot. This is for continuity inside your own film, not for disguising a repeated upload |
| Colour of a sleeve or wall jumps | Match it to the neighbouring shot |
| Bad half-second inside a good shot | Cut around it with an insert that is in the plan |
| Clip opens on the reference sheet | Trim or reframe the first 2 s |

State openly what was repaired and what was left.

## 9. Subtitles

- Two to five words at a time, two lines at most, 900 px wide in a 1080 frame.
- Every word turns from white to a warm colour when it is spoken and keeps it until the phrase ends (`scripts/captions.py`). Suit the typeface to the picture: a handwritten one for a drawn film, a plain bold one for live action.
- Take the words from the approved script and the times from the voice. Recognised text contains errors.
- Keep brand names together with a non-breaking space.
- Place them away from mouths and important objects; the height may differ per phrase. Check one frame of every phrase.
- Ask whether subtitles are wanted, and in which language.

## 10. Cover and text

- One face with a feeling or one object, plus two to five words. Text inside y 240–1680 of 1920, because the profile crops to 3:4.
- Two covers and two descriptions, one recommended. No sums of money on the cover.
- The description opens with a thought that makes sense without the video. Hashtags few and exact.
- A new version of a published film needs new pictures **and** new words. A changed file name, music, crop or speed does not make it new, and hidden tricks to look new are out.

## 11. Final check

What you may correct at once, on a copy with a new version number: loudness, size, frame rate, colour marks (`scripts/finish.py`). What is a decision about the cut and needs a word from the user: removing a black gap or a frozen shot, filling a hole in the sound, changing the speed. Name each with its second and offer the repair.

Run `scripts/qa.py` and then watch the whole film once at normal speed and once by frames.

- Length: 179 s or less for reels, matching the plan.
- 1080×1920, constant frame rate, H.264 yuv420p, bt709, AAC 48 kHz.
- No black frames, no frozen pictures except planned stills.
- Loudness and peak within section 6.
- First frame: face or object, voice, caption if any.
- One frame before and after every cut: no flash of a wrong shot.
- All words of the script present, once.
- Every shot at full size after upscaling: a torn edge and a guest's sharp face were visible only then.
- When only subtitles or picture changed, the sound must be identical to the approved version.

Report with numbers, and name what is left.

## 12. Traps

- `trim` in ffmpeg may drop the last frame; end the trim slightly late and cut to an exact frame count.
- Stills in full-range YUV joined to clips in TV range break stream copy and shift colour. Convert and encode once.
- Repeated encoding darkens and softens the picture. Work from the originals and encode at the end.
- Join audio in one sample-exact track over the whole film, not per shot.
- `ffmpeg` inside a shell loop swallows the loop's input; add `-nostdin`.
- In zsh `$name:a` is a modifier; write `${name}`.
- Many ffmpeg builds have no `drawtext`. The caption script draws with Pillow instead.
- Speech recognition hangs or invents words on music. Give it the clean voice.
- Render bundles can copy a large media folder every time. Watch the disk.
