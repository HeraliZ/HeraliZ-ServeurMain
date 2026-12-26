"""Bateaux à quai, à flot : y = 0 est l'EAU (poser à y 62 du monde), la coque descend de deux ou trois blocs. Étrave vers l'est (+x).

chalutier, remorqueur, vedette des garde-côtes, voilier."""

from registre import batiment
from _maritime import AIR, Brouillon, Coque, Repere, cloison, gabarit, pont, mouiller
from _lumiere import eclairer as completer
from _maritime_meubles import echanger, fouiller

BLANC, HUBLOT, VITRE, TOLE, FER = "d:panneau_polaire_blanc", "d:hublot", "d:verriere", "d:tole_larmee", "d:tole_larmee_mur"
ROUGE = ("d:roche_rouge", "d:roche_rouge_escalier")
DAL = "d:tole_larmee_dalle"


def rouf(D, x0, z0, x1, z1, y, h, mur=BLANC, toit=TOLE, debord=1, avant=False):
    """Petite superstructure : murs, toit débordant ; l'intérieur est vidé."""
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            for k in range(h):
                D.s(x, y + k, z, mur if x in (x0, x1) or z in (z0, z1) else AIR)
    for x in range(x0 - debord, x1 + debord + 1):
        for z in range(z0 - debord, z1 + debord + 1):
            b = x < x0 or x > x1 or z < z0 or z > z1
            D.s(x, y + h, z, DAL + "[type=top]" if b else toit)


def vitrer(D, cases):
    for (x, y, z) in cases:
        D.s(x, y, z, VITRE)


@batiment("chalutier", "maritime", (31, 19, 15), niveau=1, zones=("port",), cave=4, variantes=2, note="chalutier de 27 m à quai : passerelle, poste d'équipage, cale à poisson, portique et filets")
def chalutier(v, alea, o):
    L, B, H = 27, 8.6, 6
    demi, bord = gabarit(L, B, H, av=2.6, ar=0.6, elan=0.13, tableau=0.72, fin_ar=0.25)
    C = Coque(L, demi, bord, 3, haut=("prismarine_bricks", "prismarine_brick_stairs"), bas=ROUGE)
    D = Brouillon()
    cr = C.poser(D)
    pont(D, cr, 4, "spruce_planks", "dark_oak_planks")
    for (x, y, z) in cr:
        if y == 2:
            D.s(x, 1, z, "dark_oak_planks")
    # passerelle à l'avant du milieu : rez-de-pont (cuisine, couchettes) et timonerie
    rouf(D, 13, -3, 20, 3, 5, 3)
    rouf(D, 15, -2, 20, 2, 9, 3, debord=1)
    vitrer(D, [(20, y, z) for y in (10, 11) for z in (-1, 0, 1)] + [(x, y, s * 2) for x in (17, 18, 19) for y in (10, 11) for s in (-1, 1)] + [(15, 11, 0)])
    for x in (15, 18):
        for s in (-1, 1):
            D.s(x, 6, 3 * s, HUBLOT)
    for z in (-1, 1):
        D.s(20, 6, z, HUBLOT)
    # escalier du rouf à la timonerie, échelle de cale
    for i in range(4):
        for k in range(1, 4):
            D.ote(18 - i, 5 + i + k, -2) if 5 + i + k < 9 or i > 0 else None
        D.s(18 - i, 5 + i, -2, "spruce_stairs[facing=west]")
    D.ote(15, 9, -2)
    # portique arrière, enrouleur de chalut, mât
    for s in (-1, 1):
        D.boite(2, 5, 3 * s, 2, 11, 3 * s, "yellow_terracotta")
    D.boite(2, 12, -3, 2, 12, 3, "yellow_terracotta")
    for z in (-2, 2):
        D.s(2, 11, z, "chain")
        D.s(2, 10, z, "chain")
    D.boite(17, 13, 0, 17, 17, 0, FER)
    D.boite(17, 15, -1, 17, 15, 1, FER)
    D.s(17, 18, 0, "lightning_rod[facing=up]")
    # panneau de cale sur le pont arrière
    for x in range(6, 10):
        for z in range(-1, 2):
            if x in (6, 9) or abs(z) == 1:
                D.s(x, 5, z, "dark_oak_slab")
            else:
                D.ote(x, 4, z)
    cloison(D, cr, 11, 2, 3, "spruce_planks")
    D.ote(11, 2, 0)
    D.ote(11, 3, 0)
    dx, dy, dz = 2, -3, 7
    D.verser(v, dx, dy, dz)
    R = Repere(v, dx, dy, dz)
    R.porte(13, 5, 1, "d:porte_phare", "west", ouverte=True)
    R.porte(16, 9, 2, "d:porte_phare", "south")
    R.echelle(10, 2, 4, 0, "west", "ladder")
    R.pose(10, 4, 0, "ladder[facing=west]")
    for z in (-2, 0, 2):
        R.meuble(4, 5, z, "treuil_cable", "west") if z == 0 else R.meuble(4, 5, z, "filet_peche", "south") if z == 2 else None
    R.meuble(6, 5, -3, "casier_peche", "south"); R.meuble(7, 5, -3, "casier_peche", "south"); R.loot(9, 5, 3, "t2_caisse_peche", "north"); R.loot(11, 5, -3, "t3_bouee_sauvetage", "south")
    # carré : couchettes à l'avant, cuisine
    R.loot(14, 5, -2, "t1_cuisiniere", "south"); R.loot(14, 5, 2, "t2_etagere_conserves", "north"); R.meuble(16, 5, 2, "table_rustique", "north"); R.meuble(17, 5, 2, "chaise_bois", "west")
    R.loot(19, 5, 2, "t1_vestiaire", "north")
    R.pose(16, 7, 0, "d:lampe_urgence")
    # timonerie
    R.meuble(19, 9, 0, "barre_navire", "west"); R.meuble(19, 9, 1, "console_navigation", "west"); R.meuble(19, 9, -1, "radar_bord", "west"); R.loot(16, 9, 0, "t2_sac_randonnee", "east")
    # cale à poisson
    R.couchette(16, 2, -2, "west"); R.couchette(16, 2, 2, "west"); R.loot(13, 2, 2, "t2_malle", "north");
    R.loot(7, 2, -2, "t2_glaciere", "south"); R.loot(8, 2, 2, "t1_cagettes_marche", "north"); R.loot(6, 2, 0, "t2_bac_rangement", "east"); R.pose(8, 3, 0, AIR)
    # avant : guindeau
    R.meuble(24, 5, 0, "treuil_cable", "west") if R.libre(24, 5, 0) else None
    v.notes["sol"] = "eau"
    mouiller(v, 0)
    echanger(v, {"t2_etagere_conserves": "nourriture2_etagere_conserves_penchee", "t1_vestiaire": "t2_casiers_ecole_ouverts", "t1_cagettes_marche": "t1_casier_peche", "t2_bac_rangement": "t2_casier_peche"})
    fouiller(v, {"casier_peche": ("t1|t2", 1)})
    v.entree(11 + dx, 2 + dz, "south", y=5 + dy)


@batiment("remorqueur", "maritime", (27, 20, 15), niveau=1, zones=("port",), cave=4, variantes=2, note="remorqueur trapu : pneus de défense, grosse cheminée, passerelle haute")
def remorqueur(v, alea, o):
    L, B, H = 23, 9.4, 6
    demi, bord = gabarit(L, B, H, av=2.2, ar=0.5, elan=0.10, fin_av=0.40, fin_ar=0.34, plein=2.6)
    C = Coque(L, demi, bord, 3, haut=("smooth_red_sandstone", "smooth_red_sandstone_stairs"), bas=ROUGE)
    D = Brouillon()
    cr = C.poser(D)
    pont(D, cr, 4, TOLE, "d:carlingue_grise")
    for (x, y, z) in cr:
        if y == 2:
            D.s(x, 1, z, TOLE)
    rouf(D, 9, -3, 17, 3, 5, 3, debord=0)
    rouf(D, 12, -2, 17, 2, 9, 3, debord=1)
    vitrer(D, [(17, y, z) for y in (10, 11) for z in (-1, 0, 1)] + [(x, y, 2 * s) for x in (14, 15, 16) for y in (10, 11) for s in (-1, 1)] + [(12, y, z) for y in (11,) for z in (-1, 0, 1)])
    for x in (11, 13, 15):
        for s in (-1, 1):
            D.s(x, 6, 3 * s, HUBLOT)
    for s in (-1, 1):                                                      # deux cheminées courtes à bande rouge, derrière la passerelle
        for y in range(9, 14):
            D.s(10, y, 2 * s, "smooth_basalt" if y == 13 else "purple_concrete" if y in (11, 12) else "d:enduit_blanc")
    for i in range(4):                                                     # escalier intérieur vers la passerelle
        for k in range(1, 4):
            if 5 + i + k < 12:
                D.ote(16 - i, 5 + i + k, -2)
        D.s(16 - i, 5 + i, -2, "d:tole_larmee_escalier[facing=west]")
    D.boite(14, 13, 0, 14, 17, 0, FER); D.boite(14, 15, -1, 14, 15, 1, FER); D.s(14, 18, 0, "lightning_rod[facing=up]")
    D.boite(5, 5, -1, 5, 6, -1, "polished_deepslate"); D.boite(5, 5, 1, 5, 6, 1, "polished_deepslate"); D.boite(5, 7, -1, 5, 7, 1, "polished_deepslate")      # croc de remorque
    for x in range(2, L):                                                  # pneus tout autour de la coque
        if x % 3 == 0:
            for s in (-1, 1):
                z = C.peau(D, x, 5, s)
                if z is not None and D[x, 5, z + s] == "":
                    ax = "z" if x < L * 0.72 else "x"
                    D.s(x, 5, z + s, "d:pneu[axis=%s]" % ax)
                    D.s(x, 4, z + s, "d:pneu[axis=%s]" % ax)
    cloison(D, cr, 8, 2, 3, "d:carlingue_grise")
    D.ote(8, 2, 0)
    D.ote(8, 3, 0)
    dx, dy, dz = 2, -3, 7
    D.verser(v, dx, dy, dz)
    R = Repere(v, dx, dy, dz)
    R.porte(9, 5, 1, "d:porte_phare", "west"); R.porte(13, 9, 2, "d:porte_phare", "south", ouverte=True)
    R.pose(10, 4, -1, AIR); R.echelle(10, 2, 4, -1, "south", "ladder"); R.pose(10, 2, -2, TOLE); R.pose(10, 3, -2, TOLE)
    R.meuble(12, 5, 2, "table_metal", "north"); R.meuble(13, 5, 2, "chaise_metal", "west"); R.loot(16, 5, 2, "t1_vestiaire", "north"); R.loot(16, 5, 0, "t1_mini_frigo", "west"); R.loot(10, 5, 2, "t3_extincteurs", "north")
    R.pose(13, 7, 0, "d:lampe_urgence")
    R.meuble(16, 9, 0, "barre_navire", "west"); R.meuble(16, 9, 1, "console_navigation", "west"); R.meuble(16, 9, -1, "transmetteur_ordres", "west"); R.loot(13, 9, 0, "t3_sac_secours", "east")
    for x in (11, 12, 13):                                                 # moteur, sous le rouf
        R.pose(x, 2, 0, "d:panneau_polaire_gris"); R.pose(x, 3, 0, "lime_wool")
    R.loot(12, 2, 2, "t2_servante", "north"); R.loot(14, 2, -2, "t1_jerricans", "south"); R.meuble(9, 2, 2, "pompe_hydraulique", "north"); R.pose(11, 3, 2, "d:lampe_urgence")
    R.meuble(19, 5, 0, "treuil_cable", "west"); R.meuble(3, 5, 0, "touret_cable", "east")
    v.notes["sol"] = "eau"
    mouiller(v, 0)
    echanger(v, {"t2_servante": "t2_etagere_atelier_penchee", "t1_vestiaire": "t2_casiers_ecole_ouverts", "t1_mini_frigo": "nourriture2_refrigerateur_ouvert"})
    completer(v, mini=6)
    v.entree(7 + dx, 2 + dz, "south", y=5 + dy)


@batiment("vedette", "maritime", (23, 14, 11), niveau=3, zones=("port",), cave=3, variantes=2, note="vedette des garde-côtes, coque grise à bande rouge ; petit butin de secours")
def vedette(v, alea, o):
    L, B, H = 19, 6.2, 4
    demi, bord = gabarit(L, B, H, av=1.6, ar=0.0, elan=0.16, tableau=0.86, fin_av=0.55, bouchain=1.2)
    C = Coque(L, demi, bord, 1, haut=("d:panneau_polaire_gris", "d:panneau_polaire_gris_escalier"), bas=ROUGE)
    D = Brouillon()
    cr = C.poser(D, 0)
    pont(D, cr, 2, TOLE)
    for y in range(1, 6):                                                  # bande de couleur oblique à l'avant
        for s in (-1, 1):
            z = C.peau(D, 12 + y // 2, y, s)
            if z is not None and D[12 + y // 2, y, z] == "d:panneau_polaire_gris":
                D.s(12 + y // 2, y, z, "d:panneau_polaire_rouge")
    rouf(D, 7, -2, 12, 2, 3, 3, debord=0)
    vitrer(D, [(12, y, z) for y in (4, 5) for z in (-1, 0, 1)] + [(x, 5, 2 * s) for x in (9, 10, 11) for s in (-1, 1)] + [(7, 5, 1), (7, 5, -1)])
    D.boite(9, 7, 0, 9, 10, 0, FER); D.boite(9, 9, -1, 9, 9, 1, FER); D.s(9, 11, 0, "lightning_rod[facing=up]");
    dx, dy, dz = 2, -1, 5
    D.verser(v, dx, dy, dz)
    R = Repere(v, dx, dy, dz)
    R.porte(7, 3, 0, "d:porte_phare", "west")
    R.meuble(11, 3, 0, "barre_navire", "west"); R.meuble(11, 3, 1, "console_navigation", "west"); R.meuble(11, 3, -1, "console_sonar", "west"); R.loot(8, 3, 1, "t3_sac_secours", "north"); R.loot(8, 3, -1, "t3_malle_pompier", "south")
    R.loot(3, 3, 1, "t3_bouee_sauvetage", "west"); R.meuble(2, 3, -1, "groupe_ventilation")
    R.meuble(14, 3, 0, "projecteur", "east", pose="sol") if R.libre(14, 3, 0) else None
    v.notes["sol"] = "eau"
    mouiller(v, 0)
    echanger(v, {"t3_malle_pompier": "t3_casier_militaire_ouvert"})
    v.entree(5 + dx, 0 + dz, "south", y=3 + dy)


@batiment("voilier", "maritime", (21, 26, 9), niveau=1, zones=("port", "tcherno"), cave=3, variantes=3, note="voilier de croisière en bois verni, voiles ferlées ou déchirées ; carré et couchette avant")
def voilier(v, alea, o):
    L, B, H = 17, 5.4, 4
    demi, bord = gabarit(L, B, H, av=0.9, ar=0.3, elan=0.22, tableau=0.45, fin_av=0.60, fin_ar=0.45, bouchain=2.2, quille=0.6)
    bois = ("dark_oak_planks", "dark_oak_stairs") if o.get("bois", "sombre") == "sombre" else ("mangrove_planks", "mangrove_stairs")
    C = Coque(L, demi, bord, 2, haut=bois, bas=("polished_diorite", "polished_diorite_stairs"))
    D = Brouillon()
    cr = C.poser(D, 0)
    pont(D, cr, 3, "oak_planks")
    for x in range(6, 11):                                                 # rouf bas, vitré, capot ouvert
        for z in (-1, 0, 1):
            D.s(x, 4, z, "oak_slab" if z == 0 and x > 7 else bois[0] if abs(z) == 1 and x in (6, 10) else VITRE if abs(z) == 1 else "oak_slab")
            if x < 10:
                D.ote(x, 3, z)
    D.ote(6, 4, 0); D.ote(7, 4, 0)
    D.boite(11, 4, 0, 11, 7, 0, "d:enduit_sable_mur")                      # mât, bôme et voile ferlée
    D.boite(11, 8, 0, 11, 23, 0, "spruce_fence")
    D.boite(3, 7, 0, 10, 7, 0, "d:enduit_sable_mur")
    D.boite(4, 8, 0, 10, 8, 0, "bone_block[axis=x]")
    D.boite(11, 16, -1, 11, 16, 1, "spruce_fence")
    D.s(11, 24, 0, "lightning_rod[facing=up]")
    dx, dy, dz = 2, -2, 4
    D.verser(v, dx, dy, dz)
    R = Repere(v, dx, dy, dz)
    R.pose(6, 2, 0, AIR); R.pose(6, 1, 0, AIR); R.echelle(6, 1, 3, 0, "east", "ladder")
    R.loot(8, 1, 1, "t2_sac_randonnee", "north") if R.libre(8, 1, 1) else None
    R.loot(9, 1, -1, "nourriture2_loot_nourriture_4", "south") if R.libre(9, 1, -1) else None
    R.loot(10, 1, 0, "t2_glaciere", "west") if R.libre(10, 1, 0) else None
    R.meuble(2, 4, 0, "barre_navire", "west") if R.libre(2, 4, 0) else None
    v.notes["sol"] = "eau"
    mouiller(v, 0)
    v.entree(4 + dx, 0 + dz, "south", y=4 + dy)
