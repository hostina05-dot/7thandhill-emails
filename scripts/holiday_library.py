"""Images for HL, Sally's Holiday Edit (Thu Dec 10), after the reference Sally liked:
the hero photo with its script title and button, one tall flat-lay of every piece with a small number
beside each, and the handwritten sign-off.

    python3 scripts/holiday_library.py           (--flat: the flat-lay only)

The flat-lay is laid out in layout() from Sally's photos (assets/photos/hl-pieces/NN.jpg, prepared true to
colour by hl_pieces.py), then cut into slices so every piece links to its own page: assets/images/hl-fl-*.jpg
and scripts/hl_flatlay.json (the slice tree and the key, read by compose.py). The whole picture, for review:
assets/photos/hl-flatlay-full.jpg.
"""
import math, sys
from pathlib import Path
import numpy as np
import hl_pieces
from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont, ImageOps

ROOT = Path(__file__).resolve().parent.parent
PH = ROOT / "assets" / "photos"
F = ROOT / "assets" / "fonts"
OUT = ROOT / "assets" / "images"
HERO_SRC = PH / "holiday-edit-hero.jpg"   # the model with the coupe by the tree (the user, Dec 9)

CREAM = (248, 246, 241)   # the letter, key and sign-off share the flat-lay's paper
W, H = 1200, 6150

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


def ribbon(canvas, pts, width=46, col=(34, 62, 46), base=4):
    """A length of green satin ribbon: a smooth band whose width and sheen turn as it twists."""
    lay = Image.new("RGBA", canvas.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    pts = np.array(pts, np.float32)
    tang = np.gradient(pts, axis=0); tang /= np.linalg.norm(tang, axis=1, keepdims=True)
    norm = np.stack([-tang[:, 1], tang[:, 0]], 1)
    tw = np.abs(np.cos(np.arange(len(pts)) / 9.0))
    half = (base + width * tw / 2)[:, None]
    left, right = pts + norm * half, pts - norm * half
    for i in range(len(pts) - 1):
        s_ = 0.7 + 0.7 * tw[i] ** 2
        c = tuple(min(255, int(v * s_)) for v in col) + (255,)
        d.polygon([tuple(left[i]), tuple(left[i + 1]), tuple(right[i + 1]), tuple(right[i])], fill=c)
    canvas = shadow(canvas, lay.split()[-1], (0, 0), off=(8, 12), blur=10, op=0.3)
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


def note_rgba(rot=-4):
    """Sally's note on cream card with a burgundy border (the velvet's colour), as RGBA."""
    w, h = 320, 420
    c = Image.new("RGB", (w, h), (251, 248, 241)); d = ImageDraw.Draw(c)
    d.rectangle((0, 0, w - 1, h - 1), outline=(112, 20, 32), width=14)
    d.rectangle((22, 22, w - 23, h - 23), outline=(176, 140, 82), width=2)
    hw = font("LaBelleAurore.ttf", 26)
    for i, t in enumerate(["My dearest,", "a little gold for", "the story you're", "still writing.", "", "Merry Christmas", "and all my love,"]):
        d.text((40, 44 + i * 44), t, font=hw, fill=(60, 52, 46))
    f = font("Montserrat[wght].ttf", 15, 500)
    t = "7TH & HILL"
    d.text((w - 44 - d.textlength(t, font=f), h - 58), t, font=f, fill=(112, 20, 32))
    return c.convert("RGBA").rotate(rot, resample=Image.BICUBIC, expand=True)


BG = (248, 246, 241)     # the flat-lay's paper: lighter than the old cream, so the gold keeps its own colour
SHOP = "https://www.7thandhilljewelry.ca"
TM = SHOP + "/collections/talismans-medallions"


def P_(h):
    return h if h.startswith("http") else f"{SHOP}/products/{h}"


# The key under the flat-lay: one entry per photo Sally sent (photo no. -> name, the page the name opens).
NAMES = {
    1: ("Art Deco Enamel &amp; Onyx Rings", SHOP + "/collections/rings"),
    2: ("Compass Pendants &amp; Celestial Timepiece", "14k-gold-diamond-oval-compass-pendant"),
    3: ("Quilted Handbag Locket &amp; Heart and Key Charm", "14k-gold-quilted-high-end-fashion-handbag-locket"),
    4: ("Always With You Medallion", "14k-gold-always-with-you-medallion"),
    5: ("Diamonds by the Yard Necklace", "14k-gold-diamonds-by-the-yard-station-necklace"),
    6: ("Life Is Beautiful &amp; Praying Hands Medallions", "14k-gold-la-vie-est-belle-medallion-charm"),
    7: ("Bird, Octagon &amp; Clover Medallions", "14k-gold-art-deco-bird-greek-key-medallion"),
    8: ("Sun Halo, Midnight Sky &amp; Moon Charms", "14k-gold-and-diamond-beaded-sun-halo-charm"),
    9: ("Loved, Feral &amp; Queen Pendants", "loved-charm"),
    10: ("Sunburst, Footprint &amp; Sunrise Hearts", "the-radiant-sunburst-heart-pendant"),
    11: ("Celestial Compass &amp; Star of David Necklaces", "the-celestial-compass-medallion-necklace"),
    12: ("Initial &amp; Scattered Diamond Lockets", "14k-solid-gold-personalized-initial-locket-with-detailed-edging"),
    13: ("Compass &amp; Offset Star Charms", "diamond-and-lapis-compass-charm"),
    14: ("Scattered Diamond Dog Tag", "14k-gold-scattered-diamond-dog-tag"),
    15: ("Double-Strand Tennis Necklace", "14k-gold-and-lab-diamond-reimagined-double-strand-tennis-necklace"),
    16: ("Hand Push Connector &amp; Sunburst Initial", "14k-gold-and-diamond-hand-push-connector-amp-talisman"),
    17: ("Art Deco Number Tag Lariat", "14k-gold-art-deco-personalized-number-tag"),
    18: ("Scattered Diamond Oval Necklace", "the-14k-gold-scattered-diamond-oval-necklace"),
    19: ("Lovers Tarot &amp; Enamel Initial", "14k-gold-and-diamond-lovers-tarot-pendant"),
    20: ("Sunburst Fan &amp; Striped Initial", "14k-gold-diamond-art-deco-sunburst-fan-pendant"),
    21: ("Art Deco Pink Sapphire Necklace", "14k-gold-art-deco-pink-sapphire-and-diamond-necklace"),
}

# Each placement: photo no. n, top-left at=(x, y) (or row placement), h or w, rot, box (part of the photo),
# num=(dx, dy) from the piece's top-left (None: no number here), links=[(product, region in photo px)].
# Smaller link areas win where they overlap, so a charm inside a chain opens the charm.
RINGS = [("14k-yellow-gold-textured-oval-onyx-signet-ring", (200, 960, 480, 1170)),
         ("the-marquise-art-deco-enamel-statement-ring", (480, 850, 690, 1170)),
         ("14k-gold-art-deco-black-and-white-diamond-ring", (690, 740, 960, 1170)),
         ("solid-14k-gold-onyx-triple-oval-statement-ring", (960, 940, 1250, 1170)),
         ("the-marquise-art-deco-enamel-statement-ring-copy", (1250, 900, 1300, 1170))]
HANG = 18   # how far a hanging chain's cut end tucks under its ribbon


def layout():
    L = []
    # A: the rings, the book box, two charm groups
    L += [dict(n=1, at=(26, 70), w=860, links=RINGS),
          dict(n=2, at=(40, 480), h=470, links=[("the-eternal-celestial-timepiece-pendant", (661, 885, 1133, 1608)),
                                                ("14k-gold-diamond-oval-compass-pendant", (951, 385, 1386, 1074)), (TM, (208, 493, 819, 1273))]),
          dict(n=3, at=(560, 560), w=360, links=[("14k-gold-diamond-heart-and-key-charm", (800, 620, 1212, 1391)),
                                                 ("14k-gold-quilted-high-end-fashion-handbag-locket", (217, 620, 800, 1391))])]
    y = 1040
    L += [dict(row=y, items=[
        dict(n=4, box=(380, 520, 1215, 1840), h=540, links=[("14k-gold-always-with-you-medallion", None)]),
        dict(n=11, box=(180, 520, 700, 1150), h=350, links=[("the-celestial-compass-medallion-necklace", None)]),
        dict(n=11, box=(740, 520, 1310, 1295), h=400, num=None, links=[("the-radiant-star-of-david-necklace", None)]),
        dict(n=13, box=(470, 480, 1225, 1395), h=420, links=[("bowie-star-charm", (790, 800, 1225, 1395)),
                                                            ("diamond-and-lapis-compass-charm", None)])])]
    # B: the long diamond chain coming in from the left edge, two medallions inside it
    y = 1700
    L += [dict(n=5, at=(0, y), w=1150, rot=90, num=(30, -40), links=[("14k-gold-diamonds-by-the-yard-station-necklace", None)]),
          dict(n=6, at=(230, y + 85), h=470, links=[("14k-gold-praying-hands-serenity-medallion", (812, 742, 1439, 1592)),
                                                    ("14k-gold-la-vie-est-belle-medallion-charm", (164, 276, 812, 1160))])]
    # D: the two long chains, each holding charms inside its loop; the note and the moon charms beside them
    y = 2390
    L += [dict(n=19, at=(40, y), h=1400, num=(-30, 40), links=[("14k-gold-enamel-and-baguette-diamond-initial-pendant", (880, 1300, 979, 1460)),
                                                             ("14k-gold-and-diamond-lovers-tarot-pendant", None)]),
          dict(solo=True, n=7, box=(242, 505, 775, 1156), h=290, at=(122, y + 135), num=(-30, -30), links=[("14k-gold-art-deco-bird-greek-key-medallion", None)]),
          dict(solo=True, n=7, box=(871, 402, 1251, 908), h=220, at=(156, y + 430), num=None, links=[("14k-solid-gold-custom-octagon-hardware-medallion", None)]),
          dict(solo=True, n=7, box=(685, 937, 1186, 1574), h=158, at=(173, y + 670), num=None, links=[("the-radiant-clover-medallion-charm", None)]),
          dict(n=17, at=(470, y - 20), h=1570, num=(-36, 40), links=[("14k-gold-art-deco-personalized-number-tag", None)]),
          dict(solo=True, n=10, box=(386, 549, 727, 950), h=188, at=(545, y + 160), num=(-34, -28), links=[("the-radiant-sunburst-heart-pendant", None)]),
          dict(solo=True, n=10, box=(846, 740, 1180, 1154), h=164, at=(550, y + 365), num=None, links=[("solid-14k-gold-and-birthstone-baby-hand-and-footprint-heart-charm", None)]),
          dict(solo=True, n=10, box=(443, 1152, 832, 1560), h=116, at=(551, y + 548), num=None, links=[("14k-gold-and-diamond-enamel-art-deco-sunrise-heart-charm", None)]),
          dict(n=8, at=(800, y + 30), h=400, links=[("midnight-sky-moon-and-star-pendant", (547, 295, 881, 774)),
                                                   ("14k-gold-and-diamond-celestial-fluted-charm", (699, 686, 1071, 1185)),
                                                   ("14k-gold-and-diamond-beaded-sun-halo-charm", (212, 621, 658, 1182))])]
    L += [dict(row=3990, items=[
        dict(n=9, box=(200, 300, 1140, 1370), h=470, links=[("loved-charm", (202, 767, 496, 1207)), ("queen-charm", (697, 835, 1139, 1056)),
                                                           ("14k-solid-gold-feral-statement-pendant", None)]),
        dict(n=14, box=(500, 380, 980, 1810), h=620, links=[("14k-gold-scattered-diamond-dog-tag", None)]),
        dict(n=16, box=(540, 300, 920, 1730), h=620, links=[("diamond-initial-talisman-charm", (486, 1240, 956, 1738)),
                                                           ("14k-gold-and-diamond-hand-push-connector-amp-talisman", None)])])]
    L += [dict(row=4680, items=[
        dict(n=18, box=(420, 300, 1150, 1410), h=520, links=[("the-14k-gold-scattered-diamond-oval-necklace", None)]),
        dict(n=20, box=(400, 250, 1270, 1660), h=620, links=[("14k-gold-custom-enamel-and-diamond-celestial-evil-eye-pendant-copy", (400, 1050, 650, 1660)),
                                                            ("14k-gold-diamond-art-deco-sunburst-fan-pendant", None)]),
        dict(n=21, box=(380, 350, 1070, 1230), h=470, links=[("14k-gold-art-deco-pink-sapphire-and-diamond-necklace", None)])])]
    # F: the tennis necklace coming in from the right edge, the two lockets inside it
    y = 5360
    L += [dict(n=15, at=(1200 - 900, y), w=900, rot=-90, num=(-46, 330), links=[("14k-gold-and-lab-diamond-reimagined-double-strand-tennis-necklace", None)]),
          dict(n=12, at=(560, y + 170), h=380, links=[("14k-solid-gold-scattered-diamond-locket", (735, 632, 1028, 1450)),
                                                     ("14k-solid-gold-personalized-initial-locket-with-detailed-edging", (367, 632, 735, 1450))])]
    return L


def place(im, it, hot, nums):
    n = it["n"]
    pim, mk, k = hl_pieces.render(n, height=it.get("h"), width=it.get("w"), rot=it.get("rot", 0), box=it.get("box"), solo=it.get("solo", False))
    x, y = it["at"]
    reg = im.crop((x, y, x + pim.width, y + pim.height))
    im.paste(ImageChops.multiply(reg, pim), (x, y))
    m = np.asarray(mk) > 100
    ys, xs = np.nonzero(m)
    bx0, by0, bx1, by1 = (int(v) for v in (x + xs.min(), y + ys.min(), x + xs.max(), y + ys.max()))
    ox, oy = (it.get("box") or hl_pieces.ink_box(n))[:2]
    for h, r in it["links"]:
        if r is None or it.get("rot"):
            hot.append((bx0, by0, bx1, by1, P_(h)))
        else:
            rx0, ry0, rx1, ry1 = (round(v) for v in (x + (r[0] - ox) * k, y + (r[1] - oy) * k, x + (r[2] - ox) * k, y + (r[3] - oy) * k))
            if min(rx1, bx1) > max(rx0, bx0) and min(ry1, by1) > max(ry0, by0):
                hot.append((max(rx0, bx0), max(ry0, by0), min(rx1, bx1), min(ry1, by1), P_(h)))
    if "num" not in it or it["num"] is not None:
        dx, dy = it.get("num") or (-38, -4)
        nums.append((n, bx0 + dx, by0 + dy))
    return im, (bx0, by0, bx1, by1)


def hang_row(im, row, hot, nums, ribbons, x0=70, x1=1185):
    """Necklaces hung from one length of ribbon, spread evenly across the row."""
    items = row["items"]
    ws = [hl_pieces.render(it["n"], height=it.get("h"), width=it.get("w"), box=it.get("box"))[0].width for it in items]
    gap = (x1 - x0 - sum(ws)) / max(1, len(items) - 1)
    x = x0
    for it, w in zip(items, ws):
        it = dict(it, at=(round(x), row["row"] - HANG))
        it.setdefault("num", (-40, HANG + 40))
        im, _ = place(im, it, hot, nums)
        x += w + gap
    ribbons.append(row["row"])
    return im


def flatlay():
    """The flat-lay, its links [(x0, y0, x1, y1, url)] and the key [(name, url)] in the order numbered."""
    np.random.seed(3)
    paper = np.array(BG, np.float32)[None, None, :] + np.random.normal(0, 1.2, (H, W, 1))
    im = Image.fromarray(np.clip(paper, 0, 255).astype(np.uint8))
    hot, nums, ribbons = [], [], []
    im = card(im, PH / "bookbox-library.jpg", (420, 540), 300, 3, (905, 40))
    im = letter_card(im, (840, 2900), -4)
    im = card(im, PH / "corner-7th-hill-1920s.jpg", (420, 330), 330, 5, (820, 3420))
    for it in layout():
        if "row" in it:
            im = hang_row(im, it, hot, nums, ribbons)
        else:
            im, _ = place(im, it, hot, nums)
    for ry in ribbons:
        im = ribbon(im, [(-20 + t * 10, ry + 10 * math.sin(t / 7)) for t in range(0, 126)], width=30, base=12)
    order = []
    for n, *_ in nums:
        if n not in order: order.append(n)
    d = ImageDraw.Draw(im)
    f = font("Montserrat[wght].ttf", 26, 500)
    for n, nx, ny in nums:
        d.text((max(10, nx), max(8, ny)), f"{order.index(n) + 1}.", font=f, fill=(46, 42, 38))
    key = [(NAMES[n][0], P_(NAMES[n][1])) for n in order]
    return im, hot, key


def cut_tree(hot, default, w, h, grid=20):
    """Cut the flat-lay into nested columns and rows so each piece is its own link (image maps don't work in
    Gmail). Cuts run through bare paper where they can; where a charm sits inside a chain, the chain is the
    paper round the charm. Returns a tree: leaf {box, url} or {split: "v"|"h", box, kids}."""
    g = lambda v: int(round(v / grid) * grid)
    rects = [(g(x0), g(y0), g(x1), g(y1), u, (x1 - x0) * (y1 - y0)) for x0, y0, x1, y1, u in hot if x1 - x0 > 20 and y1 - y0 > 20]

    def gaps(spans, lo, hi):
        spans = sorted(spans); cuts, end = [], None
        for a, b in spans:
            if end is not None and a >= end:
                cuts.append(g((a + end) / 2))
            end = b if end is None else max(end, b)
        return sorted({c for c in cuts if lo < c < hi})

    def node(box, rs, dflt):
        x0, y0, x1, y1 = box
        rs = [(max(r[0], x0), max(r[1], y0), min(r[2], x1), min(r[3], y1), r[4], r[5]) for r in rs]
        rs = [r for r in rs if r[2] - r[0] >= grid and r[3] - r[1] >= grid]
        urls = {r[4] for r in rs}
        if not rs:
            return dict(box=box, url=dflt)
        if len(urls) == 1 and dflt in (None, *urls):
            return dict(box=box, url=rs[0][4])
        for split, lo, hi, a, b in (("v", x0, x1, 0, 2), ("h", y0, y1, 1, 3)):
            cs = gaps([(r[a], r[b]) for r in rs], lo, hi)
            if cs:
                edges = [lo] + cs + [hi]
                kids = [node((e0, y0, e1, y1) if split == "v" else (x0, e0, x1, e1),
                             [r for r in rs if r[a] < e1 and r[b] > e0], dflt) for e0, e1 in zip(edges, edges[1:])]
                return dict(split=split, box=box, kids=kids)
        if dflt is not None:   # inside a chain: cut round the charm, the chain keeps what is left
            for split, lo, hi, a, b in (("v", x0, x1, 0, 2), ("h", y0, y1, 1, 3)):
                cs = sorted({v for r in rs for v in (r[a], r[b]) if lo < v < hi})
                if cs:
                    edges = [lo] + cs + [hi]
                    kids = [node((e0, y0, e1, y1) if split == "v" else (x0, e0, x1, e1),
                                 [r for r in rs if r[a] < e1 and r[b] > e0], dflt) for e0, e1 in zip(edges, edges[1:])]
                    return dict(split=split, box=box, kids=kids)
        big = max(rs, key=lambda r: r[5])   # the biggest piece is the paper round the others
        rest = [r for r in rs if r is not big]
        return node(box, rest, big[4]) if rest else dict(box=box, url=big[4])

    def tidy(n):
        if "kids" not in n:
            return n
        kids = [tidy(k) for k in n["kids"]]
        out = []
        for k in kids:
            if out and "url" in k and "url" in out[-1] and k["url"] == out[-1]["url"]:
                a, b = out[-1]["box"], k["box"]
                out[-1] = dict(box=(min(a[0], b[0]), min(a[1], b[1]), max(a[2], b[2]), max(a[3], b[3])), url=k["url"])
            else:
                out.append(k)
        # a sliver (under 60 canvas px across the cut) joins the leaf beside it, so there are fewer images
        ax = 0 if n["split"] == "v" else 1
        size = lambda k: k["box"][ax + 2] - k["box"][ax]
        changed = True
        while changed and len(out) > 1:
            changed = False
            for i, k in enumerate(out):
                if "url" in k and size(k) < 60:
                    nb = [j for j in (i - 1, i + 1) if 0 <= j < len(out) and "url" in out[j]]
                    if nb:
                        j = max(nb, key=lambda j: (out[j]["url"] == k["url"], size(out[j])))
                        a, b = out[j]["box"], k["box"]
                        out[j] = dict(box=(min(a[0], b[0]), min(a[1], b[1]), max(a[2], b[2]), max(a[3], b[3])), url=out[j]["url"])
                        del out[i]; changed = True
                        break
            # neighbours that now share a link become one
            i = 1
            while i < len(out):
                if "url" in out[i] and "url" in out[i - 1] and out[i]["url"] == out[i - 1]["url"]:
                    a, b = out[i - 1]["box"], out[i]["box"]
                    out[i - 1] = dict(box=(min(a[0], b[0]), min(a[1], b[1]), max(a[2], b[2]), max(a[3], b[3])), url=out[i]["url"])
                    del out[i]
                else:
                    i += 1
        return out[0] if len(out) == 1 else dict(n, kids=out)

    return tidy(node((0, 0, w, h), rects, None))


def save_tree(im, tree, default):
    """Write each leaf of the cut tree as its own JPEG; sizes in the tree become email px (canvas / 2)."""
    for f in OUT.glob("hl-fl-*.jpg"):
        f.unlink()
    count = [0]

    def walk(n):
        x0, y0, x1, y1 = n["box"]
        out = dict(w=(x1 - x0) // 2, h=(y1 - y0) // 2)
        if "kids" in n:
            return dict(out, split=n["split"], kids=[walk(k) for k in n["kids"]])
        name = f"hl-fl-{count[0]:03d}.jpg"; count[0] += 1
        im.crop(n["box"]).save(OUT / name, quality=90, subsampling=0, optimize=True)
        return dict(out, src=name, url=n["url"] or default)

    t = walk(tree)
    return t, count[0]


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
    import json
    fl, hot, key = flatlay()
    fl.save(PH / "hl-flatlay-full.jpg", quality=92, subsampling=0)        # the whole picture, for review
    for f in OUT.glob("hl-flatlay*"):
        f.unlink()
    tree, k = save_tree(fl, cut_tree(hot, None, fl.width, fl.height), SHOP + "/collections/all")
    (ROOT / "scripts" / "hl_flatlay.json").write_text(json.dumps(dict(tree=tree, key=key), indent=1))
    print(k, "slices")
    if "--flat" not in sys.argv:
        hero(); sign()
    print("hl-hero.jpg, hl-fl-*.jpg, hl-sign.png ->", OUT)
