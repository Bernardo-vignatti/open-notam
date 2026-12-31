# texture: 2048
# Cement in sacks on a pallet, partly used, and empty pallets beside it. Metres, Z up.
# joined: pallets pallets, sacks sacks, sacks pallets, nails pallets
# standing apart: 2
from kit import *

FULL, EMPTY = (-0.68, 0.0), (0.72, 0.05)


def pallet(x, y, z, turn_=0.0):
    boards = [box(1.20, w, 0.022, (0, v, 0.133)) for v, w in ((-0.3275, 0.145), (-0.1725, 0.10), (0, 0.145), (0.1725, 0.10), (0.3275, 0.145))]
    boards += [box(0.145, 0.80, 0.022, (u, 0, 0.111)) for u in (-0.5275, 0, 0.5275)] + [box(0.145, 0.145, 0.078, (u, v, 0.061)) for u in (-0.5275, 0, 0.5275) for v in (-0.3275, 0, 0.3275)]
    boards += [box(1.20, 0.10 if v else 0.145, 0.022, (0, v, 0.011)) for v in (-0.35, 0, 0.35)]
    return [move(rot(bevel(m, (lambda p, d: True, 0.0025), segs=1) if not LOD else m, z=turn_), x, y, z) for m in boards]


if LOD:
    if LOD == 2:
        part("pallets", "wood_plank", [box(1.2, 0.8, 0.13, (*FULL, 0.075)), [box(1.2, 0.8, 0.10, (EMPTY[0] + 0.02 * (i % 2), EMPTY[1], 0.075 + 0.144 * i)) for i in range(5)]])
        part("sacks", "fabric_sack", [box(1.16, 0.78, 0.115, (*FULL, 0.205 + 0.122 * i)) for i in range(5)], box(0.55, 0.78, 0.115, (FULL[0] - 0.29, FULL[1], 0.815)))
    else:
        part("pallets", "wood_plank", box(1.2, 0.8, 0.72, (*EMPTY, 0.36)))
        part("sacks", "fabric_sack", box(1.18, 0.8, 0.80, (*FULL, 0.40)))
    save()

random.seed(8)
part("pallets", "wood_plank", pallet(*FULL, 0), [m for i in range(5) for m in pallet(EMPTY[0] + random.uniform(-0.02, 0.02), EMPTY[1] + random.uniform(-0.02, 0.02), 0.1441 * i, random.uniform(-2.2, 2.2))])


def sack(x, y, z, turn_):
    """A paper sack, full and heavy: flat below, swollen on top, with its ends folded."""
    wide, long, high, rows = 0.385, 0.565, 0.124, []
    waves = [random.uniform(0, 6) for _ in range(4)]
    for t in np.linspace(-1, 1, 11):
        thick = high * (1 - abs(t) ** 5 * 0.72)
        row = []
        for u, v in rect(2, 2, r=0.62, segs=4):
            w = wide * (1 - 0.05 * abs(t) ** 4) * u / 2
            h = 0.5 * thick * (v + 1) + (0.004 * math.sin(9 * t + waves[0]) + 0.003 * math.sin(7 * u + 5 * t + waves[1])) * (v > 0)
            row.append((w, long * t / 2 + 0.004 * math.sin(5 * u + waves[2]), h + (high - thick) * 0.25))
        rows.append(row)
    return move(rot(outwards(loft(rows)), z=turn_ + random.uniform(-2, 2)), x + random.uniform(-0.006, 0.006), y + random.uniform(-0.006, 0.006), z)


sacks = []
for i in range(6):
    z = 0.1445 + 0.1195 * i
    layer = [(-0.290, -0.197, 90), (-0.290, 0.197, 90), (0.290, -0.197, 90), (0.290, 0.197, 90)] if i % 2 else [(-0.395, 0.0, 0), (0.0, 0.0, 0), (0.395, 0.0, 0)]
    for x, y, a in layer[:2] if i == 5 else layer:
        sacks.append(sack(FULL[0] + x, FULL[1] + y, z, a))
part("sacks", "fabric_sack", sacks, detail=1.3)
save()
