# texture: 2048
# Two who level what was laid: one pulls it with a wide rake, one rests on a shovel and watches the edge. Metres, Z up, they face -Y.
# standing apart: 2
# one body: a_, b_
# joined: a_* a_*, b_* b_*, a_gloves rake, b_gloves shovel_grip, rake rake, rake_* rake, rake_* rake_*, shovel shovel, shovel_* shovel, shovel_* shovel_*
from acts import *

PULL, REST = spot(-0.62, 0.20, 4), spot(0.74, 0.28, -24)
TOP, END = Vector((-0.215, -0.190, 0.935)), Vector((0.30, -1.36, 0.060))
way = (END - TOP).normalized()
first, second = TOP + way * 0.03, TOP + way * 0.30
raker = Worker("a", PULL, dict(man=1, age=36, kin=(0.9, 0, 0.1), muscle=0.55, weight=0.05, tall=0.1),
               lambda b: Stance(b, (-0.02, 0.14, 0.900), lean=24, turn=-26, feet=((-0.18, 0.36, SOLE, -30, 0), (0.13, -0.17, SOLE, 6, 0)), nod=12, face=10,
                                hands=(grasp(b, "R", first, way, (-0.55, 0.1, 0.8), 0.0195, slant=(-36, 36), either=True), grasp(b, "L", second, -way, (0.60, 0.15, 0.8), 0.0195, slant=(-24, 24), either=True))),
               muffs=True, glass="glass_dark", hat="shell_orange", skin="skin_dark", hair="fabric_hair_black", sleeves="short", shirt="fabric_grey", legs="fabric_navy")
GRIP = Vector((-0.045, -0.400, 1.075))
FOOT = GRIP + Vector((0.02, -0.02, -1.065))
rester = Worker("b", REST, dict(man=0, age=45, kin=(0.25, 0, 0.75), tall=0.2, l_cheek_volume_incr=0.4, r_cheek_volume_incr=0.4),
                lambda b: Stance(b, (-0.035, 0.03, None), lean=7, roll=-4, turn=10, feet=((-0.14, 0.02, SOLE, -22, 0), (0.14, -0.06, SOLE, 14, 0)), nod=10, face=16,
                                 hands=(grasp(b, "R", GRIP, (1, 0, 0), (0, 0.1, 1), 0.0155, either=True), over(b, GRIP + Vector((0.000, 0.010, 0.060)), (-0.75, -0.62, -0.05)))),
                vest="fabric_lime", hat="shell_white", bun=True, skin="skin_olive", shirt="fabric_sky", legs="fabric_denim", pads=True)
show(raker, rester)

# --- In 12 seconds: four long pulls, pushed back flat in between, and a look along the edge. The other looks that way, at the sky, and shifts from one leg to the other
SECONDS, HIGH = 12, (TOP - END).length
RAKE, SPADE = pole_at(END, TOP), pole_at(FOOT, GRIP)


def pull(second, tip, to, **how):
    at = pole_at(tip, to)
    one, two, bar = at @ Vector((0, 0, HIGH - 0.03)), at @ Vector((0, 0, HIGH - 0.30)), at.to_3x3() @ Vector((0, 0, -1))
    given = dict(hips=(-0.02, 0.12, 0.895), lean=26, turn=-26, feet=((-0.18, 0.36, SOLE, -30, 0), (0.13, -0.17, SOLE, 6, 0)), nod=12, face=10) | how
    return second, lambda b: Stance(b, hands=(grasp(b, "R", one, -bar, (-0.55, 0.1, 0.8), 0.0195, slant=(-36, 36)), grasp(b, "L", two, -bar, (0.60, 0.15, 0.8), 0.0195, slant=(-24, 24))), **given), {"a_rake": at}


REACH_ = dict(hips=(0.0, 0.05, 0.880), lean=34, turn=-20, nod=10)
strokes = []
for i, x in enumerate((0.30, 0.20, 0.29, 0.24)):
    t = 2.4 * i
    strokes += [pull(t, (x, -1.36, 0.060), TOP), pull(t + 0.9, (x + 0.03, -1.53, 0.085), (-0.180, -0.315, 0.925), **REACH_), pull(t + 1.3, (x + 0.02, -1.53, 0.060), (-0.185, -0.315, 0.910), **REACH_)]
rakes = Act(raker, SECONDS, *strokes, pull(9.6, (0.30, -1.36, 0.060), TOP), pull(10.3, (0.30, -1.34, 0.060), TOP + Vector((0, 0.01, 0.01)), lean=23, nod=-6, face=30), pull(11.3, (0.30, -1.34, 0.060), TOP + Vector((0, 0.01, 0.01)), lean=23, nod=-4, face=22),
            tools={"a_rake": RAKE}, holds=("a_rake", "a_rake"), more=breathing(SECONDS, 2.4, 0.8, 1.5, 7))


def rest(second, **how):
    given = dict(hips=(-0.035, 0.03, None), lean=7, roll=-4, turn=10, feet=((-0.14, 0.02, SOLE, -22, 0), (0.14, -0.06, SOLE, 14, 0)), nod=10, face=16) | how
    return second, lambda b: Stance(b, hands=(grasp(b, "R", GRIP, (1, 0, 0), (0, 0.1, 1), 0.0155, either=True), over(b, GRIP + Vector((0.000, 0.010, 0.060)), (-0.75, -0.62, -0.05))), **given)


rests = Act(rester, SECONDS, rest(0), rest(1.8, nod=14, face=20), rest(3.0, hips=(0.0, 0.03, None), roll=-1, nod=2, face=-20), rest(5.0, hips=(0.01, 0.03, None), roll=0, nod=0, face=-26), rest(6.2, hips=(0.02, 0.03, None), roll=2, nod=-12, face=6, lean=5), rest(7.6, hips=(0.02, 0.03, None), roll=2, nod=-10, face=12, lean=5), rest(9.0, nod=9, face=22), rest(10.6, nod=13, face=14),
            more=breathing(SECONDS, 3, 0.9, 2, 8))
alive(rakes, rests)
if LOD:
    if LOD == 2:
        part("rake", "wood_handle", tube([TOP - way * 0.3, END], 0.017, 5), at=[PULL], moves="a_rake")
        part("rake_head", "metal_aluminium", box(0.80, 0.03, 0.10, (0.36, -1.21, 0.060)), at=[PULL], moves="a_rake")
        part("shovel", "wood_handle", tube([FOOT + Vector((0, 0, 0.3)), GRIP], 0.017, 5), at=[REST])
        part("shovel_blade", "metal_worn", box(0.23, 0.02, 0.30, tuple(FOOT + Vector((0, 0, 0.15)))), at=[REST])
    save()

carried_by("a_rake")
# --- The rake: a wide board of aluminium, teeth on one edge, two stays to the shaft
yaw = math.degrees(math.atan2(way.x, -way.y))
HEAD = PULL @ Matrix.Translation(END) @ Matrix.Rotation(rad(yaw), 4, "Z")
part("rake", "wood_handle", tube([TOP - way * 0.085, END - way * 0.10], 0.0165, 14), at=[PULL])
part("rake_board", "metal_aluminium", bevel(box(0.80, 0.010, 0.085, (0, 0, 0.020)), (lambda p, d: True, 0.003), segs=1), box(0.80, 0.030, 0.008, (0, 0.012, 0.060)), at=[HEAD])
part("rake_teeth", "metal_aluminium", [box(0.012, 0.008, 0.045, (x, 0, -0.036)) for x in np.linspace(-0.385, 0.385, 20)], at=[HEAD])
back = (HEAD.inverted() @ PULL @ (END - way * 0.34)), (HEAD.inverted() @ PULL @ (END - way * 0.08))
part("rake_stays", "metal_zinc", [tube([back[0], (0.24 * k, 0.012, 0.030)], 0.006, 8) for k in SIDES], tube([back[0] - (back[1] - back[0]) * 0.1, back[1], (0, 0.008, 0.024)], 0.0195, 14), at=[HEAD])
carried_by(None)
# --- The shovel it rests on: square, for loose stone
up = (GRIP - FOOT).normalized()
out = Vector((1, 0, 0)).cross(up).normalized()
FLAT = REST @ Matrix.Translation(FOOT) @ Matrix((up.cross(out) * -1, out, up)).transposed().to_4x4()
high = (GRIP - FOOT).length
rows = [[(u * half, 0.018 * u * u - 0.02 * max(0, 1 - v / 0.28) ** 2 + h, v) for u, h in [(u, 0.0012) for u in np.linspace(-1, 1, 9)] + [(u, -0.0012) for u in np.linspace(1, -1, 9)]] for v, half in ((0.0, 0.125), (0.05, 0.125), (0.14, 0.124), (0.24, 0.122), (0.285, 0.110), (0.300, 0.080))]
part("shovel_blade", "metal_worn", outwards(loft(rows)), turned([(0.22, 0), (0.22, 0.007), (0.30, 0.018), (0.44, 0.0205), (0.44, 0)], 16, "z", (0, 0.004, 0)), at=[FLAT])
part("shovel", "wood_handle", tube([(0, 0.004, 0.40), (0, 0.002, 0.75), (0, 0, high - 0.115)], 0.0165, 14, 0.2), at=[FLAT])
part("shovel_grip", "plastic_black", tube([(-0.060, 0, high), (0.060, 0, high)], 0.0135, 12), [tube([(0, 0, high - 0.13), (0.030 * k, 0, high - 0.095), (0.064 * k, 0, high - 0.045), (0.060 * k, 0, high)], 0.0105, 10, 0.02) for k in SIDES], cyl(0.021, 0.07, "z", (0, 0, high - 0.135), 16, 0.004), at=[FLAT])
save()
