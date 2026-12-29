"""Petits lieux de plage et de côte. La mer est au SUD. Sur le sable : y = 0 est le sable (v.notes["rivage"] : blocs entre le bas du volume et l'eau).
Sur l'eau : v.notes["sol"] = "eau" et v.notes["eau"] = hauteur du dernier bloc d'eau par rapport au plancher (y du plancher = 62 - eau)."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from registre import batiment  # noqa: E402
from _petits import *  # noqa: E402,F401,F403
from volume import Volume  # noqa: E402

P_ = ("plage",)
SOLS |= {"minecraft:sand", "heraliz_decors:sable_tasse"}


def barque(e="spruce", l=7, fond="spruce"):
    """Barque de l x 3, flancs en escaliers ; posée le long de x."""
    b = Volume(l, 2, 3)
    for x in range(1, l - 1):
        b.pose(x, 0, 0, st(e + "_stairs", "north")); b.pose(x, 0, 2, st(e + "_stairs", "south")); b.pose(x, 0, 1, sl(fond + "_slab"))
    b.pose(0, 0, 1, st(e + "_stairs", "west")); b.pose(l - 1, 0, 1, st(e + "_stairs", "east"))
    return b


def dune(v, h, garde=None):
    return butte(v, h, 1, "sand", "sand", "d:couche_sable", garde)


def galets(v, n, boite=None, e=("d:sable_tasse",)):
    """Sable tassé par les pas et quelques pierres ; jamais de plaque de gravier."""
    x0, z0, x1, z1 = boite or (0, 0, v.l - 1, v.p - 1)
    for i in range(n):
        x, z = int(v.alea.integers(x0, x1 + 1)), int(v.alea.integers(z0, z1 + 1))
        tache(v, x, z, 1.6 + v.alea.random(), 1.2 + v.alea.random(), e[i % len(e)])
        x, z = int(v.alea.integers(x0, x1 + 1)), int(v.alea.integers(z0, z1 + 1))
        if i % 2 == 0 and v.lire(x, 1, z) == 0 and v.lire(x, 0, z) == 0:
            v.pose(x, 1, z, "d:rocher[taille=%s]" % ("petit" if v.alea.random() < .7 else "moyen"))


@batiment("petit_barque_echouee", "petit", (15, 6, 11), niveau=1, zones=P_, cave=1, note="barque de pêcheur tirée au sec, filets, casiers, bouée")
def petit_barque_echouee(v, alea, o):
    v.notes["rivage"] = 2
    e, riche = choix(v, o, "bois", ["spruce", "dark_oak", "mangrove"]), False
    if dessine("barque_peche"):                                            # la vraie barque se fouille ; une fois sur trois, elle cache un t3
        riche = chance(v, o, "riche", .34)
        v.conteneur(6, 1, 5, "t3_barque_peche" if riche else "t2_barque_peche", "east" if alea.random() < .5 else "west")
    else:
        v.coller(barque(e, 8), 3, 1, 4, 0 if alea.random() < .5 else 2)
        v.pose(6, 2, 5, sl("birch_slab")); v.pose(8, 2, 5, sl("birch_slab")) if alea.random() < .6 else None
    v.meuble(11, 1, 2, "filet_peche", "south"); v.conteneur(2, 1, 2, "t1_casier_peche", "south"); v.meuble(3, 1, 2, "casier_peche", "south"); v.meuble(2, 1, 3, "casier_peche", "east")
    v.boite(1, 1, 7, 1, 2, 7, ECORCE["oak"]); v.pose(12, 1, 6, ECORCE["oak"]); v.pose(13, 1, 7, "d:rocher[taille=grand]")
    v.conteneur(5, 1, 8, "t2_caisse_peche", "south"); v.conteneur(12, 1, 8, "t2_seau", "south") if chance(v, None, "", .6) else v.conteneur(12, 1, 8, "t1_jerricans", "south")
    if riche:
        v.notes["surprise"] = [{"p": [6, 1, 5], "nom": "t3_barque_peche"}]
    else:
        surprise(v, o, [(7, 1, 3, "t4_sac_marin", "north"), (10, 1, 3, "t3_bouee_sauvetage", "south"), (6, 1, 3, "t3_caisse_douane", "north")], 1, .6)
    galets(v, 3); v.entree(7, 10)


@batiment("petit_cabines_bain", "petit", (24, 9, 15), niveau=1, zones=P_, cave=3, note="rang de cabines de bain en bois blanc sur caillebotis, transats, une cabine écroulée")
def petit_cabines_bain(v, alea, o):
    v.notes["rivage"] = 3
    mur = "d:bardage_blanc"
    toit = choix(v, o, "toit", ["d:bardeau", "d:tole_grise", "d:tuile_grise"])
    portes = [str(p) for p in alea.permutation(["oak_door", "d:porte_maison", "d:porte_phare", "crimson_door", "bamboo_door"])[:4]]
    v.boite(1, 0, 7, 22, 0, 9, "spruce_planks")
    manque = int(alea.integers(1, 3))
    pr = True
    for i in range(4):
        x = 1 + 6 * i
        if i == manque:                                                    # cabine écroulée : planches et pignon au sol
            v.boite(x, 0, 2, x + 4, 0, 6, "spruce_planks"); v.boite(x, 1, 2, x + 4, 1, 2, mur); v.boite(x, 1, 3, x, 2, 3, mur); v.pose(x, 1, 5, mur); v.pose(x + 4, 1, 3, mur)
            for a, b, q in ((1, 4, "spruce_slab"), (2, 5, dal(toit)), (3, 4, dal(toit)), (3, 6, "spruce_slab")):
                v.pose(x + a, 1, b, sl(q))
            v.conteneur(x + 2, 1, 3, "t1_cartons_eventres", "south")
            continue
        v.piece(x, 0, 2, x + 4, 4, 6, mur=mur, sol="spruce_planks")
        v.vide(x + 1, 4, 3, x + 3, 5, 5)
        v.toit_pentes(x, 2, x + 4, 6, 3, esc(toit), "z", pignon=mur, debord=1)
        v.porte(x + 2, 1, 6, portes[i], "south", ouverte=bool(i % 2 == manque % 2)); v.pose(x + 2, 4, 6, "glass_pane"); v.entree(x + 2, 7, principale=pr); pr = False
        n = ["t1_sac_a_main", "t2_glaciere", "t1_valise_ouverte", "t1_casiers_ecole_ouverts"][i]
        v.conteneur(x + 3, 1, 3, n, "south"); v.pose(x + 1, 1, 4, ["blue_carpet", "yellow_carpet", "red_carpet", "blue_carpet"][i]); v.pose(x + 1, 1, 3, st("spruce_stairs", "north"))
        if i == 3:
            surprise(v, o, [(x + 2, 1, 3, "t3_bouee_sauvetage", "south"), (x + 2, 1, 3, "t4_sac_marin", "south"), (x + 2, 1, 3, "t3_valise_arme", "south")], 1, .7)
    combles(v, 5)
    v.meuble(4, 1, 12, "transat", "south"); v.meuble(12, 1, 12, "transat", "south"); v.meuble(6, 1, 12, "parasol", "south")
    v.pose(17, 1, 11, "blue_carpet"); v.pose(18, 1, 11, "blue_carpet"); v.conteneur(14, 1, 12, "t1_grand_cabas", "south"); v.conteneur(21, 1, 8, "t1_corbeille_rue", "west")
    galets(v, 3, (2, 11, 20, 14)); fondations(v, "sandstone")


@batiment("petit_poste_secours", "petit", (18, 13, 15), niveau=2, zones=P_, cave=4, note="poste de secours de plage sur pilotis, rampe, matériel de sauvetage")
def petit_poste_secours(v, alea, o):
    v.notes["rivage"] = 3
    bande, mur = choix(v, o, "bande", ["red_concrete", "red_concrete", "polished_deepslate"]), "d:bardage_blanc"
    H = 4
    for x in (4, 8, 12):
        for z in (3, 7, 10):
            v.boite(x, -4, z, x, H - 1, z, "stripped_spruce_log")
    for z in (3, 7, 10):
        v.boite(4, H - 1, z, 12, H - 1, z, "stripped_spruce_log[axis=x]")
    v.boite(3, H, 2, 13, H, 11, "spruce_planks")
    v.piece(4, H, 3, 12, H + 4, 8, mur=mur, sol="spruce_planks", plafond="spruce_planks"); v.murs(4, H + 1, 3, 12, H + 1, 8, bande)
    v.boite(3, H + 5, 2, 13, H + 5, 9, sl("d:tole_grise_dalle"))
    v.boite(5, H + 2, 8, 7, H + 3, 8, "glass_pane"); v.boite(9, H + 2, 8, 11, H + 3, 8, "glass_pane"); v.porte(8, H + 1, 8, "d:porte_phare", "south", ouverte=True); fenetre(v, 4, H + 2, 5, "west", 2, 2); fenetre(v, 12, H + 2, 5, "east", 2, 2)
    for x in range(3, 14):
        for z in range(9, 12):
            if x in (3, 13) or z == 11:
                v.pose(x, H + 1, z, "spruce_fence")
    v.vide(13, H + 1, 10, 13, H + 2, 10)
    # escalier de planches le long du flanc est
    v.boite(14, H, 9, 15, H, 11, "spruce_planks"); v.boite(14, H + 1, 11, 16, H + 1, 11, "spruce_fence"); v.pose(16, H + 1, 10, "spruce_fence"); v.pose(16, H + 1, 9, "spruce_fence"); v.boite(16, H, 9, 16, H, 11, "spruce_planks")
    for i in range(H):
        for x in (14, 15):
            v.pose(x, H - i, 8 - i, st("spruce_stairs", "south")); v.pose(x, H - i - 1, 8 - i, st("spruce_stairs", "north", "top")) if i < H - 1 else None
        v.pose(16, H - i, 8 - i, "spruce_fence"); v.pose(16, H - i + 1, 8 - i, "spruce_fence")
    v.entree(14, 4, "north")
    # dedans : brancard, armoire de soins, radio
    v.conteneur(5, H + 1, 5, "soins2_brancard_renverse", "south") if chance(v, None, "", .5) else v.conteneur(5, H + 1, 4, "t3_brancard", "south"); v.conteneur(8, H + 1, 4, "soins2_armoire_pharmacie", "south"); v.conteneur(9, H + 1, 4, "soins2_cartons_medicaux_eventres", "south"); v.conteneur(11, H + 1, 4, "t3_bouee_sauvetage", "west")
    v.pose(11, H + 1, 7, "d:table_metal"); v.pose(11, H + 2, 7, "d:radio_militaire[facing=west]"); v.pose(10, H + 1, 7, "d:chaise_metal[facing=east]"); v.conteneur(5, H + 1, 7, "t1_casiers_ecole", "north")
    v.pose(8, H + 3, 6, "lantern[hanging=true]")
    for x in (6, 10):
        v.pose(x, H + 2, 9, "d:bouee_sauvetage[facing=south]")
    v.meuble(11, 1, 6, "barque_retournee", "east") if dessine("barque_retournee") else v.coller(barque("mangrove", 7), 5, 1, 4, 0)
    v.conteneur(5, 1, 8, "t1_jerricans", "south")
    surprise(v, o, [(11, H + 1, 5, "t3_sac_secours", "west"), (6, H + 1, 7, "t4_caisse_medicale", "north"), (11, H + 1, 5, "t5_caisse_medicale_onu", "west")], 1, .7)
    galets(v, 3)


@batiment("petit_conteneur_mer", "petit", (20, 9, 13), niveau=3, zones=P_, cave=3, note="conteneur rejeté par la mer, à demi enseveli sous la dune, portes forcées")
def petit_conteneur_mer(v, alea, o):
    v.notes["rivage"] = 1
    c = choix(v, o, "coul", ["bleu", "rouge", "gris", "vert"])
    p, d = "d:conteneur_paroi_" + c, "d:conteneur_porte_" + c
    v.boite(4, 0, 4, 16, 4, 7, p); v.vide(5, 1, 5, 16, 3, 6); v.boite(4, 0, 5, 16, 0, 6, "spruce_planks")                      # treize blocs de long, posé à plat, un peu enfoncé
    v.boite(17, 0, 4, 18, 4, 4, d); v.boite(15, 0, 8, 16, 4, 8, d)         # un battant ouvert dans le prolongement, l'autre rabattu contre le flanc
    v.boite(17, 0, 5, 17, 0, 6, "d:sable_tasse")
    n = champ(v, ech=4); h = np.zeros((v.p, v.l))                          # la dune couvre le fond et le flanc nord, puis retombe vers les portes
    for z in range(v.p):
        for x in range(v.l):
            e = math.hypot(max(4 - x, 0), max(4 - z, 0, (z - 7) * 1.5))
            h[z, x] = max(0, min(2.8, 3.3 - max(0, x - 6) * (.24 if z < 6 else .34)) - e * .68 + n[z, x] * .35)
    h[:, 17:] = np.minimum(h[:, 17:], .5); h[-1] = 0
    dune(v, h, garde=lambda x, z: 4 <= z <= 7 and 4 <= x <= 18 or z == 8 and x > 13)
    for x in range(4, 9):                                                  # un peu de sable sur le toit, soufflé par le vent
        for z in range(4, 8):
            k = 7 - x - (z - 4) * .8 + n[z, x] * 2
            if k > .4:
                v.pose(x, 5, z, "d:couche_sable[niveau=%d]" % int(np.clip(k * 1.6, 1, 7)))
    v.pose(17, 1, 10, sl("polished_deepslate_slab")); v.pose(18, 1, 10, sl("polished_deepslate_slab"))
    v.entree(19, 6, "east")
    v.conteneur(9, 1, 5, "t1_cartons_ecrases", "south"); v.conteneur(12, 1, 6, "t2_cartons_eventres", "north"); v.pose(11, 1, 5, "orange_wool"); v.pose(7, 1, 5, "orange_wool"); v.pose(6, 1, 6, "orange_wool"); v.pose(7, 1, 6, "d:jonchee")
    surprise(v, o, [(5, 1, 5, "t4_caisse_munitions_bois", "east"), (5, 1, 5, "t5_caisse_munitions_lourdes", "east"), (5, 1, 5, "t4_cantine_ouverte", "east")], 1, .85)
    v.conteneur(13, 1, 10, "t1_cagettes_marche", "south"); v.conteneur(7, 1, 11, "t2_tonneau", "south"); v.pose(10, 1, 11, sl("spruce_slab")); v.pose(11, 1, 10, sl("spruce_slab")); v.meuble(18, 1, 1, "bouee_cardinale", "south")
    galets(v, 2, (8, 9, 19, 12))


@batiment("petit_naufrage", "petit", (21, 7, 20), niveau=2, zones=P_, cave=2, note="campement d'un naufragé : abri de palmes, feu, radeau, SOS de pierres sur le sable")
def petit_naufrage(v, alea, o):
    v.notes["rivage"] = 2
    toit = choix(v, o, "toit", ["d:chaume", "d:chaume"])
    for x in (3, 9):                                                       # abri : pente de chaume sur deux fourches
        v.boite(x, 1, 6, x, 3, 6, ECORCE["oak"])
    v.boite(2, 4, 6, 10, 4, 6, ECORCE["oak"])
    for x in range(2, 11):
        for i, z in enumerate((2, 3, 4, 5)):
            if alea.random() < .95:
                v.pose(x, 1 + i, z, st(esc(toit), "south"))
        v.pose(x, 4, 5, st(esc(toit), "south")); v.pose(x, 5, 6, sl(dal(toit))) if alea.random() < .9 else None
    for z, q in ((4, 2), (5, 3), (3, 1)):
        for y in range(1, q + 1):
            v.pose(2, y, z, toit) if y < q or z == 3 else None; v.pose(10, y, z, toit) if y < q or z == 3 else None
    v.pose(4, 1, 4, "brown_carpet"); v.pose(4, 1, 5, "brown_carpet"); v.pose(5, 1, 5, "brown_carpet")
    v.conteneur(8, 1, 4, "t2_malle", "south"); v.conteneur(6, 1, 4, "t1_grand_cabas", "south"); v.pose(9, 1, 5, "d:jarre")
    v.boite(12, 1, 7, 12, 2, 7, "stripped_spruce_log"); v.pose(12, 2, 8, "d:tableau_compteur_jours[facing=south]")
    feu(v, 6, 9, sol="gravel"); v.pose(4, 1, 9, "oak_log[axis=z]"); v.pose(4, 1, 10, "oak_log[axis=z]"); v.meuble(8, 1, 10, "filet_peche", "south")
    for x in range(14, 19):                                                # radeau tiré au bord
        for z in range(3, 9):
            v.pose(x, 1, z, "oak_log[axis=z]")
    v.boite(14, 2, 4, 18, 2, 4, sl("spruce_slab")); v.boite(14, 2, 7, 18, 2, 7, sl("spruce_slab")); v.boite(16, 2, 5, 16, 5, 5, "spruce_fence")
    L = {"S": ("###", "#..", "###", "..#", "###"), "O": ("###", "#.#", "#.#", "#.#", "###")}
    for i, k in enumerate("SOS"):
        for r, t in enumerate(L[k]):
            for c, q in enumerate(t):
                if q == "#" and alea.random() < .96:
                    v.pose(5 + i * 4 + c, 0, 13 + r, "cobbled_deepslate")
    surprise(v, o, [(15, 2, 5, "t5_caisse_fusees", "south"), (17, 2, 6, "t4_sac_marin", "south"), (7, 1, 4, "t4_caisse_fumigenes", "south")], 1, .7)
    v.conteneur(12, 1, 11, "t2_caisse_peche", "south"); v.entree(10, 19); v.pose(1, 1, 9, "d:rocher[taille=grand]"); galets(v, 2, (1, 8, 19, 9))


def _voilier_echoue(v, alea, o):
    """Voilier de plaisance couché sur le flanc, pont vers la mer ; l'équipage a campé contre la coque, puis il est parti."""
    from _grands import poser_grand
    poser_grand(v, 7, 1, 3, "voilier_echoue", "west")
    n = champ(v, ech=4); h = np.zeros((v.p, v.l))                          # le sable s'est amassé au pied de la coque
    for z in range(v.p):
        for x in range(v.l):
            q = math.hypot(max(7 - x, 0, x - 16) * .8, max(3 - z, 0, z - 7) * (1.0 if z < 5 else 1.7))
            h[z, x] = max(0, .85 - q * .42 + n[z, x] * .35) if q > 0 else 0
    dune(v, h, garde=lambda x, z: v.lire(x, 1, z) != 0 or z >= 9)
    if chance(v, o, part=.75):
        q = choix(v, o, "tresor", ["t4_sac_marin", "t3_caisse_douane", "t5_caisse_fusees"])
        if v.conteneur(14, 1, 9, q, "south"):
            v.notes["surprise"] = [{"p": [14, 1, 9], "nom": q}]
    v.conteneur(8, 1, 10, "t2_malle", "south"); v.conteneur(11, 1, 10, "nourriture1_loot_nourriture_10", "south")
    feu(v, 10, 13, sol="sand"); v.pose(8, 1, 13, "d:chaise_bois_renversee[facing=east]"); v.pose(12, 1, 13, "brown_carpet"); v.pose(12, 1, 12, "brown_carpet")
    v.conteneur(21, 1, 10, "t1_jerricans", "south"); v.conteneur(4, 1, 12, "t2_caisse_peche", "south"); v.pose(3, 1, 10, "d:rocher[taille=moyen]"); v.pose(19, 1, 12, "d:rocher[taille=petit]")
    v.meuble(21, 1, 4, "bouee_cardinale", "south") if chance(v, None, "", .4) else None
    v.entree(11, 14); galets(v, 2, (1, 10, 23, 14))


@batiment("petit_epave_voilier", "petit", (25, 12, 15), niveau=2, zones=P_, cave=4, note="voilier de bois jeté à la côte : étrave en l'air, flanc crevé, mât brisé et voile sur le sable")
def petit_epave_voilier(v, alea, o):
    v.notes["rivage"] = 1
    if dessine_grand("voilier_echoue"):
        return _voilier_echoue(v, alea, o)
    c = choix(v, o, "coque", ["dark_oak", "dark_oak", "spruce"])
    pl, cz = c + "_planks", 6
    W = [1.6, 2.0, 2.3, 2.5, 2.6, 2.6, 2.6, 2.6, 2.5, 2.4, 2.2, 2.0, 1.7, 1.4, 1.0, .7, .3]
    F_ = [.35, .72, .95, 1.0]
    dy = lambda u: 0 if u < 7 else 1 if u < 13 else 2  # noqa: E731           étrave soulevée par le sable
    dans = lambda u, w, t: 0 <= u < 17 and 0 <= t < 4 and abs(w) <= W[u] * F_[t] + .3  # noqa: E731
    for u in range(17):
        x = 3 + u
        for w in range(-3, 4):
            z = cz + w
            for t in range(4):
                if not dans(u, w, t):
                    continue
                y = t + dy(u)
                bord = not dans(u, w + (1 if w >= 0 else -1), t) or not (dans(u - 1, w, t) and dans(u + 1, w, t))
                if t == 0:
                    e = pl
                elif bord:
                    porte = t > 0 and not dans(u, w, t - 1) and abs(w) >= 1
                    e = st(c + "_stairs", "north" if w > 0 else "south", "top") if porte else pl
                elif t == 3:
                    e = "birch_planks"
                else:
                    e = "air"
                v.pose(x, y, z, e)
                if t == 3 and bord and u < 16:
                    v.pose(x, y + 1, z, sl(c + "_slab"))
    # rouf blanc à hublots, descente, barre à roue
    for u in range(6, 12):
        x, y = 3 + u, 4 + dy(u)
        for w in (-1, 0, 1):
            v.pose(x, y, cz + w, "d:bardage_blanc" if w or u in (6, 11) else "air"); v.pose(x, y + 1, cz + w, sl("birch_slab"))
            v.pose(x, y - 1, cz + w, "air") if w == 0 and u not in (6, 11) else None
        if u in (8, 10):
            v.pose(x, y, cz - 1, "black_stained_glass_pane"); v.pose(x, y, cz + 1, "black_stained_glass_pane")
    v.pose(6, 4, cz, "d:barre_navire[facing=east]"); v.vide(4, 4, cz, 4, 4, cz)
    for u in (3, 4):                                                       # cockpit : une descente vers la cabine
        v.pose(3 + u, 3, cz, "air") if u == 4 else None
    v.pose(7, 2, cz, st("birch_stairs", "west")); v.pose(8, 1, cz, st("birch_stairs", "west")); v.vide(8, 2, cz, 8, 3, cz); v.pose(9, 3, cz, "air")
    # mât brisé : un moignon debout, le reste sur le sable avec sa voile
    v.boite(12, 6, cz, 12, 8, cz, "stripped_spruce_log"); v.boite(12, 9, cz, 12, 10, cz, "spruce_fence")
    v.boite(9, 1, 12, 20, 1, 12, "stripped_spruce_log[axis=x]"); v.boite(8, 1, 12, 8, 1, 12, "spruce_fence")
    for x in range(12, 21):
        for z in (13, 14):
            if x - 12 < 9 - (z - 13) * 3 and alea.random() < .9 and v.lire(x, 1, z) == 0:
                v.pose(x, 1, z, "yellow_carpet")
    v.pose(16, 1, 11, "yellow_carpet"); v.pose(17, 1, 11, "yellow_carpet"); v.pose(18, 2, 12, "yellow_carpet"); v.pose(17, 2, 12, "yellow_carpet")
    # flanc crevé au sud, sable poussé contre la coque et dedans
    v.vide(6, 1, 7, 8, 2, 9); v.pose(9, 2, 9, 0); v.pose(5, 2, 9, 0)
    n = champ(v, ech=4); h = np.zeros((v.p, v.l))
    for z in range(v.p):
        for x in range(v.l):
            q = abs(z - 2.5) if z < 6 else abs(z - 9.2) + .5
            h[z, x] = max(0, (2.3 if z < 6 else 1.2) - q * .62 - max(0, x - 13) * .22 - max(0, 3 - x) * .5 + n[z, x] * .4)
    dune(v, h, garde=lambda x, z: v.lire(x, 1, z) != 0 or 5 <= x <= 9 and 7 <= z <= 11)
    for x in range(3, 20):
        for z in range(3, 10):
            if v.lire(x, 0, z) == 0 and v.lire(x, 1, z) > 1:
                v.boite(x, -1, z, x, 0, z, "sand")
    v.pose(7, 0, 8, "sand"); v.pose(7, 0, 9, "sand"); v.pose(6, 0, 9, "sand"); v.pose(8, 0, 9, "sand"); v.pose(7, 0, 10, "sand"); v.pose(6, 0, 8, "sand"); v.pose(8, 0, 8, "sand")
    v.entree(7, 11)
    # cabine
    def met(nom_, f, lieux):
        for x, y, z in lieux:
            if v.lire(x, y, z) == 1 and v.conteneur(x, y, z, nom_, f):
                v.avis[:] = [k for k in v.avis if "ne tient pas" not in k]; return x, y, z
        v.avis[:] = [k for k in v.avis if "ne tient pas" not in k]
    met("nourriture1_loot_nourriture_10", "south", [(5, 1, 5), (5, 1, 6), (6, 1, 5)]); met("t2_table_navigation", "south", [(10, 2, 5), (11, 2, 5), (9, 1, 5)]); met("t2_malle", "west", [(13, 2, 6), (14, 2, 6), (12, 2, 6)])
    if chance(v, o, part=.75):
        q = choix(v, o, "tresor", ["t4_sac_marin", "t3_caisse_douane", "t5_caisse_fusees"]); p = met(q, "west", [(15, 3, 6), (14, 2, 6), (13, 2, 5), (13, 2, 7), (12, 2, 7), (12, 2, 6), (9, 1, 7)])
        if p:
            v.notes["surprise"] = [{"p": list(p), "nom": q}]
    v.conteneur(22, 1, 12, "t1_jerricans", "south"); v.pose(3, 1, 11, "d:rocher[taille=moyen]") if v.lire(3, 1, 11) == 0 else None; v.meuble(22, 1, 4, "bouee_cardinale", "south") if chance(v, None, "", .4) else None
    boucher(v); galets(v, 2, (1, 11, 23, 14))


@batiment("petit_ponton_peche", "maritime", (13, 9, 25), niveau=1, zones=("eau",), cave=9, note="ponton de pêche et sa cabane : casiers, filets, barque amarrée")
def petit_ponton_peche(v, alea, o):
    v.notes["sol"], v.notes["eau"] = "eau", -2
    toit = choix(v, o, "toit", ["d:bardeau", "d:tole_grise"])
    # l'entrée est au nord (la terre), le large au sud
    for z in range(0, 24):
        for x in (5, 6, 7):
            if not (z in (9, 14) and x == 7 and alea.random() < .8):
                v.pose(x, 0, z, "spruce_planks")
    for z in (3, 8, 13, 18, 23):
        for x in (4, 8):
            v.boite(x, -9, z, x, 1 if z not in (3, 23) else 2, z, ECORCE["oak"])
        v.boite(4, -1, z, 8, -1, z, "stripped_spruce_log[axis=x]")
    v.boite(8, 0, 15, 12, 0, 22, "spruce_planks")
    for x, z in ((12, 15), (12, 19), (12, 22), (9, 22)):
        v.boite(x, -9, z, x, -1, z, ECORCE["oak"])
    # cabane sur la plateforme
    v.piece(8, 0, 15, 12, 4, 20, mur="gold_block", sol="spruce_planks"); v.vide(9, 4, 16, 11, 5, 19)
    v.toit_pentes(8, 15, 12, 20, 3, esc(toit), "z", pignon="gold_block"); combles(v, 5)
    v.porte(8, 1, 17, "dark_oak_door", "west", ouverte=True); fenetre(v, 12, 2, 18, "east", 1, 1); v.pose(10, 2, 15, "glass_pane"); v.pose(10, 2, 20, "glass_pane")
    v.conteneur(11, 1, 16, "t2_casier_peche", "west"); v.conteneur(9, 1, 19, "t2_caisse_peche", "north"); v.conteneur(11, 1, 19, "nourriture2_casier_peche", "west"); v.pose(10, 3, 17, "lantern[hanging=true]")
    v.meuble(10, 1, 21, "filet_peche", "south"); v.meuble(12, 1, 21, "casier_peche", "south"); v.meuble(5, 1, 22, "bitte_amarrage", "south"); v.pose(4, 2, 13, "d:lanterne_fer[pose=sol,facing=west]"); v.conteneur(7, 1, 22, "t1_casier_peche", "north")
    v.meuble(2, -1, 9, "barque_a_flot", "north") if dessine("barque_a_flot") else v.coller(barque(choix(v, o, "barque", ["spruce", "mangrove"]), 7), 0, -2, 9, 1)
    v.pose(4, 0, 13, ECORCE["oak"])
    surprise(v, o, [(9, 1, 16, "t4_sac_marin", "south"), (9, 1, 16, "t3_glaciere_gibier", "south"), (9, 1, 16, "t3_caisse_douane", "south")], 1, .6)
    v.entree(6, 0, "north")


@batiment("petit_carrelet", "maritime", (17, 14, 25), niveau=1, zones=("eau",), cave=10, note="cabane de carrelet sur pilotis : passerelle, grand filet carré pendu à sa flèche")
def petit_carrelet(v, alea, o):
    v.notes["sol"], v.notes["eau"] = "eau", -4
    mur, toit = choix(v, o, "mur", ["d:bardage_gris", "gold_block", "d:bardage_blanc"]), choix(v, o, "toit", ["d:tole_grise", "d:bardeau"])
    # passerelle étroite depuis la terre (nord)
    for z in range(0, 12):
        v.pose(8, 0, z, "spruce_planks"); v.pose(9, 0, z, "spruce_planks") if z not in (5,) else None
        for x in (7, 10):
            if z % 3 == 0:
                v.boite(x, -10, z, x, 1, z, ECORCE["oak"])
            else:
                v.pose(x, 1, z, "spruce_fence")
    # plateforme et cabane
    for x in (4, 8, 12):
        for z in (12, 16, 20):
            v.boite(x, -10, z, x, -1, z, "stripped_spruce_log")
    v.boite(3, 0, 11, 13, 0, 21, "spruce_planks")
    for x in range(3, 14):
        for z in range(11, 22):
            if (x in (3, 13) or z == 21) and not (z == 11):
                v.pose(x, 1, z, "spruce_fence")
    v.piece(4, 0, 12, 12, 4, 17, mur=mur, sol="spruce_planks"); v.vide(5, 4, 13, 11, 6, 16)
    v.toit_pentes(4, 12, 12, 17, 3, esc(toit), "x", pignon=mur); combles(v, 5)
    v.porte(8, 1, 12, "dark_oak_door", "north"); v.porte(6, 1, 17, "dark_oak_door", "south", ouverte=True); v.boite(8, 2, 17, 10, 3, 17, "glass_pane"); fenetre(v, 4, 2, 14, "west", 2, 1); fenetre(v, 12, 2, 14, "east", 2, 1)
    # flèche, treuil et filet carré au-dessus de l'eau
    for i in range(6):
        v.pose(8, 1 + i, 18 + (i + 1) // 2, "stripped_spruce_log")
    v.boite(8, 7, 21, 8, 7, 23, "stripped_spruce_log[axis=z]"); v.pose(8, 6, 23, "chain"); v.pose(8, 5, 23, "chain"); v.pose(7, 1, 19, "d:treuil_cable[facing=south]")
    v.boite(5, 4, 22, 11, 4, 22, ECORCE["spruce"]); v.boite(5, 4, 24, 11, 4, 24, ECORCE["spruce"])
    for x in (5, 11):
        v.pose(x, 4, 23, ECORCE["spruce"])
    for x in range(6, 11):
        v.pose(x, 3, 23, "u:filet_camouflage[facing=south]")
    # dedans
    v.conteneur(5, 1, 13, "t2_caisse_peche", "south"); v.conteneur(10, 1, 13, "nourriture2_etagere_conserves_penchee", "south"); v.pose(6, 1, 13, "d:table_rustique")
    v.conteneur(11, 1, 16, "t2_casier_peche", "west"); v.pose(7, 3, 15, "lantern[hanging=true]"); v.conteneur(12, 1, 19, "t1_casier_peche", "west"); v.meuble(4, 1, 20, "casier_peche", "east")
    surprise(v, o, [(5, 1, 16, "t3_housse_fusil", "east"), (5, 1, 16, "t4_sac_marin", "east"), (5, 1, 16, "t3_coffre_chasse", "east")], 1, .6)
    v.entree(8, 0, "north")


def _beton(v, x0, y0, z0, x1, y1, z1):
    v.boite(x0, y0, z0, x1, y1, z1, "d:beton_banche")


@batiment("petit_blockhaus_casemate", "militaire", (21, 9, 19), niveau=4, zones=("dune", "cote"), cave=4, note="casemate de côte sous la dune : chambre de tir, soute, chambrée ; embrasure face à la mer")
def petit_blockhaus_casemate(v, alea, o):
    n = champ(v, ech=5); h = np.zeros((v.p, v.l))
    for z in range(v.p):
        for x in range(v.l):
            e = math.hypot(max(4 - x, 0, x - 16), max(3 - z, 0, (z - 13) * 1.4))
            t = max(0, 1 - e / 4.4)
            h[z, x] = 4.6 * t * t * (3 - 2 * t) * (1 if z < 12 else .55) + n[z, x] * .5 * (t > 0)
    # masse de béton : murs de deux blocs
    _beton(v, 4, -2, 3, 16, 5, 13)
    _beton(v, 5, 6, 6, 15, 6, 12)
    v.vide(6, 1, 9, 14, 3, 11); v.boite(6, 0, 9, 14, 0, 11, "stone")      # chambre de tir
    v.vide(6, 1, 5, 9, 3, 7); v.vide(11, 1, 5, 14, 3, 7)                                                     # soute, chambrée
    v.vide(10, 1, 3, 10, 3, 8); v.vide(9, 1, 6, 11, 2, 6); v.pose(10, 1, 4, 1)
    v.porte(10, 1, 4, "iron_door", "north", ouverte=True)
    v.vide(10, 1, 0, 10, 3, 3)
    for z in (0, 1, 2):                                                     # tranchée d'accès au nord
        _beton(v, 9, 0, z, 9, 2, z); _beton(v, 11, 0, z, 11, 2, z)
    v.entree(10, 0, "north")
    # embrasure évasée au sud
    v.vide(7, 2, 12, 13, 2, 12); v.vide(6, 2, 13, 14, 2, 13); v.boite(7, 3, 12, 13, 3, 13, sl("d:beton_banche_dalle", "top"))
    _beton(v, 5, 4, 14, 15, 4, 14)
    # cloche d'observation et sortie de secours par une échelle
    for y in range(1, 8):
        v.pose(14, y, 5, "air")
    for y in range(1, 7):
        v.pose(14, y, 5, "ladder[facing=west]")
    v.boite(13, 7, 4, 15, 7, 6, "polished_deepslate"); v.pose(14, 7, 5, tr("iron_trapdoor", "west", True)); v.pose(14, 6, 5, "ladder[facing=west]")
    # talus d'herbe : en sable jaune, il jurait sur la prairie où la casemate est posée (revue du 29/12) ; option sable=1 pour une plage
    (dune if o.get("sable") else butte)(v, h, garde=lambda x, z: z >= 14 or 9 <= x <= 11 and z <= 3)
    # affût rouillé, caisses, lits, inscriptions
    v.pose(10, 1, 11, "polished_deepslate"); v.pose(10, 2, 11, "polished_deepslate_wall"); v.boite(10, 2, 12, 10, 2, 13, sl("polished_deepslate_slab", "top"))
    v.conteneur(6, 1, 9, "t4_etagere_militaire_penchee", "south"); v.conteneur(14, 1, 10, "t4_caisse_obus", "west"); v.conteneur(13, 1, 11, "t4_caisses_munitions", "north")
    v.conteneur(6, 1, 5, "munitions4_etagere_militaire", "south"); v.conteneur(8, 1, 5, "t4_casier_militaire_ouvert", "south")
    v.pose(12, 1, 5, "d:lit_camp_militaire[facing=south]"); v.conteneur(13, 1, 7, "t4_cantine", "north")
    v.pose(8, 3, 10, "d:lampe_urgence"); v.pose(8, 3, 6, "lantern[hanging=true]"); v.pose(12, 3, 6, "d:lampe_urgence")
    surprise(v, o, [(9, 1, 7, "t5_caisse_munitions_lourdes", "north"), (6, 1, 7, "t5_caisse_optiques", "north"), (6, 1, 7, "t5_caisse_transmissions", "north")], 1, .8)
    v.usure(4, 1, 3, 16, 6, 14, "d:beton_banche", "light_gray_concrete", .08)


@batiment("petit_blockhaus_eventre", "militaire", (19, 10, 17), niveau=3, zones=P_ + ("cote",), cave=4, note="blockhaus basculé sur la plage par l'érosion, fendu en deux, tagué ; un abri de fortune dedans")
def petit_blockhaus_eventre(v, alea, o):
    v.notes["rivage"] = 3
    a = math.radians(9); ca, sa = math.cos(a), math.sin(a); n = champ(v, ech=3)
    def bloc(cx, cz, lx, lz, ly, dy, s, vide=True):
        """Caisson de béton creux, basculé de quelques degrés vers la mer."""
        for x in range(v.l):
            for z in range(v.p):
                for y in range(-3, 9):
                    u, w0 = (x - cx) * s, z - cz
                    w, t = w0 * ca + (y - dy) * sa, -w0 * sa + (y - dy) * ca
                    if abs(u) <= lx and abs(w) <= lz and -.5 <= t <= ly:
                        creux = vide and abs(u) <= lx - 1.6 and abs(w) <= lz - 1.6 and .6 <= t <= ly - 1.4
                        v.pose(x, y, z, "air" if creux else "d:beton_banche")
    bloc(6, 8, 4.6, 4.8, 5.4, 0, 1)
    bloc(14.6, 9, 2.7, 3.6, 4.2, -1, 1, False)
    # fente entre les deux masses, fers à béton
    for y in range(-1, 8):
        for z in range(v.p):
            for x in (11, 12):
                if v.lire(x, y, z) > 1:
                    v.pose(x, y, z, 0 if y > 0 else "sand")
    for y, z in ((2, 6), (3, 8), (4, 10), (2, 11), (5, 7)):
        if v.lire(10, y, z) > 1:
            v.pose(11, y, z, "chain[axis=x]")
    # arêtes éclatées, coin arraché au sud-est, coulures sombres
    m3 = champ(v, ech=2.2)
    for x in range(v.l):
        for z in range(v.p):
            for y in range(1, 9):
                if v.lire(x, y, z) < 2:
                    continue
                vides = sum(v.lire(x + a_, y + b_, z + c_) in (0, 1) for a_, b_, c_ in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, 0, 1), (0, 0, -1)) if v.dedans(x + a_, y + b_, z + c_))
                coin = (max(0, x - 6) + max(0, z - 9) + max(0, y - 3)) / 2.2 if x < 12 else 0
                if vides >= 3 and m3[z, x] + .12 * alea.random() > .10 or vides and coin > 3.1 + m3[z, x] or vides >= 2 and coin > 2.4 + m3[z, x]:
                    v.pose(x, y, z, 0 if y > 1 or True else 0)
                    if v.lire(x, y - 1, z) > 1 and alea.random() < .5:
                        v.pose(x, y, z, sl("d:beton_banche_dalle"))
    for x, z, t_ in ((11, 14, "grand"), (12, 12, "moyen"), (10, 14, "moyen"), (13, 14, "petit"), (12, 9, "petit")):
        v.pose(x, 1, z, "d:gravats[taille=%s]" % t_) if v.lire(x, 1, z) in (0, 1) else None
    # entrée par le mur arraché, embrasure
    for y in (1, 2, 3):
        for x in (9, 10):
            for z in (7, 8, 9):
                if v.lire(x, y, z) > 1:
                    v.pose(x, y, z, "air")
    for x in (4, 5, 6, 7):
        for z in range(11, 15):
            for y in range(2, 5):
                if v.lire(x, y, z) > 1 and y == 3:
                    v.pose(x, y, z, "air")
    for x in range(2, 11):
        for z in range(4, 13):
            for y in range(-3, 1):
                if v.lire(x, y, z) == 1:
                    v.pose(x, y, z, "sand")
    v.entree(11, 14)
    h = np.zeros((v.p, v.l))
    for z in range(v.p):
        for x in range(v.l):
            h[z, x] = max(0, 1.6 - abs(z - 3) * .5 - abs(x - 7) * .10 + n[z, x] * .45)
    dune(v, h, garde=lambda x, z: v.lire(x, 1, z) != 0 or 10 <= x <= 12)
    # abri de fortune
    r = [(x, z) for x in range(3, 10) for z in range(4, 12) if v.lire(x, 1, z) == 1 and v.lire(x, 2, z) == 1 and v.lire(x, 0, z) > 1]
    bas = [p for p in r if p[0] <= 8]
    def met(nom_, f, cle):
        for x, z in sorted(bas, key=cle):
            if v.lire(x, 1, z) == 1 and v.conteneur(x, 1, z, nom_, f):
                v.avis[:] = [k for k in v.avis if "ne tient pas" not in k]; return x, z
        v.avis[:] = [k for k in v.avis if "ne tient pas" not in k]
    met("t2_materiel_camping", "south", lambda p: p[0] + p[1]); met("nourriture1_loot_nourriture_10", "south", lambda p: p[0] * 2 - p[1]); met("t4_casier_militaire_tombe", "south", lambda p: abs(p[0] - 7) + p[1])
    if chance(v, o, part=.75):
        q = choix(v, o, "tresor", ["t4_caisse_munitions_bois", "t5_caisse_munitions_lourdes", "t4_cantine"]); p = met(q, "east", lambda p: p[0] * 3 + abs(p[1] - 8))
        if p:
            v.notes["surprise"] = [{"p": [p[0], 1, p[1]], "nom": q}]
    for x, y, m_ in ((3, 2, "vous_etes_morts"), (8, 2, "sos"), (15, 2, "fleche")):          # inscriptions face à la mer
        for z in range(v.p - 1, 6, -1):
            if v.lire(x, y, z) == 0 and v.nom_de(x, y, z - 1) == "heraliz_decors:beton_banche":
                v.pose(x, y, z, "d:tag_mur[motif=%s,facing=south]" % m_); break
    v.pose(16, 1, 14, "d:rocher[taille=grand]"); v.pose(2, 1, 14, "d:gravats[taille=grand]"); v.conteneur(13, 1, 15, "t1_sacs_poubelle", "south") if v.lire(13, 1, 15) == 0 else None; galets(v, 3, (1, 13, 17, 16))


@batiment("petit_grotte_marine", "petit", (25, 15, 23), niveau=3, zones=("falaise", "cote"), cave=8, note="grotte marine : arche dans la roche, bassin, ponton de contrebande, cheminée à échelle vers le haut")
def petit_grotte_marine(v, alea, o):
    v.notes["sol"], v.notes["eau"] = "eau", -1
    n, m2, mo = champ(v, ech=5, octaves=3), champ(v, ech=3), champ(v, ech=3)
    e = ("stone", "andesite")
    top = np.zeros((v.p, v.l), int)
    for z in range(v.p):
        for x in range(v.l):
            d = math.hypot((x - 12) / 12.4, (z - 9.5) / 11.2) + n[z, x] * .16
            if d < 1:
                g = 2.4 + 8.6 * min(1, (1 - d) / .34) ** .8 + m2[z, x] * 1.4
                k = max(1, int(g)); top[z, x] = k
                for y in range(-7, k + 1):
                    v.pose(x, y, z, e[0] if mo[z, x] + .3 * math.sin(y * 1.1 + x * .4) < .22 else e[1])
    for z in range(1, v.p - 1):
        for x in range(1, v.l - 1):
            k = top[z, x]
            if k >= 8 and min(top[z - 1:z + 2, x - 1:x + 2].ravel()) >= k - 1:
                v.pose(x, k, z, "grass_block")
            elif k and m2[z, x] > .35:
                v.pose(x, k, z, "mossy_cobblestone")
    def creuse(cx, cy, cz, rx, ry, rz):
        for y in range(-6, 9):
            for z in range(v.p):
                for x in range(v.l):
                    if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 + ((z - cz) / rz) ** 2 < 1 + n[z, x] * .2 and v.lire(x, y, z) > 1:
                        v.pose(x, y, z, "water" if y <= -1 else "air")
    creuse(12, .5, 12, 6.4, 5.0, 6.2); creuse(13, .2, 19, 3.6, 4.0, 6.0)
    # banquette de roche et ponton au fond
    for x in range(5, 20):
        for z in range(4, 12):
            if v.lire(x, 1, z) == 1 and (z < 9 or x < 8):
                for y in range(-6, 1):
                    v.pose(x, y, z, "stone" if mo[z, x] < .2 else "gravel" if y == 0 else "andesite")
    for x in range(7, 19):
        for z in range(5, 9):
            if (x, z) not in ((7, 5), (18, 5)) and top[z, x] > 5:
                v.vide(x, 1, z, x, 3, z)
                for y in range(-6, 1):
                    v.pose(x, y, z, "stone" if mo[z, x] < .2 else "andesite")
    for z in range(9, 14):
        for x in (14, 15):
            if v.lire(x, 1, z) == 1:
                v.pose(x, 0, z, "spruce_planks"); v.boite(x, -4, z, x, -1, z, ECORCE["oak"]) if z % 2 else None
    b = barque("spruce", 7)
    if all(v.lire(10 + i % 3, 0, 11 + i // 3) in (0, 1) for i in range(21)):
        v.meuble(10, 0, 17, "barque_a_flot", "south") if dessine("barque_a_flot") else v.coller(b, 10, -1, 11, 1)
    # cheminée : échelle jusqu'au plateau
    for y in range(1, 15):
        if y <= top[5, 9] + 0 and v.dedans(9, y, 5):
            v.pose(9, y, 5, "ladder[facing=south]"); v.pose(9, y, 6, "air") if y < 4 else None
    v.pose(9, 0, 5, "stone")
    k = int(top[5, 9])
    v.entree(9, 6, y=k + 1) if v.lire(9, k + 1, 6) in (0, 1) else None
    if not v.notes.get("entrees"):
        v.entree(9, 4, y=k + 1)
    v.pose(7, k + 1, 5, "d:rocher[taille=grand]") if v.lire(7, k + 1, 5) == 0 and top[5, 7] == k else None
    r = [(x, z) for x in range(7, 19) for z in range(5, 9) if v.lire(x, 1, z) == 1 and v.lire(x, 0, z) > 1 and v.lire(x, 2, z) == 1 and not (abs(x - 9) < 2 and z < 8) and x not in (14, 15) and (z in (5, 8) or x in (17, 18))]
    def met(nom_, f, cle):
        for x, z in sorted(r, key=cle):
            if v.lire(x, 1, z) == 1 and v.conteneur(x, 1, z, nom_, f):
                v.avis[:] = [q for q in v.avis if "ne tient pas" not in q]; return x, z
        v.avis[:] = [q for q in v.avis if "ne tient pas" not in q]
    met("t2_caisse_bouteilles", "south", lambda p: p[1] * 3 - p[0]); met("t3_etagere_scelles_penchee", "south", lambda p: p[1] * 5 + abs(p[0] - 13)); met("t2_tonneau", "west", lambda p: -p[0] + p[1]); met("t2_casier_peche", "south", lambda p: p[0] + p[1])
    if chance(v, o, part=.85):
        q = choix(v, o, "tresor", ["t5_caisses_militaires_renversees", "t4_caisse_munitions_bois", "t4_coffre_fort_ouvert"]); p = met(q, "south", lambda p: p[1] * 2 - p[0] * 1.5)
        if p:
            v.notes["surprise"] = [{"p": [p[0], 1, p[1]], "nom": q}]
    for x, z in sorted(r, key=lambda p: (p[0] * 5 + p[1] * 3) % 17)[:3]:
        v.pose(x, 1, z, "d:lanterne_fer[pose=sol,facing=south]") if v.lire(x, 1, z) == 1 and (x + z) % 2 else None
    boucher(v, "stone")


@batiment("petit_baleine", "petit", (23, 8, 13), niveau=2, zones=P_, cave=2, note="squelette de baleine sur le sable, tente et matériel des biologistes")
def petit_baleine(v, alea, o):
    v.notes["rivage"] = 2
    e = "bone_block"
    cote = {5: 3, 8: 4, 11: 5, 14: 4}                                      # hauteur de chaque arceau
    haut_ = lambda x: 5 if 10 <= x <= 12 else 4 if 7 <= x <= 14 else 3 if 5 <= x <= 16 else 2 if 3 <= x <= 17 else 1  # noqa: E731
    for x in range(1, 19):
        v.pose(x, haut_(x), 6, avec(e, axis="x"))
    for x, h in cote.items():
        for s_ in (-1, 1):
            casse = alea.random() < .16
            v.pose(x, h, 6 + s_, avec(e, axis="z")) if not casse else None
            v.pose(x, h - 1, 6 + 2 * s_, e) if not casse and h > 2 else None
            v.boite(x, 1, 6 + 3 * s_, x, max(1, h - 2) if not casse else 1, 6 + 3 * s_, e)
    v.boite(18, 1, 4, 20, 2, 8, avec(e, axis="x")); v.boite(18, 3, 5, 19, 3, 7, avec(e, axis="x")); v.boite(21, 1, 5, 22, 1, 5, avec(e, axis="x")); v.boite(21, 1, 7, 22, 1, 7, avec(e, axis="x"))
    for q in ((19, 1, 4), (19, 1, 8), (18, 2, 4), (18, 2, 8), (20, 2, 6), (20, 2, 5), (20, 2, 7), (20, 1, 6)):
        v.pose(*q, 0)
    v.pose(0, 1, 5, avec(e, axis="z")); v.pose(0, 1, 7, avec(e, axis="z")); v.pose(8, 1, 11, avec(e, axis="x")); v.pose(13, 1, 11, avec(e, axis="z"))
    v.conteneur(3, 1, 2, "t2_tente_igloo", "south"); v.conteneur(8, 1, 1, "t3_valise_scientifique", "south"); v.pose(10, 1, 1, "d:table_metal"); v.pose(10, 2, 1, "d:microscope_labo[facing=south]"); v.pose(11, 1, 1, "d:chaise_metal[facing=west]")
    v.conteneur(13, 1, 1, "t2_glaciere", "south"); v.pose(5, 1, 9, "d:jonchee")
    surprise(v, o, [(15, 1, 1, "t5_glaciere_vaccins", "south"), (12, 1, 6, "t4_sac_a_dos", "south"), (15, 1, 1, "t3_sac_secours", "south")], 1, .6)
    v.entree(11, 12); galets(v, 3)
