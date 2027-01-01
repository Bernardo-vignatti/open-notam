"""Finds parts of a model that go through each other, that nobody can see because they are inside another, or that float.

Usage: python check.py <lod0.sculta> <lod0.glb>
Pieces that touch or sink a little into each other are fine: that is how a weld or a bolt looks. What fails is a piece
that enters another on one side and leaves on the other, one that ends deep inside another, or one that is buried. Where that is meant (a pin through a
plate), the .sculta file says so in a comment:   # joined: pin plate, axle rim
Of a machine that moves, the parts that come near one another are looked at again all along its movement.
Every piece must also touch another, and that one another, down to the ground. All in one, unless the source says how many there are, or any for a heap with loose stones:   # standing apart: 2
What falls touches nothing:   # in the air: drops*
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
from moves import Moves, skinned  # noqa: E402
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
solids = [(o.get("moves"), p) for o in [o for o in bpy.data.objects if o.type == "MESH" and o not in (holder, tool) and not o.name.startswith("sheet")] for p in pieces_of(o)]
pieces = [p for _, p in solids]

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
ground = max(0.0, min((p.low.z for p in pieces), default=0.0)) + 0.01  # tools may dig into it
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
flying = re.search(r"^# in the air: (.+)", open(source).read(), re.M)  # what falls, or jumps about on a belt
adrift = {k: some for k, some in adrift.items() if not flying or not all(any(fnmatchcase(p.name, one) for one in flying[1].split(", ")) for p in some)}
for some in adrift.values():
    c = (some[0].low + some[0].high) / 2
    hint = min(((*g, p.name, q.name) for p in some for q in pieces if q not in some for g in [all(p.low[k] <= q.high[k] + 0.12 and q.low[k] <= p.high[k] + 0.12 for k in range(3)) and gap(p, q, 0.12)] if g), key=lambda g: g[0], default=None)
    print(f"FLOATING {', '.join(sorted({p.name for p in some}))}, near {c.x:.2f} {c.y:.2f} {c.z:.2f}: " + (f"{hint[2]} is {hint[0] * 1000:.0f} mm from {hint[3]} at {hint[1].x:.2f} {hint[1].y:.2f} {hint[1].z:.2f}" if hint else "nothing within 12 cm"))


def clash(a, b, note=""):
    """Writes down if one of them goes through the other, or is inside it."""
    if meant(a.name, b.name) or not a.near(b):
        return
    crossing = a.tree.overlap(b.tree)
    for inner, outer in ((a, b), (b, a)):
        if not crossing:
            # Nothing crosses, so all of it is inside or nothing is. Of a shirt, which is open below, a few lines of sight leave without meeting it: one point is not enough.
            if all(outer.holds(p) for p in inner.points[:: max(1, len(inner.points) // 9)]):
                found.setdefault((inner.name, "is hidden inside", outer.name), []).append((inner, note))
            continue
        holder.data, tool.data = inner.mesh(), outer.mesh()
        cut.solver = "MANIFOLD" if inner.closed and outer.closed else "EXACT"  # the fast one needs closed pieces
        result = holder.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh()
        whole, left = sum(bodies(holder.data)), bodies(result)
        if not left or sum(left) < 0.02 * whole:
            found.setdefault((inner.name, "is hidden inside", outer.name), []).append((inner, note))
        elif sum(v > 0.03 * whole for v in left) > 1:
            found.setdefault((inner.name, "goes through", outer.name), []).append((inner, note))
        elif inner.name != outer.name and sum(left) < 0.999 * whole:
            deep = max((outer.tree.find_nearest(p)[3] for p in inner.points if outer.holds(p)), default=0)
            if deep > DEEP:
                found.setdefault((inner.name, "sinks into", outer.name), []).append((inner, note))


for i, a in enumerate(pieces):
    for b in pieces[i + 1:]:
        clash(a, b)
# The same pairs while the machine moves, when one of them moves and the other does not go with it.
moves = Moves(os.path.splitext(path)[0] + ".moves.json")
MOMENTS = max(24, round(3 * moves.seconds)) if moves.bends else 24  # people are quick
known, lowest = set(found), 0.0
WHATS = ("is hidden inside", "goes through", "sinks into")
boxes = np.array([[[(p.low, p.high)[c >> k & 1][k] for k in range(3)] + [1] for c in range(8)] for p in pieces])
bones, skins = [j["name"] for j in moves.joints], {}
for i, p in enumerate(pieces):
    if p.nine:
        nine = np.array(p.nine)
        skins[i] = np.array(p.points), np.rint(nine[:, :4]).astype(int), nine[:, 4:8] / nine[:, 4:8].sum(1, keepdims=True)
for k in range(MOMENTS if moves.joints else 0):
    now = moves.seconds * k / MOMENTS
    here = moves(now)
    # Most are far from one another: first the boxes around them, and only the pieces of those that touch are moved.
    there = np.array([boxes[i] @ np.array(here[joint]).T for i, (joint, _) in enumerate(solids)])[..., :3]
    bent = {i: skinned(*skin, bones, here) for i, skin in skins.items()}
    low, high, moved = there.min(1), there.max(1), {}
    for i, points in bent.items():
        low[i], high[i] = points.min(0), points.max(0)
    joint_of = np.array([len(here) + i if i in skins else list(here).index(joint) for i, (joint, _) in enumerate(solids)])
    put = lambda i: moved.setdefault(i, None) or moved.update({i: pieces[i].moved(here[solids[i][0]], bent.get(i))}) or moved[i]  # noqa: B023, E731
    near = (low[:, None] <= high[None]).all(2) & (low[None] <= high[:, None]).all(2) & (joint_of[:, None] < joint_of[None])
    for i, j in np.argwhere(near):
        a, b = pieces[i].name, pieces[j].name
        if not meant(a, b) and not any((x, what, y) in known for x, y in ((a, b), (b, a)) for what in WHATS):
            clash(put(i), put(j), f" at {now:.1f} s")
    lowest = min([lowest, *(put(i).low.z for i in np.flatnonzero(low[:, 2] < lowest - 0.01) if (i in skins or solids[i][0]) and solids[i][0] not in moves.under)])
if lowest < min([-0.09, *(p.low.z - 0.01 for p in pieces)]):
    print(f"BURIED it goes {-lowest:.2f} m into the ground")
    found["the machine", "goes into", "the ground"] = [(pieces[0], "")]
for (a, what, b), where in found.items():
    c = (where[0][0].low + where[0][0].high) / 2
    print(f"CROSSING {a} {what} {b}" + (f" ({len(where)} times)" if len(where) > 1 else "") + f", near {c.x:.2f} {c.y:.2f} {c.z:.2f}{where[0][1]}")
print(f"CHECKED {len(pieces)} pieces, {len(found)} crossings, {len(adrift)} floating")
sys.stdout.flush()
os._exit(1 if found or adrift or len(standing) != groups else 0)
