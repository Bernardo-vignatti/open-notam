# texture: 2048
# Crushed stone for the new base, tipped in one load. Metres, Z up.
# joined: gravel gravel, gravel stones, stones stones
# standing apart: any
from kit import *

random.seed(12)
height = tipped([(-0.35, 0.0, 1.55), (0.75, 0.15, 1.15)], slope=0.70, lump=0.45, seed=9, soft=0.22)
if LOD:
    n = (13, 11) if LOD == 2 else (6, 5)
    part("gravel", "earth_gravel", on_ground(mound(height, np.linspace(-2.9, 2.9, n[0]), np.linspace(-2.5, 2.5, n[1]), -0.4)), sharp=70)
    save()
heap = on_ground(mound(height, np.linspace(-3.1, 3.1, 88), np.linspace(-2.7, 2.7, 78), -0.4))
part("gravel", "earth_gravel", heap, sharp=80, detail=1.4)


def low_down():
    a, r = random.uniform(0, 360), 2.45 * random.random() ** 0.45
    return 0.1 + r * cos(a) * 1.08, r * sin(a) * 0.95


part("stones", "earth_gravel", scattered(heap, 330, low_down, (0.022, 0.075), 0.22), sharp=22, detail=0.9)
save()
