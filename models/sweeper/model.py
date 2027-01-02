# texture: 4096
# Airport sweeper on a 6x4 lorry: it brushes the pavement with two discs and a long roller, draws in what lies there, and picks up metal with a magnet behind. Metres, Z up, it drives to -Y.
# joined: beacon* *, strobe* *, led_* *, bar_a* *, bar_b* *, tread tyre, lamp_cover lamp_box, lamp_back lamp_box, frame frame, wheel wheel, disc disc, mirrors mirrors, fenders cab, dash wheel, door_bars panes, frame ram_foot, frame drum_r, frame drum, drum_r rim_in, stones stones, stones load, mirror_arms visor, springs springs, silencer silencer_arms, side_guard_arms side_guard_arms, wheel *, gauges* *, dials* *, needles* *, pedals *, gear* *, radio* *, door_rest *, seats seats, belts *, buckles *, glove *, bristles* *, broom* *, nozzle *, hose *, magnet* *, grilles *, louvres *, band *, words *, hopper hopper, doors *, clamps *, arms *, rungs *, spring_pads springs, rails *, pipes *, boom *, checks *
from lorry import *
from moves import about, moving

HIGH, LOW, HALF = 2.960, 1.120, 1.200          # the hopper: its roof, its floor, and half its width
HOUSE, MIDDLE, END = -1.370, -0.235, 3.700     # the engine that sucks goes from the first to the second, and the hopper from there to the third
DISCS = [(1.030 * k, -1.240) for k in SIDES]   # the brooms that turn flat on the ground
LONG = (0, 0.360, 0.205)                       # and the one that rolls, across

# --- In 12 seconds the discs turn 16 times, and the roller 20. They bring what lies there to the middle
def pose(t):
    return {"disc_l": about((*DISCS[0], 0), "Z", 360 * t / 0.75), "disc_r": about((*DISCS[1], 0), "Z", -360 * t / 0.75), "roll": about(LONG, "X", -360 * t / 0.6)}


if not LOD:
    moving(12, {"disc_l": (None, (*DISCS[0], 0.2)), "disc_r": (None, (*DISCS[1], 0.2)), "roll": (None, LONG), **rolling()}, pose, spins=["disc_l", "disc_r", "roll", *rolling()])

LOOK = "carpaint_yellow"
across = lambda d=0.0, top=HIGH: fillet([(-HALF + d + 0.06, LOW + d, 0.08), (HALF - d - 0.06, LOW + d, 0.08), (HALF - d, LOW + d + 0.42, 0.25), (HALF - d, top - d - 0.13, 0.12), (HALF - d - 0.17, top - d - 0.012, 0.16), (-HALF + d + 0.17, top - d - 0.012, 0.16), (-HALF + d, top - d - 0.13, 0.12), (-HALF + d, LOW + d + 0.42, 0.25)], segs=3)  # noqa: E731

if LOD:
    far(LOOK, tank=(-1.50, -0.72), stack=True, frame=[box(0.55, 0.64, 0.55, (-0.95, -1.12, 0.76)), box(0.25, 0.70, 0.52, (-0.86, -0.28, 0.76))])
    if LOD == 2:
        rough = fillet([(-1.14, LOW), (1.14, LOW), (HALF, LOW + 0.40), (HALF, HIGH - 0.14), (1.03, HIGH), (-1.03, HIGH), (-HALF, HIGH - 0.14), (-HALF, LOW + 0.40)], segs=1)
        part("hopper", LOOK, prism(rough, "y", MIDDLE, 4.02), prism([(x, min(z, 2.77)) for x, z in rough], "y", HOUSE, MIDDLE - 0.03))
        part("grilles", "plastic_black", [box(0.012, 0.74, 0.86, (1.203 * k, -0.80, 2.05)) for k in SIDES], [cyl(0.46, 0.30, "z", (*d, 0.20), 9) for d in DISCS], cyl(0.19, 1.70, "x", LONG, 7), tube([(0.15, 2.9, 3.10), (0.15, 1.2, 3.10), (0.15, 0.4, 3.02)], 0.11, 6))
        part("band", "reflect_white", [box(0.008, 3.60, 0.150, (1.203 * k, 1.78, 1.86)) for k in SIDES])
        part("tail", "stripe_red_white", box(2.16, 0.012, 0.62, (0, 4.03, 1.62)))
        part("beacon_r", "lamp_beacon", [cyl(0.066, 0.17, "z", (1.02 * k, 3.50, 3.03), 7) for k in SIDES])
    else:
        part("hopper", LOOK, box(2.40, 5.35, 1.85, (0, 1.35, 2.03)))
    save()

cab(LOOK, fine=False)
chassis((-1.50, -0.72), fine=False)
left_side()
stack(fine=False)
soft = lambda m, r=0.010, n=1: bevel(m, (lambda p, d: True, r), segs=n)  # noqa: E731

# --- What sucks: an engine with its fan, in a house of its own behind the cab
low_top = HIGH - 0.190
panel = [rect(0.800, 0.900, (-0.800, 2.030), 0.05, 3) for _ in SIDES]
part("house", LOOK, cut(pillow(across(0, low_top), "y", HOUSE, MIDDLE - 0.018, 0.030, 3), [prism(panel[0], "x", *sorted((k * 1.180, k * 1.3))) for k in SIDES]), detail=1.6)
part("grilles", "plastic_black", [prism(offset(panel[0], -0.001), "x", *sorted((k * 1.170, k * 1.184))) for k in SIDES], detail=0.5)
part("louvres", "plastic_black", [prism([(k * 1.182, z), (k * 1.214, z - 0.040), (k * 1.214, z - 0.030), (k * 1.182, z + 0.014)], "y", -1.185, -0.415) for k in SIDES for z in np.arange(1.650, 2.450, 0.1080)])
part("louvre_rim", "metal_black", [bevel(ring(offset(panel[0], 0.022), 0.026, "x", *sorted((k * 1.196, k * 1.216))), (lambda p, d: abs(p.x) > 1.21, 0.005), segs=1, above=40) for k in SIDES])
part("intake_top", "plastic_black", soft(box(0.90, 0.60, 0.120, (0.10, -0.80, low_top + 0.045)), 0.030, 2), [box(0.80, 0.030, 0.020, (0.10, -1.030 + 0.092 * i, low_top + 0.112)) for i in range(6)])
part("pipes", "metal_rusty", tube([(-0.72, -0.62, low_top - 0.03), (-0.72, -0.62, low_top + 0.26), (-0.72, -0.48, low_top + 0.36)], 0.045, 12, 0.10))

# --- The hopper, and the door behind, which hangs from above
part("hopper", LOOK, pillow(across(), "y", MIDDLE, END, 0.040, 3), detail=2.2)
part("hopper_ribs", LOOK, [bevel(prism([(k * 1.190, LOW + 0.46), (k * 1.226, LOW + 0.49), (k * 1.226, HIGH - 0.24), (k * 1.190, HIGH - 0.21)], "y", y - 0.035, y + 0.035), (lambda p, d: abs(p.x) > 1.22, 0.010), segs=1) for k in SIDES for y in (0.02, 1.24, 2.46, 3.56)])
door = [(x * 0.995, z) for x, z in across()]
part("doors", LOOK, pillow(door, "y", END + 0.016, END + 0.120, 0.034, 3), [soft(box(0.085, 0.060, 1.45, (x, END + 0.142, 2.02)), 0.014) for x in (-0.86, 0.86)], [soft(box(1.72, 0.055, 0.085, (0, END + 0.140, z)), 0.014) for z in (1.345, 2.660)], detail=1.5)
part("door_seal", "rubber_seal", prism(offset(door, -0.020), "y", END - 0.004, END + 0.020), detail=0.4)
part("clamps", "metal_zinc", [m for k in SIDES for m in (cyl(0.032, 0.150, "x", (0.62 * k, END + 0.060, HIGH + 0.018), 14), soft(box(0.040, 0.23, 0.060, (0.59 * k, END - 0.010, HIGH + 0.008)), 0.008), soft(box(0.060, 0.150, 0.070, (0.70 * k, END + 0.070, LOW - 0.010)), 0.010), soft(box(0.040, 0.050, 0.120, (0.70 * k, END + 0.155, LOW + 0.035)), 0.008))])
part("door_rams", "chrome_rod", [tube([(1.2450 * k, 2.72, 2.560), (1.2450 * k, 3.74, 2.720)], 0.020, 10) for k in SIDES])
part("door_barrels", "metal_black", [tube([(1.2450 * k, 2.560, 2.535), (1.2450 * k, 3.300, 2.651)], 0.033, 12) for k in SIDES] + [soft(box(0.085, 0.100, 0.100, (1.2400 * k, y, z)), 0.012) for k in SIDES for y, z in ((2.545, 2.530), (3.765, 2.722))], detail=0.6)
part("tail", "stripe_red_white", [box(1.60, 0.006, 0.520, (0, END + 0.121, 1.690))], detail=1.2)
part("drain", "metal_galvanised", [cyl(0.062, 0.14, "y", (0.30, END + 0.160, 1.215), 18, 0.010), cyl(0.080, 0.025, "y", (0.30, END + 0.235, 1.215), 18, 0.006), tube([(0.30, END + 0.250, 1.215), (0.30, END + 0.262, 1.330)], 0.009, 8)])
side_door = rect(0.620, 0.640, (0.640, 2.300), 0.06, 3)
part("hatches", LOOK, [pillow(side_door, "x", *sorted((k * 1.194, k * 1.222)), 0.008, 2) for k in SIDES])
part("hatch_locks", "metal_black", [m for k in SIDES for m in (soft(box(0.030, 0.100, 0.034, (1.232 * k, 0.865, 2.300)), 0.008), *[cyl(0.013, 0.090, "z", (1.226 * k, 0.345, 2.300 + 0.200 * j), 8) for j in SIDES])], detail=0.6)
part("sight", "glass_dark", [prism(circle(0.095, (1.860, 2.400), 22), "x", *sorted((k * 1.190, k * 1.208))) for k in SIDES], detail=0.5)
part("sight_rim", "metal_black", [ring(circle(0.120, (1.860, 2.400), 22), 0.028, "x", *sorted((k * 1.190, k * 1.216))) for k in SIDES], detail=0.5)
part("band", "reflect_white", [box(0.004, 3.820, 0.150, (1.2010 * k, 1.735, 1.880)) for k in SIDES], detail=0.8)
TILE = 0.1500
part("checks", "carpaint_black", [box(0.0045, TILE - 0.0006, TILE - 0.0006, (1.2012 * k, -0.090 + TILE * i, 1.728 - TILE * j)) for k in SIDES for i in range(25) for j in (0, 1) if (i + j) % 2], detail=0.8, sharp=100)
part("words", "plastic_gloss", [move(rot(letters(text, tall, 0.003), z=90 * k), 1.2015 * k, y, z) for k in SIDES for text, tall, y, z in (("SWEEPER", 0.150, 3.010, 2.120), ("02", 0.230, 3.010, 2.480))], detail=0.8, sharp=100)
rows = np.arange(1.30, 2.95, 0.290)
part("rungs", "metal_galvanised", [tube([(-0.740 + 0.150 * j, END + 0.235, 0.98), (-0.740 + 0.150 * j, END + 0.235, 3.02), (-0.740 + 0.150 * j, END + 0.02, 3.16), (-0.740 + 0.150 * j, END - 0.24, 3.00), (-0.740 + 0.150 * j, END - 0.24, 2.930)], 0.013, 6, 0.08) for j in SIDES] + [cyl(0.011, 0.300, "x", (-0.740, END + 0.235, z), 6) for z in rows] + [tube([(-0.740 + 0.150 * j, END + 0.235, z), (-0.740 + 0.150 * j, END + 0.112, z)], 0.010, 6) for j in SIDES for z in (1.345, 2.660)], detail=0.7)

# --- On the roof: a hose on a boom, for what lies where the lorry does not go
ribbed = lambda path, r, n: [tube(path, r, 12, 0.25)] + [torus(r + 0.002, 0.0085, tuple(Vector(path[0]).lerp(Vector(path[1]), (i + 0.5) / n)), "y", 12, 4) for i in range(n)]  # noqa: E731
part("hose_top", "plastic_black", ribbed([(0.20, 3.45, 3.150), (0.20, 0.75, 3.150), (0.20, 0.42, 3.060), (0.20, 0.42, 2.930)], 0.100, 9))
part("boom", "metal_black", [box(0.060, 2.60, 0.050, (0.20, 2.10, 3.020))] + [box(0.300, 0.050, 0.085, (0.20, y, 2.985)) for y in (1.10, 2.10, 3.10)] + [torus(0.118, 0.010, (0.20, y, 3.150), "y", 12, 4) for y in (1.10, 2.10, 3.10)] + [cyl(0.145, 0.045, "z", (0.20, 0.42, 2.960), 18, 0.008)])
part("hose_mouth", "metal_aluminium", cut(turned([(0, 0), (0, 0.108), (0.03, 0.112), (0.24, 0.128), (0.24, 0)], 18, "y", (0.20, 3.43, 3.150)), cyl(0.114, 0.3, "y", (0.20, 3.68, 3.150), 18)), detail=0.6)
beacons([(0.920 * k, 3.420, HIGH + 0.012) for k in SIDES], "dome", tag="_r")
part("lamp_feet", "metal_black", [soft(box(0.170, 0.170, 0.050, (0.920 * k, 3.420, HIGH + 0.004)), 0.010) for k in SIDES], detail=0.4)
part("work_lamps", "metal_black", [soft(box(0.130, 0.070, 0.095, (1.000 * k, END + 0.175, 2.790)), 0.012) for k in SIDES] + [box(0.040, 0.100, 0.030, (1.000 * k, END + 0.130, 2.735)) for k in SIDES], detail=0.5)
part("work_lens", "lamp_white", [box(0.108, 0.008, 0.074, (1.000 * k, END + 0.2125, 2.790), 0.004) for k in SIDES], detail=0.5)

# --- The brooms. The tufts are bent by the ground, each a little in its own way
random.seed(5)
for (x, y), k, joint in zip(DISCS, SIDES, ("disc_l", "disc_r")):
    tufts = []
    for row, (r0, r1, n) in enumerate(((0.165, 0.330, 12), (0.225, 0.455, 20))):
        for i in range(n):
            a, lag = 360 * (i + 0.5 * row) / n, random.uniform(6, 15) * k
            wide = 360 / n * 0.46
            out = r1 * random.uniform(0.96, 1.03)
            at = lambda r, t, z: (x + r * cos(t), y + r * sin(t), z)  # noqa: E731, B023
            tufts.append(outwards(loft([[at(r0 - 0.010, a - wide * 0.9, 0.262), at(r0 + 0.012, a - wide * 0.9, 0.262), at(r0 + 0.012, a + wide * 0.9, 0.262), at(r0 - 0.010, a + wide * 0.9, 0.262)], [at(r0 + 0.58 * (out - r0) - 0.016, a - lag * 0.4 - wide, 0.120), at(r0 + 0.58 * (out - r0) + 0.014, a - lag * 0.4 - wide, 0.128), at(r0 + 0.58 * (out - r0) + 0.014, a - lag * 0.4 + wide, 0.128), at(r0 + 0.58 * (out - r0) - 0.016, a - lag * 0.4 + wide, 0.120)], [at(out - 0.030, a - lag - wide * 1.05, 0.004), at(out, a - lag - wide * 1.05, 0.012), at(out, a - lag + wide * 1.05, 0.012), at(out - 0.030, a - lag + wide * 1.05, 0.004)]])))
    part(f"bristles_{joint}", "plastic_orange", tufts, sharp=80, moves=joint, detail=0.8)
    part(f"broom_{joint}", "metal_black", [turned([(0.258, 0), (0.258, 0.245), (0.276, 0.245), (0.284, 0.120), (0.330, 0.085), (0.330, 0)], 24, "z", (x, y, 0))] + [cyl(0.011, 0.016, "z", (x + 0.170 * cos(a), y + 0.170 * sin(a), 0.286), 5) for a in range(0, 360, 90)], moves=joint)
part("arms", "metal_black", [m for (x, y), k in zip(DISCS, SIDES) for m in (cyl(0.072, 0.110, "z", (x, y, 0.386), 18, 0.010), soft(box(0.58, 0.085, 0.050, (x - 0.250 * k, y, 0.405)), 0.008), soft(box(0.085, 0.100, 0.400, (x - 0.530 * k, y, 0.590)), 0.008), tube([(x - 0.11 * k, y + 0.040, 0.420), (x - 0.11 * k, y + 0.20, 0.50), (x - 0.53 * k, y + 0.20, 0.72), (x - 0.53 * k, y + 0.045, 0.74)], 0.013, 8, 0.06))])
teeth, turns = 13, 9
roll = loft([[(LONG[0] + x, LONG[1] + r * cos(a + 70 * x), LONG[2] + r * sin(a + 70 * x)) for i in range(2 * teeth) for a, r in ((180 * i / teeth, 0.200 if i % 2 else 0.140),)] for x in np.linspace(-0.860, 0.860, turns)])
part("bristles_roll", "plastic_orange", outwards(roll), sharp=75, moves="roll")
part("broom_roll", "metal_black", [cyl(0.120, 0.026, "x", (LONG[0] + 0.873 * k, *LONG[1:]), 20) for k in SIDES], [cyl(0.032, 0.080, "x", (LONG[0] + 0.920 * k, *LONG[1:]), 14) for k in SIDES], moves="roll")
part("roll_arms", "metal_black", [soft(prism([(0.290, 0.130), (0.430, 0.130), (0.430, 0.330), (0.200, 0.505), (0.080, 0.505), (0.080, 0.435), (0.290, 0.300)], "x", *sorted((k * 0.957, k * 0.980))), 0.003) for k in SIDES] + [soft(box(0.56, 0.090, 0.070, (0.690 * k, 0.135, 0.470)), 0.008) for k in SIDES] + [soft(box(0.070, 0.090, 0.320, (0.450 * k, 0.135, 0.650)), 0.006) for k in SIDES] + [prism([(LONG[1] + 0.225 * cos(a), LONG[2] + 0.225 * sin(a)) for a in np.linspace(28, 150, 9)] + [(LONG[1] + 0.213 * cos(a), LONG[2] + 0.213 * sin(a)) for a in np.linspace(150, 28, 9)], "x", -0.972, 0.972)], detail=0.7)

# --- The mouth that draws it in, on small wheels, with its hose up to the hopper
part("nozzle", LOOK, soft(outwards(loft([[(0.975 + u * w, -0.420 + v * d, z) for u, v in rect(2, 2, r=0.30, segs=3)] for w, d, z in ((0.255, 0.215, 0.050), (0.255, 0.215, 0.150), (0.150, 0.150, 0.330), (0.124, 0.124, 0.400))])), 0.004))
part("nozzle_skirt", "rubber_seal", outwards(loft([[(0.975 + u * w, -0.420 + v * d, z) for u, v in rect(2, 2, r=0.30, segs=3)] for w, d, z in ((0.262, 0.222, 0.012), (0.262, 0.222, 0.075))])), detail=0.5)
part("hose", "plastic_black", [cyl(0.112, 0.740, "z", (0.975, -0.420, 0.765), 14)] + [torus(0.114, 0.0095, (0.975, -0.420, 0.480 + 0.133 * i), "z", 12, 4) for i in range(5)])
part("nozzle_arm", "metal_black", [soft(box(0.34, 0.060, 0.060, (0.640, -0.420, 0.300)), 0.008), soft(box(0.070, 0.070, 0.500, (0.435, -0.420, 0.530)), 0.008)] + [cyl(0.060, 0.045, "x", (1.265, y, 0.062), 16, 0.008) for y in (-0.560, -0.280)] + [box(0.050, 0.030, 0.140, (1.2250, y, 0.120)) for y in (-0.560, -0.280)], detail=0.6)

# --- In front a bar that wets the dust, and behind a magnet for screws and wires
part("spray", "metal_galvanised", [cyl(0.022, 2.10, "x", (0, -3.620, 0.345), 12)] + [cyl(0.015, 0.050, "z", (0.32 * i, -3.620, 0.312), 6) for i in range(-3, 4)] + [box(0.040, 0.040, 0.120, (0.62 * k, -3.610, 0.412)) for k in SIDES])
part("magnet", "stripe_yellow_black", soft(box(2.20, 0.120, 0.105, (0, 3.860, 0.205)), 0.010), detail=0.8)
part("magnet_arms", "metal_black", [soft(box(0.040, 0.060, 0.560, (0.440 * k, 3.860, 0.520)), 0.006) for k in SIDES] + [tube([(0.90 * k, 3.860, 0.255), (0.90 * k, 3.900, 0.520)], 0.009, 6) for k in SIDES], detail=0.5)

# --- The rest of the lorry
rear()
part("spring_pads", "metal_black", [box(0.08, 0.10, 0.095, (0.515 * k, y, 0.738)) for k in SIDES for y in AXLES[1:]] + [box(0.20, 0.12, 0.030, (0.680, -1.560, 1.013))], detail=0.4)
part("bed_beams", "metal_black", [box(0.10, 5.00, 0.100, (0.42 * k, 1.16, 1.079)) for k in SIDES] + [box(2.10, 0.070, 0.050, (0, y, 1.105)) for y in (-1.20, -0.45, 0.70, 1.90, 3.10, 3.60)], detail=0.5)
part("side_marks", "lamp_amber", [box(0.022, 0.100, 0.040, (1.2060 * k, y, 1.990)) for k in SIDES for y in (0.64, 1.85, 3.05)], detail=0.5)
wheels(fine=False)
save()
