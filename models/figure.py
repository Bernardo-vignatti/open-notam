"""Soft shapes. A shape here is a function that gives, for many points at once, how far each one is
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


def within(body, *others):
    return lambda p: np.maximum.reduce([body(p), *(s(p) for s in others)])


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


# --- Whole people
