#!/usr/bin/env python3
"""One image: rain starts the second the laundry goes out.

Pure-stdlib procedural PNG renderer (zlib + struct only). Deterministic:
same bytes on every run. Writes /output/entry.png when /output exists,
otherwise ./entry.png, always chmod 0644.
"""

import math
import os
import struct
import zlib

W = 1024
H = 1024
PIXELS = bytearray(W * H * 3)


def clamp(v):
    return 0 if v < 0 else 255 if v > 255 else int(v)


def blend(dst, src, alpha):
    return tuple(clamp(d + (s - d) * alpha) for d, s in zip(dst, src))


def put(x, y, color):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        PIXELS[i:i + 3] = bytes(color)


def get(x, y):
    i = (y * W + x) * 3
    return tuple(PIXELS[i:i + 3])


def fill_rect(x0, y0, x1, y1, color):
    x0, x1 = max(0, int(x0)), min(W - 1, int(x1))
    y0, y1 = max(0, int(y0)), min(H - 1, int(y1))
    row = bytes(color) * (x1 - x0 + 1)
    for y in range(y0, y1 + 1):
        i = (y * W + x0) * 3
        PIXELS[i:i + len(row)] = row


def ellipse(cx, cy, rx, ry, color, alpha=1.0):
    x0, x1 = int(cx - rx), int(cx + rx)
    y0, y1 = int(cy - ry), int(cy + ry)
    for y in range(max(0, y0), min(H - 1, y1) + 1):
        t = (y - cy) / ry
        if abs(t) > 1:
            continue
        half = rx * math.sqrt(1 - t * t)
        for x in range(max(0, int(cx - half)), min(W - 1, int(cx + half)) + 1):
            if alpha >= 1.0:
                put(x, y, color)
            else:
                put(x, y, blend(get(x, y), color, alpha))


def circle(cx, cy, r, color, alpha=1.0):
    ellipse(cx, cy, r, r, color, alpha)


def polygon(points, color, alpha=1.0):
    ys = [p[1] for p in points]
    y0, y1 = max(0, int(min(ys))), min(H - 1, int(max(ys)))
    n = len(points)
    for y in range(y0, y1 + 1):
        xs = []
        for i in range(n):
            x_a, y_a = points[i]
            x_b, y_b = points[(i + 1) % n]
            if (y_a <= y < y_b) or (y_b <= y < y_a):
                xs.append(x_a + (y - y_a) * (x_b - x_a) / (y_b - y_a))
        xs.sort()
        for i in range(0, len(xs) - 1, 2):
            for x in range(max(0, int(xs[i])), min(W - 1, int(xs[i + 1])) + 1):
                if alpha >= 1.0:
                    put(x, y, color)
                else:
                    put(x, y, blend(get(x, y), color, alpha))


def thick_line(x0, y0, x1, y1, width, color, alpha=1.0):
    dist = max(1.0, math.hypot(x1 - x0, y1 - y0))
    steps = int(dist * 2) + 1
    for s in range(steps + 1):
        t = s / steps
        circle(x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, width / 2, color, alpha)


def outline_ellipse(cx, cy, rx, ry, width, color):
    steps = 90
    prev = None
    for s in range(steps + 1):
        a = 2 * math.pi * s / steps
        p = (cx + rx * math.cos(a), cy + ry * math.sin(a))
        if prev:
            thick_line(prev[0], prev[1], p[0], p[1], width, color)
        prev = p


# Palette: loud, thumbnail-first colours.
SKY_L = (120, 205, 250)
SKY_R = (96, 116, 145)
SUN = (255, 214, 64)
CLOUD_D = (52, 62, 84)
CLOUD_M = (74, 88, 112)
CLOUD_L = (104, 120, 146)
RAIN = (38, 132, 255)
RAIN_L = (150, 205, 255)
GRASS = (74, 176, 84)
GRASS_D = (48, 138, 62)
WOOD = (122, 82, 48)
SKIN = (255, 199, 150)
HAIR = (46, 32, 24)
INK = (28, 28, 38)
WHITE = (255, 255, 255)


def paint_sky():
    for y in range(H):
        for x in range(W):
            t = x / W
            base = blend(SKY_L, SKY_R, t * t * 0.95)
            lift = 1.0 - y / H * 0.22
            put(x, y, tuple(clamp(c * lift + 18 * (1 - y / H)) for c in base))
    # Cheerful sun on the left: it was a perfect laundry morning, briefly.
    for s in range(12):
        a = 2 * math.pi * s / 12
        thick_line(150 + 92 * math.cos(a), 150 + 92 * math.sin(a),
                   150 + 128 * math.cos(a), 150 + 128 * math.sin(a), 13, SUN)
    circle(150, 150, 78, SUN)
    circle(150, 150, 62, (255, 232, 120))
    circle(128, 138, 9, INK)
    circle(174, 138, 9, INK)
    for s in range(21):
        a = math.pi * (0.15 + 0.7 * s / 20)
        put(int(150 + 34 * math.cos(a)), int(150 + 30 * math.sin(a)), INK)
        circle(150 + 34 * math.cos(a), 150 + 30 * math.sin(a), 4, INK)
    # Small innocent white clouds far from the laundry.
    for cx, cy, s in ((330, 120, 1.0), (120, 330, 0.8)):
        ellipse(cx, cy, 78 * s, 34 * s, WHITE, 0.92)
        ellipse(cx - 44 * s, cy + 10 * s, 52 * s, 27 * s, WHITE, 0.92)
        ellipse(cx + 48 * s, cy + 10 * s, 56 * s, 28 * s, WHITE, 0.92)


def paint_ground():
    fill_rect(0, 838, W - 1, H - 1, GRASS)
    ellipse(512, 852, 620, 46, GRASS_D, 0.55)
    for x in range(24, W, 46):
        thick_line(x, 1010, x + 12, 962, 6, GRASS_D, 0.8)
        thick_line(x + 18, 1014, x + 6, 972, 5, GRASS_D, 0.7)
    # First puddle, already forming under the line.
    ellipse(640, 962, 190, 34, (86, 160, 225))
    ellipse(640, 956, 158, 24, (130, 195, 245))


def paint_big_cloud():
    # One enormous dark cloud parked exactly over the laundry.
    blobs = [
        (560, 196, 190, 96), (700, 150, 210, 118), (845, 190, 175, 100),
        (455, 228, 130, 72), (935, 238, 115, 70), (650, 238, 230, 82),
        (790, 248, 190, 76),
    ]
    for cx, cy, rx, ry in blobs:
        ellipse(cx, cy + 14, rx, ry, CLOUD_D)
    for cx, cy, rx, ry in blobs:
        ellipse(cx, cy, rx, ry, CLOUD_M)
    for cx, cy, rx, ry in blobs[:4]:
        ellipse(cx - rx * 0.22, cy - ry * 0.34, rx * 0.52, ry * 0.42, CLOUD_L, 0.75)
    # Angry little eyes in the cloud: it waited for this moment.
    ellipse(655, 205, 30, 22, WHITE)
    ellipse(745, 205, 30, 22, WHITE)
    circle(662, 214, 11, INK)
    circle(738, 214, 11, INK)
    thick_line(622, 168, 682, 190, 13, CLOUD_D)
    thick_line(778, 168, 718, 190, 13, CLOUD_D)
    for s in range(25):
        a = math.pi * (1.12 + 0.76 * s / 24)
        circle(700 + 44 * math.cos(a), 292 + 26 * math.sin(a), 6, CLOUD_D)


def teardrop(cx, cy, size):
    polygon([(cx, cy - size * 1.55),
             (cx - size * 0.72, cy + size * 0.25),
             (cx + size * 0.72, cy + size * 0.25)], RAIN)
    circle(cx, cy + size * 0.28, size * 0.74, RAIN)
    ellipse(cx - size * 0.26, cy + size * 0.30, size * 0.20, size * 0.34, RAIN_L)
    circle(cx - size * 0.26, cy - size * 0.05, size * 0.13, WHITE)


def splash(cx, cy, size):
    # Crown splash where a drop has just landed.
    for dx, dy in ((-1.0, -0.55), (-0.55, -1.0), (0.0, -1.2),
                   (0.55, -1.0), (1.0, -0.55)):
        thick_line(cx, cy, cx + dx * size, cy + dy * size, 8, RAIN)
        circle(cx + dx * size, cy + dy * size, 9, RAIN_L)
    ellipse(cx, cy + 4, size * 0.85, size * 0.26, RAIN_L, 0.85)


def paint_rain():
    # Fat first drops, only over the laundry side. None on the sunny left.
    drops = [
        (470, 360, 30), (585, 330, 36), (700, 372, 32), (815, 338, 38),
        (920, 386, 30), (525, 470, 26), (660, 492, 30), (790, 468, 27),
        (890, 505, 25), (430, 520, 22), (735, 585, 24), (610, 600, 21),
    ]
    for cx, cy, size in drops:
        thick_line(cx + 26, cy - size * 2.5, cx + 8, cy - size * 1.5, 7, RAIN_L, 0.75)
        teardrop(cx, cy, size)
    # The very first hits: dark wet spots blooming on the fresh shirts,
    # crown splashes on cloth and in the newborn puddle.
    ellipse(318, 452, 42, 34, (160, 34, 44), 0.85)
    ellipse(562, 470, 38, 30, (0, 118, 128), 0.85)
    ellipse(760, 500, 34, 44, (40, 58, 150), 0.85)
    splash(318, 438, 40)
    splash(562, 456, 36)
    splash(640, 952, 34)
    splash(760, 958, 26)
    outline_ellipse(640, 958, 86, 17, 6, RAIN_L)
    outline_ellipse(640, 958, 132, 24, 5, RAIN_L)


def shirt(cx, top, w, h, color, stripe):
    pts = [
        (cx - w * 0.30, top), (cx - w * 0.52, top + h * 0.10),
        (cx - w * 0.62, top + h * 0.34), (cx - w * 0.38, top + h * 0.42),
        (cx - w * 0.38, top + h), (cx + w * 0.38, top + h),
        (cx + w * 0.38, top + h * 0.42), (cx + w * 0.62, top + h * 0.34),
        (cx + w * 0.52, top + h * 0.10), (cx + w * 0.30, top),
        (cx + w * 0.14, top + h * 0.10), (cx - w * 0.14, top + h * 0.10),
    ]
    polygon(pts, color)
    fill_rect(cx - w * 0.38, top + h * 0.62, cx + w * 0.38, top + h * 0.74, stripe)
    ellipse(cx, top + h * 0.38, w * 0.15, h * 0.13, stripe)


def pants(cx, top, w, h, color):
    polygon([(cx - w / 2, top), (cx + w / 2, top), (cx + w * 0.42, top + h),
             (cx + w * 0.10, top + h), (cx, top + h * 0.42),
             (cx - w * 0.10, top + h), (cx - w * 0.42, top + h)], color)
    fill_rect(cx - w / 2, top, cx + w / 2, top + 22, blend(color, INK, 0.25))


def sock(cx, top, color):
    polygon([(cx - 26, top), (cx + 26, top), (cx + 26, top + 78),
             (cx + 58, top + 104), (cx + 54, top + 138), (cx + 6, top + 138),
             (cx - 26, top + 108)], color)
    fill_rect(cx - 26, top, cx + 26, top + 18, WHITE)


def paint_laundry():
    # Poles and a sagging line.
    fill_rect(96, 330, 122, 858, WOOD)
    fill_rect(902, 306, 928, 858, WOOD)
    thick_line(70, 348, 148, 348, 16, WOOD)
    thick_line(876, 324, 954, 324, 16, WOOD)
    prev = None
    for s in range(61):
        t = s / 60
        x = 109 + (915 - 109) * t
        y = 340 + (316 - 340) * t + 46 * math.sin(math.pi * t)
        if prev:
            thick_line(prev[0], prev[1], x, y, 7, INK)
        prev = (x, y)
    # Fresh laundry, bright enough to read at thumbnail size.
    shirt(300, 372, 215, 235, (245, 64, 64), (255, 214, 64))
    shirt(540, 388, 205, 225, (0, 184, 184), WHITE)
    pants(745, 376, 175, 250, (66, 92, 220))
    sock(872, 340, (255, 150, 30))
    sock(205, 356, (170, 90, 240))
    # Clothespins.
    for x, y in ((238, 356), (362, 356), (480, 374), (600, 374),
                 (672, 362), (818, 362), (872, 330), (205, 346)):
        fill_rect(x - 9, y - 24, x + 9, y + 16, (255, 196, 66))
        fill_rect(x - 9, y - 24, x + 9, y - 12, (214, 130, 30))


def paint_owner():
    cx = 455
    # Legs and shoes.
    thick_line(cx - 34, 800, cx - 52, 936, 42, (52, 62, 110))
    thick_line(cx + 34, 800, cx + 58, 936, 42, (52, 62, 110))
    ellipse(cx - 62, 950, 46, 18, INK)
    ellipse(cx + 70, 950, 46, 18, INK)
    # Torso leaning back, staring up.
    polygon([(cx - 78, 668), (cx + 78, 668), (cx + 62, 828), (cx - 62, 828)],
            (150, 70, 200))
    ellipse(cx, 742, 34, 30, (255, 214, 64))
    # Arms thrown up, hands clutching the head.
    thick_line(cx - 66, 690, cx - 138, 590, 40, (150, 70, 200))
    thick_line(cx + 66, 690, cx + 138, 590, 40, (150, 70, 200))
    thick_line(cx - 138, 590, cx - 72, 528, 34, SKIN)
    thick_line(cx + 138, 590, cx + 72, 528, 34, SKIN)
    # Head tilted up in disbelief.
    circle(cx, 578, 86, SKIN)
    ellipse(cx, 512, 88, 46, HAIR)
    circle(cx - 84, 588, 20, SKIN)
    circle(cx + 84, 588, 20, SKIN)
    circle(cx - 72, 528, 24, SKIN)
    circle(cx + 72, 528, 24, SKIN)
    # Huge wide eyes aimed at the cloud.
    ellipse(cx - 34, 570, 24, 30, WHITE)
    ellipse(cx + 34, 570, 24, 30, WHITE)
    circle(cx - 28, 556, 11, INK)
    circle(cx + 40, 556, 11, INK)
    circle(cx - 24, 552, 4, WHITE)
    circle(cx + 44, 552, 4, WHITE)
    thick_line(cx - 58, 524, cx - 14, 512, 10, HAIR)
    thick_line(cx + 58, 524, cx + 14, 512, 10, HAIR)
    # Perfect O of despair.
    ellipse(cx, 634, 24, 32, (120, 40, 48))
    ellipse(cx, 646, 15, 16, (210, 90, 100))
    ellipse(cx - 62, 618, 20, 13, (255, 150, 140), 0.8)
    ellipse(cx + 62, 618, 20, 13, (255, 150, 140), 0.8)


def paint_basket():
    # The just-emptied laundry basket: proof this happened seconds ago.
    polygon([(700, 850), (920, 850), (884, 978), (736, 978)], (240, 170, 80))
    polygon([(700, 850), (920, 850), (908, 892), (712, 892)], (200, 128, 52))
    ellipse(810, 852, 112, 24, (120, 76, 36))
    ellipse(810, 850, 94, 17, (84, 52, 26))
    for x in range(742, 900, 34):
        thick_line(x, 896, x - 10, 972, 7, (196, 124, 50))
    thick_line(724, 934, 896, 934, 7, (196, 124, 50))


def paint_hero_moment():
    # One giant drop, a heartbeat from the red shirt: the exact second.
    for dx in (-58, 0, 58):
        thick_line(300 + dx, 238, 300 + dx - 14, 300, 9, RAIN_L, 0.8)
    teardrop(300, 318, 52)
    # The clothespin the owner just dropped in shock, mid-fall by his shoe.
    polygon([(566, 884), (592, 884), (586, 940), (572, 940)], (255, 196, 66))
    fill_rect(566, 884, 592, 902, (214, 130, 30))
    thick_line(552, 848, 566, 876, 6, RAIN_L, 0.8)
    thick_line(606, 848, 594, 876, 6, RAIN_L, 0.8)
    # Dry sunny flowers on the left, none under the cloud.
    for fx, fy, petal in ((90, 918, (255, 120, 180)), (180, 962, (255, 214, 64)),
                          (262, 922, (255, 255, 255))):
        thick_line(fx, fy + 34, fx, fy, 7, GRASS_D)
        for s in range(6):
            a = 2 * math.pi * s / 6
            circle(fx + 17 * math.cos(a), fy + 17 * math.sin(a), 13, petal)
        circle(fx, fy, 11, (255, 160, 40))


def render():
    paint_sky()
    paint_ground()
    paint_big_cloud()
    paint_laundry()
    paint_owner()
    paint_basket()
    paint_rain()
    paint_hero_moment()


def write_png(path):
    raw = bytearray()
    stride = W * 3
    for y in range(H):
        raw.append(0)
        raw.extend(PIXELS[y * stride:(y + 1) * stride])

    def chunk(kind, data):
        body = kind + data
        return (struct.pack(">I", len(data)) + body
                + struct.pack(">I", zlib.crc32(body) & 0xFFFFFFFF))

    png = (b"\x89PNG\r\n\x1a\n"
           + chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
           + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
           + chunk(b"IEND", b""))
    with open(path, "wb") as fh:
        fh.write(png)
    os.chmod(path, 0o644)


def main():
    render()
    out = "/output/entry.png" if os.path.isdir("/output") else "entry.png"
    write_png(out)
    print(out)


if __name__ == "__main__":
    main()
