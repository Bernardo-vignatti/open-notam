"""How a machine moves: its joints, and where each part is at every moment. Metres, seconds and degrees, Z up, the front faces -Y.

A part that moves names its joint: `part(..., moves="boom")`, or `carried_by("house")` before all the parts on it. What stands still has none.
`moving(...)` then writes what each joint does next to the model, and the package turns that into an animation of the simulator.
A joint only turns and slides, and grows as a whole: the simulator cannot squeeze a part in one direction only.
"""
import json
import math
import os
import sys

import numpy as np
from mathutils import Matrix, Quaternion, Vector

FPS = 30                        # how often the movement is measured, before whatever a straight line already says is left out
TURN, SLIDE = 0.0010, 0.0010    # what may be lost then, in radians and in metres


def about(point, axis, angle):
    """A turn round an axis through a point."""
    return Matrix.Translation(Vector(point)) @ Matrix.Rotation(math.radians(angle), 4, axis) @ Matrix.Translation(-Vector(point))


def slid(x=0.0, y=0.0, z=0.0):
    return Matrix.Translation((x, y, z))


def grown(point, size):
    return Matrix.Translation(Vector(point)) @ Matrix.Scale(size, 4) @ Matrix.Translation(-Vector(point))


def smoothly(seconds, *keys):
    """Values that go from key to key without jerks, and stop where they turn back. keys: (second, value, value...). The last one leads to the first."""
    keys = np.array(keys, float)
    t, v = keys[:, 0], keys[:, 1:]
    t = np.concatenate([[t[-1] - seconds], t, [t[0] + seconds]])
    v = np.vstack([v[-1], v, v[0]])
    step, rise = np.diff(t)[:, None], np.diff(v, axis=0) / np.diff(t)[:, None]
    slope = np.zeros_like(v)
    a, b, h, k = rise[:-1], rise[1:], step[:-1], step[1:]
    same = a * b > 0
    with np.errstate(divide="ignore", invalid="ignore"):
        slope[1:-1] = np.where(same, 3 * (h + k) / ((2 * k + h) / a + (k + 2 * h) / b), 0)
    slope[0], slope[-1] = slope[-2], slope[1]

    def at(now):
        now = (now - t[1]) % seconds + t[1]
        i = min(max(int(np.searchsorted(t, now, "right")) - 1, 0), len(t) - 2)
        s, w = (now - t[i]) / step[i, 0], step[i, 0]
        return (2 * s**3 - 3 * s**2 + 1) * v[i] + (s**3 - 2 * s**2 + s) * w * slope[i] + (3 * s**2 - 2 * s**3) * v[i + 1] + (s**3 - s**2) * w * slope[i + 1]
    return at


# --- Levers and hydraulics, on the YZ plane


def slope(p, q):
    return math.degrees(math.atan2(q[1] - p[1], q[0] - p[0]))


def far(p, q):
    return math.dist(p, q)


def carried(p, q, p_, q_):
    """What takes the point p to p_, and the line from there to q onto the one to q_."""
    return Matrix.Translation((0, *p_)) @ Matrix.Rotation(math.radians(slope(p_, q_) - slope(p, q)), 4, "X") @ Matrix.Translation((0, -p[0], -p[1]))


def on(matrix, p):
    """Where a point of the plane goes."""
    moved = matrix @ Vector((0, *p))
    return moved.y, moved.z


def meet(a, ra, b, rb, side):
    """The point at ra from a and at rb from b, on the left of the way from a to b (side 1) or on its right (-1)."""
    d = far(a, b)
    if not abs(ra - rb) <= d <= ra + rb:
        raise ValueError(f"Arms of {ra:.2f} and {rb:.2f} m cannot meet over {d:.2f} m")
    along = (ra**2 - rb**2 + d**2) / (2 * d)
    up = side * math.sqrt(max(0.0, ra**2 - along**2))
    u = ((b[0] - a[0]) / d, (b[1] - a[1]) / d)
    return a[0] + u[0] * along - u[1] * up, a[1] + u[1] * along + u[0] * up


def side_of(a, b, p):
    return 1 if (b[0] - a[0]) * (p[1] - a[1]) - (b[1] - a[1]) * (p[0] - a[0]) > 0 else -1


class Ram:
    """A hydraulic cylinder from p to q: the joints of its barrel and of its rod, and how far that went in and out."""

    def __init__(self, p, q):
        self.p, self.q, self.long, self.reach = p, q, far(p, q), [0.0, 0.0]

    def __call__(self, p, q):
        more = far(p, q) - self.long
        self.reach = [min(self.reach[0], more), max(self.reach[1], more)]
        barrel = carried(self.p, self.q, p, q)
        way = ((self.q[0] - self.p[0]) / self.long, (self.q[1] - self.p[1]) / self.long)
        return barrel, barrel @ slid(0, way[0] * more, way[1] * more)


class Load:
    """What a bucket takes up and lets go. It comes up from under the ground while the bucket fills, and when that opens it slides out and falls."""
    SPEED = 7.0  # how fast it starts to slide, in metres per second, for each second

    def __init__(self, bucket, way, middle, fills, opens, drop, slides=0.6, deep=1.3, left=0.35):
        """bucket(second): where that is, as a matrix. way: how the load slides out of it. middle: of the load. fills: from and to which second. opens: when it starts to slide.
        drop: metres it falls after that, and then it is gone. slides: for how long it touches the bucket. deep: how far down it starts.
        left: how much of it there is when it lands, as it breaks up on the way."""
        self.bucket, self.way, self.middle, self.fills, self.opens, self.drop, self.slides, self.deep, self.left = bucket, Vector(way).normalized(), Vector(middle), fills, opens, drop, slides, deep, left

    def __call__(self, now):
        start, end = self.fills
        if start <= now < self.opens:
            done = min(1.0, (now - start) / (end - start))
            return slid(z=-self.deep * (1 - done) ** 1.5) @ self.bucket(now)
        out = now - self.opens
        broken = grown(self.middle, 1 - (1 - self.left) * min(1.0, max(0.0, out) / (self.slides + 0.3)))
        if 0 <= out < self.slides:
            return self.bucket(now) @ Matrix.Translation(self.way * self.SPEED / 2 * out**2) @ broken
        out -= self.slides
        left = self.bucket(self.opens + self.slides)
        speed = left.to_3x3() @ self.way * self.SPEED * self.slides
        fallen = speed * out + Vector((0, 0, -4.9 * out**2))
        if out < 0 or -fallen.z > self.drop:
            return slid(z=-6) @ self.bucket(now) @ Matrix.Scale(0.01, 4)
        return Matrix.Translation(fallen) @ left @ Matrix.Translation(self.way * self.SPEED / 2 * self.slides**2) @ broken


# --- Out


def fewer(times, values, loss, off, wide):
    """Leaves out what a straight line between its neighbours already gives. off: how far a value is from that line. wide: if two values are too far apart for one."""
    keep, todo = {0, len(times) - 1}, [(0, len(times) - 1)]
    while todo:
        a, b = todo.pop()
        if b - a < 2:
            continue
        miss = [off(values[i], values[a], values[b], (times[i] - times[a]) / (times[b] - times[a])) for i in range(a + 1, b)]
        worst = (a + b) // 2 if wide(values[a], values[b]) else a + 1 + miss.index(max(miss))
        if wide(values[a], values[b]) or max(miss) > loss:
            keep.add(worst)
            todo += [(a, worst), (worst, b)]
    return sorted(keep)


WAY = Matrix(((1, 0, 0, 0), (0, 0, 1, 0), (0, -1, 0, 0), (0, 0, 0, 1)))  # Blender's axes to those of glTF


def measured(seconds, joints, pose):
    """What each joint does next to the one that carries it, in the axes of glTF."""
    count = max(2, round(seconds * FPS))
    times = [seconds * i / count for i in range(count + 1)]
    poses = [pose(t) for t in times]
    poses[-1] = poses[0]  # it starts again where it ended
    unknown = {name for p in poses for name in p} - set(joints)
    if unknown:
        raise ValueError(f"No such joints: {unknown}")
    made = []
    for name, (parent, at) in joints.items():
        from_ = Vector(joints[parent][1]) if parent else Vector()
        turns, slides, sizes = [], [], []
        for p in poses:
            whole = lambda who: p.get(who, whole(joints[who][0])) if who else Matrix()  # noqa: B023, E731
            local = WAY @ Matrix.Translation(-from_) @ whole(parent).inverted() @ whole(name) @ Matrix.Translation(Vector(at)) @ WAY.inverted()
            slide, turn, size = local.decompose()
            if max(size) - min(size) > 1e-3:
                raise ValueError(f"{name} is squeezed in one direction")
            if turns and turn.dot(turns[-1]) < 0:
                turn.negate()
            turns.append(turn)
            slides.append(slide)
            sizes.append(Vector([sum(size) / 3] * 3))
        joint = dict(name=name, parent=parent, at=list(WAY @ Vector(at)))
        straight = lambda v, a, b, s: (v - a.lerp(b, s)).length  # noqa: E731
        bent = lambda v, a, b, s: 2 * min((v - a.slerp(b, s)).magnitude, (v + a.slerp(b, s)).magnitude)  # noqa: E731
        # Which way a turn goes is only clear between two keys less than half a turn apart.
        wide = lambda a, b: isinstance(a, Quaternion) and a.dot(b) < 0.5  # noqa: E731
        for what, values, loss, off, still in (("turn", turns, TURN, bent, Quaternion()), ("slide", slides, SLIDE, straight, WAY @ (Vector(at) - from_)), ("size", sizes, 0.002, straight, Vector((1, 1, 1)))):
            if max(off(v, still, still, 0) for v in values) <= loss:
                continue
            kept = fewer(times, values, loss, off, wide)
            joint[what] = dict(times=[round(times[i], 4) for i in kept], values=[round(float(v), 6) for i in kept for v in ((values[i].x, values[i].y, values[i].z, values[i].w) if what == "turn" else values[i])])
        made.append(joint)
    return made


moved = [False]


def moving(seconds, joints, pose, spins=(), under=(), bends=False):
    """joints: name -> (the joint that carries it, or None, and the point it turns about). pose(second) -> where each one has taken its parts,
    as a matrix for the whole model, or nothing for one that just goes along. spins: those that turn all the way round, whose paint must
    not keep the shadow of what is next to them now. under: those that go into the ground, and are not seen there.
    bends: the joints are bones, and what is drawn is one skin over all of them: each point follows up to four (see people.py)."""
    moved[0] = True
    with open(os.path.splitext(sys.argv[1])[0] + ".moves.json", "w") as f:
        json.dump(dict(seconds=seconds, spins=list(spins), under=list(under), bends=bends, joints=measured(seconds, joints, pose)), f)


SPINNERS = []           # what turns all the time and by itself, such as the mirror of a beacon
ROUND, ALONE = 0.8, 12  # seconds a turn: 75 flashes a minute, as airports ask. And how long the movement is when nothing else moves


def spinner(parent, at, steps=0, ahead=0.0):
    """A joint that turns round the vertical through a point, and its name. steps: it jumps that many times a turn, as LEDs that light up one after the other. ahead: degrees it starts with."""
    SPINNERS.append(dict(name=f"spin_{len(SPINNERS)}", parent=parent, at=at, steps=steps, ahead=ahead))
    return SPINNERS[-1]["name"]


def spun(path):
    """Puts the spinners with what `moving` wrote, if it did."""
    file = os.path.splitext(path)[0] + ".moves.json"
    if not SPINNERS:
        return
    plan = json.load(open(file)) if moved[0] else dict(seconds=ALONE, spins=[], under=[], bends=False, joints=[])
    for i, one in enumerate(SPINNERS):
        # Whole turns, for it to start again where it ended. Two on a machine are never quite together.
        turns = max(1, round(plan["seconds"] / ROUND)) + i
        every = plan["seconds"] / turns / (one["steps"] or 4)
        times, angles = [], []
        for k in range(turns * (one["steps"] or 4) + 1):
            angle = one["ahead"] + 360 / (one["steps"] or 4) * k
            if one["steps"] and k:
                times.append(every * k - 0.004)
                angles.append(angle - 360 / one["steps"])
            times.append(every * k)
            angles.append(angle)
        half = [math.radians(a) / 2 for a in angles]
        plan["joints"].append(dict(name=one["name"], parent=one["parent"], at=list(WAY @ Vector(one["at"])), turn=dict(times=[round(t, 4) for t in times], values=[round(v, 6) for h in half for v in (0.0, math.sin(h), 0.0, math.cos(h))])))
    with open(file, "w") as f:
        json.dump(plan, f)


class Moves:
    """What `moving` wrote, to put the parts where they are at a moment."""

    def __init__(self, path):
        given = json.load(open(path)) if os.path.exists(path) else dict(seconds=0, joints=[], under=[])
        self.seconds, self.joints, self.under, self.bends = given["seconds"], given["joints"], given["under"], given.get("bends", False)

    def __call__(self, now):
        """Joint -> the matrix that takes its parts from where they are in the model to where they are at that second."""
        here = {None: Matrix()}
        for joint in self.joints:
            def value(what, still):
                if what not in joint:
                    return still
                times, size = joint[what]["times"], len(still)
                i = min(max(int(np.searchsorted(times, now, "right")) - 1, 0), len(times) - 2)
                a, b = (type(still)(joint[what]["values"][size * j:size * (j + 1)]) for j in (i, i + 1))
                s = (now - times[i]) / (times[i + 1] - times[i])
                if what != "turn":
                    return a.lerp(b, s)
                a, b = (Quaternion((q[3], q[0], q[1], q[2])) for q in (a, b))
                return a.slerp(b, s)
            parent = next((Vector(j["at"]) for j in self.joints if j["name"] == joint["parent"]), Vector())
            slide, turn, size = value("slide", Vector(joint["at"]) - parent), value("turn", Quaternion()), value("size", Vector((1, 1, 1)))
            here[joint["name"]] = here[joint["parent"]] @ Matrix.LocRotScale(slide, turn, size)
        return {name: WAY.inverted() @ m @ Matrix.Translation(-next((Vector(j["at"]) for j in self.joints if j["name"] == name), Vector())) @ WAY for name, m in here.items()}


# --- Skins


GROUND = "ground"  # the bone of what lies there next to somebody: all of a skin follows one, and this one stays
BONES = ("_BONE_A", "_BONE_B", "_BONE_C")  # which four bones a point follows, by number, and how much each: eight numbers, in the nine of three attributes


def followed(mesh):
    """For each point of a mesh, the numbers of its bones and how much it follows each. None if it is not a skin."""
    if BONES[0] not in mesh.attributes:
        return None
    nine = np.empty((3, len(mesh.vertices) * 3), np.float32)
    for row, name in zip(nine, BONES):
        mesh.attributes[name].data.foreach_get("vector", row)
    nine = np.concatenate([row.reshape(-1, 3) for row in nine], 1)
    return np.rint(nine[:, :4]).astype(int), nine[:, 4:8] / np.maximum(nine[:, 4:8].sum(1, keepdims=True), 1e-9)


def follow(mesh, which, share):
    """Writes that in a mesh."""
    nine = np.concatenate([which, share, np.zeros((len(which), 1))], 1).astype(np.float32)
    for i, name in enumerate(BONES):
        kept = mesh.attributes.get(name) or mesh.attributes.new(name, "FLOAT_VECTOR", "POINT")
        kept.data.foreach_set("vector", nine[:, i * 3:i * 3 + 3].ravel())


def skinned(points, which, share, names, here):
    """Where the points of a skin are. names: of the bones, in their order. here: what Moves gives for that second."""
    matrices = np.array([here[n] for n in names])
    spots = np.concatenate([points, np.ones((len(points), 1))], 1)
    return np.einsum("pb,pbij,pj->pi", share, matrices[which], spots)[:, :3]
