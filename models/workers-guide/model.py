# texture: 2048
# Somebody who guides a machine that cannot see behind itself: both arms up, a light stick in each hand. Metres, Z up, facing -Y.
# one body: a_
# joined: a_* a_*, stick stick, stick_* stick, stick_* stick_*, stick* a_*
from people import *

HERE = spot(0, 0.05, 0)
hold = [Vector((-0.400, -0.335, 1.640)), Vector((0.405, -0.215, 1.800))]
ways = [Vector((-0.05, -0.62, 0.80)).normalized(), Vector((0.10, -0.22, 1)).normalized()]
guide = Worker("a", HERE, dict(man=1, age=29, kin=(0.15, 0.05, 0.8), muscle=0.35, tall=0.35, head_rectangular=0.4, nose_scale_vert_incr=0.3),
               lambda b: Stance(b, (0, 0.0, None), lean=-1, feet=((-0.17, 0.04, SOLE, -12, 0), (0.17, -0.04, SOLE, 12, 0)), nod=-2, face=6,
                                hands=tuple(grasp(b, s, p, w, (k * 0.45, 0.85, 0.1), 0.0175, slant=(-52, 52)) for s, p, w, k in zip("RL", hold, ways, SIDES)), elbows=((-1, 0.1, -0.45), (1, 0.1, -0.35))),
               vest="fabric_lime", hat="shell_orange", muffs=True, glass="glass_lens", shirt="fabric_navy", legs="fabric_navy", hair="fabric_hair")
show(guide)
if LOD:
    if LOD == 2:
        part("sticks", "lamp_wand", [tube([p, p + w * 0.42], 0.02, 5) for p, w in zip(hold, ways)], at=[HERE])
    save()
for i, (p, w) in enumerate(zip(hold, ways)):
    aim = HERE @ Matrix.Translation(p) @ Vector((0, 0, 1)).rotation_difference(w).to_matrix().to_4x4()
    part(f"stick{i}", "plastic_black", turned([(-0.085, 0), (-0.085, 0.015), (-0.075, 0.0185), (0.075, 0.0175), (0.085, 0.021), (0.105, 0.021), (0.105, 0)], 20, "z"), at=[aim])
    part(f"stick_light{i}", "lamp_wand", turned([(0.105, 0), (0.105, 0.0195), (0.375, 0.0165), (0.395, 0.010), (0.400, 0)], 20, "z"), at=[aim])
save()
