# DualForge: two AIs, one film

Claude directs, Gemini does the volume, machines do the measuring, and nothing expensive is rendered
until all three agree. It runs in GitHub Actions with the repo's Gemini keys, so it costs no Claude credits
while it works.

## Who does what

| Work | Who | Why |
|---|---|---|
| Watching video, listing faults | Gemini | reads whole clips cheaply |
| Checking each fault against frames | Gemini, second pass, then Claude | the first pass imagines things |
| Direction: what a shot must do, its faults, its goals | Claude | needs the story and the creator's notes |
| Drafts and retries of a shot card | Gemini | many rounds, small file |
| Poses, faces, overlaps, framing | the bench (Blender) | measured, not judged |
| Final card, seams, sending to the creator | Claude, then `part-reviewer` | the review gate in CLAUDE.md |

## How to give Gemini work

Put one JSON in `dualforge/inbox/` and push it, in the **last** commit of the push. The `DualForge` workflow
runs it and publishes the reply on the branch `preview-dualforge-<file name>`: `report.md` first, then
`reply.json`, sheets and cards.

- `"kind": "review"`: a video, its shots, references, and optionally Claude's own findings. Gemini reviews each
  shot next to the references, a second pass checks every finding on frames, then it marks Claude's findings.
- `"kind": "build"`: shots with `brief`, `times`, `goals` (measured), `questions` (yes or no) and a `start` card.
  Gemini rewrites the card, the bench stages, measures and draws it, a judge answers the questions, and the
  best version is kept. The start card is marked first: it is the one to beat.
- `"kind": "task"`: Gemini works in the repository. It lists, searches, reads and changes text files; every change is
  checked, a second pass judges the whole of it, and it is pushed to **its own branch, `gemini/<job>`**. Give `task`,
  `done_when`, `may_change` (paths), `read_first`, `base` (the branch it starts from) and `steps`. With a `gemini/...`
  branch as `base` it carries on there.
- `"kind": "ask"`: one `question` about `files`, `videos` (with `clips`) or pictures.
- `"kind": "compare"`: `old` against `new`, with `asked` (what was supposed to change) and optional `clips`.
- `"kind": "probe"`: which keys and services answer today.

**DualForge Studio** (`dualforge/studio/`, Node, no installs; start file: `Start_DualForge.bat`) is the creator's own window on
all this, on their computer. It does this:

- **The team, on the creator's own plans.** `cli.js` starts the installed `agy` and `claude` as they are (never their sign-ins).
  `team.js` takes one goal through: Gemini scouts, Claude plans from the real lines only (no tools, bare start: about 1k tokens
  before the content, against about 26k for a normal start), Gemini builds in a git worktree on `dualforge/<job>`, the machine
  checks, Gemini looks again, Claude judges the diff. A repair that changes nothing is not judged twice. Nothing reaches the
  creator's files before Accept; in hands-free mode (on by default) a change that passed is accepted by itself, always as a merge
  commit, so Undo is one revert. Lessons from Claude's verdicts are kept per project and given to Gemini.
- **Fix the film** (`fix.js`, the first page). The creator marks a moment of a chapter and says what is wrong. `dualforge/film/chapters.json`
  says for every chapter which preview is the newest and the exact commit, renderer, sound folder and length behind it: **update it when a
  chapter gets a new version.** Steps: `understand` (Gemini, six frames) → AI clip on the plan, or the creator's own → `scout` (Gemini) →
  `plan` (Claude, only the lines the scout names) → `answer` (Gemini marks and corrects the plan) → `build` (Gemini writes, the Studio pushes
  `fix/<id>`) → stills → `look` (Gemini judges its own frames) → moving shot → `judge` (Claude, mark and exact points; the last round by hand).
  Orders go out as `dualforge/fix/fix-<id>-<round>.json` on `studio/fix-...`; `.github/workflows/fix_moment.yml` renders only those seconds with the
  chapter's own command line (`tools/dualforge/fix_moment.py`) and publishes `preview-fix-<id>`: `run.json`, `sheet.jpg`, `moment.mp4`, and the whole
  `episode.mp4` with the seconds set in. The code runs there without keys and with a token that can only read.
- **Pictures and video** (`media.js`). Claude directs in one small call (shots with a first frame, a movement and a length);
  Gemini draws through `agy` on the creator's plan, and the new file is picked up from the work folder or from the place where
  `agy` keeps what it made in that conversation. Videos (and pictures, if chosen) go through Google's Interactions door with
  the creator's own paid key, inside a monthly limit that is counted before spending; or on the plan, below.
- **Videos on the plan** (`flow.js`). The Studio opens a Chrome window with a profile of its own; the creator signs in there once.
  Gemini gets the page as a numbered list and answers with a step; the Studio does it and refuses to buy, publish, delete or leave Flow.
- **Claude asks, Gemini films.** Push `dualforge/film/<job>.json` (`{title, seconds, shape, clips: [{id, title, prompt, refs: ["dualforge/film/pictures/x.jpg"]}]}`)
  to the tools branch. An open Studio with that box ticked films each clip on the plan and pushes it to `preview-dualforge-<job>`
  (`<id>.mp4`, `reply.json`). A clip whose text changes is filmed again; `"closed": true` ends a job. Test: the `flowtest` job.
  A plan of the team may list `pictures`: they are made and put in place before the building starts.
- **The phone** (`phone.js`). A second door on the home network, closed until a phone is linked: a code good once and for ten
  minutes gives that phone its own pass, kept here only as a hash. `phoneRule` in `server.js` lists what a phone may not do.
- **At GitHub, with the computer off** (`night.js`, `net.js`, `box.js`, `.github/workflows/night.yml`). `lend` in `fix.js` hands all
  fixes over; the branch `studio-state` holds how things stand (no history), the branch `studio-night` takes orders, and every order
  starts a machine. It works as the Studio does, pushes the same `studio/fix-*` orders to the render machines, asks for new orders
  every 20 s, ends when nothing is left, and after 4.9 h hands on to the next one. The page is the Studio's own `index.html` with
  `net.js` in place of the server, published on `gh-pages`. Everything on the branches is locked (AES-256-GCM); the key is in the
  link's `#` part, in the secret `NIGHT_KEY` and in the Studio's `data/night.json`. Secrets: `NIGHT_KEY`, `NIGHT_TOKEN` (fine-grained,
  this repository only; the workflow's own token would not start the renders), `CLAUDE_CODE_OAUTH_TOKEN` and the free `GEMINI_API_KEY*`.
  They reach `night.js` in a file that is read once and removed; each program gets only its own. Google's free keys do not serve its
  strongest models: the engine asks each kind, strongest first, and works with the first that answers; one that has nothing left rests
  (a minute, an hour or four, by what Google says), one that fails rests half a day. **Work never waits for one of the two:** when
  Gemini has nothing left there, Claude does Gemini's steps too (`standIn` in `fix.js`), and Gemini gets them back an hour later if it
  is there again. What stopped by itself is started again up to three times; a fix that waits 12 h for a clip is built from its words.
  A plan that is used up is waited for, half an hour at a time and up to a week, and never counts as a fault. The log names every step.
- **On a server** (`dualforge/server/`): `install.sh` puts the Studio, Claude and Gemini on a server of the creator's own, so the phone
  needs no computer. `DUALFORGE_SERVER=1` opens the phone's door only on the Tailscale address and lets a linked phone do everything;
  `ctl.js` is behind the command `studio` there. The guide is `dualforge/server/README.md`.
- **The GitHub jobs** (`cloud.js`): the forms for the job files below, answers, pictures, diffs, Accept.

Model names are never in these files: they live in `models.json` and `data/` on the creator's computer.

## Asking well

Gemini is quick and literal. What works:

1. One shot per request, never a chapter.
2. Say what is already right and must stay.
3. Name each fault with its time, and the control that fixes it.
4. Give goals as numbers a machine can check, and questions with a yes or no answer.
5. Give it a rough card that already has the camera on the right side: it polishes much better than it invents.
6. Never take "it looks good" as proof. Read the measures and look at the sheet.

## Shot cards and the bench

A chapter is split into cards, one small file per shot (`src/lookdev/f4cards/s3.py`): `stage(st, t, h)` moves the
people and lights, `camera(st, t, h)` answers the camera, `CUTS` lists cuts inside the shot. The manual, with every
sign measured, is `src/lookdev/f4cards/README.md`.

    python tools/dualforge/bench.py serve finale4 --tex TEX --assets ASSETS --box BOX --voice voice.wav
    python tools/dualforge/bench.py ask BOX '{"cards":"src/lookdev/f4cards","times":[13.2,14.6],"out":"o"}'

The bench builds the scene once (about 35 s), then each question takes seconds a frame. It returns a sheet and,
for every person: where they are, how big the face is, how much of it is seen, what covers it, and which bodies
pass through each other.

## Safety

Cards written by Gemini are untrusted code. `sandbox.py` refuses anything but `math` and `mathutils`, and the bench
runs them as a user without keys, tokens or write access to the repo. Keys live only in Actions secrets.
- Gemini never holds the GitHub token. It asks for changes; `task.py` refuses workflows, the project's rules, keys,
  DualForge itself and any path outside `may_change`; `push.py`, in a step of its own, checks everything again and pushes
  without force, only to `gemini/*`. Nobody's branch changes until a person, or Claude for them, brings the work in.

## What to save credits on

- Never start a full render to look at a pose: ask the bench.
- Render only the seconds that changed (`new_range`) and reuse the rest (`reuse_run_id`).
- Let Gemini run the retries. Claude writes the brief once and reads one report.
- One render at a time. A queued render can ignore `cancel`: check that its status is `completed`, else use
  `force-cancel`. A forgotten queued run blocks every later one (it cost us 30 minutes).
- Free Gemini keys are slow under load (a full critique took 50 minutes): run it while you do something else.
- The bench sweeps the whole shot for a camera that passes through the set. In Finale 4/5 a platform blacked out 10 frames
  of the leap, between two test pictures: neither judge could have seen it.
- Ask Gemini for a shot list of what is staged, next to the creator's wishes: it is a cheap audit of the director, too.
