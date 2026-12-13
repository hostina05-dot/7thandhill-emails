"""XG hero: a cream gift tag on burgundy velvet, with Sally's wax seal and gold stars.

The letter that gives the first Vault members a little extra for the holidays (WELCOME7H20).
Writes assets/images/xg-hero.jpg, 1200 wide (shown at 600).
"""
import math
import random
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parent.parent
F = ROOT / "assets" / "fonts"
PROPS = ROOT / "assets" / "photos" / "hl-props"
OUT = ROOT / "assets" / "images"

W, H = 1200, 1100
TAG = (251, 247, 239)
BURGUNDY = (112, 20, 32)
GOLD = (201, 169, 106)
INK = (60, 52, 46)


def font(n, s, w=None):
    f = ImageFont.truetype(str(F / n), s)
    if w:
        try:
            f.set_variation_by_axes([w])
        except Exception:
            pass
    return f


def velvet():
    v = Image.open(PROPS / "velvet.jpg").convert("RGB")
    k = W / v.width
    v = v.resize((W, round(v.height * k)), Image.LANCZOS)
    v = v.crop((0, 120, W, 120 + H))
    a = np.asarray(v).astype(np.float32)
    yy, xx = np.mgrid[0:H, 0:W]
    r = np.hypot((xx - W / 2) / (W * .62), (yy - H * .52) / (H * .62))
    a *= (1 - np.clip(r - .45, 0, 1) * .55)[..., None]
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))


def star(d, x, y, r, fill):
    """A four-point sparkle."""
    pts = []
    for i in range(8):
        ang = math.pi / 4 * i - math.pi / 2
        rr = r if i % 2 == 0 else r * .28
        pts.append((x + rr * math.cos(ang), y + rr * math.sin(ang)))
    d.polygon(pts, fill=fill)


def tag_rgba():
    """The gift tag, upright: chamfered top, eyelet, double frame, words and the seal."""
    w, h, ch = 600, 760, 110
    m = Image.new("L", (w, h), 0)
    shape = [(ch, 0), (w - ch, 0), (w, ch), (w, h), (0, h), (0, ch)]
    ImageDraw.Draw(m).polygon(shape, fill=255)
    c = Image.new("RGB", (w, h), TAG)
    d = ImageDraw.Draw(c)
    # a faint paper grain
    g = (np.random.default_rng(7).normal(0, 3.2, (h, w, 1))).astype(np.float32)
    c = Image.fromarray(np.clip(np.asarray(c).astype(np.float32) + g, 0, 255).astype(np.uint8))
    d = ImageDraw.Draw(c)
    i1 = 26
    inner = [(ch + i1 * .4, i1), (w - ch - i1 * .4, i1), (w - i1, ch + i1 * .4), (w - i1, h - i1), (i1, h - i1), (i1, ch + i1 * .4)]
    d.line(inner + [inner[0]], fill=GOLD, width=3, joint="curve")
    # eyelet
    cx, cy = w // 2, 74
    d.ellipse((cx - 30, cy - 30, cx + 30, cy + 30), fill=GOLD)
    d.ellipse((cx - 19, cy - 19, cx + 19, cy + 19), fill=(40, 6, 10))
    # words
    def centre(t, f, y, fill):
        d.text(((w - d.textlength(t, font=f)) / 2, y), t, font=f, fill=fill)
    centre("FOR YOU, WITH LOVE", font("Montserrat[wght].ttf", 21, 500), 150, GOLD)
    sc = font("PinyonScript-Regular.ttf", 112)
    centre("A little", sc, 196, BURGUNDY)
    centre("extra", sc, 316, BURGUNDY)
    centre("tucked under the tree", font("Cormorant-Italic[wght].ttf", 40, 500), 462, INK)
    d.line((w / 2 - 34, 530, w / 2 + 34, 530), fill=GOLD, width=2)
    # the seal
    seal = Image.open(PROPS / "seal.png").convert("RGB")
    sm = Image.open(ROOT / "assets" / "photos" / "hl-props-cut" / "seal.png").convert("L")
    bb = sm.getbbox()
    seal, sm = seal.crop(bb), sm.crop(bb)
    sw = 170
    sh = round(seal.height * sw / seal.width)
    seal, sm = seal.resize((sw, sh), Image.LANCZOS), sm.resize((sw, sh), Image.LANCZOS)
    c.paste(seal, ((w - sw) // 2, 556), sm)
    out = c.convert("RGBA")
    out.putalpha(m)
    return out


def main():
    im = velvet().convert("RGBA")
    # twine from the eyelet up and out of the picture
    rot = -5
    tag = tag_rgba().rotate(rot, resample=Image.BICUBIC, expand=True)
    tx, ty = (W - tag.width) // 2 + 6, 214
    # where the eyelet lands after the rotation
    ang = math.radians(-rot)
    ex0, ey0 = 600 / 2 - 300, 74 - 380
    ex = tx + tag.width / 2 + ex0 * math.cos(ang) - ey0 * math.sin(ang)
    ey = ty + tag.height / 2 + ex0 * math.sin(ang) + ey0 * math.cos(ang)
    # shadow, then the tag
    sh = Image.new("L", im.size, 0)
    sh.paste(tag.getchannel("A"), (tx + 14, ty + 22))
    sh = sh.filter(ImageFilter.GaussianBlur(18)).point(lambda v: v * .6)
    im = Image.composite(Image.new("RGBA", im.size, (18, 2, 4, 255)), im, sh)
    im.alpha_composite(tag, (tx, ty))
    tw = ImageDraw.Draw(im)
    for dx, top in ((-9, W / 2 - 70), (9, W / 2 + 40)):
        pts = []
        for i in range(41):
            t = i / 40
            x = (1 - t) ** 2 * (ex + dx) + 2 * (1 - t) * t * (ex + dx * 3) + t ** 2 * top
            y = (1 - t) ** 2 * ey + 2 * (1 - t) * t * (ey - 110) + t ** 2 * -10
            pts.append((x, y))
        tw.line(pts, fill=(178, 146, 88, 255), width=5, joint="curve")
    # gold sparkles on the velvet, never on the tag
    d = ImageDraw.Draw(im)
    busy = Image.new("L", im.size, 0)
    busy.paste(tag.getchannel("A"), (tx, ty))
    busy = np.asarray(busy.filter(ImageFilter.MaxFilter(61)))
    rnd = random.Random(12)
    n = 0
    while n < 46:
        x, y = rnd.uniform(30, W - 30), rnd.uniform(30, H - 30)
        if busy[int(y), int(x)]:
            continue
        r = rnd.choice([5, 7, 9, 12, 16, 22])
        col = (214, 184, 120, 255) if r > 8 else (226, 204, 150, 255)
        if r <= 7 and rnd.random() < .5:
            d.ellipse((x - r * .45, y - r * .45, x + r * .45, y + r * .45), fill=col)
        else:
            star(d, x, y, r, col)
        n += 1
    im.convert("RGB").save(OUT / "xg-hero.jpg", quality=84, optimize=True, progressive=True)
    print("xg-hero.jpg", im.size, (OUT / "xg-hero.jpg").stat().st_size)


if __name__ == "__main__":
    main()
