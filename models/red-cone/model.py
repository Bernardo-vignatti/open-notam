# texture: 1024
# Red cone of Canadian aerodromes, 0.90 m, with two reflective sleeves and a red lamp that stays on. Metres, Z up.
# joined: cone sleeves, cone base, cone lips, sleeves lips, flasher* *, red *, lamp_bolt *, lamp_foot *
from kit import *

FINISHES["plastic_signal"] = dict(color=(0.74, 0.035, 0.025), rough=0.48)
OUT = [(0.055, 0.166), (0.070, 0.166), (0.080, 0.150), (0.865, 0.030), (0.896, 0.030), (0.900, 0.022), (0.900, 0.0)]
at = lambda z: 0.150 - (z - 0.08) * 0.15287  # noqa: E731
if LOD:
    n = 8 if LOD == 2 else 5
    part("base", "rubber_tyre", box(0.46, 0.46, 0.055, (0, 0, 0.028)))
    part("cone", "plastic_signal", turned([(0.055, 0), (0.055, 0.155), (0.895 if LOD == 2 else 1.0, 0.030), (0.895 if LOD == 2 else 1.0, 0)], n, "z"))
    if LOD == 2:
        part("sleeves", "reflect_white", [turned([(a, at(a) - 0.02), (a, at(a) + 0.006), (b, at(b) + 0.006), (b, at(b) - 0.02)], n, "z") for a, b in ((0.32, 0.47), (0.58, 0.68))])
        part("lamp_body", "plastic_yellow", box(0.10, 0.06, 0.11, (0, 0, 0.985)))
    part("red", "lamp_red", box(0.13, 0.05, 0.13, (0, 0, 1.11)))
    save()

part("base", "rubber_tyre", bevel(prism(rect(0.46, 0.46, r=0.07, segs=5), "z", 0.012, 0.048), (lambda p, d: p.z > 0.04, 0.010), segs=2), prism(rect(0.40, 0.40, r=0.06, segs=5), "z", 0.044, 0.062), [box(0.09, 0.09, 0.02, (0.16 * i, 0.16 * j, 0.010), 0.005, 1) for i in SIDES for j in SIDES])
# Under each sleeve it is a little thinner: with fewer faces it would come through.
part("cone", "plastic_signal", turned([(0.055, 0.0), *OUT[:3], (0.318, at(0.318)), (0.322, at(0.322) - 0.003), (0.468, at(0.468) - 0.003), (0.472, at(0.472)), (0.578, at(0.578)), (0.582, at(0.582) - 0.003), (0.678, at(0.678) - 0.003), (0.682, at(0.682)), *OUT[3:]], 44, "z"), detail=1.2)
part("sleeves", "reflect_white", [turned([(a, at(a) - 0.0035), (a, at(a) + 0.0016), (b, at(b) + 0.0016), (b, at(b) - 0.0035)], 44, "z") for a, b in ((0.32, 0.47), (0.58, 0.68))])
part("lips", "plastic_signal", [torus(at(z) + 0.001, 0.004, (0, 0, z), "z", 36, 6) for z in (0.308, 0.482, 0.568, 0.692)], detail=0.6)
part("lamp_foot", "plastic_black", cyl(0.036, 0.050, "z", (0, 0, 0.915), 20, 0.004))
flasher(0, 0, 0.938, "red", 0.8)
save()
