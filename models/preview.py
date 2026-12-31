"""Pictures of finished models, from the same glTF files MSFS gets.

Usage: python preview.py <models folder> <out.png> <width> <height> <samples> <camera x,y,z> <look at x,y,z> <lens mm> <day|dusk> <Name[:lod][@x,y,heading]> ...
A path to a .glb in place of a name shows a model that was not painted yet.
"""
import faulthandler
import math
import os
import sys
import traceback

import bpy
from mathutils import Vector

faulthandler.dump_traceback_later(600, exit=True)
sys.excepthook = lambda *e: (traceback.print_exception(*e), sys.stderr.flush(), os._exit(1))
folder, target, width, height, samples, eye, aim, lens, light, *wanted = sys.argv[1:]
numbers = lambda s: [float(v) for v in s.split(",")]  # noqa: E731
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene

for item in wanted:
    what, _, place = item.partition("@")
    name, _, lod = what.partition(":")
    x, y, heading = numbers(place) if place else (0, 0, 0)
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=name if name.endswith(".glb") else os.path.join(folder, f"OpenNOTAM_{name}_LOD{lod or 0}.gltf"))
    holder = bpy.data.objects.new(name, None)
    scene.collection.objects.link(holder)
    for o in set(bpy.data.objects) - before - {holder}:
        if o.parent is None:
            o.parent = holder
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
            n.inputs["Emission Strength"].default_value = 1.5 if light == "day" else 9

# An apron of concrete slabs, with grass and a line of trees far behind: the paint needs something to reflect.
def surface(name, shade, rough):
    material = bpy.data.materials.new(name)
    material.use_nodes = True
    tree = material.node_tree
    shader, place = tree.nodes["Principled BSDF"], tree.nodes.new("ShaderNodeNewGeometry")
    shader.inputs["Roughness"].default_value = rough

    def noise(scale, detail=6):
        n = tree.nodes.new("ShaderNodeTexNoise")
        n.inputs["Scale"].default_value, n.inputs["Detail"].default_value = scale, detail
        tree.links.new(place.outputs["Position"], n.inputs["Vector"])
        return n.outputs[0]

    color = None
    for scale, low, high in shade:
        ramp = tree.nodes.new("ShaderNodeValToRGB")
        ramp.color_ramp.elements[0].position, ramp.color_ramp.elements[1].position = 0.32, 0.70
        ramp.color_ramp.elements[0].color, ramp.color_ramp.elements[1].color = (*low, 1), (*high, 1)
        tree.links.new(noise(scale), ramp.inputs[0])
        if color is None:
            color = ramp.outputs[0]
            continue
        mix = tree.nodes.new("ShaderNodeMix")
        mix.data_type, mix.blend_type = "RGBA", "MULTIPLY"
        mix.inputs[0].default_value = 1
        tree.links.new(color, mix.inputs[6])
        tree.links.new(ramp.outputs[0], mix.inputs[7])
        color = mix.outputs[2]
    bump = tree.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value, bump.inputs["Distance"].default_value = 0.35, 0.004
    tree.links.new(noise(60, 4), bump.inputs["Height"])
    tree.links.new(bump.outputs[0], shader.inputs["Normal"])
    tree.links.new(color, shader.inputs["Base Color"])
    return material


def plane(size, at, material):
    bpy.ops.mesh.primitive_plane_add(size=1, location=at)
    bpy.context.object.scale = (*size, 1)
    bpy.context.object.data.materials.append(material)


plane((900, 900), (0, 0, -0.03), surface("grass", [(0.5, (0.055, 0.075, 0.022), (0.11, 0.125, 0.045)), (9, (0.6, 0.6, 0.6), (1, 1, 1))], 0.95))
concrete = surface("concrete", [(0.45, (0.23, 0.225, 0.21), (0.33, 0.325, 0.305)), (14, (0.80, 0.80, 0.80), (1, 1, 1)), (170, (0.86, 0.86, 0.86), (1, 1, 1))], 0.82)
for i in range(-6, 6):
    for j in range(-6, 6):
        plane((5.985, 5.985), (i * 6 + 3.4, j * 6 + 3.4, 0), concrete)
plane((72, 72), (0.4, 0.4, -0.012), surface("joints", [(2, (0.03, 0.03, 0.03), (0.05, 0.05, 0.05))], 0.9))
trees = surface("trees", [(0.12, (0.012, 0.022, 0.008), (0.035, 0.05, 0.018))], 1)
bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=3, radius=1)
crown = bpy.context.object
bpy.ops.object.shade_smooth()
crown.data.materials.append(trees)
for i in range(420):
    angle, far = i * 0.01496, 205 + i * 37 % 29
    tree = bpy.data.objects.new("tree", crown.data)
    tree.location, tree.scale = (far * math.cos(angle), far * math.sin(angle), i * 13 % 5), (3 + i * 7 % 4, 3 + i * 5 % 4, 4 + i * 11 % 5)
    scene.collection.objects.link(tree)
bpy.data.objects.remove(crown)

world = scene.world = bpy.data.worlds.new("sky")
world.use_nodes = True
sky = world.node_tree.nodes.new("ShaderNodeTexSky")
sky.sky_type = "NISHITA"
sky.sun_elevation, sky.sun_rotation = math.radians(38 if light == "day" else -1.5), math.radians(215)
if light == "day":
    # Over the photographer's left shoulder.
    back = Vector(numbers(eye)) - Vector(numbers(aim))
    sky.sun_rotation = math.atan2(back.x, back.y) - math.radians(52)
sky.sun_size, sky.dust_density = math.radians(1.2), 0.6
world.node_tree.links.new(sky.outputs[0], world.node_tree.nodes["Background"].inputs[0])
world.node_tree.nodes["Background"].inputs[1].default_value = 0.066 if light == "day" else 0.25

camera = bpy.data.objects.new("camera", bpy.data.cameras.new("camera"))
scene.collection.objects.link(camera)
camera.location, camera.data.lens = numbers(eye), float(lens)
camera.rotation_euler = (Vector(numbers(aim)) - camera.location).to_track_quat("-Z", "Y").to_euler()
scene.camera = camera
scene.render.engine = "CYCLES"
scene.cycles.device = "CPU"
scene.cycles.samples, scene.cycles.use_denoising = int(samples), True
scene.cycles.max_bounces = 5
scene.view_settings.view_transform = "AgX"
scene.view_settings.look = "AgX - Medium High Contrast"
scene.render.resolution_x, scene.render.resolution_y = int(width), int(height)
scene.render.filepath = target
bpy.ops.render.render(write_still=True)
sys.stdout.flush()
os._exit(0)
