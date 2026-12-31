# texture: 1024
# New wiring for a light in the pavement: a slot from the edge to the light's base, still open, with the cable half laid. Metres, Z up.
# joined: ring bolts_, cable tape, cable ring
# standing apart: any
from ground import *

random.seed(5)
g = Relief(1.6, 4.6, seed=33)
x, y = g.x, g.y
BASE, R = -1.55, 0.152  # where the base is, and its radius: a 12 inch can
wobble = 0.0025 * g.line(0.4)
slot = np.minimum(0.050 - np.abs(x - wobble), np.minimum(2.15 - y, y - BASE)) + 0.004 * (g.cloud(0.02, 1.5) - 0.5)
hole = R - np.hypot(x, y - BASE)
collar = R + 0.075 - np.hypot(x, y - BASE) + 0.010 * (g.cloud(0.04, 1.4) - 0.5)  # drilled wider than the base
fine, tone, dome = g.cells(0.011)
blot, streak, small = g.cloud(0.30, 1.1), g.cloud(0.10, 1.1, 5), g.cloud(0.03, 1.4)
# The saw is cooled with water, and the grey mud it makes dries on both sides.
away = np.maximum(slot, collar)
mud = smooth(away, -0.50, -0.01) ** 1.3 * np.clip(1.9 * g.dust(0.35, 1.6) - 0.10, 0, 1) * smooth(np.abs(y), 2.29, 2.05)
g.lay(mud * 0.62, ((0.120, 0.116, 0.108), (0.225, 0.220, 0.208), 0.6 * streak + 0.4 * small), 0.93)
inner = np.maximum(smooth(slot, -0.001, 0.003), smooth(collar, -0.001, 0.004))
g.lay(inner, ((0.022, 0.021, 0.020), (0.15, 0.14, 0.125), smooth(tone, 0.5, 1) * dome * 1.4), 0.88)
g.lay(inner * smooth(np.maximum(slot, 0), 0.012, 0.030) * 0.7, ((0.05, 0.045, 0.038), (0.13, 0.118, 0.10), small), 0.95)
g.tint(1 - inner * (0.25 + 0.45 * smooth(slot, 0.0, 0.03)))
pit = smooth(hole, -0.002, 0.004)
g.lay(pit, (0.006, 0.006, 0.006), 0.9)
g.height += -0.075 * smooth(slot, -0.001, 0.003) * (1 - pit) - 0.03 * smooth(collar, -0.001, 0.004) * (1 - pit) + 0.002 * mud * streak + 0.002 * dome * inner
sheet(g)

if LOD < 2:
    segs = 40 if LOD == 0 else 20
    # The rim of the base with the holes for the light, and its steel cover beside it.
    part("ring", "metal_galvanised", cut(pipe(R, R - 0.034, 0.020, "z", (0, BASE, 0.014), segs), [cyl(0.0065, 0.05, "z", ((R - 0.017) * cos(a), BASE + (R - 0.017) * sin(a), 0.014), 10) for a in range(30, 390, 60)]), detail=1.5)
    part("cover", "metal_galvanised", rot(cut(cyl(R, 0.022, "z", (0, 0, 0), segs, 0.003), [cyl(0.0065, 0.05, "z", ((R - 0.017) * cos(a), (R - 0.017) * sin(a), 0), 10) for a in range(0, 360, 60)]), 0, 0, 13), at=[Matrix.Translation((0.46, BASE + 0.22, 0.0125))], detail=1.4)
    part("bolts", "metal_zinc", [move(rot(merged([cyl(0.0095, 0.006, "z", (0, 0, 0), 6), cyl(0.0052, 0.030, "z", (0, 0, -0.018), 8)]), 90, 0, random.uniform(0, 360)), 0.36 + 0.05 * i + random.uniform(-0.01, 0.01), BASE - 0.06 + random.uniform(-0.03, 0.03), 0.0165) for i in range(5)])
    # Two cores that come out of the base, lie in the slot and wait in a loose coil at the far end.
    lay = lambda k: [(0.03 * k, BASE + 0.02, 0.010), (0.022 * k, BASE + 0.10, 0.034), (0.014 * k, BASE + 0.26, 0.030), (0.012 * k + 0.004, -0.9, 0.022), (0.010 * k - 0.006, -0.1, 0.022), (0.011 * k + 0.006, 0.7, 0.022), (0.012 * k, 1.35, 0.022), (0.02 + 0.012 * k, 1.75, 0.024)]
    coil = lambda k: [(0.16 + (0.17 + 0.012 * t / 360 + 0.010 * k) * cos(170 - t) + 0.02 * sin(t * 0.6), 1.93 + (0.15 + 0.010 * t / 360 + 0.010 * k) * sin(170 - t), 0.024 + 0.0175 * (t / 360) + 0.004 * k) for t in range(20, 1000, 24)]
    for k, name, look in ((-1, "cable", "trim_cable_orange"), (1, "cable", "trim_cable")):
        part(name, look, tube([tuple(p) for p in curve(lay(k) + coil(k), 4)], 0.0078, 8 if LOD == 0 else 5), detail=1.2)
    taken += [(0, BASE, R + 0.01), (0.46, BASE + 0.22, R + 0.01), (0.46, BASE - 0.06, 0.16), (0.16, 1.93, 0.27)] + [(0.0, v / 20, 0.045) for v in range(-30, 38)]
    part("crumbs", "earth_asphalt", crumbs(90, lambda: (random.choice(SIDES) * abs(random.gauss(0.10, 0.07)) + 0.0, random.uniform(-1.8, 2.2)), (0.003, 0.013)), sharp=22)
elif LOD == 2:
    part("ring", "metal_galvanised", pipe(R, R - 0.034, 0.020, "z", (0, BASE, 0.014), 12))
    part("cover", "metal_galvanised", cyl(R, 0.022, "z", (0.46, BASE + 0.22, 0.0125), 12))
    part("cable", "trim_cable_orange", merged([box(0.016, 3.3, 0.016, (-0.01, 0.1, 0.022)), pipe(0.19, 0.17, 0.05, "z", (0.16, 1.93, 0.037), 12)]))
    part("cable_b", "trim_cable", box(0.016, 3.3, 0.016, (0.011, 0.1, 0.022)))
save()
