#!/usr/bin/env python3
"""News Image - Thursday 26 November 2026.

Draws a 1024x1024 PNG summing up the world's news of 26 November 2026:
one hero story, six cards, a UTC timeline strip and 42 brief items.
Python 3 standard library only; no network, no randomness, no timestamps,
so every run writes byte-identical output.

Layout (1024x1024, paper background):
  masthead band, hero box, 6 cards (3x2), UTC timeline strip,
  "The day in brief" 42 items (3 columns x 14), footer.
"""
import os
import struct
import zlib

W, H = 1024, 1024

# Colours.
NAVY = (13, 32, 56)
PAPER = (246, 242, 233)
GOLD = (198, 158, 40)
RED = (176, 32, 32)
INK = (24, 24, 24)
GRAY = (105, 105, 96)
WHITE = (255, 255, 255)
CARD_LINE = (210, 205, 192)

# A 5x7 bitmap font, drawn by hand for this entry: each glyph is 7 rows
# of 5 cells, "#" on, "." off. Uppercase, digits and punctuation only;
# every headline in the image is set in capitals.
FONT = {
    "A": (".###.", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"),
    "B": ("####.", "#...#", "#...#", "####.", "#...#", "#...#", "####."),
    "C": (".###.", "#...#", "#....", "#....", "#....", "#...#", ".###."),
    "D": ("####.", "#...#", "#...#", "#...#", "#...#", "#...#", "####."),
    "E": ("#####", "#....", "#....", "####.", "#....", "#....", "#####"),
    "F": ("#####", "#....", "#....", "####.", "#....", "#....", "#...."),
    "G": (".###.", "#...#", "#....", "#.###", "#...#", "#...#", ".###."),
    "H": ("#...#", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"),
    "I": ("#####", "..#..", "..#..", "..#..", "..#..", "..#..", "#####"),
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
    "3": ("####.", "....#", "....#", ".###.", "....#", "....#", "####."),
    "4": ("...#.", "..##.", ".#.#.", "#..#.", "#####", "...#.", "...#."),
    "5": ("#####", "#....", "####.", "....#", "....#", "#...#", ".###."),
    "6": (".###.", "#....", "#....", "####.", "#...#", "#...#", ".###."),
    "7": ("#####", "....#", "...#.", "..#..", "..#..", "..#..", "..#.."),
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
    "%": ("##..#", "##.#.", "...#.", "..#..", ".#...", "#.##.", "#..##"),
    "(": ("...##", "..#..", ".#...", ".#...", ".#...", "..#..", "...##"),
    ")": ("##...", "..#..", "...#.", "...#.", "...#.", "..#..", "##..."),
    "/": ("....#", "...#.", "...#.", "..#..", ".#...", ".#...", "#...."),
    "+": (".....", "..#..", "..#..", ".###.", "..#..", "..#..", "....."),
    "&": (".##..", "#..#.", "#.#..", ".#...", "#.#.#", "#..#.", ".##.#"),
    "$": ("..#..", ".####", "#.#..", ".###.", "..#.#", "####.", "..#.."),
    "=": (".....", ".....", ".###.", ".....", ".###.", ".....", "....."),
    '"': (".#.#.", ".#.#.", ".#.#.", ".....", ".....", ".....", "....."),
    "#": (".#.#.", ".#.#.", "#####", ".#.#.", "#####", ".#.#.", ".#.#."),
    "*": (".....", ".#.#.", "..#..", "#####", "..#..", ".#.#.", "....."),
    "_": (".....", ".....", ".....", ".....", ".....", ".....", "#####"),
}


def text_width(text, scale):
    """Pixel width of text at the given scale (2px letter spacing)."""
    if not text:
        return 0
    return len(text) * (5 * scale + 2) - 2


def wrap(text, max_width, scale):
    """Word-wrap text to lines that fit max_width pixels at scale."""
    lines = []
    for para in text.split("\n"):
        line = ""
        for word in para.split(" "):
            trial = word if not line else line + " " + word
            if text_width(trial, scale) <= max_width:
                line = trial
            else:
                if line:
                    lines.append(line)
                line = word
        if line:
            lines.append(line)
    return lines


class Canvas:
    def __init__(self, w, h, bg):
        self.w = w
        self.h = h
        self.px = bytearray(bg * (w * h))

    def rect(self, x, y, w, h, color):
        x0 = max(0, x)
        y0 = max(0, y)
        x1 = min(self.w, x + w)
        y1 = min(self.h, y + h)
        r, g, b = color
        for yy in range(y0, y1):
            base = (yy * self.w + x0) * 3
            for xx in range(x0, x1):
                i = base + (xx - x0) * 3
                self.px[i] = r
                self.px[i + 1] = g
                self.px[i + 2] = b

    def text(self, x, y, s, scale, color):
        """Draw text at (x, y); top-left origin. Raises on unknown glyphs."""
        cx = x
        for ch in s:
            glyph = FONT[ch]  # KeyError on a glyph this font does not carry
            for row in range(7):
                bits = glyph[row]
                for col in range(5):
                    if bits[col] == "#":
                        self.rect(cx + col * scale, y + row * scale,
                                  scale, scale, color)
            cx += 5 * scale + 2
        return cx - x - 2

    def text_centred(self, cx, y, s, scale, color):
        self.text(cx - text_width(s, scale) // 2, y, s, scale, color)


def png_chunk(ctype, data):
    out = struct.pack(">I", len(data)) + ctype + data
    out += struct.pack(">I", zlib.crc32(ctype + data) & 0xFFFFFFFF)
    return out


def encode_png(canvas):
    ihdr = struct.pack(">IIBBBBB", canvas.w, canvas.h, 8, 2, 0, 0, 0)
    raw = bytearray()
    for y in range(canvas.h):
        raw.append(0)  # filter: none
        start = y * canvas.w * 3
        raw += canvas.px[start:start + canvas.w * 3]
    return (b"\x89PNG\r\n\x1a\n"
            + png_chunk(b"IHDR", ihdr)
            + png_chunk(b"IDAT", zlib.compress(bytes(raw), 9))
            + png_chunk(b"IEND", b""))


# ---------------------------------------------------------------------------
# The day's news, verified 27 Nov 2026 from live reports.
# See research-26-nov.md for the sources and the rejected items.
# ---------------------------------------------------------------------------

MASTHEAD_TITLE = "THE WORLD IN ONE DAY"
MASTHEAD_DATE = "THURSDAY 26 NOVEMBER 2026"
MASTHEAD_SUB = "49 STORIES FROM EVERY REGION - VERIFIED FROM LIVE REPORTS"

HERO_KICKER = "HORMUZ - THE DAY'S BIG STORY"
HERO_HEAD = ["IRAN VOWS HORMUZ STAYS SHUT", "AS TANKERS BURN"]
HERO_SUB = ("TEHRAN SAYS HEAVY FIREPOWER WILL KEEP THE STRAIT CLOSED AFTER ITS "
            "GUARDS CLAIM TWO TANKERS, ONE A SUPERTANKER, HIT MINES NEAR KHASAB. "
            "BRENT JUMPS 3.5% TO $94.61 AS HOUTHI DRONES HIT A SAUDI REFINERY.")

# Each card: kicker, two title lines, body (wraps to at most 3 lines).
CARDS = [
    ("UKRAINE WAR",
     ["TSIRKON HITS KYIV", "DRONES HIT RUSSIA"],
     "HYPERSONICS, 113 DRONES HIT KYIV; UKRAINE HITS PLANTS IN RUSSIA."),
    ("TRADE",
     ["US TARIFFS HIT 14", "PARTNERS"],
     "USTR PROPOSES DUTIES UP TO 35% ON 14 ECONOMIES; CHINA CAPPED AT 20%."),
    ("SPACE",
     ["SPACEX GETS 1M", "SATELLITES"],
     "FCC CLEARS SPACEX TO LAUNCH 1M SATELLITES FOR ORBITAL AI DATA CENTRES."),
    ("EUROPE",
     ["EU SPLIT ON $49BN", "UKRAINE LOAN"],
     "LEADERS SPLIT ON BUDGET, $49BN LOAN; DE COS PICKED AS ECB CHIEF."),
    ("WEATHER",
     ["STORM STOPS MACYS", "PARADE"],
     "900,000 WITHOUT POWER AS STORM MOVES MACY'S PARADE TO SATURDAY."),
    ("SPORT",
     ["THANKSGIVING", "THRILLERS"],
     "BEARS WIN 39-35 ON LAST-SECOND TD; EAGLES STUN COWBOYS 39-38."),
]

# (UTC time, two label lines) for the timeline strip.
TIMELINE = [
    ("00:00 UTC", ["TSIRKON HITS", "KYIV"]),
    ("01:30 UTC", ["KOREA HIKES", "RATES"]),
    ("03:00 UTC", ["UKRAINE HITS", "PLANT"]),
    ("07:11 UTC", ["EGYPT TOLL", "NOW 31"]),
    ("18:00 UTC", ["BEARS-LIONS", "KICK OFF"]),
    ("23:05 UTC", ["IRAN VOWS", "HORMUZ SHUT"]),
]

BRIEF_HEAD = "THE DAY IN BRIEF - 42 STORIES"

# 42 brief headlines, one line each, in column order (14 per column).
BRIEFS = [
    "PRISONER SWAP AGREED",
    "ENVOYS FLY TO DUBLIN",
    "KUSHNER: PUTIN RESTRAINED",
    "US WANTS DEAL BY JANUARY",
    "N. KOREA HALTS MISSILES",
    "KIM VOWS MORE NUKES",
    "ISRAELI STRIKES KILL 10",
    "DRONES KILL 2 IN KUWAIT",
    "HOUTHI DRONE HITS JIZAN",
    "BLAST WEST OF DUBAI",
    "HORMUZ TRAFFIC DOWN 40%",
    "NETANYAHU: DROP CHARGE",
    "UKRAINE HIT 15 REFINERIES",
    "RUSSIAN LOSSES HIT RECORD",
    "GAO: MUNITIONS TAKE YEARS",
    "US PULLS BOMBERS FROM UK",
    "IRAN SLAMS US AI USE",
    "KOREA HIKES RATE TO 3.25%",
    "ASIA STOCKS REBOUND",
    "US GDP REVISED TO 4.3%",
    "TRUMP DEMANDS GDP PROBE",
    "NVIDIA ON CREDITWATCH",
    "BITCOIN NEARS $57,000",
    "NZ ELECTION DEADLOCKED",
    "GUINEA-BISSAU DELAYS VOTE",
    "CONGO EBOLA HITS 12,000",
    "BANGKOK BLAST HURTS 9",
    "BOGOR MINE: 13 DEAD",
    "EGYPT TOLL NOW 31",
    "UK MIGRATION AT 77,000",
    "GERMANY ARRESTS 2 IN PLOT",
    "DEPARDIEU TO STAND TRIAL",
    "MUMBAI MARKS 26/11",
    "MEXICO BLASTS DEA",
    "SENEGAL YOUTH FLEE",
    "ABREGO GARCIA IN SPAIN",
    "MYANMAR REJECTS ICJ PARTS",
    "5 NATIONS BUY 430 CV90S",
    "FAA GROUND STOP IN MIAMI",
    "ST. MARY'S STUNS UCLA",
    "ANDY TAYLOR DIES AT 65",
    "FED SEEN HIKING IN DEC.",
]

FOOTER = "THURSDAY 26 NOVEMBER 2026 - SOURCES: AP, REUTERS, BBC, AFP, UPI"


def render():
    c = Canvas(W, H, PAPER)

    # --- Masthead band -----------------------------------------------------
    c.rect(0, 0, W, 118, NAVY)
    c.rect(0, 118, W, 3, GOLD)
    c.text_centred(W // 2, 14, MASTHEAD_TITLE, 2, GOLD)
    c.text_centred(W // 2, 38, MASTHEAD_DATE, 5, WHITE)
    c.text_centred(W // 2, 90, MASTHEAD_SUB, 2, WHITE)

    # --- Hero --------------------------------------------------------------
    c.text(44, 140, HERO_KICKER, 2, RED)
    y = 166
    for line in HERO_HEAD:
        assert text_width(line, 4) <= 936, "hero headline too wide: " + line
        c.text(44, y, line, 4, INK)
        y += 32
    sub_lines = wrap(HERO_SUB, 936, 2)
    assert len(sub_lines) <= 3, "hero sub wraps to %d lines" % len(sub_lines)
    y = 238
    for line in sub_lines:
        c.text(44, y, line, 2, INK)
        y += 18
    c.rect(28, 304, 968, 2, RED)

    # --- Six cards (3 columns x 2 rows) ------------------------------------
    card_w, card_h = 314, 128
    for idx, (kicker, title, body) in enumerate(CARDS):
        col, row = idx % 3, idx // 3
        x = 28 + col * (card_w + 12)
        y0 = 316 + row * (card_h + 12)
        c.rect(x, y0, card_w, card_h, WHITE)
        c.rect(x, y0, card_w, 4, NAVY)
        # 1px outline
        c.rect(x, y0, card_w, 1, CARD_LINE)
        c.rect(x, y0 + card_h - 1, card_w, 1, CARD_LINE)
        c.rect(x, y0, 1, card_h, CARD_LINE)
        c.rect(x + card_w - 1, y0, 1, card_h, CARD_LINE)
        c.text(x + 10, y0 + 10, kicker, 2, RED)
        ty = y0 + 32
        for line in title:
            assert text_width(line, 3) <= 294, "card title too wide: " + line
            c.text(x + 10, ty, line, 3, INK)
            ty += 22
        body_lines = wrap(body, 294, 2)
        assert len(body_lines) <= 3, "card body wraps to %d lines: %r" % (
            len(body_lines), body)
        by = y0 + 80
        for line in body_lines:
            c.text(x + 10, by, line, 2, INK)
            by += 16

    # --- UTC timeline strip -------------------------------------------------
    c.rect(0, 596, W, 72, NAVY)
    for i, (when, labels) in enumerate(TIMELINE):
        sx = 28 + i * 161
        sw = 163 if i == 5 else 161
        cx = sx + sw // 2
        c.text_centred(cx, 606, when, 2, GOLD)
        ly = 628
        for line in labels:
            assert text_width(line, 2) <= 145, "timeline label too wide: " + line
            c.text_centred(cx, ly, line, 2, WHITE)
            ly += 16

    # --- The day in brief ----------------------------------------------------
    c.text(28, 682, BRIEF_HEAD, 2, INK)
    c.rect(28, 702, 968, 3, RED)
    for i, brief in enumerate(BRIEFS):
        col, row = i // 14, i % 14
        x = 28 + col * (314 + 12)
        y = 714 + row * 20
        assert text_width(brief, 2) <= 298, "brief too wide: " + brief
        c.rect(x, y + 3, 8, 8, RED)
        c.text(x + 14, y, brief, 2, INK)

    # --- Footer --------------------------------------------------------------
    c.text_centred(W // 2, 1000, FOOTER, 2, GRAY)
    return c


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "out")
    os.makedirs(out_dir, exist_ok=True)
    data = encode_png(render())
    path = os.path.join(out_dir, "entry.png")
    with open(path, "wb") as f:
        f.write(data)
    print("wrote %s (%d bytes)" % (path, len(data)))


if __name__ == "__main__":
    main()
