#!/usr/bin/env python3
"""Free colour cover from one of the book's own line drawings: every closed shape is flood-filled, sky/title room added on top.
Usage: color_cover.py art.png colors.json out.png
colors.json: {"sky":["#top","#bottom"],"fill":[["#hex",[x,y]],...],"erase":[[x,y],...],"side":170,"top":400,"height":2740}
erase = shapes (point inside) removed to leave room for the title; points use art.png pixels."""
import sys, json
import numpy as np
from PIL import Image
from scipy import ndimage as N
art, cj, out = sys.argv[1:4]; C = json.load(open(cj))
hx = lambda h: np.array([int(h[i:i+2], 16) for i in (1, 3, 5)], float)
a = np.asarray(Image.open(art).convert('L')).astype(float); S, T, H = C['side'], C['top'], C['height']
def side(e):
    '''Continue lines that reach the edge along their own slope (e: art with the edge at column 0).'''
    o = np.full((e.shape[0], S), 255.); r, k = N.label(e[:, 3] < 128)
    for i in range(1, k+1):
        y0 = np.where(r == i)[0]; c0 = y0.mean(); c, pts = c0, [c0]
        for x in range(4, 90):
            q = np.where(e[max(0, int(c)-12):int(c)+13, x] < 128)[0]
            if len(q): c = max(0, int(c)-12)+q.mean()
            pts.append(c)
        sl = np.polyfit(range(len(pts)), pts, 1)[0]; yy = np.arange(e.shape[0])
        for x in range(S): o[:, x] = np.minimum(o[:, x], 255*np.clip(abs(yy-(c0-sl*(x+3)))-len(y0)/2+.5, 0, 1))
    return o
if S: a = np.hstack([side(a)[:, ::-1], a, side(a[:, ::-1])])
a = np.vstack([np.full((T, a.shape[1]), 255.), a])[:H]
lab, n = N.label(a > 128); ink, _ = N.label(a <= 250)
for x, y in C.get('erase', []):
    m = lab == lab[y+T, x+S]; ring = N.binary_dilation(m, iterations=6) & (ink > 0)
    for i in np.unique(ink[ring]): a[N.binary_dilation(ink == i, iterations=2) | m] = 255
lab, n = N.label(a > 128); h, w = a.shape
g = np.linspace(0, 1, h)[:, None, None]; bg = hx(C['sky'][0])*(1-g)+hx(C['sky'][1])*g
img = np.broadcast_to(bg, (h, w, 3)).copy()
rng = np.random.default_rng(4); yy, xx = np.mgrid[:h, :w]; sky = lab == lab[0, 0]; far = N.distance_transform_edt(sky)
k = 0
while k < 60:   # small twinkles, never touching the drawing
    x, y, r = rng.integers(30, w-30), rng.integers(30, h-30), rng.integers(3, 8)
    if far[y, x] > 40 and not (T*.2 < y < T*2.2 and w*.08 < x < w*.92):
        img[y-9:y+10, x-9:x+10][np.hypot(*np.mgrid[-9:10, -9:10]) <= r] = hx('#fff3c4')
    k += 1
for col, (x, y) in C['fill']:
    m = lab == lab[y+T, x+S]; m2 = N.binary_dilation(m, iterations=5)
    ys = np.where(m.any(1))[0]; t = np.clip((yy-ys[0])/max(1, ys[-1]-ys[0]), 0, 1)[..., None]
    d = np.clip(N.distance_transform_edt(m)/28, 0, 1)[..., None]   # soft shade near the outline
    img[m2] = (hx(col)*(1.05-.13*t)*(.88+.12*d))[m2]
al = (np.clip(a, 0, 255)/255)[..., None]; img = img*al + hx('#2a1a2e')*(1-al)
Image.fromarray(np.clip(img, 0, 255).astype('uint8')).save(out)
