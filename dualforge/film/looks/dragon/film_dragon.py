"""The Ender Dragon as the whole film has it (made for Episode 3): stepped, overlapping voxel plates in obsidian and charcoal
with dark purple gaps, a wedge head with two thick horns, leathery bat wings on real finger bones, belly plates, tail fins.

    import film_dragon
    E.D = build_dragon(E.sc, assets, scale=DRAGON_SCALE)
    film_dragon.wear(E.D)                            # once, right after build_dragon(), in place of any older look
    ...
    pose_dragon(D, t, flap=flap, amp=amp, glide=glide, ...)
    (the chapter's own folding of D.wing and D.tip)
    film_dragon.pose(D, flap, amp, glide, fold)      # every frame the dragon is seen in, last

Every joint of build_dragon() keeps its name, place and meaning, so the chapter's own moves, contacts and cameras go on
working. New joints: D.wrist["l"/"r"] and D.parts["spine"]. All of it has one material, D.mat.
"""
from fix_ep03_0222_7fec import dress
from fix_ep03_0334_80fe import pose_wings, refine
from fix_ep03_0096_0d93 import finish, pose_skins


def wear(D):
    dress(D)
    refine(D)
    finish(D)
    return D


def pose(D, flap, amp=1.0, glide=0.0, fold=0.0):
    """flap: the wings' phase in cycles, as given to pose_dragon(); fold: 0 spread, 1 folded along the body."""
    pose_wings(D, flap, amp, glide, fold)
    pose_skins(D, glide)
