#!/usr/bin/env python3
"""THE WORLD IN ONE PAGE -- Sunday 29 November 2026.

Draws a newspaper front page that sums up the world news of
Sunday 29 November 2026 and writes it to /output/entry.png.

Python 3 standard library only. No network access. The run is
fully deterministic: two runs write byte-identical files.

Run it with:
    python3 main.py
or, to choose the output folder:
    MAKEFUN_OUTPUT_DIR=out python3 main.py
"""

import math
import os
import struct
import zlib

# ------------------------------------------------------------------ canvas

WIDTH = 1024
HEIGHT = 1024

PAPER = (250, 247, 238)
INK = (22, 22, 22)
SOFT = (88, 84, 76)
RED = (172, 30, 30)
BLUE = (26, 56, 108)
GOLD = (214, 164, 32)
GREEN = (38, 110, 58)
ORANGE = (214, 106, 20)
BALL = (206, 214, 66)
SLATE = (70, 80, 100)

# ------------------------------------------------------------- bitmap font
# A small 5x7 pixel font, drawn from scratch for this page. Each
# glyph is seven rows of five cells; "#" is ink, "." is empty.

FONT = {
    "A": (".###.", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"),
    "B": ("####.", "#...#", "#...#", "####.", "#...#", "#...#", "####."),
    "C": (".####", "#....", "#....", "#....", "#....", "#....", ".####"),
    "D": ("####.", "#...#", "#...#", "#...#", "#...#", "#...#", "####."),
    "E": ("#####", "#....", "#....", "####.", "#....", "#....", "#####"),
    "F": ("#####", "#....", "#....", "####.", "#....", "#....", "#...."),
    "G": (".####", "#....", "#....", "#.###", "#...#", "#...#", ".###."),
    "H": ("#...#", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"),
    "I": ("#####", "..#..", "..#..", "..#..", "..#..", "..#..", "#####"),
    "J": ("..###", "...#.", "...#.", "...#.", "...#.", "#..#.", ".##.."),
    "K": ("#...#", "#..#.", "#.#..", "##...", "#.#..", "#..#.", "#...#"),
    "L": ("#....", "#....", "#....", "#....", "#....", "#....", "#####"),
    "M": ("#...#", "##.##", "#.#.#", "#.#.#", "#...#", "#...#", "#...#"),
    "N": ("#...#", "##..#", "##..#", "#.#.#", "#..##", "#..##", "#...#"),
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
    "3": ("####.", "....#", "....#", ".###.", "....#", "....#", "####."),
    "4": ("...#.", "..##.", ".#.#.", "#..#.", "#####", "...#.", "...#."),
    "5": ("#####", "#....", "####.", "....#", "....#", "#...#", ".###."),
    "6": (".###.", "#....", "#....", "####.", "#...#", "#...#", ".###."),
    "7": ("#####", "....#", "...#.", "...#.", "..#..", "..#..", "..#.."),
    "8": (".###.", "#...#", "#...#", ".###.", "#...#", "#...#", ".###."),
    "9": (".###.", "#...#", "#...#", ".####", "....#", "....#", ".###."),
    " ": (".....", ".....", ".....", ".....", ".....", ".....", "....."),
    ".": (".....", ".....", ".....", ".....", ".....", ".##..", ".##.."),
    ",": (".....", ".....", ".....", ".....", ".##..", ".##..", ".#..."),
    ":": (".....", ".##..", ".##..", ".....", ".##..", ".##..", "....."),
    ";": (".....", ".##..", ".##..", ".....", ".##..", ".##..", ".#..."),
    "'": ("..#..", "..#..", "..#..", ".....", ".....", ".....", "....."),
    "-": (".....", ".....", ".....", ".###.", ".....", ".....", "....."),
    "!": ("..#..", "..#..", "..#..", "..#..", "..#..", ".....", "..#.."),
    "?": (".###.", "#...#", "....#", "...#.", "..#..", ".....", "..#.."),
    "(": ("...##", "..#..", ".#...", ".#...", ".#...", "..#..", "...##"),
    ")": ("##...", "..#..", "...#.", "...#.", "...#.", "..#..", "##..."),
    "/": ("....#", "....#", "...#.", "..#..", ".#...", "#....", "#...."),
    "%": ("#...#", "#..#.", "...#.", "..#..", ".#...", "#..#.", "#...#"),
    "&": (".###.", "#...#", "#..#.", ".##..", "#.#.#", "#..#.", ".##.#"),
    "+": (".....", "..#..", "..#..", "#####", "..#..", "..#..", "....."),
    "=": (".....", ".....", "#####", ".....", "#####", ".....", "....."),
}

CHAR_W = 6  # glyph advance in font units (5 pixels + 1 gap)
CHAR_H = 7


class Page:
    """An RGB pixel buffer with tiny drawing helpers."""

    def __init__(self, width, height, background):
        self.width = width
        self.height = height
        self.buf = bytearray(width * height * 3)
        self.fill_rect(0, 0, width, height, background)

    def _clip(self, x, y, w, h):
        x0 = max(0, x)
        y0 = max(0, y)
        x1 = min(self.width, x + w)
        y1 = min(self.height, y + h)
        return x0, y0, x1, y1

    def set_pixel(self, x, y, color):
        if 0 <= x < self.width and 0 <= y < self.height:
            i = (y * self.width + x) * 3
            self.buf[i] = color[0]
            self.buf[i + 1] = color[1]
            self.buf[i + 2] = color[2]

    def fill_rect(self, x, y, w, h, color):
        x0, y0, x1, y1 = self._clip(x, y, w, h)
        if x1 <= x0 or y1 <= y0:
            return
        r, g, b = color
        for yy in range(y0, y1):
            i = (yy * self.width + x0) * 3
            for xx in range(x0, x1):
                self.buf[i] = r
                self.buf[i + 1] = g
                self.buf[i + 2] = b
                i += 3

    def rect_outline(self, x, y, w, h, color, thick=1):
        self.fill_rect(x, y, w, thick, color)
        self.fill_rect(x, y + h - thick, w, thick, color)
        self.fill_rect(x, y, thick, h, color)
        self.fill_rect(x + w - thick, y, thick, h, color)

    def h_line(self, x, y, w, color, thick=1):
        self.fill_rect(x, y, w, thick, color)

    def v_line(self, x, y, h, color, thick=1):
        self.fill_rect(x, y, thick, h, color)

    def line(self, x0, y0, x1, y1, color, width=1):
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        half = width // 2
        while True:
            self.fill_rect(x0 - half, y0 - half, width, width, color)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy

    def polyline(self, points, color, width=1):
        for a, b in zip(points, points[1:]):
            self.line(a[0], a[1], b[0], b[1], color, width)

    def fill_poly(self, points, color):
        ys = [p[1] for p in points]
        for y in range(min(ys), max(ys) + 1):
            xs = []
            n = len(points)
            for i in range(n):
                x0, y0 = points[i]
                x1, y1 = points[(i + 1) % n]
                if (y0 <= y < y1) or (y1 <= y < y0):
                    xs.append(x0 + (y - y0) * (x1 - x0) / (y1 - y0))
            xs.sort()
            for i in range(0, len(xs) - 1, 2):
                xa = int(xs[i])
                xb = int(xs[i + 1])
                self.fill_rect(xa, y, xb - xa + 1, 1, color)

    def fill_circle(self, cx, cy, r, color):
        for dy in range(-r, r + 1):
            dx = int(math.sqrt(r * r - dy * dy))
            self.fill_rect(cx - dx, cy + dy, 2 * dx + 1, 1, color)

    def circle_outline(self, cx, cy, r, color, width=1):
        steps = max(48, r * 6)
        pts = []
        for i in range(steps + 1):
            a = 2.0 * math.pi * i / steps
            pts.append((round(cx + r * math.cos(a)),
                        round(cy + r * math.sin(a))))
        self.polyline(pts, color, width)


# -------------------------------------------------------------- text drawing

def text_width(text, scale):
    return len(text) * CHAR_W * scale


def draw_text(page, x, y, text, scale=1, color=INK):
    """Draw one line of text, left aligned. Returns the end x."""
    cx = x
    for ch in text.upper():
        glyph = FONT.get(ch, FONT[" "])
        for row_i, row in enumerate(glyph):
            for col_i, cell in enumerate(row):
                if cell == "#":
                    page.fill_rect(cx + col_i * scale, y + row_i * scale,
                                   scale, scale, color)
        cx += CHAR_W * scale
    return cx


def draw_text_centered(page, cx, y, text, scale=1, color=INK):
    draw_text(page, cx - text_width(text, scale) // 2, y, text, scale, color)


def wrap_text(text, width_chars):
    lines = []
    cur = ""
    for word in text.split():
        trial = word if not cur else cur + " " + word
        if len(trial) <= width_chars:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def draw_para(page, x, y, text, scale, color, max_w, leading=None):
    """Draw wrapped text. Returns the y below the last line."""
    chars = max_w // (CHAR_W * scale)
    lh = leading if leading is not None else CHAR_H * scale + 6
    for line in wrap_text(text, chars):
        draw_text(page, x, y, line, scale, color)
        y += lh
    return y


def draw_headline(page, x, y, lines, scale, color=INK):
    lh = CHAR_H * scale + 4
    for line in lines:
        draw_text(page, x, y, line, scale, color)
        y += lh
    return y


# -------------------------------------------------------------- illustrations

def draw_ballot_box(page, x, y):
    """A ballot paper dropping into a ballot box in Spain's colours."""
    # Ballot paper, tilted, with a tick and ruled lines.
    sheet = [(x + 45, y + 55), (x + 175, y + 40),
             (x + 190, y + 90), (x + 60, y + 105)]
    page.fill_poly(sheet, (255, 255, 255))
    page.polyline(sheet + [sheet[0]], INK, 2)
    page.line(x + 95, y + 72, x + 112, y + 92, GREEN, 3)
    page.line(x + 112, y + 92, x + 152, y + 52, GREEN, 3)
    page.h_line(x + 78, y + 78, 46, SOFT, 1)
    page.h_line(x + 122, y + 84, 40, SOFT, 1)
    # Slot on top of the box.
    page.fill_rect(x + 30, y + 102, 200, 10, INK)
    # Box body: red, with a yellow band like the Spanish flag.
    page.fill_rect(x, y + 112, 260, 120, RED)
    page.fill_rect(x, y + 152, 260, 40, GOLD)
    page.rect_outline(x, y + 112, 260, 120, INK, 2)


def draw_seismograph(page, x, y, w, h):
    """A white panel with a shaking seismograph trace and flames."""
    page.fill_rect(x, y, w, h, (255, 255, 255))
    page.rect_outline(x, y, w, h, INK, 2)
    mid = y + h // 2
    pts = [(x + 10, mid), (x + 36, mid), (x + 46, mid - 16),
           (x + 56, mid + 16), (x + 66, mid - 12), (x + 78, mid + 12),
           (x + 90, mid - 6), (x + 104, mid + 8), (x + 116, mid - 22),
           (x + 130, mid + 22), (x + 144, mid - 8), (x + 158, mid + 10),
           (x + 172, mid - 2), (x + 186, mid + 6), (x + 206, mid),
           (x + 226, mid), (x + 246, mid), (x + 266, mid),
           (x + w - 10, mid)]
    page.polyline(pts, INK, 2)


def draw_flame(page, x, y, w, h):
    """A flickering flame: a tall outer tongue with a notch."""
    outer = [(x, y + h),
             (x + w // 6, y + 3 * h // 5),
             (x + w // 3, y + 3 * h // 4),
             (x + 2 * w // 5, y + h // 4),
             (x + w // 2, y + h // 2),
             (x + 3 * w // 5, y),
             (x + 3 * w // 4, y + h // 2),
             (x + 5 * w // 6, y + 3 * h // 4),
             (x + w, y + h)]
    page.fill_poly(outer, ORANGE)
    inner = [(x + w // 3, y + h),
             (x + w // 2, y + h // 2),
             (x + 2 * w // 3, y + h)]
    page.fill_poly(inner, GOLD)


def draw_checked_ballot(page, x, y, w, h):
    page.fill_rect(x, y, w, h, (255, 255, 255))
    page.rect_outline(x, y, w, h, INK, 2)
    page.line(x + 26, y + 30, x + 48, y + 52, GREEN, 4)
    page.line(x + 48, y + 52, x + 108, y + 12, GREEN, 4)
    page.h_line(x + 122, y + 24, 70, SOFT, 2)
    page.h_line(x + 122, y + 38, 52, SOFT, 2)


def draw_tennis_ball(page, cx, cy, r):
    page.fill_circle(cx, cy, r, BALL)
    page.circle_outline(cx, cy, r, INK, 2)
    page.polyline([(cx - r + 2, cy - 10), (cx - 14, cy), (cx - r + 2, cy + 10)],
                  (255, 255, 255), 2)
    page.polyline([(cx + r - 2, cy - 10), (cx + 14, cy), (cx + r - 2, cy + 10)],
                  (255, 255, 255), 2)


def draw_schoolhouse(page, cx, y):
    page.fill_poly([(cx - 75, y + 33), (cx, y), (cx + 75, y + 33)], RED)
    page.fill_rect(cx - 65, y + 33, 130, 38, SLATE)
    page.rect_outline(cx - 65, y + 33, 130, 38, INK, 2)
    page.fill_rect(cx - 13, y + 50, 26, 21, PAPER)
    page.fill_rect(cx - 50, y + 43, 18, 14, PAPER)
    page.fill_rect(cx + 32, y + 43, 18, 14, PAPER)


def draw_parliament(page, cx, y):
    page.fill_poly([(cx - 75, y + 26), (cx, y), (cx + 75, y + 26)], INK)
    for dx in (-47, -6, 35):
        page.fill_rect(cx + dx, y + 26, 12, 30, INK)
    page.fill_rect(cx - 75, y + 56, 150, 14, INK)


# ------------------------------------------------------------------- layout

def build_page():
    page = Page(WIDTH, HEIGHT, PAPER)

    # Double border frame.
    page.rect_outline(14, 14, 996, 996, INK, 3)
    page.rect_outline(22, 22, 980, 980, INK, 1)

    # Masthead.
    draw_text_centered(page, WIDTH // 2, 44, "THE WORLD IN ONE PAGE", 6, INK)
    draw_text_centered(page, WIDTH // 2, 98, "SUNDAY 29 NOVEMBER 2026", 2, RED)
    page.h_line(30, 122, 964, INK, 2)
    page.h_line(30, 126, 964, INK, 1)

    # ---- Lead story: Spain votes.
    draw_text(page, 34, 140, "LEAD STORY - MADRID", 1, RED)
    draw_headline(page, 34, 160, ["SPAIN VOTES IN", "SNAP ELECTION"], 4, INK)
    draw_para(page, 34, 236,
              "38.7 MILLION VOTERS ELECT 350 SEATS IN CONGRESS AS POLLS "
              "RUN FROM 09:00 TO 20:00 CET IN A SNAP VOTE CALLED MONTHS "
              "EARLY.",
              2, INK, 560)
    draw_text(page, 34, 304, "THE RESULT WILL DECIDE SPAIN'S NEXT", 2, INK)
    draw_text(page, 34, 326, "GOVERNMENT.", 2, INK)
    draw_ballot_box(page, 700, 150)
    draw_text_centered(page, 830, 390, "MADRID", 1, SOFT)

    page.h_line(30, 412, 964, INK, 2)

    # ---- Row two, left: Los Angeles quake.
    draw_text(page, 34, 428, "UNITED STATES - CALIFORNIA", 1, RED)
    draw_headline(page, 34, 448, ["QUAKE RATTLES", "LOS ANGELES"], 3, INK)
    draw_para(page, 34, 505,
              "A MAGNITUDE 5.0 QUAKE STRUCK OFF MANHATTAN BEACH. FLAMES "
              "WERE SEEN AT THE CHEVRON REFINERY AS CREWS RESPONDED.",
              2, INK, 460)
    draw_seismograph(page, 34, 580, 300, 64)
    draw_flame(page, 360, 580, 110, 64)
    draw_text(page, 360, 650, "EL SEGUNDO", 1, SOFT)

    page.v_line(512, 424, 232, INK, 1)

    # ---- Row two, right: Taiwan.
    draw_text(page, 530, 428, "TAIWAN", 1, RED)
    draw_headline(page, 530, 448, ["TAIWAN BACKS", "NUCLEAR RESTART"], 3, INK)
    draw_para(page, 530, 505,
              "THE OPPOSITION KMT SWEPT LOCAL ELECTIONS, AND VOTERS "
              "BACKED RESTARTING NUCLEAR POWER BY 62% IN A REFERENDUM.",
              2, INK, 460)
    draw_checked_ballot(page, 530, 580, 220, 64)
    draw_text(page, 770, 592, "62%", 4, RED)
    draw_text(page, 770, 626, "FOR RESTART", 1, INK)

    page.h_line(30, 668, 964, INK, 2)

    # ---- Row three, left: Davis Cup.
    draw_text(page, 34, 684, "SPORT - DAVIS CUP", 1, RED)
    draw_headline(page, 34, 704, ["SPAIN LIFTS THE", "DAVIS CUP"], 2, INK)
    draw_para(page, 34, 746,
              "SPAIN BEAT BRITAIN 2-0 TO WIN THE DAVIS CUP FINAL.",
              2, INK, 300)
    draw_tennis_ball(page, 192, 852, 30)

    page.v_line(350, 680, 204, INK, 1)

    # ---- Row three, middle: Kunar school blast.
    draw_text(page, 360, 684, "AFGHANISTAN", 1, RED)
    draw_headline(page, 360, 704, ["BLAST HITS SCHOOL", "IN KUNAR"], 2, INK)
    draw_para(page, 360, 746,
              "AN EXPLOSION AT A SCHOOL IN KUNAR KILLED 10 AND WOUNDED "
              "110.",
              2, INK, 300)
    draw_schoolhouse(page, 512, 812)

    page.v_line(674, 680, 204, INK, 1)

    # ---- Row three, right: Netanyahu unity offer.
    draw_text(page, 684, 684, "ISRAEL", 1, RED)
    draw_headline(page, 684, 704, ["NETANYAHU OFFERS", "UNITY DEAL"], 2, INK)
    draw_para(page, 684, 746,
              "BENJAMIN NETANYAHU OFFERED GADI EISENKOT A ROLE IN A "
              "UNITY GOVERNMENT.",
              2, INK, 300)
    draw_parliament(page, 837, 812)

    page.h_line(30, 896, 964, INK, 2)

    # ---- Ticker strip.
    page.fill_rect(30, 908, 964, 56, RED)
    draw_para(page, 44, 918,
              "ALSO: SAUDI DEFENCES INTERCEPT HOUTHI DRONES - MYANMAR "
              "AIRSTRIKES REPORTED - MACY'S MARKS ITS 100TH "
              "THANKSGIVING PARADE - GUKESH AND SINDAROV DRAW 2-2 - "
              "'CLOUD ONE' DATA BREACH DISCLOSED - MSF HOLDS FUNERALS "
              "IN GAZA",
              1, PAPER, 936)

    # ---- Footer.
    page.h_line(30, 972, 964, INK, 1)
    draw_text_centered(page, WIDTH // 2, 980,
                       "COMPILED FROM REUTERS, AP AND BBC REPORTS",
                       1, SOFT)

    return page


# ---------------------------------------------------------------------- PNG

def write_png(path, page):
    raw = bytearray()
    stride = page.width * 3
    for y in range(page.height):
        raw.append(0)  # filter: none
        raw += page.buf[y * stride:(y + 1) * stride]
    compressed = zlib.compress(bytes(raw), 9)

    def chunk(kind, data):
        out = struct.pack(">I", len(data)) + kind + data
        out += struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF)
        return out

    ihdr = struct.pack(">IIBBBBB", page.width, page.height, 8, 2, 0, 0, 0)
    png = (b"\x89PNG\r\n\x1a\n"
           + chunk(b"IHDR", ihdr)
           + chunk(b"IDAT", compressed)
           + chunk(b"IEND", b""))
    with open(path, "wb") as f:
        f.write(png)


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    page = build_page()
    write_png(os.path.join(out_dir, "entry.png"), page)


if __name__ == "__main__":
    main()
