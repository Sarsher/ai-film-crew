# Generation: cards, voices, video runs

The shared workshop of the director and the operator. Everything here serves one aim: a paid run that passes the first time, because all the decisions were made before it on things that cost little or nothing.

Contents: 1 Principles · 2 Cards · 3 Voices · 4 Choosing the kind of run · 5 The video prompt · 6 Settings and price · 7 After a run · 8 When a run fails, hangs or is refused · 9 Slips and the words that stop them · 10 One person speaking to the viewer · 11 Model notes · 12 People, consent, rights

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
- Compare proportions with the source photo: width of the face divided by the distance from the eyes to the chin. A difference of one or two per cent was accepted; four per cent was refused as "not the same person". Measure faces turned the same way.
- If a face is wrong in the scene pictures, repair the close-up from the photo first and make the two-shot from that close-up, not the other way round.
- For close-ups start from the approved face, never from an old close-up in another scene: the old head shape survives the edit.
- Ask for rested skin and tidy hair. "Ten years younger", "slimmer" and "rounder" each change the person.
- One look per film. Put the look into words as well; the same words go into every prompt.

### Place card

The place from several sides and from above, with the lead characters seated or standing where they belong, so that sides, chairs and light are settled. A card with empty chairs returns empty chairs, or strangers in them. No strangers in front. Name on the card's description which wall is behind whom.

### Things card

Every object somebody touches, each on a plain background, seen from the angle at which it will be filmed. Add the exact count in words: "two bowls, no handles". A printed item with letters should be drawn or typeset by you and given as a picture; the model then copies the spelling.

### How many pictures

A model may accept dozens. Six to eight pictures and two or three voice files per run were enough and kept each one's weight. Send only what this part of the film needs: a card of a place that comes later pulls that place in. Beside a character's card a large crop of the same face helps in close-ups; the crop alone loses the clothes. Find out whether the model can take a first frame and references together; some take only one of the two.

### Costume against set

Check the outfit colour against the place. A dark green coat vanished against green walls and had to be recoloured by hand.

## 3. Voices

Record the exact approved lines before paying for a picture. An older sample with other words does not count: the model speaks what it hears.

**Text for the voice**

- Every line gets an emotion tag in square brackets that fits the subtext of that moment. Untagged lines sound synthetic. Generic tags are no better than none.
- Podcast or everyday talk: `[calm]`, `[dry]`, `[half-smiling]`. Punchline or meme reels: hard and fast, never deadpan or sighing.
- No whisper tags for people talking at a table.
- A stability of 0.4 served nearly all recordings here. Change the tag and the wording before touching the numbers.
- Write numbers and years as words. Respell only a word that is misread, and only in the voice text; captions keep the correct spelling. Brand names usually need this, and so may a sound the voice does not know: a final "ch" that came out as "sh" was cured by writing "tch". Keep a list of such words for the project.
- Punctuation does not make pauses. Pauses are made in the edit.
- One changed line is recorded together with the line before and after it, so that energy and distance fit. Cut the new piece in the middle of the pauses and join it with fades of about 20 ms.

**Voices**

- Record in the language with a voice native to it. Preset voices of another language have an accent that speech recognition does not notice and people hear at once.
- A minor character can be the lead's voice shifted in pitch (0.84 heavier, 1.13 younger). It serves for a line or two; heard side by side it is still the same man.
- A voice for another being, or a second lead, must differ in the colour of the throat (formants), not only in pitch. In a speaker comparison, copies shifted only in pitch lay much closer to the original than a stranger does, and listeners still heard the same person. Changing the formants by about a fifth brought them to the level of a stranger. Compare with the original voice before choosing.
- A child: a model that designs a voice from a description worked on the first take. An adult voice raised in pitch measured like a child and was rejected by ear.

**Checks before anybody listens**

1. Transcribe every line and compare with the script: missing, added or doubled words, tags read aloud, order of lines.
2. Check the first and last word of every cut file. Some words contain a silent gap and get cut in half.
3. `scripts/voice_check.py`: share of voiced sound. Normal speech measured 0.5–0.9 here, a whisper 0.09–0.12.
4. Listen for speed. Explaining voices usually needed ×1.1–1.12.

Then the client hears one file with all lines in order and approves it.

**Files for the run**: one audio file per person, only that run's lines, 0.2–0.4 s between lines, all files together under the model's limit (45 s on Happy Wan; 45.06 s failed at once and was refunded). `scripts/split_voices.py` builds them. The model copies the energy of the file as well as the words: a sleepy recording gives a sleepy actor.

**Later, in the edit**: if you lay a recording over the clip, keep its tempo between about 0.75 and 1.35 of the original; beyond that it sounds stretched. Compare the median pitch of clip and recording to see whether the model kept the person.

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
- If the model tends to swallow the beginning, add one silent second **in front of** the film (two seconds if a run has opened on a reference sheet before). Drawn runs of a few shots needed it, because their first shot came back shorter than asked. Long live-action runs with voice files began at 0 s with the first word at about 0.7 s and did not need it. Unknown model: add it, unless the length or the price is fixed; then keep the length, let the first shot begin without a voice for half a second, and mention the risk. With the extra second all prompt times move, and the cut trims it away. The film itself still begins with movement and a voice on frame 0. Do not solve this by starting the first line late.
- Shots without people need "nobody in the frame".
- "No background music" in every shot. It still fails in wordless shots; plan to clean it (editor, section 6).
- Repeated movement: count and rhythm. A switch or change: describe the end state.
- Use the same words for the same thing everywhere. A synonym may produce a second object.
- Keep names of films, brands, artists and real people out of the prompt, including the "leave out" list.
- Aim at a prompt in which every sentence would be missed. Long is allowed: about 14,000 characters for twenty shots passed.
- Describe the clothes of every extra. Passers-by without a description came out in the heroes' uniforms.

`assets/video-prompt-template.md` holds the skeleton, `examples/` a filled one.

**A single scene without cards or voice files** needs less: style, place and light, sides, a few words of looks and clothes per person, the shots, the sound and what to leave out. Drop the block about reference images.

**Before the price is asked**, run `scripts/check_prompt.py prompt.txt --script script.md --length 43`. It finds gaps between shot times, words that differ from the approved script, lines too long for their shot and shots without the ban on music. A prompt is rewritten many times, and the slip is usually in the last correction.

## 6. Settings and price

Write every parameter out for the target before asking for a price: model, length, aspect ratio, resolution, sound, references. Defaults cost real money here: an "edit" run without length and aspect returned 10 s of landscape from an 18 s vertical clip.

- Check the quote. A price that does not change with length means a default was applied.
- Show: what will be made, settings, price, what remains afterwards. Then wait for the word. A yes to one item covers that item.
- Plan with ratios, not with remembered prices. On the platform used here a higher resolution doubled the price each time (480p : 720p : 1080p = 1 : 2 : 4), while enlarging the finished 480p film cost a fifth of its first price per second. So: shoot small, repair, enlarge once. A 44 s talk came to roughly 44 parts video, 9 parts enlarging, 3–5 parts voices.
- Name one price for the whole film, with voices and enlarging, not only for the next click.
- Ask for the price again after every change of the prompt, the length or a file.
- Draft at the lowest useful resolution. Upscale only the approved, repaired cut, and only the frames that are used.
- Unlimited or free plans usually cover only manual work on the provider's site. Check the terms before counting on them in an automated flow.
- If several jobs share an account, read the transaction list before explaining a missing amount, and report your own spending from that list, not from memory.

## 7. After a run

1. `scripts/inspect_clip.py`: length, size, cut times, contact sheet, loudness.
2. Transcribe and compare the words per person.
3. Look at every shot large with the director's list (director, section 8).
4. Write an error sheet: shot, what is wrong, free repair or price of a new shot.
5. Show the take with that sheet.

A set of eleven weak shots re-made after a frame review improved a finished film more than any cut could. Fix the card that caused the errors first.

## 8. When a run fails, hangs or is refused

First find out what happened. Pay a second time only on the user's word.

| What you see | What it was | What to do |
|---|---|---|
| Failed within seconds | An input outside the limits: voice files 0.06 s too long, a wrong size | Refunded. Correct the input, ask for the price again, tell the user |
| Failed after a long time | The run was too much for the model: 40 s with 14 drawn shots failed twice | Refunded. Split the film into shorter runs; do not send the same thing again |
| No result for a long time | Slow, not lost. A run may take more than an hour and is charged once | Wait. Look at the list of jobs, not at the clock |
| The connection broke while sending, no job number came | The job may have started all the same | Compare the balance with the one before, and list the latest jobs, **before** sending again. Balance unchanged and no new job after a few minutes: it never started. Sending twice is paying twice |
| Refused because of somebody else's content | Too close to a known film, character or logo | Do not hammer at it with synonyms. Design it anew as your own idea |
| Refused because of the subject | A rule of the provider | Change the scene, or do this shot in the edit |

"Just send it again, quickly" is a wish for the film, not a yes to paying twice. Check first; it takes a minute. If you have no access to the account, tell the user the two things to look at and what each result means, and have the corrected prompt ready meanwhile.

Before every start note what was sent: prompt version, files, settings, quoted price. Without it nobody can say why the third version was better.

## 9. Slips and the words that stop them

| Slip | Words that helped |
|---|---|
| Teenagers in a crowd of adults | "adult men and women, seen from behind, out of focus", with clothes |
| White paper border round a drawn room | "no white border, no paper margin" |
| Invented writing | "no framed pictures on the walls, no text on book spines, bundles of blank paper" |
| Bowls with handles, two spouts, a second stick | Exact count and form: "two bowls without handles, one spout, one stick" |
| Legs and chairs in a close two-shot | "close two-shot from the chest up, no legs, no chairs, no floor"; "waist up" was ignored |
| A man walks into an insert | "nobody in the frame", "only one hand, up to the wrist" |
| Mirrors show the wrong person | Leave mirrors out |
| The film opens on a card | The sentence about reference images, plus a spare second in front |
| Different object in each shot | One name for it everywhere, one picture of it on the things card |

Keep a list of the slips of your own project and read it before every prompt.

## 10. One person speaking to the viewer

General craft. The films behind this skill were scenes between people, so test it on one short clip first.

- Record the whole text in one go and split it at the pauses afterwards; recorded clip by clip, the energy jumps.
- One thought per clip, under about ten seconds. Later the hands start their movement again.
- Begin from a picture in which the person already looks alive: a trace of a smile, the mouth closed. A passport face stays a passport face.
- Decide what the hands do in each clip: hold, show, count. Hands without a task wave.
- Change size or angle at the join, on a new thought. Where that is not possible, cover the join with the thing being talked about.

## 11. Model notes

Observations from November and December 2026; models change, so check limits and prices again.

| Tool | Worked | Watch for |
|---|---|---|
| Happy Wan (2–45 s, many shots, image and audio references) | 20 shots in 44 s; faces, clothes, hall and props held; unusual camera places passed first time | Speaks the audio references anew rather than playing them, usually faster; music under wordless shots; mixes up short lines; invented handles, spouts, extra bowls |
| Kling 4.5 (drawn film, own sound) | Runs of 9–17 s with 3–6 shots all passed; correct letters from a reference picture | Single runs of 25 s and 40 s failed (refunded); first shot is shorter than asked; mirrors; small photos in frames |
| Seedance 2.5 (15 s, first and last frame) | Keeps the order of a timeline; good own sound | Cuts hard when the location changes; draws the shape given as last frame |
| ElevenLabs v4 through a video platform | Emotion tags; cloned voice | Doubled first word; no phoneme markup; whisper from "quiet" tags |
| Speech recognition (Whisper) | Word times, doubles, missing words | Does not hear accents; writes numbers as digits; hangs on tracks with music or when several run at once; invents a line of credits over silence. Two similar words it cannot tell apart are decided by ear |
| Image editors | Free on some sites by hand | A daily limit on one model; another model may still work |

## 12. People, consent, rights

- Use a real person's face or voice only with their agreement, and keep the source photos out of repositories.
- Public figures are not cast. If a face comes out like a known actor, keep it out of focus or behind, or change it.
- Mark uploads with cloned or generated voices with the platform's AI label.
- Real-place photos serve as a layout reference. Record author and licence; do not carry over faces, signs or adverts.
- Music and sounds need a licence for the intended use. Do not alter a track to avoid recognition; replace it.
