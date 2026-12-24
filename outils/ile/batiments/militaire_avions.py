"""Avions posés : transport à quatre hélices (soute ouverte, à fouiller), chasseur abîmé, chasseur entier."""
from _militaire import *  # noqa: F401,F403
from _militaire import batiment, coin
import _militaire_avions as AV


@batiment("avion_transport", "militaire", (43, 16, 37), niveau=4, zones=("aerodrome",), cave=0, unique=True, note="avion de transport à quatre hélices, rampe arrière baissée, soute à fouiller")
def avion_transport(v, alea, o):
    w = AV.transport()
    v.coller(w, 0, 0, 0)
    v.avis += w.avis
    v.notes.update(w.notes)
    for x, z, n, f in ((20, 3, "t1_loot_civil_20", "north"), (24, 6, "t4_caisse_conserves", "west"), (17, 8, "t5_groupe_electrogene", "west")):
        coin(v, x, 1, z, n, f)


@batiment("avion_chasse_abime", "militaire", (17, 9, 25), niveau=4, zones=("aerodrome", "base_sentinelle"), cave=0, unique=True, note="avion de chasse abîmé : aile arrachée, train plié, traces de feu")
def avion_chasse_abime(v, alea, o):
    w = AV.chasseur("abime")
    v.coller(w, 1, 0, 1)
    v.avis += w.avis
    coin(v, 4, 1, 17, "t6_boite_noire", "south")
    coin(v, 11, 1, 18, "t4_caisse_munitions_bois", "west")
    coin(v, 3, 1, 15, "t2_servante", "west")
    v.entree(5, 19, "south")
    v.entree(12, 20, "south", principale=False)
