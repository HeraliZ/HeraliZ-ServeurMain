"""Échouages des plages (24/12, demande du propriétaire : « se balader sur la plage et trouver un truc ») : une cinquantaine de petites scènes de laisse de mer, une
tous les cent blocs environ, chacune avec un ou deux conteneurs ; à peu près une sur deux cache un T3 ou un T4. Le sable est aplani en douceur sous la scène.
Jamais près d'un ponton, d'une route, d'un bâtiment ou d'un petit lieu (villes/petits_lieux.py), jamais deux scènes pareilles côte à côte. La place décide de tout :
une plage qui n'a pas changé garde ses échouages d'une fabrication à l'autre."""
import importlib.util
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
ECART, LOIN_DES_LIEUX, LIBRE = 62, 45, 18                              # entre deux scènes ; autour des petits lieux ; autour de tout ce qui est déjà posé
SABLES = (5, 10, 12)                                                 # terrain/matieres.py : sable, sable tassé, galets
O = 2048
FLOTTE, FACES = "oak_wood", ("south", "west", "north", "east")       # bois blanchi par la mer ; un quart de tour envoie le sud vers l'ouest


def aplanir(T, x, z, r=4.5, bord=4.5):
    """Sable à niveau sous la scène (hauteur entière), raccordé en pente douce au sable d'autour."""
    n = int(r + bord) + 1
    c = (slice(z + O - n, z + O + n + 1), slice(x + O - n, x + O + n + 1))
    s = T["h"][c] + 1 + T["n"][c] / 8.0
    zz, xx = np.mgrid[-n:n + 1, -n:n + 1]
    d = np.hypot(xx, zz)
    y = max(PLAN.MER + 1, round(float(np.median(s[d <= r]))))
    t = np.clip((d - r) / bord, 0, 1)
    e = np.round((y + (s - y) * t * t * (3 - 2 * t)) * 8).astype(int)
    m = (d < r + bord) & (T["occupe"][c] == 0) & (T["eau"][c] <= T["h"][c])
    T["h"][c] = np.where(m, e // 8 - 1, T["h"][c])
    T["n"][c] = np.where(m, e % 8, T["n"][c])
    return y


class Coin:
    """Repère d'une scène : a vers la droite, b vers la mer, tourné sur le rivage. Rien n'est posé sur une case mouillée, prise ou pas à niveau."""

    def __init__(s, P, x, z, q, rg):
        s.P, s.x, s.z, s.q, s.rg, s.pris = P, x, z, q, rg, set()
        s.y = aplanir(P.T, x, z)

    def w(s, a, b):
        for _ in range(s.q):
            a, b = -b, a
        return s.x + a, s.z + b

    def f(s, face):
        return FACES[(FACES.index(face) + s.q) % 4]

    def axe(s, axe):
        return axe if s.q % 2 == 0 else {"x": "z", "z": "x"}[axe]

    def libre(s, a, b):
        x, z = s.w(a, b)
        T, i, j = s.P.T, z + O, x + O
        return (x, z) not in s.pris and T["occupe"][i, j] == 0 and T["eau"][i, j] <= T["h"][i, j] and int(T["h"][i, j]) + 1 == s.y and T["n"][i, j] <= 1

    def bloc(s, a, b, *blocs, enfonce=0):
        """Blocs l'un sur l'autre ; enfonce=1 : le premier prend la place du sable (à moitié enterré)."""
        if not s.libre(a, b):
            return False
        x, z = s.w(a, b)
        s.pris.add((x, z))
        s.P.T["n"][z + O, x + O] = 0
        s.P.ligne(x, z, s.y - enfonce, *blocs)
        return True

    def _poser(s, a, b, nom, face, cases, poser):
        from volume import cellule
        x, z = s.w(a, b)
        f = s.f(face)
        c = {(x + d[0], z + d[2]) for d in (cellule(k, f) for k in cases)}
        if not all(s._libre_monde(u, v) for u, v in c):
            return False
        for u, v in c:
            s.P.T["n"][v + O, u + O] = 0
        poser(x, s.y, z, nom, f)
        s.pris |= c
        return True

    def _libre_monde(s, x, z):
        T, i, j = s.P.T, z + O, x + O
        return (x, z) not in s.pris and T["occupe"][i, j] == 0 and T["eau"][i, j] <= T["h"][i, j] and int(T["h"][i, j]) + 1 == s.y and T["n"][i, j] <= 1

    def conteneur(s, a, b, nom, face="north"):
        """Conteneur tourné vers la terre d'ordinaire : on le découvre en marchant sur la plage."""
        from volume import CONT
        return s._poser(a, b, nom, face, CONT[nom]["cellules"], s.P.conteneur)

    def meuble(s, a, b, nom, face="north"):
        t = (B.PREVUS.get("heraliz_decors:" + nom) or {}).get("taille") or [1, 1, 1]
        return s._poser(a, b, nom, face, [(i, j, -k) for j in range(t[1]) for k in range(t[2]) for i in range(t[0])], s.P.meuble)

    def sable(s, a, b, r=2.4, h=3):
        """Sable poussé contre un objet, en couches fines (à appeler en dernier)."""
        T = s.P.T
        for i in range(-3, 4):
            for j in range(-3, 4):
                d = math.hypot(i, j)
                x, z = s.w(a + i, b + j)
                if 0 < d < r and s._libre_monde(x, z):
                    T["n"][z + O, x + O] = min(5, int(round(h * (1 - d / r) + s.rg.random() * .8)))

    def tronc(s, a, b, l, axe="x", e=FLOTTE):
        for k in range(l):
            s.bloc(a + (k if axe == "x" else 0), b + (k if axe == "z" else 0), "%s[axis=%s]" % (e, s.axe(axe)))

    def planche(s, a, b, e=None):
        """Planches jetées à plat (trois pixels d'épaisseur)."""
        e = e or str(s.rg.choice(["spruce", "dark_oak"]))
        return s.bloc(a, b, "%s_trapdoor[facing=%s,half=bottom,open=false]" % (e, FACES[int(s.rg.integers(4))]))

    def restes(s, n=3):
        """Planches, bouts de poutre, cailloux et herbes sèches autour, sans rien boucher."""
        for _ in range(n):
            t, d = s.rg.random() * 6.28, 2.6 + s.rg.random() * 1.8
            a, b, k = int(round(d * math.cos(t))), int(round(d * math.sin(t))), s.rg.random()
            if k < .4:
                s.planche(a, b)
            elif k < .55:
                s.meuble(a, b, "bout_poutre", FACES[int(s.rg.integers(4))])
            else:
                s.bloc(a, b, "d:rocher[taille=petit]" if k < .75 else "dead_bush")


def lot(c, choix):
    """Conteneur de la scène : une fois sur deux un T3 ou un T4, sinon du T1-T2. choix : {niveau: noms}."""
    t = c.rg.random()
    niv = 4 if t < .17 else 3 if t < .5 else 2 if t < .8 else 1
    for n in (niv, 3, 2, 4, 1):
        if choix.get(n):
            return str(c.rg.choice(choix[n]))


# ------------------------------------------------------------------------------------------------ scènes (a : le long du rivage, b : vers la mer)
def barque_retournee(c):
    e, m = str(c.rg.choice(["spruce", "dark_oak", "mangrove"])), int(c.rg.integers(-1, 3))
    for a in range(-2, 3):
        c.bloc(a, 0, "%s_stairs[facing=%s,half=bottom]" % (e, c.f("south")))
        c.bloc(a, 1, "%s_stairs[facing=%s,half=bottom]" % (e, c.f("north"))) if a != m else c.planche(a, 1, "spruce")      # un trou dans la coque
    c.bloc(-3, 0, e + "_slab")
    c.bloc(3, 1, e + "_slab")
    c.conteneur(-1, -2, lot(c, {1: ["t1_jerricans"], 2: ["t2_caisse_peche", "t2_glaciere"], 3: ["t3_malle_balisage", "t3_sac_secours"], 4: ["t4_sac_marin"]}))
    c.sable(0, 2, 3, 3)


def barque_crevee(c):
    v = _barque()(str(c.rg.choice(["spruce", "mangrove", "dark_oak"])), 7)
    for y, z, x in np.argwhere(v.a > 1):
        if c.rg.random() < .86:
            c.bloc(int(x) - 3, int(z), B.NOMS[int(B.tourner_id(int(v.a[y, z, x]), c.q))])
    c.conteneur(-2, -2, lot(c, {1: ["t1_casier_peche"], 2: ["t2_casier_peche", "t2_caisse_outils"], 3: ["t3_casier_peche", "t3_caisse_douane"], 4: ["t4_caisse_radio"]}))
    c.meuble(1, -2, "filet_peche")


def cotes_epave(c):
    """Quille et membrures d'un petit bateau, à moitié sous le sable."""
    e = str(c.rg.choice(["dark_oak", "spruce"]))
    for a in range(-4, 5):
        c.bloc(a, 1, "%s_wood[axis=%s]" % (e, c.axe("x")), enfonce=1)
    for a in (-3, -1, 1, 3):
        for b in (0, 2):
            if c.rg.random() < .9:
                c.bloc(a, b, *(["%s_fence" % e] * int(c.rg.integers(1, 4))))
    c.conteneur(0, -2, lot(c, {1: ["t1_palette_cartons"], 2: ["t2_tonneau", "t2_malle", "t2_coffre_bois"], 3: ["t3_caisse_douane", "t3_malle_pompier"], 4: ["t4_caisse_conserves", "t4_cantine_officier"]}))
    c.planche(2, -2, e)
    c.sable(-2, 1, 3, 3)
    c.sable(2, 1, 3, 3)


def bidons(c):
    c.meuble(-2, 0, "fut_renverse", "east")
    c.meuble(1, 1, "fut_renverse", "south")
    c.conteneur(0, -1, lot(c, {1: ["t1_jerricans"], 2: ["t2_tonneau", "t2_bidons_lait"], 3: ["t3_jerricans_essence"], 4: ["t4_jerricans"]}))
    c.planche(2, -1)
    c.sable(-2, 0, 2.2, 3)


def malle_ensablee(c):
    c.conteneur(0, 0, lot(c, {2: ["t2_malle", "t2_coffre_bois", "t2_valises_anciennes"], 3: ["t3_malle_pompier", "t3_coffre_chasse", "t3_caisse_douane"], 4: ["t4_cantine_officier", "t4_cantine"]}))
    c.meuble(-2, 1, "bout_poutre", "east")
    c.planche(2, 1)
    c.sable(0, 0, 3, 5)


def cartons(c):
    c.conteneur(0, 0, lot(c, {1: ["t1_cartons_eventres", "t1_cartons_ecrases"], 2: ["t2_cartons", "t2_cartons_eventres"], 3: ["t3_cartons_eventres"], 4: ["t4_caisse_rangers", "t4_cartons_eventres"]}))
    c.conteneur(2, 0, "t1_palette_cartons" if c.rg.random() < .5 else "t1_cartons_ecrases")
    c.bloc(1, 1, "d:jonchee[taille=petit]")
    c.bloc(-1, 1, "d:jonchee[taille=moyen]")
    c.meuble(-3, 0, "touret_cable") if c.rg.random() < .5 else c.planche(-2, 0)


def cargaison(c):
    """Caisses tombées d'un cargo."""
    c.bloc(-1, 0, "barrel[facing=%s]" % c.f("east"))
    c.conteneur(0, 0, lot(c, {2: ["t2_caisse_ferme", "t2_caisses_pommes"], 3: ["t3_caisse_douane", "t3_caisse_pieges"], 4: ["t4_caisse_conserves", "t4_caisse_lampes", "t4_caisse_genie"]}))
    c.bloc(1, 1, "barrel[facing=up]")
    c.conteneur(-2, 1, str(c.rg.choice(["t1_caisses_biere", "t2_caisse_bouteilles", "t1_cagettes_marche"])))
    c.planche(2, -1)
    c.planche(3, 0)
    c.sable(0, 1, 2.6, 3)


def casiers(c):
    c.conteneur(0, 0, lot(c, {1: ["t1_casier_peche"], 2: ["t2_casier_peche", "nourriture2_casier_peche"], 3: ["t3_casier_peche"]}))
    c.meuble(1, 0, "casier_peche", "east")
    c.meuble(1, 1, "casier_peche", "north")
    c.meuble(-3, 1, "filet_peche", "north")
    c.tronc(-2, -2, 3)


def balise(c):
    """Bouée de chenal arrachée par une tempête."""
    c.meuble(1, 1, "bouee_cardinale", "west")
    c.conteneur(-1, 0, lot(c, {1: ["t1_sacs_courses"], 2: ["t2_glaciere", "t2_sac_sport"], 3: ["t3_valise_scientifique", "t3_caisse_securite_civile"], 4: ["t4_caisse_lampes", "t4_caisse_radio"]}))
    c.bloc(-3, 1, "d:rocher[taille=moyen]")
    c.sable(1, 1, 2.6, 5)


def debarquement(c):
    """Reste d'un poste tenu face à la mer."""
    c.meuble(-1, 1, "sacs_sable", "south")
    c.meuble(0, 1, "sacs_sable", "south")
    c.meuble(1, 1, "sacs_sable_angle", "south")
    c.meuble(1, 0, "sacs_sable", "east")
    c.conteneur(0, 0, lot(c, {2: ["t2_caisse_outils"], 3: ["t3_sac_tactique", "t3_sac_carabine"], 4: ["t4_sac_infirmier", "t4_caisse_fumigenes", "t4_sac_a_dos"]}))
    c.bloc(-2, 0, "d:jonchee[taille=petit]")
    c.sable(0, 2, 2.6, 4)


def aile(c):
    """Aile d'un avion de tourisme rejetée par la mer."""
    c.meuble(-1, 2, str(c.rg.choice(["avion_leger_epave_aile_gauche", "avion_leger_epave_aile_droite"])), "north")
    c.conteneur(-3, -1, lot(c, {2: ["t2_valise", "t2_sac_sport"], 3: ["t3_sac_secours", "t3_valise_scientifique"], 4: ["t4_caisse_radio", "t4_caisse_medicale"]}))
    c.sable(0, 1, 3, 3)


def naufrage(c):
    """Quelqu'un a tenu quelques jours ici."""
    c.conteneur(-2, 1, lot(c, {2: ["t2_tente_igloo"], 3: ["t3_tente_igloo"], 4: ["t4_tente_igloo"]}))
    c.bloc(1, 0, "campfire[lit=false,facing=%s]" % c.f("east"))
    c.tronc(0, 2, 3)
    c.conteneur(3, 0, str(c.rg.choice(["t1_sacs_courses", "t1_jerricans"])), "west")


def pique_nique(c):
    """Une famille est partie en courant."""
    c.meuble(0, 1, "parasol", "south")
    c.meuble(-1, 1, "transat", "south")
    c.meuble(1, 1, "transat", "south") if c.rg.random() < .5 else c.meuble(2, 1, "chaise_bois_renversee", "west")
    c.bloc(-2, 0, "%s_carpet" % c.rg.choice(["red", "blue", "yellow", "white"]))
    c.conteneur(0, -1, lot(c, {1: ["t1_caisses_biere", "t1_sacs_courses", "t1_sac_a_main"], 2: ["t2_glaciere", "t2_panier"], 3: ["t3_glaciere_gibier"]}))
    c.conteneur(2, -1, "t1_coffre_jouets") if c.rg.random() < .4 else None


def tonneaux(c):
    c.bloc(-1, 1, "barrel[facing=%s]" % c.f("south"), enfonce=1)
    c.bloc(1, 0, "barrel[facing=up]")
    c.bloc(2, 1, "barrel[facing=%s]" % c.f("west"))
    c.conteneur(0, -1, lot(c, {1: ["t1_cagettes_marche"], 2: ["t2_tonneau", "t2_coffre_bois"], 3: ["t3_caisse_cartouches"], 4: ["t4_caisse_munitions_bois"]}))
    c.planche(-2, -1)
    c.sable(1, 0, 2.4, 3)


def tronc_et_sac(c):
    c.tronc(-2, 0, 5)
    c.bloc(2, -1, "%s[axis=%s]" % (FLOTTE, c.axe("z")))
    c.conteneur(0, -1, lot(c, {2: ["t2_sac_randonnee", "t2_sac_sport"], 3: ["t3_sac_chasse", "t3_sac_police"], 4: ["t4_sac_a_dos", "t4_paquetage_tente"]}))
    c.sable(-2, 1, 2.6, 3)


def timonerie(c):
    """Morceau de passerelle d'un bateau de pêche."""
    c.meuble(-1, 1, "poste_timonerie", "north")
    c.planche(1, 1, "dark_oak")
    c.planche(-2, 0, "dark_oak")
    c.meuble(2, 0, "treuil_pont", "north") if c.rg.random() < .5 else c.tronc(2, 0, 2)
    c.conteneur(0, -1, lot(c, {1: ["t1_jerricans"], 2: ["t2_caisse_peche", "t2_caisse_outils"], 3: ["t3_malle_balisage", "t3_bouee_sauvetage"], 4: ["t4_caisse_radio", "t4_sac_marin"]}))
    c.sable(-1, 1, 2.6, 3)


SCENES = [(barque_retournee, 3), (barque_crevee, 3), (cotes_epave, 3), (bidons, 4), (malle_ensablee, 5), (cartons, 4), (cargaison, 5), (casiers, 4), (balise, 3), (debarquement, 3), (aile, 1), (naufrage, 3),
          (pique_nique, 4), (tonneaux, 3), (tronc_et_sac, 4), (timonerie, 3)]                                   # (scène, poids)
RARES = {aile: 3, barque_crevee: 5, timonerie: 4}                    # nombre de fois au plus sur toute l'île


def _barque():
    """La barque de l'équipe des petits lieux (batiments/petits_cote.py)."""
    f = Path(PLAN.__file__).resolve().parent / "batiments/petits_cote.py"
    m = next((v for v in list(sys.modules.values()) if getattr(v, "__file__", None) == str(f)), None)
    if m is None:
        sp = importlib.util.spec_from_file_location("plages_petits_cote", f)
        m = importlib.util.module_from_spec(sp)
        sys.modules[sp.name] = m
        sp.loader.exec_module(m)
    return m.barque


def endroits(T):
    """[(x, z, quarts)] : sable sec entre 7 et 17 blocs de la mer, plat, loin de tout ; le « sud » de la scène regarde la mer."""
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
    sable = nd.uniform_filter(np.isin(T["mat"][1::pas, 1::pas], SABLES).astype(np.float32), 5)
    m = ~eau & (d >= 7) & (d <= 17) & (raide <= 2.2) & (s >= PLAN.MER + 1.1) & (s <= PLAN.MER + 5) & (neuf >= LIBRE) & (sable > .92) & \
        ~np.isin(T["bio"][1::pas, 1::pas], (10, 11)) & (T["foret"][1::pas, 1::pas] < 40)
    lieux = [(q[2], q[3]) for q in getattr(sys.modules.get("ville_petits_lieux"), "POSES", [])]
    zz, xx = np.nonzero(m)
    X, Z = xx * pas + 1 - O, zz * pas + 1 - O
    if lieux:
        g = np.ones(len(X), bool)
        for q in np.array(lieux, float) + 6:
            g &= np.hypot(X - q[0], Z - q[1]) >= LOIN_DES_LIEUX
        zz, xx, X, Z = zz[g], xx[g], X[g], Z[g]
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
        for a, b in c.pris:                                           # ni palmier ni herbe dans la scène
            T["occupe"][b + O, a + O] = 7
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
