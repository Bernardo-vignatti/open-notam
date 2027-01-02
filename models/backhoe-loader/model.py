# texture: 4096
# Backhoe loader of the 8 t class at work: loader bucket flat on the ground, stabilisers down, the hoe digging behind. Metres, Z up, the loader leads to -Y and the hoe is behind, to +Y.
# joined: beacon* *, strobe* *, led_* *, bar_a* *, bar_b* *, roof cab, fenders cab, frame engine, axles engine, axles axles, hub_f rim_f, stack hood, steps steps, wheel wheel, pins arms, pins arm_ears, pins levers_, pins links, pins rams_f, pins tower, pins lift_ears, lift_ears tower_base, bucket bucket, bucket_ears bucket, leg_feet leg_feet, leg_feet leg_tubes, carriage carriage, king_pin king_pin, king_pin carriage, king_pin king, dipper dipper, hoe_pins boom, hoe_pins dipper, hoe_pins rams, hoe_pins lever, hoe_pins king, hoe_pins bucket_link, hoe_pins hoe_bucket, teeth hoe_bucket, hoses hose_clips, hoses hoses, hoses hub, hoe_pins ram_eyes, hoe_pins hub, rods rams, soil clods, soil hoe_bucket, clods hoe_bucket, clods teeth, soil teeth, swing_rods swing_rams, swing_rods swing_lugs, clods clods, crumbs bucket, crumbs crumbs, wheel *, gauges* *, dials* *, needles* *, pedals *, gear* *, radio* *, door_rest *, seat* seat*, belts *, buckles *
from cab import *
from moves import Load, Ram, about, carried, far as span, meet, moving, on as led, side_of, slope as slant, smoothly

FA, RA = -1.50, 0.58                             # axles
RF, RR, TF, TR = 0.455, 0.690, 0.88, 0.928       # how high they are, half the tracks
P0, P1, P2 = (-0.74, 1.36), (-2.78, 0.19), (-2.79, 0.60)   # foot of the loader arms, the two pins of the bucket
KNEE, TOP, TILT = (-2.16, 0.885), (-2.25, 1.36), (-1.05, 1.56)  # the lever on the arm: its pivot and its top; foot of the tilt ram
LIFT, HOLD = (-0.78, 0.82), (-1.80, 1.03)        # foot and eye of the lift rams
ARM = 0.64                                       # the arms, from the middle
H0, LB, UP = (2.06, 0.70), 2.70, 60              # foot of the boom, its length and angle
LD, DOWN = 1.75, -72                             # dipper
BACK = 1.46                                      # the frame that carries the hoe


def along(p, turn_):
    return Matrix.Translation((0, *p)) @ Matrix.Rotation(rad(turn_), 4, "X")


def point(matrix, s, h):
    return tuple(matrix @ Vector((0, s, h)))[1:]


def on(matrix, *many):
    for m in each(many):
        m.transform(matrix)
    return list(each(many))


BOOM = along(H0, UP)
H1 = point(BOOM, LB, 0)
DIP = along(H1, DOWN)
H2 = point(DIP, LD, 0)
SCOOP = along(H2, -62)                           # the hoe's bucket, curled
LINK, EAR = (H2[0] + 0.345, H2[1] + 0.09), point(SCOOP, 0.26, 0.037)
ROCK = point(DIP, LD - 0.26, 0)                  # the lever of that bucket turns here
RAMS = dict(lift=((1.796, 1.083), point(BOOM, 1.15, 0.435)), crowd=(point(BOOM, 1.45, 0.45), point(DIP, -0.45, 0)), curl=(point(DIP, 0.28, 0.28), LINK))
arm_line = [P0, (-1.25, 1.37), (-1.80, 1.17), (-2.28, 0.78), (-2.62, 0.36), P1]
arm_width = [0.18, 0.22, 0.27, 0.25, 0.19, 0.14]
scoop = curve([(-3.82, 0.050), (-3.40, 0.038), (-3.10, 0.038), (-2.95, 0.14), (-2.905, 0.42), (-2.93, 0.72), (-3.03, 0.95), (-3.20, 1.03)], 4)
bow = lambda s: 0.20 * sin(180 * s / LB)  # noqa: E731
boom_s = np.linspace(0, 2.45, 13)
boom_line = [(s, bow(s)) for s in boom_s]
boom_width = [float(table(s, (0, 0.20), (0.35, 0.29), (1.2, 0.34), (2.2, 0.24), (2.7, 0.20))) for s in boom_s]
dipper = [(-0.24, 0.05), (-0.16, 0.13), (0.10, 0.185), (0.42, 0.175), (1.66, 0.080), (1.66, -0.080), (0.50, -0.130), (0.02, -0.165), (-0.16, -0.12)]
shell = curve([(y * -0.62, z * 0.62) for y, z in ((0.16, -0.145), (-0.28, -0.155), (-0.64, -0.32), (-0.85, -0.68), (-0.74, -1.06), (-0.36, -1.30), (0.10, -1.36), (0.34, -1.365))], 4)


def cab_how(x, y, z):
    a = np.abs(x) / 0.70
    k = table(z, (1.05, 0.985), (1.55, 1.0), (2.05, 0.985), (2.72, 0.895))
    return x * k, y + 0.09 * a ** 2.6 * smooth(y, 0.10, -0.52) - 0.05 * a ** 2.6 * smooth(y, 0.65, 1.10), z - 0.035 * a ** 2 * smooth(z, 2.45, 2.72)


def hood_how(x, y, z):
    a = np.abs(x) / 0.40
    k = table(z, (1.00, 0.985), (1.30, 1.0), (1.48, 0.97), (1.60, 0.90)) * (1 - 0.05 * smooth(y, -1.5, -2.08))
    return x * k, y + 0.07 * a ** 2.4 * smooth(y, -1.6, -2.08), z - 0.022 * a ** 2 * smooth(z, 1.2, 1.55)


cab_side = [(-0.50, 1.06, 0.05), (-0.565, 1.50, 0.3), (-0.525, 2.15, 0.7), (-0.38, 2.60, 0.14), (-0.15, 2.70, 0.2), (0.80, 2.72, 0.12), (1.02, 2.62, 0.10), (1.12, 1.90, 0.5), (1.08, 1.06, 0.05)]
hood_side = [(-0.58, 1.00, 0.05), (-0.58, 1.585, 0.06), (-1.20, 1.545, 0.5), (-1.88, 1.43, 0.25), (-2.07, 1.28, 0.12), (-2.10, 1.00, 0.05)]

if LOD:
    near = LOD == 2
    if near:
        part("yellow", "paint_yellow", [prism(strip(arm_line, arm_width), "x", ARM * k - 0.045, ARM * k + 0.045) for k in SIDES], Bend(hood_how, x=(-0.2, 0.2))(prism([p[:2] for p in hood_side], "x", -0.40, 0.40)), [prism(circle(0.83, (RA, RR), 6, 8, 165) + circle(0.79, (RA, RR), 6, 8, 165)[::-1], "x", 0.69 * k, 1.168 * k) for k in SIDES], box(1.30, 1.40, 0.10, (0, 0.30, 2.74)),
             [box(0.15, 0.15, 1.05, (1.06 * k, BACK, 0.94)) for k in SIDES])
        part("dark", "paint_dark", Bend(cab_how, x=(-0.4, 0.4))(prism([(-0.50, 1.06), (-0.565, 1.50), (-0.56, 1.66), (1.12, 1.66), (1.08, 1.06)], "x", -0.695, 0.695)), box(0.56, 3.3, 0.45, (0, -0.35, 0.78)), box(2.2, 0.12, 0.60, (0, BACK, 0.82)), box(0.32, 0.50, 0.60, (0, 1.76, 0.78)), [box(0.46, 0.40, 0.50, (0.61 * k, -0.40, 0.75)) for k in SIDES], [box(0.11, 0.11, 0.55, (1.06 * k, BACK, 0.28)) for k in SIDES], [box(0.34, 0.30, 0.04, (1.06 * k, BACK, 0.02)) for k in SIDES], box(1.5, 0.14, 0.14, (0, FA, RF)))
        part("glass", "glass_dark", Bend(cab_how, x=(-0.4, 0.4))(prism([(-0.56, 1.66), (-0.525, 2.15), (-0.36, 2.69), (1.0, 2.69), (1.12, 1.90), (1.12, 1.66)], "x", -0.69, 0.69)))
        part("buckets", "metal_bucket", prism(scoop[::4] + [(-2.88, 0.9), (-2.86, 0.3), (-3.05, 0.01), (-3.82, 0.02)], "x", -1.17, 1.17), [prism(scoop[::4], "x", 1.15 * k, 1.175 * k) for k in SIDES])
        part("hoe", "paint_yellow", on(BOOM, prism(strip(boom_line[::3] + [(LB, 0)], boom_width[::3] + [0.2]), "x", -0.095, 0.095)), moves="boom")
        part("hoe", "paint_yellow", on(DIP, prism(dipper, "x", -0.085, 0.085)), moves="dipper")
        part("hoe", "metal_bucket", on(SCOOP, prism(shell[::3] + [(-0.20, -0.82)], "x", -0.30, 0.30)), moves="scoop")
        part("soil", "earth_soil", on(SCOOP, prism([(-0.17, -0.80), (-0.10, -0.12), (-0.20, -0.30), (-0.26, -0.58)], "x", -0.28, 0.28)), moves="soil")
        for name, p, q, r in (("lift", *RAMS["lift"], 0.06), ("crowd", *RAMS["crowd"], 0.055), ("curl", *RAMS["curl"], 0.045)):
            part("hoe_rams", "paint_dark", tube([(0, *p), (0, *(Vector(p).lerp(Vector(q), 0.68)))], r, 6), moves=name)
            part("hoe_rods", "metal_aluminium", tube([(0, *(Vector(p).lerp(Vector(q), 0.35))), (0, *q)], r * 0.6, 5), moves=name + "_rod")
        part("rams", "metal_aluminium", [tube([(0.505 * k, *LIFT), (0.505 * k, *HOLD)], 0.045, 5) for k in SIDES], [tube([(ARM * k, *TILT), (ARM * k, *TOP), (ARM * k, *P2)], 0.04, 5) for k in SIDES])
        part("tyres", "rubber_tyre", [cyl(RR, 0.45, "x", (TR * k, RA, RR), 16) for k in SIDES], [cyl(RF, 0.31, "x", (TF * k, FA, RF), 14) for k in SIDES])
        part("rims", "paint_yellow", [cyl(0.33, 0.47, "x", (TR * k, RA, RR), 9) for k in SIDES], [cyl(0.23, 0.33, "x", (TF * k, FA, RF), 8) for k in SIDES])
        part("beacon", "lamp_beacon", cyl(0.06, 0.15, "z", (0.35, 0.75, 2.86), 7))
    else:
        part("body", "paint_yellow", prism([P1, (-0.9, 1.52), (1.1, 1.52), (1.5, 0.6)], "x", -0.67, 0.67))
        part("hoe", "paint_yellow", prism([H0, (H0[0] - 0.25, 1.1), H1], "x", -0.1, 0.1), moves="king")
        part("cab", "glass_dark", box(1.35, 1.55, 1.15, (0, 0.28, 2.17)))
        part("buckets", "metal_bucket", prism([(-3.82, 0.03), (-2.95, 0.05), (-3.1, 1.0)], "x", -1.17, 1.17))
        part("hoe", "metal_bucket", prism([H1, (H2[0] + 0.25, H2[1]), (H2[0] - 0.1, H2[1] - 0.7), (H2[0] - 0.6, H2[1] - 0.3)], "x", -0.2, 0.2), moves="king")
        part("tyres", "rubber_tyre", prism([(-1.92, 0), (1.25, 0), (1.25, 1.3), (-1.92, 0.88)], "x", -1.10, 1.10))
    save()

# --- The hoe digs behind, turns to the right of the machine, opens its bucket there, and comes back.
# At each moment: how far back the hinge of its bucket is, how high its lowest point, how far it is curled, and how far the hoe is turned.
EVERY = 15.0
way = smoothly(EVERY, (0.0, 5.35, -0.08, -36, 0), (1.7, 4.80, -0.40, -12, 0), (3.2, 4.15, -0.24, 14, 0), (4.4, 3.90, 0.35, 56, 2), (5.8, 4.00, 1.1, 64, 18), (7.5, 4.60, 1.5, 58, 50), (8.1, 4.70, 1.5, 50, 52), (9.4, 4.75, 1.5, -46, 52), (10.1, 4.75, 1.5, -48, 51), (12.5, 5.10, 0.8, -40, 8), (13.9, 5.40, 0.30, -36, 0))
RIMS = shell + [(-0.345, -0.858)]
rams = {name: Ram(*ends) for name, ends in RAMS.items()}
KING = (0, 1.80, 0.70)


def dig(t):
    back, high, turn, swing = way(t)
    hinge = (back, high - min(y * sin(-turn) + z * cos(turn) for y, z in RIMS))
    elbow = meet(H0, LB, hinge, LD, side_of(H0, H2, H1))
    boom, dipper_ = carried(H0, H1, H0, elbow), carried(H1, H2, elbow, hinge)
    scoop_ = Matrix.Translation((0, *hinge)) @ Matrix.Rotation(rad(62 - turn), 4, "X") @ Matrix.Translation((0, -H2[0], -H2[1]))
    knee = meet(led(dipper_, ROCK), span(ROCK, LINK), led(scoop_, EAR), span(LINK, EAR), side_of(ROCK, EAR, LINK))
    here = dict(king=Matrix(), boom=boom, dipper=dipper_, scoop=scoop_, lever=carried(ROCK, LINK, led(dipper_, ROCK), knee), link=carried(LINK, EAR, knee, led(scoop_, EAR)))
    for name, p, q in (("lift", RAMS["lift"][0], led(boom, RAMS["lift"][1])), ("crowd", led(boom, RAMS["crowd"][0]), led(dipper_, RAMS["crowd"][1])), ("curl", led(dipper_, RAMS["curl"][0]), knee)):
        here[name], here[name + "_rod"] = rams[name](p, q)
    here = {name: about(KING, "Z", swing) @ m for name, m in here.items()}
    for k, name in ((-1, "right"), (1, "left")):
        foot, eye = Vector((0.415 * k, 1.630, 0.72)), Vector((0.185 * k, 1.870, 0.72))
        to, was = about(KING, "Z", swing) @ eye - foot, eye - foot
        here[name] = about(foot, "Z", math.degrees(math.atan2(to.y, to.x) - math.atan2(was.y, was.x)))
        here[name + "_rod"] = here[name] @ Matrix.Translation(was.normalized() * (to.length - was.length))
    return here


MOUTH = SCOOP.to_3x3() @ Vector((0, -1, 0))      # the way out of that bucket
loads = {name: Load(lambda t: dig(t)["scoop"], MOUTH, (0, H2[0] - 0.45, H2[1] - 0.15), (2.4, 3.8), 8.75 + late, 2.2, 0.5, 0.9, left) for name, late, left in (("soil", 0, 0.35), ("clods", 0.12, 1))}
moving(EVERY, dict(king=(None, KING), boom=("king", (0, *H0)), dipper=("boom", (0, *H1)), scoop=("dipper", (0, *H2)), lever=("dipper", (0, *ROCK)), link=("lever", (0, *LINK)), lift=("king", (0, *RAMS["lift"][0])), lift_rod=("lift", (0, *RAMS["lift"][1])),
                   crowd=("boom", (0, *RAMS["crowd"][0])), crowd_rod=("crowd", (0, *RAMS["crowd"][1])), curl=("dipper", (0, *RAMS["curl"][0])), curl_rod=("curl", (0, *LINK)), right=(None, (-0.415, 1.630, 0.72)), right_rod=("right", (-0.185, 1.870, 0.72)), left=(None, (0.415, 1.630, 0.72)), left_rod=("left", (0.185, 1.870, 0.72)),
                   soil=(None, (0, *H2)), clods=(None, (0, *H2))),
       lambda t: {**dig(t), **{name: load(t) for name, load in loads.items()}}, under=(*loads, "scoop"))
bends = [slant(led(here["boom"], H1), led(here["dipper"], H2)) - slant(led(here["boom"], H0), led(here["boom"], H1)) for here in ({k: about(KING, "Z", -way(t)[3]) @ m for k, m in dig(t).items()} for t in np.linspace(0, EVERY, 90))]
bends = [(b + 180) % 360 - 180 for b in bends]

random.seed(8)
# --- Frame, axles, wheels
part("frame", "paint_dark", [bevel(prism(fillet([(-1.96, 0.66), (-1.96, 0.94), (1.41, 0.94), (1.41, 0.60), (0.9, 0.56, 0.1), (-0.3, 0.60, 0.1), (-1.0, 0.68, 0.1)], segs=3), "x", 0.27 * k - 0.025, 0.27 * k + 0.025), (lambda *_: True, 0.006), segs=1) for k in SIDES], box(0.52, 0.06, 0.28, (0, -1.94, 0.80)), box(0.50, 0.06, 0.26, (0, 0.05, 0.78)), box(0.50, 0.34, 0.16, (0, FA, 0.74), 0.02), bevel(box(0.62, 0.10, 0.46, (0, -2.02, 0.76)), (lambda *_: True, 0.03), segs=2), [box(0.07, 0.10, 0.18, (0.32 * k, y, 0.98)) for k in SIDES for y in (-0.40, 0.95)], detail=0.9)
part("engine", "metal_black", bevel(box(0.44, 1.10, 0.50, (0, -1.15, 0.79)), (lambda *_: True, 0.04), segs=2), bevel(box(0.36, 0.90, 0.40, (0, -0.25, 0.76)), (lambda *_: True, 0.06), segs=2), tube([(0, 0.18, 0.72), (0, 0.50, 0.70)], 0.045, 12), detail=0.5)
part("axles", "metal_black", cyl(0.120, 2.074, "x", (0, RA, RR), 20), ball(0.25, (0, RA, RR), 20), [cyl(0.19, 0.12, "x", (0.56 * k, RA, RR), 24, 0.012) for k in SIDES], bevel(box(1.36, 0.13, 0.15, (0, FA, RF)), (lambda *_: True, 0.02), segs=1), cyl(0.05, 0.50, "y", (0, FA, RF + 0.10), 16), [box(0.26, 0.05, 0.28, (0, FA + 0.20 * k, 0.60)) for k in SIDES], [cyl(0.075, 0.22, "z", (0.70 * k, FA, RF), 18, 0.01) for k in SIDES], detail=0.6)
part("steering", "chrome_rod", [cyl(0.017, 0.34, "x", (0.46 * k, FA + 0.13, RF), 12) for k in SIDES])
part("steering_ram", "paint_dark", cyl(0.035, 0.60, "x", (0, FA + 0.13, RF), 18, 0.006), [box(0.06, 0.09, 0.06, (0.64 * k, FA + 0.10, RF), 0.008) for k in SIDES], detail=0.6)
rear, fore = standing(TR, (RA,), RR), standing(TF, (FA,), RF)
part("tyre_r", "rubber_tyre", big_tyre(0.660, 0.225, 0.335, 40), at=rear, sharp=40)
part("tread_r", "rubber_tyre", chevrons(0.660, 0.225, 18, 0.036, 0.070), at=rear, detail=0.9)
part("rim_r", "paint_yellow", dished_rim(0.335, 0.225, 0.09, 32), at=rear)
part("hub_r", "paint_dark", cyl(0.15, 0.09, "x", (0.150, 0, 0), 28, 0.022), cyl(0.06, 0.03, "x", (0.205, 0, 0), 18, 0.008), at=rear)
part("nut_r", "metal_zinc", ring_bolts(0.145, 0.190, 10, 0.015), at=rear)
part("tyre_f", "rubber_tyre", big_tyre(0.430, 0.155, 0.230, 36), at=fore, sharp=40)
part("tread_f", "rubber_tyre", chevrons(0.430, 0.155, 16, 0.030, 0.055), at=fore, detail=0.9)
part("rim_f", "paint_yellow", dished_rim(0.230, 0.155, 0.07, 28), at=fore)
part("hub_f", "paint_dark", cyl(0.10, 0.10, "x", (0.100, 0, 0), 24, 0.018), cyl(0.045, 0.03, "x", (0.155, 0, 0), 16, 0.006), at=fore)
part("nut_f", "metal_zinc", ring_bolts(0.095, 0.130, 8, 0.013), at=fore)

# --- Loader: towers, arms, levers, rams
tower = fillet([(-0.94, 0.70), (-0.93, 1.20, 0.2), (-0.86, 1.43, 0.10), (-0.74, 1.49, 0.11), (-0.62, 1.42, 0.10), (-0.60, 0.70)], segs=4)
part("tower", "paint_yellow", [bevel(prism(tower, "x", x - 0.014, x + 0.014), (lambda *_: True, 0.005), segs=1) for k in SIDES for x in (0.573 * k, 0.707 * k)], [box(0.12, 0.03, 0.46, (0.64 * k, -0.617, 0.98)) for k in SIDES], detail=1.1)
part("tower_base", "paint_dark", [bevel(box(0.44, 0.30, 0.12, (0.50 * k, -0.77, 0.72)), (lambda *_: True, 0.012), segs=1) for k in SIDES], detail=0.8)
fine_line = curve(arm_line, 3)
part("arms", "paint_yellow", [bevel(prism(strip(fine_line, list(np.interp(np.linspace(0, 1, len(fine_line)), np.linspace(0, 1, 6), arm_width))), "x", ARM * k - 0.045, ARM * k + 0.045), (lambda p, d: abs(d.x) < 0.3, 0.010), segs=2, above=50) for k in SIDES], [cyl(0.100, 0.100, "x", (ARM * k, *P0), 24, 0.006) for k in SIDES], detail=1.5, sharp=35)
part("arm_bar", "paint_yellow", cyl(0.070, 1.19, "x", (0, -2.30, 0.74), 22), detail=0.9)
part("arm_ears", "paint_yellow", [prism(hull(TILT, (TILT[0], TILT[1] - 0.14), 0.060, 0.09), "x", x - 0.008, x + 0.008) for k in SIDES for x in ((ARM - 0.056) * k, (ARM + 0.056) * k)])
part("levers_", "paint_dark", [bevel(prism(hull(KNEE, TOP, 0.095, 0.065), "x", x - 0.008, x + 0.008), (lambda *_: True, 0.004), segs=1) for k in SIDES for x in ((ARM - 0.074) * k, (ARM + 0.074) * k)])
part("links", "paint_dark", [bevel(prism(hull(TOP, P2, 0.055, 0.055), "x", x - 0.007, x + 0.007), (lambda *_: True, 0.003), segs=1) for k in SIDES for x in ((ARM - 0.055) * k, (ARM + 0.055) * k)])
painted, bright, dark = [], [], []
for k in SIDES:
    for p, q, x, bore, bar, out in ((LIFT, HOLD, 0.505, 0.046, 0.028, 0.34), (TILT, TOP, ARM, 0.042, 0.026, 0.44)):
        a, b, c, _ = ram(p, q, x * k, bore, bar, out)
        painted, bright, dark = painted + a, bright + b, dark + c
part("rams_f", "paint_dark", painted)
part("rods_f", "chrome_rod", bright)
part("glands_f", "metal_black", dark, detail=0.8)
part("pins", "metal_worn", [pin(0.552 * k, 0.728 * k, P0, 0.036) for k in SIDES], [pin(0.548 * k, 0.732 * k, KNEE, 0.032) for k in SIDES], [pin(0.548 * k, 0.732 * k, TOP, 0.026) for k in SIDES], [pin(0.568 * k, 0.712 * k, TILT, 0.026) for k in SIDES], [cyl(0.028, 0.150, "x", (0.524 * k, *HOLD), 16) for k in SIDES], [cyl(0.028, 0.180, "x", (0.500 * k, *LIFT), 16) for k in SIDES], [pin(0.542 * k, 0.738 * k, P1, 0.030) for k in SIDES], [pin(0.542 * k, 0.738 * k, P2, 0.026) for k in SIDES])
part("lift_ears", "paint_dark", [box(0.018, 0.14, 0.30, (0.425 * k, LIFT[0], LIFT[1] - 0.06), 0.004) for k in SIDES], detail=0.7)
part("hoses_f", "rubber_seal", [hose((0.48 * k, -0.64, 0.98), (0.50 * k, -0.84, 1.16), (0.545 * k, -1.02, 1.30), (0.580 * k, -1.20, 1.42), n=4, r=0.012) for k in SIDES], detail=0.5)

# --- Loader bucket, flat on the ground
toward = Vector((-3.40, 0.62))
back = [tuple(Vector(p) - (toward - Vector(p)).normalized() * 0.022) for p in scoop]
part("bucket", "metal_bucket", prism(scoop + back[::-1], "x", -1.150, 1.150), [bevel(prism(fillet([(-3.82, 0.030), (-3.08, 0.014), (-2.930, 0.120), (-2.880, 0.42), (-2.905, 0.73), (-3.010, 0.970), (-3.19, 1.055), (-3.34, 0.90, 0.1), (-3.56, 0.44, 0.25)], segs=3), "x", k * 1.146, k * 1.172), (lambda *_: True, 0.005), segs=1) for k in SIDES], [box(2.29, 0.085, 0.024, (0, -3.20, 1.043))], [box(0.014, 0.10, 0.60, (x, -2.865, 0.45)) for x in (-0.30, 0.30)], detail=1.7)
part("edge", "metal_teeth", prism([(-3.95, 0.014), (-3.70, 0.014), (-3.70, 0.050), (-3.86, 0.050)], "x", -1.172, 1.172), [bevel(prism([(-4.02, 0.018), (-3.88, 0.008), (-3.80, 0.008), (-3.80, 0.072), (-3.88, 0.066)], "x", x - 0.040, x + 0.040), (lambda *_: True, 0.005), segs=1) for x in np.linspace(-1.10, 1.10, 8)], detail=0.8)
part("bucket_ears", "metal_bucket", [bevel(prism(fillet([(-2.915, 0.07), (-2.80, 0.10, 0.06), (-2.71, 0.17, 0.07), (-2.715, 0.62, 0.07), (-2.80, 0.68, 0.06), (-2.93, 0.72)], segs=4), "x", x - 0.011, x + 0.011), (lambda *_: True, 0.004), segs=1) for k in SIDES for x in ((ARM - 0.082) * k, (ARM + 0.082) * k)])

part("crumbs", "earth_soil", [stone_ for x, y in [(random.uniform(-1.05, 1.05), random.uniform(-3.62, -3.02)) for _ in range(40)] for stone_ in [move(stone(0.012 + 0.045 * random.random() ** 2.2), x, y, 0.040 + 0.12 * max(0, (y + 3.12) / 0.17) ** 2 * (y > -3.12))]], sharp=30, detail=0.6)

# --- Hood, nose, tank and steps
hood_bend = Bend(hood_how, x=(-0.33, -0.2, 0, 0.2, 0.33), y=(-1.2, -1.5, -1.75, -1.92, -2.02), z=(1.15, 1.3, 1.42, 1.5))
hood = pillow(fillet(hood_side, segs=5), "x", -0.40, 0.40, 0.035, 4)
side_vent, nose_vent = fillet([(-1.78, 1.10, 0.03), (-1.12, 1.10, 0.03), (-1.12, 1.36, 0.03), (-1.66, 1.30, 0.04)], segs=3), fillet([(-0.29, 1.05, 0.03), (0.29, 1.05, 0.03), (0.27, 1.25, 0.03), (-0.27, 1.25, 0.03)], segs=3)
hood = cut(hood, [ring(fillet([(-1.90, 1.05, 0.03), (-0.66, 1.05, 0.03), (-0.66, 1.50, 0.03), (-1.20, 1.47, 0.3), (-1.84, 1.36, 0.06)], segs=3), 0.006, "x", k * 0.385, k * 0.45) for k in SIDES], [prism(side_vent, "x", k * 0.380, k * 0.45) for k in SIDES], prism(nose_vent, "y", -2.3, -2.070))
part("hood", "paint_yellow", hood_bend(hood), detail=1.6)
part("vent_back", "plastic_black", hood_bend([prism(offset(side_vent, 0.002), "x", k * 0.373, k * 0.383) for k in SIDES] + [prism(offset(nose_vent, 0.002), "y", -2.073, -2.062)]), detail=0.4)
part("vents", "paint_dark", hood_bend([common(move(rot(box(0.026, 1.0, 0.006), 0, 38 * k), k * 0.392, -1.45, 1.115 + 0.032 * i), prism(offset(side_vent, -0.002), "x", k * 0.3, k * 0.5)) for k in SIDES for i in range(8)] + [common(move(rot(box(0.8, 0.026, 0.006), 38), 0, -2.083, 1.07 + 0.032 * i), prism(offset(nose_vent, -0.002), "y", -2.3, -1.9)) for i in range(6)]), detail=0.6)
part("nose_lamps", "plastic_black", [box(0.13, 0.07, 0.10, (0.36 * k, -2.085, 0.915), 0.012) for k in SIDES], detail=0.8)
part("heads", "lamp_head", [box(0.105, 0.010, 0.075, (0.36 * k, -2.121, 0.915), 0.003) for k in SIDES])
part("stack", "metal_rusty", tube([(-0.24, -0.84, 1.50), (-0.24, -0.84, 2.02), (-0.24, -0.92, 2.16)], 0.036, 14, 0.06))
part("stack_guard", "metal_black", turned([(0, 0.040), (0, 0.056), (0.34, 0.056), (0.34, 0.040)], 20, "z", (-0.24, -0.84, 1.545)))
part("cleaner", "plastic_black", turned([(0, 0), (0, 0.040), (0.10, 0.040), (0.11, 0.078), (0.19, 0.082), (0.22, 0.06), (0.225, 0.0)], 20, "z", (0.22, -0.86, 1.52)))
part("tank", "paint_dark", [bevel(box(0.50, 0.38, 0.46, (0.57 * k, -0.37, 0.80)), (lambda *_: True, 0.035), segs=3) for k in SIDES], cyl(0.05, 0.05, "z", (0.72, -0.46, 1.045), 18, 0.008), detail=1.1)
part("steps", "metal_black", [box(0.18, 0.32, 0.026, (0.90 * k, -0.37, z), 0.005) for k in SIDES for z in (0.52, 0.80)], [box(0.026, 0.026, 0.56, (0.965 * k, -0.37 + 0.145 * j, 0.66)) for k in SIDES for j in SIDES], [box(0.16, 0.026, 0.026, (0.88 * k, -0.37 + 0.145 * j, 0.925)) for k in SIDES for j in SIDES], detail=0.8)
part("step_grip", "metal_galvanised", [box(0.15, 0.022, 0.008, (0.90 * k, -0.49 + 0.06 * i, z + 0.016)) for k in SIDES for z in (0.52, 0.80) for i in range(5)], detail=0.5)
arc = lambda r, a, b, n=18: circle(r, (RA, RR), n, a, b)  # noqa: E731
part("fenders", "paint_yellow", [prism(arc(0.830, 12, 166) + arc(0.812, 12, 166)[::-1], "x", 0.692 * k, 1.160 * k) for k in SIDES], [prism(arc(0.838, 12, 166) + arc(0.785, 12, 166)[::-1], "x", 1.150 * k, 1.170 * k) for k in SIDES], detail=1.3)
part("fenders_f", "plastic_black", [prism(circle(0.515, (FA, RF), 12, 25, 128) + circle(0.503, (FA, RF), 12, 25, 128)[::-1], "x", 0.735 * k, 1.035 * k) for k in SIDES], [tube([(0.70 * k, FA, RF + 0.10), (0.713 * k, FA + 0.10, 0.80), (0.745 * k, FA + 0.10, 0.956)], 0.016, 8) for k in SIDES], detail=0.9)
part("code", "paint_decal", hood_bend([move(rot(letters("RE-01", 0.085), z=90 * k), 0.4012 * k, -0.90, 1.29) for k in SIDES], fine=False))

# --- Cab
cab_bend = Bend(cab_how, x=(-0.62, -0.45, -0.22, 0, 0.22, 0.45, 0.62), y=(-0.5, -0.35, -0.15, 0.15, 0.65, 0.85, 1.02), z=(1.3, 1.6, 1.9, 2.2, 2.4, 2.55, 2.65))
outline = fillet(cab_side, segs=5)
at_ = lambda x, s, h: cab_bend.point(x, float(np.interp(1.62 + s, (1.50, 1.75, 2.15, 2.60), (-0.557, -0.552, -0.505, -0.38))) - h - 0.012, 1.62 + s)  # noqa: E731
front = fillet([(-0.615, 1.62, 0.06), (0.615, 1.62, 0.06), (0.615, 2.575, 0.09), (-0.615, 2.575, 0.09)], segs=4)
door = fillet([(-0.425, 1.10, 0.04), (-0.16, 1.10, 0.06), (0.34, 1.60, 0.06), (0.36, 2.605, 0.05), (-0.245, 2.595, 0.08), (-0.435, 2.12, 0.4)], segs=4)
door_glass = fillet([(-0.395, 1.20, 0.05), (-0.17, 1.20, 0.05), (0.295, 1.66, 0.06), (0.305, 2.545, 0.05), (-0.225, 2.535, 0.08), (-0.405, 2.10, 0.4)], segs=4)
rear_side = fillet([(0.44, 1.66, 0.05), (1.030, 1.66, 0.05), (1.050, 1.92, 0.4), (0.945, 2.53, 0.06), (0.44, 2.545, 0.05)], segs=4)
cabin("paint_dark", outline, -0.70, 0.70, cab_bend, front=(front,), back=(fillet([(-0.58, 1.34, 0.06), (0.58, 1.34, 0.06), (0.58, 2.54, 0.08), (-0.58, 2.54, 0.08)], segs=4),), left=(door_glass, rear_side), right=(door_glass, rear_side), doors=[(k, door) for k in SIDES],
      cuts=[box(0.05, 0.11, 0.07, (0.70 * k, 0.16, 1.52), 0.010) for k in SIDES], wipe=[(*at_(0.10, -0.02, 0), 0.80)], detail=1.6)
top, lamp_boxes, lamp_lens = cab_roof(0.615, -0.34, 0.99, 2.720, lamp=0.40)
part("roof", "paint_yellow", top, detail=1.3, sharp=40)
part("handles", "plastic_black", cab_bend([box(0.018, 0.09, 0.026, (0.688 * k, 0.16, 1.52), 0.005) for k in SIDES]))
part("wiper", "plastic_black", wiper(at_, 0.10, 0.02, 0.34, (0.05, 0.10), (-0.02, 0.68)))
part("cab_floor", "plastic_dash", cab_bend(box(1.28, 1.46, 0.03, (0, 0.28, 1.125)), fine=False), detail=0.5)
# The driver works the hoe, so the seat is turned to it, with its armrests
soft, stand = driver_seat(0, 0.48, 1.60, 0.480)
for m in soft + stand:
    m.transform(Matrix.Translation((0, 0.48, 0)) @ Matrix.Rotation(math.pi, 4, "Z") @ Matrix.Translation((0, -0.48, 0)))
part("seat", "fabric_seat", soft, detail=0.6)
part("seat_base", "plastic_black", stand, box(0.34, 0.34, 0.33, (0, 0.48, 1.30)), [bevel(box(0.10, 0.40, 0.14, (0.32 * k, 0.56, 1.60)), (lambda p, d: True, 0.025), segs=2) for k in SIDES], [box(0.08, 0.09, 0.42, (0.32 * k, 0.50, 1.335)) for k in SIDES], detail=0.5)
part("dash", "plastic_dash", bevel(box(0.46, 0.18, 0.34, (0, -0.34, 1.52)), (lambda p, d: True, 0.04), segs=2), tube([(0, -0.34, 1.40), (0, -0.36, 1.13)], 0.06, 12), detail=0.6)
steering(0, -0.14, 1.800, 34, 0.185, (0, -0.3, 1.6))
instruments(0, -0.2540, 1.640, 12, 0.300, 0.080)
pedals(0, -0.330, 1.250, 2)
part("sticks", "plastic_black", [box(0.12, 0.10, 0.50, (0.20 * k, 0.94, 1.37), 0.015) for k in SIDES], [tube([(0.20 * k, 0.94, 1.60), (0.20 * k, 0.90, 1.84)], 0.010, 8) for k in SIDES], [ball(0.024, (0.20 * k, 0.898, 1.855), 10) for k in SIDES], detail=0.5)
beacons([(0.34, 0.72, 2.782)], "ribs", 0.95)
part("lamp_boxes", "plastic_black", lamp_boxes)
part("lamp_lens", "lamp_head", lamp_lens)
mirrors = [mirror_head(0.98 * k, -0.56, 2.16, 0.18, 0.30) for k in SIDES]
part("mirrors", "plastic_black", [a for a, _ in mirrors])
part("mirror_glass", "chrome_mirror", [b for _, b in mirrors])
part("mirror_arms", "metal_black", [tube([cab_bend.point(0.685 * k, -0.42, 2.34), (0.88 * k, -0.60, 2.40), (0.98 * k, -0.60, 2.28)], 0.013, 8, 0.05) for k in SIDES])
part("tails_box", "plastic_black", [box(0.13, 0.05, 0.22, (0.84 * k, BACK + 0.0845, 1.09), 0.010) for k in SIDES], detail=0.8)
part("tails", "lamp_tail", [box(0.10, 0.010, 0.09, (0.84 * k, BACK + 0.112, 1.045), 0.003) for k in SIDES])
part("turn_r", "lamp_amber", [box(0.10, 0.010, 0.07, (0.84 * k, BACK + 0.112, 1.145), 0.003) for k in SIDES])

# --- The frame behind and its stabilisers
part("back_frame", "paint_dark", [bevel(box(2.00, 0.12, 0.12, (0, BACK, z)), (lambda *_: True, 0.010), segs=1) for z in (0.58, 1.06)], [box(0.05, 0.12, 0.38, (0.62 * k, BACK, 0.82)) for k in SIDES], [bevel(prism([(1.30, 0.58), (1.41, 0.54), (1.41, 1.10), (1.30, 0.96)], "x", 0.32 * k - 0.02, 0.32 * k + 0.02), (lambda *_: True, 0.005), segs=1) for k in SIDES])
part("leg_cases", "paint_yellow", [cut(bevel(box(0.160, 0.160, 1.06, (1.06 * k, BACK, 0.95)), (lambda *_: True, 0.010), segs=2), box(0.122, 0.122, 1.0, (1.06 * k, BACK, 0.90))) for k in SIDES], detail=1.2)
part("leg_tubes", "metal_galvanised", [bevel(box(0.1215, 0.1215, 0.62, (1.06 * k, BACK, 0.40)), (lambda *_: True, 0.006), segs=1) for k in SIDES])
part("leg_feet", "metal_black", [bevel(box(0.32, 0.30, 0.026, (1.02 * k, BACK, 0.034)), (lambda *_: True, 0.006), segs=1) for k in SIDES], [prism([(BACK - 0.100, 0.046), (BACK + 0.100, 0.046), (BACK + 0.046, 0.150), (BACK + 0.022, 0.176), (BACK - 0.022, 0.176), (BACK - 0.046, 0.150)], "x", 1.06 * k + 0.0735 * j - 0.011, 1.06 * k + 0.0735 * j + 0.011) for k in SIDES for j in SIDES], [cyl(0.022, 0.20, "x", (1.06 * k, BACK, 0.13), 14) for k in SIDES])
part("leg_pads", "rubber_tyre", [bevel(box(0.34, 0.32, 0.024, (1.02 * k, BACK, 0.012)), (lambda *_: True, 0.006), segs=1) for k in SIDES])
part("leg_tape", "stripe_red_white", [box(0.120, 0.003, 0.46, (1.06 * k, BACK + 0.0812, 1.10)) for k in SIDES])
part("plate", "plastic_plate", box(0.34, 0.008, 0.11, (-0.44, BACK + 0.064, 1.06), 0.002))

# --- Carriage, king post
plan = lambda w, y0, r, z, t: bevel(outwards(prism([(x, y) for y, x in [(1.50, -w), *[(1.80 + r * cos(a), r * sin(a)) for a in np.linspace(-75, 75, 13)], (1.50, w)]], "z", z - t, z + t)), (lambda *_: True, 0.006), segs=1)  # noqa: E731
part("carriage", "paint_yellow", bevel(box(0.50, 0.10, 0.70, (0, 1.57, 0.82)), (lambda *_: True, 0.014), segs=2), [plan(0.19, 1.5, 0.105, z, 0.036) for z in (0.490, 0.930)], [box(0.46, 0.15, 0.030, (0, 1.455, z)) for z in (0.505, 1.135)], [box(0.05, 0.10, 0.16, (0.38 * k, 1.57, 0.72), 0.01) for k in SIDES], [box(0.16, 0.05, 0.14, (0.30 * k, 1.57, 0.72)) for k in SIDES], detail=1.1)
side_plate = fillet([(1.915, 0.565), (2.06, 0.580, 0.08), (2.175, 0.70, 0.09), (2.09, 0.83, 0.08), (1.99, 1.02, 0.1), (1.865, 1.13, 0.06), (1.796, 1.155, 0.06), (1.725, 1.083, 0.06), (1.80, 1.005, 0.03), (1.915, 0.985, 0.02)], segs=4)
carried_by("king")
part("king", "paint_yellow", [bevel(prism(side_plate, "x", 0.117 * k, 0.150 * k), (lambda *_: True, 0.005), segs=1) for k in SIDES], bevel(outwards(prism([(x, y) for y, x in [(1.945, -0.118), *[(1.80 + 0.098 * cos(a), 0.098 * sin(a)) for a in np.linspace(-90, -270, 13)], (1.945, 0.118)]], "z", 0.534, 0.886)), (lambda *_: True, 0.006), segs=1), detail=1.1)
part("king_pin", "metal_worn", cyl(0.042, 0.58, "z", (0, 1.80, 0.710), 20, 0.006), cyl(0.066, 0.018, "z", (0, 1.80, 0.973), 20, 0.005))
part("swing_lugs", "paint_dark", [box(0.06, 0.09, 0.08, (0.175 * k, 1.90, 0.72), 0.008) for k in SIDES], detail=0.8, moves="king")
for k, name in ((-1, "right"), (1, "left")):
    part("swing_rams", "paint_dark", tube([(0.415 * k, 1.615, 0.72), (0.300 * k, 1.735, 0.72)], 0.040, 18), cyl(0.045, 0.10, "z", (0.415 * k, 1.630, 0.72), 18, 0.006), detail=0.8, moves=name)
    part("swing_rods", "chrome_rod", tube([(0.385 * k, 1.648, 0.72), (0.185 * k, 1.870, 0.72)], 0.022, 14), moves=name + "_rod")

# --- Boom, dipper and their rams
carried_by("boom")
part("boom", "paint_yellow", on(BOOM, bevel(prism(strip(boom_line, boom_width), "x", -0.095, 0.095), (lambda p, d: abs(d.x) < 0.3, 0.012), segs=2, above=50), cyl(0.105, 0.226, "x", (0, 0, 0), 26, 0.006)), on(BOOM, [bevel(prism(hull((2.02, bow(2.02)), (LB, 0), 0.105, 0.115), "x", 0.0945 * k, 0.118 * k), (lambda *_: True, 0.005), segs=1) for k in SIDES]), on(BOOM, [bevel(prism(hull((s, h), (s + d, bow(s) + 0.08), 0.058, 0.13), "x", 0.060 * k, 0.082 * k), (lambda *_: True, 0.004), segs=1) for s, h, d in ((1.15, 0.435, -0.03), (1.45, 0.450, 0.04)) for k in SIDES]), detail=1.5, sharp=35)
carried_by("dipper")
part("dipper", "paint_yellow", on(DIP, bevel(prism(fillet([(*p, 0.05) for p in dipper], segs=3), "x", -0.085, 0.085), (lambda p, d: abs(d.x) < 0.3, 0.010), segs=2, above=50), cyl(0.118, 0.188, "x", (0, 0, 0), 26, 0.005), cyl(0.070, 0.190, "x", (0, LD, 0), 24, 0.005), [bevel(prism(hull((-0.45, 0), (-0.14, 0.01), 0.062, 0.115), "x", 0.055 * k, 0.085 * k), (lambda *_: True, 0.005), segs=1) for k in SIDES], [prism(hull((0.28, 0.28), (0.32, 0.12), 0.052, 0.10), "x", 0.050 * k, 0.070 * k) for k in SIDES]), detail=1.5, sharp=35)
for name, bore, bar, out in (("lift", 0.064, 0.036, 0.22), ("crowd", 0.056, 0.033, 0.42), ("curl", 0.046, 0.029, 0.52)):
    (eye, *a), b, c, _ = ram(*RAMS[name], 0, bore, bar, out, rams[name].reach[1])
    part("rams", "paint_dark", a, moves=name)
    part("glands", "metal_black", c, detail=0.8, moves=name)
    part("rods", "chrome_rod", b, moves=name + "_rod")
    part("ram_eyes", "paint_dark", eye, moves=name + "_rod")
part("lever", "paint_dark", [bevel(prism(hull(ROCK, LINK, 0.055, 0.050), "x", 0.0965 * k, 0.1145 * k), (lambda *_: True, 0.004), segs=1) for k in SIDES], moves="lever")
part("bucket_link", "paint_dark", [bevel(prism(hull(LINK, EAR, 0.050, 0.046), "x", 0.056 * k, 0.078 * k), (lambda *_: True, 0.004), segs=1) for k in SIDES], moves="link")
for joint, *some in (("king", (0.162, H0, 0.042), (0.162, RAMS["lift"][0], 0.030)), ("boom", (0.130, H1, 0.042), (0.094, RAMS["lift"][1], 0.029), (0.094, RAMS["crowd"][0], 0.029)),
                     ("dipper", (0.097, RAMS["crowd"][1], 0.028), (0.082, RAMS["curl"][0], 0.025), (0.126, ROCK, 0.026), (0.140, H2, 0.030)), ("lever", (0.126, LINK, 0.026)), ("scoop", (0.140, EAR, 0.026))):
    part("hoe_pins", "metal_worn", [pin(-w, w, p, r) for w, p, r in some], moves=joint)
# The hoses start behind a cover on the hinge of the boom, and go round the one of the dipper: as that opens, more of the piece on it lies over the one on the boom.
ROUND, LEAVES, most, least = 0.24, 8, max(bends) - DOWN + UP, min(bends) - DOWN + UP
there = lambda a, x: (x, H1[0] + ROUND * cos(a), H1[1] + ROUND * sin(a))  # noqa: E731
part("hub", "paint_dark", cyl(0.085, 0.055, "x", (0.200, *H0), 26, 0.010), moves="king")
part("hoses", "rubber_seal", [hose((0.200, H0[0] - 0.02, H0[1] + 0.02), (0.196, *point(BOOM, 0.20, 0.10 - 0.03 * i)), (0.150, *point(BOOM, 0.45, 0.19 - 0.032 * i)), (0.1085, *point(BOOM, 0.72, 0.225 - 0.032 * i)), (0.1085, *point(BOOM, 1.25, 0.263 - 0.032 * i)), (0.1085, *point(BOOM, 1.78, 0.225 - 0.032 * i)),
                                   (0.130 + 0.014 * i, *point(BOOM, 2.20, 0.215)), *[there(a, 0.154 + 0.028 * i) for a in np.linspace(UP + 90, LEAVES + most + 2, 6)], n=3, r=0.0125) for i in range(2)], detail=0.5, moves="boom")
part("hoses", "rubber_seal", [hose(*[there(a, 0.154 + 0.028 * i) for a in np.linspace(LEAVES + most - least + 4, LEAVES, 6)], (0.136 + 0.02 * i, *point(DIP, 0.16, 0.19 - 0.02 * i)), (0.0985, *point(DIP, 0.36, 0.075 - 0.032 * i)), (0.0985, *point(DIP, 0.50, 0.040 - 0.032 * i)), n=3, r=0.013) for i in range(2)], detail=0.5)
part("hose_clips", "metal_zinc", on(BOOM, [box(0.030, 0.024, 0.078, (0.1085, s, h)) for s, h in ((0.72, 0.209), (1.25, 0.247), (1.78, 0.209))]), detail=0.5, moves="boom")
part("hose_clips", "metal_zinc", on(DIP, box(0.024, 0.024, 0.078, (0.0960, 0.38, 0.055))), detail=0.5)
part("hoe_words", "paint_decal", on(BOOM, [move(rot(letters("RE-01", 0.13), z=-90), -0.0962, 1.55, bow(1.55) - 0.02)]), moves="boom")

# --- The hoe's bucket, curled and full
carried_by("scoop")
middle = Vector((0.12, -0.50))
inside = [tuple(Vector(p) + (middle - Vector(p)).normalized() * 0.016) for p in shell]
side_ = offset(shell + [(-0.195, -0.79), (-0.140, -0.55), (-0.115, -0.30)], 0.005)
part("hoe_bucket", "metal_bucket", on(SCOOP, outwards(prism(shell + inside[::-1], "x", -0.292, 0.292)), [bevel(prism(side_, "x", 0.288 * k, 0.306 * k), (lambda *_: True, 0.004), segs=1) for k in SIDES], [bevel(prism(fillet([(-0.085, 0.0, 0.06), (0.0, 0.080, 0.06), (0.24, 0.105, 0.06), (0.325, 0.03, 0.06), (0.30, -0.11), (-0.02, -0.11)], segs=4), "x", 0.099 * k, 0.123 * k), (lambda *_: True, 0.004), segs=1) for k in SIDES], box(0.584, 0.10, 0.026, (0, -0.055, -0.096))), detail=1.6)
part("teeth", "metal_teeth", on(SCOOP, [bevel(prism([(-0.10, -0.870), (-0.10, -0.822), (-0.24, -0.826), (-0.345, -0.858), (-0.24, -0.876)], "x", x - 0.032, x + 0.032), (lambda *_: True, 0.005), segs=1) for x in (-0.262, -0.087, 0.087, 0.262)], prism([(0.02, -0.862), (0.02, -0.846), (-0.235, -0.840), (-0.235, -0.858)], "x", -0.300, 0.300)), detail=0.8)


def full(x, y):
    u, t = abs(x) / 0.285, (y - (H2[0] - 0.80)) / 0.66
    return H2[1] - 0.235 + 0.27 * t + 0.13 * max(0.0, 1 - u ** 2) * max(0.0, 1 - (2 * t - 1) ** 2) + 0.5 * rough(x * 1.4, y * 1.4, 5) - 0.03


pile = mound(full, np.linspace(-0.2865, 0.2865, 16), np.linspace(H2[0] - 0.86, H2[0] - 0.02, 20), H2[1] - 0.80)
space = on(SCOOP, prism([tuple(Vector(p) + (middle - Vector(p)).normalized() * 0.018) for p in shell] + [(-0.30, -0.80), (-0.60, -0.60), (-0.60, -0.20), (-0.20, -0.10)], "x", -0.287, 0.287))[0]
pile = common(pile, space)
part("soil", "earth_soil", outwards(pile), sharp=70, detail=1.3, moves="soil")
part("clods", "earth_soil", scattered(pile, 18, lambda: (random.uniform(-0.22, 0.22), random.uniform(H2[0] - 0.70, H2[0] - 0.22)), (0.022, 0.060)), sharp=30, detail=0.6, moves="clods")
save()
