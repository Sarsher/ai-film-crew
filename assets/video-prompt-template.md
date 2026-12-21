# Skeleton of a multi-shot video prompt

Replace everything in <angle brackets>. Delete the lines that a film does not need.

```
A finished <film + 1>-second scene, vertical 9:16, <six> shots joined by hard cuts. <One sentence: what happens.> Style, the same in every shot: <style block>. It stays like this from the first frame to the last, never <a wrong style>. All characters and places are original designs.

REFERENCE IMAGES show only what people, places and things look like. Compose every shot yourself as written below; never show a reference sheet, a grid, a headless figure or a plain background.
<NAME A> from @Image1: <age, face, hair, clothes>. Voice from @Audio1: <age, pitch, manner>.
<NAME B> from @Image2: <...>. Voice from @Audio2: <...>.
THE PLACE from @Image3: <what is where>.
THE THINGS from @Image4: <exact counts>, at the start <where each lies>.

SIDES: <NAME A> is always on the left, by <...>; <NAME B> is always on the right, by <...>. Both sit. The camera stays on one side of the line between them.
LIGHT: <source, direction, colour, shadows>.

VOICES: clear natural <language>, normal speaking volume. One person speaks at a time, every sentence exactly as written, once.

THE CAMERA works like a careful operator: one smooth move per shot at medium pace, with a clear start and end, from a real spot, often past something close and soft. Background people stay out of focus in every shot.

Opening [0.0–1.0 s]: the first picture of shot 1, already moving, no voice. (This second is trimmed in the cut.)
Shot 1 [1.0–3.0 s]: <size> from <place and height>, past <foreground>. <Cause, action.> The camera <move from … to …>. No voice. Sound: <real sound>. No background music.
Shot 2 [3.0–5.5 s]: <size> of <NAME B>, <side>. After half a second <NAME B>, <feeling>, says: "<exact line>" The mouth is fully visible. <What NAME A does meanwhile.> Sound: <...>. No background music.
...

ACTING: ordinary talk, small looks, blinking, breathing, hands mostly still. One stronger moment in shot <n>. Nobody looks into the lens.
SOUND: only the real sounds written in the shots, close and clear.
LEAVE OUT: background music, singing, captions, subtitles, watermark, logos, extra people, extra fingers, theatrical acting, wide-open eyes, slow motion, cross-dissolves, <slips expected here>.
```

For unusual angles replace the camera paragraph with the one in `references/camera-angles.md`, section 8.

Before sending

- [ ] The silent opening second is extra: a 20 s film is a run of 21 s. If the run may not be longer, leave it out and begin with half a second without speech.
- [ ] Shot times add up to the film plus the silent opening second, and after trimming the voice begins within the first half second.
- [ ] Every line equals the approved text and the voice file.
- [ ] Every shot says who speaks, who listens, and whose mouth is seen.
- [ ] Counts of things match the card.
- [ ] No titles, brands or names of real people anywhere, also not under LEAVE OUT.
- [ ] Length, aspect ratio, resolution and sound are set as parameters too.
- [ ] Voice files together are shorter than the model's limit.
