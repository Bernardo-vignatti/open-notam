# texture: 4096
# The same tipper with its body up, letting hot asphalt run into what is behind it. Metres, Z up, it drives to -Y.
# in the air: run_lumps*
# joined: beacon* *, strobe* *, led_* *, bar_a* *, bar_b* *, tread tyre, lamp_cover lamp_box, lamp_back lamp_box, frame frame, wheel wheel, disc disc, mirrors mirrors, fenders cab, dash wheel, door_bars panes, frame ram_ears, frame drum_r, frame drum, drum_r rim_in, stones stones, stones load, mirror_arms visor, springs springs, silencer silencer_arms, side_guard_arms side_guard_arms, ram ram, ram stage*, stage* stage*, ram_ears ram, ram_ears stage*, ram_ears bed_beams, ram_ears ram_ears, runs* *, run_lumps* *, load *, stones *, wheel *, gauges* *, dials* *, needles* *, pedals *, gear* *, radio* *, door_rest *, seats seats, belts *, buckles *, glove *
from tipper import *

BEAMS = dict(black=[box(0.55, 0.64, 0.55, (-0.95, -1.12, 0.76)), box(0.25, 0.70, 0.52, (-0.86, -0.28, 0.76)), box(0.24, 0.20, 1.75, (0.86, -1.53, 2.05))], frame=[])

# --- In the first 28 seconds the body goes up, stays there while the mix runs out, and comes down. Then it is filled up again, where nobody looks: in the lane where it waits
EVERY = 60
angle = smoothly(EVERY, (0, 0), (2, 0), (9, 32), (14, 38), (19, 38), (28, 0))
left = smoothly(EVERY, (0, 1.0), (6, 1.0), (19, 0.72), (30, 0.72), (58, 1.0))


def pose(t):
    a = angle(t)[0]
    return tipping(t, a, left(t)[0], strong=float(smooth(np.float64(a), 19, 25)) if t < 19 else float(smooth(np.float64(a), 28, 36)))


if not LOD:
    moving(EVERY, MOVES | rolling(), pose, spins=rolling(), under=[f"run{k}" for k in range(RUNS)])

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
heaped("earth_mix", "earth_mix", 30)

rams()
runs("earth_mix")

# --- The rest of the lorry
carried_by(None)
rear()
part("side_marks", "lamp_amber", [box(0.022, 0.10, 0.040, (1.213, y, 0.88), 0.008) for y in (0.10, 0.70)])
wheels(fine=False)
save()
