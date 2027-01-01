# texture: 4096
# Construction tipper, 6x4, day cab over the engine, with a heap of rubble. Metres, Z up, it drives to -Y.
# joined: tread tyre, lamp_cover lamp_box, lamp_back lamp_box, frame frame, wheel wheel, disc disc, mirrors mirrors, fenders cab, dash wheel, door_bars panes, frame ram_foot, frame drum_r, frame drum, drum_r rim_in, stones stones, stones load, mirror_arms visor, springs springs, silencer silencer_arms, side_guard_arms side_guard_arms
from lorry import *

if LOD:
    far(black=[box(0.55, 0.64, 0.55, (-0.95, -1.12, 0.76)), box(0.25, 0.70, 0.52, (-0.86, -0.28, 0.76)), box(0.24, 0.20, 1.75, (0.86, -1.53, 2.05))], frame=[box(0.94, 5.2, 0.16, (0, 1.40, 1.12))])
    hull = [(-0.86, 1.20), (0.86, 1.20), (1.16, 1.50), (1.23, 2.46), (-1.23, 2.46), (-1.16, 1.50)]
    if LOD == 2:
        inner = [(-0.84, 1.24), (0.84, 1.24), (1.11, 1.52), (1.16, 2.60), (-1.16, 2.60), (-1.11, 1.52)]
        part("body", "paint_orange", cut(prism(hull, "y", -1.26, 4.20), prism(inner, "y", -1.20, 4.13)), [prism([(k * 0.86, 1.14), (k * 0.92, 1.14), (k * 1.215, 1.475), (k * 1.262, 2.40), (k * 1.18, 2.40), (k * 1.13, 1.50)], "y", y - 0.06, y + 0.06) for k in SIDES for y in (-1.10, -0.28, 0.54, 1.36, 2.18, 3.00, 3.82)],
             [box(0.12, 5.35, 0.12, (1.215 * k, 1.44, 2.42)) for k in SIDES], prism([(-1.26, 2.40), (-1.32, 3.02), (-1.96, 3.13), (-1.955, 3.18), (-1.26, 3.05), (-1.20, 2.40)], "x", -1.18, 1.18))
        part("load", "earth_rubble", outwards(loft([[(x, y, z) for x, z in ((-1.14, 1.9), (-1.14, 2.10 + 0.0 * h), (-0.75, 2.15 + 0.62 * h), (0, 2.15 + 0.68 * h), (0.75, 2.12 + 0.60 * h), (1.14, 2.10), (1.14, 1.9))] for y, h in ((-1.19, 0.15), (-0.2, 0.75), (0.9, 1.0), (2.2, 0.95), (3.2, 0.6), (4.10, 0.1))])))
    else:
        part("body", "paint_orange", outwards(loft([[(x, y, z) for x, z in ((-0.9, 1.15), (0.9, 1.15), (1.25, 2.46), (-1.25, 2.46))] for y in (-1.25, 4.15)])))
        part("load", "earth_rubble", prism([(-1.0, 2.44), (0.4, 2.76), (2.4, 2.76), (3.9, 2.44)], "x", -0.95, 0.95))
    save()

cab()
chassis()
left_side()
stack()
side_guard()

# --- Tipper body: folded sheet that leans out, pressed ribs, top rail, canopy over the cab
FRONT, REAR = -1.24, 4.02
section = lambda d=0.0: fillet([(-0.86 + d * 0.5, 1.20 + d), (0.86 - d * 0.5, 1.20 + d), (1.135 - d, 1.50 + d * 0.4, 0.10), (1.175 - d, 2.42), (-1.175 + d, 2.42), (-1.135 + d, 1.50 + d * 0.4, 0.10)], segs=4)  # noqa: E731
hopper = fillet([(-0.85, 1.215, 0.10), (0.85, 1.215, 0.10), (1.117, 1.51, 0.12), (1.162, 2.60), (-1.162, 2.60), (-1.117, 1.51, 0.12)], segs=4)
leaning = lambda y0, y1: prism([(y0, 1.0), (y1, 1.0), (y1 + 0.16, 2.8), (y0, 2.8)], "x", -2, 2)  # noqa: E731
sheet = cut(common(prism(section(), "y", FRONT, REAR + 0.3), leaning(FRONT, REAR)), prism(hopper, "y", FRONT + 0.02, REAR + 1))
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
part("gate", "paint_orange", [gate] + [upright(x) for x in (-0.42, 0.42)] + [across(2.36, 0.055, 1.165), across(1.27, 0.050, 0.88), across(1.80, 0.040, 1.135)], detail=1.4)
part("gate_pins", "metal_zinc", [cyl(0.032, 0.17, "x", (1.215 * k, lean(2.45) + 0.05, 2.515), 16) for k in SIDES] + [box(0.055, 0.20, 0.12, (1.235 * k, lean(2.45) - 0.02, 2.51), 0.012) for k in SIDES] + [box(0.035, 0.14, 0.14, (1.155 * k, lean(2.45) + 0.055, 2.46), 0.010) for k in SIDES] + [box(0.05, 0.22, 0.05, (0.92 * k, lean(1.2) + 0.02, 1.215), 0.010) for k in SIDES])
part("ram", "chrome_rod", [cyl(0.075, 0.50, "z", (0, -1.42, 2.10), 22)])
part("ram_barrel", "paint_orange", [cyl(0.125, 1.02, "z", (0, -1.42, 1.38), 26, 0.01), cyl(0.10, 0.12, "z", (0, -1.42, 1.92), 24, 0.008)])
part("ram_foot", "metal_black", [box(0.66, 0.20, 0.10, (0, -1.42, 0.86)), box(0.24, 0.14, 0.12, (0, -1.38, 2.38), 0.015)], detail=0.6)
part("tarp", "fabric_tarp", [cyl(0.055, 5.10, "y", (1.215, 1.40, 2.535), 12)] + [torus(0.056, 0.007, (1.215, y, 2.535), "y", 12, 4) for y in (-0.7, 0.7, 2.1, 3.5)], detail=0.6)

# --- The load: a heap that slides down to the walls, with stones of every size
random.seed(7)

nx, ny = 27, 58


def heap(x, y):
    u, v = abs(x) / 1.15, (y - (FRONT + 0.03)) / (REAR + 0.10 - FRONT)
    ends = min(1, v / 0.30, (1 - v) / 0.24)
    base = 2.06 + 0.62 * max(0, ends) ** 0.8 * (1 - 0.62 * u ** 1.7) + 0.12 * math.sin(y * 2.1 + 0.6) * (1 - u)
    p = Vector((x, y, 0))
    return base + 0.10 * noise.fractal(p * 1.6, 1, 2, 3) + 0.045 * abs(noise.fractal(p * 6.5 + Vector((3, 1, 0)), 1, 2, 3)) + 0.018 * noise.noise(p * 21)


xs, ys = np.linspace(-1.150, 1.150, nx), np.linspace(FRONT + 0.021, REAR + 0.075, ny)
ground = [(x, y, heap(x, y)) for y in ys for x in xs]
n = nx * ny
faces = [[j * nx + i, j * nx + i + 1, (j + 1) * nx + i + 1, (j + 1) * nx + i] for j in range(ny - 1) for i in range(nx - 1)]
rim = [i for i in range(nx)] + [j * nx + nx - 1 for j in range(1, ny)] + [(ny - 1) * nx + i for i in range(nx - 2, -1, -1)] + [j * nx for j in range(ny - 2, 0, -1)]
load = mesh(ground + [(ground[i][0], ground[i][1], 1.95) for i in rim], faces + [[rim[a], rim[(a + 1) % len(rim)], n + (a + 1) % len(rim), n + a] for a in range(len(rim))] + [[n + a for a in range(len(rim))]])
part("load", "earth_rubble", outwards(load), sharp=70)
top = BVHTree.FromPolygons([v.co for v in load.vertices], [p.vertices for p in load.polygons])
stones = []
for i in range(48):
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
part("stones", "earth_stone", stones, sharp=20, detail=0.6)

# --- The rest of the lorry
rear()
part("side_tape", "reflect_red", [box(0.004, 0.36, 0.050, (1.2765 * k, -0.69 + 0.82 * i, 2.42)) for k in SIDES for i in range(6)])
part("side_marks", "lamp_amber", [box(0.022, 0.10, 0.040, (1.213, y, 0.88), 0.008) for y in (0.10, 0.70)])
wheels()
save()
