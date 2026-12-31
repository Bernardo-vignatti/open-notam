# texture: 2048
# Airfield operations pickup, double cab, with an amber light bar and a chequered flag. Metres, Z up, it drives to -Y.
# joined: tread tyre, liners bed, liners cab, words bed, bumper cab, frame cab, cowl wipers, disc disc, frame frame, gate_latch gate_latch, lamp_cover lamp_box, lamp_back lamp_box, mirrors mirrors, pole pole, rack rack, wheel wheel, frame disc
from shape import *

W = 0.93            # half width of the straight drawing
WF, WR = -1.62, 1.55  # axles
R = 0.385


def how(x, y, z):
    a = np.abs(x) / W
    k = table(z, (0.36, 0.925), (0.44, 0.952), (0.55, 0.978), (0.72, 0.996), (0.82, 1.0), (0.93, 0.993), (0.985, 0.995), (1.02, 0.989), (1.06, 0.973), (1.12, 0.958), (1.30, 0.912), (1.50, 0.845), (1.66, 0.782), (1.80, 0.72))
    k = k * (1 - 0.055 * smooth(y, -1.3, -2.6) - 0.02 * smooth(y, 1.4, 2.7))
    # The wings swell round the wheels.
    swell = sum(0.022 * np.exp(-((np.hypot(y - w, z - R) - 0.50) / 0.10) ** 2) for w in (WF, WR)) * smooth(a, 0.85, 0.97) * smooth(z, 1.05, 0.9)
    bow = 0.17 * a ** 2.4 * smooth(y, -2.02, -2.62) + 0.085 * a ** 2 * smooth(z, 1.0, 1.16) * smooth(y, 0.1, -0.5) - 0.035 * a ** 2 * smooth(z, 1.13, 1.22) * smooth(y, 0.7, 0.92)
    crown = 0.05 * a ** 2.2 * smooth(y, -1.0, -1.3) * smooth(z, 0.93, 1.05) + 0.055 * a ** 2 * smooth(z, 1.25, 1.70)
    dome = 0.016 * smooth(a, 0.68, 0.58) * smooth(z, 0.98, 1.03) * smooth(y, -1.24, -1.42) * smooth(y, -2.52, -2.3)
    return x * k + np.sign(x) * swell, y + bow, z - crown + dome


bend = Bend(how, x=[0] + [k * v for k in SIDES for v in (0.24, 0.46, 0.58, 0.64, 0.78, 0.88)], y=steps(-2.62, -2.02, 0.10) + steps(-1.90, 2.62, 0.17),
            z=[0.50, 0.63, 0.80, 0.93, 0.985, 1.02, 1.07, 1.12, 1.25, 1.40, 1.55, 1.68])
arches = [cyl(0.462, 0.42, "x", (0.86 * k, w, R + 0.012), 48) for k in SIDES for w in (WF, WR)]


# --- From far away: the same curves, with few points
if LOD:
    near = LOD == 2
    rough = Bend(how, x=[0, -0.5, 0.5, -0.8, 0.8] if near else [], y=[-2.3, -2.05, -1.6, -1.0, 0.2, 1.9] if near else [], z=[0.72, 1.0, 1.12, 1.4] if near else [1.12])
    outline = [(-2.50, 0.46), (-2.56, 0.72), (-2.53, 1.0), (-1.17, 1.135), (-0.42, 1.715), (0.25, 1.768), (0.92, 1.70), (1.02, 1.12), (1.02, 0.46)]
    wheels = [(k * 0.80, w, R) for k in SIDES for w in (WF, WR)]
    if near:
        edge = (lambda p, d: abs(p.x) > W - 0.01 and p.z > 0.9 and p.y < 0.99 and abs(d.x) < 0.1, 0.05), (lambda p, d: p.y < -2.4 and abs(d.z) > 0.9, 0.12)
        part("body", "carpaint_white", rough([bevel(prism(outline, "x", -W, W), *edge, segs=2), cut(box(2 * W, 1.60, 0.67, (0, 1.860, 0.795)), box(1.50, 1.47, 0.8, (0, 1.855, 1.12)))]))
        part("windows", "glass_dark", rough([on_slope([(-0.83, 0.05), (0.83, 0.05), (0.81, 0.89), (-0.81, 0.89)], (-1.17, 1.135), (-0.42, 1.715), -0.01, 0.004), on_slope([(-0.79, 0.06), (0.79, 0.06), (0.77, 0.50), (-0.77, 0.50)], (1.02, 1.12), (0.925, 1.68), -0.01, 0.004, -1)]
             + [prism([(-0.945, 1.175), (0.855, 1.175), (0.79, 1.628), (-0.342, 1.628)], "x", k * 0.92, k * 0.934) for k in SIDES]))
        part("bumpers", "plastic_black", rough([prism([(-2.55, 0.36), (-2.645, 0.47), (-2.645, 0.635), (-2.58, 0.73), (-2.09, 0.73), (-2.09, 0.36)], "x", -0.945, 0.945), box(1.80, 0.20, 0.155, (0, 2.755, 0.495)), box(0.98, 0.03, 0.21, (0, -2.555, 0.85))] + [box(0.17, 1.92, 0.05, (0.895 * k, -0.025, 0.385)) for k in SIDES]
             + [prism(circle(0.50, (w, R + 0.012), 10, 0, 180), "x", k * 0.80, k * 0.945) for k in SIDES for w in (WF, WR)]), [box(0.20, 0.10, 0.15, (1.0 * k, -0.82, 1.24)) for k in SIDES], [tube([(0.70, 1.20, 1.13), (0.70, 1.20, 1.72), (-0.70, 1.20, 1.72), (-0.70, 1.20, 1.13)], 0.032, 5)], [box(1.40, 0.02, 0.02, (0, 1.20, 1.46))])
        part("stripe", "reflect_orange", rough([box(0.012, b - a, 0.10, (k * 0.929, (a + b) / 2, 0.75)) for k in SIDES for a, b in ((-1.10, 1.02), (2.06, 2.53))]))
        part("heads", "lamp_far", rough([box(0.36, 0.05, 0.16, (0.70 * k, -2.545, 0.87)) for k in SIDES]))
        part("tails", "lamp_tail", rough([box(0.16, 0.13, 0.32, (0.86 * k, 2.60, 0.925)) for k in SIDES]))
        part("load", "metal_aluminium", box(1.20, 0.46, 0.38, (0, 1.40, 0.95)))
        part("cones", "plastic_orange", [turned([(0.75, 0), (0.75, 0.13), (1.31, 0.03), (1.31, 0)], 7, "z", (x, 2.22, 0)) for x in (-0.42, -0.04, 0.34)])
        part("flag", "fabric_far", mesh([(0.735, 1.2, 2.20), (0.735, 1.2, 2.74), (0.35, 1.27, 2.17), (0.35, 1.27, 2.71), (0.02, 1.2, 2.13), (0.02, 1.2, 2.64), (0.735, 1.21, 2.20), (0.735, 1.21, 2.74), (0.35, 1.28, 2.17), (0.35, 1.28, 2.71), (0.02, 1.21, 2.13), (0.02, 1.21, 2.64)], [(0, 1, 3, 2), (2, 3, 5, 4), (6, 8, 9, 7), (8, 10, 11, 9), (0, 6, 7, 1), (4, 5, 11, 10), (0, 2, 8, 6), (2, 4, 10, 8), (1, 7, 9, 3), (3, 9, 11, 5)]), box(0.02, 0.02, 1.25, (0.735, 1.20, 2.13)))
        part("tyres", "rubber_tyre", [cyl(R, 0.25, "x", at, 16) for at in wheels])
        part("rims", "metal_rim", [cyl(0.215, 0.262, "x", at, 10) for at in wheels])
    else:
        part("body", "carpaint_white", rough([prism([(-2.60, 0.45), (-2.56, 0.98), (-1.17, 1.13), (2.70, 1.13), (2.70, 0.45)], "x", -W, W)]))
        part("cab", "glass_far", rough(prism([(-1.17, 1.13), (-0.45, 1.72), (0.92, 1.72), (1.02, 1.13)], "x", -W, W)))
        part("tyres", "rubber_tyre", [box(1.80, 0.70, 0.45, (0, w, 0.225)) for w in (WF, WR)])
    part("beacon", "lamp_beacon", box(1.20, 0.27, 0.10, (0, 0.20, 1.86)))
    save()

# --- Cab and nose, in one side profile
GLASS = ((-1.17, 1.135), (-0.42, 1.715))  # windscreen, bottom and top
BACK = ((1.02, 1.12), (0.925, 1.68))
hood = curve([(-2.525, 1.012), (-2.2, 1.068), (-1.7, 1.110), (-1.17, 1.135)], 5)
roof = curve([(-0.42, 1.715), (-0.15, 1.757), (0.25, 1.768), (0.65, 1.748), (0.90, 1.71)], 5)
side = [(-2.50, 0.46, 0.06), (-2.562, 0.72, 0.06), (-2.562, 0.955, 0.055), *hood[1:-1], (*hood[-1], 0.02), (*roof[0], 0.12), *roof[1:-1], (*roof[-1], 0.06), (*BACK[1], 0.06), (*BACK[0], 0.06), (1.02, 0.46, 0.06)]
nose = prism(fillet([(-W, -2.60, 0.17), (W, -2.60, 0.17), (W, 1.2), (-W, 1.2)], segs=8), "z", 0.4, 1.9)
shell = common(pillow(fillet(side, segs=5), "x", -W, W, 0.048, 5), nose)
cabin = prism([(-0.99, 0.60), (0.96, 0.60), (0.965, 1.10), (0.87, 1.655), (0.25, 1.725), (-0.38, 1.67), (-1.07, 1.13), (-1.07, 0.90)], "x", -0.865, 0.865)
front_door = [(-1.045, 0.565, 0.05), (-0.012, 0.565, 0.03), (-0.012, 1.672, 0.02), (-0.345, 1.672, 0.06), (-1.022, 1.145, 0.05), (-1.045, 1.0, 0.2)]
rear_door = [(0.012, 0.565, 0.03), (0.86, 0.565, 0.10), (0.935, 0.80, 0.2), (0.935, 1.12, 0.05), (0.845, 1.672, 0.05), (0.012, 1.672, 0.02)]
front_glass = [(-0.945, 1.175, 0.02), (-0.075, 1.175, 0.02), (-0.075, 1.628, 0.02), (-0.342, 1.628, 0.04)]
rear_glass = [(0.055, 1.175, 0.02), (0.862, 1.175, 0.04), (0.792, 1.628, 0.05), (0.055, 1.628, 0.02)]
gaps = [ring(offset(fillet(d), 0.003), 0.006, "x", k * 0.905, k * 1.0) for d in (front_door, rear_door) for k in SIDES]
bonnet = [(-0.795, -2.70), (0.795, -2.70), (0.795, -1.235, 0.04), (-0.795, -1.235, 0.04)]
gaps += [ring(fillet(bonnet), 0.006, "z", 0.985, 1.2), box(1.60, 0.10, 0.006, (0, -2.55, 0.985))]
screen = fillet([(-0.86, 0.035, 0.05), (0.86, 0.035, 0.05), (0.845, 0.905, 0.06), (-0.845, 0.905, 0.06)], segs=5)
window = fillet([(-0.80, 0.055, 0.05), (0.80, 0.055, 0.05), (0.78, 0.50, 0.06), (-0.78, 0.50, 0.06)], segs=4)
opening = [on_slope(screen, *GLASS, -0.12, 0.05), on_slope(window, *BACK, -0.12, 0.05, -1)] + [prism(fillet(g), "x", k * 0.80, k * 1.0) for g in (front_glass, rear_glass) for k in SIDES]
lamp_front = fillet([(0.525, 0.795, 0.03), (0.66, 0.762, 0.03), (1.0, 0.762), (1.0, 0.965), (0.525, 0.965, 0.02)])
lamp_side = fillet([(-2.75, 0.70), (-2.40, 0.70), (-2.265, 0.80, 0.06), (-2.150, 0.965, 0.02), (-2.75, 0.965)])
socket = common(prism(lamp_front, "y", -2.75, -2.1), prism(lamp_side, "x", 0.4, 1.0))
grille = fillet([(-0.415, 0.735, 0.04), (0.415, 0.735, 0.04), (0.495, 0.80, 0.04), (0.495, 0.960, 0.02), (-0.495, 0.960, 0.02), (-0.495, 0.80, 0.04)])
handles = [(y, 1.03) for y in (-0.16, 0.735)]
cups = [ball(1, (k * 0.955, y, z), 24, (0.045, 0.085, 0.032)) for y, z in handles for k in SIDES]
solid = shell
shell = cut(shell, cabin, *arches, *opening, *gaps, *cups, both(copy(socket)), prism(grille, "y", -2.75, -2.45), box(1.62, 0.055, 0.2, (0, -1.195, 1.17)))
part("cab", "carpaint_white", bend(lined(shell, offset([(-0.99, 0.60), (0.96, 0.60), (0.965, 1.10), (0.87, 1.655), (0.25, 1.725), (-0.38, 1.67), (-1.07, 1.13), (-1.07, 0.90)], 0.006), 0.87)), detail=2.2)

# --- Glass: flush, in black rims, and curved like the body
part("panes", "glass_clear", bend([on_slope(offset(screen, -0.028), *GLASS, -0.009, -0.004), on_slope(offset(window, -0.02), *BACK, -0.009, -0.004, -1)]
     + [prism(offset(fillet(g), -0.010), "x", k * 0.915, k * 0.920) for g in (front_glass, rear_glass) for k in SIDES]))
part("seals", "rubber_seal", bend([on_slope((offset(screen, 0.001), offset(screen, -0.045)), *GLASS, -0.020, -0.003), on_slope((offset(window, 0.001), offset(window, -0.035)), *BACK, -0.020, -0.003, -1)]
     + [ring(offset(fillet(g), 0.001), 0.016, "x", k * 0.907, k * 0.9265) for g in (front_glass, rear_glass) for k in SIDES]), detail=0.5)
# The black post between the two doors, as on most cars.
part("posts", "plastic_gloss", bend([prism(fillet([(a, 1.172), (b, 1.172), (b, 1.631), (a, 1.631)]), "x", k * 0.926, k * 0.9315) for a, b in ((-0.072, -0.018), (0.018, 0.052)) for k in SIDES]))
part("cowl", "plastic_black", bend([box(1.60, 0.052, 0.05, (0, -1.195, 1.085))] + [box(0.50, 0.007, 0.012, (0.45 * k, -1.21 + 0.012 * i, 1.113)) for k in SIDES for i in range(3)]), detail=0.5)
wiper = []
for x0, x1, x2 in ((0.42, 0.10, -0.28), (-0.22, -0.38, -0.66)):
    p = lambda x, s, h: bend.point(x, GLASS[0][0] + 0.791 * s - 0.612 * h, GLASS[0][1] + 0.612 * s + 0.791 * h)  # noqa: E731
    wiper += [cyl(0.014, 0.03, "z", bend.point(x0, -1.20, 1.115), 12), tube([bend.point(x0, -1.20, 1.128), p(x0, 0.02, 0.022), p(x1, 0.115, 0.014)], 0.006, 8), tube([p(x1 + (x2 - x1) * t + 0.27 * (1 - t), 0.075 + 0.085 * t, 0.004) for t in np.linspace(-0.15, 1, 8)], 0.0065, 6)]
part("wipers", "plastic_black", wiper, detail=0.5)

# --- Nose: grille, lamps with something inside, bumper
part("grille_box", "plastic_black", bend([prism(offset(grille, 0.001), "y", -2.475, -2.452)]), detail=0.4)
part("grille_rim", "chrome_rod", bend([ring(offset(grille, 0.004), 0.020, "y", -2.572, -2.535)]))
bars = [bevel(box(1.0, 0.030, 0.026, (0, -2.548, z)), (lambda p, d: True, 0.007), segs=2) for z in (0.785, 0.846, 0.907)]
mesh_ = [box(0.006, 0.020, 0.25, (0.039 * i, -2.526, 0.85)) for i in range(-12, 13)] + [box(1.0, 0.008, 0.006, (0, -2.518, 0.755 + 0.025 * i)) for i in range(9)]
inside = prism(offset(grille, -0.010), "y", -2.7, -2.3)
part("grille", "plastic_gloss", bend([common(b, inside) for b in bars]))
part("grille_mesh", "plastic_black", bend([common(b, inside) for b in mesh_]), detail=0.5)
lens = common(copy(solid), copy(socket))
lamps = ((0.605, 0.882, 0.052), (0.735, 0.880, 0.055))
hollow = cut(common(prism(offset(lamp_front, -0.007), "y", -2.8, -2.0), prism(offset(lamp_side, -0.007), "x", 0, 1.0)), box(1.72, 1, 1, (0, -1.95, 0.9)))
part("lamp_box", "plastic_gloss", bend(both(cut(lens, hollow))), detail=1.8)
part("lamp_back", "metal_aluminium", bend(both(cut(common(prism(offset(lamp_front, -0.007), "y", -2.480, -2.448), box(0.40, 1, 1, (0.68, -2.4, 0.9))), [cyl(q * 1.02, 0.2, "y", (x, -2.5, z), 28) for x, z, q in lamps]))), detail=0.5)
part("lamp_cover", "glass_lens", bend(both(common(cut(copy(lens), move(copy(lens), -0.0035, 0.0035, 0)), prism(offset(lamp_front, -0.003), "y", -2.8, -2.0), prism(offset(lamp_side, -0.003), "x", 0, 1.0)))))
part("reflectors", "chrome_mirror", bend([turned(dish(q, 0.078), 24, "y", (k * x, -2.525, z)) for x, z, q in lamps for k in SIDES], fine=False))
part("bulbs", "lamp_head", bend([ball(0.024, (k * x, -2.497, z), 16, (1, 0.9, 1)) for x, z, _ in lamps for k in SIDES] + both(box(0.30, 0.050, 0.012, (0.695, -2.497, 0.795), 0.003)), fine=False))
part("turn_f", "lamp_amber", bend(both(box(0.045, 0.16, 0.045, (0.884, -2.335, 0.905), 0.010))))

bumper_side = fillet([(-2.30, 0.355), (-2.55, 0.365, 0.05), (-2.645, 0.47, 0.05), (-2.645, 0.635, 0.03), (-2.59, 0.728, 0.02), (-2.10, 0.735), (-2.10, 0.355)], segs=4)
bumper = common(pillow(bumper_side, "x", -0.948, 0.948, 0.018, 3), prism(fillet([(-0.948, -2.66, 0.20), (0.948, -2.66, 0.20), (0.948, -2.0), (-0.948, -2.0)], segs=8), "z", 0.3, 0.8))
intake = fillet([(-0.40, 0.425, 0.02), (0.40, 0.425, 0.02), (0.46, 0.515, 0.02), (-0.46, 0.515, 0.02)])
fog = fillet([(0.585, 0.485, 0.02), (0.80, 0.47, 0.02), (0.82, 0.60, 0.03), (0.62, 0.60, 0.03)])
bumper = cut(bumper, *arches, prism(intake, "y", -2.7, -2.50), both(prism(fog, "y", -2.7, -2.585)), box(0.44, 0.04, 0.135, (0, -2.650, 0.605)), box(1.1, 0.7, 0.5, (0, -2.12, 0.50)))
part("bumper", "plastic_black", bend(bumper), detail=1.4)
part("intake", "plastic_gloss", bend([common(box(1.0, 0.015, 0.010, (0, -2.56, 0.437 + 0.022 * i)), prism(offset(intake, 0.004), "y", -2.8, -2.0)) for i in range(4)] + [prism(offset(intake, 0.004), "y", -2.512, -2.500)]), detail=0.5)
part("fogs", "lamp_white", bend(both(cyl(0.036, 0.012, "y", (0.70, -2.596, 0.537), 24, 0.004)), fine=False))
part("fog_rims", "chrome_rod", bend(both(pipe(0.045, 0.034, 0.022, "y", (0.70, -2.596, 0.537), 24)), fine=False))
skid = prism(fillet([(-2.35, 0.362), (-2.552, 0.372, 0.03), (-2.653, 0.470), (-2.658, 0.462), (-2.556, 0.356, 0.03), (-2.35, 0.346)]), "x", -0.40, 0.40)
part("skid", "metal_aluminium", bend(skid))
part("plate_f", "plastic_plate", box(0.40, 0.008, 0.125, (0, -2.634, 0.605), 0.003))
part("hooks", "metal_black", [tube([(k * 0.50 - 0.03, -2.45, 0.41), (k * 0.50 - 0.03, -2.60, 0.405), (k * 0.50 + 0.03, -2.60, 0.405), (k * 0.50 + 0.03, -2.45, 0.41)], 0.009, 10, 0.03) for k in SIDES], detail=0.5)

# --- Load bed: a box of its own, a finger behind the cab
bed = bevel(box(2 * W, 1.60, 0.67, (0, 1.860, 0.795)), (lambda p, d: abs(p.x) > 0.9 and p.y > 2.6 and abs(d.z) > 0.9, 0.05), (lambda p, d: p.z > 1.1, 0.022), segs=4)
tailgate = fillet([(-0.785, 0.585, 0.03), (0.785, 0.585, 0.03), (0.785, 1.20), (-0.785, 1.20)])
lamp_r = box(0.16, 0.13, 0.325, (0.875, 2.615, 0.925), 0.012)
tub = cut(copy(bed), box(1.62, 1.48, 0.30, (0, 1.86, 0.53)), bevel(box(1.50, 1.47, 0.8, (0, 1.855, 1.12)), (lambda p, d: abs(d.z) > 0.9 or p.z < 0.9, 0.03), segs=3), *arches, ring(tailgate, 0.007, "y", 2.64, 2.70), box(1.558, 0.06, 0.007, (0, 2.66, 0.588)), both(copy(lamp_r)),
          ring(fillet([(1.12, 0.93, 0.03), (1.26, 0.93, 0.03), (1.26, 1.06, 0.03), (1.12, 1.06, 0.03)]), 0.005, "x", -0.915, -1.0), box(0.30, 0.03, 0.085, (0, 2.665, 0.985), 0.01),
          prism(fillet([(-0.62, 0.68, 0.03), (0.62, 0.68, 0.03), (0.62, 0.88, 0.03), (-0.62, 0.88, 0.03)]), "y", 2.654, 2.70))
part("bed", "carpaint_white", bend(tub), detail=1.6)
part("bed_floor", "plastic_black", [cut(box(1.47, 1.44, 0.012, (0, 1.855, 0.728)), copy(arches[1]), copy(arches[3]))] + [box(0.075, 1.42, 0.014, (-0.49 + 0.14 * i, 1.855, 0.740), 0.005) for i in range(8)] + both(cut(prism(fillet([(1.10, 0.73), (2.00, 0.73), (2.00, 0.84, 0.06), (1.86, 0.94, 0.06), (1.24, 0.94, 0.06), (1.10, 0.84, 0.06)]), "x", 0.60, 0.735), copy(arches[3]))), detail=0.6)
part("bed_rail", "plastic_black", bend([box(0.115, 1.55, 0.020, (0.835 * k, 1.862, 1.134), 0.007) for k in SIDES] + [box(1.55, 0.085, 0.020, (0, 2.614, 1.134), 0.007), box(1.55, 0.05, 0.020, (0, 1.090, 1.134), 0.007)]))
part("gate_latch", "plastic_black", bend([box(0.285, 0.012, 0.075, (0, 2.656, 0.985), 0.006), box(0.16, 0.022, 0.028, (0, 2.656, 0.995), 0.008)]))
for name, look, low, high in (("tails", "lamp_tail", 0.768, 0.862), ("reverse", "lamp_white", 0.865, 0.915), ("turn_r", "lamp_amber", 0.918, 0.968), ("stops", "lamp_stop", 0.971, 1.082)):
    part(name, look, bend(both(common(box(0.154, 0.124, 0.319, (0.875, 2.615, 0.925), 0.012), box(0.3, 0.3, high - low, (0.9, 2.6, (low + high) / 2))))))
step = cut(bevel(box(1.80, 0.20, 0.155, (0, 2.755, 0.495)), (lambda p, d: p.y > 2.8 and abs(d.z) > 0.9, 0.055), (lambda p, d: p.y > 2.7, 0.018), segs=4), box(0.46, 0.06, 0.20, (0, 2.85, 0.475)), box(0.70, 0.13, 0.02, (0, 2.765, 0.572)))
part("bumper_r", "plastic_black", bend(step))
part("tread_r", "metal_aluminium", [box(0.68, 0.11, 0.006, (0, 2.765, 0.5655))] + [box(0.62, 0.006, 0.004, (0, 2.725 + 0.02 * i, 0.5700)) for i in range(5)])
part("plate_r", "plastic_plate", box(0.40, 0.008, 0.125, (0, 2.824, 0.478), 0.003))
part("hitch", "metal_zinc", [box(0.06, 0.26, 0.05, (0, 2.80, 0.398), 0.006), cyl(0.014, 0.06, "z", (0, 2.90, 0.43), 12), ball(0.027, (0, 2.90, 0.475), 16)])
part("chevron", "stripe_red_white", bend(prism(fillet([(-0.61, 0.69, 0.02), (0.61, 0.69, 0.02), (0.61, 0.87, 0.02), (-0.61, 0.87, 0.02)]), "y", 2.652, 2.656)))

# --- Sides: arches, steps, handles, mirrors, livery
lip = lambda w: circle(0.508, (w, R + 0.012), 34, -12, 192) + circle(0.456, (w, R + 0.012), 34, -12, 192)[::-1]  # noqa: E731
part("flares", "plastic_black", bend([bevel(prism(lip(w), "x", 0.885 * k, 0.958 * k), (lambda p, d: abs(p.x) > 0.95 and abs(d.x) < 0.5, 0.014), segs=3, above=40) for w in (WF, WR) for k in SIDES], fine=False))
part("liners", "plastic_black", [prism(circle(0.468, (w, R + 0.012), 24, 0, 180) + circle(0.458, (w, R + 0.012), 24, 0, 180)[::-1], "x", 0.62 * k, 0.885 * k) for w in (WF, WR) for k in SIDES] + [box(0.012, 0.93, 0.46, (0.622 * k, w, 0.62)) for w in (WF, WR) for k in SIDES], detail=0.4)
part("steps", "plastic_black", bend([bevel(box(0.17, 1.92, 0.05, (0.895 * k, -0.025, 0.385)), (lambda p, d: True, 0.018), segs=3) for k in SIDES]))
part("step_pads", "metal_aluminium", bend([box(0.10, 0.50, 0.006, (0.905 * k, y, 0.4125)) for k in SIDES for y in (-0.50, 0.45)]))
part("step_arms", "metal_black", [box(0.42, 0.05, 0.035, (0.62 * k, y, 0.385)) for k in SIDES for y in (-0.7, 0.0, 0.65)], detail=0.4)
part("handles", "plastic_black", bend([bevel(box(0.018, 0.205, 0.030, (k * 0.941, y + 0.01, z)), (lambda p, d: True, 0.008), segs=3) for y, z in handles for k in SIDES] + [box(0.03, 0.022, 0.022, (k * 0.925, y + 0.01 + 0.087 * j, z)) for y, z in handles for k in SIDES for j in SIDES], fine=False))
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
clear = [ring(offset(fillet(d), 0.008), 0.016, "x", k * 0.8, k * 1.0) for d in (front_door, rear_door) for k in SIDES] + [cyl(0.513, 0.42, "x", (0.86 * k, w, R + 0.012), 48) for k in SIDES for w in (WF, WR)] + [box(3, 0.034, 1, (0, 1.04, 0.8))]
band = lambda low, high, a=-1.10, b=2.53: [cut(box(0.004, b - a, high - low, (k * 0.9315, (a + b) / 2, (low + high) / 2)), clear) for k in SIDES]  # noqa: E731
part("stripe", "reflect_orange", bend(band(0.70, 0.80)))
part("stripe_thin", "reflect_orange", bend(band(0.672, 0.688)))
words = []
for k in SIDES:
    for text, tall, y, z in (("AIRPORT", 0.068, -0.52, 0.940), ("OPERATIONS", 0.044, -0.52, 0.862), ("07", 0.15, 2.27, 0.955)):
        words.append(move(rot(letters(text, tall, 0.002), z=90 * k), k * 0.9306, y, z))
part("words", "plastic_gloss", bend(words, fine=False), detail=0.4)

# --- Inside
part("trim", "plastic_dash", bend([prism([(-0.98, 0.62), (0.94, 0.62), (0.945, 1.10), (0.94, 1.155), (-1.02, 1.155)], "x", k * 0.835, k * 0.862) for k in SIDES] + [box(1.70, 1.92, 0.02, (0, -0.02, 0.612)), box(1.70, 0.02, 0.52, (0, 0.952, 0.86)), box(1.64, 0.86, 0.008, (0, 0.24, 1.700))], fine=False), detail=0.4)


def seat(x, y, wide):
    pad = bevel(box(wide, 0.50, 0.15, (0, 0, 0)), (lambda p, d: p.z > 0, 0.055), (lambda p, d: True, 0.02), segs=4)
    back = bevel(box(wide - 0.02, 0.13, 0.62, (0, 0, 0.29)), (lambda p, d: True, 0.05), segs=4)
    return [move(rot(pad, 4), x, y - 0.02, 0.845), move(rot(back, -14), x, y + 0.23, 0.83)]


def head_rest(x, y):
    return [move(rot(bevel(box(0.25, 0.085, 0.16), (lambda p, d: True, 0.035), segs=4), -10), x, y + 0.405, 1.50)]


part("seats", "fabric_seat", seat(0.36, -0.20, 0.50), seat(-0.36, -0.20, 0.50), [m for x in (0.40, -0.40) for m in seat(x, 0.60, 0.72)], head_rest(0.36, -0.20), head_rest(-0.36, -0.20), detail=0.6)
part("rest_pins", "metal_zinc", [cyl(0.007, 0.13, "z", (0.36 * k + 0.06 * j, 0.198, 1.43), 8) for k in SIDES for j in SIDES], detail=0.4)
part("seat_base", "metal_black", [box(0.36, 0.40, 0.16, (0.36 * k, -0.22, 0.70)) for k in SIDES] + [box(1.40, 0.36, 0.16, (0, 0.58, 0.70))], detail=0.3)
dash = prism(fillet([(-1.045, 0.80), (-0.68, 0.80), (-0.64, 0.95, 0.05), (-0.70, 1.13, 0.05), (-0.80, 1.165, 0.05), (-1.045, 1.150)]), "x", -0.83, 0.83)
part("dash", "plastic_dash", bend(union(dash, box(0.42, 0.20, 0.09, (0.36, -0.75, 1.165), 0.035, 4), box(0.26, 0.60, 0.36, (0, -0.50, 0.80), 0.04, 3)), fine=False), detail=0.6)
part("screens", "plastic_gloss", [box(0.24, 0.016, 0.14, (0, -0.655, 1.075), 0.006), box(0.34, 0.012, 0.055, (0.36, -0.648, 1.165), 0.004)])
wheel = [torus(0.185, 0.0155, segs=36, sides=10), cyl(0.055, 0.045, "z", (0, 0, -0.005), 20, 0.012), box(0.34, 0.036, 0.016, (0, 0, 0), 0.006), box(0.036, 0.18, 0.016, (0, -0.09, 0), 0.006)]
part("wheel", "plastic_black", [move(rot(m, 64), 0.36, -0.47, 1.09) for m in wheel], tube([(0.36, -0.68, 0.99), (0.36, -0.48, 1.085)], 0.024), detail=0.5)
part("mirror_in", "plastic_black", [box(0.24, 0.03, 0.065, (0, -0.395, 1.592), 0.012), cyl(0.008, 0.10, "z", (0, -0.400, 1.645), 8)], detail=0.3)

# --- Underneath
rails = [box(0.07, 4.85, 0.13, (0.42 * k, 0.12, 0.455)) for k in SIDES] + [box(0.80, 0.07, 0.08, (0, y, 0.45)) for y in (-2.2, -1.0, 0.1, 1.05, 2.1)]
part("frame", "metal_black", rails, [cyl(0.042, 1.53, "x", (0, WR, R), 16), ball(0.135, (0.08, WR, R), 18, (1, 1.0, 1)), cyl(0.035, 1.53, "x", (0, WF, R), 14), box(0.46, 0.55, 0.22, (0, -1.60, 0.42), 0.04), tube([(0, -0.75, 0.44), (0.05, WR - 0.10, 0.40)], 0.035)], [tube([(0.42 * k, WF + 0.16 * j, 0.41), (0.72 * k, WF + 0.03 * j, 0.32)], 0.022, 10) for k in SIDES for j in SIDES], [box(0.065, 1.20, 0.018, (0.55 * k, WR, 0.335 + 0.018 * i)) for k in SIDES for i in range(3)], [box(0.10, 0.06, 0.12, (0.50 * k, WR + 0.58 * j, 0.41)) for k in SIDES for j in SIDES], detail=0.4)
part("exhaust", "metal_rusty", [tube([(-0.24, -0.9, 0.36), (-0.26, 0.2, 0.34)], 0.027), cyl(0.085, 0.60, "y", (-0.26, 0.45, 0.35), 20, 0.02), tube([(-0.26, 0.72, 0.35), (-0.27, 1.10, 0.36), (-0.30, 1.35, 0.58), (-0.30, 1.75, 0.58), (-0.62, 2.05, 0.42), (-0.66, 2.72, 0.36)], 0.026, 12, 0.14)], detail=0.4)
part("flaps", "rubber_seal", [box(0.23, 0.010, 0.27, (0.79 * k, w + 0.475, 0.33)) for k in SIDES for w in (WF, WR)], detail=0.6)

# --- Bed: rack, toolbox, cones
bar = [(0.70, 1.20, 1.135), (0.70, 1.20, 1.62), (0.56, 1.20, 1.775), (-0.56, 1.20, 1.775), (-0.70, 1.20, 1.62), (-0.70, 1.20, 1.135)]
part("rack", "plastic_black", [tube(bar, 0.032, 14, 0.10)], [tube([(0.70 * k, 1.20, 1.56), (0.74 * k, 1.62, 1.16), (0.74 * k, 1.90, 1.145)], 0.026, 12, 0.08) for k in SIDES], [box(1.42, 0.022, 0.022, (0, 1.20, z)) for z in (1.22, 1.46)], [box(0.011, 0.011, 0.54, (-0.60 + 0.10 * i, 1.20, 1.485)) for i in range(13)], [box(0.10, 0.09, 0.014, (0.70 * k, 1.20, 1.150)) for k in SIDES], detail=0.6)
part("toolbox", "metal_aluminium", [bevel(box(1.17, 0.44, 0.36, (0, 1.40, 0.925)), (lambda p, d: True, 0.012), segs=2), bevel(box(1.21, 0.48, 0.045, (0, 1.40, 1.128)), (lambda p, d: True, 0.012), segs=2)])
part("latch", "metal_black", [box(0.06, 0.014, 0.09, (0.42 * k, 1.627, 1.075), 0.004) for k in SIDES])
where = [(-0.42, 2.22), (-0.04, 2.22), (0.34, 2.22)]
part("cones", "plastic_orange", [turned([(0.755, 0), (0.755, 0.135), (0.775, 0.128), (1.31, 0.030), (1.32, 0.024), (1.32, 0)], 28, "z", (x, y, 0)) for x, y in where])
part("cone_feet", "rubber_tyre", [bevel(box(0.34, 0.34, 0.032, (x, y, 0.7615)), (lambda p, d: abs(d.z) > 0.9, 0.05), (lambda p, d: True, 0.006), segs=2) for x, y in where], detail=0.6)
part("cone_tape", "reflect_white", [turned([(a, 0.128 - 0.1832 * (a - 0.775) - 0.004), (a, 0.128 - 0.1832 * (a - 0.775) + 0.0025), (b, 0.128 - 0.1832 * (b - 0.775) + 0.0025), (b, 0.128 - 0.1832 * (b - 0.775) - 0.004)], 20, "z", (x, y, 0)) for x, y in where for a, b in ((0.93, 1.03), (1.10, 1.19))], detail=0.6)

# --- Roof: light bar, aerials, flag
top = bend.point(0, 0.20, 1.768)[2]
oval = lambda w, d, z: [(x, 0.20 + y, z) for x, y in rect(2 * w, 2 * d, r=0.10, segs=6)]  # noqa: E731
part("bar_base", "plastic_black", [loft([oval(0.60, 0.130, top + 0.045), oval(0.615, 0.142, top + 0.055), oval(0.615, 0.142, top + 0.075)])], [box(0.05, 0.16, 0.075, (0.50 * k, 0.20, top + 0.012), 0.008) for k in SIDES], [box(0.012, 0.276, 0.062, (-0.45 + 0.15 * i, 0.20, top + 0.105)) for i in range(7) if i != 3], [box(0.16, 0.278, 0.064, (0, 0.20, top + 0.105), 0.01)])
dome_ = loft([oval(0.608, 0.136, top + 0.074), oval(0.608, 0.136, top + 0.110), oval(0.600, 0.128, top + 0.127), oval(0.582, 0.108, top + 0.134)])
part("bar_lens", "lamp_beacon", [common(copy(dome_), box(0.138, 0.4, 0.3, (-0.525 + 0.15 * i, 0.20, top + 0.1))) for i in range(8) if i not in (3, 4)] + [common(copy(dome_), box(0.064, 0.4, 0.3, (0.112 * k, 0.20, top + 0.1))) for k in SIDES])
x, y, z = bend.point(-0.45, 0.70, 1.744)
part("aerial", "plastic_black", [turned([(-0.006, 0), (-0.006, 0.026), (0.012, 0.020), (0.030, 0.008), (0.030, 0)], 16, "z", (x, y, z)), tube([(x, y, z + 0.02), (x, y + 0.06, z + 0.30), (x, y + 0.20, z + 0.70)], 0.004, 6)], detail=0.4)
x, y, z = bend.point(0.0, 0.66, 1.748)
part("fin", "plastic_gloss", loft([[(u * a, y + v * b + c, z + h) for u, v in circle(1, segs=16)] for a, b, c, h in ((0.032, 0.085, 0, -0.008), (0.022, 0.065, 0.015, 0.018), (0.010, 0.035, 0.035, 0.045), (0.004, 0.018, 0.048, 0.055))]))
part("pole", "metal_zinc", [cyl(0.011, 1.25, "z", (0.735, 1.20, 2.13), 12), ball(0.018, (0.735, 1.20, 2.76), 12), box(0.06, 0.05, 0.03, (0.718, 1.20, 1.545), 0.006), box(0.06, 0.05, 0.03, (0.718, 1.20, 1.60), 0.006)])
wave = lambda u, v: (0.735 - 0.72 * u * (1 - 0.06 * v), 1.20 + 0.075 * u ** 0.8 * math.sin(6.4 * u + 1.2 * v) + 0.05 * u * v, 2.20 + 0.54 * v - 0.07 * u * u)  # noqa: E731
cells = {0: [], 1: []}
for i in range(4):
    for j in range(3):
        n = 5
        up = [[wave((i + a / n) / 4, (j + b / 2) / 3) for a in range(n + 1)] for b in range(3)]
        spots = [(x, y + d, z) for d in (-0.0015, 0.0015) for row in up for x, y, z in row]
        at = lambda d, b, a: d * 3 * (n + 1) + b * (n + 1) + a  # noqa: E731
        faces = [[at(d, b, a), at(d, b, a + 1), at(d, b + 1, a + 1), at(d, b + 1, a)] for d in (0, 1) for b in range(2) for a in range(n)]
        rim = [(0, a) for a in range(n)] + [(b, n) for b in range(2)] + [(2, a) for a in range(n, 0, -1)] + [(b, 0) for b in range(2, 0, -1)]
        faces += [[at(0, *p), at(0, *q), at(1, *q), at(1, *p)] for p, q in zip(rim, rim[1:] + rim[:1])]
        cells[(i + j) % 2].append(mesh(spots, faces))
FINISHES["fabric_orange"], FINISHES["fabric_white"] = dict(color=(0.98, 0.36, 0.04), rough=0.8), dict(color=(0.90, 0.90, 0.88), rough=0.85)
part("flag_o", "fabric_orange", cells[0], sharp=60)
part("flag_w", "fabric_white", cells[1], sharp=60)

# --- Wheels: all-terrain tyres on six-spoke alloy rims, with the brake disc behind
half = [(0.0, 0.3765), (0.078, 0.3735), (0.100, 0.366), (0.116, 0.350), (0.125, 0.325), (0.1275, 0.298), (0.1250, 0.290), (0.1245, 0.262), (0.112, 0.236), (0.100, 0.221)]
tyre = turned([(-x, r) for x, r in half[:0:-1]] + half, 40)
blocks = []
for i in range(22):
    for k in SIDES:
        a = 360 * (i + (0.5 if k > 0 else 0)) / 22
        skew = 0.010 * k
        inner = loft([[(k * 0.033 + u * 0.036 * s, v * 0.038 * s + u * skew, r) for u, v in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for r, s in ((0.370, 1.0), (0.3845, 0.95))])
        shoulder = loft([[(k * (x0 if u < 0 else x1), v * 0.036 * s, r0 if u < 0 else r1) for u, v in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for x0, x1, r0, r1, s in ((0.080, 0.112, 0.366, 0.335, 1.0), (0.081, 0.122, 0.3825, 0.345, 0.94))])
        blocks += [rot(m, x=a + d) for m, d in ((inner, 0), (shoulder, 6))]
blocks = [outwards(m) for m in blocks]
face = turned([(0.030, 0), (0.046, 0.0), (0.050, 0.030), (0.046, 0.058), (0.048, 0.085), (0.066, 0.150), (0.088, 0.200), (0.092, 0.2125), (0.060, 0.2125), (0.030, 0.150), (0.022, 0.085), (0.022, 0)], 36)
holes = [prism(fillet([(r * cos(a + d), r * sin(a + d)) for r, d in ((0.090, -10), (0.195, -19.5), (0.202, 0), (0.195, 19.5), (0.090, 10))], 0.012, 2), "x", -0.05, 0.2) for a in range(0, 360, 60)]
nuts = [cyl(0.017, 0.05, "x", (0.062, 0.0635 * cos(a), 0.0635 * sin(a)), 10) for a in range(30, 390, 60)]
face = cut(face, holes, nuts)
barrel = turned([(-0.105, 0.2235), (0.099, 0.2235), (0.107, 0.233), (0.107, 0.2125), (0.02, 0.196), (-0.105, 0.210)], 36)
spots = [Matrix.Translation((k * 0.795, w, R)) @ Matrix.Rotation(0 if k > 0 else math.pi, 4, "Z") for k in SIDES for w in (WF, WR)]
part("tyre", "rubber_tyre", tyre, at=spots, sharp=40)
part("tread", "rubber_tyre", blocks, at=spots, detail=0.6)
part("rim", "metal_rim", face, barrel, at=spots)
part("cap", "plastic_gloss", cyl(0.031, 0.012, "x", (0.053, 0, 0), 24, 0.004), at=spots)
part("nut", "chrome_rod", [cyl(0.0105, 0.034, "x", (0.050, 0.0635 * cos(a), 0.0635 * sin(a)), 6) for a in range(30, 390, 60)], at=spots)
part("disc", "metal_disc", cyl(0.158, 0.022, "x", (-0.030, 0, 0), 36), cyl(0.080, 0.075, "x", (-0.012, 0, 0), 28), at=spots, detail=0.5)
part("caliper", "metal_black", prism(fillet(circle(0.178, segs=10, start=60, end=120) + circle(0.115, segs=10, start=60, end=120)[::-1]), "x", -0.065, 0.004), at=spots, detail=0.5)
save()
