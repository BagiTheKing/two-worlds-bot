# What the creator asked for and insisted on

Everything the creator has asked for, corrected or insisted on since the
first proof of concept (October 17) through the finale (November 13),
collected from the whole working conversation. **Every session reads this
before working, and follows it.** When a note here and a draft disagree,
the note wins. Add to it whenever the creator gives a new standing note.

## The standard

- **"We need to win."** The goal is a channel that grows (1M views on an
  episode was the stated ambition). Every video has to be better than the
  last; a series gets better as it nears its end, never worse.
- **Quality over speed, always.** "Take your time", "take all the time and
  credit you need", "no shortcuts", "each part should take its time", "put
  the effort of a whole episode into a 5-second part". Never rush a scene to
  save renders.
- **The bar is Benly Animations** (the animated Minecraft movie trailer and
  "Steve tries to SPEEDRUN", studied frame by frame; see the playbook,
  section 2c). Compare our frames with theirs honestly; don't call it close
  when it isn't.
- **A stranger must understand everything.** "Someone who knows nothing
  should understand what's happening."
- **Honest work:** the scenes are real 3D, built and animated; the voices are
  AI and we say so. Never claim "no AI" for anything that used it.

## The textbook: our mistakes, never to repeat (2026-12-06)

The creator: "your errors and i need you to update the textbook so when im
fixing the rest of the movie i won't repeat them each time." Each entry is a
fault that reached the creator (or the reviewer) in a movie chapter, what
caused it, and the rule that prevents it. **Before building any shot, read
the rules for what it contains (a run, a stop, a fall, a portal, music under
a line, a fix to one shot); before sending, check each one.** Add to it every
time a fault gets through.

**Movement**
1. **Arms flapping on a run (Ep0 v7, 21.0-22.0).** The Noob's run swung his
   arms ±75° forward/back. Seen from the front (the camera behind Steve, him
   running at us) a big forward swing foreshortens into arms snapping in and
   out sideways. Rule: a sprint swings forward/back only, about ±35°, no
   sideways flare (`out` near 0); a held prop stays low and forward; judge a
   cycle **from the shot's own camera**, frame by frame, not from the side.
2. **Stops that snap (Ep0 v7, 22.25).** The skid lasted 0.3 s, then he was
   bolt upright; the dust popped after he stopped. Rule: every stop is
   brake (heels forward, spine back ~15°, arms back for balance), a slide
   that eases out (quadratic), the effect (dust, sparks) **during** the
   slide, then a settle upright with a small knee recoil. ~10 frames. Never
   switch from one pose to another in a frame.
3. **Dead holds while talking (Ep0 v7, E2).** He held one pose for 2.5 s;
   only the mouth moved. Rule: a character speaking a line moves with it (a
   bounce, the head rocking, a gesture on each stressed word), then settles.
4. **Stiff falls (Ep0 v7, 53.25-53.75).** A rigid vertical "elevator" drop
   with the arms frozen in a V. Rule: a fall is a gravity arc (ease-in on Z),
   the body tumbling, arms windmilling, legs kicking.
5. **Faces to the lens.** A camera moved to fix one thing turned the Noob's
   back to us again (Ep0 v7 shot C, twice; the portal drop). Rule: after
   **any** camera or path change, check every frame of the shot for faces;
   a falling or leaping character shows the chest and face (three-quarter).

**Continuity**
6. **A 180° flip across a cut (Ep0 v7, 54.0).** He fell with his back to
   the camera, then landed facing it in the next shot. Rule: a character's
   facing, side and pose carry across every cut; plan both shots' cameras
   so the same orientation reads in both.
7. **A fix that moved a shot the creator loved (Ep0 v7, the 0:49 toast).**
   Moving the fall clear of the wall used a function shared by two shots, so
   the approved shot moved too. Rule: scope every change to the shot it is
   for; compare **every** shot outside the fix with the previous version
   frame by frame (`review_part.py --previous`, with only the fixed seconds
   marked as changed: never mark a whole range to make a check pass).
8. **The cause of a fault, not the symptom.** v6's wall check measured the
   mesh in the rig's own space and never moved anything; we "fixed" the
   wall twice before finding it. Rule: when a fix doesn't show in the
   picture, probe the numbers (ray casts, world positions) before tuning.

**Scale and props**
9. **Never scale a character to fit a prop (Ep0 v7 portal).** The portal was
   too small for the Noob, and he left it tilted 60° to the lens, so he read
   as a toy (40% size) growing to 100% in the air. Rule: size the prop for
   the character (a portal a full-size character fits through); a character
   is always at full scale; beware foreshortening (a body tilted toward or
   away from the lens reads as shrunk); characters come through a portal by
   passing through its surface, not by appearing in front of it.
10. **Props that vanish in a frame (Ep0 v7, 53.0-53.25).** Rule: a prop
    leaves over ~10 frames with anticipation (1.0 -> 1.1 over 2 frames,
    then -> 0 over 8, easing in) and a burst (embers, sparks) as it goes;
    things that appear do the reverse. Check every appear/vanish frame by
    frame.
11. **Contact that isn't contact (the hang grip).** A hand placed by a rig's
    axis point sat 30 cm off the arm's visible end. Rule: place contact by
    the visible mesh (its bounding box), then check it from the lens.
12. **A gap that reads as a floor (Ep0 v7, shot C).** Other tiles at the
    same height behind and beside him made the leap read as a hop. Rule:
    for a gap, a fall or a height, look at what the lens actually sees
    under and behind the character; clear it or move the camera until open
    air shows.
13. **"Translucent" that was solid (the shockwave).** Rule: an effect asked
    to be see-through must show the background through it at its brightest
    frame; check it at full size.

**Sound**
14. **Music that cuts off cold under a line (Ep0 v7, 40.5).** A swell
    peaked and stopped as Null began to speak; the drone under him was all
    sub-bass and was masked, so the floor fell out until the shockwave.
    Rule: a riser crossfades (~1 s) into a sustained bed that starts
    **before** the line and holds steady under it; the bed carries mid-low
    content, not only sub (phones don't play sub), carved (-3 dB at
    180-600 Hz) so the voice cuts through, never ducked word by word; check
    the bed is continuous under every line on a spectrogram.
15. **Sound and picture on one clock.** When a picture event moves (the
    portal's collapse, a skid), move its sound with it.

**Checking**
16. **The creator watches every 0.25 s; we must check every frame.** Every
    fault above was visible at 4 frames a second. Rule: step through every
    action (runs, stops, leaps, falls, appear/vanish, cuts) at full frame
    rate from the shot's own camera before sending, and write down what each
    limb does; "it looks fine in the contact sheet" is not a check.

**Added after the v8 preview (2026-12-06, round 2: two faults sent as "fixed" that weren't)**
17. **Vibration in a held pose (Ep0 hang, 26-37: "glitching and vibrating
    weirdly, not a normal movement caused by the wind").** Three causes:
    a 7.3 Hz "tremble" (anything faster than ~3 Hz aliases at 24 fps into a
    frame-to-frame shake, and whoever hangs from that hand shakes too); a
    collision fix that pushed bodies out of a wall in 3-degree steps (the
    step count flips between frames as they swing: the bodies pop); a leg
    kick with a hard corner solved through the knee each frame. Rule: every
    idle, sway or tremble is slow (under ~1.5 Hz) and smooth; corrections
    are solved continuously, never in steps; measure a hold's frame-to-frame
    jerk (track a body part over 8-12 consecutive frames) before sending.
    Two more found in review (r3): a correction solved per frame still
    jumps when what it measures changes shape (the swinging legs): measure
    it over the whole shot once and smooth it in time; and a pose value
    switched on mid-shot (a head turn set from 0) snaps away from the base
    pose's own value (Steve's head at 28.54): start every animated value
    from what the base pose already gives.
18. **A character's music enters once (Ep0, Null, 35-41: "the soundtrack
    of null comes two times before and after he appeared").** A sting at the
    darkening, near-silence as he appeared (a swell that was all sub-bass,
    inaudible on a phone), then a second entrance (a braam and a drone).
    Rule: one cue that starts once and builds without a break into the
    line; check the level above 150 Hz (what a phone plays) every 0.25 s
    across the whole entrance; no stretch may fall back to the ambience.
19. **When a note's words don't match what we can find, ask.** The
    creator's notes for v8 placed the shaking at 21.0-22.25 (the run); the
    shaking the creator meant was the hang. We fixed the run and called the
    shaking fixed. Rule: if the described fault isn't visible where the note
    puts it, or a note could mean two things, show what we see and ask
    (one short question with options) before building.

**Added after the v8 r4 preview (2026-12-09)**
20. **A lifted take carries the old mix under it (Ep0, 36.4-38.3: "the music
    ... changed, like cut with some weird transition ... not the same one",
    "exactly after Steve finished his sentence").** "What... is that?" was
    lifted from the published Short's mix with that mix's sub still in it (a
    36-38 Hz rumble, as loud as our drone, loudest in the pause between the
    words). It played only while the take played: when he finished, a layer
    of "music" stopped. Our music stem alone was steady, so the stem check
    passed; the fault was in the voice. Rule: high-pass every lifted take
    under the voice (70 Hz, steep) and check the full mix, not only the
    music stem: measure below 70 Hz every 0.1 s across each line over the
    music; it must not move when a line starts or ends.
21. **A fall starts where the body stands, from rest, under gravity (Ep0,
    26.6-27.2: "Steve turned in his place before falling ... What was that
    turnabout? The physics needs to be corrected").** The fall's first frame
    jumped Steve off his spot (a different placement code took over), then
    blended him toward the hang while a collision fix and a hand-to-ledge
    pull fought: he tumbled, rose, turned over. The Noob stood on air for
    0.1 s after his planks went. Rule: a fall begins from the exact pose and
    place of the frame before it (no new placement), accelerates from rest,
    drifts only toward where it lands, turns only as much as the landing
    needs; every body falls when what holds it goes. Step through the first
    and last frames of every hand-over (stand -> fall -> grab) at full rate.

## How we work together

- **Don't waste renders (2026-11-23):** "Please don't render the whole episode
  and waste my credits ... You just need to fix specific parts." Fix by editing
  what exists (cut, splice, reassemble earlier frames or the published mp4s);
  re-render only the frames a fix needs, never a whole chapter.

- **Part by part.** Agree the beats in words, then sound, then stills, then
  a preview, then notes, then the full render. Don't move on until the
  creator approves the part.
- **Send the sound preview first**, before any frame render.
- **Don't ask for approval of the steps; deliver the preview** (November 15):
  "I can't keep approving theories you need to try the best and give me the
  preview so I can validate the final product my approval will not change
  anything to the best it may even make it worse so don't ask for my approval
  from now on." Sound previews, stills and shot choices are our call: build
  them, put them through the review gate, decide the open choices ourselves
  (say what was chosen and why), and carry straight on to the moving preview.
  The creator validates the preview and the final render. The review gate
  still applies to everything.
- **Ask when unsure.** The creator says "ask me if you need more input"; a
  question costs less than a wrong render.
- **Give your own opinion; don't just agree.** If you disagree, say so and
  say why. When you propose a better version of a line or a shot, offer it,
  but the creator's version is the default.
- **Fix only what was pointed at.** Never change parts that were already
  good while fixing others ("why are the good parts changing and not only
  the bad parts where I point?"). If a redo makes things worse, restore the
  previous version and fix just the named things.
- **Keep earlier versions so they can come back.** The creator often prefers
  an earlier take: Episode 0's first ending, part 5's first glitchy deja vu,
  the first "I am running" with the echo, the "very first" whisper. Never
  throw a version away.
- **Don't re-render what already exists.** Reuse earlier frames and runs;
  re-render only the part that changed.
- **Give honest ETAs**, and send previews as soon as they are ready.
- **Focus and care.** Check your own work before sending ("this is not a
  normal mistake, it looks done on purpose"): frame each moment, watch every
  cut, listen to every line.
- **Model choice:** the creator lost faith in Fable after its first finale
  attempt ("a disaster": cut scenes, poor motion, the entrance not as
  described). Don't hand the creator's scenes to another model without
  asking.

## Notes from the Episode 2 v5 previews (2026-11-25)

- **Show the creator the videos.** The review gate is not a substitute for the creator's eye: the four
  previews it failed held many more faults than it listed. Send each preview render with the reviewer's
  summary, even when it fails; never hide a video behind a verdict.
- **Screen geography:** keep the 180-degree line across a cut (a character running right to left keeps
  running right to left); the viewer must always know where the portal, the button and the characters
  are; nothing pops in and out of frame.
- **Weight and life in every body:** heads tilt on stressed words, blinks before head turns, chests breathe,
  weight shifts when reaching; feet planted when walking (no sliding); no stiff A-poses.
- **Impacts land:** anticipation, a 1-2 frame hit-stop, camera shake.
- **Sound:** distinct grounded foley (steps on grass, groans, clinks, shattering, wing beats), never a
  continuous distorted synth buzz; music matches the stakes (no bouncy track while fleeing, no upbeat track
  under a serious line); music drops out for comic pauses; voices sit in the space (outdoor air), shouted
  lines sound shouted.
- **Clarity:** one event at a time on screen (stagger by 0.5 s); what kills a character must read on first
  watch; materials match the world (textured, matte; no plastic props, no glossy heads).

## Story

- Open with a **big mysterious event** that shocks; build a series that
  makes people come back and rewatch.
- **Every episode picks up where the last one left off**, and the link is
  visible (Ep7 to Ep8: "how did they move from the void to here?").
- **Explain, but as questions, not confirmations.** Raise the theories, never
  confirm or deny a viewer's theory.
- **The canon** (`story/bible.md`): Null is made of the Noob's old respawned
  bodies; he follows the Noob, his "creator"; all Null wanted was to fix the
  world; Patch remembers; Steve built the trap and lived it 412 times.
- **Lines the creator wrote are used as written** (adjusted only on the
  creator's say-so): "Noob... that's you!! Every time you respawned.", "I
  never came back for you guys. Sorry.", "Steve, remember... I am a Roblox
  player.", "DON'T— We can find another way!", "Now I can bring everything
  back to normal.", "I will not allow this.", "We did it, guys.", "What do
  you think happens to anyone in the void?", "I'VE SEEN ENOUGH. HE'S
  LITERALLY COMING TO DELETE US." (the punchline), "STEVE, WAKE UP! THE
  BRIDGE IS...".
- **Lines must be short and simple** ("Playing the archive. Please keep your
  arms inside the timeline." was too long), and say what they mean ("I want
  to see the other side. Your side.").
- **No new idea in the last seconds**, one premise per episode, and the
  jokes stay in when cutting: cut only what earlier episodes already said,
  keep the explanations a stranger needs.
- **The movie** (long form, landscape, all in the new look) is **a remake of
  what already exists**: same story, same lines, same soundtracks, the same
  voices; the picture is redone. (Since November 15, scenes and even lines
  may be added where the story needs them to make sense: see "One movie"
  below.) The first and last
  episodes are already "one core, two perspectives". Don't ask the creator
  questions the files already answer; see `story/movie_handoff.md`.
- **The movie, episode by episode** (November 13): "at the end one movie with
  all parts, so synchronization and homogenisation is required, but to stay
  consistent we will do ep by ep so I can confirm the quality and the
  delivery." Each episode is approved on its own, and every episode is
  built so the chapters match: the same places, light, grade, captions and
  loudness.
- **Episode 1 skips its repeat in the movie** (November 13): its
  "PREVIOUSLY..." flash and the replay of the forest and "Whoa. Where am
  I?" go, because Episode 0 has just shown them. Episode 1 picks up right
  after "Where am I?": the Noob looks round and walks to the tree (published
  6.94 s; decided under "do what best", November 14), then "Okay. A tree.
  One punch."
- **No time limit in the movie** (November 14): "For ep2 it is too fast, we
  are going to make a long video so no restrictions on time we can make it as
  long as we want as long as the quality is good and the story make sense."
  It applies to every episode from Episode 1 on; Episode 0 keeps the Short's
  timing as built. **Same lines, more room:** the same words and voice takes,
  no new dialogue; longer actions, pauses and reactions between the lines,
  with the music and effects re-laid to fit. So these episodes get a new
  sound preview before any frame.
- **One movie: every chapter picks up where the last one ends** (November 15):
  "These series of episodes are going to be linked to each other to form one
  full movie. So the end of the episode 0 should make sense to the start of
  episode 1." A chapter opens on the previous chapter's last moment: the same
  place, the characters where they were, doing what they were doing, with
  the same expressions and light, and the camera continuing (or a cut that
  clearly follows on). No jump in energy or mood at a join, and no silence
  or fade between chapters (the join pass crossfades the sound). Checked
  every time: `tools/review_part.py ... --join <previous chapter.mp4>`
  (join.jpg) and the reviewer.
- **Nobody comes from nowhere** (November 15): "Steve comes out of nowhere,
  which doesn't make so much sense. Steve should come from a place where I
  can see that he's coming from." Every character who enters a scene is
  seen arriving from a place the viewer already knows (seen before, in the
  background, walking in). The same goes for creatures and objects. Before
  a character's first shot in a chapter, ask: where were they in the last
  shot we saw them, and did we see them come here?
- **Add scenes, even lines, to make sense** (November 15): "we have no
  limitation on time ... you're allowed to add scenes to make sense, and I'm
  going to allow this, which is make even lines if you need this." The extra
  time exists so the story makes sense, not to roll the Short over as it was.
  New lines are short and in the characters' voices (from the same voice
  setup); say what was added when the piece is sent.
- **Fixes keep what is already good** (November 15): "the quality was good
  enough. So if we are redoing episode 1, we are conserving the quality and
  most of the scenes ... but to fix the episode." A fix changes what doesn't
  make sense and keeps the rest as approved (the same look, shots and
  animation), re-rendering only what changed.
- **The REALITY meter in the movie** (approved November 13, version 6,
  `src/movie_hud.py`): it is hidden while the number isn't moving ("if the
  bar isn't moving hide it with the number, and when it appears it should
  make a scene"). It glitches in before each wave of drops and pops 1.3x on
  each drop ("it grew too much" at 2x). The number drains, the bar's lost
  cells break off as pixels, and the edges pulse red. It tears away after
  the wave. The same meter in every episode.

## Voices and sound

- **Voices must not sound robotic.** The Gemini voices (the chosen pair) are
  the characters' voices now; keep them.
- **Every word is heard, whole.** No clipped lines ("NOOB R RUN", "I A AM
  RUNNING"), no wrong words ("Vincent" instead of Steve), nothing that sounds
  like something else ("that was my plan" heard as "how was my plan").
- **No stereo glitch ("tchch") at the end of lines.** The creator has
  flagged it in nearly every episode; check every line end.
- **Acting notes are never read aloud**: a scream is a scream, not the words
  "screaming in terror".
- **Delivery fits the moment:** Steve is calm and dry; "Oh... My... God..."
  is real shock; a realisation is a whisper, but whispers that sounded
  "like Venom" were rejected: when a whisper fails, use Steve's normal voice.
- **Timing makes the joke:** instant interruptions ("It's beautifu-" /
  "Don't."), a real pause where one is asked for (between the Noob's echo
  and Steve's line).
- **Music is under the voices**, never over them; it starts with the picture
  (no deaf opening), it changes for Null (his theme), and it carries the big
  moments.
- **Every action has a sound** (footsteps to the tree, the throw, the
  impacts). A heartbeat is a heartbeat, not a knock on a table, separated
  "bom bom" for each POV, in silence.
- **Reuse the original audio** when a moment returns (Episode 0's "Noob,
  RUN!").
- **The mix (the movie's Episode 0 notes, 2026-12-04: "the pain in your
  ears"):**
  - **No sidechain ducking, ever:** the music never dips word by word. One
    flat, steady gain structure: the dialogue on top (a gentle 2:1
    compressor only), the music bed about 11 dB under it, and one slow
    manual ramp (0.8–1.2 s) when a scene goes from talk to pure action.
  - **An ambience floor under every shot** (room tone or breeze, about
    22 dB under the dialogue): a cut never snaps into sterile digital
    silence.
  - **One musical spine per chapter, in one key:** cues that belong
    together, not a new disconnected track per scene. No rattling clicks,
    bouncy pops or harsh static; no loud white-noise hiss beds.
  - A chase drops once under its dialogue, and the music stops cleanly
    on a downbeat for the gag.
  - The chapters are mastered to -15 LUFS: the creator's dB figures are
    kept as the spacing between the stems (see
    `story/movie/ep00_v7_plan.md`).

## Picture and animation

- **Never graphically lazy** (November 15): "The episodes should not be
  graphically lazy. The hard work should focus on that. The animation for
  the zombies, the dragons, and so on should all be perfect, dynamic, and
  very well made, and very well thought." Every creature and character
  moves with weight and life: anticipation before an action, overlap and
  follow-through after it, secondary motion (heads, arms, bodies swaying),
  no stiff or mechanical cycles, no dead holds. This is where the effort
  goes.

- **Movement is human.** Turns go head, then shoulders, then hips, with a
  step and the arms following; never a snap ("turned suddenly"). Slow motion
  is truly slow. Characters frozen in fear move slowly, as if afraid of a
  false move.
- **The camera shakes, not the characters**: shaking, zooming, focus pulls,
  blur, like a real camera.
- **Mouths move as if really talking**; faces act (eyes, brows, mouth).
- **Faces:** Steve's brows are never joined (he must be likeable); anger
  brings them together and down. Null's smile must not look provocative or
  off. Sad and crying faces must be readable: in the middle of the frame and
  lit. Make important details obvious (a shinier tear).
- **Nothing is glued, clipped or inside anything:** no face plate that looks
  stuck on, no prop touching a character by accident, no body inside a wall
  or the ground (the Noob hanging inside the wall in part 6 was missed once;
  never again). Characters carried together stay apart.
- **Nothing appears from nowhere.** A prop arrives on screen before it's
  used (the duck); a new ability transforms into being, piece by piece (the
  "mechanic, Gundam-style" robot arms); objects come from where they
  logically are (the cell falls from where Null exploded, from far away,
  toward the Noob, without stopping in mid-air).
- **Sizes make sense:** a cell the Noob grabs fits in one hand.
- **Falls are short and read as falling**, not standing in the sky.
- **Framing:** the action is centred and the distances are consistent;
  everyone who matters in a moment is in frame; the camera follows a moving
  thing with space around it (not glued to it); it never loses the
  characters or ends up in the grass. No backs to the camera.
- **Brightness as bright as the original**, even with Null on screen.
- **Spectacle with feeling:** big moments must give goosebumps (Null's
  entrance: the small portal ripped open by his hands, his head first, "HI!"
  in a shaking camera); transitions are smooth and continuous (the dive
  through the Noob's eye like a flying bee, and the way back out).
- **No visual faults:** no white square, no lag, no frozen last frame, no
  black screen between parts.

## Editing

- **Clean cuts**: no rough joins, no stray sound at a cut, no pause after an
  action (cut right as the turn ends).
- **A recap is labelled** ("Previously..." at the top) and only shows what
  is needed (Null and the screams).
- **Joined parts play straight through**, in order, each Short a new start.
- **Text on screen stays light.** The creator noticed viewers leaving when
  too much text appeared at once (moving captions plus a tutorial card); no
  votes.

## Publishing and the channel

- **Titles:** Episodes 1-8 used "<hook> | Minecraft x Roblox Animation | Two
  Worlds, One Glitch · Ep. N" (up to 100 characters); from Episode 9 the
  hook leads ("Steve & Noob Got UPGRADED Before the Finale"); the finale
  Shorts carry "(FINALE n/5)". The title's promise is in frame 1.
- **Thumbnails:** the series image with the episode number (for the finale,
  "FINALE n/5" in the image's own neon lettering, chosen over the rendered
  one). Game names in plain lettering, never imitating the official logos;
  "FAN ANIMATION" on it.
- **Watermark** @GLITCHBOUND2469 on every video.
- **Uploads** in 4K; US afternoon timing.
- **Community:** credit viewers whose ideas are used (@youssefakram7493:
  BTools, the theory card); reply to theories without confirming; replies
  show a confident personality, kind but sharp with trolls.
- **Credits:** the Steve rig credit (EpicPiggy_1401356, BlendSwap, CC-BY)
  stays in descriptions as the licence requires, even though the model was
  heavily reworked (the creator questioned it on November 8).
- **Dubs** (Episode 0): Indonesian, Spanish, Portuguese, French, Arabic (the
  Spacetoon style with Charon, with full tashkeel so words read right, the
  Noob named نوب).

## The creator's verdict on FINALE 4/5 (v3f) and 5/5 (v3e), 2026-12-24: redo both

Word for word:

> I can see an enormous amount of problems, honestly, and I didn't enjoy watching this. The animation is simply flawed,
> and mediocre. Not on a level of an actual animated series. First of all, the block is something that comes from null,
> which means it should be something that comes flying and noob will gasp it. So the block coming flying from there and
> I'm talking about a real mechanics. And not something like floating without gravity. When Noob says his line, he jumps
> to catch that flying block, and then he hold it in a way that it should be inserted inside of him, and the light should
> be coming out of Noob to restore the world after that Null destroyed it. Now on the part 5, Noob is actually falling to
> the void, the same way Null went, and not falling on the grass. If he's falling on the grass, that would be stupid to
> save him. There will be no need because he can restore and respawn. So Patch should catch him from falling to the void.
> Also, the way Null look at the end is not scary at the same way he look at the beginning of the finale. So it's not
> great overall. The whole thing needs a lot of correction, needs to be done again. The animation is not as good as the
> first part of the finale. It lacks almost everything. What I suggest is building a prompt for each one of these parts
> that I said and giving them to Gemini to generate video AI made for each one of them. Then send them so we can review
> these parts and maybe redo the build in Blender as an inspiration. Overall, I'm not enjoying the whole thing. Just look
> at the way Noob is falling can gives you an idea. The whole scene is not dramatic, it's just bad. And that's my honest
> assessment. The whole movie will never succeed at this rate.

What it means for every session:
- **A review PASS only means "no visible faults".** It is not "exciting to watch". Judge drama, stakes, weight and
  energy against Finale 1/5 first; faults second.
- **Stakes must be true in the world's rules:** falling on grass is nothing (he respawns); falling into the void is the end.
- **Weight:** things fly on real arcs, spin, hit, and push whoever catches them. Nothing floats up gently.
- **Null is always the Null of 1/5:** warped checkerboard, shedding blocks, a torn grin, towering over the lens.
- These notes replace the older blueprints of 4/5 and 5/5 wherever they disagree.
- The way of working: Gemini makes a video of each beat, the creator reviews them, then Blender is rebuilt from the
  ones they like.

### On the first AI clip, the jump (2026-12-24), word for word

> but seriously we can make better, the POV should be from the block coming toward noob and steve and then this scene, the
> camera movement and the drama of it should make the whole thing more alive

- So: first the block's own view, flying at them until the Noob jumps at the lens; then the jump from outside.
- For every shot of the finale: the camera is alive (inside the action, carried and knocked by it), never a side view that only follows.

### On the quality of the AI clips (2026-12-24), word for word

> it is good that we are optimizing the credits but the results we are getting are not as good as i want they are at the level
> of what we have today so maybe we should use a better model of gemini? I am afraid that all this work will get us nowhere and
> we will basically have no better quality of animation

- Quality before saving credits. Use the best model for shots that matter, and prove a gain on ONE shot before making the rest.
- Every clip starts from a real frame of the film, so the characters and the look are the film's own.

### The creator's own clip of the jump (2026-12-24)

> "i used the normal chat that allows 3 videos a day, maybe too much details and ristuctions ruins the generated video, but it doesn't matter, you can compare the two and decide, all i need is for us to inspire so the blender comes with the ups and enhance the downs and the cinema we get at the end becomes perfect"

- Short, plain prompts for the AI clips: the long, strict ones came out worse. The AI clip is the **inspiration**; the film's picture is Blender's.
- Take each clip's ups, fix its downs. Compare the clips, decide, build; don't ask which.

> "that explosion when he holds the bloc is not necessary at all , for me it is confusing he just needs to hold it"

- The catch is simple and clear: he reaches out, takes the block, holds it. No burst, ring, flash or lightning at the catch, and it doesn't slip away.

### The leap again, with the creator's own Short as the reference (2026-12-24)

> "a lot of it is a amazing but still wrong from what i want it, here is a short i made for the episode, the POV of the block id always in a 3rd person view so we see the block flying and it is not to hit Noob, Null was dispatched and become pieces that were flying everywhere that is the context so the block suposed to be that way, the plot is different that why i'm not hating the new look but still not what i want"

- **The block's POV is always third person:** the camera follows behind the block and we SEE it flying. Never through its eyes.
- **The block never hits the Noob** and isn't thrown at anyone: Null was blown to pieces, the pieces fly everywhere, and this block is one of them.
- **The plot is the Short's, in its order:** the block flies over the obby among Null's other pieces, the Noob and Steve small on the ledge; the
  Noob: "Steve, remember... I am a Roblox player."; Steve: "DON'T- We can find another way!"; he leaps out over the void and takes it; "NOOB!"; he falls away holding it.
- **Keep the new look** (set, sky, storm well, dock breaking, the catch, the fall): only the plot was wrong.
- Lesson: before inventing a beat, check it against the published Short's plot. New staging is welcome, a new plot is not.

### The leap v7: APPROVED (2026-12-24)

> "THAT WAS PERFECT THAT WHAT I WAS LOOKING FOR!!!!!!!!"

- This is the standard for the rest of the finale, and for the movie: the Short's plot, a camera that lives inside the action, real arcs and weight,
  clear faces, one thing to look at in every shot, a simple catch. Don't change the approved scene except for its join and the small points in `story/movie/finale45_redo.md`.

### Watermark and captions, the whole movie (2026-12-24)

> "Keep watermark only"

- Every movie chapter (Episodes 0-8 and the finale): the watermark stays, no spoken-line captions on screen. `src/movie_assemble.py` now does this by default. The Shorts keep theirs.

### How the two AIs work together, and the tool (2026-12-24)

> "what is the point of the new tool then? ... i need the tool to understand what i am talking about, an easy way to point to the wrong part and do it with AI then enhance it in blender"

> "I was hoping for a way to let gemini Neon on the Highest thinking level participate as well in writing the blender code and pushing, don't forget that the whole point is to optimize and not to abuse one over the other, we need to make the best out each"

> "let gemini do the heavy work and you penalize it or reword it and gemini does the same and if necessary correct or add to it we need both of you guys to work together"

- Never send the creator to old chats or give messages to paste: the tool does it (DualForge Studio, "Fix the film").
- Gemini does the heavy work: understanding, AI clips, finding the code, writing the Blender code, pushing it, looking at its own renders.
- Claude plans, marks and corrects; Gemini marks, corrects and adds to Claude's plan before it builds.

## A fix in the Studio (24 December)

- On the first Episode 2 fix (0:18.9 to 0:19.4, the zombies walking through the portal's foot): "when i asked for the whole
  episode it comes as weird ... the correction is for the instance and not for the whole scene, for me it is so wrong there."
  A fix corrects the thing that is wrong and nothing else: same camera, framing, staging, timing. It must join the film on both
  sides. (That fix had invented a big jump, moved the camera, and cut back to the old pictures in mid-air.)
- "these should be naturally in the tool, i can't afford asking you each time, when a problem is detected it should be taken in
  the whole context not the single shot." The tool finds the cause, looks at the whole scene and the story round it, corrects
  the fault for as long as it shows, and also in the other shots where the same fault appears, without being asked.

### FINALE 5/5, third version (passed review): REJECTED (2026-12-25)

> "no i didn't like it, here is a preview of what it is supposed to look like but better, some ideas are good like the closing of earth right before he get out but the execution is wrong and cheap not very thoughtful as in 4/5 or 1/5, the mechanic arms and the chaking and so many bad things i feel tired just thinking about the amout of errors makes me wanna quit"

- **Keep the idea:** the earth closes right before he gets out. Its execution must be redone.
- **Wrong:** Patch's mechanical arms, the shaking. The level is the new 4/5 and 1/5.
- The creator's preview (what it is supposed to look like) is the plan for the rebuild. It did not arrive with the message: get it and write its
  shot list frame by frame BEFORE building anything. Don't rebuild from guesses.
- It has arrived since (their Short of 5/5, 51 s). Its shots, what was wrong before and the plan for version 4: `story/movie/finale5_v4.md`. The rescue
  (arms, catch, the earth closing) is built and shown alone first.
- A review PASS again meant "no visible faults", not "good". Prove ONE shot against the preview, 1/5 and 4/5 before building the rest.
- Not an approval of 4/5 for full quality: ask nothing, render nothing in full quality until they say so.

## 2026-12-25: Finale 5/5, the rescue scene (v7) approved
The creator, after the 13 s scene (Patch's arms, the catch, the closing earth): "yes carry on with the rest of 5/5". Its frames
(4.40 to 17.70 s) and its sound stay exactly as they were. Also asked: the tool should carry on for free on GitHub with the computer
off, and be easy to use from the phone and from the computer.

## 2026-12-27: Finale 5/5, the creator's notes after version 4 was sent

> "I likeed how Null ate the camera at the end, but too many problems, Patch movements aren't great, i didn't feel that Gungdam or Transformers transformation and the shaking was weird so this is a place for a cool animation camera movement high budget animation too much details and goosbumps, Steve hugging Noob is not good you can cancel it and the way steve was sitting is weird too, finally, the little crack in the word that left from Null's disctruction is not good, it should be like Venom's cell to feel like that "OMG they didn't notice" and also Null's body have been destroyed so only his head left."

- **Keep:** Null eats the camera at the end.
- **Null is only a head now:** his body was destroyed. No shoulders, no arms, no body of pieces under him, in any shot after 4/5.
- **What is left of him in the world is alive, like Venom's cell:** a small black living thing, seen by us and not by them ("OMG they didn't notice"). Never a crack.
- **Steve does not hug the Noob. Steve does not sit.**
- **Patch's transformation** must feel like Gundam / Transformers: many parts, one great camera move, goosebumps; no shaking.
- The hug, the shaking and the crack are in version 3 (rejected on the 25th) and not in version 4: both files were called `Finale_5of5.mp4`, so the old one was
  probably the one watched. **Every file sent carries its version in its name from now on.**

## 2027-01-02: the Studio, and one film

> "when so many corrections on the same episode, it doesn't collect all of them to do one job, it do as many rewritings and corrections in the same episode which exhaust the credits ... the tool must have a stop button so when i need my credits for an other more priority task i don't regret starting it ... make claude save as much credits as possible while the tool keep doing the best job performance ... make gemini make sense of the whole thing so for example the dragon model in EP3 should be in EP2 as well, the way everything moves and all so Gemini should use its memory to remember the code and do the heavy things"

- **One look for the whole film.** Whoever is corrected in one episode looks and moves like that in every episode. The dragon is Episode 3's
  (`dualforge/film/looks/dragon`, `film_dragon.wear` and `film_dragon.pose`): Episodes 2 and 4 still have to get it.
- **All corrections of an episode are one job:** one plan, one build, one render.
- **Claude's credits are saved:** it plans and marks in short new messages. Gemini does the heavy work, and waits when its share is used up.
- **Nothing runs unless the creator started it,** and Stop ends it at once.
