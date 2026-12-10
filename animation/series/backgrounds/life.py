"""Живое окружение (анимируется каждый кадр): плывущие облака, птицы в небе, бабочки над садом,
пылинки в солнечных лучах, пар от чайника, мерцание гирлянды. Всё мягкое и медленное, без резких движений."""
import math
import numpy as np
import skia
from canvas import paint, smooth_path, Draw, shade, mix
from home_common import cloud as _cloud, lamp_glow


def clouds(c, t, WW, P, n=5, speed=9.0, seed=3):
    """Облака дрейфуют по небу (рисуются в слое дальнего плана, до домов)."""
    if P.get("sun") is None and P["amb"] < 0.7:
        return
    rng = np.random.default_rng(seed)
    col_ = (255, 255, 255) if P["amb"] > 0.85 else mix(P["sky"][1][0], (255, 255, 255), 0.4)
    for i in range(n):
        x0, y, s, sp = rng.uniform(0, WW), rng.uniform(70, 300), rng.uniform(40, 80), rng.uniform(0.6, 1.4)
        x = (x0 + t * speed * sp) % (WW + 600) - 300
        _cloud(c, x, y, s, col_, 0.55)


def birds(c, t, WW, P, period=24.0):
    """Изредка по небу пролетает стайка из трёх птиц (машут крыльями)."""
    if P["amb"] < 0.75:
        return
    ph = (t % period) / period
    if ph > 0.55:
        return
    k = ph / 0.55
    x = -200 + (WW + 400) * k
    y = 230 + 40 * math.sin(k * 3.0)
    D = Draw(c)
    for j, (dx, dy) in enumerate(((0, 0), (-60, 22), (-110, -12))):
        fl = math.sin(t * 9 + j * 1.3)
        bx, by = x + dx, y + dy
        D.tapered([(bx - 16, by - 6 * fl), (bx, by + 3), (bx + 16, by - 6 * fl)], 2.2, 2.2, (70, 70, 90), mid=3.0, alpha=0.75)


def butterfly(c, x, y, s, t, color, phase=0.0):
    flap = abs(math.sin(t * 14 + phase))
    D = Draw(c)
    for side in (-1, 1):
        w = s * (0.35 + 0.65 * flap)
        D.ellipse(x + side * w * 0.55, y - s * 0.2, w * 0.6, s * 0.55, color, line=shade(color, 0.6), lw=1.2, rot=side * 0.4)
        D.ellipse(x + side * w * 0.45, y + s * 0.35, w * 0.42, s * 0.35, shade(color, 1.1), line=shade(color, 0.6), lw=1.0, rot=-side * 0.3)
    D.tapered([(x, y - s * 0.6), (x, y + s * 0.6)], 2.4, 1.6, (70, 50, 50))


def butterflies(c, t, P, area, n=2, seed=5):
    """Бабочки порхают над садом по плавным петлям."""
    if P["amb"] < 0.85 or P.get("sun") is None:
        return
    x0, x1, y0, y1 = area
    rng = np.random.default_rng(seed)
    cols = [(255, 214, 110), (250, 170, 200), (180, 210, 255)]
    for i in range(n):
        a, b, ph = rng.uniform(0.2, 0.4), rng.uniform(0.3, 0.6), rng.uniform(0, 6.28)
        cx = (x0 + x1) / 2 + (x1 - x0) * 0.45 * math.sin(t * a + ph)
        cy = (y0 + y1) / 2 + (y1 - y0) * 0.4 * math.sin(t * b * 1.7 + ph) + 8 * math.sin(t * 6 + i)
        butterfly(c, cx, cy, 15, t, cols[i % len(cols)], ph)


def motes(c, t, region, P, n=26, seed=7):
    """Пылинки, медленно плывущие в солнечном луче."""
    if P.get("beam", 0) <= 0:
        return
    x0, y0, x1, y1 = region
    rng = np.random.default_rng(seed)
    for i in range(n):
        bx, by, sp, ph = rng.uniform(x0, x1), rng.uniform(y0, y1), rng.uniform(4, 12), rng.uniform(0, 6.28)
        x = bx + 18 * math.sin(t * 0.3 + ph)
        y = y0 + ((by - y0 - t * sp) % (y1 - y0))
        a = 0.35 + 0.35 * math.sin(t * 1.3 + ph)
        c.drawCircle(x, y, 2.2 + (i % 3), paint((255, 246, 220), a * P["beam"], blur=1.2))


def steam(c, t, x, y, n=3):
    """Тонкие струйки пара от чайника."""
    for i in range(n):
        pts = []
        for k in range(8):
            yy = y - k * 16
            xx = x + (i - 1) * 10 + 10 * math.sin(t * 1.6 + k * 0.7 + i * 2.0) * (k / 7)
            pts.append((xx, yy))
        Draw(c).tapered(pts, 5, 1, (255, 255, 255), alpha=0.28 * (0.6 + 0.4 * math.sin(t * 0.9 + i)))


def twinkle(c, t, xs, y, P):
    """Мерцание огоньков гирлянды в детской."""
    if P.get("win", 0) < 0.3:
        return
    for i, x in enumerate(xs):
        yy = y + 30 * math.sin(i * 0.7) ** 2
        k = 0.5 + 0.5 * math.sin(t * 2.2 + i * 1.7)
        lamp_glow(c, x, yy, 30 + 14 * k, P, P["win"] * (0.4 + 0.5 * k))
