"""Building blocks for the vehicles, whose curved bodies are written in Python and not in Sculta. Runs in Blender's Python.

A body is drawn straight, as if it were a box: profiles, windows, lamps, door gaps. `Bend` then gives everything at once
the curves of real bodywork, so the glass, the lamps and the gaps always follow the panel they are in.
Metres, Z up, the front faces -Y.
"""
import faulthandler
import math
import os
import random
import sys
import traceback

import bpy
import bmesh  # only there once bpy is
import numpy as np
from mathutils import Matrix, Vector, noise  # noqa: F401
from mathutils.bvhtree import BVHTree  # noqa: F401

from moves import spinner, spun  # noqa: F401

faulthandler.dump_traceback_later(600, exit=True)
sys.excepthook = lambda *e: (traceback.print_exception(*e), sys.stderr.flush(), os._exit(1))
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
LOD = int(sys.argv[2]) if len(sys.argv) > 2 else 0  # which version to make
sin, cos, rad = (lambda a: math.sin(math.radians(a))), (lambda a: math.cos(math.radians(a))), math.radians
SIDES = (-1, 1)

# --- Outlines: lists of (a, b), or (a, b, radius) for a rounded corner


def fillet(points, r=0.0, segs=4):
    out, n = [], len(points)
    for i, p in enumerate(points):
        radius = p[2] if len(p) > 2 else r
        here, before, after = (Vector(q[:2]) for q in (p, points[i - 1], points[(i + 1) % n]))
        u, v = before - here, after - here
        if radius <= 0 or min(u.length, v.length) < 1e-6:
            out.append(tuple(here))
            continue
        half = u.angle(v) / 2
        if half > math.pi / 2 - 0.02:
            out.append(tuple(here))
            continue
        reach = min(radius / math.tan(half), 0.49 * u.length, 0.49 * v.length)
        radius = reach * math.tan(half)
        a, b = here + u.normalized() * reach, here + v.normalized() * reach
        middle = here + (u.normalized() + v.normalized()).normalized() * (radius / math.sin(half))
        start, turn = a - middle, (a - middle).angle_signed(b - middle)
        for k in range(segs + 1):
            c, s = math.cos(-turn * k / segs), math.sin(-turn * k / segs)
            out.append((middle.x + start.x * c - start.y * s, middle.y + start.x * s + start.y * c))
    return out


def offset(points, d):
    """The outline moved outwards by d, with the same number of points."""
    area = sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(points, points[1:] + points[:1]))
    d, out, n = d if area > 0 else -d, [], len(points)
    for i in range(n):
        a, p, b = (Vector(points[j][:2]) for j in (i - 1, i, (i + 1) % n))
        e, f = (p - a).normalized(), (b - p).normalized()
        m, k = Vector((e.y, -e.x)), Vector((f.y, -f.x))
        way = (m + k).normalized()
        out.append(tuple(p + way * (d / max(0.3, way.dot(m)))))
    return out


def rect(w, h, at=(0, 0), r=0.0, segs=4):
    (x, y), w, h = at, w / 2, h / 2
    return fillet([(x - w, y - h), (x + w, y - h), (x + w, y + h), (x - w, y + h)], r, segs)


def circle(r, at=(0, 0), segs=32, start=0, end=360):
    n = segs if end - start == 360 else segs + 1
    return [(at[0] + r * cos(start + (end - start) * i / segs), at[1] + r * sin(start + (end - start) * i / segs)) for i in range(n)]


def curve(points, n=6):
    """A smooth line through the points."""
    p, out = [np.array(q, float) for q in points], []
    p = [2 * p[0] - p[1], *p, 2 * p[-1] - p[-2]]
    for i in range(1, len(p) - 2):
        a, b, c, d = p[i - 1:i + 3]
        for t in np.linspace(0, 1, n, endpoint=False):
            out.append(tuple(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t ** 2 + (3 * b - a - 3 * c + d) * t ** 3)))
    return out + [tuple(p[-2])]


# --- Solids. Each one is a mesh with no object, so that they are cheap to combine


def mesh(verts, faces):
    b, m = bmesh.new(), bpy.data.meshes.new("m")
    vs = [b.verts.new(v) for v in verts]
    for f in faces:
        b.faces.new([vs[i] for i in f])
    bmesh.ops.recalc_face_normals(b, faces=b.faces)
    b.to_mesh(m)
    b.free()
    return m


def place(axis, p, along):
    """A point of an outline: on the YZ plane for x, XZ for y, XY for z."""
    return {"x": (along, p[0], p[1]), "y": (p[0], along, p[1]), "z": (p[0], p[1], along)}[axis]


def prism(points, axis, a, b):
    n = len(points)
    return mesh([place(axis, p, a) for p in points] + [place(axis, p, b) for p in points],
                [list(range(n)), list(range(n, 2 * n))] + [[i, (i + 1) % n, n + (i + 1) % n, n + i] for i in range(n)])


def pillow(points, axis, a, b, r, segs=4):
    """A prism with its two rims rounded. The corners of the outline need a radius of at least r."""
    turns = [90 * i / segs for i in range(segs + 1)]
    rings = [(a + r * (1 - sin(t)), r * (1 - cos(t))) for t in reversed(turns)] + [(b - r * (1 - sin(t)), r * (1 - cos(t))) for t in turns]
    rings.sort()
    m = loft([[place(axis, p, along) for p in offset(points, -d)] for along, d in rings])
    if not sound(m):
        raise ValueError(f"pillow: a corner is tighter than {r}, near {min(points, key=lambda p: p[0])}")
    return m


def frame(points, inner, axis, a, b):
    """What is between two outlines with the same number of points."""
    n = len(points)
    rings = [place(axis, p, d) for d in (a, b) for loop in (points, inner) for p in loop]
    pairs = [(0, 1), (1, 3), (3, 2), (2, 0)]
    return mesh(rings, [[u * n + i, u * n + (i + 1) % n, v * n + (i + 1) % n, v * n + i] for u, v in pairs for i in range(n)])


def ring(points, t, axis, a, b):
    """The outline and a line t inside it."""
    return frame(points, offset(points, -t), axis, a, b)


def loft(rings, closed=False):
    """Through rings of 3D points, all with the same number of them."""
    n, k = len(rings[0]), len(rings)
    faces = [[j * n + i, j * n + (i + 1) % n, (j + 1) % k * n + (i + 1) % n, (j + 1) % k * n + i] for j in range(k if closed else k - 1) for i in range(n)]
    return mesh([p for r in rings for p in r], faces + ([] if closed else [list(range(n)), list(range((k - 1) * n, k * n))]))


def turned(points, segs=32, axis="x", at=(0, 0, 0)):
    """An outline of (along the axis, radius), closed, turned round the axis."""
    n = len(points)
    solid = [i for i, p in enumerate(points) if p[1] < 1e-6]
    b, m = bmesh.new(), bpy.data.meshes.new("m")
    tips = {i: b.verts.new(turn(axis, points[i][0], 0, 0)) for i in solid}
    rows = [[tips.get(i) or b.verts.new(turn(axis, points[i][0], points[i][1], 360 * s / segs)) for i in range(n)] for s in range(segs)]
    for s in range(segs):
        for i in range(n):
            loop = [rows[s][i], rows[s][(i + 1) % n], rows[(s + 1) % segs][(i + 1) % n], rows[(s + 1) % segs][i]]
            loop = [v for k, v in enumerate(loop) if v not in loop[:k]]
            if len(loop) > 2:
                b.faces.new(loop)
    bmesh.ops.recalc_face_normals(b, faces=b.faces)
    b.to_mesh(m)
    b.free()
    return move(m, *at)


def turn(axis, along, r, angle):
    c, s = r * cos(angle), r * sin(angle)
    return {"x": (along, c, s), "y": (s, along, c), "z": (c, s, along)}[axis]


def cyl(r, h, axis="z", at=(0, 0, 0), segs=24, edge=0.0):
    """Centred. edge rounds the rims."""
    e = min(edge, r * 0.9, h * 0.45)
    side = [(-h / 2, r), (h / 2, r)] if e <= 0 else [(-h / 2, r - e), (-h / 2 + e * 0.3, r - e * 0.3), (-h / 2 + e, r), (h / 2 - e, r), (h / 2 - e * 0.3, r - e * 0.3), (h / 2, r - e)]
    return turned([(-h / 2, 0), *side, (h / 2, 0)], segs, axis, at)


def pipe(ro, ri, h, axis="z", at=(0, 0, 0), segs=24):
    return turned([(-h / 2, ri), (-h / 2, ro), (h / 2, ro), (h / 2, ri)], segs, axis, at)


def ball(r, at=(0, 0, 0), segs=16, scale=(1, 1, 1)):
    b, m = bmesh.new(), bpy.data.meshes.new("m")
    bmesh.ops.create_uvsphere(b, u_segments=segs, v_segments=segs // 2, radius=r)
    b.to_mesh(m)
    b.free()
    m.transform(Matrix.Translation(at) @ Matrix.Diagonal((*scale, 1)))
    return m


def torus(R, r, at=(0, 0, 0), axis="z", segs=32, sides=10):
    return turned([(r * sin(a), R + r * cos(a)) for a in np.linspace(0, 360, sides, endpoint=False)], segs, axis, at)


def box(sx, sy, sz, at=(0, 0, 0), r=0.0, segs=2):
    x, y, z = sx / 2, sy / 2, sz / 2
    m = mesh([(i * x, j * y, k * z) for i in SIDES for j in SIDES for k in SIDES], [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)])
    if r > 0:
        m = bevel(m, (lambda *_: True, min(r, 0.49 * min(sx, sy, sz))), segs=segs)
    return move(m, *at)


def tube(points, r, segs=12, bend=0.0, flat=1.0):
    """A round bar along the points. bend rounds its corners. flat squeezes it upwards."""
    p = [Vector(q) for q in points]
    if bend > 0:
        path = [p[0]]
        for a, b, c in zip(p, p[1:], p[2:]):
            u, v = a - b, c - b
            d = min(bend, u.length * 0.49, v.length * 0.49)
            s, e = b + u.normalized() * d, b + v.normalized() * d
            path += [s.lerp(b, t).lerp(b.lerp(e, t), t) for t in np.linspace(0, 1, 6)]
        p = path + [p[-1]]
    ways = [(b - a).normalized() for a, b in zip(p, p[1:])]
    ways = [ways[0]] + [(a + b).normalized() for a, b in zip(ways, ways[1:])] + [ways[-1]]
    side = ways[0].orthogonal().normalized() if abs(ways[0].z) > 0.99 else ways[0].cross(Vector((0, 0, 1))).normalized()
    rings, last = [], ways[0]
    for i, (q, way) in enumerate(zip(p, ways)):
        side = (last.rotation_difference(way) @ side).normalized()
        up, last = way.cross(side), way
        wide = 1.0 if i in (0, len(p) - 1) else 1 / max(0.5, math.cos((p[i] - p[i - 1]).angle(p[i + 1] - p[i]) / 2))
        rings.append([q + side * (r * cos(360 * k / segs) * wide) + up * (r * flat * sin(360 * k / segs)) for k in range(segs)])
    return loft(rings)


def dish(r, depth):
    """The mirror of a headlamp, from its rim inwards, for turned()."""
    return [(depth * 0.56, 0), (depth * 0.56, 0.3 * r), (depth * 0.34, 0.78 * r), (0.0, r), (-0.002, 1.10 * r), (0.004, 1.10 * r), (depth, 0.4 * r), (depth, 0)]


def outwards(m):
    """With every face looking out."""
    b = bmesh.new()
    b.from_mesh(m)
    bmesh.ops.recalc_face_normals(b, faces=b.faces)
    b.to_mesh(m)
    b.free()
    return m


def on_slope(points, base, top, a, b, flip=1):
    """An outline of (x, distance up the slope), or two of them for what is in between, on a sloping plane, from a to b above it."""
    way = Vector((0, top[0] - base[0], top[1] - base[1])).normalized()
    side = Vector((flip, 0, 0))
    m = prism(points, "z", a, b) if not isinstance(points, tuple) else frame(*points, "z", a, b)
    out = side.cross(way)
    m.transform(Matrix(((side.x, way.x, out.x, 0), (side.y, way.y, out.y, base[0]), (side.z, way.z, out.z, base[1]), (0, 0, 0, 1))))
    return m


def move(m, x=0, y=0, z=0):
    m.transform(Matrix.Translation((x, y, z)))
    return m


def rot(m, x=0, y=0, z=0):
    m.transform(Matrix.Rotation(rad(z), 4, "Z") @ Matrix.Rotation(rad(y), 4, "Y") @ Matrix.Rotation(rad(x), 4, "X"))
    return m


def copy(m):
    return m.copy()


def mirrored(m):
    """The one on the other side, across X."""
    n = m.copy()
    n.transform(Matrix.Diagonal((-1, 1, 1, 1)))
    n.flip_normals()
    return n


def both(*many):
    return [n for m in many for n in (m, mirrored(m))]


def each(many):
    return [n for m in many for n in (each(m) if isinstance(m, (list, tuple)) else [m])]


def merged(many):
    """Several solids in one mesh, without joining them. Lists of solids may hold lists."""
    b, m = bmesh.new(), bpy.data.meshes.new("m")
    for n in each(many):
        b.from_mesh(n)
    b.to_mesh(m)
    b.free()
    return m


# --- Cutting and rounding


def solve(m, operation, others):
    a, b = bpy.data.objects.new("a", m), bpy.data.objects.new("b", others)
    for o in (a, b):
        scene.collection.objects.link(o)
    change = a.modifiers.new("cut", "BOOLEAN")
    change.operation, change.object = operation, b
    for solver in ("MANIFOLD", "EXACT"):
        change.solver = solver
        result = bpy.data.meshes.new_from_object(a.evaluated_get(bpy.context.evaluated_depsgraph_get()))
        if result.polygons and (solver == "EXACT" or closed(result)):
            break
    for o in (a, b):
        bpy.data.objects.remove(o)
    return result


def sound(m):
    """No face folds over itself: the fast solver sometimes joins the faces round a hole or an arch in a way that fills it."""
    m.calc_loop_triangles()
    count = len(m.loop_triangles)
    small, owner = np.empty(count, np.float32), np.empty(count, np.int32)
    m.loop_triangles.foreach_get("area", small)
    m.loop_triangles.foreach_get("polygon_index", owner)
    whole = np.empty(len(m.polygons), np.float32)
    m.polygons.foreach_get("area", whole)
    return bool((np.abs(np.bincount(owner, small, len(whole)) - whole) < 1e-4).all())


def closed(m):
    b = bmesh.new()
    b.from_mesh(m)
    good = all(e.is_manifold for e in b.edges)
    b.free()
    return good


def cut(m, *tools):
    for t in tools:
        for one in t if isinstance(t, (list, tuple)) else [t]:
            m = solve(m, "DIFFERENCE", one)
    return m


def common(m, *tools):
    for t in tools:
        m = solve(m, "INTERSECT", t)
    return m


def union(m, *tools):
    for t in tools:
        for one in t if isinstance(t, (list, tuple)) else [t]:
            m = solve(m, "UNION", one)
    return m


def bevel(m, *rules, segs=3, above=20):
    """Rounds edges. Each rule is (which(middle, direction), width); the first that fits an edge counts."""
    widest = max(w for _, w in rules)
    b, m = bmesh.new(), clean(m)
    b.from_mesh(m)
    weight = b.edges.layers.float.new("bevel_weight_edge")
    for e in b.edges:
        if len(e.link_faces) == 2 and e.calc_face_angle(0) > rad(above):
            middle, way = (e.verts[0].co + e.verts[1].co) / 2, (e.verts[1].co - e.verts[0].co).normalized()
            e[weight] = next((w / widest for which, w in rules if which(middle, way)), 0)
    b.to_mesh(m)
    b.free()
    o = bpy.data.objects.new("a", m)
    scene.collection.objects.link(o)
    change = o.modifiers.new("round", "BEVEL")
    change.limit_method, change.width, change.segments = "WEIGHT", widest, segs
    change.offset_type, change.use_clamp_overlap, change.miter_outer = "OFFSET", True, "MITER_SHARP"
    result = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    bpy.data.objects.remove(o)
    for name in ("bevel_weight_edge",):
        if name in result.attributes:
            result.attributes.remove(result.attributes[name])
    return result


def area(m):
    m.calc_loop_triangles()
    return sum(t.area for t in m.loop_triangles)


def clean(m, flat=0.5, keep=False):
    """Without the points and edges that booleans leave on flat faces. keep: not the edges marked as seams."""
    b = bmesh.new()
    b.from_mesh(m)
    bmesh.ops.remove_doubles(b, verts=b.verts, dist=1e-5)
    plain, tidy = bpy.data.meshes.new("m"), bpy.data.meshes.new("m")
    b.to_mesh(plain)
    bmesh.ops.dissolve_limit(b, angle_limit=rad(flat), verts=b.verts, edges=b.edges, delimit={"SEAM"} if keep else set())
    b.to_mesh(tidy)
    b.free()
    # Joining the faces round a hole sometimes fills the hole. Then the faces stay as they were.
    before = area(plain)
    return tidy if abs(area(tidy) - before) < 1e-4 * max(1, before) else plain


def grid(m, x=(), y=(), z=()):
    """More points, along planes, so that the mesh can bend. In triangles first: cutting a face with a bay in it may bridge the bay."""
    b = bmesh.new()
    b.from_mesh(m)
    bmesh.ops.remove_doubles(b, verts=b.verts, dist=1e-5)
    bmesh.ops.triangulate(b, faces=[f for f in b.faces if len(f.verts) > 4], ngon_method="EAR_CLIP")
    for i, spots in enumerate((x, y, z)):
        way = Vector([float(k == i) for k in range(3)])
        for s in spots:
            cut_ = bmesh.ops.bisect_plane(b, geom=[*b.verts, *b.edges, *b.faces], dist=1e-5, plane_co=way * s, plane_no=way)["geom_cut"]
            for e in cut_:
                if isinstance(e, bmesh.types.BMEdge):
                    e.seam = True
    m = bpy.data.meshes.new("m")
    b.to_mesh(m)
    b.free()
    return clean(m, keep=True)


def lined(m, outline, half):
    """Marks what is inside a cabin (its outline on the YZ plane, its half width), so that part() gives it a lining and not paint."""
    def holds(y, z):
        return sum((a[1] > z) != (b[1] > z) and y < (b[0] - a[0]) * (z - a[1]) / (b[1] - a[1]) + a[0] for a, b in zip(outline, outline[1:] + outline[:1])) % 2

    m = clean(m)
    m.attributes.new("lined", "INT", "FACE").data.foreach_set("value", [int(abs(p.center.x) < half and bool(holds(p.center.y, p.center.z))) for p in m.polygons])
    return m


def steps(a, b, size):
    n = max(1, round((b - a) / size))
    return [a + (b - a) * i / n for i in range(n + 1)]


def normals(m, sharp=32):
    """Soft across small angles, weighted by area, so that a rounded edge does not bend the light on the flat beside it."""
    m.polygons.foreach_set("use_smooth", [True] * len(m.polygons))
    m.set_sharp_from_angle(angle=rad(sharp))
    o = bpy.data.objects.new("a", m)
    scene.collection.objects.link(o)
    change = o.modifiers.new("soft", "WEIGHTED_NORMAL")
    change.keep_sharp, change.weight = True, 100
    done = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh()
    result = np.empty(len(done.loops) * 3, np.float32)
    done.corner_normals.foreach_get("vector", result)
    o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh_clear()
    bpy.data.objects.remove(o)
    return result.reshape(-1, 3)


def smooth(v, a, b):
    """0 up to a, 1 from b, soft in between. Also with a > b."""
    t = np.clip((v - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def table(v, *pairs):
    """A smooth line through (where, value) pairs."""
    x, y = np.array([p[0] for p in pairs], float), np.array([p[1] for p in pairs], float)
    h, d = np.diff(x), np.diff(y) / np.diff(x)
    slope = np.zeros(len(x))
    for i in range(1, len(x) - 1):
        if d[i - 1] * d[i] > 0:
            a, b = 2 * h[i] + h[i - 1], h[i] + 2 * h[i - 1]
            slope[i] = (a + b) / (a / d[i - 1] + b / d[i])
    slope[0], slope[-1] = d[0], d[-1]
    v = np.clip(v, x[0], x[-1])
    i = np.clip(np.searchsorted(x, v, side="right") - 1, 0, len(h) - 1)
    t = (v - x[i]) / h[i]
    return y[i] * (1 + 2 * t) * (1 - t) ** 2 + slope[i] * h[i] * t * (1 - t) ** 2 + y[i + 1] * t * t * (3 - 2 * t) + slope[i + 1] * h[i] * t * t * (t - 1)


class Bend:
    """Gives the straight drawing its curves: how(x, y, z) is where each point goes."""

    def __init__(self, how, x=(), y=(), z=()):
        self.how, self.planes = how, (x, y, z)

    def point(self, x, y, z):
        return tuple(float(v[0]) for v in self.how(*(np.array([float(v)]) for v in (x, y, z))))

    def __call__(self, m, sharp=32, fine=True):
        if isinstance(m, (list, tuple)):
            m = merged(m)
        m = grid(m, *self.planes) if fine else m
        soft = normals(m, sharp)
        spots = np.empty(len(m.vertices) * 3, np.float32)
        m.vertices.foreach_get("co", spots)
        spots = spots.reshape(-1, 3).astype(float)
        e = 1e-4
        here = np.stack(self.how(*spots.T), 1)
        # The light has to follow the curve itself, not the little flat faces: normals go through the bend as well.
        jacobian = np.stack([(np.stack(self.how(*(spots + np.eye(3)[i] * e).T), 1) - np.stack(self.how(*(spots - np.eye(3)[i] * e).T), 1)) / (2 * e) for i in range(3)], 2)
        corner = np.empty(len(m.loops), np.int32)
        m.loops.foreach_get("vertex_index", corner)
        turned_ = np.linalg.solve(np.transpose(jacobian, (0, 2, 1))[corner], soft[..., None])[..., 0]
        m.vertices.foreach_set("co", here.astype(np.float32).ravel())
        m.update()
        m.normals_split_custom_set((turned_ / np.linalg.norm(turned_, axis=1, keepdims=True)).tolist())
        m["bent"] = 1
        return m


# --- Finishes. bake.py paints them by the first word of their name. Colours as on a screen.
FINISHES = {
    "carpaint_white": dict(color=(0.86, 0.87, 0.87), rough=0.22),
    "carpaint_yellow": dict(color=(0.93, 0.62, 0.05), rough=0.24),
    "carpaint_black": dict(color=(0.045, 0.045, 0.050), rough=0.28),
    "carpaint_orange": dict(color=(0.86, 0.33, 0.04), rough=0.30),
    "paint_orange": dict(color=(0.76, 0.28, 0.04), rough=0.42),
    "paint_white": dict(color=(0.80, 0.80, 0.78), rough=0.4),
    "paint_drum": dict(color=(0.80, 0.80, 0.78), rough=0.4),
    "paint_yellow": dict(color=(0.88, 0.60, 0.06), rough=0.40),
    "paint_dark": dict(color=(0.17, 0.175, 0.18), rough=0.5),
    "paint_decal": dict(color=(0.06, 0.06, 0.065), rough=0.45),
    "paint_grey": dict(color=(0.42, 0.44, 0.45), rough=0.45),
    "paint_red": dict(color=(0.66, 0.065, 0.050), rough=0.38),
    "paint_blue": dict(color=(0.16, 0.30, 0.42), rough=0.45),
    "plastic_blue": dict(color=(0.12, 0.33, 0.52), rough=0.5),
    "plastic_pale": dict(color=(0.80, 0.83, 0.84), rough=0.45),
    "concrete_grey": dict(color=(0.60, 0.59, 0.565), rough=0.88),
    "concrete_fresh": dict(color=(0.47, 0.465, 0.45), rough=0.55),
    "wood_pine": dict(color=(0.72, 0.59, 0.42), rough=0.8),
    "wood_plank": dict(color=(0.58, 0.47, 0.35), rough=0.85),
    "fabric_sack": dict(color=(0.74, 0.70, 0.62), rough=0.85),
    "metal_galvanised": dict(color=(0.56, 0.58, 0.60), metal=0.85, rough=0.45),
    "metal_zinc": dict(color=(0.62, 0.62, 0.60), metal=0.9, rough=0.35),
    "metal_black": dict(color=(0.11, 0.11, 0.115), metal=0.3, rough=0.5),
    "metal_worn": dict(color=(0.55, 0.54, 0.52), metal=0.95, rough=0.32),
    "metal_track": dict(color=(0.20, 0.175, 0.155), metal=0.6, rough=0.6),
    "metal_bucket": dict(color=(0.22, 0.18, 0.15), metal=0.6, rough=0.6),
    "metal_teeth": dict(color=(0.50, 0.48, 0.46), metal=0.95, rough=0.35),
    "metal_rusty": dict(color=(0.36, 0.25, 0.18), metal=0.6, rough=0.75),
    "metal_aluminium": dict(color=(0.78, 0.79, 0.80), metal=0.95, rough=0.28),
    "metal_rim": dict(color=(0.66, 0.67, 0.68), metal=0.75, rough=0.34),
    "metal_disc": dict(color=(0.42, 0.41, 0.40), metal=0.9, rough=0.35),
    "chrome_rod": dict(color=(0.86, 0.86, 0.86), metal=1, rough=0.10),
    "chrome_mirror": dict(color=(0.82, 0.85, 0.87), metal=1, rough=0.04),
    "rubber_tyre": dict(color=(0.115, 0.115, 0.118), rough=0.86),
    "trim_black": dict(color=(0.085, 0.086, 0.090), rough=0.52),
    "tyre_road": dict(color=(0.095, 0.095, 0.098), rough=0.84),
    "rubber_seal": dict(color=(0.075, 0.075, 0.08), rough=0.6),
    "plastic_black": dict(color=(0.155, 0.158, 0.165), rough=0.6),
    "plastic_gloss": dict(color=(0.05, 0.05, 0.055), rough=0.18),
    "plastic_plate": dict(color=(0.85, 0.85, 0.83), rough=0.4),
    "plastic_dash": dict(color=(0.17, 0.175, 0.185), rough=0.7),
    "plastic_lining": dict(color=(0.36, 0.36, 0.37), rough=0.8),
    "trim_cable": dict(color=(0.085, 0.085, 0.09), rough=0.55),
    "trim_cable_orange": dict(color=(0.86, 0.23, 0.04), rough=0.55),
    "plastic_orange": dict(color=(0.93, 0.25, 0.03), rough=0.5),
    "fabric_seat": dict(color=(0.20, 0.21, 0.225), rough=0.9),
    "fabric_tarp": dict(color=(0.16, 0.22, 0.20), rough=0.85),
    "reflect_white": dict(color=(0.92, 0.92, 0.90), rough=0.3),
    "reflect_orange": dict(color=(0.96, 0.36, 0.03), rough=0.3),
    "reflect_red": dict(color=(0.75, 0.04, 0.03), rough=0.3),
    "stripe_red_white": dict(color=(0.80, 0.05, 0.03), rough=0.3),
    "stripe_yellow_black": dict(color=(0.93, 0.62, 0.02), rough=0.35),
    "wood_mat": dict(color=(0.66, 0.54, 0.39), rough=0.8),
    "earth_rubble": dict(color=(0.34, 0.31, 0.275), rough=0.95),
    "earth_soil": dict(color=(0.43, 0.32, 0.225), rough=0.95),
    "earth_gravel": dict(color=(0.50, 0.48, 0.45), rough=0.95),
    "earth_asphalt": dict(color=(0.27, 0.262, 0.252), rough=0.92),
    "earth_mix": dict(color=(0.175, 0.170, 0.165), rough=0.80),
    "earth_stone": dict(color=(0.50, 0.47, 0.43), rough=0.95),
    "glass_clear": dict(color=(0.10, 0.13, 0.13), rough=0.05, alpha=0.42),
    "glass_amber": dict(color=(1.0, 0.57, 0.02), rough=0.05, alpha=0.50),
    "glass_red": dict(color=(0.80, 0.012, 0.010), rough=0.05, alpha=0.48),
    "glass_lens": dict(color=(0.75, 0.80, 0.82), rough=0.04, alpha=0.14),
    "fabric_navy": dict(color=(0.115, 0.145, 0.205), rough=0.92),
    "fabric_grey": dict(color=(0.40, 0.42, 0.44), rough=0.9),
    "fabric_orange": dict(color=(0.98, 0.36, 0.05), rough=0.8),
    "fabric_lime": dict(color=(0.76, 0.93, 0.14), rough=0.8),
    "fabric_khaki": dict(color=(0.50, 0.44, 0.33), rough=0.92),
    "fabric_denim": dict(color=(0.20, 0.28, 0.40), rough=0.92),
    "fabric_sky": dict(color=(0.42, 0.55, 0.68), rough=0.9),
    "fabric_glove": dict(color=(0.56, 0.47, 0.33), rough=0.9),
    "fabric_hair_grey": dict(color=(0.42, 0.40, 0.38), rough=0.85),
    "fabric_hair_black": dict(color=(0.035, 0.030, 0.028), rough=0.8),
    "fabric_hair": dict(color=(0.085, 0.060, 0.045), rough=0.85),
    "fabric_paper": dict(color=(0.90, 0.90, 0.87), rough=0.9),
    "skin_tan": dict(color=(0.70, 0.52, 0.41), rough=0.52),
    "skin_brown": dict(color=(0.47, 0.32, 0.235), rough=0.52),
    "skin_olive": dict(color=(0.60, 0.43, 0.32), rough=0.52),
    "skin_dark": dict(color=(0.31, 0.20, 0.145), rough=0.5),
    "skin_lips": dict(color=(0.55, 0.33, 0.28), rough=0.45),
    "skin_eye": dict(color=(0.86, 0.84, 0.81), rough=0.2),
    "skin_iris": dict(color=(0.10, 0.065, 0.045), rough=0.12),
    "rubber_boot": dict(color=(0.22, 0.175, 0.135), rough=0.75),
    "plastic_white": dict(color=(0.88, 0.88, 0.86), rough=0.32),
    "shell_yellow": dict(color=(0.94, 0.74, 0.06), rough=0.32),
    "shell_blue": dict(color=(0.10, 0.26, 0.55), rough=0.3),
    "shell_orange": dict(color=(0.93, 0.33, 0.04), rough=0.3),
    "shell_white": dict(color=(0.88, 0.88, 0.86), rough=0.32),
    "plastic_yellow": dict(color=(0.94, 0.74, 0.06), rough=0.4),
    "plastic_red": dict(color=(0.70, 0.07, 0.05), rough=0.4),
    "wood_handle": dict(color=(0.70, 0.54, 0.36), rough=0.55),
    # The thin sheet that shows damage to a pavement. ground.py paints it.
    "sheet": dict(color=(0.3, 0.3, 0.3), rough=0.9),
    # Far versions: one flat colour for what is glass, lamp or cloth up close.
    "glass_dark": dict(color=(0.12, 0.14, 0.15), rough=0.08),
    "glass_far": dict(color=(0.36, 0.38, 0.39), rough=0.2),
    "lamp_far": dict(color=(0.55, 0.57, 0.58), rough=0.1, glow=(0.40, 0.39, 0.36)),
    "fabric_far": dict(color=(0.95, 0.62, 0.42), rough=0.8),
    "lamp_head": dict(color=(0.97, 0.97, 0.95), rough=0.1, glow=(0.95, 0.93, 0.86)),
    "lamp_tail": dict(color=(0.58, 0.015, 0.02), rough=0.12, glow=(0.30, 0.0, 0.0)),
    "lamp_stop": dict(color=(0.80, 0.03, 0.02), rough=0.12, glow=(0.62, 0.02, 0.01)),
    "lamp_white": dict(color=(0.88, 0.88, 0.88), rough=0.12),
    "lamp_amber": dict(color=(0.93, 0.42, 0.03), rough=0.14, glow=(0.42, 0.27, 0.03)),
    "lamp_red": dict(color=(0.75, 0.01, 0.01), rough=0.10, glow=(0.95, 0.02, 0.01)),
    "lamp_wand": dict(color=(0.95, 0.36, 0.03), rough=0.25, glow=(0.95, 0.50, 0.06)),
    "lamp_dark": dict(color=(0.62, 0.30, 0.03), rough=0.10, glow=(0, 0, 0)),
    "lamp_beacon": dict(color=(0.96, 0.56, 0.04), rough=0.10, glow=(0.98, 0.64, 0.12)),
}


def linear(color):
    return tuple(c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4 for c in color)


def finish(name):
    if name in bpy.data.materials:
        return bpy.data.materials[name]
    given, m = FINISHES[name], bpy.data.materials.new(name)
    m.use_nodes = True
    values = m.node_tree.nodes["Principled BSDF"].inputs
    values["Base Color"].default_value = (*linear(given["color"]), 1)
    values["Metallic"].default_value, values["Roughness"].default_value = given.get("metal", 0), given["rough"]
    values["Alpha"].default_value = given.get("alpha", 1)
    if "alpha" in given:
        m.surface_render_method = "BLENDED"
    if "glow" in given:
        values["Emission Color"].default_value, values["Emission Strength"].default_value = (*linear(given["glow"]), 1), 1
    return m


carrier = [None]


def carried_by(joint):
    """The parts from here on go with this joint of the machine (see moves.py), or with none."""
    carrier[0] = joint


def facing(m, point, way, marks):
    """A lamp or its lens, with what the painter needs to draw its optics: a point on its axis, the way it looks, and how many ribs go round it. Rings and points of light are drawn on its face.
    From 1000 on, the rest is how many columns of light points go round it. From 2000 on, points of light lie on its face, so many millimetres apart, and there are no rings. 3000 is smooth, like a bulb."""
    for name, v in (("_AXIS", Vector(point)), ("_WAY", Vector(way).normalized() * marks)):
        m.attributes.new(name, "FLOAT_VECTOR", "POINT").data.foreach_set("vector", list(v) * len(m.vertices))
    return m


def part(name, look, *many, sharp=32, at=None, detail=1.0, wipe=None, moves=None):
    """Adds a named part to the model. at: where its copies stand, as matrices. They share one piece of the texture.
    detail: how much of the texture it gets, next to the others. wipe: for glass, the (x, y, z, reach) of each wiper.
    moves: the joint it goes with, if not the one of carried_by. "" is none. A list has one for each copy."""
    m = merged(many) if len(many) > 1 or isinstance(many[0], (list, tuple)) else many[0]
    if "bent" not in m:
        m = clean(m, 0.05)
        m.normals_split_custom_set(normals(m, sharp).tolist())
    m.validate()
    if look.startswith("skin") and "_TINT" not in m.attributes:
        m.attributes.new("_TINT", "FLOAT_VECTOR", "POINT").data.foreach_set("vector", [1.0] * 3 * len(m.vertices))
    m.materials.clear()
    m.materials.append(finish(look))
    inside = [0] * len(m.polygons)
    if "lined" in m.attributes:
        m.attributes["lined"].data.foreach_get("value", inside)
        m.materials.append(finish("plastic_lining"))
    m.polygons.foreach_set("material_index", inside)
    for i, matrix in enumerate(at or [Matrix()]):
        o = bpy.data.objects.new(name if at is None else f"{name}_{i}", m)
        o.matrix_world = matrix
        o["detail"] = detail
        joint = carrier[0] if moves is None else moves if isinstance(moves, str) else moves[i]
        if joint:
            o["moves"] = joint
        if wipe:
            o["wipe"] = [float(v) for one in wipe for v in one]
        if at and len(at) > 1:
            o["twin"] = name
        scene.collection.objects.link(o)


def letters(text, height, depth=0.0025):
    """Words as a thin solid on the XZ plane, read from -Y, centred, in B612, the free font of the app."""
    line = bpy.data.curves.new("t", "FONT")
    line.body, line.size, line.extrude, line.resolution_u = text, height / 0.73, depth / 2, 1
    line.align_x, line.align_y = "CENTER", "CENTER"
    line.font = bpy.data.fonts.load(os.path.join(os.path.dirname(os.path.abspath(__file__)), "../node_modules/@fontsource/b612/files/b612-latin-700-normal.woff2"), check_existing=True)
    o = bpy.data.objects.new("t", line)
    scene.collection.objects.link(o)
    m = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    bpy.data.objects.remove(o)
    b = bmesh.new()
    b.from_mesh(m)
    bmesh.ops.remove_doubles(b, verts=b.verts, dist=1e-5)
    b.to_mesh(m)
    b.free()
    m.materials.clear()
    return rot(m, 90)


def save():
    path = sys.argv[1]
    bpy.ops.object.select_all(action="SELECT")
    count = sum(len(o.data.polygons) for o in scene.objects)
    bpy.ops.export_scene.gltf(filepath=path, export_format="GLB", export_yup=True, export_normals=True, export_extras=True, export_attributes=True)
    spun(path)
    print("MADE", len(scene.objects), "parts", count, "faces")
    sys.stdout.flush()
    os._exit(0)
