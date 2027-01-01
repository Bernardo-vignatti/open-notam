"""People. The body, its shapes and its skeleton come from MakeHuman's base (CC0, packed by human/pack.py). The poses, the clothes and the
gear are made here: cloth is cut round the body and then falls into place, so that it folds where the body bends."""
from pathlib import Path

from figure import *  # bpy comes in here, and mathutils with it
from mathutils.kdtree import KDTree

import moves

DATA = {k: v for k, v in np.load(Path(__file__).parent / "human/base.npz").items()}
BONES, NAMES = [str(b) for b in DATA["bones"]], [str(n) for n in DATA["names"]]
N_BODY = 13380
unit = lambda a: np.asarray(a, float) / max(np.linalg.norm(a), 1e-12)  # noqa: E731


def square(a, b):
    """Three axes: a, what is left of b across it, and the third."""
    a = unit(a)
    b = unit(np.asarray(b, float) - a * np.dot(a, b))
    return np.stack([a, b, np.cross(a, b)], 1)


def twist(axis, degrees):
    return np.array(Matrix.Rotation(rad(degrees), 3, Vector(axis)))


def part_way(r, t):
    """A share of a turn."""
    q = Matrix(r.tolist()).to_quaternion()
    return np.array(Matrix.Identity(3).to_quaternion().slerp(q, t).to_matrix())


class Body:
    """Somebody standing with the arms out. man: 1 or 0, age in years, kin: shares of african, asian and caucasian, build: muscle and weight
    from 0, tall: -1 to 1, shapes: any other of NAMES."""

    def __init__(self, man=1, age=35, kin=(0, 0, 1), muscle=0.3, weight=0.0, tall=0.0, **shapes):
        v = DATA["v"].astype(float).copy()
        old = min(1, max(0, (age - 25) / 65))
        who, mix = "male" if man else "female", {}
        for share, k in zip(kin, ("african", "asian", "caucasian")):
            mix[f"{k}-{who}-young"], mix[f"{k}-{who}-old"] = share * (1 - old), share * old
        if man:
            mix["universal-male-young-maxmuscle-averageweight"] = muscle
            mix["universal-male-young-averagemuscle-maxweight"] = weight
        mix[f"height-{who}-young-averagemuscle-averageweight-{'max' if tall > 0 else 'min'}height"] = abs(tall)
        mix.update({k.replace("_", "-"): w for k, w in shapes.items()})
        for name, w in mix.items():
            if abs(w) < 1e-4:
                continue
            i = NAMES.index(name)
            a, b = DATA["start"][i], DATA["start"][i + 1]
            np.add.at(v, DATA["index"][a:b].astype(int), DATA["delta"][a:b] / 20_000 * w)
        v[:, 2] -= v[:N_BODY, 2].min()
        self.v = v
        ends = lambda end: np.array([v[DATA[end][a:b].astype(int)].mean(0) for a, b in zip(DATA[end + "_at"], DATA[end + "_at"][1:])])  # noqa: E731
        self.heads, self.tails = ends("heads"), ends("tails")
        self.weight = np.zeros((len(v), len(BONES)))
        self.weight[tuple(DATA["at"].astype(int).T)] = DATA["weight"] / 65535
        self.height = v[:N_BODY, 2].max()

    def joint(self, name):
        return self.heads[BONES.index(name)]


class Pose:
    """Where each bone is. turns: for each bone, how far it is turned from the way it stands, in the world. move: where the root goes."""

    def __init__(self, body, root, turns):
        self.turns, self.places = np.zeros((len(BONES), 3, 3)), np.zeros((len(BONES), 3))
        for i, name in enumerate(BONES):
            p = DATA["parents"][i]
            self.turns[i] = turns.get(name, self.turns[p] if p >= 0 else np.eye(3))
            self.places[i] = root if p < 0 else self.places[p] + self.turns[p] @ (body.heads[i] - body.heads[p])
        self.body = body

    def joint(self, name):
        return self.places[BONES.index(name)]

    def turn(self, name):
        return self.turns[BONES.index(name)]

    def skin(self, points, weight):
        out = np.zeros_like(points)
        for i in np.flatnonzero(weight.max(0) > 0):
            w = weight[:, i:i + 1]
            out += w * ((points - self.body.heads[i]) @ self.turns[i].T + self.places[i])
        return out / np.maximum(weight.sum(1, keepdims=True), 1e-9)


def joint_between(what, a, c, first, second, hint):
    """reach(), but says who cannot get there, and by how much."""
    try:
        return np.array(reach(a, c, first, second, hint))
    except ValueError:
        if os.environ.get("REACH"):  # to draft a movement: as near as it gets
            print(f"REACH {what}: {np.linalg.norm(np.subtract(c, a)) - first - second:.3f} m too far")
            return np.array(a) + unit(np.subtract(c, a)) * first + np.array(hint) * 0.02
        raise ValueError(f"{what}: {np.linalg.norm(np.subtract(c, a)):.3f} m away, and the bones make {first + second:.3f} m. Nearest: {np.round(np.add(a, unit(np.subtract(c, a)) * (first + second) * 0.97), 3)}")


SPINE = ("spine05", "spine04", "spine03", "spine02", "spine01")
FORWARD = np.array([0, -1.0, 0])


class Hand:
    """What a hand does. at: a point it has to be at, which lies `along` metres from the wrist to the fingers, `off` metres out of the palm and `aside` metres to the thumb. fingers, palm: where they point.
    How far each joint closes. A hand may turn round `axis` (up to `free` degrees each way) and round its palm (`slant`, from and to): of all
    those ways, the arm takes the one that is the most comfortable. hangs: instead of `at`, the way the arm hangs down from the shoulder. either: the thumb may be at either end of what it holds."""

    def __init__(self, at, fingers, palm, curl=(18, 22, 12), thumb=(10, 10, 12, 8), spread=0, along=0.0, off=0.0, aside=0.0, axis=None, free=0, slant=(0, 0), hangs=None, either=False):
        self.fingers, self.palm = unit(fingers), np.asarray(palm, float)
        self.palm = unit(self.palm - self.fingers * np.dot(self.palm, self.fingers))
        self.at, self.along, self.off, self.axis, self.free, self.slant = np.array(at, float), along, off, axis, free, slant
        self.curl, self.thumb, self.spread, self.aside, self.hangs, self.either = curl, thumb, spread, aside, hangs, either
        self.wrist, self.elbow = self.at - self.fingers * along - self.palm * off, None

    @classmethod
    def there(cls, wrist, fingers, palm, elbow, like):
        """Exactly there, with nothing to choose. elbow: where it points, next to the chest. like: the hand it gets its fingers from."""
        hand = cls(wrist, fingers, palm, curl=like.curl, thumb=like.thumb, spread=like.spread)
        hand.elbow = np.array(elbow, float)
        return hand

    def ways(self, k):
        if self.either:  # the same bar, with the thumb to the other end
            self.either = False
            yield from self.ways(k)
            self.fingers = -self.fingers
        for turn_ in np.linspace(-self.free, self.free, 2 * round(self.free / 8) + 1) if self.free else [0]:
            r = twist(self.axis, turn_) if self.free else np.eye(3)
            palm = r @ self.palm
            for lean in np.linspace(*self.slant, 2 + round((self.slant[1] - self.slant[0]) / 8)) if self.slant[0] != self.slant[1] else [self.slant[0]]:
                fingers = twist(palm, lean) @ r @ self.fingers
                yield self.at - fingers * self.along - palm * self.off - k * np.cross(palm, fingers) * self.aside, fingers, palm


# What a wrist does without strain, in degrees: (bent back, bent in), (to the thumb, to the little finger), and how far the forearm turns (palm up, palm down). Then what it can do at all.
EASY, MOST = ((-38, 18), (-8, 20), (-60, 62)), ((-66, 50), (-20, 36), (-88, 88))


def wrist_of(k, shoulder, elbow, wrist, fingers, palm):
    """The three angles of a wrist, for many elbows at once. k: -1 right, 1 left."""
    lower = wrist - elbow
    lower = lower / np.linalg.norm(lower, axis=-1, keepdims=True)
    inner = shoulder - elbow
    inner = inner - lower * (inner * lower).sum(-1, keepdims=True)
    inner = inner / np.maximum(np.linalg.norm(inner, axis=-1, keepdims=True), 1e-6)  # the side the arm closes to
    middle = k * np.cross(lower, inner)
    thumb = k * np.cross(palm, fingers)
    ahead = lower @ fingers
    # The palm as it would be with the hand straight on the forearm.
    bent, side = np.degrees(np.arctan2(-(lower @ palm), ahead)), np.degrees(np.arctan2(lower @ thumb, np.hypot(ahead, lower @ palm)))
    flat = palm - lower * (lower @ palm)[..., None] if lower.ndim == 1 else palm[None] - lower * (lower @ palm)[:, None]
    other = -k * np.cross(thumb, lower)  # where the palm would face, from the thumb
    flat = np.where(np.linalg.norm(flat, axis=-1, keepdims=True) > 0.6, flat, other)
    return bent, side, np.degrees(np.arctan2(-(flat * inner).sum(-1), (flat * middle).sum(-1)))


def comfortable(k, hand, shoulder, first, second, chest, wanted, heart):
    """Turns the hand and the elbow until the arm is at ease. wanted: where the elbow should rather be. heart: the middle of the chest."""
    best = None
    for wrist, fingers, palm in hand.ways(k):
        way = wrist - shoulder
        far = np.linalg.norm(way)
        if far > (first + second) * 0.995:
            continue
        way = way / far
        x = (first ** 2 - second ** 2 + far ** 2) / (2 * far)
        r = math.sqrt(max(1e-6, first ** 2 - x ** 2))
        u = unit(np.cross(way, (0.3, 0.9, 0.2)))
        v = np.cross(way, u)
        a = np.linspace(0, 2 * np.pi, 72, endpoint=False)[:, None]
        out = np.cos(a) * u + np.sin(a) * v
        elbow = shoulder + way * x + out * r
        angles = wrist_of(k, shoulder, elbow, wrist, fingers, palm)
        cost = np.zeros(len(a))
        for got, (low, high), (least, most) in zip(angles, EASY, MOST):
            cost += (np.maximum(0, np.maximum(low - got, got - high)) / 12) ** 2 + (np.maximum(0, np.maximum(least - got, got - most)) / 4) ** 2 + ((got - (low + high) / 2) / 70) ** 2
        ask = wanted - way * np.dot(wanted, way)
        cost += 1.6 * (1 - out @ unit(ask)) ** 1.5
        # Not through the trunk: the elbow, and the middle of the forearm.
        for spots, room in ((elbow, 1.0), ((elbow + wrist) / 2, 0.85), ((elbow + shoulder) / 2, 0.55)):
            inside = (spots - heart) @ chest
            q = np.hypot(inside[:, 0] / 0.235, inside[:, 1] / 0.185)
            cost += np.where(np.abs(inside[:, 2]) < 0.42, np.maximum(0, room - q) * 14, 0)
        i = int(np.argmin(cost))
        if best is None or cost[i] < best[0]:
            best = cost[i], wrist, fingers, palm, out[i], [float(x[i]) for x in angles]
    return best


class Stance:
    """Everything a pose is made from. hips: where the middle of the hips is, with None for as high as the legs allow. lean, roll, turn: the trunk. feet: for the right and the left,
    (x, y, height of the ankle above standing, yaw, pitch). hands: Hand for the right and the left. elbows, knees: where they point."""

    def __init__(self, body, hips, lean=0, roll=0, turn=0, bend=0.5, feet=((-0.12, 0, 0, -8, 0), (0.12, 0, 0, 8, 0)), hands=(None, None), nod=0, face=0, tilt=0,
                 elbows=((-0.45, 0.45, -1), (0.45, 0.45, -1)), knees=((-0.12, -1, 0), (0.12, -1, 0)), shrug=(0, 0)):
        spin = lambda x, y, z: np.array(Matrix.Rotation(rad(z), 3, "Z") @ Matrix.Rotation(rad(x), 3, "X") @ Matrix.Rotation(rad(y), 3, "Y"))  # noqa: E731
        t, b = {}, body
        self.hands, self.numbers = hands, [lean, roll, turn, bend, nod, face, tilt, *(v for foot in feet for v in foot), *(v for knee in knees for v in knee), *shrug]
        pelvis = spin(lean * (1 - bend), roll * 0.35, turn * 0.35)
        t["root"] = pelvis
        middle = (b.joint("upperleg01.L") + b.joint("upperleg01.R")) / 2
        if hips[2] is None:
            high = []
            for side, k, (x, y, up, *_) in zip("RL", SIDES, feet):
                leg = [b.joint(f"{n}.{side}") for n in ("upperleg01", "lowerleg01", "foot")]
                off = pelvis @ (leg[0] - middle)
                flat, long = math.hypot(hips[0] + off[0] - x, hips[1] + off[1] - y), 0.994 * (np.linalg.norm(leg[1] - leg[0]) + np.linalg.norm(leg[2] - leg[1]))
                high.append(leg[2][2] + up + math.sqrt(max(0.01, long ** 2 - flat ** 2)) - off[2])
            hips = (hips[0], hips[1], min(high))
        self.hips = hips
        root = np.array(hips, float) + pelvis @ (b.joint("root") - middle)
        for i, name in enumerate(SPINE):
            k = (i + 1) / len(SPINE)
            t[name] = spin(lean * (1 - bend + bend * k), roll * (0.35 + 0.65 * k), turn * (0.35 + 0.65 * k))
        chest = t["spine01"]
        look = spin(lean * 0.35 + nod, tilt, turn * 0.5 + face)
        for name, k in (("neck01", 0.25), ("neck02", 0.5), ("neck03", 0.75), ("head", 1.0)):
            t[name] = part_way(look @ chest.T, k) @ chest
        p = Pose(b, root, t)
        for side, k, hand, hint, up in zip("RL", SIDES, hands, elbows, shrug):
            if hand is None:
                continue
            s = lambda n: f"{n}.{side}"  # noqa: E731, B023
            rest = [b.joint(s(n)) for n in ("upperarm01", "lowerarm01", "wrist")]
            # The shoulder follows an arm that is lifted or stretched.
            away = chest.T @ (hand.wrist - p.joint(s("upperarm01")))
            lift = math.degrees(math.atan2(away[2], math.hypot(away[0], away[1])))
            fore = math.degrees(math.atan2(-away[1], max(0.15, abs(away[0])))) * min(1, np.linalg.norm(away) / 0.5)
            t[s("clavicle")] = chest @ twist((0, 1, 0), -k * (0.13 * max(0, lift + 20) + up)) @ twist((0, 0, 1), -k * 0.14 * fore)
            t[s("shoulder01")] = chest @ twist((0, 1, 0), -k * (0.22 * max(0, lift + 20) + up)) @ twist((0, 0, 1), -k * 0.20 * fore)
            p = Pose(b, root, t)
            shoulder = p.joint(s("upperarm01"))
            first, second = np.linalg.norm(rest[1] - rest[0]), np.linalg.norm(rest[2] - rest[1])
            if hand.hangs is not None:
                hand.at = shoulder + unit(hand.hangs) * (first + second) * 0.965 + hand.fingers * hand.along + hand.palm * hand.off
            best = None if hand.elbow is not None else comfortable(k, hand, shoulder, first, second, chest, chest @ np.array(hint, float), (p.joint("spine01") + p.joint("spine03")) / 2)
            if hand.elbow is not None:
                hint = hand.elbow
            if best:
                _, hand.wrist, hand.fingers, hand.palm, hint, angles = best
                hint = chest.T @ hint
                strained = [f"{what} {got:.0f}" for what, got, (least, most) in zip(("bent", "to the side", "turned"), angles, MOST) if not least - 3 < got < most + 3]
                if strained and not os.environ.get("ARMS"):
                    raise ValueError(f"arm {side}: nobody holds a hand like that: {', '.join(strained)}. ARMS=1 shows the angles")
                if os.environ.get("ARMS"):
                    print(f"ARM {side}: wrist bent {angles[0]:.0f} (easy {EASY[0]}), to the side {angles[1]:.0f} {EASY[1]}, forearm turned {angles[2]:.0f} {EASY[2]}, arm {np.linalg.norm(hand.wrist - shoulder) / (first + second):.2f} of its length" + (f"  STRAINED: {', '.join(strained)}" if strained else ""))
            hand.elbow = unit(hint)
            elbow = joint_between(f"arm {side}", shoulder, hand.wrist, first, second, chest @ np.array(hint, float))
            upper, lower = elbow - shoulder, hand.wrist - elbow
            inner = lower - unit(upper) * np.dot(lower, unit(upper))  # the side the arm closes to
            r_up = square(upper, inner) @ square(rest[1] - rest[0], FORWARD).T
            hinge, rest_hinge = np.cross(unit(upper), unit(inner)), np.cross(unit(rest[1] - rest[0]), FORWARD)
            r_low = square(lower, np.cross(hinge, lower)) @ square(rest[2] - rest[1], np.cross(rest_hinge, rest[2] - rest[1])).T
            fingers, palm = self.hand_axes(b, side)
            r_hand = square(hand.fingers, hand.palm) @ square(fingers, palm).T
            along = unit(lower)
            # How far the hand is turned round the forearm, which the forearm shares out along itself.
            rel = Matrix((r_hand @ r_low.T).tolist()).to_quaternion()
            angle = math.degrees(2 * math.atan2(np.dot(np.array(rel)[1:], along), rel[0]))
            angle = (angle + 180) % 360 - 180
            part_up = square(upper, chest @ np.array(hint, float) * -1) @ square(rest[1] - rest[0], FORWARD).T
            t[s("upperarm01")], t[s("upperarm02")] = (r_up if np.linalg.norm(inner) > 0.02 else part_up), r_up
            t[s("lowerarm01")], t[s("lowerarm02")] = twist(along, angle * 0.25) @ r_low, twist(along, angle * 0.68) @ r_low
            t[s("wrist")] = r_hand
            self.close(b, t, side, hand, r_hand, fingers, palm)
        for side, k, foot, hint in zip("RL", SIDES, feet, knees):
            s = lambda n: f"{n}.{side}"  # noqa: E731, B023
            rest = [b.joint(s(n)) for n in ("upperleg01", "lowerleg01", "foot")]
            x, y, up, yaw, pitch = foot
            hip, ankle = p.joint(s("upperleg01")), np.array([x, y, rest[2][2] + up])
            knee = joint_between(f"leg {side}", hip, ankle, np.linalg.norm(rest[1] - rest[0]), np.linalg.norm(rest[2] - rest[1]), hint)
            upper, lower = knee - hip, ankle - knee
            r_up = square(upper, np.array(hint, float)) @ square(rest[1] - rest[0], FORWARD).T
            bent = upper - unit(lower) * np.dot(upper, unit(lower))
            r_low = square(lower, bent if np.linalg.norm(bent) > 0.03 else np.array(hint, float)) @ square(rest[2] - rest[1], FORWARD).T
            t[s("upperleg01")] = t[s("upperleg02")] = r_up
            t[s("lowerleg01")] = t[s("lowerleg02")] = r_low
            out = math.degrees(math.atan2(*(b.tails[BONES.index(s("foot"))] - rest[2])[:2] * (1, -1)))
            t[s("foot")] = np.array(Matrix.Rotation(rad(yaw), 3, "Z") @ Matrix.Rotation(rad(pitch), 3, "X") @ Matrix.Rotation(rad(-out), 3, "Z"))
        self.turns, self.root, self.pose, self.body = t, root, Pose(b, root, t), b

    @staticmethod
    def hand_axes(b, side):
        """As it stands: the way the fingers point, and the way the palm faces."""
        wrist, index, middle, little = (b.joint(f"{n}.{side}") for n in ("wrist", "finger2-1", "finger3-1", "finger5-1"))
        fingers = unit(middle - wrist)
        palm = np.cross(fingers, index - little) * (-1 if side == "R" else 1)
        return fingers, unit(palm)

    @staticmethod
    def close(b, t, side, hand, r_hand, fingers, palm):
        for f in range(2, 6):
            t[f"metacarpal{f - 1}.{side}"] = r_hand
            way = b.joint(f"finger{f}-2.{side}") - b.joint(f"finger{f}-1.{side}")
            axis, total = unit(np.cross(unit(way), palm)), 0
            curl = hand.curl[f - 2] if isinstance(hand.curl[0], (tuple, list)) else hand.curl
            # The body stands with its fingers wide open. At ease they lie side by side.
            open_ = math.degrees(math.atan2(np.dot(np.cross(fingers, way), palm), np.dot(way, fingers)))
            fan = twist(palm, (1 if side == "L" else -1) * hand.spread * (3.5 - f) - 0.9 * open_)
            for j in range(3):
                total += curl[j]
                t[f"finger{f}-{j + 1}.{side}"] = r_hand @ fan @ twist(axis, total)
        # The thumb: round the palm, then across, then its two joints.
        way = b.joint(f"finger1-3.{side}") - b.joint(f"finger1-1.{side}")
        side_ = np.cross(palm, fingers) * (-1 if side == "L" else 1)  # to the little finger
        bend, over = unit(np.cross(unit(way), side_)), unit(np.cross(unit(way), palm))
        round_, across, second, third = hand.thumb
        base = twist(over, round_) @ twist(bend, across)
        t[f"finger1-1.{side}"] = r_hand @ base
        t[f"finger1-2.{side}"] = r_hand @ base @ twist(unit(bend + 0.35 * over), second)
        t[f"finger1-3.{side}"] = r_hand @ base @ twist(unit(bend + 0.35 * over), second + third)

    def at(self, t):
        """The pose on the way there: 0 standing with the arms out, 1 done."""
        b = self.body
        start = b.joint("root")
        return Pose(b, start + (self.root - start) * t, {n: part_way(r, t) for n, r in self.turns.items()})


def grasp(body, side, at, bar, back, r, tight=1.0, free=80, slant=(-14, 14), either=False):
    """A hand closed round a bar of radius r. bar: the way it runs, to the side of the thumb. back: from the bar to the back of the hand, more or less: the hand turns round the bar until the wrist is at ease."""
    bar, back = unit(bar), np.asarray(back, float)
    back = unit(back - bar * np.dot(back, bar))
    fingers = np.cross(back, bar) * (1 if side == "L" else -1)
    size = np.linalg.norm(body.joint(f"finger3-1.{side}") - body.joint(f"wrist.{side}"))
    k = float(np.interp(r, (0.010, 0.017, 0.025, 0.040), (1.12, 1.0, 0.86, 0.62))) * tight
    return Hand(at, fingers, -back, curl=[(66 * k + d, 84 * k, 42 * k) for d in (-4, 0, 3, 8)], thumb=(46, 30, 28, 34), along=size * 0.86, off=r + 0.017, axis=bar, free=free, slant=slant, either=either)


def loose(k, ahead=0.12, turned=0.15, out=0.12):
    """A hand that hangs beside the body: the palm to the leg, each finger a little more closed than the one before."""
    return Hand((k * 0.3, 0, 0.9), (-0.06 * k, -ahead, -1), (-k, turned, 0), curl=[(12, 20, 10), (18, 26, 13), (24, 30, 15), (29, 34, 18)], thumb=(20, 8, 14, 12), hangs=(out * k, -ahead * 0.7, -1))


def pinch(body, side, at, fingers, palm, axis, free=50):
    """The thumb and the first finger meet at a small thing, the others half closed. axis: what the hand may turn round."""
    hand = Hand(at, fingers, palm, curl=[(40, 34, 20), (48, 40, 24), (54, 46, 26), (58, 50, 28)], thumb=(34, 16, 16, 18), axis=axis, free=free)
    ways, palm_ = Stance.hand_axes(body, side)
    t = {}
    Stance.close(body, t, side, hand, np.eye(3), ways, palm_)
    ends = []
    for f in (1, 2):
        names = [f"finger{f}-{j}.{side}" for j in (1, 2, 3)]
        heads = [body.joint(n) for n in names] + [body.tails[BONES.index(names[2])]]
        spot_ = heads[0]
        for n, a, b in zip(names, heads, heads[1:]):
            spot_ = spot_ + t[n] @ (b - a)
        ends.append(spot_ - body.joint(f"wrist.{side}"))
    middle = (ends[0] + ends[1]) / 2
    hand.along, hand.off, hand.aside = middle @ ways, middle @ palm_, middle @ np.cross(palm_, ways) * (-1 if side == "R" else 1)
    return hand


def over(body, at, fingers):
    """A hand that rests on top of the other one. at: where the palm touches it."""
    size = np.linalg.norm(body.joint("finger3-1.L") - body.joint("wrist.L"))
    return Hand(at, fingers, (0, 0, -1), curl=[(26, 30, 16), (30, 34, 18), (34, 36, 20), (38, 38, 20)], thumb=(14, 10, 12, 12), along=size * 0.85, off=0.016, axis=(0, 0, 1), free=40)


def on_knee(body, k, at, out):
    """The palm on the knee, the fingers over it and down. at: where the palm touches. out: where the knee faces."""
    size, out = np.linalg.norm(body.joint("finger3-1.L") - body.joint("wrist.L")), unit(out)
    return Hand(at, (-0.34 * k, out[1] * 0.85, -abs(out[1])), -out, curl=[(16, 20, 12), (18, 22, 12), (20, 24, 14), (22, 26, 14)], thumb=(6, -4, 10, 10), along=size * 0.72, off=0.016, axis=out, free=32)


def on_hip(body, k, at):
    """The palm on the hip, the fingers ahead and the thumb behind. at: where the palm touches."""
    size = np.linalg.norm(body.joint("finger3-1.L") - body.joint("wrist.L"))
    return Hand(at, (-0.42 * k, -0.86, -0.28), (-1 * k, 0.28, -0.12), curl=[(20, 22, 12), (24, 24, 14), (28, 26, 14), (32, 28, 16)], thumb=(-4, -6, 10, 8), along=size * 0.7, off=0.018, axis=(1, 0, 0), free=24)


def flat_under(body, side, at, up, fingers):
    """A hand that holds something flat by its edge, the fingers below and the thumb above. at: where the first joints of the fingers touch it, from below."""
    up = unit(up)
    fingers = unit(np.asarray(fingers, float) - up * np.dot(fingers, up))
    size = np.linalg.norm(body.joint(f"finger3-1.{side}") - body.joint(f"wrist.{side}"))
    return Hand(at, fingers, up, curl=(-15, -9, -6), thumb=(44, 44, 22, 22), along=size * 1.0, off=0.021, axis=up, free=24)


def spot(x, y, yaw=0):
    """Where somebody stands, and how far they are turned."""
    return Matrix.Translation((x, y, 0)) @ Matrix.Rotation(rad(yaw), 4, "Z")


def quads(points, faces):
    m = bpy.data.meshes.new("m")
    m.from_pydata(np.asarray(points).tolist(), [], [[int(i) for i in f] for f in faces])
    m.validate()
    return m


# --- Cloth


def laid_out(m, flat):
    """Where each point was before the pose. bake.py unwraps the texture there: laid out it is smooth, and in a fold it would go to pieces."""
    m.attributes.new("_FLAT", "FLOAT_VECTOR", "POINT").data.foreach_set("vector", np.asarray(flat, np.float32).ravel())
    return m


def clip(points, faces, value, slide=0.30):
    """The part of a mesh where value (one for each point) is above zero, cut along a clean line. Gives triangles, and for each new point
    the two old ones it lies between and how far along: so the cut can be made on the cloth laid out, and used on the cloth as it hangs."""
    value = np.array(value, float)
    tris = [t for f in faces for t in ([f[0], f[1], f[2]], [f[0], f[2], f[3]] if len(f) == 4 else None) if t is not None]
    # No slivers: a point that is nearly on the line slides along an edge until it lies on it.
    slid = {}
    for t in tris:
        for p, q in ((t[0], t[1]), (t[1], t[2]), (t[2], t[0])):
            for a, b in ((p, q), (q, p)):
                if value[a] * value[b] < 0:
                    k = value[a] / (value[a] - value[b])
                    if k < slide and k < slid.get(a, (0, 1))[1]:
                        slid[a] = (b, k)
    value[list(slid)] = 0
    made, pairs, out = {}, [], []

    def at(p, q=None):
        key = (p, p) if q is None else (min(p, q), max(p, q))
        if key not in made:
            made[key] = len(pairs)
            a, b = key
            pairs.append((a, *slid.get(a, (a, 0.0))) if a == b else (a, b, value[a] / (value[a] - value[b])))
        return made[key]
    for t in tris:
        s = [value[i] for i in t]
        if max(s) <= 0:
            continue
        ring = []
        for i in range(3):
            p, q = t[i], t[(i + 1) % 3]
            if value[p] >= 0:
                ring.append(at(p))
            if value[p] * value[q] < 0:
                ring.append(at(p, q))
        ring = [x for i, x in enumerate(ring) if x not in ring[:i]]
        if len(ring) == 3:
            out.append(ring)
        elif len(ring) == 4:
            out += [[ring[0], ring[1], ring[2]], [ring[0], ring[2], ring[3]]]
    a, b, t = (np.array(x) for x in zip(*pairs))
    return out, (a.astype(int), b.astype(int), t[:, None])


def moved(points, where):
    a, b, t = where
    return points[a] * (1 - t) + points[b] * t


def point_normals(points, faces):
    n = np.zeros_like(points)
    for k in (3, 4):
        f = np.array([x for x in faces if len(x) == k])
        if len(f):
            w = np.cross(points[f[:, 2]] - points[f[:, 0]], points[f[:, 3 if k == 4 else 1]] - points[f[:, 1 if k == 4 else 0]]) * (1 if k == 4 else -1)
            for i in range(k):
                np.add.at(n, f[:, i], w)
    return n / np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-12)


def neighbours(n, faces):
    """For smoothing: the edges, both ways."""
    e = np.array([(f[i], f[(i + 1) % len(f)]) for f in faces for i in range(len(f))])
    e = np.unique(np.concatenate([e, e[:, ::-1]]), axis=0)
    return e, np.maximum(np.bincount(e[:, 0], minlength=n), 1)[:, None]


def rim_of(faces):
    count = {}
    for f in faces:
        for i in range(len(f)):
            p, q = f[i], f[(i + 1) % len(f)]
            count[(min(p, q), max(p, q))] = count.get((min(p, q), max(p, q)), 0) + 1
    return [e for e, c in count.items() if c == 1]


def lighter(m, keep):
    """The same with fewer triangles, and without those that are nearly a line."""
    b = bmesh.new()
    b.from_mesh(m)
    bmesh.ops.remove_doubles(b, verts=b.verts, dist=0.0016)
    bmesh.ops.dissolve_degenerate(b, dist=0.0012, edges=b.edges)
    b.to_mesh(m)
    b.free()
    o = bpy.data.objects.new("o", m)
    scene.collection.objects.link(o)
    less = o.modifiers.new("less", "DECIMATE")
    less.ratio = keep
    m = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    bpy.data.objects.remove(o)
    return m


class Cloth:
    """One piece of clothing. flat: its points on the body with the arms out. faces. weight: how each point follows the bones. hung: its points in the pose."""

    def __init__(self, body, pick, ease, smooth=6, finer=1):
        v, f = body.v[:N_BODY], DATA["body"].astype(int)
        keep = pick(v, body.weight[:N_BODY])
        f = f[keep[f].all(1)]
        used = np.unique(f)
        new = np.full(N_BODY, -1)
        new[used] = np.arange(len(used))
        p, f = v[used], new[f]
        normal = point_normals(v, DATA["body"].astype(int))[used]
        gap = ease(p)[:, None]
        edges, count = neighbours(len(p), f)
        skin = BVHTree.FromPolygons(v.tolist(), DATA["body"].tolist())
        q = p + normal * gap
        fixed = np.zeros(len(p), bool)
        fixed[np.unique(rim_of(f))] = True
        for _ in range(smooth):  # cloth bridges the hollows of the body
            mean = np.zeros_like(q)
            np.add.at(mean, edges[:, 0], q[edges[:, 1]])
            q = np.where(fixed[:, None], q, 0.35 * q + 0.65 * mean / count)
            for i, x in enumerate(q):
                spot, way, _, far = skin.find_nearest(Vector(x))
                d = (Vector(x) - spot).dot(way)
                least = float(gap[i, 0]) * 0.8
                if d < least:
                    q[i] += np.array(way) * (least - d)
        o = self.object(q, f)
        if finer:
            m = o.modifiers.new("finer", "SUBSURF")
            m.levels = m.render_levels = finer
            m.boundary_smooth = "ALL"
            done = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))
            q, f = np.array([x.co for x in done.vertices]), [list(x.vertices) for x in done.polygons]
        bpy.data.objects.remove(o)
        self.body, self.flat, self.faces = body, q, [list(map(int, x)) for x in f]
        self.follow(skin)

    def follow(self, skin):
        quads_, w = DATA["body"].astype(int), self.body.weight[:N_BODY]
        self.weight = np.zeros((len(self.flat), len(BONES)))
        for i, x in enumerate(self.flat):
            spot, _, face, _ = skin.find_nearest(Vector(x))
            corners = quads_[face]
            near = 1 / (np.linalg.norm(self.body.v[corners] - np.array(spot), axis=1) + 1e-4) ** 2
            self.weight[i] = near @ w[corners] / near.sum()

    def cut(self, value):
        """Keeps what is above zero. value: a function of the points laid out."""
        self.faces, where = clip(self.flat, self.faces, value(self.flat))
        self.flat, self.weight = moved(self.flat, where), moved(self.weight, where)
        return self

    def leashed(self, fell, still, far):
        """Where the cloth fell to, but near where the bones alone would take it. What went further than far got caught on something: it goes back. The edges keep their line."""
        edges, count = neighbours(len(still), self.faces)
        edge = np.zeros(len(still))
        edge[np.unique(rim_of(self.faces))] = 1
        for _ in range(5):
            np.maximum.at(edge, edges[:, 0], edge[edges[:, 1]] * 0.75)
        off = fell - still
        off /= 1 + (np.linalg.norm(off, axis=1) / (far * (1 - 0.72 * edge)))[:, None] ** 4
        for _ in range(2):
            mean = np.zeros_like(off)
            np.add.at(mean, edges[:, 0], off[edges[:, 1]])
            off = 0.65 * off + 0.35 * mean / count
        self.hung = still + off

    def ironed(self, under, held, times=2, soft=0.3, gap=0.0035):
        """Takes out the smallest creases, and whatever went through what lies under it."""
        edges, count = neighbours(len(self.hung), self.faces)
        trees = [BVHTree.FromPolygons(np.asarray(p).tolist(), [[int(i) for i in f] for f in faces]) for p, faces in under]
        edge = np.zeros(len(self.hung), bool)
        edge[np.unique(rim_of(self.faces))] = True
        soft = np.where(edge, 0.15, soft)[:, None]
        for turn_ in range(times):
            mean = np.zeros_like(self.hung)
            np.add.at(mean, edges[:, 0], self.hung[edges[:, 1]])
            self.hung = self.hung * (1 - soft) + soft * mean / count
            for tree in trees if turn_ >= times - 2 else []:
                for i, x in enumerate(self.hung):
                    spot, way, _, far = tree.find_nearest(Vector(x))
                    d = (Vector(x) - spot).dot(way)
                    if d < gap and far < 0.05:
                        self.hung[i] += np.array(way) * (gap - d)

    @staticmethod
    def object(points, faces):
        o = bpy.data.objects.new("cloth", quads(points, faces))
        scene.collection.objects.link(o)
        return o

    def ring(self, value):
        """A strip sewn on: what is above zero, as clip() gives it."""
        return clip(self.flat, self.faces, value(self.flat), 0.10)

    def patch(self, value, lift=0.0028, edge=0.003, keep=0.62):
        """Something sewn on: a sheet a little above the cloth, with its edges turned down."""
        faces, where = self.ring(value)

        def above(whole):
            return moved(whole, where) + moved(point_normals(whole, self.faces), where) * lift
        sheet = laid_out(quads(above(self.hung), faces), above(self.flat))
        if keep < 1:
            sheet = lighter(sheet, keep)
        faces, places = [list(f.vertices) for f in sheet.polygons], []
        for get, key in ((sheet.vertices, "co"), (sheet.attributes["_FLAT"].data, "vector")):
            p = np.empty(len(sheet.vertices) * 3, np.float32)
            get.foreach_get(key, p)
            places.append(p.reshape(-1, 3).astype(float))
        rim = rim_of(faces)
        low = np.unique(rim)
        # The edge is a strip of its own: in the texture it would roll up over the sheet.
        top, who = ({int(i): len(places[0]) + n * len(low) + j for j, i in enumerate(low)} for n in (0, 1))
        way = {(f[i], f[(i + 1) % len(f)]) for f in faces for i in range(len(f))}
        rim = [(a, b) if (a, b) in way else (b, a) for a, b in rim]
        down = [np.concatenate([p, p[low], p[low] - point_normals(p, faces)[low] * (lift + edge)]) for p in places]
        down[1][len(places[0]):] = 0  # not laid out: bake.py unwraps it like any other thing
        m = laid_out(quads(down[0], faces + [[top[b], top[a], who[a], who[b]] for a, b in rim]), down[1])
        m.normals_split_custom_set(normals(m, 75).tolist())
        m["bent"] = 1
        return m

    @property
    def skin(self):
        """Its points as it hangs, and how each follows the bones."""
        return self.hung, self.weight

    def seen(self, value):
        """A copy without what never shows."""
        faces, where = self.ring(value)
        new = object.__new__(Cloth)
        new.body, new.faces, new.flat, new.hung = self.body, faces, moved(self.flat, where), moved(self.hung, where)
        return new

    def mesh(self, hem=0.010, thick=0.0022, keep=1.0):
        """As it hangs, with its edges turned in."""
        rim, way = rim_of(self.faces), {(f[i], f[(i + 1) % len(f)]) for f in self.faces for i in range(len(f))}
        rim = [(a, b) if (a, b) in way else (b, a) for a, b in rim]
        who = np.unique(rim) if rim else np.array([], int)
        inner = {int(i): len(self.flat) + j for j, i in enumerate(who)}
        last = {int(i): len(self.flat) + len(who) + j for j, i in enumerate(who)}

        def points(p):
            n, inward = point_normals(p, self.faces), np.zeros_like(p)
            for a, b in rim:
                side = np.cross(n[a] + n[b], p[b] - p[a])
                inward[a] += unit(side)
                inward[b] += unit(side)
            inward = inward[who] / np.maximum(np.linalg.norm(inward[who], axis=1, keepdims=True), 1e-9)
            return np.concatenate([p, p[who] - n[who] * thick, p[who] - n[who] * thick * 1.5 + inward * hem])
        faces = self.faces + [f for a, b in rim for f in ([b, a, inner[a], inner[b]], [inner[b], inner[a], last[a], last[b]])]
        m = laid_out(quads(points(self.hung), faces), points(self.flat))
        if keep < 1:
            m = lighter(m, keep)
        for f in m.polygons:
            f.use_smooth = True
        m.normals_split_custom_set(normals(m, 100).tolist())
        m["bent"] = 1
        return m


STEPS, MOVE, REST = 10, 26, 16


def keyed(o, poses):
    """The object goes through these places, one after the other."""
    o.shape_key_add(name="Basis")
    for k, p in enumerate(poses):
        key = o.shape_key_add(name=f"k{k}") if k else o.data.shape_keys.key_blocks[0]
        key.data.foreach_set("co", np.asarray(p, np.float32).ravel())
        key.interpolation = "KEY_LINEAR"
    keys = o.data.shape_keys
    keys.use_relative = False
    frames = [b.frame for b in keys.key_blocks]
    keys.eval_time = frames[0]
    keys.keyframe_insert("eval_time", frame=1)
    keys.eval_time = frames[-1]
    keys.keyframe_insert("eval_time", frame=1 + MOVE)
    for curve_ in keys.animation_data.action.fcurves:
        for point in curve_.keyframe_points:
            point.interpolation = "LINEAR"


def hang(stance, *pieces):
    """Moves the body into its pose with the clothes on. Without the fall (FAST=1, or for the far versions) they only follow the bones. pieces: (cloth, held, how), from the inside out. held: for each point, from 0 to 1,
    how much it has to stay with the body. how: settings of the cloth."""
    body, made = stance.body, []
    if LOD or os.environ.get("FAST"):
        for cloth, _, _ in pieces:
            cloth.hung = stance.pose.skin(cloth.flat, cloth.weight)
        return
    poses = [stance.at(k / STEPS) for k in range(STEPS + 1)]
    skin = Cloth.object(body.v[:N_BODY], DATA["body"])
    keyed(skin, [p.skin(body.v[:N_BODY], body.weight[:N_BODY]) for p in poses])
    bounce = skin.modifiers.new("stop", "COLLISION")
    skin.collision.thickness_outer, skin.collision.thickness_inner, skin.collision.cloth_friction = 0.004, 0.02, 8
    below = bpy.data.collections.new("below")
    below.objects.link(skin)
    for cloth, held, how in pieces:
        o = Cloth.object(cloth.flat, cloth.faces)
        keyed(o, [p.skin(cloth.flat, cloth.weight) for p in poses])
        group_ = o.vertex_groups.new(name="held")
        for i, w in enumerate(held):
            if w > 0:
                group_.add([i], float(w), "REPLACE")
        m = o.modifiers.new("cloth", "CLOTH")
        s, c = m.settings, m.collision_settings
        s.vertex_group_mass, s.pin_stiffness = "held", 1.0
        s.quality, s.mass, s.air_damping = 7, 0.25, 1.0
        s.tension_stiffness, s.compression_stiffness, s.shear_stiffness, s.bending_stiffness = 30, 30, 12, 0.6
        s.tension_damping, s.compression_damping, s.shear_damping = 8, 8, 8
        c.use_collision, c.collision_quality, c.distance_min, c.use_self_collision = True, 3, 0.004, False
        for key, value in how.items():
            setattr(s if hasattr(s, key) else c, key, value)
        m.point_cache.frame_start, m.point_cache.frame_end = 1, 1 + MOVE + REST
        c.collection = bpy.data.collections.new("below")  # a piece only feels what it is worn over
        for other in below.objects:
            c.collection.objects.link(other)
        below.objects.link(o)
        o.modifiers.new("stop", "COLLISION")
        o.collision.thickness_outer, o.collision.cloth_friction = 0.004, 8
        made.append(o)
    scene.frame_start, scene.frame_end = 1, 1 + MOVE + REST
    for frame in range(1, 2 + MOVE + REST):
        scene.frame_set(frame)
    graph = bpy.context.evaluated_depsgraph_get()
    for (cloth, _, _), o in zip(pieces, made):
        done = o.evaluated_get(graph).to_mesh()
        cloth.leashed(np.array([x.co for x in done.vertices]), stance.pose.skin(cloth.flat, cloth.weight), 0.085 if "mass" in how else 0.055)
    under = [(stance.pose.skin(body.v[:N_BODY], body.weight[:N_BODY]), [list(f) for f in DATA["body"]])]
    for cloth, held, how in pieces:
        cloth.ironed(under, held, *((4, 0.5) if "mass" in how else ()))
        under.append((cloth.hung, cloth.faces))
    for o in (skin, *made):
        bpy.data.objects.remove(o)


# --- Somebody at work

GROUPS = {k: [i for i, b in enumerate(BONES) if b.startswith(v)] for k, v in dict(
    leg=("upperleg", "lowerleg", "foot", "pelvis"), arm=("upperarm", "lowerarm"), hand=("wrist", "finger", "metacarpal"), neck=("neck",), head=("head", "jaw")).items()}
SOLE = 0.025  # the boots lift everybody by this much
step = lambda v, a, b: np.clip((v - a) / (b - a), 0, 1)  # noqa: E731


def share(w, *groups):
    return sum(w[:, GROUPS[g]].sum(1) for g in groups)


class Worker:
    """body: what Body() takes. stance: a function of the body that gives the Stance. wear: the colours and the gear:
    legs, shirt, vest (or None), gloves (or None), hat, glass (or None), hair, skin, beard, muffs, sleeves ("long" or "short"), bun."""

    everybody = []

    def __init__(self, name, place_, body, stance, **wear):
        from acts import CARRIER
        self.first = len(CARRIER) * len(Worker.everybody)  # the number of the first of their bones
        Worker.everybody.append(self)
        self.name, self.at, self.b = name, [place_], Body(**body)
        self.wear = dict(legs="fabric_navy", shirt="fabric_grey", vest="fabric_orange", gloves="fabric_glove", hat="shell_white", glass="glass_lens", hair="fabric_hair", skin="skin_tan",
                         boots="rubber_boot", beard=False, muffs=False, sleeves="long", bun=False, pads=False, shave=0.5 if body.get("man", 1) else 0) | wear
        self.stance = stance(self.b)
        self.pose = self.stance.pose
        b, v = self.b, self.b.v
        eyes = v[np.unique(DATA["eyes"].astype(int))]
        left = eyes[eyes[:, 0] > 0]
        self.eye, self.eye_r = (left.min(0) + left.max(0)) / 2, float(np.ptp(left[:, 2])) / 2
        head = v[:N_BODY][share(b.weight[:N_BODY], "head") > 0.5]
        above = head[np.abs(head[:, 2] - self.eye[2] - 0.06) < 0.012]
        self.top, self.mid, self.side = head[:, 2].max(), (above[:, 1].min() + above[:, 1].max()) / 2, above[:, 0].max()
        ear = head[head[:, 0] > head[:, 0].max() - 0.010]
        self.ear = ear.mean(0)
        self.face = BVHTree.FromPolygons(v[:N_BODY].tolist(), DATA["body"].tolist())
        i = BONES.index("head")
        self.on_head = Matrix.Translation(self.pose.places[i]) @ Matrix(self.pose.turns[i].tolist()).to_4x4() @ Matrix.Translation(-Vector(b.heads[i]))

    def joint(self, bone):
        """The name of one of the bones that move: see acts.py."""
        return f"{self.name}_{bone}"

    def part(self, name, look, *many, follow="head", **rest):
        """follow: the bone it goes with, or how each point of it goes with them: as (the points of a cloth or of the skin, and the weights of each)."""
        if isinstance(follow, str):
            return part(f"{self.name}_{name}", look, *many, at=self.at, moves=self.joint(follow), **rest)
        from acts import four
        one = merged(many) if len(many) > 1 or isinstance(many[0], (list, tuple)) else many[0]
        points, weight = follow
        near = KDTree(len(points))
        for i, p in enumerate(points):
            near.insert(Vector(p), i)
        near.balance()
        weights = np.zeros((len(one.vertices), weight.shape[1]))
        for row, v in zip(weights, one.vertices):
            for _, i, far in near.find_n(v.co, 3):
                row += weight[i] / (far + 1e-4) ** 2
        which, share_ = four(weights / weights.sum(1, keepdims=True))
        moves.follow(one, which + self.first, share_)
        part(f"{self.name}_{name}", look, one, at=self.at, moves="", **rest)

    def sleeve(self, v):
        """How far before the wrist, along the forearm."""
        out = np.full(len(v), 1.0)
        for s in "LR":
            e, w = self.b.joint(f"lowerarm01.{s}"), self.b.joint(f"wrist.{s}")
            out = np.where(v[:, 0] * w[0] > 0, np.minimum(out, np.linalg.norm(w - e) - (v - e) @ unit(w - e)), out)
        return out

    def cloth(self):
        b, J, wear = self.b, self.b.joint, self.wear
        self.waist, self.ankle, self.neck, self.chest = J("spine04")[2] + 0.01, J("foot.L")[2], J("neck01"), J("upperarm01.L")
        waist, ankle, neck = self.waist, self.ankle, self.neck
        legs = Cloth(b, lambda v, w: (share(w, "hand", "arm") < 0.02) & (v[:, 2] < waist + 0.06) & (v[:, 2] > ankle - 0.02),
                     lambda p: np.interp(p[:, 2] / J("upperleg01.L")[2], [0.1, 0.5, 0.85, 1.0, 1.1], [0.036, 0.032, 0.024, 0.016, 0.010]), smooth=8)
        legs.cut(lambda p: np.minimum(p[:, 2] - (ankle + 0.004), waist - p[:, 2]))
        short = wear["sleeves"] == "short"
        arm = np.linalg.norm(J("wrist.L") - J("lowerarm01.L"))
        end = arm + 0.07 if short else 0.0
        shirt = Cloth(b, lambda v, w: (share(w, "leg") < 0.9) & (v[:, 2] > waist - 0.16) & (share(w, "hand") < 0.9) & (v[:, 2] < neck[2] + 0.06) & (self.sleeve(v) > end - 0.03),
                      lambda p: np.interp(np.abs(p[:, 0]), [0, 0.15, 0.22, 0.35, 0.48], [0.018, 0.018, 0.020, 0.017, 0.012]) - 0.0105 * step(p[:, 2], neck[2] - 0.045, neck[2] + 0.005) * (np.abs(p[:, 0]) < 0.11) - 0.008 * step(-p[:, 2], -waist + 0.02, -waist + 0.07), smooth=7)
        self.collar = lambda p: np.where(np.abs(p[:, 0]) < 0.12, (neck[2] + 0.020 + 0.45 * (p[:, 1] - neck[1])) - p[:, 2], 1)
        shirt.cut(lambda p: np.minimum.reduce([p[:, 2] - (waist - 0.10), self.sleeve(p) - end + 0.004, self.collar(p)]))
        f = legs.flat
        hold_legs = np.maximum(step(f[:, 2], waist - 0.05, waist - 0.01), 0.85 * step(-f[:, 2], -ankle - 0.05, -ankle - 0.02))
        f = shirt.flat
        hold_shirt = np.maximum.reduce([step(-f[:, 2], -waist + 0.03, -waist + 0.07), step(-self.collar(f), -0.03, -0.01), 0 * f[:, 0] if short else step(-self.sleeve(f), -0.035, -0.015)])
        pieces = [(legs, hold_legs, {}), (shirt, hold_shirt, {})]
        self.legs, self.shirt, self.vest = legs, shirt, None
        if wear["vest"]:
            self.hem, high = J("upperleg01.L")[2] - 0.045, self.chest[2]
            vest = Cloth(b, lambda v, w: (share(w, "arm", "hand") < 0.75) & (share(w, "neck", "head") < 0.9) & (v[:, 2] > self.hem - 0.05) & (v[:, 2] < neck[2] + 0.05) & (np.abs(v[:, 0]) < 0.235),
                         lambda p: np.interp(p[:, 2], [self.hem, waist, high - 0.12, high, high + 0.08], [0.050, 0.050, 0.040, 0.034, 0.029]), smooth=14)
            arms = GROUPS["arm"] + GROUPS["hand"]  # it stays on the trunk when an arm goes up
            sleeve = vest.weight[:, arms].sum(1)
            vest.weight[:, arms] *= 0.06
            vest.weight /= vest.weight.sum(1, keepdims=True)
            scale = self.chest[0] / 0.186
            limit = lambda z: np.interp(z - high, [-0.20, -0.145, -0.08, 0.0, 0.07], np.array([0.60, 0.215, 0.158, 0.150, 0.168]) * scale)  # noqa: E731
            low, top = high - 0.155, neck[2] - 0.018

            def opening(p):
                front = np.abs(p[:, 0]) - 0.082 * step(p[:, 2], low, top) ** 0.85
                back = np.where(p[:, 2] > top, np.abs(p[:, 0]) - 0.082, (np.hypot(p[:, 0] / 0.082, (p[:, 2] - top) / 0.034) - 1) * 0.034)
                return np.where(p[:, 1] < neck[1] - 0.010, np.where(p[:, 2] > low - 0.02, front, 1), back)
            vest.cut(lambda p: np.minimum.reduce([p[:, 2] - self.hem + 0.012 * step(p[:, 1], -0.05, 0.10), limit(p[:, 2]) - np.abs(p[:, 0]), opening(p), neck[2] + 0.006 - p[:, 2], np.where(p[:, 2] < high - 0.07, 0.22 - sleeve, 1)]))
            # Above zero: what of the shirt shows beside the vest, and a little more.
            self.covered = lambda p: -np.minimum.reduce([0.24 - np.abs(p[:, 0]), p[:, 2] - max(self.hem + 0.03, waist - 0.05), limit(p[:, 2]) - np.abs(p[:, 0]) - 0.035, opening(p) - 0.035])
            f = vest.flat
            self.scale = scale
            pieces.append((vest, 0.75 * step(f[:, 2], high + 0.02, high + 0.06) + 0.02, dict(tension_stiffness=40, compression_stiffness=40, bending_stiffness=1.5, mass=0.3)))
            self.vest = vest
        return pieces

    def smoothed(self, points, faces, lift=0.0):
        m = quads(points + lift * point_normals(points, faces) if lift else points, faces)
        for f in m.polygons:
            f.use_smooth = True
        m["bent"] = 1
        return m

    def blush(self, p):
        """The colour of each point of the skin, next to the rest of it: lips, cheeks, lids, the shade of a shaved beard."""
        (ex, ey, ez), x = self.eye, np.abs(p[:, 0])
        y, z = p[:, 1], p[:, 2]
        near = lambda c, size: np.exp(-(((x - c[0]) / size[0]) ** 2 + ((z - c[2]) / size[2]) ** 2 + ((y - c[1]) / size[1]) ** 2))  # noqa: E731
        front, tone = self.touch(0, ez - 0.0715, 0), np.ones((len(p), 3))
        lay = lambda w, c: tone.__imul__(1 - np.clip(w, 0, 1)[:, None] * (1 - np.array(c)))  # noqa: E731
        lay(near((0.040, front.y + 0.045, ez - 0.036), (0.022, 0.05, 0.020)) * 0.9, (1.05, 0.80, 0.77))
        lay(near((0, self.touch(0, ez - 0.040, 0).y, ez - 0.040), (0.016, 0.03, 0.014)), (1.05, 0.80, 0.77))
        lay(step(x, self.ear[0] - 0.014, self.ear[0] - 0.006) * (z > ez - 0.10), (1.04, 0.78, 0.74))
        lay(near((ex, ey, ez - 0.002), (0.021, 0.03, 0.016)) * 0.8, (0.80, 0.70, 0.70))
        if not self.wear["beard"] and self.wear["shave"]:
            jaw = np.minimum.reduce([step(-z, -ez + 0.050, -ez + 0.066), step(-y, -self.ear[1] + 0.012, -self.ear[1] + 0.036), step(z, ez - 0.140, ez - 0.118)])
            lay(jaw * self.wear["shave"], (0.66, 0.68, 0.72))
        lip = 1 - np.hypot(x / 0.0255, (z - front.z + 0.001) / (0.0098 - 0.004 * (x / 0.026) ** 2)) ** 2
        lay(np.where(y < front.y + 0.02, np.clip(lip * 2.2, 0, 1), 0), (0.86, 0.56, 0.54))
        around = np.linalg.norm(p - np.array([np.where(p[:, 0] > 0, ex, -ex), np.full(len(p), ey), np.full(len(p), ez)]).T, axis=1)
        lay(np.where((y < ey - 0.004) & (np.abs(z - ez) < 0.0085), step(-around, -self.eye_r - 0.0032, -self.eye_r - 0.0012), 0), (0.30, 0.25, 0.24))
        return tone * (1 + 0.05 * waves(p * 3, 7)[:, None])

    def skin_part(self, name, look, pick, lift=0.0, **rest):
        """A piece of the body itself."""
        v, w = self.b.v[:N_BODY], self.b.weight[:N_BODY]
        p = self.pose.skin(v, w)
        if lift:
            p = p + point_normals(p, DATA["body"].astype(int)) * lift
        f = DATA["body"].astype(int)
        f = f[pick(v, w)[f].all(1)]
        used = np.unique(f)
        new = np.full(N_BODY, -1)
        new[used] = np.arange(len(used))
        m = laid_out(self.smoothed(p[used], new[f]), v[used])
        whole = point_normals(p, DATA["body"].astype(int))[used]
        m.normals_split_custom_set_from_vertices(whole.tolist())
        if look.startswith("skin"):
            m.attributes.new("_TINT", "FLOAT_VECTOR", "POINT").data.foreach_set("vector", self.blush(v[used]).astype(np.float32).ravel())
        self.part(name, look, m, follow=(p, w), **rest)

    def laid(self, m):
        m.transform(self.on_head)
        return m

    def dress(self):
        wear, b, J = self.wear, self.b, self.b.joint
        pieces = self.cloth()
        hang(self.stance, *pieces)
        legs, shirt, vest = self.legs, self.shirt, self.vest
        self.part("legs", wear["legs"], legs.mesh(hem=0.02, keep=0.72), follow=legs.skin)
        hip, knee = J("upperleg01.L"), J("lowerleg01.L")
        line = lambda z: np.interp(z, [J("foot.L")[2], knee[2], hip[2]], [J("foot.L")[0], knee[0], hip[0]])  # noqa: E731
        centre = lambda z: np.interp(z, [J("foot.L")[2], knee[2], hip[2]], [J("foot.L")[1], knee[1], hip[1]])  # noqa: E731
        outer = lambda p: np.abs(p[:, 0]) - line(p[:, 2]) - 0.030  # noqa: E731
        band = lambda p, z0, z1: np.minimum(p[:, 2] - z0, z1 - p[:, 2])  # noqa: E731
        shin = knee[2] * 0.62
        self.part("shin", "reflect_white", legs.patch(lambda p: band(p, shin, shin + 0.048)), follow=legs.skin)
        pocket = hip[2] * 0.70
        wide = lambda p, w: w - np.abs(p[:, 1] - centre(p[:, 2]) - 0.010)  # noqa: E731
        self.part("cargo", wear["legs"], legs.patch(lambda p: np.minimum.reduce([band(p, pocket, pocket + 0.165), outer(p), wide(p, 0.068)]), lift=0.009), legs.patch(lambda p: np.minimum.reduce([band(p, pocket + 0.118, pocket + 0.172), outer(p), wide(p, 0.072)]), lift=0.013, edge=-0.006), follow=legs.skin)
        if wear["pads"]:
            self.part("pads", "plastic_black", legs.patch(lambda p: np.minimum.reduce([band(p, knee[2] - 0.095, knee[2] + 0.095), 0.066 - np.abs(np.abs(p[:, 0]) - line(p[:, 2])), centre(p[:, 2]) - 0.01 - p[:, 1]]), lift=0.018), follow=legs.skin)
        covered = lambda p: self.covered(p) if vest else np.ones(len(p))  # noqa: E731
        self.part("shirt", wear["shirt"], shirt.seen(covered).mesh(keep=0.58), follow=shirt.skin)
        self.part("neckband", wear["shirt"], shirt.patch(lambda p: 0.020 - self.collar(p), lift=0.0025), follow=shirt.skin)
        if vest:
            high, hem = self.chest[2], self.hem
            self.part("vest", wear["vest"], vest.mesh(hem=0.014, thick=0.003, keep=0.72), follow=vest.skin)
            over = 0.119 * self.scale
            brace = lambda p: np.minimum(0.0245 - np.abs(np.abs(p[:, 0]) - over), p[:, 2] - hem - 0.232)  # noqa: E731
            self.part("tape", "reflect_white", *(vest.patch(lambda p, z=z: band(p, hem + z, hem + z + 0.05)) for z in (0.055, 0.182)), vest.patch(brace), detail=1.2, follow=vest.skin)
            front = lambda p: self.neck[1] - 0.03 - p[:, 1]  # noqa: E731
            self.part("zip", "plastic_black", vest.patch(lambda p: np.minimum(0.0055 - np.abs(p[:, 0]), front(p)), lift=0.0035), follow=vest.skin)
            self.part("pockets", wear["vest"], vest.patch(lambda p: np.minimum.reduce([0.034 - np.abs(np.abs(p[:, 0]) - 0.055), band(p, hem + 0.250, hem + 0.345), front(p)]), lift=0.0045), follow=vest.skin)
        # Hands and what is bare of the arms
        bare = lambda v, w: (share(w, "hand") > 0.45) | ((share(w, "arm") > 0.5) & (self.sleeve(v) < (np.linalg.norm(J("wrist.L") - J("lowerarm01.L")) + 0.11 if wear["sleeves"] == "short" else 0.035)))  # noqa: E731
        if wear["gloves"]:
            self.skin_part("gloves", wear["gloves"], lambda v, w: (share(w, "hand") > 0.45) | ((share(w, "arm") > 0.4) & (self.sleeve(v) < 0.030)), lift=0.0016, detail=1.1)
            if wear["sleeves"] == "short":
                self.skin_part("arms", wear["skin"], lambda v, w: bare(v, w) & (self.sleeve(v) > -0.02))
        else:
            self.skin_part("hands", wear["skin"], bare, detail=1.3)
        self.boots()
        self.head()

    def boots(self):
        stand, k = [], np.ptp(self.b.v[:N_BODY][self.b.weight[:N_BODY][:, BONES.index("foot.L")] > 0.5][:, 1]) / 0.262
        for s in "RL":
            i = BONES.index(f"foot.{s}")
            stand.append(self.at[0] @ Matrix.Translation(self.pose.places[i]) @ Matrix(self.pose.turns[i].tolist()).to_4x4() @ Matrix.Rotation(rad((-1 if s == "R" else 1) * self.toes()), 4, "Z") @ Matrix.Translation((0, 0.006, -self.b.joint("foot.L")[2] - SOLE)) @ Matrix.Diagonal((1.06 * k, 1.09 * k, 1, 1)))
        feet = [self.joint("foot_r"), self.joint("foot_l")]
        outline = [(-0.026, 0.066), (-0.040, 0.045), (-0.037, -0.015), (-0.048, -0.085), (-0.049, -0.135), (-0.040, -0.180), (-0.018, -0.205), (0.018, -0.205), (0.040, -0.180), (0.049, -0.135), (0.048, -0.085), (0.037, -0.015), (0.040, 0.045), (0.026, 0.066)]
        foot = melt(0.030, egg((0, -0.140, 0.048), (0.046, 0.062, 0.044)), egg((0, -0.070, 0.062), (0.041, 0.082, 0.054)), egg((0, 0.018, 0.055), (0.0385, 0.046, 0.056)), limb((0, 0.004, 0.070), (0, 0.000, 0.106), 0.047, 0.0465))
        foot = within(creased(foot, ((0, -0.090, 0.095), (0, 1, 0.2), 0.045, 0.006, 0.024), seed=3), slab((0, 0, -1), -0.020))
        boot = wrap(foot, (-0.06, -0.21, 0.0), (0.06, 0.08, 0.23), 0.0085, 0.42)
        sole = bevel(prism(fillet([(x, y, 0.012) for x, y in outline], segs=2), "z", 0.0, 0.027), (lambda p, d: p.z > 0.02 and abs(d.z) < 0.2, 0.004), segs=1)
        lace = [tube([(-0.020, -0.052 - 0.019 * i, 0.1185 - 0.0060 * i), (0, -0.054 - 0.019 * i, 0.1240 - 0.0060 * i), (0.020, -0.052 - 0.019 * i, 0.1185 - 0.0060 * i)], 0.0028, 5) for i in range(3)]
        part(f"{self.name}_boots", self.wear["boots"], boot, at=stand, moves=feet)
        part(f"{self.name}_soles", "rubber_seal", sole, [box(0.064, 0.055, 0.006, (0, 0.030, 0.003))], at=stand, moves=feet, detail=0.6)
        part(f"{self.name}_laces", "fabric_glove", lace, at=stand, moves=feet, detail=0.6)

    def toes(self):
        """How far the left foot looks out as it stands."""
        i = BONES.index("foot.L")
        d = self.b.tails[i] - self.b.heads[i]
        return math.degrees(math.atan2(d[0], -d[1]))

    def touch(self, x, z, lift):
        """On the face, seen from the front."""
        spot, way, _, _ = self.face.ray_cast(Vector((x, -0.6, z)), Vector((0, 1, 0)))
        return spot + way * lift

    def grown_hair(self, value, thick, seed=0):
        """Hair on the skin where value is above zero, thin at its edge."""
        v, w = self.b.v[:N_BODY], self.b.weight[:N_BODY]
        f = DATA["body"].astype(int)
        f = f[(share(w, "head", "neck") > 0.5)[f].all(1)]
        used = np.unique(f)
        new = np.full(N_BODY, -1)
        new[used] = np.arange(len(used))
        p, n = v[used], point_normals(v, DATA["body"].astype(int))[used]
        many = value(p)
        faces, where = clip(p, [list(x) for x in new[f]], many)
        p, n, many = moved(p, where), moved(n, where), moved(many[:, None], where)[:, 0]
        uneven = waves(p * 9, seed + 3) * 0.0012
        out = p + n * (np.clip(many / 0.012, 0, 1) ** 0.7 * (thick + uneven) - 0.0006)[:, None]
        m = quads(out, faces)
        for g in m.polygons:
            g.use_smooth = True
        m.normals_split_custom_set(normals(m, 70).tolist())
        m["bent"] = 1
        return self.laid(m)

    def head(self):
        wear, (ex, ey, ez), b = self.wear, self.eye, self.b
        neck = self.neck[2]
        self.skin_part("head", wear["skin"], lambda v, w: (share(w, "head", "neck") > 0.02) & (v[:, 2] > neck - 0.045 + 0.5 * (v[:, 1] - self.neck[1])) & (np.abs(v[:, 0]) < 0.11), detail=1.8)
        eyes = quads(b.v, DATA["eyes"])
        eyes.transform(self.on_head)
        self.part("eyes", "skin_eye", self.smoothed(np.array([x.co for x in eyes.vertices])[np.unique(DATA["eyes"])], np.searchsorted(np.unique(DATA["eyes"]), DATA["eyes"])))
        self.part("iris", "skin_iris", [self.laid(ball(self.eye_r * 0.50, (ex * k, ey - self.eye_r * 0.66, ez - 0.001), 12)) for k in SIDES])
        # Eyebrows
        rows = []
        for k in SIDES:
            one = []
            for t in np.linspace(0, 1, 9):
                x, z = ex - 0.017 + 0.041 * t, ez + 0.0215 + 0.0045 * math.sin(math.pi * min(1, t * 0.9)) - 0.0035 * t ** 3
                half = 0.0042 * (1 - 0.75 * t ** 1.6) * min(1, 0.55 + 3 * t)
                one.append([tuple(self.touch(k * x, z + half * s, up)) for s, up in ((-1, -0.0008), (-0.5, 0.0016), (0.5, 0.0018), (1, -0.0008))])
            rows.append(self.laid(outwards(loft(one))))
        self.part("brows", wear["hair"], rows, sharp=80)
        # Hair below the hat, round the ears
        ear_y, ear_z = self.ear[1], self.ear[2]

        def grows(p):
            x, y, z = np.abs(p[:, 0]), p[:, 1], p[:, 2]
            d = np.maximum.reduce([z - ez - 0.055, np.minimum(y - ear_y + 0.030, z - ez + 0.004), np.minimum(y - ear_y - 0.022, z - ez + (0.070 if wear["bun"] else 0.052))])
            ear = (np.hypot((y - ear_y - 0.002) / 0.024, (z - ear_z + 0.004) / 0.038) - 1) * 0.025
            return np.where(x > 0.055, np.minimum(d, ear), d)
        hair = [self.grown_hair(grows, 0.0075 if wear["bun"] else 0.0045)]
        if wear["bun"]:
            back = self.face.ray_cast(Vector((0, 0.6, ez - 0.022)), Vector((0, -1, 0)))[0]
            knot = creased(egg(tuple(back + Vector((0, 0.020, 0))), (0.034, 0.028, 0.032)), (tuple(back + Vector((0, 0.02, 0))), (1, 0.3, 0.6), 0.06, 0.004, 0.014), seed=4)
            hair.append(self.laid(wrap(knot, tuple(back + Vector((-0.045, -0.02, -0.045))), tuple(back + Vector((0.045, 0.06, 0.045))), 0.006, 0.5)))
        self.part("hair", wear["hair"], *hair)
        if wear["beard"]:
            mouth = self.touch(0, ez - 0.0715, 0)

            def jaw(p):
                x, y, z = np.abs(p[:, 0]), p[:, 1], p[:, 2]
                cheek = (ez - 0.012 - 0.62 * (ear_y - 0.022 - y)) - z
                nose = np.where(x < 0.030, ez - 0.0560 - z + 0.15 * x, 1)
                lips = (np.hypot(x / 0.0265, (z - mouth.z) / 0.0088) - 1) * 0.009
                under = z - (ez - 0.128 + 0.42 * (y - mouth.y))
                return np.minimum.reduce([np.minimum(cheek, 1), nose, lips, under, ear_y - 0.012 - y])
            self.part("beard", wear["hair"], self.grown_hair(jaw, 0.0040, 5))
        # Helmet, glasses, strap
        fit = Matrix.Translation((0, self.mid - 0.004, self.top - 0.118)) @ Matrix.Rotation(rad(-4), 4, "X") @ Matrix.Diagonal((0.93, 0.95, 0.93, 1))
        if wear["hat"]:
            shell, band = helmet(self.on_head @ fit)
            self.part("hat", wear["hat"], shell, sharp=50, detail=1.3)
            self.part("hat_band", "plastic_black", band, detail=0.6)
            path = [(0.0785, self.mid - 0.018, self.top - 0.075)]
            for t in np.linspace(0.12, 1, 9):
                a = Vector((0.085 * (1 - t ** 2.2), ear_y - 0.030 - 0.030 * t, ez - 0.02 - 0.115 * t))
                spot, way, _, _ = self.face.find_nearest(a)
                path.append(tuple(spot + way * 0.0025))
            self.part("strap", "plastic_black", [self.laid(tube([(x * k, y, z) for x, y, z in path], 0.0036, 6, flat=0.5)) for k in SIDES], detail=0.6)
        if wear["muffs"]:
            cups = []
            for k in SIDES:
                cups += [turned([(0, 0), (0, 0.030), (0.010, 0.034), (0.026, 0.030), (0.032, 0.020), (0.032, 0)], 20, "x"), turned([(-0.012, 0.018), (-0.012, 0.031), (0.0, 0.032), (0.0, 0.018)], 20, "x")]
                for m in cups[-2:]:
                    m.transform(Matrix.Translation(((self.ear[0] + 0.006) * k, ear_y + 0.006, ear_z - 0.004)) @ Matrix.Rotation(0 if k > 0 else math.pi, 4, "Z") @ Matrix.Diagonal((1, 0.9, 1.18, 1)))
                    self.laid(m)
            arms = [self.laid(tube([((self.ear[0] + 0.034) * k, ear_y + 0.006, ear_z + 0.006), ((self.ear[0] + 0.038) * k, ear_y + 0.006, ear_z + 0.035), (0.112 * k, ear_y + 0.004, self.top - 0.062)], 0.0035, 6, flat=1.8)) for k in SIDES]
            self.part("muffs", "plastic_orange", [outwards(m) for m in cups[::2]])
            self.part("muff_pads", "plastic_black", [outwards(m) for m in cups[1::2]], arms, detail=0.7)
        if wear["glass"]:
            bridge, wide = self.touch(0, ez, 0).y, self.side + 0.004
            rim = [(wide * s, bridge - 0.013 + 0.052 * abs(s) ** 2.5, ez - 0.001) for s in np.linspace(-1, 1, 17)]
            drop = lambda i: -0.019 + 0.011 * max(0, 1 - abs(i - 8) / 2.5) + 0.004 * (abs(i - 8) / 8) ** 3  # noqa: E731
            rows = [[(x * s, y - (s - 1) * 0.05, z + dz) for s, dz in ((1, 0.017), (1.022, 0.017), (1.022, drop(i)), (1, drop(i)))] for i, (x, y, z) in enumerate(rim)]
            self.part("specs", wear["glass"], self.laid(outwards(loft(rows))))
            self.part("temples", "plastic_black", [self.laid(tube([(wide * 1.012 * k, rim[0][1], ez + 0.008), ((wide + 0.004) * k, rim[0][1] + 0.03, ez + 0.011), ((self.ear[0] - 0.006) * k, ear_y + 0.004, ez + 0.016)], 0.0024, 6)) for k in SIDES], [self.laid(tube([(x * 1.011, y - 0.001, z + 0.0175) for x, y, z in rim], 0.0016, 5))])

    def far(self):
        """From some way off: about a thousand points, and no creases."""
        wear, b = self.wear, self.b
        hang(self.stance, *self.cloth())
        few = lambda m, n: fewer(m, n)  # noqa: E731
        self.part("legs", wear["legs"], few(self.legs.mesh(hem=0), 210), follow=self.legs.skin)
        vest = self.vest
        self.part("shirt", wear["shirt"], few(self.shirt.seen(self.covered).mesh(hem=0) if vest else self.shirt.mesh(hem=0), 190), follow=self.shirt.skin)
        band = lambda p, z0, z1: np.minimum(p[:, 2] - z0, z1 - p[:, 2])  # noqa: E731
        knee = b.joint("lowerleg01.L")[2] * 0.62
        bands = [self.legs.patch(lambda p: band(p, knee, knee + 0.048), lift=0.009)]
        if vest:
            self.part("vest", wear["vest"], few(vest.mesh(hem=0), 200), follow=vest.skin)
            bands += [vest.patch(lambda p, z=z: band(p, self.hem + z, self.hem + z + 0.05), lift=0.011) for z in (0.055, 0.182)]
        self.part("tape", "reflect_white", [few(m, 64) for m in bands], follow=(np.concatenate([c.hung for c in (self.legs, vest) if c]), np.concatenate([c.weight for c in (self.legs, vest) if c])))
        v, w = b.v[:N_BODY], b.weight[:N_BODY]
        p, f = self.pose.skin(v, w), DATA["body"].astype(int)
        some = lambda keep, n: few(quads(p, f[keep[f].all(1)]), n)  # noqa: E731
        self.part("head", wear["skin"], some((share(w, "head", "neck") > 0.02) & (v[:, 2] > self.neck[2] - 0.03) & (np.abs(v[:, 0]) < 0.10), 130), follow=(p, w))
        arm = np.linalg.norm(b.joint("wrist.L") - b.joint("lowerarm01.L"))
        bare = (share(w, "hand") > 0.45) | ((share(w, "arm") > 0.5) & (self.sleeve(v) < (arm + 0.11 if wear["sleeves"] == "short" else 0.035)))
        self.part("hands", wear["gloves"] or wear["skin"], some(bare, 150), follow=(p, w))
        fit = self.on_head @ Matrix.Translation((0, self.mid, self.top - 0.118)) @ Matrix.Diagonal((0.93, 0.95, 0.93, 1))
        hat = outwards(loft([[(0.117 * a * s, -0.02 * (z < 0.06) + 0.145 * c * s, z) for a, c in circle(1, (0, 0), 10)] for s, z in ((1, 0.040), (0.93, 0.085), (0.62, 0.155), (0.15, 0.178))]))
        hat.transform(fit)
        self.part("hat", wear["hat"], hat)
        for s in "RL":
            i = BONES.index(f"foot.{s}")
            m = box(0.10, 0.285, 0.10, (0, -0.075, 0.05))
            m.transform(Matrix.Translation(self.pose.places[i]) @ Matrix(self.pose.turns[i].tolist()).to_4x4() @ Matrix.Rotation(rad((-1 if s == "R" else 1) * self.toes()), 4, "Z") @ Matrix.Translation((0, 0.006, -b.joint("foot.L")[2] - SOLE)))
            self.part(f"boot{s}", wear["boots"], m, follow=f"foot_{s.lower()}")

    def farthest(self):
        """From very far: three boxes that stand the same way."""
        J, wear = (lambda n: Vector(self.pose.joint(n))), self.wear
        bar = lambda a, b, wide, deep, n=4: beam_of(a, b, wide, deep)  # noqa: E731
        low = lambda s: J(f"foot.{s}") + Vector((0, -0.04, -0.07))  # noqa: E731
        self.part("legs", wear["legs"], bar((J("upperleg01.R") + J("upperleg01.L")) / 2, (low("R") + low("L")) / 2, 0.16, 0.10), follow="hips")
        self.part("trunk", wear["vest"] or wear["shirt"], bar((J("upperleg01.L") + J("upperleg01.R")) / 2, (J("upperarm01.L") + J("upperarm01.R")) / 2 + Vector((0, 0, 0.05)), 0.20, 0.13), follow="back")
        self.part("head", wear["hat"] or wear["skin"], bar(J("neck02"), J("head") + (J("head") - J("neck02")) * 1.9, 0.10, 0.12), follow="head")


def fewer(m, n):
    """The same shape in about n triangles."""
    o = bpy.data.objects.new("o", m)
    scene.collection.objects.link(o)
    for name, settings in (("join", dict(type="WELD")), ("less", dict(type="DECIMATE"))):
        less = o.modifiers.new(name, settings["type"])
        if name == "less":
            m.calc_loop_triangles()
            less.ratio = min(1, n / max(1, len(m.loop_triangles)))
    m = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    bpy.data.objects.remove(o)
    for f in m.polygons:
        f.use_smooth = True
    m.normals_split_custom_set(normals(m, 180).tolist())
    m["bent"] = 1
    return m


def beam_of(a, b, wide, deep):
    """A box from a to b, half so wide and half so deep."""
    a, b = Vector(a), Vector(b)
    z = (b - a).normalized()
    x = Vector((1, 0, 0))
    x = (x - z * x.dot(z)).normalized()
    y = z.cross(x)
    return outwards(loft([[tuple(c + x * wide * i * k + y * deep * j * k) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for c, k in ((a, 0.85), (b, 1))]))


def show(*workers):
    """Each version of the model gets them its own way."""
    for w in workers:
        {2: w.far, 3: w.farthest}.get(LOD, w.dress)()
