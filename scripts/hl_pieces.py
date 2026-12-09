"""Sally's piece photos for the HL flat-lay, kept true to colour.

Each photo is divided by a smooth fit of its own paper (so the studio vignette goes but the gold, enamel
and stones keep the photo's own colours), then laid on the flat-lay with multiply: the paper vanishes
into the background and the photo's soft contact shadows stay. No whitening, no tinting.
"""
from functools import lru_cache
import json
from pathlib import Path
import numpy as np
from PIL import Image, ImageFilter
from scipy import ndimage   # pip install scipy

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "assets" / "photos" / "hl-pieces"


def _paper_fit(a):
    """A smooth (2nd-order) fit of the photo's paper, per channel, from pixels far from any piece."""
    h, w, _ = a.shape
    lum = a.mean(2)
    small = lum[::8, ::8]
    thr = np.percentile(small, 40)
    ink = ndimage.binary_dilation(small < thr - 0.06, iterations=6)
    ys, xs = np.nonzero(~ink)
    yy, xx = ys * 8 / h - 0.5, xs * 8 / w - 0.5
    A = np.stack([np.ones_like(xx), xx, yy, xx * xx, yy * yy, xx * yy], 1)
    Y, X = np.mgrid[0:h, 0:w]
    Y = Y / h - 0.5; X = X / w - 0.5
    B = np.stack([np.ones_like(X), X, Y, X * X, Y * Y, X * Y], -1)
    out = np.empty_like(a)
    for c in range(3):
        v = a[::8, ::8, c][ys, xs]
        coef, *_ = np.linalg.lstsq(A, v, rcond=None)
        out[..., c] = B @ coef
    return out


# Two necklaces shot side by side in one photo, taken apart: virtual photo no. -> (photo, crop box)
VIRTUAL = {111: (11, (0, 0, 720, 2000)), 112: (11, (720, 0, 1496, 2000))}
GREY_SHADOW = {3}
CLOSED_DIR = ROOT / "assets" / "photos" / "hl-closed"   # necklaces closed by hl_chain.py (see hl_close.py)


@lru_cache(None)
def raw_photo(n):
    """Photo n as shot, flattened: paper = 1.0, colours as shot. Float32 HxWx3 in 0..1."""
    if n in VIRTUAL:
        src, (x0, y0, x1, y1) = VIRTUAL[n]
        return raw_photo(src)[y0:y1, x0:x1]
    a = np.asarray(Image.open(SRC / f"{n:02d}.jpg").convert("RGB")).astype(np.float32) / 255
    a = np.clip(a / _paper_fit(a), 0, 1)
    lum = a.min(2, keepdims=True)
    a = a + (1 - a) * np.clip((lum - 0.955) / 0.03, 0, 1)   # only paper noise -> paper; pieces untouched
    return a


@lru_cache(None)
def raw_ink(n):
    """Where the pieces are in the photo as shot (no shadows): a boolean mask."""
    a = raw_photo(n)
    sat = a.max(2) - a.min(2)
    if n in GREY_SHADOW:   # a photo whose grey contact shadow would pass for metal: gold and dark only
        m = (sat > 0.15) | (a.max(2) < 0.45)
        m = ndimage.binary_fill_holes(ndimage.binary_closing(m, iterations=3))
    else:
        m = (a.min(2) < 0.80) | (sat > 0.10)
    m = ndimage.binary_opening(m, iterations=1)
    return m


def pad(n):
    """Rows added above photo n when its necklace was closed (link regions in photo px shift down by this)."""
    f = CLOSED_DIR / f"{n:03d}.json"
    return json.loads(f.read_text())["pad"] if f.exists() else 0


@lru_cache(None)
def photo(n):
    """Photo n flattened, with its necklace closed into a whole loop where it ran out of the photo."""
    f = CLOSED_DIR / f"{n:03d}.png"
    if f.exists():
        return np.asarray(Image.open(f).convert("RGB")).astype(np.float32) / 255
    return raw_photo(n)


@lru_cache(None)
def ink(n):
    f = CLOSED_DIR / f"{n:03d}-mask.png"
    if f.exists():
        return ndimage.binary_opening(np.asarray(Image.open(f)) > 127, iterations=1)
    return raw_ink(n)


def ink_box(n, pad=10):
    ys, xs = np.nonzero(ink(n))
    y0, y1 = np.percentile(ys, [0.05, 99.95]).astype(int); x0, x1 = np.percentile(xs, [0.05, 99.95]).astype(int)
    a = photo(n)
    return max(0, x0 - pad), max(0, y0 - pad), min(a.shape[1], x1 + pad), min(a.shape[0], y1 + pad)


def components(n, min_frac=0.01, join=12):
    """Bounding boxes (x0, y0, x1, y1) of the separate pieces in photo n, biggest first."""
    m = ndimage.binary_dilation(ink(n), iterations=join)
    lab, k = ndimage.label(m)
    boxes = []
    tot = m.sum()
    for i, sl in enumerate(ndimage.find_objects(lab), 1):
        area = (lab[sl] == i).sum()
        if area > tot * min_frac:
            boxes.append((area, (sl[1].start, sl[0].start, sl[1].stop, sl[0].stop)))
    return [b for _, b in sorted(boxes, reverse=True)]


def render(n, height=None, width=None, rot=0, box=None, solo=False, k=None, fade=None):
    """Photo n cut to its pieces (or to box), turned rot degrees, sized (k: scale, or height/width);
    returns (RGB image, mask, scale). solo: only the biggest piece in the box; the rest becomes paper.
    fade=(row, length): the chain above `row` is let go and fades out over `length` px below it, along a
    gently waving line, so a necklace too long for the page ends softly instead of at a hard edge.
    Turned and sized from the full-resolution photo, then lightly sharpened."""
    a = photo(n)
    m = ink(n)
    if fade:
        row, F = fade
        Y, X = np.mgrid[0:a.shape[0], 0:a.shape[1]]
        line = row + 0.12 * F * np.sin(X / 47.0) + 0.08 * F * np.sin(X / 113.0 + 1.3)
        f = np.clip((Y - line) / F, 0, 1)
        f = f * f * (3 - 2 * f)
        a = 1 - (1 - a) * f[..., None]
        m = m & (f > 0.08)
        x0, y0, x1, y1 = box or ink_box(n)
        box = (x0, max(y0, int(row - 0.25 * F)), x1, y1)  # the wave dips 0.2F above row
    x0, y0, x1, y1 = box or ink_box(n)
    a = a[y0:y1, x0:x1]
    m = m[y0:y1, x0:x1]
    if solo:
        lab, k_ = ndimage.label(ndimage.binary_dilation(m, iterations=12))
        if k_ > 1:
            big = np.argmax(ndimage.sum(np.ones_like(lab), lab, range(1, k_ + 1))) + 1
            keep = ndimage.binary_dilation(lab == big, iterations=20)
            a = np.where(keep[..., None], a, 1.0)
            m = m & keep
    im = Image.fromarray((a * 255 + 0.5).astype(np.uint8))
    mk = Image.fromarray((m * 255).astype(np.uint8))
    if rot:
        im = im.rotate(rot, resample=Image.BICUBIC, expand=True, fillcolor=(255, 255, 255))
        mk = mk.rotate(rot, resample=Image.BILINEAR, expand=True, fillcolor=0)
    k = k or (height / im.height if height else width / im.width)
    size = (max(1, round(im.width * k)), max(1, round(im.height * k)))
    im = im.resize(size, Image.LANCZOS).filter(ImageFilter.UnsharpMask(radius=1.0, percent=60, threshold=2))
    mk = mk.resize(size, Image.BILINEAR)
    return im, mk, k


PROPS = ROOT / "assets" / "photos" / "hl-props"


@lru_cache(None)
def prop(name):
    """A prop photo (seal, bow, candles, bag...) shot on a light ground, flattened like the pieces: ground = 1.0."""
    a = np.asarray(Image.open(PROPS / name).convert("RGB")).astype(np.float32) / 255
    a = np.clip(a / _paper_fit(a), 0, 1)
    lum = a.min(2, keepdims=True)
    return a + (1 - a) * np.clip((lum - 0.93) / 0.05, 0, 1)


def render_prop(name, box=None, height=None, width=None, rot=0, fade=0):
    """The prop cut to box, sized and turned, ready to multiply onto the flat-lay. fade (px, at the prop's own
    scale) softens the cut edges into the paper, for a box that crosses a shadow."""
    a = prop(name)
    x0, y0, x1, y1 = box or (0, 0, a.shape[1], a.shape[0])
    a = a[y0:y1, x0:x1].copy()
    if fade:
        h, w = a.shape[:2]
        yy, xx = np.mgrid[0:h, 0:w]
        d = np.minimum.reduce([xx, yy, w - 1 - xx, h - 1 - yy]).astype(np.float32)
        t = np.clip(d / fade, 0, 1)[..., None]
        a = 1 - (1 - a) * t
    im = Image.fromarray((a * 255 + 0.5).astype(np.uint8))
    if rot:
        im = im.rotate(rot, resample=Image.BICUBIC, expand=True, fillcolor=(255, 255, 255))
    k = height / im.height if height else width / im.width
    im = im.resize((max(1, round(im.width * k)), max(1, round(im.height * k))), Image.LANCZOS)
    return im.filter(ImageFilter.UnsharpMask(radius=1.0, percent=50, threshold=2))


def cutout_prop(name, height=None, width=None, rot=0, dark=0.30, quad=None, out=(600, 600)):
    """A dark prop on a busy ground (the bag; a box cut from a room photo), cut out as RGBA.
    quad: four corners (TL, TR, BR, BL) of a flat face to straighten into an out-sized rectangle."""
    im = Image.open(PROPS / name).convert("RGB")
    if quad:
        (x0, y0), (x1, y1), (x2, y2), (x3, y3) = quad
        im = im.transform(out, Image.QUAD, (x0, y0, x3, y3, x2, y2, x1, y1), Image.BICUBIC)
        mk = Image.new("L", im.size, 255)
    else:
        a = np.asarray(im).astype(np.float32) / 255
        m = a.max(2) < dark
        lab, k = ndimage.label(m)
        big = np.argmax(ndimage.sum(np.ones_like(lab), lab, range(1, k + 1))) + 1
        core = ndimage.binary_closing(lab == big, iterations=4)
        m = ndimage.binary_fill_holes(core)
        hl, hk = ndimage.label(m & ~core)          # holes: gold foil, inner flap, and floor seen through the handle
        ys, xs = np.nonzero(m); ybot = ys.max(); yh = ybot - ys.min()
        for i in range(1, hk + 1):
            hy, hx = np.nonzero(hl == i)
            sat = (a[hy, hx].max(1) - a[hy, hx].min(1)).mean()
            if hy.mean() > ybot - 0.2 * yh and sat < 0.08:
                m[hy, hx] = False
        ys, xs = np.nonzero(m)
        box = (xs.min() - 4, ys.min() - 4, xs.max() + 5, ys.max() + 5)
        im = im.crop(box)
        mk = Image.fromarray((m[box[1]:box[3], box[0]:box[2]] * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.2))
    im = im.convert("RGBA"); im.putalpha(mk)
    if rot:
        im = im.rotate(rot, resample=Image.BICUBIC, expand=True)
    k = height / im.height if height else width / im.width
    im = im.resize((max(1, round(im.width * k)), max(1, round(im.height * k))), Image.LANCZOS)
    return im
