# texture: 4096
# All-terrain crane of the 60 t class on its outriggers, boom raised to 33 m, with a red light and a chequered flag. Metres, Z up, front and boom to -Y; the operator's cab is on the left, +X.
# joined: ears sections, lamp_cover lamp_box, lamp_back lamp_box, pins sheaves, pins head, pins sections, pins side_plates, pins ears, ropes sheaves, ropes head, ropes hook_sheaves, outer_beams beam_tape, outer_beams carrier, hook_bolts hook_sheaves, rods rams, sections collars, sections head, sections sections, wheel wheel, drum drum, drum side_plates, carrier carrier, dash dash, jib jib, rim rim, sticks sticks, side_plates turntable, jib_lugs sections, jacks outer_beams, jacks beam_tape, axles axles, axles carrier, axles hub, axles rim, bumper cab, carrier cab, deck fenders, fenders fenders, seat_base floor, hook_bolts hook_block, hub rim, mirror_arms mirrors, pins rams, side_plates side_plates, weight_rods weight_rods, wheel dash, falls sheaves, falls hook_sheaves
from kit import *
from moves import about, moving, smoothly

R, AXLES = 0.665, (-3.52, -2.12, 1.95, 3.60)
LEAN, FOOT = 26, (3.05, 2.70)   # degrees from the vertical, foot of the boom
OUT, LEGS = 3.02, (-0.45, 5.12)  # outriggers
by = lambda y, z: FOOT[0] + y * cos(LEAN) - z * sin(LEAN)  # noqa: E731
bz = lambda y, z: FOOT[1] + y * sin(LEAN) + z * cos(LEAN)  # noqa: E731
on_boom = lambda m: move(rot(m, x=LEAN), 0, *FOOT)  # noqa: E731
SECTIONS = ((0.86, 1.02, -0.35, 10.2), (0.74, 0.89, 10.0, 17.9), (0.63, 0.77, 17.7, 25.5), (0.53, 0.66, 25.3, 33.0))
hy, hz, hook_z = by(-0.62, 33.10), bz(-0.62, 33.10), 7.2
W = 1.33


def how(x, y, z):
    a = np.abs(x) / W
    k = table(z, (0.50, 0.965), (0.85, 0.992), (1.25, 1.0), (1.50, 0.998), (1.60, 0.990), (2.10, 0.970), (2.50, 0.938), (2.75, 0.90)) * (1 - 0.035 * smooth(y, -5.0, -6.05))
    bow = 0.17 * a ** 2.6 * smooth(y, -5.05, -6.0)
    return x * k, y + bow, z - 0.05 * a ** 2 * smooth(z, 2.35, 2.72)


def op_how(x, y, z):
    a = np.abs(x - 1.08) / 0.42
    k = table(z, (1.62, 0.985), (2.05, 1.0), (2.55, 0.995), (3.25, 0.915))
    return 1.08 + (x - 1.08) * k, y + 0.09 * a ** 2.6 * smooth(y, -0.75, -1.45), z - 0.035 * a ** 2 * smooth(z, 3.0, 3.22)


cab_side = [(-4.36, 0.98, 0.05), (-5.05, 0.62, 0.15), (-5.82, 0.58, 0.08), (-6.03, 0.82, 0.10), (-6.05, 1.30, 0.3), (-5.995, 1.50, 0.12), (-5.56, 2.53, 0.16), (-5.32, 2.665, 0.3), (-4.80, 2.72, 0.5), (-4.42, 2.69, 0.06), (-4.36, 2.60, 0.05)]
op_side = [(-1.40, 1.64, 0.05), (-1.49, 1.85, 0.12), (-1.50, 2.35, 0.6), (-1.28, 3.00, 0.30), (-0.95, 3.20, 0.18), (-0.40, 3.245, 0.5), (0.05, 3.21, 0.10), (0.18, 3.08, 0.08), (0.18, 1.64, 0.05)]
section = lambda w, h, r=0.16: fillet([(-w / 2, h * 0.5, r * 0.45), (-w / 2, -h * 0.02, r), (-w * 0.34, -h * 0.40, r), (0, -h * 0.5, r * 1.6), (w * 0.34, -h * 0.40, r), (w / 2, -h * 0.02, r), (w / 2, h * 0.5, r * 0.45)], segs=3)  # noqa: E731
heap_plan = lambda x, y0, y1: fillet([(-x, y0, 0.04), (x, y0, 0.04), (x, y1 - 0.42, 0.25), (x * 0.70, y1, 0.25), (-x * 0.70, y1, 0.25), (-x, y1 - 0.42, 0.25)], segs=5)  # noqa: E731

if LOD:
    near = LOD == 2
    if near:
        rough_ = Bend(how, x=(-0.8, 0, 0.8), y=(-5.5,), z=(1.5, 2.1))
        part("yellow", "paint_yellow", rough_(prism([(-4.36, 0.98), (-5.05, 0.62), (-5.82, 0.58), (-6.04, 0.85), (-6.0, 1.50), (-5.56, 2.53), (-5.0, 2.70), (-4.36, 2.66)], "x", -W, W)), box(2.68, 9.2, 0.09, (0, 0.95, 1.42)), box(1.3, 1.1, 0.62, (0, -2.90, 1.76)))
        part("top", "paint_yellow", box(1.22, 4.9, 0.60, (0, 1.48, 1.92)), prism([(2.0, 1.7), (3.9, 1.7), (3.4, 2.98), (2.75, 2.98)], "x", -0.62, 0.62), bevel(box(0.74, 2.05, 0.98, (-1.02, 1.95, 2.18)), (lambda p, d: p.z > 2.6, 0.08), segs=1),
             [on_boom(prism(fillet([(-w / 2, h / 2), (-w / 2, -h * 0.1), (0, -h / 2), (w / 2, -h * 0.1), (w / 2, h / 2)], segs=1), "z", a, b)) for w, h, a, b in SECTIONS], moves="top")
        part("block", "paint_yellow", box(0.38, 0.50, 0.75, (0, hy, hook_z + 0.22)), moves="hook")
        part("glass", "glass_dark", rough_([on_slope([(-1.10, 0.10), (1.10, 0.10), (1.05, 1.05), (-1.05, 1.05)], (-5.995, 1.50), (-5.56, 2.53), -0.02, 0.01)] + [box(0.02, 1.0, 0.78, (k * 1.325, -4.98, 2.02)) for k in SIDES]))
        part("op_glass", "glass_dark", prism([(-1.42, 1.9), (-1.50, 2.3), (-1.25, 3.0), (-0.9, 3.18), (0.18, 3.18), (0.18, 1.9)], "x", 0.66, 1.50), moves="top")
        part("white", "paint_white", box(0.84, 1.55, 0.26, (1.08, -0.63, 1.76)), moves="top")
        part("dark", "paint_dark", box(1.04, 9.6, 0.5, (0, 0.6, 1.07)), rough_(box(2.6, 0.3, 0.42, (0, -5.93, 0.72))), [box(0.40, 0.40, 1.2, (OUT * k, y, 0.72)) for k in SIDES for y in LEGS], [box(1.7, 0.30, 0.32, (2.05 * k, y, 1.06)) for k in SIDES for y in LEGS])
        part("wood", "wood_mat", [box(1.0, 0.98, 0.155, (OUT * k, y, 0.0775)) for k in SIDES for y in LEGS])
        part("ram", "chrome_rod", tube([(0, -0.45, 1.88), (0, by(-0.78, 5.4), bz(-0.78, 5.4))], 0.13, 7), moves="top")
        part("weights", "paint_grey", prism(heap_plan(1.34, 3.98, 4.90)[::4], "z", 1.56, 2.92), moves="top")
        part("wheels", "rubber_tyre", [cyl(R - 0.02, 0.42, "x", (1.10 * k, y, R), 14) for k in SIDES for y in AXLES])
        part("rims", "metal_rim", [cyl(0.33, 0.44, "x", (1.10 * k, y, R), 9) for k in SIDES for y in AXLES])
        part("rope", "metal_black", [box(0.03, 0.03, hz - hook_z - 0.3, (0, hy + 0.2 * j, (hz + hook_z + 0.3) / 2)) for j in SIDES], moves="hook")
        part("beacons", "lamp_beacon", [cyl(0.066, 0.12, "z", (0.95 * k, -4.80, 2.78), 7) for k in SIDES])
        part("flag", "fabric_far", box(0.02, 0.96, 0.72, (0, by(0.10, 33.6) + 0.5, bz(0.10, 33.6) + 0.52)), moves="top")
    else:
        part("body", "paint_yellow", box(2.6, 11.2, 1.7, (0, -0.4, 1.15)))
        part("boom", "paint_yellow", on_boom(box(0.62, 0.72, 33.5, (0, 0, 16.6))), moves="top")
        part("weights", "paint_grey", box(2.7, 0.95, 1.4, (0, 4.5, 2.7)), moves="top")
        part("hook", "metal_black", box(0.10, 0.35, hz - hook_z, (0, hy, (hz + hook_z) / 2)), moves="top")
    part("red", "lamp_red", box(0.20, 0.20, 0.24, (0, by(0.10, 33.6), bz(0.10, 33.6) + 1.12)), moves="top")
    save()

# --- It turns a little to each side, and the hook sways under the head
EVERY, SWAYS, HANGS, RING = 60.0, 6, (0, hy, hz), (0, 1.0, 1.6)
way = smoothly(EVERY, (0.0, 0), (6.0, 0), (10.0, 2), (18.0, 11), (22.0, 13), (30.0, 13), (34.0, 11), (46.0, -5), (50.0, -7), (54.0, -6))


def pose(t):
    top = about(RING, "Z", float(way(t)[0]))
    sway = 0.35 + 0.35 * (1 - cos(360 * t / EVERY)) / 2
    return dict(top=top, hook=top @ about(HANGS, "Y", sway * sin(360 * SWAYS * t / EVERY)) @ about(HANGS, "X", 0.5 * sway * cos(360 * SWAYS * t / EVERY)))


moving(EVERY, dict(top=(None, RING), hook=("top", HANGS)), pose)

# --- Carrier: frame, deck, lockers, engine cover
FRAME = [(-4.25, 0.82), (5.30, 0.82), (5.45, 1.05), (5.45, 1.32), (-4.25, 1.32)]
part("carrier", "paint_dark", bevel(prism(FRAME, "x", -0.52, 0.52), (lambda p, d: True, 0.03), segs=2), [bevel(box(2.60, 0.50, 0.42, (0, y, 1.06)), (lambda p, d: True, 0.02), segs=1) for y in LEGS], [box(0.10, 1.40, 0.16, (0.42 * k, -4.95, 0.80)) for k in SIDES], [box(1.00, 0.30, 0.40, (0, -4.33, 1.06))], [box(2.40, 0.10, 0.072, (0, y, 1.348)) for y in (-3.95, -2.82, -1.45, -0.35, 2.75, 4.35)],
     [bevel(box(2.50, 0.10, 0.16, (0, 5.50, 0.92)), (lambda p, d: True, 0.012), segs=1)], [box(0.10, 0.16, 0.14, (0.40 * k, 5.38, 0.93)) for k in SIDES], [box(0.20, 0.06, 0.06, (0.60 * k, y, 1.15)) for k in SIDES for y in (-1.02, 0.30, 0.80)], detail=0.8)
plates = [(-3.02, 2.60), (-0.195, 0.94), (3.72, 3.62)]
deck = [bevel(box(2.68, long, 0.05, (0, y, 1.408)), (lambda p, d: abs(d.z) > 0.9, 0.05), (lambda p, d: True, 0.006), segs=2) for y, long in plates]
part("deck", "paint_yellow", deck, [box(0.02, long - 0.12, 0.10, (1.335 * k, y, 1.355)) for k in SIDES for y, long in plates])
part("grip", "metal_galvanised", [box(0.62, 0.030, 0.006, (0.98 * k, y, 1.435)) for k in SIDES for y in (*np.arange(-4.1, -2.0, 0.30), *np.arange(-0.60, 0.22, 0.30), *np.arange(2.3, 5.4, 0.30)) if k > 0 or abs(y + 2.35) > 0.12], detail=0.5)
boxes, lids, grips = [], [], []
for k in SIDES:
    for y, long in ((-1.02, 0.52), (0.55, 1.02)):
        b = bevel(box(0.62, long, 0.60, (1.00 * k, y, 1.045)), (lambda p, d: True, 0.02), segs=2)
        boxes.append(cut(b, ring(rect(long - 0.08, 0.50, (y, 1.045), 0.02), 0.006, "x", k * 1.300, k * 1.4), box(0.03, 0.12, 0.07, (1.31 * k, y, 1.20), 0.008)))
        grips.append(box(0.012, 0.09, 0.022, (1.302 * k, y, 1.20), 0.004))
part("lockers", "paint_yellow", boxes, detail=1.3)
part("grips", "metal_black", grips)
cover = bevel(box(1.34, 1.14, 0.66, (0, -2.90, 1.760)), (lambda p, d: p.z > 2.05 or abs(d.z) > 0.9, 0.075), segs=4)
part("engine_c", "paint_yellow", cut(cover, [box(0.06, 0.84, 0.40, (0.67 * k, -2.90, 1.74), 0.01) for k in SIDES], box(1.6, 0.008, 0.9, (0, -2.40, 1.76))), detail=1.2)
part("louvres", "metal_black", [move(rot(box(0.050, 0.838, 0.006), 0, 35 * k), 0.665 * k, -2.90, 1.575 + 0.041 * i) for k in SIDES for i in range(9)], detail=0.6)
part("stack", "metal_rusty", tube([(-0.95, -2.35, 1.43), (-0.95, -2.35, 2.66), (-0.95, -2.24, 2.82)], 0.055, 16, 0.10), detail=0.8)
part("stack_guard", "metal_aluminium", cut(pipe(0.085, 0.079, 0.80, "z", (-0.95, -2.35, 2.05), 14), [box(0.4, 0.075, 0.035, (-0.95, -2.35, 1.75 + 0.10 * i)) for i in range(7)]), [pipe(0.082, 0.053, 0.02, "z", (-0.95, -2.35, z), 14) for z in (1.66, 2.44)])
part("tank", "metal_aluminium", pillow(rect(0.44, 0.46, (1.06, 0.80), 0.10, 5), "y", 4.38, 4.78, 0.02, 2), [box(0.36, 0.06, 0.10, (0.68, y, 0.95)) for y in (4.45, 4.70)], detail=0.6)
part("ladder", "metal_galvanised", [box(0.03, 0.03, 0.92, (1.37, -0.25 + 0.36 * j, 0.99)) for j in (0, 1)], [box(0.05, 0.36, 0.025, (1.37, -0.07, 0.60 + 0.24 * i)) for i in range(4)], [box(0.05, 0.05, 0.04, (1.345, -0.25 + 0.36 * j, 1.39)) for j in (0, 1)])
lip = lambda y, r0, r1, a=-2, b=182, n=14: circle(r1, (y, R), n, a, b) + circle(r0, (y, R), n, a, b)[::-1]  # noqa: E731
part("fenders", "plastic_black", [prism(lip(y, 0.700, 0.716), "x", 0.86 * k, 1.345 * k) for k in SIDES for y in AXLES], [prism(lip(y, 0.690, 0.735), "x", 1.335 * k, 1.355 * k) for k in SIDES for y in AXLES], [box(0.42, 0.05, 0.05, (0.70 * k, y, R + 0.655)) for k in SIDES for y in AXLES], detail=0.7)
part("axles", "metal_black", [cyl(0.095, 2.48, "x", (0, y, R), 14) for y in AXLES], [cyl(0.235, 0.22, "x", (1.06 * k, y, R + 0.02), 16) for k in SIDES for y in AXLES], [ball(0.27, (0, y, R), 10) for y in AXLES], [tube([(0.55 * k, y + 0.05, R + 0.05), (0.50 * k, y + 0.10, 1.10)], 0.06, 8) for k in SIDES for y in AXLES], tube([(0, AXLES[0], R), (0, AXLES[1], R)], 0.05), tube([(0, AXLES[1], R), (0, AXLES[2], R)], 0.05), tube([(0, AXLES[2], R), (0, AXLES[3], R)], 0.05), detail=0.4)
part("side_tape", "reflect_red", [box(0.004, 0.40, 0.045, (1.3475 * k, y, 1.36)) for k in SIDES for y in (-2.82, -0.20, 2.78, 4.50, 5.20)])
part("chevron", "stripe_red_white", box(1.40, 0.006, 0.13, (0, 5.552, 0.92)))
for name, look, x, w in (("tails", "lamp_tail", 1.05, 0.14), ("turn_r", "lamp_amber", 0.91, 0.11), ("reverse", "lamp_white", 0.80, 0.09)):
    part(name, look, [box(w, 0.024, 0.11, (x * k, 5.555, 0.92), 0.006) for k in SIDES])
part("plate_r", "plastic_plate", box(0.42, 0.008, 0.13, (0, 5.453, 1.18), 0.003))

# --- Outriggers, out and carrying the weight, on boards
part("outer_beams", "paint_yellow", [bevel(box(1.92, 0.30, 0.32, (2.02 * k, y, 1.06)), (lambda p, d: True, 0.014), segs=2) for k in SIDES for y in LEGS])
part("beam_tape", "stripe_red_white", [box(0.36, 0.304, 0.324, (2.52 * k, y, 1.06)) for k in SIDES for y in LEGS])
part("jacks", "paint_yellow", [turned([(-0.40, 0), (-0.40, 0.135), (0.36, 0.135), (0.40, 0.11), (0.40, 0)], 26, "z", (OUT * k, y, 0.98)) for k in SIDES for y in LEGS])
part("jack_rods", "chrome_rod", [cyl(0.085, 0.42, "z", (OUT * k, y, 0.42), 22) for k in SIDES for y in LEGS])
part("pads", "metal_black", [turned([(0.155, 0), (0.155, 0.27), (0.20, 0.28), (0.215, 0.26), (0.235, 0.14), (0.285, 0.12), (0.285, 0)], 24, "z", (OUT * k, y, 0)) for k in SIDES for y in LEGS])
part("mats", "wood_mat", [bevel(box(0.236, 0.98, 0.155, (OUT * k - 0.375 + 0.25 * i, y + 0.006 * (i % 2), 0.0775)), (lambda p, d: True, 0.010), segs=1) for k in SIDES for y in LEGS for i in range(4)], [box(0.98, 0.06, 0.012, (OUT * k, y + 0.40 * j, 0.160)) for k in SIDES for y in LEGS for j in SIDES])

# --- Driver's cab
bend = Bend(how, x=[0] + [k * v for k in SIDES for v in (0.45, 0.85, 1.05, 1.2)], y=steps(-6.05, -5.05, 0.17), z=(0.85, 1.25, 1.5, 1.6, 2.1, 2.4, 2.55))
GLASS = ((-5.995, 1.50), (-5.56, 2.53))
outline = fillet(cab_side, segs=5)
screen = fillet([(-1.16, 1.555, 0.07), (1.16, 1.555, 0.07), (1.13, 2.475, 0.10), (-1.13, 2.475, 0.10)], segs=5)
door = fillet([(-5.70, 0.86, 0.05), (-5.02, 0.72, 0.12), (-4.47, 1.02, 0.05), (-4.47, 2.60, 0.06), (-5.36, 2.60, 0.12), (-5.80, 1.50, 0.15), (-5.80, 0.95, 0.05)], segs=4)
door_glass = fillet([(-5.655, 1.57, 0.05), (-4.56, 1.57, 0.05), (-4.56, 2.52, 0.06), (-5.28, 2.52, 0.12)], segs=4)
back = rect(1.50, 0.56, (0, 2.20), 0.08)
grille = fillet([(-0.86, 1.02, 0.04), (0.86, 1.02, 0.04), (0.98, 1.38, 0.05), (-0.98, 1.38, 0.05)])
at_ = lambda x, s, h: bend.point(x, GLASS[0][0] + 0.389 * s - 0.921 * h, GLASS[0][1] + 0.921 * s + 0.389 * h)  # noqa: E731
cabin("paint_yellow", outline, -W, W, bend, front=(screen,), back=(back,), left=(door_glass,), right=(door_glass,), doors=[(k, door) for k in SIDES], wipe=[(*at_(x, -0.02, 0), 0.78) for x in (0.72, -0.20)],
      cuts=[prism(grille, "y", -7, -5.98), box(2.30, 0.10, 0.008, (0, -6.02, 1.445)), box(3, 0.50, 0.46, (0, -6.05, 0.72))] + [ball(1, (k * 1.345, -4.66, 1.34), 18, (0.05, 0.11, 0.045)) for k in SIDES] + [box(0.42, 0.30, 0.45, (0.90 * k, -4.45, 0.88)) for k in SIDES], detail=1.8)
part("grille_box", "plastic_black", bend(prism(offset(grille, 0.001), "y", -5.990, -5.972)), detail=0.4)
inside = prism(offset(grille, -0.004), "y", -7, -5.9)
part("grille", "plastic_gloss", bend([common(bevel(box(2.2, 0.046, 0.040, (0, -6.016, z)), (lambda p, d: True, 0.010), segs=1), inside) for z in (1.075, 1.150, 1.225, 1.300)]))
part("wipers", "plastic_black", [m for x0, x1, a, b in ((0.72, 0.42, 0.62, -0.02), (-0.20, -0.50, -0.30, -0.92)) for m in wiper(at_, x0, x1, 0.20, (a, 0.12), (b, 0.27))])
bumper_side = fillet([(-5.55, 0.46), (-6.00, 0.47, 0.06), (-6.13, 0.60, 0.05), (-6.13, 0.86, 0.04), (-6.07, 0.945, 0.03), (-5.55, 0.945)], segs=4)
bumper = common(pillow(bumper_side, "x", -1.345, 1.345, 0.03, 3), prism(fillet([(-1.345, -6.17, 0.30), (1.345, -6.17, 0.30), (1.345, -5.0), (-1.345, -5.0)], segs=8), "z", 0.3, 1.1))
whole = copy(bumper)
lamp = rect(0.50, 0.20, (0.90, 0.715), 0.03, 3)
bumper = cut(bumper, box(2.0, 0.42, 0.7, (0, -5.72, 0.70)), both(prism(lamp, "y", -7, -5.95)), box(0.56, 0.06, 0.16, (0, -6.13, 0.73)), [cyl(0.04, 0.10, "y", (0.42 * k, -6.13, 0.73), 18) for k in SIDES])
part("bumper", "paint_dark", bend(bumper), detail=1.2)
part("tow", "metal_zinc", bend([cyl(0.028, 0.08, "y", (0.42 * k, -6.10, 0.73), 14) for k in SIDES], fine=False))
part("plate_f", "plastic_plate", bend(box(0.44, 0.010, 0.13, (0, -6.105, 0.73), 0.003)))
lens = common(whole, prism(lamp, "y", -7, -5.95))
lamps = ((0.785, 0.715, 0.072), (0.955, 0.715, 0.072))
part("lamp_box", "plastic_gloss", bend(both(cut(lens, prism(offset(lamp, -0.010), "y", -7, -5.97)))), detail=1.6)
part("lamp_back", "plastic_black", bend(both(cut(prism(offset(lamp, -0.011), "y", -6.030, -6.0), [cyl(q * 0.60, 0.3, "y", (x, -6.03, z), 22) for x, z, q in lamps]))), detail=0.4)
part("lamp_cover", "glass_lens", bend(both(common(cut(copy(whole), move(copy(whole), 0, 0.005, 0)), prism(offset(lamp, -0.004), "y", -7, -5.95)))))
part("reflectors", "chrome_mirror", bend([turned(dish(q, 0.085), 18, "y", (k * x, -6.090, z)) for x, z, q in lamps for k in SIDES], fine=False))
part("bulbs", "lamp_head", bend([ball(0.030, (k * x, -6.055, z), 14, (1, 0.9, 1)) for x, z, _ in lamps for k in SIDES], fine=False))
part("turn_f", "lamp_amber", bend(both(box(0.05, 0.05, 0.12, (1.085, -6.035, 0.715), 0.010))))
part("handles", "plastic_black", bend([bevel(box(0.022, 0.21, 0.036, (k * 1.336, -4.66, 1.34)), (lambda p, d: True, 0.009), segs=2) for k in SIDES] + [box(0.03, 0.024, 0.026, (k * 1.316, -4.66 + 0.09 * j, 1.34)) for k in SIDES for j in SIDES], fine=False))
heads, glasses, arms = [], [], []
for k in SIDES:
    x, y, z = bend.point(k * W, -5.55, 2.2)
    a, b = mirror_head(x + k * 0.24, y - 0.06, z - 0.02, 0.21, 0.42)
    heads, glasses = heads + [a], glasses + [b]
    arms += [tube([bend.point(k * (W - 0.02), -5.42 if q > 0 else -5.76, 2.2 + q), (x + k * 0.10, y - 0.08, z + r), (x + k * 0.24, y - 0.09, z + r)], 0.016, 9, 0.05) for q, r in ((0.32, 0.27), (-0.42, -0.31))]
    arms.append(tube([(x + k * 0.24, y - 0.09, z - 0.31), (x + k * 0.24, y - 0.09, z + 0.27)], 0.013, 8))
part("mirrors", "plastic_black", heads)
part("glass_m", "chrome_mirror", glasses)
part("mirror_arms", "metal_black", arms)
eyes = [beacon(bend.point(0.95 * k, -4.72, 2.715)) for k in SIDES]
part("beacon_feet", "plastic_black", [a for a, _ in eyes])
part("beacons", "lamp_beacon", [b for _, b in eyes])
cushions, stands = [], []
for k in SIDES:
    a, b = seat(0.70 * k, -5.02, 1.42)
    cushions, stands = cushions + a, stands + b
    stands.append(box(0.34, 0.34, 0.38, (0.70 * k, -5.02, 0.99)))
part("seats", "fabric_seat", cushions, detail=0.5)
part("seat_base", "metal_black", stands, detail=0.3)
part("floor", "plastic_dash", bend(box(2.46, 1.0, 0.03, (0, -4.96, 0.995)), fine=False), detail=0.4)
part("dash", "plastic_dash", bend(union(pillow(fillet([(-5.93, 1.05), (-5.62, 1.05), (-5.45, 1.32, 0.05), (-5.52, 1.50, 0.05), (-5.75, 1.55, 0.05), (-5.915, 1.50)]), "x", -1.27, 1.27, 0.004, 1), box(0.46, 0.24, 0.12, (0.70, -5.62, 1.535), 0.035, 2)), fine=False), box(0.30, 0.90, 0.30, (0, -5.0, 1.15), 0.03), detail=0.5)
part("wheel", "plastic_black", [move(rot(m, 40), 0.70, -5.36, 1.66) for m in (torus(0.215, 0.016, segs=28, sides=7), cyl(0.065, 0.05, "z", (0, 0, -0.005), 16, 0.012), box(0.40, 0.042, 0.018, r=0.006), box(0.042, 0.20, 0.018, (0, -0.10, 0), 0.006))], tube([(0.70, -5.55, 1.42), (0.70, -5.37, 1.65)], 0.032), detail=0.5)

# --- Superstructure
part("turntable", "metal_worn", turned([(1.31, 0), (1.31, 0.50), (1.37, 0.50), (1.37, 0.70), (1.50, 0.70), (1.505, 0.76), (1.585, 0.76), (1.59, 0.70), (1.63, 0.70), (1.63, 0)], 38, "z", (0, 1.0, 0)), [cyl(0.014, 0.02, "z", (0.73 * cos(a), 1.0 + 0.73 * sin(a), 1.592), 6) for a in range(0, 360, 20)], detail=0.6)
carried_by("top")
cheek = fillet([(-0.95, 1.62), (3.95, 1.62), (3.95, 2.20, 0.10), (3.42, 2.98, 0.12), (2.72, 2.98, 0.12), (1.60, 2.20, 0.25), (-0.95, 2.05, 0.10)], segs=4)
part("side_plates", "paint_yellow", [prism(cheek, "x", 0.56 * k - 0.030, 0.56 * k + 0.030) for k in SIDES], [frame(cheek, offset(cheek, -0.035), "x", 0.56 * k - 0.055, 0.56 * k + 0.055) for k in SIDES], [box(1.06, 4.85, 0.06, (0, 1.48, 1.655)), box(1.06, 0.07, 0.62, (0, 2.60, 1.99)), box(1.06, 0.30, 0.10, (0, 3.93, 1.67)), box(1.06, 0.07, 0.36, (0, 0.55, 1.87))], [cyl(0.17, 0.13, "x", (0.56 * k, *FOOT), 22, 0.01) for k in SIDES], [cyl(0.15, 0.13, "x", (0.56 * k, -0.45, 1.88), 22, 0.01) for k in SIDES], [box(0.36, 0.12, 0.09, (-0.76, y, 1.70)) for y in (1.2, 2.7)], detail=1.2)
house = bevel(box(0.76, 2.06, 1.00, (-1.01, 1.95, 2.20)), (lambda p, d: p.x < -1.3 and p.z > 2.6, 0.16), (lambda p, d: p.z > 2.6 or abs(d.z) > 0.9, 0.06), segs=5)
part("engine", "paint_yellow", cut(house, [ring(rect(0.94, 0.72, (y, 2.14), 0.03), 0.007, "x", -1.42, -1.375) for y in (1.46, 2.44)], [box(0.05, 0.70, 0.34, (-1.385, y, 2.20), 0.01) for y in (1.46, 2.44)], [box(0.03, 0.10, 0.07, (-1.385, y, 1.92), 0.008) for y in (1.86, 2.04)]), detail=1.5)
part("eng_louvres", "metal_black", [move(rot(box(0.040, 0.698, 0.006), 0, -38), -1.378, y, 2.06 + 0.036 * i) for y in (1.46, 2.44) for i in range(9)], [box(0.012, 0.075, 0.022, (-1.377, y, 1.92), 0.004) for y in (1.86, 2.04)], detail=0.6)
part("eng_stack", "metal_rusty", tube([(-0.86, 2.70, 2.68), (-0.86, 2.70, 3.00), (-0.86, 2.80, 3.12)], 0.045, 14, 0.07), detail=0.7)
part("rail", "metal_galvanised", [rail((-1.18, 1.05, 2.68), (-1.18, 1.05, 3.18), (-1.18, 2.55, 3.18), (-1.18, 2.55, 2.68)), rail((-1.18, 1.80, 2.68), (-1.18, 1.80, 3.18))])
part("weights", "paint_grey", [cut(pillow(heap_plan(1.35, 3.99, 4.90), "z", 1.7205 + 0.312 * i, 2.031 + 0.312 * i, 0.018, 2), [box(0.20, 0.30, 0.07, (0.80 * k, 4.86, 1.90 + 0.312 * i), 0.01) for k in SIDES]) for i in range(4)], detail=1.1)
part("weight_rods", "metal_zinc", [cyl(0.030, 0.10, "z", (0.95 * k, 4.38, 2.98), 14) for k in SIDES], [box(0.14, 0.14, 0.02, (0.95 * k, 4.38, 2.974)) for k in SIDES], [cyl(0.045, 0.05, "z", (0.95 * k, 4.38, 3.01), 6) for k in SIDES])
part("weight_mark", "stripe_red_white", box(1.60, 0.006, 0.17, (0, 4.902, 2.505)))
part("weight_words", "paint_decal", [move(rot(letters("60 T", 0.15), z=180), 0, 4.9015, 2.19)])
part("drum", "metal_worn", cyl(0.235, 0.86, "x", (0, 3.52, 2.13), 34), cyl(0.06, 1.24, "x", (0, 3.52, 2.13), 18), [cyl(0.36, 0.035, "x", (0.43 * k, 3.52, 2.13), 38) for k in SIDES], detail=0.7)
part("wraps", "metal_zinc", outwards(turned([(-0.41 + 0.82 * i / 24, 0.236 + (0.022 if i % 2 else 0.006)) for i in range(25)] + [(0.41, 0.230), (-0.41, 0.230)], 14, "x", (0, 3.52, 2.13))), detail=0.6)

# --- Operator's cab, that hangs at the side of the boom
op_bend = Bend(op_how, x=(0.75, 0.9, 1.08, 1.26, 1.41), y=steps(-1.50, -0.75, 0.19), z=(1.9, 2.3, 2.6, 2.9, 3.1))
op_line = fillet(op_side, segs=5)
op_screen = fillet([(0.745, 1.90, 0.05), (1.415, 1.90, 0.05), (1.415, 3.07, 0.08), (0.745, 3.07, 0.08)], segs=4)
op_door = fillet([(-0.86, 1.70, 0.04), (0.10, 1.70, 0.04), (0.10, 3.13, 0.06), (-0.86, 3.13, 0.06)], segs=4)
op_near = fillet([(-0.80, 2.02, 0.05), (0.04, 2.02, 0.05), (0.04, 3.06, 0.06), (-0.80, 3.06, 0.06)], segs=4)
op_front = fillet([(-1.34, 2.02, 0.06), (-0.93, 2.02, 0.05), (-0.93, 3.06, 0.05), (-1.10, 2.98, 0.10), (-1.36, 2.38, 0.4)], segs=5)
op_far = fillet([(-1.34, 2.02, 0.06), (0.04, 2.02, 0.05), (0.04, 3.06, 0.06), (-0.93, 3.06, 0.2), (-1.10, 2.98, 0.10), (-1.36, 2.38, 0.4)], segs=5)
op_at = lambda x, s, h: op_bend.point(x, float(np.interp(1.90 + s, (1.85, 2.35, 2.70, 3.0), (-1.49, -1.485, -1.40, -1.28))) - h, 1.90 + s)  # noqa: E731
cabin("paint_white", op_line, 0.66, 1.50, op_bend, front=(op_screen,), back=(rect(0.60, 0.62, (1.08, 2.62), 0.06),), left=(op_near, op_front), right=(op_far,), top=(rect(0.56, 0.72, (1.08, -0.46), 0.05),), doors=((1, op_door),), name="opcab", wipe=[(*op_at(1.25, 0, 0), 0.80)], cuts=[box(0.05, 0.12, 0.08, (1.50, -0.74, 1.88), 0.012)])
part("op_mount", "metal_black", box(0.50, 0.90, 0.10, (0.87, -0.35, 1.610)), box(0.26, 0.12, 0.10, (0.74, -0.95, 1.61)), detail=0.5)
part("op_handle", "plastic_black", op_bend([box(0.018, 0.10, 0.028, (1.488, -0.74, 1.88), 0.005)]))
part("op_floor", "plastic_dash", op_bend(box(0.73, 1.44, 0.03, (1.08, -0.62, 1.705)), fine=False), detail=0.4)
a, b = seat(1.08, -0.42, 2.10)
part("op_seat", "fabric_seat", a, detail=0.5)
part("op_base", "plastic_black", b, box(0.32, 0.32, 0.24, (1.08, -0.42, 1.83)), [bevel(box(0.12, 0.42, 0.16, (1.08 + 0.30 * k, -0.52, 2.12)), (lambda p, d: True, 0.025), segs=2) for k in SIDES], [box(0.08, 0.08, 0.34, (1.08 + 0.30 * k, -0.40, 1.88)) for k in SIDES], detail=0.5)
part("sticks", "plastic_black", [tube([(1.08 + 0.30 * k, -0.66, 2.19), (1.08 + 0.30 * k, -0.68, 2.30)], 0.012, 8) for k in SIDES], [move(rot(bevel(box(0.042, 0.050, 0.11), (lambda p, d: True, 0.016), segs=2), -8), 1.08 + 0.30 * k, -0.685, 2.345) for k in SIDES], bevel(box(0.36, 0.06, 0.22, (1.08, -1.18, 2.16)), (lambda p, d: True, 0.015), segs=2), box(0.08, 0.06, 0.36, (1.08, -1.16, 1.88)))
part("op_screen", "plastic_gloss", box(0.31, 0.004, 0.17, (1.08, -1.1485, 2.16)))
part("op_wiper", "plastic_black", wiper(op_at, 1.25, 1.12, 0.42, (1.14, 0.12), (1.09, 0.72)))
lamps = [work_lamp(x, -1.02, 3.285, 1, -6) for x in (0.86, 1.30)]
part("op_lamps", "plastic_black", [a for a, _ in lamps], [box(0.03, 0.03, 0.10, (x, -0.985, 3.215)) for x in (0.86, 1.30)])
part("op_lens", "lamp_head", [b for _, b in lamps])
part("op_mirror", "plastic_black", [m for m, _ in [mirror_head(1.66, -1.30, 2.62, 0.18, 0.30)]], tube([op_bend.point(1.49, -1.18, 2.78), (1.60, -1.30, 2.84), (1.66, -1.33, 2.74)], 0.012, 8, 0.05))
part("op_mirror_g", "chrome_mirror", mirror_head(1.66, -1.30, 2.62, 0.18, 0.30)[1])

# --- Boom: four sections with rounded bellies, collars, its ram, the lattice jib folded at its side
part("sections", "paint_yellow", [on_boom(prism(section(w, h), "z", a, b)) for w, h, a, b in SECTIONS], sharp=25, detail=1.3)
part("collars", "paint_dark", [on_boom(prism(section(w + 0.075, h + 0.075), "z", z - 0.17, z)) for w, h, _, z in SECTIONS[:3]], [on_boom(box(0.16, 0.05, 0.10, (x * w, h * 0.5 + 0.058, z - 0.06), 0.008)) for w, h, _, z in SECTIONS[:3] for x in (-0.25, 0.25)])
eye = (by(-0.80, 5.4), bz(-0.80, 5.4))
part("ears", "paint_yellow", [on_boom(prism(hull((-0.42, 5.4), (-0.80, 5.4), 0.34, 0.12), "x", k * 0.175, k * 0.225)) for k in SIDES], [cyl(0.115, 0.07, "x", (0.225 * k, *eye), 24, 0.008) for k in SIDES])
painted, bright, dark, mouths = ram((-0.45, 1.88), eye, 0, 0.150, 0.100, 0.70)
part("rams", "paint_yellow", painted)
part("rods", "chrome_rod", bright)
part("glands", "metal_black", dark)
part("pins", "metal_zinc", pin(-0.66, 0.66, FOOT, 0.075), pin(-0.66, 0.66, (-0.45, 1.88), 0.070), pin(-0.285, 0.285, eye, 0.060), [on_boom(cyl(r, 0.47, "x", (0, y, z), 18)) for y, z, r in ((-0.62, 33.10, 0.04), (0.30, 33.38, 0.035))])
chords = [(0.60, -0.30), (0.60, 0.30), (0.98, 0.0)]
rung = lambda i: 1.6 + 0.65 * i  # noqa: E731
lace = [tube([(x, y, 1.6), (x, y, 9.4)], 0.032, 9) for x, y in chords]
lace += [tube([(0.60, -0.30 if i % 2 == 0 else 0.30, rung(i)), (0.60, 0.30 if i % 2 == 0 else -0.30, rung(i + 1))], 0.016, 6) for i in range(12)]
lace += [tube([(0.60, 0.30 * s, rung(i)), (0.98, 0, rung(i + 0.5)), (0.60, 0.30 * s, rung(i + 1))], 0.016, 6) for i in range(12) for s in SIDES]
part("jib", "paint_yellow", [on_boom(m) for m in lace], detail=0.8)
part("jib_lugs", "metal_black", [on_boom(box(0.18, 0.12, 0.12, (0.50, 0.30, z), 0.01)) for z in (2.4, 5.6, 8.8)])
words = []
for k in SIDES:
    m = letters("60 T", 0.34)
    m.transform(Matrix.Rotation(rad(90 * k), 4, "Z"))
    m = rot(m, x=90)
    words.append(on_boom(move(m, 0.4315 * k, 0.21, 7.6 if k < 0 else 9.75)))
part("words", "paint_decal", words)

# --- Head: sheaves, ropes, hook block
part("head", "paint_yellow", [on_boom(prism(fillet([(-0.86, 32.80), (0.42, 32.75), (0.42, 33.55), (-0.10, 33.75), (-0.86, 33.42)], 0.10, 4), "x", 0.20 * k - 0.022, 0.20 * k + 0.022)) for k in SIDES], [on_boom(box(0.38, 0.16, 0.06, (0, 0.06, 33.60)))])
groove = lambda r: [(-0.026, 0), (-0.026, r), (-0.014, r), (0, r - 0.02), (0.014, r), (0.026, r), (0.026, 0)]  # noqa: E731
FALLS = (-0.10, -0.035, 0.03, 0.095)
part("sheaves", "metal_worn", [on_boom(turned(groove(0.21), 22, "x", (x, -0.62, 33.10))) for x in FALLS], [on_boom(turned(groove(0.19), 22, "x", (0, 0.30, 33.38)))], detail=0.6)
part("ropes", "metal_black", tube([(0, 3.52 + 0.25, 2.13), (0, by(0.72, 0.2), bz(0.72, 0.2)), (0, by(0.66, 10.2), bz(0.66, 10.2)), (0, by(0.50, 33.40), bz(0.50, 33.40)), (0, by(0.30, 33.58), bz(0.30, 33.58)), (0, by(-0.30, 33.32), bz(-0.30, 33.32))], 0.012, 6), detail=0.5)
carried_by("hook")
part("falls", "metal_black", [tube([(x, hy + 0.2 * j, hz), (x, hy + 0.2 * j, hook_z + 0.35)], 0.012, 6) for x in FALLS for j in SIDES], detail=0.5)
part("hook_sheaves", "metal_worn", [cyl(0.215, 0.05, "x", (x, hy, hook_z + 0.33), 28) for x in FALLS], detail=0.6)
part("hook_block", "paint_yellow", [bevel(prism(fillet([(hy - 0.27, hook_z + 0.36), (hy - 0.15, hook_z - 0.12), (hy + 0.15, hook_z - 0.12), (hy + 0.27, hook_z + 0.36), (hy + 0.16, hook_z + 0.62), (hy - 0.16, hook_z + 0.62)], 0.07, 4), "x", 0.165 * k - 0.022, 0.165 * k + 0.022), (lambda p, d: abs(d.x) < 0.3, 0.006), segs=1) for k in SIDES], [box(0.36, 0.20, 0.12, (0, hy, hook_z - 0.10), 0.015)])
part("hook_bolts", "metal_zinc", cyl(0.045, 0.42, "x", (0, hy, hook_z + 0.33), 18))
part("hook_mark", "stripe_yellow_black", [box(0.004, 0.22, 0.16, (0.189 * k, hy, hook_z + 0.10)) for k in SIDES])
curl = [(0, hy, hook_z - 0.13), (0, hy, hook_z - 0.33)] + [(0, hy + 0.15 * sin(a), hook_z - 0.50 + 0.15 * cos(a)) for a in np.linspace(20, 290, 12)]
part("hook", "metal_worn", outwards(loft([[(0.045 * f * cos(t), q[1] + 0.045 * f * sin(t) * n_[0], q[2] + 0.045 * f * sin(t) * n_[1]) for t in range(0, 360, 36)] for q, f, n_ in [(p, 1.0 - 0.45 * max(0, (i - 9) / 4), ((lambda w: (w[1], -w[0]))(((Vector(curl[min(i + 1, len(curl) - 1)]) - Vector(curl[max(i - 1, 0)])).normalized().yz)))) for i, p in enumerate(curl)]])))
px, pz = by(0.10, 33.6), bz(0.10, 33.6)
carried_by("top")
part("lamp_post", "metal_zinc", cyl(0.022, 1.05, "z", (0, px, pz + 0.48), 12))
part("red_foot", "plastic_black", cyl(0.075, 0.05, "z", (0, px, pz + 1.02), 22, 0.008))
part("red", "lamp_red", turned([(0.045, 0), (0.045, 0.085), (0.08, 0.090), (0.18, 0.085), (0.225, 0.062), (0.235, 0)], 24, "z", (0, px, pz + 1.0)))
wave = lambda u, v: (0.10 * u ** 0.8 * math.sin(6.2 * u + 1.1 * v), px + 0.022 + 0.96 * u, pz + 0.17 + 0.72 * v - 0.06 * u * u)  # noqa: E731
flags = flag(wave, 4, 3)
FINISHES["fabric_orange"], FINISHES["fabric_white"] = dict(color=(0.98, 0.36, 0.04), rough=0.8), dict(color=(0.90, 0.90, 0.88), rough=0.85)
part("flag_o", "fabric_orange", flags[0], sharp=60)
part("flag_w", "fabric_white", flags[1], sharp=60)

carried_by(None)
# --- Wheels, 2 cm off the ground, as on a real lift
at = standing(1.115, AXLES, R + 0.02)
part("tyre", "rubber_tyre", big_tyre(0.625, 0.215, 0.33, 24), at=at, sharp=40)
part("tread", "rubber_tyre", chevrons(0.625, 0.215, 10, 0.022, 0.060), at=at, detail=0.7)
part("rim", "metal_rim", dished_rim(0.33, 0.215, 0.06, 18), at=at)
part("hub", "paint_dark", cyl(0.115, 0.10, "x", (0.165, 0, 0), 15, 0.02), cyl(0.085, 0.05, "x", (0.225, 0, 0), 12, 0.012), at=at)
part("nut", "metal_zinc", ring_bolts(0.165, 0.150, 7, 0.018), at=at)
save()
