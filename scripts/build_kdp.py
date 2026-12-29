#!/usr/bin/env python3
"""Colouring book -> two Amazon KDP print files (interior PDF + full-wrap cover PDF).
Usage: python3 build_kdp.py config.json
config: {"title","subtitle","author","age","lang":"en|ar","pages":[line art...],"cover":"art","out":"dir","sample":false}
KDP numbers (help pages GVBQ3CMEQW3W2VL6, G201953020): trim 8.5x11, no bleed inside, gutter .375, outside >=.25,
cover bleed .125, spine = pages x .002252 (white paper), spine text only from 79 pages, 24 pages minimum."""
import json, os, sys, io
import numpy as np, potrace
from PIL import Image
from reportlab.pdfgen import canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.utils import ImageReader

IN = 72.0; TW, TH = 8.5, 11.0; GUT, OUT = .5, .5; BLEED = .125; SPINE = .002252
FONT = os.environ.get('KDP_FONT', os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'assets', 'Font-Bold.ttf'))

LOOK = {}
def trace(path):
    """Raster line art -> pure black vector (sharp at any size). Returns (paths,w,h,report)."""
    g = Image.open(path).convert('L'); g = g.resize((g.width*2, g.height*2), Image.LANCZOS)
    a = np.asarray(g); dark = a < 128
    rep = {'grey_%': round(100*float(((a > 60) & (a < 200)).mean()), 2), 'ink_%': round(100*float(dark.mean()), 1),
           'colour': int(np.ptp(np.asarray(Image.open(path).convert('RGB')).astype(int), axis=2).max())}
    ys, xs = np.where(dark); b = (xs.min(), ys.min(), xs.max()+1, ys.max()+1)
    d = dark[b[1]:b[3], b[0]:b[2]]
    edge = int((d[1:] ^ d[:-1]).sum() + (d[:, 1:] ^ d[:, :-1]).sum()); k = min((TW-GUT-OUT)*72/d.shape[1], (TH-2*OUT)*72/d.shape[0])
    rep['line_pt'] = round(2*int(d.sum())/max(1, edge)*1.27*k, 1)  # average line weight as printed (KDP minimum .75)
    rep['frame'] = bool(min(d[:, :6].any(1).mean(), d[:, -6:].any(1).mean(), d[:6].any(0).mean(), d[-6:].any(0).mean()) > .8)
    q = np.asarray(Image.fromarray((d*255).astype('uint8')).resize((24, 32), Image.BOX)).astype(float); LOOK[path] = (q-q.mean())/(q.std()+1e-6)
    return potrace.Bitmap(~d).trace(turdsize=30, alphamax=1.1, opttolerance=.3), d.shape[1], d.shape[0], rep

def draw(c, tr, x, y, w, h):
    curves, iw, ih, _ = tr; s = min(w/iw, h/ih); ox = x+(w-iw*s)/2; oy = y+(h-ih*s)/2
    P = lambda p: (ox+p.x*s, oy+(ih-p.y)*s)
    p = c.beginPath()
    for cv in curves:
        p.moveTo(*P(cv.start_point))
        for sg in cv.segments:
            if sg.is_corner: p.lineTo(*P(sg.c)); p.lineTo(*P(sg.end_point))
            else: p.curveTo(*P(sg.c1), *P(sg.c2), *P(sg.end_point))
        p.close()
    c.setFillGray(0); c.drawPath(p, stroke=0, fill=1, fillMode=0)
    return ox, oy, iw*s, ih*s

def fit(c, t, x, y, maxw, size, col=(0, 0, 0)):
    while pdfmetrics.stringWidth(t, 'F', size) > maxw: size -= 1
    c.setFillColorRGB(*col); c.setFont('F', size); c.drawCentredString(x, y, t); return size

def main(cfg):
    pdfmetrics.registerFont(TTFont('F', FONT)); os.makedirs(cfg['out'], exist_ok=True); rep = []
    c = canvas.Canvas(os.path.join(cfg['out'], 'interior.pdf'), pagesize=(TW*IN, TH*IN), initialFontName='F'); n = 0
    def end():
        nonlocal n; n += 1; c.showPage()
    # 1 name page, 2 legal line
    c.setLineWidth(3); c.roundRect(1*IN, 3.6*IN, 6.5*IN, 3.8*IN, 24)
    fit(c, 'This book belongs to', TW/2*IN, 6.3*IN, 5.5*IN, 34); c.setLineWidth(2); c.line(1.8*IN, 4.7*IN, 6.7*IN, 4.7*IN); end()
    fit(c, cfg['title'], TW/2*IN, 6*IN, 6*IN, 16); fit(c, '© ' + cfg['author'], TW/2*IN, 5.6*IN, 6*IN, 11); end()
    for i, pg in enumerate(cfg['pages']):
        tr = trace(pg); left = GUT  # art always on a right-hand page, gutter on the left
        box = draw(c, tr, left*IN, OUT*IN, (TW-GUT-OUT)*IN, (TH-2*OUT)*IN); r = dict(page=n+1, **tr[3])
        r['ok'] = r['grey_%'] < 6 and r['colour'] < 40 and 1.5 < r['ink_%'] < 35 and r['line_pt'] >= 1.5 and not r['frame']
        r['print_in'] = [round(v/IN, 2) for v in box]; rep.append(r); end()
        fit(c, 'This side is left empty so markers do not spoil the next picture', TW/2*IN, .5*IN, 6*IN, 9, (.55,)*3); end()
    P = cfg['pages']; twins = [[i+1, j+1] for i in range(len(P)) for j in range(i) if (LOOK[P[i]]*LOOK[P[j]]).mean() > .8]
    if n < 24 and not cfg.get('sample'): sys.exit(f'{n} pages: KDP needs at least 24. Add pictures.')
    c.save()
    pages = max(n, 24); sp = pages*SPINE; cw, ch = 2*TW+sp+2*BLEED, TH+2*BLEED
    k = canvas.Canvas(os.path.join(cfg['out'], 'cover.pdf'), pagesize=(cw*IN, ch*IN), initialFontName='F')
    art = Image.open(cfg['cover']).convert('RGB'); fw, fh = TW+BLEED, ch; s = max(fw*300/art.width, fh*300/art.height)
    art = art.resize((round(art.width*s), round(art.height*s)), Image.LANCZOS); L = (art.width-round(fw*300))//2; T = (art.height-round(fh*300))//2
    art = art.crop((L, T, L+round(fw*300), T+round(fh*300))); sky = tuple(int(v) for v in np.asarray(art)[5:60, 5:60].reshape(-1, 3).mean(0))
    k.setFillColorRGB(*[v/255 for v in sky]); k.rect(0, 0, cw*IN, ch*IN, stroke=0, fill=1)
    fx = BLEED+TW+sp; b = io.BytesIO(); art.save(b, 'JPEG', quality=95, dpi=(300, 300)); b.seek(0); k.drawImage(ImageReader(b), fx*IN, 0, fw*IN, fh*IN)
    cx = (fx+TW/2)*IN; words = cfg['title'].split(); m = (len(words)+1)//2; y = ch-1.55
    lines = [l for l in (' '.join(words[:m]), ' '.join(words[m:])) if l]
    size = min([62]+[62*7*IN/pdfmetrics.stringWidth(l, 'F', 62) for l in lines])  # one size for both title lines
    for ln in lines: fit(k, ln, cx, y*IN, 7.1*IN, size, (1, 1, 1)); y -= size/72*1.12
    fit(k, cfg['subtitle'], cx, (y+.12)*IN, 6.8*IN, 22, (1, .93, .6))
    # author at the foot of the front cover (KDP wants cover title/subtitle/author to match the form)
    aw = min(5*IN, pdfmetrics.stringWidth(cfg['author'], 'F', 18)); k.setFillColorRGB(1, .97, .9)  # own label, so letters never sit on the drawing
    k.roundRect(cx-aw/2-16, (BLEED+.32)*IN, aw+32, 32, 16, stroke=0, fill=1); fit(k, cfg['author'], cx, (BLEED+.32)*IN+10, 5*IN, 18, (.16, .1, .18))
    # back: up to 3 real inside pages; bottom corner by the spine stays white for Amazon's barcode
    bx = BLEED; k.setFillColorRGB(1, 1, 1)
    for i, pg in enumerate(cfg['pages'][:3]):
        x = (bx+TW/2-(2.5*min(3, len(cfg['pages']))-.15)/2+i*2.5)*IN; k.setFillColorRGB(1, 1, 1); k.roundRect(x, 5.2*IN, 2.35*IN, 3.1*IN, 8, stroke=0, fill=1); draw(k, trace(pg), x+8, 5.2*IN+8, 2.35*IN-16, 3.1*IN-16)
    for j, t in enumerate(cfg['back']): fit(k, t, (bx+TW/2)*IN, (4.45-j*.42)*IN, 7*IN, 18, (1, 1, 1))
    k.setFillColorRGB(1, 1, 1); k.rect((bx+TW-.25-2)*IN, (BLEED+.25)*IN, 2*IN, 1.2*IN, stroke=0, fill=1); k.save()
    out = dict(interior_pages=n, spine_in=round(sp, 4), cover_in=[round(cw, 3), round(ch, 3)], checks=rep, too_similar=twins, all_ok=all(r['ok'] for r in rep) and not twins, sizes_mb={f: round(os.path.getsize(os.path.join(cfg['out'], f))/1e6, 2) for f in ('interior.pdf', 'cover.pdf')})
    json.dump(out, open(os.path.join(cfg['out'], 'report.json'), 'w'), indent=1); print(json.dumps(out, indent=1))
if __name__ == '__main__': main(json.load(open(sys.argv[1], encoding='utf8')))
