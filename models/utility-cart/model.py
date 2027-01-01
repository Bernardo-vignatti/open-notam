# texture: 4096
# Electric service cart of airport operations, with the looks of a golf cart: yellow with black checks, its number on the sides, the back and the roof, a light bar and a chequered flag. Two seats, an open cab with a windscreen and a moulded roof, a short hood, a bull bar, and a cargo box with cones, tools and a bin for what lies about. Metres, Z up, it drives towards -Y.
# joined: beacon* *, strobe* *, led_* *, bar_a* *, bar_b* *, bearers bearers, hood *, grille* *, lamp_* *, bull bull, chassis *, tread tyre, rim *, hub rim, nut rim, flares *, floor *, seat* seat*, rests *, posts *, roof *, glass *, screen_rim *, wheel wheel, wheel dash, box box, box *, trim *, side_* *, steps steps, steps chassis, mirrors mirrors, belts *, cones cones, cone_feet cones, cone_feet cone_feet, cone_tape cones, tools *, beacon_foot roof, words *, bulkhead *, body *, axles *, roof *, seat_base *, buckle_stems *, buckles *, radio* *, gauges* *, dials* *, needles* *, glove_box *, switches *, key *, cup_rings *, paper* *, pedals *, gear* *, gutter *, bar_* *, aerial *, roof_* *, wiper *, grips *, mirror_in *, pane_* *, box_skin *, checks *, signs *, sign_rims *, tail_signs *, side_marks *, hood_checks *, latches_h *, markers *, bin *, bin_lid *, broom* *, bristles *, bottle* *, staff* *, flag_* *, springs *, motor *, flaps *, hitch *, spots *, seat_box *, kick *, apron *, apron_lines *, bumper *, beam *, liners_f *, hood_words *, post* *, rail_clips *, tread_plates *, plate_f *, fender_screws *, shackles *
from cab import *

R, FA, RA, TRACK = 0.292, -1.120, 1.230, 0.585                # wheels, front and rear axle, half the track
BASE, TOP = (-0.755, 1.005), (-0.415, 1.905)                  # the windscreen, from its foot to the roof
BED = 0.800                                                   # floor of the cargo box


SOFT = 4.4


def dome(half, low, high, y, n=28, soft=SOFT):
    """A section of the hood: flat below, round above."""
    out = []
    for a in np.linspace(180, 0, n):
        c, s = cos(a), sin(a)
        out.append((half * math.copysign(abs(c) ** (2 / soft), c), y, low + (high - low) * abs(s) ** (2 / soft)))
    return out


# How the hood grows from its nose to the windscreen: y, half width, bottom, top
NOSE = [(-1.672, 0.330, 0.652, 0.672), (-1.664, 0.410, 0.642, 0.690), (-1.640, 0.470, 0.636, 0.714), (-1.600, 0.512, 0.634, 0.748), (-1.540, 0.545, 0.636, 0.797), (-1.460, 0.566, 0.642, 0.850), (-1.370, 0.580, 0.648, 0.893), (-1.270, 0.589, 0.652, 0.922),
        (-1.120, 0.596, 0.655, 0.950), (-0.940, 0.600, 0.650, 0.978), (-0.760, 0.602, 0.636, 1.002), (-0.690, 0.602, 0.630, 1.004)]
wide = lambda y: tuple(float(np.interp(y, [s[0] for s in NOSE], [s[i] for s in NOSE])) for i in (1, 2, 3))  # noqa: E731


def hood_of(grow=0.0, shift=0.0):
    return outwards(loft([dome(w + grow, z0 - grow, z1 + grow, y + shift) for y, w, z0, z1 in NOSE]))


arch = lambda w, r, a, b, n=18: circle(r, (w, R), n, a, b)  # noqa: E731
ROOF = (1.340, 1.800, -0.130)                                 # the roof: wide, long, its middle
roof_edge = lambda grow, r=0.14: rect(ROOF[0] + grow, ROOF[1] + grow, (0, ROOF[2]), r, 7)  # noqa: E731
sheet = lambda rows: outwards(loft([[(x, y, z) for x, y in roof_edge(grow, max(0.03, 0.14 + grow / 2))] for z, grow in rows]))  # noqa: E731
body_side = fillet([(0.510, 0.385), (0.510, 0.735, 0.04), (1.690, 0.735, 0.06), (1.730, 0.600, 0.08), (1.715, 0.430, 0.04), (1.660, 0.385)], segs=4)

if LOD:
    if LOD == 2:
        part("green", "paint_yellow", outwards(loft([dome(w, z0 - 0.10, z1, y, 9) for y, w, z0, z1 in NOSE[1::2]])), [prism(body_side[::2], "x", *sorted((0.43 * k, 0.615 * k))) for k in SIDES], box(0.84, 0.44, 0.36, (0, 0.20, 0.56)))
        part("dark", "plastic_black", box(1.20, 1.95, 0.07, (0, 0.24, 0.37)), box(1.08, 0.48, 0.10, (0, 0.18, 0.83)), box(1.06, 0.10, 0.46, (0, 0.42, 1.09)), box(1.22, 0.03, 0.72, (0, 0.52, 1.14)), box(0.56, 0.16, 0.42, (0, -1.56, 0.45)),
             [tube([(0.622 * k, -0.56, 0.48), (0.622 * k, *BASE), (0.60 * k, *TOP), (0.60 * k, 0.70, 1.95)], 0.02, 4) for k in SIDES], [tube([(0.55 * k, 0.48, 0.85), (0.55 * k, 0.46, 1.90)], 0.02, 4) for k in SIDES])
        part("box", "trim_black", [box(0.03, 1.28, 0.34, (0.62 * k, 1.17, 0.95)) for k in SIDES], box(1.24, 0.03, 0.34, (0, 1.80, 0.95)), box(1.24, 1.28, 0.04, (0, 1.17, 0.79)))
        part("roof", "paint_yellow", prism(rect(ROOF[0], ROOF[1], (0, ROOF[2]), 0.12, 2), "z", 1.975, 2.022))
        part("glass", "glass_far", on_slope(rect(1.16, 0.90, (0, 0.49)), BASE, TOP, -0.004, 0.004))
        part("tyres", "rubber_tyre", [cyl(R - 0.004, 0.185, "x", (TRACK * k, y, R), 14) for k in SIDES for y in (FA, RA)])
        part("heads", "lamp_far", [box(0.18, 0.10, 0.09, (0.36 * k, -1.56, 0.765)) for k in SIDES])
        part("tails", "lamp_tail", [box(0.10, 0.03, 0.09, (0.50 * k, 1.735, 0.60)) for k in SIDES])
        part("cones", "plastic_orange", cyl(0.11, 0.50, "z", (-0.33, 1.45, 1.06), 6))
        part("bar_lens", "lamp_beacon", [box(0.27, 0.13, 0.08, (0.327 * k, -0.700, 2.055)) for k in SIDES])
        part("checks", "carpaint_black", [box(0.004, 0.098, 0.098, (0.636 * k, 1.258 + 0.0987 * (i + 0.5), 0.818 + 0.0987 * (j + 0.5))) for k in SIDES for i in range(6) for j in range(3) if (i + j) % 2])
    else:
        part("green", "paint_yellow", prism([(-1.66, 0.55), (-1.62, 0.80), (-0.72, 1.0), (-0.70, 0.35)], "x", -0.56, 0.56))
        part("dark", "plastic_black", prism([(-0.72, 0.37), (1.82, 0.37), (1.82, 1.12), (0.55, 1.12), (0.53, 1.95), (0.40, 1.95), (0.02, 0.88), (-0.72, 0.50)], "x", -0.61, 0.61))
        part("roof", "paint_yellow", box(1.34, 1.80, 0.05, (0, -0.13, 2.0)))
        part("tyres", "rubber_tyre", [box(1.35, 0.50, 0.50, (0, y, 0.25)) for y in (FA, RA)])
    save()

random.seed(12)
EDGE, FINE = (lambda p, d: True, 0.006), (lambda p, d: True, 0.004)
# --- Wheels: road tyres on pressed steel rims
at = standing(TRACK, (FA, RA), R)
half = [(0, 0.2915), (0.050, 0.2905), (0.074, 0.285), (0.090, 0.272), (0.096, 0.240), (0.092, 0.212), (0.082, 0.190), (0.078, 0.184)]
part("tyre", "tyre_road", turned([(-x, r) for x, r in half[:0:-1]] + half, 40), at=at, sharp=40)
part("tread", "tyre_road", [turned([(x - 0.0095, 0.284), (x - 0.0085, 0.2945), (x + 0.0085, 0.2945), (x + 0.0095, 0.284)], 40) for x in (-0.050, -0.025, 0.0, 0.025, 0.050)], at=at, detail=0.7)
disc = turned([(0.022, 0), (0.030, 0.045), (0.034, 0.066), (0.020, 0.085), (0.038, 0.118), (0.044, 0.140), (0.030, 0.168), (0.018, 0.172), (0.026, 0.140), (0.018, 0.112), (0.004, 0.085), (0.012, 0.045), (0.008, 0)], 34)
part("rim", "paint_dark", cut(disc, [cyl(0.0115, 0.3, "x", (0.03, 0.140 * cos(a), 0.140 * sin(a)), 12) for a in range(0, 360, 30)]), turned([(-0.080, 0.172), (0.076, 0.172), (0.086, 0.190), (0.092, 0.188), (0.084, 0.164), (0.070, 0.160), (-0.080, 0.160)], 34), at=at, detail=1.2)
part("hub", "metal_black", turned([(0.020, 0), (0.020, 0.034), (0.050, 0.032), (0.058, 0.026), (0.058, 0)], 22), at=at)
part("nut", "metal_zinc", [cyl(0.0105, 0.020, "x", (0.036, 0.057 * cos(a), 0.057 * sin(a)), 6) for a in range(36, 396, 72)], at=at)
part("axles", "metal_black", [cyl(0.032, 1.205, "x", (0, y, R), 14) for y in (FA, RA)], ball(0.105, (0.06, RA, R), 16, (1.2, 1, 1)), [tube([(0.40 * k, y, R + 0.02), (0.375 * k, y, 0.47)], 0.034, 12) for k in SIDES for y in (FA, RA)], detail=0.5)

# --- Frame, floor, steps
part("chassis", "metal_black", [bevel(box(0.070, 3.20, 0.085, (0.330 * k, 0.060, 0.395)), EDGE, segs=1) for k in SIDES], [box(0.70, 0.060, 0.070, (0, y, 0.392)) for y in (-1.42, -0.70, 0.52, 1.60)], detail=0.7)
part("floor", "plastic_black", bevel(box(1.220, 1.190, 0.052, (0, -0.110, 0.450)), (lambda p, d: True, 0.012), segs=2), [bevel(box(0.050, 1.190, 0.100, (0.598 * k, -0.110, 0.425)), (lambda p, d: True, 0.014), segs=2) for k in SIDES], bevel(move(rot(box(1.160, 0.040, 0.330), 14), 0, -0.735, 0.600), (lambda p, d: True, 0.010), segs=1), detail=1.1)
part("floor_mat", "rubber_seal", [box(1.10, 0.010, 0.006, (0, -0.640 + 0.032 * i, 0.478)) for i in range(20)], detail=0.8)
part("steps", "metal_black", [tube([(0.630 * k, -0.560, 0.400), (0.690 * k, -0.560, 0.235), (0.690 * k, 0.360, 0.235), (0.630 * k, 0.360, 0.400)], 0.014, 10, 0.03) for k in SIDES], [tube([(0.625 * k, -0.560, 0.235), (0.625 * k, 0.360, 0.235)], 0.011, 8) for k in SIDES],
     [box(0.084, 0.022, 0.008, (0.657 * k, -0.500 + 0.080 * i, 0.240)) for k in SIDES for i in range(11)], detail=0.8)

# --- Hood, lights, grille
lens = fillet([(0.262, 0.716, 0.012), (0.468, 0.738, 0.030), (0.528, 0.838, 0.020), (0.300, 0.822, 0.025)], segs=4)
pocket = both(prism(lens, "y", -2.0, -1.330))
hood = cut(hood_of(), [common(copy(p), cut(hood_of(0.02), hood_of(-0.034, 0.034))) for p in pocket])
part("hood", "carpaint_yellow", hood, detail=2.0, sharp=45)
part("hood_seam", "plastic_black", common(cut(hood_of(0.0015), hood_of(-0.004)), merged([box(0.005, 0.62, 0.9, (0.430 * k, -1.07, 0.96)) for k in SIDES] + [box(0.865, 0.005, 0.5, (0, -0.790, 1.05))]), box(2, 2, 0.5, (0, -1.0, 1.115))), detail=0.5)
part("hood_checks", "carpaint_black", [common(box(0.5, 0.0994, 0.0894, (0.45 * k, -1.120 + 0.10 * (i + 0.5), 0.678 + 0.09 * (j + 0.5))), cut(hood_of(0.0014), hood_of(-0.0015)), box(1, 1, 1, (0.56 * k, -1, 0.9 - 0.5 + 0.045))) for k in SIDES for i in range(4) for j in range(3) if (i + j) % 2], detail=1.1)
side_at = lambda y, z: wide(y)[0] * max(0.0, 1 - ((z - wide(y)[1]) / (wide(y)[2] - wide(y)[1])) ** SOFT) ** (1 / SOFT)  # noqa: E731
part("latches_h", "rubber_seal", [bevel(box(0.016, 0.030, 0.075, (side_at(-1.220, 0.745) * k, -1.220, 0.745)), (lambda p, d: True, 0.005), segs=1) for k in SIDES], [cyl(0.008, 0.020, "x", ((side_at(-1.220, 0.745) + 0.004) * k, -1.220, 0.772), 10) for k in SIDES], detail=0.5)
part("markers", "lamp_amber", [bevel(box(0.012, 0.075, 0.026, (side_at(-1.330, 0.715) * k, -1.330, 0.715)), (lambda p, d: True, 0.004), segs=1) for k in SIDES], detail=0.6)
part("lamp_box", "plastic_gloss", [common(copy(p), cut(hood_of(-0.026, 0.026), hood_of(-0.038, 0.038))) for p in pocket], detail=1.2)
part("lamp_frames", "trim_black", [common(both(frame(offset(lens, 0.020), offset(lens, -0.002), "y", -2.0, -1.332))[i], cut(hood_of(0.006), hood_of(-0.014, 0.010))) for i in (0, 1)], detail=0.9)
part("lamp_cover", "glass_lens", [common(both(prism(offset(lens, -0.0025), "y", -2.0, -1.332))[i], cut(hood_of(-0.001, 0.001), hood_of(-0.004, 0.005))) for i in (0, 1)])
skin = lambda x, z, deep: (x, next(y for y in np.linspace(-1.68, -1.2, 400) if abs(x) < wide(y)[0] * max(0.0, 1 - max(0.0, (z - wide(y)[1]) / (wide(y)[2] - wide(y)[1])) ** SOFT) ** (1 / SOFT)) + deep, z)  # noqa: E731
bowls = [skin(k * x, z, 0.030) for k in SIDES for x, z in ((0.335, 0.772), (0.418, 0.784))]
part("lamp_bowls", "chrome_mirror", [turned([(0.000, 0), (0.000, 0.022), (-0.014, 0.034), (-0.018, 0.036), (-0.018, 0.033), (-0.004, 0.018), (-0.004, 0)], 22, "y", q) for q in bowls], detail=0.9)
part("lamp_bulbs", "lamp_head", [cyl(0.0185, 0.008, "y", (q[0], q[1] - 0.007, q[2]), 18) for q in bowls], [tube([skin(k * x, z, 0.018) for x, z in ((0.285, 0.730), (0.380, 0.740), (0.452, 0.752))], 0.0055, 7) for k in SIDES])
part("turn_f", "lamp_amber", [cyl(0.0150, 0.010, "y", skin(k * 0.480, 0.806, 0.024), 14) for k in SIDES])
part("hood_words", "plastic_gloss", common(move(letters("OP 14", 0.066, 0.60), 0, -1.55, 0.7350), cut(hood_of(0.0014), hood_of(-0.0016))), detail=0.9)
apron = fillet([(-1.440, 0.655), (-1.585, 0.645, 0.03), (-1.708, 0.405, 0.03), (-1.706, 0.318, 0.03), (-1.600, 0.300, 0.02), (-1.380, 0.560)], segs=4)
part("apron", "plastic_black", bevel(prism(apron, "x", -0.315, 0.315), (lambda p, d: abs(p.x) > 0.3, 0.022), segs=3), [bevel(prism(fillet([(-1.420, 0.655), (-1.600, 0.648), (-1.640, 0.560, 0.03), (-1.400, 0.520, 0.03)], segs=3), "x", *sorted((0.300 * k, 0.420 * k))), (lambda p, d: True, 0.010), segs=2) for k in SIDES], detail=1.2)
part("bumper", "rubber_seal", bevel(box(0.560, 0.050, 0.092, (0, -1.716, 0.362)), (lambda p, d: True, 0.020), segs=3), detail=0.9)
part("apron_lines", "plastic_gloss", [move(rot(box(0.340, 0.006, 0.010, (0, 0, -0.050 + 0.030 * i)), -27), 0, -1.6420, 0.5400) for i in range(4)], detail=0.5)
part("beam", "metal_black", bevel(box(0.560, 0.070, 0.075, (0, -1.560, 0.285)), EDGE, segs=1), [box(0.060, 0.260, 0.060, (0.200 * k, -1.440, 0.330)) for k in SIDES], [bevel(prism(hull((-1.580, 0.270), (-1.655, 0.235), 0.026, 0.026), "x", 0.115 * k - 0.008, 0.115 * k + 0.008), (lambda p, d: True, 0.002), segs=1) for k in SIDES], detail=0.6)
part("shackles", "metal_zinc", [cyl(0.0110, 0.034, "x", (0.115 * k, -1.655, 0.235), 10) for k in SIDES], [cyl(0.0095, 0.012, "y", (0.240 * k, -1.600, z), 6) for k in SIDES for z in (0.268, 0.302)], detail=0.5)
part("liners_f", "plastic_black", box(0.780, 0.880, 0.170, (0, -1.140, 0.575)), [prism(arch(FA, 0.352, 20, 158) + arch(FA, 0.338, 20, 158)[::-1], "x", *sorted((0.380 * k, 0.574 * k))) for k in SIDES], detail=0.5)
part("fender_screws", "metal_zinc", [cyl(0.0070, 0.010, "x", (side_at(y, 0.700) * k, y, 0.700), 6) for k in SIDES for y in (-1.285, -0.740)], detail=0.4)
part("plate_f", "plastic_plate", box(0.30, 0.006, 0.090, (0, -1.7455, 0.362), 0.003), detail=0.8)
part("cowl", "plastic_black", bevel(box(1.19, 0.110, 0.045, (0, -0.715, 1.0050)), (lambda p, d: True, 0.014), segs=2), [box(0.34, 0.006, 0.006, (0.28 * k, -0.735 + 0.014 * i, 1.030)) for k in SIDES for i in range(4)])

# --- Flares over the four wheels
flare = lambda w, a, b: arch(w, 0.368, a, b) + arch(w, 0.350, a, b)[::-1]  # noqa: E731
lip = lambda w, a, b: arch(w, 0.374, a, b) + arch(w, 0.336, a, b)[::-1]  # noqa: E731
part("flares", "trim_black",
     [prism(flare(RA, 16, 164), "x", *sorted((0.430 * k, 0.694 * k))) for k in SIDES], [bevel(prism(lip(RA, 16, 164), "x", *sorted((0.682 * k, 0.702 * k))), FINE, segs=1) for k in SIDES], detail=1.1)

# --- Under the seat and behind it
part("seat_box", "paint_dark", outwards(loft([[(x, y, z) for x, y in rect(2 * w, d, (0, 0.205), 0.07, 5)] for z, w, d in ((0.470, 0.400, 0.400), (0.490, 0.408, 0.410), (0.560, 0.410, 0.420), (0.640, 0.420, 0.432), (0.710, 0.455, 0.455), (0.745, 0.490, 0.470), (0.760, 0.490, 0.470))])), detail=1.1)
part("body", "carpaint_yellow",
     [bevel(cut(prism(body_side, "x", *sorted((0.445 * k, 0.620 * k))), prism(circle(0.352, (RA, R), 40), "x", -1, 1)), (lambda p, d: abs(p.x) > 0.6, 0.022), segs=3) for k in SIDES], detail=1.6)
part("body_line", "plastic_black", [cyl(0.012, 0.006, "x", (0.413 * k, 0.205, 0.600), 14) for k in SIDES], box(0.50, 0.010, 0.14, (0, -0.006, 0.620), 0.002), [ring(rect(0.110, 0.110, (0.590, 0.665), 0.016, 4), 0.0030, "x", *sorted((0.6185 * k, 0.6206 * k))) for k in SIDES], detail=0.7)
part("side_marks", "reflect_orange", [prism(rect(0.085, 0.034, (1.650, 0.560), 0.003), "x", *sorted((0.6190 * k, 0.6212 * k))) for k in SIDES], detail=0.6)
part("back", "plastic_black", box(0.90, 0.030, 0.340, (0, 0.525, 0.560)), box(0.90, 0.030, 0.300, (0, 1.640, 0.580)), bevel(box(1.16, 0.060, 0.110, (0, 1.720, 0.470)), (lambda p, d: True, 0.014), segs=2), box(0.86, 1.14, 0.020, (0, 1.08, 0.735)), detail=0.7)
part("batteries", "plastic_dash", bevel(box(0.62, 0.52, 0.240, (0, 0.86, 0.555)), EDGE, segs=1), detail=0.4)
part("tail_box", "plastic_gloss", [bevel(box(0.150, 0.024, 0.190, (0.520 * k, 1.722, 0.610)), EDGE, segs=1) for k in SIDES])
for name, look, z, tall in (("tails", "lamp_tail", 0.665, 0.050), ("turn_r", "lamp_amber", 0.612, 0.040), ("reverse", "lamp_white", 0.562, 0.040)):
    part(name, look, [box(0.126, 0.010, tall, (0.520 * k, 1.734, z), 0.003) for k in SIDES])
part("plate_r", "plastic_plate", box(0.30, 0.006, 0.090, (0, 1.7525, 0.475), 0.003), detail=0.8)

# --- Seats
soft, stand = [], []
for x in (-0.270, 0.270):
    a, b = driver_seat(x, 0.170, 0.850, 0.490, 0.460)
    soft, stand = soft + a, stand + b
part("seat", "plastic_black", soft, detail=1.1)
part("seat_base", "metal_black", stand, detail=0.5)
part("seat_seams", "rubber_seal", [move(rot(box(0.005, 0.40, 0.005, (0, 0, 0.0620)), 4), x + 0.080 * j, 0.170, 0.850) for x in (-0.270, 0.270) for j in (-1, 0, 1)], detail=0.5)
part("seat_pan", "metal_black", box(0.94, 0.42, 0.030, (0, 0.200, 0.765)), detail=0.5)
part("rests", "paint_grey", [bevel(box(0.058, 0.270, 0.046, (0.560 * k, 0.240, 1.060)), (lambda p, d: True, 0.016), segs=3) for k in SIDES], detail=0.7)
part("rest_arms", "metal_black", [box(0.030, 0.046, 0.19, (0.560 * k, 0.360, 1.000), 0.006) for k in SIDES], [box(0.060, 0.046, 0.030, (0.540 * k, 0.370, 0.920), 0.006) for k in SIDES], detail=0.6)
part("belts", "rubber_seal", [tube([(0.560 * k, 0.525, 1.330), (0.557 * k, 0.505, 1.10), (0.536 * k, 0.430, 0.910), (0.505 * k, 0.350, 0.860)], 0.0175, 6, flat=0.22) for k in SIDES], detail=0.6)
part("belt_heads", "plastic_black", [bevel(box(0.050, 0.050, 0.090, (0.560 * k, 0.522, 1.360)), EDGE, segs=1) for k in SIDES], detail=0.6)
part("buckles", "plastic_red", [bevel(box(0.026, 0.040, 0.046, (0.020 * k, 0.330, 0.945)), (lambda p, d: True, 0.005), segs=1) for k in SIDES], detail=0.6)
part("buckle_stems", "plastic_black", [box(0.018, 0.022, 0.120, (0.020 * k, 0.330, 0.870), 0.003) for k in SIDES], detail=0.4)

# --- Dash, wheel, pedals
part("dash", "plastic_dash", pillow(fillet([(-0.740, 0.700, 0.03), (-0.700, 1.055, 0.05), (-0.560, 1.040, 0.05), (-0.530, 0.900, 0.05), (-0.600, 0.700, 0.03)], segs=4), "x", -0.560, 0.560, 0.022, 3), bevel(move(rot(box(0.300, 0.140, 0.120), 20), 0.270, -0.590, 1.090), (lambda p, d: True, 0.030), segs=3), detail=1.0)
part("kick", "plastic_black", box(1.190, 0.022, 0.400, (0, -0.682, 0.800), 0.006), detail=0.5)
instruments(0.270, -0.5185, 1.1145, 20, 0.245, 0.088, near=True)
radio(-0.010, -0.5040, 0.985)
part("glove_box", "plastic_black", bevel(box(0.330, 0.016, 0.120, (-0.315, -0.5420, 0.960)), (lambda p, d: True, 0.005), segs=1), box(0.060, 0.012, 0.018, (-0.315, -0.5310, 1.000), 0.004), detail=0.6)
part("switches", "plastic_gloss", [bevel(box(0.020, 0.014, 0.032, (0.122 + 0.027 * i, -0.5290, 0.930)), (lambda p, d: True, 0.003), segs=1) for i in range(3)], cyl(0.013, 0.016, "y", (0.430, -0.5290, 0.940), 14, 0.002), detail=0.5)
part("key", "metal_zinc", box(0.004, 0.030, 0.014, (0.430, -0.5120, 0.940)), tube([(0.430, -0.498, 0.940), (0.436, -0.492, 0.900)], 0.0025, 5), detail=0.4)
part("cup_rings", "plastic_gloss", [torus(0.037, 0.0045, (x, -0.630, 1.0500), segs=20, sides=6) for x in (-0.250, -0.360)], detail=0.5)
part("papers", "fabric_paper", move(rot(box(0.160, 0.0025, 0.215), -74), -0.075, -0.655, 1.0620), detail=0.9)
part("paper_board", "plastic_dash", move(rot(box(0.172, 0.0040, 0.235), -74), -0.075, -0.6535, 1.0585), move(rot(box(0.060, 0.012, 0.018, (0, 0.006, 0.100)), -74), -0.075, -0.655, 1.0620), detail=0.5)
steering(0.270, -0.255, 1.130, 45, 0.172, (0.270, -0.570, 0.890))
pedals(0.270, -0.615, 0.600)
lever(0.0, -0.320, 0.476, 0.300)

# --- Windscreen, posts, roof
glass = fillet([(-0.585, 0.020, 0.04), (0.585, 0.020, 0.04), (0.570, 0.940, 0.04), (-0.570, 0.940, 0.04)], segs=4)
post = lambda t: (0.624 - 0.020 * t, *along(BASE, TOP, 0.96 * t))  # noqa: E731
x_ = lambda q, k: (q[0] * k, *q[1:])  # noqa: E731
RAIL = 1.9420
part("glass", "glass_clear", on_slope(glass, BASE, TOP, -0.003, 0.003), wipe=[(0.05, -0.74, 1.03, 0.60)])
way_ = Vector((0, TOP[0] - BASE[0], TOP[1] - BASE[1])).normalized()
at_ = lambda x, up, h: tuple(Vector((x, *BASE)) + way_ * (up + 0.03) + Vector((0, -way_.z, way_.y)) * (h + 0.003))  # noqa: E731
part("wiper", "plastic_black", wiper(at_, 0.10, 0.02, 0.36, (0.05, 0.10), (-0.02, 0.66)), [cyl(0.007, 0.014, "z", (0.24 * k, -0.752, 1.030), 8) for k in SIDES], detail=0.6)
part("permit", "plastic_plate", on_slope(rect(0.090, 0.060, (-0.400, 0.110), 0.004), BASE, TOP, 0.0035, 0.0045), detail=0.8)
part("grips", "metal_black", [tube([x_(post(0.24), k), (post(0.26)[0] * k, post(0.26)[1] + 0.066, post(0.26)[2]), (post(0.50)[0] * k, post(0.50)[1] + 0.066, post(0.50)[2]), x_(post(0.52), k)], 0.0095, 8, 0.02) for k in SIDES], detail=0.5)
head_in, glass_in = mirror_head(0, -0.380, 1.800, 0.210, 0.066)
part("mirror_in", "plastic_black", head_in, tube([(0, -0.395, 1.820), (0, -0.386, 1.940)], 0.007, 8), detail=0.5)
part("mirror_in_glass", "chrome_mirror", glass_in, detail=0.6)
part("screen_rim", "rubber_seal", on_slope((offset(glass, 0.006), offset(glass, -0.010)), BASE, TOP, -0.007, 0.007), detail=0.6)
part("posts", "trim_black", [tube([x_(q, k) for q in ((0.628, -0.545, 0.470), (0.628, -0.560, 0.540), (0.628, BASE[0] - 0.004, BASE[1] - 0.075), post(0.06), post(0.93), (0.604, TOP[0] + 0.045, RAIL), (0.604, 0.640, RAIL))], 0.0205, 12, 0.055) for k in SIDES],
     [tube([x_(q, k) for q in ((0.590, 0.570, 0.760), (0.590, 0.570, 1.475), (0.590, 0.700, 1.640), (0.590, 0.700, RAIL - 0.006))], 0.0190, 12, 0.07) for k in SIDES], tube([(-0.604, 0.640, RAIL), (0.604, 0.640, RAIL)], 0.016, 10), tube([(-0.590, 0.700, 1.690), (0.590, 0.700, 1.690)], 0.014, 10), tube([(-0.600, -0.385, RAIL), (0.600, -0.385, RAIL)], 0.016, 10),
     tube([(-0.604, 0.060, RAIL), (-0.330, 0.060, RAIL - 0.002), (-0.220, -0.060, RAIL - 0.002), (0.220, -0.060, RAIL - 0.002), (0.330, 0.060, RAIL - 0.002), (0.604, 0.060, RAIL)], 0.014, 10, 0.06), [tube([x_(q, k) for q in ((0.606, -0.470, 1.800), (0.604, -0.300, RAIL))], 0.011, 8) for k in SIDES], [bevel(box(0.022, 0.100, 0.070, (0.618 * k, -0.560, 0.480)), (lambda p, d: True, 0.005), segs=1) for k in SIDES])
part("post_bolts", "metal_zinc", [cyl(0.0095, 0.012, "x", (0.6330 * k, -0.560 + 0.030 * j, 0.462), 6) for k in SIDES for j in SIDES], [cyl(0.0085, 0.054, "x", x_(post(t), k), 8) for k in SIDES for t in (0.10, 0.90)], [cyl(0.0085, 0.012, "x", (0.612 * k, 0.570, z), 6) for k in SIDES for z in (0.84, 1.20)], detail=0.4)
part("post_covers", "plastic_black", [tube([x_(post(t), k) for t in (0.14, 0.86)], 0.0265, 12, flat=1.0) for k in SIDES], detail=0.5)
part("rail_clips", "metal_black", [bevel(box(0.050, 0.030, 0.034, (0.604 * k, y, RAIL + 0.012)), (lambda p, d: True, 0.004), segs=1) for k in SIDES for y in (-0.20, 0.06, 0.34, 0.60)], [tube([(0.604 * k, y, RAIL - 0.016), (0.604 * k, y + 0.012, RAIL - 0.052), (0.604 * k, y + 0.045, RAIL - 0.060), (0.604 * k, y + 0.064, RAIL - 0.030)], 0.0045, 6, 0.012) for k in SIDES for y in (-0.08, 0.44)], detail=0.5)
part("roof", "paint_yellow", sheet([(1.9880, -0.040), (1.9900, -0.012), (1.9960, 0.000), (2.0030, -0.003), (2.0095, -0.020), (2.0165, -0.070), (2.0225, -0.160), (2.0255, -0.270), (2.0262, -0.400)]), detail=1.6, sharp=40)
TILE = 0.0800
part("roof_checks", "carpaint_black", [box(0.0794, TILE - 0.0006, 0.0014, ((0.3850 + TILE * j) * k, -0.530 + TILE * (i + 0.5), 2.0264)) for k in SIDES for i in range(14) for j in (0, 1) if (i + j) % 2], detail=1.0)
flat = lambda m, y, z, turn=180: move(rot(rot(m, -90), z=turn), 0, y, z)  # noqa: E731
part("roof_words", "plastic_gloss", flat(letters("14", 0.520, 0.0030), 0.030, 2.0272), detail=0.8)
part("roof_screws", "metal_zinc", [cyl(0.0110, 0.007, "z", (x * k, y, 2.0240), 8) for k in SIDES for x, y in ((0.555, -0.20), (0.555, 0.34), (0.555, 0.610), (0.300, -0.860), (0.300, 0.680))], detail=0.5)
part("roof_lining", "plastic_lining", sheet([(1.9600, -0.420), (1.9625, -0.300), (1.9760, -0.140), (1.9890, -0.030)]), detail=1.2)
part("roof_ribs", "plastic_lining", [bevel(box(0.050, 1.240, 0.014, (x, -0.130, 1.9570)), (lambda p, d: True, 0.005), segs=1) for x in (-0.300, 0, 0.300)], detail=0.5)
BY, BZ = -0.780, 2.0060
part("bar_base", "plastic_black", move(pillow(rect(0.960, 0.170, (0, 0), 0.035, 5), "z", 0.018, 0.046, 0.008, 2), 0, BY, BZ), [bevel(box(0.050, 0.110, 0.060, (0.300 * k, BY, BZ + 0.000)), (lambda p, d: True, 0.008), segs=1) for k in SIDES], detail=0.7)
part("bar_middle", "plastic_white", move(pillow(rect(0.360, 0.145, (0, 0), 0.020, 4), "z", 0.044, 0.096, 0.010, 2), 0, BY, BZ), detail=0.7)
part("bar_words", "plastic_gloss", [move(rot(letters("OPS", 0.034), z=z), 0, BY + 0.0730 * k, BZ + 0.070) for k, z in ((-1, 0), (1, 180))], detail=0.7)
part("bar_lens", "glass_amber", [move(pillow(rect(0.285, 0.145, (0.327 * k, 0), 0.045, 6), "z", 0.044, 0.108, 0.018, 3), 0, BY, BZ) for k in SIDES], detail=1.2)
light_bar([((0.327 + 0.062 * i) * k, BY + 0.045 * j, BZ + 0.071, j) for k in SIDES for i in SIDES for j in SIDES], (0.112, 0.044))
ax, ay, az = 0.300, 0.480, 2.0240
part("aerial", "plastic_black", turned([(-0.010, 0), (-0.010, 0.026), (0.012, 0.020), (0.034, 0.008), (0.034, 0)], 14, "z", (ax, ay, az)), tube([(ax, ay, az + 0.02), (ax, ay + 0.04, az + 0.30), (ax, ay + 0.13, az + 0.62)], 0.0038, 6), detail=0.4)
part("roof_lamp", "plastic_plate", box(0.120, 0.220, 0.018, (0.150, 0.250, 1.9560), 0.004), detail=0.5)
heads = [mirror_head(0.718 * k, -0.560, 1.560, 0.140, 0.205) for k in SIDES]
part("mirrors", "trim_black", [a for a, _ in heads], [tube([x_(post(0.62), k), (0.650 * k, -0.590, 1.560), (0.700 * k, -0.590, 1.560)], 0.011, 8, 0.02) for k in SIDES])
part("mirror_glass", "chrome_mirror", [b for _, b in heads])
part("repeaters", "lamp_amber", [prism([(0.718 * k + 0.030 * k * a, 1.605 + 0.010 * b) for a, b in ((1.1, 0), (0.5, 1.2), (0.5, 0.5), (-1, 0.5), (-1, -0.5), (0.5, -0.5), (0.5, -1.2))], "y", -0.6475, -0.6430) for k in SIDES])

# --- Panel behind the seats, and the cargo box
bulk = fillet([(-0.625, 0.790), (0.625, 0.790), (0.625, 1.400), (0.500, 1.535), (-0.500, 1.535), (-0.625, 1.400)], segs=1)
panes = [rect(0.430, 0.270, (0.290 * k, 1.300), 0.030, 4) for k in SIDES]
part("bulkhead", "trim_black", cut(prism(bulk, "y", 0.592, 0.612), [prism(w, "y", 0.5, 0.7) for w in panes]), detail=1.4)
part("pane_rims", "metal_aluminium", [ring(offset(w, 0.012), 0.016, "y", 0.588, 0.616) for w in panes], detail=0.5)
part("pane_bars", "metal_black", [box(0.0055, 0.0055, 0.274, (0.290 * k - 0.1950 + 0.0390 * i, 0.599, 1.300)) for k in SIDES for i in range(11)], [box(0.434, 0.0055, 0.0055, (0.290 * k, 0.6050, 1.190 + 0.0440 * i)) for k in SIDES for i in range(6)], detail=0.4)
part("bulk_bolts", "metal_zinc", [cyl(0.0070, 0.008, "y", (x * k, 0.5870, z), 6) for k in SIDES for x, z in ((0.605, 0.850), (0.605, 1.120), (0.605, 1.380), (0.040, 0.850), (0.040, 1.300))], detail=0.4)
part("bulk_rim", "metal_aluminium", ring(offset(bulk, 0.003), 0.020, "y", 0.588, 0.616), detail=0.7)
L0_, L1_ = 0.625, 1.865
part("box", "trim_black", box(1.240, L1_ - L0_, 0.022, (0, (L0_ + L1_) / 2, BED)), [box(0.012, L1_ - L0_, 0.300, (0.622 * k, (L0_ + L1_) / 2, BED + 0.170)) for k in SIDES], box(1.240, 0.012, 0.300, (0, L1_ - 0.008, BED + 0.170)), detail=1.5)
bar = lambda a, b, s=0.024: box(*[abs(q - p) + s for p, q in zip(a, b)], tuple((p + q) / 2 for p, q in zip(a, b)), 0.003)  # noqa: E731
part("trim", "metal_aluminium", [bar((0.622 * k, L0_, BED + 0.325), (0.622 * k, L1_, BED + 0.325)) for k in SIDES], bar((-0.622, L1_ - 0.008, BED + 0.325), (0.622, L1_ - 0.008, BED + 0.325)), [bar((0.622 * k, y, BED + 0.010), (0.622 * k, y, BED + 0.320)) for k in SIDES for y in (L0_ + 0.012, (L0_ + L1_) / 2, L1_ - 0.010)], [bar((x, L1_ - 0.008, BED + 0.010), (x, L1_ - 0.008, BED + 0.320)) for x in (-0.20, 0.20)], detail=0.8)
part("trim_low", "metal_galvanised", [box(0.030, L1_ - L0_ + 0.010, 0.046, (0.624 * k, (L0_ + L1_) / 2, BED)) for k in SIDES], box(1.276, 0.030, 0.046, (0, L1_ - 0.006, BED)), detail=0.9)
part("side_tape", "reflect_orange", [box(0.0016, 0.110, 0.026, (0.6398 * k, L0_ + 0.14 + 0.235 * i, BED)) for k in SIDES for i in range(5)], detail=0.7)
part("tail_tape", "stripe_red_white", box(1.16, 0.0016, 0.032, (0, L1_ + 0.0095, BED)))
H0, H1, MID = BED + 0.018, BED + 0.314, (L0_ + L1_) / 2
part("box_skin", "carpaint_yellow", [prism([(L0_ + 0.022, H0), (L1_ - 0.022, H0), (L1_ - 0.022, H1), (L0_ + 0.022, H1)], "x", *sorted((0.6270 * k, 0.6294 * k))) for k in SIDES], box(1.200, 0.0024, H1 - H0, (0, L1_ - 0.0010, (H0 + H1) / 2)), detail=1.3)
STEP = (H1 - H0) / 3
part("checks", "carpaint_black", [box(0.0016, STEP - 0.0006, STEP - 0.0006, (0.6298 * k, MID + 0.0125 + STEP * (i + 0.5), H0 + STEP * (j + 0.5))) for k in SIDES for i in range(6) for j in range(3) if (i + j) % 2], detail=1.2)
part("signs", "plastic_plate", [prism(rect(0.530, 0.215, (L0_ + 0.314, BED + 0.166), 0.012), "x", *sorted((0.6290 * k, 0.6316 * k))) for k in SIDES], box(0.350, 0.0026, 0.170, (0, L1_ + 0.0012, BED + 0.166)), detail=1.2)
part("sign_rims", "plastic_gloss", [ring(rect(0.518, 0.203, (L0_ + 0.314, BED + 0.166), 0.008), 0.005, "x", *sorted((0.6312 * k, 0.6324 * k))) for k in SIDES], detail=0.5)
part("tail_signs", "stripe_red_white", [box(0.370, 0.0026, 0.215, (0.4060 * k, L1_ + 0.0012, BED + 0.166)) for k in SIDES], detail=1.2)
part("bearers", "metal_black", [box(0.060, 1.16, 0.050, (0.330 * k, 1.240, 0.768)) for k in SIDES], [box(1.16, 0.050, 0.030, (0, y, 0.778)) for y in (0.72, 1.24, 1.74)], detail=0.5)
part("latches", "metal_zinc", [box(0.026, 0.014, 0.070, (0.560 * k, L1_ + 0.006, BED + 0.250), 0.003) for k in SIDES], [cyl(0.008, 0.050, "x", (0.560 * k, L1_ + 0.014, BED + 0.270), 8) for k in SIDES], detail=0.5)
words = [move(rot(letters(text, tall), z=90 * k), 0.6322 * k, y, z) for k in SIDES for text, tall, y, z in (("AIRPORT", 0.078, L0_ + 0.314, BED + 0.208), ("OPERATIONS", 0.052, L0_ + 0.314, BED + 0.112))]
part("words", "plastic_gloss", words, [move(rot(letters("OP 14", 0.082), z=90 * k), 0.6208 * k, 0.700, 0.560) for k in SIDES], move(rot(letters("OP 14", 0.086), z=180), 0, L1_ + 0.0030, BED + 0.166), [move(rot(letters("OP 14", 0.046), z=a), 0, y, z) for a, y, z in ((0, -1.7488, 0.362), (180, 1.7560, 0.475))], detail=0.8)

# --- What it carries: a stack of cones, a tool box, a folded sign
C = BED + 0.011
places = [(-0.370, 1.560, 0.0, 4), (-0.370, 1.560, 0.060, -7), (-0.370, 1.560, 0.120, 10), (0.060, 1.585, 0.0, -12), (0.060, 1.585, 0.060, 3)]
cone = merged([turned([(0.028, 0), (0.028, 0.115), (0.440, 0.026), (0.450, 0.020), (0.450, 0)], 18, "z")])
part("cones", "plastic_orange", cone, at=[Matrix.Translation((x, y, C + h)) @ Matrix.Rotation(rad(a), 4, "Z") for x, y, h, a in places])
part("cone_feet", "plastic_orange", bevel(box(0.290, 0.290, 0.030, (0, 0, 0.0150)), (lambda p, d: abs(d.z) > 0.9, 0.04), (lambda p, d: True, 0.005), segs=1), at=[Matrix.Translation((x, y, C + h)) @ Matrix.Rotation(rad(a), 4, "Z") for x, y, h, a in places], detail=0.6)
slim = lambda a, d: (a, 0.115 - 0.216 * (a - 0.028) + d)  # noqa: E731
tops = [places[2], places[4]]
part("cone_tape", "reflect_white", turned([slim(0.220, -0.004), slim(0.220, 0.0025), slim(0.320, 0.0025), slim(0.320, -0.004)], 18, "z"), at=[Matrix.Translation((x, y, C + h)) @ Matrix.Rotation(rad(a), 4, "Z") for x, y, h, a in tops], detail=0.6)
part("tools", "paint_red", bevel(move(rot(box(0.460, 0.220, 0.200), 0, 0, 7), 0.300, 0.880, C + 0.100), (lambda p, d: True, 0.010), segs=2), detail=1.1)
part("tool_lid", "metal_black", bevel(move(rot(box(0.468, 0.228, 0.016), 0, 0, 7), 0.300, 0.880, C + 0.205), FINE, segs=1), move(rot(tube([(-0.090, 0, 0.205), (-0.085, 0, 0.250), (0.085, 0, 0.250), (0.090, 0, 0.205)], 0.009, 8, 0.02), 0, 0, 7), 0.300, 0.880, C), detail=0.7)
part("sand_bags", "fabric_sack", [bevel(move(rot(box(0.380, 0.230, 0.095), 0, 0, a), x, y, C + z), (lambda p, d: True, 0.040), segs=3) for x, y, z, a in ((-0.330, 0.900, 0.0475, 4), (-0.300, 0.910, 0.130, -9))], detail=0.9)

part("bin", "plastic_yellow", bevel(box(0.250, 0.250, 0.290, (0.440, 1.440, C + 0.145)), (lambda p, d: True, 0.016), segs=2), detail=1.0)
part("bin_lid", "plastic_black", bevel(box(0.266, 0.266, 0.030, (0.440, 1.440, C + 0.300)), (lambda p, d: True, 0.008), segs=2), box(0.070, 0.030, 0.018, (0.440, 1.580, C + 0.300), 0.004), detail=0.6)
part("bin_words", "plastic_gloss", move(rot(letters("FOD", 0.080), z=180), 0.440, 1.5655, C + 0.215), move(rot(letters("FOD", 0.080), z=-90), 0.3145, 1.440, C + 0.215), detail=0.7)
part("broom", "fabric_khaki", tube([(-0.115, 0.700, C + 0.050), (-0.115, 1.935, BED + 0.372)], 0.0125, 10), detail=0.6)
part("broom_head", "plastic_red", bevel(move(rot(box(0.300, 0.050, 0.045), 15), -0.115, 0.700, C + 0.058), (lambda p, d: True, 0.008), segs=1), detail=0.5)
part("bristles", "fabric_hair_black", move(rot(box(0.290, 0.040, 0.060, (0, 0, -0.040)), 15), -0.115, 0.700, C + 0.066), detail=0.6)
part("bottle", "paint_red", turned([(0, 0), (0, 0.044), (0.008, 0.050), (0.270, 0.050), (0.300, 0.036), (0.318, 0.018), (0.335, 0.018), (0.335, 0)], 22, "z", (0.545, 0.690, C)), detail=0.8)
part("bottle_things", "plastic_black", bevel(box(0.034, 0.044, 0.036, (0.545, 0.690, C + 0.345)), EDGE, segs=1), box(0.014, 0.085, 0.011, (0.545, 0.718, C + 0.368), 0.002), hose((0.545, 0.710, C + 0.340), (0.555, 0.752, C + 0.310), (0.555, 0.752, C + 0.190), (0.550, 0.745, C + 0.080), n=5, r=0.0080), move(frame(circle(0.0535, segs=20), circle(0.0495, segs=20), "z", C + 0.170, C + 0.192), 0.545, 0.690), detail=0.5)
# The chequered flag of a vehicle that works among aircraft
flags = flag(lambda u, v: (-0.596 + 0.040 * u * math.sin(6.0 * u + 1.2 * v), 1.820 - 0.440 * u + 0.03 * u * v, 1.500 + 0.420 * v - 0.050 * u ** 1.5), 4, 4)
part("flag_o", "fabric_orange", flags[0], sharp=60)
part("flag_w", "fabric_paper", flags[1], sharp=60)
part("staff", "metal_aluminium", cyl(0.0095, 1.150, "z", (-0.596, 1.829, 1.385), 10), ball(0.014, (-0.596, 1.829, 1.962), 10), detail=0.5)
part("staff_clips", "metal_black", [box(0.050, 0.034, 0.020, (-0.604, 1.829, z), 0.004) for z in (0.880, 1.080)], detail=0.4)
# Underneath: springs, dampers, motor, mud flaps, hitch
part("springs", "metal_black", [tube(curve([(0.400 * k, RA - 0.38 + 0.07 * i, 0.392 - 0.012 * i), (0.400 * k, RA, 0.338 - 0.011 * i), (0.400 * k, RA + 0.38 - 0.07 * i, 0.392 - 0.012 * i)], 6), 0.0230, 6, flat=0.22) for k in SIDES for i in range(3)], [box(0.070, 0.090, 0.030, (0.400 * k, RA, 0.330), 0.005) for k in SIDES], [move(torus(0.033, 0.0065, segs=14, sides=6), 0.440 * k, FA + 0.055, 0.330 + 0.021 * i) for k in SIDES for i in range(7)], [cyl(0.0250, 0.230, "z", (0.440 * k, FA + 0.050, 0.385), 12) for k in SIDES], detail=0.4)
part("motor", "metal_aluminium", turned([(0, 0), (0, 0.082), (0.012, 0.088), (0.180, 0.088), (0.200, 0.070), (0.200, 0)], 22, "y", (0.060, RA - 0.300, R)), [move(frame(circle(0.094, segs=22), circle(0.086, segs=22), "y", RA - 0.270 + 0.020 * i, RA - 0.264 + 0.020 * i), 0.060, 0, R) for i in range(7)], detail=0.4)
part("flaps", "rubber_seal", [box(0.200, 0.008, 0.190, (0.585 * k, RA + 0.392, 0.325)) for k in SIDES], detail=0.5)
part("hitch", "metal_black", box(0.060, 0.120, 0.050, (0, 1.765, 0.400), 0.005), cyl(0.010, 0.080, "z", (0, 1.805, 0.430), 10), ball(0.026, (0, 1.805, 0.482), 14), detail=0.5)
part("valves", "metal_zinc", cyl(0.0045, 0.040, "x", (0.080, 0.155, 0), 7), at=at, detail=0.4)
part("tread_plates", "metal_aluminium", [box(0.0030, 0.560, 0.074, (0.6245 * k, -0.110, 0.428)) for k in SIDES], [move(rot(box(0.0030, 0.030, 0.0075), 40 if (i + j) % 2 else -40), 0.6268 * k, -0.366 + 0.0267 * i, 0.4085 + 0.0195 * j) for k in SIDES for i in range(20) for j in range(3)], detail=0.8)
save()
