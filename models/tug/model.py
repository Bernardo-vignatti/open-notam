# texture: 4096
# Tug of the airport with its towbar: a low and heavy tractor that pushes and pulls aircraft, the cab in front, the engine behind under louvred lids. Metres, Z up, it drives to -Y and the towbar lies behind it.
# joined: cab_seal *, body *, beacon* *, strobe* *, roof cab, cab body, wheel *, gauges* *, dials* *, needles* *, pedals *, gear* *, radio* *, door_rest *, dash *, sticks *, bumper* *, hitch* *, rails* *, heads *, lamps_box *, lids *, vents *, lamp_boxes *, lamp_lens *, wiper *, handles *, checks *, words *, panes seals, mirror_arms *, glass_m mirrors, seat* *, steps *, extinguisher* *, axles *, hub* *, rim* *, tread* tyre*, bar* *, head* *, chocks *, tape* *, pin* *
from cab import *

FA, RA, R, T = -1.450, 1.420, 0.500, 1.030   # axles, half the height of a tyre, half the track
HALF, DECK, FRONT, BACK = 1.250, 1.150, -2.640, 2.640
LOOK = "carpaint_white"
soft = lambda m, r=0.008, n=1: bevel(m, (lambda p, d: True, r), segs=n)  # noqa: E731
pair = lambda a, b, k: sorted((a * k, b * k))  # noqa: E731

side = [(FRONT, 0.400, 0.08), (FRONT - 0.005, 0.880, 0.14), (-2.420, 1.030, 0.25), (-1.950, DECK, 0.25), (0.120, DECK, 0.05), (0.230, 1.270, 0.10), (2.300, 1.240, 0.30), (2.600, 1.120, 0.20), (BACK, 0.900, 0.15), (BACK, 0.400, 0.08)]
cab_side = [(-1.700, 0.740, 0.05), (-1.760, 1.200, 0.2), (-1.690, 1.420, 0.3), (-1.470, 2.080, 0.14), (-1.300, 2.145, 0.2), (-0.300, 2.145, 0.14), (-0.130, 2.050, 0.12), (-0.080, 1.300, 0.3), (-0.080, 0.740, 0.05)]
W = 0.760                            # half the cab
TIP = 7.050                          # where the towbar takes hold of the nose gear


def cab_how(x, y, z):
    a = np.abs(x) / W
    k = table(z, (1.20, 1.0), (1.45, 0.995), (2.15, 0.905))
    return x * k, y + 0.085 * a ** 2.5 * smooth(y, -0.90, -1.60) - 0.030 * a ** 2.5 * smooth(y, -0.40, -0.12), z - 0.025 * a ** 2 * smooth(z, 1.90, 2.14)


if LOD:
    arches = lambda m: m  # noqa: E731
    if LOD == 2:
        few = Bend(cab_how, x=(-0.4, 0.4), z=(1.45, 1.9))
        part("white", "paint_white", prism([p[:2] for p in side], "x", -0.80, 0.80), [prism([(FRONT, 0.45), (FRONT, 0.90), (-1.95, DECK), (0.12, DECK), (0.23, 1.26), (2.30, 1.23), (2.62, 1.05), (2.62, 0.45), (2.02, 0.45), (1.85, 0.94), (1.00, 0.94), (0.82, 0.45), (-0.85, 0.45), (-1.02, 0.94), (-1.88, 0.94), (-2.05, 0.45)], "x", *pair(0.80, HALF, k)) for k in SIDES],
             few(prism(rect(1.50, 1.30, (0, -0.86), 0.12, 1), "z", 2.10, 2.19)))
        part("glass", "glass_dark", few(prism([(-1.745, 1.30), (-1.47, 2.08), (-0.14, 2.10), (-0.08, 1.30)], "x", -0.75, 0.75)))
        part("dark", "paint_dark", few(prism([(-1.76, 1.10), (-1.75, 1.31), (-0.075, 1.31), (-0.075, 1.10)], "x", -0.752, 0.752)), [box(2.44, 0.16, 0.36, (0, y, 0.60)) for y in (FRONT - 0.05, BACK + 0.05)], [box(1.6, 0.02, 0.28, (0, BACK + 0.005, 0.98))], [box(0.14, 0.06, 0.26, (0.98 * k, -1.66, 1.78)) for k in SIDES], [tube([(1.12 * k, 0.02, DECK), (1.12 * k, 0.02, 1.60), (1.12 * k, -1.20, 1.60), (1.12 * k, -1.20, DECK)], 0.018, 4) for k in SIDES])
        part("tyres", "rubber_tyre", [cyl(R, 0.40, "x", (T * k, y, R), 14) for k in SIDES for y in (FA, RA)], [cyl(0.20, 0.10, "x", (0.30 * k, 5.05, 0.20), 8) for k in SIDES])
        part("rims", "paint_dark", [cyl(0.30, 0.41, "x", (T * k, y, R), 8) for k in SIDES for y in (FA, RA)])
        part("towbar", "paint_yellow", tube([(0, 2.90, 0.56), (0, 6.45, 0.34)], 0.065, 6), box(0.40, 0.16, 0.16, (0, 6.50, 0.34)), [box(0.05, 0.50, 0.10, (0.17 * k, 6.78, 0.34)) for k in SIDES])
        part("tail", "stripe_red_white", [box(0.34, 0.012, 0.20, (0.98 * k, BACK + 0.135, 0.62)) for k in SIDES])
        part("beacon", "lamp_beacon", cyl(0.060, 0.16, "z", (0, -0.55, 2.29), 7))
    else:
        part("white", "paint_white", prism([(FRONT, 0.35), (FRONT, 0.90), (-1.95, DECK), (0.12, DECK), (0.23, 1.26), (2.62, 1.20), (2.62, 0.35)], "x", -HALF, HALF), box(1.40, 1.30, 0.09, (0, -0.86, 2.15)))
        part("glass", "glass_dark", prism([(-1.75, DECK), (-1.47, 2.10), (-0.14, 2.10), (-0.08, DECK)], "x", -0.71, 0.71))
        part("tyres", "rubber_tyre", [prism([(y - 0.45, 0), (y - 0.45, 0.75), (y, 1.0), (y + 0.45, 0.75), (y + 0.45, 0)], "x", -1.255, 1.255) for y in (FA, RA)])
        part("towbar", "paint_yellow", prism([(2.64, 0.50), (2.64, 0.63), (TIP, 0.40), (TIP, 0.28)], "x", -0.10, 0.10))
        part("beacon", "lamp_beacon", box(0.13, 0.13, 0.17, (0, -0.55, 2.29)))
    save()

random.seed(33)
# --- Axles and wheels
where = standing(T, (FA, RA), R)
part("axles", "metal_black", [cyl(0.095, 2.230, "x", (0, y, R), 20) for y in (FA, RA)], [ball(0.200, (0, y, R), 20, (1.1, 0.9, 1)) for y in (FA, RA)], [box(0.100, 0.900, 0.050, (0.480 * k, y, R + 0.120)) for k in SIDES for y in (FA, RA)], [box(0.120, 0.100, 0.080, (0.480 * k, y, R + 0.060)) for k in SIDES for y in (FA, RA)], detail=0.5)
part("tyre", "rubber_tyre", big_tyre(R - 0.020, 0.185, 0.275, 42), at=where, sharp=40)
part("tread", "rubber_tyre", [m for i in range(36) for k in SIDES for m in [rot(box(0.152, 0.048, 0.024, (0.091 * k, 0, R - 0.0130)), 10 * i + 2.5 * k)]], at=where, detail=0.8)
part("rim", "paint_dark", dished_rim(0.275, 0.185, 0.085, 32), at=where)
part("hub", "metal_black", cyl(0.125, 0.085, "x", (0.110, 0, 0), 26, 0.018), cyl(0.058, 0.035, "x", (0.165, 0, 0), 16, 0.008), at=where)
part("nut", "metal_zinc", ring_bolts(0.116, 0.180, 10, 0.014), at=where)

# --- Body: one thick shell, cut for the wheels, the cab, the steps and the lids
body = pillow(fillet(side, segs=5), "x", -HALF, HALF, 0.045, 4)
arch = lambda y, r, k, x0, x1, z=-0.2: prism([(y + r, z), *[(y + r * cos(a), R + 0.04 + r * 0.90 * sin(a)) for a in np.linspace(0, 180, 25)], (y - r, z)], "x", *pair(x0, x1, k))  # noqa: E731
lid = lambda y0, y1, x0, x1, d=0.0: [(x0 + d, y0 + d), (x1 - d, y0 + d), (x1 - d, y1 - d), (x0 + d, y1 - d)]  # noqa: E731
LIDS = [(0.400, 1.000), (1.030, 1.630), (1.660, 2.230)]
top_at = lambda y: float(np.interp(y, (0.25, 2.25), (1.270, 1.2415)))  # noqa: E731
body = cut(body, [arch(y, 0.600, k, 0.775, 2.0) for k in SIDES for y in (FA, RA)], prism(offset(fillet(cab_side, segs=4), 0.006), "x", -W - 0.006, W + 0.006),
           [box(0.60, 0.460, 0.330, (1.250 * k, -0.020, 0.930), 0.020) for k in SIDES], [box(0.60, 0.460, 0.260, (1.250 * k, -0.020, 0.560), 0.020) for k in SIDES],
           [ring(fillet(lid(y0, y1, *pair(0.030, 1.080, k)), 0.03, 3), 0.007, "z", top_at((y0 + y1) / 2) - 0.014, 1.5) for k in SIDES for y0, y1 in LIDS],
           prism(fillet([(-0.780, 0.840), (0.780, 0.840), (0.780, 1.080), (-0.780, 1.080)], 0.03, 3), "y", BACK - 0.050, BACK + 0.2), prism(fillet([(-0.520, 0.780), (0.520, 0.780), (0.500, 0.900), (-0.500, 0.900)], 0.03, 3), "y", FRONT - 0.3, FRONT + 0.050),
           [prism(rect(0.300, 0.125, (0.930 * k, 0.800), 0.03, 3), "y", FRONT - 0.3, FRONT + 0.045) for k in SIDES], [prism(rect(0.300, 0.110, (0.960 * k, 0.950), 0.02, 3), "y", BACK - 0.040, BACK + 0.2) for k in SIDES])
part("body", LOOK, body, detail=1.9, wipe=None)
part("arches", "plastic_black", [arch(y, 0.598, k, 0.772, 0.7765, 0.402) for k in SIDES for y in (FA, RA)], detail=0.4)
# Louvres in the lids over the engine, pressed out of the plate
part("vents", LOOK, [soft(move(rot(box(0.300, 0.052, 0.012), 20), (0.300 + 0.380 * j) * k, y0 + 0.110 + 0.076 * i, top_at(y0 + 0.11 + 0.076 * i) + 0.010), 0.003) for k in SIDES for y0, _ in LIDS for j in range(2) for i in range(6)], detail=0.8)
part("lid_grips", "metal_black", [tube([((1.020) * k, y, top_at(y) - 0.004), (1.020 * k, y, top_at(y) + 0.030), (1.020 * k, y + 0.120, top_at(y) + 0.030), (1.020 * k, y + 0.120, top_at(y) - 0.004)], 0.007, 7) for k in SIDES for y in (0.640, 1.270, 1.880)], detail=0.5)
part("grille_back", "plastic_black", [box(1.555, 0.006, 0.235, (0, BACK - 0.046, 0.960)), box(1.035, 0.006, 0.115, (0, FRONT + 0.046, 0.840))], detail=0.3)
part("grille", "metal_black", [move(rot(box(1.545, 0.034, 0.007), -35), 0, BACK - 0.026, 0.862 + 0.028 * i) for i in range(8)] + [box(0.012, 0.030, 0.232, (x, BACK - 0.028, 0.960)) for x in (-0.39, 0, 0.39)] + [move(rot(box(1.000, 0.034, 0.007), 35), 0, FRONT + 0.028, 0.800 + 0.027 * i) for i in range(4)], detail=0.6)

# --- Bumpers of thick plate, with rubber, and the jaws that take a towbar
part("bumpers", "paint_dark", [soft(prism(fillet([(-HALF + 0.02, y), (-HALF + 0.14, y + 0.110 * s), (HALF - 0.14, y + 0.110 * s), (HALF - 0.02, y)][::s], 0.04, 3), "z", 0.420, 0.760), 0.008) for y, s in ((FRONT, -1), (BACK, 1))], detail=1.1)
part("bumper_rubber", "rubber_tyre", [soft(box(0.620, 0.060, 0.120, (0.760 * k, y + 0.135 * s, 0.500)), 0.018, 2) for k in SIDES for y, s in ((FRONT, -1), (BACK, 1))], detail=0.8)
part("bumper_tape", "stripe_yellow_black", [box(0.600, 0.003, 0.100, (0.760 * k, FRONT - 0.1115, 0.690)) for k in SIDES], detail=0.9)
part("tape_back", "stripe_red_white", [box(0.600, 0.003, 0.100, (0.760 * k, BACK + 0.1115, 0.690)) for k in SIDES], detail=0.9)
for name, y, s in (("front", FRONT, -1), ("back", BACK, 1)):
    part("hitch_" + name, "metal_worn", [soft(box(0.300, 0.300, 0.028, (0, y + 0.190 * s, 0.560 + 0.062 * j)), 0.005) for j in SIDES], [soft(box(0.024, 0.140, 0.300, (0.170 * k, y + 0.160 * s, 0.560)), 0.005) for k in SIDES], detail=0.8)
    part("pin_" + name, "metal_zinc", cyl(0.021, 0.290, "z", (0, y + 0.270 * s, 0.590), 16, 0.004), torus(0.038, 0.007, (0, y + 0.270 * s, 0.768), "x", 16, 6), detail=0.6)
part("plate", "plastic_plate", box(0.340, 0.008, 0.110, (0, BACK + 0.0385, 0.805), 0.002), detail=0.6)
part("plate_mount", "metal_black", box(0.060, 0.040, 0.030, (0, BACK + 0.018, 0.805)), detail=0.3)

# --- Lamps
part("lamps_box", "plastic_gloss", [soft(box(0.292, 0.016, 0.117, (0.930 * k, FRONT + 0.034, 0.800)), 0.004) for k in SIDES] + [soft(box(0.292, 0.016, 0.102, (0.960 * k, BACK - 0.030, 0.950)), 0.004) for k in SIDES], detail=0.5)
part("heads", "lamp_head", [cyl(0.046, 0.016, "y", ((0.930 + 0.070 * j) * k, FRONT + 0.020, 0.800), 22, 0.003) for k in SIDES for j in SIDES], detail=0.8)
part("tails", "lamp_tail", [box(0.110, 0.012, 0.078, (0.895 * k, BACK - 0.017, 0.950), 0.003) for k in SIDES])
part("turn_r", "lamp_amber", [box(0.080, 0.012, 0.078, (1.005 * k, BACK - 0.017, 0.950), 0.003) for k in SIDES])

# --- Cab
cab_bend = Bend(cab_how, x=(-0.68, -0.48, -0.24, 0, 0.24, 0.48, 0.68), y=(-1.62, -1.45, -1.20, -0.90, -0.40, -0.22), z=(1.30, 1.45, 1.65, 1.85, 2.00))
outline = fillet(cab_side, segs=5)
at_ = lambda x, s, h: cab_bend.point(x, float(np.interp(1.30 + s, (1.30, 1.42, 2.02), (-1.745, -1.690, -1.492))) - h - 0.003, 1.30 + s)  # noqa: E731
front = fillet([(-0.670, 1.280, 0.06), (0.670, 1.280, 0.06), (0.670, 2.030, 0.08), (-0.670, 2.030, 0.08)], segs=4)
behind = fillet([(-0.640, 1.330, 0.06), (0.640, 1.330, 0.06), (0.640, 2.000, 0.08), (-0.640, 2.000, 0.08)], segs=4)
door = fillet([(-1.300, 1.170, 0.03), (-0.420, 1.170, 0.03), (-0.420, 2.075, 0.06), (-1.300, 2.075, 0.08)], segs=4)
door_glass = fillet([(-1.240, 1.320, 0.05), (-0.480, 1.320, 0.05), (-0.480, 2.015, 0.06), (-1.240, 2.015, 0.07)], segs=4)
quarter = fillet([(-1.620, 1.330, 0.04), (-1.370, 1.330, 0.05), (-1.370, 1.995, 0.05), (-1.435, 1.995, 0.03)], segs=4)
last = fillet([(-0.350, 1.330, 0.05), (-0.165, 1.330, 0.04), (-0.215, 1.995, 0.04), (-0.350, 2.000, 0.05)], segs=4)
cabin(LOOK, outline, -W, W, cab_bend, front=(front,), back=(behind,), left=(door_glass, quarter, last), right=(door_glass, quarter, last), doors=[(k, door) for k in SIDES], wipe=[(*at_(0.30, 0.02, 0), 0.60), (*at_(-0.30, 0.02, 0), 0.60)], detail=1.5)
top, lamp_boxes, lamp_lens = cab_roof(0.690, -1.470, -0.170, 2.150, visor=0.06, lamp=0.46)
part("roof", LOOK, top, detail=1.3, sharp=40)
part("lamp_boxes", "plastic_black", lamp_boxes)
part("lamp_lens", "lamp_head", lamp_lens)
part("handles", "plastic_black", cab_bend([box(0.022, 0.100, 0.030, ((W + 0.004) * k, -0.520, 1.245), 0.006) for k in SIDES], fine=False))
part("wiper", "plastic_black", [wiper(at_, 0.40 * k, 0.28 * k, 0.30, (0.29 * k, 0.05), (0.26 * k, 0.60)) for k in SIDES])
part("cab_seal", "rubber_seal", [soft(box(0.024, 1.400, 0.030, ((W + 0.003) * k, -0.880, DECK + 0.006)), 0.005) for k in SIDES], detail=0.5)
part("cab_floor", "plastic_dash", box(1.400, 1.500, 0.030, (0, -0.890, 0.812)), detail=0.5)
SEAT = 0.340
for x in (SEAT, -SEAT):
    soft_, stand = driver_seat(x, -0.560, 1.120, 0.480, 0.56)
    part("seats", "fabric_seat", soft_, detail=0.6)
    part("seat_base", "plastic_black", stand, box(0.300, 0.300, 0.150, (x, -0.560, 0.902)), detail=0.5)
part("dash", "plastic_dash", soft(prism(fillet([(-1.690, 0.830), (-1.690, 1.235), (-1.420, 1.235, 0.06), (-1.360, 1.120, 0.04), (-1.480, 0.830)], segs=3), "x", -0.690, 0.690), 0.010), detail=0.7)
part("console", "plastic_black", soft(box(0.130, 0.420, 0.200, (0, -0.900, 0.925)), 0.020, 2), detail=0.5)
part("dash_top", "plastic_dash", soft(move(rot(box(0.340, 0.110, 0.140), 20), SEAT, -1.4450, 1.268), 0.020, 2), detail=0.5)
lever(0, -0.980, 1.020, 0.170)
steering(SEAT, -0.980, 1.450, 36, 0.185, (SEAT, -1.400, 1.140))
instruments(SEAT, -1.3820, 1.285, 20, 0.290, 0.085)
pedals(SEAT, -1.330, 0.965, 2)
radio(-0.180, -1.415, 1.270, 10)
beacons([(0, -0.550, 2.215)], "ribs", 1.0)
heads_ = [mirror_head(1.000 * k, -1.640, 1.780, 0.170, 0.280) for k in SIDES]
part("mirrors", "plastic_black", [a for a, _ in heads_])
part("glass_m", "chrome_mirror", [b for _, b in heads_])
part("mirror_arms", "metal_black", [tube([cab_bend.point(0.745 * k, -1.420, 1.960), (0.900 * k, -1.680, 1.990), (1.000 * k, -1.680, 1.900)], 0.012, 8, 0.05) for k in SIDES])

# --- Steps in the sides, rails on the deck, checks, words
part("steps", "metal_black", [soft(box(0.302, 0.450, 0.020, (1.100 * k, -0.020, z)), 0.004) for k in SIDES for z in (0.452, 0.785)], detail=0.5)
part("step_grip", "metal_galvanised", [box(0.230, 0.018, 0.007, (1.115 * k, -0.190 + 0.085 * i, z + 0.0130)) for k in SIDES for z in (0.452, 0.785) for i in range(5)], detail=0.4)
part("rails", "paint_yellow", [tube([(1.160 * k, 0.190, DECK - 0.004), (1.160 * k, 0.190, 1.620), (1.160 * k, -0.300, 1.620), (1.160 * k, -0.300, DECK - 0.004)], 0.017, 10, 0.07) for k in SIDES] + [cyl(0.036, 0.008, "z", (1.160 * k, y, DECK + 0.004), 14) for k in SIDES for y in (-0.300,)] + [tube([(1.160 * k, -1.000, DECK - 0.004), (1.160 * k, -1.000, 1.330), (1.160 * k, -1.650, 1.330), (1.160 * k, -1.650, DECK - 0.004)], 0.015, 9, 0.06) for k in SIDES], detail=0.7)
part("deck_grip", "trim_black", [box(0.330, 1.560, 0.003, (0.990 * k, -1.010, DECK + 0.0012)) for k in SIDES], detail=0.5)
part("checks", "carpaint_black", [box(0.0024, 0.0995, 0.0695, ((HALF + 0.0010) * k, 0.470 + 0.100 * i, 1.085 - 0.070 * j)) for k in SIDES for i in range(4) for j in range(2) if (i + j) % 2] + [box(0.0024, 0.0995, 0.0695, ((HALF + 0.0010) * k, 2.140 + 0.100 * i, 1.085 - 0.070 * j)) for k in SIDES for i in range(4) for j in range(2) if (i + j) % 2] + [box(0.0024, 0.0995, 0.0695, ((HALF + 0.0010) * k, -0.720 + 0.100 * i, 0.975 - 0.070 * j)) for k in SIDES for i in range(4) for j in range(2) if (i + j) % 2], detail=0.8)
part("words", "carpaint_black", [move(rot(letters("TUG 12", 0.105), z=90 * k), (HALF + 0.0010) * k, 0.520, 0.700) for k in SIDES] + [move(rot(letters("12", 0.160), z=90 * k), (HALF + 0.0010) * k, -0.560, 0.700) for k in SIDES], detail=0.9)
part("extinguisher", "paint_red", turned([(0, 0), (0, 0.062), (0.330, 0.064), (0.380, 0.040), (0.400, 0.020), (0.400, 0)], 20, "z", (-0.910, 0.040, DECK + 0.004)), detail=0.8)
part("extinguisher_top", "metal_black", box(0.030, 0.090, 0.030, (-0.910, 0.030, DECK + 0.415), 0.005), tube([(-0.910, 0.070, DECK + 0.400), (-0.840, 0.100, DECK + 0.320), (-0.838, 0.080, DECK + 0.120)], 0.010, 7, 0.05), torus(0.067, 0.006, (-0.910, 0.040, DECK + 0.200), "z", 18, 5), box(0.140, 0.012, 0.030, (-0.910, 0.112, DECK + 0.200)), detail=0.4)
part("chocks", "plastic_yellow", [soft(prism([(y - 0.110, DECK + 0.003), (y + 0.110, DECK + 0.003), (y + 0.030, DECK + 0.145), (y - 0.030, DECK + 0.145)], "x", *pair(0.800, 0.930, -1)), 0.008) for y in (-0.520, -0.270)], detail=0.8)

# --- The towbar on the jaw behind: it stands on its own two wheels, and its head takes the axle of a nose wheel
P, Q = Vector((0, BACK + 0.270, 0.560)), Vector((0, TIP - 0.520, 0.330))
down = math.degrees(math.atan2(Q.z - P.z, Q.y - P.y))
lay = lambda *many: [(m.transform(Matrix.Translation(P) @ Matrix.Rotation(rad(down), 4, "X")), m)[1] for m in many]  # noqa: E731
long = (Q - P).length
part("bar", "paint_yellow", lay(tube([(0, 0.160, 0), (0, long - 0.060, 0)], 0.066, 26), *[cyl(0.084, 0.050, "y", (0, y, 0), 26, 0.008) for y in (0.190, 1.700, long - 0.080)]), detail=1.2)
part("bar_eye", "metal_worn", lay(move(rot(torus(0.040, 0.019, (0, 0, 0), "z", 26, 10), 0), 0, 0, 0), soft(box(0.070, 0.120, 0.044, (0, 0.105, 0)), 0.008)), detail=0.7)
part("bar_bands", "reflect_red", lay(*[pipe(0.0675, 0.064, 0.150, "y", (0, y, 0), 26) for y in (0.420, 1.050, 2.750, 3.250)]), detail=0.7)
part("bar_words", "carpaint_black", lay(*[move(rot(letters("NO STEP", 0.055), z=90 * k), 0.0655 * k, 1.400, 0.006) for k in SIDES]), detail=0.6)
AX = float(P.y + (5.060 - P.y))
part("bar_axle", "metal_black", cyl(0.022, 0.700, "x", (0, AX, 0.200), 14), [soft(prism(hull((AX, 0.200), (AX - 0.120, 0.415), 0.040, 0.045), "x", 0.085 * k - 0.008, 0.085 * k + 0.008), 0.003) for k in SIDES], soft(box(0.200, 0.120, 0.020, (0, AX - 0.120, 0.352)), 0.004), cyl(0.026, 0.300, "z", (0.120, AX - 0.170, 0.560), 14, 0.004), tube([(0.120, AX - 0.170, 0.700), (0.120, AX - 0.480, 0.760)], 0.012, 8), ball(0.022, (0.120, AX - 0.480, 0.760), 10), soft(box(0.110, 0.090, 0.060, (0.090, AX - 0.170, 0.430)), 0.006), detail=0.6)
part("bar_tyre", "rubber_tyre", [turned([(-0.045, 0.110), (-0.050, 0.160), (-0.040, 0.192), (-0.018, 0.200), (0.018, 0.200), (0.040, 0.192), (0.050, 0.160), (0.045, 0.110)], 26, "x", (0.295 * k, AX, 0.200)) for k in SIDES], sharp=45, detail=0.7)
part("bar_rim", "paint_white", [cyl(0.111, 0.066, "x", (0.295 * k, AX, 0.200), 20, 0.010) for k in SIDES], detail=0.5)
flat = lambda y: float(Q.z)  # noqa: E731
part("head", "paint_yellow", soft(box(0.400, 0.110, 0.110, (0, TIP - 0.530, flat(0))), 0.014, 2), [soft(prism(fillet([(TIP - 0.560, 0.285), (TIP - 0.560, 0.375), (TIP - 0.120, 0.365, 0.05), (TIP, 0.345, 0.02), (TIP, 0.315, 0.02), (TIP - 0.120, 0.295, 0.05)], segs=3), "x", *pair(0.166, 0.196, k)), 0.005) for k in SIDES], detail=1.0)
part("head_pins", "metal_zinc", [cyl(0.024, 0.090, "x", (0.150 * k, TIP - 0.060, 0.330), 16, 0.004) for k in SIDES] + [cyl(0.016, 0.030, "x", (0.208 * k, TIP - 0.380, 0.330), 6) for k in SIDES] + [cyl(0.014, 0.130, "z", (0, TIP - 0.530, 0.330), 8)], detail=0.5)
part("head_wheel", "metal_black", torus(0.060, 0.008, (0.262, TIP - 0.530, 0.330), "x", 20, 6), cyl(0.014, 0.080, "x", (0.228, TIP - 0.530, 0.330), 10), [rot(box(0.006, 0.112, 0.010, (0, 0, 0)), 60 * i) for i in range(0)], [move(rot(box(0.006, 0.118, 0.010), 60 * i), 0.262, TIP - 0.530, 0.330) for i in range(3)], detail=0.4)
save()
