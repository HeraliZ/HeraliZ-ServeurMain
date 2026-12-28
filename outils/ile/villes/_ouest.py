"""Aides communes de Marbois et de Belcourt : hauteur des planchers face à la rue, bords de cour irréguliers, bosquets."""
import random

import numpy as np
from scipy import ndimage as nd

import _urbain as U


def hauteurs(v, pente=.38, bas=.45, haut=.9):
    """Donne à chaque maison un plancher accordé à SA rue : au ras du trottoir quand elle le touche, puis au plus `pente` bloc de montée ou de descente par bloc de recul.
    Les annexes suivent le terrain, sans s'écarter de plus de 2 blocs du plancher de leur maison. Une hauteur déjà imposée est gardée."""
    voie = np.isin(v.zv, (1, 2, 3))
    d, (jj, ii) = nd.distance_transform_edt(~voie, return_indices=True)
    for b in v.b:
        if b["opts"].get("y") is not None:
            continue
        f = U.fiche(b["nom"], b["graine"], b["q"], {k: o for k, o in b["opts"].items() if k not in ("chevauche", "route", "y")})
        if f.sol:
            continue
        i, j = b["x"] - v.x0, b["z"] - v.z0
        sol = v.sol[max(0, j):j + b["p"], max(0, i):i + b["l"]]
        m = float(np.median(sol))
        if b.get("parent") is not None:
            p = v.b[b["parent"]]
            loin = max(0, max(p["x"] - b["x"] - b["l"], b["x"] - p["x"] - p["l"], p["z"] - b["z"] - b["p"], b["z"] - p["z"] - p["p"]))
            e = 1.5 + .4 * loin                                          # plus l'annexe est loin de la maison, plus elle suit le terrain
            for x, z, face, pr in f.entrees[:1]:
                dx, dz = {"south": (0, 1), "north": (0, -1), "west": (-1, 0), "east": (1, 0)}[face]
                q, r = min(v.H - 1, max(0, j + int(z) + 2 * dz)), min(v.W - 1, max(0, i + int(x) + 2 * dx))
                m = .4 * m + .6 * float(v.sol[q, r])                     # surtout la hauteur du sol devant la porte
            y = min(max(m, p["_marche"] - e), p["_marche"] + e)
        else:
            e = [q for q in f.entrees if q[3]] or f.entrees or [(b["l"] // 2, b["p"] // 2, U.FACES[b["q"]], True)]
            l = []
            for x, z, face, _ in e:                                      # la rue droit devant la porte, sinon la plus proche
                a, c = min(v.H - 1, max(0, j + int(z))), min(v.W - 1, max(0, i + int(x)))
                dx, dz = {"south": (0, 1), "north": (0, -1), "west": (-1, 0), "east": (1, 0)}[face]
                for k in range(0, 22):
                    p, q = a + dz * k, c + dx * k
                    if 0 <= p < v.H and 0 <= q < v.W and voie[p, q]:
                        l.append((float(k), float(v.top[p, q])))
                        break
            if not l:
                for x, z, face, _ in e:
                    a, c = min(v.H - 1, max(0, j + int(z))), min(v.W - 1, max(0, i + int(x)))
                    if d[a, c] < 40:
                        l.append((float(d[a, c]), float(v.top[jj[a, c], ii[a, c]])))
            if not l:
                y = m
            else:
                k, r = min(l)
                k = max(0.0, k - 1)
                y = min(max(m, r - bas - pente * k), r + haut + pente * k) if k > (4.5 if b["style"] in ("mitoyen", "centre") else 1.5) else r
            if b["nom"].startswith("ancien_") and (not l or min(l)[0] > 2.5):   # un ancien bâtiment n'est jamais en contrebas du sol devant sa porte : on n'y descend pas une marche
                x, z, face, _ = e[0]
                dx, dz = {"south": (0, 1), "north": (0, -1), "west": (-1, 0), "east": (1, 0)}[face]
                g = max(float(v.sol[min(v.H - 1, max(0, j + int(z) + dz * k)), min(v.W - 1, max(0, i + int(x) + dx * k))]) for k in (2, 3))
                y = max(y, float(np.ceil(g - .25)) - .3)
        b["_marche"] = float(np.floor(y + .3))
        b["opts"]["y"] = int(np.floor(y + .3)) - 1


def garages_accessibles(v, J):
    """Un garage a sa rue devant lui, à une pente de voiture : sinon il disparaît (après hauteurs)."""
    voie = np.isin(v.zv, (1, 2, 3))

    def refuse(b):
        if b.get("parent") is None or "garage" not in b["nom"] or b["opts"].get("y") is None:
            return False
        f = U.fiche(b["nom"], b["graine"], b["q"], {k: o for k, o in b["opts"].items() if k not in ("chevauche", "route", "y")})
        x, z, face, _ = sorted(f.entrees or [(b["l"] // 2, b["p"] // 2, U.FACES[b["q"]], True)], key=lambda e: not e[3])[0]
        a, c = b["z"] - v.z0 + int(z), b["x"] - v.x0 + int(x)
        dx, dz = {"south": (0, 1), "north": (0, -1), "west": (-1, 0), "east": (1, 0)}[face]
        for k in range(0, 14):
            p, q = a + dz * k, c + dx * k
            if 0 <= p < v.H and 0 <= q < v.W and voie[p, q]:
                return abs(float(v.top[p, q]) - b["opts"]["y"] - 1) > 1.2 + .28 * k
        return False
    return J.retirer(v, refuse)


def cours_en_pente(v, seuil=.45):
    """Une cour pavée ou dallée sur une forte pente devient un éboulis de cubes : là où le terrain grimpe, le sol naturel (herbe ou neige) reprend sa place. À appeler après J.tout_amenager. Rend le nombre de cases."""
    durs = [U.SOL[k] for k in ("dalles", "paves", "beton", "asphalte", "pave_rond", "pierre", "planches", "neuf")]
    g = np.hypot(*np.gradient(nd.gaussian_filter(v.sol.astype(np.float32), 1.2)))
    raide = nd.binary_opening(g > seuil, np.ones((3, 3), bool))
    raide = nd.binary_dilation(raide, iterations=1)
    voie = nd.distance_transform_edt(v.zv == 0)
    m = raide & np.isin(v.des.sol, durs) & (v.zv == 0) & (v.pris == 0) & (voie > 2.5)
    for p in v.places:                                                   # les places publiques, elles, sont nivelées
        m &= ~p["m"]
    v.des.sol[m] = 0
    return int(m.sum())


def adoucir(v, codes=("terre",), portee=5, graine=3):
    """Bords irréguliers aux cours de terre (jamais un rectangle net) : l'herbe y rentre par langues."""
    b = nd.gaussian_filter(np.random.default_rng(graine).normal(size=(v.H, v.W)), 1.6)
    b /= b.std()
    s = v.des.sol
    m = np.isin(s, [U.SOL[k] for k in codes])
    d = nd.distance_transform_edt(m | (v.zv > 0) | (v.pris > 0))
    s[m & (d + b * portee * .45 < portee * .62)] = U.SOL["pelouse"]


def bosquets(v, J, famille, pas=9, seuil=.1, graine=5, marge=6, taille=(4.2, 1.6), mer=6, zmin=-9999):
    """Petits bois entre les maisons : là où il n'y a ni parcelle, ni rue, ni place, par taches (jamais plus d'un arbre tous les `pas` blocs). famille : [(nom, part)]."""
    b = nd.gaussian_filter(np.random.default_rng(graine).normal(size=(v.H, v.W)), 13)
    b /= b.std()
    zz, xx = np.mgrid[0:v.H, 0:v.W]
    dedans = (np.hypot(xx + v.x0 - v.zone["x"], zz + v.z0 - v.zone["z"]) < v.zone["r"] + 24) & (zz + v.z0 > zmin)
    libre = (v.lot == 0) & (v.zv == 0) & (v.D > 4) & (v.noneau > mer) & (v.reserve == 0) & v.des.libre & dedans & (b > seuil) & (nd.distance_transform_edt(v.pris == 0) > marge)
    a = random.Random(graine)
    fam = [f for f, n in famille for _ in range(n)]
    l = [(int(j), int(i)) for j, i in np.argwhere(libre)]
    a.shuffle(l)
    pris, n = {}, 0
    F = U.formes()
    for j, i in l:
        c = (j // pas, i // pas)
        if any((j - p) ** 2 + (i - q) ** 2 < pas * pas for dj in (-1, 0, 1) for di in (-1, 0, 1) for p, q in pris.get((c[0] + dj, c[1] + di), ())):
            continue
        f = a.choice(fam)
        k = min(len(F[f]) - 2 if f in F else 9, max(1, int(a.gauss(taille[0] + taille[1] * min(2, b[j, i]), 1.6))))
        if J.arbre(v, i + v.x0, j + v.z0, f, k, 5):
            pris.setdefault(c, []).append((j, i))
            n += 1
    return n


# ------------------------------------------------------------------------------------------------ une allée jusqu'à chaque porte
SOLS_ALLEE = ("gravier", "dalles", "paves", "beton", "asphalte", "planches", "pave_rond", "pierre", "dalle_sable")


def allees(v, mats=("gravier", "dalles", "gravier"), styles=None, portee=70, graine=4):
    """Trace un chemin de deux cases de large entre chaque porte principale et la rue la plus proche, là où il n'y en a pas encore ; il contourne maisons, arbres et meubles, et ouvre les clôtures."""
    import heapq
    al, n = random.Random(graine), 0
    dur = np.isin(v.des.sol, [U.SOL[k] for k in SOLS_ALLEE])
    voie = np.isin(v.zv, (1, 2, 3, 7))
    engin = np.zeros((v.H, v.W), bool)                                   # voitures : on les contourne ; le reste (fleurs, arbre, banc) s'enlève
    for e in v.des.obj:
        if e[0] in ("voiture", "passerelle"):
            a, c = int(e[2]) - v.z0, int(e[1]) - v.x0
            engin[max(0, a - 3):a + 4, max(0, c - 3):c + 4] = True
    oter = set()
    for b in v.b:
        if b.get("parent") is not None or (styles and b["style"] not in styles):
            continue
        f = U.fiche(b["nom"], b["graine"], b["q"], {k: o for k, o in b["opts"].items() if k not in ("chevauche", "route", "y")})
        mat = al.choice(mats)
        dist = lambda e: float(v.D[min(v.H - 1, max(0, b["z"] - v.z0 + int(e[1]))), min(v.W - 1, max(0, b["x"] - v.x0 + int(e[0])))])  # noqa: E731, B023
        for ex, ez, face, pr in sorted((e for e in f.entrees if e[3]), key=dist)[:1]:
            dx, dz = {"south": (0, 1), "north": (0, -1), "west": (-1, 0), "east": (1, 0)}[face]
            x, z = b["x"] - v.x0 + int(ex), b["z"] - v.z0 + int(ez)
            k = 0
            while 0 <= x < v.W and 0 <= z < v.H and v.pris[z, x] == b["n"] + 1 and k < 12:
                x, z, k = x + dx, z + dz, k + 1
            if not (2 <= x < v.W - 2 and 2 <= z < v.H - 2) or voie[z, x]:
                continue
            vu, tas, but, d0 = {(z, x): None}, [(0.0, z, x, dz, dx)], None, {(z, x): 0.0}
            while tas:
                c, j, i, pj, pi = heapq.heappop(tas)
                if voie[j, i]:
                    but = (j, i)
                    break
                if c > d0.get((j, i), 1e9) or c > portee * 2:
                    continue
                for a, e in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    p, q = j + a, i + e
                    if not (1 <= p < v.H - 1 and 1 <= q < v.W - 1) or (v.pris[p, q] and not voie[p, q]) or v.eau[p, q] or v.zv[p, q] == 5:
                        continue
                    if engin[p, q] and not dur[p, q] and not voie[p, q]:
                        continue
                    w = c + (0.35 if dur[p, q] else 1.0) + (3.0 if not v.des.libre[p, q] and not dur[p, q] and not voie[p, q] else 0.0) + (0.0 if (a, e) == (pj, pi) else 1.6) + (0.8 if v.des.cloture[p, q] else 0) + 1.2 * max(0.0, abs(float(v.sol[p, q] - v.sol[j, i])) - .3)
                    if w < d0.get((p, q), 1e9):
                        d0[p, q] = w
                        vu[p, q] = (j, i)
                        heapq.heappush(tas, (w, p, q, a, e))
            if but is None:
                continue
            c, l = but, []
            while c is not None:
                l.append(c)
                c = vu[c]
            if sum(not dur[j, i] and not voie[j, i] for j, i in l) < 2 or len(l) > 14 + 2.6 * float(v.D[z, x]):
                continue
            for k, (j, i) in enumerate(l):
                s, t = l[min(k + 1, len(l) - 1)], l[max(k - 1, 0)]
                lat = (0, 1) if abs(s[0] - t[0]) >= abs(s[1] - t[1]) else (1, 0)
                for p, q in ((j, i), (j + lat[0], i + lat[1])):
                    if voie[p, q] or v.pris[p, q] or v.eau[p, q] or (engin[p, q] and not dur[p, q]):
                        continue
                    if not v.des.libre[p, q] and not dur[p, q]:
                        oter.add((q + v.x0, p + v.z0))
                    if not dur[p, q]:
                        v.des.sol[p, q] = U.SOL[mat]
                    v.des.cloture[p, q] = 0
                    v.des.libre[p, q] = False
            n += 1
    v.des.obj = [e for e in v.des.obj if (int(e[1]), int(e[2])) not in oter or e[0] == "sol"]
    return n


# ------------------------------------------------------------------------------------------------ un détail unique par maison
# (nom, largeur, profondeur, objets [type, i, j, nom, face]) : i vers la droite de la façade, j vers la rue ; types : m prop, c conteneur, b pile de blocs, s sol (matière), v véhicule
SCENES = [
    ("tente au fond du jardin", 5, 4, [("m", 0, 2, "tente_igloo", "south"), ("c", 3, 1, "t2_sac_randonnee", "west"), ("b", 3, 3, "campfire[lit=false]"), ("b", 4, 2, "spruce_log[axis=x]")]),
    ("feu de camp et trois sièges", 5, 5, [("b", 2, 2, "campfire[lit=false]"), ("m", 2, 0, "chaise_bois", "south"), ("m", 0, 2, "fauteuil_use", "east"), ("m", 4, 2, "chaise_bois_renversee", "west"), ("c", 3, 4, "t1_caisses_biere", "north")]),
    ("voiture sur cales", 5, 7, [("v", 2, 3, "vehicules_voiture_civile_1_orange", "south"), ("c", 0, 1, "t1_pneus", "east"), ("c", 4, 5, "t2_caisse_outils", "west")]),
    ("départ en catastrophe", 5, 3, [("c", 0, 1, "t2_valises_anciennes", "south"), ("c", 2, 1, "t1_valise_ouverte", "south"), ("c", 3, 2, "t1_tas_vetements", "south"), ("c", 4, 0, "t1_poussette", "south")]),
    ("tombe creusée au pied d'un arbre", 3, 4, [("s", 1, 1, "terre"), ("s", 1, 2, "terre"), ("s", 1, 3, "terre"), ("b", 1, 0, "spruce_fence|spruce_fence"), ("b", 0, 3, "poppy"), ("b", 2, 2, "oxeye_daisy")]),
    ("poste de guet en sacs de sable", 5, 3, [("m", 0, 0, "sacs_sable", "south"), ("m", 1, 0, "sacs_sable", "south"), ("m", 2, 0, "sacs_sable", "south"), ("m", 4, 1, "sacs_sable", "east"), ("c", 1, 1, "munitions2_loot_munitions_3", "south"), ("m", 2, 2, "chaise_bois", "north")]),
    ("panier de basket", 3, 5, [("b", 1, 0, "d:poteau_basket|d:poteau_basket|d:poteau_basket"), ("s", 0, 2, "beton"), ("s", 1, 2, "beton"), ("s", 2, 2, "beton"), ("s", 0, 3, "beton"), ("s", 1, 3, "beton"), ("s", 2, 3, "beton"), ("s", 0, 1, "beton"), ("s", 1, 1, "beton"), ("s", 2, 1, "beton")]),
    ("barque retournée", 4, 3, [("m", 1, 1, "barque_buche", "south"), ("c", 3, 0, "t2_caisse_peche", "south")]),
    ("billot, hache et bois fendu", 4, 3, [("b", 1, 1, "spruce_log[axis=y]"), ("b", 3, 0, "spruce_log[axis=z]|spruce_log[axis=z]"), ("b", 3, 1, "spruce_log[axis=z]|spruce_log[axis=z]"), ("b", 3, 2, "spruce_log[axis=z]"), ("c", 0, 2, "t2_outils_jardin", "east")]),
    ("goûter abandonné", 5, 4, [("m", 1, 2, "table_scellee", "south"), ("m", 4, 1, "parasol", "south"), ("c", 0, 3, "t2_glaciere", "south")]),
    ("moteur sorti au palan", 4, 4, [("m", 1, 1, "moteur_diesel", "south"), ("c", 3, 2, "t2_servante", "west"), ("c", 0, 3, "t1_pneus", "south"), ("c", 0, 0, "t1_jerricans", "east")]),
    ("matelas au clair de lune", 4, 3, [("m", 0, 2, "matelas_brule", "south"), ("c", 2, 1, "t1_grand_cabas", "south"), ("b", 3, 0, "campfire[lit=false]")]),
    ("citerne d'eau de pluie", 3, 3, [("m", 0, 2, "cuve_inox", "south"), ("c", 2, 2, "t2_seau", "south")]),
    ("antenne bricolée", 3, 3, [("m", 1, 1, "antenne_mobile", "south"), ("c", 2, 2, "t4_poste_radio", "south")]),
    ("clapiers et mangeoire", 4, 3, [("c", 0, 0, "t2_clapier", "south"), ("c", 3, 1, "t2_sacs_grain", "south"), ("b", 0, 2, "hay_block")]),
    ("ruches", 5, 3, [("c", 0, 1, "t2_ruche", "south"), ("c", 2, 1, "t2_ruche", "south"), ("c", 4, 1, "t2_ruche", "south")]),
    ("moto couchée", 4, 3, [("v", 1, 1, "vehicules_moto", "east"), ("c", 3, 2, "t3_topcase_moto", "south")]),
    ("terrasse de fortune sur palettes", 4, 3, [("s", 0, 0, "planches"), ("s", 1, 0, "planches"), ("s", 2, 0, "planches"), ("s", 3, 0, "planches"), ("s", 0, 1, "planches"), ("s", 1, 1, "planches"), ("s", 2, 1, "planches"), ("s", 3, 1, "planches"),
                                                ("m", 0, 1, "canape_use", "south"), ("m", 3, 1, "fauteuil_use", "west"), ("c", 2, 2, "t1_caisses_biere", "south")]),
    ("poupées alignées", 4, 3, [("m", 0, 1, "balancoire", "south"), ("c", 3, 2, "t1_coffre_jouets", "west")]),
    ("toboggan et bac à sable", 5, 5, [("m", 0, 3, "toboggan", "south"), ("s", 2, 2, "sable"), ("s", 3, 2, "sable"), ("s", 2, 3, "sable"), ("s", 3, 3, "sable"), ("s", 4, 3, "sable"), ("c", 4, 1, "t1_coffre_jouets", "south")]),
    ("fauteuil roulant devant la porte", 3, 2, [("m", 1, 1, "fauteuil_roulant", "south"), ("c", 2, 0, "t2_trousse_secours", "south")]),
    ("camionnette de déménagement", 5, 8, [("v", 2, 3, "vehicules_camionnette_jaune", "south"), ("c", 0, 7, "t1_cartons_demenagement", "south"), ("m", 3, 7, "meuble_tele", "south")]),
    ("voiture de police garée de travers", 7, 5, [("v", 3, 2, "vehicules_voiture_de_police", "east"), ("c", 6, 4, "t3_caisse_police", "south")]),
    ("séchoir à linge oublié", 4, 3, [("m", 0, 1, "corde_linge", "south"), ("c", 3, 2, "t1_panier_linge", "south")]),
    ("barricade de meubles", 5, 2, [("m", 0, 1, "armoire_renversee", "south"), ("m", 2, 1, "table_renversee", "south"), ("c", 4, 1, "t2_malle", "south")]),
    ("générateur et câbles", 4, 3, [("c", 0, 1, "t5_groupe_electrogene", "south"), ("m", 2, 1, "cables_au_sol", "south"), ("m", 3, 2, "touret_cable", "south")]),
    ("cabine d'essayage improvisée : portant et miroir", 4, 2, [("m", 0, 1, "portant_vetements", "south"), ("c", 3, 1, "t2_boites_chaussures", "south")]),
    ("étal de légumes au portail", 4, 2, [("m", 0, 1, "etal_bois", "south"), ("c", 2, 1, "t1_cagettes_marche", "south"), ("c", 3, 0, "t2_caisses_pommes", "south")]),
    ("réfrigérateurs entassés", 4, 3, [("m", 0, 2, "refrigerateur_tombe", "south"), ("c", 2, 1, "nourriture1_refrigerateur_ouvert", "south"), ("c", 3, 1, "t1_mini_frigo", "south")]),
    ("lit sorti dehors", 4, 4, [("m", 0, 2, "lit_defait", "south"), ("c", 3, 1, "t1_table_chevet_lampe", "south"), ("m", 3, 3, "lampadaire_salon", "south")]),
    ("bibliothèque vidée par la fenêtre", 5, 3, [("c", 0, 2, "t1_bibliotheque_renversee", "south"), ("m", 1, 1, "papiers_au_sol", "south"), ("m", 2, 2, "papiers_au_sol", "east"), ("m", 3, 0, "papiers_au_sol", "west"), ("c", 4, 1, "t1_cartons_eventres", "south")]),
    ("chasseur : trophées et pièges", 4, 3, [("c", 0, 1, "t3_ratelier_chasse", "south"), ("c", 2, 1, "t3_caisse_pieges", "south"), ("b", 3, 2, "campfire[lit=false]")]),
    ("voiture brûlée", 5, 6, [("v", 2, 2, "u:epave_brulee", "south"), ("b", 0, 4, "d:tas_fer[taille=petit]"), ("c", 4, 1, "t1_pneus", "west")]),
    ("brancard et sacs", 4, 3, [("c", 0, 1, "t3_brancard", "south"), ("c", 3, 2, "t3_sac_secours", "south"), ("m", 2, 2, "chariot_linge", "south")]),
    ("caddies en cercle", 5, 4, [("c", 0, 1, "t1_chariot_courses", "east"), ("c", 2, 0, "nourriture1_chariot_courses", "south"), ("c", 4, 1, "t1_caddie_renverse", "west"), ("b", 2, 2, "campfire[lit=false]")]),
    ("vieux poêle et marmites", 3, 2, [("c", 0, 1, "t2_cuisiniere_bois", "south"), ("c", 2, 1, "t4_norvegiens_cuisine", "south")]),
    ("cabane d'enfant en cartons", 4, 3, [("b", 0, 1, "c:cabane_carton"), ("c", 2, 1, "t1_cartons_ecrases", "south"), ("c", 3, 2, "t1_cartable", "south")]),
    ("bidons et entonnoir : réserve d'essence", 4, 2, [("c", 0, 1, "t3_jerricans_essence", "south"), ("c", 2, 1, "t1_fut_brule", "south"), ("c", 3, 1, "t1_jerricans", "south")]),
    ("tapis et banquettes au soleil", 4, 4, [("m", 0, 3, "tapis_salon", "south"), ("m", 3, 2, "chaise_bois", "west"), ("c", 3, 0, "t2_panier", "south")]),
    ("atelier vélo", 4, 3, [("m", 0, 1, "velo_abandonne", "south"), ("c", 3, 1, "t2_etabli", "west"), ("m", 0, 2, "velo_abandonne", "north")]),
    ("piano de fortune : bureau dehors", 4, 3, [("c", 0, 1, "t1_bureau_renverse", "south"), ("m", 3, 1, "chaise_bureau_renversee", "south"), ("m", 2, 2, "papiers_au_sol", "south")]),
    ("largage raté : caisse ouverte", 4, 3, [("c", 0, 1, "t4_caisse_filet", "south"), ("c", 2, 1, "t3_caisses_militaires_renversees", "south")]),
    ("congélateur branché sur batterie", 4, 2, [("c", 0, 1, "t2_congelateur_coffre", "south"), ("m", 2, 1, "cables_au_sol", "south"), ("c", 3, 1, "t1_jerricans", "south")]),
    ("coin pêche : cannes et casiers", 4, 2, [("c", 0, 1, "t2_caisse_peche", "south"), ("c", 1, 1, "t2_casier_peche", "south"), ("m", 2, 1, "filet_peche", "south")]),
]
HIVER = [
    ("motoneige en panne", 4, 4, [("m", 1, 2, "motoneige", "south"), ("c", 3, 1, "t2_caisse_outils", "west")]),
    ("traîneau chargé", 4, 3, [("m", 0, 1, "traineau", "south"), ("c", 3, 1, "t4_paquetage", "west"), ("m", 3, 2, "skis_croises", "south")]),
    ("famille de bonshommes de neige", 4, 2, [("b", 0, 1, "snow_block|snow_block|carved_pumpkin[facing=south]"), ("b", 2, 0, "snow_block|snow_block|carved_pumpkin[facing=south]"), ("b", 3, 1, "snow_block|carved_pumpkin[facing=south]")]),
    ("igloo commencé", 5, 5, [("b", 1, 0, "snow_block|snow_block"), ("b", 2, 0, "snow_block|snow_block"), ("b", 3, 0, "snow_block|snow_block"), ("b", 0, 1, "snow_block|snow_block"), ("b", 0, 2, "snow_block"), ("b", 4, 1, "snow_block|snow_block"), ("b", 4, 2, "snow_block|snow_block"),
                             ("b", 4, 3, "snow_block"), ("b", 1, 4, "snow_block"), ("c", 2, 2, "t2_materiel_camping", "south")]),
    ("mur de neige de tranchée", 6, 2, [("b", 0, 0, "snow_block|snow_block"), ("b", 1, 0, "snow_block"), ("b", 2, 0, "snow_block|snow_block"), ("b", 3, 0, "snow_block"), ("b", 4, 0, "snow_block|snow_block"), ("c", 2, 1, "munitions3_loot_munitions_4", "north")]),
    ("luges et anoraks", 4, 2, [("m", 0, 1, "traineau", "south"), ("c", 3, 1, "t1_vestiaire", "south")]),
]


def details(v, J, decal=0, hiver=False, styles=("chalet", "pavillon", "maison", "village", "neige")):
    """Donne à chaque maison une petite scène qu'aucune autre maison de la ville n'a (les listes se prolongent d'une ville à l'autre par `decal`). Rend {numéro de maison: nom de la scène}."""
    import blocs as B
    from volume import CONT
    l = (HIVER + SCENES) if hiver else SCENES
    ete = ("poppy", "oxeye_daisy")
    faits, k = {}, decal
    reste = [l[(k + i) % len(l)] for i in range(len(l))]
    for b in v.b:
        if b.get("parent") is not None or b["style"] not in styles or not reste:
            continue
        lo, al = U.Lot(v, b), J.seme(v, b, "detail")
        w, p = lo.w, lo.p
        for s in list(reste):
            nom, L, P, objets = s
            c = lo.chercher(L, P, -9, w + 8, -p - 13, 9, 0, note=lambda i, j: (0 if j > -2 else 3) + abs(i + L / 2 - w / 2) * .1 + al.random() * 4)
            if not c:
                continue
            for t, i, j, n, *f in objets:
                f = f[0] if f else "south"
                if hiver and (n in ete):
                    continue
                if t == "m":
                    if "heraliz_decors:" + n not in B.DEFS:
                        continue
                    lo.objet("m", c[0] + i, c[1] + j, n, f)
                elif t == "c":
                    if n in CONT:
                        lo.objet("c", c[0] + i, c[1] + j, n, f)
                elif t == "b":
                    lo.objet("b", c[0] + i, c[1] + j, n)
                elif t == "s":
                    lo.sol(c[0] + i, c[1] + j, c[0] + i, c[1] + j, n)
                elif t == "v":
                    lo.objet("voiture", c[0] + i, c[1] + j, n, f)
            lo.prendre(c[0], c[1], c[0] + L - 1, c[1] + P - 1)
            faits[b["n"]] = nom
            reste.remove(s)
            break
    return faits


def sans_rouge(v):
    """Le propriétaire n'aime pas les maisons toutes rouges : on prend une autre variante du même bâtiment quand son mur dominant est rouge."""
    n = 0
    for b in v.b:
        if "rouge" not in b["sig"][1]:
            continue
        for g in sorted(range(6), key=lambda g: sum(U.signature(b["nom"], g)[1] == w["sig"][1] for w in v.b if abs(w["x"] - b["x"]) + abs(w["z"] - b["z"]) < 70)):
            s = U.signature(b["nom"], g)
            if "rouge" not in s[1]:
                b["graine"], b["sig"] = g, s
                n += 1
                break
    return n


TAILLES = {"heraliz_decors:couche_trottoir": "stone_brick_stairs", "heraliz_decors:couche_beton": "stone_brick_stairs", "minecraft:stone_bricks": "stone_brick_stairs", "heraliz_decors:couche_pave": "cobblestone_stairs",
           "minecraft:cobblestone": "cobblestone_stairs", "minecraft:spruce_planks": "spruce_stairs"}


def marches(T, pts):
    """De vraies marches : là où un sol dur posé par la ville (dalles, pavés, béton, planches) saute d'environ un bloc d'une case à l'autre, le bord du haut est taillé en escalier, avec ses angles,
    au lieu d'un cube à enjamber. À appeler sur ce que rend U.amenager. Rend (points, nombre de marches)."""
    import blocs as B
    p = np.asarray(pts, np.int64).reshape(-1, 4)
    if not len(p):
        return p, 0
    base = np.array([B.NOMS[i].split("[")[0] if B.NOMS[i] else "" for i in range(len(B.NOMS))])
    nom = base[p[:, 3]]
    x0, z0, x1, z1 = int(p[:, 0].min()) - 2, int(p[:, 2].min()) - 2, int(p[:, 0].max()) + 3, int(p[:, 2].max()) + 3
    c = (slice(z0 + U.O, z1 + U.O), slice(x0 + U.O, x1 + U.O))
    h, n, occ = T["h"][c], T["n"][c], T["occupe"][c]
    jj, ii = p[:, 2] - z0, p[:, 0] - x0
    haut = p[:, 1] - h[jj, ii]                                           # 0 : le bloc du sol ; 1 et plus : au-dessus
    dur, pris = np.full(h.shape, "", "U40"), np.zeros(h.shape, bool)
    couche = np.char.startswith(nom.astype(str), "heraliz_decors:couche_")
    k = (haut == 0) & np.isin(nom, list(TAILLES))
    dur[jj[k], ii[k]] = nom[k]
    k = (haut >= 1) & (haut <= 2) & ~couche & (nom != "minecraft:air")
    pris[jj[k], ii[k]] = True
    s = h + 1 + n / 8.0
    marche = (dur != "") | np.isin(occ, (1, 2))
    V = {"south": (1, 0), "north": (-1, 0), "east": (0, 1), "west": (0, -1)}
    OPP, DR = {"south": "north", "north": "south", "east": "west", "west": "east"}, {"north": "east", "east": "south", "south": "west", "west": "north"}
    neuf, vus = [], set()
    for j, i in np.argwhere((dur != "") & ~pris & (n <= 4)):
        if not (0 < j < h.shape[0] - 1 and 0 < i < h.shape[1] - 1):
            continue
        bas = [f for f, (a, b) in V.items() if marche[j + a, i + b] and .7 <= s[j, i] - s[j + a, i + b] <= 1.3]
        if len(bas) == 1 or len(bas) == 2 and OPP[bas[0]] != bas[1]:
            f, forme = OPP[bas[0]], "straight"
            if len(bas) == 2:                                            # angle sortant
                forme = "outer_left" if DR[f] == bas[1] else "outer_right"
            neuf.append((int(i) + x0, int(h[j, i]), int(j) + z0, B.ID("%s[facing=%s,half=bottom,shape=%s]" % (TAILLES[dur[j, i]], f, forme))))
            vus.add((int(j), int(i)))
    if not neuf:
        return p, 0
    m = np.zeros(h.shape, bool)
    for j, i in vus:
        m[j, i] = True
    n[m] = 0
    garde = ~(m[jj, ii] & ((haut == 0) | (haut == 1) & couche))
    return np.concatenate([p[garde], np.array(neuf, np.int64)]), len(neuf)
