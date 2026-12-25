# FINALE 4/5 and 5/5, the redo (from the creator's notes of 2026-12-24)

One climax, played as one scene. The beats (each has an AI video as inspiration, `dualforge/inbox/finale45_videos.json`):

1. **The shard of Null.** Null has just blown apart far out over the void (the end of 3/5). His pieces rain down. One lit
   cell comes out of the blast like cannon shot: fast, tumbling, trailing magenta static, on a real arc. It smashes a
   pillar, is knocked off course, and will miss the ledge and drop into the void.
2. **The jump.** "Steve, remember... I am a Roblox player." "DON'T-" The Noob runs and jumps before Steve can hold him. He
   meets the cell in mid-air: the hit throws him backwards and spins him; he hangs on with both hands.
3. **It goes into him.** He forces the cell into his own chest. It fights him, then sinks in. Magenta cracks run over him
   and turn gold; the light bursts out of HIM (chest, eyes, cracks).
4. **The world comes back, the void does not let go.** The shockwave rebuilds the broken world block by block. In the
   middle the void is still open and is closing like an eye, and the Noob, burnt out and limp, is falling into it.
5. **The fall.** The same way Null went: the dark purple mist, the ring of daylight shrinking above him. No respawn from
   there. Steve screams at the edge. "I will not allow this." Patch dives in after him.
6. **The catch and the way out.** Patch catches him by the back of the shirt just before the dark takes him; the jerk of
   the catch, the engines screaming, the climb against the closing ring; they burst out as it slams shut.
7. **Null.** After the quiet of the hill: the Null of 1/5, not a mask. Out of black, blocks crawling together into the
   warped face, one eye, the torn grin, then a lunge at the lens.

Then the meadow, the duck and the hill (to be re-judged with the creator after these).

## Where the videos stand

2026-12-24: the keys are on the free tier, which allows no videos. The creator's Pro plan does, on Google's Flow page, so the
Studio (3.4) now films there: the job is `dualforge/film/finale45.json`, the clips come back on `preview-dualforge-finale45`.
The creator's Studio is connected and filming (first clip back 2026-12-24).
No Blender work before the creator has picked clips.

## The clips, reviewed (what to take, what to change in Blender)

**2_jump** (reviewer: PASS as inspiration; waiting for the creator)
- Take: the planks give and splinter under him (0-1.3 s); the deep crouch on the last plank (1.3-1.7); the plank snaps as he
  goes (1.8-2.2); the cell tumbles in fast from the upper right (2.8-3.1); flash, sparks and ring, head and legs whip (3.15-3.7);
  he flips over it and pulls it in, teeth gritted (4.2-5); sparks stream up past him (5-6.5).
- Change: he hangs in one pose for a second before the hit; the cell stops dead and must drive him backwards; the fall at the
  end is upright and still; Steve has blank eyes and a scowl and must look afraid; the Noob must not smile; no rubber torso;
  a smaller cell with a magenta trail; the camera must go over the edge with him, looking down, and come close once.
- The creator (2026-12-24): make it better: the block's own view coming at them first, then this scene, with a camera that is
  alive. New clips: `2a_pov`, then `2b_jump`.

**5_fall** (not good enough, not shown as a choice): he lies still on a cloud, there is no fall; only Patch's entrance in a burst of light is worth keeping.
**7_null** (reviewer: FIX FIRST, not shown as a choice): a clean smiley with no teeth, a locked camera, flat light, a lunge that stops; not the
Null of 1/5. Worth keeping: the blocks swarm out of the dark and the head clicks together (0.3-1.9), the blank face (2-3.1), one eye alone
(3.1-3.8), the jaw splitting with a black hollow inside (7.15-7.4), the hush before the lunge.

**The test now (2026-12-24):** the same shot (the block's own view, from the frame `dock_from_block.jpg`) by the best model (`2a_best`) and
by the quick one (`2a_quick`). The other shots wait under `later` in `dualforge/film/finale45.json` until the creator has judged this.

**2a_quick** (reviewer: FIX FIRST, not good enough): from a real frame the look and the acting come alive (0.4-2.4 s), but the camera backs away from them,
the Noob grows fingers, and Steve's arms come out of the lens. **1_shard**: the block changes size, Steve looks like a ghost; no.
**3_absorb**: the cracks of light over him, the eyes lighting up and the golden blast are worth keeping (not reviewed yet).
**What we learned:** a loose reference gives a stranger's film; the first AND the last frame must be ours. `pov_far.jpg` and `pov_near.jpg` were rendered in
Blender from the finale's own set (the far one over the bricks of the obby island, the near one with him leaping at the lens). `2a_best` now goes from
one to the other. These two frames are also the start of the Blender version of the shot.
Both frames: reviewer PASS (third round). Before the Blender version: check in 3D that Steve's arm on the Noob's side doesn't touch him.
- **The plan's real menu (read by the Studio, 2026-12-24, in Frames mode):** only Omni 1.2 Flash and Veo 3.1 Lite (10 credits for 8 s); no Veo Quality or Fast.
  So the same shot, from our first to our last frame, is made by both: `2a_omni`, `2a_veo`.

## The leap, in Blender (`src/lookdev/leap.py`, from 2026-12-24)

Compared: the creator's own chat clip (the best: low behind his heels, the leap, the blow with a ring and sparks, the block nearly lost, the clutch, over his shoulder and down the well of cloud);
`2a_omni` (one good idea: the block smashes through a brick slab on its way in; he grows fingers); `2a_veo` (no: a robot from nowhere, fingers, explosions on them).
Taken: all of the first one's beats, the slab from the second. Fixed: the creator's block's-eye view opens it and comes back just before the blow; Steve reaches for him as he goes by;
he falls **below** the cliff edge while he fights for the block (the rock rushes up behind him); the block is white-hot and cools once held, and shows who is inside.

**Rebuilt 2026-12-24 on the published Short's plot** (the creator: the block is always seen from outside, third person; it is one of Null's pieces, flying everywhere; it is not there
to hit the Noob). The look, the leap, the catch and the fall are kept from the version before; the block's-eye views and the hit on the Noob are gone.

| s | Shot |
|---|---|
| 0.0-4.0 | behind the block with the Noob's face in it: over the obby among the other pieces of Null, between the pillars, then it climbs away over their heads; the Noob and Steve small on the ledge (the slab of the first try is gone: it confused) |
| 4.0-8.45 | the Noob watches it go over, turns to Steve: "Steve, remember... I am a Roblox player."; back to the sky, decided |
| 8.45-11.1 | Steve, a hand on his arm: "DON'T- We can find another way!" |
| 11.1-12.3 | behind the block again, over the top of its arc and down towards the void; far below, the Noob breaks into a run |
| 12.3-14.3 | low at his heels: he plants (12.85), leaps, the dock breaks up under him; the block is the one light in the sky |
| 14.3-14.9 | behind the block: he comes flying at it, arms out, the void under him |
| 14.9-16.6 | in profile: he has it, folds it in, holds it (no explosion) |
| 16.6-18.1 | Steve at the broken edge, from below: "NOOB!" |
| 18.1-20.95 | the fall: his face and the block in his arms from the side, then from above; he falls on his back, both in view to the end |

Null's pieces in the first shot are simulated (they fall, bounce off tiles and pillars); afterwards they keep raining down behind everything.

Render: `render_episode.yml` with `new_look=src/lookdev/leap.py`, `prep_dir=movie/leap`, `movie_end=20.95`, `movie_id=movie_leap` (-> `preview-movie_leap`). Sound: `tools/leap_sound.py movie/leap`.
The far world is moved 17 m off for this sequence (`FAR`), so there is nowhere to land.

**v7 (2026-12-24) passed the independent review, and the creator approved it** ("THAT WAS PERFECT"). Next time this is rendered: keep the wire cubes off Patch in 14.3-14.9 (one drifts over it at 14.42-14.50);
Patch a little higher in 8.46-11.1. Still to do: the join with the scene before it, and the end fade comes out once it is joined to what follows.

## The whole chapter 4/5 (from 2026-12-25)

47.5 s. The approved leap (v7) sits in it untouched, 2.5 s in. Times of the chapter:

| s | Shot |
|---|---|
| 0.0-2.5 | out of 3/5's purple: Null bursts deep in the void; his pieces and the block with the face fly up past the lens |
| 2.5-23.45 | the leap, as approved (table above, plus 2.5 s) |
| 23.45-27.85 | falling, the block in his arms, he smiles: "Now I can bring everything back to normal." |
| 27.85-30.5 | he turns away and folds round it; it goes into him |
| 30.5-33.1 | he turns to light, from the chest outwards |
| 33.1-34.7 | Steve and Patch at the edge shield their eyes; the light reaches them |
| 34.7-41.1 | the world comes back from the light, near to far |
| 41.1-44.1 | the broken bridge mends; Steve walks to the edge |
| 44.1-47.5 | from above, past Steve: the void is still open, and the Noob falls in it. 5/5 starts here |

Code: `src/lookdev/leap.py` + `leap_light.py`; sound: `tools/finale4_sound.py` -> `movie/finale4_whole` (`pre` 2.5). Quick render (540p) joined from
the opening's own frames and `preview-movie_finale4_redo` (45 s, without the opening). The full 1080p render comes after the creator's approval.

**Second pass on 23.45-47.5 after the independent review (2026-12-25).** Kept: the approved leap, the opening. Changed: the block going in and the light are one unbroken shot and the light in
him never goes out; his arms stay outside the block; the camera comes round under his face; the world's return is ground, then hills, then trees rising whole (no hoop, nothing see-through);
the dock comes back board by board from the cliff; the void is a real hole cut in the ground 57 m down, with walls and the storm inside; the Noob falls into it from where he was.

## Finale 5/5, from the first frame after 4/5 (from 2026-12-25)

84 s: 71 s of film and 13 s of credits. The clock of the code: 5/5's second `w` is `v - 45`.

| s | Shot |
|---|---|
| 0.0-2.6 | Patch over the edge, Steve beside him: fright, one look down, then his eye narrows: "I will not allow this."; he tips over |
| 2.6-4.5 | straight down after him, over the hole all the way, and into it as it shrinks |
| 4.5-7.2 | inside, from under the Noob: limp; the daylight gets small above him; one blue star comes down out of it |
| 7.2-9.4 | Patch's arms unfold; he reaches for his hand, and misses it: open air between the two |
| 9.4-11.9 | the lunge; he has him by the shirt; the weight still drags them down |
| 11.9-15.3 | the climb, the dark coming up under them, the slit of day |
| 15.3-17.3 | they burst out as it slams shut, and up past the island's edge |
| 17.3-19.6 | behind Steve on the ledge: they come up in front of him, and down in the grass |
| 19.6-25.6 | is he...? Steve shakes him; his face; his eyes open |
| 25.6-31.3 | he sits up: "...So. I'm back?"; Steve on his knees: "You jumped off a cliff." |
| 31.3-34.2 | "...Technically, a bridge." |
| 34.2-38.8 | Steve pulls him in; a quack; the duck out of the grass: "MY DUCK!" |
| 38.8-41.8 | the three of them, Patch coming up from the grass beside Steve: "We did it, guys." |
| 41.8-51.0 | at the end of the dock, from the side and then their faces: "What do you think happens to Null... in the void?" "What do you think happens to anyone in the void?" |
| 51.0-56.0 | down from their feet to where it closed: a crack, beating like a heart; into it |
| 56.0-71.0 | the dark: two eyes, then the Null of 1/5, his pieces coming back to him, no faces glowing in his body any more: "All I wanted was to fix this world." "I'll be back." "And next time, I'll finish it."; the grin, and he comes for us |
| 71.0-84.0 | credits |

Code: `src/lookdev/rescue.py` (0-25.6), `src/lookdev/after.py` (25.6-71), `credits_card.py`; sound: `tools/finale5_sound.py movie/finale5_whole`; join: `tools/finale5_join.py`.
Render: `render_episode.yml` with `new_look=src/lookdev/leap.py`, `prep_dir=movie/finale5_whole`, `new_range=0-71`, `movie_end=71`, `movie_id=movie_finale5_redo`.

### After 5/5's first review (2026-12-25)

- Null has 1/5's face again (narrow eyes, torn grin, tilted head, near-black behind him); no wide-eyed frown, no strobing face.
- The mouth closes over us at 69.95: black; the camera never goes through his head.
- Sound: no ducking under the lines, one level per scene with slow ramps.
- Trees the void took stay gone where it closed (`hole(..., shut=True)`), so the crack lies in open grass.
- The cut ground never blurs: its shape changes every picture, and motion blur smeared one shape into the next. Test hole shots with blur ON.
- A tree still rising stands 4 mm off the ground's planes: two faces in one plane render black.

4/5 passed its independent review on the fourth pass (2026-12-25) and was sent to the creator; their approval comes before any 1080p render. Left as they are: the two dock posts rise in about 4 pictures, some trees start stretched, his smile is faint at 28.5-29.7 s.

### After 5/5's second review (2026-12-25)

- The catch is seen from the side of his head: the claws reach him in the open, he falls on to the end of Patch's arms over 7 pictures.
- The jets' direction is never measured across a cut; they swing round through the sides, one each way.
- Steve turns to us as they fly over him, and runs: he never flips at the cut to 19.6.
- The duck hops into his lap by itself, in front of his open arm; then both arms close round it.
- Null's eyes: two plain blinks, the head's light steady; the grin is drawn from the middle out.

5/5 passed its independent review on the third pass (2026-12-25) and was sent to the creator; their approval comes before any 1080p render. To do with that render: the Noob's arm starts its move 2-3 pictures earlier at 37.2 (it brushes the duck); Steve's run needs steps at 18.6-19.6 (sound); a gentler drop in level over the first second after 4/5.
