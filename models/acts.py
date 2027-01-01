"""What people do, over and over: where they stand at some moments, and how they get from one to the next. Hands stay on what they hold, feet
stay where they are put down, and the clothes go along with the bones. moves.py turns that into what the simulator plays."""
from people import *

# The bones that move, and which one carries each. Every other bone of the body goes along with one of these: fingers with their hand, toes with their foot.
SIDED = (("clavicle", "chest"), ("shoulder", "clavicle"), ("arm", "shoulder"), ("forearm", "arm"), ("cuff", "forearm"), ("hand", "cuff"), ("thigh", "hips"), ("shin", "thigh"), ("foot", "shin"))
CARRIER = dict(hips=None, waist="hips", back="waist", chest="back", neck="chest", head="neck") | {f"{n}_{k}": f"{p}_{k}" if p in dict(SIDED) else p for k in "rl" for n, p in SIDED}
REAL = dict(hips="root", waist="spine04", back="spine02", chest="spine01", neck="neck02", head="head") | {f"{n}_{k.lower()}": f"{r}.{k}" for k in "RL" for n, r in dict(
    clavicle="clavicle", shoulder="shoulder01", arm="upperarm01", forearm="lowerarm01", cuff="lowerarm02", hand="wrist", thigh="upperleg01", shin="lowerleg01", foot="foot").items()}
WHO = {r: n for n, r in REAL.items()} | dict(spine05="waist", spine03="back", neck01="neck", neck03="neck")
for i_, b_ in enumerate(BONES):
    WHO.setdefault(b_, WHO.get(BONES[DATA["parents"][i_]]))
OF_BONE = np.array([list(CARRIER).index(WHO[b]) for b in BONES])


def four(weight):
    """The weights of all the bones of a body, as those of the four that count the most among the ones that move."""
    w = np.zeros((len(weight), len(CARRIER)))
    for i, k in enumerate(OF_BONE):
        w[:, k] += weight[:, i]
    which = np.argsort(-w, axis=1)[:, :4]
    share = np.take_along_axis(w, which, 1)
    share[share < 0.02] = 0
    return which, share / np.maximum(share.sum(1, keepdims=True), 1e-9)


def six(matrix):
    """A turn as two of its axes. Halfway between two of those there is always a turn, and never a jump."""
    return [float(matrix[r][c]) for c in (0, 1) for r in range(3)]


def turned_by(v):
    return square(v[:3], v[3:6])


class Act:
    """keys: (second, a function of the body that gives the Stance, {tool: its matrix}) each. The last one leads to the first. tools: where each one is in the model at rest, from
    where the person stands. holds: the tool in the right and in the left hand, or None. more: a function of the second that gives what to add to lean, roll, turn, bend, nod, face and tilt.
    firm: the hands ("R", "L") that never shift on what they hold."""

    def __init__(self, worker, seconds, *keys, tools=None, holds=(None, None), more=None, firm=""):
        self.worker, self.seconds, self.tools, self.holds, self.more = worker, seconds, tools or {}, holds, more
        rows, self.like = {"body": []} | {t: [] for t in self.tools} | {s: [] for s in "RL"}, {}
        wrong = []
        for second, stance, *given in keys:
            given = given[0] if given else {}
            try:
                s = stance(worker.b)
            except ValueError as e:
                wrong.append(f"{worker.name} at {second:.1f} s, {e}")
                continue
            where = {t: given.get(t, m) for t, m in self.tools.items()}
            rows["body"].append((second, *s.hips, *s.numbers))
            for t, m in where.items():
                rows[t].append((second, *m.translation, *six(m)))
            chest = s.turns["spine01"]
            for side, hand, tool in zip("RL", s.hands, self.holds):
                self.like.setdefault(side, hand)
                held = np.array(where[tool]) if tool else self.trunk(s)
                turn_ = np.stack([hand.fingers, hand.palm, np.cross(hand.fingers, hand.palm)], 1)
                if side in firm and rows[side]:
                    rows[side].append((second, *rows[side][0][1:10], *hand.elbow))
                    continue
                rows[side].append((second, *(held[:3, :3].T @ (hand.wrist - held[:3, 3])), *six(held[:3, :3].T @ turn_), *(hand.elbow)))
        if wrong:
            raise ValueError("\n".join(wrong))
        self.ways = {k: moves.smoothly(seconds, *v) for k, v in rows.items()}

    @staticmethod
    def trunk(s):
        """Where the chest is: a free hand goes with it."""
        m = np.eye(4)
        m[:3, :3], m[:3, 3] = s.turns["spine01"], s.pose.joint("spine01")
        return m

    def way(self, now):
        """Somebody who walks is not always where they stand in the model."""
        return Matrix()

    def stance(self, now, hands):
        n = self.ways["body"](now)
        hips, (lean, roll, turn_, bend, nod, face, tilt), feet, knees, shrug = n[:3], n[3:10], n[10:20].reshape(2, 5), n[20:26].reshape(2, 3), n[26:28]
        add = self.more(now) if self.more else {}
        return Stance(self.worker.b, tuple(hips), lean=lean + add.get("lean", 0), roll=roll + add.get("roll", 0), turn=turn_ + add.get("turn", 0), bend=bend, feet=feet, knees=knees, shrug=shrug,
                      nod=nod + add.get("nod", 0), face=face + add.get("face", 0), tilt=tilt + add.get("tilt", 0), hands=hands)

    def __call__(self, now):
        where = {}
        for t in self.tools:
            v = self.ways[t](now)
            where[t] = Matrix.Translation(v[:3]) @ Matrix(turned_by(v[3:9]).tolist()).to_4x4()
        # The chest first, as a free hand goes along with it.
        trunk = self.trunk(self.stance(now, (None, None)))
        hands = []
        for side, tool in zip("RL", self.holds):
            v, held = self.ways[side](now), np.array(where[tool]) if tool else trunk
            turn_ = held[:3, :3] @ turned_by(v[3:9])
            hands.append(Hand.there(held[:3, :3] @ v[:3] + held[:3, 3], turn_[:, 0], turn_[:, 1], v[9:12], self.like[side]))
        return self.stance(now, hands), where


class Walk(Act):
    """Somebody who walks up and down, along a long loop: two straight lines and a half circle at each end. What the arms and the trunk do comes as keys, one for each step,
    and the feet from here: each one stays where it was put down until it is its turn again. steps: how many in the whole loop. long, wide: of it. pace: (seconds, how fast) for each stretch."""
    SWING, WIDE = 0.40, 0.085  # which part of a pair of steps a foot is in the air, and how far from the middle it comes down

    def __init__(self, worker, seconds, steps, long, wide, pace, *keys, **rest):
        self.beat, self.round = seconds / steps, 2 * (long - wide) + math.pi * wide
        self.long, self.r, self.steps = long - wide, wide / 2, steps
        n = 40 * steps
        times = np.linspace(0, seconds, n, endpoint=False)
        ends = np.cumsum([t for t, _ in pace]) * seconds / sum(t for t, _ in pace)
        v = np.array([pace[int(np.searchsorted(ends, t, "right"))][1] for t in times], float)
        near = np.exp(-0.5 * (np.minimum(times, seconds - times) / 0.20) ** 2)
        v = np.real(np.fft.ifft(np.fft.fft(v) * np.fft.fft(near / near.sum())))  # nobody goes off at once
        self.gone = np.concatenate([[0], np.cumsum(v)]) / v.sum() * self.round
        self.fast = v / v.sum() * self.round * n / seconds
        self.marks = [self.footprint(k) for k in range(steps)]
        super().__init__(worker, seconds, *keys, **rest)
        # As high as the legs allow at every moment, and without the small jumps of that.
        high = np.array([Stance(worker.b, (0, 0, None), lean=4, feet=self.feet(t)).hips[2] for t in times[::4]])
        low = np.min([np.roll(high, k) for k in range(-3, 4)], 0)
        self.high = np.mean([np.roll(low, k) for k in range(-3, 4)], 0) - 0.004

    def spot(self, gone):
        """Where that is on the loop, and the way it goes there."""
        s, half = gone % self.round, self.round / 2
        k = 1 if s < half else -1
        s %= half
        if s < self.long:
            x, y, yaw = -self.r, self.long / 2 - s, 0.0
        else:
            a = (s - self.long) / self.r
            x, y, yaw = -self.r * math.cos(a), -self.long / 2 - self.r * math.sin(a), math.degrees(a)
        return x * k, y * k, yaw + (0 if k > 0 else 180)

    def at(self, now):
        now %= self.beat * self.steps
        i = now / (self.beat * self.steps) * (len(self.gone) - 1)
        return float(np.interp(i, np.arange(len(self.gone)), self.gone))

    def way(self, now):
        """Where the one who walks is."""
        x, y, yaw = self.spot(self.at(now))
        return Matrix.Translation((x, y, 0)) @ Matrix.Rotation(rad(yaw), 4, "Z")

    def footprint(self, k):
        """Step number k: the right foot for the even ones. It is under the body in the middle of the time it stands."""
        x, y, yaw = self.spot(self.at((k + 0.5) * self.beat))
        side = self.WIDE * (-1 if k % 2 == 0 else 1)
        return np.array([x + side * cos(yaw), y + side * sin(yaw)]), yaw + (-5 if k % 2 == 0 else 5)

    def feet(self, now):
        """Both, as seen by the one who walks."""
        now %= self.beat * self.steps
        back, turned_ = self.way(now).inverted(), self.spot(self.at(now))[2]
        made, u, air = [], now / self.beat, 2 * self.SWING
        stands = 2 - air  # in steps: number k is down from half of that before k + 0.5 until half of that after
        for first in (0, 1):  # right, left
            k = 2 * math.floor((u + stands / 2 - 0.5 - first) / 2) + first
            done = u - (k + 0.5 - stands / 2)
            (a, yaw_a), (b, yaw_b) = self.print_(k), self.print_(k + 2)
            far_ = min(1.0, float(np.linalg.norm(b - a)) / 0.9)
            if done < stands:
                p, yaw, s = a, yaw_a, done / stands
                before = min(1.0, float(np.linalg.norm(a - self.print_(k - 2)[0])) / 0.9)
                pitch, lift = -15 * before * max(0, 1 - s / 0.16) ** 1.5 + 34 * far_ * max(0, (s - 0.58) / 0.42) ** 1.7, 0.0
            else:
                s = (done - stands) / air
                e = s * s * (3 - 2 * s)
                p, yaw = a + (b - a) * e, yaw_a + (yaw_b - yaw_a) * e
                pitch, lift = far_ * ((34 + 14 * math.sin(math.pi * min(1, s * 2.2))) * max(0, 1 - s * 1.7) ** 1.2 - 15 * max(0, (s - 0.45) / 0.55) ** 1.3), (0.035 + 0.045 * far_) * math.sin(math.pi * s) ** 1.2 if far_ > 0.08 else 0.0
            # It rolls over the heel, and then over the ball.
            up = 0.195 * sin(pitch) if pitch > 0 else 0.07 * sin(-pitch)
            ahead = 0.07 * sin(pitch) + 0.13 * (1 - cos(pitch)) if pitch > 0 else 0.05 * sin(pitch)
            q = back @ Vector((p[0] + ahead * sin(yaw), p[1] - ahead * cos(yaw), 0))
            made.append((q.x, q.y, SOLE + up + lift, (yaw - turned_ + 180) % 360 - 180, pitch))
        return made

    def print_(self, k):
        """The loop has no end: the steps after the last are the first ones, one turn further."""
        place_, yaw = self.marks[k % self.steps]
        return place_, yaw + 360 * (k // self.steps)

    def stance(self, now, hands):
        n = self.ways["body"](now)
        lean, roll, turn_, bend, nod, face, tilt = n[3:10]
        add = self.more(now) if self.more else {}
        high = float(np.interp(now % self.seconds / self.seconds * len(self.high), np.arange(len(self.high) + 1), [*self.high, self.high[0]]))
        # Where it goes next is where it looks.
        yaw = self.spot(self.at(now))[2]
        next_ = (self.spot(self.at(now + 0.55))[2] - yaw + 180) % 360 - 180
        return Stance(self.worker.b, (n[0], n[1], high), lean=lean + add.get("lean", 0), roll=roll + add.get("roll", 0), turn=turn_ + 0.12 * next_, bend=bend, feet=self.feet(now), nod=nod + add.get("nod", 0),
                      face=face + add.get("face", 0) + 0.45 * next_, tilt=tilt, hands=hands)


def breathing(seconds, each=4.0, deep=0.6, looks=0.0, seed=0):
    """Nobody stands like a post: the chest goes up and down, and the head is never quite still."""
    n, r = max(1, round(seconds / each)), np.random.default_rng(seed)
    waves_ = [(int(r.integers(1, max(2, round(seconds / 2.2)))), r.uniform(0, 7)) for _ in range(6)]

    def more(now):
        a = 2 * math.pi * now / seconds
        wave = [math.sin(k * a + p) for k, p in waves_]
        return dict(lean=deep * math.sin(n * a), nod=-deep * 0.8 * math.sin(n * a + 0.4) + looks * (wave[0] + wave[1]) / 2, face=looks * 1.4 * (wave[2] + wave[3]) / 2, roll=0.35 * wave[4], turn=0.4 * wave[5])
    return more


def alive(*acts, loads=()):
    """Everybody of a model at once. loads: (name, moves.Load or any function of the second that gives a matrix), for what is thrown."""
    seconds, joints, rest = acts[0].seconds, {}, {}
    if [a.worker for a in acts] != Worker.everybody:
        raise ValueError("The bones are numbered in the order the people were made, and that is the order of what they do")
    for act in acts:
        w, place_ = act.worker, act.worker.at[0]
        if act.seconds != seconds:
            raise ValueError("Everybody of a model starts again at the same moment")
        for name, carrier in CARRIER.items():
            joints[w.joint(name)] = (w.joint(carrier) if carrier else None, tuple(place_ @ Vector(w.pose.joint(REAL[name]))))
    for act in acts:
        for t, m in act.tools.items():
            joints[t] = (None, tuple(act.worker.at[0] @ m.translation))
            rest[t] = (act.worker.at[0] @ m).inverted()
    for name, _ in loads:
        joints[name] = (None, (0, 0, 0))
    joints[moves.GROUND] = (None, (0, 0, 0))
    solid = lambda r, p: Matrix.Translation(Vector(p)) @ Matrix(r.tolist()).to_4x4()  # noqa: E731
    still = {act: {n: (act.worker.at[0] @ solid(act.worker.pose.turn(r), act.worker.pose.joint(r))).inverted() for n, r in REAL.items()} for act in acts}

    def pose(now):
        here = {}
        for act in acts:
            s, where = act(now)
            there = act.worker.at[0] @ act.way(now)
            for name, real in REAL.items():
                here[act.worker.joint(name)] = there @ solid(s.pose.turn(real), s.pose.joint(real)) @ still[act][name]
            for t, m in where.items():
                here[t] = there @ m @ rest[t]
        for name, load in loads:
            here[name] = load(now)
        return here
    if not LOD:
        moves.moving(seconds, joints, pose, under=[n for n, _ in loads], bends=True)
    return pose


# --- For the keys


def put(matrix, x=0.0, y=0.0, z=0.0, rx=0.0, ry=0.0, rz=0.0):
    """A tool somewhere else: moved by so much, and turned round itself."""
    at, turn_ = matrix.translation + Vector((x, y, z)), Matrix.Rotation(rad(rz), 4, "Z") @ Matrix.Rotation(rad(ry), 4, "Y") @ Matrix.Rotation(rad(rx), 4, "X")
    return Matrix.Translation(at) @ turn_ @ matrix.to_3x3().to_4x4()


def pole_at(tip, to, roll=0.0):
    """A tool with a long handle: z runs up it from its tip, x across, and -y is the side of whoever holds it."""
    shaft = (Vector(to) - Vector(tip)).normalized()
    across = shaft.cross(Vector((0, -1, 0.3))).normalized()
    out = shaft.cross(across).normalized()
    if out.y > 0:
        out.negate()
        across.negate()
    return Matrix.Translation(Vector(tip)) @ Matrix((across, out, shaft)).transposed().to_4x4() @ Matrix.Rotation(rad(roll), 4, "Z")


def scooped(bucket, at, fills, flies, seconds, ground=0.02, left=0.5):
    """What is on a shovel. bucket: a function of the second that gives how the shovel has moved. at: its middle in the model at rest. fills: from and to when it gathers. flies: when it leaves."""
    at, step_ = Vector(at), 1 / 60
    gone = Matrix.Translation((0, 0, -0.6)) @ Matrix.Translation(at) @ Matrix.Scale(0.02, 4) @ Matrix.Translation(-at)
    size = lambda s: Matrix.Translation(at) @ Matrix.Scale(s, 4) @ Matrix.Translation(-at)  # noqa: E731

    def load(now):
        for (a, b), c in zip(fills, flies):
            if a <= now < c:
                return bucket(now) @ size(min(1, max(0.05, (now - a) / (b - a))))
            out = now - c
            if out >= 0:
                there, before = bucket(c) @ at, bucket(c - step_) @ at
                speed = (there - before) / step_
                spot_ = there + speed * out + Vector((0, 0, -4.9 * out ** 2))
                if spot_.z > ground:
                    return Matrix.Translation(spot_ - there) @ bucket(c) @ size(1 - (1 - left) * min(1, out / 0.5))
        return gone
    return load
