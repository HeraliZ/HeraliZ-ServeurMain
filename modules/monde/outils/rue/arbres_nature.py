"""Petite nature de l'île, dans le même format que les arbres (un bloc par forme, cases, versions de loin) : rochers à facettes derrière lesquels on se cache, troncs couchés,
roseaux, arbuste pris dans la neige. Unités : pixels de modèle (16 = 1 bloc), pied en (8, 0, 8)."""
import itertools
import math

import numpy as np

from arbres import Morceau
from arbres_bois import branche_libre, decouper, rompu, tube
from sousbois import ecailles

FOND = -17.0                                                           # bas des rochers, un bloc sous la surface : ils sont pris dans le sol, même en pente


# ------------------------------------------------------------------------------------------------ rochers
def _enveloppe(p):
    """Triangles de l'enveloppe convexe de quelques points, tournés vers dehors."""
    c, out = p.mean(0), []
    for i, j, k in itertools.combinations(range(len(p)), 3):
        n = np.cross(p[j] - p[i], p[k] - p[i])
        d = (p - p[i]) @ n
        if (d <= 1e-6).all() or (d >= -1e-6).all():
            out.append((i, j, k) if n @ (p[i] - c) > 0 else (i, k, j))
    return out


def _couper(p, tri, cote, r, relief):
    """Coupe les arêtes des triangles trop grands (les deux triangles voisins ensemble : pas de fente) ; le milieu bouge un peu, ce qui fait de nouvelles facettes."""
    p, tri = [np.array(q) for q in p], list(tri)
    c = np.mean(p, 0)
    while True:
        gros = [t for t in tri if np.ptp([p[i] for i in t], axis=0).max() > cote]
        if not gros:
            return np.array(p), tri
        t = max(gros, key=lambda t: np.ptp([p[i] for i in t], axis=0).max())
        a, b = max(((t[i], t[(i + 1) % 3]) for i in range(3)), key=lambda e: np.linalg.norm(p[e[0]] - p[e[1]]))
        m = (p[a] + p[b]) / 2
        d = m - c
        p.append(m + d / np.linalg.norm(d) * r.uniform(-0.3, 1.0) * relief)
        k, neuf = len(p) - 1, []
        for q in tri:
            if a in q and b in q:
                i = next(i for i in range(3) if {q[i], q[(i + 1) % 3]} == {a, b})
                u, v, w = q[i], q[(i + 1) % 3], q[(i + 2) % 3]
                neuf += [(u, k, w), (k, v, w)]
            else:
                neuf.append(q)
        tri = neuf


def _facettes(p, tri, dessus, cote):
    """Faces à dessiner : deux triangles voisins presque dans le même plan n'en font qu'une (quatre sommets, pliée sur leur arête commune) ; moitié moins de travail."""
    N, vu, aretes = [], [], {}
    for k, t in enumerate(tri):
        q = np.array([p[i] for i in t])
        n = np.cross(q[1] - q[0], q[2] - q[0])
        l = np.linalg.norm(n)
        N.append(n / max(l, 1e-9))
        vu.append(l > 1.0 and N[k][1] >= -0.75 and q[:, 1].max() >= FOND + 2)   # dessous : jamais vu ; la racine, si : le sol peut être un bloc plus bas d'un côté
        for i in range(3):
            aretes.setdefault(frozenset((t[i], t[(i + 1) % 3])), []).append(k)
    paires = []
    for ks in aretes.values():
        if len(ks) == 2 and vu[ks[0]] and vu[ks[1]] and (N[ks[0]][1] > dessus) == (N[ks[1]][1] > dessus):
            s, tous = N[ks[0]] @ N[ks[1]], np.array([p[i] for k in ks for i in tri[k]])
            if s > 0.72 and np.ptp(tous, axis=0).max() <= cote:
                paires.append((s, ks[0], ks[1]))
    out, pris = [], set()
    for s, a, b in sorted(paires, reverse=True):
        if a in pris or b in pris:
            continue
        i = next(i for i in range(3) if tri[a][i] not in tri[b])
        c, x, y = tri[a][i], tri[a][(i + 1) % 3], tri[a][(i + 2) % 3]
        d = next(q for q in tri[b] if q not in tri[a])
        q = [x, d, y, c]
        n = N[a] + N[b]
        bord = [np.cross(p[q[(j + 1) % 4]] - p[q[j]], p[q[(j + 2) % 4]] - p[q[(j + 1) % 4]]) @ n for j in range(4)]
        if min(bord) <= 0:                                              # en flèche : les deux triangles restent séparés
            continue
        pris |= {a, b}
        out.append((q, n / np.linalg.norm(n), N[a][1] > dessus))
    return out + [(list(t), N[k], N[k][1] > dessus) for k, t in enumerate(tri) if vu[k] and k not in pris]


def _points(forme, g):
    """Une quinzaine de points sur un bloc de roche irrégulier : large au pied, pans inégaux, dessus de travers."""
    r = np.random.default_rng(g)
    h, rx, rz = forme["h"] * 16.0, forme["rx"] * 16.0, forme["rz"] * 16.0
    n, dep, out = forme.get("n", 6), r.uniform(0, 6), []
    for y, k, m, jeu in ((FOND, 1.12, n, 0.0), (h * 0.30, 1.02, n, 0.20), (h * 0.68, 0.86, n - 1, 0.13), (h * 0.95, forme.get("haut", 0.62) * 0.86, max(3, n - 3), 0.07)):
        for i in range(m):
            a, q = dep + 2 * math.pi * (i + r.uniform(-0.32, 0.32)) / m, k * r.uniform(0.78, 1.05)
            out.append((8 + math.cos(a) * rx * q, y + r.uniform(-jeu, jeu) * h, 8 + math.sin(a) * rz * q))
        dep += 0.55
    p = np.array(out)
    if forme.get("penche"):                                             # dalle inclinée
        p[:, 1] += np.where(p[:, 1] > 0, (p[:, 0] - 8) / rx * forme["penche"] * 16 * np.clip(p[:, 1] / h, 0, 1), 0)
    return p


def rocher(P, forme, g, niveau=0):
    """h, rx, rz : hauteur et demi-largeurs en blocs ; n : pans ; haut : largeur du dessus ; penche ; matiere : roche, gres, neige."""
    r = np.random.default_rng(g + 1)
    m, p = Morceau(), _points(forme, g)
    h, mat = p[:, 1].max(), forme["matiere"]
    if niveau == 2:                                                     # à l'horizon : un point sur deux, toujours en volume (pas d'image à trous)
        p = p[::2]
    p, tri = _couper(p, _enveloppe(p), (34.0, 100.0, 200.0)[niveau], r, (2.6, 2.0, 0.0)[niveau])            # de loin : mêmes points, sans les petites facettes
    for t, n, dessus in _facettes(p, tri, 0.42 if mat == "neige" else 0.62, (34.0, 100.0, 200.0)[niveau]):
        q = np.array([p[i] for i in t])
        cle = {"roche": ("roche", "roche_mousse"), "gres": ("gres", "gres_dessus"), "neige": ("roche", "roche_neige")}[mat][1 if dessus else 0]
        x, y, L, H = P.lieux[cle]
        Hu, e = P.motif[cle][1], 2.2
        if abs(n[1]) > 0.72:
            uv = np.stack([q[:, 0], q[:, 2]], 1) * e
        else:                                                           # pans : la hauteur suit celle du monde (les strates du grès se suivent d'un pan à l'autre)
            b = np.array([-n[2], 0, n[0]]) / np.hypot(n[0], n[2])
            uv = np.stack([(q - 8) @ b, -q[:, 1]], 1) * e
        uv = uv * min(1.0, (L - 1) / max(np.ptp(uv[:, 0]), 1e-3), (H - 1) / max(np.ptp(uv[:, 1]), 1e-3))
        lo, taille = uv.min(0), np.ptp(uv, axis=0)
        u0 = r.uniform(0, max(0.0, L - taille[0] - 1))
        v0 = lo[1] % Hu if mat == "gres" and not dessus else r.uniform(0, max(0.0, H - taille[1] - 1))
        uv = uv - lo + (x + u0, y + max(0.0, min(v0, H - taille[1] - 0.5)))
        lum = 0.64 + 0.30 * max(n[1], 0) + 0.10 * (n[0] * 0.35 + n[2] * 0.75) - 0.10 * max(-n[1], 0)      # chaque facette a sa clarté
        lum += 0.08 if cle == "roche_neige" else 0.05 if mat == "gres" else 0
        c = [[lum * (0.66 + 0.34 * min(1.0, max(0.0, (v[1] + 3) / (0.45 * h + 6))))] * 3 for v in q]
        m.bois(list(q), uv, np.clip(c, 0, 1))
    m.genre = [2.0] * len(m.f)                                          # lumière déjà faite
    m.tronc, m.dur = _solide(p, tri) if niveau == 0 else ([(0, 0, 0)], {})
    m.rayon, m.pied = max(forme["rx"], forme["rz"]) * 16, None
    return m


def _solide(p, tri):
    """Cases pleines et leur boîte de collision [x0, 0, z0, x1, hauteur, z1] : ce que la roche remplit vraiment de chaque case (au moins un dixième)."""
    n = np.array([np.cross(p[j] - p[i], p[k] - p[i]) for i, j, k in tri])
    o = np.array([p[i] for i, _, _ in tri])
    s = np.arange(8) * 2 + 1.0
    G = np.stack(np.meshgrid(s, s, s, indexing="ij"), -1).reshape(-1, 3)
    lo, hi, dur = np.floor(p.min(0) / 16).astype(int), np.ceil(p.max(0) / 16).astype(int), {}
    for i in range(lo[0], hi[0]):
        for j in range(0, hi[1]):
            for k in range(lo[2], hi[2]):
                q = G + np.array([i, j, k]) * 16
                ok = (((q[:, None] - o[None]) * n[None]).sum(-1) <= 2.0 * np.linalg.norm(n, axis=1)).all(1)
                if ok.mean() > 0.10:
                    a, z = G[ok].min(0) - 1, G[ok].max(0) + 1
                    dur[(i, j, k)] = [round(float(v), 1) for v in (a[0], 0, a[2], z[0], z[1], z[2])]
    dur.setdefault((0, 0, 0), [2, 0, 2, 14, 8, 14])
    return sorted(dur, key=lambda t: (t != (0, 0, 0), t[1], abs(t[0]) + abs(t[2]), t)), dur


# ------------------------------------------------------------------------------------------------ troncs couchés
def tronc_couche(P, forme, g, niveau=0):
    """Tronc tombé depuis longtemps, à moitié enfoncé, couché vers « facing » : L (blocs), r (px), ecorce, coupe, moignons, mousse (plaques), scie (un bout coupé net)."""
    r = np.random.default_rng(g)
    m = Morceau()
    L, R, eco = forme["L"] * 16.0, forme["r"], forme["ecorce"]
    y, cour = R * 0.62, r.uniform(-4, 4)

    def axe(k):
        return np.array([8 + cour * math.sin(math.pi * k), y, 8 + L * (0.5 - k)])

    def gros(k):
        return R * (1.06 - 0.26 * k)
    ks = np.linspace(0, 1, (max(2, int(math.ceil(L / 30))) if niveau == 0 else 1) + 1)                      # niveau 1 : de loin ; 2 : à l'horizon
    pts, ra = [axe(k) for k in ks], [gros(k) for k in ks]
    an = tube(m, P, eco, *(decouper(pts, ra) if niveau == 0 else (pts, ra)), (8, 5, 4)[niveau], tour=1.0, bosses=0.05 if niveau == 0 else 0, alea=np.random.default_rng(g + 5))
    for i, (bout, vers) in enumerate(() if niveau == 2 else ((an[0], pts[0] - pts[1]), (an[-1][::-1], pts[-1] - pts[-2]))):
        rompu(m, P, eco, forme["coupe"], bout, vers, r, haut=1.0 if niveau or (forme.get("scie") and i == 0) else 9.0)
    for i in range(forme.get("moignons", 3) if niveau == 0 else 0):
        k, a = r.uniform(0.15, 0.9), r.uniform(-1.2, 1.2)
        branche_libre(m, P, eco, axe(k), (math.sin(a), max(0.25, math.cos(a)), r.uniform(-0.9, 0.2)), r.uniform(9, 24), gros(k) * r.uniform(0.25, 0.42), r, n=1, cotes=4, tordu=0.2, r1=0.5)
    x, yy, Lo, H = P.lieux["mousse"]
    for i in range((forme.get("mousse", 3), 1, 0)[niveau]):               # plaques de mousse sur le dos
        k = (i + r.uniform(0.2, 0.8)) / max(forme.get("mousse", 3), 1)
        c, q, l = axe(k) + (0, gros(k) * 1.03, 0), gros(k) * 0.72, r.uniform(9, 14)
        m.feuille([c + (-q, -q * 0.30, -l), c + (-q, -q * 0.30, l), c + (q, -q * 0.30, l), c + (q, -q * 0.30, -l)], [(x, yy), (x, yy + H), (x + Lo, yy + H), (x + Lo, yy)], 0.95, opaque=0.5, deux=False)
    for f in m.f:
        f.p[:, 1] = np.maximum(f.p[:, 1], -6.0)
    m.tronc, m.dur = [], {}
    for j in range(int(math.floor((8 - L / 2) / 16)), int(math.ceil((8 + L / 2) / 16))):
        z0, z1 = max(0.0, 8 - L / 2 - 16 * j), min(16.0, 8 + L / 2 - 16 * j)
        if z1 - z0 > 4:
            m.tronc.append((0, 0, j))
            m.dur[(0, 0, j)] = [round(8 - R * 0.9, 1), 0, round(z0, 1), round(8 + R * 0.9, 1), round(min(16.0, y + R * 0.9), 1), round(z1, 1)]
    m.tronc.sort(key=lambda t: (t != (0, 0, 0), abs(t[2]), t[2]))
    m.rayon, m.pied = R, None
    return m


# ------------------------------------------------------------------------------------------------ roseaux, arbuste dans la neige
def roseau(P, forme, g, niveau=0):
    """Touffe de roseaux ou de massettes : cartes dressées en étoile. touffes : [(x, z, demi-largeur, hauteur)] en blocs ; image."""
    r = np.random.default_rng(g)
    m = Morceau()
    x, y, L, H = P.lieux[forme["image"]]
    for cx, cz, l, h in forme["touffes"]:
        dep = r.uniform(0, math.pi)
        for i in range(2 if niveau == 0 else 1):
            a = dep + math.pi / 2 * i
            d, c = np.array([math.cos(a), 0, math.sin(a)]) * l * 16, np.array([8 + 16 * cx, -1.0, 8 + 16 * cz])
            up = np.array([r.uniform(-2, 2), h * 16, r.uniform(-2, 2)])
            u = (x, x + L) if r.random() < 0.5 else (x + L, x)
            m.feuille([c - d + up, c - d, c + d, c + d + up], [(u[0], y), (u[0], y + H), (u[1], y + H), (u[1], y)], np.array([[1.04], [0.62], [0.62], [1.04]]) * np.ones((4, 3)), envers=0.96, opaque=0.35)
    m.tronc, m.dur, m.rayon, m.pied = [(0, 0, 0)], {}, 0.0, None
    return m


def arbuste_neige(P, forme, g, niveau=0):
    """Arbuste nain dont le pied disparaît dans une congère. masses : comme un buisson ; congere : (demi-largeur, hauteur) en blocs."""
    r = np.random.default_rng(g)
    m = Morceau()
    for x, y, z, R, h in forme["masses"]:
        ecailles(m, P, r, 6 if niveau == 0 else 3, "genevrier_b", R * (0.88 if niveau == 0 else 1.10), (x, y, z), (R * 0.72, h * 0.72, R * 0.72), 1.6, r.uniform(0.95, 1.05))
    l, h = forme["congere"][0] * 16, forme["congere"][1] * 16
    x, y, L, H = P.lieux["roche_neige"]
    n = 8 if niveau == 0 else 4
    bord = [np.array([8 + math.cos(2 * math.pi * i / n) * l * r.uniform(0.86, 1.10), -2.0, 8 + math.sin(2 * math.pi * i / n) * l * r.uniform(0.86, 1.10)]) for i in range(n)]
    mil = [np.array([8 + (p[0] - 8) * 0.52 + 1.5, h * r.uniform(0.55, 0.85), 8 + (p[2] - 8) * 0.52 - 1.0]) for p in bord]

    def uv(p):
        return x + L / 2 + (p[0] - 8) / (l * 1.15) * (L / 2 - 1), y + L / 2 + (p[2] - 8) / (l * 1.15) * (L / 2 - 1)

    def pose(q):
        q = q[::-1] if np.cross(q[1] - q[0], q[2] - q[0])[1] < 0 else q
        m.bois(q, [uv(p) for p in q], [[0.84 + 0.14 * min(1.0, max(0.0, p[1] / h))] * 3 for p in q])
    for i in range(n):
        pose([bord[i], bord[(i + 1) % n], mil[(i + 1) % n], mil[i]])
    top = np.array([9.5, h, 7.0])
    for i in range(0, n, 2):
        pose([top, mil[i], mil[(i + 1) % n], mil[(i + 2) % n]])
    m.tronc, m.dur, m.rayon, m.pied = [(0, 0, 0)], {}, 0.0, None
    return m


def _tailles(matiere, a, b, c):
    """Neuf rochers d'une matière : trois d'un bloc de haut (on s'accroupit derrière), trois de deux blocs (on se tient debout), trois de trois à quatre blocs."""
    l = [dict(h=0.95, rx=0.85, rz=0.70, n=5), dict(h=1.15, rx=1.15, rz=0.95, n=5), dict(h=0.80, rx=1.30, rz=1.05, n=6, haut=0.72),
         dict(h=1.95, rx=1.60, rz=1.35, n=6), dict(h=2.20, rx=1.45, rz=1.75, n=6, haut=0.55), dict(h=1.80, rx=2.20, rz=1.50, n=7, haut=0.70, penche=0.35),
         dict(h=3.20, rx=2.60, rz=2.10, n=7), dict(h=3.90, rx=2.30, rz=2.55, n=7, haut=0.52), dict(h=2.90, rx=3.20, rz=2.40, n=8, haut=0.68, penche=0.5)]
    return [dict(f, matiere=matiere, volume=True, graine=(a, b, c)[i // 3] + i) for i, f in enumerate(l)]


ROCHERS = {"rocher": _tailles("roche", 11, 21, 31), "rocher_sable": _tailles("gres", 41, 51, 61), "rocher_neige": _tailles("neige", 71, 81, 91)}
TRONCS = [dict(q, volume=True) for q in (dict(L=5.6, r=8.0, ecorce="ecorce_chene", coupe="coupe1", moignons=4, mousse=4), dict(L=4.2, r=6.6, ecorce="ecorce_hetre", coupe="coupe2", moignons=2, mousse=3, scie=True),
          dict(L=6.8, r=6.0, ecorce="ecorce_epicea", coupe="coupe0", moignons=6, mousse=3))]
ROSEAUX = [dict(touffes=[(0, 0, 0.62, 2.1), (0.45, 0.30, 0.50, 1.7), (-0.40, 0.25, 0.50, 1.8)], image="massette"), dict(touffes=[(0, 0, 0.62, 2.3), (-0.35, -0.40, 0.55, 1.9)], image="roseau"),
           dict(touffes=[(0, 0, 0.55, 1.5), (0.40, -0.25, 0.45, 1.2)], image="roseau"),
           # le pied sur le fond, dans un bloc d'eau : un bloc sous la surface, deux dehors
           dict(touffes=[(0, 0, 0.72, 2.85), (0.40, 0.35, 0.55, 2.4)], image="massette", eau=True), dict(touffes=[(0, 0, 0.72, 2.9), (-0.40, 0.30, 0.60, 2.5)], image="roseau", eau=True)]
NEIGE = [dict(masses=[(0, 0.55, 0, 0.80, 0.60)], congere=(0.75, 0.34), images=("neige_buisson",)), dict(masses=[(0.1, 0.60, 0, 0.75, 0.60), (-0.5, 0.42, 0.3, 0.60, 0.45)], congere=(0.95, 0.30), images=("neige_buisson",))]
