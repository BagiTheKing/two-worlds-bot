# The movie: handoff brief

> ## START HERE (a new chat, 2026-12-02): the next job is the movie's FINALE 5/5, the last chapter (FINALE 4/5's preview is with the creator)
>
> **Where things stand.** FINALE 4/5 (P10-P12 rebuilt to the creator's 9-shot blueprint,
> `story/movie/finale4_blueprint_2026-12-01.md`) is built on `claude/movie-finale4`: sound `movie/finale4` (52.4 s,
> passed review, sent), renderer `src/lookdev/movie_finale4.py`, shot list `story/movie/finale4_shots.md`, preview
> `preview-movie_finale4`. v1 (run 46629533771) and v2 (run 46662252862) were both sent with the reviewer's summary;
> v2's verdict was FIX FIRST with 7 items (the dive/"NOOB!" hidden behind Patch, the embrace, the arms in the fall,
> the face inside the cube, a small black line and ghost leaves in the restore). **The 4/5 chat goes on with those
> fixes and the creator's notes; 4/5's picture may still change, but not its end state (below).**
> **FINALE 5/5 works on its own branch, `claude/movie-finale5`, cut from `claude/movie-finale4`.** Before each push:
> `git fetch origin claude/movie-finale4` and merge it in (and `claude/movie-finale3` if it moved). Never push to the
> Ep6-8 or finale1-4 branches. **Files you own:** `episodes/movie_finale5*.json`, `src/lookdev/movie_finale5*.py`,
> `tools/movie_finale5_*.py`, `story/movie/finale5_shots.md`, `movie/finale5*`. Shared code: add to it, never change
> what an existing option does (4/5 added `vignette_off` to `src/movie_assemble.py` this way). One CI run at a time
> across all chats: check `actions/runs` for anything not completed before you start one (4/5's v3 may be rendering).
>
> 1. **Setup.** Switch the session's network to the environment "two-worlds-bot" and `pip install bpy soundfile scipy`.
>    Read `story/creator_notes.md`, the earlier START HERE notes below (they still hold: the loop, local stills at
>    360p and 8-10 samples, no model names, keep the original takes, decide without asking, send each preview as soon
>    as it is ready, even on FIX FIRST, with the reviewer's summary), then **"FINALE 4/5: how it was made"** and
>    **"FINALE 3/5: how it was made"** at the end of this file, `story/movie/finale4_shots.md` (the end section),
>    the 4/5 blueprint (the creator's style of spec: expect one for 5/5 too, save it word for word as
>    `story/movie/finale5_blueprint_<date>.md`, treat it as the spec), `story/ep10_finale_novel.md`, and
>    `story/movie/ep00_shots.md`'s finale rows (Null's "I'll be back" is the season's hook).
> 2. **What FINALE 5/5 is: parts 13-14** (52 s published), the movie's last chapter:
>    - P13 `episodes/ep10_p13_patch.json`, `src/lookdev/ep10_p13_patch.py` (imports P12, P7),
>      `preview-ep10_p13_patch` (run 43320185475, 15.33 s): the Noob still falling toward the restored world, glowing,
>      eyes closed; Patch high above: "I will not allow this." He dives, and alongside the Noob transforms (his
>      upgrade: fins split into armour plates, a shoulder socket, a telescoping arm, a three-fingered hand, cyan
>      joints), grabs the Noob by the scruff, flies up to Steve hanging from the stub, grabs him too, and sets them both
>      down on the grass; his arms fold back in.
>    - P14 `episodes/ep10_p14_end.json`, `src/lookdev/ep10_p14_end.py`, `preview-ep10_p14_end` (run 43320198493,
>      36.67 s): on the meadow, the floating island still in the sky. "...So. I'm back?" / "You jumped off a cliff." /
>      "...Technically, a bridge." / the duck from Episode 5 respawned, "MY DUCK!" / Patch's eye curls into a ^,
>      "We did it, guys." / sunset on the hill, "What do you think happens to Null... in the void?" / "What do you
>      think happens to anyone in the void?" / the camera sinks into the void, past dying cells, to Null's head
>      pulling its pixels back together: "All I wanted was to fix this world. I'll be back. And next time, I'll finish
>      it." / SEASON 2.
>    One chapter renderer (`movie_finale5.py`), start from `movie_finale4.build` (the restored world at z -1500, the
>    island above, 3/5's twilight scene) so the cut from 4/5 is the same place and light; `prep_dir=movie/finale5`,
>    `movie_id=movie_finale5`. Patch's transformation rig and the duck already exist in P13/P14: reuse them.
> 3. **The voices:** lift them from the published mixes as 4/5 did (`tools/movie_finale4_voices.py`,
>    `movie/finale4_published`: `tools/rebuild_published_voices.py` per part, the bed cross-correlated and the lag
>    padded, spectral gating with a voice-free profile, raw takes from `assets/clips/ep10/` where they exist). Patch
>    speaks through `fx: patch`, Null through `fx: null` (check the parts' casts). One chapter build,
>    `episodes/movie_finale5.json`, beats prefixed per part. A re-worded line is a `new_take`.
> 4. **The seam with 4/5 (decide it first, write it in the shot list): it CONTRADICTS the published P13.** 4/5 ends
>    (52.4 s) on Steve ALONE standing in the restored world's sunlit cherry-blossom clearing (`E.steve_spot`, world
>    z -1500), having lowered the arm he shielded his eyes with, looking round; Patch beside his shoulder, eye dimmed;
>    petals drifting; the music gone, breeze and leaves; the Noob vanished into the light (the cube held to his
>    chest). P13 instead has Steve still hanging from the stub and the Noob falling in the open. So 5/5 cannot open on
>    a hang. My recommendation: open in the clearing, held on Steve and Patch's silence; Patch's eye catches a faint
>    glow high in the gold sky (the Noob, falling, glowing, eyes closed: the light didn't take him, it carried him),
>    "I will not allow this.", Patch shoots up from Steve's shoulder, transforms on the way (the upgrade sequence),
>    catches the Noob by the scruff and brings him down to Steve in the clearing (Steve's grab dropped: he is already
>    there and runs to them). Then P14 on that same meadow. Nobody appears from nowhere: we see the glow before Patch
>    goes. The duck must be seen coming out of the grass. If the creator's blueprint says otherwise, it wins.
>    Continuity: Steve has no pickaxe; the Noob has his BTools put away; the island floats above the restored world;
>    REALITY back to normal (meter hidden, or a final 100%: ask the blueprint).
> 5. **The review gate**, every piece: `python tools/review_part.py <out> <media> --timeline <timeline> --aspect 16:9
>    --join <4/5's episode.mp4 from preview-movie_finale4>`, then the `part-reviewer` agent with the creator's request
>    word for word; fix until PASS; send with its summary. (If 4/5 is re-rendered, re-check the join against the latest.)
>
> **Lessons from 4/5** (in full in its section at the end): derive cameras from measured positions (`prepare` measures
> heads/hands once per shard; load `E.lib` there or CI breaks); check every camera for terrain between it and the
> action; a hold that contacts an object needs measured clearance; a vignette or a shadowed terrain edge reads as a
> "black line"; the reviewer re-checks EVERY earlier creator note, not just the new ones. **Time:** a full 52 s chapter
> at 720p/20 samples takes ~2 h on CI; a background wait needs `timeout=7200000` and may need a re-check after it.

> ## START HERE (a new chat, 2026-12-01): the next job is the movie's FINALE 4/5 (FINALE 3/5's preview is with the creator)
>
> **Where things stand.** FINALE 3/5 (P7-P9 rebuilt to the creator's 13-shot blueprint) is built on
> `claude/movie-finale3`: sound `movie/finale3` (52.0 s), renderer `src/lookdev/movie_finale3.py`, shot list
> `story/movie/finale3_shots.md`, preview `preview-movie_finale3` (run 46536616524, passed the review gate, sent
> 2026-12-01, awaiting notes; the 3/5 chat goes on with them). The 2/5 -> 3/5 seam (Steve getting up at the end of 2/5)
> is `src/lookdev/movie_finale3_seam.py` -> `preview-movie_finale2_seam` (run 46413854221).
> **FINALE 4/5 works on its own branch, `claude/movie-finale4`, cut from `claude/movie-finale3`.** Before each push:
> `git fetch origin claude/movie-finale3` and merge it in (and `claude/movie-finale2` if it moved). Never push to the
> Ep6-8 or finale1/2/3 branches. **Files you own:** `episodes/movie_finale4*.json`, `src/lookdev/movie_finale4*.py`,
> `tools/movie_finale4_*.py`, `story/movie/finale4_shots.md`, `movie/finale4*`. Shared code: add to it, never change
> what an existing option does. One CI run at a time across all chats (check `actions/runs` for anything not
> completed before you start one).
>
> 1. **Setup.** Switch the session's network to the environment "two-worlds-bot" and `pip install bpy soundfile scipy`.
>    Read `story/creator_notes.md`, the earlier START HERE notes below (they still hold: the loop, local stills at
>    360p and 8-10 samples, no model names, keep the original takes, decide without asking, send each preview as soon
>    as it is ready), then **"FINALE 3/5: how it was made"** and **"FINALE 2/5: how it was made"** at the end of this
>    file, `story/movie/finale3_shots.md` (its seam and end sections), `story/ep10_finale_novel.md` ("The move nobody
>    ever made"), and the finale rows of `story/movie/ep00_shots.md` (P10-P11 = Episode 0's hang answered: same stub,
>    same cliff; "Can you respawn if there's no world?" "No." is what the Noob's choice answers).
> 2. **What FINALE 4/5 is.** The repo does not record how parts 10-14 split between 4/5 and 5/5 (1/5 = P1-3,
>    2/5 = P4-6, 3/5 = P7-9). Most likely **4/5 = P10-P12** (32.6 s published) and 5/5 = P13-P14 (52 s), or P10-P11
>    only. Confirm from the creator's notes on the published Short (its title, its length), or ask once. The parts
>    (latest preview runs; check they are the published ones):
>    - P10 `episodes/ep10_p10_player.json`, `src/lookdev/ep10_p10_player.py` (imports P7, P4),
>      `preview-ep10_p10_player` (run 43320141153, 10.92 s): a freed cell rolls through the sky to the island and
>      stops a jump away from the stub, like an obby's next block; hanging one-handed, the Noob grins: "Steve,
>      remember... I am a Roblox player." Steve: "DON'T— We can find another way!"
>    - P11 `episodes/ep10_p11_jump.json`, `src/lookdev/ep10_p11_jump.py` (imports P10, P7, P4),
>      `preview-ep10_p11_jump` (run 43320155662, 7.46 s): he lets go and leaps for the cell (a real ballistic arc, the
>      world at a seventh speed), his hand closes on the glass; Steve's hand misses his: "NOOB!" (slowed).
>    - P12 `episodes/ep10_p12_normal.json`, `src/lookdev/ep10_p12_normal.py` (imports P10, P7, P4),
>      `preview-ep10_p12_normal` (run 43320170172, 14.21 s): through Steve's eyes the Noob falls away holding the
>      cell: "Now I can bring everything back to normal."; he presses it into his heart, light swallows him, a ring
>      of light races out and the world rises block by block, the sky going gold.
>    (P13 `ep10_p13_patch` 15.33 s, run 43320185475; P14 `ep10_p14_end` 36.67 s, run 43320198493: 5/5.)
>    The brief as for 1/5-3/5: reframed for 16:9 and re-rendered on each part's own sound and timing, unless the
>    creator's notes on the published Short change pacing, music or lines (for 3/5 they sent a full blueprint:
>    expect one, and treat it as the spec, saved word for word). One chapter renderer (`movie_finale4.py`) in one
>    scene where the parts share it (P10-P12 build on P7's island, as 3/5 did: start from `movie_finale3.build`);
>    `prep_dir=movie/finale4`, `movie_id=movie_finale4`.
> 3. **The voices:** lift them from the published mixes as 2/5 and 3/5 did (`tools/movie_finale3_voices.py`,
>    `movie/finale3_published`: a worktree at each run's head commit, the audio decoded from the preview branch's
>    episode.mp4, `tools/rebuild_published_voices.py`, the bed cross-correlated and the lag padded), one chapter
>    build (`episodes/movie_finale4.json`, beats prefixed per part), dialogue balanced to the published loudness.
>    A re-worded line is a `new_take` (the voices-only CI run records it). Patch speaks through `fx: patch`.
> 4. **The seam with 3/5 (decide it first, write it in the shot list).** 3/5 v7b (`preview-movie_finale3_v7b`, same timing as v6) ends (49.3 s) on the trio standing
>    on the bridge stub's planks at the splintered edge (3/5's `EDGE`: Steve (3.55, -27.4, 11), the Noob on Steve's
>    RIGHT (3.55, -25.88, 11), 0.3 m apart, looking down; Patch at Steve's left over the chasm, 3/4 to it), then
>    Null's head sinking into purple-black mist, the last 0.7 s pure mist; the `abyss` drone runs open into 4/5; twilight light; REALITY 12% (meter hidden). The published P10
>    opens with both HANGING one-handed from the stub's face. So 4/5 must put them over the edge on screen first: my
>    recommendation, a short opening beat where the blast's last tremor reaches the bridge, the splintered edge gives
>    way under them, they drop and catch the lip (Steve one-handed, the Noob beside him), Patch diving after them;
>    then P10's cell comes rolling in. Nobody appears from nowhere: the freed cell must be seen coming out of Null's
>    remains in the void. Steve has no pickaxe; the Noob has his BTools (back since 2/5's P0, put away).
> 5. **The review gate**, every piece: `python tools/review_part.py <out> <media> --timeline <timeline> --aspect 16:9
>    --join <3/5's episode.mp4 from preview-movie_finale3_v7b>`, then the `part-reviewer` agent with the creator's
>    request word for word; fix until PASS; send with its summary.
>
> **Open notes carried from 3/5** (the creator may answer them in their 3/5 notes; they can change 4/5's opening):
> 3/5 v5 settled the Noob's side (Steve's right, from 2/5 v2's ending) and dropped the 2/5 seam file; 3/5 v5 has no
> watermark and no captions (the creator's 2026-12-18 note) while 2/5 v2 kept them (the 12-04 decision): align
> 4/5 with whatever the creator answers. **Time:** a full 52 s chapter at 720p/20 samples took ~2.5 h on CI; a
> background wait needs `timeout=7200000` and may still need a re-check after it.

> ## START HERE (a new chat, 2026-11-30): the next job is the movie's FINALE 3/5 (FINALE 2/5's preview is with the creator)
>
> **Where things stand.** FINALE 2/5 (P0 the rip + parts 4-6) is built on `claude/movie-finale2`: sound `movie/finale2`
> (37.92 s), renderer `src/lookdev/movie_finale2.py`, shot list `story/movie/finale2_shots.md`, preview
> `preview-movie_finale2` (runs 46276801456 + 46284841075), sent 2026-11-29, awaiting notes; that chat goes on with
> them. **FINALE 3/5 works on its own branch, `claude/movie-finale3`, cut from `claude/movie-finale2`.** Before each
> push: `git fetch origin claude/movie-finale2` and merge it in. Never push to the Ep6-8 or finale1/finale2 branches.
> **Files you own:** `episodes/movie_finale3*.json`, `src/lookdev/movie_finale3*.py`, `tools/movie_finale3_*.py`,
> `story/movie/finale3_shots.md`, `movie/finale3*`. Shared code: add to it, never change what an existing option
> does. One CI run at a time across all chats (check `actions/runs` for anything not completed before you start one).
>
> 1. Read the rules below (the earlier START HERE notes still hold: the loop, local stills at 360p/8 samples, switch
>    the session's network to the environment "two-worlds-bot" + `pip install bpy soundfile scipy`, no model names,
>    keep the original takes, decide without asking, send each preview as soon as it is ready), then **"FINALE 2/5:
>    how it was made"** at the end of this file (one chapter build of the sound, the voice lift and its bed shift,
>    the per-part scene driver, the Blender 5 Capture Attribute trap, the frame's own "look"), `story/movie/finale2_shots.md`
>    (its last section: **what 3/5 picks up**), `story/movie/finale1_shots.md`, `story/ep10_handoff.md`,
>    `story/ep10_finale_novel.md` ("What Null is made of", "The move nobody ever made") and the finale part of
>    `story/movie/ep00_shots.md` (Null is made of the Noob's old bodies; the void's small dark cubes are his cells).
> 2. **What FINALE 3/5 is:** most likely **parts 7-9** (1/5 = P1-3, 2/5 = P4-6; the repo does not record the 3/5
>    grouping or its published title: confirm it from the creator's notes on the published Short, or ask once):
>    - P7 `episodes/ep10_p7_reveal.json`, `src/lookdev/ep10_p7_reveal.py` (imports `ep10_p6_fall`, `ep10_p4_build`),
>      `preview-ep10_p7_reveal` (run 43191695297, 13.00 s): Patch "No, look at what he is made of...", Steve "Noob...
>      that is you!! Every time you respawned...", the push into the Noob's eye, through Null's chest into the cells,
>      every cell a Noob's head, the dome of them saying "Hi!".
>    - P8 `episodes/ep10_p8_sorry.json`, `src/lookdev/ep10_p8_sorry.py` (drives P7's clock backwards),
>      `preview-ep10_p8_sorry` (run 43191735988, 8.51 s): the dive run backwards out of the eye; the tear; the Noob "I
>      never came back for you guys... sorry."
>    - P9 `episodes/ep10_p9_death.json`, `src/lookdev/ep10_p9_death.py` (imports P7 and P4),
>      `preview-ep10_p9_death` (run 43343168704, 16.21 s): the cells cry, Null's face breaks, his sob, Null "You
>      weren't supposed to survive.", he blows apart. His sobs are a sound bank (`episodes/ep10_p9_sobs.json`): lift
>      them from P9's published mix with the rest.
>    The brief as for 1/5 and 2/5: reframed for 16:9 and re-rendered on each part's own sound and timing (unless the
>    creator's notes on the published Short change pacing, music or lines, as they did for 1/5 and 2/5); the Shorts
>    packaging dropped. One chapter renderer (`movie_finale3.py`) driving the published parts in their own scenes the
>    way `movie_finale2.py`'s `Driver` does (P7-P9 share one island scene through their imports, so one build may do
>    the whole chapter: check); `prep_dir=movie/finale3`, `movie_id=movie_finale3`.
> 3. **The voices:** lift them from the published mixes as 2/5 did (`movie/finale2_published`): a worktree at each
>    run's head commit (`gh api repos/BagiTheKing/two-worlds-bot/actions/runs/<id> --jq .head_sha`), the audio
>    decoded from the preview branch's episode.mp4, `tools/rebuild_published_voices.py` run from inside the worktree;
>    first cross-correlate the rebuilt bed (`_work/parts.npz`: mix + score + voice) with the decoded mix and pad the
>    decoded audio by the lag (2/5: P4 13 samples, P6 5). Then join them into one `voices_from` folder and build the
>    whole chapter in one episode file (beats prefixed per part), as `episodes/movie_finale2.json`; balance each
>    part's dialogue to its published loudness with `gain_db`. A line the creator asks to re-word is a `new_take`
>    (the voices-only CI run records it; keep the take in the voices folder afterwards). Null speaks through
>    `fx: null` (check P9's cast); Patch through `fx: patch` (as in 2/5).
> 4. **The seam with 2/5 (decide it first, write it in the shot list).** 2/5 ends (37.92 s) on Steve propped on his
>    right elbow ON TOP of the bridge's stub, feet toward the void, facing Null across it, the Noob on his knees beside
>    him, Patch hovering at their side over the edge, his long beam just shoved off Null by Steve; Null's drone
>    (`null` cue) running; REALITY 12%. **The published P7 opens with both HANGING from the stub's face** (2/5 changed
>    this on the creator's note: they "tumbled onto the wooden bridge safely"), and P10-P11 (FINALE 4/5) need the
>    hang again: one-handed, the Noob letting go to leap for the cell (Episode 0's hang). So 3/5 must not open on a
>    hang that comes from nowhere. My recommendation: stage P7-P9 with them on the stub's top (P7's "Patch, his beam
>    on Null" picks up 2/5's last beat: Patch puts the beam back on Null), and put them back over the edge physically
>    at P9's end: Null blowing apart sends a shock across the void that sweeps them off the top, and they catch the
>    lip and hang, so 4/5 opens on the published hang. Whatever you decide, every published P7-P9 camera that framed
>    them hanging must be re-checked (P7's push into the Noob's eye starts from his face: on the stub's top now).
>    Other continuity: Steve has no pickaxe; the Noob's BTools came back in 2/5's P0 (he has them, put away);
>    the old oak bridge is gone (deleted in P6); Steve's left/right on the stub as 2/5 left them.
> 5. The loop: study the three published parts frame by frame (`tools/review_part.py <dir> <mp4> --every 0.25`; the
>    creator's times refer to the joined Short: work out each part's offset in it) -> `story/movie/finale3_shots.md`
>    (each creator note and its fix, the seam, every shot) -> the chapter's sound (send it) -> the renderer -> local
>    stills next to the published frames -> one CI preview -> the automatic checks (`--aspect 16:9 --join` 2/5's
>    preview from `preview-movie_finale2`) -> the `part-reviewer` agent (CLAUDE.md's gate) -> send -> notes -> fixes by
>    range (`reuse_run_id` + `new_range`) -> a section at the end of this file. Lessons from 2/5: stage a camera only
>    where you have checked the ground (`I.H[(x, y)]` on the island; the forest's hills) and that nothing big (Null's
>    swarm, a tree, the bridge deck) sits between it and the action; a published effect the creator called a glitch
>    (the ghost split, the RGB smear) can survive in a window you didn't re-stage: check every second of the part.

> ## (earlier) START HERE (a new chat, 2026-11-29): the next job is the movie's FINALE 2/5 (FINALE 1/5's preview is with the creator)
>
> **Where things stand.** FINALE 1/5 (parts 1-3) is built on `claude/movie-finale1`: sound `movie/finale1`, renderer
> `src/lookdev/movie_finale1.py`, shot list `story/movie/finale1_shots.md`, preview `preview-movie_finale1` (runs
> 46080472881 + 46262595690), sent 2026-11-29, awaiting notes; that chat goes on with them. **FINALE 2/5 works on its
> own branch, `claude/movie-finale2`, cut from `claude/movie-finale1`.** Before each push: `git fetch origin
> claude/movie-finale1` and merge it in. Never push to the Ep6-8 or finale1 branches. **Files you own:**
> `episodes/movie_finale2_*.json`, `src/lookdev/movie_finale2*.py`, `tools/movie_finale2_*.py`,
> `story/movie/finale2_shots.md`, `movie/finale2*`. Shared code: add to it, never change what an existing option
> does. One CI run at a time across all chats (check `actions/runs` for anything not completed before you start one).
>
> 1. Read the rules below (the Ep6 / Ep8 / FINALE 1/5 START HERE notes still hold: the loop, local stills at 360p/8
>    samples, the environment "two-worlds-bot" + `pip install bpy soundfile scipy`, no model names, keep the original
>    takes, decide without asking, send each preview as soon as it is ready), then **"FINALE 1/5: how it was made"**
>    at the end of this file (the voice lift from published mixes, the `gain_db` lesson, the `war_drums` cue) and
>    `story/movie/finale1_shots.md` (its last section: what 2/5 picks up), `story/ep10_handoff.md`,
>    `story/ep10_finale_novel.md`, `story/ep10_upload.md` ("FINALE 2/5"), and the finale part of
>    `story/movie/ep00_shots.md` (the finale must land on pictures Ep0 already showed: the bridge, "Noob, RUN!").
> 2. **What FINALE 2/5 is:** the published Short "The Noob Built His Way Out... Into a Trap (FINALE 2/5)" = parts 4-6,
>    vertical, in the new look:
>    - P4 `episodes/ep10_p4_build.json`, `src/lookdev/ep10_p4_build.py`, `preview-ep10_p4_build` (run 43059138198,
>      8.60 s): the Noob builds with his BTools while Null chases him; "This is bad."
>    - P5 `episodes/ep10_p5_dejavu.json`, `src/lookdev/ep10_p5_dejavu.py`, `preview-ep10_p5_dejavu` (run 43100168392,
>      12.27 s): "Noob! Run!" / "I am running!" / "I went through it all. Again and again. 412 times." / "I built a trap."
>    - P6 `episodes/ep10_p6_fall.json`, `src/lookdev/ep10_p6_fall.py`, `preview-ep10_p6_fall` (run 43324335673,
>      14.09 s): "STEVE, WAKE UP! THE BRIDGE IS FALLING!" / "OMG, how did I miss this? Look!" / "I've seen enough." /
>      "HE'S LITERALLY COMING TO DELETE US."
>    The brief: reframed for 16:9 and re-rendered on each part's own sound and timing (unless the creator's notes on
>    the published Short change pacing or music, as they did for 1/5); the Shorts packaging dropped. Do it as 1/5
>    did: one chapter renderer (`movie_finale2.py`) driving the published parts' choreography in one scene, with a
>    16:9 frame (`res * 16 // 9`) and every camera reframed; a join tool for the chapter sound (`movie/finale2`:
>    audio.flac stereo, voice.flac, timeline.json with a `parts` list); `prep_dir=movie/finale2`,
>    `movie_id=movie_finale2`.
> 3. **The voices:** the parts' prep artifacts have expired. Lift them from the published mixes as 1/5 did
>    (`movie/finale1_published`): a worktree at each run's head commit (`gh api .../actions/runs/<id> --jq
>    .head_sha`), the published audio decoded from the preview branch's episode.mp4, `tools/rebuild_published_voices.py`;
>    cross-correlate the rebuilt bed with the mix first (the AAC decode can be a few samples off). Only P-parts you
>    re-pace need a new mix; the others keep their published mix as it is (stereo).
> 4. **The seam with 1/5:** FINALE 1/5 ends (27.12 s) on the wide of Null banking down the right path after the Noob
>    (Steve on the left path about x -9, y -31; the Noob on the right, x +9, with Patch; Null's neck near (7.5, -21),
>    yaw 38, lean 38; the boulder at (0, -19); war drums and Null's drone hard-ended). Check P4's opening against that:
>    the place (the paths past the boulder), who is where (Patch with the Noob), Null's side; whatever is off gets
>    matched in 2/5 (or noted for 1/5's chat). Continuity rules: Steve has no pickaxe; the Noob's BTools were lost in
>    Ep6, so if P4 shows him building with them, they must be seen coming back (decide it and write it in the shot list).
> 5. The loop: study the three published parts frame by frame (`tools/review_part.py <dir> <mp4> --every 0.25`) ->
>    `story/movie/finale2_shots.md` -> the chapter's sound (send it) -> the renderer -> local stills next to the
>    published frames -> one CI preview -> the automatic checks (`--aspect 16:9`) -> send it -> notes -> fixes by range
>    (`reuse_run_id` + `new_range`) -> a section at the end of this file. Lessons from 1/5: when characters stand in a
>    set where the published part never had them, check every published camera for passing behind or through them;
>    a camera that tracks runners must never let them catch it; a light that follows characters must not sit over the
>    set (it blew a boulder top into a pale slab).

> ## (earlier) START HERE (a new chat, 2026-11-27 night): the next job is the movie's FINALE 1/5 (Episode 8 is being finished in parallel)
>
> **Where things stand.** Ep6 and Ep7 are still being finished on `claude/movie-ep06` / `claude/movie-ep07` (their
> renderers are not on those branches yet). **Ep8** (`claude/movie-ep08`) has its sound done and sent (`movie/ep08`,
> 61.24 s, voices run 46064416479) but **no picture yet**: the renderer `src/lookdev/movie_ep08.py` is not written,
> nothing has been rendered. The Ep8 chat goes on with it. **The finale 1/5 works on its own branch,
> `claude/movie-finale1`, cut from `claude/movie-ep08`.** Before each push: `git fetch origin claude/movie-ep08` and
> merge it in (it carries Ep6 and Ep7). Never push to the Ep6/7/8 branches. **Files you own:**
> `episodes/movie_finale1_*.json`, `src/lookdev/movie_finale1.py` (and `movie_finale1_*.py` if you split it),
> `story/movie/finale1_shots.md`, `movie/finale1*`. Shared code (`src/audio.py`, `src/music.py`,
> `src/movie_assemble.py`, the rigs, the `ep10_*` renderers): add to it, never change what an existing option does
> (the published finale parts must still render as they did). One CI run at a time across all chats.
>
> 1. Read the rules below (the Ep6 START HERE and the Ep8 START HERE still hold for every chapter: the loop, local
>    stills, the environment "two-worlds-bot" + `pip install bpy soundfile scipy`, no model names, keep the original
>    takes, decide without asking), then "Episode 8: how it was made" at the end of this file and
>    `story/movie/ep08_shots.md` (how Ep8 hands over), `story/ep10_handoff.md` (how the finale was built),
>    `story/ep10_finale_novel.md`, `story/ep10_upload.md`, and the finale part of `story/movie/ep00_shots.md` ("How the
>    finale answers Episode 0": the finale must land on pictures Ep0 already showed).
> 2. **What FINALE 1/5 is:** the published Short "The Glitch Said HI... Then It Chose the Noob (FINALE 1/5)" =
>    **parts 1-3**, each already built in the new look, vertical:
>    - P1 `episodes/ep10_p1_entrance.json`, `src/lookdev/ep10_entrance.py`, `preview-ep10_p1_entrance` (run
>      42937616639, 7.08 s): Null's claws already through the small first portal's membrane (frame 1), grip and rip the
>      frame, his head bursts out: "HI!".
>    - P2 `episodes/ep10_p2_omg.json`, `src/lookdev/ep10_p2_omg.py` (imports `ep10_entrance`), `preview-ep10_p2_omg`
>      (run 42952199184, 6.52 s): "Oh... My... God...", the foot sliding back, the Noob's "...Steve?".
>    - P3 `episodes/ep10_p3_run.json`, `src/lookdev/ep10_p3_run.py`, `preview-ep10_p3_run` (run 43015597357, 17.92 s):
>      "On my signal... we split." / "What's the signal?" / "RUN!", the slow-motion turn, the run, the fork round the
>      oak, Null choosing the Noob.
>    **The movie brief: the finale is reframed for 16:9 and re-rendered, not re-staged and not re-voiced.** Same
>    story, lines, sound and timing; each part's finished soundtrack and `timeline.json` (its preview branch / run)
>    are reused as they are (`prep_from=<the part's approved run>`, or a `prep_dir` folder in `movie/finale1`). What
>    changes: the frame (16:9, `res * 16 // 9` as in `movie_ep00.py`, not `res * 9 // 16`), every camera reframed
>    (wider, side-by-side staging, the world filling the sides), the Shorts packaging dropped (the "FINALE 1/5" badge,
>    end cards), the captions and the REALITY HUD in the movie's landscape layout (`src/movie_assemble.py`,
>    `movie_end`, `movie_id=movie_finale1`). Add an aspect switch to the `ep10_*` renderers (default vertical, so the
>    published parts still render) or subclass them in `movie_finale1.py` by overriding the cameras; don't fork them.
> 3. **The seam with Ep8 (the creator's Ep8 blueprint, 2026-11-27): Ep8 hard-cuts into P1's frame 1.** Ep8's last
>    shot (5B) is a slow push-in on the freestanding obsidian portal blazing with the finale's violet plasma, dark oaks
>    and snowy peaks behind, deep indigo twilight sky (#070B1A), violet bounce on the tall grass; a magenta crack
>    ripples across the sheet; a stone groan starts 0.25 s (6 frames) before the cut and pre-laps Null's claws
>    gripping the frame. REALITY 12% at Ep8's end. Check P1 against that before reframing anything:
>    - P1 was built as "the small first portal in the forest under Null's storm". The creator wants **no visual
>      seam**: same clearing, same portal (size, place, plasma), same light, the camera of P1's first shot on Ep8 5B's
>      plane. Whichever chapter is off gets matched (P1's set is the reference Ep8 was told to match: the Ep8 chat
>      builds on `ep10_entrance.build`; agree the portal's place and the 5B camera with that chat through the code,
>      i.e. read `movie_ep08.py` once it is pushed).
>    - The storm: if P1 opens under a full storm sky, the storm must be seen arriving (nothing appears from nowhere):
>      it rolls in on P1's first second, or Ep8's twilight already carries it. Decide and write it in the shot list.
>    - Who is in frame: Ep8 ends on Steve and the Noob (Patch landed with them at Ep8's start). P3 has Patch hovering
>      behind them: make sure he is placed (and seen) in P1-P2 or arrives visibly.
>    - Sound: Ep8's last 0.25 s is the stone groan; P1's soundtrack starts at its own 0: no double hit, no gap. The
>      REALITY meter must read 12% (or the same value) on both sides of the cut.
>    - Steve's empty hands, the Noob without the hammer (lost in Ep6) hold in the finale too: check the published
>      parts for a pickaxe or hammer and remove it.
> 4. **Episode 9 is not in the movie between Ep8 and the finale.** The published Ep9 ("Before the Finale",
>    `episodes/ep09_before_finale.json`) is a recap for new Shorts viewers ("Hi, new people! You have no idea what's
>    going on."), and the creator's Ep8 blueprint cuts Ep8 straight into P1. Its "the end AND the beginning" idea is
>    already carried by Ep0 / the finale (one core, two perspectives). This was decided in the Ep8 chat from the
>    creator's blueprint; if the creator says otherwise, it goes back in before the finale.
> 5. The loop for this chapter: study the three published parts frame by frame (`tools/review_part.py <dir> <mp4>
>    --every 0.125`) -> `story/movie/finale1_shots.md` (every shot, 16:9 framing decided) -> the chapter's sound
>    (the three parts' finished mixes joined on their own timing: no re-voicing; a joined `timeline.json`; send it as
>    the sound preview) -> the reframed renderer(s) -> local stills (360p, 8 samples, one per shot; side by side with
>    the published frames) -> one CI preview -> send it -> notes -> fixes by range -> a section at the end of this file.

> ## (earlier) START HERE (a new chat, 2026-11-27 evening): the next job is Episode 8 (Episodes 6 and 7 are being finished in parallel)
>
> **Three chats are working at once.** Ep6 is finished on `claude/movie-ep06`, Ep7 on `claude/movie-ep07` (cut
> from Ep6). **Episode 8 works on its own branch, `claude/movie-ep08`, cut from `claude/movie-ep07`.** Before each
> push: `git fetch origin claude/movie-ep07` and merge it in (Ep7 merges Ep6 in, so you get both). Never push to the
> Ep6 or Ep7 branches. **Files you own:** `episodes/movie_ep08_*.json`, `src/lookdev/movie_ep08.py`,
> `story/movie/ep08_shots.md`, `movie/ep08*`. Shared sound code (`src/audio.py`, `src/music.py`) and tools: add to
> them, never change what an existing option does. One CI run at a time across all chats (`preview-logs` is
> overwritten by every voices run: copy what you need out of it as soon as your run ends).
>
> 1. Read the rules below (the Ep6 START HERE still holds for every episode: the loop, local stills, the
>    environment, no model names), then "Episode 7: how it was made" at the end of this file (**"What Episode 8
>    picks up"**), `story/movie/ep07_shots.md`, and the creator's Ep7/Ep8 notes
>    `story/movie/ep07_ep08_notes_2026-11-27.md` (points 1-3 are Ep8's).
> 2. **Ep8's published takes:** `movie/ep08_published` (rescued raw, prep of run **41851020512**; the published
>    episode is `episodes/ep08_steve_hiding.json`). Make it a `voices_from` folder first:
>    `git worktree add <dir> $(gh api repos/BagiTheKing/two-worlds-bot/actions/runs/41851020512 --jq .head_sha)`,
>    `python tools/rebuild_published_voices.py episodes/ep08_steve_hiding.json movie/ep08_published <dir>`.
>    The tool now lifts every line that is not in the scenes (`solo_only`, `solo_text` and `own_scene` lines) and
>    widens a solo's lift over the gaps beside it. Ep8 has four solos: the two screams (`steve_scream`,
>    `noob_scream`: probably cut, see below), "You had a PORTAL?!", and Steve's "I wanted to see the other side..."
>    (check `published_voice_log.txt`). Scene lines should come out near -80 dB residual, solos corr ~1.0. Commit
>    `voice.flac` only (delete `_work` and `timeline.json.rebuilt`).
> 3. **The creator's Ep8 fixes (from the Ep7 notes, 2026-11-27):** Ep7 ends with Patch's emergency warp dropping
>    them onto the grass in front of **Steve's hidden mossy obsidian portal**, which "eliminates Ep8's goofy
>    0:00-0:01 scream next to Null": cut the published screams; never show Null (his silhouette stays a surprise
>    until `ep10_part1_null_entrance`). The place and light match `video_2.mp4`: a moody Minecraft forest (tall
>    grass, lush foliage, distant snow-capped mountains), **late golden sunset** during Steve's confession, the sky
>    darkening and the sun dropping below the horizon right as the portal self-ignites at the end (0:27), lit by the
>    portal's magenta/violet bounce. No stray BTools hammer (the Noob lost it in Ep6) and Steve has no pickaxe (it was
>    erased in Ep6). No cheerful `:)` at 0:10 before "So all of this is your fault?". At 0:26, when they spin toward
>    the igniting portal: no harsh front light; dim ambient, the rim light only from the portal's purple emission.
>    **Sound:** the Memory Grid's dialogue was in a digital hall (`voice_hall`); Ep8 opens dry and outdoors (forest
>    wind and rustling leaves) so it feels "startlingly physical"; carry Ep7's warp chime tail over the cut.
> 4. Start by writing the 16:9 shot-by-shot plan for Ep8 (`story/movie/ep08_shots.md`) from the published episode
>    and these fixes, then the episode file, the voices-only CI run, the sound preview, then the renderer (import
>    `movie_ep07` once it is on the Ep7 branch, as Ep7 imports Ep6/Ep5).
> 5. Working rules (the creator's, 2026-11-26/27): don't ask the creator to approve steps (decide, say what you
>    chose, send each preview as soon as it is ready); keep the original takes for existing lines, new takes only for
>    added lines (`solo_only` + `new_take`); cheap local stills (360p, 8 samples, one per shot) before any CI render;
>    one CI run at a time; keep a turn running while a CI run renders and send the video when it lands.

> ## (earlier) START HERE: Episode 6 (Episode 5 was being finished in parallel)
>
> **Two chats are working at once.** Chat A finishes Episode 5 (its sound preview, stills, CI preview, notes). Chat B
> (you, if you were asked to build Episode 6) builds Episode 6. Rules so you don't collide:
> - **Branch:** Episode 6 works on its **own branch, `claude/movie-ep06`, cut from `claude/episode-3-sound-preview-kwg1rk`**
>   (which holds everything through Episode 4 plus Episode 5 so far). Before each push, `git fetch origin
>   claude/episode-3-sound-preview-kwg1rk` and merge it in, so you always build on Episode 5's latest picture and sound.
>   Never push to the Episode 5 branch. Never put a model name in commits or files.
> - **CI:** `preview-logs` is overwritten by every voices run, and the runner queue is shared. Start one run at a time,
>   and copy anything you need out of `preview-logs` (the sound preview) as soon as your run finishes.
> - **Files you own:** `episodes/movie_ep06_*.json`, `src/lookdev/movie_ep06.py`, `story/movie/ep06_shots.md`, `movie/ep06*`.
>   Shared code (`src/audio.py`, `src/music.py`, the rigs): add to it, never change what an existing option does.
>
> 1. Read, in order: `CLAUDE.md`, `story/creator_notes.md`, this file's last sections ("Episode 4: how it was made",
>    "Episode 5: how it was made", ending in **"What Episode 6 picks up"**), `story/movie/ep05_shots.md`.
> 2. The creator's standing rules for the movie now (2026-11-26): no reviewer-agent passes unless asked (CLAUDE.md's
>    gate is superseded by this); build carefully, render once, send every preview video as soon as it is ready;
>    re-render only what changed (`reuse_run_id` + `new_range`); a sound-only change with the same timing goes onto the
>    existing picture with ffmpeg (no render); cheap local test stills (360p, 8 samples, one per shot) before any CI
>    render; switch the session's network to the creator's **"two-worlds-bot"** environment and `pip install bpy
>    soundfile scipy`; never ask the creator to approve steps (decide, say what you chose; push back only if an idea
>    can't work); keep the original voice takes of lines that already existed, new takes only for added lines.
> 3. Local stills need the MCprep pack (allowed host in that environment):
>    `curl -sSL -o mcprep.zip "https://drive.usercontent.google.com/download?id=19RXVH0N1BIs_4OxtOooqqLpZ5jK_F1ZC&export=download&confirm=t"`,
>    unzip it, `ln -s <unzipped>/MCprep_addon/MCprep_resources <assets>/mcprep`; `python src/textures.py <tex>`; then
>    `python src/lookdev/movie_epNN.py <timeline.json> <voice.wav> <tex> <assets> <out> --times 1.0,5.0 --res 360 --samples 8`
>    (~50 s to build the scene, ~20 s a still). A timeline for stills before CI: build the sound locally (below).
> 4. The loop for an episode: the published Short (`preview-<id>` branch, `episodes/<id>.json`) and the creator's notes
>    -> the movie episode file `episodes/movie_epNN_<name>.json` -> voices-only CI run (`voices_from` = the rescued
>    takes) -> send the sound preview (m4a) -> the renderer `src/lookdev/movie_epNN.py` (import the previous chapter's,
>    as Ep5 imports Ep4) -> local stills -> one CI preview -> send it -> notes -> fixes by range -> a section here.
> 5. **The original voice takes** are no longer in the CI voice cache; they live in the repo. Episodes 4 and 5 are
>    finished `voices_from` folders (`movie/ep04_published`, `movie/ep05_published`). **Episodes 6-8 are rescued raw**
>    (`movie/ep06_published` .. `ep08_published`: the scene recordings, the published mix, timeline, voice log), saved
>    2026-11-27 straight from the Actions API before their preps expired. To make one a `voices_from` folder:
>    `git worktree add <dir> <the published run's head commit>` (Ep6: run 41223595607; get its `head_sha` with
>    `gh api repos/BagiTheKing/two-worlds-bot/actions/runs/41223595607 --jq .head_sha`), then
>    `python tools/rebuild_published_voices.py episodes/ep06_deleting_itself.json movie/ep06_published <dir>`. It runs
>    the published run's own sound code with the speech service replaced by the rescued scenes, places lines at their
>    exact times, and lifts the solo lines from the mix minus the exactly rebuilt bed. Check its report: the scene
>    lines' residual should be about -80 dB. If a line is missing from the scenes and is not `solo_only` (Ep6 has
>    Null's "...Hi?": check `published_voice_log.txt`), lift it the same way (add it to the solo handling).
>    **Local sound builds** (no speech key here): `VOICES_FROM=movie/ep0N_published` and stub `audio.gemini_solo` for
>    added lines (see `tools/` or the Ep5 section); the real new takes come from the CI voices run.
> 6. **CI was stuck on 2026-11-27** (runs queued for over an hour with no runner: GitHub's side). If runs are still
>    queued, keep working locally and check them again (`gh api repos/BagiTheKing/two-worlds-bot/actions/runs?per_page=6`).

> **Open corrections (2026-11-23): read `story/movie/fixes_2026-11-23.md`
> first.** The creator's fix list for chapters 0-2 (Ep0's fall restored, Ep1's
> walk cut, Ep2's zombies, block, tree and a new dragon ending) and what it
> changes in chapter 3.


> **Episode 4 is built (preview, 2026-11-27): read "Episode 4: how it was made" at the end of this file before Episode 5.**
> **Episode 3 is built (v3, 2026-11-26): read "Episode 3: how it was made" at the end of this file before Episode 4.**
> Work continues from branch `claude/episode-3-sound-preview-kwg1rk` (it holds everything through Episode 3).

> **Episode 2 is done (v6, 2026-11-25): read "Episode 2: how it was made and what it taught us" at the end of
> this file before Episode 3.** Work continues from branch `claude/episode-2-sound-preview-b8mxtd` (it holds
> lookdev-steve plus all of Episode 2).


For the session(s) that rework **Two Worlds · One Glitch** (Episodes 0-10)
into **one long-form landscape video** for the channel. Read this first, then
the files it points to. It sums up how the finale was made with the creator,
so a fresh session can work the same way.

## What the creator asked for

- **One long movie** for the channel (long-form, not a Short), made from the
  whole series, Episode 0 to the finale.
- **Landscape, one screen size** (16:9, 1920x1080) for the whole movie; the
  Shorts were vertical (1080x1920).
- **Everything in the upgraded ("new") look**: Episodes 0-8 were made in the
  old kit look and must be rebuilt in the new look, like Episodes 9-10.
- **The beginning and the end belong together: "one core, two
  perspectives".** Episode 0 (the first portal, Null coming through, the
  chase, the bridge) and the finale's ending are the same story seen from two
  sides. That is already true of the episodes as made: the movie keeps
  them as they are, in order, so the ending answers the opening.
- **Work it part by part**, the creator giving notes on each part, as in the
  finale.
- **A remake of what already exists**: same story, lines and sound; only the
  picture changes (see below).

**Decided by the creator: this is a remake, not a new story.** Nothing
about the story, the script or the sound is open:
- **Same story, same order, same lines.** Episodes 0 to the finale, as
  published. No new scenes, no new bridges, no new bookends, no rewritten
  lines, no new interpretation of the scenario.
- **No new voices, no new sound.** Reuse each episode's finished soundtrack
  and timing as they are (the final mix and `timeline.json` on each
  `preview-<episode id>` branch, or the CI run that made them). Nothing is
  re-recorded and nothing goes to the TTS.
- **"One core, two perspectives" already exists.** Episode 0 is the bridge
  moment seen the first time (Steve and the Noob running, the fall); the
  finale lives the same moment again from inside the loop (the "Noob, RUN!"
  deja vu, "412 times", "I built a trap"). The beginning and the ending are
  already written and rendered; the movie only has to keep them as they are
  so they answer each other.
- **What changes is only the picture:** landscape 16:9 and the new look.
  Episodes 0-8 are re-staged in the new look, shot for shot on their
  existing timing and sound; Episode 9 and the finale are reframed for
  landscape and re-rendered.
- **The Shorts packaging is dropped** (it isn't content): "FINALE n/5"
  badges, to-be-continued cards, end cards, "next episode" cards, episode
  number cards. Everything inside the story stays, captions included (in a
  landscape layout). The episode titles become YouTube chapters in the
  description.

So **don't ask the creator about story, perspectives, length, cuts, captions
or music**: those are settled above. Ask only about something genuinely
technical that this brief and the files can't answer, and propose your own
answer with the question.

## Read these, in this order

0. **`story/creator_notes.md`: everything the creator has asked for and
   insisted on, from the first episode to the finale. Follow it.**
1. `story/bible.md`: the canon. Its rules override any draft.
2. `story/playbook.md`: the creator's eye and YouTube's numbers. Most of it is
   about Shorts; the "creator's eye" rules (section 2) and the checklist still
   apply to long form.
3. `story/ep10_handoff.md`: the pipeline, file by file, and the working rules.
   Everything in it still holds.
4. `story/ep10_finale_novel.md` and `episodes/ep10_p*.json`: the finale as
   built (14 parts).
5. `src/lookdev/README.md`: the new-look characters and world.

## How the finale was made (copy this loop for every movie part)

The finale was built as **14 parts of about 7-17 s each**, one renderer per
part (`src/lookdev/ep10_pN_*.py`), one episode file per part
(`episodes/ep10_pN_*.json`). For each part:

1. **Story beats** for the part, agreed with the creator in words.
2. **Episode file**, then **voices only** on CI (`voices_only=true`). Send the
   creator the **sound preview** (an m4a) and wait for notes on words and
   timing. Never render frames before the sound is approved.
3. **Renderer**, then **local test stills** (`--times`, `--res 720`,
   `--samples 12`) at the key beats: look at them before anything else.
4. **CI preview** (`res=720`, `new_samples=20`), sent to the creator.
5. Creator's notes, fixes, a new preview if needed.
6. **Full render** on approval (`res=1080`, `new_samples=64`,
   `prep_from=<the approved voices run>`).
7. **The review gate** (see `CLAUDE.md`): `tools/review_part.py`, then the
   `part-reviewer` agent with the creator's request word for word. Send only
   on PASS, with the reviewer's summary; the creator gives the final
   approval.

**The creator's notes from the finale. Treat them as rules:**
- **No sudden turns.** Characters turn like people: head, then shoulders, then
  hips, with a step; nobody snaps round (when grabbed, when put down).
- **Nothing appears from nowhere.** A prop is seen arriving (the duck walks
  over before the Noob picks it up); the robot arms *transform* out of Patch,
  piece by piece ("mechanic, Gundam-style"), they don't just appear.
- **Bodies never go inside walls or the ground.** Hanging characters hang
  clear of the wall, from their raised arm; feet land on the ground.
- **Poses must read:** sitting legs bent and planted, not squashed; a
  one-handed turn while hanging hangs straight from the raised arm.
- **Faces carry the scene:** anger means knitted brows (pulled together and
  down); crying faces go in the middle of the frame, lit, not at the edges in
  the dark.
- **No backs to the camera.** The camera never loses the characters, never
  ends up inside grass or a wall.
- **No black between parts**, no dead air at the joins.
- **Comedy timing:** instant interruptions, room for punchlines.

## Technical notes from the finale

- **Renderers:** `apply(E, t)` sets up one frame from time alone, so any frame
  renders in any shard. Anything measured once (for example a neck height)
  goes in a `prepare(E)` that runs on the first frame of *every* shard; a late
  shard that relies on state set by an earlier frame crashes.
- **Reuse between parts:** a part can import the previous part's builder
  (P12 -> P13 -> P14). `ep10_p7_reveal.cast` takes hooks (`steve_pose_hook`,
  `steve_face`, `noob_face_hook`, `force_shot`, `lip_frame` and more), so later
  parts change the acting without copying the scene.
- **CI** (`.github/workflows/render_episode.yml`, 40 shards, about 20 running
  at once):
  - `prep_from=<run id>` reuses that run's approved sound and timing.
  - `reuse_run_id=<run id>` with `new_range=a-b` re-renders only seconds
    a-b of a new-look part and keeps the rest of that earlier run's frames.
  - `assemble_from` re-runs just the assembly.
  - A shard that dies (a lost runner): wait for the run to end, then
    `gh run rerun <id> --failed`.
  - Stuck runs: `gh api -X POST repos/BagiTheKing/two-worlds-bot/actions/runs/<id>/force-cancel`.
  - Results: artifact downloads are blocked here; read
    `git show FETCH_HEAD:episode.mp4` from the `preview-<episode id>` branch.
  - Wait for runs with a background until-loop (`run_in_background`, timeout
    7200000); a background task is stopped after 2 hours, so restart it if a
    run is still going.
- **Cost:** one ~13 s part = 40 shards x about 1 hour = about 40 runner-hours
  at 1080p/64 samples. A 10-minute movie is roughly 1,500-2,000 runner-hours:
  at 20 at a time, about 4 days of non-stop rendering. Plan the order so the
  creator has something to review while the rest renders, and re-render only
  ranges (`new_range`) after notes.
- **Joining:** `tools/finale_join.py` cuts each part's silent tail and any
  trailing black, brings every part to -15 LUFS, and adds the badge and the
  to-be-continued card. For the movie, the same joining without the badge and
  card (`--no-card`, and drop the badge), or a movie version of it.
- **Thumbnails:** `tools/thumb_finale_series.py` (the series image with new
  lettering), `tools/thumb_finale.py`, `src/lookdev/ep10_thumb1.py` (a still
  staged from a part's scene). A long-form thumbnail is 1280x720 landscape.

## What changes for landscape (16:9)

Everything below assumes a vertical frame and needs a landscape mode:
- **Render size:** renderers set `resolution_x = res * 9 // 16`,
  `resolution_y = res` (`ep09_new.py`, `ep10_entrance.py` and the parts
  built on them). Add an aspect switch (for example `--aspect 16:9`) rather than
  forking the files.
- **Cameras:** every shot was framed for a tall frame (two characters stacked
  with Null above them, close-ups filling the height). In 16:9 each shot needs
  reframing: wider lens or further back, side-by-side staging, and the sky and
  world now fill the sides. Expect to revisit every camera, part by part.
- **Assembly:** `src/assemble.py` is fixed at `W, H = 1080, 1920`; captions sit
  at `caption_y` 1420; the watermark, badges and cards are placed for vertical.
  It needs a landscape layout.
- **Episodes 0-8** were made with the old kit (`src/kit/`, the Episode 0 rig).
  In the new look they are new renderers, as Episode 9's new-look section and
  the finale parts are. Their episode files (`episodes/ep00_the_end.json` to
  `ep08_steve_hiding.json`) still hold the lines, the timing and the sound
  design to start from.

## The plan

**Start with Episode 0, now.** No pilot on a finale part, no proposal round:
the creator wants the movie built in story order, Episode 0 first, then
Episode 1, Episode 2 and so on to the finale. The landscape setup is built
as part of Episode 0 itself.

1. *(removed: there is no separate landscape test.)*
2. **Episode by episode, in story order, starting with Episode 0**, each on its
   existing soundtrack. **Before building anything for an episode or part,
   study the published version frame by frame:**
   - get it from its `preview-<episode id>` branch (`git show
     FETCH_HEAD:episode.mp4`, and its `timeline.json`);
   - look at every frame of it: contact sheets at 8 frames a second or more,
     time-stamped (`tools/review_part.py <dir> <mp4> --every 0.125` makes
     them, plus the first and last frame of every shot), and full-size frames
     wherever the action is fast;
   - write a **shot list** in the repo (`story/movie/<episode>_shots.md`):
     for every shot, its start and end time, who is in frame and where, what
     they do, the line being said, the faces, the camera (distance, angle,
     movement), the props and effects, and the sound cues;
   - build the remake to that shot list, shot for shot on the same timing,
     and compare your stills with the original frames side by side before
     sending anything.
   Then: stills, preview, the creator's notes, full render, with the review
   gate before each send (the reviewer gets the shot list and the original
   frames too). Episodes 0-8 need new-look
   staging of their existing shots; Episode 9 and the finale are reframed.
3. **Join** the chapters in order (the Shorts packaging removed), one
   loudness pass, YouTube chapters, thumbnail, upload text.

Work one chapter per session where possible: each session reads this brief
and the chapter's files, so it starts clean instead of carrying a long
conversation. Update this brief at the end of each session with what changed
and what was learned.


## Episode 2: how it was made and what it taught us (2026-11-25)

**State.** Ep2 v6 preview (720p, 68.1 s): run 45519397363, branch `preview-movie_ep02_v6` (`episode.mp4`).
Sound and timing: `movie/ep02_v6` (audio.flac, voice.flac, timeline.json, voice_log.txt). Earlier versions kept
in `movie/ep02` (v4) and `movie/ep02_v5`. Renderer `src/lookdev/movie_ep02.py`; episode file
`episodes/movie_ep02_the_plan.json`. The creator's notes on it are in `story/movie/fixes_2026-11-23.md` (all of
them, word for word) and the standing rules they set are in `story/creator_notes.md` ("Notes from the Episode 2
v5 previews"). The faults caught on the way: `review/ep02_v5_failures/`. Awaiting the creator's verdict on v6.

**Still open, before Episode 3 is joined:**
- Episode 1's last shot shows the sky rift; its edge is now magenta (`movie_ep01._crack`, shared): re-render Ep1's
  last ~2 s so the Ep1 to Ep2 join still matches.
- Episode 3's opening must pick up Episode 2's new ending: Steve and the Noob dive into the swirling portal (it
  stays open), the dragon (scale 0.95, wings folded) plunges in after them, a violet ripple on the surface, cut on
  the swirl. Ep3's "Through" opening becomes only the tumble and the landing on the Noob's side, the dragon
  bursting through after them ("It used our portal"). Ep3's sound must carry on Ep2's last cue: `dread`
  (smooth, seed 7, gain 0.24), already 6.46 s in at the cut (`offset: 6.46`), not Null's theme (gone from Ep2).

**How we work now (the creator, 2026-11-25):**
- Credits matter: build carefully, render once, send the video. No reviewer passes unless the creator asks; the
  creator watches every preview themselves (send each preview video, even a failed one; never hide one behind
  a verdict). Re-render only what changed (`reuse_run_id` + `new_range`).
- Before any CI render: local test stills (Blender is pip-installable here: `pip install bpy`; the MCprep pack
  comes from Google Drive, so switch this session's network to the creator's "two-worlds-bot" environment).
  360p, 8 samples is about 15 s a frame; `tools/contact_sheet.py <frames_dir> <out.png> 3` makes a labelled sheet.
- Sound first (voices_only, ~4 min), then the picture.
- When the creator gives solutions, use them; push back only where one can't work, and say why.

**Pipeline additions (src/audio.py, src/music.py, the workflow):**
- `voices_from` may be a repo folder (e.g. `movie/ep02_v6`): every finished line reused exactly. A line marked
  `"new_take": true` is re-recorded (Gemini) even if the folder has it; nothing else is.
- Gemini reads `[directions]` aloud on short shouted lines: record them `solo_only` with `solo_text` in capitals
  (e.g. "DON'T!", "INTO THE PORTAL! NOW!") and `"shout": 3-4` (rumble cut, 2.5-4 kHz presence, a little drive,
  louder). Check the voice log's hearing check after every voices run.
- `"voice_air": 0.12` (episode): a short outdoor reflection on the voices (no dry studio sound).
- `"deess": 6` (line): harsh s sounds softened. `clean_tail` now removes end-of-take bursts split by digital
  silence (the "tchch").
- Foley (sfx kinds): `gstep` (grass step, `heavy` for creatures), `zgroan` (zombie groan, voice-like),
  `clink` (pickaxe), `shatter` (stone and plastic breaking), `wingbeat` (huge wings), `droar` (the dragon's roar,
  breathed). Old synth sounds (`whir`, `growl`, `roar`, `flaps`) read as a "distorted synth buzz": don't use them.
- Music: `drone` cue (a serious low bed); `dread` with `"smooth": true` (no square-wave buzz). Rules: no upbeat
  track under a serious line, silence for comic pauses, tension (not a bouncy groove) for a chase.

**Renderer lessons (every one cost a render):**
- `apply(E, t)` must depend on time alone: anything remembered from an earlier frame (a grab position, a toss
  start, a last yaw) breaks on CI shards. Compute such things from time once (see `_cling_root_at_grab`,
  `_toss_from`).
- Call `bpy.context.view_layer.update()` after posing a rig whose matrices others read in the same frame (the
  dragon's head for the held zombie, the looks, the cameras).
- Cameras: never follow a character's facing or a moving head (they jump when the character turns, or end up
  inside the body). Anchor close-ups to fixed spots (where they stand, where the target is at the shot's start).
  Check every camera for backs, blockers (another character's head, a bush, a column) and the 180-degree line.
- Staging: place characters so that nobody stands in another's line to what they look at; keep them 1.4 m apart;
  check clearances numerically (`tools/clearance_ep02.py` checks a creature's oriented part boxes against the
  trees, the portal, the characters and the ground); fold wings near trees and openings.
- Path keys must not reverse direction where the heading comes from the velocity (the dragon flipped 180 degrees
  at the snatch); hold a heading explicitly for such moments.
- Lighting: when a camera looks at the sky, aim the key at the characters (else faces go dark red); after the
  portal opens, keep its violet light off faces; a soft camera-side fill keeps skin its own colour.
- Life: `life()` adds drift, accents on stressed syllables (from the lip-sync), blinks; never a stiff A-pose;
  walking speed matched to the stride (feet planted); impacts get anticipation, a 3-frame snap, a 2-frame
  hit-stop and a camera shake.
- Clarity: one event at a time (stagger by 0.5 s); props that matter readable (less motion blur: shutter 0.28);
  materials matte and textured like the world.


## Episode 3: how it was made and what it taught us (2026-11-25)

**State.** Ep3 v2 (the creator's notes on the published Short, 2026-11-25; the story in `story/movie/ep03_shots.md`,
"v2"). Sound approved: `movie/ep03_v2` (58.3 s; voices run 45628706087 + 45631569353). Renderer
`src/lookdev/movie_ep03.py`; episode file `episodes/movie_ep03_the_dragon.json`. Preview: CI run 45649852160 (`preview-movie_ep03_v2`), its
first 0.5 s re-rendered by the next run (`preview-movie_ep03_v2b`: the one to use). With it: Ep2 v7 (the v6 picture, the buzz-free sound `movie/ep02_v7`, the dragon's new skin
and the lens flare from 48.7 s, reusing run 45519397363) and Ep1 v9 (the rift with its magenta edge from 24.9 s,
reusing run 43968500715, `preview-movie_ep01_v9`; the v8 cut of the walk, 3.0-5.0 s, re-applied locally with ffmpeg
(a 60 ms audio crossfade), 28.8 s). Ep2 v7: `preview-movie_ep02_v7`. All sent to the creator; awaiting their notes.

**The join Ep2 -> Ep3.** Ep2 ends on a violet-white flare washing the lens as the dragon's head enters the portal
(`movie_ep02.lens_wash`/`set_wash`, 0.72 at most); Ep3 opens on the same wash clearing in 0.45 s into the tumble
through the swirl. Ep2's last cue now runs to the cut (`"sustain": true`; it used to die 2.6 s after its hit, so the
run and the dive had no music); Ep3 carries it on exactly (`dread`, smooth, seed 7, `offset` 6.46, `hit_at` 0.05,
`rise_over` 6.46: the same heartbeat and the same rise). Ep3's last cue is `open_tail` for Ep4.

**Sound lessons.**
- The "buzz" the creator kept hearing was the creature voices: `zgroan` and `droar` were stacks of 30-40 harmonics on a
  low pitch. Both are now breath through a throat (formant-filtered noise, a faint sine voice): no buzz. The square
  plucks/lead of `chase` and the saw `braam` hits have buzz-free versions (`"smooth": true` on `chase`, `dread`,
  `rumble_rise`; `music.boom`). Check a spectrogram for wavy harmonic stacks before sending.
- New: `glass` (crystal shatter), `"stutters"` (the whole mix freezes: a 70 ms slice repeated, then silence; the voices
  kept), `"cut"` on any sfx (stopped dead at a moment: anything still sounding at a freeze). `sfx_glitch` has a 1.5 s
  tail: cut it for a short tick.
- `own_scene` acted takes read their direction aloud for short Noob lines ("Cheerful wave, then puzzled..."): record
  short lines `solo_only` with plain `solo_text` instead. Mark lines taken in a run with `taken_in`, not `new_take`, or
  every rebuild calls the voice service.
- A sound-only fix to a chapter with unchanged timing goes straight onto the existing picture with ffmpeg (no render).

**Picture lessons.**
- Measure the rig before staging it: the dragon's head is 3.6 m ahead of its root (not 5); its wingspan is ~15 m; its
  heading vector is `(sin(yaw), -cos(yaw))` for this codebase's yaw (0 faces -y). Probe positions with a small script
  (`build` + `apply` at the key times, print the head, the seat, the cameras) before rendering: one probe found both a
  wrong heading and the wrong head offset.
- Contact moments are keyed from the contact: the wall hit, each crystal, the kill and the landing on its back are
  solved from where the head or the seat must be at that time (`_seat_at` poses the dragon at the landing time).
- A character looking at something on the far side of the set shows its back to every camera on the near side:
  shoot those moments as a reverse angle from the thing looked at (the frozen player's view from the ledge).
- Keep the scenery clear of the cameras' side (the course ahead was first in front of two cameras) and keep anything
  that flies (kicked cobblestones) clear of close cameras.
- A world for the obby: `part()` (studded plastic, `rbx_neon` for kill bricks and checkpoints), `_far_world` (towers,
  trusses, spinners, kill paths, checkpoints in the haze), `_clouds` (puffs round it, a sea below); mist from 30 m.
- The freeze reads in-world: full beats and a roar, then a stutter back twice (`freeze_time`), wings locked mid-flap,
  debris hanging, the camera's handheld stopped, the sound stuttering into silence.
- 360p, 8 samples is ~15-20 s a frame here; one still per shot (33) is ~10 min. Two or three rounds of stills caught
  every staging fault before the CI render.

**v3 (2026-11-26).** The creator prefers the old takes of the old lines (BOSS FIGHT!, It used our portal. Hide!,
Tutorial says jump!, Don't-, Checkpoint!, Worlds don't lag.); the four added lines keep their new takes. Sound
`movie/ep03_v3` (built locally with `--keep-timeline movie/ep03_v2/timeline.json`: the same beats, the old takes placed
at the v2 line starts), the six line spans re-rendered for lip sync on top of run 45667919167 (`preview-movie_ep03_v3`).
Rule from this: **a line that existed before keeps its original take unless the creator asks for a new one**; "more
energy" notes go to new lines, music and foley, not to re-recording approved lines.

**What Episode 4 picks up.** Ep3 ends on the frozen dragon flickering into the missing texture over the spawn pad,
the Noob lying on its neck, Steve below looking up, REALITY 92%, the portal still flickering behind them. The last cue
(`dread`, minimal, smooth, hit at `glitch`, `open_tail`) is silent from 2.6 s after its hit: Ep4 opens on that
silence and the sub drop's tail (carrying it on is `offset` 3.0, nothing left to hear). The published Ep4 ("This Block
Shouldn't Exist", `episodes/ep04_the_block.json`, `preview-ep04_the_block`) opens with the dark block "fell off the
dragon": show it falling off the frozen, glitching dragon at Ep3's place (the obby world of `movie_ep03.py`, which Ep4's
renderer can import: `build`, `part`, `_far_world`, the cast). Patch arrives in Ep4: he must be seen coming from
somewhere (nobody from nowhere). The dragon's fate after the freeze is open: decide it on screen, don't leave it hanging.


## Episode 4: how it was made and what it taught us (2026-11-27)

**State.** Sound `movie/ep04` (53.2 s; voices run 45910763547; all 15 lines pass the hearing check), sent to the
creator. Renderer `src/lookdev/movie_ep04.py`; episode file `episodes/movie_ep04_the_block.json`; shot list
`story/movie/ep04_shots.md` (the decisions, the places, every shot). Picture preview: CI run 45915425874 (720p, 20
samples) -> `preview-movie_ep04`. With it, the creator's two Ep3 seam notes as range re-renders on Ep3 v3 (run
45907642735): the missing texture held over Ep3's last 8 frames (Ep4 opens on it) and the cloud behind the dragon's
head lifted in the burst shot only: run 45915682288 -> `preview-movie_ep03_v3b`. If those runs are still queued
or failed when you arrive, check them (`list_workflow_runs`), rerun failed shards, and send the videos.

**The story as built (the creator's ~60 s blueprint, 2026-11-26).** Ep3's last instant goes on; one last
missing-texture shudder; the block rips out of the dragon's chest (sparks), lands on the blue terrace; the Noob is
flung off and belly-flops onto a spawn ring that lights (a checkpoint). The dragon's fate: the glitch crystal that
held the frozen players seals it in the sky. "A secret block!" / "It fell off the dragon. Don't touch it." Two
touches (poke; "Again!" karate chop): zap, burst, one dark cube drifting off (the bible's planting rule: kept, one
per death, off-centre), respawn with squash and stretch, a tether from the ring into the cube, a shockwave, the cube
0.45 -> 0.85 -> 1.45 m, REALITY 92 -> 89 -> 85 (one drop per respawn), the hum deeper each time. Patch squeezes out
of the portal (a cyan warp: seen coming from somewhere), stops between the fist and the cube: "Please stop doing
that." Steve jumps back into a guard; "A talking cube!"; "I'm Patch. I find glitches." (added: he is named); the
scan from the front right (a clear line, nobody in the beam); "It's feeding on your respawn loop." (the creator's
line) "It grows every time you come back." "So I'm helping!" "No." (music cut dead). The twist in silence: Patch's
eye dilates with a scanline glitch, "Wait. I know you." "...You do?" "From a world that got deleted." (a low swell,
one high note, ringing into Ep5); hold on the Noob's stunned face, Steve's glance.

**Sound lessons.**
- **The voice cache forgets.** Ep4's published takes had gone from the CI cache (the run stopped with
  `voices_cache_only`, as it should, instead of recording new ones). The published run's `prep` artifact (30-day
  retention) held the raw scene recordings (`build/scenes/<first line>.wav`), the mix and the timeline, but no
  voices-only stem (that came on Nov 7). It was saved an hour before expiry: the workflow now copies any
  `voices_from` prep into `preview-logs` (`prev_prep/`), so a voices run with `voices_from=<old run id>` rescues it.
  Episodes 5-8's preps must be rescued the same way into `movie/ep0N_published` (raw): see START HERE for the run
  ids and the deadlines.
- **Rebuilding finished takes from a rescued prep** (`movie/ep04_published`, made locally): run `audio.build` on the
  *published* episode file with `--keep-timeline`-style `keep=<its timeline>`, `gemini_speak` patched to return the
  matching `scenes/<first line>.wav` (lines with `cut_at` are cut exactly as published), `split_scene`/`cut_lines`
  stubbed (Whisper's model host is blocked here; pinned cuts don't need it). Solo takes are not in the scenes: lift
  them from the published mix and subtract the bed (rebuild it with the same code and timeline, placeholder voices
  of the right spans, capture `keep_under`'s output, fit its gain on voice-free windows, Wiener-style spectral
  subtraction). The bed sat 20-27 dB under the solos. Check every line by cross-correlation with the published mix
  (0.73-0.99 here). Save `voice.flac` + `timeline.json`: that folder is a `voices_from`.
- Cache keys: a scene's key is its turns (speaker, direction text) and voices, grouped as consecutive lines with at
  most two speakers; solo lines (`solo_only`) are left out of scenes. Added lines must be `solo_only` + `new_take`
  so the old scenes group exactly as before. A line to replace keeps its place marked `unused` (still recorded with
  its scene, never placed) and the new take is a new line (Ep4's `noob_touched` -> `noob_touched2`). A different
  `solo_text` ("I touched it!!") forces a fresh recording. `new_take` solo lines now get all their takes even in a
  cache-only run.
- Takes reused from `voices_from` are placed "finished": per-character effects must be applied there too (Patch's
  `fx: "patch"` chain was missing on his reused lines at first).
- New sound code: Patch's voice (`cast.fx = "patch"`: 180 Hz high-pass, a 19 ms metallic slap and a slow flanger,
  ~10% wet; `patch_soft` on a line, 5%); sfx `hum` (`semi`, `sub`), `zap`, `siphon` (`big`), `ping`, `trill`,
  `warp`, and `crackle`/`land`/`fall` exposed; music `bounce` (light marimba comedy), `curious` (Patch), `deleted`
  (sub swell, one high note); music `mutes` (drops out dead on a gag, the groove keeping time underneath).

**Picture lessons.**
- **Picking up a chapter exactly:** import the previous renderer, build its world, and pose its last instant by
  swapping its beat table into `B` (`_use(E, 3)` ... `_use(E, 4)`; only one beat name collided). Measure what you
  need once in `prepare(E)` (the frozen pose, the Noob's seat, the last camera) and keep `apply` time-only.
- **Update order:** anything a character looks at must be posed before the character (Patch before Steve and the
  Noob), and anything that uses the camera's position must get this frame's (compute `_cam` first). Stale
  positions turned Steve's back to the camera.
- **Props in hands block faces:** Steve's pickaxe with a bent elbow sits in front of his face from most front
  angles; keep the elbow low (10-35) for a "ready" grip.
- **Cameras:** check each against every large prop's box (one camera sat inside the grown cube) and against hanging
  debris; for an over-the-shoulder, put the camera well back (3.4 m), well to the side (1.25 m) and high (+0.75 m)
  so the near head is small in the lower corner. A locked master shot for a growing prop gives the viewer a ruler.
- A crystal shell over a posed rig: link each mesh's data to a new object with an object-level material, place it
  at the posed matrix scaled ~1.07 about its centre, reveal by distance from the root.
- 360p/8-sample stills: five rounds (25 + 17 + 10 + 4 + 2 stills) caught every staging fault before the CI render.

**What Episode 5 picks up.** Ep4 ends on the twist: the Noob (REACT_N, -6.95, -0.8) stunned, Patch (-5.45, -3.0,
1.85) facing him, eye dim, the 1.45 m glitch block hovering at the terrace's front corner, Steve on the grey pad's
edge (-2.1, -1.3), the dragon sealed in crystal over the spawn pad, the portal flickering, REALITY 85%, the
`deleted` cue ringing (open tail: carry it on). The published Ep5 ("Noob Found Creative Mode",
`episodes/ep05_creative_mode.json`, `preview-ep05_creative_mode`) opens on "I can BUILD stuff!" / "Since when?" /
"Since the block!": **show on screen how the block gives him the power** (it is right there, huge, fed by him: he
touches it a third time and it pours into him instead of killing him, or it shatters into him). Then the statue,
the castle, the door, the duck (one of the Noob's builds: in the Short it is built on its own pad before the castle; show him building it so its vanishing lands), Patch's "It's not
you. Something is deleting what doesn't belong.", the wave, REALITY to 71% (the movie meter, one drop per event).
The same obby world (`movie_ep04.build` / `movie_ep03`), the same rigs and Patch (`patch.py`). Its takes:
`movie/ep05_published` (rescued raw: rescue it first if missing; then build the `voices_from` folder).


## Episode 5: how it was made (2026-11-27, in progress)

**State.** Episode file `episodes/movie_ep05_creative_mode.json`; sound `movie/ep05` (55.65 s, voices run 45918732916,
13/13 lines pass the hearing check), sent. Renderer `src/lookdev/movie_ep05.py`; three rounds of local stills; CI
preview runs 45922474466 (one shard crashed: a camera used state from the previous frame) + 45930883334 (range
5.37-7.05 on top) -> `preview-movie_ep05`, sent to the creator 2026-11-27. Awaiting notes. Lesson: `_cam` must never
read state set by an earlier frame (shards start anywhere). Shot list `story/movie/ep05_shots.md` (the decisions, the places, every shot).

**The voice rescue that worked (for Ep6-8).** The prep artifacts download straight from the Actions API
(`download_workflow_run_artifact` gives a signed URL on a `productionresultssaN.blob.core.windows.net` host; the
environment allows sa5, sa16, sa30, sa31). Rebuilding with the *published run's own code* (a worktree at its head
commit) and the lines at their unrounded times makes the bed bit-exact (-80 dB residual), so the solo lines lift out
cleanly (corr 0.999). With today's code or a rounded timeline the bed is off (Ep4 needed Wiener subtraction).

**Sound lessons.**
- New: `erase` (the one deletion sound: bit-crushed tear, inward suction, 60 -> 30 Hz vacuum, cut dead; `size`),
  `btool` (click-lock, scan, pop by `size`), `slam`, `door` (hinge creak, no crack), `gust` (wind through a doorway);
  `"stutters": [{"at": .., "n": 0, "silence": 0.15}]` gives 0.15 s of dead air after an erase.
- A reused take can be lifted without re-recording: `presence` (dB at 2.5-4 kHz) and `gain_db` on the line.
- Carrying on the `deleted` cue: `offset` = the seconds already heard, and `fall_at` (cue time) so its note stays
  fallen. The master level is set per chapter from its dialogue: match the carried cue's gain to the previous
  chapter's last second at the cut (Ep5 needed 0.62 vs Ep4's 0.3).

**Picture lessons.**
- The grey spawn pad is under the sealed dragon's crystal and the hanging cobblestones: nothing goes on it.
- One erase material (`erase`: object attributes `e_hi`, `e_cut`, `e_line` read from custom properties; the colour
  from the object colour) builds and erases everything: swap the slots to it (link OBJECT) for the window, restore after.
- Studio's selection box is `roblox.Gizmos` (`mode: "snap"`, `k` > 0.5 = the white first frame).
- The Noob's hand tool: a child of `E.N.arms["sr"]` at (0, -0.05, -1.38), handle along -y (arm space): raised it
  stands up, lowered it points forward (never behind the hip).

**What Episode 6 picks up** (from `movie_ep05.py`'s last instant; confirm against its final version before staging):
- **Where:** Ep3's obby with the course erased: the five stones west of the terrace, the orange stepping stone,
  the checkpoint (pad, flag), the truss tower and its high stage are gone. Left: the grey spawn pad, the blue
  terrace with the violet ledge (castle gone), Ep4's white spawn ring (empty: the duck was erased), the **door**
  standing open at the terrace's front edge (hinge (-8.08, -2.2), opened 95 degrees over the drop), the **dragon
  sealed in crystal** over the spawn pad, the portal flickering behind, the far world in the haze. The sun 25% dimmer
  and cooler.
- **Who:** the Noob on the terrace near (-5.4, -1.3) (`N_BUILD` + (-0.05, 0.25): he recoiled from the edge), scared, the BTools hammer in his
  right hand; Steve at (-2.35, -1.2) (`STEVE_D`) facing the Noob, flat brow, after "...That wasn't us."; Patch near
  (-7.1, -1.7, 2.6) looking at the Noob. REALITY 71%.
- **Sound at the cut:** the void wind (ambience `void`, 0.05) and a faint `drone` (seed 4, gain 0.07, `open_tail`,
  from `stairs_gone+1.2`): carry it on with `offset`.
- **Ep6's published opening** (`episodes/ep06_deleting_itself.json`, `preview-ep06_deleting_itself`) erases the
  dragon, then the duck's pad and the door: in the movie that is the sealed dragon, the empty spawn ring and the
  door, **by Ep5's erase rule** (import `movie_ep05`: `_erase_material`, the `erase` sfx), REALITY ticking down from
  71. Then "The world is DELETING itself!" / "Then we stop it." / Patch's "Oh no." / the pickaxe, the wall, the TNT
  erased in turn ("...My pickaxe.", "Wall!", "...No wall.", "It deleted the BOOM!") / "It's not attacking. It's
  correcting." / the face: Null's first "...Hi?" copying the Noob's / "Someone is watching... you." Null is new on
  screen: he must be seen coming from somewhere (the bible: he is made of the Noob's respawned bodies; the dark cubes
  that drifted off at each of Ep4's deaths are the planted clue).


## Episode 7: how it was made (2026-11-27, in progress)

**State.** Branch `claude/movie-ep07` (cut from `claude/movie-ep06`). Voices: `movie/ep07_published/voice.flac` rebuilt
from run 41463846907 (scene lines -78..-87 dB; the solos "From last time." (`solo_text`) and "I don't want to be
deleted." (`own_scene`) were missed by the tool at first: it now lifts them). Episode file
`episodes/movie_ep07_another_world.json` (~51.5 s, local build); shot plan `story/movie/ep07_shots.md`; a local sound
preview `movie/ep07/ep07_sound_preview_local.m4a` (Patch's one new line a placeholder). Next: the voices-only CI run
(the new take), the sound preview, the renderer `src/lookdev/movie_ep07.py`, stills, the CI preview.

**Sound additions.** `voice_hall` (episode): a wide digital hall on the dialogue (`decay`, `wet` as a plugin-style mix,
`hp`, optional `from`/`to`), added after the ducking. Ep7 uses decay 1.1, wet 0.13, hp 250, to the breach.

**What Episode 8 picks up** (confirm against `movie_ep07.py`'s final version and the CI timeline before staging):
- **The cut:** Ep7 ends on a full white-cyan flash (Patch's emergency warp out of the cracking Memory Grid), held
  ~0.3 s. Ep8 opens on that flash clearing onto the grass in front of Steve's hidden mossy obsidian portal, late
  golden sunset (the forest of `video_2.mp4`). Never the obby, never Null.
- **Who:** Steve (empty-handed), the Noob (no hammer; scared, worried brows: he just said "I don't want to be
  deleted."), Patch (his eye flashed amber on "It found the archive- I only have one stable coordinate left!", then
  flared cyan for the warp). They should arrive like in Ep7: tumbling out of the warp, not popped in standing.
- **Sound at the cut:** Patch's warp chime (sfx `chime`, pitch 1.25, gain 0.6) hits on the flash, ~0.3 s before
  the cut (`flash` beat): carry its tail on (`at: -0.3`; take the exact offset from Ep7's CI timeline). Under it a
  rumble rise and crackle from the breach; the `memory` cue was cut dead at the breach (no music to carry). The
  voices were in a hall: Ep8's are dry, outdoors.
- **REALITY 30%** at the end of Ep7 (the published Ep7 ended at 30% too).
- **Story link:** "one stable coordinate left" = the place Steve's first portal stands: Ep8's confession ("I built
  the first one. Before I met you.") pays it off; Steve's guilty glance in Ep7's shot 9B foreshadows it.


## Episode 8: how it was made (2026-11-27, in progress)

**State.** Branch `claude/movie-ep08` (cut from `claude/movie-ep07`). Voices: `movie/ep08_published/voice.flac` rebuilt
from run 41851020512 (all lines lag 0, corr 1.000; the residual floor is ~-40 dB here, the same in voice-free stretches:
the mix's level fit, inaudible). Episode file `episodes/movie_ep08_steve_hiding.json`; shot plan
`story/movie/ep08_shots.md`; sound `movie/ep08` (61.24 s, voices run 46064416479, 9/9 lines pass the hearing check;
`ep08_sound_preview.m4a` sent). One new take: Steve's "...I didn't do that." (the published line was Patch's: kept
`unused`); the screams cut. Next: the renderer `src/lookdev/movie_ep08.py` (import `movie_ep07` once it exists; the
set is the finale's forest clearing, `ep10_part1_null_entrance`'s builder), local stills, one CI preview.

**Sound additions.** Ambience `evening` (breeze through oaks, leaf rustle on the gusts, crickets fading in: `crickets`
[start, end] level, its own seeded generator); the ambience lookup is now a table (`AMBIENCE`; `meadow` and the void
wind unchanged). Sfx `obsidian_boom` (45 Hz THOOM, leaves rattling), `plasma_hum`, `plasma_crack`, `stone_groan`
(the J-cut into Null's claws, 0.25 s before the end), `flint`, `vines`.

**What the finale picks up:** Ep8 ends on shot 5B, the blazing violet portal on the finale's opening camera plane,
the magenta crack, the stone groan already sounding: hard cut to frame 1 of `ep10_part1_null_entrance`. REALITY 12%.


## FINALE 1/5: how it was made (2026-11-27, in progress)

**State.** Branch `claude/movie-finale1` (Ep8 merged in). Sound `movie/finale1` (27.12 s, stereo): P1 and P2 are the
published mixes as they are; P3 re-paced on the creator's notes (`episodes/movie_finale1_p3.json`, the published takes
lifted into `movie/finale1_published/p3`), joined by `tools/movie_finale1_join.py`; the local sound preview
`movie/finale1/finale1_sound_preview_local.m4a` was sent. Renderer `src/lookdev/movie_finale1.py` (one scene for the
chapter); shot list `story/movie/finale1_shots.md` (every note and its fix, the seam, every shot). Local stills: five
rounds at 360-720p. CI preview: `prep_dir=movie/finale1`, `new_look=src/lookdev/movie_finale1.py`, `parts=new`,
`movie_end=27.119`, `movie_id=movie_finale1` -> `preview-movie_finale1`. Runs: 46080472881 (all frames), 46262595690
(ranges 3.4-5.45, 18.7-27.52 on top: P1's close shot was behind Steve and the Noob's backs; the sprint camera now
cranes over the boulder; the cold rim behind them, it had lit the boulder's top into a pale slab). Sent to the creator
2026-11-29; awaiting notes. Lesson: P1-P2 now have Steve, the Noob and Patch standing in the set: check every
published camera for passing behind or through them.

**The creator's notes on the published FINALE 1/5 (2026-11-27)** changed P3's pacing and music (allowed: the
creator asked): the 6 s slow motion after "RUN!" and the whip-pan cut, a 1.2 s shock beat before it, a hard cut into
the sprint, the chase on war drums, the split held, Null's flick and snap, a wide of Null banking after the Noob.
Lines and takes unchanged.

**Lessons.**
- The ep10 parts' prep artifacts (30-day retention) are gone; their voices were lifted from the published
  episode.mp4 with `tools/rebuild_published_voices.py` (the run's own code in a worktree). The AAC decode can be off
  by a few samples (P3: 14): cross-correlate the rebuilt bed with the mix and shift first.
- **A lifted take is louder than the raw take the mixer saw** (it comes out at mix scale / k): `master()` levels the
  dialogue, and `keep_under()` caps the background at an absolute -26 dB, so the whole background comes out ~8 dB
  low. Give reused lifted lines `gain_db` (-8 here) and check the section loudness against the published part.
- A cue for `keep_under`'s cap must live in the mids: sub-heavy drums use up the cap and measure quiet (LUFS).
  `war_drums` is mid-weighted (taikos at D2, toms, a snare rattle, the bass and strings an octave up).
- The pink "floor rectangle" was `world_fx`'s erase (the sky's horizon through the deleted chunks), not a light.
- The Noob's arms have no elbow: a bent-arm run is a forward-biased, shorter swing.

**What FINALE 2/5 picks up:** see the end of `story/movie/finale1_shots.md` (Steve on the left path, the Noob on the
right with Patch, Null banking after the Noob; war drums and Null's drone hard-ended at 27.12 s).


## FINALE 2/5: how it was made (2026-11-29, in progress)

**State.** Branch `claude/movie-finale2` (cut from `claude/movie-finale1`). The creator's notes on the published Short
(2026-11-29: continuity, blocking, the flashback, the void, the music and cartoon sounds, Patch's line) are in
`story/movie/finale2_shots.md` with every fix. Sound `movie/finale2` (37.92 s): ONE chapter build,
`episodes/movie_finale2.json` (P0 + P4 + P5 + P6 beats, prefixed `p0_`..`p6_`), the published takes lifted from the
three published mixes into `movie/finale2_published` (p4/p5/p6 + a joined voices_from folder), Patch's new take from
voices run 46270015700 kept there too (no line goes to the TTS again); `tools/movie_finale2_local_sound.py` builds it
locally, `tools/movie_finale2_join.py` makes the chapter folder (with the `parts` list). Sound preview
`movie/finale2/finale2_sound_preview.m4a` sent. Renderer `src/lookdev/movie_finale2.py`: P0 is new (1/5's scene,
`movie_finale1.build`), P4-P6 drive the published renderers on their own scenes; a shard builds the scene its frames
need (and again when they cross into the next part). CI preview: `prep_dir=movie/finale2`,
`new_look=src/lookdev/movie_finale2.py`, `parts=new`, `res=720`, `new_samples=20`, `movie_end=37.917`,
`movie_id=movie_finale2` -> `preview-movie_finale2` (runs 46276801456, all frames; 46284841075, range 13.5-14.05: the published ghost-Noob split hidden). Sent 2026-11-29; awaiting notes. Automatic checks: -15.5 LUFS, the join with 1/5 continues (7/255); the flagged "clicks" at 30.86 and 36.0 are consonants in the takes; the dark second (19) is the night flash.

**Sound additions (shared, added only).** Cue `void_surge` (`src/music.py`: big taikos on a slow lopsided pattern,
toms, a low anvil clang a bar, a sub rising and distorting over `rise_over`, a bit-crushed glitch storm; mid-weighted
for `keep_under`). Sfx `brass_hit`, `riser`, `rip`, `deep_scan`, `flash` (`src/audio.py`, `SFX.update`).

**Lessons.**
- The lift: cross-correlate the rebuilt bed (`_work/parts.npz` mix+score+voice) with the decoded mix first: P4 was 13
  samples early, P6 5 (pad the published audio); P5 0. The bed residual stays only ~-6..-9 dB on these parts (their
  rebuilt effects aren't sample-exact): the lifted voices carry the old music ~20-30 dB down, masked by the new cue.
- One chapter build (one master) instead of joining per-part masters: give lines `gain_db` so each part's dialogue
  sits at its published loudness (P5 +2, P6 -2.5 here; the new Patch take +1.5).
- Blender 5's Capture Attribute node: its sockets are Geometry, Selection, <item>: link the item by name, never by
  index 1 (that is Selection: the rip did nothing until this was fixed).
- 1/5's world at the seam: the two are 23 m apart (x -11 / +11.4, y -35) and a 10 m dome rises at (20, -40): cameras
  ahead of them sit inside the hill. `EN.EXTRA_KEEP` / `EXTRA_CLEAR` keep trees off new cameras (before the build).
- A per-frame "look" (which grade a frame gets) must come from the frame's own `apply`, not the last motion-blur
  sub-frame (the handler runs for sub-frames too).
- The island's ground: `I.H[(x, y)]` is a column's top; guard cameras above it.

**FINALE 2/5 v2 (2026-12-18, the creator's notes on the v1 preview).** Every note and its fix: the last table of
`story/movie/finale2_shots.md`. Sound: the core cutaway +0.45 s and the final hold +0.6 s (38.97 s; local build, no new
takes); the timeline's `assemble` block turns the assembler's vignette off; `caption_end` cuts "I AM RUNNING!" at the
wince. `src/movie_assemble.py` now has `lookdev-steve`'s per-chapter `assemble` block (vignette by time, gain_db) plus
`caption_end` per line and opt-in `"captions": false` / `"watermark": false` (default on: the creator's 2026-12-04
decision keeps them in every chapter; this round's note asked to remove them: pushed back, switchable without a
re-render). The big find: `ep10_p6_fall.block()` rendered every bridge block at twice its position (this Blender's
`transform_apply` bakes the location in): the planks under them never rendered (the published P6 hid it under the
violet reach part); `build_p6` re-centres them. Test stills passed the part-reviewer in 7 rounds (540p/12 samples), sent
as the quick preview; the 720p preview: run 50391834093 (all frames, `preview-movie_finale2_v2`) + run 50407032514 (ranges 10.55-11.65, 26.85-28.1, 33.3-34.4 after the reviewer's pass on the video: the spin to run through the cameras' side, no smear or motion blur at the leap cut, the cut back while Steve rises, Patch's close-up darker) -> `preview-movie_finale2_v2b`, PASS, sent 2026-12-18. For the 1080p final: `reuse_run_id` cannot carry a 720p run's frames; render all at 1080p/64 on approval. Lessons: a pose call that sets
`root_yaw` is undone by a later `root.rotation_euler = (x, 0, 0)` (keep z); turn a character while upright, then lie
him down (a yaw on a lying body sweeps his head through whoever is beside him); Steve's face reads crimson under this
island's violet light whatever the lights do (his face plate's colour is corrected toward tan in this chapter only);
the Noob's matte skin here vs 1/5's pixel skin must be matched.

## FINALE 3/5: how it was made (2026-11-30, preview sent 2026-12-01; v7b after the creator's notes sent 2026-12-23)

**State.** Branch `claude/movie-finale3` (cut from `claude/movie-finale2`). The creator's 3/5 blueprint (2026-11-30: a
continuity lock at the end of 2/5, 13 shots in ~52 s, technical fixes, acting, sound) is the spec; every note and its
fix is in `story/movie/finale3_shots.md`. Sound `movie/finale3` (52.0 s): one build, `episodes/movie_finale3.json`
(beats `s1`..`s13`), the published P7-P9 takes lifted into `movie/finale3_published` (`tools/movie_finale3_voices.py`:
the Noob's take spectrally gated of the old bed and split at its gap, "...Sorry." its own line), one new line (Steve's
VO "...you left them behind.", voices run 46397211109, kept in the folder with its echo on it);
`tools/movie_finale3_local_sound.py` builds it, `tools/movie_finale3_join.py` makes the folder. Sound preview
`movie/finale3/finale3_sound_preview.m4a` sent. Renderer `src/lookdev/movie_finale3.py`: ONE scene (part 9's build:
the island, Null, the soul), the three of them standing on the stub (`POS`), Null moved to 12-15 m (`NULL_ROOT`).
The 2/5 seam: `src/lookdev/movie_finale3_seam.py` (2/5's renderer with Steve getting up and the Noob moving to his
left), rendered by range over 2/5's preview run to `preview-movie_finale2_seam` (run 46413854221, 34.8-38.33 on 46284841075; sent 2026-11-30). 3/5 CI preview: `prep_dir=movie/finale3`, `new_look=src/lookdev/movie_finale3.py`, `parts=new`, `res=720`, `new_samples=20`, `movie_end=52.0`, `movie_id=movie_finale3` -> `preview-movie_finale3` (runs: v1 46416438893, v2 46462378539, v3 46501231653 full, **v4 46536616524** = ranges 0-5, 8-30.5, 35-36.5, 41.5-44 over v3). v4 passed the review gate (after FIX FIRST on v1-v3) and was sent to the creator 2026-12-01 with the reviewer's summary; awaiting notes. Open notes from the reviewer: 2/5's seam file ends in 0.5 s of digital silence (2/5's audio: the joined film must not have a hole there); the ledge (shot 12) shows the island blocks more than the abyss; the head's fade in shot 13 is quick; the shield forearm sits beside the forehead, not across it; Steve stands on grass at the stub's root in shot 1; the cells' heads a little darker since the lamps stopped mirroring.

**The creator's notes on v4 (2026-12-18, "a 360p is enough for now")** were worked in as v5-v7 (every note and its fix
in `story/movie/finale3_shots.md`). Re-staged to 2/5 v2's new ending (the Noob on Steve's right, on the grass; the
seam file is obsolete); watermark, captions and vignette off (assembly-only switch; 2/5 v2 keeps them: flagged to the
creator); chapter 49.3 s (`movie/finale3`). 360p runs, `movie_end=49.3`: v5 50414117342 (full), v5b 51201298259
(47.5-50.4 over v5), v6 51210109142 (full, the retime), v7 51233594226 (0-5, 8-10.5, 23.2-23.8, 33.6-42.6 over v6),
**v7b 51238238062** (23.2-24.4 over v7) -> `preview-movie_finale3_v7b`. The reviewer: FIX FIRST on v5b, v6 and v7,
**PASS on v7b**; sent to the creator 2026-12-23 (640x360 copy) with its summary. Still open for the creator: the
watermark/captions mismatch at the 2/5 join; 2/5 v2b's file ends in ~1 s of digital silence (2/5's chat must fix it
before the film is joined); full 360p re-renders for v5/v6 instead of shot reuse; footsteps' level, the line
deliveries, the 0.2 s flash silence.

**Sound additions (shared, added only).** Cues `lament` (felt piano, D minor, `chord_at`), `tension_rise`, `abyss`
(`src/music.py`); sfx `sonar`, `buried_chorus` (the cells' chorus cut into stuttered, muffled giggles), `overload`,
`detonation`, `breath`, `tinnitus` (`src/audio.py`); line options `eq` ([lo, hi, dB] bands) and `hall` (a per-line
reverb tail, numpy only: the CI prep has no scipy); episode keys `vacuums` (dead silence, voices too) and `loud`
(windows where `keep_under`'s cap is raised, so a blast can be louder than the dialogue); music `cue_kw` (a cue's own
options, refs resolved).

**Lessons.**
- The mist pass is never denoised: through glass (the soul's cells) it is salt and pepper, and every finish that
  hazes by mist printed it on the frame (the "fireflies" of the published tunnel were mostly this). Smooth the mist
  (`smooth_mist`, a 5x5 median) or skip the fog where depth means nothing (the tunnel).
- Null's back-glow is a flat card facing his front: from the side it is a white vertical line (the published blast
  wide's "pillar"). Turn it to the camera every frame.
- Lights were visible to the camera (Cycles' default ray visibility); hide them (`visible_camera = False`).
- The eye mirror only shows Null if the eye faces him: aim the head (`aim_eye`), and keep Patch out of the eye-line.
- head_nod: negative looks up (Steve's and the Noob's rigs alike).
- The creator's screen-direction notes ("the Noob to Steve's right", "Steve pulls him down with his left hand",
  "Null off-screen right") fix which side the Noob stands on: work them out in screen space before staging.
- The mist pass is 16-bit: `Image.open(...).convert("L")` clips it to white, so every finish that reads it through
  `convert("L")` (P7's `_finish_soul`) fogs the whole frame. Scale it to 8-bit first (`/257`).
- Depth of field at macro range (the eye dive) blurs the eye's mirror into mush, and it looks like a denoiser
  problem. Test a still with DOF off and one with the denoiser off before blaming either; turn DOF off once the eye
  fills the frame.
- Steve's rig: `arm_sl` is HIS right arm (screen-left when he faces the camera), `arm_sr` his left. Check in a
  still before staging a gesture the creator described by hand.
- Patch's screen faces his local -y: the yaw that turns it along a direction w is `atan2(w.x, -w.y)`.
- Flat lilac "cut-outs" in the canopy came from the haze, not the sky: `grade.haze` leaves depth > 0.995 unhazed,
  so pale hazed far leaves meet raw deep-violet sky in a hard step, and a mist pass that isn't blurred like the lens
  prints sharp edges over a soft background. Clamp the mist just under 0.995 (the haze runs into the sky) and blur it
  like the depth of field (MinFilter first on wides, so the figures don't halo).
- Steve's arm is too short to reach in front of his upright face (the face's front is farther from the shoulder
  than the arm is long). To shield his eyes he must duck into the forearm (head turned and nodded into it). In
  `pose.py` "out" lifts the arm sideways and "twist" swings it about the vertical; probe the bone positions before
  guessing from stills.
- Blinks: `both_open` 0.0, not 0.05 (0.05 shows a white slit).
- A shockwave read as a solid tube until it was additive (Transparent + Emission).
- Stills rendered out of time order leak state (`aim_eye` is cumulative): render them in order.
- A range re-render must cover everything the fix touches: the tear's glint lived 0.4 s past the range and popped
  back from the reused frames.
- The Noob's oval eyes: the bottom-lid keys (`both_bo/bm/bi`) make the V point and the flat bottom; zero them.
- The ending shot: a fixed camera on a falling head loses it (it falls 100 m+); track it, then hold and let it sink
  away into the fog, and fade the frame to the mist's own colour (`look["sink"]`).
- A wait loop on a CI run needs `timeout=7200000`; a full 52 s chapter at 20 samples takes ~2.5 h.


## FINALE 4/5: how it was made (2026-12-01, preview rendering)

**State.** Branch `claude/movie-finale4` (cut from `claude/movie-finale3`). FINALE 4/5 = parts 10-12 (the creator's
blueprint's diagnosis runs over the 32.6 s Short of P10-P12). The creator's blueprint of 2026-12-01 is saved word for
word in `story/movie/finale4_blueprint_2026-12-01.md`; every note and its fix, the seam and the 9 shots are in
`story/movie/finale4_shots.md`. Sound `movie/finale4` (52.4 s, -14.9 LUFS): one build, `episodes/movie_finale4.json`
(beats `s1`..`s9`, `s4_push`, `s6_catch`, `s7_smile`), the published takes in `movie/finale4_published`
(`tools/movie_finale4_voices.py`: P10's Noob take is the raw file `assets/clips/ep10/p10_noob_player.wav`, split at its
pause into `noob_remember` / `noob_player`; Steve's two lines and P12's line lifted and gated; "NOOB!" was a tape
slow-motion (`slowmo: 0.55`, np.interp) and is resampled back to full speed, `resample_poly(11, 20)`). No new line.
`tools/movie_finale4_local_sound.py` builds it; `tools/movie_finale4_join.py` makes the folder (trimmed to the
timeline, a gain + tanh soft limiter to -15 LUFS, ceiling 0.80, and a 5 s ramp from 3/5's closing level at the seam).
Sound preview `movie/finale4/finale4_sound_preview.m4a` sent after the review gate (PASS on v3). Renderer
`src/lookdev/movie_finale4.py` on 3/5's scene (`movie_finale3.build`) + the restored world (part 12's
`build_world` at z -1500). CI preview: `prep_dir=movie/finale4`, `new_look=src/lookdev/movie_finale4.py`, `parts=new`,
`res=720`, `new_samples=20`, `movie_end=52.4`, `movie_id=movie_finale4` -> `preview-movie_finale4` (v1: run
46629533771, review FIX FIRST with 12 must-fix items, sent with the summary; v2: run 46662252862, the 12 fixed - the
vignette eased off from ~34.5 s (the new optional timeline key `vignette_off` in `src/movie_assemble.py`), the near
terrain extended past the restore camera (the black line was its shadowed edge), the white-out a radial glow from the
cube, the leap shot from low in the chasm against the sky, Steve prone at the edge with his arm down, the cube waiting
ahead of the Noob's fall and drifting in at the catch, the fall on his back with lilac motes, the head flat matte
yellow, the opening mist matched to 3/5's last frame).

**Sound additions (shared, added only).** Cues `sacrifice` (felt piano, pulsing cellos `cello_pulse`, `strings`, a
choir into a held D major chord with a harmonic shimmer: `cellos_at`, `strings_at`, `swell_at`, `peak_at`) and
`restoration` (warm strings, piano, `chimes`, `fade_at`) in `src/music.py`; sfx `plank_push`, `air_rush`,
`crystal_pulse`, `harp_swell` and the ambience `morning` (breeze, leaves, distant birds) in `src/audio.py`, each with its
own random generator; ambience options `fade_out` and `duck` ([from, to, dB] windows).

**Lessons.**
- The island's "abyss" at the bridge is the CHASM between the egg's two halves: ~9.8 m wide (`island.chasm(-27)`:
  x -5.75..4.05, centre -0.85), the Noob's obby half across it at -x. The stub is ONE 1 m column of planks (x 3-4,
  `E.XE = 3`), the island's grass from x 4. A leap out at real speed crosses the chasm in ~1.5 s and puts him against
  the far cliff (the creator's "wall"): his outward motion glides to a stop over the chasm's centre while he keeps
  falling, the world in slow motion (0.22, 0.1 after the catch); the catch is at z -3.6, under the cliffs.
- The open void is past the egg's rim at -y (y < -38): shot 1's crane comes up the chasm's mouth from there. A camera
  at x < -6 near the bridge is inside the obby half's ground.
- The Noob's `head_turn`: positive turns him to his LEFT (-y when he faces -x); Steve is on his right. Eye `px` +
  is the face image's right (his left).
- Steve's holder origin is at his feet; prone = `Quaternion(z, yaw) @ Quaternion(x, +90)` (head toward his facing).
- The restored world's rising band: a Store Named Attribute (`restore_f`, the band's progress) on the faces and an
  emission rim on every material where 0.5 < f < 0.985, so no rising block side reads black.
- Shot 9's spot: ray-cast the terrain for open grass (no leaves within 2.5 m) before placing Steve.

**What 5/5 picks up.** 4/5 ends (52.4 s) on Steve alone in the restored world's sunlit cherry-blossom clearing
(`E.steve_spot`, world z -1500), having lowered the arm he shielded his eyes with, looking round; Patch beside his
shoulder, his eye dimmed; petals drifting; the music gone, a morning breeze and leaves. The Noob is gone. The
published P13 opens on Patch in the sky and Steve hanging below a cliff: 5/5 must open from Steve standing in the
clearing (Patch flies off to look, say), not from a hang.


### FINALE 4/5 v3: made with Gemini (2026-12-23, branch `claude/elegant-archimedes-wszq7r`)

**What changed.** S1-S8 (0-47.5 s) are staged again to the creator's 9-shot blueprint after Gemini watched the last version
next to Episode 0 v8 and FINALE 1/5 and the critique was checked frame by frame. The sound and the timing are the approved
ones; S9 (47.5-52.4 s), the seam with 5/5, is the earlier render, untouched.

- **One file per shot:** `src/lookdev/f4cards/s1..s8.py`, each with `stage(st, t, h)`, `camera(st, t, h)` and optional `CUTS`;
  the controls are in `f4cards/README.md`. The chapter renderer loads them, so a fix to one shot touches one file.
- **The bench** (`tools/dualforge/bench.py`): keeps the chapter loaded and answers a card with small stills and measures in
  seconds (overlaps, distances, where a head sits in the picture). `"sweep": [a, b]` finds a camera that flies through the set:
  run it on every shot before a render. It would have caught the black frames of the draft at 18.5 s.
- **Gemini** (`dualforge/README.md`): S1 is its card, S4's deep crouch its idea; its S5-S7 were weaker than ours.
- **Chosen against the blueprint, told to the creator:** S6 is a gentle drift and a cut, not a 120 degree orbit; the cube is held
  0.50 m from his chest, not 0.32 (it went through his arms).
- **Runs:** the draft 51433067643 (0-47.49 over 47076479261) -> `preview-movie_finale4_v3`; the fixes 51451364447
  (0-5.99, 16.5-23.99, 24.9-25.3, 27.0-27.35 over the draft) -> `preview-movie_finale4_v3b`.
- **Learnt:** look at a sheet of 8 frames a second around every fast moment, not 2: one falling streak crossed the lens for three
  frames at 25.1 s and nothing else showed it (`_motes` now fade before the lens).
- **v3c** 51459814871 (0-5.99, 17.45-35.99 over v3b) -> `preview-movie_finale4_v3c`; its review said FIX FIRST (nine points). **v3d**
  (6.0-36.49 over v3c) carries those fixes and Gemini's acting notes -> `preview-movie_finale4_v3d`.
- **Gemini on v3c** (`preview-dualforge-finale4_v3c_review`): taken: S2's acting (Steve's one face for 4 s, the Noob's still body:
  now a hand to his chest on "I am a Roblox player", and Steve understanding it), the hands on the cube, the 12.5 s cut. Not
  taken: "Steve hangs off a wall" in S9 (47.5-52.4 is the creator's continuity lock with 5/5).
- **Learnt from v3c's review:**
  - Dark specks on the skin in fog are not dirt and not only noise: the fog spoils the denoiser's colour guide. Close faces in fog
    (S6, S7) are denoised on the picture alone (`denoising_input_passes = "RGB"`), with 2.5 times the samples.
  - The Noob's head: even rings on the rounded caps (no lid on the crown), the face plate sunk at its edges and throwing no shadow
    (no crack down the side): `_smooth_heads`. Shut eyes go to 0, or a second dash shows under the lid.
  - A cut is `t >= CUTS[i]`, and the pose, the look, the smile and the light carry across it. No blink on a cut.
  - A fall reads when he crosses the picture against open depth from a still, level camera; following him makes him hang.
  - An object he catches goes round in front of his face (an arc), never straight from above his head to his chest.
- **v3f is the version sent to the creator (2026-12-24, review PASS).** v3d is run 51473831422; v3e 51488336758 and v3f 51490391880
  re-render 15.9-16.49 over it (the smile comes back before the 16.5 s cut) with a new mix -> `preview-movie_finale4_v3f`.
- **The bed:** `"bed": "flat"` (`flat_under` in `src/audio.py`), one steady level per exchange; without the ducking, a bed that
  stops at a cut is heard (24.0 s): two ambiences always crossfade, about 1.2 s.

## FINALE 5/5: how it was made (2026-12-02, preview rendering)

**v3 (2026-12-24): staged again from shot 1 on; see "v3: the new staging" in `story/movie/finale5_shots.md`.** Full render to
`preview-movie_finale5_v3`. The text below is v2's.

**State.** Branch `claude/movie-finale5` (cut from `claude/movie-finale4`). FINALE 5/5 = parts 13-14, the movie's last
chapter. The creator's blueprint of 2026-12-02 is saved word for word in `story/movie/finale5_blueprint_2026-12-02.md`;
every note and its fix, the seam and the 8 shots are in `story/movie/finale5_shots.md`. Sound `movie/finale5` (75.4 s:
62.0 s of picture, 1 s of black silence, the end credits to 75.4; -15.0 LUFS): one build, `episodes/movie_finale5.json`
(beats `s1`..`s8`, `s2_catch`, `s3_land`, `s5_hug`, `s8_flip`, `credits`), the published takes in
`movie/finale5_published` (`tools/movie_finale5_voices.py`: P14's seven Noob/Steve/Patch lines are the raw takes in
`assets/clips/ep10/p14_*.wav` at the lifted level; Patch's P13 line and Null's line lifted and gated - P13's decoded
mix trimmed 14 samples first; Null's take split at its pauses into `null_fix` / `null_back` / `null_finish`). No new
line. `tools/movie_finale5_local_sound.py` builds it, `tools/movie_finale5_join.py` makes the folder (no REALITY
meter: back to normal; `vignette_off` over shots 1-6). Sound preview `movie/finale5/finale5_sound_preview.m4a` sent
(review: FIX FIRST on v1 - the void transition's hole and Patch's dry line - both fixed before sending).

Renderer `src/lookdev/movie_finale5.py` on 4/5's scene (`movie_finale4.build`), the island now in the morning sun and
the restored world UNDER it (turned 180 deg, origin at `WORLD5`, 44 m down) so its cherry grove is under the chasm
(the Noob's fall line x -0.85, y -27.9) and its open clearing is out past the rim at (-27.85, -45.9, -44). Patch's arms
are part 13's rig (`ep10_p13_patch._arms`, `chain`, `ik`). The credits frames are drawn (PIL), not rendered. 4/5's new
last shot (the creator's continuity lock) is `src/lookdev/movie_finale5_seam.py`: 5/5's scene and clock run from
-4.9 to 0 (4/5's 47.5-52.4).

**Shared additions (added only).** `src/music.py`: `brass`, `timpani`, `cymbal_swell`, `guitar` (Karplus-Strong),
cues `rescue` (`dive_at`, `catch_at`, `land_at`) and `meadow_warm` (`fade_at`, `cello_end`, `start_at`).
`src/audio.py`: sfx `thruster`, `puff`, `horror_slam`, `void_static`; ambience option `lp_sweep` ([from, to, Hz]);
episode key `unduck` (windows where a reverb tail must not hold a hit under it; `keep_under(free=...)`).
`src/lookdev/patch.py`: screen key `visor` (default 0: unchanged), the eye as one solid glowing bar.

**Lessons.**
- `scene.ray_cast` hits hidden objects (4/5's abyss fog volume, the duck itself): a ground probe must skip everything
  but the terrain/leaves/logs (`prepare`'s `ground`).
- The chasm's mouth (-y) is crowded: the Noob's obby builds reach out past the egg's rim on the -x side (the creator's
  "lime-yellow slab"), the island's rim on the +x side. A camera following them out of the chasm must stay above/behind
  the stub until they are clear (3A until 11.6), then take them from beyond the rim.
- A persistent bpy process that builds the scene once and renders still requests (reloading the renderer module)
  cuts a still round from ~6 min to ~1-3 min (`/tmp` script `serve.py` in the session; easy to recreate).
- The Noob's rig has no elbows: the blueprint's "elbows bent 70 deg" is arms angled in from the shoulder.
- Null's face drawing is the head material's own front-projected image (`null_smile`): redrawing its pixels per
  frame (`image.pixels` + `update()`) animates his mouth with no decal and no Z-fighting.
- Cycles' motion blur samples the frame's neighbours: at a cut the first frame blends in the previous shot (a one-frame
  flash). `render_frames`' handler clamps the shutter's subframes to the frame's own shot (`cut_key`).
- Carrying someone by the back of the collar only reads side-on: from the front the claw sits behind the head and reads
  as on it. The Noob is carried with his back to Patch (yaw +90 from Patch's heading, `noob_turn`) and swivels round
  only for the landing. The catch is planned in his FALLING pose (the claw meets his collar where it is: no pop),
  Patch under his back (`CATCH_OFF`), settling into the carry over 0.6 s.
- `rbx_obby_*` are the obby's obstacle parts (the lime slab); `rbx_tile_*`/`rbx_under_*` are the island's floor and
  underside (keep them). 5/5 hides the obby parts.

**Runs.** v1 preview 46952455231 (720p, 20 samples; reviewer FIX FIRST: grips read on the heads, the stiff hang, the
landing, the duck, the hill's light, the void's black cut, a click, Null's smile 10 frames; sent to the creator with the
summary). v2 46993620082: 0-47.1 and 61.3-62.0 re-rendered over v1 with every fix (commit "FINALE 5/5 v2"). Next: the
review of v2, then the seam run (`prep_dir=movie/finale4`, `new_look=src/lookdev/movie_finale5_seam.py`,
`reuse_run_id=46662252862`, `new_range=47.5-52.4`, `movie_end=52.4`, `movie_id=movie_finale4_seam`).
v3 51493202151 (all of it again, 16 samples, on `claude/elegant-archimedes-wszq7r`; reviewer FIX FIRST, 13 items), v3b
51516693041 (0-3.05, 9.0-49.3, 61.4-62.1; FIX FIRST, 8 items), v3c 51536224029 (9.8-18.8, 20.5-22.12, 24.96-46.0 over
v3b; FIX FIRST, 4 items), v3d 51554139758 (10.6-12.9, 28.0-29.4, 32.96-44.7; FIX FIRST, 1 item), **v3e 51562571602**
(10.55-12.95 over v3d; **reviewer PASS**, sent to the creator 2026-12-24, waiting for their approval; branch
`preview-movie_finale5_v3e`). The lessons of each round: `story/movie/finale5_shots.md`.

## 2026-12-24: FINALE 4/5 (v3f) and 5/5 (v3e) REJECTED by the creator

Both are to be done again; the reviewer's PASS on them no longer counts. Read the verdict at the end of
`story/creator_notes.md`, then the new beats in `story/movie/finale45_redo.md`.
