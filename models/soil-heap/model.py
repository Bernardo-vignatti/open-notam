# texture: 2048
# Earth dug out of the pavement and tipped beside it, with clods and broken pieces of the old surface. Metres, Z up.
# joined: soil soil, soil clods, clods clods, slabs soil, slabs slabs, slabs clods, soil stones, stones stones, stones clods, stones slabs
# standing apart: any
from kit import *

random.seed(11)
height = tipped([(-0.75, 0.10, 1.45), (0.95, -0.15, 1.20), (0.15, 0.75, 0.95), (1.75, 0.40, 0.55)], lump=1.5, seed=4)
if LOD:
    n = (15, 11) if LOD == 2 else (6, 5)
    part("soil", "earth_soil", on_ground(mound(height, np.linspace(-3.2, 3.2, n[0]), np.linspace(-2.5, 2.6, n[1]), -0.4)), sharp=70)
    save()
heap = on_ground(mound(height, np.linspace(-3.4, 3.4, 92), np.linspace(-2.7, 2.8, 74), -0.4))
part("soil", "earth_soil", heap, sharp=80, detail=1.4)
part("clods", "earth_soil", scattered(heap, 90, lambda: (random.uniform(-2.8, 2.9), random.uniform(-2.1, 2.2)), (0.035, 0.17), 0.30), sharp=30, detail=0.8)
part("stones", "earth_stone", scattered(heap, 60, lambda: (random.uniform(-2.8, 2.9), random.uniform(-2.1, 2.2)), (0.020, 0.09), 0.25), sharp=22, detail=0.8)
slabs = []
tree = BVHTree.FromPolygons([v.co for v in heap.vertices], [p.vertices for p in heap.polygons])
for x, y, size, a in ((-1.75, -0.75, 0.34, 20), (-0.35, -1.25, 0.42, 75), (1.55, -1.05, 0.30, 140), (0.75, -1.15, 0.24, 200), (-1.9, 0.75, 0.30, 300), (2.0, 0.95, 0.27, 40)):
    spot, up = tree.ray_cast(Vector((x, y, 9)), Vector((0, 0, -1)))[:2]
    ring_ = [(size * random.uniform(0.7, 1.1) * cos(t), size * random.uniform(0.6, 0.95) * sin(t)) for t in range(0, 360, 52)]
    m = bevel(prism(ring_, "z", -0.055, 0.055), (lambda p, d: True, 0.008), segs=1)
    m.transform(Matrix.Translation(spot + up * 0.025) @ Vector((0, 0, 1)).rotation_difference((up + Vector((random.uniform(-0.3, 0.3), random.uniform(-0.3, 0.3), 0))).normalized()).to_matrix().to_4x4() @ Matrix.Rotation(rad(a), 4, "Z"))
    slabs.append(m)
part("slabs", "concrete_grey", slabs, detail=1.2)
save()
