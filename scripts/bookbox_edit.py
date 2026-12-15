"""BX · Sally's Edit, the book box: the hero GIF (the box opening) and the pieces warmed onto the box's cream.

Writes into assets/images/:
  bx-hero.gif        600x750, the book box opening on green felt, Sally's script title over it.
                     The first frame (what Outlook for Windows shows) is the closed box with the title.
  bx-<CODE>.jpg      a piece's photo with its grey studio backdrop turned to the cream of the box's lining.
"""
import csv
import subprocess
import sys
import tempfile
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
from photos import grade  # noqa: E402  the house grade every photo gets

PHOTOS = ROOT / "assets" / "photos"
OUT = ROOT / "assets" / "images"
F = ROOT / "assets" / "fonts"

LINING = np.array([240, 234, 222], np.float32)   # the box's cream lining, as it reads in the video
PIECES = ["E015", "R037", "C188", "E013", "R108", "E028", "R030", "R040"]


def font(n, s, w=None):
    f = ImageFont.truetype(str(F / n), s)
    if w:
        try:
            f.set_variation_by_axes([w])
        except Exception:
            pass
    return f


def title_layer(w, h):
    """Sally's Edit over the top of the frame: small capitals and the script line, ivory with a soft shadow."""
    ink = Image.new("L", (w, h), 0)
    d = ImageDraw.Draw(ink)
    cap = font("Montserrat[wght].ttf", 13, 500)
    t, tr = "SALLY’S EDIT", 5
    tw = sum(d.textlength(c, font=cap) for c in t) + tr * (len(t) - 1)
    x = (w - tw) / 2
    caps = Image.new("L", (w, h), 0)
    dc = ImageDraw.Draw(caps)
    for c in t:
        dc.text((x, 26), c, font=cap, fill=255)
        x += d.textlength(c, font=cap) + tr
    sc = font("PinyonScript-Regular.ttf", 64)
    t2 = "Open it slowly"
    d.text(((w - d.textlength(t2, font=sc)) / 2, 44), t2, font=sc, fill=255)
    return caps, ink


def hero():
    src = PHOTOS / "unboxing.mov"
    fps, start, length, hold = 6, 0.0, 2.7, 3.0
    tmp = Path(tempfile.mkdtemp())
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-ss", str(start), "-t", str(length), "-i", str(src),
                    "-vf", f"fps={fps},hqdn3d=12:12:24:24", str(tmp / "raw%04d.png")], check=True)
    raw = sorted(tmp.glob("raw*.png"))
    W, H = 600, 750
    caps, ink = title_layer(W, H)
    shadow = ink.filter(ImageFilter.GaussianBlur(6)).point(lambda v: min(255, int(v * 1.1)))
    # a dark veil at the top so the title reads on the books
    yy = np.linspace(0, 1, H)[:, None, None]
    veil = np.clip(1 - yy / 0.24, 0, 1) ** 1.4 * 0.55
    frames = []
    for f in raw:
        im = Image.open(f).convert("RGB")                      # 1072 x 1920
        cw, ch = im.width, round(im.width * 5 / 4)
        top = 300
        im = im.crop((0, top, cw, top + ch)).resize((W, H), Image.LANCZOS)
        im = grade(im)
        a = np.asarray(im).astype(np.float32) * (1 - veil)
        im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
        im = Image.composite(Image.new("RGB", im.size, (12, 16, 12)), im, shadow.point(lambda v: v * .7))
        im = Image.composite(Image.new("RGB", im.size, (246, 240, 228)), im, ink)
        im = Image.composite(Image.new("RGB", im.size, (201, 169, 106)), im, caps)
        frames.append(im)
    frames = [frames[0]] * 4 + frames + [frames[-1]] * int(hold * fps)   # rest on the closed box, then on the open one
    for i, im in enumerate(frames):
        im.save(tmp / f"g{i:04d}.png")
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-framerate", str(fps), "-i", str(tmp / "g%04d.png"),
                    "-vf", "palettegen=max_colors=80:stats_mode=full", str(tmp / "pal.png")], check=True)
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-framerate", str(fps), "-i", str(tmp / "g%04d.png"), "-i", str(tmp / "pal.png"),
                    "-lavfi", "paletteuse=dither=none:diff_mode=rectangle", "-loop", "0", str(OUT / "bx-hero.gif")], check=True)
    frames[len(frames) - 1].save(tmp / "last.png")
    print("bx-hero.gif", W, H, (OUT / "bx-hero.gif").stat().st_size // 1024, "KB", len(frames), "frames")


def warm(code):
    rows = {r["code"]: r for r in csv.DictReader(open(ROOT / "assets" / "products" / "index.csv"))}
    im = Image.open(ROOT / "assets" / "products" / rows[code]["file"]).convert("RGB")
    s = min(im.size)
    im = im.crop(((im.width - s) // 2, (im.height - s) // 2, (im.width + s) // 2, (im.height + s) // 2)).resize((560, 560), Image.LANCZOS)
    a = np.asarray(im).astype(np.float32)
    # the backdrop: the brightest, least coloured light along the edges
    edge = np.concatenate([a[:12].reshape(-1, 3), a[-12:].reshape(-1, 3), a[:, :12].reshape(-1, 3), a[:, -12:].reshape(-1, 3)])
    bg = np.median(edge, 0)
    a = np.clip(a * (LINING / bg), 0, 255)
    Image.fromarray(a.astype(np.uint8)).save(OUT / f"bx-{code}.jpg", quality=84, optimize=True, progressive=True)


def main():
    hero()
    for c in PIECES:
        warm(c)
    print("pieces:", ", ".join(PIECES))


if __name__ == "__main__":
    main()
