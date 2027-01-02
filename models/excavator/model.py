# texture: 4096
# Crawler excavator of the 22 t class, digging: tracks, house with a rounded counterweight, curved cab, boom, arm, bucket. Metres, Z up, the arm points to -Y.
# joined: beacon* *, strobe* *, led_* *, bar_a* *, bar_b* *, boom pins, arm pins, boom_plates pins, arm_plates pins, rams pins, links pins, ears pins, deck pins, boom_plates boom, arm_plates arm, rollers roll_pins, ears bucket, wheel sprocket, wheel idler, frame frame, stack stack, stack hood, sticks sticks, boom boom, arm arm, hoses clamps, hoses hoses, hoses valve, pins ram_eyes, rods rams, clods soil, more_clods soil, clods more_clods, clods bucket, more_clods bucket, soil bucket, wear soil, wear clods, wear more_clods
from kit import *
from moves import Load, Ram, carried, far as span, meet, moving, on, side_of, slid, slope as slant, smoothly

F, K, T, B = (-0.10, 1.72), (-1.87, 3.52), (-5.18, 4.28), (-4.78, 1.41)   # foot of the boom, its bend, its tip, the hinge of the bucket
G, H, C = (-0.80, 1.27), (-2.20, 3.44), (-2.10, 4.21)                     # boom rams: foot and eye. Foot of the arm ram
far = (Vector(B) - Vector(T)).length
d, n = (Vector(B) - Vector(T)) / far, Vector((-(T[1] - B[1]), -(B[0] - T[0]))) / far
on_arm = lambda u, v: tuple(Vector(T) + d * u + n * v)  # noqa: E731
A, L, Q = on_arm(-0.60, 0.22), on_arm(far - 0.42, 0.0), on_arm(0.32, 0.53)
E, J = (B[0] - 0.42, B[1] + 0.06), (B[0] - 0.61, B[1] + 0.61)
from_b = lambda pts: [(B[0] + p[0], B[1] + p[1], *p[2:]) for p in pts]  # noqa: E731

boom_line = curve([F, (-0.92, 2.72), (-1.62, 3.36), (-2.45, 3.71), (-3.7, 3.99), (-4.62, 4.175)], 4)
boom_width = [float(table(t, (0, 0.34), (0.22, 0.62), (0.42, 0.84), (0.55, 0.80), (0.8, 0.58), (1, 0.44))) for t in np.linspace(0, 1, len(boom_line))]
arm_side = [on_arm(*p) for p in ((-0.73, 0.14), (-0.71, 0.33), (-0.48, 0.42), (0.30, 0.37), (1.60, 0.245), (2.50, 0.165), (far - 0.10, 0.12), (far - 0.10, -0.12), (2.50, -0.15), (1.30, -0.235), (0.25, -0.30), (-0.16, -0.25), (-0.50, 0.03))]
shell_out = curve([(0.16, -0.145), (-0.28, -0.155), (-0.64, -0.32), (-0.85, -0.68), (-0.74, -1.06), (-0.36, -1.30), (0.10, -1.36), (0.34, -1.365)], 4)
belly = 0.94  # the middle of the cab, across


def cab_how(x, y, z):
    a = np.abs(x - belly) / 0.49
    k = table(z, (1.10, 0.985), (1.55, 1.0), (2.05, 1.0), (2.50, 0.970), (2.96, 0.895))
    return belly + (x - belly) * k, y + 0.10 * a ** 2.6 * smooth(y, -0.95, -1.70) - 0.03 * a ** 2 * smooth(y, -0.05, 0.15), z - 0.045 * a ** 2 * smooth(z, 2.70, 2.95)


def house_how(x, y, z):
    a = np.abs(x) / 1.36
    k = table(z, (1.05, 0.988), (1.30, 1.004), (1.60, 1.008), (1.90, 0.996), (2.10, 0.965))
    return x * k, y, z - 0.03 * a ** 3 * smooth(z, 1.85, 2.08) + 0.035 * (1 - np.clip(np.abs(x) / 0.85, 0, 1) ** 2) * smooth(z, 2.10, 2.32)


cab_side = [(-1.46, 1.12, 0.05), (-1.64, 1.27, 0.12), (-1.715, 1.70, 0.5), (-1.635, 2.30, 0.9), (-1.36, 2.86, 0.16), (-0.95, 2.945, 0.6), (-0.10, 2.925, 0.12), (0.10, 2.78, 0.10), (0.12, 1.12, 0.05)]
right_side = [(-1.50, 1.12, 0.04), (-1.56, 1.45, 0.14), (-1.28, 1.74, 0.16), (-0.52, 1.80, 0.12), (-0.34, 2.04, 0.12), (1.99, 2.07, 0.03), (1.99, 1.12, 0.03)]
back_arc = [(2.83 * sin(a), 2.83 * cos(a)) for a in np.linspace(27.5, -27.5, 21)]
weight_plan = fillet([(-1.31, 2.00, 0.105), (1.31, 2.00, 0.105), (1.31, back_arc[0][1], 0.16), *back_arc[1:-1], (-1.31, back_arc[-1][1], 0.16)], segs=6)


def track(count):
    """Where the shoes go: round the sprocket and the idler, a little slack on top."""
    r, y0, y1, z = 0.36, -1.83, 1.83, 0.46
    line = [(y0 - r * sin(t), z - r * cos(t)) for t in np.linspace(0, 180, 40)] + [(y0 + (y1 - y0) * t, z + r - 0.030 * sin(180 * ((t * 3) % 1))) for t in np.linspace(0.005, 0.995, 120)] + [(y1 + r * sin(t), z + r * cos(t)) for t in np.linspace(0, 180, 40)] + [(y1 + (y0 - y1) * t, z - r) for t in np.linspace(0.01, 0.99, 60)]
    p = np.array(line + line[:1])
    far_ = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))])
    at = lambda s: np.array([np.interp(s % far_[-1], far_, p[:, i]) for i in (0, 1)])  # noqa: E731
    spots = []
    for i in range(count):
        s = far_[-1] * i / count
        way = at(s + 0.09) - at(s - 0.09)
        middle = (at(s + 0.09) + at(s - 0.09)) / 2 * 0.5 + at(s) * 0.5
        spots.append((middle, math.atan2(way[1], way[0])))
    return spots


# --- From far away
if LOD:
    near = LOD == 2
    if near:
        few = lambda pts, k: pts[::k]  # noqa: E731
        boom = strip(few(boom_line, 3), few(boom_width, 3))
        part("boom", "paint_yellow", prism(boom, "x", -0.21, 0.21), moves="boom")
        part("arm", "paint_yellow", prism(arm_side, "x", -0.15, 0.15), moves="arm")
        for name, p, q, r, bar, out, across in (("lift", G, H, 0.075, 0.046, 1.45, (-0.305, 0.305)), ("crowd", C, A, 0.080, 0.05, 1.95, (0,)), ("curl", Q, J, 0.068, 0.043, 1.1, (0,))):
            part("rams", "paint_yellow", [tube([(x, *p), (x, *along(p, q, out))], r, 8) for x in across], moves=name)
            part("bars", "metal_aluminium", [tube([(x, *along(p, q, out - 0.7)), (x, *q)], bar, 6) for x in across], moves=name + "_rod")
        carried_by("house")
        part("yellow", "paint_yellow", prism(fillet(right_side, segs=1), "x", -1.36, -0.44), prism([(0.22, 1.12), (1.99, 1.12), (1.99, 2.07), (0.22, 2.04)], "x", -0.44, 1.36), prism([(-1.31, 2.0), (1.31, 2.0), (1.31, 2.48), (0.7, 2.74), (0, 2.83), (-0.7, 2.74), (-1.31, 2.48)], "z", 1.06, 2.10), box(1.6, 1.36, 0.26, (0, 1.26, 2.18)))
        cab = fillet(cab_side, segs=1)
        part("cab", "paint_yellow", prism([(-1.46, 1.12), (-1.64, 1.27), (-1.70, 1.62), (0.12, 1.62), (0.12, 1.12)], "x", belly - 0.49, belly + 0.49), prism([(-1.40, 2.82), (-0.95, 2.945), (-0.10, 2.925), (0.10, 2.80)], "x", belly - 0.45, belly + 0.45))
        part("glass", "glass_dark", prism([(-1.70, 1.62), (-1.63, 2.30), (-1.40, 2.82), (0.08, 2.80), (0.10, 1.62)], "x", belly - 0.475, belly + 0.475))
        part("deck", "paint_dark", box(2.60, 3.4, 0.10, (0, 0.30, 1.07)))
        part("stack", "metal_rusty", cyl(0.05, 0.42, "z", (-0.45, 1.65, 2.46), 7))
        part("beacon", "lamp_beacon", cyl(0.06, 0.16, "z", (belly + 0.20, -0.12, 3.02), 8))
        carried_by(None)
        part("dark", "paint_dark", cyl(0.62, 0.30, "z", (0, 0, 0.92), 12), box(2.0, 1.3, 0.32, (0, 0, 0.72)), [box(0.36, 3.2, 0.40, (1.19 * k, 0, 0.46)) for k in SIDES])
        belt = [(-1.83 - 0.42 * sin(t), 0.46 - 0.46 * cos(t)) for t in np.linspace(0, 180, 7)] + [(1.83 + 0.42 * sin(t), 0.46 + 0.46 * cos(t)) for t in np.linspace(0, 180, 7)]
        part("tracks", "metal_track", [frame(belt, offset(belt, -0.10), "x", 1.19 * k - 0.30, 1.19 * k + 0.30) for k in SIDES], [cyl(0.34, 0.12, "x", (1.19 * k, y, 0.46), 10) for k in SIDES for y in (-1.83, 1.83)])
        part("bucket", "metal_bucket", prism(from_b(few(shell_out, 3) + [(0.36, -1.33)]), "x", -0.60, 0.60), moves="bucket")
        part("rocker", "metal_bucket", tube([(0, *L), (0, *J)], 0.06, 4), moves="rocker")
        part("link", "metal_bucket", tube([(0, *J), (0, *E)], 0.06, 4), moves="link")
    else:
        carried_by("house")
        part("yellow", "paint_yellow", prism([F, K, T], "x", -0.21, 0.21), prism([A, on_arm(0.3, 0.4), B], "x", -0.15, 0.15), box(2.7, 2.9, 1.0, (0, 1.30, 1.56)))
        part("digs", "metal_track", prism(from_b([(-0.3, 0), (-0.8, -0.9), (0.3, -1.36)]), "x", -0.6, 0.6))
        part("cab", "glass_dark", box(0.95, 1.7, 1.75, (belly, -0.75, 2.05)))
        part("tracks", "metal_track", [box(0.60, 4.4, 0.92, (1.19 * k, 0, 0.46)) for k in SIDES], moves="")
    save()

# --- It digs in front of it, in the hole that is there (pit or trench): below the ground nobody sees the bucket. It turns to its left, opens the bucket over the lorry there, and comes back, high until it is past it.
# At each moment: how far ahead the hinge of the bucket is, how high its lowest point, how far it is curled, and where the house looks.
EVERY = 18.0
way = smoothly(EVERY, (0.0, 6.5, -0.10, -42, 0), (1.9, 5.7, -0.58, -18, 0), (3.7, 4.8, -0.36, 16, 0), (5.1, 4.5, 0.45, 60, 2), (6.4, 4.8, 1.5, 70, 18), (8.8, 6.1, 3.05, 54, 66), (9.4, 6.3, 3.1, 46, 70), (10.9, 6.45, 3.1, -48, 70), (11.6, 6.45, 3.1, -52, 69), (13.3, 6.4, 3.1, -50, 33), (15.0, 6.3, 1.3, -46, 7), (16.5, 6.6, 0.45, -42, 0))
RIMS = shell_out + [(0.545, -1.370)]
lift, crowd, curl = Ram(G, H), Ram(C, A), Ram(Q, J)


def dig(t):
    ahead, high, turn, swing = way(t)
    hinge = (-ahead, high - min(y * sin(turn) + z * cos(turn) for y, z in RIMS))
    tip = meet(F, span(F, T), hinge, far, side_of(F, B, T))
    boom, arm = carried(F, T, F, tip), carried(T, B, tip, hinge)
    bucket = Matrix.Translation((0, *hinge)) @ Matrix.Rotation(rad(turn), 4, "X") @ Matrix.Translation((0, -B[0], -B[1]))
    knee = meet(on(arm, L), span(L, J), on(bucket, E), span(J, E), side_of(L, E, J))
    here = dict(boom=boom, arm=arm, bucket=bucket, rocker=carried(L, J, on(arm, L), knee), link=carried(J, E, knee, on(bucket, E)))
    here["lift"], here["lift_rod"] = lift(G, on(boom, H))
    here["crowd"], here["crowd_rod"] = crowd(on(boom, C), on(arm, A))
    here["curl"], here["curl_rod"] = curl(on(arm, Q), knee)
    here["house"] = Matrix()
    house = Matrix.Rotation(rad(swing), 4, "Z")
    return {name: house @ m for name, m in here.items()}


# The soil fills the bucket as it drags through the ground, and slides out of its mouth into the lorry.
loads = {name: Load(lambda t: dig(t)["bucket"], (0, 1, 0), (0, B[0] - 0.2, B[1] - 1.0), (2.8, 4.3), 10.15 + late, 1.3, 0.55, 1.0) for name, late in (("soil", 0), ("clods", 0.14), ("more_clods", 0.28))}
pose = lambda t: {**dig(t), **{name: load(t) for name, load in loads.items()}}  # noqa: E731
joints = dict(house=(None, (0, 0, 1)), boom=("house", (0, *F)), arm=("boom", (0, *T)), bucket=("arm", (0, *B)), rocker=("arm", (0, *L)), link=("rocker", (0, *J)), lift=("house", (0, *G)), lift_rod=("lift", (0, *H)),
              crowd=("boom", (0, *C)), crowd_rod=("crowd", (0, *A)), curl=("arm", (0, *Q)), curl_rod=("curl", (0, *J)), soil=(None, (0, *B)), clods=(None, (0, *B)), more_clods=(None, (0, *B)))
moving(EVERY, joints, pose, under=(*loads, "bucket"))
bends = [slant(*(on(here["house"].inverted() @ here["arm"], p) for p in (T, B))) for here in (dig(EVERY * i / 90) for i in range(90))]

random.seed(4)
# --- Tracks: shoes with three grousers, the chain under them, rollers, sprocket, idler, frame
shoe = prism([(-0.092, 0.060), (0.092, 0.060), (0.092, 0.074), (0.080, 0.074), (0.075, 0.100), (0.063, 0.100), (0.058, 0.074), (0.009, 0.074), (0.005, 0.097), (-0.005, 0.097), (-0.009, 0.074), (-0.058, 0.074), (-0.063, 0.100), (-0.075, 0.100), (-0.080, 0.074), (-0.092, 0.074)], "x", -0.30, 0.30)
link = merged([prism([(-0.095, -0.045), (-0.070, -0.0675), (0.070, -0.0675), (0.095, -0.045), (0.095, 0.0575), (-0.095, 0.0575)], "x", 0.075 * k - 0.017, 0.075 * k + 0.017) for k in SIDES] + [cyl(0.021, 0.21, "x", (0, 0.082, 0), 5)])
spots, groups = track(49), 7
for g in range(groups):
    at = [Matrix.Translation((1.19 * k, p[0], p[1])) @ Matrix.Rotation(a, 4, "X") for k in SIDES for i, (p, a) in enumerate(spots) if i % groups == g]
    at = at[g % 5:] + at[:g % 5]
    part(f"shoes{g}", "metal_track", copy(shoe), at=at, sharp=25)
    part(f"links{g}", "metal_track", copy(link), at=at, detail=0.5)
frame_top = [(-1.32, 0.375), (1.32, 0.375), (1.40, 0.43), (1.40, 0.56), (0.9, 0.635), (-0.9, 0.635), (-1.35, 0.57), (-1.42, 0.44)]
part("track_frame", "paint_dark", [bevel(prism(frame_top, "x", 1.19 * k - 0.145, 1.19 * k + 0.145), (lambda p, d_: True, 0.018), segs=2) for k in SIDES] + [box(0.030, 0.62, 0.050, (1.19 * k + 0.150 * j, y, 0.300)) for k in SIDES for j in SIDES for y in (-0.85, 0.05, 0.95)] + [box(0.022, 0.34, 0.20, (1.348 * k, y, 0.49), 0.006) for k in SIDES for y in (-0.55, 0.65)]
     + [box(0.16, 0.12, 0.12, (1.19 * k, -1.455, 0.47), 0.02) for k in SIDES], detail=1.2)
part("rollers", "metal_track", [turned([(-0.11, 0.078), (-0.105, 0.105), (-0.092, 0.105), (-0.090, 0.082), (0.090, 0.082), (0.092, 0.105), (0.105, 0.105), (0.11, 0.078), (0.11, 0), (-0.11, 0)], 12, "x", (1.19 * k, y, 0.2505)) for k in SIDES for y in np.linspace(-1.28, 1.28, 8)] + [cyl(0.050, 0.17, "x", (1.19 * k, y, 0.672), 16, 0.01) for k in SIDES for y in (-0.62, 0.60)], detail=0.6)
part("roll_pins", "metal_black", [cyl(0.028, 0.27, "x", (1.19 * k, y, 0.2505), 6) for k in SIDES for y in np.linspace(-1.28, 1.28, 8)] + [box(0.022, 0.075, 0.15, (1.19 * k + 0.125 * j, y, 0.305)) for k in SIDES for j in SIDES for y in np.linspace(-1.28, 1.28, 8)] + [box(0.03, 0.05, 0.10, (1.19 * k + 0.10 * k, y, 0.66)) for k in SIDES for y in (-0.62, 0.60)], detail=0.4)
teeth = [(0.272 + (0.050 if i % 4 in (1, 2) else -0.002), 360 * i / 84) for i in range(84)]
part("sprocket", "metal_track", [cut(prism([(1.83 + r * cos(a), 0.46 + r * sin(a)) for r, a in teeth], "x", 1.19 * k - 0.035, 1.19 * k + 0.035)) for k in SIDES], detail=0.8)
part("idler", "metal_track", [turned([(-0.10, 0), (-0.10, 0.10), (-0.045, 0.12), (-0.045, 0.255), (-0.10, 0.275), (-0.10, 0.290), (-0.040, 0.290), (-0.036, 0.322), (0.036, 0.322), (0.040, 0.290), (0.10, 0.290), (0.10, 0.275), (0.045, 0.255), (0.045, 0.12), (0.10, 0.10), (0.10, 0)], 20, "x", (1.19 * k, -1.83, 0.46)) for k in SIDES], detail=0.8)
part("wheel", "paint_dark", [cyl(0.215, 0.17, "x", (1.19 * k + 0.08 * k, 1.83, 0.46), 20, 0.03) for k in SIDES] + [cyl(0.15, 0.06, "x", (1.19 * k + 0.19 * k, 1.83, 0.46), 16, 0.012) for k in SIDES] + [cyl(0.055, 0.29, "x", (1.19 * k, -1.83, 0.46), 12, 0.01) for k in SIDES] + [box(0.030, 0.42, 0.10, (1.19 * k + 0.130 * j, -1.66, 0.46), 0.008) for k in SIDES for j in SIDES] + [box(0.24, 0.50, 0.24, (1.19 * k, 1.56, 0.46), 0.03) for k in SIDES])
part("wheel_bolts", "metal_zinc", [cyl(0.013, 0.016, "x", (1.19 * k + 0.170 * k, 1.83 + 0.185 * cos(a), 0.46 + 0.185 * sin(a)), 6) for k in SIDES for a in range(0, 360, 30)], detail=0.6)

# --- Middle: X frame, slewing ring, deck
leg = lambda k, j: prism([(0.30 * k, 0.25 * j), (0.30 * k, 0.72 * j), (1.055 * k, 1.05 * j), (1.055 * k, 0.55 * j)], "z", 0.46, 0.635)  # noqa: E731
part("frame", "paint_dark", [bevel(outwards(leg(k, j)), (lambda p, d_: True, 0.02), segs=2) for k in SIDES for j in SIDES] + [bevel(box(1.05, 1.52, 0.38, (0, 0, 0.72)), (lambda p, d_: True, 0.05), segs=2), cyl(0.60, 0.10, "z", (0, 0, 0.935), 48)], detail=0.8)
part("ring", "metal_worn", cyl(0.64, 0.085, "z", (0, 0, 1.00), 56, 0.01), detail=0.6)
part("ring_bolts", "metal_zinc", [cyl(0.013, 0.02, "z", (0.622 * cos(a), 0.622 * sin(a), 0.951), 6) for a in range(0, 360, 20)], detail=0.5)
carried_by("house")
part("deck", "paint_dark", bevel(prism([(-1.35, -1.46), (-0.40, -1.46), (-0.40, -0.98), (0.40, -0.98), (0.40, -1.36), (1.41, -1.36), (1.41, 0.2), (1.33, 0.25), (1.33, 2.06), (-1.35, 2.06)], "z", 1.035, 1.118), (lambda p, d_: True, 0.012), segs=1),
     [bevel(prism([(-1.00, 1.11), (-1.00, 1.30), (-0.70, 1.42), (0.20, 1.98), (0.34, 1.98), (0.34, 1.11)], "x", x - 0.022, x + 0.022), (lambda p, d_: True, 0.006), segs=1) for x in (-0.375, -0.235, 0.235, 0.375)], detail=0.8)

# --- House: doors with real gaps, grilles, handles. The hood and the counterweight
bend = Bend(house_how, x=(-1.30, -1.1, -0.8, -0.5, -0.25, 0, 0.25, 0.5, 0.8, 1.1, 1.30), z=(1.3, 1.45, 1.6, 1.75, 1.9, 2.0))
right = pillow(fillet(right_side, segs=5), "x", -1.36, -0.44, 0.020, 2)
left = pillow(fillet([(0.24, 1.12, 0.03), (0.24, 2.045, 0.05), (1.99, 2.07, 0.03), (1.99, 1.12, 0.03)], segs=4), "x", 0.44, 1.36, 0.020, 2)
rounded = (lambda p, d_: abs(p.x) > 1.34 and p.z > 1.9 and abs(d_.y) > 0.9, 0.09)
house = union(right, left, box(0.90, 1.60, 0.93, (0, 1.19, 1.585)))
house = bevel(clean(house), (lambda p, d_: abs(p.x) > 1.30 and p.z > 1.95 and abs(d_.y) > 0.9, 0.05), segs=3)
doors = [([(0.32, 1.17, 0.03), (1.10, 1.17, 0.03), (1.10, 1.975, 0.03), (0.32, 1.955, 0.03)], (1.03, 1.60)), ([(1.13, 1.17, 0.03), (1.93, 1.17, 0.03), (1.93, 1.99, 0.03), (1.13, 1.975, 0.03)], (1.20, 1.60))]
gaps = [ring(fillet(o), 0.007, "x", k * 1.335, k * 1.5) for k in SIDES for o, _ in doors] + [ring(fillet([(-1.46, 1.17, 0.03), (-0.62, 1.17, 0.03), (-0.62, 1.70, 0.03), (-1.22, 1.66, 0.08), (-1.485, 1.42, 0.08)]), 0.007, "x", -1.5, -1.335), ring(fillet([(-0.58, 1.17, 0.03), (0.28, 1.17, 0.03), (0.28, 1.95, 0.03), (-0.28, 1.94, 0.06), (-0.44, 1.73, 0.06), (-0.58, 1.71, 0.03)]), 0.007, "x", -1.5, -1.335)]
locks = [(k * 1.366, y, z) for k in SIDES for _, (y, z) in doors] + [(-1.366, -0.70, 1.52), (-1.366, 0.20, 1.60)]
vents = [(k, y, 1.74) for k in SIDES for y in (0.70, 1.55)] + [(-1, -0.14, 1.36)]
cups = [box(0.05, 0.115, 0.085, p, 0.012) for p in locks]
slots = [rect(0.50 if y > 0 else 0.42, 0.30, (y, z), 0.03) for k, y, z in vents]
part("house", "paint_yellow", bend(cut(house, *gaps, cups, [prism(s, "x", k * 1.335, k * 1.5) for s, (k, _, _) in zip(slots, vents)])), detail=1.5)
part("vent_back", "plastic_black", bend([prism(offset(s, 0.002), "x", k * 1.328, k * 1.340) for s, (k, _, _) in zip(slots, vents)]), detail=0.5)
part("vents", "paint_dark", bend([common(move(rot(box(0.036, 0.60, 0.006), 0, 38 * k, 0), k * 1.353, y, z + 0.034 * i), prism(offset(s, -0.002), "x", k * 1.2, k * 1.5)) for s, (k, y, z) in zip(slots, vents) for i in range(-4, 5)]), detail=0.6)
part("locks", "metal_black", bend([box(0.020, 0.085, 0.030, (p[0] - 0.012 * np.sign(p[0]), p[1], p[2]), 0.005) for p in locks]), detail=0.8)
hood = bevel(box(1.62, 1.34, 0.30, (0, 1.27, 2.17)), (lambda p, d_: p.z > 2.25 or abs(d_.z) > 0.9, 0.075), segs=4)
hood = cut(hood, ring(rect(1.40, 0.007 * 2 + 1.10, (0, 1.27), 0.04), 0.007, "z", 2.305, 2.5), [box(0.44, 0.022, 0.05, (0.36 * k, 0.86 + 0.052 * i, 2.32), 0.0) for k in SIDES for i in range(8)])
part("hood", "paint_yellow", bend(hood), detail=1.6)
part("hood_in", "plastic_black", bend([box(0.50, 0.46, 0.012, (0.36 * k, 1.045, 2.290)) for k in SIDES]), detail=0.4)
weight = pillow(weight_plan, "z", 1.055, 2.105, 0.10, 5)
weight = cut(weight, box(0.80, 0.30, 0.34, (0, 2.90, 1.34), 0.05, 3), [cyl(0.055, 0.12, "z", (0.85 * k, 2.30, 2.09), 20) for k in SIDES], [box(0.26, 0.2, 0.10, (0.93 * k, 2.72, 1.32), 0.02) for k in SIDES], [box(3, 0.02, 0.010, (0, 1.995, z)) for z in (1.3,)])
part("weight", "paint_yellow", outwards(weight), sharp=40, detail=1.5)
part("weight_eyes", "metal_black", [torus(0.045, 0.013, (0.85 * k, 2.30, 2.075), "x", 18, 8) for k in SIDES])
part("tail_lamps", "lamp_tail", [box(0.22, 0.10, 0.07, (0.93 * k, 2.645, 1.32), 0.012) for k in SIDES])
part("camera", "plastic_black", box(0.12, 0.14, 0.075, (0, 2.74, 2.125), 0.02), cyl(0.022, 0.02, "y", (0, 2.815, 2.122), 16))
part("tape", "stripe_red_white", outwards(prism([(x * 1.0012, y * 1.0012) for x, y in back_arc[2:-2]] + [(x * 0.998, y * 0.998) for x, y in back_arc[2:-2][::-1]], "z", 1.60, 1.70)))
part("words", "paint_decal", [move(rot(letters("EX-04", 0.17), z=180), 0, 2.8285, 1.87), move(rot(letters("EX-04", 0.15), z=90), 1.3685, 1.52, 1.40), move(rot(letters("EX-04", 0.15), z=-90), -1.3685, 1.52, 1.40)])

# --- On the deck: exhaust, filter, rails, steps, tank cap
stack = [(-0.45, 1.66, 2.26), (-0.45, 1.66, 2.62), (-0.45, 1.72, 2.76)]
part("stack", "metal_rusty", tube(stack, 0.052, 16, 0.08), cyl(0.075, 0.05, "z", (-0.45, 1.66, 2.335), 20, 0.01))
part("cleaner", "plastic_black", turned([(0, 0), (0, 0.055), (0.16, 0.055), (0.17, 0.12), (0.30, 0.13), (0.34, 0.10), (0.36, 0.0)], 24, "z", (0.52, 1.68, 2.30)))
part("rails", "metal_black", [rail((-1.28, -1.25, 1.70), (-1.28, -1.25, 2.55), (-1.28, -0.52, 2.55), (-1.28, -0.52, 1.80)), rail((-1.28, -0.10, 2.02), (-1.28, -0.10, 2.44), (-1.28, 1.80, 2.44), (-1.28, 1.80, 2.04)), rail((-1.28, 0.85, 2.03), (-1.28, 0.85, 2.44)), rail((1.28, 0.42, 2.02), (1.28, 0.42, 2.44), (1.28, 1.80, 2.44), (1.28, 1.80, 2.04)), rail((1.28, 1.10, 2.03), (1.28, 1.10, 2.44)), rail((-1.28, -1.25, 2.16), (-1.28, -0.52, 2.16))])
part("grip", "metal_galvanised", bend([box(0.62, 0.035, 0.012, (-0.90, y, 1.738 + 0.079 * (y + 1.28)), 0.0) for y in np.arange(-1.12, -0.56, 0.085)], fine=False), [box(0.30, 0.035, 0.012, (-1.10, 0.0 + 0.10 * i, 2.040 + 0.0014 * i)) for i in range(17)], detail=0.7)
part("cap", "metal_black", cyl(0.055, 0.07, "z", (-0.62, -0.95, 1.80), 20, 0.01), cyl(0.045, 0.05, "z", (-0.62, 0.35, 2.06), 20, 0.01))
part("steps", "metal_black", [box(0.10, 0.40, 0.022, (1.385 * k, y, 0.62)) for k in SIDES for y in (-0.55, 0.65)], moves="")

# --- Cab
cab_bend = Bend(cab_how, x=[belly + v * k for k in SIDES for v in (0.12, 0.25, 0.36, 0.44)] + [belly], y=steps(-1.70, -0.95, 0.15), z=(1.4, 1.7, 2.0, 2.25, 2.5, 2.7, 2.82))
outline = fillet(cab_side, segs=5)
upper = fillet([(belly - 0.405, 1.60, 0.05), (belly + 0.405, 1.60, 0.05), (belly + 0.405, 2.80, 0.09), (belly - 0.405, 2.80, 0.09)], segs=4)
lower = rect(0.81, 0.24, (belly, 1.42), 0.05)
door = fillet([(-1.40, 1.17, 0.04), (-0.60, 1.17, 0.04), (-0.60, 2.855, 0.05), (-1.33, 2.80, 0.16), (-1.575, 2.30, 0.5), (-1.62, 1.75, 0.3), (-1.585, 1.32, 0.10)], segs=5)
door_glass = fillet([(-1.545, 1.66, 0.06), (-0.67, 1.66, 0.05), (-0.67, 2.785, 0.06), (-1.29, 2.735, 0.14), (-1.51, 2.28, 0.5)], segs=5)
rear_glass = fillet([(-0.52, 1.66, 0.05), (0.03, 1.66, 0.05), (0.02, 2.76, 0.07), (-0.52, 2.80, 0.05)], segs=4)
off_glass = fillet([(-1.545, 1.66, 0.06), (0.03, 1.66, 0.05), (0.02, 2.76, 0.07), (-0.52, 2.80, 0.3), (-1.29, 2.735, 0.14), (-1.51, 2.28, 0.5)], segs=5)
back_glass = rect(0.74, 0.80, (belly, 2.30), 0.06)
hatch = rect(0.56, 0.62, (belly, -0.62), 0.05)
x0, x1 = belly - 0.49, belly + 0.49
cabin("paint_dark", outline, x0, x1, cab_bend, front=(upper, lower), back=(back_glass,), left=(door_glass, rear_glass), right=(off_glass,), top=(hatch,), doors=((1, door),), cuts=[box(0.05, 0.14, 0.09, (x1, -0.70, 1.52), 0.014)],
      wipe=[(*cab_bend.point(belly + 0.22, -1.70, 1.60), 0.86)])
part("cab_floor", "plastic_dash", cab_bend([box(0.87, 1.48, 0.03, (belly, -0.70, 1.185)), box(0.87, 0.03, 0.55, (belly, 0.055, 1.47))], fine=False), detail=0.5)
part("handle", "plastic_black", cab_bend([box(0.018, 0.12, 0.030, (x1 - 0.014, -0.70, 1.52), 0.006)]))
glide = [cab_bend.point(belly + 0.22, -1.70, 1.62), cab_bend.point(belly + 0.22, -1.732, 1.66)]
part("wiper", "plastic_black", cyl(0.022, 0.05, "y", (glide[0][0], glide[0][1] - 0.012, glide[0][2] - 0.030), 14, 0.005),
     tube([(glide[0][0], glide[0][1] - 0.034, glide[0][2] - 0.03), cab_bend.point(belly + 0.14, -1.72, 1.88), cab_bend.point(belly + 0.04, -1.705, 2.10)], 0.008, 8), tube([cab_bend.point(belly + 0.09 - 0.10 * t, *p) for t, p in ((0, (-1.722, 1.80)), (0.5, (-1.712, 2.06)), (1, (-1.680, 2.32)))], 0.010, 6))
soft, stand = seat(belly, -0.42, 1.60)
part("seat", "fabric_seat", soft, detail=0.7)
part("seat_base", "plastic_black", stand, box(0.34, 0.34, 0.24, (belly, -0.42, 1.315), 0.02), [bevel(box(0.14, 0.52, 0.20, (belly + 0.345 * k, -0.56, 1.60)), (lambda p, d_: True, 0.03), segs=2) for k in SIDES], [box(0.10, 0.10, 0.31, (belly + 0.345 * k, -0.40, 1.35)) for k in SIDES], detail=0.6)
part("sticks", "plastic_black", [tube([(belly + 0.345 * k, -0.74, 1.68), (belly + 0.345 * k, -0.76, 1.80)], 0.013, 8) for k in SIDES], [move(rot(bevel(box(0.045, 0.055, 0.12), (lambda p, d_: True, 0.018), segs=2), -8), belly + 0.345 * k, -0.765, 1.855) for k in SIDES], [tube([(belly + 0.09 * k, -1.18, 1.20), (belly + 0.09 * k, -1.16, 1.48)], 0.012, 8) for k in SIDES], [box(0.10, 0.20, 0.014, (belly + 0.09 * k, -1.20, 1.235)) for k in SIDES],
     bevel(box(0.24, 0.05, 0.18, (belly - 0.30, -1.26, 1.92)), (lambda p, d_: True, 0.015), segs=2), tube([(belly - 0.30, -1.25, 1.84), (belly - 0.36, -1.24, 1.30), (belly - 0.36, -1.24, 1.19)], 0.018, 8))
part("screen", "plastic_gloss", box(0.20, 0.004, 0.14, (belly - 0.30, -1.2335, 1.92)))
beacons([(belly + 0.22, -0.12, 2.925)], "ribs", 0.95)
lamps = [work_lamp(belly + 0.30 * k, -1.24, 2.985, 1, 8) for k in SIDES] + [work_lamp(-1.02, -1.32, 1.86, 1, 4)]
part("lamp_boxes", "plastic_black", [a for a, _ in lamps], [box(0.03, 0.03, 0.12, (belly + 0.30 * k, -1.205, 2.905)) for k in SIDES], box(0.03, 0.03, 0.14, (-1.02, -1.285, 1.775)))
part("lamp_lens", "lamp_head", [b for _, b in lamps])
heads = [mirror_head(1.56, -1.52, 2.35, 0.20, 0.34), mirror_head(-1.40, -1.30, 2.34, 0.20, 0.34)]
part("mirrors", "plastic_black", [a for a, _ in heads])
part("mirror_glass", "chrome_mirror", [b for _, b in heads])
part("mirror_arms", "metal_black", tube([cab_bend.point(x1 - 0.02, -1.55, 2.05), (1.56, -1.57, 2.10), (1.56, -1.57, 2.24)], 0.013, 8, 0.05), tube([(-1.28, -1.25, 2.30), (-1.40, -1.35, 2.30)], 0.013, 8))
part("bars", "metal_black", tube([cab_bend.point(x1 + 0.0, -1.60, 1.40), (1.49, -1.62, 1.44), (1.49, -1.60, 1.98), cab_bend.point(x1 - 0.005, -1.58, 2.02)], 0.013, 8, 0.05))

# --- Boom, arm, their plates and pins
carried_by("boom")
boxed = lambda line, inner, outer: [prism(offset(line, -0.004), "x", -inner, inner), frame(line, offset(line, -0.022), "x", -outer, outer)]  # noqa: E731
part("boom", "paint_yellow", boxed(strip(boom_line, boom_width), 0.198, 0.213), detail=1.7, sharp=35)
fork = hull(along(T, boom_line[-1], 0.95), T, 0.235, 0.205)
part("boom_plates", "paint_yellow", [bevel(prism(fork, "x", k * 0.166, k * 0.236), (lambda p, d_: abs(p.x) > 0.23, 0.008), segs=1) for k in SIDES] + [cyl(0.20, 0.075, "x", (k * 0.215, *H), 30, 0.012) for k in SIDES] + [cyl(0.185, 0.36 + 0.09, "x", (0, *F), 30, 0.01)]
     + [bevel(prism(hull((C[0] - 0.02, C[1] - 0.26), C, 0.20, 0.095), "x", k * 0.090, k * 0.125), (lambda p, d_: True, 0.006), segs=1) for k in SIDES])
carried_by("arm")
toward = (Vector(C) - Vector(A)).normalized()
slot = prism(strip([tuple(Vector(A) - toward * 0.3), tuple(Vector(A) + toward * 0.75)], [0.25, 0.25]), "x", -0.082, 0.082)
part("arm", "paint_yellow", [cut(m, slot) for m in boxed(fillet([(*p, 0.10) for p in arm_side], segs=4), 0.138, 0.152)], detail=1.7, sharp=35)
part("arm_plates", "paint_yellow", [bevel(prism(hull(on_arm(0.36, 0.30), Q, 0.17, 0.080), "x", k * 0.085, k * 0.118), (lambda p, d_: True, 0.006), segs=1) for k in SIDES] + [cyl(0.105, 0.33, "x", (0, *B), 26, 0.012), cyl(0.085, 0.33, "x", (0, *L), 24, 0.010), cyl(0.17, 0.326, "x", (0, *T), 30, 0.008)]
     + [cyl(0.10, 0.078, "x", (0.124 * k, *A), 26, 0.008) for k in SIDES])
mouths = []
for name, p, q, across, bore, bar, out in (("lift", G, H, (0.305, -0.305), 0.072, 0.046, 0.95), ("crowd", C, A, (0,), 0.078, 0.050, 1.25), ("curl", Q, J, (0,), 0.066, 0.043, 0.62)):
    made = [ram(p, q, x, bore, bar, out, {"lift": lift, "crowd": crowd, "curl": curl}[name].reach[1]) for x in across]
    mouths += [e for *_, e in made]
    part("rams", "paint_yellow", [a[1:] for a, *_ in made], moves=name)
    part("glands", "metal_black", [c for _, _, c, _ in made], moves=name)
    part("rods", "chrome_rod", [b for _, b, *_ in made], moves=name + "_rod")
    part("ram_eyes", "paint_yellow", [a[0] for a, *_ in made], moves=name + "_rod")
for joint, *some in (("house", pin(-0.392, 0.392, G, 0.048)), ("boom", pin(-0.40, 0.40, F, 0.055), pin(-0.392, 0.392, H, 0.050), pin(-0.262, 0.262, T, 0.060), pin(-0.150, 0.150, C, 0.045)),
                     ("arm", pin(-0.180, 0.180, A, 0.045), pin(-0.142, 0.142, Q, 0.040), pin(-0.262, 0.262, B, 0.050), pin(-0.262, 0.262, L, 0.042)), ("rocker", pin(-0.262, 0.262, J, 0.042)), ("bucket", pin(-0.262, 0.262, E, 0.045))):
    part("pins", "metal_worn", *some, moves=joint)
part("links", "paint_dark", [bevel(prism(hull(L, J, 0.085, 0.075), "x", k * 0.176, k * 0.206), (lambda p, d_: True, 0.006), segs=1) for k in SIDES], moves="rocker")
part("links", "paint_dark", [bevel(prism(hull(J, E, 0.078, 0.082), "x", k * 0.084, k * 0.150), (lambda p, d_: True, 0.010), segs=1) for k in SIDES], cyl(0.060, 0.17, "x", (0, *E), 20), moves="link")
slope = lambda p, q: math.degrees(math.atan2(q[1] - p[1], q[0] - p[0]))  # noqa: E731
tilt = 180 - slope((-2.45, 3.71), (-3.7, 3.99))
signs = []
for k in SIDES:
    m = letters("22 T", 0.24)
    m.transform(Matrix.Rotation(rad(90 * k), 4, "Z") @ Matrix.Rotation(rad(-tilt * -k), 4, "Y"))
    signs.append(move(m, 0.1985 * k, -3.05, 3.845))
part("boom_words", "paint_decal", signs, moves="boom")

# --- Bucket: a rolled shell with side cutters, wear bars, ears and teeth, half full
carried_by("bucket")
outer_line = from_b(shell_out)
inner_line = [tuple(Vector(p) + (Vector((B[0] - 0.12, B[1] - 0.72)) - Vector(p)).normalized() * 0.028) for p in outer_line]
part("bucket", "metal_bucket", prism(outer_line + inner_line[::-1], "x", -0.59, 0.59), [prism(from_b([(0.17, -0.150)] + shell_out[2:-1] + [(0.20, -1.335), (0.05, -0.75)]), "x", k * 0.585, k * 0.611) for k in SIDES], detail=1.6)
part("wear", "metal_bucket", [prism([tuple(Vector(p) + (Vector(p) - Vector((B[0] - 0.12, B[1] - 0.72))).normalized() * w) for w, line in ((-0.004, outer_line[10:27]), (0.022, outer_line[10:27][::-1])) for p in line], "x", x - 0.045, x + 0.045) for x in (-0.42, 0, 0.42)],
     [bevel(prism(from_b([(0.225, -1.30), (0.075, -0.75), (0.185, -0.155), (0.125, -0.155), (0.005, -0.75), (0.10, -1.30)]), "x", k * 0.608, k * 0.632), (lambda p, d_: True, 0.006), segs=1) for k in SIDES])
part("ears", "metal_bucket", [bevel(prism(from_b(fillet([(0.14, -0.175), (0.14, 0.06, 0.12), (0.02, 0.14, 0.12), (-0.44, 0.19, 0.12), (-0.56, 0.05, 0.12), (-0.57, -0.24), (-0.30, -0.185)], segs=5)), "x", k * 0.178, k * 0.212), (lambda p, d_: True, 0.006), segs=1) for k in SIDES])
part("teeth", "metal_teeth", [outwards(loft([[(x + u * w, B[1] * 0 + B[0] + y, B[1] + z + v * h) for u, v in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for y, z, w, h in ((0.27, -1.345, 0.050, 0.030), (0.36, -1.345, 0.048, 0.032), (0.50, -1.352, 0.036, 0.012), (0.545, -1.355, 0.030, 0.005))])) for x in np.linspace(-0.52, 0.52, 5)],
     box(1.20, 0.13, 0.032, (0, B[0] + 0.29, B[1] - 1.350), 0.006))


def fill(x, y):
    v = y - (B[0] - 0.12)
    return B[1] - 0.92 + 0.42 * smooth(np.float64(-v), -0.35, 0.55) - 0.10 * (x / 0.58) ** 2 + 0.75 * rough(x, y, 5)


soil = mound(fill, np.linspace(-0.584, 0.584, 17), np.linspace(B[0] - 0.80, B[0] + 0.14, 15), B[1] - 1.30)
holds = prism([tuple(Vector(p) + (Vector((B[0] - 0.12, B[1] - 0.72)) - Vector(p)).normalized() * 0.026) for p in outer_line], "x", -0.584, 0.584)
soil = common(soil, holds)
part("soil", "earth_soil", outwards(soil), sharp=70, moves="soil")
# What falls when it opens lies on top until then.
for name in ("clods", "more_clods"):
    spots = [(random.uniform(-0.45, 0.45), B[0] + random.uniform(-0.62, -0.02)) for _ in range(8)]
    part(name, "earth_soil", [move(stone(random.uniform(0.05, 0.13), 0.7), x, y, fill(x, y) - 0.01) for x, y in spots], sharp=50, detail=0.4, moves=name)

# --- Hoses, held by clamps, and the lamp on the boom
carried_by("boom")
over = lambda t, x, up: (x, *(Vector(boom_line[int(t * (len(boom_line) - 1))]) + Vector(((boom_line[min(len(boom_line) - 1, int(t * (len(boom_line) - 1)) + 1)][1] - boom_line[int(t * (len(boom_line) - 1))][1]), -(boom_line[min(len(boom_line) - 1, int(t * (len(boom_line) - 1)) + 1)][0] - boom_line[int(t * (len(boom_line) - 1))][0]))).normalized() * (boom_width[int(t * (len(boom_line) - 1))] / 2 + up)))  # noqa: E731
lines = []
for i, x in enumerate((-0.150, -0.105, -0.060, 0.060, 0.105, 0.150)):
    # They come out of the valves, and go further in or out when the boom moves.
    lines.append(hose((x, 0.24, 1.47), (x, 0.235, 1.64), (x, 0.19, 2.00), (x, -0.07, 2.35), over(0.22, x, 0.035), over(0.34, x, 0.026), over(0.44, x, 0.026), n=4, r=0.015))
    lines.append(hose(over(0.44, x, 0.026), over(0.6, x * 1.1, 0.026), over(0.8, x, 0.026), *([over(0.90, x, 0.030)] if abs(x) < 0.15 else []), n=3, r=0.015))
# Two go on to the arm, round its hinge. As it bends, more or less of the piece on the arm lies over the one on the boom.
ROUND, FIRST = 0.46, 100
most, least = max(bends) - slant(T, B), min(bends) - slant(T, B)
LEAVES = 206                                     # where the arm takes them off the circle, as it is now
there = lambda a, x: (x, T[0] + ROUND * cos(a), T[1] + ROUND * sin(a))  # noqa: E731
for k in SIDES:
    x = 0.187 * k
    lines.append(hose(over(0.8, 0.150 * k, 0.026), over(0.88, 0.156 * k, 0.065), over(0.95, 0.172 * k, 0.17), *[there(a, x) for a in np.linspace(FIRST, LEAVES + least - 2, 6)], n=3, r=0.015))
part("hoses", "rubber_seal", lines, detail=0.6)
part("hoses", "rubber_seal", [hose(*[there(a, 0.187 * k) for a in np.linspace(LEAVES - (most - least) - 3, LEAVES, 8)], (0.180 * k, *on_arm(0.27, 0.475)), (0.140 * k, *on_arm(0.38, 0.54)), (0.075 * k, *on_arm(0.48, 0.60)), n=3, r=0.0155) for k in SIDES], detail=0.6, moves="arm")
part("hoses", "rubber_seal", [hose((x, foot[1] + 0.05, foot[2] + 0.05), (x, foot[1] + 0.32, foot[2] + 0.10), (x, 0.02, 1.36), (x, 0.12, 1.112), n=6, r=0.015) for (foot, neck), x in zip(mouths[:2], (0.305, -0.305))], detail=0.6, moves="house")
part("clamps", "metal_zinc", [box(0.36, 0.05, 0.030, p, 0.004) for t in (0.34, 0.52, 0.70, 0.88) for p in [over(t, 0, 0.012)]], detail=0.6)
part("valve", "paint_dark", box(0.46, 0.26, 0.34, (0, 0.27, 1.45), 0.02), [cyl(0.030, 0.05, "z", (x, 0.24, 1.63), 12) for x in (-0.150, -0.105, -0.060, 0.060, 0.105, 0.150)], detail=0.6, moves="house")
lamp, lens = work_lamp(0, 0, 0, 1, 20)
spot = [(0.29 * k, -2.02, 2.98) for k in SIDES]
part("boom_lamps", "plastic_black", [move(copy(lamp), *p) for p in spot], [box(0.10, 0.03, 0.03, (0.25 * k, -1.985, 2.985)) for k in SIDES])
part("boom_lens", "lamp_head", [move(copy(lens), *p) for p in spot])
save()
