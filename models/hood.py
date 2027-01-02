"""The lorry of North America, 6x4: day cab behind a long hood that tilts, wheels at the corners of its fenders, a bright grille and an upright exhaust. Chassis, wheels and lamps behind are those of lorry.py. What it carries is in each model.
Metres, Z up, it drives to -Y. It goes from -4.87 to 4.08, and the top of its rails is at 1.03.
"""
from lorry import *
from lorry import chassis as _chassis, rolling as _rolling, wheels as _wheels

FRONT_AXLE, CAB = -3.68, 1.02   # and half the width of the cab
GLASS = ((-3.080, 2.005), (-2.765, 2.700))  # windscreen, bottom and top
FINISHES["carpaint_red"] = dict(color=(0.50, 0.035, 0.035), rough=0.22)


def _how_cab(x, y, z):
    a = np.abs(x) / CAB
    k = table(z, (1.12, 0.985), (1.35, 1.0), (1.95, 1.0), (2.05, 0.992), (2.35, 0.972), (2.70, 0.940), (2.90, 0.905))
    return x * k, y + 0.16 * a ** 2.4 * smooth(y, -2.45, -3.05), z - 0.040 * a ** 2 * smooth(z, 2.50, 2.86)


def _how_front(x, y, z):  # bumper and fenders go back towards their corners
    return x, y + 0.24 * (np.abs(x) / 1.24) ** 2.7 * smooth(y, -3.95, -4.55), z


bend_cab = Bend(_how_cab, x=[0] + [k * v for k in SIDES for v in (0.25, 0.48, 0.68, 0.84, 0.95)], y=steps(-3.05, -2.45, 0.15), z=[1.35, 1.95, 2.0, 2.05, 2.20, 2.35, 2.52, 2.70, 2.80])
bend_front = Bend(_how_front, x=[0] + [k * v for k in SIDES for v in (0.35, 0.60, 0.75, 0.87, 0.97, 1.06, 1.14, 1.20)], y=steps(-4.55, -3.95, 0.15))
roof_line = curve([(-2.60, 2.800), (-2.35, 2.855), (-2.05, 2.875), (-1.78, 2.862)], 3)
cab_side = [(-3.080, 1.12, 0.07), (-3.092, 1.55, 0.3), (*GLASS[0], 0.15), (*GLASS[1], 0.22), (*roof_line[0], 0.10), *roof_line[1:-1], (-1.68, 2.850, 0.09), (-1.68, 1.12, 0.07)]
#        y       half width, top, bottom
HOOD = [(-2.900, 0.912, 1.990, 1.13), (-3.45, 0.885, 1.968, 1.13), (-3.85, 0.840, 1.925, 1.13), (-4.20, 0.785, 1.872, 1.10), (-4.45, 0.738, 1.822, 1.055), (-4.600, 0.706, 1.776, 1.055), (-4.662, 0.682, 1.735, 1.055), (-4.685, 0.655, 1.695, 1.060)]


def _ribs_of_hood():
    """Sections of the hood: a flat top with a raised middle, a soft shoulder, a side that leans, and at its foot a sweep out to the fender."""
    made = []
    for y, w, t, b in HOOD:
        flare = smooth(np.float64(y), -4.66, -4.35)
        half = [(0, t + 0.020), (0.40 * w, t + 0.018), (0.50 * w, t + 0.002), (0.68 * w, t - 0.008), (0.82 * w, t - 0.030), (0.92 * w, t - 0.072), (0.975 * w, t - 0.135), (w, t - 0.220), (w + 0.010, 1.560), (w + 0.022 * flare + 0.008, 1.480), (w + 0.075 * flare + 0.006, 1.415), (w + 0.170 * flare + 0.004, 1.378), (w + 0.170 * flare + 0.002, 1.300), (w - 0.04, 1.285), (w - 0.06, b + 0.03), (w - 0.09, b)]
        made.append([(x, y, z) for x, z in half] + [(-x, y, z) for x, z in half[:0:-1]])
    return made


def far(look="carpaint_red", black=(), frame=()):
    """The lorry from far away, with few points, without what it carries. black and frame: what each one adds to those parts."""
    near = LOD == 2
    if near:
        few = [HOOD[i] for i in (0, 2, 4, 7)]
        hood = outwards(loft([[(x * k, y, z) for k, x, z in ((1, 0.5 * w, t), (1, 0.92 * w, t - 0.07), (1, w, 1.50), (1, w, b), (-1, w, b), (-1, w, 1.50), (-1, 0.92 * w, t - 0.07), (-1, 0.5 * w, t))] for y, w, t, b in few]))
        cab = prism([(-3.08, 1.12), (-3.08, 2.0), (-2.77, 2.70), (-2.5, 2.84), (-1.70, 2.86), (-1.68, 1.12)], "x", -1, 1)
        for v in cab.vertices:
            v.co.x *= 0.94 if v.co.z > 2.5 else 1.02
        fender = [prism([(-4.58, 0.98), (-4.55, 1.28), (-4.25, 1.39), (-3.30, 1.39), (-3.09, 1.24), (-3.09, 0.92), (-3.20, 1.10), (-3.45, 1.19), (-3.95, 1.19), (-4.22, 1.02)], "x", k * 0.70, k * 1.22) for k in SIDES]
        part("cab", look, hood, cab, fender)
        part("windows", "glass_dark", [on_slope([(-0.86, 0.05), (0.86, 0.05), (0.82, 0.70), (-0.82, 0.70)], *GLASS, -0.02, 0.006)] + [mesh([(k * x, y, z) for x in (0.90, 1.026) for y, z in ((-2.90, 1.98), (-2.05, 1.98), (-2.05, 2.62), (-2.62, 2.62))], [(0, 1, 2, 3), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]) for k in SIDES])
        part("grille", "chrome_rod", [prism([(-0.50, 1.07), (0.50, 1.07), (0.56, 1.66), (-0.56, 1.66)], "y", -4.72, -4.66), cyl(0.07, 1.95, "z", (-1.10, -1.52, 2.15), 7)] + [box(0.19, 0.09, 0.50, (1.32 * k, -2.95, 2.20)) for k in SIDES])
        part("bumper", "metal_aluminium", [mesh([(k * x, y + d, z) for x, y in ((0, -4.87), (0.8, -4.79), (1.22, -4.64)) for d, z in ((0, 0.52), (0, 0.97), (0.18, 0.97), (0.18, 0.52))], [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (4, 5, 9, 8), (5, 6, 10, 9), (6, 7, 11, 10), (7, 4, 8, 11), (0, 1, 2, 3), (8, 9, 10, 11)]) for k in SIDES])
        part("heads", "lamp_far", [move(rot(box(0.36, 0.05, 0.20, (0, 0, 0)), z=14 * k), 0.92 * k, -4.545, 1.16) for k in SIDES])
        part("frame", "metal_black", [box(0.94, 8.3, 0.27, (0, -0.22, 0.90)), box(2.36, 0.10, 0.13, (0, 4.03, 0.56)), *frame], *([black] if black else []))
        part("tank", "metal_aluminium", [prism(rect(0.60, 0.58, (0.93 * k, 0.74), 0.12, 1), "y", -2.84, -1.74) for k in SIDES])
        part("tails", "lamp_tail", [box(0.55, 0.03, 0.145, (0.80 * k, 4.045, 0.865)) for k in SIDES])
        part("tyres", "rubber_tyre", [cyl(R, 0.31 if w < 0 else 0.62, "x", ((1.065 if w < 0 else 0.91) * k, w, R), 12) for k in SIDES for w in (FRONT_AXLE, *AXLES[1:])])
        part("rims", "metal_rim", [cyl(0.285, 0.316, "x", (1.065 * k, w, R), 8) for k in SIDES for w in (FRONT_AXLE, *AXLES[1:])])
    else:
        part("cab", look, prism([(-4.75, 0.60), (-4.66, 1.70), (-3.08, 1.98), (-1.70, 1.98), (-1.70, 0.90), (-3.0, 0.60)], "x", -1.08, 1.08))
        part("top", "glass_far", prism([(-3.05, 1.98), (-2.70, 2.84), (-1.70, 2.86), (-1.70, 1.98)], "x", -0.97, 0.97))
        part("tyres", "rubber_tyre", box(2.44, 7.4, 0.80, (0, -0.49, 0.40)))


def cab(look="carpaint_red", fine=True):
    """Cab, hood, fenders, grille, bumper, lamps, mirrors, and what is inside. fine: also what shows only from very near."""
    # --- Cab: a shell with one door and one window on each side
    shell = pillow(fillet(cab_side, segs=5), "x", -CAB, CAB, 0.060, 4)
    room = [(-3.045, 1.20), (-3.050, 1.985), (-2.735, 2.680), (-2.56, 2.755), (-1.75, 2.800), (-1.75, 1.20)]
    door = fillet([(-2.985, 1.195, 0.05), (-1.985, 1.195, 0.05), (-1.985, 2.745, 0.06), (-2.650, 2.745, 0.10), (-2.985, 2.030, 0.05)], segs=4)
    pane = fillet([(-2.905, 1.985, 0.05), (-2.065, 1.985, 0.05), (-2.065, 2.655, 0.06), (-2.615, 2.655, 0.07)], segs=4)
    screen = fillet([(-0.890, 0.040, 0.07), (0.890, 0.040, 0.07), (0.865, 0.720, 0.09), (-0.865, 0.720, 0.09)], segs=5)
    window = rect(1.35, 0.46, (0, 2.33), 0.08)
    handle = (-2.110, 1.800)
    shell = cut(shell, prism(room, "x", -CAB + 0.055, CAB - 0.055), on_slope(screen, *GLASS, -0.14, 0.06), prism(window, "y", -1.9, -1.6), [prism(pane, "x", k * 0.80, k * 1.2) for k in SIDES], [ring(offset(door, 0.0035), 0.007, "x", k * (CAB - 0.022), k * 1.1) for k in SIDES],
                [ball(1, (k * (CAB + 0.016), *handle), 16, (0.045, 0.105, 0.045)) for k in SIDES])
    part("cab", look, bend_cab(lined(shell, offset(room, 0.006), CAB - 0.045)), detail=2.0)
    part("panes", "glass_clear", bend_cab([on_slope(offset(screen, -0.028), *GLASS, -0.010, -0.004), prism(offset(window, -0.02), "y", -1.702, -1.697)] + [prism(offset(pane, -0.012), "x", k * (CAB - 0.018), k * (CAB - 0.012)) for k in SIDES]), wipe=[(*bend_cab.point(x, *GLASS[0]), 0.62) for x in (0.66, -0.16)])
    part("seals", "rubber_seal", bend_cab([on_slope((offset(screen, 0.001), offset(screen, -0.050)), *GLASS, -0.022, 0.001), frame(offset(window, 0.001), offset(window, -0.03), "y", -1.712, -1.676)] + [ring(offset(pane, 0.001), 0.022, "x", k * (CAB - 0.030), k * (CAB + 0.002)) for k in SIDES] + [prism(fillet([(-2.545, 1.995), (-2.515, 1.995), (-2.515, 2.645), (-2.545, 2.645)]), "x", k * (CAB - 0.024), k * (CAB - 0.006)) for k in SIDES]), detail=0.6)
    part("handles", "chrome_rod", bend_cab([bevel(box(0.018, 0.17, 0.034, (k * (CAB + 0.006), *handle)), (lambda p, d: True, 0.008), segs=2) for k in SIDES] + [box(0.030, 0.022, 0.024, (k * (CAB - 0.012), handle[0] + 0.065 * j, handle[1])) for k in SIDES for j in SIDES], fine=False))
    part("hinges", "metal_black", bend_cab([cyl(0.012, 0.085, "z", (k * (CAB + 0.006), -2.992, z), 8) for k in SIDES for z in (1.38, 1.80)], fine=False), detail=0.5)
    part("grabs", "chrome_rod", bend_cab([tube([(k * (CAB - 0.01), -1.845, 1.42), (k * (CAB + 0.065), -1.845, 1.46), (k * (CAB + 0.065), -1.845, 2.26), (k * (CAB - 0.01), -1.845, 2.30)], 0.014, 10 if fine else 6, 0.05) for k in SIDES], fine=False))
    part("visor", look, bend_cab(outwards(loft([[(x, y, z) for x in np.linspace(-0.90, 0.90, 9)] + [(x, y + 0.004, z - 0.012) for x in np.linspace(0.90, -0.90, 9)] for y, z in ((-2.735, 2.772), (-2.860, 2.752), (-2.965, 2.705), (-3.000, 2.665))])), fine=False))
    part("visor_arms", "metal_black", bend_cab([box(0.026, 0.13, 0.055, (0.80 * k, -2.815, 2.722)) for k in SIDES], fine=False), detail=0.4)
    part("markers", "lamp_amber", [bevel(box(0.085, 0.100, 0.036, tuple(Vector(bend_cab.point(x, -2.46, 2.838)) + Vector((0, 0, 0.008)))), (lambda p, d: d.length > 0 and p.z > 2.82, 0.012), segs=2) for x in (-0.82, -0.28, 0, 0.28, 0.82)])
    wiper = []
    for x0, x1, x2 in ((0.66, 0.36, -0.06), (-0.16, -0.44, -0.80)):
        t = Vector((0, GLASS[1][0] - GLASS[0][0], GLASS[1][1] - GLASS[0][1])).normalized()
        at = lambda x, s, h: bend_cab.point(x, GLASS[0][0] + t.y * s - t.z * h, GLASS[0][1] + t.z * s + t.y * h)  # noqa: E731, B023
        wiper += [cyl(0.016, 0.05, "y", at(x0, -0.010, 0.012), 12), tube([at(x0, -0.010, 0.028), at(x0, 0.05, 0.032), at(x1, 0.17, 0.020)], 0.0075, 8), tube([at(x1 + (x2 - x1) * q + 0.28 * (1 - q), 0.11 + 0.12 * q, 0.005) for q in np.linspace(-0.1, 1, 7)], 0.0075, 6)]
    part("wipers", "plastic_black", wiper)

    # --- Hood and fenders, one piece of fibreglass that tilts forward
    fender_side = fillet([(-4.560, 0.72, 0.045), (-4.600, 1.08, 0.3), (-4.530, 1.290, 0.10), (-4.220, 1.390, 0.30), (-3.330, 1.398, 0.22), (-3.125, 1.285, 0.10), (-3.108, 0.72, 0.045)], segs=5)
    well = [cyl(0.665, 0.70, "x", (0.95 * k, FRONT_AXLE, R), 44) for k in SIDES]
    fenders = [pillow(fender_side, "x", *sorted((k * 0.56, k * 1.225)), 0.040, 4) for k in SIDES]
    lamp = fillet([(0.735, 1.045, 0.03), (1.30, 1.045), (1.30, 1.255), (0.765, 1.255, 0.03)], segs=3)
    lamp_side = fillet([(-4.95, 1.0), (-4.37, 1.0), (-4.33, 1.27, 0.03), (-4.95, 1.27)], segs=3)
    pocket = [common(prism(lamp if k > 0 else [(-x, z) for x, z in lamp[::-1]], "y", -4.95, -4.25), prism(lamp_side, "x", *sorted((k * 0.55, k * 1.4)))) for k in SIDES]
    whole = [copy(m) for m in fenders]
    fenders = cut(union(*fenders), *pocket, *well)
    grille = fillet([(-0.505, 1.085, 0.05), (0.505, 1.085, 0.05), (0.575, 1.640, 0.07), (-0.575, 1.640, 0.07)], segs=4)
    vents = [prism([(-3.47 + 0.060 * i, 1.585), (-3.43 + 0.060 * i, 1.585), (-3.45 + 0.060 * i, 1.735), (-3.49 + 0.060 * i, 1.735)], "x", *sorted((k * 0.868, k * 1.1))) for k in SIDES for i in range(4)]
    behind = [(x, -3.107 + 0.16 * (abs(x) / CAB) ** 2.4) for x in np.linspace(-1.15, 1.15, 25)] + [(1.15, -2.5), (-1.15, -2.5)]  # the cab is round, and so is the end of the hood
    bonnet = cut(outwards(loft(_ribs_of_hood())), *well, prism(behind, "z", 0.5, 2.5), prism(grille, "y", -4.9, -4.590), *vents)
    part("hood", look, union(bonnet, bend_front(fenders, fine=False)), detail=2.0, sharp=35)
    part("grille_box", "plastic_black", prism(offset(grille, 0.001), "y", -4.606, -4.588), detail=0.4)
    inside = prism(offset(grille, -0.004), "y", -4.9, -4.5)
    if fine:
        part("grille_mesh", "plastic_black", [common(m, inside) for m in [box(0.006, 0.010, 0.8, (0.064 * i, -4.611, 1.36)) for i in range(-9, 10)] + [box(1.3, 0.008, 0.006, (0, -4.610, 1.11 + 0.064 * i)) for i in range(9)]], detail=0.4)
    part("grille", "chrome_rod", [common(bevel(box(0.030, 0.050, 0.9, (0.1120 * i, -4.644, 1.36)), (lambda p, d: abs(d.z) > 0.9, 0.008), segs=1), inside) for i in (-4, -3, -2, -1, 1, 2, 3, 4)] + [common(bevel(box(1.3, 0.030, 0.050, (0, -4.655, 1.3650)), (lambda p, d: abs(d.x) > 0.9, 0.010), segs=2), inside)])
    part("grille_rim", "chrome_rod", bevel(ring(offset(grille, 0.032), 0.040, "y", -4.705, -4.655), (lambda p, d: p.y < -4.70, 0.014), segs=2, above=40))
    part("latches", "rubber_seal", [m for k in SIDES for m in (bevel(box(0.018, 0.17, 0.036, (k * 0.918, -3.040, 1.66)), (lambda p, d: True, 0.007), segs=1), box(0.026, 0.040, 0.060, (k * 0.915, -3.115, 1.66), 0.006))], detail=0.5)

    # --- Lamps in the fenders
    glass = [common(copy(w), copy(p)) for w, p in zip(whole, pocket)]
    hollow = [cut(common(prism(offset(lamp if k > 0 else [(-x, z) for x, z in lamp[::-1]], -0.010), "y", -4.95, -4.0), prism(offset(lamp_side, -0.010), "x", *sorted((k * 0.5, k * 1.4)))), box(0.9, 0.5, 0.4, (k * 0.9, -4.130, 1.15))) for k in SIDES]
    part("lamp_box", "plastic_gloss", bend_front([cut(copy(g), h) for g, h in zip(glass, hollow)], fine=False), detail=1.6)
    part("lamp_cover", "glass_lens", bend_front([common(cut(copy(g), move(copy(g), -0.0045 * k, 0.0045, 0)), prism(offset(lamp if k > 0 else [(-x, z) for x, z in lamp[::-1]], -0.004), "y", -4.95, -4.0), prism(offset(lamp_side, -0.004), "x", *sorted((0, k * 1.4)))) for g, k in zip(glass, SIDES)], fine=False))
    spots_ = [bend_front.point(k * x, -4.535, 1.150) for x in (0.840, 0.995) for k in SIDES]
    turned_ = lambda m, p: move(rot(m, z=(10 if abs(p[0]) < 0.9 else 16) * (1 if p[0] > 0 else -1)), *p)  # noqa: E731
    part("reflectors", "chrome_mirror", [turned_(turned(dish(0.062, 0.085), 24 if fine else 12, "y"), p) for p in spots_])
    part("bulbs", "lamp_head", [turned_(ball(0.026, (0, 0.034, 0), 14 if fine else 10, (1, 0.9, 1)), p) for p in spots_])
    part("turn_f", "lamp_amber", bend_front([box(0.050, 0.130, 0.130, (k * 1.135, -4.435, 1.150), 0.010) for k in SIDES], fine=False))
    part("turn_side", "lamp_amber", [bevel(box(0.022, 0.110, 0.045, (k * 1.229, -3.300, 1.290)), (lambda p, d: True, 0.008), segs=1) for k in SIDES], detail=0.5)

    # --- Bumper: one pressed sheet of polished steel, with its lamps, its hooks and its plate
    bumper_side = fillet([(-4.62, 0.50, 0.04), (-4.80, 0.50, 0.05), (-4.872, 0.585, 0.05), (-4.872, 0.900, 0.05), (-4.80, 0.985, 0.05), (-4.62, 0.985, 0.04)], segs=4)
    bumper = cut(pillow(bumper_side, "x", -1.225, 1.225, 0.035, 4), box(2.39, 0.40, 0.440, (0, -4.650, 0.7425)), [prism(rect(0.185, 0.105, (k * 0.860, 0.735), 0.020), "y", -5, -4.7) for k in SIDES], [prism(rect(0.075, 0.120, (k * 0.430, 0.700), 0.030), "y", -5, -4.7) for k in SIDES])
    part("bumper", "chrome_rod", bend_front(bumper), detail=1.4)
    part("fog_box", "plastic_black", bend_front([ring(rect(0.184, 0.104, (k * 0.860, 0.735), 0.020), 0.012, "y", -4.868, -4.800) for k in SIDES] + [box(0.18, 0.020, 0.10, (k * 0.860, -4.795, 0.735)) for k in SIDES]), detail=0.5)
    part("fogs", "lamp_white", bend_front([box(0.158, 0.030, 0.078, (k * 0.860, -4.825, 0.735), 0.008) for k in SIDES]))
    part("hooks", "metal_black", [bevel(ring(rect(0.060, 0.105, (k * 0.430, 0.700), 0.028), 0.016, "y", -4.905, -4.560), (lambda p, d: p.y < -4.9, 0.005), segs=1, above=40) for k in SIDES] + [box(0.14, 0.28, 0.16, (k * 0.430, -4.500, 0.840)) for k in SIDES] + [box(0.07, 0.10, 0.14, (k * 0.430, -4.575, 0.740)) for k in SIDES] + [box(0.09, 0.385, 0.14, (k * 0.540, -4.640, 0.800)) for k in SIDES])
    part("plate_f", "plastic_plate", bend_front(box(0.315, 0.010, 0.160, (0, -4.876, 0.745), 0.003)))
    part("bumper_bolts", "metal_zinc", bend_front([cyl(0.013, 0.014, "y", (x * k, -4.876, z), 6) for k in SIDES for x in (0.540, 0.640) for z in (0.620, 0.860)], fine=False), detail=0.5)

    # --- Steps on the tanks, mirrors, horns, and what the exhaust goes up
    tank_side = [rect(0.58, 0.58, (0.93 * k, 0.74), 0.15, 6) for k in SIDES]
    part("tanks", "metal_aluminium", [pillow(t, "y", -2.84, -1.735, 0.025, 3) for t in tank_side])
    part("tank_straps", "metal_black", [frame(offset(t, 0.012), offset(t, -0.004), "y", y - 0.028, y + 0.028) for t in tank_side for y in (-2.66, -1.92)] + [box(0.30, 0.07, 0.10, (0.545 * k, y, 0.93)) for k in SIDES for y in (-2.66, -1.92)] + [cyl(0.055, 0.05, "z", (1.02 * k, -1.82, 1.045), 18, 0.008) for k in SIDES])
    part("steps", "metal_galvanised", [bevel(box(0.19, 0.62, 0.022, (1.170 * k, -2.290, z)), (lambda p, d: True, 0.005), segs=1) for k in SIDES for z in (0.545, 0.865)] + [box(0.17, 0.012, 0.010, (1.170 * k, -2.545 + 0.064 * i, z + 0.015)) for k in SIDES for z in (0.545, 0.865) for i in range(9) if fine] + [box(0.07, 0.030, 0.050, (1.215 * k, -2.290 + 0.25 * j, z - 0.03)) for k in SIDES for j in SIDES for z in (0.545, 0.865)])
    heads, faces, arms = [], [], []
    for k in SIDES:
        x, y, z = bend_cab.point(k * CAB, -2.93, 2.20)
        for h, tall, wide in ((0.14, 0.40, 0.185), (-0.20, 0.185, 0.185)):
            head = pillow(rect(wide, tall, (x + k * 0.265, z + h), 0.028, 4), "y", y - 0.075, y + 0.010, 0.022, 3)
            heads.append(cut(head, box(wide - 0.026, 0.03, tall - 0.026, (x + k * 0.265, y + 0.008, z + h), 0.008)))
            faces.append(box(wide - 0.032, 0.005, tall - 0.032, (x + k * 0.265, y - 0.005, z + h)))
        for a, b in ((0.34, 0.385), (-0.33, -0.325)):
            arms.append(tube([bend_cab.point(k * (CAB - 0.015), -2.945, z + a - (0.02 if a > 0 else 0)), (x + k * 0.245, y - 0.030, z + b), (x + k * 0.265, y - 0.030, z + b - (0.055 if b > 0 else -0.055))], 0.0125, 8 if fine else 6, 0.03))
        arms += [tube([(x + k * 0.265, y - 0.030, z - 0.125), (x + k * 0.265, y - 0.030, z - 0.045)], 0.0125, 8), tube([bend_cab.point(k * (CAB - 0.015), -2.62, z - 0.335), (x + k * 0.225, y - 0.012, z - 0.326)], 0.010, 6)]
    for k in SIDES:  # and a round one on each fender
        a, b = Vector((k * 1.030, -4.040, 1.385)), Vector((k * 1.145, -4.190, 1.735))
        heads.append(turned([(-0.050, 0), (-0.046, 0.050), (-0.022, 0.092), (0.006, 0.104), (0.012, 0.100), (0.012, 0)], 22, "y", tuple(b)))
        faces.append(cyl(0.094, 0.004, "y", tuple(b + Vector((0, 0.0135, 0))), 22))
        arms += [tube([tuple(a + Vector((k * d, e, 0.0))), tuple(b + Vector((0, -0.030, -0.045)))], 0.0085, 6) for d, e in ((-0.050, 0.0), (0.085, -0.020), (0.02, 0.130))]
    part("mirrors", "chrome_rod", heads)
    part("mirror_arms", "metal_black", arms, detail=0.6)
    part("glass_m", "chrome_mirror", faces)
    part("horns", "chrome_rod", [m for k in SIDES for m in (turned([(-0.34, 0), (-0.34, 0.060), (-0.325, 0.063), (-0.27, 0.030), (-0.10, 0.018), (0.06, 0.016), (0.06, 0.034), (0.11, 0.034), (0.11, 0)], 16, "y", (k * 0.52, -2.02, 2.948)), *[box(0.024, 0.024, 0.085, (k * 0.52, y, 2.892)) for y in (-2.28, -1.98)])])
    part("stack", "chrome_rod", outwards(loft([[(-1.130 + r * cos(a), -1.500 + d + r * sin(a), z + 0.35 * d * 0 + r * sin(a) * lean) for a in range(0, 360, 20)] for r, d, z, lean in ((0.063, 0, 1.10, 0), (0.063, 0, 2.95, 0), (0.063, 0.012, 3.06, 0.15), (0.063, 0.045, 3.16, 0.45), (0.056, 0.045, 3.16, 0.45), (0.056, 0.012, 3.06, 0.15), (0.056, 0, 2.90, 0))])))
    part("stack_guard", "metal_aluminium", cut(pipe(0.088, 0.082, 1.15, "z", (-1.130, -1.500, 1.95), 20 if fine else 14), [box(0.4, 0.085, 0.032 if fine else 0.05, (-1.130, -1.500, 1.47 + 0.074 * i * (1 if fine else 2))) for i in range(14 if fine else 7)]), [pipe(0.086, 0.061, 0.02, "z", (-1.130, -1.500, z), 20) for z in (1.390, 2.510)])
    part("stack_arms", "metal_black", [box(0.20, 0.050, 0.05, (-0.985, -1.500, z)) for z in (1.345, 2.560)] + [box(0.06, 0.06, 1.66, (-0.870, -1.500, 1.790)), box(0.46, 0.06, 0.10, (-0.670, -1.500, 0.975)), cyl(0.085, 0.10, "z", (-1.130, -1.500, 1.080), 18, 0.012), tube([(-1.130, -1.500, 1.060), (-1.110, -1.515, 0.96), (-0.90, -1.520, 0.895), (-0.56, -1.520, 0.895)], 0.055, 12, 0.08)], detail=0.5)
    x, y, z = bend_cab.point(0.86, -2.30, 2.853)
    part("aerial", "plastic_black", [cyl(0.018, 0.05, "z", (x, y, z), 12), tube([(x, y, z), (x, y + 0.10, z + 0.35), (x, y + 0.30, z + 0.85)], 0.006, 6)], detail=0.5)

    # --- Inside
    part("trim", "plastic_dash", bend_cab([box(1.932, 1.26, 0.03, (0, -2.40, 1.214)), box(1.88, 0.02, 1.42, (0, -1.7585, 1.95))] + [box(0.026, 0.84, 0.62, (k * 0.948, -2.45, 1.60)) for k in SIDES], fine=False), detail=0.4)
    dash = pillow(fillet([(-3.030, 1.24), (-2.860, 1.24), (-2.690, 1.62, 0.06), (-2.740, 1.86, 0.06), (-2.900, 1.935, 0.05), (-3.030, 1.930)]), "x", -0.915, 0.915, 0.004, 1)
    plan = [(x, -3.022 + 0.17 * (abs(x) / CAB) ** 2.4) for x in np.linspace(-0.915, 0.915, 15)] + [(0.915, -1.9), (-0.915, -1.9)]
    part("dash", "plastic_dash", union(common(dash, prism(plan, "z", 1, 2.2)), box(0.46, 0.26, 0.13, (0.480, -2.820, 1.905), 0.04, 3), box(0.34, 0.90, 0.20, (0, -2.50, 1.325), 0.04, 3)), detail=0.6)
    seats, bases = [], []
    for x in (0.480, -0.480):
        a, b = driver_seat(x, -2.215, 1.640, 0.500, 0.640)
        seats, bases = seats + a, bases + b[1:] + [bevel(box(0.38, 0.38, 0.345, (x, -2.215, 1.3980)), (lambda p, d: True, 0.02), segs=1)]
    part("seats", "fabric_seat", seats, detail=0.6, sharp=50)
    part("seat_base", "metal_black", bases, detail=0.4)
    steering(0.480, -2.560, 1.985, 38, 0.215, (0.480, -2.780, 1.720))
    instruments(0.480, -2.6870, 1.8900, 12, 0.330, 0.095)
    radio(0, -2.6960, 1.700)
    lever(0, -2.420, 1.420, 0.280)
    pedals(0.480, -2.735, 1.400, 3)
    for k in SIDES:
        door_side(0.935 * k, -2.400, 1.700, k, 0.340)


def chassis(fine=True):
    """Rails, springs and axles."""
    _chassis(None, fine, FRONT_AXLE, -4.45)
    part("engine_mounts", "metal_black", [box(0.79, 0.10, 0.12, (0, y, 0.82)) for y in (-2.98, -2.45)] + [bevel(box(0.66, 0.95, 0.36, (0, -3.55, 0.93)), (lambda p, d: True, 0.05), segs=1)], detail=0.4)
    part("spring_pads", "metal_black", [box(0.08, 0.10, 0.095, (0.515 * k, y, 0.738)) for k in SIDES for y in AXLES[1:]], detail=0.4)
    part("flap_tops", "metal_black", [box(0.36, 0.022, 0.075, (1.010 * k, -1.688, 0.752)) for k in SIDES], detail=0.4)


def rolling():
    return _rolling((FRONT_AXLE, *AXLES[1:]))


def wheels(fine=True):
    _wheels(fine, (FRONT_AXLE, *AXLES[1:]))
