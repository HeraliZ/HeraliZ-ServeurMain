"""Souk couvert de Mirage : modules de 19 de large qui s'assemblent bout à bout (allée voûtée de 5 au milieu, x 7 à 11), échoppes toutes différentes.

  desert_souk_allee    19 x 14   quatre échoppes ; se répète tous les 14 blocs (nord-sud) ; tournée d'un quart, elle va d'ouest en est
  desert_souk_croisee  19 x 19   croisement sous coupole, quatre échoppes d'angle
  desert_souk_porte    19 x 7    pavillon d'entrée (façade au sud), escalier du toit, loge du gardien
Option « echoppes » : liste des noms à poser (clés de ECHOPPES), sinon tirage sans doublon d'après la graine."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import _desert as D  # noqa: E402
from _desert import BRIQUE  # noqa: E402
from _degats import mur_ouvert, tas, trou_toit  # noqa: E402
from registre import batiment  # noqa: E402
from volume import Volume  # noqa: E402

Z = ("mirage",)
COUL = ("rouge", "bleue", "safran")
M = BRIQUE


# ------------------------------------------------------------------------------------------------ une échoppe : 6 de large, 5 de fond, façade au sud (z = 5), débord dans l'allée (z = 6)
class Echoppe:
    def __init__(self, alea, sol="d:carreaux_terre_cuite"):
        self.v = Volume(6, 6, 7, nom="echoppe")
        self.v.alea = alea
        self.alea = alea
        self.v.boite(0, 0, 0, 5, 0, 5, sol)
        self.v.vide(0, 1, 0, 5, 4, 5)

    def m(self, x, z, nom, face="south", y=1, **p):
        return self.v.meuble(x, y, z, nom, face, **p)

    def c(self, x, z, nom, face="south", y=1):
        return self.v.conteneur(x, y, z, nom, face)

    def b(self, x, z, bloc, y=1):
        self.v.pose(x, y, z, bloc)

    def ligne(self, x0, x1, z, nom, face="south", y=1):
        for x in range(x0, x1 + 1):
            if self.v.libre(x, y, z):
                self.v.meuble(x, y, z, nom, face)

    # ---- devantures
    def arcs(self, teinte="sable", frise="d:pierre_sable_frise"):
        v = self.v
        for x in (0, 5):
            v.boite(x, 1, 5, x, 4, 5, "d:pierre_sable")
        D.arcade(v, 1, 1, 5, "x", teinte, 2)
        D.arcade(v, 3, 1, 5, "x", teinte, 2)
        v.boite(1, 4, 5, 4, 4, 5, frise)

    def linteau(self, bloc="stripped_dark_oak_log[axis=x]"):
        self.v.boite(0, 4, 5, 5, 4, 5, bloc)

    def comptoir(self, x0, x1, bloc="d:bois_palmier", dessus="d:bois_cedre_dalle[type=bottom]"):
        for x in range(x0, x1 + 1):
            self.b(x, 5, bloc)

    def auvent(self, coul=None, x0=0, x1=5):
        c = coul or COUL[int(self.alea.integers(3))]
        for x in range(x0, x1 + 1):
            self.v.meuble(x, 4, 6, "auvent_toile_" + c, "south")

    def rideau(self, bas=3, x0=0, x1=5):
        self.v.boite(x0, bas, 5, x1, 4, 5, "d:tole_blanche")

    def lampe(self, x=2, z=2, bloc="d:lanterne_orientale[pose=plafond]"):
        self.v.pose(x, 4, z, bloc)


def epices(e):
    e.linteau(); e.auvent("safran")
    for x in range(0, 4):
        e.m(x, 5, "sacs_epices", "south")
    e.ligne(0, 5, 0, "etagere_poteries")
    e.m(0, 2, "sacs_epices", "east"); e.m(0, 3, "sacs_epices", "east")
    e.c(5, 2, "t2_sacs_grain", "west"); e.b(5, 3, "d:jarre[taille=grand]")
    e.c(2, 3, "nourriture2_loot_nourriture_4", "south"); e.lampe(3, 2)
    e.m(0, 6, "sacs_epices", "south"); e.b(1, 6, "d:jarre[taille=petit]")


def tapis(e):
    e.v.boite(0, 0, 0, 5, 0, 5, "d:bois_palmier")
    e.arcs(); e.lampe(2, 2)
    e.m(4, 0, "metier_a_tisser", "south")
    for x, z in ((0, 0), (1, 0), (0, 1)):
        e.m(x, z, "rouleaux_tapis", "south")
    D.tapis(e.v, 1, 2, 3, 3, 1, "berbere"); D.tapis(e.v, 4, 2, 4, 4, 1, "kilim")
    e.c(5, 3, "t2_malle", "west"); e.c(0, 4, "t2_valises_anciennes", "east")
    e.m(0, 6, "rouleaux_tapis", "south"); D.tapis(e.v, 5, 6, 5, 6, 1, "kilim")


def poterie(e):
    e.linteau(); e.auvent("rouge", 0, 5)
    e.ligne(0, 5, 0, "etagere_poteries")
    e.m(0, 3, "etagere_poteries", "east")
    for x, z, t in ((5, 5, "grand"), (5, 4, "moyen"), (5, 2, "grand"), (0, 6, "grand"), (1, 6, "moyen"), (0, 5, "moyen"), (5, 6, "petit")):
        e.b(x, z, "d:jarre[taille=%s]" % t)
    e.m(2, 3, "comptoir_accueil", "south"); e.m(3, 3, "comptoir_accueil", "south")
    e.c(2, 1, "t1_cartons_demenagement", "south"); e.lampe(4, 2)


def lanternes(e):
    e.v.boite(0, 0, 0, 5, 0, 5, "d:dallage_sable")
    e.linteau(); e.auvent("bleue")
    for x, z in ((0, 1), (2, 1), (4, 1), (1, 3), (3, 3), (5, 3)):
        e.v.pose(x, 4, z, "d:lanterne_orientale[pose=plafond]")
    e.b(0, 0, "d:lampe_orientale_sol"); e.b(5, 0, "d:lampe_orientale_sol"); e.b(5, 5, "d:lampe_orientale_sol")
    e.c(2, 0, "t2_etabli", "south"); e.b(1, 0, "anvil[facing=east]"); e.c(0, 3, "t2_caisse_outils", "east")
    e.m(2, 5, "comptoir_accueil", "south"); e.m(3, 5, "comptoir_accueil", "south"); e.b(5, 2, "d:chaise_paillee[facing=west]")


def fruits(e):
    e.v.boite(0, 0, 0, 5, 0, 5, "d:dallage_sable")
    e.linteau(); e.auvent("rouge")
    e.c(0, 5, "t1_etal_marche", "south"); e.m(2, 5, "etal_bois", "south")
    e.c(0, 6, "t1_cagettes_marche", "south"); e.c(0, 0, "t2_caisses_pommes", "south"); e.c(1, 0, "t2_caisse_ferme", "south")
    e.m(4, 0, "etal_bois", "south"); e.b(5, 3, "d:table_rustique[facing=west]"); e.c(5, 2, "nourriture3_loot_nourriture_1", "west"); e.lampe(2, 2)


def tissus(e):
    e.v.boite(0, 0, 0, 5, 0, 5, "d:bois_palmier")
    e.arcs()
    for i, b in enumerate(("d:toile_rayee_rouge", "d:toile_safran", "d:toile_rayee_bleue")):
        e.b(i, 0, b); e.b(i, 0, b if i % 2 else "d:toile_safran", 2)
    e.m(4, 0, "portant_vetements", "south"); e.m(5, 3, "mannequin", "west"); e.c(0, 2, "t2_machine_coudre", "east")
    e.c(0, 3, "t1_tas_vetements", "east"); e.m(2, 2, "table_cuisine", "south"); e.lampe(3, 3); e.m(5, 6, "mannequin", "south")


def cordonnier(e):
    e.linteau(); e.rideau(3); e.lampe(2, 1)
    e.c(0, 0, "t2_boites_chaussures", "south"); e.c(1, 0, "t1_range_chaussures", "south"); e.m(3, 0, "etagere_archives_vide", "south")
    e.m(4, 3, "bureau_metal", "west"); e.b(3, 2, "d:chaise_paillee[facing=east]"); e.b(0, 3, "d:coussin_rouge"); e.c(5, 0, "t2_caisse_outils", "south")


def apothicaire(e):
    e.v.boite(0, 0, 0, 5, 0, 5, "white_wool")
    e.arcs("blanc"); e.lampe(3, 3)
    e.ligne(0, 3, 0, "armoire_pharmacie"); e.c(5, 0, "t2_trousse_secours", "south"); e.m(4, 0, "etagere_poteries", "south")
    for x in (1, 2, 3):
        e.m(x, 3, "comptoir_accueil", "south")
    e.c(0, 2, "soins1_loot_medical_1", "east"); e.b(5, 4, "d:jarre[taille=petit]"); e.b(0, 4, "d:petite_jarre")


def bijoutier(e):
    e.v.boite(0, 0, 0, 5, 0, 5, "d:zellige_ocre")
    v = e.v
    v.boite(0, 1, 5, 5, 4, 5, "d:pierre_sable")
    v.boite(1, 2, 5, 3, 3, 5, "iron_bars")
    v.vide(4, 1, 5, 4, 2, 5)
    v.porte(4, 1, 5, "d:porte_grille", "south", ouverte=True)
    e.ligne(1, 3, 3, "comptoir_accueil"); e.c(0, 0, "t2_coffre_bois", "south"); e.c(2, 0, "t2_sacoche", "south"); e.m(4, 0, "classeur_ouvert", "south")
    e.m(3, 1, "chaise_bureau_renversee", "south"); e.lampe(2, 2); e.v.meuble(5, 3, 2, "horloge_murale", "west")


def boulanger(e):
    e.linteau(); e.auvent("safran", 0, 3)
    v = e.v
    v.boite(0, 1, 0, 3, 4, 1, "d:brique_crue")                                        # four à pain : voûte noircie, sole, braises
    v.vide(1, 2, 1, 2, 2, 1)
    v.pose(1, 2, 1, "campfire[lit=false]"); v.pose(2, 2, 1, "air")
    v.boite(1, 3, 1, 2, 3, 1, "d:brique_crue_escalier[facing=north,half=top]")
    e.c(5, 0, "t2_sacs_grain", "south"); e.c(5, 1, "t2_sacs_grain", "west"); e.m(1, 3, "table_cuisine", "south")
    e.m(0, 5, "etal_bois", "south"); e.c(3, 5, "nourriture3_loot_nourriture_2", "south"); e.lampe(4, 3); e.b(5, 4, "d:jarre[taille=moyen]")


def the(e):
    e.arcs(); e.lampe(2, 2, "d:lustre_oriental")
    e.m(0, 0, "banquette_orientale_angle", "south")
    e.ligne(1, 3, 0, "banquette_orientale"); e.m(0, 2, "banquette_orientale", "east", 1); e.m(0, 3, "banquette_orientale", "east", 1)
    e.m(2, 2, "table_plateau", "south"); e.m(4, 3, "table_plateau", "south"); e.b(4, 2, "d:coussin_bleu"); e.b(3, 3, "d:coussin_rouge")
    e.c(5, 0, "t1_frigo_boissons", "south"); e.c(5, 1, "nourriture1_loot_nourriture_10", "west"); e.b(2, 6, "d:coussin")


def quincaillier(e):
    e.v.boite(0, 0, 0, 5, 0, 5, "d:dallage_sable")
    e.linteau(); e.rideau(4)
    e.c(0, 0, "t1_etagere_garage", "south"); e.m(1, 0, "etagere_archives", "south"); e.c(3, 0, "t1_pots_peinture", "south"); e.c(5, 0, "t2_servante", "south")
    e.m(5, 3, "etagere_archives_vide", "west"); e.c(0, 3, "t1_jerricans", "east"); e.m(1, 5, "comptoir_accueil", "south"); e.m(2, 5, "comptoir_accueil", "south"); e.lampe(3, 2, "c:ampoule_fil[lit=true]")
    e.m(5, 6, "touret_cable", "south")


def armurier(e):
    """Celui qu'on ne montre pas : rideau baissé, une planche arrachée."""
    e.v.boite(0, 0, 0, 5, 0, 5, "d:dallage_sable")
    v = e.v
    e.linteau(); v.boite(0, 1, 5, 5, 3, 5, "d:tole_blanche"); v.vide(4, 1, 5, 4, 2, 5); v.pose(4, 3, 5, "d:tole_blanche")
    v.pose(4, 1, 6, "d:gravats[taille=petit]")
    e.c(0, 0, "t3_armoire_fusils", "south"); e.c(1, 0, "t3_caisse_cartouches", "south"); e.m(2, 0, "ratelier_vide", "south"); e.c(4, 0, "munitions2_loot_munitions_3", "south")
    e.m(1, 3, "table_renversee", "south"); e.c(5, 2, "t3_housse_fusil", "west"); e.lampe(2, 2, "c:ampoule_fil[lit=true]"); e.m(0, 3, "caisse_douane", "east") if D.connu("caisse_douane") else None


def barbier(e):
    e.v.boite(0, 0, 0, 5, 0, 5, "white_wool")
    e.arcs(); e.lampe(3, 2)
    for z in (1, 3):
        e.m(0, z, "lavabo_colonne", "east"); e.v.meuble(0, 2, z, "miroir_mural", "east"); e.m(2, z, "fauteuil_use", "west")
    e.c(5, 0, "t1_meuble_vasque", "south"); e.m(3, 0, "banc_eglise", "south"); e.m(5, 3, "porte_serviettes", "west"); e.c(4, 4, "t1_sac_a_main", "south")


def radios(e):
    e.v.boite(0, 0, 0, 5, 0, 5, "d:bois_palmier")
    e.linteau(); e.auvent("bleue", 0, 5)
    e.c(0, 0, "t1_meuble_tv", "south"); e.b(2, 0, "c:tele_crt[facing=south,lit=false]"); e.b(3, 0, "d:radio_militaire[facing=south]")
    e.m(5, 1, "etagere_archives", "west"); e.m(0, 5, "comptoir_accueil", "south"); e.m(1, 5, "comptoir_accueil", "south"); e.c(0, 3, "t1_cartons_ecrases", "east"); e.lampe(3, 2, "c:ampoule_fil[lit=true]")
    e.m(5, 6, "parabole_sol", "south") if False else e.b(5, 6, "d:antenne_parabolique[facing=south]")


def ferme(e):
    """Échoppe vidée : volets arrachés, plafond qui a lâché."""
    v = e.v
    e.linteau()
    v.boite(0, 1, 5, 5, 1, 5, "d:brique_crue"); v.vide(3, 1, 5, 4, 1, 5)
    v.pose(0, 2, 5, "d:barricade[facing=south]"); v.pose(1, 2, 5, "d:barricade[facing=south]")
    v.pose(1, 1, 1, "d:gravats[taille=grand]"); v.pose(2, 1, 2, "d:gravats[taille=moyen]"); v.pose(1, 1, 3, "d:gravats[taille=petit]")
    e.m(4, 1, "etagere_archives_tombee", "south"); e.c(5, 3, "t1_cartons_ecrases", "west"); e.c(0, 0, "t1_sacs_poubelle", "south")


ECHOPPES = {f.__name__: f for f in (epices, tapis, poterie, lanternes, fruits, tissus, cordonnier, apothicaire, bijoutier, boulanger, the, quincaillier, armurier, barbier, radios, ferme)}


def poser_echoppe(v, genre, alea, x, z, cote):
    """cote : « ouest » (échoppe à l'ouest de l'allée, façade à l'est), « est », « sud » (façade au sud) ; (x, z) : coin nord-ouest de l'intérieur."""
    e = Echoppe(alea)
    ECHOPPES[genre](e)
    q = {"ouest": 3, "est": 1, "sud": 0, "nord": 2}[cote]
    dx, dz = {"ouest": (0, 0), "est": (-2, 0), "sud": (0, 0), "nord": (0, -2)}[cote]
    v.coller(e.v, x + dx, 0, z + dz, q)
    v.avis += ["échoppe %s : %s" % (genre, a) for a in e.v.avis]


def _tirage(alea, n, o, defaut=None):
    l = o.get("echoppes")
    if l:
        return list(l)
    k = list(ECHOPPES)
    alea.shuffle(k)
    k = [g for g in k if g not in ("armurier", "ferme")] + ["ferme"]
    return k[:n]


# ------------------------------------------------------------------------------------------------ l'allée
def _travee(v, z0, z1, dates=True):
    """Nef de l'allée entre z0 et z1 : murs hauts percés de claustras, voûte de brique, oculus."""
    br = M.mur
    for x in (6, 12):
        v.boite(x, 5, z0, x, 10, z1, br)
    v.vide(7, 1, z0, 11, 10, z1)
    v.boite(7, 10, z0, 7, 10, z1, "d:brique_crue_escalier[facing=west,half=top]")
    v.boite(11, 10, z0, 11, 10, z1, "d:brique_crue_escalier[facing=east,half=top]")
    v.boite(7, 11, z0, 11, 11, z1, br)
    v.boite(8, 12, z0, 10, 12, z1, "d:pierre_sable_dalle[type=bottom]")
    v.boite(6, 11, z0, 6, 11, z1, "d:pierre_sable_dalle[type=bottom]")
    v.boite(12, 11, z0, 12, 11, z1, "d:pierre_sable_dalle[type=bottom]")


def _doubleau(v, z):
    """Arc de brique en travers de l'allée, piliers de pierre contre les murs."""
    p = "d:pierre_sable"
    for x in (6, 12):
        v.boite(x, 0, z, x, 9, z, p)
    for x, f in ((7, "west"), (11, "east")):
        v.pose(x, 8, z, "d:pierre_sable_escalier[facing=%s,half=top]" % f)
        v.pose(x, 9, z, p)
    for x, f in ((8, "west"), (10, "east")):
        v.pose(x, 9, z, "d:pierre_sable_escalier[facing=%s,half=top]" % f)
        v.pose(x, 10, z, p)
    v.pose(9, 10, z, p)
    v.pose(7, 10, z, p)
    v.pose(11, 10, z, p)


def _coque(v, z0, z1, ouest=True, est=True):
    """Sol, murs et toits des échoppes de part et d'autre de l'allée."""
    v.boite(0, -3, z0, 18, -1, z1, M.bas)
    v.boite(0, 0, z0, 18, 0, z1, "d:paves_medina")
    for on, a, b, mur in ((ouest, 1, 5, 0), (est, 13, 17, 18)):
        if not on:
            continue
        v.boite(a, 1, z0, b, 4, z1, "air")
        v.boite(a, 5, z0, b, 5, z1, "d:bois_palmier")
        v.boite(a, 6, z0, b, 6, z1, "d:enduit_sable")
        v.boite(mur, 0, z0, mur, 7, z1, M.mur)
        v.boite(mur, 8, z0, mur, 8, z1, M.dalle + "[type=bottom]")
    v.boite(7, 0, z0, 11, 0, z1, "d:paves_medina")
    v.boite(9, 0, z0, 9, 0, z1, "d:dallage_sable")


@batiment("desert_souk_allee", "desert", (19, 14, 14), niveau=2, zones=Z, cave=3, variantes=8, note="module de souk couvert : allée voûtée nord-sud, 4 échoppes ; se répète tous les 14 blocs")
def desert_souk_allee(v, alea, o):
    _coque(v, 0, 13)
    _travee(v, 0, 13)
    g = _tirage(alea, 4, o)
    for z in (0, 7):
        for a, b in ((1, 5), (13, 17)):
            v.boite(a, 1, z, b, 5, z, M.mur)
    k = 0
    for z in (1, 8):
        for cote, x in (("ouest", 1), ("est", 13)):
            v.boite(6 if cote == "ouest" else 12, 1, z, 6 if cote == "ouest" else 12, 4, z + 5, "air")
            poser_echoppe(v, g[k % len(g)], alea, x, z, cote)
            k += 1
        for x in (6, 12):                                                             # jours hauts de la nef, au-dessus des toits
            for d in (1, 2, 4, 5):
                D.fenetre(v, x, 8, z + (d if d < 3 else d - 0) - (0 if d < 3 else 0), "west" if x == 6 else "east", "claustra", 1)
    for z in (0, 7):
        _doubleau(v, z)
    for z in (3, 10):                                                                 # oculus au sommet de la voûte, lanternes
        v.boite(9, 11, z, 9, 11, z + 1, "d:claustra")
        v.boite(9, 12, z, 9, 12, z + 1, "air")
    v.pose(9, 9, 0, "chain")
    v.pose(9, 8, 0, "d:lanterne_orientale[pose=plafond]")
    # portes de service : une échoppe sur deux ouvre aussi sur l'arrière
    for x, z, f in ((0, 3, "west"), (18, 11, "east")):
        if v.libre(x + (1 if x == 0 else -1), 1, z):
            v.vide(x, 1, z, x, 2, z)
            v.porte(x, 1, z, "d:porte_cloutee_sombre", f)
            v.entree(x, z, f, principale=False)
    for z in (4, 11):                                                                 # murs extérieurs : petites fenêtres hautes, contreforts
        for x, f in ((0, "west"), (18, "east")):
            if v.lire(x, 3, z) > 1:
                D.fenetre(v, x, 3, z, f, "claustra", 1)
    # toits : jarres, linge, climatiseur
    v.pose(2, 7, 4, "d:jarre[taille=grand]")
    v.meuble(15, 7, 10, "corde_linge", "south")
    v.pose(3, 7, 11, "d:antenne_parabolique[facing=south]") if alea.random() < 0.5 else v.conteneur(3, 7, 11, "t2_tonneau", "south")
    D.user(v, 0, 1, 0, 18, 12, 13, M, 0.08)
    v.entree(9, 13, "south")
    v.entree(9, 0, "north")
    D.abimer(v, o.get("degats"), lambda: trou_toit(v, 9, 6, 2.6, dessus=13), lambda: trou_toit(v, 3, 10, 2.4), lambda: mur_ouvert(v, 18, 1, 4, "east", 3, 3))


# ------------------------------------------------------------------------------------------------ échoppes d'angle : intérieur 5 x 5, ouvertes au sud (z = 5) et à l'est (x = 5)
class Angle(Echoppe):
    def __init__(self, alea, sol="d:carreaux_terre_cuite"):
        self.v = Volume(7, 6, 7, nom="angle")
        self.v.alea = alea
        self.alea = alea
        self.v.boite(0, 0, 0, 5, 0, 5, sol)
        self.v.vide(0, 1, 0, 5, 4, 5)
        self.v.boite(0, 4, 5, 5, 4, 5, "stripped_dark_oak_log[axis=x]")
        self.v.boite(5, 4, 0, 5, 4, 5, "stripped_dark_oak_log[axis=z]")
        self.v.boite(5, 1, 5, 5, 4, 5, "d:pierre_sable")


def angle_the(e):
    e.v.boite(0, 0, 0, 5, 0, 5, "d:zellige_bleu")
    e.m(0, 0, "banquette_orientale_angle", "south"); e.ligne(1, 3, 0, "banquette_orientale")
    for z in (1, 2, 3):
        e.m(0, z, "banquette_orientale", "east")
    e.m(2, 2, "table_plateau", "south"); D.tapis(e.v, 1, 1, 3, 3, 1, "berbere"); e.lampe(2, 2, "d:lustre_oriental")
    e.c(5, 0, "t1_frigo_boissons", "west"); e.m(3, 4, "tabouret_bar", "south"); e.m(5, 3, "comptoir_accueil", "east"); e.c(5, 2, "nourriture1_loot_nourriture_10", "east")


def angle_epices(e):
    for x in (0, 1, 2, 3):
        e.m(x, 5, "sacs_epices", "south")
    for z in (1, 2, 3):
        e.m(5, z, "sacs_epices", "east")
    e.ligne(0, 3, 0, "etagere_poteries"); e.c(0, 2, "t2_sacs_grain", "east"); e.b(0, 3, "d:jarre[taille=grand]"); e.lampe(2, 2); e.b(2, 2, "d:table_rustique[facing=south]")
    e.auvent("safran", 0, 4)


def angle_fruits(e):
    e.v.boite(0, 0, 0, 5, 0, 5, "d:dallage_sable")
    e.c(0, 5, "t1_etal_marche", "south"); e.m(2, 5, "etal_bois", "south"); e.m(5, 3, "etal_bois", "east"); e.c(5, 1, "t1_cagettes_marche", "east")
    e.c(0, 0, "t2_congelateur_coffre", "south"); e.c(3, 0, "t2_caisses_pommes", "south"); e.lampe(2, 2, "c:ampoule_fil[lit=true]"); e.auvent("rouge", 0, 4)


def angle_changeur(e):
    v = e.v
    e.v.boite(0, 0, 0, 5, 0, 5, "white_wool")
    v.boite(0, 1, 5, 4, 1, 5, "d:pierre_sable"); v.boite(0, 2, 5, 4, 3, 5, "iron_bars")
    v.boite(5, 1, 0, 5, 1, 2, "d:pierre_sable"); v.boite(5, 2, 0, 5, 3, 2, "iron_bars")
    v.boite(5, 1, 4, 5, 3, 4, "d:pierre_sable"); v.boite(5, 3, 3, 5, 3, 3, "d:pierre_sable"); v.porte(5, 1, 3, "d:porte_grille", "east", ouverte=True)
    e.m(1, 3, "bureau_metal", "south"); e.m(1, 2, "chaise_bureau", "south"); e.c(0, 0, "t1_classeur_metal", "south"); e.c(3, 0, "t2_sacoche", "south"); e.m(1, 0, "classeur_ouvert", "south"); e.lampe(3, 3)


ANGLES = (angle_the, angle_epices, angle_fruits, angle_changeur)


@batiment("desert_souk_croisee", "desert", (19, 20, 19), niveau=2, zones=Z, cave=3, variantes=2, note="croisement du souk sous une grande coupole, quatre échoppes d'angle")
def desert_souk_croisee(v, alea, o):
    v.boite(0, -3, 0, 18, -1, 18, M.bas)
    v.boite(0, 0, 0, 18, 0, 18, "d:paves_medina")
    v.vide(1, 1, 1, 17, 4, 17)
    # toits des quatre échoppes
    for x0, x1 in ((0, 6), (12, 18)):
        for z0, z1 in ((0, 6), (12, 18)):
            v.boite(x0, 1, z0, x1, 4, z1, M.mur)
            v.boite(x0, 5, z0, x1, 5, z1, "d:bois_palmier")
            v.boite(x0, 6, z0, x1, 6, z1, "d:enduit_sable")
            v.murs(x0, 5, z0, x1, 6, z1, M.mur)
    for z in (0, 18):
        v.boite(0, 7, z, 5, 7, z, "air")
    for x in (0, 18):
        for z0, z1 in ((0, 6), (12, 18)):
            v.boite(x, 7, z0, x, 7, z1, M.mur)
            v.boite(x, 8, z0, x, 8, z1, M.dalle + "[type=bottom]")
    # les deux nefs
    for q in (0, 1):
        w = Volume(19, 20, 19, cave=0)
        for a, b in ((0, 5), (13, 18)):
            _travee(w, a, b)
            for z in (a + 2, a + 3):
                for x in (6, 12):
                    D.fenetre(w, x, 8, z, "west" if x == 6 else "east", "claustra", 1)
            w.boite(9, 11, a + 2, 9, 11, a + 3, "d:claustra")
            w.boite(9, 12, a + 2, 9, 12, a + 3, "air")
        _doubleau(w, 0)
        _doubleau(w, 18)
        w.a[:5, :, 6][w.a[:5, :, 6] == 0] = 0
        v.coller(w, 0, 0, 0, q)
    # carré central : piliers, arcs, tambour ajouré, coupole
    v.vide(7, 1, 7, 11, 16, 11)
    for x in (6, 12):
        for z in (6, 12):
            v.boite(x, 0, z, x, 13, z, "d:pierre_sable")
    for q in (0, 1):
        w = Volume(19, 20, 19, cave=0)
        _doubleau(w, 6)
        _doubleau(w, 12)
        for z in (6, 12):
            w.vide(7, 1, z, 11, 7, z)
        v.coller(w, 0, 0, 0, q)
    v.murs(6, 11, 6, 12, 13, 12, M.mur)
    for x in (6, 12):
        for z in (6, 12):
            v.boite(x, 11, z, x, 13, z, "d:pierre_sable")
    for d in (8, 10):
        for a, f in ((6, "north"), (12, "south")):
            D.fenetre(v, d, 12, a, f, "claustra", 2)
        for a, f in ((6, "west"), (12, "east")):
            D.fenetre(v, a, 12, d, f, "claustra", 2)
    v.murs(5, 14, 5, 13, 14, 13, "air")
    v.murs(6, 14, 6, 12, 14, 12, M.dalle + "[type=bottom]")
    D.coupole(v, 9, 9, 14, 3.4, "d:enduit_blanc", h=4, fleche="d:pierre_sable_mur")
    v.pose(9, 17, 9, "d:enduit_blanc")
    v.boite(9, 13, 9, 9, 16, 9, "chain")
    v.pose(9, 12, 9, "d:lustre_oriental")
    # sol : étoile de zellige
    v.boite(7, 0, 7, 11, 0, 11, "d:dallage_sable")
    for dx, dz in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1)):
        v.pose(9 + dx, 0, 9 + dz, "d:zellige_bleu")
    # échoppes d'angle
    l = list(ANGLES)
    alea.shuffle(l)
    for f, (x, z), q in zip(l, ((1, 1), (11, 1), (11, 11), (1, 11)), (0, 1, 2, 3)):
        e = Angle(alea)
        f(e)
        v.coller(e.v, x, 0, z, q)
        v.avis += ["%s : %s" % (f.__name__, a) for a in e.v.avis]
    v.pose(3, 7, 3, "d:jarre[taille=grand]")
    v.meuble(14, 7, 15, "corde_linge", "south")
    v.pose(15, 7, 3, "d:antenne_parabolique[facing=south]")
    D.user(v, 0, 1, 0, 18, 13, 18, M, 0.07)
    v.entree(9, 18, "south"); v.entree(9, 0, "north"); v.entree(0, 9, "west"); v.entree(18, 9, "east")
    D.abimer(v, o.get("degats"), lambda: trou_toit(v, 15, 9, 2.6, dessus=13), lambda: trou_toit(v, 3, 15, 2.4))


@batiment("desert_souk_porte", "desert", (19, 17, 9), niveau=2, zones=Z, cave=3, variantes=2, note="porte monumentale du souk (façade au sud) : grand arc, loge du gardien, escalier du toit")
def desert_souk_porte(v, alea, o):
    ps, br = "d:pierre_sable", M.mur
    _coque(v, 0, 6)
    _travee(v, 0, 6)
    for a, b in ((1, 5), (13, 17)):
        v.boite(a, 1, 0, b, 5, 0, br)
        v.boite(a, 1, 6, b, 7, 6, br)
    for x in (6, 12):
        v.boite(x, 0, 0, x, 10, 6, br)
    _doubleau(v, 0)
    # avant-corps : bloc du portail, arc outrepassé, cadre de frise, panneau de zellige, merlons
    v.boite(3, -3, 6, 15, 12, 7, br)
    v.vide(7, 1, 6, 11, 5, 7)
    for y, x0, x1 in ((6, 6, 12), (7, 7, 11), (8, 8, 10)):
        v.vide(x0, y, 6, x1, y, 7)
    v.vide(6, 5, 6, 12, 5, 7)
    for z in (6, 7):
        for x, y, f in ((6, 7, "west"), (12, 7, "east"), (7, 8, "west"), (11, 8, "east")):
            v.pose(x, y, z, "d:pierre_sable_escalier[facing=%s,half=top]" % f)
        for x, f in ((6, "west"), (12, "east")):
            v.pose(x, 4, z, "d:pierre_sable_escalier[facing=%s,half=bottom]" % f)
        for x, y in ((5, 5), (5, 6), (13, 5), (13, 6), (5, 7), (13, 7), (6, 8), (12, 8), (7, 9), (8, 9), (9, 9), (10, 9), (11, 9)):
            v.pose(x, y, z, ps)
        for x in (5, 6, 12, 13):
            v.boite(x, 0, z, x, 3 if x in (6, 12) else 4, z, ps)
    v.boite(4, 10, 7, 14, 10, 7, "d:pierre_sable_frise")
    v.boite(5, 11, 7, 13, 11, 7, "d:zellige_bleu")
    v.boite(4, 12, 7, 14, 12, 7, "d:pierre_sable_frise")
    v.boite(3, 13, 6, 15, 13, 7, ps)
    for x in range(3, 16, 2):
        v.pose(x, 14, 7, br); v.pose(x, 15, 7, M.dalle + "[type=bottom]")
    for x in (3, 15):
        v.boite(x, 0, 7, x, 13, 7, ps)
    v.boite(4, 13, 5, 14, 13, 5, "air")
    # vantaux ouverts contre les murs du passage
    for x, f in ((7, "east"), (11, "west")):
        for z in (4, 5):
            v.boite(x, 1, z, x, 4, z, "air")
    for x in (6, 12):
        v.boite(x, 1, 4, x, 4, 5, "d:bois_cedre")
        v.boite(x, 0, 4, x, 0, 5, ps)
    # loge du gardien (ouest) et escalier du toit (est)
    v.vide(6, 1, 2, 6, 2, 2)
    v.porte(6, 1, 2, "dark_oak_door", "east")
    v.boite(1, 0, 1, 5, 0, 5, "d:carreaux_terre_cuite")
    v.meuble(1, 1, 1, "lit_simple", "south") if False else v.meuble(1, 1, 2, "lit_simple", "south")
    v.conteneur(3, 1, 1, "t2_armoire", "south")
    v.meuble(3, 1, 4, "bureau_metal", "north") if False else v.meuble(4, 1, 5, "bureau_metal", "north")
    v.meuble(3, 1, 4, "chaise_bois_renversee", "south")
    v.conteneur(1, 1, 5, "t2_malle", "north")
    v.pose(3, 4, 3, "d:lanterne_orientale[pose=plafond]")
    D.fenetre(v, 2, 3, 6, "south", "moucharabieh", 1)
    D.fenetre(v, 0, 2, 3, "west", "moucharabieh", 2)
    v.vide(12, 1, 2, 12, 2, 2)
    v.porte(12, 1, 2, "dark_oak_door", "west")
    v.boite(13, 0, 1, 17, 0, 5, "d:carreaux_terre_cuite")
    v.volee(13, 1, 5, "east", 4, M.esc, sous=br)
    v.boite(17, 1, 5, 17, 4, 5, br)
    v.vide(17, 5, 5, 17, 7, 5)
    v.volee(17, 5, 4, "north", 2, M.esc, sous=br)
    v.vide(13, 5, 5, 16, 7, 5) if False else None
    v.pose(14, 1, 1, "d:jarre[taille=grand]")
    v.conteneur(16, 1, 1, "t1_chariot_menage", "south") if False else v.conteneur(15, 1, 1, "t1_chariot_menage", "south")
    D.fenetre(v, 18, 3, 3, "east", "claustra", 1)
    D.fenetre(v, 16, 3, 6, "south", "claustra", 1)
    # abords
    for x, z, k in ((1, 7, "grand"), (2, 7, "moyen"), (17, 7, "grand")):
        v.pose(x, 1, z, "d:jarre[taille=%s]" % k)
    for x in (4, 14):
        v.pose(x, 4, 8, "d:lanterne_orientale_murale[facing=south]")
    D.user(v, 0, 1, 0, 18, 12, 7, M, 0.06)
    v.entree(9, 8, "south"); v.entree(9, 0, "north")
