# texture: 4096
# Tower crane of the 175 tm class on a ballasted base: 40 m under the hook, 50 m of jib, its end in the red and white of obstacles, red lights on top. Metres, Z up, the jib to -Y; the operator's cab is on +X.
# joined: frame frame, mast mast, mast rungs, rungs rungs, jib_y jib_y, jib_w jib_w, jib_r jib_r, jib_y jib_w, jib_w jib_r, tip tip, tip jib_w, pivot pivot, head head, head pivot, deck deck, rails rails, bars plates, bars lugs, bars crown, basket basket, brackets collar, brackets mast, crown_pins crown, head crown, hinge_pins deck, rails_back rails_back, lug_pins lugs, lug_pins bars, sheave_pins sheaves, trolley_pins sheaves, trolley_pins trolley, drum drum, drum winch_frame, power floors, hinge_pins hinges, hinges jib_y, hinges pivot, hook_pin hook_block, hook_pin hook_sheave, joints jib_*, joints tip, lamp_post lamp_post, lugs lugs, mast_pins mast, ropes sheaves, sheave_pins sheave_plates
from kit import *
from moves import about, moving, slid, smoothly

FINISHES["paint_red"] = dict(color=(0.72, 0.09, 0.05), rough=0.42)
FOOT, RAIL = 2.25, 0.80       # where the feet and the main girders are
Z0, STEP, MANY = 1.00, 3.00, 12   # the mast: where it starts, one section, how many
TOP = Z0 + STEP * MANY        # 37
DECK = TOP - 0.45            # the platform round its top, below everything that turns
M = 0.80                      # half of the mast
J, H, HALF = 40.0, 1.20, 0.65  # the jib: its lower chords, how high and half how wide it is
BAY, START, PARTS = 1.25, -1.0, 9  # the jib's lattice, where it starts, pieces of 5 m before the last one
TIP = START - 5 * (PARTS + 1)
PEAK = 46.9
TROLLEY, HOOK = -22.25, 31.5
BACK, END = 0.84, 13.9        # the counter-jib
high = lambda *zs: [Matrix.Translation((0, 0, z)) for z in zs]  # noqa: E731
low_node = lambda i: START - BAY * i  # noqa: E731
top_node = lambda i: START - BAY * (i + 0.5)  # noqa: E731


def bar(p, q, r=0.03, segs=6):
    return tube([p, q], r, segs)


def post(x, y, z0, z1, w=0.14):
    """A square hollow section with soft edges."""
    c = w * 0.14
    h = w / 2
    return prism([(x - h + c, y - h), (x + h - c, y - h), (x + h, y - h + c), (x + h, y + h - c), (x + h - c, y + h), (x - h + c, y + h), (x - h, y + h - c), (x - h, y - h + c)], "z", z0, z1)


def beam(axis, a, b, at, w=0.24, h=0.45, t=0.03):
    """An I-beam along x or y. at: the other coordinate, and its bottom."""
    s, z = at
    line = [(-w / 2, 0), (w / 2, 0), (w / 2, t), (t / 2, t), (t / 2, h - t), (w / 2, h - t), (w / 2, h), (-w / 2, h), (-w / 2, h - t), (-t / 2, h - t), (-t / 2, t), (-w / 2, t)]
    return prism([(s + u, z + v) for u, v in line], axis, a, b)


def lay(m, p, q, t=0.5):
    """Something drawn along Y, put on the line from p to q, at t of the way."""
    p, q = Vector(p), Vector(q)
    way = (q - p).normalized()
    side = way.cross(Vector((0, 0, 1))).normalized()
    up = side.cross(way)
    m.transform(Matrix(((side.x, way.x, up.x, 0), (side.y, way.y, up.y, 0), (side.z, way.z, up.z, 0), (0, 0, 0, 1))))
    return move(m, *(p + (q - p) * t))


TIES = [((x, -0.30, PEAK - 0.12), (x, top_node(i), J + H + 0.17)) for x, i in ((0.09, 12), (-0.09, 12), (0.17, 29), (-0.17, 29))]
HOLDS = [((0.17 * k, 0.30, PEAK - 0.12), (0.75 * k, 10.98, J + 0.24)) for k in SIDES]
BLOCKS = [(k, i) for k in SIDES for i in range(6)]

if LOD:
    near = LOD == 2
    if near:
        def sheet(p, q, w, n):
            """A flat bar from p to q, 2 w wide along n, with two faces a little apart: the simulator does not draw the back of one."""
            p, q, n = Vector(p), Vector(q), Vector(n)
            out = (q - p).cross(n).normalized() * 0.005
            return mesh([tuple(a + n * s * w + out * d) for d in SIDES for s in SIDES for a in (p, q)], [(0, 1, 3, 2), (6, 7, 5, 4)])

        yellow = [box(0.16, 0.16, TOP - Z0, (M * i, M * j, (TOP + Z0) / 2)) for i in SIDES for j in SIDES]
        for n in range(MANY):
            z = Z0 + STEP * n
            for s in SIDES:
                for a, b, c, d in ((-1, 1, 0.1, 1.5), (1, -1, 1.5, 2.9)):
                    yellow += [sheet((M * a, M * s, z + c), (M * b, M * s, z + d), 0.04, (0, 0, 1)), sheet((M * s, M * a, z + c), (M * s, M * b, z + d), 0.04, (0, 0, 1))]
        yellow += [box(5.0, 0.20, 0.45, (0, RAIL * k, 0.775)) for k in SIDES] + [box(0.20, 5.0, 0.45, (FOOT * k, 0, 0.775)) for k in SIDES]
        part("mast", "paint_yellow", yellow)
        yellow = [box(1.5, 1.5, 2.9, (0, 0, TOP + 2.25)), box(1.9, 1.9, 0.22, (0, 0, TOP + 0.85))]
        yellow += [bar((0.66 * i, 0.66 * j, 40.7), (0.14 * i, 0.20 * j, PEAK), 0.07, 4) for i in SIDES for j in SIDES] + [box(0.9, 0.9, 0.10, (0, 0, 42.8)), box(0.45, 0.65, 0.35, (0, 0, PEAK))]
        yellow += [box(0.12, END - BACK, 0.30, (0.75 * k, (BACK + END) / 2, J - 0.05)) for k in SIDES]

        def lattice(a, b, last=False):
            out = [box(0.12, abs(low_node(b) - low_node(a)), 0.12, (HALF * k, (low_node(a) + low_node(b)) / 2, J)) for k in SIDES] + [bar((0, top_node(a), J + H), (0, top_node(b - 1 if last else b), J + H), 0.06, 4)]
            for i in range(a, b, 2):
                for k in SIDES:
                    out += [sheet((HALF * k, low_node(i), J), (0, top_node(i + 0.5), J + H), 0.05, (0, 1, 0)), sheet((0, top_node(i + 0.5), J + H), (HALF * k, low_node(i + 2), J), 0.05, (0, 1, 0))]
                out.append(sheet((-HALF, low_node(i), J), (HALF, low_node(i + 2), J), 0.05, (0, 1, 0)))
            return out
        part("foot", "concrete_grey", [box(4.30, 1.20, 2.66, (0, 1.68 * k, 2.35)) for k in SIDES], [box(1.1, 1.1, 0.25, (FOOT * i, FOOT * j, 0.05)) for i in SIDES for j in SIDES])
        part("dark", "paint_dark", box(2.9, 2.9, 0.06, (0, 0, DECK)), [box(0.3, 0.3, 0.4, (FOOT * i, FOOT * j, 0.36)) for i in SIDES for j in SIDES])
        carried_by("top")
        part("yellow", "paint_yellow", yellow, lattice(0, 24))
        part("white", "paint_white", lattice(24, 28), lattice(32, 36))
        part("redpaint", "paint_red", lattice(28, 32), lattice(36, 40, True))
        part("cab", "paint_white", prism([(-0.10, 38.22), (-1.45, 38.22), (-2.02, 38.85), (-2.08, 39.55), (-1.95, 40.32), (-0.10, 40.36)], "x", 0.96, 2.24))
        part("glass", "glass_dark", [box(0.02, 1.35, 1.25, (x, -1.15, 39.55)) for x in (0.95, 2.25)], box(1.1, 0.03, 1.2, (1.6, -2.075, 39.45)))
        part("ballast", "concrete_grey", box(1.2, 2.15, 2.9, (0, 12.4, 38.95)))
        part("dark", "paint_dark", box(1.5, 10.0, 0.04, (0, 5.9, J + 0.12)), box(1.0, 1.5, 0.85, (0, 8.3, J + 0.60)), box(0.45, 1.5, 1.6, (-0.45, 3.8, J + 0.95)))
        part("rope", "metal_black", [bar(p, q, 0.032, 3) for p, q in TIES[::2] + HOLDS], box(0.03, 48, 0.03, (0, -25.5, J - 0.22)))
        part("rails", "metal_galvanised", [box(0.03, 10.0, 0.04, (0.84 * k, 6.0, J + z)) for k in SIDES for z in (0.62, 1.15)])
        part("trolley", "paint_dark", box(1.7, 1.5, 0.30, (0, TROLLEY, J - 0.28)), moves="trolley")
        part("falls", "metal_black", [box(0.03, 0.03, J - 0.3 - HOOK, (0, TROLLEY + 0.22 * j, (J - 0.3 + HOOK) / 2)) for j in SIDES], moves="hook")
        part("block", "paint_yellow", box(0.22, 0.5, 0.75, (0, TROLLEY, HOOK)), moves="hook")
    else:
        part("mast", "paint_yellow", box(1.15, 1.15, 40.0, (0, 0, 20.6)))
        part("foot", "concrete_grey", box(4.3, 4.3, 3.2, (0, 0, 2.0)))
        carried_by("top")
        part("arms", "paint_yellow", prism([(-0.6, 40.6), (0.6, 40.6), (0, PEAK + 0.3)], "x", -0.3, 0.3), prism([(-0.55, J - 0.05), (0.55, J - 0.05), (0, J + 0.9)], "y", -31, 10.0))
        part("end", "paint_red", prism([(-0.55, J - 0.05), (0.55, J - 0.05), (0, J + 0.9)], "y", TIP, -31))
        part("ballast", "concrete_grey", box(1.3, 5.0, 2.4, (0, 11.2, 39.4)))
    part("red", "lamp_red", box(0.22, 0.22, 0.26, (0, 0, PEAK + 1.45)) if near else prism([(-0.15, PEAK + 1.3), (0.15, PEAK + 1.3), (0, PEAK + 1.6)], "x", -0.15, 0.15), *([box(0.2, 0.2, 0.22, (0, TIP - 0.05, J + 0.62)), box(0.2, 0.2, 0.22, (0, END, J + 1.38))] if near else []))
    save()

# --- It turns slowly to one side and to the other, as if it were bringing a load, while the trolley goes out and back. The hook sways after it.
EVERY, SWAYS, HANGS = 84.0, 14, (0, TROLLEY, J - 0.40)
way = smoothly(EVERY, (0.0, 0, 0), (5.0, 0, 0), (9.0, 5, 0), (20.0, 32, 6), (25.0, 37, 8), (33.0, 37, 8), (38.0, 32, 7), (54.0, -20, -8), (59.0, -26, -10), (67.0, -26, -10), (72.0, -21, -9), (80.0, -3, -1))


def pose(t):
    turn, out = way(t)
    top = Matrix.Rotation(rad(turn), 4, "Z")
    trolley = top @ slid(y=-out)
    sway = 0.5 + 0.9 * (1 - cos(720 * t / EVERY)) / 2
    return dict(top=top, trolley=trolley, hook=trolley @ about(HANGS, "Y", sway * sin(360 * SWAYS * t / EVERY)) @ about(HANGS, "X", 0.4 * sway * cos(360 * SWAYS * t / EVERY)))


moving(EVERY, dict(top=(None, (0, 0, J)), trolley=("top", (0, TROLLEY, J)), hook=("trolley", HANGS)), pose)

# --- Base: concrete feet, screw jacks, girders, ballast on both sides
part("pads", "concrete_grey", [bevel(box(1.10, 1.10, 0.30, (FOOT * i, FOOT * j, 0.03)), (lambda p, d: True, 0.02), segs=2) for i in SIDES for j in SIDES], detail=1.7)
part("shoes", "metal_black", [box(0.52, 0.52, 0.035, (FOOT * i, FOOT * j, 0.197), 0.006, 1) for i in SIDES for j in SIDES], [cyl(0.125, 0.10, "z", (FOOT * i, FOOT * j, 0.50), 6, 0.01) for i in SIDES for j in SIDES], [move(rot(prism([(0.07, 0), (0.22, 0), (0.07, 0.15)], "y", -0.008, 0.008), z=90 * n), FOOT * i, FOOT * j, 0.214) for i in SIDES for j in SIDES for n in range(4)], detail=0.7)
part("screws", "metal_worn", [cyl(0.072, 0.34, "z", (FOOT * i, FOOT * j, 0.38), 18) for i in SIDES for j in SIDES], detail=0.7)
part("frame", "paint_yellow", [beam("x", -FOOT - 0.20, FOOT + 0.20, (RAIL * k, 0.55)) for k in SIDES], [beam("y", -FOOT - 0.30, FOOT + 0.30, (FOOT * k, 0.55), 0.26) for k in SIDES], [beam("y", -2.30, 2.30, (0.78 * k, 0.85), 0.16, 0.15, 0.016) for k in SIDES],
     [bar((FOOT * k, RAIL * j, 1.02), (M * k, RAIL * j, 4.02), 0.075, 12) for k in SIDES for j in SIDES], [box(0.30, 0.12, 0.10, (FOOT * k, RAIL * j, 1.02), 0.01, 1) for k in SIDES for j in SIDES],
     [box(0.112, 0.012, 0.392, (x * k, FOOT * j + s * 0.09, 0.775)) for k in SIDES for j in SIDES for s in SIDES for x in (FOOT - 0.07, FOOT + 0.07)], detail=1.9)
slab = pillow(rect(4.30, 1.20, (0, 0), 0.05, 1), "z", 0, 0.436, 0.016, 1)
slab = cut(slab, [box(0.28, 0.16, 0.14, (1.25 * k, 0, 0.436), 0.02) for k in SIDES], [box(0.34, 0.10, 0.10, (1.4 * k, 0.60 * j, 0), 0.01) for k in SIDES for j in SIDES])
spots = [Matrix.Translation((0.012 * ((i * 7) % 3 - 1), 1.68 * k + 0.010 * ((i * 5) % 3 - 1), Z0 + 0.001 + 0.438 * i)) @ Matrix.Rotation(math.pi * ((i + (k > 0)) % 2), 4, "Z") for k, i in BLOCKS]
rest, tops = [spots[i] for i in (2, 0, 1, 3, 4, *range(6, 11))], [spots[5], spots[11]]  # the upper ones show their top
part("slabs", "concrete_grey", slab, at=rest, detail=1.9)
part("slabs_top", "concrete_grey", copy(slab), at=tops, detail=1.4)
part("loops", "metal_rusty", [tube([(1.25 * k - 0.07, 0, 0.362), (1.25 * k - 0.05, 0, 0.43), (1.25 * k + 0.05, 0, 0.43), (1.25 * k + 0.07, 0, 0.362)], 0.012, 5) for k in SIDES], at=spots, detail=0.4)
part("weight_words", "paint_decal", [move(letters("5 T", 0.17), 1.55, -0.6005, 0.225)], at=spots, detail=0.6)
part("edge_tape", "stripe_yellow_black", [box(0.006, 1.00, 0.34, ((FOOT + 0.016) * k, 1.50 * j, 0.775)) for k in SIDES for j in SIDES])

# --- Switch cabinet on the base, its cable, the ladder to get on
part("cabinet", "paint_grey", cut(bevel(box(0.36, 0.80, 1.10, (1.52, 0, 1.64)), (lambda p, d: True, 0.012), segs=2), ring(rect(0.72, 1.02, (0, 1.64), 0.02), 0.005, "x", 1.694, 1.75)), bevel(box(0.44, 0.88, 0.03, (1.52, 0, 2.205)), (lambda p, d: True, 0.008), segs=1), [box(0.05, 0.05, 0.09, (1.52 + 0.13 * i, 0.34 * j, 1.05)) for i in SIDES for j in SIDES], detail=1.9)
part("bearers", "paint_yellow", [beam("y", -0.68, 0.68, (1.52 + 0.13 * i, 0.91), 0.07, 0.10, 0.01) for i in SIDES], [box(0.34, 0.02, 0.09, (1.52, 0.69 * j, 0.955)) for j in SIDES])
part("cabinet_bits", "plastic_black", box(0.022, 0.045, 0.16, (1.711, -0.28, 1.66), 0.006), [box(0.012, 0.16, 0.022, (1.704, 0.10, 1.30 + 0.035 * i)) for i in range(5)], [cyl(0.018, 0.05, "x", (1.704, 0.355, z), 8) for z in (1.30, 1.98)])
part("cabinet_stop", "plastic_red", cyl(0.032, 0.040, "x", (1.716, 0.16, 1.92), 18, 0.008))
part("cabinet_sign", "stripe_yellow_black", box(0.004, 0.26, 0.05, (1.702, 0.10, 2.06)))
part("power", "trim_cable", tube(curve([(1.40, 0.10, 1.10), (1.36, 0.16, 0.965), (1.05, 0.40, 0.975), (0.80, 0.62, 1.02), (0.70, 0.685, 1.30), (0.70, 0.685, 2.2)], 5) + [(0.70, 0.685, TOP + 0.01)], 0.020, 6), detail=0.4)
part("steps", "metal_galvanised", [box(0.03, 0.06, 1.06, (-FOOT - 0.17, 0.20 * k, 0.51)) for k in SIDES], [box(0.06, 0.38, 0.025, (-FOOT - 0.17, 0, 0.16 + 0.27 * i)) for i in range(4)], [box(0.06, 0.05, 0.05, (-FOOT - 0.14, 0.20 * k, 0.985)) for k in SIDES])

# --- Mast. One section, twelve times: it is painted from one that is well above the mud
lean = [(-1, 1, 0.16, 1.44), (1, -1, 1.56, 2.84)]
section = [post(M * i, M * j, 0.0, STEP - 0.004, 0.15) for i in SIDES for j in SIDES]
section += [post(M * i, M * j, z, z + 0.26, 0.20) for i in SIDES for j in SIDES for z in (0.0, STEP - 0.264)]
section += [bar((M * a, M * s, c), (M * b, M * s, d), 0.036) for s in SIDES for a, b, c, d in lean] + [bar((M * s, M * b, c), (M * s, M * a, d), 0.036) for s in SIDES for a, b, c, d in lean]
section += [bar((-M, M * s, z), (M, M * s, z), 0.032) for s in SIDES for z in (0.13, 1.50)] + [bar((M * s, -M, z), (M * s, M, z), 0.032) for s in SIDES for z in (0.13, 1.50)]
order = [6, *range(6), *range(7, MANY)]
floors = high(*(Z0 + STEP * i for i in order))
part("mast", "paint_yellow", section, at=floors, detail=1.8)
part("mast_pins", "metal_zinc", [cyl(0.022, 0.27, "y", (M * i, M * j, z), 8) for i in SIDES for j in SIDES for z in (STEP - 0.17,)], at=floors, detail=0.5)
part("rungs", "metal_galvanised", [box(0.04, 0.02, STEP - 0.004, (-0.45 + 0.19 * k, 0.55, STEP / 2)) for k in SIDES], [bar((-0.64, 0.55, 0.15 + 0.30 * i), (-0.26, 0.55, 0.15 + 0.30 * i), 0.013, 6) for i in range(10)], [box(0.03, 0.26, 0.04, (-0.45 + 0.19 * k, 0.67, z)) for k in SIDES for z in (1.50,)], at=floors, detail=0.7)
hatch = frame([(-0.74, -0.74), (0.74, -0.74), (0.74, 0.74), (-0.74, 0.74)], [(-0.70, 0.02), (-0.20, 0.02), (-0.20, 0.70), (-0.70, 0.70)], "z", 1.535, 1.56)
part("floors", "metal_galvanised", hatch, [box(1.44, 0.02, 0.03, (0, y, 1.522)) for y in (-0.55, -0.20)], at=high(*(Z0 + STEP * i for i in (6, 2, 4, 8, 10))), detail=0.5)
part("sign", "plastic_plate", box(0.62, 0.010, 0.42, (0, -M - 0.046, 2.66), 0.003))
part("sign_clips", "metal_zinc", [box(0.05, 0.016, 0.05, (0.2 * k, -M - 0.036, 2.50)) for k in SIDES])
part("sign_words", "paint_decal", [move(letters("TC 01", 0.15), 0, -M - 0.0525, 2.73)], [move(letters("MAX 8 T", 0.075), 0, -M - 0.0525, 2.55)])

# --- The fixed head of the mast with its platform, the slewing ring, the part that turns
part("collar", "paint_yellow", outwards(loft([[(x, y, z) for x, y in rect(2 * w, 2 * w, r=0.06, segs=2)] for z, w in ((TOP, M + 0.10), (TOP + 0.10, M + 0.10), (TOP + 0.62, 0.98), (TOP + 0.76, 0.98))])), detail=0.8)
plate = frame([(-1.45, -1.45), (1.45, -1.45), (1.45, 1.45), (-1.45, 1.45)], [(-0.975, -0.975), (0.975, -0.975), (0.975, 0.975), (-0.975, 0.975)], "z", DECK - 0.04, DECK)
part("platform", "metal_galvanised", plate, [box(2.9, 0.012, 0.12, (0, 1.45 * k, DECK + 0.04)) for k in SIDES], [box(0.012, 2.9, 0.12, (1.45 * k, 0, DECK + 0.04)) for k in SIDES], detail=0.6)
part("brackets", "paint_yellow", [move(rot(prism([(0.86, DECK - 0.50), (1.42, DECK - 0.10), (1.42, DECK - 0.04), (0.86, DECK - 0.04)], "x", x - 0.008, x + 0.008), z=90 * n)) for x in (-0.8, 0.8) for n in range(4)], detail=0.5)
fence = [rail((1.43, -1.43, DECK + z), (1.43, 1.43, DECK + z), r=0.018) for z in (0.52, 1.02)] + [bar((1.43, y, DECK), (1.43, y, DECK + 1.02), 0.018, 8) for y in (-1.43, 0)]
part("rails", "metal_galvanised", [rot(copy(m), z=90 * n) for n in range(4) for m in fence], detail=0.5)
part("slew", "metal_worn", turned([(TOP + 0.76, 0.55), (TOP + 0.76, 0.93), (TOP + 0.86, 0.93), (TOP + 0.86, 0.90), (TOP + 0.98, 0.90), (TOP + 0.98, 0.55)], 40, "z"), detail=0.6)
part("teeth", "metal_black", [move(rot(box(0.05, 0.030, 0.085), z=a), 0.945 * cos(a), 0.945 * sin(a), TOP + 0.81) for a in range(0, 360, 10)], detail=0.3)
B = TOP + 0.98
carried_by("top")
part("pivot", "paint_yellow", box(1.90, 1.90, 0.10, (0, 0, B + 0.05), 0.012, 1), [post(0.72 * i, 0.72 * j, B + 0.10, 40.72, 0.18) for i in SIDES for j in SIDES], [box(1.60, 0.14, 0.16, (0, 0.72 * j, 40.64), 0.01, 1) for j in SIDES], [box(0.14, 1.60, 0.16, (0.72 * i, 0, 40.64), 0.01, 1) for i in SIDES],
     [bar((0.72 * i, -0.72 * a, B + 0.15), (0.72 * i, 0.72 * a, 40.50), 0.045, 8) for i in SIDES for a in SIDES], [box(1.36, 0.16, 0.20, (0, 0.74 * j, J), 0.01, 1) for j in SIDES], [box(0.16, 1.36, 0.14, (0.74 * i, 0, J - 1.5), 0.01, 1) for i in SIDES], detail=0.7)
motors = [(0.48 * k, 0.46 * k) for k in SIDES]
part("motors", "paint_grey", [turned([(0, 0), (0, 0.17), (0.10, 0.17), (0.12, 0.14), (0.42, 0.14), (0.44, 0.125), (0.78, 0.125), (0.80, 0.11), (0.86, 0.11), (0.87, 0)], 22, "z", (x, y, B + 0.10)) for x, y in motors], [box(0.10, 0.12, 0.14, (x + 0.16, y, B + 0.72), 0.01) for x, y in motors])

# --- Tower head
leg = lambda i, j, z: (i * (0.72 - 0.56 * (z - 40.72) / (PEAK - 40.72)), j * (0.72 - 0.48 * (z - 40.72) / (PEAK - 40.72)), z)  # noqa: E731
levels = (40.78, 42.35, 43.90, 45.35, PEAK - 0.15)
head = [tube([leg(i, j, 40.70), leg(i, j, PEAK)], 0.060, 10) for i in SIDES for j in SIDES]
for n, (a, b) in enumerate(zip(levels, levels[1:])):
    f = 1 if n % 2 else -1
    head += [bar(leg(i, -f, a), leg(i, f, b), 0.030) for i in SIDES] + [bar(leg(-f, j, a), leg(f, j, b), 0.030) for j in SIDES]
    head += [bar(leg(i, -1, b), leg(i, 1, b), 0.028) for i in SIDES] + [bar(leg(-1, j, b), leg(1, j, b), 0.028) for j in SIDES]
part("head", "paint_yellow", head, detail=0.7)
part("crown", "paint_yellow", bevel(prism(fillet([(-0.42, PEAK - 0.26), (0.42, PEAK - 0.26), (0.42, PEAK + 0.02), (0.20, PEAK + 0.16), (-0.20, PEAK + 0.16), (-0.42, PEAK + 0.02)], 0.03, 2), "x", -0.24, 0.24), (lambda p, d: abs(d.x) < 0.1, 0.008), segs=1))
part("crown_pins", "metal_zinc", [cyl(0.045, 0.56, "x", (0, 0.30 * j, PEAK - 0.12), 16, 0.008) for j in SIDES])
a, b = leg(0, 1, 40.95), leg(0, 1, 46.4)
out = 0.16
part("head_ladder", "metal_galvanised", [bar((0.17 * k, a[1] + out, a[2]), (0.17 * k, b[1] + out, b[2]), 0.020, 6) for k in SIDES], [bar((-0.17, a[1] + (b[1] - a[1]) * t + out, a[2] + (b[2] - a[2]) * t), (0.17, a[1] + (b[1] - a[1]) * t + out, a[2] + (b[2] - a[2]) * t), 0.012, 6) for t in np.linspace(0.03, 0.97, 18)], [box(0.03, 0.18, 0.03, (0.17 * k, leg(0, 1, z)[1] + 0.085, z)) for k in SIDES for z in levels[1:4]], detail=0.5)
part("lamp_post", "metal_zinc", cyl(0.024, 1.28, "z", (0, 0, PEAK + 0.76), 12), [box(0.50, 0.04, 0.04, (0, 0, PEAK + 0.98))], [cyl(0.018, 0.40, "z", (0.23, 0, PEAK + 1.18), 10)])
red = turned([(0.045, 0), (0.045, 0.085), (0.08, 0.090), (0.18, 0.085), (0.225, 0.062), (0.235, 0)], 20, "z")
tops = [(0, 0, PEAK + 1.37), (0, TIP - 0.02, J + 0.55), (0, END + 0.02, J + 1.32)]
part("red_feet", "plastic_black", [cyl(0.075, 0.06, "z", (x, y, z + 0.02), 18, 0.008) for x, y, z in tops])
part("red", "lamp_red", [move(copy(red), *p) for p in tops])
part("wind", "plastic_black", cyl(0.030, 0.06, "z", (0.23, 0, PEAK + 1.40), 12), [move(rot(ball(0.032, (0.095, 0, 0), 8), z=120 * n), 0.23, 0, PEAK + 1.40) for n in range(3)], [move(rot(box(0.08, 0.008, 0.008, (0.045, 0, 0)), z=120 * n), 0.23, 0, PEAK + 1.40) for n in range(3)], detail=0.5)

# --- Jib: three chords and the lattice between them, in pieces of 5 m
chord = [(-0.06, -0.06), (0.06, -0.06), (0.135, -0.06), (0.135, -0.046), (0.06, -0.046), (0.06, 0.06), (-0.06, 0.06)]


def piece(n, last=False):
    k_, far = START, low_node(n)
    out = [m for m in both(prism([(HALF + u, J + v) for u, v in chord], "y", far, k_ - (0 if n == 4 or last else 0)))]
    out.append(tube([(0, top_node(0), J + H), (0, top_node(n - 1 if last else n), J + H)], 0.058, 8))
    for i in range(n):
        for k in SIDES:
            a, t, b = (HALF * k, low_node(i) - 0.03, J + 0.03), (0, top_node(i), J + H), (HALF * k, low_node(i + 1) + 0.03, J + 0.03)
            out += [bar(a, t, 0.026), bar(t, b, 0.026)]
        s = 1 if i % 2 else -1
        out += [bar((-HALF, low_node(i) - 0.06, J), (HALF, low_node(i) - 0.06, J), 0.024), bar((-HALF * s, low_node(i) - 0.10, J), (HALF * s, low_node(i + 1) - 0.02, J), 0.022)]
    return out


along_ = lambda *ns: [Matrix.Translation((0, -5 * n, 0)) for n in ns]  # noqa: E731
part("jib_y", "paint_yellow", piece(4), at=along_(2, 0, 1, 3, 4, 5), detail=0.9)
part("jib_w", "paint_white", piece(4), at=along_(6, 8), detail=0.7)
part("jib_r", "paint_red", piece(4), at=along_(7), detail=0.7)
shift = lambda ms: [move(m, 0, -5 * PARTS, 0) for m in ms]  # noqa: E731
part("tip", "paint_red", shift(piece(4, True)), bar((0, top_node(39), J + H), (HALF, TIP + 0.05, J), 0.03), bar((0, top_node(39), J + H), (-HALF, TIP + 0.05, J), 0.03), box(1.42, 0.10, 0.14, (0, TIP - 0.02, J), 0.01, 1), post(0, TIP - 0.02, J + 0.06, J + 0.56, 0.05), detail=0.7)
joints = [(HALF * k, 0, J) for k in SIDES]
part("joints", "metal_zinc", [cyl(0.020, 0.22, "x", (HALF * k, START + 0.13 * j - 5, J + 0.01), 6) for k in SIDES for j in SIDES], [cyl(0.020, 0.16, "x", (0, top_node(4) + 0.10 * j, J + H), 8) for j in SIDES], at=along_(*range(PARTS)), detail=0.4)
part("hinges", "paint_yellow", [prism(hull((-0.80, J), (START - 0.02, J), 0.105, 0.085), "x", HALF * k + s * 0.085 - 0.014, HALF * k + s * 0.085 + 0.014) for k in SIDES for s in SIDES], [prism(hull((0.80, J - 0.05), (BACK + 0.12, J - 0.05), 0.105, 0.085), "x", 0.75 * k + s * 0.085 - 0.014, 0.75 * k + s * 0.085 + 0.014) for k in SIDES for s in SIDES])
part("hinge_pins", "metal_zinc", [cyl(0.036, 0.24, "x", (HALF * k, START - 0.02, J), 14) for k in SIDES], [cyl(0.036, 0.24, "x", (0.75 * k, BACK + 0.12, J - 0.05), 14) for k in SIDES])
marks = (10, 20, 30, 40, 50)
part("marks", "plastic_plate", [box(0.006, 0.50, 0.36, (0, -y, J + H + 0.26), 0.002) for y in marks])
part("mark_feet", "metal_zinc", [box(0.014, 0.03, 0.09, (0, -y + 0.16 * s, J + H + 0.08)) for y in marks for s in SIDES])
part("mark_words", "paint_decal", [move(rot(letters(str(y), 0.24), z=90 * k), 0.0042 * k, -y, J + H + 0.27) for y in marks for k in SIDES])

# --- The bars that hold both arms from the head
ear = lambda y, z, x: prism([(y - 0.16, z), (y + 0.16, z), (y + 0.07, z + 0.24), (y - 0.07, z + 0.24)], "x", x - 0.013, x + 0.013)  # noqa: E731
part("lugs", "paint_yellow", [ear(q[1], J + H + 0.02, s * w) for q, w in ((TIES[0][1], 0.045), (TIES[2][1], 0.13)) for s in SIDES], box(0.30, 0.34, 0.03, (0, TIES[2][1][1], J + H + 0.055), 0.005, 1), [ear(10.98, J + 0.09, 0.75 * k) for k in SIDES])
part("lug_pins", "metal_zinc", [cyl(0.026, 0.46 if w > 0.2 else 0.30, "x", (0, q[1], q[2]), 12) for q, w in ((TIES[0][1], 0.1), (TIES[2][1], 0.26))], [cyl(0.028, 0.14, "x", q, 12) for _, q in HOLDS])
part("bars", "metal_galvanised", [bar(p, q, 0.030, 8) for p, q in TIES], [bar(p, q, 0.036, 8) for p, q in HOLDS], detail=0.5)
plates = []
for p, q in TIES + HOLDS:
    far = (Vector(q) - Vector(p)).length
    plates += [lay(box(0.085, 0.42, 0.12, r=0.008, segs=1), p, q, (i + 1) / (int(far / 6.2) + 1)) for i in range(int(far / 6.2))]
part("plates", "paint_yellow", plates, detail=0.5)

# --- Counter-jib: girders, deck, rails, winch, electrics, weights
part("deck", "paint_yellow", [beam("y", BACK, END, (0.75 * k, J - 0.20), 0.12, 0.30, 0.018) for k in SIDES], [beam("x", -0.742, 0.742, (y, J - 0.10), 0.09, 0.16, 0.012) for y in (1.25, 2.9, 4.5, 6.1, 7.2, 9.4, 10.8)], box(1.66, 0.10, 0.26, (0, END, J - 0.04), 0.01, 1), post(0, END + 0.02, J + 0.09, J + 1.33, 0.05),
     [bar((-0.742 * s, y0 + 0.1, J - 0.05), (0.742 * s, y1 - 0.1, J - 0.05), 0.030, 6) for s, y0, y1 in ((1, 1.25, 2.9), (-1, 2.9, 4.5), (1, 4.5, 6.1))], detail=0.7)
part("grating", "metal_galvanised", box(1.48, 9.75, 0.012, (0, 5.95, J + 0.108)), [box(1.48, 0.012, 0.026, (0, y, J + 0.116)) for y in np.arange(1.2, 10.8, 0.24)], [box(0.012, 9.75, 0.12, (0.745 * k, 5.95, J + 0.16)) for k in SIDES], detail=0.5)
yards = (1.15, 3.1, 5.05, 7.0, 8.95, 10.75)
part("rails_back", "metal_galvanised", [rail((0.80 * k, yards[0], J + 0.095), (0.80 * k, yards[0], J + 1.20), (0.80 * k, yards[-1], J + 1.20), (0.80 * k, yards[-1], J + 0.095), r=0.019) for k in SIDES], [bar((0.80 * k, yards[0], J + 0.66), (0.80 * k, yards[-1], J + 0.66), 0.016, 8) for k in SIDES], [bar((0.80 * k, y, J + 0.095), (0.80 * k, y, J + 1.19), 0.018, 8) for k in SIDES for y in yards[1:-1]], detail=0.5)
W, WZ = 8.30, J + 0.62
part("winch_frame", "paint_dark", [beam("x", -0.66, 0.66, (W + s * 0.55, J + 0.13), 0.10, 0.12, 0.012) for s in SIDES], [prism(fillet([(W - 0.62, J + 0.25), (W + 0.62, J + 0.25), (W + 0.30, WZ + 0.24), (W - 0.30, WZ + 0.24)], 0.05, 3), "x", 0.42 * k - 0.018, 0.42 * k + 0.018) for k in SIDES])
part("drum", "metal_worn", cyl(0.232, 0.79, "x", (0, W, WZ), 26), [cyl(0.335, 0.022, "x", (0.375 * k, W, WZ), 30) for k in SIDES], cyl(0.05, 0.98, "x", (0, W, WZ), 14), detail=0.6)
part("wraps", "metal_zinc", outwards(turned([(-0.355 + 0.71 * i / 24, 0.235 + (0.022 if i % 2 else 0.006)) for i in range(25)] + [(0.355, 0.230), (-0.355, 0.230)], 16, "x", (0, W, WZ))), detail=0.5)
part("winch", "paint_grey", bevel(box(0.17, 0.46, 0.50, (0.53, W + 0.02, WZ - 0.03)), (lambda p, d: True, 0.03), segs=2), turned([(0, 0), (0, 0.15), (0.06, 0.16), (0.46, 0.16), (0.48, 0.14), (0.60, 0.14), (0.61, 0)], 24, "y", (0.53, W + 0.25, WZ - 0.03)), box(0.14, 0.18, 0.10, (0.53, W + 0.52, WZ + 0.17), 0.01), [box(0.20, 0.06, 0.24, (0.53, W + 0.25 + d, WZ - 0.25)) for d in (0.14, 0.40)])
part("electrics", "paint_grey", cut(bevel(box(0.46, 1.50, 1.62, (-0.47, 3.85, J + 0.936)), (lambda p, d: True, 0.014), segs=2), [ring(rect(0.70, 1.50, (3.85 + 0.36 * s, J + 0.96), 0.02), 0.006, "x", -0.246, -0.1) for s in SIDES]), bevel(box(0.54, 1.58, 0.03, (-0.47, 3.85, J + 1.760)), (lambda p, d: True, 0.008), segs=1))
part("electrics_bits", "plastic_black", [box(0.022, 0.045, 0.16, (-0.229, 3.85 + 0.08 * s, J + 0.95), 0.006) for s in SIDES], [box(0.012, 0.34, 0.016, (-0.236, 3.85 + 0.36 * s, J + 0.42 + 0.034 * i)) for s in SIDES for i in range(6)])
ears = [(-0.60, J - 2.55), (0.60, J - 2.55), (0.60, J + 0.098), (0.84, J + 0.098), (0.84, J + 0.42), (-0.84, J + 0.42), (-0.84, J + 0.098), (-0.60, J + 0.098)]
tile = pillow(fillet(ears, 0.03, 2), "y", 0, 0.425, 0.014, 1)
# The first one is painted apart: what its twins hide between them, it shows.
part("weight_front", "concrete_grey", move(copy(tile), 0, 11.16, 0), detail=0.8)
part("weights", "concrete_grey", tile, at=[Matrix.Translation((0, 11.16 + 0.430 * i, 0)) for i in (4, 1, 2, 3)], detail=0.8)
part("weight_mark", "stripe_red_white", box(1.10, 0.006, 0.34, (0, 11.16 + 0.430 * 4 + 0.428, J - 1.15)))

# --- Ropes, the sheaves at the foot of the jib, the trolley and the hook
part("sheaves", "metal_worn", [turned([(-0.030, 0), (-0.030, r), (-0.014, r), (0, r - 0.024), (0.014, r), (0.030, r), (0.030, 0)], 22, "x", (0, y, z)) for y, z, r in ((0.10, J + 0.20, 0.19), (-0.26, J - 0.02, 0.19))], [turned([(-0.030, 0), (-0.030, 0.17), (-0.014, 0.17), (0, 0.146), (0.014, 0.17), (0.030, 0.17), (0.030, 0)], 20, "x", (0, TROLLEY + 0.39 * s, J - 0.39)) for s in SIDES], detail=0.6)
part("sheave_plates", "paint_yellow", [prism(hull((0.10, J + 0.20), (-0.26, J - 0.02), 0.13, 0.13), "x", 0.052 * k - 0.008, 0.052 * k + 0.008) for k in SIDES], [box(0.118, 0.40, 0.04, (0, -0.50, J + 0.085), 0.004, 1)])
part("sheave_pins", "metal_zinc", [cyl(0.030, 0.15, "x", (0, y, z), 12) for y, z in ((0.10, J + 0.20), (-0.26, J - 0.02))])
R_ = J - 0.02 - 0.180
part("ropes", "metal_black", tube([(0, W - 0.18, WZ + 0.18), (0, 0.18, J + 0.365), (0, 0.02, J + 0.345), (0, -0.075, J + 0.22), (0, -0.085, J), (0, -0.15, J - 0.15), (0, -0.27, R_), (0, TIP + 0.12, R_)], 0.011, 6), tube([(0.30, START - 0.1, J - 0.047), (0.30, TIP + 0.10, J - 0.047)], 0.007, 5), detail=0.3)
part("anchor", "metal_black", box(0.10, 0.12, 0.20, (0, TIP + 0.06, J - 0.15), 0.01, 1), [box(0.05, 0.10, 0.12, (0.30, y, J - 0.06), 0.006, 1) for y in (TIP + 0.06, START - 0.08)], detail=0.4)
carried_by("trolley")
part("trolley", "paint_yellow", [prism(fillet([(TROLLEY - 0.80, J + 0.14), (TROLLEY - 0.80, J - 0.20), (TROLLEY - 0.52, J - 0.50), (TROLLEY + 0.52, J - 0.50), (TROLLEY + 0.80, J - 0.20), (TROLLEY + 0.80, J + 0.14)], 0.05, 2), "x", 0.815 * k - 0.010, 0.815 * k + 0.010) for k in SIDES], [box(1.62, 0.10, 0.09, (0, TROLLEY + 0.66 * s, J - 0.125), 0.008, 1) for s in SIDES], [prism(fillet([(TROLLEY - 0.62, J - 0.23), (TROLLEY - 0.50, J - 0.47), (TROLLEY + 0.50, J - 0.47), (TROLLEY + 0.62, J - 0.23)], 0.03, 2), "x", 0.060 * k - 0.008, 0.060 * k + 0.008) for k in SIDES])
part("trolley_pins", "metal_zinc", [cyl(0.026, 1.66, "x", (0, TROLLEY + 0.39 * s, J - 0.39), 12) for s in SIDES], [cyl(0.018, 0.10, "x", (0.79 * k, TROLLEY + 0.62 * s, J + 0.028), 8) for k in SIDES for s in SIDES], detail=0.5)
part("trolley_wheels", "metal_worn", [cyl(0.072, 0.045, "x", (0.758 * k, TROLLEY + 0.62 * s, J + 0.028), 18, 0.006) for k in SIDES for s in SIDES], detail=0.5)
cage = [(0.90, TROLLEY - 0.45), (1.60, TROLLEY - 0.45), (1.60, TROLLEY + 0.45), (0.90, TROLLEY + 0.45)]
part("basket", "metal_galvanised", box(0.72, 0.92, 0.02, (1.25, TROLLEY, J - 1.20)), [tube([(*p, J - 1.20 + z) for p in cage] + [(*cage[0], J - 1.20 + z)], 0.014, 6) for z in (0.55, 1.08)], [bar((*p, J - 1.20), (*p, J - 0.11), 0.016, 6) for p in cage], [bar((0.905, TROLLEY + 0.45 * s, J - 0.13), (0.82, TROLLEY + 0.45 * s, J - 0.13), 0.020, 6) for s in SIDES], detail=0.5)
carried_by("hook")
part("falls", "metal_black", [bar((0, TROLLEY + 0.22 * s, J - 0.40), (0, TROLLEY + 0.22 * s, HOOK + 0.30), 0.011, 6) for s in SIDES], detail=0.3)
hy, hz = TROLLEY, HOOK
part("hook_sheave", "metal_worn", turned([(-0.034, 0), (-0.034, 0.235), (-0.014, 0.235), (0, 0.210), (0.014, 0.235), (0.034, 0.235), (0.034, 0)], 26, "x", (0, hy, hz + 0.30)), detail=0.6)
part("hook_block", "paint_yellow", [bevel(prism(fillet([(hy - 0.27, hz + 0.36), (hy - 0.15, hz - 0.12), (hy + 0.15, hz - 0.12), (hy + 0.27, hz + 0.36), (hy + 0.16, hz + 0.60), (hy - 0.16, hz + 0.60)], 0.07, 4), "x", 0.075 * k - 0.030, 0.075 * k + 0.030), (lambda p, d: abs(d.x) < 0.3, 0.008), segs=1) for k in SIDES], box(0.24, 0.20, 0.12, (0, hy, hz - 0.10), 0.015))
part("hook_pin", "metal_zinc", cyl(0.045, 0.26, "x", (0, hy, hz + 0.30), 16, 0.008))
part("hook_mark", "stripe_yellow_black", [box(0.004, 0.22, 0.16, (0.107 * k, hy, hz + 0.08)) for k in SIDES])
curl = [(hy, hz - 0.13), (hy, hz - 0.33)] + [(hy + 0.15 * sin(a), hz - 0.50 + 0.15 * cos(a)) for a in np.linspace(20, 290, 12)]
rings = []
for i, (y, z) in enumerate(curl):
    (y0, z0), (y1, z1) = curl[max(i - 1, 0)], curl[min(i + 1, len(curl) - 1)]
    far, r = math.hypot(y1 - y0, z1 - z0), 0.045 * (1.0 - 0.45 * max(0, (i - 9) / 4))
    rings.append([(r * cos(t), y + r * sin(t) * (z1 - z0) / far, z - r * sin(t) * (y1 - y0) / far) for t in range(0, 360, 36)])
part("hook", "metal_worn", outwards(loft(rings)))

# --- The drive of the trolley, inside the foot of the jib
carried_by("top")
part("drive", "paint_grey", turned([(0, 0), (0, 0.10), (0.30, 0.10), (0.31, 0)], 18, "x", (-0.36, -4.27, J + 0.19)), box(0.10, 0.22, 0.24, (-0.02, -4.27, J + 0.15), 0.015), box(0.70, 0.36, 0.02, (0, -4.27, J + 0.027)), detail=0.5)
part("drive_drum", "metal_worn", cyl(0.085, 0.26, "x", (0.16, -4.27, J + 0.19), 18), [cyl(0.125, 0.014, "x", (x, -4.27, J + 0.19), 20) for x in (0.04, 0.29)], detail=0.5)

# --- Operator's cab, hung beside the foot of the jib
CX, X0, X1 = 1.60, 0.96, 2.24


def how(x, y, z):
    a = np.abs(x - CX) / 0.64
    return x, y + 0.07 * a ** 2.6 * smooth(y, -1.3, -2.1), z - 0.03 * a ** 2 * smooth(z, 40.1, 40.36)


bend = Bend(how, x=(1.15, CX, 2.05), y=steps(-2.1, -1.3, 0.3), z=(40.15,))
side = fillet([(-0.10, 38.22, 0.05), (-1.42, 38.22, 0.10), (-2.02, 38.88, 0.15), (-2.10, 39.55, 0.3), (-1.93, 40.30, 0.16), (-1.0, 40.37, 0.5), (-0.10, 40.34, 0.06)], segs=4)
cabin("paint_white", side, X0, X1, bend, front=(rect(1.10, 1.16, (CX, 39.52), 0.08), rect(1.10, 0.48, (CX, 38.58), 0.06)), back=(rect(0.62, 0.90, (CX - 0.15, 39.72), 0.06),), left=(fillet([(-0.28, 39.02, 0.06), (-1.96, 39.02, 0.08), (-2.00, 39.55, 0.2), (-1.84, 40.16, 0.12), (-0.28, 40.16, 0.06)], segs=3),), right=(fillet([(-1.10, 39.02, 0.06), (-1.96, 39.02, 0.08), (-2.00, 39.55, 0.2), (-1.84, 40.16, 0.12), (-1.10, 40.16, 0.06)], segs=3),), detail=0.8)
part("cab_mount", "paint_yellow", [beam("x", 0.80, 2.20, (y, B + 0.10), 0.10, 0.150, 0.012) for y in (-0.40, -0.75)], [box(0.24, 0.10, 0.14, (0.87, y, 40.2), 0.01, 1) for y in (-0.40,)], detail=0.6)
part("cab_floor", "plastic_dash", bend(box(1.17, 1.20, 0.03, (CX, -0.80, 38.29)), fine=False), detail=0.3)
soft, stand = seat(CX, -0.78, 38.86)
part("seat", "fabric_seat", soft, detail=0.3)
part("seat_base", "plastic_black", stand, box(0.30, 0.30, 0.40, (CX, -0.78, 38.49)), [bevel(box(0.16, 0.50, 0.34, (CX + 0.37 * k, -0.86, 38.80)), (lambda p, d: True, 0.025), segs=1) for k in SIDES], [box(0.10, 0.10, 0.34, (CX + 0.37 * k, -0.80, 38.47)) for k in SIDES], [tube([(CX + 0.37 * k, -1.02, 38.96), (CX + 0.37 * k, -1.04, 39.12)], 0.016, 8) for k in SIDES], detail=0.3)
part("cab_rail", "metal_galvanised", box(1.30, 0.80, 0.02, (CX, 0.34, B + 0.245)), [beam("x", 0.80, 2.20, (0.55, B + 0.10), 0.08, 0.134, 0.012)], rail((2.22, 0.0, B + 0.25), (2.22, 0.0, B + 1.30), (2.22, 0.71, B + 1.30), (2.22, 0.71, B + 0.25), r=0.018), rail((2.22, 0.71, B + 1.25), (1.02, 0.71, B + 1.25), (1.02, 0.71, B + 0.25), r=0.018), detail=0.4)
lamps = [work_lamp(0.80 * k, -1.03, B + 0.17, 1, 38) for k in SIDES]
part("work_lamps", "plastic_black", [m for m, _ in lamps], [box(0.03, 0.06, 0.12, (0.80 * k, -0.975, B + 0.11)) for k in SIDES])
part("work_lens", "lamp_head", [m for _, m in lamps])
save()
