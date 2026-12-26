"""Petits lieux du désert, de l'île gelée et de la zone morte."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from registre import batiment  # noqa: E402
from _petits import *  # noqa: E402,F401,F403
from _palmiers import palmier, jeune  # noqa: E402

SOLS |= {"minecraft:sand", "heraliz_decors:sable_tasse", "minecraft:snow_block", "minecraft:sandstone"}
D_, N_, Z_ = ("desert",), ("neige",), ("mort",)


def dune(v, h, garde=None):
    return butte(v, h, 1, "sand", "sand", "d:couche_sable", garde)


def congere(v, h, garde=None):
    """Neige accumulée : blocs pleins puis couches fines."""
    for z in range(v.p):
        for x in range(v.l):
            k = float(h[z, x])
            if k <= .1 or garde and garde(x, z):
                continue
            n, r = int(k), int(round((k - int(k)) * 8))
            if r == 8:
                n, r = n + 1, 0
            for q in range(1, 1 + n):
                if v.lire(x, q, z) == 0:
                    v.pose(x, q, z, "snow_block")
            if r and v.lire(x, 1 + n, z) == 0:
                v.pose(x, 1 + n, z, "snow[layers=%d]" % r)


def pmur(v, pts, e, h, dalle=None, y=1):
    """Muret plein, arase mangée."""
    fait = set()
    for (a, b), (c, d) in zip(pts, pts[1:]):
        n = max(abs(c - a), abs(d - b), 1)
        for k in range(n + 1):
            x, z = round(a + (c - a) * k / n), round(b + (d - b) * k / n)
            if (x, z) in fait or not v.dedans(x, y, z):
                continue
            fait.add((x, z)); q = max(1, h - int(v.alea.random() < .3))
            v.boite(x, y - 1, z, x, y + q - 1, z, e)
            if dalle and v.alea.random() < .5:
                v.pose(x, y + q, z, sl(dalle))


@batiment("petit_puits_desert", "desert", (17, 14, 15), niveau=2, zones=D_, cave=6, note="puits du désert : margelle, treuil, abreuvoir, deux palmiers, mur d'ombre")
def petit_puits_desert(v, alea, o):
    m = choix(v, o, "mur", ["d:pise", "d:brique_crue", "d:pierre_sable"])
    tache(v, 8, 7, 5.5, 4.2, "d:sable_tasse", flou=.5)
    for x in range(6, 9):
        for z in range(5, 8):
            v.boite(x, -5, z, x, 1, z, "d:pierre_sable")
    v.vide(7, -2, 6, 7, 1, 6); v.boite(7, -5, 6, 7, -3, 6, "water")
    for z in (4, 8):
        v.boite(7, 1, z, 7, 3, z, "stripped_spruce_log")
    v.boite(7, 4, 4, 7, 4, 8, "stripped_spruce_log[axis=z]"); v.pose(7, 3, 6, "u:poulie[facing=east]"); v.pose(7, 2, 6, "u:seau_corde[facing=east]")
    # abreuvoir de pierre
    v.boite(10, 1, 5, 10, 1, 8, "d:pierre_sable"); v.pose(10, 1, 6, st("d:pierre_sable_escalier", "north")); v.pose(10, 1, 7, st("d:pierre_sable_escalier", "south"))
    # mur d'ombre et banquette, jarres
    pmur(v, [(3, 9), (3, 4), (5, 2), (10, 2)], m, 3); v.boite(4, 1, 5, 4, 1, 8, "d:pierre_sable_dalle[type=bottom]")
    for x, z in ((4, 3), (9, 3), (11, 3)):
        v.pose(x, 1, z, "d:jarre" if x != 9 else "d:petite_jarre") if v.lire(x, 1, z) == 0 else None
    palmier(v, 13, 1, 9, hauteur=9, courbe="leger", sens="west", alea=alea); palmier(v, 12, 1, 5, hauteur=7, alea=alea); jeune(v, 14, 1, 6)
    v.conteneur(5, 1, 4, "t2_panier", "south"); v.conteneur(5, 1, 10, "nourriture1_sacs_epices", "south")
    surprise(v, o, [(4, 1, 9, "t3_sac_carabine", "east"), (8, 1, 3, "t4_cantine", "south"), (4, 1, 9, "t4_sac_a_dos", "east")], 1, .6)
    v.entree(8, 14); v.pose(12, 1, 11, "dead_bush"); v.pose(2, 1, 11, "dead_bush")


@batiment("petit_campement_nomade", "desert", (23, 8, 19), niveau=2, zones=D_, note="campement nomade : trois tentes rayées autour du feu, tapis, jarres, une tente abattue")
def petit_campement_nomade(v, alea, o):
    t1, t2 = choix(v, o, "toile", [("d:toile_rayee_rouge", "d:toile_safran"), ("d:toile_safran", "d:toile_rayee_bleue"), ("d:toile_rayee_bleue", "d:toile_rayee_rouge")])
    def tente(x, z, l, p, t):
        """Tente basse : pans tombants à l'est et à l'ouest, faîte à trois blocs, ouverte au sud."""
        for a in range(l):
            for b in range(p):
                k = min(a, l - 1 - a)
                y = 1 + min(k, 2) if k < 2 else 3
                if k == 0:
                    v.pose(x + a, 1, z + b, t)
                elif k == 1:
                    v.pose(x + a, 2, z + b, t)
                else:
                    v.pose(x + a, 3, z + b, t)
                if k:
                    v.pose(x + a, 0, z + b, "d:sable_tasse")
        for a in range(2, l - 2):
            v.boite(x + a, 1, z, x + a, 2, z, t)
        v.pose(x + 1, 1, z, t); v.pose(x + l - 2, 1, z, t)
        for a in (2, l - 3):
            v.boite(x + a, 1, z + p - 1, x + a, 2, z + p - 1, "spruce_fence")
    tente(2, 2, 7, 5, t1); tente(13, 1, 8, 5, t2)
    # troisième tente à terre
    c2 = {"d:toile_rayee_rouge": "red_carpet", "d:toile_safran": "yellow_carpet", "d:toile_rayee_bleue": "blue_carpet"}[t2]
    for x, z in ((3, 11), (4, 11), (5, 11), (2, 12), (3, 12), (4, 12), (5, 12), (6, 12), (3, 13), (4, 13), (5, 13), (6, 13), (4, 14)):
        v.pose(x, 1, z, c2 if x % 2 else "white_carpet")
    v.pose(7, 1, 12, "d:jonchee"); v.boite(1, 1, 11, 1, 2, 11, "spruce_fence")
    feu(v, 11, 10, sol="gravel"); tache(v, 11, 10, 3.4, 2.6, "d:sable_tasse")
    for x, z, k in ((9, 10, "coussin"), (11, 12, "coussin_rouge"), (13, 11, "coussin_bleu"), (5, 4, "coussin"), (16, 3, "coussin_rouge"), (17, 4, "coussin")):
        v.pose(x, 1, z, "d:" + k) if v.lire(x, 1, z) in (0, 1) else None
    for x, z in ((4, 5), (5, 5), (15, 4), (16, 4)):
        v.pose(x, 1, z, "d:tapis_berbere" if x < 10 else "d:tapis_kilim") if v.lire(x, 1, z) in (0, 1) else None
    v.conteneur(4, 1, 3, "t2_malle", "south"); v.conteneur(6, 1, 4, "nourriture2_sacs_epices", "west"); v.conteneur(15, 1, 2, "t2_etagere_poteries", "south"); v.conteneur(18, 1, 2, "t2_valises_anciennes", "south")
    v.pose(5, 2, 4, "d:lanterne_fer[pose=plafond,facing=south]"); v.pose(17, 2, 3, "d:lanterne_fer[pose=plafond,facing=south]")
    for x, z in ((10, 4), (11, 4), (10, 5), (20, 7)):
        v.pose(x, 1, z, "d:jarre" if x % 2 else "d:petite_jarre")
    _s = "d:tache_sang[forme=%s,facing=south,pose=sol]"
    v.pose(7, 1, 9, _s % "trainee"); v.pose(6, 1, 10, _s % "gouttes")
    surprise(v, o, [(17, 1, 2, "t4_caisse_munitions_bois", "south"), (5, 1, 3, "t3_housse_fusil", "south"), (17, 1, 2, "t5_caisse_optiques", "south")], 1)
    v.entree(11, 17); v.pose(21, 1, 13, "dead_bush"); v.pose(1, 1, 16, "dead_bush")


def _caravane_modelee(v, alea, o):
    """La vraie caravane (on y entre), auvent en loques au sud, dune contre son flanc nord, la voiture devant le timon."""
    v.conteneur(7, 1, 5, "t2_caravane_abandonnee", "east")
    v.conteneur(16, 1, 5, choix(v, o, "auto", ["vehicules_voiture_civile_5_jaune", "vehicules_pick_up", "vehicules_voiture_civile_1_orange"]), "west")
    for x in (4, 9):
        v.boite(x, 1, 10, x, 2, 10, "spruce_fence")
    for x in range(4, 10):
        for z, h in ((7, "top"), (8, "top"), (9, "bottom"), (10, "bottom")):
            if not (x in (6, 7) and z == 10) and not (x == 6 and z == 9):
                v.pose(x, 3, z, sl("d:bache_kaki_dalle", h))
    v.meuble(8, 1, 9, "transat", "south"); v.conteneur(11, 1, 9, "t1_jerricans", "south"); v.conteneur(2, 1, 10, "t2_glaciere", "south"); v.conteneur(5, 1, 9, "t1_sacs_courses", "south"); v.entree(6, 12)
    n = champ(v, ech=4); h = np.zeros((v.p, v.l))
    for z in range(v.p):
        for x in range(v.l):
            h[z, x] = max(0, 3.0 - abs(z - 2.0) * (.95 if z < 2 else 1.15) - max(0, x - 11) * .24 + n[z, x] * .5) if z < 7 else 0
    dune(v, h, garde=lambda x, z: v.lire(x, 1, z) != 0)
    surprise(v, o, [(12, 1, 11, "t3_coffre_pickup", "south"), (3, 1, 8, "t4_sac_marin", "east"), (3, 1, 8, "t3_valise_arme", "east")], 1, .65)


@batiment("petit_caravane_sable", "desert", (21, 7, 15), niveau=2, zones=D_, cave=2, note="voiture et caravane avalées par une dune, auvent en loques, jerricans vides")
def petit_caravane_sable(v, alea, o):
    if dessine("caravane_abandonnee"):
        return _caravane_modelee(v, alea, o)
    c = choix(v, o, "caisse", ["d:bardage_blanc", "d:tole_blanche", "d:enduit_blanc"])
    # caravane : basse, bande de couleur, roues, bouts arrondis
    bande = choix(v, o, "bande", ["red_concrete", "d:beton_peint_bleu", "d:bardage_rouge"])
    v.boite(3, 1, 4, 10, 1, 7, "polished_deepslate"); v.boite(4, 1, 5, 9, 1, 6, "spruce_planks"); v.murs(3, 2, 4, 10, 2, 7, bande); v.murs(3, 3, 4, 10, 3, 7, c); v.vide(4, 2, 5, 9, 3, 6)
    v.boite(4, 4, 4, 9, 4, 7, c); v.boite(4, 4, 5, 9, 4, 6, sl("smooth_stone_slab", "top")); v.boite(3, 4, 4, 3, 4, 7, st("smooth_quartz_stairs", "east")); v.boite(10, 4, 4, 10, 4, 7, st("smooth_quartz_stairs", "west")); v.boite(4, 5, 5, 9, 5, 6, sl("smooth_stone_slab"))
    for x in (4, 8, 9):
        v.pose(x, 3, 7, "gray_stained_glass_pane")
    v.pose(4, 3, 4, "gray_stained_glass_pane"); v.pose(3, 3, 5, "gray_stained_glass_pane"); v.pose(3, 3, 6, "gray_stained_glass_pane")
    v.vide(6, 2, 7, 6, 3, 7); v.pose(6, 1, 7, "spruce_planks"); v.pose(6, 1, 8, sl("spruce_slab")); v.vide(6, 2, 8, 6, 3, 8); v.entree(6, 9)
    v.pose(9, 1, 8, "d:pneu"); v.pose(11, 1, 6, sl("polished_deepslate_slab")); v.pose(12, 1, 6, sl("polished_deepslate_slab"))
    v.conteneur(9, 2, 5, "t1_cuisine_meuble_casse", "west"); v.conteneur(8, 2, 5, "t1_mini_frigo", "south"); v.pose(4, 2, 5, "gray_carpet"); v.pose(4, 2, 6, "gray_carpet"); v.conteneur(5, 2, 5, "t1_tas_vetements", "south")
    v.conteneur(16, 1, 6, choix(v, o, "auto", ["vehicules_voiture_civile_5_jaune", "vehicules_pick_up", "vehicules_voiture_civile_1_orange"]), "west")
    # auvent déchiré
    for x in (3, 7):
        v.boite(x, 1, 11, x, 2, 11, "spruce_fence")
    for x in range(3, 8):
        for z, y, h in ((8, 4, "bottom"), (9, 3, "top"), (10, 3, "bottom"), (11, 3, "bottom")):
            if not (x in (5, 6) and z == 11) and not (x == 5 and z == 10):
                v.pose(x, y, z, sl("d:bache_kaki_dalle", h))
    v.meuble(7, 1, 10, "transat", "south") if v.libre(7, 1, 10) else None; v.conteneur(10, 1, 10, "t1_jerricans", "south"); v.conteneur(1, 1, 11, "t2_glaciere", "south")
    n = champ(v, ech=4); h = np.zeros((v.p, v.l))
    for z in range(v.p):
        for x in range(v.l):
            h[z, x] = max(0, 3.6 - abs(z - 2.6) * (.95 if z < 3 else 1.3) - max(0, x - 11) * .24 + n[z, x] * .5) if z < 9 else 0
    dune(v, h, garde=lambda x, z: v.lire(x, 1, z) != 0 or 3 <= x <= 10 and z > 7)
    surprise(v, o, [(7, 2, 5, "t3_valise_arme", "south"), (7, 2, 5, "t4_sac_marin", "south"), (12, 1, 11, "t3_coffre_pickup", "south")], 1, .65)


@batiment("petit_avant_poste", "desert", (21, 13, 17), niveau=3, zones=D_, cave=3, note="avant-poste du désert : tour de guet en pisé, cour murée, barrière sur la piste")
def petit_avant_poste(v, alea, o):
    m = choix(v, o, "mur", ["d:pise", "d:brique_crue", "d:enduit_sable"])
    # tour carrée, deux niveaux et terrasse
    v.piece(3, 0, 2, 9, 4, 8, mur=m, sol="d:dallage_sable", plafond="d:bois_palmier"); v.piece(3, 4, 2, 9, 8, 8, mur=m, sol="d:bois_palmier", plafond="d:bois_palmier")
    for x in range(3, 10):
        for z in range(2, 9):
            if x in (3, 9) or z in (2, 8):
                v.pose(x, 9, z, m); v.pose(x, 10, z, m) if (x + z) % 2 else None
    v.boite(3, 1, 2, 9, 1, 2, "d:pierre_sable"); v.murs(3, 1, 2, 9, 1, 8, "d:pierre_sable")
    for x in (4, 6, 8):                                                    # bouts de poutres
        v.pose(x, 8, 9, "d:rondin_palmier"); v.pose(x, 4, 9, "d:rondin_palmier")
    v.porte(6, 1, 8, "d:porte_cloutee_sombre", "south", ouverte=True); v.entree(6, 9)
    fenetre(v, 3, 2, 5, "west", 1, 1, "iron_bars"); fenetre(v, 9, 2, 4, "east", 1, 1, "iron_bars")
    for x, z, f in ((6, 8, "south"), (6, 2, "north"), (3, 5, "west"), (9, 5, "east")):
        v.boite(x, 6, z, x, 7, z, "d:fenetre_moucharabieh[facing=%s]" % f) if f == "south" else v.pose(x, 6, z, "air")
    v.volee(8, 1, 7, "north", 4, "spruce_stairs")
    v.volee(4, 5, 3, "south", 4, "spruce_stairs")
    v.pose(5, 9, 5, 1); v.pose(4, 9, 7, 1)
    # rez : salle de garde ; étage : couchages ; terrasse : guet
    v.conteneur(4, 1, 3, "t3_casier_militaire_ouvert", "south"); v.conteneur(5, 1, 3, "t4_bureau_militaire", "south"); v.conteneur(4, 1, 6, "nourriture2_sacs_epices", "east"); v.pose(4, 1, 7, "d:jarre")
    v.pose(7, 5, 3, "d:lit_camp_militaire[facing=south]"); v.conteneur(8, 5, 7, "t4_cantine", "west"); v.conteneur(7, 5, 7, "t4_rations", "north")
    v.pose(6, 3, 5, "lantern[hanging=true]"); v.pose(6, 7, 5, "lantern[hanging=true]")
    v.meuble(7, 9, 7, "sacs_sable", "south"); v.meuble(6, 9, 7, "sacs_sable", "south"); v.pose(8, 9, 4, "d:chaise_metal[facing=east]")
    surprise(v, o, [(7, 9, 3, "t5_poste_observation", "south"), (8, 5, 5, "t5_caisse_munitions_lourdes", "west"), (7, 9, 3, "t4_caisses_munitions", "south")], 1, .8)
    # cour murée, piste barrée
    pmur(v, [(10, 3), (18, 3), (19, 8), (18, 14), (13, 15)], m, 2, "d:pierre_sable_dalle"); pmur(v, [(8, 15), (2, 14), (2, 9)], m, 2, "d:pierre_sable_dalle")
    tache(v, 11, 11, 6, 3.2, "d:sable_tasse"); v.pose(9, 1, 15, "d:barrage_routier[facing=south]"); v.pose(12, 1, 15, "d:barrage_routier[facing=south]")
    v.conteneur(16, 1, 5, "t1_fut_brule", "west"); v.conteneur(12, 1, 4, "t4_jerricans", "south"); v.conteneur(14, 1, 10, "vehicules_pick_up", "west"); palmier(v, 4, 1, 12, hauteur=7, alea=alea)
    fondations(v, "sandstone")


@batiment("petit_char_ensable", "desert", (19, 7, 17), niveau=4, zones=D_ + Z_, cave=2, note="char abattu, à demi avalé par une dune, cratère et caisses éventrées")
def petit_char_ensable(v, alea, o):
    s_ = "sand" if o.get("sol", "sable") == "sable" else "coarse_dirt"
    v.conteneur(9, 1, 8, "vehicules_char_t_34_detruit", "east" if alea.random() < .5 else "west")
    n = champ(v, ech=4); h = np.zeros((v.p, v.l))
    for z in range(v.p):
        for x in range(v.l):
            h[z, x] = max(0, 2.7 - abs(z - 4.2) * .75 - abs(x - 8) * .17 + n[z, x] * .5) if z < 12 else 0
    for x in range(11, 18):                                                # cratère d'obus
        for z in range(10, 16):
            d = math.hypot(x - 14, z - 13)
            if d < 1.7:
                v.pose(x, 0, z, "air"); v.pose(x, -1, z, "gravel"); v.pose(x, 1, z, "air")
            elif d < 2.8:
                v.pose(x, 1, z, "d:couche_sable[niveau=%d]" % (3 + int(4 * alea.random()))) if v.lire(x, 1, z) == 0 else None
    dune(v, h, garde=lambda x, z: v.lire(x, 1, z) != 0)
    v.conteneur(4, 1, 12, "t4_caisses_militaires_renversees", "south"); v.conteneur(8, 1, 13, "t4_caisse_obus", "north"); v.pose(6, 1, 14, "d:sac_mortuaire[facing=east]"); v.conteneur(2, 1, 13, "t4_jerricans", "east")
    surprise(v, o, [(10, 1, 13, "t5_caisse_munitions_lourdes", "north"), (10, 1, 13, "t5_rack_obus", "north"), (3, 1, 15, "t5_casier_militaire_tombe", "north")], 1, .75)
    v.entree(8, 16); v.pose(1, 1, 9, "dead_bush") if v.lire(1, 1, 9) == 0 else None


@batiment("petit_igloo", "arctique", (19, 8, 17), niveau=3, zones=N_, cave=4, note="igloo de pêcheur : tunnel d'entrée, traîneau, trou de pêche dans la glace")
def petit_igloo(v, alea, o):
    cx, cz, R = 7, 6, 4.4
    for y in range(0, 6):
        for x in range(v.l):
            for z in range(v.p):
                d = math.sqrt((x - cx) ** 2 + ((y - .4) * 1.05) ** 2 + (z - cz) ** 2)
                if d <= R and y >= 1:
                    v.pose(x, y, z, "snow_block" if d > R - 1.15 else "air")
                elif d <= R and y == 0:
                    v.pose(x, 0, z, "packed_ice" if d < R - 1.2 else "snow_block")
    for x in range(v.l):                                                   # rond adouci par des couches de neige
        for z in range(v.p):
            for y in range(2, 7):
                if v.lire(x, y, z) == 0 and v.nom_de(x, y - 1, z) == "minecraft:snow_block" and v.dedans(x, y, z):
                    d = math.sqrt((x - cx) ** 2 + ((y - .4) * 1.05) ** 2 + (z - cz) ** 2)
                    v.pose(x, y, z, "snow[layers=%d]" % max(1, min(7, int((R + 1 - d) * 8)))) if d < R + 1 else None
    for z in range(9, 13):                                                 # tunnel
        v.boite(5, 1, z, 9, 1, z, "snow_block"); v.boite(6, 2, z, 8, 2, z, "snow_block"); v.pose(6, 1, z, "snow_block"); v.boite(7, 1, z, 7, 2, z, "air"); v.boite(6, 3, z, 8, 3, z, "snow_block"); v.pose(5, 2, z, "snow[layers=5]"); v.pose(9, 2, z, "snow[layers=5]"); v.pose(7, 0, z, "snow_block")
        v.boite(5, 1, z, 5, 1, z, "snow_block")
    v.entree(7, 13)
    v.pose(5, 1, 5, "brown_carpet"); v.pose(5, 1, 6, "brown_carpet"); v.pose(6, 1, 4, "brown_carpet"); v.pose(7, 1, 6, "campfire[lit=false]")
    v.conteneur(8, 1, 4, "t2_malle", "south"); v.conteneur(9, 1, 6, "t2_caisse_peche", "west"); v.pose(9, 1, 7, "d:lanterne_fer[pose=sol,facing=west]") if v.lire(9, 1, 7) == 1 else None
    # trou de pêche : glace, eau, siège
    for x in range(11, 18):
        for z in range(7, 14):
            d = math.hypot(x - 14, z - 10.2)
            if d < 3.3:
                v.pose(x, 0, z, "packed_ice")
            if d < 1:
                v.boite(x, -3, z, x, -1, z, "water"); v.pose(x, 0, z, "air"); v.pose(x, 1, z, 0)
    v.pose(13, 1, 12, "d:traineau[facing=east]"); v.conteneur(16, 1, 8, "nourriture2_casier_peche", "west"); v.pose(12, 1, 9, "d:chaise_paillee[facing=east]")
    v.pose(2, 1, 12, "d:skis_croises[facing=south]")
    surprise(v, o, [(6, 1, 8, "t4_sac_a_dos", "north"), (8, 1, 8, "t5_caisse_fusees", "north"), (6, 1, 8, "t3_sac_carabine", "north")], 1)
    n = champ(v, ech=4)
    congere(v, np.clip(n, 0, 1) * .8, garde=lambda x, z: v.lire(x, 1, z) != 0 or 6 <= x <= 8 and z > 12 or math.hypot(x - 14, z - 10) < 3.6 or v.lire(x, 0, z) != 0)
    for x in range(11, 18):                                                # poudrerie sur la glace
        for z in range(7, 14):
            if v.lire(x, 1, z) == 0 and v.nom_de(x, 0, z) == "minecraft:packed_ice" and alea.random() < .5:
                v.pose(x, 1, z, "snow[layers=1]")


@batiment("petit_trappeur_neige", "arctique", (17, 12, 15), niveau=3, zones=N_, cave=3, note="cabane de trappeur sous la neige : poêle, peaux, réserve, traîneau")
def petit_trappeur_neige(v, alea, o):
    x0, x1, z0, z1 = 3, 11, 3, 9
    v.boite(x0, 0, z0, x1, 0, z1, "spruce_planks"); v.vide(x0, 1, z0, x1, 7, z1)
    rondins(v, x0, 1, z0, x1, 4, z1, "oak_log")
    v.toit_pentes(x0, z0, x1, z1, 4, "d:bardeau_escalier", "x", pignon="oak_log[axis=z]"); combles(v, 6)
    for x in range(x0 - 1, x1 + 2):                                        # épais matelas de neige sur le toit
        for z in range(z0 - 1, z1 + 2):
            for y in range(11, 3, -1):
                if v.dedans(x, y, z) and "bardeau" in v.nom_de(x, y, z):
                    if v.dedans(x, y + 1, z) and v.lire(x, y + 1, z) == 0:
                        v.pose(x, y + 1, z, "snow_block" if 4 < z < 8 and y > 6 else "snow[layers=%d]" % int(alea.integers(4, 8))) if "dalle" not in v.nom_de(x, y, z) else v.pose(x, y + 1, z, "snow[layers=4]")
                    break
    v.porte(6, 1, z1, "d:porte_cloutee_sombre", "south"); v.entree(6, z1 + 1); fenetre(v, 9, 2, z1, "south", 1, 1, volet="spruce_trapdoor"); fenetre(v, x1, 2, 6, "east", 1, 1); fenetre(v, 8, 2, z0, "north", 1, 1)
    v.pose(4, 0, 4, "cobblestone"); v.pose(4, 1, 4, "d:poele_a_bois_arctique[facing=south]"); v.boite(4, 3, 4, 4, 9, 4, "polished_deepslate_wall"); v.pose(4, 10, 4, tr("iron_trapdoor", "south"))
    v.meuble(10, 1, 5, "lit_superpose_bois", "south"); v.conteneur(6, 1, 4, "t4_etagere_polaire_penchee", "south"); v.pose(4, 1, 7, "d:table_rustique"); v.pose(4, 1, 8, "d:chaise_paillee[facing=north]"); v.conteneur(10, 1, 8, "t2_coffre_bois", "west"); v.conteneur(8, 1, 8, "t3_caisse_pieges", "north")
    for x, z in ((7, 6), (8, 6), (7, 7), (8, 5)):
        v.pose(x, 1, z, "brown_carpet") if v.lire(x, 1, z) == 1 else None
    v.pose(7, 3, 6, "lantern[hanging=true]"); v.boite(7, 4, 4, 7, 4, 8, "stripped_spruce_log[axis=z]")
    surprise(v, o, [(4, 1, 6, "t5_casier_militaire_ouvert", "east"), (4, 1, 6, "t3_armoire_fusils_ouverte", "east"), (9, 1, 8, "t4_caisse_munitions_bois", "north")], 1, .8)
    buches(v, 13, 1, 4, 4, 2, "east"); v.pose(13, 1, 10, "d:traineau[facing=south]"); v.pose(2, 1, 11, "oak_log"); v.boite(9, 1, 11, 9, 2, 11, "spruce_fence"); v.boite(11, 1, 11, 11, 2, 11, "spruce_fence"); v.pose(10, 2, 11, "spruce_fence")
    n = champ(v, ech=4); h = np.zeros((v.p, v.l))
    for z in range(v.p):
        for x in range(v.l):
            e = math.hypot(max(x0 - 1 - x, 0, x - x1 - 1), max(z0 - 1 - z, 0, z - z1 - 1)); h[z, x] = max(0, 1.5 - e * .5 + n[z, x] * .7) if z < z1 + 1 else max(0, n[z, x] * .8)
    congere(v, h, garde=lambda x, z: v.lire(x, 1, z) != 0 or v.lire(x, 0, z) > 1 or 5 <= x <= 7 and z > z1)
    fondations(v, "cobblestone")


@batiment("petit_station_meteo", "arctique", (17, 12, 13), niveau=4, zones=N_ + ("sommet",), cave=8, note="station météo automatique : module sur pilotis, mât d'instruments, groupe électrogène gelé")
def petit_station_meteo(v, alea, o):
    c = choix(v, o, "caisse", ["d:panneau_polaire_orange", "d:panneau_polaire_rouge", "d:panneau_polaire_orange"])
    for x in (3, 9):
        for z in (3, 7):
            v.boite(x, -8, z, x, 2, z, "polished_deepslate_wall")
    v.piece(2, 3, 2, 10, 7, 8, mur=c, sol="d:tole_larmee", plafond="d:panneau_polaire_blanc")
    for x in (2, 10):
        for z in (2, 8):
            v.boite(x, 3, z, x, 7, z, "d:panneau_polaire_gris")
    v.boite(3, 3, 8, 9, 3, 8, "d:panneau_polaire_gris"); v.boite(2, 8, 2, 10, 8, 8, sl("d:panneau_polaire_gris_dalle"))
    v.porte(8, 4, 8, "d:porte_arctique", "south", ouverte=chance(v, None, "", .5)); fenetre(v, 4, 5, 8, "south", 2, 1); fenetre(v, 2, 5, 5, "west", 1, 1); fenetre(v, 5, 5, 2, "north", 2, 1)
    v.boite(7, 3, 9, 9, 3, 9, "d:tole_larmee")                             # palier et escalier métallique
    for i in range(3):
        for x in (8, 9):
            v.pose(x, 3 - i, 10 + i, st("d:tole_larmee_escalier", "north")) if 10 + i < 13 else None
    v.pose(7, 4, 9, "d:garde_corps"); v.entree(8, 12, y=1) if v.lire(8, 1, 12) in (0,) else v.entree(8, 9, y=4)
    # dedans : baies, pupitre, lit
    v.conteneur(3, 4, 3, "t4_baie_serveurs_ouverte", "south"); v.meuble(4, 4, 3, "baie_serveurs", "south"); v.conteneur(6, 4, 3, "t4_bureau_renverse", "south"); v.conteneur(9, 4, 4, "t4_caisse_radio", "west"); v.pose(3, 4, 6, "d:lit_camp_militaire[facing=south]"); v.conteneur(5, 4, 7, "nourriture3_cuisine_meuble_bas", "north")
    v.meuble(6, 4, 5, "papiers_au_sol", "south"); v.meuble(6, 6, 5, "neon_plafonnier_eteint", "south"); v.pose(9, 6, 6, "d:lampe_urgence")
    # mât d'instruments, haubans, groupe électrogène
    v.boite(14, 1, 4, 14, 6, 4, "polished_deepslate_wall"); v.pose(14, 7, 4, "d:station_auto") if "heraliz_decors:station_auto" in B.DEFS else None
    v.pose(13, 1, 8, "d:groupe_electrogene_polaire[facing=west]"); v.pose(14, 1, 10, "d:fut_gele"); v.pose(15, 1, 9, "d:fut_gele"); v.meuble(13, 1, 6, "touret_cable", "south"); v.pose(12, 1, 10, "d:caisse_materiel_polaire[facing=west]")
    surprise(v, o, [(9, 4, 6, "t5_caisse_transmissions", "west"), (9, 4, 7, "t6_station_satellite", "north"), (9, 4, 6, "t5_bloc_batteries", "west")], 1, .75)
    n = champ(v, ech=4); congere(v, np.clip(n, 0, 1) * 1.0, garde=lambda x, z: v.lire(x, 1, z) != 0 or 7 <= x <= 9 and z > 8)


@batiment("petit_decharge_toxique", "petit", (21, 7, 17), niveau=4, zones=Z_, cave=3, note="décharge clandestine de fûts : clôture forcée, flaques, combinaison abandonnée")
def petit_decharge_toxique(v, alea, o):
    tache(v, 10, 8, 8.5, 6, [("coarse_dirt", .55), ("gravel", .85), ("dirt", 1)], flou=.4)
    for x in range(2, 19):
        for z in (1, 15):
            v.pose(x, 1, z, "d:grillage_haut") if not (z == 15 and 8 <= x <= 11) and alea.random() < .93 else None
    for z in range(1, 16):
        for x in (2, 18):
            v.pose(x, 1, z, "d:grillage_haut") if alea.random() < .93 else None
    # fosse à demi comblée, fûts empilés et renversés
    for x in range(5, 12):
        for z in range(4, 10):
            d = math.hypot((x - 8) / 3.4, (z - 7) / 2.8)
            if d < 1:
                v.pose(x, 0, z, "air"); v.pose(x, 1, z, "air"); v.pose(x, -1, z, "gravel" if d > .6 else "mud")
    for x, y, z in ((6, 0, 6), (7, 0, 6), (8, 0, 7), (7, 0, 8), (9, 0, 6), (7, 1, 6), (13, 1, 4), (14, 1, 4), (14, 1, 5), (13, 1, 5), (13, 2, 4), (15, 1, 4), (4, 1, 11), (5, 1, 12)):
        v.pose(x, y, z, "d:fut_radioactif")
    for x, y, z, f in ((8, 0, 6, "east"), (10, 1, 11, "south"), (12, 1, 6, "west"), (6, 1, 12, "north")):
        v.pose(x, y, z, "d:fut_renverse[facing=%s]" % f)
    for x, y, z in ((9, 0, 7), (8, 0, 8), (10, 1, 12), (11, 1, 6)):
        v.pose(x, y, z, "d:flaque_toxique")
    v.pose(7, 1, 16, "u:panneau_radiation[facing=south]") if v.dedans(7, 1, 16) else None
    v.pose(16, 1, 11, "d:combinaison_nrbc[facing=west]"); v.pose(15, 1, 12, "d:masque_gaz_au_sol[facing=south]"); v.conteneur(16, 1, 13, "t3_caisse_securite_civile", "west"); v.conteneur(16, 1, 9, "t4_caisse_genie", "west"); v.conteneur(4, 1, 3, "t1_etagere_garage_tombee", "south"); v.conteneur(12, 1, 12, "t2_caisse_outils", "north")
    surprise(v, o, [(16, 1, 3, "t5_kit_decontamination", "south"), (16, 1, 7, "t5_caisse_nrbc", "west"), (16, 1, 3, "t6_valise_fonds", "south")], 1, .75)
    v.entree(9, 16); herbes(v, 8, ("dead_bush",))
