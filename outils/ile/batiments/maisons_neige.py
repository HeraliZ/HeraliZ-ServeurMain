"""Bâtiments des autres équipes, tels quels, sous la neige : « neige_<nom> » (options neige : 1 à 3, 2 par défaut ; facade : bloc qui remplace le mur dominant). Pour Belcourt, station de montagne sous la neige."""
import sys

sys.path.insert(0, __file__.rsplit("/", 1)[0])
import registre  # noqa: E402
from _maisons import enneiger, repeindre  # noqa: E402

FICHIERS = ("ville_hotel", "ville_pompiers", "ville_commissariat", "ville_loisirs", "ville_immeubles", "ville_culture", "ville_eglise", "petits_campagne", "petits_foret", "petits_route", "gares_petites", "urbain_annexes",
            "maisons_jardin")
NOMS_ = ("ville_hotel", "ville_pompiers", "ville_commissariat", "ville_cinema", "petit_chapelle", "petit_refuge", "petit_cabane_chevron", "petit_cabane_rondins", "petit_belvedere", "petit_station_service", "petit_bergerie",
         "petit_ruine_ferme", "gare_montagne", "urbain_garage", "urbain_abri", "urbain_bucher", "urbain_serre", "jardin_cabanon", "jardin_garage", "jardin_bois", "jardin_potager", "jardin_barbecue", "jardin_tonnelle", "jardin_jeux", "jardin_niche", "jardin_serre", "ville_immeuble_boulangerie", "ville_immeuble_pharmacie",
         "ville_immeuble_cafe", "ville_immeuble_epicerie", "ville_immeuble_coiffeur", "ville_immeuble_librairie", "ville_immeuble_vetements", "ville_immeuble_armurerie", "petit_tour_guet", "petit_lavoir", "petit_source")
_D = __file__.rsplit("/", 1)[0]
registre.charger(["%s/%s.py" % (_D, f) for f in FICHIERS])


def _sous_la_neige(nom):
    b = registre.TOUS[nom]

    def f(v, alea, o):
        b["f"](v, alea, {k: q for k, q in o.items() if k not in ("neige", "facade")})
        if o.get("facade"):
            repeindre(v, o["facade"])
        enneiger(v, alea, o.get("neige", 2))
    f.__module__ = __name__
    return dict(b, f=f, nom="neige_" + nom, zones=("belcourt",), fichier=__name__, note="sous la neige : " + b["note"])


for _n in NOMS_:
    if _n in registre.TOUS:
        registre.TOUS["neige_" + _n] = _sous_la_neige(_n)
