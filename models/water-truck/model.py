# texture: 4096
# Water truck, 6x4, with a hood: a steel tank of some 15,000 litres, two heads behind and two under the front bumper that wet the earth of a site so that it makes no dust, a hose on a reel and a walkway on top. Metres, Z up, it drives to -Y.
# in the air: water* veil*
# joined: water* *, veil* *, fill tank, beacon* *, strobe* *, led_* *, bar_a* *, bar_b* *, tread tyre, lamp_cover lamp_box, lamp_back lamp_box, frame frame, wheel wheel, disc disc, mirrors mirrors, fenders cab, dash wheel, door_bars panes, frame drum_r, frame drum, drum_r rim_in, stones stones, stones load, mirror_arms visor, springs springs, silencer silencer_arms, side_guard_arms side_guard_arms, wheel *, gauges* *, dials* *, needles* *, pedals *, gear* *, radio* *, door_rest *, seats seats, belts *, buckles *, glove *, grille_mesh grille_mesh, steps tanks, steps steps, lamp_feet *, hood hood, tank_straps tanks, stack_arms stack, stack_guard stack, visor cab, gate gate, posts body, body rails, board_ties board, seals panes, engine_mounts frame, spring_pads springs, frame ram_ears, ram ram, ram stage*, stage* stage*, ram_ears ram, ram_ears stage*, ram_ears bed_beams, ram_ears ram_ears, runs* *, run_lumps* *, load *, stones *, water* *, pump* *, rails rails, ladder ladder, fill fill, fill_mouth *, gauge* *, hatch* *, nozzle* *, reel* reel*, tail_frame tail, front_arms bumper, walk hatch*
from hood import *
from moves import about, grown, moving, smoothly

LOOK = "carpaint_white"
LOW, HIGH, HALF, A, B = 1.235, 2.665, 1.170, -1.190, 3.560   # the tank: its floor, its top, half its width, and where it starts and ends
MID = (LOW + HIGH) / 2
tank = rect(2 * HALF, HIGH - LOW, (0, MID), 0.560, 9)
soft = lambda m, r=0.010, n=1: bevel(m, (lambda p, d: True, r), segs=n)  # noqa: E731
FINISHES["glass_lens_water"] = dict(color=(0.86, 0.90, 0.92), rough=0.15, alpha=0.38)
FINISHES["glass_lens_mist"] = dict(color=(0.84, 0.88, 0.90), rough=0.50, alpha=0.15)
BACK, UNDER = [(0.780 * k, 4.175, 0.800) for k in SIDES], [(0.560 * k, -4.700, 0.440) for k in SIDES]   # where the water comes out

# --- The water is shut for the first two seconds, as on one that is parked, and then it comes and trembles
EVERY = 12.0
opens = smoothly(EVERY, (0.0, 0.01), (1.6, 0.01), (2.6, 1.0), (10.8, 1.0), (11.6, 0.01))


def pose(t):
    n = float(opens(t)[0])
    out = {}
    for i, p in enumerate([*BACK, *UNDER]):
        out[f"water_{i}"] = about(p, "Z", 1.6 * sin(360 * 9 * t / EVERY + 90 * i) * n) @ grown(p, max(0.01, n * (1 + 0.035 * sin(360 * 14 * t / EVERY + 70 * i))))
    return out


if not LOD:
    moving(EVERY, {**{f"water_{i}": (None, p) for i, p in enumerate([*BACK, *UNDER])}, **rolling()}, pose, spins=rolling())


def fan(p, way, spread, far_, rise, n, seed, wide=0.0):
    """Jets that leave a slit and fall, each as a thin thread that ends in a point: way is where the middle one goes, in degrees from +X.
    wide: flat streaks of fine drops instead, this many times as wide as the room between two of them."""
    random.seed(seed)
    jets = []
    for i in range(n):
        a = way + spread * ((i + random.uniform(0.1, 0.9)) / n - 0.5)
        long, lift, w = far_ * random.uniform(0.55 if wide else 0.72, 1.0), rise * random.uniform(0.5, 1.2), random.uniform(0.7, 1.35)
        drop = p[2] - 0.012
        rings = []
        for u in (0.0, 0.14, 0.45, 0.75, 1.0):
            r, z = long * u, p[2] + lift * u * (1 - u) * 2.2 - drop * u**2
            size = (0.003 + 0.030 * u * (1.06 - u)) * w
            across, up = (0.004 + wide * r * (1.04 - u) * spread / 57.3 / n, 0.002) if wide else (size, size)
            rings.append([(p[0] + r * cos(a) - across * sin(a) * cos(q), p[1] + r * sin(a) + across * cos(a) * cos(q), max(0.008, z + up * sin(q))) for q in (90, 210, 330)])
        jets.append(outwards(loft(rings)))
    return jets


def veil(p, way, spread, far_, rise, n):
    """What the jets leave between them: a thin sheet of the finest drops."""
    sheet, drop = [], p[2] - 0.012
    for i in range(n + 1):
        a, long = way + spread * (i / n - 0.5), far_ * (0.84 + 0.025 * sin(137 * i))
        line = [(p[0] + long * u * cos(a), p[1] + long * u * sin(a), max(0.010, p[2] + 0.80 * rise * u * (1 - u) * 2.2 - drop * u**2)) for u in (0.02, 0.22, 0.48, 0.74, 1.0)]
        sheet.append(line + [(x, y, z - 0.004) for x, y, z in line[::-1]])
    return outwards(loft(sheet))


def washed():
    """It spends the day in its own water: its tyres are those of a lorry of the road, without the mud of the others."""
    for o in scene.collection.objects:
        if o.name.startswith(("tyre", "tread")):
            print("WASHED", o.name, o.data.materials[0].name)
            o.data.materials[0] = finish("tyre_road")


if LOD:
    far(LOOK, frame=[box(0.55, 0.64, 0.55, (-0.95, -1.12, 0.76)), box(0.25, 0.70, 0.52, (-0.86, -0.28, 0.76)), box(0.50, 0.60, 0.50, (0.92, -0.62, 0.77)), box(0.94, 4.6, 0.20, (0, 1.20, 1.13))])
    if LOD == 2:
        part("tank", "paint_white", prism(rect(2 * HALF, HIGH - LOW, (0, MID), 0.52, 2), "y", A, B))
        part("bands", "paint_blue", [prism(rect(2 * HALF + 0.012, 0.17, (0, MID - 0.235), 0, 1), "y", A + 0.25, B - 0.25)])
        part("top", "metal_galvanised", box(0.62, 3.90, 0.04, (0, 1.10, HIGH + 0.035)), [tube([(0.30 * k, -0.80, HIGH + 0.03), (0.30 * k, -0.80, HIGH + 0.52), (0.30 * k, 3.00, HIGH + 0.52), (0.30 * k, 3.00, HIGH + 0.03)], 0.018, 4) for k in SIDES], box(0.34, 0.05, 1.70, (-0.62, B + 0.10, 1.95)))
        part("beacon_r", "lamp_beacon", [cyl(0.066, 0.17, "z", (0.72 * k, 3.30, HIGH + 0.04), 7) for k in SIDES])
    else:
        part("tank", "paint_white", box(2.28, B - A, HIGH - LOW, (0, (A + B) / 2, MID)))
        part("beacon", "lamp_beacon", box(1.55, 0.13, 0.16, (0, 3.30, HIGH + 0.06)))
    washed()
    save()

cab(LOOK, fine=False)
chassis(fine=False)
left_side()

# --- Tank: a pressed shell with round shoulders, dished ends and bands where its inner walls are welded
part("tank", "paint_white", pillow(tank, "y", A, B, 0.150, 6), detail=2.2)
WELDS = (-0.290, 0.610, 1.510, 2.410)
part("welds", "paint_white", [frame(offset(tank, 0.0060), offset(tank, -0.006), "y", y - 0.030, y + 0.030) for y in WELDS], detail=0.8)
part("rims", "paint_white", [frame(offset(tank, 0.014), offset(tank, -0.030), "y", y - 0.011, y + 0.011) for y in (A + 0.155, B - 0.155)], detail=0.6)
part("stripe", "paint_blue", [box(0.0045, w, 0.130, ((HALF + 0.0005) * k, y, MID - 0.105)) for k in SIDES for y, w in ((-0.665, 0.620), (0.160, 0.800), (1.060, 0.800), (1.960, 0.800), (2.890, 0.820))], detail=0.9)
part("words", "carpaint_black", [move(rot(letters(text, tall, 0.003), z=90 * k), (HALF + 0.0015) * k, y, z) for k in SIDES for text, tall, y, z in (("WATER", 0.190, 1.060, MID + 0.095), ("07", 0.190, 2.890 if k > 0 else -0.665, MID + 0.095))], detail=0.9, sharp=100)
low = lambda x: LOW - 0.003 + (0 if abs(x) < 0.61 else 0.560 - math.sqrt(0.560**2 - (abs(x) - 0.61) ** 2))  # noqa: E731
rest = [(x, low(x)) for x in (0.98, 0.90, 0.80, 0.70, 0.61, -0.61, -0.70, -0.80, -0.90, -0.98)]
part("cradles", "metal_black", [soft(prism([(-0.97, low(0.97) - 0.045), (-0.60, LOW - 0.060), (0.60, LOW - 0.060), (0.97, low(0.97) - 0.045), *rest], "y", y - 0.045, y + 0.045), 0.004) for y in (-0.740, 0.160, 1.060, 1.960, 2.860)] + [box(0.10, 4.55, 0.150, (0.42 * k, 1.16, 1.1045)) for k in SIDES], detail=0.6)
part("cradle_bolts", "metal_zinc", [cyl(0.017, 0.022, "z", (0.300 * k, y + 0.022 * j, LOW - 0.066), 6) for k in SIDES for y in (-0.740, 1.060, 2.860) for j in SIDES], detail=0.4)
part("gauge", "plastic_gloss", [box(0.045, 0.020, 0.94, (0.640, B + 0.012, MID)), *[cyl(0.022, 0.050, "y", (0.640, B + 0.005, MID + 0.44 * j), 10) for j in SIDES]], detail=0.5)
part("gauge_mark", "lamp_wand", ball(0.0165, (0.640, B + 0.024, MID + 0.170), 10), detail=0.3)

# --- On top: the walkway, its rails, two hatches, and the pipe to fill it from a hydrant
part("walk", "metal_galvanised", [soft(box(0.600, 3.70, 0.022, (0, 1.060, HIGH + 0.047)), 0.004)] + [box(0.540, 0.012, 0.010, (0, -0.680 + 0.112 * i, HIGH + 0.062)) for i in range(32)] + [box(0.050, 0.060, 0.060, (0.240 * k, y, HIGH + 0.012)) for k in SIDES for y in (-0.60, 0.60, 1.80, 2.75)])
part("rails", "paint_yellow", [tube([(0.285 * k, -0.720, HIGH + 0.055), (0.285 * k, -0.720, HIGH + 0.560), (0.285 * k, 2.840, HIGH + 0.560), (0.285 * k, 2.840, HIGH + 0.055)], 0.0165, 9, 0.06) for k in SIDES] + [cyl(0.0125, 0.500, "z", (0.285 * k, y, HIGH + 0.305), 8) for k in SIDES for y in (0.47, 1.66)] + [tube([(0.285 * k, -0.715, HIGH + 0.300), (0.285 * k, 2.835, HIGH + 0.300)], 0.0105, 8) for k in SIDES] + [cyl(0.0165, 0.570, "x", (0, -0.7200, HIGH + 0.560), 9)])
hatch = (0.0, 0.210)
for n, y in enumerate((-0.170 - 0.020, 3.130)):
    x0, z0 = (0.0, HIGH + 0.056) if n == 0 else (0.0, HIGH - 0.010)
    part(f"hatch_{n}", "metal_aluminium", turned([(z0 - 0.02, 0), (z0 - 0.02, 0.205), (z0 + 0.055, 0.205), (z0 + 0.058, 0.228), (z0 + 0.072, 0.228), (z0 + 0.078, 0.200), (z0 + 0.094, 0.120), (z0 + 0.098, 0)], 30, "z", (x0, y, 0)))
    part(f"hatch_lock_{n}", "metal_zinc", [move(rot(soft(box(0.030, 0.085, 0.022, (0, 0.215, z0 + 0.080)), 0.005), z=a), x0, y) for a in (0, 90, 180, 270)] + [torus(0.050, 0.008, (x0, y, z0 + 0.118), "z", 16, 6), cyl(0.010, 0.030, "z", (x0, y, z0 + 0.108), 8), box(0.090, 0.010, 0.008, (x0, y, z0 + 0.118))], detail=0.6)
fill = [(-0.985, B + 0.165, 0.735), (-0.985, B + 0.165, HIGH + 0.165), (-0.985, B - 0.060, HIGH + 0.280), (-0.800, B - 0.420, HIGH + 0.280), (-0.755, B - 0.460, HIGH - 0.080)]
part("fill", "paint_blue", tube(fill, 0.0480, 14, 0.12), [cyl(0.070, 0.022, "z", (-0.985, B + 0.165, z), 16) for z in (0.980, 1.960)], [soft(box(0.110, 0.180, 0.050, (-0.985, B + 0.075, z)), 0.008) for z in (1.620, 2.280)])
part("fill_mouth", "metal_aluminium", turned([(-0.10, 0), (-0.10, 0.062), (-0.02, 0.064), (0.0, 0.074), (0.028, 0.074), (0.036, 0.060), (0.036, 0)], 20, "z", (-0.985, B + 0.165, 0.720)), [box(0.170, 0.026, 0.024, (-0.985, B + 0.165, 0.742))], detail=0.7)

# --- Behind: the ladder, the plate with stripes, and lamps high up
X0 = -0.400
part("ladder", "paint_yellow", [tube([(X0 + 0.160 * k, B + 0.110, 0.960), (X0 + 0.160 * k, B + 0.110, HIGH + 0.250), (X0 + 0.160 * k, B - 0.120, HIGH + 0.540), (X0 + 0.160 * k, B - 0.420, HIGH + 0.300), (X0 + 0.160 * k, B - 0.420, HIGH - 0.010)], 0.0150, 9, 0.10) for k in SIDES] + [cyl(0.0125, 0.320, "x", (X0, B + 0.110, 1.060 + 0.272 * i), 8) for i in range(7)] + [soft(box(0.040, 0.170, 0.050, (X0 + 0.160 * k, B + 0.040, z)), 0.006) for k in SIDES for z in (1.500, 2.380)])
part("tail", "stripe_red_white", [box(0.560, 0.006, 0.420, (0.170, B + 0.0035, MID - 0.100))], detail=1.1)
part("tail_frame", "metal_aluminium", ring(rect(0.560, 0.420, (0.170, MID - 0.100), 0.01), 0.018, "y", B - 0.010, B + 0.010), detail=0.5)
beacons([(0.720 * k, 3.300, HIGH - 0.010 + 0.095) for k in SIDES], "dome", tag="_r")
part("lamp_feet", "metal_black", [soft(box(0.170, 0.170, 0.130, (0.720 * k, 3.300, HIGH + 0.012)), 0.012) for k in SIDES], detail=0.5)
part("lights_top", "lamp_tail", [soft(box(0.110, 0.030, 0.050, (0.560 * k + 0.0, B + 0.014, HIGH - 0.180)), 0.008) for k in SIDES], detail=0.5)

# --- Pump, its pipes along the frame, and the heads
part("pump", "paint_blue", [turned([(0, 0), (0, 0.150), (0.060, 0.172), (0.130, 0.172), (0.190, 0.130), (0.220, 0.070), (0.330, 0.070), (0.330, 0)], 24, "y", (0.655, 0.120, 0.680)), cyl(0.055, 0.450, "z", (0.655, 0.290, 0.985), 16), soft(box(0.200, 0.110, 0.070, (0.655, 0.220, 0.505)), 0.010), soft(box(0.240, 0.070, 0.050, (0.520, 0.400, 0.740)), 0.008)])
part("pump_bolts", "metal_zinc", [cyl(0.0125, 0.018, "y", (0.655 + 0.135 * cos(a), 0.116, 0.680 + 0.135 * sin(a)), 6) for a in range(0, 360, 60)], detail=0.4)
part("pipes", "paint_blue", [tube([(0.655, 0.440, 0.680), (0.560, 0.620, 0.690), (0.300, 0.850, 0.690), (0.300, 3.620, 0.690), (0.300, 4.100, 0.690)], 0.036, 12, 0.10)], detail=0.8)
bar_ = [soft(box(1.820, 0.075, 0.075, (0, 4.130, 0.690)), 0.012)]
part("spray_bar", "paint_blue", bar_, [cyl(0.030, 0.090, "z", (0.780 * k, 4.140, 0.740), 12) for k in SIDES], detail=0.8)
head = lambda p, k: [turned([(-0.055, 0), (-0.055, 0.034), (-0.010, 0.040), (0.000, 0.088), (0.014, 0.092), (0.022, 0.086), (0.022, 0)], 22, "z", p)]  # noqa: E731
part("heads_w", "metal_zinc", [m for p in [*BACK, *UNDER] for m in head(p, 1)], [cyl(0.014, 0.030, "z", (p[0], p[1], p[2] + 0.034), 6) for p in [*BACK, *UNDER]], detail=0.8)
part("front_bar", "paint_blue", [cyl(0.024, 1.340, "x", (0, -4.655, 0.385), 12)] + [tube([(0.560 * k, -4.655, 0.385), (0.560 * k, -4.700, 0.392)], 0.022, 8) for k in SIDES] + [tube([(0.300, -4.655, 0.385), (0.300, -4.420, 0.420), (0.300, -4.240, 0.800)], 0.022, 10, 0.06)], detail=0.6)
part("front_arms", "metal_black", [soft(box(0.050, 0.050, 0.126, (0.400 * k, -4.655, 0.4440)), 0.006) for k in SIDES], detail=0.4)
part("bar_arms", "metal_black", [soft(box(0.060, 0.120, 0.180, (0.440 * k, 4.085, 0.745)), 0.006) for k in SIDES], detail=0.4)
for i, (p, way, spread, far_, rise, n) in enumerate([(BACK[0], 118, 104, 2.95, 0.34, 24), (BACK[1], 62, 104, 2.95, 0.34, 24), (UNDER[0], 205, 74, 1.70, 0.10, 14), (UNDER[1], 335, 74, 1.70, 0.10, 14)]):
    part(f"water_{i}", "glass_lens_water", fan(p, way, spread, far_, rise, n, 11 + i), moves=f"water_{i}", sharp=180, detail=0.35)
    part(f"veil_{i}", "glass_lens_mist", [veil(p, way, spread, far_, rise, 12), *fan(p, way, spread, far_, rise * 1.1, n * 3 // 4, 31 + i, wide=2.6)], moves=f"water_{i}", sharp=180, detail=0.35)

# --- On the right, a hose on its reel; on the left, a toolbox
REEL = (0.930, -0.630, 0.765)
part("reel", "metal_black", [cyl(0.240, 0.022, "x", (REEL[0] + 0.185 * k, *REEL[1:]), 28, 0.004) for k in SIDES] + [cyl(0.100, 0.370, "x", REEL, 18)])
part("reel_hose", "plastic_red", cyl(0.1740, 0.3260, "x", REEL, 18), [torus(0.1860, 0.0190, (REEL[0] - 0.155 + 0.0385 * i + 0.002, *REEL[1:]), "x", 18, 5) for i in range(9)], detail=0.9)
part("reel_frame", "metal_black", [soft(box(0.030, 0.070, 0.300, (REEL[0] + 0.222 * k, REEL[1], 0.885)), 0.005) for k in SIDES] + [soft(box(0.500, 0.090, 0.040, (REEL[0], REEL[1], 1.050)), 0.006), box(0.300, 0.070, 0.060, (0.600, REEL[1], 0.990)), cyl(0.022, 0.520, "x", REEL, 12)] + [tube([(REEL[0] + 0.256, REEL[1], REEL[2]), (REEL[0] + 0.256, REEL[1] + 0.130, REEL[2] + 0.060), (REEL[0] + 0.300, REEL[1] + 0.130, REEL[2] + 0.060)], 0.010, 7)], detail=0.6)
part("nozzle", "metal_zinc", [turned([(0, 0), (0, 0.021), (0.090, 0.018), (0.190, 0.012), (0.240, 0.015), (0.240, 0)], 14, "y", (REEL[0] + 0.02, REEL[1] + 0.120, 1.100))], detail=0.5)
part("nozzle_clip", "rubber_seal", [soft(box(0.060, 0.030, 0.060, (REEL[0] + 0.02, REEL[1] + y, 1.090)), 0.006) for y in (0.150, 0.300)] + [box(0.060, 0.370, 0.020, (REEL[0] + 0.02, REEL[1] + 0.150, 1.075))], detail=0.4)
part("side_guard", "metal_aluminium", [soft(box(0.030, 0.740, 0.100, (1.180, 0.360, z)), 0.008) for z in (0.580, 0.880)])
part("side_guard_arms", "metal_black", [box(0.050, 0.050, 0.420, (1.145, y, 0.730)) for y in (0.100, 0.600)] + [box(0.770, 0.050, 0.050, (0.775, y, 0.895)) for y in (0.100, 0.600)], detail=0.4)
part("side_tape", "reflect_red", [box(0.004, 0.300, 0.050, (1.1975 * k, y, 0.880)) for k in SIDES[1:] for y in (0.200, 0.520)], detail=0.6)

# --- The rest of the lorry
rear()
wheels(fine=False)
washed()
save()
