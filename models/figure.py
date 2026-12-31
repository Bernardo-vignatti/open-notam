"""People, cloth and other soft shapes. A shape here is a function that gives, for many points at once, how far each one is
from its surface (less than zero inside). Shapes melt into one another, and wrap() turns the result into a mesh."""
from shape import *


def dot(a, b):
    return np.einsum("...i,...i", a, b)


def limb(a, b, ra, rb=None):
    """A bar from a to b, round at both ends, with a radius at each."""
    a, b, rb = np.array(a, float), np.array(b, float), ra if rb is None else rb
    way = b - a

    def f(p):
        h = np.clip(dot(p - a, way) / dot(way, way), 0, 1)
        return np.linalg.norm(p - a - h[..., None] * way, axis=-1) - (ra + (rb - ra) * h)
    return f


def egg(at, radii, turn_=None):
    at, radii = np.array(at, float), np.array(radii, float)
    turn_ = None if turn_ is None else np.array(turn_)

    def f(p):
        q = p - at
        if turn_ is not None:
            q = q @ turn_
        far, near = np.linalg.norm(q / radii, axis=-1), np.linalg.norm(q / radii ** 2, axis=-1)
        return far * (far - 1) / np.maximum(near, 1e-9)
    return f


def slab(normal, d):
    """What lies below a plane: normal . p < d."""
    n = np.array(normal, float) / np.linalg.norm(normal)
    return lambda p: p @ n - d


def melt(k, *shapes):
    """The shapes joined, with a fillet of about k."""
    def f(p):
        d = shapes[0](p)
        for s in shapes[1:]:
            e = s(p)
            h = np.maximum(k - np.abs(d - e), 0) / k
            d = np.minimum(d, e) - h * h * k / 4
        return d
    return f


def carve(k, body, *holes):
    def f(p):
        d = body(p)
        for s in holes:
            e = -s(p)
            h = np.maximum(k - np.abs(d - e), 0) / k
            d = np.maximum(d, e) + h * h * k / 4
        return d
    return f


def within(body, *others):
    return lambda p: np.maximum.reduce([body(p), *(s(p) for s in others)])


def grown(body, by):
    return lambda p: body(p) - by


def placed(body, matrix):
    """A shape drawn round the origin, put where the matrix says (turned and moved, not scaled)."""
    m = np.array(matrix)
    return lambda p: body((p - m[:3, 3]) @ m[:3, :3])


def waves(p, seed):
    """A smooth, uneven field from about -1 to 1. Lengths of 0.1 to 0.3 m."""
    r = np.random.default_rng(seed)
    return sum(np.sin(p @ (r.normal(size=3) * s) + r.uniform(0, 7)) * w for s, w in ((14, 0.5), (22, 0.3), (37, 0.2)))


def creased(body, *joints, seed=0):
    """Cloth that folds round a joint. joints: (where, along, how far it reaches, how deep, from fold to fold)."""
    def f(p):
        d = body(p)
        for i, (at, along, reach, deep, step) in enumerate(joints):
            q, along_ = p - np.array(at, float), np.array(along, float) / np.linalg.norm(along)
            side = np.array(Vector(along_).orthogonal().normalized())
            other = np.cross(along_, side)
            round_ = np.arctan2(q @ side, q @ other)
            t = (q @ along_) / step + 0.55 * np.sin(round_ + seed + i) + 0.30 * np.sin(2 * round_ + 1.7 * i + seed) + 0.45 * waves(p, seed + 11 * i)
            fold = (1 - np.abs(np.sin(np.pi * t))) ** 1.4 - 0.30  # narrow crests, wide valleys
            near = np.exp(-dot(q, q) / reach ** 2) * np.clip(0.75 + 0.6 * waves(p * 0.8, seed + 5 + i), 0.15, 1.2)
            d = d - deep * fold * near
        return d + 0.0030 * waves(p * 0.6, seed + 40)
    return f


def slope(f, p, e=0.0006):
    g = np.stack([f(p + e * np.eye(3)[i]) - f(p - e * np.eye(3)[i]) for i in range(3)], -1) / (2 * e)
    return g


def wrap(f, lo, hi, size, keep=1.0):
    """The surface of a shape inside a box, in squares of about size. keep: the share of the faces that stays."""
    axes = [np.arange(a - size * 1.5, b + size * 2.5, size) for a, b in zip(lo, hi)]
    v = f(np.stack(np.meshgrid(*axes, indexing="ij"), -1))
    n = np.array(v.shape) - 1
    inside = v < 0
    if inside[0].any() or inside[-1].any() or inside[:, 0].any() or inside[:, -1].any() or inside[:, :, 0].any() or inside[:, :, -1].any():
        raise ValueError("wrap: the shape reaches the side of its box")
    corners = [(i, j, k) for i in (0, 1) for j in (0, 1) for k in (0, 1)]
    at = lambda grid_, c: grid_[c[0]:c[0] + n[0], c[1]:c[1] + n[1], c[2]:c[2] + n[2]]  # noqa: E731
    count = sum(at(inside, c).astype(int) for c in corners)
    cells = np.argwhere((count > 0) & (count < 8))
    total, crossed = np.zeros((len(cells), 3)), np.zeros(len(cells))
    for c in corners:
        for axis in range(3):
            if c[axis]:
                continue
            e = tuple(c[i] + (i == axis) for i in range(3))
            a, b = v[tuple((cells + c).T)], v[tuple((cells + e).T)]
            hit = (a < 0) != (b < 0)
            t = np.where(hit, a / np.where(hit, a - b, 1), 0)
            spot = cells + c + t[:, None] * np.eye(3)[axis]
            total[hit] += spot[hit]
            crossed[hit] += 1
    points = np.array([x[0] for x in axes]) + total / crossed[:, None] * size
    number = np.full(n, -1)
    number[tuple(cells.T)] = np.arange(len(cells))
    faces = []
    for axis in range(3):
        u, w = (axis + 1) % 3, (axis + 2) % 3
        a, b = np.moveaxis(inside, axis, 0)[:-1], np.moveaxis(inside, axis, 0)[1:]
        edges = np.argwhere(np.moveaxis(a != b, 0, axis))
        edges = edges[(edges[:, u] > 0) & (edges[:, w] > 0) & (edges[:, u] < n[u]) & (edges[:, w] < n[w])]
        eu, ew = np.eye(3, dtype=int)[u], np.eye(3, dtype=int)[w]
        quad = np.stack([number[tuple((edges - s).T)] for s in (0 * eu, eu, eu + ew, ew)], -1)
        out = inside[tuple(edges.T)]
        faces.append(np.where(out[:, None], quad, quad[:, ::-1]))
    m = mesh(settled(f, points, size).tolist(), np.concatenate(faces).tolist())
    if keep < 1:
        o = bpy.data.objects.new("o", m)
        scene.collection.objects.link(o)
        less = o.modifiers.new("less", "DECIMATE")
        less.ratio = keep
        m = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))
        bpy.data.objects.remove(o)
        m.validate()
    return lit(f, m, size)


def settled(f, points, size):
    """The points moved onto the surface itself, never further than half a square."""
    for _ in range(3):
        g = slope(f, points)
        step = g * (f(points) / np.maximum(dot(g, g), 0.05))[:, None]
        far = np.linalg.norm(step, axis=1, keepdims=True)
        points = points - step * np.minimum(1, 0.35 * size / np.maximum(far, 1e-9))
    return points


def lit(f, m, size=0.004):
    """The light follows the shape, not the faces."""
    p = np.empty(len(m.vertices) * 3, np.float32)
    m.vertices.foreach_get("co", p)
    g = slope(f, p.reshape(-1, 3).astype(float), size * 0.35)
    m.polygons.foreach_set("use_smooth", [True] * len(m.polygons))
    m.normals_split_custom_set_from_vertices((g / np.maximum(np.linalg.norm(g, axis=1, keepdims=True), 1e-9)).tolist())
    m["bent"] = 1
    return m


def sewn(m, *planes, lift=0.0022, sink=0.002):
    """A strip sewn on cloth: the part of a mesh between planes ((x, y, z), normal), a little above it. It follows every fold."""
    b = bmesh.new()
    b.from_mesh(m)
    for at, normal in planes:
        bmesh.ops.bisect_plane(b, geom=[*b.verts, *b.edges, *b.faces], dist=1e-6, plane_co=at, plane_no=normal, clear_outer=True)
    b.normal_update()
    b.verts.index_update()
    spots, ways = [v.co.copy() for v in b.verts], [v.normal.copy() for v in b.verts]
    faces, n = [[v.index for v in f.verts] for f in b.faces], len(b.verts)
    rim = [(e.verts[0].index, e.verts[1].index, e.link_loops[0].vert.index) for e in b.edges if len(e.link_faces) == 1]
    b.free()
    if not faces:
        raise ValueError("sewn: nothing there")
    sides = [[q if first == p else p, p if first == p else q, (p if first == p else q) + n, (q if first == p else p) + n] for p, q, first in rim]
    m = mesh([p + w * lift for p, w in zip(spots, ways)] + [p - w * sink for p, w in zip(spots, ways)], faces + sides)  # open below, where nobody sees it
    m.normals_split_custom_set(normals(m, 50).tolist())
    m["bent"] = 1
    return m


def between(at, normal, half):
    """The two planes of a band round a limb or a trunk."""
    at, normal = Vector(at), Vector(normal).normalized()
    return [(at + normal * half, normal), (at - normal * half, -normal)]


def reach(a, c, first, second, hint):
    """Where the elbow or the knee goes, so that the two bones meet the ends. hint: the way it points."""
    a, c = Vector(a), Vector(c)
    way = c - a
    far = way.length
    if far > (first + second) * 0.999:
        raise ValueError(f"reach: {far:.3f} m, and the bones make {first + second:.3f} m")
    way.normalize()
    along = (first ** 2 - second ** 2 + far ** 2) / (2 * far)
    out = Vector(hint) - way * Vector(hint).dot(way)
    return a + way * along + out.normalized() * math.sqrt(max(first ** 2 - along ** 2, 0))


# --- The head, round the point between the ears. It looks to -Y.


def skull():
    pair = lambda x, y, z, r: [egg((x * k, y, z), r) for k in SIDES]  # noqa: E731
    bone = melt(0.040, egg((0, 0.012, 0.045), (0.076, 0.097, 0.088)), egg((0, -0.024, -0.020), (0.063, 0.070, 0.085)), egg((0, -0.040, -0.072), (0.050, 0.044, 0.036)))
    face = melt(0.018, bone, *pair(0.043, -0.064, -0.022, (0.021, 0.021, 0.016)), *pair(0.030, -0.083, 0.024, (0.028, 0.011, 0.009)), egg((0, -0.080, -0.054), (0.029, 0.019, 0.022)), egg((0, -0.082, -0.090), (0.020, 0.013, 0.013)))
    face = carve(0.014, face, *pair(0.032, -0.100, 0.005, (0.019, 0.017, 0.012)))
    face = melt(0.011, face, limb((0, -0.088, 0.016), (0, -0.108, -0.022), 0.0075, 0.0095), egg((0, -0.1105, -0.0255), (0.0115, 0.0110, 0.0095)), *pair(0.0125, -0.098, -0.0285, (0.0075, 0.0100, 0.0070)))
    ears = [carve(0.006, egg((0.079 * k, 0.012, -0.004), (0.0085, 0.019, 0.031)), egg((0.089 * k, 0.007, -0.003), (0.008, 0.010, 0.019))) for k in SIDES]
    return melt(0.008, face, *ears)


def lids():
    return [carve(0.002, egg((0.031 * k, -0.0775, 0.006), (0.0150, 0.0150, 0.0145)), egg((0.031 * k, -0.095, 0.0045), (0.0145, 0.014, 0.0052))) for k in SIDES]


def helmet(at):
    """A hard hat with a peak, three ribs and a slot on each side. Gives the shell, the band under it and the slots."""
    ring_ = lambda a, front, back, z: [(a * sin(t) * 1.0, (front if cos(t) > 0 else back) * -cos(t), z) for t in np.linspace(0, 360, 48, endpoint=False)]  # noqa: E731
    dome = [ring_(0.1130, 0.140, 0.128, 0.046), ring_(0.1145, 0.137, 0.131, 0.056), ring_(0.1125, 0.131, 0.129, 0.080), ring_(0.1050, 0.121, 0.121, 0.112), ring_(0.0880, 0.101, 0.101, 0.142), ring_(0.0600, 0.069, 0.069, 0.163), ring_(0.0260, 0.030, 0.030, 0.1735)]
    peak = [ring_(0.1170, 0.186, 0.140, 0.0400), ring_(0.1190, 0.189, 0.143, 0.0435), ring_(0.1170, 0.183, 0.140, 0.0475), ring_(0.1080, 0.136, 0.128, 0.0600)]
    finer = lambda rows: [[tuple(q) for q in np.array(line)] for line in zip(*[curve([tuple(row[i]) for row in rows], 3) for i in range(len(rows[0]))])]  # noqa: E731
    rows, ribs = finer(dome), []
    for x in (-0.027, 0, 0.027):
        line = [(row[0][1], row[0][2], row[12][0]) for row in rows] + [(row[24][1], row[24][2], row[12][0]) for row in rows[::-1]]
        line = [(y * math.sqrt(max(0, 1 - (x / a) ** 2)), z, 0) for y, z, a in line if a > 0.045]
        n, bars = len(line) - 1, []
        for i, (y, z, _) in enumerate(line):
            a, b = line[max(i - 1, 0)], line[min(i + 1, n)]
            out = Vector((a[1] - b[1], b[0] - a[0])).normalized()
            up = -0.004 + 0.0105 * math.sin(math.pi * i / n) ** 0.6
            bars.append([(x + d * 0.0085, y + out.x * h, z + out.y * h) for d, h in ((-1, up - 0.008), (-0.6, up), (0.6, up), (1, up - 0.008))])
        ribs.append(loft(bars[2:-2]))
    lay = lambda m: (m.transform(at), m)[1]  # noqa: E731
    return [lay(outwards(loft(finer(dome)))), lay(outwards(loft(peak))), *(lay(outwards(r)) for r in ribs)], [lay(outwards(loft([ring_(0.0835, 0.112, 0.108, 0.020), ring_(0.0835, 0.112, 0.108, 0.050), ring_(0.075, 0.100, 0.098, 0.050), ring_(0.075, 0.100, 0.098, 0.020)], closed=True)))]


# --- Hands, in gloves or bare


def grip(at, axis, back, r, thumb=1, thick=0.0112, wide=0.0225):
    """A hand closed round a bar. back: the way from the bar to the back of the hand. thumb: 1 on the side axis points to, -1 on the other.
    Gives the shape and the wrist."""
    x, y = Vector(axis).normalized(), Vector(back).normalized()
    y = (y - x * y.dot(x)).normalized()
    z, c = x.cross(y), Vector(at)
    spot = lambda along, angle, far: c + x * along + (y * cos(angle) + z * sin(angle)) * far  # noqa: E731
    far, bits = r + thick * 0.92, []
    for i in range(4):
        a, long = (i - 1.5) * wide, (1, 1.06, 1.0, 0.84)[i if thumb < 0 else 3 - i]
        turns = [spot(a, t, far + (0.006 if t < 60 else 0)) for t in (38, 85, 135, 135 + 75 * long)]
        bits += [limb(p, q, thick * s, thick * s * 0.95) for p, q, s in zip(turns, turns[1:], (1.08, 1.0, 0.94))]
    palm = spot(0, -8, r + 0.017)
    frame_ = Matrix((x, y, z)).transposed()
    palm_ = [egg(palm, (0.041, 0.0165, 0.036), frame_), egg(palm - z * 0.030 - y * 0.002, (0.034, 0.017, 0.030), frame_)]
    root = palm - z * 0.030 + x * thumb * 0.022 - y * 0.004
    way = [root, spot(thumb * 0.046, -62, far + 0.008), spot(thumb * 0.050, -112, far + 0.002), spot(thumb * 0.046, -160, far + 0.002)]
    thumb_ = [limb(p, q, a, b) for p, q, a, b in zip(way, way[1:], (0.0165, 0.0135, 0.0120), (0.0135, 0.0122, 0.0105))]
    wrist = palm - z * 0.074
    return melt(0.007, melt(0.018, *palm_, limb(palm - z * 0.040, wrist - z * 0.02, 0.027, 0.028)), *bits, *thumb_), wrist


def hold(left, at, bar, back, shoulder, r, **rest):
    """grip() for a left or a right hand on a bar, with the wrist on the side of the shoulder."""
    bar, y = Vector(bar).normalized(), Vector(back)
    y = (y - bar * y.dot(bar)).normalized()
    z = bar.cross(y)
    if z.dot(Vector(shoulder) - Vector(at)) > 0:
        z.negate()
    return grip(at, y.cross(z), y, r, thumb=-1 if left else 1, **rest)


def pinch(left, at, out, under, half, thick=0.0112, wide=0.0225):
    """A hand that holds a board by its edge: fingers flat below it, the thumb above. out: from the edge to the wrist."""
    y, z, c = Vector(out).normalized(), Vector(under).normalized(), Vector(at)
    z = (z - y * z.dot(y)).normalized()
    x = y.cross(z) if left else z.cross(y)  # to the thumb
    low, bits = half + thick, []
    for i in range(4):
        a, long = (1.5 - i) * wide, (1, 1.06, 1.0, 0.84)[i]
        way = [c + x * a + y * 0.022 + z * (low + 0.010), c + x * a - y * 0.020 * long + z * (low + 0.002), c + x * a - y * 0.058 * long + z * low]
        bits += [limb(p, q, thick * s, thick * s * 0.93) for p, q, s in zip(way, way[1:], (1.06, 0.96))]
    palm = c + y * 0.052 + z * (low + 0.006)
    frame_ = Matrix((x, y, z)).transposed()
    way = [palm + x * 0.022 + y * 0.012 - z * 0.004, c + x * 0.042 + y * 0.014 - z * 0.002, c + x * 0.036 - y * 0.012 - z * (half + 0.0125), c + x * 0.028 - y * 0.040 - z * (half + 0.0110)]
    thumb = [limb(p, q, a, b) for p, q, a, b in zip(way, way[1:], (0.0165, 0.0135, 0.0118), (0.0135, 0.0118, 0.0105))]
    wrist = palm + y * 0.066
    return melt(0.007, melt(0.018, egg(palm, (0.041, 0.042, 0.0165), frame_), limb(palm + y * 0.030, wrist + y * 0.02, 0.027, 0.028)), *bits, *thumb), wrist


# --- Whole people


class Person:
    """A worker, facing -Y. where: the pelvis. lean, turn_, roll: the trunk. feet: for the right and the left one, (x, y, yaw).
    hands(right shoulder, left shoulder) gives, for each hand, its shape and its wrist."""

    def __init__(self, name, place_, where, lean, feet, hands, look, turn_=0, roll=0, nod=0, face=0, elbows=((-0.8, 0.5, -0.6), (0.8, 0.5, -0.6)), knees=((-0.15, -1, 0), (0.15, -1, 0)), seed=0):
        self.name, self.at, self.look, self.seed = name, [place_], look, seed
        spin = lambda x, y, z: Matrix.Rotation(rad(z), 4, "Z") @ Matrix.Rotation(rad(x), 4, "X") @ Matrix.Rotation(rad(y), 4, "Y")  # noqa: E731
        self.hip = Matrix.Translation(where) @ spin(lean * 0.4, roll * 0.3, turn_ * 0.35)
        self.trunk = Matrix.Translation(where) @ spin(lean, roll, turn_)
        on, low = (lambda *p: self.trunk @ Vector(p)), (lambda *p: self.hip @ Vector(p))
        turned_ = spin(lean * 0.35 + nod, 0, turn_ * 0.5 + face)
        self.head = Matrix.Translation(on(0, 0, 0.525) + turned_.to_3x3() @ Vector((0, -0.028, 0.118))) @ turned_
        self.shoulders = [on(0.172 * k, 0.004, 0.432) for k in SIDES]
        self.hands = hands(*self.shoulders)
        self.elbows = [reach(s, w, 0.285, 0.262, h) for s, (_, w), h in zip(self.shoulders, self.hands, elbows)]
        self.hips = [low(0.088 * k, 0.0, -0.03) for k in SIDES]
        self.feet = [Matrix.Translation((x, y, 0)) @ Matrix.Rotation(rad(yaw), 4, "Z") for x, y, yaw in feet]
        self.ankles = [m @ Vector((0, 0, 0.095)) for m in self.feet]
        self.knees = [reach(h, a, 0.425, 0.405, k) for h, a, k in zip(self.hips, self.ankles, knees)]
        self.on = on
        body = melt(0.055, placed(egg((0, 0.002, 0.0), (0.158, 0.116, 0.12)), self.hip), placed(melt(0.055, egg((0, 0, 0.15), (0.150, 0.110, 0.16)), egg((0, -0.002, 0.325), (0.172, 0.122, 0.17)), egg((0, 0.012, 0.425), (0.160, 0.092, 0.085)), limb((-0.140, 0.006, 0.447), (0.140, 0.006, 0.447), 0.052)), self.trunk))
        folds = [(on(0.10 * k, -0.02, 0.10), on(k, 0.3, 1) - on(0, 0, 0), 0.15, 0.013, 0.085) for k in SIDES] + [(on(0.03, -0.10, 0.28), on(0.7, 0, 1) - on(0, 0, 0), 0.15, 0.008, 0.10), (on(-0.03, 0.10, 0.30), on(-0.6, 0, 1) - on(0, 0, 0), 0.17, 0.009, 0.10)]
        self.body = creased(body, *folds, seed=seed)
        across = lambda a, b: Vector(b) - Vector(a)  # noqa: E731
        sleeves, bends = [], []
        for s, e, (_, w) in zip(self.shoulders, self.elbows, self.hands):
            sleeves += [limb(s, e, 0.061, 0.050), limb(e, w + (w - e).normalized() * 0.004, 0.050, 0.036)]
            bends += [(e, across(s, w), 0.10, 0.012, 0.064), (e.lerp(w, 0.80), across(e, w), 0.08, 0.010, 0.050), (s.lerp(e, 0.2), across(s, e), 0.11, 0.012, 0.075)]
        collar = limb(on(0, 0.006, 0.44), on(0, 0.002, 0.497), 0.072, 0.066)
        self.shirt = melt(0.012, creased(melt(0.035, body, *sleeves), *folds, *bends, seed=seed), collar)
        legs, bends = [], []
        for h, k, a in zip(self.hips, self.knees, self.ankles):
            foot = a + Vector((0, 0, -0.02))
            legs += [limb(h, k, 0.094, 0.074), limb(k, foot, 0.074, 0.070)]
            bends += [(k, across(h, a), 0.15, 0.018, 0.080), (foot + Vector((0, 0, 0.07)), (0, 0, 1), 0.10, 0.017, 0.055), (h.lerp(k, 0.10), across(h, k) + Vector((0.2, 0, 0)), 0.14, 0.014, 0.085), (h.lerp(k, 0.6), across(h, k) + Vector((0, 0.1, 0)), 0.16, 0.010, 0.11)]
        self.legs = within(creased(melt(0.030, placed(egg((0, 0.002, -0.005), (0.160, 0.119, 0.125)), self.hip), *legs), *bends, seed=seed + 3), slab((0, 0, -1), -0.062))
        self.neck = limb(on(0, 0.008, 0.45), self.head @ Vector((0, 0.030, -0.055)), 0.057, 0.054)

    def part(self, name, look, *many, **rest):
        part(f"{self.name}_{name}", look, *many, at=self.at, **rest)

    def box(self, points, wide):
        p = np.array([tuple(q) for q in points])
        return p.min(0) - wide, p.max(0) + wide

    def vest(self, size, keep):
        """A little wider than the shirt, then cut with scissors: arms, neck and hem."""
        flare = placed(egg((0, 0, -0.03), (0.174, 0.132, 0.17)), self.trunk)
        whole = melt(0.05, grown(self.body, 0.014), creased(flare, (self.on(0, 0, -0.05), (0.2, 0, 1), 0.2, 0.010, 0.11), seed=self.seed + 7))
        m = wrap(whole, *self.box([self.on(0, 0, 0), self.on(0, 0, 0.5), *self.shoulders], 0.26), size, keep)
        n = 28 if size < 0.02 else 8
        lay = lambda t: (t.transform(self.trunk), t)[1]  # noqa: E731
        arms = [lay(outwards(loft([[(x * k, 0.004 + r * cos(a) * 0.86, 0.392 + r * 1.12 * sin(a)) for a in np.linspace(0, 360, n, endpoint=False)] for x, r in ((0.128, 0.070), (0.150, 0.083), (0.36, 0.150))]))) for k in SIDES]
        neck = lay(outwards(loft([[(r * cos(a), y + deep * sin(a), z) for a in np.linspace(0, 360, n, endpoint=False)] for z, y, r, deep in ((0.285, -0.150, 0.006, 0.05), (0.40, -0.110, 0.050, 0.085), (0.47, -0.040, 0.084, 0.105), (0.62, -0.010, 0.104, 0.110))])))
        hem = lay(prism([(-0.5, -0.4), (0.5, -0.4), (0.5, -0.105), (0.0, -0.095), (-0.5, -0.070)], "x", -0.6, 0.6))
        m = cut(m, *arms, neck, hem)
        m.normals_split_custom_set(normals(m, 48).tolist())
        m["bent"] = 1
        return m

    def dress(self):
        """Clothes, boots, gloves, head and helmet."""
        look, on, ends = self.look, self.on, [self.on(0, 0, 0), self.on(0, 0, 0.5)]
        legs = wrap(self.legs, *self.box([*self.hips, *self.knees, *self.ankles, ends[0]], 0.23), 0.0110, 0.36)
        self.part("legs", look["legs"], legs)
        self.part("shirt", look["shirt"], wrap(self.shirt, *self.box([*ends, *self.shoulders, *self.elbows, *(w for _, w in self.hands)], 0.25), 0.0110, 0.34))
        vest = self.vest(0.0115, 0.40)
        self.part("vest", look["vest"], vest)
        for (h, k_, a), s in zip(zip(self.hips, self.knees, self.ankles), SIDES):
            thigh, shin, out_ = k_ - h, a - k_, (self.hip.to_3x3() @ Vector((s, 0, 0)))
            fore = thigh.cross(out_)
            self.part(f"cargo{'RL'[s > 0]}", look["legs"], sewn(legs, *between(h.lerp(k_, 0.62), thigh, 0.080), *between(h.lerp(k_, 0.62), fore, 0.062), (h + out_ * 0.03, -out_), lift=0.010, sink=0.0), sewn(legs, *between(h.lerp(k_, 0.47), thigh, 0.022), *between(h.lerp(k_, 0.62), fore, 0.066), (h + out_ * 0.03, -out_), lift=0.0135, sink=0.0))
            self.part(f"shin{'RL'[s > 0]}", "reflect_white", sewn(legs, *between(k_.lerp(a, 0.42), shin, 0.024), (h + (0.5 * (self.hips[0] + self.hips[1]) - h) * 1.0, (0.5 * (self.hips[0] + self.hips[1]) - h)), lift=0.0025))
        up, side, front = (on(*v) - on(0, 0, 0) for v in ((0, 0, 1), (1, 0, 0), (0, -1, 0)))
        bands = [sewn(vest, *between(on(0, 0, z), up, 0.025)) for z in (0.015, 0.155)]
        braces = [sewn(vest, *between(on(0.098 * k, 0, 0), side, 0.024), (on(0, 0, 0.1795), -up), (on(0, 0, 0.60), up)) for k in SIDES]
        self.part("tape", "reflect_white", bands, braces, detail=1.2)
        self.part("zip", "plastic_black", sewn(vest, *between(on(0, 0, 0), side, 0.006), (on(0, 0, 0), -front), (on(0, 0, 0.36), up), (on(0, 0, -0.08), -up), lift=0.0032))
        pocket = lambda x, z, w, h: sewn(vest, *between(on(x, 0, 0), side, w / 2), *between(on(0, 0, z), up, h / 2), (on(0, 0, 0), -front), lift=0.0045)  # noqa: E731
        self.part("pockets", look["vest"], pocket(0.098, 0.265, 0.082, 0.095), pocket(-0.098, 0.265, 0.082, 0.095))
        # Boots
        outline = [(-0.026, 0.066), (-0.040, 0.045), (-0.037, -0.015), (-0.048, -0.085), (-0.049, -0.135), (-0.040, -0.180), (-0.018, -0.205), (0.018, -0.205), (0.040, -0.180), (0.049, -0.135), (0.048, -0.085), (0.037, -0.015), (0.040, 0.045), (0.026, 0.066)]
        foot = melt(0.030, egg((0, -0.140, 0.048), (0.046, 0.062, 0.044)), egg((0, -0.070, 0.062), (0.041, 0.082, 0.054)), egg((0, 0.018, 0.055), (0.0385, 0.046, 0.056)), limb((0, 0.004, 0.070), (0, 0.004, 0.170), 0.046, 0.050))
        foot = within(creased(foot, ((0, -0.090, 0.095), (0, 1, 0.2), 0.045, 0.006, 0.024), seed=self.seed), slab((0, 0, -1), -0.020))
        boot = wrap(foot, (-0.06, -0.21, 0.0), (0.06, 0.08, 0.23), 0.0085, 0.42)
        sole = bevel(prism(fillet([(x, y, 0.012) for x, y in outline], segs=2), "z", 0.0, 0.027), (lambda p, d: p.z > 0.02 and abs(d.z) < 0.2, 0.004), segs=1)
        lace = [tube([(-0.020, -0.052 - 0.019 * i, 0.1240 - 0.0085 * i), (0, -0.054 - 0.019 * i, 0.1295 - 0.0085 * i), (0.020, -0.052 - 0.019 * i, 0.1240 - 0.0085 * i)], 0.0028, 5) for i in range(3)]
        stand = [self.at[0] @ m for m in self.feet]
        part(f"{self.name}_boots", "rubber_boot", boot, at=stand)
        part(f"{self.name}_soles", "rubber_seal", sole, [box(0.064, 0.055, 0.006, (0, 0.030, 0.003))], at=stand, detail=0.6)
        part(f"{self.name}_laces", "fabric_glove", lace, at=stand, detail=0.6)
        self.part("hands", look["hands"], [wrap(f, *self.box([w, w], 0.23), 0.0055, 0.45) for f, w in self.hands], detail=1.2)
        # Head
        face = melt(0.030, placed(skull(), self.head), self.neck)
        self.part("head", look["skin"], wrap(within(face, placed(slab((0, 0, -1), 0.175), self.head)), *self.box([self.head.translation], 0.22), 0.0052, 0.42), detail=1.6)
        lay = lambda f, lo, hi, size: self.laid(wrap(f, lo, hi, size, 0.36))  # noqa: E731
        self.part("lids", look["skin"], [lay(f, (0.031 * k - 0.017, -0.095, -0.011), (0.031 * k + 0.017, -0.060, 0.023), 0.0030) for k, f in zip(SIDES, lids())], detail=1.4)
        self.part("eyes", "skin_eye", [self.laid(ball(0.0128, (0.031 * k, -0.0775, 0.006), 14)) for k in SIDES])
        self.part("iris", "skin_iris", [self.laid(ball(0.0062, (0.031 * k + 0.001, -0.0850, 0.0045), 10)) for k in SIDES])
        lips = melt(0.0015, egg((0, -0.0985, -0.0495), (0.0225, 0.0065, 0.0046)), egg((0, -0.0975, -0.0590), (0.0195, 0.0068, 0.0055)))
        self.part("lips", "skin_lips", lay(carve(0.0015, lips, egg((0, -0.105, -0.0543), (0.024, 0.0065, 0.0010))), (-0.024, -0.106, -0.066), (0.024, -0.090, -0.043), 0.0028))
        shape = skull()
        parts = [within(grown(shape, 0.0045), egg((0, 0.085, 0.005), (0.10, 0.080, 0.075)), lambda p: 0.020 - np.hypot(p[..., 1] - 0.012, p[..., 2] + 0.004) + 0.012 * (np.abs(p[..., 0]) < 0.06))]
        boxes = [((-0.095, 0.0, -0.075), (0.095, 0.125, 0.085), 0.0060)]
        if look.get("beard"):
            mouth = egg((0, -0.10, -0.054), (0.027, 0.03, 0.0125))
            parts.append(carve(0.004, within(grown(shape, 0.0040), melt(0.02, egg((0, -0.075, -0.088), (0.075, 0.060, 0.042)), limb((-0.070, -0.012, -0.03), (-0.045, -0.070, -0.075), 0.020), limb((0.070, -0.012, -0.03), (0.045, -0.070, -0.075), 0.020), egg((0, -0.098, -0.040), (0.034, 0.03, 0.009)))), mouth))
            boxes.append(((-0.085, -0.125, -0.115), (0.085, 0.02, 0.0), 0.0050))
        self.part("hair", "fabric_hair", [lay(f, *b) for f, b in zip(parts, boxes)], [self.laid(wrap(egg((0.032 * k, -0.0915, 0.0275), (0.0185, 0.0070, 0.0042), Matrix.Rotation(rad(6 * k), 3, "Y")), (0.032 * k - 0.021, -0.101, 0.020), (0.032 * k + 0.021, -0.082, 0.035), 0.0028)) for k in SIDES])
        shell, band = helmet(self.head @ Matrix.Rotation(rad(-3), 4, "X"))
        self.part("hat", look["hat"], shell, sharp=50, detail=1.3)
        self.part("hat_band", "plastic_black", band, detail=0.6)
        rim = [(0.0800 * sin(a) * 1.02, 0.010 - 0.112 * cos(a) * (0.90 + 0.10 * cos(a)), 0.006) for a in np.linspace(-82, 82, 15)]
        rows = [[(x * s, 0.010 + (y - 0.010) * s, z + dz * (1 - 0.35 * (i in (0, 14)))) for s, dz in ((1, 0.017), (1.022, 0.017), (1.022, -0.017 + 0.008 * (abs(i - 7) < 2)), (1, -0.017 + 0.008 * (abs(i - 7) < 2)))] for i, (x, y, z) in enumerate(rim)]
        self.part("specs", look["glass"], self.laid(outwards(loft(rows))))
        self.part("temples", "plastic_black", [self.laid(tube([(0.0815 * k, -0.006, 0.012), (0.0835 * k, 0.012, 0.028), (0.0790 * k, 0.045, 0.022)], 0.0024, 6)) for k in SIDES])
        self.part("strap", "plastic_black", [self.laid(tube(curve([(0.0815 * k, -0.012, 0.030), (0.0745 * k, -0.026, -0.030), (0.052 * k, -0.050, -0.092), (0.002 * k, -0.062, -0.1135)], 5), 0.0036, 6, flat=0.6)) for k in SIDES], detail=0.6)

    def laid(self, m):
        m.transform(self.head)
        return m

    def far(self, size):
        """From afar: a few hundred points."""
        look, keep = self.look, 0.40
        self.part("legs", look["legs"], wrap(self.legs, *self.box([*self.hips, *self.knees, *self.ankles], 0.24), size, keep))
        self.part("shirt", look["shirt"], wrap(self.shirt, *self.box([self.on(0, 0, 0), self.on(0, 0, 0.5), *self.shoulders, *self.elbows, *(w for _, w in self.hands)], 0.26), size, keep))
        vest = self.vest(size, keep)
        self.part("vest", look["vest"], vest)
        up = self.on(0, 0, 1) - self.on(0, 0, 0)
        self.part("tape", "reflect_white", [sewn(vest, *between(self.on(0, 0, z), up, 0.028), lift=0.006) for z in (0.015, 0.155)])
        self.part("head", look["skin"], self.laid(ball(1, (0, -0.005, -0.01), 8, (0.075, 0.095, 0.115))))
        self.part("hat", look["hat"], self.laid(outwards(loft([[(0.117 * a * s, -0.02 * (z < 0.06) + 0.145 * b * s, z) for a, b in circle(1, (0, 0), 10)] for s, z in ((1, 0.040), (0.93, 0.085), (0.62, 0.155), (0.15, 0.178))]))))
        part(f"{self.name}_boots", "rubber_boot", box(0.095, 0.26, 0.09, (0, -0.07, 0.045)), at=[self.at[0] @ m for m in self.feet])
        self.part("hands", look["hands"], [ball(0.048, tuple(w), 6) for _, w in self.hands])
