"""Who sits in the cabs. Each of them is painted once, in the first of their SEATS, and has the pose for all the others: the hands on the wheel or the
levers that are there, the feet on its floor. scripts/hands.ts moves those, and the arms with them. scripts/crew.ts puts them in the machines that work, and in none that is switched off."""
import json

from acts import *

# In metres, as the vehicle has them. seat: the middle of its cushion, or where somebody stands. kind: how that seat is made, a driver_seat() unless it says so. back: it looks behind.
# stick: how long a lever is, from where it turns to the hand.
# wheel: the middle of the steering wheel, how far it is from lying flat and its radius. right, left: what each hand does, see hand_on(). feet: for the right and the left, across and
# ahead (below zero) of the seat, and how far the toes are up. lean: of the trunk, ahead. size: of somebody smaller. on: the joint of the machine that carries the seat.
SEATS = dict(
    lorry=dict(who="cap", seat=(0.6, -2.62, 1.56), floor=1.19, wheel=(0.6, -2.985, 1.9, 38, 0.225), right=("rim", 88), left=("rim", -74), feet=((-0.1, -0.4, -28), (0.17, -0.34, -12)), lean=-6),
    hood=dict(who="bun", seat=(0.48, -2.215, 1.64), floor=1.229, wheel=(0.48, -2.56, 1.985, 38, 0.215), right=("rim", 82), left=("rim", -98), feet=((-0.1, -0.4, -28), (0.17, -0.34, -12)), lean=-4),
    pickup=dict(who="cap", seat=(0.36, -0.28, 0.785), floor=0.622, wheel=(0.36, -0.56, 1.195, 64, 0.185), right=("rim", 78), left=("rim", -52), feet=((-0.07, -0.56, -34), (0.15, -0.5, -18)), lean=-17, size=0.97),
    van=dict(who="bun", seat=(0.46, -0.99, 1.04), floor=0.642, wheel=(0.46, -1.24, 1.35, 52, 0.2), right=("rim", 84), left=("rim", -60), feet=((-0.1, -0.38, -28), (0.16, -0.32, -12)), lean=-12),
    cart=dict(who="helmet", seat=(0.27, 0.17, 0.85), floor=0.481, wheel=(0.27, -0.255, 1.13, 45, 0.172), right=("rim", 98), left=("rim", -86), feet=((-0.1, -0.5, -30), (0.15, -0.44, -14)), lean=-2),
    loader=dict(who="cap", seat=(0, 0.3, 2.1), floor=1.687, wheel=(0, -0.16, 2.4, 34, 0.195), right=("knob", -0.315, 0.038, 2.315), left=("rim", -96), feet=((-0.16, -0.42, -26), (0.16, -0.38, -14)), lean=-2, on="machine"),
    tractor=dict(who="helmet", seat=(0, 0.42, 1.56), floor=1.1, wheel=(0, -0.04, 1.83, 34, 0.19), right=("rim", 84), left=("rim", -72), feet=((-0.13, -0.46, -26), (0.17, -0.42, -14)), lean=-4),
    tug=dict(who="bun", seat=(0.34, -0.56, 1.12), floor=0.827, wheel=(0.34, -0.98, 1.45, 36, 0.185), right=("rim", 92), left=("rim", -62), feet=((-0.09, -0.52, -30), (0.15, -0.46, -14)), lean=-10),
    fire=dict(who="cap", seat=(0.56, -4.18, 1.64), floor=1.18, wheel=(0.56, -4.56, 1.975, 38, 0.215), right=("rim", 70), left=("rim", -82), feet=((-0.1, -0.42, -28), (0.17, -0.36, -12)), lean=-5),
    roller=dict(who="bun", seat=(0, 0.27, 1.78), floor=1.367, wheel=(0, -0.16, 2.12, 32, 0.19), right=("grip", -0.34, 0.005, 2.02), left=("rim", -104), feet=((-0.15, -0.4, -22), (0.16, -0.38, -14)), lean=0, on="machine"),
    backhoe=dict(who="cap", seat=(0, 0.48, 1.6), back=True, floor=1.14, right=("knob", 0.2, 0.898, 1.855), left=("knob", -0.2, 0.898, 1.855), stick=0.255, feet=((-0.07, -0.36, 0), (0.07, -0.36, 0)), nod=12, lean=-2),
    excavator=dict(who="cap", seat=(0.94, -0.42, 1.6), kind="seat", floor=1.2, right=("grip", 0.595, -0.765, 1.855), left=("grip", 1.285, -0.765, 1.855), feet=((-0.1, -0.62, -20), (0.1, -0.6, -20)), nod=10, lean=-4, on="house"),
    crane=dict(who="cap", seat=(1.08, -0.42, 2.1), kind="seat", floor=1.72, right=("grip", 0.78, -0.685, 2.345), left=("grip", 1.38, -0.685, 2.345), feet=((-0.12, -0.5, -16), (0.12, -0.46, -12)), nod=-14, on="top"),
    skid=dict(who="bun", seat=(0, 0.04, 1.04), floor=0.815, right=("grip", -0.299, -0.16, 1.32), left=("grip", 0.299, -0.16, 1.32), feet=((-0.22, -0.64, -30), (0.22, -0.64, -30)), lean=-12, on="machine"),
    mini=dict(who="helmet", seat=(0, 0.315, 0.968), kind="open", floor=0.462, right=("grip", -0.11, -0.182, 1.265), left=("grip", 0.11, -0.182, 1.265), feet=((-0.24, -0.4, -10), (0.24, -0.38, -8)), nod=14, lean=0, on="house"),
    paver=dict(who="helmet", seat=(0.74, 1.2, 1.8), kind="seat", floor=1.262, right=("knob", 0.42, 0.825, 2.115), left=("rest", 1.04, 1.06, 2.055), feet=((-0.1, -0.5, -14), (0.16, -0.44, -8)), face=-12, nod=8),
    painter=dict(who="helmet", seat=(-0.56, 3.12, 1.705), kind="plain", back=True, floor=1.225, right=("knee", -0.15, -0.3, 0.19), left=("knob", -0.68, 3.738, 2.13), feet=((-0.14, -0.4, 0), (0.14, -0.36, 0)), lean=10, nod=16),
    tower=dict(who="helmet", seat=(1.6, -0.78, 38.86), kind="seat", floor=38.305, right=("knob", 1.23, -1.04, 39.115), left=("knob", 1.97, -1.04, 39.115), feet=((-0.12, -0.44, -8), (0.12, -0.42, -8)), nod=26, lean=2, on="top"),
    desk=dict(who="stand", seat=(0.68, -0.1, 1.55), kind="feet", floor=1.55, right=("rest", 0.52, -0.38, 2.415), left=("knob", 0.932, -0.478, 2.565), feet=((-0.15, 0.03, 0), (0.15, -0.05, 0)), lean=9, nod=14, face=4),
)
# The same cabs with somebody else in them, as not every lorry has the same driver.
SEATS |= dict(lorry_b=SEATS["lorry"] | dict(who="bun", left=("rim", -96), lean=-3), hood_b=SEATS["hood"] | dict(who="cap", right=("rim", 84), left=("rim", -58), lean=-6))
SEAT = Vector((0, 0, 0.62))  # the middle of the cushion in the model, so high that nobody has their feet in the ground
# From the middle of the cushion to the hips: back and up. It depends on how thick the cushion is, and where the back of the seat starts.
HIPS = {"driver": (0.078, 0.147), "seat": (0.066, 0.155), "open": (0.010, 0.128), "plain": (0.075, 0.130), "feet": (0, 0)}


def middle_of(s):
    """Where that point is in the model. Of somebody who stands it is the floor."""
    return Vector() if s.get("kind") == "feet" else SEAT


class Here:
    """From the vehicle to the model: where its seat is the middle of everything."""

    def __init__(self, s):
        self.size, self.turn = s.get("size", 1), Matrix.Rotation(math.pi if s.get("back") else 0, 3, "Z")
        self.seat, self.middle = Vector(s["seat"]), middle_of(s)

    def at(self, *p):
        return self.turn @ (Vector(p) - self.seat) / self.size + self.middle

    def way(self, *v):
        return self.turn @ Vector(v)


def on_rim(b, side, s, here, clock):
    """A hand on the steering wheel, at so many degrees from its top."""
    x, y, z, tilt, r = s["wheel"]
    turn_ = Matrix.Rotation(math.pi, 3, "Z") @ Matrix.Rotation(rad(tilt), 3, "X")
    a = rad(clock)
    out = turn_ @ Vector((math.sin(a), math.cos(a), 0))
    up = turn_ @ Vector((-math.cos(a), math.sin(a), 0)) * (1 if clock > 0 else -1)
    at = Vector((x, y, z)) + out * r
    return grasp(b, side, here.at(*at), here.way(*up), here.way(*(out * 0.8 + turn_ @ Vector((0, 0, 1)) * 0.6)), 0.016)


def hand_on(b, side, s, here, what, *where):
    k = -1 if side == "R" else 1
    size = np.linalg.norm(b.joint("finger3-1.L") - b.joint("wrist.L"))
    if what == "rim":
        return on_rim(b, side, s, here, *where)
    if what == "grip":  # a stick with a handle: the fist is round it
        return grasp(b, side, here.at(*where[:3]), here.way(0, -0.12, 1), here.way(0.75 * k * (-1 if s.get("back") else 1), -0.5, 0.05), 0.022)
    if what == "knob":  # the palm on top of a ball
        return Hand(here.at(*where) + Vector((0, 0, 0.018)), (-0.15 * k, -1, -0.42), (0, -0.3, -1), curl=[(38, 46, 26), (42, 50, 28), (46, 52, 30), (50, 54, 30)], thumb=(30, 20, 20, 20), along=size * 0.86, off=0.016, axis=(0, 0, 1), free=40)
    if what == "rest":  # flat on an armrest, or on the edge of a desk
        return Hand(here.at(*where), (-0.12 * k, -1, -0.10), (0, 0.08, -1), curl=[(14, 20, 12), (18, 24, 14), (20, 26, 14), (24, 28, 16)], thumb=(10, 4, 10, 10), along=size * 0.8, off=0.016, axis=(0, 0, 1), free=40)
    if what == "knee":
        return on_knee(b, k, Vector((where[0], where[1], where[2])) + SEAT, (0, -0.55, 0.83))
    raise ValueError(f"Nobody knows how to hold {what}")


def sitting(name):
    """The Stance for a seat, as a function of the body."""
    s = SEATS[name]

    def stance(b):
        here, (back, up) = Here(s), HIPS[s.get("kind", "driver")]
        floor = here.at(*s["seat"][:2], s["floor"]).z
        feet = []
        for x, y, pitch in s["feet"]:
            # The heel stands on the floor, whatever the toes do.
            a, heel = rad(pitch), (0.062, b.joint("foot.L")[2] + SOLE)
            rise = heel[1] * math.cos(a) - heel[0] * math.sin(a) if pitch < 0 else heel[1]
            feet.append((x, y, floor + rise - b.joint("foot.L")[2], 8 * (1 if x > 0 else -1), pitch))
        if s.get("kind") == "feet":
            return Stance(b, (0, 0.03, None), lean=s["lean"], bend=0.5, feet=[(x, y, 0, 8 * (1 if x > 0 else -1), 0) for x, y, _ in s["feet"]], nod=s["nod"], face=s["face"], hands=(hand_on(b, "R", s, here, *s["right"]), hand_on(b, "L", s, here, *s["left"])))
        return Stance(b, (0, back, SEAT.z + up), lean=s.get("lean", -9), turn=s.get("turn", 0), roll=s.get("roll", 0), bend=0.35, feet=feet, nod=s.get("nod", 6), face=s.get("face", 0),
                      hands=(hand_on(b, "R", s, here, *s["right"]), hand_on(b, "L", s, here, *s["left"])), elbows=s.get("elbows", ((-0.75, 0.35, -1), (0.75, 0.35, -1))), knees=((-0.18, -0.6, 1), (0.18, -0.6, 1)))
    return stance


class Driver(Worker):
    """Somebody behind glass wears no helmet: a cap, or only the hair. cap: its colour, or None."""

    def cloth(self):
        pieces = super().cloth()
        # They are made simpler than anybody else, and then the cloth would come through what is sewn on it.
        for it in filter(None, (self.legs, self.vest)):
            it.patch = lambda value, lift=0.0028, sewn=it.patch, **rest: sewn(value, lift=lift + 0.0045, **rest)
        return pieces

    def grown_hair(self, value, thick, seed=0):
        if self.wear.get("cap") or self.wear["hat"] or seed:
            return super().grown_hair(value, thick, seed)
        # With no hat the forehead shows: a round line, higher in the middle, and fuller above.
        (_, _, ez), ahead = self.eye, self.ear[1] - 0.034
        line = lambda p: p[:, 2] - ez - 0.072 + 0.030 * np.clip(np.abs(p[:, 0]) / 0.062, 0, 1.2) ** 2.4 + 0.0025 * waves(p * 4, 5)  # noqa: E731
        return super().grown_hair(lambda p: np.where(p[:, 1] < ahead, np.minimum(value(p), line(p)), value(p)), thick + 0.0045, seed)

    def head(self):
        super().head()
        if not self.wear.get("cap"):
            return
        (ex, ey, ez), look = self.eye, self.wear["cap"]
        low = lambda y: ez + 0.050 + 0.10 * np.clip(y - self.mid, -0.10, 0.10) * -0.35  # noqa: E731
        dome = self.grown_hair(lambda p: np.where(p[:, 2] > ez, p[:, 2] - low(p[:, 1]), -1), 0.0100, 9)
        rows = []
        for t in np.linspace(-1, 1, 15):
            x = 0.068 * t
            root = self.touch(x, ez + 0.056, 0)
            reach, drop = 0.074 * math.sqrt(max(0.05, 1 - 0.80 * t * t)), 0.013 * t * t
            edge = [(0, 0, 0.006), (0.35, -0.004, 0.0075), (0.70, -0.011, 0.0065), (1, -0.020, 0.003), (1, -0.022, 0.001), (0.70, -0.014, 0.003), (0.35, -0.007, 0.003), (0, -0.004, 0.001)]
            rows.append([(x * (1 + 0.10 * f), root.y + 0.006 - (reach + 0.006) * f, root.z + down - drop * f + up) for f, down, up in edge])
        self.part("cap", look, dome, self.laid(outwards(loft(rows))), detail=1.3)
        self.part("cap_button", look, self.laid(ball(0.0065, (0, self.mid, self.top + 0.0095), 10, (1, 1, 0.6))))

    def far(self):
        self.wear["hat"] = self.wear["hat"] or self.wear.get("cap") or self.wear["hair"]
        super().far()


def held(s):
    """The steering wheel, its middle and where its axis points, and the levers under each hand, from where they turn to where they are held: in the axes of glTF."""
    way, made = (lambda *p: [round(v, 5) for v in moves.WAY @ Vector(p)]), {}
    if "wheel" in s:
        x, y, z, tilt, r = s["wheel"]
        made["wheel"] = dict(at=way(x, y, z), up=way(*(Matrix.Rotation(math.pi, 3, "Z") @ Matrix.Rotation(rad(tilt), 3, "X") @ Vector((0, 0, 1)))), r=r)
    made["levers"] = {side: dict(at=way(*s[side][1:]), foot=way(*s[side][1:3], s[side][3] - s.get("stick", 0.175))) for side in ("right", "left") if s[side][0] in ("grip", "knob")}
    return made


def takes(worker, names):
    """Every second of the movement of this model is the pose for another seat."""
    joints, place_ = {}, worker.at[0]
    for name, carrier in CARRIER.items():
        joints[worker.joint(name)] = (worker.joint(carrier) if carrier else None, tuple(place_ @ Vector(worker.pose.joint(REAL[name]))))
    solid = lambda pose, r: Matrix.Translation(Vector(pose.joint(r))) @ Matrix(pose.turn(r).tolist()).to_4x4()  # noqa: E731
    still = {n: (place_ @ solid(worker.pose, r)).inverted() for n, r in REAL.items()}
    poses = [{worker.joint(n): place_ @ solid(p, r) @ still[n] for n, r in REAL.items()} for p in (sitting(name)(worker.b).pose for name in names)]
    if not LOD:
        moves.moving(len(names), joints, lambda now: poses[round(now) % len(poses)], bends=True)
        # And where each of those seats is, for the one who puts them there: in the axes of glTF.
        file = Path(sys.argv[1].replace(".glb", ".moves.json"))
        seats = [dict(name=n, at=list(moves.WAY @ Vector(s["seat"])), middle=list(moves.WAY @ middle_of(s)), size=s.get("size", 1), back=s.get("back", False), on=s.get("on"), **held(s)) for n, s in ((n, SEATS[n]) for n in names)]
        file.write_text(json.dumps(json.loads(file.read_text()) | dict(seats=seats)))


def crew(who):
    """The names of the seats that they take."""
    return [name for name, s in SEATS.items() if s["who"] == who]
