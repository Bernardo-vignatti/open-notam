# texture: 1024
# Marker board of European aerodromes: 1.5 m long and 0.5 m high, with upright red and white stripes on both faces, on two heavy rubber feet, with a red lamp that stays on. It is light, and folds over when something hits it. Metres, Z up.
# joined: stripes_* board, posts board, posts feet, collars posts, collars board, flasher* *, red* *, clamp *, bolts *, springs *, trim board, trim stripes_*
from kit import *

FINISHES["reflect_scarlet"] = dict(color=(0.78, 0.030, 0.022), rough=0.28)
HALF, LOW, TOP, N, FEET = 0.75, 0.130, 0.640, 10, 0.50
WIDE = 2 * HALF / N


def stripes(k, out):
    """Every second stripe of one colour, on both faces."""
    return [box(WIDE, 0.0012, TOP - LOW, (-HALF + WIDE * (i + 0.5), s * out, (LOW + TOP) / 2)) for i in range(k, N, 2) for s in SIDES]


if LOD:
    if LOD == 2:
        for k, name in enumerate(("scarlet", "white")):
            part(f"stripes_{name}", f"reflect_{name}", [box(WIDE, 0.030, TOP - LOW, (-HALF + WIDE * (i + 0.5), 0, (LOW + TOP) / 2)) for i in range(k, N, 2)])
        part("feet", "rubber_tyre", [box(0.20, 0.78, 0.075, (FEET * k, 0, 0.0375)) for k in SIDES])
        part("posts", "metal_galvanised", [box(0.045, 0.030, 0.10, (FEET * k, 0, 0.10)) for k in SIDES])
        part("lamp_body", "plastic_yellow", box(0.11, 0.07, 0.10, (0, 0, 0.700)))
        part("red", "lamp_red", cyl(0.082, 0.080, "y", (0, 0, 0.832), 10))
    else:
        # Five wide stripes: from that far they are as good as ten.
        for k, name in enumerate(("scarlet", "white")):
            part(f"stripes_{name}", f"reflect_{name}", [prism([(-HALF + 0.3 * i, LOW), (-HALF + 0.3 * (i + 1), LOW), (-HALF + 0.3 * (i + 1), TOP), (-HALF + 0.3 * i, TOP)], "y", -0.015, 0.015) for i in range(k, 5, 2)])
        part("red", "lamp_red", box(0.15, 0.07, 0.24, (0, 0, 0.78)))
    save()

# --- The board: a hollow plastic plank with a rounded rim, and the sheeting on both faces
part("board", "plastic_white", bevel(box(2 * HALF + 0.028, 0.026, TOP - LOW + 0.028, (0, 0, (LOW + TOP) / 2)), (lambda p, d: abs(d.y) > 0.9, 0.022), (lambda p, d: True, 0.004), segs=3), detail=1.2)
for k, name in enumerate(("scarlet", "white")):
    part(f"stripes_{name}", f"reflect_{name}", stripes(k, 0.0134), detail=1.6)

# --- Feet: recycled rubber with a grip and worn corners, and a post that bends at a spring
foot = lambda x: [cut(bevel(prism([(-0.40, 0.006), (0.40, 0.006), (0.40, 0.034, 0.012), (0.27, 0.078, 0.02), (-0.27, 0.078, 0.02), (-0.40, 0.034, 0.012)], "x", x - 0.105, x + 0.105), (lambda q, d: q.z > 0.02 and abs(d.x) < 0.5, 0.008), segs=2), *[box(0.10, 0.045, 0.03, (x, 0.335 * s, 0.050), 0.008) for s in SIDES]), [box(0.060, 0.090, 0.014, (x + 0.055 * i, 0.30 * j, 0.007), 0.004, 1) for i in SIDES for j in SIDES]]  # noqa: E731
part("feet", "rubber_tyre", [foot(FEET * k) for k in SIDES])
part("posts", "metal_galvanised", [bevel(box(0.040, 0.034, 0.126, (FEET * k, 0, 0.1485)), (lambda p, d: abs(d.z) > 0.9, 0.005), segs=1) for k in SIDES], [box(0.10, 0.12, 0.008, (FEET * k, 0, 0.0815), 0.002, 1) for k in SIDES])
part("springs", "metal_zinc", [torus(0.030, 0.0045, (FEET * k, 0, 0.094 + 0.009 * i), "z", 20, 6) for k in SIDES for i in range(3)], detail=0.6)
part("collars", "metal_black", [cut(box(0.075, 0.056, 0.105, (FEET * k, 0, 0.178), 0.006, 1), box(0.060, 0.0268, 0.2, (FEET * k, 0, 0.178))) for k in SIDES], detail=0.9)
part("bolts", "metal_zinc", [cyl(0.0085, 0.076, "y", (FEET * k + 0.022 * i, 0, 0.178 + 0.030 * j), 8) for k in SIDES for i, j in ((-1, -1), (1, 1))], [cyl(0.007, 0.010, "z", (FEET * k + 0.036 * i, 0.046 * j, 0.088), 8) for k in SIDES for i in SIDES for j in SIDES], detail=0.6)
# A seam down the ends, and two holes to carry it
part("trim", "plastic_black", [box(0.0016, 0.006, TOP - LOW - 0.05, ((HALF + 0.0146) * k, 0, (LOW + TOP) / 2)) for k in SIDES], detail=0.4)

# --- The lamp, clamped over the top
part("clamp", "plastic_black", cut(box(0.125, 0.060, 0.064, (0, 0, TOP + 0.000), 0.006, 1), box(0.2, 0.0268, 0.10, (0, 0, TOP - 0.036))), detail=0.8)
flasher(0, 0, TOP + 0.0322, "red", 0.9)
save()
