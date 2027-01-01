"""Finds parts of a model that go through each other, that nobody can see because they are inside another, or that float.

Usage: python check.py <lod0.sculta> <lod0.glb>
Pieces that touch or sink a little into each other are fine: that is how a weld or a bolt looks. What fails is a piece
that enters another on one side and leaves on the other, one that ends deep inside another, or one that is buried. Where that is meant (a pin through a
plate), the .sculta file says so in a comment:   # joined: pin plate, axle rim
Every piece must also touch another, and that one another, down to the ground. All in one, unless the source says how many there are, or any for a heap with loose stones:   # standing apart: 2
Somebody's clothes hang on a body that is only drawn where it shows, so they count as touching one another:   # one body: a_, b_
"""
import os
import re
import sys
import traceback
from fnmatch import fnmatchcase

import bpy
import bmesh  # only there once bpy is
import numpy as np
from mathutils import Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pieces import pieces_of, shells  # noqa: E402

sys.excepthook = lambda *e: (traceback.print_exception(*e), sys.stderr.flush(), os._exit(1))
source, path = sys.argv[1:]
DEEP = 0.06  # metres. A weld or a socket hides less than this.
GAP = 0.004  # Closer than this is touching.
joined = set()


def meant(a, b):
    """Named in the source as pieces that belong together. A name there may end in *."""
    return (a, b) in joined or any("*" in p + q and fnmatchcase(a, p) and fnmatchcase(b, q) for p, q in joined)


for line in re.findall(r"^# joined:(.*)$", open(source).read(), re.M):
    for pair in line.split(","):
        a, b = pair.split()
        joined |= {(a, b), (b, a)}

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=path)


def bodies(mesh):
    b = bmesh.new()
    b.from_mesh(mesh)
    result = []
    for faces in shells(b):
        volume = sum(f.verts[0].co.dot(f.verts[i].co.cross(f.verts[i + 1].co)) for f in faces for i in range(1, len(f.verts) - 1)) / 6
        result.append(abs(volume))
    b.free()
    return result


holder, tool = bpy.data.objects.new("a", bpy.data.meshes.new("a")), bpy.data.objects.new("b", bpy.data.meshes.new("b"))
for o in (holder, tool):
    bpy.context.scene.collection.objects.link(o)
cut = holder.modifiers.new("cut", "BOOLEAN")
cut.operation, cut.object, cut.solver = "DIFFERENCE", tool, "MANIFOLD"

# The sheet of ground.py is a picture on the pavement, not a solid.
pieces = [p for o in [o for o in bpy.data.objects if o.type == "MESH" and o not in (holder, tool) and not o.name.startswith("sheet")] for p in pieces_of(o)]

found = {}
group = list(range(len(pieces)))


def root(i):
    while group[i] != i:
        group[i] = group[group[i]]
        i = group[i]
    return i


def outline(piece):
    """Its corners, and points along its edges every 2 cm."""
    if not hasattr(piece, "outline"):
        points = np.array(piece.points)
        edges = np.array(sorted({(min(p), max(p)) for f in piece.faces for p in zip(f, f[1:] + f[:1])}))
        p, q = points[edges[:, 0]], points[edges[:, 1]]
        count = np.minimum(40, (np.linalg.norm(q - p, axis=1) / 0.02).astype(int))
        which = np.repeat(np.arange(len(edges)), count)
        along = np.concatenate([np.arange(1, n + 1) / (n + 1) for n in count] or [np.empty(0)])[:, None]
        piece.outline = np.vstack([points, p[which] * (1 - along) + q[which] * along])
    return piece.outline


def gap(a, b, limit):
    """Metres between two pieces, or None beyond the limit: corners and points along the edges of one, against the faces of the other."""
    if a.tree.overlap(b.tree):
        return 0, a.points[0]
    best = None
    for one, two in ((a, b), (b, a)):
        spots = outline(one)
        for p in spots[((spots >= np.array(two.low) - limit) & (spots <= np.array(two.high) + limit)).all(axis=1)]:
            spot, _, _, far = two.tree.find_nearest(p, limit)
            if spot is not None and (best is None or far < best[0]):
                best = far, Vector(p)
                if far <= GAP:
                    return best
    return best


for i, a in enumerate(pieces):
    for j in range(i + 1, len(pieces)):
        b = pieces[j]
        if root(i) != root(j) and all(a.low[k] <= b.high[k] + GAP and b.low[k] <= a.high[k] + GAP for k in range(3)) and gap(a, b, GAP):
            group[root(i)] = root(j)
people = re.search(r"^# one body: (.*)$", open(source).read(), re.M)
for who in people[1].split(", ") if people else []:
    worn = [i for i, p in enumerate(pieces) if p.name in [who + part for part in ("head", "shirt", "vest", "legs", "boots", "arms", "hands", "gloves")]]
    for i in worn[1:]:
        group[root(i)] = root(worn[0])
ground = max(0.0, min(p.low.z for p in pieces)) + 0.01  # tools may dig into it
standing = {root(i) for i, p in enumerate(pieces) if p.low.z <= ground}
apart = re.search(r"^# standing apart: (\d+|any)", open(source).read(), re.M)
groups = len(standing) if apart and apart[1] == "any" else int(apart[1]) if apart else 1
if len(standing) != groups:
    for some in standing:
        names = [p.name for i, p in enumerate(pieces) if root(i) == some]
        print(f"DETACHED {len(names)} pieces stand on their own: {', '.join(sorted(set(names))[:8])}")
adrift = {}
for i, p in enumerate(pieces):
    if root(i) not in standing:
        adrift.setdefault(root(i), []).append(p)
for some in adrift.values():
    c = (some[0].low + some[0].high) / 2
    hint = min(((*g, p.name, q.name) for p in some for q in pieces if q not in some for g in [all(p.low[k] <= q.high[k] + 0.12 and q.low[k] <= p.high[k] + 0.12 for k in range(3)) and gap(p, q, 0.12)] if g), key=lambda g: g[0], default=None)
    print(f"FLOATING {', '.join(sorted({p.name for p in some}))}, near {c.x:.2f} {c.y:.2f} {c.z:.2f}: " + (f"{hint[2]} is {hint[0] * 1000:.0f} mm from {hint[3]} at {hint[1].x:.2f} {hint[1].y:.2f} {hint[1].z:.2f}" if hint else "nothing within 12 cm"))

for i, a in enumerate(pieces):
    for b in pieces[i + 1:]:
        if meant(a.name, b.name) or not a.near(b):
            continue
        crossing = a.tree.overlap(b.tree)
        for inner, outer in ((a, b), (b, a)):
            if not crossing:
                if outer.holds(inner.points[0]):
                    found.setdefault((inner.name, "is hidden inside", outer.name), []).append(inner)
                continue
            holder.data, tool.data = inner.mesh(), outer.mesh()
            cut.solver = "MANIFOLD" if inner.closed and outer.closed else "EXACT"  # the fast one needs closed pieces
            result = holder.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh()
            whole, left = sum(bodies(holder.data)), bodies(result)
            if not left or sum(left) < 0.02 * whole:
                found.setdefault((inner.name, "is hidden inside", outer.name), []).append(inner)
            elif sum(v > 0.03 * whole for v in left) > 1:
                found.setdefault((inner.name, "goes through", outer.name), []).append(inner)
            elif inner.name != outer.name and sum(left) < 0.999 * whole:
                deep = max((outer.tree.find_nearest(p)[3] for p in inner.points if outer.holds(p)), default=0)
                if deep > DEEP:
                    found.setdefault((inner.name, "sinks into", outer.name), []).append(inner)
for (a, what, b), where in found.items():
    c = (where[0].low + where[0].high) / 2
    print(f"CROSSING {a} {what} {b}" + (f" ({len(where)} times)" if len(where) > 1 else "") + f", near {c.x:.2f} {c.y:.2f} {c.z:.2f}")
print(f"CHECKED {len(pieces)} pieces, {len(found)} crossings, {len(adrift)} floating")
sys.stdout.flush()
os._exit(1 if found or adrift or len(standing) != groups else 0)
