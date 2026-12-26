"""
Arcades (blanc, sable ; petite d'un bloc, grande de deux blocs) : mêmes ouvertures, mêmes enduits, mais de vrais arcs ronds au lieu de marches d'escalier.
Modèles OBJ, images d'aujourd'hui réemployées : mur (enduit), listel (pris sur l'image des piédroits), dessous de l'arc (piédroit).
"""
import math

import numpy as np

# petite : cercle de centre (8 ; 5), rayon 7, imposte à 3, piédroits à 2 du bord ; grande : centre (16 ; -2,7), rayon 15,7, imposte 8 points plus bas que la naissance
PETITE = dict(c=(8.0, 5.0), r=7.0)
GRANDE = dict(c=(16.0, -2.7), r=15.7)
LISTEL = 2.0


def _bord(c, a):
    """Distance du centre c au bord du bloc [0, 16] x [0, 16] dans la direction a."""
    dx, dy = math.cos(a), math.sin(a)
    t = [1e9]
    if dx > 1e-9:
        t.append((16 - c[0]) / dx)
    if dx < -1e-9:
        t.append(-c[0] / dx)
    if dy > 1e-9:
        t.append((16 - c[1]) / dy)
    if dy < -1e-9:
        t.append(-c[1] / dy)
    return min(v for v in t if v > 0)


class Piece:
    def __init__(self):
        self.f = []                                                   # (matière, 4 points, 4 uv sur 16)

    def quad(self, m, p, uv):
        self.f.append((m, [tuple(v) for v in p], [tuple(v) for v in uv]))

    def front(self, m, p2, uv=None):
        """Quadrilatère (x, y) sur les deux faces du mur : sud (z 16) et nord (z 0) ; uv par défaut : la place du point dans le bloc."""
        uv = uv or [(x, 16 - y) for x, y in p2]
        q = np.array(p2, float)
        a = sum(q[i][0] * q[(i + 1) % 4][1] - q[(i + 1) % 4][0] * q[i][1] for i in range(4))
        if a < 0:
            p2, uv = p2[::-1], uv[::-1]
        self.quad(m, [(x, y, 16.0) for x, y in p2], uv)
        self.quad(m, [(x, y, 0.0) for x, y in p2[::-1]], uv[::-1])

    def dessous(self, p0, p1, l0, l1):
        """Face courbe du dessous, de p0 à p1 (x, y), normale vers l'ouverture ; l : longueur le long de l'arc."""
        self.quad("dessous", [(p0[0], p0[1], 16.0), (p0[0], p0[1], 0.0), (p1[0], p1[1], 0.0), (p1[0], p1[1], 16.0)], [(l0, 0), (l0, 16), (l1, 16), (l1, 0)])

    def miroir(self):
        m = Piece()
        for n, p, u in self.f:
            m.f.append((n, [(16 - x, y, z) for x, y, z in p][::-1], [(16 - a, b) if n in ("mur", "jambe") else (a, b) for a, b in u][::-1]))
        return m


def _arc(P, g, angles, plat=None):
    """Listel, mur et dessous entre les angles donnés (croissants, en degrés) ; plat : hauteur de l'imposte, sous laquelle le listel ne descend pas."""
    c, r = g["c"], g["r"]
    def pt(a, d):
        x, y = c[0] + d * math.cos(a), c[1] + d * math.sin(a)
        return (x, y) if plat is None else (x, max(y, plat))
    l = 0.0
    for a0, a1 in zip(angles, angles[1:]):
        a, b = math.radians(a0), math.radians(a1)
        am = (a + b) / 2
        ba, bb = _bord(c, a), _bord(c, b)
        ea, eb = min(r + LISTEL, ba), min(r + LISTEL, bb)
        s = r * (b - a)
        ua, ub = lambda d: max(0.0, LISTEL - (d - r)), None                    # position sur l'image du piédroit : 2 au bord de l'ouverture, 0 dans le mur
        del ub
        v0, v1 = l % 8.0, l % 8.0 + s
        P.front("listel", [pt(a, r), pt(a, ea), pt(b, eb), pt(b, r)], [(ua(r), v0), (ua(ea), v0), (ua(eb), v1), (ua(r), v1)])
        if ba > r + LISTEL + 0.05 or bb > r + LISTEL + 0.05:
            P.front("mur", [pt(a, ea), pt(a, ba), pt(b, bb), pt(b, eb)])
        P.dessous(pt(b, r), pt(a, r), l + s, l)
        l += s
        del am


def _cotes(P, gauche=True, droite=True, haut=True, y1=16.0):
    if gauche:
        P.quad("dessous", [(0, y1, 0), (0, 0, 0), (0, 0, 16), (0, y1, 16)], [(0, 16 - y1), (0, 16), (16, 16), (16, 16 - y1)])
    if droite:
        P.quad("dessous", [(16, y1, 16), (16, 0, 16), (16, 0, 0), (16, y1, 0)], [(0, 16 - y1), (0, 16), (16, 16), (16, 16 - y1)])
    if haut:
        P.quad("dessous", [(0, 16, 0), (0, 16, 16), (16, 16, 16), (16, 16, 0)], [(0, 0), (0, 16), (16, 16), (16, 0)])


def petite_haut():
    P = Piece()
    c, r = PETITE["c"], PETITE["r"]
    d = math.degrees(math.asin((3.0 - c[1]) / r))                      # l'imposte (y = 3) coupe le cercle
    coin = math.degrees(math.atan2(16 - c[1], 16 - c[0]))
    demi = [d, 14, coin - 20, coin, 90 - 13, 90]
    A = sorted(set(demi + [180 - v for v in demi]))
    _arc(P, PETITE, A, 3.0)
    x = c[0] + r * math.cos(math.radians(d))
    for s in (0, 1):                                                   # bas des piédroits (0..3), petite imposte, joue
        q = Piece()
        q.front("listel", [(0, 0), (2, 0), (2, 3), (0, 3)], [(0, 16), (2, 16), (2, 13), (0, 13)])
        q.quad("dessous", [(2, 3, 16), (2, 0, 16), (2, 0, 0), (2, 3, 0)], [(0, 13), (0, 16), (16, 16), (16, 13)])
        P.f += (q if s == 0 else q.miroir()).f
    _cotes(P)
    return P


def grande(rang):
    """Moitié gauche de la grande arcade : haut (y 0..13 de l'arc) ou milieu (naissance et imposte)."""
    P = Piece()
    c, r = GRANDE["c"], GRANDE["r"]
    if rang == "haut":
        a1 = 180 - math.degrees(math.asin(-c[1] / r))
        coin = math.degrees(math.atan2(16 - c[1], -c[0]))
        _arc(P, GRANDE, [90, 103, 116, coin, 143, 156, a1])
        xi, yo = c[0] - r * math.cos(math.radians(180 - a1)), c[0] * math.tan(math.radians(180 - a1)) + c[1]
        P.front("listel", [(xi, 0), (0, yo), (0, 0), (xi, 0)], [(2, 0), (1, 0), (1, 1), (2, 1)])
        _cotes(P, droite=False)
        return P
    g = dict(c=(c[0], c[1] + 16.0), r=r)
    a0 = 180 - math.degrees(math.asin((16 - g["c"][1]) / r))
    a1 = 180 + math.degrees(math.asin((g["c"][1] - 8.0) / r))
    coin = 180 - math.degrees(math.atan2(16 - g["c"][1], g["c"][0]))          # rayon qui passe par le coin du bloc : aucun jour en haut
    _arc(P, g, [a0, coin, (a0 + a1) / 2, a1], 8.0)
    x = g["c"][0] + r * math.cos(math.radians(a1))
    P.front("jambe", [(0, 0), (3, 0), (3, 8), (0, 8)])                      # image d'aujourd'hui, à sa place : raccord avec le bloc du bas
    P.quad("dessous", [(3, 8, 16), (3, 0, 16), (3, 0, 0), (3, 8, 0)], [(0, 8), (0, 16), (16, 16), (16, 8)])
    P.quad("dessous", [(x, 8, 0), (x, 8, 16), (3, 8, 16), (3, 8, 0)], [(0, 0), (0, 16), (2, 16), (2, 0)])
    _cotes(P, droite=False, haut=False)
    return P


def ecrire(P, dossier, nom, mtl, mats, credit, garder=None):
    """mats : {matière: (image, (décalage u, décalage v))} sur 16."""
    import json
    vs, vts, L = {}, {}, []
    ind = lambda d, t: d.setdefault(t, len(d) + 1)
    for m in mats:
        if not any(n == m for n, _, _ in P.f):
            continue
        L.append(f"usemtl {m}")
        for n, p, u in P.f:
            if n == m:
                du, dv = mats[m][1]
                L.append("f " + " ".join(f"{ind(vs, tuple(f'{c / 16:.5f}' for c in a))}/{ind(vts, (f'{min(16, max(0, (b[0] + du) % 16.0001)) / 16:.5f}', f'{min(16, max(0, (b[1] + dv) % 16.0001)) / 16:.5f}'))}" for a, b in zip(p, u)))
    t = "\n".join([f"mtllib {mtl}"] + ["v " + " ".join(k) for k in vs] + ["vt " + " ".join(k) for k in vts] + L) + "\n"
    (dossier / f"{nom}.obj").write_text(t, encoding="utf-8", newline="\n")
    (dossier / mtl).write_text("".join(f"newmtl {m}\nmap_Kd {i}\n" for m, (i, _) in mats.items()), encoding="utf-8", newline="\n")
    d = {"credit": credit, "loader": "forge:obj", "model": f"heraliz_decors:models/block/{nom}.obj", "flip_v": False, "automatic_culling": False, "shade_quads": True, "ambientocclusion": True, "render_type": "minecraft:solid",
         "textures": {"particle": mats["mur"][0]}}
    d.update(garder or {})
    (dossier / f"{nom}.json").write_text(json.dumps(d, indent=1, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")
    return len(P.f)
