# The World in One Page: Sunday 29 November 2026.
#
# A single self-contained Python 3 program (standard library only) that draws
# a 1024x1024 newspaper front page summing up the world's news of Sunday
# 29 November 2026 and writes it to $MAKEFUN_OUTPUT_DIR/entry.png (or
# /output/entry.png). No network, no files read, no randomness: every run
# writes the same bytes.
#
# The six stories are the day's most consequential reports, as reported on
# 29 November 2026: Taiwan's local elections and nuclear referendum, Spain's
# snap general election, tankers hitting mines in the Strait of Hormuz, Spain
# reaching the Davis Cup final, hackers breaching the US Air Force's Cloud One
# platform, and the deadly depot blast beside a school in Kunar, Afghanistan.
# A ticker along the foot carries four more stories reported the same day.

import os
import struct
import zlib

WIDTH = 1024
HEIGHT = 1024

# ---------------------------------------------------------------- palette
PAPER = (246, 241, 229)
INK = (26, 26, 26)
PANEL = (255, 255, 255)
PANEL_LINE = (120, 110, 95)
NAVY = (20, 38, 77)
RED = (179, 38, 30)
TEAL = (15, 118, 110)
GREEN = (22, 101, 52)
PURPLE = (107, 33, 168)
SLATE = (71, 85, 105)
GOLD = (180, 83, 9)
SKY = (186, 214, 235)
SEA = (46, 92, 138)
SAND = (232, 220, 196)
LIGHT = (238, 232, 216)

# ---------------------------------------------------------------- 5x7 font
# Each glyph is seven rows; each row is five bits, bit 4 is the left pixel.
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
    "2": (0x0E, 0x11, 0x01, 0x02, 0x04, 0x08, 0x1F),
    "3": (0x1F, 0x02, 0x04, 0x02, 0x01, 0x11, 0x0E),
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
    "!": (0x04, 0x04, 0x04, 0x04, 0x04, 0, 0x04),
    "?": (0x0E, 0x11, 0x01, 0x02, 0x04, 0, 0x04),
    "-": (0, 0, 0, 0x1F, 0, 0, 0),
    "(": (0x02, 0x04, 0x08, 0x08, 0x08, 0x04, 0x02),
    ")": (0x08, 0x04, 0x02, 0x02, 0x02, 0x04, 0x08),
    "%": (0x19, 0x19, 0x02, 0x04, 0x08, 0x13, 0x13),
    "$": (0x04, 0x0F, 0x14, 0x0E, 0x05, 0x1E, 0x04),
    "/": (0x01, 0x01, 0x02, 0x04, 0x08, 0x10, 0x10),
    "&": (0x0C, 0x12, 0x14, 0x08, 0x15, 0x12, 0x0D),
    "+": (0, 0x04, 0x04, 0x1F, 0x04, 0x04, 0),
    "=": (0, 0, 0x1F, 0, 0x1F, 0, 0),
    '"': (0x0A, 0x0A, 0x0A, 0, 0, 0, 0),
    "•": (0, 0x04, 0x0E, 0x0E, 0x0E, 0x04, 0),
}


def text_width(text, scale):
    return len(text) * 6 * scale


def wrap_text(text, max_chars):
    """Greedy word wrap into lines of at most max_chars characters."""
    words = text.split(" ")
    lines = []
    cur = ""
    for word in words:
        if not cur:
            cur = word
        elif len(cur) + 1 + len(word) <= max_chars:
            cur += " " + word
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


# ---------------------------------------------------------------- canvas
class Canvas:
    def __init__(self, width, height, background):
        self.w = width
        self.h = height
        self.px = bytearray(background * (width * height))

    def set(self, x, y, color):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i], self.px[i + 1], self.px[i + 2] = color

    def fill_rect(self, x, y, w, h, color):
        x0 = max(0, x)
        y0 = max(0, y)
        x1 = min(self.w, x + w)
        y1 = min(self.h, y + h)
        for yy in range(y0, y1):
            base = (yy * self.w + x0) * 3
            for xx in range(x0, x1):
                i = base + (xx - x0) * 3
                self.px[i], self.px[i + 1], self.px[i + 2] = color

    def rect(self, x, y, w, h, color, thick=1):
        self.fill_rect(x, y, w, thick, color)
        self.fill_rect(x, y + h - thick, w, thick, color)
        self.fill_rect(x, y, thick, h, color)
        self.fill_rect(x + w - thick, y, thick, h, color)

    def hline(self, x, y, w, color, thick=1):
        self.fill_rect(x, y, w, thick, color)

    def vline(self, x, y, h, color, thick=1):
        self.fill_rect(x, y, thick, h, color)

    def line(self, x0, y0, x1, y1, color, thick=1):
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        while True:
            self.fill_rect(x0, y0, thick, thick, color)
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
            dx = int((r * r - (yy - cy) * (yy - cy)) ** 0.5)
            self.fill_rect(cx - dx, yy, 2 * dx + 1, 1, color)

    def ring(self, cx, cy, r, color, thick=2):
        for yy in range(cy - r, cy + r + 1):
            dy = yy - cy
            outer = int((r * r - dy * dy) ** 0.5)
            inner = int(max(0, (r - thick) * (r - thick) - dy * dy) ** 0.5)
            self.fill_rect(cx - outer, yy, outer - inner, 1, color)
            self.fill_rect(cx + inner + 1, yy, outer - inner, 1, color)

    def triangle(self, x0, y0, x1, y1, x2, y2, color):
        # Filled triangle by scanline interpolation.
        pts = sorted([(x0, y0), (x1, y1), (x2, y2)], key=lambda p: p[1])
        (ax, ay), (bx, by), (cx, cy) = pts
        for y in range(ay, cy + 1):
            if y < by:
                xa = ax + (bx - ax) * (y - ay) / max(1, by - ay)
                xb = ax + (cx - ax) * (y - ay) / max(1, cy - ay)
            else:
                xa = bx + (cx - bx) * (y - by) / max(1, cy - by)
                xb = ax + (cx - ax) * (y - ay) / max(1, cy - ay)
            lo, hi = int(min(xa, xb)), int(max(xa, xb))
            self.fill_rect(lo, y, hi - lo + 1, 1, color)

    def starburst(self, cx, cy, r_outer, r_inner, color, spikes=12):
        import math

        pts = []
        for i in range(spikes * 2):
            r = r_outer if i % 2 == 0 else r_inner
            a = math.pi * i / spikes - math.pi / 2
            pts.append((cx + int(r * math.cos(a)), cy + int(r * math.sin(a))))
        for i in range(len(pts)):
            x0, y0 = pts[i]
            x1, y1 = pts[(i + 1) % len(pts)]
            self.triangle(cx, cy, x0, y0, x1, y1, color)

    def text(self, x, y, s, scale, color):
        cx = x
        for ch in s:
            glyph = FONT.get(ch, FONT["?"])
            for row in range(7):
                bits = glyph[row]
                for col in range(5):
                    if bits & (1 << (4 - col)):
                        self.fill_rect(cx + col * scale, y + row * scale,
                                       scale, scale, color)
            cx += 6 * scale
        return cx

    def text_centered(self, cx, y, s, scale, color):
        self.text(cx - text_width(s, scale) // 2, y, s, scale, color)

    def paragraph(self, x, y, s, scale, color, max_chars, line_gap=4):
        lines = wrap_text(s, max_chars)
        for line in lines:
            self.text(x, y, line, scale, color)
            y += 7 * scale + line_gap
        return y


# ---------------------------------------------------------------- pictures
def draw_ballot_box(cv, x, y, w, h, box_color, paper_color):
    """A ballot box with a paper slip going in and a check mark."""
    cv.fill_rect(x, y + h // 3, w, 2 * h // 3, box_color)
    cv.fill_rect(x, y + h // 3, w, 5, INK)
    cv.fill_rect(x + w // 4, y + h // 3 + 1, w // 2, 3, PAPER)
    # paper slip rising out of the slot
    cv.fill_rect(x + w // 2 - 14, y, 28, h // 3 + 6, paper_color)
    cv.rect(x + w // 2 - 14, y, 28, h // 3 + 6, INK, 2)
    # check mark on the slip
    cv.line(x + w // 2 - 9, y + 18, x + w // 2 - 2, y + 26, RED, 3)
    cv.line(x + w // 2 - 2, y + 26, x + w // 2 + 10, y + 8, RED, 3)
    cv.rect(x, y + h // 3, w, 2 * h // 3, INK, 2)


def draw_flag_spain(cv, x, y, w, h):
    cv.fill_rect(x, y, w, h // 4, RED)
    cv.fill_rect(x, y + h // 4, w, h // 2, (255, 196, 0))
    cv.fill_rect(x, y + 3 * h // 4, w, h - 3 * h // 4, RED)
    cv.rect(x, y, w, h, INK, 2)


def draw_tanker(cv, x, y, w, h):
    """A tanker on waves with a red blast star above it."""
    cv.starburst(x + w // 2, y + 14, 26, 12, RED)
    cv.fill_rect(x + 6, y + h - 52, w - 12, 22, NAVY)  # hull
    cv.triangle(x + 6, y + h - 52, x + w - 6, y + h - 52,
                x + w - 6, y + h - 30, NAVY)
    cv.fill_rect(x + 12, y + h - 74, 18, 22, NAVY)     # bridge
    cv.fill_rect(x + 34, y + h - 66, 14, 14, (200, 60, 50))
    cv.fill_rect(x + 52, y + h - 66, 14, 14, (220, 180, 60))
    cv.fill_rect(x + 70, y + h - 66, 14, 14, (60, 140, 90))
    for i, wy in enumerate((y + h - 22, y + h - 12, y + h - 2)):
        cv.hline(x + (i % 2) * 8, wy, w - 8, SEA, 3)


def draw_tennis(cv, x, y, w, h):
    """A tennis ball over court lines."""
    cx, cy, r = x + w // 2, y + 44, 34
    cv.disc(cx, cy, r, (190, 220, 60))
    cv.ring(cx, cy, r, INK, 2)
    cv.line(cx - 26, cy - 20, cx - 8, cy, INK, 3)
    cv.line(cx - 8, cy, cx - 26, cy + 20, INK, 3)
    cv.line(cx + 26, cy - 20, cx + 8, cy, INK, 3)
    cv.line(cx + 8, cy, cx + 26, cy + 20, INK, 3)
    # court
    cv.fill_rect(x + 8, y + h - 34, w - 16, 26, (70, 130, 90))
    cv.hline(x + 8, y + h - 34, w - 16, PAPER, 2)
    cv.hline(x + 8, y + h - 8, w - 16, PAPER, 2)
    cv.vline(x + w // 2, y + h - 34, 26, PAPER, 2)


def draw_cloud(cv, x, y, w, h):
    """A cloud with a warning triangle."""
    cv.disc(x + 34, y + 46, 22, SKY)
    cv.disc(x + 58, y + 36, 28, SKY)
    cv.disc(x + 84, y + 48, 20, SKY)
    cv.fill_rect(x + 14, y + 46, 92, 26, SKY)
    cv.disc(x + 34, y + 46, 22, SKY)
    cv.rect(x + 10, y + 10, w - 20, 66, INK, 0)
    # warning triangle
    tx, ty = x + w // 2, y + h - 44
    cv.triangle(tx - 30, ty + 26, tx + 30, ty + 26, tx, ty - 24, (255, 196, 0))
    cv.triangle(tx - 26, ty + 22, tx + 26, ty + 22, tx, ty - 18, INK)
    cv.triangle(tx - 24, ty + 21, tx + 24, ty + 21, tx, ty - 16, (255, 196, 0))
    cv.fill_rect(tx - 2, ty - 8, 4, 16, INK)
    cv.fill_rect(tx - 2, ty + 12, 4, 4, INK)


def draw_school(cv, x, y, w, h):
    """A small schoolhouse with a blast star above it."""
    cv.starburst(x + w // 2, y + 16, 24, 11, (200, 60, 50))
    cv.fill_rect(x + 16, y + h - 58, w - 32, 48, (214, 196, 168))
    cv.triangle(x + 8, y + h - 58, x + w - 8, y + h - 58,
                x + w // 2, y + h - 82, RED)
    cv.fill_rect(x + w // 2 - 10, y + h - 34, 20, 24, INK)
    cv.fill_rect(x + 24, y + h - 48, 14, 12, SKY)
    cv.fill_rect(x + w - 38, y + h - 48, 14, 12, SKY)
    cv.rect(x + 16, y + h - 58, w - 32, 48, INK, 2)


# ---------------------------------------------------------------- stories
# (kicker, tag, colour, headline, body, picture)
STORIES = [
    ("TAIWAN", "ELECTION", TEAL,
     "KMT WINS TAIWAN LOCALS, NUCLEAR VOTE PASSES",
     "KMT TAKES 11 OF 22 MAYOR AND COUNTY POSTS. DPP 10, ONE "
     "INDEPENDENT. THE NUCLEAR REFERENDUM PASSES 62%: 7.43M YES TO 4.56M NO.",
     "ballot"),
    ("SPAIN", "ELECTION DAY", RED,
     "SPAIN VOTES TODAY IN SNAP GENERAL ELECTION",
     "38.7 MILLION VOTERS DECIDE 350 SEATS IN CONGRESS. 176 NEEDED "
     "FOR A MAJORITY. POLLS OPEN 09:00 TO 20:00 CET.",
     "flag"),
    ("STRAIT OF HORMUZ", "TANKERS", NAVY,
     "TWO MORE TANKERS HIT MINES, STRAIT STAYS SHUT",
     "THE BLASTS COME NEAR KHASAB PORT. IRAN SAYS THE STRAIT WILL "
     "REMAIN CLOSED UNTIL ITS CONDITIONS ARE MET.",
     "tanker"),
    ("DAVIS CUP", "SPORT", GREEN,
     "SPAIN SWEEPS BRITAIN 2-0, INTO THE DAVIS CUP FINAL",
     "ALCARAZ BEATS FERY 6-2, 6-1 IN BOLOGNA AFTER JODAR BEATS NORRIE. "
     "SPAIN PLAYS FOR THE TITLE NEXT.",
     "tennis"),
    ("UNITED STATES", "CYBERATTACK", PURPLE,
     "HACKERS BREACH US AIR FORCE FLAGSHIP CLOUD",
     "REUTERS: INTRUDERS GOT INTO CLOUD ONE, THE PLATFORM RUN BY "
     "MICROSOFT, AMAZON, ORACLE AND ALPHABET. CRITICAL PARTS UNHARMED.",
     "cloud"),
    ("AFGHANISTAN", "KUNAR", SLATE,
     "BLAST BESIDE A SCHOOL KILLS 10, WOUNDS 110",
     "AN EXPLOSION AT A MINING-EXPLOSIVES DEPOT IN ASADABAD, KUNAR. "
     "MOST OF THE WOUNDED ARE CHILDREN.",
     "school"),
]

TICKER = ("NETANYAHU OFFERS RIVAL EISENKOT FIRST TURN AS PM IN A UNITY DEAL  "
          "•  MAGNITUDE 5 QUAKE HITS CALIFORNIA  •  BLACK FRIDAY ONLINE SALES "
          "HIT A RECORD $13.1BN, UP 11%  •  WHO WARNS OF MEASLES IMMUNITY "
          "GAPS IN SOUTH-EAST ASIA")


def draw_panel(cv, x, y, w, h, story):
    kicker, tag, color, headline, body, picture = story
    cv.fill_rect(x, y, w, h, PANEL)
    cv.rect(x, y, w, h, PANEL_LINE, 2)
    # kicker band
    cv.fill_rect(x + 2, y + 2, w - 4, 26, color)
    cv.text(x + 12, y + 8, kicker, 2, PAPER)
    tag_w = text_width(tag, 2)
    cv.text(x + w - 12 - tag_w, y + 8, tag, 2, (255, 220, 150))
    # picture box on the right
    px, py, pw, ph = x + w - 128, y + 40, 116, 118
    cv.fill_rect(px, py, pw, ph, LIGHT)
    cv.rect(px, py, pw, ph, PANEL_LINE, 1)
    if picture == "ballot":
        draw_ballot_box(cv, px + 18, py + 14, 80, 76, color, PAPER)
        cv.text_centered(px + pw // 2, py + 94, "62% YES", 2, RED)
    elif picture == "flag":
        draw_flag_spain(cv, px + 13, py + 18, 90, 56)
        cv.text_centered(px + pw // 2, py + 84, "38.7M", 2, INK)
        cv.text_centered(px + pw // 2, py + 100, "VOTERS", 2, INK)
    elif picture == "tanker":
        draw_tanker(cv, px + 4, py + 4, pw - 8, ph - 8)
    elif picture == "tennis":
        draw_tennis(cv, px + 4, py + 4, pw - 8, ph - 8)
    elif picture == "cloud":
        draw_cloud(cv, px + 4, py + 4, pw - 8, ph - 8)
    elif picture == "school":
        draw_school(cv, px + 4, py + 4, pw - 8, ph - 8)
    # headline + body on the left
    tx = x + 12
    tw = w - 128 - 24
    max_chars = tw // (6 * 3)
    hy = y + 40
    for line in wrap_text(headline, max_chars):
        cv.text(tx, hy, line, 3, INK)
        hy += 7 * 3 + 5
    by = hy + 6
    max_body = tw // (6 * 2)
    cv.paragraph(tx, by, body, 2, (60, 58, 52), max_body, line_gap=3)


def build():
    cv = Canvas(WIDTH, HEIGHT, PAPER)
    # outer frame
    cv.rect(8, 8, WIDTH - 16, HEIGHT - 16, INK, 3)
    # masthead
    cv.text_centered(WIDTH // 2, 30, "THE WORLD IN ONE PAGE", 5, INK)
    cv.hline(48, 82, WIDTH - 96, RED, 3)
    cv.text_centered(WIDTH // 2, 94, "SUNDAY, 29 NOVEMBER 2026", 2, NAVY)
    cv.text_centered(WIDTH // 2, 116, "SIX STORIES FROM AROUND THE WORLD",
                     2, (90, 84, 72))
    cv.hline(48, 142, WIDTH - 96, INK, 2)
    cv.hline(48, 146, WIDTH - 96, INK, 1)
    # story grid: 2 columns x 3 rows
    gx, gy = 24, 158
    pw, ph = 482, 216
    gap = 12
    for i, story in enumerate(STORIES):
        col = i % 2
        row = i // 2
        draw_panel(cv, gx + col * (pw + gap), gy + row * (ph + gap),
                   pw, ph, story)
    # ticker
    ty = gy + 3 * ph + 2 * gap + 12
    cv.fill_rect(24, ty, WIDTH - 48, 84, NAVY)
    cv.text(36, ty + 10, "ALSO TODAY", 2, (255, 196, 0))
    cv.paragraph(36, ty + 34, TICKER, 2, PAPER, (WIDTH - 72) // 12, line_gap=3)
    # footer
    fy = ty + 84 + 12
    cv.text_centered(WIDTH // 2, fy,
                     "ALL EVENTS HAPPENED OR WERE FIRST REPORTED ON 29 NOVEMBER 2026",
                     1, (90, 84, 72))
    return cv


# ---------------------------------------------------------------- PNG writer
def chunk(kind, data):
    out = struct.pack(">I", len(data)) + kind + data
    out += struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF)
    return out


def write_png(cv, path):
    raw = bytearray()
    for yy in range(cv.h):
        raw.append(0)  # filter: none
        start = yy * cv.w * 3
        raw += cv.px[start:start + cv.w * 3]
    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", struct.pack(">IIBBBBB", cv.w, cv.h, 8, 2, 0, 0, 0))
    png += chunk(b"IDAT", zlib.compress(bytes(raw), 9))
    png += chunk(b"IEND", b"")
    with open(path, "wb") as f:
        f.write(png)
    return len(png)


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.png")
    size = write_png(build(), path)
    if size > 1048576:
        raise SystemExit("entry.png is %d bytes, over the 1 MiB cap" % size)
    print("wrote %s (%d bytes, %dx%d)" % (path, size, WIDTH, HEIGHT))


if __name__ == "__main__":
    main()
