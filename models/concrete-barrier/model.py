# texture: 2048
# Concrete safety barrier, three metres, with openings for the forks and for the water. Metres, Z up, it lies along X.
# joined: loops barrier, studs barrier
from kit import *

SIDE = [(-0.300, 0.0), (-0.300, 0.075), (-0.125, 0.330), (-0.076, 0.810), (0.076, 0.810), (0.125, 0.330), (0.300, 0.075), (0.300, 0.0)]
if LOD:
    part("barrier", "concrete_grey", prism(SIDE, "x", -1.5, 1.5))
    if LOD == 2:
        part("studs", "reflect_orange", [box(0.10, 0.02, 0.06, (x, 0.098 * k, 0.70)) for x in (-1.1, 0, 1.1) for k in SIDES])
    save()
body = bevel(prism(fillet([(*p, 0.02 if 0 < i < 7 else 0) for i, p in enumerate(SIDE)], segs=3), "x", -1.5, 1.5), (lambda p, d: abs(p.x) > 1.49 and abs(d.x) < 0.1, 0.014), segs=2)
body = cut(body, [box(0.42, 0.9, 0.070, (0.80 * k, 0, 0.034), 0.012) for k in SIDES], box(0.30, 0.9, 0.040, (0, 0, 0.018), 0.008), prism([(-1.52, -0.035), (-1.455, -0.022), (-1.455, 0.022), (-1.52, 0.035)], "z", 0.12, 0.90))
# Chips where the forks and the chains hit.
random.seed(6)
chips = []
for _ in range(13):
    x, k = random.uniform(-1.4, 1.4), random.choice(SIDES)
    y, z = random.choice(((0.080, 0.812), (0.303, 0.0), (0.303, 0.078)))
    chips.append(move(stone(random.uniform(0.018, 0.042)), x, y * k, z))
chips += [move(stone(0.055), 1.5, 0.08, 0.80), move(stone(0.06), -1.5, -0.27, 0.08), move(stone(0.05), 1.5, -0.29, 0.03)]
part("barrier", "concrete_grey", cut(body, *chips), sharp=40)
part("key", "concrete_grey", prism([(1.49, -0.030), (1.555, -0.018), (1.555, 0.018), (1.49, 0.030)], "z", 0.13, 0.78), detail=0.8)
part("loops", "metal_rusty", [tube([(0.72 * k - 0.055, 0, 0.79), (0.72 * k - 0.055, 0, 0.855), (0.72 * k + 0.055, 0, 0.855), (0.72 * k + 0.055, 0, 0.79)], 0.009, 10, 0.03) for k in SIDES])
part("studs", "plastic_black", [move(rot(box(0.110, 0.016, 0.066, r=0.005), 5.8 * k), x, 0.090 * k, 0.70) for x in (-1.1, 0, 1.1) for k in SIDES])
part("reflectors", "reflect_orange", [move(rot(box(0.094, 0.004, 0.050), 5.8 * k), x, 0.0995 * k, 0.701) for x in (-1.1, 0, 1.1) for k in SIDES])
save()
