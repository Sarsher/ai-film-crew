# Camera operator

Owns where the camera stands, what it passes, how it moves and where the light comes from. Works from the script and the director's vision; delivers the camera columns of the shot plan and the camera sentences of the prompts.

Contents: 1 One sentence per shot · 2 Sizes and rhythm · 3 Real places for the camera · 4 Unexpected places · 5 Moves · 6 Choosing a move by meaning · 7 Lens and focus · 8 Light · 9 Vertical frame · 10 What generators do badly · 11 A move that came back wrong · 12 Animating one picture · 13 Camera by kind of film · 14 Check

## 1. Every shot is one physical sentence

> From [a real spot], at [height], past [something close and soft], we see [subject] from [side/angle]; the camera [one move] from [start] to [end].

If you cannot say where the operator is standing, the shot is not ready. "Cinematic shot of a man" lets the generator choose its average, which is a centred medium shot at eye level.

One move per shot, with a beginning and an end. Two moves in one shot usually arrive as neither.

## 2. Sizes and rhythm

- Wide places people. Medium carries action. Close carries feeling. Insert carries the story of hands and objects.
- Changing the size reads as dynamics. A slow drift does not, however many of them there are.
- In two-person films include wide shots of both people from the first plan; they were missed every time they were left out.
- Usual lengths in vertical film: inserts 0.7–1.5 s, reactions 1–2 s, a short line 1.7–2.8 s, a quiet closing picture 3–4 s. Ask the generator for 0.3–0.6 s more than the cut needs. If the lengths do not fit the film, the spoken lines keep their time first, then the opening and the ending; inserts are shortened or dropped.
- In a conversation change the size at **every** cut. A chain that worked: from the air → both people → close-up → very close on a thing → over a shoulder → arc → pull-back.
- Listeners get shots too. A reaction is worth as much as the line, and it hides the join.
- Put the end of a line over an insert (hands, the object): it hides the lips and keeps the pace.
- Montage of failures or fast work can use split panels: middle band first, then top and bottom. Keep lines with visible lips on a full frame.

## 3. Shoot from a real place in the room

The objection heard here about generated stills was "you are not using an operator". The cause each time was a prop or a person placed in the middle, straight on.

- This holds for still pictures and cards as well, not only for video. Before drawing anything decide where the camera stands, how high it is and what is between the lens and the people.
- Stand to the side and slightly off centre. Three-quarter views of faces, not passport views.
- Give an object its own place in the world (somebody's desk, a shelf), and see the people past it, from the side.
- Put something soft in the foreground: a shoulder, a lamp, a branch, steam. It creates depth and hides the generator's weak corners.
- Hold one side of the line between two people. The seats must not swap.
- Give the insert enough size to be read on a phone. Under a fifth of the frame it is decoration.

## 4. Unexpected places

Plan them in the first draft of a live-action film, not after a complaint about dull work. A mix that was approved for a 44 s film of 20 shots: 4–5 drone shots, about half of the shots from unusual spots, everything at the same smooth medium pace, important lines on a clean face.

The table gives the idea. `camera-angles.md` holds about thirty tested angles with ready sentences and what the model really returned. Take the principle from there and invent similar angles from the objects and the place of this film (its section 9).

| Place | What it gives | Good for |
|---|---|---|
| Inside a bag, box, drawer | A face looks in; the object becomes huge | Desire, greed, discovery |
| At the rim or bottom of a cup, liquid pours towards the lens | A strong start or end | Punchline, closing |
| Through a loop, a gap, blinds, branches | A frame inside the frame | Secrets, a stranger's view |
| Along with a moving object (teapot, tray, cart) | The object stays large, the room goes by | Calm person in a loud place |
| Following a rolling or falling thing along the table | Leads the eye from one person to another | Changing the speaker |
| Under an elbow, through a railing, between microphones | Overhearing | Secrets, bargaining |
| From the floor upwards | Weight, comedy, empty pockets | Defeat, joke |
| Straight from above | Hands and objects as a diagram | Exchange, decision |
| Drone past the people out of the window or up under the roof | Shows how small the talk is in a big world | Opening, wordless beat, ending |

In one small room there is no use for a drone. Use the street outside the window, a shelf looking back, the inside of the object they talk about, the floor, the lamp, a reflection in dark glass.

Say in the prompt what is close and huge and what is behind it: "nuts as large as rocks in the foreground, his face behind them."

## 5. Words for moves

Use plain physical words with speed and end point. Named effects are understood unevenly by different models, so describe what the viewer sees as well.

| Move | How to write it |
|---|---|
| Push-in | the camera glides forward at walking pace and stops at a close-up of … |
| Pull-back | starts on … and glides back until the whole room is visible |
| Arc | moves in a slow quarter circle around …, from his left side to his front |
| Slide past foreground | slides sideways behind the lamp; the lamp wipes the frame and uncovers … |
| Crane | rises from table height to above their heads, looking down |
| Drone reveal | flies low over …, overtakes him, turns and faces him |
| Whip pan | whips quickly from A to B and stops sharp on B's face |
| Snap zoom | a sudden zoom from medium to close on …, then holds still |
| Focus pull | sharp on the ring in front; focus moves to his face behind it |
| Dolly zoom | the camera moves back while zooming in; his face keeps its size, the corridor behind him stretches |
| Match cut | ends on a round thing filling the frame; the next shot starts on another round thing, same size and place |
| One take | one unbroken camera move from … through … to …, no cuts; one location only |

Medium pace is the default: eased start, eased stop, no shake. Use whip pans and snap zooms two or three times per film, on turns, with the face sharp while someone speaks.

### A move that matters is written in full

"Push in" names a move, but not its beginning, its length or its end, and the model fills them in differently each time. Imagine that you carry the camera yourself and write down the walk:

| Question | Example |
|---|---|
| Where do you stand, how high, how far from whom? | at the end of the table, lens at chest height, three metres from them |
| What is in the picture before the first step? | both men and the lamp between them |
| Which way do you go, and how far? | two metres forward, past the lamp |
| Do you walk, turn on the spot, or only change the lens? | you walk: the lamp slides past the edge of the frame |
| How fast? | as one crosses a room without hurry, slower on the last step |
| What is in the picture when you stop? | the older man's face, eyes in the upper third |
| What must it not become? | not a zoom |

Written together:

> The camera travels forward about two metres at an even walking pace, lens at chest height, from both men at the table to a close-up of the older one; it passes the lamp on the way and slows down on the last step. Both men stay fully in the frame until the lamp is passed. It travels, it does not zoom.

Write a move that has to match an earlier one in the same words.

### How the camera is held

Mix the instruments inside one film: a held camera in the talk, a slow smooth one for objects, a drone for the wide beats. For the held camera write how a person carries it: "a live operator stands with them, breathing, with small corrections". "Shaky" returns an earthquake. Never ask for smooth and shaky in one shot.

## 6. Choose the move by what changes in the story

- Somebody understands something → slow push-in or a focus pull, then stillness.
- Somebody is left alone → pull-back or rise.
- Balance of power changes → move from low to level or from level to high.
- Two versions of the truth → a foreground wipe between them.
- Tension before an answer → hold completely still while something small moves.
- Nothing changes → do not move.

## 7. Lens and focus

- Wide lens close to the subject: energy, comedy, distortion. Long lens from far away: watching, tenderness, a compressed crowd.
- Lens, size and distance must agree: a 35 mm look shows a whole person from a few metres, an 85 mm close-up means distance and a soft background. Keep one family of lenses in a film.
- Worked well here: a long lens beside a walking person with tree trunks wiping the frame; focus from a huge thing in front to small people behind it; a slow arc round the speaker; the last line over a pull-back that means the same as the words.
- Background strangers stay out of focus in every shot. They are invented people, and in focus it shows; most of all when a crowd turns to look at the camera. Write "background people stay out of focus in every shot".
- Never plan a sharp shot of an invented crowd's faces. If a finished clip has one, blur it after upscaling, because upscalers bring faces back.

## 8. Light

- One main source with a direction, a colour and a reason: window, lamp, screen, fire. Then say what the shadows do.
- Repeat the same light sentence in all shots of a scene. A light change is a story event.
- Dark, warm scenes need one readable face. Ask for light on the eyes before asking for atmosphere.
- "The other lights go off, the lamp stays on" came back with the lamp off. Describe the end state, not the switching.
- For 24 tested lighting blocks use the companion skill `light-prompt-lab`.

## 9. Vertical frame 9:16

- Two people side by side become tiny. Stack them in depth: one shoulder close, one face behind; or shoot along the table.
- Keep faces and text between about 13 % and 88 % of the height. The interface covers the rest, and profile covers crop to 3:4.
- Vertical space is good for: falling, climbing, tall doors, looking up at someone, things under a table.
- Say "vertical 9:16" and set the parameter as well. Some models return landscape when only the prompt says it.

## 10. What generators do badly, and what to do instead

| Weak at | Do instead |
|---|---|
| Mirrors with a correct person in them | A small curved reflection, or no mirror |
| Small photos and long text inside a shot | Hold the approved picture still, or track it in during the edit |
| Teapots from above, cups, handles | A side view, and the object on the props card from that side |
| Counting repeated movements | "three full beats, once every 0.8 seconds" |
| Fast motion with later slow motion | Generate at the speed needed |
| Several short lines by different people in one shot | One speaker per shot |
| Continuous take across two locations | One location, or an honest cut |
| First second of a run | No speech in it; trim it |
| Fast flights | Look at every frame afterwards: strangers sat in the heroes' chairs, and a cut became a dissolve |
| Push-in on two people | One slides out. Write "both stay fully in the frame" |
| Someone running away from a still camera | The body glides, arms hanging. Let the camera follow at hip height and spell out the stride: arms pumping, knees up, heels kicking, splashes |
| A leaning ship, car or plane | The floor stays level whatever you write. Roll the picture in the edit, a little more in every shot, up to about 9°; keep 10 % of air round faces for the crop |
| A big thing seen first far away and then close | Give it its own close picture as a reference, and name the colour of every part: a white tower turned red lower down |
| A laptop | The screen turns to the camera. Write "the camera sees the back of the lid" |
| "Waist up" for two people in a room | Legs and floor appear. Write "close two-shot from the chest up, no legs, no chairs, no floor" |
| Rooms in winter, cold light | Steam from the mouth indoors. Write "no visible breath indoors" |
| A line on a screen, chart or sign | It redraws itself. Write "the line never changes" or keep the still |
| Bundles of money | Real-looking notes with portraits. Ask for blank paper bundles with a plain band |

## 11. A move that came back wrong

Change one thing at a time, at the cheapest resolution, and only after the user agreed to a new run. This table is general craft, not a measured result.

| You see | Usual reason | Change |
|---|---|---|
| A zoom instead of travel | The word "zoom", or nothing passes the lens | "the camera travels forward", and something near the lens on the way |
| The camera does not move | The move stands at the end of the prompt, or "still" is written somewhere | Move it to the start of the shot, give speed and end, delete "still" |
| Mush of two moves | Two big moves in one shot | Keep one |
| The move stops too early | No last framing | Describe the last frame, or give it as a picture |
| The face changes on an arc | Too long, too far round, weak face picture | A quarter circle instead of a full one, a shorter shot, a larger face reference |
| The background melts on an orbit | Crowd or street behind | A plain background, 90–180° |
| Jerks | "Handheld" and "smooth" together | Choose one |
| Light jumps between two frames | First and last picture drawn in different light | Draw the second from the first |

## 12. Animating one picture

When a clip starts from an approved still, other rules apply than in a run made from cards.

- **The camera stands still by default.** In films made picture by picture, push-ins and pull-backs cut heads off, changed the room or showed the edge of the paper. Put the life into the person and the air, and add a small move in the edit.
- Do not describe the picture again. Write what moves, when the mouth moves ("talks from the first second to the last", or "speaks for one second, then waits"), how the shot ends, and "keep faces, hair, clothes and things exactly as in the picture".
- For one exact moment of contact (a toe against a table leg, a hand on a handle) give a **last frame** that shows it.
- Close-ups are drawn from the character card and a blurred background, not from the picture of the whole room.
- From one frame to another: both pictures have the same shape, light and place in the frame, and the prompt describes only the way between them. Good for before and after, day into night, one round thing into another.

## 13. Camera by kind of film

The dialogue rules above fit conversations. For another kind of film begin here. Rows marked * were made in the project, the others are general craft.

| Film | Camera | Avoid |
|---|---|---|
| Two people talking * | Sizes change at every cut, both people together at least three times, one shot in three from an unusual place | A row of similar close-ups |
| Weighty talk in a famous kind of place * | Wide pictures of the whole place and both people at eye level, 3–4 s each, slower cuts | Twenty short close-ups |
| Story with a narrator * | Hands, objects and rooms carry it; a face at the turns; shots of 1.5–4 s | Pictures that repeat the words |
| One person speaking to the viewer | From the chest up, the camera almost still; it moves a little closer only at the sentence that matters. A new size for every new thought, inserts in between | Long clips, in which the hands start their movement again |
| Person at a computer, webcam look * | Camera on top of the monitor, about 1 m away, 5–10° down; head about 30 % of the height, 12–18 % of air above; the room visible | A portrait lens with a soft background; tiny full figures |
| Product | Very close slides, a slow arc at the same distance, one main light | Letters on the label moving: hold the still |
| Documentary | One lens look, held camera, comes closer on foot instead of zooming, light that is really there | Too much direction |
| Phone video by an ordinary person | Fixed arm's length, a small wobble that settles, a refocus | Polished light |
| Music | One move repeated in different places, cuts on the beat | Cuts inside a clip: write "one take" |
| Fear, tension | Straight corridors, the threat out of focus or outside the frame, long stillness | Showing it |
| Action | Many shots of 0.7–2 s, clear direction, weight in every landing | Two actions in one shot |

## 14. Check before the plan goes to the director

- [ ] No two neighbours with the same size and angle.
- [ ] About one shot in three has an angle invented from the objects and the place of this very film.
- [ ] The unusual shots look through something or follow something (`camera-angles.md`, sections 1 and 7).
- [ ] Each shot names a physical spot, a height, one move and its end.
- [ ] The three or four most important moves are written in full (section 5).
- [ ] The camera fits the kind of film (section 13).
- [ ] Both people are visible together at least three times (twice is enough under 25 s).
- [ ] The film has shots where nobody talks.
- [ ] Drone and unusual places are used where the story turns, not evenly like wallpaper.
- [ ] No important line is spoken during a whip pan or behind an object.
- [ ] The seats never swap.
- [ ] The first shot moves from frame 0.
