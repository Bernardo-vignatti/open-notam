# texture: 1024
# New asphalt, just laid over a milled stretch: two passes side by side, still black, with the marks of the roller. Metres, Z up.
# One piece goes on where another ends.
# standing apart: any
from ground import *

random.seed(12)
W = 4.16
g = Relief(4.4, 6.0, seed=67)
x, y = g.x, g.y
ragged = 0.012 * g.line(0.16, 1.5) + 0.004 * g.line(0.02, 1.4)
inside = np.minimum(x + W / 2 - ragged, W / 2 - 0.012 * g.line(0.16, 1.5) - x)
new = smooth(inside, -0.003, 0.006)
fine, tone, dome = g.cells(0.0105)
broad, streaks, film = g.cloud(0.9, 1.0, 4), g.cloud(0.06, 1.0, 20), g.dust(0.8, 3)
# The joint between the two passes, and the edge of each pass of the drum.
joint = smooth(np.abs(x + 0.02 + 0.004 * g.line(0.3)), 0.011, 0.003)
drum = np.minimum(np.abs(np.abs(x) - 0.62), np.abs(np.abs(x) - 1.55))
mark = smooth(drum, 0.020, 0.004) * (0.4 + 0.6 * g.cloud(0.6, 1.0, 6))
# Crumbs of mix that fell beside it.
spill = smooth(inside, -0.11, -0.004) * (1 - new) * smooth(g.cloud(0.03, 1.5), 0.50, 0.66)
g.lay(spill, (0.022, 0.021, 0.020), 0.85)
g.lay(new, ((0.0125, 0.0122, 0.012), (0.040, 0.0388, 0.0375), 0.20 * broad + 0.55 * dome * tone + 0.25 * streaks), 0.72 + 0.10 * (broad - 0.5))
g.lay(new * np.clip(0.30 * film - 0.10, 0, 0.2), (0.115, 0.105, 0.092), 0.95)
g.tint(1 - 0.45 * joint * new - 0.18 * mark * new)
g.height += new * (0.006 + 0.0015 * dome + 0.003 * (broad - 0.5) + 0.0010 * (streaks - 0.5) - 0.004 * joint + 0.0012 * mark) + 0.004 * spill
sheet(g)


def beside():
    return random.choice(SIDES) * (W / 2 + 0.03 + abs(random.gauss(0, 0.06))), random.uniform(-2.95, 2.95)


if LOD < 2:
    part("crumbs", "earth_asphalt", crumbs(110, beside, (0.003, 0.013)), sharp=22)
save()
