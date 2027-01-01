# texture: 2048
# Diesel generator of the 70 kVA class on a two-axle trailer, in a white silenced canopy: controls and sockets at the rear (-Y), radiator and drawbar at the front (+Y), a cable coiled behind it. Metres, Z up.
# standing apart: 5
# joined: exhaust exhaust, chassis chassis, chassis hitch, axles axles, axles hub, axles rim, axles tyre, hub rim, jack jack, fenders fenders, fenders chassis, filler tank, exhaust roof, eye eye, chain chain, chain hitch, chain chassis, legs legs, legs chassis, cable plug, cable cable, straps bottle, horn bottle, vents vents, flap exhaust, eye roof, tank chassis, handles canopy, axles chassis
from kit import *

R, TRACK, AXLES = 0.335, 0.80, (-0.52, 0.20)
Y0, Y1, W = -1.40, 1.30, 0.55      # the canopy, and half its width
BASE, LOW, TOP = 0.545, 0.800, 1.86  # top of the chassis, where the canopy starts, where its roof starts
MID = (Y0 + Y1) / 2
DOORS = ((-0.88, 0.86), (0.04, 0.86))  # middle and length, the same on both sides
VENT = (0.89, 0.60)
plan_ = rect(2 * W, Y1 - Y0, (0, MID), 0.09, 4)

if LOD:
    if LOD == 2:
        part("canopy", "paint_white", prism(rect(2 * W, Y1 - Y0, (0, MID), 0.09, 1), "z", LOW, 1.93), prism(rect(2 * W + 0.05, Y1 - Y0 + 0.05, (0, MID), 0.10, 1), "z", TOP, 1.90))
        part("dark", "paint_dark", box(1.06, 2.62, 0.26, (0, MID, 0.67)), box(0.95, 2.70, 0.11, (0, MID, 0.49)), [tube([(0.42 * k, 1.28, 0.49), (0.05 * k, 2.20, 0.49)], 0.045, 4) for k in SIDES], box(0.10, 0.60, 0.10, (0, 2.36, 0.49)), [box(0.28, 1.50, 0.03, (TRACK * k, -0.16, 0.745)) for k in SIDES], [box(0.06, 0.06, 0.5, (0.42 * k, -1.30, 0.25)) for k in SIDES], box(0.07, 0.07, 0.62, (0.10, 2.02, 0.34)))
        part("vents", "plastic_black", [box(0.006, VENT[1] - 0.06, 0.74, (k * (W + 0.002), VENT[0], 1.32)) for k in SIDES], box(0.72, 0.006, 0.78, (0, Y1 + 0.002, 1.36)), box(0.44, 0.006, 0.34, (-0.22, Y0 - 0.002, 1.54)), [box(0.006, 0.52, 0.26, (k * (W + 0.002), y, 1.06)) for k in SIDES for y, _ in DOORS])
        part("tyres", "rubber_tyre", [cyl(R, 0.205, "x", (TRACK * k, y, R), 12) for k in SIDES for y in AXLES])
        part("rims", "metal_rim", [cyl(0.19, 0.212, "x", (TRACK * k, y, R), 8) for k in SIDES for y in AXLES])
        part("exhaust", "metal_rusty", cyl(0.045, 0.16, "z", (0.28, 0.98, 1.99), 7))
        part("stripe", "reflect_orange", [box(0.004, 2.30, 0.07, (k * (W + 0.004), MID, 0.875)) for k in SIDES])
        part("tails", "lamp_tail", [box(0.16, 0.02, 0.09, (0.40 * k, -1.475, 0.49)) for k in SIDES])
        part("cable", "trim_cable_orange", torus(0.24, 0.045, (0.22, -1.86, 0.045), "z", 10, 4))
        part("bottle", "plastic_red", cyl(0.06, 0.42, "z", (-0.46, Y1 + 0.085, 1.10), 7))
    else:
        part("canopy", "paint_white", box(2 * W, Y1 - Y0, 1.13, (0, MID, 1.365)))
        part("dark", "paint_dark", box(1.8, 2.3, 0.72, (0, -0.15, 0.42)), box(0.12, 1.3, 0.12, (0, 1.95, 0.49)))
    save()

# --- Trailer: chassis, drawbar, axles, wheels
beams = [bevel(box(0.06, 2.74, 0.11, (0.44 * k, MID, 0.490)), (lambda p, d: True, 0.007), segs=1) for k in SIDES] + [box(0.90, 0.06, 0.10, (0, y, 0.490), 0.006, 1) for y in (-1.39, -0.88, 0.56, 1.29)]
beams += [tube([(0.43 * k, 1.26, 0.490), (0.055 * k, 2.20, 0.490)], 0.042, 12) for k in SIDES] + [bevel(box(0.09, 0.72, 0.09, (0, 2.30, 0.490)), (lambda p, d: True, 0.007), segs=1), box(0.40, 0.05, 0.06, (0, 1.80, 0.490), 0.006, 1)]
beams += [bevel(box(1.34, 0.055, 0.10, (0, -1.445, 0.490)), (lambda p, d: True, 0.007), segs=1)]
part("chassis", "paint_dark", beams, detail=1.0)
part("hitch", "metal_black", bevel(box(0.075, 0.20, 0.080, (0, 2.73, 0.500)), (lambda p, d: True, 0.012), segs=2), torus(0.055, 0.019, (0, 2.875, 0.500), "z", 24, 8), box(0.13, 0.04, 0.13, (0, 2.64, 0.495), 0.006, 1), [cyl(0.010, 0.03, "y", (0.045 * i, 2.668, 0.495 + 0.045 * j), 6) for i in SIDES for j in SIDES])
part("chain", "metal_zinc", [tube(curve([(0.050 * k, 2.44, 0.455), (0.085 * k, 2.52, 0.33), (0.075 * k, 2.66, 0.29), (0.050 * k, 2.77, 0.36), (0.042 * k, 2.79, 0.462)], 6), 0.010, 6) for k in SIDES], detail=0.5)
part("jack", "metal_zinc", cyl(0.030, 0.62, "z", (0.105, 2.02, 0.565), 16), cyl(0.040, 0.14, "z", (0.105, 2.02, 0.52), 16), cyl(0.021, 0.32, "z", (0.105, 2.02, 0.195), 14), box(0.06, 0.07, 0.10, (0.055, 2.02, 0.500), 0.005, 1), tube([(0.105, 2.02, 0.875), (0.105, 1.94, 0.875), (0.105, 1.94, 0.98)], 0.009, 8), cyl(0.085, 0.016, "z", (0.105, 2.02, 0.036), 20, 0.004))
part("axles", "metal_black", [box(1.50, 0.06, 0.06, (0, y, R), 0.006, 1) for y in AXLES], [box(0.055, 0.60, 0.020, (0.44 * k, y, R + 0.042), 0.004, 1) for k in SIDES for y in AXLES], [box(0.050, 0.05, 0.095, (0.44 * k, y + 0.27 * j, R + 0.092)) for k in SIDES for y in AXLES for j in SIDES], detail=0.5)
half = [(0.0, 0.334), (0.066, 0.332), (0.086, 0.322), (0.099, 0.296), (0.102, 0.262), (0.094, 0.216), (0.085, 0.202)]
spots = standing(TRACK, AXLES, R)
part("tyre", "rubber_tyre", turned([(-x, r) for x, r in half[:0:-1]] + half, 32), [turned([(x - 0.005, 0.325), (x - 0.005, 0.3355), (x + 0.005, 0.3355), (x + 0.005, 0.325)], 32) for x in (-0.056, -0.028, 0, 0.028, 0.056)], at=spots)
part("rim", "metal_rim", turned([(-0.086, 0.206), (0.086, 0.206), (0.090, 0.215), (0.095, 0.210), (0.088, 0.193), (0.022, 0.180), (-0.086, 0.193)], 28), cut(turned([(0.022, 0), (0.036, 0), (0.036, 0.066), (0.052, 0.096), (0.044, 0.146), (0.026, 0.184), (0.014, 0.184), (0.030, 0.142), (0.038, 0.096), (0.022, 0.066)], 32), [cyl(0.020, 0.2, "x", (0.03, 0.122 * cos(a), 0.122 * sin(a)), 10) for a in range(0, 360, 45)]), at=spots)
part("hub", "metal_black", cyl(0.038, 0.06, "x", (0.050, 0, 0), 16, 0.008), cyl(0.032, 0.14, "x", (-0.03, 0, 0), 12), [cyl(0.011, 0.022, "x", (0.042, 0.053 * cos(a), 0.053 * sin(a)), 6) for a in range(36, 396, 72)], at=spots)
long = lambda d: fillet([(-1.05 - d, 0.36), (-1.00 - d, 0.56, 0.14), (-0.70 - 0.5 * d, 0.735 + d, 0.18), (0.38 + 0.5 * d, 0.735 + d, 0.18), (0.68 + d, 0.56, 0.14), (0.73 + d, 0.36)], segs=5)  # noqa: E731
part("fenders", "paint_dark", [prism(long(0.010) + long(0.0)[::-1], "x", 0.685 * k, 0.935 * k) for k in SIDES], [prism(long(0.013) + long(-0.022)[::-1], "x", 0.930 * k, 0.942 * k) for k in SIDES], [box(0.27, 0.05, 0.030, (0.57 * k, y, 0.530), 0.004, 1) for k in SIDES for y in (-0.16, )], [box(0.03, 0.05, 0.215, (0.692 * k, -0.16, 0.630)) for k in SIDES])
part("legs", "metal_galvanised", [box(0.050, 0.050, 0.50, (0.56 * k, -1.505, 0.290), 0.004, 1) for k in SIDES], [box(0.072, 0.066, 0.12, (0.56 * k, -1.503, 0.490), 0.005, 1) for k in SIDES], [cyl(0.008, 0.10, "x", (0.56 * k, -1.505, 0.515), 8) for k in SIDES], [bevel(box(0.15, 0.15, 0.016, (0.56 * k, -1.505, 0.034)), (lambda p, d: True, 0.004), segs=1) for k in SIDES], detail=0.6)
part("boards", "wood_mat", [bevel(box(0.26, 0.26, 0.030, (0.56 * k, -1.505, 0.0125)), (lambda p, d: True, 0.005), segs=1) for k in SIDES], detail=0.6)
chock = lambda y, s: prism(fillet([(y, 0), (y + 0.20 * s, 0), (y + 0.20 * s, 0.14, 0.02), (y + 0.15 * s, 0.14, 0.03), (y + 0.02 * s, 0.022, 0.01)], segs=3), "x", -0.07, 0.07)  # noqa: E731
part("chocks", "plastic_yellow", [move(outwards(chock(AXLES[0] - 0.155, -1)), TRACK * k) for k in SIDES] + [move(outwards(chock(AXLES[1] + 0.155, 1)), TRACK * k) for k in SIDES], detail=0.6)
part("tails", "lamp_tail", [box(0.095, 0.016, 0.075, (0.335 * k, -1.478, 0.490), 0.006) for k in SIDES])
part("turn_r", "lamp_amber", [box(0.070, 0.016, 0.075, (0.245 * k, -1.478, 0.490), 0.006) for k in SIDES])
part("plate_r", "plastic_plate", box(0.34, 0.006, 0.10, (0, -1.4745, 0.490), 0.002))
part("plate_words", "paint_decal", move(letters("GE-02", 0.060), 0, -1.4785, 0.490))

# --- Fuel tank under the canopy, with pockets for a forklift
tank = bevel(box(1.04, 2.60, 0.262, (0, MID, 0.674)), (lambda p, d: abs(d.y) < 0.1 and abs(d.x) < 0.1, 0.05), (lambda p, d: True, 0.010), segs=2)
part("tank", "paint_dark", cut(tank, [box(0.16, 0.26, 0.10, (0.50 * k, 0.92, 0.625), 0.010, 1) for k in SIDES]), detail=0.9)
part("filler", "metal_zinc", cyl(0.048, 0.05, "x", (0.535, -1.16, 0.690), 22, 0.006), cyl(0.034, 0.03, "x", (0.565, -1.16, 0.690), 8, 0.004), box(0.012, 0.018, 0.085, (0.584, -1.16, 0.690), 0.003, 1))
part("fuel_mark", "plastic_yellow", box(0.003, 0.12, 0.05, (0.5215, -1.00, 0.690)))
part("fuel_words", "paint_decal", move(rot(letters("DIESEL", 0.022), z=90), 0.5240, -1.00, 0.690))

# --- Canopy: doors with louvres on both sides, the air out at the front, controls at the rear
body = pillow(plan_, "z", LOW + 0.005, TOP + 0.005, 0.008, 1)
tools = []
for k in SIDES:
    tools += [ring(rect(long_ - 0.02, 0.94, (y, 1.335), 0.035, 3), 0.006, "x", k * (W - 0.008), k * (W + 0.1)) for y, long_ in DOORS]
    tools += [box(0.10, 0.54, 0.28, (k * W, y, 1.06), 0.012, 1) for y, _ in DOORS] + [box(0.10, VENT[1] - 0.06, 0.76, (k * W, VENT[0], 1.33), 0.012, 1)]
    tools += [box(0.050, 0.15, 0.090, (k * W, y + 0.28 * s, 1.46), 0.012, 2) for (y, _), s in zip(DOORS, (1, -1))]
tools += [box(0.74, 0.10, 0.80, (0.06, Y1, 1.355), 0.012, 1)]
GLASS, OUT = (-0.235, 1.540, 0.48, 0.38), (-0.235, 1.090, 0.48, 0.34)  # the panel behind its window, the sockets under their hood
tools += [box(GLASS[2], 0.16, GLASS[3], (GLASS[0], Y0, GLASS[1]), 0.015, 2), box(OUT[2], 0.16, OUT[3], (OUT[0], Y0, OUT[1]), 0.015, 2), ring(rect(0.44, 0.94, (0.265, 1.335), 0.035, 3), 0.006, "y", Y0 - 0.1, Y0 + 0.008), box(0.15, 0.05, 0.09, (0.12, Y0, 1.46), 0.012, 2)]
part("canopy", "paint_white", cut(body, *tools), detail=1.3)
rows = [(TOP - 0.022, 0.006), (TOP - 0.018, 0.024), (TOP + 0.020, 0.026), (TOP + 0.050, 0.008), (TOP + 0.066, -0.040), (TOP + 0.076, -0.16)]
part("roof", "paint_white", outwards(loft([[(x, y, z) for x, y in rect(2 * (W + g), Y1 - Y0 + 2 * g, (0, MID), max(0.05, 0.09 + g), 4)] for z, g in rows])), detail=1.1)
slats = [move(rot(box(0.050, wide - 0.006, 0.005), 0, 36 * k), k * (W - 0.024), y, z0 + 0.036 * i) for k in SIDES for y, wide, z0, n in [(y, 0.54, 0.948, 7) for y, _ in DOORS] + [(VENT[0], VENT[1] - 0.06, 0.985, 20)] for i in range(n)]
slats += [move(rot(box(0.734, 0.050, 0.005), -36), 0.06, Y1 - 0.024, 0.990 + 0.036 * i) for i in range(21)]
part("vents", "paint_white", slats, [box(0.02, 0.012, 0.79, (0.06 + 0.18 * i, Y1 - 0.010, 1.355)) for i in (-1, 0, 1)], detail=0.7)
part("dark", "plastic_black", [box(0.004, 0.53, 0.27, (k * (W - 0.0475), y, 1.06)) for k in SIDES for y, _ in DOORS], [box(0.004, VENT[1] - 0.07, 0.75, (k * (W - 0.0475), VENT[0], 1.33)) for k in SIDES], box(0.73, 0.004, 0.79, (0.06, Y1 - 0.0475, 1.355)), detail=0.3)
part("handles", "plastic_black", [box(0.014, 0.130, 0.070, (k * (W - 0.012), y + 0.28 * s, 1.46), 0.006, 2) for k in SIDES for (y, _), s in zip(DOORS, (1, -1))], [box(0.016, 0.020, 0.030, (k * (W - 0.018), y + 0.28 * s + 0.03, 1.46)) for k in SIDES for (y, _), s in zip(DOORS, (1, -1))], box(0.130, 0.014, 0.070, (0.12, Y0 + 0.012, 1.46), 0.006, 2), box(0.020, 0.016, 0.030, (0.15, Y0 + 0.018, 1.46)))
part("hinges", "metal_zinc", [cyl(0.010, 0.09, "z", (k * (W + 0.006), y - s * 0.435, z), 10) for k in SIDES for (y, _), s in zip(DOORS, (1, -1)) for z in (1.02, 1.66)], [cyl(0.010, 0.09, "z", (0.492, Y0 - 0.006, z), 10) for z in (1.02, 1.66)])
part("stripe", "reflect_orange", [box(0.003, 2.36, 0.060, (k * (W + 0.0015), MID, 0.838)) for k in SIDES])
part("numbers", "paint_decal", [move(rot(letters("70 kVA", 0.12), z=90 * k), k * (W + 0.0012), 0.04, 1.665) for k in SIDES])
part("danger", "stripe_yellow_black", [box(0.003, 0.20, 0.045, (k * (W + 0.0015), -0.88, 1.70)) for k in SIDES], box(0.30, 0.003, 0.045, (0.265, Y0 - 0.0015, 1.70)))

# --- Controls behind a window, sockets and the cable
gx, gz, gw, gh = GLASS
part("panel", "paint_grey", box(gw - 0.006, 0.010, gh - 0.006, (gx, Y0 + 0.072, gz), 0.003, 1))
part("screen", "plastic_gloss", box(0.17, 0.008, 0.10, (gx - 0.09, Y0 + 0.064, gz + 0.075), 0.003, 1), [cyl(0.032, 0.014, "y", (gx + 0.07 + 0.085 * i, Y0 + 0.062, gz + 0.085), 20, 0.003) for i in (0, 1)])
part("screen_on", "lamp_white", box(0.145, 0.003, 0.070, (gx - 0.09, Y0 + 0.0595, gz + 0.080)))
part("buttons", "plastic_black", [cyl(0.011, 0.016, "y", (gx - 0.165 + 0.045 * i, Y0 + 0.061, gz - 0.030), 12) for i in range(5)], [cyl(0.018, 0.020, "y", (gx - 0.15 + 0.10 * i, Y0 + 0.059, gz - 0.115), 14, 0.003) for i in range(2)], [box(0.030, 0.020, 0.060, (gx + 0.085 + 0.045 * i, Y0 + 0.059, gz - 0.090), 0.004, 1) for i in range(3)])
part("window", "glass_clear", box(gw - 0.004, 0.005, gh - 0.004, (gx, Y0 + 0.016, gz), 0.002, 1))
part("window_rim", "rubber_seal", ring(rect(gw + 0.006, gh + 0.006, (gx, gz), 0.018, 3), 0.018, "y", Y0 + 0.008, Y0 + 0.024))
part("stop", "plastic_red", cyl(0.020, 0.020, "y", (0.035, Y0 - 0.008, 1.60), 16), cyl(0.032, 0.018, "y", (0.035, Y0 - 0.026, 1.60), 22, 0.006))
part("stop_ring", "plastic_yellow", cyl(0.046, 0.006, "y", (0.035, Y0 - 0.001, 1.60), 24))
ox, oz, ow, oh = OUT
part("out_panel", "paint_grey", box(ow - 0.006, 0.010, oh - 0.006, (ox, Y0 + 0.072, oz), 0.003, 1))
socket = lambda x, z, r, y=0.064: turned([(0, 0), (0, r), (-0.030, r), (-0.034, r * 0.9), (-0.034, r * 0.72), (-0.010, r * 0.68), (-0.010, 0)], 20, "y", (x, Y0 + y + 0.004, z))  # noqa: E731
FIVE = [(ox - 0.18 + 0.09 * i, oz + 0.095) for i in range(5)]
for name, look, which in (("lugs_r", "plastic_red", (0,)), ("lugs_b", "plastic_blue", (1, 4)), ("lugs_k", "plastic_black", (2, 3))):
    part(name, look, [socket(*FIVE[i], 0.026) for i in which])
part("sockets", "plastic_blue", [socket(ox - 0.15 + 0.15 * i, oz - 0.055, 0.042) for i in (0, 2)], [box(0.10, 0.008, 0.12, (ox - 0.15 + 0.15 * i, Y0 + 0.065, oz - 0.055), 0.003, 1) for i in (0, 2)])
part("socket_r", "plastic_red", socket(ox, oz - 0.055, 0.042), box(0.10, 0.008, 0.12, (ox, Y0 + 0.065, oz - 0.055), 0.003, 1))
part("hood", "plastic_black", outwards(loft([[(ox - ow / 2 - 0.01, y, z), (ox + ow / 2 + 0.01, y, z), (ox + ow / 2 + 0.01, y, z + 0.008), (ox - ow / 2 - 0.01, y, z + 0.008)] for y, z in ((Y0 + 0.004, oz + oh / 2 + 0.014), (Y0 - 0.10, oz + oh / 2 - 0.016))])))
px, pz = ox, oz - 0.055
part("plug", "plastic_red", turned([(0, 0), (0, 0.027), (-0.05, 0.030), (-0.055, 0.036), (-0.065, 0.036), (-0.070, 0.028), (-0.120, 0.020), (-0.125, 0)], 20, "y", (px, Y0 + 0.058, pz)), turned([(0, 0), (0, 0.040), (0.012, 0.044), (0.09, 0.040), (0.15, 0.022), (0.155, 0)], 18, "x", (-0.145, -1.875, 0.046)))
CX, CY = 0.22, -1.86
drop = [(px, Y0 - 0.055, pz), (px, Y0 - 0.16, pz - 0.05), (px + 0.03, Y0 - 0.20, pz - 0.30), (px + 0.08, Y0 - 0.20, 0.30), (px + 0.20, Y0 - 0.205, 0.06), (0.05, -1.645, 0.016)]
coil = [(CX + (0.215 + 0.012 * sin(a * 0.37)) * cos(a), CY + (0.215 + 0.012 * sin(a * 0.37)) * sin(a), 0.016 + 0.024 * (a - 120) / 360) for a in range(150, 150 + 360 * 4, 24)]
part("cable", "trim_cable_orange", tube(curve(drop + coil[:1], 5)[:-1] + coil, 0.0125, 7), detail=0.6)

# --- On the roof: lifting eye, exhaust with its flap. At the front: a fire extinguisher
part("eye", "metal_zinc", tube([(0, MID - 0.10, TOP + 0.070), (0, MID - 0.10, TOP + 0.150), (0, MID + 0.10, TOP + 0.150), (0, MID + 0.10, TOP + 0.070)], 0.014, 10, 0.06), box(0.16, 0.34, 0.012, (0, MID, TOP + 0.080), 0.004, 1), [cyl(0.011, 0.02, "z", (0.055 * i, MID + 0.145 * j, TOP + 0.090), 6) for i in SIDES for j in SIDES])
part("exhaust", "metal_rusty", pipe(0.045, 0.040, 0.17, "z", (0.28, 0.98, TOP + 0.145), 20), cyl(0.085, 0.010, "z", (0.28, 0.98, TOP + 0.080), 22))
part("flap", "metal_rusty", move(rot(cyl(0.050, 0.006, "z", (0, -0.055, 0), 20), -38), 0.28, 0.98 + 0.050, TOP + 0.235), box(0.03, 0.022, 0.028, (0.28, 0.98 + 0.052, TOP + 0.225)))
part("roof_cap", "plastic_black", cyl(0.065, 0.020, "z", (-0.20, 0.95, TOP + 0.082), 22, 0.005), box(0.020, 0.100, 0.014, (-0.20, 0.95, TOP + 0.097), 0.004, 1))
ex, ey = -0.455, Y1 + 0.085
part("bottle", "plastic_red", turned([(0.90, 0), (0.90, 0.055), (0.91, 0.063), (1.28, 0.063), (1.32, 0.050), (1.345, 0.020), (1.37, 0.018), (1.37, 0)], 22, "z", (ex, ey, 0)))
part("straps", "metal_black", [pipe(0.067, 0.061, 0.022, "z", (ex, ey, z), 22) for z in (1.00, 1.20)], [box(0.06, 0.028, 0.022, (ex, Y1 + 0.010, z)) for z in (1.00, 1.20)], box(0.09, 0.012, 0.016, (ex, ey, 1.377), 0.003, 1), box(0.02, 0.09, 0.014, (ex, ey - 0.02, 1.392), 0.003, 1))
part("horn", "plastic_black", tube(curve([(ex + 0.03, ey + 0.005, 1.375), (ex + 0.085, ey + 0.012, 1.33), (ex + 0.092, ey + 0.012, 1.18), (ex + 0.080, ey + 0.008, 1.02)], 5), 0.009, 7), turned([(0, 0), (0, 0.011), (-0.10, 0.018), (-0.105, 0)], 12, "z", (ex + 0.080, ey + 0.008, 1.03)))
save()
