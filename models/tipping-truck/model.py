# texture: 4096
# The same tipper with its body up, letting hot asphalt run into what is behind it. Metres, Z up, it drives to -Y.
# in the air: run_lumps*
# joined: beacon* *, strobe* *, led_* *, bar_a* *, bar_b* *, tread tyre, lamp_cover lamp_box, lamp_back lamp_box, frame frame, wheel wheel, disc disc, mirrors mirrors, fenders cab, dash wheel, door_bars panes, frame ram_ears, frame drum_r, frame drum, drum_r rim_in, stones stones, stones load, mirror_arms visor, springs springs, silencer silencer_arms, side_guard_arms side_guard_arms, ram ram, ram stage*, stage* stage*, ram_ears ram, ram_ears stage*, ram_ears bed_beams, ram_ears ram_ears, runs* *, run_lumps* *, load *, stones *, wheel *, gauges* *, dials* *, needles* *, pedals *, gear* *, radio* *, door_rest *, seats seats, belts *, buckles *, glove *
from tipper import *
from moves import about, carried, grown, moving, on, slid, smoothly

BEAMS = dict(black=[box(0.55, 0.64, 0.55, (-0.95, -1.12, 0.76)), box(0.25, 0.70, 0.52, (-0.86, -0.28, 0.76)), box(0.24, 0.20, 1.75, (0.86, -1.53, 2.05))], frame=[])

# --- In 28 seconds the body goes up, stays there while the mix runs out, and comes down a little. Nobody sees it empty: it is as full again when it is down
EVERY = 28
HINGE, TOP, LIP = (0, 4.00, 1.04), (0, 4.19, 2.515), (0, 4.02, 1.225)   # the body turns behind, and the gate above
FOOT, HEAD = (0.60, 1.066), (-0.75, 1.070)                              # the rams, seen from the side: on the chassis, and under the body
angle = smoothly(EVERY, (0, 12), (8, 34), (13, 38), (16, 38), (23, 12))
left = smoothly(EVERY, (0, 1.0), (4, 1.0), (16.5, 0.76), (26, 1.0))
runs_at = lambda t: float(smooth(np.float64(angle(t)[0]), 19, 25)) if t < 18 else float(smooth(np.float64(angle(t)[0]), 26, 32))  # noqa: E731
RUNS, EACH = 4, 1.0                                                     # lumps of mix on their way down, and how often each one goes


def run(t, k):
    """A lump slides along the floor of the body, and then falls behind it."""
    s = (t / EACH + k / RUNS) % 1
    strong = runs_at(t)
    body = about(HINGE, "X", -angle(t)[0])
    if strong < 0.05 or s > 0.97:
        return slid(z=-4) @ grown(LIP, 0.02)
    slide, edge = 0.60, 0.55                                            # metres along the floor, and how much of the time that takes
    if s < edge:
        return body @ slid(y=-slide * (1 - (s / edge) ** 1.6)) @ grown(LIP, strong * (0.55 + 0.45 * s / edge))
    fall = (s - edge) / (1 - edge)
    return slid(y=0.16 * fall, z=-0.42 * fall ** 1.7) @ body @ grown(LIP, strong)


def pose(t):
    a = angle(t)[0]
    body = about(HINGE, "X", -a)
    head = on(body, HEAD)
    ram = carried(FOOT, HEAD, FOOT, head)
    more = math.dist(FOOT, head) - math.dist(FOOT, HEAD)
    way = ((HEAD[0] - FOOT[0]) / math.dist(FOOT, HEAD), (HEAD[1] - FOOT[1]) / math.dist(FOOT, HEAD))
    here = dict(body=body, gate=body @ about(TOP, "X", 0.92 * a + 20 * runs_at(t)), load=body @ grown(LIP, left(t)[0]), ram=ram)
    for i in (1, 2):
        here[f"stage{i}"] = ram @ slid(y=way[0] * more * i / 2, z=way[1] * more * i / 2)
    return here | {f"run{k}": run(t, k) for k in range(RUNS)}


joints = dict(body=(None, HINGE), gate=("body", TOP), load=("body", LIP), ram=(None, (0, *FOOT)), stage1=("ram", (0, *FOOT)), stage2=("ram", (0, *FOOT))) | {f"run{k}": (None, LIP) for k in range(RUNS)}
if not LOD:
    moving(EVERY, joints, pose, under=[f"run{k}" for k in range(RUNS)])

if LOD:
    far(**BEAMS)
    carried_by("body")
    tipper_far("earth_mix", "load")
    save()

cab()
chassis()
left_side()
stack()
side_guard()
carried_by("body")
tipper("gate")
part("side_tape", "reflect_red", [box(0.004, 0.36, 0.050, (1.2765 * k, -0.69 + 0.82 * i, 2.42)) for k in SIDES for i in range(6)])
carried_by("load")
heaped("earth_mix", "earth_mix", 30, pours=True)

# --- Two rams that grow out of one another, flat between the rails until they lift
lying = lambda r, a, b, edge=0.006: [cyl(r, abs(b - a), "y", (0.21 * k, (a + b) / 2, 1.068), 18, edge) for k in SIDES]  # noqa: E731
part("ram", "paint_dark", lying(0.064, 0.60, -0.60), moves="ram")
part("stage1", "chrome_rod", lying(0.052, 0.50, -0.66), moves="stage1")
part("stage2", "chrome_rod", lying(0.040, 0.44, -0.75), moves="stage2")
part("ram_ears", "metal_black", [box(0.60, 0.15, 0.09, (0, 0.665, 1.035), 0.01)], moves="")
part("ram_heads", "metal_black", [box(0.60, 0.07, 0.05, (0, -0.76, 1.120), 0.01)], moves="body")

# --- What runs out
random.seed(12)
for k in range(RUNS):
    wide = 0.66 + 0.05 * k
    ridge = mound(lambda x, y: 0.15 * max(0.0, 1 - (abs(x) / wide) ** 2.4) * max(0.0, 1 - ((y + 0.16) / 0.22) ** 2) ** 0.7 + 0.5 * rough(x, y, 20 + k) + 0.004, np.linspace(-wide, wide, 20), np.linspace(-0.38, 0.06, 8), 0.0)  # noqa: B023
    lumps = [move(ball(random.uniform(0.02, 0.05), segs=6), random.uniform(-wide, wide), random.uniform(-0.40, 0.10), random.uniform(0.02, 0.15)) for _ in range(13)]
    place = lambda *many: [move(m, 0, LIP[1], LIP[2]) for m in each(many)]  # noqa: E731
    part(f"runs{k}", "earth_mix", place(outwards(ridge)), sharp=70, moves=f"run{k}", detail=0.5)
    part(f"run_lumps{k}", "earth_mix", place(*lumps), sharp=20, moves=f"run{k}", detail=0.4)

# --- The rest of the lorry
carried_by(None)
rear()
part("side_marks", "lamp_amber", [box(0.022, 0.10, 0.040, (1.213, y, 0.88), 0.008) for y in (0.10, 0.70)])
wheels(fine=False)
save()
