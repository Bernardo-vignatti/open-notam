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
import sys
import traceback

import bpy
import bmesh  # only there once bpy is
import numpy as np
from bpy_extras.mesh_utils import mesh_linked_uv_islands
from mathutils import Matrix

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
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

# How each kind of surface looks. wear: chipped edges. dirt: splashed from the ground and in the corners. rust: streaks.
KINDS = {
    "paint": dict(wear=0.9, dirt=0.75, rust=0.35, grain=0.06),
    "carpaint": dict(wear=0.12, dirt=0.42, rust=0.0, grain=0.03),  # cars and cabs: glossy, washed now and then
    "metal": dict(wear=0.25, dirt=0.6, rust=0.25, grain=0.12),
    "chrome": dict(wear=0.0, dirt=0.2, rust=0.0, grain=0.02),
    "rubber": dict(wear=0.0, dirt=0.55, rust=0.0, grain=0.10),
    "plastic": dict(wear=0.2, dirt=0.6, rust=0.0, grain=0.05),
    "reflect": dict(wear=0.0, dirt=0.35, rust=0.0, grain=0.02),
    "stripe": dict(wear=0.35, dirt=0.45, rust=0.0, grain=0.03),
    "concrete": dict(wear=0.0, dirt=0.8, rust=0.0, grain=0.22),
    "earth": dict(wear=0.0, dirt=0.3, rust=0.0, grain=0.45),
    "fabric": dict(wear=0.0, dirt=0.5, rust=0.0, grain=0.10),
    "skin": dict(wear=0.0, dirt=0.05, rust=0.0, grain=0.05),
    "wood": dict(wear=0.0, dirt=0.6, rust=0.0, grain=0.30),
    "glass": dict(wear=0.0, dirt=0.25, rust=0.0, grain=0.0),
    "lamp": dict(wear=0.0, dirt=0.05, rust=0.0, grain=0.0),
}
# Second colour and width in metres of the diagonal stripes.
STRIPES = {"red": ((0.85, 0.85, 0.83), 0.14), "orange": ((0.85, 0.85, 0.83), 0.15), "yellow": ((0.02, 0.02, 0.02), 0.12)}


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


def share_out(o):
    """More texture for small pieces, which have the detail, and less for long plain ones such as a boom."""
    b = bmesh.new()
    b.from_mesh(o.data)
    layer, detail = b.loops.layers.uv.active, b.faces.layers.float["detail"]
    for faces in shells(b):
        spots = np.array([v.co for f in faces for v in f.verts])
        size_ = min(2.0, max(0.5, (0.9 / max(1e-3, (spots.max(0) - spots.min(0)).max())) ** 0.5))
        for f in faces:
            scale = size_ * f[detail]
            for corner in f.loops:
                corner[layer].uv *= scale
    b.to_mesh(o.data)
    b.free()


def pack(o):
    """Fits the pieces in the texture as large as they go. Small and hidden things may have less room than the rest."""
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.uv.select_all(action="SELECT")
    bpy.ops.uv.pack_islands(rotate=True, rotate_method="CARDINAL", margin_method="FRACTION", margin=2.0 / size, shape_method="CONCAVE" if len(o.data.polygons) < 60_000 else "AABB")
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

    def __init__(self, material, floor):
        self.tree = material.node_tree
        self.given = look(material)
        base = re.sub(r"\.\d{3}$", "", material.name)
        kind, _, rest = base.partition("_")
        if kind not in KINDS:
            raise ValueError(f"{name}: no such kind of material: {base}")
        self.kind, self.rest, self.how, self.floor = kind, rest, KINDS[kind], floor
        self.tree.nodes.clear()
        self.build()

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

    def noise(self, scale, detail=4.0, stretch=(1, 1, 1)):
        place = self.node("ShaderNodeMapping")
        self.link(self.position, place.inputs[0])
        place.inputs[3].default_value = stretch
        n = self.node("ShaderNodeTexNoise")
        self.link(place.outputs[0], n.inputs["Vector"])
        n.inputs["Scale"].default_value, n.inputs["Detail"].default_value = scale, detail
        return n.outputs[0]

    def build(self):
        given, how, m = self.given, self.how, self.math
        geometry = self.node("ShaderNodeNewGeometry")
        self.position = geometry.outputs["Position"]
        x, y, z = self.node("ShaderNodeSeparateXYZ"), None, None
        self.link(self.position, x.inputs[0])
        x, y, z = x.outputs
        up = self.node("ShaderNodeSeparateXYZ")
        self.link(geometry.outputs["Normal"], up.inputs[0])
        up = up.outputs[2]

        bevel = self.node("ShaderNodeBevel", samples=4)
        bevel.inputs["Radius"].default_value = 0.008
        dot = self.node("ShaderNodeVectorMath", operation="DOT_PRODUCT")
        self.link(geometry.outputs["Normal"], dot.inputs[0])
        self.link(bevel.outputs[0], dot.inputs[1])
        edge = self.ramp(m("SUBTRACT", 1.0, dot.outputs["Value"]), 0.01, 0.12)
        shade = self.node("ShaderNodeAmbientOcclusion", samples=6, only_local=False)
        shade.inputs["Distance"].default_value = 0.35
        ao = shade.outputs["AO"]

        big, fine = self.noise(1.7, 6), self.noise(38, 5)
        color, rough, metal, height = given["color"], given["rough"], given["metal"], m("MULTIPLY", fine, 0.0006)
        if self.kind == "stripe":
            other, width = STRIPES[self.rest.split("_")[0]]
            band = m("FRACT", m("DIVIDE", m("ADD", m("ADD", x, y), z), width * 2))
            color = self.mix(m("GREATER_THAN", band, 0.5), color, other)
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
            color = self.mix(m("MULTIPLY", tint.outputs[0], 0.35), color, tuple(c * 0.62 for c in given["color"]))
            rough = m("ADD", rough, m("MULTIPLY", m("SUBTRACT", tint.outputs[0], 0.5), 0.22))
        if self.kind in ("concrete", "earth"):
            height = m("MULTIPLY", self.noise(22 if self.kind == "concrete" else 9, 9), 0.006 if self.kind == "concrete" else 0.05)
        if self.kind == "fabric":
            height = m("ADD", m("MULTIPLY", self.noise(9, 4, (1, 1, 0.45)), 0.016), height)
        if self.kind == "wood":
            color = self.mix(self.noise(14, 6, (1, 1, 9)), color, tuple(c * 0.45 for c in given["color"]))

        # Uneven tone, so no surface is a flat colour.
        color = self.mix(m("MULTIPLY", self.ramp(big, 0.35, 0.7), how["grain"] * 1.6), color, tuple(c * 0.55 for c in given["color"]))
        color = self.mix(m("MULTIPLY", self.ramp(fine, 0.45, 0.75), how["grain"]), color, tuple(min(1, c * 1.5 + 0.03) for c in given["color"]))
        if self.kind not in ("lamp", "skin", "fabric", "concrete", "earth"):
            rough = m("ADD", rough, m("MULTIPLY", m("SUBTRACT", big, 0.5), 0.18))

        if self.kind == "paint":
            # Sun and age: the top fades and goes chalky.
            faded = m("MULTIPLY", self.ramp(up, 0.3, 0.95), m("ADD", 0.25, m("MULTIPLY", big, 0.35)))
            pale = tuple(min(1, 0.72 * c + 0.28 * (0.35 + 0.4 * sum(given["color"]) / 3)) for c in given["color"])
            color, rough = self.mix(faded, color, pale), m("ADD", rough, m("MULTIPLY", faded, 0.22))
            # Orange peel, the fine ripple of sprayed paint.
            height = m("ADD", height, m("MULTIPLY", self.noise(130, 2), 0.00022))
        if self.kind in ("paint", "carpaint", "metal", "plastic", "chrome", "stripe", "reflect"):
            # Thin scratches in three directions, only where something rubbed.
            lines = None
            for stretch in ((160, 9, 9), (9, 9, 160), (70, 70, 8)):
                line = self.ramp(self.noise(1, 2, stretch), 0.70, 0.735)
                lines = line if lines is None else m("MAXIMUM", lines, line)
            scratch = m("MULTIPLY", m("MULTIPLY", lines, self.ramp(self.noise(3.1, 5), 0.50, 0.66)), {"chrome": 0.2, "paint": 0.32, "carpaint": 0.10}.get(self.kind, 0.5))
            color = self.mix(scratch, color, tuple(min(1, c * 0.55 + 0.16) for c in given["color"]))
            rough = m("ADD", rough, m("MULTIPLY", scratch, 0.2))
            height = m("SUBTRACT", height, m("MULTIPLY", scratch, 0.0003))
        if self.kind == "metal" and self.rest in ("worn", "black"):
            # Grease and handled steel: patches that shine and patches that do not.
            patch = self.ramp(self.noise(3.0, 8), 0.25, 0.80)
            rough = m("ADD", rough, m("MULTIPLY", m("SUBTRACT", patch, 0.5), 0.16))
            color = self.mix(m("MULTIPLY", patch, 0.22), color, tuple(c * 0.62 for c in given["color"]))
        if self.kind == "rubber":
            # Grey, dry rubber with darker, scrubbed patches.
            color = self.mix(m("MULTIPLY", self.ramp(self.noise(6, 6), 0.35, 0.7), 0.6), color, (0.075, 0.072, 0.068))
        if how["wear"]:
            chips = m("MULTIPLY", self.ramp(m("ADD", m("MULTIPLY", edge, 0.55), m("MULTIPLY", self.noise(16, 8), 0.75)), 0.66, 0.74), how["wear"])
            chips = m("MULTIPLY", chips, self.ramp(edge, 0.05, 0.4))
            under = (0.23, 0.22, 0.21) if self.kind in ("paint", "carpaint", "metal") else tuple(c * 0.6 + 0.1 for c in given["color"])
            if self.kind == "paint":
                # A rim of primer and rust around the bare metal.
                rim = self.ramp(m("ADD", m("MULTIPLY", edge, 0.55), m("MULTIPLY", self.noise(16, 8), 0.75)), 0.60, 0.68)
                color = self.mix(m("MULTIPLY", m("MULTIPLY", rim, self.ramp(edge, 0.05, 0.4)), 0.7), color, (0.21, 0.085, 0.035))
            color, rough = self.mix(chips, color, under), self.blend(chips, rough, 0.55)
            metal = self.blend(chips, metal, 0.75 if self.kind in ("paint", "carpaint", "metal") else 0.0)
            height = m("SUBTRACT", height, m("MULTIPLY", chips, 0.0012))
        if how["rust"]:
            streak = self.noise(7, 5, (3.5, 3.5, 0.35))
            corner = self.ramp(m("SUBTRACT", 1.0, ao), 0.25, 0.8)
            rust = m("MULTIPLY", m("MULTIPLY", self.ramp(streak, 0.56, 0.72), m("ADD", m("MULTIPLY", corner, 0.8), m("MULTIPLY", edge, 0.5))), how["rust"] * 1.6, clamp=True)
            color, rough, metal = self.mix(rust, color, (0.16, 0.055, 0.018)), self.blend(rust, rough, 0.85), self.blend(rust, metal, 0.1)

        if self.kind in ("paint", "carpaint", "plastic", "concrete", "metal"):
            # Rain drags the dirt down the sides.
            run = m("MULTIPLY", self.ramp(self.noise(3.2, 6, (3, 3, 0.35)), 0.50, 0.85), m("SUBTRACT", 1.0, m("ABSOLUTE", up), clamp=True))
            color, rough = self.mix(m("MULTIPLY", run, 0.30 * how["dirt"]), color, tuple(c * 0.5 + 0.025 for c in given["color"])), m("ADD", rough, m("MULTIPLY", run, 0.18))

        # Dirt: splashed up from the ground, settled on top, and kept in the corners.
        low = m("SUBTRACT", 1.0, self.ramp(m("ADD", z, m("MULTIPLY", big, -0.9)), self.floor - 0.35, self.floor + 0.55))
        top = m("MULTIPLY", self.ramp(up, 0.55, 0.95), m("MULTIPLY", self.ramp(big, 0.38, 0.75), 0.32))
        corner = m("MULTIPLY", self.ramp(m("SUBTRACT", 1.0, ao), 0.30, 0.9), 0.55)
        dirt = m("ADD", m("ADD", m("MULTIPLY", low, m("ADD", 0.30, m("MULTIPLY", fine, 0.55))), top), corner)
        # Specks of mud thrown up by the wheels.
        specks = m("MULTIPLY", self.ramp(self.noise(26, 3), 0.64, 0.69), m("SUBTRACT", 1.0, self.ramp(z, self.floor + 0.3, self.floor + 1.5)))
        dirt = m("ADD", dirt, m("MULTIPLY", specks, 0.75))
        dirt = m("MULTIPLY", dirt, how["dirt"] * 0.72, clamp=True)
        color, rough = self.mix(dirt, color, (0.165, 0.128, 0.092)), self.blend(dirt, rough, 0.92)
        metal = self.blend(dirt, metal, 0.0)

        channels = self.node("ShaderNodeCombineColor")
        for value, socket in zip((ao, m("MAXIMUM", rough, 0.05), metal), channels.inputs):
            self.link(value, socket)
        glow = given["glow"]
        if self.kind == "lamp" and max(glow):
            # The facets of the lens.
            facets = self.node("ShaderNodeTexVoronoi", feature="DISTANCE_TO_EDGE")
            self.link(self.position, facets.inputs["Vector"])
            facets.inputs["Scale"].default_value, facets.inputs["Randomness"].default_value = 42, 0.15
            glow = self.mix(self.ramp(facets.outputs[0], 0.02, 0.22), tuple(c * 0.38 for c in glow), glow)
        self.color, self.packed, self.glow = color, channels.outputs[0], glow

        bump = self.node("ShaderNodeBump")
        bump.inputs["Distance"].default_value = 1.0
        self.link(height, bump.inputs["Height"])
        self.link(bevel.outputs[0], bump.inputs["Normal"])
        self.plain = self.node("ShaderNodeBsdfDiffuse")
        self.link(bump.outputs[0], self.plain.inputs["Normal"])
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
        self.link({"ALBEDO": self.color, "COMP": self.packed, "EMISSIVE": self.glow}[what], self.emit.inputs[0])
        self.link(self.emit.outputs[0], self.out.inputs[0])


def picture(kind, side, color):
    image = bpy.data.images.new(f"OpenNOTAM_{name}_{kind}", side, side, alpha=False)
    image.colorspace_settings.name = "sRGB" if color else "Non-Color"
    image.filepath_raw, image.file_format = os.path.join(out, image.name + ".png"), "PNG"
    return image


def msfs_material(label, images, **factors):
    material = bpy.data.materials.new(label)
    material.use_nodes = True
    material.msfs_material_type = "msfs_standard"  # resets the values, so it comes first
    for key, value in factors.items():
        setattr(material, "msfs_" + key, value)
    for key, image in images.items():
        setattr(material, f"msfs_{key}_texture", image)
    if "emissive" in images:
        material.msfs_emissive_factor = (1, 1, 1)
    return material


# All in before Asobo's exporter is on: its import hook fails on files without extensions.
parts, *far = [load(f) for f in files]
for o in [o for group in far for o in group]:
    o.hide_render = True  # out of the way of the painting

# --- LOD0: unwrap and paint
clear = [o for o in parts if o.data.materials[0].name.startswith(("glass_clear", "glass_lens"))]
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
places = [[Matrix(o["place"]) @ Matrix(first["place"]).inverted() for o in rest] for first, *rest in twins]
hidden = drop_hidden(solid)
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
# Below 45 degrees, no face is squeezed by more than about a quarter.
bpy.ops.uv.smart_project(angle_limit=math.radians(44), island_margin=0.0, area_weight=0.6, correct_aspect=True, scale_to_bounds=False)
bpy.ops.uv.select_all(action="SELECT")
bpy.ops.uv.average_islands_scale()
bpy.ops.object.mode_set(mode="OBJECT")
share_out(body)
pack(body)
if widen(body):
    pack(body)

uvs = uv_report(body)
floor = min(v.co.z for v in body.data.vertices)
glass = {o.data.materials[0].name: look(o.data.materials[0]) for o in clear}
used = {s.material for s in body.material_slots}
paints = [Paint(m, floor) for m in used]
for o in clear:
    o.hide_render = True  # it does not darken what is behind it
scene = context.scene
scene.render.engine = "CYCLES"
scene.cycles.device = "CPU"
scene.cycles.use_denoising = False
scene.render.bake.margin = max(4, size // 256)
scene.render.bake.use_clear = True
scene.render.bake.normal_g = "NEG_Y"  # MSFS wants DirectX normal maps
bpy.ops.object.select_all(action="DESELECT")
body.select_set(True)
context.view_layer.objects.active = body
images = {}
quick = bool(os.environ.get("QUICK"))  # for trying things out
for what, slot, samples in (("ALBEDO", "base_color", 9), ("COMP", "occlusion_metallic_roughness", 9), ("NORMAL", "normal", 9), ("EMISSIVE", "emissive", 1)):
    if what == "EMISSIVE" and not any(isinstance(p.glow, bpy.types.NodeSocket) or max(p.glow) > 0 for p in paints):
        continue
    images[slot] = picture(what, size if what != "EMISSIVE" else size // 2, what in ("ALBEDO", "EMISSIVE"))
    for p in paints:
        p.show(what, images[slot])
    scene.cycles.samples = 1 if quick else samples
    bpy.ops.object.bake(type="NORMAL" if what == "NORMAL" else "EMIT")
    images[slot].save()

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
            for matrix in others if (marks == i + 1).any() else []:
                copies.append(only(o, "twin", marks == i + 1))
                copies[-1].data.transform(matrix)
    return join([o, *copies])


lods = [[], [], [], []]
body = with_twins(body)
is_beacon = [False] * len(body.data.polygons) if not any(is_beacon) else is_beacon + [False] * (len(body.data.polygons) - len(is_beacon))
if any(is_beacon):
    # Apart, so the simulator can make it flash.
    lods[0].append(only(body, "beacon", is_beacon))
    whole, body = body, only(body, "body", [not b for b in is_beacon])
    bpy.data.objects.remove(whole)
lods[0].insert(0, body)
if clear:
    pane, sheets = join(clear), []
    for i, slot in enumerate(pane.material_slots):  # windows are darker than the covers of the lamps
        given, base = glass[slot.material.name], re.sub(r"\.\d{3}$", "", slot.material.name)
        label = "OpenNOTAM_Glass" if base == "glass_clear" else "OpenNOTAM_" + base.title().replace("_", "")
        sheets.append(bpy.data.materials.get(label) or msfs_material(label, {}, base_color_factor=(*given["color"], given["alpha"]), roughness_factor=0.05, metallic_factor=0.0, alpha_mode="BLEND"))
    for slot, sheet in zip(pane.material_slots, sheets):
        slot.material = sheet
    pane.name = pane.data.name = "glass"
    pane.hide_render = False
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
lods[1].append(only(body, "simple", [not s and k for s, k in zip(small, simple)]))
for piece, ratio in [(lighter, 0.34)] + [(o, 0.6) for o in lods[0][1:]]:
    if piece is not lighter:
        original, piece = piece, piece.copy()
        piece.data = original.data.copy()
        context.collection.objects.link(piece)
    less = piece.modifiers.new("less", "DECIMATE")
    less.ratio = ratio
    lods[1].append(piece)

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
    o = join(group)
    o.data.materials.clear()
    o.data.materials.append(simple)
    o.data.polygons.foreach_set("material_index", [0] * len(o.data.polygons))
    o.name = o.data.name = "body"
    lods[lod] = [o]

# --- Out, with Asobo's exporter
report = []
for lod, objects in enumerate(lods):
    bpy.ops.object.select_all(action="DESELECT")
    for o in objects:
        o.hide_render = False
        o.select_set(True)
        for extra in ("small", "twin", "detail"):
            if extra in o.data.attributes:
                o.data.attributes.remove(o.data.attributes[extra])
    target = os.path.join(out, f"OpenNOTAM_{name}_LOD{lod}.gltf")
    bpy.ops.export_scene.gltf(filepath=target, export_format="GLTF_SEPARATE", use_selection=True, export_apply=True, export_yup=True, export_tangents=lod < 2)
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
extent = dict(front=-spots[:, 1].min(), back=spots[:, 1].max(), side=np.abs(spots[:, 0]).max())
print("MODEL", json.dumps(dict(name=name, size={k: round(float(v), 2) for k, v in extent.items()}, uv=uvs, hidden=round(hidden, 2), lods=report)))
leave(0)
