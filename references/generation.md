# Generation: cards, voices, video runs

The shared workshop of the director and the operator. Everything here serves one aim: a paid run that passes the first time, because all the decisions were made before it on things that cost little or nothing.

Contents: 1 Principles · 2 Cards · 3 Voices · 4 Choosing the kind of run · 5 The video prompt · 6 Settings and price · 7 After a run · 8 Model notes · 9 People, consent, rights

## 1. Principles

- **Mistakes in the film are mistakes on the cards.** Empty chairs on the place card gave a film with people in the wrong seats; a props card without bowls gave bowls with handles. Fix the card, not the prompt.
- **Cheap before expensive.** Words → voices → cards → one paid run → free cut → upscale.
- **Show how things look, not how a shot is framed.** With staged stills for each shot the framing freezes and the camera hardly moves. With cards the model composes the shot and the camera is free.
- **Generate each clip once.** Do not re-roll, reword or retry a failed or refused run without asking. Report it and offer the free alternatives first.

## 2. Cards

Make all cards in the film's approved style, on a plain background, without text.

### Character card

Exactly three parts: one large close face, the outfit from the front, the outfit from the back, both outfits cropped at the neck. No profile, no head on the full figures: every extra face differs a little, and the model averages them.

- Get the face approved on its own first: about six numbered versions beside the source photo. In a scene the head is too small to judge.
- Once a face is chosen, do not redraw it. Cut it out and place it beside the outfit picture.
- Compare proportions with the source photo (face width against the distance from eyes to chin). A drift the eye calls "something is off" is measurable.
- For close-ups start from the approved face, never from an old close-up in another scene: the old head shape survives the edit.
- Ask for rested skin and tidy hair. "Ten years younger", "slimmer" and "rounder" each change the person.
- One look per film. Put the look into words as well; the same words go into every prompt.

### Place card

The place from several sides and from above, with the lead characters seated or standing where they belong, so that sides, chairs and light are settled. No strangers in front. Name on the card's description which wall is behind whom.

### Things card

Every object somebody touches, each on a plain background, seen from the angle at which it will be filmed. Add the exact count in words: "two bowls, no handles". A printed item with letters should be drawn or typeset by you and given as a picture; the model then copies the spelling.

### Costume against set

Check the outfit colour against the place. A dark green coat vanished against green walls and had to be recoloured by hand.

## 3. Voices

Record the exact approved lines before paying for a picture. An older sample with other words does not count: the model speaks what it hears.

**Text for the voice**

- Every line gets an emotion tag in square brackets that fits the subtext of that moment. Untagged lines sound synthetic. Generic tags are no better than none.
- Podcast or everyday talk: `[calm]`, `[dry]`, `[half-smiling]`, higher stability. Punchline or meme reels: hard and fast, never deadpan or sighing.
- No whisper tags for people talking at a table.
- Write numbers and years as words. Respell only a word that is misread, and only in the voice text; captions keep the correct spelling. Brand names usually need this.
- Punctuation does not make pauses. Pauses are made in the edit.

**Voices**

- Record in the language with a voice native to it. Preset voices of another language have an accent that speech recognition does not notice and people hear at once.
- A minor character can be the lead's voice shifted in pitch (0.84 heavier, 1.13 younger).
- A child: a model that designs a voice from a description worked on the first take. An adult voice raised in pitch measured like a child and was rejected by ear.

**Checks before anybody listens**

1. Transcribe every line and compare with the script: missing, added or doubled words, tags read aloud, order of lines.
2. Check the first and last word of every cut file. Some words contain a silent gap and get cut in half.
3. `scripts/voice_check.py`: share of voiced sound. Normal speech measured 0.5–0.9 here, a whisper 0.09–0.12.
4. Listen for speed. Explaining voices usually needed ×1.1–1.12.

Then the client hears one file with all lines in order and approves it.

**Files for the run**: one audio file per person, only that run's lines, 0.2 s between lines, all files together under the model's limit (45 s on Happy Wan; 45.06 s failed). `scripts/split_voices.py` builds them.

## 4. Choosing the kind of run

| Situation | Run |
|---|---|
| Two people talking, up to 45 s, live action | One run with all shots, cards + voice files |
| Drawn or complex film, 1–3 min | Runs of 9–17 s, 3–6 shots each, split at scene changes |
| Several people exchange short lines | Shorter runs; fewer lines confused |
| Readable text, documents, phone screens | Keep the approved still, add a small camera move in the edit |
| One continuous move | One location, one run, first and last frame if the model takes them |
| Single extra shot | 4–8 s with 1 s of handles |

**Cutting a plan into runs.** Take the model's length limit, subtract the silent opening second and about half a second of handle at the end, and split at a change of scene or after a wordless shot, never between a question and its answer. Every run repeats the full style, people, sides, light and things, because the model knows nothing about the other runs. Name the film time and the run time of every shot in the plan.

If you do not know how a model speaks the language of the film, say so, and plan for your own voices over its lips.

Splitting also limits the damage: an error costs one part. If a method has already worked on an approved film, prepare all parts and ask once with one total price. If the method, face or style is new, make one part first.

## 5. The video prompt

Order that kept working:

1. **Format and style**: length, vertical 9:16, number of shots, hard cuts, the style block, "stays like this from the first frame to the last".
2. **What the references are**: "the images show only what people, places and things look like. Compose every shot yourself. Never show a reference sheet, a grid or a headless figure."
3. **People**: a name in capitals per person, bound to their image, with look, clothes, and voice (bound to the audio file and described in words: age, pitch, manner).
4. **Place and light**, with one source.
5. **Sides**: who is always left and right, who sits, what is behind each.
6. **Things**: exact counts and where they lie at the start.
7. **Camera manner** in one sentence.
8. **Shots**: `Shot 3 [4.5–6.5 s]: size, camera place, action, move. MOTHER, softly: "exact line". Sound: … No background music.`
9. **Acting**: base energy, where eyes go, "nobody looks into the lens".
10. **Sound**: only the real sounds, close and clear.
11. **Leave out**: music, captions, watermark, extra people, extra fingers, theatrical acting, style slips, and the specific slips expected in this film.

Writing rules:

- "Between two people one person speaks at a time, each sentence exactly as written, once."
- State in each shot whose mouth is visible. A line heard over somebody else's face is marked "off screen".
- Add one silent second **in front of** the film, because the first word of a run is often cut (two seconds if a run has opened on a reference sheet before). All prompt times then move by that second, and the cut trims it away. The film itself still begins with movement and a voice on frame 0. Do not solve this by starting the first line late.
- Shots without people need "nobody in the frame".
- "No background music" in every shot. It still fails in wordless shots; plan to clean it (editor, section 6).
- Repeated movement: count and rhythm. A switch or change: describe the end state.
- Use the same words for the same thing everywhere. A synonym may produce a second object.
- Keep names of films, brands, artists and real people out of the prompt, including the "leave out" list.
- Aim at a prompt in which every sentence would be missed.

`assets/video-prompt-template.md` holds the skeleton, `examples/` a filled one.

## 6. Settings and price

Write every parameter out for the target before asking for a price: model, length, aspect ratio, resolution, sound, references. Defaults cost real money here: an "edit" run without length and aspect returned 10 s of landscape from an 18 s vertical clip.

- Check the quote. A price that does not change with length means a default was applied.
- Show: what will be made, settings, price, what remains afterwards. Then wait for the word. A yes to one item covers that item.
- Draft at the lowest useful resolution. Upscale only the approved, repaired cut, and only the frames that are used.
- Unlimited or free plans usually cover only manual work on the provider's site. Check the terms before counting on them in an automated flow.
- If several jobs share an account, read the transaction list before explaining a missing amount.

## 7. After a run

1. `scripts/inspect_clip.py`: length, size, cut times, contact sheet, loudness.
2. Transcribe and compare the words per person.
3. Look at every shot large with the director's list (director, section 8).
4. Write an error sheet: shot, what is wrong, free repair or price of a new shot.
5. Show the take with that sheet.

A set of eleven weak shots re-made after a frame review improved a finished film more than any cut could. Fix the card that caused the errors first.

## 8. Model notes

Observations from November–December 2026 on one account; models change, so check limits and prices again.

| Tool | Worked | Watch for |
|---|---|---|
| Happy Wan (2–45 s, many shots, image and audio references) | 20 shots in 44 s; faces, clothes, hall and props held; unusual camera places passed first time | Speaks the audio references anew rather than playing them, usually faster; music under wordless shots; mixes up short lines; invented handles, spouts, extra bowls |
| Kling 4.5 (drawn film, own sound) | Runs of 9–17 s with 3–6 shots all passed; correct letters from a reference picture | Single runs of 25 s and 40 s failed (refunded); first shot is shorter than asked; mirrors; small photos in frames |
| Seedance 2.5 (15 s, first and last frame) | Keeps the order of a timeline; good own sound | Cuts hard when the location changes; draws the shape given as last frame |
| ElevenLabs v4 through a video platform | Emotion tags; cloned voice | Doubled first word; no phoneme markup; whisper from "quiet" tags |
| Speech recognition (Whisper) | Word times, doubles, missing words | Does not hear accents; writes numbers as digits; hangs on tracks with music |
| Image editors | Free on some sites by hand | A daily limit on one model; another model may still work |

## 9. People, consent, rights

- Use a real person's face or voice only with their agreement, and keep the source photos out of repositories.
- Public figures are not cast. If a face comes out like a known actor, keep it out of focus or behind, or change it.
- Mark uploads with cloned or generated voices with the platform's AI label.
- Real-place photos serve as a layout reference. Record author and licence; do not carry over faces, signs or adverts.
- Music and sounds need a licence for the intended use. Do not alter a track to avoid recognition; replace it.
