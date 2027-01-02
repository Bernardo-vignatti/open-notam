# texture: 4096
# Construction tipper, 6x4, day cab over the engine, its body empty or with a heap of earth, which it tips. Metres, Z up, it drives to -Y.
# in the air: run_lumps*
# joined: beacon* *, strobe* *, led_* *, bar_a* *, bar_b* *, tread tyre, lamp_cover lamp_box, lamp_back lamp_box, frame frame, wheel wheel, disc disc, mirrors mirrors, fenders cab, dash wheel, door_bars panes, frame drum_r, frame drum, drum_r rim_in, stones stones, stones load, mirror_arms visor, springs springs, silencer silencer_arms, side_guard_arms side_guard_arms, wheel *, gauges* *, dials* *, needles* *, pedals *, gear* *, radio* *, door_rest *, seats seats, belts *, buckles *, glove *, frame ram_ears, ram ram, ram stage*, stage* stage*, ram_ears ram, ram_ears stage*, ram_ears bed_beams, ram_ears ram_ears, runs* *, run_lumps* *, load *, stones *
from tipper import *

tips()
if LOD:
    far(black=[box(0.55, 0.64, 0.55, (-0.95, -1.12, 0.76)), box(0.25, 0.70, 0.52, (-0.86, -0.28, 0.76)), box(0.24, 0.20, 1.75, (0.86, -1.53, 2.05))], frame=[box(0.94, 5.2, 0.16, (0, 1.40, 1.12))])
    carried_by("body")
    tipper_far("earth_soil", load_on="load")
    save()

cab()
chassis()
left_side()
stack()
side_guard()

rams()
carried_by("body")
tipper("gate")
part("side_tape", "reflect_red", [box(0.004, 0.36, 0.050, (1.2765 * k, -0.69 + 0.82 * i, 2.42)) for k in SIDES for i in range(6)])
carried_by("load")
heaped("earth_soil")
carried_by(None)
runs("earth_soil")

# --- The rest of the lorry
rear()
part("side_marks", "lamp_amber", [box(0.022, 0.10, 0.040, (1.213, y, 0.88), 0.008) for y in (0.10, 0.70)])
wheels(fine=False)
save()
