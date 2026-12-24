"""Avions posés : transport à quatre hélices (soute ouverte, à fouiller), chasseur abîmé sur le ventre au bout de sa glissade."""
import math

from _militaire import *  # noqa: F401,F403
from _militaire import batiment, coin, alea_choix
from _grands import poser_grand
import _militaire_avions as AV

VUES = {"avion_chasse_abime": [("De trois quarts avant", 3.0, 2.62, 23.5, 215, 10), ("La dérive", 13.5, 2.62, 5.0, 30, 6)]}


@batiment("avion_transport", "militaire", (43, 16, 37), niveau=4, zones=("aerodrome",), cave=0, unique=True, note="avion de transport à quatre hélices, rampe arrière baissée, soute à fouiller")
def avion_transport(v, alea, o):
    w = AV.transport()
    v.coller(w, 0, 0, 0)
    v.avis += w.avis
    v.notes.update(w.notes)
    for x, z, n, f in ((20, 3, "t1_loot_civil_20", "north"), (24, 6, "t4_caisse_conserves", "west"), (17, 8, "t5_groupe_electrogene", "west")):
        coin(v, x, 1, z, n, f)


@batiment("avion_chasse_abime", "militaire", (17, 9, 25), niveau=4, zones=("aerodrome", "base_sentinelle"), cave=0, unique=True, note="avion de chasse abîmé : couché sur le ventre au bout de sa glissade, verrière ouverte, caisses de l'équipe au sol")
def avion_chasse_abime(v, alea, o):
    poser_grand(v, 4, 1, 9, "avion_chasse_abime", "south")
    # glissade : revêtement arraché derrière la dérive, traces des roues avant qu'elles ne cassent, suie sous le nez
    a = v.alea
    for z in range(0, 24):
        for x in range(1, 16):
            c = 8 + 1.6 * math.sin(z * 0.19)
            d = abs(x - c)
            if z < 12 and d < 1.3 + 0.10 * z + a.normal() * 0.25:
                v.pose(x, 0, z, "gravel" if d < 0.9 and z > 4 else "d:bitume_fissure")
            elif math.hypot(x - 8, (z - 17) * 0.7) < 4.4 + a.normal() * 0.35:
                v.pose(x, 0, z, "d:bitume_fissure")
    for x, z, e in ((3, 5, "d:gravats[taille=petit]"), (12, 7, "d:gravats[taille=petit]"), (13, 12, "d:carlingue_grise_dalle[type=bottom]"), (14, 12, "d:carlingue_grise_dalle[type=bottom]"), (2, 11, "d:carlingue_grise_dalle[type=bottom]"), (6, 4, "d:gravats[taille=moyen]")):
        if v.libre(x, 1, z):
            v.pose(x, 1, z, e)
    coin(v, 2, 1, 18, "t6_boite_noire", "east")
    coin(v, 14, 1, 19, "t4_caisse_munitions_bois", "west")
    coin(v, 1, 1, 21, "t2_servante", "east")
    v.entree(5, 23, "south")
    v.entree(13, 5, "east", principale=False)
