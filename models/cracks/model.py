# texture: 1024
# Asphalt that has had too many wheels over it: a long crack with branches, and small blocks where it gave way. Metres, Z up.
# standing apart: any
from ground import *

random.seed(4)
g = Relief(4.0, 4.0, seed=41)
x, y = g.x, g.y
wander = 0.15 * g.line(1.5, 0.9) + 0.010 * g.line(0.07, 1.4)
long_ = np.abs(x - 0.55 - wander)
# Where the wheels pass the net is dense, and it thins out around.
far = np.hypot((x + 0.35) / 1.15, y / 1.6) + 0.5 * (g.cloud(0.8) - 0.5)
net = smooth(far, 1.02, 0.80)
edge, own, _ = g.cells(0.20, 0.45)
wide, _, _ = g.cells(0.85, 0.5)
fray = g.cloud(0.02, 1.4)
thin = (0.0016 + 0.0040 * smooth(far, 1.0, 0.3) * g.cloud(0.4)) * (0.65 + 0.7 * fray)
crack = smooth(edge, thin * 1.6, thin * 0.7) * smooth(net + 0.35 * (g.cloud(0.25) - 0.5), 0.35, 0.60)
reach = smooth(np.hypot(x / 1.85, y / 1.85) + 0.35 * (g.cloud(0.9) - 0.5), 0.98, 0.80)
crack = np.maximum(crack, smooth(wide, thin * 1.7, thin * 0.8) * reach)
half = (0.0035 + 0.0050 * g.cloud(0.35)) * (0.6 + 0.8 * fray)
fade = smooth(np.abs(y) + 0.2 * (g.cloud(0.3) - 0.5), 1.95, 1.75)
main = smooth(long_, half * 1.4, half * 0.8) * fade
crack = np.maximum(crack, main)
# Corners of blocks that broke off, and the stones that show there.
stones, tone, dome = g.cells(0.011)
spall = smooth(np.minimum(np.where(net > 0.5, edge, 9), long_), 0.030, 0.016) * smooth(g.cloud(0.16, 1.2), 0.74, 0.82) * np.maximum(net, fade * smooth(long_, 0.10, 0.03))
# Fine dust that the rain pumps out of the cracks, and the dark of old bitumen beside them.
near = np.maximum(g.blur(crack, 0.035) * 3.2, g.blur(main, 0.05) * 2.4)
g.lay(np.clip(near, 0, 1) * (0.10 + 0.40 * g.cloud(0.25, 1.1)), (0.215, 0.195, 0.165), 0.95)
g.lay(net * (0.04 + 0.16 * own), (0.045, 0.043, 0.041), 0.9)
g.lay(spall * 0.95, ((0.040, 0.038, 0.036), (0.20, 0.185, 0.165), smooth(tone, 0.45, 0.95) * dome * 1.5), 0.85)
g.lay(crack, (0.010, 0.009, 0.009), 0.95)
g.height += (own - 0.5) * 0.004 * net - 0.007 * spall * (1 - 0.5 * dome) - 0.022 * crack
sheet(g)


def beside():
    v = random.uniform(-1.6, 1.6)
    row = int((v / 4 + 0.5) * g.size)
    return (0.55 + float(wander[row, 0]) + random.gauss(0, 0.05), v) if random.random() < 0.5 else (random.gauss(-0.35, 0.45), random.gauss(0, 0.6))


if LOD < 2:
    part("crumbs", "earth_asphalt", crumbs(80, beside, (0.004, 0.017)), sharp=22)
save()
