"""Échouages des plages (24/12, demande du propriétaire : « se balader sur la plage et trouver un truc ») : une cinquantaine de petites scènes de laisse de mer, une
tous les cent blocs environ, chacune avec un ou deux conteneurs ; à peu près une sur deux cache un T3 ou un T4. Le sable garde sa pente : les objets sont posés dessus,
un peu ensablés. Jamais près d'un ponton, d'une route, d'un bâtiment ou d'un petit lieu (villes/petits_lieux.py), jamais deux scènes pareilles côte à côte."""
import math
import sys
from pathlib import Path

import numpy as np
from scipy import ndimage as nd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import _urbain as U  # noqa: E402
import blocs as B  # noqa: E402
import plan as PLAN  # noqa: E402

VOIES, POSES = [], []
ECART, LOIN_DES_LIEUX, LIBRE = 100, 70, 20                             # entre deux scènes ; autour des petits lieux ; autour de tout ce qui est déjà posé
SABLES = (5, 10, 12)                                                 # terrain/matieres.py : sable, sable tassé, galets
O = 2048
FLOTTE, FACES = "oak_wood", ("south", "west", "north", "east")       # bois blanchi par la mer ; un quart de tour envoie le sud vers l'ouest


class Coin:
    """Repère d'une scène : a vers la droite, b vers la mer, tourné sur le rivage. Un objet n'est posé que sur une case sèche, libre, à un bloc près de la même hauteur."""

    def __init__(s, P, x, z, q, rg):
        s.P, s.x, s.z, s.q, s.rg, s.pris = P, x, z, q, rg, set()
        s.y0 = P.dessus(x, z)

    def w(s, a, b):
        for _ in range(s.q):
            a, b = -b, a
        return s.x + a, s.z + b

    def f(s, face):
        return FACES[(FACES.index(face) + s.q) % 4]

    def axe(s, axe):
        return axe if s.q % 2 == 0 else {"x": "z", "z": "x"}[axe]

    def libre(s, a, b, haut=1.1):
        x, z = s.w(a, b)
        T = s.P.T
        return (x, z) not in s.pris and abs(x) < O - 2 and abs(z) < O - 2 and T["occupe"][z + O, x + O] == 0 and T["eau"][z + O, x + O] <= T["h"][z + O, x + O] and \
            abs(s.P.dessus(x, z) - s.y0) <= haut

    def bloc(s, a, b, *blocs, enfonce=0):
        """Blocs l'un sur l'autre ; enfonce=1 : le premier prend la place du sable (à moitié enterré)."""
        if not s.libre(a, b):
            return False
        x, z = s.w(a, b)
        s.pris.add((x, z))
        s.P.ligne(x, z, s.P.base(x, z) - enfonce, *blocs)
        return True

    def tient(s, nom, a, b, face, table):
        from volume import cellule
        q = table.get(nom)
        if q is None:
            raise KeyError(nom)
        c = [cellule(k, face) for k in (q["cellules"] if "cellules" in q else [(i, j, -k) for j in range(q["taille"][1]) for k in range(q["taille"][2]) for i in range(q["taille"][0])])]
        return all(s.libre(a + d[0], b + d[2]) for d in c), {s.w(a + d[0], b + d[2]) for d in c}

    def conteneur(s, a, b, nom, face="north"):
        """Conteneur tourné vers la terre d'ordinaire : on le découvre en marchant sur la plage."""
        from volume import CONT
        ok, cases = s.tient(nom, a, b, face, CONT)
        if not ok:
            return False
        x, z = s.w(a, b)
        s.P.conteneur(x, s.P.base(x, z), z, nom, s.f(face))
        s.pris |= cases
        return True

    def meuble(s, a, b, nom, face="north", **pr):
        full = "heraliz_decors:" + nom
        t = (B.PREVUS.get(full) or {}).get("taille") or [1, 1, 1]
        ok, cases = s.tient(nom, a, b, face, {nom: {"taille": t}})
        if not ok:
            return False
        x, z = s.w(a, b)
        s.P.meuble(x, s.P.base(x, z), z, nom, s.f(face), **pr)
        s.pris |= cases
        return True

    def sable(s, a, b, r=2.4, h=4):
        """Sable poussé contre un objet, en couches fines."""
        T = s.P.T
        for i in range(-3, 4):
            for j in range(-3, 4):
                d = math.hypot(i, j)
                x, z = s.w(a + i, b + j)
                if 0 < d < r and (x, z) not in s.pris and s.libre(a + i, b + j):
                    e = int(T["h"][z + O, x + O]) * 8 + int(T["n"][z + O, x + O]) + int(round(h * (1 - d / r) + s.rg.random() - .4))
                    T["h"][z + O, x + O], T["n"][z + O, x + O] = e // 8, e % 8

    def tronc(s, a, b, l, axe="x", e=FLOTTE):
        for k in range(l):
            s.bloc(a + (k if axe == "x" else 0), b + (k if axe == "z" else 0), "%s[axis=%s]" % (e, s.axe(axe)))

    def restes(s, n=3, r=5):
        """Planches, petits cailloux et herbes sèches autour, sans rien boucher."""
        for _ in range(n):
            t, d = s.rg.random() * 6.28, 2.5 + s.rg.random() * (r - 2.5)
            s.bloc(int(round(d * math.cos(t))), int(round(d * math.sin(t))), str(s.rg.choice(["spruce_slab", "birch_slab", "d:rocher[taille=petit]", "d:rocher[taille=moyen]", "dead_bush", "oak_slab"])))


def lot(c, choix):
    """Conteneur de la scène : une fois sur deux un T3 ou un T4, sinon du T1-T2. choix : {niveau: noms}."""
    t = c.rg.random()
    niv = 4 if t < .17 else 3 if t < .5 else 2 if t < .8 else 1
    for n in (niv, 3, 2, 4, 1):
        if choix.get(n):
            return str(c.rg.choice(choix[n]))


# ------------------------------------------------------------------------------------------------ scènes (a : le long du rivage, b : vers la mer)
def barque_retournee(c):
    e, m = str(c.rg.choice(["spruce", "dark_oak", "mangrove"])), int(c.rg.integers(4))
    for a in range(-2, 3):
        c.bloc(a, 0, "%s_stairs[facing=%s,half=bottom]" % (e, c.f("south")))
        if a != m - 1:                                                # un trou dans la coque
            c.bloc(a, 1, "%s_stairs[facing=%s,half=bottom]" % (e, c.f("north")))
    c.bloc(-3, 0, e + "_slab")
    c.bloc(3, 1, e + "_slab")
    c.sable(0, 2, 3, 4)
    c.conteneur(-1, -2, lot(c, {1: ["t1_jerricans"], 2: ["t2_caisse_peche", "t2_glaciere"], 3: ["t3_malle_balisage", "t3_sac_secours"], 4: ["t4_sac_marin"]}))


def barque_crevee(c):
    from batiments_petits_cote import barque
    e = str(c.rg.choice(["spruce", "mangrove", "dark_oak"]))
    v = barque(e, 7)
    for y, z, x in np.argwhere(v.a > 1):
        if c.rg.random() < .84:
            c.bloc(int(x) - 3, int(z) - 1, B.NOMS[int(v.a[y, z, x])] if c.q == 0 else B.NOMS[int(B.tourner_id(int(v.a[y, z, x]), c.q))])
    c.conteneur(-2, -3, lot(c, {1: ["t1_casier_peche"], 2: ["t2_casier_peche", "t2_caisse_outils"], 3: ["t3_casier_peche", "t3_caisse_douane"], 4: ["t4_caisse_radio"]}))
    c.meuble(1, -3, "filet_peche")


def cotes_epave(c):
    """Quille et membrures d'un petit bateau, à moitié sous le sable."""
    e = str(c.rg.choice(["dark_oak", "spruce"]))
    for a in range(-3, 4):
        if c.rg.random() < .8:
            c.bloc(a, 0, "%s_wood[axis=%s]" % (e, c.axe("x")), enfonce=1)
    for a in (-3, -1, 1, 3):
        for b in (-1, 1):
            if c.rg.random() < .85:
                h = int(c.rg.integers(1, 4 if b < 0 else 3))
                c.bloc(a, b, *(["%s_wood[axis=y]" % e] * h + (["%s_slab" % e] if c.rg.random() < .5 else [])))
    c.sable(0, 0, 4, 3)
    c.conteneur(0, -2, lot(c, {1: ["t1_palette_cartons"], 2: ["t2_tonneau", "t2_malle", "t2_coffre_bois"], 3: ["t3_caisse_douane", "t3_malle_pompier"], 4: ["t4_caisse_conserves", "t4_cantine_officier"]}))


def bidons(c):
    c.meuble(-2, 0, "fut_renverse", "east")
    c.meuble(1, 1, "fut_renverse", "south")
    c.sable(-2, 0, 2.2, 3)
    c.conteneur(0, -1, lot(c, {1: ["t1_jerricans"], 2: ["t2_tonneau", "t2_bidons_lait"], 3: ["t3_jerricans_essence"], 4: ["t4_jerricans"]}))
    c.bloc(2, -1, "birch_slab")


def malle_ensablee(c):
    c.conteneur(0, 0, lot(c, {2: ["t2_malle", "t2_coffre_bois", "t2_valises_anciennes"], 3: ["t3_malle_pompier", "t3_coffre_chasse", "t3_caisse_douane"], 4: ["t4_cantine_officier", "t4_cantine"]}))
    c.sable(0, 0, 3, 7)
    c.bloc(2, 1, "spruce_slab")
    c.meuble(-2, 1, "bout_poutre", "east")


def cartons(c):
    c.conteneur(0, 0, lot(c, {1: ["t1_cartons_eventres", "t1_cartons_ecrases"], 2: ["t2_cartons", "t2_cartons_eventres"], 3: ["t3_cartons_eventres"], 4: ["t4_caisse_rangers", "t4_cartons_eventres"]}))
    c.conteneur(2, 0, "t1_palette_cartons" if c.rg.random() < .5 else "t1_cartons_ecrases")
    c.bloc(1, 1, "d:jonchee[taille=petit]")
    c.bloc(-1, 1, "d:jonchee[taille=moyen]")
    c.bloc(-2, 0, "spruce_slab")


def cargaison(c):
    """Caisses tombées d'un cargo."""
    c.bloc(-1, 0, "barrel[facing=%s]" % c.f("east"))
    c.conteneur(0, 0, lot(c, {2: ["t2_caisse_ferme", "t2_caisses_pommes"], 3: ["t3_caisse_douane", "t3_caisse_pieges"], 4: ["t4_caisse_conserves", "t4_caisse_lampes", "t4_caisse_genie"]}))
    c.bloc(1, 1, "barrel[facing=up]")
    c.conteneur(-2, 1, str(c.rg.choice(["t1_caisses_biere", "t2_caisse_bouteilles", "t1_cagettes_marche"])))
    c.sable(0, 1, 2.6, 4)
    for a, b in ((2, -1), (3, 0), (-3, -1)):
        c.bloc(a, b, str(c.rg.choice(["spruce_slab", "birch_slab"])))


def casiers(c):
    c.conteneur(0, 0, lot(c, {1: ["t1_casier_peche"], 2: ["t2_casier_peche", "nourriture2_casier_peche"], 3: ["t3_casier_peche"]}))
    c.meuble(1, 0, "casier_peche", "east")
    c.meuble(1, 1, "casier_peche", "north")
    c.meuble(-2, 1, "filet_peche", "east")
    c.bloc(-2, -1, "%s[axis=%s]" % (FLOTTE, c.axe("z")))


def balise(c):
    """Bouée de chenal arrachée par une tempête."""
    c.meuble(1, 1, "bouee_cardinale", "west")
    c.sable(1, 1, 2.4, 6)
    c.conteneur(-1, 0, lot(c, {1: ["t1_sacs_courses"], 2: ["t2_glaciere", "t2_sac_sport"], 3: ["t3_valise_scientifique", "t3_caisse_securite_civile"], 4: ["t4_caisse_lampes", "t4_caisse_radio"]}))
    c.bloc(-3, 1, "d:rocher[taille=moyen]")


def debarquement(c):
    """Reste d'un poste tenu face à la mer."""
    c.meuble(-1, 1, "sacs_sable", "south")
    c.meuble(0, 1, "sacs_sable", "south")
    c.meuble(1, 1, "sacs_sable_angle", "south")
    c.meuble(1, 0, "sacs_sable", "east")
    c.conteneur(0, 0, lot(c, {2: ["t2_caisse_outils"], 3: ["t3_sac_tactique", "t3_sac_carabine", "munitions3_caisses_militaires_renversees"][:2], 4: ["t4_sac_infirmier", "t4_caisse_fumigenes", "t4_sac_a_dos"]}))
    c.sable(0, 2, 2.6, 5)


def aile(c):
    """Aile d'un avion de tourisme rejetée par la mer."""
    c.meuble(-1, 1, str(c.rg.choice(["avion_leger_epave_aile_gauche", "avion_leger_epave_aile_droite"])), "north")
    c.conteneur(-3, -1, lot(c, {2: ["t2_valise", "t2_sac_sport"], 3: ["t3_sac_secours", "t3_valise_scientifique"], 4: ["t4_caisse_radio", "t4_caisse_medicale"]}))
    c.sable(0, 0, 3, 3)


def naufrage(c):
    """Quelqu'un a tenu quelques jours ici."""
    c.conteneur(-2, 0, lot(c, {2: ["t2_tente_igloo"], 3: ["t3_tente_igloo"], 4: ["t4_tente_igloo"]}))
    c.bloc(1, 0, "campfire[lit=false,facing=%s]" % c.f("east"))
    c.tronc(0, 2, 3)
    c.conteneur(3, 0, str(c.rg.choice(["t1_sacs_courses", "t1_jerricans", "nourriture1_sacs_epices"][:2])), "west")


def pique_nique(c):
    c.conteneur(0, 0, lot(c, {1: ["t1_caisses_biere", "t1_sacs_courses"], 2: ["t2_glaciere", "t2_panier"], 3: ["t3_glaciere_gibier"]}))
    c.meuble(1, 1, "chaise_bois_renversee", "west")
    c.bloc(-1, 1, "%s_carpet" % c.rg.choice(["red", "blue", "yellow", "white"]))
    c.conteneur(-2, 0, "t1_coffre_jouets") if c.rg.random() < .4 else None


def tonneaux(c):
    c.bloc(-1, 1, "barrel[facing=%s]" % c.f("south"), enfonce=1)
    c.bloc(1, 0, "barrel[facing=up]")
    c.bloc(2, 1, "barrel[facing=%s]" % c.f("west"))
    c.sable(1, 0, 2.4, 4)
    c.conteneur(0, -1, lot(c, {1: ["t1_cagettes_marche"], 2: ["t2_tonneau", "t2_coffre_bois"], 3: ["t3_caisse_cartouches"], 4: ["t4_caisse_munitions_bois"]}))


def tronc_et_sac(c):
    c.tronc(-2, 0, 5)
    c.bloc(2, -1, "%s[axis=%s]" % (FLOTTE, c.axe("z")))
    c.conteneur(0, -1, lot(c, {2: ["t2_sac_randonnee", "t2_sac_sport"], 3: ["t3_sac_chasse", "t3_sac_police"], 4: ["t4_sac_a_dos", "t4_paquetage_tente"]}))
    c.sable(-2, 1, 2.6, 3)


SCENES = [(barque_retournee, 3), (barque_crevee, 2), (cotes_epave, 3), (bidons, 4), (malle_ensablee, 5), (cartons, 4), (cargaison, 5), (casiers, 4), (balise, 3), (debarquement, 3), (aile, 1), (naufrage, 3),
          (pique_nique, 4), (tonneaux, 3), (tronc_et_sac, 4)]          # (scène, poids)
RARES = {aile: 3, barque_crevee: 5}                                  # nombre de fois au plus sur toute l'île


def endroits(T):
    """[(x, z, quarts, note)] : sable sec entre 4 et 15 blocs de la mer, plat, loin de tout ; le « sud » de la scène regarde la mer."""
    pas = 2
    eau = (T["eau"] > T["h"])[1::pas, 1::pas]
    s = (T["h"][1::pas, 1::pas] + 1 + T["n"][1::pas, 1::pas] / 8.0).astype(np.float32)
    e = np.pad(eau, 12, constant_values=True)                         # la mer : reliée au bord du monde par plus large qu'une rivière
    lab, _ = nd.label(nd.binary_erosion(e, iterations=8))
    b = np.unique(np.concatenate([lab[9], lab[-10], lab[:, 9], lab[:, -10]]))
    mer = nd.binary_dilation(np.isin(lab, b[b > 0]), iterations=11)[12:-12, 12:-12] & eau
    d, (iz, ix) = nd.distance_transform_edt(~mer, return_indices=True)
    d = d * pas
    raide = nd.maximum_filter(s, 5) - nd.minimum_filter(s, 5)
    neuf = nd.distance_transform_edt(~np.isin(T["occupe"][1::pas, 1::pas], (1, 2, 4, 5, 7, 9))) * pas
    m = ~eau & (d >= 4) & (d <= 15) & (raide <= 1.8) & (s >= PLAN.MER + 1.1) & (s <= PLAN.MER + 5) & (neuf >= LIBRE) & np.isin(T["mat"][1::pas, 1::pas], SABLES) & \
        ~np.isin(T["bio"][1::pas, 1::pas], (10, 11)) & (T["foret"][1::pas, 1::pas] < 40)
    lieux = []
    for n in ("ville_petits_lieux", "petits_lieux"):
        lieux += [(q[2], q[3]) for q in getattr(sys.modules.get(n), "POSES", [])]
    zz, xx = np.nonzero(m)
    X, Z = xx * pas + 1 - O, zz * pas + 1 - O
    if lieux:
        a = np.array(lieux, float) + 6
        m2 = np.ones(len(X), bool)
        for q in a:
            m2 &= np.hypot(X - q[0], Z - q[1]) >= LOIN_DES_LIEUX
        zz, xx, X, Z = zz[m2], xx[m2], X[m2], Z[m2]
    cle = ((X.astype(np.uint64) * np.uint64(73856093)) ^ (Z.astype(np.uint64) * np.uint64(19349663))) * np.uint64(0x9E3779B97F4A7C15) >> np.uint64(40)      # ordre tiré des coordonnées
    pris, out = np.zeros((0, 2)), []
    for i in np.argsort(cle, kind="stable"):
        x, z = int(X[i]), int(Z[i])
        if len(pris) and np.hypot(*(pris - (x, z)).T).min() < ECART:
            continue
        vx, vz = ix[zz[i], xx[i]] - xx[i], iz[zz[i], xx[i]] - zz[i]
        q = (0 if vz > 0 else 2) if abs(vz) >= abs(vx) else (1 if vx < 0 else 3)
        pris = np.vstack([pris, (x, z)])
        out.append((x, z, q))
    return out


def amenager(T, poses):
    try:
        import batiments_petits_cote  # noqa: F401
    except ImportError:
        import importlib.util
        f = Path(__file__).resolve().parent.parent / "batiments/petits_cote.py"
        m = sys.modules.get("batiments_petits_cote") or next((v for v in list(sys.modules.values()) if getattr(v, "__file__", None) == str(f)), None)
        if m is None:
            sp = importlib.util.spec_from_file_location("batiments_petits_cote", f)
            m = importlib.util.module_from_spec(sp)
            sp.loader.exec_module(m)
        sys.modules["batiments_petits_cote"] = m
    P, faits, n = U.Pinceau(T), [], {}
    for x, z, q in endroits(T):
        rg = np.random.default_rng([x + 9999, z + 9999, 24])
        voisins = {f for _, f in sorted(faits, key=lambda t: math.hypot(t[0][0] - x, t[0][1] - z))[:4]}
        l = [(s, w) for s, w in SCENES if s not in voisins and n.get(s, 0) < RARES.get(s, 99)]
        w = np.array([w for _, w in l], float)
        sc = l[int(rg.choice(len(l), p=w / w.sum()))][0]
        c, avant = Coin(P, x, z, q, rg), len(P.loot)
        sc(c)
        c.restes()
        if len(P.loot) > avant:
            faits.append(((x, z), sc))
            n[sc] = n.get(sc, 0) + 1
    niv = {}
    for *_, k in P.loot:
        i = next(ch for ch in k if ch.isdigit())
        niv[i] = niv.get(i, 0) + 1
    print("[plages] %d échouages, %d conteneurs %s : %s" % (len(faits), len(P.loot), dict(sorted(niv.items())), ", ".join("%s %d" % (s.__name__, k) for s, k in sorted(n.items(), key=lambda t: -t[1]))))
    out = [np.array([p], np.int64) for p in P.pts]
    return (np.concatenate(out) if out else np.zeros((0, 4), np.int64)), P.loot
