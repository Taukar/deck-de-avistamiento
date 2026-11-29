"""Herramientas para editar modelo/deck.json (grupos con base64: p Float32 xyz, n Int8 xyz, c Uint8 rgb; líneas l Float32)."""
import json, base64, numpy as np
def dec(s, t): return np.frombuffer(base64.b64decode(s), t)
def enc(a): return base64.b64encode(np.ascontiguousarray(a).tobytes()).decode()
class Grupo:
    def __init__(s, g=None):
        g = g or {}
        s.p = dec(g['p'], np.float32).reshape(-1, 3).copy() if g.get('p') else np.zeros((0, 3), np.float32)
        s.n = dec(g['n'], np.int8).reshape(-1, 3).copy() if g.get('n') else np.zeros((0, 3), np.int8)
        s.c = dec(g['c'], np.uint8).reshape(-1, 3).copy() if g.get('c') else np.zeros((0, 3), np.uint8)
        s.l = dec(g['l'], np.float32).reshape(-1, 3).copy() if g.get('l') else np.zeros((0, 3), np.float32)
    def tris(s): return s.p.reshape(-1, 3, 3)
    def quitar_tris(s, mask):  # mask por triángulo (True = quitar)
        k = np.repeat(~mask, 3)
        s.p, s.n, s.c = s.p[k], s.n[k], s.c[k]
    def quitar_lin(s, mask):
        k = np.repeat(~mask, 2); s.l = s.l[k]
    def segs(s): return s.l.reshape(-1, 2, 3)
    def tri(s, a, b, c_, col):
        a, b, c_ = map(np.asarray, (a, b, c_)); nn = np.cross(b-a, c_-a); L = np.linalg.norm(nn) or 1; nn = np.round(nn/L*127).astype(np.int8)
        s.p = np.vstack([s.p, [a, b, c_]]).astype(np.float32); s.n = np.vstack([s.n, [nn]*3]); s.c = np.vstack([s.c, [col]*3]).astype(np.uint8)
    def quad(s, a, b, c_, d, col): s.tri(a, b, c_, col); s.tri(a, c_, d, col)
    def linea(s, a, b): s.l = np.vstack([s.l, [a, b]]).astype(np.float32)
    def caja(s, P, col, lineas=None):
        """P: 8 vértices en orden [0..3 cara inferior, 4..7 superior] (cualquier caja orientada)."""
        P = [np.asarray(x, float) for x in P]; ctr = sum(P)/8
        caras = [(0, 1, 2, 3), (4, 7, 6, 5), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)]
        for f in caras:
            a, b, c_, d = (P[i] for i in f)
            nn = np.cross(b-a, c_-a)
            if np.dot(nn, (a+b+c_+d)/4-ctr) < 0: a, b, c_, d = d, c_, b, a
            s.quad(a, b, c_, d, col)
        if lineas is not None:
            for i, j in ((0, 1), (1, 2), (2, 3), (3, 0), (4, 5), (5, 6), (6, 7), (7, 4), (0, 4), (1, 5), (2, 6), (3, 7)): lineas.linea(P[i], P[j])
    def a_json(s, tipo='tri'):
        if tipo == 'tri': return {'cnt': int(len(s.p)), 'p': enc(s.p.astype(np.float32)), 'n': enc(s.n.astype(np.int8)), 'c': enc(s.c.astype(np.uint8))}
        return {'lcnt': int(len(s.l)), 'l': enc(s.l.astype(np.float32))}
def caja_ejes(x0, x1, y0, y1, z0, z1):
    return [(x0, y0, z0), (x1, y0, z0), (x1, y0, z1), (x0, y0, z1), (x0, y1, z0), (x1, y1, z0), (x1, y1, z1), (x0, y1, z1)]
def barra(A, B, w, h, up=(0, 1, 0)):
    """caja de sección w (ancho, lateral) x h (alto) a lo largo de A→B"""
    A, B = np.asarray(A, float), np.asarray(B, float); d = (B-A)/np.linalg.norm(B-A)
    side = np.cross(d, up); side /= np.linalg.norm(side); upv = np.cross(side, d)
    o = [(-w/2, -h/2), (w/2, -h/2), (w/2, h/2), (-w/2, h/2)]
    bot = [A+side*a+upv*b for a, b in o]; top = [B+side*a+upv*b for a, b in o]
    return [bot[0], bot[1], top[1], top[0], bot[3], bot[2], top[2], top[3]]
