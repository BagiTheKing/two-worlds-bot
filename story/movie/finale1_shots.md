# The movie: FINALE 1/5 (16:9), shot by shot

Source: the published Short "The Glitch Said HI... Then It Chose the Noob (FINALE 1/5)" = parts 1-3
(`preview-ep10_p1_entrance` run 42937616639, `preview-ep10_p2_omg` run 42952199184, `preview-ep10_p3_run` run
43015597357), studied at 4 frames a second. Renderer `src/lookdev/movie_finale1.py` (one scene for the chapter; it
drives `ep10_entrance` / `ep10_p2_omg`'s published choreography and re-stages part 3). Sound `movie/finale1`
(`tools/movie_finale1_join.py`), 27.12 s.

## The creator's notes (2026-11-27), and what was done

Times are the published Short's (P3 starts at 0:13.6 there).

| Note | Fix |
|---|---|
| Pink floor rectangle 0:26.5-0:28.5 | It was Null's world-erase effect: the 4x4 terrain chunks deleted behind them, the sky's pink horizon seen through the hole. The ground deletion is off in part 3 (the grass stays); area lights are also invisible to the camera everywhere. |
| Steve's teleporting pickaxe | The pickaxe (`item_iron_pickaxe`, held since `ep10_p2_omg.build`) is hidden for the whole chapter: he runs empty-handed (erased in Ep6). |
| Lighting cliff 0:26-0:27 | A wide soft violet area fill (`run_fill`, 9-15 m) runs with them, ahead and above; the cold rim follows them too. It fades as they reach the boulder (it blew out the boulder's top in the overhead). |
| 6 s dead delay after "RUN!" | The slow-motion turns, the POV and the empty whip-pan are cut. A 1.2 s slow-motion shock beat (Null's grin looming, specks hanging still, ear ring, one heartbeat) now sits *before* "RUN!", and the shout hard-cuts (0.3 s in) into them sprinting at full speed. |
| Retro synth-funk on the chase | New cue `war_drums` (`src/music.py`): taikos and mid toms on a war pattern, a dry snare rattle, a dark saw bass pulsing on sixteenths, a dissonant spiccato string ostinato (D / Eb / Ab). Null's drone stays under the dialogue and comes back at his choice. |
| The ending must read without text | The overhead split is held 2.1 s (was 1.6) from higher and steeper (the boulder no longer hides them). Null's face looks down; a 0.4 s flick left (to Steve), then a snap right on a distortion chime (glitch, crunch, a low chime, a sub drop): from his right, so the grin snaps into the lens. Then a new 1.6 s wide: Null banking down the right path after the Noob, Steve small and ignored on the left. No end card. |
| Frozen dialogue shot | Panic breathing on chest, head, arms (about 1.5 degrees at 2.3-2.6 Hz, a little irregular); the Noob's arms down in a hunched guard (no arm held straight out); Patch bobbing, his eye darting up to Null; a slow creep in. "What's the signal?" is a close-up of the Noob. |
| The Noob's blown-out, faceted head | Roughness 0.58+, Specular IOR Level 0.25, coat down; head shaded smooth by angle (35 degrees) + weighted normals; the magenta rim (`null_key`) at 65% on his close-ups. |
| The Noob's stiff run | Spine forward (chest_lean 22, the whole body tipped 10 degrees from the feet), arms pumping from a forward bias (his Roblox arms have no elbow: the bend is in the swing), a 1 s panicked glance back over his shoulder. |
| Patch a white blob, lost on the split | His casing dimmed to 40% while flying (a gain on its colour), facing where he flies so his cyan screen reads; at the split he banks right and stays with the Noob, glancing back at Steve. |

## The seam with Ep8

- Ep8 hard-cuts into frame 1 of P1 (the claws through the membrane). `movie_ep08.py` builds the same world
  (`ep10_entrance.build`'s seed, trees and portal at (0, 5, 0)) and its 5B push-in ends on P1's first camera
  (P0 + (-3.5, -2.0, 1.9) looking at P0 + (0, -0.5, 2.4)) at 32 mm: shot 1A is held at 32 mm to match.
- **The storm is seen arriving in Ep8:** its sky blends from twilight into `STORM` (ep10_entrance's frame-1 sky)
  from the ignition to the reveal, and its sun ends on ep10_entrance's (71, 16, 1.5 violet). P1 keeps its published
  storm from frame 1: no jump at the cut.
- **Who is in frame:** Steve and the Noob stand in front of the portal from frame 1 (frozen as P2 opens them), Patch
  hovering just behind them between their heads; seen in P1's wide (1D) under the rising Null.
- REALITY 12% (Ep8's end): the meter holds, so the movie's meter stays hidden (it shows only on drops).
- Sound: P1's own soundtrack from its 0; Ep8's stone groan pre-laps the cut.

## Shots (chapter time, 24 fps; 16:9)

**P1: the entrance (0 - 7.08), published timing**
- 1A 0-1.75 Close beside the membrane: the claws through, feeling, gripping. 32 mm (Ep8 5B's lens and camera).
- 1B 1.75-3.45 Low, from the front: both claws strain, the rip (flash, shake). Lens x0.7.
- 1C 3.45-5.43 Close at the opening: the membrane, the face behind, the burst, "HI!" (4.1). 2.2 m nearer the portal
  than published (Steve and the Noob stand there now: never their backs in frame), lens x0.58.
- 1D 5.43-7.08 Wide, low, from the front-right (new place, 16 mm): Steve and the Noob in the mid-ground, Patch
  behind them, the rift tearing up and the whole of Null rising over them.

**P2: "Oh... My... God..." (7.08 - 13.60), published timing**
- 2A 7.08-10.68 Steve's face, side view from below; the words keyed by hand; lens x0.7 (the Noob's yellow soft at the
  edge of frame, the night beside him).
- 2B 10.68-12.03 Low at his feet: the slide back, the crouch. Lens x0.66.
- 2C 12.03-13.60 The Noob's face: "...Steve?"; Patch soft behind him; the rim down 35%, the new skin. Lens x0.7.

**P3: "RUN!" (13.60 - 27.12), re-paced (`episodes/movie_finale1_p3.json`)**
- 3A 13.60-15.97 The frozen two-shot from Null's side, a slow creep in: the Noob left (hunched guard), Steve right,
  Patch between and above; breathing; "On my signal... we split."
- 3B 15.97-17.25 Close on the Noob: "What's the signal?" (a small crash in).
- 3C 17.25-18.20 The shock, slow motion (the world at a fifth of its speed): low, up at Null's grin looming over
  them, specks hanging around the lens; ear ring, heartbeat, a sub drop.
- 3D 18.20-18.75 Close on Steve: his eyes slide to the Noob; "RUN!" (18.45), crash zoom.
- 3E 18.75-21.32 Hard cut: full speed at the camera, Null and the rift behind; the fill with them; Patch above
  between them; the Noob glances back (19.75-20.7). War drums.
- 3F 21.32-23.42 High and steep, held: the path forks at the boulder: Steve left, the Noob right, Patch banking right
  with him.
- 3G 23.42-25.02 Up at Null's face from his right (the Noob's side): looking down; flick left 23.72 (held 0.4 s);
  snap right 24.14, the grin into the lens; the chime.
- 3H 25.02-27.52 Wide, low, from ahead: Null banking down the right path after the Noob (right of frame), Steve small
  on the left path, ignored. The chapter ends here (FINALE 2/5 picks up).

## Second pass: the creator's notes of 2026-12-23 (preview v3)
Kept untouched (the creator locked them): no pickaxe, no pink floor slab, no lighting cliff, no dead delay after RUN!,
Patch readable in the sprint, the chase wide as an idea, the portal breach (0-6.5), Steve's trembling legs.

| Note | Done |
|---|---|
| Watermark, burned-in captions | Kept (pushed back): the creator's standing rules put @GLITCHBOUND2469 on every video and keep the captions in the movie (every chapter 0-8 has both). They are drawn at assembly (`movie_assemble.py`), not in the frames, so removing them movie-wide is one switch if the creator decides so. RUN! no longer runs onto the sprint (it ends at the cut). |
| Vignette on the overhead | 0.38 -> 0.1 on 3F only (`vignette()`); one broad soft light over the fork instead of the cold rim's circle. |
| Noob's checkerboard head, blown forehead | The Noob in solid matte plastic on every part (roughness 0.6, specular 0.25, no coat; the face plate's skin image flat), as FINALE 2/5 has him; smooth by angle + weighted normals stay. |
| Steve's pink face, white eyes | On his close shots (2A, 3A, 3D): Null's key x0.3, the rim x0.5, Null's head glow x0.3, the portal light x0.45, a cool fill from just above the camera (it was at the world origin in part 2). |
| White inner portal border (0-2) | The inner obsidian faces were burned by the portal's area light, as wide as the opening and 0.25 m out: narrowed to 55% and moved 0.9 m out. |
| Bushes on the split | Taken off both lanes after the forest grows (`world.py` `drop_trees`, `EXTRA_DROP`): the rest of the forest is unchanged (a keep-clear would have reshuffled every tree). |
| Noob's plank run, owl neck | The body's tilt was backwards (it cancelled the spine's lean): now 6 degrees forward from the feet plus 8 in the spine; arms pump forward/back only (the Noob is an R6 rig: no elbows, so the bend is in the swing); the glance back is 25 degrees of shoulders plus 32 of head, 19.95-20.55. |
| Null's taffy body, detached head (3H) | His whole body surges down the right lane (yaw 16, lean 14, a short surge), arms in at his sides, head level on his shoulders; the orbit trails hidden every frame. The camera stays on 3H's first framing, which FINALE 2/5's first shot (0A) continues. |
| Patch missing (1D, 3H) | 1D: up beside them and turned to us (his screen reads at that size). 3H: frantic at the Noob's side, a little ahead. |
| Noob slow in 3H | The run is 4.11 m/s (was 3.6): the cut into the sprint is 0.35 s later and they still reach the fork on time. |
| Same Noob close-up twice | 3B is a tight side-3/4 from Steve's side, his eyes darting to Steve; Patch moved clear of his ear in 2C; both mouths now follow his voice (the scared face held them open). |
| Frozen plan shot, Patch's white screen | Patch's screen glass matte (it mirrored Null's pink key); the Noob in a hunched ready stance, breathing; Steve's eyes flick to the Noob on "we split". |
| Null's left glance too wide | -28 degrees (his eyes and grin stay to us), held 0.42 s, snap to +35 (24.14), the grin full by 24.52 and held 0.5 s before the cut. |
| RUN! close-up | Held 0.35 s longer (the cut at RUN!+0.65, 19.10), a wide-open scream mouth; the sound re-timed with it (`episodes/movie_finale1_p3.json`), everything after on its old time. |
| Ground-fracture transition | At FINALE 2/5's frame 1: its P0 "the rip" (`movie_finale2.py`) already picks up 3H in this forest and tears the ground. |

Shot times after this pass: 3D 18.20-19.10, 3E 19.10-21.32 (the rest unchanged).

## What FINALE 2/5 picks up
Steve on the left path (about x -10, y -39 at 27.52), the Noob on the right (x +10.4) with Patch at his side, Null
surging after him (neck near (4, -25), yaw 16, lean 14, head level), the war drums and Null's drone hard-ended at
27.12 s. 3H's camera is unchanged. **FINALE 2/5's P0 calls this file's `apply()` for the characters**: after this
pass the runners are about 4.5 m further down the lanes and Null stands upright, so 2/5's P0 must be checked (and
re-rendered) once it merges this branch.
