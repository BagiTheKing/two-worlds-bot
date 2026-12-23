"""Small props in bulk. bpy.ops.mesh.primitive_*_add re-evaluates the whole scene for every single object: in a chapter's
scene that is 0.2-0.5 s each, minutes per render machine for a few hundred petals, motes and chunks. Here the operator runs
once per kind and size; every further object is the same mesh, copied."""
import bpy

_first = {}


def _new(kind, size, location, make):
    k = (kind, size)
    src = _first.get(k)
    try:
        ok = src is not None and src.users >= 0
    except ReferenceError:                                   # another file was opened since
        ok = False
    if not ok:
        make(size=size, location=(0, 0, 0))
        ob = bpy.context.active_object
        src = _first[k] = ob.data.copy()
        src.name, src.use_fake_user = f"prim_{kind}_{size}", True
        col = ob.users_collection[0]
        bpy.data.objects.remove(ob)
    else:
        col = bpy.context.collection
    ob = bpy.data.objects.new(kind, src.copy())
    ob.location = location
    col.objects.link(ob)
    return ob


def cube(size=1.0, location=(0, 0, 0)):
    return _new("cube", size, location, bpy.ops.mesh.primitive_cube_add)


def plane(size=1.0, location=(0, 0, 0)):
    return _new("plane", size, location, bpy.ops.mesh.primitive_plane_add)
