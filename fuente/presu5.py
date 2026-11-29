"""Presupuesto deck (base y op1) — mano de obra 70 % de materiales. Precios con IVA, Homecenter 29-nov-2026 salvo indicación."""
import json
MO = 0.70
r1000 = lambda v: int(round(v/1000.0))*1000
TA = round(32900*0.8)  # tuercas + arandelas con 20 % menos
base = [('Alfarda pino inmunizado cepillado Ø10 × 4,00 m (pilotes)', '3 und', 3, 86900, 'Homecenter'),
        ('Pino 4 × 8,5 × 3,00 m inmunizado (incluye 3 para listones de amarre)', '15 und', 15, 27900, 'Homecenter'),
        ('Teca para deck 8 × 1,8 cm (por m²)', '5,5 m²', 5.5, 130900, 'Forandes, Bogotá'),
        ('Inmunizante (Stacon) galón', '2 gal', 2, 56900, 'Homecenter'),
        ('Varilla roscada ½" galvanizada (set de 9 × 1 m)', '2 sets', 2, 81900, 'Homecenter'),
        ('Tuerca hexagonal + arandela plana ½" (paq. 30)', '4 paq', 4, TA, 'Homecenter −20 %'),
        ('Pernos de ojo ½" × 6"', '4 und', 4, 15000, 'Estimado'),
        ('Guaya ¼" galvanizada', '3 m', 3, 7900, 'Homecenter (referencia)'),
        ('Templadores ½" × 8"', '2 und', 2, 29900, 'Homecenter'),
        ('Perros ¼" (paquete de 4)', '3 paq', 3, 7900, 'Homecenter (referencia)'),
        ('Guardacabos ¼"', '4 und', 4, 1500, 'Estimado'),
        ('Tornillo madera irizado 8 × 1½" (paq. 100), teca por debajo', '3 paq', 3, 7900, 'Homecenter'),
        ('Tornillo madera irizado 10 × 2½" (paq. 100), listón a vigueta', '1 paq', 1, 12900, 'Homecenter')]
op1 = [('Pino 4 × 8,5 × 3,00 m inmunizado (16 listones de parales)', '8 und', 8, 27900, 'Homecenter'),
       ('Teca 8 × 2 cm para pasamanos (6,1 m)', '0,55 m²', 0.55, 130900, 'Forandes, Bogotá'),
       ('Varilla corrugada 12 mm × 6 m', '3 und', 3, 20990, 'Homecenter'),
       ('Varilla roscada ½" galvanizada (set de 9 × 1 m)', '1 set', 1, 81900, 'Homecenter'),
       ('Tuerca hexagonal + arandela plana ½" (paq. 30)', '2 paq', 2, TA, 'Homecenter −20 %'),
       ('Inmunizante (Stacon) galón', '1 gal', 1, 56900, 'Homecenter'),
       ('Tornillo madera irizado 10 × 2½" (paq. 100), pasamanos', '1 paq', 1, 12900, 'Homecenter')]
out = {}
for k, L in (('base', base), ('op1', op1)):
    rows = [(a, c, u, round(q*u), f) for a, c, q, u, f in L]
    mat = sum(r[3] for r in rows); mo = r1000(mat*MO)
    out[k] = {'items': rows, 'materiales': r1000(mat), 'mo': mo, 'total': r1000(mat)+mo}
    print(k, mat, mo, out[k]['total'])
out['op1']['total_deck'] = out['base']['total']+out['op1']['total']
print('deck+op1', out['op1']['total_deck'])
json.dump(out, open('presu5.json', 'w'), ensure_ascii=False, indent=1)
