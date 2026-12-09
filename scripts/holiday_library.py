"""Images for HL, Sally's Holiday Edit (Thu Dec 10): the hero with its script title and button,
the numbered flat-lay of the pieces on an open book, and the handwritten sign-off.

    python3 scripts/holiday_library.py

Pieces: assets/photos/onwhite/<code>.jpg (the site's photo on white). Their order in PIECES is the
number on the flat-lay and in the letter's contents list (compose.py reads HL_PIECES from here).
The flat-lay is drawn (velvet, book, candle, ribbon, cedar); a generated photo of the empty set can
replace the drawing later: pass it as the background and keep the piece positions.
"""
import math, random, sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parent.parent
R = ROOT / "assets" / "photos" / "onwhite"
F = ROOT / "assets" / "fonts"
OUT = ROOT / "assets" / "images"
HERO_SRC = ROOT / "assets" / "photos" / "holiday-edit-hero.jpg"   # the photo the user sends; sally-velvet until then
STANDIN = ROOT / "assets" / "photos" / "sally-velvet.jpg"


def font(n, s, w=None):
    f = ImageFont.truetype(str(F / n), s)
    if w:
        try: f.set_variation_by_axes([w])
        except Exception: pass
    return f

def flatlay():
    random.seed(7); np.random.seed(7)
    W,H=1200,1400
    def font(n,s,w=None):
        f=ImageFont.truetype(str(F / n),s)
        if w:
            try: f.set_variation_by_axes([w])
            except Exception: pass
        return f
    # --- velvet
    y,x=np.mgrid[0:H,0:W].astype(np.float32)
    base=np.array([28,48,38],np.float32)
    folds=np.zeros((H,W),np.float32)
    for _ in range(14):
        a=random.uniform(-0.6,0.6); c=random.uniform(-400,1600); wdt=random.uniform(30,140)
        d=(x*math.sin(a)+y*math.cos(a)-c)
        folds+=np.exp(-(d/wdt)**2)*random.uniform(-0.25,0.35)
    vign=1-0.55*(((x-W/2)/(W*0.75))**2+((y-H/2)/(H*0.75))**2)
    noise=np.random.normal(0,6,(H,W)).astype(np.float32)
    img=np.clip(base[None,None,:]*(1+folds[...,None])*vign[...,None]+noise[...,None],0,255)
    # warm candle light top right
    glow=np.exp(-(((x-1030)/520)**2+((y-170)/520)**2))
    img=img+glow[...,None]*np.array([70,48,18])
    im=Image.fromarray(np.clip(img,0,255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.2))
    def shadowed(layer, off=(10,14), blur=14, op=150):
        a=layer.split()[-1]
        sh=Image.new('RGBA',layer.size,(0,0,0,0)); sh.putalpha(a.point(lambda v: v*op//255))
        sh=sh.filter(ImageFilter.GaussianBlur(blur))
        return sh
    def paste_rgba(dst, layer, pos=(0,0), off=(10,14), blur=14, op=150):
        sh=shadowed(layer,off,blur,op)
        dst.alpha_composite(sh,(pos[0]+off[0],pos[1]+off[1])); dst.alpha_composite(layer,pos)
    im=im.convert('RGBA')
    # --- book (open), slightly rotated
    bk=Image.new('RGBA',(1000,700),(0,0,0,0)); d=ImageDraw.Draw(bk)
    d.rounded_rectangle((0,10,1000,690),18,fill=(74,44,30,255))   # leather cover
    d.rounded_rectangle((8,18,992,682),14,outline=(140,104,58,255),width=3)
    pg=np.zeros((650,960,4),np.float32)
    py,px=np.mgrid[0:650,0:960].astype(np.float32)
    paper=np.array([238,229,210],np.float32)
    sp=np.abs(px-480)/480
    shade=0.80+0.20*np.clip(sp*3.2,0,1)      # darker near the spine
    edge=1-0.10*np.clip((sp-0.85)*7,0,1)
    pg[...,:3]=paper*(shade*edge)[...,None]+np.random.normal(0,3,(650,960,1))
    pg[...,3]=255
    pages=Image.fromarray(np.clip(pg,0,255).astype(np.uint8),'RGBA')
    dp=ImageDraw.Draw(pages)
    txt=font('Cormorant[wght].ttf',15)
    lorem="the light came late that evening and the snow kept falling on the corner of seventh and hill where the old shop stood with its windows lit "
    for side in (0,1):
        x0=40+side*500
        for i,ly in enumerate(range(70,600,22)):
            if random.random()<0.06: continue
            s=(lorem*3)[random.randint(0,60):][:52]
            dp.text((x0,ly),s,font=txt,fill=(190,178,156))
        dp.text((x0+170,30),'CHAPTER  XII' if side==0 else 'THE  GIFT',font=font('Cormorant[wght].ttf',16),fill=(160,140,110))
        dp.text((x0+200,615),str(212+side),font=font('Cormorant-Italic[wght].ttf',18),fill=(160,140,110))
    # ribbon bookmark
    dp.rectangle((470,0,490,640),fill=(36,66,50))
    bk.alpha_composite(pages,(20,25))
    d=ImageDraw.Draw(bk); d.line((500,25,500,675),fill=(150,128,96),width=2)
    bk=bk.rotate(-4,resample=Image.BICUBIC,expand=True)
    BX,BY=70,250
    paste_rgba(im,bk,(BX,BY),off=(16,22),blur=22,op=170)
    # --- letter bottom-left (cream laid paper with handwriting)
    lt=Image.new('RGBA',(430,300),(243,236,222,255)); dl=ImageDraw.Draw(lt)
    for yy in range(0,300,6): dl.line((0,yy,430,yy),fill=(236,228,212))
    hw=font('LaBelleAurore.ttf',26)
    for i,s in enumerate(['My dearest,','a few small things','I would love to see','unwrapped this year...']):
        dl.text((30,30+i*48),s,font=hw,fill=(70,60,52))
    lt=lt.rotate(7,resample=Image.BICUBIC,expand=True)
    paste_rgba(im,lt,(-40,1040),blur=12,op=140)
    # --- linen napkin bottom right
    ln=Image.new('RGBA',(520,330),(230,222,206,255)); dn=ImageDraw.Draw(ln)
    for xx in range(0,520,4): dn.line((xx,0,xx,330),fill=(224,215,198))
    for yy in range(0,330,4): dn.line((0,yy,520,yy),fill=(226,217,200))
    ln=ln.rotate(-8,resample=Image.BICUBIC,expand=True)
    paste_rgba(im,ln,(640,1020),blur=12,op=130)
    # --- cedar sprigs
    def sprig(d,x0,y0,ang,length,col=(46,84,52)):
        pts=[]
        for i in range(30):
            t=i/29; xx=x0+math.cos(ang)*length*t+math.sin(t*3)*8; yy=y0+math.sin(ang)*length*t
            pts.append((xx,yy))
        d.line(pts,fill=(70,52,38),width=4)
        for i,(xx,yy) in enumerate(pts[2:]):
            for s in (-1,1):
                a=ang+s*0.9; L=26*(1-i/40)
                d.line((xx,yy,xx+math.cos(a)*L,yy+math.sin(a)*L),fill=col,width=7)
                d.line((xx,yy,xx+math.cos(a)*L*0.8,yy+math.sin(a)*L*0.8),fill=(84,128,84),width=2)
    lay=Image.new('RGBA',(W,H),(0,0,0,0)); dd=ImageDraw.Draw(lay)
    sprig(dd,40,60,0.55,330); sprig(dd,120,30,0.15,260,(40,76,48))
    sprig(dd,1180,980,2.6,300); 
    for (bx,by) in [(150,170),(175,190),(160,215),(1040,1080),(1065,1060)]:
        dd.ellipse((bx-11,by-11,bx+11,by+11),fill=(245,242,236)); dd.ellipse((bx-5,by-7,bx,by-2),fill=(255,255,255))
    paste_rgba(im,lay,(0,0),off=(6,9),blur=7,op=150)
    # --- ribbon (ivory silk) curling across top
    rb=Image.new('RGBA',(W,H),(0,0,0,0)); dr=ImageDraw.Draw(rb)
    pts=[(330+t*6.5, 130+55*math.sin(t/16)+t*0.3) for t in range(0,105)]
    for i in range(len(pts)-1):
        tw=abs(math.cos(i/9))  # twisting silk: width and sheen change
        w=int(10+22*tw); c=int(214+30*tw)
        dr.line([pts[i],pts[i+1]],fill=(c,c-8,c-26,255),width=w)
    paste_rgba(im,rb,(0,0),off=(8,12),blur=9,op=120)
    # --- candle in brass holder top right
    cd=Image.new('RGBA',(W,H),(0,0,0,0)); dc=ImageDraw.Draw(cd)
    cx,cy=1060,160
    dc.ellipse((cx-95,cy-95,cx+95,cy+95),fill=(150,112,52,255)); dc.ellipse((cx-80,cy-80,cx+80,cy+80),fill=(176,136,70,255))
    dc.ellipse((cx-55,cy-55,cx+55,cy+55),fill=(236,222,190,255)); dc.ellipse((cx-40,cy-40,cx+40,cy+40),fill=(246,236,210,255))
    dc.ellipse((cx-5,cy-5,cx+5,cy+5),fill=(40,30,20,255))
    paste_rgba(im,cd,(0,0),blur=16,op=160)
    fl=Image.new('RGBA',(W,H),(0,0,0,0)); df=ImageDraw.Draw(fl)
    for r,a in [(70,40),(40,80),(18,200)]:
        df.ellipse((cx-r,cy-r-6,cx+r,cy+r-6),fill=(255,196,110,a))
    im.alpha_composite(fl.filter(ImageFilter.GaussianBlur(10)))
    # --- wax seal + brass compass (prop)
    sl=Image.new('RGBA',(W,H),(0,0,0,0)); ds=ImageDraw.Draw(sl)
    def star(d,cx,cy,r1,r2,fill,n=8):
        p=[]
        for i in range(n*2):
            r=r1 if i%2==0 else r2; a=math.pi*i/n-math.pi/2
            p.append((cx+r*math.cos(a),cy+r*math.sin(a)))
        d.polygon(p,fill=fill)
    sx,sy=990,930
    ds.ellipse((sx-48,sy-44,sx+50,sy+50),fill=(170,128,54,255)); ds.ellipse((sx-36,sy-34,sx+36,sy+36),fill=(150,110,44,255))
    star(ds,sx,sy,26,9,(196,156,80,255))
    # compass
    qx,qy=130,1000
    ds.ellipse((qx-70,qy-70,qx+70,qy+70),fill=(150,112,52,255)); ds.ellipse((qx-58,qy-58,qx+58,qy+58),fill=(232,224,204,255))
    ds.polygon([(qx,qy-48),(qx+8,qy),(qx,qy+48),(qx-8,qy)],fill=(60,50,40,255)); ds.ellipse((qx-6,qy-6,qx+6,qy+6),fill=(176,136,70,255))
    ds.ellipse((qx-10,qy-86,qx+10,qy-66),outline=(150,112,52,255),width=5)
    paste_rgba(im,sl,(0,0),blur=8,op=150)
    # --- blank gift tags
    for (tx,ty,ang) in [(430,1150,-14),(560,85,9)]:
        tg=Image.new('RGBA',(170,95),(0,0,0,0)); dt=ImageDraw.Draw(tg)
        dt.polygon([(28,0),(170,0),(170,95),(28,95),(0,47)],fill=(236,226,204,255))
        dt.ellipse((16,40,30,54),fill=(0,0,0,0)); dt.ellipse((14,38,32,56),outline=(170,128,54,255),width=3)
        tg=tg.rotate(ang,resample=Image.BICUBIC,expand=True)
        paste_rgba(im,tg,(tx,ty),blur=6,op=130)
    # --- jewelry cutouts
    def cut(code,size):
        a=np.asarray(Image.open(R / f'{code}.jpg').convert('RGB')).astype(np.float32)
        h,w,_=a.shape; b=20
        border=np.concatenate([a[:b].reshape(-1,3),a[-b:].reshape(-1,3),a[:,:b].reshape(-1,3),a[:,-b:].reshape(-1,3)])
        a=np.clip(a*(255/np.median(border,0)),0,255)
        ink=np.clip((255-a.min(2)-28)/40,0,1)
        ink=np.maximum(ink, np.clip((a.max(2)-a.min(2)-14)/20,0,1))
        ys,xs=np.nonzero(ink>0.3)
        y0,y1,x0,x1=ys.min(),ys.max(),xs.min(),xs.max()
        rgba=np.dstack([a,ink*255]).astype(np.uint8)[max(0,y0-8):y1+8,max(0,x0-8):x1+8]
        I=Image.fromarray(rgba,'RGBA'); k=size/max(I.size)
        I=I.resize((int(I.size[0]*k),int(I.size[1]*k)),Image.LANCZOS)
        al=I.split()[-1].filter(ImageFilter.GaussianBlur(0.6)); I.putalpha(al)
        return I
    # (code, x, y, size, rotation, number pos dx,dy, on_paper)
    P=PIECES_POS=[('N033',190,330,240,-10),('R059',430,350,140,6),('C158',300,580,190,-18),('R114',450,640,130,0),
       ('C165',690,320,160,12),('B030',560,880,300,-4),('R061',900,370,125,-10),('C156',830,600,165,8),
       ('E072',660,520,110,0),('N055',1000,560,220,14),('C034',200,830,160,-6),('E026',430,470,100,0),
       ('R099',780,820,130,-12),('C235',950,800,160,10),('N053',700,1140,190,-8),('E077',880,1150,110,0),
       ('C073',300,1250,160,6),('E089',1020,1240,170,0)]
    FN=font('Cormorant-Italic[wght].ttf',44,600)
    nums=[]
    for i,(c,x,y,s,r) in enumerate(P,1):
        piece=cut(c,s).rotate(r,resample=Image.BICUBIC,expand=True)
        pos=(int(x-piece.size[0]/2),int(y-piece.size[1]/2))
        paste_rgba(im,piece,pos,off=(5,8),blur=6,op=110)
        nums.append((i,pos[0]+piece.size[0]-6,pos[1]+4))
    # numbers: dark on paper, ivory on velvet
    D=ImageDraw.Draw(im)
    arr=np.asarray(im.convert('L'))
    for i,nx,ny in nums:
        nx=min(nx,W-40); ny=max(ny,10)
        light=arr[min(H-1,ny+12),min(W-1,nx+8)]>150
        D.text((nx,ny),str(i),font=FN,fill=(70,52,34) if light else (238,226,200))
    return im.convert('RGB')


def hero():
    src = HERO_SRC if HERO_SRC.exists() else STANDIN
    im = Image.open(src).convert("RGB")
    W, H = 1200, 1500
    k = max(W / im.width, H / im.height)
    im = im.resize((round(im.width * k), round(im.height * k)), Image.LANCZOS)
    x0 = (im.width - W) // 2; y0 = 0
    im = im.crop((x0, y0, x0 + W, y0 + H))
    # a soft dark veil at the top for the title, and at the bottom for the button
    y = np.linspace(0, 1, H)[:, None, None]
    veil = np.clip(1 - y / 0.30, 0, 1) ** 1.6 * 0.55 + np.clip((y - 0.78) / 0.22, 0, 1) ** 1.5 * 0.35
    a = np.asarray(im).astype(np.float32) * (1 - veil)
    im = Image.fromarray(a.astype(np.uint8))
    d = ImageDraw.Draw(im)
    def centred(text, f, y, fill, track=0):
        if track:
            w = sum(d.textlength(c, font=f) for c in text) + track * (len(text) - 1); x = (W - w) / 2
            for c in text:
                d.text((x, y), c, font=f, fill=fill); x += d.textlength(c, font=f) + track
        else:
            d.text(((W - d.textlength(text, font=f)) / 2, y), text, font=f, fill=fill)
    centred("7TH & HILL  ·  DECEMBER", font("Montserrat[wght].ttf", 24, 500), 62, (226, 204, 160), track=7)
    centred("Sally’s Holiday Edit", font("PinyonScript-Regular.ttf", 128), 92, (246, 239, 226))
    # the button, baked in (the whole image links to the edit)
    f = font("Montserrat[wght].ttf", 25, 500); label = "SHOP THE EDIT"
    tw = sum(d.textlength(c, font=f) for c in label) + 6 * (len(label) - 1)
    bw, bh = tw + 110, 84; bx, by = (W - bw) / 2, H - 150
    d.rectangle((bx, by, bx + bw, by + bh), fill=(88, 116, 78))
    d.rectangle((bx + 6, by + 6, bx + bw - 6, by + bh - 6), outline=(157, 176, 146), width=2)
    x = bx + 55
    for c in label:
        d.text((x, by + 27), c, font=f, fill=(247, 245, 241)); x += d.textlength(c, font=f) + 6
    im.save(OUT / "hl-hero.jpg", quality=84, optimize=True, progressive=True)


def sign():
    W, H = 760, 230
    im = Image.new("RGB", (W, H), "white"); d = ImageDraw.Draw(im)
    f = font("MrsSaintDelafield-Regular.ttf", 120)
    t = "With love, Sally"
    d.text(((W - d.textlength(t, font=f)) / 2, 20), t, font=f, fill=(46, 42, 38))
    from PIL import ImageOps
    x0, y0, x1, y1 = ImageOps.invert(im).getbbox()
    im = im.crop((x0 - 10, y0 - 10, x1 + 10, y1 + 10))
    im.save(OUT / "hl-sign.png", optimize=True)


if __name__ == "__main__":
    flatlay().save(OUT / "hl-flatlay.jpg", quality=84, optimize=True, progressive=True)
    hero(); sign()
    print("hl-hero.jpg, hl-flatlay.jpg, hl-sign.png ->", OUT)
