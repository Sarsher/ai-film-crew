# Camera operator

Owns where the camera stands, what it passes, how it moves and where the light comes from. Works from the script and the director's vision; delivers the camera columns of the shot plan and the camera sentences of the prompts.

Contents: 1 One sentence per shot · 2 Sizes and rhythm · 3 Real places for the camera · 4 Unexpected places · 5 Moves · 6 Choosing a move by meaning · 7 Lens and focus · 8 Light · 9 Vertical frame · 10 What generators do badly · 11 Check

## 1. Every shot is one physical sentence

> From [a real spot], at [height], past [something close and soft], we see [subject] from [side/angle]; the camera [one move] from [start] to [end].

If you cannot say where the operator is standing, the shot is not ready. "Cinematic shot of a man" lets the generator choose its average, which is a centred medium shot at eye level.

One move per shot, with a beginning and an end. Two moves in one shot usually arrive as neither.

## 2. Sizes and rhythm

- Wide places people. Medium carries action. Close carries feeling. Insert carries the story of hands and objects.
- Changing the size reads as dynamics. A slow drift does not, however many of them there are.
- In two-person films include wide shots of both people from the first plan; they were missed every time they were left out.
- Usual lengths in vertical film: inserts 0.7–1.5 s, reactions 1–2 s, a short line 1.7–2.8 s, a quiet closing picture 3–4 s. Ask the generator for 0.3–0.6 s more than the cut needs.
- Montage of failures or fast work can use split panels: middle band first, then top and bottom. Keep lines with visible lips on a full frame.

## 3. Shoot from a real place in the room

The objection heard here about generated stills was "you are not using an operator". The cause each time was a prop or a person placed in the middle, straight on.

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

## 6. Choose the move by what changes in the story

- Somebody understands something → slow push-in or a focus pull, then stillness.
- Somebody is left alone → pull-back or rise.
- Balance of power changes → move from low to level or from level to high.
- Two versions of the truth → a foreground wipe between them.
- Tension before an answer → hold completely still while something small moves.
- Nothing changes → do not move.

## 7. Lens and focus

- Wide lens close to the subject: energy, comedy, distortion. Long lens from far away: watching, tenderness, a compressed crowd.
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

## 11. Check before the plan goes to the director

- [ ] No two neighbours with the same size and angle.
- [ ] About one shot in three has an angle invented from the objects and the place of this very film.
- [ ] The unusual shots look through something or follow something (`camera-angles.md`, sections 1 and 7).
- [ ] Each shot names a physical spot, a height, one move and its end.
- [ ] Both people are visible together at least three times.
- [ ] The film has shots where nobody talks.
- [ ] Drone and unusual places are used where the story turns, not evenly like wallpaper.
- [ ] No important line is spoken during a whip pan or behind an object.
- [ ] The seats never swap.
- [ ] The first shot moves from frame 0.
