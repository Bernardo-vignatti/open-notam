# texture: 4096
# Airfield operations pickup, double cab: yellow with black checks, three amber beacons, a sports bar, and a winch behind its bull bar. Metres, Z up, it drives to -Y.
# joined: checks cab, slashes bumper, beacon_feet tray, tray cab, bar_bolts sport_bar, tread tyre, liners bed, liners cab, words bed, bumper cab, frame cab, cowl wipers, disc disc, frame frame, gate_latch gate_latch, lamp_cover lamp_box, lamp_back lamp_box, mirrors mirrors, sport_bar sport_bar, slashes cab, wheel wheel, frame disc, bull bumper, bull bumper_low, bull winch, bull bull, winch winch, winch cable, bull intake, skid bumper_low, bull skid, bull frame, hooks bumper_low, bull plate_f
from kit import *

W = 0.93            # half width of the straight drawing
WF, WR = -1.62, 1.55  # axles
R = 0.385


def how(x, y, z):
    a = np.abs(x) / W
    k = table(z, (0.36, 0.925), (0.44, 0.952), (0.55, 0.978), (0.72, 0.996), (0.82, 1.0), (0.93, 0.993), (0.985, 0.995), (1.02, 0.989), (1.06, 0.973), (1.12, 0.958), (1.30, 0.912), (1.50, 0.850), (1.62, 0.805), (1.70, 0.765), (1.80, 0.70))
    k = k * (1 - 0.055 * smooth(y, -1.3, -2.6) - 0.02 * smooth(y, 1.4, 2.7))
    # The wings swell round the wheels.
    swell = sum(0.022 * np.exp(-((np.hypot(y - w, z - R) - 0.50) / 0.10) ** 2) for w in (WF, WR)) * smooth(a, 0.85, 0.97) * smooth(z, 1.05, 0.9)
    bow = 0.17 * a ** 2.4 * smooth(y, -2.02, -2.62) + (0.085 * a ** 2 + 0.045 * a ** 4) * smooth(z, 1.0, 1.16) * smooth(y, 0.1, -0.5) - 0.035 * a ** 2 * smooth(z, 1.13, 1.22) * smooth(y, 0.7, 0.92)
    crown = 0.05 * a ** 2.2 * smooth(y, -1.0, -1.3) * smooth(z, 0.93, 1.05) + 0.050 * a ** 2 * smooth(z, 1.25, 1.70) + 0.050 * a ** 7 * smooth(z, 1.45, 1.74)
    dome = 0.016 * smooth(a, 0.68, 0.58) * smooth(z, 0.98, 1.03) * smooth(y, -1.24, -1.42) * smooth(y, -2.52, -2.3)
    return x * k + np.sign(x) * swell, y + bow, z - crown + dome


bend = Bend(how, x=[0] + [k * v for k in SIDES for v in (0.24, 0.46, 0.58, 0.64, 0.74, 0.82, 0.88)], y=steps(-2.62, -2.02, 0.10) + steps(-1.90, 1.02, 0.18) + steps(1.10, 2.62, 0.30),
            z=[0.50, 0.63, 0.80, 0.93, 0.985, 1.02, 1.07, 1.12, 1.30, 1.48, 1.60, 1.69, 1.74])
arches = [cyl(0.462, 0.42, "x", (0.86 * k, w, R + 0.012), 48) for k in SIDES for w in (WF, WR)]


# --- From far away: the same curves, with few points
if LOD:
    near = LOD == 2
    rough = Bend(how, x=[0, -0.5, 0.5, -0.8, 0.8] if near else [], y=[-2.3, -2.05, -1.6, -1.0, 0.2, 1.9] if near else [], z=[0.72, 1.0, 1.12, 1.4] if near else [1.12])
    outline = [(-2.50, 0.46), (-2.56, 0.72), (-2.53, 1.0), (-1.17, 1.135), (-0.36, 1.700), (0.14, 1.782), (0.74, 1.728), (0.89, 1.625), (1.02, 1.12), (1.02, 0.46)]
    wheels = [(k * 0.80, w, R) for k in SIDES for w in (WF, WR)]
    if near:
        edge = (lambda p, d: abs(p.x) > W - 0.01 and p.z > 0.9 and p.y < 0.99 and abs(d.x) < 0.1, 0.05), (lambda p, d: p.y < -2.4 and abs(d.z) > 0.9, 0.12)
        part("body", "carpaint_yellow", rough([bevel(prism(outline, "x", -W, W), *edge, segs=2), cut(box(2 * W, 1.60, 0.67, (0, 1.860, 0.795)), box(1.50, 1.47, 0.8, (0, 1.855, 1.12)))]))
        part("windows", "glass_dark", rough([on_slope([(-0.83, 0.05), (0.83, 0.05), (0.81, 0.89), (-0.81, 0.89)], (-1.17, 1.135), (-0.36, 1.700), -0.01, 0.004), on_slope([(-0.79, 0.06), (0.79, 0.06), (0.77, 0.50), (-0.77, 0.50)], (1.02, 1.12), (0.890, 1.625), -0.01, 0.004, -1)]
             + [prism([(-0.945, 1.175), (0.855, 1.190), (0.72, 1.59), (0.3, 1.652), (-0.10, 1.652), (-0.315, 1.600)], "x", k * 0.92, k * 0.934) for k in SIDES]))
        part("bumpers", "plastic_black", rough([prism([(-2.55, 0.36), (-2.645, 0.47), (-2.645, 0.635), (-2.58, 0.73), (-2.09, 0.73), (-2.09, 0.36)], "x", -0.945, 0.945), box(1.80, 0.20, 0.155, (0, 2.755, 0.495)), box(0.98, 0.03, 0.21, (0, -2.555, 0.85))] + [box(0.17, 1.92, 0.05, (0.895 * k, -0.025, 0.385)) for k in SIDES]
             + [prism(circle(0.50, (w, R + 0.012), 7, 0, 180), "x", k * 0.80, k * 0.945) for k in SIDES for w in (WF, WR)]), [box(0.20, 0.10, 0.15, (1.0 * k, -0.82, 1.24)) for k in SIDES])
        squares = [[(k * 0.936, -1.034 + 0.22 * (i + d), 0.60 + 0.275 * (j + e)) for d, e in ((0, 0), (1, 0), (1, 1), (0, 1))][::k] for k in SIDES for i in range(9) for j in range(2) if (i + j) % 2]
        part("checks", "carpaint_black", rough(mesh([p for q in squares for p in q], [[4 * n + m for m in range(4)] for n in range(len(squares))]), fine=False))
        part("sign", "plastic_plate", rough([box(0.012, 0.47, 0.40, (k * 0.932, -0.52, 0.825)) for k in SIDES]))
        part("bull", "paint_dark", tube([(0.31, -2.62, 0.46), (0.31, -2.86, 0.48), (0.30, -2.86, 0.945), (-0.30, -2.86, 0.945), (-0.31, -2.86, 0.48), (-0.31, -2.62, 0.46)], 0.032, 5), box(0.50, 0.20, 0.16, (0, -2.77, 0.51)), tube([(0.80, 1.64, 1.14), (0.66, 1.12, 1.75), (-0.66, 1.12, 1.75), (-0.80, 1.64, 1.14)], 0.041, 5), [tube([(0.63 * k, 1.11, 1.75), (0.808 * k, 1.85, 1.14)], 0.036, 5) for k in SIDES], box(1.22, 0.28, 0.03, (0, 0.16, 1.84)))
        part("heads", "lamp_far", rough([box(0.36, 0.05, 0.16, (0.70 * k, -2.545, 0.87)) for k in SIDES]))
        part("tails", "lamp_tail", rough([box(0.16, 0.13, 0.32, (0.86 * k, 2.60, 0.925)) for k in SIDES]))
        part("load", "metal_aluminium", box(1.20, 0.46, 0.38, (0, 1.40, 0.95)))
        part("cones", "plastic_orange", [turned([(0.75, 0), (0.75, 0.13), (1.31, 0.03), (1.31, 0)], 7, "z", (x, 2.22, 0)) for x in (-0.42, -0.04, 0.34)])
        part("tyres", "rubber_tyre", [cyl(R, 0.25, "x", at, 16) for at in wheels])
        part("rims", "metal_rim", [cyl(0.215, 0.262, "x", at, 10) for at in wheels])
    else:
        part("body", "carpaint_yellow", rough([prism([(-2.60, 0.45), (-2.56, 0.98), (-1.17, 1.13), (2.70, 1.13), (2.70, 0.45)], "x", -W, W)]))
        part("cab", "glass_far", rough(prism([(-1.17, 1.13), (-0.30, 1.74), (0.80, 1.72), (1.02, 1.13)], "x", -W, W)))
        part("tyres", "rubber_tyre", [box(1.80, 0.70, 0.45, (0, w, 0.225)) for w in (WF, WR)])
    part("beacon", "lamp_beacon", [cyl(0.060, 0.17, "z", (x, 0.16, 1.93), 7) for x in (-0.5, 0.27, 0.5)] if near else box(1.06, 0.12, 0.14, (0, 0.16, 1.91)))
    save()

# --- Cab and nose, in one side profile
GLASS = ((-1.17, 1.135), (-0.36, 1.700))  # windscreen, bottom and top
BACK = ((1.02, 1.12), (0.890, 1.625))
hood = curve([(-2.525, 1.012), (-2.2, 1.068), (-1.7, 1.110), (-1.17, 1.135)], 5)
roof = curve([(-0.36, 1.700), (-0.16, 1.752), (0.14, 1.782), (0.46, 1.772), (0.74, 1.728), (0.865, 1.685)], 4)
side = [(-2.50, 0.46, 0.06), (-2.562, 0.72, 0.06), (-2.562, 0.955, 0.055), *hood[1:-1], (*hood[-1], 0.02), (*roof[0], 0.18), *roof[1:-3], (*roof[-1], 0.066), (*BACK[1], 0.05), (*BACK[0], 0.06), (1.02, 0.46, 0.06)]
nose = prism(fillet([(-W, -2.60, 0.17), (W, -2.60, 0.17), (W, 1.2), (-W, 1.2)], segs=8), "z", 0.4, 1.9)
shell = common(pillow(fillet(side, segs=5), "x", -W, W, 0.048, 5), nose)
cabin = prism([(-0.99, 0.60), (0.96, 0.60), (0.965, 1.10), (0.845, 1.600), (0.72, 1.680), (0.46, 1.722), (0.14, 1.732), (-0.16, 1.702), (-0.33, 1.655), (-1.07, 1.13), (-1.07, 0.90)], "x", -0.865, 0.865)
front_door = [(-1.045, 0.565, 0.05), (-0.012, 0.565, 0.03), (-0.012, 1.702, 0.02), (-0.170, 1.688, 0.4), (-0.325, 1.640, 0.12), (-1.022, 1.145, 0.05), (-1.045, 1.0, 0.2)]
rear_door = [(0.012, 0.565, 0.03), (0.86, 0.565, 0.10), (0.935, 0.80, 0.2), (0.935, 1.12, 0.10), (0.850, 1.500, 0.20), (0.730, 1.640, 0.12), (0.460, 1.693, 0.6), (0.012, 1.704, 0.02)]
front_glass = [(-0.950, 1.172, 0.03), (-0.075, 1.180, 0.02), (-0.075, 1.655, 0.02), (-0.180, 1.645, 0.4), (-0.315, 1.600, 0.10)]
rear_glass = [(0.055, 1.182, 0.02), (0.858, 1.196, 0.07), (0.795, 1.480, 0.20), (0.690, 1.598, 0.10), (0.440, 1.648, 0.6), (0.055, 1.658, 0.02)]
gaps = [ring(offset(fillet(d), 0.003), 0.006, "x", k * 0.905, k * 1.0) for d in (front_door, rear_door) for k in SIDES]
bonnet = [(-0.795, -2.70), (0.795, -2.70), (0.795, -1.235, 0.04), (-0.795, -1.235, 0.04)]
gaps += [ring(fillet(bonnet), 0.006, "z", 0.985, 1.2), box(1.60, 0.10, 0.006, (0, -2.55, 0.985))]
screen = fillet([(-0.86, 0.035, 0.06), (0.86, 0.035, 0.06), (0.835, 0.935, 0.12), (0, 0.955, 3.0), (-0.835, 0.935, 0.12)], segs=5)
window = fillet([(-0.80, 0.055, 0.05), (0.80, 0.055, 0.05), (0.775, 0.475, 0.09), (-0.775, 0.475, 0.09)], segs=4)
opening = [on_slope(screen, *GLASS, -0.12, 0.05), on_slope(window, *BACK, -0.12, 0.05, -1)] + [prism(fillet(g), "x", k * 0.80, k * 1.0) for g in (front_glass, rear_glass) for k in SIDES]
lamp_front = fillet([(0.525, 0.795, 0.03), (0.66, 0.762, 0.03), (1.0, 0.762), (1.0, 0.965), (0.525, 0.965, 0.02)])
lamp_side = fillet([(-2.75, 0.70), (-2.40, 0.70), (-2.265, 0.80, 0.06), (-2.150, 0.965, 0.02), (-2.75, 0.965)])
socket = common(prism(lamp_front, "y", -2.75, -2.1), prism(lamp_side, "x", 0.4, 1.0))
grille = fillet([(-0.415, 0.735, 0.04), (0.415, 0.735, 0.04), (0.495, 0.80, 0.04), (0.495, 0.960, 0.02), (-0.495, 0.960, 0.02), (-0.495, 0.80, 0.04)])
handles = [(y, 1.03) for y in (-0.16, 0.735)]
cups = [ball(1, (k * 0.955, y, z), 24, (0.045, 0.085, 0.032)) for y, z in handles for k in SIDES]
solid = shell
shell = cut(shell, cabin, *arches, *opening, *gaps, *cups, both(copy(socket)), prism(grille, "y", -2.75, -2.45), box(1.62, 0.055, 0.2, (0, -1.195, 1.17)))
part("cab", "carpaint_yellow", bend(lined(shell, offset([(-0.99, 0.60), (0.96, 0.60), (0.965, 1.10), (0.845, 1.600), (0.72, 1.680), (0.46, 1.722), (0.14, 1.732), (-0.16, 1.702), (-0.33, 1.655), (-1.07, 1.13), (-1.07, 0.90)], 0.006), 0.87)), detail=2.2)

# --- Glass: flush, in black rims, and curved like the body
part("panes", "glass_clear", bend([on_slope(offset(screen, -0.028), *GLASS, -0.009, -0.004), on_slope(offset(window, -0.02), *BACK, -0.009, -0.004, -1)]
     + [prism(offset(fillet(g), -0.010), "x", k * 0.915, k * 0.920) for g in (front_glass, rear_glass) for k in SIDES]), wipe=[(*bend.point(x, *GLASS[0]), 0.60) for x in (0.42, -0.22)])
part("seals", "rubber_seal", bend([on_slope((offset(screen, 0.001), offset(screen, -0.045)), *GLASS, -0.020, -0.003), on_slope((offset(window, 0.001), offset(window, -0.035)), *BACK, -0.020, -0.003, -1)]
     + [ring(offset(fillet(g), 0.001), 0.016, "x", k * 0.907, k * 0.9265) for g in (front_glass, rear_glass) for k in SIDES]), detail=0.5)
# The black post between the two doors, as on most cars.
part("posts", "plastic_gloss", bend([prism(fillet([(a, 1.178), (b, 1.178), (b, 1.660), (a, 1.660)]), "x", k * 0.926, k * 0.9315) for a, b in ((-0.072, -0.018), (0.018, 0.052)) for k in SIDES]))
part("cowl", "plastic_black", bend([box(1.60, 0.052, 0.05, (0, -1.195, 1.085))] + [box(0.50, 0.007, 0.012, (0.45 * k, -1.21 + 0.012 * i, 1.113)) for k in SIDES for i in range(3)]), detail=0.5)
wiper = []
for x0, x1, x2 in ((0.42, 0.10, -0.28), (-0.22, -0.38, -0.66)):
    p = lambda x, s, h: bend.point(x, GLASS[0][0] + 0.820 * s - 0.572 * h, GLASS[0][1] + 0.572 * s + 0.820 * h)  # noqa: E731
    wiper += [cyl(0.014, 0.03, "z", bend.point(x0, -1.20, 1.115), 12), tube([bend.point(x0, -1.20, 1.128), p(x0, 0.02, 0.022), p(x1, 0.115, 0.014)], 0.006, 8), tube([p(x1 + (x2 - x1) * t + 0.27 * (1 - t), 0.075 + 0.085 * t, 0.004) for t in np.linspace(-0.15, 1, 8)], 0.0065, 6)]
part("wipers", "plastic_black", wiper, detail=0.5)

# --- Nose: grille, lamps with something inside, bumper
part("grille_box", "plastic_black", bend([prism(offset(grille, 0.001), "y", -2.475, -2.452)]), detail=0.4)
part("grille_rim", "chrome_rod", bend([ring(offset(grille, 0.006), 0.034, "y", -2.574, -2.535)]))
bars = [bevel(box(1.0, 0.030, 0.026, (0, -2.548, z)), (lambda p, d: True, 0.007), segs=2) for z in (0.785, 0.846, 0.907)]
mesh_ = [box(0.006, 0.020, 0.25, (0.070 * i, -2.526, 0.85)) for i in range(-7, 8)] + [box(1.0, 0.008, 0.006, (0, -2.518, 0.755 + 0.034 * i)) for i in range(7)]
inside = prism(offset(grille, -0.010), "y", -2.7, -2.3)
part("grille", "plastic_gloss", bend([common(b, inside) for b in bars]))
part("grille_mesh", "plastic_black", bend([common(b, inside) for b in mesh_]), detail=0.5)
lens = common(copy(solid), copy(socket))
lamps = ((0.605, 0.882, 0.052), (0.735, 0.880, 0.055))
hollow = cut(common(prism(offset(lamp_front, -0.007), "y", -2.8, -2.0), prism(offset(lamp_side, -0.007), "x", 0, 1.0)), box(1.72, 1, 1, (0, -1.95, 0.9)))
part("lamp_box", "plastic_gloss", bend(both(cut(lens, hollow))), detail=1.8)
part("lamp_back", "metal_aluminium", bend(both(cut(common(prism(offset(lamp_front, -0.007), "y", -2.480, -2.448), box(0.40, 1, 1, (0.68, -2.4, 0.9))), [cyl(q * 1.02, 0.2, "y", (x, -2.5, z), 28) for x, z, q in lamps]))), detail=0.5)
part("lamp_cover", "glass_lens", bend(both(common(cut(copy(lens), move(copy(lens), -0.0035, 0.0035, 0)), prism(offset(lamp_front, -0.003), "y", -2.8, -2.0), prism(offset(lamp_side, -0.003), "x", 0, 1.0)))))
part("reflectors", "chrome_mirror", bend([turned(dish(q, 0.078), 18, "y", (k * x, -2.525, z)) for x, z, q in lamps for k in SIDES], fine=False))
part("bulbs", "lamp_head", bend([ball(0.024, (k * x, -2.497, z), 10, (1, 0.9, 1)) for x, z, _ in lamps for k in SIDES] + both(box(0.30, 0.050, 0.012, (0.695, -2.497, 0.795), 0.003)), fine=False))
part("turn_f", "lamp_amber", bend(both(box(0.045, 0.16, 0.045, (0.884, -2.335, 0.905), 0.010))))

bumper_side = fillet([(-2.30, 0.355), (-2.55, 0.365, 0.05), (-2.645, 0.47, 0.05), (-2.645, 0.635, 0.03), (-2.59, 0.728, 0.02), (-2.10, 0.735), (-2.10, 0.355)], segs=4)
bumper = common(pillow(bumper_side, "x", -0.948, 0.948, 0.018, 3), prism(fillet([(-0.948, -2.66, 0.20), (0.948, -2.66, 0.20), (0.948, -2.0), (-0.948, -2.0)], segs=8), "z", 0.3, 0.8))
plain_bumper = copy(bumper)
intake = fillet([(-0.40, 0.425, 0.02), (0.40, 0.425, 0.02), (0.46, 0.515, 0.02), (-0.46, 0.515, 0.02)])
fog = fillet([(0.60, 0.485, 0.05), (0.80, 0.475, 0.05), (0.815, 0.625, 0.06), (0.625, 0.625, 0.06)])
bumper = cut(bumper, *arches, prism(intake, "y", -2.7, -2.50), both(prism(fog, "y", -2.7, -2.585)), box(0.44, 0.04, 0.135, (0, -2.650, 0.605)), box(1.1, 0.7, 0.5, (0, -2.12, 0.50)))
part("bumper", "carpaint_yellow", bend(common(copy(bumper), box(3, 3, 1, (0, -2.4, 0.972)))), detail=1.4)
part("bumper_low", "plastic_black", bend(common(bumper, box(3, 3, 1, (0, -2.4, -0.028)))))
slash = [prism([(k * (0.44 + 0.125 * i), 0.735), (k * (0.505 + 0.125 * i), 0.735), (k * (0.595 + 0.125 * i), 0.478), (k * (0.53 + 0.125 * i), 0.478)], "y", -2.70, -2.36) for k in SIDES for i in range(4)]
grown_ = common(pillow(offset(bumper_side, 0.0015), "x", -0.9495, 0.9495, 0.019, 3), prism(fillet([(-0.9495, -2.6615, 0.20), (0.9495, -2.6615, 0.20), (0.9495, -2.0), (-0.9495, -2.0)], segs=8), "z", 0.3, 0.8))
part("slashes", "carpaint_black", bend(cut(common(grown_, merged(slash)), plain_bumper, both(prism(offset(fog, 0.006), "y", -2.8, -2.0)), prism(offset(intake, 0.006), "y", -2.8, -2.0))))
part("intake", "plastic_gloss", bend([common(box(1.0, 0.015, 0.010, (0, -2.56, 0.437 + 0.022 * i)), prism(offset(intake, 0.004), "y", -2.8, -2.0)) for i in range(4)] + [prism(offset(intake, 0.004), "y", -2.512, -2.500)]), detail=0.5)
part("fogs", "lamp_white", bend(both(cyl(0.049, 0.014, "y", (0.71, -2.596, 0.552), 26, 0.005)), fine=False))
part("fog_rims", "chrome_rod", bend(both(pipe(0.060, 0.047, 0.026, "y", (0.71, -2.596, 0.552), 26)), fine=False))
skid = prism(fillet([(-2.35, 0.362), (-2.552, 0.372, 0.03), (-2.653, 0.470), (-2.658, 0.462), (-2.556, 0.356, 0.03), (-2.35, 0.346)]), "x", -0.40, 0.40)
part("skid", "metal_aluminium", bend(skid))
part("plate_f", "plastic_plate", box(0.40, 0.008, 0.125, (0, -2.634, 0.605), 0.003))
part("hooks", "metal_black", [tube([(k * 0.50 - 0.03, -2.45, 0.41), (k * 0.50 - 0.03, -2.60, 0.405), (k * 0.50 + 0.03, -2.60, 0.405), (k * 0.50 + 0.03, -2.45, 0.41)], 0.009, 7, 0.03) for k in SIDES], detail=0.5)

# --- Bull bar, and the winch it shelters
part("bull", "paint_dark", tube([(0.31, -2.62, 0.452), (0.31, -2.835, 0.462), (0.31, -2.875, 0.60), (0.29, -2.855, 0.945), (-0.29, -2.855, 0.945), (-0.31, -2.875, 0.60), (-0.31, -2.835, 0.462), (-0.31, -2.62, 0.452)], 0.031, 16, 0.10), box(0.66, 0.235, 0.014, (0, -2.775, 0.424), 0.004), [box(0.05, 0.50, 0.070, (0.31 * k, -2.44, 0.440)) for k in SIDES], [box(0.012, 0.20, 0.09, (0.262 * k, -2.775, 0.470)) for k in SIDES])
part("winch", "metal_black", [cyl(0.074, 0.115, "x", (0.195 * k, -2.765, 0.512), 24, 0.012) for k in SIDES], [box(0.115, 0.13, 0.06, (0.195 * k, -2.765, 0.456)) for k in SIDES], [box(0.20, 0.022, 0.024, (0, -2.765 + 0.055 * j, 0.572)) for j in SIDES], bevel(box(0.17, 0.10, 0.07, (0.16, -2.765, 0.612)), (lambda p, d: True, 0.012), segs=2), [cyl(0.008, 0.012, "x", (0.255 * k, -2.765 + 0.050 * cos(a), 0.512 + 0.050 * sin(a)), 6) for k in SIDES for a in range(0, 360, 60)])
part("cable", "metal_zinc", outwards(turned([(-0.140 + 0.28 * i / 16, 0.050 + (0.006 if i % 2 else 0)) for i in range(17)] + [(0.140, 0.03), (-0.140, 0.03)], 14, "x", (0, -2.765, 0.512))), tube([(-0.03, -2.812, 0.492), (-0.03, -2.930, 0.480)], 0.0055, 8), detail=0.8)
part("fairlead", "metal_black", frame(rect(0.24, 0.115, (0, 0.480), 0.01), rect(0.17, 0.055, (0, 0.480), 0.005), "y", -2.908, -2.894), [cyl(0.013, 0.17, "x", (0, -2.915, 0.480 + 0.030 * k), 12) for k in SIDES], [box(0.03, 0.03, 0.05, (0.10 * k, -2.885, 0.448)) for k in SIDES])
part("hook", "metal_worn", tube([(-0.03, -2.925, 0.480), (-0.03, -2.945, 0.470), (-0.03, -2.950, 0.425), (-0.005, -2.950, 0.400), (0.020, -2.950, 0.420), (0.014, -2.950, 0.445)], 0.0085, 10, 0.02))
part("strap", "fabric_orange", box(0.024, 0.004, 0.12, (-0.03, -2.961, 0.385)))
part("bar_lamps", "plastic_black", [cyl(0.052, 0.050, "y", (0.13 * k, -2.905, 0.862), 24, 0.012) for k in SIDES], [cyl(0.010, 0.05, "z", (0.13 * k, -2.875, 0.915), 10) for k in SIDES])
part("bar_lens", "lamp_white", [cyl(0.044, 0.006, "y", (0.13 * k, -2.932, 0.862), 24, 0.002) for k in SIDES])

# --- Load bed: a box of its own, a finger behind the cab
bed = bevel(box(2 * W, 1.60, 0.67, (0, 1.860, 0.795)), (lambda p, d: abs(p.x) > 0.9 and p.y > 2.6 and abs(d.z) > 0.9, 0.05), (lambda p, d: p.z > 1.1, 0.022), segs=4)
tailgate = fillet([(-0.785, 0.585, 0.03), (0.785, 0.585, 0.03), (0.785, 1.20), (-0.785, 1.20)])
lamp_r = box(0.16, 0.13, 0.325, (0.875, 2.615, 0.925), 0.012)
tub = cut(copy(bed), box(1.62, 1.48, 0.30, (0, 1.86, 0.53)), bevel(box(1.50, 1.47, 0.8, (0, 1.855, 1.12)), (lambda p, d: abs(d.z) > 0.9 or p.z < 0.9, 0.03), segs=3), *arches, ring(tailgate, 0.007, "y", 2.64, 2.70), box(1.558, 0.06, 0.007, (0, 2.66, 0.588)), both(copy(lamp_r)),
          ring(fillet([(1.12, 0.93, 0.03), (1.26, 0.93, 0.03), (1.26, 1.06, 0.03), (1.12, 1.06, 0.03)]), 0.005, "x", -0.915, -1.0), box(0.30, 0.03, 0.085, (0, 2.665, 0.985), 0.01),
          prism(fillet([(-0.62, 0.68, 0.03), (0.62, 0.68, 0.03), (0.62, 0.88, 0.03), (-0.62, 0.88, 0.03)]), "y", 2.654, 2.70))
part("bed", "carpaint_yellow", bend(tub), detail=1.6)
part("bed_floor", "plastic_black", [cut(box(1.47, 1.44, 0.012, (0, 1.855, 0.728)), copy(arches[1]), copy(arches[3]))] + [box(0.075, 1.42, 0.014, (-0.49 + 0.196 * i, 1.855, 0.740), 0.005) for i in range(6)] + both(cut(prism(fillet([(1.10, 0.73), (2.00, 0.73), (2.00, 0.84, 0.06), (1.86, 0.94, 0.06), (1.24, 0.94, 0.06), (1.10, 0.84, 0.06)]), "x", 0.60, 0.735), copy(arches[3]))), detail=0.6)
part("bed_rail", "plastic_black", bend([box(0.115, 1.55, 0.020, (0.835 * k, 1.862, 1.134), 0.007) for k in SIDES] + [box(1.55, 0.085, 0.020, (0, 2.614, 1.134), 0.007), box(1.55, 0.05, 0.020, (0, 1.090, 1.134), 0.007)]))
part("gate_latch", "plastic_black", bend([box(0.285, 0.012, 0.075, (0, 2.656, 0.985), 0.006), box(0.16, 0.022, 0.028, (0, 2.656, 0.995), 0.008)]))
for name, look, low, high in (("tails", "lamp_tail", 0.768, 0.862), ("reverse", "lamp_white", 0.865, 0.915), ("turn_r", "lamp_amber", 0.918, 0.968), ("stops", "lamp_stop", 0.971, 1.082)):
    part(name, look, bend(both(common(box(0.154, 0.124, 0.319, (0.875, 2.615, 0.925), 0.012), box(0.3, 0.3, high - low, (0.9, 2.6, (low + high) / 2))))))
step = cut(bevel(box(1.80, 0.20, 0.155, (0, 2.755, 0.495)), (lambda p, d: p.y > 2.8 and abs(d.z) > 0.9, 0.055), (lambda p, d: p.y > 2.7, 0.018), segs=4), box(0.46, 0.06, 0.20, (0, 2.85, 0.475)), box(0.70, 0.13, 0.02, (0, 2.765, 0.572)))
part("bumper_r", "plastic_black", bend(step))
part("tread_r", "metal_aluminium", [box(0.68, 0.11, 0.006, (0, 2.765, 0.5655))] + [box(0.62, 0.006, 0.004, (0, 2.725 + 0.02 * i, 0.5700)) for i in range(5)])
part("plate_r", "plastic_plate", box(0.40, 0.008, 0.125, (0, 2.824, 0.478), 0.003))
part("hitch", "metal_zinc", [box(0.06, 0.26, 0.05, (0, 2.80, 0.398), 0.006), cyl(0.014, 0.06, "z", (0, 2.90, 0.43), 12), ball(0.027, (0, 2.90, 0.475), 16)])
part("chevron", "stripe_yellow_black", bend(prism(fillet([(-0.61, 0.69, 0.02), (0.61, 0.69, 0.02), (0.61, 0.87, 0.02), (-0.61, 0.87, 0.02)]), "y", 2.652, 2.656)))

# --- Sides: arches, steps, handles, mirrors, livery
lip = lambda w: circle(0.508, (w, R + 0.012), 22, -12, 192) + circle(0.456, (w, R + 0.012), 22, -12, 192)[::-1]  # noqa: E731
part("flares", "carpaint_yellow", bend([bevel(prism(lip(w), "x", 0.885 * k, 0.958 * k), (lambda p, d: abs(p.x) > 0.95 and abs(d.x) < 0.5, 0.014), segs=3, above=40) for w in (WF, WR) for k in SIDES], fine=False))
part("liners", "plastic_black", [prism(circle(0.468, (w, R + 0.012), 16, 0, 180) + circle(0.458, (w, R + 0.012), 16, 0, 180)[::-1], "x", 0.62 * k, 0.885 * k) for w in (WF, WR) for k in SIDES] + [box(0.012, 0.93, 0.46, (0.622 * k, w, 0.62)) for w in (WF, WR) for k in SIDES], detail=0.4)
part("steps", "plastic_black", bend([bevel(box(0.17, 1.92, 0.05, (0.895 * k, -0.025, 0.385)), (lambda p, d: True, 0.018), segs=3) for k in SIDES]))
part("step_pads", "metal_aluminium", bend([box(0.10, 0.50, 0.006, (0.905 * k, y, 0.4125)) for k in SIDES for y in (-0.50, 0.45)]))
part("step_arms", "metal_black", [box(0.42, 0.05, 0.035, (0.62 * k, y, 0.385)) for k in SIDES for y in (-0.7, 0.0, 0.65)], detail=0.4)
part("handles", "metal_aluminium", bend([bevel(box(0.018, 0.205, 0.030, (k * 0.941, y + 0.01, z)), (lambda p, d: True, 0.008), segs=3) for y, z in handles for k in SIDES] + [box(0.03, 0.022, 0.022, (k * 0.925, y + 0.01 + 0.087 * j, z)) for y, z in handles for k in SIDES for j in SIDES], fine=False))
heads, glasses, repeaters, arms = [], [], [], []
for k in SIDES:
    x, y, z = bend.point(k * W, -0.865, 1.165)
    head = loft([[(k * (0.125 + 0.115 * u * f), d, 0.095 + 0.090 * v * f) for u, v in rect(2, 2, r=0.55, segs=5)] for d, f in ((-0.075, 0.30), (-0.068, 0.55), (-0.045, 0.80), (0.0, 0.96), (0.045, 1.0), (0.058, 0.97))])
    heads.append(move(cut(outwards(head), box(0.196, 0.03, 0.146, (k * 0.125, 0.062, 0.095), 0.012)), x, y, z))
    glasses.append(move(box(0.192, 0.004, 0.142, (k * 0.125, 0.052, 0.095)), x, y, z))
    repeaters.append(move(box(0.10, 0.012, 0.012, (k * 0.135, -0.073, 0.092), 0.004), x, y, z))
    arms += [move(tube([(-k * 0.02, 0.0, 0.028), (k * 0.045, 0.0, 0.034), (k * 0.085, 0.0, 0.055)], 0.026, 14, flat=0.7), x, y, z), bend(prism(fillet([(-0.945, 1.176, 0.01), (-0.80, 1.176, 0.02), (-0.80, 1.27, 0.03)]), "x", k * 0.926, k * 0.932))]
part("mirrors", "plastic_black", heads, arms)
part("glass_m", "chrome_mirror", glasses)
part("repeaters", "lamp_amber", repeaters)
clear = [ring(offset(fillet(d), 0.008), 0.016, "x", k * 0.8, k * 1.0) for d in (front_door, rear_door) for k in SIDES] + [cyl(0.513, 0.42, "x", (0.86 * k, w, R + 0.012), 48) for k in SIDES for w in (WF, WR)] + [ball(1, (k * 0.94, y, z), 24, (0.09, 0.098, 0.044)) for y, z in handles for k in SIDES]
# Checks on the doors, five high; the two signs lie on them.
SIGN, NUMBER = (-0.52, 0.825, 0.47, 0.40), (0.40, 0.880, 0.44, 0.135)
CHECK, LOW = 0.1100, 0.592
checks = [box(0.0030, CHECK - 0.0006, CHECK - 0.0006, (k * 0.9315, -1.034 + CHECK * (i + 0.5), LOW + CHECK * (j + 0.5))) for k in SIDES for i in range(18) for j in range(5) if (i + j) % 2]
doors_ = [prism(offset(fillet(d), -0.012), "x", k * 0.90, k * 0.97) for d in (front_door, rear_door) for k in SIDES]
checks = common(cut(merged(checks), clear, [box(0.1, w - 0.004, h - 0.004, (k * 0.93, y, z)) for k in SIDES for y, z, w, h in (SIGN, NUMBER)]), merged(doors_))
part("checks", "carpaint_black", bend(checks), detail=1.3)
part("signs", "plastic_plate", bend([prism(rect(w, h, (y, z), 0.012), "x", k * 0.930, k * 0.9335) for k in SIDES for y, z, w, h in (SIGN, NUMBER)]), detail=1.2)
part("sign_rims", "plastic_gloss", bend([ring(rect(w - 0.012, h - 0.012, (y, z), 0.008), 0.006, "x", k * 0.9330, k * 0.9345) for k in SIDES for y, z, w, h in (SIGN, NUMBER)]), detail=0.5)
words = []
for k in SIDES:
    for text, tall, y, z in (("AIRPORT", 0.062, SIGN[0], 0.775), ("OPERATIONS", 0.042, SIGN[0], 0.690), ("OP 07", 0.088, NUMBER[0], NUMBER[1])):
        words.append(move(rot(letters(text, tall, 0.002), z=90 * k), k * 0.9345, y, z))
part("words", "plastic_gloss", bend(words, fine=False), detail=0.6)
# The mark of a closed runway, which is what this pickup looks after.
part("mark", "carpaint_orange", bend([common(move(rot(box(0.0020, 0.24, 0.034), 45 * j), k * 0.9345, SIGN[0], 0.910), box(1, 0.135, 0.135, (k * 0.93, SIGN[0], 0.910))) for k in SIDES for j in (1,)] + [cut(common(move(rot(box(0.0020, 0.24, 0.034), -45), k * 0.9345, SIGN[0], 0.910), box(1, 0.135, 0.135, (k * 0.93, SIGN[0], 0.910))), move(rot(box(0.1, 0.5, 0.0345), 45), k * 0.9345, SIGN[0], 0.910)) for k in SIDES], fine=False))

# --- Inside
part("trim", "plastic_dash", bend([prism([(-0.98, 0.62), (0.94, 0.62), (0.945, 1.10), (0.94, 1.155), (-1.02, 1.155)], "x", k * 0.835, k * 0.862) for k in SIDES] + [box(1.70, 1.92, 0.02, (0, -0.02, 0.612)), box(1.70, 0.02, 0.52, (0, 0.952, 0.86)), box(1.50, 0.62, 0.008, (0, 0.24, 1.706))], fine=False), detail=0.4)


def seat(x, y, wide):
    pad = bevel(box(wide, 0.50, 0.15, (0, 0, 0)), (lambda p, d: p.z > 0, 0.055), (lambda p, d: True, 0.02), segs=2)
    back = bevel(box(wide - 0.02, 0.13, 0.62, (0, 0, 0.29)), (lambda p, d: True, 0.05), segs=2)
    return [move(rot(pad, 4), x, y - 0.02, 0.845), move(rot(back, -14), x, y + 0.23, 0.83)]


def head_rest(x, y):
    return [move(rot(bevel(box(0.25, 0.085, 0.16), (lambda p, d: True, 0.035), segs=2), -10), x, y + 0.405, 1.50)]


part("seats", "fabric_seat", seat(0.36, -0.20, 0.50), seat(-0.36, -0.20, 0.50), [m for x in (0.40, -0.40) for m in seat(x, 0.46, 0.72)], head_rest(0.36, -0.20), head_rest(-0.36, -0.20), detail=0.6)
part("rest_pins", "metal_zinc", [cyl(0.007, 0.13, "z", (0.36 * k + 0.06 * j, 0.198, 1.43), 8) for k in SIDES for j in SIDES], detail=0.4)
part("seat_base", "metal_black", [box(0.36, 0.40, 0.16, (0.36 * k, -0.22, 0.70)) for k in SIDES] + [box(1.40, 0.36, 0.16, (0, 0.44, 0.70))], detail=0.3)
dash = prism(fillet([(-1.045, 0.80), (-0.68, 0.80), (-0.64, 0.95, 0.05), (-0.70, 1.13, 0.05), (-0.80, 1.165, 0.05), (-1.045, 1.150)]), "x", -0.83, 0.83)
part("dash", "plastic_dash", bend(union(dash, box(0.42, 0.20, 0.09, (0.36, -0.75, 1.165), 0.035, 4), box(0.26, 0.60, 0.36, (0, -0.50, 0.80), 0.04, 3)), fine=False), detail=0.6)
part("screens", "plastic_gloss", [box(0.24, 0.016, 0.14, (0, -0.655, 1.075), 0.006), box(0.34, 0.012, 0.055, (0.36, -0.648, 1.165), 0.004)])
wheel = [torus(0.185, 0.0155, segs=24, sides=8), cyl(0.055, 0.045, "z", (0, 0, -0.005), 20, 0.012), box(0.34, 0.036, 0.016, (0, 0, 0), 0.006), box(0.036, 0.18, 0.016, (0, -0.09, 0), 0.006)]
part("wheel", "plastic_black", [move(rot(m, 64), 0.36, -0.47, 1.09) for m in wheel], tube([(0.36, -0.68, 0.99), (0.36, -0.48, 1.085)], 0.024), detail=0.5)
part("mirror_in", "plastic_black", [box(0.24, 0.03, 0.065, (0, -0.345, 1.588), 0.012), cyl(0.008, 0.10, "z", (0, -0.345, 1.640), 8)], detail=0.3)

# --- Underneath
rails = [box(0.07, 4.85, 0.13, (0.42 * k, 0.12, 0.455)) for k in SIDES] + [box(0.80, 0.07, 0.08, (0, y, 0.45)) for y in (-2.2, -1.0, 0.1, 1.05, 2.1)]
part("frame", "metal_black", rails, [cyl(0.042, 1.53, "x", (0, WR, R), 16), ball(0.135, (0.08, WR, R), 18, (1, 1.0, 1)), cyl(0.035, 1.53, "x", (0, WF, R), 14), box(0.46, 0.55, 0.22, (0, -1.60, 0.42), 0.04), tube([(0, -0.75, 0.44), (0.05, WR - 0.10, 0.40)], 0.035)], [tube([(0.42 * k, WF + 0.16 * j, 0.41), (0.72 * k, WF + 0.03 * j, 0.32)], 0.022, 10) for k in SIDES for j in SIDES], [box(0.065, 1.20, 0.018, (0.55 * k, WR, 0.335 + 0.018 * i)) for k in SIDES for i in range(3)], [box(0.10, 0.06, 0.12, (0.50 * k, WR + 0.58 * j, 0.41)) for k in SIDES for j in SIDES], detail=0.4)
part("exhaust", "metal_rusty", [tube([(-0.24, -0.9, 0.36), (-0.26, 0.2, 0.34)], 0.027), cyl(0.085, 0.60, "y", (-0.26, 0.45, 0.35), 20, 0.02), tube([(-0.26, 0.72, 0.35), (-0.27, 1.10, 0.36), (-0.30, 1.35, 0.58), (-0.30, 1.75, 0.58), (-0.62, 2.05, 0.42), (-0.66, 2.72, 0.36)], 0.026, 12, 0.14)], detail=0.4)
part("flaps", "rubber_seal", [box(0.23, 0.010, 0.27, (0.79 * k, w + 0.475, 0.33)) for k in SIDES for w in (WF, WR)], detail=0.6)

# --- Bed: rack, toolbox, cones
first = [(0.800, 1.640, 1.140), (0.728, 1.250, 1.585), (0.655, 1.120, 1.742), (0.500, 1.085, 1.790)]
bar = [*curve(first, 6), *[(-x, y, z) for x, y, z in curve(first, 6)[::-1]]]
second = curve([(0.808, 1.850, 1.140), (0.752, 1.480, 1.520), (0.690, 1.240, 1.700), (0.625, 1.105, 1.757)], 6)
links = [((0.768, 1.455, 1.365), (0.782, 1.645, 1.365)), ((0.722, 1.235, 1.605), (0.745, 1.425, 1.572))]
part("sport_bar", "paint_dark", tube(bar, 0.041, 11), [tube([(x * k, y, z) for x, y, z in second], 0.036, 11) for k in SIDES], [tube([(x * k, y, z) for x, y, z in line], 0.030, 10) for line in links for k in SIDES], [bevel(box(0.105, 0.36, 0.018, (0.808 * k, 1.745, 1.151)), (lambda p, d: True, 0.005), segs=1) for k in SIDES], detail=1.0)
part("bar_bolts", "metal_zinc", [cyl(0.009, 0.012, "z", (0.808 * k + 0.036 * i, 1.745 + 0.155 * j, 1.164), 6) for k in SIDES for i in SIDES for j in SIDES], detail=0.4)
part("toolbox", "metal_aluminium", [bevel(box(1.17, 0.44, 0.36, (0, 1.40, 0.925)), (lambda p, d: True, 0.012), segs=2), bevel(box(1.21, 0.48, 0.045, (0, 1.40, 1.128)), (lambda p, d: True, 0.012), segs=2)])
part("latch", "metal_black", [box(0.06, 0.014, 0.09, (0.42 * k, 1.627, 1.075), 0.004) for k in SIDES])
where = [(-0.42, 2.22), (-0.04, 2.22), (0.34, 2.22)]
part("cones", "plastic_orange", [turned([(0.755, 0), (0.755, 0.135), (0.775, 0.128), (1.31, 0.030), (1.32, 0.024), (1.32, 0)], 20, "z", (x, y, 0)) for x, y in where])
part("cone_feet", "rubber_tyre", [bevel(box(0.34, 0.34, 0.032, (x, y, 0.7615)), (lambda p, d: abs(d.z) > 0.9, 0.05), (lambda p, d: True, 0.006), segs=2) for x, y in where], detail=0.6)
part("cone_tape", "reflect_white", [turned([(a, 0.128 - 0.1832 * (a - 0.775) - 0.004), (a, 0.128 - 0.1832 * (a - 0.775) + 0.0025), (b, 0.128 - 0.1832 * (b - 0.775) + 0.0025), (b, 0.128 - 0.1832 * (b - 0.775) - 0.004)], 14, "z", (x, y, 0)) for x, y in where for a, b in ((0.93, 1.03), (1.10, 1.19))], detail=0.6)

# --- Roof: three beacons on a tray, a siren, aerials
top = bend.point(0, 0.16, 1.782)[2]
rise = lambda x: top + 0.042 + 0.030 * (abs(x) / 0.62) ** 3  # noqa: E731
wing = [[(x, 0.16 + v * (0.158 - 0.060 * (abs(x) / 0.62) ** 2.2), rise(x) + h) for v, h in ((-1, 0.004), (-0.86, 0.013), (0.86, 0.013), (1, 0.006), (0.86, -0.009), (-0.86, -0.009))] for x in np.linspace(-0.62, 0.62, 17)]
legs = []
for k in SIDES:
    for j in SIDES:
        low = bend.point(0.735 * k, 0.16 + 0.115 * j, 1.752)
        legs += [tube([(low[0], low[1], low[2]), (0.485 * k, 0.16 + 0.085 * j, rise(0.485) - 0.004)], 0.0125, 8, flat=1.0), bevel(box(0.075, 0.055, 0.018, (low[0], low[1], low[2] + 0.004)), (lambda p, d: True, 0.005), segs=1)]
part("tray", "plastic_black", outwards(loft(wing)), legs)
places_ = [(-0.500, 0.16), (0.270, 0.16), (0.500, 0.16)]
lights = [beacon((x, y, rise(x) + 0.010), 0.95) for x, y in places_]
part("beacon_feet", "plastic_black", [foot for foot, _ in lights])
part("beacon", "lamp_beacon", [lit for _, lit in lights])
part("siren", "plastic_white", bevel(box(0.36, 0.165, 0.052, (-0.10, 0.165, top + 0.078)), (lambda p, d: True, 0.014), segs=2))
part("siren_mouth", "plastic_black", [box(0.29, 0.005, 0.005, (-0.10, 0.083, top + 0.066 + 0.0110 * i)) for i in range(3)], detail=0.5)
x, y, z = bend.point(-0.45, 0.66, 1.742)
part("aerial", "plastic_black", [turned([(-0.006, 0), (-0.006, 0.026), (0.012, 0.020), (0.030, 0.008), (0.030, 0)], 16, "z", (x, y, z)), tube([(x, y, z + 0.02), (x, y + 0.06, z + 0.30), (x, y + 0.20, z + 0.70)], 0.004, 6)], detail=0.4)
x, y, z = bend.point(0.0, 0.62, 1.750)
part("fin", "plastic_gloss", loft([[(u * a, y + v * b + c, z + h) for u, v in circle(1, segs=16)] for a, b, c, h in ((0.032, 0.085, 0, -0.008), (0.022, 0.065, 0.015, 0.018), (0.010, 0.035, 0.035, 0.045), (0.004, 0.018, 0.048, 0.055))]))

# --- Wheels: all-terrain tyres on six-spoke alloy rims, with the brake disc behind
half = [(0.0, 0.3765), (0.078, 0.3735), (0.100, 0.366), (0.116, 0.350), (0.125, 0.325), (0.1275, 0.298), (0.1250, 0.290), (0.1245, 0.262), (0.112, 0.236), (0.100, 0.221)]
tyre = turned([(-x, r) for x, r in half[:0:-1]] + half, 30)
blocks = []
for i in range(16):
    for k in SIDES:
        a = 360 * (i + (0.5 if k > 0 else 0)) / 16
        skew = 0.010 * k
        inner = loft([[(k * 0.033 + u * 0.036 * s, v * 0.048 * s + u * skew, r) for u, v in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for r, s in ((0.370, 1.0), (0.3845, 0.95))])
        shoulder = loft([[(k * (x0 if u < 0 else x1), v * 0.046 * s, r0 if u < 0 else r1) for u, v in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for x0, x1, r0, r1, s in ((0.080, 0.112, 0.366, 0.335, 1.0), (0.081, 0.122, 0.3825, 0.345, 0.94))])
        blocks += [rot(m, x=a + d) for m, d in ((inner, 0), (shoulder, 6))]
blocks = [outwards(m) for m in blocks]
face = turned([(0.030, 0), (0.046, 0.0), (0.050, 0.030), (0.046, 0.058), (0.048, 0.085), (0.066, 0.150), (0.088, 0.200), (0.092, 0.2125), (0.060, 0.2125), (0.030, 0.150), (0.022, 0.085), (0.022, 0)], 24)
holes = [prism(fillet([(r * cos(a + d), r * sin(a + d)) for r, d in ((0.090, -10), (0.195, -19.5), (0.202, 0), (0.195, 19.5), (0.090, 10))], 0.012, 1), "x", -0.05, 0.2) for a in range(0, 360, 60)]
nuts = [cyl(0.017, 0.05, "x", (0.062, 0.0635 * cos(a), 0.0635 * sin(a)), 7) for a in range(30, 390, 60)]
face = cut(face, holes, nuts)
barrel = turned([(-0.105, 0.2235), (0.099, 0.2235), (0.107, 0.233), (0.107, 0.2125), (0.02, 0.196), (-0.105, 0.210)], 24)
spots = [Matrix.Translation((k * 0.795, w, R)) @ Matrix.Rotation(0 if k > 0 else math.pi, 4, "Z") for k in SIDES for w in (WF, WR)]
part("tyre", "rubber_tyre", tyre, at=spots, sharp=40)
part("tread", "rubber_tyre", blocks, at=spots, detail=0.6)
part("rim", "metal_rim", face, barrel, at=spots)
part("cap", "plastic_gloss", cyl(0.031, 0.012, "x", (0.053, 0, 0), 14, 0.004), at=spots)
part("nut", "chrome_rod", [cyl(0.0105, 0.034, "x", (0.050, 0.0635 * cos(a), 0.0635 * sin(a)), 6) for a in range(30, 390, 60)], at=spots)
part("disc", "metal_disc", cyl(0.158, 0.022, "x", (-0.030, 0, 0), 26), cyl(0.080, 0.075, "x", (-0.012, 0, 0), 18), at=spots, detail=0.5)
part("caliper", "metal_black", prism(fillet(circle(0.178, segs=10, start=60, end=120) + circle(0.115, segs=10, start=60, end=120)[::-1]), "x", -0.065, 0.004), at=spots, detail=0.5)
save()
