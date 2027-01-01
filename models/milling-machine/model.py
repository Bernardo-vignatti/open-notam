# texture: 4096
# Cold milling machine of the 2 m class: four crawler tracks on lifting columns, the drum in its housing between them, platform under a roof, engine behind, and the long conveyor that loads a lorry ahead. Metres, Z up, the conveyor leads to -Y.
# in the air: lumps, drop*
# joined: lumps *, drop* *, hoist_gland_* *, hoist_pins lugs, hoist_pins hoist_*, mast_arms hoist_*, lugs hoist_rod_*, yoke_pins beam, yoke_pins yokes, yokes yokes, chassis tanks, chassis hood, chassis columns, chassis chassis, chassis housing, cleaner hood, columns tanks, legs tanks, legs columns, grip desks, ends ends, feed_ends feed_ends, ends frame, feed_ends feed_frame, lugs frame, hub_nuts hubs, hub_nuts rolls, hubs rolls, hubs beam, rolls beam, lamp_boxes tanks, mast_arms lugs, mast_arms rams, rails platform, posts roof, rams skids, stop_knobs stop_plates, drive ends, slew chassis, slew slew, feed_frame housing, feed_belt housing, feed_load housing, feed_ends housing
from kit import *
from moves import grown, moving, slid

AXLES, TX = (-2.25, 2.60), 0.98                 # the tracks
C0, C1 = Vector((0, -3.55, 1.22)), Vector((0, -9.70, 4.25))  # the discharge conveyor: its foot and its head
LONG, LEAN = (C1 - C0).length, math.degrees(math.atan2(C1.z - C0.z, C0.y - C1.y))
P0, P1 = Vector((0, -0.95, 0.42)), Vector((0, -3.55, 1.80))  # the one that feeds it, out of the drum housing
FLOOR = 1.55
TILTED = Matrix.Translation(C0) @ Matrix.Rotation(rad(-LEAN), 4, "X")
FEED, FEED_LEAN = (P1 - P0).length, math.degrees(math.atan2(P1.z - P0.z, P0.y - P1.y))
FEEDING = Matrix.Translation(P0) @ Matrix.Rotation(rad(-FEED_LEAN), 4, "X")


def up_there(m, where=TILTED):
    """From flat, its foot at 0 and its head to -Y, to where the conveyor is."""
    for one in each([m]):
        one.transform(where)
    return m


def spot(x, v, w, where=TILTED):
    return tuple(where @ Vector((x, v, w)))


def hood_how(x, y, z):
    a = np.abs(x) / 0.80
    k = table(z, (0.98, 0.985), (1.40, 1.0), (1.95, 0.99), (2.35, 0.93)) * (1 - 0.03 * smooth(y, 2.9, 3.6))
    return x * k, y - 0.07 * a ** 2.4 * smooth(y, 3.0, 3.58), z - 0.045 * a ** 2.2 * smooth(z, 1.9, 2.33)


hood_side = [(1.10, 0.98, 0.05), (1.10, 2.36, 0.08), (2.70, 2.34, 0.4), (3.40, 2.14, 0.25), (3.60, 1.92, 0.12), (3.60, 0.98, 0.08)]
tank_side = [(-3.20, 0.96, 0.06), (-3.20, 1.60, 0.12), (-2.92, 1.95, 0.25), (-0.90, 1.95, 0.05), (-0.90, 0.96, 0.05)]


def loop(v0, v1, w, r, segs=10):
    """A belt round two pulleys, seen from the side."""
    return [(v0 + r * sin(t), w + r * cos(t)) for t in np.linspace(0, 180, segs)] + [(v1 - r * sin(t), w - r * cos(t)) for t in np.linspace(0, 180, segs)]


# --- In 20 seconds the long conveyor swings a little to both sides, to fill the lorry evenly. What is on it goes up all the time, and falls from its head
EVERY, SWING, TURNS_AT = 20, 2.6, Vector((0, -3.43, 0))
BEAT, STEP, DROPS = 0.8, 0.9, 5                 # seconds for each lump to take the place of the next, metres between them, and how many are in the air or on their way
MOUTH, HEAD_AT = Vector((0.62, -3.40, 3.08)), TILTED @ Vector((0, -2.50, 0.20))
OUT = TILTED @ Vector((0, -LONG - 0.06, 0.10))  # where it leaves the belt


def aimed(p, q, q_):
    """What turns the line from p to q towards q_, and how much longer that is."""
    return Matrix.Translation(p) @ (q - p).rotation_difference(q_ - p).to_matrix().to_4x4() @ Matrix.Translation(-p), (q_ - p).length - (q - p).length


def drop(t, k):
    """A lump leaves the belt with the speed of that, and is in the lorry a moment later."""
    s = (t / BEAT + k / DROPS) % 1 * BEAT
    along = TILTED.to_3x3() @ Vector((0, -1, 0)) * (STEP / BEAT)
    if s > 0.78:
        return grown(OUT, 0.02) @ slid(z=-0.4)
    return Matrix.Translation(along * s + Vector((0, 0, -4.9 * s * s))) @ grown(OUT, min(1, 0.5 + 2.5 * s))


def pose(t):
    turned_ = Matrix.Translation(TURNS_AT) @ Matrix.Rotation(rad(SWING * math.sin(2 * math.pi * t / EVERY)), 4, "Z") @ Matrix.Translation(-TURNS_AT)
    here = dict(conveyor=turned_, lumps=turned_ @ Matrix.Translation(TILTED.to_3x3() @ Vector((0, -STEP * ((t / BEAT) % 1), 0))))
    for name, k in (("l", 1), ("r", -1)):
        p, q = Vector((MOUTH.x * k, *MOUTH.yz)), Vector((MOUTH.x * k, *HEAD_AT.yz))
        here[f"hoist_{name}"], more = aimed(p, q, turned_ @ q)
        here[f"hoist_rod_{name}"] = here[f"hoist_{name}"] @ Matrix.Translation((q - p).normalized() * more)
    return here | {f"drop{k}": turned_ @ drop(t, k) for k in range(DROPS)}


joints = dict(conveyor=(None, tuple(TURNS_AT)), lumps=("conveyor", tuple(C0))) | {f"hoist_{n}": (None, (MOUTH.x * k, *MOUTH.yz)) for n, k in (("l", 1), ("r", -1))} | {f"hoist_rod_{n}": (f"hoist_{n}", (MOUTH.x * k, *HEAD_AT.yz)) for n, k in (("l", 1), ("r", -1))} | {f"drop{k}": ("conveyor", tuple(OUT)) for k in range(DROPS)}
if not LOD:
    moving(EVERY, joints, pose)

if LOD:
    near = LOD == 2
    if near:
        part("yellow", "paint_yellow", Bend(hood_how, x=(-0.4, 0.4))(prism([(1.10, 0.98), (1.10, 2.35), (2.75, 2.33), (3.42, 2.10), (3.60, 1.86), (3.60, 0.98)], "x", -0.80, 0.80)), [prism([(-3.20, 0.84), (-3.20, 1.64), (-2.95, 1.94), (-0.90, 1.95), (-0.90, 0.84)], "x", *sorted((0.56 * k, 1.22 * k))) for k in SIDES], [cyl(0.165, 1.26, "z", (TX * k, y, 1.50), 10) for k in SIDES for y in AXLES],
             box(2.40, 0.10, 0.90, (0, -0.76, 1.98)), [box(0.05, 1.30, 0.60, (1.20 * k, -0.12, 1.86)) for k in SIDES], Bend(lambda x, y, z: (x, y, z - 0.04 * (np.abs(x) / 1.1) ** 2), x=(-0.5, 0.5))(box(2.26, 2.26, 0.10, (0, 0.10, 3.69))))
        part("dark", "paint_dark", box(2.33, 1.64, 1.20, (0, -0.04, 0.70)), box(1.64, 2.80, 0.30, (0, 2.15, 0.87)), box(2.44, 2.35, 0.10, (0, 0.45, 1.50)), box(1.12, 2.30, 0.10, (0, -2.05, 1.90)), [box(0.60, 0.34, 0.22, (0.85 * k, -0.52, 2.42)) for k in SIDES])
        part("posts", "metal_black", [tube([(1.03 * k, y, FLOOR), (1.00 * k, y, 3.66)], 0.035, 5) for k in SIDES for y in (-0.64, 0.96)], [tube([(0.58 * k, -2.75, 1.95), (0.16 * k, -3.40, 3.10), (0.58 * k, -1.60, 1.95)], 0.045, 5) for k in SIDES])
        belt = [(-0.55 - 0.305 * sin(t), 0.305 - 0.305 * cos(t)) for t in np.linspace(0, 180, 6)] + [(0.55 + 0.305 * sin(t), 0.305 + 0.305 * cos(t)) for t in np.linspace(0, 180, 6)]
        part("tracks", "rubber_tyre", [move(prism(belt, "x", TX * k - 0.15, TX * k + 0.15), 0, y, 0) for k in SIDES for y in AXLES])
        part("legs", "chrome_rod", [cyl(0.125, 0.30, "z", (TX * k, y, 0.74), 8) for k in SIDES for y in AXLES], [tube([(0.24 * k, -3.40, 3.06), spot(0.24 * k, -2.5, 0.25)], 0.05, 6) for k in SIDES])
        part("conveyor", "paint_grey", up_there([prism([(-0.54, -0.20), (0.54, -0.20), (0.54, 0.17), (0.38, 0.38), (0, 0.46), (-0.38, 0.38), (-0.54, 0.17)], "y", -LONG, -1.2), box(1.08, 1.45, 0.60, (0, -0.52, 0.10))]), moves="conveyor")
        part("feed", "paint_grey", up_there([box(0.96, FEED, 0.34, (0, -FEED / 2, 0))], FEEDING))
        part("seats", "fabric_seat", [box(0.48, 0.50, 0.80, (0.66 * k, 0.72, 2.24)) for k in SIDES])
        part("stack", "metal_rusty", cyl(0.06, 0.60, "z", (0.44, 1.62, 2.60), 7))
        part("beacon", "lamp_beacon", cyl(0.06, 0.16, "z", (0, 0.70, 3.83), 8))
        part("tails", "lamp_tail", [box(0.14, 0.04, 0.10, (0.60 * k, 3.60, 1.05)) for k in SIDES])
    else:
        part("body", "paint_yellow", prism([(-3.2, 0.5), (-3.2, 1.8), (-0.9, 2.4), (2.8, 2.35), (3.6, 1.8), (3.6, 0.5)], "x", -1.1, 1.1), box(2.26, 2.26, 0.12, (0, 0.10, 3.69)))
        part("conveyor", "paint_grey", up_there(box(1.06, LONG, 0.60, (0, -LONG / 2, 0.10))), moves="conveyor")
        part("tracks", "rubber_tyre", [box(2.26, 1.7, 0.61, (0, y, 0.305)) for y in AXLES])
    save()

random.seed(6)
# --- Tracks, and the columns that lift the machine off them
crawler([(TX * k, y) for k in SIDES for y in AXLES], -0.55, 0.55, 0.305, 0.225, 0.30, 26, rollers=3)
legs = [(TX * k, y) for k in SIDES for y in AXLES]
part("yokes", "paint_dark", [bevel(box(0.40, 0.36, 0.075, (x, y, 0.668)), (lambda *_: True, 0.012), segs=1) for x, y in legs], [bevel(move(prism(hull((0, 0.62), (0, 0.305), 0.15, 0.085), "x", x + 0.185 * j - 0.013, x + 0.185 * j + 0.013), 0, y, 0), (lambda *_: True, 0.005), segs=1) for x, y in legs for j in SIDES])
part("yoke_pins", "metal_worn", [pin(x - 0.204, x + 0.204, (y, 0.305), 0.034) for x, y in legs])
part("legs", "chrome_rod", [cyl(0.120, 0.30, "z", (x, y, 0.80), 30) for x, y in legs])
part("columns", "paint_yellow", [turned([(0.84, 0), (0.84, 0.190), (0.895, 0.190), (0.91, 0.165), (2.10, 0.165), (2.13, 0.150), (2.13, 0)], 34, "z", (x, y, 0)) for x, y in legs], detail=1.2)
part("caps", "paint_dark", [turned([(2.12, 0), (2.12, 0.115), (2.17, 0.105), (2.18, 0.09), (2.18, 0)], 24, "z", (x, y, 0)) for x, y in legs], [cyl(0.018, 0.06, "z", (x + 0.05, y + 0.03, 2.20), 8) for x, y in legs])
part("leg_bolts", "metal_zinc", [cyl(0.012, 0.016, "z", (x + 0.1775 * cos(a), y + 0.1775 * sin(a), 0.835), 6) for x, y in legs for a in range(0, 360, 45)], detail=0.6)

# --- Chassis, drum housing with its side plates, scraper behind
part("chassis", "paint_dark", bevel(box(1.54, 2.50, 0.30, (0, 2.30, 0.875)), (lambda *_: True, 0.02), segs=2), [box(0.06, 0.44, 0.26, (0.735 * k, 0.90, 0.875), 0.01) for k in SIDES], [bevel(box(0.24, 2.40, 0.16, (0.69 * k, -2.02, 0.91)), (lambda *_: True, 0.012), segs=1) for k in SIDES], box(1.30, 0.16, 0.20, (0, -3.12, 0.90), 0.015), bevel(box(0.62, 0.28, 0.32, (0, -3.28, 0.90)), (lambda *_: True, 0.02), segs=2), [box(0.34, 0.26, 0.22, (0.78 * k, 2.60, 1.10), 0.02) for k in SIDES], [box(0.30, 0.20, 0.10, (0.84 * k, 2.60, 1.86), 0.015) for k in SIDES], detail=0.9)
housing = bevel(box(2.33, 1.64, 1.16, (0, -0.04, 0.70)), (lambda p, d: abs(d.x) > 0.9, 0.10), segs=3)
part("housing", "paint_dark", housing, box(2.10, 1.50, 0.22, (0, -0.02, 1.37)), detail=1.2)
plate = fillet([(-0.98, 0.20, 0.10), (-0.86, 0.022, 0.06), (0.94, 0.022, 0.06), (1.04, 0.20, 0.10), (1.00, 0.60, 0.08), (0.70, 0.66, 0.05), (0.60, 0.74, 0.04), (0.40, 0.74, 0.04), (0.30, 0.66, 0.05), (-0.34, 0.66, 0.05), (-0.44, 0.74, 0.04), (-0.64, 0.74, 0.04), (-0.74, 0.66, 0.05), (-0.94, 0.60, 0.08)], segs=3)
part("skids", "paint_yellow", [bevel(prism(plate, "x", *sorted((1.176 * k, 1.204 * k))), (lambda *_: True, 0.006), segs=1) for k in SIDES], [box(0.016, 1.50, 0.05, (1.210 * k, 0.02, 0.50), 0.005) for k in SIDES], detail=1.4)
part("shoes", "metal_worn", [bevel(prism(fillet([(-0.90, 0.085, 0.02), (-0.80, 0.008, 0.05), (0.88, 0.008, 0.05), (0.98, 0.085, 0.02)], segs=3), "x", *sorted((1.168 * k, 1.222 * k))), (lambda *_: True, 0.005), segs=1) for k in SIDES])
painted, bright, dark = [], [], []
for k in SIDES:
    for y in (-0.54, 0.50):
        a, b, c, _ = ram((y, 1.20), (y, 0.68), 1.198 * k, 0.034, 0.020, 0.14)
        painted, bright, dark = painted + a, bright + b, dark + c
    a, b, c, _ = ram((0.900, 1.20), (0.900, 0.56), 0.55 * k, 0.040, 0.024, 0.20)
    painted, bright, dark = painted + a, bright + b, dark + c
part("skid_ears", "metal_black", [box(0.060, 0.12, 0.10, (1.190 * k, y, 1.235), 0.008) for k in SIDES for y in (-0.54, 0.50)], [box(0.10, 0.16, 0.10, (0.55 * k, 0.86, 1.24), 0.008) for k in SIDES], [box(0.12, 0.09, 0.10, (0.55 * k, 0.865, 0.56), 0.008) for k in SIDES])
part("scraper", "metal_bucket", bevel(box(2.16, 0.030, 0.86, (0, 0.812, 0.49)), (lambda *_: True, 0.006), segs=1), [box(0.06, 0.05, 0.74, (x, 0.845, 0.50), 0.008) for x in (-0.95, -0.32, 0.32, 0.95)])
part("scraper_edge", "metal_teeth", box(2.14, 0.040, 0.10, (0, 0.816, 0.062), 0.006))
# How deep it cuts, for who walks beside it.
part("depth", "reflect_white", [box(0.004, 0.09, 0.40, (1.1665 * k, 0.02, 0.96)) for k in SIDES])
part("depth_marks", "paint_decal", [box(0.004, 0.05 if i % 5 else 0.085, 0.006, (1.169 * k, 0.02, 0.78 + 0.036 * i)) for k in SIDES for i in range(11)], detail=0.5)

# --- Water tanks in front, either side of the tunnel of the conveyor
tank = pillow(fillet(tank_side, segs=5), "x", 0.56, 1.22, 0.045, 4)
tank = cut(tank, [ring(rect(w, 0.70, (y, 1.40), 0.04), 0.007, "x", 1.20, 1.4) for y, w in ((-1.42, 0.86),)], box(0.05, 0.11, 0.08, (1.22, -1.08, 1.50), 0.010), box(0.06, 0.44, 0.30, (1.22, -2.86, 1.24), 0.04), ring(rect(0.40, 0.56, (0.89, -1.45), 0.03), 0.007, "z", 1.93, 2.1))
part("tanks", "paint_yellow", both(tank), detail=1.6)
part("tank_locks", "metal_black", both(box(0.016, 0.08, 0.028, (1.206, -1.08, 1.50), 0.005)), both(tube([(1.194, -2.98, 1.28), (1.194, -2.74, 1.28)], 0.011, 8)))
part("tank_caps", "plastic_black", both(turned([(0, 0), (0, 0.10), (0.03, 0.10), (0.045, 0.085), (0.045, 0)], 24, "z", (0.90, -2.72, 1.945))))
part("tunnel_top", "paint_dark", bevel(box(1.16, 1.62, 0.030, (0, -1.72, 1.925)), (lambda *_: True, 0.006), segs=1))
part("front_tape", "stripe_red_white", both(box(0.46, 0.004, 0.12, (0.89, -3.2015, 1.14))))

# --- The conveyor out of the housing


def belt_of(long, half, w=-0.04, r=0.105):
    o = loop(0, -long, w, r)
    return frame(o, offset(o, -0.012), "x", -half, half)


def lane_of(long, half, seed, w=0.062, high=0.15):
    """Milled asphalt on a belt."""
    return mound(lambda x, v: w + high * max(0.0, 1 - (abs(x) / half) ** 1.7) * (0.8 + 1.6 * noise.noise(Vector((3 * x, 1.1 * v, seed)))) + 0.30 * rough(x, v, seed) - 0.02, np.linspace(-half, half, 9), np.linspace(-long + 0.03, -0.05, int(long * 9)), w - 0.004)


side = lambda v0, v1, x, t=0.014: bevel(box(t, v0 - v1, 0.36, (x, (v0 + v1) / 2, -0.03)), (lambda *_: True, 0.004), segs=1)  # noqa: E731
part("feed_frame", "paint_dark", up_there([side(0.05, -FEED + 0.06, 0.470 * k) for k in SIDES] + [box(0.03, FEED - 0.1, 0.02, (0.485 * k, -FEED / 2, w)) for k in SIDES for w in (-0.20, 0.14)] + [box(0.94, 0.05, 0.03, (0, v, -0.195)) for v in (-0.5, -1.4, -2.3)], FEEDING), detail=0.7)
part("feed_belt", "rubber_seal", up_there(belt_of(FEED, 0.40), FEEDING), detail=0.7)
part("feed_ends", "metal_track", up_there([cyl(0.092, 0.90, "x", (0, v, -0.04), 20) for v in (0, -FEED)] + [cyl(0.03, 0.97, "x", (0, v, -0.04), 12) for v in (0, -FEED)], FEEDING), detail=0.6)
part("feed_load", "earth_asphalt", up_there(lane_of(FEED, 0.34, 3), FEEDING), sharp=70)

# --- The long conveyor: slewing seat, frame, belt, covers, head
part("slew", "metal_black", cyl(0.065, 0.46, "z", (0, -3.43, 0.90), 24, 0.01), bevel(prism([(-3.43, 0.79), (-3.43, 0.90), spot(0, 0.02, -0.207)[1:], spot(0, -0.66, -0.207)[1:], spot(0, -0.66, -0.27)[1:], (-3.72, 0.79)], "x", -0.34, 0.34), (lambda *_: True, 0.008), segs=1), moves="conveyor")
carried_by("conveyor")
holes = [box(0.2, 0.26, 0.13, (0.52, -1.55 - 0.42 * i, -0.02), 0.05, 2) for i in range(12)]
plate_ = cut(side(0.17, -LONG + 0.02, 0.520, 0.016), *holes)
part("frame", "paint_dark", up_there(both(plate_) + [box(0.05, LONG - 0.1, 0.014, (0.545 * k, -LONG / 2, w)) for k in SIDES for w in (-0.205, 0.145)] + [box(1.05, 0.05, 0.035, (0, v, -0.192)) for v in (-0.30, -1.35, -2.50, -3.60, -4.70, -5.80)]), detail=1.1)
part("belt", "rubber_seal", up_there(belt_of(LONG, 0.42)), detail=0.8)
part("cleats", "rubber_seal", up_there([move(rot(box(0.40, 0.022, 0.016), z=28 * k), 0.185 * k, -0.30 - 0.30 * i, -0.153) for k in SIDES for i in range(22)]), detail=0.4)
part("ends", "metal_track", up_there([cyl(0.092, 0.94, "x", (0, v, -0.04), 22) for v in (0, -LONG)] + [cyl(0.032, 1.09, "x", (0, v, -0.04), 12) for v in (0, -LONG)]), detail=0.6)
part("drive", "paint_dark", up_there([cyl(0.10, 0.20, "x", (0.63, -LONG, -0.04), 22, 0.02), box(0.03, 0.26, 0.24, (0.545, -LONG + 0.02, -0.04), 0.008)]))
part("load", "earth_asphalt", up_there(lane_of(LONG, 0.36, 7, high=0.17)), sharp=70)
random.seed(31)
spots_ = [(random.uniform(-0.26, 0.26), random.uniform(0, STEP), random.uniform(0.016, 0.042)) for _ in range(9)]
part("lumps", "earth_asphalt", up_there([move(ball(r, segs=7), x, -v - STEP * i, 0.215 - 0.5 * abs(x) ** 1.6 - r * 0.2) for x, v, r in spots_ for i in range(int((LONG - 0.35) / STEP))]), sharp=20, moves="lumps", detail=0.6)
for k in range(DROPS):
    bunch = [move(ball(0.018 + 0.055 * random.random() ** 2, segs=7), random.uniform(-0.26, 0.26), random.uniform(-0.13, 0.13), random.uniform(-0.30, 0.22)) for _ in range(30)]
    part(f"drop{k}", "earth_asphalt", [move(m, *OUT) for m in bunch], sharp=20, moves=f"drop{k}", detail=0.5)
arch = [(0.55 * cos(a), 0.155 + 0.33 * sin(a)) for a in np.linspace(0, 180, 15)]
inside = [(0.535 * cos(a), 0.155 + 0.315 * sin(a)) for a in np.linspace(180, 0, 15)]
bits = np.linspace(-1.42, -LONG + 0.345, 6)
part("covers", "paint_grey", up_there([prism(arch + inside, "y", b + 0.012, a - 0.012) for a, b in zip(bits, bits[1:])]), detail=1.3, sharp=30)
rim = [(0.565 * cos(a), 0.155 + 0.345 * sin(a)) for a in np.linspace(0, 180, 15)] + [(0.542 * cos(a), 0.155 + 0.322 * sin(a)) for a in np.linspace(180, 0, 15)]
part("cover_ribs", "metal_galvanised", up_there([prism(rim, "y", v - 0.025, v + 0.025) for v in bits]), detail=0.8)
part("cover_grips", "metal_black", up_there([tube([(0.462 * k, (a + b) / 2 - 0.09, 0.33), (0.510 * k, (a + b) / 2 - 0.09, 0.36), (0.510 * k, (a + b) / 2 + 0.09, 0.36), (0.462 * k, (a + b) / 2 + 0.09, 0.33)], 0.009, 7, 0.02) for k in SIDES for a, b in zip(bits, bits[1:])]), detail=0.6)
part("mouth", "paint_dark", up_there([bevel(prism([(0.06, 0.10), (0.06, 0.46), (-0.95, 0.50), (-1.36, 0.30), (-1.36, 0.10)], "x", *sorted((0.530 * k, 0.544 * k))), (lambda *_: True, 0.004), segs=1) for k in SIDES]))
part("mouth_rubber", "rubber_seal", up_there(box(1.064, 0.012, 0.20, (0, -1.3625, 0.395))))
part("hood_end", "paint_dark", up_there([bevel(prism([(-LONG + 0.30, 0.13), (-LONG + 0.30, 0.44), (-LONG - 0.12, 0.40), (-LONG - 0.24, 0.20), (-LONG - 0.24, -0.16), (-LONG - 0.14, -0.16), (-LONG - 0.12, 0.13)], "x", *sorted((0.550 * k, 0.566 * k))), (lambda *_: True, 0.004), segs=1) for k in SIDES] + [prism([(-LONG + 0.30, 0.44), (-LONG + 0.30, 0.455), (-LONG - 0.13, 0.415), (-LONG - 0.255, 0.205), (-LONG - 0.255, -0.02), (-LONG - 0.24, -0.02), (-LONG - 0.24, 0.20), (-LONG - 0.12, 0.40)], "x", -0.566, 0.566)]), detail=1.1)
head = Vector(spot(0, -LONG - 0.246, -0.02))
part("flap", "rubber_seal", [box(0.20, 0.012, 0.42, (-0.44 + 0.22 * i, head.y + 0.002, head.z - 0.19)) for i in range(5)])
part("words", "paint_decal", moves="", *[[move(rot(letters("FR-01", 0.17), z=90 * k), 1.2215 * k, -1.42, 1.34) for k in SIDES]])
part("lorry_tape", "stripe_red_white", up_there([box(0.004, 0.60, 0.08, (0.5295 * k, -LONG + 0.72, -0.03)) for k in SIDES]))
# The mast that carries it stands on the tanks, and the rams that raise it turn with it.
carried_by(None)
part("mast", "paint_yellow", [tube([(0.64 * k, -2.60, 1.94), (0.26 * k, -3.40, 3.08)], 0.050, 14) for k in SIDES], [tube([(0.64 * k, -1.55, 1.94), (0.26 * k, -3.34, 3.04)], 0.036, 12) for k in SIDES], tube([(-0.36, -3.40, 3.08), (0.36, -3.40, 3.08)], 0.055, 16), [bevel(box(0.20, 0.24, 0.022, (0.64 * k, y, 1.955)), (lambda *_: True, 0.005), segs=1) for k in SIDES for y in (-2.60, -1.55)], detail=1.1)
top = Vector(spot(0, -2.50, 0.20))
for n, k in (("l", 1), ("r", -1)):
    a, b, c, _ = ram((-3.40, 3.08), (top.y, top.z), 0.62 * k, 0.058, 0.032, 0.95)
    part(f"hoist_{n}", "paint_dark", a, moves=f"hoist_{n}")
    part(f"hoist_gland_{n}", "metal_black", c, moves=f"hoist_{n}")
    part(f"hoist_rod_{n}", "chrome_rod", b, moves=f"hoist_rod_{n}")
part("mast_arms", "metal_worn", [cyl(0.040, 0.44, "x", (0.52 * k, -3.40, 3.08), 16) for k in SIDES])
part("hoist_pins", "metal_worn", [cyl(0.030, 0.136, "x", (0.634 * k, top.y, top.z), 14) for k in SIDES], moves="conveyor")
part("lugs", "metal_black", up_there([bevel(prism(hull((-2.50, 0.20), (-2.50, 0.08), 0.07, 0.10), "x", *sorted((0.530 * k, 0.556 * k))), (lambda *_: True, 0.004), segs=1) for k in SIDES]), moves="conveyor")
part("rams", "paint_dark", painted)
part("rods", "chrome_rod", bright)
part("glands", "metal_black", dark)
part("hoses", "rubber_seal", [hose((k * (x + 0.02), -3.19, 1.32), (k * x, -3.36, 1.25), (k * x, -3.70, 1.34), spot(k * (x - 0.01), -0.80, 0.10), n=6, r=0.015) for k in SIDES for x in (0.600, 0.640)], detail=0.5)
part("long_hoses", "rubber_seal", up_there([box(0.10, 0.10, 0.09, (0.593 * k, -0.84, 0.10), 0.01) for k in SIDES]), up_there([tube([(-0.575, -0.9, 0.10), (-0.575, -LONG + 0.25, 0.10)], 0.014, 7), tube([(0.575, -0.9, 0.10), (0.575, -LONG + 0.18, 0.10)], 0.018, 7)]), detail=0.5, moves="conveyor")
part("clips", "metal_zinc", up_there([box(0.030, 0.03, 0.05, (0.562 * k, -1.1 - 0.9 * i, 0.10), 0.004) for k in SIDES for i in range(7)]), detail=0.5, moves="conveyor")

# --- Engine hood behind
bend = Bend(hood_how, x=(-0.7, -0.5, -0.25, 0, 0.25, 0.5, 0.7), y=(2.0, 2.5, 2.9, 3.15, 3.35, 3.5), z=(1.2, 1.45, 1.7, 1.9, 2.05, 2.18, 2.28))
body = pillow(fillet(hood_side, segs=5), "x", -0.80, 0.80, 0.045, 4)
side_vent, tail_vent, lid = rect(0.86, 0.62, (1.68, 1.68), 0.04), rect(1.10, 0.62, (0, 1.50), 0.04), rect(0.90, 0.70, (0, 2.05), 0.05)
body = cut(body, [ring(rect(1.10, 1.04, (1.70, 1.62), 0.04), 0.007, "x", k * 0.78, k * 0.9) for k in SIDES], [ring(rect(0.60, 0.80, (3.14, 1.48), 0.04), 0.007, "x", k * 0.72, k * 0.9) for k in SIDES], [prism(side_vent, "x", k * 0.775, k * 0.9) for k in SIDES], prism(tail_vent, "y", 3.575, 3.8), prism(lid, "z", 2.315, 2.6), [box(0.05, 0.11, 0.08, (0.80 * k, 2.18, 1.24), 0.010) for k in SIDES])
part("hood", "paint_yellow", bend(body), detail=1.6)
part("vent_back", "plastic_black", bend([prism(offset(side_vent, 0.002), "x", k * 0.767, k * 0.778) for k in SIDES] + [prism(offset(tail_vent, 0.002), "y", 3.566, 3.578), prism(offset(lid, 0.002), "z", 2.305, 2.318)]), detail=0.4)
part("vents", "paint_dark", bend([common(move(rot(box(0.036, 1.0, 0.006), 0, 38 * k), k * 0.791, 1.68, 1.395 + 0.040 * i), prism(offset(side_vent, -0.002), "x", k * 0.6, k * 0.95)) for k in SIDES for i in range(15)] + [common(move(rot(box(1.2, 0.036, 0.006), -38), 0, 3.591, 1.215 + 0.040 * i), prism(offset(tail_vent, -0.002), "y", 3.3, 3.8)) for i in range(15)] + [common(move(rot(box(1.0, 0.036, 0.006), 38), 0, 1.72 + 0.040 * i, 2.331), prism(offset(lid, -0.002), "z", 2.0, 2.6)) for i in range(17)]), detail=0.6)
part("locks", "metal_black", bend([box(0.016, 0.08, 0.028, (0.786 * k, 2.18, 1.24), 0.005) for k in SIDES]))
part("stack", "metal_rusty", tube([(0.58, 1.42, 2.28), (0.58, 1.42, 2.74), (0.58, 1.54, 2.90)], 0.060, 16, 0.08))
part("cleaner", "plastic_black", turned([(0, 0), (0, 0.065), (0.12, 0.065), (0.13, 0.13), (0.28, 0.14), (0.33, 0.11), (0.34, 0.0)], 24, "z", (-0.56, 1.42, 2.27)))
part("tail", "paint_dark", bevel(box(1.90, 0.12, 0.26, (0, 3.60, 0.87)), (lambda *_: True, 0.02), segs=2), [cyl(0.035, 0.07, "y", (0.30 * k, 3.68, 0.84), 14) for k in SIDES], detail=0.9)
part("tail_tape", "stripe_red_white", [box(0.52, 0.004, 0.12, (0.66 * k, 3.6615, 0.91)) for k in SIDES])
part("tail_boxes", "plastic_black", [box(0.30, 0.06, 0.12, (0.64 * k, 3.60, 1.055), 0.012) for k in SIDES])
part("tails", "lamp_tail", [box(0.13, 0.012, 0.08, (0.71 * k, 3.632, 1.055), 0.004) for k in SIDES])
part("turn_r", "lamp_amber", [box(0.10, 0.012, 0.08, (0.57 * k, 3.632, 1.055), 0.004) for k in SIDES])
part("tail_words", "paint_decal", move(rot(letters("FR-01", 0.13), z=180), 0, 3.6025, 1.085))

# --- Platform: floor, wall in front, sides, rails, steps
floor_ = fillet([(-1.22, -0.80, 0.04), (1.22, -0.80, 0.04), (1.22, 1.66, 0.05), (0.83, 1.66), (0.83, 1.09), (-0.83, 1.09), (-0.83, 1.66), (-1.22, 1.66, 0.05)], segs=3)
part("platform", "paint_dark", bevel(prism(floor_, "z", FLOOR - 0.075, FLOOR), (lambda p, d: abs(d.z) < 0.2, 0.008), segs=1), [box(0.36, 0.05, 0.34, (1.01 * k, 1.60, 1.32)) for k in SIDES], [box(0.36, 0.05, 0.34, (1.01 * k, 1.12, 1.32)) for k in SIDES], [box(0.24, 0.10, 0.10, (0.90 * k, 1.36, 1.10), 0.01) for k in SIDES], [box(0.05, 0.10, 0.44, (0.80 * k, 1.36, 1.28)) for k in SIDES])
part("grip", "metal_galvanised", [box(2.32, 0.026, 0.008, (0, -0.68 + 0.075 * i, FLOOR + 0.002)) for i in range(24)], [box(0.34, 0.026, 0.008, (1.02 * k, 1.16 + 0.075 * i, FLOOR + 0.002)) for k in SIDES for i in range(7)], detail=0.7)
wall = pillow(fillet([(-1.20, FLOOR - 0.06, 0.03), (1.20, FLOOR - 0.06, 0.03), (1.20, 2.36, 0.12), (0.95, 2.48, 0.10), (-0.95, 2.48, 0.10), (-1.20, 2.36, 0.12)], segs=4), "y", -0.845, -0.775, 0.02, 2)
part("wall", "paint_yellow", wall, [pillow(fillet([(-0.77, FLOOR - 0.06, 0.03), (-0.77, 2.34, 0.06), (0.10, 2.30, 0.12), (0.46, 2.02, 0.12), (0.46, FLOOR - 0.06, 0.03)], segs=4), "x", *sorted((1.185 * k, 1.225 * k)), 0.012, 2) for k in SIDES], detail=1.5)
part("rails", "metal_black", [rail((1.205 * k, -0.20, 2.30), (1.205 * k, -0.20, 2.56), (1.205 * k, 0.40, 2.56), (1.205 * k, 0.56, 2.44), (1.205 * k, 0.56, FLOOR), r=0.018) for k in SIDES], [rail((0.86 * k, 1.63, FLOOR), (0.86 * k, 1.63, 2.50), (1.19 * k, 1.63, 2.50), (1.19 * k, 1.63, 0.62), r=0.018) for k in SIDES], [tube([(0.86 * k, 1.63, 2.05), (1.19 * k, 1.63, 2.05)], 0.014, 8) for k in SIDES])
part("steps", "metal_black", [box(0.035, 0.030, 1.06, (1.205 * k, y, 1.00)) for k in SIDES for y in (1.15, 1.55)], [box(0.13, 0.39, 0.026, (1.185 * k, 1.35, z), 0.005) for k in SIDES for z in (0.50, 0.77, 1.04, 1.31)])

# --- Two places to work from: desks, screens, levers, seats
desk = fillet([(-0.77, 2.12, 0.03), (-0.77, 2.50, 0.04), (-0.66, 2.54, 0.04), (-0.34, 2.38, 0.04), (-0.34, 2.28, 0.03), (-0.58, 2.12, 0.05)], segs=3)
part("desks", "plastic_dash", [pillow(desk, "x", *sorted((0.34 * k, 0.97 * k)), 0.018, 3) for k in SIDES], [box(0.20, 0.16, 0.66, (0.66 * k, -0.68, 1.86), 0.02) for k in SIDES], detail=0.9)
lean = math.degrees(math.atan2(0.16, 0.32))
on_desk = lambda x, t, up, m: move(rot(m, -lean), x, -0.50 + t * cos(lean), 2.460 - t * sin(lean) + up)  # noqa: E731
part("screens", "plastic_gloss", [on_desk(0.55 * k, 0.0, 0.006, box(0.26, 0.18, 0.014, r=0.004)) for k in SIDES], detail=1.2)
part("knobs", "plastic_black", [on_desk(0.72 * k + 0.050 * i * k, 0.06 - 0.055 * j, 0.010, cyl(0.014, 0.026, "z", segs=10, edge=0.004)) for k in SIDES for i in range(4) for j in range(3)], [on_desk(0.93 * k, 0.02, 0.05, cyl(0.010, 0.11, "z", segs=8)) for k in SIDES], [on_desk(0.93 * k, 0.02, 0.115, ball(0.026, segs=10)) for k in SIDES], detail=0.6)
part("stop_knobs", "plastic_red", [on_desk(0.385 * k, 0.06, 0.016, cyl(0.022, 0.036, "z", segs=14, edge=0.008)) for k in SIDES], [cyl(0.032, 0.05, "x", (1.235 * k, y, z), 16, 0.010) for k in SIDES for y, z in ((-2.86, 1.72),)])
part("stop_plates", "plastic_yellow", [box(0.016, 0.12, 0.12, (1.223 * k, -2.86, 1.72), 0.004) for k in SIDES])
part("seat", "fabric_seat", [m for k in SIDES for m in seat(0.66 * k, 0.62, 2.07)[0]], detail=0.6)
part("seat_base", "plastic_black", [m for k in SIDES for m in seat(0.66 * k, 0.62, 2.07)[1]], [turned([(0, 0), (0, 0.16), (0.03, 0.16), (0.06, 0.09), (0.28, 0.07), (0.28, 0)], 20, "z", (0.66 * k, 0.62, FLOOR)) for k in SIDES], detail=0.5)

# --- Roof
top_, lamp_boxes, lamp_lens = cab_roof(1.03, -0.78, 1.04, 3.72, 0.10, 0.74)
part("roof", "paint_yellow", top_, [bevel(box(0.07, 1.44, 0.030, (x, 0.12, 3.791 - 0.030 * (x / 1.03) ** 2)), (lambda p, d: p.z > 3.77, 0.012), segs=2) for x in (-0.70, -0.35, 0.35, 0.70)], detail=1.4, sharp=40)
part("posts", "metal_black", [tube([(1.03 * k, -0.68, FLOOR), (1.03 * k, -0.68, 3.10), (0.96 * k, -0.60, 3.665)], 0.032, 12, 0.2) for k in SIDES], [tube([(1.03 * k, 1.02, FLOOR), (1.03 * k, 1.02, 3.10), (0.96 * k, 0.92, 3.665)], 0.032, 12, 0.2) for k in SIDES], [box(1.92, 0.05, 0.035, (0, y, 3.643)) for y in (-0.60, 0.92)], [box(0.05, 1.56, 0.035, (0.96 * k, 0.16, 3.643)) for k in SIDES])
lamps = [work_lamp(1.00 * k, -3.22, 1.44, 1, 6) for k in SIDES] + [work_lamp(0.62 * k, 3.56, 2.12, -1, 8) for k in SIDES]
part("lamp_boxes", "plastic_black", lamp_boxes, [a for a, _ in lamps], [cyl(0.014, 0.10, "y", (1.00 * k, -3.17, 1.44), 8) for k in SIDES], [box(0.05, 0.14, 0.03, (0.62 * k, 3.46, 2.075)) for k in SIDES])
part("lamp_lens", "lamp_head", lamp_lens, [b for _, b in lamps])
eye, lit = beacon((0, 0.70, 3.791), 1.0)
part("beacon_foot", "plastic_black", eye)
part("beacon", "lamp_beacon", lit)
heads = [mirror_head(1.24 * k, -0.94, 2.86, 0.20, 0.34) for k in SIDES]
part("mirrors", "plastic_black", [a for a, _ in heads])
part("mirror_glass", "chrome_mirror", [b for _, b in heads])
part("mirror_arms", "metal_black", [tube([(1.03 * k, -0.70, 2.92), (1.14 * k, -0.98, 2.98), (1.24 * k, -0.98, 2.90)], 0.013, 8, 0.05) for k in SIDES])
save()
