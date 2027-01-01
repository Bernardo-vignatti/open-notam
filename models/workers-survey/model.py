# texture: 2048
# Two surveyors: one reads the instrument on its tripod, one waits with the staff and looks at where it has to go. Metres, Z up, they face -Y.
# standing apart: 2
# one body: a_, b_
# joined: a_* a_*, b_* b_*, leg_* leg_*, leg_* head_plate, body_* body_*, shoes shoes, shoes leg_*, clamps leg_*, clamps clamps, staff staff, staff_* staff, screw head_plate, screw body_*
from acts import *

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

# --- In 15 seconds: reads, stands up and waves the staff to the side, reads again, and lifts a thumb. The other carries the staff there and back, and keeps it still
SECONDS, STAFF = 15, Matrix.Translation(POLE)


def read(second, sign=None, turned_=0, **how):
    """sign: where the left hand is when it tells the other one something, and which way the fingers and the palm are."""
    up = sign is not None
    given = dict(hips=(0, 0.105, 0.868), lean=21, bend=0.6, feet=((-0.15, 0.10, SOLE, -14, 0), (0.14, 0.01, SOLE, 10, 0)), nod=-12, knees=((-0.25, -1, 0), (0.25, -1, 0))) | (dict(hips=(0, 0.095, None), lean=5, nod=0, face=44, turn=8) if up else {}) | how
    left = lambda b: Hand(sign[0], sign[1], sign[2], curl=[(5, 8, 5)] * 4, thumb=(8, 6, 6, 6), axis=sign[1], free=40) if up else pinch(b, "L", KNOBS[1], (-0.55, -0.80, 0.15), (-0.45, 0.25, -0.8), (1, 0, 0))  # noqa: E731
    return second, lambda b: Stance(b, hands=(pinch(b, "R", KNOBS[0] if not up else KNOBS[0] + Vector((-0.02, 0.06, 0.02)), (0.55, -0.80, 0.10), (0.45, 0.25, -0.8), (1, 0, 0)), left(b)), **given)


OVER, MORE = ((0.37, -0.33, 1.33), (0.55, -0.60, 0.60), (0.80, 0.10, -0.60)), ((0.49, -0.27, 1.40), (0.85, -0.35, 0.40), (0.35, 0.10, -0.90))
reads = Act(reader, SECONDS, read(0), read(1.4, nod=-14, lean=22), read(2.6), read(3.8, OVER), read(4.4, MORE), read(5.0, OVER), read(5.6, MORE), read(6.2, OVER), read(6.8, MORE, face=48), read(8.2), read(9.8, nod=-14, lean=22), read(11.0), read(12.0, ((0.38, -0.36, 1.46), (0.10, -0.25, 1.0), (0.10, -1, -0.2))), read(13.0, ((0.385, -0.35, 1.49), (0.25, -0.25, 1.0), (0.10, -1, -0.2)), face=46), read(14.2),
            more=breathing(SECONDS, 3.7, 0.5, 0.9, 12))


def keep(second, x=0.0, up=0.0, tip=0.0, feet=((-0.15, 0.03, 0, -20), (0.14, -0.04, 0, 12)), **how):
    """x: how far the staff and the one who holds it have gone to the side. feet: x, y, how high and which way."""
    at = Matrix.Translation(POLE + Vector((x, 0, up))) @ Matrix.Rotation(rad(tip), 4, "Y")
    given = dict(hips=(-0.02 + x, 0.01, None), lean=1, roll=-3, turn=-6, nod=3, face=-16) | how
    grip = at @ Vector((0, 0, 1.24))
    return second, lambda b: Stance(b, hands=(grasp(b, "R", grip, at.to_3x3() @ Vector((0, 0, 1)), (-0.9, 0.1, 0), 0.016), loose(1)), feet=tuple((fx, fy, SOLE + fz, yaw, 8 if fz else 0) for fx, fy, fz, yaw in feet), **given), {"b_staff": at}


R, L = (-0.15, 0.03, 0, -20), (0.14, -0.04, 0, 12)
by = lambda foot, x, up=0: (foot[0] + x, foot[1], up, foot[3])  # noqa: E731
GO = -0.30
keeps = Act(helper, SECONDS, keep(0), keep(2.4, face=-22), keep(4.6, face=-38, nod=0), keep(5.3, face=-40, nod=0), keep(5.7, GO * 0.25, 0.06, 2, (by(R, GO * 0.5, 0.06), L), face=-30, nod=8), keep(6.05, GO * 0.55, 0.08, 1, (by(R, GO), L), face=-22, nod=16), keep(6.45, GO * 0.85, 0.05, 0, (by(R, GO), by(L, GO * 0.5, 0.06)), face=-20, nod=20),
            keep(6.85, GO, 0, 0, (by(R, GO), by(L, GO)), face=-22, nod=18), keep(8.0, GO, 0, 0, (by(R, GO), by(L, GO)), face=-6, nod=-10), keep(9.4, GO, 0, 0, (by(R, GO), by(L, GO)), face=-20, nod=4), keep(12.4, GO, 0, 0, (by(R, GO), by(L, GO)), face=-38, nod=0), keep(13.1, GO, 0, 0, (by(R, GO), by(L, GO)), face=-38, nod=8),
            keep(13.5, GO * 0.75, 0.06, -2, (by(R, GO), by(L, GO * 0.5, 0.06)), face=-20, nod=12), keep(13.9, GO * 0.45, 0.08, -1, (by(R, GO), by(L, 0)), face=-14, nod=16), keep(14.25, GO * 0.15, 0.05, 0, (by(R, GO * 0.5, 0.06), by(L, 0)), face=-14, nod=16), keep(14.65),
            tools={"b_staff": STAFF}, holds=("b_staff", None), firm="R", more=breathing(SECONDS, 3, 0.7, 1.8, 13))
alive(reads, keeps)

legs = [(STAND + Vector((0.075 * sin(a), 0.075 * cos(a), -0.03)), Vector((STAND.x + 0.50 * sin(a), STAND.y + 0.50 * cos(a), 0.02))) for a in (60, 180, 300)]
if LOD:
    if LOD == 2:
        part("tripod", "paint_yellow", [tube([a, b], 0.022, 4) for a, b in legs])
        part("instrument", "plastic_black", box(0.16, 0.14, 0.30, tuple(STAND + Vector((0, 0, 0.17)))))
        part("staff", "plastic_orange", tube([POLE, POLE + Vector((0, 0, 2.05))], 0.016, 5), at=[WAIT], moves="b_staff")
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

carried_by("b_staff")
# --- The staff: orange and white pole with a level, and the prism on top
pole = lambda z0, z1, r=0.0125: cyl(r, z1 - z0, "z", (POLE.x, POLE.y, (z0 + z1) / 2), 16)  # noqa: E731
part("staff", "reflect_white", [pole(z, z + 0.25) for z in np.arange(0.06, 1.95, 0.5)], at=[WAIT])
part("staff_red", "reflect_red", [pole(z, z + 0.25) for z in np.arange(0.31, 1.95, 0.5)], at=[WAIT])
part("staff_tip", "metal_zinc", turned([(0, 0), (0.05, 0.0115), (0.062, 0.0125), (0.062, 0)], 14, "z", (POLE.x, POLE.y, 0.001)), at=[WAIT])
part("staff_level", "plastic_black", cyl(0.018, 0.022, "z", (POLE.x - 0.032, POLE.y, 1.42), 16, 0.003), box(0.030, 0.022, 0.014, (POLE.x - 0.012, POLE.y, 1.42), 0.002), at=[WAIT])
part("staff_prism", "plastic_orange", turned([(-0.018, 0), (-0.018, 0.034), (0.010, 0.038), (0.022, 0.024), (0.022, 0)], 24, "y", (POLE.x, POLE.y, 2.105)), cyl(0.0125, 0.075, "z", (POLE.x, POLE.y, 2.085 - 0.035), 14), at=[WAIT])
part("staff_glass", "chrome_mirror", cyl(0.028, 0.004, "y", (POLE.x, POLE.y - 0.0185, 2.105), 22), at=[WAIT])
save()
