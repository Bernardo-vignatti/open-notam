# texture: 2048
# Two fitters: one kneels and turns a long key in the ground, one leans on the knees and watches. Their tool box is open beside them. Metres, Z up, they face -Y.
# standing apart: any
# one body: a_, b_
# joined: a_* a_*, b_* b_*, a_gloves key, key key, key_* key, key_* key_*, box_* box_*, tools tools, tools box_*, tools_* tools, tools_* box_*, tools_* tools_*
from people import *

WORK, WATCH = spot(-0.36, 0.10, -8), spot(0.62, 0.20, 34)
AT = Vector((-0.02, -0.47, 0))                       # where the key goes into the ground
HIGH = 0.36
fitter = Worker("a", WORK, dict(man=1, age=31, kin=(0.1, 0.85, 0.05), muscle=0.3, weight=0.1, head_round=0.3),
                lambda b: Stance(b, (0, 0.14, 0.50), lean=60, turn=6, bend=0.55, feet=((-0.14, 0.53, 0.156, -6, 62), (0.17, -0.20, SOLE, 12, 0)), nod=10, knees=((-0.15, -0.9, -0.6), (0.20, -1, 0.3)),
                                 hands=(grasp(b, "R", AT + Vector((-0.125, 0.035, HIGH)), (0.96, -0.28, 0), (-0.05, 0.25, 1), 0.015),
                                        grasp(b, "L", AT + Vector((0.125, -0.035, HIGH)), (-0.96, 0.28, 0), (0.05, 0.25, 1), 0.015)),
                                 elbows=((-1, 0.4, 0.1), (1, 0.4, 0.1))),
                vest="fabric_lime", pads=True, hat="shell_white", legs="fabric_navy", hair="fabric_hair_black", glass="glass_lens")
watcher = Worker("b", WATCH, dict(man=1, age=58, kin=(0.05, 0, 0.95), muscle=0.2, weight=0.45, nose_scale_horiz_incr=0.4, chin_jaw_drop_incr=0.3),
                 lambda b: Stance(b, (0, 0.21, 0.80), lean=52, bend=0.5, feet=((-0.17, 0.08, SOLE, -14, 0), (0.17, 0.00, SOLE, 14, 0)), nod=4, face=-10,
                                  hands=(on_knee(b, -1, (-0.168, -0.122, 0.612), (0, -0.75, 0.66)), on_knee(b, 1, (0.165, -0.139, 0.630), (0, -0.75, 0.66))),
                                  elbows=((-0.9, 0.5, 0.1), (0.9, 0.5, 0.1))),
                 beard=True, hat="shell_yellow", sleeves="short", shirt="fabric_navy", legs="fabric_khaki", hair="fabric_hair_grey", glass=None, gloves=None)
show(fitter, watcher)
BOX = spot(0.18, -0.62, 24)
if LOD:
    if LOD == 2:
        part("key", "metal_zinc", tube([AT, AT + Vector((0, 0, HIGH))], 0.014, 5), tube([AT + Vector((-0.20, 0.056, HIGH)), AT + Vector((0.20, -0.056, HIGH))], 0.014, 5), at=[WORK])
        part("box", "plastic_orange", box(0.44, 0.22, 0.20, (0, 0, 0.10)), at=[BOX])
    save()

# --- The key: a bar with a cross handle and a socket
part("key", "metal_zinc", cyl(0.0105, HIGH - 0.03, "z", (*AT.xy, HIGH / 2 + 0.01), 16), tube([AT + Vector((-0.215, 0.060, HIGH)), AT + Vector((0.215, -0.060, HIGH))], 0.0125, 14), cyl(0.019, 0.05, "z", (*AT.xy, HIGH), 18, 0.004), at=[WORK])
part("key_socket", "metal_worn", cyl(0.021, 0.075, "z", (*AT.xy, 0.0385), 6, 0.003), at=[WORK])
# --- The box: a tray with its lid open behind, a long handle, and what is in it
shell = cut(bevel(box(0.44, 0.22, 0.17, (0, 0, 0.087)), (lambda p, d: abs(d.z) > 0.9, 0.018), segs=3), box(0.415, 0.195, 0.30, (0, 0, 0.165)))
part("box_low", "plastic_orange", shell, at=[BOX])
lid = cut(bevel(box(0.44, 0.22, 0.055, (0, 0, 0)), (lambda p, d: abs(d.z) > 0.9, 0.018), segs=3), box(0.415, 0.195, 0.055, (0, 0, -0.012)))
lid.transform(Matrix.Translation((0, 0.110, 0.178)) @ Matrix.Rotation(rad(-108), 4, "X") @ Matrix.Translation((0, -0.110, 0.024)))
part("box_lid", "plastic_orange", lid, at=[BOX])
part("box_trim", "plastic_black", [box(0.050, 0.014, 0.050, (0.13 * k, -0.114, 0.150), 0.003) for k in SIDES], [cyl(0.006, 0.06, "x", (0.14 * k, 0.113, 0.176), 12) for k in SIDES], at=[BOX])
part("tools_bed", "metal_black", box(0.41, 0.19, 0.01, (0, 0, 0.055)), at=[BOX])
part("tools", "metal_zinc", [tube([(-0.17, y, 0.0675), (0.15 - 0.03 * i, y + 0.01, 0.0675)], 0.008, 10) for i, y in enumerate((-0.07, -0.045, -0.02))], [turned([(-0.030, 0), (-0.030, 0.014), (0.030, 0.014), (0.030, 0)], 12, "x", (x, 0.065, 0.075)) for x in (-0.15, -0.07, 0.01)], at=[BOX])
part("tools_grips", "plastic_black", [tube([(0.02, 0.020 + 0.022 * i, 0.076), (0.13, 0.016 + 0.024 * i, 0.078)], 0.0125, 10) for i in range(2)], cyl(0.045, 0.05, "z", (0.145, 0.045, 0.086), 22, 0.004), at=[BOX])
save()
