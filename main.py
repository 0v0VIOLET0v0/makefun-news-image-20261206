#!/usr/bin/env python3
"""The World in One Page -- 6 December 2026.

Draws a 1024x1024 newspaper front page summing up the world news of
Sunday 6 December 2026, using only the Python standard library.
The PNG is written by hand (zlib + manual PNG chunks), and the text is
drawn with a built-in 5x7 bitmap font, so the program needs no fonts,
no PIL and no network. Running it twice produces byte-identical output.
"""

import os
import struct
import zlib

# ---------------------------------------------------------------------------
# 5x7 bitmap font. Each glyph is 7 rows of 5 bits, written as strings.
# Only capitals, digits and common punctuation are needed: all drawn
# text is upper-cased before rendering.
# ---------------------------------------------------------------------------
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
    "W": ("10001", "10001", "10001", "10101", "10101", "10101", "01010"),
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
    "-": ("00000", "00000", "00000", "01110", "00000", "00000", "00000"),
    "'": ("00100", "00100", "01000", "00000", "00000", "00000", "00000"),
    ":": ("00000", "01100", "01100", "00000", "01100", "01100", "00000"),
    ";": ("00000", "01100", "01100", "00000", "01100", "00100", "01000"),
    "!": ("00100", "00100", "00100", "00100", "00100", "00000", "00100"),
    "?": ("01110", "10001", "00001", "00110", "00100", "00000", "00100"),
    "/": ("00001", "00010", "00010", "00100", "01000", "01000", "10000"),
    "(": ("00010", "00100", "01000", "01000", "01000", "00100", "00010"),
    ")": ("01000", "00100", "00010", "00010", "00010", "00100", "01000"),
    "&": ("01100", "10010", "10100", "01000", "10101", "10010", "01101"),
    "%": ("11001", "11010", "00010", "00100", "01000", "01011", "10011"),
    "+": ("00000", "00100", "00100", "11111", "00100", "00100", "00000"),
    "$": ("00100", "01111", "10100", "01110", "00101", "11110", "00100"),
    "#": ("01010", "01010", "11111", "01010", "11111", "01010", "01010"),
    "=": ("00000", "00000", "11111", "00000", "11111", "00000", "00000"),
    "*": ("00000", "10101", "01110", "10101", "00000", "00000", "00000"),
}

# ---------------------------------------------------------------------------
# The day's news: six stories, each verified against reporting published
# on 6 December 2026. Sources are listed in README.md.
# ---------------------------------------------------------------------------
LEAD = {
    "tag": "TOP STORY - MIDDLE EAST",
    "headline": "ISRAEL SAYS IT KILLED HAMAS MILITARY CHIEF IN GAZA",
    "body": (
        "Israel says Nafez Sabih, chief of Hamas's Al-Qassam Brigades in "
        "Gaza, was killed in an overnight strike."
    ),
}

STORIES = [
    {
        "tag": "POLITICS - USA",
        "headline": "SCHUMER TO RETIRE IN 2028",
        "body": (
            "Senate Democratic leader Chuck Schumer will not seek another "
            "term, ending a career in Congress of nearly 50 years."
        ),
        "icon": "star",
    },
    {
        "tag": "PAKISTAN",
        "headline": "8 HOSTAGES KILLED IN MINING ATTACK",
        "body": (
            "Gunmen hit the Reko Diq mine in Balochistan. Eight "
            "hostages died: 1 Australian, 2 South Africans, "
            "5 Pakistanis."
        ),
        "icon": "alert",
    },
    {
        "tag": "JUSTICE - USA",
        "headline": "ARMY EXECUTES FORT HOOD SHOOTER",
        "body": (
            "Fort Hood killer Nidal Hasan was executed by firing "
            "squad in Texas, the first US military execution "
            "since 1961."
        ),
        "icon": "scale",
    },
    {
        "tag": "SCIENCE - SPACE",
        "headline": "GAIA MAPS 2 BILLION STARS",
        "body": (
            "ESA's Gaia mission released half of its 11-year survey, a "
            "landmark map of about 2 billion stars in our galaxy and "
            "beyond."
        ),
        "icon": "stars",
    },
    {
        "tag": "SPORT - FORMULA 1",
        "headline": "HADJAR TAKES MAIDEN F1 POLE",
        "body": (
            "Isack Hadjar claimed his first Formula 1 pole position at "
            "the season-ending Abu Dhabi Grand Prix, ahead of Verstappen."
        ),
        "icon": "flag",
    },
]

IN_BRIEF = [
    "BUFFETT BURIED IN OMAHA, DAYS AFTER DYING AT 96",
    "EISENKOT FACES MIDNIGHT DEADLINE TO FORM ISRAELI GOVERNMENT",
    "STRONGEST EL NINO ON RECORD TO LAST WELL INTO 2027",
]

# ---------------------------------------------------------------------------
# Canvas: a flat RGB buffer with rectangle, circle and text primitives.
# ---------------------------------------------------------------------------
W, H = 1024, 1024
PAPER = (247, 243, 234)
INK = (24, 24, 28)
NAVY = (16, 32, 64)
NAVY_LT = (30, 52, 96)
GOLD = (198, 154, 52)
RED = (178, 34, 34)
TEAL = (13, 110, 110)
GREY = (96, 96, 96)
CARD = (255, 255, 255)
RULE = (200, 192, 172)


class Canvas:
    def __init__(self, w, h, bg):
        self.w = w
        self.h = h
        self.px = bytearray(bg * (w * h))

    def set(self, x, y, color):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i:i + 3] = bytes(color)

    def rect(self, x, y, w, h, color):
        for yy in range(y, y + h):
            for xx in range(x, x + w):
                self.set(xx, yy, color)

    def hline(self, x, y, w, color, thick=1):
        self.rect(x, y, w, thick, color)

    def circle(self, cx, cy, r, color):
        for yy in range(cy - r, cy + r + 1):
            for xx in range(cx - r, cx + r + 1):
                if (xx - cx) ** 2 + (yy - cy) ** 2 <= r * r:
                    self.set(xx, yy, color)

    def ring(self, cx, cy, r, color, thick=3):
        for yy in range(cy - r - thick, cy + r + thick + 1):
            for xx in range(cx - r - thick, cx + r + thick + 1):
                d = ((xx - cx) ** 2 + (yy - cy) ** 2) ** 0.5
                if r - thick <= d <= r:
                    self.set(xx, yy, color)

    def text(self, x, y, s, scale, color):
        """Draw upper-cased text; returns the width in pixels."""
        s = s.upper()
        cx = x
        for ch in s:
            glyph = FONT.get(ch, FONT[" "])
            for row in range(7):
                bits = glyph[row]
                for col in range(5):
                    if bits[col] == "1":
                        self.rect(cx + col * scale, y + row * scale,
                                  scale, scale, color)
            cx += 6 * scale
        return cx - x

    def text_w(self, s):
        return len(s.upper()) * 6

    def wrap(self, s, scale, max_w):
        """Greedy word wrap; returns a list of lines fitting max_w pixels."""
        words = s.upper().split(" ")
        lines, cur = [], ""
        for word in words:
            trial = (cur + " " + word).strip()
            if self.text_w(trial) * scale <= max_w or not cur:
                cur = trial
            else:
                lines.append(cur)
                cur = word
        if cur:
            lines.append(cur)
        return lines


def draw_icon(cv, kind, x, y, size, color):
    """Small pictogram drawn from shapes, one per story card."""
    if kind == "star":
        cv.circle(x + size // 2, y + size // 2, size // 2, color)
        cv.text(x + size // 2 - 9, y + size // 2 - 10, "*", 3, PAPER)
    elif kind == "alert":
        cv.rect(x + size // 2 - 4, y + 6, 8, size - 22, color)
        cv.rect(x + size // 2 - 4, y + size - 12, 8, 8, color)
    elif kind == "scale":
        cv.rect(x + 6, y + size - 10, size - 12, 5, color)
        cv.rect(x + size // 2 - 3, y + 8, 6, size - 18, color)
        cv.rect(x + 8, y + 8, size - 16, 5, color)
    elif kind == "stars":
        cv.circle(x + size // 2, y + size // 2, size // 2 - 2, color)
        for dx, dy in ((-10, -8), (8, -12), (12, 8), (-8, 10), (0, 0)):
            cv.rect(x + size // 2 + dx - 2, y + size // 2 + dy - 2, 4, 4, PAPER)
    elif kind == "flag":
        cv.rect(x + 8, y + 6, 5, size - 12, color)
        for r in range(3):
            for c in range(4):
                if (r + c) % 2 == 0:
                    cv.rect(x + 15 + c * 8, y + 8 + r * 8, 8, 8, color)


def draw_card(cv, story, x, y, w, h):
    cv.rect(x, y, w, h, CARD)
    cv.rect(x, y, w, 4, RED)
    cv.hline(x, y + h - 1, w, RULE)
    pad = 18
    tag_color = {"POLITICS": NAVY, "PAKISTAN": RED, "JUSTICE": TEAL,
                 "SCIENCE": NAVY, "SPORT": RED}.get(
                     story["tag"].split(" ")[0], NAVY)
    cv.rect(x + pad, y + 16, 8, 8, tag_color)
    cv.text(x + pad + 14, y + 15, story["tag"], 2, tag_color)
    lines = cv.wrap(story["headline"], 3, w - 2 * pad)
    ty = y + 44
    for line in lines[:2]:
        cv.text(x + pad, ty, line, 3, INK)
        ty += 26
    body = cv.wrap(story["body"], 2, w - 2 * pad - 64)
    by = ty + 8
    for line in body[:4]:
        cv.text(x + pad, by, line, 2, (60, 60, 66))
        by += 17
    draw_icon(cv, story["icon"], x + w - 58, y + h - 58, 40, tag_color)


def draw():
    cv = Canvas(W, H, PAPER)

    # ---- Masthead -------------------------------------------------------
    cv.rect(0, 0, W, 148, NAVY)
    cv.hline(0, 148, W, GOLD, 5)
    cv.text(32, 26, "THE WORLD IN ONE PAGE", 6, (255, 255, 255))
    cv.text(32, 92, "SUNDAY, 6 DECEMBER 2026", 3, GOLD)
    cv.text(700, 92, "WORLD NEWS IN ONE IMAGE", 2, (180, 190, 210))

    # ---- Lead story -----------------------------------------------------
    cv.rect(24, 172, 976, 158, CARD)
    cv.rect(24, 172, 976, 4, RED)
    cv.rect(40, 192, 150, 30, RED)
    cv.text(52, 199, "TOP STORY", 2, (255, 255, 255))
    head_lines = cv.wrap(LEAD["headline"], 4, 700)
    hy = 226
    for line in head_lines[:2]:
        cv.text(40, hy, line, 4, INK)
        hy += 30
    lead_lines = cv.wrap(LEAD["body"], 2, 700)
    ly = hy + 4
    for line in lead_lines[:2]:
        cv.text(40, ly, line, 2, (60, 60, 66))
        ly += 18
    # Globe pictogram for the lead story.
    cv.ring(900, 252, 52, NAVY, 5)
    cv.circle(900, 252, 40, NAVY_LT)
    cv.rect(868, 240, 64, 4, GOLD)
    cv.rect(880, 262, 40, 4, GOLD)
    cv.text(888, 236, "*", 3, GOLD)

    # ---- Story grid: 5 stories + In Brief box --------------------------
    gx, gy = 24, 350
    cw, ch, gap = 480, 188, 16
    slots = [(gx, gy), (gx + cw + gap, gy),
             (gx, gy + ch + gap), (gx + cw + gap, gy + ch + gap),
             (gx, gy + 2 * (ch + gap)), (gx + cw + gap, gy + 2 * (ch + gap))]
    for story, (sx, sy) in zip(STORIES, slots[:5]):
        draw_card(cv, story, sx, sy, cw, ch)

    # In Brief box in the last slot.
    bx, by = slots[5]
    cv.rect(bx, by, cw, ch, NAVY)
    cv.text(bx + 18, by + 16, "IN BRIEF", 3, GOLD)
    iy = by + 52
    for item in IN_BRIEF:
        cv.text(bx + 18, iy, "-", 2, GOLD)
        for line in cv.wrap(item, 2, cw - 54)[:1]:
            cv.text(bx + 40, iy, line, 2, (235, 235, 235))
        iy += 40

    # ---- Footer ---------------------------------------------------------
    fy = 962
    cv.hline(24, fy, 976, RULE, 2)
    cv.text(24, fy + 14,
            "SOURCES: THE NEW YORK TIMES - REUTERS - ESA - HORIZON",
            2, GREY)
    cv.text(24, fy + 36, "SUNDAY, 6 DECEMBER 2026", 2, INK)
    cv.text(700, fy + 36, "THE WORLD IN ONE PAGE", 2, GREY)
    return cv


# ---------------------------------------------------------------------------
# Minimal PNG writer: RGB, no filtering, zlib level 9. Deterministic.
# ---------------------------------------------------------------------------
def chunk(kind, data):
    out = struct.pack(">I", len(data)) + kind + data
    out += struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF)
    return out


def write_png(cv, path):
    raw = bytearray()
    for y in range(cv.h):
        raw.append(0)  # filter: none
        raw += cv.px[y * cv.w * 3:(y + 1) * cv.w * 3]
    ihdr = struct.pack(">IIBBBBB", cv.w, cv.h, 8, 2, 0, 0, 0)
    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", ihdr)
    png += chunk(b"IDAT", zlib.compress(bytes(raw), 9))
    png += chunk(b"IEND", b"")
    with open(path, "wb") as f:
        f.write(png)


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    os.makedirs(out_dir, exist_ok=True)
    cv = draw()
    write_png(cv, os.path.join(out_dir, "entry.png"))


if __name__ == "__main__":
    main()
