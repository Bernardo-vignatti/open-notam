# texture: 4096
# Single-drum soil roller of the 12 t class: smooth drum in its frame, articulated joint, curved cab, sloping hood, tractor tyres. Metres, Z up, the drum leads to -Y.
# joined: roof cab, rods glands, frame cap, pins ram_lugs, frame frame, frame mounts, frame drum_plates, frame pins, pins joint, joint joint, joint frame, rods rams, rams pins, fenders hood, chassis chassis, chassis axle, axle axle, axle rim, axle hub, hub rim, hub nut, platform chassis, hood chassis, cab_floor cab, wheel dash, sticks sticks, scraper scraper, scraper frame, stack hood, steps steps, steps chassis, mounts drum_plates, wheel wheel, tail_weight chassis, rails platform, chassis joint
from kit import *
from moves import about, moving, slid, smoothly

D, DR, DW = -1.50, 0.765, 1.065     # the drum: axle, radius, half its width
A, R = 1.38, 0.80                   # rear axle, radius with the lugs
JOINT = (-0.42, 0.86)


def cab_how(x, y, z):
    a = np.abs(x) / 0.74
    k = table(z, (1.28, 0.97), (1.60, 1.0), (2.20, 0.99), (2.98, 0.90))
    return x * k, y + 0.09 * a ** 2.6 * smooth(y, 0.05, -0.55) - 0.06 * a ** 2.6 * smooth(y, 0.45, 0.95), z - 0.04 * a ** 2 * smooth(z, 2.7, 2.98)


def hood_how(x, y, z):
    a = np.abs(x) / 0.54
    k = table(z, (0.95, 0.985), (1.35, 1.0), (1.70, 0.985), (2.05, 0.90)) * (1 - 0.07 * smooth(y, 1.9, 2.75))
    return x * k, y - 0.10 * a ** 2.4 * smooth(y, 2.1, 2.72), z - 0.035 * a ** 2 * smooth(z, 1.5, 2.0)


cab_side = [(-0.44, 1.29, 0.05), (-0.545, 1.50, 0.12), (-0.555, 2.05, 0.6), (-0.42, 2.80, 0.16), (-0.16, 2.93, 0.25), (0.62, 2.965, 0.12), (0.86, 2.86, 0.10), (0.95, 2.10, 0.6), (0.93, 1.29, 0.05)]
hood_side = [(1.00, 0.98, 0.05), (1.00, 1.985, 0.07), (1.55, 1.975, 0.5), (2.35, 1.77, 0.35), (2.70, 1.45, 0.16), (2.74, 0.98, 0.08)]

carried_by("machine")
if LOD:
    near = LOD == 2
    if near:
        part("drum", "metal_worn", cyl(DR, 2 * DW, "x", (0, D, DR), 20), moves="drum")
        part("yellow", "paint_yellow", [box(0.10, 1.96, 0.20, (1.135 * k, D, 0.80)) for k in SIDES], [box(2.36, 0.22, 0.28, (0, y, 0.80)) for y in (D - 0.90, D + 0.92)], Bend(hood_how, x=(-0.3, 0.3))(prism([(1.0, 0.98), (1.0, 1.985), (1.55, 1.965), (2.35, 1.77), (2.68, 1.42), (2.72, 0.98)], "x", -0.54, 0.54)),
             [prism(circle(0.88, (A, R), 6, 15, 160) + circle(0.85, (A, R), 6, 15, 160)[::-1], "x", 0.52 * k, 1.15 * k) for k in SIDES], Bend(cab_how, x=(-0.4, 0.4))(prism([(-0.40, 2.80), (-0.16, 2.93), (0.62, 2.965), (0.86, 2.84)], "x", -0.74, 0.74)))
        part("dark", "paint_dark", Bend(cab_how, x=(-0.4, 0.4))(prism([(-0.44, 1.29), (-0.55, 1.62), (0.95, 1.62), (0.93, 1.29)], "x", -0.735, 0.735)), box(0.80, 2.9, 0.42, (0, 1.05, 0.93)), box(1.9, 1.5, 0.10, (0, 0.24, 1.22)), box(0.40, 0.55, 0.40, (0, -0.42, 0.86)))
        part("glass", "glass_dark", Bend(cab_how, x=(-0.4, 0.4), y=(-0.2,))(prism([(-0.55, 1.62), (-0.555, 2.05), (-0.42, 2.80), (0.86, 2.84), (0.95, 2.10), (0.95, 1.62)], "x", -0.73, 0.73)))
        part("tyres", "rubber_tyre", [cyl(R - 0.02, 0.58, "x", (0.85 * k, A, R), 18) for k in SIDES], moves="wheels")
        part("rims", "paint_dark", [cyl(0.36, 0.60, "x", (0.85 * k, A, R), 10) for k in SIDES], moves="wheels")
        part("stack", "metal_rusty", cyl(0.045, 0.40, "z", (0.30, 1.25, 2.12), 7))
        part("beacon", "lamp_beacon", cyl(0.06, 0.15, "z", (0, 0.55, 3.06), 8))
        part("tails", "lamp_tail", [box(0.12, 0.05, 0.09, (0.36 * k, 2.70, 1.20)) for k in SIDES])
    else:
        part("drum", "metal_worn", prism(circle(DR, (D, DR), 8), "x", -1.14, 1.14))
        part("body", "paint_yellow", prism([(-0.4, 0.8), (-0.4, 1.3), (1.0, 1.9), (2.0, 1.85), (2.7, 1.4), (2.7, 0.9)], "x", -0.55, 0.55))
        part("cab", "glass_dark", box(1.4, 1.42, 1.75, (0, 0.2, 2.12)))
        part("tyres", "rubber_tyre", prism(circle(R, (A, R), 6, 30, 390), "x", -1.14, 1.14))
    save()

# --- It rolls 3 m ahead and back, over and over, at the speed of a walk
AHEAD, EVERY = 3.0, 12.0
where = smoothly(EVERY, (0.0, 0), (0.6, 0.20), (1.5, 0.90), (3.5, 2.75), (4.2, AHEAD), (6.0, AHEAD), (6.6, AHEAD - 0.20), (7.5, AHEAD - 0.90), (9.5, 0.25), (10.2, 0))


def pose(t):
    ahead = float(where(t)[0])
    whole = slid(y=-ahead)
    # Rolling to -Y turns it that way round its axle.
    return {"machine": whole, "drum": whole @ about((0, D, DR), "X", math.degrees(ahead / DR)), "wheels": whole @ about((0, A, R), "X", math.degrees(ahead / R))}


moving(EVERY, {"machine": (None, (0, 0, 0)), "drum": ("machine", (0, D, DR)), "wheels": ("machine", (0, A, R))}, pose, spins=("drum", "wheels"))

# --- Drum: a rolled shell, its plates set in, rubber mounts, hub
carried_by("drum")
part("drum", "metal_worn", turned([(-DW, DR - 0.055), (-DW, DR - 0.006), (-DW + 0.006, DR), (DW - 0.006, DR), (DW, DR - 0.006), (DW, DR - 0.055)], 72, "x", (0, D, DR)), detail=1.4)
part("drum_plates", "metal_track", [turned([(0.88, 0), (0.88, DR - 0.050), (0.91, DR - 0.050), (0.91, 0.40), (0.94, 0.36), (0.94, 0)] if k > 0 else [(-0.88, 0), (-0.94, 0), (-0.94, 0.36), (-0.91, 0.40), (-0.91, DR - 0.050), (-0.88, DR - 0.050)], 40, "x", (0, D, DR)) for k in SIDES])
part("mounts", "rubber_seal", [cyl(0.055, 0.12, "x", (1.00 * k, D + 0.27 * cos(a), DR + 0.27 * sin(a)), 14, 0.01) for k in SIDES for a in range(0, 360, 45)])
part("mount_bolts", "metal_zinc", [cyl(0.018, 0.022, "x", (0.920 * k, D + 0.55 * cos(a), DR + 0.55 * sin(a)), 6) for k in SIDES for a in range(0, 360, 30)], detail=0.6)
# --- Its frame, with scrapers in front and behind
carried_by("machine")
rail_ = fillet([(D - 1.02, 0.68, 0.08), (D - 1.02, 0.94, 0.10), (D - 0.62, 0.98, 0.3), (D + 0.62, 0.98, 0.3), (D + 1.04, 0.96, 0.08), (D + 1.04, 0.64, 0.08), (D + 0.62, 0.60, 0.3), (D - 0.62, 0.60, 0.3)], segs=4)
part("frame", "paint_yellow", [bevel(prism(rail_, "x", 1.105 * k, 1.150 * k), (lambda p, d: abs(p.x) > 1.14, 0.010), segs=2) for k in SIDES], [cyl(0.40, 0.045, "x", (1.085 * k, D, DR), 36, 0.008) for k in SIDES], [bevel(box(2.26, 0.20, 0.27, (0, D - 0.915, 0.81)), (lambda p, d: abs(d.x) > 0.9, 0.05), segs=3)], [bevel(box(2.26, 0.26, 0.32, (0, D + 0.905, 0.80)), (lambda p, d: abs(d.x) > 0.9, 0.05), segs=3)], [box(0.16, 0.10, 0.10, (0.70 * k, D - 0.915, 0.985), 0.015) for k in SIDES], detail=1.4)
part("cap", "paint_dark", [turned([(1.105, 0), (1.105, 0.24), (1.175, 0.22), (1.185, 0.12), (1.20, 0.10), (1.20, 0)] if k > 0 else [(-1.105, 0), (-1.20, 0), (-1.20, 0.10), (-1.185, 0.12), (-1.175, 0.22), (-1.105, 0.24)], 32, "x", (0, D, DR)) for k in SIDES], [cyl(0.016, 0.02, "x", (1.185 * k, D + 0.185 * cos(a), DR + 0.185 * sin(a)), 6) for k in SIDES for a in range(0, 360, 45)])
part("scraper", "metal_black", [outwards(prism([(D + s * 0.785, 0.70), (D + s * 0.770, 0.70), (D + s * 0.772, 0.80), (D + s * 0.800, 0.86), (D + s * 0.815, 0.86)], "x", -1.02, 1.02)) for s in SIDES], [box(0.10, 0.06, 0.05, (x, D + s * 0.805, 0.85)) for s in SIDES for x in (-0.8, 0, 0.8)])
part("frame_tape", "reflect_white", [box(0.30, 0.004, 0.06, (0.80 * k, D - 1.0175, 0.81)) for k in SIDES])
part("words", "paint_decal", [move(letters("RC-07", 0.13), 0, D - 1.0165, 0.81)], [move(rot(letters("12 T", 0.12), z=90 * k), 1.151 * k, D + 0.72, 0.79) for k in SIDES])

# --- Joint and steering
J, JZ = JOINT
part("joint", "metal_black", [bevel(prism([(-0.26, D + 1.03), (0.26, D + 1.03), (0.14, J + 0.12), (-0.14, J + 0.12)], "z", JZ + z - 0.022, JZ + z + 0.022), (lambda p, d: True, 0.006), segs=1) for z in (-0.19, 0.19)], [bevel(prism([(-0.13, J - 0.13), (0.13, J - 0.13), (0.30, -0.12), (-0.30, -0.12)], "z", JZ + z - 0.022, JZ + z + 0.022), (lambda p, d: True, 0.006), segs=1) for z in (-0.145, 0.145)], box(0.60, 0.04, 0.42, (0, -0.125, JZ)))
part("pins", "metal_worn", cyl(0.055, 0.50, "z", (0, J, JZ), 20, 0.008), [cyl(0.030, 0.15, "z", p, 14) for k in SIDES for p in ((0.46 * k, D + 1.10, 0.85), (0.36 * k, 0.02, 0.85))])
painted, bright, dark = [], [], []
for k in SIDES:
    p, q = Vector((0.36 * k, 0.02, 0.85)), Vector((0.46 * k, D + 1.10, 0.85))
    way = (q - p).normalized()
    painted += [tube([p + way * 0.04, p + way * 0.30], 0.042, 16), cyl(0.050, 0.06, "z", p, 18), cyl(0.048, 0.06, "z", q, 18)]
    bright.append(tube([p + way * 0.28, q - way * 0.03], 0.022, 14))
    dark.append(tube([p + way * 0.285, p + way * 0.325], 0.048, 16))
part("rams", "paint_yellow", painted)
part("rods", "chrome_rod", bright)
part("glands", "metal_black", dark)
part("ram_lugs", "metal_black", [box(0.12, 0.16, 0.022, (0.46 * k, D + 1.10, 0.85 + 0.045 * z)) for k in SIDES for z in SIDES] + [box(0.12, 0.16, 0.022, (0.36 * k, 0.045, 0.85 + 0.045 * z)) for k in SIDES for z in SIDES])
part("hoses", "rubber_seal", [hose((x, -0.10, 1.092), (x, -0.34, 1.104), (x * 1.3, -0.50, 1.06), (x * 1.6, D + 0.94, 0.94), n=6, r=0.015) for x in (-0.16, -0.10, 0.10, 0.16)], detail=0.6)

# --- Rear frame, axle, tyres
part("chassis", "paint_dark", [bevel(prism(fillet([(-0.14, 0.66), (-0.14, 1.14), (2.62, 1.14), (2.62, 0.84, 0.10), (2.30, 0.70, 0.1), (0.4, 0.62, 0.2)], segs=3), "x", 0.40 * k - 0.025, 0.40 * k + 0.025), (lambda p, d: True, 0.006), segs=1) for k in SIDES], [box(0.78, 0.05, 0.36, (0, y, 0.92)) for y in (-0.10, 0.60, 2.50)], box(0.62, 1.10, 0.36, (0, 1.75, 0.86), 0.04), detail=0.7)
part("axle", "metal_black", cyl(0.13, 2.00, "x", (0, A, R), 20), ball(0.24, (0, A, R), 20), [cyl(0.20, 0.10, "x", (0.52 * k, A, R), 24, 0.01) for k in SIDES], detail=0.5)
at = standing(0.85, (A,), R)
carried_by("wheels")
part("tyre", "rubber_tyre", big_tyre(0.755, 0.285, 0.34, 44), at=at, sharp=40)
part("tread", "rubber_tyre", chevrons(0.755, 0.285, 17, 0.045, 0.062), at=at, detail=0.9)
part("rim", "paint_yellow", dished_rim(0.34, 0.285, 0.12, 34), at=at)
part("hub", "paint_dark", cyl(0.14, 0.09, "x", (0.185, 0, 0), 28, 0.02), at=at)
part("nut", "metal_zinc", ring_bolts(0.175, 0.170, 10, 0.017), at=at)
carried_by("machine")
part("tail_weight", "paint_dark", bevel(box(1.02, 0.16, 0.42, (0, 2.70, 0.80)), (lambda p, d: True, 0.03), segs=3), [cyl(0.03, 0.08, "y", (0.30 * k, 2.785, 0.72), 14) for k in SIDES])
part("tail_tape", "stripe_red_white", box(0.90, 0.004, 0.10, (0, 2.782, 0.90)))

# --- Hood, fenders, lamps behind
bend = Bend(hood_how, x=(-0.45, -0.3, -0.15, 0, 0.15, 0.3, 0.45), y=(1.4, 1.75, 2.05, 2.3, 2.5, 2.65), z=(1.2, 1.4, 1.6, 1.75, 1.9))
hood = pillow(fillet(hood_side, segs=5), "x", -0.54, 0.54, 0.045, 4)
side_vent, tail_vent = fillet([(1.34, 1.42, 0.03), (2.22, 1.42, 0.03), (2.05, 1.70, 0.05), (1.34, 1.80, 0.03)], segs=3), rect(0.70, 0.30, (0, 1.24), 0.03)
hood = cut(hood, [ring(fillet([(1.10, 1.06, 0.03), (2.52, 1.06, 0.03), (2.52, 1.42, 0.10), (2.24, 1.66, 0.12), (1.60, 1.86, 0.2), (1.10, 1.87, 0.03)], segs=3), 0.007, "x", k * 0.52, k * 0.6) for k in SIDES], [prism(side_vent, "x", k * 0.515, k * 0.6) for k in SIDES], prism(tail_vent, "y", 2.68, 2.9), [box(0.04, 0.11, 0.075, (0.535 * k, 1.22, 1.30), 0.010) for k in SIDES])
part("hood", "paint_yellow", bend(hood), detail=1.7)
part("vent_back", "plastic_black", bend([prism(offset(side_vent, 0.002), "x", k * 0.508, k * 0.518) for k in SIDES] + [prism(offset(tail_vent, 0.002), "y", 2.672, 2.684)]), detail=0.4)
part("vents", "paint_dark", bend([common(move(rot(box(0.036, 1.1, 0.006), 0, 38 * k), k * 0.531, 1.75, 1.445 + 0.033 * i), prism(offset(side_vent, -0.002), "x", k * 0.4, k * 0.7)) for k in SIDES for i in range(11)] + [common(move(rot(box(0.8, 0.036, 0.006), -38), 0, 2.712, 1.115 + 0.036 * i), prism(offset(tail_vent, -0.002), "y", 2.5, 2.9)) for i in range(8)]), detail=0.6)
part("locks", "metal_black", bend([box(0.016, 0.08, 0.028, (0.524 * k, 1.22, 1.30), 0.005) for k in SIDES]))
arc = lambda r, a, b, n=16: circle(r, (A, R), n, a, b)  # noqa: E731
part("fenders", "paint_yellow", [prism(arc(0.905, 8, 166) + arc(0.885, 8, 166)[::-1], "x", 0.515 * k, 1.150 * k) for k in SIDES], [prism(arc(0.915, 8, 166) + arc(0.850, 8, 166)[::-1], "x", 1.140 * k, 1.160 * k) for k in SIDES], detail=1.2)
part("tail_boxes", "plastic_black", [box(0.13, 0.10, 0.12, (0.86 * k, A + 0.925, R + 0.10), 0.012) for k in SIDES], [box(0.07, 0.07, 0.03, (0.86 * k, A + 0.905, R + 0.165)) for k in SIDES])
part("tails", "lamp_tail", [box(0.11, 0.012, 0.055, (0.86 * k, A + 0.977, R + 0.126), 0.004) for k in SIDES])
part("turn_r", "lamp_amber", [box(0.11, 0.012, 0.038, (0.86 * k, A + 0.977, R + 0.074), 0.004) for k in SIDES])
part("stack", "metal_rusty", tube([(0.30, 1.22, 1.93), (0.30, 1.22, 2.24), (0.30, 1.30, 2.36)], 0.045, 14, 0.07))
part("cleaner", "plastic_black", turned([(0, 0), (0, 0.05), (0.12, 0.05), (0.13, 0.10), (0.24, 0.11), (0.28, 0.08), (0.29, 0.0)], 22, "z", (-0.28, 1.25, 1.945)))

# --- Platform, steps, rails
part("platform", "paint_dark", bevel(prism(fillet([(-0.95, -0.50, 0.08), (0.95, -0.50, 0.08), (0.95, 0.56, 0.05), (0.52, 0.60), (0.50, 0.98), (-0.50, 0.98), (-0.52, 0.60), (-0.95, 0.56, 0.05)], segs=3), "z", 1.135, 1.205), (lambda p, d: abs(d.z) < 0.2, 0.008), segs=1), [box(0.06, 0.94, 0.16, (0.915 * k, 0.05, 1.10)) for k in SIDES], [cyl(0.07, 0.085, "z", (0.55 * k, y, 1.245), 16) for k in SIDES for y in (-0.30, 0.74)])
part("grip", "metal_galvanised", [box(0.16, 0.030, 0.008, (0.850 * k, -0.40 + 0.075 * i, 1.206)) for k in SIDES for i in range(13)], detail=0.7)
part("steps", "metal_black", [box(0.030, 0.035, 0.62, (0.93 * k, y, 0.78)) for k in SIDES for y in (-0.24, 0.20)], [box(0.13, 0.46, 0.028, (0.955 * k, -0.02, z), 0.005) for k in SIDES for z in (0.50, 0.80)])
part("rails", "metal_black", [rail((0.92 * k, -0.42, 1.20), (0.92 * k, -0.42, 2.02), (0.92 * k, -0.24, 2.10)) for k in SIDES], [rail((0.92 * k, 0.40, 1.20), (0.92 * k, 0.40, 2.05), (0.92 * k, 0.55, 2.10), (0.92 * k, 0.58, 1.20)) for k in SIDES])

# --- Cab
cab_bend = Bend(cab_how, x=(-0.66, -0.5, -0.25, 0, 0.25, 0.5, 0.66), y=(-0.5, -0.35, -0.2, 0.1, 0.5, 0.7, 0.85), z=(1.45, 1.75, 2.05, 2.35, 2.6, 2.8, 2.9))
outline = fillet(cab_side, segs=5)
at_ = lambda x, s, h: cab_bend.point(x, float(np.interp(1.60 + s, (1.45, 2.05, 2.45, 2.80), (-0.545, -0.553, -0.500, -0.42))) - h, 1.60 + s)  # noqa: E731
front = fillet([(-0.655, 1.50, 0.06), (0.655, 1.50, 0.06), (0.655, 2.78, 0.10), (-0.655, 2.78, 0.10)], segs=4)
door = fillet([(-0.36, 1.335, 0.04), (0.52, 1.335, 0.04), (0.52, 2.86, 0.05), (-0.20, 2.85, 0.08), (-0.40, 2.05, 0.5)], segs=4)
door_glass = fillet([(-0.34, 1.62, 0.05), (0.46, 1.62, 0.05), (0.46, 2.79, 0.06), (-0.20, 2.78, 0.10), (-0.365, 2.08, 0.5)], segs=4)
rear_side = fillet([(0.59, 1.62, 0.05), (0.875, 1.62, 0.05), (0.885, 2.10, 0.5), (0.81, 2.77, 0.06), (0.59, 2.79, 0.05)], segs=4)
cabin("paint_dark", outline, -0.74, 0.74, cab_bend, front=(front,), back=(fillet([(-0.60, 2.02, 0.06), (0.60, 2.02, 0.06), (0.60, 2.76, 0.08), (-0.60, 2.76, 0.08)], segs=4),), left=(door_glass, rear_side), right=(door_glass, rear_side), doors=[(k, door) for k in SIDES],
      cuts=[box(0.05, 0.12, 0.08, (0.74 * k, 0.40, 1.50), 0.012) for k in SIDES], wipe=[(*at_(0.10, -0.02, 0), 0.90)], detail=1.6)
top, lamp_boxes, lamp_lens = cab_roof(0.655, -0.36, 0.84, 2.965)
part("roof", "paint_yellow", top, detail=1.3, sharp=40)
part("handles", "plastic_black", cab_bend([box(0.018, 0.10, 0.028, (0.727 * k, 0.40, 1.50), 0.005) for k in SIDES]))
part("wiper", "plastic_black", wiper(at_, 0.10, 0.02, 0.40, (0.05, 0.10), (-0.02, 0.78)))
part("cab_floor", "plastic_dash", cab_bend(box(1.36, 1.28, 0.03, (0, 0.22, 1.352)), fine=False), detail=0.5)
soft, stand = seat(0, 0.36, 1.78)
part("seat", "fabric_seat", soft, detail=0.6)
part("seat_base", "plastic_black", stand, box(0.34, 0.34, 0.26, (0, 0.36, 1.49)), [bevel(box(0.12, 0.44, 0.16, (0.34 * k, 0.28, 1.78)), (lambda p, d: True, 0.025), segs=2) for k in SIDES], [box(0.09, 0.09, 0.36, (0.34 * k, 0.34, 1.53)) for k in SIDES], detail=0.5)
part("dash", "plastic_dash", bevel(box(0.44, 0.20, 0.30, (0, -0.30, 1.92)), (lambda p, d: True, 0.04), segs=2), tube([(0, -0.30, 1.80), (0, -0.33, 1.36)], 0.06, 12), detail=0.6)
part("wheel", "plastic_black", [move(rot(m, 32), 0, -0.16, 2.12) for m in (torus(0.190, 0.015, segs=26, sides=7), cyl(0.055, 0.045, "z", (0, 0, -0.005), 16, 0.012), box(0.35, 0.036, 0.016, r=0.006), box(0.036, 0.18, 0.016, (0, -0.09, 0), 0.006))], tube([(0, -0.27, 1.98), (0, -0.17, 2.11)], 0.026), detail=0.5)
part("sticks", "plastic_black", tube([(-0.34, 0.12, 1.84), (-0.34, 0.10, 1.98)], 0.012, 8), move(rot(bevel(box(0.042, 0.050, 0.10), (lambda p, d: True, 0.016), segs=2), -8), -0.34, 0.095, 2.02), detail=0.5)
eye, lit = beacon((0, 0.50, 3.036), 0.95)
part("beacon_foot", "plastic_black", eye)
part("beacon", "lamp_beacon", lit)
part("lamp_boxes", "plastic_black", lamp_boxes)
part("lamp_lens", "lamp_head", lamp_lens)
heads = [mirror_head(0.98 * k, -0.48, 2.40, 0.20, 0.32) for k in SIDES]
part("mirrors", "plastic_black", [a for a, _ in heads])
part("mirror_glass", "chrome_mirror", [b for _, b in heads])
part("mirror_arms", "metal_black", [tube([cab_bend.point(0.725 * k, -0.42, 2.55), (0.90 * k, -0.52, 2.62), (0.98 * k, -0.52, 2.54)], 0.013, 8, 0.05) for k in SIDES])
save()
