# Episode 0 v8: what changed (the creator's notes of 2026-12-06)

The notes, word for word: `story/movie/ep00_notes_2026-12-06.md`. The mistakes behind them are now in the
textbook (`story/creator_notes.md`, "The textbook: our mistakes, never to repeat"), the same checks in the
part-reviewer's list, and a pointer in `story/movie_handoff.md`.

- **Shot D (21.0-22.5).** The run's arms swing forward/back only (+-35, the hammer low and forward). The skid
  (21.75-21.95) blends from the run's own pose over its 5 frames: heels out toward the lens, hips sinking, a lean
  back 15, the arms back, dust kicked up during the slide; the settle (21.95-22.25) brings him upright with a
  0.06 m knee recoil.
- **The storm music (35-50.3).** The cold cut at 40.5 was the `rumble_rise` effect ending. The creator's own swell
  (its sub and braam) is now a held cue (`ominous_swell`) rising from 36.0 to a peak at 40.2 (about 2 dB over the
  drone), crossfading out over a true 1 s (equal power). Under it from 39.5, the drone (`null_drone(steady=True)`):
  a sub chord in 45-90 Hz (A1, D2), beat-free, more low brass a phone can play, dead level in every band to the
  black, carved -3 dB at 180-600 Hz. The 47.0 boom on top. Unchanged: v7's slam and typewriter clicks on the black.
- **The portal (52.3-54.5).** 1.6x v7 (v7 was 4x5 one-metre blocks, a real nether portal sized for a player, so
  the creator's 2.2 x 2.8 m figure would have been too small for him), tilted 45 deg and turned 60 deg off the 9A
  lens so the tilt reads as a trapdoor, high in open sky above the canopy. The Noob is never scaled: he starts
  behind the membrane and comes out through its light, head-first, a 120-degree tumble, windmilling and kicking,
  three-quarter to the lens; gravity until ~10 m/s then steady (readable in 9B); limbs brace into the sitting
  landing. Collapse 53.00-53.42 (1.0 -> 1.1 in 2 frames, -> 0 in 8) with an ember ring at 53.4. No flip at the cut.

Round 2 (the creator, 2026-12-06): the hang still vibrated (a 7.3 Hz arm tremble, 3-degree wall-clearance steps, a hard-cornered leg kick: all removed or made slow and continuous) and Null's music entered twice (a sting, a near-silent gap as he appeared, a second entrance): now one drone from the darkening, building without a break to 40.2 and held to the black (the separate swell cue dropped). Re-rendered 25.5-48.75 (run 47685457108).

Rounds 3-4 (review): r3's per-frame wall-clearance search made the hang pop (the Noob's head and grip jumped up to
12-19 px on single frames, his legs at 30.50 and 30.96) and Steve's head snapped from the idle pose at 28.4; the
storm frames 47.46-47.58 also came out different from r2. Fix: the clearance is measured once over the whole hang
(every 2nd frame), smoothed (a running max over +-0.5 s, then a Gaussian), and read back per frame; Steve's head
starts from the idle pose's own value. r4 re-rendered only 25.5-39.65 and reused r2 for the rest (run 47695146762,
`preview-ep00_v8_r4`). The reviewer passed r4: worst frame-to-frame acceleration in the hang about 1 px for every
tracked part (r3: 19), the storm frames identical to r2, the sound bit-identical to r3 (one Null entrance from the
darkening, -38.7 -> -20.6 dB above 150 Hz across 35.5-40.25, no gap).

Review of round 1: the sound passed after three rounds (the drone's beating and range, a 0.3 s "crossfade", the swell
replaced and then 2 dB low); the picture passed after two (the skid snapped in a frame, the portal faced the lens
squarely so its tilt didn't show, the last frame of shot C re-rendered). Preview: CI run 47675209177
(`preview-ep00_v8_r2`).

Round 5 (the creator, 2026-12-09, `story/movie/ep00_notes_2026-12-09.md`): (1) "Steve turned in his place before
falling": r4's fall (26.59-27.15) jumped him off his spot on its first frame, tumbled him, lifted him and turned him
over before the hang. Rebuilt: each body falls from its own last standing pose and place, from rest under gravity
(Steve 1.75 m at 11 m/s2, the Noob 2.8 m at 8.8), drifting toward the pier, the catching arm reaching up ahead, the
rest of the pose and the turn (Steve 16 deg) spread over the fall; the Noob now falls when his planks go (26.48; r4
left him on air). The hang from the grab on is r4's (its clearance is measured exactly as before). (2) Null's music
"changed ... exactly after Steve finished his sentence": the lifted take of "What... is that?" carried the published
Short's sub (36-38 Hz, -27 dB, as loud as the drone), which stopped with the line. A steep 70 Hz high-pass on that
take: below 70 Hz the mix now holds -35 -> -30 dB through the line (r4: -33 -> -18 -> -33), the voice band unchanged.
Rendered 26.4-27.35 (run 48424092829), the rest reused from r4.

### Round 5 review rounds (2026-12-10)

- r5 (run 48424092829): reviewer FIX FIRST: the Noob fell like a statue; the catches stopped dead in one frame; a one-frame pop at 27.29. Fixed: live limbs during both falls, the jolt rebuilt from zero, legs carry on after the catch, a thump at the Noob's catch (last in the effects list).
- r5b (run 48438670816): reviewer FIX FIRST: Steve's bent, closed free hand waited in the Noob's falling arm's path (27.13-27.25), so the arm slid through it. Fixed: no elbow bend; the catch's give is Steve's whole body turning about his ledge grip (6° bump). Probe (CLEAR_DEBUG HAND lines): the hand rides the arm's near side at the grip distance (0.127 m) while the arm slides to the wrist.
- r5c (run 48450062847, preview-ep00_v8_r5c): PASS. Picture differs from r4 only at 26.50-27.79; sound as r5b. Sent to the creator with the reviewer's summary. Left for the creator: the fall and catches, the Noob's ~100° turn, the one-hand hang while holding the Noob, the music at 0:38, the thump.
