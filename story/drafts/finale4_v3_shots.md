# FINALE 4/5 — Current Shot List (from code)

Built from `src/lookdev/f4cards/s1.py`–`s8.py`, `src/lookdev/movie_finale4.py` (with `align()` applied from `movie/finale4/timeline.json`), and `movie/finale4/timeline.json` (52.4 s, 24 fps, 16:9). Base world from `movie_finale3.build` (island at twilight; `-x` out over the chasm, planks end at `x = 3.0`, top at `z = 11.0`, chasm centre `x = -0.85`).

Aligned clock key times used by the cards: `s1 = 0.0`, `s2 = 6.0`, `noob_remember = 8.0–9.42`, `noob_player = 9.66–11.334`, `s3 = 12.5`, `steve_dont = 12.9–15.19`, `s4 = 16.5`, `push = 17.75`, `s5 = 20.5`, `steve_noob = 21.0–22.675`, `s6 = 24.0`, `catch = 25.6`, `s7 = 28.5`, `noob_normal = 29.4–32.354`, `smile = 33.0`, `s8 = 36.5`, `s9 = 47.5`, `end = 52.0`, `length = 52.4`.

Standing base positions: Steve `POS["S"] = (3.3, -26.7, 11.0)` (plus small base `y` sway `nz = ±0.032 m` max), Noob `POS["N"] = (3.65, -27.75, 11.0)`. Both face `-x` (`yaw = -90°`). On the rigs: `arm_sl` = right arm, `arm_sr` = left arm; positive `head_turn`/`yaw` turns left; negative `m_arch` = smile, positive = frown.

---

## S1 — 0.0 to 6.0 s (`s1.py`)

- **What we see:**
  - `0.0–2.2 s`: Picture clears out of 3/5's solid mist colour (`unsink`, RGB `(0.176, 0.043, 0.314)` → scene).
  - `0.0–5.2 s`: The single `0.55 m` wireframe cell rises slowly at `(-1.75, -28.75)` from `z = 8.0` to `10.1` (`+0.05 * sin(t * 1.4)` bob). The Noob's head inside is nearly upright, turned toward the camera side (`-x, -y`) with slow sway.
  - `0.0–3.0 s`: Magenta static streaks rise off the cell at `0.9` strength (`0.0–1.8 s`), fading to `0.0` (`1.8–3.0 s`).
  - `0.0–6.0 s`: Steve stands at `(3.3, -26.46, 11.0)` (`+ nz`), Noob at `(3.65, -27.75, 11.0)`, Patch hovers at `(2.75, -25.85, 12.45 + 0.05 * sin(t * 3))` (`yaw -108°`, `pitch 12°`). Both characters stand in base idle arms (`fwd 6 + 2–3 * br`, `out 8–10`), looking down over the edge (`head_nod: 26° → 12°` over `0.0–5.2 s`). Steve's head is turned slightly left (`14° ± 2°`); Noob's is near straight (`2° ± 2°`).
  - `1.0–2.6 s`: Both lean forward (`chest_lean` adds `+9°`).
  - `3.0–3.7 s`: Steve briefly straightens up and lifts his chin (`chest_lean -15°` over `3.0–3.3 s`, easing back `+6°` over `3.6–4.6 s`; `head_nod` lifts up to `-7°` around `3.35 s`).
  - `3.6–5.2 s`: Noob leans forward another `+9°` and dips his head `+4°` (`3.6–5.0 s`).
  - `5.2–6.0 s`: Cell hovers around `z = 10.1` with gentle bob. (Base `peer` begins easing off from `5.5 s`, but card overrides `head_nod` and `chest_lean`.)
- **Camera:** No cuts. `32 mm`, `f/5.6`. Starts at `(-4.15, -30.55, 8.0)`, rises to `(-3.90, -30.30, 9.75)` (`z` finishes by `5.4 s`, `x/y` by `6.0 s`). Aim drifts from mostly the cube (`0.15`) toward the trio direction `(3.3, -27.0, 12.55)` (`0.55`) over `1.0–4.4 s`. Focus racks from cube distance to `1.5x` cube distance over `3.2–4.8 s`. Handheld `amp 0.07`.
- **Faces:**
  - Steve (base `numb`): `both_to -0.1`, `both_ps 0.5`, `bb_tilt -0.5`, `bb_raise 0.6`, `m_arch 0.3`, `m_w 1.3`. Blinks (`both_open 0.05`, 3 frames) at `1.9 s` and `4.6 s`.
  - Noob (base `sad` + card override): `both_to -0.3`, `both_ti 0.1`, `both_ps 1.2`, `m_arch 0.12`, `m_w 1.45` (lower lid flat `0.0`).
  - Cell inner head: eyes open (`shut 0.0`), `both_h 1.55`, `both_ti -0.3`, `m_arch 0.12`, `m_w 1.5`, `m_o 0.0`.
  - Patch: `open 1.0`, `sad 0.25`.
- **Light and effects:** Twilight `island_world`, `E.I.sun` on, camera key at `0.45x`. Abyss fog (`#5C2E91`, anisotropy `0.3`) **on**, thinning from `0.05` to `0.009` over `0.0–3.2 s`. Cell point light (`#FFF6D6`, `glow = 3.0`) pulses at `0.6, 2.2, 3.8, 5.4 s`. Card lamps (3 area lights; `g = (3.3, -27.2, 12.5)`, `beat = 1 + 0.35 * sin(t * 4.0)`): `c + (-0.75, -0.62, 0.12)` → `c` at `13 * beat` W (`#FFE2A8`, size `0.35 m`); `g + (-2.2, -0.9, -1.0)` → `g` rising `10 → 160` W over `0.0–5.2 s` (`#FFD9A0`, size `1.2 m`); `g + (2.0, 1.2, 1.9)` → `g` at `260` W (`#7FA8FF`, size `1.6 m`). `motes` off, `debris` `0.0`. Post: `unsink` (`0.0–2.2 s`), mist haze (`L 260, start 60, max 0.12`), grade (`sat 1.15, glow 0.5, threshold 0.72, tint [1.0, 0.97, 1.03]`), no vignette.
- **Lines:** None.

---

## S2 — 6.0 to 12.5 s (`s2.py`)

- **What we see:**
  - `6.0–6.9 s`: Noob stands facing `-x` (`yaw -90°`), leaning forward (`chest_lean 15°`), head down (`head_nod 17°`), gaze down (`both_py -0.5`). Steve stands at `(3.3, -26.46, 11.0)` (`+ nz`), `yaw -90°`, head slightly left (`8°`) and down (`14°`). Cell hovers at `E.hover = (-0.85, -28.0, 8.0)` plus small drift (below/behind camera view). Patch hovers at `(3.5, -25.5, 12.55 + 0.05 * sin(t * 3))` (base `yaw ≈ -81.5°`, `pitch -6°`).
  - `6.9–7.3 s`: Noob breathes in and straightens up (`chest_lean 15° → 3°`, `head_nod 17° → 5°`, `both_py -0.5 → 0.0`).
  - `7.3–7.5 s`: Noob's eyes dart right toward Steve (`both_px 0 → -1.1`).
  - `7.42–8.0 s`: Noob turns his head and upper torso toward Steve (`head_turn 0 → -36°`, `chest_twist 0 → -9°`, `head_tilt 0 → 5°`); `both_px` relaxes from `-1.1` toward `-0.33`.
  - `7.6–8.4 s`: Noob's face warms from sad to a soft smile.
  - `7.8–8.3 s`: Steve hears him, rotates slightly left (`yaw -90° → -83°`, `y` shifts `-26.46 → -26.52`), turns head left to Noob (`head_turn 8° → 48°`), raises chin (`head_nod 14° → 0°`), glances left (`both_px 0 → 0.4`), raises brows (`bb_raise 0.6 → 1.0`). Left arm (`arm_sr`) rests at `fwd 8 + 2 * sin(t * 1.9), out 3, elbow 16`; right arm stays base.
  - `8.0–8.5 s`: Subtle nod pulse on Noob (`+3 * sin(...)`) as he begins speaking.
  - `9.66–10.01 s`: Noob lifts chin (`head_nod -5°`) and tilts head (`-3°`) on the second line, settling back `11.334–11.834 s`.
  - `11.684–12.284 s`: Noob turns back toward the abyss (`head_turn → 0°`, `chest_twist → 0°`, `head_tilt → 0°`, `head_nod +6°`, `both_px → 0`).
- **Camera:** No cuts. `58 mm`, `f/2.0`. From `base = (3.45, -27.72, 12.72)` along `d = normalize((-0.94, 0.30 + 0.06 * u, -0.02))` (`u = ss(6.0, 12.5, t)`), creeping from `3.75 m` to `3.1 m` (`≈ (-0.12, -26.58, 12.64)` → `(0.56, -26.61, 12.66)`). Looks at `base.lerp(head("noob"), 0.5) + (0, lerp(0.46, 0.34, u), -0.12)`. Focus on `head("noob")`. Handheld `amp 0.06`.
- **Faces:**
  - Noob (`s2.py` overrides base): `both_to -0.5 → 0.05`, `both_ti 0.15 → 0.0`, `m_arch 0.22 → -0.4`, `m_w 1.35 → 1.8`, `both_ps 1.15 → 0.95` (all over `7.6–8.4 s`). Speaking mouth is clamped by `noob_face()` to keep a soft smile (`m_arch <= -0.22`, `m_up <= 0.4`, `m_vee 0.0`, `m_r >= 0.55`). Blinks (`both_open 0.06`, 3 frames) at `7.2 s` and `11.684 s`.
  - Steve (`s2.py` overrides base `numb`): `bb_raise 0.6 → 1.0` (`7.8–8.3 s`), `bb_tilt -0.8`, `m_arch 0.3`, `both_px 0 → 0.4`, keeping `both_to -0.1, both_ps 0.5, m_w 1.3`. Blink (`both_open 0.05`, 3 frames) at `7.1 s`.
  - Cell inner head: eyes open (`shut 0.0`), sad (`m_arch 0.12`).
  - Patch: `open 1.0`, `sad 0.25`.
- **Light and effects:** Twilight `island_world`, `E.I.sun` on, camera key at `0.32x`. Abyss fog **hidden** in S2. Card lamps (2 area lights around `fc = (3.4, -27.7, 12.7)`, `pulse = 1 + 0.12 * sin(t * 4.2)`): `fc + (-1.5, -0.7, -1.2)` → `fc` at `52 * pulse` W (`#FFD9A0`, size `0.7 m`); `fc + (1.4, -1.2, 1.1)` → `fc` at `130` W (`#8F9CFF`, size `0.9 m`). Cell point light pulses at `7.2 s`; magenta static still on (`1.0`). `motes` off, `debris` `0.0`. Post: grade (`sat 1.18, glow 0.5, threshold 0.74, tint [1.02, 0.98, 1.02]`), vignette up to `25%` darkening past `r = 0.6`. No mist haze.
- **Lines:**
  - `8.0–9.42` — **noob**: `Steve, remember...`
  - `9.66–11.334` — **noob**: `...I am a Roblox player.`

---

## S3 — 12.5 to 16.5 s (`s3.py`)

- **What we see:**
  - `12.5–12.78 s`: Steve starts at `(3.32, -26.23, 11.0)`, `yaw -90°` (`p.clear()` replaces the base lunge). Over `12.55–12.75 s` his eyes snap left (`both_px 0 → 0.7`) and head turns left (`head_turn 0 → 44°`). Patch hovers at `(3.5, -24.85, 12.8 + 0.05 * sin(t * 3))`, `yaw -35°`.
  - `12.78–13.10 s`: **Jolt/step toward Noob** — Steve rotates left (`yaw -90° → -64°`), steps toward `-y` (`y -26.23 → -26.38`), drops hips (`0.05 → 0.11`), leans forward (`chest_lean 3° → 12°`, twist `+14°`, side `-3°`); right foot (`foot_sr`) steps (`z` lift `0.18`, `y → -0.32`), left foot (`foot_sl`) braces (`y → 0.12`). Left arm (`arm_sr`) lunges forward (`fwd 8° → 82°`, `out 4° → 9°`, `elbow 14° → 40°`); right arm (`arm_sl`) lifts (`fwd 8° → 30°`, `out 10° → 30°`, `elbow 14° → 60°`).
  - `13.10–13.60 s`: Chest settles back `-3°`.
  - `13.0–13.70 s`: Noob's eyes dart right (`both_px 0 → -1.1` over `13.0–13.2 s`), head and chest turn toward Steve (`head_turn 0 → -26°`, `chest_twist 0 → -7°` over `13.15–13.70 s`).
  - `13.25–13.70 s` and `14.40–15.00 s`: **Two tugs** — Steve pulls back slightly (`y -0.02`, `arm_sr fwd -5°`, `elbow +14°`); Noob leans sideways in response (`chest_side -2.5°`).
  - `14.10–15.99 s`: **Plead** (peaks `14.60–15.29 s`) — Steve's right arm reaches forward (`arm_sl fwd +42°`, `out -12°`, `elbow +24°`), head nods `+5°`, tilts `-9°`, with `±6°` head shake (`sin(t * 9.0)`). Fast breathing (`sin(t * 6.5)`).
  - `15.30–16.25 s`: Noob drops chin (`head_nod 5° → 12°` over `15.3–15.9 s`), gaze returns (`15.6–15.9 s`), head and chest turn back toward the abyss (`15.7–16.25 s`).
- **Camera:** No cuts. `lens 46 → 50 mm` (`u = ss(12.5, 16.5, t)`), `f/2.2`. `loc = (1.35 + 0.12 * u, -29.45 + 0.15 * u, 12.85)`. Looks at `head("steve").lerp(head("noob"), 0.32) + (0, 0, -0.12)`. Focus on `head("steve")`. Handheld `amp = 0.09`, rising by `+0.08` (to `0.17`) around `12.75–13.4 s` and easing back by `14.5 s`.
- **Faces:**
  - Steve (base `panic` + card override): `both_px 0.7 * eyes`, `both_ps 0.45`, `both_to -0.3`, `both_ti 0.1`, `both_tm 0.0`, `bb_raise 1.15 - 0.2 * plead`, `bb_tilt -1.0`, `bb_arch 0.4`, `m_arch 0.45` (base keeps `m_w 1.5, m_o 0.3` plus lip-sync). Blink (`both_open 0.05`, 3 frames) at `12.55 s`.
  - Noob (base `brave` + card override): `both_ps 0.95`, `m_arch 0.08`, `both_to -0.4`, `both_ti 0.1`, `both_px -1.1` (`13.0–15.9 s`), keeping `both_h 1.6, both_tm 0.1, m_w 1.75`.
  - Patch: `open 1.0`, `wide 1.0`, `sad 0.5`.
- **Light and effects:** Twilight `island_world`, `E.I.sun` on, camera key at `0.42x`. Abyss fog **hidden** in S3. Card lamps (2 area lights around `fc = (3.05, -26.95, 12.65)`): `fc + (-1.7, -0.5, -1.1)` → `fc` at `62` W (`#FFD9A0`, size `0.9 m`); `fc + (1.3, 1.5, 1.2)` → `fc` at `150` W (`#7FA8FF`, size `1.0 m`). Magenta static on cell still on (`1.0`). `motes` off, `debris` `0.0`. Post: same grade + vignette (`≤ 25%`) as S2, no mist haze.
- **Lines:**
  - `12.9–15.19` — **steve**: `DON'T— We can find another way!`

---

## S4 — 16.5 to 20.5 s (`s4.py`)

- **Internal cut:** `17.42 s` (`CUTS = [17.42]`).
- **What we see:**
  - `16.5–17.42 s` (goodbye close-up): Noob turns right toward Steve (`yaw -90° → -106°`, `head_turn 0 → -40°`, `both_px 0 → -1.0` peaking before returning to `0` over `16.8–17.0 s`), gives a quiet nod (`head_nod 4° + 17° * sin(...)` over `16.82–17.22 s`, peaking at `17.02 s`), then begins turning back toward the abyss (`17.32–17.52 s`).
  - `17.42 s`: **CUT** to wide shot over the chasm.
  - `17.51–17.75 s` (crouch anticipation, overriding base 4-frame crouch): `c = ss(17.51, 17.71, t)`, `go = ss(17.70, 17.75, t)`. `hips_drop` drops `0.08 → 0.50` studs (and back to `0.08` over `17.70–17.75 s`), `chest_lean 4° → 28°`, `head_nod 4° → -6°`, arms swing back (`fwd 5° → -45°`, `out 9°`), legs tuck (`leg_sl fwd 4° → 34°`, `leg_sr fwd -2° → 6°`).
  - `17.75–20.5 s` (push & slow-motion leap): Noob launches along `h.path(t)` (`V_OUT = 5.4 m/s`, `4.5 m` in 20 frames, easing exponentially to chasm centre `x = -0.85`; ballistic `G = 9.81`, `V_UP = sqrt(2 * 9.81 * 0.85)` ≈ `4.08 m/s`). World speed `rate(t)` slows from `1.0x` to `SLOW = 0.22x` over `18.17–18.70 s`. Body orientation slerps `q0` (tall/leaning out) → `q1` (`17.75–18.25 s`, opening out) → `q2` (`18.25–20.5 s`, chest to the drop, tipping forward). Arms fling forward/up (`-45° → 128° / 118°` over `17.75–18.03 s`), then open wide (`out 12° → 58° / 64°`, `fwd → 62° / 50° ± 5°` flutter over `18.10–19.05 s`); legs swing out and scissor (`34° / -24° ± 4°`).
  - `17.87–18.25 s`: Steve steps/shifts left (`(3.32, -26.68, 11.0)` → `(3.10, -26.68, 11.0)`), turns to the abyss (`yaw -82° → -94°`, `head_turn 46° → 4°`), leans forward (`chest_lean 6° → 20° + sin(t * 6)`), extends left arm (`arm_sr fwd 12° → 98°`, `elbow 20° → 8°`) and raises right arm (`arm_sl fwd 20° → 60°`, `out 18°`, `elbow 40°`).
  - Patch hovers at `(3.9, -25.5, 12.7 + 0.05 * sin(t * 3))` (base `yaw ≈ -81.5°`, `pitch -6°`). Cell begins drifting down toward the waiting catch point (`17.75–23.8 s`); magenta static fades `1.0 → 0.0` over `16.5–17.75 s`.
- **Camera:**
  - `16.5–17.42 s`: `58 mm`, `f/2.0`. Past Steve's shoulder: `loc = (0.55, -27.0, 12.85) + (0.12 * u, 0, 0)` (`u = ss(16.5, 17.42, t)`), `look = head("noob") + (0, 0.28, -0.12)`. Focus on `head("noob")`. Handheld `amp 0.07`.
  - `17.42–20.5 s`: `lens 34 → 28 mm`, `fstop 2.8 → 4.5` (`go = ss(17.63, 18.50, t)`). `loc` sweeps from `(-0.6, -30.6, 11.9)` to `(-2.9, -31.6, 11.3)` during `go`, then drops `(0.0, 0.2, -2.3)` over `18.35–20.5 s` (ending near `(-2.9, -31.4, 9.0)`). `look` shifts from `head("noob").lerp((3.05, -26.9, 12.65), 0.42) + (0, 0, -0.12)` toward `chest(1.3).lerp((3.1, -26.9, 12.0), 0.12)`. Focus on `head("noob")`. Handheld `amp 0.08`.
- **Faces:**
  - Noob: `16.5–17.75 s` `brave` base + `both_px -1.0` (`16.52–17.0 s`), `both_to -0.15 * to`, `m_arch -0.38`; blink (`both_open 0.06`, 3 frames) at `17.0 s`. `17.75–20.5 s`: `m_arch -0.36`, `both_ps 0.9`, `both_h 1.75`.
  - Steve (base `panic` + card override): `bb_raise 1.2`, `bb_tilt -1.0`, `both_ps 0.4`, `m_o 0.25 + 0.4 * see`, `m_arch 0.4` (keeps `bb_arch 0.5, m_w 1.5`). Blink (`both_open 0.05`, 3 frames) at `17.5 s`.
  - Patch: `wide 1.0`; from `17.55 s` (`push - 0.2`) eye flickers `open 0.55` or `1.0`.
- **Light and effects:** Twilight `island_world`, `E.I.sun` on, camera key at `0.45x`. Abyss fog **on** (base density `0.010`, `#5C2E91`). Card lamps (2 area lights tracking midpoint `c` from `(3.4, -27.4, 12.6)` to `h.path(t) + (0, 0, 1.4)` over `17.75–18.35 s`): `c + (-1.9, -1.1, -1.2)` → `c` at `95` W (`#FFD9A0`, size `1.0 m`); `c + (1.6, 1.4, 1.9)` → `c` at `230` W (`#8FA8FF`, size `1.2 m`). Magenta static fades `1.0 → 0.0` (`16.5–17.75 s`). `motes` off, `debris` `0.0`. Post: grade + vignette (`≤ 25%`) as S2, no mist haze.
- **Lines:** None.

---

## S5 — 20.5 to 24.0 s (`s5.py`)

- **Internal cuts:** `20.95 s` and `22.75 s` (`CUTS = [20.95, 22.75]`).
- **What we see:**
  - `20.5–20.95 s`: `down = ss(20.55, 21.1, t)`. Base `steve_state` pitches Steve flat forward onto his stomach (`lean 0° → 90°`) while shifting root from `(3.3, -26.7, 11.0)` toward `(3.93, -26.82, 11.16)` (`+ nz`; card subtracts `0.75 * down` from base's `+1.38 * down` in `x`). Right arm (`arm_sl`) sweeps over the edge (`fwd 150° → 60°`, `out 30°`, `elbow 4°`, with `strain` tremor); left arm (`arm_sr`) braces on the planks (`fwd 70°`, `out 38°`, `elbow 80°`). Head tilts up (`head_nod 0° → -30°`). Patch stays at `(4.1, -25.4, 12.4 + 0.05 * sin(t * 3))`, `yaw -70°` (`by_face = 0` disables the base zip-down).
  - `20.95 s`: **CUT** to close-up below/in front of Steve's face.
  - `20.95–22.75 s`: Steve finishes going flat (`21.1 s`) and yells (`yell = ss(20.88, 21.12, t) * (1 - ss(22.675, 23.075, t))`), throwing his head back (`head_nod -6°`, `chest_lean -8°`) with rapid scream tremor (`head_turn = 4 + shake`, `0.4 * shake` on `head_nod`) and fast breathing (`sin(t * 7.0)`).
  - `22.75 s`: **CUT** (card switches on `t > 22.75`) to Steve's view down into the chasm.
  - `22.75–24.0 s`: Patch is **hidden**. Noob falls along `h.path(t) + (0.3, 0, 1.2)` (base `rate` eases toward `0.12x` from `21.5–24.3 s`), rotated from `head (-0.75, 0.15, 0.30)` / `front (-0.25, 0.45, 0.85)` toward `head (-0.75, 0.15, 0.05)` / `front (-0.05, 0.45, 0.35)`. Limbs drift (`fl = sin(t * 4.0)`): arms `fwd 70/58 ± 6`, `out 52/60`; legs `fwd 34/-12 ± 6`, `out 8`. Cell sits below and ahead at `c + (-1.9, 0.5, -2.6)`, inner head rotated to `lie((0, 0.5, 0.8), (0.5, 0.2, 0.9))`.
- **Camera:** All three segments keep world-up (`roll = 0.0`), handheld `amp 0.1`.
  - `20.5–20.95 s`: `35 mm`, `f/4.0`, static `loc = (0.3, -28.3, 12.0)`, `look = head("steve") + (0, 0, -0.1)`.
  - `20.95–22.75 s`: `35 mm`, `f/2.8`, pulls back along `normalize((-0.80, -0.34, -0.55))` from `1.75 m` to `2.20 m` off `head("steve")`, `look = head("steve") + (-0.05, 0, 0)`.
  - `22.75–24.0 s`: `lens 40 → 48 mm`, `f/4.0`, `loc = (2.35, -26.1, 12.3) + (-0.25, 0, -0.35) * u` (`u = ss(22.75, 24.0, t)`), `look = h.chest().lerp(h.cube, 0.42)`. Focus on `h.chest()`.
- **Faces:**
  - Steve: `both_open 1.0`, `both_h 1.8`, `both_ps 0.35`, `m_w 1.9 → 2.7`, `m_o 1.7 * yell`, `m_cy 1.5 - 0.75 * yell`, `m_arch 0.3`, `bb_raise 1.2`, `bb_tilt -1.0` (keeps `bb_arch 0.5`).
  - Noob (after `22.75 s`): `m_arch -0.3`, `both_ps 0.95` (base `brave` keeps `both_open 1.0, both_h 1.6, m_w 1.75`).
  - Patch (`20.5–22.75 s`): eye flickers (`open 0.35` or `1.0`, `wide 1.0`, `sad 0.25`).
- **Light and effects:** Twilight `island_world`, `E.I.sun` on, abyss fog **on** (`#5C2E91`).
  - `20.5–22.75 s`: camera key `0.35x`, fog density `0.010`, `motes` off, `debris` `0.0`. Card lamps around `face = (2.9, -26.8, 11.1)`: `face + (-1.6, -1.2, -1.4)` → `face` at `70` W (`#FFD9A0`, size `0.8 m`); `face + (1.2, 1.6, 1.8)` → `face` at `160` W (`#7FA8FF`, size `1.0 m`).
  - `22.75–24.0 s`: camera key `0.45x`, fog density `0.02`, **`motes` on** (70 wispy lilac planes `#B89BE8` rushing up), **`debris` `0.5`** (30 of 60 brown/slate/green blocks streaming up). Cell `glow = 5.0`, `static = 0.0`. Card lamps: `cu["loc"] + (0.3, 0, 0.7)` → `c` at `260` W (`#FFDFA0`, size `0.8 m`); `c + (1.2, 1.2, 3.2)` → `c` at `260` W (`#9FB0FF`, size `1.5 m`).
  - Post: grade + vignette (`≤ 25%`) as S2, no mist haze.
- **Lines:**
  - `21.0–22.675` — **steve**: `NOOB!`

---

## S6 — 24.0 to 28.5 s (`s6.py`)

- **Internal cut:** `26.05 s` (`CUTS = [26.05]`).
- **What we see:**
  - `24.0–25.6 s` (reach): Noob falls along `c0 = h.path(t) + (0.3, 0, 1.2)` (base `rate` slows from `0.12x` around `24.3 s` toward `0.10x` after `26.1 s`). Body turns head-first (`q0 → q1`), arms stretch out toward the cell (`r = ss(24.2, 25.45, t)`: `arm_sl fwd 95° → 138°`, `arm_sr` `-6°`, `out 26° → 6°`), chest arched (`-10°`), head tilted up (`head_nod -34°`, `head_turn 16°`), legs trailing (`-22° / -6° ± 5° * sin(t * 3.1)`). Cell closes in ahead (`far = c0 + up * (2.75 - 0.95 * a) + f * lerp(0.75, 0.42, a)`), inner head aimed toward Noob (`see + side * 0.75`). Patch is **hidden**.
  - `25.6–26.05 s` (catch): `k = ss(25.6, 26.35, t)` (reaches `~0.65` at `26.05 s`). Body begins swinging upright toward `q2` (`25.6–26.9 s`). Arms close inward (`fwd → 57°`, `out → -9°`), chest curls forward (`-10° → 7°` + `7°` catch cushion peaking near `25.88 s`), head nods down (`-34° → 20°` + `6°` cushion). Cell moves toward `held` (`front 0.50 m`, `up 0.98` studs).
  - `26.05 s`: **CUT** to close embrace.
  - `26.05–28.5 s` (embrace & settle): Body resets at cut to `lie((-0.42, 0.10, 0.80), (-0.62, 0.78, -0.12))` and slerps to upright-leaning-back `q3 = lie((0.18, -0.10, 0.95), (-0.55, 0.85, 0.22))` over `26.05–28.5 s`. `k` eases `0.8 → 1.0` (`26.05–26.65 s`), locking cell at `front 0.50 m`, `up 0.98` studs, arms wrapped at `fwd 57°`, `out -9°`. Inner head switches to `lie((0.25, -0.35, 0.9), (-0.55, 0.80, 0.30))` (looking up at Noob), closing its eyes over `26.6–27.5 s` (`shut 0 → 1`).
- **Camera:** Handheld `amp 0.07`.
  - `24.0–26.05 s`: `lens 36 → 42 mm` (`k = ss(25.5, 27.1, t)`), `f/2.8`. `c = head("noob").lerp(h.cube, 0.5)`, `d` eases from `(-0.55, 0.82, -0.12)` toward `(-0.42, 0.90, 0.10)`, distance eases `4.3 → 3.3 m` (`24.0–25.6 s`) and toward `3.0 m` (`k`).
  - `26.05–28.5 s`: `44 mm`, `f/2.4`. `c = head("noob").lerp(h.cube, 0.52)`, `d` eases from `(-0.62, 0.78, 0.02)` to `(-0.50, 0.86, 0.10)`, distance `3.05 → 2.75 m`.
- **Faces:**
  - Noob (base `brave → calm` + card override): `both_to -0.38 → -0.05`, `both_ti 0.12 → 0.0`, `m_arch -0.05 → -0.42` (`peace = ss(26.1, 27.2, t)`), `both_ps 1.0`. Eyes shut briefly on the embrace (`26.05–26.30 s` closing to `0.05`, re-opening `26.85–27.10 s`).
  - Cell inner head: eyes open until `26.6 s`, close over `26.6–27.5 s` (`both_ti -0.3 → 0.15`, `m_arch 0.12 → -0.35`).
- **Light and effects:** Twilight `island_world`, `E.I.sun` on, camera key at `0.35x`. Abyss fog **on** (`0.010`, `#5C2E91`). **`motes` on** throughout S6 (card overrides base), `debris` `0.0`. Cell `glow = 1.4`, `static = 0.0`; heartbeat pulse at `25.6 s`. Card lamps (2 area lights): `cu["loc"] + (-0.35, 0.90, 0.1) * 0.5 + (0, 0, 0.1)` → `c0 + up * 0.9` at `45 → 90` W (`#FFD9A0`, size `0.5 m`); `c0 + (1.8, -1.6, 2.2)` → `c0 + up * 0.5` at `240` W (`#8FA8FF`, size `1.2 m`). Post: mist haze (`L 260, start 60, max 0.12`), grade (`sat 1.15, glow 0.5, threshold 0.72, tint [1.0, 0.97, 1.03]`), **no vignette**.
- **Lines:** None.

---

## S7 — 28.5 to 36.5 s (`s7.py`)

- **What we see:**
  - `28.5–36.5 s`: Falling steadily down (`c = h.path(t) + (0.3, 0, 1.2 - 1.0 * u)`, `u = ss(28.5, 36.5, t)`; slow motion `0.10x` from `29.0 s`). Body is nearly upright leaning slightly back, swaying gently (`roll = 0.16 * sin((t - 28.5) * 0.75)`, `head` vector `(lerp(0.18, 0.34, u) + roll, -0.10, 0.95 - 0.12 * u)`). Cell stays locked at his chest (`held = 1.0`, `front 0.50 m`, `up 0.90` studs, `shut 1.0`, `static 0.0`). Both arms hold it with light wind drift (`arm_sl fwd 57 + 2.5 * sway`, `arm_sr fwd 58 - 2 * sway`, `out -9`); legs drift slowly (`leg_sl fwd 30 + 9 * sin`, `leg_sr fwd 8 + 9 * sin`, `out 7`). Patch is **hidden**.
  - `29.2–29.6 s`: Noob lifts chin (`head_nod 14° → 5°`) as he begins speaking; holds until `32.4 s`, then relaxes back (`5° → 19°` over `32.4–33.6 s`).
  - `31.904–33.0 s`: Eyes close into the `^ ^` smile (`both_open 1.0 → 0.0`, `m_arch -0.45 → -0.6`), held `33.0–36.5 s` (`3.5 s`).
  - `34.6–36.5 s`: Radial warm glow spreads outward from the cube's screen position.
  - `35.0–36.5 s` (last 36 frames): White-out ramp — cell point light rises exponentially `5 → 2,500` W multiplied by `cu["glow"]` (`1.4 → 3.0`, peaking `7,500` W at `36.5 s`), emissive edges rise `+40 * wo^3`, bloom ramps `0 → 1`.
  - `36.08–36.5 s` (last 10 frames): Cream-white fill (`[1.0, 0.992, 0.96]`) blends to `1.0`.
- **Camera:** No cuts. `44 mm`, `f/2.6`. `c = head("noob").lerp(h.cube, 0.46 - 0.06 * u)`, `d = normalize((-0.50 + 0.30 * u, 0.86, 0.10 + 0.04 * u))`, pulling closer `2.75 → 2.25 m`. `up = (0, 0, 1) + 0.4 * (q @ (0, 0, 1))` (tilts slightly with Noob's body). Handheld `amp 0.07`.
- **Faces:**
  - Noob (base `noob_face_at`, no card override): `calm` (`both_h 1.5, both_ps 1.0, both_to 0.35, both_tm 0.3, both_ti 0.2, m_arch -0.45, m_w 1.9`). Blink (`both_open 0.06`, 3 frames) at `28.9 s`. Speaking mouth clamped to soft smile (`m_arch <= -0.22`). Closes into `^ ^` smile `31.904–33.0 s` (`both_open 0.0`, `m_arch -0.6`), held until `36.5 s`.
  - Cell inner head: eyes shut (`shut 1.0`, `both_ti 0.15`, `m_arch -0.35`).
- **Light and effects:** Twilight `island_world`, `E.I.sun` on, camera key at `0.32x`. Abyss fog **on** (`0.012`, `#5C2E91`). **`motes` on**, **`debris` `0.5`** (30 of 60 blocks). Cell `glow = 1.4 + 1.6 * g` (`g = ss(29.5, 36.1, t)`), surging over `35.0–36.5 s`. Card lamps (2 area lights): `c + f * 1.15 + up * 0.15` → `c + up * 0.95` at `75 → 160` W (`#FFE2B0`, size `0.5 m`); `c + (1.6, -2.2, 1.9)` → `c + up * 0.4` at `260` W (`#8FA8FF`, size `1.2 m`). Post: mist haze + grade (as S6, no vignette), then `bloom` (`35.0–36.5 s`), radial warm `glow` (`34.6–36.5 s`), and cream-white fill (`36.08–36.5 s`).
- **Lines:**
  - `29.4–32.354` — **noob**: `Now I can bring everything back to normal.`

---

## S8 — 36.5 to 47.5 s (`s8.py`)

- **What we see:**
  - `36.5–37.6 s`: Fades out of cream-white fill (`from_white`, `w^1.3`) onto the restored morning world (`WORLD_AT = (0, 0, -1500)`, clearing `CLEAR = (0, -12, 0)`). Steve (`(0, 0, -500)`), Noob (`(5, 0, -500)`), cell/head/glow/star/static, and petals are hidden; Patch is placed beside Steve's hidden head (`z ≈ -500`, off-screen).
  - `36.5–47.1 s`: Golden ring sweeps outward from the clearing at `R = 9.0 + 9.0 * s + 0.95 * s^2.4` (`s = t - 36.5`, band width `7.0 + 0.2 * R`). Terrain, logs, leaves, far hills, and plants rise block by block behind it (faces with `f < 0.004` deleted). Water appears once `R >= 60 m` (`~40.0 s`). At `47.1 s` (`s > 10.6`), `done = True` hides the golden ring.
- **Camera:** No cuts. `lens 28 → 24 mm`, `f/11`. `s = (t - 36.5) / 11.0`, `k = ss(0, 1, s)`. Pulls back and rises around `clear_pt`: angle `236° → 262°`, radius `9.0 → 58.0 m` (`k^1.25`), height `2.6 → 40.0 m` (`k^1.35`). Looks toward `clear_pt + (lerp(0, 6, k), lerp(4, 70, k), lerp(1.8, 25.0, k))`. Handheld `amp 0.03`.
- **Faces:** None visible.
- **Light and effects:** `E.morning_world` (zenith `#7DB8FF`, mid `(160, 200, 255)`, horizon `(255, 226, 192)`, glow `(255, 228, 196)` power `7.0`, fill `1.15` `(190, 212, 245)`). `E.W.sun` on (azimuth `140°`, elevation `22°`, energy `6.0`, colour `(1.0, 0.82, 0.58)`). `E.I.sun`, `E.key`, and abyss fog all **off**. Clouds on; water on from `~40.0 s`. Golden wave ring (`#FFC158`, emission `3.0`, no shadow, `visible_diffuse = False`) until `47.1 s`. Rising block edges glow `#FFB748` (`1.5 → 0.0` as `restore_f` goes `0.5 → 0.985`). Post: `clean` branch — **no haze, no vignette** (also `vignette_off: [[35.3, 53.4, 0.8]]` in `timeline.json`), grade (`sat 1.12, glow 0.45, threshold 0.78, tint [1.02, 1.0, 0.98]`), plus `from_white` (`36.5–37.6 s`).
- **Lines:** None.

---

## S9 — 47.5 to 52.4 s

S9 (`47.5–52.4 s`, beat `s9` `47.5–52.0 s`, `end` `52.0–52.4 s`) did not change.

---

## Wishes to check

Each creator wish from `story/movie/finale4_shots.md`, matched against the code:

- **Opens in 3/5's mist (mist-to-mist cut):** S1, `0.0–2.2 s` (`unsink` from `(0.176, 0.043, 0.314)`) and fog `0.05 → 0.009` over `0.0–3.2 s`.
- **3/5's twilight scene, sky, fog and light throughout S1–S7:** `island_world` and `E.I.sun` on in S1–S7 (`0.0–36.5 s`); **partial** — `abyss` fog volume is **hidden** in S2 (`6.0–12.5 s`) and S3 (`12.5–16.5 s`).
- **Trio standing on the stub's planks at the splintered edge (no hang):** S1–S4 (`0.0–17.75 s`), Steve shifted slightly in `+y` in S1–S3 (`+0.24` in S1/S2, `+0.47 → +0.32` in S3).
- **Patch beside Steve's shoulder until the light:** S1 (`0.0–6.0 s`), S2 (`6.0–12.5 s`), S3 (`12.5–16.5 s`), S4 (`16.5–20.5 s`), S5 (`20.5–22.75 s`, then **hidden** at `22.75 s`); **hidden** in S6–S7 (`24.0–36.5 s`).
- **One single 0.55 m wireframe cube (no second empty cube), Noob's own head inside:** S1–S7 (`0.0–36.5 s`, `_cell()` in `movie_finale4.py`).
- **Inner head softly sad, matte skin, no glossy specular blob:** S1–S6 (`0.0–26.6 s`, `m_arch 0.12`), matte material and `cell_glow.visible_glossy = False` in `_cell()`/`_head_fix()` (note: subdivision/smooth-shading/weighted normal are not set in `movie_finale4.py`, only inherited from the rig).
- **Cell point light `#FFF6D6` pulsing with crystal heartbeat:** S1 (`0.6, 2.2, 3.8, 5.4 s`), S2 (`7.2 s`), S6 (`25.6 s`).
- **Faint magenta static leaking up off the cell:** S1 (`0.0–3.0 s`, fades `1.8–3.0 s`), S2–S3 (`6.0–16.5 s`), fading out in S4 (`16.5–17.75 s`).
- **Cube rises slowly out of the abyss where Null fell (S1):** **partial** — `s1.py` overrides `cube_center()`'s `-22 m` climb so the cell only rises `z = 8.0 → 10.1 m` (`S1, 0.0–5.2 s`).
- **S1 35 mm crane rising out of mist past obby pillars toward stub, cube foreground, trio behind:** **partial** — `s1.py` uses **`32 mm`** rising `z = 8.0 → 9.75` (`0.0–5.4 s`), shifting aim from cube to trio (`1.0–4.4 s`).
- **S2 55 mm MCU on Noob, Steve's shoulder soft left:** **partial** — `s2.py` uses **`58 mm`** (`6.0–12.5 s`).
- **S2 Noob watches cube (6.0–7.5), blinks, turns head to Steve (7.5–8.2), brows soften into brave half-smile:** S2, watches down `6.0–6.9 s`, lifts head `6.9–7.3 s`, blinks **`7.2 s`** (and `11.684 s`), eyes dart `7.3–7.5 s`, head turns `-36°` **`7.42–8.0 s`**, face warms to smile **`7.6–8.4 s`**.
- **S2 dialogue timing (`8.0`, `0.4 s` gap, `9.82–11.49`):** S2, actual timeline is **`8.0–9.42`**, **`0.24 s` gap**, **`9.66–11.334`**.
- **S2 soft open-smile mouth (no down-curved frown while speaking):** S2, `8.0–11.334 s` (`noob_face()` clamps `m_arch <= -0.22`, `m_up <= 0.4`, `m_vee 0.0`, `m_r >= 0.55` whenever mouth opens).
- **S3 50 mm medium on Steve and Patch, twilight with Patch's blue rim:** S3 (`12.5–16.5 s`), lens ramps **`46 → 50 mm`**; Patch sits at `(3.5, -24.85, 12.8)` with a cool `#7FA8FF` area rim lamp (`150 W`).
- **S3 Steve panics, lunges a step toward Noob, left hand reaching, Patch's eye wide:** S3, eyes/head turn `12.55–12.75 s`, lunge/step and left arm (`arm_sr`) reach `12.78–13.10 s`, two tugs `13.25–13.70 s` and `14.40–15.00 s`; Patch `wide = 1.0` (`12.5–16.5 s`).
- **S3 dialogue timing (`12.9–15.37`):** S3, actual timeline is **`12.9–15.19`**.
- **S4 28 mm wide side profile along the edge, chasm left:** **partial** — `s4.py` cuts at **`17.42 s`**: `16.5–17.42 s` is a **`58 mm`** goodbye close-up; `17.42–20.5 s` widens **`34 → 28 mm`** tracking out/down over the chasm.
- **S4 quiet nod to Steve (16.6–17.3), 4-frame crouch (17.58–17.75, hips -0.18 m, spine 20°, arms back):** **partial** — nod is `16.82–17.22 s` (peak `17.02 s`); `s4.py` overrides base 4-frame crouch to **`17.51–17.75 s`** (`hips_drop 0.08 → 0.50` studs ≈ `0.16 m` down, `chest_lean 4° → 28°`, arms `fwd 5° → -45°`).
- **S4 push at 17.75, outward linear 4.5 m in frames 5–24, ballistic arc (`g = 9.81`, peak `+0.85 m`), glide ending over chasm centre (not far cliff):** S4, `17.75–20.5 s` (`h.path(t)`, `V_OUT = 5.4 m/s`, `G = 9.81`, `V_UP = sqrt(2 * 9.81 * 0.85)`, easing to `CANYON_X = -0.85`).
- **S4 slow motion easing to 0.12x as he clears the ledge (no hang):** **partial** — eases to **`0.22x`** in S4 (`18.17–18.70 s`), then to **`0.12x`** in S5–S6 (`21.5–24.3 s`), then **`0.10x`** in S6–S7 (`26.1–29.0 s`). Continuous movement (no hang).
- **S4 no wall in frame, no purple flower, no white diamond at border:** not found in the code (no flower or diamond deletion/hiding logic appears in `movie_finale4.py` or `s4.py`).
- **S5 35 mm high angle, level (`roll = 0`), pitched down 45° past Steve into chasm:** **partial** — all three segments are `roll = 0` (`35 mm` in `20.5–22.75 s`, `40 → 48 mm` in `22.75–24.0 s`), **but** `20.5–20.95 s` is low side (`z = 12.0`), `20.95–22.75 s` cuts to a low front close-up under Steve's face, and only `22.75–24.0 s` looks down into the chasm (without Steve in frame).
- **S5 Steve flat on planks, right arm straight down over edge (shoulder ~155°, rigid 12–15° elbow):** **partial** — base pitches Steve flat (`lean 0° → 90°`, `20.55–21.1 s`), **but** `s5.py` overrides `arm_sl` from base (`fwd 96°, elbow 13°`) to **`fwd 150° → 60°, out 30°, elbow 4°`**.
- **S5 Patch zips down beside Steve's face, eye flickering:** **not found in the code** (`s5.py` sets `pt["by_face"] = 0`, keeps Patch at `(4.1, -25.4, 12.4)` with flickering eye `20.5–22.75 s`, and **hides** him at `22.75 s`).
- **S5 "NOOB!" at 21.0:** S5, `21.0–22.675 s`.
- **S6 40 mm aerial orbit (120°) around Noob:** **partial** — `s6.py` replaces the base 120° orbit with a gentle drift (`36 → 42 mm` in `24.0–26.05 s`, **cut at `26.05 s`**, then `44 mm` in `26.05–28.5 s`).
- **S6 cube 0.55 m held 0.32 m in front of chest, locked from catch frame (`25.6 s`), arms wrapped round outer bars:** **partial** — cube is `0.55 m`, **but** `s6.py` sets **`front = 0.50 m`**, `up = 0.98` studs (`k` ramps `0 → ~0.65` over `25.6–26.05 s`, **jumps to `0.8` at the `26.05 s` cut**, and reaches `1.0` at `26.65 s`). Arms wrap to `fwd 57°, out -9°` (straight blocks, no elbows).
- **S6 inner head closes eyes on embrace:** S6, `26.6–27.5 s` (`shut 0 → 1`).
- **S7 50 mm MCU tracking down beside him falling on his back into abyss fog:** **partial** — `s7.py` uses **`44 mm`**, tracking Noob upright-leaning-back into fog (`0.012`, `28.5–36.5 s`).
- **S7 cube held at chest by outer bars, wind lifting arms slightly:** S7, `28.5–36.5 s` (`front = 0.50 m`, `up = 0.90` studs, `held = 1.0`, arms `fwd 57–58° ± 2–2.5°`, `out -9°`).
- **S7 soft open-smile mouth (no frown) while speaking:** S7, `29.4–32.354 s` (`noob_face()` clamps `m_arch <= -0.22`).
- **S7 dialogue timing (`29.4–32.5`):** S7, actual timeline is **`29.4–32.354`**.
- **S7 `^ ^` closed-eye smile held 1.5 s (`33.0–34.5`):** S7, eyes close `31.904–33.0 s` (`both_open → 0.0`, `m_arch → -0.6`), held **`33.0–36.5 s`** (`3.5 s`).
- **S7 white-out blooming from cube (lamp `5 → 80 → 2,500 W` over last 36 frames, fog glow, `#FFFDF5` fill over last 10 frames, no dot shot):** S7, cell lamp ramps `5 → 2,500 W × cu["glow"]` (`1.4 → 3.0`, reaching `7,500 W`) over **`35.0–36.5 s`**, radial warm glow **`34.6–36.5 s`**, bloom **`35.0–36.5 s`**, cream-white fill **`36.08–36.5 s`**. `E.star` dot object is hidden (`hide_render = True`).
- **S8 bright morning sky, no grey studio start, no vignette:** S8, `36.5–47.5 s` (`E.morning_world`, `from_white` `36.5–37.6 s`, `clean` post = no haze and no vignette; `timeline.json` `vignette_off: [[35.3, 53.4, 0.8]]`).
- **S8 24 mm high aerial pull-back over golden ring, rising blocks rimmed in emissive gold, ring casts no shadow:** **partial** — `s8.py` ramps lens **`28 → 24 mm`** (`36.5–47.5 s`); ring (`#FFC158`, `visible_shadow = False`) expands `36.5–47.1 s`; rising block faces glow `#FFB748` (`1.5 → 0.0`).
- **S8 water, clouds, rolling hills, trees, flowers, distant peaks:** S8, clouds on from `36.5 s`; terrain, logs, leaves, far hills, and plants rise via `restore_fx`; water turns on once `R >= 60 m` (`~40.0 s`).
- **S9 silent aftermath (47.5–52.0/52.4), Steve alone, Patch dimmed, ~150 cherry petals, 2 s on empty grass:** S9 (`47.5–52.4 s`, unchanged; not in `f4cards/`).
- **Audio cues (abyss drone, crystal pulse, piano, cellos, plank crunch, canyon reverb "NOOB!", strings, chord, harp swell, breeze/birds):** not found in the code (picture renderer only; sound lives outside `src/lookdev/f4cards/` and `movie_finale4.py`).
- **REALITY 12% throughout, meter hidden:** `timeline.json` lists overlay `{"type": "hud", "text": "REALITY: 12%", "alert": true, "start": 0.0, "end": 52.8}`; hiding logic is not found in the shot/renderer code.
