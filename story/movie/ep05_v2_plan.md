# Episode 5 v2: the plan (the creator's v1 fix list, 2026-12-11)

v1 (55.7 s, `preview-movie_ep05`) was not approved. v2 is rebuilt on **Episode 4 v3** (its world, its solid dark
dragon, its matte Noob, its camera-following key light, its end marks) with Episode 1 v10's and Ep4 v3's techniques.
Renderer `src/lookdev/movie_ep05_v2.py` (v1's `movie_ep05.py` kept as it was). Sound `episodes/movie_ep05_v2.json`,
`movie/ep05_v2/` (55.35 s). The creator's reference for smoothness, dynamics and shots: Episode 1 v10.
Picture check before any final render: a 360p / 8-sample CI render of the whole chapter (the "playblast"; there is
no GPU viewport here), assembled as the final will be.

## 1. Repeat look and export items
- **Watermark, captions:** off for this chapter (`"assemble": {"watermark": false, "captions": false}`, new switches in
  `src/movie_assemble.py`). This reverses the Ep1 v10 rule ("in every chapter"), so for the movie to match, the
  other chapters need the same switch and a re-assembly from their existing frames (no re-render).
- **Vignette:** off on the bright obby; only a faint edge darkening (0 -> 0.3) and a cooler, paler grade (`"cool"`,
  new) as the original course is erased (stairs_gone -> void), with the sun 25% dimmer and cooler.
- **The dragon:** Ep4 v3's solid dark scales, frozen where it hangs: no glass, no crystal, no pink confetti (they were
  v1's crystal shell and its glitter). Its pink bounce was what turned Steve's face salmon.
- **Steve's light:** no pink source near him any more (no crystal, the cube imploded); the key light follows the camera
  (as Ep4 v3).
- **The Noob's head:** Ep4 v3's clean matte yellow (roughness 0.6, specular 0.25, no coat, smooth shading with weighted
  normals; the face plate's skin matte too). The other chapters still have the pixel skin: they need the same pass to match.
- **REALITY HUD:** the crisp meter (Ep4 v3): a clean white bar stepping 85 -> 82 -> 80 -> 77 -> 71, no tear, no colour
  split, no debris; held to the last frame.

## 2. Clipping, hammer, staging
- **Patch:** pulls out into open space south of the Noob (three-quarter to the camera) for "Wait- don't-"; rises up and
  back at the implode and goes round by the south side at 3 m to the gap, there before the duck's box appears (never
  over his head); over the empty ring for the scan, and it stays there (no drift into the truss).
- **The hammer:** head ~30% smaller (0.44 x 0.5 x 0.95), bevelled, metal caps and two glowing cyan bands; the handle
  (1.6) centred through the fist, a short pommel behind. When the arm is down it hangs along it (head by the knee):
  never into his chest, never out behind him. Swings wind up straight over the shoulder (never back into him).
- **The statue:** on its own BTools plinth west of the terrace in open sky (-15, 3.6), clear of the dragon (east), the
  truss and the stones; facing the terrace. Framed: a low two-shot with it towering behind the Noob ("A statue of
  me!"), Steve in profile craning up at it, a wide for its whole erase top to bottom.
- **The door:** at the terrace's front-right edge (far from the duck); he puts the hammer arm down and opens it with his
  free hand; "...Close enough!" from the north-east, front three-quarter, the open doorway onto the clouds.
- **The duck's erase:** the Noob stays by the door, clear; "Where's my duck?" against a clean background.
- **The scan:** the Noob out of the cone (east of the ring); Patch's eye stays on its screen (no flat cyan panel), steps
  its look over the ring; the beam on its own.
- **The dragon flash:** cut (the beat and the bleeps). The dragon stays intact for Episode 6's erasure.

## 3. Acting and timing
- Happy lines: Ep4 v3's open-smile faces (JOY, GRIN) that stay smiling while he talks ("I can BUILD stuff!", the hammer,
  "A statue of me!"). Worried brows, glancing ring <-> castle, through Patch's warning.
- No T-poses, paddles or V-arms: asymmetric poses with bent elbows (a hand on the hip, presenting over the shoulder,
  the hammer raised from the side). "NO!" is a lunge (a run-step, hips down, both hands reaching). Steve's point has a
  bent elbow and lasts half a second; his stare is a different pose (arms hanging, shoulders dropping, a look from the
  door to the Noob).
- Pauses: 1.2 s after "...Close enough!"; after the last stone, 1 s of Steve staring at the gap, then a slow turn
  before "...That wasn't us."; the end held 2.6 s, breathing, both glancing out at the gap, the camera pulling back.

## 4. Sound
- The same finished takes (`movie/ep05`), every line placed as finished. Steady mix and voice chain (Ep4 v3).
- Ep4 v3's elegy rings on into the opening; Ep1's romp groove for the builds (out dead on the door gag, cut dead on
  the duck's erase); a low unease bed, no melody, darkening on each erasure, cut dead to the bare wind before the
  last line.
- BTools: a lock-in click and a size thud (a rubber pop for the duck, a concrete slam for the statue, a brick
  clatter for the castle, a wooden thunk for the door). The door's creak, then a plain breeze (no howl). Patch's hover
  and sonar pulses (no warble). One deletion sound for every erasure (no bleeps).

## State (2026-12-11)
- Stills: four local rounds (31 + 12 + 6 + 3).
- Playblast: CI run 48828971615 (360p, 8 samples) -> `preview-movie_ep05_v2_playblast`, sent with the sound
  (`movie/ep05_v2/ep05_v2_sound_preview.m4a`).
- Known item: on "NO!" the reaching arms and the hammer hide his face from that camera. Next pass: frame it from his
  front-left.
- Open for the creator: Ep4 v3 needs the same dragon lift (2.8 m) for a perfect seam; the watermark/captions switch and
  the matte Noob for Ep0-4.
- Final render on approval: the same inputs with `res=1080`, `new_samples=64`; re-render only what changed (`reuse_run_id` +
  `new_range`).
