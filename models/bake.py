"""One model, from Sculta's GLB files to glTF for MSFS 2020.

Usage: python bake.py <exporter addons folder> <output folder> <name> <texture size> <lod0.glb> <lod2.glb> <lod3.glb>
Runs in Blender's Python module (bpy 4.5), with no window.

LOD0 gets one painted texture set: worn paint, dirt, rust, reflective tape. LOD1 is LOD0 with fewer faces and the
same textures. LOD2 and LOD3 are their own simple meshes, coloured by a tiny palette. The part of a material's name
before the first "_" picks how it is painted (see KINDS).
"""
import faulthandler
import json
import math
import os
import re
import shutil
import sys
import time
import traceback

import bpy
import bmesh  # only there once bpy is
import numpy as np
from bpy_extras.mesh_utils import mesh_linked_uv_islands
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import device  # noqa: E402
from moves import BONES, GROUND, follow, followed  # noqa: E402
from pieces import drop_hidden, shells  # noqa: E402

faulthandler.dump_traceback_later(900, exit=True)


def leave(code):
    sys.stdout.flush()
    sys.stderr.flush()
    os._exit(code)  # bpy may hang on a normal exit


def fail(kind, problem, trace):
    traceback.print_exception(kind, problem, trace)
    leave(1)


sys.excepthook = fail
addons, out, name, size, *files = sys.argv[1:]
size = int(size)
os.makedirs(out, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
context = bpy.context

# How each kind of surface ages, from 0 to about 1. wear: chipped edges. rust: streaks. dust: pale, dry, on top and low down.
# grime: dark grease in the corners. mud: lumps thrown up from the ground. streak: what the rain drags down.
# dent: how far the plate is from flat, in metres. grain: how uneven the colour is.
KINDS = {
    "paint": dict(wear=0.9, rust=0.5, dust=0.70, grime=1.0, mud=0.8, streak=1.45, dent=0.0026, grain=0.13),
    "carpaint": dict(wear=0.10, dust=0.30, grime=0.65, mud=0.35, streak=0.35, dent=0.0004, grain=0.03),  # cars and cabs: washed now and then
    "metal": dict(wear=0.25, rust=0.45, dust=0.62, grime=1.0, mud=0.8, streak=0.5, grain=0.16),
    "chrome": dict(dust=0.18, grime=0.7, grain=0.02),
    "rubber": dict(dust=0.85, mud=1.0, grain=0.12),
    "tyre": dict(dust=0.42, mud=0.32, grain=0.10),  # of what stays on the pavement
    "plastic": dict(wear=0.2, dust=0.65, grime=0.8, mud=0.5, streak=0.5, dent=0.0006, grain=0.08),
    "trim": dict(wear=0.06, dust=0.30, grime=0.5, mud=0.22, streak=0.3, dent=0.0004, grain=0.05),  # bumpers and steps of a car that is washed
    "shell": dict(wear=0.10, dust=0.35, grime=0.35, mud=0.10, streak=0.15, dent=0.0002, grain=0.04),  # hard hats
    "reflect": dict(dust=0.45, grime=0.5, mud=0.3, streak=0.4, grain=0.03),
    "stripe": dict(wear=0.35, dust=0.55, grime=0.6, mud=0.4, streak=0.5, grain=0.04),
    "concrete": dict(dust=0.2, grime=0.7, mud=0.5, streak=0.9, grain=0.25),
    "earth": dict(grime=0.5, grain=0.5),
    "fabric": dict(dust=0.24, grime=0.4, mud=0.3, grain=0.10),
    "skin": dict(grain=0.05),
    "wood": dict(dust=0.45, grime=0.8, mud=0.4, streak=0.3, grain=0.30),
    "glass": dict(dust=0.25),
    "lamp": dict(dust=0.12, grime=0.35),
}
DUST, MUD, GREASE = ((0.27, 0.225, 0.165), (0.38, 0.33, 0.26)), ((0.105, 0.072, 0.044), (0.185, 0.135, 0.088)), (0.030, 0.026, 0.022)
NEAR_LIMIT = 44_000  # vertices of LOD1. The exporter splits some more, and each machine gets a slightly different number.
# Second colour and width in metres of the diagonal stripes.
STRIPES = {"red": ((0.85, 0.85, 0.83), 0.14), "orange": ((0.85, 0.85, 0.83), 0.15), "yellow": ((0.02, 0.02, 0.02), 0.12)}
# Bands painted round a turned shell: where its axis starts, how many degrees it leans, where the bands start and end along it, the turn in
# degrees for each metre, the first one's place in degrees from the top, how many there are, their width and their colour.
WOUND = {"drum": ((0, -1.02, 2.07), 12.0, (0.30, 4.58), 50.0, 20.0, 3, 0.34, (0.47, 0.072, 0.021))}


def load(path):
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=path, merge_vertices=True)
    parts = [o for o in set(bpy.data.objects) - before if o.type == "MESH"]
    for o in parts:
        o.data = o.data.copy()  # instances share a mesh, and each needs its own place in the texture
        matrix = o.matrix_world.copy()
        o["place"] = [list(row) for row in matrix]
        o.parent = None
        o.data.transform(matrix)
        if matrix.determinant() < 0:
            o.data.flip_normals()
        o.matrix_world.identity()
    for o in set(bpy.data.objects) - before - set(parts):
        bpy.data.objects.remove(o)
    return parts


def looks_at(o):
    """Round lamps and panels of light whose model did not say which way they look (see facing in shape.py): the way they are thinnest."""
    b = bmesh.new()
    b.from_mesh(o.data)
    b.verts.ensure_lookup_table()
    axis, way = np.zeros((len(b.verts), 3), np.float32), np.zeros((len(b.verts), 3), np.float32)
    for faces in shells(b):
        ids = sorted({v.index for f in faces for v in f.verts})
        spots = np.array([b.verts[i].co for i in ids])
        middle = (spots.max(0) + spots.min(0)) / 2
        size_, ways = np.linalg.eigh(np.cov((spots - middle).T))
        long = [np.ptp((spots - middle) @ w) for w in ways.T]
        panel = o.data.materials[0].name.startswith("lamp_led")
        if panel or (len(ids) >= 16 and long[1] > 0.84 * long[2] and long[0] < 0.75 * long[1] and long[2] > 0.045):
            axis[ids], way[ids] = middle, ways[:, 0] * (2014 if panel else 48)
    b.free()
    for name_, values in (("_AXIS", axis), ("_WAY", way)):
        o.data.attributes.new(name_, "FLOAT_VECTOR", "POINT").data.foreach_set("vector", values.ravel())


def look(material):
    shader = next(n for n in material.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    value = lambda key: shader.inputs[key].default_value  # noqa: E731
    strength = value("Emission Strength")
    return dict(color=tuple(value("Base Color"))[:3], metal=value("Metallic"), rough=value("Roughness"), alpha=value("Alpha"),
                glow=tuple(c * min(strength, 1) for c in tuple(value("Emission Color"))[:3]))


def join(parts):
    bpy.ops.object.select_all(action="DESELECT")
    for o in parts:
        o.select_set(True)
    context.view_layer.objects.active = parts[0]
    if len(parts) > 1:
        bpy.ops.object.join()
    return context.view_layer.objects.active


def corners(mesh):
    """Each triangle's place in space and in the texture."""
    mesh.calc_loop_triangles()
    loops = np.empty(len(mesh.loop_triangles) * 3, np.int32)
    mesh.loop_triangles.foreach_get("loops", loops)
    verts = np.empty(len(mesh.loop_triangles) * 3, np.int32)
    mesh.loop_triangles.foreach_get("vertices", verts)
    uv = np.empty(len(mesh.loops) * 2, np.float32)
    mesh.uv_layers[0].data.foreach_get("uv", uv)
    place = np.empty(len(mesh.vertices) * 3, np.float32)
    mesh.vertices.foreach_get("co", place)
    return place.reshape(-1, 3)[verts].reshape(-1, 3, 3), uv.reshape(-1, 2)[loops].reshape(-1, 3, 2)


SKY = [Vector((math.cos(a) * math.cos(h), math.sin(a) * math.cos(h), math.sin(h))) for h, n in ((-0.12, 8), (0.30, 8), (0.80, 6), (1.35, 3)) for a in (2 * math.pi * (i + h) / n for i in range(n))]


def unwrap_people(o):
    """Once more, and better, for clothes and skin. They come with their places before the pose, arms out and without folds. There they open along the sides, like a pattern
    for sewing: one piece for the front and one for the back."""
    mesh = o.data
    if "_FLAT" not in mesh.attributes:
        return
    place, flat = np.empty(len(mesh.vertices) * 3, np.float32), np.empty(len(mesh.vertices) * 3, np.float32)
    mesh.vertices.foreach_get("co", place)
    mesh.attributes["_FLAT"].data.foreach_get("vector", flat)
    known = np.abs(flat.reshape(-1, 3)).sum(1) > 0
    mesh.vertices.foreach_set("co", np.where(np.repeat(known, 3), flat, place))
    mesh.update()
    b = bmesh.new()
    b.from_mesh(mesh)
    b.faces.ensure_lookup_table()
    ours = np.array([all(known[v.index] for v in f.verts) for f in b.faces])
    pairs = np.array([(e.link_faces[0].index, e.link_faces[1].index) for e in b.edges if len(e.link_faces) == 2 and ours[e.link_faces[0].index] and ours[e.link_faces[1].index]])
    pairs = np.concatenate([pairs, pairs[:, ::-1]])
    count = np.maximum(np.bincount(pairs[:, 0], minlength=len(ours)), 1)
    ahead = np.array([f.normal.y for f in b.faces])
    for _ in range(24):  # so that an ear or a hem does not change sides
        ahead = 0.4 * ahead + 0.6 * np.bincount(pairs[:, 0], weights=ahead[pairs[:, 1]], minlength=len(ours)) / count
    side = ahead > 0
    for _ in range(3):  # a few faces on their own go to the other side
        seen = set()
        for f in b.faces:
            if f.index in seen or not ours[f.index]:
                continue
            group, todo = [], [f]
            seen.add(f.index)
            while todo:
                g = todo.pop()
                group.append(g.index)
                for near in (x for e in g.edges for x in e.link_faces):
                    if near.index not in seen and side[near.index] == side[g.index]:
                        seen.add(near.index)
                        todo.append(near)
            if len(group) < 60:
                side[group] = ~side[group]
    for e in b.edges:
        e.seam = len(e.link_faces) == 2 and side[e.link_faces[0].index] != side[e.link_faces[1].index]
    for f in b.faces:
        f.select_set(False)
    for f in b.faces:
        if ours[f.index]:
            f.select_set(True)
    b.to_mesh(mesh)
    b.free()
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_mode(type="FACE")
    bpy.ops.uv.unwrap(method="ANGLE_BASED", margin=0)
    bpy.ops.object.mode_set(mode="OBJECT")
    b = bmesh.new()
    b.from_mesh(mesh)
    b.faces.ensure_lookup_table()
    layer = b.loops.layers.uv.active
    # A triangle that is nearly a line may throw its point far away, over the other pieces. It comes back to where its neighbours are.
    for _ in range(4):
        rate = np.array([max(((c[layer].uv - c.link_loop_next[layer].uv).length / max(1e-5, (c.vert.co - c.link_loop_next.vert.co).length)) for c in f.loops) if ours[f.index] else 0 for f in b.faces])
        usual = np.median(rate[ours])
        wild = rate > 4 * usual
        if not wild.any():
            break
        for i in np.flatnonzero(wild):
            for c in b.faces[i].loops:
                near = [x[layer].uv for x in c.vert.link_loops if not wild[x.face.index] and side[x.face.index] == side[i]]
                if near:
                    c[layer].uv = near[0]
                else:
                    good = [x[layer].uv for e in c.vert.link_edges for x in e.other_vert(c.vert).link_loops if not wild[x.face.index] and side[x.face.index] == side[i]]
                    if good:
                        c[layer].uv = sum(good, good[0] * 0) / len(good)
    b.to_mesh(mesh)
    b.free()
    mesh.vertices.foreach_set("co", place)
    mesh.update()


def share_out(o):
    """More texture for small pieces, which have the detail, and less for long plain ones such as a boom.
    Much less for what hardly anybody sees: under the chassis, inside a tank, between two wheels."""
    b = bmesh.new()
    b.from_mesh(o.data)
    b.faces.ensure_lookup_table()
    layer, detail = b.loops.layers.uv.active, b.faces.layers.float["detail"]
    tree, seen = BVHTree.FromBMesh(b), {}
    for island in mesh_linked_uv_islands(o.data):
        faces = sorted((b.faces[i] for i in island), key=lambda f: -f.calc_area())[:5]
        free = most = 0
        for f in faces:
            ways = [w for w in SKY if w.dot(f.normal) > 0.05]
            spot = f.calc_center_median() + f.normal * 0.002
            area = f.calc_area()
            free += area * sum(tree.ray_cast(spot, w, 12)[0] is None for w in ways) / 12
            most += area
        share = min(1.0, free / max(1e-9, most) / 0.40)
        seen.update(dict.fromkeys(island, 0.32 + 0.68 * share * share * (3 - 2 * share)))
    for faces in shells(b):
        spots = np.array([v.co for f in faces for v in f.verts])
        size_ = min(2.0, max(0.6, (0.9 / max(1e-3, (spots.max(0) - spots.min(0)).max())) ** 0.5))
        for f in faces:
            scale = size_ * f[detail] * seen[f.index]
            for corner in f.loops:
                corner[layer].uv *= scale
    b.to_mesh(o.data)
    b.free()


def pack(o):
    """Fits the pieces in the texture as large as they go. Small and hidden things may have less room than the rest."""
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.uv.select_all(action="SELECT")
    bpy.ops.uv.pack_islands(rotate=True, rotate_method="CARDINAL", margin_method="FRACTION", margin=2.4 / size, shape_method="CONCAVE")
    bpy.ops.object.mode_set(mode="OBJECT")


def widen(o, least=3.0):
    """Wires, blades and rims may be thinner than a pixel, and would take the colour of their neighbour. Gives each piece a few pixels."""
    mesh = o.data
    uv = np.empty(len(mesh.loops) * 2, np.float32)
    mesh.uv_layers[0].data.foreach_get("uv", uv)
    uv, found = uv.reshape(-1, 2), 0
    for island in mesh_linked_uv_islands(mesh):
        loops = np.concatenate([np.arange(mesh.polygons[i].loop_start, mesh.polygons[i].loop_start + mesh.polygons[i].loop_total) for i in island])
        spots = uv[loops]
        middle, extent = (spots.max(0) + spots.min(0)) / 2, spots.max(0) - spots.min(0)
        if extent.min() * size < least:
            found += 1
            uv[loops] = middle + (spots - middle) * np.where(extent > 0, np.maximum(1, least / size / np.maximum(extent, 1e-9)), 1)
    mesh.uv_layers[0].data.foreach_set("uv", uv.ravel())
    return found


def uv_report(o):
    space, flat = corners(o.data)
    area = np.linalg.norm(np.cross(space[:, 1] - space[:, 0], space[:, 2] - space[:, 0]), axis=1) / 2
    a, b = flat[:, 1] - flat[:, 0], flat[:, 2] - flat[:, 0]
    used = np.abs(a[:, 0] * b[:, 1] - a[:, 1] * b[:, 0]) / 2
    ok = area > 1e-7
    density = np.sqrt(used[ok] / area[ok]) * size
    order = np.argsort(density)
    share = np.cumsum(area[ok][order]) / area[ok].sum()
    low, middle, high = (density[order][np.searchsorted(share, s)] for s in (0.05, 0.5, 0.95))
    return dict(filled=round(float(used.sum()), 2), pixels_per_metre=round(float(middle)), finest_to_coarsest=round(float(high / low), 1))


class Paint:
    """The painted look of one material, as shader nodes whose result can be baked one channel at a time."""

    def __init__(self, material, floor, reach, wipes=None):
        self.tree = material.node_tree
        self.given = look(material)
        base = re.sub(r"\.\d{3}$", "", material.name)
        kind, _, rest = base.partition("_")
        if kind not in KINDS:
            raise ValueError(f"{name}: no such kind of material: {base}")
        self.kind, self.rest, self.how, self.floor, self.reach = kind, rest, KINDS[kind], floor, reach
        self.tree.nodes.clear()
        self.build() if wipes is None else self.dirty_glass(wipes)

    def node(self, type_, **settings):
        n = self.tree.nodes.new(type_)
        for key, value in settings.items():
            setattr(n, key, value)
        return n

    def link(self, value, socket):
        if isinstance(value, bpy.types.NodeSocket):
            self.tree.links.new(value, socket)
        elif isinstance(value, tuple) and len(value) == 3 and socket.type == "RGBA":
            socket.default_value = (*value, 1)
        else:
            socket.default_value = value

    def math(self, op, a, b=0.0, c=0.0, clamp=False):
        n = self.node("ShaderNodeMath", operation=op, use_clamp=clamp)
        for value, socket in zip((a, b, c), n.inputs):
            self.link(value, socket)
        return n.outputs[0]

    def mix(self, factor, a, b):
        n = self.node("ShaderNodeMix", data_type="RGBA")
        for value, socket in ((factor, n.inputs[0]), (a, n.inputs[6]), (b, n.inputs[7])):
            self.link(value, socket)
        return n.outputs[2]

    def blend(self, factor, a, b):
        n = self.node("ShaderNodeMix", data_type="FLOAT")
        for value, socket in ((factor, n.inputs[0]), (a, n.inputs[2]), (b, n.inputs[3])):
            self.link(value, socket)
        return n.outputs[0]

    def ramp(self, value, low, high):
        n = self.node("ShaderNodeMapRange", interpolation_type="SMOOTHSTEP")
        for v, socket in zip((value, low, high), n.inputs):
            self.link(v, socket)
        return n.outputs[0]

    def noise(self, scale, detail=4.0, stretch=(1, 1, 1), rough=0.62):
        place = self.node("ShaderNodeMapping")
        self.link(self.position, place.inputs[0])
        place.inputs[3].default_value = stretch
        n = self.node("ShaderNodeTexNoise")
        self.link(place.outputs[0], n.inputs["Vector"])
        n.inputs["Scale"].default_value, n.inputs["Detail"].default_value, n.inputs["Roughness"].default_value = scale, detail, rough
        return n.outputs[0]

    def spread(self, value, low, high, amount=1.0):
        return self.math("MULTIPLY", self.ramp(value, low, high), amount)

    def vector(self, op, a, b=None, scale=None, out=0):
        n = self.node("ShaderNodeVectorMath", operation=op)
        for value, socket in ((a, n.inputs[0]), (b, n.inputs[1]), (scale, n.inputs[3])):
            if value is None:
                continue
            if isinstance(value, bpy.types.NodeSocket):
                self.link(value, socket)
            else:
                socket.default_value = value
        return n.outputs[out]

    def optics(self):
        """What is moulded in the lens of a lamp, and the points of light behind it, where its part says which way it looks (see facing in shape.py).
        Gives how deep a spot is in a groove, whether it is a point of light, whether the lamp has any of this, whether it has points of light, and how far its surface stands out, in metres."""
        m, v = self.math, self.vector
        given = [self.node("ShaderNodeAttribute", attribute_name=n).outputs["Vector"] for n in ("_AXIS", "_WAY")]
        marks = v("LENGTH", given[1], out=1)
        way, rel = v("NORMALIZE", given[1]), v("SUBTRACT", self.position, given[0])
        dot = lambda a, b: v("DOT_PRODUCT", a, b, out=1)  # noqa: E731
        high = dot(rel, way)
        flat = v("SUBTRACT", rel, v("SCALE", way, scale=high))
        u = v("NORMALIZE", v("CROSS_PRODUCT", way, (0.001, 0.0, 1.0)))
        w = v("CROSS_PRODUCT", way, u)
        a, b, far = dot(rel, u), dot(rel, w), v("LENGTH", flat, out=1)
        turn = m("DIVIDE", m("ARCTAN2", b, a), 2 * math.pi)
        front = self.ramp(m("ABSOLUTE", dot(self.node("ShaderNodeNewGeometry").outputs["Normal"], way)), 0.50, 0.72)
        side = m("SUBTRACT", 1.0, front)
        column, panel = m("MULTIPLY", m("GREATER_THAN", marks, 999), m("LESS_THAN", marks, 1999)), m("GREATER_THAN", marks, 1999)
        moulded = m("MULTIPLY", m("LESS_THAN", marks, 999), m("GREATER_THAN", marks, 0.5))
        saw = lambda x: m("MULTIPLY", m("ABSOLUTE", m("SUBTRACT", m("FRACT", m("ADD", x, 50.0)), 0.5)), 2.0)  # noqa: E731
        ribs, rings = saw(m("MULTIPLY", turn, marks)), saw(m("DIVIDE", far, 0.0075))
        groove = m("MULTIPLY", moulded, m("ADD", m("MULTIPLY", ribs, side), m("MULTIPLY", rings, front)))

        def points(x, y, wide):
            """Round spots in the middle of square cells."""
            off = lambda q: m("SUBTRACT", m("FRACT", m("ADD", q, 50.0)), 0.5)  # noqa: E731
            return m("SUBTRACT", 1.0, self.ramp(m("SQRT", m("ADD", m("MULTIPLY", off(x), off(x)), m("MULTIPLY", off(y), off(y)))), wide * 0.6, wide))

        pitch = m("DIVIDE", m("SUBTRACT", marks, 2000), 1000)
        lights = [m("MULTIPLY", m("MULTIPLY", moulded, front), points(m("DIVIDE", a, 0.0135), m("DIVIDE", b, 0.0135), 0.30)),
                  m("MULTIPLY", m("MULTIPLY", column, side), points(m("MULTIPLY", turn, m("SUBTRACT", marks, 1000)), m("DIVIDE", high, 0.0115), 0.40)),
                  m("MULTIPLY", m("MULTIPLY", panel, front), points(m("DIVIDE", a, pitch), m("DIVIDE", b, pitch), 0.42))]
        spot = m("MAXIMUM", m("MAXIMUM", lights[0], lights[1]), lights[2])
        # A rib is as high as a quarter of its width. Far out on the face it gets lower, as the rings of a real one do.
        height = m("SUBTRACT", m("MULTIPLY", spot, 0.0010), m("MULTIPLY", groove, m("ADD", m("MULTIPLY", side, m("MINIMUM", 0.0030, m("DIVIDE", m("MULTIPLY", far, 1.5), m("MAXIMUM", marks, 1)))), m("MULTIPLY", front, 0.0011))))
        return groove, spot, m("GREATER_THAN", marks, 0.5), m("LESS_THAN", marks, 2999), height

    def near(self, distance, samples):
        """How open a place is: 1 in the clear, 0 in a corner."""
        n = self.node("ShaderNodeAmbientOcclusion", samples=samples, only_local=False)
        n.inputs["Distance"].default_value = distance
        return n.outputs["AO"]

    def build(self):
        given, how, m = self.given, {**dict.fromkeys(("wear", "rust", "dust", "grime", "mud", "streak", "dent", "grain"), 0.0), **KINDS[self.kind]}, self.math
        geometry = self.node("ShaderNodeNewGeometry")
        self.position = geometry.outputs["Position"]
        x = self.node("ShaderNodeSeparateXYZ")
        self.link(self.position, x.inputs[0])
        x, y, z = x.outputs
        if plan["spins"]:
            # Where it stands in the machine, also while it is away from it.
            x = m("SUBTRACT", x, m("MULTIPLY", m("ROUND", m("DIVIDE", x, AWAY)), AWAY))
            place = self.node("ShaderNodeCombineXYZ")
            for value, socket in zip((x, y, z), place.inputs):
                self.link(value, socket)
            self.position = place.outputs[0]
        up = self.node("ShaderNodeSeparateXYZ")
        self.link(geometry.outputs["Normal"], up.inputs[0])
        up = up.outputs[2]
        side = m("SUBTRACT", 1.0, m("ABSOLUTE", up), clamp=True)
        each = geometry.outputs["Random Per Island"]

        # Corners and edges are slow to find: baked first, on their own, and read from that picture by the rest.
        bevel = self.node("ShaderNodeBevel", samples=4)
        bevel.inputs["Radius"].default_value = 0.008
        dot = self.node("ShaderNodeVectorMath", operation="DOT_PRODUCT")
        self.link(geometry.outputs["Normal"], dot.inputs[0])
        self.link(bevel.outputs[0], dot.inputs[1])
        found = self.node("ShaderNodeCombineColor")
        for value, socket in zip((self.near(0.40, 3), self.near(0.055, 2), self.ramp(m("SUBTRACT", 1.0, dot.outputs["Value"]), 0.01, 0.12)), found.inputs):
            self.link(value, socket)
        self.shade = found.outputs[0]
        kept, apart = self.node("ShaderNodeTexImage", image=shade_picture), self.node("ShaderNodeSeparateColor")
        self.link(kept.outputs[0], apart.inputs[0])
        ao, tight, edge = apart.outputs
        corner = m("SUBTRACT", 1.0, tight)

        broad, fine = self.noise(0.9, 8), self.noise(38, 5)
        # On a wall dirt lies in upright smears, on a floor in patches.
        mid = self.blend(side, self.noise(6.5, 10, rough=0.68), self.noise(1, 10, (11, 11, 2.4), 0.68))
        if self.kind in ("paint", "carpaint", "stripe", "plastic"):
            # Nothing outdoors keeps the pure colour of the tin.
            grey = sum(given["color"]) / 3
            given = {**given, "color": tuple((c * 0.90 + grey * 0.10) * 0.93 for c in given["color"])}
        base = given["color"]
        color, rough, metal, height = base, given["rough"], given["metal"], m("MULTIPLY", fine, 0.0005)
        if self.kind == "stripe":
            other, width = STRIPES[self.rest.split("_")[0]]
            band = m("FRACT", m("DIVIDE", m("ADD", m("ADD", x, y), z), width * 2))
            color = self.mix(m("GREATER_THAN", band, 0.5), color, other)
        if self.kind == "paint" and self.rest in WOUND:
            foot, lean, (start, end), turn, first, many, width, other = WOUND[self.rest]
            c, s = math.cos(math.radians(lean)), math.sin(math.radians(lean))
            flat = self.node("ShaderNodeSeparateXYZ")
            self.link(geometry.outputs["Normal"], flat.inputs[0])
            across = lambda v, o: (m("SUBTRACT", v[0], o[0]), m("SUBTRACT", m("MULTIPLY", m("SUBTRACT", v[2], o[2]), c), m("MULTIPLY", m("SUBTRACT", v[1], o[1]), s)))  # noqa: E731
            (u, h), (nu, nh) = across((x, y, z), foot), across(flat.outputs, (0, 0, 0))
            along = m("ADD", m("MULTIPLY", m("SUBTRACT", y, foot[1]), c), m("MULTIPLY", m("SUBTRACT", z, foot[2]), s))
            angle = m("SUBTRACT", m("MULTIPLY", m("ARCTAN2", u, h), 180 / math.pi), m("ADD", m("MULTIPLY", m("SUBTRACT", along, start), turn), first))
            off = m("ABSOLUTE", m("SUBTRACT", m("FRACT", m("ADD", m("DIVIDE", angle, 360 / many), 50.5)), 0.5))
            reach = m("MULTIPLY", m("MULTIPLY", off, 2 * math.pi / many), m("SQRT", m("ADD", m("MULTIPLY", u, u), m("MULTIPLY", h, h))))
            inside = m("MULTIPLY", m("GREATER_THAN", along, start), m("LESS_THAN", along, end))
            outer = m("GREATER_THAN", m("ADD", m("MULTIPLY", u, nu), m("MULTIPLY", h, nh)), 0.0)
            color = self.mix(m("MULTIPLY", m("MULTIPLY", inside, outer), m("LESS_THAN", reach, width / 2)), color, other)
        if self.kind in ("stripe", "reflect"):
            # The cells of microprismatic sheeting.
            cells = self.node("ShaderNodeTexVoronoi", feature="DISTANCE_TO_EDGE")
            self.link(self.position, cells.inputs["Vector"])
            cells.inputs["Scale"].default_value, cells.inputs["Randomness"].default_value = 28, 0.05
            color = self.mix(m("MULTIPLY", m("LESS_THAN", cells.outputs[0], 0.05), 0.20), color, (0.35, 0.35, 0.35))
        if self.kind == "metal" and "galvanised" in self.rest:
            flakes = self.node("ShaderNodeTexVoronoi")
            self.link(self.position, flakes.inputs["Vector"])
            flakes.inputs["Scale"].default_value = 45
            tint = self.node("ShaderNodeSeparateColor")
            self.link(flakes.outputs["Color"], tint.inputs[0])
            color = self.mix(m("MULTIPLY", tint.outputs[0], 0.35), color, tuple(c * 0.62 for c in base))
            rough = m("ADD", rough, m("MULTIPLY", m("SUBTRACT", tint.outputs[0], 0.5), 0.22))
        if self.kind == "concrete":
            height = m("MULTIPLY", self.noise(22, 9), 0.006)
        if self.kind == "earth":
            # Clods, gravel and dust: dark and damp in the hollows, pale and dry on top.
            clods, grit = self.noise(7, 10), self.node("ShaderNodeTexVoronoi")
            self.link(self.position, grit.inputs["Vector"])
            grit.inputs["Scale"].default_value = 26
            tint = self.node("ShaderNodeSeparateColor")
            self.link(grit.outputs["Color"], tint.inputs[0])
            height = m("ADD", m("MULTIPLY", clods, 0.06), m("MULTIPLY", m("SUBTRACT", 0.6, grit.outputs["Distance"]), 0.012))
            color = self.mix(self.spread(clods, 0.30, 0.62), tuple(c * 0.42 for c in base), tuple(min(1, c * 1.25) for c in base))
            color = self.mix(self.spread(tint.outputs[0], 0.72, 0.92, 0.6), color, tuple(min(1, 0.6 * c + (0.025 if self.rest == "mix" else 0.16)) for c in base))
            color = self.mix(self.spread(tint.outputs[1], 0.75, 0.95, 0.5), color, tuple(c * 0.4 for c in base))
        if self.kind == "skin":
            tint = self.node("ShaderNodeAttribute", attribute_name="_TINT")
            own = self.node("ShaderNodeVectorMath", operation="MULTIPLY")
            self.link(tint.outputs["Vector"], own.inputs[0])
            own.inputs[1].default_value = base
            color = own.outputs[0]
        if self.kind == "fabric":
            height = m("ADD", m("MULTIPLY", self.noise(9, 4, (1, 1, 0.45)), 0.016), height)
        if self.kind == "wood":
            color = self.mix(self.noise(14, 6, (1, 1, 9)), color, tuple(c * 0.45 for c in base))
        if how["dent"]:
            # Plate that was bent, welded and hit. Without this every reflection is as straight as in a drawing.
            height = m("ADD", height, m("MULTIPLY", self.noise(3.2, 2, rough=0.45), how["dent"] * 2.6))

        # Uneven tone, so no surface is one flat colour and no two parts are quite the same.
        color = self.mix(self.spread(broad, 0.35, 0.68, how["grain"] * 2.2), color, tuple(c * 0.58 for c in base))
        color = self.mix(self.spread(fine, 0.45, 0.75, how["grain"]), color, tuple(min(1, c * 1.5 + 0.03) for c in base))
        if self.kind not in ("lamp", "skin", "glass"):
            color = self.mix(m("MULTIPLY", each, how["grain"] * 1.3), color, tuple(c * 0.6 for c in base))
        if self.kind not in ("lamp", "skin", "fabric", "concrete", "earth"):
            smear = m("ADD", m("MULTIPLY", m("SUBTRACT", broad, 0.5), 0.30), m("MULTIPLY", m("SUBTRACT", mid, 0.5), 0.34))
            rough = m("ADD", rough, m("MULTIPLY", smear, {"carpaint": 0.45, "chrome": 0.4}.get(self.kind, 1.0)))

        if self.kind in ("paint", "plastic"):
            # Sun and age: the top fades and goes chalky.
            faded = m("MULTIPLY", self.ramp(up, 0.2, 0.95), m("ADD", 0.22, m("MULTIPLY", broad, 0.45)))
            pale = tuple(min(1, 0.70 * c + 0.30 * (0.35 + 0.4 * sum(base) / 3)) for c in base)
            color, rough = self.mix(faded, color, pale), m("ADD", rough, m("MULTIPLY", faded, 0.30))
        if self.kind in ("paint", "carpaint", "metal", "plastic", "chrome", "stripe", "reflect"):
            # Thin scratches in three directions, only where something rubbed.
            lines = None
            for stretch in ((160, 9, 9), (9, 9, 160), (70, 70, 8)):
                line = self.ramp(self.noise(1, 2, stretch), 0.68, 0.725)
                lines = line if lines is None else m("MAXIMUM", lines, line)
            scratch = m("MULTIPLY", m("MULTIPLY", lines, self.ramp(self.noise(3.1, 5), 0.46, 0.62)), {"chrome": 0.2, "paint": 0.5, "carpaint": 0.10}.get(self.kind, 0.55))
            color = self.mix(scratch, color, tuple(min(1, c * 0.55 + 0.16) for c in base))
            rough = m("ADD", rough, m("MULTIPLY", scratch, 0.2))
            height = m("SUBTRACT", height, m("MULTIPLY", scratch, 0.0003))
        if self.kind == "metal" and self.rest in ("worn", "black", "track", "bucket", "teeth"):
            # Grease and handled steel: patches that shine and patches that do not.
            patch = self.ramp(self.noise(3.0, 8), 0.25, 0.80)
            rough = m("ADD", rough, m("MULTIPLY", m("SUBTRACT", patch, 0.5), 0.22))
            color = self.mix(m("MULTIPLY", patch, 0.35), color, tuple(c * 0.55 for c in base))
        if self.kind == "rubber":
            # Grey, dry rubber with darker, scrubbed patches.
            color = self.mix(self.spread(mid, 0.35, 0.65, 0.6), color, (0.028, 0.027, 0.026))
        if how["wear"]:
            worn = m("ADD", m("MULTIPLY", edge, 0.55), m("MULTIPLY", self.noise(16, 8), 0.75))
            chips = m("MULTIPLY", m("MULTIPLY", self.ramp(worn, 0.64, 0.72), how["wear"]), m("MULTIPLY", self.ramp(edge, 0.05, 0.4), self.ramp(broad, 0.42, 0.60)))
            under = (0.20, 0.185, 0.17) if self.kind in ("paint", "carpaint", "metal") else tuple(c * 0.6 + 0.1 for c in base)
            if self.kind == "paint":
                # Stones leave small pits, and each chip has a rim of primer and rust around the bare metal.
                pits = m("MULTIPLY", self.ramp(self.noise(48, 3), 0.685, 0.73), self.spread(broad, 0.45, 0.62, how["wear"]))
                chips = m("MAXIMUM", chips, pits)
                rim = m("MULTIPLY", self.ramp(worn, 0.57, 0.66), self.ramp(edge, 0.05, 0.4))
                color = self.mix(m("MULTIPLY", m("MAXIMUM", rim, pits), 0.75), color, (0.17, 0.068, 0.028))
            color, rough = self.mix(chips, color, under), self.blend(chips, rough, 0.55)
            metal = self.blend(chips, metal, 0.7 if self.kind in ("paint", "carpaint", "metal") else 0.0)
            height = m("SUBTRACT", height, m("MULTIPLY", chips, 0.0012))
        if how["rust"]:
            streak = self.noise(7, 6, (3.5, 3.5, 0.35))
            rust = m("ADD", self.spread(corner, 0.20, 0.7, 0.8), m("MULTIPLY", edge, 0.5))
            rust = m("MULTIPLY", m("MULTIPLY", self.ramp(streak, 0.53, 0.68), rust), how["rust"] * 1.7, clamp=True)
            color = self.mix(rust, color, self.mix(fine, (0.085, 0.030, 0.012), (0.24, 0.088, 0.028)))
            rough, metal = self.blend(rust, rough, 0.9), self.blend(rust, metal, 0.05)
        if how["streak"]:
            # Rain drags the dirt down the sides: narrow lines inside wide, soft ones.
            narrow, wide = self.ramp(self.noise(1, 4, (30, 30, 0.8)), 0.50, 0.70), self.ramp(self.noise(1, 5, (7, 7, 0.6)), 0.42, 0.72)
            run = m("MULTIPLY", m("ADD", m("MULTIPLY", narrow, 0.55), m("MULTIPLY", wide, 0.45)), m("MULTIPLY", side, m("ADD", 0.35, m("MULTIPLY", broad, 0.9))))
            run = m("MULTIPLY", run, 0.62 * how["streak"], clamp=True)
            color, rough = self.mix(run, color, tuple(c * 0.36 + 0.022 for c in base)), m("ADD", rough, m("MULTIPLY", run, 0.35))

        if self.kind in ("paint", "plastic", "stripe"):
            # Grease that dripped and dried, and rubs from chains, boots and shovels.
            drips = m("MULTIPLY", self.ramp(self.noise(1, 3, (17, 17, 1.6)), 0.63, 0.68), m("MULTIPLY", side, self.ramp(broad, 0.46, 0.60)))
            rubs = m("MULTIPLY", self.ramp(self.noise(1, 6, (3, 3, 13), 0.75), 0.60, 0.66), self.ramp(self.noise(1.7, 5), 0.52, 0.62))
            color, rough = self.mix(m("MULTIPLY", drips, 0.65), color, (0.032, 0.026, 0.020)), self.blend(drips, rough, 0.45)
            color, rough = self.mix(m("MULTIPLY", rubs, 0.35), color, tuple(c * 0.45 + 0.05 for c in base)), self.blend(rubs, rough, 0.75)
        low = lambda a, b: m("SUBTRACT", 1.0, self.ramp(m("ADD", z, m("MULTIPLY", m("SUBTRACT", broad, 0.5), -1.3 * self.reach)), self.floor + a * self.reach, self.floor + b * self.reach))  # noqa: E731
        if how["dust"]:
            film = m("ADD", self.spread(mid, 0.40, 0.68, 0.16), self.spread(fine, 0.35, 0.75, 0.08))
            settled = m("MULTIPLY", self.ramp(up, 0.30, 0.92), m("ADD", 0.18, self.spread(m("ADD", m("MULTIPLY", broad, 0.5), m("MULTIPLY", mid, 0.5)), 0.38, 0.62, 0.62)))
            kept = m("MULTIPLY", self.spread(corner, 0.10, 0.55, 0.55), self.ramp(up, -0.35, 0.35))
            dust = m("ADD", m("ADD", film, settled), m("ADD", kept, m("MULTIPLY", low(0.0, 1.5), m("ADD", 0.25, m("MULTIPLY", mid, 0.65)))))
            if self.kind == "rubber":
                # What the ground presses into the tread and dries on the walls.
                dust = m("ADD", dust, self.spread(corner, 0.05, 0.45, 0.9))
            dust = m("MULTIPLY", dust, how["dust"], clamp=True)
            color, rough, metal = self.mix(dust, color, self.mix(mid, *DUST)), self.blend(dust, rough, 0.95), self.blend(dust, metal, 0.0)
        if how["grime"]:
            # Old oil and dirt where no brush gets to: around bolts, in gaps, under ribs.
            dark = m("ADD", self.spread(corner, 0.30, 0.80, 0.85), m("MULTIPLY", self.spread(corner, 0.04, 0.40, 0.45), self.ramp(broad, 0.25, 0.60)))
            dark = m("MULTIPLY", dark, how["grime"], clamp=True)
            color, rough, metal = self.mix(dark, color, GREASE if self.kind != "earth" else tuple(c * 0.3 for c in base)), self.blend(dark, rough, 0.78), self.blend(dark, metal, 0.0)
        if how["mud"]:
            lumps = m("ADD", m("ADD", m("MULTIPLY", mid, 0.55), m("MULTIPLY", fine, 0.35)), m("MULTIPLY", corner, 0.10))
            mud = m("MULTIPLY", self.ramp(m("ADD", lumps, m("MULTIPLY", low(0.05, 1.35), 0.22)), 0.625, 0.68), low(0.45, 1.7))
            mud = m("MULTIPLY", mud, how["mud"], clamp=True)
            color, rough, metal = self.mix(mud, color, self.mix(self.noise(16, 6), *MUD)), self.blend(mud, rough, 0.96), self.blend(mud, metal, 0.0)
            height = m("ADD", height, m("MULTIPLY", mud, m("ADD", 0.0015, m("MULTIPLY", fine, 0.003))))
        if self.kind == "metal" and self.rest in ("track", "bucket", "teeth"):
            # What digs and rolls polishes its edges, whatever sticks to the rest.
            shine = m("MULTIPLY", self.ramp(edge, 0.10, 0.55), self.ramp(self.noise(9, 6), 0.30, 0.55))
            color, rough, metal = self.mix(shine, color, (0.42, 0.39, 0.36)), self.blend(shine, rough, 0.34), self.blend(shine, metal, 0.95)
        if self.kind not in ("lamp", "glass"):
            # Light hardly gets into a seam, and the simulator does not know that when the sun is on it.
            color = self.mix(self.spread(corner, 0.25, 0.95, 0.45), color, (0.006, 0.005, 0.005))

        channels = self.node("ShaderNodeCombineColor")
        for value, socket in zip((ao, m("MAXIMUM", rough, 0.05), metal), channels.inputs):
            self.link(value, socket)
        glow = given["glow"]
        if self.kind == "lamp" and max(glow):
            # What is moulded in the lens. A lamp that does not say which way it looks has fine upright and level ribs, like the lamps at the back of a car.
            groove, spot, drawn, dotted, out_ = self.optics()
            saw = lambda q, wide: m("MULTIPLY", m("ABSOLUTE", m("SUBTRACT", m("FRACT", m("ADD", m("DIVIDE", q, wide), 500.0)), 0.5)), 2.0)  # noqa: E731
            plain = m("MAXIMUM", saw(m("ADD", x, y), 0.0110), m("MULTIPLY", saw(z, 0.0110), 0.8))
            deep = self.blend(drawn, plain, groove)
            height = m("ADD", height, self.blend(drawn, m("MULTIPLY", plain, -0.0012), out_))
            color = self.mix(m("MULTIPLY", self.ramp(deep, 0.45, 0.95), 0.55), color, tuple(c * 0.40 for c in base))
            color = self.mix(m("MULTIPLY", spot, 0.75), color, tuple(min(1, 0.45 * c + 0.55) for c in base))
            # Bright where the light comes through, and dimmer between: it is never one flat colour.
            glow = self.mix(self.ramp(deep, 0.35, 0.95), glow, tuple(c * 0.30 for c in glow))
            glow = self.mix(m("MULTIPLY", m("MULTIPLY", drawn, dotted), m("SUBTRACT", 1.0, spot)), glow, self.mix(0.25, tuple(c * c * 0.16 for c in given["glow"]), glow))
        self.color, self.packed, self.glow = color, channels.outputs[0], glow

        bump = self.node("ShaderNodeBump")
        bump.inputs["Distance"].default_value = 1.0
        self.link(height, bump.inputs["Height"])
        self.link(bevel.outputs[0], bump.inputs["Normal"])
        self.plain = self.node("ShaderNodeBsdfDiffuse")
        self.link(bump.outputs[0], self.plain.inputs["Normal"])
        self.finish()

    def dirty_glass(self, wipes):
        """Dust on a pane, thicker near its frame, and the arcs the wipers keep clean. wipes: x, y, z and reach of each one."""
        m, given = self.math, self.given
        geometry = self.node("ShaderNodeNewGeometry")
        self.position = geometry.outputs["Position"]
        x = self.node("ShaderNodeSeparateXYZ")
        self.link(self.position, x.inputs[0])
        broad, mid, frame = self.noise(1.6, 4, rough=0.5), self.noise(7, 3, rough=0.5), m("SUBTRACT", 1.0, self.near(0.12, 6))
        runs = self.ramp(self.noise(1, 4, (22, 22, 1.2), 0.5), 0.45, 0.75)
        dust = m("ADD", self.spread(broad, 0.30, 0.75, 0.09), m("ADD", self.spread(mid, 0.40, 0.75, 0.05), self.spread(frame, 0.05, 0.60, 0.42)))
        dust = m("ADD", dust, m("MULTIPLY", runs, m("MULTIPLY", dust, 0.6)))
        sideways = self.node("ShaderNodeSeparateXYZ")
        self.link(geometry.outputs["Normal"], sideways.inputs[0])
        facing = m("SUBTRACT", 1.0, self.ramp(m("ABSOLUTE", sideways.outputs[0]), 0.6, 0.8))
        for at in wipes:
            far = self.node("ShaderNodeVectorMath", operation="DISTANCE")
            self.link(self.position, far.inputs[0])
            far.inputs[1].default_value = at[:3]
            far = far.outputs["Value"]
            inside = m("MULTIPLY", self.ramp(far, at[3] * 0.24, at[3] * 0.26), m("SUBTRACT", 1.0, self.ramp(far, at[3] * 0.985, at[3])))
            inside = m("MULTIPLY", m("MULTIPLY", inside, facing), self.ramp(x.outputs[2], at[2] + 0.02, at[2] + 0.06))
            dust = m("MULTIPLY", dust, m("SUBTRACT", 1.0, m("MULTIPLY", inside, 0.86)))
        dust = m("MULTIPLY", dust, 1.0 if self.rest.startswith("clear") else 0.45, clamp=True)
        tint, clear_, height = given["color"], 1.0 - given["alpha"], 0.0
        if self.rest in ("amber", "red"):
            # Thicker in its ribs, and paler at their edges.
            groove, _, _, _, height = self.optics()
            clear_ = self.blend(self.ramp(groove, 0.40, 1.0), clear_, clear_ * 0.35)
            tint = self.mix(m("MULTIPLY", self.ramp(groove, 0.50, 1.0), 0.60), tint, tuple(c * 0.45 for c in given["color"]))
        self.alpha = m("SUBTRACT", 1.0, m("MULTIPLY", clear_, m("SUBTRACT", 1.0, dust)))
        self.color = self.mix(m("DIVIDE", dust, self.alpha, clamp=True), tint, DUST[1])
        bump = self.node("ShaderNodeBump")
        bump.inputs["Distance"].default_value = 1.0
        if isinstance(height, bpy.types.NodeSocket):
            self.link(height, bump.inputs["Height"])
        self.plain = self.node("ShaderNodeBsdfDiffuse")
        self.link(bump.outputs[0], self.plain.inputs["Normal"])
        channels = self.node("ShaderNodeCombineColor")
        for value, socket in zip((1.0, m("ADD", 0.05, m("MULTIPLY", dust, 0.75)), 0.0), channels.inputs):
            self.link(value, socket)
        self.packed = channels.outputs[0]
        self.finish()

    def finish(self):
        self.emit = self.node("ShaderNodeEmission")
        self.out = self.node("ShaderNodeOutputMaterial")
        self.target = self.node("ShaderNodeTexImage")
        self.tree.nodes.active = self.target

    def show(self, what, image):
        self.target.image = image
        if what == "NORMAL":
            self.link(self.plain.outputs[0], self.out.inputs[0])
            return
        for old in list(self.emit.inputs[0].links):
            self.tree.links.remove(old)
        self.link(getattr(self, {"ALBEDO": "color", "COMP": "packed", "EMISSIVE": "glow", "ALPHA": "alpha", "SHADE": "shade"}[what]), self.emit.inputs[0])
        self.link(self.emit.outputs[0], self.out.inputs[0])


def picture(kind, side, color, alpha=False):
    image = bpy.data.images.new(f"OpenNOTAM_{name}_{kind}", side, side, alpha=alpha)
    image.colorspace_settings.name = "sRGB" if color else "Non-Color"
    image.filepath_raw, image.file_format = os.path.join(out, image.name + ".png"), "PNG"
    return image


def msfs_material(label, images, kind="msfs_standard", **factors):
    material = bpy.data.materials.new(label)
    material.use_nodes = True
    material.msfs_material_type = kind  # resets the values, so it comes first
    for key, value in factors.items():
        setattr(material, "msfs_" + key, value)
    for key, image in images.items():
        setattr(material, f"msfs_{key}_texture", image)
    if "emissive" in images:
        material.msfs_emissive_factor = (1, 1, 1)
    return material


# All in before Asobo's exporter is on: its import hook fails on files without extensions.
parts, *far = [load(f) for f in files]

# What moves on its own stays apart, each joint of the machine in a piece (see moves.py). Each face keeps the number of its joint.
plan = os.path.splitext(files[0])[0] + ".moves.json"
plan = json.load(open(plan)) if os.path.exists(plan) else dict(joints=[], spins=[])
JOINTS = [None, *(j["name"] for j in plan["joints"])]
for o in [o for group in (parts, *far) for o in group]:
    if o.get("moves") not in JOINTS:
        raise RuntimeError(f"{o.name} moves with {o['moves']}, which is no joint of this model")
    if JOINTS[1:]:
        o.data.attributes.new("joint", "INT", "FACE").data.foreach_set("value", [JOINTS.index(o.get("moves"))] * len(o.data.polygons))


def hold(o, bone):
    """All of it goes with one bone."""
    o.vertex_groups.clear()
    o.vertex_groups.new(name=bone).add(range(len(o.data.vertices)), 1.0, "REPLACE")


def held(o):
    """What each point follows, as groups with the names of the bones: those stay right when Blender takes triangles out."""
    given = followed(o.data)
    if not given:
        return hold(o, o.get("moves") or GROUND)
    for which, share in zip(given[0].T, given[1].T):
        for bone in np.unique(which[share > 0]):
            group = o.vertex_groups.get(JOINTS[bone + 1]) or o.vertex_groups.new(name=JOINTS[bone + 1])
            for i in np.flatnonzero((which == bone) & (share > 0)):
                group.add([int(i)], float(share[i]), "ADD")
    for name_ in BONES:
        o.data.attributes.remove(o.data.attributes[name_])


def as_bones(o):
    """The groups back into numbers, in what is exported: four for each point."""
    less = o.evaluated_get(context.evaluated_depsgraph_get())
    names, mesh = [JOINTS.index(g.name) - 1 for g in o.vertex_groups], bpy.data.meshes.new_from_object(less, preserve_all_data_layers=True, depsgraph=context.evaluated_depsgraph_get())
    which, share = np.zeros((len(mesh.vertices), 4), int), np.zeros((len(mesh.vertices), 4))
    for i, v in enumerate(mesh.vertices):
        for k, g in enumerate(sorted(v.groups, key=lambda g: -g.weight)[:4]):
            which[i, k], share[i, k] = names[g.group], g.weight
    if (share.sum(1) < 1e-3).any():
        raise RuntimeError(f"{o.name} has points that follow no bone")
    follow(mesh, which, share / share.sum(1, keepdims=True))
    o.modifiers.clear()
    o.vertex_groups.clear()
    o.data = mesh


BENDS = plan.get("bends", False)
if BENDS:
    for o in [o for group in (parts, *far) for o in group]:
        held(o)
AWAY = 60.0  # metres between the machine and what turns round, while they are painted


def take_sheet(group):
    """The sheet of ground.py comes with its pictures, and every version shows the same ones."""
    found = [o for o in group if o.data.materials[0].name.startswith("sheet")]
    for o in found:
        group.remove(o)
        o.hide_render = True
        spots = np.array([v.co for v in o.data.vertices])
        low, high = spots.min(0), spots.max(0)
        uv = o.data.uv_layers[0] if o.data.uv_layers else o.data.uv_layers.new()
        uv.name = "UVMap"
        for loop in o.data.loops:
            uv.data[loop.index].uv = [(spots[loop.vertex_index][k] - low[k]) / (high[k] - low[k]) for k in (0, 1)]
    return found


sheets = [take_sheet(group) for group in (parts, *far)]
for o in [o for group in far for o in group]:
    o.hide_render = True  # out of the way of the painting

# --- LOD0: unwrap and paint
for o in parts:
    if o.data.materials[0].name.startswith("lamp_") and "_WAY" not in o.data.attributes:
        looks_at(o)
LENSES = ("glass_amber", "glass_red")
clear = [o for o in parts if o.data.materials[0].name.startswith(("glass_clear", "glass_lens", *LENSES))]
solid = [o for o in parts if o not in clear]
# Wheels and the like are painted once. Their twins come back after that, with the same piece of the texture.
twins = {}
for o in solid:
    if "twin" in o:
        twins.setdefault(o["twin"], []).append(o)
twins = list(twins.values())
for i, (first, *rest) in enumerate(twins):
    first.data.attributes.new("twin", "INT", "FACE").data.foreach_set("value", [i + 1] * len(first.data.polygons))
    solid = [o for o in solid if o not in rest]
places = [[(Matrix(o["place"]) @ Matrix(first["place"]).inverted(), JOINTS.index(o.get("moves"))) for o in rest] for first, *rest in twins]
# What another piece hides now may come out of it later, so only what goes with it counts.
hidden = np.mean([drop_hidden([o for o in solid if o.get("moves") == joint]) for joint in {o.get("moves") for o in solid}])
for o in solid:
    if o.get("moves") in plan["spins"]:
        # A shadow of what stands next to it would turn with it.
        o.data.transform(Matrix.Translation((AWAY * (1 + plan["spins"].index(o["moves"])), 0, 0)))
solid = [o for o in solid if o.data.polygons]
for i, o in enumerate(solid):
    small = max(o.dimensions) < 0.07
    marks = o.data.attributes.new("small", "INT", "FACE")
    marks.data.foreach_set("value", [int(small)] * len(o.data.polygons))
    o.data.attributes.new("detail", "FLOAT", "FACE").data.foreach_set("value", [float(o.get("detail", 1)) if not o.data.materials[p.material_index].name.startswith("plastic_lining") else 0.4 for p in o.data.polygons])
body = join(solid)
for i, slot in enumerate(body.material_slots):  # copies of one material came in as .001, .002...
    original = bpy.data.materials.get(re.sub(r"\.\d{3}$", "", slot.material.name))
    slot.material = original or slot.material
bpy.ops.object.mode_set(mode="EDIT")
bpy.ops.mesh.select_all(action="SELECT")
# A steeper limit squeezes some faces, but fewer and larger pieces leave less of the texture empty.
bpy.ops.uv.smart_project(angle_limit=math.radians(55), island_margin=0.0, area_weight=0.6, correct_aspect=True, scale_to_bounds=False)
bpy.ops.object.mode_set(mode="OBJECT")
unwrap_people(body)
bpy.ops.object.mode_set(mode="EDIT")
bpy.ops.mesh.select_all(action="SELECT")
bpy.ops.uv.select_all(action="SELECT")
bpy.ops.uv.average_islands_scale()
bpy.ops.object.mode_set(mode="OBJECT")
share_out(body)
pack(body)
if widen(body):
    pack(body)

uvs = uv_report(body)
floor = min(v.co.z for v in body.data.vertices)
# Mud climbs a truck to the doors, and a cone only to its foot.
reach = min(1.0, (max(v.co.z for v in body.data.vertices) - floor) / 2.0)
used = {s.material for s in body.material_slots}
shade_picture = picture("SHADE", size, False)
paints = [Paint(m, floor, reach) for m in used]
for o in clear:
    o.hide_render = True  # it does not darken what is behind it
scene = context.scene
scene.render.engine = "CYCLES"
device.choose(scene)
scene.cycles.use_denoising = False
scene.render.bake.margin = max(4, size // 256)
scene.render.bake.use_clear = True
scene.render.bake.normal_g = "NEG_Y"  # MSFS wants DirectX normal maps
bpy.ops.object.select_all(action="DESELECT")
body.select_set(True)
context.view_layer.objects.active = body
images = {}
quick = bool(os.environ.get("QUICK"))  # for trying things out
for what, slot, samples in (("SHADE", "shade", 12), ("ALBEDO", "base_color", 4), ("COMP", "occlusion_metallic_roughness", 4), ("NORMAL", "normal", 6), ("EMISSIVE", "emissive", 1)):
    if what == "EMISSIVE" and not any(isinstance(p.glow, bpy.types.NodeSocket) or max(p.glow) > 0 for p in paints):
        continue
    images[slot] = shade_picture if what == "SHADE" else picture(what, size if what != "EMISSIVE" else size // 2, what in ("ALBEDO", "EMISSIVE"))
    for p in paints:
        p.show(what, images[slot])
    scene.cycles.samples = 1 if quick else max(1, samples // max(1, size // 1024))
    began = time.time()
    bpy.ops.object.bake(type="NORMAL" if what == "NORMAL" else "EMIT")
    print("BAKED", what, scene.cycles.samples, round(time.time() - began), "s")
    if what != "SHADE":
        images[slot].save()
images.pop("shade")

# The glass has its own small texture, with how clear it is.
panes = {}
if clear:
    wipes = [[float(v) for v in o["wipe"]][i:i + 4] for o in clear if "wipe" in o for i in range(0, len(o["wipe"]), 4)]
    coloured = any(o.data.materials[0].name.startswith(LENSES) for o in clear)
    pane = join(clear)
    pane.hide_render = False
    for slot in pane.material_slots:
        slot.material = bpy.data.materials.get(re.sub(r"\.\d{3}$", "", slot.material.name)) or slot.material
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.smart_project(angle_limit=math.radians(66), island_margin=0.004, correct_aspect=True, scale_to_bounds=False)
    bpy.ops.object.mode_set(mode="OBJECT")
    if coloured:
        # The ribs of a small lens need more of the picture than a window does.
        lens = [i for i, s in enumerate(pane.material_slots) if s.material.name.startswith(LENSES)]
        for p in pane.data.polygons:
            for i in p.loop_indices if p.material_index in lens else ():
                pane.data.uv_layers.active.data[i].uv *= 3.2
        bpy.ops.object.mode_set(mode="EDIT")
        bpy.ops.mesh.select_all(action="SELECT")
        bpy.ops.uv.select_all(action="SELECT")
        bpy.ops.uv.pack_islands(margin=0.004, rotate=True, scale=True)
        bpy.ops.object.mode_set(mode="OBJECT")
    side = max(512, size // 4)
    paints = [Paint(m, floor, reach, wipes) for m in {s.material for s in pane.material_slots}]
    for what, slot in (("ALBEDO", "base_color"), ("ALPHA", "alpha"), ("COMP", "occlusion_metallic_roughness"), *((("NORMAL", "normal"),) if coloured else ())):
        panes[slot] = picture("GLASS_" + what, side, what == "ALBEDO", what == "ALBEDO")
        for p in paints:
            p.show(what, panes[slot])
        scene.cycles.samples = 1 if quick else 6
        bpy.ops.object.bake(type="NORMAL" if what == "NORMAL" else "EMIT")
    pixels, clearness = (np.empty(side * side * 4, np.float32) for _ in range(2))
    panes["base_color"].pixels.foreach_get(pixels)
    panes.pop("alpha").pixels.foreach_get(clearness)
    pixels[3::4] = clearness[0::4]
    panes["base_color"].pixels.foreach_set(pixels)
    for image in panes.values():
        image.save()

# --- The materials MSFS sees
sys.path.insert(0, addons)
import io_scene_gltf2_msfs_2020 as msfs  # noqa: E402

msfs.register()
context.preferences.addons.new().module = "io_scene_gltf2_msfs_2020"
painted = msfs_material(f"OpenNOTAM_{name}", images)
beacon = [i for i, s in enumerate(body.material_slots) if s.material.name.startswith("lamp_beacon")]
is_beacon = [p.material_index in beacon for p in body.data.polygons]
body.data.materials.clear()
body.data.materials.append(painted)
body.data.polygons.foreach_set("material_index", [0] * len(body.data.polygons))
body.name = body.data.name = "body"


def only(source, label, keep):
    """A copy with some of the faces."""
    copy = source.copy()
    copy.data = source.data.copy()
    copy.name = copy.data.name = label
    context.collection.objects.link(copy)
    mesh = bmesh.new()
    mesh.from_mesh(copy.data)
    mesh.faces.ensure_lookup_table()
    bmesh.ops.delete(mesh, geom=[f for f, k in zip(list(mesh.faces), keep) if not k], context="FACES")
    mesh.to_mesh(copy.data)
    mesh.free()
    return copy


def with_twins(o):
    copies = []
    if twins:
        marks = np.zeros(len(o.data.polygons), np.int32)
        o.data.attributes["twin"].data.foreach_get("value", marks)
        for i, others in enumerate(places):
            for matrix, joint in others if (marks == i + 1).any() else []:
                copies.append(only(o, "twin", marks == i + 1))
                copies[-1].data.transform(matrix)
                if BENDS:
                    hold(copies[-1], JOINTS[joint])
                if "joint" in copies[-1].data.attributes:
                    copies[-1].data.attributes["joint"].data.foreach_set("value", [joint] * len(copies[-1].data.polygons))
    return join([o, *copies])


lods = [[], [], [], []]
if plan["spins"]:
    for v in body.data.vertices:
        v.co.x -= AWAY * round(v.co.x / AWAY)
body = with_twins(body)
is_beacon = [False] * len(body.data.polygons) if not any(is_beacon) else is_beacon + [False] * (len(body.data.polygons) - len(is_beacon))
if any(is_beacon):
    # Apart, so the simulator can make it flash.
    lods[0].append(only(body, "beacon", is_beacon))
    whole, body = body, only(body, "body", [not b for b in is_beacon])
    bpy.data.objects.remove(whole)
lods[0].insert(0, body)
if clear:
    pane.data.materials.clear()
    pane.data.materials.append(msfs_material(f"OpenNOTAM_{name}_Glass", panes, alpha_mode="BLEND"))
    pane.data.polygons.foreach_set("material_index", [0] * len(pane.data.polygons))
    pane.name = pane.data.name = "glass"
    lods[0].append(pane)

small = [0] * len(body.data.polygons)
body.data.attributes["small"].data.foreach_get("value", small)
# Long cables, wires and boards are simple already: with fewer faces they would be gone.
simple = [0] * len(small)
b = bmesh.new()
b.from_mesh(body.data)
for faces in shells(b):
    spots = np.array([v.co for f in faces for v in f.verts])
    if sum(len(f.verts) - 2 for f in faces) <= 40 and (spots.max(0) - spots.min(0)).max() > 0.6:
        for f in faces:
            simple[f.index] = 1
b.free()
lighter = only(body, "body.001", [not s and not k for s, k in zip(small, simple)])
if any(k and not s for s, k in zip(small, simple)):
    lods[1].append(only(body, "simple", [not s and k for s, k in zip(small, simple)]))
for piece, ratio in [(lighter, 0.34)] + [(o, 0.6) for o in lods[0][1:]]:
    if piece is not lighter:
        original, piece = piece, piece.copy()
        piece.data = original.data.copy()
        context.collection.objects.link(piece)
    less = piece.modifiers.new("less", "DECIMATE")
    less.ratio = ratio
    lods[1].append(piece)


def points_in(o):
    """How many vertices the simulator gets: one for each place, normal and spot on the texture."""
    m = o.evaluated_get(context.evaluated_depsgraph_get()).to_mesh()
    n = len(m.loops)
    spots, ways, uvs = np.empty(n, np.int32), np.empty(n * 3, np.float32), np.empty(n * 2, np.float32)
    m.loops.foreach_get("vertex_index", spots)
    m.corner_normals.foreach_get("vector", ways)
    m.uv_layers[0].data.foreach_get("uv", uvs)
    return len(np.unique(np.column_stack([spots, np.round(ways.reshape(-1, 3) * 500), np.round(uvs.reshape(-1, 2) * 16384)]), axis=0))


rest = sum(points_in(o) for o in lods[1] if o is not lighter)
for _ in range(6):
    here = points_in(lighter)
    if here + rest <= NEAR_LIMIT:
        break
    lighter.modifiers["less"].ratio *= max(0.5, 0.97 * (NEAR_LIMIT - rest) / here)

# --- LOD2 and LOD3: a small palette, one square for each material
looks = {}
for o in [o for group in far for o in group]:
    looks.setdefault(re.sub(r"\.\d{3}$", "", o.data.materials[0].name), look(o.data.materials[0]))
cells = 8
palette = {kind: np.zeros((cells * 4, cells * 4, 4), np.float32) for kind in ("ALBEDO", "EMISSIVE")}
to_srgb = lambda c: 12.92 * c if c <= 0.0031308 else 1.055 * c ** (1 / 2.4) - 0.055  # noqa: E731
for i, given in enumerate(looks.values()):
    r, c = divmod(i, cells)
    where = (slice(r * 4, r * 4 + 4), slice(c * 4, c * 4 + 4))
    # A little darker than new: the worn paint, seen from afar.
    palette["ALBEDO"][where] = [*(to_srgb(v * 0.82) for v in given["color"]), 1]
    palette["EMISSIVE"][where] = [*(to_srgb(v) for v in given["glow"]), 1]
shared = {}
for kind, slot in (("ALBEDO", "base_color"), ("EMISSIVE", "emissive")):
    if kind == "EMISSIVE" and not palette[kind][..., :3].any():
        continue
    shared[slot] = picture("FAR_" + kind, cells * 4, True)
    shared[slot].pixels.foreach_set(palette[kind].ravel())
    shared[slot].save()
simple = msfs_material(f"OpenNOTAM_{name}_Far", shared, roughness_factor=0.7, metallic_factor=0.0)
order = list(looks)
for lod, group in zip((2, 3), far):
    for o in group:
        r, c = divmod(order.index(re.sub(r"\.\d{3}$", "", o.data.materials[0].name)), cells)
        uv = o.data.uv_layers[0] if o.data.uv_layers else o.data.uv_layers.new()
        while len(o.data.uv_layers) > 1:
            o.data.uv_layers.remove(o.data.uv_layers[-1])
        uv.name = "UVMap"
        uv.data.foreach_set("uv", [(c + 0.5) / cells, (r + 0.5) / cells] * len(uv.data))
    if group:
        o = join(group)
        o.data.materials.clear()
        o.data.materials.append(simple)
        o.data.polygons.foreach_set("material_index", [0] * len(o.data.polygons))
        o.name = o.data.name = "body"
        lods[lod] = [o]

if sheets[0]:
    # MSFS calls it a decal: drawn over what is below it, as far as the picture covers it, and lit as one with it.
    images = {}
    for kind, slot in (("ALBEDO", "base_color"), ("COMP", "occlusion_metallic_roughness"), ("NORMAL", "normal")):
        target = os.path.join(out, f"OpenNOTAM_{name}_SHEET_{kind}.png")
        shutil.copy(f"{os.path.splitext(files[0])[0]}-{kind}.png", target)
        images[slot] = bpy.data.images.load(target)
        images[slot].colorspace_settings.name = "sRGB" if kind == "ALBEDO" else "Non-Color"
    look_down = msfs_material(f"OpenNOTAM_{name}_Sheet", images, "msfs_geo_decal")
    for lod, (o,) in zip((0, 1, 2, 3), (sheets[0], [sheets[0][0].copy()], *sheets[1:])):
        o.data = o.data.copy()
        if not o.users_collection:
            context.collection.objects.link(o)
        o.data.materials.clear()
        o.data.materials.append(look_down)
        o.name = o.data.name = "sheet"
        lods[lod].append(o)


def by_joint(o):
    """The pieces of an object, one for each joint: "body" stands still, and "body@boom" goes with the boom."""
    less = o.evaluated_get(context.evaluated_depsgraph_get())
    o.data = bpy.data.meshes.new_from_object(less, preserve_all_data_layers=True, depsgraph=context.evaluated_depsgraph_get())
    o.modifiers.clear()
    joints = np.zeros(len(o.data.polygons), np.int32)
    o.data.attributes["joint"].data.foreach_get("value", joints)
    label = re.sub(r"\.\d{3}$", "", o.name)
    return [only(o, label + (f"@{JOINTS[j]}" if j else ""), joints == j) for j in np.unique(joints)]


# --- Out, with Asobo's exporter
report = []
for lod, objects in enumerate(lods):
    if BENDS:
        for o in objects:
            as_bones(o)
    elif JOINTS[1:]:
        lods[lod] = objects = [piece for o in objects for piece in by_joint(o)]
    bpy.ops.object.select_all(action="DESELECT")
    for o in objects:
        o.hide_render = False
        o.select_set(True)
        for extra in ("small", "twin", "detail", "joint", "_TINT", "_FLAT", "_AXIS", "_WAY"):
            if extra in o.data.attributes:
                o.data.attributes.remove(o.data.attributes[extra])
    target = os.path.join(out, f"OpenNOTAM_{name}_LOD{lod}.gltf")
    bpy.ops.export_scene.gltf(filepath=target, export_format="GLTF_SEPARATE", use_selection=True, export_apply=True, export_yup=True, export_tangents=lod < 2 or bool(sheets[0]), export_attributes=BENDS)
    with open(target) as f:
        text = f.read()
    # Blender adds .001 to a name used in another LOD. The files are independent, so take it back.
    gltf = json.loads(re.sub(r'\.\d{3}"', '"', text))
    if "Asobo" not in gltf["asset"]["generator"]:
        raise RuntimeError("Asobo's exporter did not run")
    with open(target, "w") as f:
        json.dump(gltf, f)
    pieces = [p for m in gltf["meshes"] for p in m["primitives"]]
    report.append(dict(lod=lod, vertices=sum(gltf["accessors"][p["attributes"]["POSITION"]]["count"] for p in pieces),
                       triangles=sum(gltf["accessors"][p["indices"]]["count"] // 3 for p in pieces), materials=len(gltf["materials"])))
spots = np.array([o.matrix_world @ v.co for o in lods[0] for v in o.data.vertices])
spots = spots[spots[:, 2] < 30]  # the jib of a tower crane takes no room on the ground: nothing on an apron is that tall
extent = dict(front=-spots[:, 1].min(), back=spots[:, 1].max(), side=np.abs(spots[:, 0]).max())
print("MODEL", json.dumps(dict(name=name, size={k: round(float(v), 2) for k, v in extent.items()}, uv=uvs, hidden=round(hidden, 2), lods=report)))
leave(0)
