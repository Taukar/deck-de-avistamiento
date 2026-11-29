"""Corte transversal por el 2.º eje de pilotes (x = 0,85) a partir del modelo, en SVG para la página."""
import json, numpy as np
from malla import *
D = json.load(open('/home/claude/deck-de-avistamiento/modelo/deck.json')); G = D['grupos']
HN, HC = np.load('/home/claude/work/HC.npy'); g = json.load(open('/home/claude/work/HCgrid.json'))
XS, Z0, Z1 = 0.85, -2.6, 3.6
W, Hh, k = 651, 376, 95.0
ox, oy = 30-Z0*k, 300
X = lambda z: ox+z*k; Y = lambda y: oy-(y-0.6)*k
def perfil(Hm):
    i = int(round((XS-g['xs0'])/g['dd'])); pts = []
    for j in range(Hm.shape[0]):
        z = g['zs0']+j*g['dd']
        if Z0 <= z <= Z1: pts.append((X(z), Y(Hm[j, i])))
    return pts
out = []
pc = perfil(HC); pn = perfil(HN)
out.append('<path d="M%.1f %.1f ' % (pc[0][0], Hh-4)+' '.join('L%.1f %.1f' % p for p in pc)+' L%.1f %.1f Z" fill="#E3EACF" stroke="none"/>' % (pc[-1][0], Hh-4))
out.append('<path d="'+'M'+' L'.join('%.1f %.1f' % p for p in pn)+'" fill="none" stroke="#8A8A7A" stroke-width="1" stroke-dasharray="5 4"/>')
out.append('<path d="'+'M'+' L'.join('%.1f %.1f' % p for p in pc)+'" fill="none" stroke="#595959" stroke-width="1.6"/>')
QUEMD = (98, 76, 60)
for kname in ('est', 'd1', 'teca'):
    gr = Grupo(G[kname]); T = gr.tris(); C = gr.c[::3]
    for tr, c in zip(T, C):
        xmin, xmax = tr[:, 0].min(), tr[:, 0].max()
        if not (xmin <= XS+0.05 and xmax >= XS-0.05): continue
        if tuple(c) == QUEMD and xmax-xmin > 0.2: continue
        if tr[:, 1].min() < -0.5: tr = tr.copy(); tr[:, 1] = np.maximum(tr[:, 1], -0.75)
        col = '#%02X%02X%02X' % tuple(int(v) for v in c)
        out.append('<path d="M%.1f %.1f L%.1f %.1f L%.1f %.1f Z" fill="%s" stroke="%s" stroke-width="0.3"/>' % (X(tr[0, 2]), Y(tr[0, 1]), X(tr[1, 2]), Y(tr[1, 1]), X(tr[2, 2]), Y(tr[2, 1]), col, col))
# cotas
def cota_v(z, y0, y1, txt, lado=1):
    x = X(z)+lado*0
    out.append('<path d="M%.1f %.1f V%.1f" stroke="#424D22" stroke-width="0.8"/>' % (x, Y(y0), Y(y1)))
    for yy in (y0, y1): out.append('<path d="M%.1f %.1f h8" stroke="#424D22" stroke-width="0.8"/>' % (x-4, Y(yy)))
    out.append('<text x="%.1f" y="%.1f" font-size="12" fill="#424D22" text-anchor="%s">%s</text>' % (x+lado*6, (Y(y0)+Y(y1))/2+4, 'start' if lado > 0 else 'end', txt))
i = int(round((XS-g['xs0'])/g['dd'])); hz = lambda z: HC[int(round((z-g['zs0'])/g['dd'])), i]
f = lambda v: ('%.2f' % v).replace('.', ',')
cota_v(-0.12, hz(0.2), 1.30, f(1.30-hz(0.2)), -1)
cota_v(2.12, hz(1.65), 1.30, f(1.30-hz(1.65)), 1)
out.append('<path d="M%.1f %.1f H%.1f" stroke="#424D22" stroke-width="0.8"/>' % (X(0), Y(1.30)-22, X(2.0)))
for zz in (0, 2.0): out.append('<path d="M%.1f %.1f v8" stroke="#424D22" stroke-width="0.8"/>' % (X(zz), Y(1.30)-26))
out.append('<text x="%.1f" y="%.1f" font-size="12" fill="#424D22" text-anchor="middle">2,00</text>' % (X(1.0), Y(1.30)-27))
out.append('<text x="%.1f" y="%.1f" font-size="11" fill="#595959" letter-spacing="1.5">LÍNEA PUNTEADA: TERRENO NATURAL · CONTINUA: RECORTADO 10 cm BAJO LA MADERA</text>' % (X(-2.4), 30))
svg = '<svg viewBox="0 0 %d %d" role="img" aria-label="Corte transversal del deck sobre la ladera">%s</svg>' % (W, Hh, ''.join(out))
s = open('/home/claude/deck-de-avistamiento/index.html').read()
a = s.index('<svg viewBox="0 0 651 376"'); z = s.index('</svg>', a)+6
s = s[:a]+svg+s[z:]
open('/home/claude/deck-de-avistamiento/index.html', 'w').write(s)
print('ok', f(1.30-hz(0.2)), f(1.30-hz(1.65)), f(1.30-hz(2.0)))
