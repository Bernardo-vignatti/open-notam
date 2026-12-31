# texture: 2048
# Arrow board on a trailer: 25 amber lamps, a sun panel on top, batteries in the box. Metres, Z up, the lamps look to -Y.
# joined: fenders fenders, fenders box, fenders lid, frame frame, frame axle, axle rim, axle tyre, axle hub, hub rim, mast frame, mast mast, mast board, mast panel_arms, board board, board hoods, box frame, box lid, lid latch, box latch, fenders frame, fenders axle, legs frame, legs legs, hitch frame, hitch hitch, panel panel_arms, panel_arms mast, tails tail_plate, tail_plate frame, words board, hoods lamps_off, hoods beacon, winch mast, winch winch, cable winch, cable mast, pads legs, tape board, lid lid, board panel_arms, tail_plate tail_plate, jack hitch, jack frame, jack jack, frame box, mast box, winch cable
from kit import *

BZ, BW, BH = 2.30, 1.22, 0.61     # middle of the board, half its width, half its height
R, TRACK = 0.31, 0.86
grid_ = [(x, z) for z in (-2, -1, 0, 1, 2) for x in range(-5, 6)]
ARROW = {(x, 0) for x in range(-5, 6, 2)} | {(-4, 1), (-4, -1), (-3, 2), (-3, -2)}
SPARE = {(4, 1), (4, -1), (3, 2), (3, -2)}  # the head of an arrow to the other side
at = lambda p: (p[0] * 0.205, BZ + p[1] * 0.215)  # noqa: E731
if LOD:
    part("board", "paint_dark", box(2 * BW, 0.07, 2 * BH, (0, 0.02, BZ)))
    part("beacon", "lamp_beacon", [box(0.13, 0.02, 0.13, (at(p)[0], -0.025, at(p)[1])) for p in sorted(ARROW)] if LOD == 2 else [box(1.9, 0.02, 0.12, (0, -0.025, BZ))])
    if LOD == 2:
        part("frame", "paint_orange", box(1.0, 1.9, 0.10, (0, 0.25, 0.46)), box(0.08, 1.4, 0.08, (0, -1.35 + 2.9, 0.46)), box(0.12, 0.12, 1.5, (0, 0.10, 1.15)), box(0.9, 0.55, 0.42, (0, 0.62, 0.74)), [box(0.26, 0.80, 0.03, (TRACK * k, 0.25, 0.68)) for k in SIDES], [box(0.06, 0.06, 0.45, (0.75 * k, y, 0.22)) for k in SIDES for y in (-0.60, 1.10)])
        part("tyres", "rubber_tyre", [cyl(R, 0.19, "x", (TRACK * k, 0.25, R), 12) for k in SIDES])
        part("panel", "glass_dark", move(rot(box(1.5, 0.66, 0.04), 18), 0, 0.10, BZ + BH + 0.22))
    else:
        part("frame", "paint_orange", box(1.0, 1.4, 0.45, (0, 0.35, 0.55)), box(0.12, 0.12, 1.4, (0, 0.10, 1.2)))
        part("tyres", "rubber_tyre", box(1.9, 0.55, 0.45, (0, 0.25, 0.225)))
    save()

# --- Trailer
beams = [bevel(box(0.07, 1.90, 0.09, (0.50 * k, 0.25, 0.465)), (lambda p, d: True, 0.007), segs=1) for k in SIDES] + [box(1.06, 0.07, 0.08, (0, y, 0.465), 0.006) for y in (-0.66, 0.13, 0.45, 1.16)]
beams += [tube([(0.47 * k, 1.17, 0.465), (0.05 * k, 1.98, 0.465)], 0.036, 12) for k in SIDES] + [bevel(box(0.08, 1.00, 0.08, (0, 1.90, 0.465)), (lambda p, d: True, 0.007), segs=1)]
beams += [box(1.62, 0.060, 0.060, (0, y, 0.465), 0.006) for y in (-0.60, 1.10)]
part("frame", "paint_orange", beams, detail=1.2)
part("hitch", "metal_black", bevel(box(0.075, 0.22, 0.075, (0, 2.48, 0.475)), (lambda p, d: True, 0.012), segs=2), cut(ball(0.052, (0, 2.60, 0.470), 18), box(0.2, 0.2, 0.1, (0, 2.60, 0.40))), box(0.030, 0.13, 0.018, (0, 2.50, 0.525), 0.005))
part("jack", "metal_zinc", cyl(0.028, 0.62, "z", (0.085, 1.98, 0.46), 16), cyl(0.036, 0.12, "z", (0.085, 1.98, 0.52), 16), tube([(0.085, 1.98, 0.774), (0.085, 1.93, 0.774), (0.085, 1.93, 0.86)], 0.008, 8), box(0.05, 0.05, 0.06, (0.055, 1.98, 0.465)), cyl(0.070, 0.045, "x", (0.085, 1.98, 0.071), 18, 0.01), cyl(0.012, 0.10, "x", (0.085, 1.98, 0.071), 10), [box(0.008, 0.030, 0.10, (0.085 + 0.032 * k, 1.98, 0.115)) for k in SIDES], box(0.075, 0.05, 0.010, (0.085, 1.98, 0.155)))
part("axle", "metal_black", box(1.60, 0.065, 0.065, (0, 0.25, R), 0.006), [box(0.055, 0.62, 0.022, (0.50 * k, 0.25, R + 0.045), 0.004) for k in SIDES], [box(0.055, 0.05, 0.10, (0.50 * k, 0.25 + 0.29 * j, R + 0.080)) for k in SIDES for j in SIDES], detail=0.6)
half = [(0.0, 0.308), (0.060, 0.306), (0.078, 0.298), (0.090, 0.275), (0.093, 0.245), (0.086, 0.205), (0.078, 0.192)]
spots = standing(TRACK, (0.25,), R)
part("tyre", "rubber_tyre", turned([(-x, r) for x, r in half[:0:-1]] + half, 38), [turned([(x - 0.004, 0.300), (x - 0.004, 0.3095), (x + 0.004, 0.3095), (x + 0.004, 0.300)], 38) for x in (-0.05, -0.025, 0, 0.025, 0.05)], at=spots)
part("rim", "metal_rim", turned([(-0.080, 0.196), (0.080, 0.196), (0.084, 0.205), (0.088, 0.200), (0.082, 0.184), (0.020, 0.172), (-0.080, 0.184)], 32), cut(turned([(0.020, 0), (0.034, 0), (0.034, 0.062), (0.048, 0.090), (0.040, 0.140), (0.024, 0.176), (0.014, 0.176), (0.028, 0.140), (0.036, 0.090), (0.020, 0.062)], 32), [cyl(0.016, 0.2, "x", (0, 0.125 * cos(a), 0.125 * sin(a)), 12) for a in range(0, 360, 45)]), at=spots)
part("hub", "metal_black", cyl(0.036, 0.05, "x", (0.046, 0, 0), 18, 0.008), cyl(0.030, 0.14, "x", (-0.03, 0, 0), 14), [cyl(0.010, 0.02, "x", (0.040, 0.052 * cos(a), 0.052 * sin(a)), 6) for a in range(0, 360, 72)], at=spots)
arc = lambda r: circle(r, (0.25, R), 14, 12, 168)  # noqa: E731
part("fenders", "paint_orange", [prism(arc(0.372) + arc(0.364)[::-1], "x", 0.745 * k, 0.985 * k) for k in SIDES], [prism(arc(0.374) + arc(0.352)[::-1], "x", 0.980 * k, 0.988 * k) for k in SIDES], [box(0.26, 0.05, 0.035, (0.63 * k, 0.25 + 0.17 * j, 0.485 + 0.145)) for k in SIDES for j in SIDES], [box(0.03, 0.05, 0.17, (0.515 * k, 0.25 + 0.17 * j, 0.572)) for k in SIDES for j in SIDES])
part("legs", "metal_galvanised", [box(0.045, 0.045, 0.62, (0.79 * k, y, 0.325), 0.004) for k in SIDES for y in (-0.60, 1.10)] + [box(0.066, 0.066, 0.13, (0.79 * k, y, 0.465), 0.005) for k in SIDES for y in (-0.60, 1.10)] + [tube([(0.822 * k, y, 0.480), (0.860 * k, y, 0.480), (0.860 * k, y, 0.520)], 0.006, 8) for k in SIDES for y in (-0.60, 1.10)])
part("pads", "metal_black", [bevel(box(0.16, 0.16, 0.018, (0.79 * k, y, 0.009)), (lambda p, d: True, 0.004), segs=1) for k in SIDES for y in (-0.60, 1.10)])
part("box", "paint_orange", bevel(box(0.97, 0.56, 0.40, (0, 0.64, 0.709)), (lambda p, d: True, 0.012), segs=2), detail=1.2)
part("lid", "paint_dark", bevel(box(1.00, 0.60, 0.045, (0, 0.64, 0.930)), (lambda p, d: True, 0.012), segs=2), [cyl(0.010, 0.12, "x", (0.28 * k, 0.350, 0.918), 10) for k in SIDES])
part("latch", "metal_zinc", [box(0.045, 0.014, 0.075, (0.28 * k, 0.927, 0.895), 0.004) for k in SIDES])
part("tail_plate", "paint_dark", [box(0.20, 0.018, 0.13, (0.66 * k, -0.685, 0.470), 0.004) for k in SIDES], [box(0.10, 0.04, 0.05, (0.55 * k, -0.670, 0.465)) for k in SIDES])
part("tails", "lamp_tail", [box(0.085, 0.014, 0.085, (0.70 * k, -0.698, 0.470), 0.005) for k in SIDES])
part("turn_r", "lamp_amber", [box(0.070, 0.014, 0.085, (0.612 * k, -0.698, 0.470), 0.005) for k in SIDES])
# --- Mast, winch, board
part("mast", "metal_galvanised", bevel(box(0.12, 0.12, 1.06, (0, 0.13, 1.035)), (lambda p, d: abs(d.z) > 0.9, 0.012), segs=2), bevel(box(0.090, 0.090, 1.50, (0, 0.13, 2.10)), (lambda p, d: abs(d.z) > 0.9, 0.010), segs=2), box(0.24, 0.24, 0.016, (0, 0.13, 0.511)), [prism([(0.13 + 0.06 * j, 0.523), (0.13 + 0.115 * j, 0.523), (0.13 + 0.06 * j, 0.70)], "x", -0.005, 0.005) for j in SIDES], [box(0.60, 0.040, 0.050, (0, 0.075, BZ + z), 0.005) for z in (-0.36, 0.36)])
part("winch", "metal_black", [box(0.008, 0.10, 0.12, (0.07 * k, 0.235, 1.20), 0.002) for k in SIDES], cyl(0.034, 0.14, "x", (0, 0.250, 1.20), 16), box(0.14, 0.02, 0.14, (0, 0.195, 1.20)), tube([(0.07, 0.250, 1.20), (0.105, 0.250, 1.20), (0.105, 0.250, 1.08), (0.185, 0.250, 1.08)], 0.008, 8, 0.012))
part("cable", "metal_zinc", tube([(0, 0.284, 1.20), (0, 0.196, 1.62)], 0.003, 6))
board = cut(bevel(box(2 * BW, 0.075, 2 * BH, (0, 0.017, BZ)), (lambda p, d: abs(d.y) > 0.9, 0.05), (lambda p, d: True, 0.008), segs=3), bevel(box(2 * BW - 0.05, 0.05, 2 * BH - 0.05, (0, -0.036, BZ)), (lambda p, d: abs(d.y) > 0.9, 0.035), segs=3))
part("board", "paint_dark", board, [box(0.04, 0.03, 1.10, (0.62 * k, 0.065, BZ), 0.004) for k in SIDES], detail=1.2)
lit, off = [at(p) for p in sorted(ARROW)], [at(p) for p in sorted(SPARE)]
bulb = lambda x, z: turned([(0, 0), (0, 0.062), (-0.014, 0.058), (-0.026, 0.040), (-0.031, 0)], 20, "y", (x, -0.012, z))  # noqa: E731
part("beacon", "lamp_beacon", [bulb(x, z) for x, z in lit])
part("lamps_off", "lamp_amber", [bulb(x, z) for x, z in off])
part("hoods", "plastic_black", [outwards(loft([[(x + q * cos(a), y, z + q * sin(a)) for q, line in ((0.074, np.linspace(-20, 200, 13)), (0.070, np.linspace(200, -20, 13))) for a in line] for y in (-0.010, -0.105)])) for x, z in lit + off], detail=0.7)
part("tape", "reflect_white", [box(0.05, 0.003, 0.80, ((BW - 0.055) * k, -0.0120, BZ)) for k in SIDES])
part("words", "paint_white", move(rot(letters("AB-03", 0.10), z=180), 0, 0.0555, BZ - 0.05))
tilt = Matrix.Translation((0, 0.13, BZ + BH + 0.25)) @ Matrix.Rotation(rad(18), 4, "X")
part("panel_arms", "metal_galvanised", [tube([(0.30 * k, 0.075, BZ + 0.36), (0.30 * k, 0.095, BZ + BH + 0.10), (0.30 * k, 0.13, BZ + BH + 0.235)], 0.016, 10) for k in SIDES], at=None)
laid = lambda m: (m.transform(tilt), m)[1]  # noqa: E731
part("panel", "metal_aluminium", laid(frame(rect(1.50, 0.68, (0, 0), 0.006), rect(1.44, 0.62, (0, 0), 0.004), "z", -0.018, 0.018)), laid(box(1.45, 0.63, 0.006, (0, 0, -0.008))))
part("cells", "plastic_gloss", laid(box(1.443, 0.623, 0.012, (0, 0, 0.004))))
part("cell_lines", "metal_aluminium", [laid(box(0.002, 0.62, 0.0014, (x, 0, 0.0105))) for x in np.linspace(-0.6, 0.6, 9)] + [laid(box(1.44, 0.002, 0.0014, (0, y, 0.0107))) for y in np.linspace(-0.207, 0.207, 3)], detail=0.3)
save()
