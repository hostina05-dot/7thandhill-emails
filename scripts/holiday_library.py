"""Images for HL, Sally's Holiday Edit (Thu Dec 10), after the reference Sally liked:
the hero photo with its script title and button, one tall cream flat-lay of every piece with a small
number beside each, and the handwritten sign-off.

    python3 scripts/holiday_library.py

Pieces: assets/photos/onwhite/<code>.jpg (the site's photo on white). PIECES below sets each piece's
place on the flat-lay; its number is its place in the list, the same as in the letter's key line
(compose.py HL_PIECES keeps the same order).
"""
import math, random
from pathlib import Path
import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont, ImageOps

ROOT = Path(__file__).resolve().parent.parent
R = ROOT / "assets" / "photos" / "onwhite"
PH = ROOT / "assets" / "photos"
F = ROOT / "assets" / "fonts"
OUT = ROOT / "assets" / "images"
HERO_SRC = PH / "holiday-edit-hero.jpg"   # the model with the coupe by the tree (the user, Dec 9)

CREAM = (239, 233, 220)
W, H = 1200, 3500

# code, centre x, centre y, longer side, rotation (degrees)
# Sally's 20 photos (Dec 9), assets/photos/hl-pieces/NN.jpg: file no., centre x, centre y, longer side, rotation
PIECES = [(1, 380, 210, 640, -3), (2, 245, 670, 430, 4), (3, 670, 650, 380, -6), (4, 1035, 720, 560, 3),
          (5, 175, 1170, 500, -4), (6, 560, 1150, 430, 5), (7, 950, 1230, 410, -5),
          (8, 330, 1660, 420, 6), (9, 720, 1650, 440, -4),
          (10, 210, 2090, 410, -6), (11, 620, 2070, 450, 3), (12, 1015, 2060, 350, 8),
          (13, 230, 2560, 470, -3), (14, 520, 2580, 540, 4), (15, 830, 2540, 420, -2), (16, 1110, 2580, 580, 3),
          (17, 115, 3070, 580, -2), (18, 360, 3080, 500, 3), (19, 630, 3090, 580, -3), (20, 900, 3080, 510, 5)]


def font(n, s, w=None):
    f = ImageFont.truetype(str(F / n), s)
    if w:
        try: f.set_variation_by_axes([w])
        except Exception: pass
    return f


def shadow(canvas, alpha, pos, off=(8, 12), blur=12, op=0.28):
    """Darken the canvas under a layer's alpha, as a soft drop shadow."""
    m = Image.new("L", canvas.size, 0)
    m.paste(alpha.point(lambda v: int(v * op)), (pos[0] + off[0], pos[1] + off[1]))
    m = m.filter(ImageFilter.GaussianBlur(blur))
    dark = Image.new("RGB", canvas.size, (40, 34, 26))
    return Image.composite(dark, canvas, m)


def card(canvas, src, box, w, rot, pos, border=14, paper=(250, 247, 240)):
    """A photo print laid on the table: cropped, white border, slight turn, shadow."""
    im = Image.open(src).convert("RGB")
    bw, bh = box
    k = max(bw / im.width, bh / im.height)
    im = im.resize((round(im.width * k), round(im.height * k)), Image.LANCZOS)
    x0, y0 = (im.width - bw) // 2, (im.height - bh) // 2
    im = im.crop((x0, y0, x0 + bw, y0 + bh))
    im = ImageOps.expand(im, border, fill=paper).convert("RGBA")
    k = w / im.width
    im = im.resize((w, round(im.height * k)), Image.LANCZOS).rotate(rot, resample=Image.BICUBIC, expand=True)
    canvas = shadow(canvas, im.split()[-1], pos, off=(10, 16), blur=16, op=0.35)
    canvas.paste(im, pos, im)
    return canvas


# numbers that would sit on a neighbour's chain go just inside their own necklace instead
NUM_SHIFT = {18: (70, 14), 19: (70, 14)}


def piece_image(code, size, rot):
    src = ROOT / "assets" / "photos" / "hl-pieces" / f"{code:02d}.jpg" if isinstance(code, int) else R / f"{code}.jpg"
    a = np.asarray(Image.open(src).convert("RGB")).astype(np.float32)
    b = 20
    border = np.concatenate([a[:b].reshape(-1, 3), a[-b:].reshape(-1, 3), a[:, :b].reshape(-1, 3), a[:, -b:].reshape(-1, 3)])
    a = np.clip(a * (255 / np.median(border, 0)), 0, 255)
    lum = a.mean(2, keepdims=True)
    a = a + (255 - a) * np.clip((lum - 232) / 16, 0, 1)       # paper and faint studio shadow -> white
    ink = (255 - a.min(2)) > 14
    ys, xs = np.nonzero(ink)
    y0, y1 = np.percentile(ys, [0.3, 99.7]).astype(int); x0, x1 = np.percentile(xs, [0.3, 99.7]).astype(int)
    im = Image.fromarray(a.astype(np.uint8)).crop((max(0, x0 - 6), max(0, y0 - 6), x1 + 6, y1 + 6))
    k = size / max(im.size)
    im = im.resize((round(im.width * k), round(im.height * k)), Image.LANCZOS)
    im = im.rotate(rot, resample=Image.BICUBIC, expand=True, fillcolor="white")
    alpha = Image.fromarray((np.clip((255 - np.asarray(im).min(2).astype(np.float32) - 10) * 4, 0, 255)).astype(np.uint8))
    return im, alpha


def ribbon(canvas, pts, width=46, col=(34, 62, 46)):
    """A length of green satin ribbon: a smooth band whose width and sheen turn as it twists."""
    lay = Image.new("RGBA", canvas.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    pts = np.array(pts, np.float32)
    tang = np.gradient(pts, axis=0); tang /= np.linalg.norm(tang, axis=1, keepdims=True)
    norm = np.stack([-tang[:, 1], tang[:, 0]], 1)
    tw = np.abs(np.cos(np.arange(len(pts)) / 9.0))
    half = (4 + width * tw / 2)[:, None]
    left, right = pts + norm * half, pts - norm * half
    for i in range(len(pts) - 1):
        s_ = 0.7 + 0.7 * tw[i] ** 2
        c = tuple(min(255, int(v * s_)) for v in col) + (255,)
        d.polygon([tuple(left[i]), tuple(left[i + 1]), tuple(right[i + 1]), tuple(right[i])], fill=c)
    canvas = shadow(canvas, lay.split()[-1], (0, 0), off=(8, 12), blur=10, op=0.3)
    canvas.paste(lay, (0, 0), lay)
    return canvas


def sprig(canvas, x0, y0, ang, length):
    lay = Image.new("RGBA", canvas.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    pts = [(x0 + math.cos(ang) * length * t + math.sin(t * 3) * 8, y0 + math.sin(ang) * length * t) for t in np.linspace(0, 1, 30)]
    d.line(pts, fill=(84, 62, 44, 255), width=5)
    for i, (x, y) in enumerate(pts[2:]):
        for s in (-1, 1):
            a = ang + s * 0.9; L = 30 * (1 - i / 40)
            d.line((x, y, x + math.cos(a) * L, y + math.sin(a) * L), fill=(46, 84, 52, 255), width=8)
            d.line((x, y, x + math.cos(a) * L * 0.8, y + math.sin(a) * L * 0.8), fill=(92, 134, 90, 255), width=2)
    canvas = shadow(canvas, lay.split()[-1], (0, 0), off=(6, 9), blur=6, op=0.3)
    canvas.paste(lay, (0, 0), lay)
    return canvas


def letter_card(canvas, pos, rot):
    """Sally's note on cream card with a green border, and a green wax seal with the star."""
    w, h = 300, 400
    c = Image.new("RGB", (w, h), (251, 248, 241)); d = ImageDraw.Draw(c)
    d.rectangle((0, 0, w - 1, h - 1), outline=(34, 62, 46), width=16)
    hw = font("LaBelleAurore.ttf", 25)
    for i, t in enumerate(["My dearest,", "a little gold for", "the story you're", "still writing.", "", "Merry Christmas", "and all my love,"]):
        d.text((36, 40 + i * 42), t, font=hw, fill=(60, 52, 46))
    f = font("Montserrat[wght].ttf", 15, 500)
    t = "7TH & HILL"; d.text(((w - d.textlength(t, font=f) - 6 * len(t)) / 2 + 80, h - 52), t, font=f, fill=(34, 62, 46))
    c = c.convert("RGBA").rotate(rot, resample=Image.BICUBIC, expand=True)
    canvas = shadow(canvas, c.split()[-1], pos, off=(10, 16), blur=16, op=0.35)
    canvas.paste(c, pos, c)
    # wax seal on the card's lower-left corner
    sx, sy = pos[0] + c.width - 70, pos[1] + c.height - 60
    lay = Image.new("RGBA", canvas.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    blob = [(sx + (62 + 6 * math.sin(a * 5) + 3 * math.cos(a * 9)) * math.cos(a), sy + (60 + 5 * math.cos(a * 4)) * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 80)]
    d.polygon(blob, fill=(30, 58, 42, 255)); d.ellipse((sx - 44, sy - 44, sx + 44, sy + 44), fill=(38, 72, 52, 255))
    d.ellipse((sx - 40, sy - 40, sx + 40, sy + 40), outline=(24, 46, 34, 255), width=3)
    p = []
    for i in range(16):
        r = 30 if i % 2 == 0 else 10; a = math.pi * i / 8 - math.pi / 2
        p.append((sx + r * math.cos(a), sy + r * math.sin(a)))
    d.polygon(p, fill=(196, 160, 92, 255))
    canvas = shadow(canvas, lay.split()[-1], (0, 0), off=(5, 8), blur=6, op=0.4)
    canvas.paste(lay, (0, 0), lay)
    return canvas


def candle(canvas, cx, cy):
    """A short ivory pillar candle in a brass holder, seen from the side, lit."""
    lay = Image.new("RGBA", canvas.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    d.rectangle((cx - 52, cy + 120, cx + 52, cy + 200), fill=(176, 140, 72, 255))
    d.ellipse((cx - 70, cy + 186, cx + 70, cy + 214), fill=(160, 124, 60, 255))
    d.ellipse((cx - 56, cy + 110, cx + 56, cy + 132), fill=(196, 160, 92, 255))
    d.rectangle((cx - 44, cy - 60, cx + 44, cy + 122), fill=(244, 236, 216, 255))
    d.ellipse((cx - 44, cy - 74, cx + 44, cy - 46), fill=(250, 244, 228, 255))
    d.line((cx, cy - 62, cx, cy - 80), fill=(40, 30, 20, 255), width=3)
    canvas = shadow(canvas, lay.split()[-1], (0, 0), off=(14, 10), blur=12, op=0.3)
    canvas.paste(lay, (0, 0), lay)
    glow = Image.new("RGBA", canvas.size, (0, 0, 0, 0)); g = ImageDraw.Draw(glow)
    for r, a in [(80, 50), (42, 110)]:
        g.ellipse((cx - r * 0.6, cy - 105 - r, cx + r * 0.6, cy - 105 + r * 0.7), fill=(255, 200, 120, a))
    g.polygon([(cx, cy - 140), (cx + 11, cy - 98), (cx, cy - 82), (cx - 11, cy - 98)], fill=(255, 230, 170, 255))
    glow = glow.filter(ImageFilter.GaussianBlur(4))
    base = canvas.convert("RGBA"); base.alpha_composite(glow)
    return base.convert("RGB")


def flatlay():
    random.seed(3); np.random.seed(3)
    y, x = np.mgrid[0:H, 0:W].astype(np.float32)
    paper = np.array(CREAM, np.float32)[None, None, :]
    paper = paper + np.random.normal(0, 1.6, (H, W, 1))
    im = Image.fromarray(np.clip(paper, 0, 255).astype(np.uint8))
    # props first, pieces on top (as in the reference: prints, ribbon, a note, a candle)
    im = card(im, PH / "bookbox-library.jpg", (420, 540), 330, 0, (950, 60))
    im = sprig(im, 1230, 470, 3.0, 230); im = sprig(im, 1225, 500, 2.75, 180)
    d = ImageDraw.Draw(im)
    for bx, by in [(1050, 470), (1072, 452), (1070, 492)]:
        d.ellipse((bx - 13, by - 13, bx + 13, by + 13), fill=(250, 248, 244), outline=(214, 208, 198))
    im = card(im, PH / "corner-7th-hill-1920s.jpg", (420, 330), 300, 7, (950, 2960))
    im = ribbon(im, [(20 + t * 9.5, 3430 + 35 * math.sin(t / 9)) for t in range(0, 125)])
    im = letter_card(im, (925, 1440), 5)
    nums = []
    for i, (code, cx, cy, size, rot) in enumerate(PIECES, 1):
        pim, alpha = piece_image(code, size, rot)
        pos = (int(cx - pim.width / 2), int(cy - pim.height / 2))
        im = shadow(im, alpha, pos, off=(6, 10), blur=8, op=0.22)
        region = im.crop((pos[0], pos[1], pos[0] + pim.width, pos[1] + pim.height))
        im.paste(ImageChops.multiply(region, pim), pos)
        bx = np.nonzero(np.asarray(alpha).max(0) > 60)[0]; by = np.nonzero(np.asarray(alpha).max(1) > 60)[0]
        dx, dy = NUM_SHIFT.get(i, (0, 0))
        nums.append((i, pos[0] + bx.min() - 34 + dx, pos[1] + by.min() - 8 + dy))
    d = ImageDraw.Draw(im)
    f = font("Montserrat[wght].ttf", 26, 500)
    for i, nx, ny in nums:
        d.text((max(12, nx), max(10, ny)), f"{i}.", font=f, fill=(46, 42, 38))
    return im


def hero():
    im = Image.open(HERO_SRC).convert("RGB")
    Wh, Hh = 1200, 1500
    k = max(Wh / im.width, Hh / im.height)
    im = im.resize((round(im.width * k), round(im.height * k)), Image.LANCZOS)
    x0 = (im.width - Wh) // 2
    im = im.crop((x0, 0, x0 + Wh, Hh))
    yy = np.linspace(0, 1, Hh)[:, None, None]
    veil = np.clip(1 - yy / 0.26, 0, 1) ** 1.6 * 0.5 + np.clip((yy - 0.8) / 0.2, 0, 1) ** 1.5 * 0.25
    im = Image.fromarray((np.asarray(im).astype(np.float32) * (1 - veil)).astype(np.uint8))
    d = ImageDraw.Draw(im)
    f = font("PinyonScript-Regular.ttf", 136); t = "Sally’s Holiday Edit"
    im = im.filter(ImageFilter.GaussianBlur(0))
    sh = Image.new("L", im.size, 0); ImageDraw.Draw(sh).text(((Wh - d.textlength(t, font=f)) / 2 + 3, 62), t, font=f, fill=150)
    im = Image.composite(Image.new("RGB", im.size, (20, 14, 10)), im, sh.filter(ImageFilter.GaussianBlur(8)))
    d = ImageDraw.Draw(im)
    d.text(((Wh - d.textlength(t, font=f)) / 2, 58), t, font=f, fill=(248, 242, 230))
    # the button on the photo (the whole image links to the edit)
    f = font("Montserrat[wght].ttf", 24, 500); label = "SHOP NOW"; tr = 7
    tw = sum(d.textlength(c, font=f) for c in label) + tr * (len(label) - 1)
    bw, bh = tw + 150, 86; bx, by = (Wh - bw) / 2, Hh - 190
    d.rectangle((bx, by, bx + bw, by + bh), fill=(34, 62, 46))
    d.rectangle((bx + 6, by + 6, bx + bw - 6, by + bh - 6), outline=(201, 169, 106), width=2)
    x = bx + 75
    for c in label:
        d.text((x, by + 28), c, font=f, fill=(247, 242, 230)); x += d.textlength(c, font=f) + tr
    im.save(OUT / "hl-hero.jpg", quality=86, optimize=True, progressive=True)


def sign():
    w, h = 900, 300
    im = Image.new("RGB", (w, h), CREAM); d = ImageDraw.Draw(im)
    f = font("LaBelleAurore.ttf", 82)
    d.text((40, 20), "With love,", font=f, fill=(30, 26, 22))
    d.text((170, 140), "Sally", font=f, fill=(30, 26, 22))
    diff = ImageChops.difference(im, Image.new("RGB", im.size, CREAM)).convert("L").point(lambda v: 255 if v > 20 else 0)
    x0, y0, x1, y1 = diff.getbbox()
    im.crop((x0 - 12, y0 - 12, x1 + 12, y1 + 12)).save(OUT / "hl-sign.png", optimize=True)


if __name__ == "__main__":
    flatlay().save(OUT / "hl-flatlay.jpg", quality=84, optimize=True, progressive=True)
    hero(); sign()
    print("hl-hero.jpg, hl-flatlay.jpg, hl-sign.png ->", OUT)
