# 3D models

Each folder is one object. Most are written in [Sculta](https://github.com/wrong-nebula/sculta), a language for 3D models. Units are metres, Z is up and the front faces -Y.

| File | |
|---|---|
| `<object>/lod0.sculta` | Up close, with every detail. The first line may set the texture size. |
| `<object>/lod2.sculta`, `lod3.sculta` | From far away: simple shapes. `lod1` is made from `lod0`. |
| `<object>/model.py` | The road vehicles instead: their curved bodies are written in Python, with every version in one file. |
| `shape.py` | What those use: outlines, solids, cuts, and `Bend`, which gives a straight drawing the curves of real bodywork. |
| `lib.sculta` | Finishes and parts they share: paints, tyres, bolts, lamps. |
| `check.py`, `pieces.py` | Fails when a piece goes through another, is hidden inside it, or floats without touching anything. |
| `bake.py` | UVs, painted textures (wear, scratches, dirt, rust) and glTF for MSFS 2020. |
| `preview.py` | Photographs of the final glTF. |

Pieces that are meant to go into each other, like a bolt into a plate, are listed in the source: `# joined: bolt plate`.

What each part is for, and the score of each model: [docs/MODELOS.md](../docs/MODELOS.md) (in Portuguese). A model needs an 8 to be accepted.

`npm run models` builds them all into `.models/msfs`, and `npm run models -- cone fence` only those. All eleven take about twenty minutes on four cores. It needs:

- Python 3.11 with `pip install bpy==4.5.18`, in the `PYTHON` variable
- [Asobo's exporter](https://github.com/AsoboStudio/glTF-Blender-IO-MSFS) v3.3.2, with its `addons` folder in the `MSFS_EXPORTER` variable

The app keeps models apart by the sizes in `src/shared/notam/works.ts`. The build fails when a model is larger than that.

The last step, packing them for the Community folder, needs the MSFS SDK and the simulator on the same PC. It is not here yet.

Everything is original. Never bring in models or textures taken from the simulator or from other add-ons.
