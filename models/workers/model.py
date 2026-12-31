# texture: 2048
# Two site workers: one digs with a shovel, one reads a list and speaks on the radio. Metres, Z up, they face -Y.
# standing apart: 2
# joined: a_* a_*, b_* b_*, d_grip d_grip, d_grip shaft, shaft blade, blade blade, soil soil, soil blade
from kit import *
from figure import *

DIG, TALK = Matrix.Translation((-0.62, 0.10, 0)) @ Matrix.Rotation(rad(12), 4, "Z"), Matrix.Translation((0.62, 0.12, 0)) @ Matrix.Rotation(rad(-34), 4, "Z")

# --- The one with the shovel: its blade in the ground, the shaft up to the right hand
TIP, TOP = Vector((0.13, -0.56, 0.01)), Vector((-0.215, -0.175, 1.10))
shaft = (TOP - TIP).normalized()
across = shaft.cross(Vector((0, -1, 0.3))).normalized()
low = TIP.lerp(TOP, 0.70)
digger = Person("a", DIG, (0, 0.15, 0.865), 27, ((-0.15, 0.30, -32), (0.13, -0.09, 8)),
                lambda right, left: (hold(False, TOP, across, shaft + Vector((0, 0.5, 0.2)), right, 0.014), hold(True, low, shaft, (0.75, -0.35, -0.2), left, 0.0165)),
                dict(legs="fabric_navy", shirt="fabric_grey", vest="fabric_orange", hands="fabric_glove", skin="skin_tan", hat="shell_white", glass="glass_dark", beard=True),
                turn_=-20, roll=9, nod=14, face=6, elbows=((-0.9, 0.7, -0.1), (0.9, 0.35, -0.5)), seed=1)

# --- The one with the clipboard and the radio
CLIP = Matrix.Translation((-0.020, -0.335, 1.190)) @ Matrix.Rotation(rad(143), 4, "X")
under = CLIP.to_3x3() @ Vector((0, 0, 1))
RADIO = Matrix.Translation((0.140, -0.250, 1.425)) @ Matrix.Rotation(rad(8), 4, "Y") @ Matrix.Rotation(rad(-22), 4, "X")
talker = Person("b", TALK, (0, 0.02, 0.925), 2, ((-0.105, 0.05, -14), (0.110, -0.03, 10)),
                lambda right, left: (pinch(False, CLIP @ Vector((-0.110, -0.02, 0)), (-1, 0.12, -0.05), under, 0.002), hold(True, RADIO.translation, RADIO.to_3x3() @ Vector((0, 0, 1)), (0.85, -0.35, 0), left, 0.0235)),
                dict(legs="fabric_navy", shirt="fabric_grey", vest="fabric_lime", hands="skin_brown", skin="skin_brown", hat="shell_yellow", glass="glass_lens"),
                nod=9, face=-4, elbows=((-0.8, 0.45, -0.8), (0.55, 0.25, -0.9)), seed=2)

if LOD:
    if LOD == 2:
        for one in (digger, talker):
            one.far(0.054)
        part("shovel", "wood_handle", tube([TIP + shaft * 0.28, TOP], 0.017, 5), at=[DIG])
        part("blade", "metal_worn", tube([TIP, TIP + shaft * 0.30], 0.09, 6, flat=0.1), at=[DIG])
        part("clip", "fabric_paper", box(0.235, 0.325, 0.006), at=[TALK @ CLIP])
    else:
        for one, k in ((digger, 1), (talker, 0)):
            y = 0.15 * k
            one.part("body", one.look["vest"], prism([(-0.13 + y, 0.88), (0.12 + y, 0.88), (0.12 - y, 1.45 - y), (-0.13 - y, 1.45 - y)], "x", -0.24, 0.24))
            one.part("legs", one.look["legs"], prism([(-0.12, 0), (0.10 + 2 * y, 0), (0.12 + y, 0.9), (-0.12 + y, 0.9)], "x", -0.17, 0.17))
            one.part("hat", one.look["hat"], move(box(0.20, 0.24, 0.24), *one.head.translation))
    save()

digger.dress()
talker.dress()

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
