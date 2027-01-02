# texture: 1024
# Red flag that marks what may not be used on a Canadian aerodrome: 0.60 m square, on a staff in a heavy rubber foot. The wind comes from the front (-Y), and it waves. Metres, Z up.
# joined: staff *, collar *, band *, cloth *, hem *, seam *, stitches *
from kit import *
import moves
from moves import about, moving

FINISHES["fabric_signal"] = dict(color=(0.80, 0.030, 0.030), rough=0.72)
FINISHES["plastic_rod"] = dict(color=(0.86, 0.86, 0.83), rough=0.38)
SIZE, TALL, LOW = 0.60, 1.24, 0.60      # of the cloth, how high the staff is, and where the cloth starts
FOLDS = 6                               # bones along it, one after the other
STEP = SIZE / FOLDS
SAG = lambda u: 0.085 * u**2            # noqa: E731 - its free end hangs lower


def cloth(nx, nz, thick, us=(0, 1), vs=(0, 1)):
    """Both faces of it, as one thin solid, from the staff to its free end and from its foot to its top. us and vs: only that part of it."""
    rows = []
    for side in SIDES:
        for i in range(nx + 1):
            u = us[0] + (us[1] - us[0]) * i / nx
            for j in range(nz + 1):
                v = vs[0] + (vs[1] - vs[0]) * j / nz
                # It is pulled to the staff by its corners, and its free edge is not quite straight.
                z = LOW + SIZE * v - SAG(u) * (1.15 - 0.3 * v) + 0.010 * u * math.sin(9 * v)
                wave = 0.012 * u * math.sin(7.0 * u - 1.9 * v) + 0.005 * u * math.sin(15 * u + 5 * v)
                rows.append((wave + side * thick / 2, 0.014 + SIZE * u * (0.985 - 0.015 * v), z))
    at = lambda s, i, j: s * (nx + 1) * (nz + 1) + i * (nz + 1) + j  # noqa: E731
    faces = []
    for i in range(nx):
        for j in range(nz):
            a = [at(0, i, j), at(0, i + 1, j), at(0, i + 1, j + 1), at(0, i, j + 1)]
            b = [at(1, i, j), at(1, i, j + 1), at(1, i + 1, j + 1), at(1, i + 1, j)]
            faces += [a[::-1], b[::-1]]
    edge = [(i, 0) for i in range(nx)] + [(nx, j) for j in range(nz)] + [(i, nz) for i in range(nx, 0, -1)] + [(0, j) for j in range(nz, 0, -1)]
    for (i, j), (p, q) in zip(edge, edge[1:] + edge[:1]):
        faces.append([at(0, i, j), at(0, p, q), at(1, p, q), at(1, i, j)])
    return outwards(mesh(rows, faces))


def bound(m):
    """Which bones each point follows: none at the staff, and then those of the folds."""
    spots = np.empty(len(m.vertices) * 3, np.float32)
    m.vertices.foreach_get("co", spots)
    u = np.clip((spots.reshape(-1, 3)[:, 1] - 0.014) / STEP, 0, FOLDS)
    low = np.clip(np.floor(u - 0.5), -1, FOLDS - 1)
    share = np.clip(u - 0.5 - low, 0, 1)
    which = np.zeros((len(u), 4))
    which[:, 0], which[:, 1] = low + 1, np.minimum(low + 2, FOLDS)   # 0 is what stands still
    parts_ = np.zeros((len(u), 4))
    parts_[:, 0], parts_[:, 1] = 1 - share, share
    moves.follow(m, which.astype(int), parts_)
    return m


if LOD:
    part("base", "rubber_tyre", turned([(0, 0), (0, 0.19), (0.05, 0.17), (0.09, 0.05), (0.09, 0)], 8 if LOD == 2 else 5, "z"))
    part("staff", "plastic_rod", cyl(0.012, TALL - 0.06, "z", (0, 0, TALL / 2 + 0.03), 5 if LOD == 2 else 3))
    part("cloth", "fabric_signal", bound(cloth(*((8, 3) if LOD == 2 else (4, 1)), 0.006)))
    save()

part("base", "rubber_tyre", bevel(turned([(0.0, 0.0), (0.0, 0.196), (0.026, 0.196), (0.040, 0.182), (0.056, 0.094), (0.086, 0.050), (0.110, 0.044), (0.110, 0.0)], 36, "z"), (lambda p, d: p.z > 0.02, 0.004), segs=2))
part("collar", "metal_zinc", cyl(0.0205, 0.040, "z", (0, 0, 0.128), 20, 0.003), cyl(0.0055, 0.050, "x", (0, 0, 0.130), 8))
part("staff", "plastic_rod", cyl(0.0115, TALL - 0.10, "z", (0, 0, 0.10 + (TALL - 0.10) / 2), 16), detail=1.2)
part("knob", "plastic_black", turned([(TALL - 0.012, 0), (TALL - 0.012, 0.0155), (TALL + 0.006, 0.0165), (TALL + 0.016, 0.010), (TALL + 0.018, 0)], 16, "z"), detail=0.6)
part("band", "reflect_red", [cyl(0.0122, 0.10, "z", (0, 0, z), 16) for z in (0.27, 0.45)])
# The sleeve that the staff goes through, sewn to the cloth, and the stitches of the hems as a second layer on it.
sleeve = turned([(LOW, 0.0125), (LOW, 0.0165), (LOW + SIZE, 0.0165), (LOW + SIZE, 0.0125)], 18, "z")
part("hem", "fabric_signal", bound(sleeve), detail=1.0)
part("cloth", "fabric_signal", bound(cloth(40, 26, 0.0016)), detail=1.9, sharp=70)
# Its edges are folded over and sewn: thicker, with a row of stitches.
edges = [((0.03, 1), (0.001, 0.035)), ((0.03, 1), (0.965, 0.999)), ((0.962, 0.999), (0.035, 0.965))]
part("seam", "fabric_signal", [bound(cloth(*((40, 1) if u[1] - u[0] > 0.5 else (1, 26)), 0.0042, u, v)) for u, v in edges], detail=1.6, sharp=70)
part("stitches", "fabric_paper", [bound(cloth(1, 1, 0.0050, (a, a + 0.011), (v, v + 0.0035))) for v in (0.030, 0.9665) for a in np.arange(0.045, 0.96, 0.0225)] + [bound(cloth(1, 1, 0.0050, (0.9655, 0.9690), (b, b + 0.011))) for b in np.arange(0.05, 0.94, 0.0225)], detail=0.5)
part("tie", "trim_cable", [bound(torus(0.0172, 0.0022, (0, 0, z), "z", 18, 6)) for z in (LOW + 0.035, LOW + SIZE - 0.035)], detail=0.5)

# --- The wave runs from the staff to the free end, and a slower gust takes all of it to one side and back.
EVERY = 8.0


def pose(t):
    turn_, here, out = 360 * t / EVERY, Matrix(), {}
    for i in range(FOLDS):
        u = (i + 1) / FOLDS
        bend = (13 + 21 * u) * sin(9 * turn_ - 82 * i) + 7 * sin(14 * turn_ - 120 * i) * u + (2.4 if i else 7) * sin(turn_ + 40) + 2 * sin(2 * turn_ - 30 * i)
        fall = (1.1 + 0.8 * sin(turn_ + 200) + 0.5 * sin(3 * turn_)) * (1.4 - u)
        at_ = (0, 0.014 + STEP * i, LOW + SIZE / 2)
        here = here @ about(at_, "Z", bend) @ about(at_, "X", -fall)
        out[f"fold_{i}"] = here
    return out


joints = {moves.GROUND: (None, (0, 0, 0))}
for i_ in range(FOLDS):
    joints[f"fold_{i_}"] = (f"fold_{i_ - 1}" if i_ else None, (0, 0.014 + STEP * i_, LOW + SIZE / 2))
moving(EVERY, joints, pose, bends=True)
save()
