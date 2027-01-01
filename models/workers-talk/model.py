# texture: 2048
# The one in charge points at what comes next, the plans rolled up in the other hand, and another listens with the hands on the hips. Metres, Z up, they face -Y.
# standing apart: 2
# one body: a_, b_
# joined: a_* a_*, b_* b_*, plans* plans*, plans* a_*
from acts import *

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

# --- In 16 seconds: the one in charge shows one place, then another, opens the hand and looks at who listens, who nods, looks there too and answers
SECONDS, ROLL = 16, Matrix.Translation(PLANS) @ Vector((0, 0, 1)).rotation_difference(along).to_matrix().to_4x4()


def tell(second, at, fingers, palm, plans=ROLL, **how):
    """at: where the free hand is, and which way it points."""
    given = dict(hips=(0.02, 0.0, None), lean=0, turn=-10, feet=((-0.12, 0.05, SOLE, -16, 0), (0.13, -0.03, SOLE, 12, 0)), face=-20, nod=3) | how
    free = lambda: Hand(at, fingers, palm, curl=[(4, 5, 3), (62, 84, 46), (68, 88, 46), (72, 88, 46)], thumb=(40, 26, 26, 26), axis=fingers, free=40)  # noqa: E731
    return second, lambda b: Stance(b, hands=(free(), grasp(b, "L", plans.translation, plans.to_3x3() @ Vector((0, 0, 1)), (0.9, 0.1, 0.1), 0.024)), **given), {"a_plans": plans}


THERE, AHEAD, NEAR, LOW = ((-0.450, -0.400, 1.400), (-0.58, -0.80, 0.02), (0.45, -0.2, -0.85)), ((-0.17, -0.555, 1.405), (0.05, -1, 0.04), (0.5, 0, -0.85)), ((-0.30, -0.34, 1.16), (-0.35, -0.85, 0.35), (0.75, -0.1, 0.35)), ((-0.27, -0.115, 1.005), (-0.15, -0.60, -0.75), (0.9, -0.1, -0.1))
POINTS = [tell(0, *THERE), tell(1.0, (-0.462, -0.412, 1.415), *THERE[1:], face=-26), tell(2.0, *THERE, face=-22), tell(3.4, *NEAR, face=-46, nod=4, turn=-14), tell(4.3, (-0.33, -0.38, 1.24), *NEAR[1:], face=-50, nod=1, turn=-15), tell(5.2, *NEAR, face=-46, nod=6, turn=-14),
          tell(6.6, *AHEAD, face=0, turn=8), tell(7.6, (-0.20, -0.555, 1.425), *AHEAD[1:], face=-8, turn=7), tell(8.8, *AHEAD, face=10, turn=9, plans=put(ROLL, 0.0, -0.06, 0.12, rx=-20)), tell(10.2, *LOW, face=-44, turn=-13, nod=2), tell(12.6, *LOW, face=-48, turn=-14, nod=4, roll=1.5), tell(14.4, *NEAR, face=-34, turn=-12)]


def hear(second, at=(-0.205, -0.010, 1.030), free=None, **how):
    """free: where the other hand is when it does not hang."""
    given = dict(hips=(0.01, 0.02, None), lean=2, turn=6, feet=((-0.15, 0.00, SOLE, -18, 0), (0.15, 0.03, SOLE, 18, 0)), face=26, nod=2) | how
    other_hand = lambda: loose(1) if free is None else Hand(free, (-0.25, -0.85, 0.35), (-0.5, 0.1, 0.8), curl=[(12, 20, 10), (18, 26, 13), (24, 30, 15), (29, 34, 18)], thumb=(20, 8, 14, 12), axis=(-0.25, -0.85, 0.35), free=50)  # noqa: E731
    return second, lambda b: Stance(b, hands=(on_hip(b, -1, at), other_hand()), **given)


NODS = [hear(0), hear(1.2, face=-4, turn=2), hear(2.6, face=-8, turn=1), hear(3.8), hear(4.3, nod=11), hear(4.8, nod=1), hear(5.3, nod=10), hear(5.8), hear(7.4, face=-22, turn=-3), hear(9.2, face=-20, turn=-3, roll=-1.5), hear(10.4, free=(0.30, -0.36, 1.10), face=28), hear(11.3, free=(0.35, -0.42, 1.20), face=30, nod=-1), hear(12.2, free=(0.29, -0.36, 1.08), face=28, nod=3), hear(13.4, nod=8), hear(14.2, nod=1, roll=1.5)]
alive(Act(chief, SECONDS, *POINTS, tools={"a_plans": ROLL}, holds=(None, "a_plans"), more=breathing(SECONDS, 4, 0.6, 2, 5)), Act(other, SECONDS, *NODS, more=breathing(SECONDS, 3.6, 0.7, 2, 6)))
if LOD:
    if LOD == 2:
        part("plans", "fabric_paper", tube([PLANS - along * 0.2, PLANS + along * 0.25], 0.022, 6), at=[POINT], moves="a_plans")
    save()
carried_by("a_plans")
aim = POINT @ ROLL
part("plans", "fabric_paper", turned([(-0.22, 0.010), (-0.22, 0.0225), (0.24, 0.0235), (0.24, 0.0110)], 26, "z"), at=[aim])
part("plans_band", "rubber_seal", turned([(0.13, 0.0225), (0.13, 0.0245), (0.137, 0.0245), (0.137, 0.0225)], 26, "z"), at=[aim])
save()
