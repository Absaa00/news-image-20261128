#!/usr/bin/env python3
"""The World Dispatch -- Saturday 28 November 2026.

Draws one 1024x1024 newspaper front page summing up the world's news of
Saturday 28 November 2026. Standard library only: no Pillow, no pip
installs, no network, no clock, no randomness. Two runs write
byte-identical PNG files.

Stories (all real, reported 28 Nov 2026):
  1. Kunar, Afghanistan -- blast beside a school kills seven students.
  2. Ukraine -- record drone night; Black Sea ceasefire offered; the
     Russian warship Merkury sunk.
  3. Saudi Arabia -- Houthi cruise missile intercepted over Riyadh.
  4. Gaza -- Israeli strike kills two MSF staff outside a clinic.
  5. Australia -- conservatives win Victoria in a landslide after
     12 years of Labor; Jess Wilson first popularly elected woman premier.
  6. Taiwan -- local elections and a nuclear referendum as China sends
     33 warplanes and eight warships around the island.
  7. Spain -- snap general election on Sunday; conservatives lead polls.
Ticker: Germany's EUR 556bn budget, Kenya cult verdict, US disables a
ship off Iran, Peru helicopter crash.
"""

import math
import os
import struct
import zlib

W = 1024
H = 1024

PAPER = (246, 241, 229)
PAPER_DARK = (238, 231, 214)
INK = (25, 25, 25)
RED = (178, 35, 27)
NAVY = (31, 58, 95)
GOLD = (201, 162, 39)
TEAL = (14, 107, 107)
SKY = (168, 205, 224)
SKY_DUSK = (232, 164, 110)
NIGHT = (18, 32, 58)
GREEN = (46, 125, 50)
GREY = (120, 118, 110)
LIGHT_GREY = (200, 198, 188)
ORANGE = (232, 120, 30)
YELLOW = (244, 196, 48)
WHITE = (250, 248, 242)
SEA = (64, 130, 168)

# ---------------------------------------------------------------- font --
# 5x7 bitmap font. Each glyph is 7 rows of 5 bits, "1" = ink.
FONT = {
    "A": ("01110", "10001", "10001", "11111", "10001", "10001", "10001"),
    "B": ("11110", "10001", "10001", "11110", "10001", "10001", "11110"),
    "C": ("01110", "10001", "10000", "10000", "10000", "10001", "01110"),
    "D": ("11110", "10001", "10001", "10001", "10001", "10001", "11110"),
    "E": ("11111", "10000", "10000", "11110", "10000", "10000", "11111"),
    "F": ("11111", "10000", "10000", "11110", "10000", "10000", "10000"),
    "G": ("01110", "10001", "10000", "10111", "10001", "10001", "01111"),
    "H": ("10001", "10001", "10001", "11111", "10001", "10001", "10001"),
    "I": ("01110", "00100", "00100", "00100", "00100", "00100", "01110"),
    "J": ("00111", "00010", "00010", "00010", "00010", "10010", "01100"),
    "K": ("10001", "10010", "10100", "11000", "10100", "10010", "10001"),
    "L": ("10000", "10000", "10000", "10000", "10000", "10000", "11111"),
    "M": ("10001", "11011", "10101", "10101", "10001", "10001", "10001"),
    "N": ("10001", "11001", "10101", "10011", "10001", "10001", "10001"),
    "O": ("01110", "10001", "10001", "10001", "10001", "10001", "01110"),
    "P": ("11110", "10001", "10001", "11110", "10000", "10000", "10000"),
    "Q": ("01110", "10001", "10001", "10001", "10101", "10010", "01101"),
    "R": ("11110", "10001", "10001", "11110", "10100", "10010", "10001"),
    "S": ("01111", "10000", "10000", "01110", "00001", "00001", "11110"),
    "T": ("11111", "00100", "00100", "00100", "00100", "00100", "00100"),
    "U": ("10001", "10001", "10001", "10001", "10001", "10001", "01110"),
    "V": ("10001", "10001", "10001", "10001", "10001", "01010", "00100"),
    "W": ("10001", "10001", "10001", "10101", "10101", "11011", "10001"),
    "X": ("10001", "10001", "01010", "00100", "01010", "10001", "10001"),
    "Y": ("10001", "10001", "01010", "00100", "00100", "00100", "00100"),
    "Z": ("11111", "00001", "00010", "00100", "01000", "10000", "11111"),
    "0": ("01110", "10001", "10011", "10101", "11001", "10001", "01110"),
    "1": ("00100", "01100", "00100", "00100", "00100", "00100", "01110"),
    "2": ("01110", "10001", "00001", "00110", "01000", "10000", "11111"),
    "3": ("11110", "00001", "00001", "01110", "00001", "00001", "11110"),
    "4": ("00010", "00110", "01010", "10010", "11111", "00010", "00010"),
    "5": ("11111", "10000", "11110", "00001", "00001", "10001", "01110"),
    "6": ("00110", "01000", "10000", "11110", "10001", "10001", "01110"),
    "7": ("11111", "00001", "00010", "00100", "01000", "01000", "01000"),
    "8": ("01110", "10001", "10001", "01110", "10001", "10001", "01110"),
    "9": ("01110", "10001", "10001", "01111", "00001", "00010", "01100"),
    " ": ("00000", "00000", "00000", "00000", "00000", "00000", "00000"),
    ".": ("00000", "00000", "00000", "00000", "00000", "01100", "01100"),
    ",": ("00000", "00000", "00000", "00000", "01100", "00100", "01000"),
    ":": ("00000", "01100", "01100", "00000", "01100", "01100", "00000"),
    ";": ("00000", "01100", "01100", "00000", "01100", "00100", "01000"),
    "!": ("00100", "00100", "00100", "00100", "00100", "00000", "00100"),
    "?": ("01110", "10001", "00001", "00110", "00100", "00000", "00100"),
    "'": ("00100", "00100", "01000", "00000", "00000", "00000", "00000"),
    '"': ("01010", "01010", "01010", "00000", "00000", "00000", "00000"),
    "-": ("00000", "00000", "00000", "01110", "00000", "00000", "00000"),
    "(": ("00010", "00100", "01000", "01000", "01000", "00100", "00010"),
    ")": ("01000", "00100", "00010", "00010", "00010", "00100", "01000"),
    "/": ("00001", "00010", "00010", "00100", "01000", "01000", "10000"),
    "%": ("11001", "11010", "00010", "00100", "01000", "01011", "10011"),
    "$": ("00100", "01111", "10100", "01110", "00101", "11110", "00100"),
    "&": ("01100", "10010", "10100", "01000", "10101", "10010", "01101"),
    "+": ("00000", "00100", "00100", "11111", "00100", "00100", "00000"),
    "=": ("00000", "00000", "11111", "00000", "11111", "00000", "00000"),
    "*": ("00000", "10101", "01110", "11111", "01110", "10101", "00000"),
    "#": ("01010", "01010", "11111", "01010", "11111", "01010", "01010"),
    "@": ("01110", "10001", "10111", "10101", "10110", "10000", "01110"),
    "<": ("00010", "00100", "01000", "10000", "01000", "00100", "00010"),
    ">": ("01000", "00100", "00010", "00001", "00010", "00100", "01000"),
    "_": ("00000", "00000", "00000", "00000", "00000", "00000", "11111"),
    "[": ("01110", "01000", "01000", "01000", "01000", "01000", "01110"),
    "]": ("01110", "00010", "00010", "00010", "00010", "00010", "01110"),
    "|": ("00100", "00100", "00100", "00100", "00100", "00100", "00100"),
}


def text_width(s, scale):
    """Pixel width of s at the given scale (upper-cased, unknown = blank)."""
    return len(s) * 6 * scale - scale


def wrap_text(s, scale, max_w):
    """Word-wrap s (upper-cased) into lines no wider than max_w."""
    words = s.upper().split(" ")
    lines = []
    cur = ""
    for word in words:
        trial = word if not cur else cur + " " + word
        if text_width(trial, scale) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


# -------------------------------------------------------------- canvas --
class Canvas:
    def __init__(self, w, h, bg):
        self.w = w
        self.h = h
        self.px = bytearray(w * h * 3)
        self.fill_rect(0, 0, w, h, bg)

    def set(self, x, y, color):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i] = color[0]
            self.px[i + 1] = color[1]
            self.px[i + 2] = color[2]

    def fill_rect(self, x, y, w, h, color):
        x0 = max(0, x)
        y0 = max(0, y)
        x1 = min(self.w, x + w)
        y1 = min(self.h, y + h)
        for yy in range(y0, y1):
            base = (yy * self.w + x0) * 3
            for xx in range(x0, x1):
                i = base + (xx - x0) * 3
                self.px[i] = color[0]
                self.px[i + 1] = color[1]
                self.px[i + 2] = color[2]

    def rect(self, x, y, w, h, color, t=1):
        self.fill_rect(x, y, w, t, color)
        self.fill_rect(x, y + h - t, w, t, color)
        self.fill_rect(x, y, t, h, color)
        self.fill_rect(x + w - t, y, t, h, color)

    def hline(self, x0, x1, y, color):
        if x0 > x1:
            x0, x1 = x1, x0
        self.fill_rect(x0, y, x1 - x0 + 1, 1, color)

    def vline(self, x, y0, y1, color):
        if y0 > y1:
            y0, y1 = y1, y0
        self.fill_rect(x, y0, 1, y1 - y0 + 1, color)

    def line(self, x0, y0, x1, y1, color):
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        while True:
            self.set(x0, y0, color)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy

    def circle(self, cx, cy, r, color, fill=True):
        if fill:
            for dy in range(-r, r + 1):
                dx = int(math.sqrt(max(0, r * r - dy * dy)))
                self.hline(cx - dx, cx + dx, cy + dy, color)
        else:
            for a in range(360):
                rad = math.radians(a)
                self.set(cx + int(r * math.cos(rad)), cy + int(r * math.sin(rad)), color)

    def poly(self, pts, color):
        """Scanline fill of a simple polygon (list of (x, y))."""
        if len(pts) < 3:
            return
        ys = [p[1] for p in pts]
        for y in range(min(ys), max(ys) + 1):
            xs = []
            n = len(pts)
            for i in range(n):
                x0, y0 = pts[i]
                x1, y1 = pts[(i + 1) % n]
                if (y0 <= y < y1) or (y1 <= y < y0):
                    if y1 != y0:
                        xs.append(x0 + (y - y0) * (x1 - x0) / (y1 - y0))
            xs.sort()
            for i in range(0, len(xs) - 1, 2):
                self.hline(int(xs[i]), int(xs[i + 1]), y, color)

    def burst(self, cx, cy, r_out, r_in, points, color):
        pts = []
        for i in range(points * 2):
            ang = math.pi * i / points - math.pi / 2
            r = r_out if i % 2 == 0 else r_in
            pts.append((cx + int(r * math.cos(ang)), cy + int(r * math.sin(ang))))
        self.poly(pts, color)

    def draw_char(self, x, y, ch, scale, color):
        glyph = FONT.get(ch.upper(), FONT[" "])
        for row in range(7):
            bits = glyph[row]
            for col in range(5):
                if bits[col] == "1":
                    self.fill_rect(x + col * scale, y + row * scale,
                                   scale, scale, color)

    def draw_text(self, x, y, s, scale, color):
        cx = x
        for ch in s.upper():
            self.draw_char(cx, y, ch, scale, color)
            cx += 6 * scale
        return cx

    def draw_text_center(self, cx, y, s, scale, color):
        self.draw_text(cx - text_width(s, scale) // 2, y, s, scale, color)

    def draw_para(self, x, y, s, scale, color, max_w, leading=None):
        """Draw wrapped paragraph; return y just below the last line."""
        if leading is None:
            leading = 7 * scale + scale * 2
        for line in wrap_text(s, scale, max_w):
            self.draw_text(x, y, line, scale, color)
            y += leading
        return y


# ------------------------------------------------------------------ png --
def _chunk(tag, data):
    return (struct.pack(">I", len(data)) + tag + data +
            struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF))


def save_png(path, cv):
    raw = bytearray()
    for y in range(cv.h):
        raw.append(0)
        raw += cv.px[y * cv.w * 3:(y + 1) * cv.w * 3]
    ihdr = struct.pack(">IIBBBBB", cv.w, cv.h, 8, 2, 0, 0, 0)
    png = (b"\x89PNG\r\n\x1a\n" + _chunk(b"IHDR", ihdr) +
           _chunk(b"IDAT", zlib.compress(bytes(raw), 9)) + _chunk(b"IEND", b""))
    with open(path, "wb") as f:
        f.write(png)
    return len(png)


# --------------------------------------------------------------- scenes --
def scene_kunar(cv, x, y, w, h):
    """Mountains, a school building, and an orange blast burst."""
    cv.fill_rect(x, y, w, h, SKY)
    # mountains
    cv.poly([(x, y + h), (x + w // 4, y + h // 3), (x + w // 2, y + h)],
            (96, 110, 128))
    cv.poly([(x + w // 3, y + h), (x + 2 * w // 3, y + h // 4),
             (x + w, y + h)], (74, 88, 106))
    cv.fill_rect(x, y + h - 26, w, 26, (122, 142, 90))  # ground
    # school building
    bx, by, bw, bh = x + 24, y + h - 118, 170, 92
    cv.fill_rect(bx, by, bw, bh, WHITE)
    cv.rect(bx, by, bw, bh, INK, 2)
    cv.poly([(bx - 8, by), (bx + bw // 2, by - 34), (bx + bw + 8, by)],
            (150, 74, 52))
    for i in range(4):
        wx = bx + 16 + i * 38
        cv.fill_rect(wx, by + 22, 22, 24, NAVY)
        cv.rect(wx, by + 22, 22, 24, INK, 1)
    cv.fill_rect(bx + bw // 2 - 13, by + 56, 26, 36, (90, 60, 40))
    cv.rect(bx + bw // 2 - 13, by + 56, 26, 36, INK, 1)
    cv.draw_text(bx + 12, by + 6, "SCHOOL", 1, INK)
    # blast burst behind the school roof
    cx, cy = x + w - 78, y + 62
    cv.burst(cx, cy, 58, 30, 9, ORANGE)
    cv.burst(cx, cy, 38, 20, 9, YELLOW)
    cv.burst(cx, cy, 18, 10, 8, WHITE)
    # smoke
    for sx, sy, sr in ((cx - 52, cy - 46, 16), (cx - 30, cy - 62, 20),
                       (cx + 6, cy - 58, 14), (cx + 44, cy - 40, 15)):
        cv.circle(sx, sy, sr, GREY)
        cv.circle(sx, sy, sr - 6, LIGHT_GREY)
    # debris dots
    for dx, dy in ((cx - 70, cy + 30), (cx + 66, cy + 18), (cx - 20, cy + 52),
                   (cx + 40, cy + 48)):
        cv.circle(dx, dy, 3, INK)


def scene_ukraine(cv, x, y, w, h):
    """Night sky, drone silhouettes, explosion flashes, dark sea."""
    cv.fill_rect(x, y, w, h, NIGHT)
    for sx, sy in ((x + 18, y + 14), (x + 60, y + 30), (x + 110, y + 10),
                   (x + 170, y + 26), (x + 230, y + 12), (x + 270, y + 34),
                   (x + 40, y + 48), (x + 200, y + 46), (x + 250, y + 58)):
        cv.set(sx, sy, WHITE)
        cv.set(sx + 1, sy, WHITE)
    # drones: small X bodies with rotor dots
    for dx, dy, s in ((x + 52, y + 44, 9), (x + 150, y + 30, 11),
                      (x + 236, y + 52, 8)):
        cv.line(dx - s, dy - s // 2, dx + s, dy + s // 2, WHITE)
        cv.line(dx - s, dy + s // 2, dx + s, dy - s // 2, WHITE)
        cv.circle(dx - s, dy - s // 2, 2, WHITE)
        cv.circle(dx + s, dy - s // 2, 2, WHITE)
        cv.circle(dx - s, dy + s // 2, 2, WHITE)
        cv.circle(dx + s, dy + s // 2, 2, WHITE)
    # explosion flashes
    cv.burst(x + 96, y + 78, 26, 13, 8, ORANGE)
    cv.burst(x + 96, y + 78, 13, 7, 8, YELLOW)
    cv.burst(x + 226, y + 84, 18, 9, 8, ORANGE)
    cv.burst(x + 226, y + 84, 9, 5, 8, YELLOW)
    # sea + warship silhouette
    cv.fill_rect(x, y + h - 26, w, 26, (16, 52, 84))
    cv.fill_rect(x + 96, y + h - 44, 110, 16, INK)
    cv.fill_rect(x + 130, y + h - 62, 8, 20, INK)
    cv.fill_rect(x + 158, y + h - 56, 26, 6, INK)
    cv.burst(x + 150, y + h - 66, 14, 7, 7, ORANGE)
    cv.hline(x + 20, x + w - 20, y + h - 14, (120, 180, 210))


def scene_riyadh(cv, x, y, w, h):
    """Dusk skyline, Kingdom Centre tower, missile trail, intercept burst."""
    cv.fill_rect(x, y, w, h, SKY_DUSK)
    cv.fill_rect(x, y + h - 18, w, 18, (60, 44, 40))
    # skyline
    for bx, bw, bh in ((x + 8, 34, 52), (x + 48, 26, 70), (x + 80, 40, 44),
                       (x + 210, 30, 62), (x + 246, 36, 48)):
        cv.fill_rect(bx, y + h - 18 - bh, bw, bh, (52, 42, 60))
        for wy in range(y + h - 18 - bh + 8, y + h - 24, 12):
            for wx in range(bx + 5, bx + bw - 4, 10):
                cv.set(wx, wy, YELLOW)
    # Kingdom Centre tower with the arch opening
    tx = x + 132
    cv.fill_rect(tx, y + 12, 54, h - 30, (52, 42, 60))
    cv.poly([(tx + 10, y + 12), (tx + 44, y + 12), (tx + 36, y + 44),
             (tx + 18, y + 44)], SKY_DUSK)
    for wy in range(y + 52, y + h - 24, 12):
        cv.set(tx + 8, wy, YELLOW)
        cv.set(tx + 44, wy, YELLOW)
    # missile trail (dotted arc) + intercept burst
    for i in range(9):
        t = i / 8.0
        mx = int(x + 30 + t * 150)
        my = int(y + 96 - 52 * math.sin(t * math.pi))
        cv.circle(mx, my, 2, WHITE)
    cv.burst(x + 190, y + 42, 24, 12, 8, ORANGE)
    cv.burst(x + 190, y + 42, 12, 6, 8, YELLOW)
    cv.line(x + 190, y + 42, x + 214, y + 66, WHITE)


def scene_gaza(cv, x, y, w, h):
    """White clinic with a red cross, rubble, dust."""
    cv.fill_rect(x, y, w, h, (224, 214, 196))
    cv.fill_rect(x, y + h - 22, w, 22, (150, 138, 118))
    # clinic building
    bx, by, bw, bh = x + 26, y + 26, 150, 78
    cv.fill_rect(bx, by, bw, bh, WHITE)
    cv.rect(bx, by, bw, bh, INK, 2)
    cv.fill_rect(bx + bw // 2 - 24, by + 12, 48, 48, RED)
    cv.fill_rect(bx + bw // 2 - 8, by + 20, 16, 32, WHITE)
    cv.fill_rect(bx + bw // 2 - 16, by + 28, 32, 16, WHITE)
    cv.fill_rect(bx + 14, by + 62, 26, 42, (90, 60, 40))
    for wx in (bx + 60, bx + 96, bx + 132):
        cv.fill_rect(wx, by + 62, 20, 24, NAVY)
    cv.draw_text(bx + 8, by + 6, "CLINIC", 1, INK)
    # rubble blocks
    for rx, ry, rw, rh in ((x + 196, y + h - 48, 52, 26),
                           (x + 228, y + h - 66, 44, 18),
                           (x + 252, y + h - 38, 36, 16)):
        cv.fill_rect(rx, ry, rw, rh, GREY)
        cv.rect(rx, ry, rw, rh, INK, 1)
    # dust clouds
    for dx, dy, dr in ((x + 210, y + 44, 14), (x + 238, y + 30, 18),
                       (x + 262, y + 52, 12)):
        cv.circle(dx, dy, dr, LIGHT_GREY)
    # small red cross marker on the ground
    cv.fill_rect(x + 210, y + h - 78, 8, 24, RED)
    cv.fill_rect(x + 202, y + h - 70, 24, 8, RED)


def scene_victoria(cv, x, y, w, h):
    """Parliament columns, ballot box, big check mark."""
    cv.fill_rect(x, y, w, h, (222, 232, 214))
    # parliament building
    bx, by, bw, bh = x + 18, y + 22, 150, 62
    cv.fill_rect(bx, by, bw, bh, WHITE)
    cv.rect(bx, by, bw, bh, INK, 2)
    cv.poly([(bx - 6, by), (bx + bw // 2, by - 18), (bx + bw + 6, by)],
            (120, 40, 40))
    for i in range(4):
        cx = bx + 20 + i * 36
        cv.fill_rect(cx, by + 10, 8, bh - 10, (180, 170, 150))
    cv.fill_rect(x, y + h - 20, w, 20, GREEN)
    # ballot box
    bx2, by2 = x + 196, y + 36
    cv.fill_rect(bx2, by2, 76, 48, (34, 90, 130))
    cv.rect(bx2, by2, 76, 48, INK, 2)
    cv.poly([(bx2 - 6, by2), (bx2 + 38, by2 - 14), (bx2 + 82, by2)],
            NAVY)
    cv.fill_rect(bx2 + 28, by2 - 4, 20, 4, INK)
    # ballot paper going in, with a green check on it
    cv.poly([(bx2 + 30, by2 - 26), (bx2 + 48, by2 - 26), (bx2 + 46, by2 - 2),
             (bx2 + 32, by2 - 2)], WHITE)
    cv.rect(bx2 + 30, by2 - 26, 18, 24, INK, 1)
    cv.line(bx2 + 33, by2 - 13, bx2 + 37, by2 - 9, GREEN)
    cv.line(bx2 + 37, by2 - 9, bx2 + 45, by2 - 19, GREEN)


def scene_taiwan(cv, x, y, w, h):
    """Sea, green island, ballot box, jets overhead."""
    cv.fill_rect(x, y, w, h, SEA)
    # island
    cv.poly([(x + 96, y + 34), (x + 150, y + 26), (x + 196, y + 44),
             (x + 204, y + 78), (x + 170, y + 100), (x + 120, y + 96),
             (x + 92, y + 68)], (74, 148, 74))
    cv.poly([(x + 130, y + 40), (x + 158, y + 38), (x + 168, y + 58),
             (x + 150, y + 72), (x + 128, y + 62)], (46, 125, 50))
    # jets overhead
    for jx, jy, s in ((x + 36, y + 22, 10), (x + 220, y + 18, 9),
                      (x + 250, y + 44, 8)):
        cv.poly([(jx, jy), (jx + 2 * s, jy + s // 2), (jx, jy + s),
                 (jx + s // 2, jy + s // 2)], (40, 40, 40))
    # ballot box on the island
    bx, by = x + 120, y + 52
    cv.fill_rect(bx, by, 52, 34, (34, 90, 130))
    cv.rect(bx, by, 52, 34, INK, 2)
    cv.poly([(bx - 4, by), (bx + 26, by - 10), (bx + 56, by)], NAVY)
    cv.fill_rect(bx + 20, by - 3, 12, 3, INK)
    # waves
    for wy in (y + h - 14, y + h - 8):
        for wx in range(x + 6, x + w - 6, 24):
            cv.line(wx, wy, wx + 12, wy, (200, 225, 235))
            cv.line(wx + 12, wy, wx + 18, wy - 3, (200, 225, 235))


def scene_spain(cv, x, y, w, h):
    """Spanish flag bands, ballot box, rising sun of election day."""
    cv.fill_rect(x, y, w, h, (240, 228, 200))
    # sun
    cv.burst(x + w - 52, y + 30, 26, 14, 10, YELLOW)
    cv.circle(x + w - 52, y + 30, 12, ORANGE)
    # flag: red-yellow-red horizontal bands
    fx, fy, fw, fh = x + 20, y + 30, 150, 66
    cv.fill_rect(fx, fy, fw, fh // 4 + 2, RED)
    cv.fill_rect(fx, fy + fh // 4, fw, fh // 2, YELLOW)
    cv.fill_rect(fx, fy + 3 * fh // 4 - 2, fw, fh // 4 + 2, RED)
    cv.rect(fx, fy, fw, fh, INK, 2)
    cv.fill_rect(fx, fy + fh // 2 - 2, 4, 4, RED)
    # flag pole
    cv.vline(fx - 3, fy - 10, fy + fh + 8, INK)
    cv.circle(fx - 3, fy - 12, 3, GOLD)
    # ballot box
    bx, by = x + 200, y + 52
    cv.fill_rect(bx, by, 70, 48, (34, 90, 130))
    cv.rect(bx, by, 70, 48, INK, 2)
    cv.poly([(bx - 5, by), (bx + 35, by - 12), (bx + 75, by)], NAVY)
    cv.poly([(bx + 26, by - 24), (bx + 44, by - 24), (bx + 42, by - 2),
             (bx + 28, by - 2)], WHITE)
    cv.rect(bx + 26, by - 24, 18, 22, INK, 1)
    cv.fill_rect(x, y + h - 18, w, 18, (122, 142, 90))


# --------------------------------------------------------------- layout --
def draw_panel(cv, x, y, w, h, kicker, kcolor, headline, body, scene):
    cv.fill_rect(x, y, w, h, WHITE)
    cv.rect(x, y, w, h, INK, 2)
    pad = 12
    inner_w = w - 2 * pad
    sy = y + 8
    sh = 96
    scene(cv, x + pad, sy, inner_w, sh)
    cv.rect(x + pad, sy, inner_w, sh, INK, 1)
    ty = sy + sh + 10
    cv.draw_text(x + pad, ty, kicker, 1, kcolor)
    ty += 12
    for line in wrap_text(headline, 3, inner_w):
        cv.draw_text(x + pad, ty, line, 3, INK)
        ty += 22
    ty += 2
    cv.draw_para(x + pad, ty, body, 2, INK, inner_w)


def build():
    cv = Canvas(W, H, PAPER)

    # ---- masthead ----
    cv.draw_text_center(W // 2, 16, "THE WORLD DISPATCH", 7, INK)
    cv.fill_rect(20, 74, W - 40, 3, INK)
    cv.draw_text_center(
        W // 2, 86, "SATURDAY, 28 NOVEMBER 2026  -  THE WORLD IN ONE PAGE", 2,
        INK)
    cv.fill_rect(20, 112, W - 40, 2, INK)

    # ---- lead story: Kunar school blast ----
    lx, ly, lw, lh = 20, 126, W - 40, 274
    cv.fill_rect(lx, ly, lw, lh, WHITE)
    cv.rect(lx, ly, lw, lh, INK, 2)
    scene_kunar(cv, lx + 12, ly + 12, 430, lh - 24)
    cv.rect(lx + 12, ly + 12, 430, lh - 24, INK, 1)
    tx = lx + 458
    tw = lw - 458 - 16
    ty = ly + 16
    cv.draw_text(tx, ty, "AFGHANISTAN - KUNAR PROVINCE", 2, RED)
    ty += 26
    cv.draw_text(tx, ty, "BLAST BESIDE", 4, INK)
    ty += 30
    cv.draw_text(tx, ty, "SCHOOL KILLS", 4, INK)
    ty += 30
    cv.draw_text(tx, ty, "SEVEN", 4, INK)
    ty += 40
    cv.draw_para(
        tx, ty,
        "An explosion at a depot storing mining explosives beside a middle "
        "school in Asadabad killed seven students and injured nearly 100 "
        "people on Saturday morning. Officials blame negligence at the "
        "depot, and the toll may still rise.",
        2, INK, tw)
    cv.draw_text(tx, ly + lh - 26, "SEVEN DEAD, NEARLY 100 HURT", 1, RED)

    # ---- middle row ----
    my, mh = 412, 274
    mw = 318
    xs = [20, 353, 686]
    draw_panel(cv, xs[0], my, mw, mh, "UKRAINE - RUSSIA WAR", RED,
               "RECORD DRONE NIGHT",
               "Russia says it downed 1,246 Ukrainian drones overnight. "
               "Kyiv offers a Black Sea ceasefire. Ukraine says it sank "
               "the warship Merkury.",
               scene_ukraine)
    draw_panel(cv, xs[1], my, mw, mh, "SAUDI ARABIA", RED,
               "MISSILE OVER RIYADH",
               "Saudi air defences destroyed a Houthi cruise missile aimed "
               "at Riyadh, the third weapon type fired at the kingdom in "
               "72 hours.",
               scene_riyadh)
    draw_panel(cv, xs[2], my, mw, mh, "GAZA", RED,
               "MSF STAFF KILLED",
               "An Israeli strike killed two Medecins Sans Frontieres staff "
               "outside a clinic in Gaza City. Seventeen of its staff have "
               "now died.",
               scene_gaza)

    # ---- bottom row ----
    by, bh = 698, 260
    draw_panel(cv, xs[0], by, mw, bh, "AUSTRALIA", NAVY,
               "VICTORIA TURNS BLUE",
               "Conservatives swept Victoria after 12 years of Labor. "
               "Jess Wilson is the first woman premier elected by voters.",
               scene_victoria)
    draw_panel(cv, xs[1], by, mw, bh, "TAIWAN", NAVY,
               "TAIWAN VOTES UNDER JETS",
               "Taiwan voted in local elections and a nuclear referendum as "
               "China sent 33 warplanes and eight warships.",
               scene_taiwan)
    draw_panel(cv, xs[2], by, mw, bh, "SPAIN", NAVY,
               "SPAIN VOTES SUNDAY",
               "Spain votes Sunday in a snap election. Polls put the "
               "People's Party ahead of the Socialists, with Vox third.",
               scene_spain)

    # ---- footer ticker ----
    ty0 = 970
    cv.fill_rect(20, ty0, W - 40, 44, INK)
    cv.draw_text_center(
        W // 2, ty0 + 6,
        "ALSO: GERMANY PASSES EUR 556BN BUDGET - KENYA CULT LEADER GUILTY",
        2, WHITE)
    cv.draw_text_center(
        W // 2, ty0 + 24,
        "OF 123 DEATHS - US DISABLES SHIP OFF IRAN - PERU CHOPPER CRASH KILLS 8",
        2, WHITE)
    return cv


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.png")
    cv = build()
    size = save_png(path, cv)
    print("wrote %s (%d bytes, %dx%d)" % (path, size, cv.w, cv.h))


if __name__ == "__main__":
    main()
