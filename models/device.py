"""Where Cycles paints and photographs: on the graphics card when there is one, which is much faster. GPU=0 keeps it on the processor."""
import os
import bpy


def choose(scene):
    scene.cycles.device = "CPU"
    if os.environ.get("GPU") == "0":
        return
    settings = bpy.context.preferences.addons["cycles"].preferences
    for kind in ("OPTIX", "CUDA", "HIP", "ONEAPI", "METAL"):
        try:
            cards = [d for d in settings.get_devices_for_type(kind) if d.type == kind]
        except (TypeError, ValueError, RuntimeError):  # not in this build of Blender
            continue
        if not cards:
            continue
        settings.compute_device_type = kind
        for device in settings.devices:
            device.use = device.type == kind
        scene.cycles.device = "GPU"
        print("GRAPHICS CARD", kind, ", ".join(d.name for d in cards))
        return
