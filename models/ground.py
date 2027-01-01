"""Damage to a pavement. It cannot be dug into the simulator's ground, so each one is carved here as a relief, a height
for every point, and that relief becomes the picture on a thin sheet: its colour, its shadows, how light falls on it and
how much of the pavement it covers. Loose stones, earth and cables lie on top, as real solids.

Metres. X across, Y along, 0 is the pavement and down is negative. Colours are linear light, as in reality: old asphalt
is about 0.08, concrete 0.25. Everything repeats from one end to the other, so pieces may go one after the other.
"""
from kit import *

LIFT = 0.012  # metres from the ground to the sheet, so that they do not fight for the same place


class Relief:
    def __init__(self, wide, long, seed, size=2048):
        self.wide, self.long, self.size, self.random = wide, long, size, np.random.default_rng(seed)
        self.x = np.broadcast_to(((np.arange(size, dtype=np.float32) + 0.5) / size - 0.5) * wide, (size, size))
        self.y = np.broadcast_to((((np.arange(size, dtype=np.float32) + 0.5) / size - 0.5) * long)[:, None], (size, size))
        self.height, self.cover, self.rough = (np.full((size, size), v, np.float32) for v in (0, 0, 0.9))
        self.color = np.zeros((size, size, 3), np.float32)
        # How many waves per metre each number of the transform stands for.
        self.waves = np.fft.rfftfreq(size, wide / size)[None, :].astype(np.float32), np.fft.fftfreq(size, long / size)[:, None].astype(np.float32)

    # --- What to carve with. All give a value for each point

    def cloud(self, size, rough=1.0, stretch=1.0):
        """From 0 to 1, in patches of about size metres with finer ones inside. rough: how strong those are. stretch: how much longer they are along Y."""
        a, b = self.waves
        strength = (1 + (a * size) ** 2 + (b * size * stretch) ** 2) ** (-1.6 / rough)
        strength[0, 0] = 0
        v = np.fft.irfft2(np.fft.rfft2(self.random.standard_normal((self.size, self.size), np.float32)) * strength, (self.size, self.size))
        return (1 / (1 + np.exp(-1.7 * v / v.std()))).astype(np.float32)

    def dust(self, size, stretch=1.0):
        """How dirt settles: thicker and thinner at every size, with no edge anywhere. Around 0.5."""
        return 0.5 * self.cloud(size, 1.9, stretch) + 0.5 * self.cloud(size * 0.22, 2.2, stretch)

    def line(self, size, rough=1.0):
        """The same along Y only: the course of a crack, or the edge of a cut."""
        f = np.fft.rfftfreq(self.size, self.long / self.size)
        strength = (1 + (f * size) ** 2) ** (-1.1 / rough)
        strength[0] = 0
        v = np.fft.irfft(np.fft.rfft(self.random.standard_normal(self.size)) * strength, self.size)
        return (v / v.std()).astype(np.float32)[:, None]

    def blur(self, field, size):
        a, b = self.waves
        return np.fft.irfft2(np.fft.rfft2(field) * np.exp(-2 * (math.pi * size) ** 2 * (a * a + b * b)), (self.size, self.size)).astype(np.float32)

    def cells(self, size, warp=0.0, rough=0.8):
        """Stones, or blocks between cracks, of about size metres. Gives metres to the edge of each one, a number of its own from 0 to 1, and how near its middle is.
        warp: how far their edges wander, next to their size."""
        nx, ny = max(1, round(self.wide / size)), max(1, round(self.long / size))
        u, v = (self.x / self.wide + 0.5) * nx, (self.y / self.long + 0.5) * ny
        if warp:
            u, v = u + (self.cloud(size * 0.8, rough) - 0.5) * warp, v + (self.cloud(size * 0.8, rough) - 0.5) * warp
        i, j = np.floor(u).astype(np.int32), np.floor(v).astype(np.int32)
        spots, own = self.random.random((ny, nx, 2), np.float32), self.random.random((ny, nx), np.float32)
        first, second, which = np.full(u.shape, 9, np.float32), np.full(u.shape, 9, np.float32), np.zeros(u.shape, np.float32)
        for dj in (-1, 0, 1):
            for di in (-1, 0, 1):
                a, b = (i + di) % nx, (j + dj) % ny
                far = np.hypot(i + di + spots[b, a, 0] - u, j + dj + spots[b, a, 1] - v)
                closer = far < first
                second = np.where(closer, first, np.minimum(second, far))
                which = np.where(closer, own[b, a], which)
                first = np.where(closer, far, first)
        return (second - first) * size / 2, which, np.clip(1 - first, 0, 1)

    # --- Paint

    def lay(self, where, color, rough=None):
        """Covers what is there. where: from 0 to 1. color: three numbers, or two colours and what goes from one to the other."""
        if len(color) == 3 and isinstance(color[0], tuple):
            low, high, t = color
            color = np.array(low, np.float32) + (np.array(high, np.float32) - np.array(low, np.float32)) * np.clip(t, 0, 1)[..., None]
        where = np.clip(where, 0, 1).astype(np.float32)
        total = where + self.cover * (1 - where)
        share = (where / np.maximum(total, 1e-5))[..., None]
        self.color = (self.color * (1 - share) + np.asarray(color, np.float32) * share).astype(np.float32)
        if rough is not None:
            self.rough = self.rough * (1 - share[..., 0]) + rough * share[..., 0]
        self.cover = total

    def tint(self, by):
        self.color = self.color * by[..., None].astype(np.float32)

    def open_sky(self):
        """How much light reaches each point: little at the foot of a wall or in a crack."""
        light = np.ones_like(self.height)
        for size in (0.006, 0.02, 0.06, 0.18, 0.4):
            light *= 1 - 0.62 * np.clip((self.blur(self.height, size) - self.height) / (size * 1.1), 0, 1)
        return light

    def save(self):
        """The pictures, next to the model: bake.py looks for them there. For the full version only: the others use the same."""
        if LOD:
            return
        light = self.open_sky()
        tilt = [np.clip((np.roll(self.height, -1, k) - np.roll(self.height, 1, k)) / (2 * step), -1.6, 1.6) for k, step in ((1, self.wide / self.size), (0, self.long / self.size))]
        long = np.sqrt(1 + tilt[0] ** 2 + tilt[1] ** 2)
        c = np.clip(self.color * (0.30 + 0.70 * light[..., None]), 0, 1)
        c = np.where(c <= 0.0031308, 12.92 * c, 1.055 * c ** (1 / 2.4) - 0.055)
        one, none = np.ones_like(light), np.zeros_like(light)
        for kind, channels in (
            ("ALBEDO", (c[..., 0], c[..., 1], c[..., 2], self.cover)), ("COMP", (light, np.clip(self.rough, 0.05, 1), none, one)),
            ("NORMAL", (0.5 - 0.5 * tilt[0] / long, 0.5 + 0.5 * tilt[1] / long, 0.5 + 0.5 / long, one)),  # MSFS follows DirectX: green points down
        ):
            image = bpy.data.images.new(kind, self.size, self.size, alpha=kind == "ALBEDO")
            image.colorspace_settings.name = "sRGB" if kind == "ALBEDO" else "Non-Color"
            image.pixels.foreach_set(np.stack(channels, 2).astype(np.float32).ravel())
            image.filepath_raw, image.file_format = f"{os.path.splitext(sys.argv[1])[0]}-{kind}.png", "PNG"
            image.save()


def sheet(relief):
    """The thin sheet the pictures go on. Not a solid: check.py leaves it out."""
    relief.save()
    x, y = relief.wide / 2, relief.long / 2
    m = bpy.data.meshes.new("sheet")
    m.from_pydata([(-x, -y, LIFT), (x, -y, LIFT), (x, y, LIFT), (-x, y, LIFT)], [], [(0, 1, 2, 3)])
    o = bpy.data.objects.new("sheet", m)
    m.materials.append(finish("sheet"))
    scene.collection.objects.link(o)


def fresh_line(wide, color, border=0.0, seed=70):
    """A line just painted, along Y: the sheet it lies on. border: metres of black beside it. What is left of the old one still shows along it."""
    g = Relief(wide + 2 * border + 0.30, 6.0, seed=seed)
    x = g.x
    fine, tone, dome = g.cells(0.0105)
    broad, cloudy = g.cloud(0.8, 1.0, 4), g.cloud(0.10, 1.5)
    edge = 0.0035 * g.line(0.06, 1.4)
    inside = lambda w, at=0.0: w / 2 - np.abs(x - at - edge * 0.6) + 0.0015 * (cloudy - 0.5)  # noqa: E731
    # The brooms left the pavement clean and a little lighter, and the old line worn through.
    old = smooth(inside(wide * 0.94, 0.045), -0.004, 0.004) * smooth(0.55 * cloudy + 0.45 * dome * tone, 0.42, 0.62)
    g.lay(0.55 * old, tuple(0.42 * c + 0.10 for c in color), 0.92)
    if border:
        g.lay(smooth(inside(wide + 2 * border), -0.003, 0.003) * (0.90 + 0.10 * dome), ((0.010, 0.010, 0.010), (0.022, 0.0215, 0.021), broad), 0.55)
    # What the air carried past the edge: fine drops, fewer and fewer.
    spots, own, near = g.cells(0.006)
    mist = (own > 0.80 - 0.45 * smooth(inside(wide), -0.055, 0.0)) * smooth(near, 0.55, 0.75) * smooth(inside(wide), -0.070, -0.004)
    g.lay(0.75 * mist, color, 0.6)
    # The paint lies on the stones and runs thin between them. Glass beads make it shine.
    wet = smooth(inside(wide), -0.0025, 0.0025)
    g.lay(wet * (0.90 + 0.10 * smooth(dome, 0.15, 0.45)), (tuple(0.86 * c for c in color), color, 0.35 + 0.4 * broad + 0.35 * dome), 0.38)
    _, bead, top = g.cells(0.0032)
    g.rough = np.where((wet > 0.5) & (bead > 0.72), 0.12, g.rough)
    g.tint(1 - 0.16 * wet * (1 - smooth(dome, 0.05, 0.35)))
    g.height += 0.0016 * dome * tone + 0.0009 * wet + 0.0006 * wet * (bead > 0.72) * top
    sheet(g)
    # Grains the brooms left, beside it and never on what is wet.
    random.seed(seed)
    if LOD < 2:
        part("crumbs", "earth_asphalt", crumbs(26, lambda: (random.choice(SIDES) * (wide / 2 + border + random.uniform(0.03, 0.13)), random.uniform(-2.9, 2.9)), (0.003, 0.008)), sharp=22)


taken = []  # x, y and radius of what already lies on the pavement


def crumbs(n, where, sizes, sink=0.2):
    """Loose stones on the pavement, none inside another. where() gives x and y."""
    out = []
    for _ in range(n):
        size = sizes[0] + (sizes[1] - sizes[0]) * random.random() ** 2.2
        x, y = where()
        while any(math.hypot(x - a, y - b) < r + size * 0.85 for a, b, r in taken):
            x, y = where()
        taken.append((x, y, size * 0.85))
        m = stone(size)
        out.append(move(m, x, y, -min(v.co.z for v in m.vertices) - size * sink))
    return out
