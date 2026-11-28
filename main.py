#!/usr/bin/env python3
"""THE WORLD IN ONE DAY - Friday 27 November 2026.

A one-page newspaper front page summing up 27 November 2026 world news:
36 stories across 7 regions, 3 hero stories, a day-in-numbers strip, a
timeline, a schematic world map and a date-check box.

Drawn entirely in code with the Python 3.13 standard library only: no
network, no external files, no fonts on disk. The 5x7 bitmap font below
and the PNG encoder are written by hand for this entry. Rendering is
fully deterministic: the same bytes every run.
"""

import hashlib
import math
import os
import struct
import sys
import zlib

W = 1024
H = 1024

PAPER = (247, 243, 232)
INK = (20, 20, 20)
RED = (163, 22, 33)
NAVY = (29, 42, 66)
BLUE = (29, 78, 137)
GOLD = (198, 138, 28)
GREY = (110, 105, 95)
LIGHT = (235, 229, 214)
SKY = (223, 232, 240)
DARKSKY = (22, 40, 60)
GREEN = (46, 110, 60)
ORANGE = (214, 110, 30)
CREAM = (255, 250, 235)

# ---------------------------------------------------------------- font
# 5x7 bitmap font, each glyph is 7 rows of 5 bits (MSB = leftmost pixel).
# Uppercase, digits and punctuation only; all text in this entry is
# written in capitals, newspaper style.
FONT = {
    "A": (0x0E, 0x11, 0x11, 0x1F, 0x11, 0x11, 0x11),
    "B": (0x1E, 0x11, 0x11, 0x1E, 0x11, 0x11, 0x1E),
    "C": (0x0E, 0x11, 0x10, 0x10, 0x10, 0x11, 0x0E),
    "D": (0x1E, 0x11, 0x11, 0x11, 0x11, 0x11, 0x1E),
    "E": (0x1F, 0x10, 0x10, 0x1E, 0x10, 0x10, 0x1F),
    "F": (0x1F, 0x10, 0x10, 0x1E, 0x10, 0x10, 0x10),
    "G": (0x0E, 0x11, 0x10, 0x17, 0x11, 0x11, 0x0F),
    "H": (0x11, 0x11, 0x11, 0x1F, 0x11, 0x11, 0x11),
    "I": (0x0E, 0x04, 0x04, 0x04, 0x04, 0x04, 0x0E),
    "J": (0x07, 0x02, 0x02, 0x02, 0x02, 0x12, 0x0C),
    "K": (0x11, 0x12, 0x14, 0x18, 0x14, 0x12, 0x11),
    "L": (0x10, 0x10, 0x10, 0x10, 0x10, 0x10, 0x1F),
    "M": (0x11, 0x1B, 0x15, 0x15, 0x11, 0x11, 0x11),
    "N": (0x11, 0x19, 0x15, 0x13, 0x11, 0x11, 0x11),
    "O": (0x0E, 0x11, 0x11, 0x11, 0x11, 0x11, 0x0E),
    "P": (0x1E, 0x11, 0x11, 0x1E, 0x10, 0x10, 0x10),
    "Q": (0x0E, 0x11, 0x11, 0x11, 0x15, 0x12, 0x0D),
    "R": (0x1E, 0x11, 0x11, 0x1E, 0x14, 0x12, 0x11),
    "S": (0x0F, 0x10, 0x10, 0x0E, 0x01, 0x01, 0x1E),
    "T": (0x1F, 0x04, 0x04, 0x04, 0x04, 0x04, 0x04),
    "U": (0x11, 0x11, 0x11, 0x11, 0x11, 0x11, 0x0E),
    "V": (0x11, 0x11, 0x11, 0x11, 0x11, 0x0A, 0x04),
    "W": (0x11, 0x11, 0x11, 0x15, 0x15, 0x1B, 0x11),
    "X": (0x11, 0x11, 0x0A, 0x04, 0x0A, 0x11, 0x11),
    "Y": (0x11, 0x11, 0x0A, 0x04, 0x04, 0x04, 0x04),
    "Z": (0x1F, 0x01, 0x02, 0x04, 0x08, 0x10, 0x1F),
    "0": (0x0E, 0x11, 0x13, 0x15, 0x19, 0x11, 0x0E),
    "1": (0x04, 0x0C, 0x04, 0x04, 0x04, 0x04, 0x0E),
    "2": (0x0E, 0x11, 0x01, 0x06, 0x08, 0x10, 0x1F),
    "3": (0x1E, 0x01, 0x01, 0x0E, 0x01, 0x01, 0x1E),
    "4": (0x02, 0x06, 0x0A, 0x12, 0x1F, 0x02, 0x02),
    "5": (0x1F, 0x10, 0x1E, 0x01, 0x01, 0x11, 0x0E),
    "6": (0x06, 0x08, 0x10, 0x1E, 0x11, 0x11, 0x0E),
    "7": (0x1F, 0x01, 0x02, 0x04, 0x08, 0x08, 0x08),
    "8": (0x0E, 0x11, 0x11, 0x0E, 0x11, 0x11, 0x0E),
    "9": (0x0E, 0x11, 0x11, 0x0F, 0x01, 0x02, 0x0C),
    " ": (0, 0, 0, 0, 0, 0, 0),
    ".": (0, 0, 0, 0, 0, 0x0C, 0x0C),
    ",": (0, 0, 0, 0, 0x0C, 0x04, 0x08),
    ":": (0, 0x0C, 0x0C, 0, 0x0C, 0x0C, 0),
    ";": (0, 0x0C, 0x0C, 0, 0x0C, 0x04, 0x08),
    "'": (0x04, 0x04, 0x08, 0, 0, 0, 0),
    '"': (0x0A, 0x0A, 0x0A, 0, 0, 0, 0),
    "-": (0, 0, 0, 0x0E, 0, 0, 0),
    "(": (0x02, 0x04, 0x08, 0x08, 0x08, 0x04, 0x02),
    ")": (0x08, 0x04, 0x02, 0x02, 0x02, 0x04, 0x08),
    "/": (0x01, 0x02, 0x02, 0x04, 0x08, 0x08, 0x10),
    "%": (0x19, 0x1A, 0x02, 0x04, 0x08, 0x0B, 0x13),
    "+": (0, 0x04, 0x04, 0x1F, 0x04, 0x04, 0),
    "&": (0x0C, 0x12, 0x14, 0x08, 0x15, 0x12, 0x0D),
    "!": (0x04, 0x04, 0x04, 0x04, 0x04, 0x00, 0x04),
    "?": (0x0E, 0x11, 0x01, 0x06, 0x04, 0x00, 0x04),
    "=": (0, 0, 0x1F, 0, 0x1F, 0, 0),
    "*": (0, 0x15, 0x0E, 0x1F, 0x0E, 0x15, 0),
    "_": (0, 0, 0, 0, 0, 0, 0x1F),
    ">": (0x08, 0x04, 0x02, 0x01, 0x02, 0x04, 0x08),
    "<": (0x02, 0x04, 0x08, 0x10, 0x08, 0x04, 0x02),
    "$": (0x04, 0x0F, 0x14, 0x0E, 0x05, 0x1E, 0x04),
    "#": (0x0A, 0x0A, 0x1F, 0x0A, 0x1F, 0x0A, 0x0A),
    "@": (0x0E, 0x11, 0x17, 0x15, 0x16, 0x10, 0x0E),
    "[": (0x0E, 0x08, 0x08, 0x08, 0x08, 0x08, 0x0E),
    "]": (0x0E, 0x02, 0x02, 0x02, 0x02, 0x02, 0x0E),
}


def text_w(s, scale):
    return len(s) * 6 * scale


# ---------------------------------------------------------------- canvas
class Canvas:
    def __init__(self, w, h, bg):
        self.w = w
        self.h = h
        self.px = bytearray(w * h * 3)
        self.fill_rect(0, 0, w, h, bg)

    def set(self, x, y, c):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i], self.px[i + 1], self.px[i + 2] = c

    def fill_rect(self, x, y, w, h, c):
        x0 = max(0, x)
        y0 = max(0, y)
        x1 = min(self.w, x + w)
        y1 = min(self.h, y + h)
        for yy in range(y0, y1):
            base = (yy * self.w + x0) * 3
            for xx in range(x0, x1):
                i = base + (xx - x0) * 3
                self.px[i], self.px[i + 1], self.px[i + 2] = c

    def rect(self, x, y, w, h, c, t=1):
        self.fill_rect(x, y, w, t, c)
        self.fill_rect(x, y + h - t, w, t, c)
        self.fill_rect(x, y, t, h, c)
        self.fill_rect(x + w - t, y, t, h, c)

    def hline(self, x, y, w, c, t=1):
        self.fill_rect(x, y, w, t, c)

    def vline(self, x, y, h, c, t=1):
        self.fill_rect(x, y, t, h, c)

    def line(self, x0, y0, x1, y1, c, t=1):
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        while True:
            for a in range(t):
                for b in range(t):
                    self.set(x0 + a, y0 + b, c)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy

    def circle(self, cx, cy, r, c, filled=True):
        for yy in range(cy - r, cy + r + 1):
            for xx in range(cx - r, cx + r + 1):
                d = (xx - cx) ** 2 + (yy - cy) ** 2
                if filled:
                    if d <= r * r:
                        self.set(xx, yy, c)
                else:
                    if r * r - 2 * r <= d <= r * r:
                        self.set(xx, yy, c)

    def ellipse(self, cx, cy, rx, ry, c):
        for yy in range(cy - ry, cy + ry + 1):
            for xx in range(cx - rx, cx + rx + 1):
                if ((xx - cx) / rx) ** 2 + ((yy - cy) / ry) ** 2 <= 1.0:
                    self.set(xx, yy, c)

    def polygon(self, pts, c):
        # Even-odd scanline fill.
        ys = [p[1] for p in pts]
        for y in range(min(ys), max(ys) + 1):
            xs = []
            n = len(pts)
            for i in range(n):
                x0, y0 = pts[i]
                x1, y1 = pts[(i + 1) % n]
                if (y0 <= y < y1) or (y1 <= y < y0):
                    xs.append(x0 + (y - y0) * (x1 - x0) / (y1 - y0))
            xs.sort()
            for j in range(0, len(xs) - 1, 2):
                for x in range(int(xs[j]), int(xs[j + 1]) + 1):
                    self.set(x, y, c)

    def text(self, x, y, s, scale, c):
        s = s.upper()
        cx = x
        for ch in s:
            g = FONT.get(ch, FONT[" "])
            for row in range(7):
                bits = g[row]
                for col in range(5):
                    if bits & (1 << (4 - col)):
                        self.fill_rect(cx + col * scale, y + row * scale,
                                       scale, scale, c)
            cx += 6 * scale
        return cx

    def text_c(self, cx, y, s, scale, c):
        self.text(cx - text_w(s, scale) // 2, y, s, scale, c)


# ---------------------------------------------------------------- icons
def icon_ball(cv, x, y, s=1):
    cv.ellipse(x + 8, y + 8, 7, 7, (120, 72, 32))
    cv.ellipse(x + 8, y + 8, 5, 5, (235, 229, 214))
    cv.line(x + 3, y + 8, x + 13, y + 8, INK)
    cv.line(x + 8, y + 3, x + 8, y + 13, INK)
    cv.line(x + 5, y + 5, x + 5, y + 11, INK)
    cv.line(x + 11, y + 5, x + 11, y + 11, INK)


def icon_basket(cv, x, y):
    cv.circle(x + 8, y + 8, 7, ORANGE)
    cv.circle(x + 8, y + 8, 7, INK, filled=False)
    cv.line(x + 1, y + 8, x + 15, y + 8, INK)
    cv.line(x + 8, y + 1, x + 8, y + 15, INK)
    cv.line(x + 3, y + 3, x + 13, y + 13, INK)


def icon_chess(cv, x, y):
    for r in range(4):
        for col in range(4):
            if (r + col) % 2 == 0:
                cv.fill_rect(x + col * 4, y + r * 4, 4, 4, INK)
            else:
                cv.fill_rect(x + col * 4, y + r * 4, 4, 4, CREAM)
    cv.fill_rect(x + 5, y + 1, 6, 4, RED)
    cv.polygon([(x + 5, y + 5), (x + 11, y + 5), (x + 8, y + 1)], RED)


def icon_ship(cv, x, y):
    cv.polygon([(x + 1, y + 10), (x + 15, y + 10), (x + 12, y + 15),
                (x + 4, y + 15)], NAVY)
    cv.line(x + 8, y + 2, x + 8, y + 10, INK, 1)
    cv.polygon([(x + 9, y + 3), (x + 14, y + 8), (x + 9, y + 8)], CREAM)
    cv.line(x + 1, y + 16, x + 15, y + 16, BLUE)


def icon_flame(cv, x, y):
    cv.polygon([(x + 8, y + 0), (x + 13, y + 7), (x + 14, y + 11),
                (x + 11, y + 15), (x + 5, y + 15), (x + 2, y + 11),
                (x + 3, y + 7)], ORANGE)
    cv.polygon([(x + 8, y + 7), (x + 11, y + 10), (x + 10, y + 14),
                (x + 6, y + 14), (x + 5, y + 10)], GOLD)


def icon_gavel(cv, x, y):
    cv.fill_rect(x + 2, y + 3, 9, 4, (120, 72, 32))
    cv.line(x + 11, y + 5, x + 15, y + 12, INK, 2)
    cv.line(x + 1, y + 14, x + 9, y + 14, INK, 2)


def icon_drone(cv, x, y):
    cv.fill_rect(x + 6, y + 6, 5, 4, INK)
    cv.line(x + 1, y + 3, x + 6, y + 6, INK)
    cv.line(x + 10, y + 6, x + 15, y + 3, INK)
    cv.line(x + 1, y + 13, x + 6, y + 10, INK)
    cv.line(x + 10, y + 10, x + 15, y + 13, INK)
    cv.line(x - 1, y + 3, x + 3, y + 3, INK)
    cv.line(x + 13, y + 3, x + 17, y + 3, INK)
    cv.line(x - 1, y + 13, x + 3, y + 13, INK)
    cv.line(x + 13, y + 13, x + 17, y + 13, INK)
    cv.set(x + 8, y + 8, RED)


def icon_trophy(cv, x, y):
    cv.polygon([(x + 4, y + 1), (x + 12, y + 1), (x + 11, y + 8),
                (x + 8, y + 10), (x + 5, y + 8)], GOLD)
    cv.line(x + 3, y + 3, x + 1, y + 6, GOLD, 2)
    cv.line(x + 13, y + 3, x + 15, y + 6, GOLD, 2)
    cv.line(x + 8, y + 10, x + 8, y + 13, GOLD, 2)
    cv.fill_rect(x + 5, y + 13, 7, 2, GOLD)


def icon_bag(cv, x, y):
    cv.fill_rect(x + 3, y + 5, 10, 10, RED)
    cv.line(x + 6, y + 5, x + 6, y + 2, INK, 1)
    cv.line(x + 10, y + 5, x + 10, y + 2, INK, 1)
    cv.line(x + 6, y + 2, x + 10, y + 2, INK, 1)
    cv.text(x + 6, y + 8, "%", 1, CREAM)


def icon_flag(cv, x, y):
    cv.line(x + 3, y + 1, x + 3, y + 15, INK, 1)
    for r in range(3):
        for col in range(4):
            if (r + col) % 2 == 0:
                cv.fill_rect(x + 4 + col * 3, y + 2 + r * 3, 3, 3, INK)
            else:
                cv.fill_rect(x + 4 + col * 3, y + 2 + r * 3, 3, 3, CREAM)


def icon_ballot(cv, x, y):
    cv.fill_rect(x + 2, y + 7, 12, 8, NAVY)
    cv.fill_rect(x + 2, y + 7, 12, 2, BLUE)
    cv.line(x + 5, y + 3, x + 8, y + 6, RED, 2)
    cv.line(x + 8, y + 6, x + 13, y + 0, RED, 2)


def icon_crown(cv, x, y):
    cv.polygon([(x + 2, y + 12), (x + 2, y + 4), (x + 6, y + 8),
                (x + 8, y + 2), (x + 10, y + 8), (x + 14, y + 4),
                (x + 14, y + 12)], GOLD)


ICONS = {
    "ball": icon_ball, "basket": icon_basket, "chess": icon_chess,
    "ship": icon_ship, "flame": icon_flame, "gavel": icon_gavel,
    "drone": icon_drone, "trophy": icon_trophy, "bag": icon_bag,
    "flag": icon_flag, "ballot": icon_ballot, "crown": icon_crown,
}


# ---------------------------------------------------------------- heroes
def hero_kuwait(cv, x, y, w, h):
    cv.fill_rect(x, y, w, h, DARKSKY)
    for sx, sy in [(12, 8), (40, 20), (90, 6), (200, 12), (250, 22),
                   (300, 8), (160, 16), (280, 30)]:
        cv.set(x + sx, y + sy, CREAM)
        cv.set(x + sx + 1, y + sy, CREAM)
    # ground + air-defence building
    cv.fill_rect(x, y + h - 14, w, 14, (16, 26, 38))
    cv.fill_rect(x + 18, y + h - 42, 74, 28, (90, 96, 104))
    cv.fill_rect(x + 18, y + h - 48, 74, 6, (70, 76, 84))
    for wx in range(26, 86, 12):
        cv.fill_rect(x + wx, y + h - 36, 6, 6, GOLD)
    cv.line(x + 55, y + h - 48, x + 55, y + h - 62, INK, 2)
    cv.circle(x + 55, y + h - 64, 3, RED)
    # explosion starburst over the roof
    ex, ey = x + 120, y + h - 52
    cv.polygon([(ex, ey - 16), (ex + 5, ey - 5), (ex + 16, ey - 8),
                (ex + 8, ey + 2), (ex + 14, ey + 12), (ex + 3, ey + 8),
                (ex, ey + 18), (ex - 3, ey + 8), (ex - 14, ey + 12),
                (ex - 8, ey + 2), (ex - 16, ey - 8), (ex - 5, ey - 5)],
               ORANGE)
    cv.circle(ex, ey, 6, GOLD)
    cv.circle(ex - 22, ey - 10, 5, (120, 120, 120))
    cv.circle(ex - 30, ey - 16, 4, (150, 150, 150))
    # drone above
    dx, dy = x + 215, y + 22
    cv.fill_rect(dx, dy + 4, 34, 8, INK)
    cv.line(dx - 8, dy, dx, dy + 6, INK, 2)
    cv.line(dx + 34, dy + 6, dx + 42, dy, INK, 2)
    cv.line(dx - 8, dy + 14, dx, dy + 8, INK, 2)
    cv.line(dx + 34, dy + 8, dx + 42, dy + 14, INK, 2)
    cv.hline(dx - 14, dy - 2, 22, CREAM, 2)
    cv.hline(dx + 26, dy - 2, 22, CREAM, 2)
    cv.hline(dx - 14, dy + 16, 22, CREAM, 2)
    cv.hline(dx + 26, dy + 16, 22, CREAM, 2)
    cv.circle(dx + 17, dy + 8, 3, RED)
    cv.line(dx + 10, dy + 14, dx + 24, dy + 14, RED, 2)


def hero_ecb(cv, x, y, w, h):
    cv.fill_rect(x, y, w, h, SKY)
    # stars of europe, arc above the bank pediment
    for i in range(7):
        ang = math.pi * (1.15 + 0.7 * i / 6)
        sx = int(x + 159 + 58 * math.cos(ang))
        sy = int(y + 34 + 30 * math.sin(ang))
        cv.circle(sx, sy, 2, GOLD)
    # bank building
    bx = x + 46
    cv.polygon([(bx, y + 34), (bx + 115, y + 34), (bx + 57, y + 14)], NAVY)
    cv.circle(bx + 57, y + 26, 5, GOLD)
    cv.fill_rect(bx, y + 34, 115, 6, NAVY)
    for i in range(4):
        cx = bx + 12 + i * 30
        cv.fill_rect(cx, y + 40, 10, 26, CREAM)
        cv.rect(cx, y + 40, 10, 26, NAVY, 1)
    cv.fill_rect(bx, y + 66, 115, 4, NAVY)
    cv.fill_rect(bx - 8, y + 70, 131, 3, GREY)
    cv.fill_rect(bx - 14, y + 73, 143, 3, GREY)
    # euro sign, drawn as a ring with two bars
    ex, ey = x + w - 52, y + 18
    cv.circle(ex, ey, 12, GOLD, filled=False)
    cv.circle(ex, ey, 12, GOLD, filled=False)
    cv.hline(ex - 12, ey - 3, 20, GOLD, 2)
    cv.hline(ex - 12, ey + 3, 20, GOLD, 2)


def hero_gdp(cv, x, y, w, h):
    cv.fill_rect(x, y, w, h, CREAM)
    # axes and bars
    ox, oy = x + 30, y + h - 16
    cv.line(ox, y + 8, ox, oy, INK, 2)
    cv.line(ox, oy, x + w - 30, oy, INK, 2)
    bars = [(44, 22, BLUE), (84, 34, BLUE), (124, 28, BLUE), (164, 52, RED)]
    for bx, bh, col in bars:
        cv.fill_rect(x + bx, oy - bh, 28, bh, col)
    cv.text(x + 228, y + 24, "4.3%", 1, RED)
    cv.line(ox + 6, oy - 18, x + w - 40, oy - 58, RED, 2)
    # magnifying glass over the red bar
    mx, my = x + 178, y + 18
    cv.circle(mx, my, 13, CREAM)
    cv.circle(mx, my, 15, INK, filled=False)
    cv.circle(mx, my, 15, INK, filled=False)
    cv.line(mx + 10, my + 10, mx + 24, my + 24, INK, 3)
    cv.text(mx - 5, my - 7, "?", 2, RED)


# ---------------------------------------------------------------- data
# 36 stories, 7 regions. Heroes repeat here: they count inside the
# region totals (EUROPE 6, MIDDLE EAST 5, ASIA-PACIFIC 5, AMERICAS 9,
# AFRICA 5, OCEANIA 2, WORLD 4). Headlines are one line at scale 2 in a
# 484 px column (40 chars max; 38 with a 16 px icon).
REGIONS = [
    ("EUROPE - 6 STORIES", [
        ("ECB CHIEF: SPAIN'S DE COS TO LEAD", None),
        ("ROMANIA CHARGES SIMION OVER POLLS", None),
        ("EUROPA LEAGUE: BOURNEMOUTH PERFECT", "ball"),
        ("SPAIN VOTES SUNDAY, RIGHT AHEAD", "ballot"),
        ("GERMANY HELD 2 OVER SYNAGOGUE PLOT", "gavel"),
        ("RUSSIA HITS 2 GRAIN SHIPS OFF ODESA", "ship"),
    ]),
    ("MIDDLE EAST - 5 STORIES", [
        ("DRONE ATTACK ON KUWAIT KILLS 2", "drone"),
        ("ISRAEL KILLS HAMAS OFFICIAL ABU NADA", None),
        ("KATZ: 1M GAZANS MAY BE EVACUATED", None),
        ("ARAGHCHI: ISRAEL TRICKS US INTO WAR", None),
        ("JAZAN REFINERY HIT: 1 WORKER KILLED", "flame"),
    ]),
    ("ASIA-PACIFIC - 5 STORIES", [
        ("CHESS: GUKESH-SINDAROV DRAW 1.5-1.5", "chess"),
        ("KIM VOWS MORE NUCLEAR WEAPONS", None),
        ("JAPAN PROTESTS NEW US TARIFFS", None),
        ("SINNER OUT OF AUSTRALIAN OPEN", None),
        ("SAUDI ARABIA BEATS CHINA IN QUALIFIER", "trophy"),
    ]),
    ("AMERICAS - 9 STORIES", [
        ("TRUMP DEMANDS PROBE OF 'FAKE' GDP", None),
        ("TRUMP'S THANKSGIVING MESSAGE LASHES OUT", None),
        ("US, QATAR TO HELP VENEZUELA PAY DEBTS", None),
        ("NFL: EAGLES 39-38, BILLS 13-10", "ball"),
        ("US ARMY BLOWS UP 5 TONS OF LEAD AZIDE", None),
        ("BLACK FRIDAY: 126M SHOPPERS EXPECTED", "bag"),
        ("FIBA: CANADA, USA CAN CLINCH SPOTS", "basket"),
        ("MISS UNIVERSE: PUERTO RICO'S BARRETO", "crown"),
        ("PIG-KIDNEY PATIENT: 1 YEAR OFF DIALYSIS", None),
    ]),
    ("AFRICA - 5 STORIES", [
        ("GUINEA-BISSAU DELAYS VOTE TO 2028", None),
        ("CAIRO TANKER FIRE: 31 DEAD", "flame"),
        ("AU BACKS ETHIOPIA SUDAN PLAN; KHARTOUM NO", None),
        ("UN STEPS UP PROTECTION IN EBOLA ITURI", None),
        ("EL-SISI MEETS QATAR'S EMIR IN CAIRO", None),
    ]),
    ("OCEANIA - 2 STORIES", [
        ("SENATOR BLYTH DEFECTS TO ONE NATION", "ballot"),
        ("AUSTRALIA PASSES 20% GAS RESERVE LAW", None),
    ]),
    ("WORLD - 4 STORIES", [
        ("ASIA SCRAMBLES AS NEW US TARIFFS BITE", None),
        ("AIRLINES STRAINED BY FUEL PRICE SHOCK", None),
        ("QATAR GP: ANTONELLI FASTEST, 1:23.077", "flag"),
        ("OPEC+ TO MEET SUNDAY ON 2027 OUTPUT", None),
    ]),
]

# Column A: EUROPE, MIDDLE EAST, OCEANIA, WORLD (17 items, 4 headers)
# Column B: ASIA-PACIFIC, AMERICAS, AFRICA (19 items, 3 headers)
COL_A = [REGIONS[0], REGIONS[1], REGIONS[5], REGIONS[6]]
COL_B = [REGIONS[2], REGIONS[3], REGIONS[4]]

HEROES = [
    ("TOP STORY 1 - KUWAIT", hero_kuwait,
     ["DRONE ATTACK ON KUWAIT", "KILLS 2 ITALIANS"],
     ["ITALY, KUWAIT BLAME IRAN;",
      "TEHRAN DENIES IT, CALLS",
      "IT A FALSE FLAG. KUWAIT",
      "SUMMONS IRAN ENVOY FRIDAY."]),
    ("TOP STORY 2 - BRUSSELS", hero_ecb,
     ["EUROZONE PICKS SPAIN'S", "DE COS AS NEXT ECB CHIEF"],
     ["FIRST SPANIARD TO LEAD",
      "THE BANK; TAKES OVER FROM",
      "LAGARDE IN FEBRUARY."]),
    ("TOP STORY 3 - WASHINGTON", hero_gdp,
     ["TRUMP DEMANDS PROBE", "OF 'FAKE' GDP DATA"],
     ["PRESIDENT CALLS Q3 GROWTH",
      "FIGURES FALSE AND TIMED",
      "BEFORE THE MIDTERMS."]),
]


def draw_regions(cv, x, y, w, col):
    yy = y
    for title, items in col:
        cv.text(x, yy, title, 2, RED)
        cv.hline(x, yy + 16, w, RED, 2)
        yy += 20
        for headline, icon in items:
            tx = x
            if icon:
                ICONS[icon](cv, x, yy - 2)
                tx = x + 20
            cv.text(tx, yy, headline, 2, INK)
            yy += 15
        yy += 6
    return yy


def draw_map(cv, x, y, w, h):
    cv.fill_rect(x, y, w, h, (198, 222, 235))
    cv.text(x + 8, y + 6, "THE WORLD, AT A GLANCE", 2, NAVY)
    land = (222, 205, 160)
    # schematic continents (very rough, hand-placed polygons)
    cv.polygon([(x + 20, y + 34), (x + 60, y + 28), (x + 120, y + 30),
                (x + 150, y + 40), (x + 130, y + 52), (x + 90, y + 58),
                (x + 50, y + 56), (x + 22, y + 46)], land)          # N America
    cv.polygon([(x + 130, y + 62), (x + 155, y + 60), (x + 165, y + 78),
                (x + 150, y + 96), (x + 136, y + 84)], land)         # S America
    cv.polygon([(x + 300, y + 30), (x + 330, y + 26), (x + 345, y + 38),
                (x + 330, y + 50), (x + 305, y + 46)], land)         # Europe
    cv.polygon([(x + 300, y + 52), (x + 335, y + 50), (x + 350, y + 66),
                (x + 340, y + 88), (x + 315, y + 92), (x + 300, y + 70)],
               land)                                                  # Africa
    cv.polygon([(x + 360, y + 28), (x + 440, y + 24), (x + 520, y + 30),
                (x + 540, y + 48), (x + 500, y + 62), (x + 430, y + 60),
                (x + 380, y + 52), (x + 355, y + 42)], land)         # Asia
    cv.polygon([(x + 520, y + 78), (x + 555, y + 74), (x + 565, y + 86),
                (x + 540, y + 94), (x + 522, y + 88)], land)         # Oceania
    pins = [
        (322, 38, "BRUSSELS"), (392, 46, "KUWAIT"), (96, 44, "WASHINGTON"),
        (372, 52, "GAZA"), (525, 36, "TOKYO"), (548, 84, "CANBERRA"),
        (410, 56, "DOHA"),
    ]
    for px, py, label in pins:
        cv.circle(x + px, y + py, 4, RED)
        cv.circle(x + px, y + py, 4, INK, filled=False)
    cv.text(x + 398, y + 40, "KUWAIT", 1, RED)
    cv.text(x + 300, y + 18, "BRUSSELS", 1, INK)
    cv.text(x + 20, y + 62, "WASHINGTON", 1, INK)
    cv.text(x + 416, y + 52, "DOHA", 1, INK)
    cv.text(x + 516, y + 22, "TOKYO", 1, INK)
    cv.text(x + 500, y + 100, "CANBERRA", 1, INK)


def draw_date_check(cv, x, y, w, h):
    cv.rect(x, y, w, h, RED, 2)
    cv.text(x + 10, y + 6, "DATE CHECK", 2, RED)
    cv.hline(x + 10, y + 24, w - 20, RED, 1)
    lines = [
        "EVERY STORY FIRST REPORTED ON",
        "FRI 27 NOV 2026, IN SOME TIME",
        "ZONE. GAZA: KHALED ABU NADA,",
        "NOT ABU AL-OUF. JAZAN, NOT",
        "JEDDAH. KUWAIT BLAME IS A",
        "CLAIM; TEHRAN DENIES IT.",
    ]
    yy = y + 28
    for ln in lines:
        cv.text(x + 10, yy, ln, 2, INK)
        yy += 15


def draw_page():
    cv = Canvas(W, H, PAPER)
    # frame
    cv.rect(6, 6, W - 12, H - 12, INK, 2)

    # ---- masthead
    cv.text_c(W // 2, 22, "THE WORLD IN ONE DAY", 5, INK)
    cv.text_c(W // 2, 66, "FRIDAY 27 NOVEMBER 2026", 3, RED)
    cv.text_c(W // 2, 94, "36 STORIES  -  7 REGIONS  -  ONE DAY, THE WHOLE WORLD",
              2, INK)
    cv.hline(16, 118, W - 32, INK, 3)
    cv.hline(16, 123, W - 32, INK, 1)

    # ---- heroes
    hy = 132
    hh = 196
    for i, (tag, draw_fn, head, sub) in enumerate(HEROES):
        hx = 16 + i * 334
        cv.rect(hx, hy, 322, hh, INK, 2)
        cv.fill_rect(hx + 2, hy + 2, 318, 22, RED if i == 0 else NAVY)
        cv.text(hx + 10, hy + 5, tag, 2, CREAM)
        draw_fn(cv, hx + 2, hy + 26, 318, 74)
        yy = hy + 102
        for ln in head:
            cv.text(hx + 10, yy, ln, 2, INK)
            yy += 14
        yy += 1
        for ln in sub:
            cv.text(hx + 10, yy, ln, 2, GREY)
            yy += 15

    # ---- day in numbers
    ny = 338
    cv.fill_rect(16, ny, W - 32, 44, NAVY)
    cv.text_c(W // 2, ny + 5,
              "DAY IN NUMBERS:  36 STORIES  -  7 REGIONS  -  2 KILLED IN KUWAIT",
              2, CREAM)
    cv.text_c(W // 2, ny + 24,
              "39-35 BEARS WIN  -  39-38 EAGLES WIN  -  13-10 BILLS WIN  -  31 DEAD IN CAIRO",
              2, GOLD)

    # ---- timeline
    ty = 392
    cv.text(16, ty, "THE DAY, IN ORDER", 2, RED)
    cv.hline(16, ty + 16, W - 32, RED, 2)
    tl = [
        "10:41 COLOGNE ARRESTS  -  11:22 ABU NADA KILLED  -  11:30 ODESA SHIPS HIT",
        "12:30 SIMION CHARGED  -  15:30 KUWAIT DRONE, TRUMP PROBE  -  16:14 ECB CHIEF",
        "17:13 GUINEA-BISSAU DELAY - 19:30 VENEZUELA LOANS - NIGHT: 3 NFL WINS",
    ]
    yy = ty + 22
    for ln in tl:
        cv.text(16, yy, ln, 2, INK)
        yy += 14

    # ---- regions
    ry = 460
    end_a = draw_regions(cv, 16, ry, 484, COL_A)
    end_b = draw_regions(cv, 524, ry, 484, COL_B)
    assert end_a <= 840 and end_b <= 840, (end_a, end_b)

    # ---- map + date check
    my = 840
    draw_map(cv, 16, my, 580, 120)
    draw_date_check(cv, 608, my, 400, 120)

    # ---- footer
    fy = 968
    cv.hline(16, fy, W - 32, INK, 2)
    cv.text_c(W // 2, fy + 8,
              "SOURCES: REUTERS - AP - BBC - AL JAZEERA - CNN - FT - UN NEWS",
              2, INK)
    cv.text_c(W // 2, fy + 24,
              "GUARDIAN AUSTRALIA - UEFA - FIBA - CHESS.COM - DRAWN IN CODE, NO PHOTOS",
              2, INK)
    return cv


# ---------------------------------------------------------------- PNG
def chunk(typ, data):
    c = struct.pack(">I", len(data)) + typ + data
    c += struct.pack(">I", zlib.crc32(typ + data) & 0xFFFFFFFF)
    return c


def write_png(path, cv):
    raw = bytearray()
    for y in range(cv.h):
        raw.append(0)
        raw.extend(cv.px[y * cv.w * 3:(y + 1) * cv.w * 3])
    ihdr = struct.pack(">IIBBBBB", cv.w, cv.h, 8, 2, 0, 0, 0)
    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", ihdr)
    png += chunk(b"IDAT", zlib.compress(bytes(raw), 9))
    png += chunk(b"IEND", b"")
    with open(path, "wb") as f:
        f.write(png)
    return png


def main():
    outdir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "out"
    os.makedirs(outdir, exist_ok=True)
    cv = draw_page()
    path = os.path.join(outdir, "entry.png")
    png = write_png(path, cv)
    print("wrote %s (%d bytes) sha256=%s"
          % (path, len(png), hashlib.sha256(png).hexdigest()))


if __name__ == "__main__":
    main()
