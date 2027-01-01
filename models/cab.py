"""What is inside a cab: the steering wheel, the instruments, seats, pedals and levers. Metres, Z up, and the driver looks towards -Y."""
from kit import *


def steering(x, y, z, tilt, r, foot, stalks=True, detail=0.6):
    """The steering wheel, its middle at (x, y, z), tilt degrees from lying flat. It faces whoever sits behind it: the top of its rim is the farthest from the seat, and the lower spoke points at the seat. foot: where the column ends."""
    turn_ = Matrix.Translation((x, y, z)) @ Matrix.Rotation(math.pi, 4, "Z") @ Matrix.Rotation(rad(tilt), 4, "X")
    bar = lambda *points: tube(points, 0.0175, 8, flat=0.36)  # noqa: E731
    made = [torus(r, 0.0150, segs=30, sides=8), bevel(box(0.128, 0.108, 0.034, (0, -0.004, -0.026)), (lambda p, d: True, 0.013), segs=2), cyl(0.030, 0.050, "z", (0, 0, -0.058), 14), bar((0, -0.040, -0.030), (0, -0.55 * r, -0.022), (0, 0.006 - r, -0.002)),
            *[bar((0.050 * k, 0.002, -0.030), (0.55 * r * k, 0.006, -0.022), ((r - 0.006) * k, 0.010, -0.002)) for k in SIDES], bevel(box(0.078, 0.092, 0.120, (0, -0.006, -0.135)), (lambda p, d: True, 0.016), segs=2)]
    if stalks:
        made += [m for k in SIDES for m in (tube([(0.030 * k, 0.012, -0.100), (0.100 * k, 0.018, -0.092), (0.135 * k, 0.020, -0.084)], 0.0060, 6), tube([(0.125 * k, 0.019, -0.086), (0.168 * k, 0.022, -0.076)], 0.0092, 8))]
    for m in made:
        m.transform(turn_)
    part("wheel", "plastic_black", made, tube([tuple(turn_ @ Vector((0, -0.006, -0.180))), foot], 0.027, 12), detail=detail, sharp=50)


def instruments(x, y, z, lean, wide=0.30, tall=0.105, near=False):
    """The panel behind the wheel, with two dials. (x, y, z) is the middle of its face, which leans back by so many degrees. near: of an open vehicle, with all its marks and two small dials more."""
    turn_ = Matrix.Translation((x, y, z)) @ Matrix.Rotation(rad(lean), 4, "X")
    at = lambda m: (m.transform(turn_), m)[1]  # noqa: E731
    r, d = tall * 0.40, wide * 0.30
    dial = lambda x0, z0, s, n: move(ring(circle(s, segs=n), s * 0.10, "y", 0, 0.0016), x0, 0, z0)  # noqa: E731
    part("gauges", "plastic_gloss", at(box(wide, 0.012, tall, (0, -0.006, 0), 0.004)), detail=0.5)
    ticks = [move(rot(box(0.0022, 0.0014, r * 0.20, (0, 0, r * 0.76)), y=a), d * k, 0.0008, 0) for k in SIDES for a in range(-130, 131, 26 if near else 65)]
    part("dials", "plastic_plate", [at(m) for m in [dial(d * k, 0, r, 20 if near else 16) for k in SIDES] + [dial(0, tall * 0.20 * k, r * 0.42, 14) for k in SIDES if near] + ticks], detail=0.5)
    part("needles", "plastic_red", [at(move(rot(box(0.0030, 0.0016, r * 0.70, (0, 0, r * 0.30)), y=a), d * k, 0.0018, 0)) for k, a in ((1, -118), (-1, -96))], detail=0.4)


def driver_seat(x, y, z, wide=0.50, high=0.62, head=True):
    """A seat with side bolsters, z at the middle of its cushion: cloth, and what it stands on."""
    w, rim = wide / 2, 0.085
    soft_ = lambda m, r: bevel(m, (lambda p, d: True, r), segs=2)  # noqa: E731
    low = [soft_(box(wide - 2 * rim + 0.014, 0.49, 0.125, (0, 0, 0)), 0.030)] + [soft_(box(rim, 0.50, 0.155, ((w - rim / 2) * k, 0, 0.010)), 0.034) for k in SIDES]
    back = [soft_(box(wide - 2 * rim + 0.004, 0.105, high, (0, 0.004, high / 2)), 0.032)] + [soft_(box(rim, 0.150, high - 0.07, ((w - rim / 2 - 0.006) * k, -0.014, high / 2 - 0.02)), 0.036) for k in SIDES]
    top = [soft_(box(min(0.27, wide - 0.14), 0.095, 0.165, (0, 0.006, high + 0.125)), 0.034)] if head else []
    pins = [cyl(0.008, 0.13, "z", (0.06 * k, 0.008, high + 0.030), 8) for k in SIDES] if head else []
    place_ = lambda m, lean, dy, dz: move(rot(m, lean), x, y + dy, z + dz)  # noqa: E731
    return [place_(m, 4, 0, 0) for m in low] + [place_(m, -10, 0.235, 0.040) for m in back + top], [box(0.36, 0.40, 0.09, (x, y, z - 0.095), 0.02)] + [place_(m, -10, 0.235, 0.040) for m in pins]


def pedals(x, y, z, n=2, lean=35):
    """Brake and accelerator, and a clutch with n=3. z at their middle, and they hang from above."""
    spots = [(x + 0.085 * (i - (n - 1) / 2) * -1, i == n - 1) for i in range(n)]
    part("pedals", "metal_black", [bevel(move(rot(box(0.050 if gas else 0.066, 0.014, 0.130 if gas else 0.062), lean), a, y, z), (lambda p, d: True, 0.004), segs=1) for a, gas in spots], [tube([(a, y - 0.006, z + 0.010), (a, y - 0.050, z + 0.150)], 0.008, 6) for a, _ in spots], detail=0.5)


def lever(x, y, z, high=0.20, lean=-0.03):
    """A gear lever: its boot, which starts at z, its rod and its knob."""
    part("gear", "plastic_black", turned([(0, 0), (0, 0.052), (0.014, 0.048), (0.020, 0.036), (0.034, 0.032), (0.040, 0.022), (0.060, 0.012), (0.060, 0)], 16, "z", (x, y, z)), ball(0.024, (x, y + lean, z + high + 0.010), 12, (1, 1, 1.25)), detail=0.5)
    part("gear_rod", "chrome_rod", tube([(x, y, z + 0.050), (x, y + lean, z + high)], 0.0070, 8), detail=0.4)


def radio(x, y, z, lean=0):
    """The set that talks to the tower: a small box with its display, and its microphone on a hook. (x, y, z) is the middle of its face."""
    turn_ = Matrix.Translation((x, y, z)) @ Matrix.Rotation(rad(lean), 4, "X")
    at = lambda m: (m.transform(turn_), m)[1]  # noqa: E731
    part("radio", "plastic_black", [at(m) for m in (bevel(box(0.180, 0.080, 0.056, (0, -0.038, 0)), (lambda p, d: True, 0.005), segs=1), *[cyl(0.0095, 0.014, "y", (0.072 * k, 0.008, -0.006), 12) for k in SIDES], bevel(box(0.046, 0.030, 0.072, (0.125, 0.006, -0.012)), (lambda p, d: True, 0.010), segs=2), tube([(0.125, 0.006, -0.046), (0.118, 0.010, -0.105), (0.070, 0.008, -0.110), (0.045, -0.002, -0.026)], 0.0045, 6, 0.03))], detail=0.6)
    part("radio_face", "plastic_gloss", at(box(0.085, 0.004, 0.026, (0, 0.003, 0.006))), [at(box(0.012, 0.004, 0.007, (-0.032 + 0.016 * i, 0.003, -0.017))) for i in range(5)], detail=0.5)


def door_side(x, y, z, k, long=0.34):
    """The armrest of a door, with its pull and its opener. x: the face of the door, k: the side it is on."""
    part("door_rest", "plastic_black", bevel(box(0.062, long, 0.052, (x - 0.029 * k, y, z)), (lambda p, d: True, 0.014), segs=1), box(0.016, 0.085, 0.030, (x - 0.006 * k, y - 0.55 * long, z + 0.135)), detail=0.5)
