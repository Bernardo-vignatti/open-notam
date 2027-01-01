# texture: 1024
# One pass of a milling machine: the old surface is gone, and its teeth left a groove every 15 mm. Metres, Z up.
# One strip goes on where another ends, and the next pass fits beside it, 2.08 m away: the sheets touch and never lie over each other.
# standing apart: any
from ground import *

random.seed(6)
W = 2.0
g = Relief(2.08, 6.0, seed=58)
x, y = g.x, g.y
bite = 0.022 * g.line(0.10, 1.6) * 0.35 + 0.004 * g.line(0.02, 1.5)
other = 0.022 * g.line(0.10, 1.6) * 0.35 + 0.004 * g.line(0.02, 1.5)
inside = np.minimum(x + W / 2 - bite, W / 2 - other - x)
milled = smooth(inside, -0.002, 0.005)
STEP = 0.015
row = np.round(x / STEP)
across = np.abs(x / STEP - row) * 2  # 0 in the middle of a groove, 1 on the ridge
# The teeth are set in a spiral, so each groove starts its bites a little after the one beside it.
bites = np.abs(((y * 40 / 1.0 + np.abs(row) * 0.37 + 0.35 * g.cloud(0.05)) % 1) * 2 - 1)
fine, tone, dome = g.cells(0.013)
broad, patch_, dust = g.cloud(0.9, 1.0, 3), g.cloud(0.18, 1.7), g.dust(0.7, 2)
ridge = smooth(across, 0.35, 1.0) * (0.55 + 0.45 * bites) * smooth(patch_, 0.12, 0.35)
# Fines the sweeper left along both sides.
spill = smooth(np.abs(x), W / 2 + 0.040, W / 2 + 0.015) * (1 - milled)
g.lay(spill * np.clip(1.5 * dust + 0.10, 0, 0.95), ((0.10, 0.093, 0.082), (0.165, 0.150, 0.128), patch_), 0.96)
stone_ = smooth(tone, 0.45, 0.95) * dome * 1.5
g.lay(milled, ((0.060, 0.057, 0.053), (0.225, 0.212, 0.192), 0.14 + 0.24 * ridge + 0.30 * stone_ + 0.24 * (broad - 0.4) + 0.12 * (patch_ - 0.5)), 0.93)
g.lay(milled * np.clip(0.9 * dust - 0.25, 0, 0.5) * (1 - 0.6 * ridge), (0.185, 0.168, 0.142), 0.96)
# The foot of the step on each side, always in the shade.
g.tint(1 - 0.72 * milled * np.exp(-np.clip(inside, 0, 9) / 0.022))
g.height += milled * (-0.030 + 0.0042 * ridge + 0.0022 * dome * tone) + 0.004 * spill * dust
sheet(g)


def edges():
    return random.choice(SIDES) * (W / 2 + 0.02 - abs(random.gauss(0, 0.08))), random.uniform(-2.95, 2.95)


if LOD < 2:
    part("crumbs", "earth_asphalt", crumbs(150, edges, (0.003, 0.016)), sharp=22)
save()
