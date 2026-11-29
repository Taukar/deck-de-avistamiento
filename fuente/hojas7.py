import json
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
plt.rcParams['font.family'] = ['Liberation Sans', 'DejaVu Sans']
P = json.load(open('presu7.json'))
f = lambda v: f"{v:,}".replace(',', '.')
HDR = (203/255, 218/255, 237/255); GRIS = (217/255, 217/255, 217/255); LIN = '#9a9a9a'
NOTA = 'Envío: el material del deck se despacha junto con el material restante de la cabaña.'
fig = plt.figure(figsize=(11, 8.5)); ax = fig.add_axes([0, 0, 1, 1]); ax.set_xlim(0, 11); ax.set_ylim(8.5, 0); ax.axis('off')
X = [0.3, 4.95, 5.7, 6.65, 7.7, 10.7]; rh, fs = 0.36, 9.2
y = 0.6
ax.add_patch(plt.Rectangle((X[0], y), X[-1]-X[0], rh+0.1, fc=HDR, ec=LIN, lw=.8))
ax.text((X[0]+X[-1])/2, y+(rh+0.1)/2, 'PRESUPUESTO DECK DE AVISTAMIENTO', ha='center', va='center', fontsize=fs+3, weight='bold'); y += rh+0.1
AL = ['left', 'center', 'right', 'right', 'left']
def fila(cells, fc, bold):
    global y
    for i, t in enumerate(cells):
        xl, xr = X[i], X[i+1]
        ax.add_patch(plt.Rectangle((xl, y), xr-xl, rh, fc=fc, ec=LIN, lw=.6))
        ha = AL[i]; xx = {'left': xl+0.08, 'center': (xl+xr)/2, 'right': xr-0.08}[ha]
        ax.text(xx, y+rh/2, t, ha=ha, va='center', fontsize=fs, weight='bold' if bold else 'normal')
    y += rh
fila(('ÍTEM', 'CANT.', 'VR. UNITARIO', 'VALOR', 'FUENTE'), GRIS, True)
for a, c, u, v, s in P['base']['items']: fila((a, c, f(u), f(v), s), 'w', False)
fila(('SUBTOTAL MATERIALES', '', '', f(P['base']['materiales']), ''), GRIS, True)
fila(('MANO DE OBRA (70 % de materiales)', '', '', f(P['base']['mo']), ''), 'w', False)
fila(('TOTAL', '', '', f(P['base']['total']), ''), GRIS, True)
ax.text(X[0], y+0.35, NOTA, fontsize=fs, color='#333333')
fig.savefig('/home/claude/out/Suesca_deck_presupuesto_rev7.pdf'); fig.savefig('/home/claude/out/Suesca_deck_presupuesto_rev7.jpg', dpi=150, pil_kwargs={'quality': 90})
fig = plt.figure(figsize=(11, 8.5)); ax = fig.add_axes([0, 0, 1, 1]); ax.set_xlim(0, 11); ax.set_ylim(8.5, 0); ax.axis('off')
x0, xa, xb, x1, rh, fs = 0.9, 2.9, 8.3, 10.1, 0.62, 12
filas = [('Base', 'Deck en teca 2,50 × 2,00 m sobre 8 pilotes, sin baranda', P['base']['total']),
         ('Con baranda op1', 'Deck + baranda de 0,85 m: parales dobles de pino, pasamanos de teca y 2 varillas', P['op1']['total_deck'])]
y = 2.0
ax.add_patch(plt.Rectangle((x0, y), x1-x0, rh, fc=HDR, ec=LIN, lw=.8))
ax.text((x0+x1)/2, y+rh/2, 'DECK DE AVISTAMIENTO · CUADRO DE OPCIONES', ha='center', va='center', fontsize=fs+2, weight='bold'); y += rh
for xl, xr, t, ha in ((x0, xa, 'OPCIÓN', 'left'), (xa, xb, 'DESCRIPCIÓN', 'left'), (xb, x1, 'VALOR TOTAL', 'right')):
    ax.add_patch(plt.Rectangle((xl, y), xr-xl, rh, fc=GRIS, ec=LIN, lw=.8))
    ax.text(xl+0.12 if ha == 'left' else xr-0.12, y+rh/2, t, ha=ha, va='center', fontsize=fs, weight='bold')
y += rh
for o, d, v in filas:
    for xl, xr in ((x0, xa), (xa, xb), (xb, x1)): ax.add_patch(plt.Rectangle((xl, y), xr-xl, rh*1.3, fc='w', ec=LIN, lw=.6))
    ax.text(x0+0.12, y+rh*0.65, o, va='center', fontsize=fs, weight='bold')
    ax.text(xa+0.12, y+rh*0.65, d, va='center', fontsize=fs-2)
    ax.text(x1-0.12, y+rh*0.65, f(v), va='center', ha='right', fontsize=fs, weight='bold')
    y += rh*1.3
ax.text(x0, y+0.4, 'Incluye materiales y mano de obra (70 % de materiales). ' + NOTA, fontsize=9.5, color='#333333')
fig.savefig('/home/claude/out/Suesca_deck_opciones_rev5.pdf'); fig.savefig('/home/claude/out/Suesca_deck_opciones_rev5.jpg', dpi=150, pil_kwargs={'quality': 90})
