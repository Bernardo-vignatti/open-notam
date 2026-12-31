# texture: 1024
# A repair: the bad piece was cut out with a saw, filled with new asphalt and its joint sealed with hot bitumen. Metres, Z up.
# standing apart: any
from ground import *

random.seed(2)
W, L = 2.0, 3.0
g = Relief(2.8, 3.8, seed=23)
x, y = g.x, g.y
wave = 0.006 * (g.cloud(0.5) - 0.5) + 0.004 * (g.cloud(0.02, 1.4) - 0.5)
inside = np.minimum(W / 2 - np.abs(x), L / 2 - np.abs(y)) + wave
new = smooth(inside, -0.002, 0.004)
fine, tone, dome = g.cells(0.0095)
broad, streaks = g.cloud(0.6), g.cloud(0.05, 1.0, 14)
# The saw always runs a little past the corner.
over = 0.16
cut_ = np.maximum(smooth(np.abs(np.abs(x) - W / 2), 0.0032, 0.0018) * smooth(np.abs(y), L / 2 + over, L / 2 + over - 0.02), smooth(np.abs(np.abs(y) - L / 2), 0.0032, 0.0018) * smooth(np.abs(x), W / 2 + over, W / 2 + over - 0.02))
film = g.dust(0.5)
g.lay(smooth(inside, -0.30, 0.0) * 0.45 * film, (0.17, 0.155, 0.13), 0.95)
g.lay(cut_, (0.012, 0.011, 0.011), 0.9)
# New asphalt: nearly black, close-grained, with the marks of the roller and tyres that brought dust.
g.lay(new, ((0.016, 0.0155, 0.015), (0.044, 0.0425, 0.041), 0.25 * broad + 0.60 * dome * tone + 0.15 * streaks), 0.86)
g.lay(new * np.clip(0.42 * film - 0.10, 0, 0.3), (0.14, 0.128, 0.11), 0.95)
# The seal: poured by hand along the joint, so its width wanders and it shines.
band = 0.036 + 0.014 * (g.cloud(0.25) - 0.5) + 0.010 * (g.cloud(0.05) - 0.5)
seal = smooth(np.abs(inside - 0.004), band, band - 0.005)
g.lay(seal, ((0.007, 0.007, 0.007), (0.016, 0.0155, 0.015), g.cloud(0.08)), 0.42)
g.lay(seal * np.clip(0.6 * film - 0.18, 0, 0.4), (0.12, 0.11, 0.095), 0.9)
g.height += 0.005 * new + 0.0016 * dome * new + 0.0025 * seal * (1 - (np.abs(inside - 0.004) / 0.045) ** 2).clip(0, 1) - 0.012 * cut_ * (1 - seal) * (1 - new) + 0.003 * new * (broad - 0.5) + 0.0010 * new * (streaks - 0.5)
sheet(g)


def along_joint():
    k, t = random.choice(SIDES), random.uniform(-1, 1)
    return (k * (W / 2 + random.gauss(0.06, 0.09)), t * L / 2) if random.random() < 0.6 else (t * W / 2, k * (L / 2 + random.gauss(0.06, 0.09)))


if LOD < 2:
    part("crumbs", "earth_asphalt", crumbs(60, along_joint, (0.003, 0.012)), sharp=22)
save()
