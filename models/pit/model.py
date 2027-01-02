# texture: 2048
# Where an excavator opens the pavement: the asphalt sawn straight on three sides and torn up on the one towards the machine, and under it crushed stone and earth, a metre deep.
# What was dug out first lies round it, with pieces of the old surface. The machine stands on +Y. Metres, Z up.
# joined: soil stones, soil slabs, soil *, slabs slabs, stones stones, slabs stones, slabs crumbs
# standing apart: any
from ground import *

random.seed(21)
W, AHEAD, NEAR = 3.10, 2.15, 1.95  # of the hole: how wide, and how far it goes from the middle to both ends
g = Relief(5.0, 5.6, seed=133)
x, y = g.x, g.y
fine, tone, dome = g.cells(0.014)
grit, tone_big, big = g.cells(0.050, 0.3)
clods, broad, film = g.cloud(0.13, 1.4), g.cloud(0.9), g.dust(0.6)

# The saw leaves straight edges. Nobody cut the near one: it broke, in pieces.
sawn = np.minimum(np.minimum(x + W / 2, W / 2 - x), y + AHEAD) + 0.006 * (g.cloud(0.05, 1.5) - 0.5)
torn = NEAR - y - 0.34 * (g.cloud(0.55, 1.1) - 0.35) - 0.10 * (g.cloud(0.12, 1.4) - 0.5)
inside = np.minimum(sawn, torn)
open_ = smooth(inside, -0.002, 0.007)
ledge = 0.10 + 0.16 * g.cloud(0.45, 1.2)            # the stone under the asphalt fell back a little
walls = inside + 0.10 * (g.cloud(0.22, 1.3) - 0.5)  # and below that the sides crumble

# The bucket leaves furrows along its way, and the cut of the saw runs on past the corners.
teeth = 0.5 + 0.5 * np.cos(2 * math.pi * x / 0.19 + 2.2 * (broad - 0.5) * 6)
past = np.maximum(smooth(np.abs(np.abs(x) - W / 2), 0.006, 0.003) * smooth(y, -AHEAD - 0.32, -AHEAD - 0.26) * (y < NEAR), smooth(np.abs(y + AHEAD), 0.006, 0.003) * smooth(np.abs(x), W / 2 + 0.30, W / 2 + 0.24))
edge, own, _ = g.cells(0.34, 0.7)
ring = smooth(torn, -0.55, -0.04) * (np.abs(x) < W / 2 + 0.1) * (1 - open_)
crack = smooth(edge, 0.008, 0.003) * ring

# Trodden and spilt earth all round, most where the bucket goes over it, and gone before the sheet ends.
border = smooth(np.abs(y), 2.78, 2.45) * smooth(np.abs(x), 2.48, 2.10)
halo = smooth(inside, -0.95, 0.0) * border
g.lay(halo ** 1.2 * np.clip(1.7 * film - 0.12 + 0.35 * smooth(y, 0.5, 2.4), 0, 0.94), ((0.072, 0.052, 0.036), (0.165, 0.124, 0.086), film), 0.96)
g.lay(0.9 * np.maximum(past * border, crack), (0.012, 0.011, 0.010), 0.95)
# Layers, from the edge in: two of asphalt, crushed stone, earth, and damp clay at the bottom.
g.lay(open_, ((0.018, 0.017, 0.016), (0.13, 0.122, 0.11), smooth(tone, 0.5, 1.0) * dome * 1.5), 0.86)
g.lay(smooth(walls, 0.045, 0.060), ((0.032, 0.029, 0.026), (0.15, 0.138, 0.12), smooth(tone_big, 0.4, 1.0) * big), 0.92)
g.lay(smooth(walls - ledge * 0.6, 0.030, 0.050), ((0.085, 0.074, 0.060), (0.30, 0.275, 0.235), tone_big * smooth(big, 0.15, 0.6)), 0.95)
g.lay(smooth(walls - ledge, 0.10, 0.16), ((0.050, 0.033, 0.020), (0.165, 0.112, 0.070), 0.65 * clods + 0.35 * teeth), 0.96)
deep = np.clip((walls - ledge * 0.5) / 0.95, 0, 1)
damp = smooth(deep + 0.55 * (broad - 0.5), 0.62, 0.98)
g.lay(0.8 * damp, ((0.026, 0.019, 0.013), (0.060, 0.042, 0.028), clods), 0.55)
# The deeper, the less light comes down. The sun never reaches the foot of the walls.
g.tint(1 - open_ * (0.22 + 0.46 * smooth(deep, 0.0, 0.5)) * (1 - 0.25 * smooth(deep, 0.6, 1.0)))
g.tint(1 - 0.55 * open_ * np.exp(-np.clip(walls - ledge - 0.05, 0, 9) / 0.16) * smooth(walls, 0.02, 0.06))
g.height += -0.06 * open_ - 0.05 * smooth(walls, 0.045, 0.060) - 0.16 * smooth(walls - ledge * 0.6, 0.02, 0.06) - 0.62 * np.clip((walls - ledge) / 0.55, 0, 1) * open_
g.height += 0.028 * np.sqrt(np.clip(big, 0, 1)) * tone_big * smooth(walls - ledge * 0.6, 0.03, 0.05) + (0.035 * (clods - 0.5) + 0.020 * (teeth - 0.5)) * smooth(walls - ledge, 0.15, 0.30) + 0.012 * (clods - 0.5) * halo * (1 - open_) + (own - 0.5) * 0.010 * ring - 0.02 * crack
sheet(g)


def height(px, py):
    """A bank of what came out first: along the right of the machine, which the bucket never passes, and round the far end, lower. On its left only what fell off the bucket."""
    wave = lambda v, k, s: noise.noise(Vector((v * k, s, s * 0.7)))  # noqa: E731
    right = (0.40 + 0.13 * wave(py, 0.9, 2)) * float(smooth(np.float64(abs(py + 0.15)), 2.35, 1.35 + 0.3 * wave(px, 2, 8))) - max(0, abs(px + W / 2 + 0.42 + 0.06 * wave(py, 0.8, 5)) - 0.05) * 0.86
    end = (0.24 + 0.09 * wave(px, 1.1, 3)) * float(smooth(np.float64(abs(px + 0.25)), 2.0, 1.2)) - max(0, abs(py + AHEAD + 0.30) - 0.04) * 0.78
    left = (0.10 + 0.05 * wave(py, 1.3, 7)) * float(smooth(np.float64(abs(py - 0.2)), 2.0, 1.2)) - max(0, abs(px - W / 2 - 0.20) - 0.04) * 0.50
    return max(right, end, left) + 0.55 * rough(px, py, 6) - 0.040


bank = lambda n, m: merged([mound(height, np.linspace(-2.44, -W / 2 - 0.03, n), np.linspace(-2.74, 2.45, m), -0.4), mound(height, np.linspace(W / 2 + 0.02, W / 2 + 0.62, n // 2), np.linspace(-2.30, 2.25, m), -0.4),  # noqa: E731
                            mound(height, np.linspace(-W / 2 - 0.03, W / 2 + 0.02, m // 2), np.linspace(-2.74, -AHEAD - 0.03, n // 2), -0.4)])
if LOD == 0:
    soil = on_ground(bank(30, 100))
    part("soil", "earth_soil", soil, sharp=80, detail=1.3)
    part("stones", "earth_gravel", scattered(soil, 130, lambda: (random.gauss(-W / 2 - 0.42, 0.20), random.uniform(-2.2, 2.0)) if random.random() < 0.65 else (random.uniform(-1.4, 1.3), random.gauss(-AHEAD - 0.30, 0.10)), (0.014, 0.060), 0.2), sharp=22, detail=0.9)
    # Pieces of the old surface, black where they broke, thrown on the bank.
    tree, slabs = BVHTree.FromPolygons([v.co for v in soil.vertices], [p.vertices for p in soil.polygons]), []
    for px, py, size, a in ((-2.02, -1.45, 0.30, 15), (-1.86, -0.62, 0.36, 80), (-2.10, 0.28, 0.27, 130), (-1.90, 1.00, 0.33, 200), (-0.95, -2.44, 0.26, 40), (0.10, -2.42, 0.30, 100), (1.00, -2.45, 0.22, 260)):
        spot, up = tree.ray_cast(Vector((px, py, 9)), Vector((0, 0, -1)))[:2]
        outline = [(size * random.uniform(0.72, 1.1) * cos(t), size * random.uniform(0.6, 0.95) * sin(t)) for t in range(0, 360, 48)]
        m = bevel(prism(outline, "z", -0.050, 0.050), (lambda p, d: True, 0.007), segs=1)
        m.transform(Matrix.Translation(spot + up * 0.030) @ Vector((0, 0, 1)).rotation_difference((up + Vector((random.uniform(-0.25, 0.25), random.uniform(-0.25, 0.25), 0))).normalized()).to_matrix().to_4x4() @ Matrix.Rotation(rad(a), 4, "Z"))
        slabs.append(m)
    part("slabs", "earth_asphalt", slabs, sharp=25, detail=1.3)
    part("crumbs", "earth_asphalt", crumbs(90, lambda: (random.uniform(-1.5, 1.9), random.uniform(NEAR + 0.05, 2.62)) if random.random() < 0.6 else (random.uniform(W / 2 + 0.62, 2.30), random.uniform(-2.0, 2.2)), (0.006, 0.036)), sharp=22)
else:
    part("soil", "earth_soil", on_ground(bank(8, 16) if LOD == 2 else mound(height, np.linspace(-2.40, -W / 2 - 0.03, 4), np.linspace(-2.6, 2.3, 6), -0.4)), sharp=70)
save()
