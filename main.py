"""Front page for 28 November 2026: six world-news stories drawn by code.

Pure Python standard library only. No network access. Deterministic:
every run writes the same bytes to entry.png.
"""

import os
import struct
import zlib

W = 1024
H = 1024

PAPER = (247, 244, 236)
WHITE = (255, 255, 255)
INK = (24, 24, 28)
GREY = (112, 107, 96)
CRIMSON = (166, 30, 46)
CRIMSON_DARK = (138, 32, 44)
SLATE = (74, 94, 124)
SLATE_DARK = (58, 74, 98)
SKY = (205, 223, 235)
GROUND = (172, 154, 124)
WALL = (246, 241, 228)
SMOKE = (126, 126, 126)
SUN = (240, 220, 140)
BORDER = (198, 190, 178)
TICKER_BG = (28, 28, 32)

# A 5x7 bitmap font, drawn fresh for this page. Rows are 5 pixels wide;
# "#" is ink, "." is empty. All copy on the page is set in capitals.
FONT = {
    " ": (".....", ".....", ".....", ".....", ".....", ".....", "....."),
    "!": ("..#..", "..#..", "..#..", "..#..", "..#..", ".....", "..#.."),
    '"': (".#.#.", ".#.#.", ".#.#.", ".....", ".....", ".....", "....."),
    "%": ("##..#", "##.#.", "...#.", "..#..", ".#...", "#.##.", "#..##"),
    "&": (".##..", "#..#.", "#..#.", ".#...", "#.#.#", "#..#.", ".##.#"),
    "'": ("..#..", "..#..", "..#..", ".....", ".....", ".....", "....."),
    "(": ("...##", "..#..", ".#...", ".#...", ".#...", "..#..", "...##"),
    ")": ("##...", "..#..", "...#.", "...#.", "...#.", "..#..", "##..."),
    "*": (".....", ".#.#.", "..#..", ".###.", "..#..", ".#.#.", "....."),
    "+": (".....", "..#..", "..#..", ".###.", "..#..", "..#..", "....."),
    ",": (".....", ".....", ".....", ".....", ".##..", ".##..", ".#..."),
    "-": (".....", ".....", ".....", ".###.", ".....", ".....", "....."),
    ".": (".....", ".....", ".....", ".....", ".....", ".##..", ".##.."),
    "/": ("....#", "....#", "...#.", "..#..", ".#...", "#....", "#...."),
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
    ":": (".....", ".##..", ".##..", ".....", ".##..", ".##..", "....."),
    ";": (".....", ".##..", ".##..", ".....", ".##..", ".##..", ".#..."),
    "=": (".....", ".....", ".###.", ".....", ".###.", ".....", "....."),
    "?": (".###.", "#...#", "....#", "...#.", "..#..", ".....", "..#.."),
    "A": (".###.", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"),
    "B": ("####.", "#...#", "#...#", "####.", "#...#", "#...#", "####."),
    "C": (".###.", "#...#", "#....", "#....", "#....", "#...#", ".###."),
    "D": ("####.", "#...#", "#...#", "#...#", "#...#", "#...#", "####."),
    "E": ("#####", "#....", "#....", "####.", "#....", "#....", "#####"),
    "F": ("#####", "#....", "#....", "####.", "#....", "#....", "#...."),
    "G": (".###.", "#...#", "#....", "#.###", "#...#", "#...#", ".###."),
    "H": ("#...#", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"),
    "I": (".###.", "..#..", "..#..", "..#..", "..#..", "..#..", ".###."),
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
    "|": ("..#..", "..#..", "..#..", "..#..", "..#..", "..#..", "..#.."),
}


class Canvas:
    """An RGB canvas backed by one flat bytearray."""

    def __init__(self, width, height, color):
        self.w = width
        self.h = height
        self.buf = bytearray(bytes(color) * (width * height))

    def fill(self, x, y, w, h, color):
        x0 = max(x, 0)
        y0 = max(y, 0)
        x1 = min(x + w, self.w)
        y1 = min(y + h, self.h)
        if x0 >= x1 or y0 >= y1:
            return
        row = bytes(color) * (x1 - x0)
        span = (x1 - x0) * 3
        for yy in range(y0, y1):
            start = (yy * self.w + x0) * 3
            self.buf[start:start + span] = row

    def px(self, x, y, color):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.buf[i] = color[0]
            self.buf[i + 1] = color[1]
            self.buf[i + 2] = color[2]

    def border(self, x, y, w, h, color, thick):
        self.fill(x, y, w, thick, color)
        self.fill(x, y + h - thick, w, thick, color)
        self.fill(x, y, thick, h, color)
        self.fill(x + w - thick, y, thick, h, color)

    def triangle(self, p0, p1, p2, color):
        pts = sorted((p0, p1, p2), key=lambda p: p[1])
        top = pts[0][1]
        bot = pts[2][1]
        edges = ((pts[0], pts[1]), (pts[1], pts[2]), (pts[0], pts[2]))
        for yy in range(top, bot + 1):
            hits = []
            for (ax, ay), (bx, by) in edges:
                if ay == by:
                    continue
                if min(ay, by) <= yy <= max(ay, by):
                    t = (yy - ay) / (by - ay)
                    hits.append(ax + t * (bx - ax))
            if len(hits) >= 2:
                x0 = int(min(hits))
                x1 = int(max(hits))
                self.fill(x0, yy, x1 - x0 + 1, 1, color)

    def disc(self, cx, cy, r, color):
        for dy in range(-r, r + 1):
            dx = int((r * r - dy * dy) ** 0.5)
            self.fill(cx - dx, cy + dy, 2 * dx + 1, 1, color)

    def text(self, x, y, s, scale, color):
        cx = x
        for ch in s:
            glyph = FONT.get(ch, FONT[" "])
            for row_i, row in enumerate(glyph):
                for col_i, bit in enumerate(row):
                    if bit == "#":
                        self.fill(cx + col_i * scale, y + row_i * scale,
                                  scale, scale, color)
            cx += 6 * scale
        return cx

    def text_width(self, s, scale):
        if not s:
            return 0
        return len(s) * 6 * scale - scale

    def text_centered(self, y, s, scale, color):
        x = (self.w - self.text_width(s, scale)) // 2
        self.text(x, y, s, scale, color)


def wrap_text(canvas, text, scale, max_w):
    lines = []
    current = ""
    for word in text.split(" "):
        trial = word if not current else current + " " + word
        if canvas.text_width(trial, scale) <= max_w or not current:
            current = trial
        else:
            lines.append(current)
            current = word
    if current:
        lines.append(current)
    return lines


def story_block(canvas, x, y, w, kicker, headline, deck, max_deck_lines=3):
    """Kicker + headline + deck inside a panel. Returns the bottom y."""
    canvas.text(x, y, kicker, 2, CRIMSON)
    hy = y + 22
    head_lines = wrap_text(canvas, headline, 2, w)
    for i, line in enumerate(head_lines):
        canvas.text(x, hy + i * 17, line, 2, INK)
    dy = hy + len(head_lines) * 17 + 8
    deck_lines = wrap_text(canvas, deck, 2, w)[:max_deck_lines]
    for i, line in enumerate(deck_lines):
        canvas.text(x, dy + i * 16, line, 2, INK)
    return dy + len(deck_lines) * 16


def panel(canvas, x, y, w, h):
    canvas.fill(x, y, w, h, WHITE)
    canvas.border(x, y, w, h, BORDER, 2)


def draw_lead_scene(canvas, x, y, w, h):
    """Mountains, a schoolhouse and a rising smoke plume for Kunar."""
    canvas.fill(x, y, w, h, SKY)
    canvas.disc(x + w - 40, y + 24, 18, SUN)
    canvas.triangle((x, y + h), (x + 150, y + 60), (x + 300, y + h), SLATE)
    canvas.triangle((x + 210, y + h), (x + 340, y + 90),
                    (x + w, y + h), SLATE_DARK)
    canvas.fill(x, y + h - 30, w, 30, GROUND)
    # schoolhouse: walls, roof, door, windows
    wx, wy, ww, wh = x + 110, y + 118, 180, 62
    canvas.fill(wx, wy, ww, wh, WALL)
    canvas.border(wx, wy, ww, wh, INK, 2)
    canvas.triangle((wx - 10, wy + 2), (wx + ww // 2, wy - 44),
                    (wx + ww + 10, wy + 2), CRIMSON_DARK)
    canvas.fill(wx + 78, wy + 32, 24, 28, INK)
    canvas.fill(wx + 18, wy + 16, 22, 18, INK)
    canvas.fill(wx + 140, wy + 16, 22, 18, INK)
    # smoke plume rising from behind the roof, kept inside the scene
    for (sx, sy, sr) in ((wx + 160, wy - 24, 13), (wx + 172, wy - 48, 16),
                         (wx + 186, wy - 72, 19), (wx + 200, wy - 94, 15)):
        canvas.disc(sx, sy, sr, SMOKE)


def draw_bars(canvas, x, y, rows, max_w):
    """Horizontal bars. rows are (label, value text, value number)."""
    top = max(v for _, _, v in rows)
    for i, (label, value_text, value) in enumerate(rows):
        ry = y + i * 28
        canvas.text(x, ry + 1, label, 2, INK)
        bw = max(4, int(value / top * max_w))
        bar_color = CRIMSON if i == 0 else SLATE
        canvas.fill(x + 100, ry + 2, bw, 14, bar_color)
        canvas.text(x + 100 + bw + 8, ry + 1, value_text, 2, INK)


def build_page():
    c = Canvas(W, H, PAPER)

    # Masthead.
    c.fill(0, 0, W, 76, CRIMSON)
    c.text_centered(10, "THE WORLD IN ONE IMAGE", 4, WHITE)
    c.text_centered(50, "SATURDAY 28 NOVEMBER 2026", 2, WHITE)

    # Lead story: Afghan school blast, full width, scene on the left.
    panel(c, 24, 88, 976, 264)
    c.text(40, 100, "LEAD | KUNAR, AFGHANISTAN", 2, CRIMSON)
    draw_lead_scene(c, 40, 126, 430, 210)
    lead_head = wrap_text(c, "BLAST AT AFGHAN SCHOOL KILLS 10, WOUNDS 110", 3, 484)
    for i, line in enumerate(lead_head):
        c.text(500, 126 + i * 24, line, 3, INK)
    lead_deck = wrap_text(
        c,
        "AN EXPLOSION AT A SCHOOL NEAR ASADABAD KILLED 10 PEOPLE AND "
        "WOUNDED 110, MOST OF THEM CHILDREN. THE BLAST CAME FROM A "
        "DEPOT OF MINING EXPLOSIVES NEXT DOOR.",
        2, 484)
    for i, line in enumerate(lead_deck):
        c.text(500, 186 + i * 17, line, 2, INK)
    c.text(500, 306, "AP - 28 NOVEMBER 2026", 2, GREY)

    # 2x2 grid: Taiwan, Victoria, Myanmar, Mackenzie.
    panel(c, 24, 364, 476, 156)
    story_block(c, 40, 376, 444, "TAIPEI | ELECTION",
                "TAIWAN VOTES, KMT HOLDS TAIPEI AS NUCLEAR IS BACKED",
                "CHIANG WAN-AN IS RE-ELECTED MAYOR. THE DPP GAINS "
                "GROUND AND VOTERS BACK A RETURN TO NUCLEAR POWER.")
    panel(c, 524, 364, 476, 156)
    story_block(c, 540, 376, 444, "MELBOURNE | ELECTION",
                "LANDSLIDE ENDS 12 YEARS OF LABOR IN VICTORIA",
                "JESS WILSON, 36, BECOMES THE FIRST ELECTED FEMALE "
                "PREMIER. LABOR LEADER BEN CARROLL LOSES HIS SEAT.")
    panel(c, 24, 532, 476, 156)
    story_block(c, 40, 544, 444, "MOE BYE | MYANMAR",
                "AIRSTRIKE ON WEDDING VENUE KILLS 21",
                "FIVE OF THE DEAD ARE CHILDREN AND 40 ARE WOUNDED. "
                "THE SECOND MASS-CASUALTY STRIKE IN THREE DAYS.")
    panel(c, 524, 532, 476, 156)
    story_block(c, 540, 544, 444, "MOMBASA | VERDICT",
                "CULT LEADER GUILTY OF 123 MORE DEATHS",
                "PAUL MACKENZIE TOLD FOLLOWERS TO FAST TO DEATH IN "
                "SHAKAHOLA. HE ALREADY SERVES 200 YEARS.")

    # Germany budget band with a bar chart.
    panel(c, 24, 700, 976, 172)
    c.text(40, 712, "BERLIN | BUDGET", 2, CRIMSON)
    ger_head = wrap_text(c, "GERMANY PASSES RECORD 556BN EURO BUDGET", 3, 600)
    for i, line in enumerate(ger_head):
        c.text(40, 734 + i * 24, line, 3, INK)
    ger_deck = wrap_text(
        c,
        "THE BUNDESTAG PASSES THE 2027 BUDGET 317-260. NEW BORROWING "
        "NEARS 210BN EUROS, THE SECOND-HIGHEST SINCE WWII.",
        2, 600)
    for i, line in enumerate(ger_deck):
        c.text(40, 792 + i * 17, line, 2, INK)
    c.text(680, 712, "BILLION EUROS", 2, INK)
    draw_bars(c, 680, 740, [
        ("BUDGET", "556", 556.0),
        ("BORROW", "210", 210.0),
        ("DEFENCE", "110", 110.0),
        ("UKRAINE", "11.6", 11.6),
    ], 150)

    # Ticker strip.
    c.fill(24, 884, 976, 54, TICKER_BG)
    c.text(40, 894,
           "SPAIN VOTES SUNDAY IN SNAP POLL - SAUDI DOWNS HOUTHI MISSILE AT RIYADH",
           2, WHITE)
    c.text(40, 912,
           "GAZA: STRIKE KILLS TWO MSF STAFF - PERU HELICOPTER CRASH KILLS 8",
           2, WHITE)

    # Footer.
    c.fill(24, 948, 976, 1, BORDER)
    c.text_centered(960, "DRAWN BY CODE - SIX STORIES - 28 NOVEMBER 2026",
                    2, GREY)
    return c


def _chunk(kind, data):
    out = struct.pack(">I", len(data)) + kind + data
    out += struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF)
    return out


def png_bytes(canvas):
    raw = b"".join(
        b"\x00" + bytes(canvas.buf[y * W * 3:(y + 1) * W * 3])
        for y in range(H)
    )
    ihdr = struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n"
            + _chunk(b"IHDR", ihdr)
            + _chunk(b"IDAT", zlib.compress(raw, 9))
            + _chunk(b"IEND", b""))


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    data = png_bytes(build_page())
    with open(os.path.join(out_dir, "entry.png"), "wb") as f:
        f.write(data)


if __name__ == "__main__":
    main()
