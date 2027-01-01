"""Parts that several machines share: hydraulic rams, hoses, pins, seats, wheels, lamps, heaps of earth. On top of shape.py."""
from shape import *


def hull(p, q, a, b, segs=7):
    """The outline round two circles: a plate with a pin at each end."""
    p, q = Vector(p[:2]), Vector(q[:2])
    way = q - p
    far, turn_ = way.length, math.degrees(math.atan2(way.y, way.x))
    lean = math.degrees(math.acos(max(-1, min(1, (a - b) / far))))
    return [(p.x + a * cos(turn_ + t), p.y + a * sin(turn_ + t)) for t in np.linspace(lean, 360 - lean, 2 * segs)] + [(q.x + b * cos(turn_ + t), q.y + b * sin(turn_ + t)) for t in np.linspace(-lean, lean, segs + 2)]


def strip(points, widths):
    """The outline of a line that is so wide at each point, half on each side."""
    p = [Vector(q[:2]) for q in points]
    left, right = [], []
    for i, (q, w) in enumerate(zip(p, widths)):
        a, b = p[max(0, i - 1)], p[min(len(p) - 1, i + 1)]
        way = ((q - a).normalized() if i else Vector((0, 0))) + ((b - q).normalized() if i < len(p) - 1 else Vector((0, 0)))
        way.normalize()
        side = Vector((-way.y, way.x)) * (w / 2)
        left.append(tuple(q + side))
        right.append(tuple(q - side))
    return left + right[::-1]


def at_x(x, *points):
    return [(x, *p) for p in points]


def along(p, q, t):
    """The point t metres from p towards q, both on a plane or in space. From q backwards when t is negative."""
    p, q = Vector(p), Vector(q)
    way = (q - p).normalized()
    return tuple(p + way * t if t >= 0 else q + way * t)


def pin(x0, x1, p, r, cap=True):
    """Across the machine, with a wider head on each side."""
    solid = [cyl(r, abs(x1 - x0), "x", ((x0 + x1) / 2, *p), 18)]
    return solid + ([cyl(r * 1.45, 0.022, "x", (x, *p), 20, 0.006) for x in (x0, x1)] if cap else [])


def ram(p, q, x, bore, bar, out, more=0.0):
    """A hydraulic cylinder on the YZ plane, from its foot to the eye of its rod, which is out by so much. Gives painted, bright and dark pieces, and where its hoses go.
    The eye comes first among the painted ones. more: how far the rod still comes out when it moves."""
    p, q = Vector((x, *p)), Vector((x, *q))
    way, far = (q - p).normalized(), (q - p).length
    neck = far - out - bar * 2.2
    aim = Vector((0, 1, 0)).rotation_difference(way).to_matrix().to_4x4()

    def lay(m, d):
        m.transform(Matrix.Translation(p + way * d) @ aim)
        return m

    long = neck - bore * 1.1
    painted = [lay(turned([(0, 0), (0, bore * 0.80), (bore * 0.25, bore), (long - 0.002, bore), (long, bore * 0.9), (long, 0)], 24, "y"), bore * 1.1), cyl(bore * 1.05, bore * 1.7, "x", tuple(p), 24, 0.008)]
    painted.insert(0, cyl(bar * 1.9, bar * 3.0, "x", tuple(q), 22, 0.008))
    dark = [lay(turned([(0, bar * 1.04), (0, bore * 1.14), (bore * 0.55, bore * 1.14), (bore * 0.70, bore * 0.92), (bore * 0.70, bar * 1.04)], 24, "y"), neck - bore * 0.5)]
    ports = [p + way * (bore * 1.6), p + way * (neck - bore * 0.9)]
    rod = out + bar * 1.6 + bore + more
    return painted, [lay(cyl(bar, rod, "y", (0, rod / 2 - bore - more, 0), 20), neck)], dark, ports


def hose(*points, r=0.014, bend=0.12, n=7):
    return tube(curve([tuple(p) for p in points], n) if len(points) > 2 else points, r, 6)


def bolts(spots, axis="x", r=0.013, h=0.014):
    return [cyl(r, h, axis, s, 6) for s in spots]


def seat(x, y, z, turned_=0):
    """A driver's seat that faces -Y, z at the cushion: cloth, and what it stands on."""
    soft = [move(rot(bevel(box(0.50, 0.50, 0.14), (lambda p, d: True, 0.045), segs=3), 4), x, y, z), move(rot(bevel(box(0.48, 0.13, 0.62, (0, 0, 0.31)), (lambda p, d: True, 0.045), segs=3), -10), x, y + 0.24, z + 0.04), move(rot(bevel(box(0.27, 0.09, 0.17), (lambda p, d: True, 0.032), segs=3), -8), x, y + 0.365, z + 0.78)]
    return soft, [box(0.36, 0.36, 0.20, (x, y, z - 0.165), 0.02), cyl(0.008, 0.16, "z", (x + 0.06, y + 0.35, z + 0.70), 8), cyl(0.008, 0.16, "z", (x - 0.06, y + 0.35, z + 0.70), 8)]


def rail(*points, r=0.016, bend=0.07):
    return tube(points, r, 10, bend)


def work_lamp(x, y, z, flip=1, tilt=12):
    """A square work lamp that looks at -Y (flip 1) or +Y: box, bracket, mirror, lens."""
    turn_ = Matrix.Translation((x, y, z)) @ Matrix.Rotation(0 if flip > 0 else math.pi, 4, "Z") @ Matrix.Rotation(rad(tilt), 4, "X")
    body = cut(bevel(box(0.13, 0.075, 0.10), (lambda p, d: p.y > -0.02 or abs(d.y) > 0.9, 0.018), segs=2), box(0.112, 0.03, 0.082, (0, -0.035, 0), 0.010))
    lens = box(0.110, 0.006, 0.080, (0, -0.028, 0), 0.002)
    for m in (body, lens):
        m.transform(turn_)
    return body, facing(lens, turn_ @ Vector((0, -0.028, 0)), turn_.to_3x3() @ Vector((0, -1, 0)), 2024)


def light_bar(modules, size, colour="amber", tag=""):
    """What shines inside a light bar: blocks of LEDs in a mirrored frame. modules: (x, y, z, which way it looks: -1 or 1 along Y). size: wide, high."""
    w, h = size
    for name, side in (("bar_a", -1), ("bar_b", 1)):  # one half flashes, and then the other
        part(name + tag, "lamp_beacon" if colour == "amber" else "lamp_red", [facing(box(w - 0.010, 0.010, h - 0.010, (x, y + 0.004 * k, z)), (x, y, z), (0, k, 0), 2011) for x, y, z, k in modules if x * side > 0], detail=1.4)
    part("bar_mirrors" + tag, "chrome_mirror", [box(w, 0.012, h, (x, y, z)) for x, y, z, _ in modules], detail=0.8)


def beacons(spots, style="ribs", s=1.0, colour="amber", tag=""):
    """Warning lamps with a clear lens, each standing on one of the spots: a foot, a coloured lens, and what shines inside it. s: how big, 1 is 0.13 m wide and 0.17 m high.
    ribs: an upright ribbed lens over a flash tube, its foot screwed down by two ears. It flashes twice, very fast, and waits. dome: a fluted dome in a clamp, over a bulb with a mirror that turns round it.
    leds: a smooth dome over a column of LEDs, which light up one side after the other. low: wide and flat, over eight mirrors that look all around, four of which flash and then the other four.
    What each does is in scripts/lights.ts, by the name of its part or its joint."""
    foot, glass, chrome, screws, lit = [], [], [], [], {}
    shines = "lamp_beacon" if colour == "amber" else "lamp_red"
    for n, p in enumerate(spots):
        up = lambda outline, segs=24: turned([(h * s, r * s) for h, r in outline], segs, "z", p)  # noqa: E731
        put = lambda m, x=0.0, y=0.0, z=0.0: move(m, p[0] + x * s, p[1] + y * s, p[2] + z * s)  # noqa: E731
        lens = lambda outline, ribs, segs=28: facing(up([*outline, (outline[0][0] + 0.002, 0)], segs), p, (0, 0, 1), ribs)  # noqa: E731
        lamp = lambda m, marks, way=(0, 0, 1), at=p: facing(m, at, way, marks)  # noqa: E731
        if style == "ribs":
            foot += [up([(-0.020, 0), (-0.020, 0.079), (0.004, 0.079), (0.009, 0.071), (0.046, 0.070), (0.049, 0.074), (0.056, 0.074), (0.056, 0)]), put(bevel(box(0.215 * s, 0.074 * s, 0.010 * s), (lambda q, d: abs(d.z) > 0.9, 0.014 * s), segs=2), z=0.002)]
            foot += [put(prism([(0.066 * k * s, 0.005 * s), (0.094 * k * s, 0.005 * s), (0.066 * k * s, 0.036 * s)][::k], "y", -0.0035 * s, 0.0035 * s), y=0.022 * j) for k in SIDES for j in SIDES]
            screws += [put(cyl(0.0068 * s, 0.006 * s, "z", segs=6), 0.093 * k, 0, 0.009) for k in SIDES]
            glass.append(lens([(0.052, 0.0705), (0.061, 0.0705), (0.063, 0.0665), (0.152, 0.0640), (0.163, 0.0585), (0.168, 0.0480), (0.169, 0.0)], 66))
            chrome.append(up([(0.056, 0), (0.056, 0.060), (0.061, 0.060), (0.066, 0.030), (0.066, 0)], 16))
            lit.setdefault("strobe", []).append(lamp(up([(0.066, 0), (0.066, 0.019), (0.140, 0.019), (0.146, 0.012), (0.146, 0)], 12), 1006))
        elif style == "dome":
            foot.append(up([(-0.020, 0), (-0.020, 0.064), (0.010, 0.064), (0.046, 0.0705), (0.046, 0)]))
            foot.append(up([(0.046, 0), (0.046, 0.030), (0.060, 0.030), (0.060, 0)], 12))
            screws.append(put(cyl(0.0060 * s, 0.008 * s, "y", segs=8), 0, -0.0755, 0.0535))
            glass.append(lens([(0.045, 0.0735), (0.047, 0.0755), (0.060, 0.0755), (0.063, 0.0690), (0.120, 0.0655), (0.146, 0.0570), (0.163, 0.0400), (0.172, 0.0180), (0.174, 0.0)], 22))
            # The mirror is behind the bulb at rest, and throws its light to the front. Seen from behind it is dark: that is why one of these seems to flash.
            bowl = lambda r: [(r * s * cos(a), r * s * sin(a)) for a in range(20, 161, 20)]  # noqa: E731
            shell = lambda a, b, lo, hi: put(prism(bowl(a) + bowl(b)[::-1], "z", lo * s, hi * s))  # noqa: E731
            joint = spinner(carrier[0], p, ahead=130 * n)
            part(f"beacon_mirror{tag}_{n}", "chrome_mirror", shell(0.050, 0.046, 0.064, 0.140), up([(0.059, 0), (0.059, 0.053), (0.065, 0.053), (0.065, 0)], 20), detail=0.8, sharp=50, moves=joint)
            part(f"beacon{tag}_{n}", shines, lamp(shell(0.0462, 0.0445, 0.066, 0.138), 3000), lamp(up([(0.060, 0), (0.060, 0.011), (0.085, 0.011), (0.098, 0.018), (0.116, 0.018), (0.128, 0.010), (0.131, 0)], 10), 3000), detail=1.5, sharp=62, moves=joint)
        elif style == "leds":
            foot.append(up([(-0.020, 0), (-0.020, 0.081), (0.020, 0.081), (0.024, 0.077), (0.036, 0.077), (0.036, 0)]))
            screws += [put(cyl(0.0048 * s, 0.005 * s, "z", segs=6), 0.0735 * cos(a), 0.0735 * sin(a), 0.045) for a in (45, 165, 285)]
            glass.append(lens([(0.034, 0.0785), (0.043, 0.0785), (0.046, 0.0700), (0.060, 0.0680), (0.128, 0.0645), (0.150, 0.0570), (0.163, 0.0430), (0.169, 0.0220), (0.170, 0.0)], 0))
            # Three sides of the column are on and five are off. It jumps by one side at a time, and as they are all alike it is only the light that goes round.
            side = lambda a, b: put(prism([(0, 0)] + [(0.045 * s * cos(-157.5 + 45 * q), 0.045 * s * sin(-157.5 + 45 * q)) for q in range(a, b + 1)], "z", 0.046 * s, 0.140 * s))  # noqa: E731
            joint = spinner(carrier[0], p, steps=8, ahead=135 * n)
            part(f"beacon{tag}_{n}", shines, lamp(side(0, 3), 1024), detail=1.5, moves=joint)
            part(f"beacon_off{tag}_{n}", "lamp_dark", lamp(side(3, 8), 1024), detail=1.5, moves=joint)
            chrome.append(up([(0.036, 0), (0.036, 0.062), (0.046, 0.062), (0.046, 0)], 16))
            foot.append(up([(0.139, 0), (0.139, 0.050), (0.144, 0.050), (0.144, 0)], 8))
        else:
            foot.append(up([(-0.020, 0), (-0.020, 0.128), (-0.008, 0.131), (0.010, 0.118), (0.022, 0.112), (0.022, 0)], 24))
            glass.append(lens([(0.021, 0.1110), (0.030, 0.1120), (0.036, 0.1070), (0.072, 0.1000), (0.088, 0.0900), (0.097, 0.0700), (0.101, 0.0350), (0.101, 0.0)], 0, 24))
            chrome.append(put(prism(circle(0.090 * s, segs=8), "z", 0.022 * s, 0.085 * s)))
            for k in range(8):
                a = 22.5 + 45 * k
                turn_ = Matrix.Translation(Vector(p) + Vector((0, 0, 0.0535 * s))) @ Matrix.Rotation(rad(a), 4, "Z") @ Matrix.Translation((0.083 * s, 0, 0))
                dish = turned([(0.0003 * s, 0), (0.0003 * s, 0.0285 * s), (0.0072 * s, 0.0290 * s), (0.0012 * s, 0.0150 * s), (0.0012 * s, 0)], 9, "x")
                shine = cyl(0.0130 * s, 0.0045 * s, "x", (0.0025 * s, 0, 0), 6)
                for m, marks in ((dish, 24), (shine, 3000)):
                    m.transform(turn_)
                    lit.setdefault("led_a" if cos(a) < 0 else "led_b", []).append(lamp(m, marks, (cos(a), sin(a), 0), tuple(turn_ @ Vector((0, 0, 0)))))
            screws += [put(cyl(0.0045 * s, 0.005 * s, "z", segs=6), 0.1215 * cos(a), 0.1215 * sin(a), 0.012) for a in (22.5, 142.5, 262.5)]
    part("beacon_foot" + tag, "plastic_black", foot, detail=0.9)
    part("beacon_lens" + tag, "glass_" + colour, glass, sharp=50)
    if chrome:
        part("beacon_mirror" + tag, "chrome_mirror", chrome, detail=0.8)
    for name, inside in lit.items():
        part(name + tag, shines, inside, detail=1.5, sharp=62)
    part("beacon_screws" + tag, "metal_zinc", screws, detail=0.5, sharp=62)


def flasher(x, y, z, colour="amber", s=1.0, tag="", foot=True):
    """The lamp of a cone or a barrier, lit by the sun's charge of the day: a round head that shines towards -Y and +Y, on a battery box that stands at z. 0.34 m high with s=1."""
    at = lambda m: move(m, x, y, z)  # noqa: E731
    R, H = 0.090 * s, 0.215 * s  # the head, and its middle
    poly = lambda pts: [(a * s, b * s) for a, b in pts]  # noqa: E731
    shell = [bevel(prism(poly([(-0.060, 0), (0.060, 0), (0.060, 0.050), (0.034, 0.080), (-0.034, 0.080), (-0.060, 0.050)]), "y", -0.036 * s, 0.036 * s), (lambda q, d: True, 0.007 * s), segs=2)] if foot else []
    shell += [turned([(0.078 * s, 0), (0.078 * s, 0.033 * s), (0.083 * s, 0.045 * s), (0.091 * s, 0.045 * s), (0.096 * s, 0.033 * s), (0.110 * s, 0.033 * s), (0.110 * s, 0)], 18, "z"), prism(poly([(-0.040, 0.094), (0.040, 0.094), (0.076, 0.160), (-0.076, 0.160)]), "y", -0.017 * s, 0.017 * s),
              prism(poly([(-0.058, 0.270), (0.058, 0.270), (0.058, 0.318), (-0.058, 0.318)]), "y", -0.024 * s, 0.024 * s), turned([(-0.027 * s, 0), (-0.027 * s, R), (-0.023 * s, R + 0.006 * s), (0.023 * s, R + 0.006 * s), (0.027 * s, R), (0.027 * s, 0)], 30, "y", (0, 0, H))]
    part("flasher" + tag, "plastic_yellow", [at(m) for m in shell], detail=1.1)
    lens = [(0.0265, 0), (0.0265, 0.086), (0.0300, 0.086), (0.0320, 0.072), (0.0370, 0.064), (0.0410, 0.040), (0.0430, 0)]
    made = [at(outwards(turned([(k * a * s, r * s) for a, r in lens], 26, "y", (0, 0, H)))) for k in SIDES]
    part("beacon" + tag if colour == "amber" else "red" + tag, "lamp_beacon" if colour == "amber" else "lamp_red", [facing(m, (x, y, z + H), (0, k, 0), 48) for m, k in zip(made, SIDES)], detail=1.6)
    part("flasher_screws" + tag, "metal_zinc", [at(cyl(0.0052 * s, 0.006 * s, "y", (0.0560 * i * s, 0.0310 * k * s, H + 0.0560 * j * s), 6)) for k in SIDES for i in SIDES for j in SIDES], detail=0.5)
    part("flasher_cells" + tag, "plastic_gloss", at(box(0.104 * s, 0.040 * s, 0.004 * s, (0, 0, 0.3195 * s))), at(tube([(0.055 * s, 0, 0.300 * s), (0.084 * s, 0, 0.292 * s), (0.104 * s, 0, 0.235 * s)], 0.0060 * s, 6)), *([at(box(0.018 * s, 0.006 * s, 0.018 * s, (0, -0.0365 * s, 0.040 * s)))] if foot else []), detail=0.7)


def mirror_head(x, y, z, wide, tall, k=1):
    """A mirror that looks back (+Y): its housing and its glass."""
    head = outwards(loft([[(x + 0.5 * wide * u * f, y + d, z + 0.5 * tall * v * f) for u, v in rect(2, 2, r=0.35, segs=4)] for d, f in ((-0.085, 0.45), (-0.075, 0.72), (-0.045, 0.90), (0.0, 0.99), (0.045, 1.0), (0.055, 0.97))]))
    return cut(head, box(wide - 0.03, 0.03, tall - 0.03, (x, y + 0.063, z), 0.012)), box(wide - 0.036, 0.005, tall - 0.036, (x, y + 0.050, z))


# --- Wheels


def big_tyre(R, half, rim, segs=36, bulge=1.0):
    """An earthmover's tyre: outer radius under the lugs, half its width, radius of the rim."""
    wall = [(0, R), (half * 0.62, R * 0.995), (half * 0.86, R * 0.965), (half * 0.97, R * 0.90), (half * 1.0 * bulge, (R + rim) / 2 + 0.03), (half * 0.95, rim + (R - rim) * 0.25), (half * 0.80, rim + 0.02), (half * 0.78, rim - 0.01)]
    return turned([(-x, r) for x, r in wall[:0:-1]] + wall, segs)


def chevrons(R, half, n, deep, wide):
    """The bars of a tractor's or loader's tread, one side turned half a step against the other."""
    bars = []
    for k in SIDES:
        for i in range(n):
            a0 = 360 * (i + (0.5 if k > 0 else 0)) / n
            rows = []
            for f, up in ((0.0, -0.01), (0.80, -0.012), (1.0, -0.11)):
                x, r, a = k * half * (0.03 + 0.97 * f), R + deep + up * R / 0.8, a0 + 360 / n * 0.62 * f
                step = math.degrees(wide / R) * (1 + 0.25 * f)
                under = r - deep - 0.02
                rows.append([(x, r * cos(a - step / 2 * 0.86), r * sin(a - step / 2 * 0.86)), (x, r * cos(a + step / 2 * 0.86), r * sin(a + step / 2 * 0.86)), (x, under * cos(a + step / 2), under * sin(a + step / 2)), (x, under * cos(a - step / 2), under * sin(a - step / 2))])
            bars.append(outwards(loft(rows)))
    return bars


def dished_rim(rim, half, deep, segs=30):
    """A one-piece earthmover's rim: its barrel, and the disc set back by deep."""
    return [turned([(-half * 0.82, rim - 0.012), (half * 0.80, rim - 0.012), (half * 0.86, rim + 0.022), (half * 0.90, rim + 0.018), (half * 0.84, rim - 0.035), (-half * 0.82, rim - 0.035)], segs),
            turned([(half - deep - 0.03, 0), (half - deep, 0), (half - deep, rim * 0.52), (half - deep + 0.05, rim * 0.70), (half - deep + 0.05, rim - 0.020), (half - deep + 0.02, rim - 0.020), (half - deep - 0.03, rim * 0.52)], segs)]


def ring_bolts(x, r, n, size=0.018):
    return [cyl(size, 0.030, "x", (x, r * cos(360 * i / n), r * sin(360 * i / n)), 6) for i in range(n)]


def standing(x, axles, z):
    """Where wheels go, on both sides, with their outside outwards."""
    return [Matrix.Translation((k * x, w, z)) @ Matrix.Rotation(0 if k > 0 else math.pi, 4, "Z") for k in SIDES for w in axles]


# --- Crawler tracks and screws


def crawler(spots, y0, y1, z, r, wide, count, groups=4, tag="", rollers=4):
    """Crawler tracks with rubber pads, on machines that must not mark the pavement. spots: (x, y) of each one. y0 and y1: its two wheels, from there.
    z: how high their axles are. r: the line of the chain round them. The pads stand 8 cm outside it."""
    line = [(y0 - r * sin(t), z - r * cos(t)) for t in np.linspace(0, 180, 40)] + [(y0 + (y1 - y0) * t, z + r) for t in np.linspace(0.01, 0.99, 60)] + [(y1 + r * sin(t), z + r * cos(t)) for t in np.linspace(0, 180, 40)] + [(y1 + (y0 - y1) * t, z - r) for t in np.linspace(0.01, 0.99, 60)]
    p = np.array(line + line[:1])
    far = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))])
    at, step = lambda s: np.array([np.interp(s % far[-1], far, p[:, i]) for i in (0, 1)]), far[-1] / count  # noqa: E731
    pad = bevel(box(wide, step - 0.020, 0.046, (0, 0, 0.057)), (lambda *_: True, 0.009), segs=1)
    plates = merged([box(wide - 0.03, step - 0.008, 0.016, (0, 0, 0.0265))] + [box(0.030, step * 1.04, 0.062, (0.055 * k, 0, -0.012)) for k in SIDES])
    places = []
    for x, y in spots:
        for i in range(count):
            way = at(step * (i + 0.4)) - at(step * (i - 0.4))
            middle = (at(step * (i + 0.4)) + at(step * (i - 0.4))) / 4 + at(step * i) / 2
            places.append(Matrix.Translation((x, y + middle[0], middle[1])) @ Matrix.Rotation(math.atan2(way[1], way[0]), 4, "X"))
    for g in range(groups):
        some = [m for i, m in enumerate(places) if i % count % groups == g]
        some = some[g % 5:] + some[:g % 5]
        part(f"{tag}pads{g}", "rubber_tyre", copy(pad), at=some, sharp=25)
        part(f"{tag}chain{g}", "metal_track", copy(plates), at=some, detail=0.5)
    inner, half = r - 0.043, wide / 2
    for name, look, *what in (
        ("beam", "paint_dark", lambda x, y: [bevel(prism(fillet([(y + y0 + 0.10, z - 0.100, 0.03), (y + y1 - 0.10, z - 0.100, 0.03), (y + y1 - 0.10, z + 0.070, 0.05), (y + y0 + 0.10, z + 0.070, 0.05)]), "x", x - half * 0.62, x + half * 0.62), (lambda *_: True, 0.010), segs=1)]),
        ("rolls", "metal_track", lambda x, y: [cyl(0.055, half * 1.3, "x", (x, y + w, z - inner + 0.055), 12, 0.008) for w in np.linspace(y0 + 0.24, y1 - 0.24, rollers)] + [cyl(inner + 0.002, 0.150, "x", (x, y + w, z), 26, 0.008) for w in (y0, y1)]),
        ("hubs", "paint_dark", lambda x, y: [cyl(inner * 0.66, half * 1.36, "x", (x, y + w, z), 24, 0.016) for w in (y0, y1)]),
        ("hub_nuts", "metal_zinc", lambda x, y: [cyl(0.011, half * 1.36 + 0.022, "x", (x, y + w + inner * 0.50 * cos(a), z + inner * 0.50 * sin(a)), 6) for w in (y0, y1) for a in range(0, 360, 45)]),
    ):
        part(tag + name, look, [what[0](x, y) for x, y in spots], detail=0.8)


def screw(r, core, pitch, a, b, at=(0, 0), hand=1, segs=14, thick=0.014):
    """The blade of an auger along X, from a to b, round the point (y, z)."""
    n, rows = int(abs(b - a) / pitch * segs), []
    for i in range(n + 1):
        x, t = a + (b - a) * i / n, 360 * hand * i / segs
        rows.append([(x + d, at[0] + w * cos(t), at[1] + w * sin(t)) for d, w in ((-thick / 2, core), (-thick / 2, r), (thick / 2, r), (thick / 2, core))])
    return outwards(loft(rows))


# --- Earth and stones


def mound(height, xs, ys, base=-0.03, closed_=True):
    """A lump of loose material: height(x, y) over a grid, closed underneath."""
    nx, ny = len(xs), len(ys)
    ground = [(x, y, max(base + 0.004, height(x, y))) for y in ys for x in xs]
    n = nx * ny
    faces = [[j * nx + i, j * nx + i + 1, (j + 1) * nx + i + 1, (j + 1) * nx + i] for j in range(ny - 1) for i in range(nx - 1)]
    rim = [i for i in range(nx)] + [j * nx + nx - 1 for j in range(1, ny)] + [(ny - 1) * nx + i for i in range(nx - 2, -1, -1)] + [j * nx for j in range(ny - 2, 0, -1)]
    return outwards(mesh(ground + [(ground[i][0], ground[i][1], base) for i in rim], faces + [[rim[a], rim[(a + 1) % len(rim)], n + (a + 1) % len(rim), n + a] for a in range(len(rim))] + [[n + a for a in range(len(rim))]]))


def rough(x, y, seed=0.0):
    """Clods of every size, about 0 to 0.2 m."""
    p = Vector((x + seed, y - seed, seed))
    return 0.10 * noise.fractal(p * 1.6, 1, 2, 3) + 0.045 * abs(noise.fractal(p * 6.5, 1, 2, 3)) + 0.018 * noise.noise(p * 21)


def tipped(lumps, slope=0.66, lump=1.0, seed=0.0, soft=0.30):
    """The height of loads tipped from a lorry. lumps: (x, y, height) of each. They lie at their angle of rest, round on top."""
    def height(x, y):
        best = 0
        for i, (a, b, h) in enumerate(lumps):
            far = math.hypot(x - a, (y - b) * 1.06)
            far *= 1 + 0.14 * math.sin(2 * math.atan2(y - b, x - a) + i + seed) + 0.06 * math.sin(5 * math.atan2(y - b, x - a) + 2 * i)
            here = h + soft * slope - math.sqrt(far ** 2 + soft ** 2) * slope
            best = 0.5 * (best + here + math.sqrt((best - here) ** 2 + 0.03))
        return best - 0.10 + lump * (rough(x, y, seed) - 0.05)
    return height


def on_ground(m):
    """Cut off where it meets the ground."""
    return cut(m, box(40, 40, 2, (0, 0, -1)))


def stone(size, flat=0.7):
    b = bmesh.new()
    bmesh.ops.create_icosphere(b, subdivisions=1, radius=size)
    for v in b.verts:
        v.co *= 0.72 + 0.5 * random.random()
    m = bpy.data.meshes.new("m")
    b.to_mesh(m)
    b.free()
    m.transform(Matrix.Diagonal((1, random.uniform(0.6, 1), random.uniform(flat - 0.2, flat + 0.15), 1)))
    return rot(m, random.uniform(0, 360), random.uniform(0, 40), random.uniform(0, 360))


def scattered(on, n, where, sizes, sink=0.25):
    """Stones on a surface. where() gives x and y; sizes is the smallest and the largest."""
    tree, stones = BVHTree.FromPolygons([v.co for v in on.vertices], [p.vertices for p in on.polygons]), []
    for _ in range(n):
        x, y = where()
        hit = tree.ray_cast(Vector((x, y, 50)), Vector((0, 0, -1)))[0]
        size = sizes[0] + (sizes[1] - sizes[0]) * random.random() ** 2.6
        if hit:
            stones.append(move(stone(size), x, y, hit.z + size * (0.45 - sink)))
    return stones


# --- Cabs with curved glass


def cabin(look, outline, x0, x1, bend, front=(), back=(), left=(), right=(), top=(), doors=(), cuts=(), wall=0.052, detail=1.7, wipe=None, name="cab"):
    """An operator's cab: its shell, the glass that follows it and the black rims. outline: the profile on the YZ plane.
    The openings are outlines too: on XZ for front and back, on YZ for the sides (left is +X), on XY for the top. doors: (side, outline)."""
    outline = list(outline)
    y, z = ([p[i] for p in outline] for i in (0, 1))
    y, z = (min(y) + max(y)) / 2, (min(z) + max(z)) / 2
    skin = lambda a, b: cut(prism(offset(outline, a), "x", x0, x1), prism(offset(outline, b), "x", x0 - 1, x1 + 1))  # noqa: E731
    holes, glass, rims = [], [], []
    for some, axis, a, b in ((front, "y", y - 9, y), (back, "y", y, y + 9), (top, "z", z, z + 9)):
        for o in some:
            holes.append(prism(o, axis, a, b))
            glass.append(common(skin(-0.010, -0.016), prism(offset(o, -0.020), axis, a, b)))
            rims.append(common(skin(-0.004, -0.022), frame(offset(o, 0.001), offset(o, -0.028), axis, a, b)))
    for some, x in ((left, x1 - 0.014), (right, x0 + 0.014)):
        for o in some:
            holes.append(prism(o, "x", x - 0.1, x + 0.1))
            glass.append(prism(offset(o, -0.014), "x", x - 0.003, x + 0.003))
            rims.append(ring(offset(o, 0.001), 0.020, "x", x - 0.010, x + 0.010))
    gaps = [ring(offset(o, 0.004), 0.007, "x", *((x1 - 0.02, x1 + 0.1) if k > 0 else (x0 - 0.1, x0 + 0.02))) for k, o in doors]
    shell = pillow(outline, "x", x0, x1, 0.042, 4)
    part(name, look, bend(cut(shell, prism(offset(outline, -wall), "x", x0 + wall, x1 - wall), *holes, *gaps, *cuts)), detail=detail)
    part("panes" if name == "cab" else name + "_panes", "glass_clear", bend(glass), wipe=wipe)
    part("seals" if name == "cab" else name + "_seals", "rubber_seal", bend(rims), detail=0.6)


def cab_roof(half, y0, y1, z, visor=0.09, lamp=0.42):
    """A moulded roof that sits down over the top of a cab, a visor over the screen, and work lamps set into it at both ends.
    half, y0, y1: the top of the cab. z: how high it is. Gives the roof, the black round the lamps, and their lenses."""
    rows = [(-0.075, 0.004, 0.0), (-0.070, 0.046, 1.0), (-0.052, 0.062, 1.0), (0.012, 0.060, 0.92), (0.040, 0.040, 0.72), (0.058, 0.0, 0.40), (0.069, -0.09, 0.10), (0.073, -0.22, 0.0)]
    body = outwards(loft([[(x, y, z + up - 0.030 * (x / half) ** 2) for x, y in rect(2 * (half + grow), y1 - y0 + 2 * grow + visor * ahead, (0, (y0 + y1 - visor * ahead) / 2), r=max(0.05, 0.15 + grow), segs=6)] for up, grow, ahead in rows]))
    dark, lit, front, back = [], [], y0 - 0.061 - visor, y1 + 0.061
    for k in SIDES:
        for y, s in ((front, -1), (back, 1)):
            at = (lamp * k, z - 0.026 - 0.030 * (lamp / half) ** 2)
            body = cut(body, box(0.170, 0.110, 0.056, (at[0], y, at[1]), 0.010))
            dark.append(cut(box(0.168, 0.030, 0.054, (at[0], y - s * 0.042, at[1]), 0.008), box(0.146, 0.030, 0.036, (at[0], y - s * 0.030, at[1]), 0.004)))
            lit.append(box(0.148, 0.006, 0.038, (at[0], y - s * 0.042, at[1])))
    return body, dark, lit


def wiper(at, *way):
    """A wiper on a curved screen. at(x, s, h): the point s up the glass and h in front of it. way: x of the pivot, of the arm's end, and the two ends of the blade as (x, s)."""
    x0, x1, s1, a, b = way
    return [cyl(0.018, 0.045, "y", at(x0, -0.02, 0.012), 12), tube([at(x0, -0.02, 0.032), at(x0 + (x1 - x0) * 0.3, s1 * 0.35, 0.034), at(x1, s1, 0.017)], 0.009, 7), tube([at(a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, 0.006) for t in np.linspace(0, 1, 6)], 0.009, 6)]


def flag(wave, across, up, n=5):
    """A chequered flag. wave(u, v) is where the cloth is, both from 0 to 1. Gives the squares of each colour."""
    cells = {0: [], 1: []}
    for i in range(across):
        for j in range(up):
            rows = [[Vector(wave((i + a / n) / across, (j + b / 2) / up)) for a in range(n + 1)] for b in range(3)]
            out = (rows[0][1] - rows[0][0]).cross(rows[1][0] - rows[0][0]).normalized() * 0.0015
            spots = [tuple(p + out * d) for d in SIDES for row in rows for p in row]
            at = lambda d, b, a: d * 3 * (n + 1) + b * (n + 1) + a  # noqa: E731
            faces = [[at(d, b, a), at(d, b, a + 1), at(d, b + 1, a + 1), at(d, b + 1, a)] for d in (0, 1) for b in range(2) for a in range(n)]
            rim = [(0, a) for a in range(n)] + [(b, n) for b in range(2)] + [(2, a) for a in range(n, 0, -1)] + [(b, 0) for b in range(2, 0, -1)]
            faces += [[at(0, *p), at(0, *q), at(1, *q), at(1, *p)] for p, q in zip(rim, rim[1:] + rim[:1])]
            cells[(i + j) % 2].append(mesh(spots, faces))
    return cells
