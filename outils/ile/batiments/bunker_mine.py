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
from _bunker import (Salle, passage, porte, garde, objet, bruit, bruit3, roche, grotte, butte_fine, planter, etancher, oublier, combler, cellules, rehausser, alleger, eclairer_noirs, clarte)  # noqa: E402,F401
import _industrie as I  # noqa: E402

N1, N2 = -11, -22                                                               # planchers des deux étages
BOIS, PLANCHE = "spruce_log", "spruce_planks"
RAIL, VIRAGE = "d:rail_mine", "d:rail_mine_virage"
LARME, MARCHE, ROUGE, ACIER = "d:tole_larmee", "d:tole_larmee_escalier", "d:treillis_rouge", "d:treillis_acier"
BRIQUE, BRIQUE2, BETON = "gray_terracotta", "light_blue_terracotta", "d:beton_banche"
SOL = "d:beton_piste"
RAYURES = "magenta_concrete"
HEURE = {"south": "west", "west": "north", "north": "east", "east": "south"}      # un virage « facing » relie facing et le côté suivant


@batiment("mine_combe", "industrie", (104, 50, 100), niveau=3, zones=("mine",), cave=28, unique=True, variantes=1,
          note="carreau de mine et deux étages de galeries ; portail au sud ; quatre accès au fond")
def mine_combe(v, al, o):
    fond = v._fond = Fond(v, al)
    creuser(v, al, fond)
    fond.habiller()
    if not o.get("vide"):
        fond.voies_et_cadres()
        for m in FOND:
            m(v, al, fond)
    if not o.get("fond"):
        v.entree(56, 98, "south")                                                # le portail d'abord : c'est l'entrée principale, la route arrive là
        for m in SURFACE:
            m(v, al, o)
    if not o.get("vide"):
        alleger(v, 54)
    combler(v, 10, 40, ("d:filon_fer", "d:filon_charbon", "coarse_dirt"))
    if not o.get("vide"):
        def lampe(x, y, z, h):
            v.pose(x, y, z, "d:lampe_mineur[pose=plafond,facing=south]")
            return True
        v.notes["lampes_ajoutees"] = eclairer_noirs(v, 3, lampe, boite=(1, -v.cave, 1, v.l - 2, -1, v.p - 2), maxi=120)
        clarte(v, {"Salle de pause": 10, "Atelier": 10, "Salle des pompes": 10, "Dépôt": 9, "Recette": 10, "Chambres": 8, "Grotte": 8, "Lampisterie": 11, "Douches": 10, "Plans": 10, "Bureau": 10, "Salle des pendus": 9,
                   "Hall": 10, "Triage": 9}, ailleurs=8)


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

    def galerie(s, pts, f, h=4, voie=True, cad=5, lampe=1, large=0.25, planches=0.0):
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
    v._salles_fond = S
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
    v.vide(4, N1 + 1, 23, 12, N1 + 3, 34)
    v.vide(60, N1 + 1, 8, 75, N1 + 3, 18)
    S["explosifs"] = Salle(v, 84, 24, 91, 32, N1, 3, mur="c:briques_sales", bas=BETON, sol=SOL, plafond=BETON, nom="Dépôt d'explosifs")
    passage(v, 92, 27, 94, 28, N1, 3, sol=SOL)
    for x0, z0, x1, z1 in NICHES:                                               # niches de refuge : on s'y gare quand un train de berlines passe
        v.vide(x0, N1 + 1, z0, x1, N1 + 3, z1)
        v.boite(x0, N1, z0, x1, N1, z1, "gravel")
    # la descenderie : portail en (24, 56), on descend vers le nord
    v.vide(22, N1 + 1, 41, 26, N1 + 4, 44)
    v.boite(22, N1, 41, 26, N1, 44, "gravel")
    # ---- étage -22
    S["recette2"] = grotte(v, al, 48, 28, 64, 40, N2, 5, 1.6, 1.2, SOL, "gravel", nom="Recette du bas")
    g.galerie([(47, 34), (38, 34), (38, 47), (29, 47), (29, 54)], N2)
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
            px, pz = (x - 62) % 11, (z - 66) % 9                                # piliers de 4 x 4 environ ; les voies passent entre
            pil = min(px, 11 - px)
            piz = min(pz, 9 - pz)
            for k in range(1, 6):
                q = n[k, z - z0 + 3, x - x0 + 3]
                if d > 1.6 + 1.6 * q - 0.25 * k:
                    continue
                if 61 < z < 82 and x < 92 and pil <= 2 + 0.5 * q + (0.6 if k == 5 else 0) and piz <= 1.6 + 0.5 * q + (0.6 if k == 5 else 0):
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
    s = v._salles_fond["recette"]                                        # 21 x 17 ; puits x 7..13, z 5..11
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
    s.a(15, 11, "d:tas_charbon[taille=grand]")
    s.a(16, 12, "d:tas_charbon[taille=petit]")
    s.a(4, 11, "touret_cable", "south")
    s.a(16, 6, "papiers_au_sol", "south")
    s.a(3, 9, "papiers_au_sol", "east")
    lampes(v, [(48, 29), (52, 28), (56, 28), (60, 28), (64, 29), (48, 34), (64, 34), (48, 39), (52, 40), (57, 40), (61, 40), (64, 39)], N1 + 6)
    s.a(2, 13, "d:projecteur[pose=sol]", "west")
    s.a(18, 3, "d:projecteur[pose=sol]", "east")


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
    s = v._salles_fond["pause"]                                          # 9 x 12 ; entrée à l'est z 4..6
    for z in (2, 8):
        s.a(3, z, "table_cuisine", "south")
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
    s = v._salles_fond["atelier"]                                        # 16 x 11 ; ouest z 4..6, est z 4..6
    g.voie([(s.x0, s.z0 + 5), (s.x1, s.z0 + 5)], N1 + 1)
    g.sur_rail(s.x0 + 7, N1 + 1, s.z0 + 5, "berline_vide", "east")
    v.pose(s.x0 + 9, N1 + 1, s.z0 + 2, "d:berline_renversee[facing=south]")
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
    s = v._salles_fond["explosifs"]                                      # 8 x 9 ; porte à l'est z 3..4
    porte(v, 92, 27, N1, "o", "d:porte_grille", ouverte=True, prof=1, cote=0)
    v.boite(92, N1 + 1, 28, 92, N1 + 3, 28, "c:briques_sales")
    v.pose(92, N1 + 3, 27, "c:briques_sales")
    s.adosse("o", 0, "t4_etagere_mine")
    s.adosse("o", 3, "etagere_mine")
    s.adosse("o", 6, "t5_caisse_mines")
    s.adosse("n", 3, "munitions4_caisses_militaires_renversees")
    s.adosse("n", 5, "etagere_atelier")
    s.adosse("s", 2, "etagere_mine")
    s.a(4, 5, "cartons_eventres", "south")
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


NICHES = [(26, 20, 29, 22), (92, 42, 94, 45), (84, 52, 87, 54), (34, 44, 36, 47), (72, 36, 75, 38), (62, 47, 65, 48)]


def f_galeries_vie(v, al, g):
    """Conduite d'air comprimé le long des galeries, câbles qui pendent des chapeaux, niches de refuge garnies."""
    for q in g.gal:
        P, f = q["p"], q["f"]
        if not q["voie"]:
            continue
        for a, b in zip(P, P[1:]):
            d = VEC[dirs(a, b)]
            n = max(abs(b[0] - a[0]), abs(b[1] - a[1]))
            rx, rz = d[1], -d[0]
            for t in range(2, n - 1):
                x, z = a[0] + d[0] * t + rx, a[1] + d[1] * t + rz
                if v.lire(x, f + 3, z) == 1 and v.lire(x, f + 2, z) == 1 and v.lire(x + rx, f + 3, z + rz) > 1:
                    v.pose(x, f + 3, z, "d:conduit")
                if t % 11 == 5 and v.lire(a[0] + d[0] * t, f + q["h"], a[1] + d[1] * t) == 1 and v.lire(a[0] + d[0] * t, f + q["h"] + 1, a[1] + d[1] * t) > 1:
                    v.pose(a[0] + d[0] * t, f + q["h"], a[1] + d[1] * t, "d:cables_pendants")
    for k, (x0, z0, x1, z1) in enumerate(NICHES):
        jeu = (("d:siege_gare", "etagere_mine", "papiers_au_sol"), ("d:tas_charbon[taille=moyen]", "touret_cable", "cables_au_sol"), ("casiers_ecole", "d:siege_gare", "chaise_bois_renversee"))[k % 3]
        for i, n in enumerate(jeu):
            for z in range(z0, z1 + 1):
                ok = False
                for x in range(x0 + i, x1 + 1):
                    face = "south" if z == z0 else "north"
                    if place(v, x, N1 + 1, z, n, face):
                        ok = True
                        break
                if ok:
                    break


def f_chaux(v, al, g):
    """Les salles où l'on travaille sont blanchies à la chaux jusqu'à trois blocs de haut, écaillée par endroits : elles se lisent d'un coup d'œil, la roche reste au-dessus."""
    a, c = v.a, v.cave
    roc = np.isin(a, [B.ID(k) for k in ("stone", "andesite", "tuff", "deepslate[axis=y]", "d:filon_charbon", "d:filon_fer")])
    air = a == 1
    bord = np.zeros(a.shape, bool)
    bord[:, 1:] |= air[:, :-1]
    bord[:, :-1] |= air[:, 1:]
    bord[:, :, 1:] |= air[:, :, :-1]
    bord[:, :, :-1] |= air[:, :, 1:]
    use = bruit3(al, a.shape, (2.5, 4, 4))
    for nom in ("pause", "atelier", "explosifs", "pompes"):
        s = v._salles_fond[nom]
        k = np.s_[s.f + 1 + c:s.f + 4 + c, max(0, s.z0 - 3):s.z1 + 4, max(0, s.x0 - 3):s.x1 + 4]
        m = roc[k] & bord[k] & (use[k] > np.quantile(use[k], 0.14))
        a[k] = np.where(m, B.ID("d:enduit_blanc_use"), a[k])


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
    s = v._salles_fond["piliers"]
    # voies entre les piliers
    g.voie([(56, 55), (56, 61), (68, 61), (68, 70), (91, 70), (94, 70)], N2 + 1)
    g.voie([(78, 55), (78, 61), (68, 61)], N2 + 1)
    for x, z, n, f in ((62, 61, "berline_fer", "east"), (63, 61, "berline_fer", "east"), (68, 66, "berline_vide", "north"), (82, 70, "berline_fer", "east"), (83, 70, "berline_fer", "east"), (84, 70, "berline_vide", "east")):
        g.sur_rail(x, N2 + 1, z, n, f)
    for x, z, n, f in ((52, 57, "t3_etagere_mine", "south"), (60, 58, "d:tas_charbon[taille=moyen]", "south"), (72, 58, "t2_wagonnet_renverse", "south"), (90, 58, "t4_etagere_mine", "south"), (52, 70, "etabli_outils", "east"),
                       (58, 70, "t4_bobine_cable", "south"), (74, 72, "etagere_atelier_penchee", "south"), (64, 79, "t3_etagere_mine", "north"), (78, 80, "t3_wagonnet_renverse", "south"), (90, 80, "touret_cable", "south"),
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
    lampes(v, [(56, 58), (62, 61), (67, 58), (73, 61), (78, 58), (84, 61), (90, 60), (56, 69), (62, 70), (68, 72), (74, 70), (80, 68), (86, 70), (91, 70), (57, 81), (62, 79), (68, 80), (74, 79), (79, 82), (85, 79), (90, 82)], N2 + 5)


def f_pompes(v, al, g):
    s = v._salles_fond["pompes"]                                         # 14 x 15 ; ouest z 6 ; sud x 7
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
    for x, z in ((22, 60), (30, 71), (10, 60), (16, 54), (26, 56), (31, 66), (26, 77), (8, 72), (6, 66), (18, 57), (21, 78), (12, 77)):
        if libre(x, N2 + 1, z) and v.lire(x, N2, z) > 1 and "water" not in v.nom_de(x, N2, z):
            v.pose(x, N2 + 1, z, "d:lampe_mineur[pose=sol,facing=south]")
    del a


POSES_CRISTAUX = []


def f_bas(v, al, g):
    s = v._salles_fond["recette2"]                                       # 17 x 13 ; puits x 5..11, z 3..9
    g.voie([(s.x0, 34), (52, 34)], N2 + 1)
    g.voie([(60, 34), (s.x1, 34)], N2 + 1)
    s.adosse("n", 1, "t3_etagere_mine")
    s.adosse("n", 13, "etagere_mine")
    s.adosse("s", 1, "d:siege_gare")
    s.adosse("s", 2, "d:siege_gare")
    s.adosse("s", 13, "t2_casiers_ecole_ouverts")
    s.a(14, 2, "d:tas_charbon[taille=moyen]")
    lampes(v, [(49, 30), (63, 30), (50, 39), (62, 39)], N2 + 5)
    # échelle du puits d'aérage : de -10 à la surface
    for y in range(N1 + 1, 1):
        v.pose(40, y, 8, "d:echelle_jaune[facing=south]")
        if v.lire(40, y, 7) < 2:
            v.pose(40, y, 7, "stone")


FOND = [f_recette, f_pause, f_atelier, f_explosifs, f_galeries, f_galeries_vie, f_chaux, f_eboulement, f_piliers, f_pompes, f_lac, f_bas]


# ================================================================================================ le carreau
PAL = dict(I.PAL["brique"], sol=SOL, dedans="c:enduit_creme", cloison="c:enduit_creme", plafond="light_gray_concrete", bas=BETON, cadre="smooth_stone", dalle="smooth_stone_slab", carrele="d:carrelage_blanc")
TOLE = dict(I.PAL["tole"], sol=LARME, dedans="pink_wool", cloison="pink_wool", mur="pink_wool", use="d:tole_grise", bas=BETON, cadre="polished_deepslate", dalle="d:tole_grise_dalle")
TOIT, TOITD = "d:tole_grise", "d:tole_grise_dalle"


def c_sol(v, al, o):
    """Cour : gravier et terre tassée aux contours irréguliers, dalles de béton devant les bâtiments, voie d'accès."""
    z, x = np.mgrid[0:v.p, 0:v.l].astype(float)
    n = bruit(al, (v.p, v.l), 9) * 4 + bruit(al, (v.p, v.l), 4) * 1.6
    m = bruit(al, (v.p, v.l), 5) + 0.4 * bruit(al, (v.p, v.l), 2)
    boites = [(44, 20, 70, 98), (30, 50, 100, 92), (6, 56, 60, 92), (34, 4, 70, 30), (66, 42, 100, 72)]
    d = np.full(x.shape, 99.0)
    for a, b, c, e in boites:
        d = np.minimum(d, np.maximum(np.maximum(a - x, x - c), np.maximum(b - z, z - e)))
    cour = d + n < 0
    s = v.a[v.cave]
    libre = s == 0
    s[cour & libre] = np.where(m > 0.35, B.ID("coarse_dirt"), np.where(m > -0.9, B.ID("gravel"), B.ID(SOL)))[cour & libre]
    route = (np.abs(x - 56 - 1.2 * np.sin(z / 9)) <= 3.2 + 0.4 * m) & (z >= 44)
    s[route & libre] = np.where(m > 0.9, B.ID("gravel"), B.ID(SOL))[route & libre]
    v._cour = cour | route


def c_terril(v, al, o):
    """Le terril : cône sombre aplati, ravines, bouleaux pionniers ; une rampe de chevalets monte la voie jusqu'au sommet."""
    z, x = np.mgrid[0:v.p, 0:v.l].astype(float)
    n = bruit(al, (v.p, v.l), 6) * 0.09 + bruit(al, (v.p, v.l), 3) * 0.04
    r = np.sqrt(((x - 21) / 18.5) ** 2 + ((z - 26) / 22.0) ** 2) + n
    h = 15.5 * np.clip(1 - r, 0, 1) ** 0.86
    h = np.minimum(h, 13.2 + 0.6 * bruit(al, (v.p, v.l), 5))
    berme = np.clip(5.2 - np.hypot(np.maximum(0, np.abs(x - 24) - 4) * 0.72, np.maximum(0, np.abs(z - 52) - 4) * 0.8), 0, 5.2)          # épaulement de part et d'autre du portail
    h = np.maximum(h, berme * (z <= 57.5))
    m = bruit3(al, (v.h, v.p, v.l), (2, 5, 5)) + 0.3 * bruit3(al, (v.h, v.p, v.l), 2)
    mat = np.where(m > 0.45, B.ID("gravel"), np.where(m > -0.1, B.ID("gray_concrete_powder"), np.where(m > -0.75, B.ID("black_concrete_powder"), B.ID("tuff"))))
    for y in range(0, 16):
        s = v.a[y + v.cave]
        w = (h >= y + 0.5) & (s == 0) if y else (h > 0.5) & (s == 0)
        s[w] = mat[y][w]
    v._terril = h
    dessus = np.where((h > 0.6) & (h < 14), np.floor(h + 0.5).astype(int), -99)
    permis = (h > 1.2) & (h < 11) & ~((np.abs(z - 26) < 4) & (x > 18)) & ~((np.abs(x - 24) < 8) & (z > 42))
    if not o.get("nue"):
        n0 = planter(v, al, dessus, permis, {"bouleau": 5, "buisson_vert": 1.5, "mort": 0.6}, espace=7.5, sousbois=0.012, rochers=0.0)
        v.notes["arbres"] = n0


def c_portail(v, al, o):
    """Portail de la descenderie : tube de béton qui sort de terre, front de pierre, murs en aile."""
    for k in range(11):                                                          # le tube
        z, y = 45 + k, N1 + 1 + k
        for x in (21, 27):
            v.boite(x, y - 1, z, x, y + 5, z, BETON)
        v.boite(21, y + 6, z, 27, y + 6, z, BETON)
        if y + 6 > 0:
            pass
        if k % 3 == 1:
            for x in (22, 26):
                for q in range(1, 5):
                    if v.lire(x, y + q, z) == 1:
                        v.pose(x, y + q, z, BOIS + "[axis=y]")
            for x in range(22, 27):
                v.pose(x, y + 5, z, BOIS + "[axis=x]")
        if k % 6 == 1:
            v.pose(23, y + 4, z, "d:lampe_mineur[pose=plafond,facing=south]")
    v.boite(18, 0, 56, 30, 8, 57, "c:briques_sales")
    v.boite(18, 0, 56, 30, 1, 57, BETON)
    v.boite(18, 9, 56, 30, 9, 57, "smooth_stone_slab[type=bottom]")
    v.vide(22, 1, 56, 26, 5, 57)
    for x in (21, 27):
        v.boite(x, 1, 57, x, 6, 57, BETON)
    v.boite(21, 6, 57, 27, 6, 57, BETON)
    v.boite(22, 0, 56, 26, 0, 60, "gravel")
    for i, hh in enumerate((6, 4, 3, 2)):                                        # ailes
        for x in (18, 30):
            v.boite(x, 0, 58 + i, x, hh, 58 + i, "c:briques_sales")
            v.pose(x, hh + 1, 58 + i, "smooth_stone_slab[type=bottom]")
    for x in (20, 28):                                                           # deux lampes, pas de panneau de radiation sur une mine de charbon
        v.pose(x, 4, 58, "c:lampe_grillagee[facing=south,lit=true]")
    v.pose(24, 7, 58, "c:lampe_grillagee[facing=south,lit=true]")
    for x in (19, 29):
        v.boite(x, 0, 58, x, 0, 60, "gravel")


def c_recette(v, al, o):
    """Bâtiment du puits : grande halle de brique, trémie au milieu, mezzanine à l'ouest d'où part la passerelle du triage, bureau du chef de poste."""
    T = I.Toile(23, 19).cadre()
    T.met("H", *[(x, 0) for x in (3, 4, 5, 9, 10, 11)], *[(x, 18) for x in (3, 4, 5, 17, 18, 19)], *[(22, z) for z in (3, 4, 5, 9, 10, 11)], *[(0, z) for z in (2, 3, 16, 17)])
    T.met("G", *[(x, 18) for x in range(9, 14)], *[(0, z) for z in (12, 13, 14)])
    T.met("e", (15, 0)).met("D", (22, 14))
    T.mur(17, 1, 17, 6).mur(18, 6, 21, 6).met("i", (17, 3), (17, 4)).met("d", (19, 6))
    for x in range(8, 15):
        for z in range(6, 13):
            if not (x <= 9 and z >= 11):
                T.met("s", (x, z))
    T.colle(18, 1, "bbkK\n.cEE\nz...\n....\n...x")
    T.colle(1, 16, "nn")
    T.colle(19, 16, "X.y")
    b = I.Bat(v, PAL, 45, 25)
    N = b.etage(T.texte(), 0, 9, dict(I.LEGENDE, X="l:t3_extincteurs", y="armoire_electrique"), soub=2)
    b.pilastres(N, 0, 9, 6, "smooth_stone")
    b.corniche(N, 9, "d:beton_banche_escalier")
    v._recette = b, N
    haut = I.toit_doux(v, 44, 24, 68, 44, 10, TOITD, TOIT, axe="z", debord=1, pignon=BRIQUE)
    for z in range(29, 43, 5):
        for x in range(46, 67):
            if v.lire(x, 9, z) == 1:
                v.pose(x, 9, z, "d:panneau_polaire_gris_mur")
    # mezzanine et passerelle
    I.plancher(v, I.rect(46, 26, 49, 35), 5, LARME, sauf={(46, 36), (47, 36)})
    for z in (28, 32):
        v.boite(49, 1, z, 49, 4, z, ACIER)
    I.escalier_droit(v, 46, 1, 40, "north", 5, MARCHE, 2, True)
    v.vide(44, 6, 30, 45, 8, 32)
    objet(v, 48, 6, 26, "t3_etagere_mine", "south")
    objet(v, 46, 6, 28, "bureau_metal", "east")
    objet(v, 47, 6, 28, "chaise_bureau_renversee", "south")
    objet(v, 46, 6, 34, "casiers_ecole", "east")
    # voies au sol
    f = v._fond
    f.voie([(51, 38), (41, 38), (41, 66)], 1)
    for x, n in ((47, "berline_charbon"), (48, "berline_charbon"), (49, "berline_vide")):
        f.sur_rail(x, 1, 38, n, "east")
    objet(v, 62, 1, 40, "d:tas_charbon[taille=grand]")
    objet(v, 63, 1, 41, "d:tas_charbon[taille=petit]")
    objet(v, 64, 1, 35, "wagonnet_renverse", "west")
    for x, z in ((48, 38), (56, 28), (56, 41), (64, 34)):
        I.objet(v, x, 9, z, "neon_plafonnier" if (x, z) != (56, 28) else "neon_plafonnier_eteint", "east") if v.libre(x, 9, z) else None
    puits(v)
    for x in range(52, 61):                                                      # bande rayée autour de la trémie
        for z in range(30, 39):
            if (x in (52, 60) or z in (30, 38)) and v.lire(x, 0, z) > 1:
                v.pose(x, 0, z, RAYURES)
    # ce qui attendait de descendre : bois d'étai sous la mezzanine, outils, wagonnets, casiers
    for y, z0, z1 in ((1, 27, 30), (2, 28, 29)):
        for z in range(z0, z1 + 1):
            for x in range(46, 49):
                if v.libre(x, y, z):
                    v.pose(x, y, z, BOIS + "[axis=x]")
    for x, z, n, f in ((46, 32, "etagere_mine", "east"), (46, 34, "etagere_mine", "east"), (48, 36, "d:tas_charbon[taille=moyen]", "south"), (62, 35, "etagere_atelier", "west"), (65, 35, "etabli_outils", "west"), (66, 41, "casiers_ecole", "west"),
                       (66, 40, "casiers_ecole_ouverts", "west"), (52, 41, "touret_cable", "north"), (53, 42, "touret_cable", "north"), (61, 27, "c:palettes", "south"), (60, 27, "c:palettes", "south"), (61, 41, "chaise_bois_renversee", "south"),
                       (50, 31, "papiers_au_sol", "south"), (62, 38, "papiers_au_sol", "east"), (56, 27, "d:siege_gare", "south"), (57, 27, "d:siege_gare", "south"), (58, 27, "d:siege_gare", "south")):
        place(v, x, 1, z, n, f)
    for x, z, c in [(x, 30, "s") for x in range(53, 60)] + [(60, z, "o") for z in range(31, 38)] + [(x, 38, "n") for x in range(55, 60)] + [(52, z, "e") for z in range(31, 36)]:
        if v.libre(x, 1, z):
            garde(v, x, 1, z, c)
    rehausser(v, 45, 25, 67, 43, 9, 21, BRIQUE)
    oublier(v, 62, 10, 25, 67, 12, 31)
    return haut


def c_chevalement(v, al, o):
    """Chevalement : quatre montants en treillis rouge qui se resserrent, croisillons, plate-forme aux deux molettes, jambes de force vers la machine."""
    R = ROUGE
    etages = [(1, 14, 5, 5), (15, 25, 4, 4), (26, 35, 3, 3)]
    cx, cz = 56, 34
    for y0, y1, a, c in etages:
        for sx in (-1, 1):
            for sz in (-1, 1):
                v.boite(cx + sx * a, y0, cz + sz * c, cx + sx * a, y1, cz + sz * c, R)
        for y in (y0 - 1, y1):
            if y < 12:
                continue
            for x in range(cx - a, cx + a + 1):
                for z in (cz - c, cz + c):
                    v.pose(x, y, z, R)
            for z in range(cz - c, cz + c + 1):
                for x in (cx - a, cx + a):
                    v.pose(x, y, z, R)
        if y0 > 14:                                                              # croisillons des quatre faces
            H = y1 - y0
            for k in range(H + 1):
                for sens in (1, -1):
                    t = int(round((2 * a) * k / H)) - a
                    for z in (cz - c, cz + c):
                        v.pose(cx + sens * t, y0 + k, z, R)
                    for x in (cx - a, cx + a):
                        v.pose(x, y0 + k, cz + sens * t, R)
    # jambes de force : du haut vers le nord
    for bx, hx in ((50, 53), (62, 59)):
        prec = None
        for y in range(34, 0, -1):
            t = (34 - y) / 33
            x, z = int(round(hx + (bx - hx) * t)), int(round(31 - 14 * t))
            for q in ((x, y, z),) + (((x, y, prec[2]), (prec[0], y, prec[2])) if prec and (x, z) != (prec[0], prec[2]) else ()):
                if v.lire(*q) in (0, 1) or "tole" in v.nom_de(*q) or "terracotta" in v.nom_de(*q):
                    v.pose(*q, R)
            prec = (x, y, z)
        v.boite(bx - 1, 0, 16, bx + 1, 1, 18, BETON)
        v.pose(bx, 1, 17, BETON)
    for y, z in ((7, 20), (16, 23), (25, 27)):                                    # entretoises
        for x in range(51, 62):
            if v.lire(x, y, z) in (0, 1):
                v.pose(x, y, z, R)
    # plate-forme des molettes
    P = I.rect(51, 30, 61, 38)
    I.plancher(v, P, 36, LARME, sauf={(62, 33)})
    for x in (53, 59):                                                           # portique des molettes
        for z in (32, 36):
            v.boite(x, 37, z, x, 47, z, R)
        v.boite(x, 47, 32, x, 47, 36, R)
        v.boite(x, 42, 33, x, 42, 35, R)
    for z in (32, 36):
        v.boite(53, 47, z, 59, 47, z, R)
    v.boite(52, 48, 31, 60, 48, 37, TOITD + "[type=bottom]")
    for x in (55, 57):
        for a in range(-4, 5):
            for b in range(-4, 5):
                d = math.hypot(a, b)
                if 3.3 <= d <= 4.4:
                    v.pose(x, 42 + b, 34 + a, "polished_deepslate")
                elif a == 0 or b == 0 or abs(a) == abs(b):
                    v.pose(x, 42 + b, 34 + a, ACIER)
    v.boite(54, 42, 34, 58, 42, 34, "polished_deepslate")
    v.vide(56, 36, 34, 56, 36, 34)
    for y in range(4, 42):
        if v.lire(56, y, 34) in (0, 1):
            v.pose(56, y, 34, "chain[axis=y]")
    # câbles vers la machine
    for x in (55, 57):
        for k in range(19):                                                      # du haut de la molette (z 31) au toit de la machine (z 13)
            z, y, y2 = 31 - k, 45 - int(round(k * 1.9)), 45 - int(round((k + 1) * 1.9))
            for q in range(max(y2, 9), y + 1):
                if v.lire(x, q, z) in (0, 1):
                    v.pose(x, q, z, "chain[axis=y]")
    # échelle jusqu'à la plate-forme
    v.boite(62, 1, 32, 62, 36, 32, R)
    for y in (14, 25):
        v.boite(60, y, 32, 62, y, 32, R)
    for y in range(1, 37):
        v.pose(62, y, 33, "d:echelle_jaune[facing=south]")
    for y in range(9, 16):                                                       # passage de l'homme à travers le toit
        if v.lire(62, y, 34) > 1:
            v.pose(62, y, 34, "air")
    v.boite(62, 36, 34, 62, 36, 34, LARME)
    objet(v, 60, 37, 37, "t4_caisse_fusils", "west")
    objet(v, 52, 37, 31, "t2_sac_randonnee", "south")
    objet(v, 52, 37, 35, "d:lit_camp_militaire", "south")


def c_machine(v, al, o):
    """Salle de la machine d'extraction : tambour et câble, poste du machiniste, tableau à cadrans."""
    T = I.Toile(17, 10).cadre()
    T.met("O", *[(x, z) for x in (2, 3, 7, 8, 9, 13, 14) for z in (0, 9)], (0, 3), (0, 4), (0, 5))
    T.met("e", (5, 9)).met("G", (16, 4), (16, 5), (16, 6))
    b = I.Bat(v, PAL, 48, 4)
    N = b.etage(T.texte(), 0, 7, I.LEGENDE, soub=2)
    b.pilastres(N, 0, 7, 5, "smooth_stone", dec=1)
    b.corniche(N, 7, "d:beton_banche_escalier")
    I.toit_doux(v, 47, 3, 65, 14, 8, TOITD, TOIT, axe="x", debord=1, pignon=BRIQUE)
    rehausser(v, 48, 4, 64, 13, 8, 14, BRIQUE)
    # tambour : axe est-ouest, x 53..59
    v.boite(52, 1, 6, 60, 1, 10, BETON)
    for x in range(53, 60):
        for y in range(1, 8):
            for z in range(5, 12):
                d = math.hypot(y - 4, z - 8)
                if x in (53, 59) and 1.6 < d <= 3.4:
                    v.pose(x, y, z, ROUGE)
                elif d <= 1.6 or x not in (53, 59) and d <= 2.3:
                    v.pose(x, y, z, "polished_deepslate" if x in (53, 59) or (x % 2) else "black_wool")
    for x in (52, 60):
        v.boite(x, 2, 8, x, 4, 8, ACIER)
    I.machines(v, 51, 3, 4, 61, 9, 12)
    objet(v, 61, 1, 7, "moteur_diesel", "south")
    objet(v, 49, 1, 7, "pupitre_commande", "east") if v.libre(49, 1, 7) else None
    objet(v, 50, 1, 7, "chaise_bureau", "west") if v.libre(50, 1, 7) else None
    for y in (2, 3):
        for z in (9, 10):
            if v.lire(48, y, z) > 1:
                v.pose(48, y, z, "d:panneau_cadrans")
    objet(v, 49, 1, 5, "t3_armoire_electrique_ouverte", "south")
    objet(v, 50, 1, 5, "armoire_electrique", "south")
    objet(v, 63, 1, 5, "t3_etagere_atelier", "west")
    objet(v, 62, 1, 11, "t2_caisse_outils", "north")
    objet(v, 50, 1, 11, "touret_cable", "north")
    for x in (51, 61):
        objet(v, x, 7, 8, "neon_plafonnier", "east") if v.libre(x, 7, 8) else None


def c_mineurs(v, al, o):
    """Bâtiment des mineurs : hall et pointage, lampisterie, infirmerie, bureaux et archives à l'étage ; à l'est la salle des pendus et les douches."""
    # ---- aile est : salle des pendus et douches (haute)
    T = I.Toile(16, 18).cadre()
    T.met("O", *[(x, 17) for x in (2, 3, 6, 7, 10, 11)], *[(15, z) for z in (8, 9, 12, 13)]).met("e", (15, 11))
    T.met("h", *[(x, 0) for x in (2, 3, 6, 7, 10, 11)])
    T.mur(1, 6, 14, 6, "|").met("_", (3, 6), (4, 6), (11, 6), (12, 6))
    b = I.Bat(v, PAL, 82, 49)
    N = b.etage(T.texte(), 0, 9, I.LEGENDE, soub=2, sols=[(1, 1, 14, 5, "d:carrelage_vert", "d:carrelage_blanc")])
    b.pilastres(N, 0, 9, 4, "smooth_stone", dec=0)
    b.corniche(N, 9, "d:beton_banche_escalier")
    I.sheds(v, 81, 48, 98, 67, 10, 3, 3, TOIT, TOITD, mur=BRIQUE)
    rehausser(v, 82, 49, 97, 66, 10, 14, BRIQUE)
    oublier(v, 82, 10, 54, 97, 13, 56)
    # ---- aile ouest : deux niveaux
    T = I.Toile(13, 18).cadre()
    T.met("O", *[(0, z) for z in (2, 3, 7, 8, 12, 13)], *[(x, 0) for x in (3, 4, 9, 10)]).met("D", (4, 17), (5, 17)).met("O", (8, 17), (9, 17))
    T.mur(1, 10, 11, 10).mur(1, 4, 11, 4).mur(7, 5, 7, 9).mur(7, 1, 7, 3)
    T.met("*", (2, 10), (3, 10), (4, 10)).met("d", (6, 10), (9, 10), (3, 4)).met("&", (11, 4))
    T.colle(1, 1, "AAZ1.1\n...1.1").colle(8, 1, "tl.\nt..").colle(8, 5, "bbk\nc.K\n...\n.x.")
    a = I.Bat(v, PAL, 69, 49)
    Na = a.etage(T.texte(), 0, 4, dict(I.LEGENDE, A="etagere_medicale", Z="l:soins2_armoire_pharmacie", **{"1": "lit_hopital>s"}), plafond="light_gray_concrete", soub=2)
    T = I.Toile(13, 18).cadre()
    T.met("o", *[(0, z) for z in (2, 3, 7, 8, 12, 13)], *[(x, 0) for x in (3, 4, 9, 10)], *[(x, 17) for x in (2, 3, 6, 7)])
    T.mur(1, 10, 11, 10).mur(8, 11, 8, 16).met("d", (9, 10), (8, 11))
    for z in range(12, 17):
        T.met("s", (10, z), (11, z))
    T.colle(1, 11, "kK....\n......\n.bb...\n.c....\n......\n.....p")
    a.etage(T.texte(), 5, 4, dict(I.LEGENDE), sol="d:parquet_sombre", plafond="light_gray_concrete", bande="smooth_stone")
    a.terrasse(Na, 11, "gravel", 1, "smooth_stone_slab", mur=BRIQUE)
    v.boite(68, 10, 48, 82, 10, 48, BRIQUE)
    a.pilastres(Na, 0, 9, 5, "smooth_stone", faces=("south", "west", "north"), dec=0)
    # mur mitoyen : passages du hall vers la salle des pendus
    for z0, z1 in ((61, 62),):
        v.vide(80, 1, z0, 83, 3, z1)
        v.boite(80, 0, z0, 83, 0, z1, SOL)
    # escalier de l'étage
    v.volee(79, 1, 65, "north", 5, "d:beton_banche_escalier", 2)
    for z in range(61, 66):
        garde(v, 78, 6, z, "e") if v.libre(78, 6, z) and z > 61 else None
    # lampisterie : comptoir et râteliers de lampes
    for x in (71, 72, 73):
        objet(v, x, 1, 59, "comptoir_accueil", "south")
    s = S_(v, 70, 54, 75, 58, 0, 4, "Lampisterie")
    s.a(0, 0, "t2_etagere_mine", "south")
    s.a(3, 0, "etagere_mine", "south")
    for z in (2, 3):
        s.a(0, z, "etagere_mine", "east") if z == 2 else None
    for y in (2, 3):
        for z in (54, 55, 57):
            if v.lire(76, y, z) > 1 and v.libre(75, y, z):
                v.pose(75, y, z, "d:lampe_mineur[pose=mur,facing=west]")
    s.a(3, 2, "bureau_metal", "south")
    s.a(3, 3, "papiers_au_sol", "south")
    s.tubes([(1, 2), (4, 3)], "AE")
    # hall : pointage, bancs, tableau
    s = S_(v, 70, 60, 80, 65, 0, 4, "Hall de pointage")
    s.adosse("o", 1, "d:siege_gare")
    s.adosse("o", 2, "d:siege_gare")
    s.adosse("n", 7, "horloge_murale", haut=2)
    s.adosse("n", 5, "tableau_liege", haut=2) if v.libre(75, 2, 60) else None
    s.a(6, 2, "chaise_bois_renversee", "south")
    s.a(4, 3, "papiers_au_sol", "south")
    s.tubes([(2, 3), (6, 1)], "AA")
    # salle des pendus : trois rangs de paniers au bout de leurs chaînes, bancs dessous
    s = S_(v, 83, 56, 96, 65, 0, 9, "Salle des pendus")
    bas = {(1, 1), (4, 3), (9, 1), (12, 6), (7, 6), (2, 6)}
    for z in (1, 3, 6, 8):
        for x in range(1, 13, 1):
            if (x + z) % 5 == 0 or (x * 7 + z * 3) % 6 == 0:
                continue
            niv = 3 if (x, z) in bas else 7 if (x + z) % 3 else 6
            nom = {(1, 1): "t1_casier_mineur_suspendu", (4, 3): "t2_casier_mineur_suspendu", (9, 1): "t3_casier_mineur_suspendu", (12, 6): "t2_casier_mineur_suspendu", (7, 6): "t1_casier_mineur_suspendu"}.get((x, z), "casier_mineur_suspendu")
            if niv == 3:
                niv = 2 if nom.startswith("t") else 3
            X, Z = s.x0 + x, s.z0 + z
            if all(v.libre(X, niv + q, Z) for q in (0, 1)):
                objet(v, X, niv, Z, nom, "south")
                for y in range(niv + 2, 10):
                    if v.lire(X, y, Z) == 1:
                        v.pose(X, y, Z, "chain[axis=y]")
    for x in (1, 2, 4, 5, 8, 9, 11, 12):
        s.a(x, 4, "d:siege_gare" if x % 4 else "d:siege_gare", "south")
    for x in (3, 4, 9, 10):
        s.adosse("n", x, "casiers_ecole" if x % 3 else "casiers_ecole_ouverts") if x not in (3, 4, 11, 12, 10) else None
    s.adosse("s", 0, "t2_casiers_ecole_ouverts")
    s.adosse("s", 5, "chariot_linge")
    s.a(6, 5, "papiers_au_sol", "south")
    for x, z, e in ((3, 2, "A"), (10, 2, "E"), (3, 7, "E"), (10, 7, "A"), (6, 4, "A")):
        if v.libre(s.x0 + x, 9, s.z0 + z):
            objet(v, s.x0 + x, 9, s.z0 + z, "neon_plafonnier" if e == "A" else "neon_plafonnier_eteint", "south")
    # douches
    s = S_(v, 83, 50, 96, 54, 0, 9, "Douches des mineurs")
    for x in range(0, 14, 2):
        s.adosse("n", x, "douche_murale" if x != 6 else "douche_murale")
    for x in (6, 7, 8):
        s.adosse("s", x, "lavabo_colonne" if x != 7 else "soins1_lavabo_colonne")
        s.adosse("s", x, "miroir_mural", haut=2)
    s.a(0, 2, "d:siege_gare", "east")
    s.a(13, 2, "chariot_linge", "west")
    for x, e in ((2, "A"), (7, "E"), (12, "A")):
        if v.libre(s.x0 + x, 9, s.z0 + 2):
            objet(v, s.x0 + x, 9, s.z0 + 2, "neon_plafonnier" if e == "A" else "neon_plafonnier_eteint", "south")
    # étage : bureau de l'ingénieur, et les archives de la mine (la pièce qui fait le lieu)
    s = S_(v, 70, 50, 80, 58, 5, 4, "Plans et archives de la mine")
    for x, l in ((1, ("etagere_archives", "t3_etagere_archives", None)), (3, ("etagere_archives", "etagere_archives_penchee", "etagere_archives")), (5, ("etagere_archives_penchee", "t4_etagere_archives_penchee", None)), (8, ("etagere_archives", "t3_etagere_archives", None))):
        for i, n in enumerate(l):
            if n:
                s.a(x, 0 + 2 * i, n, "east" if x in (1, 5) else "west")
    s.a(6, 5, "t2_etagere_archives_tombee", "east")
    s.adosse("e", 0, "classeur_metal")
    s.adosse("e", 1, "t3_classeur_ouvert")
    s.adosse("e", 2, "classeur_metal")
    s.adosse("s", 1, "bureau_metal")
    s.adosse("s", 4, "cartons_archives")
    s.adosse("o", 6, "cartons_eventres") if v.libre(70, 6, 56) else None
    for x, z in ((2, 5), (7, 4), (9, 6)):
        s.a(x, z, "papiers_au_sol", "south")
    s.tubes([(2, 2), (7, 2), (3, 7), (8, 7)], "AEAA")
    s = S_(v, 70, 60, 76, 65, 5, 4, "Bureau de l'ingénieur")
    s.adosse("n", 3, "tableau_blanc", haut=2)
    s.adosse("e", 4, "t4_coffre_fort_ouvert") if v.libre(76, 6, 64) else None
    s.tubes([(3, 2)], "A")


def c_triage(v, al, o):
    """Triage sur pilotis : cribles et tapis en haut, trémies au-dessus de la voie de chargement ; relié au puits par une passerelle."""
    T = I.Toile(15, 17).cadre()
    T.met("O", *[(x, 16) for x in (3, 4, 10, 11)], *[(0, z) for z in (3, 4, 8, 9, 13, 14)], *[(14, z) for z in (3, 4, 8, 9, 13, 14)])
    T.met("_", (8, 0), (9, 0), (10, 0)).met("e", (13, 16))
    b = I.Bat(v, TOLE, 32, 52)
    N = b.etage(T.texte(), 6, 6, I.LEGENDE, plafond=None, entrees=False)
    v.vide(40, 7, 51, 42, 9, 51)
    I.sheds(v, 31, 51, 47, 69, 13, 3, 3, TOIT, TOITD, mur="pink_wool")
    rehausser(v, 32, 52, 46, 68, 13, 17, "pink_wool")
    for x in (32, 39, 46):                                                       # poteaux de béton et poutres
        for z in (52, 57, 62, 68):
            v.boite(x, 0, z, x, 5, z, BETON)
            v.boite(x, -2, z, x, -1, z, BETON)
    for z in (52, 57, 62, 68):
        v.boite(32, 5, z, 46, 5, z, BETON)
    s = S_(v, 33, 53, 45, 67, 6, 6, "Triage")
    for x in (3, 9):                                                             # deux tapis de criblage
        for z in range(2, 13):
            s.a(x, z, "d:convoyeur", "south")
    for x in (3, 9):                                                             # trémies : ouverture au bout du tapis, goulotte dessous
        X, Z = s.x0 + x, s.z0 + 13
        v.pose(X, 6, Z, "d:grille_toit")
        for a in (-1, 1):
            v.boite(X + a, 3, Z, X + a, 5, Z, TOIT)
        for c in (-1, 1):
            v.boite(X, 3, Z + c, X, 5, Z + c, TOIT)
        v.vide(X, 3, Z, X, 5, Z)
    s.adosse("o", 1, "t2_etagere_atelier")
    s.adosse("o", 6, "etabli_outils")
    s.adosse("e", 6, "armoire_electrique")
    s.adosse("e", 9, "t2_casiers_ecole_ouverts")
    s.a(6, 5, "t3_wagonnet_renverse", "west")
    s.a(6, 10, "chaise_bois_renversee", "south")
    s.a(1, 13, "d:tas_charbon[taille=moyen]")
    s.a(11, 1, "d:tas_charbon[taille=petit]")
    for x, z, e in ((6, 3, "A"), (6, 8, "E"), (6, 13, "A")):
        objet(v, s.x0 + x, 12, s.z0 + z, "neon_plafonnier" if e == "A" else "neon_plafonnier_eteint", "south") if v.libre(s.x0 + x, 12, s.z0 + z) else None
    # escalier extérieur au sud-est
    I.plancher(v, I.rect(44, 70, 46, 71), 6, LARME, sauf={(47, 70), (47, 71), (45, 69)})
    I.escalier_droit(v, 52, 1, 71, "west", 6, MARCHE, 2, True)
    v.boite(44, 1, 71, 44, 5, 71, ACIER)
    # passerelle depuis la mezzanine
    P = I.rect(40, 30, 43, 32) | I.rect(40, 30, 42, 50)
    I.plancher(v, P, 5, LARME, sauf={(44, 30), (44, 31), (44, 32), (40, 51), (41, 51), (42, 51)})
    v.boite(40, 6, 50, 42, 6, 50, "%s[facing=south,half=bottom]" % MARCHE)
    for z in (37, 44):
        for x in (40, 42):
            v.boite(x, 0, z, x, 4, z, ACIER)
    # voie de chargement sous les trémies
    f = v._fond
    f.voie([(24, 56), (24, 66), (44, 66)], 1)
    for x, n in ((36, "berline_charbon"), (37, "berline_vide"), (42, "berline_charbon")):
        f.sur_rail(x, 1, 66, n, "east")
    v.pose(45, 1, 66, "d:butoir[facing=west]") if v.libre(45, 1, 66) else None


def c_atelier(v, al, o):
    """Atelier et forge : établis, étagères, berlines en réparation sur la voie, toit en dents de scie dont une travée a cédé."""
    T = I.Toile(21, 14).cadre()
    T.met("O", *[(x, 13) for x in (2, 3, 6, 7, 14, 15, 18)], *[(0, z) for z in (3, 4, 9, 10)], *[(x, 0) for x in (3, 4, 16, 17)])
    T.met("G", (20, 5), (20, 6), (20, 7)).met("D", (10, 13), (11, 13)).met("e", (9, 0))
    b = I.Bat(v, PAL, 9, 74)
    N = b.etage(T.texte(), 0, 5, I.LEGENDE, soub=1)
    b.pilastres(N, 0, 5, 5, "smooth_stone", dec=0)
    b.corniche(N, 5, "d:beton_banche_escalier")
    I.sheds(v, 8, 73, 30, 88, 6, 3, 3, TOIT, TOITD, mur=BRIQUE)
    rehausser(v, 9, 74, 29, 87, 6, 10, BRIQUE)
    f = v._fond
    f.voie([(24, 66), (24, 70), (34, 70), (34, 80), (14, 80)], 1)
    s = S_(v, 10, 75, 28, 86, 0, 5, "Atelier et forge")
    for x, n in ((10, "berline_vide"), (7, "berline_fer")):
        f.sur_rail(s.x0 + x, 1, 80, n, "east")
    s.a(4, 8, "wagonnet_renverse", "south")
    s.adosse("n", 0, "etabli_outils")
    s.adosse("n", 3, "etagere_atelier")
    s.adosse("n", 11, "t2_etagere_atelier")
    s.adosse("n", 15, "t3_etagere_atelier_penchee")
    s.adosse("s", 0, "etagere_garage")
    s.adosse("s", 3, "t2_etabli_outils")
    s.adosse("s", 12, "etagere_garage_penchee")
    s.adosse("s", 15, "t2_servante")
    s.a(14, 2, "etagere_atelier_tombee", "south")
    s.adosse("o", 6, "d:treuil_cable")
    s.a(16, 8, "touret_cable", "south")
    # la forge : foyer de brique et hotte
    v.boite(s.x0, 1, s.z0 + 6, s.x0 + 1, 1, s.z0 + 7, "c:briques_sales")
    for x, z, e in ((4, 3, "A"), (12, 3, "E"), (6, 9, "E"), (14, 9, "A")):
        objet(v, s.x0 + x, 5, s.z0 + z, "neon_plafonnier" if e == "A" else "neon_plafonnier_eteint", "south") if v.libre(s.x0 + x, 5, s.z0 + z) else None


def c_aerage(v, al, o):
    """Puits d'aérage : édicule de brique, grande hélice, trémie et son échelle."""
    T = I.Toile(9, 9).cadre()
    T.met("D", (4, 8)).met("H", (0, 3), (0, 4), (0, 5), (8, 3), (8, 4), (8, 5))
    b = I.Bat(v, PAL, 36, 4)
    b.etage(T.texte(), 0, 5, I.LEGENDE, soub=1, plafond="light_gray_concrete")
    I.toit_doux(v, 35, 3, 45, 13, 6, TOITD, TOIT, axe="z", debord=1, pignon=BRIQUE, comble="")
    v.vide(39, 0, 8, 41, 0, 10)
    v.boite(38, 0, 7, 42, 0, 7, BETON)
    for x, z, c in [(38, z, "e") for z in (8, 9, 10)] + [(42, z, "o") for z in (8, 9, 10)]:
        garde(v, x, 1, z, c) if v.libre(x, 1, z) else None
    v.boite(40, 1, 7, 40, 1, 7, "air")
    for x in (39, 41):
        garde(v, x, 1, 7, "s") if v.libre(x, 1, 7) else None
    for x in (39, 40, 41):
        garde(v, x, 1, 11, "n") if v.libre(x, 1, 11) else None
    for y in range(-4, 0):                                                       # cuvelage
        for x in range(38, 43):
            for z in range(7, 12):
                if (x in (38, 42) or z in (7, 11)) and v.lire(x, y, z) in (0, 1):
                    v.pose(x, y, z, "c:briques_sales")
    for y in range(N1 + 1, 1):
        v.pose(40, y, 8, "d:echelle_jaune[facing=south]")
        if v.lire(40, y, 7) < 2:
            v.pose(40, y, 7, "stone")
    objet(v, 37, 1, 5, "t2_armoire_electrique_ouverte", "south")
    objet(v, 38, 1, 5, "armoire_electrique", "south")
    objet(v, 42, 1, 5, "touret_cable", "south")
    objet(v, 41, 5, 6, "neon_plafonnier", "south") if v.libre(41, 5, 6) else None


def c_cour(v, al, o):
    """Portail, guérite, clôture, tas de charbon, voie de chargement, camion, herbes folles."""
    # clôture au sud et à l'est, trouée
    for x in list(range(30, 52)) + list(range(61, 101)):
        if (x * 7) % 23 in (3, 4) or v.lire(x, 1, 97) > 1:
            continue
        v.pose(x, 1, 97, "d:grillage")
        v.pose(x, 2, 97, "d:grillage_haut")
        if v.lire(x, 0, 97) < 2:
            v.pose(x, 0, 97, "gravel")
    for z in range(72, 97):
        if (z * 5) % 17 in (2, 3) or v.lire(101, 1, z) > 1:
            continue
        v.pose(101, 1, z, "d:grillage")
        v.pose(101, 2, z, "d:grillage_haut")
        if v.lire(101, 0, z) < 2:
            v.pose(101, 0, z, "gravel")
    for x in (52, 60):
        v.boite(x, 0, 97, x, 3, 97, "c:briques_sales")
        v.pose(x, 4, 97, "smooth_stone_slab[type=bottom]")
    # guérite
    T = I.Toile(7, 6).cadre().met("o", (0, 2), (0, 3), (2, 5), (3, 5), (4, 5), (6, 2)).met("D", (3, 0))
    T.colle(1, 1, "k....\n....K\n.c...\n.bb..")
    b = I.Bat(v, PAL, 63, 88)
    N = b.etage(T.texte(), 0, 3, I.LEGENDE, plafond="light_gray_concrete", soub=1)
    b.terrasse(N, 4, "gravel", 0, "smooth_stone_slab", mur=BRIQUE)
    b.lampes([(3, 2)], 3)
    # charbon en stock, chargeur, camion
    for cx, cz, r, hh in ((40, 80, 6.0, 5), (47, 85, 4.0, 3)):
        for z in range(int(cz - r) - 1, int(cz + r) + 2):
            for x in range(int(cx - r) - 1, int(cx + r) + 2):
                h = hh * (1 - math.hypot(x - cx, z - cz) / r) + al.normal() * 0.2
                for y in range(1, int(round(h)) + 1):
                    if v.libre(x, y, z):
                        v.pose(x, y, z, "black_concrete_powder")
                if v.libre(x, 1, z) and -0.8 < h < 0.5 and al.random() < 0.35:
                    v.pose(x, 1, z, "d:tas_charbon[taille=%s]" % ("petit" if al.random() < 0.6 else "moyen"))
                    if v.lire(x, 0, z) < 2:
                        v.pose(x, 0, z, "gravel")
    for x, z, n, f in ((72, 78, "vehicules_camionnette_verte", "west"), (86, 82, "u:epave_brulee", "south"), (80, 88, "vehicules_pick_up", "north"), (92, 76, "t1_benne", "west"), (70, 72, "t1_wagonnet_renverse", "south"),
                       (50, 78, "touret_cable", "south"), (51, 76, "touret_cable", "south"), (66, 72, "c:palettes", "south"), (67, 72, "c:palettes", "south"), (66, 73, "c:palettes", "south"), (96, 84, "c:palettes", "south"),
                       (74, 92, "d:barrage_routier", "south"), (55, 94, "d:barrage_routier", "south"), (58, 95, "d:barrage_routier", "south")):
        try:
            objet(v, x, 1, z, n, f)
        except B.BlocInconnu as e:
            v.avis.append(str(e))
    for x, z in ((50, 48), (66, 46), (50, 70), (64, 84), (78, 72)):
        if v.libre(x, 1, z) and v.lire(x, 0, z) > 1:
            I.lampadaire(v, x, z, "south", 1, 4, allume=(x + z) % 3 == 0)
    # fontis : barrière tombée autour du cratère
    for x, z in ((80, 4), (81, 12), (97, 6), (96, 13)):
        if v.libre(x, 1, z) and v.lire(x, 0, z) != 1:
            v.pose(x, 1, z, "d:barrage_routier[facing=%s]" % ("east" if x < 88 else "west"))
    # herbes et buissons sur les bords
    n = bruit(al, (v.p, v.l), 5)
    for z in range(1, v.p - 1):
        for x in range(1, v.l - 1):
            s = v.nom_de(x, 0, z) if v.lire(x, 0, z) > 1 else ""
            if v.lire(x, 1, z) == 0 and al.random() < (0.10 if n[z, x] > 0.2 else 0.025) and (s in ("minecraft:coarse_dirt", "minecraft:gravel") or not s):
                if s:
                    v.pose(x, 0, z, "grass_block[snowy=false]")
                    v.pose(x, 1, z, "grass" if al.random() < 0.7 else "fern")


def c_bois(v, al, o):
    """Pins et bouleaux tout autour du carreau, là où rien n'est bâti."""
    if o.get("nue"):
        return
    a = v.a[v.cave:v.cave + 6]
    pris = (a != 0).any(0)
    loin = nd.distance_transform_edt(~pris)
    z, x = np.mgrid[0:v.p, 0:v.l]
    permis = (loin > 3.5) & (z < 94) & ~((np.abs(x - 88) < 12) & (z < 22) & (loin < 6))
    dessus = np.where(permis, 0, -99)
    v.notes["arbres"] = v.notes.get("arbres", 0) + planter(v, al, dessus, permis, {"pin": 4, "bouleau": 3, "buisson_vert": 2, "buisson_sombre": 1}, espace=5.5, sousbois=0.05, rochers=0.002)


SURFACE = [c_recette, c_chevalement, c_machine, c_mineurs, c_triage, c_atelier, c_aerage, c_portail, c_terril, c_sol, c_cour, c_bois]
