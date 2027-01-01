# texture: 1024
# A slab of concrete being poured: the old one is gone, boards hold the new one, and the steel still shows where the mixer pours. Its chute comes from -Y. Metres, Z up.
# standing apart: any
# joined: bars bars, bars heap, bars boards, pegs boards, crumbs crumbs, crumbs heap, screed_legs screed, bars chairs, chairs chairs
from ground import *

random.seed(31)
W, L, HIGH, POURED = 3.8, 5.0, 0.055, -1.30     # wide, long, how high the boards stand, where the smooth part ends
g = Relief(4.6, 5.8, seed=91)
x, y = g.x, g.y
inside = np.minimum(W / 2 - np.abs(x), L / 2 - np.abs(y))
slab = smooth(inside, -0.004, 0.004)
front = POURED + 0.16 * (g.cloud(0.55) - 0.5) + 0.06 * (g.cloud(0.09) - 0.5) - 0.18 * smooth(np.abs(x), 0.9, 1.9)
wet = slab * smooth(y, front - 0.012, front + 0.012)
fine, tone, dome = g.cells(0.016)
broad, small, film = g.cloud(0.9), g.cloud(0.05), g.dust(0.5)
# What fell beside it: water, slurry and boots.
splash = smooth(-inside, 0.38, 0.0) * (1 - slab)
g.lay(splash * np.clip(1.7 * film - 0.45, 0, 1) * 0.72, ((0.24, 0.235, 0.22), (0.36, 0.35, 0.33), small), 0.92)
g.lay(splash * smooth(g.cloud(0.16, 1.4), 0.66, 0.72) * 0.8, ((0.20, 0.196, 0.186), (0.30, 0.293, 0.278), small), 0.75)
# The bed under it: crushed stone, rolled flat, in the shade of the boards.
g.lay(slab, ((0.075, 0.070, 0.062), (0.29, 0.272, 0.245), 0.60 * tone * dome + 0.40 * broad), 0.95)
g.height += slab * (-0.05 + 0.010 * dome)
# Fresh concrete: smooth and damp where the brush went over it, rough near where it falls.
done = smooth(y, POURED + 0.35, POURED + 0.95)
brush = 0.5 + 0.5 * np.sin(2 * math.pi * (y + 0.004 * (g.cloud(0.25, 1.0, 0.2) - 0.5)) / 0.021)
lumps, _, round_ = g.cells(0.030, 1.2)
g.lay(wet, ((0.150, 0.149, 0.143), (0.225, 0.222, 0.212), 0.55 * broad + 0.20 * small + 0.25 * brush * done), 0.50 + 0.22 * done)
g.lay(wet * (1 - done) * smooth(round_, 0.55, 0.95) * 0.45, (0.25, 0.246, 0.236), 0.6)
g.height += wet * (0.088 + 0.0016 * brush * done + (1 - done) * (0.010 * round_ + 0.012 * (g.cloud(0.12) - 0.5)) + 0.003 * (broad - 0.5))
sheet(g)

Z = LIFT + 0.002
if LOD == 2:
    part("boards", "wood_pine", [box(0.045, L + 0.09, HIGH, ((W / 2 + 0.0225) * k, 0, HIGH / 2 + 0.012)) for k in SIDES], [box(W, 0.045, HIGH, (0, (L / 2 + 0.0225) * k, HIGH / 2 + 0.012)) for k in SIDES])
    part("heap", "concrete_fresh", outwards(loft([[(0.95 * f * cos(a), -1.50 + 0.52 * f * sin(a), z) for a in range(0, 360, 45)] for f, z in ((1.0, 0.014), (0.7, 0.10), (0.25, 0.155))])))
    part("screed", "metal_aluminium", box(4.14, 0.10, 0.06, (0, POURED + 0.62, HIGH + 0.043)))
elif LOD < 2:
    # Boards on edge, pegs behind them, and the last of the concrete.
    part("boards", "wood_pine", [bevel(box(0.045, L + 0.09 + 0.10 * k, HIGH, ((W / 2 + 0.0225) * k, 0.03 * k, HIGH / 2 + 0.0125)), (lambda *_: True, 0.004), segs=1) for k in SIDES], [bevel(box(W - 0.002, 0.045, HIGH, (0, (L / 2 + 0.0225) * k, HIGH / 2 + 0.0125)), (lambda *_: True, 0.004), segs=1) for k in SIDES])
    part("pegs", "metal_rusty", [cyl(0.011, 0.16, "z", ((W / 2 + 0.0560) * k, t, 0.068), 8) for k in SIDES for t in (-2.1, -1.0, 0.15, 1.2, 2.2)] + [cyl(0.011, 0.16, "z", (t, (L / 2 + 0.0560) * k, 0.068), 8) for k in SIDES for t in (-1.3, 0.1, 1.4)])
    bars = [tube([(t, -L / 2 + 0.06, 0.042), (t, POURED + 0.16, 0.042)], 0.0062, 6) for t in np.arange(-1.74, 1.75, 0.218)] + [tube([(-W / 2 + 0.05, t, 0.030), (W / 2 - 0.05, t, 0.030)], 0.0062, 6) for t in np.arange(-L / 2 + 0.14, POURED + 0.05, 0.21)]
    part("bars", "metal_rusty", bars, detail=1.2)
    part("chairs", "concrete_grey", [box(0.045, 0.045, 0.025, (a + 0.05, b, 0.0125)) for a in (-1.52, -0.65, 0.66, 1.53) for b in (-L / 2 + 0.14, -L / 2 + 0.56)])

    def fallen(a, b):
        far = math.hypot(a / 1.02, (b + 1.52) / 0.60) * (1 + 0.10 * math.sin(3 * math.atan2(b + 1.52, a) + 1.0))
        return LIFT + 0.20 * max(0.0, 1 - far ** 1.5) + 0.16 * (rough(a * 2.1, b * 2.1, 3) - 0.05) * (far < 1.05) - 0.03 * (far > 1)

    heap = mound(fallen, np.linspace(-1.12, 1.12, 52), np.linspace(-2.20, -0.86, 34), LIFT - 0.006)
    heap = cut(heap, box(6, 6, 1, (0, 0, LIFT - 0.498)))
    part("heap", "concrete_fresh", outwards(heap), sharp=70, detail=1.3)
    # The beam that levels it, on both boards, with a handle at each end.
    at_y = POURED + 0.62
    part("screed", "metal_aluminium", bevel(box(4.14, 0.10, 0.060, (0, at_y, HIGH + 0.0425)), (lambda *_: True, 0.006), segs=2), [tube([(1.98 * k, at_y + 0.02, HIGH + 0.07), (1.98 * k, at_y + 0.34, HIGH + 0.44), (1.98 * k, at_y + 0.62, HIGH + 0.50)], 0.014, 10, 0.06) for k in SIDES])
    part("grips", "plastic_black", [tube([(1.98 * k, at_y + 0.50, HIGH + 0.4745), (1.98 * k, at_y + 0.63, HIGH + 0.5025)], 0.019, 12) for k in SIDES])
    part("crumbs", "concrete_fresh", crumbs(46, lambda: (random.choice(SIDES) * (W / 2 + 0.09 + min(0.28, abs(random.gauss(0, 0.11)))), random.uniform(-2.5, 0.4)), (0.004, 0.018)), sharp=30)
save()
