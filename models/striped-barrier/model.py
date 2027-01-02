# texture: 2048
# Low barrier of European and Australian aerodromes: three hollow pieces filled with water, red, white and red, 3 m in all and 0.5 m high, so that a wing passes over it. A reflective strip on both faces and two red lamps that stay on. Metres, Z up.
# joined: shell_* shell_*, strips_* shell_*, flasher* *, red* *, seats shell_*, caps shell_*, plugs shell_*, links shell_*, pins links, pins shell_*, ribs_* shell_*
from kit import *

FINISHES["plastic_scarlet"] = dict(color=(0.70, 0.032, 0.024), rough=0.46)
FINISHES["reflect_scarlet"] = dict(color=(0.78, 0.030, 0.022), rough=0.28)
LONG, TOP, LAMPS = 0.98, 0.50, 1.28
SIDE = [(-0.255, 0.0), (0.255, 0.0), (0.255, 0.085, 0.030), (0.175, 0.185, 0.050), (0.120, TOP, 0.045), (-0.120, TOP, 0.045), (-0.175, 0.185, 0.050), (-0.255, 0.085, 0.030)]
on_face = lambda z: 0.175 - (z - 0.185) * (0.055 / (TOP - 0.185))  # noqa: E731 - how far out the upper face is at this height
AT = (-1.0, 0.0, 1.0)

if LOD:
    flat = [p[:2] for p in SIDE]
    if LOD == 2:
        for name, where in (("scarlet", (-1, 1)), ("white", (0,))):
            part(f"shell_{name}", f"plastic_{name}", [prism(flat, "x", x - 0.49, x + 0.49) for x in where])
        part("strips", "reflect_white", [prism([(s * (on_face(0.28) + 0.004), 0.28), (s * (on_face(0.40) + 0.004), 0.40), (s * 0.05, 0.40), (s * 0.05, 0.28)], "x", x - 0.42, x + 0.42) for x in (-1, 1) for s in SIDES])
        part("lamp_body", "plastic_yellow", [box(0.11, 0.07, 0.10, (LAMPS * k, 0, TOP + 0.05)) for k in SIDES])
        part("red", "lamp_red", [cyl(0.082, 0.080, "y", (LAMPS * k, 0, TOP + 0.185), 10) for k in SIDES])
    else:
        low = [(-0.25, 0), (-0.13, TOP), (0.13, TOP), (0.25, 0)]
        part("shell_scarlet", "plastic_scarlet", [prism(low, "x", x - 0.5, x + 0.5) for x in (-1, 1)])
        part("shell_white", "plastic_white", prism(low, "x", -0.5, 0.5))
        part("red", "lamp_red", [box(0.15, 0.07, 0.22, (LAMPS * k, 0, TOP + 0.13)) for k in SIDES])
    save()


def shell(x):
    """One piece: its foot with two gaps for a fork, a long bay on both faces for the strip, grooves that stiffen it, and a tongue that fits the next one."""
    a, b = x - LONG / 2, x + LONG / 2
    body = bevel(prism(SIDE, "x", a, b), (lambda p, d: abs(abs(p.x - x) - LONG / 2) < 0.01 and p.z > 0.02, 0.014), segs=3)
    holes = [box(0.155, 1.0, 0.062, (x + 0.230 * i, 0, 0.030), 0.010) for i in SIDES]
    for s in SIDES:
        bay = prism([(s * (on_face(0.255) - 0.010), 0.255), (s * (on_face(0.425) - 0.010), 0.425), (s * 0.35, 0.425), (s * 0.35, 0.255)], "x", x - 0.425, x + 0.425)
        holes.append(bay)
        holes += [move(rot(box(0.030, 0.060, 0.055, (0, 0, 0), 0.012), s * 20), x + 0.115 * i, s * 0.232, 0.128) for i in (-3.4, -2.3, -1.15, 0, 1.15, 2.3, 3.4)]
    return cut(body, *holes)


for name, where in (("scarlet", (-1, 1)), ("white", (0,))):
    part(f"shell_{name}", f"plastic_{name}", [shell(AT[1] + x) for x in where], detail=1.25)


def strip(x, s):
    """The sheeting in its bay, half a millimetre thick, with a round corner."""
    sheet = prism(rect(0.820, 0.146, r=0.018, segs=4), "y", -0.0006, 0.0006)
    return move(rot(sheet, s * math.degrees(math.atan2(0.055, TOP - 0.185))), x, s * (on_face(0.340) - 0.0088), 0.340)


part("strips_white", "reflect_white", [strip(x, s) for x in (-1, 1) for s in SIDES], detail=1.5)
part("strips_scarlet", "reflect_scarlet", [strip(0, s) for s in SIDES], detail=1.5)
# --- What holds the three together: a knuckle between them and a long pin
part("links", "plastic_black", [box(0.050, 0.150, 0.300, (0.5 * k, 0, 0.235), 0.010, 2) for k in SIDES], detail=0.7)
part("pins", "metal_zinc", [cyl(0.0125, 0.060, "z", (0.5 * k, 0, 0.405), 14, 0.002) for k in SIDES], [torus(0.026, 0.0055, (0.5 * k, 0, 0.458), "y", 18, 6) for k in SIDES], detail=0.7)
part("links_end", "plastic_black", [cut(box(0.055, 0.120, 0.090, (1.5135 * k, 0, z), 0.010, 2), cyl(0.0145, 0.3, "z", (1.518 * k, 0, z), 14)) for k in SIDES for z in ((0.180, 0.370) if k > 0 else (0.275,))], detail=0.8)
# --- Where the water goes in and out
part("caps", "plastic_black", [turned([(TOP - 0.006, 0), (TOP - 0.006, 0.050), (TOP + 0.014, 0.050), (TOP + 0.020, 0.044), (TOP + 0.020, 0.030), (TOP + 0.012, 0.028), (TOP + 0.012, 0)], 26, "z", (x, 0, 0)) for x in AT], [box(0.054, 0.010, 0.010, (x, 0, TOP + 0.0155), 0.002, 1) for x in AT], detail=0.9)
part("plugs", "plastic_black", [cyl(0.020, 0.024, "y", (x + 0.400, s * 0.253, 0.052), 14, 0.004) for x in AT for s in SIDES], detail=0.6)
# --- Lamps
part("seats", "plastic_black", [box(0.135, 0.090, 0.016, (LAMPS * k, 0, TOP + 0.006), 0.005, 1) for k in SIDES], detail=0.6)
for k in SIDES:
    flasher(LAMPS * k, 0, TOP + 0.0135, "red", 0.9, tag="_r" if k > 0 else "_l")
save()
