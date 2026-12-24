"""Le grand platane tombé : arraché dans la cour, il a traversé un immeuble de part en part, franchit la rue au-dessus des voitures et s'est couché dans les étages de l'immeuble d'en face.
On marche sur le tronc : premier étage d'un côté, troisième étage de l'autre."""
import registre as R
from registre import batiment

RUE = 20                                                               # de façade à façade


@batiment("urbain_arbre_pont", "ruine", (24, 34, 74), niveau=2, zones=("tcherno", "clairval"), cave=5, variantes=2, unique=False,
          note="deux immeubles face à face reliés par un arbre géant tombé en travers de la rue (la rue passe au milieu, d'est en ouest, z 34 à 53) ; ne pas aplanir")
def arbre_pont(v, al, o):
    import _degats as D
    a, b = o.get("a", "ville_immeuble_epicerie"), o.get("b", "ville_immeuble_coiffeur")
    if a not in R.TOUS or b not in R.TOUS:                             # aperçu d'un seul fichier : on charge les immeubles
        R.charger([str(R.ICI / "batiments/ville_immeubles.py")])
    A, Q = R.construire(a, 3), R.construire(b, 4)
    za, zb = 14, 14 + 20 + RUE
    v.coller(A, 1, 0, za, 0)
    v.coller(Q, 1, 0, zb, 2)
    v.notes["sol"] = "pilotis"
    # fondations jusqu'au terrain
    for z0 in (za, zb):
        v.boite(1, -5, z0 + 1, 22, -4, z0 + 18, "stone_bricks")
    # l'immeuble traversé : toit crevé, murs ouverts des deux côtés de la rue (avant l'arbre : il dégage lui-même son passage dans les gravats)
    try:
        D.trou_toit(v, 15, za + 9, rayon=4)
        D.mur_ouvert(v, 12, 4, za + 19, "south", largeur=7, hauteur=6)
        D.mur_ouvert(v, 12, 13, zb, "north", largeur=7, hauteur=5)
    except Exception as e:  # noqa: BLE001
        v.avis.append("dégâts : %s" % e)
    # l'arbre : souche dans la cour au nord, tronc qui monte vers le sud
    v.notes["passage"] = D.arbre_couche(v, (12, 1, 6), (12, 17, 62), diametre=4, essence="chene", cime=.66, racines=True, feuillage=.9, percer=True, mousse=.35, degager=3, lianes=.05)
    try:
        D.lierre(v, ["south", "north"], densite=.3)
        D.verdure(v, 2, 1, za + 1, 21, 20, za + 18, densite=.25)
    except Exception as e:  # noqa: BLE001
        v.avis.append("dégâts : %s" % e)
    v.vide(18, 6, 24, 19, 7, 24)                                       # cloison crevée : la chambre du fond, coupée de sa porte par le tronc, reste accessible
    v.pose(18, 6, 24, "d:gravats[taille=petit]")
    for x, z, f in ((4, 10, "north"), (19, 11, "north")):
        if v.libre(x, 1, z):
            v.conteneur(x, 1, z, ["t1_sacs_poubelle", "t2_caisse_outils"][x > 9], f)
    v.notes["entrees"] = [{"p": [8, 1, za + 20], "face": "south", "principale": True}, {"p": [15, 1, zb - 1], "face": "north", "principale": True}]
