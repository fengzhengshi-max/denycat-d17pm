#!/usr/bin/env python3
"""Deny Everything: The Cat on the Keyboard.

Pure-stdlib rasterizer (no PIL in the sandbox): draws one 1024x1024 PNG
to /output/entry.png. A fat orange cat sprawled on a keyboard, caught
mid-crime, one paw still mashing the keys, the other raised in a shrug,
wide innocent eyes looking away, gibberish glowing on the monitor --
and the email to the boss already SENT.
"""
import math, os, struct, zlib

W = H = 1024
SS = 2                      # supersample for anti-aliasing
SW, SH = W * SS, H * SS
buf = bytearray(SW * SH * 3)

def C(hexs):
    return bytes(int(hexs[i:i+2], 16) for i in (0, 2, 4))

INK    = C("2b1a12")   # outline brown-black
WALL_T = C("123c46"); WALL_B = C("0a2731")
GLOW   = C("bfe8d8")
SCREEN = C("eafaf0"); SCREEN2 = C("d3f0dd")
FRAME  = C("1c242e"); FRAME2 = C("2e3a47")
DESK   = C("7a4a2b"); DESK_D = C("5d371f")
KB     = C("33404f"); KB_D = C("232e3a")
KEY    = C("e8edf2"); KEY_D = C("c3ccd6"); KEY_HOT = C("ffd23f")
CAT    = C("f59a3c"); CAT_D = C("dd7d22"); CAT_L = C("ffc27a")
CREAM  = C("fff3e0"); PINK = C("ff9db0"); NOSE = C("e85d75")
WHITE  = C("ffffff"); RED = C("e63946"); TEAL = C("1b7f79")
TEXT   = C("17352e"); TEXT2 = C("4d7a6c")

def put(x, y, col):
    if 0 <= x < SW and 0 <= y < SH:
        i = (y * SW + x) * 3
        buf[i:i+3] = col

def hline(x0, x1, y, col):
    x0 = max(0, x0); x1 = min(SW - 1, x1)
    if x1 < x0 or not (0 <= y < SH):
        return
    i = (y * SW + x0) * 3
    buf[i:i + (x1 - x0 + 1) * 3] = col * (x1 - x0 + 1)

def rect(x0, y0, x1, y1, col):
    for y in range(int(y0 * SS), int(y1 * SS) + 1):
        hline(int(x0 * SS), int(x1 * SS), y, col)

def ellipse(cx, cy, rx, ry, col, rot=0.0):
    cx, cy, rx, ry = cx * SS, cy * SS, rx * SS, ry * SS
    cr, sr = math.cos(rot), math.sin(rot)
    ext = math.hypot(rx, ry)
    for y in range(int(cy - ext), int(cy + ext) + 1):
        dy = y - cy
        # solve row span of rotated ellipse
        # ( (dx*cr+dy*sr)/rx )^2 + ( (-dx*sr+dy*cr)/ry )^2 = 1
        a = (cr / rx) ** 2 + (sr / ry) ** 2
        b = 2 * dy * (cr * sr / rx ** 2 - sr * cr / ry ** 2)
        c = (dy * sr / rx) ** 2 + (dy * cr / ry) ** 2 - 1
        disc = b * b - 4 * a * c
        if disc < 0:
            continue
        sq = math.sqrt(disc)
        hline(int(cx + (-b - sq) / (2 * a)), int(cx + (-b + sq) / (2 * a)), y, col)

def poly(pts, col):
    p = [(x * SS, y * SS) for x, y in pts]
    ys = [q[1] for q in p]
    for y in range(int(min(ys)), int(max(ys)) + 1):
        xs = []
        for i in range(len(p)):
            x0, y0 = p[i]; x1, y1 = p[(i + 1) % len(p)]
            if (y0 <= y < y1) or (y1 <= y < y0):
                xs.append(x0 + (y - y0) * (x1 - x0) / (y1 - y0))
        xs.sort()
        for i in range(0, len(xs) - 1, 2):
            hline(int(xs[i]), int(xs[i + 1]), y, col)

def rrect(x0, y0, x1, y1, r, col):
    rect(x0 + r, y0, x1 - r, y1, col)
    rect(x0, y0 + r, x1, y1 - r, col)
    for cx, cy in ((x0 + r, y0 + r), (x1 - r, y0 + r), (x0 + r, y1 - r), (x1 - r, y1 - r)):
        ellipse(cx, cy, r, r, col)

def line(x0, y0, x1, y1, wdt, col):
    dx, dy = x1 - x0, y1 - y0
    L = math.hypot(dx, dy) or 1
    nx, ny = -dy / L * wdt / 2, dx / L * wdt / 2
    poly([(x0 + nx, y0 + ny), (x1 + nx, y1 + ny), (x1 - nx, y1 - ny), (x0 - nx, y0 - ny)], col)
    ellipse(x0, y0, wdt / 2, wdt / 2, col)
    ellipse(x1, y1, wdt / 2, wdt / 2, col)

def arc(cx, cy, r, a0, a1, wdt, col, ry=None):
    ry = r if ry is None else ry
    steps = max(8, int(abs(a1 - a0) * r / 4))
    prev = None
    for i in range(steps + 1):
        a = a0 + (a1 - a0) * i / steps
        pt = (cx + r * math.cos(a), cy + ry * math.sin(a))
        if prev:
            line(prev[0], prev[1], pt[0], pt[1], wdt, col)
        prev = pt

# ---- tiny 5x7 bitmap font (only glyphs we need) ----
FONT = {
 'A':"01110 10001 10001 11111 10001 10001 10001",'B':"11110 10001 10001 11110 10001 10001 11110",
 'C':"01110 10001 10000 10000 10000 10001 01110",'D':"11100 10010 10001 10001 10001 10010 11100",
 'E':"11111 10000 10000 11110 10000 10000 11111",'F':"11111 10000 10000 11110 10000 10000 10000",
 'G':"01110 10001 10000 10111 10001 10001 01111",'H':"10001 10001 10001 11111 10001 10001 10001",
 'I':"01110 00100 00100 00100 00100 00100 01110",'J':"00111 00010 00010 00010 00010 10010 01100",
 'K':"10001 10010 10100 11000 10100 10010 10001",'L':"10000 10000 10000 10000 10000 10000 11111",
 'M':"10001 11011 10101 10101 10001 10001 10001",'N':"10001 11001 10101 10011 10001 10001 10001",
 'O':"01110 10001 10001 10001 10001 10001 01110",'P':"11110 10001 10001 11110 10000 10000 10000",
 'Q':"01110 10001 10001 10001 10101 10010 01101",'R':"11110 10001 10001 11110 10100 10010 10001",
 'S':"01111 10000 10000 01110 00001 00001 11110",'T':"11111 00100 00100 00100 00100 00100 00100",
 'U':"10001 10001 10001 10001 10001 10001 01110",'V':"10001 10001 10001 10001 10001 01010 00100",
 'W':"10001 10001 10001 10101 10101 10101 01010",'X':"10001 01010 00100 00100 00100 01010 10001",
 'Y':"10001 10001 01010 00100 00100 00100 00100",'Z':"11111 00001 00010 00100 01000 10000 11111",
 '0':"01110 10001 10011 10101 11001 10001 01110",'1':"00100 01100 00100 00100 00100 00100 01110",
 '2':"01110 10001 00001 00110 01000 10000 11111",'3':"11111 00010 00100 00010 00001 10001 01110",
 '4':"00010 00110 01010 10010 11111 00010 00010",'5':"11111 10000 11110 00001 00001 10001 01110",
 '6':"00110 01000 10000 11110 10001 10001 01110",'7':"11111 00001 00010 00100 01000 01000 01000",
 '8':"01110 10001 10001 01110 10001 10001 01110",'9':"01110 10001 10001 01111 00001 00010 01100",
 ';':"00000 00110 00110 00000 00110 00110 01000",':':"00000 00000 00000 00000 00000 00110 00110",
 '.':"00000 00000 00000 00000 00000 00110 00110",'!':"00100 00100 00100 00100 00100 00000 00100",
 '?':"01110 10001 00001 00110 00100 00000 00100",':':"00000 00110 00110 00000 00110 00110 00000",
 '-':"00000 00000 00000 01110 00000 00000 00000",'/':"00001 00010 00010 00100 01000 01000 10000",
 '@':"01110 10001 10111 10101 10110 10000 01110",'[':"00111 00100 00100 00100 00100 00100 00111",
 ']':"11100 00100 00100 00100 00100 00100 11100",'=':"00000 00000 11111 00000 11111 00000 00000",
 ' ':"00000 00000 00000 00000 00000 00000 00000",
}
def text(x, y, s, scale, col):
    cx = x
    for ch in s.upper():
        g = FONT.get(ch, FONT[' ']).split()
        for r, row in enumerate(g):
            for c, bit in enumerate(row):
                if bit == '1':
                    rect(cx + c * scale, y + r * scale,
                         cx + (c + 1) * scale - 1, y + (r + 1) * scale - 1, col)
        cx += 6 * scale
    return cx

def text_w(s, scale):
    return len(s) * 6 * scale - scale

# ================= scene =================
# wall gradient + glow behind monitor
for y in range(SH):
    t = y / SH
    col = bytes(int(WALL_T[i] + (WALL_B[i] - WALL_T[i]) * t) for i in range(3))
    hline(0, SW - 1, y, col)
ellipse(512, 300, 520, 330, C("1a4a57"))
ellipse(512, 300, 430, 265, C("20596a"))

# ---- monitor ----
rrect(96, 52, 928, 516, 26, INK)
rrect(104, 60, 920, 508, 20, FRAME)
rrect(128, 84, 896, 462, 10, SCREEN)
rect(128, 84, 896, 132, TEAL)                       # mail header bar
text(148, 98, "TO: BOSS", 4, WHITE)
text(896 - 20 - text_w("SENT!", 4), 98, "SENT!", 4, KEY_HOT)
gib = ["ASDFGHJKL;;;;;;", "QQQQWWWWEEEE1234", ";;;;PPPP[[[[ ]]]]",
       "ZXCVBNM,,,,....", "MEOWMEOWMEOW????", "KJHGFD SA;;;;;LKJ"]
for i, ln in enumerate(gib):
    text(152, 156 + i * 46, ln, 5, TEXT if i % 2 == 0 else TEXT2)
text(152, 156 + 6 * 46, "ASDF", 5, TEXT)
rect(152 + text_w("ASDF", 5) + 8, 156 + 6 * 46, 152 + text_w("ASDF", 5) + 22, 156 + 6 * 46 + 34, RED)  # cursor
# red SENT stamp, tilted, over screen corner
for dx, dy in [(0, 0)]:
    pass
stamp_cx, stamp_cy, ang = 796, 366, -0.22
def rot_pt(x, y, cx, cy, a):
    return (cx + x * math.cos(a) - y * math.sin(a), cy + x * math.sin(a) + y * math.cos(a))
corners = [rot_pt(x, y, stamp_cx, stamp_cy, ang) for x, y in
           ((-102, -38), (102, -38), (102, 38), (-102, 38))]
poly(corners, WHITE)
for i in range(4):
    line(*corners[i], *corners[(i + 1) % 4], 7, RED)
# stamp letters drawn unrotated but centred (reads fine at thumbnail)
text(stamp_cx - text_w("SENT", 7) // 2, stamp_cy - 24, "SENT", 7, RED)
# monitor stand (mostly hidden behind cat)
poly([(452, 508), (572, 508), (596, 566), (428, 566)], FRAME2)
rrect(392, 558, 632, 580, 10, FRAME)

# ---- desk ----
rect(0, 640, 1024, 1024, DESK)
rect(0, 640, 1024, 656, DESK_D)
for i in range(6):
    line(0, 700 + i * 58, 1024, 688 + i * 58, 3, DESK_D)

# ---- keyboard (big trapezoid foreground) ----
poly([(150, 700), (874, 700), (972, 992), (52, 992)], INK)
poly([(162, 712), (862, 712), (956, 980), (68, 980)], KB)
# key rows in perspective
rows = [(726, 762, 196, 828), (774, 812, 178, 846), (824, 866, 158, 866), (878, 924, 136, 888)]
hot = {(3, 11), (3, 12), (2, 12), (3, 0), (2, 0), (1, 12)}
for ri, (y0, y1, x0, x1) in enumerate(rows):
    n = 13
    kw = (x1 - x0) / n
    for ki in range(n):
        kx0 = x0 + ki * kw + 4; kx1 = x0 + (ki + 1) * kw - 4
        col = KEY_HOT if (ri, ki) in hot else KEY
        rrect(kx0, y0, kx1, y1, 7, INK)
        rrect(kx0 + 3, y0 + 3, kx1 - 3, y1 - 5, 5, col)
# spacebar
rrect(330, 936, 694, 972, 9, INK)
rrect(334, 939, 690, 967, 7, KEY_D)

# ---- tail curling round the right side, tip up ----
arc(838, 800, 92, -2.4, 1.15, 46, INK)
arc(838, 800, 92, -2.4, 1.15, 34, CAT)
arc(838, 800, 92, -0.55, 0.05, 36, CAT_D)     # stripe
arc(838, 800, 92, 0.75, 1.15, 36, CREAM)      # pale tip

# ---- cat body: fat loaf sprawled over the keys ----
ellipse(512, 782, 260, 168, INK)
ellipse(512, 776, 250, 158, CAT)
ellipse(512, 812, 168, 112, CAT_L)            # belly sheen
# back stripes
for sx, sy, a in [(330, 688, 0.5), (408, 664, 0.25), (616, 664, -0.25), (694, 688, -0.5)]:
    line(sx, sy, sx + 26 * math.sin(a), sy + 44, 17, CAT_D)

# ---- raised shrug paw (left, palm up: "who, me?") ----
line(300, 760, 196, 640, 74, INK)
line(300, 760, 196, 640, 60, CAT)
ellipse(182, 618, 56, 62, INK)
ellipse(182, 618, 47, 53, CAT)
ellipse(182, 632, 26, 30, PINK)               # paw pad
for tx, ty in [(150, 576), (182, 566), (214, 576)]:
    ellipse(tx, ty, 15, 18, INK)
    ellipse(tx, ty, 11, 14, PINK)
# shrug motion arcs
arc(182, 618, 96, 3.5, 4.6, 9, KEY_HOT)
arc(182, 618, 126, 3.6, 4.5, 9, KEY_HOT)

# ---- planted paw mashing keys (right) ----
line(716, 790, 792, 884, 78, INK)
line(716, 790, 792, 884, 64, CAT)
ellipse(800, 898, 66, 44, INK)
ellipse(800, 894, 57, 36, CAT)
for i, tx in enumerate((758, 792, 826, 852)):
    line(tx, 918, tx + 4, 934, 6, INK)        # toe splits
# impact starbursts where paw hits keys
for cx, cy in [(700, 916), (906, 906)]:
    for a in (0.4, 1.4, 2.4, 3.6, 4.8, 5.8):
        line(cx + 16 * math.cos(a), cy + 16 * math.sin(a),
             cx + 40 * math.cos(a), cy + 40 * math.sin(a), 8, KEY_HOT)

# ---- head: huge, centre, guilty-innocent ----
# ears
poly([(352, 452), (330, 300), (478, 392)], INK)
poly([(672, 452), (694, 300), (546, 392)], INK)
poly([(362, 432), (350, 332), (456, 396)], CAT)
poly([(662, 432), (674, 332), (568, 396)], CAT)
poly([(376, 414), (370, 356), (432, 398)], PINK)
poly([(648, 414), (654, 356), (592, 398)], PINK)
ellipse(512, 548, 218, 192, INK)
ellipse(512, 542, 208, 182, CAT)
# forehead stripes
for sx in (452, 512, 572):
    line(sx, 378, sx, 424, 16, CAT_D)
# cream muzzle / cheeks
ellipse(512, 636, 128, 82, CREAM)
ellipse(398, 606, 62, 52, CAT_L)
ellipse(626, 606, 62, 52, CAT_L)
# blush
ellipse(372, 622, 34, 18, PINK)
ellipse(652, 622, 34, 18, PINK)
# raised innocent eyebrows (high arcs)
arc(428, 492, 52, math.pi * 1.08, math.pi * 1.92, 13, INK, ry=34)
arc(596, 492, 52, math.pi * 1.08, math.pi * 1.92, 13, INK, ry=34)
# huge wide eyes, pupils slid sideways (looking away from the crime)
for ex in (428, 596):
    ellipse(ex, 548, 56, 66, INK)
    ellipse(ex, 548, 48, 58, WHITE)
    ellipse(ex - 27, 530, 21, 27, INK)       # pupil up-left: "wasn't me"
    ellipse(ex - 34, 518, 8, 11, WHITE)      # sparkle
    ellipse(ex - 17, 544, 4, 6, WHITE)
# nose + tiny "o" mouth of denial
poly([(488, 612), (536, 612), (512, 638)], NOSE)
ellipse(512, 668, 17, 21, INK)
ellipse(512, 668, 10, 14, C("7a2434"))
# whiskers
for sx, sy, exx, eyy in [(392, 620, 262, 596), (392, 644, 268, 652), (392, 666, 286, 704),
                         (632, 620, 762, 596), (632, 644, 756, 652), (632, 666, 738, 704)]:
    line(sx, sy, exx, eyy, 6, INK)
# guilty sweat drops flying off
for cx, cy, s in [(242, 392, 1.0), (782, 452, 1.1), (724, 268, 0.8)]:
    poly([(cx, cy - 34 * s), (cx - 20 * s, cy + 16 * s), (cx + 20 * s, cy + 16 * s)], C("6fd3e7"))
    ellipse(cx, cy + 14 * s, 20 * s, 18 * s, C("6fd3e7"))
    ellipse(cx - 6 * s, cy + 8 * s, 6 * s, 8 * s, WHITE)

# ---- downsample + PNG encode (stdlib only) ----
raw = bytearray()
for y in range(H):
    raw.append(0)
    for x in range(W):
        acc = [0, 0, 0]
        for dy in range(SS):
            base = ((y * SS + dy) * SW + x * SS) * 3
            for dx in range(SS):
                i = base + dx * 3
                acc[0] += buf[i]; acc[1] += buf[i + 1]; acc[2] += buf[i + 2]
        n = SS * SS
        raw += bytes((acc[0] // n, acc[1] // n, acc[2] // n))

def chunk(tag, data):
    return (struct.pack(">I", len(data)) + tag + data +
            struct.pack(">I", zlib.crc32(tag + data) & 0xffffffff))

png = (b"\x89PNG\r\n\x1a\n"
       + chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
       + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
       + chunk(b"IEND", b""))

out = os.environ.get("ENTRY_OUT", "/output/entry.png")
os.makedirs(os.path.dirname(out) or ".", exist_ok=True)
with open(out, "wb") as f:
    f.write(png)
print(f"wrote {out}: {W}x{H}, {len(png)} bytes")
