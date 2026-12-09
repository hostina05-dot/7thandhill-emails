"""Sally's piece photos for the HL flat-lay, kept true to colour.

Each photo is divided by a smooth fit of its own paper (so the studio vignette goes but the gold, enamel
and stones keep the photo's own colours), then laid on the flat-lay with multiply: the paper vanishes
into the background and the photo's soft contact shadows stay. No whitening, no tinting.
"""
from functools import lru_cache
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


@lru_cache(None)
def photo(n):
    """Photo n flattened: paper = 1.0, colours as shot. Float32 HxWx3 in 0..1."""
    a = np.asarray(Image.open(SRC / f"{n:02d}.jpg").convert("RGB")).astype(np.float32) / 255
    a = np.clip(a / _paper_fit(a), 0, 1)
    lum = a.min(2, keepdims=True)
    a = a + (1 - a) * np.clip((lum - 0.955) / 0.03, 0, 1)   # only paper noise -> paper; pieces untouched
    return a


@lru_cache(None)
def ink(n):
    """Where the pieces are (no shadows): a boolean mask."""
    a = photo(n)
    sat = a.max(2) - a.min(2)
    m = (a.min(2) < 0.80) | (sat > 0.10)
    m = ndimage.binary_opening(m, iterations=1)
    return m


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


def render(n, height=None, width=None, rot=0, box=None, solo=False):
    """Photo n cut to its pieces (or to box), turned rot degrees, sized; returns (RGB image, mask, scale).
    Turned and sized from the full-resolution photo, then lightly sharpened."""
    a = photo(n)
    x0, y0, x1, y1 = box or ink_box(n)
    a = a[y0:y1, x0:x1]
    if solo:   # keep only the one piece the box was drawn round; neighbours poking in become paper
        lab, k_ = ndimage.label(ndimage.binary_dilation(ink(n)[y0:y1, x0:x1], iterations=12))
        if k_ > 1:
            big = np.argmax(ndimage.sum(np.ones_like(lab), lab, range(1, k_ + 1))) + 1
            keep = ndimage.binary_dilation(lab == big, iterations=20)[..., None]
            a = np.where(keep, a, 1.0)
    im = Image.fromarray((a * 255 + 0.5).astype(np.uint8))
    mk = Image.fromarray((ink(n)[y0:y1, x0:x1] * 255).astype(np.uint8))
    if rot:
        im = im.rotate(rot, resample=Image.BICUBIC, expand=True, fillcolor=(255, 255, 255))
        mk = mk.rotate(rot, resample=Image.BILINEAR, expand=True, fillcolor=0)
    k = height / im.height if height else width / im.width
    size = (max(1, round(im.width * k)), max(1, round(im.height * k)))
    im = im.resize(size, Image.LANCZOS).filter(ImageFilter.UnsharpMask(radius=1.0, percent=60, threshold=2))
    mk = mk.resize(size, Image.BILINEAR)
    return im, mk, k
