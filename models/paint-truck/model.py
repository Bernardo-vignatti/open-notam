# texture: 4096
# Line-marking truck of an airport: paint in two upright tanks, glass beads in two lying ones, an engine for the air, two seats behind from where the guns are worked, a carriage of guns on each side, and a pointer in front to follow the line. Metres, Z up, it drives to -Y.
# joined: beacon* *, strobe* *, led_* *, bar_a* *, bar_b* *, tread tyre, lamp_cover lamp_box, lamp_back lamp_box, frame frame, wheel wheel, disc disc, mirrors mirrors, fenders cab, dash wheel, door_bars panes, frame ram_foot, frame drum_r, frame drum, drum_r rim_in, stones stones, stones load, mirror_arms visor, springs springs, silencer silencer_arms, side_guard_arms side_guard_arms, wheel *, gauges* *, dials* *, needles* *, pedals *, gear* *, radio* *, door_rest *, seats seats, belts *, buckles *, glove *, grille_mesh grille_mesh, steps tanks, steps steps, hood hood, tank_straps tanks, stack_arms stack, stack_guard stack, visor cab, seals panes, engine_mounts frame, spring_pads springs, deck *, vats *, vat_* *, beads *, bead_* *, lines* *, house *, louvres *, posts *, canopy *, rails *, guns *, carriage *, castor* *, pointer *, pointer_* *, console *, screens *, op_* *, cones cones, cone_feet cones, cone_feet cone_feet, cone_tape cones, bar_* *, boards *, board_arms *, words *, skirt *
from hood import *
from bar import light_bar
from moves import moving

LOOK = "carpaint_white"
DECK, AHEAD, BEHIND = 1.225, -1.330, 4.150     # the top of the deck, and where it begins and ends
ROOF = 3.000
VATS = [(-0.600, "WHITE", "paint_white"), (0.600, "YELLOW", "paint_yellow")]   # one of each paint: where it stands, across
GUNS = 3.780                                   # the middle of the carriages

if LOD:
    near = LOD == 2
    far(LOOK, frame=[box(2.40, BEHIND - AHEAD, 0.10, (0, (AHEAD + BEHIND) / 2, DECK - 0.05)), box(0.55, 0.64, 0.55, (-0.95, -1.12, 0.76)), box(0.25, 0.70, 0.52, (-0.86, -0.28, 0.76)), tube([(0.55, -4.75, 0.66), (0.90, -6.75, 0.50)], 0.035, 4)][:None if near else 1])
    part("vats", "metal_aluminium", [cyl(0.510, 1.36, "z", (x, -0.720, DECK + 0.72), 10) for x, *_ in VATS] if near else [box(2.10, 0.90, 1.36, (0, -0.720, DECK + 0.70))], [cyl(0.330, 1.30, "y", (0.52 * k, 0.620, DECK + 0.50), 8) for k in SIDES if near])
    part("house", LOOK, [box(2.00, 1.10, 1.06, (0, 1.950, DECK + 0.53)), box(2.20, 1.66, 0.07, (0, 3.330, ROOF))] if near else [prism([(AHEAD, 1.12), (AHEAD, 1.70), (2.50, ROOF), (BEHIND, ROOF), (BEHIND, 1.12)], "x", -1.10, 1.10)])
    if near:
        part("posts", "metal_black", [box(0.05, 0.05, ROOF - DECK, (1.04 * k, y, (ROOF + DECK) / 2)) for k in SIDES for y in (2.56, 4.08)] + [box(0.40, 0.90, 0.34, (1.370 * k, GUNS, 0.36)) for k in SIDES] + [box(0.46, 0.44, 0.90, (0.56 * k, 3.16, DECK + 0.55)) for k in SIDES])
        part("boards", "stripe_red_white", box(2.20, 0.012, 0.36, (0, BEHIND + 0.03, 1.50)))
        part("band", "paint_yellow", cyl(0.514, 0.34, "z", (0.600, -0.720, DECK + 0.80), 10))
    part("beacon", "lamp_beacon", box(1.15, 0.26, 0.08, (0, 3.330, ROOF + 0.10)) if near else prism([(3.20, ROOF + 0.04), (3.46, ROOF + 0.04), (3.33, ROOF + 0.16)], "x", -0.58, 0.58), sharp=60 if near else 180)
    save()

moving(12, rolling(), lambda t: {}, spins=rolling())

cab(LOOK, fine=False)
chassis(fine=False)
left_side()
soft = lambda m, r=0.010, n=1: bevel(m, (lambda p, d: True, r), segs=n)  # noqa: E731

# --- Deck: checkered plate on beams, with a rail all along its edge
part("deck", "metal_galvanised", [soft(box(2.400, BEHIND - AHEAD, 0.012, (0, (AHEAD + BEHIND) / 2, DECK - 0.006)), 0.003)], detail=1.4)
part("skirt", LOOK, [soft(box(0.046, BEHIND - AHEAD + 0.02, 0.130, (1.2160 * k, (AHEAD + BEHIND) / 2, DECK - 0.050)), 0.008) for k in SIDES] + [soft(box(2.390, 0.040, 0.130, (0, y, DECK - 0.050)), 0.008) for y in (AHEAD - 0.012, BEHIND + 0.012)])
part("bed_beams", "metal_black", [box(0.10, 5.30, 0.120, (0.42 * k, 1.40, 1.0900)) for k in SIDES] + [box(2.34, 0.070, 0.070, (0, y, DECK - 0.047)) for y in np.arange(-1.15, 4.10, 0.5150)], detail=0.5)
part("side_tape", "reflect_red", [box(0.004, 0.30, 0.050, (1.2410 * k, -1.00 + 1.00 * i, DECK - 0.050)) for k in SIDES for i in range(6)], detail=0.6)

# --- Paint: two tanks of stainless steel, each with its lid, its mixer and a band of its colour
for n, (x, name, colour) in enumerate(VATS):
    up = lambda outline, segs=36: turned(outline, segs, "z", (x, -0.720, DECK))  # noqa: E731, B023
    part(f"vats_{n}", "metal_aluminium", up([(0.085, 0), (0.085, 0.495), (0.100, 0.510), (1.320, 0.510), (1.345, 0.500), (1.420, 0.330), (1.440, 0.150), (1.440, 0)]), [up([(z - 0.018, 0.506), (z - 0.018, 0.522), (z + 0.018, 0.522), (z + 0.018, 0.506)]) for z in (0.330, 1.270)], detail=1.3)
    part(f"vat_band_{n}", colour, up([(0.620, 0.507), (0.620, 0.5125), (0.980, 0.5125), (0.980, 0.507)]))
    curved = letters(name, 0.165, 0.004)
    for v in curved.vertices:  # round the tank, on its outer side
        a = (0 if x > 0 else 180) + math.degrees(v.co.x / 0.514)
        r_ = 0.5135 - v.co.y
        v.co = (x + r_ * cos(a), -0.720 + r_ * sin(a), DECK + 0.800 + v.co.z)
    part(f"vat_words_{n}", "plastic_gloss", curved, detail=0.7, sharp=100)
    part(f"vat_feet_{n}", "metal_black", [box(0.110, 0.110, 0.110, (x + 0.370 * cos(a), -0.720 + 0.370 * sin(a), DECK + 0.050)) for a in (45, 135, 225, 315)], detail=0.5)
    part(f"vat_top_{n}", "metal_black", [cyl(0.190, 0.040, "z", (x, -0.560, DECK + 1.428), 22, 0.006), box(0.200, 0.200, 0.030, (x, -0.930, DECK + 1.425)), cyl(0.070, 0.230, "z", (x, -0.930, DECK + 1.550), 18, 0.016), box(0.090, 0.070, 0.080, (x + 0.095, -0.930, DECK + 1.580))] + [cyl(0.014, 0.060, "z", (x + 0.165 * cos(a), -0.560 + 0.165 * sin(a), DECK + 1.455), 6) for a in range(45, 405, 90)] + [tube([(x - 0.055, -0.560, DECK + 1.440), (x - 0.055, -0.560, DECK + 1.495), (x + 0.055, -0.560, DECK + 1.495), (x + 0.055, -0.560, DECK + 1.440)], 0.009, 6, 0.02)])
    part(f"vat_valves_{n}", "metal_zinc", [cyl(0.038, 0.130, "y", (x, -0.165, DECK + 0.190), 14, 0.006), cyl(0.060, 0.022, "y", (x, -0.200, DECK + 0.190), 14, 0.004), tube([(x, -0.170, DECK + 0.225), (x, -0.170, DECK + 0.275), (x + 0.100, -0.170, DECK + 0.285)], 0.009, 6)], detail=0.5)

# --- Glass beads, blown onto the wet paint so that it shines at night: two lying tanks under pressure
shell = [(-0.680, 0), (-0.665, 0.130), (-0.610, 0.250), (-0.530, 0.322), (-0.480, 0.330), (0.480, 0.330), (0.530, 0.322), (0.610, 0.250), (0.665, 0.130), (0.680, 0)]
part("beads", "paint_grey", [turned(shell, 32, "y", (0.520 * k, 0.620, DECK + 0.500)) for k in SIDES], detail=1.2)
part("bead_cradles", "metal_black", [cut(soft(box(0.560, 0.060, 0.330, (0.520 * k, 0.620 + d, DECK + 0.165)), 0.006), cyl(0.327, 0.2, "y", (0.520 * k, 0.620 + d, DECK + 0.500), 32)) for k in SIDES for d in (-0.340, 0.340)], detail=0.6)
part("bead_tops", "metal_zinc", [m for k in SIDES for m in (cyl(0.095, 0.070, "z", (0.520 * k, 0.620, DECK + 0.850), 20, 0.008), cyl(0.120, 0.020, "z", (0.520 * k, 0.620, DECK + 0.872), 18), cyl(0.020, 0.120, "z", (0.520 * k, 0.330, DECK + 0.865), 10), cyl(0.042, 0.022, "y", (0.520 * k, 0.312, DECK + 0.940), 16, 0.004), box(0.030, 0.030, 0.060, (0.520 * k, 0.330, DECK + 0.935)), cyl(0.030, 0.080, "z", (0.520 * k, 0.880, DECK + 0.855), 12, 0.006))])
part("bead_gauges", "plastic_plate", [cyl(0.034, 0.004, "y", (0.520 * k, 0.2995, DECK + 0.940), 16) for k in SIDES], detail=0.5)

# --- The engine that makes the air, in its house
part("house", LOOK, cut(soft(box(2.000, 1.100, 1.060, (0, 1.950, DECK + 0.530)), 0.030, 3), [prism(rect(0.760, 0.560, (1.950, DECK + 0.620), 0.04, 3), "x", *sorted((k * 0.985, k * 1.1))) for k in SIDES], [box(0.006, 0.020, 0.94, (x, 2.500, DECK + 0.53)) for x in (-0.90, 0, 0.90)], [box(1.80, 0.020, 0.006, (0, 2.500, DECK + z)) for z in (0.06, 1.00)]), detail=1.5)
part("grilles", "plastic_black", [prism(rect(0.758, 0.558, (1.950, DECK + 0.620), 0.04, 3), "x", *sorted((k * 0.972, k * 0.987))) for k in SIDES], detail=0.5)
part("louvres", "plastic_black", [prism([(k * 0.985, z), (k * 1.014, z - 0.038), (k * 1.014, z - 0.028), (k * 0.985, z + 0.012)], "y", 1.580, 2.320) for k in SIDES for z in DECK + np.arange(0.400, 0.890, 0.0970)])
part("pipes", "metal_rusty", tube([(0.62, 1.70, DECK + 1.04), (0.62, 1.70, DECK + 1.38), (0.62, 1.82, DECK + 1.48)], 0.040, 12, 0.08))
part("latches_r", "metal_black", [soft(box(0.090, 0.022, 0.050, (x, 2.506, DECK + 0.56)), 0.006) for x in (-0.12, 0.12)], detail=0.5)

# --- Behind: two seats that look back, each with its console, under a roof
back = lambda m, x, y: (m.transform(Matrix.Translation((x, y, 0)) @ Matrix.Rotation(math.pi, 4, "Z") @ Matrix.Translation((-x, -y, 0))), m)[1]  # noqa: E731
seats, bases = [], []
for k in SIDES:
    # Plain ones, out in the rain.
    a = [soft(box(0.470, 0.460, 0.090, (0.560 * k, 3.120, DECK + 0.480)), 0.026, 2)] + [move(rot(soft(box(0.450, 0.080, 0.400, (0, 0, 0.200)), 0.026, 2), -10), 0.560 * k, 3.345, DECK + 0.560)]
    b = [box(0.360, 0.380, 0.070, (0.560 * k, 3.120, DECK + 0.405))] + [box(0.040, 0.030, 0.260, (0.560 * k + d, 3.362, DECK + 0.520)) for d in (-0.130, 0.130)]
    seats, bases = seats + [back(m, 0.560 * k, 3.120) for m in a], bases + [back(m, 0.560 * k, 3.120) for m in b] + [cyl(0.055, 0.380, "z", (0.560 * k, 3.120, DECK + 0.190), 12), cyl(0.150, 0.016, "z", (0.560 * k, 3.120, DECK + 0.008), 14)]
part("op_seats", "fabric_seat", seats, detail=0.6, sharp=50)
part("op_base", "metal_black", bases, detail=0.5)
part("console", "plastic_black", [m for k in SIDES for m in (soft(prism([(3.700, DECK + 0.70), (3.930, DECK + 0.70), (3.930, DECK + 0.90), (3.740, DECK + 0.80)], "x", 0.560 * k - 0.230, 0.560 * k + 0.230), 0.008), soft(box(0.090, 0.090, 0.700, (0.560 * k, 3.850, DECK + 0.350)), 0.008), tube([(0.560 * k - 0.120, 3.770, DECK + 0.80), (0.560 * k - 0.120, 3.740, DECK + 0.900)], 0.008, 6), ball(0.018, (0.560 * k - 0.120, 3.738, DECK + 0.905), 8))])
part("screens", "plastic_plate", [move(rot(box(0.150, 0.006, 0.100), -62), 0.560 * k + 0.090, 3.8260, DECK + 0.853) for k in SIDES], detail=0.5)
part("posts", "metal_black", [box(0.046, 0.046, ROOF - DECK, (1.040 * k, y, (ROOF + DECK) / 2)) for k in SIDES for y in (2.560, 4.080)] + [box(0.046, 1.500, 0.040, (1.040 * k, 3.320, ROOF - 0.030)) for k in SIDES] + [box(2.06, 0.040, 0.040, (0, y, ROOF - 0.030)) for y in (2.560, 4.080)])
part("canopy", LOOK, soft(box(2.240, 1.700, 0.052, (0, 3.320, ROOF + 0.022)), 0.018, 2), detail=1.1)
part("rails", "paint_yellow", [tube([(1.120 * k, 2.720, DECK - 0.02), (1.120 * k, 2.720, DECK + 1.00), (1.120 * k, 3.920, DECK + 1.00), (1.120 * k, 3.920, DECK - 0.02)], 0.019, 8, 0.10) for k in SIDES] + [cyl(0.016, 1.190, "y", (1.120 * k, 3.320, DECK + 0.52), 8) for k in SIDES] + [tube([(-1.000, 4.112, DECK - 0.02), (-1.000, 4.112, DECK + 0.98), (1.000, 4.112, DECK + 0.98), (1.000, 4.112, DECK - 0.02)], 0.019, 8, 0.10)])
light_bar("plate", (0, 3.330, ROOF + 0.100), lambda x, y: ROOF + 0.048)

# --- Signs behind
part("boards", "stripe_red_white", [box(1.860, 0.010, 0.300, (0, BEHIND + 0.006, DECK + 0.230))], detail=1.1)
part("board_arms", "metal_black", [box(0.050, 0.014, 0.850, (0.560 * k, BEHIND - 0.0055, DECK + 0.440)) for k in SIDES] + [box(1.960, 0.016, 0.030, (0, 4.1385, DECK + 0.520))], detail=0.5)
part("sign_back", "plastic_orange", [soft(box(1.240, 0.016, 0.330, (0, BEHIND + 0.006, DECK + 0.700)), 0.004)], detail=1.1)
part("words", "plastic_gloss", [move(rot(letters("WET PAINT", 0.165, 0.004), z=180), 0, BEHIND + 0.0155, DECK + 0.700)], [move(rot(letters("MARKING", 0.150, 0.004), z=90 * k), 1.0285 * k * 0.9735, 1.950, DECK + 0.190) for k in SIDES], detail=0.7, sharp=100)

# --- The guns: on each side a carriage that runs on the ground, held out by an arm, with three guns for paint and two for beads
carriage, guns, tips, hoses_w, hoses_y, hoses_b, tyres_, forks = [], [], [], [], [], [], [], []
for k in SIDES:
    X = 1.390 * k
    carriage += [box(0.050, 0.940, 0.050, (X + d, GUNS, 0.340)) for d in (-0.170, 0.170)] + [box(0.390, 0.050, 0.050, (X, GUNS + d, 0.340)) for d in (-0.440, -0.150, 0.140, 0.440)]
    carriage += [box(0.050, 0.050, 0.560, (X - 0.170 * k, GUNS + d, 0.620)) for d in (-0.250, 0.250)] + [box(0.700, 0.060, 0.060, (X - 0.500 * k, GUNS + d, 0.880)) for d in (-0.250, 0.250)] + [box(0.060, 0.060, 0.260, (X - 0.820 * k, GUNS + d, 1.000)) for d in (-0.250, 0.250)]
    for d in (-0.440, 0.440):
        for e in (-0.170, 0.170):
            tyres_.append(turned([(-0.026, 0), (-0.026, 0.098), (-0.016, 0.112), (0.016, 0.112), (0.026, 0.098), (0.026, 0)], 12, "x", (X + e, GUNS + d + 0.035, 0.112)))
            forks += [box(0.008, 0.050, 0.210, (X + e + 0.032 * j, GUNS + d + 0.020, 0.205)) for j in SIDES] + [cyl(0.026, 0.030, "z", (X + e, GUNS + d, 0.302), 8)]
    for i, d in enumerate((-0.240, -0.040, 0.150)):
        x, y = X + 0.075 * k, GUNS + d
        guns += [cyl(0.027, 0.200, "z", (x, y, 0.330), 10), box(0.060, 0.060, 0.070, (x, y, 0.420)), cyl(0.016, 0.070, "x", (x - 0.060 * k, y, 0.420), 8), box(0.140, 0.030, 0.024, (x - 0.085 * k, y, 0.362))]
        tips.append(turned([(0, 0), (0, 0.010), (0.030, 0.022), (0.045, 0)], 8, "z", (x, y, 0.190)))
        path = [(x, y, 0.450), (x, y, 0.660), (X - 0.300 * k, y - 0.060, 0.930), (X - 0.560 * k, y - 0.140, 1.120), (X - 0.560 * k, 3.300 - 0.05 * i, 1.140)]
        (hoses_w if (i + (k > 0)) % 2 else hoses_y).append(tube(path, 0.0125, 5, 0.10))
    for d in (0.290, 0.370):
        x, y = X + 0.075 * k, GUNS + d
        guns += [cyl(0.024, 0.150, "z", (x, y, 0.350), 8), box(0.190, 0.026, 0.024, (x - 0.085 * k, y, 0.362))]
        tips.append(turned([(0, 0), (0, 0.040), (0.050, 0.014), (0.090, 0)], 8, "z", (x, y, 0.200)))
        hoses_b.append(tube([(x, y, 0.410), (x, y, 0.620), (X - 0.330 * k, y - 0.060, 0.900), (X - 0.610 * k, y - 0.100, 1.110), (X - 0.610 * k, 3.330, 1.130)], 0.0170, 5, 0.10))
part("carriage", "paint_yellow", carriage)
part("guns", "metal_zinc", guns)
part("gun_tips", "metal_black", tips, detail=0.6)
part("lines_w", "plastic_pale", hoses_w, detail=0.6)
part("lines_y", "plastic_yellow", hoses_y, detail=0.6)
part("lines_b", "rubber_seal", hoses_b, detail=0.6)
part("castors", "rubber_tyre", tyres_, detail=0.6)
part("castor_forks", "metal_zinc", forks, detail=0.5)

# --- The pointer: a long arm in front with a small wheel, which the driver keeps on the line
part("pointer", "paint_yellow", [tube([(0.540, -4.880, 0.700), (0.540, -5.050, 0.700), (0.940, -6.900, 0.560)], 0.027, 10), tube([(0.140, -4.890, 0.700), (0.140, -5.000, 0.700), (0.780, -6.160, 0.616)], 0.018, 8), tube([(0.940, -6.870, 0.565), (0.940, -6.930, 0.430), (0.970, -6.930, 0.120)], 0.018, 8)])
part("pointer_feet", "metal_black", [soft(box(0.110, 0.030, 0.130, (x, -4.875, 0.700)), 0.006) for x in (0.140, 0.540)], detail=0.5)
part("pointer_wheel", "rubber_tyre", [turned([(-0.022, 0), (-0.022, 0.095), (-0.012, 0.112), (0.012, 0.112), (0.022, 0.095), (0.022, 0)], 18, "x", (0.940, -6.930, 0.112))], detail=0.6)
part("pointer_flag", "plastic_orange", [tube([(0.940, -6.900, 0.560), (0.940, -6.900, 1.250)], 0.008, 6), prism([(-6.900, 1.230), (-6.900, 1.030), (-6.650, 1.130)], "x", 0.9375, 0.9425)], detail=0.6)

# --- Cones, for when it stops
where = [(-0.960, 0.050), (-0.960, 1.160)]
part("cones", "plastic_orange", [turned([(DECK + 0.010, 0), (DECK + 0.010, 0.125), (DECK + 0.030, 0.118), (DECK + 0.565 + 0.07 * i, 0.030), (DECK + 0.575 + 0.07 * i, 0.024), (DECK + 0.575 + 0.07 * i, 0)], 18, "z", (x, y, 0)) for i, (x, y) in enumerate(where)])
part("cone_feet", "rubber_seal", [soft(box(0.300, 0.300, 0.030, (x, y, DECK + 0.0155)), 0.005) for x, y in where], detail=0.6)
part("cone_tape", "reflect_white", [turned([(DECK + a, 0.120 - 0.165 * (a - 0.03) - 0.004), (DECK + a, 0.120 - 0.165 * (a - 0.03) + 0.003), (DECK + b, 0.120 - 0.165 * (b - 0.03) + 0.003), (DECK + b, 0.120 - 0.165 * (b - 0.03) - 0.004)], 16, "z", (x, y, 0)) for x, y in where for a, b in ((0.20, 0.30), (0.37, 0.46))], detail=0.6)

# --- The rest of the lorry
rear()
wheels(fine=False)
save()
