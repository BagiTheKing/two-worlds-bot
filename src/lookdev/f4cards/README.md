# Shot cards for Finale 4/5: the manual

One file per shot (`s1.py` ... `s8.py`). A card changes only its own shot. Two functions, either may be left out:

```python
from mathutils import Vector, Quaternion
import math

CUTS = [21.0]                      # optional: times inside the shot where the camera cuts

def stage(st, t, h):               # t = chapter time in seconds. Change st in place. Return nothing.
    st["steve"]["pose"]["head_turn"] = 40

def camera(st, t, h):              # returns the camera; bodies are already posed, so h.head("steve") is exact
    face = h.head("steve")
    return {"loc": face + Vector((-2.0, -1.2, 0.1)), "look": face, "lens": 50, "fstop": 2.8}
```

Only `math` and `mathutils` can be imported. No while-loops, classes or globals. Everything must be a smooth function of `t`:
nothing may depend on an earlier call. `h.ss(a, b, t)` is the ease (0 before a, 1 after b, smooth between); `h.lerp(a, b, u)`.
`st` arrives filled with the chapter's current staging, so change only what you need to.

## The world (metres, z up)

- `-x` is out over the abyss, `+x` is inland. The planks' top is z = 11.0 and they end at x = 3.0. The chasm is about 10 m wide:
  its walls are near x = 3 and x = -5.5, it runs along y, its centre line is x = -0.85. The island ends at y = -38: beyond it
  is open twilight sky. **Looking along y down the chasm gives depth and sky. Looking along x gives a dirt wall 4 m away.**
- Do not put the camera at x < -5.5 below z = 11 (inside the far island), or below z = 11 at x > 3 (inside this one).
- Steve stands with his feet at (3.3, -26.7, 11.0), head centre z 12.7. The Noob stands 1 m away at (3.65, -27.75, 11.0),
  head centre z 12.75. Both face -x, the abyss. **The Noob is on Steve's LEFT. Steve is on the Noob's RIGHT.**
- Patch floats at about (2.85, -25.75, 12.6), on Steve's right.
- The leap: push at 17.75. Feet: (-0.1, -27.9, 11.4) at 18.6, (-0.7, -27.9, 9.4) at 20.4, z 6.4 at 22.0, z 1.6 at 24.5,
  catch at 25.6 with feet z -0.3; then he sinks: z -5.7 at 28.4, -9 at 30, -22.7 at 36.

## st["steve"] and st["noob"]

- `loc`: where the feet are. `yaw`: which way the body faces, in degrees. -90 = the abyss (-x); 0 = -y; 180 = +y; 90 = inland.
  **Adding to yaw or head_turn turns him to HIS LEFT.** So from -90, Steve must turn POSITIVE to face the Noob, and the Noob
  must turn NEGATIVE to face Steve.
- `lean` (Steve only): tips his whole stiff body forward about the feet; 90 = flat on his stomach.
- `quat`: the whole body's turn, instead of yaw and lean. Use `h.lie(head=(x,y,z), front=(x,y,z))`: the top of his head points
  along `head`, his face and chest along `front`. In the air use this. The body turns about the FEET, so to turn him about his
  chest also set `loc = h.feet_for(centre, quat, 1.2)`.
- `pose` (degrees): `head_turn` (+ his left), `head_nod` (+ down), `head_tilt` (+ leans to his right), `chest_lean` (+ forward),
  `chest_twist` (+ his left), `chest_side` (+ leans to his right), `hips_drop` (Noob: studs of 0.38 m; Steve: rig units).
- Arms: `arm_sl` = HIS RIGHT arm, `arm_sr` = HIS LEFT arm. `{"fwd": 0..180, "out": ..., "elbow": ...}`: fwd 0 hangs down, 90 =
  straight ahead, 180 = straight up; out = away from the body to its own side (negative = in across the chest); elbow bends
  Steve's forearm forward/up (Steve only: **the Noob has no elbows and no hands**, his arms are straight 0.65 m blocks).
- Legs: the Noob has `leg_sl` (his right) / `leg_sr` with `fwd` and `out`. Steve has `foot_sl` / `foot_sr` with `x, y, z, yaw,
  pitch` (offsets of the foot in rig units, y negative = a step forward).
- Always replace a whole arm: `st["noob"]["pose"]["arm_sl"] = {"fwd": 70, "out": -6}`.

### Faces

`st["noob"]["face"]` and `st["steve"]["face"]`: numbers, mixed with `h.lerp`. The mouth moves with the voice by itself.
- both: `both_open` (1 open, 0 closed), `both_px` (eyes slide sideways: + = to his left), `both_py` (+ up), `both_ps` (pupil
  size; small = fear), `both_to/both_tm/both_ti` (top lid at outer/middle/inner end: negative = lowered, so to -0.4 with ti 0.1 =
  sad), `both_h`, `both_w` (eye size); `m_arch` (**negative = smile, positive = frown**), `m_w` (width), `m_o` (0 shut .. 0.9 speaking, 1.7 a scream, then `m_cy` 0.75 so it clears the eyes;
  the voice opens it by itself), `m_tilt`.
- Steve's brows: `bb_raise` (0..1.3), `bb_tilt` (-1 = sad/scared, +1 = angry), `bb_squeeze`, `bb_arch`.
- the Noob: sad `both_to -0.4, both_ti 0.1, m_arch 0.2`; brave `both_ps 0.9, m_arch -0.35`; closed-eye smile `both_open 0, m_arch
  -0.6`. The Noob never frowns while he speaks.

## st["patch"]

`loc`, `yaw` (as above: the way his screen faces), `pitch`, `roll`, `hide`, `eye` {open, wide, sad, squint, smile, look_x,
look_y}, `by_face` (only shot 5; set it to 0 to place him yourself). He is a 0.5 m cube: near the lens he hides everything.

## st["cube"] (the last cell, 0.55 m, with the Noob's old head in it)

- free: `loc`, `held` 0. Held: `held` 1 = fixed in front of his chest, `front` (m from the middle of his chest, >= 0.32 or it cuts
  into him), `up` (studs of 0.38 m up his torso; 1.15 = chest, 0.5 = belly), `side`.
- `quat` / `turn`: the frame's turn (free / held). `head_quat`: the way the head inside looks: `h.lie((0,0,1), direction)`.
- `shut`: 0..1 the inner head's eyes close. `glow`: x its light. `static`: 0..1 the magenta static.

## st["fx"], st["lamps"], st["look"], st["world"]

- `fx`: `fog` (density, 0.008 thin .. 0.06 thick), `motes` True/False (light streaks rushing up), `debris` 0..1 (broken blocks
  streaming up past him in the fall: depth), `key` (x the soft light that rides on the camera; 0.4 leaves room for a moodier light),
  `shutter` (0.3).
- `lamps`: up to 5 soft lights of your own: `{"loc": Vector, "to": Vector, "energy": watts, "color": "#RRGGBB", "size": m}`. A face
  1.5 m away wants 40-120 W. A rim light goes behind and above him, 100-300 W. They are never seen themselves.
- `look`: `bloom`, `glow`, `white`, `from_white` 0..1 (added in the grade).
- `world` (shot 8): `R` = the radius (m) of the world already restored, `band` = the width of the rising edge.

## h

`h.T` the chapter's clock by name (s2, noob_remember, noob_player, steve_dont, steve_dont_end, s4, push, s5, steve_noob, steve_noob_end,
s6, catch, s7, noob_normal, noob_normal_end, smile, s8, s9). In `camera`: `h.head("noob"|"steve"|"cube")`, `h.face_dir(who)`,
`h.chest(up)`, `h.cube`, `h.patch`. Anywhere: `h.path(t)` = the Noob's feet on his leap, `h.handheld(t, amp)` -> (yaw, pitch, roll) in
degrees (amp 0.05-0.15), `h.lie`, `h.feet_for`, `h.clear_pt` (shot 8's clearing).

## The camera's answer

`loc`, `look` (Vectors), `lens` (mm; the picture is 16:9, sensor 36 mm wide), `fstop`, and optionally `focus` (m; default = distance to
`look`), `yaw`, `pitch`, `roll` (degrees), `up` (a Vector: what should be up in the picture. In the fall, giving his own head
direction makes his face upright).

How big a thing looks: its height in the picture = size / distance x lens / 20.25. A head is 0.5 m, a body 1.9 m. A face for
acting wants 0.25-0.5 of the picture's height: 50 mm at 3 m gives 0.41.
