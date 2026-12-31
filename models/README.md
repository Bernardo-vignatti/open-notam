# 3D models

Each folder is one object. `lod0.sculta` is what you see up close and `lod1.sculta` what you see from far away, written in [Sculta](https://github.com/wrong-nebula/sculta). Units are metres, Z is up and the front faces -Y.

`npm run models` builds them all into `.models/msfs`. It needs:

- Python 3.11 with `pip install bpy==4.5.18`, in the `PYTHON` variable
- [Asobo's exporter](https://github.com/AsoboStudio/glTF-Blender-IO-MSFS) v3.3.2, with its `addons` folder in the `MSFS_EXPORTER` variable

The last step, packing them for the Community folder, needs the MSFS SDK and the simulator on the same PC. It is not here yet.

Everything is original. Never bring in models or textures taken from the simulator or from other add-ons.
