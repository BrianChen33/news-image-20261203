#!/usr/bin/env python3
"""Build-time renderer for make.fun news-image-20261203.

Renders entry.png (1024x1024) from the verified story data below.
Build-time only -- the graded program is main.py (stdlib only) and never
imports this file. No network, no external images: every picture is a
geometric pictogram drawn with Pillow.

Layout (1024px space, rendered at 2048 and downscaled):
  masthead y28-158 | lead hero y172-392 | supporting heroes y406-626
  briefs heading y640-674 | eight briefs y690-1002 (4 rows x 78px)
"""
import math
import os

from PIL import Image, ImageDraw, ImageFont

S = 2                      # render scale (2048 canvas -> 1024 output)
W1024 = 1024
MARGIN = 28
GUTTER = 16
COL = 476                  # column width: (1024 - 2*28 - 16) / 2

PAPER = (247, 241, 227)    # warm ivory
INK = (27, 23, 18)         # near-black
RULE = (201, 191, 169)     # light rule
RED = (166, 58, 43)
TEAL = (46, 94, 87)
OCHRE = (176, 122, 42)
BLUE = (47, 78, 110)
GOLD = (217, 164, 65)      # light accent on the dark lead panel

FONT_DIR = "/usr/share/fonts/truetype/dejavu/"
SERIF_BOLD = os.path.join(FONT_DIR, "DejaVuSerif-Bold.ttf")
SANS = os.path.join(FONT_DIR, "DejaVuSans.ttf")
SANS_BOLD = os.path.join(FONT_DIR, "DejaVuSans-Bold.ttf")
for _p in (SERIF_BOLD, SANS, SANS_BOLD):
    if not os.path.exists(_p):
        raise RuntimeError("missing required font file: %s" % _p)


def font(path, size1024):
    """Font at the 1024-space size, scaled to the 2048 render canvas."""
    return ImageFont.truetype(path, int(size1024 * S))


NB = "\u00a0"              # non-breaking space: keeps "2 DEC" one token


def wrap_tokens(tokens, fnt, maxw, max_lines, item):
    """Greedy word wrap measuring the joined string (same rule as drawing).

    maxw is in 1024-space units; the font is rendered at 2x, so scale it.
    Raises naming the item if the text cannot fit -- never silently clips.
    """
    maxw = maxw * S
    for t in tokens:
        if fnt.getlength(t) > maxw:
            raise ValueError("%s: single token too wide: %r" % (item, t))
    lines, cur = [], []
    for t in tokens:
        cand = cur + [t]
        if cur and fnt.getlength(" ".join(cand)) > maxw:
            lines.append(cur)
            cur = [t]
        else:
            cur = cand
    if cur:
        lines.append(cur)
    if len(lines) > max_lines:
        raise ValueError("%s: needs %d lines, max %d: %r"
                         % (item, len(lines), max_lines, " ".join(tokens)))
    for line in lines:
        if fnt.getlength(" ".join(line)) > maxw:
            raise ValueError("%s: line too wide: %r" % (item, " ".join(line)))
    return [" ".join(ln) for ln in lines]


def token_color(token, category, accent):
    if token == category or token.startswith("\u00b7"):
        return accent
    return INK


def draw_token_line(d, x, y, tokens, fnt, category, accent):
    """Draw one wrapped line token by token; category/date tokens in accent."""
    cx = x
    for i, t in enumerate(tokens):
        d.text((cx, y), t, font=fnt,
               fill=token_color(t, category, accent))
        cx += fnt.getlength(t)
        if i < len(tokens) - 1:
            cx += fnt.getlength(" ")


def text_block_height(fnt, leading, nlines):
    """Height of n lines of text, in 1024-space units (leading is 1024 units)."""
    asc, desc = fnt.getmetrics()
    return (nlines - 1) * leading + (asc + desc) / S


# ---------------------------------------------------------------- pictograms
# Each draws inside a 100x100 box at (x, y) with scale k (1024-space units).

def _box(d, x, y, k, fill, pts):
    d.polygon([(x + px * k, y + py * k) for px, py in pts], fill=fill)


def pic_train(d, x, y, k, ink, acc):
    # Locomotive, side view, facing right.
    d.rectangle([x + 8 * k, y + 38 * k, x + 66 * k, y + 66 * k], fill=ink)
    d.rectangle([x + 60 * k, y + 18 * k, x + 88 * k, y + 66 * k], fill=ink)
    d.rectangle([x + 12 * k, y + 26 * k, x + 20 * k, y + 40 * k], fill=ink)
    d.rectangle([x + 67 * k, y + 26 * k, x + 81 * k, y + 42 * k], fill=PAPER)
    d.ellipse([x + 84 * k, y + 48 * k, x + 94 * k, y + 58 * k], fill=acc)
    for wx in (24, 48, 74):
        d.ellipse([x + (wx - 7) * k, y + 64 * k, x + (wx + 7) * k, y + 78 * k],
                  fill=ink)
        d.ellipse([x + (wx - 2.5) * k, y + 68.5 * k, x + (wx + 2.5) * k,
                   y + 73.5 * k], fill=PAPER)
    # No rails here: the shared rails drawn in main() carry the whole
    # train. (v1 drew a second short ladder-like track under the
    # locomotive, uncoupled from the carriage rails.)


def pic_capitol(d, x, y, k, ink, acc):
    d.pieslice([x + 30 * k, y + 4 * k, x + 70 * k, y + 56 * k], 180, 360, fill=ink)
    d.rectangle([x + 32 * k, y + 28 * k, x + 68 * k, y + 60 * k], fill=ink)
    d.line([x + 50 * k, y + 2 * k, x + 50 * k, y - 6 * k], fill=ink,
           width=max(2, int(3 * k)))
    _box(d, x, y, k, acc, [(50, -6), (62, -2), (50, 2)])
    for cx in (28, 39, 50, 61, 72):
        d.rectangle([x + (cx - 2.5) * k, y + 60 * k, x + (cx + 2.5) * k,
                     y + 80 * k], fill=ink)
    d.rectangle([x + 22 * k, y + 80 * k, x + 78 * k, y + 88 * k], fill=ink)
    d.rectangle([x + 16 * k, y + 88 * k, x + 84 * k, y + 95 * k], fill=ink)


def pic_hemicycle(d, x, y, k, ink, acc):
    # Seat dots on three concentric arcs above a central podium.
    for r, n in ((24, 5), (36, 7), (48, 9)):
        for i in range(n):
            a = math.radians(15 + i * (150.0 / max(n - 1, 1)))
            cx = 50 + r * math.cos(a)
            cy = 88 - r * math.sin(a)
            d.ellipse([x + (cx - 4) * k, y + (cy - 4) * k, x + (cx + 4) * k,
                       y + (cy + 4) * k], fill=ink)
    d.rectangle([x + 43 * k, y + 68 * k, x + 57 * k, y + 88 * k], fill=acc)
    d.line([x + 14 * k, y + 90 * k, x + 86 * k, y + 90 * k], fill=ink,
           width=max(2, int(3 * k)))


def _star(d, cx, cy, r_out, r_in, fill):
    pts = []
    for i in range(10):
        r = r_out if i % 2 == 0 else r_in
        a = math.radians(-90 + i * 36)
        pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    d.polygon(pts, fill=fill)


def pic_flag(d, x, y, k, ink, acc):
    # Syria's current flag: green-white-black with THREE RED STARS.
    # (v1 drew red-white-black with no stars, which is wrong.)
    d.line([x + 28 * k, y + 8 * k, x + 28 * k, y + 94 * k], fill=ink,
           width=max(2, int(4 * k)))
    d.rectangle([x + 28 * k, y + 10 * k, x + 86 * k, y + 20 * k],
                fill=(0, 122, 61))
    d.rectangle([x + 28 * k, y + 20 * k, x + 86 * k, y + 30 * k], fill=PAPER)
    d.rectangle([x + 28 * k, y + 20 * k, x + 86 * k, y + 30 * k], outline=ink,
                width=max(1, int(2 * k)))
    d.rectangle([x + 28 * k, y + 30 * k, x + 86 * k, y + 40 * k], fill=ink)
    for sx in (40, 57, 74):
        _star(d, x + sx * k, y + 25 * k, 4.5 * k, 1.8 * k, acc)


def pic_house(d, x, y, k, ink, acc):
    # House with a down arrow: Auckland values falling below $1m.
    _box(d, x, y, k, ink, [(50, 12), (12, 46), (20, 46), (20, 88),
                           (80, 88), (80, 46), (88, 46)])
    d.rectangle([x + 24 * k, y + 50 * k, x + 76 * k, y + 84 * k], fill=PAPER)
    d.rectangle([x + 46 * k, y + 52 * k, x + 54 * k, y + 72 * k], fill=acc)
    _box(d, x, y, k, acc, [(40, 72), (60, 72), (50, 84)])


def pic_rocket(d, x, y, k, ink, acc):
    _box(d, x, y, k, ink, [(50, 6), (38, 30), (62, 30)])
    d.rectangle([x + 38 * k, y + 30 * k, x + 62 * k, y + 68 * k], fill=ink)
    d.ellipse([x + 43 * k, y + 38 * k, x + 57 * k, y + 52 * k], fill=PAPER)
    _box(d, x, y, k, ink, [(38, 58), (26, 82), (38, 74)])
    _box(d, x, y, k, ink, [(62, 58), (74, 82), (62, 74)])
    _box(d, x, y, k, acc, [(44, 70), (56, 70), (50, 94)])
    for sx, sy in ((18, 18), (84, 26), (88, 60)):
        d.line([x + (sx - 4) * k, y + sy * k, x + (sx + 4) * k, y + sy * k],
               fill=acc, width=max(2, int(3 * k)))
        d.line([x + sx * k, y + (sy - 4) * k, x + sx * k, y + (sy + 4) * k],
               fill=acc, width=max(2, int(3 * k)))


def pic_chart(d, x, y, k, ink, acc):
    d.line([x + 14 * k, y + 86 * k, x + 14 * k, y + 14 * k], fill=ink,
           width=max(2, int(4 * k)))
    d.line([x + 14 * k, y + 86 * k, x + 90 * k, y + 86 * k], fill=ink,
           width=max(2, int(4 * k)))
    pts = [(20, 74), (38, 60), (52, 66), (78, 26)]
    d.line([(x + px * k, y + py * k) for px, py in pts], fill=acc,
           width=max(2, int(5 * k)), joint="curve")
    _box(d, x, y, k, acc, [(78, 26), (88, 22), (82, 34)])


def pic_scales(d, x, y, k, ink, acc):
    d.line([x + 50 * k, y + 14 * k, x + 50 * k, y + 82 * k], fill=ink,
           width=max(2, int(4 * k)))
    d.line([x + 22 * k, y + 24 * k, x + 78 * k, y + 24 * k], fill=ink,
           width=max(2, int(4 * k)))
    for cx in (25, 75):
        d.line([x + cx * k, y + 24 * k, x + (cx - 12) * k, y + 48 * k],
               fill=ink, width=max(2, int(3 * k)))
        d.line([x + cx * k, y + 24 * k, x + (cx + 12) * k, y + 48 * k],
               fill=ink, width=max(2, int(3 * k)))
        d.pieslice([x + (cx - 13) * k, y + 44 * k, x + (cx + 13) * k,
                    y + 62 * k], 0, 180, fill=acc)
    d.rectangle([x + 40 * k, y + 82 * k, x + 60 * k, y + 88 * k], fill=ink)
    d.rectangle([x + 32 * k, y + 88 * k, x + 68 * k, y + 94 * k], fill=ink)


def pic_cross(d, x, y, k, ink, acc):
    d.ellipse([x + 18 * k, y + 18 * k, x + 82 * k, y + 82 * k], outline=ink,
              width=max(2, int(4 * k)))
    d.rectangle([x + 43 * k, y + 28 * k, x + 57 * k, y + 72 * k], fill=acc)
    d.rectangle([x + 28 * k, y + 43 * k, x + 72 * k, y + 57 * k], fill=acc)


def pic_boat(d, x, y, k, ink, acc):
    # Capsized boat: tilted hull, mast down toward the water.
    _box(d, x, y, k, ink, [(18, 46), (82, 58), (72, 76), (12, 64)])
    d.line([x + 44 * k, y + 52 * k, x + 62 * k, y + 18 * k], fill=ink,
           width=max(2, int(4 * k)))
    _box(d, x, y, k, acc, [(62, 18), (62, 48), (40, 48)])
    for wy in (84, 92):
        d.line([x + 8 * k, y + wy * k, x + 30 * k, y + wy * k], fill=acc,
               width=max(2, int(3 * k)))
        d.line([x + 40 * k, y + wy * k, x + 62 * k, y + wy * k], fill=acc,
               width=max(2, int(3 * k)))
        d.line([x + 72 * k, y + wy * k, x + 92 * k, y + wy * k], fill=acc,
               width=max(2, int(3 * k)))


def pic_cloud(d, x, y, k, ink, acc):
    d.ellipse([x + 16 * k, y + 40 * k, x + 44 * k, y + 68 * k], fill=ink)
    d.ellipse([x + 34 * k, y + 28 * k, x + 66 * k, y + 60 * k], fill=ink)
    d.ellipse([x + 56 * k, y + 40 * k, x + 84 * k, y + 68 * k], fill=ink)
    d.rectangle([x + 16 * k, y + 54 * k, x + 84 * k, y + 68 * k], fill=ink)
    for rx in (30, 50, 70):
        d.line([x + rx * k, y + 76 * k, x + (rx - 4) * k, y + 90 * k],
               fill=acc, width=max(2, int(4 * k)))


def pic_bust(d, x, y, k, ink, acc):
    d.ellipse([x + 34 * k, y + 12 * k, x + 66 * k, y + 44 * k], fill=ink)
    d.pieslice([x + 18 * k, y + 48 * k, x + 82 * k, y + 104 * k], 180, 360,
               fill=ink)
    d.rectangle([x + 44 * k, y + 44 * k, x + 56 * k, y + 56 * k], fill=ink)
    d.rectangle([x + 46 * k, y + 62 * k, x + 54 * k, y + 92 * k], fill=acc)


# ---------------------------------------------------------------- data
# Every headline is the verified fact in short form; the full facts, true
# dates and sources live in STORIES.md. NBSP keeps each date one token.

BRIEFS = [
    # (category or None, headline, date, pictogram, accent)
    # Category labels are dropped where the place/name needs the room
    # (fix 15); the headline then carries the topic itself. All eight
    # verified at 30pt to fit two lines in a 408px column (see BUILD.md).
    ("SYRIA", "US makes Syria aid-eligible", "2 DEC", pic_flag, RED),
    ("SPACE", "Firm launches space lab", "2 DEC", pic_rocket, BLUE),
    (None, "Auckland homes fall below $1m", "3 DEC", pic_house, TEAL),
    (None, "AI-copyright rehearing refused", "2 DEC", pic_scales, OCHRE),
    (None, "Pennsylvania measles total 1,771", "2 DEC", pic_cross, RED),
    ("MAURITANIA", "100+ feared dead", "2 DEC", pic_boat, BLUE),
    (None, "Storm floods Southern California", "1\u20132 DEC", pic_cloud, TEAL),
    ("BUSINESS", "Buffett dies at 96", "1 DEC", pic_bust, OCHRE),
]


def main():
    img = Image.new("RGB", (W1024 * S, W1024 * S), PAPER)
    d = ImageDraw.Draw(img)

    def X(v):
        return int(v * S)

    # ---- masthead: weekday + nameplate, then the date in the largest type
    f_week = font(SANS_BOLD, 26)
    d.text((X(MARGIN), X(30)), "THURSDAY", font=f_week, fill=INK)
    f_name = font(SANS_BOLD, 30)
    name = "WORLD NEWS"
    d.text((X(996) - f_name.getlength(name), X(30)), name, font=f_name, fill=INK)
    f_date = font(SERIF_BOLD, 64)
    d.text((X(MARGIN), X(58)), "3 DECEMBER 2026", font=f_date, fill=INK)
    f_freeze = font(SANS, 18)
    d.text((X(MARGIN), X(136)),
           "EARLY EDITION \u00b7 11 STORIES \u00b7 NEWS TO 01:30 UTC",
           font=f_freeze, fill=INK)
    d.line([X(MARGIN), X(160), X(996), X(160)], fill=INK, width=3 * S)

    # ---- lead hero: dark headline panel (43%) + train picture (57%)
    panel_x0, panel_y0, panel_w, panel_h = MARGIN, 172, 416, 220
    d.rectangle([X(panel_x0), X(panel_y0), X(panel_x0 + panel_w),
                 X(panel_y0 + panel_h)], fill=INK)
    f_lead = font(SERIF_BOLD, 48)
    lead_lines = wrap_tokens(["Kim", "Jong", "Un", "heads", "home"], f_lead,
                             panel_w - 40, 2, "lead headline")
    ly = panel_y0 + 6
    for ln in lead_lines:
        d.text((X(panel_x0 + 20), X(ly)), ln, font=f_lead, fill=PAPER)
        ly += 48
    f_dek = font(SANS, 26)
    dek_lines = wrap_tokens(["First", "state", "visit", "to", "China", "in",
                             "44", "years."],
                            f_dek, panel_w - 40, 2, "lead dek")
    ly += 6
    for ln in dek_lines:
        d.text((X(panel_x0 + 20), X(ly)), ln, font=f_dek, fill=PAPER)
        ly += 27
    f_ldate = font(SANS_BOLD, 20)
    ly += 6
    d.text((X(panel_x0 + 20), X(ly)), "1\u20133 DEC", font=f_ldate, fill=GOLD)
    lead_bottom = ly + text_block_height(f_ldate, 20, 1)
    if lead_bottom > panel_y0 + panel_h - 4:
        raise ValueError("lead panel text overflows: bottom %d > %d"
                         % (lead_bottom, panel_y0 + panel_h - 4))
    # Train centred in the picture area (552x220); wheels sit on the rails.
    pic_train(d, X(470), X(172), S * 2.2, INK, RED)
    # Second carriage behind the locomotive, same baseline.
    # Short connector bar couples engine and carriage (v1 left a gap).
    d.rectangle([X(660), X(322), X(702), X(332)], fill=INK)
    d.rectangle([X(700), X(232), X(980), X(316)], fill=INK)
    for wx in (730, 800, 870, 940):
        d.rectangle([X(wx), X(248), X(wx + 42), X(276)], fill=PAPER)
    for wx in (730, 800, 870, 940):
        d.ellipse([X(wx - 14), X(316), X(wx + 14), X(344)], fill=INK)
        d.ellipse([X(wx - 5), X(325), X(wx + 5), X(335)], fill=PAPER)
    d.line([X(444), X(172 + 174), X(996), X(172 + 174)], fill=INK, width=3 * S)
    d.line([X(444), X(172 + 184), X(996), X(172 + 184)], fill=INK, width=3 * S)

    # ---- supporting heroes: 170px picture at the outside edge, headline
    f_hero = font(SANS_BOLD, 30)
    f_hdate = font(SANS_BOLD, 20)
    heroes = [
        # (col_x, picture_at_left, headline tokens, date line, picture, accent)
        (MARGIN, True, ["Senate", "backs", "Epstein", "victims'", "right",
                        "to", "sue"],
         "2 DEC \u00b7 WASHINGTON", pic_capitol, BLUE),
        (MARGIN + COL + GUTTER, False,
         ["India's", "upper", "house", "votes", "today"],
         "3 DEC \u00b7 NEW DELHI", pic_hemicycle, OCHRE),
    ]
    for col_x, pic_left, tokens, dateline, pic, acc in heroes:
        pic_x = col_x if pic_left else col_x + COL - 170
        text_x = col_x + 182 if pic_left else col_x
        pic(d, X(pic_x), X(406 + 25), S * 1.7, INK, acc)
        lines = wrap_tokens(tokens, f_hero, COL - 182, 3,
                            "hero headline: %s" % " ".join(tokens))
        hy = 406 + 39
        for ln in lines:
            d.text((X(text_x), X(hy)), ln, font=f_hero, fill=INK)
            hy += 38
        d.text((X(text_x), X(hy + 8)), dateline, font=f_hdate, fill=acc)
        if hy + 8 + text_block_height(f_hdate, 20, 1) > 406 + 220:
            raise ValueError("hero text overflows: %s" % dateline)

    # ---- briefs heading
    f_head = font(SANS_BOLD, 30)
    d.text((X(MARGIN), X(640)), "ALSO IN THE BRIEFING", font=f_head, fill=INK)
    d.line([X(MARGIN), X(672), X(996), X(672)], fill=INK, width=2 * S)

    # ---- eight briefs: two columns, four rows of 78px.
    # No horizontal row rules: at this type size the rules crossed the
    # descenders of the line above (v1 defect). The vertical centre
    # rule stays; it sits in the gutter and touches no text.
    f_brief = font(SANS_BOLD, 30)
    row_y0, row_h = 690, 78
    for i, (cat, head, date, pic, acc) in enumerate(BRIEFS):
        col = i % 2
        row = i // 2
        x0 = MARGIN + col * (COL + GUTTER)
        y0 = row_y0 + row * row_h
        pic(d, X(x0), X(y0 + 11), S * 0.56, INK, acc)
        tokens = ([cat, "\u00b7"] if cat else []) + head.split(" ") + \
            ["\u00b7" + NB + date.replace(" ", NB)]
        lines = wrap_tokens(tokens, f_brief, COL - 68, 2,
                            "brief: %s" % (cat or head))
        ty = y0 + 1
        for ln in lines:
            draw_token_line(d, X(x0 + 68), X(ty), ln.split(" "), f_brief,
                            cat or "", acc)
            ty += 32
        if ty - 32 + text_block_height(f_brief, 32, 1) > y0 + row_h:
            raise ValueError("brief overflows its row: %s" % (cat or head))
    d.line([X(512), X(row_y0), X(512), X(row_y0 + 4 * row_h)], fill=RULE,
           width=1 * S)

    out = img.resize((W1024, W1024), Image.LANCZOS)
    here = os.path.dirname(os.path.abspath(__file__))
    out_path = os.path.join(here, "entry.png")
    out.save(out_path, "PNG", optimize=True)
    size = os.path.getsize(out_path)
    print("wrote %s (%d bytes)" % (out_path, size))
    if size > 1024 * 1024:
        raise ValueError("entry.png exceeds 1 MiB: %d bytes" % size)


if __name__ == "__main__":
    main()
