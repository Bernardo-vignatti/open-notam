"""Pictures of finished models, from the same glTF files MSFS gets.

Usage: python preview.py <models folder> <out.png> <width> <height> <samples> <camera x,y,z> <look at x,y,z> <lens mm> <day|dusk> <Name[:lod][@x,y,heading]> ...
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
    bpy.ops.import_scene.gltf(filepath=os.path.join(folder, f"OpenNOTAM_{name}_LOD{lod or 0}.gltf"))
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

bpy.ops.mesh.primitive_plane_add(size=600)
ground = bpy.data.materials.new("ground")
ground.use_nodes = True
tree = ground.node_tree
shader = tree.nodes["Principled BSDF"]
place, large, fine, ramp, bump = (tree.nodes.new(t) for t in ("ShaderNodeNewGeometry", "ShaderNodeTexNoise", "ShaderNodeTexNoise", "ShaderNodeValToRGB", "ShaderNodeBump"))
large.inputs["Scale"].default_value, large.inputs["Detail"].default_value = 0.35, 8
fine.inputs["Scale"].default_value, fine.inputs["Detail"].default_value = 70, 4
for n in (large, fine):
    tree.links.new(place.outputs["Position"], n.inputs["Vector"])
ramp.color_ramp.elements[0].position, ramp.color_ramp.elements[1].position = 0.3, 0.75
ramp.color_ramp.elements[0].color, ramp.color_ramp.elements[1].color = (0.055, 0.055, 0.058, 1), (0.12, 0.118, 0.112, 1)
tree.links.new(large.outputs[0], ramp.inputs[0])
tree.links.new(ramp.outputs[0], shader.inputs["Base Color"])
bump.inputs["Strength"].default_value, bump.inputs["Distance"].default_value = 0.5, 0.01
tree.links.new(fine.outputs[0], bump.inputs["Height"])
tree.links.new(bump.outputs[0], shader.inputs["Normal"])
shader.inputs["Roughness"].default_value = 0.85
bpy.context.object.data.materials.append(ground)

world = scene.world = bpy.data.worlds.new("sky")
world.use_nodes = True
sky = world.node_tree.nodes.new("ShaderNodeTexSky")
sky.sky_type = "NISHITA"
sky.sun_elevation, sky.sun_rotation = math.radians(38 if light == "day" else -1.5), math.radians(215)
if light == "day":
    # Over the photographer's left shoulder.
    back = Vector(numbers(eye)) - Vector(numbers(aim))
    sky.sun_rotation = math.atan2(back.x, back.y) - math.radians(48)
sky.sun_size = math.radians(1.5)
world.node_tree.links.new(sky.outputs[0], world.node_tree.nodes["Background"].inputs[0])
world.node_tree.nodes["Background"].inputs[1].default_value = 0.045 if light == "day" else 0.25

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
