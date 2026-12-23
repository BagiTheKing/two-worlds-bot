# Finale 4/5: polish of the block-outs, S5-S8

## S5

Best: round 4, mark 7.13/10, judge 5/10, card `s5/best.py`, frames `s5/r4/sheet.jpg`

Plan: Fix Cut C noob face height and depth: adjust Cut C camera to lens 42mm closer to the ledge at (2.2, -26.0, 11.4) focused on Noob with fstop 2.8 for soft foreground depth, add falling debris (fx.debris = 0.45), and place a bright magenta glow lamp near the cube to illuminate Noob from below. Fix Cut B acting: slide Steve further out over the ledge during his scream, track Noob with Steve's eyes (both_py), and extend his reaching arm down toward camera without obscuring his face.

Machine goals missed: noob face_height at 23.0 s: 0.047, must be at least 0.05

- Is Steve screaming, mouth wide open, at 21.2 and 21.8? **yes** Steve's mouth is wide open in a big square blocky scream at both timestamps.
- Does one arm reach down toward us without covering his face? **NO** Both of Steve's arms are planted out to the sides on the ledge rather than reaching down past the lens.
- Does he hang over the edge? **yes** Steve's head, chest, and shoulders extend over the wooden edge looking directly down at the camera.
- At 23.0 and 23.8, is the Noob clearly falling toward the glowing cell? **yes** The Noob is positioned tumbling mid-air directly above the small wireframe glowing cell structure.
- Does the view down have depth? **NO** The void is a flat purple background without foreground framing elements like Steve's arm or plank edge, and lacks falling debris layers.
- fault at 20.8: The movement into the dive is just a waist bend rather than a low and long forward throw. -> Extend Steve's torso long and low toward the camera edge.
- fault at 21.2: Steve's arm is not reaching down past the lens as requested in shot B. -> Extend the far arm down past the side of the camera lens.
- fault at 21.8: The pose is static across frames 21.21 through 22.42 with no subtle body motion while screaming. -> Have Steve slide slightly further forward over the edge as he holds the scream.
- fault at 23.0: The view down lacks visual depth and foreground context. -> Add the wooden edge or Steve's reaching arm softly in the foreground, increase debris, and lens focal length.

Rounds: 0: 6.83; 1: 5.8; 2: 6.55; 3: 5.5; 4: 7.13

## S6

Best: round 3, mark 7.47/10, judge 6/10, card `s6/best.py`, frames `s6/r3/sheet.jpg`

Plan: Stage S6 (24.1-28.3s) as a three-beat emotional arc: reach (24.1-25.55), contact/catch with body give (25.6-26.25), and tender embrace (26.25-28.3). Place the camera 20 deg to the side of the Noob at 24.1s (158 deg -> 126 deg, dz -0.15 -> -0.07, dist 3.8 -> 2.9m, lens 32 -> 39mm) so Noob face_height stays ~0.23-0.33 and both faces remain clear. Reach arms forward (fwd 104, out 18) toward the approaching cube, then fold snugly along the cube sides (fwd 62, out -8.8, cube front 0.52, up 0.98) with 6mm+ clearance from torso/legs/arms. Orient cube head_quat in 3/4 profile looking up-right at the Noob at 24.1s before turning toward the camera and closing its eyes in peace (26.5-27.9s). Animate the Noob face from breathless longing (mouth slightly parted) to a relief blink at 26.3s to a soft downward-gazing peaceful smile. Keep debris at 0.45 and soften the cell lamp at 0.75m distance (28-48W, glow 0.45, minimal bloom) to light his face and chest without blowing out textures.

Machine goals missed: at 25.54 s bodies pass through each other (depth in m): {'noob_torso_mesh in the cube': 0.03}

- Do you read reach, catch, embrace, in that order? **NO** From 24.1 to 25.55 his arms stay spread out to the sides instead of reaching forward for the cube, and by 26.1 they simply drop beside his torso rather than folding inward to catch and embrace it.
- Is it tender: is his head bowed toward the cube at 27.0 and 28.3? **yes** His head is tilted slightly downward with a soft smile and warm eyes toward the cube at 27.0 and 28.3, conveying tenderness, though a deeper bow would read even more clearly.
- Does the light of the cell fall on his face and chest? **yes** Warm yellow light from the cube clearly illuminates his blue chest, the underside of his chin and face, and the inner faces of his yellow arms.
- Are both faces visible after the catch? **yes** Both the Noob's face and the small head's face inside the wireframe cube are clearly visible at 26.1, 27.0, and 28.3.
- Do his arms hold the cube without passing through it? **NO** At 26.1, 27.0, and 28.3 his right arm floats slightly away from the cube's left side, while his left arm intersects the right side of the wireframe cube.
- fault at 24.9: The Noob's arms stay spread out to the sides at 24.1, 24.9, and 25.55 instead of reaching forward toward the cube. -> Rotate both arms forward toward the cube from 24.1 to 25.55 so the reach is clearly readable before the catch.
- fault at 26.1: A bright vertical purple streak passes directly down the center of the Noob's face between his eyes. -> Offset or remove the particle streak near the camera axis so it does not cross the Noob's face.
- fault at 27.0: His left arm intersects the right side of the wireframe cube while his right arm leaves a gap instead of holding the cube cleanly. -> Bring both arms slightly forward and align their inner faces flush along the outer sides of the cube without clipping through the wireframe.
- fault at 28.3: The background becomes a flat empty purple gradient with no environmental context, and the small head inside the cube opens its mouth in a startled expression after closing its eyes peacefully at 27.0. -> Keep distant blocky environment or floating debris silhouettes visible in the background, and keep the small head's expression calm and peaceful rather than startled.

Rounds: 0: 6.47; 1: 7.0; 2: 6.77; 3: 7.47; 4: 5.97

## S7

Best: round 3, mark 8.5/10, judge 7/10, card `s7/best.py`, frames `s7/r3/sheet.jpg`

Plan: Fix collision between Noob's torso/legs and the cube by adjusting cu['front'] to 0.48 and reducing leg forward swing. Explicitly set st['cube']['shut'] = 1.0 so the head in the cube keeps closed eyes throughout the shot. Refine Noob's face expression animation (peaceful speaking during his line from 29.4 to 32.5, transitioning smoothly into a soft closed-eye smile from 32.8 to 36.2). Strengthen the glow and lamp warmth progression towards whiteout at 36.1s.

Machine goals missed: none

- Is his whole face visible, not crossed by the cube? **yes** The upper rim of the wireframe cube stays below his chin throughout the shot, leaving his entire face clear.
- Does he look at peace? **yes** He has a happy expression while speaking that shifts into a serene, closed-eye smile from 33.0s onward.
- Does the light clearly grow from 28.7 to 34.8? **yes** The lighting noticeably intensifies from subtle purple ambient to warm golden bloom, eventually filling the frame with white light.
- Does it feel like falling? **yes** Vertical speed lines streaking upward give a clear sensation of fast downward movement.
- Is there depth behind him? **NO** The background is mostly a flat purple color with very few floating debris objects at varying depths.
- fault at 28.7: The head inside the wireframe cube has open eyes instead of closed eyes. -> Set the expression of the head inside the cube to closed eyes for the duration of the shot.
- fault at 28.7: The background appears somewhat flat and uniformly purple. -> Add more debris at multiple depth layers, particle motes, and rim light to separate the character from the background.

Rounds: 0: 8.33; 1: 5.8; 2: 8.2; 3: 8.5; 4: 8.5

## S8

Best: round 3, mark 8.35/10, judge 6.5/10, card `s8/best.py`, frames `s8/r3/sheet.jpg`

Plan: Fix the empty composition at 38.0s by increasing initial rebuild radius R in stage() so cherry trees and hillside foliage emerge immediately within the first second. Fix the motion stall at 45.5s-47.42s by removing excessive easing at the tail of the shot, ensuring the camera continues a steady upward and back-left drift through the final frame.

Machine goals missed: none

- Do you see the world being rebuilt at 38.0 and 39.5? **yes** The glowing ring expands and land with trees appears in its wake.
- Is each frame clearly different from the one before? **yes** The camera continually rises and pulls back to reveal more landscape.
- Is the last frame a wide, beautiful valley with sky? **yes** The final shot shows a wide valley with mountains under sky.
- Is no frame empty or blocked by leaves? **NO** Frame 38.0 is largely empty with only flat grass and sky.
- Does the light feel like a warm morning? **yes** The horizon features soft orange morning lighting.
- fault at 38.0: Foreground is mostly empty grass and sky. -> Position camera closer to trees being generated.
- fault at 47.4: Minimal visual change from frame 45.50. -> Add slight continuous camera motion until the end.

Rounds: 0: 7.45; 1: 7.54; 2: 7.3; 3: 8.35; S8 r4: S8: syntax error on line 15: '(' was never closed; 4: 8.05

