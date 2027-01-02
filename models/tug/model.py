# texture: 4096
# Tug of the airport with its towbar: low and heavy, slab sides of thick plate, a wide cab in front, the engine under a low hood behind, a deck to walk on round it. Yellow with black checks, like the other cars of the airport. Metres, Z up, it drives to -Y and the towbar lies behind it.
# joined: cab_seal *, body *, beacon* *, strobe* *, roof cab, cab body, wheel *, gauges* *, dials* *, needles* *, pedals *, gear* *, radio* *, dash* *, bumper* *, hitch* *, rails* *, heads *, turn* *, tails *, lamps_box *, hood* *, grille* *, vents *, lamp_boxes *, lamp_lens *, wiper *, handles *, checks *, words *, band* *, panes seals, mirror_arms *, glass_m mirrors, seat* *, steps *, step_grip *, extinguisher* *, axles *, hub* *, rim* *, tread* tyre*, bar* *, head* *, chocks *, tape* *, pin* *, liners *, cab_floor *, cab_boxes *, step_box *, hinges *, marks *, lining *, console *, sill *, deck* *, latches *, plate* *, chassis *, grab *, buffers *
from cab import *

FA, RA, R, T = -1.280, 1.420, 0.420, 0.930   # axles, half the height of a tyre, half the track
HALF, DECK, FRONT, BACK, SPLIT = 1.120, 1.020, -2.340, 2.640, -0.320   # half the width, the deck, both ends, where the cab ends and the body starts
LOOK = "carpaint_yellow"
soft = lambda m, r=0.008, n=1: bevel(m, (lambda p, d: True, r), segs=n)  # noqa: E731
pair = lambda a, b, k: sorted((a * k, b * k))  # noqa: E731
hole = lambda a, b, c, d, r=0.020: fillet([(a, c), (b, c), (b, d), (a, d)], r, 3)  # noqa: E731

GLASS = ((-2.170, 1.070), (-1.830, 1.950))   # the screen, bottom and top
cab_side = [(FRONT, 0.340, 0.06), (FRONT, 0.965, 0.07), (-2.190, 1.030, 0.03), (*GLASS[0], 0.03), (*GLASS[1], 0.25), (-1.770, 2.052, 0.08), (SPLIT, 2.060, 0.07), (SPLIT, 0.340, 0.06)]
TIP = 7.050                          # where the towbar takes hold of the nose gear
# Over a wheel: straight cuts with round corners, as in thick plate
arch_at = lambda y, d=0.0, z=-0.2: [(y + 0.520 + d, z), (y + 0.480 + d, 0.610, 0.10), (y + 0.330 + d * 0.6, 0.900 + d, 0.10), (y - 0.330 - d * 0.6, 0.900 + d, 0.10), (y - 0.480 - d, 0.610, 0.10), (y - 0.520 - d, z)]  # noqa: E731
arch = lambda y, k, x0, x1, d=0.0, z=-0.2: prism(fillet(arch_at(y, d, z), segs=5), "x", *pair(x0, x1, k))  # noqa: E731


def cab_how(x, y, z):
    a = np.abs(x) / HALF
    k = table(z, (1.03, 1.0), (1.12, 0.990), (1.50, 0.960), (2.06, 0.900))
    return x * k, y + 0.120 * a ** 5 * smooth(y, -1.55, -2.20) * (0.35 + 0.65 * smooth(z, 0.98, 1.10)), z - 0.018 * a ** 2 * smooth(z, 1.90, 2.06)


if LOD:
    if LOD == 2:
        few = Bend(cab_how, x=(-0.7, 0.7), z=(1.10, 1.9))
        wheel_cut = lambda y: [(y - 0.52, 0.34), (y - 0.48, 0.61), (y - 0.33, 0.90), (y + 0.33, 0.90), (y + 0.48, 0.61), (y + 0.52, 0.34)]  # noqa: E731
        low = [(FRONT, 0.34), *wheel_cut(FA), *wheel_cut(RA), (BACK, 0.34), (BACK, DECK), (SPLIT, DECK), (SPLIT, 1.10), (-2.16, 1.10), (-2.19, 1.03), (FRONT, 0.97)]
        part("body", "paint_yellow", prism(low, "x", -HALF, HALF), few(prism([(-1.86, 1.94), (-1.78, 2.10), (-0.33, 2.10), (-0.32, 1.94)], "x", -HALF, HALF)), prism([(-0.74, DECK), (-0.74, 1.20), (-0.66, 1.27), (0.66, 1.27), (0.74, 1.20), (0.74, DECK)][::-1], "y", 0.44, 2.48))
        part("glass", "glass_dark", few(prism([(-2.155, 1.10), (-1.84, 1.94), (-0.325, 1.94), (-0.325, 1.10)], "x", -1.11, 1.11)))
        part("posts", "paint_yellow", few([box(0.03, 0.09, 0.86, (1.108 * k, y, 1.52)) for k in SIDES for y in (-1.48, -0.37)]))
        part("dark", "paint_dark", [box(2.16, 0.15, 0.36, (0, y, 0.48)) for y in (FRONT - 0.075, BACK + 0.075)], [box(1.1, 0.02, 0.20, (0, BACK + 0.004, 0.83)), box(0.9, 0.02, 0.16, (0, FRONT - 0.004, 0.80))], [box(0.14, 0.06, 0.26, (1.19 * k, -1.94, 1.60)) for k in SIDES], [box(0.01, 1.66, 0.11, (0.740 * k, 1.46, 1.11)) for k in SIDES], [box(0.01, 0.42, 0.52, (1.117 * k, 0.05, 0.66)) for k in SIDES])
        part("checks", "carpaint_black", [box(0.004, 0.100, 0.100, ((HALF + 0.001) * k, 0.420 + 0.100 * i, 0.540 + 0.100 * j)) for k in SIDES for i in range(4) for j in range(4) if (i + j) % 2])
        part("tyres", "tyre_road", [cyl(R, 0.31, "x", (T * k, y, R), 14) for k in SIDES for y in (FA, RA)], [cyl(0.20, 0.10, "x", (0.30 * k, 5.05, 0.20), 8) for k in SIDES])
        part("rims", "paint_white", [cyl(0.21, 0.32, "x", (T * k, y, R), 8) for k in SIDES for y in (FA, RA)])
        part("towbar", "paint_yellow", tube([(0, 2.90, 0.56), (0, 6.45, 0.34)], 0.065, 6), box(0.40, 0.16, 0.16, (0, 6.50, 0.34)), [box(0.05, 0.50, 0.10, (0.17 * k, 6.78, 0.34)) for k in SIDES])
        part("tail", "stripe_red_white", box(1.90, 0.012, 0.13, (0, BACK + 0.155, 0.57)))
        part("tape", "stripe_yellow_black", box(1.90, 0.012, 0.13, (0, FRONT - 0.155, 0.57)))
        part("beacon", "lamp_beacon", cyl(0.060, 0.16, "z", (0, -0.72, 2.19), 7))
    else:
        part("body", "paint_yellow", prism([(FRONT, 0.30), (FRONT, 1.00), (-2.16, 1.06), (-1.80, 2.10), (-0.33, 2.10), (-0.32, 1.06), (BACK, 1.20), (BACK, 0.30)], "x", -1.10, 1.10))
        part("glass", "glass_dark", prism([(-2.18, 1.10), (-1.88, 1.93), (-0.31, 1.93), (-0.31, 1.10)], "x", -1.11, 1.11))
        part("tyres", "tyre_road", [box(2.25, 0.78, 0.80, (0, y, 0.40)) for y in (FA, RA)])
        part("towbar", "paint_yellow", mesh([(-0.10, BACK, 0.60), (0.10, BACK, 0.60), (0.10, TIP, 0.38), (-0.10, TIP, 0.38)], [(0, 1, 2, 3)]))
        part("beacon", "lamp_beacon", prism([(-0.08, -0.65), (0.08, -0.65), (0, -0.80)], "z", 2.10, 2.28))
    save()

random.seed(33)
# --- Frame, axles and wheels
part("chassis", "metal_black", [soft(box(0.060, 4.800, 0.240, (0.400 * k, 0.150, 0.520)), 0.006) for k in SIDES], [box(0.740, 0.080, 0.180, (0, y, 0.520)) for y in (-2.10, -0.40, 0.45, 2.45)], box(0.700, 1.200, 0.260, (0, 0.450, 0.540), 0.03), detail=0.4)
part("axles", "metal_black", [cyl(0.085, 1.760, "x", (0, y, R), 18) for y in (FA, RA)], [ball(0.175, (0, y, R), 18, (1.1, 0.9, 1)) for y in (FA, RA)], [box(0.090, 0.800, 0.045, (0.540 * k, y, R + 0.105)) for k in SIDES for y in (FA, RA)], [box(0.110, 0.100, 0.060, (0.540 * k, y, R + 0.060)) for k in SIDES for y in (FA, RA)], detail=0.5)
where = standing(T, (FA, RA), R)
part("tyre", "tyre_road", big_tyre(R - 0.012, 0.155, 0.212, 44), at=where, sharp=40)
part("tread", "tyre_road", [m for i in range(40) for k in SIDES for m in [rot(rot(box(0.118, 0.040, 0.016, (0.066 * k, 0, R - 0.0080)), z=14 * k), 9 * i + 2.2 * k)]], at=where, detail=0.8)
part("rim", "paint_white", dished_rim(0.212, 0.155, 0.060, 32), at=where)
part("hub", "metal_black", cyl(0.088, 0.070, "x", (0.105, 0, 0), 26, 0.014), cyl(0.046, 0.030, "x", (0.150, 0, 0), 16, 0.008), at=where)
part("nut", "metal_zinc", ring_bolts(0.094, 0.116, 8, 0.012), at=where)

# --- Cab: as wide as the body and down to its foot, straight below and with glass all round above
cab_bend = Bend(cab_how, x=(-1.06, -0.98, -0.85, -0.65, -0.35, 0, 0.35, 0.65, 0.85, 0.98, 1.06), y=(-2.20, -2.05, -1.90, -1.70, -1.40, -0.90), z=(1.03, 1.12, 1.30, 1.50, 1.75, 1.92))
outline = fillet(cab_side, segs=5)
run, rise = GLASS[1][0] - GLASS[0][0], GLASS[1][1] - GLASS[0][1]
at_ = lambda x, s, h: cab_bend.point(x, GLASS[0][0] + (s + 0.04) * run / math.hypot(run, rise) - h - 0.004, GLASS[0][1] + (s + 0.04) * rise / math.hypot(run, rise))  # noqa: E731
front = hole(-1.030, 1.030, 1.115, 1.905, 0.07)
behind = hole(-1.000, 1.000, 1.130, 1.900, 0.07)
door = fillet([(-1.500, 0.965, 0.05), (-0.880, 0.965, 0.10), (-0.715, 0.800, 0.10), (-0.715, 0.655, 0.03), (-0.375, 0.655, 0.03), (-0.375, 1.975, 0.06), (-1.500, 1.975, 0.06)], segs=4)
door_glass = hole(-1.440, -0.435, 1.115, 1.905, 0.06)
quarter = fillet([(-2.070, 1.115, 0.03), (-1.560, 1.115, 0.05), (-1.560, 1.905, 0.05), (-1.765, 1.905, 0.04)], segs=4)
STEP = (-0.690, -0.400, 0.400, 0.600)   # the step under each door
GRILLE, LAMP = hole(-0.480, 0.480, 0.730, 0.890, 0.02), (0.820, 0.800, 0.400, 0.150)
cabin(LOOK, outline, -HALF, HALF, cab_bend, front=(front,), back=(behind,), left=(door_glass, quarter), right=(door_glass, quarter), doors=[(k, door) for k in SIDES], wipe=[(*at_(0.42 * k, 0.02, 0), 0.66) for k in SIDES], detail=2.0,
      cuts=[*[arch(FA, k, 0.760, 2.0) for k in SIDES], *[prism(hole(*STEP), "x", *pair(HALF - 0.240, 2.0, k)) for k in SIDES], prism(GRILLE, "y", FRONT - 0.3, FRONT + 0.2), *[prism(rect(LAMP[2], LAMP[3], (LAMP[0] * k, LAMP[1]), 0.02, 3), "y", FRONT - 0.3, FRONT + 0.2) for k in SIDES], box(1.4, 1.6, 0.2, (0, -1.30, 0.34))])
top, lamp_boxes, lamp_lens = cab_roof(0.985, -1.765, SPLIT - 0.035, 2.052, visor=0.05, lamp=0.72)
part("roof", LOOK, top, detail=1.4, sharp=40)
part("lamp_boxes", "plastic_black", lamp_boxes)
part("lamp_lens", "lamp_head", lamp_lens)
part("handles", "plastic_black", cab_bend([box(0.022, 0.110, 0.030, ((HALF + 0.004) * k, -0.490, 1.030), 0.006) for k in SIDES], fine=False))
part("wiper", "plastic_black", [wiper(at_, 0.62 * k, 0.40 * k, 0.34, (0.46 * k, 0.05), (0.38 * k, 0.74)) for k in SIDES])
part("liners", "plastic_black", [m for k in SIDES for m in (arch(FA, k, 0.752, 0.760, 0.010, 0.420), cut(arch(FA, k, 0.752, HALF - 0.075, 0.009, 0.420), arch(FA, k, 0.5, 2.0, 0.001, 0.2)))], detail=0.4)
part("grille_back", "plastic_black", box(0.960, 0.008, 0.160, (0, FRONT + 0.050, 0.810)), detail=0.3)
part("grille", "metal_black", [move(rot(box(0.956, 0.036, 0.008), 35), 0, FRONT + 0.026, 0.752 + 0.029 * i) for i in range(5)], detail=0.6)
part("lamps_box", "plastic_gloss", [soft(box(LAMP[2] - 0.004, 0.040, LAMP[3] - 0.004, (LAMP[0] * k, FRONT + 0.052, LAMP[1])), 0.004) for k in SIDES], detail=0.5)
part("heads", "lamp_head", [cyl(0.056, 0.018, "y", ((0.715 + 0.135 * j) * k, FRONT + 0.0245, LAMP[1]), 24, 0.003) for k in SIDES for j in (0, 1)], detail=0.9)
part("turn_f", "lamp_amber", [box(0.050, 0.014, 0.110, (0.970 * k, FRONT + 0.0265, LAMP[1]), 0.004) for k in SIDES])
part("steps", "metal_galvanised", [soft(box(0.222, STEP[1] - STEP[0] - 0.006, 0.020, ((HALF - 0.117) * k, (STEP[0] + STEP[1]) / 2, STEP[2] + 0.0115)), 0.004) for k in SIDES], detail=0.5)
part("cab_boxes", "plastic_dash", [box(0.340, 0.980, 0.045, (0.901 * k, -1.170, 0.950), 0.010) for k in SIDES] + [box(0.014, 0.980, 0.240, (0.738 * k, -1.170, 0.845)) for k in SIDES], detail=0.5)
part("cab_floor", "plastic_dash", box(1.484, 1.640, 0.040, (0, -1.215, 0.707)), [box(0.330, 0.330, 0.040, (0.900 * k, -0.542, 0.707)) for k in SIDES], detail=0.5)
# The box of each step, with its back and its sides
part("step_box", "plastic_black", [cut(box(0.200, STEP[1] - STEP[0] + 0.024, STEP[3] - STEP[2] + 0.024, ((HALF - 0.150) * k, (STEP[0] + STEP[1]) / 2, (STEP[2] + STEP[3]) / 2)), box(0.300, STEP[1] - STEP[0], STEP[3] - STEP[2], ((HALF - 0.085) * k, (STEP[0] + STEP[1]) / 2, (STEP[2] + STEP[3]) / 2))) for k in SIDES], detail=0.5)
part("hinges", "plastic_black", cab_bend([cyl(0.011, 0.070, "z", ((HALF + 0.004) * k, -1.508, z), 10) for k in SIDES for z in (1.050, 1.930)], fine=False), detail=0.4)
part("marks", "reflect_orange", [box(0.004, 0.090, 0.040, ((HALF + 0.0016) * k, y, 0.420)) for k in SIDES for y in (-1.870, 0.340, 2.500)], detail=0.5)

# --- What is in it
SEAT = 0.360
for x in (SEAT, -SEAT):
    soft_, stand = driver_seat(x, -0.820, 1.020, 0.480, 0.56)
    part("seats", "fabric_seat", soft_, detail=0.6)
    part("seat_base", "plastic_black", stand, box(0.300, 0.300, 0.150, (x, -0.820, 0.802)), detail=0.5)
part("dash", "plastic_dash", soft(prism(fillet([(-2.060, 0.975), (-2.060, 1.095, 0.03), (-1.700, 1.135, 0.06), (-1.620, 1.020, 0.04), (-1.660, 0.975)], segs=3), "x", -0.950, 0.950), 0.010), soft(box(1.420, 0.240, 0.260, (0, -1.820, 0.850)), 0.010), detail=0.7)
part("console", "plastic_black", soft(box(0.130, 0.420, 0.200, (0, -1.160, 0.825)), 0.020, 2), detail=0.5)
part("dash_top", "plastic_dash", soft(move(rot(box(0.340, 0.110, 0.140), 20), SEAT, -1.7050, 1.168), 0.020, 2), detail=0.5)
lever(0, -1.240, 0.920, 0.170)
steering(SEAT, -1.240, 1.350, 36, 0.185, (SEAT, -1.660, 1.040))
instruments(SEAT, -1.6420, 1.185, 20, 0.290, 0.085)
pedals(SEAT, -1.590, 0.865, 2)
radio(-0.180, -1.655, 1.150, 10)
beacons([(0, -0.720, 2.107)], "ribs", 1.0)
heads_ = [mirror_head(1.190 * k, -1.920, 1.600, 0.160, 0.290) for k in SIDES]
part("mirrors", "plastic_black", [a for a, _ in heads_])
part("glass_m", "chrome_mirror", [b for _, b in heads_])
part("mirror_arms", "metal_black", [tube([cab_bend.point(1.090 * k, -1.640, 1.945), (1.110 * k, -1.930, 1.930), (1.190 * k, -1.958, 1.860), (1.190 * k, -1.958, 1.720)], 0.012, 8, 0.05) for k in SIDES])
part("grab", "metal_black", [tube([cab_bend.point((HALF - 0.004) * k, -0.345, z) if z in (1.20, 1.80) else (HALF * 0.985 * k + 0.045 * k - (z - 1.2) * 0.055 * k, -0.345, z) for z in (1.20, 1.21, 1.79, 1.80)], 0.012, 8, 0.03) for k in SIDES], detail=0.5)

# --- Body: one slab of thick plate, its deck, and the hood over the engine
side = [(SPLIT + 0.008, 0.340, 0.03), (SPLIT + 0.008, DECK, 0.03), (BACK - 0.040, DECK, 0.03), (BACK, DECK - 0.040, 0.03), (BACK, 0.340, 0.03)]
body = pillow(fillet(side, segs=4), "x", -HALF, HALF, 0.018, 3)
WELL = (-0.190, 0.240, 0.390, 0.930)   # the two steps to the deck
LOCKER, CORNER, REAR, TAIL = (0.310, 0.830, 0.420, 0.960), (2.010, 2.560, 0.420, 0.960), hole(-0.560, 0.560, 0.740, 0.930, 0.02), (0.880, 0.850, 0.360, 0.130)
body = cut(body, [arch(RA, k, 0.760, 2.0) for k in SIDES], [prism(hole(*WELL), "x", *pair(HALF - 0.260, 2.0, k)) for k in SIDES], [ring(hole(*o, 0.03), 0.007, "x", *pair(HALF - 0.012, 2.0, k)) for k in SIDES for o in (LOCKER, CORNER)],
           prism(REAR, "y", BACK - 0.060, BACK + 0.2), [prism(rect(TAIL[2], TAIL[3], (TAIL[0] * k, TAIL[1]), 0.02, 3), "y", BACK - 0.045, BACK + 0.2) for k in SIDES])
part("body", LOOK, body, detail=2.0)
part("cab_seal", "rubber_seal", [box(0.040, 0.0078, 0.620, (1.070 * k, SPLIT + 0.0040, 0.680)) for k in SIDES], box(2.100, 0.0078, 0.040, (0, SPLIT + 0.0040, 0.960)), detail=0.4)
part("arches", "plastic_black", [arch(RA, k, 0.756, 0.7605, -0.002, 0.402) for k in SIDES], detail=0.4)
part("sill", "paint_dark", [soft(box(0.050, b - a, 0.110, ((HALF - 0.022) * k, (a + b) / 2, 0.330)), 0.010) for k in SIDES for a, b in ((-0.730, 0.870), (1.970, 2.600), (-2.290, -1.830))], detail=0.7)
part("latches", "plastic_black", [soft(box(0.014, 0.090, 0.046, ((HALF + 0.005) * k, y, 0.920)), 0.004) for k in SIDES for y in (0.570, 2.290)], detail=0.5)
part("steps_deck", "metal_galvanised", [soft(box(0.252, WELL[1] - WELL[0] - 0.006, 0.020, ((HALF - 0.132) * k, (WELL[0] + WELL[1]) / 2, z)), 0.004) for k in SIDES for z in (WELL[2] + 0.0115, 0.680)], detail=0.5)
part("step_grip", "metal_black", [box(0.190, 0.016, 0.006, ((HALF - 0.120) * k, y, z)) for k in SIDES for z in (WELL[2] + 0.0240, 0.6925) for y in np.linspace(-0.130, 0.180, 5)] + [box(0.170, 0.016, 0.006, ((HALF - 0.120) * k, y, STEP[2] + 0.0240)) for k in SIDES for y in np.linspace(-0.640, -0.450, 4)], detail=0.4)
# A deck that does not slip: dark sheets with bars across
part("deck_sheet", "trim_black", box(2.120, 0.660, 0.005, (0, 0.050, DECK + 0.0020)), [box(0.290, 2.100, 0.005, (0.935 * k, 1.450, DECK + 0.0020)) for k in SIDES], detail=0.7)
part("deck_bars", "metal_black", [box(0.240, 0.014, 0.006, (0.935 * k, 0.470 + 0.092 * i, DECK + 0.0070)) for k in SIDES for i in range(22)] + [box(0.014, 0.580, 0.006, (-0.720 + 0.096 * i, 0.050, DECK + 0.0070)) for i in range(16)], detail=0.5)
HOOD = [(-0.740, DECK - 0.010, 0), (-0.740, 1.185, 0.03), (-0.665, 1.262, 0.03), (0.665, 1.262, 0.03), (0.740, 1.185, 0.03), (0.740, DECK - 0.010, 0)][::-1]
Y0, Y1 = 0.440, 2.500
hood = bevel(outwards(prism(fillet(HOOD, segs=3), "y", Y0, Y1)), (lambda p, d: (p.y < Y0 + 0.001 or p.y > Y1 - 0.001) and p.z > DECK, 0.022), segs=2, above=40)
VENTS = [(0.560, 1.130), (1.190, 1.760), (1.820, 2.390)]
hood = cut(hood, [prism(hole(a, b, 1.050, 1.170), "x", *pair(0.722, 1.0, k)) for k in SIDES for a, b in VENTS], [ring(hole(*pair(0.012, 0.640, k), a, b, 0.03), 0.007, "z", 1.250, 1.4) for k in SIDES for a, b in ((0.500, 1.440), (1.500, 2.440))], prism(hole(-0.600, 0.600, 1.060, 1.200), "y", Y1 - 0.030, Y1 + 0.2))
part("hood", LOOK, hood, detail=1.6)
part("vents", "metal_black", [move(rot(box(0.026, b - a - 0.004, 0.006), 0, 32 * k), 0.7320 * k, (a + b) / 2, 1.066 + 0.022 * i) for k in SIDES for a, b in VENTS for i in range(5)] + [box(0.004, b - a - 0.002, 0.118, (0.7235 * k, (a + b) / 2, 1.110)) for k in SIDES for a, b in VENTS] + [move(rot(box(1.196, 0.026, 0.006), -32), 0, Y1 - 0.013, 1.078 + 0.022 * i) for i in range(6)] + [box(1.198, 0.004, 0.138, (0, Y1 - 0.0285, 1.130))], detail=0.6)
part("hood_grips", "metal_black", [tube([(0.560 * k, y, 1.258), (0.560 * k, y, 1.298), (0.560 * k, y + 0.140, 1.298), (0.560 * k, y + 0.140, 1.258)], 0.008, 7, 0.015) for k in SIDES for y in (0.900, 1.900)], [cyl(0.014, 0.110, "y", (0.030 * k, y, 1.264), 10) for k in SIDES for y in (0.640, 1.300, 1.640, 2.300)], detail=0.5)
part("grille_rear", "metal_black", [move(rot(box(1.116, 0.036, 0.008), -35), 0, BACK - 0.028, 0.762 + 0.029 * i) for i in range(6)] + [box(0.014, 0.030, 0.184, (x, BACK - 0.030, 0.835)) for x in (-0.28, 0, 0.28)], detail=0.6)
part("grille_rear_back", "plastic_black", box(1.116, 0.006, 0.186, (0, BACK - 0.056, 0.835)), detail=0.3)
part("rails", "metal_black", [tube([(1.060 * k, 0.290, DECK - 0.004), (1.060 * k, 0.290, 1.560), (1.060 * k, 0.800, 1.560), (1.060 * k, 0.800, DECK - 0.004)], 0.017, 10, 0.08) for k in SIDES] + [tube([(1.060 * k, 0.290, 1.290), (1.060 * k, 0.800, 1.290)], 0.013, 8) for k in SIDES] + [cyl(0.036, 0.010, "z", (1.060 * k, y, DECK + 0.005), 14) for k in SIDES for y in (0.290, 0.800)], detail=0.7)

# --- Bumpers: a slab of steel across each end, its stripes, rubber to push with, and the jaws that take a towbar
for name, y, s, stripes in (("front", FRONT, -1, "stripe_yellow_black"), ("back", BACK, 1, "stripe_red_white")):
    plan_ = [(-1.100, y - 0.006 * s), (-1.100, y + 0.070 * s, 0.02), (-0.960, y + 0.150 * s, 0.03), (0.960, y + 0.150 * s, 0.03), (1.100, y + 0.070 * s, 0.02), (1.100, y - 0.006 * s)]
    part("bumper_" + name, "paint_dark", bevel(outwards(prism(fillet(plan_[::s], segs=3), "z", 0.290, 0.660)), (lambda p, d, y=y, s=s: abs(d.z) < 0.1 and (p.y - y) * s > 0.03, 0.012), segs=2, above=40), detail=1.2)
    part("tape_" + name, stripes, [box(0.640, 0.003, 0.130, (0.600 * k, y + 0.1512 * s, 0.570)) for k in SIDES], detail=0.9)
    part("buffers_" + name, "rubber_tyre", [soft(box(0.640, 0.060, 0.110, (0.600 * k, y + 0.176 * s, 0.400)), 0.018, 2) for k in SIDES], detail=0.8)
    part("hitch_" + name, "metal_worn", [soft(box(0.300, 0.200, 0.028, (0, y + 0.240 * s, 0.560 + 0.062 * j)), 0.005) for j in SIDES], [soft(box(0.024, 0.140, 0.300, (0.170 * k, y + 0.215 * s, 0.510)), 0.005) for k in SIDES], detail=0.8)
    part("pin_" + name, "metal_zinc", cyl(0.021, 0.290, "z", (0, y + 0.270 * s, 0.590), 16, 0.004), torus(0.038, 0.007, (0, y + 0.270 * s, 0.768), "x", 16, 6), detail=0.6)
part("lamps_box", "plastic_gloss", [soft(box(TAIL[2] - 0.004, 0.018, TAIL[3] - 0.004, (TAIL[0] * k, BACK - 0.035, TAIL[1])), 0.004) for k in SIDES], detail=0.5)
part("tails", "lamp_tail", [cyl(0.046, 0.016, "y", (0.980 * k, BACK - 0.0190, TAIL[1]), 22, 0.003) for k in SIDES], [cyl(0.046, 0.016, "y", (0.875 * k, BACK - 0.0190, TAIL[1]), 22, 0.003) for k in SIDES])
part("turn_r", "lamp_amber", [cyl(0.046, 0.016, "y", (0.770 * k, BACK - 0.0190, TAIL[1]), 22, 0.003) for k in SIDES])
part("plate", "plastic_plate", box(0.340, 0.006, 0.100, (0.300, BACK + 0.0030, 0.710), 0.002), detail=0.6)

# --- Checks, number, the band that shines at night, and what is carried on the deck
TILE = 0.100
part("checks", "carpaint_black", [box(0.0024, TILE - 0.0006, TILE - 0.0006, ((HALF + 0.0010) * k, 0.370 + TILE * (i + 0.5), 0.450 + TILE * (j + 0.5))) for k in SIDES for i in range(4) for j in range(4) if (i + j) % 2] + [box(0.0024, TILE - 0.0006, TILE - 0.0006, ((HALF + 0.0010) * k, -2.240 + TILE * (i + 0.5), 0.450 + TILE * (j + 0.5))) for k in SIDES for i in range(3) for j in range(4) if (i + j) % 2], detail=0.8, sharp=100)
part("words", "carpaint_black", [move(rot(letters("12", 0.300), z=90 * k), (HALF + 0.0010) * k, 2.285, 0.540) for k in SIDES], detail=1.0)
part("band", "reflect_white", [box(0.0024, 1.380, 0.045, ((HALF + 0.0010) * k, 1.420, 0.985)) for k in SIDES], detail=0.8)
EX = (-0.930, -0.120)
part("extinguisher", "paint_red", turned([(0, 0), (0, 0.062), (0.330, 0.064), (0.380, 0.040), (0.400, 0.020), (0.400, 0)], 20, "z", (*EX, DECK + 0.012)), detail=0.8)
part("extinguisher_top", "metal_black", box(0.030, 0.090, 0.030, (EX[0], EX[1] - 0.010, DECK + 0.423), 0.005), tube([(EX[0], EX[1] + 0.030, DECK + 0.408), (EX[0] + 0.070, EX[1] + 0.060, DECK + 0.328), (EX[0] + 0.072, EX[1] + 0.040, DECK + 0.128)], 0.010, 7, 0.05), torus(0.067, 0.006, (*EX, DECK + 0.208), "z", 18, 5), box(0.140, 0.130, 0.014, (*EX, DECK + 0.0110)), detail=0.4)
part("chocks", "rubber_tyre", [soft(prism([(y - 0.110, DECK + 0.010), (y + 0.110, DECK + 0.010), (y + 0.030, DECK + 0.145), (y - 0.030, DECK + 0.145)], "x", *pair(0.560, 0.800, 1)), 0.008) for y in (-0.140, 0.110)], detail=0.8)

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
