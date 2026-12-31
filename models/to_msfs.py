"""Turns the GLB files made by Sculta into glTF for MSFS 2020, with Asobo's own exporter.

Usage: python to_msfs.py <exporter addons folder> <output folder> <in.glb> [<in.glb> ...]
Runs in Blender's Python module (bpy 4.5), with no window.
"""
import faulthandler
import json
import os
import re
import sys

import bpy

faulthandler.dump_traceback_later(50, exit=True)
addons, out, *files = sys.argv[1:]
os.makedirs(out, exist_ok=True)

bpy.ops.wm.read_factory_settings(use_empty=True)
scenes = []
# Import everything before Asobo's exporter is on: its import hook fails on files without extensions.
for path in files:
    scene = bpy.data.scenes.new(os.path.splitext(os.path.basename(path))[0])
    bpy.context.window.scene = scene
    bpy.ops.import_scene.gltf(filepath=path)
    scenes.append(scene)

sys.path.insert(0, addons)
import io_scene_gltf2_msfs_2020 as msfs  # noqa: E402

msfs.register()
bpy.context.preferences.addons.new().module = "io_scene_gltf2_msfs_2020"

for material in bpy.data.materials:
    shader = next((n for n in material.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), None)
    if not shader:
        continue
    value = lambda name: shader.inputs[name].default_value  # noqa: E731
    color, emission = tuple(value("Base Color")), tuple(value("Emission Color"))[:3]
    metallic, roughness, strength = value("Metallic"), value("Roughness"), value("Emission Strength")
    # Choosing the type resets the values, so it comes first.
    material.msfs_material_type = "msfs_standard"
    material.msfs_base_color_factor = color
    material.msfs_metallic_factor = metallic
    material.msfs_roughness_factor = roughness
    if strength > 0 and max(emission) > 0:
        material.msfs_emissive_factor = emission

for scene in scenes:
    bpy.context.window.scene = scene
    target = os.path.join(out, scene.name + ".gltf")
    bpy.ops.export_scene.gltf(filepath=target, export_format="GLTF_SEPARATE", use_active_scene=True, export_apply=True, export_yup=True)
    # Blender adds .001 to a name used in another file. The files are independent, so take it back.
    with open(target) as f:
        gltf = json.loads(re.sub(r'\.\d{3}"', '"', f.read()))
    with open(target, "w") as f:
        json.dump(gltf, f)
    faces = sum(gltf["accessors"][p["indices"]]["count"] // 3 for m in gltf["meshes"] for p in m["primitives"])
    if "Asobo" not in gltf["asset"]["generator"]:
        sys.exit("Asobo's exporter did not run")
    print("MODEL", json.dumps({"name": scene.name, "triangles": faces, "materials": sorted(m["name"] for m in gltf["materials"])}))
sys.stdout.flush()
os._exit(0)  # bpy may hang on a normal exit
