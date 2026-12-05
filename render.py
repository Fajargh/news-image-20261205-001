#!/usr/bin/env python3
"""Render 'THE WORLD TODAY' - Saturday, 5 December 2026 - as a 1024x1024
newspaper front page. Every illustration is drawn from scratch with Pillow;
no photos, no downloaded assets, no network. Deterministic output: fixed
content, no timestamps, no randomness, so repeated runs are byte-identical.
"""

from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
PAPER = (247, 242, 231)
INK = (17, 17, 17)
RED = (178, 34, 34)
BLUE = (28, 68, 142)
GREY = (96, 96, 96)
LIGHT = (214, 209, 198)
SEA = (46, 110, 150)
GOLD = (176, 132, 32)

SERIF = "/usr/share/fonts/truetype/liberation/LiberationSerif-Regular.ttf"
SERIF_B = "/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf"
SERIF_I = "/usr/share/fonts/truetype/liberation/LiberationSerif-Italic.ttf"
SANS = "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf"
SANS_B = "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"


def font(path, size):
    return ImageFont.truetype(path, size)


def wrap(d, text, fnt, max_w):
    """Greedy word wrap; returns list of lines that fit max_w."""
    words = text.split()
    lines, cur = [], ""
    for word in words:
        trial = (cur + " " + word).strip()
        if d.textlength(trial, font=fnt) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def para(d, x, y, text, fnt, max_w, leading, color=INK):
    """Draw wrapped paragraph; return y after last line."""
    for line in wrap(d, text, fnt, max_w):
        d.text((x, y), line, font=fnt, fill=color)
        y += leading
    return y


def kicker(d, x, y, text, color=RED, size=14):
    d.text((x, y), text.upper(), font=font(SANS_B, size), fill=color)
    return y + size + 5


def rule(d, x0, y, x1, width=2, color=INK):
    d.line([(x0, y), (x1, y)], fill=color, width=width)


def headline(d, x, y, text, size, max_w, leading=None, color=INK):
    """Draw a bold serif headline, wrapped; return y after last line."""
    fnt = font(SERIF_B, size)
    lead = leading if leading is not None else size + 4
    for line in wrap(d, text, fnt, max_w):
        d.text((x, y), line, font=fnt, fill=color)
        y += lead
    return y


def story_card(d, x, y, w, kick, head, body, art, head_size=25, art_h=76):
    """One story: kicker, headline, body text, illustration at bottom."""
    rule(d, x, y, x + w, width=2)
    y += 8
    y = kicker(d, x, y, kick)
    y = headline(d, x, y, head, head_size, w, leading=head_size + 4)
    y += 4
    y = para(d, x, y, body, font(SERIF, 16), w, 20)
    y += 6
    art(d, x, y, w, art_h)
    return y + art_h


def burst(d, cx, cy, r, color):
    """Starburst explosion: alternating long/short spikes."""
    import math
    pts = []
    for i in range(24):
        ang = i * math.pi / 12
        rr = r if i % 2 == 0 else r * 0.45
        pts.append((cx + rr * math.cos(ang), cy + rr * math.sin(ang)))
    d.polygon(pts, fill=color)
    d.ellipse([cx - r * 0.42, cy - r * 0.42, cx + r * 0.42, cy + r * 0.42],
              fill=(245, 196, 66))


# ---------------------------------------------------------------------------
# Illustrations (all drawn from scratch)
# ---------------------------------------------------------------------------

def art_sarov(d, x, y, w, h):
    """Nuclear research centre: grey blocks, cooling tower, blast burst."""
    d.rectangle([x, y, x + w, y + h], fill=(226, 220, 205),
                outline=INK, width=2)
    # ground + sky band
    d.rectangle([x, y + h - 26, x + w, y + h], fill=(120, 122, 110))
    # cooling tower
    tx = x + 30
    d.polygon([(tx, y + h - 26), (tx + 14, y + 14), (tx + 46, y + 14),
               (tx + 60, y + h - 26)], fill=(196, 192, 180), outline=INK)
    d.ellipse([tx + 12, y + 8, tx + 48, y + 20], fill=(150, 148, 138),
              outline=INK)
    # facility blocks
    d.rectangle([x + 110, y + 58, x + 210, y + h - 26], fill=(168, 164, 150),
                outline=INK, width=2)
    d.rectangle([x + 220, y + 82, x + 300, y + h - 26], fill=(150, 146, 132),
                outline=INK, width=2)
    for wx in (125, 155, 185):
        d.rectangle([wx, y + 72, wx + 16, y + 92], fill=(247, 242, 231),
                    outline=INK)
    # blast burst over the far block
    burst(d, x + w - 90, y + 52, 52, (214, 84, 32))
    d.text((x + 12, y + h - 22), "RFNC-VNIIEF, SAROV",
           font=font(SANS_B, 12), fill=(247, 242, 231))


def art_bitcoin(d, x, y, w, h):
    """Falling chart: red line plunging below a $50,000 line, coin disc."""
    d.rectangle([x, y, x + w, y + h], fill=(226, 220, 205),
                outline=INK, width=2)
    # grid
    for gy in range(1, 4):
        yy = y + gy * h // 4
        d.line([(x + 8, yy), (x + w - 8, yy)], fill=LIGHT, width=1)
    # $50k threshold line
    ty = y + h // 2 - 6
    d.line([(x + 8, ty), (x + w - 8, ty)], fill=RED, width=2)
    d.text((x + 12, ty - 18), "$50,000", font=font(SANS_B, 12), fill=RED)
    # plunging line
    pts = [(x + 12, y + 14), (x + w * 0.3, y + 22), (x + w * 0.5, y + 18),
           (x + w * 0.68, y + 40), (x + w * 0.85, y + h - 16),
           (x + w - 12, y + h - 10)]
    d.line(pts, fill=RED, width=4)
    d.ellipse([pts[-1][0] - 5, pts[-1][1] - 5, pts[-1][0] + 5, pts[-1][1] + 5],
              fill=RED)
    # coin
    cx, cy = x + w - 52, y + 26
    d.ellipse([cx - 20, cy - 20, cx + 20, cy + 20], fill=(245, 196, 66),
              outline=(176, 132, 32), width=2)
    d.text((cx - 8, cy - 15), "B", font=font(SANS_B, 26), fill=(120, 84, 10))


def art_boat(d, x, y, w, h):
    """Capsized migrant boat in rough Atlantic waves off Mauritania."""
    d.rectangle([x, y, x + w, y + h], fill=(178, 205, 222),
                outline=INK, width=2)
    # waves
    for wy in (y + 30, y + 52, y + 74):
        for wx in range(0, w - 20, 40):
            d.arc([x + wx, wy, x + wx + 40, wy + 22], 180, 360, fill=SEA,
                  width=3)
    # capsized hull, upside down
    d.polygon([(x + 40, y + h - 34), (x + w - 60, y + h - 34),
               (x + w - 90, y + h - 12), (x + 70, y + h - 12)],
              fill=(120, 72, 40), outline=INK)
    d.rectangle([x + 60, y + h - 44, x + w - 80, y + h - 34], fill=(96, 56, 30))
    # people in the water
    for px, py in [(x + 30, y + 44), (x + 120, y + 60), (x + w - 90, y + 40)]:
        d.ellipse([px, py, px + 10, py + 10], fill=(17, 17, 17))
    d.text((x + 12, y + 6), "OFF NOUADHIBOU, MAURITANIA",
           font=font(SANS_B, 11), fill=(28, 68, 142))


def art_transcript(d, x, y, w, h):
    """A forged document stamped FAKE, between French and British flags."""
    d.rectangle([x, y, x + w, y + h], fill=(226, 220, 205),
                outline=INK, width=2)
    # French flag
    fx = x + 16
    d.rectangle([fx, y + 12, fx + 22, y + 44], fill=(0, 85, 164))
    d.rectangle([fx + 22, y + 12, fx + 44, y + 44], fill=(247, 242, 231))
    d.rectangle([fx + 44, y + 12, fx + 66, y + 44], fill=(239, 65, 53))
    # British flag (simplified)
    bx = x + w - 82
    d.rectangle([bx, y + 12, bx + 66, y + 44], fill=(1, 33, 105))
    d.line([(bx, y + 12), (bx + 66, y + 44)], fill=(247, 242, 231), width=6)
    d.line([(bx + 66, y + 12), (bx, y + 44)], fill=(247, 242, 231), width=6)
    d.line([(bx + 33, y + 12), (bx + 33, y + 44)], fill=(200, 16, 46),
           width=8)
    d.line([(bx, y + 28), (bx + 66, y + 28)], fill=(200, 16, 46), width=8)
    # document
    dx = x + w // 2 - 52
    d.rectangle([dx, y + 8, dx + 104, y + h - 8], fill=(255, 255, 255),
                outline=INK, width=2)
    for i, ly in enumerate(range(y + 20, y + h - 26, 12)):
        d.line([(dx + 10, ly), (dx + 94 - (i % 3) * 12, ly)], fill=GREY,
               width=2)
    # FAKE stamp
    d.rectangle([x + w // 2 - 46, y + h - 40, x + w // 2 + 46, y + h - 14],
                outline=RED, width=3)
    d.text((x + w // 2 - 34, y + h - 38), "FAKE", font=font(SANS_B, 20),
           fill=RED)


def art_kim(d, x, y, w, h):
    """State visit: red carpet, flags of China and North Korea, Great Hall."""
    d.rectangle([x, y, x + w, y + h], fill=(226, 220, 205),
                outline=INK, width=2)
    # hall
    d.rectangle([x + 30, y + 26, x + w - 30, y + h - 30], fill=(168, 164, 150),
                outline=INK, width=2)
    d.polygon([(x + 14, y + 26), (x + w // 2, y + 4),
               (x + w - 14, y + 26)], fill=(150, 146, 132), outline=INK)
    for cx in range(x + 52, x + w - 52, 44):
        d.rectangle([cx, y + 44, cx + 12, y + h - 30], fill=(120, 116, 104),
                    outline=INK)
    # red carpet
    d.rectangle([x + w // 2 - 26, y + 52, x + w // 2 + 26, y + h - 8],
                fill=(178, 34, 34))
    # Chinese flag (left) and North Korean flag (right)
    d.rectangle([x + 14, y + 8, x + 54, y + 30], fill=(222, 41, 16))
    d.ellipse([x + 20, y + 13, x + 28, y + 21], fill=(255, 222, 0))
    d.rectangle([x + w - 54, y + 8, x + w - 14, y + 30], fill=(255, 255, 255),
                outline=INK)
    d.rectangle([x + w - 54, y + 14, x + w - 14, y + 24], fill=(0, 0, 150))
    d.ellipse([x + w - 38, y + 12, x + w - 28, y + 26], fill=(222, 41, 16))


def art_haiti(d, x, y, w, h):
    """Port-au-Prince: power plant and Coast Guard HQ retaken, flag raised."""
    d.rectangle([x, y, x + w, y + h], fill=(226, 220, 205),
                outline=INK, width=2)
    # skyline
    d.rectangle([x + 16, y + 46, x + 90, y + h - 8], fill=(168, 164, 150),
                outline=INK, width=2)
    d.rectangle([x + 100, y + 30, x + 170, y + h - 8], fill=(150, 146, 132),
                outline=INK, width=2)
    d.rectangle([x + 180, y + 56, x + 250, y + h - 8], fill=(168, 164, 150),
                outline=INK, width=2)
    # flagpole with Haitian flag
    d.line([(x + w - 60, y + 8), (x + w - 60, y + h - 8)], fill=INK, width=3)
    d.rectangle([x + w - 58, y + 10, x + w - 14, y + 34], fill=(0, 32, 91))
    d.rectangle([x + w - 58, y + 22, x + w - 14, y + 34], fill=(210, 16, 52))
    d.ellipse([x + w - 44, y + 14, x + w - 32, y + 26], fill=(255, 255, 255))
    # sun
    d.ellipse([x + 12, y + 8, x + 36, y + 32], fill=(245, 196, 66),
              outline=(176, 132, 32), width=2)


# ---------------------------------------------------------------------------
# Front page composition
# ---------------------------------------------------------------------------

def build():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    M = 36  # margin
    CW = W - 2 * M  # 952

    # --- top strip -------------------------------------------------------
    d.text((M, 20), "SATURDAY EDITION  ·  WORLD NEWS IN ONE PAGE",
           font=font(SANS_B, 14), fill=GREY)
    d.text((W - M - 250, 20), "PRICE: ONE DAY'S NEWS",
           font=font(SANS_B, 14), fill=GREY)
    rule(d, M, 44, W - M, width=3)

    # --- masthead --------------------------------------------------------
    title = "THE WORLD TODAY"
    tf = font(SERIF_B, 84)
    tw = d.textlength(title, font=tf)
    d.text(((W - tw) / 2, 48), title, font=tf, fill=INK)
    rule(d, M, 152, W - M, width=2)
    dateline = "Saturday, 5 December 2026"
    df = font(SERIF_I, 30)
    dw = d.textlength(dateline, font=df)
    d.text(((W - dw) / 2, 158), dateline, font=df, fill=INK)
    rule(d, M, 196, W - M, width=3)

    y = 206
    # --- lead story: Sarov ----------------------------------------------
    y = kicker(d, M, y, "Lead story — Sarov, Russia", size=15)
    y = headline(d, M, y, "Blast kills five at Russia's nuclear centre",
                 41, CW, leading=45)
    y += 4
    art_w, art_h = 590, 112
    art_sarov(d, M, y, art_w, art_h)
    tx = M + art_w + 18
    tw2 = W - M - tx
    ty = y
    ty = para(d, tx, ty,
              "Five people were killed in an explosion in the "
              "conventional-munitions area of the RFNC-VNIIEF nuclear "
              "centre at Sarov, officials said.",
              font(SERIF, 16), tw2, 20)
    ty += 4
    ty = para(d, tx, ty,
              "Officials said the blast posed no environmental or "
              "public threat.",
              font(SERIF, 16), tw2, 20)
    y = y + art_h + 12

    # --- row A: Bitcoin | migrant boat -----------------------------------
    col_w = (CW - 24) // 2
    yA = story_card(
        d, M, y, col_w,
        "Markets — New York",
        "Bitcoin crashes below $50,000",
        "Bitcoin fell to a two-year low as mounting fears over "
        "encryption security rattled crypto markets, with fear gauges "
        "at record lows. (WSJ / BBC)",
        art_bitcoin, head_size=24)
    yB = story_card(
        d, M + col_w + 24, y, col_w,
        "Migration — Mauritania",
        "Up to 224 feared dead as boat capsizes",
        "A boat that left Bargny in Senegal with 314 to 395 migrants "
        "capsized near Nouadhibou on the Mauritanian coast. "
        "(Reuters / AP)",
        art_boat, head_size=24)
    y = max(yA, yB) + 10

    # --- row B: forged transcript | Kim visit ----------------------------
    yA = story_card(
        d, M, y, col_w,
        "Disinformation — Paris & London",
        "Fake Macron–Burnham call denounced",
        "France and Britain called a leaked transcript of their leaders "
        "a Russian forgery, as Moscow summoned envoys and a senior "
        "Russian figure issued threats. (BBC)",
        art_transcript, head_size=24)
    yB = story_card(
        d, M + col_w + 24, y, col_w,
        "Diplomacy — Beijing",
        "Kim wraps up first state visit to China",
        "Kim Jong Un concluded his first state visit to China after "
        "talks with Xi Jinping, in a trip heavy on pomp and symbolism. "
        "(Reuters)",
        art_kim, head_size=24)
    y = max(yA, yB) + 10

    # --- row C: Haiti strip ----------------------------------------------
    rule(d, M, y, W - M, width=2)
    y += 8
    y = kicker(d, M, y, "Haiti — Port-au-Prince", size=14)
    hy = y
    y = headline(d, M, y, "Forces retake key ground from gangs", 26, 620,
                 leading=30)
    y = para(d, M, y,
             "Local and international forces seized back a power plant and "
             "the Coast Guard headquarters on the outskirts of the capital. "
             "(Associated Press)",
             font(SERIF, 16), 620, 20)
    art_haiti(d, M + 660, hy - 4, CW - 660, 76)
    y = hy + 84

    # --- also-today ticker + footer --------------------------------------
    rule(d, M, y, W - M, width=2)
    y += 6
    ticker = ("ALSO TODAY:  Lagarde chosen to lead the World Economic Forum  ·  "
              "Trump: Putin not expected at Miami G20  ·  "
              "Cuba condemns jet flight over Havana")
    y = para(d, M, y, ticker, font(SANS_B, 13), CW, 17, color=GREY)
    y += 4
    rule(d, M, y, W - M, width=1, color=GREY)
    y += 4
    foot = ("All stories first reported on Saturday, 5 December 2026  ·  "
            "Sources: BBC, Reuters, Associated Press, The Wall Street Journal")
    d.text((M, y), foot, font=font(SANS, 12), fill=GREY)
    return img


def main():
    import os
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "out")
    os.makedirs(out_dir, exist_ok=True)
    img = build()
    img.save(os.path.join(out_dir, "entry.png"), "PNG")
    # also keep a copy next to the script for the repo
    img.save(os.path.join(os.path.dirname(os.path.abspath(__file__)),
                          "entry.png"), "PNG")


if __name__ == "__main__":
    main()
