# texture: 4096
# North American dump truck, 6x4: day cab behind a long hood, upright exhaust, and a square steel body with a shield over the cab, empty or heaped with earth, which it tips. Metres, Z up, it drives to -Y.
# in the air: run_lumps*
# joined: beacon* *, strobe* *, led_* *, bar_a* *, bar_b* *, tread tyre, lamp_cover lamp_box, lamp_back lamp_box, frame frame, wheel wheel, disc disc, mirrors mirrors, fenders cab, dash wheel, door_bars panes, frame drum_r, frame drum, drum_r rim_in, stones stones, stones load, mirror_arms visor, springs springs, silencer silencer_arms, side_guard_arms side_guard_arms, wheel *, gauges* *, dials* *, needles* *, pedals *, gear* *, radio* *, door_rest *, seats seats, belts *, buckles *, glove *, grille_mesh grille_mesh, steps tanks, steps steps, lamp_feet *, hood hood, tank_straps tanks, stack_arms stack, stack_guard stack, visor cab, gate gate, posts body, body rails, board_ties board, seals panes, engine_mounts frame, spring_pads springs, frame ram_ears, ram ram, ram stage*, stage* stage*, ram_ears ram, ram_ears stage*, ram_ears bed_beams, ram_ears ram_ears, runs* *, run_lumps* *, load *, stones *
from hood import *
from tipper import FRONT, heaped, rams, runs, tips

REAR = 4.095                           # where the gate closes it
WIDE, LOW, HIGH = 1.215, 1.215, 2.480   # half the width of the body, its floor, and its top rail
POSTS = (-1.16, -0.50, 0.17, 0.84, 1.51, 2.18, 2.85, 3.52)

tips(rolling())
if LOD:
    far(frame=[box(0.94, 5.2, 0.16, (0, 1.40, 1.12)), box(0.55, 0.64, 0.55, (-0.95, -1.12, 0.76)), box(0.25, 0.70, 0.52, (-0.86, -0.28, 0.76))])
    carried_by("body")
    if LOD == 2:
        part("body", "paint_grey", cut(box(2 * WIDE, 5.40, HIGH - LOW + 0.02, (0, 1.44, (LOW + HIGH) / 2)), box(2.31, 5.28, 2, (0, 1.44, LOW + 1.06))), [box(0.065, 0.10, 1.10, (1.243 * k, y, 1.84)) for k in SIDES for y in POSTS[::2]] + [box(0.12, 5.46, 0.13, (1.215 * k, 1.44, 2.44)) for k in SIDES], prism([(-1.26, 2.40), (-1.32, 2.98), (-1.96, 3.09), (-1.955, 3.14), (-1.26, 3.01), (-1.20, 2.40)], "x", -0.98, 0.98))
        part("load", "earth_soil", outwards(loft([[(x, y, z) for x, z in ((-1.14, 1.9), (-1.14, 2.10), (-0.75, 2.15 + 0.62 * h), (0, 2.15 + 0.68 * h), (0.75, 2.12 + 0.60 * h), (1.14, 2.10), (1.14, 1.9))] for y, h in ((-1.19, 0.15), (-0.2, 0.75), (0.9, 1.0), (2.2, 0.95), (3.2, 0.6), (4.05, 0.1))])), moves="load")
        part("beacon", "lamp_beacon", [cyl(0.066, 0.17, "z", (0.80 * k, -1.86, 3.20), 7) for k in SIDES])
    else:
        part("body", "paint_grey", box(2.48, 5.4, 1.28, (0, 1.44, 1.84)))
        part("load", "earth_soil", prism([(-1.0, 2.44), (0.4, 2.76), (2.4, 2.76), (3.9, 2.44)], "x", -0.95, 0.95), moves="load")
        part("beacon", "lamp_beacon", prism([(-1.93, 3.12), (-1.79, 3.12), (-1.86, 3.30)], "x", -0.85, 0.85))
    save()

cab()
chassis()
left_side()

# --- Body: flat sides with posts, a boxed rail on top and another that sheds the earth below, a front that goes up to the shield
carried_by("body")
soft = lambda m, r=0.010, n=1: bevel(m, (lambda p, d: True, r), segs=n)  # noqa: E731
wall = 0.055
part("body", "paint_grey", cut(box(2 * WIDE, REAR - FRONT + 0.01, HIGH - LOW - 0.05, (0, (FRONT + REAR) / 2 - 0.005, (LOW + HIGH) / 2 - 0.02)), box(2 * (WIDE - wall), 7, 2, (0, FRONT + 0.0205 + 3.5, LOW + 1.05))), detail=2.0)
part("posts", "paint_grey", [bevel(prism([(k * 1.212, LOW + 0.105), (k * 1.262, LOW + 0.125), (k * 1.262, HIGH - 0.105), (k * 1.212, HIGH - 0.085)], "y", y - 0.055, y + 0.055), (lambda p, d: abs(p.x) > 1.25, 0.014), segs=2) for k in SIDES for y in POSTS])
part("rails", "paint_grey", [soft(box(0.125, REAR - FRONT + 0.06, 0.110, (1.208 * k, (FRONT + REAR) / 2 + 0.02, HIGH - 0.040)), 0.014, 2) for k in SIDES] + [bevel(prism([(k * 1.212, LOW - 0.03), (k * 1.270, LOW - 0.03), (k * 1.270, LOW + 0.045), (k * 1.212, LOW + 0.110)], "y", FRONT, REAR), (lambda p, d: abs(p.x) > 1.25, 0.008), segs=1) for k in SIDES])
part("corner_posts", "paint_grey", [soft(box(0.105, 0.120, HIGH - LOW + 0.10, (1.222 * k, REAR - 0.045, (LOW + HIGH) / 2 + 0.03)), 0.014, 2) for k in SIDES])
part("bed_beams", "metal_black", [box(0.10, 5.20, 0.165, (0.42 * k, 1.40, 1.1125)) for k in SIDES] + [box(2.36, 0.075, 0.050, (0, y, 1.1965)) for y in np.arange(-1.12, 3.95, 0.3330)], detail=0.5)
shield = fillet([(FRONT - 0.014, 2.36), (-1.290, 2.975, 0.05), (-1.965, 3.085), (-1.960, 3.110), (-1.268, 2.998, 0.05), (FRONT + 0.006, 2.36)], segs=3)
lip_ = bevel(box(2.00, 0.060, 0.075, (0, -1.972, 3.096)), (lambda p, d: True, 0.012), segs=2)
part("shield", "paint_grey", [prism(shield, "x", -0.985, 0.985), lip_] + [bevel(prism([(FRONT - 0.080, 1.26), (FRONT - 0.080, 2.34), (-1.370, 2.955), (-1.945, 3.050), (-1.940, 3.086), (-1.286, 2.974), (FRONT - 0.010, 2.36), (FRONT - 0.006, 1.26)], "x", x - 0.040, x + 0.040), (lambda p, d: abs(d.x) < 0.5 and p.y < FRONT - 0.05, 0.010), segs=1) for x in (-0.90, -0.30, 0.30, 0.90)])
gate_y = REAR + 0.018
part("gate", "paint_grey", [soft(box(2.300, 0.030, 1.235, (0, gate_y, LOW + 0.625)), 0.006)] + [soft(box(0.100, 0.062, 1.10, (x, gate_y + 0.040, LOW + 0.640)), 0.012, 2) for x in (-0.66, 0, 0.66)] + [soft(box(2.260, 0.070, 0.110, (0, gate_y + 0.042, LOW + z)), 0.012, 2) for z in (0.065, 1.180)], detail=1.4, moves="gate")
part("gate_pins", "metal_zinc", [m for k in SIDES for m in (cyl(0.030, 0.200, "x", (1.180 * k, gate_y + 0.045, HIGH + 0.085), 14), soft(box(0.030, 0.17, 0.150, (1.250 * k, gate_y - 0.030, HIGH + 0.065)), 0.010), soft(box(0.040, 0.070, 0.170, (1.105 * k, gate_y + 0.045, HIGH + 0.020)), 0.010), soft(box(0.050, 0.150, 0.050, (1.190 * k, gate_y + 0.040, LOW + 0.020)), 0.010), tube([(1.295 * k, gate_y - 0.05, LOW + 0.02), (1.295 * k, gate_y - 0.05, LOW + 0.30)], 0.013, 8))] + [box(0.060, 0.030, 0.040, (1.275 * k, gate_y - 0.050, LOW + 0.20)) for k in SIDES])
part("board", "wood_plank", [soft(box(0.046, REAR - FRONT - 0.10, 0.145, (1.208 * k, (FRONT + REAR) / 2, HIGH + 0.0885)), 0.005) for k in SIDES], detail=1.0)
part("board_ties", "metal_black", [box(0.066, 0.050, 0.120, (1.208 * k, y, HIGH + 0.065)) for k in SIDES for y in (-1.00, 0.60, 2.20, 3.70)], detail=0.4)
beacons([(0.80 * k, -1.860, 3.100) for k in SIDES], "dome")
part("lamp_feet", "metal_black", [box(0.15, 0.15, 0.040, (0.80 * k, -1.860, 3.085)) for k in SIDES], detail=0.4)
part("side_tape", "reflect_red", [box(0.004, 0.30, 0.050, (1.2715 * k, -0.83 + 0.67 * i, 1.2250)) for k in SIDES for i in range(7)])
part("side_marks", "lamp_amber", [bevel(box(0.020, 0.090, 0.036, (1.2780 * k, y, 1.2280)), (lambda p, d: True, 0.006), segs=1) for k in SIDES for y in (-1.17, 1.35)], detail=0.5)
rams()
carried_by("load")
heaped("earth_soil", "earth_stone", 40, hold=rect(2 * (WIDE - wall), 3.0, (0, LOW + 0.05 + 1.5), 0.01))
carried_by(None)
runs("earth_soil", 0.80)

# --- The rest of the lorry
rear()
part("toolbox", "metal_aluminium", [soft(box(0.50, 0.78, 0.48, (0.93, -0.60, 0.77)), 0.018, 2)])
part("toolbox_door", "metal_black", [box(0.010, 0.64, 0.008, (1.1815, -0.60, 0.965)), box(0.022, 0.10, 0.040, (1.186, -0.60, 0.90), 0.006)] + [box(0.224, 0.06, 0.10, (0.578, -0.60 + 0.28 * j, 0.80)) for j in SIDES], detail=0.5)
wheels(fine=False)
save()
