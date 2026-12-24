"""Découvertes (24/12, demande du propriétaire : « que tu te balades pas pendant 5 minutes sans jamais rien trouver, faut toujours qu'il y ait des petits trucs à droite à gauche ») : de
toutes petites scènes en forêt, en montagne, dans les prés, le désert, la neige et la zone morte, là où l'on marchait trop longtemps sans rien. Deux contenants en général (la moitié
environ est pleine à un instant), surtout du T1 et du T2, de temps en temps mieux. Places : donnees/decouvertes.json, écrit par « python villes/zz_decouvertes.py placer <poses.json> <plan.npz> »
(à relancer si des lieux bougent) ; une place prise depuis par autre chose est sautée. Même repère que les échouages (villes/plages.py)."""
import json
import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import _urbain as U  # noqa: E402
import plages as PG  # noqa: E402

VOIES, POSES = [], []
O = 2048
PLACES = Path(__file__).resolve().parent.parent / "donnees/decouvertes.json"


class Coin(PG.Coin):
    def air(s, a, b, h, e):
        """Un bloc en hauteur (toit, piquet haut) sans prendre la case du sol."""
        if e:
            x, z = s.w(a, b)
            s.P.ligne(x, z, s.y + h, e)

    def pierre(s, a, b, t="petit"):
        s.bloc(a, b, "d:rocher[taille=%s]" % t)

    def feu(s, a, b, e="campfire"):
        s.bloc(a, b, "%s[lit=false,facing=%s]" % (e, s.f("east")))

    def rondins(s, a, b, l, axe="x", e="spruce_log"):
        s.tronc(a, b, l, axe, e)

    def fouillis(s, n=2):
        for _ in range(n):
            s.bloc(int(s.rg.integers(-3, 4)), int(s.rg.integers(-3, 4)), "d:jonchee[taille=%s]" % ("petit" if s.rg.random() < .7 else "moyen"))

    def au_choix(s, *l):
        return str(s.rg.choice(l))


def gros(c, t1, t2, t3=(), t4=(), t5=()):
    """Le contenant qui fait plaisir : T1 un tiers, T2 quatre sur dix, T3 un sur six, T4 un sur quinze, T5 un sur cinquante."""
    k = c.rg.random()
    for part, l in ((.02, t5), (.09, t4), (.26, t3), (.66, t2), (1.1, t1)):
        if k < part and l:
            return str(c.rg.choice(list(l)))
    return str(c.rg.choice(list(t2 or t1 or t3)))


SACS = (("t1_sac_a_main", "t1_cartable", "t1_sacs_courses"), ("t2_sac_randonnee", "t2_sac_sport", "t2_sacoche"), ("t3_sac_chasse", "t3_sac_police", "t3_sac_secours", "t3_sac_carabine"), ("t4_sac_a_dos", "t4_sac_infirmier", "t4_paquetage"), ("t5_sac_radio",))
CORPS = tuple("t1_cadavre_zombie_%d" % i for i in (1, 3, 5, 7, 9, 11, 13, 15, 17, 19))


# ---------------------------------------------------------------------------------------------------------------- forêt
def feu_de_chasseur(c):
    c.feu(0, 0)
    c.rondins(-1, 2, 3)
    c.rondins(-3, -1, 2, "z")
    c.conteneur(2, 1, gros(c, SACS[0], SACS[1], ("t3_coffre_chasse", "t3_sac_chasse", "t3_housse_fusil"), ("t4_sac_a_dos",)), "west")
    c.conteneur(1, -2, c.au_choix("nourriture1_loot_nourriture_10", "t1_sacs_courses", "t2_panier", "t2_glaciere"))


def souche_cachette(c):
    """Une caisse sous les racines d'une souche."""
    e = c.au_choix("dark_oak_wood", "spruce_wood")
    c.bloc(0, 0, e, "moss_carpet")
    for a, b in ((-1, 0), (1, 1), (0, -1)):
        c.bloc(a, b, "%s[axis=%s]" % (e, c.axe("x" if b == 0 else "z")), enfonce=1)
    c.conteneur(1, 0, gros(c, ("t1_palette_cartons", "t1_caisses_biere"), ("t2_coffre_bois", "t2_malle", "t2_caisse_outils"), ("t3_caisse_cartouches", "t3_coffre_chasse"), ("t4_caisse_munitions_bois", "t4_caisse_fusils"), ("t5_caisse_optiques",)), "east")
    c.pierre(-2, 1, "moyen")
    c.pierre(2, -1)


def appentis(c):
    """Abri de branches : trois jours de pluie ont suffi."""
    e = c.au_choix("spruce", "dark_oak")
    c.conteneur(0, 1, gros(c, SACS[0], ("t2_materiel_camping", "t2_sac_randonnee"), ("t3_sac_tactique", "t3_coffre_chasse"), ("t4_paquetage_tente",)), "north")
    for a in (-1, 1):
        c.bloc(a, 0, e + "_fence", e + "_fence")
    for a in (-1, 0, 1):
        c.air(a, 0, 2, e + "_slab[type=bottom]")
        c.air(a, 1, 1, "%s_stairs[facing=%s,half=bottom]" % (e, c.f("north")))
        c.bloc(a, 2, "%s_stairs[facing=%s,half=bottom]" % (e, c.f("north")))
    c.bloc(1, 1, "blue_carpet")
    c.feu(0, -2)
    c.conteneur(-3, 0, c.au_choix("t1_caisses_biere", "t1_sacs_poubelle", "nourriture1_loot_nourriture_10"), "east")


def stere(c):
    """Bois coupé, bûcheron parti."""
    for a in range(-2, 2):
        c.bloc(a, 1, *["spruce_log[axis=%s]" % c.axe("z")] * (3 if a in (-1, 0) else 2))
    c.bloc(2, 1, "spruce_log[axis=%s]" % c.axe("z"))
    c.bloc(-1, -2, "stripped_spruce_log[axis=y]")
    c.conteneur(1, -1, gros(c, ("t1_etabli_outils", "t1_pneus"), ("t2_caisse_outils", "t2_servante", "t2_etabli_outils"), ("t3_jerricans_essence",)))
    c.conteneur(-3, -1, c.au_choix("t1_caisses_biere", "t2_bottes_paille", "t2_glaciere"), "east")


def campement(c):
    c.conteneur(-1, 1, gros(c, ("t2_tente_igloo",), ("t2_tente_igloo",), ("t3_tente_igloo",), ("t4_tente_igloo",)))
    c.feu(1, -1)
    c.pierre(2, 0)
    c.pierre(0, -2)
    c.conteneur(3, 1, gros(c, SACS[0], SACS[1]), "west")
    c.fouillis(1)


def randonneur(c):
    """Il n'est jamais redescendu."""
    c.conteneur(0, 0, c.au_choix(*CORPS), c.au_choix("north", "south"))
    c.conteneur(2, 1, gros(c, ("t2_sac_randonnee",), ("t2_sac_randonnee",), ("t3_sac_secours", "t3_sac_chasse"), ("t4_sac_a_dos",), ("t5_sac_parachute",)), "west")
    c.pierre(-2, 1, "moyen")
    c.fouillis(1)


def table_pique_nique(c):
    c.meuble(-1, 1, "table_pique_nique", "south")
    c.conteneur(-2, -2, gros(c, ("t1_sacs_courses", "t1_caisses_biere"), ("t2_panier", "t2_glaciere"), ("t3_glaciere_gibier",)))
    c.meuble(2, -1, "poubelle_ville", "north") if c.rg.random() < .5 else c.bloc(2, -1, "d:jonchee[taille=petit]")
    c.conteneur(3, 1, c.au_choix("t1_poubelle_metal", "t1_corbeille_rue"), "west")


def affut(c):
    """Palissade de chasse : on tire sans être vu."""
    e = c.au_choix("spruce", "dark_oak")
    for a in range(-2, 3):
        c.bloc(a, 1, "%s_planks" % e if a % 2 == 0 else "%s_fence" % e, "%s_fence" % e if c.rg.random() < .6 else None)
    c.bloc(0, 0, "stripped_%s_log[axis=y]" % e)
    c.conteneur(-1, -1, gros(c, ("t1_caisses_biere",), ("t2_caisse_outils", "t2_sac_sport"), ("t3_coffre_chasse", "t3_housse_fusil", "t3_caisse_cartouches", "t3_ratelier_chasse"), ("t4_caisse_munitions_bois",)))
    c.conteneur(2, -1, c.au_choix("t3_sacs_appats", "t2_seau", "t2_sacs_grain"), "west")


def velo(c):
    c.meuble(0, 0, "velo_abandonne", c.au_choix("north", "south"))
    c.conteneur(-2, 1, gros(c, SACS[0], SACS[1], SACS[2][:1]), "east")
    c.fouillis(2)


def pieges(c):
    c.conteneur(0, 0, gros(c, ("t1_palette_cartons",), ("t2_clapier", "t2_coffre_bois"), ("t3_caisse_pieges", "t3_glaciere_gibier"), ("t4_cantine",)))
    c.bloc(2, 0, "spruce_fence", "spruce_fence")
    c.bloc(2, 1, "spruce_fence")
    c.conteneur(-2, 1, "t3_sacs_appats" if c.rg.random() < .4 else "t2_seau", "east")
    c.pierre(1, -2)


# ---------------------------------------------------------------------------------------------------------------- prés, campagne
def charrette(c):
    c.bloc(0, 1, "hay_block[axis=%s]" % c.axe("x"), "hay_block[axis=%s]" % c.axe("x"))
    c.bloc(1, 1, "hay_block[axis=%s]" % c.axe("x"))
    c.bloc(-1, 1, "hay_block[axis=%s]" % c.axe("z"))
    c.conteneur(-2, -1, gros(c, ("t1_cagettes_marche",), ("t2_brouette", "t2_outils_jardin", "t2_bidons_lait"), ("t3_jerricans_essence",)), "east")
    c.conteneur(1, -1, c.au_choix("t2_sacs_grain", "t2_caisses_pommes", "t2_caisse_ferme"))


def muret(c):
    """Coin de muret effondré, quelqu'un s'y est abrité du vent."""
    for a, h in ((-3, 1), (-2, 2), (-1, 2), (0, 2), (1, 1)):
        c.bloc(a, 2, *["d:pierre_seche"] * h)
    c.bloc(-3, 1, "d:pierre_seche")
    c.bloc(-3, 0, "cobblestone_slab")
    c.feu(-1, -1)
    c.conteneur(-1, 1, gros(c, SACS[0], SACS[1], SACS[2], SACS[3]))
    c.conteneur(2, 0, c.au_choix("t1_caisses_biere", "t1_sacs_poubelle", "t2_seau"), "west")


def ruches(c):
    for a in (-2, 0):
        c.conteneur(a, 1, "t2_ruche")
    c.conteneur(2, 0, c.au_choix("t2_outils_jardin", "t2_caisse_bouteilles", "t2_coffre_jardin"), "west")
    c.bloc(-1, -1, "dandelion")
    c.bloc(1, -2, "cornflower")


def epouvantail(c):
    c.meuble(0, 0, "mannequin", "north")
    c.bloc(1, 0, "hay_block[axis=%s]" % c.axe("x"))
    c.conteneur(2, 1, gros(c, ("t1_pots_peinture",), ("t2_sacs_engrais", "t2_outils_jardin", "t2_seau"), ("t3_coffre_chasse",)), "west")
    c.conteneur(-2, -1, c.au_choix("t2_caisses_pommes", "t2_brouette", "t1_cagettes_marche"), "east")


def abreuvoir(c):
    for a in (-1, 0, 1):
        c.bloc(a, 1, "mossy_stone_brick_slab[type=bottom]")
    c.bloc(-2, 1, "cobblestone_wall", "cobblestone_wall")
    c.conteneur(2, 0, gros(c, ("t1_poubelle_metal",), ("t2_bidons_lait", "t2_tonneau", "t2_sacs_grain"), ("t3_malle_pompier",)), "west")
    c.conteneur(0, -1, c.au_choix("t2_seau", "t2_bottes_paille"))


def frigo_au_champ(c):
    """Dépôt sauvage : rien à voir ici, circulez."""
    c.conteneur(-1, 0, c.au_choix("t1_lave_linge", "t1_mini_frigo", "t1_cuisiniere"))
    c.conteneur(1, 0, c.au_choix("t1_matelas", "t1_canape_use", "t1_pneus"))
    c.conteneur(0, 2, gros(c, ("t1_cartons_eventres", "t1_sacs_poubelle"), ("t2_cartons", "t2_valise"), ("t3_cartons_eventres",)))
    c.fouillis(3)


# ---------------------------------------------------------------------------------------------------------------- montagne
def cairn(c):
    """Tas de pierres d'un marcheur ; il a laissé de quoi tenir une nuit."""
    c.bloc(0, 0, "mossy_cobblestone", "cobblestone_slab[type=bottom]")
    c.pierre(1, 0, "grand")
    c.pierre(0, 1, "moyen")
    c.pierre(-1, 0, "moyen")
    c.pierre(1, 1)
    c.conteneur(1, -2, gros(c, ("t2_sac_randonnee",), ("t2_sac_randonnee", "t2_trousse_secours", "t2_malle"), ("t3_malle_balisage", "t3_sac_secours", "t3_valise_scientifique"), ("t4_caisse_lampes", "t4_sac_a_dos"), ("t5_caisse_transmissions",)))
    c.conteneur(-2, -1, "nourriture1_loot_nourriture_10" if c.rg.random() < .5 else "t1_sacs_courses", "east")


def alpiniste(c):
    c.conteneur(-1, 1, gros(c, ("t2_tente_igloo",), ("t2_tente_igloo",), ("t3_tente_igloo",), ("t4_tente_igloo",)))
    c.pierre(2, 1, "moyen")
    c.conteneur(2, -1, gros(c, ("t2_materiel_camping",), ("t2_materiel_camping", "t2_glaciere"), ("t3_sac_secours",), ("t4_sac_a_dos",)), "west")
    c.fouillis(1)


def largage_rate(c):
    """Une caisse tombée du ciel, éventrée sur les rochers."""
    c.conteneur(0, 0, gros(c, ("t2_cartons_eventres",), ("t2_cartons_eventres",), ("t3_cartons_eventres", "t3_caisse_securite_civile"), ("t4_caisse_conserves", "t4_rations", "t4_caisse_medicale"), ("t5_aide_humanitaire", "t5_palette_largage")))
    c.meuble(2, 1, "toile_tendue", "south")
    c.pierre(-2, 0, "moyen")
    c.conteneur(-1, 2, c.au_choix("t1_cartons_ecrases", "t2_cartons", "t1_palette_cartons"))


def mineur(c):
    c.conteneur(-1, 1, gros(c, ("t1_wagonnet_renverse",), ("t2_wagonnet_renverse",), ("t3_wagonnet_renverse",)))
    c.pierre(2, 1, "moyen")
    c.conteneur(1, -2, gros(c, ("t2_seau",), ("t2_caisse_outils", "t2_servante"), ("t3_jerricans_essence",), ("t4_caisse_explosifs",)))
    c.pierre(-2, -1)


def signal(c):
    """Balise de sauvetage posée à la hâte."""
    c.bloc(0, 0, *["d:balise_polaire[case=%d,facing=%s]" % (i, c.f("north")) for i in (0, 1)])
    for a, b in ((-1, 1), (1, 1), (0, -1)):
        c.pierre(a, b)
    c.conteneur(2, -1, gros(c, ("t2_trousse_secours",), ("t2_trousse_secours", "t2_malle"), ("t3_malle_pompier", "t3_malle_balisage", "t3_trousse_soins"), ("t4_poste_radio", "t4_caisse_fumigenes")), "west")
    c.conteneur(-2, -1, c.au_choix("t1_sacs_courses", "nourriture1_loot_nourriture_10"), "east")


# ---------------------------------------------------------------------------------------------------------------- désert
def jarres(c):
    c.bloc(-1, 1, "d:jarre")
    c.bloc(0, 1, "d:petite_jarre")
    c.bloc(-2, 0, "d:petite_jarre")
    c.conteneur(1, 0, gros(c, ("t1_etagere_poteries", "t1_etal_marche"), ("t2_coffre_bois", "t2_malle", "t2_valises_anciennes"), ("t3_coffre_chasse",), ("t4_cantine_officier",)))
    c.conteneur(-1, -2, c.au_choix("nourriture1_sacs_epices", "t1_sacs_courses", "t2_panier"))
    c.sable(1, 1, 2.6, 3)


def ossements(c):
    """Il a marché trop loin sans eau."""
    c.pierre(0, 2, "grand")
    c.pierre(1, 2, "moyen")
    c.bloc(-2, 1, "dead_bush")
    c.conteneur(-1, -1, c.au_choix(*CORPS))
    c.conteneur(2, -1, gros(c, SACS[0], SACS[1], SACS[2], SACS[3]), "west")
    c.sable(0, 1, 2.8, 4)


def caisse_ensablee(c):
    c.conteneur(0, 0, gros(c, ("t1_palette_cartons",), ("t2_caisse_ferme", "t2_malle", "t2_coffre_bois"), ("t3_caisse_douane", "t3_malle_pompier"), ("t4_caisse_bois_longue", "t4_caisse_munitions_bois", "t4_cantine"), ("t5_caisse_mines",)))
    c.bloc(2, 1, "d:rocher[taille=moyen]")
    c.conteneur(-2, 1, c.au_choix("t1_sacs_courses", "t1_pneus"), "east")
    c.sable(0, 0, 2.6, 3)
    c.sable(-2, 1, 2.2, 2)


def toile(c):
    """Un coin d'ombre."""
    for a, b in ((-2, -1), (2, -1), (-2, 1), (2, 1)):
        c.bloc(a, b, "spruce_fence", "spruce_fence")
    for a in range(-2, 3):
        for b in (-1, 0, 1):
            c.air(a, b, 2, "d:bache_kaki_dalle" if c.rg.random() < .93 else None)
    c.conteneur(0, 0, gros(c, ("t1_cagettes_marche",), ("t2_glaciere", "t2_coffre_bois", "t2_materiel_camping"), ("t3_jerricans_essence", "t3_sac_tactique"), ("t4_sac_eau", "t4_caisse_radio")))
    c.bloc(-1, 0, "yellow_carpet")
    c.conteneur(1, 1, c.au_choix("t1_sacs_courses", "nourriture1_sacs_epices"))


def bidons_du_desert(c):
    c.meuble(-2, 0, "fut_renverse", "east")
    c.meuble(1, 1, "fut_renverse", "south")
    c.conteneur(0, -1, gros(c, ("t1_fut_brule", "t1_pneus"), ("t2_tonneau", "t2_caisse_outils"), ("t3_jerricans_essence",), ("t4_futs",)))
    c.conteneur(2, -1, c.au_choix("t1_pneus", "t1_poubelle_metal"), "west")
    c.sable(-2, 0, 2.2, 3)


# ---------------------------------------------------------------------------------------------------------------- neige
def traineau(c):
    c.bloc(0, 1, "d:traineau[facing=%s]" % c.f("east"))
    c.conteneur(1, -1, gros(c, ("t2_malle",), ("t2_materiel_camping", "t2_malle"), ("t3_malle_balisage", "t3_sac_secours"), ("t4_norvegiens_cuisine", "t4_caisse_lampes"), ("t5_caisse_fusees",)))
    c.conteneur(-2, 0, c.au_choix("t1_sacs_courses", "t2_glaciere"), "east")


def balise_de_neige(c):
    c.bloc(0, 0, "d:balise_polaire[case=0,facing=%s]" % c.f("north"), "d:balise_polaire[case=1,facing=%s]" % c.f("north"))
    c.conteneur(2, 0, gros(c, ("t2_trousse_secours",), ("t2_trousse_secours", "t2_caisse_outils"), ("t3_valise_scientifique", "t3_malle_balisage"), ("t4_caisse_radio", "t4_poste_radio"), ("t5_rack_carottes",)), "west")
    c.conteneur(-1, -2, c.au_choix("t1_caisses_biere", "t1_palette_cartons"))


def tente_gelee(c):
    c.conteneur(-1, 1, gros(c, ("t2_tente_igloo",), ("t3_tente_igloo",), ("t3_tente_igloo",), ("t4_tente_igloo",)))
    c.feu(1, -2)
    c.conteneur(3, 0, gros(c, SACS[1], SACS[1], SACS[2], ("t4_paquetage", "t4_sac_a_dos")), "west")
    c.bloc(-2, -1, "d:fut_gele")


def muret_de_neige(c):
    """Trois blocs de neige contre le vent : le poste d'un guetteur."""
    for a in range(-2, 3):
        c.bloc(a, 1, *["snow_block"] * (2 if abs(a) < 2 else 1))
    c.bloc(-2, 0, "snow_block")
    c.conteneur(-1, 0, gros(c, ("t2_malle",), ("t2_malle", "t2_coffre_bois"), ("t3_caisse_cartouches", "t3_sac_carabine"), ("t4_caisse_munitions_bois", "t4_sac_a_dos", "t4_rations"), ("t5_caisse_optiques",)))
    c.conteneur(1, -1, c.au_choix("nourriture1_loot_nourriture_10", "t1_sacs_courses"))


# ---------------------------------------------------------------------------------------------------------------- zone morte
def contamines(c):
    c.meuble(-2, 1, "fut_renverse", "east")
    c.conteneur(0, 0, c.au_choix(*CORPS), c.au_choix("north", "south"))
    c.conteneur(2, 0, gros(c, ("t1_fut_brule",), ("t2_caisse_outils", "t2_valise"), ("t3_valise_scientifique", "t3_trousse_soins"), ("t4_caisse_medicale", "t4_sac_infirmier"), ("t5_kit_decontamination", "t5_caisse_nrbc")), "west")
    c.fouillis(2)


def barricade(c):
    c.meuble(-1, 1, "sacs_sable", "south")
    c.meuble(0, 1, "sacs_sable", "south")
    c.meuble(1, 1, "sacs_sable_angle", "south")
    c.bloc(-3, 0, "u:herisson")
    c.conteneur(0, 0, gros(c, ("t2_caisse_outils",), ("t2_caisse_outils", "t2_sac_sport"), ("t3_sac_tactique", "t3_caisse_cartouches"), ("t4_caisses_munitions", "t4_sac_a_dos", "t4_gilets_pare_balles"), ("t5_caisse_munitions_lourdes",)))
    c.conteneur(-1, -2, c.au_choix("munitions1_loot_munitions_1", "t1_fut_brule", "t1_pneus"))


def camp_brule(c):
    c.feu(0, 0)
    c.conteneur(-2, 1, "t1_fut_brule", "east")
    c.conteneur(2, 1, gros(c, ("t1_matelas",), ("t2_valise", "t2_sac_sport"), ("t3_sac_police",), ("t4_cantine",)), "west")
    c.conteneur(0, -2, c.au_choix("t1_sacs_poubelle", "t1_cartons_eventres", "t1_caddie_renverse"))
    c.fouillis(2)


SCENES = {
    "forêt": [feu_de_chasseur, souche_cachette, appentis, stere, campement, randonneur, affut, pieges, table_pique_nique, velo, souche_cachette, signal],
    "campagne": [charrette, muret, ruches, epouvantail, abreuvoir, frigo_au_champ, table_pique_nique, velo, randonneur, feu_de_chasseur, campement],
    "montagne": [cairn, alpiniste, largage_rate, mineur, signal, randonneur, cairn],
    "désert": [jarres, ossements, caisse_ensablee, toile, bidons_du_desert, randonneur, largage_rate],
    "neige": [traineau, balise_de_neige, tente_gelee, muret_de_neige, randonneur, largage_rate, cairn],
    "zone morte": [contamines, barricade, camp_brule, bidons_du_desert, randonneur, frigo_au_champ],
    "plage": [randonneur, feu_de_chasseur, bidons_du_desert],
}


def amenager(T, poses):
    P, n, faits, sautees = U.Pinceau(T), {}, [], 0
    if not PLACES.exists():
        return np.zeros((0, 4), np.int64), []
    for x, z, q, decor in json.loads(PLACES.read_text(encoding="utf-8")):
        c = (slice(z + O - 6, z + O + 7), slice(x + O - 6, x + O + 7))
        if (~np.isin(T["occupe"][c], (0, 3))).any() or (T["eau"][c] > T["h"][c]).any():             # 3 : talus d'une route, libre
            sautees += 1
            continue
        rg = np.random.default_rng([x + 9999, z + 9999, 31])
        voisins = {f for _, f in sorted(faits, key=lambda t: math.hypot(t[0][0] - x, t[0][1] - z))[:5]}
        l = [s for s in SCENES[decor] if s not in voisins] or SCENES[decor]
        sc = l[int(rg.integers(len(l)))]
        k, avant = Coin(P, x, z, q, rg), len(P.loot)
        sc(k)
        for a, b in k.pris:
            T["occupe"][b + O, a + O] = 7
        if len(P.loot) > avant:
            faits.append(((x, z), sc))
            n[sc.__name__] = n.get(sc.__name__, 0) + 1
    niv = {}
    for *_, k in P.loot:
        i = next(ch for ch in k if ch.isdigit())
        niv[i] = niv.get(i, 0) + 1
    print("[découvertes] %d scènes (%d places sautées), %d conteneurs %s : %s" % (len(faits), sautees, len(P.loot), dict(sorted(niv.items())), ", ".join("%s %d" % t for t in sorted(n.items(), key=lambda t: -t[1]))))
    out = [np.array([p], np.int64) for p in P.pts]
    return (np.concatenate(out) if out else np.zeros((0, 4), np.int64)), P.loot


# ---------------------------------------------------------------------------------------------------------------- places (une fois ; écrit donnees/decouvertes.json)
def placer(poses, plan, ecart=62.0, reserves=(), dire=print):
    """Là où l'on est le plus loin de tout contenant, on met une scène, et on recommence jusqu'à ce que rien ne soit à plus de `ecart` blocs. Jamais près d'une route (scènes de l'équipe des
    routes), d'un bâtiment, de l'eau, ni sur une pente raide ; en mer : au hasard des forêts et des reliefs d'abord, les grands prés plats restent aux bases."""
    from scipy import ndimage as nd
    z = np.load(plan)
    b = np.load(Path(__file__).resolve().parent.parent / "terrain/terrain.npz")
    h, n8, eau, occ, bio, foret = z["h"].astype(float), z["n"], b["eau"], z["occupe"], b["bio"], b["foret"]
    import zy_replats as RP                                           # rien sur les replats où l'on pose sa base
    occ = occ.copy()
    for x, zz, r, _, _ in json.loads(RP.PLACES.read_text(encoding="utf-8")) if RP.PLACES.exists() else ():
        w = r + 24
        occ[zz + O - w:zz + O + w + 1, x + O - w:x + O + w + 1][RP.forme(x, zz, r, 5, w) < 1] = 7
    s = (h + n8 / 8.0)[1::2, 1::2]
    sec = (eau < -90)[1::2, 1::2]
    o = occ[1::2, 1::2]
    raide = nd.maximum_filter(s, 5) - nd.minimum_filter(s, 5)
    libre = nd.distance_transform_edt(o == 0) * 2
    route = nd.distance_transform_edt(~np.isin(o, (1, 2, 4))) * 2
    mouille = nd.distance_transform_edt(sec) * 2
    lab, _ = nd.label(nd.binary_opening(sec, iterations=2))
    t = np.bincount(lab.ravel())
    t[0] = 0
    grandes = np.isin(lab, np.flatnonzero(t * 4 > 20000))
    m = sec & grandes & (raide <= 3.2) & (libre >= 12) & (route >= 22) & (mouille >= 9) & (s >= 63)
    d = np.full(s.shape, 1e9, np.float32)
    P = [(c[0], c[2]) for p in json.load(open(poses)) if p["ville"] != "zz_decouvertes" for c in p["loot"]] + [tuple(r) for r in reserves]
    g = np.ones(s.shape, bool)
    for x, zz in P:
        i, j = (int(zz) + O) // 2, (int(x) + O) // 2
        if 0 <= i < 2048 and 0 <= j < 2048:
            g[i, j] = False
    d = nd.distance_transform_edt(g).astype(np.float32) * 2
    rg, out = np.random.default_rng(1812), []
    poids = np.where(foret[1::2, 1::2] > 70, 1.0, np.where(raide > 1.6, 0.98, 0.9)) * rg.uniform(0.86, 1.0, s.shape)      # un peu de hasard : jamais une grille
    poids = np.where(m, poids, 0).astype(np.float32)
    zz, xx = np.mgrid[0:2048, 0:2048]
    while True:
        q = np.minimum(d, 200) * poids
        i, j = np.unravel_index(int(q.argmax()), q.shape)
        if q[i, j] < ecart * 0.93:
            break
        out.append((i, j))
        c = np.s_[max(0, i - 110):i + 111, max(0, j - 110):j + 111]
        d[c] = np.minimum(d[c], np.hypot(zz[c] - i, xx[c] - j).astype(np.float32) * 2)
    L = []
    for i, j in out:
        a, c = i * 2 + 1, j * 2 + 1
        f = np.s_[max(0, a - 24):a + 25:3, max(0, c - 24):c + 25:3]
        k = int(np.bincount(bio[f].ravel()).argmax())
        de = {8: "désert", 9: "désert", 10: "neige", 11: "neige", 14: "zone morte"}.get(k) or ("montagne" if h[a, c] > 120 or raide[i, j] > 2.6 else "forêt" if foret[f].mean() > 60 else "plage" if h[a, c] < 65 and bio[a, c] == 2 else "campagne")
        L.append([int(c - O), int(a - O), int(rg.integers(4)), de])
    L.sort(key=lambda q: (q[1] // 256, q[0]))
    PLACES.write_text("[\n" + ",\n".join(json.dumps(q, ensure_ascii=False) for q in L) + "\n]\n", encoding="utf-8")
    from collections import Counter
    dire(len(L), "places", dict(Counter(q[3] for q in L)))
    return L


def combler_routes(plan, lieux, dire=print):
    """Endroits de route où aucune scène de bord de route (zx_bord_route.py) ne tient à plat : une petite scène à moi, au plus près de la chaussée."""
    from scipy import ndimage as nd
    b = np.load(Path(__file__).resolve().parent.parent / "terrain/terrain.npz")
    z = np.load(plan)
    s = z["h"].astype(np.float32) + z["n"] / 8.0
    occ = z["occupe"]
    import zy_replats as RP
    dur = ~np.isin(occ, (0, 3))
    for x, zz, r, _, _ in json.loads(RP.PLACES.read_text(encoding="utf-8")):
        w = r + 24
        dur[zz + O - w:zz + O + w + 1, x + O - w:x + O + w + 1] |= RP.forme(x, zz, r, 5, w) < 1
    L = json.loads(PLACES.read_text(encoding="utf-8"))
    n, loin = 0, []
    for q in lieux:
        x, zz = int(q["x"]), int(q["z"])
        w = 46
        c = np.s_[zz + O - w:zz + O + w + 1, x + O - w:x + O + w + 1]
        libre = ~nd.binary_dilation(dur[c] | (z["eau"][c] > z["h"][c]), np.ones((15, 15)))
        raide = nd.maximum_filter(s[c], 9) - nd.minimum_filter(s[c], 9)
        route = nd.distance_transform_edt(~np.isin(occ[c], (1, 2)))
        yy, xx = np.mgrid[-w:w + 1, -w:w + 1]
        ok = libre & (raide <= 5) & (np.hypot(yy, xx) <= 40)
        note = np.where(ok, route + raide * 2.5 + np.hypot(yy, xx) * .25, 1e9)
        i, j = np.unravel_index(int(note.argmin()), note.shape)
        if note[i, j] > 60:
            loin.append(q["rang"])
            continue
        a, e = zz - w + i, x - w + j
        f = np.s_[a + O - 24:a + O + 25:3, e + O - 24:e + O + 25:3]
        k = int(np.bincount(b["bio"][f].ravel()).argmax())
        de = {8: "désert", 9: "désert", 10: "neige", 11: "neige", 14: "zone morte"}.get(k) or ("montagne" if z["h"][a + O, e + O] > 120 else "forêt" if b["foret"][f].mean() > 60 else "campagne")
        L = [p for p in L if (p[0] - e) ** 2 + (p[1] - a) ** 2 > 26 ** 2]                          # une des miennes tout à côté : celle-ci la remplace
        L.append([int(e), int(a), int((e * 7 + a) % 4), de])
        n += 1
    L.sort(key=lambda q: (q[1] // 256, q[0]))
    PLACES.write_text("[\n" + ",\n".join(json.dumps(q, ensure_ascii=False) for q in L) + "\n]\n", encoding="utf-8")
    dire(n, "places de route comblées", "impossibles :", loin, "total", len(L))


if __name__ == "__main__" and sys.argv[1:2] == ["placer"]:
    r = [(q["x"], q["z"]) for q in json.load(open(sys.argv[4]))] if len(sys.argv) > 4 else ()
    placer(sys.argv[2], sys.argv[3], float(sys.argv[5]) if len(sys.argv) > 5 else 62.0, r)
