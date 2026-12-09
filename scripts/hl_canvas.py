"""The HL flat-lay as one photographed table, not a stack of stickers.

Every piece is cut from its photo along its own outline (the photo's paper is never pasted, so no photo leaves
a rectangle), keeps its own soft contact shadow for a few px, and gets the same low light from the top-left as
every other piece. Pieces never touch or cross each other (checked: a layout that breaks this is reported and
refused), nothing is cut by the edge, and each photo keeps one scale, so pieces shot together keep their sizes.
A necklace whose chain runs out of its photo has that cut end tucked under something on the table: a velvet
ribbon, the 7th & Hill box, the note.
"""
import math
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
from scipy import ndimage
import hl_pieces as P

GAP = 16        # the least bare paper between two things on the table, canvas px (2x)
MARGIN = 50     # nothing comes nearer the edge than this


class Table:
    def __init__(self, W, H, bg):
        self.W, self.H = W, H
        rng = np.random.default_rng(3)
        self.a = np.ones((H, W, 3), np.float32) * (np.array(bg, np.float32) / 255) + rng.normal(0, 1.1 / 255, (H, W, 1)).astype(np.float32)
        self.who = np.zeros((H, W), np.int16)  # what is laid where: 0 paper, else the id of the thing
        self.names = {}
        self.covered = set()
        self.cuts = {}                          # id -> mask of a hanging chain's cut end (canvas coords), to be covered
        self.hot, self.nums, self.problems = [], [], []
        self.hot_id = []                        # the laid thing each link belongs to

    # --- laying things down -------------------------------------------------------------------------------
    @property
    def occ(self):
        return self.who > 0

    def _new(self, name):
        i = len(self.names) + 1
        self.names[i] = name
        return i

    def _hit(self, m, y0, y1, x0, x1, name, allow=()):
        near = ndimage.binary_dilation(m, iterations=GAP)
        w = self.who[y0:y1, x0:x1][near]
        w = w[(w > 0) & ~np.isin(w, list(allow))]
        if w.size:
            ids, cnt = np.unique(w, return_counts=True)
            self.problems.append(f"{name}: touches " + ", ".join(f"{self.names[i]} ({c})" for i, c in zip(ids, cnt)))

    def lay(self, rgb, mask, at, name, check=True, fade=12, shadow=0.16, edge_ok=False, allow=()):
        """Lay a cut-out (rgb float 0..1 on white, mask bool) with its top-left at `at`, by multiply."""
        x, y = at
        h, w = mask.shape
        if not edge_ok:
            ys, xs = np.nonzero(mask)
            if xs.min() + x < MARGIN or xs.max() + x > self.W - MARGIN or ys.max() + y > self.H - MARGIN or (ys.min() + y < MARGIN):
                self.problems.append(f"{name}: too near the edge")
        x0, y0, x1, y1 = max(0, x), max(0, y), min(self.W, x + w), min(self.H, y + h)
        sl = (slice(y0 - y, y1 - y), slice(x0 - x, x1 - x))
        m = mask[sl]
        if check:
            self._hit(m, y0, y1, x0, x1, name, allow)
        reg = self.a[y0:y1, x0:x1]
        if shadow:
            dens = np.clip((1 - rgb[sl].mean(2)) / 0.22, 0, 1)      # a faded chain casts as faint a shadow as it is
            s = ndimage.gaussian_filter(m * ndimage.maximum_filter(dens, 5), 5)
            s = ndimage.shift(s, (7, 4), order=1)
            reg *= (1 - shadow * s * (~m))[..., None]
        d = ndimage.distance_transform_edt(~m)
        wgt = np.clip(1 - d / fade, 0, 1) ** 1.6
        reg *= 1 - wgt[..., None] * (1 - rgb[sl])
        i = self._new(name)
        self.who[y0:y1, x0:x1][m] = i
        return i

    def paste(self, rgba, at, name, check=True, sh=(10, 16, 14, 0.30), occupy=True, covers=()):
        """Lay an opaque thing (a card, the box, a ribbon) as RGBA, with its own drop shadow."""
        x, y = at
        arr = np.asarray(rgba).astype(np.float32) / 255
        h, w = arr.shape[:2]
        x0, y0, x1, y1 = max(0, x), max(0, y), min(self.W, x + w), min(self.H, y + h)
        sl = (slice(y0 - y, y1 - y), slice(x0 - x, x1 - x))
        al = arr[..., 3]
        covers = [self.ids(c) for c in covers]
        covers = [i for c in covers for i in c]
        if check:
            self._hit(al[sl] > 0.5, y0, y1, x0, x1, name, allow=covers)
        self.covered |= set(covers)
        for c in covers:   # a covered chain's cut end must be well inside the cover
            cy, cx = np.nonzero(self.cuts[c])
            ok = (cx >= x0) & (cx < x1) & (cy >= y0) & (cy < y1)
            inside = np.zeros(cy.shape, bool)
            inside[ok] = ndimage.binary_erosion(al > 0.5, iterations=14)[cy[ok] - y, cx[ok] - x]
            if not inside.all():
                self.problems.append(f"{name}: leaves {(~inside).sum()} px of {self.names[c]}'s cut chain showing")
        if sh:
            dx, dy, blur, op = sh
            pad = 3 * blur
            big = np.zeros((h + 2 * pad, w + 2 * pad), np.float32)
            big[pad:pad + h, pad:pad + w] = al
            big = ndimage.gaussian_filter(big, blur)
            sx0, sy0 = x - pad + dx, y - pad + dy
            X0, Y0, X1, Y1 = max(0, sx0), max(0, sy0), min(self.W, sx0 + big.shape[1]), min(self.H, sy0 + big.shape[0])
            s = big[Y0 - sy0:Y1 - sy0, X0 - sx0:X1 - sx0]
            self.a[Y0:Y1, X0:X1] *= (1 - op * s)[..., None]
        reg = self.a[y0:y1, x0:x1]
        A = al[sl][..., None]
        reg[:] = reg * (1 - A) + arr[sl][..., :3] * A
        i = self._new(name)
        if occupy:
            self.who[y0:y1, x0:x1][al[sl] > 0.5] = i
        return i

    def link_grid(self, cell=20, reach=10):
        """Which link each cell of the table belongs to: (grid of link numbers, 0 = bare paper; the urls).
        A piece's link covers its own pixels (and `reach` px of paper round them); a smaller link region inside
        a bigger one (a ring in a row of rings) wins its own pixels."""
        urls = sorted({h[4] for h in self.hot})
        U = np.zeros(self.who.shape, np.int16)
        order = sorted(range(len(self.hot)), key=lambda j: -(self.hot[j][2] - self.hot[j][0]) * (self.hot[j][3] - self.hot[j][1]))
        for j in order:
            x0, y0, x1, y1, u = self.hot[j]
            sub = self.who[y0:y1 + 1, x0:x1 + 1] == self.hot_id[j]
            U[y0:y1 + 1, x0:x1 + 1][sub] = urls.index(u) + 1
        idx = ndimage.distance_transform_edt(U == 0, return_distances=False, return_indices=True)
        d = ndimage.distance_transform_edt(U == 0)
        U = np.where(d <= reach, U[idx[0], idx[1]], 0)
        h, w = U.shape[0] // cell, U.shape[1] // cell
        blocks = U[:h * cell, :w * cell].reshape(h, cell, w, cell).transpose(0, 2, 1, 3).reshape(h, w, -1)
        G = np.zeros((h, w), np.int16)
        for yy in range(h):
            for xx in range(w):
                b = blocks[yy, xx]; b = b[b > 0]
                if b.size > cell * cell * 0.04:
                    G[yy, xx] = np.bincount(b).argmax()
        return G, urls

    def ids(self, name):
        return [i for i, n in self.names.items() if n == name]

    # --- pieces ------------------------------------------------------------------------------------------
    def piece(self, n, at, k, links, box=None, solo=False, rot=0, num=True, check=True, name=None, shop=None, crop_top=0, fade=None):
        """Photo n (or the part `box` of it) at scale k, turned rot, top-left at `at`. crop_top: start the photo
        that far down (a hanging chain's top goes under its cover anyway)."""
        if crop_top or box:
            bx = list(box or P.ink_box(n)); bx[1] = max(bx[1], crop_top); box = tuple(bx)
        im, mk, k = P.render(n, k=k, box=box, solo=solo, rot=rot, fade=fade)
        rgb = np.asarray(im).astype(np.float32) / 255
        m = np.asarray(mk) > 110
        m = ndimage.binary_opening(m, iterations=1)
        ef = 12
        if n in P.GREY_SHADOW:   # its grey paper must not come along: the piece alone
            rgb = np.where(ndimage.binary_dilation(m, iterations=2)[..., None], rgb, 1.0)
            ef = 3
        ox, oy, ox1, oy1 = box or P.ink_box(n)
        if fade:
            oy = max(oy, int(fade[0] - 0.25 * fade[1]))
        hanging = not fade and (oy == 0 or crop_top > 0)
        name = name or f"photo {n}"
        x, y = at
        ys, xs = np.nonzero(m)
        H_, W_ = m.shape
        if (xs.min() + x < MARGIN or xs.max() + x > self.W - MARGIN or ys.max() + y > self.H - MARGIN) and not (hanging and rot) \
                or not hanging and ys.min() + y < MARGIN:
            self.problems.append(f"{name}: too near the edge")
        i = self.lay(rgb, m, at, name, check=check, edge_ok=True, fade=ef)
        if hanging:   # where the chain runs out of its photo: this must end up under a cover
            c = np.zeros((oy1 - oy, ox1 - ox), np.uint8); c[:4] = 255
            c = Image.fromarray(c)
            if rot:
                c = c.rotate(rot, resample=Image.BILINEAR, expand=True, fillcolor=0)
            c = (np.asarray(c.resize((W_, H_), Image.BILINEAR)) > 20) & ndimage.binary_dilation(m, iterations=3)
            cm = np.zeros((self.H, self.W), bool)
            cy, cx = np.nonzero(c)
            okk = (cy + y >= 0) & (cy + y < self.H) & (cx + x >= 0) & (cx + x < self.W)
            cm[cy[okk] + y, cx[okk] + x] = True
            self.cuts[i] = cm
        bb = (x + xs.min(), y + ys.min(), x + xs.max(), y + ys.max())
        pd = P.pad(n)
        for h, r in links:
            if r is None or rot:
                self.hot.append((*bb, shop(h))); self.hot_id.append(i)
            else:
                rx0, ry0, rx1, ry1 = (round(v) for v in (x + (r[0] - ox) * k, y + (r[1] + pd - oy) * k, x + (r[2] - ox) * k, y + (r[3] + pd - oy) * k))
                rx0, ry0, rx1, ry1 = max(rx0, bb[0]), max(ry0, bb[1]), min(rx1, bb[2]), min(ry1, bb[3])
                if rx1 > rx0 and ry1 > ry0:
                    self.hot.append((rx0, ry0, rx1, ry1, shop(h))); self.hot_id.append(i)
        if num:
            self.nums.append((n, bb, m, at, num))
        self.last = i
        return bb

    # --- finding room ------------------------------------------------------------------------------------
    @staticmethod
    def shape(n, k, box=None, solo=False, rot=0, fade=None):
        im, mk, k = P.render(n, k=k, box=box, solo=solo, rot=rot, fade=fade)
        return ndimage.binary_opening(np.asarray(mk) > 110, iterations=1)

    def drop(self, m, x, y0, gap=None):
        """The highest y >= y0 at which mask m, its left at x, keeps `gap` clear of everything laid."""
        near = ndimage.binary_dilation(np.pad(m, gap or GAP * 2), iterations=gap or GAP * 2)
        g = gap or GAP * 2
        h, w = near.shape
        y = y0
        while y + h < self.H:
            X0, Y0 = x - g, y - g
            sub = np.zeros((h, w), bool)
            xs0, ys0 = max(0, X0), max(0, Y0)
            xs1, ys1 = min(self.W, X0 + w), min(self.H, Y0 + h)
            sub[ys0 - Y0:ys1 - Y0, xs0 - X0:xs1 - X0] = self.who[ys0:ys1, xs0:xs1] > 0
            if not (sub & near).any():
                return y
            y += 4
        raise RuntimeError("no room")

    def interior(self, i):
        """The bare paper enclosed by laid thing i (a necklace's loop), kept GAP clear of everything."""
        own = self.who == i
        ys, xs = np.nonzero(own)
        y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
        o = np.pad(own[y0:y1, x0:x1], 12)
        o = ndimage.binary_closing(o, iterations=7)[12:-12, 12:-12]
        top = np.nonzero(o[:40].any(0))[0]
        if top.size:
            o[0:3, top.min():top.max() + 1] = True
        inner = ndimage.binary_fill_holes(o) & ~o & (self.who[y0:y1, x0:x1] == 0)
        inner = ndimage.binary_erosion(inner, iterations=GAP + 2)
        return inner, (x0, y0)

    def fit_inside(self, i, m, fx=0.5, fy=0.5, step=6):
        """Top-left for mask m inside thing i's loop, as near as it fits to the point (fx, fy) of the loop."""
        inner, (ox, oy) = self.interior(i)
        ys, xs = np.nonzero(inner)
        if not ys.size:
            return None
        tx, ty = xs.min() + fx * (xs.max() - xs.min()), ys.min() + fy * (ys.max() - ys.min())
        near = ndimage.binary_dilation(m, iterations=2)
        h, w = near.shape
        if h >= inner.shape[0] or w >= inner.shape[1]:
            return None
        yy, xx = np.mgrid[0:inner.shape[0] - h:step, 0:inner.shape[1] - w:step]
        d = (xx + w / 2 - tx) ** 2 + (yy + h / 2 - ty) ** 2
        for j in np.argsort(d, axis=None):
            y, x = yy.flat[j], xx.flat[j]
            if not (near & ~inner[y:y + h, x:x + w]).any():
                return (ox + x, oy + y)
        return None


    def number(self, font, order):
        """Each piece's number by its top-left, on bare paper, plainly nearer its own piece than any other,
        and never near the edge."""
        img = Image.fromarray(np.clip(self.a * 255 + 0.5, 0, 255).astype(np.uint8))
        d = ImageDraw.Draw(img)
        busy = ndimage.binary_dilation(self.occ, iterations=12)
        E = 56
        for n, bb, m, at, pref in self.nums:
            t = f"{order.index(n) + 1}."
            tw, th = int(d.textlength(t, font=font)), 22
            x0, y0, x1, y1 = bb
            own = self.who[y0:y1 + 1, x0:x1 + 1]
            own_id = np.bincount(own[own > 0]).argmax()
            cands = [(x0 - tw - 16 - dx, y0 + dy) for dy in range(-30, y1 - y0, 10) for dx in (0, 20)]
            cands += [(x0 + dx, y0 - th - 16) for dx in range(-20, 200, 10)]
            cands += [(x0 + dx - tw - 16, y0 + dy) for dy in range(0, y1 - y0, 10) for dx in range(0, x1 - x0, 20)]
            if isinstance(pref, tuple):
                cands = [(x0 + pref[0], y0 + pref[1])] + cands
            best = None
            for cx, cy in cands:
                if cx < E or cy < E or cx + tw > self.W - E or cy + th > self.H - E:
                    continue
                if busy[cy - 4:cy + th + 4, cx - 4:cx + tw + 4].any():
                    continue
                R = 160
                wy0, wx0 = max(0, cy - R), max(0, cx - R)
                win = self.who[wy0:cy + th + R, wx0:cx + tw + R]
                yy, xx = np.nonzero(win > 0)
                if not yy.size:
                    continue
                dist = np.hypot(np.clip(np.abs(yy + wy0 - (cy + th / 2)) - th / 2, 0, None), np.clip(np.abs(xx + wx0 - (cx + tw / 2)) - tw / 2, 0, None))
                ids = win[yy, xx]
                mine = dist[ids == own_id].min() if (ids == own_id).any() else 1e9
                other = dist[ids != own_id].min() if (ids != own_id).any() else 1e9
                if mine < 70 and other > mine * 1.8 + 20:
                    best = (cx, cy); break
            if best is None:
                self.problems.append(f"no clear place for number {t} ({self.names[own_id]})")
                continue
            cx, cy = best
            d.text((cx, cy - 4), t, font=font, fill=(46, 42, 38))
            busy[cy - 14:cy + th + 14, cx - 14:cx + tw + 14] = True
        return img


# --- things on the table ---------------------------------------------------------------------------------
def prop_cut(name, k, box=None, thr=0.07, rot=0):
    """A prop shot on white (bow, candles, seal), flattened, as (rgb, mask) at scale k."""
    a = P.prop(name)
    if box:
        a = a[box[1]:box[3], box[0]:box[2]]
    m = (1 - a.min(2)) > thr
    m = ndimage.binary_fill_holes(ndimage.binary_closing(m, iterations=3))
    lab, n = ndimage.label(m)
    if n > 1:
        sizes = ndimage.sum(np.ones_like(lab), lab, range(1, n + 1))
        m = np.isin(lab, [i + 1 for i, s in enumerate(sizes) if s > sizes.max() * 0.02])
    im = Image.fromarray((a * 255 + .5).astype(np.uint8)); mk = Image.fromarray((m * 255).astype(np.uint8))
    if rot:
        im = im.rotate(rot, resample=Image.BICUBIC, expand=True, fillcolor=(255, 255, 255))
        mk = mk.rotate(rot, resample=Image.BILINEAR, expand=True, fillcolor=0)
    size = (round(im.width * k), round(im.height * k))
    im = im.resize(size, Image.LANCZOS).filter(ImageFilter.UnsharpMask(1.0, 50, 2))
    mk = np.asarray(mk.resize(size, Image.BILINEAR)) > 128
    a = np.asarray(im).astype(np.float32) / 255
    a = np.where(mk[..., None], a, 1.0)
    return a, mk


def velvet(width, thick):
    """A length of the burgundy velvet ribbon from Sally's ribbon photo, as RGBA: the two straight runs either
    side of the bow, each column straightened, laid end to end and mirrored so the joins don't show."""
    src = np.asarray(Image.open(P.PROPS / "ribbon-bow.png").convert("RGB")).astype(np.float32) / 255
    bgl = np.median(src[300:320, 20:180].mean(2))
    cols = []
    for x in list(range(4, 196)) + list(range(612, 796)):
        col = src[300:450, x]
        al = np.clip((bgl - col.mean(1)) / (bgl - 0.35), 0, 1)
        ys = np.nonzero(al > 0.5)[0]
        t, b = max(0, ys.min() - 3), ys.max() + 4
        c = Image.fromarray((src[300 + t:300 + b, x] * 255).astype(np.uint8)[:, None, :]).resize((1, 96), Image.BICUBIC)
        a = Image.fromarray((al[t:b] * 255).astype(np.uint8)[:, None]).resize((1, 96), Image.BICUBIC)
        cc = np.asarray(c)[:, 0].astype(np.float32)
        cc[:8] = cc[8]; cc[-8:] = cc[-9]          # the edge rows carry the white ground: use the velvet's own colour
        cols.append(np.dstack([cc[:, None, :], np.asarray(a)[:, :1, None].astype(np.float32)])[:, 0])
    run = np.stack(cols, 1)                        # 96 x n x 4
    seg = Image.fromarray(run.astype(np.uint8), "RGBA")
    seg = seg.resize((round(seg.width * thick / 78), thick), Image.BICUBIC)
    out = Image.new("RGBA", (width, thick))
    x, flip = 0, False
    while x < width:
        out.paste(seg.transpose(Image.FLIP_LEFT_RIGHT) if flip else seg, (x, 0))
        x += seg.width; flip = not flip
    return out


def bow(height):
    """The velvet bow with long tails (bow.png), cut out, as (rgb, mask)."""
    a = P.prop("bow.png")
    return prop_cut("bow.png", height / a.shape[0])


def box_lid(width, rot):
    """The 7th & Hill gift box seen from above: the lid face cut from Sally's box photo, straightened."""
    im = P.cutout_prop("boxes.jpg", width=width, quad=[(1312, 642), (1607, 650), (1605, 1000), (1312, 975)], out=(700, 700), rot=rot)
    return im


def bag(height):
    return P.cutout_prop("bag.png", height=height)


def rgba_cut(name, k, box=None, rot=0, thr=0.07, soft=1.2):
    """A prop shot on white as an opaque RGBA cut-out (it can lie over a chain's end)."""
    a, m = prop_cut(name, k, box=box, thr=thr, rot=rot)
    al = Image.fromarray((m * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(soft))
    im = Image.fromarray((a * 255 + .5).astype(np.uint8)).convert("RGBA")
    im.putalpha(al)
    return im


def print_card(src, box, w, rot, border=14, paper=(250, 247, 240)):
    """A photo print: cropped to box (w, h), white border, turned rot, as RGBA."""
    im = Image.open(src).convert("RGB")
    bw, bh = box
    k = max(bw / im.width, bh / im.height)
    im = im.resize((round(im.width * k), round(im.height * k)), Image.LANCZOS)
    x0, y0 = (im.width - bw) // 2, (im.height - bh) // 2
    im = im.crop((x0, y0, x0 + bw, y0 + bh))
    from PIL import ImageOps
    im = ImageOps.expand(im, border, fill=paper).convert("RGBA")
    k = w / im.width
    return im.resize((w, round(im.height * k)), Image.LANCZOS).rotate(rot, resample=Image.BICUBIC, expand=True)


def velvet_pad(w, h, rot, r=26):
    """A small padded velvet jewellery tray cut from Sally's velvet swatch: rounded corners, edges rolled
    darker so it reads as padded, as RGBA."""
    src = Image.open(P.PROPS / "velvet.jpg").convert("RGB")
    k = max(w / src.width, h / src.height) * 1.6
    src = src.resize((round(src.width * k), round(src.height * k)), Image.LANCZOS)
    x0, y0 = (src.width - w) // 2, (src.height - h) // 2
    a = np.asarray(src.crop((x0, y0, x0 + w, y0 + h))).astype(np.float32) / 255
    yy, xx = np.mgrid[0:h, 0:w]
    dd = np.minimum.reduce([xx, yy, w - 1 - xx, h - 1 - yy]).astype(np.float32)
    a *= (0.62 + 0.38 * np.clip(dd / 26, 0, 1) ** 0.6)[..., None]
    a *= (1.08 - 0.16 * (yy / h))[..., None]            # light from the top
    mk = Image.new("L", (w, h), 0)
    ImageDraw.Draw(mk).rounded_rectangle((0, 0, w - 1, h - 1), r, fill=255)
    im = Image.fromarray(np.clip(a * 255, 0, 255).astype(np.uint8)).convert("RGBA")
    im.putalpha(mk.filter(ImageFilter.GaussianBlur(1)))
    return im.rotate(rot, resample=Image.BICUBIC, expand=True)
