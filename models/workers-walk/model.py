# texture: 2048
# Somebody on the way from one end of the site to the other, with a bucket of tools. Metres, Z up, walking to -Y.
# standing apart: any
# one body: a_
# joined: a_* a_*, pail* pail*, pail* a_*
from people import *

HERE = spot(0, 0, 0)
GRIP = Vector((0.262, -0.020, 0.868))
walker = Worker("a", HERE, dict(man=1, age=34, kin=(0.6, 0, 0.4), muscle=0.4, tall=0.1, head_diamond=0.4),
                lambda b: Stance(b, (0, 0.0, None), lean=4, roll=3, turn=9, feet=((-0.085, -0.33, SOLE + 0.017, -4, -14), (0.085, 0.36, SOLE + 0.115, 6, 36)), nod=0, face=-6,
                                 hands=(loose(-1, ahead=0.48, turned=0.30, out=0.10),
                                        grasp(b, "L", GRIP, (0, -1, 0), (0.25, 0, 1), 0.0125))),
                skin="skin_brown", hat="shell_yellow", vest="fabric_orange", legs="fabric_denim", shirt="fabric_grey", hair="fabric_hair_black", glass="glass_lens")
show(walker)
PAIL = HERE @ Matrix.Translation(GRIP + Vector((0, 0, -0.455))) @ Matrix.Rotation(rad(4), 4, "X")
if LOD:
    if LOD == 2:
        part("pail", "plastic_black", turned([(0, 0), (0, 0.11), (0.28, 0.14), (0.28, 0)], 8, "z"), at=[PAIL])
        part("pail_handle", "metal_zinc", tube([(0, 0, 0.27), (0, 0, 0.455)], 0.012, 4), at=[PAIL])
    save()
part("pail", "plastic_black", turned([(0, 0), (0, 0.108), (0.008, 0.113), (0.270, 0.139), (0.272, 0.147), (0.284, 0.147), (0.284, 0.134), (0.012, 0.106), (0.012, 0)], 36, "z"), at=[PAIL])
part("pail_handle", "metal_zinc", tube([(0, 0.150 * cos(a), 0.262 + 0.193 * sin(a)) for a in np.linspace(4, 176, 19)], 0.0032, 6), [cyl(0.011, 0.016, "y", (0, 0.146 * k, 0.266), 12, 0.002) for k in SIDES], at=[PAIL])
part("pail_grip", "plastic_black", tube([(0, -0.050, 0.447), (0, 0, 0.4565), (0, 0.050, 0.447)], 0.0125, 12, 0.04), at=[PAIL])
part("pail_tools", "wood_handle", [tube([(x, y, 0.016), (x * 2.2, y * 2.2, h)], r, 10) for x, y, h, r in ((0.035, 0.03, 0.40, 0.013), (-0.03, 0.035, 0.36, 0.012), (-0.02, -0.04, 0.43, 0.014))], at=[PAIL])
part("pail_heads", "metal_worn", box(0.030, 0.115, 0.030, (-0.045, -0.090, 0.440), 0.004), at=[PAIL])
save()
