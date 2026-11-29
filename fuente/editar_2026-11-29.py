"""Cambios del 29-nov-2026 sobre modelo/deck.json (el generador original se perdió):
- baranda op2 fuera; frente de grava fuera y terreno restituido;
- guayas -> diagonales de madera 4x4 quemadas;
- op1: D1 de la fila baja llega hasta el par de listones (entre ellos, bajo la viga); sin separador ni taco abajo;
  prolongación de la viga quemada; pasamanos bajo recortado a ras de los laterales.
"""
import json, numpy as np
from malla import *
R = '/home/claude/deck-de-avistamiento/modelo/deck.json'
D = json.load(open(R)); G = D['grupos']
QUEM, QUEMD, PINOB, TECA, ACERO = (86, 66, 52), (98, 76, 60), (226, 196, 140), (156, 90, 52), (110, 116, 124)
PORT = [(0.05, 1), (0.85, 1), (1.65, -1), (2.45, -1)]
for k in ('bar2', 'linB2'): G.pop(k, None)
e, lin, ter = Grupo(G['est']), Grupo(G['lin']), Grupo(G['terreno'])
b, lb = Grupo(G['bar1']), Grupo(G['linB1'])
def col(g, c): return (g.c[::3] == c).all(1)
# --- grava fuera
e.quitar_tris(col(e, (176, 172, 164)))
P = ter.p; reg = (P[:, 0] > -0.01) & (P[:, 0] < 2.51) & (P[:, 2] > 1.99) & (P[:, 2] < 2.51)
fuera = {}
for x, y, z in P[~reg]: fuera[(round(x, 2), round(z, 2))] = y
for i in np.where(reg)[0]:
    x, z = round(float(P[i, 0]), 2), round(float(P[i, 2]), 2)
    a, c_ = fuera.get((x, 1.75)), fuera.get((x, 2.75))
    if a is not None and c_ is not None: P[i, 1] = a+(c_-a)*(z-1.75)
# --- guayas fuera, diagonales 4x4
T = e.tris(); ctr = T.mean(1); gy = col(e, (60, 64, 70))
lados = []
for lado in (ctr[:, 0] < 1.25, ctr[:, 0] >= 1.25):
    Q = T[gy & lado].reshape(-1, 3); i0, i1 = Q[:, 0].argmin(), Q[:, 0].argmax(); lados.append((Q[i0].copy(), Q[i1].copy()))
def dseg(p, A, B):
    d = B-A; t = np.clip(((p-A)@d)/(d@d), -0.15, 1.15); return np.linalg.norm(p-(A+np.outer(t, d)), axis=1)
quitar = gy.copy()
for A, B in lados:
    quitar |= col(e, ACERO) & (dseg(ctr, A, B) < 0.035)
    for Pn in (A, B):
        quitar |= col(e, ACERO) & (np.hypot(ctr[:, 0]-Pn[0], ctr[:, 1]-Pn[1]) < 0.06) & (ctr[:, 2] > 0.0) & (ctr[:, 2] < 0.4)
e.quitar_tris(quitar)
for A, B in lados:
    A, B = A.copy(), B.copy(); A[2] = B[2] = 0.125
    e.caja(barra(A, B, 0.04, 0.04), QUEMD, lin)
    dd = (B-A)/np.linalg.norm(B-A)
    for Pn in (A+dd*0.05, B-dd*0.05):
        e.caja(caja_ejes(Pn[0]-0.006, Pn[0]+0.006, Pn[1]-0.006, Pn[1]+0.006, 0.09, 0.27), ACERO)
# --- D1 base a su propio grupo (se ve solo sin baranda)
T = e.tris(); ctr = T.mean(1)
d1m = np.zeros(len(T), bool)
for x0, s in PORT: d1m |= col(e, QUEMD) & (abs(ctr[:, 0]-x0) < 0.1) & (ctr[:, 2] < 0.2) & (ctr[:, 1] > 0.7)
d1 = Grupo(); d1.p, d1.n, d1.c = e.p[np.repeat(d1m, 3)], e.n[np.repeat(d1m, 3)], e.c[np.repeat(d1m, 3)]
e.quitar_tris(d1m)
S = lin.segs(); mid = S.mean(1); lm = np.zeros(len(S), bool)
for x0, s in PORT:
    inb = lambda p: (abs(p[:, 0]-x0) < 0.045) & (p[:, 1] > 0.74) & (p[:, 1] < 1.21) & (p[:, 2] > -0.01) & (p[:, 2] < 0.17)
    dz = abs(S[:, 0, 2]-S[:, 1, 2]); dy = abs(S[:, 0, 1]-S[:, 1, 1])
    lm |= inb(S[:, 0]) & inb(S[:, 1]) & (((dz > 0.01) & (dy > 0.01)) | (np.linalg.norm(S[:, 0]-S[:, 1], axis=1) < 0.09))
ld1 = Grupo(); ld1.l = S[lm].reshape(-1, 3); lin.quitar_lin(lm)
# --- baranda op1
T = b.tris(); ctr = T.mean(1); Cb = b.c[::3]
pin = (Cb == PINOB).all(1)
sep = pin & (ctr[:, 2] > 0.001) & (ctr[:, 0] > 0) & (ctr[:, 0] < 2.5) & (ctr[:, 1] < 1.3)
taco = np.zeros(len(T), bool); vig = np.zeros(len(T), bool)
for x0, s in PORT:
    gc = (x0 if s > 0 else x0-0.04)+0.02
    taco |= pin & (abs(ctr[:, 0]-gc) < 0.015) & (ctr[:, 2] < 0) & (ctr[:, 1] < 1.141)
    vig |= pin & (abs(ctr[:, 0]-gc) < 0.021) & (ctr[:, 2] < 0) & (ctr[:, 1] > 1.139) & (ctr[:, 1] < 1.221)
b.c[np.repeat(vig, 3)] = QUEM
low = (Cb == TECA).all(1) & (T[:, :, 2].max(1) <= 0.0201) & ~((T[:, :, 0].max(1) <= 0.0201) | (T[:, :, 0].min(1) >= 2.4799))
b.quitar_tris(sep | taco | low)
S = lb.segs(); dentro = lambda p, x0, x1, y0, y1, z0, z1: (p[:, 0] >= x0) & (p[:, 0] <= x1) & (p[:, 1] >= y0) & (p[:, 1] <= y1) & (p[:, 2] >= z0) & (p[:, 2] <= z1)
lm = np.zeros(len(S), bool)
for x0, s in PORT:
    xv = x0 if s > 0 else x0-0.04
    lm |= dentro(S[:, 0], xv-0.041, xv+0.081, 0.9, 1.3, -0.001, 0.151) & dentro(S[:, 1], xv-0.041, xv+0.081, 0.9, 1.3, -0.001, 0.151)
    lm |= dentro(S[:, 0], xv-0.001, xv+0.041, 0.9, 1.142, -0.081, 0.001) & dentro(S[:, 1], xv-0.001, xv+0.041, 0.9, 1.142, -0.081, 0.001)
lm |= dentro(S[:, 0], -0.081, 2.581, 2.069, 2.151, -0.001, 0.0201) & dentro(S[:, 1], -0.081, 2.581, 2.069, 2.151, -0.001, 0.0201)
lb.quitar_lin(lm)
b.caja(caja_ejes(0.0, 2.5, 2.07, 2.15, 0.0, 0.02), TECA, lb)          # pasamanos bajo a ras de los laterales
for x0, s in PORT:                                                       # D1 nueva hasta el par de listones
    xc = (x0 if s > 0 else x0-0.04)+0.02
    A, B = np.array([xc, 0.80, 0.15]), np.array([xc, 1.07, -0.078])
    b.caja(barra(A, B, 0.04, 0.08, up=(0, 0, 1)), QUEMD, lb)
    dd = (B-A)/np.linalg.norm(B-A)
    for t in (0.03, 0.085):
        Pn = B-dd*t
        b.caja(caja_ejes(xc-0.055, xc+0.055, Pn[1]-0.006, Pn[1]+0.006, Pn[2]-0.006, Pn[2]+0.006), ACERO)
G['est'], G['lin'], G['terreno'] = e.a_json(), lin.a_json('l'), ter.a_json()
G['bar1'], G['linB1'] = b.a_json(), lb.a_json('l')
G['d1'], G['linD1'] = d1.a_json(), ld1.a_json('l')
json.dump(D, open(R, 'w'), separators=(',', ':'))
print('ok', {k: (v.get('cnt') or v.get('lcnt')) for k, v in G.items()})
