# texture: 4096
# Fire truck of an airport: six wheels, all driven, a wide screen that leans, water cannons on the roof and the bumper, lockers with roller shutters, the engine behind. Metres, Z up, it drives to -Y.
# joined: lining *, door_handle *, console *, cannon_stick *, lamp_w *, guards *, cab_seal *, body *, beacon* *, strobe* *, roof* *, cab body, cab bumper, wheel *, gauges* *, dials* *, needles* *, pedals *, gear* *, radio* *, dash* *, bumper *, shutters* *, lockers *, grips* *, vents *, grille* *, lamp_boxes *, lamp_lens *, wiper *, handles *, words *, band* *, panes seals, mirror_arms *, glass_m mirrors, seat* *, steps *, axles *, hub* *, rim* *, tread* tyre*, turret* *, nozzle* *, ladder *, rails *, hatch* *, tail* *, turn_r *, lamps_box *, heads *, plate* *, chassis *, liners *, cab_floor *, stack *, reel* *, outlets* *, guards *, aerial* *, checks *
from cab import *

FINISHES["carpaint_fire"] = dict(color=(0.62, 0.045, 0.030), rough=0.20)
FINISHES["glass_lens_cab"] = dict(color=(0.11, 0.14, 0.14), rough=0.05, alpha=0.30)  # it waits in its station, so somebody washes it
FA, R1, R2, R, T = -3.100, 1.700, 3.300, 0.680, 1.180   # axles, half the height of a tyre, half the track
AXLES = (FA, R1, R2)
HALF, FRONT, BACK = 1.480, -5.560, 5.560
SPLIT = -2.360                       # where the cab ends and the body starts
LOOK = "carpaint_fire"
soft = lambda m, r=0.008, n=1: bevel(m, (lambda p, d: True, r), segs=n)  # noqa: E731
pair = lambda a, b, k: sorted((a * k, b * k))  # noqa: E731
GLASS = ((-5.545, 1.640), (-5.000, 2.880))   # the screen in the middle, bottom and top

cab_side = [(-5.150, 0.900, 0.10), (-5.420, 1.060, 0.14), (-5.545, 1.420, 0.30), (-5.550, 1.620, 0.06), (-4.960, 2.960, 0.16), (-4.700, 3.090, 0.25), (SPLIT - 0.012, 3.130, 0.05), (SPLIT - 0.012, 0.900, 0.05)]


def cab_how(x, y, z):
    a = np.abs(x) / HALF
    k = table(z, (0.90, 0.985), (1.30, 1.0), (1.75, 1.0), (2.40, 0.970), (3.10, 0.905)) + (1 - table(z, (0.90, 0.985), (1.30, 1.0), (1.75, 1.0), (2.40, 0.970), (3.10, 0.905))) * smooth(y, -3.20, -2.40)
    return x * k * (1 - 0.055 * smooth(y, -4.30, -5.55)), y + 0.340 * a ** 2.8 * smooth(y, -4.10, -5.50), z - 0.045 * a ** 2 * smooth(z, 2.70, 3.10)


section = [(-HALF, 0.620, 0.05), (-HALF, 2.760, 0.10), (-1.200, 3.130, 0.10), (1.200, 3.130, 0.10), (HALF, 2.760, 0.10), (HALF, 0.620, 0.05)][::-1]
arch = lambda y, r, k, x0, x1, z=-0.2: prism([(y + r, z), *[(y + r * cos(a), R + 0.05 + r * 0.93 * sin(a)) for a in np.linspace(0, 180, 29)], (y - r, z)], "x", *pair(x0, x1, k))  # noqa: E731
twin = lambda r, k, x0, x1, z=-0.2: prism([(R2 + r, z), *[(R2 + r * cos(a), R + 0.05 + r * 0.93 * sin(a)) for a in np.linspace(0, 90, 15)], *[(R1 + r * cos(a), R + 0.05 + r * 0.93 * sin(a)) for a in np.linspace(90, 180, 15)], (R1 - r, z)], "x", *pair(x0, x1, k))  # noqa: E731

if LOD:
    if LOD == 2:
        few = Bend(cab_how, x=(-0.9, 0.9), y=(-4.7,), z=(1.64, 2.4))
        red = few(prism([(-5.15, 0.92), (-5.42, 1.06), (-5.55, 1.45), (-5.55, 1.63), (-4.96, 2.96), (-4.70, 3.09), (SPLIT, 3.13), (SPLIT, 0.92), (-2.34, 0.92), (-2.50, 1.38), (-2.85, 1.44), (-3.35, 1.44), (-3.70, 1.38), (-3.87, 0.92)], "x", -HALF, HALF))
        part("red", "paint_red", red, prism([(SPLIT, 0.62), (SPLIT, 2.76), (BACK, 2.76), (BACK, 0.62), (4.08, 0.62), (4.00, 1.20), (3.60, 1.45), (1.40, 1.45), (1.00, 1.20), (0.92, 0.62)], "x", -HALF, HALF), prism([(-HALF, 2.755), (-1.20, 3.13), (1.20, 3.13), (HALF, 2.755)], "y", SPLIT, BACK))
        part("glass", "glass_dark", few([on_slope([(-1.36, 0.05), (1.36, 0.05), (1.34, 1.30), (-1.34, 1.30)], *GLASS, -0.03, 0.006)] + [prism([(-5.10, 1.72), (-3.98, 1.50), (-2.62, 1.72), (-2.62, 2.82), (-4.72, 2.82)], "x", *pair(1.45, 1.484, k)) for k in SIDES]))
        part("steel", "metal_aluminium", [box(0.012, b - a, c, ((HALF + 0.004) * k, (a + b) / 2, z)) for k in SIDES for a, b, c, z in ((-2.16, -1.14, 1.42, 1.72), (-0.98, 0.64, 1.42, 1.72), (1.10, 2.44, 0.86, 2.00), (2.56, 3.90, 0.86, 2.00), (4.16, 5.24, 1.42, 1.72))])
        part("dark", "paint_dark", prism([(-1.42, -5.10), (-1.42, -5.42), (-1.10, -5.80), (1.10, -5.80), (1.42, -5.42), (1.42, -5.10)], "z", 0.60, 1.02), box(1.9, 10.2, 0.34, (0, 0.10, 0.80)), box(2.2, 0.02, 1.16, (0, BACK + 0.005, 1.66)), [box(0.20, 0.12, 0.62, (1.66 * k, -5.20, 2.20)) for k in SIDES], box(2.0, 7.2, 0.02, (0, 1.50, 3.135)))
        part("turret", "metal_galvanised", cyl(0.16, 0.42, "z", (0, -3.60, 3.30), 8), tube([(0, -3.40, 3.52), (0, -4.75, 3.64)], 0.075, 6), tube([(0, -5.66, 1.16), (0, -6.10, 1.24)], 0.05, 5))
        part("tyres", "tyre_road", [cyl(R, 0.50, "x", (T * k, y, R), 16) for k in SIDES for y in AXLES])
        part("rims", "paint_grey", [cyl(0.34, 0.51, "x", (T * k, y, R), 8) for k in SIDES for y in AXLES])
        part("band", "reflect_white", [box(0.006, BACK - SPLIT - 0.1, 0.16, ((HALF + 0.001) * k, (BACK + SPLIT) / 2, 2.60)) for k in SIDES])
        part("tail", "lamp_tail", [box(0.16, 0.02, 0.34, (1.28 * k, BACK + 0.008, 1.20)) for k in SIDES])
        part("red_lamps", "lamp_red", [cyl(0.075, 0.18, "z", (1.02 * k, -4.52, 3.19), 7) for k in SIDES] + [cyl(0.065, 0.17, "z", (1.02 * k, 5.30, 3.23), 7) for k in SIDES])
    else:
        part("red", "paint_red", prism([(-5.50, 0.62), (-5.55, 1.64), (-2.4, 1.64), (-2.4, 3.10), (BACK, 3.10), (BACK, 0.62)], "x", -HALF, HALF))
        part("glass", "glass_dark", prism([(-5.53, 1.64), (-4.90, 3.02), (-2.4, 3.10), (-2.4, 1.64)], "x", -1.40, 1.40))
        part("tyres", "tyre_road", [box(2.98, b - a + 1.15, 1.30, (0, (a + b) / 2, 0.65)) for a, b in ((FA, FA), (R1, R2))])
        part("red_lamps", "lamp_red", box(2.15, 0.14, 0.16, (0, -4.52, 3.18)))
    save()

random.seed(19)
# --- Chassis, axles, wheels
part("chassis", "metal_black", [soft(box(0.090, 10.300, 0.260, (0.430 * k, 0.050, 0.900)), 0.008) for k in SIDES], [box(0.800, 0.120, 0.180, (0, y, 0.900)) for y in (-4.60, -2.20, 0.20, 2.50, 4.90)], box(1.700, 5.400, 0.160, (0, -2.400, 1.050)), detail=0.4)
part("axles", "metal_black", [cyl(0.120, 2.540, "x", (0, y, R), 20) for y in AXLES], [ball(0.255, (0, y, R), 20, (1.15, 0.9, 1)) for y in AXLES], [cyl(0.060, 1.300, "y", (0, y, R + 0.02), 14) for y in (1.00, 2.50)], tube([(0, FA, R + 0.02), (0, 0.50, R + 0.05)], 0.055, 12), [turned([(0, 0), (0, 0.090), (0.060, 0.090), (0.085, 0.062), (0.110, 0.095), (0.150, 0.095), (0.175, 0.062), (0.200, 0.085), (0.240, 0.085), (0.240, 0)], 18, "z", (0.600 * k, y + 0.16, R + 0.040)) for k in SIDES for y in AXLES], [box(0.150, 0.340, 0.060, (0.600 * k, y + 0.10, R + 0.030)) for k in SIDES for y in AXLES], detail=0.5)
where = standing(T, AXLES, R)
part("tyre", "tyre_road", big_tyre(R - 0.026, 0.235, 0.330, 44), at=where, sharp=40)
part("tread", "tyre_road", [m for i in range(30) for k in SIDES for m in [rot(rot(box(0.205, 0.066, 0.032, (0.112 * k, 0, R - 0.0175)), z=12 * k), 12 * i + 3 * k)]], at=where, detail=0.8)
part("rim", "metal_rim", dished_rim(0.330, 0.235, 0.110, 34), at=where)
part("hub", "metal_black", cyl(0.165, 0.095, "x", (0.120, 0, 0), 28, 0.020), cyl(0.085, 0.060, "x", (0.190, 0, 0), 20, 0.014), at=where)
part("nut", "metal_zinc", ring_bolts(0.120, 0.215, 10, 0.016), at=where)

# --- Body: water, foam, pump and engine, in one shell
LOCKERS = [(-2.160, -1.140, 1.010, 2.430), (-0.980, 0.640, 1.010, 2.430), (1.100, 2.440, 1.570, 2.430), (2.560, 3.900, 1.570, 2.430), (4.160, 5.240, 1.010, 2.430)]
hole = lambda a, b, c, d, r=0.035: fillet([(a, c), (b, c), (b, d), (a, d)], r, 3)  # noqa: E731
body = pillow(fillet(section, segs=5), "y", SPLIT, BACK, 0.030, 3)
GRILLE = hole(-0.880, 0.880, 1.120, 2.200, 0.05)
body = cut(body, [twin(0.800, k, 0.870, 2.0) for k in SIDES], [prism(hole(*o), "x", *pair(HALF - 0.055, 2.0, k)) for k in SIDES for o in LOCKERS], prism(GRILLE, "y", BACK - 0.070, BACK + 0.2),
           box(1.960, 7.300, 0.300, (0, 1.500, 3.220), 0.02), [prism(hole(*pair(1.070, 1.330, k), 1.000, 1.420, 0.03), "y", BACK - 0.040, BACK + 0.2) for k in SIDES],
           [ring(hole(a, b, 0.680, 0.960, 0.02), 0.006, "x", *pair(HALF - 0.012, 2.0, k)) for k in SIDES for a, b in ((-2.160, -1.140), (-0.980, 0.640), (4.160, 5.240))],
           [box(0.008, 8.5, 0.006, (HALF * k, 1.60, 2.700)) for k in SIDES])
part("body", LOOK, body, detail=2.0)
part("liners", "plastic_black", [twin(0.798, k, 0.867, 0.8715, 0.622) for k in SIDES], detail=0.4)
part("guards", "rubber_tyre", [box(0.560, 0.014, 0.560, (1.170 * k, R2 + 0.815, 0.560)) for k in SIDES], detail=0.5)
# Roller shutters: slats that hinge on each other, a bar to lift them by, and the frame they run in
slats = []
for a, b, c, d in LOCKERS:
    n = round((d - c - 0.02) / 0.052)
    step_ = (d - c - 0.02) / n
    wave = [p for i in range(n) for z in [c + 0.01 + step_ * i] for p in ((0.0000, z + 0.002), (0.0075, z + 0.007), (0.0075, z + step_ - 0.007), (0.0000, z + step_ - 0.002))]
    for k in SIDES:
        x = HALF - 0.042
        slats.append(outwards(prism([((x + h) * k, z) for h, z in wave] + [((x - 0.010) * k, d - 0.01), ((x - 0.010) * k, c + 0.01)], "y", a + 0.022, b - 0.022)))
part("shutters", "metal_aluminium", slats, detail=1.3, sharp=25)
part("lockers", "metal_galvanised", [m for k in SIDES for a, b, c, d in LOCKERS for m in (*[box(0.050, 0.022, d - c - 0.012, ((HALF - 0.0290) * k, y, (c + d) / 2)) for y in (a + 0.0125, b - 0.0125)], box(0.050, b - a - 0.06, 0.012, ((HALF - 0.0290) * k, (a + b) / 2, c + 0.0070)))], detail=0.6)
part("grips", "plastic_black", [soft(box(0.026, b - a - 0.120, 0.034, ((HALF - 0.022) * k, (a + b) / 2, c + 0.075)), 0.008) for k in SIDES for a, b, c, _ in LOCKERS] + [soft(box(0.018, 0.110, 0.030, ((HALF + 0.004) * k, y, 0.900)), 0.005) for k in SIDES for y in (-1.650, -0.170, 4.700)], detail=0.6)
part("grille_back", "plastic_black", box(1.760, 0.006, 1.080, (0, BACK - 0.066, 1.660)), detail=0.3)
part("grille", "metal_black", [common(move(rot(box(1.80, 0.046, 0.009), -38), 0, BACK - 0.036, 1.150 + 0.046 * i), prism(offset(GRILLE, -0.002), "y", BACK - 0.2, BACK + 0.2)) for i in range(23)] + [box(0.018, 0.040, 1.070, (x, BACK - 0.036, 1.660)) for x in (-0.44, 0, 0.44)], detail=0.6)
part("band", "reflect_white", [box(0.0024, BACK - SPLIT - 0.120, 0.120, ((HALF + 0.0010) * k, (BACK + SPLIT) / 2, 2.590)) for k in SIDES], detail=0.9)
part("band_low", "reflect_white", [box(0.0024, b - a, 0.050, ((HALF + 0.0010) * k, (a + b) / 2, 0.655)) for k in SIDES for a, b in ((-2.28, 0.84), (4.16, 5.48))], detail=0.8)
part("tail_stripes", "stripe_red_white", [box(0.300, 0.0024, 0.960, (1.200 * k, BACK + 0.0010, 2.010)) for k in SIDES], detail=1.1)
part("words", "carpaint_white", [move(rot(letters("FIRE", 0.190), 0, 0, 180), 0.300, BACK + 0.0012, 2.420), move(rot(letters("3", 0.190), 0, 0, 180), 0.820, BACK + 0.0012, 2.420)], detail=0.9)
slope_ = math.degrees(math.atan2(HALF - 1.200, 3.130 - 2.760))
part("words_top", "carpaint_white", [move(rot(rot(letters("AIRPORT FIRE RESCUE", 0.170), -slope_), z=90 * k), 1.3415 * k, 1.400, 2.946) for k in SIDES], detail=0.9)
part("tails_box", "plastic_black", [soft(box(0.255, 0.016, 0.414, (1.200 * k, BACK - 0.030, 1.210)), 0.004) for k in SIDES], detail=0.5)
part("tails", "lamp_tail", [cyl(0.050, 0.016, "y", (1.200 * k, BACK - 0.017, 1.340), 22, 0.004) for k in SIDES])
part("turn_r", "lamp_amber", [cyl(0.050, 0.016, "y", (1.200 * k, BACK - 0.017, 1.210), 22, 0.004) for k in SIDES])
part("lamp_w", "lamp_white", [cyl(0.050, 0.016, "y", (1.200 * k, BACK - 0.017, 1.080), 22, 0.004) for k in SIDES])
part("tail_bumper", "paint_dark", soft(box(2.700, 0.160, 0.200, (0, BACK + 0.060, 0.740)), 0.020, 2), [soft(box(0.060, 0.140, 0.120, (0.260 * k, BACK + 0.190, 0.740)), 0.010) for k in SIDES], cyl(0.022, 0.640, "x", (0, BACK + 0.220, 0.740), 14), detail=0.8)
part("plate", "plastic_plate", box(0.400, 0.008, 0.120, (0, BACK + 0.0035, 0.960), 0.002), detail=0.6)
# The way up, behind
part("ladder", "metal_aluminium", [tube([(-0.560 + 0.200 * k, BACK + 0.012, 0.900), (-0.560 + 0.200 * k, BACK + 0.090, 0.980), (-0.560 + 0.200 * k, BACK + 0.090, 3.250), (-0.560 + 0.200 * k, BACK - 0.120, 3.480), (-0.560 + 0.200 * k, BACK - 0.420, 3.420), (-0.560 + 0.200 * k, BACK - 0.420, 3.125)], 0.019, 10, 0.07) for k in SIDES], [cyl(0.015, 0.400, "x", (-0.560, BACK + 0.090, 1.080 + 0.290 * i), 10) for i in range(8)], [box(0.030, 0.090, 0.030, (-0.560 + 0.200 * k, BACK + 0.040, 2.560)) for k in SIDES], detail=0.7)

# --- On the roof: a walkway between low walls, the lids of the tank, the stack
part("roof_floor", "trim_black", box(1.940, 7.280, 0.004, (0, 1.500, 3.0725)), detail=0.4)
part("hatch", LOOK, [turned([(0, 0), (0, 0.285), (0.055, 0.285), (0.070, 0.272), (0.082, 0.200), (0.090, 0)], 30, "z", (0, y, 3.073)) for y in (-0.600, 1.900)], soft(box(1.100, 0.900, 0.080, (0, 4.200, 3.112)), 0.012, 2), detail=0.9)
part("hatch_lock", "metal_zinc", [move(rot(box(0.420, 0.040, 0.014), z=a), 0, y, 3.168) for y in (-0.600, 1.900) for a in (20, 110)] + [cyl(0.034, 0.040, "z", (0, y, 3.168), 14) for y in (-0.600, 1.900)], detail=0.5)
part("rails", "metal_aluminium", [tube([(1.060 * k, -2.050, 3.126), (1.060 * k, -2.050, 3.300), (1.060 * k, 5.050, 3.300), (1.060 * k, 5.050, 3.126)], 0.017, 9, 0.07) for k in SIDES] + [tube([(1.060 * k, y, 3.126), (1.060 * k, y, 3.300)], 0.014, 8) for k in SIDES for y in (-0.300, 1.500, 3.300)], detail=0.6)
part("stack", "metal_rusty", tube([(0.820, 4.960, 3.060), (0.820, 4.960, 3.330), (0.820, 5.120, 3.460)], 0.062, 16, 0.10), detail=0.8)

# --- Cab
cab_bend = Bend(cab_how, x=(-1.38, -1.20, -0.95, -0.65, -0.33, 0, 0.33, 0.65, 0.95, 1.20, 1.38), y=(-5.45, -5.25, -5.00, -4.70, -4.35, -3.80, -3.20, -2.70), z=(1.30, 1.64, 1.95, 2.40, 2.75, 2.95))
outline = fillet(cab_side, segs=5)
run, rise = GLASS[1][0] - GLASS[0][0], GLASS[1][1] - GLASS[0][1]
at_ = lambda x, s, h: cab_bend.point(x, GLASS[0][0] + s * run / math.hypot(run, rise) - h - 0.006, GLASS[0][1] + s * rise / math.hypot(run, rise))  # noqa: E731
panes = [fillet([(0.030 * k, 1.680), (1.370 * k, 1.680, 0.10), (1.370 * k, 2.850, 0.12), (0.030 * k, 2.850)][::k], 0.04, 4) for k in SIDES]
door = fillet([(-5.020, 1.030, 0.05), (-4.040, 1.030, 0.05), (-4.040, 1.500, 0.10), (-3.860, 1.640, 0.10), (-3.860, 2.960, 0.08), (-4.740, 2.960, 0.10), (-5.110, 1.940, 0.6)], segs=4)
door_glass = fillet([(-5.050, 1.700, 0.06), (-4.300, 1.480, 0.15), (-3.940, 1.640, 0.10), (-3.940, 2.870, 0.07), (-4.700, 2.870, 0.10)], segs=4)
second = fillet([(-3.740, 1.700, 0.07), (-2.560, 1.700, 0.07), (-2.560, 2.870, 0.07), (-3.740, 2.870, 0.07)], segs=4)
cabin(LOOK, outline, -HALF, HALF, cab_bend, front=panes, left=(door_glass, second), right=(door_glass, second), doors=[(k, door) for k in SIDES], cuts=[*[arch(FA, 0.800, k, 0.870, 2.0) for k in SIDES], prism(hole(-0.700, 0.700, 1.130, 1.420), "y", -6.0, -5.30)],
      wipe=[(*at_(0.62 * k, 0.04, 0), 1.05) for k in SIDES], detail=2.0)
for o in scene.collection.objects:
    if o.name.startswith("panes"):
        o.data.materials[0] = finish("glass_lens_cab")
part("cab_seal", "rubber_seal", [box(0.060, 0.030, 1.700, (1.380 * k, SPLIT - 0.006, 1.850)) for k in SIDES], box(2.300, 0.030, 0.060, (0, SPLIT - 0.006, 3.040)), detail=0.4)
# A round shell over the wheel, and the wall behind it
over = lambda k: outwards(loft([[(k * x, FA + r * cos(a), R + 0.05 + 0.93 * r * sin(a)) for x, r in ((0.862, 0.797), (HALF - 0.060, 0.797), (HALF - 0.060, 0.806), (0.862, 0.806))] for a in np.linspace(14, 166, 27)]))  # noqa: E731
part("liners_f", "plastic_black", [m for k in SIDES for m in (arch(FA, 0.806, k, 0.845, 0.862, 0.905), over(k))], detail=0.4)
part("grille_f", "plastic_black", cab_bend([box(1.410, 0.008, 0.300, (0, -5.455, 1.275))] + [move(rot(box(1.408, 0.050, 0.010), 35), 0, -5.482, 1.170 + 0.055 * i) for i in range(5)]), detail=0.6)
part("cab_floor", "plastic_dash", box(2.700, 2.700, 0.040, (0, -3.780, 1.160)), detail=0.5)
part("lining", "plastic_lining", box(2.560, 0.024, 1.800, (0, SPLIT - 0.0740, 2.080), 0.01), detail=0.4)
part("cab_boxes", "plastic_dash", [box(0.530, 1.560, 0.330, (1.130 * k, -3.170, 1.640)) for k in SIDES], detail=0.4)
SEAT = 0.560
for x, y in ((SEAT, -4.180), (-SEAT, -4.180), (0.330, -2.800), (-0.330, -2.800)):
    soft_, stand = driver_seat(x, y, 1.640, 0.500, 0.64)
    part("seats", "fabric_seat", soft_, detail=0.5)
    part("seat_base", "plastic_black", stand, box(0.340, 0.340, 0.330, (x, y, 1.345)), detail=0.4)
part("dash", "plastic_dash", cab_bend(soft(prism(fillet([(-5.440, 1.250), (-5.460, 1.600), (-5.080, 1.640, 0.08), (-4.940, 1.480, 0.06), (-5.080, 1.200)], segs=3), "x", -1.330, 1.330), 0.012)), detail=0.7)
part("dash_top", "plastic_black", soft(move(rot(box(0.420, 0.150, 0.200), 24), SEAT, -5.0650, 1.690), 0.022, 2), soft(move(rot(box(0.300, 0.120, 0.200), 24), 0, -5.0550, 1.690), 0.018, 2), detail=0.5)
part("dash_screen", "plastic_gloss", move(rot(box(0.240, 0.006, 0.150), 24), 0, -4.9975, 1.715), detail=0.5)
steering(SEAT, -4.560, 1.975, 38, 0.215, (SEAT, -5.020, 1.560))
instruments(SEAT, -4.9860, 1.735, 24, 0.330, 0.110)
pedals(SEAT, -4.960, 1.340, 2)
part("console", "plastic_black", soft(box(0.240, 0.620, 0.340, (0, -4.420, 1.350)), 0.025, 2), detail=0.5)
lever(0, -4.300, 1.515, 0.170)
part("cannon_stick", "plastic_black", tube([(0.060, -4.560, 1.510), (0.060, -4.575, 1.640)], 0.014, 8), soft(box(0.038, 0.044, 0.110, (0.060, -4.578, 1.690)), 0.012, 2), detail=0.5)
radio(0.020, -4.960, 1.560, 10)
part("handles", "metal_aluminium", [tube([cab_bend.point(x * k, -3.800, z) for x, z in ((1.470, 1.560), (1.545, 1.590), (1.545, 2.560), (1.470, 2.590))], 0.015, 9, 0.04) for k in SIDES], detail=0.6)
part("door_handle", "plastic_black", cab_bend([box(0.026, 0.130, 0.036, ((HALF + 0.005) * k, -4.180, 1.290), 0.008) for k in SIDES], fine=False), detail=0.5)
part("wiper", "plastic_black", [wiper(at_, 0.30 * k, 0.646 * k, 0.42, (0.60 * k, 0.07), (0.72 * k, 0.98)) for k in SIDES])
part("band_cab", "reflect_white", cab_bend([box(0.0024, 0.940, 0.050, ((HALF + 0.0010) * k, -4.520, 1.075)) for k in SIDES]), detail=0.8)
part("words_cab", "carpaint_white", cab_bend([move(rot(letters("3", 0.260), z=90 * k), (HALF + 0.0012) * k, -4.560, 1.200) for k in SIDES] + [move(letters("FIRE", 0.160), 0, -5.5510, 1.545)], fine=False), detail=0.9)
heads_ = [mirror_head(1.680 * k, -5.230, 2.160, 0.220, 0.460) for k in SIDES] + [mirror_head(1.680 * k, -5.230, 1.790, 0.220, 0.190) for k in SIDES]
part("mirrors", "plastic_black", [a for a, _ in heads_])
part("glass_m", "chrome_mirror", [b for _, b in heads_])
part("mirror_arms", "metal_black", [tube([cab_bend.point(1.440 * k, -4.700, 2.700), (1.560 * k, -5.200, 2.620), (1.680 * k, -5.275, 2.480), (1.680 * k, -5.275, 1.740)], 0.016, 9, 0.06) for k in SIDES])

# --- Bumper with its cannon, lamps and steps
plan_ = [(-1.440, -4.420), (-1.440, -5.420, 0.14), (-1.120, -5.780, 0.16), (1.120, -5.780, 0.16), (1.440, -5.420, 0.14), (1.440, -4.420), (1.330, -4.420), (1.300, -5.000), (-1.300, -5.000), (-1.330, -4.420)]
bumper = bevel(outwards(prism(fillet(plan_, segs=5), "z", 0.600, 0.980)), (lambda p, d: abs(d.z) < 0.1 and p.y < -4.9, 0.030), segs=2, above=40)
bumper = cut(bumper, [prism(hole(*pair(0.560, 1.060, k), 0.700, 0.890, 0.04), "y", -6.0, -5.735) for k in SIDES], [box(0.40, 0.440, 0.130, (1.50 * k, -4.700, 0.790), 0.01) for k in SIDES])
part("bumper", "paint_dark", bumper, detail=1.3)
part("lamps_box", "plastic_gloss", [soft(box(0.492, 0.020, 0.182, (0.810 * k, -5.745, 0.795)), 0.004) for k in SIDES], detail=0.5)
part("heads", "lamp_head", [cyl(0.066, 0.018, "y", ((0.685 + 0.160 * j) * k, -5.760, 0.795), 24, 0.004) for k in SIDES for j in (0, 1)], detail=0.9)
part("turn_f", "lamp_amber", [cyl(0.036, 0.016, "y", (0.985 * k, -5.759, 0.795), 18, 0.003) for k in SIDES])
part("steps", "metal_galvanised", [soft(box(0.120, 0.420, 0.024, (1.385 * k, -4.700, 0.7365)), 0.004) for k in SIDES] + [soft(box(0.200, 0.420, 0.024, (1.380 * k, -4.700, 0.420)), 0.004) for k in SIDES] + [box(0.014, 0.040, 0.200, (1.345 * k, -4.700 + 0.170 * j, 0.510)) for k in SIDES for j in SIDES], detail=0.6)
part("nozzle_base", "metal_galvanised", turned([(0, 0), (0, 0.120), (0.030, 0.120), (0.045, 0.075), (0.120, 0.075), (0.140, 0.095), (0.190, 0.095), (0.200, 0)], 26, "z", (0, -5.560, 0.975)), detail=0.8)
aim = lambda *many, at, up: [(m.transform(Matrix.Translation(at) @ Matrix.Rotation(rad(-up), 4, "X")), m)[1] for m in many]  # noqa: E731
barrel = lambda s, n: [turned([(-0.10 * s, 0), (-0.10 * s, 0.090 * s), (0.06 * s, 0.090 * s), (0.10 * s, 0.062 * s), (n * s, 0.050 * s), (n * s, 0.075 * s), ((n + 0.05) * s, 0.082 * s), ((n + 0.26) * s, 0.092 * s), ((n + 0.27) * s, 0.080 * s), ((n + 0.16) * s, 0.055 * s), ((n + 0.16) * s, 0)], 24, "y")]  # noqa: E731
forward = lambda ms: [rot(m, z=180) for m in ms]  # noqa: E731
part("nozzle", "metal_aluminium", aim(*forward(barrel(0.95, 0.36)), at=(0, -5.580, 1.250), up=-6), detail=1.0)

# --- Cannon on the roof of the cab: a column that turns, an elbow, a long barrel, its two rams and hoses
COL = -3.450
part("turret_base", "metal_galvanised", turned([(0, 0), (0, 0.255), (0.030, 0.255), (0.045, 0.170), (0.150, 0.165), (0.160, 0.195), (0.230, 0.195), (0.240, 0.120), (0.300, 0.110), (0.300, 0)], 32, "z", (0, COL, 3.110)), [cyl(0.012, 0.016, "z", (0.220 * cos(a), COL + 0.220 * sin(a), 3.146), 6) for a in range(0, 360, 45)], detail=0.9)
part("turret_arm", LOOK, soft(box(0.300, 0.240, 0.110, (0, COL, 3.420)), 0.018, 2), [soft(prism(fillet([(COL - 0.100, 3.420), (COL + 0.110, 3.420), (COL + 0.070, 3.640, 0.05), (COL - 0.060, 3.640, 0.05)], segs=3), "x", *pair(0.120, 0.146, k)), 0.005) for k in SIDES], detail=1.0)
part("turret_barrel", "metal_aluminium", aim(*forward(barrel(1.25, 1.02)), at=(0, COL, 3.590), up=-4), detail=1.2)
part("turret_pin", "metal_worn", cyl(0.030, 0.330, "x", (0, COL, 3.590), 16, 0.005), detail=0.5)
part("turret_ram", "chrome_rod", tube([(0.190, COL + 0.040, 3.440), (0.190, COL - 0.420, 3.590)], 0.014, 10), cyl(0.014, 0.160, "x", (0.120, COL - 0.420, 3.590), 10), detail=0.5)
part("turret_case", "paint_dark", tube([(0.190, COL + 0.050, 3.437), (0.190, COL - 0.220, 3.525)], 0.026, 14), box(0.070, 0.060, 0.050, (0.170, COL + 0.040, 3.440), 0.006), detail=0.5)
part("turret_hose", "rubber_seal", tube([(-0.150, COL + 0.070, 3.400), (-0.230, COL + 0.130, 3.450), (-0.210, COL + 0.020, 3.560), (-0.100, COL - 0.020, 3.600)], 0.012, 8, 0.05), detail=0.4)
part("turret_lamp", "plastic_black", soft(box(0.110, 0.090, 0.090, (-0.170, COL - 0.360, 3.585)), 0.012, 2), box(0.080, 0.030, 0.030, (-0.105, COL - 0.350, 3.590)), detail=0.5)
part("turret_lens", "lamp_head", box(0.090, 0.008, 0.070, (-0.170, COL - 0.406, 3.585), 0.003), detail=0.5)
roof_z = lambda x, y: cab_bend.point(x, y, 3.125)[2]  # noqa: E731
beacons([(1.000 * k, -4.450, roof_z(1.0, -4.450) - 0.014) for k in SIDES], "dome", 1.25, "red")
beacons([(1.030 * k, 5.330, 3.134) for k in SIDES], "ribs", 1.05, "red", tag="_r")
part("roof_lamps", "plastic_black", [soft(box(0.190, 0.090, 0.100, (x, -4.560, roof_z(x, -4.560) + 0.050)), 0.010) for x in (-0.60, -0.20, 0.20, 0.60)] + [box(0.060, 0.050, 0.070, (x, -4.545, roof_z(x, -4.560) - 0.018)) for x in (-0.60, -0.20, 0.20, 0.60)], detail=0.5)
part("lamp_lens", "lamp_head", [box(0.164, 0.008, 0.074, (x, -4.606, roof_z(x, -4.560) + 0.050), 0.003) for x in (-0.60, -0.20, 0.20, 0.60)], detail=0.5)
part("aerial", "plastic_black", [turned([(0, 0), (0, 0.030), (0.030, 0.022), (0.060, 0.008), (0.060, 0)], 14, "z", (0.700 * k, -2.700, 3.105)) for k in SIDES] + [cyl(0.0035, 0.700, "z", (0.700 * k, -2.700, 3.500), 6) for k in SIDES], detail=0.3)
save()
