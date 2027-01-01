# texture: 4096
# Wheel loader of the 18 t class, taking gravel and tipping it farther on: big tyres, articulated frame, lift arms with a Z linkage, curved cab, sloping hood. Metres, Z up, the bucket leads to -Y.
# joined: roof cab, cross pins, frame_f pins, arms pins, arms cross, cross cross, tower pins, crank pins, crank cross, rams pins, rods rams, link pins, ears pins, pins ram_eyes, crank ram_eyes, stones gravel, stones bucket, ears gravel, ears stones, ears bucket, bucket bucket, frame_f axles, frame_f tower, frame_f frame_f, frame_r frame_r, frame_r axles, axles axles, axles rim, axles hub, hub rim, hub nut, joint joint, joint frame_f, joint frame_r, joint pins, tower tower, hood frame_r, fenders hood, platform frame_r, cab_floor cab, wheel dash, wheel wheel, sticks sticks, stack hood, steps steps, steps platform, rails platform, rails rails, tail frame_r, gravel bucket, crank crank, fenders_f fenders_f, tail tail, platform platform, tail_words tail
from kit import *
from moves import Load, Ram, about, carried, far as span, meet, moving, on, side_of, slid, smoothly

R, FA, RA, TRACK = 0.80, -1.72, 1.55, 1.04      # tyres, front and rear axle, half the track
P0, P1, P2 = (-0.88, 2.06), (-3.055, 0.52), (-3.055, 0.94)  # foot of the lift arms, the two pins of the bucket
CROSS, TOP, LOW = (-2.12, 1.40), (-1.88, 2.12), (-2.28, 0.76)  # the crank: its pivot, its upper and lower ends
TILT, LIFT, HOLD = (-0.80, 1.72), (-0.92, 0.98), (-1.96, 1.56)     # foot of the tilt ram, foot and eye of the lift rams
PIV = (CROSS[0] - 0.02, CROSS[1] + 0.20)         # the crank turns here


def cab_how(x, y, z):
    a = np.abs(x) / 0.76
    k = table(z, (1.60, 0.97), (1.95, 1.0), (2.55, 0.99), (3.35, 0.90))
    return x * k, y + 0.10 * a ** 2.6 * smooth(y, 0.05, -0.62) - 0.05 * a ** 2.6 * smooth(y, 0.55, 1.05), z - 0.04 * a ** 2 * smooth(z, 3.05, 3.35)


def hood_how(x, y, z):
    a = np.abs(x) / 0.66
    k = table(z, (1.15, 0.985), (1.60, 1.0), (2.00, 0.985), (2.38, 0.90)) * (1 - 0.06 * smooth(y, 2.3, 3.2))
    return x * k, y - 0.12 * a ** 2.4 * smooth(y, 2.5, 3.16), z - 0.035 * a ** 2 * smooth(z, 1.8, 2.3)


cab_side = [(-0.50, 1.61, 0.05), (-0.60, 1.82, 0.12), (-0.62, 2.40, 0.7), (-0.46, 3.16, 0.16), (-0.20, 3.30, 0.25), (0.70, 3.34, 0.12), (0.96, 3.22, 0.10), (1.05, 2.45, 0.6), (1.03, 1.61, 0.05)]
hood_side = [(1.10, 1.18, 0.05), (1.10, 2.325, 0.07), (1.70, 2.315, 0.5), (2.72, 2.10, 0.45), (3.12, 1.78, 0.18), (3.18, 1.18, 0.08)]
arm_line = [P0, (-1.42, 1.98), (-1.96, 1.66), (-2.45, 1.18), (-2.82, 0.76), P1]
arm_width = [0.26, 0.34, 0.42, 0.38, 0.29, 0.22]
scoop = curve([(-4.24, 0.165), (-3.80, 0.150), (-3.42, 0.150), (-3.20, 0.30), (-3.145, 0.62), (-3.16, 0.98), (-3.25, 1.30), (-3.42, 1.50)], 4)

carried_by("machine")
if LOD:
    near = LOD == 2
    if near:
        part("arms", "paint_yellow", [prism(strip(arm_line, arm_width), "x", 0.50 * k - 0.045, 0.50 * k + 0.045) for k in SIDES], moves="arms")
        part("crank", "paint_yellow", prism([(-2.28, 1.32), (-1.98, 1.35), (-1.80, 2.16), (-1.96, 2.16)], "x", -0.10, 0.10), moves="crank")
        part("yellow", "paint_yellow", Bend(hood_how, x=(-0.35, 0.35))(prism([(1.10, 1.18), (1.10, 2.32), (1.70, 2.30), (2.72, 2.10), (3.10, 1.76), (3.16, 1.18)], "x", -0.66, 0.66)), prism([(-1.05, 0.7), (-1.10, 1.9), (-0.88, 2.24), (-0.62, 2.1), (-0.55, 0.7)], "x", -0.44, 0.44), Bend(cab_how, x=(-0.4, 0.4))(prism([(-0.44, 3.16), (-0.20, 3.30), (0.70, 3.34), (0.96, 3.20)], "x", -0.76, 0.76)),
             [prism(circle(0.95, (y, R), 6, 15, 165) + circle(0.91, (y, R), 6, 15, 165)[::-1], "x", 0.66 * k, 1.36 * k) for k in SIDES for y in (RA,)])
        part("dark", "paint_dark", Bend(cab_how, x=(-0.4, 0.4))(prism([(-0.50, 1.61), (-0.61, 1.95), (1.04, 1.95), (1.03, 1.61)], "x", -0.755, 0.755)), box(0.9, 1.4, 0.55, (0, -1.4, 0.86)), box(0.9, 3.4, 0.55, (0, 1.4, 0.90)), box(1.7, 0.30, 0.56, (0, 3.22, 1.00)), box(2.1, 1.5, 0.10, (0, 0.25, 1.52)))
        part("glass", "glass_dark", Bend(cab_how, x=(-0.4, 0.4), y=(-0.2,))(prism([(-0.61, 1.95), (-0.62, 2.40), (-0.46, 3.16), (0.96, 3.20), (1.05, 2.45), (1.04, 1.95)], "x", -0.75, 0.75)))
        part("bucket", "metal_bucket", prism(scoop[::3] + [(-3.35, 1.46), (-3.12, 1.0), (-3.10, 0.60), (-3.18, 0.24), (-3.42, 0.11), (-4.24, 0.13)], "x", -1.36, 1.36), [prism([(-4.20, 0.16), (-3.42, 0.15), (-3.16, 0.6), (-3.36, 1.45), (-3.80, 1.0)], "x", 1.35 * k, 1.38 * k) for k in SIDES], moves="bucket")
        part("gravel", "earth_gravel", outwards(prism([(-4.05, 0.17), (-3.42, 0.16), (-3.17, 0.6), (-3.30, 1.36), (-3.62, 1.30), (-3.95, 0.72)], "x", -1.33, 1.33)), moves="gravel")
        for name, y in (("wheels_f", FA), ("wheels_r", RA)):
            part("tyres", "rubber_tyre", [cyl(R - 0.02, 0.58, "x", (TRACK * k, y, R), 18) for k in SIDES], moves=name)
            part("rims", "paint_yellow", [cyl(0.36, 0.60, "x", (TRACK * k, y, R), 10) for k in SIDES], moves=name)
        for name, p, q, across in (("tilt", TILT, TOP, (0,)), ("lift", LIFT, HOLD, (-0.30, 0.30))):
            part("rams", "paint_yellow", [tube([(x, *p), (x, *along(p, q, 0.72))], 0.075, 7) for x in across], moves=name)
            part("rod", "chrome_rod", [tube([(x, *along(p, q, 0.25)), (x, *q)], 0.05, 6) for x in across], moves=name + "_rod")
        part("beacon", "lamp_beacon", cyl(0.06, 0.15, "z", (0, 0.70, 3.44), 8))
        part("tails", "lamp_tail", [box(0.14, 0.05, 0.10, (0.52 * k, 3.13, 1.42)) for k in SIDES])
    else:
        part("body", "paint_yellow", prism([(-0.6, 0.8), (-0.6, 1.6), (1.4, 2.3), (3.2, 1.75), (3.2, 0.8)], "x", -0.65, 0.65), prism([(-0.7, 2.1), (-3.1, 0.4), (-2.1, 1.75)], "x", -0.5, 0.5))
        part("cab", "glass_dark", box(1.45, 1.5, 1.80, (0, 0.22, 2.45)))
        part("bucket", "metal_bucket", prism([(-4.24, 0.12), (-3.2, 0.12), (-3.1, 0.9), (-3.4, 1.5)], "x", -1.36, 1.36))
        part("tyres", "rubber_tyre", [box(2.64, 1.35, 1.45, (0, y, 0.725)) for y in (FA, RA)])
    save()

# --- It scrapes the bucket full, lifts it on the way, tips it over the heap or the hole ahead, and backs away.
# At each moment: how far ahead it is, how high the lowest point of the bucket, and how far that leans back.
EVERY = 17.0
way = smoothly(EVERY, (0.0, 0, 0.02, 0), (0.6, 0.05, 0.015, 0), (3.2, 1.55, 0.015, 0), (4.4, 1.85, 0.12, 19), (5.8, 1.60, 0.62, 25), (8.6, 2.35, 1.55, 36), (9.8, 2.60, 1.68, 30), (11.0, 2.65, 0.84, -31), (11.9, 2.60, 0.95, -32), (13.2, 1.8, 1.2, -8), (15.6, 0.10, 0.25, 0))
RIMS = [*scoop, (-4.40, 0.128), (-3.40, 0.125)]
ARMS, ROD, LINK = span(P0, P1), span(PIV, LOW), span(LOW, P2)
tilt, lift = Ram(TILT, TOP), Ram(LIFT, HOLD)


def work(t):
    ahead, high, back = way(t)
    low = min((y - P1[0]) * sin(-back) + (z - P1[1]) * cos(back) for y, z in RIMS)
    hinge = high - low
    hinge = (P0[0] - math.sqrt(ARMS ** 2 - (hinge - P0[1]) ** 2), hinge)
    arms = carried(P0, P1, P0, hinge)
    bucket = Matrix.Translation((0, *hinge)) @ Matrix.Rotation(rad(-back), 4, "X") @ Matrix.Translation((0, -P1[0], -P1[1]))
    foot = meet(on(arms, PIV), ROD, on(bucket, P2), LINK, side_of(PIV, P2, LOW))
    crank = carried(PIV, LOW, on(arms, PIV), foot)
    here = dict(arms=arms, bucket=bucket, crank=crank, link=carried(LOW, P2, foot, on(bucket, P2)))
    here["tilt"], here["tilt_rod"] = tilt(TILT, on(crank, TOP))
    here["lift"], here["lift_rod"] = lift(LIFT, on(arms, HOLD))
    here |= dict(machine=Matrix(), wheels_f=about((0, FA, R), "X", math.degrees(ahead / R)), wheels_r=about((0, RA, R), "X", math.degrees(ahead / R)))
    return {name: slid(y=-ahead) @ m for name, m in here.items()}


loads = {name: Load(lambda t: work(t)["bucket"], (0, -1, 0), (0, -3.6, 0.6), (0.7, 3.6), 10.3 + late, 3.2, 0.7) for name, late in (("gravel", 0), ("stones", 0.12))}
moving(EVERY, dict(machine=(None, (0, 0, 0)), wheels_f=("machine", (0, FA, R)), wheels_r=("machine", (0, RA, R)), arms=("machine", (0, *P0)), crank=("arms", (0, *PIV)), link=("crank", (0, *LOW)), bucket=("arms", (0, *P1)),
                   tilt=("machine", (0, *TILT)), tilt_rod=("tilt", (0, *TOP)), lift=("machine", (0, *LIFT)), lift_rod=("lift", (0, *HOLD)), gravel=(None, (0, *P1)), stones=(None, (0, *P1))),
       lambda t: {**work(t), **{name: load(t) for name, load in loads.items()}}, spins=("wheels_f", "wheels_r"), under=loads)

random.seed(3)
# --- Frames, axles, joint
part("frame_f", "paint_dark", [bevel(prism(fillet([(-2.18, 0.70), (-2.10, 1.02, 0.08), (-1.20, 1.20, 0.2), (-0.62, 1.20), (-0.55, 0.60), (-1.6, 0.56, 0.2)], segs=3), "x", 0.36 * k - 0.03, 0.36 * k + 0.03), (lambda p, d: True, 0.008), segs=1) for k in SIDES], box(0.70, 0.90, 0.10, (0, -1.35, 1.02)), box(0.70, 0.05, 0.44, (0, -0.62, 0.90)), detail=0.7)
tower = fillet([(-1.12, 0.95), (-1.16, 1.70, 0.2), (-1.04, 2.14, 0.13), (-0.88, 2.24, 0.13), (-0.70, 2.12, 0.13), (-0.56, 1.30, 0.3), (-0.56, 0.95)], segs=4)
part("tower", "paint_yellow", [bevel(prism(tower, "x", k * 0.375, k * 0.420), (lambda p, d: True, 0.008), segs=1) for k in SIDES], [bevel(prism(tower, "x", k * 0.580, k * 0.612), (lambda p, d: True, 0.008), segs=1) for k in SIDES], [box(0.20, 0.045, 0.62, (0.495 * k, -0.60, 1.28)) for k in SIDES], box(0.76, 0.05, 0.66, (0, -0.66, 1.42)), [bevel(prism(hull((-0.68, TILT[1]), TILT, 0.13, 0.085), "x", k * 0.085, k * 0.120), (lambda p, d: True, 0.005), segs=1) for k in SIDES], detail=1.3)
part("axles", "metal_black", [cyl(0.135, 2.44, "x", (0, y, R), 20) for y in (FA, RA)], [ball(0.27, (0, y, R), 20) for y in (FA, RA)], [cyl(0.21, 0.12, "x", (0.66 * k, y, R), 24, 0.012) for k in SIDES for y in (FA, RA)], detail=0.5)
part("joint", "metal_black", [bevel(prism([(-0.26, -0.60), (0.26, -0.60), (0.13, -0.18), (-0.13, -0.18)], "z", 0.90 + z - 0.026, 0.90 + z + 0.026), (lambda p, d: True, 0.006), segs=1) for z in (-0.23, 0.23)], [bevel(prism([(-0.13, -0.46), (0.13, -0.46), (0.30, 0.0), (-0.30, 0.0)], "z", 0.90 + z - 0.026, 0.90 + z + 0.026), (lambda p, d: True, 0.006), segs=1) for z in (-0.175, 0.175)], tube([(0, -0.70, 0.76), (0, 0.10, 0.76)], 0.045, 14))
part("frame_r", "paint_dark", [bevel(prism(fillet([(0.0, 0.60), (0.0, 1.30), (2.98, 1.30), (3.05, 0.90, 0.1), (2.2, 0.70, 0.2)], segs=3), "x", 0.42 * k - 0.03, 0.42 * k + 0.03), (lambda p, d: True, 0.008), segs=1) for k in SIDES], box(0.82, 0.05, 0.66, (0, 0.03, 0.95)), box(0.70, 1.6, 0.45, (0, 1.9, 0.98), 0.05), box(0.80, 0.06, 0.40, (0, 2.94, 1.08)), detail=0.7)
part("hoses", "rubber_seal", [hose((x, 0.05, 1.22), (x * 1.05, -0.16, 1.38), (x * 1.1, -0.42, 1.38), (x, -0.70, 1.12), n=6, r=0.017) for x in (-0.20, -0.12, 0.12, 0.20)], detail=0.6)
at = standing(TRACK, (FA, RA), R)
which = ["wheels_f" if m.translation.y < 0 else "wheels_r" for m in at]
part("tyre", "rubber_tyre", big_tyre(0.760, 0.290, 0.345, 40), at=at, moves=which, sharp=40)
part("tread", "rubber_tyre", chevrons(0.760, 0.290, 18, 0.040, 0.085), at=at, moves=which, detail=0.9)
part("rim", "paint_yellow", dished_rim(0.345, 0.290, 0.10, 32), at=at, moves=which)
part("hub", "paint_dark", cyl(0.17, 0.10, "x", (0.205, 0, 0), 30, 0.025), cyl(0.07, 0.03, "x", (0.265, 0, 0), 20, 0.008), at=at, moves=which)
part("nut", "metal_zinc", ring_bolts(0.205, 0.205, 12, 0.017), at=at, moves=which)

# --- Lift arms, crank, rams
carried_by("arms")
part("arms", "paint_yellow", [bevel(prism(strip(curve(arm_line, 3), list(np.interp(np.linspace(0, 1, 16), np.linspace(0, 1, 6), arm_width))), "x", 0.50 * k - 0.045, 0.50 * k + 0.045), (lambda p, d: abs(d.x) < 0.3, 0.012), segs=2, above=50) for k in SIDES], detail=1.6, sharp=35)
part("cross", "paint_yellow", [cyl(0.115, 0.915, "x", (0, *CROSS), 26)], [bevel(prism(hull(CROSS, (CROSS[0] - 0.02, CROSS[1] + 0.20), 0.15, 0.10), "x", k * 0.125, k * 0.165), (lambda p, d: True, 0.006), segs=1) for k in SIDES], detail=1.2)
part("crank", "paint_yellow", bevel(prism(fillet([(TOP[0] - 0.11, TOP[1] + 0.02, 0.10), (TOP[0] + 0.02, TOP[1] + 0.12, 0.10), (TOP[0] + 0.11, TOP[1] - 0.04, 0.10), (PIV[0] + 0.19, PIV[1] - 0.02, 0.15), (PIV[0] + 0.02, PIV[1] - 0.40, 0.3), (LOW[0] + 0.10, LOW[1] - 0.03, 0.10), (LOW[0] - 0.02, LOW[1] - 0.12, 0.10), (LOW[0] - 0.11, LOW[1] + 0.02, 0.10), (PIV[0] - 0.24, PIV[1] - 0.20, 0.3), (PIV[0] - 0.19, PIV[1] + 0.05, 0.2)], segs=4), "x", -0.055, 0.055), (lambda p, d: abs(d.x) < 0.3, 0.012), segs=2, above=50), cyl(0.125, 0.22, "x", (0, *PIV), 26, 0.01), detail=1.4, moves="crank")
part("link", "paint_dark", [bevel(prism(hull(LOW, P2, 0.085, 0.085), "x", k * 0.066, k * 0.106), (lambda p, d: True, 0.007), segs=1) for k in SIDES], moves="link")
for name, p, q, across, bore, bar, out, more in (("tilt", TILT, TOP, (0,), 0.085, 0.052, 0.34, tilt), ("lift", LIFT, HOLD, (-0.285, 0.285), 0.072, 0.045, 0.40, lift)):
    made = [ram(p, q, x, bore, bar, out, more.reach[1]) for x in across]
    eyes = [cyl(0.095, 0.036, "x", (0.076 * k, *TOP), 22, 0.006) for k in SIDES] if name == "tilt" else [a[0] for a, *_ in made]
    part("rams", "paint_yellow", [a[1:] for a, *_ in made], moves=name)
    part("glands", "metal_black", [c for _, _, c, _ in made], moves=name)
    part("rods", "chrome_rod", [b for _, b, *_ in made], moves=name + "_rod")
    part("ram_eyes", "paint_yellow", eyes, moves=name + "_rod")
for joint, *some in (("machine", [pin(0.355 * k, 0.632 * k, P0, 0.050) for k in SIDES], pin(-0.140, 0.140, TILT, 0.040), [pin(0.215 * k, 0.420 * k, LIFT, 0.040) for k in SIDES], cyl(0.055, 0.60, "z", (0, -0.32, 0.90), 20, 0.008)),
                     ("arms", pin(-0.185, 0.185, PIV, 0.050), [pin(0.415 * k, 0.612 * k, P1, 0.044) for k in SIDES], [pin(0.215 * k, 0.560 * k, HOLD, 0.040) for k in SIDES]), ("crank", pin(-0.118, 0.118, TOP, 0.036), pin(-0.170, 0.170, LOW, 0.038)), ("bucket", pin(-0.170, 0.170, P2, 0.038))):
    part("pins", "metal_worn", *some, moves=joint)

# --- Bucket, full of gravel
carried_by("bucket")
toward = Vector((-3.75, 0.95))
back = [tuple(Vector(p) - (toward - Vector(p)).normalized() * 0.030) for p in scoop]
part("bucket", "metal_bucket", prism(scoop + back[::-1], "x", -1.365, 1.365), [bevel(prism(fillet([(-4.22, 0.14), (-3.40, 0.125), (-3.165, 0.28), (-3.112, 0.62), (-3.13, 0.99), (-3.225, 1.32), (-3.40, 1.515), (-3.50, 1.42, 0.1), (-3.86, 0.92, 0.3)], segs=3), "x", k * 1.360, k * 1.392), (lambda p, d: True, 0.006), segs=1) for k in SIDES], [box(2.70, 0.10, 0.030, (0, -3.39, 1.525))], detail=1.8)
part("edge", "metal_teeth", [prism([(-4.40, 0.128), (-4.10, 0.128), (-4.10, 0.166), (-4.30, 0.166)], "x", -1.40, 1.40)], detail=0.8)
part("ears", "metal_bucket", [bevel(prism(fillet([(-3.20, 0.36), (-3.02, 0.40, 0.09), (-2.965, 0.55, 0.10), (-3.02, 0.68, 0.09), (-3.17, 0.78)], segs=4), "x", x - 0.020, x + 0.020), (lambda p, d: True, 0.005), segs=1) for k in SIDES for x in (0.425 * k, 0.578 * k)], [bevel(prism(fillet([(-3.17, 0.76), (-2.98, 0.82, 0.09), (-2.935, 0.96, 0.10), (-3.02, 1.08, 0.09), (-3.21, 1.20)], segs=4), "x", k * 0.118, k * 0.152), (lambda p, d: True, 0.005), segs=1) for k in SIDES], [prism([tuple(Vector(p) + (Vector(p) - toward).normalized() * w) for w, line in ((0.024, scoop[9:24]), (0.055, scoop[9:24][::-1])) for p in line], "x", x - 0.03, x + 0.03) for x in (-0.95, 0.95)])


def heap(x, y):
    u = abs(x) / 1.36
    t = (y + 4.30) / 1.10
    return 0.16 + 1.32 * smooth(np.float64(t), 0.0, 0.72) * (1 - 0.30 * u ** 3) + 1.1 * rough(x, y, 2) - 0.06


pile = mound(heap, np.linspace(-1.356, 1.356, 30), np.linspace(-4.20, -3.13, 15), 0.05)
pile = common(pile, prism([tuple(Vector(p) + (toward - Vector(p)).normalized() * 0.003) for p in scoop] + [(-3.42, 1.80), (-4.22, 1.80)], "x", -1.357, 1.357))
part("gravel", "earth_gravel", outwards(pile), sharp=70, detail=1.3, moves="gravel")
part("stones", "earth_stone", scattered(pile, 46, lambda: (random.uniform(-1.25, 1.25), random.uniform(-3.95, -3.30)), (0.018, 0.055)), sharp=20, detail=0.6, moves="stones")

# --- Hood, tail, fenders
carried_by("machine")
bend = Bend(hood_how, x=(-0.55, -0.36, -0.18, 0, 0.18, 0.36, 0.55), y=(1.5, 2.0, 2.4, 2.65, 2.85, 3.02), z=(1.4, 1.65, 1.9, 2.05, 2.2))
hood = pillow(fillet(hood_side, segs=5), "x", -0.66, 0.66, 0.045, 4)
side_vent, tail_vent = fillet([(1.80, 1.66, 0.03), (2.74, 1.66, 0.03), (2.52, 1.98, 0.05), (1.80, 2.13, 0.03)], segs=3), fillet([(-0.46, 1.30, 0.04), (0.46, 1.30, 0.04), (0.44, 1.76, 0.05), (-0.44, 1.76, 0.05)], segs=3)
hood = cut(hood, [ring(fillet([(1.20, 1.26, 0.03), (1.70, 1.26, 0.03), (1.70, 2.22, 0.03), (1.20, 2.23, 0.03)], segs=3), 0.007, "x", k * 0.64, k * 0.72) for k in SIDES], [ring(fillet([(1.74, 1.26, 0.03), (2.96, 1.26, 0.03), (2.96, 1.72, 0.10), (2.66, 1.98, 0.12), (1.74, 2.21, 0.03)], segs=3), 0.007, "x", k * 0.64, k * 0.72) for k in SIDES], [prism(side_vent, "x", k * 0.635, k * 0.72) for k in SIDES], prism(tail_vent, "y", 3.10, 3.4), [box(0.04, 0.11, 0.075, (0.655 * k, y, 1.50), 0.010) for k in SIDES for y in (1.61, 1.84)])
part("hood", "paint_yellow", bend(hood), detail=1.7)
part("vent_back", "plastic_black", bend([prism(offset(side_vent, 0.002), "x", k * 0.628, k * 0.638) for k in SIDES] + [prism(offset(tail_vent, 0.002), "y", 3.092, 3.104)]), detail=0.4)
part("vents", "paint_dark", bend([common(move(rot(box(0.036, 1.2, 0.006), 0, 38 * k), k * 0.651, 2.25, 1.685 + 0.036 * i), prism(offset(side_vent, -0.002), "x", k * 0.5, k * 0.8)) for k in SIDES for i in range(12)] + [common(move(rot(box(1.0, 0.036, 0.006), -38), 0, 3.132, 1.325 + 0.040 * i), prism(offset(tail_vent, -0.002), "y", 2.9, 3.4)) for i in range(11)]), detail=0.6)
part("locks", "metal_black", bend([box(0.016, 0.08, 0.028, (0.644 * k, y, 1.50), 0.005) for k in SIDES for y in (1.61, 1.84)]))
part("tail", "paint_dark", pillow(fillet([(-1.12, 3.00, 0.08), (1.12, 3.00, 0.08), (1.12, 3.20, 0.14), (0.75, 3.36, 0.3), (-0.75, 3.36, 0.3), (-1.12, 3.20, 0.14)], segs=5), "z", 0.72, 1.16, 0.05, 4), [box(0.06, 0.14, 0.12, (0.14 * k, 3.36, 0.90), 0.01) for k in SIDES], cyl(0.024, 0.36, "x", (0, 3.40, 0.90), 14), detail=1.1)
part("tail_tape", "stripe_red_white", [box(0.62, 0.004, 0.10, (0.50 * k, 3.3615, 1.05)) for k in SIDES])
part("tail_words", "paint_dark", [box(0.24, 0.02, 0.18, (0.55 * k, 3.17, 1.26), 0.01) for k in SIDES], [box(0.03, 0.10, 0.10, (0.55 * k, 3.14, 1.20)) for k in SIDES])
part("tails", "lamp_tail", [box(0.10, 0.012, 0.13, (0.60 * k, 3.184, 1.265), 0.004) for k in SIDES])
part("turn_r", "lamp_amber", [box(0.08, 0.012, 0.13, (0.49 * k, 3.184, 1.265), 0.004) for k in SIDES])
arc = lambda y, r, a, b, n=14: circle(r, (y, R), n, a, b)  # noqa: E731
part("fenders", "paint_yellow", [prism(arc(RA, 0.945, 18, 162) + arc(RA, 0.925, 18, 162)[::-1], "x", 0.62 * k, 1.365 * k) for k in SIDES], [prism(arc(RA, 0.955, 18, 162) + arc(RA, 0.895, 18, 162)[::-1], "x", 1.355 * k, 1.375 * k) for k in SIDES], detail=1.2)
part("fenders_f", "paint_yellow", [prism(arc(FA, 0.945, 20, 95) + arc(FA, 0.925, 20, 95)[::-1], "x", 0.76 * k, 1.365 * k) for k in SIDES], [prism(arc(FA, 0.955, 20, 95) + arc(FA, 0.895, 20, 95)[::-1], "x", 1.355 * k, 1.375 * k) for k in SIDES], [tube([(0.60 * k, -0.72, 1.36), (0.84 * k, -0.95, 1.36), (0.90 * k, -1.02, 1.395)], 0.030, 10, 0.05) for k in SIDES], detail=1.2)
part("stack", "metal_rusty", tube([(0.36, 1.42, 2.26), (0.36, 1.42, 2.66), (0.36, 1.52, 2.80)], 0.055, 14, 0.07))
part("cleaner", "plastic_black", turned([(0, 0), (0, 0.055), (0.12, 0.055), (0.13, 0.11), (0.26, 0.12), (0.30, 0.09), (0.31, 0.0)], 22, "z", (-0.34, 1.45, 2.280)))
part("words", "paint_decal", bend([move(rot(letters("PC-02", 0.13), z=90 * k), 0.661 * k, 1.45, 1.86) for k in SIDES], fine=False))
part("words", "paint_decal", [move(rot(letters("18 T", 0.15), z=90 * k), 0.5455 * k, -1.72, 1.80) for k in SIDES], moves="arms")

# --- Platform, steps, rails
part("platform", "paint_dark", bevel(prism(fillet([(-1.12, -0.58, 0.08), (1.12, -0.58, 0.08), (1.12, 0.66, 0.05), (0.62, 1.08), (-0.62, 1.08), (-1.12, 0.66, 0.05)], segs=3), "z", 1.465, 1.535), (lambda p, d: abs(d.z) < 0.2, 0.008), segs=1), [box(0.80, 0.08, 0.20, (0, y, 1.38)) for y in (0.05, 0.92)], [cyl(0.075, 0.09, "z", (0.55 * k, y, 1.575), 16) for k in SIDES for y in (-0.34, 0.84)], [bevel(box(0.52, 0.86, 0.56, (0.76 * k, 0.12, 1.19)), (lambda p, d: True, 0.03), segs=2) for k in SIDES])
part("grip", "metal_galvanised", [box(0.26, 0.030, 0.008, (0.965 * k, -0.48 + 0.08 * i, 1.536)) for k in SIDES for i in range(14)], detail=0.7)
part("steps", "metal_black", [box(0.030, 0.035, 0.62, (1.06 * k, y, 1.02)) for k in SIDES for y in (-0.22, 0.28)], [box(0.16, 0.53, 0.028, (1.10 * k, 0.03, z), 0.005) for k in SIDES for z in (0.72, 0.98, 1.24)])
part("rails", "metal_black", [rail((1.08 * k, -0.50, 1.53), (1.08 * k, -0.50, 2.46), (1.08 * k, -0.24, 2.56), (1.08 * k, -0.24, 1.53)) for k in SIDES], [rail((1.08 * k, 0.40, 1.53), (1.08 * k, 0.40, 2.50), (1.08 * k, 0.60, 2.55), (1.08 * k, 0.62, 1.53)) for k in SIDES])

# --- Cab
cab_bend = Bend(cab_how, x=(-0.68, -0.5, -0.25, 0, 0.25, 0.5, 0.68), y=(-0.55, -0.4, -0.2, 0.1, 0.6, 0.8, 0.95), z=(1.8, 2.1, 2.4, 2.7, 2.95, 3.15, 3.25))
outline = fillet(cab_side, segs=5)
at_ = lambda x, s, h: cab_bend.point(x, float(np.interp(1.95 + s, (1.82, 2.40, 2.80, 3.16), (-0.602, -0.618, -0.560, -0.46))) - h, 1.95 + s)  # noqa: E731
front = fillet([(-0.675, 1.84, 0.06), (0.675, 1.84, 0.06), (0.675, 3.14, 0.10), (-0.675, 3.14, 0.10)], segs=4)
door = fillet([(-0.42, 1.655, 0.04), (0.56, 1.655, 0.04), (0.56, 3.23, 0.05), (-0.24, 3.215, 0.08), (-0.46, 2.40, 0.5)], segs=4)
door_glass = fillet([(-0.40, 1.98, 0.05), (0.50, 1.98, 0.05), (0.50, 3.16, 0.06), (-0.24, 3.145, 0.10), (-0.425, 2.42, 0.5)], segs=4)
rear_side = fillet([(0.63, 1.98, 0.05), (0.965, 1.98, 0.05), (0.985, 2.45, 0.5), (0.905, 3.13, 0.06), (0.63, 3.16, 0.05)], segs=4)
cabin("paint_dark", outline, -0.76, 0.76, cab_bend, front=(front,), back=(fillet([(-0.62, 2.40, 0.06), (0.62, 2.40, 0.06), (0.62, 3.12, 0.08), (-0.62, 3.12, 0.08)], segs=4),), left=(door_glass, rear_side), right=(door_glass, rear_side), doors=[(k, door) for k in SIDES],
      cuts=[box(0.05, 0.12, 0.08, (0.76 * k, 0.44, 1.84), 0.012) for k in SIDES], wipe=[(*at_(0.10, -0.02, 0), 0.92)], detail=1.6)
top, lamp_boxes, lamp_lens = cab_roof(0.675, -0.41, 0.93, 3.340)
part("roof", "paint_yellow", top, detail=1.3, sharp=40)
part("handles", "plastic_black", cab_bend([box(0.018, 0.10, 0.028, (0.747 * k, 0.44, 1.84), 0.005) for k in SIDES]))
part("wiper", "plastic_black", wiper(at_, 0.10, 0.02, 0.40, (0.05, 0.10), (-0.02, 0.80)))
part("cab_floor", "plastic_dash", cab_bend(box(1.40, 1.42, 0.03, (0, 0.24, 1.672)), fine=False), detail=0.5)
soft, stand = seat(0, 0.42, 2.10)
part("seat", "fabric_seat", soft, detail=0.6)
part("seat_base", "plastic_black", stand, box(0.34, 0.34, 0.26, (0, 0.42, 1.81)), [bevel(box(0.12, 0.44, 0.16, (0.34 * k, 0.34, 2.10)), (lambda p, d: True, 0.025), segs=2) for k in SIDES], [box(0.09, 0.09, 0.36, (0.34 * k, 0.40, 1.85)) for k in SIDES], detail=0.5)
part("dash", "plastic_dash", bevel(box(0.44, 0.20, 0.30, (0, -0.32, 2.20)), (lambda p, d: True, 0.04), segs=2), tube([(0, -0.32, 2.08), (0, -0.36, 1.68)], 0.06, 12), detail=0.6)
part("wheel", "plastic_black", [move(rot(m, 34), 0, -0.16, 2.40) for m in (torus(0.195, 0.015, segs=26, sides=7), cyl(0.055, 0.045, "z", (0, 0, -0.005), 16, 0.012), box(0.36, 0.036, 0.016, r=0.006), box(0.036, 0.18, 0.016, (0, -0.09, 0), 0.006))], tube([(0, -0.28, 2.26), (0, -0.17, 2.39)], 0.026), detail=0.5)
part("sticks", "plastic_black", [tube([(-0.34 + 0.05 * i, 0.18, 2.16), (-0.34 + 0.05 * i, 0.16, 2.30)], 0.010, 8) for i in (0, 1)], [ball(0.022, (-0.34 + 0.05 * i, 0.158, 2.315), 10) for i in (0, 1)], detail=0.5)
eye, lit = beacon((0, 0.58, 3.411), 0.95)
part("beacon_foot", "plastic_black", eye)
part("beacon", "lamp_beacon", lit)
lamps = [work_lamp(0.78 * k, -0.93, 1.62, 1, 4) for k in SIDES]
part("lamp_boxes", "plastic_black", lamp_boxes, [a for a, _ in lamps], [tube([(0.78 * k, -0.90, 1.57), (0.70 * k, -0.86, 1.48), (0.605 * k, -0.86, 1.48)], 0.016, 8, 0.03) for k in SIDES])
part("lamp_lens", "lamp_head", lamp_lens, [b for _, b in lamps])
heads = [mirror_head(1.06 * k, -0.62, 2.76, 0.20, 0.34) for k in SIDES]
part("mirrors", "plastic_black", [a for a, _ in heads])
part("mirror_glass", "chrome_mirror", [b for _, b in heads])
part("mirror_arms", "metal_black", [tube([cab_bend.point(0.745 * k, -0.47, 2.92), (0.96 * k, -0.66, 3.00), (1.06 * k, -0.66, 2.92)], 0.013, 8, 0.05) for k in SIDES])
save()
