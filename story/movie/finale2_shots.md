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

**P0: the rip (0 - 3.0), new**
- 0A 0-0.9 Wide, low, from ahead (1/5's last camera, a little higher): Null flares violet, a shock ring; the ground
  between the paths splits in a glowing line from the boulder outward.
- 0B 0.9-2.0 Lower and closer on the Noob: the chasm tears open beside him, his side tilts and drops; his fist
  flashes blue (the BTools back), a selection box snaps, an obby slab appears under his feet across the gap.
- 0C 2.0-3.0 Crane up and back over the chasm: Steve's half on the left, the Noob's falling half on the right, the
  obby slab bridging, violet glow and mist below.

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
- 6B 27.0-29.2 The run, the leap (knees tucked), the catch on the stub's lip: level camera.
- 6C 29.2-30.2 Steve hauls himself onto his elbow; the Noob hangs on beside him.
- 6D 30.2-33.2 Patch out to the side, 3/4 to camera, his beam on Null: "Wait—how did I miss this?! Look!"
- 6E 32.8-33.95 Cutaway: Null in the void, the scan grid sweeping him.
- 6F 33.95-38.3 Steve on his elbow, shoves the beam aside: "I've seen enough." His brows harden, he looks across at
  Null: "HE'S LITERALLY COMING TO DELETE US." The smirk.

## What FINALE 3/5 picks up
They are on the bridge's stub over the void: Steve up on his elbow on the lip (no longer hanging by one hand), the
Noob holding on beside him, Patch at their side with his beam on Null. P7 opened with both hanging: its first shots
need Steve on his elbow (or sliding back to hang). Null's drone runs to the end.
