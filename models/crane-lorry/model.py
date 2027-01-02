# texture: 4096
# Lorry with a crane, 6x4: knuckle crane behind the cab, standing on its legs, and a flat bed with drain pipes and shaft rings. It is setting one pipe down. Metres, Z up, it drives to -Y.
# joined: beacon* *, strobe* *, led_* *, bar_a* *, bar_b* *, tread tyre, lamp_cover lamp_box, lamp_back lamp_box, frame frame, wheel wheel, mirrors mirrors, fenders cab, dash wheel, door_bars panes, frame drum_r, frame drum, drum_r rim_in, mirror_arms visor, springs springs, silencer silencer_arms, side_guard_arms side_guard_arms, pins column_ears, pins main, pins main_ears, pins outer, pins rams, pins tip, pins hook, column_ears column, leg_beams foot, leg_beams legs, leg_rods legs, foot foot, foot_studs foot_plates, pipes_up hose_clips, wheel *, gauges* *, dials* *, needles* *, pedals *, gear* *, radio* *, door_rest *, seats seats, belts *, buckles *, glove *
from lorry import *
from moves import about, moving

MID = -1.07                                      # the crane, between the cab and the bed
A, UP = (-1.10, 3.05), 52                        # foot of the main boom, and its angle
L1, DOWN = 2.35, -6
B = (A[0] + L1 * cos(UP), A[1] + L1 * sin(UP))
L2 = 2.487
C = (B[0] + L2 * cos(DOWN), B[1] + L2 * sin(DOWN))
arm = lambda p, turn_: Matrix.Translation((0, *p)) @ Matrix.Rotation(rad(turn_), 4, "X")  # noqa: E731
MAIN, OUTER = arm(A, UP), arm(B, DOWN)
FRONT, REAR, FLOOR = -0.54, 4.06, 1.245
LEG = 2.08
RO, RI, LONG = 0.300, 0.238, 2.40
HUNG = (C[0], 2.45)


def on(matrix, *many):
    for m in each(many):
        m.transform(matrix)
    return list(each(many))


def point(matrix, s, h):
    return tuple(matrix @ Vector((0, s, h)))[1:]


def beam(*sections):
    """A box beam along Y: (y, width, height) at each place, h the height of its middle."""
    return outwards(loft([[(u, y, h + v) for u, v in rect(w, t, r=0.022, segs=2)] for y, w, t, h in sections]))


tube_ = lambda n: outwards(turned([(-1.2, RI + 0.012), (-1.2, RO - 0.030), (-1.192, RO - 0.022), (-1.09, RO - 0.022), (-1.08, RO - 0.004), (-1.06, RO), (1.19, RO), (1.2, RO - 0.010), (1.2, RI + 0.045), (1.11, RI + 0.040), (1.10, RI), (-1.2, RI)], n, "y"))  # noqa: E731
LAID = [(-0.61, 2.82, FLOOR + 0.08 + RO), (0.61, 2.82, FLOOR + 0.08 + RO)]

if LOD:
    far(black=[box(0.55, 0.64, 0.55, (-0.95, -1.12, 0.76)), box(0.24, 0.20, 1.75, (0.86, -1.53, 2.05))] if LOD == 2 else (), frame=[box(0.94, 4.5, 0.16, (0, 1.78, 1.11)), box(2.44, 4.6, 0.10, (0, 1.76, 1.19)), box(0.96, 0.56, 0.34, (0, MID, 1.20)), *[box(0.16, 0.16, 1.5, (LEG * k, MID, 0.80)) for k in SIDES]])
    if LOD == 2:
        part("crane", "paint_orange", box(4.1, 0.20, 0.20, (0, MID, 1.20)), box(0.34, 0.36, 1.75, (0, MID, 2.26)), on(MAIN, box(0.25, L1 + 0.1, 0.28, (0, L1 / 2, 0))), on(OUTER, box(0.20, 1.5, 0.24, (0, 0.75, 0)), box(0.14, 1.0, 0.17, (0, 1.98, 0))))
        part("rams", "metal_black", [beam_ for p, q in (((-0.78, 1.75), point(MAIN, 1.05, -0.21)), (point(MAIN, 0.75, 0.27), point(OUTER, -0.10, 0.30))) for beam_ in [prism(strip([p, q], [0.11, 0.11]), "x", -0.055, 0.055)]])
        part("sides", "metal_aluminium", [box(0.03, REAR - FRONT, 0.40, (1.215 * k, (REAR + FRONT) / 2, 1.45)) for k in SIDES], box(2.40, 0.03, 0.40, (0, REAR - 0.02, 1.45)))
        part("wall", "paint_orange", box(2.40, 0.05, 0.76, (0, FRONT + 0.02, 1.62)))
        part("load", "concrete_grey", [move(turned([(-1.2, RI), (-1.2, RO), (1.2, RO), (1.2, RI)], 8, "y"), *p) for p in LAID], turned([(0.51, 0), (0.60, 0), (0.60, 1.0), (0.51, 1.0)], 12, "z", (0, 0.42, FLOOR + 0.08)))
        carried_by("load")
        part("hung", "concrete_grey", move(turned([(-1.2, RI), (-1.2, RO), (1.2, RO), (1.2, RI)], 8, "y"), 0, *HUNG))
        part("slings", "fabric_orange", [prism(strip([(C[0], C[1] - 0.30), (C[0] + 0.65 * k, HUNG[1] + RO)], [0.05, 0.05]), "x", -0.01, 0.01) for k in SIDES], box(0.05, 0.05, 0.35, (0, C[0], C[1] - 0.15)))
    else:
        part("crane", "paint_orange", prism([(MID - 0.12, 1.5), (MID + 0.18, 1.5), (B[0] + 0.1, B[1] + 0.1), (B[0] - 0.2, B[1])], "x", -0.13, 0.13))
        part("bed", "metal_aluminium", box(2.44, 4.6, 0.60, (0, 1.76, 1.40)))
    save()

cab(fine=False)
chassis(fine=False)
left_side()
stack(fine=False)
side_guard()
random.seed(23)

# --- Crane: foot on the rails, legs on their pads
part("foot", "paint_orange", bevel(box(0.96, 0.54, 0.33, (0, MID, 1.195)), (lambda *_: True, 0.020), segs=1), bevel(box(2.30, 0.235, 0.235, (0, MID, 1.20)), (lambda p, d: True, 0.016), segs=1), [bevel(box(0.03, 0.262, 0.262, (1.15 * k, MID, 1.20)), (lambda *_: True, 0.006), segs=1) for k in SIDES])
part("foot_studs", "metal_zinc", [cyl(0.011, 0.40, "z", (0.505 * k, y, 0.90), 8) for k in SIDES for y in (MID - 0.285, MID + 0.285)], detail=0.6)
part("foot_plates", "metal_black", [box(0.15, 0.065, 0.022, (0.475 * k, y, z)) for k in SIDES for y in (MID - 0.285, MID + 0.285) for z in (0.745, 1.041)], detail=0.6)
part("leg_beams", "metal_galvanised", [bevel(box(1.02, 0.180, 0.180, (1.60 * k, MID, 1.20)), (lambda *_: True, 0.012), segs=2) for k in SIDES])
part("legs", "paint_orange", [turned([(0.66, 0.0458), (0.66, 0.082), (0.70, 0.086), (1.62, 0.086), (1.65, 0.078), (1.65, 0)], 18, "z", (LEG * k, MID, 0)) for k in SIDES], [bevel(box(0.115, 0.20, 0.28, ((LEG - 0.095) * k, MID, 1.20)), (lambda *_: True, 0.010), segs=1) for k in SIDES])
part("leg_rods", "chrome_rod", [cyl(0.046, 0.62, "z", (LEG * k, MID, 0.44), 20) for k in SIDES])
part("leg_feet", "metal_black", [turned([(0.05, 0), (0.05, 0.155), (0.066, 0.155), (0.085, 0.10), (0.115, 0.062), (0.17, 0.062), (0.17, 0)], 18, "z", (LEG * k, MID, 0)) for k in SIDES])
part("leg_pads", "wood_mat", [bevel(box(0.52, 0.52, 0.050, (LEG * k, MID + 0.02 * k, 0.025)), (lambda *_: True, 0.006), segs=1) for k in SIDES])
part("leg_tape", "stripe_red_white", [turned([(0.84, 0.0870), (1.02, 0.0870), (1.02, 0.0850), (0.84, 0.0850)], 18, "z", (LEG * k, MID, 0)) for k in SIDES])
part("leg_lamps", "lamp_amber", [cyl(0.026, 0.035, "z", (LEG * k, MID, 1.665), 10) for k in SIDES])
part("slew", "metal_black", turned([(1.35, 0), (1.35, 0.255), (1.385, 0.265), (1.40, 0.255), (1.41, 0.235), (1.455, 0.235), (1.455, 0)], 36, "z", (0, MID, 0)))

# --- Column and main boom
four = lambda w, d, z, y=MID, r=0.03: [(x, v, z) for x, v in rect(w, d, (0, y), r, 3)]  # noqa: E731
part("column", "paint_orange", outwards(loft([four(0.40, 0.44, 1.45), four(0.40, 0.44, 1.56), four(0.30, 0.34, 1.80), four(0.26, 0.32, 2.66), four(0.26, 0.30, 2.80)])), [bevel(prism(fillet([(MID - 0.155, 2.52), (MID + 0.155, 2.52), (A[0] + 0.125, 3.06, 0.10), (A[0] + 0.06, 3.19, 0.08), (A[0] - 0.06, 3.19, 0.08), (A[0] - 0.125, 3.06, 0.10)], segs=4), "x", 0.130 * k, 0.162 * k), (lambda *_: True, 0.005), segs=1) for k in SIDES], detail=1.3)
part("column_ears", "paint_orange", [prism(hull((-0.78, 1.75), (MID + 0.13, 1.72), 0.075, 0.16), "x", 0.088 * k, 0.112 * k) for k in SIDES])
part("main", "paint_orange", on(MAIN, beam((-0.02, 0.20, 0.20, 0), (0.22, 0.245, 0.29, 0), (1.05, 0.245, 0.30, 0), (L1 - 0.16, 0.205, 0.23, 0)), [cyl(0.095, 0.245, "x", (0, 0, 0), 18, 0.008), cyl(0.100, 0.215, "x", (0, L1, 0), 18, 0.008), box(0.19, 0.24, 0.17, (0, L1 - 0.12, 0))]), detail=1.3)
part("main_ears", "paint_orange", on(MAIN, [prism(hull((s, h), (s + d, 0.10 * t), 0.062, 0.13), "x", 0.082 * k, 0.106 * k) for s, h, d, t in ((1.05, -0.21, 0.02, -1), (0.75, 0.27, 0.04, 1)) for k in SIDES]))
part("outer", "paint_orange", on(OUTER, beam((0.12, 0.185, 0.20, 0), (0.28, 0.200, 0.245, 0), (1.49, 0.200, 0.235, 0)), [bevel(prism(fillet([(-0.115, -0.05, 0.05), (-0.115, 0.06), (-0.165, 0.29, 0.06), (-0.10, 0.375, 0.05), (-0.03, 0.34, 0.05), (0.16, 0.13, 0.06), (0.36, 0.105), (0.36, -0.105), (0.10, -0.115, 0.08), (-0.06, -0.115, 0.06)], segs=3), "x", 0.109 * k, 0.137 * k), (lambda *_: True, 0.005), segs=1) for k in SIDES], [bevel(frame(rect(0.232, 0.268, r=0.026), rect(0.198, 0.232, r=0.02), "y", 1.455, 1.515), (lambda *_: True, 0.004), segs=1)]), detail=1.3)
part("outer_webs", "paint_orange", on(OUTER, [box(0.014, 0.20, 0.19, (0.104 * k, 0.24, 0)) for k in SIDES]), detail=0.6)
part("sections", "paint_grey", on(OUTER, [bevel(box(0.158, 0.62, 0.190, (0, 1.77, 0)), (lambda *_: True, 0.010), segs=1), bevel(frame(rect(0.186, 0.218, r=0.02), rect(0.156, 0.188, r=0.012), "y", 2.045, 2.090), (lambda *_: True, 0.003), segs=1), bevel(box(0.122, 0.40, 0.148, (0, 2.24, 0)), (lambda *_: True, 0.008), segs=1)]))
part("tip", "metal_black", on(OUTER, [bevel(prism(fillet([(2.40, 0.06), (2.40, -0.066), (2.45, -0.085), (L2 + 0.045, -0.085, 0.04), (L2 + 0.055, 0.03, 0.05), (2.48, 0.06, 0.02)], segs=3), "x", 0.040 * k, 0.060 * k), (lambda *_: True, 0.004), segs=1) for k in SIDES]))
ends = lambda w, p, r, n=14: [cyl(r, 2 * w, "x", (0, *p), n)] + [cyl(r * 1.45, 0.020, "x", (w * k, *p), n) for k in SIDES]  # noqa: E731
part("pins", "metal_zinc", ends(0.172, A, 0.048), ends(0.147, B, 0.046), ends(0.147, point(OUTER, -0.10, 0.30), 0.030, 12), [cyl(r, 2 * w, "x", (0, *p), 12, 0.006) for w, p, r in ((0.126, (-0.78, 1.75), 0.036), (0.120, point(MAIN, 1.05, -0.21), 0.036), (0.120, point(MAIN, 0.75, 0.27), 0.032), (0.072, point(OUTER, L2, -0.040), 0.020))])

# --- Rams and their hoses
paint, rods, glands = [], [], []
for p, q, bore, bar, out in (((-0.78, 1.75), point(MAIN, 1.05, -0.21), 0.072, 0.042, 0.72), (point(MAIN, 0.75, 0.27), point(OUTER, -0.10, 0.30), 0.056, 0.034, 0.50)):
    a, b, c, _ = ram(p, q, 0, bore, bar, out)
    paint += a
    rods += b
    glands += c
part("rams", "paint_dark", paint)
part("rods", "chrome_rod", rods, on(OUTER, [cyl(0.018, 0.62, "y", (0, 1.76, 0.172), 14)]))
part("glands", "metal_black", glands, on(OUTER, [cyl(0.037, 0.03, "y", (0, 1.445, 0.172), 18, 0.004)]), detail=0.8)
part("reach_ram", "paint_dark", on(OUTER, [cyl(0.032, 0.98, "y", (0, 0.95, 0.172), 18, 0.006), box(0.06, 0.05, 0.05, (0, 0.47, 0.135)), box(0.06, 0.05, 0.05, (0, 1.38, 0.134))]), detail=0.8)
part("reach_eye", "metal_black", on(OUTER, [box(0.05, 0.035, 0.085, (0, 2.065, 0.148), 0.006)]), detail=0.6)
part("pipes_up", "rubber_seal", [tube(curve([(0.190, MID - 0.12 + d, 1.46), (0.190, MID - 0.12 + d, 2.50), (0.200, A[0] - 0.16 + d * 0.6, 2.96), (0.190, *point(MAIN, 0.14, 0.05 - d)), (0.1375, *point(MAIN, 0.42, 0.07 - d)), (0.1375, *point(MAIN, 1.20, 0.07 - d)), (0.1375, *point(MAIN, L1 - 0.34, 0.06 - d)), (0.168, *point(MAIN, L1 - 0.14, 0.05 - d)), (0.160, *point(OUTER, 0.22, 0.05 - d)), (0.115, *point(OUTER, 0.52, 0.05 - d)), (0.115, *point(OUTER, 1.00, 0.05 - d))], 2), 0.0155, 6) for d in (0, 0.044, 0.088)], detail=0.5)
part("hose_clips", "metal_zinc", on(MAIN, [box(0.030, 0.022, 0.136, (0.1365, s, 0.018)) for s in (0.55, 1.18, 1.80)]), on(OUTER, [box(0.028, 0.022, 0.136, (0.1130, s, 0.002)) for s in (0.62, 0.99)]), [box(0.075, 0.136, 0.022, (0.165, MID - 0.072, z)) for z in (1.92, 2.45)], detail=0.5)
part("code", "paint_decal", on(MAIN, move(rot(letters("CG-01", 0.15), z=-91), -0.1157, 1.50, 0)))
part("danger", "stripe_yellow_black", on(OUTER, [box(0.003, 0.34, 0.15, (0.1012 * k, 1.24, 0)) for k in SIDES]))

# --- Valves and levers, on the driver's side
part("valves", "metal_black", bevel(box(0.16, 0.36, 0.16, (-0.60, MID, 1.44)), (lambda *_: True, 0.008), segs=1), [box(0.10, 0.07, 0.06, (-0.52, MID + 0.10 * k, 1.34)) for k in SIDES], [box(0.10, 0.032, 0.05, (-0.71, MID - 0.15 + 0.06 * i, 1.44)) for i in range(6)], detail=0.8)
part("levers", "metal_zinc", [cyl(0.006, 0.20, "z", (-0.735, MID - 0.15 + 0.06 * i, 1.55), 8) for i in range(6)], detail=0.6)
part("knobs", "plastic_black", [cyl(0.017, 0.030, "z", (-0.735, MID - 0.15 + 0.06 * i, 1.655), 8) for i in range(6)], detail=0.6)
part("valve_hoses", "rubber_seal", [hose((-0.55, MID - 0.12 + 0.08 * i, 1.515), (-0.50, MID - 0.09 + 0.06 * i, 1.66), (-0.33, MID - 0.05 + 0.04 * i, 1.66), (-0.19, MID - 0.04 + 0.04 * i, 1.58), n=3, r=0.014) for i in (0, 2)], detail=0.5)

# --- Hook, slings and the pipe in the air, which sways and turns a little
hx, hz = C[0], point(OUTER, L2, -0.040)[1]
carried_by("load")
EVERY, HANGS = 24.0, (0, hx, hz)
wave = lambda n, t: sin(360 * n * t / EVERY)  # noqa: E731
moving(EVERY, dict(load=(None, HANGS), **rolling()), lambda t: dict(load=about(HANGS, "Y", 1.5 * wave(9, t) * (0.7 + 0.3 * wave(1, t))) @ about(HANGS, "X", 0.7 * wave(8, t)) @ about(HANGS, "Z", 7 * wave(1, t) + 2.5 * wave(3, t))), spins=rolling())
part("hook", "metal_black", bevel(prism(hull((hx, hz), (hx, hz - 0.115), 0.036, 0.030), "x", -0.014, 0.014), (lambda *_: True, 0.004), segs=1), cyl(0.032, 0.055, "z", (0, hx, hz - 0.165), 18, 0.006), cyl(0.016, 0.05, "z", (0, hx, hz - 0.205), 12))
curl = [(hx, hz - 0.21), (hx - 0.004, hz - 0.25), (hx - 0.045, hz - 0.285), (hx - 0.060, hz - 0.335), (hx - 0.035, hz - 0.385), (hx + 0.012, hz - 0.398), (hx + 0.052, hz - 0.370), (hx + 0.062, hz - 0.325)]
part("hook_claw", "paint_yellow", bevel(prism(strip(curve(curl, 4), np.interp(np.linspace(0, 1, len(curve(curl, 4))), [0, 0.3, 0.7, 1], [0.034, 0.040, 0.050, 0.014])), "x", -0.016, 0.016), (lambda *_: True, 0.006), segs=1))
ring_z = hz - 0.398 + 0.025 + 0.072 + 0.001
part("sling_ring", "metal_zinc", torus(0.062, 0.010, (0, hx + 0.008, ring_z - 0.062), "x", 14, 6))
belt, width = [], 0.055
for k in SIDES:
    low = Vector((0, hx + 0.68 * k, HUNG[1]))
    top = Vector((0, hx + 0.030 * k, ring_z - 0.118))
    for s in SIDES:
        side_ = [(s * 0.012, *top[1:]), (s * 0.050, *(top + (low - top) * 0.35)[1:])]
        t0 = math.degrees(math.asin(min(1, 0.16)))
        wrap = [(s * (RO + 0.004) * sin(t), low.y, low.z + (RO + 0.004) * cos(t)) for t in np.linspace(32, 184, 9)]
        belt.append(outwards(loft([[(x + n * a, y + b, z + n * 0.4 * a) for a, b in ((0, -width / 2), (0.005 * s, -width / 2), (0.005 * s, width / 2), (0, width / 2))] for (x, y, z), n in [(p, 1) for p in side_] + [(p, 1) for p in wrap]])))
part("slings", "fabric_orange", belt)
part("hung", "concrete_grey", move(tube_(20), 0, *HUNG))

carried_by(None)
# --- Flat bed: bearers, boards, posts, drop sides, front wall
part("bed_bearers", "metal_black", [box(0.09, 4.58, 0.120, (0.43 * k, 1.76, 1.090)) for k in SIDES], [box(2.36, 0.06, 0.060, (0, y, 1.180)) for y in np.linspace(FRONT + 0.10, REAR - 0.10, 7)], detail=0.5)
part("bed_rim", "paint_dark", [bevel(prism([(k * 1.180, 1.135), (k * 1.232, 1.135), (k * 1.232, FLOOR + 0.004), (k * 1.180, FLOOR + 0.004)], "y", FRONT, REAR), (lambda *_: True, 0.006), segs=1) for k in SIDES], [bevel(box(2.36, 0.045, 0.115, (0, y, 1.1925)), (lambda *_: True, 0.006), segs=1) for y in (FRONT + 0.0225, REAR - 0.0225)])
boards = np.linspace(-1.179, 1.179, 12)
part("bed_boards", "wood_plank", [box(b - a - 0.005, REAR - FRONT - 0.094, 0.034, ((a + b) / 2, (FRONT + REAR) / 2, 1.2275)) for a, b in zip(boards, boards[1:])])
part("posts", "paint_dark", [box(0.050, 0.075, 0.47, (1.212 * k, y, 1.480)) for k in SIDES for y in (FRONT + 0.0375, 1.76, REAR - 0.0375)])
profile = [(0.0, 1.256), (0.026, 1.256), (0.026, 1.335), (0.018, 1.345), (0.018, 1.365), (0.026, 1.375), (0.026, 1.465), (0.018, 1.475), (0.018, 1.495), (0.026, 1.505), (0.026, 1.595), (0.018, 1.605), (0.018, 1.625), (0.030, 1.635), (0.030, 1.668), (0.0, 1.668)]
part("sides", "metal_aluminium", [prism([(k * (1.200 + u), z) for u, z in profile], "y", a + 0.006, b - 0.006) for k in SIDES for a, b in ((FRONT + 0.075, 1.7225), (1.7975, REAR - 0.075))], prism([(REAR - 0.034 + u, z) for u, z in profile], "x", -1.180, 1.180))
part("hinges", "metal_zinc", [box(0.016, 0.075, 0.11, (1.2345 * k, y, 1.262)) for k in SIDES for y in (-0.20, 0.64, 1.45, 2.08, 2.92, 3.72)], [box(0.075, 0.016, 0.11, (x, REAR + 0.001, 1.262)) for x in (-0.95, -0.32, 0.32, 0.95)], detail=0.6)
part("wall", "paint_orange", [box(0.07, 0.055, 0.78, (x, FRONT + 0.0275, 1.638)) for x in (-1.115, -0.38, 0.38, 1.115)], [bevel(box(2.30, 0.060, 0.060, (0, FRONT + 0.0275, 2.030)), (lambda *_: True, 0.008), segs=1)], [box(0.665, 0.012, 0.74, (0.7475 * k, FRONT + 0.0275, 1.625)) for k in SIDES], box(0.69, 0.012, 0.74, (0, FRONT + 0.0275, 1.625)), detail=1.2)

# --- What it brought: two more pipes on their timbers, and shaft rings
part("timbers", "wood_pine", [bevel(box(w, 0.10, 0.080, (0, y, FLOOR + 0.040)), (lambda *_: True, 0.005), segs=1) for w, y in ((2.02, 2.07), (2.02, 3.57), (1.24, 0.04), (1.24, 0.80))])
part("wedges", "wood_pine", [prism([(k * (x + d * 0.125), FLOOR + 0.0795), (k * (x + d * 0.335), FLOOR + 0.0795), (k * (x + d * 0.335), FLOOR + 0.19)], "y", y - 0.045, y + 0.045) for k in SIDES for x in (0.61,) for d in SIDES for y in (2.07, 3.57)])
laid = []
for i, p in enumerate(LAID):
    m = tube_(20)
    m.transform(Matrix.Translation(p) @ Matrix.Rotation(rad(70 * i + 30), 4, "Y") @ Matrix.Rotation(math.pi * i, 4, "Z"))
    laid.append(m)
part("pipes", "concrete_grey", laid)
shaft = lambda z: turned([(z, 0.512), (z, 0.560), (z + 0.022, 0.565), (z + 0.022, 0.592), (z + 0.030, 0.600), (z + 0.490, 0.600), (z + 0.498, 0.592), (z + 0.498, 0.570), (z + 0.520, 0.560), (z + 0.520, 0.512)], 20, "z", (0, 0.42, 0))  # noqa: E731
part("rings", "concrete_grey", outwards(shaft(FLOOR + 0.080)), outwards(shaft(FLOOR + 0.602)))
part("rungs", "metal_rusty", [tube([(0.16 * j, 0.42 + 0.495 + 0.020, z) if i in (0, 3) else (0.16 * j, 0.42 + 0.36, z) for i, j in enumerate((-1, -1, 1, 1))], 0.011, 5, 0.03) for z in (FLOOR + 0.34, FLOOR + 0.86)], detail=0.6)

# --- The rest of the lorry
rear()
wheels(fine=False)
save()
