#!/usr/bin/env python3
"""News Image 28 Nov 2026 — stdlib-only renderer.

Draws a 1024x1024 broadsheet front page summing up Saturday 28 November 2026
in one image: 33 dated, numbered, sourced stories (13 illustrated cards + 20
one-line items), a world map with numbered pins, a UTC timeline, a numbers
strip and a date-check footer. Pure standard library (zlib/struct only), fully
deterministic: the same bytes on every run, no network, no fonts on disk.
The 5x7 bitmap font below is hand-drawn for this entry.
"""
import os
import struct
import zlib

W, H = 1024, 1024

# ---- palette ------------------------------------------------------------
PAPER = (246, 239, 221)
PANEL = (255, 253, 245)
INK = (27, 42, 74)        # navy
RED = (176, 58, 46)       # brick red
GOLD = (201, 162, 39)
GREEN = (46, 125, 50)     # CONFIRMED
AMBER = (176, 120, 20)    # OFFICIAL
ORANGE = (192, 86, 33)    # CLAIM
BLUE = (43, 108, 176)     # REPORTED
GREY = (90, 88, 80)
LIGHT = (233, 226, 205)
SKY = (168, 205, 225)
SEA = (140, 185, 205)

canvas = bytearray(PAPER[0] for _ in range(W * H * 3))
for _i in range(W * H):
    canvas[_i * 3] = PAPER[0]
    canvas[_i * 3 + 1] = PAPER[1]
    canvas[_i * 3 + 2] = PAPER[2]


def px(x, y, c):
    x, y = int(x), int(y)
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        canvas[i] = c[0]
        canvas[i + 1] = c[1]
        canvas[i + 2] = c[2]


def rect(x, y, w, h, c):
    x, y, w, h = int(x), int(y), int(w), int(h)
    x0, y0 = max(0, x), max(0, y)
    x1, y1 = min(W, x + w), min(H, y + h)
    for yy in range(y0, y1):
        base = (yy * W + x0) * 3
        for xx in range(x0, x1):
            i = base + (xx - x0) * 3
            canvas[i] = c[0]
            canvas[i + 1] = c[1]
            canvas[i + 2] = c[2]


def frame(x, y, w, h, c, t=1):
    rect(x, y, w, t, c)
    rect(x, y + h - t, w, t, c)
    rect(x, y, t, h, c)
    rect(x + w - t, y, t, h, c)


def hline(x0, x1, y, c, t=1):
    for yy in range(y, y + t):
        for xx in range(max(0, x0), min(W, x1)):
            px(xx, yy, c)


def line(x0, y0, x1, y1, c):
    x0, y0, x1, y1 = int(x0), int(y0), int(x1), int(y1)
    dx, dy = abs(x1 - x0), abs(y1 - y0)
    sx = 1 if x0 < x1 else -1
    sy = 1 if y0 < y1 else -1
    err = dx - dy
    while True:
        px(x0, y0, c)
        if x0 == x1 and y0 == y1:
            break
        e2 = 2 * err
        if e2 > -dy:
            err -= dy
            x0 += sx
        if e2 < dx:
            err += dx
            y0 += sy


def circle(cx, cy, r, c, fill=True):
    for yy in range(cy - r, cy + r + 1):
        for xx in range(cx - r, cx + r + 1):
            d = (xx - cx) ** 2 + (yy - cy) ** 2
            if fill and d <= r * r:
                px(xx, yy, c)
            elif not fill and r * r - 2 * r <= d <= r * r:
                px(xx, yy, c)


def poly(points, c):
    """Scanline fill of a simple polygon (list of (x, y))."""
    if len(points) < 3:
        return
    points = [(int(px_), int(py_)) for px_, py_ in points]
    ys = [p[1] for p in points]
    for y in range(max(0, min(ys)), min(H, max(ys) + 1)):
        xs = []
        n = len(points)
        for i in range(n):
            x0, y0 = points[i]
            x1, y1 = points[(i + 1) % n]
            if (y0 <= y < y1) or (y1 <= y < y0):
                xs.append(x0 + (y - y0) * (x1 - x0) / (y1 - y0))
        xs.sort()
        for k in range(0, len(xs) - 1, 2):
            for xx in range(max(0, int(xs[k])), min(W, int(xs[k + 1]) + 1)):
                px(xx, y, c)


def tri(x0, y0, x1, y1, x2, y2, c):
    poly([(x0, y0), (x1, y1), (x2, y2)], c)


def burst(cx, cy, r0, r1, n, c):
    """Starburst: n spikes alternating radii."""
    import math
    pts = []
    for i in range(n * 2):
        a = math.pi * i / n
        r = r1 if i % 2 == 0 else r0
        pts.append((int(cx + r * math.cos(a)), int(cy + r * math.sin(a))))
    poly(pts, c)


def save_png(path):
    raw = bytearray()
    stride = W * 3
    for y in range(H):
        raw.append(0)
        raw += canvas[y * stride:(y + 1) * stride]
    comp = zlib.compress(bytes(raw), 9)

    def chunk(typ, data):
        out = struct.pack(">I", len(data)) + typ + data
        return out + struct.pack(">I", zlib.crc32(typ + data) & 0xFFFFFFFF)

    ihdr = struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)
    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", ihdr)
    png += chunk(b"IDAT", comp)
    png += chunk(b"IEND", b"")
    with open(path, "wb") as f:
        f.write(png)
    return len(png)

# ---- 5x7 bitmap font (hand-drawn) ---------------------------------------
# Each glyph: 7 rows, one byte per row, bit 4 = leftmost pixel.
# Written as 14 hex chars: "0E11111F111111" = A.
FONT = {
    "A": "0E11111F111111", "B": "1E11111E11111E", "C": "0E11101010110E",
    "D": "1E11111111111E", "E": "1F10101E10101F", "F": "1F10101E101010",
    "G": "0E11101711110F", "H": "1111111F111111", "I": "0E04040404040E",
    "J": "0702020202120C", "K": "11121418141211", "L": "1010101010101F",
    "M": "111B1515111111", "N": "11191513111111", "O": "0E11111111110E",
    "P": "1E11111E101010", "Q": "0E11111115120D", "R": "1E11111E141211",
    "S": "0F10100E01011E", "T": "1F040404040404", "U": "1111111111110E",
    "V": "11111111110A04", "W": "1111111515150A", "X": "11110A040A1111",
    "Y": "11110A04040404", "Z": "1F01020408101F",
    "0": "0E11131519110E", "1": "040C040404040E", "2": "0E11010608101F",
    "3": "1F02040201110E", "4": "02060A121F0202", "5": "1F101E0101110E",
    "6": "0608101E11110E", "7": "1F010204080808", "8": "0E11110E11110E",
    "9": "0E11110F01020C",
    " ": "00000000000000", ".": "00000000000C0C", ",": "000000000C0408",
    "-": "0000000E000000", "'": "04040800000000", '"': "0A0A0A00000000",
    ":": "000C0C000C0C00", ";": "000C0C000C0408", "!": "04040404040004",
    "?": "0E110102040004", "/": "01020204080810", "%": "191A0204081519",
    "+": "0004041F040400", "(": "02040808080402", ")": "08040202020408",
    "&": "0C12140815120D", "=": "00001F001F0000", "$": "040F140E051E04",
    "_": "0000000000001F", "•": "00000C0C0C0000", "—": "0000001F000000",
    ">": "08040201020408", "<": "02040810080402", "[": "0E08080808080E",
    "]": "0E02020202020E", "*": "0004150E150400",
}
GLYPHS = {k: bytes.fromhex(v) for k, v in FONT.items()}
BLANK = bytes(7)


def glyph_rows(ch):
    return GLYPHS.get(ch, GLYPHS.get(ch.upper(), BLANK))


def text_w(s, scale):
    return len(s) * 6 * scale - scale


def draw_text(x, y, s, scale, color, bold=False):
    """Draw text at top-left (x, y). Returns width in px."""
    cx = x
    for ch in s:
        rows = glyph_rows(ch)
        for r in range(7):
            bits = rows[r]
            for b in range(5):
                if bits & (1 << (4 - b)):
                    rect(cx + b * scale, y + r * scale, scale, scale, color)
                    if bold and scale >= 2:
                        rect(cx + b * scale + 1, y + r * scale, scale, scale, color)
        cx += 6 * scale
    return cx - x - scale


def text_center(cx, y, s, scale, color, bold=False):
    w = text_w(s, scale)
    return draw_text(cx - w // 2, y, s, scale, color, bold)


def wrap(s, max_w, scale):
    """Greedy word wrap to pixel width; returns list of lines."""
    words = s.split(" ")
    lines, cur = [], ""
    for wd in words:
        trial = (cur + " " + wd).strip()
        if text_w(trial, scale) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = wd
    if cur:
        lines.append(cur)
    return lines


def draw_lines(x, y, lines, scale, color, leading=None, bold=False):
    lh = (7 + 2) * scale if leading is None else leading
    for i, ln in enumerate(lines):
        draw_text(x, y + i * lh, ln, scale, color, bold)
    return y + len(lines) * lh

# ---- stories (researched 28 Nov 2026; see ../research-v1.md) -------------
# card: (num, kicker, loc, badge, headline, deck, source, region, scene)
BADGE_C = {"CONFIRMED": GREEN, "OFFICIAL": AMBER, "CLAIM": ORANGE,
           "REPORTED": BLUE}
CARDS = [
    (1, "DISASTER", "KUNAR, AFGHANISTAN", "CONFIRMED",
     "BLAST BESIDE SCHOOL KILLS 10 PUPILS",
     "Explosion at a depot storing mining explosives beside a school in "
     "Asadabad kills 10 students and wounds about 110, most of them "
     "children.",
     "AP, BBC", "ASIA", "kunar"),
    (2, "CONFLICT", "SHAN STATE, MYANMAR", "REPORTED",
     "AIRSTRIKES KILL DOZENS AT WEDDING",
     "Military jets hit a wedding venue in the northeast, killing about "
     "20, and a market in the west, in days of strikes on civilian "
     "places.",
     "Guardian, BBC", "ASIA", "myanmar"),
    (3, "CONFLICT", "RIYADH, SAUDI ARABIA", "CONFIRMED",
     "HOUTHI MISSILE AT RIYADH SHOT DOWN",
     "Saudi defences intercept a cruise missile aimed at the capital, the "
     "third weapon type fired in 72 hours. Houthis claim airport and "
     "refinery hits.",
     "Straits Times, CBS", "MIDDLE EAST", "riyadh"),
    (4, "POLITICS", "MADRID, SPAIN", "REPORTED",
     "SPAIN VOTES IN SNAP ELECTION SUNDAY",
     "Spaniards vote Sunday. Polls put the PP ahead of Sanchez's "
     "Socialists, with Vox third.",
     "NPR, Guardian", "EUROPE", "spain"),
    (5, "POLITICS", "TAIPEI, TAIWAN", "CONFIRMED",
     "KMT HOLDS TAIPEI AS DPP SURGES",
     "KMT holds Taipei as Chiang Wan-an is re-elected; the DPP nearly "
     "doubles its areas.",
     "Japan Times, France 24", "ASIA", "taiwan"),
    (6, "POLITICS", "MELBOURNE", "CONFIRMED",
     "LABOR LOSES VICTORIA AFTER 12 YEARS",
     "Coalition ends 12 years of Labor; Jess Wilson is first woman "
     "premier.",
     "Guardian, ABC", "OCEANIA", "victoria"),
    (7, "CONFLICT", "KYIV, UKRAINE", "CLAIM",
     "RUSSIA SAYS IT DOWNED 1,246 DRONES",
     "Moscow claims 1,246 drones downed; nine killed in Ukraine, seven "
     "in Nizhyn.",
     "Reuters, CBS", "EUROPE", "drones"),
    (8, "CONFLICT", "GULF OF OMAN", "OFFICIAL",
     "US DISABLES SHIP IN IRAN BLOCKADE",
     "US disables the Pacific Archer; Tehran's rial hits a record low.",
     "Japan Times, PBS", "MIDDLE EAST", "ship"),
    (9, "CONFLICT", "GAZA CITY", "CONFIRMED",
     "ISRAELI STRIKE KILLS TWO MSF GUARDS",
     "Two MSF guards killed outside a Gaza clinic; WHO chief condemns "
     "the strike.",
     "BBC, CBS", "MIDDLE EAST", "gaza"),
    (10, "MARKETS", "NEW YORK, USA", "CONFIRMED",
     "WALL ST REBOUNDS ON BLACK FRIDAY",
     "S&P 500 up 1.6%, Nasdaq up 2.31% as AI fears ease; Black Friday "
     "sales hit a record.",
     "UPI", "AMERICAS", "markets"),
    (11, "ENERGY", "STRAIT OF HORMUZ", "REPORTED",
     "BRENT NEAR $91 AS SUPPLY TIGHTENS",
     "Brent near $91 as Houthi attacks tighten supply; airlines feel "
     "fuel costs.",
     "OilPrice, CNBC", "MIDDLE EAST", "oil"),
    (12, "SPORT", "MANCHESTER", "CONFIRMED",
     "BRENTFORD THRASH MAN UTD 4-0",
     "Brentford stun Man Utd 4-0 in Pochettino's first game; Wilson "
     "scores twice.",
     "TNT Sports", "EUROPE", "football"),
    (13, "DISASTER", "LOS ANGELES", "CONFIRMED",
     "M5.0 QUAKE OFF LOS ANGELES COAST",
     "M5.0 quake off LA coast; a plane aborts landing, no major damage.",
     "Guardian, Le Monde", "AMERICAS", "quake"),
]

# also-on: (num, country, one line, region)
ALSO = [
    (14, "ISRAEL", "Netanyahu offers rotating premiership, lets Eisenkot serve first.", "MIDDLE EAST"),
    (15, "FALKLANDS", "Tribunal rejects Argentina bid to halt oil drilling, 18-3.", "AMERICAS"),
    (16, "UKRAINE", "Zelensky calls Trump-Putin friendship 'strange' on BBC.", "EUROPE"),
    (17, "EU", "Leaders fail to agree 2028-2034 long-term budget.", "EUROPE"),
    (18, "UK", "Energy bills set to rise 26% in January.", "EUROPE"),
    (19, "NORWAY", "Norse Atlantic files for bankruptcy on fuel costs.", "EUROPE"),
    (20, "CHINA", "Shanghai stocks jump 3.7%; Hang Seng up 2.1%.", "ASIA"),
    (21, "UGANDA", "Africa's first mRNA Ebola vaccine trial begins.", "AFRICA"),
    (22, "CANARY IS.", "14 migrants found dead on boat off Spain.", "EUROPE"),
    (23, "KENYA", "Cult leader Mackenzie guilty over 123 starvation deaths.", "AFRICA"),
    (24, "ALBANIA", "Student protests turn violent; 30+ injured in Tirana.", "EUROPE"),
    (25, "CANADA", "Top court upholds Quebec religious-symbols ban.", "AMERICAS"),
    (26, "CHINA", "Denisovan remains and unknown archaic lineage found.", "ASIA"),
    (27, "PERU", "El Nino floods kill 34 in Ecuador since August.", "AMERICAS"),
    (28, "UK", "Pensions department confirms cyber-attack attempt.", "EUROPE"),
    (29, "N. KOREA", "Hackers laundering $6.3bn crypto haul, largest ever.", "ASIA"),
    (30, "UK", "Net migration falls to 77,000, lowest in ~30 years.", "EUROPE"),
    (31, "FRANCE", "S&P keeps A+ rating, cuts outlook to negative.", "EUROPE"),
    (32, "GERMANY", "Largest defence spending approved since Cold War.", "EUROPE"),
    (33, "SPACE", "Black-hole jet imaged; Escapade probes photo Earth.", "SPACE"),
]

UTC = [
    ("00:00", "Taiwan polls open"),
    ("04:30", "Kunar school blast"),
    ("07:00", "Victoria polls close"),
    ("15:00", "Brentford kick off"),
    ("20:00", "MSF confirms Gaza deaths"),
]

NUMBERS = [
    ("1,246", "drones downed"),
    ("10", "pupils killed"),
    ("$91", "Brent a barrel"),
    ("+1.6%", "S&P 500"),
    ("77,000", "UK net migrants"),
]

REGIONS = [("ASIA", 6), ("EUROPE", 13), ("MIDDLE EAST", 5), ("AFRICA", 2),
           ("AMERICAS", 5), ("OCEANIA", 1), ("SPACE", 1)]

# map pins: (story num, lon, lat)
PINS = [(1, 70.5, 34.9), (2, 96.0, 21.0), (3, 46.7, 24.6), (4, -3.7, 40.4),
        (5, 121.5, 25.0), (6, 145.0, -37.8), (7, 31.5, 50.5), (8, 58.0, 24.0),
        (9, 34.5, 31.5), (10, -74.0, 40.7), (11, 56.5, 26.5),
        (12, -2.2, 53.5), (13, -118.4, 34.0)]

# ---- illustrations --------------------------------------------------------
def chip(cx, cy, text, scale, bg, fg=(255, 255, 255)):
    w = text_w(text, scale) + 10
    h = 7 * scale + 6
    rect(cx - w // 2, cy - h // 2, w, h, bg)
    frame(cx - w // 2, cy - h // 2, w, h, (0, 0, 0))
    draw_text(cx - w // 2 + 5, cy - h // 2 + 3, text, scale, fg, bold=True)


def scene_kunar(x, y, w, h):
    rect(x, y, w, h, (232, 214, 176))
    poly([(x, y + h), (x + w * 0.3, y + h * 0.35), (x + w * 0.55, y + h),
          (x + w * 0.8, y + h * 0.4), (x + w, y + h)], (150, 130, 105))
    rect(x + w // 2 - 52, y + h - 46, 104, 46, (250, 244, 228))
    tri(x + w // 2 - 58, y + h - 46, x + w // 2 + 58, y + h - 46,
        x + w // 2, y + h - 62, RED)
    for i in range(4):
        rect(x + w // 2 - 42 + i * 24, y + h - 38, 14, 12, INK)
    burst(x + w // 2 + 62, y + 34, 12, 26, 8, (230, 120, 30))
    circle(x + w // 2 + 62, y + 34, 10, (250, 200, 60))
    chip(x + w // 2 - 8, y + 18, "10 KILLED", 1, RED)


def scene_myanmar(x, y, w, h):
    rect(x, y, w, h, (250, 226, 190))
    circle(x + w - 34, y + 24, 16, (220, 90, 50))
    for i, ww in enumerate((70, 52, 36, 22)):
        yy = y + h - 22 - i * 14
        tri(x + w // 2 - ww // 2, yy, x + w // 2 + ww // 2, yy,
            x + w // 2, yy - 12, (178, 134, 60))
    rect(x + w // 2 - 5, y + h - 24, 10, 24, (120, 85, 40))
    for i, sx in enumerate((x + 30, x + 70, x + w - 60)):
        circle(sx, y + 26 + i * 8, 10, (120, 118, 110))
        circle(sx + 8, y + 18 + i * 8, 8, (140, 138, 130))
    chip(x + w // 2, y + 16, "~20 DEAD", 1, RED)


def scene_riyadh(x, y, w, h):
    rect(x, y, w, h, (30, 45, 80))
    for i in range(14):
        circle(x + (i * 47) % w, y + 8 + (i * 13) % 22, 1, (255, 255, 255))
    for i, (bx, bh) in enumerate(((8, 52), (34, 74), (64, 46), (92, 88),
                                  (124, 60), (152, 96), (184, 54), (212, 80),
                                  (244, 62), (272, 72))):
        rect(x + bx, y + h - 20 - bh, 20, bh + 20, (70, 95, 130))
        for wy in range(0, bh, 12):
            rect(x + bx + 4, y + h - 16 - wy, 4, 6, (250, 220, 120))
    line(x + 20, y + 18, x + w // 2, y + h // 2, (255, 255, 255))
    line(x + w - 20, y + 10, x + w // 2, y + h // 2, (255, 180, 80))
    burst(x + w // 2, y + h // 2, 8, 20, 8, (250, 200, 60))
    chip(x + w // 2, y + 14, "INTERCEPTED", 1, GREEN)


def scene_spain(x, y, w, h):
    rect(x, y, w, h, (250, 240, 210))
    rect(x, y, w, 12, (200, 40, 40))
    rect(x, y + 12, w, 12, (250, 210, 60))
    rect(x, y + 24, w, 12, (200, 40, 40))
    rect(x + w // 2 - 46, y + h - 58, 92, 58, (120, 30, 30))
    rect(x + w // 2 - 52, y + h - 64, 104, 8, (90, 20, 20))
    rect(x + w // 2 - 10, y + h - 78, 20, 16, (255, 253, 245))
    rect(x + w // 2 - 26, y + 44, 52, 34, (255, 253, 245))
    frame(x + w // 2 - 26, y + 44, 52, 34, INK)
    hline(x + w // 2 - 20, x + w // 2 + 20, y + 54, INK)
    hline(x + w // 2 - 20, x + w // 2 + 20, y + 62, INK)
    hline(x + w // 2 - 20, x + w // 2 + 8, y + 70, INK)
    chip(x + w // 2, y + h - 12, "VOTES SUNDAY", 1, RED)


def scene_taiwan(x, y, w, h):
    rect(x, y, w, h, (170, 205, 230))
    poly([(x + w * 0.45, y + 12), (x + w * 0.62, y + 18), (x + w * 0.58, y + 45),
          (x + w * 0.66, y + 70), (x + w * 0.52, y + h - 8), (x + w * 0.42, y + 60),
          (x + w * 0.38, y + 30)], (60, 140, 80))
    circle(x + w - 40, y + 22, 14, (250, 210, 60))
    rect(x + 16, y + h - 44, 64, 44, (200, 60, 50))
    rect(x + 10, y + h - 50, 76, 8, (170, 40, 40))
    rect(x + 40, y + h - 62, 16, 14, (255, 253, 245))
    chip(x + w // 2 + 30, y + 16, "KMT HOLDS", 1, INK)


def scene_victoria(x, y, w, h):
    rect(x, y, w, h, (210, 225, 245))
    rect(x + 30, y + h - 52, w - 60, 52, (240, 238, 225))
    tri(x + 30, y + h - 52, x + w - 30, y + h - 52, x + w // 2, y + h - 76, INK)
    circle(x + w // 2, y + h - 66, 8, GOLD)
    for i in range(5):
        rect(x + 44 + i * ((w - 88) // 5), y + h - 44, 10, 44, INK)
    rect(x + w // 2 - 30, y + 14, 60, 26, (255, 253, 245))
    frame(x + w // 2 - 30, y + 14, 60, 26, INK)
    draw_text(x + w // 2 - 22, y + 20, "VOTE 1", 1, RED, bold=True)
    chip(x + w // 2, y + h - 10, "12 YRS END", 1, RED)


def scene_drones(x, y, w, h):
    rect(x, y, w, h, (18, 24, 48))
    for i in range(20):
        circle(x + (i * 53) % w, y + 6 + (i * 17) % 30, 1, (255, 255, 255))
    for i, (dx, dy) in enumerate(((40, 30), (120, 18), (200, 38), (260, 22))):
        rect(x + dx, y + dy, 16, 4, (160, 170, 190))
        rect(x + dx + 6, y + dy + 4, 4, 6, (160, 170, 190))
        hline(x + dx - 4, x + dx + 20, y + dy - 2, (200, 210, 220))
    burst(x + w - 46, y + h - 30, 8, 18, 8, (250, 140, 40))
    rect(x, y + h - 16, w, 16, (40, 45, 60))
    for i in range(6):
        rect(x + 10 + i * 48, y + h - 30, 22, 30, (60, 65, 85))
    chip(x + w // 2, y + 14, "1,246 DOWNED", 1, ORANGE)


def scene_ship(x, y, w, h):
    rect(x, y, w, h, (200, 225, 240))
    rect(x, y + h * 0.55, w, h * 0.45, (40, 90, 130))
    for i in range(4):
        line(x + 8 + i * 44, y + h * 0.62, x + 26 + i * 44, y + h * 0.62,
             (255, 255, 255))
    rect(x + 30, y + h * 0.34, 120, 24, (150, 40, 35))
    rect(x + 46, y + h * 0.2, 52, 16, (240, 238, 225))
    rect(x + 106, y + h * 0.24, 34, 12, (240, 238, 225))
    for i in range(3):
        rect(x + 38 + i * 38, y + h * 0.34 - 15, 32, 15,
             (200, 160, 60) if i % 2 else (60, 120, 160))
    burst(x + w - 30, y + 44, 7, 16, 8, (250, 140, 40))
    line(x + w - 30, y + 44, x + 130, y + h * 0.32, (120, 120, 120))
    chip(x + 52, y + 14, "BLOCKADE", 1, INK)


def scene_gaza(x, y, w, h):
    rect(x, y, w, h, (235, 225, 205))
    rect(x + 30, y + 26, 120, h - 40, (245, 240, 228))
    frame(x + 30, y + 26, 120, h - 40, INK)
    rect(x + 76, y + 32, 28, 28, (255, 255, 255))
    frame(x + 76, y + 32, 28, 28, RED)
    rect(x + 86, y + 36, 8, 20, RED)
    rect(x + 80, y + 42, 20, 8, RED)
    for i in range(3):
        rect(x + 42, y + 34 + i * 12, 20, 8, INK)
        rect(x + 118, y + 34 + i * 12, 20, 8, INK)
    poly([(x + 152, y + h), (x + 164, y + 52), (x + 176, y + h)],
         (150, 145, 135))
    poly([(x + 172, y + h), (x + 182, y + 58), (x + 190, y + h)],
         (165, 160, 150))
    chip(x + w // 2, y + 12, "2 MSF DEAD", 1, RED)


def scene_markets(x, y, w, h):
    rect(x, y, w, h, (235, 245, 235))
    for i in range(4):
        hline(x + 14, x + w - 14, y + 18 + i * 22, LIGHT)
    rect(x + 30, y + h - 34, 18, 16, (120, 160, 120))
    rect(x + 62, y + h - 46, 18, 28, (100, 150, 110))
    rect(x + 94, y + h - 58, 18, 40, (80, 140, 100))
    rect(x + 126, y + h - 74, 18, 56, (60, 130, 90))
    line(x + 24, y + h - 30, x + w - 30, y + 22, GREEN)
    line(x + w - 30, y + 22, x + w - 44, y + 24, GREEN)
    line(x + w - 30, y + 22, x + w - 32, y + 36, GREEN)
    tri(x + w - 34, y + 20, x + w - 18, y + 24, x + w - 30, y + 34, GREEN)
    chip(x + w // 2, y + 12, "+1.6% S&P", 1, GREEN)


def scene_oil(x, y, w, h):
    rect(x, y, w, h, (245, 225, 185))
    circle(x + w - 40, y + 26, 18, (250, 200, 60))
    rect(x + 20, y + h - 30, w - 40, 30, (120, 95, 60))
    line(x + 40, y + h - 30, x + 90, y + h - 66, INK)
    line(x + 90, y + h - 66, x + 140, y + h - 44, INK)
    tri(x + 90, y + h - 66, x + 98, y + h - 66, x + 94, y + h - 76, INK)
    rect(x + 122, y + h - 58, 26, 28, (60, 60, 70))
    rect(x + 122, y + h - 50, 26, 4, (200, 200, 200))
    rect(x + 154, y + h - 58, 26, 28, (90, 30, 30))
    rect(x + 154, y + h - 50, 26, 4, (200, 200, 200))
    chip(x + w // 2, y + 14, "$90.84", 1, INK)


def scene_football(x, y, w, h):
    rect(x, y, w, h, (50, 140, 70))
    for i in range(5):
        rect(x, y + i * (h // 5), w, h // 10, (60, 155, 80))
    rect(x + 14, y + 12, w - 28, h - 24, (255, 255, 255))
    rect(x + 17, y + 15, w - 34, h - 30, (50, 140, 70))
    line(x + w // 2, y + 15, x + w // 2, y + h - 15, (255, 255, 255))
    circle(x + w // 2, y + h // 2, 16, (255, 255, 255), fill=False)
    circle(x + w - 52, y + h // 2, 14, (250, 250, 250))
    poly([(x + w - 52, y + h // 2 - 14), (x + w - 38, y + h // 2 - 4),
          (x + w - 40, y + h // 2 + 12), (x + w - 60, y + h // 2 + 8),
          (x + w - 64, y + h // 2 - 6)], (30, 30, 30))
    chip(x + w // 2 - 20, y + 14, "0-4", 2, (255, 255, 255), fg=INK)


def scene_quake(x, y, w, h):
    rect(x, y, w, h, (225, 215, 190))
    for i, (bx, bh, tilt) in enumerate(((24, 54, 0), (66, 72, 6), (116, 48, -5),
                                        (160, 66, 0), (210, 58, 4), (256, 44, 0))):
        poly([(x + bx, y + h - 24), (x + bx + tilt, y + h - 24 - bh),
              (x + bx + 34 + tilt, y + h - 24 - bh), (x + bx + 34, y + h - 24)],
             (90, 95, 110))
        for wy in range(0, bh - 8, 12):
            wyy = y + h - 34 - wy
            if wyy < y + 4:
                break
            rect(x + bx + 6, wyy, 6, 7, (250, 220, 120))
    line(x + 10, y + h - 24, x + 90, y + h - 18, INK)
    line(x + 90, y + h - 18, x + 150, y + h - 30, INK)
    line(x + 150, y + h - 30, x + 210, y + h - 20, INK)
    line(x + 210, y + h - 20, x + w - 10, y + h - 26, INK)
    line(x + 20, y + 22, x + 60, y + 22, RED)
    line(x + 60, y + 22, x + 80, y + 12, RED)
    line(x + 80, y + 12, x + 100, y + 30, RED)
    line(x + 100, y + 30, x + 120, y + 14, RED)
    line(x + 120, y + 14, x + 150, y + 24, RED)
    chip(x + w // 2 + 60, y + 14, "M5.0", 1, RED)


SCENES = {"kunar": scene_kunar, "myanmar": scene_myanmar, "riyadh": scene_riyadh,
          "spain": scene_spain, "taiwan": scene_taiwan, "victoria": scene_victoria,
          "drones": scene_drones, "ship": scene_ship, "gaza": scene_gaza,
          "markets": scene_markets, "oil": scene_oil, "football": scene_football,
          "quake": scene_quake}

# ---- layout ----------------------------------------------------------------
MX = 12
RIGHT = W - MX


def badge(x_right, y, text):
    w = text_w(text, 1) + 8
    rect(x_right - w, y, w, 11, BADGE_C[text])
    draw_text(x_right - w + 4, y + 2, text, 1, (255, 255, 255), bold=True)
    return w


def draw_card(x, y, w, h, card, lead):
    num, kicker, loc, bdg, head, deck, src, region, scene = card
    rect(x, y, w, h, PANEL)
    frame(x, y, w, h, INK)
    ill_h = 120 if lead else 84
    SCENES[scene](x + 1, y + 1, w - 2, ill_h)
    ix, iw = x + 8, w - 16
    ly = y + ill_h + 8
    loc_txt = "%d %s" % (num, loc)
    bw = text_w(bdg, 1) + 8
    if text_w(loc_txt, 1) + 4 + bw > iw:
        raise ValueError("loc+badge overflow card %d" % num)
    draw_text(ix, ly, loc_txt, 1, RED, bold=True)
    badge(x + w - 8, ly, bdg)
    hscale = 2 if lead else 1
    hlines = wrap(head, iw, hscale)
    if len(hlines) > 2:
        raise ValueError("headline overflow card %d: %r" % (num, hlines))
    hy = ly + 13
    draw_lines(ix, hy, hlines, hscale, INK, bold=True)
    dlines = wrap(deck, iw, 1)
    if len(dlines) > 3:
        raise ValueError("deck overflow card %d: %r" % (num, dlines))
    dy = hy + len(hlines) * (7 + 2) * hscale + 4
    draw_lines(ix, dy, dlines, 1, (40, 40, 40))
    sy = dy + len(dlines) * 9 + 4
    if sy + 7 > y + h - 8:
        raise ValueError("card %d text too low" % num)
    draw_text(ix, sy, "SOURCE: " + src.upper(), 1, GREY)


# ---- world map --------------------------------------------------------------
CONTINENTS = [
    [(-168, 66), (-140, 70), (-125, 72), (-110, 73), (-95, 80), (-85, 70),
     (-80, 73), (-65, 60), (-55, 47), (-70, 42), (-75, 35), (-80, 26),
     (-85, 30), (-95, 29), (-105, 22), (-110, 24), (-120, 34), (-125, 40),
     (-125, 49), (-140, 60), (-155, 58), (-165, 60)],
    [(-80, 10), (-70, 12), (-60, 5), (-50, 0), (-40, -5), (-35, -10),
     (-40, -20), (-48, -28), (-58, -35), (-65, -45), (-70, -55), (-73, -40),
     (-73, -20), (-80, -5), (-80, 5)],
    [(-17, 15), (-10, 30), (0, 36), (10, 37), (20, 32), (32, 31), (35, 28),
     (40, 15), (48, 11), (51, 10), (43, 0), (40, -10), (35, -20), (32, -29),
     (20, -35), (15, -30), (12, -18), (9, -2), (9, 4), (-8, 5), (-15, 11)],
    [(-10, 36), (-9, 43), (-2, 48), (0, 50), (5, 53), (8, 57), (10, 59),
     (18, 56), (21, 55), (28, 59), (30, 60), (35, 65), (45, 68), (60, 70),
     (75, 73), (90, 75), (110, 74), (130, 72), (150, 70), (170, 66),
     (178, 65), (170, 60), (160, 55), (150, 59), (140, 45), (135, 35),
     (130, 31), (122, 30), (120, 25), (110, 20), (105, 10), (100, 8),
     (95, 15), (90, 22), (85, 20), (80, 10), (75, 8), (70, 20), (65, 25),
     (60, 25), (55, 26), (50, 29), (48, 30), (45, 28), (40, 30), (35, 36),
     (30, 36), (25, 40), (20, 40), (15, 44), (10, 44), (5, 43), (0, 40),
     (-2, 37), (-9, 37)],
    [(113, -22), (114, -30), (115, -35), (120, -34), (130, -32), (135, -35),
     (140, -38), (145, -38), (150, -37), (153, -32), (150, -25), (146, -19),
     (142, -15), (142, -11), (136, -12), (132, -12), (130, -13), (126, -14),
     (122, -17), (118, -20), (114, -22)],
    [(-5, 50), (-3, 53), (-5, 56), (-2, 58), (0, 53), (1, 51), (-3, 50)],
    [(130, 31), (133, 34), (137, 35), (140, 38), (141, 42), (143, 44),
     (141, 40), (139, 37), (135, 33), (131, 31)],
    [(167, -45), (170, -42), (174, -39), (177, -38), (175, -40),
     (172, -43), (168, -46)],
]


def draw_map(x, y, w, h):
    rect(x, y, w, h, (198, 220, 236))
    frame(x, y, w, h, INK)
    for cont in CONTINENTS:
        pts = [(x + int((lon + 180) / 360 * w),
                y + int((85 - lat) / 145 * h)) for lon, lat in cont]
        poly(pts, (206, 196, 152))
    for num, lon, lat in PINS:
        px_ = x + int((lon + 180) / 360 * w)
        py_ = y + int((85 - lat) / 145 * h)
        circle(px_, py_, 6, RED)
        draw_text(px_ - (5 if num < 10 else 6), py_ - 3, str(num), 1,
                  (255, 255, 255), bold=True)
    burst(x + w - 22, y + 16, 4, 10, 5, GOLD)
    draw_text(x + w - 40, y + 12, "33", 1, INK, bold=True)

def main():
    # ---- masthead ----
    text_center(W // 2, 10, "33 STORIES • 7 REGIONS • ALL FROM THIS SATURDAY",
                1, RED, bold=True)
    text_center(W // 2, 24, "SATURDAY 28 NOVEMBER 2026", 4, INK, bold=True)
    hline(MX, RIGHT, 58, INK, 2)
    hline(MX, RIGHT, 62, INK, 1)
    text_center(W // 2, 68,
                "SCHOOL BLAST IN KUNAR • SPAIN VOTES SUNDAY • TAIWAN DECIDES",
                1, RED)
    # ---- region chips ----
    chip_w = []
    for name, n in REGIONS:
        chip_w.append(text_w("%s %d" % (name, n), 1) + 12)
    total = sum(chip_w) + 6 * (len(chip_w) - 1)
    cx = (W - total) // 2
    for (name, n), cw in zip(REGIONS, chip_w):
        rect(cx, 84, cw, 18, PANEL)
        frame(cx, 84, cw, 18, INK)
        draw_text(cx + 6, 89, "%s %d" % (name, n), 1, INK, bold=True)
        cx += cw + 6
    # ---- UTC strip ----
    rect(MX, 108, RIGHT - MX, 28, INK)
    draw_text(MX + 10, 117, "THE DAY IN UTC", 1, (255, 255, 255), bold=True)
    ex = MX + 118
    slot = (RIGHT - MX - 118) // len(UTC)
    for t, ev in UTC:
        draw_text(ex, 117, t, 1, GOLD, bold=True)
        draw_text(ex + 34, 117, ev.upper(), 1, (255, 255, 255))
        ex += slot
    # ---- cards ----
    lead_y, lead_h = 142, 244
    for i, card in enumerate(CARDS[:3]):
        draw_card(MX + i * 328, lead_y, 320, lead_h, card, True)
    med_y1, med_y2, med_h = 392, 572, 174
    for i, card in enumerate(CARDS[3:8]):
        draw_card(MX + i * 200, med_y1, 192, med_h, card, False)
    for i, card in enumerate(CARDS[8:13]):
        draw_card(MX + i * 200, med_y2, 192, med_h, card, False)
    # ---- bottom: map + also on ----
    by = 752
    draw_text(MX, by + 2, "WHERE IT HAPPENED", 1, INK, bold=True)
    draw_map(MX, by + 16, 488, 128)
    draw_text(MX, by + 150,
              "PINS 1-13 MATCH STORY NUMBERS • STAR = 33, SPACE", 1, GREY)
    ax = 512
    draw_text(ax, by + 2, "ALSO ON SATURDAY", 1, INK, bold=True)
    col_w = 244
    for i, (num, country, line, region) in enumerate(ALSO):
        col = i // 10
        row = i % 10
        ix = ax + col * (col_w + 8)
        iy = by + 16 + row * 13
        draw_text(ix, iy, str(num), 1, RED, bold=True)
        rest = "%s - %s" % (country, line)
        maxw = col_w - 18
        if text_w(rest, 1) > maxw:
            while text_w(rest + "...", 1) > maxw and len(rest) > 4:
                rest = rest[:-1]
            rest = rest.rsplit(" ", 1)[0] + "..." if " " in rest else rest + "..."
        draw_text(ix + 18, iy, rest, 1, (40, 40, 40))
    # ---- numbers strip ----
    ny = 928
    rect(MX, ny, RIGHT - MX, 34, INK)
    draw_text(MX + 10, ny + 13, "THE DAY IN NUMBERS", 1, (255, 255, 255),
              bold=True)
    nx = MX + 158
    slot = (RIGHT - MX - 158) // len(NUMBERS)
    for val, lab in NUMBERS:
        draw_text(nx, ny + 7, val, 2, GOLD, bold=True)
        draw_text(nx, ny + 23, lab.upper(), 1, (255, 255, 255))
        nx += slot
    # ---- footer / date check ----
    fy = 970
    draw_text(MX, fy,
              "DATE CHECK - LEFT OUT ON PURPOSE: ARGENTINA PRINT BAN (26 NOV) "
              "• UN HUNGER WARNING (27 NOV) • FRANCE RECESSION (27 NOV)",
              1, GREY)
    draw_text(MX, fy + 11,
              "NOT YET: SPAIN RESULT (SUNDAY) • ISRAEL COALITION TALKS "
              "(SUNDAY) • INDIA DELIMITATION BILL",
              1, GREY)
    draw_text(MX, fy + 22,
              "CONFIRMED = 2+ OUTLETS • OFFICIAL = AUTHORITY • REPORTED = ONE "
              "OUTLET • CLAIM = ONE SIDE | SOURCES: AP, REUTERS, BBC, GUARDIAN, CBS",
              1, GREY)
    text_center(W // 2, fy + 33,
                "33 STORIES IN ONE PICTURE • MAKE.FUN NEWS-IMAGE-20261128 • "
                "ORIGINAL DRAWINGS, NOT PHOTOGRAPHS",
                1, RED, bold=True)
    # ---- deterministic paper grain (paper areas only) ----
    for yy in range(H):
        base = yy * W * 3
        for xx in range(W):
            i = base + xx * 3
            r0, g0, b0 = canvas[i], canvas[i + 1], canvas[i + 2]
            if (r0, g0, b0) == PAPER:
                n = (((xx * 73856093) ^ (yy * 19349663) ^ 0x9E3779B9)
                     % 7) - 3
                canvas[i] = max(0, min(255, r0 + n))
                canvas[i + 1] = max(0, min(255, g0 + n))
                canvas[i + 2] = max(0, min(255, b0 + n))
    outdir = os.environ.get("MAKEFUN_OUTPUT_DIR", "out")
    os.makedirs(outdir, exist_ok=True)
    path = os.path.join(outdir, "entry.png")
    size = save_png(path)
    print("wrote %s (%d bytes)" % (path, size))


if __name__ == "__main__":
    main()
