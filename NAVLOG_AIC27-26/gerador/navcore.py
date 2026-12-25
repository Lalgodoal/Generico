import json, math
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
pdfmetrics.registerFont(TTFont('R', '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'))
pdfmetrics.registerFont(TTFont('B', '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'))
R_E = 3440.065
def dms(s):
    h = s[-1]; p = s[:-1].split(); v = float(p[0]) + float(p[1])/60 + (float(p[2])/3600 if len(p) > 2 else 0)
    return -v if h in 'SW' else v
def leg(a, b):
    la1, lo1, la2, lo2 = map(math.radians, (a[0], a[1], b[0], b[1]))
    d = R_E*2*math.asin(math.sqrt(math.sin((la2-la1)/2)**2 + math.cos(la1)*math.cos(la2)*math.sin((lo2-lo1)/2)**2))
    t = (math.degrees(math.atan2(math.sin(lo2-lo1)*math.cos(la2), math.cos(la1)*math.sin(la2)-math.sin(la1)*math.cos(la2)*math.cos(lo2-lo1)))+360) % 360
    return d, t
def hm(m):
    m = round(m); return f"{m//60:02d}:{m%60:02d}"
def load(path):
    cfg = json.load(open(path)); TAS, FF = cfg['tas'], cfg['ff']
    pts = cfg['wps']
    for w in pts:
        if 'lat' in w: w['pos'] = (dms(w['lat']), dms(w['lon']))
    names = {w['name']: w for w in pts if 'pos' in w}
    for w in pts:
        if 'along' in w:
            a, b, nm = w['along']; A, B = names[a]['pos'], names[b]['pos']; D, _ = leg(A, B)
            f = nm/D if nm >= 0 else (D+nm)/D
            w['pos'] = (A[0]+(B[0]-A[0])*f, A[1]+(B[1]-A[1])*f)
    rows = []; tot = tfuel = tmin = 0
    for i, w in enumerate(pts):
        r = dict(w)
        if i:
            d, tc = leg(pts[i-1]['pos'], w['pos']); var = w['var']
            mins = d/TAS*60; fuel = FF*mins/60
            r.update(d=d, dtk=(tc+var) % 360, hdg=(tc+var) % 360, gs=TAS, cmp='T0', mins=mins, fuel=fuel)
            tot += d; tfuel += fuel; tmin += mins
        rows.append(r)
    cum = cf = el = 0
    for r in rows:
        if 'd' in r: cum += r['d']; cf += r['fuel']; el += r['mins']
        r['rem'] = tot-cum; r['cumf'] = cf; r['remt'] = tmin-el; r['el'] = el
    h, m = map(int, cfg['etd'][:5].split(':')); etd = h*60+m
    clock = lambda x: f"{int((etd+round(x))//60)%24:02d}:{int(etd+round(x))%60:02d}"
    return cfg, rows, tot, tfuel, tmin, clock
