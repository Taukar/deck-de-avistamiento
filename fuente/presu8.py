"""Presupuesto deck (base y op1) con precios de Gestión de materiales (datos.json 29-nov-2026). MO 70 %. Precios con IVA."""
import json
MO = 0.70
r1000 = lambda v: int(round(v/1000.0))*1000
base = [('Alfarda pino inmunizado cepillado Ø10 × 4,00 m (pilotes)', '2 und', 2, 86900, 'Homecenter · 29-nov-2026 (captura)'),
        ('Estacón inmunizado Ø10 × 2,20 m (2 pilotes altos)', '1 und', 1, 49900, 'Homecenter · 29-nov-2026 (captura)'),
        ('Pino 4 × 8,5 × 3,00 m inmunizado (incluye 3 para listones de amarre)', '15 und', 15, 27900, 'Homecenter · 29-oct-2026 (web)'),
        ('Teca seca deck 8 × 1,8 cm (por m²)', '5,5 m²', 5.5, 115000, 'Sandra Castro – Piso Teca · 24-sep-2026'),
        ('Madera polín 4 × 4 × 3,00 m (diagonales longitudinales)', '1 und', 1, 10000, 'Ferretería Industrial-izada · 21-sep-2026'),
        ('Inmunizante Stacon negro, galón', '2 gal', 2, 56900, 'Homecenter · 15-jul-2026'),
        ('Varilla roscada ½" galvanizada (set de 9 × 1 m)', '2 sets', 2, 81900, 'Homecenter · 29-oct-2026'),
        ('Tuerca hexagonal zinc ½"', '110 und', 110, 252, 'Mundial de Tornillos · ref. 29-nov'),
        ('Arandela plana zinc ½"', '110 und', 110, 199, 'Mundial de Tornillos · ref. 29-nov'),
        ('Tornillo madera irizado 8 × 1½" (paq. 100), teca por debajo', '3 paq', 3, 7900, 'Homecenter · 29-nov-2026 (web)'),
        ('Tornillo madera irizado 10 × 2½" (paq. 100), listón a vigueta', '1 paq', 1, 12900, 'Homecenter · 29-nov-2026 (web)')]
op1 = [('Pino 4 × 8,5 × 3,00 m inmunizado (16 listones de parales)', '8 und', 8, 27900, 'Homecenter · 29-oct-2026 (web)'),
       ('Teca seca 8 × 2 cm para pasamanos (6,0 m)', '0,55 m²', 0.55, 115000, 'Sandra Castro – Piso Teca · 24-sep-2026'),
       ('Varilla corrugada 12 mm × 6 m', '3 und', 3, 24500, 'Ferretería JA SAS · 25-nov-2026'),
       ('Varilla roscada zinc ½" (por metro)', '7 m', 7, 11246, 'Mundial de Tornillos · precio fijado'),
       ('Tuerca hexagonal zinc ½"', '56 und', 56, 252, 'Mundial de Tornillos · ref. 29-nov'),
       ('Arandela plana zinc ½"', '56 und', 56, 199, 'Mundial de Tornillos · ref. 29-nov'),
       ('Inmunizante Stacon negro, galón', '1 gal', 1, 56900, 'Homecenter · 15-jul-2026'),
       ('Tornillo madera irizado 10 × 2½" (paq. 100), pasamanos', '1 paq', 1, 12900, 'Homecenter · 29-nov-2026 (web)')]
out = {}
for k, L in (('base', base), ('op1', op1)):
    rows = [(a, c, u, round(q*u), f) for a, c, q, u, f in L]
    mat = sum(r[3] for r in rows); mo = r1000(mat*MO)
    out[k] = {'items': rows, 'materiales': r1000(mat), 'mo': mo, 'total': r1000(mat)+mo}
    print(k, mat, mo, out[k]['total'])
out['op1']['total_deck'] = out['base']['total']+out['op1']['total']
print('deck+op1', out['op1']['total_deck'])
json.dump(out, open('presu8.json', 'w'), ensure_ascii=False, indent=1)
