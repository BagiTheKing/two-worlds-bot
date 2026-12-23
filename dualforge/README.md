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
- `"kind": "probe"`: which keys and services answer today.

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

## What to save credits on

- Never start a full render to look at a pose: ask the bench.
- Render only the seconds that changed (`new_range`) and reuse the rest (`reuse_run_id`).
- Let Gemini run the retries. Claude writes the brief once and reads one report.
- One render at a time. A queued render can ignore `cancel`: check that its status is `completed`, else use
  `force-cancel`. A forgotten queued run blocks every later one (it cost us 30 minutes).
- Free Gemini keys are slow under load (a full critique took 50 minutes): run it while you do something else.
