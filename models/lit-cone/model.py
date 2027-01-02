# texture: 1024
# Cone of Japanese works, 0.70 m, with a lamp inside: all of it shines red at night. A wide white band, a square foot, and a rubber ring that keeps it down. Metres, Z up.
# joined: shell *, neck *, band *, foot *, ring *, top *, lips *, grip *
from kit import *

FINISHES["plastic_lit"] = dict(color=(0.84, 0.060, 0.030), rough=0.34, glow=(0.26, 0.012, 0.006))
FINISHES["lamp_cone"] = dict(color=(0.84, 0.060, 0.030), rough=0.20, glow=(0.80, 0.030, 0.012))
LOW, TOP, R0, R1 = 0.028, 0.690, 0.142, 0.030
at = lambda z: R0 + (R1 - R0) * (z - LOW) / (TOP - LOW)  # noqa: E731
BANDS = ((0.345, 0.470), (0.545, 0.600))
if LOD:
    n = 8 if LOD == 2 else 6
    part("shell", "plastic_lit", turned([(LOW, 0), (LOW, R0), (TOP, R1), (TOP, 0)], n, "z"))
    part("foot", "plastic_lit" if LOD == 3 else "plastic_black", box(0.38, 0.38, 0.030, (0, 0, 0.016)))
    part("band", "reflect_white", [turned([(a, at(a) - 0.01), (a, at(a) + 0.006), (b, at(b) + 0.006), (b, at(b) - 0.01)], n, "z") for a, b in (BANDS if LOD == 2 else BANDS[:1])])
    save()

SKIN = [(LOW - 0.006, R0 + 0.010), (LOW + 0.006, R0 + 0.006), (LOW + 0.016, at(LOW + 0.016)), *[(z, at(z) - d) for a, b in BANDS for z, d in ((a - 0.004, 0), (a, 0.003), (b, 0.003), (b + 0.004, 0))], (TOP - 0.020, at(TOP - 0.020))]
part("shell", "plastic_lit", turned([(LOW - 0.006, 0.0), *SKIN, (TOP - 0.020, 0.0)], 44, "z"), detail=1.3)
part("band", "reflect_white", [turned([(a, at(a) - 0.0045), (a, at(a) + 0.0012), (b, at(b) + 0.0012), (b, at(b) - 0.0045)], 44, "z") for a, b in BANDS], detail=1.2)
part("foot", "plastic_black", cut(bevel(prism(rect(0.380, 0.380, r=0.045, segs=5), "z", 0.008, 0.0235), (lambda p, d: p.z > 0.02, 0.006), segs=2), [box(0.050, 0.014, 0.05, (0.150 * i, 0.150 * j, 0.02), 0.004, 1) for i in SIDES for j in SIDES]), [box(0.060, 0.060, 0.0095, (0.150 * i, 0.150 * j, 0.0050), 0.003, 1) for i in (-1, 0, 1) for j in (-1, 0, 1) if i or j], detail=0.9)
# The ring that weighs it down lies round its foot
part("ring", "rubber_tyre", turned([(0.0235, 0.1585), (0.0235, 0.180), (0.032, 0.186), (0.050, 0.184), (0.058, 0.172), (0.058, 0.150), (0.052, 0.1405), (0.040, 0.1430)], 40, "z"), detail=0.8)
# The lamp itself shows in a ring under the top
part("neck", "lamp_cone", turned([(TOP - 0.036, at(TOP - 0.036) - 0.006), (TOP - 0.036, at(TOP - 0.036) + 0.0016), (TOP - 0.0225, at(TOP - 0.0225) + 0.0016), (TOP - 0.0225, at(TOP - 0.0225) - 0.006)], 32, "z"), detail=1.2)
# The top: where a bar hooks on, with the cells that charge its battery
part("top", "plastic_black", turned([(TOP - 0.022, 0), (TOP - 0.022, 0.036), (TOP - 0.008, 0.040), (TOP + 0.002, 0.040), (TOP + 0.010, 0.034), (TOP + 0.010, 0)], 28, "z"), detail=0.9)
part("grip", "metal_black", tube([(-0.020, 0, TOP + 0.006), (-0.020, 0, TOP + 0.040), (0.020, 0, TOP + 0.040), (0.020, 0, TOP + 0.006)], 0.0045, 10, 0.014), detail=0.6)
part("cells", "plastic_gloss", [box(0.016, 0.034, 0.002, (0.0, 0, TOP + 0.0106))], detail=0.5)
save()
