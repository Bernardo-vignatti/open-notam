# texture: 4096
# Airfield operations pickup, double cab: yellow with large black checks, three amber beacons, a sports bar, and a winch behind its bull bar. Metres, Z up, it drives to -Y.
# joined: checks cab, bull cab, bumper_low cab, hooks cab, skid cab, slashes bumper, beacon_feet tray, tray cab, bar_bolts sport_bar, tread tyre, liners bed, liners cab, words bed, bumper cab, frame cab, cowl wipers, disc disc, frame frame, gate_latch gate_latch, lamp_cover lamp_box, lamp_back lamp_box, mirrors mirrors, sport_bar sport_bar, slashes cab, wheel wheel, frame disc, bull bumper, bull bumper_low, bull winch, bull bull, winch winch, winch cable, bull intake, skid bumper_low, bull skid, bull frame, hooks bumper_low, bull plate_f
from kit import *

W = 0.92              # half width of the straight drawing
WF, WR = -1.60, 1.485  # axles
R = 0.372
BELT = 1.25           # the foot of the side windows and the rail of the bed are on one line


def arch(w, grow=0.0, low=0.20, segs=26):
    """The opening over a wheel: wider than round, and straight below the hub."""
    a, b, n = 0.452 + grow, 0.490 + grow, 2 / 2.25
    foot = math.degrees(math.asin((max(0, low - R) / b) ** (1 / n)))
    line = [(w + a * np.sign(cos(t)) * abs(cos(t)) ** n, R + b * abs(sin(t)) ** n) for t in np.linspace(foot, 180 - foot, segs)]
    return [(line[0][0], low - 1e-4)] + line + [(line[-1][0], low - 1e-4)]


def band(w, outer, inner, low, x0, x1, segs=26):
    """A strip round that opening, open at its foot."""
    return outwards(loft([[(x0, *p), (x1, *p), (x1, *q), (x0, *q)] for p, q in zip(arch(w, outer, low, segs), arch(w, inner, low, segs))]))


def how(x, y, z):
    a = np.abs(x) / W
    # The side: out to the shoulder, a soft crease there, then in towards the roof.
    k = table(z, (0.36, 0.930), (0.46, 0.955), (0.54, 0.980), (0.68, 0.978), (0.88, 0.990), (1.04, 1.0), (1.095, 0.998), (1.135, 0.982), (1.25, 0.948), (1.50, 0.868), (1.66, 0.808), (1.76, 0.765), (1.84, 0.72))
    k = k * (1 - 0.045 * smooth(y, -1.5, -2.45) - 0.020 * smooth(y, 1.6, 2.6))
    # The wings swell over the wheels.
    swell = sum(0.036 * smooth(np.hypot(y - w, (z - R) * 0.94), 0.66, 0.49) for w in (WF, WR)) * smooth(a, 0.78, 0.96) * smooth(z, 1.16, 0.90)
    bow = 0.17 * a ** 2.4 * smooth(y, -1.85, -2.42) + 0.10 * (a ** 2 - 0.72) * smooth(z, 1.12, 1.26) * smooth(y, 0.1, -0.5) - 0.035 * a ** 2 * smooth(z, 1.24, 1.32) * smooth(y, 0.6, 0.85)
    crown = 0.045 * a ** 2.4 * smooth(y, -1.05, -1.35) * smooth(z, 0.98, 1.10) + 0.034 * a ** 2 * smooth(z, 1.69, 1.78)
    dome = 0.014 * smooth(a, 0.66, 0.56) * smooth(z, 1.05, 1.11) * smooth(y, -1.22, -1.42) * smooth(y, -2.36, -2.1)
    return x * k + np.sign(x) * swell, y + bow, z - crown + dome


bend = Bend(how, x=[0] + [k * v for k in SIDES for v in (0.24, 0.46, 0.58, 0.68, 0.76, 0.83, 0.88)], y=steps(-2.42, -1.90, 0.104) + steps(-1.80, -1.16, 0.128) + [-1.08, -1.02, -0.95] + steps(-0.75, 0.86, 0.23) + steps(0.92, 2.08, 0.116) + [2.30],
            z=[0.54, 0.66, 0.78, 0.88, 0.96, 1.04, 1.095, 1.135, 1.19, 1.25, 1.37, 1.50, 1.61, 1.69, 1.735, 1.78])
arches = [prism(arch(w), "x", k * 0.64, k * 1.10) for k in SIDES for w in (WF, WR)]
GLASS = ((-1.21, 1.262), (-0.53, 1.712))  # windscreen, bottom and top
BACK = ((0.950, 1.262), (0.825, 1.690))
hood = curve([(-2.392, 1.072), (-2.16, 1.128), (-1.72, 1.200), (-1.21, 1.262)], 5)
roof = curve([(-0.53, 1.712), (-0.35, 1.762), (0.0, 1.797), (0.32, 1.802), (0.60, 1.785), (0.80, 1.752)], 4)


# --- From far away: the same curves, with few points
if LOD:
    near = LOD == 2
    rough = Bend(how, x=[0, -0.5, 0.5, -0.8, 0.8] if near else [], y=[-2.2, -1.95, -1.6, -1.0, 0.2, 1.5] if near else [], z=[0.78, 1.095, 1.25, 1.5] if near else [1.25])
    outline = [(-2.32, 0.46), (-2.40, 0.72), (-2.392, 1.072), (-1.21, 1.262), (-0.53, 1.712), (-0.20, 1.785), (0.60, 1.785), (0.80, 1.745), (0.95, 1.262), (0.95, 0.46)]
    wheels = [(k * 0.79, w, R) for k in SIDES for w in (WF, WR)]
    if near:
        edge = (lambda p, d: abs(p.x) > W - 0.01 and p.z > 0.9 and p.y < 0.90 and abs(d.x) < 0.1, 0.055), (lambda p, d: p.y < -2.3 and abs(d.z) > 0.9, 0.14)
        part("body", "carpaint_yellow", rough([bevel(prism(outline, "x", -W, W), *edge, segs=2), cut(box(2 * W, 1.56, 0.735, (0, 1.755, 0.877)), box(1.52, 1.43, 0.9, (0, 1.755, 1.22)))]))
        part("windows", "glass_dark", rough([on_slope([(-0.79, 0.04), (0.79, 0.04), (0.77, 0.80), (-0.77, 0.80)], *GLASS, -0.01, 0.004), on_slope([(-0.72, 0.05), (0.72, 0.05), (0.70, 0.40), (-0.70, 0.40)], *BACK, -0.01, 0.004, -1)]
             + [prism([(-1.10, 1.225), (0.80, 1.262), (0.70, 1.70), (-0.02, 1.71), (-0.50, 1.69), (-1.13, 1.285)], "x", k * 0.91, k * 0.9265) for k in SIDES]))
        part("bumpers", "plastic_black", rough([box(1.10, 0.03, 0.14, (0, -2.475, 0.63)), box(1.76, 0.16, 0.15, (0, 2.62, 0.58)), box(0.84, 0.03, 0.18, (0, -2.398, 0.95)), box(1.76, 0.30, 0.05, (0, -2.33, 0.41))] + [box(0.16, 1.80, 0.05, (0.88 * k, -0.06, 0.385)) for k in SIDES]
             + [prism(arch(w, 0, 0.40, 5), "x", k * 0.80, k * 0.930) for k in SIDES for w in (WF, WR)]), [box(0.21, 0.10, 0.17, (0.99 * k, -0.94, 1.37)) for k in SIDES])
        part("nose", "carpaint_yellow", rough(prism([(-2.05, 0.43), (-2.40, 0.43), (-2.47, 0.50), (-2.47, 0.80), (-2.40, 0.845), (-2.05, 0.845)], "x", -0.925, 0.925)))
        squares = [[(k * 0.924, -1.15 + 0.2045 * (i + d), 0.505 + 0.19 * (j + e)) for d, e in ((0, 0), (1, 0), (1, 1), (0, 1))][::k] for k in SIDES for i in range(10) for j in range(4) if (i + j) % 2]
        part("checks", "carpaint_black", rough(mesh([p for q in squares for p in q], [[4 * n + m for m in range(4)] for n in range(len(squares))]), fine=False))
        part("sign", "plastic_plate", rough([box(0.012, 0.50, 0.40, (k * 0.922, -0.64, 0.87)) for k in SIDES] + [box(0.012, 0.50, 0.17, (k * 0.922, 0.36, 0.98)) for k in SIDES]))
        part("bull", "paint_dark", tube([(0.28, -2.45, 0.44), (0.28, -2.68, 0.46), (0.27, -2.68, 0.88), (-0.27, -2.68, 0.88), (-0.28, -2.68, 0.46), (-0.28, -2.45, 0.44)], 0.032, 4), box(0.50, 0.20, 0.16, (0, -2.60, 0.51)), tube([(0.80, 1.03, 1.26), (0.69, 0.90, 1.76), (0.5, 0.88, 1.84), (-0.5, 0.88, 1.84), (-0.69, 0.90, 1.76), (-0.80, 1.03, 1.26)], 0.041, 4), [tube([(0.70 * k, 0.93, 1.74), (0.80 * k, 1.50, 1.26)], 0.036, 4) for k in SIDES], box(1.30, 0.28, 0.03, (0, -0.16, 1.87)))
        part("heads", "lamp_far", rough([box(0.36, 0.06, 0.16, (0.67 * k, -2.385, 0.955)) for k in SIDES]))
        part("tails", "lamp_tail", rough([box(0.15, 0.12, 0.33, (0.86 * k, 2.49, 0.99)) for k in SIDES]))
        part("load", "metal_aluminium", box(1.20, 0.42, 0.40, (0, 1.32, 1.02)))
        part("tyres", "tyre_road", [cyl(R, 0.25, "x", at, 13) for at in wheels])
        part("rims", "metal_rim", [cyl(0.205, 0.262, "x", at, 8) for at in wheels])
    else:
        part("body", "carpaint_yellow", rough([prism([(-2.45, 0.45), (-2.40, 1.07), (-1.21, 1.25), (2.62, 1.25), (2.62, 0.48)], "x", -W, W)]))
        part("cab", "glass_far", rough(prism([(-1.21, 1.25), (-0.45, 1.77), (0.78, 1.77), (0.95, 1.25)], "x", -W, W)))
        part("tyres", "tyre_road", [box(1.80, 0.70, 0.45, (0, w, 0.225)) for w in (WF, WR)])
    part("beacon", "lamp_beacon", [cyl(0.060, 0.17, "z", (x, -0.16, 1.96), 6) for x in (-0.46, 0.25, 0.46)] if near else box(1.0, 0.12, 0.14, (0, -0.16, 1.95)))
    save()

# --- Cab and nose, in one side profile
side = [(-1.60, 0.47), (-1.60, 0.385), (-2.32, 0.385, 0.06), (-2.438, 0.460, 0.07), (-2.464, 0.640, 0.40), (-2.442, 0.805, 0.058), (-2.400, 0.850, 0.058), (*hood[0], 0.075), *hood[4:-1], (*hood[-1], 0.02), (*roof[0], 0.18), *roof[1:-4], (*roof[-1], 0.080), (*BACK[0], 0.3), (0.950, 0.47, 0.06)]


def cab_of(d=0.0):
    """The whole of it, d larger all round. The bumper stands a little proud of the lamps, and is flush with the wings."""
    plan = lambda y, r_: prism(fillet([(-W - d, y - d, r_), (W + d, y - d, r_), (W + d, 1.2), (-W - d, 1.2)], segs=10), "z", *((0.3, 0.8475) if y < -2.45 else (0.8475, 1.9)))  # noqa: E731
    return common(pillow(offset(fillet(side, segs=5), d), "x", -W - d, W + d, 0.055, 5), union(plan(-2.475, 0.29), plan(-2.420, 0.27)))


shell = cab_of()
hollow_ = [(-1.05, 0.60), (0.89, 0.60), (0.895, 1.25), (0.775, 1.680), (0.70, 1.730), (0.32, 1.752), (0.0, 1.747), (-0.32, 1.712), (-0.47, 1.668), (-1.10, 1.255), (-1.10, 1.0)]
cabin = prism(hollow_, "x", -0.853, 0.853)
front_door = [(-1.085, 0.505, 0.05), (-0.082, 0.505, 0.03), (-0.082, 1.716, 0.02), (-0.36, 1.710, 0.25), (-0.515, 1.678, 0.06), (-1.112, 1.285, 0.06), (-1.148, 1.215, 0.05), (-1.130, 1.0, 0.4)]
rear_door = [(-0.058, 0.505, 0.03), (0.60, 0.505, 0.16), (0.845, 0.84, 0.25), (0.880, 1.20, 0.2), (0.775, 1.640, 0.14), (0.67, 1.712, 0.08), (-0.058, 1.716, 0.02)]
front_glass = [(-1.050, 1.282, 0.04), (-1.005, 1.226, 0.04), (-0.155, 1.250, 0.02), (-0.155, 1.688, 0.02), (-0.36, 1.683, 0.25), (-0.495, 1.655, 0.08)]
rear_glass = [(0.012, 1.254, 0.02), (0.650, 1.272, 0.07), (0.722, 1.335, 0.10), (0.655, 1.640, 0.10), (0.590, 1.686, 0.06), (0.012, 1.688, 0.02)]
gaps = [ring(offset(fillet(d), 0.003), 0.006, "x", k * 0.895, k * 1.0) for d in (front_door, rear_door) for k in SIDES]
bonnet = [(-0.775, -2.70), (0.775, -2.70), (0.775, -1.285, 0.04), (-0.775, -1.285, 0.04)]
gaps += [ring(fillet(bonnet), 0.006, "z", 1.062, 1.35), box(1.56, 0.12, 0.006, (0, -2.40, 1.062))]
screen = fillet([(-0.79, 0.030, 0.06), (0.79, 0.030, 0.06), (0.775, 0.780, 0.10), (0, 0.795, 3.0), (-0.775, 0.780, 0.10)], segs=5)
window = fillet([(-0.735, 0.050, 0.05), (0.735, 0.050, 0.05), (0.715, 0.385, 0.08), (-0.715, 0.385, 0.08)], segs=4)
opening = [on_slope(screen, *GLASS, -0.12, 0.05), on_slope(window, *BACK, -0.12, 0.05, -1)] + [prism(fillet(g), "x", k * 0.79, k * 1.0) for g in (front_glass, rear_glass) for k in SIDES]
# Lamps that follow the bonnet back round the corner.
lamp_front = fillet([(0.425, 0.882, 0.03), (0.62, 0.868, 0.05), (1.0, 0.890), (1.0, 1.050), (0.500, 1.050, 0.02)])
lamp_side = fillet([(-2.75, 0.70), (-2.42, 0.70), (-2.330, 0.892, 0.10), (-2.095, 1.022, 0.02), (-2.115, 1.050, 0.015), (-2.75, 1.050)])
socket = common(prism(lamp_front, "y", -2.75, -1.9), prism(lamp_side, "x", 0.3, 1.0))
grille = fillet([(-0.370, 0.880, 0.03), (0.370, 0.880, 0.03), (0.450, 1.040, 0.03), (-0.450, 1.040, 0.03)])
intake = fillet([(-0.50, 0.555, 0.03), (0.50, 0.555, 0.03), (0.545, 0.710, 0.03), (-0.545, 0.710, 0.03)])
FOG = (0.715, 0.635)
# The seam of the bumper: under the lamps, then down to the wheel.
line = [(-2.80, 0.8445), (-2.30, 0.8445), (-1.80, 0.745)]
seam = cut(prism(line + [(y, z + 0.006) for y, z in line[::-1]], "x", -1, 1), box(1.76, 1.40, 1, (0, -1.66, 0.8)))
low_ = box(3, 1.0, 0.147, (0, -2.45, 0.3735))
handles = [(-0.235, 1.128), (0.700, 1.138)]
cups = [ball(1, (k * 0.940, y, z), 24, (0.045, 0.085, 0.034)) for y, z in handles for k in SIDES]
solid = shell
shell = cut(shell, cabin, *arches, *opening, *gaps, *cups, both(copy(socket)), prism(grille, "y", -2.75, -2.31), box(1.62, 0.055, 0.2, (0, -1.235, 1.295)), prism(intake, "y", -2.7, -2.40), both(cyl(0.074, 0.075, "y", (FOG[0], -2.44, FOG[1]), 26)), seam)
lower = common(copy(shell), copy(low_))
shell = cut(shell, low_)
part("cab", "carpaint_yellow", bend(lined(shell, offset(hollow_, 0.006), 0.858)), detail=2.2)

# --- Glass: flush, in black rims, and curved like the body
part("panes", "glass_clear", bend([on_slope(offset(screen, -0.028), *GLASS, -0.009, -0.004), on_slope(offset(window, -0.02), *BACK, -0.009, -0.004, -1)]
     + [prism(offset(fillet(g), -0.008), "x", k * 0.905, k * 0.910) for g in (front_glass, rear_glass) for k in SIDES]), wipe=[(*bend.point(x, *GLASS[0]), 0.58) for x in (0.40, -0.22)])
part("seals", "rubber_seal", bend([on_slope((offset(screen, 0.001), offset(screen, -0.045)), *GLASS, -0.020, -0.003), on_slope((offset(window, 0.001), offset(window, -0.035)), *BACK, -0.020, -0.003, -1)]
     + [ring(offset(fillet(g), 0.001), 0.014, "x", k * 0.850, k * 0.9165) for g in (front_glass, rear_glass) for k in SIDES]), detail=0.5)
# The frames of the doors are black, so that the side windows read as one long band.
above = prism([(-1.30, 1.216), (1.0, 1.264), (1.0, 1.9), (-1.30, 1.9)], "x", -1, 1)
frames = [cut(common(prism(offset(fillet(d), -0.0010), "x", k * 0.9165, k * 0.9215), above), prism(offset(fillet(g), 0.0003), "x", k * 0.8, k * 1.0)) for d, g in ((front_door, front_glass), (rear_door, rear_glass)) for k in SIDES]
part("frames", "carpaint_black", bend(frames))
part("cowl", "trim_black", bend([box(1.60, 0.052, 0.05, (0, -1.235, 1.212))] + [box(0.50, 0.007, 0.012, (0.45 * k, -1.25 + 0.012 * i, 1.240)) for k in SIDES for i in range(3)]), detail=0.5)
wiper_ = []
up = Vector((GLASS[1][0] - GLASS[0][0], GLASS[1][1] - GLASS[0][1])).normalized()
for x0, x1, x2 in ((0.40, 0.10, -0.26), (-0.22, -0.38, -0.62)):
    p = lambda x, s, h: bend.point(x, GLASS[0][0] + up.x * s - up.y * h, GLASS[0][1] + up.y * s + up.x * h)  # noqa: E731
    wiper_ += [cyl(0.014, 0.03, "z", bend.point(x0, -1.24, 1.242), 10), tube([bend.point(x0, -1.24, 1.255), p(x0, 0.02, 0.022), p(x1, 0.115, 0.014)], 0.006, 6), tube([p(x1 + (x2 - x1) * t + 0.27 * (1 - t), 0.075 + 0.075 * t, 0.0045) for t in np.linspace(-0.15, 1, 8)], 0.0065, 6)]
part("wipers", "trim_black", wiper_, detail=0.5)

# --- Nose: grille, lamps with something inside, bumper
part("grille_box", "plastic_black", bend([prism(offset(grille, 0.001), "y", -2.333, -2.311)]), detail=0.4)
part("grille_rim", "trim_black", bend([ring(offset(grille, 0.010), 0.028, "y", -2.412, -2.375)]))
inside = prism(offset(grille, -0.010), "y", -2.7, -2.2)
part("grille", "plastic_gloss", bend([common(bevel(box(1.0, 0.032, 0.030, (0, -2.386, z)), (lambda p, d: True, 0.008), segs=2), inside) for z in (0.925, 0.985)]))
part("grille_mesh", "plastic_black", bend([common(b, inside) for b in [box(0.006, 0.020, 0.25, (0.060 * i, -2.366, 0.95)) for i in range(-7, 8)] + [box(1.0, 0.008, 0.006, (0, -2.358, 0.890 + 0.030 * i)) for i in range(5)]]), detail=0.5)
lens = common(copy(solid), copy(socket))
lamps = ((0.630, 0.956, 0.066), (0.505, 0.962, 0.040))
hollow = cut(common(prism(offset(lamp_front, -0.007), "y", -2.8, -1.8), prism(offset(lamp_side, -0.007), "x", 0, 1.0)), box(1.74, 1, 1, (0, -1.80, 0.9)))
part("lamp_box", "plastic_gloss", bend(both(cut(lens, hollow))), detail=1.8)
part("lamp_back", "metal_aluminium", bend(both(cut(common(prism(offset(lamp_front, -0.007), "y", -2.325, -2.296), box(0.40, 1, 1, (0.62, -2.3, 0.9))), [cyl(q * 1.02, 0.2, "y", (x, -2.35, z), 26) for x, z, q in lamps]))), detail=0.5)
part("lamp_cover", "glass_lens", bend(both(common(cut(copy(lens), move(copy(lens), -0.0035, 0.0035, 0)), prism(offset(lamp_front, -0.003), "y", -2.8, -1.8), prism(offset(lamp_side, -0.003), "x", 0, 1.0)))))
part("reflectors", "chrome_mirror", bend([turned(dish(q, 0.070), 20, "y", (k * x, -2.366, z)) for x, z, q in lamps for k in SIDES], fine=False))
part("bulbs", "lamp_head", bend([ball(q * 0.42, (k * x, -2.340, z), 10, (1, 0.9, 1)) for x, z, q in lamps for k in SIDES], fine=False))
part("turn_f", "lamp_amber", bend(both(bevel(box(0.050, 0.120, 0.075, (0.835, -2.235, 0.985)), (lambda p, d: True, 0.012), segs=2))))

part("bumper_low", "trim_black", bend(lower))
# Slanted bands that go round the corner: cut along the diagonal, so that they are as wide on the front as on the side.
bands = []
for k in SIDES:
    out, along_ = Vector((k * 0.62, -0.785, 0)), Vector((k * 0.785, 0.62, 0))
    at_ = Vector((k * 0.745, -2.31, 0))
    for i in range(4):
        s = -0.275 + 0.150 * i
        outline_ = [(s, 0.80), (s + 0.080, 0.80), (s - 0.035, 0.40), (s - 0.115, 0.40)]
        bands.append(outwards(loft([[at_ + along_ * u + out * d + Vector((0, 0, z)) for u, z in outline_] for d in (-0.05, 0.6)])))
part("slashes", "carpaint_black", bend(cut(common(cab_of(0.0028), merged(bands)), solid, both(cyl(0.080, 0.5, "y", (FOG[0], -2.50, FOG[1]), 26)), prism(offset(intake, 0.006), "y", -2.8, -2.0), [prism(arch(w, 0.017), "x", -1.2, 1.2) for w in (WF, WR)], prism([(y, z - 0.004) for y, z in line] + [(-1.8, 1.3), (-2.8, 1.3)], "x", -1.2, 1.2), box(3, 3, 1, (0, -2.4, -0.050)))))
part("intake", "plastic_gloss", bend([common(box(1.2, 0.015, 0.012, (0, -2.440, 0.580 + 0.030 * i)), prism(offset(intake, 0.004), "y", -2.8, -2.0)) for i in range(5)] + [prism(offset(intake, 0.004), "y", -2.412, -2.400)]), detail=0.5)
part("fogs", "lamp_white", bend(both(cyl(0.056, 0.014, "y", (FOG[0], -2.440, FOG[1]), 24, 0.005)), fine=False))
part("fog_rims", "plastic_gloss", bend(both(turned([(-0.030, 0.057), (-0.030, 0.066), (0.025, 0.0755), (0.032, 0.0755), (0.032, 0.040), (0.0, 0.040), (0.0, 0.057)], 24, "y", (FOG[0], -2.440, FOG[1]))), fine=False))
part("skid", "metal_aluminium", bend(prism(fillet([(-2.05, 0.386), (-2.335, 0.386, 0.03), (-2.446, 0.456), (-2.452, 0.448), (-2.338, 0.378, 0.03), (-2.05, 0.378)]), "x", -0.36, 0.36)))
part("plate_f", "plastic_plate", move(rot(box(0.40, 0.008, 0.125, r=0.003), -14), 0, -2.452, 0.775))
part("hooks", "metal_black", [tube([(k * 0.46 - 0.03, -2.25, 0.41), (k * 0.46 - 0.03, -2.43, 0.40), (k * 0.46 + 0.03, -2.43, 0.40), (k * 0.46 + 0.03, -2.25, 0.41)], 0.009, 7, 0.03) for k in SIDES], detail=0.5)

# --- Bull bar, and the winch it shelters
D = 0.165  # how much closer to the nose than they were drawn
part("bull", "carpaint_black", tube([(0.285, -2.62 + D, 0.452), (0.285, -2.835 + D, 0.462), (0.285, -2.865 + D, 0.60), (0.262, -2.845 + D, 0.905), (-0.262, -2.845 + D, 0.905), (-0.285, -2.865 + D, 0.60), (-0.285, -2.835 + D, 0.462), (-0.285, -2.62 + D, 0.452)], 0.031, 14, 0.13), box(0.62, 0.235, 0.014, (0, -2.775 + D, 0.424), 0.004), [box(0.05, 0.50, 0.070, (0.285 * k, -2.44 + D, 0.440)) for k in SIDES], [box(0.012, 0.20, 0.09, (0.240 * k, -2.775 + D, 0.470)) for k in SIDES])
part("winch", "metal_black", [cyl(0.074, 0.100, "x", (0.180 * k, -2.765 + D, 0.512), 22, 0.012) for k in SIDES], [box(0.100, 0.13, 0.06, (0.180 * k, -2.765 + D, 0.456)) for k in SIDES], [box(0.28, 0.022, 0.024, (0, -2.765 + D + 0.055 * j, 0.572)) for j in SIDES], bevel(box(0.17, 0.10, 0.07, (0.14, -2.765 + D, 0.612)), (lambda p, d: True, 0.012), segs=2), [cyl(0.008, 0.012, "x", (0.233 * k, -2.765 + D + 0.050 * cos(a), 0.512 + 0.050 * sin(a)), 6) for k in SIDES for a in range(0, 360, 60)])
part("cable", "metal_zinc", outwards(turned([(-0.133 + 0.266 * i / 16, 0.050 + (0.006 if i % 2 else 0)) for i in range(17)] + [(0.133, 0.03), (-0.133, 0.03)], 14, "x", (0, -2.765 + D, 0.512))), tube([(-0.03, -2.812 + D, 0.492), (-0.03, -2.930 + D, 0.480)], 0.0055, 7), detail=0.8)
part("fairlead", "metal_black", frame(rect(0.24, 0.115, (0, 0.480), 0.01), rect(0.17, 0.055, (0, 0.480), 0.005), "y", -2.908 + D, -2.894 + D), [cyl(0.013, 0.17, "x", (0, -2.915 + D, 0.480 + 0.030 * k), 10) for k in SIDES], [box(0.03, 0.03, 0.05, (0.10 * k, -2.885 + D, 0.448)) for k in SIDES])
part("hook", "metal_worn", tube([(-0.03, -2.925 + D, 0.480), (-0.03, -2.945 + D, 0.470), (-0.03, -2.950 + D, 0.425), (-0.005, -2.950 + D, 0.400), (0.020, -2.950 + D, 0.420), (0.014, -2.950 + D, 0.445)], 0.0085, 8, 0.02))
part("strap", "fabric_orange", box(0.024, 0.004, 0.12, (-0.03, -2.961 + D, 0.385)))

# --- Load bed: a box of its own, a finger behind the cab, rising at the back
tail = fillet([(0.972, 0.50), (1.95, 0.50), (2.535, 0.635, 0.04), (2.535, 1.247), (0.972, 1.247)])
bed = bevel(prism(tail, "x", -W, W), (lambda p, d: abs(p.x) > 0.9 and p.y > 2.5 and abs(d.z) > 0.9, 0.055), (lambda p, d: p.z > 1.2, 0.028), segs=4)
tailgate = fillet([(-0.765, 0.690, 0.03), (0.765, 0.690, 0.03), (0.765, 1.40), (-0.765, 1.40)])
lamp_r = box(0.155, 0.125, 0.335, (0.868, 2.492, 0.985), 0.012)
tub = cut(copy(bed), box(1.60, 1.46, 0.36, (0, 1.76, 0.565)), bevel(box(1.50, 1.42, 0.9, (0, 1.745, 1.222)), (lambda p, d: abs(d.z) > 0.9 or p.z < 0.9, 0.03), segs=3), *arches, ring(tailgate, 0.007, "y", 2.52, 2.60), box(1.518, 0.06, 0.007, (0, 2.54, 0.6935)), both(copy(lamp_r)),
          ring(fillet([(1.03, 1.00, 0.03), (1.17, 1.00, 0.03), (1.17, 1.13, 0.03), (1.03, 1.13, 0.03)]), 0.005, "x", -0.905, -1.0), box(0.30, 0.03, 0.085, (0, 2.540, 1.115), 0.01),
          prism(fillet([(-0.60, 0.785, 0.03), (0.60, 0.785, 0.03), (0.60, 0.985, 0.03), (-0.60, 0.985, 0.03)]), "y", 2.529, 2.60))
part("bed", "carpaint_yellow", bend(tub), detail=1.7)
FLOOR = 0.772
part("bed_floor", "plastic_black", [cut(box(1.47, 1.40, 0.012, (0, 1.745, FLOOR + 0.006)), copy(arches[1]), copy(arches[3]))] + [box(0.075, 1.38, 0.014, (-0.49 + 0.196 * i, 1.745, FLOOR + 0.018), 0.005) for i in range(6)] + both(cut(prism(fillet([(1.05, FLOOR + 0.004), (1.95, FLOOR + 0.004), (1.95, 0.88, 0.06), (1.80, 0.965, 0.06), (1.17, 0.965, 0.06), (1.05, 0.88, 0.06)]), "x", 0.605, 0.735), copy(arches[3]))), detail=0.6)
part("bed_rail", "trim_black", bend([box(0.095, 1.50, 0.016, (0.832 * k, 1.745, 1.250), 0.006) for k in SIDES] + [box(1.52, 0.070, 0.016, (0, 2.492, 1.250), 0.006), box(1.52, 0.045, 0.016, (0, 1.003, 1.250), 0.006)]))
part("gate_latch", "trim_black", bend([box(0.285, 0.012, 0.075, (0, 2.531, 1.115), 0.006), box(0.16, 0.022, 0.028, (0, 2.531, 1.125), 0.008)]))
for name, look, low, high in (("tails", "lamp_tail", 0.822, 0.922), ("reverse", "lamp_white", 0.925, 0.977), ("turn_r", "lamp_amber", 0.980, 1.032), ("stops", "lamp_stop", 1.035, 1.148)):
    part(name, look, bend(both(common(box(0.149, 0.119, 0.329, (0.868, 2.492, 0.985), 0.012), box(0.3, 0.3, high - low, (0.9, 2.48, (low + high) / 2))))))
step = cut(prism(fillet([(-0.875, 2.44), (0.875, 2.44), (0.875, 2.59, 0.06), (0.70, 2.665, 0.10), (-0.70, 2.665, 0.10), (-0.875, 2.59, 0.06)]), "z", 0.505, 0.640), box(0.46, 0.06, 0.20, (0, 2.680, 0.56)), box(0.80, 0.12, 0.02, (0, 2.590, 0.640)))
part("bumper_r", "trim_black", bend(bevel(step, (lambda p, d: p.y > 2.45 and abs(d.z) < 0.5, 0.014), segs=2)))
part("tread_r", "metal_aluminium", [box(0.78, 0.10, 0.006, (0, 2.590, 0.6335))] + [box(0.72, 0.006, 0.004, (0, 2.555 + 0.0175 * i, 0.6380)) for i in range(5)])
part("plate_r", "plastic_plate", box(0.40, 0.008, 0.125, (0, 2.654, 0.565), 0.003))
part("hitch", "metal_zinc", [box(0.06, 0.42, 0.05, (0, 2.57, 0.440), 0.006), cyl(0.014, 0.06, "z", (0, 2.74, 0.475), 12), ball(0.027, (0, 2.74, 0.520), 14)])
part("chevron", "stripe_yellow_black", bend(prism(fillet([(-0.59, 0.795, 0.02), (0.59, 0.795, 0.02), (0.59, 0.975, 0.02), (-0.59, 0.975, 0.02)]), "y", 2.527, 2.531)))

# --- Sides: arches, steps, handles, mirrors, livery
part("lips", "carpaint_yellow", bend([bevel(band(w, 0.016, -0.004, 0.474 if w == WF else 0.504, 0.885 * k, 0.9245 * k), (lambda p, d: abs(p.x) > 0.92 and abs(d.x) < 0.5, 0.004), segs=2, above=40) for w in (WF, WR) for k in SIDES], fine=False))
part("liners", "plastic_black", [band(w, -0.001, -0.010, 0.43, 0.641 * k, 0.914 * k) for w in (WF, WR) for k in SIDES] + [common(box(0.010, 0.93, 0.44, (0.646 * k, w, 0.65)), prism(arch(w, -0.011), "x", -1, 1)) for w in (WF, WR) for k in SIDES], detail=0.4)
part("steps", "trim_black", bend([bevel(box(0.16, 1.80, 0.050, (0.880 * k, -0.065, 0.385)), (lambda p, d: True, 0.020), segs=3) for k in SIDES]))
part("step_pads", "metal_aluminium", bend([box(0.095, 0.46, 0.006, (0.890 * k, y, 0.4125)) for k in SIDES for y in (-0.55, 0.38)]))
part("step_arms", "metal_black", [box(0.42, 0.05, 0.035, (0.62 * k, y, 0.385)) for k in SIDES for y in (-0.7, 0.0, 0.62)], detail=0.4)
part("handles", "plastic_gloss", bend([bevel(box(0.018, 0.205, 0.032, (k * 0.930, y + 0.01, z)), (lambda p, d: True, 0.008), segs=3) for y, z in handles for k in SIDES] + [box(0.03, 0.022, 0.022, (k * 0.915, y + 0.01 + 0.087 * j, z)) for y, z in handles for k in SIDES for j in SIDES], fine=False))
heads, glasses, repeaters, arms = [], [], [], []
for k in SIDES:
    x, y, z = bend.point(k * W, -0.985, 1.275)
    head = loft([[(k * (0.130 + 0.110 * u * f), d, 0.085 + 0.082 * v * f) for u, v in rect(2, 2, r=0.55, segs=5)] for d, f in ((-0.085, 0.30), (-0.076, 0.55), (-0.050, 0.80), (0.0, 0.96), (0.045, 1.0), (0.058, 0.97))])
    heads.append(move(cut(outwards(head), box(0.186, 0.03, 0.132, (k * 0.130, 0.062, 0.085), 0.012)), x, y, z))
    glasses.append(move(box(0.182, 0.004, 0.128, (k * 0.130, 0.052, 0.085)), x, y, z))
    repeaters.append(move(box(0.10, 0.012, 0.012, (k * 0.138, -0.083, 0.082), 0.004), x, y, z))
    arms += [move(tube([(-k * 0.02, 0.0, 0.010), (k * 0.045, 0.0, 0.020), (k * 0.085, 0.0, 0.050)], 0.026, 12, flat=0.7), x, y, z), bend(prism(fillet([(-1.045, 1.232, 0.01), (-0.900, 1.236, 0.02), (-0.900, 1.33, 0.03), (-1.030, 1.29, 0.01)]), "x", k * 0.916, k * 0.922))]
part("mirrors", "trim_black", heads, arms)
part("glass_m", "chrome_mirror", glasses)
part("repeaters", "lamp_amber", repeaters)
clear = [ring(offset(fillet(d), 0.006), 0.0070, "x", k * 0.8, k * 1.0) for d in (front_door, rear_door) for k in SIDES] + [ball(1, (k * 0.925, y + 0.008, z), 24, (0.09, 0.122, 0.050)) for y, z in handles for k in SIDES]
# Checks as large as a hand is long, four high up to the windows; the two signs lie on them.
SIGN, NUMBER = (-0.640, 0.870, 0.50, 0.40), (0.360, 0.985, 0.50, 0.165)
LOW, TALL, LONG = 0.500, 0.190, 0.2045
under = prism([(-1.30, 0.3), (1.0, 0.3), (1.0, 1.2632), (-1.30, 1.2152)], "x", -1, 1)
checks = [box(0.0100, LONG - 0.0006, TALL - 0.0006, (k * 0.9187, -1.150 + LONG * (i + 0.5), LOW + TALL * (j + 0.5))) for k in SIDES for i in range(10) for j in range(5) if (i + j) % 2]
doors_ = [prism(offset(fillet(d), -0.0010), "x", k * 0.90, k * 0.97) for d in (front_door, rear_door) for k in SIDES]
checks = common(cut(merged(checks), clear, [box(0.1, w - 0.004, h - 0.004, (k * 0.92, y, z)) for k in SIDES for y, z, w, h in (SIGN, NUMBER)], [prism(offset(fillet(g), 0.0003), "x", k * 0.8, k * 1.0) for g in (front_glass, rear_glass) for k in SIDES]), merged(doors_), under)
part("checks", "carpaint_black", bend(checks), detail=1.3)
part("signs", "plastic_plate", bend([prism(rect(w, h, (y, z), 0.012), "x", k * 0.920, k * 0.9235) for k in SIDES for y, z, w, h in (SIGN, NUMBER)]), detail=1.2)
part("sign_rims", "plastic_gloss", bend([ring(rect(w - 0.012, h - 0.012, (y, z), 0.008), 0.005, "x", k * 0.9230, k * 0.9243) for k in SIDES for y, z, w, h in (SIGN, NUMBER)]), detail=0.5)
words = []
for k in SIDES:
    for text, tall, y, z in (("AIRPORT", 0.066, SIGN[0], 0.810), ("OPERATIONS", 0.044, SIGN[0], 0.725), ("OP 07", 0.108, NUMBER[0], NUMBER[1])):
        words.append(move(rot(letters(text, tall, 0.002), z=90 * k), k * 0.9245, y, z))
part("words", "plastic_gloss", bend(words, fine=False), detail=0.6)
# The mark of a closed runway, which is what this pickup looks after.
X_ = (SIGN[0], 0.955)
part("mark", "carpaint_orange", bend([common(move(rot(box(0.0020, 0.24, 0.036), 45), k * 0.9245, *X_), box(1, 0.140, 0.140, (k * 0.92, *X_))) for k in SIDES] + [cut(common(move(rot(box(0.0020, 0.24, 0.036), -45), k * 0.9245, *X_), box(1, 0.140, 0.140, (k * 0.92, *X_))), move(rot(box(0.1, 0.5, 0.0365), 45), k * 0.9245, *X_)) for k in SIDES], fine=False))

# --- Inside
part("trim", "plastic_dash", bend([prism([(-1.04, 0.62), (0.87, 0.62), (0.875, 1.18), (0.87, 1.232), (-1.06, 1.205)], "x", k * 0.822, k * 0.849) for k in SIDES] + [box(1.68, 1.90, 0.02, (0, -0.08, 0.612)), box(1.68, 0.02, 0.60, (0, 0.882, 0.92)), box(1.46, 0.62, 0.008, (0, 0.18, 1.738))], fine=False), detail=0.4)


def bench(x, y, wide):
    pad = bevel(box(wide, 0.50, 0.15, (0, 0, 0)), (lambda p, d: p.z > 0, 0.055), (lambda p, d: True, 0.02), segs=2)
    back = bevel(box(wide - 0.02, 0.13, 0.62, (0, 0, 0.29)), (lambda p, d: True, 0.05), segs=2)
    return [move(rot(pad, 4), x, y - 0.02, 0.905), move(rot(back, -14), x, y + 0.23, 0.89)]


def head_rest(x, y):
    return [move(rot(bevel(box(0.25, 0.085, 0.14), (lambda p, d: True, 0.035), segs=2), -10), x, y + 0.405, 1.55)]


part("seats", "fabric_seat", bench(0.36, -0.30, 0.50), bench(-0.36, -0.30, 0.50), [m for x in (0.40, -0.40) for m in bench(x, 0.31, 0.72)], head_rest(0.36, -0.30), head_rest(-0.36, -0.30), detail=0.6)
part("rest_pins", "metal_zinc", [cyl(0.007, 0.13, "z", (0.36 * k + 0.06 * j, 0.098, 1.485), 6) for k in SIDES for j in SIDES], detail=0.4)
part("seat_base", "metal_black", [box(0.36, 0.40, 0.22, (0.36 * k, -0.32, 0.73)) for k in SIDES] + [box(1.40, 0.36, 0.22, (0, 0.29, 0.73))], detail=0.3)
dash = prism(fillet([(-1.085, 0.86), (-0.78, 0.86), (-0.72, 1.03, 0.05), (-0.78, 1.20, 0.05), (-0.88, 1.235, 0.05), (-1.075, 1.215)]), "x", -0.82, 0.82)
part("dash", "plastic_dash", bend(union(dash, box(0.42, 0.20, 0.09, (0.36, -0.83, 1.235), 0.035, 3), box(0.26, 0.60, 0.42, (0, -0.58, 0.83), 0.04, 2)), fine=False), detail=0.6)
part("screens", "plastic_gloss", [box(0.24, 0.016, 0.14, (0, -0.760, 1.145), 0.006), box(0.34, 0.012, 0.055, (0.36, -0.755, 1.235), 0.004)])
wheel = [torus(0.185, 0.0155, segs=24, sides=8), cyl(0.055, 0.045, "z", (0, 0, -0.005), 18, 0.012), box(0.34, 0.036, 0.016, (0, 0, 0), 0.006), box(0.036, 0.18, 0.016, (0, -0.09, 0), 0.006)]
part("wheel", "plastic_black", [move(rot(m, 64), 0.36, -0.575, 1.165) for m in wheel], tube([(0.36, -0.79, 1.065), (0.36, -0.585, 1.160)], 0.024), detail=0.5)
part("mirror_in", "plastic_black", [box(0.24, 0.03, 0.065, (0, -0.505, 1.590), 0.012), cyl(0.008, 0.11, "z", (0, -0.500, 1.645), 8)], detail=0.3)

# --- Underneath
rails = [box(0.07, 4.62, 0.12, (0.42 * k, 0.08, 0.445)) for k in SIDES] + [box(0.80, 0.07, 0.08, (0, y, 0.445)) for y in (-2.05, -1.0, 0.1, 1.0, 2.35)]
part("frame", "metal_black", rails, [cyl(0.042, 1.51, "x", (0, WR, R), 14), ball(0.135, (0.08, WR, R), 16, (1, 1.0, 1)), cyl(0.035, 1.51, "x", (0, WF, R), 12), box(0.46, 0.55, 0.20, (0, WF + 0.02, 0.41), 0.04), tube([(0, -0.75, 0.43), (0.05, WR - 0.10, 0.39)], 0.035)], [tube([(0.42 * k, WF + 0.16 * j, 0.40), (0.72 * k, WF + 0.03 * j, 0.31)], 0.022, 8) for k in SIDES for j in SIDES], [box(0.065, 1.20, 0.018, (0.55 * k, WR, 0.325 + 0.018 * i)) for k in SIDES for i in range(3)], [box(0.10, 0.06, 0.12, (0.50 * k, WR + 0.58 * j, 0.40)) for k in SIDES for j in SIDES], detail=0.4)
part("exhaust", "metal_rusty", [tube([(-0.24, -0.9, 0.36), (-0.26, 0.2, 0.34)], 0.027), cyl(0.085, 0.60, "y", (-0.26, 0.45, 0.35), 18, 0.02), tube([(-0.26, 0.72, 0.35), (-0.27, 1.05, 0.36), (-0.30, 1.28, 0.57), (-0.30, 1.69, 0.57), (-0.60, 1.99, 0.44), (-0.63, 2.52, 0.42)], 0.026, 10, 0.14)], detail=0.4)
part("flaps", "rubber_seal", [box(0.23, 0.010, 0.27, (0.78 * k, w + 0.4565, 0.345)) for k in SIDES for w in (WF, WR)], detail=0.6)

# --- Bed: sports bar against the cab, toolbox, cones
first = [(0.805, 1.035, 1.262), (0.775, 1.010, 1.450), (0.705, 0.945, 1.690), (0.640, 0.905, 1.800), (0.500, 0.890, 1.843)]
hoop = curve(first, 5)
second = curve([(0.805, 1.520, 1.262), (0.768, 1.270, 1.510), (0.715, 1.080, 1.660), (0.690, 0.955, 1.715)], 5)
links = [((0.785, 1.020, 1.400), (0.786, 1.385, 1.400)), ((0.752, 0.990, 1.540), (0.757, 1.225, 1.550))]
part("sport_bar", "carpaint_black", tube([*hoop, *[(-x, y, z) for x, y, z in hoop[::-1]]], 0.038, 11), [tube([(x * k, y, z) for x, y, z in second], 0.036, 11) for k in SIDES], [tube([(x * k, y, z) for x, y, z in line], 0.026, 9) for line in links for k in SIDES], [bevel(box(0.090, 0.62, 0.018, (0.808 * k, 1.290, 1.268)), (lambda p, d: True, 0.005), segs=1) for k in SIDES], detail=1.0)
part("bar_bolts", "metal_zinc", [cyl(0.009, 0.012, "z", (0.808 * k + 0.030 * i, 1.290 + 0.120 * j, 1.281), 6) for k in SIDES for i in SIDES for j in SIDES], detail=0.4)
part("toolbox", "metal_aluminium", [bevel(box(1.17, 0.40, 0.392, (0, 1.32, 0.996)), (lambda p, d: True, 0.012), segs=2), bevel(box(1.21, 0.44, 0.045, (0, 1.32, 1.214)), (lambda p, d: True, 0.012), segs=2)])
part("latch", "metal_black", [box(0.06, 0.014, 0.09, (0.42 * k, 1.527, 1.160), 0.004) for k in SIDES])
where = [(-0.42, 2.12), (-0.04, 2.12), (0.34, 2.12)]
C = FLOOR + 0.025
part("cones", "plastic_orange", [turned([(C + 0.010, 0), (C + 0.010, 0.135), (C + 0.030, 0.128), (C + 0.565, 0.030), (C + 0.575, 0.024), (C + 0.575, 0)], 18, "z", (x, y, 0)) for x, y in where])
part("cone_feet", "rubber_seal", [bevel(box(0.34, 0.34, 0.032, (x, y, C + 0.0165)), (lambda p, d: abs(d.z) > 0.9, 0.05), (lambda p, d: True, 0.006), segs=1) for x, y in where], detail=0.6)
slim = lambda a, d: (C + a, 0.128 - 0.1832 * (a - 0.030) + d)  # noqa: E731
part("cone_tape", "reflect_white", [turned([slim(a, -0.004), slim(a, 0.0025), slim(b, 0.0025), slim(b, -0.004)], 14, "z", (x, y, 0)) for x, y in where for a, b in ((0.185, 0.285), (0.355, 0.445))], detail=0.6)

# --- Roof: three beacons on a tray close to it, a siren, an aerial
Y = -0.160
roof_z = lambda x: bend.point(x, Y, float(np.interp(Y, [p[0] for p in roof], [p[1] for p in roof])))[2]  # noqa: E731
top = roof_z(0) + 0.052
wing = [[(x, Y + v * (0.158 - 0.050 * (abs(x) / 0.66) ** 2.2), top + h) for v, h in ((-1, 0.004), (-0.86, 0.013), (0.86, 0.013), (1, 0.006), (0.86, -0.009), (-0.86, -0.009))] for x in np.linspace(-0.66, 0.66, 13)]
legs = []
for k in SIDES:
    for j in SIDES:
        x, z = 0.600, roof_z(0.600 / 0.78)
        legs += [bevel(box(0.045, 0.050, top - z + 0.004, (x * k, Y + 0.085 * j, (top + z) / 2 - 0.004)), (lambda p, d: True, 0.006), segs=1), bevel(box(0.085, 0.070, 0.016, (x * k, Y + 0.085 * j, z + 0.002)), (lambda p, d: True, 0.005), segs=1)]
part("tray", "trim_black", outwards(loft(wing)), legs)
lights = [beacon((x, Y, top + 0.010), 0.95) for x in (-0.460, 0.250, 0.460)]
part("beacon_feet", "trim_black", [foot for foot, _ in lights])
part("beacon", "lamp_beacon", [lit for _, lit in lights])
part("siren", "plastic_white", bevel(box(0.34, 0.165, 0.052, (-0.100, Y + 0.005, top + 0.036)), (lambda p, d: True, 0.014), segs=2))
part("siren_mouth", "plastic_black", [box(0.27, 0.005, 0.005, (-0.100, Y - 0.077, top + 0.025 + 0.0110 * i)) for i in range(3)], detail=0.5)
x, y, z = bend.point(-0.52, 0.56, 1.787)
part("aerial", "plastic_black", [turned([(-0.010, 0), (-0.010, 0.026), (0.012, 0.020), (0.030, 0.008), (0.030, 0)], 14, "z", (x, y, z)), tube([(x, y, z + 0.02), (x, y + 0.05, z + 0.22), (x, y + 0.14, z + 0.48)], 0.004, 5)], detail=0.4)

# --- Wheels: all-terrain tyres on six-spoke alloy rims, with the brake disc behind
half = [(0.0, 0.3765), (0.078, 0.3735), (0.100, 0.366), (0.116, 0.350), (0.125, 0.325), (0.1275, 0.298), (0.1250, 0.290), (0.1245, 0.262), (0.112, 0.236), (0.100, 0.221)]
tyre = turned([(-x, r) for x, r in half[:0:-1]] + half, 30)
blocks = []
for i in range(16):
    for k in SIDES:
        a = 360 * (i + (0.5 if k > 0 else 0)) / 16
        skew = 0.010 * k
        inner = loft([[(k * 0.033 + u * 0.036 * s, v * 0.048 * s + u * skew, r) for u, v in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for r, s in ((0.370, 1.0), (0.3845, 0.95))])
        shoulder = loft([[(k * (x0 if u < 0 else x1), v * 0.046 * s, r0 if u < 0 else r1) for u, v in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for x0, x1, r0, r1, s in ((0.080, 0.112, 0.366, 0.335, 1.0), (0.081, 0.122, 0.3825, 0.345, 0.94))])
        blocks += [rot(m, x=a + d) for m, d in ((inner, 0), (shoulder, 6))]
blocks = [outwards(m) for m in blocks]
face = turned([(0.030, 0), (0.046, 0.0), (0.050, 0.030), (0.046, 0.058), (0.048, 0.085), (0.066, 0.150), (0.088, 0.200), (0.092, 0.2125), (0.060, 0.2125), (0.030, 0.150), (0.022, 0.085), (0.022, 0)], 24)
holes = [prism(fillet([(r * cos(a + d), r * sin(a + d)) for r, d in ((0.090, -10), (0.195, -19.5), (0.202, 0), (0.195, 19.5), (0.090, 10))], 0.012, 1), "x", -0.05, 0.2) for a in range(0, 360, 60)]
nuts = [cyl(0.017, 0.05, "x", (0.062, 0.0635 * cos(a), 0.0635 * sin(a)), 7) for a in range(30, 390, 60)]
face = cut(face, holes, nuts)
barrel = turned([(-0.105, 0.2235), (0.099, 0.2235), (0.107, 0.233), (0.107, 0.2125), (0.02, 0.196), (-0.105, 0.210)], 24)
spots = [Matrix.Translation((k * 0.785, w, R)) @ Matrix.Rotation(0 if k > 0 else math.pi, 4, "Z") @ Matrix.Diagonal((1, 0.967, 0.967, 1)) for k in SIDES for w in (WF, WR)]
part("tyre", "tyre_road", tyre, at=spots, sharp=40)
part("tread", "tyre_road", blocks, at=spots, detail=0.6)
part("rim", "metal_rim", face, barrel, at=spots)
part("cap", "plastic_gloss", cyl(0.031, 0.012, "x", (0.053, 0, 0), 14, 0.004), at=spots)
part("nut", "chrome_rod", [cyl(0.0105, 0.034, "x", (0.050, 0.0635 * cos(a), 0.0635 * sin(a)), 6) for a in range(30, 390, 60)], at=spots)
part("disc", "metal_disc", cyl(0.158, 0.022, "x", (-0.030, 0, 0), 26), cyl(0.080, 0.075, "x", (-0.012, 0, 0), 18), at=spots, detail=0.5)
part("caliper", "metal_black", prism(fillet(circle(0.178, segs=10, start=60, end=120) + circle(0.115, segs=10, start=60, end=120)[::-1]), "x", -0.065, 0.004), at=spots, detail=0.5)
save()
