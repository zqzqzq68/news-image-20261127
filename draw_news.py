#!/usr/bin/env python3
"""Draw the front page that sums up Friday 27 November 2026 in one image.

Reads nothing from the network and no file but the fonts below: every
story, headline and number is embedded in this file, so the render is
fully deterministic. Run it from the repository root:

    python3 draw_news.py

It writes entry.png (1024 x 1024, well under the 1 MiB gate) beside
this file. main.py is the entrypoint the grader runs; it copies that
image to the output directory.
"""

import math
import os
import sys

from PIL import Image, ImageDraw, ImageFont

WIDTH = 1024
HEIGHT = 1024
MARGIN = 28

PAPER = (246, 241, 229)
INK = (25, 25, 25)
RED = (179, 38, 30)
NAVY = (20, 38, 74)
BLUE = (29, 78, 137)
GOLD = (232, 185, 15)
GREEN = (30, 125, 50)
GREY = (90, 90, 90)
PANEL = (255, 253, 246)
PANEL_LINE = (216, 208, 189)
CREAM = (250, 246, 236)

FONT_DIR = "/usr/share/fonts/truetype/dejavu"
SERIF_BOLD = os.path.join(FONT_DIR, "DejaVuSerif-Bold.ttf")
SANS_BOLD = os.path.join(FONT_DIR, "DejaVuSans-Bold.ttf")
SANS = os.path.join(FONT_DIR, "DejaVuSans.ttf")
SANS_OBLIQUE = os.path.join(FONT_DIR, "DejaVuSans-Oblique.ttf")


def font(path, size):
    """Load a TrueType font, failing loudly if the file is missing."""
    if not os.path.exists(path):
        raise FileNotFoundError("font not found: " + path)
    return ImageFont.truetype(path, size)


def wrap_text(draw, text, use_font, max_width):
    """Split text into lines that fit max_width, word by word."""
    lines = []
    for paragraph in text.split("\n"):
        words = paragraph.split()
        if not words:
            lines.append("")
            continue
        current = words[0]
        for word in words[1:]:
            trial = current + " " + word
            if draw.textlength(trial, font=use_font) <= max_width:
                current = trial
            else:
                lines.append(current)
                current = word
        lines.append(current)
    return lines


def draw_wrapped(draw, x, y, text, use_font, max_width, fill, leading=None):
    """Draw wrapped text starting at (x, y); return the y below the block."""
    if leading is None:
        leading = int(use_font.size * 1.28)
    for line in wrap_text(draw, text, use_font, max_width):
        draw.text((x, y), line, font=use_font, fill=fill)
        y += leading
    return y


def centred(draw, cx, y, text, use_font, fill):
    """Draw text centred on cx at height y; return its width."""
    width = draw.textlength(text, font=use_font)
    draw.text((cx - width / 2, y), text, font=use_font, fill=fill)
    return width


def panel(draw, x, y, w, h, fill=PANEL, outline=PANEL_LINE, width=2):
    """Draw a filled panel with a thin outline; return its inner box."""
    draw.rounded_rectangle([x, y, x + w, y + h], radius=6,
                           fill=fill, outline=outline, width=width)
    return (x, y, w, h)

# ---------------------------------------------------------------------------
# The day's news, as reported on Friday 27 November 2026.
# Each entry: (kicker, headline, summary, accent colour, emblem name).
# ---------------------------------------------------------------------------

LEAD = {
    "kicker": "KUWAIT  \u00b7  DRONE STRIKE",
    "headline": "Two Italians killed in drone strike on Kuwait base",
    "body": ("Italy and Kuwait blame Iran for the attack on a military "
             "site. Tehran denies any role and offers a joint inquiry. "
             "The dead men were Rheinmetall technicians working on an "
             "air-defence system."),
}

STORIES = [
    {
        "kicker": "BRUSSELS  \u00b7  EUROPEAN UNION",
        "headline": "EU summit ends with no budget deal",
        "body": ("Leaders split over the 2028\u201334 budget and Ukraine "
                 "funding."),
        "accent": BLUE,
        "emblem": "eu",
    },
    {
        "kicker": "UNITED STATES  \u00b7  THANKSGIVING",
        "headline": "Storms cut power to 800,000 homes",
        "body": ("Flooding and heavy snow hit both US coasts on "
                 "Thanksgiving."),
        "accent": (64, 84, 106),
        "emblem": "storm",
    },
    {
        "kicker": "MARKETS  \u00b7  STOCKS",
        "headline": "Markets rally as the month ends",
        "body": ("Shanghai jumps 3.7% as shares climb in Asia, Europe "
                 "and the US."),
        "accent": GREEN,
        "emblem": "chart",
    },
    {
        "kicker": "GAZA  \u00b7  CONFLICT",
        "headline": "Israeli strikes in Gaza kill nine",
        "body": ("The dead include a Hamas-appointed deputy education "
                 "minister."),
        "accent": RED,
        "emblem": "skyline",
    },
    {
        "kicker": "NORTH KOREA  \u00b7  NUCLEAR",
        "headline": "Kim calls for a bigger nuclear arsenal",
        "body": ("Pyongyang says it must expand tactical nuclear "
                 "weapons."),
        "accent": (122, 32, 32),
        "emblem": "rocket",
    },
    {
        "kicker": "BRITAIN  \u00b7  MIGRATION",
        "headline": "UK net migration lowest since 1997",
        "body": ("Arrivals fall 90% from the record peak."),
        "accent": (46, 92, 138),
        "emblem": "down",
    },
]

NUMBERS = ("BY THE NUMBERS   \u00b7   800,000 US homes without power   "
           "\u00b7   +3.7% Shanghai   \u00b7   12,000 Ebola cases in "
           "Congo   \u00b7   250 soldiers\u2019 remains exchanged   "
           "\u00b7   \u20ac70m pledged to clear Ukraine\u2019s mines")

FOOTER = ("Also reported on 27 November: diesel tanker capsizes off "
          "Ibiza  \u00b7  Aramco refinery attacked, one worker killed  "
          "\u00b7  Bangkok oil blast injures nine  \u00b7  Colombia siege "
          "ends, all hostages freed.  \u2014  This page sums up Friday "
          "27 November 2026.")


# ---------------------------------------------------------------------------
# Small emblems, drawn with plain shapes so the image needs no assets.
# Each draws inside the box (x, y, w, h).
# ---------------------------------------------------------------------------

def emblem_eu(draw, x, y, w, h):
    draw.rounded_rectangle([x, y, x + w, y + h], radius=8, fill=BLUE)
    cx, cy, r = x + w / 2, y + h / 2, min(w, h) * 0.32
    for i in range(12):
        a = 2 * math.pi * i / 12 - math.pi / 2
        sx, sy = cx + r * math.cos(a), cy + r * math.sin(a)
        draw.ellipse([sx - 3, sy - 3, sx + 3, sy + 3], fill=GOLD)


def emblem_storm(draw, x, y, w, h):
    draw.rounded_rectangle([x, y, x + w, y + h], radius=8, fill=(226, 232, 238))
    cx, cy = x + w / 2, y + h / 2 - 8
    for dx, dy, r in [(-16, 0, 13), (0, -8, 16), (16, 0, 13), (0, 6, 14)]:
        draw.ellipse([cx + dx - r, cy + dy - r, cx + dx + r, cy + dy + r],
                     fill=(96, 116, 138))
    bolt = [(cx + 4, cy + 12), (cx - 6, cy + 30), (cx + 2, cy + 30),
            (cx - 4, cy + 46), (cx + 12, cy + 22), (cx + 3, cy + 22)]
    draw.polygon(bolt, fill=(244, 196, 38))


def emblem_chart(draw, x, y, w, h):
    draw.rounded_rectangle([x, y, x + w, y + h], radius=8, fill=(232, 244, 232))
    pts = [(x + 8, y + h - 14), (x + w * 0.3, y + h * 0.55),
           (x + w * 0.5, y + h * 0.62), (x + w * 0.72, y + h * 0.3),
           (x + w - 10, y + 12)]
    draw.line(pts, fill=GREEN, width=5, joint="curve")
    draw.polygon([(x + w - 10, y + 12), (x + w - 24, y + 14),
                  (x + w - 12, y + 26)], fill=GREEN)


def emblem_skyline(draw, x, y, w, h):
    draw.rounded_rectangle([x, y, x + w, y + h], radius=8, fill=(238, 226, 222))
    base = y + h - 8
    for bx, bw, bh in [(x + 6, 16, 34), (x + 26, 14, 48), (x + 44, 18, 30),
                       (x + 66, 14, 42)]:
        draw.rectangle([bx, base - bh, bx + bw, base], fill=(120, 96, 92))
    draw.ellipse([x + w - 26, y + 8, x + w - 8, y + 26], fill=(150, 150, 150))
    draw.ellipse([x + w - 22, y + 12, x + w - 12, y + 22], fill=(190, 190, 190))


def emblem_rocket(draw, x, y, w, h):
    draw.rounded_rectangle([x, y, x + w, y + h], radius=8, fill=(244, 232, 232))
    cx = x + w / 2
    body = [(cx, y + 8), (cx + 9, y + 28), (cx + 9, y + 48),
            (cx, y + 58), (cx - 9, y + 48), (cx - 9, y + 28)]
    draw.polygon(body, fill=(122, 32, 32))
    draw.polygon([(cx - 9, y + 44), (cx - 18, y + 58), (cx - 9, y + 54)],
                 fill=(122, 32, 32))
    draw.polygon([(cx + 9, y + 44), (cx + 18, y + 58), (cx + 9, y + 54)],
                 fill=(122, 32, 32))
    draw.ellipse([cx - 4, y + 18, cx + 4, y + 26], fill=CREAM)
    draw.polygon([(cx - 5, y + 58), (cx + 5, y + 58), (cx, y + h - 8)],
                 fill=(244, 160, 40))


def emblem_down(draw, x, y, w, h):
    draw.rounded_rectangle([x, y, x + w, y + h], radius=8, fill=(230, 238, 246))
    pts = [(x + 8, y + 14), (x + w * 0.35, y + h * 0.42),
           (x + w * 0.55, y + h * 0.36), (x + w * 0.78, y + h * 0.62),
           (x + w - 10, y + h - 12)]
    draw.line(pts, fill=BLUE, width=5, joint="curve")
    draw.polygon([(x + w - 10, y + h - 12), (x + w - 26, y + h - 14),
                  (x + w - 12, y + h - 26)], fill=BLUE)


EMBLEMS = {
    "eu": emblem_eu,
    "storm": emblem_storm,
    "chart": emblem_chart,
    "skyline": emblem_skyline,
    "rocket": emblem_rocket,
    "down": emblem_down,
}


def draw_lead_art(draw, x, y, w, h):
    """Night scene for the lead story: sky, stars, dunes, radar, blast."""
    draw.rectangle([x, y, x + w, y + h], fill=NAVY)
    # Stars.
    for sx, sy, r in [(24, 22, 2), (70, 48, 1), (120, 18, 2), (170, 60, 1),
                      (210, 30, 2), (250, 70, 1), (300, 26, 2), (350, 52, 1),
                      (40, 90, 1), (330, 92, 2), (150, 96, 1), (280, 100, 1)]:
        draw.ellipse([x + sx - r, y + sy - r, x + sx + r, y + sy + r],
                     fill=(240, 240, 220))
    # Moon.
    draw.ellipse([x + w - 64, y + 18, x + w - 30, y + 52], fill=(238, 232, 200))
    draw.ellipse([x + w - 56, y + 24, x + w - 30, y + 52], fill=NAVY)
    # Blast: layered starburst over the base.
    bx, by = x + w * 0.62, y + h * 0.42
    for radius, colour in [(58, (244, 120, 32)), (44, (250, 170, 60)),
                           (30, (252, 214, 110))]:
        pts = []
        for i in range(16):
            a = math.pi * i / 8
            rr = radius if i % 2 == 0 else radius * 0.45
            pts.append((bx + rr * math.cos(a), by + rr * math.sin(a)))
        draw.polygon(pts, fill=colour)
    # Smoke.
    for sx, sy, r in [(bx - 52, by - 34, 12), (bx - 66, by - 18, 15),
                      (bx + 52, by - 40, 11), (bx + 64, by - 22, 13)]:
        draw.ellipse([sx - r, sy - r, sx + r, sy + r], fill=(150, 150, 165))
    # Dunes.
    draw.polygon([(x, y + h), (x, y + h * 0.82), (x + w * 0.4, y + h * 0.72),
                  (x + w * 0.7, y + h * 0.84), (x + w, y + h * 0.76),
                  (x + w, y + h)], fill=(38, 52, 84))
    draw.polygon([(x, y + h), (x, y + h * 0.92), (x + w * 0.5, y + h * 0.86),
                  (x + w, y + h * 0.9), (x + w, y + h)], fill=(24, 32, 56))
    # Control tower and radar dome on the base.
    rx, ry = x + 64, y + h - 66
    draw.rectangle([rx - 8, ry - 52, rx + 8, ry], fill=(200, 200, 210))
    draw.rectangle([rx - 16, ry - 64, rx + 16, ry - 52], fill=(200, 200, 210))
    draw.line([(rx, ry - 64), (rx, ry - 84)], fill=(200, 200, 210), width=3)
    draw.pieslice([rx + 14, ry - 88, rx + 62, ry - 40], start=270, end=90,
                  fill=(220, 220, 230))
    draw.line([(rx + 38, ry - 64), (rx + 38, ry - 40)],
              fill=(220, 220, 230), width=3)
    # Blast glow on the ground.
    draw.ellipse([bx - 64, y + h - 22, bx + 64, y + h - 8],
                 fill=(244, 120, 32))


def draw_story_panel(draw, x, y, w, h, story):
    """One of the six small panels: band, headline, summary, emblem.

    Text lives in the left column; the emblem owns a fixed column on
    the right, so no glyph ever runs underneath it.
    """
    panel(draw, x, y, w, h)
    band_h = 30
    draw.rounded_rectangle([x, y, x + w, y + band_h + 6], radius=6,
                           fill=story["accent"])
    draw.rectangle([x, y + band_h, x + w, y + band_h + 6],
                   fill=story["accent"])
    kicker_font = font(SANS_BOLD, 15)
    draw.text((x + 12, y + 7), story["kicker"], font=kicker_font,
              fill=(255, 255, 255))
    tx = x + 14
    ty = y + band_h + 12
    tw = w - 28 - 78
    head_font = font(SANS_BOLD, 22)
    ty = draw_wrapped(draw, tx, ty, story["headline"], head_font, tw, INK,
                      leading=26)
    body_font = font(SANS, 16)
    draw_wrapped(draw, tx, ty + 6, story["body"], body_font, tw,
                 (60, 60, 60), leading=20)
    ex, ey, ew, eh = x + w - 76, y + band_h + (h - band_h - 52) // 2, 62, 52
    EMBLEMS[story["emblem"]](draw, ex, ey, ew, eh)


def render():
    """Compose the whole front page and return the PIL image."""
    img = Image.new("RGB", (WIDTH, HEIGHT), PAPER)
    draw = ImageDraw.Draw(img)

    # Masthead.
    draw.line([(MARGIN, 16), (WIDTH - MARGIN, 16)], fill=INK, width=3)
    mast_font = font(SERIF_BOLD, 52)
    centred(draw, WIDTH // 2, 26, "THE WORLD IN ONE IMAGE", mast_font, INK)
    draw.line([(MARGIN, 92), (WIDTH - MARGIN, 92)], fill=INK, width=2)

    # Date banner.
    draw.rectangle([MARGIN, 100, WIDTH - MARGIN, 140], fill=RED)
    date_font = font(SANS_BOLD, 30)
    centred(draw, WIDTH // 2, 106, "FRIDAY  27 NOVEMBER 2026", date_font,
            (255, 255, 255))
    sub_font = font(SANS, 19)
    centred(draw, WIDTH // 2, 148,
            "The day's world news, summed up in a single picture",
            sub_font, GREY)

    # Lead story.
    lead_y, lead_h = 180, 288
    panel(draw, MARGIN, lead_y, WIDTH - 2 * MARGIN, lead_h)
    art_w = 420
    draw_lead_art(draw, MARGIN + 2, lead_y + 2, art_w, lead_h - 4)
    lx = MARGIN + art_w + 24
    lw = WIDTH - MARGIN - lx - 16
    kicker_font = font(SANS_BOLD, 19)
    draw.text((lx, lead_y + 18), LEAD["kicker"], font=kicker_font, fill=RED)
    head_font = font(SANS_BOLD, 37)
    ty = draw_wrapped(draw, lx, lead_y + 50, LEAD["headline"], head_font,
                      lw, INK, leading=43)
    body_font = font(SANS, 20)
    draw_wrapped(draw, lx, ty + 10, LEAD["body"], body_font, lw,
                 (60, 60, 60), leading=26)

    # Six story panels in two rows of three.
    gap = 12
    pw = (WIDTH - 2 * MARGIN - 2 * gap) // 3
    ph = 196
    rows = [(484, STORIES[0:3]), (692, STORIES[3:6])]
    for row_y, row in rows:
        for i, story in enumerate(row):
            px = MARGIN + i * (pw + gap)
            draw_story_panel(draw, px, row_y, pw, ph, story)

    # Numbers strip.
    strip_y, strip_h = 904, 52
    draw.rectangle([MARGIN, strip_y, WIDTH - MARGIN, strip_y + strip_h],
                   fill=INK)
    num_font = font(SANS_BOLD, 17)
    num_lines = wrap_text(draw, NUMBERS, num_font, WIDTH - 2 * MARGIN - 24)
    ny = strip_y + (strip_h - len(num_lines) * 21) // 2
    for line in num_lines:
        centred(draw, WIDTH // 2, ny, line, num_font, (255, 255, 255))
        ny += 21

    # Footer.
    foot_font = font(SANS, 15)
    foot_lines = wrap_text(draw, FOOTER, foot_font, WIDTH - 2 * MARGIN - 10)
    fy = 968
    for line in foot_lines:
        centred(draw, WIDTH // 2, fy, line, foot_font, GREY)
        fy += 19

    draw.line([(MARGIN, HEIGHT - 14), (WIDTH - MARGIN, HEIGHT - 14)],
              fill=INK, width=2)
    return img


def main():
    image = render()
    out_path = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                            "entry.png")
    image.save(out_path, format="PNG", optimize=True)
    size = os.path.getsize(out_path)
    print("wrote %s (%dx%d, %d bytes)" % (out_path, WIDTH, HEIGHT, size))
    if size > 1048576:
        print("ERROR: entry.png is over the 1 MiB gate", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
