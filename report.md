# Finale 4/5: polish of the block-outs, S1-S4

## S1

Best: round 3, mark 9.4/10, judge 8/10, card `s1/best.py`, frames `s1/r3/sheet.jpg`

Plan: Address both faults raised by the judge:
1. Over-bright bloom washing out the head's features at t >= 4.0s: reduce cu['glow'] from 4.2 to 2.8 at start and smoothly ease down to 1.8 by 4.5s; similarly decrease bloom and glow post-processing from 0.28 down to 0.12 once the fog clears. Soften the local cube lamps so the yellow head's sorrowful mouth and teary eyes retain strong contrast and rich shading.
2. Static final second between 5.0s and 5.9s: extend the upward rise curve across 0.0 to 6.2s so both the cube and the camera continue drifting upward smoothly right through 5.92s (staying safely under the z <= 9.8 limit). Add follow-through settle and secondary reaction on Steve (right arm lowers out of defensive posture, left arm reaches out towards Noob, shoulders settle, head turns further toward Noob), Noob (leans further toward the chasm edge hypnotically), and Patch (tilts further with inquisitive concern).

Machine goals missed: none

- Is the head in the cube lit and its sad face readable? **yes** The head inside the wireframe cube is clearly illuminated with a warm internal glow, showing the sad facial features cleanly across all frames.
- Are all three friends in the picture at the end, clear of the cube and of each other? **yes** Patch, Steve, and Noob are distinct, arranged with clear silhouettes on the ledge in the upper right without overlapping each other or the cube.
- Do the friends react (their poses change between frames)? **yes** Between frames 2.79 and 5.92, Steve flinches back and raises his arm, Patch tilts dynamically, and Noob leans forward toward the cube.
- Does the picture have foreground, middle and background? **yes** The floating cube occupies the foreground, the wooden ledge with the three friends forms the middle ground, and the blocky forest and violet sky form the background.
- fault at 0.4: The white fog bloom over the cube is slightly washed out, making the face difficult to distinguish at the very start. -> Tighten the glow radius so the face inside the cube reads more crisply through the mist.
- fault at 5.9: The top wooden logs of the bridge platform receive a very strong rim/glow wash that partially blows out the wood texture. -> Slightly pull back the intensity of the warm bridge fill light.

Rounds: 0: 5.82; 1: 7.65; 2: 9.1; 3: 9.4

## S2

Best: round 3, mark 7.8/10, judge 7/10, card `s2/best.py`, frames `s2/r3/sheet.jpg`

Plan: Fix camera framing so Steve's head is cleanly inside the left portion of the frame (adjust camera look and position so Steve is framed properly without being bisected). Move Steve slightly in y to -26.55 and tuck his left arm to completely eliminate mesh collisions with the Noob's right arm. Soften Steve's extreme head_nod pull-back at 12.2 s by combining gentle chest recoil with moderate head tilt/nod so his head stays seated cleanly on his neck block.

Machine goals missed: noob x at 7.0 s: 0.739, must be at most 0.72; at 6.08 s bodies pass through each other (depth in m): {'steve in noob_arm_sl_mesh': 0.016}; at 7.00 s bodies pass through each other (depth in m): {'steve in noob_arm_sl_mesh': 0.044}; at 12.21 s bodies pass through each other (depth in m): {'steve in noob_arm_sl_mesh': 0.054}

- At 7.0, does the Noob look sad and thoughtful? **yes** The Noob's head is tilted down with a clear frown, and his eyes look downward thoughtfully without being obscured.
- At 8.6 and 10.4, does he look warmly at Steve? **yes** At 8.58 he offers a gentle, affectionate smile toward Steve, and at 10.42 his expression is bright and warm as he delivers his line.
- Is Steve's reaction readable at 10.4 and 12.2? **yes** Steve listens attentively at 10.42, and by 12.21 his sudden realization is clear through his raised brows, pulled-back head, and parted mouth.
- Is the light on the Noob's face shaped, one side warm and the other darker? **NO** The lighting remains overhead and relatively even across the characters; there is no strong warm underlight from the abyss contrasting with a darker, cooler side.
- Are both heads fully inside the picture whenever they matter? **yes** Both Steve and the Noob are cleanly framed within the shot throughout all frames, with neither character cut off by the frame edge.
- fault at 7.0: The lighting setup fails to introduce the warm upward glow from the abyss, leaving the Noob's head lit mostly from above by ambient sky light. -> Add a warm key light from below on the abyss side and deepen shadows with cool fill on the opposite side.
- fault at 8.6: Steve's left shoulder and sleeve crowd extremely close against the Noob's right arm, creating visual tangency. -> Shift Steve slightly left or rotate his torso slightly outward to give breathing room between the two characters' silhouettes.

Rounds: 0: 6.05; 1: 7.38; 2: 7.68; 3: 7.8; 4: 7.45

## S3

Best: round 2, mark 6.67/10, judge 4/10, card `s3/best.py`, frames `s3/r2/sheet.jpg`

Plan: Fix mesh penetration by adjusting Steve's position slightly back and reducing his left arm (arm_sr) out-angle so it rests cleanly on Noob's upper arm surface without intersecting his arm or torso. Provide clear pose progression across 13.1s (initial high-panic jolt), 14.6s (desperate pleading pull-back), and 15.4s (drooping realization/despair). Increase background fog to 0.038 and set fstop to 1.5 with focused key lighting on Steve to isolate him clearly from the background.

Machine goals missed: at 13.08 s bodies pass through each other (depth in m): {'steve in noob_arm_sl_mesh': 0.04}; at 16.29 s bodies pass through each other (depth in m): {'steve in noob_arm_sl_mesh': 0.06}

- Does Steve's face show fear and pleading? **yes** Steve's wide eyes, slanted eyebrows, and expressive mouth shapes effectively convey panic and desperation.
- Does Steve's hand touch the Noob's arm without passing through it? **NO** Steve's hand remains down at his side and never makes contact with or grabs Noob's upper arm.
- Do we see at least part of the Noob's face at 13.8 to 15.4? **yes** Noob is turned far enough toward Steve that his eyes and face remain clearly visible.
- Do Steve's poses differ clearly between 13.1, 14.6 and 15.4? **NO** Steve's body position and arm pose remain completely frozen across all three frames.
- Is Steve the brightest, clearest thing in the picture? **yes** Steve is well illuminated in the focal center against a softly blurred background.
- fault at 13.1: Steve does not grab Noob's upper arm as required by the action beat. -> Animate Steve's left arm reaching out to physically hold Noob's right upper arm.
- fault at 14.6: Steve's body pose is completely static across time while speaking dramatic lines. -> Add body movement and pose variation to reflect the shift from a jolt of shock to desperate pleading.

Rounds: 0: 4.95; 1: 5.4; 2: 6.67; 3: 6.63; 4: 6.0

## S4

Best: round 1, mark 8.51/10, judge 8/10, card `s4/best.py`, frames `s4/r1/sheet.jpg`

Plan: Fix the crouch depth at 17.65s by increasing hips_drop to 1.03 with both legs bent forward and arms pulled straight back, keeping Noob's right arm tucked (out: -4) to clear Steve. Fix turned_away_deg at 17.0s by moderating Noob's head turn (-25 deg) while sharpening his nod (nod peak 24 deg at 17.0s). Transition the end pose (20.3s) into a distinct downward dive pose with q2 tipped down toward the abyss, head nod at 28 deg gazing at the cell below, and arms/legs spreading into a clear falling trajectory distinct from 18.4s and 19.2s.

Machine goals missed: noob turned_away_deg at 19.2 s: 51, must be at most 50; noob turned_away_deg at 20.3 s: 57, must be at most 50; at 16.58 s bodies pass through each other (depth in m): {'steve in noob_arm_sl_mesh': 0.121}; at 17.00 s bodies pass through each other (depth in m): {'steve in noob_arm_sl_mesh': 0.023}; at 17.33 s bodies pass through each other (depth in m): {'steve in noob_arm_sl_mesh': 0.03}; at 17.67 s bodies pass through each other (depth in m): {'steve in noob_arm_sl_mesh': 0.191}

- Does he nod: is the head lower at 17.0 than at 16.6 and 17.35? **yes** At 17.00s Noob clearly tilts his head down and closes his eyes lower than in frames 16.58s and 17.33s.
- Is there a real crouch at 17.65? **yes** At 17.67s Noob lowers his hips and bends his knees on the wooden platform to prepare for the push-off.
- Does the leap look powerful and brave? **yes** Noob opens his arms wide and smiles fearlessly as he sails outward toward the camera.
- Is Steve visible and reaching at 18.4 or 19.2? **yes** Steve is clearly visible standing on the edge reaching out his arms at both 18.42s and 19.21s.
- Do 18.4, 19.2 and 20.3 show three different body poses? **yes** Each frame shifts Noob's limbs and body tilt, progressing from an upright push to angled mid-air flight and downward trajectory.
- fault at 17.7: The crouch is somewhat shallow and mostly leans forward. -> Drop the hips lower and swing the arms further back before pushing off to create maximum leap energy.
- fault at 17.9: Noob's yellow legs overlap and obscure Steve's upper body in the background. -> Adjust camera angle slightly or adjust Steve's position to keep both character silhouettes distinct.

Rounds: 0: 7.61; 1: 8.51; 2: 7.45; 3: 6.4; S4 r4: S4: syntax error on line 69: '{' was never closed; 4: 7.16

