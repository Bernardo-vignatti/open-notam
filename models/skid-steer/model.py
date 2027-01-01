# texture: 4096
# Skid steer loader of the 4 t class, filling its bucket with earth and tipping it farther on: four equal wheels close together, a narrow cab with grilles on its sides, and arms that pass beside it and rise almost straight on four bars. Metres, Z up, the bucket leads to -Y.
# joined: beacon* *, strobe* *, led_* *, bar_a* *, bar_b* *, cross cross, tub link_f, stones stones, roof cab, pins *, arms arms, arms cross, arms lugs, cross *_plates, tilt_plates *, ram* ram*, rods ram*, glands r*, rods glands, ears ears, ears bucket, ears back, back bucket, bucket bucket, stones soil, stones bucket, stones ears, stones back, soil bucket, soil back, soil ears, tub tub, tub hubs, hubs rim, hub rim, hub nut, tub posts, posts posts, posts engine, tub engine, engine engine, tail *, cab_floor cab, wheel* dash, sticks sticks, steps steps, lamp_boxes lamp_boxes, mesh mesh, mesh cab, mesh seals, handle* *, hoses *, pipes *, pipe_clamps *, arm_hoses *, welds *, couplers *, coupler_caps *, post_covers *, tail_hinges *, tail_lamps *, tow *, hood_things *, stack_guard *, filler *, steps *, belts *, buckle *, cluster *, gauges* *, dials* *, needles* *, foot_pedals *, bottle *, door_hinges *, cab_gutter *, aerial *, bucket_welds *, side_cutters *, quick *, quick_springs *, cab_bolts *, edge_bolts *, tub_signs *, valves *
from cab import *
from moves import Load, Ram, about, carried, far as span, meet, moving, on, side_of, slid, smoothly

R, FA, RA, TRACK = 0.415, -0.60, 0.645, 0.790                # tyres, front and rear axle, half the track
S1, A1, S2, A2 = (1.22, 1.05), (1.25, 1.80), (0.10, 0.86), (0.80, 1.15)  # the four bars: foot and top of the rear link, foot and top of the front one
P1, P2, T0 = (-1.36, 0.30), (-1.345, 0.60), (-1.14, 1.06)    # the two pins of the bucket, and where the rams that tilt it hang from
L0, L1 = (1.05, 0.98), (-0.42, 0.985)                        # foot and eye of the lift rams
ARM, LINK = 0.710, 0.800                                     # how far out the arms and the links are


def cab_how(x, y, z):
    a = np.abs(x) / 0.44
    k = table(z, (0.72, 0.99), (1.10, 1.0), (1.60, 0.995), (2.08, 0.93))
    return x * k, y + 0.055 * a ** 2.6 * smooth(y, -0.45, -0.95), z - 0.020 * a ** 2 * smooth(z, 1.9, 2.06)


cab_side = [(-0.90, 0.72, 0.06), (-0.975, 0.98, 0.15), (-0.985, 1.35, 0.6), (-0.89, 1.98, 0.10), (-0.72, 2.06, 0.14), (0.48, 2.06, 0.12), (0.61, 1.93, 0.10), (0.66, 1.30, 0.3), (0.645, 0.98, 0.3), (0.64, 0.72, 0.06)]
arm_line = [A1, (0.86, 1.64), (0.15, 1.425), (-0.58, 1.19), (-1.02, 0.98), (-1.235, 0.67), P1]
arm_width = [0.150, 0.235, 0.290, 0.315, 0.36, 0.30, 0.165]
scoop = curve([(-2.300, 0.048), (-1.95, 0.036), (-1.62, 0.036), (-1.495, 0.085), (-1.445, 0.22), (-1.450, 0.46), (-1.505, 0.655)], 4)
post = fillet([(1.13, 0.40, 0.04), (1.40, 0.40, 0.05), (1.445, 1.10, 0.3), (1.39, 1.36, 0.10), (1.20, 1.43, 0.14), (1.00, 1.28, 0.14), (0.965, 0.96, 0.12), (1.09, 0.78, 0.2)], segs=5)

carried_by("machine")
if LOD:
    if LOD == 2:
        part("arms", "paint_white", [prism(strip(arm_line, arm_width), "x", ARM * k - 0.045, ARM * k + 0.045) for k in SIDES], moves="arms")
        part("links", "paint_dark", [prism(hull(S1, A1, 0.07, 0.06, 2), "x", LINK * k - 0.025, LINK * k + 0.025) for k in SIDES], moves="link_r")
        part("links", "paint_dark", [prism(hull(S2, A2, 0.06, 0.06, 2), "x", LINK * k - 0.025, LINK * k + 0.025) for k in SIDES], moves="link_f")
        part("tub", "paint_dark", prism([(-0.95, 0.24), (-0.98, 0.72), (-0.90, 0.96), (1.34, 0.98), (1.34, 0.30), (-0.80, 0.21)], "x", -0.58, 0.58))
        part("posts", "paint_white", [prism(post[::3], "x", 0.60 * k, 0.885 * k) for k in SIDES], box(1.14, 0.76, 0.46, (0, 1.03, 1.18)))
        part("tail", "paint_yellow", box(1.14, 0.05, 0.84, (0, 1.43, 0.86)))
        part("cab", "paint_dark", Bend(cab_how, x=(-0.25, 0.25))(prism([(-0.90, 0.72), (-0.975, 1.0), (-0.98, 1.28), (0.66, 1.28), (0.64, 0.72)], "x", -0.44, 0.44)), box(0.86, 1.50, 0.09, (0, -0.16, 2.06)))
        part("glass", "glass_dark", Bend(cab_how, x=(-0.25, 0.25))(prism([(-0.98, 1.28), (-0.89, 2.02), (0.56, 2.02), (0.655, 1.28)], "x", -0.43, 0.43)))
        part("bucket", "metal_bucket", prism(scoop[::3] + [(-1.46, 0.66), (-1.40, 0.44), (-1.40, 0.20), (-1.47, 0.04), (-1.62, 0.0), (-2.30, 0.02)], "x", -0.94, 0.94), [prism([(-2.26, 0.04), (-1.62, 0.03), (-1.45, 0.2), (-1.50, 0.65), (-1.70, 0.58)], "x", 0.925 * k, 0.945 * k) for k in SIDES], moves="bucket")
        part("soil", "earth_soil", outwards(prism([(-2.18, 0.05), (-1.62, 0.045), (-1.46, 0.2), (-1.49, 0.62), (-1.74, 0.56)], "x", -0.92, 0.92)), moves="soil")
        for name, y in (("wheels_f", FA), ("wheels_r", RA)):
            part("tyres", "rubber_tyre", [cyl(R - 0.01, 0.30, "x", (TRACK * k, y, R), 16) for k in SIDES], moves=name)
            part("rims", "paint_yellow", [cyl(0.21, 0.31, "x", (TRACK * k, y, R), 10) for k in SIDES], moves=name)
        part("rams", "paint_dark", [tube([(ARM * k, *L0), (ARM * k, *along(L0, L1, 0.95))], 0.045, 6) for k in SIDES], moves="lift")
        part("rod", "chrome_rod", [tube([(ARM * k, *along(L0, L1, 0.45)), (ARM * k, *L1)], 0.028, 5) for k in SIDES], moves="lift_rod")
        part("tilts", "paint_dark", [tube([(0.50 * k, *T0), (0.50 * k, *P2)], 0.035, 5) for k in SIDES], moves="tilt")
        part("beacon", "lamp_beacon", cyl(0.055, 0.14, "z", (0, 0.34, 2.18), 8))
        part("tails", "lamp_tail", [box(0.10, 0.02, 0.10, (0.46 * k, 1.46, 1.13)) for k in SIDES])
    else:
        part("body", "paint_white", box(1.55, 0.50, 1.0, (0, 1.2, 0.93)), prism([(1.25, 1.85), (-1.0, 1.15), (-1.4, 0.3), (-0.6, 0.85)], "x", -0.75, 0.75))
        part("cab", "glass_dark", box(0.86, 1.50, 1.25, (0, -0.16, 1.45)))
        part("bucket", "metal_bucket", prism([(-2.30, 0.02), (-1.45, 0.02), (-1.40, 0.40), (-1.50, 0.66)], "x", -0.94, 0.94))
        part("tyres", "rubber_tyre", [box(1.86, 0.70, 0.80, (0, y, 0.40)) for y in (FA, RA)])
    save()

# --- It scrapes its bucket full, lifts it on the way, tips it ahead and backs away.
# At each moment: how far ahead it is, how high the lowest point of the bucket, and how far that leans back.
EVERY = 15.0
way = smoothly(EVERY, (0.0, 0, 0.02, 0), (0.5, 0.04, 0.012, 0), (2.7, 1.15, 0.012, 0), (3.7, 1.40, 0.10, 18), (4.9, 1.22, 0.42, 25), (7.2, 1.80, 1.22, 33), (8.3, 2.05, 1.34, 28), (9.4, 2.10, 0.74, -33), (10.2, 2.06, 0.82, -34), (11.5, 1.35, 0.92, -8), (13.7, 0.07, 0.20, 0))
RIMS = [*scoop, (-2.390, 0.020), (-1.62, 0.010)]
REAR, FRONT, TOPS = span(S1, A1), span(S2, A2), span(A1, A2)
tilt, lift = Ram(T0, P2), Ram(L0, L1)
REST = math.degrees(math.atan2(A2[1] - S2[1], A2[0] - S2[0]))


def arms_at(turn):
    """The arms, and the top of each link, with the front link turned so far up."""
    a2 = (S2[0] + FRONT * cos(REST + turn), S2[1] + FRONT * sin(REST + turn))
    a1 = meet(S1, REAR, a2, TOPS, side_of(S1, A2, A1))
    return carried(A2, A1, a2, a1), a1, a2


def work(t):
    ahead, high, back = way(t)
    hinge = high - min((y - P1[0]) * sin(-back) + (z - P1[1]) * cos(back) for y, z in RIMS)
    low, top = -12.0, 75.0
    for _ in range(36):
        middle = (low + top) / 2
        low, top = (middle, top) if on(arms_at(middle)[0], P1)[1] < hinge else (low, middle)
    arms, a1, a2 = arms_at(low)
    bucket = Matrix.Translation((0, *on(arms, P1))) @ Matrix.Rotation(rad(-back), 4, "X") @ Matrix.Translation((0, -P1[0], -P1[1]))
    here = dict(arms=arms, bucket=bucket, link_r=carried(S1, A1, S1, a1), link_f=carried(S2, A2, S2, a2))
    here["tilt"], here["tilt_rod"] = tilt(on(arms, T0), on(bucket, P2))
    here["lift"], here["lift_rod"] = lift(L0, on(arms, L1))
    here |= dict(machine=Matrix(), wheels_f=about((0, FA, R), "X", math.degrees(ahead / R)), wheels_r=about((0, RA, R), "X", math.degrees(ahead / R)))
    return {name: slid(y=-ahead) @ m for name, m in here.items()}


loads = {name: Load(lambda t: work(t)["bucket"], (0, -1, 0), (0, -1.85, 0.2), (0.6, 3.0), 8.75 + late, 2.2, 0.45, deep=0.8) for name, late in (("soil", 0), ("stones", 0.10))}
moving(EVERY, dict(machine=(None, (0, 0, 0)), wheels_f=("machine", (0, FA, R)), wheels_r=("machine", (0, RA, R)), link_r=("machine", (0, *S1)), link_f=("machine", (0, *S2)), arms=("link_r", (0, *A1)), bucket=("arms", (0, *P1)),
                   tilt=("arms", (0, *T0)), tilt_rod=("tilt", (0, *P2)), lift=("machine", (0, *L0)), lift_rod=("lift", (0, *L1)), soil=(None, (0, *P1)), stones=(None, (0, *P1))),
       lambda t: {**work(t), **{name: load(t) for name, load in loads.items()}}, spins=("wheels_f", "wheels_r"), under=loads)

random.seed(8)
EDGE = (lambda p, d: True, 0.006)
# --- Tub, wheels
tub = fillet([(-0.90, 0.22, 0.05), (-0.97, 0.34, 0.06), (-0.985, 0.72, 0.05), (-0.88, 0.935, 0.05), (1.34, 0.955, 0.03), (1.36, 0.34, 0.05), (1.22, 0.215, 0.06)], segs=3)
part("tub", "paint_dark", cut(pillow(tub, "x", -0.575, 0.575, 0.02, 2), box(0.886, 1.80, 0.60, (0, -0.252, 1.016))), [bevel(box(0.040, 0.94, 0.30, (0.590 * k, 0.02, 0.58)), EDGE, segs=1) for k in SIDES], [cyl(0.055, 0.285, "x", (0.700 * k, *S2), 22, 0.006) for k in SIDES], [box(0.030, 0.26, 0.16, (0.585 * k, 0.10, 0.88), 0.006) for k in SIDES], detail=1.1)
part("tub_bolts", "metal_zinc", bolts([(0.612 * k, y, z) for k in SIDES for y in (-0.38, -0.20, -0.02, 0.24, 0.42) for z in (0.48, 0.68)], r=0.011, h=0.012))
part("hubs", "metal_black", [cyl(0.125, 0.12, "x", (0.62 * k, y, R), 26, 0.012) for k in SIDES for y in (FA, RA)], [cyl(0.070, 0.27, "x", (0.737 * k, y, R), 20) for k in SIDES for y in (FA, RA)], detail=0.5)
at = standing(TRACK, (FA, RA), R)
which = ["wheels_f" if m.translation.y < 0 else "wheels_r" for m in at]
part("tyre", "rubber_tyre", big_tyre(0.385, 0.150, 0.212, 32), at=at, moves=which, sharp=40, detail=1.1)
part("tread", "rubber_tyre", chevrons(0.385, 0.150, 15, 0.030, 0.050), at=at, moves=which, detail=1.1)
part("rim", "paint_yellow", dished_rim(0.212, 0.150, 0.045, 28), at=at, moves=which, detail=1.2)
part("hub", "metal_black", cyl(0.062, 0.050, "x", (0.120, 0, 0), 22, 0.012), at=at, moves=which)
part("nut", "metal_zinc", ring_bolts(0.116, 0.094, 8, 0.013), at=at, moves=which)

# --- Posts, engine, tail
part("posts", "paint_white", [bevel(prism(post, "x", *sorted((a * k, b * k))), EDGE, segs=1) for k in SIDES for a, b in ((0.600, 0.630), (0.850, 0.884))], [box(0.240, 0.030, 0.72, (0.740 * k, 1.395, 0.77)) for k in SIDES], detail=1.3)
part("post_floor", "paint_dark", [box(0.235, 0.24, 0.030, (0.740 * k, 1.265, 0.435)) for k in SIDES], detail=0.5)
hood = fillet([(0.665, 0.95), (0.665, 1.455, 0.05), (1.16, 1.440, 0.3), (1.40, 1.36, 0.06), (1.40, 0.95)], segs=4)
vent = rect(0.80, 0.34, (0, 1.04), 0.03)
lid = rect(0.78, 0.34, (0, 0.93), 0.03)
part("engine", "paint_white", cut(pillow(hood, "x", -0.585, 0.585, 0.030, 3), prism(lid, "z", 1.424, 1.60)), detail=1.2)
part("lid_back", "plastic_black", prism(offset(lid, 0.002), "z", 1.412, 1.426), detail=0.4)
part("lid_slats", "paint_dark", [common(move(rot(box(0.90, 0.030, 0.005), 32), 0, 0.775 + 0.034 * i, 1.436), prism(offset(lid, -0.002), "z", 1.3, 1.6)) for i in range(10)], detail=0.7)
door = fillet([(-0.560, 0.44, 0.05), (0.560, 0.44, 0.05), (0.560, 1.30, 0.07), (-0.560, 1.30, 0.07)], segs=4)
part("tail", "paint_yellow", cut(pillow(door, "y", 1.398, 1.462, 0.020, 3), prism(vent, "y", 1.44, 1.5), [box(0.120, 0.05, 0.125, (0.470 * k, 1.462, 1.115), 0.010) for k in SIDES], ring(offset(door, -0.045), 0.006, "y", 1.455, 1.47)), detail=1.2)
part("tail_slats", "plastic_black", [common(move(rot(box(1.0, 0.030, 0.005), -35), 0, 1.447, 0.885 + 0.034 * i), prism(offset(vent, -0.002), "y", 1.3, 1.6)) for i in range(10)], detail=0.7)
part("tails", "lamp_tail", [box(0.108, 0.016, 0.060, (0.470 * k, 1.444, 1.145), 0.003) for k in SIDES])
part("turn_r", "lamp_amber", [box(0.108, 0.016, 0.048, (0.470 * k, 1.444, 1.084), 0.003) for k in SIDES])
part("tail_tape", "stripe_red_white", box(0.94, 0.004, 0.075, (0, 1.4635, 0.560)))
part("tail_latch", "metal_black", bevel(box(0.11, 0.022, 0.050, (0, 1.468, 0.735)), EDGE, segs=1), cyl(0.014, 0.03, "y", (0, 1.475, 0.735), 10))
part("bumper", "metal_black", bevel(box(1.24, 0.10, 0.13, (0, 1.41, 0.335)), (lambda p, d: True, 0.016), segs=2), [box(0.05, 0.07, 0.10, (0.35 * k, 1.47, 0.335), 0.01) for k in SIDES], detail=0.7)
part("stack", "metal_rusty", tube([(0.36, 1.20, 1.41), (0.36, 1.20, 1.545), (0.36, 1.285, 1.600)], 0.032, 14, 0.035))

# --- Links and arms
def plate(outline, x, half, edge=0.006):
    return [bevel(prism(outline, "x", x * k - half, x * k + half), (lambda p, d: True, edge), segs=1) for k in SIDES]


part("link_r", "paint_white", plate(fillet([(S1[0] - 0.095, S1[1] - 0.02, 0.09), (S1[0], S1[1] - 0.10, 0.09), (S1[0] + 0.09, S1[1], 0.09), (A1[0] + 0.085, A1[1] - 0.15, 0.2), (A1[0] + 0.070, A1[1] + 0.065, 0.065), (A1[0] - 0.070, A1[1] + 0.065, 0.065), (A1[0] - 0.115, A1[1] - 0.20, 0.2)], segs=6), LINK, 0.024), moves="link_r")
part("link_f", "paint_dark", plate(fillet([(S2[0] - 0.070, S2[1] - 0.065, 0.068), (S2[0] + 0.065, S2[1] - 0.070, 0.068), (0.47, 0.935, 0.5), (A2[0] + 0.065, A2[1] - 0.060, 0.064), (A2[0] + 0.050, A2[1] + 0.070, 0.064), (A2[0] - 0.055, A2[1] + 0.066, 0.064), (0.40, 1.030, 0.5), (S2[0] - 0.055, S2[1] + 0.066, 0.064)], segs=5), LINK, 0.021), moves="link_f")
carried_by("arms")
fine = np.linspace(0, 1, 19)
arm = strip(curve(arm_line, 3), list(np.interp(fine, np.linspace(0, 1, 7), arm_width)))
part("arms", "paint_white", [bevel(prism(arm, "x", ARM * k - 0.042, ARM * k + 0.042), (lambda p, d: abs(d.x) < 0.3, 0.014), segs=2, above=50) for k in SIDES], detail=1.7, sharp=35)
part("lugs", "paint_white", [bevel(prism(fillet([(0.60, 1.54), (0.98, 1.62), (A2[0] + 0.080, A2[1] - 0.02, 0.075), (A2[0], A2[1] - 0.085, 0.075), (A2[0] - 0.080, A2[1] - 0.01, 0.075)], segs=5), "x", ARM * k - 0.036, ARM * k + 0.036), EDGE, segs=1) for k in SIDES],
     [bevel(prism(fillet([(-0.60, 1.14), (-0.22, 1.27), (L1[0] + 0.062, L1[1] - 0.02, 0.060), (L1[0], L1[1] - 0.066, 0.060), (L1[0] - 0.062, L1[1] - 0.01, 0.060)], segs=5), "x", x * k - 0.010, x * k + 0.010), EDGE, segs=1) for k in SIDES for x in (0.654, 0.766)])
part("doublers", "paint_white", [bevel(prism(hull((-1.16, 0.80), P1, 0.120, 0.066), "x", *sorted((0.748 * k, 0.762 * k))), (lambda p, d: True, 0.004), segs=1) for k in SIDES], [bevel(prism(hull((0.98, 1.695), A1, 0.082, 0.062), "x", *sorted((0.748 * k, 0.762 * k))), (lambda p, d: True, 0.004), segs=1) for k in SIDES])
part("signs", "plastic_yellow", [prism(rect(0.085, 0.060, (y, z), 0.006), "x", *sorted((0.7515 * k, 0.7530 * k))) for k in SIDES for y, z in ((-0.64, 1.215), (0.22, 1.335))])
part("sign_marks", "paint_decal", [prism([(y - 0.030, z - 0.018), (y + 0.006, z - 0.018), (y - 0.012, z + 0.018)], "x", *sorted((0.7525 * k, 0.7538 * k))) for k in SIDES for y, z in ((-0.64, 1.215), (0.22, 1.335))], [box(0.0015, 0.022, 0.004, (0.7530 * k, y + 0.024, z + 0.011 * j)) for k in SIDES for y, z in ((-0.64, 1.215), (0.22, 1.335)) for j in (-1, 0, 1)])
part("stripe", "paint_yellow", [prism([(0.52, 1.560), (-0.34, 1.300), (-0.47, 1.215), (0.38, 1.478)], "x", *sorted((0.7515 * k, 0.7535 * k))) for k in SIDES])
part("cross", "paint_dark", cyl(0.052, 1.35, "x", (0, -1.045, 0.800), 24), [bevel(prism(hull((-1.045, 0.800), T0, 0.075, 0.055), "x", x * k - 0.011, x * k + 0.011), EDGE, segs=1) for k in SIDES for x in (0.440, 0.560)])
part("handles", "metal_black", [tube([(0.757 * k, -0.86, 1.13), (0.800 * k, -0.86, 1.15), (0.800 * k, -0.66, 1.22), (0.757 * k, -0.66, 1.21)], 0.010, 8, 0.02) for k in SIDES], detail=0.6)
carried_by("machine")
made = {name: [ram(p, q, x * k, bore, bar, out, more.reach[1]) for k in SIDES] for name, p, q, x, bore, bar, out, more in (("lift", L0, L1, ARM, 0.040, 0.025, 0.30, lift), ("tilt", T0, P2, 0.500, 0.034, 0.020, 0.12, tilt))}
for name, some in made.items():
    part("rams", "metal_black", [a[1:] for a, *_ in some], moves=name)
    part("glands", "metal_black", [c for _, _, c, _ in some], moves=name)
    part("rods", "chrome_rod", [b for _, b, *_ in some], moves=name + "_rod")
    part("ram_eyes", "metal_black", [a[0] for a, *_ in some], moves=name + "_rod")
for joint, *some in (("machine", [pin(*sorted((0.594 * k, 0.890 * k)), S1, 0.030) for k in SIDES], [pin(*sorted((0.594 * k, 0.890 * k)), L0, 0.022) for k in SIDES], [cyl(0.034, 0.016, "x", (0.846 * k, *S2), 20, 0.005) for k in SIDES]),
                     ("arms", [pin(*sorted((0.662 * k, 0.832 * k)), A1, 0.028) for k in SIDES], [pin(*sorted((0.664 * k, 0.830 * k)), A2, 0.026) for k in SIDES], [pin(*sorted((0.638 * k, 0.782 * k)), L1, 0.020) for k in SIDES], [pin(*sorted((0.428 * k, 0.574 * k)), T0, 0.019) for k in SIDES], [pin(*sorted((0.590 * k, 0.760 * k)), P1, 0.026) for k in SIDES]),
                     ("bucket", [pin(*sorted((0.436 * k, 0.564 * k)), P2, 0.019) for k in SIDES])):
    part("pins", "metal_worn", *some, moves=joint)

# --- Bucket, full of earth
carried_by("bucket")
toward = Vector((-1.86, 0.40))
back = [tuple(Vector(p) - (toward - Vector(p)).normalized() * 0.014) for p in scoop]
cheek = fillet([(-2.290, 0.030), (-1.60, 0.022, 0.10), (-1.440, 0.070, 0.10), (-1.428, 0.45, 0.3), (-1.492, 0.665), (-1.70, 0.610, 0.15)], segs=4)
part("bucket", "metal_bucket", prism(scoop + back[::-1], "x", -0.935, 0.935), [bevel(prism(cheek, "x", *sorted((0.930 * k, 0.948 * k))), (lambda p, d: True, 0.004), segs=1) for k in SIDES], bevel(box(1.87, 0.075, 0.026, (0, -1.480, 0.668)), EDGE, segs=1), [bevel(box(0.16, 0.07, 0.040, (0.28 * k + 0.05, -1.475, 0.700)), EDGE, segs=1) for k in SIDES], detail=1.8)
part("edge", "metal_teeth", prism([(-2.390, 0.020), (-2.16, 0.020), (-2.16, 0.046), (-2.335, 0.046)], "x", -0.952, 0.952), detail=0.8)
part("step", "metal_galvanised", [box(0.018, 0.060, 0.006, (-0.60 + 0.06 * i, -1.480, 0.684)) for i in range(21) if abs(-0.60 + 0.06 * i) < 0.16 or abs(-0.60 + 0.06 * i) > 0.45], detail=0.6)
part("back", "metal_black", bevel(prism(fillet([(-1.452, 0.135), (-1.415, 0.120), (-1.395, 0.20), (-1.395, 0.58), (-1.430, 0.64), (-1.462, 0.60)], segs=2), "x", -0.66, 0.66), EDGE, segs=1))
part("ears", "metal_black", [bevel(prism(hull((-1.41, 0.30), P1, 0.075, 0.056), "x", x * k - 0.011, x * k + 0.011), EDGE, segs=1) for k in SIDES for x in (0.606, 0.640)], [bevel(prism(hull((-1.41, 0.59), P2, 0.060, 0.042), "x", x * k - 0.011, x * k + 0.011), EDGE, segs=1) for k in SIDES for x in (0.448, 0.552)])


def heap(x, y):
    u, t = abs(x) / 0.93, (y + 2.24) / 0.72
    return 0.050 + 0.58 * smooth(np.float64(t), 0.0, 0.80) * (1 - 0.34 * u ** 2.4) + 0.75 * rough(1.5 * x, 1.5 * y, 2) - 0.035


pile = mound(heap, np.linspace(-0.927, 0.927, 34), np.linspace(-2.22, -1.44, 17), 0.0)
pile = common(pile, prism([tuple(Vector(p) + (toward - Vector(p)).normalized() * 0.003) for p in scoop] + [(-1.56, 0.95), (-2.24, 0.95)], "x", -0.928, 0.928))
part("soil", "earth_soil", outwards(pile), sharp=70, detail=1.3, moves="soil")
part("stones", "earth_soil", scattered(pile, 60, lambda: (random.uniform(-0.86, 0.86), random.uniform(-2.12, -1.54)), (0.012, 0.045)), sharp=20, detail=0.6, moves="stones")

# --- Cab
carried_by("machine")
bend = Bend(cab_how, x=(-0.40, -0.30, -0.15, 0, 0.15, 0.30, 0.40), y=(-0.95, -0.85, -0.7, -0.5), z=(0.9, 1.2, 1.5, 1.75, 1.95, 2.03))
outline = fillet(cab_side, segs=5)
front = fillet([(-0.355, 0.900, 0.05), (0.355, 0.900, 0.05), (0.350, 1.930, 0.08), (-0.350, 1.930, 0.08)], segs=4)
side = fillet([(-0.76, 1.20, 0.07), (0.505, 1.20, 0.07), (0.470, 1.90, 0.08), (-0.700, 1.90, 0.10)], segs=4)
rear = fillet([(-0.33, 1.52, 0.05), (0.33, 1.52, 0.05), (0.33, 1.92, 0.06), (-0.33, 1.92, 0.06)], segs=4)
face = sorted((z, y) for y, z in outline if y < -0.86 and z > 0.9)
at_ = lambda x, s, h: bend.point(x, float(np.interp(0.95 + s, *zip(*face))) + 0.006 - h, 0.95 + s)  # noqa: E731
cabin("paint_dark", outline, -0.44, 0.44, bend, front=(front,), back=(rear,), left=(side,), right=(side,), wall=0.040, wipe=[(*at_(0.0, 0.02, 0), 0.62)], detail=1.6)
# A grille of bars on each side, which keeps the arms of whoever drives inside.
inner = offset(side, 0.006)
bars = [box(0.007, 0.007, 0.80, (0, -0.71 + 0.073 * i, 1.55)) for i in range(17)] + [box(0.007, 1.40, 0.007, (0, -0.13, 1.262 + 0.073 * i)) for i in range(9)]
part("mesh", "metal_black", bend([common(move(copy(b), 0.4445 * k), prism(inner, "x", *sorted((0.3 * k, 0.6 * k)))) for k in SIDES for b in bars], fine=False), detail=0.5)
part("mesh_rims", "metal_black", bend([ring(offset(side, 0.016), 0.022, "x", *sorted((0.438 * k, 0.450 * k))) for k in SIDES]), detail=0.7)
top, lamp_boxes, lamp_lens = cab_roof(0.400, -0.80, 0.50, 2.062, visor=0.10, lamp=0.31)
part("roof", "paint_dark", top, detail=1.3, sharp=40)
part("wiper", "plastic_black", wiper(at_, 0.0, 0.10, 0.34, (0.03, 0.10), (-0.02, 0.64)))
part("handle_f", "metal_black", tube([at_(0.400, 0.02, -0.006), at_(0.405, 0.04, 0.075), at_(0.405, 0.72, 0.085), at_(0.400, 0.74, -0.006)], 0.011, 8, 0.04), tube([at_(-0.400, 0.35, -0.006), at_(-0.405, 0.37, 0.060), at_(-0.405, 0.62, 0.065), at_(-0.400, 0.64, -0.006)], 0.010, 8, 0.03))
part("door_lock", "plastic_black", [bevel(box(0.050, 0.030, 0.105, at_(0.375, 0.20, 0.008)), EDGE, segs=1)])
part("door_step", "metal_galvanised", bevel(box(0.66, 0.060, 0.020, (0, -0.985, 0.760)), (lambda p, d: True, 0.004), segs=1), [box(0.012, 0.050, 0.006, (-0.28 + 0.056 * i, -0.985, 0.772)) for i in range(11)], detail=0.7)
part("cab_floor", "plastic_dash", bend(box(0.80, 1.36, 0.030, (0, -0.13, 0.800)), fine=False), detail=0.5)
soft, stand = driver_seat(0, 0.04, 1.14, 0.48)
part("seat", "fabric_seat", soft, detail=0.6)
part("seat_base", "plastic_black", stand, box(0.40, 0.40, 0.10, (0, 0.04, 0.855)), [bevel(box(0.085, 0.40, 0.14, (0.305 * k, 0.02, 1.20)), (lambda p, d: True, 0.02), segs=2) for k in SIDES], [box(0.070, 0.16, 0.34, (0.305 * k, 0.10, 0.985)) for k in SIDES], detail=0.5)
part("sticks", "plastic_black", [tube([(0.305 * k, -0.13, 1.26), (0.300 * k, -0.150, 1.370)], 0.011, 8) for k in SIDES], [bevel(move(rot(box(0.036, 0.040, 0.100), 12), 0.299 * k, -0.160, 1.420), (lambda p, d: True, 0.012), segs=2) for k in SIDES], [cyl(0.030, 0.030, "z", (0.305 * k, -0.13, 1.265), 14, 0.008) for k in SIDES], detail=0.5)
part("lap_bar", "metal_black", tube([(0.345, 0.30, 1.52), (0.345, -0.10, 1.47), (0.24, -0.17, 1.46), (-0.24, -0.17, 1.46), (-0.345, -0.10, 1.47), (-0.345, 0.30, 1.52)], 0.016, 8, 0.05), [box(0.030, 0.05, 0.20, (0.345 * k, 0.325, 1.50), 0.006) for k in SIDES], [box(0.06, 0.05, 0.05, (0.372 * k, 0.325, 1.58)) for k in SIDES], detail=0.5)
part("screen", "plastic_gloss", bevel(move(rot(box(0.10, 0.022, 0.15), 0, 0, -28), 0.348, -0.72, 1.74), EDGE, segs=1), bevel(move(rot(box(0.10, 0.022, 0.15), 0, 0, 28), -0.348, -0.72, 1.74), EDGE, segs=1), detail=0.6)
beacons([(0, 0.34, 2.137)], "leds", 0.90)
part("lamp_boxes", "plastic_black", lamp_boxes)
part("lamp_lens", "lamp_head", lamp_lens)
part("hoses", "rubber_seal", [hose((0.50 * k + d, -1.10, 1.00), (0.52 * k + d, -1.02, 1.12), (0.600 * k, -0.98, 1.10), (0.664 * k, -0.97, 1.02), n=6, r=0.010) for k in SIDES for d in (-0.02, 0.02)], detail=0.5, moves="arms")
part("fuel_cap", "metal_black", cyl(0.042, 0.030, "z", (-0.47, 1.16, 1.452), 20, 0.008))
part("post_tape", "reflect_red", [prism(rect(0.20, 0.045, (1.235, 0.535), 0.004), "x", *sorted((0.8835 * k, 0.8852 * k))) for k in SIDES])
part("words", "paint_decal", [move(rot(letters("MC-01", 0.072), z=90 * k), 0.8855 * k, 1.262, 0.655) for k in SIDES])

# --- What a close look finds: pipes and hoses, welds, bolts, grease points, hinges
nipple = lambda x, p, k: [cyl(0.0065, 0.014, "x", (x + 0.006 * k, *p), 6), ball(0.0055, (x + 0.015 * k, *p), 7)]  # noqa: E731
bead = lambda points, x, r=0.0045: tube([(x, *p) for p in points], r, 5)  # noqa: E731
run = np.array(curve(arm_line, 3), float)
way_ = np.gradient(run, axis=0)
up_ = np.stack([way_[:, 1], -way_[:, 0]], 1) / np.hypot(*way_.T)[:, None]
half_ = np.interp(np.linspace(0, 1, len(run)), np.linspace(0, 1, 7), arm_width) / 2
over = lambda t, v: tuple(float(np.interp(t, np.linspace(0, 1, len(run)), (run + up_ * (half_ + v)[:, None])[:, i])) for i in (0, 1))  # noqa: E731
carried_by("arms")
part("pipes", "metal_black", [tube([((ARM + d) * k, *over(t, 0.016)) for t in np.linspace(0.14, 0.74, 13)], 0.0080, 8) for k in SIDES for d in (-0.018, 0.006)], detail=0.5)
part("pipe_clamps", "metal_zinc", [move(rot(box(0.060, 0.034, 0.012), math.degrees(math.atan2(over(t + 0.01, 0)[1] - over(t - 0.01, 0)[1], over(t + 0.01, 0)[0] - over(t - 0.01, 0)[0]))), (ARM - 0.006) * k, *over(t, 0.019)) for k in SIDES for t in (0.20, 0.33, 0.46, 0.59, 0.70)], [cyl(0.0060, 0.014, "z", ((ARM - 0.006) * k, over(t, 0.026)[0], over(t, 0.026)[1]), 6) for k in SIDES for t in (0.20, 0.33, 0.46, 0.59, 0.70)], detail=0.5)
part("arm_hoses", "rubber_seal", [hose(((ARM + d) * k, *over(0.735, 0.016)), ((ARM - 0.03 + d) * k, over(0.79, 0.045)[0], over(0.79, 0.045)[1]), (0.610 * k + d * k, -1.075, 0.985), (0.560 * k + d * k, -1.075, 0.845), n=6, r=0.0105) for k in SIDES for d in (-0.018, 0.006)], detail=0.5)
part("welds", "paint_white", [bead(hull((-1.16, 0.80), P1, 0.120, 0.066)[2:-1], 0.7530 * k) for k in SIDES], [bead([(-0.62, 1.125), (-0.50, 1.160), (-0.22, 1.262)], x * k) for k in SIDES for x in (0.643, 0.777)], detail=0.4)
part("couplers", "metal_black", bevel(box(0.050, 0.150, 0.075, (0.776, -0.985, 1.010)), EDGE, segs=1), [cyl(0.0170, 0.046, "x", (0.818, -1.030 + 0.045 * i, 1.010), 14, 0.003) for i in range(3)], detail=0.6)
part("coupler_caps", "plastic_red", [cyl(0.0195, 0.022, "x", (0.846, -1.030 + 0.045 * i, 1.010), 14, 0.004) for i in range(3)], detail=0.5)
part("nipples", "metal_zinc", [m for k in SIDES for q, x in ((A1, 0.843), (A2, 0.841), (L1, 0.793), (P1, 0.771)) for m in nipple(x * k, q, k)], detail=0.4)
carried_by("machine")
part("nipples", "metal_zinc", [m for k in SIDES for q in (S1, L0) for m in nipple(0.901 * k, q, k)], detail=0.4)
part("post_covers", "paint_white", [turned([(0, 0), (0, 0.082), (0.005, 0.082), (0.008, 0.076), (0.008, 0)], 26, "x", (0.884 * k if k > 0 else -0.892, 1.262, 0.800)) for k in SIDES], detail=0.9)
part("post_bolts", "metal_zinc", [cyl(0.0080, 0.010, "x", (0.896 * k, 1.262 + 0.066 * cos(a), 0.800 + 0.066 * sin(a)), 6) for k in SIDES for a in range(30, 390, 60)], [cyl(0.0095, 0.012, "x", (0.888 * k, y, z), 6) for k in SIDES for y, z in ((1.150, 0.425), (1.375, 0.425), (1.400, 0.925), (1.020, 1.170), (1.360, 1.330), (1.110, 1.360))], [cyl(0.0095, 0.012, "y", ((0.740 + 0.085 * j) * k, 1.412, z), 6) for k in SIDES for j in SIDES for z in (0.455, 0.770, 1.085)], detail=0.4)
part("side_tape", "reflect_orange", [prism(rect(0.040, 0.150, (1.372, 1.100), 0.003), "x", *sorted((0.8838 * k, 0.8856 * k))) for k in SIDES], detail=0.6)
part("tail_hinges", "metal_black", [cyl(0.013, 0.105, "z", (-0.566, 1.452, z), 12) for z in (0.60, 1.185)], [box(0.050, 0.008, 0.070, (-0.535, 1.464, z), 0.002) for z in (0.60, 1.185)], detail=0.5)
part("tail_bolts", "metal_zinc", [cyl(0.0070, 0.008, "y", (-0.535 + 0.014 * j, 1.469, z + 0.020 * i), 6) for z in (0.60, 1.185) for i in SIDES for j in SIDES], [cyl(0.0100, 0.014, "y", (x, 1.463, 0.335), 6) for x in (-0.52, -0.18, 0.18, 0.52)], detail=0.4)
part("tail_lamps", "plastic_black", [a for a, _ in (work_lamp(0.42 * k, 1.330, 1.500, -1, 10) for k in SIDES)], [box(0.030, 0.030, 0.085, (0.42 * k, 1.330, 1.422)) for k in SIDES], detail=0.6)
part("tail_lens", "lamp_white", [b for _, b in (work_lamp(0.42 * k, 1.330, 1.500, -1, 10) for k in SIDES)])
part("tow", "metal_black", bevel(prism(fillet([(1.455, 0.275), (1.455, 0.395), (1.530, 0.375, 0.030), (1.530, 0.295, 0.030)], segs=3), "x", -0.014, 0.014), (lambda p, d: True, 0.003), segs=1), [move(rot(torus(0.032, 0.0095, segs=18, sides=7), 90), 0.430 * k, -1.000, 0.395) for k in SIDES], [box(0.030, 0.030, 0.050, (0.430 * k, -0.985, 0.428)) for k in SIDES], detail=0.5)
part("hood_things", "metal_black", cyl(0.050, 0.022, "z", (0.10, 1.325, 1.408), 20, 0.006), [move(rot(torus(0.030, 0.0085, segs=18, sides=7), 90), 0.500 * k, 0.760, 1.462) for k in SIDES], box(0.120, 0.060, 0.016, (-0.16, 1.325, 1.403), 0.004), detail=0.5)
part("stack_guard", "metal_galvanised", [move(frame(circle(0.045, segs=18), circle(0.041, segs=18), "z", z - 0.006, z + 0.006), 0.36, 1.20) for z in (1.450, 1.490, 1.530)], [cyl(0.004, 0.100, "z", (0.36 + 0.043 * cos(a), 1.20 + 0.043 * sin(a), 1.490), 6) for a in range(0, 360, 60)], [cyl(0.0035, 0.018, "x", (0.36 + 0.036 * k, 1.20, 1.49), 6) for k in SIDES], detail=0.5)
part("filler", "paint_dark", [bevel(box(0.016, 0.150, 0.120, (0.582 * k, 0.720, 0.700)), (lambda p, d: True, 0.003), segs=1) for k in SIDES], [cyl(0.018, 0.016, "x", (0.592 * k, 0.720, 0.700), 14, 0.003) for k in SIDES], detail=0.6)
part("steps", "metal_galvanised", [bevel(box(0.200, 0.085, 0.010, (0.300 * k, -0.978, 0.560)), (lambda p, d: True, 0.002), segs=1) for k in SIDES], [box(0.012, 0.070, 0.005, ((0.225 + 0.030 * i) * k, -0.980, 0.567)) for k in SIDES for i in range(6)], detail=0.6)
part("tub_signs", "plastic_yellow", [box(0.100, 0.003, 0.070, (0.300 * k, -0.9835, 0.660), 0.001) for k in SIDES], detail=0.7)
part("tub_marks", "plastic_black", [prism([(0.300 * k + 0.024 * sin(a), 0.657 + 0.024 * cos(a)) for a in (0, 120, 240)], "y", -0.9862, -0.9845) for k in SIDES], detail=0.5)
part("valves", "metal_zinc", cyl(0.0045, 0.045, "x", (0.100, 0.165, 0), 7), at=at, moves=which, detail=0.4)
# The seat belt, the instruments on both front posts, a bottle for fires, the pedals, and the hinges of the door
part("belts", "rubber_seal", [tube([(0.255 * k, 0.190, 1.120), (0.258 * k, 0.140, 1.205), (0.200 * k, 0.040, 1.235), (0.055 * k, -0.060, 1.232)], 0.0180, 6, flat=0.22) for k in SIDES], detail=0.5)
part("buckle", "plastic_red", bevel(box(0.055, 0.068, 0.020, (0.030, -0.066, 1.230)), (lambda p, d: True, 0.004), segs=1), detail=0.5)
instruments(0, -0.715, 1.895, -28, 0.340, 0.085)
part("cluster", "plastic_dash", bevel(move(rot(box(0.400, 0.070, 0.120, (0, -0.045, 0)), -28), 0, -0.715, 1.895), (lambda p, d: True, 0.010), segs=1), detail=0.5)
part("foot_pedals", "metal_black", [bevel(move(rot(box(0.110, 0.170, 0.012), 28), 0.230 * k, -0.660, 0.870), (lambda p, d: True, 0.004), segs=1) for k in SIDES], [box(0.030, 0.050, 0.070, (0.230 * k, -0.660, 0.835)) for k in SIDES], [move(rot(box(0.100, 0.010, 0.006, (0, -0.060 + 0.030 * i, 0.008)), 28), 0.230 * k, -0.660, 0.870) for k in SIDES for i in range(5)], detail=0.5)
part("bottle", "paint_red", turned([(0, 0), (0, 0.036), (0.006, 0.041), (0.200, 0.041), (0.225, 0.030), (0.240, 0.014), (0.255, 0.014), (0.255, 0)], 18, "z", (-0.285, 0.455, 0.815)), detail=0.5)
part("door_hinges", "metal_black", [cyl(0.0120, 0.070, "z", at_(-0.408, s, 0.006), 12) for s in (0.10, 0.80)], [bevel(box(0.055, 0.014, 0.050, at_(-0.382, s, 0.004)), (lambda p, d: True, 0.003), segs=1) for s in (0.10, 0.80)], detail=0.5)
part("cab_bolts", "metal_zinc", bend([cyl(0.0070, 0.014, "x", (0.4440 * k, y, z), 6) for k in SIDES for y, z in ((-0.770, 1.200), (-0.715, 1.905), (0.480, 1.915), (0.515, 1.200), (-0.13, 1.192), (-0.11, 1.912))], fine=False), detail=0.4)
part("cab_gutter", "rubber_seal", bend([tube([(0.446 * k, -0.800, 1.985), (0.446 * k, 0.500, 1.985)], 0.0070, 6) for k in SIDES], fine=False), detail=0.4)
part("aerial", "plastic_black", turned([(-0.010, 0), (-0.010, 0.020), (0.012, 0.016), (0.030, 0.007), (0.030, 0)], 12, "z", (-0.300, 0.380, 2.126)), tube([(-0.300, 0.380, 2.150), (-0.300, 0.410, 2.350), (-0.300, 0.480, 2.560)], 0.0035, 6), detail=0.4)
carried_by("bucket")
part("edge_bolts", "metal_zinc", [cyl(0.0140, 0.010, "z", (x, -2.235, 0.048), 8, 0.003) for x in np.linspace(-0.84, 0.84, 9)], detail=0.4)
part("bucket_welds", "metal_bucket", [bead([(-2.25, 0.060), (-1.95, 0.050), (-1.63, 0.050), (-1.515, 0.095), (-1.462, 0.22)], 0.9275 * k, 0.006) for k in SIDES], [bead([(-1.462, 0.24), (-1.466, 0.46), (-1.516, 0.640)], 0.9275 * k, 0.006) for k in SIDES], detail=0.4)
part("side_cutters", "metal_teeth", [bevel(prism([(-2.335, 0.030), (-2.300, 0.030), (-1.775, 0.590), (-1.800, 0.612)], "x", *sorted((0.944 * k, 0.956 * k))), (lambda p, d: True, 0.002), segs=1) for k in SIDES], detail=0.6)
part("quick", "metal_zinc", [tube([(0.350 * k, -1.392, 0.560), (0.350 * k, -1.372, 0.640), (0.350 * k, -1.330, 0.760)], 0.0095, 8) for k in SIDES], [ball(0.017, (0.350 * k, -1.328, 0.766), 10) for k in SIDES], [cyl(0.030, 0.026, "y", (0.350 * k, -1.388, 0.545), 16, 0.004) for k in SIDES], detail=0.5)
part("quick_springs", "metal_black", [move(torus(0.012, 0.0032, segs=10, sides=5), 0.270 * k, -1.382, 0.420 + 0.0095 * i) for k in SIDES for i in range(9)], [cyl(0.0070, 0.150, "z", (0.270 * k, -1.382, 0.455), 8) for k in SIDES], detail=0.4)
save()
