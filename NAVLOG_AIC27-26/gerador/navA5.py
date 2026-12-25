import sys, math
sys.path.insert(0, sys.argv[3])
from navcore import *
from reportlab.pdfgen import canvas
cfg, rows, tot, tfuel, tmin, clock = load(sys.argv[1]); out = sys.argv[2]; TAS, FF = cfg['tas'], cfg['ff']
W, H = 419.53, 595.28
c = canvas.Canvas(out, pagesize=(W, H)); c.setTitle(cfg['title'] + ' A5')
L, Rr = 7, W-7; BK = (0, 0, 0); SH = (0.86, 0.86, 0.86)
def T(x, y, s, f='R', z=8, al='l'):
    c.setFont(f, z); y = H-y
    (c.drawString if al == 'l' else c.drawRightString if al == 'r' else c.drawCentredString)(x, y, s)
def line(x1, y1, x2, y2, w=0.9): c.setStrokeColorRGB(*BK); c.setLineWidth(w); c.line(x1, H-y1, x2, H-y2)
def box(x, y, w, h, fill=None, lw=0.9):
    if fill: c.setFillColorRGB(*fill)
    c.setStrokeColorRGB(*BK); c.setLineWidth(lw); c.rect(x, H-y-h, w, h, stroke=1, fill=1 if fill else 0); c.setFillColorRGB(0, 0, 0)
T(L, 20, cfg['title'], 'B', 15); T(Rr, 13, 'NAVLOG VFR · AIC N 27/26', 'B', 7.5, 'r')
T(Rr, 23, f"{cfg['date']}  ·  {cfg['ident']}  ·  {cfg['acft']}  ·  XPDR {cfg['xpdr']}", 'B', 7.5, 'r')
line(L, 28, Rr, 28, 1.2)
items = [('ETD', cfg['etd'][:5]), ('ETE', hm(tmin)), ('ETA', clock(tmin)), ('DIST', f"{tot:.0f} NM"), ('FUEL', f"{tfuel:.0f} L"), ('TAS/FF', f"{TAS}/{FF}")]
cw = (Rr-L)/len(items)
for i, (k, v) in enumerate(items): T(L+i*cw+2, 38, k, 'B', 6.5); T(L+i*cw+2, 50, v, 'B', 10)
line(L, 55, Rr, 55, 1.2)
cols = [('WAYPOINT', 104), ('HDG', 29), ('DTK', 29), ('ALT', 35), ('GS', 28), ('DIST', 30), ('FUEL', 32), ('LEG', 34), ('ETA', 38), ('ATA', 0)]
cx = [L]
for _, w_ in cols[:-1]: cx.append(cx[-1]+w_)
cx.append(Rr); ty = 61; hh = 16; box(L, ty, Rr-L, hh, fill=SH)
for x in cx[1:-1]: line(x, ty, x, ty+hh)
for (n, _), x0, x1 in zip(cols, cx[:-1], cx[1:]):
    if n == 'DIST': T((x0+x1)/2, ty+7, 'PERNA', 'B', 5.6, 'c'); T((x0+x1)/2, ty+14, 'RESTA', 'B', 5.6, 'c')
    else: T((x0+x1)/2, ty+11, n, 'B', 7.5, 'c')
y = ty+hh; RH = 26; AH = 13
mid = lambda i: (cx[i]+cx[i+1])/2
for r in rows:
    for a in r.get('before', []):
        box(L, y, Rr-L, AH, fill=(1.0, 0.93, 0.72) if a.get('k') == 'atc' else (0.84, 0.92, 1.0))
        T(L+4, y+9, '» ' + a.get('t5', a['t']), 'B', 7); y += AH
    box(L, y, Rr-L, RH); box(cx[5], y+RH/2, cx[6]-cx[5], RH/2, fill=SH, lw=0.7)
    for x in cx[1:-1]: line(x, y, x, y+RH)
    T(L+3, y+10.5, r['name'], 'B', 9)
    if r.get('rea'): T(L+3, y+19.5, r['rea'].replace('REA ', '').replace(' · ', ' '), 'B', 5.8)
    b = y+RH/2+4; T(mid(3), b, str(r['alt']), 'B', 10, 'c')
    if 'd' in r:
        T(mid(1), b, f"{r['hdg']:03.0f}", 'B', 10.5, 'c'); T(mid(2), b, f"{r['dtk']:03.0f}", 'B', 10.5, 'c')
        T(mid(4), b, f"{r['gs']:.0f}", 'B', 9.5, 'c')
        T(mid(5), y+RH/2-3, f"{r['d']:.0f}", 'B', 9.5, 'c'); T(mid(5), y+RH-3.5, f"{r['rem']:.0f}", 'B', 9.5, 'c')
        T(mid(6), b, f"{r['cumf']:.0f}", 'B', 10, 'c'); T(mid(7), b, hm(r['mins']), 'B', 9.5, 'c'); T(mid(8), b, clock(r['el']), 'B', 10, 'c')
    else:
        T(mid(5), y+RH/2-3, '0', 'B', 9.5, 'c'); T(mid(5), y+RH-3.5, f"{tot:.0f}", 'B', 9.5, 'c'); T(mid(8), b, cfg['etd'][:5], 'B', 10, 'c')
    y += RH
line(L, y, Rr, y, 1.2); y += 4
fr = cfg['freqs5']; FH = 17; nrow = math.ceil(len(fr)/3); fx = [L, L+(Rr-L)/3, L+2*(Rr-L)/3, Rr]
box(L, y, Rr-L, FH*nrow)
for i in range(1, nrow): line(L, y+FH*i, Rr, y+FH*i)
for x in fx[1:-1]: line(x, y, x, y+FH*nrow)
for n, (nm, f) in enumerate(fr):
    rr, k = divmod(n, 3); bb = y+rr*FH+11.8; T(fx[k]+4, bb, nm, 'B', 7); T(fx[k+1]-4, bb, f, 'B', 10, 'r')
y += FH*nrow; T(L, min(y+10, H-6), 'Folha 1/2  ·  DIST: perna / resta (NM)  ·  FUEL = acumulado (L)  ·  LEG = tempo da perna  ·  vento zero', 'R', 6)
p1 = y; c.showPage()
T(L, 20, cfg['title'] + '  ·  folha 2/2', 'B', 13); line(L, 28, Rr, 28, 1.2)
y = 36; bh = 22; box(L, y, Rr-L, bh*3)
for i in (1, 2): line(L, y+bh*i, Rr, y+bh*i)
for x in (L+(Rr-L)/3, L+2*(Rr-L)/3): line(x, y, x, y+bh*3)
for i, row in enumerate([('Partida:', 'Corte:', 'Hobbs:'), ('Calços fora:', 'Pouso:', 'Bloco:'), ('Decolagem:', 'Pouso:', 'Voo:')]):
    for j, t in enumerate(row):
        T(L+4+j*(Rr-L)/3, y+bh*i+9, t, 'B', 8)
        if j < 2: T(L+4+j*(Rr-L)/3+72, y+bh*i+9, 'Fuel:', 'B', 8)
y += bh*3+14
def para(title, text, f='R', z=8.5):
    global y
    if title: T(L, y, title, 'B', 9); y += 12
    words = text.split(); ln = ''
    for wd in words:
        if c.stringWidth(ln+' '+wd, f, z) > Rr-L-8: T(L+4, y, ln.strip(), f, z); y += 11; ln = ''
        ln += ' '+wd
    T(L+4, y, ln.strip(), f, z); y += 15
para('ROTA', ' '.join(r['name'] for r in rows), 'B', 9)
T(L, y, 'CORREDORES / TRECHOS (AIC N 27/26)', 'B', 9); y += 4
lst = [r for r in rows if r.get('rea')]; box(L, y, Rr-L, 15*len(lst))
for r in lst: T(L+4, y+10.5, r['name'], 'B', 8.5); T(L+110, y+10.5, r['rea'], 'R', 8.5); y += 15; line(L, y, Rr, y, 0.6)
y += 16
for k, v in cfg['fpl']: para(k, v)
if cfg.get('alt_route'): para('ALTERNATIVA SE O APP-BH NEGAR', cfg['alt_route'], 'R', 8.3)
T(L, y, 'NOTAS', 'B', 9); y += 12
for n_ in cfg['notes5']: T(L, y, '• ' + n_, 'R', 7.6); y += 11
c.save(); print('A5', out, 'p1', round(p1), 'p2', round(y))
