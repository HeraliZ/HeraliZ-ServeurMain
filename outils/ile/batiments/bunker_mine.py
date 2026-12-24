"""Mine de la Combe : carreau de mine abandonné et ses deux étages de galeries.

Dehors (portail au sud, z grand) : chevalement rouge au-dessus du puits, recette, salle de la machine d'extraction, bains-douches et salle des pendus, triage sur pilotis, atelier, terril, puits d'aérage.
Dessous : niveau -11 (recette, boucle ouest et boucle est, salle de pause, atelier, dépôt d'explosifs, éboulement) et niveau -22 (chambres et piliers, pompes, grotte aux cristaux et son lac).
Quatre accès, tous à pied : la descenderie (rampe sous le terril), l'escalier du puits, le fontis (galerie effondrée ouverte sur le ciel), l'échelle du puits d'aérage.
L'histoire : un coup de toit a ouvert la galerie nord-est ; la mine a fermé, les dossiers sont restés ; des survivants campent près du lac."""
import math
import sys
from pathlib import Path

import numpy as np
from scipy import ndimage as nd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import blocs as B  # noqa: E402
from registre import batiment  # noqa: E402
from volume import VEC, OPP, DROITE, GAUCHE  # noqa: E402,F401
from _bunker import (Salle, passage, porte, garde, objet, bruit, bruit3, roche, grotte, butte_fine, planter, etancher, oublier, combler, cellules)  # noqa: E402,F401
import _industrie as I  # noqa: E402

N1, N2 = -11, -22                                                               # planchers des deux étages
BOIS, PLANCHE = "spruce_log", "spruce_planks"
RAIL, VIRAGE = "d:rail_mine", "d:rail_mine_virage"
LARME, MARCHE, ROUGE, ACIER = "d:tole_larmee", "d:tole_larmee_escalier", "d:treillis_rouge", "d:treillis_acier"
BRIQUE, BRIQUE2, BETON = "gray_terracotta", "light_blue_terracotta", "d:beton_banche"
SOL = "d:beton_piste"
RAYURES = "magenta_concrete"
HEURE = {"south": "west", "west": "north", "north": "east", "east": "south"}      # un virage « facing » relie facing et le côté suivant


@batiment("mine_combe", "industrie", (104, 38, 100), niveau=3, zones=("mine",), cave=28, unique=True, variantes=1,
          note="carreau de mine et deux étages de galeries ; portail au sud ; quatre accès au fond")
def mine_combe(v, al, o):
    fond = Fond(v, al)
    creuser(v, al, fond)
    fond.habiller()
    if not o.get("vide"):
        fond.voies_et_cadres()
        for m in FOND:
            m(v, al, fond)
    if not o.get("fond"):
        for m in SURFACE:
            m(v, al, o)
    combler(v, 3, 40)


# ================================================================================================ le fond : outils
def dirs(a, b):
    return "east" if b[0] > a[0] else "west" if b[0] < a[0] else "south" if b[1] > a[1] else "north"


class Fond:
    """Galeries : on creuse, on habille la roche, puis on pose voies, cadres de bois et lampes."""

    def __init__(s, v, al):
        s.v, s.al = v, al
        H = v.cave
        s.n = bruit3(al, (H, v.p, v.l), (2.5, 3.5, 3.5))
        s.m = bruit3(al, (H, v.p, v.l), (3, 6, 6))
        s.gal, s.carr = [], []

    def b(s, x, y, z):
        return float(s.n[y + s.v.cave, z, x])

    def galerie(s, pts, f, h=4, voie=True, cad=5, lampe=2, large=0.25, planches=0.0):
        """Galerie de 3 de large (parois irrégulières) le long de points (x, z) alignés deux à deux. cad : pas des cadres ; lampe : une lampe tous les n cadres."""
        v = s.v
        for a, b in zip(pts, pts[1:]):
            d = VEC[dirs(a, b)]
            n = max(abs(b[0] - a[0]), abs(b[1] - a[1]))
            rx, rz = -d[1], d[0]
            for t in range(-1, n + 2):
                cx, cz = a[0] + d[0] * t, a[1] + d[1] * t
                for w in range(-2, 3):
                    x, z = cx + rx * w, cz + rz * w
                    if not v.dedans(x, f, z):
                        continue
                    if abs(w) == 2 and not 0 <= t <= n:
                        continue
                    for k in range(1, h + 1):
                        q = s.b(x, f + k, z)
                        if abs(w) <= 1 and (k < h or w == 0 or q > -0.35) or abs(w) == 2 and k < h and q > large + 0.12 * k:
                            v.pose(x, f + k, z, "air")
                            if k == 1:
                                s.sol(x, f, z)
        s.gal.append(dict(p=pts, f=f, h=h, voie=voie, cad=cad, lampe=lampe, planches=planches))
        s.carr += [(p[0], f, p[1]) for p in pts]

    def sol(s, x, y, z):
        if s.v.lire(x, y, z) in (0, 1):
            q = float(s.m[y + s.v.cave, z, x])
            s.v.pose(x, y, z, "gravel" if q > 0.45 else "coarse_dirt" if q > -0.25 else "tuff")

    def habiller(s):
        """Deux blocs de roche autour de tout ce qui est creusé : pierre, andésite, tuf, et des veines de charbon (étage du haut) ou de fer (étage du bas)."""
        v = s.v
        haut = v.cave - 3
        a = v.a[:haut]
        pres = nd.binary_dilation(a == 1, iterations=2) & (a == 0)
        r = roche(s.al, a.shape)
        sombre = bruit3(s.al, a.shape, (4, 8, 8))
        r[(sombre > 0.55)] = B.ID("deepslate[axis=y]")
        w = np.abs(bruit3(s.al, a.shape, (3.2, 9, 9)) - 0.55)
        y = np.arange(-v.cave, haut - v.cave)[:, None, None]
        r = np.where((w < 0.075) & (y > N1 - 4), B.ID("d:filon_charbon"), r)
        w = np.abs(bruit3(s.al, a.shape, (3.2, 8, 8)) - 0.5)
        r = np.where((w < 0.085) & (y <= N1 - 4), B.ID("d:filon_fer"), r)
        a[pres] = r[pres]

    def loin(s, x, z, f, d=3):
        return all(max(abs(x - a), abs(z - c)) >= d for a, g, c in s.carr if g == f)

    def voies_et_cadres(s):
        v, al = s.v, s.al
        for g in s.gal:
            P, f, h = g["p"], g["f"], g["h"]
            if g["voie"]:
                s.voie(P, f + 1)
            c = 0
            for a, b in zip(P, P[1:]):
                d = VEC[dirs(a, b)]
                n = max(abs(b[0] - a[0]), abs(b[1] - a[1]))
                rx, rz = -d[1], d[0]
                axe = "z" if d[0] else "x"
                for t in range(3, n - 1, g["cad"]):
                    x, z = a[0] + d[0] * t, a[1] + d[1] * t
                    if not s.loin(x, z, f) or any(v.lire(x + rx * w, f + k, z + rz * w) != 1 for w in (-1, 1) for k in (1, 2)):
                        continue
                    if any(v.lire(x + rx * w, f + 1, z + rz * w) == 1 and v.lire(x + rx * (w + (1 if w > 0 else -1)), f + 1, z + rz * (w + (1 if w > 0 else -1))) == 1 for w in (-2, 2)):
                        continue                                                # une salle s'ouvre ici : pas de poteau au milieu
                    casse = al.random() < 0.12
                    for w in (-2, 2):
                        if casse and w == 2:
                            continue
                        for k in range(1, h):
                            v.pose(x + rx * w, f + k, z + rz * w, BOIS + "[axis=y]")
                    for w in range(-2, 3):
                        if casse and w > 0:
                            continue
                        v.pose(x + rx * w, f + h, z + rz * w, BOIS + "[axis=%s]" % axe)
                    if casse:
                        objet(v, x + rx, f + 1, z + rz, "d:gravats[taille=petit]") if v.libre(x + rx, f + 1, z + rz) else None
                    c += 1
                    if g["lampe"] and c % g["lampe"] == 0 and not casse:
                        q = (x + rx, f + h - 1, z + rz)
                        if v.libre(*q):
                            v.pose(*q, "d:lampe_mineur[pose=plafond,facing=%s]" % dirs(a, b))
                if g["planches"]:
                    for t in range(1, n):
                        x, z = a[0] + d[0] * t, a[1] + d[1] * t
                        for w in (-1, 0, 1):
                            q = (x + rx * w, f + h + 1, z + rz * w)
                            if v.lire(q[0], f + h, q[2]) == 1 and al.random() < g["planches"]:
                                v.pose(*q, PLANCHE)

    def voie(s, P, y, bouts=()):
        """Rails le long de points alignés, virages dans les angles ; les cases déjà prises sont sautées."""
        v = s.v
        for i, (a, b) in enumerate(zip(P, P[1:])):
            d = VEC[dirs(a, b)]
            n = max(abs(b[0] - a[0]), abs(b[1] - a[1]))
            for t in range(0 if i == 0 else 1, n + 1):
                x, z = a[0] + d[0] * t, a[1] + d[1] * t
                e = "%s[facing=%s]" % (RAIL, dirs(a, b))
                if t == n and i + 2 < len(P):
                    u, w = OPP[dirs(a, b)], dirs(b, P[i + 2])
                    if u != w and OPP[u] != w:
                        e = "%s[facing=%s]" % (VIRAGE, u if HEURE[u] == w else w)
                if v.dedans(x, y, z) and v.lire(x, y, z) == 1 and v.lire(x, y - 1, z) > 1:
                    v.pose(x, y, z, e)

    def sur_rail(s, x, y, z, nom, face):
        """Berline sur la voie (remplace le rail)."""
        v = s.v
        if v.dedans(x, y, z) and ("rail_mine" in v.nom_de(x, y, z) or v.libre(x, y, z)):
            v.pose(x, y, z, "d:%s[facing=%s]" % (nom, face))


def rampe(v, x0, x1, z, f, n, vers, rail=True, h=4, sol="gravel"):
    """Descenderie : n marches de large x0..x1 ; (z, f + 1) = marche du bas ; `vers` (north ou south) = sens où l'on MONTE. Rail en pente au milieu."""
    dz = VEC[vers][1]
    m = (x0 + x1) // 2
    for k in range(n):
        q, y = z + dz * k, f + 1 + k
        v.vide(x0, y + 1, q, x1, y + h, q)
        for x in range(x0, x1 + 1):
            v.pose(x, y - 1, q, "stone")
            v.pose(x, y, q, "d:rail_mine_pente[facing=%s]" % vers if rail and x == m else "%s[facing=%s,half=bottom]" % ("cobblestone_stairs", vers))


# ================================================================================================ le fond : on creuse
def creuser(v, al, g):
    S = {}
    v.notes["salles_fond"] = S
    # ---- étage -11
    S["recette"] = grotte(v, al, 46, 26, 66, 42, N1, 6, 1.8, 1.6, SOL, "gravel", nom="Recette du fond")
    g.galerie([(45, 34), (34, 34), (34, 18), (16, 18), (16, 40), (24, 40)], N1)
    g.galerie([(24, 40), (38, 40), (38, 50), (56, 50), (56, 43)], N1)
    g.galerie([(67, 34), (80, 34), (80, 18), (96, 18), (96, 50), (70, 50), (56, 50)], N1)
    g.galerie([(56, 25), (56, 13), (60, 13)], N1)
    g.galerie([(76, 13), (80, 13), (80, 18)], N1, cad=4)
    g.galerie([(40, 9), (40, 18), (34, 18)], N1, voie=False)
    S["atelier"] = grotte(v, al, 60, 8, 75, 18, N1, 5, 1.4, 1.2, SOL, "gravel", nom="Atelier du fond")
    S["pause"] = grotte(v, al, 4, 23, 12, 34, N1, 4, 1.0, 0.8, PLANCHE, "gravel", nom="Salle de pause")
    passage(v, 13, 27, 15, 29, N1, 3, sol="gravel")
    S["explosifs"] = Salle(v, 84, 24, 91, 32, N1, 3, mur="c:briques_sales", bas=BETON, sol=SOL, plafond=BETON, nom="Dépôt d'explosifs")
    passage(v, 92, 27, 94, 28, N1, 3, sol=SOL)
    # la descenderie : portail en (24, 56), on descend vers le nord
    v.vide(22, N1 + 1, 41, 26, N1 + 4, 44)
    v.boite(22, N1, 41, 26, N1, 44, "gravel")
    # ---- étage -22
    S["recette2"] = grotte(v, al, 48, 28, 64, 40, N2, 5, 1.6, 1.2, SOL, "gravel", nom="Recette du bas")
    g.galerie([(47, 34), (38, 34), (38, 47), (31, 47)], N2)
    g.galerie([(65, 34), (71, 34)], N2, cad=4)
    g.galerie([(56, 41), (56, 55)], N2)
    g.galerie([(78, 43), (78, 55)], N2)
    S["pompes"] = grotte(v, al, 71, 28, 84, 42, N2, 5, 1.6, 1.2, SOL, "gravel", nom="Salle des pompes")
    piliers(v, al, S)
    lac(v, al, S)
    g.galerie([(20, 79), (20, 89), (47, 89), (47, 78), (50, 78)], N2, voie=False, cad=6)
    # descentes intérieures d'un étage à l'autre
    rampe(v, 14, 18, 52, N2, 11, "north", h=4)                                  # vers la grotte
    v.vide(14, N1 + 1, 40, 18, N1 + 4, 41)
    v.boite(14, N1, 40, 18, N1, 41, "gravel")
    v.vide(14, N2 + 1, 53, 18, N2 + 4, 54)
    v.boite(14, N2, 53, 18, N2, 54, "gravel")
    rampe(v, 94, 98, 63, N2, 11, "north", h=4)                                  # vers les piliers
    v.vide(94, N1 + 1, 50, 98, N1 + 4, 52)
    v.boite(94, N1, 50, 98, N1, 52, "gravel")
    v.vide(94, N2 + 1, 64, 98, N2 + 4, 68)
    v.boite(94, N2, 64, 98, N2, 68, "gravel")
    rampe(v, 22, 26, 45, N1, 11, "south", h=5)                                  # la descenderie
    fontis(v, al)
    puits(v)
    v.vide(39, N1 + 1, 8, 41, -1, 10)                                           # puits d'aérage


def piliers(v, al, S):
    """Exploitation par chambres et piliers : une grande salle basse portée par des piliers de roche laissés en place."""
    x0, z0, x1, z1 = 50, 56, 93, 84
    n = bruit3(al, (6, z1 - z0 + 7, x1 - x0 + 7), (3, 4, 4))
    for z in range(z0 - 3, z1 + 4):
        for x in range(x0 - 3, x1 + 4):
            d = max(x0 - x, x - x1, z0 - z, z - z1, 0)
            px, pz = (x - x0 - 5) % 11, (z - z0 - 5) % 9                         # piliers de 4 x 4 environ
            pil = min(px, 11 - px) if True else 0
            piz = min(pz, 9 - pz)
            for k in range(1, 6):
                q = n[k, z - z0 + 3, x - x0 + 3]
                if d > 1.6 + 1.6 * q - 0.25 * k:
                    continue
                if pil <= 2 + 0.5 * q + (0.6 if k == 5 else 0) and piz <= 1.6 + 0.5 * q + (0.6 if k == 5 else 0):
                    continue
                if k == 5 and q < -0.25:
                    continue
                v.pose(x, N2 + k, z, "air")
    S["piliers"] = S_(v, x0, z0, x1, z1, N2, 5, "Chambres et piliers")
    m = bruit(al, (z1 - z0 + 7, x1 - x0 + 7), 6)
    for z in range(z0 - 3, z1 + 4):
        for x in range(x0 - 3, x1 + 4):
            if v.lire(x, N2 + 1, z) == 1 and v.lire(x, N2, z) < 2:
                v.pose(x, N2, z, "gravel" if m[z - z0 + 3, x - x0 + 3] > 0.3 else "coarse_dirt" if m[z - z0 + 3, x - x0 + 3] > -0.4 else "tuff")


def S_(v, x0, z0, x1, z1, f, h, nom):
    g = Salle.__new__(Salle)
    g.v, g.x0, g.z0, g.x1, g.z1, g.f, g.h, g.nom, g.murs, g.bas, g.dalle = v, x0, z0, x1, z1, f, h, nom, "stone", None, None
    v.notes.setdefault("pieces", []).append({"p": [x0, f + 1, z0], "q": [x1, f + h, z1], "nom": nom})
    return g


def lac(v, al, S):
    """Grotte naturelle : voûte haute, lac au milieu, rive au nord et à l'est, passerelle de planches."""
    cx, cz = 19, 65
    z, x = np.mgrid[48:84, 2:38].astype(float)
    n = bruit3(al, (18, 36, 36), (3, 5, 5))
    for k in range(1, 15):
        r = np.sqrt(((x - cx) / 15.5) ** 2 + ((z - cz) / 14.0) ** 2) + 0.16 * n[k]
        lim = math.sqrt(max(0.0, 1 - (max(0, k - 3) / 11.5) ** 2))
        w = r < lim
        s = v.a[N2 + k + v.cave, 48:84, 2:38]
        s[w] = 1
    bas = v.a[N2 + 1 + v.cave, 48:84, 2:38] == 1
    m = bruit(al, bas.shape, 7)
    eau = (np.sqrt(((x - 16.5) / 10.5) ** 2 + ((z - 68) / 8.5) ** 2) + 0.12 * m < 1) & bas
    eau = nd.binary_opening(eau, iterations=1)
    sol = v.a[N2 + v.cave, 48:84, 2:38]
    libre = bas & (sol < 2)
    sol[libre] = np.where(m > 0.35, B.ID("gravel"), np.where(m > -0.5, B.ID("tuff"), B.ID("coarse_dirt")))[libre]
    prof = nd.distance_transform_edt(eau)
    for j, i in np.argwhere(eau):
        X, Z = int(i) + 2, int(j) + 48
        d = 3 if prof[j, i] > 4 else 2 if prof[j, i] > 2 else 1
        for q in range(d):
            v.pose(X, N2 - q, Z, "water")
        v.pose(X, N2 - d, Z, "gravel")
    S["lac"] = S_(v, 5, 52, 32, 79, N2, 14, "Grotte aux cristaux")
    S["eau"] = eau


def fontis(v, al):
    """La galerie nord-est s'est effondrée jusqu'au jour : un talus d'éboulis monte du fond au bord du cratère, à 14 blocs de là."""
    n = bruit(al, (22, 24), 3)
    n2 = bruit(al, (22, 24), 6)
    for z in range(1, 22):
        for x in range(77, 100):
            t = (17.5 - z) / 13.0                                                # 0 au pied (galerie), 1 au bord nord
            dx = abs(x - 88 - 1.2 * math.sin(z * 0.5)) - 0.8 * n2[z, x - 77]
            haut = N1 + max(0.0, min(1.0, t)) * 11 + 0.35 * n[z, x - 77]
            large = 3.1 + 2.2 * max(0, t)
            if z > 19 or dx > large + 3 or z < 3:
                continue
            fond = haut + max(0, dx - large + 1.4) * 2.6
            for y in range(N1 + 1, 4):
                if y > fond:
                    # au-dessus du talus : ouvert sur le ciel, sauf sous la galerie (z > 15) où le toit tient encore
                    if z <= 15 or y <= N1 + 5:
                        v.pose(x, y, z, "air")
            y = int(math.floor(fond))
            if y < 4:
                e = "gravel" if n[z, x - 77] > 0.3 else "cobblestone" if n[z, x - 77] > -0.4 else "coarse_dirt"
                for q in range(max(-v.cave, y - 2), min(y, 0) + 1):
                    v.pose(x, q, z, e)
                r = fond - y
                if y < 0 and v.lire(x, y + 1, z) == 1 and r > 0.12:
                    v.pose(x, y + 1, z, "d:couche_roche[niveau=%d]" % max(1, min(7, int(round(r * 8)))))
    v.notes["fontis"] = [88, 0, 4]


# ---- le puits : sept de côté, escalier de 2 de large autour de la cage grillagée
def puits(v):
    v.vide(53, N2 + 1, 31, 59, 3, 37)
    for y in range(N2 + 7, 0):                                                    # cuvelage de brique entre les étages
        if N1 <= y <= N1 + 6:
            continue
        for x in range(52, 61):
            for z in range(30, 39):
                if x in (52, 60) or z in (30, 38):
                    v.pose(x, y, z, "c:briques_sales" if (y % 6) else BETON)
    for base in (0, N1):
        for x0, z0, y in ((53, 36, base), (53, 31, base - 3), (58, 31, base - 6), (58, 36, base - 9)):
            v.boite(x0, y, z0, x0 + 1, y, z0 + 1, LARME)
        v.volee(54, base - 2, 33, "south", 3, MARCHE, 2)
        v.volee(57, base - 5, 32, "west", 3, MARCHE, 2)
        v.volee(58, base - 8, 35, "north", 3, MARCHE, 2)
        v.boite(55, base - 11, 36, 55, base - 11, 37, LARME)
        v.volee(56, base - 10, 36, "east", 2, MARCHE, 2)
    v.boite(53, N2, 31, 59, N2, 37, LARME)
    for y in range(N2 + 1, 4):                                                   # la cage : grillage, guides d'acier, câble
        for x in range(55, 58):
            for z in range(33, 36):
                v.pose(x, y, z, "chain[axis=y]" if (x, z) == (56, 34) else ACIER if (x + z) % 2 == 1 and x != 56 and z != 34 else "d:grillage")
    for y in range(N2 + 1, 4):
        for x in (55, 57):
            for z in (33, 35):
                v.pose(x, y, z, ACIER)
    for y0 in (N1 + 1,):                                                         # la cabine, arrêtée à la recette
        v.boite(55, y0 - 1, 33, 57, y0 - 1, 35, LARME)
        v.boite(55, y0 + 3, 33, 57, y0 + 3, 35, LARME)
    # plancher de la recette -11 autour de la trémie, garde-corps
    for x in range(53, 60):
        for z in range(31, 38):
            if v.lire(x, N1, z) == 1:
                pass
    for x, z, c in [(x, 30, "s") for x in range(53, 60)] + [(60, z, "o") for z in range(31, 38)] + [(x, 38, "n") for x in range(56, 60)] + [(52, z, "e") for z in range(31, 35)]:
        if v.lire(x, N1 + 1, z) == 1:
            garde(v, x, N1 + 1, z, c)


# ================================================================================================ le fond : ce qu'il y a dedans
def f_recette(v, al, g):
    s = v.notes["salles_fond"]["recette"]                                        # 21 x 17 ; puits x 7..13, z 5..11
    for z in (2, 14):                                                            # deux voies, au nord et au sud du puits
        g.voie([(s.x0, s.z0 + z), (s.x1, s.z0 + z)], N1 + 1)
    for x, z, n, f in ((2, 2, "berline_charbon", "east"), (3, 2, "berline_charbon", "east"), (4, 2, "berline_vide", "east"), (16, 14, "berline_fer", "east"), (17, 14, "berline_charbon", "east"),
                       (5, 14, "berline_vide", "west")):
        g.sur_rail(s.x0 + x, N1 + 1, s.z0 + z, n, f)
    s.a(18, 5, "t2_wagonnet_renverse", "south")
    s.a(1, 5, "bureau_metal", "east")
    s.a(2, 5, "d:chaise_metal", "west")
    s.a(1, 8, "t3_etagere_mine", "east")
    s.a(1, 11, "etagere_mine", "east")
    s.adosse("e", 7, "armoire_electrique")
    s.adosse("e", 8, "armoire_electrique_ouverte")
    s.adosse("n", 14, "d:siege_gare")
    s.adosse("n", 15, "d:siege_gare")
    s.adosse("n", 17, "casier_militaire") if False else None
    s.a(15, 11, "d:tas_charbon[taille=grand]")
    s.a(16, 12, "d:tas_charbon[taille=petit]")
    s.a(4, 11, "touret_cable", "south")
    s.a(16, 6, "papiers_au_sol", "south")
    s.a(3, 9, "papiers_au_sol", "east")
    lampes(v, [(48, 29), (56, 28), (64, 29), (48, 39), (57, 40), (64, 39)], N1 + 6)


def lampes(v, pts, y, bloc="d:lampe_mineur[pose=plafond,facing=south]"):
    """Lampes pendues à la roche (elles montent jusqu'à toucher la voûte)."""
    for x, z in pts:
        k = y
        while k < y + 6 and v.dedans(x, k + 1, z) and v.lire(x, k + 1, z) == 1:
            k += 1
        while k > y - 6 and v.lire(x, k, z) != 1:
            k -= 1
        if v.lire(x, k, z) == 1 and v.lire(x, k + 1, z) > 1:
            v.pose(x, k, z, bloc)


def f_pause(v, al, g):
    s = v.notes["salles_fond"]["pause"]                                          # 9 x 12 ; entrée à l'est z 4..6
    for z in (2, 8):
        s.a(3, z, "d:table_pliante", "south") if "heraliz_decors:table_pliante" in B.DEFS else s.a(3, z, "table_cuisine", "south")
        for x in (3, 4):
            s.a(x, z - 1, "d:chaise_metal", "south")
            s.a(x, z + 1, "d:chaise_metal", "north")
    s.a(5, 5, "chaise_bois_renversee", "south")
    s.adosse("n", 1, "etagere_conserves")
    s.adosse("n", 5, "nourriture2_etagere_conserves_penchee")
    s.adosse("o", 1, "t2_casiers_ecole_ouverts")
    s.adosse("o", 2, "casiers_ecole")
    s.adosse("o", 3, "casiers_ecole")
    s.adosse("o", 5, "fontaine_eau")
    s.adosse("o", 7, "refrigerateur_ouvert")
    s.adosse("s", 2, "soins2_armoire_pharmacie")
    s.adosse("s", 4, "tableau_liege", haut=2)
    s.adosse("s", 6, "poubelle_bureau")
    s.a(6, 9, "papiers_au_sol", "south")
    lampes(v, [(6, 26), (9, 31), (10, 25)], N1 + 4)


def f_atelier(v, al, g):
    s = v.notes["salles_fond"]["atelier"]                                        # 16 x 11 ; ouest z 4..6, est z 4..6
    g.voie([(s.x0, s.z0 + 5), (s.x1, s.z0 + 5)], N1 + 1)
    g.sur_rail(s.x0 + 7, N1 + 1, s.z0 + 5, "berline_vide", "east")
    s.a(9, 2, "berline_renversee", "south") if False else v.pose(s.x0 + 9, N1 + 1, s.z0 + 2, "d:berline_renversee[facing=south]")
    s.adosse("n", 1, "etabli_outils")
    s.adosse("n", 3, "t3_etagere_mine")
    s.adosse("n", 6, "etagere_atelier")
    s.adosse("n", 11, "t4_etagere_atelier_penchee")
    s.adosse("n", 13, "etagere_atelier")
    s.adosse("s", 1, "t2_etagere_mine")
    s.adosse("s", 4, "etagere_garage")
    s.a(7, 8, "etagere_atelier_tombee", "south")
    s.adosse("s", 10, "moteur_diesel")
    s.adosse("s", 13, "pompe_industrielle")
    s.adosse("s", 14, "touret_cable")
    s.a(5, 7, "d:treuil_cable", "south")
    s.a(12, 7, "cables_au_sol", "south")
    s.a(4, 3, "papiers_au_sol", "south")
    lampes(v, [(62, 11), (68, 12), (73, 11), (65, 16), (72, 16)], N1 + 5)


def f_explosifs(v, al, g):
    s = v.notes["salles_fond"]["explosifs"]                                      # 8 x 9 ; porte à l'est z 3..4
    porte(v, 92, 27, N1, "o", "d:porte_grille", ouverte=True, prof=1, cote=0)
    v.boite(92, N1 + 1, 28, 92, N1 + 3, 28, "c:briques_sales")
    v.pose(92, N1 + 3, 27, "c:briques_sales")
    objet(v, 93, N1 + 2, 26, "d:panneau_danger", "east") if v.libre(93, N1 + 2, 26) and v.lire(92, N1 + 2, 26) > 1 else None
    s.adosse("o", 0, "t4_etagere_mine")
    s.adosse("o", 3, "etagere_mine")
    s.adosse("o", 6, "t5_caisse_mines")
    s.adosse("n", 3, "munitions4_caisses_militaires_renversees")
    s.adosse("n", 5, "etagere_atelier")
    s.adosse("s", 2, "etagere_mine")
    s.adosse("s", 5, "t5_caisse_pieces_blinde") if False else None
    s.a(4, 5, "cartons_eventres", "south")
    s.plafond(3, 4, "c:lampe_grillagee[facing=south,lit=true]") if False else None
    s.tubes([(3, 4)], "A")


def f_galeries(v, al, g):
    """Berlines, éboulis, outils et butin le long des galeries."""
    for x, z, f, n, face in ((34, 27, N1, "berline_charbon", "north"), (34, 26, N1, "berline_vide", "north"), (22, 18, N1, "berline_fer", "west"), (16, 30, N1, "berline_charbon", "north"), (80, 27, N1, "berline_vide", "north"),
                             (96, 36, N1, "berline_charbon", "north"), (96, 37, N1, "berline_charbon", "north"), (72, 50, N1, "berline_charbon", "east"), (48, 50, N1, "berline_vide", "east"), (38, 41, N2, "berline_fer", "north"),
                             (56, 47, N2, "berline_fer", "north"), (56, 48, N2, "berline_fer", "north"), (78, 48, N2, "berline_vide", "north")):
        g.sur_rail(x, f + 1, z, n, face)
    for x, z, f, n, face in ((27, 17, N1, "t1_wagonnet_renverse", "south"), (17, 23, N1, "t2_casiers_ecole_ouverts", "west"), (33, 23, N1, "t2_caisse_outils", "east"), (95, 43, N1, "t3_wagonnet_renverse", "west"), (81, 22, N1, "d:tas_charbon[taille=moyen]", "south"),
                             (61, 51, N1, "t2_etagere_mine", "north"), (39, 45, N1, "touret_cable", "west"), (29, 39, N1, "d:tas_charbon[taille=grand]", "south"), (47, 49, N1, "papiers_au_sol", "south"), (39, 38, N2, "t3_wagonnet_renverse", "west"),
                             (55, 52, N2, "d:tas_charbon[taille=petit]", "south"), (21, 86, N2, "touret_cable", "west"), (30, 88, N2, "t3_motopompe", "south"), (46, 83, N2, "d:gravats[taille=grand]", "south")):
        if v.libre(x, f + 1, z) and (n in ("papiers_au_sol",) or True):
            place(v, x, f + 1, z, n, face)


def place(v, x, y, z, nom, face):
    """Objet posé seulement si toutes ses cases sont libres et tiennent sur du dur ; sinon rien (les parois sont irrégulières)."""
    n = nom.split("[")[0].replace("d:", "")
    c = cellules(nom if ":" not in nom else nom, face) if "[" not in nom else [(0, 0, 0)]
    del n
    if all(v.dedans(x + a, y + b, z + d) and v.libre(x + a, y + b, z + d) and (b > 0 or v.lire(x + a, y - 1, z + d) > 1) for a, b, d in c):
        objet(v, x, y, z, nom, face)
        return True
    return False


def f_eboulement(v, al, g):
    """Au pied du fontis : cadres brisés, berline écrasée, sac d'un mineur."""
    for x, z, a in ((84, 17, "x"), (85, 19, "x"), (91, 17, "z"), (92, 19, "x")):
        if v.lire(x, N1 + 1, z) == 1:
            v.pose(x, N1 + 1, z, "%s[axis=%s]" % (BOIS, a))
    for x, z, t in ((83, 18, "grand"), (86, 18, "moyen"), (92, 18, "moyen"), (89, 16, "grand"), (93, 17, "petit")):
        if v.lire(x, N1 + 1, z) == 1 and v.lire(x, N1, z) > 1:
            v.pose(x, N1 + 1, z, "d:gravats[taille=%s]" % t)
    place(v, 82, N1 + 1, 17, "t3_sac_chasse", "south") or place(v, 82, N1 + 1, 19, "t3_sac_chasse", "north")


def f_piliers(v, al, g):
    s = v.notes["salles_fond"]["piliers"]
    # voies entre les piliers
    g.voie([(56, 55), (56, 61), (68, 61), (68, 70), (91, 70), (94, 70)], N2 + 1)
    g.voie([(78, 55), (78, 61), (68, 61)], N2 + 1)
    for x, z, n, f in ((62, 61, "berline_fer", "east"), (63, 61, "berline_fer", "east"), (68, 66, "berline_vide", "north"), (82, 70, "berline_fer", "east"), (83, 70, "berline_fer", "east"), (84, 70, "berline_vide", "east")):
        g.sur_rail(x, N2 + 1, z, n, f)
    for x, z, n, f in ((52, 57, "t3_etagere_mine", "south"), (60, 58, "d:tas_charbon[taille=moyen]", "south"), (72, 58, "t2_wagonnet_renverse", "south"), (90, 58, "t4_etagere_mine", "south"), (52, 70, "etabli_outils", "east"),
                       (58, 70, "t4_bobine_cable", "south"), (74, 72, "etagere_atelier_penchee", "south"), (64, 79, "t3_etagere_mine", "north"), (78, 80, "t4_wagonnet_renverse", "south"), (90, 80, "touret_cable", "south"),
                       (86, 66, "moteur_diesel", "south"), (70, 82, "t3_jerricans_essence", "south"), (53, 82, "d:tas_charbon[taille=grand]", "south"), (88, 75, "d:tas_charbon[taille=petit]", "south"), (81, 60, "papiers_au_sol", "south")):
        place(v, x, N2 + 1, z, n, f)
    # étais de bois : un poteau et son chapeau, entre les piliers
    for x in range(s.x0 + 1, s.x1, 5):
        for z in range(s.z0 + 1, s.z1, 4):
            if al.random() < 0.6 and all(v.lire(x + a, N2 + 1, z + b) == 1 for a in (-1, 0, 1) for b in (-1, 0, 1)):
                k = 5
                while k > 3 and v.lire(x, N2 + k, z) != 1:
                    k -= 1
                if v.lire(x, N2 + k + 1, z) > 1:
                    for q in range(1, k + 1):
                        v.pose(x, N2 + q, z, "spruce_fence" if q < k else BOIS + "[axis=%s]" % ("x" if (x + z) % 2 else "z"))
    lampes(v, [(56, 58), (67, 58), (78, 58), (90, 60), (56, 69), (68, 72), (80, 68), (91, 70), (57, 81), (68, 80), (79, 82), (90, 82)], N2 + 5)


def f_pompes(v, al, g):
    s = v.notes["salles_fond"]["pompes"]                                         # 14 x 15 ; ouest z 6 ; sud x 7
    v.boite(s.x0 + 5, N2, s.z0 + 2, s.x0 + 10, N2, s.z0 + 5, "water")
    v.boite(s.x0 + 5, N2 - 1, s.z0 + 2, s.x0 + 10, N2 - 1, s.z0 + 5, "water")
    v.boite(s.x0 + 5, N2 - 2, s.z0 + 2, s.x0 + 10, N2 - 2, s.z0 + 5, BETON)
    for x in range(4, 12):
        for z in (1, 6):
            v.pose(s.x0 + x, N2, s.z0 + z, BETON)
    for z in range(2, 6):
        for x in (4, 11):
            v.pose(s.x0 + x, N2, s.z0 + z, BETON)
            v.pose(s.x0 + x, N2 - 1, s.z0 + z, BETON)
    for x in range(4, 12):
        for z in (1, 6):
            v.pose(s.x0 + x, N2 - 1, s.z0 + z, BETON)
    for x in (5, 8, 10):
        s.a(x, 7, "pompe_industrielle", "north")
        for y in range(2, 6):
            if v.libre(s.x0 + x, N2 + y, s.z0 + 7):
                v.pose(s.x0 + x, N2 + y, s.z0 + 7, "d:gros_tuyau_gris")
    s.a(1, 11, "cuve_inox", "south")
    s.a(10, 11, "cuve_inox", "south")
    s.adosse("e", 3, "armoire_electrique")
    s.adosse("e", 4, "t3_armoire_electrique_ouverte")
    s.adosse("e", 7, "pupitre_commande_eteint")
    s.adosse("n", 1, "t3_etagere_atelier")
    s.adosse("n", 3, "etagere_atelier_penchee")
    s.a(3, 9, "vanne_volant", "south")
    s.a(6, 12, "t2_caisse_outils", "south")
    s.a(9, 9, "cables_au_sol", "south")
    lampes(v, [(73, 31), (82, 31), (77, 39), (74, 40)], N2 + 5)


def f_lac(v, al, g):
    """Cristaux sur les parois et au bord de l'eau, stalactites, passerelle, bivouac des survivants."""
    X0, Z0 = 2, 48
    a = v.a
    libre = lambda x, y, z: v.dedans(x, y, z) and v.lire(x, y, z) == 1  # noqa: E731
    pts = [(x, z) for z in range(Z0, 84) for x in range(X0, 38) if libre(x, N2 + 1, z)]
    al.shuffle(pts)
    n = 0
    for x, z in pts:                                                             # au pied des parois
        if n >= 16:
            break
        if v.lire(x, N2, z) < 2 or "water" in v.nom_de(x, N2, z) or 12 <= x <= 20 and z < 57 or z > 76 and 17 <= x <= 23 or x > 28 and 44 < z < 51:
            continue
        mur = [f for f in ("north", "south", "east", "west") if v.lire(x + VEC[f][0], N2 + 1, z + VEC[f][1]) > 1]
        if len(mur) and all(abs(x - p) + abs(z - q) > 4 for p, q in POSES_CRISTAUX):
            POSES_CRISTAUX.append((x, z))
            r = al.random()
            v.pose(x, N2 + 1, z, "d:cristal_bleu[pose=sol,taille=%s]" % ("grand" if r < 0.5 else "moyen") if r < 0.8 else "d:cristaux_mine[facing=up]")
            n += 1
    POSES_CRISTAUX.clear()
    # stalactites, cristaux pendus et colonnes
    for x, z in pts[::7][:46]:
        k = N2 + 14
        while k > N2 + 3 and not (libre(x, k, z) and v.lire(x, k + 1, z) > 1):
            k -= 1
        if k > N2 + 4:
            r = al.random()
            v.pose(x, k, z, "d:stalactite[pose=plafond,taille=%s]" % ("grand" if r < 0.45 else "moyen" if r < 0.8 else "petit") if r < 0.86 else "d:cristal_bleu[pose=plafond,taille=moyen]")
    # passerelle au-dessus du lac, du nord au sud
    for z in range(58, 79):
        for x in (19, 20):
            if "water" in v.nom_de(x, N2, z):
                v.pose(x, N2 + 1, z, "spruce_slab[type=bottom]")
                if (z % 5) == 0:
                    v.pose(x, N2, z, BOIS + "[axis=y]")
    # bivouac sur la rive est
    for x, z, nom, f in ((27, 58, "tente_igloo", "south"), (30, 62, "t4_sac_a_dos", "west"), (27, 62, "c:baril_feu[lit=false]", "south"), (25, 60, "d:lit_camp_militaire", "south"), (30, 65, "nourriture3_caisse_nourriture", "west"),
                         (31, 58, "t5_caisse_transmissions", "west"), (24, 63, "chaise_bois", "east"), (8, 57, "t4_etagere_mine", "south"), (6, 74, "t3_sac_carabine", "east"), (28, 74, "t4_caisse_explosifs", "north"), (29, 68, "papiers_au_sol", "south")):
        for dx, dz in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1), (-1, 1), (1, -1), (2, 0), (0, 2), (-2, 0), (0, -2)):
            if place(v, x + dx, N2 + 1, z + dz, nom, f):
                break
    for x, z in ((22, 60), (30, 71), (10, 60), (16, 54)):
        if libre(x, N2 + 1, z) and v.lire(x, N2, z) > 1 and "water" not in v.nom_de(x, N2, z):
            v.pose(x, N2 + 1, z, "d:lampe_mineur[pose=sol,facing=south]")
    del a


POSES_CRISTAUX = []


def f_bas(v, al, g):
    s = v.notes["salles_fond"]["recette2"]                                       # 17 x 13 ; puits x 5..11, z 3..9
    g.voie([(s.x0, 34), (52, 34)], N2 + 1)
    g.voie([(60, 34), (s.x1, 34)], N2 + 1)
    s.adosse("n", 1, "t3_etagere_mine")
    s.adosse("n", 13, "etagere_mine")
    s.adosse("s", 1, "d:siege_gare")
    s.adosse("s", 2, "d:siege_gare")
    s.adosse("s", 13, "t2_casiers_ecole_ouverts")
    s.a(14, 2, "d:tas_charbon[taille=moyen]")
    s.a(1, 9, "berline_renversee", "south") if False else None
    lampes(v, [(49, 30), (63, 30), (50, 39), (62, 39)], N2 + 5)
    # échelle du puits d'aérage : de -10 à la surface
    for y in range(N1 + 1, 1):
        v.pose(40, y, 8, "d:echelle_jaune[facing=south]")
        if v.lire(40, y, 7) < 2:
            v.pose(40, y, 7, "stone")


FOND = [f_recette, f_pause, f_atelier, f_explosifs, f_galeries, f_eboulement, f_piliers, f_pompes, f_lac, f_bas]
SURFACE = []
