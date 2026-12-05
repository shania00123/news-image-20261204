#!/usr/bin/env python3
"""Render the Friday 4 December 2026 front page (1024x1024 PNG).

Offline drawing script. The submitted program (main.py) does not need
Pillow at grade time; it copies poster.png to /output/entry.png.
"""
from PIL import Image, ImageDraw, ImageFont

W = H = 1024
CREAM = (247, 241, 227)
NAVY = (20, 33, 61)
GOLD = (184, 134, 11)
RED = (185, 28, 28)
INK = (30, 30, 30)
MUTED = (90, 90, 90)
CARD = (255, 252, 245)
LINE = (200, 190, 170)

SERIF_B = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"
SANS_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"


def font(path, size):
    return ImageFont.truetype(path, size)


def wrap(draw, text, fnt, max_w):
    words, lines, cur = text.split(), [], ""
    for word in words:
        trial = (cur + " " + word).strip()
        if draw.textlength(trial, font=fnt) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def text_block(draw, xy, text, fnt, fill, max_w, leading=4, max_lines=4):
    x, y = xy
    for line in wrap(draw, text, fnt, max_w)[:max_lines]:
        draw.text((x, y), line, font=fnt, fill=fill)
        y += fnt.size + leading
    return y


def badge(draw, x, y, label):
    fnt = font(SANS_B, 11)
    w = int(draw.textlength(label, font=fnt)) + 12
    colors = {"CONFIRMED": (21, 101, 52), "OFFICIAL": NAVY,
              "REPORTED": (120, 80, 0), "CLAIM": RED}
    draw.rounded_rectangle([x, y, x + w, y + 18], radius=4,
                           fill=colors.get(label, NAVY))
    draw.text((x + 6, y + 3), label, font=fnt, fill=(255, 255, 255))
    return w


def number_dot(draw, x, y, n):
    draw.ellipse([x, y, x + 24, y + 24], fill=RED)
    fnt = font(SANS_B, 13)
    t = str(n)
    tw = draw.textlength(t, font=fnt)
    draw.text((x + (24 - tw) / 2, y + 4), t, font=fnt, fill=(255, 255, 255))


def scene_kyiv(draw, box):
    x0, y0, x1, y1 = box
    draw.rectangle(box, fill=(38, 48, 74))
    # half-mast flag
    draw.line([x0 + 40, y0 + 12, x0 + 40, y1 - 12], fill=(230, 230, 230), width=3)
    draw.rectangle([x0 + 40, y0 + 34, x0 + 86, y0 + 48], fill=(60, 120, 200))
    draw.rectangle([x0 + 40, y0 + 48, x0 + 86, y0 + 62], fill=(240, 200, 40))
    # candles
    for i in range(5):
        cx = x0 + 130 + i * 34
        draw.rectangle([cx, y1 - 34, cx + 8, y1 - 12], fill=(245, 240, 220))
        draw.ellipse([cx, y1 - 46, cx + 8, y1 - 32], fill=(255, 170, 40))
    draw.text((x0 + 100, y0 + 10), "FLAGS HALF-MAST", font=font(SANS_B, 11),
              fill=(255, 255, 255))


def scene_india(draw, box):
    x0, y0, x1, y1 = box
    draw.rectangle(box, fill=(250, 244, 224))
    draw.text((x0 + 16, y0 + 14), "6.00%", font=font(SERIF_B, 44), fill=NAVY)
    draw.text((x0 + 16, y0 + 64), "repo rate  +50 bp", font=font(SANS_B, 14), fill=RED)
    # rising arrow
    pts = [(x0 + 170, y1 - 20), (x0 + 210, y1 - 38), (x0 + 245, y1 - 30),
           (x0 + 285, y1 - 62)]
    draw.line(pts, fill=RED, width=4)
    draw.polygon([(x0 + 285, y1 - 70), (x0 + 296, y1 - 52), (x0 + 272, y1 - 54)],
                 fill=RED)


def scene_hormuz(draw, box):
    x0, y0, x1, y1 = box
    draw.rectangle(box, fill=(210, 228, 240))
    # sea
    draw.rectangle([x0, y1 - 34, x1, y1], fill=(40, 90, 140))
    # tanker
    draw.rectangle([x0 + 50, y1 - 58, x0 + 220, y1 - 34], fill=(60, 60, 60))
    draw.rectangle([x0 + 190, y1 - 78, x0 + 218, y1 - 58], fill=(90, 90, 90))
    # mine
    mx, my = x0 + 255, y1 - 40
    draw.ellipse([mx, my, mx + 22, my + 22], fill=(30, 30, 30))
    for dx, dy in [(-6, 4), (22, 4), (8, -8), (8, 22)]:
        draw.line([mx + 11, my + 11, mx + 11 + dx, my + 11 + dy],
                  fill=(30, 30, 30), width=3)
    draw.text((x0 + 14, y0 + 10), "STRAIT OF HORMUZ", font=font(SANS_B, 12),
              fill=NAVY)


HEROES = [
    (1, "EUROPE · WAR", "Kyiv holds a day of mourning for 13 killed",
     "Flags half-mast, entertainment cancelled Friday. Strikes on 2-3 Dec "
     "hit homes and an Obolon shopping centre.",
     "WHY IT MATTERS: 13 civilians killed in two days of strikes on the capital.",
     "CONFIRMED", scene_kyiv),
    (2, "ASIA · ECONOMY", "India surprises with a half-point rate hike",
     "Reserve Bank lifted repo rate to 6.00% Friday. Inflation 6.09% tops "
     "its 6% ceiling; growth outlook 7.5%.",
     "WHY IT MATTERS: loans cost more for 1.4 billion people.",
     "OFFICIAL", scene_india),
    (3, "MIDDLE EAST · ENERGY", "Iran says 3 tankers hit mines in Hormuz",
     "Guard Navy says three tankers caught fire on mines. No ship named; "
     "not independently verified.",
     "WHY IT MATTERS: a fifth of world oil sails through this strait.",
     "CLAIM", scene_hormuz),
]

CARDS = [
    (4, "ASIA", "Kim home by train at dawn", "Back from China visit.", "OFFICIAL"),
    (5, "ASIA", "Sara Duterte takes the stand", "VP testifies at trial.", "CONFIRMED"),
    (6, "EUROPE", "5 dead at Sarov nuclear centre", "Russia: radiation normal.", "OFFICIAL"),
    (7, "OCEANIA", "Sydney's first big heatwave", "Fire bans; 41.7C airport.", "CONFIRMED"),
    (8, "AMERICAS", "US payrolls shrink by 6,000", "Forecast +90k; jobless 4%.", "OFFICIAL"),
    (9, "EUROPE", "24-hour general strike in Italy", "Unions walk out; travel hit.", "CONFIRMED"),
    (10, "ASIA", "Papua unrest toll rises to 62", "Police update Friday.", "OFFICIAL"),
    (11, "AMERICAS", "AI stocks slide on OpenAI report", "Revenue ~20% below goal.", "REPORTED"),
    (12, "ASIA", "Kospi soars, then tumbles", "Up 21%, closes down 5%.", "CONFIRMED"),
    (13, "AMERICAS", "Mercosur summit in Montevideo", "Milei, Lula meet amid feud.", "CONFIRMED"),
]

ALSO = [
    "14 Falcon 9 launches CHORUS",
    "15 Chess Game 9; Sindarov 5-3",
    "16 Court: Woolworths misled",
    "17 Bolton faces sentencing",
    "18 Hanukkah first candle lit",
    "19 IMO carbon talks: no deal",
    "20 Iran hosts Eurasian summit",
    "21 Shadow-fleet clampdown vow",
    "22 Indigenous remains go home",
    "23 Somalia cholera 2026 high",
    "24 Vietnam flood emergency",
    "25 NYT shuts down its APIs",
    "26 TGL: 7th team, past $1bn",
    "27 Singeli gets UNESCO listing",
    "28 Nepal: flood missing dead",
    "29 Beirut roads blocked",
    "30 Nobel head: no 2nd term",
    "31 Houthi missile downed: claim",
    "32 Kampala farewell: Chameleone",
]

PINS = {1: (0.52, 0.30), 2: (0.66, 0.44), 3: (0.60, 0.40), 4: (0.76, 0.36),
        5: (0.80, 0.47), 6: (0.58, 0.24), 7: (0.86, 0.72), 8: (0.20, 0.34),
        9: (0.49, 0.32), 10: (0.84, 0.55), 11: (0.16, 0.38), 12: (0.79, 0.36),
        13: (0.30, 0.68)}


def draw_map(draw, box):
    x0, y0, x1, y1 = box
    draw.rounded_rectangle(box, radius=8, fill=(232, 238, 245), outline=LINE)
    draw.text((x0 + 10, y0 + 8), "WHERE IT HAPPENED · PINS 1-13",
              font=font(SANS_B, 12), fill=NAVY)
    # schematic continents as polygons (relative coords)
    def poly(pts):
        return [(x0 + px * (x1 - x0), y0 + 26 + py * (y1 - y0 - 30))
                for px, py in pts]
    continents = [
        [(0.06, 0.28), (0.14, 0.18), (0.26, 0.20), (0.30, 0.32),
         (0.24, 0.44), (0.16, 0.46), (0.10, 0.40)],  # North America
        [(0.24, 0.52), (0.32, 0.54), (0.34, 0.68), (0.29, 0.84),
         (0.25, 0.70)],  # South America
        [(0.44, 0.24), (0.50, 0.18), (0.58, 0.22), (0.56, 0.34),
         (0.48, 0.36)],  # Europe
        [(0.46, 0.42), (0.56, 0.42), (0.60, 0.56), (0.54, 0.74),
         (0.48, 0.62)],  # Africa
        [(0.58, 0.20), (0.74, 0.16), (0.88, 0.24), (0.86, 0.40),
         (0.74, 0.50), (0.66, 0.44), (0.60, 0.34)],  # Asia
        [(0.78, 0.62), (0.90, 0.62), (0.92, 0.74), (0.80, 0.78)],  # Oceania
    ]
    for pts in continents:
        draw.polygon(poly(pts), fill=(196, 210, 196), outline=(150, 170, 150))
    labels = [("N AMERICA", 0.17, 0.23), ("S AMERICA", 0.285, 0.57),
              ("EUROPE", 0.50, 0.19), ("AFRICA", 0.52, 0.52),
              ("ASIA", 0.72, 0.21), ("OCEANIA", 0.84, 0.63)]
    for name, px, py in labels:
        fnt = font(SANS_B, 9)
        cx = x0 + px * (x1 - x0)
        cy = y0 + 26 + py * (y1 - y0 - 30)
        draw.text((cx - draw.textlength(name, font=fnt) / 2, cy), name,
                  font=fnt, fill=(90, 110, 90))
    for n, (px, py) in PINS.items():
        cx = x0 + px * (x1 - x0)
        cy = y0 + 26 + py * (y1 - y0 - 30)
        draw.ellipse([cx - 8, cy - 8, cx + 8, cy + 8], fill=RED)
        fnt = font(SANS_B, 10)
        t = str(n)
        draw.text((cx - draw.textlength(t, font=fnt) / 2, cy - 6), t,
                  font=fnt, fill=(255, 255, 255))


def main():
    img = Image.new("RGB", (W, H), CREAM)
    d = ImageDraw.Draw(img)

    d.text((32, 18), "THE WORLD IN ONE DAY  ·  32 DATED STORIES  ·  6 CONTINENTS",
           font=font(SANS_B, 15), fill=RED)
    d.text((30, 42), "Friday 4 December 2026", font=font(SERIF_B, 54), fill=NAVY)
    d.text((32, 104), "Every counted story happened or was first reported on "
           "Friday 4 December 2026, in some timezone.",
           font=font(SANS, 15), fill=MUTED)
    d.line([32, 130, 992, 130], fill=GOLD, width=3)

    # numbers strip
    nums = [("13", "Kyiv dead mourned"), ("6.00%", "India repo rate"),
            ("3", "tankers, Hormuz claim"), ("41.7C", "Sydney heat"),
            ("-6,000", "US payrolls"), ("62", "Papua toll")]
    x = 32
    for big, small in nums:
        d.text((x, 138), big, font=font(SERIF_B, 22), fill=NAVY)
        d.text((x, 164), small, font=font(SANS, 11), fill=MUTED)
        x += 162
    d.text((32, 184), "FRIDAY IN NUMBERS", font=font(SANS_B, 11), fill=GOLD)
    d.text((32, 200), "THE DAY IN UTC:  dawn Kyiv mourning  ·  12:55 Falcon 9 "
           "CHORUS  ·  13:30 US jobs −6k  ·  14:00 chess Game 9  ·  "
           "evening Hormuz claim",
           font=font(SANS_B, 11.5), fill=NAVY)

    # heroes
    hx, hy, hw, hh = 32, 222, 312, 238
    for i, (n, cat, head, body, why, status, scene) in enumerate(HEROES):
        x0 = hx + i * (hw + 12)
        d.rounded_rectangle([x0, hy, x0 + hw, hy + hh], radius=8,
                            fill=CARD, outline=LINE)
        scene(d, [x0 + 8, hy + 8, x0 + hw - 8, hy + 80])
        number_dot(d, x0 + 10, hy + 86, n)
        d.text((x0 + 42, hy + 90), cat + "  ·  FRI", font=font(SANS_B, 11),
               fill=GOLD)
        y = text_block(d, (x0 + 10, hy + 114), head, font(SERIF_B, 19),
                       INK, hw - 20, leading=2, max_lines=2)
        y = text_block(d, (x0 + 10, y + 2), body, font(SANS, 12.5),
                       INK, hw - 20, leading=2, max_lines=3)
        text_block(d, (x0 + 10, y + 4), why, font(SANS_B, 11.5),
                   NAVY, hw - 20, leading=2, max_lines=2)
        badge(d, x0 + hw - 108, hy + 86, status)

    # cards 4-13, 5 x 2
    cx0, cy0, cw, ch = 32, 470, 188, 104
    for i, (n, cat, head, body, status) in enumerate(CARDS):
        col, row = i % 5, i // 5
        x0 = cx0 + col * (cw + 5)
        y0 = cy0 + row * (ch + 8)
        d.rounded_rectangle([x0, y0, x0 + cw, y0 + ch], radius=6,
                            fill=CARD, outline=LINE)
        bar_colors = {"ASIA": (184, 134, 11), "EUROPE": NAVY,
                      "OCEANIA": (21, 101, 52), "AMERICAS": RED}
        d.rectangle([x0 + 6, y0 + 4, x0 + cw - 6, y0 + 8],
                    fill=bar_colors.get(cat, GOLD))
        number_dot(d, x0 + 8, y0 + 12, n)
        d.text((x0 + 38, y0 + 16), cat + " · FRI", font=font(SANS_B, 10),
               fill=GOLD)
        y = text_block(d, (x0 + 8, y0 + 38), head, font(SERIF_B, 14),
                       INK, cw - 16, leading=1, max_lines=2)
        text_block(d, (x0 + 8, y + 1), body, font(SANS, 10.5),
                   MUTED, cw - 16, leading=1, max_lines=1)
        badge(d, x0 + 8, y0 + ch - 22, status)

    # bottom: map + also list
    draw_map(d, [32, 692, 500, 896])
    d.rounded_rectangle([512, 692, 992, 896], radius=8, fill=CARD, outline=LINE)
    d.text((524, 700), "ALSO ON FRIDAY 4 DECEMBER · 14-32",
           font=font(SANS_B, 13), fill=NAVY)
    col_w = 232
    for i, item in enumerate(ALSO):
        col = 0 if i < 10 else 1
        row = i if i < 10 else i - 10
        text_block(d, (524 + col * col_w, 724 + row * 17), item,
                   font(SANS, 11.5), INK, col_w - 8, leading=0, max_lines=1)

    # footer date check
    d.rounded_rectangle([32, 908, 992, 1006], radius=8, fill=NAVY)
    text_block(d, (44, 914), "DATE CHECK — NOT COUNTED: Kyiv strikes 2-3 Dec "
               "(Friday mourning counted) · chess Game 8 draw 3 Dec · "
               "Gonzalez landing Thu · Huang hearing Thu · "
               "Houthi Saudi-base strike Thu",
               font(SANS_B, 12), (255, 255, 255), 936, leading=2, max_lines=2)
    text_block(d, (44, 952), "Counted = happened or first reported Fri 4 Dec "
               "2026. Badges CONFIRMED / OFFICIAL / REPORTED / CLAIM show "
               "certainty; claims are never shown as fact.",
               font(SANS, 12), (220, 226, 240), 936, leading=2, max_lines=2)
    d.text((44, 986), "32 stories · pins 1-13 on map · heroes carry WHY IT MATTERS",
           font=font(SANS_B, 12), fill=GOLD)

    img.save("poster.png", optimize=True)
    print("poster.png written")


if __name__ == "__main__":
    main()
