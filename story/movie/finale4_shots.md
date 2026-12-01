# The movie: FINALE 4/5 (16:9), shot by shot

Source: the published Short "FINALE 4/5" = parts 10-12 (`preview-ep10_p10_player` run 43320141153, 10.92 s;
`preview-ep10_p11_jump` run 43320155662, 7.46 s; `preview-ep10_p12_normal` run 43320170172, 14.21 s), studied at 2
frames a second. In the Short P11 starts at ~10.5 and P12 at ~17.5: the creator's times (the faceless cube 0:00-0:03,
the frozen hang 0:11-0:12.5, the noodle arm 0:15-0:17, the cube through his chest 0:17.5-0:24.5, the white dot over
wooden planks 0:25.5, the black edge 0:28) are the Short's.

**The creator's blueprint (2026-12-01)** is the spec, saved word for word in
`story/movie/finale4_blueprint_2026-12-01.md`: a continuity lock with the end of 3/5, 9 shots in ~52 s, the Blender
fixes (the jump's physics, the cube held, not clipped, the white-out, Steve's arm and the dive, the Noob's head and
mouth, the restore shot), and the sound. FINALE 4/5 = parts 10-12 is confirmed by it (its diagnosis times run over the
32.6 s Short of P10-P12; P13-P14 are 5/5).

Sound: one chapter build, `episodes/movie_finale4.json` (beats `s1`..`s9`), the published takes in
`movie/finale4_published` (`tools/movie_finale4_voices.py`), built by `tools/movie_finale4_local_sound.py`, the folder
by `tools/movie_finale4_join.py` (`movie/finale4`, 52.4 s). No new line. Renderer `src/lookdev/movie_finale4.py`.

## What changed against the published parts

| Published (the creator's diagnosis) | 4/5 |
|---|---|
| Opens in bright daytime over the obby pillars; Patch missing; Steve and the Noob pinned sideways on a "crate wall" (the hang) | 3/5's twilight: the same scene, sky, fog and light (`movie_finale3.build`); the three of them standing on the stub's planks at the splintered edge (3/5's last staging), Patch beside Steve's shoulder until the light. No hang at all (the blueprint drops it: he leaps from the planks). |
| The head in the cube faceless; a second empty cube under it; later a smiling face with a white specular blob | ONE cube (the drifters gone), the head inside it always the Noob's own face (softly sad, then at peace, eyes closing on the embrace), matte skin, no blob; a point light #FFF6D6 inside it pulsing with the crystal heartbeat; faint magenta static leaking up out of it. |
| The cube rolling in from the sky | It rises slowly out of the abyss where Null fell (shot 1): the last piece of him. |
| The jump: straight up in place, a 1.5 s frozen hang against the dirt cliff; a purple flower over his face; a white diamond at the left edge | A nod, 4 frames of crouch (hips -0.18 m, spine 20 deg forward, arms back), a push off the planks; outward linear 4.5 m in frames 5-24, height a real ballistic arc (g = 9.81, peak +0.85 m); as he clears the ledge the world eases into slow motion (the published seventh speed, here 0.12x) and he keeps moving - out and falling - toward the cube. No wall in frame, no flower, nothing at the border. |
| "NOOB!": the arm a red rubber noodle out of a vertical wall, reaching at the camera | Steve throws himself flat on his stomach across the planks, his right arm straight down over the edge (shoulder 155 deg along the reach, a rigid 12-15 deg elbow), the camera level (no roll), pitched down 45 deg past him into the chasm. Patch zips down beside his face. |
| The cube through his skull and stuck in his torso like a badge, arms locked out at 90 deg | The cube 0.55 m (his scale) held 0.32 m in front of his chest, attached to his chest from the catch frame on; arms forward and in, both hands on its outer bars (the Noob has no elbows: the arms angle in from the shoulder). |
| The fall: a flat lilac plane, a dark vertical seam; the flash cut to a flat white dot over wooden planks | The abyss fog volume and the world shader's one gradient (3/5's fix), no plane, no seam; the light grows from the cube between his hands (its lamp 5 -> 80 -> 2,500 W over the last 36 frames), a fog glow blooming and a cream-white (#FFFDF5) fill over the last 10 frames: an overexposure straight into shot 8. The dot shot is gone. |
| The restore: a grey studio start, a heavy vignette, a black edge across the grass | A bright morning sky (golden horizon mist below the horizon, no grey), no vignette on shots 8-9, the rising band rimmed in emissive gold (no open block sides seen black), the ring casting no shadow. |
| Blocky head shading, sticker eye reflections; the frown snapping in mid-line; the ^ ^ smile under 0.5 s; Steve statue-still in salmon light | The chapter's matte smooth head (3/5's head fix: subdivided, matte skin); the eyes' glossy rays darkened; the mouth on both lines a soft open smile (no down-curved frown key: `m_arch` held <= 0 while he speaks); the closed-eye smile held 1.5 s; Steve breathing, blinking, lunging, in twilight with Patch's blue rim. |
| A boing/thud on the jump; the slowed robotic "NOOB!"; an arcade power-up chime on the light | A plank push-off crunch and a rushing-air swell; the full-speed take (the slow motion undone) in a 3.5 s canyon reverb, the wind ducked under it; a cymbal-harp swell and a crystalline chord out of the white, the strings and choir resolving into D major. |

## The seam with 3/5 (the creator's continuity lock)
3/5 ends (52.0 s) on Null's head sinking into the purple-black mist (the last 1.5 s pure mist), the `abyss` drone open.
Shot 1 opens IN that mist (a crane rising from the abyss), so the cut is mist to mist; the drone goes on (same cue, seed
and level, offset 10.5 s: the part already heard). Twilight light, REALITY 12% (meter hidden). The three of them stand
where 3/5's shot 12 left them at the splintered edge (Steve at x 3.3, the Noob on his left = screen right as they face
the abyss, Patch beside Steve's shoulder over the drop). The cell comes from where Null fell (below NULL_ROOT).

## The end, and 5/5
4/5 ends on the restored world: Steve alone in the sunlit cherry-blossom clearing (where the portal stood), lowering his
shielding arm, Patch beside his shoulder with his eye dimmed, the empty grass beside him held 2 s; the music gone, a
morning breeze and the leaves. The published P13 opens on Patch in the sky and Steve hanging below a cliff in the
restored world (the Noob comes back): 5/5 must start from Steve standing in the clearing with Patch. Noted for 5/5.

## Shots (chapter time, 24 fps; 16:9)

1. **0-6.0 The last surviving copy.** 35 mm crane rising out of the abyss mist past the dark obby pillars up toward the
   splintered stub. The wireframe cube (the Noob's head inside, softly sad) drifting up out of the abyss in the
   foreground, its light pulsing with a faint crystal heartbeat, magenta static rising off it; the three of them small
   on the planks behind, peering over the edge. Abyss drone, wind, the crystal pulse.
2. **6.0-12.5 Noob's realization and goodbye.** 55 mm MCU on the Noob from over the abyss, Steve's blue shoulder soft
   in the left third. He watches the cube (6.0-7.5), blinks, turns his head toward Steve (7.5-8.2); the sad brows
   soften into a brave half-smile. "Steve, remember..." (8.0) 0.4 s "...I am a Roblox player." (9.82-11.49): a soft
   open-smile mouth. Piano from 8.0.
3. **12.5-16.5 Steve's panic.** 50 mm medium on Steve and Patch (twilight, Patch's blue rim). Eyes wide, brows up;
   he lunges a step toward the Noob, his left hand reaching for his shoulder; Patch's eye wide. "DON'T- We can find
   another way!" (12.9-15.37). Low cellos pulsing.
4. **16.5-20.5 The leap.** 28 mm wide side profile along the edge from the Noob's side, the chasm filling the frame
   left. A quiet nod to Steve (16.6-17.3), the crouch (17.58-17.75), the push (17.75), the arc out over the abyss
   toward the cube below; slow motion as he clears the ledge; the camera tracks out with him. (The abyss here is the ~10 m chasm between the island's halves: his outward glide ends over its centre and he falls down its middle, never into the far cliff; the cube hovers over the centre line.) Plank crunch, air rush.
5. **20.5-24.0 Steve dives for the edge.** 35 mm high angle, level, pitched down 45 deg past Steve onto the chasm:
   he throws himself flat on the planks, right arm straight down over the edge; far below, the Noob falling toward the
   cube. Patch zips down beside his face, eye flickering. "NOOB!" (21.0), canyon reverb.
6. **24.0-28.5 The catch and embrace.** 40 mm aerial orbit (120 deg) around the Noob in the air, the islands far above.
   He glides to the cube and wraps both arms round it (25.6), pulls it to his chest; the head inside closes its eyes.
   The wind hushes; strings join the piano.
7. **28.5-36.5 Falling into pure light.** 50 mm MCU tracking down beside him, falling on his back into the purple-black
   fog, the cube held at his chest by its outer bars, the wind lifting his arms a little. "Now I can bring everything
   back to normal." (29.4-32.5), a light echo; the eyes close into the ^ ^ smile at "normal" and hold (33.0-34.5);
   the light grows from the cube over his face until it blooms over the whole frame (35.0-36.5). The chord.
8. **36.5-47.5 The world restored.** Out of the white: a 24 mm high aerial pull-back over the golden ring racing out
   from the clearing, the land rising block by block behind it (hills, oaks, cherry trees, flowers, the snowy peaks far
   off), a bright morning sky. Harp swell and crystalline chord, warm strings, wind chimes, breeze and birds.
9. **47.5-52.0 Silent aftermath.** A slow 35 mm descent into the clearing: Steve alone in its centre, lowering his
   shielding arm, looking round; Patch beside his shoulder, eye dimmed; ~150 cherry petals drifting; the camera settles
   on the empty grass beside him (2 s). The music fades out; breeze and leaves.

REALITY 12% throughout (no drop): the meter stays hidden.
