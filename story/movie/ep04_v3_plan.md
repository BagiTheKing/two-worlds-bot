# Episode 4 v3: the plan (the creator's v2 fix list)

v2 (53 s) was not approved. v3 copies the Ep1 v10 techniques (steady mix, one score, grounded effects, handheld
drift on held shots, a key light that follows the camera, matte materials) and fixes every item on the list.
The renderer is `src/lookdev/movie_ep04_v3.py`. `movie_ep04.py` (v2) is kept as it was because Episode 5 imports it.

## Sound (`episodes/movie_ep04_v3.json`, `movie/ep04_v3/`)
- The original voice takes, placed with `from_line`. "Wait. I know you." is split into two parts so the pauses fit.
- Pauses: 0.5 s on Steve before "...It grew."; 0.6 s before "No."; 0.5 s after the eye dilates, then 0.4 s
  between "Wait." and "I know you."; 0.6 s before "From a world..."; the two final holds are 1.5 s or more each.
- Effects: every 8-bit, cartoon and sci-fi gag is gone.
  - Opening: a glitch shudder, a heavy cube thud, a landing thump.
  - Touches: brick scatter, an electric zap, a bass swell (darker the 2nd time).
  - Patch: a pixel-warp flash, a hover, sonar pulses, a subtle glitch on the recognition.
- Music: `dread` from Ep3's freeze into `unease` (0 to 10 s and on); a `probe` underscore for Patch that cuts before
  "No."; silence through the twist; an `elegy` piano on "From a world that got deleted".
- The vignette is off and the HUD is crisp (92, 89, 85). The watermark and captions stay, as the creator decided for
  Ep1 v10 ("in every chapter"). Removing them is an assembly switch only, with no re-render.

## Picture
- Opening:
  - The dragon shudders for 10 frames (a missing-texture flicker) before the cube tears loose. It stays solid dark
    scales: no glass, no confetti.
  - The Noob is alive on the neck. He lands ON the blue pad, bounces, and pushes himself up over about 11 frames.
- Touches:
  - A step-and-poke with one finger; the chop is a lunge.
  - "Again!" is a hop with the feet together.
  - The tether is a crackling magenta and cyan arc from the ring's outer rim.
  - The cube sits 0.4 m further right.
- Patch:
  - It warps in with a blue pixel flash in the open air over the gap, then banks round to a hover.
  - The scan is a triangle: the beam crosses the air into the cube's centre.
  - The eye pulses, squints and steps its look while it explains; the bars step beside the cube.
  - On the recognition the eye dilates, holds, and flickers on "Wait." and "I know you."
- Cameras:
  - The react shot shows Steve flinching with the pickaxe up.
  - The feed shot is a three-quarter arc of Patch with the cube beside it.
  - The turn is shot from behind and left of the Noob, his head soft in the lower right.
  - "Do you know me?" is the Noob's face, with Patch out of frame.
  - The twist is a tight side-on two-shot: the Noob on the left third, Patch on the right.
  - The final shots drift and push in slowly.
- Look and acting:
  - The Noob's head is matte yellow: roughness 0.6, specular 0.25, no coat, smooth shading with weighted normals.
  - The cube's pink light is much weaker. The key light follows the camera.
  - The pickaxe hangs at Steve's side.
  - No frozen poses: breathing, hands that move, and 3-frame blinks before head turns.

## Episode 5
Ep5 still imports v2 (`movie_ep04`). Once v3 is approved, Ep5 should switch to `movie_ep04_v3`: the dragon has no
crystal, the cube has moved, Patch's last mark is P_TWIST, and the ending timing is new.
