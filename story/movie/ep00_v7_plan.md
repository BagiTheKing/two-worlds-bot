# Episode 0 v7: every note of 2026-12-04 → its fix (or why not as written)

Source: `story/movie/ep00_notes_2026-12-04.md` (word for word). v6 stays as it is
(`src/lookdev/movie_ep00_v6.py`, `episodes/movie_ep00_v6.json`, `movie/ep00_v6`); v7 is
new files: `src/lookdev/movie_ep00_v7.py`, `episodes/movie_ep00_v7.json`, `movie/ep00_v7`,
`tools/movie_ep00_v7_local_sound.py`, `tools/movie_ep00_v7_join.py`.

**The voice and the beats stay the same.** The creator's timestamps run about 0.3–0.5 s
ahead of the timeline (for example, "Noob! Run!" is at 15.95–17.51 and "I am running!"
at 17.55–19.28). Every time below is the timeline's time.

Order: the sound preview first (review gate, send), then the local stills and geometry
probes, then CI on the changed ranges only (reusing run 47156568670's frames), the
review gate, and send.

---

## 1. Sound

### Rule 1: no ducking, a flat gain structure, an ambience floor

- **New opt-in flat mode in `src/audio.py`** (`"mix_mode": "flat"` in the episode file;
  every other episode keeps today's mix):
  - no sidechain duck, no `keep_under`, no vacuums;
  - each line is levelled on its own, then goes through a gentle 2:1 compressor
    (10 ms attack, 200 ms release, soft knee);
  - music and ambience follow written gain automation only, a dB value per time
    with 0.8–1.2 s linear-in-dB ramps, so nothing moves between words.
- **Levels, by the creator's spacing.** Each stem is measured as the 95th percentile
  of its 400 ms RMS, and the voice the same way.

  | stem | creator | v7 target (relative to the dialogue's -11 dB) |
  |---|---|---|
  | dialogue | -10…-12 peaks | 0 |
  | music bed under talk | -21…-23 | -11 |
  | chase | -17, dipping to -22 | -6 / -11 |
  | drone swell | -16 | -5 |
  | ambience floor | -32…-34 | -22 |
  | piano reprise | -24 | -13 |
  | morning birds and breeze | -32 | -21 |

- **Pushback on the absolute numbers.** Taken as absolute values, dialogue peaking at
  -11 dBFS would leave this chapter about 7–8 dB quieter than chapters 1–10, which are
  all mastered to -15 LUFS. YouTube turns loud videos down but never turns quiet ones
  up, so Ep0 would sound weak next to the rest. We keep the creator's exact spacing
  between the stems and master the whole chapter to -15 LUFS like the others. The only
  thing on the master bus is a safety peak limiter (-1 dBTP); with the 2:1
  compression already done on the voice, it barely acts.
- **Ambience floor under every shot, never missing:**
  - 0–12.15: the meadow breeze;
  - 12.15–50.32: one continuous low chasm wind (no hiss, low-passed);
  - 52.32–end: the morning breeze and birds.

  The only silence is the black at 50.32–52.32, which stays dead silent on purpose:
  it is the slam cut of the blueprint, and the screams cut there. I'm telling the
  creator about it in case they want the floor through the black too.

### Rule 2: one musical spine in D minor (the opening cue's key)

**0–12.15, the opening motif** (`theme_soft`):
- flat at -11 relative (≈ -22), with no dips;
- at "stopped" (the freeze, 12.15) it cuts with a single 0.25 s digital freeze
  glitch: the last 40 ms of the music stuttered 5 times, fading and low-passed;
- the harsh static crackle is removed.

**12.55–22.95, the chase** (new cue `chase_dm`):
- 144 BPM in D minor; taikos, toms and a dark bass ostinato on the opening motif
  (D F A G F E); no snare rattle, no dissonant cluster, no clicks or pops;
- it starts with a one-beat pickup into the downbeat at 12.95 and runs exactly
  6 bars, so its last hit lands on the downbeat at 22.95 (the cut into "Oh! The
  bridge…"), then stops dead, leaving only the chasm wind;
- level: -6 relative (≈ -17), dipping to -11 (≈ -22) for "Noob! Run!" and "I am
  running!" (ramps 15.1→15.95 down and 19.3→20.1 back up);
- the hit at 22.95 is short and low (under 200 Hz), so it punctuates "Oh!" without
  masking it.

**22.95–38.07: no music**, only the wind floor, the dialogue and the hang's sound
(as asked).

**38.07–50.32, the drone** (new cue `null_drone`):
- one deep sub-bass D plus a low-brass fifth;
- it swells from s7a to -5 relative (≈ -16) under "REALITY HAS BEEN CORRECTED",
  holds through the shockwave and the fall, and cuts with the slam at the black;
- the old `abyss` cue and the three brass hits are removed (one drone only).

**52.32–59.92, the morning:**
- the roaring wind/hiss is removed;
- a crisp portal woosh (52.35–52.9);
- a soft leafy grass thud where he lands (fixed: it was misplaced in v6, now at the
  landing frame ≈ s9b+0.33);
- the morning bed: birdsong plus a light low-passed breeze at -21 relative;
- a soft piano reprise of the opening's warm D minor chord (D-A-F) at -13 relative
  (≈ -24), from 53.95.

### SFX: sparse and soft, nothing that rattles

- **Removed:** the crackle, the 34+8 per-percent erase clicks, the 28 footsteps
  across the chase, the void static, the air rush, the vacuum dip and the brass hits.
- **Kept or added, one each:**
  - B: a soft digital tear for the deleted tile (17.7);
  - B: a hammer-equip shimmer (18.3);
  - C: a whoosh for each swing (19.35 and 20.3);
  - C: the BTools gizmo snap (19.6) and the ramp snap (20.6);
  - C: the kick plus the block's soft dissolve (20.0);
  - C: the landing on the ramp (20.68);
  - D: 5 soft wooden steps and a dusty skid (21.85–22.15);
  - 6A: the planks' erase (one soft tear), the grab grunt and wood creak (as v6);
  - 6A: the pickaxe let go at 26.5, falling clean into the chasm (no clink: the plank splinter and the air-fall cover the moment; a sound of its own is left for the creator to ask for);
  - 7A: the shockwave (one low boom);
  - the hang and the morning as v6, minus anything listed above.

### The reality meter (join)

| when | meter | drops |
|---|---|---|
| 12.95–15.45 (4A/4B) | 100 → 52 | 48 |
| 17.7–18.9 (B, the tile deletes) | 52 → 38 | 14 |
| 20.0–20.7 (C, the kick and ramp) | 38 → 18 | 20 |
| 21.2–22.4 (D) | 18 → 4 | 14 |
| 26.2 / 26.33 / 26.47 (6A) | 4 → 1 | 3 |

The meter drops are silent (no per-percent clicks).

---

## 2. Picture: the BTools escape, 15.5–26.15

Shot boundaries (offsets on the existing beats):
- A 15.5–17.5;
- B 17.5–19.0;
- C 19.0–21.0;
- D 21.0–22.5;
- E1 22.5–23.3;
- E2 23.3–26.15.

**Shot A, 40 mm.**
- Steve stands by the sign on the Minecraft end, leaning toward the obby, waving
  urgently: "Noob! Run!".
- He walked there during 4A, and from 15.3 he stays anchored at (2.45, -27) until E2.
- **Which hand:** the creator asked for the pickaxe in his left hand and the wave with his right. That is
  how he has held it since 2A (the rig's "sr" is his left), so it stays exactly as asked. An earlier draft of
  this plan wrongly called this a pushback.

**Shot B, 30 mm, low front-3/4, pulling back ahead of the Noob.**
- He runs his lane, leaning 18°, pumping his arms.
- The checkerboard wave deletes the obby tile in front of him (the last tile plus the
  first three rainbow pieces), a ≈4 m gap from x -9.0 to -4.0.
- He whips out the BTools hammer (built in wireframe → solid in his right fist):
  "I am running!".

**Shot C, 28 mm, low side angle** (the sunset and collapsing pillars behind).
- He leaps at 19.15.
- At 19.6, mid-air, a swing: the cyan wireframe box plus the RGB move gizmo snap a
  neon block under his right foot (at x ≈ -7.0).
- He lands, kicks off at 20.0, and the block goes checkerboard behind his heel.
- A second swing snaps a ramp wedge onto the planks at 20.6, and he lands on it and
  runs.

**Shot D, 35 mm, from behind Steve looking back across the bridge.**
- Steve, arm out to catch him.
- The Noob sprints over the last planks and skids to a stop in front of Steve
  (dust, 21.85–22.15), lowers the hammer and notices the sign by Steve's head.

**E1, 50 mm:** an insert on BRIDGE UNDER MAINTENANCE ("Oh!" lands here).

**E2, 40 mm two-shot** (the Noob left, Steve right).
- The Noob puts the hammer away (it dissolves into pixels) and points at the sign
  with lip-sync.
- Steve's catching arm drops slowly, he blinks once, then the deadpan stare.
- **Pushback, timing:** the creator asked for the planks to flash checkerboard at
  25.5. The line ends at 25.61, and a flash at 25.5 would land on "…nance!" and eat
  the deadpan beat. Instead, a first checkerboard flicker runs under their feet at
  25.85, so E2 still ends on it, and the planks erase at 26.15 (6A) as in v6.

## 3. Picture: the other fixes

**Noob intro (2B, 5.2–7.0).**
- His right arm hangs naturally, 10° out.
- His left arm goes up high and waves for 2 energetic cycles, with a head tilt; his
  torso no longer rocks.
- **Pushback, elbows:** the Noob is an R6 Roblox avatar, whose arms are single
  blocks with no elbows. Bending them would break his look, so the wave comes from
  the shoulder (a ±22° rock with a little wrist-like twist).

**The hang (26.15–38.07).**
- Steve's left hand sits on top of the pier's top plank edge (palm on top, the hand
  over the rim), not in front of a post.
- His right arm hangs straight down (-170°).
- The Noob hangs from his left wrist inside Steve's fist (measured by a probe: zero
  gap, a slight overlap).
- The Noob's right arm is bent in at his chest (no more U pose), with a gentle noise
  sway on his legs.
- **How:** his lowering comes from the grip geometry (Steve's arm length plus his
  arm length), rather than a fixed 0.85 m. It works out at about 0.8–0.9 m, and the
  probe proves the contact.
- The pickaxe leaves Steve's hand at 26.5 and spins down into the chasm, out of
  frame within 10 frames. Its release time goes into the motion-blur cuts, so no
  streak can smear by the Noob's leg.

**The storm (38.07–47.8).**
- The silhouette is kept.
- Fix 1: the bolt geometry (the thin white wire) is deleted; the lightning flash
  light stays.
- Fix 2: the fog volume becomes 5× wider, with a density falloff to zero well before
  its sides, so no box edge can show.
- Fix 3: the shockwave becomes a translucent torus (Transparent mixed with a
  magenta-white Emission 4.0 through Layer Weight Fresnel 0.25, plus glow). It grows
  from behind the silhouette toward the camera and is stopped before it reaches the
  lens.

**The fall (8A, 48.12).**
- The shockwave throws them away from the wall: from the shockwave onward they're
  pushed out so that at 8A's first frame they're already 1.5 m further screen-left,
  and they stay clear of the wall in every frame.
- **How, not a plain shift:** simply starting them 1.5 m further away would make
  them jump at the cut.
- A per-frame probe checks the clearance of both rigs' bounding boxes from the wall.
- The 49 toast and the framing are unchanged.
- **Found while building v7, the real cause of the clip:** v6's wall check for Steve
  (`_steve_world_pts`) left his points in his rig's own space (his rig is instanced
  by a holder), so it never caught anything, in the hang or the fall. v7 measures
  in the world: in the fall both stay 1.4–3 m clear of the wall (probe, 47.8–48.8).
- The hang's wrist grip: the Noob is placed by the end of his arm on its own axis
  (v6 used the bounding box's top, which shifts as he swings, the visible gap). The
  arm's end now sits 0.07 m up through Steve's fist at every frame of the hang.

**The portal (9A, 52.32–53.92).**
- The 3D obsidian portal (`portal.py`, already built in the forest scene and hidden
  in v6) comes back, upright and facing the camera, high in the blue sky above the
  canopy, with its violet swirl. It replaces the flat magenta splat.
- It is open from the first frame after the black (52.32), not 52.0: the screen is
  black until 52.32.
- The Noob drops out at about 52.8.
- From 52.85 it collapses on its local X/Z (1 → 0 over 10 frames), with a ring of
  fading purple spark cubes, all gone by 53.5.
- No portal edge in frame after that.

**Faces.**
- The Noob at 55.3–58.2 ("Whoa… where am I?"): a curious round "O", eyes a touch
  wide, the mouth corners neutral (not downturned).
  - **Pushback, the brows:** the classic Noob face has no brows; adding them would
    change the character. The wonder comes from the eyes and the O.
- Steve at 57.9–59.9: his upper lids 15% lower than the stunned look, a cautious,
  suspicious squint, the brows slightly down (not joined).
- Kept as is: the landing, the stand-up, and Steve walking in screen-left.

## 4. Checks before anything is sent

- **The sound:** stem levels measured against the table above;
  `tools/review_part.py`; then the part-reviewer with the notes word for word.
- **The picture:**
  - local stills at every timestamp the creator cited (5.5, 15.5–26 at every shot
    plus 19.6/20.0/20.6, 27, 28–37, 39, 40–46, 47, 48, 52.0–53.5, 54–59);
  - geometry probes: the hand contacts, the wall clearance, the portal gone by 53.5,
    the shockwave never reaching the lens;
  - CI renders only the changed ranges.
- **After the render:** `review_part.py --previous <v6> --changed <ranges> --aspect
  16:9`, then the part-reviewer, fix until PASS, then send.
- **Ep1:** the last frame's staging is unchanged; only Steve's squint is new. The
  Ep1 opening re-render, still pending since v6, will match it.

## What the review rounds changed (2026-12-05)

Preview `preview-movie_ep00_v7-r5` (CI run 47571705998) passed the part-reviewer after 4 rounds.
- C (the leap): camera below the deck on the -y side, front three-quarter (x+2.4, y_n-6.8, deck-1.0); the
  finish pad beside the gap and the takeoff row's near tiles go in B's wave; the takeoff tile and the ones behind
  it crumble behind his heel (19.27-19.55), so the block snaps over open air.
- E2: the Noob acts the line (bounce, head rock, a jab/nod/dip on each stressed syllable); the planks blink
  checkerboard at 25.85 / 26.02 / 26.10 (on the hammer's dissolve sound), before 6A erases them.
- The hammer stays in his hand until 25.85 and dissolves there; the grip is placed by the Noob's visible arm end
  (WRIST_IN 0.10, WRIST_BACK 0.135).
- The shockwave ring: emission mix capped at 0.16, faded out by ~47.23 (before the frame edges).
- 8B (the 0:49 toast) uses v6's own fall: v6's picture frame for frame. v6's wall check measured Steve's mesh
  in the rig's local space and never moved anything; v7's real check (and the 1.5 m offset) applies to 8A only.
- Portal: the Noob exits from 52.57; the collapse starts 52.92 and is gone by 53.33.
