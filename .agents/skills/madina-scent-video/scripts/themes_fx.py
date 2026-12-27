"""Five distinct animated background worlds & signature motion FX — so V7..V11 never look like clones."""
import math
import random

W, H = 720, 1280


def draw_theme_backdrop(d, theme, t):
    """Draw a distinctive animated background world per video (all coords in logical 720x1280)."""
    if theme == "v7":
        # Boutique Storefront Guide: subtle warm architectural grid + drifting golden diamond dust
        for gx in range(72, W, 96):
            d.line([(gx, 110), (gx, 928)], fill=(238, 232, 216), width=1)
        for gy in range(180, 928, 96):
            d.line([(40, gy), (W - 40, gy)], fill=(238, 232, 216), width=1)
        # Moving corner chevron accents
        off = (t * 28.0) % 64
        for i in range(6):
            yy = 210 + i * 118 + off * 0.4
            d.polygon([(38, yy), (52, yy + 10), (38, yy + 20)], fill=(244, 218, 120))
            d.polygon([(W - 38, yy), (W - 52, yy + 10), (W - 38, yy + 20)], fill=(244, 218, 120))
        return

    if theme == "v8":
        # Blue Talisman: Crystal sapphire prism facets + diagonal shimmering light rays + floating diamond shards
        ray_x = ((t * 58.0) % 900) - 180
        d.polygon([(ray_x, 0), (ray_x + 120, 0), (ray_x - 120, 928), (ray_x - 240, 928)],
                  fill=(226, 238, 254))
        d.polygon([(ray_x + 210, 0), (ray_x + 275, 0), (ray_x + 35, 928), (ray_x - 30, 928)],
                  fill=(232, 242, 255))
        # Floating geometric crystal diamonds rising gently
        rng = random.Random(808)
        for i in range(10):
            bx = rng.uniform(44, W - 44)
            spd = rng.uniform(18, 42)
            by = 910 - ((t * spd + i * 87) % 780)
            r = rng.uniform(7, 15) + math.sin(t * 3 + i) * 2
            col = (146, 206, 248) if i % 2 == 0 else (246, 216, 118)
            d.polygon([(bx, by - r), (bx + r * 0.72, by), (bx, by + r), (bx - r * 0.72, by)], outline=col, width=2)
        return

    if theme == "v9":
        # VS Scandalous: Parisian Glam — soft diagonal blush silk ribbons + floating hearts & falling rose petals!
        for k in range(3):
            y_sh = math.sin(t * 0.9 + k * 2.0) * 18
            y0 = 190 + k * 230 + y_sh
            d.polygon([(0, y0), (W, y0 - 75), (W, y0 - 30), (0, y0 + 45)],
                      fill=(248, 224, 235) if k % 2 == 0 else (252, 234, 242))
        rng = random.Random(909)
        for i in range(14):
            px = (rng.uniform(35, W - 35) + math.sin(t * 1.4 + i * 1.7) * 28) % W
            py = (rng.uniform(110, 900) + t * rng.uniform(22, 48)) % 820 + 110
            ang = t * 1.8 + i
            rx, ry = 8 + 3 * math.sin(ang), 5 + 2 * math.cos(ang)
            col = (238, 128, 174) if i % 3 else (246, 188, 212)
            d.ellipse([px - rx, py - ry, px + rx, py + ry], fill=col)
        # Subtle twinkling mini-hearts near sides
        for i, (hx, hy_b) in enumerate(((62, 340), (W - 62, 520), (88, 720), (W - 88, 300))):
            hy = hy_b + math.sin(t * 2.5 + i) * 12
            r = 6 + math.sin(t * 4.5 + i) * 1.5
            d.ellipse([hx - r, hy - r, hx + 1, hy + r], fill=(232, 106, 156))
            d.ellipse([hx - 1, hy - r, hx + r, hy + r], fill=(232, 106, 156))
            d.polygon([(hx - r, hy + 1), (hx + r, hy + 1), (hx, hy + r * 2.0)], fill=(232, 106, 156))
        return

    if theme == "v10":
        # Aigner Blue Emotion: Fresh Summer Breeze — animated flowing horizontal wind curves & water ripples!
        for k in range(5):
            yb = 210 + k * 145
            pts = []
            for j in range(25):
                u = j / 24.0
                px = u * W
                py = yb + math.sin(u * 6.5 - t * (2.6 + k * 0.25) + k) * 18.0
                pts.append((px, py))
            d.line(pts, fill=(214, 234, 246) if k % 2 == 0 else (202, 228, 244), width=4, joint="curve")
        # Crisp moving breeze dashes
        for i in range(6):
            bx = ((t * (120 + i * 24) + i * 150) % (W + 180)) - 90
            by = 190 + (i * 130) % 690
            d.line([(bx, by), (bx + 54, by)], fill=(122, 198, 232), width=3)
            d.arc([bx + 44, by - 14, bx + 64, by + 2], 270, 90, fill=(122, 198, 232), width=3)
        return

    if theme == "v11":
        # Afnan 9PM Rebel: Bold Night Spotlight — dynamic sweeping diagonal spotlight beams + rising golden embers!
        ang_l = math.sin(t * 1.1) * 70
        ang_r = math.cos(t * 0.95) * 70
        d.polygon([(110, 0), (220, 0), (340 + ang_l, 928), (160 + ang_l, 928)], fill=(244, 226, 228))
        d.polygon([(W - 220, 0), (W - 110, 0), (W - 160 + ang_r, 928), (W - 340 + ang_r, 928)], fill=(246, 232, 224))
        # Diagonal kinetic side hazard/rebel bars
        for i in range(5):
            yy = 210 + i * 140 + ((t * 40) % 140)
            if yy < 910:
                d.line([(0, yy), (34, yy - 22)], fill=(224, 108, 122), width=6)
                d.line([(W, yy), (W - 34, yy - 22)], fill=(238, 162, 68), width=6)
        # Rising ember sparks
        rng = random.Random(1111)
        for i in range(18):
            ex = rng.uniform(45, W - 45) + math.sin(t * 3.0 + i) * 14
            ey = 920 - ((t * rng.uniform(45, 95) + i * 77) % 810)
            er = rng.uniform(2.5, 5.5)
            d.ellipse([ex - er, ey - er, ex + er, ey + er], fill=(224, 72, 68) if i % 2 else (246, 192, 48))
