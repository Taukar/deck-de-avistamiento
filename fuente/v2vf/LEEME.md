# Deck de avistamiento · V2VF (aprobado el 1 de diciembre de 2026)

Copia de trabajo del 3D aprobado, para modificar la estructura en otros chats. No es la página del cliente.

- `deck_V2VF.json`: modelo 3D aprobado (mismo formato que `modelo/deck.json`).
- `generador2.py`: genera el modelo (correr desde `fuente/`; escribe `modelo/deck.json` y `fuente/datos/info_v2.json`).
- `corte_svg2.py`: planta y corte del portal. `presu11.py` / `presu11.json`: presupuesto V2 (deck 2.965.000, con baranda 3.823.000).
- Geometría: deck 2,00 × 2,50; x a lo ancho (0..2,00), z desde el volado (0..2,50); 6 pilotes en x 0,05 y 1,95, filas z 0,28 · 1,175 · 2,07; viga central x 1,00 sobre brazos transversales; escalón 0,80 × 0,40 en x 2,02..2,42, z 1,70..2,50.
