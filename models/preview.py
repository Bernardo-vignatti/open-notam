"""Pictures of finished models, from the same glTF files MSFS gets.

Usage: python preview.py <models folder> <out.png> <width> <height> <samples> <camera x,y,z> <look at x,y,z> <lens mm> <day|late|dusk|night> <Name[:lod][@x,y,heading[,second]]> ...
A path to a .glb in place of a name shows a model that was not painted yet.
GROUND=file.json puts taxiways, stands and grass under them instead of the slabs (see scripts/preview-scene.mjs).
At dusk and at night the lights of packaged objects (npm run objects) are on.
TIMES=3 shows the machines three seconds into their movement, and TIMES=0,12,15 makes one picture after the other from there to second 12, 15 for
each second, with their numbers at the %04d in the name of the picture, and the lamps that flash doing so. A second in the place of an object starts it that much later in its movement.
EXPOSURE=1 makes it one stop brighter: with no sky in the picture, a pavement looks dark.
"""
import faulthandler
import html
import json
import math
import os
import re
import sys
import traceback

import bpy
import mathutils.noise
from mathutils import Matrix, Quaternion, Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402
import device  # noqa: E402
from moves import Moves, followed, skinned  # noqa: E402

faulthandler.dump_traceback_later(600, exit=True)
sys.excepthook = lambda *e: (traceback.print_exception(*e), sys.stderr.flush(), os._exit(1))
folder, target, width, height, samples, eye, aim, lens, light, *wanted = sys.argv[1:]
numbers = lambda s: [float(v) for v in s.split(",")]  # noqa: E731
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene

dark = light in ("dusk", "night")


def reckon(code, now):
    """What the simulator makes of the little program that says how bright the glass of a lamp is (see glowOf in scripts/lights.ts), for an object that appeared at second 0."""
    stack, kept = [], 0.0
    two = {"-": lambda a, b: a - b, "+": lambda a, b: a + b, "*": lambda a, b: a * b, "/": lambda a, b: a / b, "%": lambda a, b: a % b, "<": lambda a, b: a < b, ">=": lambda a, b: a >= b,
           "and": lambda a, b: bool(a and b), "or": lambda a, b: bool(a or b), "min": min, "max": max}
    for word in re.sub(r"^.*?}", "", code).replace("(E:SIMULATION TIME, second)", str(now)).replace("(O:Since)", "0").split():
        if word == "sp0":
            kept = stack.pop()
        elif word == "l0":
            stack.append(kept)
        elif word in two:
            b, a = stack.pop(), stack.pop()
            stack.append(two[word](a, b))
        else:
            stack.append(float(word))
    return float(stack[0])


def lights_in(path, joints):
    """The lights of a file, as the simulator gets them. joints: what was read from it, for those that go with a part that moves."""
    if not dark or path.endswith(".glb"):
        return []
    made, nodes = [], json.load(open(path))["nodes"]
    for i, node in enumerate(nodes):
        given = node.get("extensions", {}).get("ASOBO_macro_light")
        if not given:
            continue
        lamp = bpy.data.lights.new("light", "POINT" if given["cone_angle"] >= 360 else "SPOT")
        lamp.color, lamp.energy, lamp.shadow_soft_size = given["color"], given["intensity"] * 6, 0.04
        if lamp.type == "SPOT":
            lamp.spot_size, lamp.spot_blend = math.radians(given["cone_angle"]), 0.6
        o = bpy.data.objects.new("light", lamp)
        x, y, z = node["translation"]
        a, b, c, w = node["rotation"]
        way = Quaternion((w, a, b, c)) @ Vector((0, 0, 1))
        o.location, o.rotation_euler = (x, -z, y), Vector((way.x, -way.z, way.y)).to_track_quat("-Z", "Y").to_euler()
        o["turn"] = tuple(given[k] for k in ("flash_frequency", "flash_duration", "flash_phase"))
        scene.collection.objects.link(o)
        carrier = next((n["name"] for n in nodes if i in n.get("children", [])), None)
        o.parent = next((j for j in joints if j.type == "EMPTY" and j.name.split(".")[0] == carrier), None)
        made.append(o)
    return made


def copied(o, parent, twins):
    """Another one of the same, with all that goes with it: same mesh and paint."""
    twin = twins[o] = o.copy()
    scene.collection.objects.link(twin)
    twin.parent = parent
    twin.matrix_parent_inverse = o.matrix_parent_inverse
    for child in o.children:
        copied(child, twin, twins)


def curves_of(o):
    """How Blender understood the animation of an object, and from then on it stands still."""
    given = o.animation_data
    if not given:
        return []
    action, slot = given.action, given.action_slot
    if not action and given.nla_tracks:
        action, slot = given.nla_tracks[0].strips[0].action, given.nla_tracks[0].strips[0].action_slot
    found = [(c.data_path, c.array_index, c) for c in action.layers[0].strips[0].channelbag(slot).fcurves]
    o.animation_data_clear()
    return found


read, moving = {}, []


def move(second):
    for what, start, *how in moving:
        if what == "painted":
            curves, length = how
            for o, path, index, curve in curves:
                o.path_resolve(path)[index] = curve.evaluate((second + start) % length * scene.render.fps / scene.render.fps_base)
        else:
            moves, parts = how
            here = moves((second + start) % moves.seconds)
            for o, rest in parts:
                if isinstance(rest, Matrix):
                    o.matrix_basis = here[o.get("moves")] @ rest
                else:
                    o.data.vertices.foreach_set("co", skinned(*rest, [j["name"] for j in moves.joints], here).astype(np.float32).ravel())
                    o.data.update()


for item in wanted:
    what, _, place = item.partition("@")
    name, _, lod = what.partition(":")
    x, y, heading, start = [*(numbers(place) if place else (0, 0, 0)), 0][:4]
    holder = bpy.data.objects.new(name, None)
    scene.collection.objects.link(holder)
    if what in read:
        twins = {}
        for o in read[what][0]:
            copied(o, holder, twins)
        curves = [(twins[o], *rest) for o, *rest in read[what][1]]
        for twin in twins.values():
            for m in twin.modifiers:
                if m.type == "ARMATURE":
                    m.object = twins[m.object]
    else:
        before = set(bpy.data.objects)
        path = name if name.endswith(".glb") else os.path.join(folder, f"OpenNOTAM_{name}_LOD{lod or 0}.gltf")
        bpy.ops.import_scene.gltf(filepath=path, disable_bone_shape=True)  # or there is a white ball at the feet of some people
        lamps = lights_in(path, set(bpy.data.objects) - before)
        for o in set(bpy.data.objects) - before - set(lamps):
            if lamps and o.name.startswith("flash_"):
                # Its glass has a paint of its own, to shine at its own moments.
                behaviour = open(re.sub(r"_LOD\d\.gltf$", ".xml", path)).read().split(f'Node="{o.name.split(".")[0]}"')[1]
                o.data.materials[0] = o.data.materials[0].copy()
                o.data.materials[0]["code"] = html.unescape(behaviour.split("<Code>")[1].split("</Code>")[0])
        curves = [(o, *c) for o in set(bpy.data.objects) - before for c in curves_of(o)]
        read[what] = [o for o in set(bpy.data.objects) - before if o.parent is None], curves
        for o in read[what][0]:
            o.parent = holder
    if curves:
        moving.append(("painted", start, curves, max(c.range()[1] for *_, c in curves) / scene.render.fps * scene.render.fps_base))
    elif name.endswith(".glb") and os.path.exists(name[:-4] + ".moves.json"):
        parts = [(o, o.matrix_basis.copy()) for o in holder.children_recursive if "moves" in o]
        for o in holder.children_recursive:
            if o.type == "MESH" and followed(o.data):
                o.data = o.data.copy()  # where it stands goes into its points, as the bones are in the axes of the whole model
                o.data.transform(o.matrix_basis)
                o.matrix_basis.identity()
                spots = np.empty(len(o.data.vertices) * 3, np.float32)
                o.data.vertices.foreach_get("co", spots)
                parts.append((o, (spots.reshape(-1, 3).astype(float), *followed(o.data))))
        moving.append(("raw", start, Moves(name[:-4] + ".moves.json"), parts))
    holder.location, holder.rotation_euler = (x, y, 0), (0, 0, -math.radians(heading))

for material in bpy.data.materials:
    tree = material.node_tree
    for n in [n for n in tree.nodes if n.type == "NORMAL_MAP"]:
        # The files follow DirectX, Blender follows OpenGL.
        source = n.inputs["Color"].links[0].from_socket
        apart, together, flip = tree.nodes.new("ShaderNodeSeparateColor"), tree.nodes.new("ShaderNodeCombineColor"), tree.nodes.new("ShaderNodeMath")
        flip.operation, flip.inputs[0].default_value = "SUBTRACT", 1
        tree.links.new(source, apart.inputs[0])
        tree.links.new(apart.outputs[0], together.inputs[0])
        tree.links.new(apart.outputs[1], flip.inputs[1])
        tree.links.new(flip.outputs[0], together.inputs[1])
        tree.links.new(apart.outputs[2], together.inputs[2])
        tree.links.new(together.outputs[0], n.inputs["Color"])
    for n in tree.nodes:
        if n.type == "BSDF_PRINCIPLED" and n.inputs["Emission Color"].is_linked:
            n.inputs["Emission Strength"].default_value = {"dusk": 9, "night": 14 if "turn" in material else 20}.get(light, 1.5)

# An apron of old concrete slabs, with grass and a line of trees far behind: the paint needs something to reflect.
def surface(name, shade, rough, bump=0.004, slabs=False):
    material = bpy.data.materials.new(name)
    material.use_nodes = True
    tree = material.node_tree
    new, link = tree.nodes.new, tree.links.new
    shader, place = tree.nodes["Principled BSDF"], new("ShaderNodeNewGeometry")
    shader.inputs["Roughness"].default_value = rough
    shader.inputs["Specular IOR Level"].default_value = 0.3

    def noise(scale, detail=8, stretch=(1, 1, 1)):
        n, m = new("ShaderNodeTexNoise"), new("ShaderNodeMapping")
        n.inputs["Scale"].default_value, n.inputs["Detail"].default_value, m.inputs[3].default_value = scale, detail, stretch
        link(place.outputs["Position"], m.inputs[0])
        link(m.outputs[0], n.inputs["Vector"])
        return n.outputs[0]

    def times(color, value):
        mix = new("ShaderNodeMix")
        mix.data_type, mix.blend_type = "RGBA", "MULTIPLY"
        mix.inputs[0].default_value = 1
        link(color, mix.inputs[6])
        link(value, mix.inputs[7])
        return mix.outputs[2]

    def ramp(value, low, high, a=0.32, b=0.70):
        r = new("ShaderNodeValToRGB")
        r.color_ramp.elements[0].position, r.color_ramp.elements[1].position = a, b
        r.color_ramp.elements[0].color, r.color_ramp.elements[1].color = (*low, 1), (*high, 1)
        link(value, r.inputs[0])
        return r.outputs[0]

    color = None
    for scale, low, high in shade:
        layer = ramp(noise(scale), low, high)
        color = layer if color is None else times(color, layer)
    if slabs:
        # Each slab was poured on its own day, and oil, rubber and cracks came later.
        each = new("ShaderNodeObjectInfo").outputs["Random"]
        color = times(color, ramp(each, (0.80, 0.79, 0.77), (1.04, 1.03, 1.0), 0, 1))
        color = times(color, ramp(noise(0.8, 10), (1, 1, 1), (0.52, 0.50, 0.48), 0.60, 0.72))
        crack = new("ShaderNodeTexVoronoi")
        crack.feature = "DISTANCE_TO_EDGE"
        crack.inputs["Scale"].default_value = 0.21
        wavy, add = new("ShaderNodeVectorMath"), noise(2.2, 8)
        wavy.operation = "MULTIPLY_ADD"
        link(add, wavy.inputs[0])
        wavy.inputs[1].default_value = (0.9, 0.9, 0)
        link(place.outputs["Position"], wavy.inputs[2])
        link(wavy.outputs[0], crack.inputs["Vector"])
        color = times(color, ramp(crack.outputs[0], (0.35, 0.33, 0.31), (1, 1, 1), 0.0006, 0.0022))
    rough_bump = new("ShaderNodeBump")
    rough_bump.inputs["Strength"].default_value, rough_bump.inputs["Distance"].default_value = 0.5, bump
    link(noise(60, 6), rough_bump.inputs["Height"])
    link(rough_bump.outputs[0], shader.inputs["Normal"])
    link(color, shader.inputs["Base Color"])
    return material


def plane(size, at, material):
    bpy.ops.mesh.primitive_plane_add(size=1, location=at)
    bpy.context.object.scale = (*size, 1)
    bpy.context.object.data.materials.append(material)


plane((5000, 5000), (0, 0, -0.05), surface("grass", [(0.07, (0.055, 0.062, 0.022), (0.115, 0.105, 0.045)), (1.5, (0.55, 0.55, 0.55), (1, 1, 1)), (30, (0.45, 0.45, 0.45), (1, 1, 1))], 1, 0.05))
ground = json.load(open(os.environ["GROUND"])) if os.environ.get("GROUND") else None
concrete = surface("concrete", [(0.45, (0.17, 0.165, 0.152), (0.27, 0.262, 0.245)), (9, (0.72, 0.72, 0.72), (1, 1, 1)), (150, (0.70, 0.70, 0.70), (1, 1, 1))], 0.85, slabs=True)
joints = surface("joints", [(2, (0.02, 0.02, 0.02), (0.04, 0.04, 0.04))], 0.9)


def slabs(left, bottom, columns, rows):
    for i in range(columns):
        for j in range(rows):
            plane((5.985, 5.985), (left + i * 6 + 3, bottom + j * 6 + 3, 0), concrete)
    plane((columns * 6, rows * 6), (left + columns * 3, bottom + rows * 3, -0.012), joints)


def flat_shape(points, height, material):
    shape = bpy.data.meshes.new("flat")
    shape.from_pydata([(x, y, height) for x, y in points], [], [list(range(len(points)))])
    shape.materials.append(material)
    scene.collection.objects.link(bpy.data.objects.new("flat", shape))


def strip(x1, y1, x2, y2, thick, height, material):
    long = math.hypot(x2 - x1, y2 - y1)
    u, v = (x2 - x1) / long, (y2 - y1) / long
    flat_shape([(x + v * s, y - u * s) for x, y, s in ((x1, y1, -thick / 2), (x1, y1, thick / 2), (x2, y2, thick / 2), (x2, y2, -thick / 2))], height, material)


if ground:
    asphalt = surface("asphalt", [(0.35, (0.050, 0.049, 0.047), (0.085, 0.083, 0.079)), (7, (0.75, 0.75, 0.75), (1, 1, 1)), (160, (0.55, 0.55, 0.55), (1, 1, 1))], 0.9, 0.006)
    yellow = surface("yellow", [(6, (0.52, 0.33, 0.02), (0.66, 0.43, 0.03)), (90, (0.62, 0.62, 0.62), (1, 1, 1))], 0.8)
    for area in ground.get("concrete", []):
        slabs(*area)
    for n, points in enumerate(ground.get("asphalt", [])):
        # A hair apart in height, so that two that overlap do not flicker.
        flat_shape(points, -0.004 + n * 0.0004, asphalt)
    for *ends, thick in ground.get("lines", []):
        strip(*ends, thick, 0.006, yellow)
    white = surface("white", [(6, (0.50, 0.50, 0.48), (0.68, 0.68, 0.66)), (90, (0.62, 0.62, 0.62), (1, 1, 1))], 0.8)
    for *ends, thick in ground.get("white", []):
        strip(*ends, thick, 0.007, white)
else:
    slabs(-47.6, -47.6, 16, 16)


def ring_of_trees(far, tall, shade, seed):
    """A far wood is a ragged dark band, paler the farther it is."""
    n, verts, faces = 2400, [], []
    for i in range(n):
        a = 2 * math.pi * i / n
        spot = Vector((math.cos(a), math.sin(a), 0)) * far
        height = tall * (0.62 + 0.30 * mathutils.noise.noise(spot * 0.013 + Vector((seed, 0, 0))) + 0.16 * mathutils.noise.noise(spot * 0.09) + 0.13 * abs(mathutils.noise.noise(spot * 0.31)) + 0.06 * mathutils.noise.noise(spot * 1.3))
        verts += [spot, spot + Vector((0, 0, max(0.4, height)))]
        faces.append((2 * i, 2 * ((i + 1) % n), 2 * ((i + 1) % n) + 1, 2 * i + 1))
    band = bpy.data.meshes.new("trees")
    band.from_pydata(verts, [], faces)
    band.materials.append(surface("trees", [(0.25, tuple(c * 0.55 for c in shade), shade), (1.6, (0.55, 0.55, 0.55), (1, 1, 1))], 1, 0.5))
    scene.collection.objects.link(bpy.data.objects.new("trees", band))


ring_of_trees(330, 8, (0.040, 0.050, 0.026), 3)
ring_of_trees(700, 20, (0.090, 0.105, 0.105), 11)

world = scene.world = bpy.data.worlds.new("sky")
world.use_nodes = True
tree = world.node_tree
sky = tree.nodes.new("ShaderNodeTexSky")
sky.sky_type = "NISHITA"
sky.sun_elevation, sky.sun_rotation = math.radians({"day": 30, "late": 11, "night": -7}.get(light, -1.5)), math.radians(215)
if not dark:
    # Over the photographer's left shoulder.
    back = Vector(numbers(eye)) - Vector(numbers(aim))
    sky.sun_rotation = math.atan2(back.x, back.y) - math.radians(58)
sky.sun_intensity = 0.42 if light == "day" else 0.6  # thin cloud: bright paint must not burn out
sky.sun_size, sky.dust_density, sky.air_density = math.radians(1.2), 0.5, 1.2
# Clouds: noise on a flat layer far above, stronger towards the horizon.
way, apart, over = tree.nodes.new("ShaderNodeTexCoord"), tree.nodes.new("ShaderNodeSeparateXYZ"), tree.nodes.new("ShaderNodeMath")
tree.links.new(way.outputs["Generated"], apart.inputs[0])
over.operation, over.inputs[1].default_value = "MAXIMUM", 0.045
tree.links.new(apart.outputs[2], over.inputs[0])
flat, puffs, amount, mix = tree.nodes.new("ShaderNodeVectorMath"), tree.nodes.new("ShaderNodeTexNoise"), tree.nodes.new("ShaderNodeMapRange"), tree.nodes.new("ShaderNodeMix")
flat.operation = "DIVIDE"
spread = tree.nodes.new("ShaderNodeCombineXYZ")
for i in range(3):
    tree.links.new(over.outputs[0], spread.inputs[i])
tree.links.new(way.outputs["Generated"], flat.inputs[0])
tree.links.new(spread.outputs[0], flat.inputs[1])
tree.links.new(flat.outputs[0], puffs.inputs["Vector"])
puffs.inputs["Scale"].default_value, puffs.inputs["Detail"].default_value, puffs.inputs["Roughness"].default_value = 0.62, 9, 0.58
amount.interpolation_type = "SMOOTHSTEP"
for i, v in ((1, 0.44), (2, 0.66), (3, 0.0), (4, 0.85)):
    amount.inputs[i].default_value = v
tree.links.new(puffs.outputs[0], amount.inputs[0])
mix.data_type = "RGBA"
tree.links.new(amount.outputs[0], mix.inputs[0])
tree.links.new(sky.outputs[0], mix.inputs[6])
mix.inputs[7].default_value = {"day": (6.5, 6.7, 7.0, 1), "late": (3.4, 2.9, 2.6, 1), "night": (0.16, 0.20, 0.34, 1)}.get(light, (0.25, 0.22, 0.26, 1))
tree.links.new(mix.outputs[2], tree.nodes["Background"].inputs[0])
tree.nodes["Background"].inputs[1].default_value = {"day": 0.10, "late": 0.15, "night": 0.18}.get(light, 0.25)

camera = bpy.data.objects.new("camera", bpy.data.cameras.new("camera"))
scene.collection.objects.link(camera)
camera.location, camera.data.lens, camera.data.clip_end = numbers(eye), float(lens), 3000
camera.rotation_euler = (Vector(numbers(aim)) - camera.location).to_track_quat("-Z", "Y").to_euler()
scene.camera = camera
scene.render.engine = "CYCLES"
device.choose(scene)
scene.cycles.samples, scene.cycles.use_denoising = int(samples), True
scene.cycles.max_bounces = 5
scene.view_settings.view_transform = "Khronos PBR Neutral"  # keeps the hue of bright paint
scene.view_settings.exposure = {"day": 0.25, "late": 0.35}.get(light, 0.4) + float(os.environ.get("EXPOSURE", 0))
scene.render.resolution_x, scene.render.resolution_y = int(width), int(height)
scene.render.filepath = target
if moving and "TIMES" in os.environ:
    move(numbers(os.environ["TIMES"])[0])
lamps = [(o, o["turn"]) for o in scene.objects if "turn" in o]
glows = [(n.inputs["Emission Strength"], m.get("code"), n.inputs["Emission Strength"].default_value) for m in bpy.data.materials if m.node_tree for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED"]
powers = [o.data.energy for o, _ in lamps]


def flash(second):
    """Every lamp that flashes, as it is at that moment."""
    lit = lambda t: not t[0] or (second - t[2]) % (60 / t[0]) < t[1]  # noqa: E731
    for (o, t), power in zip(lamps, powers):
        o.data.energy = power if lit(t) else 0
    for strength, code, full in glows:
        strength.default_value = full * (reckon(code, second) if code else 1)


if dark:
    # The light around a lamp, as an eye or a lens sees it.
    scene.use_nodes = True
    draw = scene.node_tree
    picture, done = (next(n for n in draw.nodes if n.type == t) for t in ("R_LAYERS", "COMPOSITE"))
    halo = draw.nodes.new("CompositorNodeGlare")
    halo.glare_type, halo.quality = "BLOOM", "HIGH"
    for name, v in (("Threshold", 7.0), ("Strength", 0.5), ("Size", 0.35), ("Maximum", 20.0)):
        if name in halo.inputs:
            halo.inputs[name].default_value = v
    draw.links.new(picture.outputs[0], halo.inputs[0])
    draw.links.new(halo.outputs[0], done.inputs[0])
if "%" in target:
    scene.render.use_persistent_data = True
    first, last, rate = numbers(os.environ["TIMES"])
    for n in range(round((last - first) * rate)):
        scene.render.filepath = target % n
        if not os.path.exists(scene.render.filepath):  # several may share the work, or go on with it
            open(scene.render.filepath, "w").close()
            move(first + n / rate)
            flash(first + n / rate)
            bpy.ops.render.render(write_still=True)
else:
    bpy.ops.render.render(write_still=True)
sys.stdout.flush()
os._exit(0)
