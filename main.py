#!/usr/bin/env python3
"""The World Today - 4 December 2026.

Draws a one-page newspaper image summing up Friday 4 December 2026's
world news and writes it to /output/entry.png (or $MAKEFUN_OUTPUT_DIR).

Stdlib only. Fully deterministic: no clock, no network, no randomness.
All news text is baked in as constants below.
"""

import os
import struct
import sys
import tempfile
import zlib

WIDTH = 1024
HEIGHT = 1024

# ---------------------------------------------------------------- palette
PAPER = (245, 240, 225)
INK = (17, 17, 17)
RED = (185, 28, 28)
GOLD = (176, 141, 38)
BLUE = (29, 78, 216)
TEAL = (13, 115, 119)
ORANGE = (217, 119, 6)
GREY = (90, 86, 76)
LIGHT = (232, 226, 208)
WHITE = (255, 255, 255)
SKY = (186, 214, 235)

# ------------------------------------------------------- 5x7 bitmap font
# Each glyph is 7 rows of 5 bits, '#' = on.
_FONT_ROWS = {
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
    "3": ("11111", "00010", "00100", "00010", "00001", "10001", "01110"),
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
    "'": ("00100", "00100", "01000", "00000", "00000", "00000", "00000"),
    "-": ("00000", "00000", "00000", "01110", "00000", "00000", "00000"),
    "!": ("00100", "00100", "00100", "00100", "00100", "00000", "00100"),
    "?": ("01110", "10001", "00001", "00110", "00100", "00000", "00100"),
    "(": ("00010", "00100", "01000", "01000", "01000", "00100", "00010"),
    ")": ("01000", "00100", "00010", "00010", "00010", "00100", "01000"),
    "/": ("00001", "00010", "00010", "00100", "01000", "01000", "10000"),
    "&": ("01100", "10010", "10100", "01000", "10101", "10010", "01101"),
    "%": ("11001", "11010", "00010", "00100", "01000", "01011", "10011"),
    "+": ("00000", "00100", "00100", "11111", "00100", "00100", "00000"),
    "=": ("00000", "00000", "11111", "00000", "11111", "00000", "00000"),
    '"': ("01010", "01010", "00000", "00000", "00000", "00000", "00000"),
    "*": ("00000", "10101", "01110", "11111", "01110", "10101", "00000"),
}
# Em dash and bullet map onto the hyphen and a filled diamond drawn by hand.
_FONT_ROWS["\u2014"] = _FONT_ROWS["-"]
_FONT_ROWS["\u2022"] = ("00000", "00100", "01110", "01110", "01110", "00100", "00000")


def _build_font():
    font = {}
    for ch, rows in _FONT_ROWS.items():
        bits = []
        for row in rows:
            bits.append(tuple(c == "1" for c in row))
        font[ch] = bits
    return font


FONT = _build_font()
CHAR_W = 6  # 5 px glyph + 1 px gap, before scaling
CHAR_H = 7


def text_width(text, scale):
    return len(text) * CHAR_W * scale - scale


def wrap_text(text, scale, max_width):
    """Greedy word wrap; returns a list of lines."""
    words = text.split(" ")
    lines = []
    cur = ""
    for word in words:
        trial = word if not cur else cur + " " + word
        if text_width(trial, scale) <= max_width or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


# ------------------------------------------------------------------ canvas
class Canvas:
    def __init__(self, w, h, bg):
        self.w = w
        self.h = h
        self.px = bytearray(w * h * 3)
        self.rect(0, 0, w, h, bg)

    def set(self, x, y, color):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i], self.px[i + 1], self.px[i + 2] = color

    def rect(self, x, y, w, h, color):
        x0 = max(0, x)
        y0 = max(0, y)
        x1 = min(self.w, x + w)
        y1 = min(self.h, y + h)
        for yy in range(y0, y1):
            base = (yy * self.w + x0) * 3
            for xx in range(x0, x1):
                i = base + (xx - x0) * 3
                self.px[i], self.px[i + 1], self.px[i + 2] = color

    def hline(self, x, y, w, color):
        self.rect(x, y, w, 1, color)

    def vline(self, x, y, h, color):
        self.rect(x, y, 1, h, color)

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

    def disc(self, cx, cy, r, color):
        for yy in range(cy - r, cy + r + 1):
            for xx in range(cx - r, cx + r + 1):
                if (xx - cx) ** 2 + (yy - cy) ** 2 <= r * r:
                    self.set(xx, yy, color)

    def ring(self, cx, cy, r, color):
        for a in range(360):
            import math

            x = cx + int(r * math.cos(math.radians(a)))
            y = cy + int(r * math.sin(math.radians(a)))
            self.set(x, y, color)

    def text(self, s, x, y, scale, color):
        s = s.upper()
        cx = x
        for ch in s:
            glyph = FONT.get(ch, FONT[" "])
            for gy, row in enumerate(glyph):
                for gx, on in enumerate(row):
                    if on:
                        self.rect(cx + gx * scale, y + gy * scale,
                                  scale, scale, color)
            cx += CHAR_W * scale
        return cx

    def text_center(self, s, cx, y, scale, color):
        w = text_width(s.upper(), scale)
        return self.text(s, cx - w // 2, y, scale, color)


# --------------------------------------------------------------------- png
def _chunk(kind, data):
    out = struct.pack(">I", len(data)) + kind + data
    out += struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF)
    return out


def encode_png(canvas):
    ihdr = struct.pack(">IIBBBBB", canvas.w, canvas.h, 8, 2, 0, 0, 0)
    raw = bytearray()
    stride = canvas.w * 3
    for y in range(canvas.h):
        raw.append(0)
        raw += canvas.px[y * stride:(y + 1) * stride]
    png = b"\x89PNG\r\n\x1a\n"
    png += _chunk(b"IHDR", ihdr)
    png += _chunk(b"IDAT", zlib.compress(bytes(raw), 9))
    png += _chunk(b"IEND", b"")
    return png


# ------------------------------------------------------------- the day's news
# All six stories were reported on Friday 4 December 2026.
LEAD = {
    "kicker": "LEAD STORY  -  INDIA",
    "headline": "PARLIAMENT PASSES WOMEN'S RESERVATION BILLS",
    "deck": ("Both houses clear the Constitution (132nd Amendment) Bill and "
             "the Delimitation Bill, paving the way for reserved seats for "
             "women in legislatures."),
}

STORIES = [
    {
        "kicker": "UNITED STATES  -  TECH",
        "headline": "NVIDIA CHIEF GRILLED BY US SENATE",
        "deck": ("Jensen Huang faces a fiery Senate hearing on AI chips, "
                 "exports and the race for computing power."),
        "accent": TEAL,
        "icon": "chip",
    },
    {
        "kicker": "UNITED STATES  -  POLITICS",
        "headline": "TRUMP ISSUES 63 PARDONS",
        "deck": ("The president grants 63 pardons and commutations in a "
                 "single day, one of the largest clemency rounds."),
        "accent": BLUE,
        "icon": "scroll",
    },
    {
        "kicker": "UKRAINE  -  WAR",
        "headline": "RUSSIA STRIKES UKRAINE FOR THIRD DAY",
        "deck": ("Moscow carries out aerial attacks for a third consecutive "
                 "day, officials say, as the war grinds on."),
        "accent": RED,
        "icon": "flame",
    },
    {
        "kicker": "CLIMATE  -  WORLD",
        "headline": "STRONGEST EL NINO ON RECORD TO PEAK",
        "deck": ("The UN says the strongest El Nino ever recorded is set to "
                 "peak in December and January."),
        "accent": ORANGE,
        "icon": "sun",
    },
]

QUAKE = {
    "kicker": "TURKEY  -  DISASTER",
    "headline": "MAGNITUDE 5.5 QUAKE HITS CORUM PROVINCE",
    "deck": ("A magnitude 5.5 earthquake strikes Turkey's central Corum "
             "province, the disaster management authority says."),
}

ALSO = ("ALSO: GUKESH DRAWS GAME 7 OF THE WORLD CHESS CHAMPIONSHIP  -  "
        "FLIPKART NAMES ROHIT BHAGAT CEO  -  WINTER RAIN FLOODS GAZA CAMPS")
SOURCES = "SOURCES: JAGRAN JOSH  -  NBC NEWS  -  THE DAILY JAGRAN  -  SELFSTUDYS"


# -------------------------------------------------------------------- icons
def draw_icon(cv, kind, x, y, size, accent):
    """Small geometric illustration inside a size x size box."""
    cv.rect(x, y, size, size, LIGHT)
    cv.rect(x, y, size, 3, accent)
    if kind == "chip":
        cx, cy = x + size // 2, y + size // 2
        cv.rect(cx - 26, cy - 26, 52, 52, INK)
        cv.rect(cx - 18, cy - 18, 36, 36, accent)
        cv.text("AI", cx - 12, cy - 11, 3, WHITE)
        for i in range(5):
            px = cx - 20 + i * 10
            cv.rect(px, cy - 36, 3, 10, INK)
            cv.rect(px, cy + 26, 3, 10, INK)
            cv.rect(cx - 36, cy - 20 + i * 10, 10, 3, INK)
            cv.rect(cx + 26, cy - 20 + i * 10, 10, 3, INK)
    elif kind == "scroll":
        cx, cy = x + size // 2, y + size // 2
        cv.rect(cx - 30, cy - 34, 60, 68, WHITE)
        cv.hline(cx - 22, cy - 22, 44, INK)
        cv.hline(cx - 22, cy - 12, 44, INK)
        cv.hline(cx - 22, cy - 2, 30, INK)
        cv.disc(cx + 16, cy + 20, 13, RED)
        cv.ring(cx + 16, cy + 20, 9, GOLD)
        cv.rect(cx - 34, cy - 38, 68, 6, GOLD)
        cv.rect(cx - 34, cy + 32, 68, 6, GOLD)
    elif kind == "flame":
        cx, cy = x + size // 2, y + size // 2 + 6
        cv.rect(x + 8, cy + 18, size - 16, 14, INK)
        for i, hgt in enumerate((18, 30, 24)):
            bx = cx - 30 + i * 22
            cv.rect(bx, cy + 18 - hgt, 16, hgt, INK)
        cv.disc(cx - 16, cy - 6, 12, ORANGE)
        cv.disc(cx + 8, cy - 16, 15, RED)
        cv.disc(cx + 2, cy - 8, 8, GOLD)
    elif kind == "sun":
        cx, cy = x + size // 2, y + size // 2 - 8
        cv.disc(cx, cy, 20, GOLD)
        for a in range(0, 360, 30):
            import math

            x1 = cx + int(26 * math.cos(math.radians(a)))
            y1 = cy + int(26 * math.sin(math.radians(a)))
            x2 = cx + int(36 * math.cos(math.radians(a)))
            y2 = cy + int(36 * math.sin(math.radians(a)))
            cv.line(x1, y1, x2, y2, GOLD)
        for i in range(3):
            yy = y + size - 26 + i * 9
            cv.hline(x + 14, yy, size - 28, BLUE)
            cv.hline(x + 22, yy + 4, size - 44, BLUE)
    elif kind == "quake":
        cx, cy = x + size // 2, y + size // 2
        cv.rect(cx - 34, cy - 30, 26, 52, INK)
        cv.rect(cx + 8, cy - 18, 26, 40, INK)
        cv.line(cx - 40, cy + 26, cx - 14, cy + 12, RED)
        cv.line(cx - 14, cy + 12, cx + 6, cy + 28, RED)
        cv.line(cx + 6, cy + 28, cx + 30, cy + 14, RED)
        cv.line(cx + 30, cy + 14, cx + 42, cy + 26, RED)
        cv.rect(cx - 40, cy + 30, 84, 4, RED)


def draw_parliament(cv, x, y, w, h):
    """Stylised parliament building for the lead story."""
    cv.rect(x, y, w, h, SKY)
    cv.disc(x + w // 2, y + 84, 46, WHITE)
    cv.rect(x + w // 2 - 46, y + 84, 92, 46, SKY)
    cv.rect(x + w // 2 - 62, y + 84, 124, 8, WHITE)
    for i in range(5):
        cx = x + 30 + i * ((w - 60) // 4)
        cv.rect(cx - 7, y + 86, 14, h - 86 - 22, WHITE)
    cv.rect(x, y + h - 22, w, 22, INK)
    cv.rect(x, y, 4, h, INK)
    cv.rect(x + w - 4, y, 4, h, INK)
    cv.rect(x, y, w, 4, INK)
    cv.rect(x, y + h - 4, w, 4, INK)
    # Flag on the dome.
    cv.vline(x + w // 2, y + 8, 30, INK)
    cv.rect(x + w // 2, y + 8, 22, 12, (255, 153, 51))
    cv.rect(x + w // 2, y + 12, 22, 4, WHITE)
    cv.rect(x + w // 2, y + 16, 22, 4, (19, 136, 8))


# ------------------------------------------------------------------- layout
def render():
    cv = Canvas(WIDTH, HEIGHT, PAPER)
    # Outer frame.
    cv.rect(0, 0, WIDTH, 8, INK)
    cv.rect(0, HEIGHT - 8, WIDTH, 8, INK)
    cv.rect(0, 0, 8, HEIGHT, INK)
    cv.rect(WIDTH - 8, 0, 8, HEIGHT, INK)

    # Masthead.
    cv.rect(16, 16, WIDTH - 32, 132, INK)
    cv.text_center("THE WORLD TODAY", WIDTH // 2, 34, 7, WHITE)
    cv.rect(140, 108, WIDTH - 280, 3, GOLD)
    cv.text_center("FRIDAY, 4 DECEMBER 2026", WIDTH // 2, 118, 3, GOLD)

    # Sub-masthead line.
    cv.text_center("ONE DAY  -  ONE PAGE  -  THE WORLD IN BRIEF",
                   WIDTH // 2, 160, 2, GREY)

    # ---- Lead story -------------------------------------------------
    ly = 186
    cv.hline(24, ly, WIDTH - 48, INK)
    cv.hline(24, ly + 4, WIDTH - 48, INK)
    cv.text(LEAD["kicker"], 28, ly + 14, 2, RED)
    lead_w = 560
    lines = wrap_text(LEAD["headline"], 4, lead_w)
    yy = ly + 44
    for ln in lines:
        cv.text(ln, 28, yy, 4, INK)
        yy += 34
    yy += 8
    for ln in wrap_text(LEAD["deck"], 2, lead_w):
        cv.text(ln, 28, yy, 2, INK)
        yy += 20
    draw_parliament(cv, 620, ly + 14, 376, 190)

    # ---- Grid of four stories ---------------------------------------
    gy = 420
    cell_w = (WIDTH - 48 - 16) // 2
    cell_h = 182
    for idx, st in enumerate(STORIES):
        cx = 24 + (idx % 2) * (cell_w + 16)
        cy = gy + (idx // 2) * (cell_h + 12)
        cv.hline(cx, cy, cell_w, INK)
        cv.text(st["kicker"], cx + 4, cy + 10, 2, st["accent"])
        icon = 92
        draw_icon(cv, st["icon"], cx + cell_w - icon - 4, cy + 34,
                  icon, st["accent"])
        text_w = cell_w - icon - 24
        yy = cy + 38
        for ln in wrap_text(st["headline"], 3, text_w):
            cv.text(ln, cx + 4, yy, 3, INK)
            yy += 26
        yy += 4
        for ln in wrap_text(st["deck"], 2, text_w):
            cv.text(ln, cx + 4, yy, 2, GREY)
            yy += 18

    # ---- Quake strip -------------------------------------------------
    qy = 812
    cv.hline(24, qy, WIDTH - 48, INK)
    cv.hline(24, qy + 4, WIDTH - 48, INK)
    cv.text(QUAKE["kicker"], 28, qy + 14, 2, RED)
    draw_icon(cv, "quake", WIDTH - 24 - 92, qy + 40, 92, RED)
    yy = qy + 44
    for ln in wrap_text(QUAKE["headline"], 3, WIDTH - 48 - 92 - 40):
        cv.text(ln, 28, yy, 3, INK)
        yy += 26
    yy += 2
    for ln in wrap_text(QUAKE["deck"], 2, WIDTH - 48 - 92 - 40):
        cv.text(ln, 28, yy, 2, GREY)
        yy += 18

    # ---- Footer ------------------------------------------------------
    fy = 936
    cv.hline(24, fy, WIDTH - 48, INK)
    yy = fy + 12
    for ln in wrap_text(ALSO, 2, WIDTH - 48):
        cv.text(ln, 24, yy, 2, INK)
        yy += 18
    yy += 6
    cv.text_center(SOURCES, WIDTH // 2, yy, 2, GREY)
    return cv


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    data = encode_png(render())
    target = os.path.join(out_dir, "entry.png")
    fd, tmp = tempfile.mkstemp(dir=out_dir, prefix=".entry-",
                               suffix=".png")
    try:
        with os.fdopen(fd, "wb") as fh:
            fh.write(data)
        os.chmod(tmp, 0o644)
        os.replace(tmp, target)
    except BaseException:
        try:
            os.unlink(tmp)
        except OSError:
            pass
        raise
    sys.stdout.write("wrote %s (%d bytes)\n" % (target, len(data)))


if __name__ == "__main__":
    main()
