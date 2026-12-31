import math
from elka_screen import Screen, grid, mix, ease, smooth, dot, rotate, project

WORD = "С Новым годом "
GREET = [("Бригада", 0.40, 0.115), ("Спасибо вам за 2026 год", 1.70, 0.070),
         ("С Новым годом", 3.70, 0.092)]            # строка, старт, шаг буквы (с)
TIERS, TURNS, GOLD_TURNS = 7, 4.8, 3.4             # ярусов хвои, витков гирлянды и бус
BALLS_PER = 4                                      # шаров на ярус (узорчатые, 4 вида)
GIFTS = [(0.72, 0.47, 0.36, 0.28, 0.23, (206, 38, 48), (255, 214, 128)),
         (2.45, 0.53, 0.30, 0.27, 0.20, (40, 98, 200), (238, 244, 255)),
         (4.05, 0.45, 0.34, 0.25, 0.18, (222, 176, 66), (196, 36, 46)),
         (5.35, 0.53, 0.24, 0.22, 0.15, (132, 66, 188), (255, 224, 150))]
BULBS = [(255, 198, 88), (255, 88, 96), (124, 220, 255), (132, 255, 152),
         (255, 134, 222), (192, 152, 255), (255, 142, 62)]
BALLS = [(214, 32, 40), (255, 190, 60), (48, 110, 235),
         (36, 190, 120), (196, 64, 196), (170, 220, 255)]
LIGHT = (-0.38, 0.62, 0.68)

def level(y):                                      # радиус конуса на высоте y
    return 0.74 * (1.00 - y) / 1.68

def tier_bounds(k):
    return 1.00 - k * 0.24 + (0.06 if k else 0.0), 0.76 - k * 0.24

def tier_pt(k, th, u):
    """Точка яруса: зубчатый конус от макушки (u=0) к краю (u=1)."""
    ya, yr = tier_bounds(k)
    rim = level(yr) * 1.15 + 0.025
    bump = math.cos(14 * th + k * 1.7)
    shape = 1 + 0.105 * u ** 1.5 * bump + 0.035 * u * math.cos(28 * th + k * 0.9)
    r = u ** 0.88 * rim * shape                 # пушистее у края
    y = ya - (ya - yr) * u - 0.045 * u * u * bump   # лапы слегка свисают
    return r * math.cos(th), y, r * math.sin(th)

def fir_color(n, th, u, k):
    ndl = max(0.0, dot(n, LIGHT))                   # свет сверху-слева-спереди
    ndv = max(0.0, n[1] * 0.16 + n[2] * 0.99)
    grain = 0.5 + 0.5 * math.sin(th * 53 + u * 31 + k * 4.1)
    needle = 0.5 + 0.5 * math.sin(th * 127 + u * 71 + k * 1.3)   # мелкая хвоя
    s = 0.11 + 0.58 * ndl + 0.24 * (1 - ndv) ** 2 + 0.08 * (grain - 0.5) + 0.07 * (needle - 0.5)
    s -= 0.16 * (1 - smooth(0.05, 0.40, u))         # тень под ярусом выше
    r, g, b = min(s, 1) * 250, min(s, 1) * 165, min(s, 1) * 108  # хвоя -> изумруд
    bump = math.cos(14 * th + k * 1.7)
    flake = 0.5 + 0.5 * math.sin(th * 37 + u * 23 + k * 2.3)
    flake2 = 0.5 + 0.5 * math.sin(th * 83 - u * 47 + k * 1.9)
    frost = smooth(0.55, 0.92, n[1]) * (0.24 + 0.64 * flake + 0.12 * flake2) * 0.44
    frost += smooth(0.86, 1.0, u) * max(0.0, bump) * 0.36  # снежок на лапах
    frost += smooth(0.95, 1.0, needle) * 0.10              # крупинки на хвое
    return mix(r, 228, min(frost, 0.78)), mix(g, 242, min(frost, 0.78)), mix(b, 255, min(frost, 0.78))

def trunk(screen, grow):
    for l in range(17):                             # ствол с корой и корнями
        f = l / 16
        y = mix(-1.06, -0.58, f)
        rad = mix(0.086, 0.054, f) + 0.058 * max(0.0, 0.20 - f) ** 2 / 0.04
        for q in range(26):
            th = q / 26 * math.tau
            x, z = rad * math.cos(th), rad * math.sin(th)
            p = (x * grow, -1.05 + (y + 1.05) * grow, z * grow)
            screen.put(*project(p), bark(th, l, ridge=True), pid=7)

def garland(screen, t, grow):
    for k in range(TIERS):                          # спиральная гирлянда по ярусам
        for j in range(8):
            b = k * 8 + j
            u = 0.24 + 0.70 * (j + 0.5) / 8
            th = (b + 0.5) / (TIERS * 8) * TURNS * math.tau + 0.4
            x, y, z = tier_pt(k, th, u)
            r = math.hypot(x, z) + 0.058
            pos = (r * math.cos(th) * grow, y * grow, r * math.sin(th) * grow)
            tw = 0.55 + 0.45 * math.sin(t * 3.1 + b * 2.17)
            tw += 0.35 * math.sin(t * 1.7 + b * 1.3) ** 8   # редкие вспышки
            glow_ball(screen, pos, 0.062, BULBS[b % 7], tw)  # цвет + мерцание

def beads(screen, grow):
    for k in range(TIERS):                          # бусы: золото вперемешку с жемчугом
        for j in range(13):
            b = k * 13 + j
            u = 0.14 + 0.80 * (j + 0.5) / 13
            th = (b + 0.5) / (TIERS * 13) * GOLD_TURNS * math.tau + 1.85
            x, y, z = tier_pt(k, th, u)
            r = math.hypot(x, z) + 0.052
            pos = (r * math.cos(th) * grow, (y - 0.018) * grow, r * math.sin(th) * grow)
            small_ball(screen, pos, 0.03, pearl=(b % 7 == 3), pid=11)

def ornaments(screen, t, grow):
    for k in range(TIERS):                          # по четыре шара на ярус, с узорами
        for j in range(BALLS_PER):
            idx = k * BALLS_PER + j
            u = 0.58 + 0.12 * j + 0.03 * math.sin(idx * 2.1)
            th = k * 2.39996 + j * 1.5708 + 0.7
            x, y, z = tier_pt(k, th, u)
            r = math.hypot(x, z) + 0.055
            pos = (r * math.cos(th) * grow, (y - 0.045) * grow, r * math.sin(th) * grow)
            rad = 0.072 + 0.030 * (0.5 + 0.5 * math.sin(idx * 1.31 + 0.6))
            pat = idx % 4                           # глянец / полоски / лента / блёстки
            glass_ball(screen, pos, rad * grow, BALLS[idx % 6], spec=0.95, pat=pat)
            gold_cap(screen, pos, rad, grow)        # колпачок крепления

def star(screen, t, grow):
    pop = ease_out_back((t - 8.0) / 0.55)           # верхушка выпрыгивает с бликом
    if pop <= 0.01:
        return
    for layer, (scale, zoff) in enumerate(((1.0, 0.032), (0.60, 0.077))):
        for face in (-1, 1):
            for half in range(10):                  # 10 половин лучей звезды
                a0 = math.pi / 2 + half * math.pi / 5
                ra, rb = (0.27, 0.112) if half % 2 == 0 else (0.112, 0.27)
                for i in range(7):
                    for j in range(7):
                        ang = a0 + (j / 6) * math.pi / 5
                        rad = (i / 6) * mix(ra, rb, j / 6) * scale * pop
                        p = (rad * math.cos(ang) * grow, (1.19 + rad * math.sin(ang)) * grow,
                             face * zoff * pop)
                        edge = -0.11 if j in (0, 6) else 0.0    # тёмная фаска
                        if layer == 0:
                            shade = 0.78 - 0.32 * i / 6 + edge + 0.07 * (half % 2)
                        else:
                            shade = 0.98 - 0.22 * i / 6         # яркая середина
                        shade += 0.05 * math.sin(t * 5.2 + half * 1.7 + face)
                        screen.put(*project(p, yaw=t * 0.42), star_gold(shade), pid=10)

def gifts(screen, t, grow):
    for gi, (ang, r0, w, d, h, col, rib) in enumerate(GIFTS):  # подарки под ёлкой
        cx, cz = r0 * math.cos(ang), r0 * math.sin(ang)
        sc = 0.35 + 0.65 * min(1.0, max(0.0, grow * 1.9 - 0.55))
        y0, rw = -0.996, max(0.024, 0.165 * min(w, d))
        for ff in range(5):                         # перед, зад, бока и крышка
            for i in range(11):
                for j in range(8):
                    p, nrm, is_rib = box_pt(ff, i / 10, j / 7, w, d, h, rw, ang)
                    wp = (cx + p[0] * sc, y0 + p[1] * sc, cz + p[2] * sc)
                    lit = max(0.0, dot(nrm, LIGHT))
                    shade = 0.16 + 0.72 * lit + 0.16 * (j / 7 if ff < 4 else 0.6)
                    rgb = ribbon_tone(rib, lit + 0.30) if is_rib else paper_tone(col, shade)
                    screen.put(*project(wp, yaw=t * 0.42), rgb, pid=12)
        for lobe in (-1, 0, 1):                     # бант: два ушка и узелок
            bow_loop(screen, cx, cz, y0 + (h + 0.026) * sc, lobe, rib, sc, t * 0.42)

def snow_mound(screen, t, grow):
    for i in range(10):                             # сугроб у основания ёлки
        rr = 0.82 * (i / 9) ** 0.92
        dome = 1 - (rr / 0.82) ** 2
        for q in range(40):
            th = q / 40 * math.tau + i * 0.07
            x, z = rr * math.cos(th), rr * math.sin(th)
            y = -1.055 + 0.064 * dome + 0.012 * dome * math.sin(3 * th + 0.6)
            spark = max(0.0, math.sin(61 * th + 47 * rr)) ** 14
            p = (x * grow, -1.05 + (y + 1.05) * grow, z * grow)
            screen.put(*project(p, yaw=t * 0.42), snow_tone(th, rr, spark, dome), pid=13)

def render(screen, t):
    raw = (t - 5.8) / 2.35                          # ёлка растёт снизу вверх по ярусам
    grow, zbuf = ease(raw), {}
    for k in range(TIERS):
        gate = raw * 1.45 - (TIERS - 1 - k) * 0.075 # нижние ярусы раскрываются первыми
        if gate <= 0:
            continue
        ya, yr = tier_bounds(k)
        for a in range(29):
            u = 0.07 + 0.93 * a / 28
            for q in range(120):
                th = q / 120 * math.tau
                x, y, z = tier_pt(k, th, u)
                p = (x * grow, -1.05 + (y + 1.05) * grow, z * grow)
                sx, sy, depth = project(p, yaw=t * 0.42)
                if depth < zbuf.get((sx, sy), math.inf):
                    zbuf[(sx, sy)] = depth
                    ch = WORD[(sx + sy * 3) % len(WORD)]
                    col = fir_color(tier_normal(k, th, u), th, u, k)
                    screen.put(sx, sy, ch, col, pid=k)
    trunk(screen, grow)
    garland(screen, t, grow)
    beads(screen, grow)
    ornaments(screen, t, grow)
    gifts(screen, t, grow)
    snow_mound(screen, t, grow)
    star(screen, t, grow)
    for flake in snow(64, t):                       # снег идёт поверх всего
        screen.speck(flake.x, flake.y, flake.size, flake.alpha)
    screen.glow(radius=6, strength=0.62)

def dissolve(screen, t):
    for p in screen.particles():
        p.vy -= 44 * dt                             # частицы кружатся вверх, как снег
        p.x += p.vx * dt + math.sin(t * 1.4 + p.phase) * 26 * dt
        p.y += p.vy * dt
        p.fade(1.6)

def main():
    screen = Screen(title="С Новым годом")
    while screen.open:
        t = screen.time % 16.5
        if t < 6.4:
            greet(screen, t, GREET)                 # «Бригада…» проявляется по буквам и тает
        if 5.8 <= t < 12.9:
            render(screen, t)                       # из букв вырастает ёлка
        elif t >= 12.9:
            dissolve(screen, t)
        screen.flip(fps=60)

if __name__ == "__main__":
    main()
