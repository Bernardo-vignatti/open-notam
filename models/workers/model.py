# texture: 2048
# Two site workers: one digs with a shovel, one reads a list and speaks on the radio. Metres, Z up, they face -Y.
# standing apart: 2
# one body: a_, b_
# joined: a_* a_*, b_* b_*, a_gloves shaft, a_gloves d_grip, b_hands radio, board b_*, paper b_*, d_grip d_grip, d_grip shaft, shaft blade, blade blade, soil soil, soil blade
from kit import *
from people import *

DIG, TALK = spot(-0.62, 0.10, 12), spot(0.62, 0.12, -34)

# --- The one with the shovel: its blade in the ground, the shaft up to the right hand
TIP, TOP = Vector((0.21, -0.54, 0.01)), Vector((-0.190, -0.260, 1.05))
shaft = (TOP - TIP).normalized()
across = shaft.cross(Vector((0, -1, 0.3))).normalized()
low = TIP.lerp(TOP, 0.765)
digger = Worker("a", DIG, dict(man=1, age=44, kin=(0.05, 0, 0.95), muscle=0.4, weight=0.25, nose_hump_incr=0.5, head_square=0.5),
                lambda b: Stance(b, (0, 0.13, 0.885), lean=33, turn=-20, feet=((-0.17, 0.29, SOLE, -25, 0), (0.15, -0.12, SOLE, 8, 0)), nod=14,
                                 hands=(grasp(b, "R", TOP, across, shaft, 0.0155), grasp(b, "L", low, shaft, (0.75, -0.35, -0.2), 0.0185))),
                beard=True, skin="skin_tan", hat="shell_white", glass="glass_dark")

# --- The one with the clipboard and the radio
CLIP = Matrix.Translation((-0.040, -0.350, 1.265)) @ Matrix.Rotation(rad(148), 4, "X")
RADIO = Matrix.Translation((0.070, -0.270, 1.475)) @ Matrix.Rotation(rad(14), 4, "Y") @ Matrix.Rotation(rad(-14), 4, "X")
talker = Worker("b", TALK, dict(man=1, age=52, kin=(0.85, 0, 0.15), muscle=0.25, weight=0.5, head_round=0.4),
                lambda b: Stance(b, (0, 0.02, None), lean=1, feet=((-0.13, 0.05, SOLE, -16, 0), (0.13, -0.03, SOLE, 12, 0)), nod=12, face=-6,
                                 hands=(flat_under(b, "R", CLIP @ Vector((-0.085, -0.045, 0.002)), CLIP.to_3x3() @ Vector((0, 0, -1)), (0.62, -0.68, 0.40)),
                                        grasp(b, "L", RADIO.translation, RADIO.to_3x3() @ Vector((0, 0, 1)), (0.85, -0.35, 0), 0.0265))),
                vest="fabric_lime", hat="shell_yellow", skin="skin_brown", gloves=None, shirt="fabric_sky", hair="fabric_hair_grey")
show(digger, talker)

if LOD:
    if LOD == 2:
        part("shovel", "wood_handle", tube([TIP + shaft * 0.28, TOP], 0.017, 5), at=[DIG])
        part("blade", "metal_worn", tube([TIP, TIP + shaft * 0.30], 0.09, 6, flat=0.1), at=[DIG])
        part("clip", "fabric_paper", box(0.235, 0.325, 0.006), at=[TALK @ CLIP])
    save()

# --- Shovel: a pressed blade with a step and a socket, an ash shaft, a D-shaped grip
out = shaft.cross(across).normalized()
if out.y > 0:
    out.negate()
FLAT = Matrix.Translation(TIP) @ Matrix((across, out, shaft)).transposed().to_4x4()


def blade(u, v, h):
    """u across from -1 to 1, v from the tip up, h: which face."""
    half = 0.118 * min(1, (v / 0.16) ** 0.55) if v < 0.16 else 0.118 + 0.006 * (v - 0.16) / 0.14
    return (u * half, -0.030 * u * u - 0.035 * (1 - v / 0.30) ** 2 * (v < 0.30) + 0.014 * math.exp(-(u * 4.5) ** 2) * (0.3 + v / 0.3) + h, v)


rows = [[blade(u, v, h) for u, h in [(u, 0.0011) for u in np.linspace(-1, 1, 15)] + [(u, -0.0011) for u in np.linspace(1, -1, 15)]] for v in (0.002, 0.015, 0.035, 0.06, 0.09, 0.125, 0.16, 0.21, 0.26, 0.300)]
part("blade", "metal_worn", outwards(loft(rows)), [tube([blade(k * 0.25, 0.3, 0)[:2] + (0.300,), blade(k * 1.0, 0.3, 0)[:2] + (0.302,)], 0.0045, 6) for k in SIDES], turned([(0.24, 0), (0.24, 0.008), (0.31, 0.019), (0.46, 0.0205), (0.46, 0)], 16, "z", (0, 0.012, 0)), at=[DIG @ FLAT])
high = (TOP - TIP).length
part("shaft", "wood_handle", tube([(0, 0.012, 0.44), (0, 0.006, 0.80), (0, 0, high - 0.115)], 0.0165, 14, 0.2), at=[DIG @ FLAT])
part("d_grip", "plastic_black", tube([(-0.060, 0, high), (0.060, 0, high)], 0.0135, 12), [tube([(0, 0, high - 0.13), (0.030 * k, 0, high - 0.095), (0.064 * k, 0, high - 0.045), (0.060 * k, 0, high)], 0.0105, 10, 0.02) for k in SIDES], cyl(0.021, 0.07, "z", (0, 0, high - 0.135), 16, 0.004), at=[DIG @ FLAT])
random.seed(5)
heap = mound(lambda x, y: 0.135 * math.exp(-((x - 0.10) ** 2 + (y + 0.64) ** 2) / 0.030) + 0.42 * rough(x, y, 3) - 0.030 - 0.30 * max(0, math.hypot(x - 0.10, y + 0.64) - 0.19), np.linspace(-0.24, 0.44, 32), np.linspace(-0.98, -0.30, 32), -0.05)
heap = cut(heap, box(3, 3, 1, (0, 0, -0.5)))
stones = [m for m in scattered(heap, 24, lambda: (random.uniform(-0.04, 0.24), random.uniform(-0.78, -0.50)), (0.010, 0.030)) if min(v.co.z for v in m.vertices) > 0.002]
part("soil", "earth_soil", heap, stones, at=[DIG], sharp=60)

# --- Clipboard, drawn flat with the paper down, then turned over to the eyes
hang = [TALK @ CLIP]
part("board", "wood_mat", prism(rect(0.235, 0.325, (0, 0), 0.012), "z", -0.002, 0.002), at=hang)
part("paper", "fabric_paper", box(0.210, 0.285, 0.0016, (0, -0.012, -0.0027)), at=hang)
part("lines", "plastic_black", box(0.10, 0.007, 0.001, (-0.040, 0.095, -0.0039)), [box(0.170 - 0.022 * (i % 3), 0.0032, 0.001, (-0.011 * (i % 3), 0.066 - 0.019 * i, -0.0039)) for i in range(10)], at=hang)
part("clip", "metal_zinc", box(0.105, 0.034, 0.004, (0, 0.142, -0.005), 0.0015), tube([(-0.035, 0.152, -0.007), (-0.030, 0.158, -0.018), (0.030, 0.158, -0.018), (0.035, 0.152, -0.007)], 0.003, 8, 0.008), at=hang)
part("radio", "plastic_black", bevel(box(0.054, 0.032, 0.118), (lambda p, d: True, 0.006), segs=2), tube([(0.017, 0, 0.055), (0.017, 0, 0.085), (0.017, 0, 0.175)], 0.0052, 10), cyl(0.008, 0.016, "z", (-0.012, 0, 0.064), 14, 0.002), [box(0.030, 0.003, 0.0022, (0, -0.0165, 0.045 - 0.006 * i)) for i in range(5)], at=[TALK @ RADIO])
save()
