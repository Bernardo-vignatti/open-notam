# texture: 1024
# Plastic drum for closed lanes, ballasted by a rubber ring, with an amber lamp. Metres, Z up.
# joined: drum bands, drum base, handle drum, lamp_foot handle, lamp_foot lamp_foot, lamp_foot beacon, handle handle
from kit import *

STEPS = [(0.045, 0.292), (0.215, 0.286), (0.225, 0.268), (0.390, 0.263), (0.400, 0.248), (0.565, 0.243), (0.575, 0.229), (0.740, 0.224), (0.750, 0.211), (0.905, 0.206), (0.935, 0.185), (0.940, 0.0)]
if LOD:
    n = 9 if LOD == 2 else 6
    if LOD == 2:
        part("drum", "plastic_orange", turned([(0, 0), (0, 0.30), (0.93, 0.205), (0.93, 0)], n, "z"))
        part("bands", "reflect_white", [turned([(a, r - 0.02), (a, r), (b, r - 0.014), (b, r - 0.034)], n, "z") for a, b, r in ((0.225, 0.39, 0.292), (0.575, 0.74, 0.256))])
        part("base", "rubber_tyre", cyl(0.36, 0.07, "z", (0, 0, 0.035), n))
    else:
        part("drum", "plastic_orange", turned([(0, 0), (0, 0.31), (0.93, 0.205), (0.93, 0)], n, "z"))
    part("beacon", "lamp_beacon", box(0.05, 0.16, 0.16, (0, 0, 1.09)))
    save()
part("base", "rubber_tyre", bevel(cut(prism(circle(0.385, segs=8, start=22.5, end=382.5), "z", 0.0, 0.075), cyl(0.270, 0.3, "z", segs=36)), (lambda p, d: p.z > 0.06 and math.hypot(p.x, p.y) > 0.3, 0.016), segs=2))
# There is no drum under the bands: with fewer faces it would come through them.
WRAP = [(0.233, 0.2677), (0.382, 0.2633), (0.583, 0.2287), (0.732, 0.2243)]
AROUND = [[(0.012, 0.0), (0.012, 0.262), (0.045, 0.266), *STEPS[:3], WRAP[0]], [WRAP[1], *STEPS[3:7], WRAP[2], (0.583, 0.20), (0.382, 0.20)], [WRAP[3], *STEPS[7:]]]
part("drum", "plastic_orange", [outwards(turned(ring, 44, "z")) for ring in AROUND], detail=1.2)
part("bands", "reflect_white", [turned([(a, ra - 0.001), (a, ra + 0.0018), (b, rb + 0.0018), (b, rb - 0.001)], 44, "z") for (a, ra), (b, rb) in (WRAP[:2], WRAP[2:])])
part("handle", "plastic_orange", [cyl(0.021, 0.07, "z", (0.105 * k, 0, 0.970), 14, 0.004) for k in SIDES], tube([(-0.105, 0, 1.0), (0.105, 0, 1.0)], 0.019, 14))
part("lamp_foot", "plastic_yellow", bevel(box(0.115, 0.075, 0.095, (0, 0, 1.055)), (lambda p, d: True, 0.012), segs=2), cyl(0.012, 0.10, "y", (0, 0, 1.0), 12))
part("lamp_ring", "plastic_black", pipe(0.098, 0.082, 0.052, "y", (0, 0, 1.188), 30))
part("beacon", "lamp_beacon", [turned([(0, 0), (0, 0.083), (0.012, 0.080), (0.030, 0.055), (0.036, 0.0)] if k > 0 else [(0, 0), (-0.036, 0), (-0.030, 0.055), (-0.012, 0.080), (0, 0.083)], 26, "y", (0, 0, 1.188)) for k in SIDES])
save()
