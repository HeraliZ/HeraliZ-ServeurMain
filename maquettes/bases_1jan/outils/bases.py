"""Les bâtiments des bases de clan, en maquette : trois maisons, quatre dépendances, quatre contours, un terrain de 31 x 31.

Repère : x est, y haut, z sud ; façade au sud. Murs extérieurs de (1, 1) à (l, p) : un bloc de marge autour pour le débord du toit.
Les trois maisons ont la même ligne de façade, la même porte au milieu, le même auvent, et le boîtier au même endroit (un bloc à droite de la porte).

Une PLACE : {"type", "cases" (au sol), "h", "face" (côté d'où l'on s'en sert), "min" (x, y, z)}. Le clan achète un meuble et le met dans une place de son type."""
from commun import *  # noqa: F401,F403
from commun import AP, B, Volume
from volume import CONT, VEC, cellule

MOD = "maquette_bases:"
TYPES = {"rangement": ("Rangement", (232, 150, 44)), "etagere": ("Étagère", (74, 158, 232)), "table": ("Table", (96, 190, 84)), "four": ("Four", (214, 78, 62)),
         "vehicule": ("Véhicule", (168, 128, 224)), "boitier": ("Boîtier de sécurité", (240, 214, 70))}
# ce qui est promis au joueur (la vérification compare)
VOULU = {"maison_1": {"rangement": 2, "etagere": 1, "table": 1}, "maison_2": {"rangement": 7, "etagere": 2, "table": 2}, "maison_3": {"rangement": 7, "etagere": 5, "table": 3},
         "garage": {"vehicule": 1, "rangement": 2, "etagere": 1}, "entrepot": {"rangement": 6, "etagere": 7}, "atelier": {"rangement": 2, "etagere": 4, "table": 4},
         "fonderie": {"rangement": 1, "etagere": 2, "four": 2}}
FUSIBLES = {"maison_1": 9, "maison_2": 27, "maison_3": 42}
DIM = {"rangement": (1, 1, 2), "etagere": (2, 1, 2), "table": (2, 1, 2), "four": (2, 2, 3), "vehicule": (4, 5, 2)}        # largeur, profondeur, hauteur


def origine(x0, y, z0, face, l, p):
    """Case « en bas à gauche devant » (convention de Volume.meuble) d'un meuble l x p dont le coin nord-ouest est en (x0, z0)."""
    c = [cellule((i, 0, -k), face) for i in range(l) for k in range(p)]
    return x0 - min(a[0] for a in c), y, z0 - min(a[2] for a in c)


class Batiment(Volume):
    def __init__(self, nom, l, h, p):
        super().__init__(l + 2, h, p + 2, cave=1, nom=nom)
        self.larg, self.prof, self.places, self.boitier_en, self.etages, self.fenetres = l, p, [], None, [0], []
        self.decor = []                                              # (fonction) posés avec les meubles

    def place(self, typ, x0, y, z0, face):
        l, p, h = DIM[typ]
        o = origine(x0, y, z0, face, l, p)
        c = [cellule((i, 0, -k), face) for i in range(l) for k in range(p)]
        self.places.append({"type": typ, "cases": [(o[0] + a[0], o[2] + a[2]) for a in c], "y": y, "h": h, "face": face, "o": o, "min": (x0, y, z0)})

    def boitier(self, x, y, z, face="south", modele="boitier_plein"):
        self.boitier_en = (x, y, z, face)
        self.pose(x, y, z, MOD + "%s[facing=%s]" % (modele, face))

    def fenetre(self, x, y, z, bloc="glass_pane", volet=None, axe="x"):
        """Fenêtre d'une case, vitrée ; volets rabattus de chaque côté, au dehors."""
        self.pose(x, y, z, bloc)
        self.fenetres.append((x, y, z))
        if volet:
            dehors = {"x": (0, 1 if z > self.prof / 2 else -1), "z": (1 if x > self.larg / 2 else -1, 0)}[axe]
            f = {(0, 1): "south", (0, -1): "north", (1, 0): "east", (-1, 0): "west"}[dehors]
            for s in (-1, 1):
                a, b = (x + s, z + dehors[1]) if axe == "x" else (x + dehors[0], z + s)
                self.pose(a, y, b, B.avec(volet, facing=f, open=True, half="bottom"))

    def meubler(self, choix, niveau=0):
        """Un vrai meuble du serveur dans chaque place : choix[type] = liste de noms, pris à tour de rôle."""
        n = {}
        for q in self.places:
            l = choix[q["type"]]
            i = n.get(q["type"], 0)
            n[q["type"]] = i + 1
            nom = l[i % len(l)]
            x, y, z = q["o"]
            if callable(nom):
                nom(self, q)
            elif q["type"] == "vehicule":
                c = [cellule(k, q["face"]) for k in CONT[nom[2:]]["cellules"]]
                self.conteneur(q["min"][0] - min(a[0] for a in c), y, q["min"][2] - min(a[2] for a in c), nom[2:], q["face"])
            elif nom.startswith("l:"):
                self.conteneur(x, y, z, nom[2:], q["face"])
            else:
                self.meuble(x, y, z, nom[2:], q["face"])
        for f in self.decor:
            f()
        return self


# ------------------------------------------------------------------------------------------------ gros œuvre
def toit(v, x0, z0, x1, z1, yc, mat, axe="x", pignon=None):
    """Toit à deux pentes en escaliers, plein et propre (les blocs de toiture du serveur y dessinent une pente continue) ; yc : hauteur du plafond."""
    v.toit_pentes(x0, z0, x1, z1, yc, mat + ("_escalier" if mat.startswith("d:") else "_stairs"), axe, pignon=pignon)


def coque(v, mur, haut, sol, plafond, angle=None, fond="stone_bricks"):
    """Murs extérieurs, plancher et plafond pleins ; l'intérieur est vidé."""
    l, p = v.larg, v.prof
    v.boite(1, -1, 1, l, -1, p, fond)
    v.piece(1, 0, 1, l, haut + 1, p, mur=mur, sol=sol, plafond=plafond)
    v.murs(1, 0, 1, l, 0, p, fond)
    v.murs(1, haut + 1, 1, l, haut + 1, p, mur)
    if angle:
        for x in (1, l):
            for z in (1, p):
                v.boite(x, 0, z, x, haut, z, angle)


def entree(v, porte, auvent, y=4, lampe=True):
    """La même entrée partout : porte au milieu, auvent de trois blocs, lanterne, boîtier à un bloc à droite de la porte."""
    c, z = v.larg // 2 + 1, v.prof
    v.porte(c, 1, z, porte, "south")
    v.entree(c, z + 1)
    if auvent:
        v.boite(c - 2, y, z + 1, c + 2, y, z + 1, auvent)
    if lampe:
        v.pose(c, 3, z + 1, "lantern[hanging=true]")
    v.boitier(c + 2, 2, z + 1)
    return c


# ------------------------------------------------------------------------------------------------ maisons
def maison_1():
    """Cabane de survivant, 9 x 7, un niveau, tout en bois, toit de bardeaux."""
    v = Batiment("maison_1", 9, 10, 7)
    coque(v, "spruce_planks", 3, "oak_planks", "spruce_planks", "spruce_log")
    v.toit_pentes(1, 1, 9, 7, 4, "d:bardeau_escalier", "x", pignon="spruce_planks")
    c = entree(v, "d:porte_cloutee_sombre", None)
    v.fenetre(3, 2, 7, volet="spruce_trapdoor")
    v.fenetre(9, 2, 4, axe="z", volet="spruce_trapdoor")
    v.place("etagere", 2, 1, 2, "south")
    v.place("table", 5, 1, 2, "south")
    v.place("rangement", 2, 1, 4, "east")
    v.place("rangement", 2, 1, 5, "east")

    def decor():
        v.pose(8, 1, 2, "d:poele_a_bois_arctique[facing=west]")
        v.pose(8, 1, 5, "d:lit_camp_militaire[facing=south]")
        v.pose(5, 3, 4, "d:lampe_suspendue[taille=petit]")
    v.decor.append(decor)
    return v


def maison_2():
    """Maison renforcée, 13 x 11, deux niveaux, en pierre, toit d'ardoise."""
    v = Batiment("maison_2", 13, 19, 11)
    M = "stone_bricks"
    coque(v, M, 7, "dark_oak_planks", "spruce_planks")
    v.boite(2, 4, 2, 12, 4, 10, "spruce_planks")
    toit(v, 1, 1, 13, 11, 8, "deepslate_tile", "x", M)
    c = entree(v, "d:porte_douane", "deepslate_tile_slab[type=bottom]")
    v.boite(14, 0, 6, 14, 17, 6, M)                                  # cheminée, contre le mur de droite
    # escalier le long du mur du fond
    v.volee(5, 1, 2, "east", 4, "spruce_stairs", 2, "spruce_planks")
    # réserve à l'est
    v.boite(9, 1, 4, 9, 3, 10, "spruce_planks")
    v.porte(9, 1, 7, "d:porte_cloutee_sombre", "west")
    for x in (4, 10):
        v.fenetre(x, 2, 11, "iron_bars")
    v.fenetre(1, 2, 7, "iron_bars", axe="z")
    for x in (3, 4, 7, 10, 11):
        v.fenetre(x, 6, 11, "iron_bars")
    for z in (3, 9):
        v.fenetre(13, 6, z, "iron_bars", axe="z")
    v.fenetre(1, 6, 7, "iron_bars", axe="z")
    # garde-corps de l'étage
    for x in range(4, 9):
        v.pose(x, 5, 4, "d:balustrade_fer")
    for z in (2, 3):
        v.pose(4, 5, z, "d:balustrade_fer")
    v.etages = [0, 4]
    for z in (5, 9):
        v.place("table", 2, 1, z, "east")
    for x in (10, 11, 12):
        v.place("rangement", x, 1, 2, "south")
    v.place("etagere", 12, 1, 4, "west")
    v.place("etagere", 12, 1, 8, "west")
    for z in (3, 5, 9, 10):
        v.place("rangement", 2, 5, z, "east")

    def decor():
        v.pose(8, 1, 5, "d:poele_a_bois_arctique[facing=west]")
        for z in (5, 8):
            v.meuble(*origine(12, 5, z, "north", 1, 2), "lit_superpose_bois", "north")
        v.pose(5, 3, 7, "d:lampe_suspendue[taille=petit]")
        v.pose(6, 7, 7, "d:lampe_suspendue[taille=petit]")
        v.meuble(3, 1, 2, "armoire_electrique", "south")
    v.decor.append(decor)
    return v


def maison_3():
    """Maison fortifiée, 17 x 13, deux niveaux et une salle forte, en béton banché, toit de tôle."""
    v = Batiment("maison_3", 17, 26, 13)
    M = "d:beton_banche"
    coque(v, M, 9, "d:linoleum_gris", M, fond=M)
    toit(v, 1, 1, 17, 13, 10, "d:tole_grise", "x", M)
    c = entree(v, "b:door_bunker", "d:tole_grise_dalle[type=bottom]")
    # salle forte au fond à gauche : murs, sol et plafond pleins, porte blindée vers le couloir
    v.boite(2, 1, 6, 7, 4, 6, M)
    v.boite(7, 1, 2, 7, 4, 6, M)
    v.boite(2, 0, 2, 6, 0, 5, "d:tole_larmee")
    v.boite(2, 4, 2, 6, 4, 5, M)                                     # plafond de la salle forte, en béton sous le plancher
    v.boite(2, 5, 2, 16, 5, 12, "spruce_planks")
    import _salles
    v.boite(7, 1, 3, 7, 3, 5, "air")
    _salles.porte_a_carte(v, 7, 1, 4, "qe_containment_door", "east", lecteur=(1, 1, 2))
    v.notes.pop("salle", None)
    v.pose(8, 2, 6, "air")                                           # pas de lecteur de carte : ici ce sont les fusibles qui tiennent la porte
    # atelier à gauche, réserve à droite
    v.boite(7, 1, 7, 7, 4, 12, "d:enduit_gris")
    v.porte(7, 1, 9, "d:porte_atelier", "east")
    v.boite(11, 1, 4, 11, 4, 12, "d:enduit_gris")
    v.boite(11, 1, 4, 14, 4, 4, "d:enduit_gris")
    v.porte(11, 1, 8, "d:porte_atelier", "west")
    v.volee(10, 1, 2, "east", 5, "spruce_stairs", 2, "spruce_planks")
    for a in (3, 13):
        for x in (a, a + 1, a + 2):
            v.fenetre(x, 3, 13, "iron_bars")
            v.fenetre(x, 7, 13, "iron_bars")
    for z in (4, 5, 9, 10):
        v.fenetre(17, 7, z, "iron_bars", axe="z")
    for z in (9, 10):
        v.fenetre(1, 7, z, "iron_bars", axe="z")
    for x in range(9, 15):
        v.pose(x, 6, 4, "d:balustrade_fer")
    for z in (2, 3):
        v.pose(9, 6, z, "d:balustrade_fer")
    v.boite(9, 6, 5, 9, 9, 12, "d:enduit_gris")
    v.etages = [0, 5]
    for z in (2, 3, 4, 5):
        v.place("rangement", 2, 1, z, "east")
    for z in (8, 11):
        v.place("table", 2, 1, z, "east")
    v.place("etagere", 4, 1, 7, "south")
    for z in (5, 8, 11):
        v.place("etagere", 16, 1, z, "west")
    v.place("etagere", 12, 1, 5, "east")
    for z in (3, 5, 7):
        v.place("rangement", 2, 6, z, "east")
    v.place("table", 16, 6, 7, "west")

    def decor():
        for z in (6, 9):
            v.meuble(*origine(8, 6, z, "north", 1, 2), "lit_superpose_bois", "north")
        v.meuble(*origine(4, 6, 2, "south", 2, 1), "table_cuisine", "south")
        v.pose(10, 8, 8, "d:carte_murale_tactique[facing=east]")
        v.pose(10, 8, 9, "d:carte_murale_tactique[facing=east]")
        v.meuble(15, 6, 7, "chaise_bureau", "east")
        v.pose(4, 4, 9, "d:neon_plafonnier") if "heraliz_decors:neon_plafonnier" in B.DEFS else None
        v.pose(9, 4, 8, "d:lampe_urgence")
        v.pose(4, 3, 4, "d:lampe_urgence")
        v.pose(8, 2, 2, "d:extincteur_mural[facing=east]")
    v.decor.append(decor)
    # dehors : antenne sur le toit, projecteurs, sacs de sable de part et d'autre (jamais devant la porte)
    v.pose(13, 17, 7, M)                                             # socle sur le faîtage
    v.meuble(13, 18, 7, "antenne_mobile", "south")
    for x in (1, 6, 12, 17):                                         # contreforts : la façade a du relief
        v.boite(x, 0, 14, x, 9, 14, M)
    for x in (2, 16):
        v.pose(x, 8, 14, "d:projecteur[facing=south,pose=mur]")
    for x in (3, 4, 14, 15):
        v.meuble(x, 1, 14, "sacs_sable", "south")
    v.pose(c - 2, 3, 14, MOD + "alarme[facing=south]")
    return v


MAISONS = {"maison_1": maison_1, "maison_2": maison_2, "maison_3": maison_3}


# ------------------------------------------------------------------------------------------------ dépendances (9 x 9, façade au sud)
def _dependance(nom, mur, tuile, sol="d:beton_piste", angle=None, pignon=None):
    v = Batiment(nom, 9, 13, 9)
    coque(v, mur, 3, sol, "spruce_planks", angle, fond="d:beton_banche")
    toit(v, 1, 1, 9, 9, 4, tuile, "z", mur)
    return v


def garage():
    v = _dependance("garage", "d:bardage_gris", "d:tole_grise")
    v.boite(3, 1, 9, 7, 3, 9, "d:conteneur_paroi_gris")
    v.notes["volet"] = [3, 1, 9, 7, 3, 9]
    v.entree(5, 10)
    v.boitier(9, 2, 10)
    for z in (5,):
        v.fenetre(1, 2, z, "iron_bars", axe="z")
        v.fenetre(9, 2, z, "iron_bars", axe="z")
    v.place("rangement", 2, 1, 2, "south")
    v.place("rangement", 8, 1, 2, "south")
    v.place("etagere", 4, 1, 2, "south")
    v.place("vehicule", 3, 1, 4, "south")

    def decor():
        v.pose(5, 3, 5, "d:neon_plafonnier")
    v.decor.append(decor)
    return v


def entrepot():
    v = _dependance("entrepot", "d:tole_grise", "deepslate_tile")
    v.porte(5, 1, 9, "d:porte_atelier", "south")
    v.entree(5, 10)
    v.boitier(7, 2, 10)
    v.pose(5, 3, 9, "iron_bars")
    v.fenetres.append((5, 3, 9))
    v.place("etagere", 3, 1, 2, "south")
    v.place("etagere", 5, 1, 2, "south")
    v.place("rangement", 7, 1, 2, "south")
    for z in (3, 5, 7):
        v.place("etagere", 2, 1, z, "east")
    for z in (3, 5):
        v.place("etagere", 8, 1, z, "west")
    for x in (3, 4, 6, 7):
        v.place("rangement", x, 1, 8, "north")
    v.place("rangement", 8, 1, 7, "west")

    def decor():
        v.pose(5, 3, 5, "d:neon_plafonnier")
    v.decor.append(decor)
    return v


def atelier():
    v = _dependance("atelier", "d:bardage_blanc", "d:tuile_grise")
    v.porte(5, 1, 9, "d:porte_atelier", "south")
    v.entree(5, 10)
    v.boitier(7, 2, 10)
    for x in (3, 7):
        v.fenetre(x, 3, 9, "iron_bars")
    for x in (3, 6):
        v.place("table", x, 1, 2, "south")
    for z in (3, 5):
        v.place("etagere", 2, 1, z, "east")
        v.place("table", 8, 1, z, "west")
    for x in (3, 6):
        v.place("etagere", x, 1, 8, "north")
    v.place("rangement", 2, 1, 7, "east")
    v.place("rangement", 8, 1, 7, "west")

    def decor():
        v.pose(5, 3, 5, "d:neon_plafonnier")
    v.decor.append(decor)
    return v


def fonderie():
    v = _dependance("fonderie", "d:pierre_seche", "deepslate_tile", sol="stone_bricks")
    v.porte(5, 1, 9, "d:porte_atelier", "south")
    v.entree(5, 10)
    v.boitier(7, 2, 10)
    for x in (3, 7):
        v.fenetre(x, 3, 9, "iron_bars")
    for x in (3, 6):
        v.place("four", x, 1, 2, "south")
    for a in (3, 7):                                                 # les deux conduits traversent le toit : on reconnaît la fonderie de loin
        v.boite(a, 4, 2, a, 10, 2, "deepslate_bricks")
    v.place("etagere", 2, 1, 5, "east")
    v.place("etagere", 8, 1, 5, "west")
    v.place("rangement", 2, 1, 7, "east")

    def decor():
        v.pose(5, 3, 5, "d:lampe_suspendue[taille=moyen]")
    v.decor.append(decor)
    return v


DEPENDANCES = {"garage": garage, "entrepot": entrepot, "atelier": atelier, "fonderie": fonderie}


def four(v, q):
    """Un four maçonné de 2 x 2 : foyers allumés devant, ardoise derrière, conduit jusqu'au plafond."""
    x0, y, z0 = q["min"]
    for x in (x0, x0 + 1):
        v.boite(x, y, z0, x, y + 1, z0, "deepslate_bricks")
        v.pose(x, y, z0 + 1, "blast_furnace[facing=south,lit=true]")
        v.pose(x, y + 1, z0 + 1, "smooth_stone_slab[type=bottom]")
    a = 3 if x0 == 3 else 7
    v.boite(a, y + 2, z0, a, 3, z0, "deepslate_bricks")


CHOIX = {1: {"rangement": ["l:t2_coffre_bois", "l:t2_malle"], "etagere": ["d:etagere_conserves"], "table": ["d:etabli_outils"]},
         2: {"rangement": ["d:casier_militaire", "l:t4_cantine", "d:casier_militaire", "l:t2_armoire", "l:t4_cantine", "d:casier_militaire", "d:casier_militaire"], "etagere": ["d:etagere_conserves", "d:etagere_medicale"],
             "table": ["d:etabli_outils", "d:paillasse_labo"]},
         3: {"rangement": ["l:t6_coffre_fort_grand", "l:t5_armoire_armes", "l:t5_armoire_armes", "l:t6_coffre_fort_grand", "d:casier_militaire", "d:casier_militaire", "d:casier_militaire"],
             "etagere": ["d:etagere_atelier", "d:etagere_militaire", "d:etagere_medicale", "d:etagere_conserves", "d:etagere_militaire"], "table": ["d:etabli_outils", "d:paillasse_labo", "d:bureau_militaire"]},
         "garage": {"rangement": ["d:casier_militaire", "l:t5_armoire_armes"], "etagere": ["d:etagere_garage"], "vehicule": ["l:vehicules_voiture_civile_1_verte"]},
         "entrepot": {"rangement": ["l:t4_cantine", "d:casier_militaire", "d:casier_militaire", "l:t4_cantine", "l:t4_cantine", "d:casier_militaire"],
                      "etagere": ["d:etagere_militaire", "d:etagere_atelier", "d:etagere_conserves", "d:etagere_medicale", "d:etagere_garage", "d:etagere_scelles", "d:etagere_vetements"]},
         "atelier": {"rangement": ["d:casier_militaire"], "etagere": ["d:etagere_atelier", "d:etagere_garage", "d:etagere_militaire", "d:etagere_atelier"], "table": ["d:etabli_outils", "d:bureau_metal", "d:etabli_outils", "d:paillasse_labo"]},
         "fonderie": {"rangement": ["l:t4_cantine"], "etagere": ["d:etagere_atelier", "d:etagere_mine"], "four": [four]}}


def batir(nom, meubles=True):
    v = {**MAISONS, **DEPENDANCES}[nom]()
    if meubles:
        v.meubler(CHOIX[int(nom[-1]) if nom in MAISONS else nom])
    v.raccords()
    return v


# ------------------------------------------------------------------------------------------------ contours et terrain
def contour(t, niveau, x0, z0, x1, z1, y=1, ouvert=False, modele="boitier_plein"):
    """Contour posé sur les bords du terrain, portail au milieu du côté sud. niveau : bois, grillage, tole, beton. Renvoie la place du boîtier."""
    c = (x0 + x1) // 2
    bord = [(x, z) for x in range(x0, x1 + 1) for z in (z0, z1)] + [(x, z) for z in range(z0 + 1, z1) for x in (x0, x1)]
    demi = {"bois": 1, "grillage": 1, "tole": 2, "beton": 3}[niveau]
    haut = {"bois": 3, "grillage": 4, "tole": 4, "beton": 4}[niveau]
    porte = {(x, z1) for x in range(c - demi, c + demi + 1)}
    for x, z in bord:
        if (x, z) in porte:
            continue
        if niveau == "bois":
            pilier = x in (x0, x1) and (z - z0) % 5 == 0 or z in (z0, z1) and (x - x0) % 5 == 0
            t.boite(x, y, z, x, y + 2, z, "spruce_log" if pilier else "spruce_fence")
        elif niveau == "grillage":
            t.pose(x, y, z, "d:grillage"); t.pose(x, y + 1, z, "d:grillage"); t.pose(x, y + 2, z, "d:grillage_haut")
        elif niveau == "tole":
            poteau = x in (x0, x1) and (z - z0) % 6 == 0 or z in (z0, z1) and (x - x0) % 6 == 0
            t.boite(x, y, z, x, y + 3, z, "d:beton_banche" if poteau else "d:conteneur_paroi_gris")
        else:
            t.boite(x, y - 1, z, x, y + 3, z, "d:beton_banche")
            t.pose(x, y + 4, z, "d:barbele[axis=%s]" % ("x" if z in (z0, z1) else "z"))
    a, b = c - demi - 1, c + demi + 1
    pil = {"bois": "spruce_log", "grillage": "d:beton_banche", "tole": "d:beton_banche", "beton": "d:beton_banche"}[niveau]
    if niveau == "beton":
        import _salles
        t.boite(a - 1, y - 1, z1, b + 1, y + 6, z1, pil)
        t.boite(c - 3, y, z1, c + 3, y + 5, z1, "air")
        if ouvert:
            t.pose(c, y, z1, "b:large_vehicle_door_ouverte[facing=south]")
        else:
            _salles.porte_a_carte(t, c, y, z1, "large_vehicle_door", "south", lecteur=(0, 1, 1))
            t.pose(c, y + 1, z1 + 1, 0)
            t.notes.pop("salle", None)
    else:
        for x in (a, b):
            t.boite(x, y, z1, x, y + (2 if niveau == "bois" else 3), z1, pil)
        if niveau == "bois":
            t.boite(a + 1, y, z1, b - 1, y + 2, z1, "spruce_fence_gate[facing=south]")
        elif niveau == "grillage":
            import _salles
            t.boite(a, y + 3, z1, b, y + 3, z1, pil)
            _salles.porte_a_carte(t, c, y, z1, "cargo_door", "south", lecteur=(0, 1, 1))
            t.pose(c, y + 1, z1 + 1, 0)
            t.notes.pop("salle", None)
        else:
            if not ouvert:
                t.boite(a + 1, y, z1, b - 1, y + 2, z1, "d:conteneur_porte_gris[facing=south]")
            t.boite(a, y + 3, z1, b, y + 4, z1, pil)
    q = (b + (1 if niveau == "beton" else 0), y + 1, z1 + 1)
    if niveau != "bois":
        t.pose(*q, MOD + modele + "[facing=south]")
    return q


COTE, MARGE = 31, 18
AXE = MARGE + COTE // 2                                              # colonne de la porte et du portail
FACADE = MARGE + 15                                                  # ligne de façade des trois maisons


def poser(t, v, x, z, quarts=0):
    """Colle un bâtiment dont le coin nord-ouest des MURS est en (x, z), façade tournée de `quarts` quarts de tour."""
    t.coller(v, x - 1, 0, z - 1, quarts)


def terrain(etat, arbres=True, ouvert=False, maison=None, modele="boitier_plein"):
    """État 0 à 3 du même terrain. 0 : vide ; 1 : maison 1 et grillage ; 2 : maison 2, tôle, une dépendance ; 3 : maison 3, béton, deux dépendances."""
    import _arbres3d as AR
    N = COTE + 2 * MARGE
    t = Volume(N, 24, N, cave=1, nom="terrain_%d" % etat, graine=3)
    t.boite(0, -1, 0, N - 1, -1, N - 1, "dirt")
    t.boite(0, 0, 0, N - 1, 0, N - 1, "grass_block")
    a, b = MARGE, MARGE + COTE - 1
    # la route de terre qui passe devant, et l'allée
    t.boite(0, 0, b + 5, N - 1, 0, b + 9, "gravel")
    t.boite(AXE - 2, 0, b, AXE + 2, 0, b + 5, "gravel")
    if etat == 0:
        for x in (a, b):
            for z in (a, b):
                t.boite(x, 1, z, x, 2, z, "spruce_fence")
        for x in range(a, b + 1):
            for z in (a, b):
                t.pose(x, 0, z, "coarse_dirt")
        for z in range(a, b + 1):
            for x in (a, b):
                t.pose(x, 0, z, "coarse_dirt")
        t.boite(AXE - 2, 0, b, AXE + 2, 0, b, "gravel")
        t.pose(AXE - 1, 1, b - 1, MOD + "panneau_terrain[facing=south]")
    else:
        nom = "maison_%d" % etat
        v = maison or batir(nom)
        poser(t, v, AXE - v.larg // 2, FACADE - v.prof + 1)
        t.boite(AXE - 1, 0, FACADE + 1, AXE + 1, 0, b, "gravel")
        if etat >= 2:
            t.boite(a + 11, 0, FACADE + 1, b - 11, 0, b - 1, "gravel" if etat == 2 else "d:beton_piste")
            poser(t, batir("garage"), a + 2, b - 11, 3)              # façade vers l'est : la cour
        if etat >= 3:
            poser(t, batir("atelier"), b - 10, b - 11, 1)             # façade vers l'ouest : la cour
        t.notes["boitier"] = contour(t, {1: "grillage", 2: "tole", 3: "beton"}[etat], a, a, b, b, ouvert=ouvert, modele=modele)
    bois = ((4, 5, "epicea"), (10, 10, "pin"), (15, 4, "epicea"), (21, 9, "hetre"), (27, 5, "epicea"), (34, 10, "pin"), (40, 4, "epicea"), (46, 9, "epicea"), (52, 5, "pin"), (60, 8, "epicea"),
            (5, 17, "epicea"), (11, 23, "pin"), (4, 29, "hetre"), (10, 35, "epicea"), (5, 42, "bouleau"), (62, 18, "pin"), (57, 25, "buisson"), (62, 33, "chene"), (13, 30, "arbuste"), (14, 16, "buisson"))
    for k, (x, z, e) in enumerate(bois if arbres else ()):
        AR.arbre(t, x, 1, z, e, 0 if e in ("epicea", "pin") else 1, k % 4)
    t.raccords()
    return t
