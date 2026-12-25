import sys, math
sys.path.insert(0, sys.argv[3])
from navcore import *
from reportlab.pdfgen import canvas
cfg, rows, tot, tfuel, tmin, clock = load(sys.argv[1]); out = sys.argv[2]; TAS, FF = cfg['tas'], cfg['ff']
W, H = 595.28, 841.89
c = canvas.Canvas(out, pagesize=(W, H)); c.setTitle(cfg['title'])
L, Rr = 8, W-8; BK = (0, 0, 0); SH = (0.86, 0.86, 0.86)
def T(x, y, s, f='R', z=8, al='l'):
    c.setFont(f, z); y = H-y
    (c.drawString if al == 'l' else c.drawRightString if al == 'r' else c.drawCentredString)(x, y, s)
def line(x1, y1, x2, y2, w=0.9): c.setStrokeColorRGB(*BK); c.setLineWidth(w); c.line(x1, H-y1, x2, H-y2)
def box(x, y, w, h, fill=None, lw=0.9):
    if fill: c.setFillColorRGB(*fill)
    c.setStrokeColorRGB(*BK); c.setLineWidth(lw); c.rect(x, H-y-h, w, h, stroke=1, fill=1 if fill else 0); c.setFillColorRGB(0, 0, 0)
T(L, 26, cfg['title'], 'B', 15); T(Rr, 26, 'NAVLOG VFR  ·  TMA-BH conforme AIC N 27/26', 'B', 9, 'r')
line(L, 36, Rr, 36)
for (k, v), x in zip([('DATE', cfg['date']), ('FLT RULES', 'VFR'), ('IDENT', cfg['ident']), ('ACFT TYPE', cfg['acft']), ('XPDR', cfg['xpdr']), ('PIC', cfg['pic'])], [L, 108, 178, 240, 318, 400]):
    T(x, 48, k, 'B', 8); T(x, 59, v, 'R', 8.5)
line(L, 66, Rr, 66)
for (k, v), x in zip([('ETE', hm(tmin)), ('DIST', f"{tot:.0f}NM"), ('ALT', cfg['alt']), ('TAS / FF', f"{TAS}KT / {FF}L/H"), ('ETD', cfg['etd']), ('ETA', clock(tmin) + ' ' + cfg['etd'][6:]), ('FLIGHT FUEL', f"{tfuel:.0f}L")], [L, 108, 178, 240, 318, 400, 505]):
    T(x, 78, k, 'B', 8); T(x, 89, v, 'R', 8.5)
line(L, 96, Rr, 96)
T(L, 108, 'ROUTE', 'B', 8)
words = ' '.join(r['name'] for r in rows).split(); ln = ''; yy = 119
for wd in words:
    if c.stringWidth(ln+' '+wd, 'R', 8.5) > Rr-L-4: T(L, yy, ln.strip(), 'R', 8.5); yy += 10; ln = ''
    ln += ' '+wd
T(L, yy, ln.strip(), 'R', 8.5); yy += 7; line(L, yy, Rr, yy)
y0 = yy+8; bh = 17; box(L, y0, Rr-L, bh*3)
for i in (1, 2): line(L, y0+bh*i, Rr, y0+bh*i)
for x in (210, 410): line(x, y0, x, y0+bh*3)
for i, (a, b, d) in enumerate([('Startup:', 'Shutdown:', 'Hobbs time:'), ('Brakes off:', 'Landing:', 'Block time:'), ('Takeoff:', 'Landing:', 'Flight time:')]):
    yb = y0+bh*i+11.5; T(L+5, yb, a, 'R', 8); T(150, yb, 'Fuel:', 'R', 8); T(215, yb, b, 'R', 8); T(352, yb, 'Fuel:', 'R', 8); T(415, yb, d, 'B', 8)
ty = y0+bh*3+10
cols = [('WAYPOINT', 112), ('HDG', 32), ('DTK', 32), ('ALT', 36), ('WIND', 44), ('TAS/GS', 34), ('LEG/REM', 36), ('LEG/CUM', 36), ('ACT', 30), ('REM', 39), ('LEG', 39), ('ETA', 40), ('ATA', 0)]
cx = [L]
for _, w_ in cols[:-1]: cx.append(cx[-1]+w_)
cx.append(Rr); hh = 22; box(L, ty, Rr-L, hh, fill=SH)
for x in cx[1:-1]: line(x, ty, x, ty+hh)
sub = {'HDG': 'MAG', 'DTK': 'MAG', 'WIND': 'DIR/CMP', 'LEG/REM': 'DIST NM', 'LEG/CUM': 'FUEL L', 'ACT': 'FUEL', 'REM': 'TIME', 'LEG': 'TIME'}
for (n, _), x0, x1 in zip(cols, cx[:-1], cx[1:]):
    m = (x0+x1)/2
    if n in sub: T(m, ty+9, sub[n], 'B', 5.8, 'c'); T(m, ty+18, n, 'B', 6.8, 'c')
    else: T(m, ty+14, n, 'B', 7.5, 'c')
y = ty+hh; RH = 29; AH = 13
mid = lambda i: (cx[i]+cx[i+1])/2
for r in rows:
    for a in r.get('before', []):
        box(L, y, Rr-L, AH, fill=(1.0, 0.93, 0.72) if a.get('k') == 'atc' else (0.84, 0.92, 1.0))
        T(L+5, y+9.3, '»', 'B', 8); T(L+16, y+9.3, a['t'], 'B', 7.2); y += AH
    box(L, y, Rr-L, RH)
    for x in cx[1:-1]: line(x, y, x, y+RH)
    for i in (4, 5, 6, 7):
        line(cx[i], y+RH/2, cx[i+1], y+RH/2, 0.7); box(cx[i], y+RH/2, cx[i+1]-cx[i], RH/2, fill=SH, lw=0.7)
    T(L+5, y+12, r['name'], 'B', 8.5)
    if r.get('rea'): T(L+5, y+22.5, r['rea'], 'R', 6.4)
    top, bot, b = y+RH/2-3.5, y+RH-3.5, y+RH/2+4
    T(mid(3), b, str(r['alt']), 'B', 10, 'c')
    if 'd' in r:
        T(mid(1), b, f"{r['hdg']:03.0f}", 'B', 10, 'c'); T(mid(2), b, f"{r['dtk']:03.0f}", 'B', 10, 'c')
        T(mid(4), top, '000/0', 'B', 8, 'c'); T(mid(4), bot, 'T0', 'B', 8, 'c')
        T(mid(5), top, str(TAS), 'B', 8, 'c'); T(mid(5), bot, f"{r['gs']:.0f}", 'B', 8, 'c')
        T(mid(6), top, f"{r['d']:.0f}", 'B', 8, 'c'); T(mid(6), bot, f"{r['rem']:.0f}", 'B', 8, 'c')
        T(mid(7), top, f"{r['fuel']:.1f}".replace('.', ','), 'B', 8, 'c'); T(mid(7), bot, f"{r['cumf']:.1f}".replace('.', ','), 'B', 8, 'c')
        T(mid(9), b, hm(r['remt']) if r['remt'] > 0.5 else '--', 'B', 9.5, 'c'); T(mid(10), b, hm(r['mins']), 'B', 9.5, 'c'); T(mid(11), b, clock(r['el']), 'B', 9.5, 'c')
    else:
        T(mid(6), top, '0', 'B', 8, 'c'); T(mid(6), bot, f"{tot:.0f}", 'B', 8, 'c'); T(mid(7), top, '0,0', 'B', 8, 'c')
        T(mid(9), b, hm(tmin), 'B', 9.5, 'c'); T(mid(10), b, '--', 'B', 9.5, 'c'); T(mid(11), b, cfg['etd'][:5], 'B', 9.5, 'c')
    y += RH
y += 14; T(L+3, y, 'Radio Frequencies', 'R', 10.5); y += 5
fr = cfg['freqs']; FH = 19; nrow = math.ceil(len(fr)/3); fx = [L, L+(Rr-L)/3, L+2*(Rr-L)/3, Rr]
box(L, y, Rr-L, FH*nrow)
for i in range(1, nrow): line(L, y+FH*i, Rr, y+FH*i)
for x in fx[1:-1]: line(x, y, x, y+FH*nrow)
for n, (nm, f) in enumerate(fr):
    rr, k = divmod(n, 3); bb = y+rr*FH+12.6; T(fx[k]+5, bb, nm, 'B', 6.6); T(fx[k+1]-5, bb, f, 'B', 9.5, 'r')
y += FH*nrow+11
for note in cfg['notes']: T(L+3, y, note, 'R', 6.0); y += 8.5
c.save(); print('A4', out, f"{tot:.1f}NM {hm(tmin)} {tfuel:.1f}L ETA {clock(tmin)} y_end {y:.0f}")
for r in rows:
    if 'd' in r: print(f"  {r['name']:16s} {r['d']:6.1f} dtk {r['dtk']:4.0f} alt {r['alt']} eta {clock(r['el'])}")
