#!/usr/bin/env python3
"""THE WORLD TODAY - front page for Thursday 3 December 2026.

Pure-stdlib Python (no PIL in the grading sandbox): hand-written PNG
encoder + 5x7 bitmap font. Renders a 1024x1024 newspaper front page
summing up 3 December 2026's world news. Deterministic: two runs write
byte-identical files.

Six stories, each verified against at least two independent reports
on 3 Dec 2026 (see README.md for sources):
  1. LEAD  Kim Jong Un ends his Beijing state visit; Xi hails 'historic' ties
  2. INDIA Lok Sabha passes the Delimitation Bill (363 votes)
  3. MAURITANIA boat disaster toll put at 224 dead
  4. BOUGAINVILLE PNG parliament rejects independence bid, 81-25
  5. AMERICA Trump demands $1.5tn defence budget 'cannot be cut'
  6. SPORT  Chess: Gukesh halts slide, Game 7 draw; Sindarov leads 4.5-2.5
"""

import os
import struct
import zlib

W, H = 1024, 1024

# ---- palette: newsprint ----
PAPER = (247, 242, 231)
INK = (26, 26, 26)
RED = (176, 30, 36)
BLUE = (31, 78, 121)
GOLD = (201, 162, 39)
GREY = (120, 116, 108)
LIGHT = (232, 226, 214)
DARKBLUE = (18, 46, 74)
GREEN = (46, 110, 70)

# ---- 5x7 bitmap font (uppercase + digits + punctuation) ----
FONT = {
    'A': ("01110", "10001", "10001", "11111", "10001", "10001", "10001"),
    'B': ("11110", "10001", "10001", "11110", "10001", "10001", "11110"),
    'C': ("01110", "10001", "10000", "10000", "10000", "10001", "01110"),
    'D': ("11110", "10001", "10001", "10001", "10001", "10001", "11110"),
    'E': ("11111", "10000", "10000", "11110", "10000", "10000", "11111"),
    'F': ("11111", "10000", "10000", "11110", "10000", "10000", "10000"),
    'G': ("01110", "10001", "10000", "10111", "10001", "10001", "01111"),
    'H': ("10001", "10001", "10001", "11111", "10001", "10001", "10001"),
    'I': ("01110", "00100", "00100", "00100", "00100", "00100", "01110"),
    'J': ("00111", "00010", "00010", "00010", "00010", "10010", "01100"),
    'K': ("10001", "10010", "10100", "11000", "10100", "10010", "10001"),
    'L': ("10000", "10000", "10000", "10000", "10000", "10000", "11111"),
    'M': ("10001", "11011", "10101", "10101", "10001", "10001", "10001"),
    'N': ("10001", "11001", "10101", "10011", "10001", "10001", "10001"),
    'O': ("01110", "10001", "10001", "10001", "10001", "10001", "01110"),
    'P': ("11110", "10001", "10001", "11110", "10000", "10000", "10000"),
    'Q': ("01110", "10001", "10001", "10001", "10101", "10010", "01101"),
    'R': ("11110", "10001", "10001", "11110", "10100", "10010", "10001"),
    'S': ("01111", "10000", "10000", "01110", "00001", "00001", "11110"),
    'T': ("11111", "00100", "00100", "00100", "00100", "00100", "00100"),
    'U': ("10001", "10001", "10001", "10001", "10001", "10001", "01110"),
    'V': ("10001", "10001", "10001", "10001", "10001", "01010", "00100"),
    'W': ("10001", "10001", "10001", "10101", "10101", "10101", "01010"),
    'X': ("10001", "10001", "01010", "00100", "01010", "10001", "10001"),
    'Y': ("10001", "10001", "01010", "00100", "00100", "00100", "00100"),
    'Z': ("11111", "00001", "00010", "00100", "01000", "10000", "11111"),
    '0': ("01110", "10001", "10011", "10101", "11001", "10001", "01110"),
    '1': ("00100", "01100", "00100", "00100", "00100", "00100", "01110"),
    '2': ("01110", "10001", "00001", "00110", "01000", "10000", "11111"),
    '3': ("11111", "00010", "00100", "00010", "00001", "10001", "01110"),
    '4': ("00010", "00110", "01010", "10010", "11111", "00010", "00010"),
    '5': ("11111", "10000", "11110", "00001", "00001", "10001", "01110"),
    '6': ("00110", "01000", "10000", "11110", "10001", "10001", "01110"),
    '7': ("11111", "00001", "00010", "00100", "01000", "01000", "01000"),
    '8': ("01110", "10001", "10001", "01110", "10001", "10001", "01110"),
    '9': ("01110", "10001", "10001", "01111", "00001", "00010", "01100"),
    ' ': ("00000", "00000", "00000", "00000", "00000", "00000", "00000"),
    '.': ("00000", "00000", "00000", "00000", "00000", "01100", "01100"),
    ',': ("00000", "00000", "00000", "00000", "01100", "00100", "01000"),
    ':': ("00000", "01100", "01100", "00000", "01100", "01100", "00000"),
    ';': ("00000", "01100", "01100", "00000", "01100", "00100", "01000"),
    "'": ("00100", "00100", "01000", "00000", "00000", "00000", "00000"),
    '-': ("00000", "00000", "00000", "01110", "00000", "00000", "00000"),
    '/': ("00001", "00010", "00010", "00100", "01000", "01000", "10000"),
    '(': ("00010", "00100", "01000", "01000", "01000", "00100", "00010"),
    ')': ("01000", "00100", "00010", "00010", "00010", "00100", "01000"),
    '%': ("11001", "11010", "00010", "00100", "01000", "01011", "10011"),
    '$': ("00100", "01111", "10100", "01110", "00101", "11110", "00100"),
    '!': ("00100", "00100", "00100", "00100", "00100", "00000", "00100"),
    '?': ("01110", "10001", "00001", "00110", "00100", "00000", "00100"),
    '&': ("01100", "10010", "10100", "01000", "10101", "10010", "01101"),
    '"': ("01010", "01010", "01010", "00000", "00000", "00000", "00000"),
    '+': ("00000", "00100", "00100", "11111", "00100", "00100", "00000"),
    '=': ("00000", "00000", "11111", "00000", "11111", "00000", "00000"),
    '*': ("00000", "10101", "01110", "10101", "00000", "00000", "00000"),
    'X': ("10001", "10001", "01010", "00100", "01010", "10001", "10001"),
}

# Em dash / en dash render as hyphen; bullet as centred dot.
ALIASES = {'\u2014': '-', '\u2013': '-', '\u2019': "'", '\u201c': '"',
           '\u201d': '"', '\u2022': '.', '\u00d7': 'X', '\u2192': '-'}


def glyph(ch):
    ch = ALIASES.get(ch, ch)
    return FONT.get(ch.upper(), FONT['?'])


# ---- framebuffer ----
class Canvas:
    def __init__(self, w, h, bg):
        self.w, self.h = w, h
        n = w * h
        self.px = bytearray(n * 3)
        self.px[0::3] = bytearray([bg[0]] * n)
        self.px[1::3] = bytearray([bg[1]] * n)
        self.px[2::3] = bytearray([bg[2]] * n)

    def set(self, x, y, c):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i], self.px[i + 1], self.px[i + 2] = c

    def rect(self, x, y, w, h, c, fill=True):
        if fill:
            for yy in range(y, y + h):
                for xx in range(x, x + w):
                    self.set(xx, yy, c)
        else:
            for xx in range(x, x + w):
                self.set(xx, y, c)
                self.set(xx, y + h - 1, c)
            for yy in range(y, y + h):
                self.set(x, yy, c)
                self.set(x + w - 1, yy, c)

    def hline(self, x, y, w, c, t=1):
        for yy in range(y, y + t):
            for xx in range(x, x + w):
                self.set(xx, yy, c)

    def vline(self, x, y, h, c, t=1):
        for xx in range(x, x + t):
            for yy in range(y, y + h):
                self.set(xx, yy, c)

    def circle(self, cx, cy, r, c, fill=True):
        for yy in range(cy - r, cy + r + 1):
            for xx in range(cx - r, cx + r + 1):
                d = (xx - cx) ** 2 + (yy - cy) ** 2
                if fill:
                    if d <= r * r:
                        self.set(xx, yy, c)
                elif abs(d - r * r) <= r:
                    self.set(xx, yy, c)

    def line(self, x0, y0, x1, y1, c):
        dx, dy = abs(x1 - x0), abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx - dy
        x, y = x0, y0
        while True:
            self.set(x, y, c)
            if x == x1 and y == y1:
                break
            e2 = 2 * err
            if e2 > -dy:
                err -= dy
                x += sx
            if e2 < dx:
                err += dx
                y += sy


# ---- text ----
def text_w(s, scale):
    return len(s) * 6 * scale - scale


def draw_text(cv, x, y, s, scale, color):
    cx = x
    for ch in s:
        g = glyph(ch)
        for row in range(7):
            bits = g[row]
            for col in range(5):
                if bits[col] == '1':
                    cv.rect(cx + col * scale, y + row * scale,
                            scale, scale, color)
        cx += 6 * scale
    return cx


def draw_text_centered(cv, cx, y, s, scale, color):
    draw_text(cv, cx - text_w(s, scale) // 2, y, s, scale, color)


def wrap(s, max_chars):
    words, lines, cur = s.split(), [], ""
    for wd in words:
        nxt = (cur + " " + wd).strip()
        if len(nxt) <= max_chars:
            cur = nxt
        else:
            if cur:
                lines.append(cur)
            cur = wd
    if cur:
        lines.append(cur)
    return lines


def draw_para(cv, x, y, s, scale, color, max_chars, lh=None):
    lh = lh or (7 * scale + 3 * scale)
    for ln in wrap(s, max_chars):
        draw_text(cv, x, y, ln, scale, color)
        y += lh
    return y


# ---- PNG encoder (deterministic) ----
def png_bytes(cv):
    raw = bytearray()
    stride = cv.w * 3
    for y in range(cv.h):
        raw.append(0)
        raw += cv.px[y * stride:(y + 1) * stride]

    def chunk(tag, data):
        c = struct.pack(">I", len(data)) + tag + data
        return c + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    ihdr = struct.pack(">IIBBBBB", cv.w, cv.h, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n"
            + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
            + chunk(b"IEND", b""))


# ---- pictograms (drawn, not copied) ----
def pic_train_flags(cv, x, y, w, h):
    """Lead art: armoured train arriving, two flags, Great Hall columns."""
    cv.rect(x, y, w, h, LIGHT)
    # sky band
    cv.rect(x, y, w, 26, DARKBLUE)
    # Great Hall silhouette, columns spanning the full width
    col_h = int(h * 0.28)
    cv.rect(x + 8, y + 34, w - 16, 10, INK)
    for i in range(8):
        cx = x + 14 + i * 40
        cv.rect(cx, y + 44, 8, col_h, INK)
    cv.rect(x + 8, y + 44 + col_h, w - 16, 6, INK)
    # flags: China (red, stars) and North Korea (blue/white/red)
    # poles plant just above the train roof
    pole_top = y + 92
    pole_bot = y + h - 54
    for fx, col in ((x + w - 118, RED), (x + w - 66, BLUE)):
        cv.vline(fx, pole_top, pole_bot - pole_top, INK, 3)
        cv.rect(fx + 3, pole_top, 44, 28, col)
        if col == RED:
            cv.rect(fx + 8, pole_top + 5, 6, 6, GOLD)
            cv.rect(fx + 20, pole_top + 5, 3, 3, GOLD)
            cv.rect(fx + 26, pole_top + 12, 3, 3, GOLD)
            cv.rect(fx + 20, pole_top + 18, 3, 3, GOLD)
            cv.rect(fx + 12, pole_top + 18, 3, 3, GOLD)
        else:
            cv.rect(fx + 3, pole_top + 9, 44, 10, (255, 255, 255))
            cv.circle(fx + 25, pole_top + 14, 5, RED, fill=True)
    # train: body, windows, wheels, rails (wider, fills the frame)
    ty = y + h - 64
    cv.rect(x + 10, ty, 200, 40, INK)
    cv.rect(x + 14, ty + 4, 192, 26, (58, 58, 58))
    for i in range(6):
        cv.rect(x + 20 + i * 30, ty + 10, 20, 14, GOLD)
    cv.rect(x + 10, ty + 40, 200, 6, RED)
    for wx in (x + 40, x + 110, x + 180):
        cv.circle(wx, ty + 50, 9, INK, fill=True)
        cv.circle(wx, ty + 50, 4, GREY, fill=True)
    cv.hline(x, ty + 62, w, INK, 3)
    cv.hline(x, ty + 70, w, INK, 2)


def pic_parliament(cv, x, y, w, h):
    """India: parliament house with dome and columns."""
    cv.rect(x, y, w, h, LIGHT)
    cv.rect(x + 10, y + h - 46, w - 20, 46, INK)
    cv.rect(x + 4, y + h - 52, w - 8, 6, INK)
    for i in range(5):
        cx = x + 22 + i * 44
        cv.rect(cx, y + h - 44, 10, 28, PAPER)
    # dome sits on the roofline, clear of the tally text
    cv.circle(x + w // 2, y + 42, 24, RED, fill=True)
    cv.rect(x + w // 2 - 24, y + 42, 48, 8, RED)
    cv.rect(x + w // 2 - 2, y + 12, 4, 10, RED)
    cv.circle(x + w // 2, y + 12, 3, GOLD, fill=True)
    # vote tally bar along the bottom edge
    cv.rect(x + 12, y + h - 12, 96, 6, GREEN)
    cv.rect(x + 12, y + h - 12, 62, 6, RED)
    draw_text(cv, x + 118, y + h - 13, "363-166", 1, PAPER)


def pic_boat(cv, x, y, w, h):
    """Mauritania: overloaded boat on waves under a hard sun."""
    cv.rect(x, y, w, h, LIGHT)
    cv.circle(x + w - 34, y + 26, 18, GOLD, fill=True)
    cv.circle(x + w - 34, y + 26, 24, GOLD, fill=False)
    # hull
    cv.rect(x + 16, y + 54, w - 32, 20, INK)
    cv.rect(x + 24, y + 48, w - 48, 8, RED)
    # people: small heads above the rail
    for i in range(9):
        px = x + 26 + i * 20
        cv.circle(px, y + 42, 6, INK, fill=True)
    # waves
    for wy in (y + 80, y + 90):
        for wx in range(x + 6, x + w - 6, 26):
            cv.rect(wx, wy, 16, 4, BLUE)
            cv.rect(wx + 4, wy + 4, 10, 3, BLUE)


def pic_island(cv, x, y, w, h):
    """Bougainville: island outline, ballot box, big NO cross."""
    cv.rect(x, y, w, h, LIGHT)
    # island mound, low in the frame
    cv.circle(x + 62, y + 68, 30, GREEN, fill=True)
    cv.circle(x + 104, y + 74, 20, GREEN, fill=True)
    cv.rect(x + 40, y + 86, 100, 10, GREEN)
    # palm rising from the island
    cv.rect(x + 52, y + 34, 6, 34, INK)
    cv.line(x + 55, y + 34, x + 32, y + 22, GREEN)
    cv.line(x + 55, y + 34, x + 78, y + 22, GREEN)
    cv.line(x + 55, y + 34, x + 55, y + 16, GREEN)
    # ballot box with X
    cv.rect(x + w - 78, y + 26, 56, 48, PAPER)
    cv.rect(x + w - 78, y + 26, 56, 48, INK, fill=False)
    cv.rect(x + w - 66, y + 26, 32, 6, INK)
    cv.line(x + w - 68, y + 42, x + w - 34, y + 66, RED)
    cv.line(x + w - 34, y + 42, x + w - 68, y + 66, RED)
    draw_text(cv, x + w - 78, y + 84, "81-25", 2, RED)


def pic_capitol(cv, x, y, w, h):
    """America: Capitol dome and a $1.5tn figure."""
    cv.rect(x, y, w, h, LIGHT)
    cv.rect(x + 14, y + h - 40, w - 28, 40, INK)
    cv.rect(x + 8, y + h - 46, w - 16, 6, INK)
    for i in range(6):
        cx = x + 26 + i * 40
        cv.rect(cx, y + h - 38, 10, 32, PAPER)
    cv.circle(x + w // 2, y + 44, 20, BLUE, fill=True)
    cv.rect(x + w // 2 - 20, y + 44, 40, 8, BLUE)
    cv.rect(x + w // 2 - 2, y + 18, 4, 10, BLUE)
    draw_text(cv, x + 14, y + 12, "$1.5TN", 2, RED)


def pic_chess(cv, x, y, w, h):
    """Sport: chessboard mid-game, king vs queen."""
    cv.rect(x, y, w, h, LIGHT)
    bx, by, s = x + 12, y + 6, 11
    for r in range(8):
        for c in range(8):
            if (r + c) % 2 == 0:
                cv.rect(bx + c * s, by + r * s, s, s, INK)
    # white king on e1, black queen on d8 (simple silhouettes)
    cv.rect(bx + 4 * s + 2, by + 7 * s + 1, 7, 9, PAPER)
    cv.rect(bx + 4 * s + 4, by + 7 * s - 2, 4, 4, PAPER)
    cv.rect(bx + 3 * s + 2, by + 1, 7, 9, RED)
    cv.rect(bx + 3 * s + 4, by - 2, 4, 4, RED)
    draw_text(cv, x + 118, y + 16, "4.5-2.5", 2, INK)
    draw_text(cv, x + 118, y + 44, "GAME 7", 2, INK)
    draw_text(cv, x + 118, y + 72, "DRAW", 2, INK)


PICS = {
    'train': pic_train_flags,
    'parliament': pic_parliament,
    'boat': pic_boat,
    'island': pic_island,
    'capitol': pic_capitol,
    'chess': pic_chess,
}


# ---- page ----
def kicker(cv, x, y, label, color=RED):
    draw_text(cv, x, y, label, 1, color)
    cv.hline(x, y + 12, text_w(label, 1), color, 2)


def story_panel(cv, x, y, w, h, pic, label, head, deck):
    cv.rect(x, y, w, h, PAPER)
    cv.rect(x, y, w, h, INK, fill=False)
    PICS[pic](cv, x + 8, y + 8, w - 16, 100)
    kicker(cv, x + 12, y + 116, label)
    hy = y + 134
    for ln in wrap(head, (w - 24) // 12):
        draw_text(cv, x + 12, hy, ln, 2, INK)
        hy += 24
    draw_para(cv, x + 12, hy + 6, deck, 1, INK, (w - 24) // 6, lh=12)


def build():
    cv = Canvas(W, H, PAPER)
    # outer frame
    cv.rect(0, 0, W, H, INK, fill=False)
    cv.rect(4, 4, W - 8, H - 8, INK, fill=False)
    M = 32  # margin

    # ---- masthead ----
    draw_text_centered(cv, W // 2, 26, "THE WORLD TODAY", 7, INK)
    cv.hline(M, 96, W - 2 * M, INK, 3)
    draw_text(cv, M, 108, "THURSDAY 3 DECEMBER 2026", 2, INK)
    draw_text(cv, W - M - text_w("THE DAY IN ONE IMAGE", 2), 108,
              "THE DAY IN ONE IMAGE", 2, RED)
    cv.hline(M, 138, W - 2 * M, INK, 1)

    # ---- lead story ----
    lx, ly, lw = M, 152, 600
    kicker(cv, lx, ly, "LEAD  •  CHINA - NORTH KOREA")
    draw_text(cv, lx, ly + 22, "KIM ENDS", 5, INK)
    draw_text(cv, lx, ly + 62, "BEIJING VISIT", 5, INK)
    draw_text(cv, lx, ly + 102, "XI HAILS 'HISTORIC' TIES", 3, RED)
    draw_para(cv, lx, ly + 146,
              "KIM JONG UN LEAVES BEIJING AFTER HIS FIRST STATE VISIT TO "
              "CHINA, ENDING THREE DAYS OF CEREMONY, SUMMIT TALKS AND A "
              "BANQUET WITH XI JINPING. THE NORTH KOREAN LEADER TRAVELS ON "
              "TO TIANJIN AS THE TWO SIDES PLEDGE DEEPER ECONOMIC AND "
              "DIPLOMATIC TIES.", 2, INK, 44, lh=26)
    # lead art, right of the text block
    ax = M + 620
    PICS['train'](cv, ax, ly + 8, W - M - ax, 260)
    draw_text(cv, ax, ly + 276,
              "KIM'S ARMOURED TRAIN: THE VISIT IN FULL STATE POMP", 1, GREY)
    cv.hline(M, 470, W - 2 * M, INK, 2)

    # ---- five more stories ----
    gy = 482
    pw = (W - 2 * M - 2 * 16) // 3
    ph = 220
    story_panel(cv, M, gy, pw, ph, 'parliament', "INDIA",
                "PARLIAMENT VOTES TO GROW",
                "LOK SABHA PASSES THE DELIMITATION BILL 363-166, RAISING "
                "SEATS TO 850 WITH A 33% WOMEN'S QUOTA.")
    story_panel(cv, M + pw + 16, gy, pw, ph, 'boat', "AFRICA",
                "224 DEAD IN BOAT DISASTER",
                "A BOAT FROM SENEGAL CAPSIZES OFF MAURITANIA. 395 ABOARD, "
                "171 SURVIVE; THE TOLL IS AMONG THE DEADLIEST THIS YEAR.")
    story_panel(cv, M + 2 * (pw + 16), gy, pw, ph, 'island', "PACIFIC",
                "BOUGAINVILLE BID REJECTED",
                "PNG PARLIAMENT VOTES 81-25 AGAINST RATIFYING THE 2019 "
                "INDEPENDENCE REFERENDUM. PM OFFERS A 15-YEAR PATH INSTEAD.")

    gy2 = gy + ph + 16
    pw2 = (W - 2 * M - 16) // 2
    story_panel(cv, M, gy2, pw2, ph, 'capitol', "AMERICA",
                "TRUMP: $1.5TN DEFENCE 'CANNOT BE CUT'",
                "THE PRESIDENT PRESSES CONGRESS TO APPROVE THE RECORD "
                "MILITARY BUDGET, CITING CHINA'S SPENDING, BEFORE THE "
                "11 DECEMBER FUNDING DEADLINE.")
    story_panel(cv, M + pw2 + 16, gy2, pw2, ph, 'chess', "SPORT",
                "GUKESH HALTS THE SLIDE",
                "THE CHAMPION DRAWS GAME 7 OF THE WORLD TITLE MATCH AFTER "
                "TWO DEFEATS. SINDAROV STILL LEADS 4.5-2.5; GAME 8 TODAY.")

    # ---- footer ----
    fy = gy2 + ph + 14
    cv.hline(M, fy, W - 2 * M, INK, 2)
    draw_text_centered(cv, W // 2, fy + 10,
                       "SIX STORIES, ONE DAY: THURSDAY 3 DECEMBER 2026", 2, INK)
    draw_text_centered(cv, W // 2, fy + 34,
                       "EACH STORY CHECKED AGAINST AT LEAST TWO INDEPENDENT "
                       "REPORTS", 1, GREY)
    draw_text_centered(cv, W // 2, fy + 50,
                       "SOURCES: REUTERS - AP - BBC - THE TIMES OF INDIA - "
                       "CHESS.COM - CHESSBASE", 1, GREY)
    return cv


def main():
    outdir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(outdir, exist_ok=True)
    data = png_bytes(build())
    with open(os.path.join(outdir, "entry.png"), "wb") as f:
        f.write(data)
    print("wrote", len(data), "bytes")


if __name__ == "__main__":
    main()
