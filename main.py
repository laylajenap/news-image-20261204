#!/usr/bin/env python3
"""THE WORLD TODAY - Friday, 4 December 2026.

Draws a one-page newspaper front page summing up the world news of
Friday 4 December 2026 as a 1024x1024 PNG, using only the Python 3
standard library. No network, no randomness, no clock: two runs write
byte-identical output.

Layout (newspaper, headline-first):
  * masthead "THE WORLD TODAY" + date "FRIDAY, 4 DECEMBER 2026"
  * lead story (top third): Kim Jong Un returns home by armoured
    train after his first state visit to China, drawn in code
    (green armoured train, red Chinese flag, silhouette figure)
  * lower half: two columns, five short bold headlines from India,
    Africa, the Middle East, climate and Asia.

Design reviewed by gpt-6.1-sol (Sol) via Xingchi: claude-opus-5-5
(Opus) was still returning 403 "API Key grup dihapus" at build time,
so the heavy design/review step fell back to Sol once, as instructed.
"""

import math
import os
import struct
import zlib

# ---------------------------------------------------------------- font --
# 5x7 bitmap font. Each glyph is 7 rows of 5 pixels, "1" = ink.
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
    "2": ("01110", "10001", "00001", "00010", "00100", "01000", "11111"),
    "3": ("11111", "00010", "00100", "00010", "00001", "10001", "01110"),
    "4": ("00010", "00110", "01010", "10010", "11111", "00010", "00010"),
    "5": ("11111", "10000", "11110", "00001", "00001", "10001", "01110"),
    "6": ("00110", "01000", "10000", "11110", "10001", "10001", "01110"),
    "7": ("11111", "00001", "00010", "00100", "01000", "01000", "01000"),
    "8": ("01110", "10001", "10001", "01110", "10001", "10001", "01110"),
    "9": ("01110", "10001", "10001", "01111", "00001", "00010", "01100"),
    " ": ("00000", "00000", "00000", "00000", "00000", "00000", "00000"),
    "'": ("00100", "00100", "01000", "00000", "00000", "00000", "00000"),
    "$": ("00100", "01111", "10100", "01110", "00101", "11110", "00100"),
    ".": ("00000", "00000", "00000", "00000", "00000", "01100", "01100"),
    ",": ("00000", "00000", "00000", "00000", "01100", "00100", "01000"),
    "-": ("00000", "00000", "00000", "01110", "00000", "00000", "00000"),
    "!": ("00100", "00100", "00100", "00100", "00100", "00000", "00100"),
    "&": ("01100", "10010", "10100", "01000", "10101", "10010", "01101"),
    "/": ("00001", "00010", "00010", "00100", "01000", "01000", "10000"),
    "(": ("00010", "00100", "01000", "01000", "01000", "00100", "00010"),
    ")": ("01000", "00100", "00010", "00010", "00010", "00100", "01000"),
    "?": ("01110", "10001", "00001", "00110", "00100", "00000", "00100"),
    "%": ("11001", "11010", "00010", "00100", "01000", "01011", "10011"),
}

# ------------------------------------------------------------- palette --
PAPER = (251, 247, 239)   # warm white
INK = (22, 22, 22)        # near black
RED = (178, 34, 34)       # one calm red accent
GREEN = (34, 90, 60)      # armoured train green
GREEN_LT = (52, 122, 84)  # train roof green
GOLD = (232, 184, 44)     # stars on the flag
WINDOW = (247, 236, 205)  # lit train windows
STEEL = (70, 70, 70)      # rails and wheels

W = 1024
H = 1024


# -------------------------------------------------------------- canvas --
class Canvas:
    """RGB pixel buffer with tiny drawing primitives."""

    def __init__(self, w, h, bg):
        self.w = w
        self.h = h
        self.px = bytearray(bg * (w * h))

    def set(self, x, y, color):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i], self.px[i + 1], self.px[i + 2] = color

    def rect(self, x, y, w, h, color):
        for yy in range(y, y + h):
            for xx in range(x, x + w):
                self.set(xx, yy, color)

    def hline(self, x, y, w, color):
        self.rect(x, y, w, 1, color)

    def vline(self, x, y, h, color):
        self.rect(x, y, 1, h, color)

    def line(self, x0, y0, x1, y1, color):
        """Bresenham line."""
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

    def circle(self, cx, cy, r, color):
        for dy in range(-r, r + 1):
            dx = int(math.sqrt(max(0, r * r - dy * dy)))
            self.hline(cx - dx, cy + dy, 2 * dx + 1, color)

    def ring(self, cx, cy, r, color, thick=3):
        for t in range(thick):
            rr = r - t
            for deg in range(0, 360):
                a = math.radians(deg)
                self.set(cx + int(rr * math.cos(a)), cy + int(rr * math.sin(a)), color)

    def polygon(self, points, color):
        """Scanline fill of a simple polygon (list of (x, y))."""
        if not points:
            return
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
                self.hline(int(xs[i]), y, max(1, int(xs[i + 1]) - int(xs[i])), color)

    def star(self, cx, cy, r, color):
        pts = []
        for i in range(10):
            ang = math.radians(-90 + i * 36)
            rad = r if i % 2 == 0 else r * 0.42
            pts.append((cx + int(rad * math.cos(ang)), cy + int(rad * math.sin(ang))))
        self.polygon(pts, color)


# ---------------------------------------------------------------- text --
def text_width(text, scale):
    """Advance width in pixels of text at the given scale."""
    if not text:
        return 0
    return len(text) * (5 * scale + scale) - scale


def draw_text(cv, x, y, text, scale, color):
    """Draw text left-aligned at (x, y); returns the advance width."""
    cx = x
    for ch in text:
        glyph = FONT.get(ch, FONT[" "])
        for gy in range(7):
            row = glyph[gy]
            for gx in range(5):
                if row[gx] == "1":
                    cv.rect(cx + gx * scale, y + gy * scale, scale, scale, color)
        cx += 5 * scale + scale
    return cx - x - scale if text else 0


def draw_centered(cv, x0, x1, y, text, scale, color):
    w = text_width(text, scale)
    draw_text(cv, x0 + (x1 - x0 - w) // 2, y, text, scale, color)


def wrap_words(text, max_chars):
    """Greedy word wrap; returns a list of lines, each <= max_chars."""
    lines = []
    for word in text.split(" "):
        if lines and len(lines[-1]) + 1 + len(word) <= max_chars:
            lines[-1] += " " + word
        else:
            lines.append(word)
    return lines


# ------------------------------------------------------------ PNG out --
def _chunk(kind, data):
    c = struct.pack(">I", len(data)) + kind + data
    return c + struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF)


def encode_png(cv):
    raw = bytearray()
    for y in range(cv.h):
        raw.append(0)  # filter: none
        raw += cv.px[y * cv.w * 3:(y + 1) * cv.w * 3]
    ihdr = struct.pack(">IIBBBBB", cv.w, cv.h, 8, 2, 0, 0, 0)
    return (
        b"\x89PNG\r\n\x1a\n"
        + _chunk(b"IHDR", ihdr)
        + _chunk(b"IDAT", zlib.compress(bytes(raw), 9))
        + _chunk(b"IEND", b"")
    )


# ------------------------------------------------------- lead artwork --
def draw_lead_art(cv, x0, y0, x1, y1):
    """Armoured green train under a red Chinese flag, with a lone
    silhouette figure (high-fade haircut, black Mao suit) standing by
    the carriage door. Everything drawn in code."""
    # panel frame
    cv.rect(x0, y0, x1 - x0, 2, INK)
    cv.rect(x0, y1 - 2, x1 - x0, 2, INK)
    cv.rect(x0, y0, 2, y1 - y0, INK)
    cv.rect(x1 - 2, y0, 2, y1 - y0, INK)

    # red sun, top right of the panel
    cv.circle(x1 - 52, y0 + 46, 24, RED)

    # --- flag: pole + red flag with one big and four small gold stars
    pole_x = x0 + 44
    cv.vline(pole_x, y0 + 44, 236, INK)
    cv.circle(pole_x, y0 + 44, 5, GOLD)
    fx, fy = pole_x + 2, y0 + 50
    cv.rect(fx, fy, 104, 54, RED)
    cv.star(fx + 26, fy + 27, 15, GOLD)
    for sx, sy in ((72, 14), (84, 22), (84, 36), (72, 42)):
        cv.star(fx + sx, fy + sy, 5, GOLD)

    # --- rails and sleepers
    rail_y = y1 - 56
    for sx in range(x0 + 10, x1 - 10, 26):
        cv.rect(sx, rail_y - 6, 12, 30, STEEL)
    cv.hline(x0 + 8, rail_y, x1 - x0 - 16, STEEL)
    cv.hline(x0 + 8, rail_y + 8, x1 - x0 - 16, STEEL)
    cv.hline(x0 + 8, rail_y + 14, x1 - x0 - 16, STEEL)

    # --- locomotive (front, left) + two carriages
    body_top = rail_y - 92
    # locomotive
    cv.rect(x0 + 72, body_top, 180, 92, GREEN)
    cv.rect(x0 + 72, body_top - 8, 180, 8, GREEN_LT)  # roof
    cv.rect(x0 + 214, body_top - 34, 18, 26, GREEN)   # chimney
    cv.rect(x0 + 210, body_top - 40, 26, 6, INK)      # chimney cap
    cv.rect(x0 + 92, body_top + 15, 40, 34, WINDOW)   # cab window
    cv.rect(x0 + 150, body_top + 20, 34, 28, WINDOW)  # side window
    cv.rect(x0 + 200, body_top + 20, 34, 28, WINDOW)  # side window
    cv.circle(x0 + 240, body_top + 72, 7, GOLD)       # headlamp
    cv.rect(x0 + 72, body_top + 66, 180, 4, GOLD)     # gold stripe
    # carriage 1
    cv.rect(x0 + 260, body_top + 10, 112, 82, GREEN)
    cv.rect(x0 + 260, body_top + 2, 112, 8, GREEN_LT)
    cv.rect(x0 + 274, body_top + 24, 30, 28, WINDOW)
    cv.rect(x0 + 316, body_top + 24, 30, 28, WINDOW)
    cv.rect(x0 + 260, body_top + 66, 112, 4, GOLD)
    # carriage 2
    cv.rect(x0 + 380, body_top + 10, 76, 82, GREEN)
    cv.rect(x0 + 380, body_top + 2, 76, 8, GREEN_LT)
    cv.rect(x0 + 394, body_top + 24, 30, 28, WINDOW)
    cv.rect(x0 + 380, body_top + 66, 76, 4, GOLD)

    # wheels
    for wx in (x0 + 102, x0 + 142, x0 + 222, x0 + 292, x0 + 332, x0 + 412):
        cv.circle(wx, rail_y - 2, 12, INK)
        cv.circle(wx, rail_y - 2, 5, STEEL)

    # --- silhouette figure standing on the platform past the last
    # carriage (high fade, Mao suit) — clear of the train body
    fx = x0 + 22
    fy = rail_y  # feet on the rail bed
    cv.circle(fx, fy - 74, 11, INK)          # head
    cv.rect(fx - 11, fy - 86, 22, 7, INK)    # high-fade hair cap
    cv.rect(fx - 12, fy - 62, 24, 34, INK)   # torso (Mao suit)
    cv.rect(fx - 12, fy - 28, 9, 28, INK)    # left leg
    cv.rect(fx + 3, fy - 28, 9, 28, INK)     # right leg
    cv.rect(fx - 20, fy - 60, 8, 30, INK)    # left arm
    cv.rect(fx + 12, fy - 60, 8, 30, INK)    # right arm

    # caption under the scene
    draw_centered(cv, x0, x1, y1 - 30,
                  "KIM'S ARMORED TRAIN LEAVES BEIJING", 2, INK)


# ------------------------------------------------------------ the page --
def draw_page(cv):
    # masthead
    draw_centered(cv, 0, W, 44, "THE WORLD TODAY", 7, INK)
    cv.rect(48, 112, W - 96, 6, RED)
    draw_centered(cv, 0, W, 132, "FRIDAY, 4 DECEMBER 2026", 3, INK)
    cv.rect(48, 164, W - 96, 3, INK)

    # --- lead: art left, headline right
    draw_lead_art(cv, 48, 188, 512, 556)
    tx = 544
    draw_text(cv, tx, 196, "LEAD STORY", 2, RED)
    draw_text(cv, tx, 232, "KIM GOES", 6, INK)
    draw_text(cv, tx, 286, "HOME", 6, INK)
    cv.rect(tx, 344, 120, 5, RED)
    draw_text(cv, tx, 368, "FIRST STATE VISIT", 3, INK)
    draw_text(cv, tx, 400, "TO CHINA ENDS", 3, INK)
    draw_text(cv, tx, 448, "KIM RETURNS TO PYONGYANG", 2, INK)
    draw_text(cv, tx, 472, "AFTER A 21-GUN SALUTE IN BEIJING", 2, INK)

    # --- divider + section header
    cv.rect(48, 576, W - 96, 4, RED)
    cv.rect(48, 588, W - 96, 2, INK)
    draw_centered(cv, 0, W, 606, "ALSO ON FRIDAY", 2, RED)

    # --- two columns, five headlines
    col_x = (48, 536)
    col_w = 440
    items = [
        ("INDIA", "INDIA PASSES WOMEN'S QUOTA BILLS"),
        ("AFRICA", "UN SEEKS $2.8BN TO FIGHT HUNGER IN AFRICA"),
        ("MIDDLE EAST", "UAE QUITS SUDAN PEACE QUAD"),
        ("CLIMATE", "STRONGEST EL NINO ON RECORD TO PEAK"),
        ("ASIA", "NEPAL DECLARES 3,915 FLOOD MISSING DEAD"),
    ]
    # column 1 holds items 0-2, column 2 holds items 3-4 + globe
    rows_y = (640, 756, 872)
    for idx, (label, headline) in enumerate(items):
        col = 0 if idx < 3 else 1
        row = idx if idx < 3 else idx - 3
        x = col_x[col]
        y = rows_y[row]
        draw_text(cv, x, y, label, 2, RED)
        lines = wrap_words(headline, 24)
        for li, line in enumerate(lines[:2]):
            draw_text(cv, x, y + 22 + li * 26, line, 3, INK)

    # column divider
    cv.vline(512, 640, 336, INK)

    # small globe in the empty slot of column 2
    gx, gy = 756, 924
    cv.ring(gx, gy, 44, INK, 3)
    cv.hline(gx - 44, gy, 89, INK)
    cv.vline(gx, gy - 44, 89, INK)
    for deg in range(0, 360, 4):
        a = math.radians(deg)
        cv.set(gx + int(22 * math.cos(a)), gy + int(44 * math.sin(a)), INK)
        cv.set(gx + int(38 * math.cos(a)), gy + int(44 * math.sin(a)), INK)

    # footer
    cv.rect(48, 984, W - 96, 2, INK)
    draw_centered(cv, 0, W, 994, "NEWS OF FRIDAY, 4 DECEMBER 2026", 2, INK)


# ------------------------------------------------------------- output --
def clear_output_dir(path):
    """Remove only the CONTENTS of the output dir (never the dir
    itself); chmod first so read-only leftovers do not block us."""
    if not os.path.isdir(path):
        os.makedirs(path, exist_ok=True)
        return
    for name in os.listdir(path):
        target = os.path.join(path, name)
        try:
            os.chmod(target, 0o755)
        except OSError:
            pass
        if os.path.isdir(target) and not os.path.islink(target):
            clear_output_dir(target)
            os.rmdir(target)
        else:
            os.remove(target)


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    if not os.path.isabs(out_dir):
        out_dir = os.path.join(here, out_dir)
    cv = Canvas(W, H, PAPER)
    draw_page(cv)
    data = encode_png(cv)
    clear_output_dir(out_dir)
    out_path = os.path.join(out_dir, "entry.png")
    with open(out_path, "wb") as f:
        f.write(data)
    os.chmod(out_path, 0o644)


if __name__ == "__main__":
    main()
