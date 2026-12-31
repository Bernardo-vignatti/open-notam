# texture: 2048
# Drain pipes for the trench, stacked on timber and wedged. Metres, Z up, they lie along Y.
# joined: pipes pipes, pipes timbers, wedges timbers, wedges pipes, straps pipes
from kit import *

RO, RI, LONG = 0.300, 0.238, 2.40
BASE = 0.10 + RO
SPOTS = [(-0.61, BASE), (0, BASE), (0.61, BASE), (-0.305, BASE + 0.5285), (0.305, BASE + 0.5285), (0, BASE + 1.057)]
if LOD:
    n = 9 if LOD == 2 else 6
    if LOD == 2:
        part("pipes", "concrete_grey", [turned([(-1.2, RI), (-1.2, RO), (1.2, RO), (1.2, RI)], n, "y", (x, 0, z)) for x, z in SPOTS])
        part("timbers", "wood_pine", [box(1.95, 0.10, 0.10, (0, y, 0.05)) for y in (-0.75, 0.75)])
    else:
        part("pipes", "concrete_grey", prism([(-0.91, 0.1), (0.91, 0.1), (0.91, 0.55), (0.15, 1.75), (-0.15, 1.75), (-0.91, 0.55)], "y", -1.2, 1.2))
    save()
line = [(-1.2, RI + 0.012), (-1.2, RO - 0.030), (-1.192, RO - 0.022), (-1.09, RO - 0.022), (-1.08, RO - 0.004), (-1.06, RO), (1.19, RO), (1.2, RO - 0.010), (1.2, RI + 0.045), (1.11, RI + 0.040), (1.10, RI)]
at = [Matrix.Translation((x, 0.02 * ((i * 7) % 5 - 2), z)) @ Matrix.Rotation(rad(57 * i), 4, "Y") @ Matrix.Rotation(math.pi * (i % 2), 4, "Z") for i, (x, z) in enumerate(SPOTS)]
pipe_ = outwards(turned(line + [(-1.2, RI)], 44, "y"))
laid = []
for matrix in at:
    m = copy(pipe_)
    m.transform(matrix)
    laid.append(m)
part("pipes", "concrete_grey", laid)  # each with its own stains
part("timbers", "wood_pine", [bevel(box(1.98, 0.10, 0.10, (0.01 * k, 0.75 * k, 0.05)), (lambda p, d: True, 0.005), segs=1) for k in SIDES])
part("wedges", "wood_pine", [prism([(k * 0.735, 0.0995), (k * 0.955, 0.0995), (k * 0.955, 0.215)], "y", y - 0.045, y + 0.045) for k in SIDES for y in (-0.75, 0.75)])
belt = lambda r: [(x + r * cos(t), z + r * sin(t)) for (x, z), a, b in (((0.61, BASE), -58, 30), ((0, BASE + 1.057), 30, 150), ((-0.61, BASE), 150, 238)) for t in np.linspace(a, b, 9)]  # noqa: E731
part("straps", "fabric_orange", [prism(belt(RO + 0.0045) + belt(RO + 0.0015)[::-1], "y", y - 0.024, y + 0.024) for y in (-0.45, 0.45)])
save()
