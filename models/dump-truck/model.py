# texture: 4096
# Construction tipper, 6x4, day cab over the engine, with a heap of rubble. Metres, Z up, it drives to -Y.
# joined: tread tyre, lamp_cover lamp_box, lamp_back lamp_box, frame frame, wheel wheel, disc disc, mirrors mirrors, fenders cab, dash wheel, door_bars panes, frame ram_foot, frame drum_r, frame drum, drum_r rim_in, stones stones, stones load, mirror_arms visor, springs springs, silencer silencer_arms, side_guard_arms side_guard_arms
from shape import *

W = 1.22                       # half width of the straight cab
AXLES = (-2.35, 1.35, 2.72)
R = 0.535


def how(x, y, z):
    a = np.abs(x) / W
    k = table(z, (0.40, 0.99), (0.98, 0.995), (1.20, 1.0), (1.66, 1.004), (1.72, 0.996), (1.80, 0.988), (2.30, 0.972), (2.75, 0.945), (3.00, 0.92)) * (1 - 0.03 * smooth(y, -2.7, -3.7))
    bow = 0.15 * a ** 2.6 * smooth(y, -2.75, -3.60)
    crown = 0.045 * a ** 2 * smooth(z, 2.55, 2.90)
    return x * k, y + bow, z - crown


bend = Bend(how, x=[0] + [k * v for k in SIDES for v in (0.25, 0.5, 0.72, 0.90, 1.02, 1.12)], y=steps(-3.60, -2.75, 0.14), z=[0.98, 1.2, 1.45, 1.60, 1.66, 1.70, 1.74, 1.80, 2.05, 2.30, 2.55, 2.68, 2.80, 2.90])
wheels = [(k, w) for k in SIDES for w in AXLES]
arch = [cyl(0.625, 0.60, "x", (1.10 * k, AXLES[0], R), 44) for k in SIDES]
GLASS = ((-3.645, 1.745), (-3.44, 2.70))  # windscreen, bottom and top
roof = curve([(-3.24, 2.895), (-2.9, 2.945), (-2.4, 2.965), (-1.80, 2.945)], 3)
side = [(-3.60, 0.95, 0.06), (-3.66, 1.25, 0.2), (*GLASS[0], 0.1), (*GLASS[1], 0.25), (roof[0][0], roof[0][1], 0.12), *roof[1:-1], (-1.70, 2.94, 0.10), (-1.70, 1.00, 0.06)]
nose = prism(fillet([(-W, -3.70, 0.24), (W, -3.70, 0.24), (W, -1.70, 0.07), (-W, -1.70, 0.07)], segs=7), "z", 0.3, 3.2)

# --- From far away: the same curves, with few points
if LOD:
    near = LOD == 2
    rough = Bend(how, x=[0, -0.6, 0.6, -1.0, 1.0] if near else [], y=[-3.3, -2.75] if near else [], z=[1.7, 2.3, 2.75] if near else [1.75])
    outline = [(-3.60, 0.98), (-3.66, 1.30), (-3.645, 1.745), (-3.44, 2.70), (-3.24, 2.90), (-1.76, 2.95), (-1.70, 2.88), (-1.70, 1.02)]
    hull = [(-0.86, 1.20), (0.86, 1.20), (1.16, 1.50), (1.23, 2.46), (-1.23, 2.46), (-1.16, 1.50)]
    if near:
        cab = bevel(prism(outline, "x", -W, W), (lambda p, d: p.y < -3.5 and abs(d.z) > 0.9 and abs(p.x) > W - 0.01, 0.16), (lambda p, d: abs(p.x) > W - 0.01 and p.z > 1.7 and abs(d.x) < 0.1, 0.05), segs=2)
        part("cab", "carpaint_white", rough(cut(cab, *[cyl(0.62, 0.60, "x", (1.10 * k, AXLES[0], R), 14) for k in SIDES])))
        part("windows", "glass_dark", rough([on_slope([(-1.05, 0.06), (1.05, 0.06), (1.04, 0.92), (-1.04, 0.92)], *GLASS, -0.02, 0.004)] + [prism([(-3.24, 1.73), (-2.36, 1.80), (-2.36, 2.65), (-3.07, 2.65)], "x", k * 1.20, k * 1.224) for k in SIDES]))
        part("black", "plastic_black", rough([prism([(-0.80, 1.04), (0.80, 1.04), (0.92, 1.46), (-0.92, 1.46)], "y", -3.67, -3.60), box(2.1, 0.26, 0.05, (0, -3.50, 2.81))] + [box(0.32, 0.42, 0.58, (1.06 * k, -3.20, 0.69)) for k in SIDES] + [prism(circle(0.68, (AXLES[0], R), 9, 0, 165), "x", k * 0.95, k * 1.25) for k in SIDES]),
             [box(0.21, 0.11, 0.68, (1.44 * k, -3.27, 2.27)) for k in SIDES], [box(0.55, 0.64, 0.55, (-0.95, -1.12, 0.76)), box(0.25, 0.70, 0.52, (-0.86, -0.28, 0.76)), box(0.24, 0.20, 1.75, (0.86, -1.53, 2.05))])
        part("bumper", "paint_grey", rough(common(prism([(-3.40, 0.40), (-3.68, 0.40), (-3.765, 0.54), (-3.765, 0.88), (-3.70, 0.985), (-3.40, 0.985)], "x", -1.245, 1.245), prism(fillet([(-1.245, -3.80, 0.30), (1.245, -3.80, 0.30), (1.245, -3.0), (-1.245, -3.0)], segs=2), "z", 0.3, 1.1))))
        part("heads", "lamp_far", rough([box(0.40, 0.05, 0.20, (0.87 * k, -3.755, 0.75)) for k in SIDES]))
        part("frame", "metal_black", [box(0.94, 7.4, 0.27, (0, 0.28, 0.90)), box(2.36, 0.10, 0.13, (0, 4.03, 0.56)), box(0.94, 5.2, 0.16, (0, 1.40, 1.12))] + [outwards(mesh([(k * x, y + d, z) for x in (0.64, 1.235) for d, z in ((-0.55, 0.75), (-0.35, 1.02), (0, 1.13), (0.35, 1.02), (0.55, 0.75))], [(i, i + 1, i + 6, i + 5) for i in range(4)] + [(0, 5, 9, 4), (0, 1, 2, 3, 4), (5, 6, 7, 8, 9)])) for k in SIDES for y in AXLES[1:]] + [box(0.58, 0.014, 0.52, (0.93 * k, 3.345, 0.56)) for k in SIDES])
        part("tank", "metal_aluminium", prism(rect(0.62, 0.60, (0.93, 0.74), 0.12, 1), "y", -1.45, -0.10), box(0.17, 0.17, 1.2, (-0.60, -1.55, 2.12)))
        inner = [(-0.84, 1.24), (0.84, 1.24), (1.11, 1.52), (1.16, 2.60), (-1.16, 2.60), (-1.11, 1.52)]
        part("body", "paint_orange", cut(prism(hull, "y", -1.26, 4.20), prism(inner, "y", -1.20, 4.13)), [prism([(k * 0.86, 1.14), (k * 0.92, 1.14), (k * 1.215, 1.475), (k * 1.262, 2.40), (k * 1.18, 2.40), (k * 1.13, 1.50)], "y", y - 0.06, y + 0.06) for k in SIDES for y in (-1.10, -0.28, 0.54, 1.36, 2.18, 3.00, 3.82)],
             [box(0.12, 5.35, 0.12, (1.215 * k, 1.44, 2.42)) for k in SIDES], prism([(-1.26, 2.40), (-1.32, 3.02), (-1.96, 3.13), (-1.955, 3.18), (-1.26, 3.05), (-1.20, 2.40)], "x", -1.18, 1.18))
        part("load", "earth_rubble", outwards(loft([[(x, y, z) for x, z in ((-1.14, 1.9), (-1.14, 2.10 + 0.0 * h), (-0.75, 2.15 + 0.62 * h), (0, 2.15 + 0.68 * h), (0.75, 2.12 + 0.60 * h), (1.14, 2.10), (1.14, 1.9))] for y, h in ((-1.19, 0.15), (-0.2, 0.75), (0.9, 1.0), (2.2, 0.95), (3.2, 0.6), (4.10, 0.1))])))
        part("tails", "lamp_tail", [box(0.55, 0.03, 0.145, (0.80 * k, 4.045, 0.865)) for k in SIDES])
        part("tyres", "rubber_tyre", [cyl(R, 0.31 if w < 0 else 0.62, "x", ((1.065 if w < 0 else 0.91) * k, w, R), 12) for k, w in wheels])
        part("rims", "metal_rim", [cyl(0.285, 0.316, "x", (1.065 * k, w, R), 8) for k, w in wheels])
        part("beacon", "lamp_beacon", [cyl(0.066, 0.17, "z", (0.72 * k, -2.05, 3.02), 7) for k in SIDES])
    else:
        part("cab", "carpaint_white", rough(prism([(-3.72, 0.45), (-3.62, 1.75), (-1.70, 1.75), (-1.70, 0.95)], "x", -W, W)))
        part("top", "glass_far", rough(prism([(-3.62, 1.75), (-3.36, 2.90), (-1.70, 2.93), (-1.70, 1.75)], "x", -W, W)))
        part("body", "paint_orange", outwards(loft([[(x, y, z) for x, z in ((-0.9, 1.15), (0.9, 1.15), (1.25, 2.46), (-1.25, 2.46))] for y in (-1.25, 4.15)])))
        part("load", "earth_rubble", prism([(-1.0, 2.44), (0.4, 2.76), (2.4, 2.76), (3.9, 2.44)], "x", -0.95, 0.95))
        part("tyres", "rubber_tyre", box(2.44, 6.05, 0.80, (0, 0.185, 0.40)))
        part("beacon", "lamp_beacon", box(1.55, 0.13, 0.16, (0, -2.05, 3.02)))
    save()

# --- Cab
shell = common(pillow(fillet(side, segs=5), "x", -W, W, 0.055, 4), nose)
solid = copy(shell)
room = [(-3.56, 1.16), (-3.585, 1.72), (-3.36, 2.72), (-3.20, 2.84), (-1.76, 2.88), (-1.76, 1.16)]
cabin = prism(room, "x", -W + 0.06, W - 0.06)
door = fillet([(-3.395, 1.02, 0.03), (-3.02, 1.02, 0.03), (-2.86, 1.205, 0.12), (-2.262, 1.205, 0.03), (-2.262, 2.76, 0.05), (-3.16, 2.76, 0.10), (-3.36, 1.86, 0.2), (-3.395, 1.66, 0.2)], segs=4)
pane = fillet([(-3.255, 1.715, 0.05), (-3.02, 1.715, 0.06), (-2.90, 1.815, 0.08), (-2.345, 1.815, 0.04), (-2.345, 2.665, 0.05), (-3.085, 2.665, 0.07)], segs=4)
screen = fillet([(-1.075, 0.045, 0.06), (1.075, 0.045, 0.06), (1.065, 0.945, 0.08), (-1.065, 0.945, 0.08)], segs=5)
window = rect(1.50, 0.62, (0, 2.34), 0.08)
grille = fillet([(-0.80, 1.03, 0.04), (0.80, 1.03, 0.04), (0.93, 1.47, 0.05), (-0.93, 1.47, 0.05)])
slot = fillet([(-0.62, 1.565, 0.015), (0.62, 1.565, 0.015), (0.65, 1.635, 0.015), (-0.65, 1.635, 0.015)])
gaps = [ring(offset(door, 0.0035), 0.007, "x", k * 1.19, k * 1.3) for k in SIDES]
gaps += [box(2.02, 0.10, 0.007, (0, -3.66, 1.505)), box(2.02, 0.10, 0.007, (0, -3.66, 1.70))] + [box(0.007, 0.12, 0.76, (1.01 * k, -3.66, 1.32)) for k in SIDES]
handle = (-2.42, 1.56)
shell = cut(shell, cabin, *arch, on_slope(screen, *GLASS, -0.14, 0.06), prism(window, "y", -1.9, -1.6), [prism(pane, "x", k * 1.0, k * 1.4) for k in SIDES], *gaps, prism(grille, "y", -3.9, -3.58), prism(slot, "y", -3.9, -3.60),
            [ball(1, (k * 1.245, *handle), 20, (0.05, 0.12, 0.05)) for k in SIDES], box(0.96, 3, 0.4, (0, -2.4, 0.98)))
part("cab", "carpaint_white", bend(lined(shell, offset(room, 0.006), W - 0.05)), detail=2.0)
part("panes", "glass_clear", bend([on_slope(offset(screen, -0.03), *GLASS, -0.010, -0.004), prism(offset(window, -0.02), "y", -1.712, -1.707)] + [prism(offset(pane, -0.012), "x", k * 1.202, k * 1.208) for k in SIDES]), wipe=[(*bend.point(x, *GLASS[0]), 0.78) for x in (0.72, -0.10)])
part("seals", "rubber_seal", bend([on_slope((offset(screen, 0.001), offset(screen, -0.055)), *GLASS, -0.022, -0.003), frame(offset(window, 0.001), offset(window, -0.03), "y", -1.722, -1.696)] + [ring(offset(pane, 0.001), 0.022, "x", k * 1.188, k * 1.216) for k in SIDES]), detail=0.6)
part("door_bars", "plastic_gloss", bend([prism(fillet([(-3.028, 1.80), (-3.000, 1.80), (-3.000, 2.65), (-3.028, 2.65)]), "x", k * 1.196, k * 1.213) for k in SIDES]))
part("grille_box", "plastic_black", bend(prism(offset(grille, 0.001), "y", -3.600, -3.578)), detail=0.4)
inside = prism(offset(grille, -0.004), "y", -3.8, -3.5)
part("grille", "plastic_gloss", bend([common(bevel(box(2.1, 0.050, 0.044, (0, -3.632, z)), (lambda p, d: True, 0.011), segs=2), inside) for z in (1.095, 1.170, 1.245, 1.320, 1.395)]))
part("grille_mesh", "plastic_black", bend([common(m, inside) for m in [box(0.007, 0.012, 0.5, (0.080 * i, -3.606, 1.25)) for i in range(-11, 12)] + [box(2.1, 0.010, 0.007, (0, -3.604, 1.06 + 0.055 * i)) for i in range(8)]]), detail=0.4)
part("grille_rim", "metal_aluminium", bend(ring(offset(grille, 0.004), 0.022, "y", -3.672, -3.630)))
part("slot", "plastic_black", bend([prism(offset(slot, 0.001), "y", -3.622, -3.598), common(box(2, 0.03, 0.012, (0, -3.632, 1.60)), prism(slot, "y", -3.8, -3.5))]), detail=0.6)
part("visor", "plastic_gloss", bend(outwards(loft([[(x, y + d, z) for x in np.linspace(-1.08, 1.08, 9) for d in (0,)] + [(x, y + e, z - 0.012) for x in np.linspace(1.08, -1.08, 9) for e in (0.004,)] for y, z in ((-3.36, 2.865), (-3.50, 2.835), (-3.62, 2.775), (-3.66, 2.735))])), fine=False))
part("visor_arms", "metal_black", bend([box(0.03, 0.13, 0.05, (0.95 * k, -3.43, 2.80)) for k in SIDES] + [box(0.03, 0.13, 0.05, (0.32 * k, -3.43, 2.80)) for k in SIDES], fine=False), detail=0.4)
part("markers", "lamp_amber", bend([box(0.11, 0.05, 0.034, (x, -3.18, 2.925), 0.010) for x in (-0.80, -0.27, 0.27, 0.80)], fine=False))
wiper = []
for x0, x1, x2 in ((0.72, 0.42, -0.05), (-0.10, -0.40, -0.90)):
    t = Vector((0, GLASS[1][0] - GLASS[0][0], GLASS[1][1] - GLASS[0][1])).normalized()
    at = lambda x, s, h: bend.point(x, GLASS[0][0] + t.y * s - t.z * h, GLASS[0][1] + t.z * s + t.y * h)  # noqa: E731
    wiper += [cyl(0.018, 0.05, "y", at(x0, -0.015, 0.012), 12), tube([at(x0, -0.015, 0.030), at(x0, 0.05, 0.034), at(x1, 0.20, 0.020)], 0.008, 8), tube([at(x1 + (x2 - x1) * q + 0.36 * (1 - q), 0.13 + 0.14 * q, 0.004) for q in np.linspace(-0.1, 1, 7)], 0.008, 6)]
part("wipers", "plastic_black", wiper)
part("handles", "plastic_black", bend([bevel(box(0.022, 0.23, 0.040, (k * 1.232, *handle)), (lambda p, d: True, 0.010), segs=2) for k in SIDES] + [box(0.03, 0.026, 0.030, (k * 1.212, handle[0] + 0.095 * j, handle[1])) for k in SIDES for j in SIDES], fine=False))
part("grabs", "plastic_black", bend([tube([(k * 1.21, -2.17, 1.42), (k * 1.275, -2.17, 1.47), (k * 1.275, -2.17, 2.32), (k * 1.21, -2.17, 2.37)], 0.015, 10, 0.05) for k in SIDES], fine=False))
part("vents", "plastic_black", bend([box(0.012, 0.26, 0.36, (k * 1.220, -1.94, 1.30), 0.005) for k in SIDES] + [box(0.022, 0.24, 0.012, (k * 1.226, -1.94, 1.16 + 0.04 * i)) for k in SIDES for i in range(8)], fine=False))

# --- Bumper of three steel pieces, with the lamps let into the corners
bumper_side = fillet([(-3.36, 0.40, 0.05), (-3.68, 0.41, 0.06), (-3.765, 0.54, 0.06), (-3.765, 0.86, 0.04), (-3.70, 0.985, 0.04), (-3.36, 0.985, 0.04)], segs=4)
bumper = common(pillow(bumper_side, "x", -1.245, 1.245, 0.035, 4), prism(fillet([(-1.245, -3.80, 0.30), (1.245, -3.80, 0.30), (1.245, -3.0), (-1.245, -3.0)], segs=9), "z", 0.3, 1.1))
whole = copy(bumper)
lamp = fillet([(0.665, 0.635, 0.03), (1.30, 0.635), (1.30, 0.865), (0.72, 0.865, 0.03)], segs=3)
lamp_side = fillet([(-3.95, 0.60), (-3.52, 0.60), (-3.455, 0.88, 0.03), (-3.95, 0.88)], segs=3)
fog = rect(0.20, 0.085, (0.83, 0.535), 0.02)
plate = rect(0.56, 0.16, (0, 0.735), 0.015)
part("bumper", "paint_grey", bend(cut(bumper, box(1.7, 0.5, 0.7, (0, -3.36, 0.70)), both(common(prism(lamp, "y", -3.95, -3.3), prism(lamp_side, "x", 0.5, 1.4))), both(prism(fog, "y", -3.9, -3.69)), prism(plate, "y", -3.9, -3.755), prism(rect(0.84, 0.09, (0, 0.505), 0.02), "y", -3.9, -3.60),
     [box(0.008, 0.16, 0.9, (0.60 * k, -3.78, 0.7)) for k in SIDES], [cyl(0.035, 0.1, "y", (0.51 * k, -3.76, 0.73), 20) for k in SIDES])), detail=1.4)
part("bumper_step", "metal_galvanised", bend([box(0.90, 0.10, 0.012, (0, -3.70, 0.473))] + [box(0.86, 0.008, 0.008, (0, -3.735 + 0.022 * i, 0.482)) for i in range(4)]))
part("tow", "metal_zinc", bend([cyl(0.026, 0.09, "y", (0.51 * k, -3.735, 0.73), 16) for k in SIDES], fine=False))
part("bumper_bolts", "metal_zinc", bend([cyl(0.013, 0.016, "y", (x * k, -3.770, z), 6) for k in SIDES for x in (0.545, 0.645) for z in (0.60, 0.84)], fine=False))
part("plate_f", "plastic_plate", bend(box(0.42, 0.010, 0.125, (0, -3.760, 0.735), 0.003)))
lens = common(copy(whole), prism(lamp, "y", -3.95, -3.3), prism(lamp_side, "x", 0.5, 1.4))
lamps = ((0.800, 0.755, 0.068), (0.965, 0.755, 0.068))
hollow = cut(common(prism(offset(lamp, -0.010), "y", -3.95, -3.0), prism(offset(lamp_side, -0.010), "x", 0.4, 1.4)), box(2.26, 1, 1, (0, -3.14, 0.8)))
part("lamp_box", "plastic_gloss", bend(both(cut(lens, hollow))), detail=1.8)
part("lamp_back", "plastic_black", bend(both(cut(common(prism(offset(lamp, -0.010), "y", -3.675, -3.638), box(0.46, 2, 1, (0.86, -3.6, 0.8))), [cyl(q * 1.02, 0.3, "y", (x, -3.68, z), 28) for x, z, q in lamps]))), detail=0.4)
part("lamp_cover", "glass_lens", bend(both(common(cut(copy(lens), move(copy(lens), -0.0045, 0.0045, 0)), prism(offset(lamp, -0.004), "y", -3.95, -3.0), prism(offset(lamp_side, -0.004), "x", 0, 1.4)))))
part("reflectors", "chrome_mirror", bend([turned(dish(q, 0.10), 26, "y", (k * x, -3.735, z)) for x, z, q in lamps for k in SIDES], fine=False))
part("bulbs", "lamp_head", bend([ball(0.030, (k * x, -3.697, z), 16, (1, 0.9, 1)) for x, z, _ in lamps for k in SIDES] + both(box(0.40, 0.07, 0.012, (0.87, -3.700, 0.663), 0.003)), fine=False))
part("fogs", "lamp_white", bend(both(box(0.17, 0.03, 0.058, (0.83, -3.700, 0.535), 0.010))))
part("turn_f", "lamp_amber", bend(both(box(0.05, 0.10, 0.12, (1.155, -3.570, 0.755), 0.012))))

# --- Steps, mudguards, mirrors
step = cut(pillow(fillet([(-3.42, 0.40, 0.05), (-2.96, 0.40, 0.05), (-2.96, 0.985, 0.05), (-3.42, 0.985, 0.05)], segs=3), "x", 0.75, 1.235, 0.02, 2), cyl(0.635, 6, "x", (0, AXLES[0], R), 40), box(0.40, 0.31, 0.17, (1.20, -3.215, 0.575), 0.02), box(0.40, 0.31, 0.19, (1.20, -3.215, 0.835), 0.02))
part("steps", "plastic_black", bend(both(step)))
part("step_treads", "metal_galvanised", bend(both(*[box(0.16, 0.27, 0.012, (1.115, -3.215, z)) for z in (0.496, 0.746)], *[box(0.15, 0.010, 0.010, (1.115, -3.32 + 0.042 * i, z + 0.010)) for z in (0.496, 0.746) for i in range(4)])), detail=0.6)
lip = lambda r0, r1, y, a, b, n=26: circle(r1, (y, R), n, a, b) + circle(r0, (y, R), n, a, b)[::-1]  # noqa: E731
part("fenders", "plastic_black", bend([bevel(prism(lip(0.628, 0.690, AXLES[0], -8, 163), "x", 0.90 * k, 1.262 * k), (lambda p, d: abs(p.x) > 1.25 and abs(d.x) < 0.5, 0.020), segs=2, above=40) for k in SIDES], fine=False))
mirrors, glasses, arms = [], [], []
for k in SIDES:
    x, y, z = bend.point(k * W, -3.30, 2.2)
    for h, tall, wide, up in ((0.27, 0.42, 0.215, 0.03), (-0.17, 0.20, 0.215, 0.03)):
        head = loft([[(x + k * 0.245 + 0.5 * wide * u * f, y - 0.06 + d, z + h + 0.5 * tall * v * f) for u, v in rect(2, 2, r=0.35, segs=4)] for d, f in ((-0.085, 0.45), (-0.075, 0.72), (-0.045, 0.90), (0.0, 0.99), (0.045, 1.0), (0.055, 0.97))])
        mirrors.append(cut(outwards(head), box(wide - 0.03, 0.03, tall - 0.03, (x + k * 0.245, y + 0.003, z + h), 0.012)))
        glasses.append(box(wide - 0.036, 0.005, tall - 0.036, (x + k * 0.245, y - 0.010, z + h)))
    arms += [tube([bend.point(k * (W - 0.02), -3.30, 2.2 + a), (x + k * 0.10, y - 0.05, z + b), (x + k * 0.22, y - 0.055, z + b)], 0.020, 10, 0.05) for a, b in ((0.34, 0.40), (-0.36, -0.22))]
    arms.append(tube([(x + k * 0.245, y - 0.06, z - 0.05), (x + k * 0.245, y - 0.06, z + 0.10)], 0.028, 10))
x, y, z = bend.point(-0.98, -3.42, 2.72)
front_mirror = outwards(loft([[(x + 0.02 + 0.13 * u * f, y - 0.30 + 0.10 * v * f, z + 0.03 + d) for u, v in rect(2, 2, r=0.5, segs=4)] for d, f in ((0.06, 0.5), (0.045, 0.8), (0.0, 1.0), (-0.012, 0.97))]))
part("mirrors", "plastic_black", mirrors, front_mirror)
part("mirror_arms", "metal_black", arms, tube([(x, y + 0.02, z + 0.035), (x, y - 0.16, z + 0.10), (x + 0.02, y - 0.30, z + 0.07)], 0.013, 8, 0.06))
part("glass_m", "chrome_mirror", glasses)

# --- Roof: beacons, hatch, aerial
for_beacon = [bend.point(0.80 * k, -2.05, 2.955) for k in SIDES]
part("beacon_feet", "plastic_black", [turned([(-0.02, 0), (-0.02, 0.085), (0.035, 0.080), (0.045, 0.072), (0.045, 0)], 24, "z", p) for p in for_beacon])
part("beacons", "lamp_beacon", [turned([(0.044, 0), (0.044, 0.066), (0.060, 0.070), (0.125, 0.064), (0.158, 0.046), (0.170, 0.020), (0.170, 0)], 24, "z", p) for p in for_beacon])
part("hatch", "plastic_black", bend(bevel(box(0.62, 0.50, 0.05, (0, -2.55, 2.972)), (lambda p, d: True, 0.020), segs=2)))
x, y, z = bend.point(-0.95, -3.05, 2.925)
part("aerial", "plastic_black", [cyl(0.018, 0.05, "z", (x, y, z), 12), tube([(x, y, z), (x, y + 0.10, z + 0.35), (x, y + 0.30, z + 0.75)], 0.006, 6)])

# --- Inside the cab
part("trim", "plastic_dash", bend([box(2.30, 1.75, 0.03, (0, -2.65, 1.175)), box(2.30, 0.02, 1.62, (0, -1.775, 2.0))] + [box(0.03, 1.0, 0.52, (k * 1.14, -2.80, 1.45)) for k in SIDES], fine=False), detail=0.4)
dash = pillow(fillet([(-3.565, 1.18), (-3.28, 1.18), (-3.10, 1.50, 0.06), (-3.16, 1.70, 0.06), (-3.40, 1.76, 0.05), (-3.565, 1.74)]), "x", -1.10, 1.10, 0.004, 1)
part("dash", "plastic_dash", bend(union(dash, box(0.50, 0.30, 0.13, (0.60, -3.24, 1.74), 0.04, 3), box(0.52, 1.2, 0.30, (0, -2.60, 1.31), 0.04, 3)), fine=False), detail=0.6)
seats, bases = [], []
for x in (0.60, -0.60):
    seats += [move(rot(bevel(box(0.52, 0.52, 0.16), (lambda p, d: True, 0.050), segs=3), 4), x, -2.62, 1.56), move(rot(bevel(box(0.50, 0.14, 0.70, (0, 0, 0.34)), (lambda p, d: True, 0.050), segs=3), -10), x, -2.36, 1.58), move(rot(bevel(box(0.28, 0.10, 0.18), (lambda p, d: True, 0.035), segs=3), -8), x, -2.225, 2.40)]
    bases += [bevel(box(0.40, 0.40, 0.30, (x, -2.62, 1.34)), (lambda p, d: True, 0.02), segs=1)]
part("seats", "fabric_seat", seats, detail=0.6)
part("seat_base", "metal_black", bases, [cyl(0.008, 0.14, "z", (x + 0.06 * j, -2.24, 2.31), 8) for x in (0.60, -0.60) for j in SIDES], detail=0.4)
part("wheel", "plastic_black", [move(rot(m, 38), 0.60, -3.00, 1.86) for m in (torus(0.225, 0.017, segs=32, sides=8), cyl(0.07, 0.05, "z", (0, 0, -0.005), 18, 0.012), box(0.42, 0.045, 0.018, r=0.006), box(0.045, 0.21, 0.018, (0, -0.105, 0), 0.006))], tube([(0.60, -3.17, 1.64), (0.60, -3.01, 1.85)], 0.035), detail=0.6)

# --- Chassis: channel rails, cross members, springs, axles
channel = lambda k: prism([(k * 0.39, 0.76), (k * 0.47, 0.76), (k * 0.47, 0.768), (k * 0.398, 0.768), (k * 0.398, 1.022), (k * 0.47, 1.022), (k * 0.47, 1.03), (k * 0.39, 1.03)], "y", -3.45, 4.02)  # noqa: E731
frame_ = [channel(-k) for k in SIDES] + [box(0.79, 0.12, 0.20, (0, y, 0.895)) for y in (-3.2, -1.45, -0.2, 0.75, 2.03, 3.55)] + [box(0.79, 0.02, 0.27, (0, 4.01, 0.895))]
frame_ += [box(0.72, 0.90, 0.46, (0, -2.75, 0.88), 0.05), box(0.40, 0.75, 0.34, (0, -1.95, 0.82), 0.06), tube([(0, -1.60, 0.82), (0, 1.12, 0.64)], 0.055, 14)]
frame_ += [cyl(0.075, 1.72, "x", (0, y, R), 16) for y in AXLES[1:]] + [ball(0.23, (0, y, R), 20, (0.9, 1.0, 1)) for y in AXLES[1:]] + [box(1.86, 0.11, 0.12, (0, AXLES[0], R - 0.02), 0.02), tube([(0, 1.50, 0.62), (0, 2.55, 0.60)], 0.045, 12)]
frame_ += [box(0.26, 0.30, 0.05, (0.60 * k, -1.62, 0.98)) for k in SIDES] + [box(0.24, 0.10, 0.10, (0.50 * k, y, 1.06)) for k in SIDES for y in (-3.1, -1.85)]
part("frame", "metal_black", frame_, detail=0.4)
part("springs", "metal_black", [outwards(loft([[(k * 0.52 + u * 0.045, y, z0 + 0.0135 * v + 0.10 * ((y - c) / h) ** 2 + 0.027 * i) for u, v in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for y in np.linspace(c - h * (0.55 + 0.45 * (i + 1) / n), c + h * (0.55 + 0.45 * (i + 1) / n), 7)])) for k in SIDES for c, h, n, z0 in ((AXLES[0], 0.78, 4, R + 0.055), (2.035, 0.66, 5, 0.60)) for i in range(n)],
     [box(0.13, 0.16, 0.24, (0.50 * k, 2.035, 0.80)) for k in SIDES], [box(0.13, 0.08, 0.20, (0.51 * k, AXLES[0] + 0.76 * j, 0.83)) for k in SIDES for j in SIDES], [box(0.11, 0.15, 0.10, (0.52 * k, 2.035 + 0.66 * j, R + 0.115)) for k in SIDES for j in SIDES], [box(0.13, 0.20, 0.10, (0.52 * k, AXLES[0], R + 0.02)) for k in SIDES], detail=0.4)
part("frame_bolts", "metal_zinc", [cyl(0.014, 0.02, "x", (0.406 * k, y, z), 6) for k in SIDES for y in (-1.45, -0.2, 0.75, 3.55) for z in (0.83, 0.96)], detail=0.6)

# --- Between cab and body: tank, batteries, air, exhaust, intake
tank_side = rect(0.62, 0.60, (0.93, 0.74), 0.14, 6)
part("tank", "metal_aluminium", pillow(tank_side, "y", -1.45, -0.10, 0.025, 3))
part("tank_straps", "metal_black", [frame(offset(tank_side, 0.012), offset(tank_side, -0.004), "y", y - 0.030, y + 0.030) for y in (-1.15, -0.42)] + [box(0.28, 0.07, 0.10, (0.535, y, 0.93)) for y in (-1.15, -0.42)] + [cyl(0.055, 0.05, "z", (0.98, -1.28, 1.06), 20, 0.008)])
part("battery", "plastic_black", [bevel(box(0.52, 0.62, 0.50, (-0.95, -1.12, 0.76)), (lambda p, d: True, 0.025), segs=2), bevel(box(0.56, 0.66, 0.06, (-0.95, -1.12, 0.985)), (lambda p, d: True, 0.02), segs=2)] + [box(0.012, 0.50, 0.020, (-1.212, -1.12, 0.62 + 0.07 * i)) for i in range(5)])
part("battery_shelf", "metal_black", [box(0.60, 0.60, 0.04, (-0.92, -1.12, 0.50)), box(0.05, 0.50, 0.36, (-0.665, -1.12, 0.68))] + [box(0.29, 0.05, 0.10, (-0.54, y, 0.84)) for y in (-1.30, -0.94, -0.50, -0.06)], detail=0.4)
part("air_tanks", "metal_black", [cyl(0.125, 0.72, "y", (-0.86, -0.28, z), 22, 0.03) for z in (0.62, 0.89)] + [box(0.30, 0.03, 0.56, (-0.78, y, 0.76)) for y in (-0.50, -0.06)], detail=0.4)
part("silencer", "metal_galvanised", [bevel(box(0.34, 0.56, 0.40, (-0.88, 0.42, 0.74)), (lambda p, d: True, 0.05), segs=3), tube([(-0.70, -1.44, 0.90), (-0.60, -1.52, 1.10), (-0.60, -1.55, 1.30)], 0.05)])
part("silencer_arms", "metal_black", [box(0.395, 0.05, 0.05, (-0.5925, y, 0.88)) for y in (0.28, 0.56)], detail=0.4)
part("stack", "metal_rusty", outwards(loft([[(-0.60 + r * cos(a), -1.55 + r * sin(a), z) for a in range(0, 360, 20)] for r, z in ((0.06, 1.28), (0.06, 3.00), (0.05, 3.00), (0.05, 2.85))])), detail=0.6)
part("stack_guard", "metal_aluminium", cut(pipe(0.082, 0.076, 1.20, "z", (-0.60, -1.55, 2.12), 18), [box(0.4, 0.075, 0.035, (-0.60, -1.55, 1.63 + 0.075 * i)) for i in range(14)]), [pipe(0.080, 0.058, 0.02, "z", (-0.60, -1.55, z), 18) for z in (1.54, 2.70)])
part("intake", "plastic_black", [bevel(box(0.24, 0.20, 1.55, (0.86, -1.53, 1.95)), (lambda p, d: True, 0.03), segs=2), bevel(box(0.34, 0.24, 0.34, (0.86, -1.53, 2.82)), (lambda p, d: True, 0.04), segs=2)] + [box(0.36, 0.014, 0.014, (0.86, -1.655, 2.71 + 0.036 * i)) for i in range(7)] + [box(0.30, 0.20, 0.20, (0.72, -1.53, 1.12), 0.03)])
part("side_guard", "metal_aluminium", [bevel(box(0.030, 0.98, 0.10, (1.19, 0.40, z)), (lambda p, d: True, 0.010), segs=2) for z in (0.58, 0.88)])
part("side_guard_arms", "metal_black", [box(0.05, 0.05, 0.52, (1.15, y, 0.76)) for y in (0.12, 0.62)] + [box(0.78, 0.05, 0.05, (0.785, y, 0.90)) for y in (0.12, 0.62)], detail=0.4)

# --- Tipper body: folded sheet that leans out, pressed ribs, top rail, canopy over the cab
FRONT, REAR = -1.24, 4.02
section = lambda d=0.0: fillet([(-0.86 + d * 0.5, 1.20 + d), (0.86 - d * 0.5, 1.20 + d), (1.135 - d, 1.50 + d * 0.4, 0.10), (1.175 - d, 2.42), (-1.175 + d, 2.42), (-1.135 + d, 1.50 + d * 0.4, 0.10)], segs=4)  # noqa: E731
hopper = fillet([(-0.85, 1.215, 0.10), (0.85, 1.215, 0.10), (1.117, 1.51, 0.12), (1.162, 2.60), (-1.162, 2.60), (-1.117, 1.51, 0.12)], segs=4)
leaning = lambda y0, y1: prism([(y0, 1.0), (y1, 1.0), (y1 + 0.16, 2.8), (y0, 2.8)], "x", -2, 2)  # noqa: E731
sheet = cut(common(prism(section(), "y", FRONT, REAR + 0.3), leaning(FRONT, REAR)), prism(hopper, "y", FRONT + 0.02, REAR + 1))
part("body", "paint_orange", sheet, detail=2.0)
rib = lambda k: [(k * 0.78, 1.135), (k * 0.90, 1.135), (k * 1.205, 1.475), (k * 1.250, 2.36), (k * 1.170, 2.36), (k * 1.130, 1.505), (k * 0.86, 1.205), (k * 0.78, 1.205)]  # noqa: E731
ribs = []
for k in SIDES:
    for y in (-1.10, -0.28, 0.54, 1.36, 2.18, 3.00, 3.82):
        ribs.append(bevel(prism(rib(k), "y", y - 0.065, y + 0.065), (lambda p, d: abs(d.y) < 0.5 and abs(p.x) > 0.8 and (abs(p.x) > 1.19 or p.z < 1.5), 0.026), segs=2))
part("ribs", "paint_orange", ribs)
part("top_rail", "paint_orange", [bevel(prism([(FRONT, 2.36), (REAR + 0.09, 2.36), (REAR + 0.10, 2.48), (FRONT, 2.48)], "x", k * 1.155, k * 1.275), (lambda p, d: True, 0.014), segs=2) for k in SIDES])
part("bed_beams", "metal_black", [box(0.10, 5.20, 0.165, (0.42 * k, 1.40, 1.110)) for k in SIDES] + [box(1.62, 0.07, 0.05, (0, y, 1.175)) for y in np.arange(-1.0, 3.9, 0.44)], detail=0.4)
head_sheet = [(FRONT - 0.02, 2.40), (-1.30, 3.02, 0.05), (-1.96, 3.145), (-1.955, 3.170), (-1.275, 3.045, 0.05), (FRONT + 0.012, 2.40)]
part("canopy", "paint_orange", [prism(fillet(head_sheet, segs=3), "x", -1.16, 1.16)] + [bevel(prism([(FRONT - 0.09, 1.30), (FRONT - 0.09, 2.38), (-1.385, 3.00), (-1.95, 3.107), (-1.955, 3.150), (-1.30, 3.028), (FRONT - 0.012, 2.40), (FRONT - 0.002, 1.30)], "x", x - 0.045, x + 0.045), (lambda p, d: abs(d.x) < 0.5 and p.y < FRONT - 0.05, 0.012), segs=1) for x in (-0.98, -0.36, 0.36, 0.98)] + [prism([(FRONT - 0.01, 2.42), (-1.285, 3.03), (-1.95, 3.15), (-1.95, 3.10), (-1.42, 2.62), (-1.33, 2.42)], "x", k * 1.150, k * 1.165) for k in SIDES] + [bevel(box(2.40, 0.06, 0.07, (0, -1.965, 3.155)), (lambda p, d: True, 0.012), segs=2)], detail=1.4)
lean = lambda z: REAR + 0.16 * (z - 1.0) / 1.8  # noqa: E731
gate_skin = [(lean(1.21) + 0.004, 1.21), (lean(2.41) + 0.004, 2.41), (lean(2.41) + 0.030, 2.41), (lean(1.21) + 0.030, 1.21)]
gate = common(prism(gate_skin, "x", -1.3, 1.3), prism(section(-0.004), "y", 3, 6))
bar_y = lambda z, d: lean(z) + d  # noqa: E731
upright = lambda x: bevel(prism([(bar_y(1.24, 0.026), 1.24), (bar_y(2.40, 0.026), 2.40), (bar_y(2.40, 0.095), 2.40), (bar_y(1.24, 0.095), 1.24)], "x", x - 0.05, x + 0.05), (lambda p, d: p.y > lean(p.z) + 0.05, 0.016), segs=2)  # noqa: E731
across = lambda z, h, w: bevel(prism([(bar_y(z - h, 0.026), z - h), (bar_y(z + h, 0.026), z + h), (bar_y(z + h, 0.085), z + h), (bar_y(z - h, 0.085), z - h)], "x", -w, w), (lambda p, d: p.y > lean(p.z) + 0.05, 0.014), segs=2)  # noqa: E731
part("gate", "paint_orange", [gate] + [upright(x) for x in (-0.42, 0.42)] + [across(2.36, 0.055, 1.165), across(1.27, 0.050, 0.88), across(1.80, 0.040, 1.135)], detail=1.4)
part("gate_pins", "metal_zinc", [cyl(0.032, 0.17, "x", (1.215 * k, lean(2.45) + 0.05, 2.515), 16) for k in SIDES] + [box(0.055, 0.20, 0.12, (1.235 * k, lean(2.45) - 0.02, 2.51), 0.012) for k in SIDES] + [box(0.035, 0.14, 0.14, (1.155 * k, lean(2.45) + 0.055, 2.46), 0.010) for k in SIDES] + [box(0.05, 0.22, 0.05, (0.92 * k, lean(1.2) + 0.02, 1.215), 0.010) for k in SIDES])
part("ram", "chrome_rod", [cyl(0.075, 0.50, "z", (0, -1.42, 2.10), 22)])
part("ram_barrel", "paint_orange", [cyl(0.125, 1.02, "z", (0, -1.42, 1.38), 26, 0.01), cyl(0.10, 0.12, "z", (0, -1.42, 1.92), 24, 0.008)])
part("ram_foot", "metal_black", [box(0.66, 0.20, 0.10, (0, -1.42, 0.86)), box(0.24, 0.14, 0.12, (0, -1.38, 2.38), 0.015)], detail=0.6)
part("tarp", "fabric_tarp", [cyl(0.055, 5.10, "y", (1.215, 1.40, 2.535), 12)] + [torus(0.056, 0.007, (1.215, y, 2.535), "y", 12, 4) for y in (-0.7, 0.7, 2.1, 3.5)], detail=0.6)

# --- The load: a heap that slides down to the walls, with stones of every size
random.seed(7)

nx, ny = 27, 58


def heap(x, y):
    u, v = abs(x) / 1.15, (y - (FRONT + 0.03)) / (REAR + 0.10 - FRONT)
    ends = min(1, v / 0.30, (1 - v) / 0.24)
    base = 2.06 + 0.62 * max(0, ends) ** 0.8 * (1 - 0.62 * u ** 1.7) + 0.12 * math.sin(y * 2.1 + 0.6) * (1 - u)
    p = Vector((x, y, 0))
    return base + 0.10 * noise.fractal(p * 1.6, 1, 2, 3) + 0.045 * abs(noise.fractal(p * 6.5 + Vector((3, 1, 0)), 1, 2, 3)) + 0.018 * noise.noise(p * 21)


xs, ys = np.linspace(-1.150, 1.150, nx), np.linspace(FRONT + 0.021, REAR + 0.075, ny)
ground = [(x, y, heap(x, y)) for y in ys for x in xs]
n = nx * ny
faces = [[j * nx + i, j * nx + i + 1, (j + 1) * nx + i + 1, (j + 1) * nx + i] for j in range(ny - 1) for i in range(nx - 1)]
rim = [i for i in range(nx)] + [j * nx + nx - 1 for j in range(1, ny)] + [(ny - 1) * nx + i for i in range(nx - 2, -1, -1)] + [j * nx for j in range(ny - 2, 0, -1)]
load = mesh(ground + [(ground[i][0], ground[i][1], 1.95) for i in rim], faces + [[rim[a], rim[(a + 1) % len(rim)], n + (a + 1) % len(rim), n + a] for a in range(len(rim))] + [[n + a for a in range(len(rim))]])
part("load", "earth_rubble", outwards(load), sharp=70)
top = BVHTree.FromPolygons([v.co for v in load.vertices], [p.vertices for p in load.polygons])
stones = []
for i in range(48):
    x, y = random.uniform(-1.02, 1.02), random.uniform(FRONT + 0.15, REAR - 0.05)
    size = 0.025 + 0.085 * random.random() ** 2.6
    b = bmesh.new()
    bmesh.ops.create_icosphere(b, subdivisions=1, radius=size)
    for v in b.verts:
        v.co *= 0.72 + 0.5 * random.random()
    m = bpy.data.meshes.new("m")
    b.to_mesh(m)
    b.free()
    m.transform(Matrix.Diagonal((1, random.uniform(0.6, 1), random.uniform(0.5, 0.85), 1)))
    stones.append(move(rot(m, random.uniform(0, 360), random.uniform(0, 360)), x, y, top.ray_cast(Vector((x, y, 9)), Vector((0, 0, -1)))[0].z + size * 0.12))
part("stones", "earth_stone", stones, sharp=20, detail=0.6)

# --- Rear: mudguards, flaps, lamps, bumper
part("guards", "plastic_black", [prism(lip(0.572, 0.590, y, 22, 158, 14), "x", 0.64 * k, 1.235 * k) for k in SIDES for y in AXLES[1:]] + [box(0.26, 0.05, 0.05, (0.56 * k, y, 0.995)) for k in SIDES for y in (1.01, 1.69, 2.38, 3.06)], detail=0.6)
part("flaps", "rubber_seal", [box(0.58, 0.014, 0.52, (0.93 * k, 3.345, 0.56)) for k in SIDES] + [box(0.40, 0.014, 0.40, (1.03 * k, -1.70, 0.52)) for k in SIDES])
part("flap_arms", "metal_black", [box(0.665, 0.05, 0.05, (0.7275 * k, 3.375, 0.84)) for k in SIDES] + [box(0.475, 0.05, 0.05, (0.6325 * k, -1.67, 0.79)) for k in SIDES], detail=0.4)
part("bumper_r", "metal_black", [bevel(box(2.36, 0.10, 0.13, (0, 4.03, 0.56)), (lambda p, d: True, 0.014), segs=2)] + [box(0.07, 0.10, 0.44, (0.44 * k, 3.96, 0.72)) for k in SIDES] + [bevel(box(0.70, 0.09, 0.19, (0.785 * k, 3.985, 0.865)), (lambda p, d: True, 0.012), segs=2) for k in SIDES])
part("tails", "lamp_tail", [box(0.16, 0.03, 0.145, (0.86 * k, 4.035, 0.865), 0.010) for k in SIDES])
part("stops", "lamp_stop", [box(0.13, 0.03, 0.145, (0.71 * k, 4.035, 0.865), 0.010) for k in SIDES])
part("turn_r", "lamp_amber", [box(0.13, 0.03, 0.145, (1.01 * k, 4.035, 0.865), 0.010) for k in SIDES])
part("reverse", "lamp_white", [box(0.09, 0.03, 0.145, (0.595 * k, 4.035, 0.865), 0.010) for k in SIDES])
part("plate_r", "plastic_plate", box(0.42, 0.010, 0.13, (0, 4.024, 0.90), 0.003))
part("chevron", "stripe_red_white", [box(0.80, 0.004, 0.105, (0.74 * k, 4.081, 0.56)) for k in SIDES])
part("side_tape", "reflect_red", [box(0.004, 0.36, 0.050, (1.2765 * k, -0.69 + 0.82 * i, 2.42)) for k in SIDES for i in range(6)])
part("side_marks", "lamp_amber", [box(0.022, 0.10, 0.040, (1.213, y, 0.88), 0.008) for y in (0.10, 0.70)])

# --- Wheels: steel discs with hand holes, singles in front and pairs behind
half = [(0, 0.520), (0.026, 0.520), (0.028, 0.508), (0.038, 0.508), (0.040, 0.520), (0.092, 0.517), (0.132, 0.508), (0.148, 0.490), (0.154, 0.450), (0.154, 0.395), (0.140, 0.330), (0.126, 0.300), (0.118, 0.288)]
tyre = turned([(-x, r) for x, r in half[:0:-1]] + half, 32)
lugs = [rot(outwards(loft([[(k * x, v * 0.047 * s + (0.014 if x > 0.1 else -0.014) * k, r) for x, r, v in ((x0, r0, -1), (x1, r1, -1), (x1, r1, 1), (x0, r0, 1))] for x0, r0, x1, r1, s in ((0.050, 0.510, 0.140, 0.480, 1), (0.052, 0.534, 0.148, 0.505, 0.92))])), x=360 * (i + (0.5 if k > 0 else 0)) / 20) for i in range(20) for k in SIDES]
barrel = turned([(-0.115, 0.292), (0.118, 0.292), (0.131, 0.302), (0.131, 0.283), (0.03, 0.262), (-0.115, 0.270)], 28)
front_face = turned([(0.02, 0), (0.105, 0), (0.105, 0.150), (0.088, 0.168), (0.040, 0.205), (0.030, 0.235), (0.040, 0.268), (0.015, 0.268), (0.012, 0.235), (0.02, 0.195), (0.065, 0.155), (0.02, 0.10)], 28)
rear_face = turned([(-0.115, 0), (-0.075, 0), (-0.075, 0.175), (-0.060, 0.195), (-0.020, 0.235), (0.030, 0.268), (0.012, 0.268), (-0.040, 0.235), (-0.082, 0.200), (-0.10, 0.10)], 28)
hand = lambda r: [cyl(0.026, 0.6, "x", (0, r * cos(a), r * sin(a)), 8) for a in range(18, 378, 36)]  # noqa: E731
ringed = lambda x, r, n=10: [cyl(0.0165, 0.040, "x", (x, r * cos(360 * i / n), r * sin(360 * i / n)), 6) for i in range(n)]  # noqa: E731
at = lambda x, axles: [Matrix.Translation((k * x, w, R)) @ Matrix.Rotation(0 if k > 0 else math.pi, 4, "Z") for k in SIDES for w in axles]  # noqa: E731
outer, inner = at(1.065, AXLES), at(0.725, AXLES[1:])
part("tyre", "rubber_tyre", tyre, at=outer, sharp=45)
part("tread", "rubber_tyre", lugs, at=outer, detail=0.6)
part("tyre_in", "rubber_tyre", turned([(-0.118, 0.288), (-0.154, 0.395), (-0.150, 0.485), (-0.125, 0.530), (0.125, 0.530), (0.150, 0.485), (0.154, 0.395), (0.118, 0.288)], 28), at=inner, sharp=45, detail=0.4)
part("rim_f", "metal_rim", cut(front_face, hand(0.232)), copy(barrel), at=at(1.065, AXLES[:1]))
part("rim_r", "metal_rim", cut(rear_face, hand(0.232)), copy(barrel), at=at(1.065, AXLES[1:]))
part("rim_in", "metal_rim", cyl(0.290, 0.20, "x", (0.0, 0, 0), 20), at=inner, detail=0.4)
part("hub_f", "metal_black", cyl(0.085, 0.05, "x", (0.125, 0, 0), 26, 0.012), at=at(1.065, AXLES[:1]))
part("hub_r", "metal_black", cyl(0.118, 0.16, "x", (0.0, 0, 0), 28, 0.018), cyl(0.060, 0.03, "x", (0.090, 0, 0), 20, 0.008), at=at(1.065, AXLES[1:]))
part("nut_f", "metal_zinc", ringed(0.118, 0.122), at=at(1.065, AXLES[:1]))
part("nut_r", "metal_zinc", ringed(-0.062, 0.148), at=at(1.065, AXLES[1:]))
part("drum", "metal_black", cyl(0.205, 0.17, "x", (-0.065, 0, 0), 24), at=at(1.065, AXLES[:1]), detail=0.4)
part("drum_r", "metal_black", cyl(0.205, 0.16, "x", (-0.12, 0, 0), 24), cyl(0.17, 0.17, "x", (0.155, 0, 0), 20), at=inner, detail=0.4)
save()
