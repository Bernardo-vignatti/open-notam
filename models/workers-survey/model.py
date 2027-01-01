# texture: 2048
# Two surveyors: one reads the instrument on its tripod, one waits with the staff and looks at where it has to go. Metres, Z up, they face -Y.
# standing apart: 2
# one body: a_, b_
# joined: a_* a_*, b_* b_*, leg_* leg_*, leg_* head_plate, body_* body_*, shoes shoes, shoes leg_*, clamps leg_*, clamps clamps, staff staff, staff_* staff, screw head_plate, screw body_*
from people import *

LOOK, WAIT = spot(-0.42, 0.17, 0), spot(0.72, 0.10, 26)
STAND = Vector((-0.42, -0.36, 1.19))                # the top of the tripod
KNOBS = [STAND + Vector((-0.094, 0.018, 0.20)) - LOOK.translation, STAND + Vector((0.100, -0.02, 0.078)) - LOOK.translation]
reader = Worker("a", LOOK, dict(man=0, age=33, kin=(0, 0.75, 0.25), tall=0.25, l_cheek_bones_incr=0.4, r_cheek_bones_incr=0.4),
                lambda b: Stance(b, (0, 0.105, 0.868), lean=21, bend=0.6, feet=((-0.15, 0.10, SOLE, -14, 0), (0.14, 0.01, SOLE, 10, 0)), nod=-12, knees=((-0.25, -1, 0), (0.25, -1, 0)),
                                 hands=(pinch(b, "R", KNOBS[0], (0.55, -0.80, 0.10), (0.45, 0.25, -0.8), (1, 0, 0)), pinch(b, "L", KNOBS[1], (-0.55, -0.80, 0.15), (-0.45, 0.25, -0.8), (1, 0, 0)))),
                bun=True, vest="fabric_orange", hat="shell_white", gloves=None, glass=None, shirt="fabric_navy", legs="fabric_khaki", hair="fabric_hair_black")
POLE = Vector((-0.235, -0.375, 0))
helper = Worker("b", WAIT, dict(man=1, age=27, kin=(0.5, 0, 0.5), muscle=0.3, tall=0.3, head_oval=0.5),
                lambda b: Stance(b, (-0.02, 0.01, None), lean=1, roll=-3, turn=-6, feet=((-0.15, 0.03, SOLE, -20, 0), (0.14, -0.04, SOLE, 12, 0)), nod=3, face=-16,
                                 hands=(grasp(b, "R", POLE + Vector((0, 0, 1.24)), (0, 0, 1), (-0.9, 0.1, 0), 0.016), loose(1))),
                vest="fabric_lime", hat="shell_blue", skin="skin_olive", sleeves="short", shirt="fabric_grey", legs="fabric_denim", hair="fabric_hair_black", glass="glass_dark")
show(reader, helper)

legs = [(STAND + Vector((0.075 * sin(a), 0.075 * cos(a), -0.03)), Vector((STAND.x + 0.50 * sin(a), STAND.y + 0.50 * cos(a), 0.02))) for a in (60, 180, 300)]
if LOD:
    if LOD == 2:
        part("tripod", "paint_yellow", [tube([a, b], 0.022, 4) for a, b in legs])
        part("instrument", "plastic_black", box(0.16, 0.14, 0.30, tuple(STAND + Vector((0, 0, 0.17)))))
        part("staff", "plastic_orange", tube([POLE, POLE + Vector((0, 0, 2.05))], 0.016, 5), at=[WAIT])
    save()

# --- Tripod: wooden rails above, one that slides out below, a steel shoe with a step
for i, (a, b) in enumerate(legs):
    way, out = (b - a).normalized(), Vector((b.x - a.x, b.y - a.y, 0)).normalized()
    side = Vector((-out.y, out.x, 0))
    part(f"leg_rails{i}", "paint_yellow", [tube([a + side * 0.030 * k, a + way * 0.66 + side * 0.019 * k], 0.0105, 8) for k in SIDES])
    part(f"leg_low{i}", "wood_handle", tube([a + way * 0.40, b - way * 0.06], 0.0125, 10))
part("clamps", "plastic_black", [tube([a + (b - a) * t + Vector((-(b - a).y, (b - a).x, 0)).normalized() * 0.034 * k for k in (-1, 1)], 0.017, 8, flat=0.9) for a, b in legs for t in (0.35, 0.555)])
part("shoes", "metal_zinc", [tube([b - (b - a).normalized() * 0.075, b - (b - a).normalized() * 0.02, b + (b - a).normalized() * 0.016], 0.013, 10) for a, b in legs], [tube([b - (b - a).normalized() * 0.05, b - (b - a).normalized() * 0.05 + Vector((b.x - a.x, b.y - a.y, 0)).normalized() * 0.045], 0.007, 6) for a, b in legs])
lift = lambda *shapes: [move(m, *STAND) for m in each(shapes)]  # noqa: E731
part("head_plate", "metal_aluminium", lift(prism(fillet([(0.105 * sin(a), 0.105 * cos(a), 0.03) for a in (60, 180, 300)]), "z", -0.045, -0.006)))
part("screw", "metal_zinc", lift(cyl(0.013, 0.09, "z", (0, 0, -0.07), 14), cyl(0.024, 0.022, "z", (0, 0, -0.105), 18, 0.003)))
# --- The instrument: three screws to level it, a base that turns, two standards, and the telescope between them
part("body_base", "plastic_black", lift(cyl(0.055, 0.012, "z", (0, 0, 0), 28, 0.002), [cyl(0.014, 0.030, "z", (0.040 * sin(a), 0.040 * cos(a), 0.018), 14, 0.002) for a in (0, 120, 240)], cyl(0.052, 0.014, "z", (0, 0, 0.040), 28, 0.003)))
part("body_low", "plastic_dash", lift(bevel(box(0.150, 0.120, 0.060, (0, 0, 0.078)), (lambda p, d: True, 0.012), segs=3)))
part("body_arms", "plastic_dash", lift([bevel(prism(fillet([(-0.056, 0.10), (0.056, 0.10), (0.050, 0.245, 0.02), (0.028, 0.285, 0.03), (-0.028, 0.285, 0.03), (-0.050, 0.245, 0.02)]), "x", 0.048 * k - 0.016, 0.048 * k + 0.016), (lambda p, d: True, 0.005), segs=2) for k in SIDES]))
part("body_scope", "plastic_black", lift(turned([(-0.095, 0), (-0.095, 0.027), (-0.055, 0.031), (0.045, 0.031), (0.060, 0.020), (0.102, 0.019), (0.102, 0)], 26, "y", (0, 0, 0.222)), turned([(-0.098, 0.018), (-0.098, 0.030), (-0.088, 0.031), (-0.088, 0.018)], 26, "y", (0, 0, 0.222))))
part("body_lens", "glass_dark", lift(cyl(0.018, 0.004, "y", (0, -0.0955, 0.222), 20)))
part("body_handle", "plastic_black", lift(tube([(-0.048, 0, 0.275), (-0.048, 0, 0.325), (0.048, 0, 0.325), (0.048, 0, 0.275)], 0.009, 10, 0.018)))
part("body_screen", "glass_dark", lift(rot(box(0.078, 0.003, 0.032, (0, 0.0615, 0.080)), 0)))
part("body_knobs", "metal_zinc", lift([cyl(0.011, 0.024, "x", (0.076 * k, 0.018, z), 16, 0.002) for k, z in ((1, 0.14), (-1, 0.20), (1, 0.205))], cyl(0.010, 0.020, "x", (0.084, -0.02, 0.078), 14, 0.002)))

# --- The staff: orange and white pole with a level, and the prism on top
pole = lambda z0, z1, r=0.0125: cyl(r, z1 - z0, "z", (POLE.x, POLE.y, (z0 + z1) / 2), 16)  # noqa: E731
part("staff", "reflect_white", [pole(z, z + 0.25) for z in np.arange(0.06, 1.95, 0.5)], at=[WAIT])
part("staff_red", "reflect_red", [pole(z, z + 0.25) for z in np.arange(0.31, 1.95, 0.5)], at=[WAIT])
part("staff_tip", "metal_zinc", turned([(0, 0), (0.05, 0.0115), (0.062, 0.0125), (0.062, 0)], 14, "z", (POLE.x, POLE.y, 0.001)), at=[WAIT])
part("staff_level", "plastic_black", cyl(0.018, 0.022, "z", (POLE.x - 0.032, POLE.y, 1.42), 16, 0.003), box(0.030, 0.022, 0.014, (POLE.x - 0.012, POLE.y, 1.42), 0.002), at=[WAIT])
part("staff_prism", "plastic_orange", turned([(-0.018, 0), (-0.018, 0.034), (0.010, 0.038), (0.022, 0.024), (0.022, 0)], 24, "y", (POLE.x, POLE.y, 2.105)), cyl(0.0125, 0.075, "z", (POLE.x, POLE.y, 2.085 - 0.035), 14), at=[WAIT])
part("staff_glass", "chrome_mirror", cyl(0.028, 0.004, "y", (POLE.x, POLE.y - 0.0185, 2.105), 22), at=[WAIT])
save()
