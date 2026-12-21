# Free repairs of a generated picture

For the editor, before anybody pays for a new shot. Most single mistakes in a good take can be removed on the computer at no cost.

Contents: 1 Before or after the upscale · 2 Taking something out · 3 Text and signs · 4 Strangers behind out of focus · 5 Slower without torn hands · 6 Smeared and frozen frames · 7 Brightness and seams · 8 Checking

## 1. Before or after the upscale

| Before, on the small clip | After, at full size |
|---|---|
| Things to remove: a ring, a second spout, junk letters | Lens-like blur of strangers: an upscaler sharpens faces again |
| Words and shots replaced, lengths, slow parts tried out | Lettering and logos added by you: they stay crisp |
| Colour that jumps between shots | The final slow parts, because in-between frames need the real detail |

The upscaler then smooths the edge of a small repair, and the price is paid once. Send only the frames that are used.

## 2. Taking something out

`scripts/locate.py` shows the thing enlarged with a ruler, frame by frame; `scripts/repair.py` covers it from the list of places you read there.

- Take the cover from the **same surface**, beyond the shadow of the object. A patch with a piece of shadow in it draws attention to the place.
- A ring on a finger, a sign on a cup: blend both sides into each other (two distances in `"from"`). One side alone left a visible oval; two sides mostly did not. Keep the ellipse inside the width of the finger and only a little larger than the ring, fetch the skin from about one and a half ring widths away on each side, and stay off lit edges and creases: they turn into a smudge.
- Follow the object with a place every 6–10 frames; the tool moves evenly between them. A hand that turns needs more.
- A shiny thing has a glint and a shadow beside it. Include both, or a pale fleck stays where the ring was.
- The camera stands still: take the place from a frame where the object is not there yet (`plate`). That is the cleanest repair of all.
- Tiny invented writing on a far shop sign or a book spine: soften it. A painted patch flickers, a small blur does not.
- Do not repair what nobody sees. Look at the film at phone size first.
- The thing is there during the whole shot and a trace stays visible: crop the shot a little closer, so that it leaves the frame, or lay the line over an insert. If neither works, say what remains and offer the price of a new shot.

## 3. Text and signs

Models spell badly. Make the sign yourself as a picture and lay it into the shot:

1. Put the lettering on the surface at full size: follow four points of the surface from frame to frame.
2. Let it take the light and softness of the cloth or paper: multiply it with the shading below, blur it as much as its surroundings.
3. Hands, hair and cups that pass in front stay in front: a mask, or a frame-by-frame edge.
4. Compare with the approved picture for spelling.

If the text must be read and nothing moves, a still with a slow move is simpler and sharper (`scripts/still_shot.py`).

## 4. Strangers behind out of focus

Invented passers-by with sharp faces look back at the viewer and look alike. Ask for "out of focus" in the prompt, then correct what is left:

1. Upscale first.
2. Make a mask of the lead characters for every frame. On a Mac: `scripts/mac/person_masks.swift`, free and offline.
3. In a wide shot the mask may take a guest for a lead. Blur the guests roughly by hand first, make the masks again from that picture, and use them on the original. For single wrong frames copy the mask of the frame beside it.
4. Blur per shot: strong for near heads, light for far crowds. Tiny far faces under a strong blur turn into grey patches.
5. Leads, the table, cups and microphones stay sharp. The edge between sharp and soft needs a transition.
6. Look at every frame in which a guest comes close to a lead, and around thin objects such as a microphone stand.

## 5. Slower without torn hands

- Slow only calm frames. A pouring hand, a flying bird, a fast pan keep their real speed; slow what surrounds them.
- Tools differ. Optical flow and ffmpeg's `minterpolate` tore plates, wings and fingers; the neural frame-rate conversion built into macOS kept them whole (`scripts/mac/slow_frames.swift`, free).
- Factors that held: 1.05–1.25 for moving people, up to about 1.6 for a nearly still picture.
- A model that speaks too fast can be slowed with the picture, 6–15 %, when voice and lips are slowed together and the pitch is kept.
- At the end of a slowed piece the last frame is held, otherwise the next shot shows through for one frame.

## 6. Smeared and frozen frames

One or two bad frames: replace them with the nearest good one (`hold`). Three in a row look like a stop, so shorten the shot by those frames instead. In a talking shot check afterwards that lips and voice still agree.

## 7. Brightness and seams

- Every pass through RGB frames made the picture about one step darker and dropped the colour label. Work in YUV where possible (`repair.py` and the other scripts here do, and they write the label again), do all repairs in one pass, and compare the mean brightness of the finished film with the upscaled original. Give a difference back once, at the very end.
- A repaired piece beside an unrepaired one can show a small jump in colour. Encode both the same way.
- When only the picture changed, copy the sound without encoding and check that it is identical.

## 8. Checking

- Look at every repaired place large, before and after (`--look`), and then once at normal speed: flicker is invisible in stills.
- After the upscale look again. New edges appear there.
- Name in the report what was repaired and what was left. An owner who finds a hidden patch stops trusting the rest.
- Two attempts per mistake. If it is still visible, cut around it, or offer the price of a new shot.
