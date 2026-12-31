# texture: 2048
# Portable toilet of the site: moulded walls, pale roof, vent pipe, on a skid. Metres, Z up, its door looks to -Y.
# joined: walls posts, walls skid, posts skid, roof walls, roof posts, door posts, door_frame posts, door_frame walls, door door_frame, door hinges, hinges door_frame, vent roof, vent vent, latch door, sign door, louvres walls, louvres vent_back, vent_back walls, skid skid, posts door_frame, sign door_frame, roof door_frame, vent walls, door roof, door skid, step skid, roof roof, words sign, words door
from kit import *

W, D, H = 0.545, 0.575, 2.12
if LOD:
    part("walls", "plastic_blue", box(2 * W, 2 * D, H - 0.16, (0, 0, 0.16 + (H - 0.16) / 2)))
    part("roof", "plastic_pale", prism([(-0.60, 2.10), (0.60, 2.10), (0.50, 2.22), (0, 2.30), (-0.50, 2.22)], "y", -0.63, 0.63))
    if LOD == 2:
        part("skid", "paint_dark", box(1.12, 1.18, 0.16, (0, 0, 0.08)))
        part("door", "plastic_pale", box(0.68, 0.02, 1.78, (0, -D - 0.008, 1.10)))
        part("vent", "plastic_black", cyl(0.055, 0.32, "z", (0.36, 0.42, 2.36), 7))
    save()
part("skid", "paint_dark", [bevel(box(0.13, 1.24, 0.095, (0.43 * k, 0, 0.0475)), (lambda p, d: abs(p.y) > 0.6 and abs(d.x) > 0.9, 0.05), segs=2) for k in SIDES], bevel(box(1.14, 1.20, 0.065, (0, 0, 0.1265)), (lambda p, d: True, 0.012), segs=2))


def moulded(w, h, ribs, t=0.022):
    """A wall panel on XZ with pressed ribs, its face to -Y."""
    m = box(w, t, h)
    press = [bevel(box(rw, 0.03, rh, (x, -t / 2 - 0.006, z)), (lambda p, d: p.y > -t / 2, 0.007), segs=1) for x, z, rw, rh in ribs]
    return cut(m, *press)


ribs = [((i - 2) * 0.182, -0.25, 0.108, 1.18) for i in range(5)]
walls = [move(rot(moulded(1.02, 1.90, ribs), z=90 * k), (W - 0.012) * k, 0, 1.115) for k in SIDES] + [move(rot(moulded(0.98, 1.90, [((i - 2) * 0.174, -0.12, 0.104, 1.40) for i in range(5)]), z=180), 0, D - 0.012, 1.115)]
slot = lambda k: box(0.2, 0.70, 0.26, (W * k, 0, 1.845), 0.02)  # noqa: E731
part("walls", "plastic_blue", cut(merged(walls), slot(1), slot(-1)), detail=1.2)
part("vent_back", "plastic_black", [box(0.006, 0.71, 0.27, ((W - 0.020) * k, 0, 1.845)) for k in SIDES], detail=0.4)
part("louvres", "plastic_blue", [move(rot(box(0.030, 0.698, 0.006), y=35 * k), (W - 0.010) * k, 0, 1.735 + 0.037 * i) for k in SIDES for i in range(7)])
part("posts", "plastic_pale", [bevel(box(0.075, 0.075, 1.93, ((W - 0.030) * k, (D - 0.030) * j, 1.120)), (lambda p, d: abs(d.z) > 0.9, 0.020), segs=3) for k in SIDES for j in SIDES])
part("door_frame", "plastic_pale", [box(0.135, 0.040, 1.93, (0.425 * k, -D + 0.020, 1.120), 0.006) for k in SIDES] + [box(0.76, 0.040, 0.075, (0, -D + 0.020, 2.045), 0.006), box(0.76, 0.040, 0.040, (0, -D + 0.020, 0.180), 0.006)])
panel = cut(bevel(box(0.712, 0.030, 1.800, (0, -D + 0.012, 1.104)), (lambda p, d: p.y < -D, 0.008), segs=2), [bevel(box(0.560, 0.03, h, (0, -D - 0.014, z)), (lambda p, d: p.y > -D - 0.01, 0.008), segs=1) for z, h in ((0.560, 0.52), (1.62, 0.44))])
part("door", "plastic_blue", panel, detail=1.5)
part("hinges", "metal_zinc", [cyl(0.0095, 0.085, "z", (-0.366, -D - 0.006, z), 12) for z in (0.42, 1.10, 1.80)])
part("latch", "plastic_black", [bevel(box(0.085, 0.030, 0.135, (0.285, -D - 0.016, 1.08)), (lambda p, d: p.y < -D - 0.02, 0.010), segs=2), box(0.022, 0.030, 0.080, (0.285, -D - 0.040, 1.08), 0.008)])
part("free", "lamp_white", box(0.045, 0.003, 0.018, (0.285, -D - 0.0320, 1.130)))
part("sign", "plastic_plate", box(0.20, 0.006, 0.20, (0, -D - 0.0095, 1.30), 0.002))
part("words", "paint_decal", move(letters("WC", 0.095), 0, -D - 0.0130, 1.30))
roof = outwards(loft([[(x, y, z) for x, y in rect(2 * a, 2 * b, r=r, segs=5)] for a, b, r, z in ((0.575, 0.612, 0.06, 2.070), (0.602, 0.640, 0.07, 2.075), (0.602, 0.640, 0.07, 2.115), (0.565, 0.600, 0.07, 2.150), (0.40, 0.43, 0.12, 2.235), (0.20, 0.22, 0.12, 2.268))]))
part("roof", "plastic_pale", roof, detail=1.1)
part("vent", "plastic_black", tube([(0.36, 0.40, 2.10), (0.36, 0.40, 2.46)], 0.048, 18), turned([(2.455, 0), (2.455, 0.075), (2.475, 0.078), (2.505, 0.030), (2.508, 0)], 20, "z", (0.36, 0.40, 0)), detail=0.7)
save()
