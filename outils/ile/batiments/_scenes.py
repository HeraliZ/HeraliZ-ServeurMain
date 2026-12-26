"""Pièces entières prêtes à poser, façon salle d'archives : rangées d'étagères, une penchée sur sa voisine, une au sol, cartons éventrés, papiers, une allée où l'on passe toujours.

    from _scenes import archives, reserve, bureau, dortoir, cuisine, infirmerie, atelier, salle_serveurs, salon, chambre, classe, magasin, hall, couloir, piece_de
    archives(v, 2, 1, 2, 9, 7, "militaire", niveau=5)            # (2, 1, 2) : première case LIBRE du coin nord-ouest, y où l'on marche ; 9 cases d'est en ouest, 7 du nord au sud
    bureau(v, *piece_de(v, 12, 1, 8), niveau=2, butin=4)         # piece_de : trouve tout seul la pièce qui contient ce point

  archives        theme : archives, militaire, medicale, garage, conserves, labo, scelles, atelier, polaire, vetements
  reserve         themes=("conserves", "vetements") : arrière-boutique, une rangée sur deux de chaque thème, palettes et cartons
  atelier         theme : atelier ou garage ; établis et étagères aux murs, machine au milieu
  bureau          style : civil ou militaire            dortoir   style : militaire ou civil
  cuisine         style : maison ou collective          infirmerie, salle_serveurs, salon, chambre, classe, magasin
  hall            sièges en rang, accueil, plantes      couloir   style : immeuble, hotel, bureau, hopital, militaire, prison, industrie, ecole

Appelez-les APRÈS les murs, les portes et les fenêtres : elles les lisent. Rien devant une porte, une ouverture, un escalier ou une échelle ; pas de meuble haut devant une fenêtre ;
ce qui est déjà posé dans la pièce est respecté (vider=True : on retire d'abord les vieux meubles, sauf lampes et portes). La pièce n'est jamais coupée en deux, chaque conteneur a une case libre
devant lui. Options communes :
  niveau    1 à 6 ; chaque meuble prend le niveau permis le plus proche (étagère médicale : soins ; conserves : nourriture ; militaire : t et munitions)
  butin     nombre de conteneurs (rien : selon la taille, 2 à 10 ; avec vider=True : autant qu'avant) ; salle à carte : butin=8 par exemple
  desordre  0 rangé ; 1 une étagère penchée ; 2 une penchée et une au sol (normal) ; 3 le double
  lampes    True : néons sous le plafond (un éteint, un décroché) ; sinon la lumière reste à votre charge
  alea      rien : le hasard de la variante du bâtiment, sans déranger la suite de votre programme
Renvoie la liste de ce qui est posé : [(x, y, z, nom, face), …]. `python _scenes.py essai` : contrôle sur des centaines de pièces."""
import json
import math
import re
from functools import lru_cache
from pathlib import Path

import numpy as np

import blocs as B
from volume import CONT, GAUCHE, OPP, PROPS, SANS_CORPS, VEC, cellule

FACES = ("south", "west", "north", "east")
_F = {tuple(q): k for k, q in json.loads((Path(__file__).resolve().parents[1] / "donnees/meubles_fouillables.json").read_text()).items()}
PERMIS = {}                                                              # meuble -> [(famille, niveau), …] : ce qui se fouille
for _p, _n in _F:
    PERMIS.setdefault(_p, []).append((_n[:-1], int(_n[-1])))
RATES = []                                                               # poses refusées par le volume : il ne doit jamais y en avoir (vérifié par essai())
PLATS = {"papiers_au_sol", "cables_au_sol", "tapis_salon", "tache_sang", "matelas_brule"}                    # on marche dessus

# t4_caisse_medicale et t4_sac_infirmier portent une croix rouge sur fond blanc (emblème protégé) : jamais posés ici.
# thème : près de ce qui est tombé, coins et bouts de rangées, poste de travail, ce qui traîne, {niveau: nos conteneurs d'avant}
THEMES = {
    "archives": (("cartons_eventres",), ("cartons_archives", "cartons_eventres", "classeur_ouvert", "cartons_archives", "classeur_metal"), ("bureau_metal", "chaise_bureau"), "papiers_au_sol",
                 {1: ("t1_cartons_demenagement",), 2: ("t2_bac_rangement", "t2_cartons"), 3: ("t3_caisse_preuves",), 4: ("t4_porte_cartes", "t4_cantine_officier"), 5: ("t5_caisse_transmissions",),
                  6: ("t6_caisse_scellee", "t6_coffre_code", "t6_armoire_cles")}),
    "militaire": (("caisses_militaires_renversees", "cartons_eventres"), ("casier_militaire", "cartons_archives", "casier_militaire_ouvert"), ("bureau_militaire", "chaise_metal"), "jonchee[taille=petit]",
                  {3: ("t3_caisse_cartouches", "t3_sac_tactique"), 4: ("t4_caisse_munitions_bois", "t4_cantine", "t4_cantine_ouverte", "t4_caisses_munitions", "t4_gilets_pare_balles", "t4_sac_marin", "t4_caisse_grenades"),
                   5: ("t5_caisse_optiques", "t5_caisse_munitions_lourdes", "t5_caisse_transmissions", "t5_cantine_onu"), 6: ("t6_conteneur_securise", "t6_caisse_prototype")}),
    "medicale": (("cartons_medicaux_eventres",), ("cartons_medicaux_eventres", "armoire_pharmacie", "pied_perfusion", "cartons_archives"), ("bureau_travail", "chaise_bureau"), "papiers_au_sol",
                 {2: ("t2_trousse_secours",), 3: ("t3_trousse_soins", "t3_sac_secours"), 5: ("t5_caisse_medicale_onu", "t5_glaciere_vaccins"),
                  6: ("t6_chariot_urgence", "t6_frigo_labo")}),
    "garage": (("cartons_eventres",), ("touret_cable", "cartons_archives", "t:pneu"), ("etabli_outils", None), "jonchee[taille=petit]",
               {1: ("t1_pneus", "t1_jerricans", "t1_pots_peinture"), 2: ("t2_caisse_outils", "t2_servante", "t2_bac_rangement"), 3: ("t3_jerricans_essence", "t3_motopompe"), 4: ("t4_jerricans",)}),
    "conserves": (("cartons_eventres",), ("cartons_archives", "cartons_eventres"), (None, None), "jonchee[taille=petit]",
                  {1: ("t1_caisses_biere", "t1_cagettes_marche"), 2: ("t2_sacs_grain", "t2_caisses_pommes", "t2_caisse_lait", "t2_caisse_bouteilles"), 3: ("t3_glaciere_gibier",), 4: ("t4_rations", "t4_caisse_conserves")}),
    "labo": (("cartons_medicaux_eventres",), ("armoire_pharmacie", "cartons_archives"), ("paillasse_labo", "tabouret_bar"), "papiers_au_sol",
             {5: ("t5_glaciere_vaccins", "t5_kit_decontamination"), 6: ("t6_caisse_labo", "t6_frigo_labo", "t6_fut_biologique", "t6_dewar_azote", "t6_capsule_echantillons")}),
    "scelles": (("caisse_scelles_ouverte", "cartons_eventres"), ("cartons_archives", "caisse_scelles_ouverte", "armoire_fusils_ouverte"), ("bureau_travail", "chaise_bureau"), "papiers_au_sol",
                {2: ("t2_bac_rangement",), 3: ("t3_caisse_preuves", "t3_cage_scelles", "t3_sac_saisie", "t3_casier_police"), 4: ("t4_gilets_pare_balles",), 6: ("t6_caisse_scellee", "t6_armoire_cles")}),
    "atelier": (("cartons_eventres",), ("touret_cable", "cartons_archives", "pompe_industrielle"), ("etabli_outils", None), "cables_au_sol",
                {1: ("t1_jerricans",), 2: ("t2_servante", "t2_caisse_outils"), 3: ("t3_motopompe", "t3_jerricans_essence"), 4: ("t4_bobine_cable", "t4_caisse_genie"), 5: ("t5_bloc_batteries",)}),
    "polaire": (("cartons_eventres",), ("caisse_materiel_polaire", "cartons_archives"), ("table_tactique", None), "jonchee[taille=petit]",
                {4: ("t4_jerricans", "t4_paquetage_tente", "t4_norvegiens_cuisine", "t4_caisse_lampes"), 5: ("t5_bloc_batteries", "t5_caisse_transmissions"), 6: ("t6_station_satellite", "t6_caisse_prototype")}),
    "vetements": (("cartons_eventres",), ("cartons_archives", "portant_vetements", "cartons_eventres"), (None, None), "jonchee[taille=petit]",
                  {1: ("t1_tas_vetements", "t1_range_chaussures", "t1_cartons_demenagement"), 2: ("t2_boites_chaussures", "t2_valise", "t2_commode"), 3: ("t3_sac_tactique",), 4: ("t4_paquetage", "t4_caisse_rangers")}),
}


# ------------------------------------------------------------------------------------------------ noms et encombrements
def a_fouiller(meuble, niveau, alea=None):
    """Conteneur dessiné comme ce meuble, au niveau permis le plus proche ; None s'il ne se fouille pas."""
    l = PERMIS.get(meuble)
    if not l:
        return None
    d = min(abs(n - niveau) for _, n in l)
    c = sorted((g, n) for g, n in l if abs(n - niveau) == d)
    g, n = c[int(alea.integers(len(c)))] if alea is not None else c[0]
    return _F[(meuble, "%s%d" % (g, n))]


def _anciens(theme, niveau):
    t = {n: [k for k in l if k in CONT] for n, l in THEMES[theme][4].items()}
    t = {n: l for n, l in t.items() if l}
    return t[min(t, key=lambda n: (abs(n - niveau), n))] if t else []


@lru_cache(None)
def _cases(nom, face):
    if nom in CONT:
        return tuple(cellule(k, face) for k in CONT[nom]["cellules"])
    full = "heraliz_decors:" + nom.split("[")[0]
    if full not in B.DEFS:
        B.etat(full)                                                     # faute de nom : l'erreur donne les noms proches
    t = (B.PREVUS.get(full) or PROPS.get(full) or {}).get("taille") or [1, 1, 1]
    return tuple(cellule((i, j, -k), face) for j in range(t[1]) for k in range(t[2]) for i in range(t[0]))


@lru_cache(None)
def _corps(i):
    """Comme Volume.controler : 0 on passe, 1 plein, 2 marche, 3 échelle, 4 porte."""
    if i < 2:
        return 0
    n = B.base(i)
    c, q, e = n.split(":")[1], B.DEFS[n], B.NOMS[i]
    if "hinge" in q["p"] or "part_role" in q["p"] or c == "universal_machine_part":
        return 4
    if "arcade_" in c:
        return 1 if "rang=haut" in e else 0
    if c in SANS_CORPS or c == "gravats" and "taille=petit" in e:
        return 0
    if c in ("ladder", "vine") or c.startswith("echelle"):
        return 3
    if c.endswith(("_slab", "_dalle")):
        return 2 if "type=bottom" in e else 1
    if c.endswith(("_stairs", "_escalier")):
        return 2 if "half=bottom" in e else 1
    if c.endswith(("_carpet", "_button", "_sign", "_banner", "torch", "_trapdoor", "_fence_gate")) or c in ("snow", "garde_corps", "tapis_berbere", "tapis_kilim") or c in PLATS:
        return 0
    return 1 if q["dur"] else 0


GRANDES_PORTES = ("qe_sliding_door", "cargo_door", "fire_door", "water_door", "qe_containment_door", "secure_access_door", "vault_door", "large_vehicle_door", "round_airlock_door", "universal_machine_part")


@lru_cache(None)
def _grande_porte(i):
    return i > 1 and B.base(i).split(":")[1] in GRANDES_PORTES


@lru_cache(None)
def _vitre(i):
    c = B.base(i).split(":")[1] if i > 1 else ""
    return c.endswith(("_pane", "glass", "_bars")) or c.startswith(("fenetre_", "hublot", "verriere", "barreaux", "grillage", "moucharabieh", "claustra"))


# ------------------------------------------------------------------------------------------------ la pièce, lue une fois
class Salle:
    """Ce qu'il y a dans la pièce et autour. Un masque de bits par hauteur : la case (i, k) est le bit (k + 1) * W + i + 1 ; les murs sont dans la marge."""

    def __init__(s, v, x, y, z, l, p, vider=False, regl=None):
        """regl (réglages internes) : masque [k][i] des cases de la pièce si elle n'est pas rectangulaire ; maxi : étagères au plus ; anciens=False : pas de vieux conteneurs."""
        s.v, s.x, s.y, s.z, s.l, s.p, s.W, s.ref, s.regl = v, int(x), int(y), int(z), int(l), int(p), int(l) + 2, {}, regl or {}
        s.otes = _vider(v, s.x, s.y, s.z, s.l, s.p) if vider else 0
        masque = s.regl.get("masque")
        s.vide, s.dur = [0] * 4, [0] * 4
        s.vitre = s.appui = s.dedans = s.reserve = s.acces = s.sorties = 0
        libre, marches, montee, tour, passants, tours, grandes = 0, 0, 0, [], {}, 0, []
        for k in range(-1, s.p + 1):
            for i in range(-1, s.l + 1):
                b, X, Z = s.bit(i, k), s.x + i, s.z + k
                ici, dans = 0 <= i < s.l and 0 <= k < s.p and (masque is None or bool(masque[k][i])), v.dedans(X, s.y, Z)
                e = [v.lire(X, s.y + j, Z) for j in range(4)]
                c = [_corps(q) for q in e]
                for j in range(4):
                    if ici and dans and e[j] < 2 and v.dedans(X, s.y + j, Z):
                        s.vide[j] |= b
                    if c[j] == 1 and not _vitre(e[j]):
                        s.dur[j] |= b
                if _vitre(e[1]):
                    s.vitre |= b
                bas = v.lire(X, s.y - 1, Z)
                passe = dans and c[0] != 1 and c[1] in (0, 3, 4)
                if passe:
                    passants[(i, k)] = c[0] == 4
                if any(_grande_porte(q) for q in e[:3]):
                    grandes.append((i, k))
                if ici:
                    s.dedans |= b
                    if any(q > 1 and "card_reader" in B.NOMS[q] for q in e[:3]):
                        for f in ("south", "north", "east", "west"):     # on doit voir le lecteur et pouvoir passer sa carte
                            s.reserve |= b | s.vers(b, f) | s.vers(b, f, 2) | s.vers(b, f, 3)
                    if _corps(bas) == 1 and B.base(bas).split(":")[0] != "heraliz_loot" and "case=" not in B.NOMS[bas] or bas == 0 and s.y <= 1:
                        s.appui |= b
                    if dans and bas < 2 and not (bas == 0 and s.y <= 1) and _corps(v.lire(X, s.y - 2, Z)) in (1, 2):
                        montee |= b                                      # trou dans le plancher par où l'on monte : l'escalier du dessous arrive à côté
                    if passe and (_corps(bas) in (1, 2, 3, 4) or c[0] in (2, 3) or bas == 0 and s.y <= 1):
                        libre |= b
                        if c[0] in (2, 3) or _corps(bas) in (2, 3):
                            marches |= b
        for i, k in s.cases(s.dedans):                                   # tout le tour : par où l'on entre
            for d in ((0, 1), (0, -1), (1, 0), (-1, 0)):
                q = (i - d[0], k - d[1])
                if not s.dedans & s.bit(*q):
                    tours += 1
                    if q in passants:
                        tour.append((i, k, d, passants[q]))
        porte = [t for t in tour if t[3]]
        if len(tour) > 0.45 * max(1, tours):                             # pas de murs autour : on ne protège que les vraies portes, il faut juste pouvoir en sortir
            for i, k, d, _ in tour:
                s.sorties |= s.bit(i, k) & libre
            tour = porte
        lieux = {(q[0], q[1], q[2]) for q in tour}
        for i, k, d, _ in tour:
            b = s.bit(i, k)
            if b & libre:
                s.acces |= b
                voisins = sum((i + a, k + c, d) in lieux for a, c in ((d[1], d[0]), (-d[1], -d[0]), (2 * d[1], 2 * d[0]), (-2 * d[1], -2 * d[0])))
                s.reserve |= b
                if voisins < 3 and (s.l if d[0] else s.p) >= 4:          # deux cases libres derrière une porte, une seule derrière une grande ouverture
                    s.reserve |= s.vers(b, "south" if d[1] > 0 else "north" if d[1] else "east" if d[0] > 0 else "west")
        for i, k in grandes:                                             # devant une grande porte à carte : dégagé sur 6 cases et une de chaque côté, on doit la voir en entrant
            for d in ((0, 1), (0, -1), (1, 0), (-1, 0)):
                if 0 <= i + d[0] < s.l and 0 <= k + d[1] < s.p and s.dedans & s.bit(i + d[0], k + d[1]):
                    for n in range(1, 7):
                        for c in (-1, 0, 1):
                            a, b = i + d[0] * n + d[1] * c, k + d[1] * n + d[0] * c
                            if 0 <= a < s.l and 0 <= b < s.p:
                                s.reserve |= s.bit(a, b)
        for X, Z in s.regl.get("garder", ()):                            # cases à laisser libres (la porte à carte doit se voir depuis l'entrée de la pièce)
            if 0 <= X - s.x < s.l and 0 <= Z - s.z < s.p:
                s.reserve |= s.bit(X - s.x, Z - s.z)
        if marches:
            s.acces |= marches & libre
            s.reserve |= marches
            for f in FACES:
                s.reserve |= s.vers(marches, f)
        for f in FACES if montee else ():
            a = s.vers(montee, f) & libre
            s.acces |= a
            s.reserve |= a | s.vers(a, f) & libre
        s.zones, reste = [], libre                                       # morceaux où l'on marche : ceux qui ont une entrée, sinon le plus grand
        while reste:
            f = s.flot(reste, reste & -reste)
            s.zones.append(f)
            reste &= ~f
        s.zones = [f for f in s.zones if f & (s.acces | s.sorties)] or sorted(s.zones, key=lambda f: -bin(f).count("1"))[:1]
        s.libre = 0
        for f in s.zones:
            s.libre |= f
        s.devants = []                                                   # conteneurs déjà là : on garde une case libre devant chacun
        for X, Y, Z, nom in v.loot:
            if not s.y - 1 <= Y <= s.y + 1 or not -3 <= X - s.x <= s.l + 2 or not -3 <= Z - s.z <= s.p + 2:
                continue
            f = B.decouper(v.nom_de(X, Y, Z) or "air")[1].get("facing", "south")
            m = 0
            for a, b, c in _cases(nom, f):
                if Y + b == s.y and -1 <= X + a - s.x <= s.l and -1 <= Z + c - s.z <= s.p:
                    m |= s.bit(X + a - s.x, Z + c - s.z)
            if not m:
                continue
            d = s.vers(m, f) & ~m & s.libre
            if not d:
                for g in FACES:
                    d |= s.vers(m, g) & ~m & s.libre
            if d:
                s.devants.append(d)
        p0 = (porte or tour)[:2]
        s.entree = (sum(q[0] for q in p0) / len(p0), sum(q[1] for q in p0) / len(p0)) if p0 else (s.l / 2, s.p - 1.0)
        s.surface = bin(s.libre).count("1")

    def bit(s, i, k):
        return 1 << ((k + 1) * s.W + i + 1)

    def vers(s, m, face, n=1):
        return m << s.W * n if face == "south" else m >> s.W * n if face == "north" else m << n if face == "east" else m >> n

    def flot(s, libre, f):
        W = s.W
        f &= libre
        while True:
            n = (f | f << 1 | f >> 1 | f << W | f >> W) & libre
            if n == f:
                return f
            f = n

    def ouvert(s, pris):
        """Tout reste-t-il d'un seul tenant, portes comprises, une fois ces cases prises ?"""
        for f in s.zones:
            l = f & ~pris
            if not l:
                return False
            d = l & s.acces
            if s.flot(l, (d or l) & -(d or l)) != l or f & s.sorties and not l & (s.sorties | s.acces):
                return False
        return True

    def cases(s, m):
        r = []
        while m:
            b = m & -m
            n = b.bit_length() - 1
            r.append((n % s.W - 1, n // s.W - 1))
            m ^= b
        return r

    def forme(s, nom, face):
        r = s.ref.get((nom, face))
        if r is None:
            c = _cases(nom, face)
            x0, z0, m = min(q[0] for q in c), min(q[2] for q in c), [0] * 4
            for q in c:
                if 0 <= q[1] < 4:
                    m[q[1]] |= s.bit(q[0] - x0, q[2] - z0)
            n = nom.split("[")[0]
            r = s.ref[(nom, face)] = (m, max(q[0] for q in c) - x0 + 1, max(q[2] for q in c) - z0 + 1, max(q[1] for q in c) + 1, s.vers(m[0], face) & ~m[0], s.vers(m[0], OPP[face]) & ~m[0], -x0, -z0,
                                      n in PLATS or n in SANS_CORPS)
        return r


def _vider(v, x, y, z, l, p):
    """Retire les meubles de la pièce (pas les lampes, les portes, ni ce qui est bâti). Renvoie le nombre de conteneurs ôtés."""
    import _degats as D
    n0 = len(v.loot)
    for X in range(x, x + l):
        for Z in range(z, z + p):
            for j in (0, 1, 2):
                i = v.lire(X, y + j, Z)
                if i > 1 and D.genre(i) == "objet":
                    q = B.base(i)
                    if "hinge" not in B.DEFS[q]["p"] and "part_role" not in B.DEFS[q]["p"] and not any(k in q for k in ("lampe", "neon", "lustre", "lanterne", "ampoule", "applique", "projecteur", "ladder",
                                                                                                                     "echelle", "machine_part", "card_reader", "chemin_cables", "faux_plafond")):
                        D.enlever(v, X, y + j, Z)
    return n0 - len(v.loot)


# ------------------------------------------------------------------------------------------------ un essai de rangement
class Objet:
    __slots__ = ("nom", "a", "b", "face", "j", "m", "pied", "av", "pris", "role", "loot")

    def __init__(o, *q):
        o.nom, o.a, o.b, o.face, o.j, o.m, o.pied, o.av, o.pris, o.role, o.loot = q


UNIQUES = {"fontaine_eau", "photocopieur", "horloge_murale", "tableau_blanc", "ecran_mural", "lavabo_colonne", "machine_a_laver", "refrigerateur", "refrigerateur_ouvert", "lampadaire_salon", "meuble_tele", "table_tactique"}
SENS = {("x", 1): "south", ("x", -1): "north", ("z", 1): "east", ("z", -1): "west"}


class Plan:
    def __init__(s, S, alea):
        s.S, s.alea, s.o, s.occ, s.pris, s.note = S, alea, [], [0] * 4, 0, 0.0

    def copie(s):
        q = Plan(s.S, s.alea)
        q.o, q.occ, q.pris, q.note = list(s.o), list(s.occ), s.pris, s.note
        return q

    def reprendre(s, q):
        s.o, s.occ, s.pris, s.note = q.o, q.occ, q.pris, q.note

    def mets(s, nom, a, b, face, j=0, dos=False, devant="tout", role="", essai=False):
        """(a, b) : coin nord-ouest de l'encombrement. dos : mur (ou meuble) exigé derrière. devant : « tout » libre, « un » au moins, ou rien. None si ça ne va pas."""
        S = s.S
        if nom in UNIQUES and s.deja(nom):
            return None
        m, la, pa, ha, av, ar, _, _, plat = S.forme(nom, face)
        if a < 0 or b < 0 or a + la > S.l or b + pa > S.p:
            return None
        q = b * S.W + a
        m = [n << q for n in m]
        for d, n in enumerate(m):
            if n and (j + d > 3 or n & ~S.vide[j + d] or n & s.occ[j + d]):
                return None
        pied, av, ar = m[0], av << q, ar << q
        if j == 0 and pied & ~S.appui:
            return None
        pris = 0 if plat or j > 1 else m[0] | (m[1] if j == 0 else 0)
        if pris & S.reserve:
            return None
        if dos:
            if ar & ~(S.dur[j] | s.occ[j]):
                return None
            if ha > 1 and (ar & S.vitre or ar & ~(S.dur[j + 1] | s.occ[j + 1])) or j == 1 and ar & S.vitre:
                return None
        reste = S.libre & ~s.pris & ~pris
        if devant == "tout" and av & ~reste or devant and not av & reste:
            return None
        if pris:
            if not S.ouvert(s.pris | pris):
                return None
            for o in s.o:
                if o.av and not o.av & reste:
                    return None
            for d in S.devants:
                if not d & reste:
                    return None
        o = Objet(nom, a, b, face, j, m, pied, av if devant and not plat else 0, pris, role, None)
        return o if essai else s.ajoute(o)

    def deja(s, nom):
        """Objet dont une pièce n'a qu'un exemplaire, et qui y est déjà."""
        return nom in UNIQUES and (nom in s.S.regl.get("deja", ()) or any(o.nom == nom for o in s.o))

    def ajoute(s, o):
        s.o.append(o)
        for d, n in enumerate(o.m):
            if n:
                s.occ[o.j + d] |= n
        s.pris |= o.pris
        return o

    def retire(s, o):
        s.o.remove(o)
        s.occ, s.pris = [0] * 4, 0
        for q in s.o:
            for d, n in enumerate(q.m):
                if n:
                    s.occ[q.j + d] |= n
            s.pris |= q.pris

    def change(s, o, nom, role=None):
        """Un autre meuble du même encombrement à la même place."""
        q = Objet(nom, o.a, o.b, o.face, o.j, o.m, o.pied, o.av, o.pris, o.role if role is None else role, None)
        s.o[s.o.index(o)] = q
        return q

    def rang(s, nom, axe, u, w, sens, **k):
        """Dos sur la ligne w (sens : +1 regarde vers les w croissants), à partir de u le long de la rangée."""
        face = SENS[axe, sens]
        _, la, pa = s.S.forme(nom, face)[:3]
        t = (pa if axe == "x" else la) - 1
        t = w if sens > 0 else w - t
        return s.mets(nom, u, t, face, **k) if axe == "x" else s.mets(nom, t, u, face, **k)

    def ensemble(s, liste, axe, u, w, sens, role=""):
        """Tout ou rien : [(nom, du, dw, tourné vers le mur ?, options)]. dw compté en s'éloignant du mur."""
        avant, faits = s.copie(), []
        for nom, du, dw, retourne, k in liste:
            o = s.rang(nom, axe, u + du, w + sens * dw, -sens if retourne else sens, **dict({"role": role}, **k))
            if o is None:
                s.reprendre(avant)
                return None
            faits.append(o)
        return faits

    # -------------------------------------------------------------- où poser
    def cotes(s, murs="nsoe"):
        S = s.S
        return [q for c, q in (("n", ("x", 0, 1, S.l)), ("s", ("x", S.p - 1, -1, S.l)), ("o", ("z", 0, 1, S.p)), ("e", ("z", S.l - 1, -1, S.p))) if c in murs]

    def serre(s, o):
        """Combien de cases voisines (à gauche et à droite) sont déjà prises ou bâties : un meuble se range contre un autre ou dans un coin."""
        S, n = s.S, 0
        for f in (GAUCHE[o.face], OPP[GAUCHE[o.face]]):
            c = S.vers(o.pied, f) & ~o.pied
            n += 1 if not c & ~(S.dur[0] | s.occ[0]) else 0
        return n

    def contre(s, nom, murs="nsoe", pres=None, ecart=None, serre=1.0, **k):
        """Contre un mur, à la meilleure place. pres : près de ce point ; ecart : loin de tous ces points."""
        best = None
        for axe, w, sens, U in s.cotes(murs):
            for u in range(U):
                o = s.rang(nom, axe, u, w, sens, **dict({"dos": True}, essai=True, **k))
                if o is None:
                    continue
                n = serre * s.serre(o) + float(s.alea.random()) * 0.8
                if pres:
                    n -= 0.35 * _dist(s.S, o, pres)
                if ecart:
                    n += 0.5 * min([6.0] + [_dist(s.S, o, q) for q in ecart])
                if best is None or n > best[0]:
                    best = n, o
        return s.ajoute(best[1]) if best else None

    def coin(s, noms, pres=None, rayon=99, role="", **k):
        """Un petit objet dans un coin, au bout d'une rangée ou près d'un point, tourné vers la place libre."""
        S, best = s.S, None
        for i, kk in S.cases(S.libre & ~s.pris & ~S.reserve):
            if pres and max(abs(i - pres[0]), abs(kk - pres[1])) > rayon:
                continue
            for nom in noms:
                for f in FACES:
                    o = s.mets(nom, i, kk, f, essai=True, role=role, **k)
                    if o is None:
                        continue
                    c = S.vers(o.pied, OPP[f]) & ~o.pied
                    n = s.serre(o) + (1.5 if not c & ~(S.dur[0] | s.occ[0]) else -0.5) + float(s.alea.random()) * 0.9
                    if pres:
                        n -= 0.6 * _dist(S, o, pres)
                    if best is None or n > best[0]:
                        best = n, o
        return s.ajoute(best[1]) if best else None

    def milieu(s, liste, marge=1, role="", pres=None):
        """Un ensemble au milieu de la pièce, avec le tour libre. liste : comme `ensemble`."""
        S, best = s.S, None
        for axe, sens in (("x", 1), ("x", -1), ("z", 1), ("z", -1)):
            for k in range(S.p):
                for i in range(S.l):
                    q = s.copie()
                    r = q.ensemble(liste, axe, i if axe == "x" else k, k if axe == "x" else i, sens, role)
                    if not r:
                        continue
                    m = 0
                    for o in r:
                        m |= o.pris
                    t = m
                    for _ in range(marge):
                        t |= t << 1 | t >> 1
                        t |= t << S.W | t >> S.W
                    if t & ~m & ~(S.libre & ~q.pris):
                        continue
                    c = S.cases(m)
                    x, z = sum(e[0] for e in c) / len(c), sum(e[1] for e in c) / len(c)
                    n = min(x, S.l - 1 - x, z, S.p - 1 - z) + float(s.alea.random()) * 1.2 - (0.5 * math.hypot(x - pres[0], z - pres[1]) if pres else 0)
                    if best is None or n > best[0]:
                        best = n, q, r
        if best is None:
            return None
        s.reprendre(best[1])
        return best[2]

    def traine(s, nom, n, pres, rayon=2):
        """Ce qui est à plat par terre autour d'un point : papiers, débris, câbles."""
        S = s.S
        c = [q for q in S.cases(S.libre & ~s.pris) if max(abs(q[0] - pres[0]), abs(q[1] - pres[1])) <= rayon]
        s.alea.shuffle(c)
        for i, k in c:
            if n <= 0:
                break
            if s.mets(nom, int(i), int(k), FACES[int(s.alea.integers(4))], devant=None):
                n -= 1

    def accroche(s, nom, j=1, murs="nsoe", **k):
        """Au mur, au-dessus des meubles bas (tableau, horloge, écran)."""
        return s.contre(nom, murs, j=j, devant=None, serre=0.0, **k)


def _centre(o, S):
    c = S.cases(o.pied)
    return sum(q[0] for q in c) / len(c), sum(q[1] for q in c) / len(c)


def _dist(S, o, p):
    x, z = _centre(o, S)
    return math.hypot(x - p[0], z - p[1])


def _vu(S, o):
    """À quel point on le remarque en entrant : à bonne distance, montré vers la porte."""
    x, z = _centre(o, S)
    d = math.hypot(x - S.entree[0], z - S.entree[1])
    a, b = VEC[o.face]
    return -abs(d - 4.5) * 0.5 + (1.2 if (S.entree[0] - x) * a + (S.entree[1] - z) * b > 0 else 0)


# ------------------------------------------------------------------------------------------------ rangées
def _bandes(P, alea):
    """Façons de ranger des rangées dans P cases : [[(ligne, sens, contre un mur ?), …], …], allées de 2 ou 3 cases."""
    if P < 2:
        return []
    if P < 4:
        return [[(0, 1, True)], [(P - 1, -1, True)]]
    r = []
    for m, lo, hi in (([(0, 1, True), (P - 1, -1, True)], 1, P - 2), ([(0, 1, True)], 1, P - 1), ([(P - 1, -1, True)], 0, P - 2)):
        r.append(list(m))
        I = hi - lo + 1
        for n in range(1, (I - 2) // 3 + 1):
            reste = I - 2 * (n + 1) - n
            for d in {0, min(n, reste)}:
                al = [2] * (n + 1)
                for _ in range(reste - d):
                    al[min(range(n + 1), key=lambda q: (al[q], alea.random()))] += 1
                w, l = lo, list(m)
                for q in range(n):
                    w += al[q]
                    if q < d:
                        l += [(w, -1, False), (w + 1, 1, False)]
                        w += 2
                    else:
                        l.append((w, 1 if alea.random() < 0.5 else -1, False))
                        w += 1
                r.append(l)
    return r


def _rangees(S, alea, nom, large=2, maxi=30, ilots=True, longueur=99):
    """Le meilleur rangement en rangées de meubles d'une case de profondeur ; `role` de chacun : numéro de rangée."""
    best, l_ = None, []
    maxi = min(maxi, S.regl.get("maxi", maxi))
    for axe in ("x", "z"):
        U, P = (S.l, S.p) if axe == "x" else (S.p, S.l)
        for bandes in _bandes(P, alea) if U >= large else ():
            il = any(not q[2] for q in bandes)
            if not il or ilots:
                l_ += [(axe, U, bandes, b0, b1) for b0, b1 in (((1, 1), (2, 1), (1, 2), (2, 0), (0, 2), (2, 2)) if il else ((0, 0),)) if not il or U - b0 - b1 >= large * 2]
    essais = S.regl.get("essais", 60)
    if len(l_) > essais:                                                 # grande pièce : un échantillon suffit
        l_ = [l_[int(i)] for i in alea.permutation(len(l_))[:essais]]
    for axe, U, bandes, b0, b1 in l_:
        q, n = Plan(S, alea), 0
        for r, (w, sens, mur) in enumerate(bandes):
            u, u1 = (0, U - 1) if mur else (b0, U - 1 - b1)
            if (u1 - u + 1) % large and alea.random() < 0.5:
                u += 1
            suite = 0
            while u + large - 1 <= u1 and n < maxi:
                if suite < longueur and q.rang(nom, axe, u, w, sens, dos=mur, role=r):
                    u, n, suite = u + large, n + 1, suite + 1
                else:
                    u, suite = u + 1, 0
        if not n:
            continue
        l = S.libre & ~q.pris                                            # cases où l'on circule : larges de préférence, sans cul-de-sac
        carre = l & l >> 1 & l >> S.W & l >> S.W + 1
        deux = (l << 1 & l >> 1 | l << S.W & l >> S.W | (l << 1 | l >> 1) & (l << S.W | l >> S.W)) & l
        q.note = 2.0 * n + 0.12 * bin(carre).count("1") - 0.7 * bin(l & ~deux).count("1") + float(alea.random()) * 1.5
        if best is None or q.note > best.note:
            best = q
    return best or Plan(S, alea)


def _a_droite(P, o):
    """Le meuble debout juste à droite (pour celui qui regarde), « mur », ou None."""
    S = P.S
    c = S.vers(o.pied, GAUCHE[o.face]) & ~o.pied
    if not c & ~S.dur[0] and not c & ~S.dur[1]:
        return "mur"
    for q in P.o:
        if q is not o and c & q.m[0] and not c & ~q.m[0] and q.m[1] and q.face == o.face:
            return q
    return None


def _abimer(P, alea, desordre, penche, tombe, eligible, plus=False):
    """Une rangée sur le point de céder : `penche(nom)` et `tombe(nom)` donnent le nom du même meuble abîmé (ou None). Renvoie (penchés, tombés)."""
    S = P.S
    np_, nt = {0: 0, 1: 1, 2: 1, 3: 2}[desordre] + (1 if plus and desordre > 1 else 0), {0: 0, 1: 0, 2: 1, 3: 2}[desordre] + (1 if plus and desordre > 1 else 0)
    pen, tom, garde = [], [], []
    l = sorted([o for o in P.o if eligible(o)], key=lambda o: -_vu(S, o) - float(alea.random()) * 1.5)
    if len(l) < 2 and not (S.regl.get("pepite") and len(P.o) > 1):
        np_ = nt = 0
    for o in l:                                                          # penchée sur sa voisine debout, sinon contre un mur
        if len(pen) >= np_:
            break
        q = _a_droite(P, o)
        if penche(o.nom) and q is not None and o not in garde and (q == "mur" and len(l) < 3 or q != "mur" and q.nom == o.nom and q not in pen):
            pen.append(P.change(o, penche(o.nom), role="penche"))
            garde += [q]
    for o in sorted([o for o in P.o if eligible(o) and o not in garde and o.role != "penche"], key=lambda o: -_vu(S, o) - float(alea.random()) * 1.5):
        if len(tom) >= nt:
            break
        if not tombe(o.nom) or any(_dist(S, o, _centre(q, S)) < 4 for q in tom):
            continue
        avant = P.copie()
        P.retire(o)
        axe, sens = [k for k, f in SENS.items() if f == o.face][0]
        u, w = (o.a, o.b) if axe == "x" else (o.b, o.a)
        q = P.rang(tombe(o.nom), axe, u, w, sens, devant="un", role="tombe")
        if q is None:
            P.reprendre(avant)
        else:
            tom.append(q)
    return pen, tom


def _butin(P, alea, niveau, combien):
    """Choisit ce qui se fouille : d'abord ce qui est tombé, penché, le poste de travail, puis le reste en s'éloignant de ce qui est déjà pris."""
    S = P.S
    pris = [o for o in P.o if o.nom in CONT]
    l = [o for o in P.o if o.nom in PERMIS]
    poids = {o: {"tombe": 3.0, "penche": 2.6, "poste": 2.2, "pres": 1.6}.get(o.role, 1.0) + float(alea.random()) * 0.8 for o in l}
    while l and len(pris) < combien:
        o = max(l, key=lambda o: poids[o] + 0.3 * min([6.0] + [_dist(S, o, _centre(q, S)) for q in pris]))
        l.remove(o)
        o.loot = a_fouiller(o.nom, niveau, alea)
        pris.append(o)
    return pris


def _lampes(S, P, quoi="neon"):
    """Néons sous le plafond, tous les 4 ou 5 blocs : un éteint, un décroché si la pièce est grande."""
    v, nx, nz = S.v, max(1, round(S.l / 5)), max(1, round(S.p / 5))
    pts = [(S.x + int((i + 0.5) * S.l / nx), S.z + int((k + 0.5) * S.p / nz)) for i in range(nx) for k in range(nz)]
    n = 0
    for X, Z in pts:
        h = next((j for j in range(2, 12) if v.dedans(X, S.y + j, Z) and v.lire(X, S.y + j, Z) > 1), None)
        if h is None or h < 3 or not v.libre(X, S.y + h - 1, Z):
            continue
        if quoi == "neon":
            etat = "neon_decroche" if n == 3 else "neon_plafonnier_eteint" if n == 1 and len(pts) > 2 else "neon_plafonnier"
            v.meuble(X, S.y + h - 1, Z, etat, "south" if S.l >= S.p else "east")
        else:
            v.pose(X, S.y + h - 1, Z, "d:lampe_suspendue")
        n += 1


def _ecrire(S, P, lampes, quoi="neon"):
    """Pose pour de bon."""
    v, r, n0 = S.v, [], len(S.v.avis)
    for o in P.o:
        ox, oz = S.forme(o.nom, o.face)[6:8]
        x, y, z = S.x + o.a + ox, S.y + o.j, S.z + o.b + oz
        bon = True
        if o.loot or o.nom in CONT:
            bon = v.conteneur(x, y, z, o.loot or o.nom, o.face)
        elif "[" in o.nom:
            v.pose(x, y, z, "d:" + o.nom)
        else:
            bon = v.meuble(x, y, z, o.nom, o.face)
        (r if bon else RATES).append((x, y, z, o.loot or o.nom, o.face))
    del v.avis[n0:]
    if lampes:
        _lampes(S, P, quoi)
    return r


def _debut(v, x, y, z, l, p, butin, vider, alea, regl=None):
    if alea is None:                                                     # le hasard de la variante, sans en consommer
        e = v.alea.bit_generator.state["state"]["state"]
        alea = np.random.default_rng([int(e) & 0xFFFFFFFF, int(e) >> 40 & 0xFFFFFFFF, int(x) & 0xFFFF, int(y) & 0xFFFF, int(z) & 0xFFFF, int(l), int(p)])
    S = Salle(v, x, y, z, l, p, vider, regl)
    if butin is None:
        butin = S.otes or max(2, min(10, round(S.surface / 9)))
    return S, alea, butin


def piece_de(v, x, y, z, maxi=40):
    """(x, y, z, l, p) de la pièce qui contient ce point : s'arrête aux murs, vitres et portes ; à passer tel quel aux scènes."""
    def mur(X, Z):
        for j in (0, 1):
            i = v.lire(X, y + j, Z)
            c = _corps(i)
            if not v.dedans(X, y + j, Z) or c == 4 or _vitre(i) or c == 1 and B.DEFS[B.base(i)]["plein"]:
                return True
        return False
    x0 = x1 = int(x)
    z0 = z1 = int(z)
    while x - x0 < maxi and not mur(x0 - 1, z):
        x0 -= 1
    while x1 - x < maxi and not mur(x1 + 1, z):
        x1 += 1
    while z - z0 < maxi and not mur(x, z0 - 1):
        z0 -= 1
    while z1 - z < maxi and not mur(x, z1 + 1):
        z1 += 1
    return x0, y, z0, x1 - x0 + 1, z1 - z0 + 1


# ------------------------------------------------------------------------------------------------ archives, réserve, atelier
def _rayons(S, alea, themes, niveau, butin, desordre, poste, dense, ilots=True, etablis=0, machine=()):
    """Moteur commun des pièces à étagères."""
    ilots = ilots and S.regl.get("ilots", True)
    P = _rangees(S, alea, "etagere_" + themes[0], maxi=int(30 * dense), ilots=ilots)
    if ilots and S.surface > 14 or not ilots:                            # les murs restés nus
        for _ in range(2 if S.surface < 60 else 4):
            if sum(o.nom.startswith("etagere") for o in P.o) < min(S.surface / 6.5 * dense, S.regl.get("maxi", 99)):
                P.contre("etagere_" + themes[0], role=90)
    for o in list(P.o):                                                  # un thème par rangée
        t = themes[int(o.role) % len(themes)]
        n = "etagere_" + t
        if t == "archives" and alea.random() < 0.14:
            n = "etagere_archives_vide"
        P.change(o, n)
    debout = lambda o: o.nom.startswith("etagere_") and o.nom.count("_") == 1  # noqa: E731
    pen, tom = _abimer(P, alea, desordre, lambda n: n + "_penchee" if n.count("_") == 1 else None, lambda n: n + "_tombee" if n.count("_") == 1 else None, debout, plus=len(P.o) > 18)
    t0 = THEMES[themes[0]]
    # poste de travail ou établis : à la place d'étagères debout
    noms, n_ = [], etablis
    if poste is None:
        poste = S.surface >= 40 and t0[2][0] is not None
    if poste and t0[2][0] and not etablis:
        n_ = 1
    libres = sorted([o for o in P.o if debout(o) and o.role != "tombe"], key=lambda o: _dist(S, o, S.entree) + float(alea.random()))
    garde = {id(q) for o in pen for q in [_a_droite(P, o)] if isinstance(q, Objet)}
    for o in libres:
        if n_ <= 0 or len(libres) < 3:
            break
        if id(o) in garde or not o.role == 90 and o.role > 1 and etablis:
            continue
        avant = P.copie()
        P.retire(o)
        meuble, siege = t0[2]
        axe, sens = [k for k, f in SENS.items() if f == o.face][0]
        u, w = (o.a, o.b) if axe == "x" else (o.b, o.a)
        q = P.rang(meuble, axe, u, w, sens, role="poste", dos=meuble == "etabli_outils", devant="tout")
        if q and siege:
            c = 0 if VEC[GAUCHE[o.face]][0 if axe == "x" else 1] > 0 else 1
            tombe = siege == "chaise_bureau" and desordre > 1 and alea.random() < 0.5
            if not P.rang("chaise_bureau_renversee" if tombe else siege, axe, u + c, w + sens, -sens, devant=None, role="siege"):
                q = None
        if q is None:
            P.reprendre(avant)
            continue
        n_ -= 1
    for m in machine:                                                    # au milieu, avec le tour libre
        if P.milieu([(m, 0, 0, False, {"devant": "un"})], role="machine"):
            break
    # ce qui a roulé près de la chute, les coins, nos conteneurs d'avant
    for q in tom or pen:
        c = _centre(q, S)
        for _ in range(2 if desordre > 2 or S.surface > 45 else 1):
            P.coin(t0[0], pres=c, rayon=3, role="pres", devant="un")
    for q in range(min(butin // 3, 3) if S.regl.get("anciens", True) else 0):
        a = _anciens(themes[q % len(themes)], niveau)
        if a:
            P.coin([a[int(alea.integers(len(a)))]], role="ancien", devant="un")
    for q in range(max(1, S.surface // 24)):
        l = [k for k in THEMES[themes[q % len(themes)]][1] if not k.startswith("t:")]
        P.coin([l[int(alea.integers(len(l)))]], devant="un")
    for q in tom + pen[:1]:
        P.traine(t0[3], 3 if q in tom else 1, _centre(q, S), 2)
    if desordre > 1 and S.surface > 30:
        P.traine(t0[3], 1 if t0[3] == "cables_au_sol" else 2, S.entree, 4)
        if themes[0] in ("garage", "atelier") and tom:
            P.coin(["tas_fer[taille=petit]"], pres=_centre(tom[0], S), rayon=4, devant=None)
    if S.regl.get("pepite"):                                             # on doit la reconnaître du premier coup d'œil : un carton ouvert et des papiers, quoi qu'il arrive
        c = _centre((tom or pen or P.o or [None])[0], S) if P.o else (S.l / 2, S.p / 2)
        if not any(o.nom.startswith("cartons_") and "eventres" in o.nom for o in P.o):
            P.coin(["cartons_eventres"], pres=c, role="pres", devant=None)
        P.traine("papiers_au_sol", 2, c, 3)
    _butin(P, alea, niveau, butin)
    return P


def archives(v, x, y, z, l, p, theme="archives", niveau=3, butin=None, desordre=2, poste=None, lampes=False, vider=False, alea=None, dense=1.0, regl=None):
    """Salle d'archives ou réserve d'un des neuf thèmes. poste : bureau du gardien (rien : si la pièce est assez grande)."""
    S, alea, butin = _debut(v, x, y, z, l, p, butin, vider, alea, regl)
    if theme not in THEMES:
        raise B.BlocInconnu("thème inconnu : %s ; permis : %s" % (theme, ", ".join(THEMES)))
    return _ecrire(S, _rayons(S, alea, (theme,), niveau, butin, desordre, poste, dense), lampes)


def reserve(v, x, y, z, l, p, themes=("conserves", "vetements"), niveau=2, butin=None, desordre=2, lampes=False, vider=False, alea=None, dense=1.0, regl=None):
    """Arrière-boutique : une rangée sur deux de chaque thème, une palette ou un frigo."""
    S, alea, butin = _debut(v, x, y, z, l, p, butin, vider, alea, regl)
    themes = (themes,) if isinstance(themes, str) else tuple(themes)
    P = _rayons(S, alea, themes, niveau, butin, desordre, False, dense, machine=("t1_palette_cartons",) if S.surface > 34 and butin > 3 else ())
    return _ecrire(S, P, lampes)


def atelier(v, x, y, z, l, p, theme="atelier", niveau=2, butin=None, desordre=2, lampes=False, vider=False, alea=None, dense=1.0, regl=None):
    """Atelier ou garage : établis et étagères contre les murs, une machine au milieu si la place le permet."""
    S, alea, butin = _debut(v, x, y, z, l, p, butin, vider, alea, regl)
    m = [k for k in (("moteur_diesel", "touret_cable", "pompe_industrielle") if theme == "atelier" else ("moteur_diesel", "touret_cable"))]
    if alea.random() < 0.4:
        m = m[1:] + m[:1]
    P = _rayons(S, alea, (theme,), niveau, butin, desordre, True, dense, ilots=S.surface > 90, etablis=max(1, S.surface // 40), machine=m if S.surface > 24 else ())
    return _ecrire(S, P, lampes)


# ------------------------------------------------------------------------------------------------ bureau
def _siege(P, axe, sens, face):
    """Case (0 ou 1) devant l'écran d'un bureau de deux cases qui montre `face`."""
    return 0 if VEC[GAUCHE[face]][0 if axe == "x" else 1] > 0 else 1


def bureau(v, x, y, z, l, p, niveau=2, style="civil", butin=None, desordre=2, lampes=False, vider=False, alea=None, postes=None, regl=None):
    """Bureaux avec leur chaise, classeurs et étagères aux murs, un poste renversé. style : civil ou militaire. postes : nombre de bureaux (rien : selon la taille)."""
    S, alea, butin = _debut(v, x, y, z, l, p, butin, vider, alea, regl)
    mil = style == "militaire"
    B0 = ("bureau_militaire", "bureau_militaire", "bureau_metal") if mil else ("bureau_travail", "bureau_travail", "bureau_travail", "bureau_metal")
    postes = postes or max(1, min(10, round(S.surface / 13)))
    best = None
    for _ in range(14):
        P, faits = Plan(S, alea), []
        lieux = []
        for axe, sens in SENS:
            U, L_ = (S.l, S.p) if axe == "x" else (S.p, S.l)
            f = SENS[axe, sens]
            c1, c2 = _siege(P, axe, sens, f), _siege(P, axe, -sens, OPP[f])
            for u in range(U - 1):
                for w in range(L_):
                    au_mur = w == (0 if sens > 0 else L_ - 1)
                    if au_mur:
                        lieux.append((2.0, "mur", axe, u, w, sens, c1, c2))
                        if min(S.l, S.p) > 3:
                            lieux.append((2.6, "dos", axe, u, w, sens, c1, c2))
                    elif S.surface > 40 and min(S.l, S.p) > 6 and sens > 0:
                        lieux.append((3.4, "face", axe, u, w, sens, c1, c2))
        lieux = sorted(lieux, key=lambda q: -q[0] - float(alea.random()) * 2.2)
        sens_choisi = None
        for _, genre, axe, u, w, sens, c1, c2 in lieux:
            if len(faits) >= postes:
                break
            if sens_choisi and genre == "face" and axe != sens_choisi:
                continue
            b1 = b2 = B0[int(alea.integers(len(B0)))]
            if genre == "mur":
                r = P.ensemble([(b1, 0, 0, False, {"dos": True}), ("chaise_bureau", c1, 1, True, {"devant": None, "role": "siege"})], axe, u, w, sens, "poste")
            elif genre == "dos":
                r = P.ensemble([("chaise_bureau", c2, 0, False, {"devant": None, "role": "siege"}), (b1, 0, 1, True, {"devant": "un"})], axe, u, w, sens, "poste")
            else:
                r = P.ensemble([("chaise_bureau", c2, 0, False, {"devant": None, "role": "siege"}), (b1, 0, 1, True, {"devant": "un"}), (b2, 0, 2, False, {"devant": "un"}),
                                ("chaise_bureau", c1, 3, True, {"devant": None, "role": "siege"})], axe, u, w, sens, "poste")
                sens_choisi = axe if r else sens_choisi
            if r:
                faits += [o for o in r if o.role == "poste"]
        libre = S.libre & ~P.pris
        carre = libre & libre >> 1 & libre >> S.W & libre >> S.W + 1
        P.note = 2.0 * len(faits) + 0.1 * bin(carre).count("1") + float(alea.random())
        if best is None or P.note > best.note:
            best = P
    P = best
    # rangements : classeurs par deux ou trois, une ou deux étagères, le reste selon la place
    n = max(1, S.surface // 14)
    ancre = None
    for i in range(n + 1):
        k = P.contre(("classeur_metal", "classeur_ouvert", "classeur_metal")[i % 3], pres=ancre, serre=1.3)
        ancre = ancre or (_centre(k, S) if k else None)
    for _ in range(max(1, S.surface // 30)):
        P.contre("etagere_archives", serre=1.2)
    reste = (["table_tactique", "fontaine_eau"] if mil else ["photocopieur", "fontaine_eau", "plante_pot", "plante_morte"])[:max(1, S.surface // 16)]
    for m in reste:
        P.contre(m, serre=0.8)
    P.coin(["cartons_archives"], devant="un")
    P.coin(["poubelle_bureau"], devant="un")
    a = _anciens("militaire" if mil else "archives", niveau)
    if butin > 3 and a:
        P.coin([a[int(alea.integers(len(a)))]], role="ancien", devant="un")
    # désordre : un poste renversé avec sa chaise, un classeur couché, papiers
    tomb = []
    if desordre > 1:
        l = [o for o in P.o if o.role == "poste"]
        for o in sorted(l, key=lambda o: -_vu(S, o))[:1 if desordre < 3 else 2]:
            if len(l) > 1:
                q = P.change(o, "bureau_militaire_renverse" if mil else "bureau_renverse", role="tombe")
                tomb.append(q)
                s_ = min([k for k in P.o if k.role == "siege"], key=lambda k: _dist(S, k, _centre(q, S)), default=None)
                if s_:
                    P.change(s_, "chaise_bureau_renversee")
        _, t2 = _abimer(P, alea, 2 if S.surface > 24 else 0, lambda n_: None, lambda n_: "classeur_tombe", lambda o: o.nom.startswith("classeur_") and o.nom != "classeur_tombe")
        tomb += t2
        if S.surface > 20:
            P.coin(["cartons_eventres"], pres=_centre(tomb[0], S) if tomb else None, rayon=4, role="pres", devant="un")
    for q in tomb:
        P.traine("papiers_au_sol", 3 if S.surface > 45 else 2 if S.surface > 20 else 1, _centre(q, S), 2)
    P.traine("papiers_au_sol", S.surface // 30, S.entree, 6)
    for m in (("ecran_mural", "tableau_liege", "horloge_murale") if mil else ("tableau_blanc", "tableau_liege", "horloge_murale", "cadre_mural"))[:1 + S.surface // 14]:
        P.accroche(m, j=2 if m == "horloge_murale" else 1)
    _butin(P, alea, niveau, butin)
    return _ecrire(S, P, lampes)


# ------------------------------------------------------------------------------------------------ dortoir, infirmerie
def _lits(S, alea, motif, essais=16, maxi=16):
    """Lits la tête au mur. motif(n) : ce qui suit le n-ième lit le long du mur : liste de (nom, options) d'une case de large, le premier qui tient ; largeur 1. Garde le meilleur essai."""
    best = None
    for t in range(essais):
        P, n = Plan(S, alea), 0
        murs = P.cotes()
        murs = [murs[i] for i in alea.permutation(4)]
        murs.sort(key=lambda q: -q[3] - float(alea.random()) * 3)
        for axe, w, sens, U in murs[:2 if min(S.l, S.p) >= 6 else 1] + (murs[2:] if t % 4 == 3 else []):
            u, u1 = int(alea.integers(2)), U - 1
            while u <= u1 and n < maxi:
                nom = motif(n, None)
                o = P.rang(nom, axe, u, w, sens, dos=True, devant="tout", role="lit")
                if o is None:
                    u += 1
                    continue
                n += 1
                for q, k in motif(n, u):
                    if P.rang(q, axe, u + 1, w, sens, **dict({"dos": True, "devant": "tout"}, **k)):
                        break
                u += 2
        libre = S.libre & ~P.pris
        carre = libre & libre >> 1 & libre >> S.W & libre >> S.W + 1
        P.note = 2.0 * n + 0.25 * bin(carre).count("1") + 0.3 * len(P.o) + float(alea.random())
        if best is None or P.note > best.note:
            best = P
    return best


def dortoir(v, x, y, z, l, p, niveau=None, style="militaire", butin=None, desordre=2, lampes=False, vider=False, alea=None, regl=None):
    """Lits superposés la tête au mur, un casier ou un chevet entre deux, casiers en rang, un casier couché. style : militaire ou civil."""
    S, alea, butin = _debut(v, x, y, z, l, p, butin, vider, alea, regl)
    mil = style == "militaire"
    niveau = niveau or (4 if mil else 2)
    cas = ("casier_militaire", "casier_militaire_ouvert") if mil else ("table_chevet", "table_chevet")
    vieux = [k for k in (("t4_cantine", "t4_sac_marin", "t4_paquetage", "t4_cantine_ouverte") if niveau > 3 else ("t3_sac_tactique",) if niveau > 2 else ("t2_malle", "t2_valise", "t2_sac_sport", "t1_valise_ouverte"))
             if k in CONT]

    def motif(n, u):
        if u is None:
            return "lit_superpose_bois" if mil or n % 3 != 2 else "lit_simple"
        if n % 3 == 0 and vieux:
            return [(vieux[n // 3 % len(vieux)], {"role": "ancien"}), (cas[0], {})]
        return [(cas[n % 2], {}), ("table_chevet", {})]
    P = _lits(S, alea, motif)
    vx = [o for o in P.o if o.role == "ancien"]
    for o in vx[max(1, butin // 3):]:                                    # pas trop de conteneurs d'avant
        P.retire(o)
    ancre = None
    for i in range(max(1, S.surface // 14)):
        k = P.contre(("casier_militaire", "casier_militaire", "casier_militaire_ouvert")[i % 3] if mil else ("armoire_chambre", "casiers_ecole", "casiers_ecole_ouverts")[i % 3], pres=ancre, serre=1.4)
        ancre = ancre or (_centre(k, S) if k else None)
    if S.surface > 26:
        P.contre("etagere_vetements", serre=1.0)
    if S.surface > 44:
        P.milieu([("table_cuisine", 0, 1, False, {"devant": None}), ("chaise_bois", 0, 0, False, {"devant": None}), ("chaise_bois", 1, 2, True, {"devant": None})])
    tomb = []
    if desordre > 1:
        _, tomb = _abimer(P, alea, desordre, lambda n_: None, lambda n_: "casier_militaire_tombe" if mil else None, lambda o: o.nom.startswith("casier_militaire") and not o.nom.endswith("tombe"))
        for q in tomb:
            P.traine("jonchee[taille=petit]", 2, _centre(q, S), 2)
        P.coin(["cartons_eventres"], devant="un", role="pres")
        if S.surface > 30:
            P.coin(["chaise_bois_renversee"], devant=None)
    P.traine("jonchee[taille=petit]", 1 + S.surface // 40, (S.l / 2, S.p / 2), 9)
    P.accroche("horloge_murale", j=2)
    _butin(P, alea, niveau, butin)
    return _ecrire(S, P, lampes)


def infirmerie(v, x, y, z, l, p, niveau=3, butin=None, desordre=2, lampes=False, vider=False, alea=None, regl=None):
    """Lits à barrières la tête au mur (perfusion, moniteur, paravent), armoires à pharmacie et étagère médicale en face, un lit basculé, chariot renversé."""
    S, alea, butin = _debut(v, x, y, z, l, p, butin, vider, alea, regl)

    def motif(n, u):
        if u is None:
            return "lit_hopital"
        return [("paravent_hopital", {"lateral": True}), ("pied_perfusion", {})] if n % 2 == 0 else [(("moniteur_medical", {}) if n % 4 == 1 else ("pied_perfusion", {})), ("pied_perfusion", {})]
    P = _lits(S, alea, _sans_lateral(motif), maxi=max(1, min(8, S.surface // 9)))
    for o in [o for o in P.o if o.nom == "pied_perfusion"][1::2]:        # un pied sur deux devient un paravent entre deux lits, si la place le permet
        avant = P.copie()
        P.retire(o)
        f = GAUCHE[o.face]
        a, b = VEC[o.face]
        if not P.mets("paravent_hopital", o.a + min(0, a), o.b + min(0, b), f, devant=None):
            P.reprendre(avant)
    ancre = None
    for m in ("armoire_pharmacie", "etagere_medicale", "armoire_pharmacie", "etagere_medicale", "etagere_medicale")[:2 + S.surface // 28]:
        k = P.contre(m, pres=ancre, serre=1.3)
        ancre = ancre or (_centre(k, S) if k else None)
    k = P.contre("lavabo_colonne", serre=0.6)
    if k:
        a, b = _centre(k, S)
        P.mets("miroir_mural", k.a, k.b, k.face, j=1, dos=True, devant=None)
    if S.surface > 34:
        P2 = P.copie()
        k = P.contre("bureau_travail", serre=1.0, role="poste")
        if k:
            axe, sens = [q for q, f in SENS.items() if f == k.face][0]
            u, w = (k.a, k.b) if axe == "x" else (k.b, k.a)
            if not P.rang("chaise_bureau", axe, u + _siege(P, axe, sens, k.face), w + sens, -sens, devant=None, role="siege"):
                P.reprendre(P2)
    pen, tomb = [], []
    if desordre:
        pen, tomb = _abimer(P, alea, desordre if S.surface > 24 else 1, lambda n_: "etagere_medicale_penchee", lambda n_: "etagere_medicale_tombee" if desordre > 2 else None, lambda o: o.nom == "etagere_medicale")
    if desordre > 1:
        l = [o for o in P.o if o.nom == "lit_hopital"]
        if len(l) > 1:
            tomb.append(P.change(max(l, key=lambda o: _vu(S, o) + float(alea.random())), "lit_hopital_renverse", role="lit_tombe"))
        if S.surface > 20:
            k = P.milieu([("chariot_soins_renverse", 0, 0, False, {"devant": "un"})], role="tombe") or P.coin(["chariot_soins_renverse"], devant="un", role="tombe")
            tomb += [k[0] if isinstance(k, list) else k] if k else []
        for q in tomb[-1:]:
            P.coin(["cartons_medicaux_eventres"], pres=_centre(q, S), rayon=4, role="pres", devant="un")
    a = _anciens("medicale", niveau)
    if butin > 2 and a:
        P.coin([a[int(alea.integers(len(a)))]], role="ancien", devant="un")
    if S.surface > 26:
        P.coin(["fauteuil_roulant_renverse" if desordre > 1 and alea.random() < 0.5 else "fauteuil_roulant"], devant=None)
    for q in tomb:
        P.traine("papiers_au_sol", 2, _centre(q, S), 2)
    P.accroche("horloge_murale", j=2)
    _butin(P, alea, niveau, butin)
    return _ecrire(S, P, lampes)


def _sans_lateral(motif):
    """Le long du mur, on pose d'abord un pied à perfusion là où viendra peut-être un paravent."""
    def f(n, u):
        r = motif(n, u)
        return r if u is None else [(q, k) for q, k in r if not k.get("lateral")]
    return f


# ------------------------------------------------------------------------------------------------ cuisine
def _tablees(P, S, alea, maxi):
    """Tables de quatre alignées (3 cases de profondeur, une allée entre deux) ; garde l'alignement qui en loge le plus. Renvoie leur nombre."""
    c = lambda d, w, t: ("chaise_bois", d, w, t, {"devant": None, "role": "siege"})  # noqa: E731
    best = None
    for axe in ("x", "z"):
        U, L_ = (S.l, S.p) if axe == "x" else (S.p, S.l)
        for u0 in range(3):
            for w0 in range(4):
                q, n = P.copie(), 0
                for w in range(w0, L_ - 2, 4):
                    for u in range(u0, U - 1, 3):
                        if n < maxi and q.ensemble([("table_cuisine", 0, 1, False, {"devant": None}), c(0, 0, False), c(1, 0, False), c(0, 2, True), c(1, 2, True)], axe, u, w, 1, "table"):
                            n += 1
                l = S.libre & ~q.pris
                note = n + 0.02 * bin(l & l >> 1 & l >> S.W & l >> S.W + 1).count("1") + float(alea.random()) * 0.4
                if n and (best is None or note > best[0]):
                    best = note, q, n
    if best is None:
        return 0
    P.reprendre(best[1])
    s_ = [o for o in P.o if o.role == "siege"]                           # quelques places vides
    for i in alea.permutation(len(s_))[:len(s_) // 6]:
        P.retire(s_[int(i)])
    return best[2]


def cuisine(v, x, y, z, l, p, niveau=2, style="maison", butin=None, desordre=2, lampes=False, vider=False, alea=None, regl=None):
    """Plan de travail le long d'un mur (évier sous la fenêtre, plaques et hotte, placards hauts, frigo au bout), table et chaises, un meuble cassé. style : maison ou collective."""
    S, alea, butin = _debut(v, x, y, z, l, p, butin, vider, alea, regl)
    grand = style == "collective"
    best = None
    for axe, w, sens, U in Plan(S, alea).cotes():
        for t in range(3):
            P, bon = Plan(S, alea), []
            for u in range(U):
                if P.rang("cuisine_meuble_bas", axe, u, w, sens, dos=True, devant="tout", essai=True):
                    bon.append(u)
            suite, s_ = [], []
            for u in bon:
                s_ = s_ + [u] if s_ and u == s_[-1] + 1 else [u]
                if len(s_) > len(suite):
                    suite = list(s_)
            suite = suite[:12 if grand else 9]
            if not suite:
                continue
            f = SENS[axe, sens]
            vit = [u for u in suite if S.vitre & S.vers(S.bit(u, w) if axe == "x" else S.bit(w, u), OPP[f])]
            haut = [u for u in suite if P.rang("refrigerateur", axe, u, w, sens, dos=True, devant="tout", essai=True)]
            role = {}
            bouts = [u for u in (suite[0], suite[-1]) if u in haut]
            if bouts and len(suite) > 2:
                role[bouts[int(alea.integers(len(bouts)))]] = "refrigerateur_ouvert" if desordre > 1 and alea.random() < 0.5 else "refrigerateur"
            autres = [u for u in suite if u not in role]
            if autres:
                e = min(autres, key=lambda u: (abs(u - (sum(vit) / len(vit) if vit else suite[len(suite) // 2])), float(alea.random())))
                role[e] = "cuisine_evier"
                pl = [u for u in autres if u not in role and u not in vit and abs(u - e) > 1] or [u for u in autres if u not in role]
                for u in sorted(pl, key=lambda u: abs(abs(u - e) - 2) + float(alea.random()))[:2 if grand else 1]:
                    role[u] = "cuisine_plaques"
                if desordre > 1:
                    b = [u for u in autres if u not in role]
                    if b:
                        role[b[int(alea.integers(len(b)))]] = "cuisine_meuble_casse"
            pose = {}
            for u in suite:
                pose[u] = P.rang(role.get(u, "cuisine_meuble_bas"), axe, u, w, sens, dos=True, devant="tout", role="plan")
            for u in suite:                                              # au-dessus, hors fenêtres et frigo
                n = role.get(u, "")
                if pose[u] and u not in vit and not n.startswith("refrigerateur") and (n == "cuisine_plaques" or alea.random() < 0.8):
                    P.rang("cuisine_hotte" if n == "cuisine_plaques" else "cuisine_meuble_haut", axe, u, w, sens, j=2, dos=True, devant=None, role="haut")
            P.note = min(len(suite), 7) + (2.5 if vit else 0) + float(alea.random()) - 0.4 * abs(len(suite) - 6)
            if best is None or P.note > best.note:
                best = P
    P = best or Plan(S, alea)
    # tables : en lignes dans un réfectoire, une seule au milieu dans une maison
    n = 0 if grand and _tablees(P, S, alea, max(2, S.surface // 14)) else 1
    for i in range(n):
        ch = [("table_cuisine", 0, 1, False, {"devant": None}), ("chaise_bois", 0, 0, False, {"devant": None, "role": "siege"}), ("chaise_bois", 1, 2, True, {"devant": None, "role": "siege"})]
        ch += [("chaise_bois", 1, 0, False, {"devant": None, "role": "siege"})] if alea.random() < 0.6 else []
        r = P.milieu(ch, role="table") or P.milieu(ch[:2], role="table", marge=0)
        if r is None:
            r = P.contre("table_cuisine", devant=None)
        if r is None:
            break
    if desordre > 1:
        s_ = [o for o in P.o if o.role == "siege"]
        if len(s_) > 1:
            q = P.change(s_[int(alea.integers(len(s_)))], "chaise_bois_renversee")
            P.traine("jonchee[taille=petit]", 1, _centre(q, S), 2)
        if (desordre > 2 or grand) and S.surface > 24:
            P.coin(["refrigerateur_tombe"], devant="un", role="tombe")
    for _ in range(max(1 if S.surface > 14 else 0, S.surface // 26)):
        P.contre("etagere_conserves", serre=1.2)
    if desordre:
        _abimer(P, alea, desordre if grand and S.surface > 50 else 1, lambda n_: "etagere_conserves_penchee", lambda n_: "etagere_conserves_tombee", lambda o: o.nom == "etagere_conserves")
    if not grand and S.surface > 18 and alea.random() < 0.5:
        P.contre("machine_a_laver", serre=1.0)
    P.coin(["t1_poubelle_cuisine" if niveau < 3 and butin > 2 else "poubelle_bureau"], role="ancien" if niveau < 3 and butin > 2 else "", devant="un")
    a = _anciens("conserves", niveau)
    if butin > 4 and a:
        P.coin([a[int(alea.integers(len(a)))]], role="ancien", devant="un")
    if S.surface > 12:
        P.coin(["cartons_eventres" if desordre > 1 else "cartons_archives"], devant="un")
    P.traine("jonchee[taille=petit]", 1 + S.surface // 40, (S.l / 2, S.p / 2), 9)
    P.accroche("horloge_murale", j=2)
    _butin(P, alea, niveau, butin)
    return _ecrire(S, P, lampes, "lampe")


# ------------------------------------------------------------------------------------------------ serveurs
def salle_serveurs(v, x, y, z, l, p, niveau=5, butin=None, desordre=2, lampes=False, vider=False, alea=None, regl=None):
    """Baies en rangées face aux allées, câbles au plafond et au sol, un poste de contrôle, une baie couchée en travers."""
    S, alea, butin = _debut(v, x, y, z, l, p, min(6, max(2, round(int(l) * int(p) / 14))) if butin is None and not vider else butin, vider, alea, regl)
    P = _rangees(S, alea, "baie_serveurs", large=1, maxi=44, longueur=9)
    lignes = {}
    for o in P.o:
        lignes.setdefault(o.role, []).append(o)
    if S.surface >= 24:                                                  # le poste de contrôle prend la place de baies, près de l'entrée
        murs = sorted([o for o in P.o if not S.vers(o.pied, OPP[o.face]) & ~S.dur[0]], key=lambda o: _dist(S, o, S.entree))
        for o in murs[:10]:
            axe, sens = [q for q, f in SENS.items() if f == o.face][0]
            u, w = (o.a, o.b) if axe == "x" else (o.b, o.a)
            for d in (0, -1):
                q = [k for k in P.o if k.face == o.face and ((k.a, k.b) if axe == "x" else (k.b, k.a)) in ((u + d, w), (u + d + 1, w))]
                avant = P.copie()
                for k in q:
                    P.retire(k)
                b = P.rang("bureau_travail", axe, u + d, w, sens, dos=True, role="poste")
                if b and P.rang("chaise_bureau", axe, u + d + _siege(P, axe, sens, o.face), w + sens, -sens, devant=None, role="siege"):
                    P.rang("ecran_mural_casse" if desordre > 1 and alea.random() < 0.5 else "ecran_mural", axe, u + d, w, sens, j=1, dos=True, devant=None)
                    break
                P.reprendre(avant)
            else:
                continue
            break
    _, tomb = _abimer(P, alea, desordre, lambda n: None, lambda n: "baie_serveurs_tombee" if n == "baie_serveurs" else None, lambda o: o.nom == "baie_serveurs" and o.role != "poste")
    for o in [o for o in P.o if o.nom == "baie_serveurs"]:
        r = float(alea.random())
        if r < 0.38:
            P.change(o, "baie_serveurs_ouverte" if r < 0.16 else "baie_serveurs_eteinte")
    for q in tomb:
        P.traine("cables_au_sol", 3 if S.surface > 40 else 2, _centre(q, S), 2)
        P.traine("papiers_au_sol", 1, _centre(q, S), 2)
    P.traine("cables_au_sol", S.surface // 30, (S.l / 2, S.p / 2), 9)
    if desordre > 1 and S.surface > 30:
        P.coin(["cartons_eventres", "gaine_tombee"], devant="un")
    if S.surface > 45:
        P.contre("etagere_archives_vide", serre=1.0)
        P.contre("armoire_electrique", serre=1.0)
    if niveau > 4 and butin > 2:
        a = [k for k in (("t6_baie_serveurs", "t6_brouilleur") if niveau > 5 else ("t5_caisse_transmissions", "t5_bloc_batteries")) if k in CONT]
        P.coin(a, role="ancien", devant="un")
    if not tomb and desordre:
        P.coin(["dalle_plafond_tombee"], devant=None)
    _butin(P, alea, niveau, butin)
    r = _ecrire(S, P, False)
    for axe, o in {(("x" if o.face in ("south", "north") else "z"), o.b if o.face in ("south", "north") else o.a): (("x" if o.face in ("south", "north") else "z"), o) for o in P.o if o.nom.startswith("baie_serveurs")}.values():
        q = [k for k in P.o if k.nom.startswith("baie_serveurs") and (k.b == o.b if axe == "x" else k.a == o.a)]     # chemin de câbles au-dessus de chaque rangée
        a, b = min(k.a for k in q), max(k.a for k in q)
        c, d = min(k.b for k in q), max(k.b for k in q)
        n = 0
        for X in range(a, b + 1):
            for Z in range(c, d + 1):
                X_, Z_ = S.x + X, S.z + Z
                h = next((j for j in range(2, 12) if v.dedans(X_, y + j, Z_) and v.lire(X_, y + j, Z_) > 1), None)
                if h and h >= 3 and v.libre(X_, y + h - 1, Z_):
                    v.meuble(X_, y + h - 1, Z_, "chemin_cables", "south" if axe == "x" else "east")
                    n += 1
    if lampes:
        _lampes(S, P)
    return r


# ------------------------------------------------------------------------------------------------ salon, chambre, classe, magasin
def _cote_de(o):
    """(axe, sens, u, w) d'un objet posé le long d'un mur."""
    axe, sens = [q for q, f in SENS.items() if f == o.face][0]
    return (axe, sens, o.a, o.b) if axe == "x" else (axe, sens, o.b, o.a)


def salon(v, x, y, z, l, p, niveau=2, butin=None, desordre=2, lampes=False, vider=False, alea=None, regl=None):
    """Canapé et table basse face à la télé, bibliothèques (une renversée), fauteuil, plantes, cadres."""
    S, alea, butin = _debut(v, x, y, z, l, p, butin, vider, alea, regl)
    P, fait = Plan(S, alea), None
    lieux = [(axe, u, w, sens) for axe, w, sens, U in P.cotes() for u in range(U - 1)]
    for i in alea.permutation(len(lieux)):
        axe, u, w, sens = lieux[int(i)]
        for t, c in ((3, 5), (3, 4), (2, 4), (2, 3)):
            fait = P.ensemble([("meuble_tele", 0, 0, False, {"dos": True, "role": "poste"}), ("table_basse", 0, t, False, {"devant": None}), ("canape_use", 0, c, True, {"devant": "un"})], axe, u, w, sens)
            if fait:
                break
        if fait:
            break
    if not fait:
        P.contre("canape_use", devant="un")
        P.contre("meuble_tele")
    ancre = None
    for _ in range(1 + S.surface // 26):
        k = P.contre("bibliotheque", pres=ancre, serre=1.3)
        ancre = ancre or (_centre(k, S) if k else None)
    _, tomb = _abimer(P, alea, desordre if desordre < 3 else 2, lambda n: None, lambda n: "bibliotheque_renversee", lambda o: o.nom == "bibliotheque")
    c = _centre(fait[1], S) if fait else (S.l / 2, S.p / 2)
    for m in (("fauteuil_use",), ("plante_morte", "plante_pot"), ("lampadaire_salon",), ("fauteuil_use",), ("plante_renversee",))[:2 + S.surface // 16]:
        P.coin(m, pres=c if m[0].startswith("fauteuil") else None, rayon=4 if m[0].startswith("fauteuil") else 99, devant="un" if m[0].startswith("fauteuil") else None)
    if desordre > 1 and S.surface > 18:
        P.coin(["cartons_eventres"], pres=_centre(tomb[0], S) if tomb else None, rayon=5, devant="un", role="pres")
    for q in tomb:
        P.traine("papiers_au_sol", 2, _centre(q, S), 2)
    P.traine("jonchee[taille=petit]", 1 + S.surface // 45, c, 6)
    for m, j in (("cadre_mural", 1), ("horloge_murale", 2), ("cadre_mural", 1), ("tableau_liege", 1))[:1 + S.surface // 18]:
        P.accroche(m, j=j)
    _butin(P, alea, niveau, butin)
    return _ecrire(S, P, lampes, "lampe")


GROS = ("armoire_chambre", "bibliotheque", "velo_abandonne", "canape_use", "bureau_chambre", "armoire_renversee", "portant_vetements")       # un seul de chaque dans un grenier
_RIEN, _UN = {"devant": None}, {"devant": "un"}
TAS = (                                                                  # au milieu d'un grand grenier, là où l'on tient debout : ce qu'on a posé et jamais rangé
    [("etagere_vetements", 0, 0, False, _UN), ("cartons_archives", 2, 0, False, _RIEN), ("cartons_eventres", 1, 2, False, _RIEN)],
    [("canape_use", 0, 0, False, _UN), ("cartons_archives", 2, 0, False, _RIEN), ("bureau_chambre", 0, 2, True, _UN)],
    [("armoire_renversee", 0, 0, False, _UN), ("cartons_archives", 2, 1, False, _RIEN), ("chaise_bois_renversee", 2, 0, False, _RIEN)],
    [("etagere_garage", 0, 0, False, _UN), ("cartons_archives", 2, 0, False, _RIEN), ("velo_abandonne", 0, 2, True, _RIEN)],
    [("lit_enfant", 0, 0, False, _RIEN), ("cartons_archives", 1, 0, False, _RIEN), ("fauteuil_use", 2, 0, False, _UN)])
PETITS = ("fauteuil_use", "table_chevet", "chaise_bois_renversee", "lampadaire_salon", "plante_morte", "chaise_bois")


def grenier(v, x, y, z, l, p, niveau=2, butin=None, desordre=2, lampes=False, vider=False, alea=None, regl=None):
    """Ce qu'une famille monte au grenier : une étagère de linge, une autre d'outils, une bibliothèque renversée, un vieux fauteuil, un vélo, des cartons de souvenirs. Jamais deux fois le même gros meuble."""
    S, alea, butin = _debut(v, x, y, z, l, p, butin, vider, alea, regl)
    P, faits = Plan(S, alea), []
    gros, petits = list(GROS), list(PETITS)
    alea.shuffle(gros)
    alea.shuffle(petits)
    seconde = ("etagere_garage", "etagere_conserves", "etagere_garage_penchee")[int(alea.integers(3))]
    n, c = S.surface, None
    if n > 58:
        for i in alea.permutation(len(TAS)):
            t = P.milieu(TAS[int(i)], role="tas")
            if t:
                faits += [_centre(o, S) for o in t]
                c = faits[-1]
                gros = [m for m in gros if m not in [o.nom for o in t]]
                break
    for nom in ["etagere_vetements", "bibliotheque_renversee"] + ([seconde] if n > 44 else []) + gros[:1 + min(3, n // 34)] + petits[:1 + min(3, n // 40)]:
        o = P.contre(nom, ecart=faits, serre=0.25, devant="un")
        if o:
            faits.append(_centre(o, S))
            if nom == "bibliotheque_renversee":
                P.traine("jonchee[taille=petit]", 2, faits[-1], 2)
    for nom in ("cartons_archives", "cartons_eventres", "cartons_archives", "chaise_bois_renversee")[:2 + min(2, n // 44)]:      # le tas de cartons ouvert pour chercher quelque chose
        o = P.coin([nom], pres=c, rayon=3 if c else 99, devant="un")
        c = c or (_centre(o, S) if o else None)
    P.traine("papiers_au_sol", 1 + (n > 40), c or (S.l / 2, S.p / 2), 2)
    P.traine("jonchee[taille=petit]", 1 + n // 60, (S.l / 2, S.p / 2), 8)
    _butin(P, alea, niveau, butin)
    return _ecrire(S, P, lampes, "lampe")


def chambre(v, x, y, z, l, p, niveau=2, butin=None, desordre=2, lampes=False, vider=False, alea=None, regl=None):
    """Lit la tête au mur et ses chevets, armoire (parfois tombée), petit bureau, vêtements et cartons."""
    S, alea, butin = _debut(v, x, y, z, l, p, butin, vider, alea, regl)
    P = Plan(S, alea)
    lits = ["lit_defait", "lit_double"] if S.surface > 13 else ["lit_simple"]
    if desordre < 2 or alea.random() < 0.35:
        lits.reverse()
    for m in lits + ["lit_simple"]:
        o = P.contre(m, devant="un", serre=-0.4, role="lit")
        if o:
            axe, sens, u, w = _cote_de(o)
            w = w if sens > 0 else w + 1
            for d in (-1, 2 if m != "lit_simple" else 1):
                P.rang("table_chevet", axe, u + d, w, sens, dos=True, devant="un")
            break
    if desordre > 1 and S.surface > 24 and alea.random() < 0.5:
        k = P.contre("armoire_renversee", devant="un", role="tombe")
    else:
        k = P.contre("armoire_chambre", serre=1.2)
    if S.surface > 20:
        avant, b = P.copie(), P.contre("bureau_chambre", role="poste")
        if b:
            axe, sens, u, w = _cote_de(b)
            if not P.rang("chaise_bois", axe, u + _siege(P, axe, sens, b.face), w + sens, -sens, devant=None, role="siege"):
                P.reprendre(avant)
    if S.surface > 38:
        P.contre(("etagere_vetements", "bibliotheque", "portant_vetements")[int(alea.integers(3))])
    if S.surface > 46:
        P.contre("lit_enfant", devant="un", role="lit")
    if desordre > 1:
        P.coin(["cartons_eventres"], pres=_centre(k, S) if k else None, rayon=5, devant="un", role="pres")
        if S.surface > 24:
            P.coin(["chaise_bois_renversee"], devant=None)
    P.coin(["plante_morte", "poubelle_bureau"], devant=None)
    P.traine("jonchee[taille=petit]", 1 + S.surface // 24, _centre(k, S) if k else (S.l / 2, S.p / 2), 4)
    for m, j in (("cadre_mural", 1), ("miroir_mural", 1), ("horloge_murale", 2))[:1 + S.surface // 18]:
        P.accroche(m, j=j)
    _butin(P, alea, niveau, butin)
    return _ecrire(S, P, lampes, "lampe")


def classe(v, x, y, z, l, p, niveau=1, butin=None, desordre=2, lampes=False, vider=False, alea=None, regl=None):
    """Tableau, bureau du maître, pupitres en rangs face au tableau, casiers et bibliothèque au fond."""
    S, alea, butin = _debut(v, x, y, z, l, p, butin, vider, alea, regl)
    best, vide = None, {"devant": None}
    for axe, w, sens, U in Plan(S, alea).cotes():
        L_ = S.p if axe == "x" else S.l
        for t in range(2):
            P, n = Plan(S, alea), 0
            m = U // 2 - 1
            tab = P.rang("tableau_blanc", axe, m, w, sens, j=1, dos=True, devant=None) or P.rang("tableau_blanc", axe, max(0, m - 2), w, sens, j=1, dos=True, devant=None)
            P.ensemble([("chaise_ecole", 1, 1, False, vide), ("bureau_metal", 0, 2, True, {"devant": "un", "role": "poste"})], axe, max(0, m - 1), w, sens)
            for d in range(4, L_ - 1, 2 if L_ < 10 else 3):
                for u in range(t, U, 2 if U < 7 else 3):
                    for e in ((0,) if U < 7 else (0, 1)):
                        if P.ensemble([("pupitre_ecole", e, d, False, vide), ("chaise_ecole", e, d + 1, True, vide)], axe, u, w, sens, "eleve"):
                            n += 1
            P.note = n + (4 if tab else 0) + float(alea.random())
            if best is None or P.note > best.note:
                best = P
    P, eleves = best or Plan(S, alea), []
    eleves = [o for o in P.o if o.nom == "chaise_ecole" and o.role == "eleve"]
    for i in alea.permutation(len(eleves))[:len(eleves) // 5 if desordre else 0]:       # chaises manquantes ou renversées
        q = eleves[int(i)]
        if alea.random() < 0.6:
            P.change(q, "chaise_bois_renversee")
        else:
            P.retire(q)
    ancre = None
    for m in ("casiers_ecole", "casiers_ecole_ouverts", "bibliotheque", "casiers_ecole", "bibliotheque", "etagere_archives")[:2 + S.surface // 22]:
        k = P.contre(m, pres=ancre, serre=1.3)
        ancre = ancre or (_centre(k, S) if k else None)
    _, tomb = _abimer(P, alea, min(2, desordre), lambda n: None, lambda n: "bibliotheque_renversee", lambda o: o.nom == "bibliotheque")
    if desordre > 1:
        P.coin(["cartons_eventres"], pres=_centre(tomb[0], S) if tomb else None, rayon=6, devant="un", role="pres")
    for q in tomb:
        P.traine("papiers_au_sol", 2, _centre(q, S), 2)
    P.traine("papiers_au_sol", 1 + S.surface // 30, (S.l / 2, S.p / 2), 6)
    P.accroche("horloge_murale", j=2)
    P.accroche("tableau_liege")
    _butin(P, alea, niveau, butin)
    return _ecrire(S, P, lampes)


def magasin(v, x, y, z, l, p, niveau=1, butin=None, desordre=2, lampes=False, vider=False, alea=None, regl=None):
    """Rayons en allées, à moitié vides, un couché, caisse près de la porte, vitrine froide, chariot abandonné."""
    S, alea, butin = _debut(v, x, y, z, l, p, butin, vider, alea, regl)
    P = _rangees(S, alea, "rayon_magasin", large=1, maxi=max(4, S.surface // 5), longueur=6)
    _, tomb = _abimer(P, alea, desordre, lambda n: None, lambda n: "rayon_magasin_tombe", lambda o: o.nom == "rayon_magasin")
    for o in [o for o in P.o if o.nom == "rayon_magasin"]:
        if alea.random() < 0.45:
            P.change(o, "rayon_magasin_vide")
    if S.surface > 16:
        P.contre("caisse_supermarche", pres=S.entree, devant="un", role="poste", dos=False)
    if S.surface > 24:
        P.contre("vitrine_refrigeree")
    P.coin(["chariot_courses"], pres=S.entree, rayon=6, devant=None)
    for q in tomb:
        P.coin(["cartons_eventres"], pres=_centre(q, S), rayon=4, devant="un", role="pres")
        P.traine("jonchee[taille=petit]", 2, _centre(q, S), 2)
    P.coin(["cartons_archives"], devant="un")
    P.traine("papiers_au_sol", 1 + S.surface // 50, (S.l / 2, S.p / 2), 8)
    _butin(P, alea, niveau, butin)
    return _ecrire(S, P, lampes)


# ------------------------------------------------------------------------------------------------ hall, couloir
def _rang_de(P, nom, n, murs="nsoe", **k):
    """n petits meubles identiques serrés le long d'un mur ; None si ça ne tient pas."""
    lieux = [(axe, u, w, sens) for axe, w, sens, U in P.cotes(murs) for u in range(U - n + 1)]
    for i in P.alea.permutation(len(lieux)):
        axe, u, w, sens = lieux[int(i)]
        q = P.ensemble([(nom, d, 0, False, dict({"dos": True, "devant": "un"}, **k)) for d in range(n)], axe, u, w, sens)
        if q:
            return q
    return None


def hall(v, x, y, z, l, p, niveau=2, butin=None, desordre=2, lampes=False, vider=False, alea=None, regl=None):
    """Accueil et salle d'attente : comptoir, sièges en rang, plantes, valises et cartons laissés, une table renversée. Le milieu reste ouvert."""
    S, alea, butin = _debut(v, x, y, z, l, p, butin, vider, alea, regl)
    P = Plan(S, alea)
    if S.regl.get("comptoir", True):
        lieux = [(axe, u, w, sens) for axe, w, sens, U in P.cotes() for u in range(max(0, U - 2))]
        for i in alea.permutation(len(lieux)):
            axe, u, w, sens = lieux[int(i)]
            if P.ensemble([("chaise_bureau", 1, 0, False, {"devant": None}), ("comptoir_accueil", 0, 2, False, {"devant": "un"}), ("comptoir_accueil", 1, 2, False, {"devant": "un"}), ("comptoir_accueil", 2, 2, False, {"devant": "un"})],
                          axe, u, w, sens, "poste"):
                break
    n = max(1, min(7, S.surface // 20))
    for i in range(n):
        _rang_de(P, "siege_gare", 3 if i % 2 == 0 else 2, role="siege", devant=None) or _rang_de(P, "siege_gare", 2, role="siege", devant=None)
    for m in ("plante_morte", "fontaine_eau", "plante_renversee", "poubelle_bureau", "photocopieur", "plante_pot")[:1 + S.surface // 18]:
        P.coin([m], devant=None)
    vieux = ["t1_valise_ouverte", "t2_valise", "t1_distributeur_snacks"] if niveau < 4 else ["t4_sac_marin"]
    if butin > 1 and S.regl.get("anciens", True):
        P.coin([vieux[int(alea.integers(len(vieux)))]], role="ancien", devant="un")
    for i in range(1 + S.surface // 60):
        P.coin(["cartons_eventres" if i % 2 == 0 else "cartons_archives"], devant="un", role="pres")
    if desordre > 1 and S.surface > 30:
        q = P.milieu([("table_renversee", 0, 0, False, {"devant": None})], role="decor") if S.surface < 140 else None
        q = q or P.coin(["chaise_bureau_renversee"], devant=None)
        q = q[0] if isinstance(q, list) else q
        if q:
            P.coin(["chaise_bois_renversee"], pres=_centre(q, S), rayon=3, devant=None)
            P.traine("papiers_au_sol", 2, _centre(q, S), 2)
        P.contre("classeur_tombe", devant="un", role="tombe")
    P.traine("papiers_au_sol", 1 + S.surface // 45, (S.l / 2, S.p / 2), 9)
    for m, j in (("tableau_liege", 1), ("horloge_murale", 2), ("ecran_mural", 1), ("cadre_mural", 1))[:1 + S.surface // 24]:
        P.accroche(m, j=j)
    _butin(P, alea, niveau, butin)
    return _ecrire(S, P, lampes)


COULOIRS = {                                                              # ce qui traîne le long des murs, du plus gros au plus petit
    "immeuble": ("velo_abandonne", "cartons_archives", "plante_morte", "cartons_eventres", "chaise_bois_renversee", "poubelle_bureau", "table_chevet", "fauteuil_use"),
    "hotel": ("chariot_linge", "fauteuil_use", "plante_morte", "cartons_eventres", "chaise_bois_renversee", "table_chevet", "plante_renversee", "lampadaire_salon"),
    "bureau": ("classeur_tombe", "photocopieur", "cartons_archives", "fontaine_eau", "chaise_bureau_renversee", "classeur_ouvert", "cartons_eventres", "plante_morte", "chaise_bureau"),
    "hopital": ("chariot_soins_renverse", "fauteuil_roulant", "lit_hopital", "cartons_medicaux_eventres", "pied_perfusion", "paravent_hopital", "fauteuil_roulant_renverse", "chaise_bureau"),
    "militaire": ("caisses_militaires_renversees", "casier_militaire", "cartons_archives", "casier_militaire_tombe", "chaise_metal", "armoire_electrique_ouverte", "cartons_eventres"),
    "prison": ("table_renversee", "cartons_eventres", "chaise_bois_renversee", "casier_militaire_tombe", "cartons_archives", "chaise_metal", "classeur_tombe"),
    "industrie": ("touret_cable", "etabli_outils", "armoire_electrique_ouverte", "cartons_archives", "pompe_industrielle", "cartons_eventres", "chaise_metal"),
    "ecole": ("casiers_ecole", "casiers_ecole_ouverts", "chaise_ecole", "cartons_eventres", "pupitre_ecole", "casiers_ecole", "plante_morte"),
}


def couloir(v, x, y, z, l, p, style="immeuble", niveau=2, butin=None, desordre=2, lampes=False, vider=False, alea=None, regl=None):
    """Couloir, palier, galerie : de quoi l'habiller le long des murs, sans gêner ; un objet tous les huit pas environ."""
    S, alea, butin = _debut(v, x, y, z, l, p, butin, vider, alea, regl)
    P, faits = Plan(S, alea), []
    if isinstance(style, str) and style not in COULOIRS:
        raise B.BlocInconnu("style inconnu : %s ; permis : %s" % (style, ", ".join(COULOIRS)))
    noms = COULOIRS[style] if isinstance(style, str) else tuple(style)   # ou une liste de meubles
    d = int(alea.integers(len(noms)))
    noms = noms[d:] + noms[:d]                                           # deux couloirs voisins ne commencent pas par le même objet
    for i in range(max(2, min(10, S.surface // S.regl.get("pas", 8)))):
        o = P.contre(noms[i % len(noms)], ecart=faits, serre=0.2, devant="un")
        if o:
            faits.append(_centre(o, S))
            if o.nom in ("cartons_eventres", "classeur_tombe", "table_renversee", "chariot_soins_renverse", "classeur_ouvert", "caisses_militaires_renversees"):
                P.traine("papiers_au_sol" if style in ("bureau", "hopital", "ecole") else "jonchee[taille=petit]", 2, faits[-1], 2)
    if desordre > 1 and S.surface > 36:
        P.traine("dalle_plafond_tombee", 1, (S.l / 2, S.p / 2), 12)
    P.traine("papiers_au_sol", 1 + S.surface // 60, (S.l / 2, S.p / 2), 14)
    for m, j in (("tableau_liege", 1), ("horloge_murale", 2)) if style in ("bureau", "ecole", "hopital") else (("cadre_mural", 1), ("cadre_mural", 1)) if style in ("hotel", "immeuble") else ():
        P.accroche(m, j=j)
    _butin(P, alea, niveau, butin)
    return _ecrire(S, P, lampes)


SCENES = {"grenier": grenier, "salon": salon, "chambre": chambre, "classe": classe, "magasin": magasin, "hall": hall, "couloir": couloir, "archives": archives, "reserve": reserve, "atelier": atelier, "bureau": bureau, "dortoir": dortoir, "infirmerie": infirmerie, "cuisine": cuisine, "salle_serveurs": salle_serveurs}


# ------------------------------------------------------------------------------------------------ contrôle
def _piece_au_hasard(alea, l, p, h=4):
    from volume import Volume
    v = Volume(l + 2, h + 2, p + 2, cave=1, nom="essai", graine=int(alea.integers(1 << 30)))
    v.boite(0, -1, 0, l + 1, -1, p + 1, "stone")
    v.piece(0, 0, 0, l + 1, h, p + 1, mur="stone_bricks", sol="smooth_stone", plafond="smooth_stone")
    cotes = [("n", l), ("s", l), ("o", p), ("e", p)]
    for t in range(1 + int(alea.random() < 0.55) + int(alea.random() < 0.2)):
        c, n = cotes[int(alea.integers(4))]
        u = 1 + int(alea.integers(n))
        q = {"n": (u, 0, "north"), "s": (u, p + 1, "south"), "o": (0, u, "west"), "e": (l + 1, u, "east")}[c]
        v.porte(q[0], 1, q[1], "spruce_door", q[2])
        v.entree(q[0], q[1], q[2])
    for t in range(int(alea.integers(4))):
        c, n = cotes[int(alea.integers(4))]
        u = 1 + int(alea.integers(n))
        q = {"n": (u, 0), "s": (u, p + 1), "o": (0, u), "e": (l + 1, u)}[c]
        if v.nom_de(q[0], 1, q[1]) == "minecraft:stone_bricks" and v.nom_de(q[0], 2, q[1]) == "minecraft:stone_bricks":
            v.boite(q[0], 2, q[1], q[0], 3, q[1], "glass_pane")
    return v


def _difficile(v, alea, l, p):
    """Poteaux, échelle vers une trappe, meubles déjà là, mur ouvert : ce que les vraies pièces ont de gênant."""
    loin = lambda x, z: all(abs(x - q["p"][0]) + abs(z - q["p"][2]) > 2 for q in v.notes["entrees"])  # noqa: E731
    for _ in range(int(alea.integers(4))):
        x, z = 1 + int(alea.integers(l)), 1 + int(alea.integers(p))
        if loin(x, z) and l > 4 and p > 4:
            v.boite(x, 1, z, x, 3, z, "stone_bricks")
    if alea.random() < 0.4 and l > 4:
        x = 1 + int(alea.integers(l))
        if loin(x, 1) and v.lire(x, 1, 1) == 1 and v.lire(x, 1, 0) > 1 and "door" not in v.nom_de(x, 1, 0) and "pane" not in v.nom_de(x, 2, 0):
            v.boite(x, 1, 1, x, 4, 1, "ladder[facing=south]")
            v.pose(x, 5, 1, "air")
    if alea.random() < 0.3 and l > 5:
        a = 2 + int(alea.integers(l - 4))
        v.boite(a, 1, p + 1, a + 2, 2, p + 1, "air")                     # large passage sans porte
        v.entree(a + 1, p + 1)
    for _ in range(int(alea.integers(3))):
        x, z = 1 + int(alea.integers(l)), 1 + int(alea.integers(p))
        if loin(x, z) and v.lire(x, 1, z) == 1 and l > 5 and p > 5:
            v.meuble(x, 1, z, "table_basse" if alea.random() < 0.5 else "plante_pot", FACES[int(alea.integers(4))])
    v.avis.clear()


def sys_argv():
    import sys
    return sys.argv[1:]


def essai(nombre=40, graine=1, dur=False):
    """Chaque scène dans des pièces de toutes tailles, portes et fenêtres au hasard : aucun défaut au contrôle de circulation, et le compte de conteneurs."""
    import time
    alea, bilan, faux = np.random.default_rng(graine), {}, []
    seuls = [q for q in sys_argv() if q in SCENES]
    lots = [("archives", {"theme": t, "niveau": n}) for t, n in zip(THEMES, (3, 5, 4, 2, 2, 6, 3, 3, 5, 2))] + [("reserve", {}), ("atelier", {}), ("atelier", {"theme": "garage", "niveau": 1}), ("bureau", {}),
            ("bureau", {"style": "militaire", "niveau": 5}), ("dortoir", {}), ("dortoir", {"style": "civil"}), ("infirmerie", {}), ("cuisine", {}), ("cuisine", {"style": "collective"}), ("salle_serveurs", {}),
            ("salon", {}), ("grenier", {}), ("chambre", {}), ("classe", {}), ("magasin", {}), ("hall", {})] + [("couloir", {"style": q}) for q in COULOIRS]
    for nom, k in [q for q in lots if not seuls or q[0] in seuls]:
        t0, n, b, m, peu, vides = 0.0, 0, 0, 0, 0, 0
        for _ in range(nombre):
            l, p = int(alea.integers(3, 17)), int(alea.integers(3, 14))
            v = _piece_au_hasard(alea, l, p)
            if dur:
                _difficile(v, alea, l, p)
            derriere = lambda q: all(_corps(v.lire(q["p"][0] - a, y, q["p"][2] - c)) != 1 for a, c in [VEC[q["face"]]] for y in (1, 2))  # noqa: E731,B023
            avant = [q for q in v.notes["entrees"] if derriere(q)]        # portes dégagées avant la scène (un poteau du décor d'essai peut déjà gêner)
            t = time.time()
            r = SCENES[nom](v, 1, 1, 1, l, p, desordre=int(alea.integers(4)), lampes=bool(alea.integers(2)), **k)
            t0 += time.time() - t
            d = v.controler(False)
            n, b, m = n + 1, b + len(v.loot), m + len(r)
            voulu = min(6, max(2, round(l * p / 14))) if nom == "salle_serveurs" else max(2, min(10, round(l * p / 9)))
            peu += len(v.loot) < min(voulu, 2)
            vides += not r
            colle = [q for q in avant if not derriere(q)]
            if d or v.avis or RATES or colle or len(v.loot) > voulu + 1:
                d = d + ["pose refusée : %s" % (q,) for q in RATES] + ["porte bouchée : %s" % (q,) for q in colle]
                RATES.clear()
                faux.append((nom, k, (l, p), d[:2], v.avis[:2], len(v.loot), voulu))
        bilan[nom + (":" + (k.get("theme") or k.get("style") or "") if k else "")] = "%d pièces, %.1f conteneurs et %.1f objets en moyenne, %d pauvres, %d vides, %.0f ms" % (n, b / n, m / n, peu, vides, 1000 * t0 / n)
    for q, t in bilan.items():
        print("%-26s %s" % (q, t))
    print("défauts :", len(faux))
    for q in faux[:12]:
        print("  ", q)
    return faux


if __name__ == "__main__":
    import sys
    f = essai(int(sys.argv[2]) if len(sys.argv) > 2 else 40, graine=int(sys.argv[3]) if len(sys.argv) > 3 else 1, dur="dur" in sys.argv)
    sys.exit(1 if f else 0)
