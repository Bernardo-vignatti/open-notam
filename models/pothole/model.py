# texture: 1024
# A hole in asphalt: the top layer broke away, a second one below it too, and the stones of the base show. Metres, Z up.
# standing apart: any
from ground import *

random.seed(9)
g = Relief(2.8, 2.8, seed=77)
x, y = g.x, g.y
angle, r = np.arctan2(y, x), np.hypot(x, y)
lobes = 0.60 + 0.10 * np.cos(2 * angle + 0.6) + 0.055 * np.cos(3 * angle - 1.1) + 0.03 * np.cos(5 * angle + 2)
jag = 0.10 * (g.cloud(0.22, 1.2) - 0.5) + 0.05 * (g.cloud(0.05, 1.5) - 0.5)
inside = lobes + jag - r  # metres in from the rim
ledge = 0.055 + 0.11 * g.cloud(0.30)  # the lower layer broke a little farther in
top, low = smooth(inside, -0.002, 0.010), smooth(inside - ledge, -0.004, 0.014)
fine, tone, dome = g.cells(0.012)
grit, tone_big, big = g.cells(0.034, 0.3)
clouds, dust, film = g.cloud(0.35), g.cloud(0.10, 1.4), g.dust(0.45)
bowl = np.clip(inside / 0.55, 0, 1)

# Cracks around it, along the rim and away from it, tight at the edge and gone half a metre out.
edge, own, _ = g.cells(0.24, 0.7)
ring = smooth(inside, -0.62, -0.08) * smooth(g.cloud(0.5), 0.22, 0.45)
thin = (0.0014 + 0.0042 * g.cloud(0.2)) * (0.5 + ring)
crack = smooth(edge, thin * 1.7, thin * 0.6) * ring * (1 - top)

# What came out of the hole and was ground to dust by the wheels.
halo = smooth(inside, -0.75, 0.02)
g.lay(halo ** 1.4 * np.clip(1.5 * film - 0.18, 0, 0.75), ((0.12, 0.109, 0.093), (0.205, 0.182, 0.150), film), 0.96)
g.lay(ring * (0.08 + 0.16 * own) * (1 - top), (0.045, 0.043, 0.041), 0.9)
g.lay(crack, (0.010, 0.009, 0.009), 0.95)
# The broken layers: black bitumen with cut stones in it.
g.lay(top, ((0.026, 0.025, 0.024), (0.17, 0.16, 0.145), smooth(tone, 0.5, 1.0) * dome * 1.5), 0.86)
# The base: brown grit, coarser stones, damp in the middle.
damp = smooth(bowl + 0.5 * (clouds - 0.5), 0.45, 0.85)
earth = np.clip(0.25 + 0.55 * dust + 0.45 * (tone_big - 0.5) * smooth(big, 0.3, 0.6), 0, 1)
g.lay(low, ((0.060, 0.047, 0.034), (0.235, 0.195, 0.150), earth * (1 - 0.55 * damp)), 0.95)
g.rough -= 0.35 * damp * low * smooth(dust, 0.6, 0.3)
lump = np.sqrt(np.clip(big, 0, 1))
# Little light gets to the foot of a wall.
g.tint(1 - 0.62 * low * np.exp(-np.clip(inside - ledge, 0, 9) / 0.085) - 0.30 * low - 0.40 * (top - low) * np.exp(-np.clip(inside, 0, 9) / 0.03))
g.height += -0.050 * top - (0.055 + 0.060 * bowl) * low + 0.020 * lump * tone_big * low + 0.003 * dome * tone * (top - low) - 0.018 * crack + 0.008 * (dust - 0.5) * low + (own - 0.5) * 0.004 * ring * (1 - top)
sheet(g)


def around(close, spread):
    def where():
        a, d = random.uniform(0, 360), random.gauss(close, spread)
        return d * cos(a), d * sin(a)
    return where


if LOD < 2:
    part("chunks", "earth_asphalt", crumbs(16, around(0.70, 0.12), (0.022, 0.050), 0.12), sharp=22, detail=1.4)
    part("stones", "earth_gravel", crumbs(70, around(0.42, 0.22), (0.007, 0.026)), sharp=22)
    part("crumbs", "earth_asphalt", crumbs(110, around(0.85, 0.24), (0.004, 0.018)), sharp=22)
elif LOD == 2:
    part("chunks", "earth_asphalt", crumbs(12, around(0.70, 0.12), (0.022, 0.045), 0.12), sharp=22)
save()
