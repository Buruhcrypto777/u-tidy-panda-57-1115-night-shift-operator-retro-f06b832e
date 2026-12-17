#!/usr/bin/env python3
"""Night Shift Operator: Retro-Futuristic Mission Patch.

Pure-stdlib renderer. Draws a high-contrast embroidered-style mission
patch (crescent moon, robot operator, orbit swoosh, banner lettering)
at 3x supersampling, box-downsamples to 1024x1024, and encodes the
PNG by hand (zlib + struct only). Output: $OUTPUT_DIR/entry.png
"""

import math
import os
import struct
import zlib
from operator import add

SS = 3                 # supersampling factor
SIZE = 1024            # final edge length
W = H = SIZE * SS      # working canvas

# Retro palette: deep navy, warm cream, burnt orange, teal, mustard.
NAVY_DEEP = (7, 20, 46)
NAVY = (16, 41, 79)
NAVY_LIGHT = (22, 55, 99)
CREAM = (246, 231, 196)
ORANGE = (232, 116, 43)
ORANGE_DARK = (186, 82, 28)
TEAL = (31, 151, 151)
TEAL_DARK = (14, 77, 92)
MUSTARD = (240, 178, 62)
INK = (10, 26, 52)


def s(v):
    """Scale a final-image coordinate into supersampled space."""
    return v * SS


class Canvas:
    def __init__(self):
        self.px = bytearray(W * H * 3)

    def hspan(self, y, x0, x1, color):
        if y < 0 or y >= H:
            return
        x0 = max(0, int(round(x0)))
        x1 = min(W - 1, int(round(x1)))
        if x1 < x0:
            return
        i = (y * W + x0) * 3
        n = x1 - x0 + 1
        self.px[i:i + n * 3] = bytes(color) * n

    def rect(self, x0, y0, x1, y1, color):
        for y in range(int(round(s(y0))), int(round(s(y1))) + 1):
            self.hspan(y, s(x0), s(x1), color)

    def circle(self, cx, cy, r, color):
        cx, cy, r = s(cx), s(cy), s(r)
        for y in range(int(cy - r), int(cy + r) + 1):
            dy = y - cy
            dx = math.sqrt(max(0.0, r * r - dy * dy))
            self.hspan(y, cx - dx, cx + dx, color)

    def ring(self, cx, cy, r_out, r_in, color):
        cx, cy, ro, ri = s(cx), s(cy), s(r_out), s(r_in)
        for y in range(int(cy - ro), int(cy + ro) + 1):
            dy = y - cy
            dxo = math.sqrt(max(0.0, ro * ro - dy * dy))
            if abs(dy) < ri:
                dxi = math.sqrt(ri * ri - dy * dy)
                self.hspan(y, cx - dxo, cx - dxi, color)
                self.hspan(y, cx + dxi, cx + dxo, color)
            else:
                self.hspan(y, cx - dxo, cx + dxo, color)

    def rounded_rect(self, x0, y0, x1, y1, rad, color):
        x0, y0, x1, y1, rad = s(x0), s(y0), s(x1), s(y1), s(rad)
        for y in range(int(y0), int(y1) + 1):
            inset = 0.0
            if y < y0 + rad:
                dy = (y0 + rad) - y
                inset = rad - math.sqrt(max(0.0, rad * rad - dy * dy))
            elif y > y1 - rad:
                dy = y - (y1 - rad)
                inset = rad - math.sqrt(max(0.0, rad * rad - dy * dy))
            self.hspan(y, x0 + inset, x1 - inset, color)

    def polygon(self, pts, color):
        pts = [(s(x), s(y)) for x, y in pts]
        ys = [p[1] for p in pts]
        for y in range(int(min(ys)), int(max(ys)) + 1):
            nodes = []
            n = len(pts)
            for i in range(n):
                x_a, y_a = pts[i]
                x_b, y_b = pts[(i + 1) % n]
                if (y_a <= y < y_b) or (y_b <= y < y_a):
                    nodes.append(x_a + (y - y_a) * (x_b - x_a) / (y_b - y_a))
            nodes.sort()
            for i in range(0, len(nodes) - 1, 2):
                self.hspan(y, nodes[i], nodes[i + 1], color)

    def thick_line(self, x0, y0, x1, y1, width, color):
        dx, dy = x1 - x0, y1 - y0
        length = math.hypot(dx, dy) or 1.0
        nx, ny = -dy / length * width / 2, dx / length * width / 2
        self.polygon([(x0 + nx, y0 + ny), (x1 + nx, y1 + ny),
                      (x1 - nx, y1 - ny), (x0 - nx, y0 - ny)], color)
        self.circle(x0, y0, width / 2, color)
        self.circle(x1, y1, width / 2, color)

    def sparkle(self, cx, cy, r, color):
        k = r * 0.22
        self.polygon([(cx, cy - r), (cx + k, cy - k), (cx + r, cy),
                      (cx + k, cy + k), (cx, cy + r), (cx - k, cy + k),
                      (cx - r, cy), (cx - k, cy - k)], color)


# 5x7 pixel font, drawn by hand so lettering stays crisp and correct.
FONT = {
    "N": ["10001", "11001", "10101", "10011", "10001", "10001", "10001"],
    "I": ["01110", "00100", "00100", "00100", "00100", "00100", "01110"],
    "G": ["01110", "10001", "10000", "10111", "10001", "10001", "01111"],
    "H": ["10001", "10001", "10001", "11111", "10001", "10001", "10001"],
    "T": ["11111", "00100", "00100", "00100", "00100", "00100", "00100"],
    "S": ["01111", "10000", "10000", "01110", "00001", "00001", "11110"],
    "F": ["11111", "10000", "10000", "11110", "10000", "10000", "10000"],
    "A": ["01110", "10001", "10001", "11111", "10001", "10001", "10001"],
    "-": ["00000", "00000", "00000", "01110", "00000", "00000", "00000"],
    "0": ["01110", "10001", "10011", "10101", "11001", "10001", "01110"],
    "1": ["00100", "01100", "00100", "00100", "00100", "00100", "01110"],
    " ": ["00000"] * 7,
}


def text_width(text, cell, tracking):
    return len(text) * (5 * cell + tracking) - tracking


def draw_text(cv, text, cx, cy, cell, tracking, color):
    """cell/tracking are in final-image pixels; cell*SS stays integral."""
    total = text_width(text, cell, tracking)
    x = cx - total / 2
    y = cy - 7 * cell / 2
    for ch in text:
        glyph = FONT[ch]
        for row in range(7):
            for col in range(5):
                if glyph[row][col] == "1":
                    cv.rect(x + col * cell, y + row * cell,
                            x + (col + 1) * cell - 1 / SS,
                            y + (row + 1) * cell - 1 / SS, color)
        x += 5 * cell + tracking


def draw(cv):
    # --- backdrop: vertical navy gradient + faint starfield -----------
    for y in range(H):
        t = y / (H - 1)
        color = tuple(round(NAVY_DEEP[i] + (NAVY_LIGHT[i] - NAVY_DEEP[i]) * t * 0.55)
                      for i in range(3))
        cv.hspan(y, 0, W - 1, color)
    stars = [(70, 90), (150, 210), (60, 420), (110, 700), (80, 900),
             (940, 120), (880, 300), (960, 560), (910, 820), (850, 940),
             (240, 60), (760, 70), (420, 40), (620, 960), (300, 960)]
    for i, (x, y) in enumerate(stars):
        cv.circle(x, y, 3.5 if i % 3 else 5, TEAL if i % 2 else CREAM)
    cv.sparkle(120, 300, 16, MUSTARD)
    cv.sparkle(905, 700, 14, CREAM)
    cv.sparkle(860, 180, 11, TEAL)

    cx, cy = 512, 498

    # --- patch body: shadow, cream rim, stitch ring, orange band ------
    cv.circle(cx + 10, cy + 16, 402, (4, 12, 30))
    cv.circle(cx, cy, 402, CREAM)
    cv.circle(cx, cy, 380, NAVY_DEEP)
    # embroidered stitch dashes on the navy ring
    for i in range(72):
        a = 2 * math.pi * i / 72
        cv.circle(cx + 391 * math.cos(a), cy + 391 * math.sin(a), 4.5, CREAM)
    cv.circle(cx, cy, 366, ORANGE)
    cv.circle(cx, cy, 338, NAVY)

    # --- retro sunburst inside the field ------------------------------
    for i in range(24):
        if i % 2:
            continue
        a0 = 2 * math.pi * i / 24
        a1 = 2 * math.pi * (i + 1) / 24
        pts = [(cx, cy)]
        for k in range(5):
            a = a0 + (a1 - a0) * k / 4
            pts.append((cx + 338 * math.cos(a), cy + 338 * math.sin(a)))
        cv.polygon(pts, NAVY_LIGHT)

    # --- planet horizon at the bottom of the field --------------------
    horizon = []
    for k in range(33):
        a = math.radians(18 + (162 - 18) * k / 32)  # lower arc of field
        horizon.append((cx + 338 * math.cos(a), cy + 338 * math.sin(a)))
    cv.polygon(horizon, TEAL_DARK)
    for k in range(len(horizon) - 1):
        (x0, y0), (x1, y1) = horizon[k], horizon[k + 1]
        # lift the rim line a touch above the chord ends
        cv.thick_line(x0, y0 - 26, x1, y1 - 26, 7, TEAL)

    # --- stars + crescent moon inside ---------------------------------
    for x, y, r, c in [(300, 300, 5, CREAM), (360, 225, 4, TEAL),
                       (250, 430, 4, MUSTARD), (660, 215, 4, CREAM),
                       (770, 470, 5, TEAL), (700, 580, 4, CREAM),
                       (300, 590, 4, TEAL), (455, 205, 4, MUSTARD)]:
        cv.circle(x, y, r, c)
    cv.sparkle(318, 368, 15, CREAM)
    cv.sparkle(745, 545, 12, MUSTARD)
    # crescent moon as a true polygon (outer arc + inner arc between the
    # two circle intersection points), so the sunburst behind it stays
    # intact instead of being painted over by a cut-out disc
    ox, oy, orad = 695, 312, 68               # outer disc
    ix, iy, irad = 732, 285, 58               # offset bite disc
    dx, dy = ix - ox, iy - oy
    dist = math.hypot(dx, dy)
    along = (orad ** 2 - irad ** 2 + dist ** 2) / (2 * dist)
    half = math.sqrt(orad ** 2 - along ** 2)
    mx, my = ox + along * dx / dist, oy + along * dy / dist
    horn_a = (mx - half * dy / dist, my + half * dx / dist)
    horn_b = (mx + half * dy / dist, my - half * dx / dist)
    moon = []
    a0 = math.atan2(horn_a[1] - oy, horn_a[0] - ox)
    a1 = math.atan2(horn_b[1] - oy, horn_b[0] - ox)
    while a1 < a0:                            # sweep the long way round
        a1 += 2 * math.pi
    for k in range(49):
        a = a0 + (a1 - a0) * k / 48
        moon.append((ox + orad * math.cos(a), oy + orad * math.sin(a)))
    b0 = math.atan2(horn_b[1] - iy, horn_b[0] - ix)
    b1 = math.atan2(horn_a[1] - iy, horn_a[0] - ix)
    while b1 > b0:                            # inner arc bulges left
        b1 -= 2 * math.pi
    for k in range(1, 48):
        a = b0 + (b1 - b0) * k / 48
        moon.append((ix + irad * math.cos(a), iy + irad * math.sin(a)))
    cv.polygon(moon, MUSTARD)

    # --- orbit swoosh behind the operator -----------------------------
    tilt = math.radians(-18)
    for k in range(320):
        a = 2 * math.pi * k / 320
        ex, ey = 300 * math.cos(a), 108 * math.sin(a)
        x = cx + ex * math.cos(tilt) - ey * math.sin(tilt)
        y = 462 + ex * math.sin(tilt) + ey * math.cos(tilt)
        if math.hypot(x - cx, y - cy) < 330:
            cv.circle(x, y, 7, TEAL)
    # satellite dot riding the orbit, upper left
    cv.circle(258, 352, 15, ORANGE)
    cv.circle(258, 352, 7, CREAM)

    # --- robot operator -----------------------------------------------
    # shoulders / suit
    cv.polygon([(392, 700), (420, 592), (604, 592), (632, 700)], TEAL)
    cv.polygon([(392, 700), (420, 592), (462, 592), (448, 700)], TEAL_DARK)
    cv.thick_line(420, 592, 604, 592, 10, CREAM)
    # neck
    cv.rect(482, 556, 542, 600, ORANGE_DARK)
    # ear caps
    cv.rounded_rect(348, 438, 392, 522, 16, ORANGE)
    cv.rounded_rect(632, 438, 676, 522, 16, ORANGE)
    cv.circle(370, 480, 13, NAVY_DEEP)
    cv.circle(654, 480, 13, NAVY_DEEP)
    # helmet shell
    cv.rounded_rect(380, 318, 644, 578, 88, CREAM)
    cv.rounded_rect(380, 318, 644, 578, 88, CREAM)
    # retro stripes over the crown
    cv.rect(486, 318, 510, 372, ORANGE)
    cv.rect(514, 318, 538, 372, TEAL)
    # visor
    cv.rounded_rect(414, 382, 610, 540, 64, NAVY_DEEP)
    cv.rounded_rect(414, 382, 610, 452, 64, NAVY)  # glass sheen band
    cv.rect(414, 430, 610, 452, NAVY_DEEP)
    # eyes: warm orange, with cream glints
    for ex in (472, 552):
        cv.rounded_rect(ex - 26, 442, ex + 26, 482, 20, ORANGE)
        cv.circle(ex - 8, 456, 7, CREAM)
    # mouth: calm teal voice bars
    for i, hgt in enumerate([14, 26, 36, 26, 14]):
        x = 482 + i * 16
        cv.rounded_rect(x, 516 - hgt / 2, x + 9, 516 + hgt / 2, 4, TEAL)
    # cheek rivets
    cv.circle(436, 512, 6, MUSTARD)
    cv.circle(588, 512, 6, MUSTARD)
    # antenna
    cv.thick_line(512, 322, 512, 262, 11, CREAM)
    cv.circle(512, 248, 20, ORANGE)
    cv.circle(505, 241, 7, CREAM)
    # chest nameplate
    cv.rounded_rect(438, 612, 586, 668, 14, CREAM)
    draw_text(cv, "AI-01", 512, 640, cell=5, tracking=4, color=INK)

    # --- banner ribbon --------------------------------------------------
    # folded tails
    cv.polygon([(238, 742), (168, 716), (196, 776), (168, 836), (238, 812)],
               ORANGE_DARK)
    cv.polygon([(786, 742), (856, 716), (828, 776), (856, 836), (786, 812)],
               ORANGE_DARK)
    # main band with cream keyline
    cv.rounded_rect(222, 722, 802, 832, 18, CREAM)
    cv.rounded_rect(234, 734, 790, 820, 12, ORANGE)
    draw_text(cv, "NIGHT SHIFT", 512, 777, cell=8, tracking=7, color=INK)

    # small stars flanking the banner inside the patch
    cv.sparkle(300, 872, 13, MUSTARD)
    cv.sparkle(724, 872, 13, MUSTARD)
    cv.circle(512, 884, 6, TEAL)


def downsample(cv):
    """Box-average SSxSS blocks down to SIZE x SIZE RGB bytes."""
    out = bytearray(SIZE * SIZE * 3)
    row_len = W * 3
    for oy in range(SIZE):
        acc = [0] * row_len
        for k in range(SS):
            row = cv.px[(oy * SS + k) * row_len:(oy * SS + k + 1) * row_len]
            acc = list(map(add, acc, row))
        base = oy * SIZE * 3
        for ch in range(3):
            chan = acc[ch::3]
            sums = [a + b + c for a, b, c in
                    zip(chan[0::SS], chan[1::SS], chan[2::SS])]
            out[base + ch:base + SIZE * 3:3] = bytes(
                (v + 4) // (SS * SS) for v in sums)
    return bytes(out)


def encode_png(rgb):
    raw = bytearray()
    stride = SIZE * 3
    for y in range(SIZE):
        raw.append(0)  # filter: none
        raw += rgb[y * stride:(y + 1) * stride]

    def chunk(tag, data):
        return (struct.pack(">I", len(data)) + tag + data
                + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF))

    ihdr = struct.pack(">IIBBBBB", SIZE, SIZE, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n"
            + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
            + chunk(b"IEND", b""))


def main():
    cv = Canvas()
    draw(cv)
    png = encode_png(downsample(cv))
    out_dir = os.environ.get("OUTPUT_DIR", ".")
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.png")
    with open(path, "wb") as fh:
        fh.write(png)
    print(f"wrote {path} ({len(png)} bytes)")


if __name__ == "__main__":
    main()
