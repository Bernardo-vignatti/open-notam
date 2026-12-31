# texture: 4096
# Six-metre steel container used as the store and tool room of the site. Metres, Z up, its doors look to -Y.
# joined: hinges hinges, lock rods, walls frame, roof frame, doors frame, rods doors, rods brackets, brackets doors, brackets frame, castings frame, vents walls, hinges doors, hinges frame, handles rods, handles doors, timbers castings, timbers frame, seals doors, seals frame, floor frame, floor walls, step frame, brackets brackets, floor timbers, words walls, plate doors, lock handles, lock brackets, lock doors
from kit import *

W, L, H, Z = 1.219, 3.029, 2.591, 0.10    # half width, half length, height, timber below
if LOD:
    part("box", "paint_blue", box(2 * W, 2 * L, H, (0, 0, Z + H / 2)))
    if LOD == 2:
        part("doors", "paint_blue", [box(1.12, 0.03, 2.30, (0.57 * k, -L - 0.01, Z + 1.29)) for k in SIDES])
        part("rods", "metal_zinc", [box(0.035, 0.035, 2.4, (x * k, -L - 0.05, Z + 1.29)) for k in SIDES for x in (0.25, 0.85)])
        part("timbers", "wood_pine", [box(2.5, 0.15, 0.10, (0, y, 0.05)) for y in (-2.7, 2.7)])
        part("words", "reflect_white", [box(0.01, 1.7, 0.30, ((W + 0.002) * k, 0, Z + 1.75)) for k in SIDES])
    save()


def waved(a, b, deep, step):
    """The line of a corrugated sheet: flat, slope, flat, slope."""
    n, line = round((b - a) / step), []
    step = (b - a) / n
    for i in range(n):
        o = a + i * step
        line += [(o, 0), (o + 0.26 * step, 0), (o + 0.50 * step, -deep), (o + 0.76 * step, -deep)]
    return line + [(b, 0)]


sheet = lambda line, t: line + [(a, d - t) for a, d in line[::-1]]  # noqa: E731
side_line = sheet(waved(-L + 0.07, L - 0.07, 0.036, 0.278), 0.003)
part("walls", "paint_blue", [outwards(prism([((W - 0.012 + d) * k, y) for y, d in side_line], "z", Z + 0.16, Z + H - 0.06)) for k in SIDES], outwards(prism([(x, L - 0.014 + d) for x, d in sheet(waved(-W + 0.10, W - 0.10, 0.045, 0.25), 0.003)], "z", Z + 0.13, Z + H - 0.09)), detail=1.2)
part("roof", "paint_blue", outwards(prism([(y, Z + H - 0.016 + d) for y, d in sheet(waved(-L + 0.10, L - 0.10, 0.020, 0.209), 0.002)], "x", -W + 0.05, W - 0.05)), detail=0.9)
part("floor", "wood_plank", box(2 * W - 0.12, 2 * L - 0.18, 0.028, (0, 0.02, Z + 0.150)), detail=0.3)
beams = [bevel(box(0.10, 0.10, H - 0.30, ((W - 0.050) * k, (L - 0.050) * j, Z + H / 2)), (lambda p, d: True, 0.010), segs=2) for k in SIDES for j in SIDES]
beams += [box(0.060, 2 * L - 0.30, 0.060, ((W - 0.030) * k, 0, Z + H - 0.040), 0.006) for k in SIDES] + [box(0.050, 2 * L - 0.30, 0.160, ((W - 0.025) * k, 0, Z + 0.095), 0.006) for k in SIDES]
beams += [box(2 * W - 0.30, 0.080, 0.110, (0, (L - 0.045) * j, Z + H - 0.062), 0.006) for j in SIDES] + [box(2 * W - 0.30, 0.080, 0.150, (0, (L - 0.045) * j, Z + 0.085), 0.006) for j in SIDES]
beams += [box(2 * W - 0.08, 0.045, 0.12, (0, y, Z + 0.076)) for y in np.linspace(-2.6, 2.6, 9)]
part("frame", "paint_blue", beams)
casting = cut(box(0.162, 0.178, 0.118, (0, 0, 0), 0.010), cyl(0.030, 0.4, "x", segs=18), cyl(0.030, 0.4, "y", segs=18), box(0.062, 0.120, 0.4, r=0.028))
part("castings", "metal_black", [move(copy(casting), (W - 0.080) * k, (L - 0.088) * j, z) for k in SIDES for j in SIDES for z in (Z + 0.059, Z + H - 0.058)], detail=0.8)
# --- Doors: two leaves, pressed panels, seals, four locking rods
leaf, FRONT = [], -L + 0.030
for k in SIDES:
    plate = prism([(0.012 * k, Z + 0.175), (1.115 * k, Z + 0.175), (1.115 * k, Z + H - 0.130), (0.012 * k, Z + H - 0.130)], "y", FRONT - 0.018, FRONT + 0.026)
    pressed = [bevel(box(0.96, 0.05, 0.300, (0.563 * k, FRONT - 0.018 - 0.004, Z + 0.420 + 0.435 * i)), (lambda p, d: p.y > FRONT - 0.02, 0.020), segs=1) for i in range(5)]
    leaf.append(cut(outwards(plate), *[move(m, 0, -0.008, 0) for m in pressed]))
part("doors", "paint_blue", leaf, detail=1.4)
part("seals", "rubber_seal", [frame(rect(1.128, H - 0.292, (0.5635 * k, Z + H / 2 + 0.0215), 0.01), rect(1.090, H - 0.325, (0.5635 * k, Z + H / 2 + 0.0215), 0.01), "y", FRONT - 0.012, FRONT + 0.010) for k in SIDES], detail=0.5)
rods = [(x * k, k) for k in SIDES for x in (0.215, 0.860)]
OUT = FRONT - 0.052
part("rods", "metal_zinc", [cyl(0.0170, H - 0.17, "z", (x, OUT, Z + H / 2 + 0.005), 14) for x, _ in rods])
part("brackets", "metal_galvanised", [bevel(box(0.075, 0.052, 0.050, (x, FRONT - 0.040, z)), (lambda p, d: True, 0.006), segs=1) for x, _ in rods for z in (Z + 0.30, Z + 0.86, Z + 1.62, Z + 2.28)], [box(0.090, 0.055, 0.055, (x, FRONT - 0.045, z), 0.006) for x, _ in rods for z in (Z + 0.105, Z + H - 0.085)], detail=0.8)
part("handles", "metal_galvanised", [tube([(x, OUT, Z + 1.10 + 0.05 * (abs(x) > 0.5)), (x + 0.035 * s, OUT - 0.028, Z + 1.10 + 0.05 * (abs(x) > 0.5)), (x + 0.36 * s, OUT - 0.020, Z + 1.085 + 0.05 * (abs(x) > 0.5))], 0.0095, 10, 0.02, flat=1.5) for x, k in rods for s in [k if abs(x) < 0.5 else -k]], [box(0.05, 0.055, 0.075, (x + 0.27 * s, FRONT - 0.040, Z + 1.09 + 0.05 * (abs(x) > 0.5)), 0.006) for x, k in rods for s in [k if abs(x) < 0.5 else -k]])
part("hinges", "metal_black", [cyl(0.015, 0.13, "z", ((1.128) * k, FRONT - 0.026, z), 12) for k in SIDES for z in (Z + 0.36, Z + 0.96, Z + 1.56, Z + 2.16)] + [box(0.09, 0.012, 0.11, (1.100 * k, FRONT - 0.022, z)) for k in SIDES for z in (Z + 0.36, Z + 0.96, Z + 1.56, Z + 2.16)], detail=0.6)
part("lock", "metal_worn", [box(0.050, 0.024, 0.045, (0.40, OUT - 0.037, Z + 1.030), 0.006), tube([(0.385, OUT - 0.037, Z + 1.05), (0.385, OUT - 0.037, Z + 1.092), (0.415, OUT - 0.037, Z + 1.092), (0.415, OUT - 0.037, Z + 1.05)], 0.004, 8, 0.012)])
part("vents", "plastic_black", [bevel(box(0.022, 0.24, 0.095, ((W - 0.002) * k, y, Z + H - 0.22)), (lambda p, d: abs(p.x) > W, 0.008), segs=1) for k in SIDES for y in (-2.45, 2.45)])
# --- What it is for
panel = [prism(rect(1.72, 0.40, (0, Z + 1.62), 0.02), "x", (W - 0.012) * k, (W - 0.006) * k) for k in SIDES]
part("panel", "paint_white", panel)
part("words", "paint_decal", [move(rot(letters(t, h), z=90 * k), (W - 0.0055) * k, 0, Z + z) for k in SIDES for t, h, z in (("SITE STORE", 0.145, 1.675), ("AUTHORISED STAFF ONLY", 0.062, 1.515))], detail=0.8)
part("tape", "stripe_red_white", [box(0.004, 0.10, 1.10, ((W + 0.0005) * k, (L - 0.050) * j, Z + 1.0)) for k in SIDES for j in SIDES])
part("timbers", "wood_pine", [bevel(box(2.62, 0.17, 0.10, (0.03 * j, 2.93 * j, 0.05)), (lambda p, d: True, 0.006), segs=1) for j in SIDES])
save()
