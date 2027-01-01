# texture: 4096
# Asphalt paver of the 20 t class, laying a strip 4.2 m wide: crawler tracks, open hopper full of mix, push rollers, hood, open platform with two seats under a roof, auger, screed with its extensions out. Metres, Z up, the hopper leads to -Y.
# joined: lumps floor, lumps chassis, mix chassis, wings mix, heap_lumps auger_drive, pins arms, pins rams, pins ram_ears, auger heap, heap_lumps auger, heap_lumps auger_shaft, auger_drive auger_drive, auger_shaft auger_drive, auger_shaft heap, rolls beam, hub_nuts hubs, hub_nuts rolls, hubs rolls, hubs beam, chassis beam, grip desk, grip seat_base, slats mix, floor mix, slats slats, bottle bottle_top, posts roof, push_pins push, push_pins bumper, stack stack, lumps lumps, heap_lumps heap_lumps
from kit import *
from moves import about, moving, slid, smoothly

WIDE = 2.075        # half of what it lays
AX, AZ = 1.95, 0.42  # the auger


def hood_how(x, y, z):
    a = np.abs(x) / 1.05
    k = table(z, (0.72, 0.985), (1.20, 1.0), (1.55, 0.990), (1.82, 0.955))
    return x * k, y, z - 0.05 * a ** 2.2 * smooth(z, 1.45, 1.80)


hood_side = [(-1.00, 0.74, 0.05), (-1.00, 1.82, 0.13), (0.58, 1.82, 0.08), (0.58, 0.74, 0.05)]
wing_in = [(0.74, 0.705), (1.16, 0.80, 0.25), (1.43, 0.94, 0.12), (1.60, 1.43)]                       # the hopper, across: floor and wall
wing_out = [(1.632, 1.43), (1.462, 0.918, 0.14), (1.175, 0.768, 0.25), (0.74, 0.672)]
arm_line = curve([(-0.86, 0.56), (-0.10, 0.585), (0.90, 0.63), (1.42, 0.86), (1.80, 1.02), (2.18, 0.95), (2.44, 0.66)], 4)
arm_width = [float(table(t, (0, 0.17), (0.3, 0.22), (0.6, 0.24), (1, 0.19))) for t in np.linspace(0, 1, len(arm_line))]


def load(x, y):
    """The mix in the hopper: heaped at the back and against the wings, drawn down where the conveyor takes it."""
    back = smooth(np.float64(y), -2.86, -1.45)
    side = abs(x) / 1.6
    return 0.80 + 0.66 * back * (1 - 0.34 * side ** 2.2) + 0.26 * (1 - back) * side ** 2 - 0.15 * (1 - smooth(np.float64(abs(x)), 0.15, 0.75)) * (1 - back) + 0.6 * rough(x, y, 5) - 0.03 - 0.5 * smooth(np.float64(y), -2.62, -2.90)


def spread(x, y):
    """And what the auger spreads in front of the screed."""
    wall = 2.27 if abs(x) < 1.28 else 2.655
    return 0.335 * smooth(np.float64(y), 1.66, 2.02) * (1 - 0.35 * smooth(np.float64(y), wall - 0.35, wall)) * (1 - 0.22 * (abs(x) / WIDE) ** 3) + 0.45 * rough(x, y, 9) - 0.02


# --- In 24 seconds: the auger turns and stops as it fills up, and the mix in the hopper goes down as the conveyor takes it, until there is more
EVERY = 24
low = smoothly(EVERY, (0, 0), (10, -0.075), (14, -0.085), (20, 0))
stirred = smoothly(EVERY, (0, 0), (5, 0.012), (9, -0.004), (15, 0.014), (20, 0.002))


def pose(t):
    return dict(auger=about((0, AX, AZ), "X", -float(np.interp(t, (0, 9, 11.5, 24), (0, 1260, 1260, 2880)))), mix=slid(z=low(t)[0]), heap=slid(z=stirred(t)[0]))


if not LOD:
    moving(EVERY, dict(auger=(None, (0, AX, AZ)), mix=(None, (0, -1.95, 0.69)), heap=(None, (0, 2, 0))), pose, spins=["auger"])

if LOD:
    near = LOD == 2
    if near:
        bend = Bend(hood_how, x=(-0.5, 0.5))
        part("yellow", "paint_yellow", bend(prism([(-1.00, 0.74), (-1.00, 1.76), (-0.92, 1.82), (0.58, 1.82), (0.58, 0.74)], "x", -1.05, 1.05)), [prism(strip(arm_line[::4], arm_width[::4]), "x", 1.32 * k - 0.045, 1.32 * k + 0.045) for k in SIDES], [prism([(k * x, z) for x, z in [p[:2] for p in wing_in] + [p[:2] for p in wing_out]], "y", -2.92, -1.03) for k in SIDES],
             box(2.54, 0.36, 0.46, (0, 2.46, 0.27)), [box(1.20, 0.32, 0.42, (1.47 * k, 2.82, 0.25)) for k in SIDES], Bend(lambda x, y, z: (x, y, z - 0.04 * (np.abs(x) / 1.15) ** 2), x=(-0.5, 0.5))(box(2.34, 2.44, 0.10, (0, 0.86, 3.23))))
        part("dark", "paint_dark", box(1.48, 4.5, 0.38, (0, -0.70, 0.49)), box(2.50, 1.36, 0.10, (0, 1.28, 1.23)), box(1.9, 0.92, 0.48, (0, 1.06, 0.95)), box(0.95, 0.24, 0.30, (0, 0.76, 1.98)), [box(1.95, 0.30, 0.04, (1.0 * k, 3.18, 0.30)) for k in SIDES], box(3.24, 0.04, 0.55, (0, -1.03, 1.15)), box(1.9, 0.16, 0.16, (0, -3.06, 0.56)))
        part("posts", "metal_black", [tube([(1.00 * k, y, a), (1.02 * k, y, 3.20)], 0.035, 5) for k in SIDES for y, a in ((0.30, 1.74), (1.80, 1.28))], [tube([(1.22 * k, 0.72, 1.28), (1.22 * k, 0.72, 2.18), (1.22 * k, 1.84, 2.18), (1.22 * k, 1.84, 1.28)], 0.022, 4) for k in SIDES])
        belt = [(-1.35 - 0.33 * sin(t), 0.33 - 0.33 * cos(t)) for t in np.linspace(0, 180, 6)] + [(1.25 + 0.33 * sin(t), 0.33 + 0.33 * cos(t)) for t in np.linspace(0, 180, 6)]
        part("tracks", "rubber_tyre", [prism(belt, "x", 1.02 * k - 0.1525, 1.02 * k + 0.1525) for k in SIDES])
        xs = np.linspace(-1.58, 1.58, 8)
        part("mix", "earth_mix", mound(load, xs, np.linspace(-2.85, -1.06, 6), 0.68), mound(spread, np.linspace(-WIDE, WIDE, 9), np.linspace(1.68, 2.27, 4), 0.0))
        part("rollers", "metal_worn", [cyl(0.095, 0.84, "x", (0.50 * k, -3.235, 0.56), 9) for k in SIDES], cyl(0.15, 3.9, "x", (0, AX, AZ), 7), [box(0.03, 1.28, 0.38, (2.09 * k, 2.36, 0.20)) for k in SIDES])
        part("seats", "fabric_seat", [box(0.50, 0.50, 0.14, (0.72 * k, 1.18, 1.80)) for k in SIDES], [box(0.48, 0.12, 0.60, (0.72 * k, 1.46, 2.12)) for k in SIDES])
        part("stack", "metal_rusty", cyl(0.05, 0.75, "z", (0.55, -0.62, 2.12), 7))
        part("beacon", "lamp_beacon", cyl(0.06, 0.16, "z", (0, 1.75, 3.37), 8))
        part("tails", "lamp_tail", [box(0.12, 0.04, 0.10, (0.84 * k, 1.975, 1.16)) for k in SIDES])
    else:
        part("body", "paint_yellow", prism([(-1.0, 0.6), (-1.0, 1.82), (0.6, 1.8), (1.9, 1.2), (1.9, 0.6)], "x", -1.1, 1.1), box(2.34, 2.44, 0.12, (0, 0.86, 3.23)), box(4.18, 0.80, 0.45, (0, 2.70, 0.26)))
        part("hopper", "earth_mix", outwards(loft([[(k * w, y, z) for k, w, z in ((-1, 0.9, 0.5), (1, 0.9, 0.5), (1, 1.6, h), (-1, 1.6, h))] for y, h in ((-3.2, 0.9), (-1.0, 1.45))])))
        part("tracks", "rubber_tyre", box(2.34, 3.2, 0.66, (0, -0.05, 0.33)))
        part("seats", "metal_black", box(1.9, 0.5, 1.2, (0, 1.2, 1.9)))
    save()

random.seed(8)
# --- Tracks, chassis, push rollers
crawler([(1.02 * k, 0) for k in SIDES], -1.35, 1.25, 0.33, 0.25, 0.305, 48)
part("chassis", "paint_dark", bevel(box(1.48, 4.58, 0.37, (0, -0.66, 0.485)), (lambda *_: True, 0.02), segs=2), [box(0.34, 0.24, 0.13, (0.88 * k, y, 0.335), 0.02) for k in SIDES for y in (-0.70, 0.65)], [box(0.12, 0.30, 0.13, (1.235 * k, -0.86, 0.90), 0.015) for k in SIDES], detail=0.9)
part("bumper", "paint_dark", bevel(box(1.80, 0.13, 0.17, (0, -3.015, 0.56)), (lambda *_: True, 0.015), segs=2), [bevel(prism(hull((-3.05, 0.56), (-3.235, 0.56), 0.10, 0.055), "x", x - 0.014, x + 0.014), (lambda *_: True, 0.005), segs=1) for k in SIDES for x in (0.055 * k, 0.945 * k)])
part("push", "metal_worn", [turned([(-0.42, 0), (-0.42, 0.080), (-0.405, 0.095), (0.405, 0.095), (0.42, 0.080), (0.42, 0)], 28, "x", (0.50 * k, -3.235, 0.56)) for k in SIDES], detail=1.2)
part("push_pins", "metal_zinc", [cyl(0.026, 0.95, "x", (0.50 * k, -3.235, 0.56), 12, 0.005) for k in SIDES])

# --- Hopper: floor with the conveyor, wings, back wall, the apron in front
part("floor", "metal_worn", box(1.50, 1.905, 0.030, (0, -2.0025, 0.690)))
part("slats", "metal_track", [box(0.64, 0.036, 0.020, (0.36 * k, -2.94 + 0.16 * i, 0.714), 0.005) for k in SIDES for i in range(5)], [box(0.028, 0.80, 0.030, (x * k, -2.58, 0.718)) for k in SIDES for x in (0.10, 0.62)], detail=0.7)
inner, outer = fillet(wing_in), fillet(wing_out)
wing = prism(inner + outer, "y", -2.92, -1.045)
low = prism([(-3.2, 0.9), (-3.2, 1.8), (-2.30, 1.8), (-2.30, 1.455), (-2.93, 1.13)], "x", 0, 2)
wing = cut(outwards(wing), low)
ribs = [prism(offset([(1.66, 1.40), (1.50, 0.89), (1.20, 0.73), (0.95, 0.70), (0.95, 0.74), (1.16, 0.78), (1.44, 0.93), (1.61, 1.42)], 0.0), "y", y - 0.03, y + 0.03) for y in (-2.55, -1.95, -1.35)]
part("wings", "paint_yellow", both(wing), both(*[outwards(r) for r in ribs]), both(tube([(1.617, -1.05, 1.44), (1.617, -2.30, 1.44), (1.515, -2.915, 1.125)], 0.026, 10, 0.05)), detail=1.5)
part("liner", "metal_bucket", both(cut(outwards(prism([tuple(Vector(p) + Vector((-0.012, 0.010))) for p in inner[:-1]] + [(1.573, 1.36)] + [(1.5765, 1.36)] + [tuple(Vector(p) + Vector((-0.002, 0.002))) for p in inner[:-1]][::-1], "y", -2.90, -1.07)), move(copy(low), 0, 0, -0.02))), detail=1.2)
part("back_wall", "paint_dark", bevel(prism(fillet([(-0.78, 0.66), (0.78, 0.66), (1.18, 0.76, 0.2), (1.46, 0.92, 0.12), (1.64, 1.46, 0.03), (1.05, 1.66, 0.06), (-1.05, 1.66, 0.06), (-1.64, 1.46, 0.03), (-1.46, 0.92, 0.12), (-1.18, 0.76, 0.2)]), "y", -1.045, -0.998), (lambda p, d: True, 0.006), segs=1))
part("apron", "rubber_seal", box(1.44, 0.016, 0.22, (0, -2.965, 0.735), 0.005), both(prism([(0.80, 0.715), (1.17, 0.795), (1.43, 0.93), (1.475, 1.06), (1.20, 0.97), (0.80, 0.86)], "y", -2.936, -2.920)))
inside = [(-1.588, 1.95), (-1.588, 1.43)] + [(-x + 0.014, z + 0.012) for x, z in inner[::-1][1:-1]] + [(-0.73, 0.694), (0.73, 0.694)] + [(x - 0.014, z + 0.012) for x, z in inner[1:-1]] + [(1.588, 1.43), (1.588, 1.95)]
# Its lowest part is not there, and is not seen: it goes down within the wings.
pile = common(mound(load, np.linspace(-1.60, 1.60, 42), np.linspace(-2.86, -1.05, 24), 0.60), prism(inside, "y", -2.84, -1.052))
part("mix", "earth_mix", outwards(pile), sharp=70, detail=1.3, moves="mix")
part("lumps", "earth_mix", scattered(pile, 70, lambda: (random.uniform(-1.4, 1.4), random.uniform(-2.65, -1.15)), (0.012, 0.040)), sharp=20, detail=0.6, moves="mix")
# The rams that tip the wings.
painted, bright = [], []
for k in SIDES:
    for y in (-2.25,):
        p, q = Vector((0.76 * k, y, 0.46)), Vector((1.40 * k, y, 0.865))
        way = (q - p).normalized()
        painted += [tube([p + way * 0.03, p + way * 0.42], 0.045, 16), cyl(0.050, 0.07, "y", p, 18), cyl(0.040, 0.07, "y", q, 18)]
        bright.append(tube([p + way * 0.40, q - way * 0.02], 0.024, 14))
part("tip_rams", "paint_dark", painted)
part("tip_rods", "chrome_rod", bright)

# --- Hood: grilles, doors, the radiator on top, exhaust
bend = Bend(hood_how, x=(-0.95, -0.7, -0.4, 0, 0.4, 0.7, 0.95), z=(1.0, 1.2, 1.4, 1.55, 1.68, 1.76))
body = pillow(fillet(hood_side, segs=5), "x", -1.05, 1.05, 0.045, 4)
vent, door_a, door_b = rect(0.66, 0.52, (-0.52, 1.28), 0.04), rect(0.80, 0.90, (-0.52, 1.27), 0.04), rect(0.58, 0.90, (0.21, 1.27), 0.04)
top_vent = rect(1.20, 0.52, (0, -0.56), 0.05)
body = cut(body, [ring(o, 0.007, "x", k * 1.03, k * 1.2) for k in SIDES for o in (door_a, door_b)], [prism(vent, "x", k * 1.025, k * 1.2) for k in SIDES], prism(top_vent, "z", 1.795, 2.0), [box(0.05, 0.11, 0.080, (1.05 * k, y, 1.62), 0.010) for k in SIDES for y in (-0.20, 0.42)])
part("hood", "paint_yellow", bend(body), detail=1.7)
part("vent_back", "plastic_black", bend([prism(offset(vent, 0.002), "x", k * 1.017, k * 1.028) for k in SIDES] + [prism(offset(top_vent, 0.002), "z", 1.786, 1.798)]), detail=0.4)
part("vents", "paint_dark", bend([common(move(rot(box(0.034, 0.8, 0.006), 0, 38 * k), k * 1.041, -0.52, 1.045 + 0.036 * i), prism(offset(vent, -0.002), "x", k * 0.9, k * 1.2)) for k in SIDES for i in range(14)] + [common(move(rot(box(1.3, 0.034, 0.006), 38), 0, -0.80 + 0.036 * i, 1.811), prism(offset(top_vent, -0.002), "z", 1.5, 2.0)) for i in range(14)]), detail=0.6)
part("locks", "metal_black", bend([box(0.016, 0.08, 0.028, (1.036 * k, y, 1.62), 0.005) for k in SIDES for y in (-0.20, 0.42)]))
part("stack", "metal_rusty", tube([(0.72, -0.10, 1.77), (0.72, -0.10, 2.42), (0.72, 0.00, 2.56)], 0.050, 14, 0.07), cyl(0.085, 0.42, "z", (0.72, -0.10, 2.06), 20, 0.02))
part("cleaner", "plastic_black", turned([(0, 0), (0, 0.055), (0.12, 0.055), (0.13, 0.11), (0.25, 0.12), (0.29, 0.09), (0.30, 0.0)], 22, "z", (-0.72, -0.05, 1.765)))
part("words", "paint_decal", bend([move(rot(letters("VA-01", 0.15), z=90 * k), 1.0515 * k, 0.20, 1.34) for k in SIDES], fine=False))

# --- Platform, with what is under it, rails, steps
part("under", "paint_dark", bevel(box(1.90, 0.98, 0.52, (0, 1.10, 0.945)), (lambda *_: True, 0.02), segs=2), [ring(rect(0.44, 0.38, (1.12, 0.96), 0.03), 0.012, "x", 0.949 * k, 0.958 * k) for k in SIDES], detail=0.9)
part("platform", "paint_dark", bevel(prism(fillet([(-1.25, 0.60, 0.03), (1.25, 0.60, 0.03), (1.25, 1.93, 0.08), (-1.25, 1.93, 0.08)], segs=3), "z", 1.20, 1.265), (lambda p, d: abs(d.z) < 0.2, 0.008), segs=1), [box(0.07, 1.24, 0.13, (1.16 * k, 1.26, 1.145)) for k in SIDES], box(1.7, 0.05, 0.16, (0, 1.905, 1.13)))
part("grip", "metal_galvanised", [box(2.36, 0.026, 0.008, (0, 0.72 + 0.072 * i, 1.267)) for i in range(17)], detail=0.7)
part("rails", "metal_black", [rail((1.215 * k, 0.66, 1.26), (1.215 * k, 0.66, 2.20), (1.215 * k, 1.88, 2.20), (1.215 * k, 1.88, 1.26), r=0.019) for k in SIDES], [tube([(1.215 * k, 0.66, 1.74), (1.215 * k, 1.88, 1.74)], 0.014, 8) for k in SIDES], [rail((x * k, 1.90, 1.26), (x * k, 1.90, 2.20), ((x + 0.44) * k, 1.90, 2.20), ((x + 0.44) * k, 1.90, 1.26), r=0.019) for k in SIDES for x in (0.70,)])
part("bottle", "plastic_red", turned([(0, 0), (0, 0.060), (0.34, 0.060), (0.39, 0.035), (0.41, 0.022), (0.45, 0.022), (0.45, 0)], 20, "z", (-1.10, 1.70, 1.30)))
part("bottle_top", "plastic_black", box(0.03, 0.10, 0.025, (-1.10, 1.68, 1.762), 0.006), cyl(0.066, 0.035, "z", (-1.10, 1.70, 1.50), 20), box(0.09, 0.016, 0.04, (-1.155, 1.70, 1.50)), cyl(0.064, 0.035, "z", (-1.10, 1.70, 1.282), 20), hose((-1.10, 1.64, 1.755), (-1.10, 1.60, 1.66), (-1.085, 1.628, 1.45), r=0.010), detail=0.7)
part("toe", "paint_dark", [box(0.012, 1.20, 0.10, (1.238 * k, 1.27, 1.31)) for k in SIDES])
part("steps", "metal_black", [box(0.030, 0.035, 0.56, (x, 1.945, 0.97)) for x in (-0.28, 0.28)], [box(0.53, 0.15, 0.026, (0, 1.985, z), 0.005) for z in (0.76, 1.00)])

# --- Two seats, the desk that slides between them, its screens and knobs
part("seat", "fabric_seat", [m for k in SIDES for m in seat(0.74 * k, 1.20, 1.80)[0]], detail=0.6)
part("seat_base", "plastic_black", [m for k in SIDES for m in seat(0.74 * k, 1.20, 1.80)[1]], [turned([(0, 0), (0, 0.16), (0.03, 0.16), (0.06, 0.09), (0.28, 0.07), (0.28, 0)], 20, "z", (0.74 * k, 1.20, 1.262)) for k in SIDES], [bevel(box(0.09, 0.36, 0.06, (0.74 * k + 0.30 * j, 1.18, 2.02)), (lambda *_: True, 0.02), segs=2) for k in SIDES for j in SIDES], [box(0.05, 0.06, 0.34, (0.74 * k + 0.268 * j, 1.28, 1.85)) for k in SIDES for j in SIDES], detail=0.5)
desk = fillet([(0.60, 1.94, 0.03), (0.62, 2.06, 0.03), (0.70, 2.10, 0.03), (0.98, 1.96, 0.03), (0.97, 1.88, 0.03)], segs=3)
part("desk", "plastic_dash", pillow(desk, "x", -0.48, 0.48, 0.018, 3), box(0.30, 0.16, 0.68, (0, 0.72, 1.60), 0.03), box(0.62, 0.18, 0.05, (0, 0.71, 1.285), 0.01), detail=0.9)
tilt = math.degrees(math.atan2(0.14, 0.28))
on_desk = lambda x, t, up, m: move(rot(m, -tilt), x, 0.84 + t * cos(tilt), 2.030 - t * sin(tilt) + up)  # noqa: E731
part("screens", "plastic_gloss", [on_desk(x, -0.01, 0.006, box(w, 0.16, 0.014, r=0.004)) for x, w in ((0.0, 0.24), (-0.30, 0.16))], detail=1.2)
part("knobs", "plastic_black", [on_desk(0.20 + 0.055 * i, 0.055 - 0.055 * j, 0.010, cyl(0.014, 0.026, "z", segs=10, edge=0.004)) for i in range(4) for j in range(3)], [on_desk(0.42, 0.02, 0.05, cyl(0.010, 0.10, "z", segs=8)), on_desk(0.42, 0.02, 0.11, ball(0.024, segs=10))], detail=0.6)
part("stop_knob", "plastic_red", on_desk(0.20 + 0.165, -0.095, 0.014, cyl(0.022, 0.034, "z", segs=14, edge=0.008)))

# --- Roof on four posts
top, lamp_boxes, lamp_lens = cab_roof(1.08, -0.16, 1.90, 3.24, 0.10, 0.78)
part("roof", "paint_yellow", top, [bevel(box(0.07, 1.50, 0.030, (x, 0.86, 3.311 - 0.030 * (x / 1.08) ** 2)), (lambda p, d: p.z > 3.29, 0.012), segs=2) for x in (-0.72, -0.36, 0.36, 0.72)], detail=1.5, sharp=40)
part("posts", "metal_black", [tube([(0.94 * k, 0.34, 1.77), (0.97 * k, 0.34, 2.60), (0.99 * k, 0.24, 3.18)], 0.030, 12, 0.20) for k in SIDES], [tube([(1.10 * k, 1.84, 1.26), (1.10 * k, 1.84, 2.70), (1.00 * k, 1.76, 3.18)], 0.030, 12, 0.15) for k in SIDES], [box(0.14, 0.14, 0.016, (0.94 * k, 0.34, 1.775)) for k in SIDES], [box(1.98, 0.05, 0.035, (0, y, 3.163)) for y in (0.24, 1.76)], [box(0.05, 1.56, 0.035, (0.99 * k, 1.00, 3.163)) for k in SIDES])
part("lamp_boxes", "plastic_black", lamp_boxes)
part("lamp_lens", "lamp_head", lamp_lens)
eye, lit = beacon((0, 1.45, 3.311), 1.0)
part("beacon_foot", "plastic_black", eye)
part("beacon", "lamp_beacon", lit)
heads = [mirror_head(1.20 * k, 0.16, 2.52, 0.19, 0.32) for k in SIDES]
part("mirrors", "plastic_black", [a for a, _ in heads])
part("mirror_glass", "chrome_mirror", [b for _, b in heads])
part("mirror_arms", "metal_black", [tube([(0.968 * k, 0.335, 2.56), (1.10 * k, 0.14, 2.62), (1.20 * k, 0.12, 2.56)], 0.013, 8, 0.05) for k in SIDES])
part("tail_boxes", "plastic_black", [box(0.30, 0.05, 0.13, (0.84 * k, 1.945, 1.13), 0.012) for k in SIDES])
part("tails", "lamp_tail", [box(0.12, 0.012, 0.09, (0.91 * k, 1.974, 1.13), 0.004) for k in SIDES])
part("turn_r", "lamp_amber", [box(0.10, 0.012, 0.09, (0.78 * k, 1.974, 1.13), 0.004) for k in SIDES])

# --- Tow arms, the rams that level them and lift the screed
part("arms", "paint_yellow", [bevel(prism(strip(arm_line, arm_width), "x", 1.32 * k - 0.040, 1.32 * k + 0.040), (lambda p, d: abs(d.x) < 0.3, 0.010), segs=1, above=50) for k in SIDES], detail=1.3, sharp=35)
painted, bright, dark = [], [], []
for k in SIDES:
    a, b, c, _ = ram((-0.86, 0.98), (-0.86, 0.60), 1.235 * k, 0.050, 0.026, 0.10)
    painted, bright, dark = painted + a, bright + b, dark + c
    a, b, c, _ = ram((1.985, 1.10), (2.45, 0.625), 1.09 * k, 0.042, 0.024, 0.20)
    painted, bright, dark = painted + a, bright + b, dark + c
part("rams", "paint_dark", painted)
part("rods", "chrome_rod", bright)
part("glands", "metal_black", dark)
part("pins", "metal_worn", [pin(1.20 * k, 1.372 * k, (-0.86, 0.60), 0.030) for k in SIDES], [pin(1.09 * k - 0.065, 1.09 * k + 0.065, q, 0.024) for k in SIDES for q in ((1.985, 1.10), (2.45, 0.625))], [pin(1.24 * k, 1.372 * k, (2.44, 0.66), 0.034) for k in SIDES])
part("ram_ears", "metal_black", [bevel(prism(hull(q, w, a, b), "x", x - 0.008, x + 0.008), (lambda *_: True, 0.003), segs=1) for k in SIDES for x in (1.09 * k - 0.055, 1.09 * k + 0.055) for q, w, a, b in (((1.985, 1.10), (1.92, 1.16), 0.045, 0.05), ((2.45, 0.625), (2.45, 0.56), 0.045, 0.065))])

# --- Auger, and what it spreads
part("auger", "metal_track", [screw(0.19, 0.045, 0.34, a * k, b * k, (AX, AZ), k) for k in SIDES for a, b in ((0.10, 1.13), (1.19, 1.98))], detail=0.8, moves="auger")
part("auger_shaft", "metal_worn", [cyl(0.050, 1.95, "x", (1.03 * k, AX, AZ), 16) for k in SIDES], moves="auger")
part("auger_drive", "paint_dark", bevel(prism(hull((AX - 0.02, AZ), (1.70, 0.74), 0.15, 0.13), "x", -0.085, 0.085), (lambda *_: True, 0.02), segs=2), [bevel(prism(hull((AX, AZ), (1.68, 0.70), 0.07, 0.09), "x", x - 0.014, x + 0.014), (lambda *_: True, 0.005), segs=1) for x in (-1.16, 1.16)], box(2.40, 0.05, 0.42, (0, 1.645, 0.72), 0.01))
xs, ys = np.linspace(-WIDE + 0.012, WIDE - 0.012, 54), np.linspace(1.665, 2.66, 16)
heap = cut(mound(spread, xs, ys, 0.002), box(2.60, 0.6, 1, (0, 2.58, 0.3)))
part("heap", "earth_mix", outwards(heap), sharp=70, detail=1.2, moves="heap")
part("heap_lumps", "earth_mix", scattered(heap, 60, lambda: (random.uniform(-1.9, 1.9), random.uniform(1.74, 2.20)), (0.010, 0.032)), sharp=20, detail=0.6, moves="heap")

# --- Screed: the middle, the two extensions behind it, end gates, walkways, controls
main_side = fillet([(2.29, 0.055, 0.01), (2.29, 0.44, 0.03), (2.36, 0.52, 0.05), (2.56, 0.52, 0.05), (2.63, 0.44, 0.03), (2.63, 0.055, 0.01)], segs=3)
ext_side = fillet([(2.665, 0.055, 0.01), (2.665, 0.40, 0.03), (2.72, 0.46, 0.05), (2.92, 0.46, 0.05), (2.985, 0.38, 0.05), (2.985, 0.055, 0.01)], segs=3)
part("screed", "paint_yellow", pillow([p for p in main_side], "x", -1.27, 1.27, 0.008, 1), [pillow(ext_side, "x", *sorted((0.84 * k, 2.030 * k)), 0.008, 1) for k in SIDES], detail=1.5)
part("plates", "metal_worn", [box(2.53, 0.345, 0.045, (0, 2.46, 0.034))], [box(1.18, 0.325, 0.045, (1.435 * k, 2.825, 0.034)) for k in SIDES], [prism([(2.285, 0.012), (2.245, 0.10), (2.255, 0.10), (2.292, 0.03)], "x", -1.265, 1.265)], detail=1.2)
part("slides", "chrome_rod", [cyl(0.038, 0.80, "x", (1.62 * k, y, 0.30), 18) for k in SIDES for y in (2.38, 2.55)])
part("gates", "paint_dark", [bevel(prism(fillet([(1.70, 0.014, 0.05), (1.66, 0.30, 0.08), (1.80, 0.44, 0.08), (2.98, 0.44, 0.06), (3.02, 0.014, 0.02)], segs=3), "x", *sorted((2.078 * k, 2.100 * k))), (lambda *_: True, 0.005), segs=1) for k in SIDES], [bevel(box(0.05, 0.66, 0.40, (2.050 * k, 2.66, 0.27)), (lambda *_: True, 0.008), segs=1) for k in SIDES], detail=1.1)
part("gate_screws", "metal_zinc", [cyl(0.014, 0.34, "z", (2.050 * k, y, 0.60), 10) for k in SIDES for y in (2.42, 2.90)], [torus(0.045, 0.009, (2.050 * k, y, 0.77), "z", 16, 7) for k in SIDES for y in (2.42, 2.90)], [box(0.09, 0.012, 0.012, (2.050 * k, y, 0.765)) for k in SIDES for y in (2.42, 2.90)])
part("hinges", "metal_black", [bevel(prism(fillet([(2.34, 0.42), (2.34, 0.74, 0.08), (2.55, 0.74, 0.08), (2.57, 0.42)], segs=4), "x", 1.25 * k - 0.014, 1.25 * k + 0.014), (lambda *_: True, 0.005), segs=1) for k in SIDES])
part("boxes", "plastic_black", [box(0.34, 0.16, 0.14, (0.62 * k, 2.46, 0.585), 0.015) for k in SIDES], box(0.20, 0.18, 0.11, (0, 2.46, 0.57), 0.02), [box(0.22, 0.14, 0.10, (1.50 * k, 2.82, 0.505), 0.015) for k in SIDES])
part("hoses", "rubber_seal", [hose((x, 1.60, 1.05), (x * 1.02, 1.80, 1.00), (x * 1.08, 2.12, 0.78), (x * 1.1, 2.40, 0.60), n=6, r=0.016) for x in (-0.64, -0.58, -0.52, 0.52, 0.58, 0.64)], [hose((0.79 * k, 2.46, 0.60), (1.05 * k, 2.55, 0.66), (1.28 * k, 2.72, 0.60), (1.42 * k, 2.82, 0.53), n=6, r=0.013) for k in SIDES], detail=0.6)
part("walkway", "metal_galvanised", [cut(bevel(box(1.16, 0.30, 0.035, (1.435 * k, 3.165, 0.30)), (lambda *_: True, 0.006), segs=1), [box(0.042, 0.10, 0.2, (1.435 * k - 0.50 + 0.0665 * i, 3.165 + 0.066 * j, 0.30)) for i in range(16) for j in SIDES]) for k in SIDES], [cut(bevel(box(1.62, 0.28, 0.035, (0, 2.86, 0.34)), (lambda *_: True, 0.006), segs=1), [box(0.042, 0.10, 0.2, (-0.72 + 0.0685 * i, 2.86 + 0.062 * j, 0.34)) for i in range(22) for j in SIDES])], detail=0.9)
part("walk_arms", "paint_dark", [box(0.035, 0.36, 0.05, (x * k, 3.13, 0.262)) for k in SIDES for x in (0.95, 1.92)], [box(0.035, 0.40, 0.05, (x, 2.80, 0.302)) for x in (-0.62, 0.62)])
part("walk_tape", "stripe_red_white", [box(1.12, 0.004, 0.034, (1.435 * k, 3.3165, 0.30)) for k in SIDES])
part("stands", "metal_black", [tube([(1.90 * k, 2.90, 0.44), (1.90 * k, 2.90, 1.02)], 0.020, 10) for k in SIDES], [box(0.10, 0.10, 0.014, (1.90 * k, 2.90, 0.463)) for k in SIDES], [rail((1.02 * k, 2.90, 0.45), (1.02 * k, 2.90, 1.05), (1.60 * k, 2.90, 1.05), (1.60 * k, 2.90, 0.45), r=0.017) for k in SIDES])
part("panels", "plastic_dash", [move(rot(box(0.30, 0.20, 0.09, r=0.018), -40), 1.90 * k, 2.92, 1.06) for k in SIDES])
part("panel_screens", "plastic_gloss", [move(rot(box(0.13, 0.11, 0.008, (-0.055, 0.0, 0.046), 0.002), -40), 1.90 * k, 2.92, 1.06) for k in SIDES])
part("panel_knobs", "plastic_black", [move(rot(cyl(0.011, 0.024, "z", (0.045 + 0.035 * i, 0.045 - 0.045 * j, 0.054), 8, 0.003), -40), 1.90 * k, 2.92, 1.06) for k in SIDES for i in range(3) for j in range(3)], detail=0.6)
part("wing_tape", "stripe_red_white", both(prism([(0.84, 0.745), (1.15, 0.812), (1.15, 0.920), (0.84, 0.850)], "y", -2.9405, -2.9355)))
save()
