# texture: 4096
# Airport maintenance van: long panel van with a high roof, amber lights, a roof rack with a ladder, checked sides and a chevron back. Metres, Z up, it drives to -Y.
# joined: bar_* bar_*, beacon* *, strobe* *, led_* *, bar_a* *, bar_b* *, tread tyre, liners body, lamp_cover lamp_box, lamp_back lamp_box, frame frame, wheel wheel, cowl wipers, mirrors mirrors, hinges body, disc disc, frame disc, rack rack, bumper body, bumper_r body, words body, checks_white body, checks_orange body, strips body, flares body, frame body, handles body, wheel dash, latch latch, words_r body, chevron body, wheel *, gauges* *, dials* *, needles* *, pedals *, gear* *, radio* *, door_rest *, seats seats, belts *, buckles *, glove *
from cab import *

W, WF, WR, R = 1.0, -1.86, 1.72, 0.352   # half width of the straight drawing, axles, wheel
BACK = 2.76


def how(x, y, z):
    a = np.abs(x) / W
    k = table(z, (0.34, 0.945), (0.45, 0.968), (0.62, 0.992), (0.85, 1.0), (1.05, 0.998), (1.12, 0.990), (1.20, 0.994), (1.35, 0.992), (1.80, 0.965), (2.20, 0.925), (2.55, 0.868))
    k = k * (1 - 0.075 * smooth(y, -1.6, -2.75) - 0.012 * smooth(y, 2.0, 2.76))
    swell = sum(0.016 * np.exp(-((np.hypot(y - w, z - R) - 0.49) / 0.09) ** 2) for w in (WF, WR)) * smooth(a, 0.85, 0.97) * smooth(z, 1.0, 0.85)
    bow = 0.23 * a ** 2.5 * smooth(y, -2.05, -2.76) + 0.12 * a ** 2.2 * smooth(z, 1.12, 1.34) * smooth(y, -0.75, -1.35) - 0.03 * a ** 2 * smooth(y, 2.55, 2.76)
    crown = 0.055 * a ** 2.2 * smooth(z, 1.95, 2.5) + 0.075 * a ** 2.2 * smooth(y, -1.9, -2.15) * smooth(z, 0.95, 1.15)
    return x * k + np.sign(x) * swell, y + bow, z - crown


bend = Bend(how, x=[0] + [k * v for k in SIDES for v in (0.25, 0.48, 0.66, 0.80, 0.90)], y=steps(-2.76, -1.95, 0.11) + steps(-1.8, -0.7, 0.2) + steps(-0.4, 2.70, 0.26) + [w + d for w in (WF, WR) for d in (-0.445, 0, 0.445)], z=(0.50, 0.70, 0.90, 1.06, 1.12, 1.19, 1.35, 1.60, 1.85, 2.10, 2.30, 2.42))
arches = [cyl(0.445, 0.44, "x", (0.86 * k, w, R + 0.010), 44) for k in SIDES for w in (WF, WR)]
GLASS = ((-2.045, 1.350), (-1.285, 2.175))
hood = curve([(-2.70, 1.035), (-2.48, 1.150), (-2.25, 1.255), (-2.045, 1.345)], 4)
roof = curve([(-1.285, 2.175), (-1.02, 2.365), (-0.70, 2.460), (-0.2, 2.500), (1.2, 2.515), (2.55, 2.485)], 4)
side = [(-2.60, 0.44, 0.08), (-2.735, 0.64, 0.10), (-2.745, 0.98, 0.07), *hood[1:-1], (*hood[-1], 0.02), (*roof[0], 0.1), *roof[1:-1], (2.62, 2.480, 0.09), (BACK, 0.45, 0.07)]
wheels = [(k * 0.83, w, R) for k in SIDES for w in (WF, WR)]

if LOD:
    near = LOD == 2
    rough_ = Bend(how, x=[0, -0.6, 0.6, -0.9, 0.9] if near else [], y=[-2.5, -2.05, -1.3] if near else [], z=[0.8, 1.35, 2.1, 2.4] if near else [1.35])
    outline = [(-2.60, 0.44), (-2.74, 0.66), (-2.745, 1.0), (-2.045, 1.35), (-1.285, 2.175), (-0.70, 2.46), (0.4, 2.515), (2.62, 2.48), (BACK, 0.46)]
    if near:
        body = bevel(prism(outline, "x", -W, W), (lambda p, d: abs(p.x) > 0.99 and p.z > 1.0 and abs(d.x) < 0.2, 0.07), (lambda p, d: p.y < -2.6 and abs(d.z) > 0.8, 0.14), segs=2)
        part("body", "carpaint_white", rough_(cut(body, *[cyl(0.445, 0.44, "x", (0.86 * k, w, R + 0.01), 14) for k in SIDES for w in (WF, WR)])))
        part("windows", "glass_dark", rough_([on_slope([(-0.90, 0.05), (0.90, 0.05), (0.88, 1.06), (-0.88, 1.06)], *GLASS, -0.02, 0.006)] + [prism([(-1.70, 1.40), (-0.60, 1.38), (-0.60, 2.04), (-1.10, 2.04)], "x", k * 0.985, k * 1.004) for k in SIDES] + [box(0.62, 0.02, 0.62, (0.435 * k, BACK - 0.055, 1.74)) for k in SIDES]))
        part("black", "plastic_black", rough_([prism([(-2.60, 0.33), (-2.785, 0.45), (-2.785, 0.74), (-2.40, 0.74), (-2.40, 0.33)], "x", -1.0, 1.0), box(1.9, 0.14, 0.22, (0, 2.80, 0.50)), box(0.92, 0.03, 0.20, (0, -2.745, 0.93))] + [box(0.015, 3.0, 0.14, (k * 1.006, -0.02, 0.62)) for k in SIDES]), [box(0.20, 0.12, 0.34, (1.14 * k, -1.50, 1.52)) for k in SIDES], [box(1.62, 0.05, 0.05, (0, y, 2.60)) for y in (-0.1, 0.8, 1.7, 2.4)])
        part("stripe", "reflect_orange", rough_([box(0.010, 3.95, 0.20, (k * 1.004, 0.72, 0.97)) for k in SIDES]))
        part("rear", "stripe_red_white", rough_([box(1.7, 0.012, 0.62, (0, BACK + 0.006, 0.95))]))
        part("heads", "lamp_far", rough_([box(0.32, 0.06, 0.26, (0.78 * k, -2.70, 0.93)) for k in SIDES]))
        part("tails", "lamp_tail", rough_([box(0.13, 0.05, 0.62, (0.92 * k, BACK - 0.01, 1.35)) for k in SIDES]))
        part("tyres", "rubber_tyre", [cyl(R, 0.24, "x", p, 16) for p in wheels])
        part("rims", "metal_rim", [cyl(0.21, 0.25, "x", p, 10) for p in wheels])
        part("ladder", "metal_aluminium", [box(0.05, 2.9, 0.07, (x, 1.05, 2.68)) for x in (-0.62, -0.26)], [box(0.36, 0.03, 0.03, (-0.44, -0.2 + 0.42 * i, 2.68)) for i in range(7)])
    else:
        part("body", "carpaint_white", rough_(prism([(-2.70, 0.45), (-2.72, 1.05), (-2.045, 1.35), (-1.0, 2.40), (2.65, 2.45), (2.75, 0.45)], "x", -W, W)))
        part("glass", "glass_far", rough_(on_slope([(-0.85, 0.05), (0.85, 0.05), (0.85, 1.05), (-0.85, 1.05)], *GLASS, -0.02, 0.01)))
        part("tyres", "rubber_tyre", [box(1.9, 0.68, 0.45, (0, w, 0.225)) for w in (WF, WR)])
    part("beacon", "lamp_beacon", box(1.15, 0.26, 0.10, (0, -0.55, 2.60)))
    save()

# --- Body in one sheet: doors, bonnet and panels are real gaps and folds in it
nose = prism(fillet([(-W, -2.80, 0.16), (W, -2.80, 0.16), (W, 3.0), (-W, 3.0)], segs=8), "z", 0.3, 2.7)
shell = common(pillow(fillet(side, segs=5), "x", -W, W, 0.055, 5), nose)
solid = copy(shell)
room = [(-1.90, 0.62), (-0.52, 0.62), (-0.52, 2.38), (-0.80, 2.37), (-1.20, 2.12), (-1.93, 1.33), (-1.93, 1.05)]
cabin = prism(room, "x", -W + 0.065, W - 0.065)
front_door = fillet([(-1.335, 0.535, 0.05), (-0.545, 0.535, 0.03), (-0.545, 2.135, 0.05), (-1.095, 2.135, 0.06), (-1.485, 1.715, 0.03), (-1.485, 0.93, 0.12), (-1.375, 0.72, 0.10)], segs=4)
door_glass = fillet([(-1.440, 1.385, 0.03), (-0.605, 1.365, 0.03), (-0.605, 2.065, 0.05), (-1.075, 2.065, 0.05), (-1.440, 1.672, 0.03)], segs=4)
quarter = fillet([(-1.800, 1.405, 0.02), (-1.520, 1.392, 0.02), (-1.520, 1.660, 0.03)], segs=3)
slide = fillet([(-0.500, 0.535, 0.03), (0.86, 0.535, 0.03), (0.86, 2.165, 0.06), (-0.500, 2.165, 0.05)], segs=4)
panels = [fillet([(-0.385, 1.345, 0.05), (0.755, 1.345, 0.05), (0.755, 2.055, 0.06), (-0.385, 2.055, 0.06)], segs=4), fillet([(1.00, 1.345, 0.05), (2.48, 1.345, 0.05), (2.44, 2.055, 0.06), (1.00, 2.055, 0.06)], segs=4)]
screen = fillet([(-0.930, 0.030, 0.05), (0.930, 0.030, 0.05), (0.905, 1.070, 0.07), (-0.905, 1.070, 0.07)], segs=5)
gaps = [ring(offset(front_door, 0.003), 0.0065, "x", k * 0.965, k * 1.05) for k in SIDES] + [ring(offset(slide, 0.003), 0.0065, "x", -1.05, -0.965)]
bonnet = fillet([(-0.80, -3.0), (0.80, -3.0), (0.86, -2.085, 0.05), (-0.86, -2.085, 0.05)])
gaps += [ring(bonnet, 0.006, "z", 1.06, 1.45), box(1.62, 0.10, 0.006, (0, -2.72, 1.035))]
dents = [cut(prism(p, "x", k * 0.991, k * 1.05), prism(offset(p, -0.030), "x", k * 0.990, k * 0.9985)) for p in panels for k in SIDES]
rear_door = lambda k: fillet([(0.006 * k, 0.560, 0.004), (0.840 * k, 0.560, 0.03), (0.835 * k, 2.330, 0.07), (0.006 * k, 2.330, 0.004)], segs=4)  # noqa: E731
gaps += [ring(offset(rear_door(k), 0.003), 0.0065, "y", 2.60, 2.90) for k in SIDES]
rear_glass = [fillet([(0.110 * k, 1.42, 0.05), (0.745 * k, 1.42, 0.05), (0.740 * k, 2.06, 0.06), (0.110 * k, 2.06, 0.05)], segs=4) for k in SIDES]
lamp_front = fillet([(0.535, 0.845, 0.04), (0.70, 0.800, 0.04), (1.1, 0.800), (1.1, 1.12), (0.80, 1.085, 0.05), (0.565, 0.985, 0.04)], segs=4)
lamp_side = fillet([(-3.0, 0.70), (-2.52, 0.78, 0.04), (-2.27, 1.075, 0.02), (-2.36, 1.15), (-3.0, 1.15)], segs=3)
socket = common(prism(lamp_front, "y", -3.0, -2.2), prism(lamp_side, "x", 0.4, 1.1))
grille = fillet([(-0.46, 0.845, 0.03), (0.46, 0.845, 0.03), (0.49, 0.985, 0.03), (-0.49, 0.985, 0.03)])
tails = box(0.150, 0.080, 0.68, (0.945, 2.735, 1.345), 0.012)
handles = [(-0.63, 1.10)]
cups = [ball(1, (k * 1.022, y, z), 20, (0.045, 0.085, 0.032)) for y, z in handles for k in SIDES] + [ball(1, (-1.022, 0.74, 1.10), 20, (0.045, 0.085, 0.032))]
shell = cut(shell, cabin, *arches, on_slope(screen, *GLASS, -0.12, 0.05), [prism(o, "x", k * 0.86, k * 1.05) for o in (door_glass, quarter) for k in SIDES], *gaps, *dents, *cups, both(copy(socket)), prism(grille, "y", -3.0, -2.62), both(copy(tails)),
            [prism(g, "y", 2.665, 2.9) for g in rear_glass], box(0.03, 1.42, 0.034, (-1.0, 1.68, 1.215)), box(1.72, 0.09, 0.2, (0, -2.075, 1.385)), box(0.44, 0.03, 0.14, (-0.42, 2.7156, 1.10), 0.01), box(1.86, 0.10, 0.20, (0, 2.79, 0.46)), box(1.92, 0.5, 0.40, (0, -2.72, 0.52)))
part("body", "carpaint_white", bend(lined(shell, offset(room, 0.006), W - 0.05)), detail=1.9)
part("panes", "glass_clear", bend([on_slope(offset(screen, -0.028), *GLASS, -0.009, -0.004)] + [prism(offset(o, -0.010), "x", k * 0.982, k * 0.987) for o in (door_glass, quarter) for k in SIDES]), wipe=[(*bend.point(x, *GLASS[0]), 0.74) for x in (0.60, -0.16)])
part("panes_r", "plastic_gloss", bend([prism(offset(g, -0.008), "y", 2.670, 2.694) for g in rear_glass]))
part("seals", "rubber_seal", bend([on_slope((offset(screen, 0.001), offset(screen, -0.050)), *GLASS, -0.020, -0.003)] + [ring(offset(o, 0.001), 0.016, "x", k * 0.974, k * 0.992) for o in (door_glass, quarter) for k in SIDES] + [ring(offset(g, 0.001), 0.018, "y", 2.666, 2.708) for g in rear_glass]), detail=0.5)
part("cowl", "plastic_black", bend([box(1.70, 0.085, 0.05, (0, -2.077, 1.300))] + [box(0.50, 0.007, 0.012, (0.45 * k, -2.10 + 0.012 * i, 1.328)) for k in SIDES for i in range(3)]), detail=0.5)
slope_ = Vector((GLASS[1][0] - GLASS[0][0], GLASS[1][1] - GLASS[0][1])).normalized()
wiper = []
for a, b, c in ((0.60, 0.26, -0.18), (-0.16, -0.40, -0.76)):
    p = lambda x, s, h: bend.point(x, GLASS[0][0] + slope_.x * s - slope_.y * h, GLASS[0][1] + slope_.y * s + slope_.x * h)  # noqa: E731
    q = bend.point(a, -2.075, 1.325)
    wiper += [cyl(0.015, 0.035, "z", q, 12), tube([(q[0], q[1], q[2] + 0.014), p(a, 0.05, 0.030), p(b, 0.14, 0.016)], 0.007, 8), tube([p(b + (c - b) * t + 0.30 * (1 - t), 0.085 + 0.10 * t, 0.004) for t in np.linspace(-0.15, 1, 8)], 0.007, 6)]
part("wipers", "plastic_black", wiper, detail=0.5)

# --- Nose
part("grille_box", "plastic_black", bend([prism(offset(grille, 0.001), "y", -2.645, -2.618)]), detail=0.4)
inside = prism(offset(grille, -0.006), "y", -2.9, -2.4)
part("grille", "plastic_gloss", bend([common(bevel(box(1.0, 0.040, 0.026, (0, -2.700, z)), (lambda p, d: True, 0.008), segs=2), inside) for z in (0.880, 0.950)]))
part("grille_mesh", "plastic_black", bend([common(m, inside) for m in [box(0.006, 0.02, 0.25, (0.040 * i, -2.666, 0.92)) for i in range(-12, 13)] + [box(1.0, 0.010, 0.006, (0, -2.660, 0.855 + 0.025 * i)) for i in range(6)]]), detail=0.5)
part("grille_rim", "metal_aluminium", bend(ring(offset(grille, 0.003), 0.014, "y", -2.757, -2.710)))
lens = common(copy(solid), copy(socket))
lamps = ((0.655, 0.905, 0.056), (0.800, 0.930, 0.064))
hollow = cut(common(prism(offset(lamp_front, -0.008), "y", -3.0, -2.1), prism(offset(lamp_side, -0.008), "x", 0, 1.1)), box(1.86, 1, 1, (0, -2.13, 0.95)))
part("lamp_box", "plastic_gloss", bend(both(cut(lens, hollow))), detail=1.8)
part("lamp_back", "plastic_gloss", bend(both(cut(common(prism(offset(lamp_front, -0.008), "y", -2.660, -2.628), box(0.33, 1, 1, (0.725, -2.6, 0.95))), [cyl(q * 1.02, 0.2, "y", (x, -2.65, z), 26) for x, z, q in lamps]))), detail=0.5)
part("lamp_cover", "glass_lens", bend(both(common(cut(copy(lens), move(copy(lens), -0.004, 0.004, 0)), prism(offset(lamp_front, -0.004), "y", -3.0, -2.1), prism(offset(lamp_side, -0.004), "x", 0, 1.1)))))
part("reflectors", "chrome_mirror", bend([turned(dish(q, 0.080), 24, "y", (k * x, -2.700, z)) for x, z, q in lamps for k in SIDES], fine=False))
part("bulbs", "lamp_head", bend([ball(0.026, (k * x, -2.672, z), 16, (1, 0.9, 1)) for x, z, _ in lamps for k in SIDES], fine=False))
part("turn_f", "lamp_amber", bend(both(box(0.040, 0.10, 0.07, (0.925, -2.470, 0.985), 0.010))))
bumper_side = fillet([(-2.38, 0.335), (-2.62, 0.345, 0.05), (-2.775, 0.44, 0.06), (-2.790, 0.665, 0.04), (-2.735, 0.752, 0.03), (-2.32, 0.752), (-2.32, 0.60), (-2.38, 0.50)], segs=4)
bumper = common(pillow(bumper_side, "x", -1.008, 1.008, 0.018, 3), prism(fillet([(-1.008, -2.83, 0.18), (1.008, -2.83, 0.18), (1.008, -2.0), (-1.008, -2.0)], segs=8), "z", 0.3, 0.9))
intake = fillet([(-0.52, 0.425, 0.03), (0.52, 0.425, 0.03), (0.58, 0.545, 0.03), (-0.58, 0.545, 0.03)])
fog = rect(0.22, 0.10, (0.775, 0.51), 0.03)
bumper = cut(bumper, *arches, prism(intake, "y", -3.0, -2.66), both(prism(fog, "y", -3.0, -2.745)), box(0.46, 0.06, 0.135, (0, -2.800, 0.640)), box(1.60, 0.62, 0.7, (0, -2.31, 0.50)))
part("bumper", "plastic_black", bend(bumper), detail=1.4)
part("intake", "plastic_gloss", bend([common(box(1.3, 0.016, 0.010, (0, -2.720, 0.437 + 0.024 * i)), prism(offset(intake, 0.004), "y", -3.0, -2.4)) for i in range(5)] + [prism(offset(intake, 0.004), "y", -2.668, -2.652)]), detail=0.5)
part("fogs", "lamp_white", bend(both(cyl(0.038, 0.012, "y", (0.775, -2.752, 0.51), 24, 0.004)), fine=False))
part("fog_rims", "chrome_rod", bend(both(pipe(0.048, 0.036, 0.020, "y", (0.775, -2.752, 0.51), 24)), fine=False))
part("plate_f", "plastic_plate", box(0.42, 0.010, 0.125, (0, -2.766, 0.640), 0.003))

# --- Back: doors that swing, tall lamps, step, chevrons
for name, look, low, high in (("tails", "lamp_tail", 1.010, 1.235), ("reverse", "lamp_white", 1.239, 1.330), ("turn_r", "lamp_amber", 1.334, 1.445), ("stops", "lamp_stop", 1.449, 1.680)):
    part(name, look, bend(both(common(box(0.143, 0.082, 0.672, (0.943, 2.7325, 1.345), 0.012), box(0.3, 0.3, high - low, (0.95, 2.7, (low + high) / 2))))))
at_back = lambda z: BACK - (z - 0.46) * 0.0693  # noqa: E731
part("hinges", "carpaint_white", bend([box(0.10, 0.030, 0.055, (0.835 * k, at_back(z) - 0.006, z), 0.010) for k in SIDES for z in (0.72, 1.90, 2.22)]))
part("latch", "plastic_black", bend([box(0.40, 0.012, 0.105, (-0.42, 2.7045, 1.10), 0.005), box(0.17, 0.022, 0.034, (-0.42, 2.712, 1.115), 0.008)]))
chev, lean_ = [], Matrix(((1, 0, 0, 0), (0, 1, -0.0693, at_back(0)), (0, 0, 1, 0), (0, 0, 0, 1)))  # what stands upright, on the leaning doors
for k in SIDES:
    lower = fillet([(0.045 * k, 0.60, 0.01), (0.800 * k, 0.60, 0.02), (0.800 * k, 1.34, 0.02), (0.045 * k, 1.34, 0.01)])
    m = prism(lower, "y", 0.0008, 0.0045)
    if k < 0:
        m = cut(m, box(0.47, 0.1, 0.17, (-0.42, 0, 1.10)))
    m.transform(lean_)
    chev.append(m)
part("chevron", "stripe_red_white", bend(chev), detail=1.2)
step = cut(bevel(box(1.94, 0.17, 0.20, (0, 2.800, 0.455)), (lambda p, d: p.y > 2.85 and abs(d.z) > 0.9, 0.05), (lambda p, d: p.y > 2.8, 0.018), segs=4), box(0.90, 0.13, 0.02, (0, 2.805, 0.553)), box(0.46, 0.06, 0.15, (0, 2.895, 0.455)))
part("bumper_r", "plastic_black", bend(step))
part("tread_r", "metal_aluminium", [box(0.88, 0.11, 0.006, (0, 2.805, 0.5455))] + [box(0.82, 0.006, 0.004, (0, 2.765 + 0.02 * i, 0.5500)) for i in range(5)])
part("plate_r", "plastic_plate", box(0.42, 0.008, 0.125, (0, 2.868, 0.455), 0.003))
part("hitch", "metal_zinc", [box(0.06, 0.30, 0.05, (0, 2.82, 0.330), 0.006), cyl(0.014, 0.08, "z", (0, 2.935, 0.37), 12), ball(0.027, (0, 2.935, 0.425), 16)])

# --- Sides: rubbing strips, rail of the sliding door, handles, mirrors, checks
clear = [ring(offset(o, 0.009), 0.018, "x", k * 0.8, k * 1.2) for o in (front_door, slide) for k in SIDES] + [cyl(0.500, 0.6, "x", (1.0 * k, w, R + 0.010), 44) for k in SIDES for w in (WF, WR)]
part("strips", "plastic_black", bend([cut(bevel(box(0.022, b - a, 0.115, (k * 1.004, (a + b) / 2, 0.665)), (lambda p, d: abs(p.x) > 1.01, 0.010), segs=2), clear) for a, b in ((-1.45, 1.40), (2.05, 2.62)) for k in SIDES]), detail=0.8)
lip = lambda w: circle(0.492, (w, R + 0.010), 32, -10, 190) + circle(0.438, (w, R + 0.010), 32, -10, 190)[::-1]  # noqa: E731
part("flares", "plastic_black", bend([bevel(prism(lip(w), "x", 0.955 * k, 1.018 * k), (lambda p, d: abs(p.x) > 1.01 and abs(d.x) < 0.5, 0.012), segs=2, above=40) for w in (WF, WR) for k in SIDES], fine=False))
part("liners", "plastic_black", [prism(circle(0.452, (w, R + 0.010), 22, 0, 180) + circle(0.442, (w, R + 0.010), 22, 0, 180)[::-1], "x", 0.645 * k, 0.950 * k) for w in (WF, WR) for k in SIDES] + [box(0.012, 0.89, 0.46, (0.647 * k, w, 0.59)) for w in (WF, WR) for k in SIDES], detail=0.4)
part("rail", "metal_black", bend(box(0.010, 1.41, 0.012, (-0.988, 1.68, 1.215))))
part("handles", "plastic_black", bend([bevel(box(0.018, 0.205, 0.030, (k * 1.008, y, z)), (lambda p, d: True, 0.008), segs=2) for k, y, z in ((1, -0.63, 1.10), (-1, -0.63, 1.10), (-1, 0.74, 1.10))] + [box(0.03, 0.022, 0.022, (k * 0.992, y + 0.087 * j, z)) for k, y, z in ((1, -0.63, 1.10), (-1, -0.63, 1.10), (-1, 0.74, 1.10)) for j in SIDES], fine=False))
heads, glasses, arms, blink = [], [], [], []
for k in SIDES:
    x, y, z = bend.point(k * W, -1.53, 1.36)
    for h, tall in ((0.24, 0.27), (0.045, 0.115)):
        a, b = mirror_head(x + k * 0.175, y - 0.02, z + h, 0.205, tall)
        heads.append(a)
        glasses.append(b)
    arms += [tube([(x - k * 0.03, y - 0.03, z + 0.0), (x + k * 0.06, y - 0.045, z + 0.01), (x + k * 0.13, y - 0.045, z + 0.08)], 0.028, 14, flat=0.8), box(0.09, 0.05, 0.10, (x + k * 0.175, y - 0.045, z + 0.10), 0.014)]
    blink.append(box(0.12, 0.012, 0.014, (x + k * 0.175, y - 0.104, z + 0.24), 0.004))
part("mirrors", "plastic_black", heads, arms)
part("glass_m", "chrome_mirror", glasses)
part("repeaters", "lamp_amber", blink)
clear += [box(3, 0.30, 0.16, (0, -0.63, 1.10)), box(1.2, 0.30, 0.16, (-1, 0.74, 1.10))]
checks = {"reflect_orange": [], "reflect_white": []}
edge = 0.195
for k in SIDES:
    for i in range(-7, 14):
        for j in range(2):
            y, z = 0.012 + edge * i, 0.823 + edge * j + 0.05
            tile = box(0.004, edge - 0.0006, edge - 0.0006, (k * 1.0014, y, z))
            tile = cut(tile, clear)
            if tile.polygons and y + edge / 2 < 2.60:
                checks["reflect_orange" if (i + j) % 2 else "reflect_white"].append(tile)
for look, tiles in checks.items():
    part("checks_" + look[8:], look, bend(tiles))
words = []
for k in SIDES:
    for text, tall, y, z in (("AIRPORT", 0.150, 1.74, 1.785), ("MAINTENANCE", 0.098, 1.74, 1.590), ("12", 0.22, 0.18, 1.70)):
        words.append(move(rot(letters(text, tall, 0.002), z=90 * k), k * 0.9992, y, z))
part("words", "plastic_gloss", bend(words, fine=False), detail=0.6)
m = move(rot(letters("12", 0.17, 0.004), z=180), 0.42, 0.001, 2.195)
m.transform(lean_)
part("words_r", "plastic_gloss", bend(m, fine=False), detail=0.6)

# --- Roof: light bar, second beacon, rack, ladder, pipe
top = lambda x, y: bend.point(x, y, float(np.interp(y, [p[0] for p in roof], [p[1] for p in roof])))[2]  # noqa: E731
h = top(0, -0.55)
oval = lambda w, d, z: [(x, -0.55 + y, z) for x, y in rect(2 * w, 2 * d, r=0.10, segs=5)]  # noqa: E731
part("bar_base", "plastic_black", [loft([oval(0.60, 0.130, h + 0.045), oval(0.615, 0.142, h + 0.055), oval(0.615, 0.142, h + 0.075)])], [box(0.05, 0.16, h + 0.05 - top(0.50, -0.55), (0.50 * k, -0.55, (h + 0.05 + top(0.50, -0.55)) / 2 - 0.002), 0.008) for k in SIDES], [box(0.012, 0.276, 0.062, (-0.45 + 0.15 * i, -0.55, h + 0.105)) for i in range(7) if i != 3], [box(0.16, 0.278, 0.064, (0, -0.55, h + 0.105), 0.01)])
dome = loft([oval(0.608, 0.136, h + 0.074), oval(0.608, 0.136, h + 0.110), oval(0.600, 0.128, h + 0.127), oval(0.582, 0.108, h + 0.134)])
part("bar_lens", "glass_amber", [common(copy(dome), box(0.138, 0.4, 0.3, (-0.525 + 0.15 * i, -0.55, h + 0.1))) for i in range(8) if i not in (3, 4)] + [common(copy(dome), box(0.064, 0.4, 0.3, (0.112 * k, -0.55, h + 0.1))) for k in SIDES])
light_bar([(-0.525 + 0.15 * i, -0.55 + 0.095 * k, h + 0.098, k) for i in range(8) if i not in (3, 4) for k in SIDES], (0.122, 0.040))
feet, bars_ = [], []
high = h + 0.125
for y in (-0.10, 0.75, 1.60, 2.42):
    bars_.append(box(1.60, 0.045, 0.032, (0, y, high), 0.006))
    for k in SIDES:
        low = top(0.78, y)
        feet += [box(0.035, 0.055, high - low + 0.004, (0.775 * k, y, (high + low) / 2 - 0.004)), box(0.09, 0.11, 0.014, (0.775 * k, y, low + 0.004), 0.004)]
part("rack", "metal_aluminium", bars_, [tube([(0.785 * k, -0.16, high + 0.030), (0.785 * k, 2.48, high + 0.030)], 0.016, 10) for k in SIDES], detail=0.7)
part("rack_feet", "metal_black", feet, detail=0.5)
lx, lz = (-0.63, -0.25), high + 0.052
part("ladder", "metal_aluminium", [bevel(box(0.028, 3.15, 0.072, (x, 1.08, lz)), (lambda p, d: True, 0.004), segs=1) for x in lx], [cyl(0.015, 0.36, "x", (-0.44, -0.33 + 0.28 * i, lz), 8) for i in range(11)], [box(0.028, 3.0, 0.060, (x + (0.034 if x < -0.4 else -0.034), 1.25, lz + 0.004)) for x in lx], detail=0.8)
part("ladder_feet", "rubber_seal", [box(0.040, 0.07, 0.085, (x, -0.515, lz), 0.006) for x in lx])
part("straps", "fabric_tarp", [box(0.52, 0.035, 0.005, (-0.44, y + 0.04, lz + 0.039)) for y in (0.75, 1.60)] + [box(0.005, 0.035, 0.088, (x, y + 0.04, lz - 0.002)) for x in (-0.698, -0.182) for y in (0.75, 1.60)])
part("tube", "metal_galvanised", cyl(0.085, 2.95, "y", (0.42, 1.10, high + 0.101), 22, 0.006), [cyl(0.092, 0.05, "y", (0.42, y, high + 0.101), 22, 0.012) for y in (-0.36, 2.56)])
part("tube_clamps", "metal_black", [frame([(0.42 + p[0], high + 0.101 + p[1]) for p in circle(0.094, segs=20)], [(0.42 + p[0], high + 0.101 + p[1]) for p in circle(0.086, segs=20)], "y", y - 0.016, y + 0.016) for y in (0.75, 1.60)])
beacons([(0, 2.15, top(0, 2.15) - 0.002)], "low", 0.85)
lamp, lens_ = work_lamp(0, 0, 0, -1, 14)
part("work_lamp", "plastic_black", [move(copy(lamp), 0.45 * k, 2.52, high + 0.02) for k in SIDES], [box(0.05, 0.08, 0.02, (0.45 * k, 2.47, high + 0.012)) for k in SIDES])
part("work_lens", "lamp_white", [move(copy(lens_), 0.45 * k, 2.52, high + 0.02) for k in SIDES])
z = top(-0.55, -0.95)
part("aerial", "plastic_black", [turned([(-0.010, 0), (-0.010, 0.026), (0.012, 0.020), (0.030, 0.008), (0.030, 0)], 14, "z", (-0.55, -0.95, z)), tube([(-0.55, -0.95, z + 0.02), (-0.55, -0.90, z + 0.25), (-0.55, -0.80, z + 0.55)], 0.004, 6)], detail=0.4)

# --- Inside the cab
part("trim", "plastic_dash", bend([box(1.86, 1.36, 0.02, (0, -1.21, 0.632)), box(1.86, 0.02, 1.70, (0, -0.532, 1.50))] + [box(0.03, 0.88, 0.60, (k * 0.920, -0.99, 1.02)) for k in SIDES], fine=False), detail=0.4)
dash = prism(fillet([(-1.90, 0.95), (-1.50, 0.95), (-1.42, 1.15, 0.05), (-1.50, 1.36, 0.05), (-1.62, 1.395, 0.05), (-1.90, 1.375)]), "x", -0.90, 0.90)
part("dash", "plastic_dash", bend(union(dash, box(0.42, 0.20, 0.10, (0.46, -1.56, 1.395), 0.035, 3), box(0.34, 0.30, 0.56, (0, -1.52, 0.918), 0.03, 2)), fine=False), detail=0.6)
part("screens", "plastic_gloss", move(rot(box(0.26, 0.016, 0.15, r=0.006), 21), 0, -1.460, 1.265))
steering(0.46, -1.240, 1.350, 52, 0.200, (0.46, -1.500, 1.140))
instruments(0.46, -1.4560, 1.4050, 12, 0.300, 0.080)
radio(0, -1.4050, 1.130)
lever(0, -1.380, 1.160, 0.170)
part("glove", "plastic_black", bevel(box(0.420, 0.014, 0.150, (-0.440, -1.4260, 1.170)), (lambda p, d: True, 0.005), segs=1), detail=0.5)
for k in SIDES:
    door_side(0.905 * k, -0.960, 1.160, k, 0.300)
soft, stand = [], []
for x in (0.46, -0.16, -0.62):
    a, b = driver_seat(x, -0.99 if x > 0 else -0.97, 1.04)
    if x < 0:
        for m in a:
            m.transform(Matrix.Translation((x, 0, 0)) @ Matrix.Diagonal((0.88, 1, 1, 1)) @ Matrix.Translation((-x, 0, 0)))
    soft += a
    stand += b + [box(0.34, 0.34, 0.28, (x, -0.98, 0.78))]
part("seats", "fabric_seat", soft, detail=0.6)
part("seat_base", "metal_black", stand, detail=0.3)

# --- Underneath
part("frame", "metal_black", [box(0.08, 4.90, 0.13, (0.46 * k, 0.10, 0.43)) for k in SIDES] + [box(0.88, 0.07, 0.08, (0, y, 0.43)) for y in (-2.2, -1.2, 0.0, 1.0, 2.3)], [cyl(0.045, 1.55, "x", (0, WR, R), 14), ball(0.14, (0.05, WR, R), 16), cyl(0.035, 1.55, "x", (0, WF, R), 12), box(0.60, 0.62, 0.22, (0, -1.90, 0.42), 0.04), tube([(0, -1.1, 0.42), (0.05, WR - 0.10, 0.38)], 0.035)], [box(0.065, 1.30, 0.018, (0.60 * k, WR, 0.325 + 0.018 * i)) for k in SIDES for i in range(2)], [box(0.16, 0.06, 0.13, (0.53 * k, WR + 0.62 * j, 0.405)) for k in SIDES for j in SIDES], detail=0.4)
part("exhaust", "metal_rusty", [tube([(-0.26, -1.1, 0.34), (-0.26, 0.2, 0.32)], 0.027), cyl(0.085, 0.60, "y", (-0.26, 0.45, 0.33), 18, 0.02), tube([(-0.26, 0.72, 0.33), (-0.27, 0.95, 0.32), (-0.50, 1.12, 0.315), (-0.95, 1.14, 0.310)], 0.026, 10, 0.12)], [box(0.03, 0.03, 0.12, (-0.80, 1.135, 0.385))], detail=0.4)
part("flaps", "rubber_seal", [box(0.24, 0.010, 0.27, (0.835 * k, w + 0.460, 0.31)) for k in SIDES for w in (WF, WR)], detail=0.6)

# --- Wheels: van tyres on steel rims with hand holes
half = [(0.0, 0.352), (0.022, 0.352), (0.024, 0.344), (0.032, 0.344), (0.034, 0.352), (0.075, 0.349), (0.095, 0.341), (0.108, 0.326), (0.115, 0.300), (0.1165, 0.275), (0.113, 0.245), (0.104, 0.222), (0.097, 0.208)]
part_at = standing(0.838, (WF, WR), R)
part("tyre", "rubber_tyre", turned([(-x, r) for x, r in half[:0:-1]] + half, 40), at=part_at, sharp=40)
lugs = [rot(outwards(loft([[(k * x, v * 0.022 * s + (0.008 if x > 0.09 else -0.008) * k, r) for x, r, v in ((x0, r0, -1), (x1, r1, -1), (x1, r1, 1), (x0, r0, 1))] for x0, r0, x1, r1, s in ((0.040, 0.345, 0.100, 0.330, 1), (0.041, 0.3565, 0.106, 0.341, 0.92))])), x=360 * (i + (0.5 if k > 0 else 0)) / 26) for i in range(26) for k in SIDES]
part("tread", "rubber_tyre", lugs, at=part_at, detail=0.6)
face = turned([(0.030, 0), (0.052, 0), (0.052, 0.045), (0.034, 0.060), (0.030, 0.085), (0.048, 0.105), (0.060, 0.130), (0.052, 0.165), (0.030, 0.196), (0.012, 0.196), (0.030, 0.165), (0.036, 0.130), (0.012, 0.085), (0.012, 0)], 34)
face = cut(face, [cyl(0.017, 0.4, "x", (0, 0.150 * cos(a), 0.150 * sin(a)), 10) for a in range(0, 360, 30)])
part("rim", "metal_rim", face, turned([(-0.085, 0.206), (0.088, 0.206), (0.098, 0.217), (0.098, 0.200), (0.030, 0.186), (-0.085, 0.192)], 34), at=part_at)
part("nut", "metal_zinc", [cyl(0.0115, 0.030, "x", (0.040, 0.070 * cos(a), 0.070 * sin(a)), 6) for a in range(0, 360, 60)], at=part_at)
part("disc", "metal_disc", cyl(0.150, 0.022, "x", (-0.040, 0, 0), 30), cyl(0.075, 0.085, "x", (-0.022, 0, 0), 22), at=part_at, detail=0.5)
save()
