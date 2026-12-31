# texture: 2048
# Wooden drum of cable for the new runway lights, held by wedges. Metres, Z up, its axle along X.
# joined: hub hub, planks planks, planks core, cable core, cable planks, bolts planks, hub planks, hub core, end cable, wedges planks, rims planks, end planks, planks hub
from kit import *

R, HALF, CORE = 0.72, 0.415, 0.34
C = R
if LOD:
    n = 14 if LOD == 2 else 8
    if LOD == 2:
        part("planks", "wood_plank", [cyl(R, 0.06, "x", (HALF * k, 0, C), n) for k in SIDES])
        part("cable", "plastic_black", cyl(0.56, 0.78, "x", (0, 0, C), n))
        part("wedges", "wood_pine", [prism([(0.18 * k, 0), (0.50 * k, 0), (0.50 * k, 0.16)], "x", x - 0.05, x + 0.05) for k in SIDES for x in (-HALF, HALF)])
    else:
        part("planks", "wood_plank", [cyl(R, 0.06, "x", (HALF * k, 0, C), n) for k in SIDES])
        part("cable", "plastic_black", cyl(0.56, 0.78, "x", (0, 0, C), 6))
    save()
round_ = lambda x0, x1: cyl(R - 0.004, x1 - x0, "x", ((x0 + x1) / 2, 0, C), 56)  # noqa: E731
planks = []
for k in SIDES:
    for layer, (x0, x1) in enumerate(((HALF - 0.029, HALF - 0.001), (HALF + 0.001, HALF + 0.029))):
        for i in range(10):
            a = -R + 0.144 * i
            m = box(x1 - x0, 0.1405, 1.6, (k * (x0 + x1) / 2, a + 0.072, 0)) if layer else box(x1 - x0, 1.6, 0.1405, (k * (x0 + x1) / 2, 0, a + 0.072))
            m = rot(m, x=9 if k > 0 else -14)
            planks.append(common(move(m, 0, 0, C), round_(-1, 1)))
part("planks", "wood_plank", planks, detail=1.2)
part("rims", "metal_rusty", [outwards(turned([((HALF - 0.012) * k, R - 0.006), ((HALF - 0.012) * k, R), ((HALF + 0.012) * k, R), ((HALF + 0.012) * k, R - 0.006)], 56, "x", (0, 0, C))) for k in SIDES], detail=0.5)
part("core", "wood_plank", [move(rot(box(2 * HALF - 0.056, 0.110, 0.022, (0, 0, CORE - 0.012)), x=20 * i), 0, 0, C) for i in range(18)], detail=0.4)
# Cable: turns side by side; the last layer stops half way.
r = 0.0165
turns = lambda R_, x0, x1: [(x, R_ + r * h) for i in range(round((x1 - x0) / (2 * r))) for x, h in ((x0 + 2 * r * i + 0.15 * r, 0.62), (x0 + 2 * r * i + 0.6 * r, 0.92), (x0 + 2 * r * (i + 1) - 0.6 * r, 0.92), (x0 + 2 * r * (i + 1) - 0.15 * r, 0.62))]  # noqa: E731
line = turns(0.585, -0.383, 0.115) + turns(0.555, 0.117, 0.383)
part("cable", "plastic_black", outwards(turned([(-0.383, 0.35), *line, (0.383, 0.35)], 48, "x", (0, 0, C))), detail=1.1)
part("end", "plastic_black", tube(curve([(0.132, -0.495, C + 0.300), (0.134, -0.594, C), (0.15, -0.655, C - 0.36), (0.18, -0.80, 0.10), (0.20, -0.98, r), (0.05, -1.22, r), (-0.22, -1.18, r)], 7), r, 10))
part("hub", "metal_rusty", [cut(cyl(0.115, 0.012, "x", ((HALF + 0.034) * k, 0, C), 28, 0.003), cyl(0.045, 0.1, "x", (HALF * k, 0, C), 20)) for k in SIDES] + [pipe(0.055, 0.046, 0.98, "x", (0, 0, C), 20)])
part("bolts", "metal_rusty", [cyl(0.020, 0.018, "x", ((HALF + 0.034) * k, 0.285 * cos(a), C + 0.285 * sin(a)), 6) for k in SIDES for a in range(15, 375, 60)] + [cyl(0.008, 0.006, "x", ((HALF + 0.030) * k, q * cos(a), C + q * sin(a)), 6) for k in SIDES for q in (0.46, 0.63) for a in range(0, 360, 24)], detail=0.6)
part("words", "paint_decal", [move(rot(letters(t, h), z=90 * k), (HALF + 0.0300) * k, 0, C + z) for k in SIDES for t, h, z in (("AIRFIELD LIGHTING", 0.050, 0.385), ("5 KV  6 MM", 0.050, -0.385))], detail=0.8)
part("wedges", "wood_pine", [prism([(0.215 * j, 0), (0.52 * j, 0), (0.52 * j, 0.150), (0.44 * j, 0.150)], "x", x - 0.05, x + 0.05) for j in SIDES for x in (-HALF, HALF)])
save()
