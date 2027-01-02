# texture: 2048
# Two folding barricades of Japanese works, side by side: a yellow frame of steel tube in the shape of an A, 0.8 m high, a board with slanted yellow and black stripes, a plain one under it, a red lamp and plastic weights on the feet. 2.6 m in all. Metres, Z up.
# standing apart: 2
# joined: legs rails, chains rails, sheeting rivets, legs legs, rails rails, boards_* rails, boards_* legs, sheeting boards_*, rivets *, hinges *, flasher* *, red* *, clamp *, stays legs, stays rails, weights legs, weights rails, feet legs
from kit import *

FINISHES["paint_signal"] = dict(color=(0.93, 0.66, 0.02), rough=0.36)
WIDE, TALL, OPEN, TUBE = 1.20, 0.800, 0.300, 0.0135
SPOTS = ((-0.665, 0.030, 3.0), (0.665, -0.035, -4.0))  # x, y and turn of each one: nobody sets them out with a ruler
LEAN = math.degrees(math.atan2(OPEN - 0.022, TALL))
on = lambda s, t, out=0.0: (s * (OPEN - (OPEN - 0.022) * t / TALL + out * cos(LEAN)), t + out * sin(LEAN))  # noqa: E731 - (y, z) at the height t of one side, and out from it


def board(s, half, low, top, a, b):
    """A flat piece on one side, from a to b out of its tubes."""
    return prism([on(s, low, a), on(s, top, a), on(s, top, b), on(s, low, b)], "x", -half, half)


def placed(make):
    return [move(rot(m, z=turn), x, y, 0) for x, y, turn in SPOTS for m in make()]


if LOD:
    if LOD == 2:
        part("sheeting", "stripe_yellow_black", placed(lambda: [board(s, WIDE / 2, 0.52, 0.76, 0.004, 0.022) for s in SIDES]))
        part("boards_low", "paint_signal", placed(lambda: [board(s, WIDE / 2, 0.26, 0.38, 0.004, 0.022) for s in SIDES]))
        part("legs", "paint_signal", placed(lambda: [tube([(WIDE / 2 * k, *on(s, 0.0)), (WIDE / 2 * k, *on(s, TALL))], 0.016, 4) for k in SIDES for s in SIDES]))
        part("lamp_body", "plastic_yellow", placed(lambda: [box(0.11, 0.07, 0.11, (0, 0, TALL + 0.055))]))
        part("red", "lamp_red", placed(lambda: [cyl(0.080, 0.075, "y", (0, 0, TALL + 0.185), 8)]))
    else:
        part("sheeting", "stripe_yellow_black", placed(lambda: [prism([(-0.14, 0.50), (0.14, 0.50), (0.03, 0.79), (-0.03, 0.79)], "x", -WIDE / 2, WIDE / 2)]))
        part("boards_low", "paint_signal", placed(lambda: [prism([(-0.28, 0.0), (0.28, 0.0), (0.16, 0.38), (-0.16, 0.38)], "x", -WIDE / 2, WIDE / 2)]))
        part("red", "lamp_red", placed(lambda: [box(0.15, 0.07, 0.24, (0, 0, TALL + 0.13))]))
    save()

side = lambda s: tube([(-WIDE / 2, *on(s, 0.012)), (-WIDE / 2, *on(s, TALL)), (WIDE / 2, *on(s, TALL)), (WIDE / 2, *on(s, 0.012))], TUBE, 12, 0.045)  # noqa: E731
part("legs", "paint_signal", placed(lambda: [side(s) for s in SIDES]), detail=1.1)
part("rails", "paint_signal", placed(lambda: [tube([(-WIDE / 2, *on(s, t)), (WIDE / 2, *on(s, t))], TUBE * 0.9, 10) for s in SIDES for t in (0.150, 0.455)]), detail=0.9)
part("feet", "rubber_seal", placed(lambda: [cyl(0.0185, 0.030, "z", (WIDE / 2 * k, on(s, 0.015)[0], 0.015), 14, 0.004) for k in SIDES for s in SIDES]), detail=0.6)
# --- Boards: thin steel with its rims folded back, and the sheeting on the upper one
part("boards_top", "paint_signal", placed(lambda: [bevel(board(s, WIDE / 2 - 0.002, 0.515, 0.765, 0.0125, 0.0215), (lambda p, d: abs(p.x) > 0.5 and abs(d.x) < 0.1 and abs(d.z) < 0.6, 0.012), (lambda p, d: True, 0.002), segs=2) for s in SIDES]))
part("sheeting", "stripe_yellow_black", placed(lambda: [board(s, WIDE / 2 - 0.014, 0.524, 0.756, 0.0210, 0.0224) for s in SIDES]), detail=1.6)
part("boards_low", "paint_signal", placed(lambda: [bevel(board(s, WIDE / 2 - 0.002, 0.250, 0.385, 0.0125, 0.0215), (lambda p, d: abs(p.x) > 0.5 and abs(d.x) < 0.1 and abs(d.z) < 0.6, 0.012), (lambda p, d: True, 0.002), segs=2) for s in SIDES]))
part("stays", "paint_signal", placed(lambda: [prism([on(s, 0.150, -0.002), on(s, 0.455, -0.002), on(s, 0.455, 0.002), on(s, 0.150, 0.002)], "x", x - 0.014, x + 0.014) for s in SIDES for x in (-0.30, 0.30)]), detail=0.6)
nail = lambda s, x, t: move(rot(cyl(0.0075, 0.007, "y", (0, 0, 0), 8), s * LEAN), x, *on(s, t, 0.0245))  # noqa: E731
part("rivets", "metal_zinc", placed(lambda: [nail(s, (WIDE / 2 - 0.030) * k, t) for s in SIDES for k in SIDES for t in (0.275, 0.360, 0.545, 0.735)]), detail=0.5)
# --- Hinges over the top, and a chain that keeps it from opening further
part("hinges", "metal_black", placed(lambda: [bevel(box(0.050, 0.078, 0.034, (0.38 * k, 0, TALL + 0.002)), (lambda p, d: abs(d.x) > 0.9, 0.008), segs=2) for k in SIDES]), detail=0.7)
part("chains", "metal_zinc", placed(lambda: [tube([(x, -on(1, 0.150)[0], 0.150), (x, -0.12, 0.118), (x, 0, 0.106), (x, 0.12, 0.118), (x, on(1, 0.150)[0], 0.150)], 0.0035, 6) for x in (-0.44, 0.44)]), detail=0.5)
# --- A weight hooked over the lower bar of each side
weight = lambda s: [bevel(prism([(-0.140, 0.006), (0.140, 0.006), (0.128, 0.172), (-0.128, 0.172)], "y", s * on(1, 0.150)[0] - 0.058, s * on(1, 0.150)[0] + 0.058), (lambda p, d: True, 0.018), segs=3)]  # noqa: E731
part("weights", "plastic_black", placed(lambda: [m for s in SIDES for m in weight(s)]), detail=0.8)
# --- The lamp, clamped over the two tubes
part("clamp", "plastic_black", placed(lambda: [box(0.120, 0.082, 0.040, (0, 0, TALL + 0.002), 0.006, 1)]), detail=0.8)
for i, (x, y, turn) in enumerate(SPOTS):
    flasher(x, y, TALL + 0.0215, "red", 0.9, tag=("_l", "_r")[i])
save()
