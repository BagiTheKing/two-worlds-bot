# The movie: FINALE 2/5 (16:9), shot by shot

Source: the published Short "The Noob Built His Way Out... Into a Trap (FINALE 2/5)" = parts 4-6
(`preview-ep10_p4_build` run 43059138198, 8.60 s; `preview-ep10_p5_dejavu` run 43100168392, 12.27 s;
`preview-ep10_p6_fall` run 43324335673, 14.09 s), studied at 4 frames a second. In the Short, P5 starts at 8.6 and
P6 at 20.87: the creator's times below are the Short's.

Sound: one chapter build, `episodes/movie_finale2.json` (the published takes lifted from the three published mixes:
`movie/finale2_published`; Patch's line a new take), joined into `movie/finale2` by `tools/movie_finale2_join.py`
(38.31 s). Renderer `src/lookdev/movie_finale2.py` (one renderer, each part's published scene built when its frames
come up).

## The creator's notes (2026-11-29), and what is done

| Note | Fix |
|---|---|
| 1/5 ends in one night forest; 2/5 opens cold on floating islands over a purple void | A new 3 s opening, **P0 "the rip"**, in 1/5's own set, picking up its last wide: Null's surge flares, the ground tears open along the fork between the two paths, the Noob's side breaks off and drops into a glowing violet chasm. As it goes from under him his hand flashes blue: **the BTools come back** (Roblox code bleeding into Minecraft through Null's surge: the tool he lost in Ep6 glitches back into his fist, selection box and all) and he snaps an obby chunk into existence under his feet across the chasm. A crane up over the gap: Steve's side and the Noob's falling half, mist below. P4 then opens on him running over his own parts. |
| Steve "teleports" onto the Roblox bridge (P5 end -> P6 start) | P6's wake-up is staged on the **old oak bridge**: Steve stands at its edge where P5 left him, the Noob sprints off his rainbow bridge onto the planks and grabs him. The rainbow behind the Noob is what gets deleted first. |
| "412 times" reads as calm knowledge, not Ep7's "How many times have we done this?" | Visual, no new line: on "I am running!" (chapter 13.9 / Short 0:11.0) a cut to Steve: he flinches, clutches his head with both hands, eyes squeezed, as the memories slam back; "I went through it all..." comes out of that. |
| Patch's discovery unseen | A 0.75 s beat after his line (sound) and a ~1.1 s cutaway from "Look!": Null out in the void, Patch's cyan scan grid sweeping over his body (what he found stays P7's reveal). Steve then shoves Patch's beam aside with his free hand on "I've seen enough." |
| Steve delivers the ending flat on his back, arm stuck up | The published shot read as "lying" because the camera was rolled 90 degrees against the stub. Now: level horizon; they hit the stub's lip and Steve **hauls himself up onto his forearm/elbow** on the planks, chest on the edge, legs over the void, the Noob holding on beside him; his brows harden and he looks across the void at Null for the smirk. |
| Faces clipping on the wake-up | The Noob stops 0.3 m from Steve and takes him by the shoulders (hands on the shoulders, arms outside his body); the shake is a small push-pull, Steve's lean held under 8 degrees (no falling board). |
| Gizmo clutter over the Noob's face 0:00.5-2.5 | Gizmo handles at 65% size; the parts being dragged are kept off his head (offset screen-left/right of him in each camera); the tall yellow pillar at 0:02.5 moved left so it no longer stands on his head. |
| Patch sideways over the Noob, beam into the sky | Patch moved out to the side of the frame, turned 3/4 to camera (his screen reads), his beam aimed at Null in the void (seen in frame). |
| 90-degree landing camera, ghosting, the salmon block | The landing shot is level (no roll), motion blur shutter down on it (no double exposure); the stray pink/salmon block hidden; their jump with bent knees (tucked), not straight-legged. |
| The 412 flashback looks like a render crash | The ghost-Noob split and the heavy RGB smear are gone. Four crisp 0.8 s memory flashes, desaturated, a dark vignette, light grain and faint scanlines: (1) a past Noob falling off the bridge into the void, from above; (2) Steve's hand reaching and missing the Noob's; (3) another loop's Noob (the old plastic one) running at us on the rainbow; (4) Steve alone at night stacking obsidian: the trap, the first portal. Steve's face between them, the camera creeping in, "412 times." on his face. |
| Flat purple void, smear on the aerial (P4 C) | Patch's view: no whip pans (a smooth crane), the same low violet sunset key as the over-the-shoulder shot (from the side, warm), drifting violet mist and floating voxel debris below the islands. |
| Black rectangle on the bridge in front of Steve (P4 D) | It was the old bridge's missing deck block where the two bridges meet (the lip): filled with planks. |
| The Noob's boxy head shading | The 1/5 fix for every Finale shot: roughness 0.58, specular 0.25, coat down, smooth by angle + weighted normals, on every part. |
| Chiptune under Null | `void_surge` (new cue): heavy taikos on a slow war pattern, toms, a low anvil clang a bar, a sub-bass rising and distorting over P0-P4, a glitch storm on top. P6's chase is a faster `void_surge` up to the catch, then dead air and Null's drone. |
| Cartoon SFX | The eye-zoom pop and the bridge "ding" (P4) -> a riser into a low brass hit on the cut to Steve; the zip-pop out of "412 times" -> a short riser into dead air; the scan whistle after "Look!" -> a deep pulsing scan and a low brass hit on the cutaway; the deletion pops -> erase sounds; "punch" on Steve's yell -> a low brass hit. |
| Patch's casual "Oh my gosh..." | New take: "Wait... how did I miss this?! Look!" (urgent), on Patch's machine voice (`fx: patch`, as in Ep4-8; his "This is bad." gets the same voice). Caption: "Wait—how did I miss this?! Look!". |

## The seam with 1/5
1/5 ends (27.12) on the wide of Null banking down the right path after the Noob: Steve on the left path (x -9,
y -31), the Noob on the right (x +9) with Patch, the boulder at (0, -19), war drums and the drone hard-ended. P0
starts in that set from the same side, a beat later (a low brass hit and the rip on the cut, so the hard end of the
drums is answered at once). Patch is with the Noob in P0 (he is high above in P4's Patch's-eye view: he rose as the
ground went). REALITY 12% (no drop): the meter stays hidden.

## Shots (chapter time, 24 fps; 16:9)

**P0: the rip (0 - 3.0), new** (in 1/5's forest: Steve at x -11, the Noob at x +11.4, both at y -35 at the seam;
the world slows to a third from 0.55 s, the sound does not)
- 0A 0-0.9 1/5's last wide (its 3H camera at its end), a beat on: Null's key flares, a glowing violet line splits the
  ground along x = 8 (the Noob's side) from behind the boulder out along the path.
- 0B 0.9-3.0 High 3/4 from Steve's side of the gap: the chasm opens at the Noob's feet (violet glow below, earth walls
  lit violet), his half drops away (a geometry-nodes rip on the world's meshes: 2x2 columns deleted along the line,
  the far side dropping and tilting), he skids round to face the gap, the BTools glitch back into his fist (1.4), three
  obby tiles and a post snap across the chasm under him with Studio's selection boxes (1.62); the camera cranes up and
  back. Null is lifted up and back off the cut (his swarm hid the rip).

**P4: the Noob builds (3.0 - 11.6), published timing**
- 4A 3.0-4.4 Low and ahead: he runs at us, parts slam down under his feet (gizmos 65%, parts off his face).
- 4B 4.4-5.3 Low in front, the tool raised. 4B2 5.3-6.2 Beside him, tracking, under the arch (the yellow pillar
  moved left of his head).
- 4C 6.2-8.4 Patch's eyes, high: a smooth crane over the egg, sunset key, mist and debris below. "This is bad."
- 4D 8.4-10.6 Over his shoulder at the chasm: the rainbow bridge slides out onto the old bridge (its deck whole).
- 4E 10.6-11.6 Patch close: his eye goes wide. Riser.

**P5: deja vu (11.6 - 23.9), published timing**
- 5A 11.6-13.1 Steve close on the old bridge: "Noob! Run!" (brass hit on the cut).
- 5B 13.1-14.0 Through Steve's eyes: the Noob runs at us on the rainbow: "I am running!"
- 5C 14.0-15.4 Steve: the memories hit; he clutches his head.
- 5D 15.4-21.2 The flashes (0.8 s each, at 15.6, 16.8, 18.0, 19.2) between Steve's face; "412 times." on his face.
- 5E 21.4-23.9 Dead air; back now: Steve close, the camera arcs down as his head drops: "I built a trap."

**P6: the fall (23.9 - 38.3), published timing to the catch, then the new beat**
- 6A 23.9-27.0 The Noob sprints onto the planks and takes Steve by the shoulders: "STEVE, WAKE UP! THE BRIDGE IS
  FALLING!" (0.3 m apart); the rainbow deleted behind him.
- 6B 27.0-29.2 The run along the falling oak at us, the leap (knees tucked, Steve twisting round in the air), the
  landing on the stub's top: a level camera from the side (no roll).
- 6C 29.2-30.2 From out over the void: Steve on his back on the planks, feet to the void, pushing up onto his elbow;
  the Noob up on his knees beside him.
- 6D 30.2-31.5 Wide from the side: Patch at their side, a long cyan beam across the void into Null. "Wait—how did
  I miss this?!"
- 6D2 31.5-32.3 Patch close, 3/4 to camera (his screen reads): "Look!"
- 6E 32.3-33.56 Cutaway: from above the gap, down at Null; the beam in him, cyan scan rings sliding down his body.
- 6F 33.95-38.3 Steve on his elbow, shoves the beam aside: "I've seen enough." His brows harden, he looks across at
  Null: "HE'S LITERALLY COMING TO DELETE US." The smirk.

## What FINALE 3/5 picks up
They are ON the bridge's stub (the creator read the published hang as "lying on the planks" and asked for him to push
up onto an elbow and for a level landing showing they "tumbled onto the wooden bridge safely"): Steve propped on his
right elbow on the stub's top, feet toward the void, facing Null; the Noob on his knees beside him; Patch hovering at
their side over the edge (his beam shoved off Null by Steve). P7 opened with both hanging from the stub's face, and
P10-P11 hang from it too (Episode 0's hang): 3/5 must put them back over the edge (Null erasing the stub's top under
them, say) before P7's first shot. Null's drone runs to the end.

## The creator's notes on the preview (2026-12-18), and what was done

Times are this chapter's (v1 preview, `preview-movie_finale2`); v2 adds 0.45 s to the core cutaway (from 32.8) and
0.6 s to the final hold, so everything after 33.0 is ~0.45 s later in v2 (38.97 s in all).

| Note | Cause found | Fix |
|---|---|---|
| Levitating over empty air 25.3-26.0 | `ep10_p6_fall.block()`: this Blender's `transform_apply(scale=True)` also bakes the location into the mesh, then the piece is placed there again: every plank, post, rail and splinter sat at twice its position (the planks floated ~27 m off). The published P6 hid it under the violet reach part. | The moved blocks' meshes re-centred in `build_p6`: the oak bridge and its fences are under their feet; the planks crack and fall in P6's own wave, the last ones under their heels at the leap. |
| Steve lands through the fence, delivers the ending lying sideways | They came down on the stub's top between its fence rails. | They clear the stub and land on the grass beyond the fences (x = chasm edge + 3.6 / 4.3). Steve on his back, props on his elbow; during the core cutaway he gets up (a sit-up into a crouch, then up: no board pivot) and stands tall facing the void and Null for both lines; the left arm shoves Patch's beam aside on "I've seen enough", the right flings at Null on "DELETE US"; breathing on the held smirk. The Noob gets up from his knees as Steve stands, looks to Steve, then back at Null, blinks, mouth closed (no frozen open-mouth sit). |
| Rigid wooden-soldier Noob on the jump | P6's run kept his arms down as the strides started. | His run leans in 28 degrees with pumping arms; the last 0.3 s before the leap he reaches ahead, knees bent; in the air a dive (arms forward, one knee up). |
| Patch on the Noob's head like a hat (4.6) | It is the BTools' glass cube: P4 held the tool straight up through 4B. | The tool stays forward through 4B; the dragged parts come from his far side. |
| The arch blocks the camera (5.3) | | 4B2's camera 1.4 m higher, aimed down through the arch. |
| Dead sky behind Patch (10.6) | He looks at the islands, so they are behind the camera. | A 3/4 view from above, small debris drifting below and behind him, the void's glow (the note allows debris instead of the islands). |
| Solid white stick for the scan beam | The emission material saturated to white. | A thin translucent cyan beam, brighter at its edges (facing mix), pulses travelling along it into Null, a cyan glow light at his core in the cutaway (held +0.45 s). |
| Caption bleed 14.0 | The slowed "running" rings on to 14.77. | `caption_end` (new, `src/movie_assemble.py`) at the cut (14.0). |
| Pink circles in the chasm 15.3-16.0 | 2/5's mist cards seen up close. | Mist only in P4's aerial (it was praised there); the falling Noob flails (arms and legs, tumbling). |
| Happy :) on the horror flashback (18.0) | Ep0's old Noob has a printed smile. | That flash runs the plastic make of him with a terrified faceplate. |
| Unreadable bush flash (19.3) | | Ambient and moonlight lifted, the memory grade's vignette down to a light edge. |
| Blank-stare pop 21.3 | P5's published "stunned" pose at the snap. | One continuous shot and pose from the wince to the cut: hands slide down on "412 times", the head keeps bowing, guilty brows, through "I built a trap"; the camera drifts round to his side and down. |
| Watermark and burned-in captions | | **Kept** (the creator's decision of 2026-12-04, chapter 1 v10: "the watermark and captions stay, in every chapter"). Switchable for the whole chapter by the timeline's `assemble` block (`"captions": false`, `"watermark": false`): an assembly-only change, no re-render. |
| Heavy black vignette | The part finishes' vignettes (0.25-0.38) plus the assembler's. | None: the frames carry none; the assembler's is off (`assemble.vignette` 0). |
| Hard flat horizon line | The island's void floor fades to dark violet at its far edge, against the pink sky. | Its far edge fades into the sky's horizon pink (a B-spline ramp). |
| Null's thin grey orbit curves | The motion-trail curves behind his orbiting blocks. | Not rendered (the blocks still orbit). |
| Noob's faceted/glossy yellow head | The "pixel" Noob skin (noob.py's chosen finish) plus shine. | His yellow, blue and green are solid matte Roblox plastic in this chapter (1/5 still has the pixel skin: match it there if this is kept). |
| Steve's salmon-red face wash | The warm camera key and Null's pink rim; the grade's saturation 1.18. | A cooler key at 60%, Null's pink rim halved on Steve's shots, grade saturation 1.0. |
| Ghosting / double exposure at cuts | Motion blur's shutter spanned two shots. | No motion blur on frames at a cut. |
| Confession pauses | The timing already held 0.6 s before "I built a trap" and 0.95 s after it; the pop was the pose. | Kept; the continuous bow fills them. |
