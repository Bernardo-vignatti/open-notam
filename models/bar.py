"""Light bars for the roof of a car. On top of kit.py. One half of a bar flashes twice, and then the other: scripts/lights.ts knows them by the names bar_a and bar_b."""
from kit import *

LIT = 3000  # smooth, see facing() in shape.py
FINISHES["glass_lens_thick"] = dict(color=(0.84, 0.86, 0.88), rough=0.06, alpha=0.24)  # a clear dome of 4 mm


def light_bar(style, at, ground=None):
    """at: the middle of its underside. ground: how high the roof is at (x, y), for the feet.
    clear: 1.24 m, a low clear lens with round mirrors inside, on two black feet. plate: 1.23 m, an amber lens all around, under an aluminium plate, with flat blocks of LEDs. short: 0.54 m, a clear lens held down by six screws with springs."""
    clear, plate = style == "clear", style == "plate"
    half, deep, floor = (0.620, 0.150, 0.0375) if clear else (0.615, 0.142, 0.022) if plate else (0.270, 0.125, 0.024)
    corner = [(half - 0.150, deep), (half, 0.085)] if clear else [(half - 0.085, deep), (half, 0.078)] if plate else [(half - 0.048, deep), (half, deep - 0.060)]
    x0, y0, z0 = at
    put = lambda m, x=0.0, y=0.0, z=0.0: move(m, x0 + x, y0 + y, z0 + z)  # noqa: E731
    outline = fillet([(x, y) for x, y in corner] + [(x, -y) for x, y in corner[::-1]] + [(-x, -y) for x, y in corner] + [(-x, y) for x, y in corner[::-1]], 0.050 if clear or plate else 0.030, 3)[::-1]

    def rings(*rows):
        """Through the outline, so far out at each height. The ends come down by the third number, if there is one."""
        return put(outwards(loft([[(x, y, z - (drop[0] * max(0, abs(x) / half - 0.7) if drop else 0)) for x, y in offset(outline, out)] for z, out, *drop in rows])))

    # What shines: round mirrors with an LED in the middle, or flat blocks of LEDs, each in a bright frame.
    lit, bright = {"bar_a": [], "bar_b": []}, []

    def block(x, y, turned_to, n):
        """n lamps side by side, looking to that angle from above."""
        spot = Matrix.Translation((x0 + x, y0 + y, z0 + floor)) @ Matrix.Rotation(rad(turned_to), 4, "Z")
        way, mine = (cos(turned_to), sin(turned_to), 0), lit["bar_a" if x < 0 else "bar_b"]
        add = lambda to, m: (m.transform(spot), to.append(m))  # noqa: E731
        if plate:
            add(bright, prism(rect(0.032 * n, 0.036, (0, 0.0190), 0.010, 2), "x", -0.012, 0))
            m = prism(rect(0.032 * n - 0.010, 0.026, (0, 0.0190), 0.006, 1), "x", -0.002, 0.0025)
            m.transform(spot)
            mine.append(facing(m, spot.translation, way, 2010))
            return
        pitch, r = (0.0400, 0.0188) if clear else (0.0440, 0.0205)
        add(bright, box(0.008, pitch * n + 0.004, 2 * r + 0.006, (-0.004, 0, r + 0.0015)))
        for i in range(n):
            o = (0, pitch * (i - (n - 1) / 2), r + 0.0020)
            for m, marks in ((turned([(0.0004, 0), (0.0004, r * 0.97), (0.0070, r), (0.0016, r * 0.50), (0.0016, 0)], 9 if clear else 16, "x", o), 20), (cyl(r * 0.42, 0.0040, "x", (0.0026, *o[1:]), 6 if clear else 9), LIT)):
                m.transform(spot)
                mine.append(facing(m, spot @ Vector(o), way, marks))

    if clear:
        part("bar_tray", "metal_aluminium", rings((0, -0.012), (0.006, 0), (0.020, 0), (0.023, -0.003)), detail=0.7)
        part("bar_base", "plastic_black", rings((0.0228, -0.006), (0.025, 0.003), (0.034, 0.003), (floor, -0.002)), put(box(0.90, 0.060, 0.030, (0, 0, floor + 0.0148)), 0, 0, 0), [put(box(w, 0.030, 0.034, (x, 0.098 * k, floor + 0.0168))) for k in SIDES for x, w in ((0, 0.120), (-0.250, 0.070), (0.250, 0.070))], detail=0.7)
        part("bar_lens", "glass_lens_thick", rings((floor - 0.0003, -0.003), (0.046, 0), (0.066, -0.003), (0.078, -0.012, 0.030), (0.086, -0.032, 0.045), (0.089, -0.070, 0.050)), sharp=50)
        for k in SIDES:
            for x in (0.1400, 0.3600):
                for j in SIDES:
                    block(x * k, 0.114 * j, 90 * j, 3)
            for j in SIDES:
                block(0.5230 * k, 0.0960 * j, (90 - 23.5 * k) * j, 2)
            block(0.5900 * k, 0, 0 if k > 0 else 180, 2)
    elif plate:
        part("bar_base", "plastic_black", rings((0, -0.012), (0.006, 0), (floor, 0.002)), put(box(0.96, 0.090, 0.046, (0, 0, floor + 0.0228))), detail=0.7)
        lens = rings((floor - 0.0003, -0.002), (0.032, 0.004), (0.050, 0.005), (0.064, -0.004), (0.073, -0.022))
        cuts = (-0.70, -0.4450, -0.1483, 0.1483, 0.4450, 0.70)
        part("bar_lens", "glass_amber", [common(copy(lens), put(box(b - a - 0.003, 0.5, 0.3, ((a + b) / 2, 0, 0)))) for a, b in zip(cuts, cuts[1:])], sharp=50)
        part("bar_plate", "metal_aluminium", put(bevel(box(0.895, 0.205, 0.0060, (0, 0, 0.0757)), (lambda p, d: True, 0.0020), segs=1)), detail=0.9)
        for k in SIDES:
            for i in range(4):
                for j in SIDES:
                    block((0.0560 + 0.1110 * i) * k, 0.108 * j, 90 * j, 3)
            for j in SIDES:
                block(0.5250 * k, 0.0870 * j, (45 if k > 0 else 135) * j, 2)
            block(0.5780 * k, 0, 0 if k > 0 else 180, 2)
    else:
        part("bar_base", "plastic_black", rings((0, -0.010), (0.006, 0.003), (0.020, 0.005), (floor, 0)), put(box(0.40, 0.120, 0.048, (0, 0, floor + 0.0238)), 0, 0, 0), put(bevel(box(0.215, 0.120, 0.008, (0, 0, 0.0745)), (lambda p, d: True, 0.002), segs=1)), detail=0.8)
        part("bar_words", "plastic_white", [put(rot(letters("OPS", 0.056), -90), 0, 0, 0.0790)], detail=0.9)
        part("bar_lens", "glass_lens_thick", rings((floor - 0.0003, -0.002), (0.050, -0.005), (0.070, -0.010), (0.083, -0.022), (0.088, -0.042)), sharp=50)
        spring = [(0, 0), *[(0.0035 * i + 0.001, 0.0058 if i % 2 else 0.0042) for i in range(9)], (0.050, 0.0030), (0.054, 0.0062), (0.058, 0.0062), (0.058, 0)]
        part("bar_screws", "chrome_rod", [put(turned(spring, 7, "z"), x, y, floor - 0.001) for y in (-0.106, 0.106) for x in (-0.2130, 0, 0.2130)], detail=0.5, sharp=75)
        for k in SIDES:
            for j in SIDES:
                block(0.1050 * k, 0.0920 * j, 90 * j, 4)
            block(0.2420 * k, 0, 0 if k > 0 else 180, 3)
    part("bar_mirrors", "chrome_mirror", bright, detail=0.8)
    for name, lamps in lit.items():
        part(name, "lamp_beacon", lamps, detail=1.5, sharp=70)

    if ground:  # two black arches, with their pads down on the roof
        feet = []
        for k in SIDES:
            x = 0.420 * k if clear else 0.480 * k
            low = ground(x0 + x, y0)
            top = z0 + 0.002 - low
            side = [(-0.178, 0), (-0.178, 0.018), (-0.112, 0.026), (-0.078, top), (0.078, top), (0.112, 0.026), (0.178, 0.018), (0.178, 0), (0.098, 0), (0.088, 0.010), (-0.088, 0.010), (-0.098, 0)]
            m = prism(side, "x", -0.040, 0.040)
            if top > 0.050:
                m = cut(m, prism([(-0.074, 0.022), (0.074, 0.022), (0.054, top - 0.012), (-0.054, top - 0.012)], "x", -0.1, 0.1))
            m = bevel(m, (lambda p, d: abs(d.x) < 0.5 and abs(p.y) > 0.10, 0.0035), segs=1)
            for v in m.vertices:  # the pads follow the roof
                share = 1 - min(1, max(0, v.co.z) / 0.030)
                v.co.z += low - 0.002 + share * (ground(x0 + x + v.co.x, y0 + v.co.y) - low)
                v.co.x, v.co.y = v.co.x + x0 + x, v.co.y + y0
            feet.append(m)
        part("bar_feet", "plastic_black", feet, detail=0.6)
