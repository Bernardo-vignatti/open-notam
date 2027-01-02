# texture: 1024
# Unserviceability cone of Australian aerodromes: white and wide, 0.5 m high and 0.75 m across, with a red band 0.25 m high in the middle, and a red lamp that stays on. Metres, Z up.
# joined: band cone, base cone, rivets cone, rivets base, flasher* *, red* *, lamp_foot *
from kit import *

FINISHES["reflect_scarlet"] = dict(color=(0.78, 0.030, 0.022), rough=0.28)
R0, R1, LOW, TOP = 0.338, 0.062, 0.028, 0.500
at = lambda z: R0 + (R1 - R0) * (z - LOW) / (TOP - LOW)  # noqa: E731
A, B = 0.135, 0.385
if LOD:
    n = 12 if LOD == 2 else 6
    part("cone", "plastic_white", turned([(0.0, 0), (0.0, 0.372), (LOW, 0.372), (LOW, R0), (TOP, R1), (TOP, 0)] if LOD == 2 else [(0.0, 0), (0.0, R0), (TOP, R1), (TOP, 0)], n, "z"))
    if LOD == 2:
        part("band", "reflect_scarlet", turned([(A, at(A) - 0.03), (A, at(A) + 0.005), (B, at(B) + 0.005), (B, at(B) - 0.03)], n, "z"))
        part("lamp_body", "plastic_yellow", box(0.09, 0.055, 0.11, (0, 0, TOP + 0.05)))
    else:
        part("band", "reflect_scarlet", turned([(A, 0), (A, at(A) + 0.02), (B, at(B) + 0.02), (B, 0)], n, "z"))
    part("red", "lamp_red", box(0.13, 0.05, 0.13, (0, 0, TOP + 0.165)))
    save()

# --- A moulded shell: its rim rolls out over the ground, and a step keeps the band from wear
OUT = [(LOW - 0.014, 0.366), (LOW - 0.002, 0.364), (LOW + 0.004, 0.352), (LOW + 0.014, at(LOW + 0.014) + 0.003), (A - 0.006, at(A - 0.006)), (A, at(A) - 0.0025), (B, at(B) - 0.0025), (B + 0.006, at(B + 0.006)), (TOP - 0.014, at(TOP - 0.014)), (TOP - 0.003, R1 - 0.006), (TOP, R1 - 0.016), (TOP, 0.0)]
part("cone", "plastic_white", turned([(LOW - 0.014, 0.0), *OUT], 56, "z"), detail=1.2)
part("band", "reflect_scarlet", turned([(A, at(A) - 0.005), (A, at(A) + 0.0012), (B, at(B) + 0.0012), (B, at(B) - 0.005)], 56, "z"), detail=1.2)
part("base", "rubber_tyre", turned([(0.0005, 0), (0.0005, 0.368), (0.004, 0.375), (0.013, 0.375), (0.0165, 0.368), (0.0165, 0)], 56, "z"), detail=0.8)
part("rivets", "metal_zinc", [move(rot(ball(0.008, (0, 0, 0), 8, (1, 1, 0.6)), 0), 0.358 * cos(60 * i + 15), 0.358 * sin(60 * i + 15), LOW - 0.001) for i in range(6)], detail=0.5)
part("lamp_foot", "plastic_black", cyl(0.040, 0.016, "z", (0, 0, TOP + 0.007), 20, 0.004))
flasher(0, 0, TOP + 0.0145, "red", 0.8)
save()
