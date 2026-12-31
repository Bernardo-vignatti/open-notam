# texture: 2048
# A trench for a drain: the asphalt was cut straight, the digger threw the earth to one side, and a plank lets people cross. Metres, Z up.
# joined: soil stones, plank soil, stones stones
# standing apart: any
from ground import *

random.seed(8)
W, L = 0.90, 5.0
g = Relief(2.6, L + 0.4, seed=91)
x, y = g.x, g.y
ends = np.minimum(L / 2 - y, y + L / 2) - 0.12 - 0.05 * g.cloud(0.3)
sides = np.minimum(x + W / 2, W / 2 - x)
inside = np.minimum(sides + 0.012 * g.line(0.5) * 0.5, ends) + 0.012 * (g.cloud(0.06, 1.5) - 0.5)
open_ = smooth(inside, -0.002, 0.006)
walls = inside + 0.055 * (g.cloud(0.14, 1.3) - 0.5)  # below the asphalt the sides crumble
fine, tone, dome = g.cells(0.014)
grit, tone_big, big = g.cells(0.045, 0.3)
clods, broad = g.cloud(0.10, 1.4), g.cloud(0.6)
# Trodden and spilt earth around it.
film = g.dust(0.5)
border = smooth(np.abs(y), 2.68, 2.50) * smooth(np.abs(x), 1.29, 1.12)
halo = smooth(inside, -0.72, -0.02) * border * np.clip(1.7 * film - 0.05, 0, 0.92)
g.lay(halo, ((0.075, 0.053, 0.035), (0.160, 0.118, 0.080), film), 0.96)
# Layers, from the edge in: asphalt, crushed stone, earth. Deeper is darker, and the bottom is nearly black.
g.lay(open_, ((0.020, 0.019, 0.018), (0.12, 0.112, 0.10), smooth(tone, 0.5, 1.0) * dome * 1.4), 0.88)
g.lay(smooth(walls, 0.040, 0.052), ((0.055, 0.047, 0.038), (0.22, 0.20, 0.17), tone_big * smooth(big, 0.2, 0.6)), 0.95)
g.lay(smooth(walls, 0.105, 0.135), ((0.040, 0.026, 0.016), (0.120, 0.080, 0.050), clods), 0.96)
deep = np.clip((walls - 0.03) / 0.34, 0, 1)
g.tint(1 - open_ * (0.35 + 0.60 * np.sqrt(deep)))
g.height += -0.05 * open_ - 0.75 * np.clip((walls - 0.03) / 0.40, 0, 1) * open_ + 0.02 * big * tone_big * smooth(walls, 0.04, 0.05) * smooth(walls, 0.13, 0.11) + 0.012 * (clods - 0.5) * np.maximum(halo, open_)
sheet(g)


def height(px, py):
    """The heap on one side, and a low lip of earth on the other, which hides that the hole has no depth."""
    end = float(smooth(np.float64(abs(py)), 2.62, 1.75 + 0.35 * noise.noise(Vector((px, 3, 0)))))
    crest = 1.05 + 0.10 * noise.noise(Vector((py * 0.7, 5, 0)))
    tall = 0.40 + 0.16 * noise.noise(Vector((py * 0.9, 9, 1)))
    heap = tall * end - max(0, abs(px - crest) - 0.04) * 0.78
    lip = (0.055 + 0.030 * noise.noise(Vector((py * 1.7, 1, 4)))) * end - max(0, abs(px + 0.60) - 0.03) * 0.42
    near = (0.045 + 0.02 * noise.noise(Vector((py * 1.9, 2, 7)))) * end - max(0, abs(px - 0.58) - 0.03) * 0.42
    return max(heap, lip, near) + (0.55 * rough(px, py, 3) - 0.045) * (0.35 + 0.65 * (px > 0.5))


if LOD == 0:
    heap = on_ground(merged([mound(height, np.linspace(0.47, 1.85, 40), np.linspace(-2.75, 2.75, 130), -0.4), mound(height, np.linspace(-0.92, -0.47, 14), np.linspace(-2.75, 2.75, 130), -0.4)]))
    part("soil", "earth_soil", heap, sharp=80, detail=1.2)
    part("stones", "earth_gravel", scattered(heap, 150, lambda: (random.gauss(1.05, 0.28), random.uniform(-2.3, 2.3)), (0.012, 0.055), 0.2), sharp=22, detail=0.9)
    part("crumbs", "earth_asphalt", crumbs(70, lambda: (random.uniform(-1.18, -0.98), random.uniform(-2.4, 2.4)) if random.random() < 0.6 else (random.uniform(-1.0, 0.4), random.choice(SIDES) * random.uniform(2.50, 2.66)), (0.006, 0.030)), sharp=22)
    # Two planks side by side, resting on the earth of both sides.
    tops = [max(height(px, py) for px in np.linspace(a, b, 12) for py in np.linspace(-1.55, -1.05, 12)) for a, b in ((-0.75, -0.5), (0.5, 0.75))]
    tilt = math.degrees(math.atan2(tops[1] - tops[0], 1.25))
    part("plank", "wood_plank", [move(rot(bevel(box(1.62, 0.225, 0.045), (lambda *_: True, 0.004), segs=1), 0, -tilt, 1.5 * k), 0, -1.30 + 0.121 * k, sum(tops) / 2 + 0.018) for k in SIDES], detail=1.6)
else:
    n = (6, 16) if LOD == 2 else (3, 5)
    part("soil", "earth_soil", on_ground(mound(height, np.linspace(0.5, 1.75, n[0]), np.linspace(-2.6, 2.6, n[1]), -0.4)), sharp=70)
    if LOD == 2:
        part("lip", "earth_soil", on_ground(mound(height, np.linspace(-0.9, -0.48, 4), np.linspace(-2.6, 2.6, 16), -0.4)), sharp=70)
        part("plank", "wood_plank", box(1.62, 0.47, 0.045, (0, -1.30, 0.12)))
save()
