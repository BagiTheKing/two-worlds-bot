# Episode 0 v6: the creator's rebuild (2026-12-02), shot by shot

The spec is the creator's blueprint, saved word for word in `story/movie/ep00_blueprint_2026-12-02.md`. This file
turns it into the build: the new clock, every note and its fix, and the choices we made where the blueprint left one
open (each with its reason). v5 (`preview-movie_ep00-v5`) stays as it is; v6 is a new chapter build.

## What is reused, what is new

- **Takes:** the published takes, all 15, exactly as published (`movie/ep00_published`, lifted by
  `tools/movie_ep00_voices.py`: no clean takes were kept, so the published run's own code rebuilt its bed - music,
  ambience, effects, all seeded - on its own timeline and that bed was subtracted from the published mix, then each
  line gated; low and mid bands cancel to -14..-25 dB). No new take, nothing sent to the speech service.
- **Sound:** a new chapter build, `episodes/movie_ep00_v6.json` (`tools/movie_ep00_v6_local_sound.py`, then
  `tools/movie_ep00_v6_join.py` -> `movie/ep00_v6`, 59.92 s, -15.0 LUFS). Sound preview
  `movie/ep00_v6/ep00_v6_sound_preview.m4a`.
- **Picture:** must be re-rendered: the blueprint changes the timing, the light, every shot's acting and five shots'
  content. The creator asked for this rebuild (section 3: "Complete 16:9 Rebuild"), so this is not the "don't render
  the whole episode" case; the renderer keeps v5's sets (the finale's egg, the bridge, the stub, the meadow) and
  re-stages on them. `src/lookdev/movie_ep00_v6.py` (v5's `movie_ep00.py` is kept untouched for v5).

## Choices we made (the blueprint left them open, or two notes disagree)

1. **"Mine... heh, and his."** Section 3 writes a "heh"; section 5 says keep Steve's opening narration. We keep the
   published takes ("Mine..." / "...and his.", the second read "a little amused" already), so the narration the
   creator praised is untouched. A "heh" would be the only new take in the chapter; say the word and it is recorded
   in the same voice.
2. **The light: the finale's twilight (FINALE 2/5), not daylight.** The creator decided on November 13 that the hang
   stays in Episode 0's daylight; this blueprint supersedes it ("Match the island lighting to FINALE_2of5", Shot 1's
   golden-hour sun, the purple-sunset mist). The hang starts in the golden light and darkens into the magenta
   uplight as before.
3. **Null is never seen (the spoiler).** No checker head, no smile, no torso: a storm of black voxel debris and
   magenta lightning rising from the abyss mist, the silhouette of two huge shoulders inside it, and one 6-frame
   flicker of magenta static / white glare where a face would be. The voice is the published take, in a 3.5 s void
   reverb. His reach toward the ledge (v5) becomes the storm's shockwave that rips up to the pier.
4. **The meadow and Episode 1.** Episode 1 v8 opens on Episode 0 v5's exact last frame (Steve tiny on the hill,
   right behind the Noob's head: the very tangent the creator flagged). Moving Steve 2.5 m screen-left in Ep0 means
   Ep1's first shot (its first ~1 s, the same camera) must move him too, or the join jumps. That is a short range
   re-render of Ep1's opening (`new_range`), done once Ep0 v6's last shot is approved.
5. **The pickaxe is lost in the fall.** It slips out of his hand and goes into the chasm (the blueprint). Steve has
   no pickaxe for the rest of the chapter; in the meadow (24 hours earlier) he has his own again (Ep1 shows it).

## The clock (seconds of v6; the blueprint's times in brackets)

| Shot | v6 | Beats | Lines |
|---|---|---|---|
| 1 Two worlds wide | 0.00-3.50 [0-3.5] | s1 | vo_1 0.10 |
| 2A Steve / 2B Noob | 3.50-5.20 / 5.20-7.00 [3.5-7.0] | s2a, s2b | vo_2 3.60, vo_3 5.25 |
| 3A the seam / 3B the sky | 7.00-9.15 / 9.15-12.95 [7-13] | s3a, s3b, freeze 12.15-12.95 | vo_4 7.05, vo_5 9.15 ("stopped" ends ~12.0) |
| 4A-4D the collapse chase | 12.95-21.95 [13-22] | s4a 12.95, s4b 14.95, s4d 19.35 | steve_run 15.95 (4C), noob_running 17.55 (4D) |
| 5A run / 5B sign / 5C two-shot | 21.95-26.15 [22-26] | s5a 21.95, s5c_deadpan 25.35-26.15 (0.8 s dead silence) | noob_bridge 22.95 ("Oh!" 23.1; 5B 22.95-23.8, 5C from 23.8) |
| 6A dissolve / 6B hang / 6C faces | 26.15-38.07 [26-37.5] | s6a 26.15, s6_pick 26.65, s6_grab 27.15, look_down 34.83, darken 35.43 | noob_respawn 27.95, steve_no 32.51, noob_oh 34.11, steve_what 36.43 |
| 7A pull-back / 7B push-in | 38.07-47.77 [37.5-46.5] | s7a 38.07 (the storm rises), shockwave 46.87 | null_1 40.27 (flicker at ~42.6) |
| 8A the pier goes / 8B the fall | 47.77-50.32 [46.5-50] | ledge_gone 47.77, s8b 48.72 | screams 48.12 (cut at the black) |
| black: 24 HOURS EARLIER | 50.32-52.32 [~49.5-51.5] | black | (typed 50.74-51.32) |
| 9A rift / 9B landing / 9C close | 52.32-59.92 [51.5-60] | s9a 52.32, s9b 53.92 (the landing), s9c 57.92 | noob_where 55.32 ("Whoa" 55.7, "where am I?" 56.9-57.8) |

The REALITY meter (`fx_times.meter`, 1% a drop, 100 -> 1): 95% at 13.3, 69% by 14.9 (4A), 59% by 15.9 (held over
4C), 31% by 20.1, 18% by 21.8 (4D), 4% by 22.9 (5A), 1% at 26.5 (6A). No empty sky beat: 4D stays on the platforms
tearing away behind his heels.

## Every note and its fix

### 1. Story
- **Null's identity spoiled (0:36-0:45)** -> choice 3 above (shots 7A/7B).
- **Island light to FINALE 2/5** -> choice 2; the world shader and the abyss fog (4A below).

### 2. Picture
- **Pickaxe vanishes (0:23.5-0:24.0)** -> 6A: it slips from his hand at s6_pick (26.65), tumbles down the chasm under
  gravity (ease-in), clatters off the pier on the way.
- **Floating before the grab, then a snap (0:24.0-0:25.0)** -> 6A: the planks dissolve under their feet, they drop
  0.5 s, Steve's left hand slams onto the pier's top plank (s6_grab 27.15); the Noob is caught by the wrist.
- **The dead hang (0:25.5-0:35.5)** -> Steve: left hand on the pier top, arm straight over his head under load
  (a 2-3 deg tremble); right arm straight down, his hand closed on the Noob's LEFT wrist; the Noob ~1.1-1.2 m below,
  his left arm up into Steve's grip, the rest of him hanging with a pendulum sway and slight kicks. The Noob's root
  is placed from Steve's hand every frame (the blueprint's Child Of). Heads turn to each other on "Can you
  respawn...?" / "No." / "Oh.", then both look straight down as the magenta glow rises (look_down 34.83).
- **Steve inside the dirt wall, rigid spread-eagle fall, the debris clump (0:46-0:48.5)** -> 8A: they peel out 1.2-1.5
  m from the cliff along the chasm before they drop (clearance checked numerically); 8B: elbows bent 45-60 deg flailing
  in alternating 6-frame cycles, knees kicking out of phase, spines rolling +-15 deg, broken planks spinning past;
  no debris near Steve's hand.
- **Hard horizon line; the empty sky at 0:19.5-0:20.0** -> no ground plane in the void: the sky and abyss are one
  gradient (abyss purple #2B104A-#5E2A84, a soft peach-lilac haze band #C98FB8-#F5B895, evening blue #3A66B8-#1B2D6B,
  smooth interpolation), with a volume fog (density 0.006, #6E3FA3, anisotropy 0.25) under the islands. 4D never
  holds on empty sky.
- **Black sticks near the sun (0:08-0:12)** -> 3B: the birds that read as sticks are removed from that shot.
- **Frozen intros (0:03-0:05)** -> 2A: Steve shifts his weight, swings the pickaxe up onto his shoulder, blinks, a
  breathing handheld drift. 2B: the Noob drops the 90 deg arm, leans forward and waves with bent elbows, grinning.
- **The bridge gag's dead acting (0:22.0-0:23.5)** -> 5C: the Noob 3/4 to camera, pointing at the sign, mouth on the
  take; Steve stops dead, shoulders drop, a slow blink, a sideways glare. The drums cut on "Oh!" and the deadpan gets
  0.8 s of total silence.
- **The tiny tilted obsidian portal, the horizontal spit-out, the teleport to standing (0:51-0:52)** -> 9A: the sky
  rift from Episodes 1-2 (the jagged magenta rim, glow, energy motes) opens high over the cherry canopy, scale
  0 -> 1 -> 0 over 35 frames, closed before the camera tilts down; the Noob tumbles out through petals. 9B: he lands
  (squash 0.85, rebound 1.08 in 12 frames), a puff of grass and 15-20 petals, pushes up off the grass with both
  hands, stands, shakes his head.
- **Glossy faceted Noob head, arms locked, mini-Steve on his head (0:52.5-0:55.5)** -> the matte head (as the finale
  chapters: smooth-shaded, roughness ~0.6, low specular); arms alive; Steve's walk moved screen-left until he sits
  in the left third of 9C, clear of the Noob's head (the Noob faces us there, so that is his right shoulder; 2.5 m was
  not enough at that lens: his head fills the middle third), walking down the hill and freezing mid-stride (choice 4).
- **Shorts UI and vignette** -> the master has no watermark, no captions, no vignette (`no_watermark`, `no_captions`,
  `vignette_off` on the timeline; `src/movie_assemble.py` honours the first two, added keys); the meter, the
  achievement (top left) and the 24 HOURS EARLIER card stay.

### 3. Sound (`episodes/movie_ep00_v6.json`)
- Kept: the published takes; `theme_soft` under the narration (gain as published).
- **On "stopped" (12.15):** the score cut dead, the sound buffer-freezes (the last 50 ms stuttered 4 times), a
  digital crackle and glitch; the meadow and its birds stop there (the silence device).
- **The chase (12.95-23.07):** the bouncy `chase` cue and the erasure bloops are gone; the finale's `war_drums`
  (taikos, toms, a dark ostinato) from a low brass hit at 4A, the Ep5/6 deletion sound (`erase`: bit-crushed tear,
  reverse-air suction, sub drop) on 24 vanishing blocks, three voxel `shatter`s, the Noob's footsteps; the drums cut
  dead on "Oh!".
- **The deadpan (25.35-26.15):** 0.8 s of total silence.
- **The bridge (26.15):** no slide-whistle: a glitch, a big `erase` tear, splintering planks (new `splinter`); the
  pickaxe clinks twice on the pier and falls away with a whistle of air; the grab: a thump and frantic scrambling
  scrapes (new `wood_scrape`); then the chasm wind (`void` and a whistling `gust`).
- **The darkening (35.43):** a sub drop; the finale's `abyss` cue takes over to the black.
- **The storm (38.07-47.77):** a rising rumble, glitch static; the voice in a void reverb over a low dark brass hit and
  a sub pressure swell; a flash on the face flicker; a riser into the shockwave's `detonation`.
- **The drop (47.77-50.32):** splintering pier, shatter, rushing air, the screams; the achievement chime; a reverse
  whoosh slammed into black (`horror_slam`), the screams cut by the black, silence, then typewriter keys (new
  `typewriter`) under 24 HOURS EARLIER.
- **The meadow (52.32-59.92):** no UFO warble: the rift's tear (`rip`, `plasma_crack`), rushing wind, cherry
  branches (`vines`), a heavy grass thud with a puff, then the morning (`morning`: breeze, leaves, birdsong), his two
  steps as he gets up.
- Clicks: two spikes that were already in the published takes (the Noob's glottal "Oh", the voice's first crushed
  syllable) are held down in the join.
