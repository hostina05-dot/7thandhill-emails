"""used.html: every piece in the Black Friday letters already sent, once each, on the moonlit backdrop.

    python3 scripts/used_pieces.py              # the letters in SENT
    python3 scripts/used_pieces.py --all        # every letter in templates/

Reads the letters in templates/ in sending order (build.ORDER), takes each product tile and every piece
inside the moving cells (photos.CELLS), and lays them out in one grid: code, name, the letters it is in.
A tile opens the piece on the site. Small copies of the tiles sit inside the page, so it opens anywhere.
"""
import base64, csv, html, io, json, re, sys
from pathlib import Path

from PIL import Image

sys.path.insert(0, str(Path(__file__).parent))
from build import ORDER  # noqa: E402
from photos import CELLS  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
IMG = ROOT / "assets" / "images"
SITE_ROWS = {r["code"]: r for r in csv.DictReader(open(ROOT / "assets" / "products" / "index.csv")) if r["code"]}
BY_URL = {r["url"]: r for r in SITE_ROWS.values()}
CAT = json.load(open(ROOT / "assets" / "catalog.json"))
# the Black Friday letters already sent, in order (Nov 20 - Dec 1)
SENT = ["camp-k2-sallys-edit-gifts", "camp-k3-holiday-deadline", "camp-s1-vault-early-access",
        "camp-s2-black-friday", "camp-s3-last-day"]


def piece(n):
    """A site code or catalog number -> (url, name, tile path, code)."""
    if isinstance(n, str):
        r = SITE_ROWS[n]
        return r["url"], r["title"], ROOT / "assets" / "products" / r["file"], n
    c = CAT[str(n)]
    r = BY_URL.get(c["url"])
    tile = ROOT / "assets" / "products" / r["file"] if r and r["file"] else IMG / c["img"]
    return c["url"], (r["title"] if r else c["name"]), tile, (r["code"] if r else "")


def letters(only=None):
    files = [ROOT / "templates" / f"{s}.html" for s in only] if only else sorted((ROOT / "templates").glob("*.html"), key=lambda p: next((i for i, o in enumerate(ORDER) if p.stem.startswith(o)), 99))
    for f in files:
        if f.stem.startswith("_"):
            continue
        src = f.read_text()
        card = re.search(r"^\s*Card:\s*(\S+)", src, re.M)
        when = re.search(r"^\s*Card:.*·\s*([^·]+)$", src, re.M)
        yield f.stem, (card[1] if card else f.stem), src


def collect(only=None):
    seen = {}
    for stem, code, src in letters(only):
        for href, img, alt in re.findall(r'<a href="([^"]+)"[^>]*><img src="\.\./assets/images/([^"]+)"[^>]*alt="([^"]*)"', src):
            found = []
            if img.startswith("anim-") and img in CELLS:
                found = [piece(n) for n in CELLS[img][0]]
            elif "/products/" in href:  # a tile, or a photo that leads to one piece (S1's locket)
                r = BY_URL.get(href.split("?")[0])
                if r and r["file"]:
                    found = [(href, r["title"], ROOT / "assets" / "products" / r["file"], r["code"])]
                elif img.startswith(("site-", "product-")):
                    found = [(href, html.unescape(alt), IMG / img, "")]
            for url, name, tile, c in found:
                e = seen.setdefault(url, {"url": url, "name": name, "tile": tile, "code": c, "in": []})
                if code not in e["in"]:
                    e["in"].append(code)
    return list(seen.values())


def thumb(p):
    b = io.BytesIO()
    Image.open(p).convert("RGB").resize((240, 240), Image.LANCZOS).save(b, "JPEG", quality=74, optimize=True, progressive=True)
    return "data:image/jpeg;base64," + base64.b64encode(b.getvalue()).decode()


def main():
    items = collect(None if "--all" in sys.argv else SENT)
    cards = "".join(
        f'<a class="c" href="{e["url"]}" target="_blank" data-k="{e["code"].lower()} {html.escape(e["name"].lower())} {" ".join(e["in"]).lower()}">'
        f'<img loading="lazy" src="{thumb(e["tile"])}" alt="">'
        f'<b>{e["code"]}</b><span>{html.escape(e["name"])}</span><em>{" · ".join(e["in"])}</em></a>' for e in items)
    (ROOT / "used.html").write_text(f"""<!doctype html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>Black Friday Pieces</title>
<link href="https://fonts.googleapis.com/css2?family=Cormorant:wght@400;500&family=Inter:wght@400;600&display=swap" rel="stylesheet">
<style>
*{{box-sizing:border-box}}body{{margin:0;background:#F3F1EC;color:#2E2A26;font:14px/1.45 Inter,Arial,sans-serif}}
.wrap{{max-width:1180px;margin:0 auto;padding:28px 16px 60px}}
h1{{font:400 40px/1.05 Cormorant,Georgia,serif;margin:0 0 6px}}.lead{{margin:0 0 16px;color:#5E5950}}
input{{width:100%;max-width:380px;padding:10px 12px;border:1px solid #D8D3C9;font:14px Inter,Arial,sans-serif;background:#fff;margin:0 0 18px}}
section{{background:#fff;border:1px solid #E6E1D8;box-shadow:0 4px 24px rgba(46,42,38,.07);padding:22px 20px 24px}}
.g{{display:grid;grid-template-columns:repeat(auto-fill,minmax(150px,1fr));gap:14px}}
.c{{display:block;color:inherit;text-decoration:none}}.c img{{width:100%;display:block}}
.c:hover span{{color:#58744E}}
.c b{{display:block;font:600 13px Inter,Arial;margin-top:7px;letter-spacing:.04em}}.c span{{display:block;font-size:12px;line-height:1.35;color:#5E5950}}
.c em{{display:block;font-style:normal;font-size:10px;letter-spacing:.12em;color:#9C7E4A;margin-top:3px}}
@media (max-width:600px){{h1{{font-size:32px}}section{{padding:16px 12px}}.g{{grid-template-columns:repeat(2,1fr)}}}}
</style></head>
<body><div class="wrap"><h1>Pieces in the Black Friday letters</h1>
<p class="lead">{len(items)} pieces from the letters sent Nov 20 &ndash; Dec 1 (K2, K3, S1, S2, S3), each once, in the order they appeared. Tap a piece to open it on the site. Gold letters under the name: the letters it was in.</p>
<input id="q" type="search" placeholder="Search: R011, locket, S3">
<section><div class="g">{cards}</div></section></div>
<script>document.getElementById('q').addEventListener('input',function(){{var q=this.value.trim().toLowerCase();
document.querySelectorAll('.c').forEach(function(c){{c.style.display=!q||c.dataset.k.indexOf(q)>-1?'':'none'}})}});</script>
</body></html>
""")
    print(f"used.html  {len(items)} pieces")


if __name__ == "__main__":
    main()
