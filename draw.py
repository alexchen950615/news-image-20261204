#!/usr/bin/env python3
"""Draw the 4 December 2026 world-news front page as a 1024x1024 PNG.

Pure Python standard library only: a small raster canvas, a hand-made
5x7 bitmap font, and a hand-rolled PNG encoder (zlib + struct).

The seven stories below were each checked against wire reporting
(Reuters, AP, KCNA, AFP) as events of Friday 4 December 2026:
  - Kyiv marks a day of mourning for the 13 killed in the 2-3 Dec strikes
  - ex-NSA chief John Bolton is sentenced in Maryland (prosecutors: 5 years)
  - Kim Jong Un returns home at dawn after his first state visit to China
  - a nationwide general strike halts Italy's trains, planes and schools
  - the US November jobs report is due (payrolls seen +90,000, jobless 4.1%)
  - France and Britain host 40 nations in Paris on Russia's shadow fleet
  - Venezuela's Edmundo Gonzalez returns after 817 days in exile
"""

import hashlib
import os
import struct
import zlib

W, H = 1024, 1024

# --- palette ---------------------------------------------------------------
PAPER = (246, 241, 231)
WHITE = (255, 255, 255)
INK = (26, 26, 26)
NAVY = (20, 33, 61)
GOLD = (201, 162, 39)
MUTED = (110, 105, 95)
UA_BLUE = (0, 87, 183)
UA_YELLOW = (255, 215, 0)
RED = (127, 29, 29)
CRIMSON = (146, 32, 40)
GREEN = (22, 101, 52)
SLATE = (30, 58, 95)
TEAL = (15, 118, 110)
RUST = (154, 52, 18)

# --- 5x7 bitmap font (uppercase, digits, punctuation) ----------------------
FONT = {
    "A": (".###.", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"),
    "B": ("####.", "#...#", "#...#", "####.", "#...#", "#...#", "####."),
    "C": (".###.", "#...#", "#....", "#....", "#....", "#...#", ".###."),
    "D": ("####.", "#...#", "#...#", "#...#", "#...#", "#...#", "####."),
    "E": ("#####", "#....", "#....", "####.", "#....", "#....", "#####"),
    "F": ("#####", "#....", "#....", "####.", "#....", "#....", "#...."),
    "G": (".###.", "#...#", "#....", "#.###", "#...#", "#...#", ".####"),
    "H": ("#...#", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"),
    "I": (".###.", "..#..", "..#..", "..#..", "..#..", "..#..", ".###."),
    "J": ("..###", "...#.", "...#.", "...#.", "...#.", "#..#.", ".##.."),
    "K": ("#...#", "#..#.", "#.#..", "##...", "#.#..", "#..#.", "#...#"),
    "L": ("#....", "#....", "#....", "#....", "#....", "#....", "#####"),
    "M": ("#...#", "##.##", "#.#.#", "#.#.#", "#...#", "#...#", "#...#"),
    "N": ("#...#", "##..#", "#.#.#", "#..##", "#...#", "#...#", "#...#"),
    "O": (".###.", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."),
    "P": ("####.", "#...#", "#...#", "####.", "#....", "#....", "#...."),
    "Q": (".###.", "#...#", "#...#", "#...#", "#.#.#", "#..#.", ".##.#"),
    "R": ("####.", "#...#", "#...#", "####.", "#.#..", "#..#.", "#...#"),
    "S": (".####", "#....", "#....", ".###.", "....#", "....#", "####."),
    "T": ("#####", "..#..", "..#..", "..#..", "..#..", "..#..", "..#.."),
    "U": ("#...#", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."),
    "V": ("#...#", "#...#", "#...#", "#...#", "#...#", ".#.#.", "..#.."),
    "W": ("#...#", "#...#", "#...#", "#.#.#", "#.#.#", "##.##", "#...#"),
    "X": ("#...#", "#...#", ".#.#.", "..#..", ".#.#.", "#...#", "#...#"),
    "Y": ("#...#", "#...#", ".#.#.", "..#..", "..#..", "..#..", "..#.."),
    "Z": ("#####", "....#", "...#.", "..#..", ".#...", "#....", "#####"),
    "0": (".###.", "#...#", "#..##", "#.#.#", "##..#", "#...#", ".###."),
    "1": ("..#..", ".##..", "..#..", "..#..", "..#..", "..#..", ".###."),
    "2": (".###.", "#...#", "....#", "...#.", "..#..", ".#...", "#####"),
    "3": ("#####", "...#.", "..#..", "...#.", "....#", "#...#", ".###."),
    "4": ("...#.", "..##.", ".#.#.", "#..#.", "#####", "...#.", "...#."),
    "5": ("#####", "#....", "####.", "....#", "....#", "#...#", ".###."),
    "6": ("..##.", ".#...", "#....", "####.", "#...#", "#...#", ".###."),
    "7": ("#####", "....#", "...#.", "..#..", ".#...", ".#...", ".#..."),
    "8": (".###.", "#...#", "#...#", ".###.", "#...#", "#...#", ".###."),
    "9": (".###.", "#...#", "#...#", ".####", "....#", "...#.", ".##.."),
    " ": (".....", ".....", ".....", ".....", ".....", ".....", "....."),
    ".": (".....", ".....", ".....", ".....", ".....", ".##..", ".##.."),
    ",": (".....", ".....", ".....", ".....", ".##..", ".##..", ".#..."),
    ":": (".....", ".##..", ".##..", ".....", ".##..", ".##..", "....."),
    ";": (".....", ".##..", ".##..", ".....", ".##..", ".##..", ".#..."),
    "-": (".....", ".....", ".....", ".###.", ".....", ".....", "....."),
    "'": ("..#..", "..#..", ".#...", ".....", ".....", ".....", "....."),
    "!": ("..#..", "..#..", "..#..", "..#..", "..#..", ".....", "..#.."),
    "?": (".###.", "#...#", "....#", "...#.", "..#..", ".....", "..#.."),
    "/": ("....#", "...#.", "...#.", "..#..", "..#..", ".#...", "#...."),
    "(": ("...#.", "..#..", ".#...", ".#...", ".#...", "..#..", "...#."),
    ")": (".#...", "..#..", "...#.", "...#.", "...#.", "..#..", ".#..."),
    "&": (".##..", "#..#.", "#.#..", ".#...", "#.#.#", "#..#.", ".##.#"),
    "%": ("##..#", "##.#.", "...#.", "..#..", ".#...", "#.##.", "#..##"),
    "+": (".....", "..#..", "..#..", "#####", "..#..", "..#..", "....."),
    "=": (".....", ".....", "#####", ".....", "#####", ".....", "....."),
    '"': (".#.#.", ".#.#.", ".....", ".....", ".....", ".....", "....."),
    "#": (".#.#.", ".#.#.", "#####", ".#.#.", "#####", ".#.#.", ".#.#."),
    "@": (".###.", "#...#", "#.###", "#.#.#", "#.###", "#....", ".###."),
    "*": (".....", "#.#.#", ".###.", "#####", ".###.", "#.#.#", "....."),
}


# --- canvas -----------------------------------------------------------------
def new_canvas():
    return bytearray(bytes(PAPER) * (W * H))


def fill_rect(px, x, y, w, h, color):
    x0 = max(0, x)
    y0 = max(0, y)
    x1 = min(W, x + w)
    y1 = min(H, y + h)
    if x1 <= x0 or y1 <= y0:
        return
    r, g, b = color
    row = bytes((r, g, b)) * (x1 - x0)
    for yy in range(y0, y1):
        off = (yy * W + x0) * 3
        px[off:off + len(row)] = row


def fill_poly(px, pts, color):
    ys = [p[1] for p in pts]
    n = len(pts)
    for y in range(min(ys), max(ys) + 1):
        xs = []
        for i in range(n):
            x1, y1 = pts[i]
            x2, y2 = pts[(i + 1) % n]
            if (y1 <= y < y2) or (y2 <= y < y1):
                xs.append(x1 + (y - y1) * (x2 - x1) / (y2 - y1))
        xs.sort()
        for i in range(0, len(xs) - 1, 2):
            x0 = int(xs[i] + 0.5)
            x1 = int(xs[i + 1] + 0.5)
            fill_rect(px, x0, y, x1 - x0, 1, color)


def fill_circle(px, cx, cy, r, color):
    for dy in range(-r, r + 1):
        dx = int((r * r - dy * dy) ** 0.5)
        fill_rect(px, cx - dx, cy + dy, 2 * dx + 1, 1, color)


def text_width(s, scale):
    return max(0, len(s) * 6 * scale - scale)


def draw_text(px, x, y, s, scale, color):
    cx = x
    for ch in s:
        g = FONT.get(ch, FONT[" "])
        for r in range(7):
            row = g[r]
            for c in range(5):
                if row[c] == "#":
                    fill_rect(px, cx + c * scale, y + r * scale, scale, scale, color)
        cx += 6 * scale


def draw_text_centred(px, x, y, w, s, scale, color):
    draw_text(px, x + (w - text_width(s, scale)) // 2, y, s, scale, color)


def wrap_text(s, scale, max_w):
    lines = []
    cur = ""
    for word in s.split(" "):
        trial = (cur + " " + word).strip()
        if text_width(trial, scale) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


# --- pictograms (one per tile, drawn in the tile's colour) ------------------
def icon_scales(px, cx, cy, color):
    # scales of justice: centre pole, crossbar, two hanging pans, base
    fill_rect(px, cx - 2, cy - 24, 4, 56, color)
    fill_rect(px, cx - 34, cy - 24, 68, 4, color)
    fill_poly(px, [(cx - 34, cy - 20), (cx - 18, cy - 20), (cx - 26, cy - 2)], color)
    fill_poly(px, [(cx + 18, cy - 20), (cx + 34, cy - 20), (cx + 26, cy - 2)], color)
    fill_rect(px, cx - 16, cy + 32, 32, 4, color)


def icon_train(px, cx, cy, color):
    fill_rect(px, cx - 46, cy - 18, 92, 40, color)
    for dx in (-38, -9, 20):
        fill_rect(px, cx + dx, cy - 10, 18, 14, WHITE)
    fill_circle(px, cx - 24, cy + 28, 7, color)
    fill_circle(px, cx + 24, cy + 28, 7, color)
    fill_rect(px, cx - 54, cy + 38, 108, 4, color)


def icon_picket(px, cx, cy, color):
    fill_rect(px, cx - 2, cy - 6, 4, 52, color)
    fill_rect(px, cx - 40, cy - 34, 80, 32, color)
    for i in range(3):
        fill_rect(px, cx - 30, cy - 26 + i * 9, 60, 4, WHITE)


def icon_bars(px, cx, cy, color):
    for dx, h in ((-40, 18), (-9, 34), (22, 50)):
        fill_rect(px, cx + dx, cy + 32 - h, 18, h, color)
    fill_rect(px, cx - 46, cy + 32, 92, 4, color)


def icon_ship(px, cx, cy, color):
    fill_poly(px, [(cx - 50, cy + 4), (cx + 50, cy + 4),
                   (cx + 38, cy + 28), (cx - 38, cy + 28)], color)
    fill_rect(px, cx - 14, cy - 24, 22, 28, color)
    fill_rect(px, cx + 22, cy - 28, 3, 32, color)
    fill_poly(px, [(cx + 25, cy - 28), (cx + 25, cy - 18), (cx + 39, cy - 23)], color)


def icon_house(px, cx, cy, color):
    fill_poly(px, [(cx - 46, cy + 4), (cx + 46, cy + 4), (cx, cy - 30)], color)
    fill_rect(px, cx - 34, cy + 4, 68, 42, color)
    fill_rect(px, cx - 9, cy + 20, 18, 26, PAPER)


# --- layout -----------------------------------------------------------------
TILES = [
    ("UNITED STATES", RED, icon_scales,
     "BOLTON FACES SENTENCING",
     "EX-NSA CHIEF IN COURT. 5 YEARS SOUGHT."),
    ("ASIA", CRIMSON, icon_train,
     "KIM HEADS HOME",
     "RETURNS BY ARMOURED TRAIN AFTER FIRST CHINA VISIT."),
    ("EUROPE", GREEN, icon_picket,
     "ITALY STOPS",
     "NATIONWIDE STRIKE HALTS TRAINS, PLANES, SCHOOLS."),
    ("ECONOMY", SLATE, icon_bars,
     "US JOBS DUE",
     "PAYROLLS SEEN +90,000. JOBLESS 4.1%. FED DECIDES NEXT."),
    ("EUROPE - SEA", TEAL, icon_ship,
     "PARIS TAKES ON SHADOW FLEET",
     "FRANCE AND BRITAIN HOST 40 NATIONS TO CURB 670 BLACKLISTED TANKERS."),
    ("AMERICAS", RUST, icon_house,
     "GONZALEZ COMES HOME",
     "RETURNS AFTER 817 DAYS EXILED IN SPAIN."),
]


def draw_masthead(px):
    fill_rect(px, 28, 28, 968, 122, NAVY)
    draw_text_centred(px, 28, 44, 968, "THE WORLD IN ONE DAY", 5, WHITE)
    fill_rect(px, 212, 92, 600, 3, GOLD)
    draw_text_centred(px, 28, 106, 968, "FRIDAY 4 DECEMBER 2026", 3, GOLD)


def draw_hero(px):
    fill_rect(px, 28, 166, 968, 254, WHITE)
    # Ukrainian flag band on the left
    fill_rect(px, 28, 166, 200, 127, UA_BLUE)
    fill_rect(px, 28, 293, 200, 127, UA_YELLOW)
    # thin ink frame around the hero panel
    for x, y, w, h in ((28, 166, 968, 2), (28, 418, 968, 2),
                       (28, 166, 2, 254), (994, 166, 2, 254)):
        fill_rect(px, x, y, w, h, INK)
    draw_text(px, 248, 184, "UKRAINE", 2, RED)
    draw_text(px, 248, 212, "KYIV MOURNS", 4, INK)
    draw_text(px, 248, 248, "ITS DEAD", 4, INK)
    fill_rect(px, 248, 288, 120, 4, GOLD)
    body = ("13 PEOPLE WERE KILLED IN RUSSIAN STRIKES ON 2-3 DECEMBER. "
            "THE CAPITAL MARKS A DAY OF MOURNING, WITH FLAGS AT HALF-MAST.")
    y = 306
    for line in wrap_text(body, 2, 728):
        draw_text(px, 248, y, line, 2, INK)
        y += 20
    draw_text(px, 248, 386, "REPORTED 4 DECEMBER 2026", 2, MUTED)


def draw_tile(px, x0, y0, kicker, color, icon, headline, body):
    fill_rect(px, x0, y0, 312, 256, WHITE)
    for x, y, w, h in ((x0, y0, 312, 2), (x0, y0 + 254, 312, 2),
                       (x0, y0, 2, 256), (x0 + 310, y0, 2, 256)):
        fill_rect(px, x, y, w, h, INK)
    fill_rect(px, x0 + 2, y0 + 2, 308, 42, color)
    draw_text(px, x0 + 14, y0 + 15, kicker, 2, WHITE)
    icon(px, x0 + 156, y0 + 92, color)
    y = y0 + 136
    for line in wrap_text(headline, 3, 280):
        draw_text(px, x0 + 16, y, line, 3, INK)
        y += 24
    y = y0 + 192
    for line in wrap_text(body, 2, 280)[:3]:
        draw_text(px, x0 + 16, y, line, 2, INK)
        y += 20


def draw_page(px):
    # outer border
    for x, y, w, h in ((8, 8, 1008, 3), (8, 1013, 1008, 3),
                       (8, 8, 3, 1008), (1013, 8, 3, 1008)):
        fill_rect(px, x, y, w, h, INK)
    draw_masthead(px)
    draw_hero(px)
    fill_rect(px, 28, 436, 968, 3, INK)
    for i, tile in enumerate(TILES):
        x0 = 28 + (i % 3) * 328
        y0 = 452 + (i // 3) * 272
        draw_tile(px, x0, y0, *tile)
    draw_text_centred(px, 28, 992, 968,
                      "4 DECEMBER 2026 - SEVEN STORIES, ONE DAY", 2, MUTED)


# --- PNG encoder ------------------------------------------------------------
def write_png(path, px):
    raw = b"".join(
        b"\x00" + bytes(px[y * W * 3:(y + 1) * W * 3]) for y in range(H))

    def chunk(kind, data):
        out = struct.pack(">I", len(data)) + kind + data
        return out + struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF)

    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
    png += chunk(b"IDAT", zlib.compress(raw, 9))
    png += chunk(b"IEND", b"")
    with open(path, "wb") as f:
        f.write(png)
    return len(png)


def render(path):
    px = new_canvas()
    draw_page(px)
    n = write_png(path, px)
    digest = hashlib.sha256(open(path, "rb").read()).hexdigest()
    print("wrote %s %d bytes sha256=%s" % (path, n, digest))
    return path
