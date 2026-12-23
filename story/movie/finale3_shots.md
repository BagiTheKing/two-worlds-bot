# The movie: FINALE 3/5 (16:9), shot by shot

Source: the published Short "FINALE 3/5" = parts 7-9 (`preview-ep10_p7_reveal` run 43191695297, 13.00 s;
`preview-ep10_p8_sorry` run 43191735988, 8.51 s; `preview-ep10_p9_death` run 43343168704, 16.21 s), studied at 4
frames a second (`tools/review_part.py --every 0.25`). In the Short P8 starts at 13.0 and P9 at 21.5: the creator's
times for the published Short (the sci-fi warble at 0:00, the "bubbling chatter and cartoon pop" at 0:26-0:28 = P9
4.5-6.5, the "horizontal lines" at 0:28-0:31 and 0:38 = P9's explosion wide and its fall) are the Short's.

**The creator's blueprint (2026-11-30)** re-paces the chapter to ~52 s in 13 shots, with a continuity lock at the end
of 2/5, the technical fixes (fireflies, the eye rim, the boxy head, the tear, the pale cells, the cage edges, the
staggered :( cascade, the skybox seam, the debris, Null's head) and a new sound design. It is the spec: every shot
below is the creator's, with how it is built.

Sound: one chapter build, `episodes/movie_finale3.json` (beats `s1`..`s13`), the published takes lifted from the three
published mixes (`movie/finale3_published`, `tools/movie_finale3_voices.py`), one new line (Steve's VO "...you left
them behind.", `new_take`), built locally by `tools/movie_finale3_local_sound.py` (the new line stood in until the CI
voices run records it). Renderer `src/lookdev/movie_finale3.py`.

## What changed against the published parts

| Published | 3/5 |
|---|---|
| P7 opens on both HANGING from the stub's face (Steve's arm stuck up) | They stand on the bridge's wooden stub (the creator: "horizontal wooden Minecraft bridge"), Steve upright left-of-centre, the Noob crouched 1 m to his right, Patch forward-right 3/4 to camera, Null's swarm 12-15 m across the abyss in front. |
| Patch "No, look at what he is made of..." with a playful warble | Same take, Patch's machine voice (as in 2/5), HPF; the warble deleted; he darts in and fires a translucent cyan scan plane. |
| A flying foreground block on the swarm shot; thick blue scan stripes | Deleted; a thin translucent wireframe scan sheet (alpha ~0.15, a bright edge, one scan line) sweeping down over the swarm, the copies' faces glowing yellow inside him (3.0 s held). |
| Steve's red-washed close-ups, shouted line | Twilight key, cyan/violet bounce; the take kept, 3 dB down, air +1.5 dB at 6-8 kHz, the shout's 1.5-2 kHz -2 dB. |
| The eye dive: polygonal eye rim, fireflies in the tunnel | Subdivided eye opening (smooth oval rim), denoised (OIDN, albedo + normal, accurate), clamping direct 10 / indirect 3, tunnel cubes' roughness 0.26, 160 samples on the tunnel frames. |
| "...Every time you respawned..." then the dome of heads saying "Hi!" | Steve's VO "...you left them behind." (new line) fading into a hollow echo as we enter the pupil; the "Hi!" chorus is gone (Shot 6 is quiet: piano, room tone). |
| 3-4 pale white heads in the centre of the grid | Every head the same yellow Noob skin; distant cages darkened by depth (camera Z). Magenta cage edges emissive (#FF33CC, 1.8), 0.008 m bevel. |
| P8: the tear as a glowing yellow-white ring that vanishes mid-cheek | A refractive water drop (transmission 1, IOR 1.333, roughness 0.03, no emission) swelling at the lower lid, sliding down the cheek (shrinkwrapped 4 mm off it) to the jaw, dropping out of frame. |
| "I never came back for you guys... sorry." one breath | Same take, split at its own gap: a 0.6 s pause, a faint breath, "...Sorry." 3 dB softer, rolled off above 5 kHz; his head dips 5 degrees on it; eight mouth shapes; inner brows up the whole time. |
| P9: cells crying all at once | The :) -> :| -> :( cascade in five rings from the centre (offsets 0, 5, 10, 16, 22 frames), a blink and a 3 degree head drop with each; a chime shimmer per ring under one low piano chord. |
| Null's glitch shot: bubbling chatter, a pop, a hard horizon line behind his head | Overloaded digital screech, metallic groan, a sub bending 40 -> 120 Hz; the mouth tears in stepped glitches (31.5-32.5) and snaps to :( (33.0); magenta cracks across his skull; dark cubes ripping off in rings. The world's sky is one gradient (no plane, no seam). |
| Steve's red close-up reused for the blast | A new shot: Steve and the Noob on the bridge, a white-violet flash swelling from screen-right; Steve squints, turns his head, throws his right forearm up and pulls the Noob down by the shoulder; 0.2 s of dead silence on the flash. |
| The explosion: a flat white rectangle for 3 s, flat black "snow", the head through the island's grass, the sky seam | The flash peaks for 4 frames (800 -> 120); 60 medium dark voxel chunks (0.15-0.35 m, motion blur 0.35) and 120 small magenta/dark embers, nothing within 2.5 m of the lens; the head blown backward 2 m clear of the island edge; a volume fog in the abyss. |
| The fall: a flat purple floor line, the head's top pinched (UV bullseye), a Shorts end card | No floor (the world shader's gradient into a deep purple-black, the volume fog); the head's checker in object space (box mapping), the face decal projected on the front only; no end card. A new beat before it: the trio at the splintered edge, looking down. |

## The seam with 2/5 (the creator's continuity lock)
**v5 (2026-12-18).** 2/5 v2 (the 2/5 chat) re-staged its own ending: Steve and the Noob end standing on the grass
past the stub's fences, Steve at (7.6, -26.95, 11), the Noob on his right at (8.6, -24.5, 11), Patch at Steve's
left; 2/5 v2's last frame is a close-up of Steve's smirk. 3/5 opens there (`POS` in the renderer), so the 2/5
seam module (`src/lookdev/movie_finale3_seam.py`, v1-v4) is obsolete: kept, not used. That also took the Noob off
the fence post (the creator's 0:00 clipping). Shot 1's camera is out over the chasm in front of them (Null behind
the lens); Patch darts in to Steve's left (`PATCH_S1`), clear of the Noob. For the ledge (shot 12) they walk up
onto the stub's planks during shot 11 (`walk_to_edge`; the Noob round the rail's end), to `EDGE`: Steve
(3.55, -27.4), the Noob (3.55, -25.88), 0.3 m clear between them, arms in.

**The end, and 4/5.** The creator ends 3/5 on the trio at the splintered edge and Null's head sinking into the
abyss (no hang). P10-P11 (FINALE 4/5) open on them hanging from the stub's face (Episode 0's hang): 4/5 must put
them over the edge on screen (the splintered edge giving way under them as the shock's last tremor reaches the
bridge, say). Noted for 4/5. The drone (`abyss`) runs open into 4/5.

## Shots (chapter time, 24 fps; 16:9)

**v6 timing (49.3 s):** the creator asked for a 1.0-1.2 s hold on the grid after the last faces drop (they finish
~s8+0.95), so shot 8 is 27.0-29.1, and from shot 9 on: 9 29.1-33.6, 10 33.6-35.1 (the flash's peak 34.9), 11
35.1-40.1, 12 40.1-42.6, 13 42.6-49.3 ("You weren't supposed to survive." 44.0-46.9; the head gone ~48.7, a 0.6 s
empty tail). The times below are v1-v4's (52.0 s) where they differ.

**v5 looks (the creator's notes on v4, 2026-12-18):** no watermark, no captions, no vignette (the timeline's
`assemble` block); 2/5 v2's island look (`look_fixes`, `face_light`, `grade_finish`: the Noob matte, no salmon
wash on Steve, Null's trail curves off); dither 1.5 (render) plus a +-1.5/255 triangular dither in the finish; the
haze's depth blurred on the close-ups (shots 2, 4, 7, 10: the mist pass isn't depth-of-field blurred, so leaves
printed sharp lilac cutouts). The Noob's eyes: dark glossy (the eye gain 0.26, glossy 0.2), the mirror only 10.95-
the dive and 19.55-20.0. Blinks shut fully (`both_open` 0.0; 0.05 left a white slit); Steve's eyes squeezed shut at
the flash's whitest. Patch's beam thin (radius 0.55, Fresnel edges), the scan sheet soft (no grid, no white ring),
the shockwave a translucent magenta-violet Fresnel torus fading over 2.2 s. The apology: mouth shapes per sound
(`APOLOGY_VIS`), a head tremble, blinks; the tear fades at the jaw (24.0). Shot 12: the obby island 7 m back for
that shot and violet haze on the far cliff (it sat "1 m in front of their noses"); v6 films it from high behind
them looking down into the abyss (the far wall out of the frame, Null's head falling in it), footsteps on the planks.
v6 also: Steve turns to his RIGHT to the Noob in shot 4 (positive `head_turn` is his left); his right forearm across
his eyes at the flash after a beat of alarm; the shockwave additive (an Add shader: it never occludes); the haze's
depth on the wides min-filtered and softened with the sky's own depth kept (a plain blur haloed the figures).

1. **0-3.5 Patch interrupts.** 35 mm medium two-shot on the planks (Steve left third, Patch right-foreground 3/4 to
   camera, the Noob soft behind-right), handheld micro-drift. Steve's smirk from 2/5. Patch darts into frame, eye
   narrowed, fires a translucent cyan wireframe scan plane forward-right across the chasm (Null off right).
   Patch: "No. Look at what he is made of." (0.25-3.23). Whir, a low deep scan; no warble.
2. **3.5-5.0 Steve's confusion.** 55 mm close-up, cool twilight rim, soft cyan from the beam. The smirk fades, brows
   knit, eyes shift right along the beam; a breath, a 3-frame blink. Tense synth drone rising, the swarm's hum.
3. **5.0-8.0 The swarm reveal.** 32 mm wide low angle across the chasm at Null's torso, a smooth 1.5 m push-in. The
   thin scan sheet (alpha 0.15) sweeps top to bottom; dozens of tiny glowing yellow Noob faces packed in his dark
   cubes. Sonar ping; a buried chorus of distorted giggles.
4. **8.0-10.5 Steve's realization.** 65 mm tight close-up, twilight, a violet bounce from Null. Jaw drops, eyes
   widen, whip to the Noob. Steve: "Noob... that IS you! Every time you respawned..." (8.15-12.16, runs into 5).
5. **10.5-15.5 The eye dive.** One push 50 -> 85 mm: the Noob's head left of centre (10.5-12.0), his glossy right
   eye with Null's swarm in it (12.0-13.5), through the pupil (13.5-15.5) into the dark cube tunnel (smooth eye rim;
   no fireflies), the prison grid ahead. Steve VO "...you left them behind." (12.5, fading into an echo). The piano
   comes in at 13.5.
6. **15.5-20.0 The trapped copies.** 28 mm creeping dolly in (15.5-18.0), then back out through the tunnel and the
   eye (18.0-20.0). Hundreds of magenta wireframe cages in black, every head yellow, frozen :) smiles, bobbing out of
   sync (+-2 degrees). Solo piano, crystalline room tone.
7. **20.0-27.0 The apology and the tear.** 65 mm close-up of the Noob on the bridge, warm side key, blurred planks,
   3% creep in. Out of the eye (20.0-21.0); a 4-frame blink (21.5); the tear swells and rolls down to the chin and
   off (22.0-26.0). Noob: "I never came back for you guys..." (22.2-24.14) 0.6 s "...Sorry." (24.74-25.38), the head
   dipping 5 degrees.
8. **27.0-30.5 The copies stop smiling.** 35 mm inside the grid (Shot 6's light). The ring cascade (1.2 s): blink,
   :) -> :| -> :(, a 3 degree drop. One low piano chord; a chime shimmer per ring.
9. **30.5-35.0 Null's meltdown.** 32 mm low angle on his checkerboard head over the Obby pillars, the shake ramping.
   The mouth spasms in stepped glitches (31.5-32.5), snaps to :( (33.0); dark cubes rip off his torso in rings;
   magenta cracks across his skull. Overload rising.
10. **35.0-36.5 Steve shields.** 50 mm medium close-up, Steve and the Noob on the bridge. A white-violet flash swells
    from screen-right; Steve squints, turns his head, right forearm up across his forehead (110 degree elbow over 5
    frames), leaning back 10 degrees, his left hand pulling the Noob down by the shoulder. Dead silence 36.3-36.5.
11. **36.5-41.5 The explosion.** 24 mm sweeping wide of the floating islands in one continuous purple-indigo sky. A
    magenta-white shockwave ring across the chasm; Null's body blown into depth-graded voxel debris; his head blasted
    backward, tumbling 2 m clear of the island edge. Sub-bass detonation, shattering voxels echoing.
12. **41.5-44.0 The ledge.** 35 mm rear 3/4 over Steve, the Noob and Patch stepping up to the splintered edge,
    peering down; embers drifting up past them. Tinnitus ring, abyss wind.
13. **44.0-52.0 Null sinks.** 40 mm high angle tracking down on his tumbling head sinking into purple-black fog (no
    floor line, no pinch), his eyes dimming; "You weren't supposed to survive." (45.4-48.3, a 3.5 s abyss reverb);
    the head gone into the mist by ~50.5, held 1.5 s. The sub-drone carries over the cut into 4/5.

REALITY 12% throughout (no drop): the meter stays hidden.
