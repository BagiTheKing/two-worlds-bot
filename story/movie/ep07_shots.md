# Movie Episode 7: "Patch Remembered Another World" — the Memory Grid (16:9, ~51.5 s)

The creator's 16:9 blueprint and fixes (2026-11-27; `story/movie/ep07_ep08_notes_2026-11-27.md` and the session's
notes on the published Short). Episode file `episodes/movie_ep07_another_world.json`; sound `movie/ep07`; renderer
`src/lookdev/movie_ep07.py` (imports `movie_ep06`, as Ep6 imports Ep5). **Null is never seen** (no body, no
checkerboard head, no smile): the dark residue becomes a shapeless core; his silhouette stays a surprise until
`ep10_part1_null_entrance`. **Never back to the obby.**

## What the published Short got wrong (the creator's notes) and what we do instead
| published | movie |
|---|---|
| 0:00-4.5 and 0:27.5-33.5: obby bookends next to Null ("It's COPYING me!", "Hold still. I'm taking us back.", "I don't want to be deleted" back on the obby) | cut. "It's copying me!" / "Hold still- I'm pulling us out!" now end Ep6 (new takes there); Ep7 opens on Ep6's cyan-white flash and stays in the grid; "I don't want to be deleted." is said in the grid among the ghosts |
| the BTools hammer glued to the Noob's left side | gone (the void took it in Ep6) |
| Steve's pickaxe back in his hand at 0:09 | empty hands through Ep7 and Ep8 |
| they pop onto the pads in stiff idle poses | they tumble out of the warp: Steve to one knee, the Noob on his back then hopping up, Patch wobbling then steadying |
| the past-Noob explodes in mid-air for no reason | he hops onto a faint translucent red kill-brick, shatters into glowing wireframe limbs, a dark cube thuds down, a new ghost pops up: "that's him dying and respawning" |
| frozen mouths (":o" held 3 s), a grin under Patch's explanation | lip-sync on every Noob line; worried brows, solemn mouth from "What are those?" to the end (no snap back to ":)" on "From last time.") |
| Steve stares into the lens on "What are those?" | he looks down at the cubes on the floor |
| a stray black diagonal rod across the ghosts (0:16.5, 0:21) | nothing in the grid that isn't built on purpose; checked in the stills |
| a grey-brown humanoid with a pink checkerboard head under the cubes; a Null clone beside the ghost trio; checkerboard Null statues in every cell | the cubes snap into a swirling sphere of pitch-black corrupted blocks with faint magenta cracks (no head, no arms, no face); each cell has a jagged translucent black-and-magenta void fissure instead |
| grey boxes piled on the ghost-Noob's head | clean holograms: Fresnel edge, horizontal scanlines, nothing on them |
| array-copied cells, one pose | four poses (waving; Steve shielding the Noob; both running; the Noob reaching for a dark cube), each cell turned 0/90/180/270 at random, varied spacing and height |
| Patch's close-up: static eye, Steve's shoulder cut in on the right, blocky clutter | 85 mm, Patch alone, centred, the grid in soft bokeh; the eye dims ~40%, flickers once, drops ~5 degrees on "...I stopped counting." |
| a cartoon whip-zing after "...I stopped counting." | nothing; the grid breach later gets a crystalline shatter and a sub-bass void tear |

## Decisions (ours)
- **Lines.** All nine original takes (`movie/ep07_published`, rebuilt from run 41463846907): "Hey, that's me!",
  "What are those?", "Every time you respawn, something stays behind.", "...Where does it go?", "That's... us?",
  "From last time.", "How many times have we done this?", "...I stopped counting.", "I don't want to be deleted.".
  **One new take:** Patch's "It found the archive- I only have one stable coordinate left!" (the creator gave two
  versions of the breach line; we use this one because "one stable coordinate" sets up Ep8's landing at Steve's
  portal). Patch's voice gets the movie's `patch` chain (as in Ep4-6).
- **Sound.** Ep6's warp chime tail rings over the cut (hit 0.25 s before it); Ep6's void wind under the first 1 s,
  cut under the landing; then the published `memory` cue (music box over a warm pad, tape-warped) for the whole
  grid, its hit (braam, choir) on the infinite pullback, **cut dead on the breach**; a faint electric room tone;
  all dialogue in a subtle wide digital hall (decay 1.1 s, 13% wet, high-pass 250 Hz: `voice_hall`, new) so Ep8's
  outdoor forest feels physical. The breach: a crystalline shatter + a sub-bass tear, the erase sound on the cells,
  crackle, a rumble rising under Patch's line, the turbine/charge of the warp, and Patch's chime on the white-cyan
  flash (the same as Ep6's: his warp signature), ringing into Ep8.
- **REALITY:** 52% (Ep6's end) until the breach; it flickers 41 / 52 then drops to 30% (the movie's white bar).
- **Where:** the Memory Grid, a new place: an endless translucent blue floor of glowing cyan grid lines (3 m cells)
  over layers of fainter grids below, in deep abyssal blue-teal (#030B14 at the horizon, #0A2438 mist; a volume of
  density ~0.01 fading the far lines into cyan-navy). The memory pads are glass slabs (IOR 1.15, Fresnel edge
  emission, thin cyan wire borders). The real trio arrive on a pad at the origin; the replay pad 3 m ahead (+y);
  the core far below (z -30); the past-loop trio one cell off to the side; the field of cells all round.

## Places (metres; the floor at z 0; the cameras mostly from -y looking +y)
- Arrival pad A (4 x 4) at (0, 0). Steve lands at (-0.9, -0.3) facing +y; the Noob at (0.9, -0.1) (on his back,
  head toward -x); Patch at (0, 0.4, 2.2).
- Replay pad R (2.5 x 5) at (3.4, 3.2): the ghost spawns at (3.4, 1.4) and walks +y; the red kill-brick at (3.4, 4.3);
  the dark cubes land at (2.9..3.9, 4.6), the third one already there from an earlier loop.
- The core: a sphere ~4 m of black blocks at (4, 8, -30) seen through the translucent floor and the layers.
- The past-loop cell P at (-6, 7): hologram Steve, Noob, Patch reaching toward a fissure at (-6, 10).
- The field: cells every ~11-13 m (jittered) out to ~150 m, each a pad, a hologram group (one of four poses, random
  quarter turn), a fissure behind it.

## Shots (times from the local sound build, 51.46 s; the CI voices run fixes them)
| # | time | lens | what | line |
|---|------|------|------|------|
| 1 | 0.0-6.8 | 28 mm wide, low, from (-1.5, -7, 1.0) | Ep6's cyan flash (the lens wash) clears over 0.7 s onto the grid; tumble (0.7-2.2): Steve lands to one knee (empty-handed), the Noob flat on his back, Patch wobbling; settle (2.2-4.2): Steve rises, the Noob hops up, turns, fascinated; spot (4.2-6.8): the Noob sees his hologram pop up on pad R and walk toward the red brick; a slow push-in | - |
| 2 | 6.8-12.1 | 35 mm medium-wide from (-0.5, -5.5, 1.5) toward (2, 3) | the real pair left, the replay right: the ghost hops onto the brick, shatters into glowing wireframe limbs, a pitch-black starry cube thuds down, a new ghost pops up; the Noob points, raised brows, lip-sync; the second loop, the second cube | "Hey, that's me!" (9.2) |
| 3 | 12.1-13.2 | 50 mm MCU on Steve from the front-left | his eyes and head turned down to the cubes (never the lens), wary flat brows | "What are those?" (12.1) |
| 4 | 13.2-18.2 | 40 mm, a slow tilt down from (3.4, 1.2, 1.4) | three trembling dark cubes on the glass; Patch drifts into frame beside them, eye toward the pair | "Every time you respawn, something stays behind." (14.8) |
| 5 | 18.2-24.2 | 24 mm, a vertical crane drop from above pad R down through the grid layers | the cubes rain down like dark snow, spiralling into the churning core with magenta cracks; the Noob leans over the pad's edge (seen from below through the glass), smile gone | "...Where does it go?" (21.4) |
| 6 | 24.2-26.2 | 45 mm medium past the hologram trio in cell P | the recorded trio reaching toward a looming jagged black-and-magenta fissure; scanlines, Fresnel edges | - |
| 7 | 26.2-29.6 | 65 mm close-up on the Noob | slow blink, furrowed brows, a solemn mouth; no smile on Patch's line | "That's... us?" (26.2), "From last time." (28.3) |
| 8 | 29.6-36.1 | 24 mm, one continuous crane pullback (up and back from the trio to ~40 m high) | hundreds of varied cells, each with its fissure, into the mist; the music's hit at 29.6 | "How many times have we done this?" (31.0) |
| 9A | 36.1-39.4 | 85 mm, shallow focus, Patch centred | Patch exhales; on the line his eye dims ~40%, flickers once, drops ~5 degrees | "...I stopped counting." (37.4) |
| 9B | 39.4-44.9 | 50 mm two-shot | the Noob looks out over the ghosts, lowers his hands; Steve glances at him with quiet guilt | "I don't want to be deleted." (40.8) |
| 10 | 44.9-52.5 | 28 mm wide, low | black-and-magenta cracks spiderweb across the floor under their feet; pads shatter, near cells dissolve into black; REALITY 52 -> 30; Patch's eye flashes amber; his warp ring flares cyan; the frame flashes white-cyan: cut to Ep8 | "It found the archive- I only have one stable coordinate left!" (46.7) |

## Picture recipes (from the blueprint)
- World: a gradient sky (#030B14 at the horizon to #0A2438 above), a volume (density 0.008-0.015) so the far grid
  lines fade into cyan-navy; the floor an emission grid (cyan lines on a faint translucent blue), two fainter grid
  layers below (z -8, -18).
- Pads: glass/transparent (IOR 1.15) + Fresnel edge emission, thin cyan wireframe borders.
- Holograms: the rigs with one hologram material: Fresnel edge emission (cyan), a horizontal scanline (wave texture)
  mixed with transparent, a slow flicker; nothing parented on them.
- The kill-brick: a faint translucent red neon slab. The ghost's death: limbs drift apart as glowing wireframes
  and fade; a starry black cube (Ep4's dark cube material) drops and lands with a small bounce.
- The core: ~300 small black blocks orbiting a centre (swirl, inward drift), a magenta crack emission inside, a
  faint magenta light; no figure.
- The field: 4 hologram groups instanced on jittered points, a random quarter turn, a fissure (jagged black slab with
  a magenta emissive edge, translucent) behind each.
- Faces: the Noob worried brows and a solemn mouth from shot 3 on, lip-sync on every line; Steve flat, wary; Patch's
  eye dims, flickers, looks down on his line, flashes amber on the breach line.
- Steve's hands empty; the Noob's hammer gone.

## v8 (the creator's notes, 2026-12-11)

Locked as the creator asked: the navy Memory Grid, no Obby/Null bookends, Steve empty-handed, no hip hammer, Null
hidden in the core, the red kill-brick loop, the varied pullback, Patch's dimming eye on "...I stopped counting."

- **Chain:** built on Episode 6 v2 (and through it Ep5 v2 / Ep4 v3): the Noob's head and arms solid matte Roblox
  yellow (smooth, weighted normals), Steve's skin without the salmon cast, Ep6 v2's smooth Fresnel warp sphere and its
  cyan-white bloom; the chapter opens and ends on Ep6 v2's exact flash colour (200, 247, 255), laid in the finish
  (no lens-wash sheet: it was the "white blob").
- **Export:** `assemble.clean`: no watermark, no burned-in captions, no vignette (no dark seam on the flashes), the
  crisp REALITY bar; as Ep5 v2 / Ep6 v2.
- **The static:** the raw render was clean; the speckle came from Cycles' mist pass (not denoised, binary on every
  see-through surface) driving the post fog. A min filter and a guided filter both left blotches, so the fog moved
  into the materials (`_shader_fog`: the camera's view distance, mapped 5-90 m, ^2.6, x0.85, mixed toward #0E2C44,
  with floors of 0.78 on the pads and 0.6 on the floor to keep v7's navy depth); the mist pass is not used. The pads
  are a tinted transparent sheet plus a Fresnel edge (no Glass BSDF); hologram scanlines are crisp bands.
- **Arrival:** the Noob tumbles once and lands flat on the pad face down, a dazed beat, then Ep4 v3's approved
  push-up (hands under the shoulders 5 frames, legs under him 7 frames), never inside the pad. Steve lands on one
  knee, his body tipped so his palm is flat on the pad (measured on the rig), his face up to us, looking round;
  he pushes off the palm and rises (0.5 s sooner than the first playblast); his lowest point is kept on top.
- **"Hey, that's me!":** the s2b cut moves 0.2 s earlier (8.75 s) for a 0.45 s beat of his face lighting up (a real
  smile, raised lids); Patch moves beside his head, off his forehead.
- **Blinks:** the Noob's blinks are the curved lid (`open`, as Ep1 v10), never the flat slit.
- **"...Where does it go?":** the under-floor angle is gone. After the review of the first playblast (the high angle
  showed only the top of his head), the camera is in front of him, out over the drop, 25 degrees off his line and just
  under his eyes (35 mm): we look up into his face as he peers down (the head less far down, the eyes lowered), his
  smile fading; as it tilts down to the core it cranes back up to the high spot (from down low the look
  passed through a fogged glass pad and the core turned to murk).
- **Shot 6:** the recorded trio has its own brighter, crisper hologram material; the crowd darkens behind it and the
  lens focuses on the trio (f/2.8). Cells within 42 m are cleared from the s7 and s9a close-ups.
- **Arms:** the Noob's arms hang naturally (no A-pose) in "That's... us?" and the look-out.
- **Pullback start:** both turned outward, looking round in awe.
- **The look-out / hush:** Steve's gaze goes to the Noob, then slowly down to the floor at his feet, a slow blink,
  breathing; one guilty glance up in the hush. The Noob's head lowers in the quiet after "deleted".
- **Breach:** the pad's rim breaks into shards on the crack (shudder, tilt outward about the inner edge, fall); three
  cells in the wide are swallowed by growing black voids; both stumble back a step, arms swinging, heads whipping down
  to the crack then up at Patch (+0.6 s); Steve then steps in for the Noob's arm; Patch darts in quick snaps, his eye
  flashing amber-red. The warp is Ep6 v2's smooth sphere.
- **Sound:** the steady mix (Ep1 v10), the memory cue lower (0.14); the cartoon siren is gone, replaced by a fixed-pitch
  energy surge and a low bloom on the flash.
- **Timing (pushback):** the holds asked for are already there: 1.55 s of quiet between "I don't want to be deleted"
  and the crack, 1.8 s from the crack to "It found the archive!"; the fix is the acting that fills them.

### v8 playblast review fixes (2026-12-17)

The first playblast (run 48911291307) went back as FIX FIRST. Fixed:
- **Steve's landing:** a real one-hand catch (above), no stiff arm out, the hold shortened.
- **"...Where does it go?":** his face, not the top of his head (above).
- **The breach hold (46.7-50.4):** never still. Steve's hand on the Noob's shoulder, pulling him back, his weight
  rocking, the free arm out for balance; the Noob's arms in at his chest, trembling (no rigid arm out). Both start at
  each cell going dark, shuffle back together twice (with steps in the sound), and keep glancing (crack, void, Patch,
  each other), Patch most; into the warp they look at Patch and shield their eyes.
- **The silence before the flash:** the energy surge now runs to the flash (it ended 0.73 s early). The chapter's
  sound was patched in place (the surge's last 0.75 s and the steps mixed in, the peak held at -1.2 dB) instead of a
  voice rebuild that could re-record lines; the episode file carries the same events. The pre-fix mix is kept in
  `movie/ep07/v8pb1/`.
- **Smaller:** the warp sphere fades in (no flat white disc at its start); the breaking rim has its own brighter glass
  with magenta edges (it was fogged to faint outlines); the voids are lifted off the floor with a hot magenta rim
  (they read as black domes); the Noob's pullback turn is partial; his head lowers further in the quiet; s3 is 50 mm
  with his whole head in; Steve catches his breath and looks round at 5-7 s.

### v8 second playblast review fixes (2026-12-17)

The second playblast (run 50033538677, core shot re-rendered in 50040561732) went back as FIX FIRST again. Fixed:
- **"...Where does it go?":** the low frontal angle lost the creator's "high-angle 3/4 above the glass edge" and the
  abyss; the high angle before it lost his face. Both can't be fully had (from high above, a face looking down is
  hidden), so: level with his leaning head (1.75 m), 3.6 m out over the drop, 35 degrees off his line, 28 mm;
  his body leans out (22 degrees), his head pitched less, his eyes doing the looking down; the glass edge and the
  depth below are in frame. His arms hang (no flared blocks). The smile fades as he looks and is gone when he asks.
- **The cut into the breach crossed the line** (the look-out two-shot is from in front of them, the breach wide was
  from behind: they swapped sides and turned their backs). The breach wide is now on the two-shot's side; the voids
  are picked for that view (24-52 m, none huge in the foreground), the rim breaks first on that side, Patch hovers in
  front of them, high (their glances up at him show their faces), and the Noob stands three-quarter to the lens.
- **One-frame snaps:** at 6.8 (the replay beat inside one shot: Steve's turn to the cubes, his breathing and the
  Noob's lean now ease over 0.5-0.7 s); Patch's 180-degree turn on the breach (a fast 0.35 s turn, his amber eye
  partly to us); the warp sphere and its ring vanished as their shells passed the lens (held short of it now).
- **Patch on Steve's head** in the pullback's first frames: up and aside while the crane rises, back for the 85 mm.
- **Smaller:** the voids' edges see-through (holes, not black balloons); the REALITY meter no longer pops in on the
  opening flash (`meter_open_hold` -0.25: Ep6 v2 ends without it); the surge junction overlaps 30 ms (no tick).
- **Not changed:** the meter's 30% after the breach does fade at ~47.7 (the creator's rule: hidden once the number
  stops); the 52-41-52-30 flicker is the creator's "REALITY flickering from 52% to 30%".

- Warp (pb10 follow-up): the sphere now swells steadily from the core to just short of
  the lens and reaches it on the flash (brightness 77→96→112→163→232→241 over
  50.6–51.75 in local stills, no dip); the shockwave ring stays inside the frame;
  Patch stops darting and holds still for the warp.

## v8 third playblast review fixes (2026-12-17)

- "...Where does it go?" (21.3–22.6), restaged again (the reviewer: no lean, no drop, the smile gone before the
  shot, Steve's hair poking out behind the Noob's head):
  - He stood on the corner where the replay pad overlaps the arrival pad, so there was no drop in front of him.
    He now stands at (1.25, 2.02), his toes on the arrival pad's edge (y = 2.3), with nothing beyond it.
  - The camera is 45 degrees to his right (the s2 side of the line), 3.2 m out over the drop, 1.6 m high, 26 mm:
    the lean (chest 32 degrees, hips back) reads from the side, and his face is three-quarter with the eyes looking
    down (the neck takes 27 degrees of the lean back, so the head is about 40 degrees down, not 70).
  - The core's glow comes up out of the drop in front of his toes (a magenta point light 0.8 m under the grid,
    700 W, only while the core is lit), lighting him from below (2000 W turned his green legs orange on CI).
  - The smile holds about 0.4 s into the line, then fades to worried (21.65–22.25).
  - Steve now stands clear behind him, his face readable, watching.
  - Pushback kept: not a true high angle, because from above a face looking down is hidden.
- Breach hold: the glances no longer go to the voids behind them (the backs of their heads for about 2 s); they go
  to a shard breaking in front instead (B_FRONT), and Steve's body opens a third of the way to the lens while he
  holds the Noob.
- Warp: verified in playblast5 (smooth swell, no pumping).

## v8 fourth playblast review fixes (2026-12-17)

- The tilt down to the core snapped (a 30-degree roll gone in one frame at 23.0): the camera aimed at a point that
  moved from the Noob to the core straight below, so the heading whipped round, and look_quat switches its up-vector
  within 14 degrees of straight down. The rotation is now slerped from "on the Noob" to "on the core" (both ends
  fixed), and from 23.48 the camera is identical to before.
- Half of Patch slid in at the right edge during the line: he drifts 1.2 m aside (out of that frame) while the camera
  is down in the dive, and back while it looks down at the core (his later path is unchanged).
- Steve's hair touched the top of the frame: the camera aims 0.15 m higher.
