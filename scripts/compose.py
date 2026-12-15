#!/usr/bin/env python3
"""7th & Hill letters: every template in templates/ and every snippet in blocks/ is written by this file.

    python3 scripts/compose.py && python3 scripts/build.py

Shared blocks (top bar, photo with seal, titles, buttons, collages, notes, footer) are defined once below,
then each letter is a short list of blocks with Sally's copy. Edit the copy here and re-run, so all
letters stay in step. Pieces come from assets/catalog.json (numbers 1-32 = photo catalog, 101+ = extra
packshots, 201+ = worn photos) or by code from the site set in assets/products/ (R012 = ring no. 12, see products.html).
"""
import os, json, re, csv, shutil
from PIL import Image
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P = {int(k): v for k, v in json.load(open(os.path.join(ROOT, "assets", "catalog.json"))).items()}
SITE = "https://www.7thandhilljewelry.ca"
SHOP = SITE + "/collections"; DYO = SITE + "/collections/design-your-own-jewelry"
STORY = SITE + "/pages/about-salt"; CARE = SITE + "/pages/jewelry-care"; CONTACT = SITE + "/pages/contact"
IG = "https://www.instagram.com/7thandhilljewelry"
IMG = "../assets/images/"
SITE_SET = {r["code"]: r for r in csv.DictReader(open(os.path.join(ROOT, "assets", "products", "index.csv"))) if r["code"]}

OUTER = "#F3F1EC"; PAGE = "#FFFFFF"; INK = "#2E2A26"; BODY = "#4A463F"; SOFT = "#8A857C"
GOLD = "#9C7E4A"; LINE = "#E6E2DB"; GREEN = "#58744E"; GREEN_L = "#9DB092"; BAR = "#111111"
NIGHT = "#111815"; IVORY = "#EDE8DF"; GOLD_L = "#C9A96A"; NDIM = "#9AA59F"
DISPLAY = "Cormorant, 'Cormorant Garamond', Georgia, 'Times New Roman', serif"   # the site: headings
SANS = "Inter, 'Helvetica Neue', Helvetica, Arial, sans-serif"                   # the site: body text
WORDMARK = "Montserrat, 'Helvetica Neue', Helvetica, Arial, sans-serif"          # the site: text logo, medium

def size(src):
    w, h = Image.open(os.path.join(ROOT, "assets/images", src)).size
    return w, h

HEAD = """<!DOCTYPE html>
<html lang="en" xmlns="http://www.w3.org/1999/xhtml" xmlns:v="urn:schemas-microsoft-com:vml" xmlns:o="urn:schemas-microsoft-com:office:office">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta http-equiv="X-UA-Compatible" content="IE=edge">
<meta name="x-apple-disable-message-reformatting">
<meta name="format-detection" content="telephone=no, date=no, address=no, email=no, url=no">
<meta name="color-scheme" content="light">
<meta name="supported-color-schemes" content="light">
<title>@@TITLE@@</title>
<!--[if mso]>
<noscript><xml><o:OfficeDocumentSettings><o:AllowPNG/><o:PixelsPerInch>96</o:PixelsPerInch></o:OfficeDocumentSettings></xml></noscript>
<style>
  .display { font-family: Georgia, 'Times New Roman', serif !important; }
  .sans { font-family: Arial, Helvetica, sans-serif !important; }
</style>
<![endif]-->
<!--[if !mso]><!-->
<link href="https://fonts.googleapis.com/css2?family=Cormorant:ital,wght@0,400;0,500;1,400&amp;family=Inter:wght@400;500&amp;family=Montserrat:wght@500&amp;display=swap" rel="stylesheet">
<!--<![endif]-->
<style>
  :root { color-scheme: light; supported-color-schemes: light; }
  html, body { margin: 0 !important; padding: 0 !important; width: 100% !important; }
  body { -webkit-text-size-adjust: 100%; -ms-text-size-adjust: 100%; }
  table { border-collapse: collapse; mso-table-lspace: 0pt; mso-table-rspace: 0pt; }
  img { border: 0; outline: none; text-decoration: none; -ms-interpolation-mode: bicubic; }
  a { text-decoration: none; }
  a[x-apple-data-detectors], u + #body a, #MessageViewBody a { color: inherit !important; text-decoration: none !important; font-size: inherit !important; font-family: inherit !important; font-weight: inherit !important; line-height: inherit !important; }
  .legal a { color: #9A9A9A !important; text-decoration: underline !important; }
  @media screen and (max-width: 599px) {
    .px { padding-left: 28px !important; padding-right: 28px !important; }
    .pxs { padding-left: 16px !important; padding-right: 16px !important; }
    .h1 { font-size: 32px !important; line-height: 35px !important; }
    .outer { padding: 0 !important; }
    .card { border: 0 !important; box-shadow: none !important; }
    .t-sm { font-size: 10px !important; letter-spacing: 1.5px !important; }
    .pname { font-size: 17px !important; line-height: 21px !important; }
    .ptext { padding-left: 8px !important; padding-right: 8px !important; }
    .cats { letter-spacing: 0.6px !important; }
    .tcap { font-size: 14px !important; line-height: 17px !important; }
    .tname { font-size: 12px !important; line-height: 16px !important; }
    .stack { display: block !important; width: 100% !important; padding: 0 0 18px !important; text-align: center !important; }
    .stack p { text-align: center !important; }
    .stack img { width: 100% !important; max-width: 100% !important; margin: 0 auto !important; }
  }
</style>
</head>
"""

def open_body(title, preheader):
    filler = "&#8199;&#847;" * 70
    return f"""<body id="body" style="margin:0; padding:0; background-color:{OUTER};">
  <!-- PREHEADER: the line shown after the subject in the inbox -->
  <div style="display:none; font-size:1px; line-height:1px; max-height:0; max-width:0; opacity:0; overflow:hidden; mso-hide:all;">{preheader}</div>
  <div style="display:none; font-size:1px; line-height:1px; max-height:0; max-width:0; opacity:0; overflow:hidden; mso-hide:all;">{filler}</div>

  <div role="article" aria-roledescription="email" aria-label="{title}" lang="en" style="background-color:{OUTER};">
  <table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0" bgcolor="{OUTER}" style="background-color:{OUTER};">
    <tr>
      <td class="outer" align="center" style="padding:28px 12px;">
        <!--[if mso]><table role="presentation" width="600" align="center" cellpadding="0" cellspacing="0" border="0"><tr><td><![endif]-->
        <!-- the letter: a white sheet on light paper, a hairline and a soft shadow around its edge -->
        <table class="card" role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0" bgcolor="{PAGE}" style="width:100%; max-width:600px; margin:0 auto; background-color:{PAGE}; border:1px solid #E6E1D8; box-shadow:0 4px 28px rgba(46,42,38,0.10);">
"""
CLOSE_BODY = """        </table>
        <!--[if mso]></td></tr></table><![endif]-->
      </td>
    </tr>
  </table>
  </div>
</body>
</html>
"""

def block(name, inner, pad="0 64px", cls="px", align="center", bg=None):
    bgs = f' bgcolor="{bg}"' if bg else ""
    bgc = f" background-color:{bg};" if bg else ""
    return f"""
          <!-- ═══════════ BLOCK: {name} ═══════════ -->
          <tr>
            <td class="{cls}"{bgs} align="{align}" style="padding:{pad};{bgc}">
{inner}            </td>
          </tr>
"""

def topbar():
    return f"""
          <!-- ═══════════ BLOCK: TOP BAR ═══════════ -->
          <tr>
            <td bgcolor="{BAR}" align="center" style="padding:14px 24px; background-color:{BAR};">
              <a class="sans" href="{SITE}" target="_blank" style="font-family:{WORDMARK}; font-size:11px; line-height:14px; font-weight:500; letter-spacing:5px; text-transform:uppercase; color:#FFFFFF; text-decoration:none;">7th &amp; Hill Jewelry</a>
            </td>
          </tr>
"""

def hero(src, alt, href=SITE):
    w, h = size(src)
    return f"""
          <!-- ═══════════ BLOCK: HERO · photo with the round logo on its lower edge ═══════════
               The logo is part of the image ({src}), so no email client can move or hide it.
               New photo: see README, "Hero images". -->
          <tr>
            <td style="padding:0;">
              <a href="{href}" target="_blank" style="display:block; text-decoration:none;"><img src="{IMG}{src}" width="600" height="{round(h * 600 / w)}" alt="{alt}" style="display:block; width:100%; max-width:600px; height:auto; border:0; background-color:#EEEEEE; color:{SOFT}; font-family:{SANS}; font-size:12px;"></a>
            </td>
          </tr>
"""

def star(mt=0, mb=0, color=GOLD):
    """The 7th & Hill sunburst (from the book box), used as the brand's divider."""
    src = "sunburst-light.png" if color == GOLD_L else "sunburst-gold.png"
    return f"""              <img src="{IMG}{src}" width="56" height="28" alt="" style="display:block; width:56px; height:28px; margin:{mt}px auto {mb}px; border:0;">
"""

def dot(light=False):
    src = "sunburst-dot-light.png" if light else "sunburst-dot.png"
    return f'<img src="{IMG}{src}" width="14" height="7" alt="" style="display:block; width:14px; height:7px; border:0; margin-top:8px;">'

def eyebrow(text, mb=7, color=GOLD):
    return f"""              <p class="sans" style="margin:0 0 {mb}px; font-family:{SANS}; font-size:11px; line-height:16px; font-weight:400; letter-spacing:3.5px; text-transform:uppercase; color:{color};">{text}</p>
"""


def h1(text, mb=12, color=INK, size_=36):
    return f"""              <h1 class="display h1" style="margin:0 0 {mb}px; font-family:{DISPLAY}; font-size:{size_}px; line-height:{round(size_ * 1.1)}px; font-weight:400; color:{color};">{text}</h1>
"""

def goldline(mt=0, mb=16, w=36):
    return f"""              <table role="presentation" width="{w}" cellpadding="0" cellspacing="0" border="0" align="center" style="margin:{mt}px auto {mb}px;">
                <tr><td height="1" style="height:1px; border-top:1px solid {GOLD}; font-size:0; line-height:0;">&nbsp;</td></tr>
              </table>
"""

def p(text, mb=14, color=BODY, size_=15, lh=26, align="center"):
    return f"""              <p class="sans" style="margin:0 0 {mb}px; font-family:{SANS}; font-size:{size_}px; line-height:{lh}px; font-weight:400; color:{color}; text-align:{align};">{text}</p>
"""

def quote(text, color=IVORY, mb=0):
    return f"""              <p class="display" style="margin:0 0 {mb}px; font-family:{DISPLAY}; font-size:28px; line-height:34px; color:{color};">{text}</p>
"""

def title_block(eyebrow_text, title, text=None, pt=18):
    inner = (eyebrow(eyebrow_text) if eyebrow_text else "") + h1(title) + goldline()
    if text:
        inner += p(text, mb=0)
    return block("TITLE · eyebrow + headline + text", inner, pad=f"{pt}px 64px 34px")

def button(label, href, mt=0, mb=0, bg=None, rim=None):
    bg, rim = bg or GREEN, rim or GREEN_L
    return f"""              <!-- BUTTON: edit label and href -->
              <table role="presentation" cellpadding="0" cellspacing="0" border="0" align="center" style="margin:{mt}px auto {mb}px;">
                <tr>
                  <td bgcolor="{bg}" style="background-color:{bg}; padding:3px;">
                    <table role="presentation" cellpadding="0" cellspacing="0" border="0">
                      <tr>
                        <td align="center" style="border:1px solid {rim}; mso-padding-alt:0;">
                          <a class="sans" href="{href}" target="_blank" style="display:inline-block; padding:16px 40px; font-family:{SANS}; font-size:12px; line-height:14px; font-weight:400; letter-spacing:3px; text-transform:uppercase; color:#F7F5F1; text-decoration:none; mso-padding-alt:0;"><!--[if mso]><i style="letter-spacing:34px; mso-font-width:-100%; mso-text-raise:20pt;" hidden>&nbsp;</i><![endif]--><span style="mso-text-raise:10pt;">{label}</span><!--[if mso]><i style="letter-spacing:34px; mso-font-width:-100%;" hidden>&nbsp;</i><![endif]--></a>
                        </td>
                      </tr>
                    </table>
                  </td>
                </tr>
              </table>
"""

def cta(label, href, pad="6px 64px 34px", extra=""):
    return block("CTA · button", button(label, href) + extra, pad=pad)

def text_link(label, href, mt=16, color=INK, line=GOLD):
    return f"""              <p class="sans" style="margin:{mt}px 0 0; font-family:{SANS}; font-size:11px; line-height:14px; letter-spacing:2.5px; text-transform:uppercase;"><a href="{href}" target="_blank" style="color:{color}; text-decoration:none; border-bottom:1px solid {line}; padding-bottom:2px;">{label}</a></p>
"""

def ps(text):
    return block("P.S. · Sally", p(f'<span style="font-weight:400; color:{INK};">P.S.</span> {text}', mb=0, size_=14, lh=23, align="left"), pad="0 40px 30px")

# ── images inside collages
ANIM = {  # animated grid cells: cross-fade between pieces (GIF; Outlook for Windows shows the first one)
    "rings": ("anim-rings.gif", "Rings", SITE + "/collections/rings"),
    "t1-rings": ("anim-t1-rings.gif", "Rings", SITE + "/collections/rings"),
    "t1-charms": ("anim-t1-charms.gif", "Charms", SITE + "/collections/large-charms"),
    "t1-mixed": ("anim-t1-mixed.gif", "Medallions, pendants and earrings", SITE + "/collections/talismans-medallions"),
    "charms": ("anim-charms.gif", "Charms", SITE + "/collections/talismans-medallions"),
    "pendants": ("anim-pendants.gif", "Pendants", SITE + "/collections/talismans-medallions"),
    "earrings": ("anim-earrings.gif", "Earrings", SITE + "/collections/earrings"),
    "necklaces": ("anim-necklaces.gif", "Necklaces", SITE + "/collections/necklaces"),
    "w3-rings": ("anim-w3-rings.gif", "Marquise Art Deco Ring, Art Deco Sunburst Ring, Custom Date Ring", SITE + "/collections/rings"),
    "s2-medallions": ("anim-s2-medallions.gif", "Life Is Beautiful Medallion, Radiant Clover Medallion", SITE + "/collections/talismans-medallions"),
    "s2-charms": ("anim-s2-charms.gif", "The Good Thing Locket, Unexpected Journey Compass Charm", SITE + "/collections/talismans-medallions"),
    "s2-rings": ("anim-s2-rings.gif", "Marquise Art Deco Enamel Ring, Deco Ballerina Oval Diamond Ring", SITE + "/collections/rings"),
    "s2-sparkle": ("anim-s2-sparkle.gif", "Scattered Diamond Oval Necklace, Pear Shaped Lab Diamond Studs", SITE + "/collections/necklaces"),
    "s2-pendants": ("anim-s2-pendants.gif", "Lovers Tarot Pendant, Enamel Art Deco Initial Pendant", SITE + "/collections/talismans-medallions"),
    "w3-hearts": ("anim-w3-hearts.gif", "Radiant Sunburst Heart, Hand &amp; Footprint Heart", SITE + "/collections/medium-charms-1"),
}

def is_anim(n):
    return isinstance(n, str) and n in ANIM

def short_name(title):
    """Site titles lead with the metal; the letters name the piece."""
    t = re.sub(r"^(The )?(Solid )?(1[048]k )?(Solid )?(Italian )?(Gold )?(And |& )?", "", title, flags=re.I).strip()
    return t[:1].upper() + t[1:] if t else title

def site_piece(code):
    """A piece from assets/products/ by its code: the tile is copied into assets/images/ for the letters."""
    m = re.fullmatch(r"([A-Za-z]+)0*(\d+)", code.strip())
    assert m and f"{m[1].upper()}{int(m[2]):03d}" in SITE_SET, f"{code}: no such code in products.html"
    r = SITE_SET[f"{m[1].upper()}{int(m[2]):03d}"]
    img = f"site-{r['code']}.jpg"
    dst = os.path.join(ROOT, "assets", "images", img)
    if not os.path.exists(dst):
        shutil.copyfile(os.path.join(ROOT, "assets", "products", r["file"]), dst)
    return {"name": short_name(r["title"]), "url": r["url"], "img": img}

def piece(n):
    """n = catalog number or site code (R012), or (number or code, display name) to rename a piece in one letter."""
    if isinstance(n, tuple):
        d = dict(piece(n[0])); d["name"] = n[1]
        if len(n) > 2:  # (code, name, link): the piece's picture leading somewhere else, e.g. a collection
            d["url"] = n[2]
        return d
    if isinstance(n, str) and not is_anim(n):
        return site_piece(n)
    if isinstance(n, str):   # animated cell: named after the kind of piece it cycles through
        src, alt, url = ANIM[n]
        return {"name": alt, "url": url, "img": src}
    return P[n]

def pimg(n, w):
    if is_anim(n):
        src, alt, url = ANIM[n]
        return f'<a href="{url}" target="_blank" style="display:block; text-decoration:none;"><img src="{IMG}{src}" width="{w}" height="{w}" alt="{alt}" style="display:block; width:100%; max-width:{w}px; height:auto; border:0; background-color:#E9EDF1; color:{SOFT}; font-family:{SANS}; font-size:11px;"></a>'
    pr = piece(n)
    return f'<a href="{pr["url"]}" target="_blank" style="display:block; text-decoration:none;"><img src="{IMG}{pr["img"]}" width="{w}" height="{w}" alt="{pr["name"]}" style="display:block; width:100%; max-width:{w}px; height:auto; border:0; background-color:#E9EDF1; color:{SOFT}; font-family:{SANS}; font-size:11px;"></a>'

def fimg(src, w, alt, href=SHOP):
    return f'<a href="{href}" target="_blank" style="display:block; text-decoration:none;"><img src="{IMG}{src}" width="{w}" height="{w}" alt="{alt}" style="display:block; width:100%; max-width:{w}px; height:auto; border:0; background-color:#E9EDF1; color:{SOFT}; font-family:{SANS}; font-size:11px;"></a>'

def collage(name, small_pair, feature, row, feature_side="right"):
    """Collage: two small pieces stacked + one large photo, then a row of three pieces.
    small_pair / row: product numbers from blocks/catalog.md; feature: (image, alt, link)."""
    a, b = small_pair
    side = f"""<td width="33.33%" valign="top" style="padding:4px;">{pimg(a, 172)}</td>""", None
    left_stack = f"""                    <td width="33.33%" valign="top" style="padding:0;">
                      <table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0">
                        <tr><td style="padding:4px;">{pimg(a, 172)}</td></tr>
                        <tr><td style="padding:4px;">{pimg(b, 172)}</td></tr>
                      </table>
                    </td>
"""
    big = f"""                    <td width="66.67%" valign="top" style="padding:4px;">{fimg(feature[0], 352, feature[1], feature[2])}</td>
"""
    top = left_stack + big if feature_side == "right" else big + left_stack
    cells = "".join(f"""                    <td width="33.33%" valign="top" style="padding:4px;">{pimg(n, 172)}</td>
""" for n in row)
    return f"""
          <!-- ═══════════ BLOCK: {name} · collage ═══════════
               Pieces link to their product pages. To swap a piece, change the product image
               (assets/images/product-NN.jpg), its alt and its link (all 32 in blocks/catalog.md).
               anim-*.gif cells cross-fade between several pieces (Outlook for Windows shows the first). -->
          <tr>
            <td class="pxs" align="center" style="padding:0 26px 26px;">
              <table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0">
                <tr>
{top}                </tr>
              </table>
              <table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0">
                <tr>
{cells}                </tr>
              </table>
            </td>
          </tr>
"""

def checker(name, ids, captions=None):
    """Alternating rows: piece photo on one side, its name on the other (K2 layout); optional gold line under the name."""
    assert not any(is_anim(i) for i in ids), f"{name}: named rows need named pieces"
    rows = ""
    for i, n in enumerate(ids):
        pr = piece(n)
        img = f"""                    <td width="50%" valign="middle" style="padding:0;">{pimg(n, 270)}</td>
"""
        txt = f"""                    <td class="ptext" width="50%" valign="middle" align="center" style="padding:10px 18px;">
                      <p class="display pname" style="margin:0 0 {6 if captions else 12}px; font-family:{DISPLAY}; font-size:22px; line-height:25px; color:{INK};"><a href="{pr['url']}" target="_blank" style="color:{INK}; text-decoration:none;">{pr['name']}</a></p>
                      {f'<p class="display tcap" style="margin:0 0 14px; font-family:{DISPLAY}; font-size:16px; line-height:19px; font-style:italic; color:{GOLD};">{captions[i]}</p>' if captions else ''}
                      <p class="sans t-sm" style="margin:0; font-family:{SANS}; font-size:10px; line-height:14px; letter-spacing:2.5px; text-transform:uppercase;"><a href="{pr['url']}" target="_blank" style="color:{INK}; text-decoration:none; border-bottom:1px solid {GOLD}; padding-bottom:2px;">View piece</a></p>
                    </td>
"""
        rows += "                <tr>\n" + (img + txt if i % 2 == 0 else txt + img) + "                </tr>\n"
    return f"""
          <!-- ═══════════ BLOCK: {name} · pieces with names ═══════════
               Each row: photo + name, sides alternate. Add or delete whole <tr> rows. -->
          <tr>
            <td class="pxs" align="center" style="padding:0 30px 30px;">
              <table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0">
{rows}              </table>
            </td>
          </tr>
"""

def mosaic(name, big, smalls, caption="", side="left", pad="0 26px 26px"):
    """One piece large with its line, two smaller pieces stacked beside it. Mirror it with side="right"
    for the next pair, so the eye zigzags down the letter."""
    pr = piece(big)
    name_p = lambda q, size, mt: (f'<p class="sans tname" style="margin:{mt}px 0 0; font-family:{SANS}; font-size:{size}px; line-height:{size + 5}px; '
                                  f'font-weight:400; color:{INK};"><a href="{q["url"]}" target="_blank" style="color:{INK}; text-decoration:none;">{q["name"]}</a></p>')
    big_td = (f'<td class="mz-big" width="64%" valign="top" align="center" style="padding:0 {7 if side == "left" else 0}px 0 {0 if side == "left" else 7}px;">'
              f'{pimg(big, 344)}{name_p(pr, 15, 12)}'
              + (f'<p class="display tcap" style="margin:0; font-family:{DISPLAY}; font-size:16px; line-height:19px; font-style:italic; color:{GOLD};">{caption}</p>' if caption else "")
              + f'<p class="sans t-sm" style="margin:10px 0 0; font-family:{SANS}; font-size:10px; line-height:14px; letter-spacing:2.5px; text-transform:uppercase;">'
                f'<a href="{pr["url"]}" target="_blank" style="color:{INK}; text-decoration:none; border-bottom:1px solid {GOLD}; padding-bottom:2px;">View piece</a></p></td>')
    small_cells = "".join(
        f'<tr><td valign="top" align="center" style="padding:{0 if k == 0 else 14}px 0 0;">{pimg(n, 176)}{name_p(piece(n), 13, 8)}</td></tr>'
        for k, n in enumerate(smalls))
    small_td = (f'<td class="mz-small" width="36%" valign="top" style="padding:0 {0 if side == "left" else 7}px 0 {7 if side == "left" else 0}px;">'
                f'<table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0">{small_cells}</table></td>')
    cells = big_td + small_td if side == "left" else small_td + big_td
    return f"""
          <!-- ═══════════ BLOCK: {name} · one large piece, two smaller beside it ═══════════ -->
          <tr>
            <td class="pxs" align="center" style="padding:{pad};">
              <table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0">
                <tr>{cells}</tr>
              </table>
            </td>
          </tr>
"""

def row3(name, ids):
    cells = ""
    for n in ids:
        pr = piece(n)
        cells += f"""                    <td width="33.33%" valign="top" align="center" style="padding:4px 4px 0;">
                      {pimg(n, 172)}
                      <p class="sans tname" style="margin:10px 0 0; font-family:{SANS}; font-size:13px; line-height:18px; font-weight:400; color:{INK};"><a href="{pr['url']}" target="_blank" style="color:{INK}; text-decoration:none;">{pr['name']}</a></p>
                    </td>
"""
    return f"""
          <!-- ═══════════ BLOCK: {name} · three pieces with names ═══════════ -->
          <tr>
            <td class="pxs" align="center" style="padding:0 26px 30px;">
              <table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0">
                <tr>
{cells}                </tr>
              </table>
            </td>
          </tr>
"""

def night(name, inner, pad="40px 56px 46px", sun=True):
    return block(name + " (night band)", (star(mb=18, color=GOLD_L) if sun else "") + inner, pad=pad, bg=NIGHT)

def vault_key():
    """15% welcome code. In Klaviyo create a coupon named VAULT15: unique codes, single use, 30 days,
    does not combine with sale prices. Never type a code by hand."""
    return night("YOUR KEY · VAULT15 unique coupon",
        eyebrow("Your key", mb=10, color=GOLD_L)
        + h1("15% off your first purchase", mb=22, color=IVORY, size_=32)
        + f"""              <table role="presentation" cellpadding="0" cellspacing="0" border="0" align="center" style="margin:0 auto 18px;">
                <tr><td align="center" style="border:1px solid {GOLD_L}; padding:14px 30px;">
                  <p class="sans" style="margin:0; font-family:{SANS}; font-size:18px; line-height:22px; letter-spacing:5px; color:{IVORY};">{{% coupon_code 'VAULT15' %}}</p>
                </td></tr>
              </table>
"""
        + p("Use it once, within 30 days. It does not combine with sale prices.", mb=22, color=NDIM, size_=13, lh=21)
        + night_list([
            ("First looks at every new collection", ""),
            ("First word on private and flash sales", ""),
            ("A private invitation to design a piece with me", ""),
          ], numerals=["i", "ii", "iii"]))

WELCOME_CODE = "WELCOME7H20"  # one fixed Shopify code for every new subscriber: 20% off the first order (Sally, Dec 13; was WELCOME7H15 at 15%)
WELCOME_OLD = "WELCOME7H15"   # what the first 13 subscribers got in W1 before Dec 13; Sally keeps it working
WELCOME_LINK = SITE + "/discount/" + WELCOME_CODE + "?redirect=/collections"

def welcome_key(eyebrow_text="Your key", was=None, note=None):
    """20% welcome code in the dark band: the code is a link that opens the site with it applied.
    was: the old percentage, struck through before the new one (the upgrade letter)."""
    pct = (f'<span style="color:{NDIM}; text-decoration:line-through;">{was}</span>&nbsp; ' if was else "") + "20% off your first purchase"
    return night("YOUR KEY · " + WELCOME_CODE,
        eyebrow(eyebrow_text, mb=10, color=GOLD_L)
        + h1(pct, mb=20, color=IVORY, size_=32)
        + f"""              <table role="presentation" cellpadding="0" cellspacing="0" border="0" align="center" style="margin:0 auto 12px;">
                <tr><td align="center" style="border:1px dashed {GOLD_L}; padding:13px 28px;"><a href="{WELCOME_LINK}" target="_blank" style="font-family:{SANS}; font-size:20px; line-height:24px; font-weight:500; letter-spacing:5px; color:{IVORY}; text-decoration:none;">{WELCOME_CODE}</a></td></tr>
              </table>
"""
        + p(note or "Tap the code to shop with it applied, or enter it at checkout. Use it once; it doesn&rsquo;t combine with other offers.", mb=22, color=NDIM, size_=12, lh=18)
        + night_list([
            ("First looks at every new collection", ""),
            ("First word on private and flash sales", ""),
            ("A private invitation to design a piece with me", ""),
          ], numerals=["i", "ii", "iii"]), pad="34px 56px 40px")

def night_list(items, numerals=None):
    rows = ""
    for i, (t, d) in enumerate(items):
        top = f"border-top:1px solid #26302B; " if i == 0 else ""
        mark = (f'<p class="display" style="margin:0; font-family:{DISPLAY}; font-size:21px; line-height:26px; color:{GOLD_L};">{numerals[i]}</p>'
                if numerals else dot(True))
        rows += f"""                <tr>
                  <td width="30" valign="top" style="{top}border-bottom:1px solid #26302B; padding:14px 0;">{mark}</td>
                  <td valign="top" style="{top}border-bottom:1px solid #26302B; padding:14px 0;">
                    <p class="display" style="margin:0 0 2px; font-family:{DISPLAY}; font-size:23px; line-height:26px; color:{IVORY};">{t}</p>
                    {f'<p class="sans" style="margin:0; font-family:{SANS}; font-size:14px; line-height:22px; font-weight:400; color:{NDIM};">{d}</p>' if d else ''}
                  </td>
                </tr>
"""
    return f"""              <table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0" style="text-align:left;">
{rows}              </table>
"""

def light_list(items):
    rows = ""
    for i, (t, d) in enumerate(items):
        top = f"border-top:1px solid {LINE}; " if i == 0 else ""
        rows += f"""                <tr>
                  <td width="30" valign="top" style="{top}border-bottom:1px solid {LINE}; padding:14px 0;">{dot()}</td>
                  <td valign="top" style="{top}border-bottom:1px solid {LINE}; padding:14px 0;">
                    <p class="display" style="margin:0 0 2px; font-family:{DISPLAY}; font-size:23px; line-height:26px; color:{INK};">{t}</p>
                    <p class="sans" style="margin:0; font-family:{SANS}; font-size:14px; line-height:22px; font-weight:400; color:{BODY};">{d}</p>
                  </td>
                </tr>
"""
    return f"""              <table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0" style="text-align:left;">
{rows}              </table>
"""

# Charms are the heart of the business, so each charm collection of the site gets its own link. Sally's ten:
# the site's collections without Chains, Children's edit, the tennis necklaces, Bespoke bridal, Hardware,
# Rondelles and Art Deco. An odd tile out spans its row.
CHARM_CATS = [("Amulets &amp; talismans", SITE + "/collections/talismans-medallions"),
              ("Large charms", SITE + "/collections/large-charms"), ("Medium charms", SITE + "/collections/medium-charms-1"),
              ("Small charms", SITE + "/collections/small-charms"), ("Mini charms", SITE + "/collections/mini-charms")]
OTHER_CATS = [("Necklaces", SITE + "/collections/necklaces"), ("Rings", SITE + "/collections/rings"), ("Earrings", SITE + "/collections/earrings"),
              ("Bracelets", SITE + "/collections/bracelets"), ("Personalized", SITE + "/collections/personalized-jewelry")]
CATS_DEFAULT = CATS = CHARM_CATS + OTHER_CATS

def find_your_piece(title="Find your piece", cats=None):
    CATS = cats or CATS_DEFAULT
    cell = lambda t, u, span=1: f"""<td width="{50 * span}%"{' colspan="2"' if span > 1 else ''} style="padding:4px;"><table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0"><tr><td align="center" style="border:1px solid {GREEN}; padding:13px 6px;"><a class="sans t-sm" href="{u}" target="_blank" style="font-family:{SANS}; font-size:11px; line-height:14px; letter-spacing:2px; text-transform:uppercase; color:{GREEN}; text-decoration:none;">{t}</a></td></tr></table></td>"""
    rows = "".join(f"""                <tr>{cell(*CATS[i])}{cell(*CATS[i + 1])}</tr>
""" for i in range(0, len(CATS) - 1, 2))
    if len(CATS) % 2:  # an odd tile out spans the whole row
        rows += f"""                <tr>{cell(*CATS[-1], span=2)}</tr>
"""
    return block("FIND YOUR PIECE · categories", f"""              <p class="display" style="margin:0 0 14px; font-family:{DISPLAY}; font-size:26px; line-height:30px; color:{GREEN};">{title}</p>
              <table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0">
{rows}              </table>
""", pad="4px 36px 30px", cls="pxs")

def cat_line():
    """An accent band before the footer: the charm collections on one line, the rest on the next."""
    short = {"Amulets &amp; talismans": "Amulets"}
    link = lambda t, u: f'<a href="{u}" target="_blank" style="color:{INK}; text-decoration:none;">{short.get(t, t.replace(" charms", ""))}</a>'
    sep = f' <span style="color:{GOLD};">&middot;</span> '
    style = f"font-family:{SANS}; font-size:10px; line-height:16px; letter-spacing:1.2px; text-transform:uppercase; color:{INK};"
    charms = sep.join(link(t, u) for t, u in CHARM_CATS)
    rest = sep.join(link(t, u) for t, u in OTHER_CATS)
    return f"""
          <!-- ═══════════ BLOCK: CATEGORY BAND · charms by collection, then the rest ═══════════ -->
          <tr>
            <td class="pxs" align="center" bgcolor="#EEF1EA" style="padding:18px 16px 20px; background-color:#EEF1EA; border-top:1px solid #DCE3D6;">
              <p class="display" style="margin:0 0 10px; font-family:{DISPLAY}; font-size:19px; line-height:22px; font-style:italic; color:{GREEN};">Find your piece</p>
              <p class="sans cats" style="margin:0 0 5px; {style}"><span style="color:{GREEN}; font-weight:500; letter-spacing:1.6px;">Charms</span>&nbsp;&nbsp;{charms}</p>
              <p class="sans cats" style="margin:0; {style}">{rest}</p>
            </td>
          </tr>
"""

def footer(reason, fine=""):
    return f"""
          <!-- ═══════════ BLOCK: FOOTER (CASL: sender name, mailing address, contact, unsubscribe. The address is written here, not taken from Klaviyo settings, which hold Sally's home address) ═══════════ -->
          <tr>
            <td bgcolor="{BAR}" style="padding:16px 24px; background-color:{BAR};">
              <table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0">
                <tr>
                  <td class="sans t-sm" align="left" style="font-family:{SANS}; font-size:11px; line-height:14px; letter-spacing:2px; text-transform:uppercase;"><a href="{SITE}" target="_blank" style="color:#F7F5F1; text-decoration:none;">7thandhilljewelry.ca</a></td>
                  <td class="sans t-sm" align="right" style="font-family:{SANS}; font-size:11px; line-height:14px; letter-spacing:2px; text-transform:uppercase;"><a href="{IG}" target="_blank" style="color:#F7F5F1; text-decoration:none;">Instagram</a></td>
                </tr>
              </table>
            </td>
          </tr>
          <tr>
            <td class="px" align="center" style="padding:24px 40px 30px;">
              <img src="{IMG}sunburst-gold.png" width="56" height="28" alt="" style="display:block; width:56px; height:28px; margin:0 auto 12px; border:0;">
              <p class="display" style="margin:0 0 10px; font-family:{DISPLAY}; font-size:15px; line-height:20px; font-weight:400; letter-spacing:1.5px; text-transform:uppercase; color:{GREEN};">Modern Heirlooms.<br>Timeless Classics.</p>
              {f'<p class="sans" style="margin:0 0 10px; font-family:{SANS}; font-size:12px; line-height:18px; font-weight:500; color:{INK};">{fine}</p>' if fine else ''}
              <p class="sans" style="margin:0 0 10px; font-family:{SANS}; font-size:12px; line-height:18px; font-weight:400;"><a href="mailto:hello@7thandhilljewelry.ca" style="color:{INK}; text-decoration:none;">hello@7thandhilljewelry.ca</a></p>
              <p class="sans legal" style="margin:0; font-family:{SANS}; font-size:11px; line-height:17px; font-weight:400; color:#9A958B;">
                7th &amp; Hill Jewelry &middot; Toronto, ON M4N 3N1, Canada<br>
                {reason}<br>
                {{% unsubscribe %}} &nbsp;&middot;&nbsp; {{% manage_preferences %}}
              </p>
            </td>
          </tr>
"""

CODE = "HOLIDAY20"                     # Black Friday code, typed at checkout (Shopify)
EXCLUDE = "Some exclusions may apply."  # Sally: tennis necklaces and She Served, She Matters are not in the sale
SUB = "You're receiving this because you subscribed at 7thandhilljewelry.ca or shopped with us."
VAULT = "You're receiving this because you joined the 7H Vault at 7thandhilljewelry.ca."
SALT_REASON = "You're receiving this as a former SALT. Fine Jewelry client of Sally's."

FROM = "Sally at 7th & Hill <hello@7thandhilljewelry.ca> · replies to hello@7thandhilljewelry.ca"
GROUPS = {"flow": "Flows · automatic, always on",
          "salt": "SALT list · sent from Fri, Oct 30",
          "camp": "Campaigns · by date"}
READY, DRAFT = "Ready", "Ready"
WRITTEN = []

def no_widows(html):
    """Keep the last two words of every paragraph together, so no line ends on a single word.
    Text with Klaviyo tags ({% %}, {{ }}) is left alone."""
    def fix(m):
        text = m.group(2)
        if "{" in text or "}" in text or len(text.split()) < 4:
            return m.group(0)
        head, sep, tail = text.rstrip().rpartition(" ")
        return m.group(1) + head + "&nbsp;" + tail + text[len(text.rstrip()):] + m.group(3)
    html = re.sub(r"(>)([^<>]*\S\s+\S+[^<>]*)(</(?:p|a|span|h1)>)", fix, html)
    # the brand name never breaks across lines
    return re.sub(r">[^<>]*<", lambda m: re.sub(r"7th (&amp;|&) Hill", r"7th&nbsp;\1&nbsp;Hill", m.group(0)), html)

def doc(fname, *, code, flow, pos, when, card, label=None, title, subject, preheader, body, status=READY,
        reason=SUB, logic=(), notes=(), page=False, subject_b=None, fine=""):
    """Write one letter. The comment header is what the preview reads: stage, card label, status, logic."""
    group = GROUPS[fname.split("-", 1)[0]]
    lines = [f"  {group} · {flow} · {code} ({pos}) · {when}",
             f"  Card: {label or code + ' · ' + card}",
             f"  Status: {status}",
             f"  Subject: {subject}",
             *([f"  Subject B (A/B test): {subject_b}"] if subject_b else []),
             f"  Preheader: {preheader}",
             f"  From: {FROM}"]
    lines += [f"  Logic: {l}" for l in logic]
    lines += [f"  Note: {n}" for n in notes]
    lines += ["  Images use relative paths (../assets/images/) for local preview.",
              f"  Ready-to-paste copy with hosted images: klaviyo/{fname}"]
    top = "<!--\n" + "\n".join(lines) + "\n-->\n"
    html = top + (body if page else HEAD.replace("@@TITLE@@", title) + open_body(title, preheader) + topbar() + body + footer(reason, fine) + CLOSE_BODY)
    html = no_widows(html)
    with open(os.path.join(ROOT, "templates", fname), "w") as fh:
        fh.write(html)
    WRITTEN.append(fname)

FN = "{{ first_name|default:'' }}"
def greet(yes, no):
    return f"{{% if first_name %}}{yes}{{% else %}}{no}{{% endif %}}"


def masthead(issue, theme):
    """Series masthead: the same in every issue so readers recognise it at a glance.
    Issue number and theme live in the subject line only."""
    return block("MASTHEAD · Sally's edit",
        h1("Sally&rsquo;s Edit", mb=16, size_=43)
        + goldline(mb=0), pad="26px 40px 26px")

def sally_note(text, after=""):
    """Sally's short note with her round portrait; signed in the headline font."""
    return block("SALLY'S NOTE · 2 to 3 sentences, in Sally's voice", f"""              <table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0">
                <tr>
                  <td width="72" valign="top" style="padding:2px 16px 0 0;"><img src="{IMG}sally-avatar.png" width="56" height="56" alt="Sally Brooks" style="display:block; width:56px; height:56px; border:0;"></td>
                  <td valign="top" style="text-align:left;">
                    <p class="sans" style="margin:0 0 10px; font-family:{SANS}; font-size:15px; line-height:26px; font-weight:400; color:{BODY};">{text}</p>
                    <p class="display" style="margin:0; font-family:{DISPLAY}; font-size:24px; line-height:26px; color:{INK};">Sally</p>
                    {f'<p class="display" style="margin:12px 0 0; font-family:{DISPLAY}; font-size:17px; line-height:22px; font-style:italic; color:{GOLD};">{after}</p>' if after else ''}
                  </td>
                </tr>
              </table>
""", pad="28px 56px 34px")


# ───────── more shared blocks
VAULT_PAGE = SITE + "/pages/7h-vault"
MAIL = "mailto:hello@7thandhilljewelry.ca"
CHECKOUT = "{{ event.extra.checkout_url|default:'https://www.7thandhilljewelry.ca/cart' }}"   # Started Checkout (Shopify)
CART_URL = "{{ event.CheckoutURL|default:'https://www.7thandhilljewelry.ca/cart' }}"          # Added to Cart

def utm(url, campaign, content):
    return f"{url}?utm_source=klaviyo&amp;utm_medium=email&amp;utm_campaign={campaign}&amp;utm_content={content}"

def logo_header():
    return f"""
          <!-- ═══════════ BLOCK: SEAL · for letters that open without a photo ═══════════ -->
          <tr>
            <td align="center" style="padding:30px 24px 6px;">
              <a href="{SITE}" target="_blank" style="display:inline-block; text-decoration:none;"><img src="{IMG}seal.png" width="78" height="78" alt="7th &amp; Hill Jewelry" style="display:block; width:78px; height:78px; border:0; margin:0 auto;"></a>
            </td>
          </tr>
"""

# Three voices, so the eye knows what it reads: gold capitals = the section, Cormorant = the headline,
# Cormorant italic, small and soft = what the photo shows.
def caption(text, pad="12px 40px 0"):
    return block("CAPTION", f"""              <p class="display" style="margin:0; font-family:{DISPLAY}; font-size:17px; line-height:22px; font-style:italic; color:#77726A;">{text}</p>
""", pad=pad)

def heading(eyebrow_text, title=None, pad="6px 40px 20px"):
    inner = eyebrow(eyebrow_text, mb=6 if title else 0)
    if title:
        inner += h1(title, mb=0, size_=28)
    return block("HEADING", inner, pad=pad)

def tagline(pad="6px 40px 20px", color=GREEN):
    """The brand line in Cormorant capitals on two lines, as on Sally's brand font sheet."""
    return block("TAGLINE", f"""              <p class="display" style="margin:0; font-family:{DISPLAY}; font-size:17px; line-height:23px; font-weight:400; letter-spacing:1.5px; text-transform:uppercase; color:{color};">Modern Heirlooms.<br>Timeless Classics.</p>
""", pad=pad)

def letter(paras, pad="6px 48px 30px", sign=True, ps=None, bg=None):
    """Sally's words beside her round portrait, signed, like her notes in Sally's edit."""
    body = "".join(f'<p class="sans" style="margin:0 0 14px; font-family:{SANS}; font-size:15px; line-height:26px; font-weight:400; color:{BODY};">{t}</p>' for t in paras)
    if sign:
        body += (f'<p class="display" style="margin:4px 0 0; font-family:{DISPLAY}; font-size:28px; line-height:30px; color:{INK};">Sally</p>'
                 f'<p class="sans t-sm" style="margin:2px 0 0; font-family:{SANS}; font-size:10px; line-height:15px; letter-spacing:1.2px; text-transform:uppercase; color:{SOFT};">Sally Brooks &middot; Founder &amp; designer</p>')
    if ps:
        body += f'<p class="sans" style="margin:16px 0 0; font-family:{SANS}; font-size:14px; line-height:23px; font-weight:400; color:{BODY};"><span style="font-weight:400; color:{INK};">P.S.</span> {ps}</p>'
    return block("LETTER · Sally's words", f"""              <table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0">
                <tr>
                  <td width="72" valign="top" style="padding:4px 16px 0 0;"><img src="{IMG}sally-avatar.png" width="56" height="56" alt="Sally Brooks" style="display:block; width:56px; height:56px; border:0;"></td>
                  <td valign="top" style="text-align:left;">{body}</td>
                </tr>
              </table>
""", pad=pad, align="left", bg=bg)

def sign_off(close, role, ps_text, code=None, pad="0 48px 34px"):
    """Closing line, signature and P.S. under the letter, lined up with the letter's text."""
    box = (f'<table role="presentation" cellpadding="0" cellspacing="0" border="0" style="margin:12px 0 0;"><tr>'
           f'<td align="center" style="border:1px solid {GOLD}; padding:11px 22px;"><p class="sans" style="margin:0; font-family:{SANS}; '
           f'font-size:16px; line-height:20px; letter-spacing:4px; color:{INK};">{code}</p></td></tr></table>') if code else ""
    body = (f'<p class="sans" style="margin:0; font-family:{SANS}; font-size:15px; line-height:26px; font-weight:400; color:{BODY};">{close}</p>'
            f'<p class="display" style="margin:2px 0 0; font-family:{DISPLAY}; font-size:28px; line-height:30px; color:{INK};">Sally</p>'
            f'<p class="sans t-sm" style="margin:2px 0 0; font-family:{SANS}; font-size:10px; line-height:15px; letter-spacing:1.2px; text-transform:uppercase; color:{SOFT};">{role}</p>'
            f'<p class="sans" style="margin:18px 0 0; font-family:{SANS}; font-size:14px; line-height:23px; font-weight:400; color:{BODY};"><span style="color:{INK};">P.S.</span> {ps_text}</p>'
            + box)
    return block("SIGN-OFF · Sally", f"""              <table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0">
                <tr>
                  <td class="avcol" width="72" style="padding:0 16px 0 0;">&nbsp;</td>
                  <td valign="top" style="text-align:left;">{body}</td>
                </tr>
              </table>
""", pad=pad, align="left")

def facts_band(rows):
    """Facts in the dark band, as in the approved letters (title on top, line under it)."""
    return night("FACTS", night_list(rows), pad="34px 56px 40px")

def signature(align="left", pad="0 56px 28px", bg=None):
    return block("SIGNATURE · Sally", f"""              <p class="display" style="margin:0; font-family:{DISPLAY}; font-size:35px; line-height:38px; color:{INK}; text-align:{align};">Sally</p>
              <p class="sans t-sm" style="margin:2px 0 0; font-family:{SANS}; font-size:10px; line-height:15px; letter-spacing:1.2px; text-transform:uppercase; color:{SOFT}; text-align:{align};">Sally Brooks &middot; Founder &amp; designer</p>
""", pad=pad, align=align, bg=bg)

def line(text, pad="0 56px 24px", size_=15, color=BODY):
    """One short paragraph; small notes get a tighter line height so the lines stay together."""
    return block("LINE", p(text, mb=0, size_=size_, color=color, lh=26 if size_ >= 15 else round(size_ * 1.55)), pad=pad)

def facts(name, rows, pad="0 48px 32px"):
    trs = ""
    for i, (k, v) in enumerate(rows):
        top = f"border-top:1px solid {LINE}; " if i == 0 else ""
        trs += f"""                <tr>
                  <td width="30%" valign="top" style="{top}border-bottom:1px solid {LINE}; padding:14px 12px 14px 0;"><p class="sans" style="margin:0; font-family:{SANS}; font-size:11px; line-height:22px; letter-spacing:2px; text-transform:uppercase; color:{GOLD};">{k}</p></td>
                  <td valign="top" style="{top}border-bottom:1px solid {LINE}; padding:14px 0;"><p class="sans" style="margin:0; font-family:{SANS}; font-size:14px; line-height:22px; font-weight:400; color:{BODY};">{v}</p></td>
                </tr>
"""
    return block(name + " · facts", f"""              <table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0" style="text-align:left;">
{trs}              </table>
""", pad=pad)

def grid(name, items, cols=3, captions=None):
    """Pieces in rows of 2 or 3, name under each (and an optional line, e.g. who it is for).
    Every card shows a real piece name, so animated cells belong in collages, not here."""
    assert not any(is_anim(i) for i in items), f"{name}: grid cards need named pieces"
    w, pct = (172, "33.33%") if cols == 3 else (262, "50%")
    rows = ""
    for r in range(0, len(items), cols):
        cells = ""
        for k in range(r, min(r + cols, len(items))):
            pr = piece(items[k])
            cap = (f'<p class="display tcap" style="margin:0; font-family:{DISPLAY}; font-size:15px; line-height:17px; font-style:italic; font-weight:400; color:{GOLD};">{captions[k]}</p>'
                   if captions else "")
            cells += f"""                    <td width="{pct}" valign="top" align="center" style="padding:4px 7px 20px;">
                      {pimg(items[k], w)}
                      <p class="sans tname" style="margin:10px 0 0; font-family:{SANS}; font-size:13px; line-height:18px; font-weight:400; color:{INK};"><a href="{pr['url']}" target="_blank" style="color:{INK}; text-decoration:none;">{pr['name']}</a></p>
                      {cap}
                    </td>
"""
        rows += f"                <tr>\n{cells}                </tr>\n"
    return f"""
          <!-- ═══════════ BLOCK: {name} · grid of pieces (numbers in blocks/catalog.md) ═══════════ -->
          <tr>
            <td class="pxs" align="center" style="padding:0 26px 14px;">
              <table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0">
{rows}              </table>
            </td>
          </tr>
"""

def wish_grid(name, items, pad="0 30px 14px"):
    """Two columns of pieces chosen by what they wish for: the wish in gold capitals above the photo,
    the piece's name under it and one quiet line on what it means. items: (code, wish, name, meaning)."""
    rows = ""
    for r in range(0, len(items), 2):
        cells = ""
        for code, wish_, name_, meaning in items[r:r + 2]:
            pr = piece((code, name_))
            cells += f"""                    <td class="wish" width="50%" valign="top" align="center" style="padding:0 8px 30px;">
                      <p class="sans" style="margin:0 0 10px; font-family:{SANS}; font-size:11px; line-height:14px; letter-spacing:3px; text-transform:uppercase; color:{GOLD};">{wish_}</p>
                      {pimg((code, name_), 262)}
                      <p class="display pname" style="margin:12px 0 4px; font-family:{DISPLAY}; font-size:21px; line-height:24px; color:{INK};"><a href="{pr['url']}" target="_blank" style="color:{INK}; text-decoration:none;">{name_}</a></p>
                      <p class="display" style="margin:0; font-family:{DISPLAY}; font-size:16px; line-height:20px; font-style:italic; color:#77726A;">{meaning}</p>
                    </td>
"""
        rows += f"                <tr>\n{cells}                </tr>\n"
    return f"""
          <!-- ═══════════ BLOCK: {name} · two columns: the wish, the piece, what it means ═══════════ -->
          <tr>
            <td class="pxs" align="center" style="padding:{pad};">
              <table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0">
{rows}              </table>
            </td>
          </tr>
"""

def picture(name, src, w, h, alt, cap=None, pad="0 64px 30px"):
    c = (f'\n              <p class="display" style="margin:12px 0 0; font-family:{DISPLAY}; font-size:17px; line-height:22px; font-style:italic; color:#77726A;">{cap}</p>'
         if cap else "")
    return block(name, f"""              <img src="{IMG}{src}" width="{w}" height="{h}" alt="{alt}" style="display:block; width:100%; max-width:{w}px; height:auto; margin:0 auto; border:0; background-color:#E9EDF1;">{c}
""", pad=pad)

def trust_strip(items=(("Solid gold", "Never tarnishes"), ("Book box", "Ready to give"), ("Duties", "Covered worldwide"))):
    return night("TRUST STRIP", f"""              <table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0">
                <tr>
""" + "".join(f"""                  <td width="33%" align="center" valign="top" style="{'border-left:1px solid #26302B; ' if i else ''}padding:2px 6px;">
                    <p class="display tname" style="margin:0 0 4px; font-family:{DISPLAY}; font-size:19px; line-height:22px; color:{IVORY};">{a}</p>
                    <p class="sans t-sm" style="margin:0; font-family:{SANS}; font-size:9px; line-height:13px; letter-spacing:2px; text-transform:uppercase; color:{GOLD_L};">{b}</p>
                  </td>
""" for i, (a, b) in enumerate(items)) + """                </tr>
              </table>
""", pad="28px 30px 28px", sun=False)

def dyn_cart():
    return f"""
          <!-- ═══════════ BLOCK: BAG · Klaviyo dynamic block (Shopify "Added to Cart" event) ═══════════
               Lists the pieces in the bag from event.Items (ProductName, ImageURL, ProductURL).
               Check it in Klaviyo with Preview & test on a real profile before going live. -->
          <tr>
            <td class="px" align="center" style="padding:0 64px 28px;">
              <table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0">
              {{% for item in event.Items %}}
                <tr>
                  <td width="120" valign="middle" style="padding:10px 16px 10px 0; border-bottom:1px solid {LINE};"><a href="{{{{ item.ProductURL }}}}" target="_blank" style="text-decoration:none;"><img src="{{{{ item.ImageURL }}}}" width="104" height="104" alt="{{{{ item.ProductName }}}}" style="display:block; width:104px; height:104px; border:0; background-color:#E9EDF1;"></a></td>
                  <td valign="middle" style="padding:10px 0; border-bottom:1px solid {LINE}; text-align:left;"><p class="display" style="margin:0; font-family:{DISPLAY}; font-size:22px; line-height:25px; color:{INK};"><a href="{{{{ item.ProductURL }}}}" target="_blank" style="color:{INK}; text-decoration:none;">{{{{ item.ProductName }}}}</a></p></td>
                </tr>
              {{% endfor %}}
              </table>
            </td>
          </tr>
"""

def dyn_viewed():
    return f"""
          <!-- ═══════════ BLOCK: VIEWED PIECE · Klaviyo dynamic block (Shopify "Viewed Product" event) ═══════════
               Uses event.ProductName, event.ImageURL and event.URL. No copy about the piece itself. -->
          <tr>
            <td class="px" align="center" style="padding:0 64px 26px;">
              <a href="{{{{ event.URL }}}}" target="_blank" style="display:block; text-decoration:none;"><img src="{{{{ event.ImageURL }}}}" width="300" height="300" alt="{{{{ event.ProductName }}}}" style="display:block; width:100%; max-width:300px; height:auto; margin:0 auto; border:0; background-color:#E9EDF1;"></a>
              <p class="display" style="margin:16px 0 0; font-family:{DISPLAY}; font-size:26px; line-height:30px; color:{INK};"><a href="{{{{ event.URL }}}}" target="_blank" style="color:{INK}; text-decoration:none;">{{{{ event.ProductName }}}}</a></p>
            </td>
          </tr>
"""

FACT_GOLD = "Solid gold. It never tarnishes."
FACT_TIMING = "In stock ships in 1 to 2 business days.<br>7th &amp; Hill Exclusives: 2 to 4 weeks.<br>Curated designs: 6 to 8 weeks."
FACT_DELIVERY = "Worldwide shipping. Taxes and duties are covered."
FACT_CARE = f'Four simple habits, on our <a href="{CARE}" target="_blank" style="color:{GOLD_L}; text-decoration:underline;">Jewelry Care page</a>.'
FACT_SIZING = "Not sure about size? Send me a photo of what you already wear, and I&rsquo;ll help you choose."
FACTS_W4 = [("Gold", FACT_GOLD), ("Timing", FACT_TIMING), ("Delivery", FACT_DELIVERY), ("Care", FACT_CARE)]
CATS_W1 = CATS_DEFAULT  # Sally's ten collections; Design Your Own has its own link under the button
HI = greet(f"Hi {FN},", "Hello,")

SALT_WAVES = "Daily waves from Fri Oct 30: 200, 400, 800, then 1,500 a day while complaints stay under 0.1% and bounces under 2%"
SALT_LOGIC = [
    "A/B test of the two subject lines Sally wrote: waves 1 and 2 (200 and 400) split 50/50 between Subject and Subject B. "
    "From wave 3 every wave uses the winner. Pick the winner on clicks as well as opens: Apple Mail counts opens that never happened.",
    "No consent step: T1 is the only SALT letter. The unsubscribe link stays in the footer.",
    SALT_WAVES + ".",
    "After T1, SALT contacts who opened or clicked join the campaign audience from K2 (Fri Nov 20). They do not get the welcome flow.",
    "Sunset: SALT contacts with no opens or clicks within 30 days of T1 are suppressed.",
]

# ═════════════════════════ STAGE 1 · goes live Fri Oct 30 ═════════════════════════
# Look of every letter (the approved one): our photo with the seal, a short title, Sally's words in her
# note with the portrait, facts in a dark band, pieces as large photos, the category line at the end.
W = dict(flow="Welcome flow 01")

# W1 · Sally's December version (catalog of Dec 7): "less library, more lifestyle", the code first,
# her four picks, her own charm bracelet, and a holiday line. The holiday block is seasonal: swap it after Dec 25.
W1_PICKS = [("C235", "Best seller", "Mother of Pearl Compass Charm", "Mother of pearl, ringed in diamonds."),
            ("C230", "Worn every day", "Scattered Diamond Dog Tag", "Diamonds scattered across brushed gold."),
            ("N055", "To find your way", "Extravagant North Star Necklace", "A star to steer by."),
            ("B030", "My gift this Christmas", "Floating Lab Diamond Station Bracelet", "What I&rsquo;m giving my daughters this year.")]
doc("flow-w1-welcome.html", **W, code="W1", pos="email 1 of 5", when="Right after signup",
    card="Welcome 01 · email 1 of 5 · right after signup",
    title="Welcome to 7th &amp; Hill", subject="Your key to the Vault",
    preheader="20% off your first purchase, and first word on every sale.",
    status=READY, reason=VAULT,
    notes=["Code: WELCOME7H20, one Shopify code for everyone (20% off the first order, raised from 15% on Dec 13). The code in the letter and the button are links that apply it.",
           "Holiday block (Hanukkah and Christmas) is seasonal: take it out or swap it after Dec 25.",
           "Four pieces: Sally's picks from her December catalog."],
    body=hero("hero-sally-fireplace.jpg", "Sally Brooks, founder and designer of 7th &amp; Hill, by the fireplace")
    + title_block("The 7H Vault", "Welcome to 7th &amp; Hill",
        "Welcome! I&rsquo;m Sally, and I design modern heirlooms, timeless classics, and personalized jewelry, one piece and one story at a time. From now on, you&rsquo;ll be among the first to see what leaves the workbench.")
    + welcome_key()
    + heading("Sally&rsquo;s picks", "Four pieces to start with", pad="36px 40px 8px")
    + line("The ones I reach for, and the ones people keep coming back for.", pad="0 56px 26px", size_=14, color=SOFT)
    + wish_grid("SALLY'S PICKS", W1_PICKS)
    + hero("hero-sally-bracelet.jpg", "Sally holding up her gold charm bracelet", SITE + "/collections/talismans-medallions")
    + block("FOR THE HOLIDAYS · seasonal, swap after Dec 25",
        eyebrow("For the holidays", mb=8)
        + h1("Shopping for someone you love?", mb=12, size_=28)
        + p("Hanukkah is here and Christmas is close. Reply to this email and tell me who it&rsquo;s for. "
            "I&rsquo;ll help you choose a piece they&rsquo;ll keep for years.", mb=0), pad="22px 56px 6px")
    + cta("Step inside", WELCOME_LINK, pad="34px 64px 30px")
    + find_your_piece("Find your place", CATS_W1)
    + ps("Reply to this letter anytime. It lands in my inbox, not in a folder nobody reads.").replace("padding:0 40px 30px", "padding:0 40px 14px")
    + signature(pad="0 40px 30px"))

doc("flow-w2-story.html", **W, code="W2", pos="email 2 of 5", when="Day 1 after signup",
    card="Welcome 01 · email 2 of 5 · day 1",
    title="Jewelry should mean something", subject="It started on a corner in Los Angeles",
    preheader="Gold leaf, a sketch, and a necklace I still wear.", reason=VAULT,
    body=hero("hero-archive-building.jpg", "The St. Vincent's Jewelry Center on the corner of 7th and Hill, downtown Los Angeles")
    + caption("The corner of 7th &amp; Hill, downtown Los Angeles")
    + title_block("Our story &middot; Los Angeles, 1962", "Jewelry should mean something.", pt=26)
    + letter(["My dad was a gold leaf letterer at the St. Vincent&rsquo;s Jewelry Center, on the corner of 7th and Hill in downtown Los Angeles.",
              "One afternoon in the eighties, my sister Jen and I watched him sketch a necklace. A jeweler friend carved the wax, and the gold poured like lava. I was nine. We still wear those necklaces today."], sign=False)
    + night("QUOTE", quote("&ldquo;Jewelry is more than metal and stone. It is a work of art, and a wearable memory.&rdquo;"), pad="34px 56px 40px")
    + line("That corner gave the brand its name, and it is still how I work. I listen to your story first, then I design around it.", pad="34px 64px 30px")
    + picture("BOOK BOX · animation", "unboxing.gif", 300, 403, "A 7th &amp; Hill book box opening to show diamond earrings and a ring",
              cap="Your jewellery arrives in our luxurious book packaging featuring velvet lining.")
    + tagline(pad="0 40px 22px")
    + cta("Meet Sally", STORY)
    + cat_line())

doc("flow-w3-find-your-piece.html", **W, code="W3", pos="email 3 of 5", when="Day 3 after signup",
    card="Welcome 01 · email 3 of 5 · day 3",
    title="Find the piece that feels like you", subject="Nine pieces I'd start with",
    preheader="Charms, rings and a locket, chosen by Sally.", reason=VAULT,
    status="Ready · Sally can swap in her own nine later",
    notes=["Placeholder nine until Sally sends hers (needed by Oct 29). Only pieces with a real price on the site."],
    body=hero("hero-model-sweater-bag.jpg", "A woman in a green sweater wearing a gold enamel pendant, a heart charm necklace and a marquise ring, beside a 7th &amp; Hill bag")
    + title_block("Sally&rsquo;s Edit", "Find the piece that feels like you.",
        "Some women start with a charm. Some with a ring they never take off. These are the nine pieces I would start with.")
    + grid("SALLY'S NINE · nine named pieces, three by three (Sally will send her own nine)",
           [26, 101, 102, 103, (8, "The Working Scissors"), (28, "The iLove Smartphone"), 104, 105, 201])
    + cta("See every piece", SHOP, pad="16px 64px 10px")
    + sally_note("Not sure where to start? Reply and tell me who it&rsquo;s for.")
    + cat_line())

doc("flow-w4-worn-and-kept.html", **W, code="W4", pos="email 4 of 5", when="Day 5 after signup",
    card="Welcome 01 · email 4 of 5 · day 5",
    title="Made to be worn. Made to be kept.", subject="Worth knowing before you choose",
    preheader="Solid gold, timing and delivery, in short.", reason=VAULT,
    status=READY,
    body=hero("hero-lily-bracelet.jpg", "Sally holding her grandmother Lily's gold charm bracelet")
    + title_block("The quiet, important part", "Made to be worn.<br>Made to be kept.",
        "My grandmother, Lily, wore her charm bracelet from the 1940s until 2013. It&rsquo;s why I make pieces for every day, not for a drawer.")
    + facts_band(FACTS_W4)
    + heading("Made personal", pad="34px 40px 18px")
    + checker("MADE PERSONAL", [5, 12, 7])
    + cta("Ask Sally anything", MAIL + "?subject=A%20question%20for%20Sally", pad="4px 64px 12px")
    + line("Or simply reply to this email.", pad="0 64px 30px", size_=13, color=SOFT)
    + cat_line())

doc("flow-w5-help-finding.html", **W, code="W5", pos="email 5 of 5", when="Day 8 after signup",
    card="Welcome 01 · email 5 of 5 · day 8",
    title="Need help finding the one?", subject="Need help finding the one?",
    preheader="Tell me who it's for. I'll pick three.", reason=VAULT,
    body=hero("hero-sally-velvet.jpg", "Sally Brooks in black velvet")
    + title_block(None, "Need help finding the one?")
    + letter([HI,
              "Tell me who it&rsquo;s for and the moment behind it. I&rsquo;ll pick three pieces and tell you why each one fits.",
              "And if what you have in mind doesn&rsquo;t exist yet, we can design it together, one on one.",
              "No pressure, and no follow-up barrage. One honest shortlist."],
             ps="If nothing fits, I&rsquo;m happy to suggest other options.")
    + collage("THREE TO START", (105, 1), ("feature-necklaces-books.jpg", "Two gold pendants on snake chains, hung over old leather books", SITE + "/collections/necklaces"), (103, "charms", "necklaces"))
    + cta("Reply to Sally", MAIL + "?subject=Help%20me%20find%20the%20one", pad="4px 64px 8px",
          extra=text_link("Or start with Design Your Own", DYO, mt=18))
    + block("SPACER", "", pad="22px 0 0")
    + cat_line())

def moving_row(name, cells, eyebrow_text):
    """A light row of three cells that each cycle through pieces. No names, like the collages."""
    tds = "".join(f"""                    <td width="33.33%" valign="top" style="padding:4px;">{pimg(c, 172)}</td>
""" for c in cells)
    return heading(eyebrow_text, pad="4px 40px 16px") + f"""
          <!-- ═══════════ BLOCK: {name} · three moving cells ═══════════ -->
          <tr>
            <td class="pxs" align="center" style="padding:0 26px 30px;">
              <table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0">
                <tr>
{tds}                </tr>
              </table>
            </td>
          </tr>
"""

def gift_ps():
    """P.S. with Sally's welcome gift and the unique coupon (Klaviyo coupon VAULT15)."""
    return (f'A small welcome gift from me: 15% off your first 7th &amp; Hill purchase.'
            f'</p><table role="presentation" cellpadding="0" cellspacing="0" border="0" style="margin:12px 0 10px;">'
            f'<tr><td align="center" style="border:1px solid {GOLD}; padding:11px 22px;">'
            f'<p class="sans" style="margin:0; font-family:{SANS}; font-size:16px; line-height:20px; letter-spacing:4px; color:{INK};">{{% coupon_code \'VAULT15\' %}}</p>'
            f'</td></tr></table><p class="sans" style="margin:0; font-family:{SANS}; font-size:13px; line-height:21px; font-weight:400; color:{SOFT};">'
            f'Use it once, within 30 days. It does not combine with sale prices.')

doc("salt-t1-note-from-sally.html", code="T1", flow="SALT list", pos="T1 only", when=SALT_WAVES,
    card="", label="SALT list · T1 only · " + SALT_WAVES[0].lower() + SALT_WAVES[1:],
    title="A note from Sally", subject="From SALT. to 7th & Hill Jewelry (Hi, it’s Sally!)", subject_b="It’s Sally (from SALT.) — my next chapter is here… ✨ 7th & Hill Jewelry", preheader="I've started something new, and I wanted you to hear it from me first.",
    reason=SALT_REASON, logic=SALT_LOGIC,
    notes=["Text: Sally's own version, word for word (her dashes kept).",
           "Coupon: Sally's code VIP15, shown as plain text (one shared code, set up in Shopify). For one-use codes per person, "
           "create a Klaviyo coupon and put {% coupon_code 'NAME' %} in the box instead.",
           "One row of three moving cells after the P.S. with Sally's nine pieces (R059, R037, R064 · C032, C034, C055 · C102, C120, E015); each cell opens a collection."],
    body=hero("hero-sally-fireplace.jpg", "Sally Brooks, founder and designer of 7th &amp; Hill, by the fireplace")
    + title_block(None, "A note from Sally")
    + letter([HI,
              "It&rsquo;s Sally&mdash;you might remember me as the Co-Founder and designer of SALT. Fine Jewelry!",
              "For eight years, I had the privilege of designing and curating for so many of you, and along the way, many of you became so much more than clients. I still remember the personal stories and milestones behind your pieces.",
              "Today, I&rsquo;m so excited to share that I&rsquo;ve begun a brand-new chapter of my own: 7th &amp; Hill Jewelry.",
              "This brand is deeply personal to me. 7th &amp; Hill is named after the exact corner in downtown Los Angeles where my dad ran his gold leaf lettering business&mdash;and where I first watched liquid gold become a necklace.",
              "Every piece in my new collection is crafted in solid gold and made to order in Toronto, Los Angeles, and Italy. While the name is new, my heart and process haven&rsquo;t changed. I still begin the exact same way: I listen, I design, and then you wear it.",
              "I&rsquo;ve already created over 180 unique designs for you to explore, and because you were such a special part of my SALT. family, I wanted you to be the very first to see them."],
             sign=False, pad="6px 48px 10px")
    + cta("Explore the 7th &amp; Hill Collection", utm(SITE + "/collections/all", "salt_t1", "explore"), pad="14px 40px 30px")
    + sign_off("Warmly,", "Founder &amp; Designer, 7th &amp; Hill Jewelry",
               "As a heartfelt thank you for being part of my journey, I&rsquo;d love to offer you 15% off your first 7th &amp; Hill purchase with code VIP15 at checkout.",
               code="VIP15")
    + moving_row("FROM THE WORKBENCH", ["t1-rings", "t1-charms", "t1-mixed"], "From the workbench"))

# P0 popup: a layout mock and spec (the live popup is built in Klaviyo Forms)
POPUP = f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>7H Vault popup</title>
<link href="https://fonts.googleapis.com/css2?family=Cormorant:ital,wght@0,400;0,500;1,400&amp;family=Inter:wght@400;500&amp;family=Montserrat:wght@500&amp;display=swap" rel="stylesheet">
<style>
  body {{ margin:0; background:{OUTER}; font-family:{SANS}; color:{INK}; }}
  .stage {{ padding:32px 16px 40px; display:flex; flex-wrap:wrap; gap:28px; justify-content:center; }}
  .pop {{ width:100%; max-width:420px; background:#fff; position:relative; border:1px solid #E6E1D8; box-shadow:0 4px 28px rgba(46,42,38,0.10); }}
  .pop img {{ display:block; width:100%; height:auto; }}
  .x {{ position:absolute; top:10px; right:14px; color:#fff; font-size:22px; line-height:1; }}
  .in {{ padding:26px 34px 30px; text-align:center; }}
  .eb {{ font-size:11px; letter-spacing:3.5px; text-transform:uppercase; color:{GOLD}; margin:0 0 7px; }}
  h1 {{ font-family:{DISPLAY}; font-weight:400; font-size:32px; line-height:35px; margin:0 0 12px; }}
  .tx {{ font-size:14px; line-height:23px; font-weight:400; color:{BODY}; margin:0 0 20px; }}
  .field {{ border:1px solid #CFCFCF; padding:13px 14px; text-align:left; font-size:13px; color:{SOFT}; margin:0 0 10px; }}
  .btn {{ background:{GREEN}; color:#F7F5F1; padding:15px; font-size:12px; letter-spacing:3px; text-transform:uppercase; }}
  .fine {{ font-size:11px; line-height:17px; color:{SOFT}; margin:14px 0 0; font-weight:400; }}
  .done {{ padding:40px 34px; text-align:center; }}
  .spec {{ max-width:420px; width:100%; color:{BODY}; font-size:13px; line-height:21px; font-weight:400; }}
  .spec b {{ color:{GOLD}; font-weight:400; letter-spacing:2px; text-transform:uppercase; font-size:11px; display:block; margin:14px 0 2px; }}
</style></head><body>
<div class="stage">
  <div class="pop">
    <img src="{IMG}popup-locket.jpg" alt="A gold capsule locket set with diamonds, worn">
    <div class="x">&times;</div>
    <div class="in">
      <p class="eb">The 7H Vault</p>
      <h1>Some pieces never make it to the site</h1>
      <p class="tx">Early access to new drops, private previews and notes from Sally. 20% off your first purchase, plus first word on our sales.</p>
      <div class="field">Email</div>
      <div class="btn">Unlock the Vault</div>
      <p class="fine">By subscribing you agree to receive emails from 7th &amp; Hill. Unsubscribe anytime.</p>
    </div>
  </div>
  <div class="pop">
    <div class="done">
      <img src="{IMG}seal.png" alt="" style="width:78px; margin:0 auto 18px;">
      <p class="eb">After signup</p>
      <h1>You&rsquo;re in.</h1>
      <p class="tx" style="margin:0">Your 20% code is on its way to your inbox.</p>
    </div>
  </div>
  <div class="spec">
    <b>Built in</b>Klaviyo Forms, popup, option B. This page is a layout mock only.
    <b>Shows</b>New visitors, after 8 seconds or on exit, once every 14 days. Not to existing subscribers.
    <b>On submit</b>Adds to the Vault list, which starts Welcome flow 01 (W1 carries the code WELCOME7H20).
    <b>Image</b>The piece up close (option B), not Sally&rsquo;s portrait.
    <b>Fonts</b>Cormorant for the headline, Inter for the text, as on the site; button #58744E (Sally's green).
  </div>
</div>
</body></html>
"""
doc("flow-p0-vault-popup.html", code="P0", flow="Site popup", pos="Klaviyo form, option B",
    when="New visitors, after 8 s or on exit, once every 14 days, not existing subscribers",
    card="Popup · new visitors, after 8 s or on exit, once every 14 days",
    title="7H Vault popup", subject="(popup, not an email)", preheader="Some pieces never make it to the site",
    status=READY, page=True, body=POPUP,
    notes=["Layout mock and copy spec. The live popup is built in Klaviyo Forms."])

# ═════════════════════════ STAGE 2 · goes live Mon Nov 2 ═════════════════════════
GIFTS = [201, 202, 203, (28, "iLove Smartphone Charm")]
GIFT_FOR = ["For the one who keeps your secrets", "For your sister", "For yourself", "For the little ones"]

DISCOUNT = SITE + "/discount/" + CODE   # Shopify: opens the site with the code already applied to the cart

def code_link(ink, size=22, code=None):
    """The code itself: a link that opens the site with the discount applied; the text can also be copied."""
    code = code or CODE
    return (f'<a href="{SITE}/discount/{code}" target="_blank" style="font-family:{SANS}; font-size:{size}px; line-height:{size + 4}px; '
            f'font-weight:500; letter-spacing:5px; color:{ink}; text-decoration:none;">{code}</a>')

def code_box(dark=False):
    """The sale code, framed in gold (inside the dark band)."""
    ink, line, note = (IVORY, GOLD_L, NDIM) if dark else (INK, GOLD, SOFT)
    return (f'<table role="presentation" cellpadding="0" cellspacing="0" border="0" align="center" style="margin:18px auto 10px;"><tr>'
            f'<td align="center" style="border:1px dashed {line}; padding:12px 28px;">{code_link(ink)}</td></tr></table>'
            f'<p class="sans" style="margin:0; font-family:{SANS}; font-size:12px; line-height:18px; color:{note};">'
            f'Tap the code to shop with it applied, or enter it at checkout. {EXCLUDE}</p>')

def code_card(line, pad="0 64px 30px"):
    """Compact sale block on white: the code is the accent, one short line above it, the small print below."""
    return block("SALE CODE · the code is the accent", f"""              <table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0">
                <tr><td align="center" style="border:1px solid {GOLD}; padding:18px 20px 16px;">
                  {eyebrow("Your code", mb=8)}
                  <table role="presentation" cellpadding="0" cellspacing="0" border="0" align="center" style="margin:0 auto 10px;"><tr>
                    <td align="center" bgcolor="#F6F2EA" style="background-color:#F6F2EA; border:1px dashed {GOLD}; padding:10px 24px;">{code_link(INK)}</td>
                  </tr></table>
                  <p class="sans" style="margin:0 0 4px; font-family:{SANS}; font-size:14px; line-height:21px; color:{BODY};">{line}</p>
                  <p class="sans" style="margin:0; font-family:{SANS}; font-size:11px; line-height:16px; color:{SOFT};">Tap the code to shop with it applied, or enter it at checkout. {EXCLUDE}</p>
                </td></tr>
              </table>
""", pad=pad)

def offer_light(big, small, code=False):
    """Offer on white, framed in gold: quieter than the dark band, for the private and last-day letters."""
    return block("OFFER · swap for each sale", f"""              <table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0">
                <tr><td align="center" style="border:1px solid {GOLD}; padding:26px 24px;">
                  {eyebrow("The offer", mb=8)}
                  <p class="display" style="margin:0 0 8px; font-family:{DISPLAY}; font-size:43px; line-height:44px; color:{INK};">{big}</p>
                  <p class="sans" style="margin:0; font-family:{SANS}; font-size:14px; line-height:22px; font-weight:400; color:{BODY};">{small}</p>
                  {code_box() if code else ""}
                </td></tr>
              </table>
""", pad="0 48px 32px")

doc("camp-k3-holiday-deadline.html", code="K3", flow="Campaign", pos="whole list", when="Tue Nov 24, 10:00",
    card="Campaign · Black Friday opens for the VIP list · Tue Nov 24, 10:00",
    title="20% off for Black Friday", subject="You’re on Sally’s VIP list: Enjoy 20% off Fine Jewelry for Black Friday ✨",
    preheader="Use code HOLIDAY20 at checkout, until midnight, December 1.", fine=EXCLUDE,
    status=READY,
    logic=["Audience: Vault list plus engaged SALT contacts."],
    notes=["The sale now opens with this letter: 20% off with code HOLIDAY20 until midnight Dec 1 (Sally).",
           "Subject in Sally's words; the code is in the preview and in the letter.",
           "The order-by dates band is out: there is no in-stock section on the site (Sally)."],
    body=hero("hero-pendants-books.jpg", "Two gold pendants on snake chains, hung over old leather books", SITE + "/collections/necklaces")
    + title_block("For Sally&rsquo;s VIP list", "20% off for Black Friday",
        "Our holiday sale starts today, for you first. A good moment to start your holiday gifts.")
    + code_card("20% off fine jewelry until midnight, December 1.")
    + heading("Holiday gifts", "A few to start with", pad="6px 40px 22px")
    + checker("GIFTS · Sally's picks", [("C075", "Guiding Arrow Charm"), ("C055", "Clover Horseshoe Pendant"),
                                        ("C102", "I Want To Be With You Always Medallion")],
              captions=["For a new direction", "For good luck", "For someone you love"])
    + row3("GIFTS · three more of Sally's picks", [("C123", "Moon Tarot Pendant"), ("C033", "Initial Enamel Pendant"), ("C025", "Loved Pendant")])
    + cta("Start a gift", DISCOUNT, pad="12px 64px 16px")
    + line("Your jewellery arrives in our luxurious book packaging featuring velvet lining.", pad="0 64px 34px", size_=13, color=SOFT)
    + trust_strip())

C = dict(status=DRAFT)
doc("flow-c1-piece-waiting.html", **C, code="C1", flow="Cart flow 06", pos="email 1 of 2", when="2 h after Added to Cart",
    card="Cart 06 · email 1 of 2 · 2 h after Added to Cart", title="Your piece is waiting", subject="Your piece is waiting",
    preheader="Saved in your bag, whenever you're ready.",
    notes=["Bag contents come from the Klaviyo Added to Cart event (dynamic block)."],
    body=hero("hero-pendant-book.jpg", "An enamel pendant resting on a gilded book", CART_URL)
    + title_block("Saved for you", "Your piece is waiting",
        "Some pieces are ready to ship, others are made for you over a few weeks. Starting now means yours arrives when you need it.")
    + dyn_cart()
    + cta("Return to your bag", CART_URL, pad="4px 64px 34px")
    + heading("From the workbench", pad="0 40px 18px")
    + grid("FROM THE WORKBENCH", [21, 13, 17])
    + trust_strip())

doc("flow-c2-sizing-question.html", **C, code="C2", flow="Cart flow 06", pos="email 2 of 2", when="24 h after Added to Cart",
    card="Cart 06 · email 2 of 2 · 24 h after Added to Cart", title="A question about sizing?", subject="A question about sizing?",
    preheader="Send me a photo of what you already wear.",
    body=hero("hero-sweater-hand.jpg", "A hand wearing a Marquise Art Deco ring, beside a gold enamel pendant", CART_URL)
    + title_block(None, "A question about sizing?")
    + letter([HI,
              "Not sure about size? Send me a photo of what you already wear, and I&rsquo;ll help you choose.",
              "A ring on your hand, a chain on your neck, anything that already feels right. Simply reply to this email and I&rsquo;ll tell you what to order."])
    + collage("WHAT OTHERS WEAR", (16, 13), ("feature-hands.jpg", "Marquise Art Deco rings worn on the hand", P[26]["url"]), (31, "rings", 2))
    + cta("Reply to Sally", MAIL + "?subject=A%20question%20about%20sizing", pad="4px 64px 8px",
          extra=text_link("Return to your bag", CART_URL, mt=20))
    + block("SPACER", "", pad="24px 0 0"))

doc("flow-co1-one-step-away.html", **C, code="CO1", flow="Checkout flow 07", pos="email 1 of 3", when="2 h after Started Checkout",
    card="Checkout 07 · email 1 of 3 · 2 h after Started Checkout", title="You were one step away", subject="You were one step away",
    preheader="Your order is saved, just as you left it.",
    logic=["If checkout value is $5,500 or more, the flow sends CC1 and CC2 instead of CO1 to CO3."],
    body=hero("hero-envelope-rings.jpg", "Two rings resting on a sealed letter", CHECKOUT)
    + title_block("Saved for you", "You were one step away",
        "Your order is saved, just as you left it. When you&rsquo;re ready, it&rsquo;s one click away.")
    + cta("Return to your bag", CHECKOUT, pad="4px 64px 36px")
    + heading("If you&rsquo;re still deciding", "A few favourites", pad="0 40px 22px")
    + checker("FAVOURITES", [14, 21, 2])
    + trust_strip())

doc("flow-co2-questions.html", **C, code="CO2", flow="Checkout flow 07", pos="email 2 of 3", when="22 h after CO1",
    card="Checkout 07 · email 2 of 3 · 22 h after CO1", title="Any questions before you decide?", subject="Any questions before you decide?",
    preheader="Sizing, timing and delivery, in short.",
    body=hero("hero-necklaces-book.jpg", "Gold necklaces resting on an old green leather book", CHECKOUT)
    + title_block("Short answers", "Any questions before you decide?", "For anything else, simply reply.")
    + facts_band([("Sizing", FACT_SIZING), ("Timing", FACT_TIMING), ("Delivery", FACT_DELIVERY)])
    + block("SPACER", "", pad="30px 0 0")
    + grid("WORTH A LOOK", [25, 16, 20])
    + cta("Return to your bag", CHECKOUT, pad="12px 64px 36px"))

doc("flow-co3-meant-for-a-date.html", **C, code="CO3", flow="Checkout flow 07", pos="email 3 of 3", when="48 h after CO1",
    card="Checkout 07 · email 3 of 3 · 48 h after CO1", title="If it's meant for a date", subject="If it's meant for a date",
    preheader="Count back from the day you need it.",
    body=hero("hero-locket-closeup.jpg", "A gold capsule locket set with diamonds, worn", CHECKOUT)
    + title_block("Timing", "If it&rsquo;s meant for a date",
        "A birthday, an anniversary, a holiday. Count back from the day you need it.")
    + facts_band([("In stock", "Ships in 1 to 2 business days."),
                  ("7th &amp; Hill Exclusives", "Made in 2 to 4 weeks."),
                  ("Curated designs", "Made in 6 to 8 weeks.")])
    + sally_note("Tell me the date and I&rsquo;ll tell you what&rsquo;s possible.")
    + grid("IN TIME", [23, 31, 9])
    + cta("Return to your bag", CHECKOUT, pad="12px 64px 8px", extra=text_link("Reply to Sally", MAIL, mt=20))
    + block("SPACER", "", pad="24px 0 0"))

doc("flow-cc1-concierge-note.html", **C, code="CC1", flow="Checkout flow 07 · concierge", pos="note 1 of 2",
    when="2 h after Started Checkout, checkout $5,500 or more (instead of CO1 to CO3)",
    card="Checkout 07 · concierge note 1 of 2 · 2 h after Started Checkout, $5,500 or more", title="A quick note from Sally", subject="A quick note from Sally",
    preheader="I'd like to help you choose, personally.",
    logic=["Flow split on checkout value: $5,500 or more goes here instead of CO1 to CO3. Sally replies personally."],
    body=hero("hero-sally-fireplace.jpg", "Sally Brooks, founder and designer of 7th &amp; Hill, by the fireplace", CHECKOUT)
    + title_block(None, "A quick note from Sally")
    + letter([HI,
              "Thank you for considering a piece from 7th &amp; Hill. For something this considered, I&rsquo;d like to help personally: size, stones, timing, anything at all.",
              "Simply reply to this email and I&rsquo;ll answer myself."])
    + cta("Reply to Sally", MAIL + "?subject=A%20note%20for%20Sally", pad="0 64px 8px",
          extra=text_link("Return to your bag", CHECKOUT, mt=20))
    + block("SPACER", "", pad="24px 0 0"))

doc("flow-cc2-concierge-timeline.html", **C, code="CC2", flow="Checkout flow 07 · concierge", pos="note 2 of 2",
    when="24 h after CC1, only if there was no reply",
    card="Checkout 07 · concierge note 2 of 2 · 24 h after CC1, only if no reply", title="About your timeline", subject="About your timeline",
    preheader="If it's easier to talk, I'm here.",
    logic=["Sends only if there was no reply to CC1 within a day."],
    body=hero("hero-sally-velvet.jpg", "Sally Brooks in black velvet", CHECKOUT)
    + title_block(None, "About your timeline")
    + letter([HI,
              "If it&rsquo;s easier to talk it through, I&rsquo;d be glad to set up a short call. Reply with a day and time that suit you, and I&rsquo;ll make it work.",
              "And if you&rsquo;d rather take your time, your bag is saved."])
    + cta("Set up a short call", MAIL + "?subject=A%20short%20call%20with%20Sally", pad="0 64px 8px",
          extra=text_link("Return to your bag", CHECKOUT, mt=20))
    + block("SPACER", "", pad="24px 0 0"))

# ═════════════════════════ STAGE 3 · goes live Mon Nov 9 ═════════════════════════
B = dict(status=DRAFT)
doc("flow-b1-still-thinking.html", **B, code="B1", flow="Browse flow 05", pos="email 1 of 2", when="4 h after Viewed Product",
    card="Browse 05 · email 1 of 2 · 4 h after Viewed Product", title="Still thinking about it?", subject="Still thinking about it?",
    preheader="A piece worth a second look.",
    logic=["Re-entry: once every 14 days per person."],
    notes=["The viewed piece comes from the Klaviyo Viewed Product event. The collage beside it is curated;",
           "swap it for a Klaviyo product recommendation block if you prefer."],
    body=hero("hero-model-armchair.jpg", "A woman in a green velvet armchair wearing a zodiac compass pendant and a pavé horn pendant")
    + title_block("Still thinking about it?", "A piece worth a second look")
    + dyn_viewed()
    + cta("See it again", "{{ event.URL|default:'https://www.7thandhilljewelry.ca/collections' }}", pad="0 64px 30px")
    + heading("Beside it", pad="0 40px 18px")
    + collage("BESIDE IT", (13, "pendants"), ("feature-compass.jpg", "A zodiac compass pendant and a pavé horn pendant on green velvet", SITE + "/collections/talismans-medallions"), (21, 16, 31))
    + cat_line())

doc("flow-b2-worth-knowing.html", **B, code="B2", flow="Browse flow 05", pos="email 2 of 2", when="24 h after B1",
    card="Browse 05 · email 2 of 2 · 24 h after B1", title="Worth knowing before you choose", subject="Worth knowing before you choose",
    preheader="Solid gold, timing and delivery, in short.",
    body=hero("hero-necklaces-book.jpg", "Gold necklaces resting on an old green leather book")
    + title_block("The quiet, important part", "Worth knowing before you choose")
    + facts_band(FACTS_W4)
    + block("SPACER", "", pad="30px 0 0")
    + checker("WORTH A LOOK", [14, 4, 26])
    + cta("Discover 7th &amp; Hill", SHOP)
    + cat_line())

doc("flow-pp1-thank-you.html", **B, code="PP1", flow="After-purchase flow 10", pos="email 1 of 3", when="Right after Placed Order",
    card="After purchase 10 · email 1 of 3 · right after Placed Order", title="Thank you", subject="Thank you for choosing 7th & Hill",
    preheader="Your piece is in good hands.",
    body=hero("hero-bookbox-library.jpg", "Green 7th &amp; Hill book boxes, lined in velvet, in a library")
    + title_block("Thank you", greet(f"Thank you, {FN}", "Thank you"),
        "Your order is in good hands. Pieces in stock ship in 1 to 2 business days; anything made for you takes a little longer. We&rsquo;ll write to you the moment it ships.")
    + picture("UNBOXING · animation", "unboxing.gif", 300, 403, "A 7th &amp; Hill book box opening to show diamond earrings and a ring",
              cap="Your jewellery arrives in our luxurious book packaging featuring velvet lining.", pad="0 64px 10px")
    + sally_note("Thank you for choosing a piece of mine. I hope it becomes one you never take off.")
    + grid("ALONGSIDE", [13, 31, 17])
    + cat_line())

doc("flow-pp2-care.html", **B, code="PP2", flow="After-purchase flow 10", pos="email 2 of 3", when="Day 21 after Placed Order",
    card="After purchase 10 · email 2 of 3 · day 21", title="Welcome to the 7H story", subject="Welcome to the 7H story",
    preheader="A few habits that keep it beautiful for years.",
    notes=["Care rules follow the site's Jewelry Care page."],
    body=hero("hero-pendant-book.jpg", "An enamel pendant resting on a gilded book")
    + title_block("Day 21", "Welcome to the 7H story",
        "Your piece has had a few weeks to settle in. A few habits keep it beautiful for years.")
    + night("CARE · from the Jewelry Care page",
        eyebrow("Jewelry care", mb=20, color=GOLD_L)
        + night_list([
            ("Last on, first off", "Perfume, lotion and makeup go on before jewelry."),
            ("Clean gently", "Warm soapy water, a soft brush behind the stones, rinse, pat dry. Pearls: wipe with a soft dry cloth, never soak."),
            ("Everyday wear", "Solid gold, diamonds and gemstones are fine for daily washing and showers. Keep pearls dry."),
            ("Nothing harsh", "No bleach, harsh chemicals, commercial jewelry cleaners or ultrasonic cleaners."),
            ("Store apart", "Each piece on its own, in a soft pouch or lined box."),
          ])
        + text_link("Read the Jewelry Care page", CARE, mt=24, color=IVORY, line=GOLD_L))
    + picture("THE BOOK BOX", "story-bookbox.jpg", 488, 364, "The green 7th &amp; Hill book box, lined in velvet",
              cap="Store it in its book box between wears", pad="34px 64px 30px")
    + heading("To wear alongside it", "Charms to add over time", pad="0 40px 22px")
    + grid("ALONGSIDE", [(23, "Signature Toggle Charm"), 2, 9])
    + cat_line())

doc("flow-pp3-next-piece.html", **B, code="PP3", flow="After-purchase flow 10", pos="email 3 of 3", when="Day 35 after Placed Order",
    card="After purchase 10 · email 3 of 3 · day 35", title="Your next piece", subject="Your next piece",
    preheader="New from the workbench, in case something speaks to you.",
    body=hero("hero-model-armchair-locket.jpg", "A woman in a green velvet armchair wearing a gold capsule locket")
    + title_block("New from the workbench", "Your next piece",
        "A few new arrivals, in case something speaks to you.")
    + collage("NEW ARRIVALS", ("pendants", 31), ("feature-necklaces-books.jpg", "Two gold pendants on snake chains, hung over old leather books", SITE + "/collections/necklaces"), (4, "rings", 32))
    + cta("Step inside", SHOP)
    + cat_line())

doc("flow-an1-a-year-ago.html", **B, code="AN1", flow="Anniversary flow 15", pos="email 1 of 1",
    when="Two weeks before the anniversary of the first purchase",
    card="Anniversary 15 · two weeks before the purchase anniversary", title="A year ago", subject="A year ago",
    preheader="A year with your 7th & Hill piece.",
    notes=["Trigger: date property of the first order. To show the exact date, insert the profile date property in the first line."],
    body=hero("hero-bookbox-library.jpg", "Green 7th &amp; Hill book boxes, lined in velvet, in a library")
    + title_block("A year ago", "A year with your piece",
        "A year ago this month, a 7th &amp; Hill piece became yours. If the year deserves marking, a charm, a date or a new piece can carry it.")
    + collage("TO MARK THE YEAR", (103, 105), ("feature-compass.jpg", "A zodiac compass pendant and a pavé horn pendant on green velvet", SITE + "/collections/talismans-medallions"), (7, 3, "charms"), feature_side="left")
    + cta("Mark the year", SHOP)
    + cat_line())

doc("camp-k1-new-in-studio.html", status=DRAFT, code="K1", flow="Weekly campaign", pos="skeleton",
    when="No date yet (skeleton)", card="Campaign · New in the studio · skeleton, no date yet",
    title="New in the studio", subject="New in the Studio ✨", preheader="A few pieces that just left my workbench.",
    notes=["Pieces from the site's New Arrivals collection. For the next weeks swap the photo, the five pieces and the two lines."],
    body=hero("hero-locket-closeup.jpg", "A gold capsule locket set with diamonds, worn")
    + title_block("New in the studio", "Fresh from the workbench",
        "A few new pieces left my workbench this week. Here they are, before anyone else finds them on the site.")
    + heading("What just left the workbench", pad="0 40px 18px")
    + collage("THIS WEEK · from New Arrivals", ("C079", "C026"), ("feature-compass.jpg", "A zodiac compass pendant and a pavé horn pendant on green velvet", SITE + "/collections/new-arrivals"), ("R035", "N007", "C077"))
    + cta("Step inside", SHOP)
    + cat_line())

def story_row(name, img, alt, href, eyebrow_text, title, text, sign="Sally", link_label="View piece"):
    """A square photo beside a short story in Sally's voice (stacks on a phone)."""
    return f"""
          <!-- ═══════════ BLOCK: {name} · photo beside a short story ═══════════ -->
          <tr>
            <td class="pxs" align="center" style="padding:0 30px 34px;">
              <table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0">
                <tr>
                  <td class="stack" width="50%" valign="middle" style="padding:0 12px 0 0;">{fimg(img, 264, alt, href)}</td>
                  <td class="stack" width="50%" valign="middle" align="left" style="padding:0 0 0 12px; text-align:left;">
                    <p class="sans" style="margin:0 0 10px; font-family:{SANS}; font-size:11px; line-height:14px; letter-spacing:3px; text-transform:uppercase; color:{GOLD};">{eyebrow_text}</p>
                    <p class="display" style="margin:0 0 12px; font-family:{DISPLAY}; font-size:25px; line-height:28px; color:{INK};"><a href="{href}" target="_blank" style="color:{INK}; text-decoration:none;">{title}</a></p>
                    <p class="display" style="margin:0 0 12px; font-family:{DISPLAY}; font-size:18px; line-height:24px; font-style:italic; color:#5E5950;">{text}</p>
                    <p class="display" style="margin:0 0 16px; font-family:{DISPLAY}; font-size:22px; line-height:24px; color:{INK};">{sign}</p>
                    <p class="sans t-sm" style="margin:0; font-family:{SANS}; font-size:10px; line-height:14px; letter-spacing:2.5px; text-transform:uppercase;"><a href="{href}" target="_blank" style="color:{INK}; text-decoration:none; border-bottom:1px solid {GOLD}; padding-bottom:2px;">{link_label}</a></p>
                  </td>
                </tr>
              </table>
            </td>
          </tr>
"""

# HE · Thu Dec 10 · Sally's December catalog, page 2 and 3: "less library, more lifestyle, lean into Christmas".
# Hook: the subject promises what Sally is giving her daughters; the letter pays it off first, then the
# statement pieces, then gifts under $2,500. Three photos are placeholders until the generated ones arrive.
HE_RINGS = [("R059", "Art Deco White Sapphire Statement Ring"), ("R114", "Fluted Diamond Cigar Band"),
            ("R061", "Beaded Pavé Cigar Band"), ("R099", "Cushion Diamond Signet Ring")]
HE_GIFTS = [("E072", "Diamond Sprinkle Star Earrings"), ("E026", "Floating Drop Diamond Huggies"),
            ("E077", "Baguette Diamond Picket Studs"), ("N053", "Reversible Black &amp; White Diamond Heart")]
BRACELET = SITE_SET["B030"]["url"]
doc("camp-he-holiday-edit.html", status=READY, code="HE", flow="Campaign", pos="Holiday edit",
    when="Spare (Dec 10 went to HL)", card="Campaign · the holiday edit · spare",
    title="The holiday edit", subject="What I’m Giving My Daughters This Christmas ✨",
    preheader="Plus the statement rings and talismans I’d love to see unwrapped this year.",
    logic=["Audience: Engaged 90 (Vault + SALT contacts who opened or clicked), minus Do not send. Smart Sending on.",
           "No code: full price. Pieces from Sally's December catalog (featured nine, gifts four, her station bracelet)."],
    notes=["Photos 1-3 are placeholders (assets/photos/holiday-*.jpg): replace the files with the generated photos and re-run photos.py.",
           "Ask Sally for the last order date for Christmas delivery: one line under the gifts would help."],
    body=hero("hero-holiday.jpg", "Hands opening a 7th &amp; Hill book box by a lit Christmas tree", SITE + "/collections")
    + title_block("The holiday edit", "Made to be unwrapped",
        "Hanukkah has begun and Christmas is close. These are the pieces I&rsquo;d love to see unwrapped this year, "
        "starting with the one I&rsquo;m giving my own daughters.")
    + story_row("MY GIFT THIS CHRISTMAS", "feature-holiday-bracelet.jpg", "The floating lab diamond station bracelet on a wrist", BRACELET,
        "My gift this Christmas", "Floating Lab Diamond Station Bracelet",
        "&ldquo;This is what my daughters are unwrapping this year: diamonds that seem to float on the finest gold chain. "
        "Light enough to wear every day, and never take off.&rdquo;")
    + night("THE STATEMENT PIECES", eyebrow("The statement pieces", mb=10, color=GOLD_L)
            + h1("Rings worth unwrapping", mb=0, color=IVORY, size_=32), pad="34px 56px 36px", sun=True)
    + grid("RINGS", HE_RINGS, cols=2).replace("padding:0 26px 14px", "padding:30px 26px 6px")
    + picture("RINGS AT THE TABLE · photo 3", "story-holiday-rings.jpg", 600, 375,
              "A hand with stacked gold rings holding a champagne glass at a candlelit holiday table", pad="0 0 34px")
    + heading("Talismans &amp; necklaces", "Something to carry with you", pad="0 40px 24px")
    + mosaic("TALISMANS", ("N033", "Diamond Sun Necklace"), [("C158", "Palm Leaf Diamond Charm"), ("C165", "Offset Diamond Star Charm")],
             caption="Rays of diamonds, on a fine chain.", side="left", pad="0 30px 26px")
    + grid("TWO MORE TALISMANS", [("C034", "Personalized Gemstone Pendant"), ("C156", "Love &amp; Union Talisman")], cols=2)
    + block("GIFTS UNDER $2,500 · heading on cream", eyebrow("Gifts under $2,500", mb=8)
            + h1("Little boxes, big moments", mb=10, size_=28)
            + p("Earrings and a heart she&rsquo;ll wear long after the wrapping paper is gone.", mb=0, size_=14, lh=23),
            pad="34px 56px 30px", bg="#F6F2EA")
    + grid("GIFTS", HE_GIFTS, cols=2).replace("padding:0 26px 14px", "padding:28px 26px 4px")
    + cta("Shop the holiday edit", SITE + "/collections", pad="8px 64px 34px")
    + trust_strip()
    + block("P.S. · Sally", p(f'<span style="color:{INK};">P.S.</span> Not sure what to choose? Reply with who it&rsquo;s for, '
                              "and I&rsquo;ll pick three pieces for you myself.", mb=0, size_=15, lh=25), pad="30px 56px 28px")
    + cat_line())

# HL · Thu Dec 10 · Sally's Holiday Edit. Built after a reference Sally liked (a founder's holiday edit):
# one portrait with a script title, a short letter, then ONE numbered flat-lay of every piece with a key.
# Ours: the pieces lie on an open antique book (the book box is the brand's signature) on green velvet,
# and the key reads like the book's table of contents. Images: scripts/holiday_library.py.
HL_FLAT = json.load(open(os.path.join(ROOT, "scripts", "hl_flatlay.json")))   # written by holiday_library.py


def flat_tree(n):
    """The flat-lay as nested tables of image slices, each slice linking to the piece on it
    (image maps don't work in Gmail; slices do, and scale together on a phone)."""
    if "src" in n:
        # no height: each slice keeps its own proportion as it scales (and the letter stays light for Gmail)
        return (f'<a href="{n["url"]}"><img src="{IMG}{n["src"]}" width="{n["w"]}" alt="" '
                f'style="display:block;width:100%;border:0"></a>')
    tbl = '<table width="100%" cellpadding="0" cellspacing="0" style="table-layout:fixed;width:100%">'
    td = 'style="line-height:0;font-size:0;'
    if n["split"] == "v":
        cells = "".join(f'<td width="{k["w"]}" {td}vertical-align:top;width:{100 * k["w"] / n["w"]:.1f}%">{flat_tree(k)}</td>' for k in n["kids"])
        return f"{tbl}<tr>{cells}</tr></table>"
    # slices one above another need no table: block images (and tables) simply stack
    return "".join(flat_tree(k) for k in n["kids"])


def ribbon(text):
    """A thin deep-green band under the top bar: one service line, as a gift tag would say it."""
    return block("RIBBON · one line", f"""              <p class="sans" style="margin:0; font-family:{SANS}; font-size:10px; line-height:15px; letter-spacing:2.5px; text-transform:uppercase; color:#E9E2D2;">{text}</p>
""", pad="11px 20px 12px", bg="#22362B")

def key_line(name, items, pad="6px 34px 22px", bg="#F8F6F1"):
    """The flat-lay's key as one small dense paragraph, as in the reference: 1. NAME | 2. NAME | ...
    (each name links to its page)."""
    parts = [f'<a href="{u}" target="_blank" style="color:{INK}; text-decoration:none;">{i}.&nbsp;{t}</a>'
             for i, (t, u) in enumerate(items, 1)]
    return block(name + " · key", f"""              <p style="margin:0; font-family:{WORDMARK}; font-size:8px; line-height:12px; font-weight:500; letter-spacing:1px; text-transform:uppercase; color:{INK}; text-align:center;">{" | ".join(parts)}</p>
""", pad=pad, bg=bg)

HL_SHOP = SITE + "/collections"
HL_CREAM = "#F8F6F1"   # the paper of the flat-lay (holiday_library.BG)
HL_GREEN = "#223E2E"   # the hero button's green
HL_CODE = "7HGIFT20"   # 20% off, applied automatically at checkout (Sally, Dec 10)
doc("camp-hl-holiday-edit.html", status=DRAFT, code="HL", flow="Campaign", pos="Sally's Holiday Edit",
    when="Thu Dec 10, 10:00", card="Campaign · Sally's Holiday Edit · Thu Dec 10, 10:00",
    title="Sally’s Holiday Edit", subject="Sally’s Holiday Edit: The Gifts I’m Giving This Season ✨ 20% off",
    preheader="The pieces I’d love to see unwrapped this year, now 20% off.",
    logic=["Audience: Engaged 90 (Vault + SALT contacts who opened or clicked), minus Do not send. Smart Sending on.",
           "Code 7HGIFT20: 20% off, applied automatically at checkout (Sally, Dec 10). Numbers on the flat-lay match the key line under it.",
           "Every piece on the flat-lay is its own link (the picture is cut into slices: scripts/hl_flatlay.json)."],
    notes=["Hero: assets/photos/holiday-edit-hero.jpg (the model by the tree); images from scripts/holiday_library.py.",
           "Layout follows the reference Sally liked: strip, portrait with script title and button, letter, one flat-lay, key, handwritten sign-off."],
    body=ribbon("Every gift arrives in a book box")
    + hero("hl-hero.jpg", "Sally’s Holiday Edit: shop 20% off", HL_SHOP)
    + block("LETTER · on cream", f"""              <p class="display" style="margin:0 0 18px; font-family:{DISPLAY}; font-size:19px; line-height:27px; color:{INK};">A gift is a small story. It begins the moment you think of someone, grows while it waits under the tree, and ends the second the ribbon comes off and their face changes. The best ones stay long after: worn every day, passed down one day, never taken off.</p>
              <p class="display" style="margin:0; font-family:{DISPLAY}; font-size:19px; line-height:27px; color:{INK};">Here are the pieces I&rsquo;m giving this season.</p>
""", pad="40px 48px 22px", bg=HL_CREAM)
    # the gift code framed like the earlier letters' codes (Sally, Dec 10: 7HGIFT20, applied at checkout by itself)
    + block("GIFT CODE · framed on the hero button's deep green, the accent", f"""              <table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0">
                <tr><td align="center" bgcolor="{HL_GREEN}" style="background-color:{HL_GREEN}; padding:6px;">
                  <table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0"><tr>
                  <td align="center" style="border:1px solid {GOLD_L}; padding:18px 20px 16px;">
                  {eyebrow("Your gift code", mb=8, color=GOLD_L)}
                  <table role="presentation" cellpadding="0" cellspacing="0" border="0" align="center" style="margin:0 auto 10px;"><tr>
                    <td align="center" style="border:1px dashed {GOLD_L}; padding:10px 24px;">{code_link(IVORY, code=HL_CODE)}</td>
                  </tr></table>
                  <p class="sans" style="margin:0 0 4px; font-family:{SANS}; font-size:14px; line-height:21px; color:{IVORY};">20% off for the holidays.</p>
                  <p class="sans" style="margin:0; font-family:{SANS}; font-size:11px; line-height:16px; color:{NDIM};">Applied automatically at checkout.</p>
                  </td></tr></table>
                </td></tr>
              </table>
              <p class="sans" style="margin:16px 0 0; font-family:{SANS}; font-size:11px; line-height:16px; color:{SOFT};">Tap any piece in the picture below to shop it.</p>
""", pad="0 64px 26px", bg=HL_CREAM)
    + f"""
          <!-- ═══════════ BLOCK: THE FLAT-LAY · every piece with its number (key below) ═══════════ -->
          <tr>
            <td bgcolor="{HL_CREAM}" style="padding:0; line-height:0; font-size:0; background-color:{HL_CREAM}; background-image:url('{IMG}hl-fl-bg.jpg'); background-size:100% 100%; background-repeat:no-repeat;">
              {flat_tree(HL_FLAT["tree"])}
            </td>
          </tr>
"""
    + key_line("THE PIECES", [(t.upper().replace("&AMP;", "&amp;"), u) for t, u in HL_FLAT["key"]])
    # one picture, not photo + signature on a cream cell: Gmail's dark mode darkens the cell but not the pictures
    + block("SIGN-OFF · Sally's photo and her handwriting, one picture (stays cream in dark mode)",
            f"""              <img src="{IMG}hl-signoff.jpg" width="600" alt="With love, Sally" style="display:block; width:100%; max-width:600px; height:auto; border:0;">
""", pad="0", cls="", bg=HL_CREAM)
    + cat_line())

# BX · Sally's Edit, the book box (Tue Dec 15). The look of HL, the letter that did best: a strip, one moving
# picture with Sally's script title, her words on cream, the pieces, the 20% on deep green, her handwriting.
# The hero is our own video of the book box opening; every piece sits on the box's cream lining in a green frame,
# like the box itself. Images: scripts/bookbox_edit.py (bx-hero.gif, bx-<CODE>.jpg).
BX_LINING = "#F0EADE"
BX_IN_BOX = [("E015", "Pear Lab Diamond Studs"), ("R037", "Three-Stone Bezel Ring")]
BX_MORE = [("C188", "First necklace", "Pear Lab Diamond Pendant"),
           ("E013", "For her hoops", "Floating Pear Earring Charms"),
           ("R108", "Made to stack", "Frida Graduated Bezel Ring"),
           ("E028", "Every day", "Deeya Pav&eacute; Oval Hoops"),
           ("R030", "For the dancer", "Deco Ballerina Oval Ring"),
           ("R040", "Forest green", "Pear Emerald Bezel Ring")]

def bx_box(code, name, w, label=None, big=False):
    """One piece inside a little book box: deep-green frame, gold rule, the cream lining, the name under it."""
    url = SITE_SET[code]["url"]   # the bx- picture is its own; no site- copy needed
    cap = (f'<p class="sans" style="margin:0 0 10px; font-family:{SANS}; font-size:10px; line-height:14px; letter-spacing:2.5px; text-transform:uppercase; color:{GOLD};">{label}</p>'
           if label else "")
    size = 24 if big else 19
    return f"""{cap}<table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0"><tr>
                        <td bgcolor="{HL_GREEN}" style="background-color:{HL_GREEN}; padding:5px;">
                          <table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0"><tr>
                            <td bgcolor="{BX_LINING}" style="background-color:{BX_LINING}; border:1px solid {GOLD_L}; padding:0; line-height:0;"><a href="{url}" target="_blank" style="display:block;"><img src="{IMG}bx-{code}.jpg" width="{w}" alt="{name}" style="display:block; width:100%; max-width:{w}px; height:auto; border:0;"></a></td>
                          </tr></table>
                        </td></tr></table>
                      <p class="display pname" style="margin:12px 0 0; font-family:{DISPLAY}; font-size:{size}px; line-height:{size + 4}px; color:{INK};"><a href="{url}" target="_blank" style="color:{INK}; text-decoration:none;">{name}</a></p>"""

def bx_pairs(name, items, w, pad, big=False):
    rows = ""
    for r in range(0, len(items), 2):
        cells = "".join(f"""                    <td width="50%" valign="top" align="center" style="padding:0 9px 30px;">
                      {bx_box(*it, w=w, big=big) if len(it) == 2 else bx_box(it[0], it[2], w, label=it[1])}
                    </td>
""" for it in items[r:r + 2])
        rows += f"                <tr>\n{cells}                </tr>\n"
    return f"""
          <!-- ═══════════ BLOCK: {name} · pieces in little book boxes, two by two ═══════════ -->
          <tr>
            <td class="pxs" align="center" bgcolor="{HL_CREAM}" style="padding:{pad}; background-color:{HL_CREAM};">
              <table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0">
{rows}              </table>
            </td>
          </tr>
"""

def bx_title(eb, title, sub=None, pad="8px 48px 24px"):
    return block("TITLE · " + eb, star(mb=14, color=GOLD) + eyebrow(eb, mb=8)
                 + f'<p class="display" style="margin:0 0 {8 if sub else 0}px; font-family:{DISPLAY}; font-size:30px; line-height:34px; color:{INK};">{title}</p>'
                 + (f'<p class="display" style="margin:0; font-family:{DISPLAY}; font-size:17px; line-height:23px; font-style:italic; color:#77726A;">{sub}</p>' if sub else ""),
                 pad=pad, bg=HL_CREAM)

doc("camp-k2-sallys-edit-bookbox.html", status=DRAFT, code="K2", flow="Campaign", pos="Sally’s Edit · the book box",
    when="Tue Dec 15, 10:00", card="Campaign · Sally’s Edit · the book box · Tue Dec 15",
    title="Sally’s Edit: Open it slowly", subject="Sally’s Edit: What’s Inside the Box ✨ 20% off",
    subject_b="Open it slowly ✨", preheader="The pieces I’d tuck inside a book box this year, 20% off.",
    logic=["Audience: Engaged 90 (Vault + SALT contacts who opened or clicked), minus Do not send. Smart Sending on.",
           "7HGIFT20: 20% off, applied automatically at checkout (checked in the site's cart on Dec 15).",
           "Hero: an animated GIF of our book box opening (1.2 MB). Outlook for Windows shows its first frame, the closed box with the title."],
    notes=["The two pieces in the video are on the site: the pear lab diamond studs (E015) and the three-stone bezel ring (R037).",
           "Six more in the same shapes (pears, ovals, bezels), all in stock on the site; Sally can swap any of them.",
           "No shipping cut-off date: Sally has not confirmed one."],
    body=ribbon("Every gift arrives in a book box")
    + f"""
          <!-- ═══════════ BLOCK: HERO · the book box opening (GIF; first frame: the closed box) ═══════════ -->
          <tr>
            <td bgcolor="#1C2A22" style="background-color:#1C2A22; line-height:0;"><a href="{HL_SHOP}" target="_blank"><img src="{IMG}bx-hero.gif" width="600" alt="Sally’s Edit: open it slowly. A green 7th &amp; Hill book box opens to pear diamond studs and a three-stone ring" style="display:block; width:100%; max-width:600px; height:auto; border:0;"></a></td>
          </tr>
"""
    + block("LETTER · on cream", f"""              <p class="display" style="margin:0 0 18px; font-family:{DISPLAY}; font-size:19px; line-height:27px; color:{INK};">The best part of a gift is the second before you see it: the weight of the box in your hands, the cover lifting like the first page of a book, the velvet underneath.</p>
              <p class="display" style="margin:0; font-family:{DISPLAY}; font-size:19px; line-height:27px; color:{INK};">That&rsquo;s why every piece of mine arrives in a book box, made to stay on a shelf long after the ribbon is gone. Here is what I&rsquo;d tuck inside this year.</p>
""", pad="40px 48px 30px", bg=HL_CREAM)
    + bx_title("In this box", "Pears and a trio of ovals", pad="0 48px 24px")
    + bx_pairs("IN THIS BOX · the two pieces in the video", BX_IN_BOX, 262, "0 21px 8px", big=True)
    + block("THE 20% · on deep green", f"""              <table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0">
                <tr><td align="center" bgcolor="{HL_GREEN}" style="background-color:{HL_GREEN}; padding:6px;">
                  <table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0"><tr>
                  <td align="center" style="border:1px solid {GOLD_L}; padding:20px 20px 18px;">
                  {eyebrow("For the holidays", mb=6, color=GOLD_L)}
                  <p class="display" style="margin:0 0 12px; font-family:{DISPLAY}; font-size:30px; line-height:34px; color:{IVORY};">20% off every box</p>
                  <table role="presentation" cellpadding="0" cellspacing="0" border="0" align="center" style="margin:0 auto 10px;"><tr>
                    <td align="center" style="border:1px dashed {GOLD_L}; padding:10px 24px;">{code_link(IVORY, code=HL_CODE)}</td>
                  </tr></table>
                  <p class="sans" style="margin:0; font-family:{SANS}; font-size:11px; line-height:16px; color:{NDIM};">Applied automatically at checkout.</p>
                  </td></tr></table>
                </td></tr>
              </table>
""", pad="4px 56px 34px", bg=HL_CREAM)
    + bx_title("Six more to tuck inside", "Pears, ovals &amp; bezels", "The shapes I keep coming back to this winter.", pad="4px 48px 26px")
    + bx_pairs("SIX MORE · in the same shapes", BX_MORE, 262, "0 21px 4px")
    + block("BUTTON", button("Fill your book box", HL_SHOP, bg=HL_GREEN, rim=GOLD_L), pad="6px 64px 36px", bg=HL_CREAM)
    + block("SIGN-OFF · Sally's photo and her handwriting, one picture (stays cream in dark mode)",
            f"""              <img src="{IMG}hl-signoff.jpg" width="600" alt="With love, Sally" style="display:block; width:100%; max-width:600px; height:auto; border:0;">
""", pad="0", cls="", bg=HL_CREAM)
    + cat_line())

# BX variant B (Dec 15): the same hero, letter and 20%, then Sally's own picks (26 pieces she sent) in eight
# moving cells, no frames: each cell cuts between two to four pieces of one theme, the pieces lying on the
# letter's cream. Under each cell its title and every piece's name, each name a link to its page.
# Cells: scripts/edit_cells.py (ec-<key>.gif, edit_cells.json).
EC = json.load(open(os.path.join(ROOT, "scripts", "edit_cells.json")))
EC_ORDER = ["luck", "love", "hers", "wink", "colour", "long", "yard", "state"]

def ec_cell(key):
    c = EC[key]
    names = " &middot; ".join(f'<a href="{i["url"]}" target="_blank" style="color:{SOFT}; text-decoration:none;">{i["name"].replace(" ", "&nbsp;")}</a>' for i in c["items"])
    return f"""<a href="{c["items"][0]["url"]}" target="_blank" style="display:block; line-height:0;"><img src="{IMG}{c["img"]}" width="270" alt="{c["title"]}: {", ".join(i["name"] for i in c["items"])}" style="display:block; width:100%; max-width:270px; height:auto; border:0;"></a>
                      <p class="display pname" style="margin:6px 0 4px; font-family:{DISPLAY}; font-size:23px; line-height:27px; color:{INK};">{c["title"]}</p>
                      <p class="sans" style="margin:0; font-family:{SANS}; font-size:11px; line-height:17px; letter-spacing:0.3px; color:{SOFT};">{names}</p>"""

def ec_grid():
    rows = ""
    for r in range(0, len(EC_ORDER), 2):
        cells = "".join(f"""                    <td width="50%" valign="top" align="center" style="padding:0 6px 34px;">
                      {ec_cell(k)}
                    </td>
""" for k in EC_ORDER[r:r + 2])
        rows += f"                <tr>\n{cells}                </tr>\n"
    return f"""
          <!-- ═══════════ BLOCK: SALLY'S PICKS · eight moving cells, two by two, each piece's name a link ═══════════ -->
          <tr>
            <td class="pxs" align="center" bgcolor="{HL_CREAM}" style="padding:0 24px 6px; background-color:{HL_CREAM};">
              <table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0">
{rows}              </table>
            </td>
          </tr>
"""

doc("camp-k2-sallys-edit-bookbox-b.html", status=DRAFT, code="K2", flow="Campaign", pos="Sally’s Edit · the book box · variant B",
    when="Tue Dec 15, 10:00", card="Campaign · Sally’s Edit · the book box, variant B (Sally's picks in moving cells) · Tue Dec 15",
    title="Sally’s Edit: Open it slowly", subject="Sally’s Edit: What’s Inside the Box ✨ 20% off",
    subject_b="Open it slowly ✨", preheader="The pieces I’d tuck inside a book box this year, 20% off.",
    logic=["Audience: Engaged 90 (Vault + SALT contacts who opened or clicked), minus Do not send. Smart Sending on.",
           "7HGIFT20: 20% off, applied automatically at checkout (checked in the site's cart on Dec 15).",
           "Hero: an animated GIF of our book box opening (1.2 MB). Outlook for Windows shows the first frame of every GIF: the closed box, and each cell's first piece."],
    notes=["Sally's 26 picks (Dec 15) in eight cells: luck, love, hers alone, with a wink, a little colour, worn long, diamonds by the yard, to be noticed.",
           "A cell's picture opens its first piece; every piece's name under it opens that piece.",
           "Variant A (the pieces in little green book boxes) stays as camp-k2-sallys-edit-bookbox.html."],
    body=ribbon("Every gift arrives in a book box")
    + f"""
          <!-- ═══════════ BLOCK: HERO · the book box opening (GIF; first frame: the closed box) ═══════════ -->
          <tr>
            <td bgcolor="#1C2A22" style="background-color:#1C2A22; line-height:0;"><a href="{HL_SHOP}" target="_blank"><img src="{IMG}bx-hero.gif" width="600" alt="Sally’s Edit: open it slowly. A green 7th &amp; Hill book box opens to pear diamond studs and a three-stone ring" style="display:block; width:100%; max-width:600px; height:auto; border:0;"></a></td>
          </tr>
"""
    + block("LETTER · on cream", f"""              <p class="display" style="margin:0 0 18px; font-family:{DISPLAY}; font-size:19px; line-height:27px; color:{INK};">The best part of a gift is the second before you see it: the weight of the box in your hands, the cover lifting like the first page of a book, the velvet underneath.</p>
              <p class="display" style="margin:0; font-family:{DISPLAY}; font-size:19px; line-height:27px; color:{INK};">That&rsquo;s why every piece of mine arrives in a book box, made to stay on a shelf long after the ribbon is gone. Here is what I&rsquo;d tuck inside this year.</p>
""", pad="40px 48px 30px", bg=HL_CREAM)
    + block("THE 20% · on deep green", f"""              <table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0">
                <tr><td align="center" bgcolor="{HL_GREEN}" style="background-color:{HL_GREEN}; padding:6px;">
                  <table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0"><tr>
                  <td align="center" style="border:1px solid {GOLD_L}; padding:20px 20px 18px;">
                  {eyebrow("For the holidays", mb=6, color=GOLD_L)}
                  <p class="display" style="margin:0 0 12px; font-family:{DISPLAY}; font-size:30px; line-height:34px; color:{IVORY};">20% off every box</p>
                  <table role="presentation" cellpadding="0" cellspacing="0" border="0" align="center" style="margin:0 auto 10px;"><tr>
                    <td align="center" style="border:1px dashed {GOLD_L}; padding:10px 24px;">{code_link(IVORY, code=HL_CODE)}</td>
                  </tr></table>
                  <p class="sans" style="margin:0; font-family:{SANS}; font-size:11px; line-height:16px; color:{NDIM};">Applied automatically at checkout.</p>
                  </td></tr></table>
                </td></tr>
              </table>
""", pad="0 56px 34px", bg=HL_CREAM)
    + bx_title("Sally&rsquo;s Edit", "What I&rsquo;d tuck inside", "Tap a name to see the piece.", pad="4px 48px 22px")
    + ec_grid()
    + block("BUTTON", button("Fill your book box", HL_SHOP, bg=HL_GREEN, rim=GOLD_L), pad="0 64px 36px", bg=HL_CREAM)
    + block("SIGN-OFF · Sally's photo and her handwriting, one picture (stays cream in dark mode)",
            f"""              <img src="{IMG}hl-signoff.jpg" width="600" alt="With love, Sally" style="display:block; width:100%; max-width:600px; height:auto; border:0;">
""", pad="0", cls="", bg=HL_CREAM)
    + cat_line())

# ═════════════════════════ STAGE 4 · by Tue Nov 24 ═════════════════════════
SALE_NOTES = ["Sale series: three letters, one look each (private note, the sale, the last word). For New Year, Valentine's,",
              "Mother's Day or a flash sale, reuse one of them and change the offer block and the pieces.",
              "Calm on purpose: no red, no countdown timers, no Shop now.",
              "Black Friday: 20% off with code HOLIDAY20 at checkout (Shopify, specific collections), from Wed Nov 25 evening until midnight Tue Dec 1.",
              "Not included: tennis necklaces and the She Served, She Matters collection (charity); Mahjong waits for Chloe. Hence 'Some exclusions may apply'."]

SALE = dict(status=READY, flow="Sale template", pos="Black Friday", notes=SALE_NOTES, fine=EXCLUDE)

# S1 · private: close-up photo, Sally's note, the offer framed in gold, three pieces
doc("camp-s1-vault-early-access.html", **SALE, code="S1", when="Wed Nov 25, 18:00",
    card="Campaign · Black Friday is here · Wed Nov 25, 18:00", title="A little something to treasure",
    subject="A little something to treasure—Black Friday is here. ✨", preheader="Find a piece to gift—or make your own.",
    logic=["Audience: Vault list plus SALT contacts who opened or clicked T1 (same as K3)."],
    body=hero("hero-locket-closeup.jpg", "The Talisman Keepsake Locket, a gold capsule set with diamonds, worn", SITE_SET["N006"]["url"])
    + title_block("Black Friday", "A little something to treasure")
    + sally_note("Our Black Friday event is here. Whether you&rsquo;re choosing a thoughtful gift or a piece you&rsquo;ve had your eye on, "
                 "we hope you find something special to treasure for years to come.<br><br>"
                 "Explore the collection and discover a piece to gift, keep, or make your own.",
                 after="The necklace featured reveals a hidden compartment, perfect for cherishing personal keepsakes.").replace("padding:28px 56px 34px", "padding:0 56px 30px")
    + code_card("20% off fine jewelry until midnight, December 1.")
    + grid("PIECES", [18, 14, 21])
    + cta("Step inside", DISCOUNT + "?redirect=/collections", pad="16px 64px 40px"))

# S2 · the sale: model photo, the offer in the dark band, a collage with moving cells
doc("camp-s2-black-friday.html", **SALE, code="S2", when="Fri Nov 27, 10:00",
    card="Campaign · Black Friday · Fri Nov 27, 10:00", title="20% OFF Black Friday Sale",
    subject="Sally picked these with you in mind (+ 20% off for Black Friday!) 🎁",
    preheader="Our Black Friday Fine Jewelry Event is happening now—see what I pulled for you! ✨",
    logic=["Audience: Vault list plus SALT contacts who opened or clicked T1 (same as K3 and S1)."],
    body=hero("hero-water-lilies.jpg", "A woman in a pale blue dress lying by a lily pond, wearing a heart charm necklace, a medallion and a gold bracelet", DISCOUNT)
    + night("OFFER · swap for each sale",
        # Sally's headline (Nov 27): 20% OFF in capitals, the shop's name under it
        h1("20% OFF Black Friday Sale", mb=12, color=IVORY, size_=37)
        + eyebrow("7th &amp; Hill Fine Jewelry", mb=14, color=GOLD_L)
        + p("Until midnight, December 1.", mb=0, color=NDIM)
        + code_box(dark=True),
        pad="34px 56px 40px")
    # Sally's ten pieces (Nov 26), two per cell, cross-fading around her compass photo
    + heading("Sally’s picks", "A few I pulled for you", pad="34px 40px 22px")
    + collage("PIECES", ("s2-medallions", "s2-charms"), ("feature-compass.jpg", "A zodiac compass pendant and a pavé horn pendant on green velvet", SITE + "/collections/talismans-medallions"), ("s2-rings", "s2-sparkle", "s2-pendants"), feature_side="left")
    + cta("Step inside", DISCOUNT + "?redirect=/collections")
    + trust_strip())

# S3 · the last word: a letter on the desk, short, pieces with names
doc("camp-s3-last-day.html", **SALE, code="S3", when="Tue Dec 1",
    card="Campaign · last day of the sale · Tue Dec 1", title="Today is the last day",
    subject="Last Day: Sally’s 20% Off Fine Jewelry Ends Tonight ✨", preheader="The sale ends tonight at midnight.",
    logic=["Audience: Engaged 90, minus Do not send · SALT waves, minus customers who already ordered during the sale."],
    body=hero("hero-envelope-rings.jpg", "Two rings resting on a sealed letter")
    + title_block("The last day", "Today is the last day",
        "Our 20% off ends tonight at midnight. If a piece has been on your mind, this is the moment.")
    + code_card("20% off ends tonight at midnight.")
    # Sally's six pieces (Dec 1), full names as on the site
    + checker("STILL HERE", [("C183", "Medium Serendipity Diamond Talisman Charm"),
                             ("R114", "14K Gold and Diamond Fluted Cigar Band"),
                             ("E089", "Sally Classic Eternity Diamond Hoops"),
                             ("N055", "Extravagant North Star Diamond Necklace"),
                             ("R099", "14K Gold and Diamond Cushion Signet Ring"),
                             ("E099", "Baguette Diamond Bezel Set Rectangular Studs")])
    + cta("Step inside", DISCOUNT + "?redirect=/collections", pad="0 64px 40px"))

doc("camp-dyo-design-your-own.html", status=DRAFT, code="DYO", flow="Campaign", pos="whole list",
    when="Tue Jan 12", card="Campaign · Design Your Own · Tue Jan 12, after the holidays",
    title="Design your own", subject="Some Pieces Don't Exist Yet ✨", preheader="Let's make yours together.",
    body=hero("hero-necklaces-book.jpg", "Gold necklaces resting on an old green leather book")
    + title_block("Design your own", "Listen. Design. Adorn.",
        "Some pieces don&rsquo;t exist yet. We can make yours together, one on one.")
    + night("THREE STEPS",
        night_list([
            ("Listen", "Send me your idea, a photo, the story behind it."),
            ("Design", "I sketch it, and you choose the gold, the stones and the details."),
            ("Adorn", "It&rsquo;s made to order, just for you."),
          ], numerals=["i", "ii", "iii"]), pad="34px 56px 40px")
    + heading("Made personal", pad="34px 40px 18px")
    + checker("MADE PERSONAL", [5, 12, 105])
    + cta("Start your design", MAIL + "?subject=Design%20my%20own", pad="4px 64px 8px",
          extra=text_link("See Design Your Own", DYO, mt=20))
    + block("SPACER", "", pad="24px 0 0")
    + cat_line())

doc("camp-k4-gift-guide.html", status="Ready · check the pieces are in stock before sending",
    code="K4", flow="Campaign", pos="whole list", when="Thu Dec 3", card="Campaign · gift guide · Thu Dec 3",
    title="The 7H gift guide", subject="The 7H Gift Guide ✨", preheader="Pieces that can still arrive in time.",
    notes=["Show only pieces that can still arrive: in stock and 7th & Hill Exclusives. Grid below is a placeholder."],
    body=hero("hero-model-sweater.jpg", "A woman between old books wearing a gold enamel pendant, a heart charm necklace and a marquise ring, holding a 7th &amp; Hill bag")
    + title_block("The 7H gift guide", "Gifts that arrive in time",
        "Every piece here is in stock or one of our Exclusives, so it can still arrive before the holidays.")
    + grid("GIFTS", [201, 13, 21, (28, "iLove Smartphone Charm")], cols=2,
           captions=["For the one who keeps your secrets", "For your sister", "For yourself", "For the little ones"])
    + cta("Start a gift", SITE, pad="12px 64px 16px")
    + line("Your jewellery arrives in our luxurious book packaging featuring velvet lining.", pad="0 64px 34px", size_=13, color=SOFT)
    + trust_strip())

EDIT = dict(status=DRAFT, code="K2", flow="Campaign", pos="Sally’s Edit")
# K2 Dec 8 · the first letter after Black Friday: six talismans chosen by the wish they hold.
# The reader looks for her own wish in the grid (that is the hook), the P.S. asks her to reply with it.
WISHES = [("C073", "For luck", "Fortune Horseshoe Medallion", "The horseshoe holds good fortune close."),
          ("C091", "For protection", "Hamsa &amp; Evil Eye Charm", "An open hand and a watchful eye."),
          ("C223", "For love", "Fluted Love Heart", "For the people you carry with you."),
          ("C186", "To find your way", "Lapis Compass Charm", "Wherever the new year takes you."),
          ("C072", "For a fresh start", "Sacred Scarab Medallion", "The ancient sign of renewal."),
          ("C079", "For courage", "Heirloom Royal Crown", "A reminder of your own worth.")]
doc("camp-k2-sallys-edit-dec8.html", **EDIT, when="Tue Dec 8, 10:00", card="Campaign · Sally’s Edit · six wishes · Tue Dec 8, 10:00",
    title="Which wish would you wear?", subject="Sally's Edit: Which Wish Would You Wear? ✨",
    preheader="Six small talismans, and the meaning each one holds.",
    logic=["Audience: Engaged 90 (Vault + SALT contacts who opened or clicked), minus Do not send. Smart Sending on.",
           "The first regular letter after Black Friday: no code, no sale."],
    notes=["Hook: the reader finds her own wish among the six. The P.S. invites a reply (good for deliverability, and a conversation with Sally).",
           "Pieces are a proposal: Sally can swap any of the six, the wishes and lines stay."],
    body=masthead("", "")
    + hero("hero-charms-green-book.jpg", "Gold talismans and pendants laid across a green leather book", SITE + "/collections/talismans-medallions")
    + sally_note("Every piece I design begins with a wish: for luck, for love, for the way home. As the year turns, "
                 "these are the six small talismans I&rsquo;d choose, and what each one quietly holds. Which one is yours?")
    + heading("Six small talismans", "Which wish would you wear?", pad="4px 40px 26px")
    + wish_grid("SIX WISHES", WISHES)
    + night("A TALISMAN", quote("A talisman is a wish<br>you can wear.", mb=24)
            + button("Find your talisman", SITE + "/collections/talismans-medallions"), pad="38px 56px 42px")
    + block("P.S. · Sally", p(f'<span style="color:{INK};">P.S.</span> Tell me your wish for the year ahead. Just reply to this email: '
                              "I read every note, and I&rsquo;ll help you find its talisman.", mb=0, size_=15, lh=25), pad="32px 56px 30px")
    + cat_line())
# The first letter to the warm list (Vault + SALT contacts who opened or clicked T1): who Sally is,
# nine pieces to give, and a first nudge towards the holidays. None of T1's nine pieces repeat here.
FIRST_GIFTS = [("C034", "Personalized Gemstone Pendant"), ("C102", "I Want To Be With You Always Medallion"), ("C113", "Longevity Amulet Locket"),
               ("C123", "Moon Tarot Pendant"), ("C003", "Spinning Engraved Pendant"), ("R003", "Heirloom Date Ring"),
               ("N030", "Pinky Promise Necklace"), ("R032", "Seamless Baguette Ring"), ("B007", "Sally Bangle")]
FIRST_FOR = ["For something personal", "For someone you love", "For a wish that lasts",
             "For the dreamer", "For a story only you know", "For a year to remember",
             "For your best friend", "For a quiet sparkle", "For every day"]
doc("camp-k2-sallys-edit-gifts.html", **EDIT, when="Next to send: the first letter to the warm list",
    card="Campaign · Sally’s Edit · gifts that hold a story · first letter to the warm list",
    title="Sally&rsquo;s Edit", subject="The gifts I’d give this season", preheader="Nine pieces that hold a story, chosen by Sally.",
    logic=["Audience: Vault list plus SALT contacts who opened or clicked T1. The first campaign the warm list receives.",
           "Send on a weekday morning, 10:00 Toronto time. Smart Sending on."],
    notes=["Introduction, nine giftable pieces with a line for whom, and the first nudge towards the holidays.",
           "The nine are Sally's own picks. No prices, no countdown."],
    body=masthead("", "")
    + hero("hero-pendant-book.jpg", "An enamel pendant resting on a gilded book", SITE + "/collections/talismans-medallions")
    + sally_note("I&rsquo;m Sally, the designer behind 7th &amp; Hill. Every piece is made in solid 14 karat gold to mean something: "
                 "a name, a date, a small wish. With the holidays close, these are the nine I&rsquo;d give, and maybe one I&rsquo;d keep.")
    + grid("NINE TO GIVE · named pieces with who they are for", FIRST_GIFTS, captions=FIRST_FOR)
    + cta("Start a gift", SITE, pad="12px 64px 16px")
    + line("In-stock pieces ship in 1 to 2 business days. Your jewellery arrives in our luxurious book packaging featuring velvet lining.",
           pad="0 64px 34px", size_=13, color=SOFT)
    + cat_line())
doc("camp-k2-sallys-edit-spare.html", **EDIT, when="No date yet (spare layout)", card="Campaign · Sally’s Edit · spare layout, no date yet",
    title="Sally&rsquo;s Edit", subject="Sally's Edit: The Piece of the Week ✨", preheader="One piece, and the story behind it.",
    notes=["Alternative layout: one piece. Sally writes the two lines about it; nothing is invented for her."],
    body=masthead("", "")
    + hero("hero-locket-closeup.jpg", "A gold capsule locket set with diamonds, worn", SITE + "/collections/talismans-medallions")
    + title_block("The piece of the week", "[Name of the piece]", "[Two lines from Sally about this piece.]", pt=18)
    + cta("View the piece", SITE + "/collections/talismans-medallions", pad="0 64px 34px")
    + heading("Wear it with")
    + grid("WEAR IT WITH", [13, 16, (23, "Signature Toggle Charm")])
    + cat_line())

doc("camp-lc-last-call.html", status=DRAFT, code="LC", flow="Campaign", pos="whole list", when="Tue Dec 15",
    card="Campaign · last call · Tue Dec 15", title="Last call for in-stock pieces", subject="Last Call for In-Stock Pieces ✨",
    preheader="Order by Dec 17 and it arrives in time.",
    notes=["Pieces: in-stock only (placeholders below)."],
    body=hero("hero-bookbox-library.jpg", "Green 7th &amp; Hill book boxes, lined in velvet, in a library")
    + title_block("Last call", "Last call for in-stock pieces",
        "In-stock pieces ordered by Dec 17 ship in 1 to 2 business days and arrive in time for the holidays.")
    + collage("IN STOCK", (16, 13), ("feature-locket.jpg", "Talisman Keepsake Locket, worn", P[201]["url"]), ("rings", 28, 31))
    + cta("Start a gift", SITE, pad="6px 64px 16px")
    + line("Your jewellery arrives in our luxurious book packaging featuring velvet lining.", pad="0 64px 30px", size_=13, color=SOFT)
    + trust_strip())

doc("camp-hn-holiday-note.html", status=DRAFT, code="HN", flow="Campaign", pos="whole list", when="Thu Dec 24",
    card="Campaign · holiday note · Thu Dec 24", title="A holiday note from Sally", subject="A Holiday Note from Sally ✨",
    preheader="Thank you, from the workbench.",
    notes=["No selling and no button to buy. Holiday wording for all clients."],
    body=hero("hero-sally-velvet.jpg", "Sally Brooks in black velvet")
    + title_block(None, "A holiday note from Sally")
    + letter([HI,
              "This year, thank you. For the stories you shared with me, for the pieces you chose for the people you love, and for every note you sent back.",
              "Whatever you celebrate, I hope these days are warm and unhurried.",
              "See you in the new year."])
    + picture("THE BOOK BOX", "story-bookbox.jpg", 488, 364, "The green 7th &amp; Hill book box, lined in velvet", pad="0 64px 40px"))


# XG · a little extra for the holidays. The welcome gift went from 15% to 20% on Dec 13; the 13 people who joined
# before that got WELCOME7H15 in W1. No correction and no strike-through: this is a holiday gift from Sally to her
# first Vault members, in its own look (burgundy velvet, a gift tag, the wax seal), carrying WELCOME7H20.
XG_RED = "#701420"     # the velvet and the wax seal
XG_RED_L = "#B4646C"   # the button's inner rim
XG_CREAM = "#FBF7EF"   # the tag's paper
XG_PICKS = [("E072", "Under the tree", "Diamond Sprinkle Star Earrings", "A little starlight, every day."),
            ("E026", "Never taken off", "Floating Drop Diamond Huggies", "Small enough to sleep in."),
            ("N053", "For her", "Reversible Black &amp; White Diamond Heart", "Two hearts in one, worn either way."),
            ("E077", "For yourself", "Baguette Diamond Picket Studs", "The studs that go with everything.")]

def xg_tag():
    """The gift code as a second tag: cream card, burgundy frame, To/From lines, the code in a dashed box."""
    to = greet(f"{FN}", "you")
    row = lambda k, v: (f'<tr><td width="58" align="left" style="padding:0 0 8px; font-family:{SANS}; font-size:11px; line-height:22px; letter-spacing:2.5px; text-transform:uppercase; color:{GOLD};">{k}</td>'
                        f'<td align="left" style="padding:0 0 8px; border-bottom:1px solid #E3D7C3; font-family:{DISPLAY}; font-size:22px; line-height:22px; font-style:italic; color:{INK};">{v}</td></tr>')
    return block("THE GIFT TAG · the code WELCOME7H20 on burgundy", f"""              <table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0">
                <tr><td align="center" bgcolor="{XG_RED}" style="background-color:{XG_RED}; padding:7px;">
                  <table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0"><tr>
                  <td align="center" bgcolor="{XG_CREAM}" style="background-color:{XG_CREAM}; border:1px solid {GOLD_L}; padding:24px 26px 22px;">
                    <table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0" style="margin:0 0 18px;">
                      {row("To", to)}
                      {row("From", "Sally")}
                    </table>
                    <p class="display" style="margin:0 0 14px; font-family:{DISPLAY}; font-size:30px; line-height:34px; color:{XG_RED};">20% off your first piece</p>
                    <table role="presentation" cellpadding="0" cellspacing="0" border="0" align="center" style="margin:0 auto 12px;"><tr>
                      <td align="center" style="border:1px dashed {XG_RED}; padding:12px 24px;"><a href="{WELCOME_LINK}" target="_blank" style="font-family:{SANS}; font-size:20px; line-height:24px; font-weight:500; letter-spacing:5px; color:{XG_RED}; text-decoration:none;">{WELCOME_CODE}</a></td>
                    </tr></table>
                    <p class="sans" style="margin:0; font-family:{SANS}; font-size:12px; line-height:18px; color:{SOFT};">Tap the code to shop with it applied, or enter it at checkout.</p>
                  </td></tr></table>
                </td></tr>
              </table>
""", pad="4px 56px 34px", bg=XG_CREAM)

doc("camp-xg-little-extra.html", status=DRAFT, code="XG", flow="Campaign", pos="13 early Vault members",
    when="Once, as soon as Sally has the segment",
    card="Campaign · a little extra · the 13 first Vault members",
    title="A little extra, just for you", subject="A little extra, just for you 🎁",
    subject_b="I tucked something under the tree for you", preheader="Something I tucked under the tree for my first Vault members.",
    reason=VAULT,
    logic=["Audience: a Klaviyo segment of everyone who received W1 (subject \"Your key to the Vault\") before Dec 13, "
           "when W1 still carried WELCOME7H15. Condition 1: Received Email, where Subject equals \"Your key to the Vault\", "
           "at least once, before Dec 13 2026. Condition 2: Placed Order zero times over all time. Should come to about 13 people.",
           "Send once to that segment. Not to the whole list: everyone who joins from Dec 13 already gets 20% in W1.",
           "WELCOME7H15 keeps working in Shopify, so the first letter they got stays true."],
    notes=["A holiday gift, not a correction: no mention of 15%. Code WELCOME7H20 (20% off the first order); the code and the button apply it.",
           "Hero: scripts/little_extra.py draws the gift tag on velvet (xg-hero.jpg).",
           "While the holiday code 7HGIFT20 is applied automatically, the site already takes 20% off; codes do not stack."],
    body=f"""
          <!-- ═══════════ BLOCK: HERO · the gift tag on velvet ═══════════ -->
          <tr>
            <td bgcolor="{XG_RED}" style="background-color:{XG_RED};"><a href="{WELCOME_LINK}" target="_blank"><img src="{IMG}xg-hero.jpg" width="600" alt="A cream gift tag on burgundy velvet: a little extra, tucked under the tree" style="display:block; width:100%; height:auto; border:0;"></a></td>
          </tr>
"""
    + block("SPACER", "", pad="30px 0 0", bg=XG_CREAM)
    + letter([HI,
              "You were one of the very first to join the 7H Vault, and before the year is out I wanted to say thank you properly.",
              "So I&rsquo;ve tucked a little extra under the tree for you: 20% off your first piece. For someone you love, or just for you."],
             sign=False, pad="0 48px 26px", bg=XG_CREAM)
    + xg_tag()
    + block("PICKS HEADING", star(mb=14, color=GOLD) + eyebrow("A few I&rsquo;d wrap first", mb=0), pad="10px 40px 24px", bg=XG_CREAM)
    + wish_grid("A FEW I'D WRAP FIRST", XG_PICKS).replace('<td class="pxs" align="center" style="', f'<td class="pxs" align="center" bgcolor="{XG_CREAM}" style="background-color:{XG_CREAM}; ', 1)
    + block("BUTTON", button("Open my gift", WELCOME_LINK, bg=XG_RED, rim=XG_RED_L), pad="8px 64px 34px", bg=XG_CREAM)
    + block("P.S.", p("<span style=\"color:#2E2A26;\">P.S.</span> Thank you for being here from the very start. Happy holidays, from my workbench to your home.", mb=0, size_=14, lh=23, align="left"), pad="0 40px 10px", align="left", bg=XG_CREAM)
    + signature(pad="0 40px 34px", bg=XG_CREAM))

# ───────── blocks/ (paste-ready snippets) and the catalog list
B_DIR = os.path.join(ROOT, "blocks"); os.makedirs(B_DIR, exist_ok=True)
for fn in os.listdir(B_DIR):
    if fn.endswith(".html"):
        os.remove(os.path.join(B_DIR, fn))
SNIPS = {
    "collage.html": ("Two small pieces stacked + one large photo, then three in a row.", collage("PIECES", ("rings", 2), ("feature-hands.jpg", "Rings worn on the hand", SHOP), (24, 13, "earrings"))),
    "grid.html": ("Pieces in rows of three with names.", grid("PIECES", [13, 16, 21])),
    "pieces-with-names.html": ("Rows of photo + name, sides alternate.", checker("PIECES", [5, 12, 7])),
    "facts.html": ("Facts Sally confirmed: gold, timing, delivery, care.", facts("WORTH KNOWING", FACTS_W4)),
    "letter-and-signature.html": ("Sally's words beside her portrait, signed.", letter([HI, "[Sally's words]"])),
    "facts-band.html": ("Facts in the dark band.", facts_band(FACTS_W4)),
    "night-quote.html": ("Dark band with a quote.", night("QUOTE", quote("[Quote]"), pad="34px 56px 38px")),
    "find-your-place.html": ("Ten collection tiles: five charm collections, then the rest.", find_your_piece("Find your place", CATS_W1)),
    "trust-strip.html": ("Solid gold · Book box · Duties.", trust_strip()),
}
for fn, (desc, html) in SNIPS.items():
    with open(os.path.join(B_DIR, fn), "w") as fh:
        fh.write(f"<!--\n  7th & Hill · snippet: {desc}\n  Paste between the top bar and the footer of any template.\n-->{html}")
with open(os.path.join(B_DIR, "catalog.md"), "w") as fh:
    fh.write("# 7th & Hill · pieces used in the letters\n\nNumber = key in `assets/catalog.json`, used in `scripts/compose.py`. "
             "1 to 32: photo catalog. 101+: extra packshots. 201+: worn photos.\n\n| # | Piece | Image | Link |\n|---|---|---|---|\n")
    for k in sorted(P):
        fh.write(f"| {k} | {P[k]['name'].replace('&amp;', '&')} | {P[k]['img']} | {P[k]['url']} |\n")

# remove letters this script no longer writes
for fn in os.listdir(os.path.join(ROOT, "templates")):
    if fn.endswith(".html") and fn not in WRITTEN:
        os.remove(os.path.join(ROOT, "templates", fn))
print(f"{len(WRITTEN)} letters written")
