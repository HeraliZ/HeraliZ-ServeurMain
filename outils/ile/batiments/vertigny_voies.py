"""Vertigny, les ouvrages : voie express surélevée (la traversée de la ville par le haut), pont de pierre effondré, station de métro et son quai souterrain, arbres géants des places.

Poses à part, terrain laissé tel quel (note « sol » = « air ») : villes/vertigny.py prépare le sol."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from vertigny_aides import *  # noqa: E402,F401,F403
from vertigny_ruines import racines  # noqa: E402
from _grands import poser_grand  # noqa: E402
from diagonales import cable, poutre  # noqa: E402

BETON, BRUT = "smooth_stone", "d:beton_banche"
ROUTE, FENTE, BANDE = "d:couche_asphalte_use[niveau=8]", "d:bitume_fissure", "d:marquage_blanc"


# ------------------------------------------------------------------------------------------------ voie express
X_VIADUC, Z_VIADUC = 322, 166                                         # coin nord-ouest dans le monde (villes/vertigny.py) ; tablier à y 80


def axe_viaduc(x):
    """z du milieu de la voie express, en coordonnées du monde : une courbe douce, jamais droite."""
    return 194 + (8 * ((420 - x) / 98) ** 2 if x < 420 else -10 * ((x - 510) / 97) ** 2 if x > 510 else 0)


PILES = (344, 372, 408, 434, 462, 490, 524, 552, 578)


@batiment("vertigny_viaduc", "ruine", (270, 36, 47), niveau=3, zones=ZONE, cave=22, unique=True,
          note="voie express surélevée : deux voies sur piles, un pan couché jusqu'à la rue, un trou au-dessus de la rivière, un morceau tombé sur le toit du garage, autocar, barrage de survivants")
def vertigny_viaduc(v, alea, o):
    L = v.l
    zc = [int(round(axe_viaduc(x + X_VIADUC))) - Z_VIADUC for x in range(L)]
    use = v.taches((L, 13), 0.42, 3.4)
    # trous : (x, w) enlevés du tablier
    trou = set()
    for x in range(436 - X_VIADUC, 455 - X_VIADUC):                    # le pan sud, couché vers la rue du quai
        trou |= {(x, w) for w in range(1, 7)}
    for x in range(463 - X_VIADUC, 484 - X_VIADUC):                    # au-dessus de la rivière : reste une voie, au bord rongé
        r = 1 + int(round(1.2 * math.sin(x * 0.7) + 0.8 * math.sin(x * 1.9)))
        t = min(x - (463 - X_VIADUC), 483 - X_VIADUC - x)
        trou |= {(x, w) for w in range(-6, min(r, -6 + 3 * t + 3))}
    for x in range(505 - X_VIADUC, 519 - X_VIADUC):                    # la moitié nord, tombée sur le garage
        trou |= {(x, w) for w in range(-6, 0)}
    for x in range(L):
        for w in range(-6, 7):
            z = zc[x] + w
            for k in range(1, 6):
                v.pose(x, k, z, "air")
            if (x, w) in trou:
                continue
            if abs(w) == 6:
                v.pose(x, 0, z, BETON); v.pose(x, -1, z, BRUT)
                if not any((x + a, w + b) in trou for a in (-1, 0, 1) for b in (-1, 0, 1)):
                    v.pose(x, 1, z, BRUT)
            else:
                e = FENTE if use[x, w + 6] else ROUTE
                if w == 0 and (x // 4) % 3 == 0 and not use[x, 6]:
                    e = BANDE
                v.pose(x, 0, z, e); v.pose(x, -1, z, BRUT)
                if abs(w) in (4, 5):
                    v.pose(x, -2, z, BRUT)
    # piles : deux fûts et un chevêtre
    for X in PILES:
        x = X - X_VIADUC
        for i in (0, 1):
            for w in range(-6, 7):
                v.pose(x + i, -3, zc[x] + w, BRUT)
                if abs(w) < 5 and (x + i, w) not in trou:
                    v.pose(x + i, -2, zc[x] + w, BRUT)
            for w in (-5, -4, 4, 5):
                v.boite(x + i, -21, zc[x] + w, x + i, -4, zc[x] + w, BRUT)
    # le pan sud : il part du tablier et se couche sur la rue, un demi-bloc par bloc ; arêtes de béton lisses
    x0 = 436 - X_VIADUC
    for i in range(18):
        x, h2 = x0 + i, -(i + 1)                                      # hauteur de marche en demi-blocs sous le tablier (0 : dessus du tablier)
        yb, haut_ = (h2 + 1) // 2 if h2 % 2 else h2 // 2, h2 % 2 == 0
        for w in range(1, 6):
            z = zc[x] + w
            if haut_:
                v.pose(x, yb, z, FENTE if alea.random() < 0.4 else ROUTE)
            else:
                v.pose(x, yb, z, "d:beton_banche_dalle[type=bottom]"); v.pose(x, yb - 1, z, BRUT)
            for k in range(1, 4):
                if v.lire(x, yb + k, z) == 0:
                    v.pose(x, yb + k, z, "air")
    for w in (0, 6):
        poutre(v, x0 + 17, -9, zc[x0] + w, "west", "1x2", 18, "beton")
    tas(v, x0 + 19, -9, zc[x0] + 3, 4.0, 1.5, "stone", vegetal=0.7)
    # le morceau du nord : tombé en travers du garage, il descend vers le nord jusque dans l'atelier
    xa, xb = 506 - X_VIADUC, 517 - X_VIADUC
    zt = zc[xa] - 1
    for i in range(18):
        z, h2 = zt - i, -(i + 1)
        yb, haut_ = (h2 + 1) // 2 if h2 % 2 else h2 // 2, h2 % 2 == 0
        for x in range(xa, xb + 1):
            if x in (xa, xb) and i > 13 and alea.random() < 0.5:
                continue
            if haut_:
                v.pose(x, yb, z, FENTE if alea.random() < 0.4 else ROUTE)
            else:
                v.pose(x, yb, z, "d:beton_banche_dalle[type=bottom]"); v.pose(x, yb - 1, z, BRUT)
            for k in range(1, 6 if i < 14 else 4):
                v.pose(x, yb + k, z, "air")
    for x in (xa - 1, xb + 1):
        poutre(v, x, -9, zt - 17, "south", "1x2", 18, "beton")
    for x in (xa + 1, xa + 6, xb - 1):
        tas(v, x, -9, zt - 18, 2.6, 1.5, "stone", vegetal=0.5)
    # ferrailles qui dépassent des cassures
    for (x, w) in sorted(trou):
        for dx, dw, ax in ((-1, 0, "x"), (1, 0, "x"), (0, -1, "z"), (0, 1, "z")):
            if (x + dx, w + dw) not in trou and abs(w + dw) <= 6 and 0 <= x + dx < L and alea.random() < 0.22 and v.lire(x, -1, zc[x] + w) == 0:
                v.pose(x, -1, zc[x] + w, "chain[axis=%s]" % ax)
    # dalles tombées dans la rivière : deux pans de béton plantés de biais
    for x, w in ((468 - X_VIADUC, -4), (475 - X_VIADUC, -1)):
        poutre(v, x, -15, zc[x] + w, "east", "1x1", 6, "beton"); poutre(v, x, -15, zc[x] + w - 2, "east", "1x1", 5, "beton")
        for i in range(5):
            v.pose(x + i, -15 + i, zc[x] + w - 1, BRUT)
    # ce qui est resté sur la route
    def sur(X, w):
        return X - X_VIADUC, zc[X - X_VIADUC] + w
    for X, w, n, f in ((349, 2, "voiture_civile_1_verte", "west"), (357, -2, "voiture_civile_5_bleue", "east"), (381, 3, "camionnette_verte", "west"), (397, -3, "voiture_civile_1_rouge", "south"), (404, 2, "voiture_civile_5_orange", "west"),
                       (425, -3, "voiture_civile_1_jaune", "east"), (498, 3, "voiture_civile_5_rouge", "west"), (529, -3, "voiture_civile_1_verte", "east"), (566, 2, "voiture_civile_5_bleue", "west"), (580, -3, "pick_up", "east")):
        x, z = sur(X, w)
        voiture(v, x, 1, z, n, f, 0.5)
    x, z = sur(410, -1)
    if not poser_grand(v, x, 1, z - 3, "autocar_accidente", "east"):
        v.avis.append("autocar : pas la place")
    for X, w, n, f in ((416, 4, "l:t2_valise", "north"), (420, 3, "l:t2_sac_dos" if "t2_sac_dos" in CONT else "l:t2_sacoche", "west"), (374, -4, "l:t2_caisse_outils", "south"), (354, 4, "l:t1_jerricans", "north")):
        x, z = sur(X, w)
        poser(v, x, 1, z, n, f)
    # barrage de survivants, vers l'est : sacs de sable, tente, feu, et ce qu'ils gardaient
    x, z = sur(541, 0)
    for w in (-5, -4, -3, 3, 4, 5):
        v.meuble(x, 1, z + w, "sacs_sable", "west")
        if abs(w) > 3:
            v.meuble(x, 2, z + w, "sacs_sable", "west")
    v.pose(x, 1, z - 1, "d:barricade[facing=west]"); v.pose(x, 1, z + 2, "d:barricade[facing=west]")
    v.meuble(x + 5, 1, z - 3, "tente_igloo", "south"); v.pose(x + 5, 1, z + 1, "campfire[lit=false]"); v.meuble(x + 3, 1, z + 1, "chaise_metal", "east"); v.meuble(x + 7, 1, z + 2, "transat", "west")
    butin(v, [(x + 2, 1, z - 4, "t4_paquetage", "south"), (x + 9, 1, z + 3, "t3_caisse_securite_civile", "north"), (x + 2, 1, z + 4, "t2_caisse_outils", "north"), (x + 10, 1, z - 4, "t3_etagere_militaire_tombee" if "t3_etagere_militaire_tombee" in CONT else "t3_sac_tactique", "south")])
    # la nature : lianes en rideaux sous les bords, herbe dans les fentes, jeunes chênes
    for s in (-1, 1):
        long_ = 0
        for x in range(L):
            if long_ <= 0 and alea.random() < 0.10:
                long_, fond = int(alea.integers(4, 13)), int(alea.integers(4, 14))
            if long_ > 0:
                long_ -= 1
                z = zc[x] + 7 * s
                if (x, 6 * s) not in trou and v.dedans(x, 0, z):
                    for k in range(1, -max(2, fond - int(alea.integers(0, 4))), -1):
                        if v.lire(x, k, z) != 0:
                            break
                        v.pose(x, k, z, "vine[%s=true]" % ("north" if s > 0 else "south"))
    m = v.taches((L, 13), 0.30, 2.8)
    for x in range(L):
        for w in range(-5, 6):
            z = zc[x] + w
            if m[x, w + 6] and v.lire(x, 1, z) == 1 and g_de(v, x, 0, z) == "plein":
                bord = 0 < x < L - 1 and not (m[x - 1, w + 6] and m[x + 1, w + 6] and m[x, w + 5] and m[x, min(12, w + 7)])
                v.pose(x, 1, z, "d:couche_touffe[niveau=%d,sol=%s,plante=%s]" % (1 if bord else 2, "herbe" if alea.random() < 0.75 else "litiere", "herbe" if alea.random() < 0.7 else "fougere"))
    for X, w, h in ((365, 4, 12), (390, -4, 8), (431, -3, 8), (493, 4, 8), (534, 4, 12), (559, -4, 13), (586, 4, 8)):
        x, z = sur(X, w)
        v.pose(x, 0, z, "rooted_dirt"); v.pose(x, 1, z, "air")
        petit_arbre(v, x, 1, z, h)
    for X in (338, 402, 456, 538, 572):                              # lampadaires de la voie, un sur deux cassé
        x, z = sur(X, -6)
        v.pose(x, 1, z, BRUT); lampadaire(v, x, 2, z, 6, "south", casse=X in (402, 572))
    for x in (0, L - 1):
        v.entree(x, zc[x], "west" if not x else "east", 1, principale=not x)
    v.entree(x0 + 20, zc[x0] + 3, "east", -8, principale=False)
    v.notes["sol"] = "air"


# ------------------------------------------------------------------------------------------------ pont de pierre effondré
@batiment("vertigny_pont", "ruine", (50, 22, 24), niveau=2, zones=ZONE, cave=14, unique=True,
          note="pont de pierre de la rue du Pont : deux moignons, une pile debout, le reste est dans l'eau et fait un gué")
def vertigny_pont(v, alea, o):
    P, M = "stone_bricks", "mossy_stone_bricks"
    W, E = o.get("ouest", 17), o.get("est", 34)                       # rives (x locaux) : premier et dernier bloc d'eau
    m = v.taches((v.l, v.h + v.cave), 0.35, 3.0)
    e_ = lambda x, y: M if m[min(v.l - 1, max(0, x)), min(v.h + v.cave - 1, max(0, y + v.cave))] else P  # noqa: E731
    Z0, Z1 = 5, 18                                                   # le pont fait 14 de large, parapets compris

    def travee(x0, x1, casse):
        """Tablier de x0 à x1 ; casse : côté rompu, au bord irrégulier."""
        for z in range(Z0, Z1 + 1):
            r = int(round(1.6 * math.sin(z * 0.9) + 1.2 * math.sin(z * 2.1 + 1)))
            a, b = (x0, x1 + r) if casse == "e" else (x0 + r, x1)
            for x in range(a, b + 1):
                bord = x - a if casse == "o" else b - x
                v.pose(x, 0, z, "d:couche_pave[niveau=8]" if Z0 < z < Z1 else e_(x, 0))
                for k in range(1, 3 if bord < 2 else 4):
                    v.pose(x, -k, z, e_(x, -k))
                if z in (Z0, Z1) and bord > 1:
                    v.pose(x, 1, z, e_(x, 1))
    travee(6, W + 2, "e"); travee(E - 3, 43, "o")
    for x0, x1, s in ((6, W - 1, -1), (E + 1, 43, 1)):                 # culées pleines, jusqu'au lit
        for x in range(x0, x1 + 1):
            for z in range(Z0, Z1 + 1):
                for y in range(-13, -3):
                    v.pose(x, y, z, e_(x, y))
    for k in range(1, 6):                                            # naissance des arches
        for z in range(Z0, Z1 + 1):
            if k < 4:
                v.pose(W - 1 + k, -3 - (k + 1) // 2, z, avec("stone_brick_stairs", facing="west", half="top")); v.pose(E + 1 - k, -3 - (k + 1) // 2, z, avec("stone_brick_stairs", facing="east", half="top"))
    c = (W + E) // 2                                                 # la pile du milieu, encore debout, avec un morceau de tablier penché dessus
    for y in range(-13, -2):
        for x in range(c - 1, c + 2):
            for z in range(Z0 + 1, Z1):
                v.pose(x, y, z, e_(x, y))
    for z in range(Z0 + 2, Z1 - 1):
        for x in range(c - 3, c + 3):
            if alea.random() < 0.9:
                v.pose(x, -2 if x < c else -1, z, e_(x, 0)); v.pose(x, -1 if x < c else 0, z, "d:couche_pave[niveau=8]")
    # le gué : l'éboulis affleure
    for x in range(W - 1, E + 2):
        zz = 11 + 1.6 * math.sin(x * 0.45)
        for z in range(int(zz) - 2, int(zz) + 3):
            t = abs(z - zz)
            if c - 1 <= x <= c + 1 and Z0 < z < Z1:
                continue
            for y in range(-12, -4 if t < 1.9 else -6):
                if v.lire(x, y, z) == 0:
                    v.pose(x, y, z, e_(x, y) if alea.random() < 0.7 else "cobblestone" if alea.random() < 0.5 else "mossy_cobblestone")
    for s, x0 in ((1, W + 3), (-1, E - 4)):                           # éboulis qui montent aux deux moignons, en demi-marches
        for i in range(9):
            x = x0 + s * (i - 5) if False else x0 - s * i
            h2 = i + 1
            y = -5 + h2 // 2
            for z in range(9, 14):
                if x < 0 or not v.dedans(x, y, z):
                    continue
                for q in range(-12, y):
                    if v.lire(x, q, z) == 0:
                        v.pose(x, q, z, "cobblestone")
                for k in range(0, 4):
                    v.pose(x, y + k, z, "air") if y + k < 4 else None
                v.pose(x, y, z, "cobblestone_slab[type=bottom]") if h2 % 2 else v.pose(x, y - 1, z, e_(x, y))
    # contournement de la pile, au ras de l'eau
    for x in range(c - 3, c + 4):
        for z in range(Z1, Z1 + 3):
            for y in range(-12, -4):
                if v.lire(x, y, z) == 0:
                    v.pose(x, y, z, "mossy_cobblestone" if alea.random() < 0.4 else "cobblestone")
    for x in range(c - 4, c + 5):
        for z in range(13, Z1 + 1):
            if abs(x - c) > 1:
                for y in range(-12, -4):
                    if v.lire(x, y, z) == 0:
                        v.pose(x, y, z, "cobblestone")
    lampadaire(v, 8, 2, Z0, 5, "south"); lampadaire(v, 41, 2, Z1, 5, "north", casse=True)
    voiture(v, W - 3, 1, 15, "voiture_civile_5_rouge", "east", 0.4)
    poser(v, E + 5, 1, 7, "l:t2_valise", "south")
    lierre(v, ["north", "south"], 0.4, y0=-4, y1=1)
    v.entree(6, 11, "west", 1); v.entree(43, 11, "east", 1, principale=False)
    v.notes["sol"] = "air"


# ------------------------------------------------------------------------------------------------ géants des places
@batiment("vertigny_geant", "ruine", (44, 48, 44), niveau=2, zones=ZONE, cave=4, unique=True, variantes=3, note="arbre géant de la place : contreforts, racines qui soulèvent les pavés, houppier de grands chênes")
def vertigny_geant(v, alea, o):
    h, d = int(o.get("haut", 36)), int(o.get("d", 4))
    geant(v, 22, 22, 0, h, d, essence=o.get("essence", "figuier"), etages=((0.62, 5, 10, 5), (0.95, 3, 6, 5)), tour=int(o.get("tour", 0)))
    racines(v, 22, 22, 1, 8)
    v.entree(22, 30)
    v.notes["sol"] = "air"


# ------------------------------------------------------------------------------------------------ station de métro
@batiment("vertigny_metro", "public", (60, 14, 28), niveau=3, zones=ZONE, cave=16, unique=True,
          note="station de métro sous la place : deux bouches, salle des billets, objets trouvés, quai central ; rame arrêtée sur une voie, l'autre est noyée")
def vertigny_metro(v, alea, o):
    CAR, VERT, DAL = "d:carrelage_blanc", "d:carrelage_vert", "d:sol_technique"
    # caisson : quai (plancher -12), voies (fond -14), salle des billets (plancher -6)
    v.boite(1, -15, 3, 58, -6, 24, "stone_bricks"); v.boite(12, -6, 4, 47, -1, 22, "stone_bricks")
    v.vide(2, -13, 5, 57, -8, 22)
    v.boite(2, -13, 10, 57, -12, 17, "smooth_stone"); v.boite(2, -12, 10, 57, -12, 10, "yellow_terracotta"); v.boite(2, -12, 17, 57, -12, 17, "yellow_terracotta")
    for z in (4, 23):
        v.boite(2, -13, z, 57, -8, z, CAR); v.boite(2, -10, z, 57, -10, z, VERT)
    for x in range(2, 58):                                           # voûte
        v.pose(x, -8, 5, avec("d:beton_banche_escalier", facing="north", half="top")); v.pose(x, -8, 22, avec("d:beton_banche_escalier", facing="south", half="top"))
    v.boite(2, -13, 5, 57, -13, 9, "water"); v.boite(2, -14, 5, 57, -14, 9, "gravel"); v.boite(2, -14, 18, 57, -14, 22, "gravel")
    for x in range(2, 58):
        for z in (19, 21):
            v.pose(x, -13, z, "d:poutre_pente_rouille[bout=non,facing=east,pente=plate]") if alea.random() < 0.93 else None
        if x % 9 == 5:
            for z in (11, 16):
                v.boite(x, -11, z, x, -8, z, CAR); v.pose(x, -9, z, VERT)
        if x % 9 == 0:
            v.pose(x, -8, 13, "d:neon_plafonnier[facing=east]" if x % 27 == 0 else "d:neon_plafonnier_eteint[facing=east]")
    # la rame : trois voitures sur la voie sud, portes côté quai ; la dernière est prise sous l'éboulement
    for c, (a, b) in enumerate(((3, 18), (20, 35), (37, 52))):
        for x in range(a, b + 1):
            bout = x in (a, b)
            porte = (x - a) % 5 in (2, 3) and not bout
            v.pose(x, -13, 19, "d:tole_larmee_dalle[type=top]"); v.pose(x, -13, 20, "d:tole_larmee_dalle[type=top]"); v.pose(x, -13, 21, "d:tole_larmee_dalle[type=top]")
            for z in range(18, 22):
                v.pose(x, -12, z, "d:linoleum_gris" if 18 < z < 21 else "d:carlingue_grise")
                v.pose(x, -8, z, "d:carlingue_grise")
                for y in (-11, -10, -9):
                    v.pose(x, y, z, "air")
            for z in (18, 21):
                if z == 18 and porte:
                    v.pose(x, -9, z, "d:carlingue_grise")
                    continue
                v.pose(x, -11, z, "d:carlingue_grise"); v.pose(x, -10, z, "glass"); v.pose(x, -9, z, "d:carlingue_grise" if bout else "glass" if False else "d:carlingue_grise")
            if bout:
                for z in (19, 20):
                    v.pose(x, -11, z, "d:carlingue_grise") if z == 20 else None
                    v.pose(x, -10, z, "glass") if z == 20 else None
                    v.pose(x, -9, z, "d:carlingue_grise")
        for x in range(a + 1, b, 1):
            if (x - a) % 5 in (0, 1, 4) and alea.random() < 0.6 and (x - a) % 5 != 0:
                v.meuble(x, -11, 20, "siege_gare", "north")
        for x in (a - 1,):
            if c:
                for z in (19, 20):
                    v.pose(x, -12, z, "d:tole_larmee")
    for x in range(2, 58):
        for y in (-11, -10, -9, -8):
            if v.lire(x, y, 22) == 0:
                v.pose(x, y, 22, "air")
    # éboulements aux deux bouts : le tunnel est perdu
    for z in (7, 13, 20):
        tas(v, 57, -12, z, 5.5, 4.0, "stone", vegetal=0.2, garder=0); tas(v, 1, -12, z, 3.0, 4.0, "stone", vegetal=0.2, garder=0)
    # salle des billets
    v.vide(13, -5, 5, 46, -3, 21); v.boite(13, -6, 5, 46, -6, 21, "polished_andesite"); v.boite(13, -6, 18, 46, -6, 18, VERT); v.boite(12, -5, 4, 47, -3, 22, CAR) if False else None
    for z in (4, 22):
        v.boite(12, -5, z, 47, -3, z, CAR); v.boite(12, -4, z, 47, -4, z, VERT)
    for x in (12, 47):
        v.boite(x, -5, 4, x, -3, 22, CAR); v.boite(x, -4, 4, x, -4, 22, VERT)
    leg = {"b": "bureau_metal", "h": "chaise_bureau", "k": "l:t2_classeur_metal" if "t2_classeur_metal" in CONT else "l:t1_classeur_metal", "D": "distributeur_billets", "J": "l:t1_paquets_journaux", "B": "siege_gare", "C": "comptoir_accueil",
           "v": "l:t2_valise", "s": "l:t2_sacoche", "p": "plante_renversee", "r": "l:t3_sac_police", "V": "l:t2_vestiaire" if "t2_vestiaire" in CONT else "l:t1_vestiaire", "m": "l:t3_sac_secours", "t": "table_metal", "c": "chaise_metal", "P": "poubelle_bureau", "L": "lit_camp_militaire"}
    plan(v, 13, 5, -6, """
kb.b.#............#VV.V..Lm.....
.h.h.#............#.............
.....#............d..tc.........
CC.CC#............#.............
......######_#####.#############
..................J..DD..BB....P
..............................v.
................................
...s............................
""", leg, h=3, cloison=CAR)
    v.pose(18, -5, 8, "air"); v.pose(18, -4, 8, "air")
    from _scenes import archives
    archives(v, 19, -5, 5, 12, 4, "vetements", niveau=3, butin=6, desordre=2)
    # escaliers : deux vers le quai, deux vers la place
    escalier_droit(v, 19, 12, -12, -6, "east", "stone_brick_stairs", 3, "smooth_stone"); escalier_droit(v, 40, 15, -12, -6, "west", "stone_brick_stairs", 3, "smooth_stone")
    escalier_droit(v, 13, 17, -6, 0, "west", "stone_brick_stairs", 3, "stone_bricks"); escalier_droit(v, 46, 11, -6, 0, "east", "stone_brick_stairs", 3, "stone_bricks")
    for s, x0, zz in ((-1, 13, (15, 16, 17)), (1, 46, (11, 12, 13))):
        zs = sorted({z for i in range(8) for z in range(0, 28) if "stairs" in v.nom_de(x0 + s * min(i, 5), -5 + min(i, 5), z)})
        a, b = zs[0], zs[-1]
        for i in range(0, 8):
            x = x0 + s * i
            for y in range(-5 + min(i, 6), 4):
                for z in range(a, b + 1):
                    if "stairs" not in v.nom_de(x, y, z) and y > -5 + i:
                        v.pose(x, y, z, "air")
            for z in (a - 1, b + 1):
                for y in range(-6, 1):
                    v.pose(x, y, z, "stone_bricks" if y > -1 else CAR if y > -6 else "stone_bricks")
                if i < 6:
                    v.pose(x, 1, z, "stone_brick_wall")
        for z in range(a - 1, b + 2):                                # tête de bouche, côté opposé à la descente
            v.pose(x0 - s, 0, z, "stone_bricks"); v.pose(x0 - s, 1, z, "stone_brick_wall")
        lampadaire(v, x0 + s * 6, 1, a - 1, 5, "south" if s < 0 else "north", allume=s > 0)
        v.meuble(x0 - s, 2, b, "panneau_gare", "west" if s < 0 else "east") if False else None
        v.entree(x0 + s * 7, (a + b) // 2, "west" if s < 0 else "east", 1, principale=s < 0)
        for z in (a, b):                                              # lianes et eau qui goutte
            for y in range(-1, -4, -1):
                if v.lire(x0 - s, y, z) in (0, 1) and alea.random() < 0.6:
                    v.pose(x0 - s, y, z, "d:mousse_pendante")
    # la grande salle : piliers, portillons, kiosque à journaux, bancs, et un trou de lumière sous la place
    for x in (20, 28, 36, 44):
        v.boite(x, -5, 18, x, -3, 18, CAR); v.pose(x, -4, 18, VERT)
    for z in (12, 14, 18, 20):
        v.pose(17, -5, z, "light_gray_concrete"); v.pose(17, -4, z, "smooth_stone_slab[type=bottom]")
    v.boite(30, -5, 17, 34, -5, 17, "d:beton_peint_vert"); v.boite(30, -5, 18, 30, -5, 20, "d:beton_peint_vert"); v.boite(34, -5, 18, 34, -5, 19, "d:beton_peint_vert"); v.boite(30, -3, 17, 34, -3, 20, "d:tole_grise")
    v.boite(30, -4, 20, 30, -4, 20, "d:beton_peint_vert"); v.meuble(31, -5, 21, "rayonnage_boutique", "north") if False else None
    butin(v, [(31, -5, 18, "t1_paquets_journaux", "north"), (33, -5, 18, "t2_carton_renverse" if "t2_carton_renverse" in CONT else "t2_cartons_eventres", "west")])
    for x in (21, 22, 23, 24, 37, 38, 39):
        v.meuble(x, -5, 21, "siege_gare", "north")
    v.meuble(26, -5, 21, "poubelle_bureau", "north"); v.meuble(27, -5, 12, "plante_renversee", "south"); v.meuble(15, -5, 21, "distributeur_billets", "north"); v.meuble(16, -5, 21, "distributeur_billets", "north")
    for x in range(42, 45):
        for z in range(19, 22):
            for y in range(-2, 1):
                v.pose(x, y, z, "air")
    v.pose(42, -2, 19, "stone_bricks"); v.pose(44, 0, 21, "stone_bricks")
    tas(v, 43, -5, 20, 2.6, 1.5, "stone", vegetal=0.9, garder=1)
    for y in range(-5, 1):                                           # racines et lianes : on descend et l'on remonte par là
        if v.lire(43, y, 21) in (0, 1):
            v.pose(43, y, 21, "vine[south=true]")
    v.pose(45, -3, 20, "hanging_roots") if v.lire(45, -3, 20) in (0, 1) else None; v.pose(41, -3, 20, "hanging_roots") if v.lire(41, -3, 20) in (0, 1) else None
    v.entree(43, 22, "south", 1, principale=False)
    v.pose(30, -3, 14, "d:neon_plafonnier[facing=east]"); v.pose(20, -3, 19, "d:neon_plafonnier_eteint[facing=east]"); v.pose(41, -3, 19, "d:lampe_urgence") if "heraliz_decors:lampe_urgence" in B.DEFS else None
    # butin du quai et de la rame
    butin(v, [(8, -11, 19, "t2_valise", "north"), (27, -11, 19, "t2_malle", "east"), (31, -11, 19, "t3_sac_secours", "east"), (46, -11, 19, "t3_sac_police", "west"), (49, -11, 20, "t4_paquetage", "north"), (30, -11, 13, "t2_caisse_outils", "south"), (46, -11, 11, "t3_malle_balisage", "south")])
    semer(v, (4, 10, 52, 17), -12, ["siege_gare", "banc_parc_casse", "poubelle_bureau", "l:t1_paquets_journaux", "l:t1_sacs_poubelle", "papiers_au_sol", "l:t2_sacoche"], au_mur=False)
    v.notes["sol"] = "air"


# ------------------------------------------------------------------------------------------------ rue inondée
@batiment("vertigny_inondee", "ruine", (62, 16, 34), niveau=3, zones=ZONE, cave=6, unique=True,
          note="la rue basse, entre la place et l'île : la chaussée est sous un bloc d'eau, on marche dedans ; voitures échouées sur les trottoirs, murs de quai et escaliers vers la place")
def vertigny_inondee(v, alea, o):
    """y 0 : l'eau (66 dans le monde) ; chaussée à -1 ; trottoirs à 0 ; la place est à 4."""
    L = v.l
    axe = lambda x: 17.0 - 2.0 * math.sin(math.pi * x / 61) + 5.0 * (x / 61) ** 3  # noqa: E731
    fen = v.taches((v.p, L), 0.35, 3.0)
    for x in range(L):
        zc = axe(x)
        bout = min(x, L - 1 - x)
        monte = max(0, 10 - bout)                                    # demi-blocs au-dessus de la chaussée, aux deux bouts
        for z in range(v.p):
            w = z + 0.5 - zc
            if abs(w) > 6.6:
                continue
            tr = abs(w) > 3.6
            h2 = monte if not tr else max(2, monte)                   # hauteur du dessus, en demi-blocs, à partir du dessus de la chaussée noyée (0 = y -1 plein)
            y = -1 + h2 // 2
            for q in range(-5, y):
                v.pose(x, q, z, "stone")
            v.pose(x, y, z, ("d:couche_trottoir[niveau=8]" if not fen[z, x] else "d:trottoir_envahi") if tr else (FENTE if fen[z, x] else ROUTE))
            k0 = y + 1
            if h2 % 2:
                v.pose(x, y + 1, z, "d:couche_%s[niveau=4]" % ("trottoir" if tr else "asphalte_use")); k0 = y + 2
            for q in range(k0, 8):
                v.pose(x, q, z, "water" if q <= 0 and h2 < 2 else "air")
            if h2 < 1 and alea.random() < 0.10:
                v.pose(x, 0, z, "seagrass")
            if h2 < 1 and abs(w) > 1.5 and alea.random() < 0.06:
                v.pose(x, 1, z, "lily_pad")
        # mur de soutènement vers la place, au sud
        zm = int(math.ceil(zc + 6.6))
        if bout > 7:
            for z in range(zm, min(v.p, zm + 2)):
                for q in range(-5, 5):
                    v.pose(x, q, z, "mossy_stone_bricks" if fen[(q * 3) % v.p, x] else "stone_bricks")
            if not (18 <= x <= 21 or 43 <= x <= 46):
                v.pose(x, 5, zm, "d:balustrade_fer") if alea.random() < 0.85 else None
    # deux escaliers vers la place
    for x0 in (18, 43):
        zc = axe(x0 + 2)
        z1 = int(math.ceil(zc + 6.6)) + 1
        for i in range(4):
            for x in range(x0, x0 + 4):
                z = z1 - 3 + i
                for q in range(-5, i + 1):
                    v.pose(x, q, z, "stone_bricks")
                v.pose(x, i + 1, z, "stone_brick_stairs[facing=south,half=bottom]")
                for q in range(i + 2, 9):
                    v.pose(x, q, z, "air")
        for x in range(x0, x0 + 4):
            for q in range(5, 9):
                v.pose(x, q, z1 + 1, "air")
    # ce que l'eau a laissé
    for x, w, n, f in ((15, -1, "voiture_civile_5_bleue", "east"), (28, 1, "voiture_civile_1_verte", "west"), (37, -1, "voiture_civile_1_rouge", "west"), (50, -1, "camionnette_jaune", "west")):
        z = int(round(axe(x) + 4.3 * w))
        for a in range(-4, 5):                                       # rien ne pousse sous une voiture
            for b in range(-3, 4):
                if v.dedans(x + a, 1, z + b) and v.nom_de(x + a, 1, z + b).endswith("lily_pad"):
                    v.pose(x + a, 1, z + b, "air")
        voiture(v, x, 1, z, n, f, 0.6)
    for x, s in ((11, -1), (23, 1), (35, -1), (48, 1)):
        zc = axe(x)
        z = int(round(zc + s * 5.6))
        if v.lire(x, 1, z) < 2:
            lampadaire(v, x, 1, z, 6, "south" if s < 0 else "north", casse=x in (23,))
    for x, w, n, f in ((32, -1, "t4_paquetage", "south"), (23, 1, "t3_sac_police", "north"), (46, 1, "t2_malle", "north"), (17, 1, "t2_caisse_outils", "north")):
        z = int(round(axe(x) + 5.2 * w))
        for dz in (0, 1, -1):
            if v.lire(x, 1, z + dz) < 2 and "trottoir" in v.nom_de(x, 0, z + dz):
                v.conteneur(x, 1, z + dz, n, f)
                break
    v.entree(0, 17, "west", 5); v.entree(L - 1, 21, "east", 5, principale=False)
    v.notes["sol"] = "air"
