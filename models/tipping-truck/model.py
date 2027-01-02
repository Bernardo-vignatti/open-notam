# texture: 4096
# The same tipper with its body up, letting hot asphalt run into what is behind it. Metres, Z up, it drives to -Y.
# in the air: run_lumps*
# joined: cover tarp, tarp cover, beacon* *, strobe* *, led_* *, bar_a* *, bar_b* *, tread tyre, lamp_cover lamp_box, lamp_back lamp_box, frame frame, wheel wheel, disc disc, mirrors mirrors, fenders cab, dash wheel, door_bars panes, frame ram_ears, frame drum_r, frame drum, drum_r rim_in, stones stones, stones load, mirror_arms visor, springs springs, silencer silencer_arms, side_guard_arms side_guard_arms, ram ram, ram stage*, stage* stage*, ram_ears ram, ram_ears stage*, ram_ears bed_beams, ram_ears ram_ears, runs* *, run_lumps* *, load *, stones *, wheel *, gauges* *, dials* *, needles* *, pedals *, gear* *, radio* *, door_rest *, seats seats, belts *, buckles *, glove *
from tipper import *

BEAMS = dict(black=[box(0.55, 0.64, 0.55, (-0.95, -1.12, 0.76)), box(0.25, 0.70, 0.52, (-0.86, -0.28, 0.76)), box(0.24, 0.20, 1.75, (0.86, -1.53, 2.05))], frame=[])

# --- In the first 28 seconds the body goes up, stays there while the mix runs out, and comes down. Up to second 60 it is filled under a conveyor.
# In the last 30 a tarp goes over it, and comes off again when its turn is near. Meanwhile it is full once more, and nobody sees how.
EVERY = 90
angle = smoothly(EVERY, (0, 0), (2, 0), (9, 32), (14, 38), (19, 38), (28, 0))
left = smoothly(EVERY, (0, 1.0), (6, 1.0), (19, 0.72), (30, 0.72), (58, 1.0), (60, 1.0), (61, 0.72), (72, 0.72), (78, 1.0))
span = smoothly(EVERY, (0, 0), (62, 0), (70, 1), (81, 1), (89, 0))
TURNS = 5  # of the roll, on its way over


def pose(t):
    a, u = angle(t)[0], span(t)[0]
    x, z, far_ = spanned(u)
    here = tipping(t, a, left(t)[0], strong=float(smooth(np.float64(a), 19, 25)) if t < 19 else float(smooth(np.float64(a), 28, 36)))
    roll = here["body"] @ slid(x - ROLL[0], 0, z - ROLL[2] + (0.045 if 0.02 < u else 2.25 * u)) @ about(ROLL, "Y", -360 * TURNS * u)
    return here | dict(roll=roll, cover=here["body"] @ grown(ROLL, 1 if u > 0.5 else 0.02))


if not LOD:
    moving(EVERY, MOVES | rolling() | dict(roll=("body", ROLL), cover=("body", ROLL)), pose, spins=[*rolling(), "cover", "load"], under=[f"run{k}" for k in range(RUNS)])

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
tipper("gate", "roll")
part("side_tape", "reflect_red", [box(0.004, 0.36, 0.050, (1.2765 * k, -0.69 + 0.82 * i, 2.42)) for k in SIDES for i in range(6)])
carried_by("load")
heaped("earth_mix", "earth_mix", 30)

rams()
runs("earth_mix")
carried_by("body")
cover("cover")

# --- The rest of the lorry
carried_by(None)
rear()
part("side_marks", "lamp_amber", [box(0.022, 0.10, 0.040, (1.213, y, 0.88), 0.008) for y in (0.10, 0.70)])
wheels(fine=False)
save()
