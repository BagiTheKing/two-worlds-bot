# Movie Episode 8: "Steve Was Hiding Something" — the hidden portal (16:9, 61.24 s)

The creator's 16:9 blueprint and fixes (2026-11-27: `story/movie/ep07_ep08_notes_2026-11-27.md` points 1-3 and the
session's notes on the published Short). Episode file `episodes/movie_ep08_steve_hiding.json`; sound `movie/ep08`;
renderer `src/lookdev/movie_ep08.py` (imports `movie_ep07`, as Ep7 imports Ep6). **Null is never seen**: Ep8 ends
on the blazing violet portal and a magenta crack, a hard cut into frame 1 of `ep10_part1_null_entrance` (his claws
bursting through). **Never the obby** (except the one-frame glimpse through the first portal in the flashback).

**One place, one light, no seam with the finale.** Ep8 is built in the finale's own forest clearing (the set of
`ep10_part1_null_entrance` / `video_2.mp4`): tall grass, a dark oak forest, distant snow-capped voxel mountains seen
past the portal. The clearing is the same; only the time of day moves: golden sunset at the landing, deep twilight
blue by the forgiveness, and at the ignition the finale's exact light (deep indigo sky, the portal's violet bounce on
the grass and trees). Shot 5B frames the portal on the finale's camera plane, so the cut into Null's entrance is
frame to frame.

## What the published Short got wrong (the creator's notes) and what we do instead
| published | movie |
|---|---|
| 0:00-1.5 a scream next to Null in the obby | cut (Ep7 ends on Patch's emergency warp); Ep8 opens on the warp flash clearing onto the grass |
| a flat sunlit green yard, a solid 5x5 wall of leaf blocks round the portal | the finale's forest clearing; a freestanding obsidian frame under an oak, draped in hanging vines and 6-8 overgrown moss/leaf clusters, two of which Steve pulls off by hand |
| harsh flat midday sun throughout | the sun keyed from 12 degrees (warm golden, #FFBE85) at 0:00 to -4 degrees by the ignition; the world sky shifting to deep midnight indigo (#070B1A); the twilight complete by shot 4B |
| the BTools hammer clipping into the Noob's hip (0:02, 0:03-4, 0:11-14) | gone (the void took it in Ep6); Steve has no pickaxe either |
| a glowing white cube floating between their waists (0:23.5-26.5); a dark-green block hanging in the sky inside the portal (0:23-26.5) | nothing in the set that isn't built on purpose: the stills are checked for strays, the Outliner too |
| flashback: Patch's cyan laser into the empty sky, a white flash, translucent Steve frozen 5 s with one arm out, a purple cube clipping into his chest | a smooth desaturating dissolve into cool hazy twilight blue; past-Steve *acting*: sets the last obsidian block, strikes flint and steel, the portal flares (a split-second glimpse of colourful obby blocks through the violet haze, then dark purple static rippling round the edges), he steps back in quiet awe |
| the Noob's `:)` flash at 0:10.5 before "So all of this is your fault?" | no smile: hurt brows from the dissolve back on |
| frozen faces: `:o` held 3 s, `:)` held on "...weird blocks", Steve's dead stare through his speech | lip-sync on every line; the Noob's brows pinch then relax into a crooked smile; Steve breathes, looks down, blinks before "Your side", lifts his eyes to the Noob, dips them on "...what it would cost" |
| a stiff plank arm and a missed fist-bump (0:24-26.5) | a gentle shoulder pat: the Noob's right elbow bent ~45 degrees, his hand on Steve's left sleeve for 10 frames, then dropping to his side |
| 0:27 a blinding pinkish front light; both characters vanish for 0.5 s | dim ambient; the violet light comes from the portal behind the camera and sweeps across their faces; nobody vanishes |
| a cartoon sci-fi warble as they turn | a deep 45 Hz obsidian THOOM, the leaves rattling, the crackling plasma hum; the piano and the crickets cut dead |
| "...I didn't do that." in Patch's voice (the voice swap) | Steve's own deep voice, a breathless whisper close to the mic (a new take) |
| the portal: pastel swirl -> flat purple -> a window with a bobbing mini checkerboard face; NEXT: THE END card | the finale's deep violet plasma shader, one look; no face; no card; the magenta crack, then the hard cut |

## Decisions (ours)
- **Lines.** All eight kept lines are the original takes (`movie/ep08_published`, rebuilt from run 41851020512):
  "You had a PORTAL?!", "I built the first one. Before I met you." (now voice-over on the flashback), "That's
  where it started." (voice-over), "So all of this... is YOUR fault?", "I wanted to see the other side. Your side. I
  didn't know what it would cost.", "...I touch weird blocks all the time.", "That's not the same.", "Kinda is.".
  **One new take:** Steve's "...I didn't do that." (the published line was Patch's: kept `unused`). The two
  screams are cut (kept `unused`).
- **Sound.** Ep7's warp chime rings over the cut (0.3 s before it). Ep8 is dry and outdoors: a new `evening`
  ambience (a light breeze through the oaks, a leafy rustle on the gusts, faint crickets fading in as the light goes),
  in sharp contrast to Ep7's hall. No music on the landing (0-11.5 s): grass, vines, steps. The published
  melancholic score from the flashback to the ignition: the `memory` cue over the flashback, `theme_soft` under the
  confession and the forgiveness (swelling a little on the quiet two-shot), **cut dead on the ignition** with the
  ambience. The ignition: `obsidian_boom` (a 45 Hz THOOM, leaves rattling), `plasma_hum` (the violet plasma's
  crackling hum), then on the dread hold the hum nearly gone over a faint `pressure` sub; `plasma_crack` on the
  magenta crack; `stone_groan` 0.25 s (6 frames) before the end: the J-cut into Null's claws gripping the frame.
- **REALITY** 30% (Ep7's end) until the ignition; it fractures 21 / 30, then 12% (the movie's white bar).
- **Light** (keyed on the beats): sun elevation 12 degrees (#FFBE85) at 0:00 -> ~6 degrees at the flashback's end
  -> 2 degrees at the confession's end -> -4 degrees by `hush` (51.9 s); the sky from warm amber to #070B1A.
  The flashback is its own light (cool hazy twilight blue, desaturated). A violet area light (#B833FF) inside the
  portal frame: 0 W until `ignite`, ramping to ~220 W over 0.4 s. No front fill on the turn.

## Places (metres; the ground at z 0; the clearing of `ep10_part1_null_entrance`)
To be fixed against the finale renderer's set when `movie_ep08.py` is written: the portal stands where the finale's
portal stands (its frame 4 x 5, freestanding, under an oak's canopy edge), the cameras of shots 5A/5B on the finale's
opening camera plane. Steve and the Noob land ~6 m in front of it, Patch hovering above them; the reconciliation
two-shot ~3 m in front of the frame.

## Shots (times from the CI voices run 46064416479, 61.24 s; `movie/ep08/timeline.json`)
| # | time | lens | what | line |
|---|------|------|------|------|
| 1 | 0.0-11.5 | 28 mm wide, low, golden sunset | Ep7's white-cyan flash fades down (0.6 s) onto the clearing, snowy peaks glowing faintly; tumble (0.6-2.2): Steve to one knee on the tall grass (empty-handed), the Noob rolling onto his back, Patch wobbling, steadying; Steve up first (2.2-3.6), walks quickly to the vine-choked archway under the oak (3.6-5.6), pulls two vine clusters clear (5.6-8.0): the ancient unlit obsidian frame; the Noob scrambles up behind him (8.0-8.9), genuinely shocked | "You had a PORTAL?!" (8.9) |
| 2 | 11.5-24.3 | 35 mm medium | a smooth desaturating dissolve (11.5-12.7) into the memory, cool hazy twilight blue: past-Steve sets the last obsidian block (12.7-14.3), strikes flint and steel (14.3-15.7), the portal flares open (15.7): a split-second glimpse of colourful obby blocks through the violet haze, dark purple static rippling round the edges; he steps back, watching in quiet awe; the memory dissolves back (23.3-24.3) | VO: "I built the first one. Before I met you." (17.3), "That's where it started." (20.8) |
| 3A | 24.3-28.5 | 50 mm MCU on the Noob, sunset rim | brows pinch in real hurt, shoulders drop, full lip-sync; no smile, no hammer | "So all of this... is YOUR fault?" (25.0) |
| 3B | 28.5-38.0 | 65 mm close-up on Steve, shallow focus, the peaks fading to indigo behind | head down -12 degrees (guilt), a slow blink, an exhale, Noise breathing on the chest (scale 30, strength 0.02); a 3-frame blink right before "Your side", his eyes rising to the Noob's eyeline on it, dipping again on "...what it would cost"; the sunset deepening after | "I wanted to see the other side. Your side. I didn't know what it would cost." (30.6) |
| 4A | 38.0-43.0 | 50 mm close-up on the Noob | his worried brow relaxes into a warm crooked smile, a slight playful head tilt, lip-sync | "...I touch weird blocks all the time." (39.2) |
| 4B | 43.0-51.9 | 35 mm warm two-shot in front of the unlit portal, the light now deep blue twilight | the Noob steps beside Steve (43.0-44.8), a gentle shoulder pat (44.8-46.3: elbow bent, hand on Steve's left sleeve 10 frames, then down); Steve's tiny reluctant half-smile; the Noob grins back; the two side by side (48.8-51.9) | "That's not the same." (46.3), "Kinda is." (47.5) |
| 5A | 51.9-54.5 | 40 mm two-shot | a deep violet glow sweeps across their faces from behind the camera (no white blowout, nobody vanishes); the THOOM; they freeze, then turn their heads slowly (head, then shoulders) toward the portal; REALITY 30 -> 12 | - |
| 5B | 54.5-61.24 | 32 mm, a slow creeping push-in on the freestanding portal, dark trees and the snowy peaks behind | the portal blazing with the finale's deep violet plasma, purple light across the tall grass; Steve's whisper (off screen); 1.5 s of suffocating silence; a single bright magenta crack ripples across the sheet (60.4); HARD CUT to frame 1 of `ep10_part1_null_entrance` | "...I didn't do that." (56.7, Steve) |

## Picture recipes (from the blueprint)
- The set: the finale's clearing (import its builder); the leaf wall of the Short is gone. The portal: a freestanding
  obsidian frame, organic hanging vines and 6-8 overgrown moss/leaf clusters draped over it; two clusters are
  separate objects that Steve's hands carry off (seen arriving in his hands, dropped in the grass beside the frame).
- Light: the sun lamp's elevation and colour keyed on the beats (above); the world sky blending to #070B1A; the
  violet area light (#B833FF) inside the frame, 0 W until `ignite`, then ~220 W; no front light on 5A.
- The portal plasma: the finale's violet shader exactly (the same material, the same strength), from `ignite`. The
  flashback's portal: the same shader with a split-second obby-block image mixed in and a dark purple static edge.
- The flashback: a desaturated cool blue grade (the compositor or a per-shot world/light swap), a soft dissolve both
  ways; past-Steve a solid rig (not translucent), animated: place (arm swing, a block arriving from his hand into
  the gap), flint (two strikes, sparks), a step back.
- Faces: the Noob shocked (shot 1), hurt brows (3A), relaxing into a crooked smile (4A, 4B), frozen wide eyes (5A);
  Steve flat and guilty, eyes down, the blink, the eyes up (3B), the half-smile (4B), dread (5A). Lip-sync on every
  on-screen line.
- Strays: no hammer, no pickaxe, no floating cubes or blocks; the stills are checked shot by shot.

## v2 (the creator's notes on preview v1, 2026-12-17)

Timing (sound rebuilt from `movie/ep08`, every take kept exactly, Steve's "...I didn't do that." included):
`warm` 2.4 -> 0.7 s, `hush` 0.7 -> 0.25 s (the 3 s freeze after "Kinda is" is now under a second of relief),
`dread` 1.5 -> 0.25 s (about 1.2 s of hold after the whisper, on the fracture). 61.24 s -> 57.84 s; nothing
before 48.77 s moves. The 0.4 s on the Noob's face before "You had a PORTAL?!" needed no retime: the cut comes
0.4 s before the line.

Shots (CI times): 1A 0-3.6 wide from the clearing's open side (the far peaks), out of Ep7's cyan-white warp
flash; 1B 3.6-8.5 from inside the dark opening, the vines part on Steve's face; 1C 8.5-12.68 the Noob front 3/4,
Patch clear beside his head; 2A place / 2B flint and flare / 2C face / 2D the hazy obby glimpse over his
shoulder / 2E face; 3A, 3B (wider: the Noob's shoulder out), 4A; 4B/5A 43.01-52.32 one front two-shot (Steve
left, the Noob right, Patch up left; the pat; the portal ignites behind them, a violet rim, they turn their
heads; nobody swaps sides); 5B 52.32-54.52 low front-right, the three against the blaze; 5C 54.52-56.59
Steve's face (blue-violet light, lip-synced); 5D 56.59-57.84 the membrane close, the 3D fracture.

Fixes: the Noob lands face down and pushes up in 11 frames pitched about his own feet (never under the grass);
four vine clusters hang from the lintel and the two middle ones are pulled aside by Steve's hands (they swing and
stay hanging, nothing tips); the portal light sits in front of the frame's plane (no lit white inner border, the
obsidian takes only the plasma's glow); the flashback's block is held small and pops into the right column,
a flint-and-steel prop, Steve stands and leans over the sill, then steps back, breathes, half-steps in, raises a
hand; the glimpse lasts ~3 s, hazy and shimmering, then dark static; the crack is a jagged line of glowing 3D
shards with forks and sparks; Steve's arms relaxed (not the idle A-pose); the Noob's smile held through his
line and no squint on "Kinda is"; the clean assembly as Ep5 v2 to Ep7 (`"assemble": {"clean": true}`: no
watermark, no burned-in captions, no vignette, the crisp REALITY bar), the bar up for the first 3 s (Ep7 ends
with it up, `meter_open_hold` 3.0) and the last 12% held over the crack.

Pushed back (the creator to decide): the Noob's pixel skin stays (every movie chapter and the finale use it; see the note to the creator);
the Noob's arms stay rigid (the R6 rig has no elbows); the far peaks show in the sunset wide (the range lies at
-x; the twilight shots look at the portal, away from it).

## v3 (the creator's notes on the v2 playblast, 2026-12-18)

The note: the movements were weird (the fall at the start shows it), the vine removal didn't read as removing
anything, the whole thing needs revision, Episode 1 (v10) is the reference, some parts of v1 were better
(the memory), the level to aim for is feature animation; tests at about 360p until the quality is sure.

Opening 0-12.68 re-animated from scratch (`src/lookdev/movie_ep08_open.py`): both fall ballistically from
~3.5 m out of the warp; Steve lands in a crouch on the beat with his right hand on the grass, absorbs, rises with
overshoot (head last); the Noob tumbles, belly-flops, bounces, lifts his head, pushes up in 11 frames, dusts
himself off, wanders. Steve sees the overgrown frame (a guilt flicker) and walks to it on planted feet (the steps
on the sound's footsteps, the hips dipping on contact, arms swinging against the legs). At the vines his hands are
placed by IK on the strands: right hand in, tug, sweep the bunch to the right where it stays hooked; then the
left hand the other way; loose leaves drop. The vines are a darker, bluer green than the frame's moss so the
curtain reads on its own. The Noob sprints in, skids, points ("You had a"), gathers and flings his arms up on
"POR-".

Shots: 1A the fall, low and close (Ep1's landing grammar: contact, kick); 1B the Noob's push-up; 1C Steve's face
as he sees the frame; 1D from behind the frame, the opening framing the whole curtain: he walks up to it and
sweeps the first bunch aside (one held shot, a slow push); 1E closer through the opening, the second bunch
clears his face; 1F the Noob from his left, the point going off screen toward the portal; 1G the stare.

Memory: after the flare, back to v1's one held side angle (his profile lower left, the portal at the right, the
glimpse and the static seen on the swirl), then his face in the violet with the whole head in frame (v2's 55 mm
choker and the over-the-shoulder with his head filling the frame are gone).

Talk: Steve's close-ups reframed so the whole head is in frame and more of his face is seen (v2 cropped the top
of his head and showed mostly hair).
After the first v3 render: the dusk talk lifted half a stop (it measured ~27/255), easing back for the ignition;
Steve's guilt close-up from lower (his downcast face seen, not his hair).

### v3c (the independent review of the first v3 render: FIX FIRST)

- The fall: the Noob no longer lies as a rigid plank. Two bounces, the head comes up groggy and flops back, a fist
  thumps the grass, both legs kick, the head rolls dazed; the anticipation (arms back, chest arched), the hands
  slam down, a pop up through the air about his hips, landing on his feet, one stumble back, arms windmilling.
  Steve's landing breathes (heave, a head shake, the planted arm pushing him up).
- The vines, redesigned as a curtain: four clusters of four strands close the opening down to just above the sill,
  the seam in the middle. Both hands go in at the seam at chest height (the first rustle), grip, lean back on it
  (it holds; he shakes with the effort), sink to gather himself, then tear it apart like stage drapes on the
  second rustle, chest up, his eyes lifting into the frame. The torn halves are dragged along the lintel and left
  pressed against the columns; loose leaves fall from the seam. One held shot from behind the frame, the push
  quickening as the curtain opens on his face (the cut to the closer shot is gone). The arm targets were out of
  his reach before (shoulder 1.37 m, arm 0.6 m: the hands were 15-20 cm off the vines); now they are in reach.
- The "PORTAL" fling is never a frozen pose: arms shaking, bouncing on his toes.
- The stare: from behind the empty frame through its opening, both faces (no backs, no blurred shoulder).
- Memory: the block is in his hand from the memory's first frame and his eyes go from it to its gap; the flint
  and steel from behind the frame through the opening, low: his face over the sill, both hands, three strikes
  (the third catches) and the sparks toward us; he stands further from the frame and leans less (his head stays
  out of the portal); the flare makes him recoil past upright and settle (no snap). The flint-to-side cut is now
  a real change of angle (no jump cut).
- The dissolve back to the present already uses the Noob's close-up (no 6-frame profile stutter).
- Talk: the dusk a further third of a stop brighter and a stronger key; Steve's guilt close-up at eye level,
  nearer his eyeline; he can't hold the Noob's eyes (looks off, eyes never still), lifts to him on "Your side",
  dips on "cost".
- The pat: the hand on the outside of Steve's sleeve, in front of him (the solver's offset had been commented out
  and its penalty pushed the hand behind his back).
- The ignition: a new reaction shot from beside the frame with the light behind the lens (their faces as they
  turn to it, cut in as the heads start to turn); the reveal from the left near the frame's plane (both
  faces in profile lit by the blaze; the side angles behind them showed only the backs of their heads).
  The whisper close-up from his other side (no yellow shoulder at the edge).
- The white outlines on silhouettes against the sky (the mist pass) are cleaned before the haze.

### v3e (the v3d review's must-fix list)

- The Noob's get-up is rebuilt as a physical sequence on rigid limbs, measured from the rig (hip 0.77 m,
  shoulder 1.37 m, arm 0.6 m) and solved as a chain, with his lowest point held on the grass every frame (no
  float, no sinking): a sprawl after the bounces (one arm past his head, one by his side: never a T), a groggy
  head lift, a fist that comes up and thumps the grass, a kick; the heave (chest up, arms sweeping round) and
  the slam (both hands planted ahead of his shoulders); the push (hips up into a pike, toes dragging in); a frog
  hop that brings both feet in under him with the hands still planted; the roll up over his feet, past upright,
  into the stumble. His face stays up to the camera through the push. The push shot is wider and rises with him.
  Sound: the fist thump, the hands' slam, both feet landing, the stumble step (mixed into `audio.flac`, listed in
  the episode's `sfx`).
- Steve, while the Noob is down: he gets his breath, shakes out the hand that hit the grass with a glance at it,
  rolls the shoulder, his weight shifting.
- The curtain: a front row of four strands and a back row of three in their gaps, bigger leaf cells: nothing
  behind it shows through the leaves' holes (his face had read as glasses and a hat). The tear follows his hands:
  each half moves as far as the fist holding it, and the outer cluster is gathered into the same fist as it
  reaches it, so both halves end in his hands, pressed to the columns.
- The Noob in the vine shot: he turns round to Steve, dusting himself off, backs off a few steps and watches him
  in the clear (his face to the camera): puzzled head tilts, a scratch of the head, then the double take at the
  tear and the sprint.
- Memory: the last block is pushed from his hand into its gap (it grows as it goes, a small bump as it seats on
  the sound's thunk); less depth blur in the place shot. He sets off for the sill before the flint cut (no empty
  frames) and turns the short way round (never his back). The side angle cuts in after the flare's recoil (his
  head never in the plasma).
- The talk: Steve three-quarter to the camera in the two-shot (his face was edge-on), eyes on the Noob; alive
  (weight drifting, a breath out as the hand lands, a small shrug on "That's not the same"); a real smile and a
  nod on "Kinda is."
- The ignition, one geography: the front two-shot holds through the ignition and pulls back and up so the whole
  blazing frame is behind them, their faces lit from behind (a flinch, a freeze); as they turn round to it, the
  cut to the reverse from the membrane's side (their faces in its light: they turned round, so their sides swap
  with the turn, never across a cut without it); the reveal is the Noob's face, close, drawn toward it; Steve's
  whisper from the same side. The portal light on them lowered (the Noob's head had blown out white). The mist
  cleanup widened (the treetops' dotted fringe).

### v4 (the creator: "the movements are weird... the plants removal didn't read... Episode 1 is the reference")

Re-staged, not retimed:

- **The fall (0–1.8 s):** the Noob belly-flops in profile to the low camera, head toward Steve, both arms flat out
  ahead of him (a superman sprawl: head-on it read as a T). Two bounces, a flutter of the feet.
- **The push shot (1.8–2.8 s, new framing):** high and in front of his near side: his cheek on the grass, dazed,
  his face to us; the head comes up, blinks, drops back; the near fist rises and thumps the grass (fed up); his
  hands come in and plant; he shoves his chest up, arms trembling, eyes squeezed shut.
- **The cut on the action (2.8 s) to Steve:** he looks at the Noob struggling (a wince), then past him: the frame.
  The Noob's pike, hop and roll up happen off screen (we hear them: the shove, the feet dragging in, both feet
  landing). His limbs are single blocks (no elbows, no knees): every on-screen version of that part read as a snap.
- **The walk shot (3.72–4.9 s, new):** from in front of the frame's left column: Steve walks up to it, his face to
  us; behind him the Noob, on his feet, stumbles a step, finds his balance, dusts himself off and backs off to
  watch (NOOB_WATCH moved clear of Steve: visible through the opening in the vine shot).
- **The vines (4.9–8.0 s): ripped DOWN, not parted.** He grips the curtain at its seam; tugs back (it holds, the
  strands stretch toward him, he shakes with it); lets it give, rises onto his toes and regrips higher; yanks it
  down with his whole body: the strands tear off the lintel from the seam outward (a zipper), the middle ones come
  down in his fists, the outer ones drop in a heap at the frame's foot; he flings the two fistfuls aside onto the
  grass and straightens, the frame empty. Foley: the yank, three tears, the heap, the two fistfuls landing.
- **The memory's last block:** now the right column's low block (at his chest, in reach, not over his head);
  the shot from the front left of the frame: the whole column with its gap, his face over the block, the block
  pushed into the gap (it seats on the thunk). His eyes open (they read as closed).
- **The side angle (16–21.5 s):** moved forward: his face reads, not the back of his head.
- **The blaze reverse (50.9–52.3 s):** from in front of the membrane's right half, aimed between their heads: both
  faces in its light, never in the corner or under the meter. **The Noob close-up (52.3 s):** from his left front:
  a new angle and size after the reverse (no jump cut).
- **Sound:** the get-up and vine foley re-timed to the new action; the click at the last cut faded; a peak limiter
  (-1.5 dBFS) so the encoded file never goes over full scale.

### v5 (the v4 review's must-fix list; the creator's v3f note: "the movements weird", "it didn't seem like he was removing them", Ep1 the bar)

- **The push close-up (1.8–3.04)** is now shot from in front of the Noob, low, his head between his two arms
  (the near arm no longer fills the lens). One beat at a time: face in the grass, the head comes up to the
  lens (dazed, a blink), holds, flops back down (a soft thump on the contact); a breath; the hands come in
  and plant; the push, on screen for 0.4 s, the camera rising with his chest. The fist thump is gone (one
  beat too many for the shot).
- **The 180-degree line:** the arrival and the push are on the Noob's side of the Steve-Noob line; Steve's
  close-up (3.04) is now taken along his eyeline to the Noob (12 degrees off it, the Noob behind the lens), a
  near-neutral angle that carries the cut to the frame's side, where the walk and the vines are.
- **The walk (3.62–4.6)** leads Steve: the camera backs up ahead of him, a little to his left, his face all
  the way; the cut to the vines comes 0.3 s earlier (before he crowds the lens).
- **The Noob getting up** is no longer off screen: he pops up at 3.53 and stumbles in the walk shot. His turn
  to Steve is one smooth turn (it snapped at 4.2 when his eyes switched targets), his arms one continuous
  pose (they swapped in a frame), the face no longer jumps from worried to dazed.
- **The vines:** Steve is square to the curtain (the idle pose's 14-degree twist taken out: he read side-on).
  The yank sits back, not toward the lens (his head no longer jumps at us). The whole curtain comes off the
  lintel at once, already falling at the yank's speed: the middle comes down through his fists, the outer
  strands drop and heap; he swings the two fistfuls out at chest height (above the sill now) and flings them
  up and out.
- **The Noob's double take** is a pop back to the lens (head up, eyes wide), not a turn away (his face was
  the side of his head for three frames).
- **The dash at 8.0:** two quick steps up beside Steve, eyes on the frame all the way (no spin, no back).
- **The memory's side angle** back to v3f's (the portal whole, the obby glimpse).
- **Foley:** the head flop, the plant, the off-screen hop and feet, the stumble step, re-timed to the new
  beats; the curtain's tear is now leafy tearing and snaps (it was a low rumble), the heap thuds follow the
  strands reaching the ground, the fistfuls land off screen at 8.17.

### v5b (the v5 review's must-fix list)

- **The push-up** is driven by the chest's angle (rigid arms: sliding the hands in had lifted the chest in three
  frames): the chest comes up steadily over 0.56 s, slow at first, the hands sliding in under it. His arms lie
  parallel ahead of him (no T from the front); the head-lift face is hurt and groggy (it read as a smirk), the
  push face a squinting grimace; the camera rises with him.
- **We see him get up:** he holds the push-up while we are on Steve, then the pike, the hop and the roll up
  come in the walk shot, now a two-shot from the frame's face (wide, a little high): Steve walking toward us,
  the Noob getting to his feet beside him, both framed on purpose. The hop and the roll up are a little slower
  (they smeared). The foley follows (the hop's landing 3.93, the stumble step 4.40).
- **The vines:** he grabs a fistful at the seam; the rest of each cluster is drawn toward his fist more slowly
  (bowing), all of it in his fists by the yank (it was all snatched in three frames, half the curtain seemed
  to vanish). The vine shot opens on the lintel the curtain hangs from and tilts down as he arrives.
- **The Noob's double take** brings his hands up as a fistful flies past him.
- **Steve's close-up:** his eyes down on the Noob on the grass.

### v5c (the v5b review's one must-fix)

- **The get-up's last beats** each have their own time (in v5b he went from the grass to standing in three
  frames). The pike now comes sooner, off screen on Steve (we hear it); the walk shot opens on the hop (his
  feet swing in under him, 3.54-3.80); they land with his weight on them (a deeper squash) and he holds the
  crouch a beat (3.80-3.98: a breath, his head comes up, a blink); then he rolls up evenly over 0.42 s, upright
  on the cut to the vines (4.40), his near arm kept in (it swung at the lens). The stumble step is heard on the
  vine shot (4.68). The walk shot can't hold longer: Steve walks into the lens.
- He backs off to watch a second later (he is up later); nothing else changed.
- **Foley:** the pike 3.28/3.44 (off screen), the hop's landing 3.83, the hands pushing off 4.02, the stumble
  step 4.68.
- **v5c review fix:** Steve's hand passed over the Noob's head as he walked by (the head was 0.7 m from
  Steve's straight path, at the same depth). Steve now curves round his friend (the path bows 0.4 m away, the
  feet and the facing follow the curve), swings his arms short and glances down at him as he passes; the walk
  camera sits a little further right and higher, so the Noob (nearer the lens) stays clear of Steve's arm.
