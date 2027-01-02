# texture: 4096
# Concrete mixer on the 6x4 lorry, 8 m3: leaning drum on its rollers, drive behind the cab, water tank, feed hopper with its ladder, and the chute out at the back. Metres, Z up, it drives to -Y.
# joined: beacon* *, strobe* *, led_* *, bar_a* *, bar_b* *, tread tyre, lamp_cover lamp_box, lamp_back lamp_box, frame frame, wheel wheel, mirrors mirrors, fenders cab, dash wheel, door_bars panes, frame drum_r, frame drum, drum_r rim_in, mirror_arms visor, springs springs, silencer silencer_arms, side_guard_arms side_guard_arms, roller_pins rollers, drops chute_film, drops chute, turntable chute, ladder ladder, turntable turntable, wheel *, gauges* *, dials* *, needles* *, pedals *, gear* *, radio* *, door_rest *, seats seats, belts *, buckles *, glove *
from lorry import *
from moves import moving

LEAN, FOOT = 12.0, Vector((0, -1.02, 2.07))      # the axis of the drum, and where it starts
DRUM = Matrix.Translation(FOOT) @ Matrix.Rotation(rad(LEAN), 4, "X")
SHAPE = [(0.10, 0.78), (0.22, 0.86), (1.22, 1.135), (1.34, 1.14), (2.32, 1.14), (2.44, 1.125), (4.70, 0.565)]  # metres along it, radius
RING = 3.50
wide = lambda s: float(table(s, *SHAPE))  # noqa: E731
PIVOT = Vector((0, 4.20, 1.62))                 # the chute turns here
FALL, CHUTE = 27, 1.72


def on_drum(s, r, a):
    """A point on the drum: metres along the axis, from the axis, and degrees from its top."""
    return tuple(DRUM @ Vector((r * sin(a), s, r * cos(a))))


def leaning(*many):
    for m in each(many):
        m.transform(DRUM)
    return list(each(many))


def banded():
    """The drum from far away. Its faces follow the painted bands (WOUND in bake.py), so they can have the colour of each: gives the white ones and the orange ones."""
    rings = []
    for s in (0.10, 0.60, 1.22, 1.80, 2.40, 3.00, 3.60, 4.15, 4.70):
        half = math.degrees(0.17 / wide(s))
        gap = (120 - 2 * half) / 3
        rings.append([on_drum(s, wide(s), a + 50 * (s - 0.30) + d) for a in (20, 140, 260) for d in (-half, half, half + gap, half + 2 * gap)])
    # Cut along the short way across, or the twist would leave dents.
    n, k = 12, len(rings)
    faces = [f for j in range(k - 1) for i in range(n) for a, b in [(j * n + i, j * n + (i + 1) % n)] for f in ([a, b, a + n], [b, b + n, a + n])]
    whole, parts = mesh([p for r in rings for p in r], faces + [list(range(n)), list(range((k - 1) * n, k * n))]), []
    for band in (False, True):
        b = bmesh.new()
        b.from_mesh(whole)
        b.faces.ensure_lookup_table()
        bmesh.ops.delete(b, geom=[f for k, f in enumerate(b.faces) if (k < len(faces) and k % 8 < 2) != band], context="FACES")
        m = bpy.data.meshes.new("m")
        b.to_mesh(m)
        b.free()
        parts.append(m)
    return parts


gutter = lambda r, t, a=180, n=12: [(r * cos(q), r * sin(q)) for q in np.linspace(180, 180 + a, n)] + [((r - t) * cos(q), (r - t) * sin(q)) for q in np.linspace(180 + a, 180, n)]  # noqa: E731
down = Matrix.Translation(PIVOT) @ Matrix.Rotation(rad(-FALL), 4, "X")

if LOD:
    far(black=[box(0.55, 0.64, 0.55, (-0.95, -1.12, 0.76)), box(0.24, 0.20, 1.75, (0.86, -1.53, 2.05))], frame=[box(0.94, 5.4, 0.14, (0, 1.35, 1.10)), [box(0.10, 0.12, 2.1, (0.66 * k, 3.98, 2.25)) for k in SIDES], box(1.30, 0.50, 0.80, (0, 2.55, 1.55))])
    if LOD == 2:
        white, orange = banded()
        carried_by("drum")
        part("drum", "paint_white", white, sharp=60)
        part("bands", "paint_orange", orange, sharp=60)
        part("ring", "metal_worn", leaning(turned([(RING - 0.06, 0), (RING - 0.06, 0.94), (RING + 0.06, 0.94), (RING + 0.06, 0)], 12, "y")))
        carried_by(None)
        flat = lambda w, a, b, z: [(-w, a, z), (w, a, z), (w, b, z), (-w, b, z)]  # noqa: E731
        part("hopper", "paint_orange", [outwards(loft(q)) for q in ([flat(0.22, 3.58, 3.84, 3.06), flat(0.54, 3.44, 4.36, 3.80), flat(0.54, 3.44, 4.36, 3.93)], [flat(0.17, 4.14, 4.44, 1.80), flat(0.60, 3.80, 4.34, 2.50), flat(0.60, 3.95, 4.32, 2.95)])])
        chute = prism(gutter(0.24, 0.02, n=5), "y", 0, CHUTE)
        chute.transform(down)
        part("chute", "paint_orange", chute)
        part("water", "metal_aluminium", cyl(0.20, 1.50, "y", (-1.03, -0.15, 1.42), 8))
    else:
        part("drum", "paint_white", leaning(turned([(0.1, 0.80), (1.8, 1.16), (4.7, 0.56)], 5, "y")), moves="drum")
    save()

cab(fine=False)
chassis(fine=False)
left_side()
stack(fine=False)
side_guard()
random.seed(11)

# --- Frame under the drum: rails, the pedestal of the drive in front, the one of the rollers behind
part("subframe", "paint_dark", [bevel(box(0.09, 5.38, 0.135, (0.43 * k, 1.34, 1.0975)), (lambda *_: True, 0.010), segs=1) for k in SIDES], [box(0.79, 0.08, 0.10, (0, y, 1.10)) for y in (-1.25, 0.10, 1.35, 2.30, 3.10, 3.95)], [box(0.10, 0.16, 0.11, (0.43 * k, y, 1.20), 0.01) for k in SIDES for y in (2.20, 2.90)], detail=0.8)
part("front_stand", "paint_dark", [bevel(prism(fillet([(-1.34, 1.16), (-1.34, 1.34), (-1.30, 2.16, 0.06), (-1.12, 2.16, 0.06), (-0.92, 1.34), (-0.92, 1.16)], segs=3), "x", 0.40 * k - 0.012, 0.40 * k + 0.012), (lambda *_: True, 0.004), segs=1) for k in SIDES], bevel(box(0.80, 0.022, 0.56, (0, -1.325, 1.45)), (lambda *_: True, 0.004), segs=1), detail=0.9)
part("gearbox", "paint_grey", leaning(turned([(-0.36, 0), (-0.36, 0.19), (-0.33, 0.21), (-0.10, 0.21), (-0.08, 0.33), (-0.02, 0.33), (0.0, 0.30), (0.02, 0.30), (0.02, 0)], 32, "y"), cyl(0.115, 0.22, "y", (0, -0.44, 0), 20, 0.02)), leaning(bevel(box(0.84, 0.10, 0.12, (0, -0.20, -0.16)), (lambda *_: True, 0.012), segs=1)))
part("gear_bolts", "metal_zinc", leaning([cyl(0.014, 0.022, "y", (0.295 * sin(a), -0.088, 0.295 * cos(a)), 6) for a in range(0, 360, 30)]), detail=0.6)
ROLL = [(k * 0.655, *(Vector(on_drum(RING, 0, 0)) + Vector((0, 0.235, -0.86)))[1:]) for k in SIDES]
part("rear_stand", "paint_dark", [bevel(prism(fillet([(0.28, 1.16), (0.92, 1.16), (0.92, 1.30, 0.05), (0.80, 1.92, 0.08), (0.54, 1.92, 0.08), (0.28, 1.45, 0.10)]), "y", y - 0.011, y + 0.011) if k > 0 else prism([(-a, b) for a, b in fillet([(0.28, 1.16), (0.92, 1.16), (0.92, 1.30, 0.05), (0.80, 1.92, 0.08), (0.54, 1.92, 0.08), (0.28, 1.45, 0.10)])], "y", y - 0.011, y + 0.011), (lambda *_: True, 0.004), segs=1) for k in SIDES for y in (ROLL[0][1] - 0.13, ROLL[0][1] + 0.13)], [bevel(box(1.84, 0.30, 0.05, (0, ROLL[0][1], 1.185)), (lambda *_: True, 0.008), segs=1)], box(0.64, 0.24, 0.06, (0, ROLL[0][1], 1.40), 0.008), detail=0.9)
rolls = []
for x, y, z in ROLL:
    m = turned([(-0.085, 0), (-0.085, 0.145), (-0.070, 0.150), (-0.066, 0.132), (0.066, 0.132), (0.070, 0.150), (0.085, 0.145), (0.085, 0)], 28, "y")
    m.transform(Matrix.Translation((x, y, z)) @ Matrix.Rotation(rad(LEAN), 4, "X"))
    rolls.append(m)
part("rollers", "metal_worn", rolls)
part("roller_pins", "metal_black", [cyl(0.034, 0.34, "y", (x, y, z), 16, 0.005) for x, y, z in ROLL])

# --- Drum: shell, open at the mouth, ring, hand hole, the drip edge. It turns six times a minute, the way that brings the concrete out
carried_by("drum")
moving(10, {"drum": (None, FOOT), **rolling()}, lambda t: {"drum": Matrix.Translation(FOOT) @ Matrix.Rotation(rad(-36 * t), 4, DRUM.col[1].to_3d()) @ Matrix.Translation(-FOOT)}, spins=("drum", *rolling()))
inner = [(4.70, 0.548), (3.96, 0.735), (3.90, 0.0)]
part("drum", "paint_drum", leaning(turned([(0.015, 0), (0.02, 0.45), (0.06, 0.68)] + [p for p in SHAPE] + inner, 64, "y")), detail=1.8, sharp=40)
part("ring", "metal_worn", leaning(turned([(RING - 0.050, wide(RING) - 0.02), (RING - 0.050, 0.908), (RING - 0.040, 0.918), (RING + 0.040, 0.918), (RING + 0.050, 0.908), (RING + 0.050, wide(RING) - 0.05)], 64, "y")))
part("mouth", "metal_bucket", leaning(turned([(4.64, 0.57), (4.64, 0.605), (4.70, 0.610), (4.735, 0.600), (4.735, 0.545), (4.69, 0.545)], 56, "y")))
part("seams", "paint_drum", leaning([turned([(s - 0.010, wide(s) - 0.004), (s, wide(s) + 0.0045), (s + 0.010, wide(s) - 0.004)], 56, "y") for s in (1.28, 2.38)]), detail=0.5)
hole = [Matrix.Translation(on_drum(1.83, 1.14, a)) @ Matrix.Rotation(rad(a), 4, Vector(DRUM.col[1][:3])) @ Matrix.Rotation(rad(LEAN), 4, "X") for a in (60, 270)]
covers, nuts = [], []
for m in hole:
    plate_ = bevel(box(0.40, 0.50, 0.040, (0, 0, -0.006)), (lambda p, d: abs(d.z) > 0.9, 0.12), segs=4)
    plate_.transform(m)
    covers.append(plate_)
    for x, y in ((0.15, 0.20), (-0.15, 0.20), (0.15, -0.20), (-0.15, -0.20), (0.165, 0), (-0.165, 0)):
        n = cyl(0.015, 0.05, "z", (x, y, 0.005), 6)
        n.transform(m)
        nuts.append(n)
part("covers", "paint_white", covers)
part("cover_nuts", "metal_zinc", nuts, detail=0.6)
carried_by(None)

# --- Water tank on the left, spare pieces of chute on the right
part("water", "metal_aluminium", turned([(-0.78, 0), (-0.775, 0.10), (-0.74, 0.175), (-0.69, 0.20), (0.69, 0.20), (0.74, 0.175), (0.775, 0.10), (0.78, 0)], 34, "y", (-1.03, -0.15, 1.40)), cyl(0.05, 0.06, "z", (-1.06, 0.30, 1.605), 18, 0.008))
part("water_straps", "metal_black", [pipe(0.206, 0.196, 0.06, "y", (-1.03, y, 1.40), 26) for y in (-0.60, 0.30)], [box(0.60, 0.08, 0.06, (-0.74, y, 1.185)) for y in (-0.60, 0.30)], [box(0.20, 0.07, 0.05, (-1.0, y, 1.215)) for y in (-0.60, 0.30)], [tube([(-1.03, 0.62, 1.40), (-1.03, 0.74, 1.40), (-0.95, 0.80, 1.28), (-0.60, 0.86, 1.14)], 0.016, 8, 0.05)], [cyl(0.011, 0.34, "z", (-1.232, -0.36, 1.40), 8), box(0.045, 0.03, 0.03, (-1.215, -0.36, 1.25)), box(0.045, 0.03, 0.03, (-1.215, -0.36, 1.55))], detail=0.7)
part("spare_rack", "metal_black", [box(0.78, 0.05, 0.05, (0.83, y, 1.185)) for y in (-0.35, 0.55)], [box(0.04, 0.05, 0.36, (1.212, y, 1.35)) for y in (-0.35, 0.55)], detail=0.6)
spare = []
for i in range(2):
    m = outwards(prism(gutter(0.235, 0.012), "y", -0.50, 0.66))
    m.transform(Matrix.Translation((0.945, 0.02, 1.444 + 0.040 * i)))
    spare.append(m)
part("spare", "metal_bucket", spare)

# --- Behind: posts, feed hopper over the mouth, the collector under it, platform, ladder
part("posts", "paint_dark", [bevel(box(0.08, 0.10, 2.36, (0.70 * k, 4.00, 2.33)), (lambda *_: True, 0.008), segs=1) for k in SIDES], [tube([(0.70 * k, 3.96, 2.55), (0.80 * k, ROLL[0][1] + 0.13, 1.60)], 0.032, 10) for k in SIDES], box(1.44, 0.10, 0.08, (0, 4.00, 3.28), 0.008), [box(0.26, 0.10, 0.10, (0.57 * k, 4.00, 1.195)) for k in SIDES], detail=0.9)
four = lambda w, a, b, z, r=0.05: [(x, y, z) for x, y in rect(2 * w, b - a, (0, (a + b) / 2), r, 3)]  # noqa: E731
part("feed", "paint_orange", outwards(loft([four(0.20, 3.56, 3.80, 3.06), four(0.25, 3.56, 3.90, 3.28), four(0.52, 3.46, 4.34, 3.80), four(0.52, 3.46, 4.34, 3.92), four(0.505, 3.475, 4.325, 3.92), four(0.505, 3.475, 4.325, 3.80), four(0.235, 3.575, 3.885, 3.28), four(0.185, 3.575, 3.785, 3.06)], closed=True)), ring_ := frame(rect(1.10, 0.94, (0, 3.90), 0.06), rect(1.03, 0.87, (0, 3.90), 0.05), "z", 3.90, 3.93), detail=1.2)
part("feed_lining", "concrete_grey", outwards(loft([four(0.500, 3.480, 4.320, 3.80, 0.046), four(0.232, 3.578, 3.882, 3.283, 0.046), four(0.226, 3.584, 3.876, 3.286, 0.046), four(0.494, 3.486, 4.314, 3.803, 0.046)], closed=True)))
part("feed_arms", "metal_black", [bevel(prism([(3.965, 3.315), (4.045, 3.315), (4.045, 3.450), (3.988, 3.382)], "x", 0.31 * k - 0.010, 0.31 * k + 0.010), (lambda *_: True, 0.003), segs=1) for k in SIDES], [tube([(0.68 * k, 4.00, 3.48), (0.535 * k, 3.70, 3.84)], 0.020, 9) for k in SIDES])
shield = lambda w, a, b, z: [(-w, a, z), (-w, b, z), (w, b, z), (w, a, z)]  # noqa: E731
collector = outwards(loft([[(-0.60, 3.72, 2.95), (-0.60, 4.32, 2.95), (0.60, 4.32, 2.95), (0.60, 3.72, 2.95)], [(-0.60, 3.66, 2.50), (-0.60, 4.34, 2.50), (0.60, 4.34, 2.50), (0.60, 3.66, 2.50)], [(-0.17, 4.14, 1.80), (-0.17, 4.44, 1.80), (0.17, 4.44, 1.80), (0.17, 4.14, 1.80)]]))
hollow = outwards(loft([[(-0.588, 3.5, 2.96), (-0.588, 4.305, 2.96), (0.588, 4.305, 2.96), (0.588, 3.5, 2.96)], [(-0.588, 3.675, 2.50), (-0.588, 4.325, 2.50), (0.588, 4.325, 2.50), (0.588, 3.675, 2.50)], [(-0.158, 4.153, 1.79), (-0.158, 4.427, 1.79), (0.158, 4.427, 1.79), (0.158, 4.153, 1.79)]]))
part("collector", "paint_orange", cut(collector, hollow, leaning(cyl(0.66, 1.2, "y", (0, 4.50, 0), 48))), detail=1.2)
edge = lambda *p: tube(p, 0.011, 6)  # noqa: E731
part("collector_rims", "metal_black", [edge((0.600 * k, 3.72, 2.95), (0.600 * k, 4.325, 2.95)) for k in SIDES], edge((-0.60, 4.322, 2.95), (0.60, 4.322, 2.95)), [box(0.36, 0.014, 0.20, (0, 4.428, 1.74))], detail=0.6)
part("collector_arms", "metal_black", [box(0.10, 0.08, 0.10, (0.64 * k, 4.00, 2.62)) for k in SIDES])
part("platform", "metal_galvanised", cut(bevel(box(0.52, 0.74, 0.035, (1.00, 3.96, 2.42)), (lambda *_: True, 0.005), segs=1), [box(0.040, 0.26, 0.2, (0.80 + 0.066 * i, 3.96 + 0.165 * j, 2.42)) for i in range(7) for j in SIDES]))
part("ladder", "metal_black", [tube([(x, 4.335, 0.72), (x, 4.335, 3.32), (x, 4.20, 3.40), (x, 4.02, 3.40)], 0.020, 8, 0.10) for x in (0.82, 1.18)], [cyl(0.014, 0.36, "x", (1.00, 4.335, 0.86 + 0.28 * i), 8) for i in range(6)], [box(0.05, 0.60, 0.05, (x, 3.98, 2.378)) for x in (0.78, 1.22)], [rail((1.235, 4.30, 2.40), (1.235, 4.30, 3.40), (1.235, 3.62, 3.40), (1.235, 3.62, 2.40), r=0.017)], [tube([(1.235, 4.30, 2.92), (1.235, 3.62, 2.92)], 0.012, 8)], [tube([(1.22, 3.66, 2.36), (0.76, 3.97, 1.90)], 0.016, 8)], [box(0.12, 0.30, 0.04, (x * 1.0, 4.19, 1.44)) for x in (0.82,)], [box(0.10, 0.06, 0.06, (0.76, 4.03, 1.44))], [box(0.14, 0.05, 0.05, (0.75, 3.98, 2.378))], detail=0.8)

# --- Chute: its turntable, the gutter, old concrete in it, the ram that lifts it
cradle = [cut(box(0.022, 0.42, 0.20, (0.10 * k, 0.17, -0.285)), cyl(0.252, 2, "y", (0, 0, 0), 30)) for k in SIDES]
for m in cradle:
    m.transform(down)
part("turntable", "metal_black", cyl(0.050, 0.34, "z", (0, 4.12, 1.18), 20, 0.006), [box(0.24, 0.20, 0.04, (0, 4.11, z), 0.008) for z in (1.06, 1.24)], box(0.20, 0.12, 0.31, (0, 3.985, 1.205), 0.01), cyl(0.085, 0.05, "z", (0, 4.12, 1.300), 20, 0.01), cradle)
chute = outwards(prism(gutter(0.25, 0.010, n=15), "y", 0.0, CHUTE))
back = outwards(prism([(0.2397 * cos(q), 0.2397 * sin(q)) for q in np.linspace(180, 360, 15)], "y", 0.004, 0.016))
bands = [outwards(prism(gutter(0.266, 0.020, n=15), "y", y - 0.022, y + 0.022)) for y in (0.05, 0.85, CHUTE - 0.05)]
edges = [cyl(0.014, CHUTE, "y", (0.245 * k, CHUTE / 2, 0.004), 10) for k in SIDES]
film = outwards(prism(gutter(0.2395, 0.005, a=160, n=13), "y", 0.02, CHUTE - 0.01))
for m in (chute, back, film, *bands, *edges):
    m.transform(down)
part("chute", "paint_orange", chute, back, detail=1.2)
part("chute_bands", "metal_black", bands, edges)
part("chute_film", "concrete_grey", film)
a, b, c, _ = ram((4.25, 1.12), tuple(down @ Vector((0, 0.85, -0.285)))[1:], 0, 0.034, 0.020, 0.24)
part("lift_ram", "paint_dark", a)
part("lift_rod", "chrome_rod", b)
part("lift_gland", "metal_black", c, [box(0.09, 0.06, 0.05, tuple(down @ Vector((0, 0.85, -0.272))), 0.006)], [box(0.10, 0.10, 0.08, (0, 4.245, 1.10), 0.008)])
# What was spilt and set.
drops = []
for _ in range(22):
    y, q = random.uniform(0.05, CHUTE - 0.05), random.uniform(200, 340)
    drops.append(move(stone(random.uniform(0.008, 0.022), 0.4), *tuple(down @ Vector((0.236 * cos(q), y, 0.236 * sin(q))))))
part("drops", "concrete_grey", drops, sharp=40, detail=0.5)
part("levers", "plastic_black", bevel(box(0.24, 0.12, 0.30, (-0.88, 4.03, 1.56)), (lambda *_: True, 0.015), segs=2), [cyl(0.007, 0.13, "z", (-0.95 + 0.05 * i, 4.03, 1.77), 7) for i in range(4)], [ball(0.016, (-0.95 + 0.05 * i, 4.03, 1.84), 8) for i in range(4)], [box(0.10, 0.05, 0.05, (-0.76, 4.03, 1.56))], detail=0.7)
part("hoses", "rubber_seal", [hose((x, -1.45, 0.985), (x, -1.48, 1.25), (x * 0.7, -1.47, 1.60), (x * 0.45, -1.45, 1.88), n=6, r=0.016) for x in (-0.20, -0.14, 0.14, 0.20)], detail=0.5)
part("code", "paint_decal", move(rot(letters("BT-01", 0.19), z=180, x=-2.5), 0, 4.3330, 2.70))

# --- The rest of the lorry
rear()
wheels(fine=False)
save()
