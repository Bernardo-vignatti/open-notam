"""The body of a tipper on the 6x4 lorry, and what is in it: of the one that is loaded, and of the one that tips. Metres, Z up, it drives to -Y."""
from lorry import *
from moves import about, carried, grown, moving, on, slid, smoothly

FRONT, REAR = -1.24, 4.02
HOLD = fillet([(-0.85, 1.215, 0.10), (0.85, 1.215, 0.10), (1.117, 1.51, 0.12), (1.162, 2.60), (-1.162, 2.60), (-1.117, 1.51, 0.12)], segs=4)  # the inside, across


# --- How it is filled and emptied. The simulator never sees this as it is here: which part of it goes when is in src/shared/notam/acts.ts
HINGE, TOP, LIP = (0, 4.00, 1.04), (0, 4.19, 2.515), (0, 4.02, 1.225)   # the body turns behind, and the gate above, and what it carries leaves at the edge
MIDDLE = (0, 1.44, 1.22)                                                # where a heap in it starts
FOOT, HEAD = (0.60, 1.066), (-0.75, 1.070)                              # its two rams, seen from the side: on the chassis, and under the body
STAGES, RUNS = 2, 3                                                     # what a ram has inside, and lumps on their way down
MOVES = dict(body=(None, HINGE), gate=("body", TOP), load=("body", LIP), ram=(None, (0, *FOOT))) | {f"stage{i}": ("ram", (0, *FOOT)) for i in range(1, STAGES + 1)} | {f"run{k}": (None, LIP) for k in range(RUNS)}


def running(t, k, body, strong, each=1.0):
    """A lump slides along the floor of the body, and then falls behind it."""
    s = (t / each + k / RUNS) % 1
    if strong < 0.05 or s > 0.97:
        return slid(z=-4) @ grown(LIP, 0.02)
    slide, edge = 0.60, 0.55                                            # metres along the floor, and how much of the time that takes
    if s < edge:
        return body @ slid(y=-slide * (1 - (s / edge) ** 1.6)) @ grown(LIP, strong * (0.55 + 0.45 * s / edge))
    fall = (s - edge) / (1 - edge)
    return slid(y=0.16 * fall, z=-0.42 * fall ** 1.7) @ body @ grown(LIP, strong)


def tipping(t, a, left, about_=LIP, strong=0.0):
    """Where everything is with the body a degrees up. left: how much of its load there is, a heap with its foot at about_. strong: how much of it runs out."""
    body = about(HINGE, "X", -a)
    head = on(body, HEAD)
    ram = carried(FOOT, HEAD, FOOT, head)
    more, long = (math.dist(FOOT, head) - math.dist(FOOT, HEAD)) / STAGES, math.dist(FOOT, HEAD)
    here = dict(body=body, gate=body @ about(TOP, "X", 0.92 * a + 20 * strong), load=body @ grown(about_, left), ram=ram)
    here |= {f"stage{i}": ram @ slid(y=(HEAD[0] - FOOT[0]) / long * more * i, z=(HEAD[1] - FOOT[1]) / long * more * i) for i in range(1, STAGES + 1)}
    return here | {f"run{k}": running(t, k, body, strong) for k in range(RUNS)}


def tips(wheels=None):
    """It gets three buckets in the first 10 seconds. In the 20 after that its body goes up, all of it runs out, and the body comes down empty."""
    every, wheels = 30, wheels or rolling()
    angle = smoothly(every, (0, 0), (11, 0), (18, 36), (23.5, 38), (29.4, 0))
    full = smoothly(every, (0, 0.02), (3.3, 0.60), (6.6, 0.82), (10, 1.0), (14.8, 1.0), (22.5, 0.02))

    def pose(t):
        a, left = angle(t)[0], full(t)[0]
        return tipping(t, a, left, MIDDLE if t < 12 else LIP, float(smooth(np.float64(a), 20, 27)) * (left > 0.06) * (t < 23.5))

    if not LOD:
        # The walls of an empty body do not keep the shadow of its load.
        moving(every, MOVES | wheels, pose, spins=[*wheels, "load"], under=[f"run{k}" for k in range(RUNS)])


def runs(look, wide=0.66):
    """What runs out."""
    random.seed(12)
    for k in range(RUNS):
        far_ = wide + 0.05 * k
        ridge = mound(lambda x, y: 0.15 * max(0.0, 1 - (abs(x) / far_) ** 2.4) * max(0.0, 1 - ((y + 0.16) / 0.22) ** 2) ** 0.7 + 0.5 * rough(x, y, 20 + k) + 0.004, np.linspace(-far_, far_, 20), np.linspace(-0.38, 0.06, 8), 0.0)  # noqa: B023
        lumps = [move(ball(random.uniform(0.02, 0.05), segs=6), random.uniform(-far_, far_), random.uniform(-0.40, 0.10), random.uniform(0.02, 0.15)) for _ in range(13)]
        place = lambda *many: [move(m, 0, LIP[1], LIP[2]) for m in each(many)]  # noqa: E731
        part(f"runs{k}", look, place(outwards(ridge)), sharp=70, moves=f"run{k}", detail=0.5)
        part(f"run_lumps{k}", look, place(*lumps), sharp=20, moves=f"run{k}", detail=0.4)


def tipper_far(what="earth_rubble", load_on=None):
    """From far away: the body, and its load."""
    hull = [(-0.86, 1.20), (0.86, 1.20), (1.16, 1.50), (1.23, 2.46), (-1.23, 2.46), (-1.16, 1.50)]
    if LOD == 2:
        inner = [(-0.84, 1.24), (0.84, 1.24), (1.11, 1.52), (1.16, 2.60), (-1.16, 2.60), (-1.11, 1.52)]
        part("body", "paint_orange", cut(prism(hull, "y", -1.26, 4.20), prism(inner, "y", -1.20, 4.13)), [prism([(k * 0.86, 1.14), (k * 0.92, 1.14), (k * 1.215, 1.475), (k * 1.262, 2.40), (k * 1.18, 2.40), (k * 1.13, 1.50)], "y", y - 0.06, y + 0.06) for k in SIDES for y in (-1.10, -0.28, 0.54, 1.36, 2.18, 3.00, 3.82)],
             [box(0.12, 5.35, 0.12, (1.215 * k, 1.44, 2.42)) for k in SIDES], prism([(-1.26, 2.40), (-1.32, 3.02), (-1.96, 3.13), (-1.955, 3.18), (-1.26, 3.05), (-1.20, 2.40)], "x", -1.18, 1.18))
        part("load", what, outwards(loft([[(x, y, z) for x, z in ((-1.14, 1.9), (-1.14, 2.10 + 0.0 * h), (-0.75, 2.15 + 0.62 * h), (0, 2.15 + 0.68 * h), (0.75, 2.12 + 0.60 * h), (1.14, 2.10), (1.14, 1.9))] for y, h in ((-1.19, 0.15), (-0.2, 0.75), (0.9, 1.0), (2.2, 0.95), (3.2, 0.6), (4.10, 0.1))])), moves=load_on)
    else:
        part("body", "paint_orange", outwards(loft([[(x, y, z) for x, z in ((-0.9, 1.15), (0.9, 1.15), (1.25, 2.46), (-1.25, 2.46))] for y in (-1.25, 4.15)])))
        part("load", what, prism([(-1.0, 2.44), (0.4, 2.76), (2.4, 2.76), (3.9, 2.44)], "x", -0.95, 0.95), moves=load_on)


def tipper(gate_on=None, roll_on=None):
    """Folded sheet that leans out, pressed ribs, top rail, canopy over the cab, and the gate. gate_on: the joint that one swings on. roll_on: the joint of the rolled up tarp on its side."""
    section = lambda d=0.0: fillet([(-0.86 + d * 0.5, 1.20 + d), (0.86 - d * 0.5, 1.20 + d), (1.135 - d, 1.50 + d * 0.4, 0.10), (1.175 - d, 2.42), (-1.175 + d, 2.42), (-1.135 + d, 1.50 + d * 0.4, 0.10)], segs=4)  # noqa: E731
    leaning = lambda y0, y1: prism([(y0, 1.0), (y1, 1.0), (y1 + 0.16, 2.8), (y0, 2.8)], "x", -2, 2)  # noqa: E731
    sheet = cut(common(prism(section(), "y", FRONT, REAR + 0.3), leaning(FRONT, REAR)), prism(HOLD, "y", FRONT + 0.02, REAR + 1))
    part("body", "paint_orange", sheet, detail=2.0)
    rib = lambda k: [(k * 0.78, 1.135), (k * 0.90, 1.135), (k * 1.205, 1.475), (k * 1.250, 2.36), (k * 1.170, 2.36), (k * 1.130, 1.505), (k * 0.86, 1.205), (k * 0.78, 1.205)]  # noqa: E731
    ribs = []
    for k in SIDES:
        for y in (-1.10, -0.28, 0.54, 1.36, 2.18, 3.00, 3.82):
            ribs.append(bevel(prism(rib(k), "y", y - 0.065, y + 0.065), (lambda p, d: abs(d.y) < 0.5 and abs(p.x) > 0.8 and (abs(p.x) > 1.19 or p.z < 1.5), 0.026), segs=2))
    part("ribs", "paint_orange", ribs)
    part("top_rail", "paint_orange", [bevel(prism([(FRONT, 2.36), (REAR + 0.09, 2.36), (REAR + 0.10, 2.48), (FRONT, 2.48)], "x", k * 1.155, k * 1.275), (lambda p, d: True, 0.014), segs=2) for k in SIDES])
    part("bed_beams", "metal_black", [box(0.10, 5.20, 0.165, (0.42 * k, 1.40, 1.110)) for k in SIDES] + [box(1.62, 0.07, 0.05, (0, y, 1.175)) for y in np.arange(-1.0, 3.9, 0.44)], detail=0.4)
    head_sheet = [(FRONT - 0.02, 2.40), (-1.30, 3.02, 0.05), (-1.96, 3.145), (-1.955, 3.170), (-1.275, 3.045, 0.05), (FRONT + 0.012, 2.40)]
    part("canopy", "paint_orange", [prism(fillet(head_sheet, segs=3), "x", -1.16, 1.16)] + [bevel(prism([(FRONT - 0.09, 1.30), (FRONT - 0.09, 2.38), (-1.385, 3.00), (-1.95, 3.107), (-1.955, 3.150), (-1.30, 3.028), (FRONT - 0.012, 2.40), (FRONT - 0.002, 1.30)], "x", x - 0.045, x + 0.045), (lambda p, d: abs(d.x) < 0.5 and p.y < FRONT - 0.05, 0.012), segs=1) for x in (-0.98, -0.36, 0.36, 0.98)] + [prism([(FRONT - 0.01, 2.42), (-1.285, 3.03), (-1.95, 3.15), (-1.95, 3.10), (-1.42, 2.62), (-1.33, 2.42)], "x", k * 1.150, k * 1.165) for k in SIDES] + [bevel(box(2.40, 0.06, 0.07, (0, -1.965, 3.155)), (lambda p, d: True, 0.012), segs=2)], detail=1.4)
    lean = lambda z: REAR + 0.16 * (z - 1.0) / 1.8  # noqa: E731
    gate_skin = [(lean(1.21) + 0.004, 1.21), (lean(2.41) + 0.004, 2.41), (lean(2.41) + 0.030, 2.41), (lean(1.21) + 0.030, 1.21)]
    gate = common(prism(gate_skin, "x", -1.3, 1.3), prism(section(-0.004), "y", 3, 6))
    bar_y = lambda z, d: lean(z) + d  # noqa: E731
    upright = lambda x: bevel(prism([(bar_y(1.24, 0.026), 1.24), (bar_y(2.40, 0.026), 2.40), (bar_y(2.40, 0.095), 2.40), (bar_y(1.24, 0.095), 1.24)], "x", x - 0.05, x + 0.05), (lambda p, d: p.y > lean(p.z) + 0.05, 0.016), segs=2)  # noqa: E731
    across = lambda z, h, w: bevel(prism([(bar_y(z - h, 0.026), z - h), (bar_y(z + h, 0.026), z + h), (bar_y(z + h, 0.085), z + h), (bar_y(z - h, 0.085), z - h)], "x", -w, w), (lambda p, d: p.y > lean(p.z) + 0.05, 0.014), segs=2)  # noqa: E731
    part("gate", "paint_orange", [gate] + [upright(x) for x in (-0.42, 0.42)] + [across(2.36, 0.055, 1.165), across(1.27, 0.050, 0.88), across(1.80, 0.040, 1.135)], detail=1.4, moves=gate_on)
    part("gate_pins", "metal_zinc", [cyl(0.032, 0.17, "x", (1.215 * k, lean(2.45) + 0.05, 2.515), 16) for k in SIDES] + [box(0.055, 0.20, 0.12, (1.235 * k, lean(2.45) - 0.02, 2.51), 0.012) for k in SIDES] + [box(0.035, 0.14, 0.14, (1.155 * k, lean(2.45) + 0.055, 2.46), 0.010) for k in SIDES] + [box(0.05, 0.22, 0.05, (0.92 * k, lean(1.2) + 0.02, 1.215), 0.010) for k in SIDES])
    part("tarp", "fabric_tarp", [cyl(0.055, 5.10, "y", (1.215, 1.40, 2.535), 12)] + [torus(0.056, 0.007, (1.215, y, 2.535), "y", 12, 4) for y in (-0.7, 0.7, 2.1, 3.5)], detail=0.6, moves=roll_on)


ROLL = (1.215, 1.40, 2.535)  # where the tarp waits, rolled up
SPAN = [(1.215, 2.535), (1.06, 2.700), (0.86, 2.845), (0.60, 2.950), (0.30, 3.005), (0.0, 3.020), (-0.30, 3.005), (-0.60, 2.950), (-0.86, 2.845), (-1.06, 2.700), (-1.215, 2.545)]  # its way over the load


def spanned(u):
    """A point of that way, u from 0 to 1, and how far along it that is in metres."""
    long = np.concatenate([[0], np.cumsum([math.dist(a, b) for a, b in zip(SPAN, SPAN[1:])])])
    s = u * long[-1]
    return float(np.interp(s, long, [p[0] for p in SPAN])), float(np.interp(s, long, [p[1] for p in SPAN])), s


def cover(on):
    """The tarp over the load, tight on its bows and a little slack between them. scripts/hands.ts rolls it out."""
    ys = np.linspace(-1.20, 4.00, 27)
    bow = lambda y: abs(math.sin((y + 1.20) / 5.20 * 5 * math.pi))  # noqa: E731
    rows = []
    for u in np.linspace(0, 1, 13):
        x, z, _ = spanned(u)
        slack = math.sin(u * math.pi) ** 0.5
        top = [Vector((x, y, z - 0.030 * bow(y) * slack + 0.008 * noise.noise(Vector((x * 2.2, y * 1.7, 3))) * slack)) for y in ys]
        rows.append([tuple(v) for v in top] + [tuple(v - Vector((0, 0, 0.006))) for v in reversed(top)])
    part("cover", "fabric_tarp", outwards(loft(rows)), sharp=40, moves=on)


def rams():
    """Two rams that grow out of one another, flat between the rails until they lift."""
    lying = lambda r, a, b, edge=0.006: [cyl(r, abs(b - a), "y", (0.21 * k, (a + b) / 2, 1.068), 18, edge) for k in SIDES]  # noqa: E731
    part("ram", "paint_dark", lying(0.064, 0.60, -0.60), moves="ram")
    part("stage1", "chrome_rod", lying(0.052, 0.50, -0.66), moves="stage1")
    part("stage2", "chrome_rod", lying(0.040, 0.44, -0.75), moves="stage2")
    part("ram_ears", "metal_black", [box(0.60, 0.15, 0.09, (0, 0.665, 1.035), 0.01)], moves="")
    part("ram_heads", "metal_black", [box(0.60, 0.07, 0.05, (0, -0.76, 1.120), 0.01)], moves="body")


def heaped(what="earth_rubble", stones_of="earth_stone", count=48, hold=HOLD):
    """A heap that slides down to the walls and to the gate, where it runs out, with stones of every size. hold: the inside of the body."""
    random.seed(7)
    nx, ny = 27, 58

    def heap(x, y):
        u, v = abs(x) / 1.15, (y - (FRONT + 0.03)) / (REAR + 0.10 - FRONT)
        ends = min(1, v / 0.30, (1 - v) / 0.24)
        base = 2.06 + 0.62 * max(0, ends) ** 0.8 * (1 - 0.62 * u ** 1.7) + 0.12 * math.sin(y * 2.1 + 0.6) * (1 - u)
        p = Vector((x, y, 0))
        return base + 0.10 * noise.fractal(p * 1.6, 1, 2, 3) + 0.045 * abs(noise.fractal(p * 6.5 + Vector((3, 1, 0)), 1, 2, 3)) + 0.018 * noise.noise(p * 21) - 0.86 * float(smooth(np.float64(y), 2.2, 4.0))

    xs, ys = np.linspace(-1.150, 1.150, nx), np.linspace(FRONT + 0.021, REAR + 0.075, ny)
    ground = [(x, y, heap(x, y)) for y in ys for x in xs]
    n = nx * ny
    faces = [[j * nx + i, j * nx + i + 1, (j + 1) * nx + i + 1, (j + 1) * nx + i] for j in range(ny - 1) for i in range(nx - 1)]
    rim = [i for i in range(nx)] + [j * nx + nx - 1 for j in range(1, ny)] + [(ny - 1) * nx + i for i in range(nx - 2, -1, -1)] + [j * nx for j in range(ny - 2, 0, -1)]
    load = mesh(ground + [(ground[i][0], ground[i][1], 1.10) for i in rim], faces + [[rim[a], rim[(a + 1) % len(rim)], n + (a + 1) % len(rim), n + a] for a in range(len(rim))] + [[n + a for a in range(len(rim))]])
    load = common(outwards(load), prism(offset(hold, -0.003), "y", FRONT + 0.021, REAR + 0.03))
    part("load", what, outwards(load), sharp=70)
    top = BVHTree.FromPolygons([v.co for v in load.vertices], [p.vertices for p in load.polygons])
    stones = []
    for i in range(count):
        x, y = random.uniform(-1.02, 1.02), random.uniform(FRONT + 0.15, REAR - 0.05)
        size = 0.025 + 0.085 * random.random() ** 2.6
        b = bmesh.new()
        bmesh.ops.create_icosphere(b, subdivisions=1, radius=size)
        for v in b.verts:
            v.co *= 0.72 + 0.5 * random.random()
        m = bpy.data.meshes.new("m")
        b.to_mesh(m)
        b.free()
        m.transform(Matrix.Diagonal((1, random.uniform(0.6, 1), random.uniform(0.5, 0.85), 1)))
        stones.append(move(rot(m, random.uniform(0, 360), random.uniform(0, 360)), x, y, top.ray_cast(Vector((x, y, 9)), Vector((0, 0, -1)))[0].z + size * 0.12))
    part("stones", stones_of, stones, sharp=20, detail=0.6)
