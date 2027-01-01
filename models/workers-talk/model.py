# texture: 2048
# The one in charge points at what comes next, the plans rolled up in the other hand, and another listens with the hands on the hips. Metres, Z up, they face -Y.
# standing apart: 2
# one body: a_, b_
# joined: a_* a_*, b_* b_*, plans* plans*, plans* a_*
from people import *

POINT, LISTEN = spot(0.56, 0.06, 12), spot(-0.52, 0.16, 20)
PLANS, along = Vector((0.225, -0.155, 0.935)), Vector((0.10, -0.95, 0.28)).normalized()
chief = Worker("a", POINT, dict(man=0, age=48, kin=(0.05, 0, 0.95), tall=0.3, head_oval=0.5, nose_hump_incr=0.3),
               lambda b: Stance(b, (0.02, 0.0, None), lean=0, turn=-10, feet=((-0.12, 0.05, SOLE, -16, 0), (0.13, -0.03, SOLE, 12, 0)), face=-20, nod=3,
                                hands=(Hand((-0.450, -0.400, 1.400), (-0.58, -0.80, 0.02), (0.45, -0.2, -0.85), curl=[(4, 5, 3), (62, 84, 46), (68, 88, 46), (72, 88, 46)], thumb=(40, 26, 26, 26), axis=(-0.58, -0.80, 0.02), free=40),
                                       grasp(b, "L", PLANS, along, (0.9, 0.1, 0.1), 0.024))),
               bun=True, hat="shell_white", vest="fabric_orange", legs="fabric_khaki", shirt="fabric_sky", gloves=None, glass=None, hair="fabric_hair")
other = Worker("b", LISTEN, dict(man=1, age=39, kin=(0.45, 0.1, 0.45), muscle=0.3, weight=0.35, tall=-0.2, head_square=0.4),
               lambda b: Stance(b, (0.01, 0.02, None), lean=2, turn=6, feet=((-0.15, 0.00, SOLE, -18, 0), (0.15, 0.03, SOLE, 18, 0)), face=26, nod=2,
                                hands=(on_hip(b, -1, (-0.205, -0.010, 1.030)), loose(1))),
               vest="fabric_lime", hat="shell_blue", skin="skin_olive", beard=True, hair="fabric_hair_black", legs="fabric_navy", shirt="fabric_grey", glass="glass_dark")
show(chief, other)
if LOD:
    if LOD == 2:
        part("plans", "fabric_paper", tube([PLANS - along * 0.2, PLANS + along * 0.25], 0.022, 6), at=[POINT])
    save()
aim = POINT @ Matrix.Translation(PLANS) @ Vector((0, 0, 1)).rotation_difference(along).to_matrix().to_4x4()
part("plans", "fabric_paper", turned([(-0.22, 0.010), (-0.22, 0.0225), (0.24, 0.0235), (0.24, 0.0110)], 26, "z"), at=[aim])
part("plans_band", "rubber_seal", turned([(0.13, 0.0225), (0.13, 0.0245), (0.137, 0.0245), (0.137, 0.0225)], 26, "z"), at=[aim])
save()
