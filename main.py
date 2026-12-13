#!/usr/bin/env python3
"""The Cat Is Innocent: a serene cat beside a toppled houseplant.

Flat bold shapes drawn with a tiny stdlib rasterizer. The single visual
clue is the trail of soil pawprints leading from the spilled pot
straight to the prim, eyes-closed cat.
"""
import math
import os
import struct
import zlib

W = H = 1024
px = bytearray(W * H * 3)


def set_px(x, y, color):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        px[i:i + 3] = bytes(color)


def rect(x0, y0, x1, y1, color):
    for y in range(max(0, y0), min(H, y1)):
        base = y * W * 3
        row = bytes(color) * (min(W, x1) - max(0, x0))
        start = base + max(0, x0) * 3
        px[start:start + len(row)] = row


def ellipse(cx, cy, rx, ry, color, angle=0.0):
    ca, sa = math.cos(angle), math.sin(angle)
    ext = int(math.hypot(rx, ry)) + 2
    for y in range(int(cy - ext), int(cy + ext) + 1):
        for x in range(int(cx - ext), int(cx + ext) + 1):
            dx, dy = x - cx, y - cy
            u = dx * ca + dy * sa
            v = -dx * sa + dy * ca
            if (u / rx) ** 2 + (v / ry) ** 2 <= 1.0:
                set_px(x, y, color)


def polygon(points, color):
    ys = [p[1] for p in points]
    for y in range(max(0, int(min(ys))), min(H, int(max(ys)) + 1)):
        nodes = []
        n = len(points)
        for i in range(n):
            x1, y1 = points[i]
            x2, y2 = points[(i + 1) % n]
            if (y1 <= y < y2) or (y2 <= y < y1):
                nodes.append(x1 + (y - y1) * (x2 - x1) / (y2 - y1))
        nodes.sort()
        for i in range(0, len(nodes) - 1, 2):
            for x in range(int(nodes[i]), int(nodes[i + 1]) + 1):
                set_px(x, y, color)


def thick_line(x1, y1, x2, y2, width, color):
    steps = max(2, int(math.hypot(x2 - x1, y2 - y1)))
    r = width / 2
    for i in range(steps + 1):
        t = i / steps
        ellipse(x1 + (x2 - x1) * t, y1 + (y2 - y1) * t, r, r, color)


def arc(cx, cy, rx, ry, a0, a1, width, color):
    steps = 360
    for i in range(steps + 1):
        a = a0 + (a1 - a0) * i / steps
        ellipse(cx + rx * math.cos(a), cy + ry * math.sin(a),
                width / 2, width / 2, color)


def pawprint(cx, cy, scale, angle, color):
    ca, sa = math.cos(angle), math.sin(angle)

    def place(dx, dy, rx, ry):
        ellipse(cx + dx * ca - dy * sa, cy + dx * sa + dy * ca,
                rx, ry, color, angle)

    place(0, 10 * scale, 26 * scale, 20 * scale)
    for dx, dy in ((-30, -14), (-10, -26), (12, -26), (32, -12)):
        place(dx * scale, dy * scale, 11 * scale, 15 * scale)


# Palette: deep teal wall, warm floor, orange cat, terracotta pot.
TEAL = (24, 92, 96)
TEAL_D = (17, 72, 76)
FLOOR = (238, 205, 150)
FLOOR_D = (222, 182, 122)
ORANGE = (245, 146, 52)
ORANGE_D = (214, 110, 34)
CREAM = (255, 243, 219)
PINK = (244, 141, 141)
TERRA = (196, 90, 58)
TERRA_D = (164, 68, 42)
SOIL = (84, 52, 34)
SOIL_D = (62, 38, 24)
GREEN = (62, 160, 92)
GREEN_D = (42, 124, 70)
INK = (43, 36, 32)


def leaf(cx, cy, length, width, angle, color):
    ellipse(cx, cy, length, width, color, angle)
    ca, sa = math.cos(angle), math.sin(angle)
    thick_line(cx - length * 0.8 * ca, cy - length * 0.8 * sa,
               cx + length * 0.85 * ca, cy + length * 0.85 * sa,
               7, GREEN_D if color == GREEN else GREEN)


def draw():
    # Wall and floor.
    rect(0, 0, W, 700, TEAL)
    rect(0, 700, W, H, FLOOR)
    rect(0, 688, W, 706, TEAL_D)
    for x in range(-200, W, 256):
        polygon([(x, H), (x + 130, 706), (x + 190, 706), (x + 90, H)],
                FLOOR_D)
    # Soft rug under the whole scene.
    ellipse(512, 880, 470, 118, (250, 226, 178))
    ellipse(512, 880, 470, 118, (250, 226, 178))
    arc(512, 880, 440, 102, 0.15, math.pi - 0.15, 8, (226, 170, 110))

    # The empty shelf the plant fell from, soil ring where the pot sat.
    rect(70, 356, 470, 386, (146, 96, 58))
    rect(70, 356, 470, 366, (176, 122, 76))
    polygon([(112, 386), (150, 386), (112, 448)], (110, 70, 42))
    polygon([(392, 386), (430, 386), (430, 448)], (110, 70, 42))
    ellipse(252, 352, 96, 17, SOIL)
    ellipse(252, 350, 70, 11, TEAL)
    pawprint(402, 330, 0.72, 0.4, SOIL)
    pawprint(112, 332, 0.72, -0.3, SOIL)

    # Toppled pot on its side, mouth facing the cat.
    polygon([(118, 612), (330, 668), (318, 806), (128, 762)], TERRA)
    polygon([(118, 612), (190, 632), (182, 778), (128, 762)], TERRA_D)
    ellipse(326, 738, 34, 76, TERRA_D)
    ellipse(330, 738, 22, 58, SOIL_D)
    thick_line(150, 640, 300, 692, 10, TERRA_D)
    thick_line(146, 724, 306, 772, 10, TERRA_D)
    # Crack on the pot.
    thick_line(210, 660, 238, 706, 7, INK)
    thick_line(238, 706, 216, 748, 7, INK)

    # Spilled soil mound pouring out of the pot mouth.
    ellipse(430, 800, 150, 62, SOIL)
    ellipse(368, 782, 96, 48, SOIL)
    ellipse(492, 822, 96, 40, SOIL_D)
    for cx, cy, r in ((356, 742, 18), (452, 758, 14), (520, 786, 16),
                      (398, 838, 15), (548, 842, 12), (316, 812, 13)):
        ellipse(cx, cy, r, r * 0.7, SOIL_D)

    # The plant sprawled across the floor, stems from the pot mouth.
    for ex, ey in ((470, 640), (540, 690), (500, 590), (590, 760),
                   (430, 700)):
        thick_line(332, 730, ex, ey, 13, GREEN_D)
    leaf(500, 622, 92, 34, -0.5, GREEN)
    leaf(566, 684, 88, 32, -0.15, GREEN)
    leaf(524, 574, 80, 30, -0.95, GREEN)
    leaf(612, 764, 84, 30, 0.25, GREEN)
    leaf(452, 688, 76, 28, -0.85, GREEN_D)
    leaf(392, 620, 70, 26, -1.25, GREEN)
    leaf(648, 700, 66, 24, -0.35, GREEN_D)

    # Pawprint trail: soil prints marching straight to the cat.
    pawprint(498, 918, 1.0, 0.5, SOIL)
    pawprint(588, 956, 1.0, 0.55, SOIL)
    pawprint(682, 946, 1.0, 0.45, SOIL)

    # --- The innocent cat, sitting primly at right. ---
    cx = 812
    # Tail curled neatly around the front.
    arc(cx - 6, 856, 168, 62, math.pi * 0.95, math.pi * 1.98, 46, ORANGE)
    arc(cx - 6, 856, 168, 62, math.pi * 1.55, math.pi * 1.72, 48, ORANGE_D)
    # Body and chest.
    ellipse(cx, 700, 148, 196, ORANGE)
    ellipse(cx, 742, 88, 140, CREAM)
    # Haunches.
    ellipse(cx - 128, 828, 62, 78, ORANGE)
    ellipse(cx + 128, 828, 62, 78, ORANGE)
    # Front legs held perfectly together.
    ellipse(cx - 42, 792, 34, 112, ORANGE)
    ellipse(cx + 42, 792, 34, 112, ORANGE)
    ellipse(cx - 42, 902, 44, 26, CREAM)
    ellipse(cx + 42, 902, 44, 26, CREAM)
    # One front paw is caked in soil. The other is spotless.
    ellipse(cx - 42, 904, 40, 23, SOIL)
    for dx in (-24, 0, 24):
        ellipse(cx - 42 + dx, 882, 11, 13, SOIL)
    thick_line(cx - 42, 700, cx - 42, 868, 6, ORANGE_D)
    thick_line(cx + 42, 700, cx + 42, 868, 6, ORANGE_D)
    # Body stripes.
    for yy in (612, 656, 700):
        arc(cx - 118, yy, 34, 20, -0.4, 1.5, 13, ORANGE_D)
        arc(cx + 118, yy, 34, 20, math.pi - 1.5, math.pi + 0.4, 13, ORANGE_D)

    # Head with ears.
    polygon([(cx - 118, 420), (cx - 138, 272), (cx - 28, 348)], ORANGE)
    polygon([(cx + 118, 420), (cx + 138, 272), (cx + 28, 348)], ORANGE)
    polygon([(cx - 104, 396), (cx - 116, 306), (cx - 52, 352)], PINK)
    polygon([(cx + 104, 396), (cx + 116, 306), (cx + 52, 352)], PINK)
    ellipse(cx, 452, 142, 122, ORANGE)
    ellipse(cx, 506, 82, 58, CREAM)
    # Forehead stripes.
    for dx in (-46, 0, 46):
        thick_line(cx + dx, 344, cx + dx, 388, 13, ORANGE_D)
    # Serene closed eyes: calm downward arcs.
    arc(cx - 58, 438, 34, 22, 0.25, math.pi - 0.25, 11, INK)
    arc(cx + 58, 438, 34, 22, 0.25, math.pi - 0.25, 11, INK)
    # Nose and tiny smug mouth.
    polygon([(cx - 17, 492), (cx + 17, 492), (cx, 514)], PINK)
    arc(cx - 18, 514, 19, 14, 0.1, math.pi - 0.4, 8, INK)
    arc(cx + 18, 514, 19, 14, 0.4, math.pi - 0.1, 8, INK)
    # Whiskers.
    for dy, tilt in ((-8, -14), (12, 2), (32, 18)):
        thick_line(cx - 78, 496 + dy, cx - 196, 496 + dy + tilt, 7, CREAM)
        thick_line(cx + 78, 496 + dy, cx + 196, 496 + dy + tilt, 7, CREAM)
    # A single soil smudge on the cheek, like a fingerprint.
    ellipse(cx + 92, 522, 20, 13, SOIL, 0.5)
    ellipse(cx + 112, 504, 9, 11, SOIL)
    ellipse(cx + 74, 502, 8, 10, SOIL)
    # One green leaf resting innocently on top of the head.
    leaf(cx + 30, 322, 56, 20, -0.45, GREEN)


def write_png(path):
    raw = bytearray()
    stride = W * 3
    for y in range(H):
        raw.append(0)
        raw.extend(px[y * stride:(y + 1) * stride])

    def chunk(tag, data):
        body = tag + data
        return (struct.pack(">I", len(data)) + body
                + struct.pack(">I", zlib.crc32(body) & 0xFFFFFFFF))

    png = (b"\x89PNG\r\n\x1a\n"
           + chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
           + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
           + chunk(b"IEND", b""))
    with open(path, "wb") as fh:
        fh.write(png)


def main():
    draw()
    try:
        os.makedirs("/output", exist_ok=True)
        write_png("/output/entry.png")
    except OSError:
        write_png(os.path.join(os.getcwd(), "entry.png"))


if __name__ == "__main__":
    main()
