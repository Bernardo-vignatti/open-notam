# texture: 4096
# Mini excavator of the 1 t class: rubber tracks, a blade, an open seat with two levers under a canopy on bent posts, and a boom with its ram in front. It digs a narrow trench and turns to put the earth beside it. Metres, Z up, it digs towards -Y.
# joined: beacon* *, strobe* *, led_* *, bar_a* *, bar_b* *, lines lines, tank_things tank_things, pins *, boom boom, arm arm, ram* ram*, rods ram*, glands r*, rods glands, ears *, link link, rocker rocker, bucket bucket, teeth bucket, soil *, clods *, belt lugs, belts *, wheels wheels, wheels frame_t, frame_t frame_t, middle middle, slew *, deck deck, foot foot, foot deck, cover cover, cover deck, tank cover, posts *, canopy *, console *, levers *, gaiters *, hoses *, engine *, blade blade, seat seat, lamp_boxes lamp_boxes, pipes *, boom_hoses *, turn_joints *, welds *, arm_hoses *, wear *, cutters *, cutter_bolts *, welds_b *, guides belt, motors *, motor_hoses *, blade_ribs *, blade_hoses *, mat *, foot_pedals *, switches *, belts *, buckle *, hinges *, stack *, stack_guard *, tow *, bottle_things *, mirror mirror, mirror posts, wires *, wire_clips *, canopy_edge *, pipe_clamps *, dials* *, needles* *, gauges* *, seat_seams *, ties *, covers_t *, canopy_label *, ports *
from cab import *
from moves import Load, Ram, carried, far as span, meet, moving, on, side_of, smoothly

F, T, B = (-0.50, 0.63), (-1.34, 1.79), (-1.84, 0.92)        # foot of the boom, the pin of the arm, the hinge of the bucket
long = (Vector(B) - Vector(T)).length
d, n = (Vector(B) - Vector(T)) / long, Vector((-(T[1] - B[1]), -(B[0] - T[0]))) / long
on_arm = lambda u, v: tuple(Vector(T) + d * u + n * v)  # noqa: E731
G, H, C = (-0.665, 0.565), (-0.845, 1.235), (-0.655, 1.475)  # foot and eye of the ram of the boom, foot of the ram of the arm
A, L, Q = on_arm(-0.215, 0.045), on_arm(long - 0.135, 0.005), on_arm(0.105, 0.150)
E, J = (B[0] - 0.118, B[1] + 0.022), (B[0] - 0.172, B[1] + 0.185)
from_b = lambda pts: [(B[0] + p[0], B[1] + p[1], *p[2:]) for p in pts]  # noqa: E731
boom_line = curve([F, (-0.575, 1.02), (-0.735, 1.345), (-1.02, 1.625), T], 5)
boom_width = [float(table(t, (0, 0.125), (0.25, 0.170), (0.50, 0.215), (0.72, 0.200), (1, 0.135))) for t in np.linspace(0, 1, len(boom_line))]
arm_side = [on_arm(*p) for p in ((-0.275, 0.020), (-0.265, 0.085), (-0.18, 0.115), (0.06, 0.120), (0.40, 0.085), (long - 0.12, 0.052), (long + 0.045, 0.046), (long + 0.045, -0.046), (long - 0.12, -0.050), (0.45, -0.080), (0.08, -0.095), (-0.10, -0.080), (-0.20, -0.035))]
shell = curve([(0.045, -0.040), (-0.085, -0.043), (-0.190, -0.100), (-0.250, -0.205), (-0.215, -0.310), (-0.105, -0.380), (0.030, -0.398), (0.095, -0.400)], 4)
TX, TZ, TR, TY = 0.375, 0.176, 0.155, 0.470                  # tracks: how far out, height of their axles, radius of the belt, half the distance of the axles


def stadium(r, n=9):
    return [(-TY - r * sin(t), TZ - r * cos(t)) for t in np.linspace(0, 180, n)] + [(TY + r * sin(t), TZ + r * cos(t)) for t in np.linspace(0, 180, n)]


if LOD:
    if LOD == 2:
        part("boom", "paint_red", prism(strip(boom_line[::4], boom_width[::4]), "x", -0.062, 0.062), moves="boom")
        part("arm", "paint_red", prism(arm_side[::2], "x", -0.050, 0.050), moves="arm")
        part("bucket", "metal_bucket", prism(from_b(shell[::4] + [(0.095, -0.390)]), "x", -0.175, 0.175), moves="bucket")
        for name, p, q, r, bar, out in (("lift", G, H, 0.036, 0.021, 0.42), ("crowd", C, A, 0.033, 0.019, 0.46), ("curl", Q, J, 0.030, 0.017, 0.46)):
            part("rams", "metal_black", tube([(0, *p), (0, *along(p, q, out))], r, 6), moves=name)
            part("bars", "chrome_rod", tube([(0, *along(p, q, out - 0.15)), (0, *q)], bar, 5), moves=name + "_rod")
        part("rocker", "metal_black", tube([(0, *L), (0, *J)], 0.030, 4), moves="rocker")
        part("link", "metal_black", tube([(0, *J), (0, *E)], 0.030, 4), moves="link")
        carried_by("house")
        part("red", "paint_red", prism([(0.06, 0.455), (0.06, 0.90), (0.50, 0.90), (0.62, 0.80), (0.66, 0.66), (0.60, 0.455)], "x", -0.375, 0.375))
        part("dark", "paint_dark", box(0.82, 1.08, 0.05, (0, 0.10, 0.435)), box(0.36, 0.15, 0.50, (0, -0.20, 0.83)), prism([(-0.40, 0.45), (-0.70, 0.50), (-0.66, 0.62), (-0.50, 0.72), (-0.38, 0.66)], "x", -0.11, 0.11),
             [tube([(0.375 * k, -0.02, 0.45), (0.375 * k, -0.02, 1.25), (0.375 * k, 0.16, 1.52), (0.375 * k, 0.16, 2.22)], 0.022, 5) for k in SIDES])
        part("canopy", "paint_dark", outwards(loft([[(x, y, z) for x, y in rect(w, h, (0, 0.06), 0.06, 2)] for z, w, h in ((2.18, 1.04, 1.26), (2.235, 1.06, 1.28), (2.30, 0.72, 0.92), (2.31, 0.3, 0.4))])))
        part("seat", "plastic_black", box(0.40, 0.40, 0.10, (0, 0.34, 0.97)), box(0.38, 0.09, 0.42, (0, 0.55, 1.21)))
        part("beacon", "lamp_beacon", cyl(0.05, 0.13, "z", (0, 0.42, 2.38), 7))
        carried_by(None)
        part("belts", "rubber_seal", [frame(stadium(0.172, 6), stadium(0.125, 6), "x", TX * k - 0.090, TX * k + 0.090) for k in SIDES])
        part("frames", "paint_dark", [box(0.15, 0.80, 0.17, (TX * k, 0, TZ)) for k in SIDES], box(0.60, 0.56, 0.20, (0, 0, 0.27)), cyl(0.22, 0.09, "z", (0, 0, 0.38), 12))
        part("blade", "paint_dark", box(0.93, 0.035, 0.26, (0, -0.935, 0.155)), [box(0.05, 0.66, 0.06, (0.22 * k, -0.60, 0.20)) for k in SIDES])
    else:
        carried_by("house")
        part("red", "paint_red", prism([F, (-0.75, 1.5), T, B], "x", -0.06, 0.06), box(0.74, 0.56, 0.46, (0, 0.34, 0.68)))
        part("dark", "paint_dark", box(1.02, 1.24, 0.09, (0, 0.06, 2.24)), box(0.72, 0.05, 1.75, (0, 0.10, 1.32)))
        part("bucket", "metal_bucket", prism(from_b([(0.0, 0.0), (-0.25, -0.20), (0.09, -0.40)]), "x", -0.175, 0.175))
        part("tracks", "rubber_seal", box(0.96, 1.28, 0.34, (0, 0, 0.17)), moves="")
    save()

# --- It digs in front of it, turns to its left, lets the earth go beside the trench, and comes back.
# At each moment: how far ahead the hinge of the bucket is, how high its lowest point, how far it is curled, and where the house looks.
EVERY = 14.0
way = smoothly(EVERY, (0.0, 2.02, -0.04, -42, 0), (1.4, 1.74, -0.17, -15, 0), (2.7, 1.45, -0.11, 14, 0), (3.7, 1.37, 0.16, 60, 2), (4.8, 1.46, 0.50, 70, 17), (6.6, 1.78, 0.94, 56, 64), (7.1, 1.84, 0.97, 47, 69), (8.3, 1.90, 0.97, -46, 69), (8.9, 1.90, 0.97, -50, 68), (10.3, 1.88, 0.94, -48, 32), (11.7, 1.90, 0.48, -46, 6), (12.9, 2.04, 0.14, -44, 0))
RIMS = shell + [(0.150, -0.402)]
lift, crowd, curl = Ram(G, H), Ram(C, A), Ram(Q, J)


def dig(t):
    ahead, high, turn, swing = way(t)
    hinge = (-ahead, high - min(y * sin(turn) + z * cos(turn) for y, z in RIMS))
    tip = meet(F, span(F, T), hinge, long, side_of(F, B, T))
    boom, arm = carried(F, T, F, tip), carried(T, B, tip, hinge)
    bucket = Matrix.Translation((0, *hinge)) @ Matrix.Rotation(rad(turn), 4, "X") @ Matrix.Translation((0, -B[0], -B[1]))
    knee = meet(on(arm, L), span(L, J), on(bucket, E), span(J, E), side_of(L, E, J))
    here = dict(boom=boom, arm=arm, bucket=bucket, rocker=carried(L, J, on(arm, L), knee), link=carried(J, E, knee, on(bucket, E)), house=Matrix())
    here["lift"], here["lift_rod"] = lift(G, on(boom, H))
    here["crowd"], here["crowd_rod"] = crowd(on(boom, C), on(arm, A))
    here["curl"], here["curl_rod"] = curl(on(arm, Q), knee)
    house = Matrix.Rotation(rad(swing), 4, "Z")
    return {name: house @ m for name, m in here.items()}


loads = {name: Load(lambda t: dig(t)["bucket"], (0, 1, 0), (0, B[0] - 0.06, B[1] - 0.30), (2.0, 3.2), 7.75 + late, 1.0, 0.35, 0.5) for name, late in (("soil", 0), ("clods", 0.10))}
joints = dict(house=(None, (0, 0, 0.4)), boom=("house", (0, *F)), arm=("boom", (0, *T)), bucket=("arm", (0, *B)), rocker=("arm", (0, *L)), link=("rocker", (0, *J)), lift=("house", (0, *G)), lift_rod=("lift", (0, *H)),
              crowd=("boom", (0, *C)), crowd_rod=("crowd", (0, *A)), curl=("arm", (0, *Q)), curl_rod=("curl", (0, *J)), soil=(None, (0, *B)), clods=(None, (0, *B)))
moving(EVERY, joints, lambda t: {**dig(t), **{name: load(t) for name, load in loads.items()}}, under=(*loads, "bucket"))

random.seed(6)
EDGE, FINE = (lambda p, d: True, 0.006), (lambda p, d: True, 0.004)
# --- Rubber tracks
belt = frame(stadium(0.157, 13), stadium(0.130, 13), "x", -0.090, 0.090)
part("belt", "rubber_tyre", belt, at=[Matrix.Translation((TX * k, 0, 0)) for k in SIDES], detail=0.9)
round_, edge = 2 * math.pi * 0.157, 2 * TY
COUNT = 36
spots = []
for i in range(COUNT):
    s = (round_ + 2 * edge) * i / COUNT
    if s < edge:
        spots.append((-TY + s, TZ - 0.157, 180))
    elif s < edge + round_ / 2:
        a = (s - edge) / 0.157
        spots.append((TY + 0.157 * math.sin(a), TZ - 0.157 * math.cos(a), 180 + math.degrees(a)))
    elif s < 2 * edge + round_ / 2:
        spots.append((TY - (s - edge - round_ / 2), TZ + 0.157, 0))
    else:
        a = (s - 2 * edge - round_ / 2) / 0.157
        spots.append((-TY - 0.157 * math.sin(a), TZ + 0.157 * math.cos(a), math.degrees(a)))
lug = merged([move(prism([(-0.018, -0.004), (0.018, -0.004), (0.011, 0.018), (-0.011, 0.018)], "x", *sorted((0.000 if k > 0 else -0.006, 0.088 * k))), y=0.010 * k) for k in SIDES])
part("lugs", "rubber_tyre", lug, at=[Matrix.Translation((TX * k, y, z)) @ Matrix.Rotation(rad(a), 4, "X") for k in SIDES for y, z, a in spots], detail=0.8)
part("wheels", "metal_black", [cyl(0.1295, 0.105, "x", (TX * k, y, TZ), 26, 0.010) for k in SIDES for y in (-TY, TY)], [cyl(0.060, 0.150, "x", (TX * k, y, TZ), 20, 0.008) for k in SIDES for y in (-TY, TY)], [cyl(0.044, 0.120, "x", (TX * k, y, 0.0905), 16, 0.006) for k in SIDES for y in (-0.27, 0, 0.27)], detail=0.6)
side_t = fillet([(-0.375, 0.118, 0.02), (0.345, 0.118, 0.02), (0.345, 0.236, 0.02), (-0.300, 0.262, 0.04), (-0.395, 0.236, 0.02)], segs=3)
part("frame_t", "paint_dark", [bevel(prism(side_t, "x", *sorted((0.335 * k, 0.462 * k))), EDGE, segs=1) for k in SIDES], [box(0.070, 0.20, 0.060, (0.398 * k, y, TZ), 0.008) for k in SIDES for y in (-0.44, 0.40)])
part("bolts_t", "metal_zinc", bolts([(0.466 * k, y, z) for k in SIDES for y, z in ((-0.33, 0.150), (-0.10, 0.150), (0.10, 0.150), (0.29, 0.150), (0.29, 0.212))], r=0.011, h=0.012))
part("arrows", "paint_red", [prism([(y, z) for y, z in ((-0.300, 0.196), (-0.245, 0.226), (-0.245, 0.206), (-0.165, 0.206), (-0.150, 0.214), (-0.150, 0.178), (-0.165, 0.186), (-0.245, 0.186), (-0.245, 0.166))], "x", *sorted((0.4615 * k, 0.4632 * k))) for k in SIDES])
part("middle", "paint_dark", bevel(box(0.64, 0.50, 0.130, (0, 0, 0.245)), (lambda p, d: True, 0.015), segs=2), bevel(box(0.46, 0.46, 0.060, (0, 0, 0.330)), EDGE, segs=1), [bevel(box(0.09, 0.14, 0.11, (0.220 * k, -0.300, 0.220)), EDGE, segs=1) for k in SIDES], box(0.10, 0.10, 0.10, (0, -0.285, 0.275), 0.008))
part("slew", "metal_black", cyl(0.215, 0.065, "z", (0, 0, 0.388), 40, 0.006), cyl(0.165, 0.10, "z", (0, 0, 0.390), 30), detail=0.6)
part("slew_bolts", "metal_zinc", [cyl(0.009, 0.014, "z", (0.198 * cos(a), 0.198 * sin(a), 0.422 - 0.066), 6) for a in range(15, 360, 30)], detail=0.5)

# --- Blade
blade = curve([(-0.965, 0.020), (-0.930, 0.085), (-0.920, 0.160), (-0.940, 0.240), (-0.962, 0.285)], 4)
part("blade", "paint_dark", prism(blade + [(y + 0.014, z) for y, z in blade[::-1]], "x", -0.465, 0.465), [bevel(box(0.050, 0.60, 0.060, (0.220 * k, -0.610, 0.205)), EDGE, segs=1) for k in SIDES], bevel(box(0.80, 0.045, 0.060, (0, -0.895, 0.205)), EDGE, segs=1), [box(0.014, 0.060, 0.10, (0.030 * k, -0.865, 0.185)) for k in SIDES], detail=1.3)
part("blade_edge", "metal_teeth", prism([(-0.978, 0.006), (-0.950, 0.006), (-0.926, 0.072), (-0.940, 0.078)], "x", -0.467, 0.467), detail=0.8)
painted, bright, dark, _ = ram((-0.325, 0.275), (-0.845, 0.185), 0, 0.030, 0.017, 0.15)
part("blade_ram", "metal_black", painted, dark)
part("blade_rod", "chrome_rod", bright)
part("pins", "metal_worn", [pin(*sorted((0.168 * k, 0.272 * k)), (-0.315, 0.210), 0.016) for k in SIDES], pin(-0.045, 0.045, (-0.845, 0.185), 0.011))

# --- Boom, arm, bucket
carried_by("boom")
part("boom", "paint_red", bevel(prism(strip(boom_line, boom_width), "x", -0.062, 0.062), (lambda p, d: abs(d.x) < 0.3, 0.010), segs=2, above=50), detail=1.7, sharp=35)
part("boom_plates", "paint_red", [bevel(prism(fillet([(-0.70, 1.36), (-0.60, 1.30), (C[0] + 0.048, C[1] - 0.005, 0.040), (C[0] + 0.002, C[1] + 0.046, 0.040), (C[0] - 0.050, C[1] + 0.010, 0.040), (-0.80, 1.50)], segs=4), "x", x - 0.008, x + 0.008), FINE, segs=1) for x in (-0.058, 0.058)],
     [bevel(prism(fillet([(-0.72, 1.16), (-0.64, 1.05), (H[0] + 0.030, H[1] - 0.045, 0.040), (H[0] - 0.045, H[1] - 0.005, 0.040), (H[0] - 0.006, H[1] + 0.045, 0.040), (-0.78, 1.32)], segs=4), "x", x - 0.008, x + 0.008), FINE, segs=1) for x in (-0.058, 0.058)], [cyl(0.072, 0.136, "x", (0, *p), 26, 0.006) for p in (F,)])
part("arm_forks", "paint_red", [bevel(prism(hull((-1.17, 1.712), T, 0.088, 0.066), "x", *sorted((0.058 * k, 0.074 * k))), FINE, segs=1) for k in SIDES])
carried_by("arm")
part("arm", "paint_red", bevel(cut(prism(fillet(arm_side, 0.03, segs=3), "x", -0.050, 0.050), prism(circle(0.030, on_arm(0.22, 0.008), 18), "x", -1, 1), prism(hull(on_arm(-0.235, 0.055), on_arm(-0.190, -0.100), 0.064, 0.075), "x", -0.033, 0.033)), (lambda p, d: abs(d.x) < 0.3 and abs(d.y) + abs(d.z) > 0.5, 0.008), segs=2, above=50), detail=1.6, sharp=35)
part("arm_lugs", "paint_red", [bevel(prism(fillet([on_arm(0.00, 0.09), on_arm(0.24, 0.08), (*on_arm(0.150, 0.175), 0.030), (*on_arm(0.080, 0.185), 0.030)], segs=4), "x", x - 0.007, x + 0.007), FINE, segs=1) for x in (-0.048, 0.048)])
part("rocker", "metal_black", [bevel(prism(fillet([(Vector(L) + n * -0.030 - d * 0.02).to_tuple() + (0.028,), (Vector(L) + d * 0.030 - n * 0.006).to_tuple() + (0.028,), (Vector(J) + d * 0.032).to_tuple() + (0.028,), (Vector(J) + n * 0.030 - d * 0.020).to_tuple() + (0.028,), (Vector(L) + (Vector(J) - Vector(L)) * 0.5 - d * 0.045).to_tuple() + (0.05,)], segs=4), "x", *sorted((0.056 * k, 0.070 * k))), FINE, segs=1) for k in SIDES], moves="rocker")
part("link", "metal_black", [bevel(prism(hull(J, E, 0.030, 0.028), "x", *sorted((0.038 * k, 0.052 * k))), FINE, segs=1) for k in SIDES], moves="link")
made = {}
for name, p, q, bore, bar, out, more in (("lift", G, H, 0.034, 0.020, 0.16, lift), ("crowd", C, A, 0.031, 0.018, 0.22, crowd), ("curl", Q, J, 0.028, 0.016, 0.20, curl)):
    made[name] = a, b, c, ports = ram(p, q, 0, bore, bar, out, more.reach[1])
    part("rams", "metal_black", a[1:], moves=name)
    part("glands", "metal_black", c, moves=name)
    part("rods", "chrome_rod", b, moves=name + "_rod")
    part("ram_eyes", "metal_black", a[0], moves=name + "_rod")
for joint, *some in (("house", pin(-0.118, 0.118, F, 0.022), pin(-0.118, 0.118, G, 0.017)), ("boom", pin(-0.080, 0.080, T, 0.022), pin(-0.072, 0.072, C, 0.014), pin(-0.072, 0.072, H, 0.014)),
                     ("arm", pin(-0.056, 0.056, A, 0.014), pin(-0.060, 0.060, Q, 0.012), pin(-0.074, 0.074, L, 0.015), pin(-0.092, 0.092, B, 0.017)), ("rocker", pin(-0.074, 0.074, J, 0.014)), ("bucket", pin(-0.092, 0.092, E, 0.014))):
    part("pins", "metal_worn", *some, moves=joint)
part("hoses", "rubber_seal", [hose((x, -0.30, 0.84), (x, -0.385, 0.95), (x * 0.9, -0.43, 1.12), (x * 0.66, -0.56, 1.28), n=6, r=0.008) for x in (-0.095, -0.075, 0.075, 0.095)], detail=0.5, moves="house")
carried_by("bucket")
outer = from_b(shell)
middle_b = Vector(from_b([(-0.06, -0.20)])[0])
inner_b = [tuple(Vector(p) + (middle_b - Vector(p)).normalized() * 0.010) for p in outer]
part("bucket", "metal_bucket", prism(outer + inner_b[::-1], "x", -0.172, 0.172), [bevel(prism(fillet(from_b([(0.045, -0.040), (-0.085, -0.045), (-0.188, -0.101), (-0.247, -0.205), (-0.213, -0.308), (-0.104, -0.378), (0.030, -0.396), (0.093, -0.399), (0.060, -0.20)]), 0.02, segs=2), "x", *sorted((0.166 * k, 0.178 * k))), (lambda p, d: True, 0.003), segs=1) for k in SIDES], detail=1.6)
part("teeth", "metal_teeth", [prism(from_b([(0.060, -0.386), (0.100, -0.386), (0.150, -0.402), (0.095, -0.412), (0.050, -0.408)]), "x", x - 0.020, x + 0.020) for x in (-0.145, -0.048, 0.048, 0.145)], detail=0.8)
part("ears", "metal_bucket", [bevel(prism(fillet(from_b([(-0.20, -0.095), (-0.158, 0.022, 0.034), (-0.118, 0.056, 0.034), (0.0, 0.042, 0.040), (0.044, 0.002, 0.040), (0.046, -0.050)]), segs=4), "x", x - 0.007, x + 0.007), FINE, segs=1) for x in (-0.080, 0.080)])
fill = from_b([(0.055, -0.375), (-0.08, -0.362), (-0.19, -0.295), (-0.225, -0.205), (-0.175, -0.115), (-0.09, -0.066), (0.00, -0.072), (0.052, -0.16), (0.090, -0.27)])
part("soil", "earth_soil", bevel(prism(fillet(fill, 0.03, segs=3), "x", -0.163, 0.163), (lambda p, d: abs(p.x) > 0.1, 0.022), segs=2), sharp=70, moves="soil")
lumps_ = [(random.uniform(-0.12, 0.12), random.uniform(-0.33, -0.12), random.uniform(0.020, 0.040)) for _ in range(14)]
part("clods", "earth_soil", [move(stone(r), x, B[0] + float(np.interp(z, (-0.375, -0.27, -0.16, -0.072), (0.055, 0.090, 0.052, 0.0))), B[1] + z) for x, z, r in lumps_], sharp=20, detail=0.6, moves="clods")

# --- House: deck, foot of the boom, engine and its cover
carried_by("house")
deck = fillet([(-0.400, -0.300, 0.05), (-0.200, -0.440, 0.05), (0.200, -0.440, 0.05), (0.400, -0.300, 0.05), (0.400, 0.600, 0.06), (-0.400, 0.600, 0.06)], segs=3)
part("deck", "paint_dark", bevel(prism(deck, "z", 0.428, 0.458), EDGE, segs=1), detail=1.2)
foot = fillet([(-0.300, 0.450), (-0.700, 0.450, 0.03), (-0.722, 0.560, 0.05), (-0.665, 0.625, 0.055), (-0.565, 0.640, 0.05), (-0.540, 0.700, 0.06), (-0.455, 0.700, 0.06), (-0.330, 0.560, 0.08)], segs=4)
part("foot", "paint_dark", [bevel(prism(foot, "x", *sorted((0.080 * k, 0.102 * k))), EDGE, segs=1) for k in SIDES], box(0.17, 0.33, 0.020, (0, -0.535, 0.462)), box(0.17, 0.020, 0.13, (0, -0.340, 0.515)))
back = fillet([(0.300, 0.455), (0.300, 0.905, 0.02), (0.560, 0.905, 0.05), (0.655, 0.800, 0.10), (0.625, 0.690, 0.05), (0.662, 0.560, 0.10), (0.625, 0.455, 0.02)], segs=4)
slots = [move(prism(fillet([(-0.008, -0.017, 0.0078), (0.008, -0.017, 0.0078), (0.008, 0.017, 0.0078), (-0.008, 0.017, 0.0078)], segs=2), "x", -1, 1), y=0.370 + 0.037 * i, z=0.520 + 0.046 * j + 0.023 * (i % 2)) for i in range(6) for j in range(4) if not (i == 5 and j == 3)]
part("cover", "paint_red", [bevel(cut(prism(back, "x", *sorted((0.352 * k, 0.366 * k))), *slots), FINE, segs=1) for k in SIDES], box(0.710, 0.014, 0.245, (0, 0.648, 0.575)), box(0.710, 0.30, 0.014, (0, 0.420, 0.898)), box(0.700, 0.014, 0.30, (0, 0.308, 0.745)), detail=1.3)
part("back_plate", "paint_red", [prism([(0.560, 0.896), (0.566, 0.906), (0.657, 0.806), (0.650, 0.796)], "x", -0.352, 0.352), prism([(0.646, 0.802), (0.656, 0.802), (0.632, 0.690), (0.622, 0.690)], "x", -0.352, 0.352)])
part("tank", "paint_red", [bevel(box(0.300, 0.235, 0.200, (0.212 * k, 0.190, 0.800)), (lambda p, d: True, 0.014), segs=2) for k in SIDES], detail=1.2)
part("tank_things", "metal_zinc", [cyl(0.026, 0.022, "z", (0.270 * k, 0.140, 0.909), 18, 0.005) for k in SIDES], box(0.006, 0.020, 0.110, (0.364, 0.175, 0.800), 0.002), [cyl(0.007, 0.010, "x", (0.364, 0.175, z), 8) for z in (0.752, 0.848)])
part("battery", "paint_dark", bevel(box(0.300, 0.240, 0.190, (0.218, 0.170, 0.555)), EDGE, segs=1), bevel(box(0.280, 0.240, 0.230, (-0.225, 0.170, 0.575)), EDGE, segs=1), detail=0.7)
part("engine", "metal_black", bevel(box(0.340, 0.240, 0.262, (0, 0.475, 0.585)), (lambda p, d: True, 0.02), segs=2), cyl(0.070, 0.240, "x", (0.10, 0.475, 0.760), 20, 0.02), cyl(0.085, 0.060, "x", (-0.200, 0.475, 0.600), 22, 0.01), detail=0.5)
part("muffler", "metal_rusty", cyl(0.045, 0.260, "x", (-0.02, 0.590, 0.800), 16, 0.012), detail=0.5)

# --- Seat, levers, canopy
part("seat", "plastic_black", bevel(move(rot(box(0.420, 0.420, 0.085), 4), 0, 0.315, 0.968), (lambda p, d: True, 0.028), segs=3), bevel(move(rot(box(0.410, 0.075, 0.430, (0, 0, 0.215)), -11), 0, 0.500, 0.990), (lambda p, d: True, 0.030), segs=3),
     [bevel(move(rot(box(0.270, 0.030, 0.110, (0, -0.040, 0.085 + 0.125 * i)), -11), 0, 0.500, 0.990), (lambda p, d: True, 0.014), segs=2) for i in range(3)], [bevel(move(rot(box(0.060, 0.050, 0.330, (0.168 * k, -0.034, 0.210)), -11), 0, 0.500, 0.990), (lambda p, d: True, 0.020), segs=2) for k in SIDES], box(0.34, 0.34, 0.030, (0, 0.320, 0.916)), detail=1.2)
part("console", "paint_dark", bevel(prism(fillet([(-0.315, 0.800, 0.01), (-0.330, 1.020, 0.02), (-0.300, 1.060, 0.02), (-0.120, 1.060, 0.02), (-0.110, 0.800, 0.01)], segs=3), "x", -0.205, 0.205), EDGE, segs=1), [box(0.030, 0.100, 0.360, (0.180 * k, -0.200, 0.630)) for k in SIDES], box(0.360, 0.110, 0.070, (0, -0.205, 0.775), 0.006), detail=1.1)
part("fittings", "metal_zinc", [cyl(0.009, 0.050, "y", (-0.150 + 0.0375 * i, -0.335, z), 8) for i in range(9) for z in (0.865, 0.930)], detail=0.6)
part("lines", "rubber_seal", [tube(curve([(-0.150 + 0.0375 * i, -0.352, z), (-0.145 + 0.036 * i, -0.385, z - 0.05), (-0.120 + 0.030 * i, -0.355, 0.70), (-0.085 + 0.021 * i, -0.275, 0.500 + 0.012 * (i % 3))], 5), 0.0075, 6) for i in range(9) for z in (0.865, 0.930)], detail=0.5)
part("gaiters", "rubber_seal", [turned([(0, 0), (0, 0.048), (0.012, 0.050), (0.018, 0.040), (0.028, 0.042), (0.034, 0.033), (0.044, 0.034), (0.050, 0.025), (0.060, 0.026), (0.070, 0.014), (0.070, 0)], 18, "z", (0.110 * k, -0.205, 1.058)) for k in SIDES])
part("levers", "plastic_black", [tube([(0.110 * k, -0.205, 1.11), (0.110 * k, -0.190, 1.215)], 0.009, 8) for k in SIDES], [bevel(move(rot(box(0.038, 0.042, 0.125), 8), 0.110 * k, -0.182, 1.265), (lambda p, d: True, 0.015), segs=3) for k in SIDES], [tube([(0.022 * i, -0.235, 1.05), (0.022 * i, -0.222, 1.135)], 0.0055, 6) for i in (-1, 1)], [ball(0.013, (0.022 * i, -0.220, 1.142), 8) for i in (-1, 1)])
post = [(0.372, -0.030, 0.445), (0.372, -0.030, 1.215), (0.372, 0.085, 1.455), (0.372, 0.085, 2.195)]
part("posts", "paint_dark", [tube([(k * x, y, z) for x, y, z in post], 0.021, 14, 0.10) for k in SIDES], [bevel(box(0.080, 0.110, 0.012, (0.358 * k, -0.030, 0.463)), FINE, segs=1) for k in SIDES], [box(0.060, 0.34, 0.016, (0.372 * k, 0.085, 2.196), 0.004) for k in SIDES], tube([(-0.372, 0.085, 2.170), (0.372, 0.085, 2.170)], 0.014, 10), [cyl(0.029, 0.020, "z", (0.372 * k, -0.030, 1.00), 14) for k in SIDES])
part("post_bolts", "metal_zinc", [cyl(0.009, 0.014, "z", (0.358 * k + 0.030 * i, -0.030 + 0.045 * j, 0.475), 6) for k in SIDES for i in SIDES for j in SIDES])
edge_ = lambda grow, r: rect(1.00 + grow, 1.20 + grow, (0, 0.060), r, 5)  # noqa: E731
rows = [(2.200, -0.060, 0.07), (2.178, -0.010, 0.085), (2.176, 0.030, 0.09), (2.190, 0.045, 0.09), (2.228, 0.040, 0.09), (2.240, 0.020, 0.08), (2.262, -0.20, 0.08), (2.290, -0.42, 0.08), (2.300, -0.52, 0.07), (2.304, -0.80, 0.04)]
part("canopy", "paint_dark", outwards(loft([[(x, y, z) for x, y in edge_(grow, r)] for z, grow, r in rows])), detail=1.3, sharp=40)
part("canopy_ribs", "paint_dark", [bevel(box(0.80, 0.030, 0.024, (0, 0.06 + 0.25 * i, 2.192)), FINE, segs=1) for i in (-1.4, 1.4)], detail=0.6)
beacons([(0, 0.40, 2.318)], "leds", 0.85)
part("beacon_block", "plastic_black", cyl(0.060, 0.05, "z", (0, 0.40, 2.290), 20))
lamps = [work_lamp(0.30 * k, -0.500, 2.128, 1, 16) for k in SIDES]
part("lamp_boxes", "plastic_black", [a for a, _ in lamps], [box(0.030, 0.030, 0.040, (0.30 * k, -0.478, 2.178)) for k in SIDES])
part("lamp_lens", "lamp_head", [b for _, b in lamps])
part("signs", "plastic_yellow", [prism(rect(0.070, 0.050, (0.190, 0.800), 0.004), "x", -0.3635, -0.3620)], [prism(rect(0.050, 0.070, (y, z), 0.004), "x", *sorted((0.0615 * k, 0.0630 * k))) for k in SIDES for y, z in ((-0.575, 1.000),)], detail=1.2)
part("tape", "stripe_red_white", box(0.60, 0.003, 0.050, (0, 0.6565, 0.575)))
part("words", "plastic_white", [move(rot(letters("ME-01", 0.060), z=90 * k), 0.3670 * k, 0.475, 0.858) for k in SIDES])

# --- What a close look finds: pipes and hoses, welds, bolts, grease points, guards
bead = lambda points, x, r=0.0036: tube([(x, *p) for p in points], r, 5)  # noqa: E731
nipple = lambda x, p, k: [cyl(0.0055, 0.012, "x", (x + 0.005 * k, *p), 6), ball(0.0048, (x + 0.013 * k, *p), 7)]  # noqa: E731
run = np.array(boom_line, float)
way_ = np.gradient(run, axis=0)
across = np.stack([-way_[:, 1], way_[:, 0]], 1) / np.hypot(*way_.T)[:, None]
beside = lambda t, v: tuple(float(np.interp(t, np.linspace(0, 1, len(run)), (run - across * v)[:, i])) for i in (0, 1))  # noqa: E731
carried_by("boom")
part("pipes", "metal_black", [tube([(0.0745 * k, *beside(t, v)) for t in np.linspace(0.16, 0.74, 9)], 0.0055, 8) for k in SIDES for v in (0.030, 0.046)], detail=0.5)
part("pipe_clamps", "metal_zinc", [move(rot(box(0.022, 0.030, 0.042), math.degrees(math.atan2(beside(t + 0.02, 0)[1] - beside(t, 0)[1], beside(t + 0.02, 0)[0] - beside(t, 0)[0]))), 0.0725 * k, *beside(t, 0.038)) for k in SIDES for t in (0.22, 0.40, 0.58)], detail=0.5)
part("boom_hoses", "rubber_seal", [hose((0.0745 * k, *beside(0.735, v)), (0.094 * k, *beside(0.80, v + 0.03)), (0.104 * k, T[0] + 0.075 - 0.02 * i, T[1] + 0.055 + 0.02 * i), (0.108 * k, T[0] + 0.006 * i, T[1] + 0.004 * i), n=6, r=0.0078) for k in SIDES for i, v in enumerate((0.030, 0.046))], detail=0.5)
part("turn_joints", "metal_zinc", [cyl(0.0165, 0.034, "x", (0.106 * k, *T), 12, 0.003) for k in SIDES], detail=0.5)
fork = hull((-1.17, 1.712), T, 0.088, 0.066)
part("welds", "paint_red", [bead([q for q in fork if q[0] > -1.285 or q[1] < 1.72][:], 0.0605 * k) for k in SIDES], [bead([(C[0] + 0.055, C[1] - 0.055), (-0.63, 1.36), (-0.72, 1.42), (-0.775, 1.475)], 0.0665 * k) for k in SIDES], detail=0.4)
part("nipples", "metal_zinc", [m for k in SIDES for q, x in ((T, 0.091), (C, 0.083), (H, 0.083)) for m in nipple(x * k if q is not T else 0.123 * k, q, k)], detail=0.4)
part("boom_lamp", "plastic_black", bevel(box(0.050, 0.040, 0.050, (-0.040, *beside(0.50, -0.125))), EDGE, segs=1), box(0.014, 0.014, 0.050, (-0.040, *beside(0.50, -0.098))), detail=0.5)
part("sign_marks", "plastic_black", [prism([(-0.575 + 0.016 * sin(a), 1.006 + 0.016 * cos(a)) for a in (0, 120, 240)], "x", *sorted((0.0625 * k, 0.0640 * k))) for k in SIDES], [box(0.0015, 0.032, 0.0035, (0.0633 * k, -0.575, 0.984 - 0.007 * i)) for k in SIDES for i in range(2)], detail=0.8)
carried_by("arm")
q0, q1 = made["curl"][3]
part("arm_hoses", "rubber_seal", hose((0.108, *T), (0.100, *on_arm(0.035, 0.145)), (0.066, *on_arm(0.085, 0.222)), (0.020, *on_arm(0.160, 0.215)), (0, q0.y - 0.022, q0.z + 0.012), n=6, r=0.0078), hose((-0.108, *T), (-0.100, *on_arm(0.035, 0.145)), (-0.066, *on_arm(0.085, 0.225)), (-0.036, *on_arm(0.25, 0.226)), (0, q1.y - 0.022, q1.z + 0.012), n=6, r=0.0078), detail=0.5)
part("ports", "metal_zinc", [cyl(0.010, 0.022, "x", (0, q.y - 0.020, q.z + 0.011), 8) for q in (q0, q1)], detail=0.4, moves="arm")
part("welds", "paint_red", [bead([on_arm(0.005, 0.098), on_arm(0.06, 0.110), on_arm(0.235, 0.096)], 0.0565 * k) for k in SIDES], detail=0.4)
part("nipples", "metal_zinc", [m for k in SIDES for q, x in ((A, 0.067), (Q, 0.071), (L, 0.085), (B, 0.103)) for m in nipple(x * k, q, k)], detail=0.4)
part("arm_plate", "metal_aluminium", [prism(rect(0.050, 0.030, on_arm(0.42, 0.012), 0.003), "x", *sorted((0.0495 * k, 0.0512 * k))) for k in SIDES], detail=0.8)
carried_by("bucket")
hull_ = [Vector(p) for p in shell]
wear = lambda a, b: prism(from_b([tuple(q + (q - Vector((-0.06, -0.20))).normalized() * d) for d in (-0.001, 0.007) for q in (hull_[a:b] if d < 0 else hull_[a:b][::-1])]), "x", -0.017, 0.017)  # noqa: E731
part("wear", "metal_bucket", [move(wear(9, len(hull_) - 2), x) for x in (-0.118, 0, 0.118)], detail=0.6)
part("cutters", "metal_teeth", [bevel(prism(fillet(from_b([(0.108, -0.392), (0.118, -0.300), (0.088, -0.215), (0.040, -0.230), (0.045, -0.385)]), 0.008, segs=2), "x", *sorted((0.177 * k, 0.187 * k))), (lambda p, d: True, 0.002), segs=1) for k in SIDES], detail=0.7)
part("cutter_bolts", "metal_zinc", [cyl(0.008, 0.012, "x", (0.190 * k, *from_b([q])[0]), 6) for k in SIDES for q in ((0.066, -0.350), (0.066, -0.265))], [cyl(0.0055, 0.046, "x", (x, *from_b([(0.082, -0.399)])[0]), 6) for x in (-0.145, -0.048, 0.048, 0.145)], detail=0.4)
part("welds_b", "metal_bucket", [tube([(x + 0.009 * j, *p) for p in from_b([(-0.200, -0.097), (-0.140, -0.068), (-0.085, -0.040), (0.046, -0.036)])], 0.004, 5) for x in (-0.080, 0.080) for j in SIDES], detail=0.4)
part("nipples", "metal_zinc", [m for k in SIDES for m in nipple(0.103 * k, E, k)], detail=0.4)

# The tracks: teeth inside the belt, bolts of the wheels, the motors that drive them, a cover over what keeps them tight
carried_by("")
tooth = bevel(prism([(-0.011, 0), (0.011, 0), (0.006, -0.020), (-0.006, -0.020)], "x", -0.016, 0.016), (lambda p, d: True, 0.002), segs=1)
part("guides", "rubber_tyre", tooth, at=[Matrix.Translation((TX * k, *(y if abs(y) <= TY else (TY if y > 0 else -TY) + (abs(y) - TY) * (0.131 / 0.157) * (1 if y > 0 else -1), TZ + (z - TZ) * 0.131 / 0.157))) @ Matrix.Rotation(rad(a), 4, "X") for k in SIDES for y, z, a in spots], detail=0.4)
ring_ = lambda y, r, n, x, s, h: [cyl(s, h, "x", (x, y + r * cos(a), TZ + r * sin(a)), 6) for a in np.linspace(0, 360, n, endpoint=False)]  # noqa: E731
part("wheel_bolts", "metal_zinc", [m for k in SIDES for y in (-TY, TY) for m in ring_(y, 0.068, 8, (TX + 0.056) * k, 0.0075, 0.010) + ring_(y, 0.042, 6, (TX + 0.078) * k, 0.006, 0.010)], detail=0.5)
part("motors", "metal_black", [turned([(0, 0), (0, 0.082), (0.030, 0.082), (0.034, 0.066), (0.090, 0.066), (0.096, 0.050), (0.096, 0)], 20, "x", (TX * k - (0.158 if k > 0 else -0.062), TY, TZ)) for k in SIDES], [cyl(0.0095, 0.045, "z", (0.255 * k, TY + 0.02 * j, TZ + 0.070), 8) for k in SIDES for j in SIDES], detail=0.5)
part("motor_hoses", "rubber_seal", [hose((0.255 * k, TY + 0.02 * j, TZ + 0.090), (0.235 * k, TY - 0.05 + 0.02 * j, TZ + 0.145), (0.190 * k, 0.33 + 0.02 * j, 0.290), (0.150 * k + 0.02 * j, 0.245, 0.262), n=5, r=0.008) for k in SIDES for j in SIDES], detail=0.5)
part("covers_t", "paint_dark", [cyl(0.034, 0.010, "x", (0.465 * k, 0.190, 0.190), 18, 0.003) for k in SIDES], [bevel(box(0.034, 0.090, 0.012, (0.440 * k, y, 0.262 - 0.0403 * (y + 0.300))), (lambda p, d: True, 0.003), segs=1) for k in SIDES for y in (-0.20, 0.02)], detail=0.5)
part("cover_bolts", "metal_zinc", [cyl(0.0052, 0.008, "x", (0.471 * k, 0.190 + 0.024 * cos(a), 0.190 + 0.024 * sin(a)), 6) for k in SIDES for a in (90, 210, 330)], [cyl(0.008, 0.012, "z", (x, y, 0.313), 6) for x in (-0.28, 0.28) for y in (-0.20, 0, 0.20)], detail=0.4)
part("ties", "metal_black", [move(rot(torus(0.026, 0.0075, segs=16, sides=7), 0, 90), 0.18 * k, 0.268, 0.215) for k in SIDES], detail=0.4)

# The blade: ribs and end plates, bolts of its edge, hoses
part("blade_ribs", "paint_dark", [bevel(prism([(-0.916, 0.060), (-0.870, 0.175), (-0.870, 0.235), (-0.928, 0.262), (-0.906, 0.160)], "x", x - 0.006, x + 0.006), (lambda p, d: True, 0.002), segs=1) for x in (-0.40, -0.12, 0.12, 0.40)], [bevel(prism([(-0.984, 0.022), (-0.915, 0.022), (-0.898, 0.160), (-0.944, 0.290), (-0.972, 0.290), (-0.956, 0.16)], "x", *sorted((0.463 * k, 0.473 * k))), (lambda p, d: True, 0.002), segs=1) for k in SIDES], tube([(-0.462, -0.950, 0.287), (0.462, -0.950, 0.287)], 0.010, 8), detail=0.7)
part("edge_bolts", "metal_zinc", [move(rot(cyl(0.009, 0.010, "y", (0, 0, 0), 6), 18), x, -0.9545, 0.048) for x in np.linspace(-0.40, 0.40, 8)], [cyl(0.008, 0.010, "z", (0.220 * k, -0.400 - 0.05 * i, 0.238), 6) for k in SIDES for i in (0, 1)], detail=0.5)
part("blade_hoses", "rubber_seal", [hose((0.014 * j, -0.400, 0.288), (0.030 * j, -0.42, 0.318), (0.060 * j, -0.36, 0.325), (0.075 * j, -0.27, 0.300), n=5, r=0.0075) for j in SIDES], detail=0.5)

# The house: mat, pedals, instruments, belt, hinges, latches, stack, extinguisher, mirror, wires
carried_by("house")
part("mat", "rubber_seal", box(0.640, 0.225, 0.006, (0, -0.045, 0.460), 0.002), [box(0.600, 0.006, 0.0045, (0, -0.140 + 0.019 * i, 0.464)) for i in range(11)], detail=0.8)
part("foot_pedals", "metal_black", [bevel(move(rot(box(0.070, 0.115, 0.010), 24), x, -0.190, 0.505), (lambda p, d: True, 0.003), segs=1) for x in (-0.270, 0.270)], [box(0.020, 0.030, 0.045, (x, -0.195, 0.480)) for x in (-0.270, 0.270)], [move(rot(box(0.060, 0.008, 0.005, (0, -0.040 + 0.020 * i, 0.007)), 24), x, -0.190, 0.505) for x in (-0.270, 0.270) for i in range(5)], detail=0.5)
instruments(-0.030, -0.1065, 0.975, -2, 0.220, 0.085, near=True)
part("switches", "plastic_black", [cyl(0.010, 0.016, "y", (0.115 + 0.032 * i, -0.108, 0.985), 12) for i in range(3)], [bevel(box(0.018, 0.014, 0.028, (0.115 + 0.032 * i, -0.108, 0.935)), (lambda p, d: True, 0.003), segs=1) for i in range(3)], tube([(0.208, -0.240, 0.950), (0.232, -0.240, 0.955), (0.240, -0.200, 1.055)], 0.0055, 6), ball(0.012, (0.240, -0.198, 1.062), 8), detail=0.5)
part("console_bolts", "metal_zinc", [cyl(0.006, 0.008, "x", (0.2075 * k, y, z), 6) for k in SIDES for y, z in ((-0.300, 0.83), (-0.135, 0.83), (-0.305, 1.02), (-0.140, 1.03))], [cyl(0.0035, 0.018, "y", (0.115, -0.096, 0.985), 6)], detail=0.4)
part("belts", "rubber_seal", [tube([(0.222 * k, 0.440, 0.905), (0.226 * k, 0.400, 0.985), (0.195 * k, 0.300, 1.022), (0.060 * k, 0.215, 1.022)], 0.0165, 6, flat=0.22) for k in SIDES], detail=0.5)
part("buckle", "plastic_red", bevel(box(0.050, 0.062, 0.018, (0.035, 0.208, 1.020)), (lambda p, d: True, 0.004), segs=1), detail=0.5)
part("seat_seams", "rubber_seal", [move(rot(box(0.005, 0.36, 0.005, (0, 0, 0.0420)), 4), x, 0.315, 0.968) for x in (-0.115, 0.115)], detail=0.4)
part("hinges", "metal_black", [cyl(0.008, 0.050, "z", (0.369 * k, 0.312, z), 10) for k in SIDES for z in (0.540, 0.780)], [box(0.005, 0.034, 0.040, (0.3675 * k, 0.330, z)) for k in SIDES for z in (0.540, 0.780)], [bevel(box(0.014, 0.060, 0.026, (0.370 * k, 0.585, 0.745)), (lambda p, d: True, 0.003), segs=1) for k in SIDES], [tube([(0.364 * k, 0.400, 0.745), (0.388 * k, 0.410, 0.745), (0.388 * k, 0.500, 0.745), (0.364 * k, 0.510, 0.745)], 0.0065, 8, 0.012) for k in SIDES], detail=0.5)
part("panel_bolts", "metal_zinc", [cyl(0.0062, 0.008, "x", (0.3685 * k, y, z), 6) for k in SIDES for y, z in ((0.325, 0.475), (0.460, 0.475), (0.605, 0.475), (0.325, 0.880), (0.630, 0.720), (0.635, 0.580))], [cyl(0.0062, 0.008, "y", (x, 0.657, z), 6) for x in (-0.335, 0.335) for z in (0.475, 0.680)], [cyl(0.0085, 0.012, "x", (0.105 * k, y, z), 6) for k in SIDES for y, z in ((-0.40, 0.480), (-0.52, 0.475), (-0.64, 0.475))], [cyl(0.007, 0.010, "z", (x, y, 0.461), 6) for x in (-0.372, 0.372) for y in (-0.27, 0.05, 0.28)], detail=0.4)
part("stack", "metal_rusty", tube([(-0.285, 0.545, 0.890), (-0.285, 0.545, 1.060), (-0.315, 0.580, 1.110)], 0.021, 12, 0.03), detail=0.6)
part("stack_guard", "metal_black", [move(frame(circle(0.033, segs=18), circle(0.029, segs=18), "z", z - 0.006, z + 0.006), -0.285, 0.545) for z in (0.925, 0.975, 1.025)], [cyl(0.0035, 0.118, "z", (-0.285 + 0.031 * cos(a), 0.545 + 0.031 * sin(a), 0.972), 6) for a in range(30, 360, 60)], cyl(0.038, 0.010, "z", (-0.285, 0.545, 0.909), 18, 0.003), detail=0.5)
part("tow", "metal_black", bevel(prism(fillet([(0.650, 0.460), (0.650, 0.535), (0.710, 0.520, 0.025), (0.710, 0.470, 0.025)], segs=3), "x", -0.010, 0.010), (lambda p, d: True, 0.002), segs=1), box(0.090, 0.010, 0.095, (0, 0.659, 0.495), 0.002), detail=0.5)
part("reflectors", "reflect_red", [box(0.090, 0.004, 0.034, (0.270 * k, 0.6565, 0.650), 0.001) for k in SIDES], detail=0.6)
part("tube_bottle", "paint_red", turned([(0, 0), (0, 0.038), (0.008, 0.043), (0.200, 0.043), (0.225, 0.034), (0.240, 0.016), (0.255, 0.016), (0.255, 0)], 20, "z", (-0.437, -0.030, 0.560)), detail=0.7)
part("bottle_things", "plastic_black", bevel(box(0.030, 0.040, 0.032, (-0.437, -0.030, 0.826)), EDGE, segs=1), box(0.012, 0.075, 0.010, (-0.437, -0.055, 0.848), 0.002), hose((-0.437, -0.048, 0.820), (-0.440, -0.088, 0.800), (-0.440, -0.090, 0.720), (-0.440, -0.083, 0.640), n=5, r=0.007), [move(frame(circle(0.0465, segs=20), circle(0.0428, segs=20), "z", z - 0.009, z + 0.009), -0.437, -0.030) for z in (0.610, 0.730)], detail=0.5)
head, glass_ = mirror_head(-0.462, -0.065, 1.520, 0.110, 0.170)
part("mirror", "plastic_black", head, tube([(-0.372, 0.075, 1.440), (-0.372, -0.060, 1.470), (-0.400, -0.092, 1.490), (-0.445, -0.090, 1.500)], 0.0075, 8, 0.02), detail=0.6)
part("mirror_glass", "chrome_mirror", glass_, detail=0.7)
part("wires", "rubber_seal", [tube([(0.398 * k, -0.030, 0.480), (0.398 * k, -0.030, 1.210), (0.398 * k, 0.085, 1.450), (0.398 * k, 0.085, 2.150)], 0.0065, 6, 0.08) for k in (1,)], hose((0.398, 0.085, 2.145), (0.385, 0.00, 2.184), (0.33, -0.30, 2.186), (0.30, -0.455, 2.180), n=5, r=0.0060), detail=0.4)
part("wire_clips", "plastic_black", [cyl(0.0255, 0.014, "z", (0.377, -0.030, z), 14) for z in (0.62, 0.80, 1.13)] + [cyl(0.0255, 0.014, "z", (0.377, 0.085, z), 14) for z in (1.60, 1.90)], detail=0.4)
part("canopy_edge", "rubber_seal", frame(edge_(0.054, 0.09), edge_(0.034, 0.09), "z", 2.200, 2.214), detail=0.4)
part("canopy_bolts", "metal_zinc", [cyl(0.009, 0.012, "z", (0.372 * k, 0.085 + 0.13 * j, 2.2585), 6) for k in SIDES for j in SIDES], [cyl(0.006, 0.008, "z", (0.372 * k, 0.085 + 0.14 * j, 2.186), 6) for k in SIDES for j in SIDES], detail=0.4)
part("canopy_label", "plastic_plate", box(0.16, 0.10, 0.003, (0, -0.10, 2.2005)), detail=0.7)
save()
