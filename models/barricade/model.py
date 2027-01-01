# texture: 2048
# Low striped barricade for airports: 46 cm up to the boards, so that a wing, an engine or a propeller goes over it. Two red battery lamps on top, sandbags on its feet. Metres, Z up.
# joined: frame frame, bolts boards, bolts frame, bolts sheeting, lamp_body lamp_body, lamp_rim lamp_body, lamp_bolt lamp_body, lamp_bolt frame, sacks_* frame, tie_* sacks_*, tie_* neck_*, neck_* sacks_*, red lamp_rim
from kit import *

FINISHES["stripe_orange_white"] = dict(color=(0.93, 0.27, 0.03), rough=0.3)
LONG, FEET, LAMPS = 2.40, 0.86, 0.62
OPEN, APEX = 0.285, 0.425            # how far the feet stand from the middle, and where the legs meet
LEAN = math.degrees(math.atan2(OPEN - 0.030, APEX))
on_leg = lambda s, t, out: (s * (0.030 + (OPEN - 0.030) * (1 - t / APEX) + out * cos(LEAN)), t + out * sin(LEAN))  # noqa: E731 - (y, z), t up the leg and out from it


def board(s, half, low, top, a, b):
    """A flat piece that lies on the legs of one side, from a to b out of them."""
    return prism([on_leg(s, low, a), on_leg(s, top, a), on_leg(s, top, b), on_leg(s, low, b)], "x", -half, half)


if LOD:
    if LOD == 2:
        part("sheeting", "stripe_orange_white", [board(s, LONG / 2, 0.175, 0.400, 0.018, 0.040) for s in SIDES])
        part("frame", "metal_galvanised", [tube([(FEET * k, s * OPEN, 0.0), (FEET * k, s * 0.03, APEX)], 0.022, 4) for k in SIDES for s in SIDES], box(2.0, 0.04, 0.04, (0, 0, APEX + 0.012)))
        part("sacks", "fabric_sack", [box(0.40, 0.25, 0.10, (FEET * k, 0, 0.09)) for k in SIDES])
        part("lamp_body", "plastic_yellow", [box(0.15, 0.085, 0.13, (LAMPS * k, 0, 0.512)) for k in SIDES], [cyl(0.098, 0.05, "y", (LAMPS * k, 0, 0.668), 10) for k in SIDES])
        part("red", "lamp_red", [cyl(0.082, 0.080, "y", (LAMPS * k, 0, 0.668), 10) for k in SIDES])
    else:
        part("sheeting", "stripe_orange_white", prism([(-0.20, 0.17), (0.20, 0.17), (0.07, 0.42), (-0.07, 0.42)], "x", -LONG / 2, LONG / 2))
        part("red", "lamp_red", [box(0.16, 0.08, 0.26, (LAMPS * k, 0, 0.60)) for k in SIDES])
    save()

legs = []
for k in SIDES:
    for s in SIDES:
        m = bevel(box(0.040, 0.040, math.hypot(OPEN - 0.030, APEX) + 0.010), (lambda p, d: abs(d.z) > 0.9, 0.006), segs=2)
        legs.append(move(rot(m, s * LEAN), FEET * k, s * (OPEN + 0.030) / 2, APEX / 2 + 0.006))
spread = [bevel(box(0.040, 2 * OPEN - 0.05, 0.030, (FEET * k, 0, 0.060)), (lambda p, d: abs(d.y) > 0.9, 0.005), segs=1) for k in SIDES]
top = bevel(box(2 * FEET + 0.10, 0.040, 0.040, (0, 0, APEX + 0.012)), (lambda p, d: abs(d.x) > 0.9, 0.006), segs=2)
part("frame", "metal_galvanised", legs, spread, top, [box(0.050, 0.10, 0.070, (FEET * k, 0, APEX - 0.030), 0.006, 1) for k in SIDES], detail=1.1)
part("feet", "rubber_seal", [box(0.056, 0.060, 0.022, (FEET * k, s * (OPEN - 0.002), 0.011), 0.006, 1) for k in SIDES for s in SIDES])
part("plugs", "plastic_black", [box(0.006, 0.042, 0.042, ((FEET + 0.053) * k, 0, APEX + 0.012), 0.002, 1) for k in SIDES])

# --- Boards: hollow plastic, with the striped sheeting on the outside
boards = [bevel(board(s, LONG / 2, 0.170, 0.405, 0.0205, 0.0420), (lambda p, d: abs(p.x) > 1.15 and abs(d.x) < 0.1 and abs(d.z) < 0.6, 0.020), (lambda p, d: True, 0.004), segs=2) for s in SIDES]
part("boards", "plastic_white", boards, detail=1.1)
part("sheeting", "stripe_orange_white", [bevel(board(s, LONG / 2 - 0.018, 0.182, 0.393, 0.0415, 0.0430), (lambda p, d: abs(d.x) < 0.1, 0.0004), segs=1) for s in SIDES], detail=1.5)
nail = lambda s, x, t: move(rot(cyl(0.011, 0.012, "y", (0, 0, 0), 12, 0.003), -s * LEAN), x, *on_leg(s, t, 0.046))  # noqa: E731
part("bolts", "metal_zinc", [nail(s, FEET * k + 0, t) for s in SIDES for k in SIDES for t in (0.225, 0.350)])

# --- Lamps: a battery box, and a round head that shines both ways
bodies, rims, lenses, screws = [], [], [], []
for k in SIDES:
    x = LAMPS * k
    bodies += [bevel(box(0.150, 0.086, 0.110, (x, 0, 0.513)), (lambda p, d: True, 0.012), segs=3), bevel(box(0.156, 0.092, 0.020, (x, 0, 0.545)), (lambda p, d: True, 0.005), segs=2), bevel(prism([(x - 0.050, 0.560), (x + 0.050, 0.560), (x + 0.032, 0.592), (x - 0.032, 0.592)], "y", -0.026, 0.026), (lambda p, d: True, 0.005), segs=1)]
    rims.append(turned([(-0.030, 0.0), (-0.030, 0.090), (-0.034, 0.094), (-0.030, 0.100), (0.030, 0.100), (0.034, 0.094), (0.030, 0.090), (0.030, 0.0)], 34, "y", (x, 0, 0.668)))
    for s in SIDES:
        lens = [(0.029, 0), (0.029, 0.088), (0.036, 0.086), (0.046, 0.070), (0.052, 0.045), (0.055, 0)]
        lenses.append(outwards(turned([(s * a, r) for a, r in lens], 30, "y", (x, 0, 0.668))))
        lenses += [outwards(turned([(s * a, r) for a, r in ((0.050, r0 - 0.005), (0.050 + lift, r0), (0.044, r0 + 0.006), (0.040, r0))], 30, "y", (x, 0, 0.668))) for r0, lift in ((0.030, 0.008), (0.054, 0.003))]
    screws += [cyl(0.011, 0.012, "x", (x + 0.080, 0, 0.500), 10, 0.003), cyl(0.008, 0.050, "z", (x, 0, 0.452), 8)]
part("lamp_body", "plastic_yellow", bodies, detail=1.2)
part("lamp_rim", "plastic_yellow", rims)
part("red", "lamp_red", lenses)
part("lamp_bolt", "metal_zinc", screws, detail=0.6)
part("lamp_eye", "plastic_black", [cyl(0.008, 0.006, "z", (LAMPS * k + 0.045, 0, 0.5695), 12) for k in SIDES])


def sack(seed):
    """A sandbag that hangs over the bar between the feet, its ends on the ground."""
    rings, n = [], 26
    for u in np.linspace(-0.995, 0.995, 23):
        full = (1 - abs(u) ** 3.4) ** 0.5
        a, b_ = 0.030 + 0.100 * full, 0.014 + 0.048 * full
        low = 0.072 * math.exp(-((u / 0.42) ** 2)) + 0.003
        ring_ = []
        for i in range(n):
            t = 360 * i / n
            c, s = cos(t), sin(t)
            c, s = math.copysign(abs(c) ** 0.75, c), math.copysign(abs(s) ** 0.85, s)
            lump = noise.noise(Vector((u * 2.6 + seed, c * 1.3, s * 1.3))) * 0.010 + noise.noise(Vector((u * 8 + seed, c * 3.5, s * 3.5))) * 0.0035
            y, z = (a + lump) * c, low + b_ + (b_ + lump) * s
            ring_.append((0.205 * u + 0.004 * c * lump * 60, y, max(0.002 + 0.0006 * (i % 2), z)))
        rings.append(ring_)
    return outwards(loft(rings))


for i, k in enumerate(SIDES):
    m = move(rot(sack(3.7 + 5 * i), z=6 * k), FEET * k, 0.006 * k, 0)
    part(f"sacks_{'ab'[i]}", "fabric_sack", m, sharp=70)
    rings = [[(-0.196 - d, w * cos(t) * (1 + 0.16 * sin(5 * t)), 0.019 + 0.35 * d + h * sin(t)) for t in range(0, 360, 18)] for d, w, h in ((0.0, 0.026, 0.012), (0.014, 0.017, 0.010), (0.030, 0.030, 0.012), (0.046, 0.044, 0.010))]
    part(f"neck_{'ab'[i]}", "fabric_sack", move(rot(outwards(loft(rings)), z=6 * k + (180 if k > 0 else 0)), FEET * k, 0.006 * k, 0), sharp=70, detail=0.7)
    part(f"tie_{'ab'[i]}", "trim_cable", move(rot(torus(0.0175, 0.003, (-0.210, 0, 0.0245), "x", 18, 6), z=6 * k + (180 if k > 0 else 0)), FEET * k, 0.006 * k, 0), detail=0.5)
save()
