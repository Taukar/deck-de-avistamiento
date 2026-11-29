"""29-nov-2026: el deck se corre 0,50 m hacia arriba de la ladera (misma cota de piso 2832,10) y el terreno se
recorta para dejar 10 cm entre la madera y el suelo (taludes a 45°). Rehace terreno, curvas y lindero en deck.json."""
import json, numpy as np
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from malla import *
R = '/home/claude/deck-de-avistamiento/modelo/deck.json'
D = json.load(open(R)); G = D['grupos']
S, LUZ, OFF = 0.50, 0.10, 2832.10-1.30
EUCA = (96, 88, 78); ACERO = (110, 116, 124); HIERRO = (90, 84, 80)
# --- terreno natural (grilla de 0,25 del modelo actual)
t = Grupo(G['terreno']); up = t.n[:, 1].astype(int) > 60; Q = t.p[up]
gx = np.round(np.unique(np.round(Q[:, 0], 3)), 3); gz = np.round(np.unique(np.round(Q[:, 2], 3)), 3)
H = np.full((len(gz), len(gx)), np.nan)
for x, y, z in Q: H[np.searchsorted(gz, round(z, 3)), np.searchsorted(gx, round(x, 3))] = y
def h0(x, z):
    fi = np.clip((x-gx[0])/0.25, 0, len(gx)-1.0001); fj = np.clip((z-gz[0])/0.25, 0, len(gz)-1.0001)
    i, j = fi.astype(int), fj.astype(int); u, w = fi-i, fj-j
    return (1-u)*(1-w)*H[j, i]+u*(1-w)*H[j, i+1]+(1-u)*w*H[j+1, i]+u*w*H[j+1, i+1]
hn = lambda x, z: h0(x, z+S)                       # terreno natural en la posición nueva
# --- pilotes: bajan 0,8 m más para que siempre entren al suelo
e = Grupo(G['est']); pil = (e.c == EUCA).all(1); ymin = e.p[pil, 1].min()
for j in np.where(pil)[0]:
    if e.p[j, 1] < 0.8: e.p[j, 1] -= 0.8
# --- madera más baja sobre cada punto
dd = 0.05
xs = np.arange(-2.25, 4.75+1e-9, dd); zs = np.arange(-3.0, 4.5+1e-9, dd)
X, Z = np.meshgrid(xs, zs); HN = hn(X, Z)
MW = np.full(X.shape, np.inf)
def splat(g, excl):
    T = g.tris(); C = g.c[::3]
    for tr, c in zip(T, C):
        if any((c == np.array(x)).all() for x in excl): continue
        a, b, c_ = tr; n = int(max(np.linalg.norm(b-a), np.linalg.norm(c_-a))/0.02)+2
        for i in range(n+1):
            for k in range(n+1-i):
                p = a+(b-a)*i/n+(c_-a)*k/n
                ix, iz = int(round((p[0]-xs[0])/dd)), int(round((p[2]-zs[0])/dd))
                for di in (-1, 0, 1):
                    for dk in (-1, 0, 1):
                        jj, ii = iz+dk, ix+di
                        if 0 <= jj < len(zs) and 0 <= ii < len(xs) and p[1] < MW[jj, ii]: MW[jj, ii] = p[1]
for k in ('est', 'd1', 'bar1', 'teca'):
    g = e if k == 'est' else Grupo(G[k]); splat(g, [EUCA, ACERO, HIERRO])
TG = MW-LUZ
for _ in range(60):                                 # taludes a 45°
    for sh, dist in (((0, 1), dd), ((0, -1), dd), ((1, 0), dd), ((-1, 0), dd), ((1, 1), dd*1.414), ((1, -1), dd*1.414), ((-1, 1), dd*1.414), ((-1, -1), dd*1.414)):
        TG = np.minimum(TG, np.roll(TG, sh, axis=(0, 1))+dist)
HC = np.minimum(HN, TG)
corte = HN-HC
print('recorte máx %.2f m, área recortada %.2f m²' % (corte.max(), (corte > 0.005).sum()*dd*dd))
# --- lindero (corrido) y lado de la reserva
L = Grupo(G['lindero']).l.copy(); L[:, 2] -= S
A, B = L[0], L[-1]
def lado(x, z): return np.sign((B[0]-A[0])*(z-A[2])-(B[2]-A[2])*(x-A[0]))
dentro = lado(1.25, 1.0)
# --- malla del terreno
tg, lin = Grupo(), Grupo(G['lin'])
Sg = lin.segs(); x0b, x1b, z0b, z1b = -2.25, 4.75, -3.0, 5.0
borde = lambda p: (np.isclose(p[:, 0], x0b, atol=0.01) | np.isclose(p[:, 0], x1b, atol=0.01) | np.isclose(p[:, 2], z0b, atol=0.01) | np.isclose(p[:, 2], z1b, atol=0.01))
lin.quitar_lin(borde(Sg[:, 0]) & borde(Sg[:, 1]))
TER, RES, SUE, CUT = (201, 206, 184), (178, 190, 160), (150, 128, 100), (186, 170, 146)
step = 2                                            # malla a 0,10 m
I = range(0, len(xs)-1, step); J = range(0, len(zs)-1, step)
P = lambda i, j: (xs[i], HC[j, i], zs[j])
for j in J:
    for i in I:
        i2, j2 = min(i+step, len(xs)-1), min(j+step, len(zs)-1)
        cx, cz = (xs[i]+xs[i2])/2, (zs[j]+zs[j2])/2
        cut = corte[j:j2+1, i:i2+1].max() > 0.01
        col = CUT if cut else (RES if lado(cx, cz) != dentro else TER)
        tg.quad(P(i, j), P(i, j2), P(i2, j2), P(i2, j), col)
base = HC.min()-0.6
ii = list(I)+[len(xs)-1]; jj = list(J)+[len(zs)-1]
def pared(seq):
    for (xa, ha, za), (xb, hb, zb) in zip(seq[:-1], seq[1:]):
        tg.quad((xa, base, za), (xb, base, zb), (xb, hb, zb), (xa, ha, za), SUE); lin.linea((xa, ha, za), (xb, hb, zb))
pared([P(i, 0) for i in ii]); pared([P(i, jj[-1]) for i in ii][::-1]); pared([P(0, j) for j in jj][::-1]); pared([P(ii[-1], j) for j in jj])
for (i, j) in ((0, 0), (ii[-1], 0), (0, jj[-1]), (ii[-1], jj[-1])):
    x, h, z = P(i, j); lin.linea((x, base, z), (x, h, z))
# normales hacia arriba en el techo (la herramienta usa el orden de vértices)
# --- curvas
c1, c2 = Grupo(), Grupo()
cs = plt.contour(xs, zs, HC+OFF, levels=np.arange(2820, 2840, 0.5))
for lev, segs in zip(cs.levels, cs.allsegs):
    g = c2 if abs(lev-round(lev/2)*2) < 1e-6 else c1
    for sg in segs:
        for (xa, za), (xb, zb) in zip(sg[:-1], sg[1:]): g.linea((xa, lev-OFF+0.02, za), (xb, lev-OFF+0.02, zb))
# --- lindero drapeado
ln = Grupo(); segl = L.reshape(-1, 2, 3)
def hc(x, z):
    i = int(np.clip(round((x-xs[0])/dd), 0, len(xs)-1)); j = int(np.clip(round((z-zs[0])/dd), 0, len(zs)-1)); return HC[j, i]
for a, b in segl:
    if all(x0b <= p[0] <= x1b and z0b <= p[2] <= 4.5 for p in (a, b)):
        ln.linea((a[0], hc(a[0], a[2])+0.03, a[2]), (b[0], hc(b[0], b[2])+0.03, b[2]))
G['est'], G['lin'], G['terreno'] = e.a_json(), lin.a_json('l'), tg.a_json()
G['curvas'], G['curvas10'], G['lindero'] = c1.a_json('l'), c2.a_json('l'), ln.a_json('l')
json.dump(D, open(R, 'w'), separators=(',', ':'))
# --- alturas y largos de pilotes
VT = 1.22
print('pilote: suelo bajo piso | libre | total con 0,60')
res = {}
for zr, nom in ((0.20, 'bajo'), (1.65, 'alto')):
    for x0 in (0.05, 0.85, 1.65, 2.45):
        s = hc(x0, zr); res[(x0, nom)] = (1.30-s, VT-s, VT-s+0.60)
        print(nom, x0, 'piso sobre suelo %.2f, libre %.2f, total %.2f' % res[(x0, nom)])
json.dump({'%s_%.2f' % (k[1], k[0]): v for k, v in res.items()}, open('/home/claude/work/pilotes.json', 'w'))
np.save('/home/claude/work/HC.npy', np.stack([HN, HC])); json.dump({'xs0': float(xs[0]), 'zs0': float(zs[0]), 'dd': dd}, open('/home/claude/work/HCgrid.json', 'w'))
