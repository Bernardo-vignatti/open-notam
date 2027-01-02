# texture: 4096
# Tractor of the airport with a rotary mower behind it, 3 m wide, for the grass beside runways and taxiways: glass cab, beacon and chequered flag, chain guards so that no stone flies out. Metres, Z up, it drives to -Y.
# joined: fender_arms cab, frame cab, engine hood, stack stack, axles *_f, beacon* *, strobe* *, roof cab, fenders cab, fenders fender_arms, frame engine, axles engine, axles axles, hub_f rim_f, rim_r hub_r, stack hood, steps *, wheel *, gauges* *, dials* *, needles* *, pedals *, gear* *, radio* *, door_rest *, dash *, sticks *, weights *, links *, hitch *, shaft* *, deck *, deck_ribs *, gearbox* *, skirts *, chains *, arms_m *, caster* *, tail* *, tread* tyre*, flag_* *, glass_m mirrors, mirror_arms *, seat* *, heads nose_lamps, vents *, tank *, chassis *, lamp_boxes *, lamp_lens *, wiper *, handles *, checks *, words *, guard* *, panes seals
from cab import *
from moves import about, moving

FA, RA, RF, RR, TF, TR = -1.420, 0.950, 0.520, 0.800, 0.800, 0.965   # axles, how high they are, half the tracks
CW, CA, CB = 0.262, 2.060, 3.560                 # the mower: top of its deck's edge, and where it starts and ends
HALF = 1.500
LOOK = "carpaint_yellow"
soft = lambda m, r=0.008, n=1: bevel(m, (lambda p, d: True, r), segs=n)  # noqa: E731


def cab_how(x, y, z):
    a = np.abs(x) / 0.72
    k = table(z, (1.00, 0.90), (1.35, 0.985), (1.75, 1.0), (2.10, 0.985), (2.62, 0.915))
    return x * k, y + 0.10 * a ** 2.5 * smooth(y, 0.10, -0.45) - 0.07 * a ** 2.5 * smooth(y, 0.70, 1.20), z - 0.030 * a ** 2 * smooth(z, 2.35, 2.62)


def hood_how(x, y, z):
    a = np.abs(x) / 0.335
    k = table(z, (0.80, 0.955), (1.15, 1.0), (1.38, 0.975), (1.56, 0.86)) * (1 - 0.10 * smooth(y, -1.45, -2.16))
    return x * k, y + 0.085 * a ** 2.3 * smooth(y, -1.60, -2.15), z - 0.030 * a ** 2 * smooth(z, 1.15, 1.50)


cab_side = [(-0.400, 1.010, 0.06), (-0.470, 1.450, 0.3), (-0.425, 2.080, 0.7), (-0.305, 2.520, 0.14), (-0.10, 2.610, 0.2), (0.860, 2.620, 0.12), (1.080, 2.520, 0.10), (1.200, 1.800, 0.5), (1.130, 1.300, 0.2), (0.620, 1.010, 0.10)]
hood_side = [(-0.420, 0.900, 0.05), (-0.420, 1.570, 0.07), (-1.150, 1.535, 0.5), (-1.860, 1.405, 0.35), (-2.130, 1.215, 0.18), (-2.185, 0.960, 0.16), (-2.110, 0.820, 0.07), (-1.10, 0.820, 0.07)]
arc = lambda r, a, b, n=18: circle(r, (RA, RR), n, a, b)  # noqa: E731
deck_plan = [(-HALF, CA + 0.16), (-HALF + 0.22, CA), (HALF - 0.22, CA), (HALF, CA + 0.16), (HALF, CB - 0.20), (HALF - 0.30, CB), (-HALF + 0.30, CB), (-HALF, CB - 0.20)]

if LOD:
    if LOD == 2:
        few = Bend(cab_how, x=(-0.4, 0.4), z=(1.6, 2.2))
        part("yellow", "paint_yellow", Bend(hood_how, x=(-0.2, 0.2), y=(-1.8,))(prism([p[:2] for p in hood_side], "x", -0.335, 0.335)), [prism(circle(0.93, (RA, RR), 7, 15, 168) + circle(0.885, (RA, RR), 7, 15, 168)[::-1], "x", *sorted((0.73 * k, 1.20 * k))) for k in SIDES], prism(rect(1.42, 1.62, (0, 0.33), 0.12, 1), "z", 2.60, 2.70),
             prism(deck_plan, "z", CW - 0.10, CW + 0.03), box(2.9, 0.10, 0.11, (0, 2.50, CW + 0.07)))
        part("glass", "glass_dark", few(prism([(-0.46, 1.38), (-0.425, 2.08), (-0.30, 2.58), (0.98, 2.60), (1.20, 1.80), (1.13, 1.38)], "x", -0.71, 0.71)))
        part("dark", "paint_dark", few(prism([(-0.40, 1.01), (-0.46, 1.39), (1.13, 1.39), (1.13, 1.30), (0.62, 1.01)], "x", -0.715, 0.715)), box(0.44, 2.6, 0.42, (0, -0.55, 0.72)), box(0.52, 0.16, 0.34, (0, -2.33, 0.76)), box(0.34, 0.75, 0.40, (0, 1.05, 0.75)), [tube([(0.30 * k, 1.25, 0.60), (0.42 * k, 2.15, 0.42)], 0.04, 4) for k in SIDES], tube([(0, 1.3, 1.05), (0, 2.55, 0.62)], 0.035, 4),
             box(2.96, 0.02, 0.17, (0, CA - 0.01, 0.13)), box(2.5, 0.02, 0.17, (0, CB + 0.01, 0.13)), cyl(0.045, 1.0, "z", (-0.43, -0.52, 2.0), 6), [box(0.36, 0.34, 0.24, (x, 2.80, CW + 0.15)) for x in (-0.98, 0, 0.98)], [box(0.14, 0.05, 0.25, (0.98 * k, -0.52, 2.1)) for k in SIDES])
        part("tyres", "rubber_tyre", [cyl(RR, 0.47, "x", (TR * k, RA, RR), 16) for k in SIDES], [cyl(RF, 0.33, "x", (TF * k, FA, RF), 13) for k in SIDES], [cyl(0.23, 0.17, "x", (x, 3.98, 0.23), 8) for x in (-1.25, -0.45, 0.45, 1.25)])
        part("rims", "paint_white", [cyl(0.45, 0.48, "x", (TR * k, RA, RR), 10) for k in SIDES], [cyl(0.28, 0.34, "x", (TF * k, FA, RF), 8) for k in SIDES])
        part("tail", "stripe_red_white", [box(0.28, 0.01, 0.28, (1.20 * k, CB + 0.03, 0.62)) for k in SIDES])
        part("beacon", "lamp_beacon", cyl(0.060, 0.16, "z", (0.38, 0.86, 2.80), 7))
    else:
        part("yellow", "paint_yellow", prism([(-2.18, 0.5), (-2.10, 1.25), (-0.42, 1.56), (-0.42, 0.5)], "x", -0.32, 0.32), box(1.42, 1.62, 0.09, (0, 0.33, 2.66)), prism([(CA, 0.05), (CA, 0.30), (CB, 0.30), (CB, 0.05)], "x", -HALF, HALF))
        part("glass", "glass_dark", box(1.38, 1.5, 1.5, (0, 0.35, 1.87)))
        part("tyres", "rubber_tyre", prism([(0.15, 0), (0.15, 1.0), (0.6, 1.58), (1.3, 1.58), (1.75, 1.0), (1.75, 0)], "x", -1.11, 1.11), prism([(-1.94, 0), (-1.94, 0.8), (-1.6, 1.03), (-1.2, 1.03), (-0.9, 0.8), (-0.9, 0)], "x", -0.96, 0.96))
        part("beacon", "lamp_beacon", box(0.13, 0.13, 0.17, (0.38, 0.86, 2.80)))
    save()

random.seed(21)
# --- It only rolls: what it does is in src/shared/notam/acts.ts. The shaft to the mower turns, and the deck trembles on its wheels
EVERY = 12.0
SHAFT = ((0, 1.330, 0.660), (0, 2.480, 0.560))
WAY_ = Vector(SHAFT[1]) - Vector(SHAFT[0])
LEAN = math.degrees(math.atan2(WAY_.z, WAY_.y))
CAST = [(x, 3.980, 0.230) for x in (-1.250, -0.450, 0.450, 1.250)]


def pose(t):
    turn_ = about(SHAFT[0], "X", LEAN) @ about(SHAFT[0], "Y", 360 * 22 * t / EVERY) @ about(SHAFT[0], "X", -LEAN)
    shake = about((0, CA, 0.5), "X", 0.22 * sin(360 * 7 * t / EVERY) + 0.12 * sin(360 * 17 * t / EVERY)) @ about((0, 3, 0.25), "Y", 0.16 * sin(360 * 11 * t / EVERY))
    return dict(shaft=turn_, deck=shake)


moving(EVERY, dict(shaft=(None, SHAFT[0]), deck=(None, (0, CA, 0.5)), wheel_l=(None, (TF, FA, RF)), wheel_r=(None, (-TF, FA, RF)), wheels_1=(None, (0, RA, RR))), pose, spins=["shaft", "wheel_l", "wheel_r", "wheels_1"])

# --- Frame, axles, wheels
part("engine", "metal_black", soft(box(0.400, 1.150, 0.330, (0, -1.260, 0.660)), 0.035, 2), soft(box(0.380, 1.150, 0.400, (0, -0.140, 0.740)), 0.060, 2), soft(box(0.460, 0.560, 0.520, (0, 0.900, 0.800)), 0.070, 2), detail=0.6)
part("frame", "paint_dark", [soft(box(0.045, 1.700, 0.150, (0.235 * k, -1.420, 0.640)), 0.006) for k in SIDES], box(0.520, 0.090, 0.260, (0, -2.200, 0.690), 0.012), [box(0.600, 0.100, 0.082, (0, y, 0.973), 0.008) for y in (-0.250, 0.380)], [box(0.300, 0.050, 0.060, (0.400 * k, y, 0.984)) for k in SIDES for y in (-0.120, 0.130)], detail=0.7)
part("axles", "metal_black", cyl(0.115, 2.100, "x", (0, RA, RR), 22), [cyl(0.170, 0.100, "x", (0.330 * k, RA, RR), 24, 0.012) for k in SIDES], soft(box(1.240, 0.130, 0.130, (0, FA, RF)), 0.022, 2), ball(0.150, (0.06, FA, RF), 18, (1.2, 0.9, 1)), cyl(0.050, 0.420, "y", (0, FA, RF + 0.060), 16), [cyl(0.060, 0.240, "z", (0.615 * k, FA, RF), 18, 0.008) for k in SIDES], [cyl(0.075, 0.260, "x", (0.745 * k, FA, RF), 18, 0.008) for k in SIDES], detail=0.6)
part("steering_ram", "chrome_rod", [cyl(0.015, 0.300, "x", (0.420 * k, FA + 0.125, RF), 12) for k in SIDES], detail=0.5)
part("steering_case", "paint_dark", cyl(0.032, 0.560, "x", (0, FA + 0.125, RF), 16, 0.006), [box(0.050, 0.110, 0.050, (0.575 * k, FA + 0.085, RF), 0.008) for k in SIDES], detail=0.5)
rear_, fore = standing(TR, (RA,), RR), standing(TF, (FA,), RF)
side_of_ = lambda ms: ["wheel_l" if m.translation.x > 0 else "wheel_r" for m in ms]  # noqa: E731
part("tyre_r", "rubber_tyre", big_tyre(0.765, 0.225, 0.450, 44), at=rear_, moves=["wheels_1"] * 2, sharp=40)
part("tread_r", "rubber_tyre", chevrons(0.765, 0.225, 22, 0.038, 0.062), at=rear_, moves=["wheels_1"] * 2, detail=0.9)
part("rim_r", "paint_white", dished_rim(0.450, 0.225, 0.120, 36), at=rear_, moves=["wheels_1"] * 2)
part("hub_r", "paint_dark", cyl(0.150, 0.080, "x", (0.110, 0, 0), 28, 0.020), cyl(0.062, 0.040, "x", (0.165, 0, 0), 18, 0.010), [box(0.030, 0.085, 0.050, (0.150, 0.405 * cos(a), 0.405 * sin(a)), 0.006) for a in range(0, 360, 45)], at=rear_, moves=["wheels_1"] * 2)
part("nut_r", "metal_zinc", ring_bolts(0.118, 0.185, 8, 0.015), at=rear_, moves=["wheels_1"] * 2)
part("tyre_f", "rubber_tyre", big_tyre(0.490, 0.158, 0.280, 38), at=fore, moves=side_of_(fore), sharp=40)
part("tread_f", "rubber_tyre", chevrons(0.490, 0.158, 18, 0.032, 0.050), at=fore, moves=side_of_(fore), detail=0.9)
part("rim_f", "paint_white", dished_rim(0.280, 0.158, 0.075, 30), at=fore, moves=side_of_(fore))
part("hub_f", "paint_dark", cyl(0.105, 0.090, "x", (0.085, 0, 0), 24, 0.018), cyl(0.050, 0.030, "x", (0.140, 0, 0), 16, 0.006), at=fore, moves=side_of_(fore))
part("nut_f", "metal_zinc", ring_bolts(0.096, 0.130, 8, 0.013), at=fore, moves=side_of_(fore))

# --- Weights in front, tank and steps
part("weights", "paint_dark", [soft(prism(fillet([(-2.245, 0.600), (-2.395, 0.610, 0.03), (-2.420, 0.900, 0.03), (-2.330, 0.965, 0.03), (-2.245, 0.930)], segs=3), "x", x - 0.030, x + 0.030), 0.006) for x in np.linspace(-0.245, 0.245, 8)], detail=0.9)
part("tank", "plastic_black", [pillow(fillet([(-0.380, 0.560, 0.06), (0.250, 0.560, 0.08), (0.200, 0.960, 0.05), (-0.380, 0.960, 0.05)], segs=4), "x", *sorted((0.300 * k, 0.560 * k)), 0.030, 3) for k in SIDES], cyl(0.045, 0.050, "z", (0.480, -0.290, 0.975), 18, 0.008))
part("steps", "metal_black", [soft(box(0.290, 0.300, 0.024, (0.690 * k, -0.130, z)), 0.005) for k in SIDES for z in (0.480, 0.740)] + [soft(box(0.022, 0.026, 0.520, (0.820 * k, -0.130 + 0.140 * j, 0.725)), 0.004) for k in SIDES for j in SIDES] + [box(0.270, 0.026, 0.026, (0.690 * k, -0.130 + 0.140 * j, 0.960)) for k in SIDES for j in SIDES], detail=0.7)
part("step_grip", "metal_galvanised", [box(0.200, 0.018, 0.007, (0.700 * k, -0.245 + 0.058 * i, z + 0.0155)) for k in SIDES for z in (0.480, 0.740) for i in range(5)], detail=0.5)

# --- Hood: one piece that opens at the front, with its grilles and lamps
hood_bend = Bend(hood_how, x=(-0.28, -0.15, 0, 0.15, 0.28), y=(-1.2, -1.5, -1.75, -1.95, -2.08), z=(0.95, 1.15, 1.28, 1.38, 1.48))
side_vent = fillet([(-1.900, 0.900, 0.04), (-0.900, 0.900, 0.04), (-0.900, 1.240, 0.04), (-1.740, 1.170, 0.08)], segs=4)
nose_vent = fillet([(-0.215, 0.880, 0.03), (0.215, 0.880, 0.03), (0.235, 1.100, 0.03), (-0.235, 1.100, 0.03)], segs=3)
lamp = fillet([(0.060, 1.135, 0.02), (0.262, 1.120, 0.03), (0.250, 1.215, 0.03), (0.070, 1.235, 0.02)], segs=3)
lamps_ = [lamp, [(-x, z) for x, z in lamp[::-1]]]
hood = pillow(fillet(hood_side, segs=4), "x", -0.335, 0.335, 0.036, 5)
hood = cut(hood, [prism(side_vent, "x", *sorted((k * 0.315, k * 0.45))) for k in SIDES], prism(nose_vent, "y", -2.4, -2.135), [prism(o, "y", -2.4, -2.075) for o in lamps_], [ring(offset(fillet([(-2.02, 0.865), (-0.480, 0.865), (-0.480, 1.330), (-2.02, 1.190)], 0.04, 3), 0), 0.006, "x", *sorted((k * 0.327, k * 0.45))) for k in SIDES])
part("hood", LOOK, hood_bend(hood), detail=1.9)
part("vent_back", "plastic_black", hood_bend([prism(offset(side_vent, 0.002), "x", *sorted((k * 0.306, k * 0.318))) for k in SIDES] + [prism(offset(nose_vent, 0.002), "y", -2.140, -2.126)]), detail=0.4)
part("vents", "plastic_gloss", hood_bend([common(move(rot(box(0.022, 1.3, 0.006), 0, 38 * k), k * 0.322, -1.45, 0.915 + 0.030 * i), prism(offset(side_vent, -0.002), "x", *sorted((k * 0.3, k * 0.5)))) for k in SIDES for i in range(11)] + [common(move(rot(box(0.8, 0.022, 0.006), 38), 0, -2.150, 0.895 + 0.030 * i), prism(offset(nose_vent, -0.002), "y", -2.3, -1.9)) for i in range(7)]), detail=0.6)
part("nose_lamps", "plastic_gloss", hood_bend([prism(offset(o, -0.001), "y", -2.082, -2.070) for o in lamps_]), detail=0.6)
part("heads", "lamp_head", hood_bend([cyl(0.034, 0.014, "y", (x * k, -2.088, 1.176), 18) for x in (0.112, 0.196) for k in SIDES]))
part("words", "carpaint_black", hood_bend([move(rot(letters("GROUNDS 21", 0.080), z=90 * k), 0.3365 * k, -1.080, 1.375) for k in SIDES], fine=False), detail=0.8)
part("stack", "metal_black", tube([(-0.430, -0.560, 0.900), (-0.430, -0.560, 2.420), (-0.430, -0.480, 2.560)], 0.032, 14, 0.06), cyl(0.060, 0.620, "z", (-0.430, -0.560, 1.560), 18, 0.015), box(0.120, 0.060, 0.050, (-0.370, -0.560, 1.060)))
part("stack_guard", "metal_aluminium", cut(pipe(0.0780, 0.0725, 0.560, "z", (-0.430, -0.560, 1.560), 20), [box(0.3, 0.050, 0.030, (-0.430, -0.560, 1.330 + 0.062 * i)) for i in range(8)]), [box(0.022, 0.018, 0.050, (-0.430 + 0.0665 * k, -0.560, 1.560 + 0.20 * j)) for k in SIDES for j in SIDES])

# --- Cab
cab_bend = Bend(cab_how, x=(-0.64, -0.46, -0.23, 0, 0.23, 0.46, 0.64), y=(-0.4, -0.25, -0.05, 0.15, 0.70, 0.90, 1.08), z=(1.2, 1.5, 1.75, 2.0, 2.2, 2.4, 2.52))
outline = fillet(cab_side, segs=5)
at_ = lambda x, s, h: cab_bend.point(x, float(np.interp(1.45 + s, (1.45, 1.75, 2.08, 2.52), (-0.470, -0.455, -0.425, -0.305))) - h - 0.010, 1.45 + s)  # noqa: E731
front = fillet([(-0.640, 1.420, 0.06), (0.640, 1.420, 0.06), (0.640, 2.500, 0.09), (-0.640, 2.500, 0.09)], segs=4)
behind = fillet([(-0.600, 1.560, 0.06), (0.600, 1.560, 0.06), (0.600, 2.450, 0.08), (-0.600, 2.450, 0.08)], segs=4)
door = fillet([(-0.345, 1.060, 0.05), (0.140, 1.060, 0.12), (0.520, 1.500, 0.14), (0.560, 2.515, 0.05), (-0.225, 2.505, 0.08), (-0.380, 2.060, 0.4), (-0.415, 1.460, 0.2)], segs=4)
door_glass = fillet([(-0.305, 1.120, 0.05), (0.120, 1.120, 0.10), (0.480, 1.530, 0.12), (0.510, 2.460, 0.05), (-0.205, 2.450, 0.08), (-0.350, 2.040, 0.4), (-0.375, 1.460, 0.2)], segs=4)
quarter = fillet([(0.640, 1.620, 0.06), (1.100, 1.620, 0.06), (1.135, 1.820, 0.4), (1.025, 2.440, 0.06), (0.650, 2.460, 0.05)], segs=4)
cabin("paint_dark", outline, -0.72, 0.72, cab_bend, front=(front,), back=(behind,), left=(door_glass, quarter), right=(door_glass, quarter), doors=[(k, door) for k in SIDES], wipe=[(*at_(0.10, 0.04, 0), 0.82)], detail=1.5)
top, lamp_boxes, lamp_lens = cab_roof(0.640, -0.250, 1.060, 2.630, lamp=0.43)
part("roof", LOOK, top, detail=1.3, sharp=40)
part("lamp_boxes", "plastic_black", lamp_boxes)
part("lamp_lens", "lamp_head", lamp_lens)
part("handles", "plastic_black", cab_bend([box(0.022, 0.095, 0.028, (0.722 * k, 0.420, 1.600), 0.006) for k in SIDES], fine=False))
part("wiper", "plastic_black", wiper(at_, 0.10, 0.06, 0.34, (0.05, 0.10), (-0.02, 0.72)))
part("cab_floor", "plastic_dash", cab_bend(box(1.180, 0.980, 0.030, (0, 0.130, 1.085)), fine=False), prism([(0.500, 1.095), (0.650, 1.095), (1.040, 1.330), (1.040, 1.395), (0.500, 1.395)], "x", -0.450, 0.450), detail=0.5)
soft_, stand = driver_seat(0, 0.420, 1.560, 0.480)
part("seats", "fabric_seat", soft_, detail=0.6)
part("seat_base", "plastic_black", stand, box(0.320, 0.320, 0.390, (0, 0.420, 1.290)), [soft(box(0.085, 0.300, 0.060, (-0.310, 0.380, 1.730)), 0.015), box(0.070, 0.080, 0.620, (-0.310, 0.460, 1.400))], detail=0.5)
part("dash", "plastic_dash", soft(box(0.420, 0.170, 0.300, (0, -0.255, 1.540)), 0.035, 2), tube([(0, -0.260, 1.420), (0, -0.300, 1.095)], 0.060, 12), detail=0.6)
steering(0, -0.040, 1.830, 34, 0.190, (0, -0.210, 1.600))
instruments(0, -0.1660, 1.660, 12, 0.290, 0.080)
pedals(0, -0.235, 1.210, 3)
radio(0.300, -0.195, 2.440)
part("radio_arm", "metal_black", box(0.030, 0.030, 0.160, (0.300, -0.220, 2.510)), detail=0.3)
part("sticks", "plastic_black", [tube([(-0.310, 0.270 + 0.055 * i, 1.745), (-0.310, 0.262 + 0.055 * i, 1.800)], 0.006, 6) for i in range(3)], [ball(0.016, (-0.310, 0.260 + 0.055 * i, 1.812), 8) for i in range(3)], detail=0.4)
beacons([(0.380, 0.860, 2.690)], "ribs", 1.0)
heads_ = [mirror_head(1.000 * k, -0.520, 2.100, 0.180, 0.300) for k in SIDES]
part("mirrors", "plastic_black", [a for a, _ in heads_])
part("glass_m", "chrome_mirror", [b for _, b in heads_])
part("mirror_arms", "metal_black", [tube([cab_bend.point(0.700 * k, -0.300, 2.240), (0.900 * k, -0.560, 2.330), (1.000 * k, -0.560, 2.220)], 0.012, 8, 0.05) for k in SIDES])

# --- Mudguards over the big wheels, with checks and lamps
part("fenders", LOOK, [bevel(prism(arc(0.905, 14, 168) + arc(0.887, 14, 168)[::-1], "x", *sorted((0.726 * k, 1.205 * k))), (lambda p, d: abs(p.x) > 1.19, 0.006), segs=1, above=40) for k in SIDES], [prism(arc(0.913, 14, 168) + arc(0.862, 14, 168)[::-1], "x", *sorted((1.193 * k, 1.213 * k))) for k in SIDES], detail=1.5)
cell = lambda r, a0, a1, x: prism(circle(r + 0.0012, (RA, RR), 5, a0, a1) + circle(r - 0.001, (RA, RR), 5, a0, a1)[::-1], "x", *x)  # noqa: E731
part("checks", "carpaint_black", [cell(0.905, 44 + 8 * i, 51.9 + 8 * i, sorted(((0.935 + 0.120 * j) * k, (1.054 + 0.120 * j) * k))) for k in SIDES for i in range(10) for j in range(2) if (i + j) % 2], detail=0.8, sharp=60)
part("fender_arms", "metal_black", [box(0.160, 0.060, 0.060, (0.690 * k, y, z)) for k in SIDES for y, z in ((0.560, 1.600), (1.150, 1.655))], detail=0.4)
part("tails_box", "plastic_black", [soft(box(0.190, 0.060, 0.100, (1.060 * k, 1.720, 1.235)), 0.010) for k in SIDES] + [box(0.050, 0.100, 0.050, (1.060 * k, 1.690, 1.190)) for k in SIDES], detail=0.7)
part("tails", "lamp_tail", [box(0.080, 0.010, 0.075, (1.010 * k, 1.752, 1.235), 0.003) for k in SIDES])
part("turn_r", "lamp_amber", [box(0.070, 0.010, 0.075, (1.105 * k, 1.752, 1.235), 0.003) for k in SIDES])

# --- The flag of vehicles on a manoeuvring area
POLE = (-0.480, 0.940)
part("flag_pole", "metal_aluminium", cyl(0.0095, 1.080, "z", (*POLE, 3.170), 10), cyl(0.026, 0.050, "z", (*POLE, 2.690), 14, 0.006))
cloth = flag(lambda u, v: (POLE[0] + 0.030 * sin(300 * u + 40 * v) * u, POLE[1] + 0.008 + 0.560 * u, 3.690 - 0.500 * v - 0.075 * u**2), 5, 5)
for look, name, which in (("fabric_orange", "flag_a", 0), ("fabric_paper", "flag_b", 1)):
    part(name, look, cloth[which], detail=0.9, sharp=70)

# --- Hitch: two links, the top link, and the guarded shaft that drives the mower
part("links", "paint_dark", [tube([(0.275 * k, 1.110, 0.600), (0.400 * k, 2.010, 0.440)], 0.028, 10) for k in SIDES] + [tube([(0.335 * k, 1.620, 0.510), (0.300 * k, 1.460, 1.090)], 0.016, 8) for k in SIDES] + [soft(box(0.060, 0.380, 0.060, (0.280 * k, 1.300, 1.090)), 0.010) for k in SIDES] + [cyl(0.032, 0.640, "x", (0, 1.170, 1.080), 14), cyl(0.024, 0.620, "x", (0, 1.110, 0.600), 12), cyl(0.014, 0.124, "x", (0, 2.085, 0.930), 10)], tube([(0, 1.170, 0.980), (0, 2.090, 0.930)], 0.022, 10), [cyl(0.036, 0.260, "y", (0, 1.650, 0.955), 12)], detail=0.8)
part("hitch", "metal_black", [soft(box(0.060, 0.090, 0.180, (0.400 * k, 2.030, 0.450)), 0.008) for k in SIDES] + [soft(prism(fillet([(CA - 0.02, 0.420), (CA + 0.060, 0.420), (CA + 0.100, 0.960, 0.02), (CA + 0.010, 0.960, 0.02)], segs=2), "x", x - 0.010, x + 0.010), 0.003) for x in (-0.045, 0.045)] + [tube([(0.330 * k, CA + 0.050, 0.330), (0.055 * k, CA + 0.050, 0.900)], 0.022, 8) for k in SIDES] + [tube([(0.060 * k, CA + 0.080, 0.900), (0.150 * k, 3.300, 0.340)], 0.018, 8) for k in SIDES], detail=0.7, moves="deck")
lay_ = lambda m: (m.transform(Matrix.Translation(SHAFT[0]) @ Matrix.Rotation(rad(LEAN), 4, "X")), m)[1]  # noqa: E731
long = WAY_.length
part("shaft", "metal_zinc", [lay_(cyl(0.026, long, "y", (0, long / 2, 0), 8))], [lay_(soft(box(0.090, 0.040, 0.030, (0, y, 0)), 0.006)) for y in (0.045, long - 0.045)], [lay_(soft(box(0.030, 0.040, 0.090, (0, y, 0)), 0.006)) for y in (0.085, long - 0.085)], moves="shaft", detail=0.7)
part("shaft_guard", "plastic_yellow", [lay_(turned([(0.120, 0.034), (0.120, 0.072), (0.190, 0.050), (0.190, 0.034)], 18, "y"))], [lay_(pipe(0.041, 0.034, long - 0.36, "y", (0, long / 2, 0), 16))], [lay_(turned([(long - 0.120, 0.034), (long - 0.120, 0.072), (long - 0.190, 0.050), (long - 0.190, 0.034)], 18, "y"))], detail=0.8, moves="shaft")
part("shaft_mount", "metal_black", [cyl(0.082, 0.100, "y", (0, 1.215, 0.672), 20, 0.010), cyl(0.060, 0.120, "y", (0, 1.290, 0.664), 18, 0.008)], detail=0.5)

# --- Mower: a deck on four wheels that follow, a gearbox over each pair of blades, chains all round
carried_by("deck")
part("deck", LOOK, bevel(prism(deck_plan, "z", CW - 0.006, CW + 0.006), (lambda p, d: p.z > CW, 0.003), segs=1), [soft(box(0.012, CB - CA - 0.380, 0.190, ((HALF - 0.008) * k, (CA + CB) / 2 - 0.020, CW - 0.090)), 0.003) for k in SIDES], detail=1.8)
ribs = [box(2 * HALF - 0.50, 0.060, 0.065, (0, y, CW + 0.036)) for y in (CA + 0.080, CB - 0.090)] + [box(2 * HALF - 0.08, 0.070, 0.075, (0, 2.480, CW + 0.041))] + [box(0.060, CB - CA - 0.16, 0.060, (x, (CA + CB) / 2, CW + 0.034)) for x in (-1.430, -0.500, 0.500, 1.430)]
part("deck_ribs", LOOK, [soft(m, 0.007) for m in ribs], detail=1.1)
part("skirts", "metal_black", [box(2 * HALF - 0.46, 0.012, 0.085, (0, CA + 0.004, CW - 0.035)), box(2 * HALF - 0.62, 0.012, 0.085, (0, CB - 0.004, CW - 0.035))] + [tube([(-HALF + 0.24, y, CW - 0.085), (HALF - 0.24, y, CW - 0.085)], 0.0075, 6) for y in (CA - 0.006,)] + [tube([(-HALF + 0.32, CB + 0.006, CW - 0.085), (HALF - 0.32, CB + 0.006, CW - 0.085)], 0.0075, 6)], detail=0.6)
link_ = lambda x, y, z, a: move(rot(torus(0.0125, 0.0036, (0, 0, 0), "y", 6, 3), z=a), x, y, z)  # noqa: E731
chains = []
for y, edge in ((CA - 0.006, HALF - 0.26), (CB + 0.006, HALF - 0.34)):
    for i in range(int(2 * edge / 0.072)):
        x = -edge + 0.036 + 0.072 * i
        chains += [link_(x + 0.0015 * random.uniform(-1, 1), y + 0.006 * random.uniform(-1, 1) * j / 6, CW - 0.097 - 0.0195 * j, 90 * (j % 2)) for j in range(5)]
part("chains", "metal_zinc", chains, detail=0.3, sharp=80)
part("gearbox", "paint_dark", [m for x in (-0.980, 0, 0.980) for m in (turned([(0, 0), (0, 0.150), (0.030, 0.150), (0.050, 0.105), (0.190, 0.095), (0.215, 0.070), (0.215, 0)], 22, "z", (x, 2.800, CW + 0.004)), soft(box(0.150, 0.190, 0.120, (x, 2.800, CW + 0.160)), 0.022, 2), *[cyl(0.011, 0.016, "z", (x + 0.128 * cos(a), 2.800 + 0.128 * sin(a), CW + 0.040), 6) for a in range(30, 390, 60)])], detail=0.8)
part("gearbox_bars", "paint_dark", [cyl(0.042, 0.790, "x", (0.490 * k, 2.800, CW + 0.165), 14) for k in SIDES] + [cyl(0.046, 0.260, "y", (0, 2.580, CW + 0.180), 16), turned([(0, 0.050), (0, 0.082), (0.120, 0.090), (0.120, 0.050)], 18, "y", (0, 2.400, 0.560))] + [tube([(0, 2.450, 0.560), (0, 2.560, CW + 0.190)], 0.030, 10)], detail=0.7)
part("arms_m", LOOK, [soft(prism(fillet([(CB - 0.300, CW + 0.060), (CB - 0.300, CW + 0.130, 0.02), (CB + 0.160, CW + 0.265, 0.04), (CB + 0.420, CW + 0.265, 0.02), (CB + 0.420, CW + 0.205), (CB + 0.180, CW + 0.205, 0.04), (CB - 0.240, CW + 0.060)], segs=3), "x", x - 0.032, x + 0.032), 0.006) for x, *_ in CAST], detail=0.9)
part("caster_forks", "paint_dark", [cyl(0.030, 0.100, "z", (x, y, CW + 0.240), 14, 0.005) for x, y, _ in CAST] + [soft(box(0.240, 0.090, 0.016, (x, y, 0.482)), 0.003) for x, y, _ in CAST] + [soft(box(0.014, 0.075, 0.290, (x + 0.112 * k, y, 0.345)), 0.003) for x, y, _ in CAST for k in SIDES], detail=0.6)
part("caster_tyres", "rubber_tyre", [turned([(-0.080, 0.130), (-0.084, 0.190), (-0.070, 0.222), (-0.035, 0.230), (0.035, 0.230), (0.070, 0.222), (0.084, 0.190), (0.080, 0.130)], 26, "x", p) for p in CAST], sharp=45, detail=0.8)
part("caster_rims", "paint_white", [cyl(0.131, 0.120, "x", p, 20, 0.012) for p in CAST] + [cyl(0.026, 0.262, "x", p, 12) for p in CAST], detail=0.6)
part("tail_plates", "stripe_red_white", [soft(box(0.280, 0.006, 0.280, (1.200 * k, CB - 0.040, 0.620)), 0.002) for k in SIDES], detail=1.0)
part("tail_posts", "metal_galvanised", [soft(box(0.040, 0.020, 0.430, (1.200 * k, CB - 0.053, 0.500)), 0.004) for k in SIDES], detail=0.5)
part("words_m", "carpaint_black", move(rot(letters("KEEP CLEAR", 0.075), 0, 0, 180), 0, CB - 0.0560, CW + 0.0360), detail=0.6)
carried_by(None)
save()
