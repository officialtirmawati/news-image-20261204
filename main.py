"""Sum up 4 December's world news in one image.

Writes /output/entry.png (or $MAKEFUN_OUTPUT_DIR/entry.png): a 1024x1024
front-page style summary of the biggest world stories of Friday 4 December
2026, drawn programmatically from data embedded in this file.

No network, no randomness, no wall-clock time, no third-party libraries:
the PNG encoder and the 5x7 bitmap font are pure Python stdlib, so two runs
produce byte-identical output.
"""

import os
import struct
import zlib

# --------------------------------------------------------------------------
# 5x7 bitmap font. Each glyph is 7 rows of 5 bits, '1' = pixel on.
# Only the characters the page uses are defined; text is upper-cased first.
# --------------------------------------------------------------------------
_GLYPHS = {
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
    ":": ("00000", "01100", "01100", "00000", "01100", "01100", "00000"),
    ";": ("00000", "01100", "01100", "00000", "01100", "00100", "01000"),
    "!": ("00100", "00100", "00100", "00100", "00100", "00000", "00100"),
    "?": ("01110", "10001", "00001", "00110", "00100", "00000", "00100"),
    "'": ("00100", "00100", "01000", "00000", "00000", "00000", "00000"),
    '"': ("01010", "01010", "00000", "00000", "00000", "00000", "00000"),
    "-": ("00000", "00000", "00000", "01110", "00000", "00000", "00000"),
    "/": ("00001", "00010", "00010", "00100", "01000", "01000", "10000"),
    "(": ("00010", "00100", "01000", "01000", "01000", "00100", "00010"),
    ")": ("01000", "00100", "00010", "00010", "00010", "00100", "01000"),
    "%": ("11001", "11010", "00010", "00100", "01000", "01011", "10011"),
    "$": ("00100", "01111", "10100", "01110", "00101", "11110", "00100"),
    "&": ("01100", "10010", "10100", "01000", "10101", "10010", "01101"),
    "+": ("00000", "00100", "00100", "11111", "00100", "00100", "00000"),
    "=": ("00000", "00000", "11111", "00000", "11111", "00000", "00000"),
    "|": ("00100", "00100", "00100", "00100", "00100", "00100", "00100"),
}

# --------------------------------------------------------------------------
# Canvas: RGB bytearray + drawing primitives.
# --------------------------------------------------------------------------
W, H = 1024, 1024

PAPER = (247, 243, 234)
INK = (26, 26, 26)
NAVY = (20, 33, 61)
GOLD = (201, 162, 39)
WHITE = (255, 255, 255)
BORDER = (216, 210, 196)
MUTED = (90, 86, 76)
RED = (180, 35, 24)
TEAL = (14, 124, 123)
AMBER = (217, 119, 6)
BLUE = (29, 78, 216)


class Canvas:
    def __init__(self, w, h, bg):
        self.w, self.h = w, h
        self.px = bytearray(w * h * 3)
        self.fill_rect(0, 0, w, h, bg)

    def set(self, x, y, c):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i], self.px[i + 1], self.px[i + 2] = c

    def fill_rect(self, x, y, w, h, c):
        for yy in range(y, y + h):
            if 0 <= yy < self.h:
                for xx in range(x, x + w):
                    if 0 <= xx < self.w:
                        i = (yy * self.w + xx) * 3
                        self.px[i], self.px[i + 1], self.px[i + 2] = c

    def rect(self, x, y, w, h, c, t=1):
        self.fill_rect(x, y, w, t, c)
        self.fill_rect(x, y + h - t, w, t, c)
        self.fill_rect(x, y, t, h, c)
        self.fill_rect(x + w - t, y, t, h, c)

    def line(self, x0, y0, x1, y1, c, t=1):
        dx, dy = abs(x1 - x0), abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx - dy
        while True:
            for a in range(t):
                for b in range(t):
                    self.set(x0 + a, y0 + b, c)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 > -dy:
                err -= dy
                x0 += sx
            if e2 < dx:
                err += dx
                y0 += sy

    def disc(self, cx, cy, r, c, filled=True):
        for yy in range(cy - r, cy + r + 1):
            for xx in range(cx - r, cx + r + 1):
                d2 = (xx - cx) ** 2 + (yy - cy) ** 2
                if filled:
                    if d2 <= r * r:
                        self.set(xx, yy, c)
                else:
                    if r * r - 2 * r <= d2 <= r * r:
                        self.set(xx, yy, c)

    def ellipse_outline(self, cx, cy, rx, ry, c):
        # Parametric outline, fixed step count -> deterministic.
        steps = 120
        prev = None
        for i in range(steps + 1):
            import math
            a = 2 * math.pi * i / steps
            x = int(cx + rx * math.cos(a))
            y = int(cy + ry * math.sin(a))
            if prev is not None:
                self.line(prev[0], prev[1], x, y, c, 2)
            prev = (x, y)

    def text(self, x, y, s, scale, c):
        s = s.upper()
        cx = x
        for ch in s:
            glyph = _GLYPHS.get(ch, _GLYPHS["?"])
            for row in range(7):
                bits = glyph[row]
                for col in range(5):
                    if bits[col] == "1":
                        self.fill_rect(
                            cx + col * scale, y + row * scale, scale, scale, c
                        )
            cx += 6 * scale
        return cx

    def text_width(self, s, scale):
        return len(s.upper()) * 6 * scale


def wrap(text, scale, max_width):
    """Greedy word wrap; returns a list of lines, each <= max_width px."""
    words = text.upper().split(" ")
    lines, cur = [], ""
    for word in words:
        trial = word if not cur else cur + " " + word
        if len(trial) * 6 * scale <= max_width or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


# --------------------------------------------------------------------------
# News data, embedded. Sources checked 4 Dec 2026 (WIB):
# SCMP world headlines; Morningstar / Dow Jones 1 AM ET roundup;
# vietnam.vn world news 4-12; stockbiz.vn Dec 4 roundup; saachibaat.com.
# --------------------------------------------------------------------------
STORIES = [
    {
        "tag": "EUROPE - RUSSIA",
        "color": RED,
        "icon": "globe",
        "headline": "RUSSIA SAYS LEAKED MACRON-BURNHAM CALL IS REAL",
        "body": "Lavrov says Moscow believes the recording of the UK and "
                "French leaders is authentic. London and Paris deny it.",
    },
    {
        "tag": "TECH - MARKETS",
        "color": BLUE,
        "icon": "chip",
        "headline": "NVIDIA CHIEF GRILLED BY US SENATE OVER CHINA CHIPS",
        "body": "Jensen Huang faces claims of espionage and illegal chip "
                "transfers to China. Asian stocks fall on the news.",
    },
    {
        "tag": "CLIMATE",
        "color": AMBER,
        "icon": "sun",
        "headline": "STRONGEST EL NINO ON RECORD TO LAST INTO 2027",
        "body": "The UN weather agency says the event, nearing its peak, "
                "raises the risk of extreme heat, floods and drought.",
    },
    {
        "tag": "TECH - SECURITY",
        "color": TEAL,
        "icon": "lock",
        "headline": "TECH GIANTS WARN AI COULD BREAK ENCRYPTION",
        "body": "OpenAI, Anthropic, Google, Microsoft and Apple urge faster "
                "upgrades after an NSA warning rattles crypto.",
    },
]

TICKER = "BRENT $92.94 -2.5% | GOLD $3,756 +2.6% | DOW 51,157 -0.2% | BITCOIN DOWN"


def draw_icon(cv, kind, cx, cy, c):
    """Simple white vector icons, centred on (cx, cy)."""
    if kind == "globe":
        cv.disc(cx, cy, 44, c, filled=False)
        cv.ellipse_outline(cx, cy, 20, 44, c)
        cv.line(cx - 44, cy, cx + 44, cy, c, 2)
        cv.line(cx - 38, cy - 22, cx + 38, cy - 22, c, 2)
        cv.line(cx - 38, cy + 22, cx + 38, cy + 22, c, 2)
    elif kind == "chip":
        cv.rect(cx - 30, cy - 30, 60, 60, c, 4)
        cv.rect(cx - 14, cy - 14, 28, 28, c, 3)
        for dx in (-18, 0, 18):
            cv.fill_rect(cx + dx - 2, cy - 44, 4, 14, c)
            cv.fill_rect(cx + dx - 2, cy + 30, 4, 14, c)
            cv.fill_rect(cx - 44, cy + dx - 2, 14, 4, c)
            cv.fill_rect(cx + 30, cy + dx - 2, 14, 4, c)
    elif kind == "sun":
        cv.disc(cx, cy - 12, 22, c, filled=True)
        for i in range(8):
            import math
            a = 2 * math.pi * i / 8
            x0 = int(cx + 30 * math.cos(a))
            y0 = int(cy - 12 + 30 * math.sin(a))
            x1 = int(cx + 42 * math.cos(a))
            y1 = int(cy - 12 + 42 * math.sin(a))
            cv.line(x0, y0, x1, y1, c, 3)
        # Heat waves below the sun.
        for k, yy in enumerate((cy + 26, cy + 38)):
            prev = None
            for x in range(cx - 42, cx + 43, 6):
                y = yy + (6 if (x // 6 + k) % 2 == 0 else -6)
                if prev is not None:
                    cv.line(prev[0], prev[1], x, y, c, 2)
                prev = (x, y)
    elif kind == "lock":
        cv.disc(cx, cy - 18, 20, c, filled=False)
        cv.fill_rect(cx - 20, cy - 18, 40, 6, c)
        cv.fill_rect(cx - 30, cy - 12, 60, 52, c)
        cv.disc(cx, cy + 6, 8, NAVY, filled=True)
        cv.fill_rect(cx - 3, cy + 6, 6, 18, NAVY)


def render():
    cv = Canvas(W, H, PAPER)

    # Masthead.
    cv.fill_rect(0, 0, W, 132, NAVY)
    cv.fill_rect(0, 132, W, 4, GOLD)
    cv.text(32, 26, "THE WORLD TODAY", 5, WHITE)
    cv.text(32, 88, "FRIDAY, 4 DECEMBER 2026", 3, GOLD)
    cv.text(700, 88, "ONE PAGE - ONE DAY", 2, WHITE)

    # Story cards.
    y = 152
    card_h, gap = 176, 16
    text_x = 32 + 150 + 20
    text_w = W - 32 - text_x
    for story in STORIES:
        cv.fill_rect(32, y, W - 64, card_h, WHITE)
        cv.rect(32, y, W - 64, card_h, BORDER, 1)
        cv.fill_rect(32, y, 150, card_h, story["color"])
        draw_icon(cv, story["icon"], 32 + 75, y + card_h // 2, WHITE)
        cv.text(text_x, y + 14, story["tag"], 2, story["color"])
        lines = wrap(story["headline"], 3, text_w)
        ly = y + 40
        for ln in lines[:2]:
            cv.text(text_x, ly, ln, 3, INK)
            ly += 27
        body_lines = wrap(story["body"], 2, text_w)
        by = y + 40 + 2 * 27 + 8
        for ln in body_lines[:2]:
            cv.text(text_x, by, ln, 2, MUTED)
            by += 20
        y += card_h + gap

    # Markets ticker.
    cv.fill_rect(0, 916, W, 52, NAVY)
    cv.text(32, 934, TICKER, 2, WHITE)

    # Footer with sources.
    cv.text(32, 980, "SOURCES: SCMP - MORNINGSTAR / DOW JONES - VIETNAM.VN - SAACHI BAAT", 2, MUTED)
    cv.text(32, 1002, "DRAWN PROGRAMMATICALLY - NO PHOTOS - ALL DATA EMBEDDED IN THIS FILE", 1, MUTED)

    return cv


# --------------------------------------------------------------------------
# Minimal deterministic PNG encoder (RGB, 8-bit, filter 0).
# --------------------------------------------------------------------------
def _chunk(kind, data):
    out = struct.pack(">I", len(data)) + kind + data
    out += struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF)
    return out


def encode_png(cv):
    raw = bytearray()
    for yy in range(cv.h):
        raw.append(0)  # filter: none
        start = yy * cv.w * 3
        raw += cv.px[start:start + cv.w * 3]
    ihdr = struct.pack(">IIBBBBB", cv.w, cv.h, 8, 2, 0, 0, 0)
    png = b"\x89PNG\r\n\x1a\n"
    png += _chunk(b"IHDR", ihdr)
    png += _chunk(b"IDAT", zlib.compress(bytes(raw), 9))
    png += _chunk(b"IEND", b"")
    return png


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.png")
    data = encode_png(render())
    with open(path, "wb") as f:
        f.write(data)
    os.chmod(path, 0o644)
    print("wrote %s (%d bytes, %dx%d)" % (path, len(data), W, H))


if __name__ == "__main__":
    main()
