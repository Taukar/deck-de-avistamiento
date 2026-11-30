"""Generador del modelo del deck de avistamiento (rehecho el 29-nov-2026).
Coordenadas del modelo (m): x a lo largo (0..2,50), z a lo ancho desde el borde bajo (0..2,00), y arriba; piso (teca) a 1,30.
Cota = y + 2830,80. Terreno natural en datos/HC.npy (grilla 0,05 m, ya con el deck corrido 0,50 m ladera arriba)."""
import json, math, numpy as np
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from malla import *
AQ = '/home/claude/deck-de-avistamiento/'
HN = np.load(AQ+'fuente/datos/HC.npy')[0]; GR = json.load(open(AQ+'fuente/datos/HCgrid.json')); DD = GR['dd']
OFF = 2830.80
def H(x, z):
    fi = min(max((x-GR['xs0'])/DD, 0), HN.shape[1]-1.0001); fj = min(max((z-GR['zs0'])/DD, 0), HN.shape[0]-1.0001); i, j = int(fi), int(fj); u, w = fi-i, fj-j
    return (1-u)*(1-w)*HN[j, i]+u*(1-w)*HN[j, i+1]+(1-u)*w*HN[j+1, i]+u*w*HN[j+1, i+1]
# ---------------- parámetros
PISO, TE = 1.30, 0.02
VG0, VG1 = 1.20, 1.28            # viguetas 4x8
VB, VT = 1.14, 1.22              # vigas 4x8
YC = [0.02, 0.51, 1.00, 1.49, 1.98]
FR = [(0.05, 1), (0.85, 1), (1.65, -1), (2.45, -1)]
ZL, ZH = 0.28, 1.57              # filas de pilotes (antes 0,20 y 1,65: 16 cm menos entre filas)
RP, EMP = 0.05, 0.60             # pilote Ø10, empotramiento
VZ = 1.00                        # vértice de la V
LUZ_D = 0.05                     # luz mínima diagonal–terreno
ANG = 45                         # diagonales del pilote alto (mín. recomendado 30°)
QUEM, QUEMD, QUEMT, EUCA, ACERO, TECA, PINOB, HIERRO = (86, 66, 52), (98, 76, 60), (110, 88, 70), (96, 88, 78), (110, 116, 124), (156, 90, 52), (226, 196, 140), (90, 84, 80)
G = {k: Grupo() for k in ('est', 'lin', 'teca', 'linT', 'd1', 'linD1', 'bar1', 'linB1')}
xv = lambda x0, s: x0 if s > 0 else x0-0.04          # cara de la viga
xd = lambda x0, s: x0-0.04 if s > 0 else x0          # plano de las diagonales (al costado de la viga)
def cyl(g, x, z, y0, y1, r, col, med=0, n=14):
    """cilindro vertical; med=+1/-1 deja solo la mitad del lado x>x0 / x<x0"""
    a0, a1 = (0, 2*math.pi) if not med else ((-math.pi/2, math.pi/2) if med > 0 else (math.pi/2, 3*math.pi/2))
    A = np.linspace(a0, a1, n+1); P = [(x+r*math.cos(a), z+r*math.sin(a)) for a in A]
    for (xa, za), (xb, zb) in zip(P[:-1], P[1:]):
        g.quad((xa, y0, za), (xb, y0, zb), (xb, y1, zb), (xa, y1, za), col)
        g.tri((x, y1, z), (xa, y1, za), (xb, y1, zb), col); g.tri((x, y0, z), (xb, y0, zb), (xa, y0, za), col)
    if med:
        (xa, za), (xb, zb) = P[0], P[-1]; g.quad((xa, y0, za), (xb, y0, zb), (xb, y1, zb), (xa, y1, za), col)
def caja(g, l, x0, x1, y0, y1, z0, z1, col): g.caja(caja_ejes(x0, x1, y0, y1, z0, z1), col, l)
def perno_x(g, xa, xb, y, z): g.caja(caja_ejes(xa, xb, y-0.006, y+0.006, z-0.006, z+0.006), ACERO)
def perno_z(g, x, y, za, zb): g.caja(caja_ejes(x-0.006, x+0.006, y-0.006, y+0.006, za, zb), ACERO)
# ---------------- diagonal en el plano del pórtico con el pie subido hasta tener LUZ_D sobre el terreno
def diag_ok(xa, A, B, h=0.08):
    """A, B = (z, y) del eje; revisa el canto inferior contra el terreno en el ancho de la pieza"""
    A, B = np.array(A), np.array(B); d = (B-A)/np.linalg.norm(B-A); nrm = np.array([-d[1], d[0]])
    if nrm[1] > 0: nrm = -nrm
    peor = 9
    for t in np.linspace(0, 1, 25):
        p = A+(B-A)*t+nrm*h/2
        for x in (xa, xa+0.04): peor = min(peor, p[1]-H(x, p[0]))
    return peor
def diag(x0, s, A_z, A_y, B, g=None, l=None, xplano=None, ang=None):
    """pie en el pilote (z = A_z) a altura A_y, sube hasta que libre LUZ_D; cabeza B=(z,y) fija"""
    xa = xd(x0, s) if xplano is None else xplano
    y = A_y
    while diag_ok(xa, (A_z, y), B) < LUZ_D and y < B[1]-0.10: y += 0.01
    if ang:                                   # mismo arranque, cabeza más cerca para llegar al ángulo pedido
        sg = 1 if B[0] > A_z else -1; B = (A_z+sg*(B[1]-y)/math.tan(math.radians(ang)), B[1])
    g = g or G['est']; l = l or G['lin']
    A3, B3 = np.array([xa+0.02, y, A_z]), np.array([xa+0.02, B[1], B[0]])
    g.caja(barra(A3, B3, 0.04, 0.08, up=(0, 0, 1)), QUEMD, l)
    dd = (B3-A3)/np.linalg.norm(B3-A3)
    for P in (A3+dd*0.06, B3-dd*0.05): perno_x(g, xa-0.06, xa+0.10, P[1], P[2])
    L = float(np.linalg.norm(B3-A3)); ang = math.degrees(math.atan2(abs(B[1]-y), abs(B[0]-A_z)))
    return y, L, ang, diag_ok(xa, (A_z, y), B), B[0]
INF = {'diagonales': {}, 'pilotes': {}}
# ---------------- pilotes, vigas, diagonales
for x0, s in FR:
    for zr in (ZL, ZH):
        t = H(x0, zr); yb = t-EMP
        cyl(G['est'], x0, zr, yb, VB, RP, EUCA)
        cyl(G['est'], x0, zr, VB, VT, RP, EUCA, med=-s)
        perno_x(G['est'], x0-0.07, x0+0.07, 1.18, zr-0.025); perno_x(G['est'], x0-0.07, x0+0.07, 1.18, zr+0.025)
        INF['pilotes']['%s_%.2f' % ('bajo' if zr == ZL else 'alto', x0)] = {'terreno': round(t, 3), 'libre': round(VT-t, 3), 'total': round(VT-t+EMP, 3), 'piso_sobre_terreno': round(PISO-t, 3)}
    caja(G['est'], G['lin'], xv(x0, s), xv(x0, s)+0.04, VB, VT, 0, 2.0, QUEM)
    # D1 pie de amigo lado bajo (solo sin baranda)
    r = diag(x0, s, ZL-RP, 0.40, (0.04, 1.17), G['d1'], G['linD1']); INF['diagonales']['D1_%.2f' % x0] = r
    # D2 y D3: V con vértice bajo la vigueta central
    r = diag(x0, s, ZL+RP, 0.55, (VZ-0.02, 1.17)); INF['diagonales']['D2_%.2f' % x0] = r
    r = diag(x0, s, ZH-RP, 0.80, (VZ+0.02, 1.17), ang=ANG); INF['diagonales']['D3_%.2f' % x0] = r
    # D4 pie de amigo lado alto
    r = diag(x0, s, ZH+RP, 0.95, (1.94, 1.17), ang=ANG); INF['diagonales']['D4_%.2f' % x0] = r
# ---------------- viguetas, listones de amarre, teca
for yc in YC:
    caja(G['est'], G['lin'], 0, 2.5, VG0, VG1, yc-0.02, yc+0.02, QUEM)
    z0 = yc+0.02 if yc < 0.1 else yc-0.06
    caja(G['est'], G['lin'], 0, 2.5, 1.248, 1.278, z0, z0+0.04, QUEMT)
paso = (2.5-0.08)/27
for i in range(28):
    x0 = i*paso; caja(G['teca'], G['linT'], x0, x0+0.08, VG1, PISO, 0, 2.0, TECA)
# ---------------- diagonales longitudinales (polín 4x4) en la fila baja: P3-P4 y P2-P1
zl = ZL-RP-0.02
for xa, xb in ((1.65+RP, 2.45-RP), (0.85-RP, 0.05+RP)):
    ylo = H(xa, zl)+LUZ_D+0.03
    while min(ylo+(1.08-ylo)*t-0.03-H(xa+(xb-xa)*t, zl) for t in np.linspace(0, 1, 20)) < LUZ_D: ylo += 0.01
    A, B = np.array([xa, ylo, zl]), np.array([xb, 1.08, zl])
    G['est'].caja(barra(A, B, 0.04, 0.04), QUEMD, G['lin'])
    dd = (B-A)/np.linalg.norm(B-A)
    for P in (A+dd*0.04, B-dd*0.04): perno_z(G['est'], P[0], P[1], zl-0.04, ZL+0.07)
    INF['diagonales']['long_%.2f' % xa] = (round(ylo, 3), round(float(np.linalg.norm(B-A)), 3))
# ---------------- baranda op1
b, lb = G['bar1'], G['linB1']
TOPL, PT = 2.25, 2.15
HV = [PISO+(PT-0.08-PISO)*k/3 for k in (1, 2)]
for x0, s in FR:                                       # lado bajo: la viga sale 8 cm y pasa entre los listones
    v = xv(x0, s)
    caja(b, lb, v, v+0.04, VB, VT, -0.08, 0, QUEM)
    ya, L1, a1, c1, _ = diag(x0, s, ZL-RP, 0.40, (-0.04, 1.06), b, lb, xplano=v)   # D1 hasta el par de listones
    arr = 1.06-0.13
    for xa_ in (v-0.04, v+0.04): caja(b, lb, xa_, xa_+0.04, arr, TOPL, -0.08, 0, PINOB)
    for y in (VB+0.025, VT-0.025): perno_x(b, v-0.05, v+0.09, y, -0.04)
    INF['diagonales']['D1op1_%.2f' % x0] = (ya, L1, a1, c1); INF.setdefault('arranque_bajo', {})['%.2f' % x0] = round(arr, 3)
for xe, sg in ((0.0, -1), (2.5, 1)):                   # laterales: pares en los pilotes, anclados al rollizo
    x0 = 0.05 if xe == 0 else 2.45
    xa, xb = (xe-0.08, xe) if sg < 0 else (xe, xe+0.08)
    for zr in ((ZL, ZH) if xe == 0 else (ZL,)):          # 30-nov: lateral de x=2,50 sin baranda (solo el par de la esquina)
        t = H(x0, zr); a = min(t+0.75*(VT-t), VT-0.25)
        for za in (zr-0.06, zr+0.02): caja(b, lb, xa, xb, a, TOPL, za, za+0.04, PINOB)
        caja(b, lb, xa, xb, a, a+0.17, zr-0.02, zr+0.02, PINOB)
        for h in (a+0.05, a+0.12, a+0.19): perno_x(b, min(xa, x0)-0.01, max(xb, x0)+0.01, h, zr)
        INF.setdefault('arranque_lat', {})['%.2f_%.2f' % (x0, zr)] = round(a, 3)
    if xe != 0: continue
    xi = (xe, xe+0.02) if sg < 0 else (xe-0.02, xe)
    caja(b, lb, xi[0], xi[1], PT-0.08, PT, 0.02, ZH+0.06, TECA)
    for h in HV: b.caja(barra(((xa+xb)/2, h, 0.0), ((xa+xb)/2, h, ZH+0.06), 0.012, 0.012), HIERRO)
caja(b, lb, 0.0, 2.5, PT-0.08, PT, 0.0, 0.02, TECA)
for h in HV: b.caja(barra((-0.06, h, -0.04), (2.56, h, -0.04), 0.012, 0.012), HIERRO)
# ---------------- terreno natural (sin recortes)
XS = np.arange(-2.25, 4.75+1e-9, 0.10); ZS = np.arange(-3.0, 4.5+1e-9, 0.10)
HG = np.array([[H(x, z) for x in XS] for z in ZS])
old = json.load(open(AQ+'fuente/datos/deck_28nov.json'))['grupos']
Lo = Grupo(old['lindero']).l.copy(); Lo[:, 2] -= 0.50
A, B = Lo[0], Lo[-1]
lado = lambda x, z: np.sign((B[0]-A[0])*(z-A[2])-(B[2]-A[2])*(x-A[0])); dentro = lado(1.25, 1.0)
tg = Grupo(); TER, RES, SUE = (201, 206, 184), (178, 190, 160), (150, 128, 100)
P = lambda i, j: (XS[i], HG[j, i], ZS[j])
for j in range(len(ZS)-1):
    for i in range(len(XS)-1):
        col = RES if lado((XS[i]+XS[i+1])/2, (ZS[j]+ZS[j+1])/2) != dentro else TER
        tg.quad(P(i, j), P(i, j+1), P(i+1, j+1), P(i+1, j), col)
base = HG.min()-0.6; ni, nj = len(XS)-1, len(ZS)-1
def pared(seq):
    for (xa, ha, za), (xb, hb, zb) in zip(seq[:-1], seq[1:]):
        tg.quad((xa, base, za), (xb, base, zb), (xb, hb, zb), (xa, ha, za), SUE); G['lin'].linea((xa, ha, za), (xb, hb, zb))
pared([P(i, 0) for i in range(ni+1)]); pared([P(i, nj) for i in range(ni+1)][::-1]); pared([P(0, j) for j in range(nj+1)][::-1]); pared([P(ni, j) for j in range(nj+1)])
for (i, j) in ((0, 0), (ni, 0), (0, nj), (ni, nj)): x, h, z = P(i, j); G['lin'].linea((x, base, z), (x, h, z))
c1, c2 = Grupo(), Grupo()
cs = plt.contour(XS, ZS, HG+OFF, levels=np.arange(2820, 2840, 0.5))
for lev, segs in zip(cs.levels, cs.allsegs):
    g = c2 if abs(lev-round(lev/2)*2) < 1e-6 else c1
    for sg in segs:
        for (xa, za), (xb, zb) in zip(sg[:-1], sg[1:]): g.linea((xa, lev-OFF+0.02, za), (xb, lev-OFF+0.02, zb))
ln = Grupo()
for a, c in Lo.reshape(-1, 2, 3):
    if all(-2.25 <= p[0] <= 4.75 and -3.0 <= p[2] <= 4.5 for p in (a, c)): ln.linea((a[0], H(a[0], a[2])+0.03, a[2]), (c[0], H(c[0], c[2])+0.03, c[2]))
# ---------------- salida
grupos = {'est': G['est'].a_json(), 'lin': G['lin'].a_json('l'), 'teca': G['teca'].a_json(), 'linT': G['linT'].a_json('l'),
          'terreno': tg.a_json(), 'curvas': c1.a_json('l'), 'curvas10': c2.a_json('l'), 'lindero': ln.a_json('l'),
          'bar1': G['bar1'].a_json(), 'linB1': G['linB1'].a_json('l'), 'd1': G['d1'].a_json(), 'linD1': G['linD1'].a_json('l')}
json.dump({'centro': [1.25, 0.75, 1.0], 'cota_piso': 2832.10, 'grupos': grupos}, open(AQ+'modelo/deck.json', 'w'), separators=(',', ':'))
json.dump(INF, open(AQ+'fuente/datos/info.json', 'w'), indent=1, default=float)
for k, v in INF['diagonales'].items(): print(k, [round(float(x), 3) for x in v])
for k, v in INF['pilotes'].items(): print(k, v)
print(INF.get('arranque_bajo'), INF.get('arranque_lat'))
