# texture: 2048
# Somebody who guides a machine that cannot see behind itself: both arms up, a light stick in each hand. Metres, Z up, facing -Y.
# one body: a_
# joined: a_* a_*, stick stick, stick_* stick, stick_* stick_*, stick* a_*
from acts import *

HERE = spot(0, 0.05, 0)
hold = [Vector((-0.400, -0.335, 1.640)), Vector((0.405, -0.215, 1.800))]
ways = [Vector((-0.05, -0.62, 0.80)).normalized(), Vector((0.10, -0.22, 1)).normalized()]
guide = Worker("a", HERE, dict(man=1, age=29, kin=(0.15, 0.05, 0.8), muscle=0.35, tall=0.35, head_rectangular=0.4, nose_scale_vert_incr=0.3),
               lambda b: Stance(b, (0, 0.0, None), lean=-1, feet=((-0.17, 0.04, SOLE, -12, 0), (0.17, -0.04, SOLE, 12, 0)), nod=-2, face=6,
                                hands=tuple(grasp(b, s, p, w, (k * 0.45, 0.85, 0.1), 0.0175, slant=(-52, 52)) for s, p, w, k in zip("RL", hold, ways, SIDES)), elbows=((-1, 0.1, -0.45), (1, 0.1, -0.35))),
               vest="fabric_lime", hat="shell_orange", muffs=True, glass="glass_lens", shirt="fabric_navy", legs="fabric_navy", hair="fabric_hair")
show(guide)

# --- In 12 seconds: comes back, comes back, a little to one side, and then stop, with the sticks crossed above the head
SECONDS = 12


def sign(second, right, left, **how):
    """right, left: where each hand is, and where its stick points."""
    given = dict(hips=(0, 0.0, None), lean=-1, feet=((-0.17, 0.04, SOLE, -12, 0), (0.17, -0.04, SOLE, 12, 0)), nod=-2, face=6) | how
    aims = [aimed(p, w) for p, w in (right, left)]
    return second, lambda b: Stance(b, hands=tuple(grasp(b, s, m.translation, m.to_3x3() @ Vector((0, 0, 1)), (k * 0.45, 0.85, 0.1), 0.0175, slant=(-52, 52)) for s, m, k in zip("RL", aims, SIDES)),
                                    elbows=((-1, 0.1, -0.45), (1, 0.1, -0.35)), **given), {"a_stick0": aims[0], "a_stick1": aims[1]}


def aimed(p, w):
    return Matrix.Translation(Vector(p)) @ Vector((0, 0, 1)).rotation_difference(Vector(w)).to_matrix().to_4x4()


UP = [((-0.37, -0.26, 1.70), (-0.05, 0.10, 1)), ((0.37, -0.24, 1.72), (0.05, 0.10, 1))]
OUT = [((-0.42, -0.44, 1.50), (-0.06, -0.95, 0.30)), ((0.42, -0.42, 1.52), (0.06, -0.95, 0.32))]
ASIDE = [((-0.62, -0.24, 1.46), (-1, -0.25, 0.15)), ((0.37, -0.24, 1.72), (0.05, 0.10, 1))]
CROSS = [((-0.13, -0.24, 1.86), (0.55, -0.10, 0.85)), ((0.13, -0.28, 1.86), (-0.55, -0.10, 0.85))]
back = [sign(t, *(UP if i % 2 else OUT), lean=-2 if i % 2 else 1, nod=-3 if i % 2 else 1) for i, t in enumerate((0, 0.75, 1.5, 2.25, 3.0, 3.75, 4.5))]
side = [sign(t, *(UP if i % 2 else ASIDE), face=-8 if i % 2 else -16, turn=-3 if i % 2 else -7, roll=0 if i % 2 else -2) for i, t in enumerate((5.4, 6.2, 7.0, 7.8))]
guides = Act(guide, SECONDS, *back, *side, sign(8.7, *CROSS, nod=-5, face=0), sign(10.3, *CROSS, nod=-4, face=3), sign(11.2, *UP),
             tools={f"a_stick{i}": aimed(p, w) for i, (p, w) in enumerate(zip(hold, ways))}, holds=("a_stick0", "a_stick1"), more=breathing(SECONDS, 3, 0.6, 1.5, 4))
alive(guides)
if LOD:
    if LOD == 2:
        for i, (p, w) in enumerate(zip(hold, ways)):
            part(f"sticks{i}", "lamp_wand", tube([p, p + w * 0.42], 0.02, 5), at=[HERE], moves=f"a_stick{i}")
    save()
for i, (p, w) in enumerate(zip(hold, ways)):
    carried_by(f"a_stick{i}")
    aim = HERE @ Matrix.Translation(p) @ Vector((0, 0, 1)).rotation_difference(w).to_matrix().to_4x4()
    part(f"stick{i}", "plastic_black", turned([(-0.085, 0), (-0.085, 0.015), (-0.075, 0.0185), (0.075, 0.0175), (0.085, 0.021), (0.105, 0.021), (0.105, 0)], 20, "z"), at=[aim])
    part(f"stick_light{i}", "lamp_wand", turned([(0.105, 0), (0.105, 0.0195), (0.375, 0.0165), (0.395, 0.010), (0.400, 0)], 20, "z"), at=[aim])
save()
