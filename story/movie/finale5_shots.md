# The movie: FINALE 5/5 (16:9), shot by shot

Source: the published Short "FINALE 5/5" = parts 13-14 (`preview-ep10_p13_patch` run 43320185475, 15.33 s;
`preview-ep10_p14_end` run 43320198493, 36.67 s), studied at 2 frames a second. In the Short P14 starts at ~14.7 s: the
creator's times in the blueprint's section 1 are the Short's.

**The creator's blueprint (2026-12-02)** is the spec, saved word for word in
`story/movie/finale5_blueprint_2026-12-02.md`: a continuity lock with the end of 4/5, 8 shots in ~62 s, then the end
credits; the Blender fixes (Patch's grips, the rescue's physics, the landing, stray geometry, the leaf fringe, the
Noob's head and mouth, the duck, Null's stinger) and the sound.

Sound: one chapter build, `episodes/movie_finale5.json` (beats `s1`..`s8`, `s2_catch`, `s3_land`, `s5_hug`,
`s8_flip`, `credits`), the published takes in `movie/finale5_published` (`tools/movie_finale5_voices.py`), built by
`tools/movie_finale5_local_sound.py`, the folder by `tools/movie_finale5_join.py` (`movie/finale5`, 75.4 s: 62.0 s of
picture, 1 s of black silence, the credits to 75.4). No new line. Renderer `src/lookdev/movie_finale5.py`; the 4/5 seam
`src/lookdev/movie_finale5_seam.py`.

## The seam with 4/5 (the creator's continuity lock)

The blueprint changes 4/5's end: **4/5's shot 9 (47.5-52.4: Steve standing alone in the clearing) is replaced** by
Steve still clinging to the restored wooden ledge (the bridge's stub, now in the morning sun), looking down in horror as
the Noob's glowing, unconscious silhouette falls toward the cherry trees far below; Patch hovering beside the ledge.
4/5's chat owns 4/5's renderer, so the replacement shot is rendered from 5/5's own scene by
`src/lookdev/movie_finale5_seam.py` (5/5's clock run from -4.9 s to 0: the same set, light, positions and motion as
5/5's first frame), over 4/5's preview by range (`reuse_run_id` = 4/5's run, `new_range=47.5-52.4`,
`movie_id=movie_finale4_seam`), as 3/5 did for 2/5's end. 4/5's chat: take this shot (or the file) into 4/5 when it is
re-rendered; 4/5's sound for 47.5-52.4 (the restoration fading, a breeze) is kept.

**One geography for both** (world z: the island's deck is at 11):
- The island floats where it was; the restored world (part 12's world, `build_world` seed 7) lies under it, turned
  180 degrees and lowered 44 m (`WORLD5`), so that:
  - its big cherry grove lies under the chasm where the Noob fell (his fall line x -0.85, y -27.9): the catch is just
    above the pink canopy (canopy top ~z -35);
  - its flat open clearing (no plant, no tree within 2.5 m) is out in front of the island's rim (-y), in open sun:
    the landing, the reunion, the duck, the hill;
  - the morning sun is from -y (azimuth 205, 28 deg up), so the island's shadow falls away behind it.
- No hang appears from nowhere: in 4/5 Steve dived flat on the planks with his arm over the edge; the restoration's
  shock tipped him over it and he caught the ledge (4/5's seam shot shows him already hanging, both hands on the
  edge of the planks, his front 0.25 m clear of the stub's face).
- The Noob: the cube went into him in the light (4/5); he is unconscious, eyes closed, glowing faintly, falling slowly
  (the light carried him: 1.5 m/s) then faster (4.5 m/s) as the glow fades.
- Patch: beside Steve's shoulder at the ledge (where 4/5 left him), over the drop.
- REALITY: back to normal, the meter stays hidden. Steve has no pickaxe; the Noob's BTools are put away.

## Every creator note and its fix

| Published (the creator's diagnosis) | 5/5 |
|---|---|
| A giant lime-yellow slab across the frame at 0:02.67 (an obby block at the camera) | The dive camera's path is checked against the island and the obby half (no part within 1.5 m of the lens); the obby half stays where it is, out of the shot. |
| Floating terrain/tree chunks in the sky at 0:14.67-0:16 | The restored world is whole (the restore band at full radius, no chunk mid-rise) and lies under the island; no stray island pieces. |
| Patch's pincers on the Noob's bald skull and in Steve's hair; carried by their heads | The Noob is held by the back of his collar/upper back (the claw at the top of his back, measured on his torso), never his head; Steve holds Patch's left wrist with his own right hand (his elbow bent ~25 deg overhead), his left arm down at his side. |
| The Noob rigid like a plank, Steve's arms locked up by his ears | The catch whips the Noob's legs forward under Patch (6 frames), then a damped pendulum (+-12 deg) with trailing limbs from the wind; Steve dangles from one arm, legs swinging, relieved and panting. |
| The Noob clipping through the cliff while Steve is grabbed | Patch's climb runs 1.5-2 m out from the cliff face (the Noob 3.8 m from it). |
| A 180-degree snap on landing; Steve inside a cherry bush | Both land on open grass facing each other; the release keeps the exact facing at touchdown and turns them over 10 frames; the landing spot is ray-cast clear of leaves (2.5 m). |
| The frightened frown on "...So. I'm back?" / "...Technically, a bridge."; faceted head; neon eye spheres; black leaf fringe | 4/5's matte smooth head and dimmed eye mirror; the mouth kept a soft smile while he talks (no down-curved key); no emissive props near (the cube, the obby neon are gone from these frames); Cycles' transparent bounces raised to 32. |
| Steve statue-still under a heavy vignette | Steve breathes, blinks, lifts his brows, exhales a laugh-sigh, points back at the cliff; the vignette off over shots 1-6 (`vignette_off`). |
| The duck: a plank dive, straight arms through it, its beak in Steve's chest | The duck 0.40 m long, seen waddling out from behind flowers first; the Noob bends at the hips and knees (a crouch), arms angled in from the shoulder (his rig has no elbows) cradling its sides against his own chest; Steve 1.4 m away; the beak turned up and sideways. |
| Frozen smiles during the question; Steve staring into the lens; the Noob's arm over Steve's shoulder | Sitting on the hill side by side 0.9 m apart; Steve looks at the valley, then at them; Patch's ^ softens to his square eye; the Noob's smile fades to a quiet face, he looks at his hands, then the horizon. |
| The whip-pan past the Noob into black sky and blank grass | A slow crane down through the grass past a hairline magenta crack under a petal, into the dark purple void. |
| Null's face motionless 15 s; the UV pinch; cubes across his mouth; the Shorts prompt | The checker from object space (no pinch); his face drawing redrawn every frame: the frown's pixels open and shudder in stepped frames on each syllable, emission flickering 2.5-5; magenta cracks flicker behind his eyes; the void cubes kept out of a sphere 1.35x his head's radius and out of the lens-to-head cylinder; the frown snaps through 2 glitch frames into the wide :) for 12 frames, hard cut to black. No SEASON 2 card; end credits after a second of black. |
| The arcade chase synth, cartoon yells, boings | Removed: the `rescue` cue (strings ostinato, timpani, horns, a cymbal into a D major tutti on the catch), thrusters, servos, a metallic snap-catch, wind; then the `meadow_warm` cue (nylon guitar, piano) trailing to one cello note before the question. |

The watermark: the blueprint lists "@GLITCHBOUND2469" with the Shorts clutter. The movie's assembly puts the
watermark on every frame of every chapter (the creator's standing note); it is kept so the chapters match. One line in
`src/movie_assemble.py` drops it if the creator wants it gone from the whole movie.

## Shots (chapter time, 24 fps; 16:9)

0. (4/5's 47.5-52.4, the seam) **A** 47.5-49.6: a 28 mm crane rising up the stub's cliff out of the gold light, the
   last of the restoration's glow fading across the valley far below; Steve hanging from the planks by both hands.
   **B** 49.6-52.4: 35 mm high over his shoulder, looking straight down past his dangling legs: the Noob's glowing
   silhouette far below, falling toward the cherry trees; Patch beside the ledge in frame right.
1. **0-3.0 Patch's resolve.** 50 mm MCU on Patch beside the ledge, the bright morning sky and drifting petals behind.
   His eye narrows into a glowing bar; "I will not allow this." (0.6); the vents under him flare, blue exhaust; he
   banks steeply down (2.4).
2. **3.0-9.0 The dive and the catch.** 2A (3.0-4.3) 28 mm high follow-cam diving past Steve on the ledge, down into the
   sunlit valley. 2B (4.3-9.0) 35 mm side-tracking beside Patch and the falling Noob: the panels open and two arms
   unfold (4.4-5.6, cyan joints); he swoops under him and the right claw closes on the back of his collar (6.5); the
   Noob's legs whip forward, arms and legs trailing; they pull out of the dive just above the pink canopy.
3. **9.0-15.0 Steve, and the landing.** 3A (9.0-10.6) 32 mm low at the stub as Patch rockets up past it, the Noob
   dangling 3.8 m clear of the cliff; Patch's left arm reaches down by the ledge and Steve grabs the wrist (9.9).
   3B (10.6-15.0) 28 mm wide orbit as Patch carries them out over the meadow, both swinging like pendulums, to the open
   clearing in the sun; they touch down on their feet facing each other (13.8); the arms fold back in; a tired puff.
4. **15.0-25.0 The reunion.** 4A 55 mm on the Noob (sunlit trees soft behind): he looks at his hands, pats his chest,
   looks up: "...So. I'm back?" (16.2). 4B 55 mm on Steve: brows up, a shaky laugh-sigh, pointing back at the cliff:
   "You jumped off a cliff." (19.6). 4A: a tilt of the head, a cheeky grin: "...Technically, a bridge." (22.4).
5. **25.0-33.0 The duck.** 5A (25.0-27.0) 35 mm low in the grass: the yellow duck waddles out from behind the flowers,
   quack. 5B (27.0-33.0) 32 mm three-shot: Steve left, the Noob centre-right, Patch between them above; the Noob's eyes
   light up, he crouches, scoops the duck to his chest: "MY DUCK!" (28.0); Steve laughs; Patch floats forward, his eye
   a ^: "We did it, guys." (30.6).
6. **33.0-43.0 The quiet question.** 35 mm golden two-shot on the hill over the valley: Steve left third leaning back
   on his hands, the Noob centre-right with the duck on his lap, Patch above right. Steve looks at the valley, then at
   them, his smile fading: "What do you think happens to Null... in the void?" (35.5); Patch's eye back to its square;
   the Noob's smile fades, he looks at his hands, then the horizon: "What do you think happens to anyone in the void?"
   (39.6).
7. **43.0-47.0 Into the abyss.** A slow vertical crane down through the grass by them, past a hairline magenta-black
   crack under a petal, into the dark purple emptiness (46.5).
8. **47.0-62.0 Null survives.** 45 mm dead-centred slow push-in through violet fog onto Null's head; drifting void
   cubes in depth, never across his face; "All I wanted was to fix this world." (49.0) / "I'll be back." (54.0) /
   "And next time, I'll finish it." (57.2): his mouth's pixels open and shudder on each syllable, magenta cracks
   behind his eyes; hold 0.6 s; the frown snaps through 2 glitch frames into a wide glowing :) (61.5) for 12 frames;
   hard cut to black (62.0).
9. **62.0-75.4 End credits.** One second of black silence, then a clean credits crawl on black (the guitar theme).

## v3: the new staging (2026-12-24, made while the creator slept)

Same story, same lines, same takes, same length (75.4 s); the picture is staged again to the level of Ep0 and Finale 1/5.
Renderer `src/lookdev/movie_finale5.py`; the shot keys are at its `T[...]` table.

| Shot | Seconds | What we see |
|---|---|---|
| S0A, S0B | -4.9 to 0 (in 4/5's file) | 4/5's last shot, filmed from this scene: Steve on the ledge, Patch, the Noob falling (untouched) |
| S1 | 0-3 | from over the drop: Patch says his line (drawn back on "I will", a punch on NOT), winds up and dives past Steve |
| S2A | 3-4.3 | straight down on the falling Noob, Patch diving at him |
| S2B | 4.3-9 | the chase camera swoops round the two of them; the catch; he hangs asleep, then stirs |
| S3A, S3B, S3C | 9-10.7, -12.8, -15 | up to Steve and the grab; the flight from the front, both faces, the chasm falling away behind; the landing seen from the grass |
| S4 | 15-25 | the reunion: he looks at his hands; close shots on the lines |
| S5A, S5B, S5C | 25-27, -29.85, -33 | the duck comes out of the flowers; the pick-up and the hug, whole bodies; the three of them |
| S6A, S6B, S6C | 33-35.2, -39.1, -43 | the hilltop above the lake, late golden light: wide from a front three-quarter (both faces, whole bodies, Patch above), the two of them, close on the Noob |
| S7 | 43-47 | the petal, the torn crack, the camera drops through it |
| S8 | 47-62 | Null: his eyes light first, then the face |

What it taught us:
- The duck had been walking and sitting tail-first in every shot of v2: its model faces the other way.
- Null's face image was read as one colour channel, so it drew at a fifth of its strength: use all three.
- Leaves that block a set-up are left out of a copy of the mesh for those shots only (`open_view`), and put back after.
- Haze comes straight from the mist pass; blending it through the alpha gives pale outlines.
- A blink never lands on a cut (two did: 35.25 and 39.15).
- The bed under the lines is one flat level per exchange: `"bed": "flat"` in the episode (`flat_under`, `src/audio.py`).
  The older `keep_under` still ducks word by word; the chapters already approved keep it.
- Patch dived looking at the sky: his pitch is + for screen down. Check a dive from the side, not only from above.
- Gemini's critique of v2 (30-odd findings, 18 rejected on the frames by its own second look): kept Patch's flat line,
  the feet turning on the grass, the weightless crouch and Null's even cracks; the rest was gone with the new staging.
- `tools/dualforge/bench.py` can list every frame's positions without rendering (`"motion": [a, b]`): it finds jumps.

Round 2 (the reviewer's 13 findings on the first full v3 render):
- A flight filmed from behind loses its story: film a rescue from the front, flying backwards, so the faces and what
  they escape are both in the frame.
- Every arm move on one eased curve per limb; a pose chosen by `if t < x` snaps on that frame. A script that lists the
  pose angles frame by frame (no render, seconds) finds every snap over 13 degrees.
- A character who talks also moves: a head accent on each stressed word, a gesture, a lean, a blink inside the line.
- Steve's upper lids at `both_to` > 0.2 with `bb_raise` 1.0 read as anger: relief is lids at -0.1, brows 0.6, inner ends up.
- Eyes go to who is spoken to (`both_px` + = toward his own left), never the lens.
- `rbx_*` parts (the other island) hang close to the lens in S3A and S3B: hidden for those two shots.
- The Roblox plastic draws studs: half under the duck's wing they looked like a second face. The duck has its own plastic.
- `sun_air`: golden haze and light shafts from the mist pass (S3B, S6A). `fall_bits`: the violet pixels rushing past.
- Low sounds (under 150 Hz) are silent on a phone: the void's drone has a `body`, the slam a growl and a clang above it.

Round 3 (the reviewer's 8 findings on v3b):
- Turn a hanging pair so their faces pass the lens, not their backs: choose the turn's direction from the camera.
- A hand held by a claw is measured onto it every frame, and the claw rises while they sink, so the feet meet the grass.
- A thing picked up goes up WITH the hands: hands open, close, then it moves by their midpoint. Never on its own curve.
- Hill wides from behind show a dirt block and backs. Test four cameras on one bench sheet before choosing.
- Patch keeps one hover place through all the set-ups of a scene, or he teleports at the cut.
- Someone who listens or thinks still breathes, looks down, looks up. Frame a close-up so the caption misses faces.
- Outside critique is checked against the frames and the sound's levels before anything is changed: of 33 points on v3b,
  20 were withdrawn on the frames, and the "tick" after "back" was the word's own K.

Rounds 4 and 5:
- Two carried figures who turn 180 degrees swap sides for a fixed lens. Cut before one passes behind the other, and let
  the next lens swing round with them (`s3b_swing`); then check each face again for every frame of the swing.
- `if x > 0.5: pose = sin(...)` pops: fade every added sway in from zero.
- One scene, one light: the haze and grade go on every set-up of the hill, not on the wide alone.
- A close-up that follows a nodding head drags the frame onto the caption: hold a fixed point.
- Known and left: the Noob's quick turn with no step (14.0-14.3), out of frame 4.13-4.29, mauve on Patch's screen
  (0.8-1.2), the music bed's dip and 9 dB rise at the 43.0 cut.
