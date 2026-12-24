"""Ouvrages isolés le long des routes : usine de conserves près de Valmont, silo de la coopérative sur la D11, relais radio au-dessus du chemin C1, quatre châteaux d'eau."""
import sys
from pathlib import Path

ILE = Path(__file__).resolve().parent.parent
for _p in (str(ILE), str(ILE / "batiments"), str(ILE / "routes"), str(ILE / "terrain")):
    if _p not in sys.path:
        sys.path.insert(0, _p)

VOIES = [{"classe": "chemin", "points": [[460, 760], [456, 754], [453, 750]]},                                       # silo -> D11
         {"classe": "chemin", "points": [[-203, 251], [-206, 254], [-208, 260]]},                                    # relais -> C1
         {"classe": "sentier", "points": [[332.8, 13.3], [328, 12.6], [324, 11.5]]}]
POSES = [["conserverie", 0, -472, 830, 2, {"degats": 2, "route": 1}], ["silo_cooperative", 0, 440, 720, 0, {"route": 1}], ["relais_radio", 0, -222, 262, 2, {"route": 1}],
         ["chateau_eau_beton", 0, 300, 0, 3, {"route": 1}], ["chateau_eau_beton", 1, -528, 340, 1, {"degats": 1, "route": 1}], ["chateau_eau_acier", 0, -448, 724, 2, {"route": 1}], ["chateau_eau_acier", 1, 888, 633, 2, {"route": 1}]]
VUES = [["conserverie", -470, "+3", 812, 330, -4], ["conserverie_halle", -427.5, 83.6, 861.5, 132, 4], ["conserverie_magasin", -454, 82.6, 853, 20, 6], ["silo", 478, "+1.7", 766, 140, -14], ["silo_haut", 457.5, 97.6, 732.5, 288, 12], ["relais", -196, "+1.7", 246, 40, -22], ["relais_serveurs", -200.5, 102.6, 273.5, 20, 4],
        ["chateau_eau", 336, "+1.7", 18, 110, -20], ["chateau_eau_galerie", 313, 129.7, 8, 230, 2], ["chateau_eau_perce", -552, "+1.7", 366, 240, -16], ["reservoir_valmont", -436, "+1.7", 708, 20, -16], ["reservoir_desert", 902, "+1.7", 618, 30, -14]]


def amenager(T, poses):
    from _industrie import Dehors
    d = Dehors(T, 55)
    d.socles([p for p in poses if p["nom"] in ("conserverie", "silo_cooperative")], herbe=0, loin=3, nus=())
    # cour de la conserverie : palettes, camion, clôture percée ; silo : remorques et ballots ; bivouac au pied du château d'eau percé
    d.cloture([(-484, 822), (-484, 850), (-483, 876), (-450, 877), (-414, 876), (-413, 850), (-413, 824)], trous=[(-484, 850, 3), (-450, 877, 2.5)], casse=.08)
    for x, z, t, f in ((-452, 820, "l:vehicules_camion_citerne_violet", "e"), (-436, 820, "l:t1_palette_cartons", "n"), (-433, 820, "l:t1_palette_cartons", "n"), (-470, 819, "=u:epave_rouge", "n"), (-480, 860, "l:t4_sac_a_dos", "o"), (-478, 840, "=d:tas_fer[taille=moyen]", "s"), (-424, 819, "=d:barrage_routier", "n"),
                       (478, 752, "l:vehicules_tracteur_2_rouge", "s"), (448, 754, "=u:epave_retournee", "s"), (486, 742, "hay_block" and "l:t2_brouette", "s"), (-214, 256, "l:vehicules_camionnette_jaune", "e"), (-230, 284, "l:t4_sac_a_dos", "s"), (-228, 258, "l:t3_sac_carabine", "o"),
                       (326, 24, "=d:banc_parc_casse", "e"), (294, 14, "l:t3_malle_pompier", "o"), (-532, 366, "tente_igloo", "s"), (-536, 362, "l:t4_rations", "o"), (-534, 358, "l:t2_materiel_camping", "o"), (-428, 744, "l:t2_caisse_peche", "s"), (-452, 720, "=u:epave_bleue", "n"),
                       (884, 628, "l:t4_jerricans", "n"), (908, 640, "l:t2_malle", "e")):
        d.pres(x, z, t, f, 4, pente=1)
    return d.rendre()
