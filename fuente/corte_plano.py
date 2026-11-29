"""Corte transversal con baranda op1 (eje x = 0,85), carta horizontal 1:20, estilo planos de Andrés."""
import json, math, numpy as np
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from matplotlib.patches import Polygon, Rectangle, Circle
import generador as G0
from generador import H, ZL, ZH, RP, VB, VT, VG0, VG1, PISO, YC, EMP
INF = json.load(open('/home/claude/deck-de-avistamiento/fuente/datos/info.json'))
X0 = 0.85; K = 'k'; GC = '#bdbdbd'; GL = '#e6e6e6'
plt.rcParams['font.family'] = 'DejaVu Sans'
fig = plt.figure(figsize=(11, 8.5)); ESC = 20.0
ax = fig.add_axes([0, 0, 1, 1]); ax.set_xlim(0, 279); ax.set_ylim(0, 216); ax.axis('off')
OX, OY = 105, 55                                       # mm en la hoja para z=0, y=0.4
P = lambda z, y: (OX+z*1000/ESC, OY+(y-0.40)*1000/ESC)
def poly(pts, fc='white', lw=0.5, ls='-', z=2):
    ax.add_patch(Polygon([P(*p) for p in pts], closed=True, fc=fc, ec=K, lw=lw, ls=ls, zorder=z))
def rect(z0, z1, y0, y1, **kw): poly([(z0, y0), (z1, y0), (z1, y1), (z0, y1)], **kw)
def bar(A, B, w, **kw):
    A, B = np.array(A), np.array(B); d = (B-A)/np.linalg.norm(B-A); n = np.array([-d[1], d[0]])*w/2
    poly([A+n, B+n, B-n, A-n], **kw)
def txt(z, y, t, dz=0, dy=0, ha='left', fs=6.5):
    a = P(z, y); ax.annotate(t, a, (a[0]+dz, a[1]+dy), fontsize=fs, ha=ha, va='center', arrowprops=dict(arrowstyle='-', lw=0.3), zorder=9)
def cv(z, y0, y1, t, lado=1):
    a, b = P(z, y0), P(z, y1); ax.annotate('', a, b, arrowprops=dict(arrowstyle='<->', lw=0.25, shrinkA=0, shrinkB=0), zorder=8)
    ax.text(a[0]+lado*1.5, (a[1]+b[1])/2, t, fontsize=7, ha='left' if lado > 0 else 'right', va='center', zorder=8, bbox=dict(fc='white', ec='none', pad=0.2))
def ch(y, z0, z1, t, dy=-3):
    a, b = P(z0, y), P(z1, y); ax.annotate('', a, b, arrowprops=dict(arrowstyle='<->', lw=0.25, shrinkA=0, shrinkB=0), zorder=8)
    ax.text((a[0]+b[0])/2, a[1]+dy, t, fontsize=7, ha='center', va='center', zorder=8)
# terreno
zs = np.linspace(-0.9, 2.9, 80); prof = [(z, H(X0, z)) for z in zs]
poly(prof+[(2.9, -0.35), (-0.9, -0.35)], fc=GL, lw=0, z=0)
ax.plot(*zip(*[P(*p) for p in prof]), color=K, lw=0.9, zorder=1)
# laterales de la baranda (vistos al fondo, en x = 0)
a_l = INF['arranque_lat']['0.05_0.28']; ah = INF['arranque_lat']['0.05_1.57']
for zr, a in ((ZL, a_l), (ZH, ah)):
    rect(zr-0.06, zr-0.02, a, 2.25, lw=0.3, fc='none', z=1); rect(zr+0.02, zr+0.06, a, 2.25, lw=0.3, fc='none', z=1)
rect(0.02, ZH+0.06, 2.07, 2.15, lw=0.3, fc='none', z=1)
for h in (1.30+0.77/3, 1.30+2*0.77/3): ax.plot(*zip(P(0.0, h), P(ZH+0.06, h)), color=K, lw=0.3, zorder=1)
# pilotes (cortados)
for zr in (ZL, ZH):
    t = H(X0, zr); rect(zr-RP, zr+RP, t-EMP, VB, fc=GC, lw=0.9, z=3)
    ax.plot(*zip(P(zr-RP, t), P(zr+RP, t)), color=K, lw=0.3, ls=':', zorder=4)
# diagonales (vistas, en el plano junto a la viga)
D = INF['diagonales']
bar((ZL+RP, D['D2_0.85'][0]), (0.98, 1.17), 0.08, lw=0.5)
bar((ZH-RP, D['D3_0.85'][0]), (D['D3_0.85'][4], 1.17), 0.08, lw=0.5)
bar((ZH+RP, D['D4_0.85'][0]), (D['D4_0.85'][4], 1.17), 0.08, lw=0.5)
# viga cortada con su prolongación entre listones, viguetas, listones de amarre y teca
rect(-0.08, 2.0, VB, VT, fc=GC, lw=0.9, z=5)
for yc in YC:
    rect(yc-0.02, yc+0.02, VG0, VG1, fc='#888888', lw=0.9, z=6)
    z0 = yc+0.02 if yc < 0.1 else yc-0.06; rect(z0, z0+0.04, 1.248, 1.278, fc='#cfcfcf', lw=0.5, z=6)
rect(0, 2.0, VG1, PISO, fc='#666666', lw=0.9, z=6)
# baranda del lado bajo: D1 hasta el par de listones, listones, pasamanos y varillas
d1 = D['D1op1_0.85']; bar((ZL-RP, d1[0]), (-0.04, 1.06), 0.08, fc=GC, lw=0.9, z=4)
arr = INF['arranque_bajo']['0.85']
rect(-0.08, 0, arr, 2.25, lw=0.5, z=7, fc='white')
rect(0, 0.02, 2.07, 2.15, fc='#666666', lw=0.9, z=8)
v1, v2 = 1.30+0.77/3, 1.30+2*0.77/3
for v in (v1, v2): ax.add_patch(Circle(P(-0.04, v), 0.006*1000/ESC, fc=K, zorder=9))
for y in (VB+0.025, VT-0.025, 1.06-0.05, 1.06-0.11): ax.add_patch(Circle(P(-0.04, y), 0.0064*1000/ESC, fc='white', ec=K, lw=0.4, zorder=9))
# ---- cotas
ch(2.52, -0.08, 0, '0.08', dy=3); ch(2.52, 0, 2.0, '2.00', dy=3)
ch(2.38, 0, ZL, '0.28', dy=3); ch(2.38, ZL, ZH, '1.29', dy=3); ch(2.38, ZH, 2.0, '0.43', dy=3)
for z in (-0.08, 0, ZL, ZH, 2.0): ax.plot(*zip(P(z, 2.30), P(z, 2.56)), color=K, lw=0.2, ls=':')
zc = -1.00
cv(zc, PISO, v1, '0.26', -1); cv(zc, v1, v2, '0.26', -1); cv(zc, v2, 2.07, '0.26', -1); cv(zc, 2.07, 2.15, '0.08', -1); cv(zc, 2.15, 2.25, '0.10', -1)
cv(zc-0.30, PISO, 2.15, '0.85', -1); cv(zc-0.30, 2.15, 2.25, '', -1)
for y in (PISO, v1, v2, 2.07, 2.15, 2.25): ax.plot(*zip(P(zc-0.32, y), P(-0.09, y)), color=K, lw=0.2, ls=':')
tL, tH = H(X0, ZL), H(X0, ZH)
cv(ZL+0.17, tL, PISO, '%.2f' % (PISO-tL)); cv(ZH+0.17, tH, PISO, '%.2f' % (PISO-tH))
cv(ZL-0.14, tL-EMP, tL, '0.60', -1)
# ---- nombres
txt(-0.08, 2.20, 'LISTONES PINO 4 x 8 (PAR)', -8, 10, 'right')
txt(0.01, 2.11, 'PASAMANOS TECA 8 x 2', 16, 10)
txt(-0.04, v2, 'VARILLA CORRUGADA 12 mm', -8, 0, 'right'); txt(-0.04, v1, 'VARILLA CORRUGADA 12 mm', -8, 0, 'right')
txt(1.2, 1.29, 'PISO TECA 8 x 1.8', 10, 14); txt(0.51, 1.24, 'VIGUETA 4 x 8 + LISTÓN DE AMARRE 4 x 3', 10, 26)
txt(1.5, 1.18, 'VIGA 4 x 8 (PASA ENTRE LISTONES)', 30, 22)
txt(0.10, 0.80, 'PIE DE AMIGO 4 x 8 HASTA LOS LISTONES', -28, -14, 'right')
txt(0.68, 0.88, 'DIAGONAL 4 x 8', 6, -16); txt(1.70, 1.09, 'PIE DE AMIGO 4 x 8 · 45°', 34, -6)
txt(1.40, 1.07, 'DIAGONAL 4 x 8 · 45°', 46, -20)
txt(ZH, 0.55, 'ALFARDA Ø10', 22, -26); txt(1.25, H(X0, 1.25), 'TERRENO NATURAL', 50, -20)
txt(ZH+0.05, 2.11, 'BARANDA LATERAL (AL FONDO)', 16, 8)
ax.text(140, 205, 'DECK DE AVISTAMIENTO · CORTE CON BARANDA OP1 · 1:20', fontsize=10, ha='center', weight='bold')
ax.text(140, 12, 'DIAGONALES A MÍN. 0.05 DEL TERRENO · COTAS EN m', fontsize=6.5, ha='center')
fig.savefig('/home/claude/out/Suesca_deck_corte_baranda_rev3.pdf'); fig.savefig('/home/claude/out/Suesca_deck_corte_baranda_rev3.jpg', dpi=150)
