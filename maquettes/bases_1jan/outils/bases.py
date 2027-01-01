"""Les bâtiments des bases de clan, version 2 : trois maisons, quatre dépendances, quatre contours, un terrain de 31 x 31.

Une seule famille : des murs d'une matière, des poteaux et un bandeau d'acier sombre, des toits PLATS bordés d'un bandeau continu (jamais une marche au pignon).
Repère d'un bâtiment : x est, y haut, z sud ; façade au sud. Murs extérieurs de (1, 1) à (l, p) ; un bloc de marge autour, trois devant.
Les trois maisons ont la même ligne de façade, la porte au milieu, le boîtier à droite de la porte et la table du plan dehors, à gauche.

Une PLACE : {"type", "cases" (au sol), "h", "face" (côté d'où l'on s'en sert), "min" (x, y, z)}. Le clan achète un meuble et le met dans une place de son type."""
from commun import *  # noqa: F401,F403
from commun import AP, B, Volume
from volume import CONT, PROPS, VEC, cellule

MOD = "maquette_bases:"
ACIER = "polished_deepslate"                                         # poteaux, bandeaux, portiques : la signature de toutes les bases
TYPES = {"rangement": ("Rangement", (232, 150, 44)), "etagere": ("Étagère", (74, 158, 232)), "etabli": ("Établi", (96, 190, 84)), "four": ("Four", (214, 78, 62)),
         "vehicule": ("Véhicule", (168, 128, 224)), "trousse": ("Trousse de soins", (236, 236, 236)), "coeur": ("Cœur de clan", (70, 210, 214)), "boitier": ("Boîtier", (240, 214, 70))}
# ce qui est promis au joueur (la vérification compare)
VOULU = {"maison_1": {"rangement": 2, "etagere": 1, "etabli": 1, "trousse": 1, "coeur": 1}, "maison_2": {"rangement": 7, "etagere": 2, "etabli": 2, "trousse": 1, "coeur": 1},
         "maison_3": {"rangement": 7, "etagere": 5, "etabli": 3, "trousse": 1, "coeur": 1},
         "garage": {"vehicule": 1, "rangement": 2, "etagere": 1}, "entrepot": {"rangement": 6, "etagere": 7}, "atelier": {"rangement": 2, "etagere": 4, "etabli": 4},
         "fonderie": {"rangement": 1, "etagere": 2, "four": 2}}
FUSIBLES = {"maison_1": 9, "maison_2": 27, "maison_3": 42}
DIM = {"rangement": (1, 1, 2), "etagere": (2, 1, 2), "etabli": (2, 1, 2), "four": (2, 2, 3), "vehicule": (3, 5, 2), "trousse": (1, 1, 1), "coeur": (1, 1, 2)}        # largeur, profondeur, hauteur
# portails et porte de garage : aucun bloc du dépôt ne convient (les portes du bunker s'ouvrent à la carte), ils sont à créer ; (largeur, hauteur)
PORTAILS = {"portail_grillage": (3, 3), "portail_tole": (5, 4), "portail_blinde": (5, 4), "porte_garage": (5, 3)}


def origine(x0, y, z0, face, l, p):
    """Case « en bas à gauche devant » (convention de Volume.meuble) d'un meuble l x p dont le coin nord-ouest est en (x0, z0)."""
    c = [cellule((i, 0, -k), face) for i in range(l) for k in range(p)]
    return x0 - min(a[0] for a in c), y, z0 - min(a[2] for a in c)


class Batiment(Volume):
    def __init__(self, nom, l, h, p, devant=3):
        super().__init__(l + 2, h, p + 1 + devant, cave=0, nom=nom)
        self.larg, self.prof, self.places, self.boitier_en, self.etages, self.fenetres = l, p, [], None, [0], []
        self.decor, self.portes, self.alarmes, self.plan, self.plan_interieur, self.reapparition = [], [], [], None, None, None

    def place(self, typ, x0, y, z0, face):
        l, p, h = DIM[typ]
        o = origine(x0, y, z0, face, l, p)
        c = [cellule((i, 0, -k), face) for i in range(l) for k in range(p)]
        self.places.append({"type": typ, "cases": [(o[0] + a[0], o[2] + a[2]) for a in c], "y": y, "h": h, "face": face, "o": o, "min": (x0, y, z0), "l": l, "p": p})

    def m(self, x0, y, z0, nom, face="south", **k):
        """Décor fixe dont le coin nord-ouest est en (x0, z0)."""
        t = (B.PREVUS.get("heraliz_decors:" + nom) or PROPS.get("heraliz_decors:" + nom) or {}).get("taille") or [1, 1, 1]
        self.meuble(*origine(x0, y, z0, face, t[0], t[2]), nom, face, **k)

    def huis(self, x, y, z, bloc, face="south", charniere="left"):
        """Une vraie porte d'un bloc, notée pour le jeu."""
        self.porte(x, y, z, bloc, face, charniere)
        self.portes.append({"pos": [x, y, z], "bloc": B.ecrire(*B.decouper(bloc)).split("[")[0], "face": face, "taille": [1, 2]})

    def portail(self, x, y, z, nom, face="south"):
        """Grand vantail à créer : la baie reste vide dans le fichier, (x, y, z) est sa case en bas à l'ouest."""
        l, h = PORTAILS[nom]
        self.vide(x, y, z, x + l - 1, y + h - 1, z)
        self.portes.append({"pos": [x, y, z], "bloc": "crac:" + nom, "face": face, "taille": [l, h]})

    def fenetre(self, x, y, z, axe="x", n=1, h=1, volets=False, bloc="iron_bars"):
        """Fenêtre à barreaux de n cases ; volets : deux plaques d'acier rabattues de chaque côté."""
        for i in range(n):
            for j in range(h):
                a, b = (x + i, z) if axe == "x" else (x, z + i)
                self.pose(a, y + j, b, bloc)
                self.fenetres.append((a, y + j, b))
        if volets:
            dehors = {"x": (0, 1 if z > self.prof / 2 else -1), "z": (1 if x > self.larg / 2 else -1, 0)}[axe]
            f = {(0, 1): "south", (0, -1): "north", (1, 0): "east", (-1, 0): "west"}[dehors]
            for j in range(h):
                for s in (-1, n):
                    a, b = (x + s, z + dehors[1]) if axe == "x" else (x + dehors[0], z + s)
                    self.pose(a, y + j, b, B.avec("iron_trapdoor", facing=f, open=True, half="bottom"))

    def monter(self):
        """Pour les images : boîtier, alarmes, plans et portails à la place où le jeu les posera."""
        x, y, z, f = self.boitier_en
        self.pose(x, y, z, MOD + "%s[facing=%s]" % (self.boitier_modele, f))
        for x, y, z, f in self.alarmes:
            self.pose(x, y, z, MOD + "alarme[facing=%s]" % f)
        if self.plan:
            x, y, z, f = self.plan
            self.pose(x, y, z, MOD + "table_plan[facing=%s]" % f)
        if self.plan_interieur:
            x, y, z, f = self.plan_interieur
            self.pose(x, y, z, MOD + "plan_mural[facing=%s]" % f)
        for q in self.portes:
            if q["bloc"].startswith("crac:"):
                self.pose(*q["pos"], MOD + q["bloc"][5:] + ("_ouvert" if self.ouvert else "") + "[facing=%s]" % q["face"])

    boitier_modele, ouvert = "boitier_peu", False        # peu rempli : trois fusibles, c'est le cas courant

    def boitier(self, x, y, z, face="south"):
        self.boitier_en = (x, y, z, face)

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
            elif nom.startswith("crac:"):
                self.pose(x, y, z, nom)
            else:
                self.meuble(x, y, z, nom[2:], q["face"])
        for f in self.decor:
            f()
        return self


# ------------------------------------------------------------------------------------------------ gros œuvre
def coque(v, mur, x0, z0, x1, z1, y0, y1, sol, plafond, poteau=ACIER):
    """Un volume : sol en y0, murs jusqu'en y1 (plafond compris), poteaux d'acier aux coins, intérieur vidé."""
    v.piece(x0, y0, z0, x1, y1, z1, mur=mur, sol=sol, plafond=plafond)
    v.murs(x0, y0, z0, x1, y0, z1, mur)
    v.murs(x0, y1, z0, x1, y1, z1, mur)
    for x in (x0, x1):
        for z in (z0, z1):
            v.boite(x, y0, z, x, y1, z, poteau)


def toit_plat(v, x0, z0, x1, z1, y, bord=(1, 1, 1, 1)):
    """Toit plat en y : étanchéité de bitume, et un bandeau d'acier continu d'un bloc tout autour. bord : nord, sud, ouest, est."""
    v.boite(x0 + 1, y, z0 + 1, x1 - 1, y, z1 - 1, "d:bitume_fissure")
    for ok, q in zip(bord, ((x0, z0, x1, z0), (x0, z1, x1, z1), (x0, z0, x0, z1), (x1, z0, x1, z1))):
        if ok:
            v.boite(q[0], y + 1, q[1], q[2], y + 1, q[3], ACIER)


def lampe(v, x, y, z, nom="neon_plafonnier"):
    v.pose(x, y, z, "d:" + nom + ("[taille=petit]" if nom == "lampe_suspendue" else ""))


# ------------------------------------------------------------------------------------------------ maisons
def maison_1():
    """Abri de chantier aménagé, 9 x 7 : une pièce de vie (coin cuisine, couchage, établi)."""
    v = Batiment("maison_1", 9, 8, 7)
    M = "d:conteneur_paroi_gris"
    coque(v, M, 1, 1, 9, 7, 0, 4, "spruce_planks", "spruce_planks")
    toit_plat(v, 1, 1, 9, 7, 4)
    v.huis(5, 1, 7, "d:porte_atelier", "south", "right")
    v.entree(5, 8)
    v.pose(5, 0, 8, ACIER)
    v.boite(4, 4, 8, 6, 4, 8, ACIER + "_slab[type=top]")
    v.fenetre(7, 2, 7, n=1, volets=True)
    v.fenetre(9, 2, 4, axe="z", n=2)
    v.fenetre(7, 2, 1, n=1)
    v.boitier(3, 2, 8)                                               # à gauche ici : la fenêtre est à droite
    v.alarmes = [(5, 3, 8, "south"), (0, 3, 4, "west"), (10, 3, 3, "east")]
    v.plan, v.plan_interieur = (2, 1, 9, "south"), (2, 2, 3, "east")
    v.place("etagere", 2, 1, 2, "south")
    v.place("coeur", 5, 1, 2, "south")
    v.place("etabli", 2, 1, 4, "east")
    v.place("rangement", 3, 1, 6, "north")
    v.place("rangement", 4, 1, 6, "north")
    v.place("trousse", 8, 1, 6, "west")
    v.reapparition = (7, 1, 5)
    # décor fixe
    v.m(7, 1, 2, "cuisine_evier")
    v.m(8, 1, 2, "cuisine_plaques")
    v.m(8, 2, 2, "cuisine_hotte")
    v.pose(8, 1, 4, "d:lit_camp_militaire[facing=north]")
    v.pose(5, 1, 4, "d:tapis_berbere[facing=south]")
    lampe(v, 5, 3, 4, "lampe_suspendue")
    v.m(2, 1, 6, "poubelle_bureau", "north")
    # toit et abords
    v.pose(7, 5, 3, "d:groupe_ventilation[facing=south]")
    v.pose(3, 5, 3, "d:antenne_parabolique[facing=south]")
    v.pose(0, 1, 2, "d:fut_renverse[facing=west]")
    v.m(10, 2, 6, "climatiseur", "east")
    for x in (7, 8):
        v.m(x, 1, 8, "sacs_sable")
    return v


def maison_2():
    """Maison renforcée, 13 x 11 : séjour-cuisine, atelier et stockage en bas ; chambre et salle d'eau en haut, en retrait."""
    v = Batiment("maison_2", 13, 15, 11)
    M, I = "stone_bricks", "d:enduit_gris"
    coque(v, M, 1, 1, 13, 11, 0, 4, "spruce_planks", "spruce_planks")
    toit_plat(v, 1, 8, 13, 11, 4, (0, 1, 1, 1))
    coque(v, M, 1, 1, 13, 8, 4, 8, "spruce_planks", "spruce_planks")
    v.boite(1, 4, 8, 13, 4, 8, M)
    toit_plat(v, 1, 1, 13, 8, 8)
    for x in (1, 13):
        v.boite(x, 0, 8, x, 4, 8, M)
    v.huis(7, 1, 11, "d:porte_douane", "south", "right")
    v.entree(7, 12)
    v.pose(7, 0, 12, ACIER)
    v.boite(5, 4, 12, 9, 4, 12, ACIER + "_slab[type=top]")
    # cloisons du bas
    v.boite(2, 1, 6, 12, 3, 6, I)
    v.boite(7, 1, 2, 7, 3, 5, I)
    v.huis(3, 1, 6, "d:porte_atelier", "south")
    v.huis(11, 1, 6, "d:porte_atelier", "south")
    v.volee(7, 1, 7, "west", 4, "spruce_stairs", 1, "spruce_planks")
    # étage : salle d'eau, palier, chambre
    v.boite(8, 5, 8, 8, 8, 8, ACIER)
    v.boite(2, 5, 4, 5, 7, 4, I)
    v.boite(5, 5, 2, 5, 7, 4, I)
    v.boite(8, 5, 2, 8, 7, 7, I)
    v.boite(2, 4, 2, 4, 4, 3, "d:carrelage_blanc")
    v.huis(3, 5, 4, "d:porte_sanitaires", "south")
    v.huis(8, 5, 5, "d:porte_maison", "west")
    for x in range(4, 8):
        v.pose(x, 5, 6, "d:balustrade_fer")
    for x in (3, 10):
        v.fenetre(x, 2, 11, n=2, volets=True)
    v.fenetre(5, 6, 8, n=2, volets=True)
    v.fenetre(10, 6, 8, n=2, volets=True)
    v.fenetre(13, 6, 4, axe="z", n=2)
    v.fenetre(1, 2, 9, axe="z", n=1)
    v.fenetre(3, 7, 1)
    v.fenetre(4, 2, 1, n=1)
    v.boitier(8, 2, 12)
    v.alarmes = [(7, 3, 12, "south"), (0, 3, 5, "west"), (14, 3, 5, "east")]
    v.plan, v.plan_interieur = (4, 1, 13, "south"), (8, 2, 7, "south")
    v.etages = [0, 4]
    v.place("coeur", 9, 1, 7, "south")
    for x in (2, 5):
        v.place("etabli", x, 1, 2, "south")
    v.place("etagere", 8, 1, 2, "south")
    v.place("etagere", 11, 1, 2, "south")
    for z in (4, 5):
        v.place("rangement", 8, 1, z, "east")
    for z in (4, 5):
        v.place("rangement", 12, 1, z, "west")
    for x in (6, 7):
        v.place("rangement", x, 5, 2, "south")
    v.place("rangement", 12, 5, 7, "north")
    v.place("trousse", 9, 5, 7, "north")
    v.reapparition = (10, 5, 6)
    # décor fixe, en bas
    v.m(12, 1, 7, "refrigerateur", "west")
    v.m(12, 1, 8, "cuisine_plaques", "west")
    v.m(12, 1, 9, "cuisine_evier", "west")
    v.m(12, 1, 10, "cuisine_meuble_bas", "west")
    v.m(2, 1, 9, "canape_use", "east")
    v.pose(4, 1, 9, "d:tapis_berbere[facing=south]")
    v.m(10, 1, 9, "table_cuisine")
    v.m(10, 1, 10, "chaise_bois", "north")
    v.m(2, 1, 7, "plante_pot", "south")
    v.m(4, 2, 5, "tableau_liege", "north")
    v.m(6, 2, 5, "extincteur_mural", "north")
    for x, z in ((4, 4), (10, 4), (5, 9), (10, 8)):
        lampe(v, x, 3, z)
    # en haut
    v.m(2, 5, 2, "douche")
    v.m(3, 5, 2, "lavabo_colonne")
    v.m(4, 5, 2, "toilettes")
    v.m(10, 5, 2, "lit_double", "south")
    v.m(9, 5, 2, "table_chevet", "south")
    v.m(12, 5, 2, "table_chevet", "south")
    v.pose(10, 5, 5, "d:tapis_berbere[facing=east]")
    v.m(2, 5, 5, "plante_pot", "east")
    for x, z in ((10, 4), (6, 4), (3, 3)):
        lampe(v, x, 7, z, "lampe_suspendue" if x == 10 else "neon_plafonnier")
    # toits et abords
    v.m(10, 9, 3, "cuve_inox")
    v.pose(4, 9, 3, "d:groupe_ventilation[facing=south]")
    v.m(6, 9, 5, "antenne_mobile")
    for x in (3, 11):
        v.pose(x, 5, 10, "d:projecteur[facing=south,pose=sol]")
    v.m(0, 2, 3, "climatiseur", "west")
    for x in (10, 11, 12):
        v.m(x, 1, 12, "sacs_sable")
    return v


def maison_3():
    """Maison fortifiée, 17 x 13 : sas, séjour, atelier, réserve et salle forte en bas ; dortoir et poste de garde en haut, derrière une terrasse de tir."""
    v = Batiment("maison_3", 17, 16, 13)
    M, I, P = "d:beton_banche", "d:enduit_gris", "spruce_planks"
    coque(v, M, 1, 1, 17, 13, 0, 4, "d:linoleum_gris", P)
    toit_plat(v, 1, 10, 17, 13, 4, (0, 1, 1, 1))
    coque(v, M, 1, 1, 17, 10, 4, 8, P, P)
    v.boite(1, 4, 10, 17, 4, 10, M)
    toit_plat(v, 1, 1, 17, 10, 8)
    for x in (1, 17):
        v.boite(x, 0, 10, x, 4, 10, M)
    # cloisons : salle forte (murs, sol et plafond pleins), atelier, sas, réserve
    v.boite(2, 1, 6, 7, 3, 6, M)
    v.boite(7, 1, 2, 7, 3, 6, M)
    v.boite(2, 0, 2, 6, 0, 5, "d:tole_larmee")
    v.boite(7, 1, 7, 7, 3, 13, I)
    v.boite(11, 1, 7, 11, 3, 13, I)
    v.boite(8, 1, 7, 16, 3, 7, I)
    # entrée en retrait de deux blocs, encadrée d'acier
    v.vide(8, 1, 12, 10, 3, 13)
    v.boite(8, 0, 12, 10, 0, 13, "d:beton_piste")
    v.boite(8, 1, 11, 10, 3, 11, M)
    for x in (7, 11):
        v.boite(x, 0, 13, x, 4, 13, ACIER)
        v.boite(x, 1, 12, x, 3, 12, M)
    v.huis(9, 1, 11, "b:door_bunker", "south", "right")
    v.entree(9, 13)
    v.huis(9, 1, 7, "d:porte_atelier", "north")
    v.huis(7, 1, 9, "d:porte_atelier", "west")
    v.huis(11, 1, 9, "d:porte_atelier", "east")
    v.huis(7, 1, 4, "b:door_bunker", "east")
    v.boite(6, 4, 14, 12, 4, 14, ACIER + "_slab[type=top]")
    v.volee(11, 1, 2, "east", 4, "spruce_stairs", 2, P)
    # étage
    v.boite(9, 5, 10, 9, 8, 10, ACIER)                               # un poteau au milieu de la façade, entre les deux groupes de meurtrières
    v.boite(9, 5, 2, 9, 7, 9, I)
    v.huis(9, 5, 6, "d:porte_atelier", "west")
    for x in range(11, 15):
        v.pose(x, 5, 4, "d:balustrade_fer")
    for z in (2, 3):
        v.pose(10, 5, z, "d:balustrade_fer")
    v.pose(10, 5, 4, "d:balustrade_fer")
    # ouvertures : volets blindés en bas, meurtrières en haut
    for x in (3, 14):
        v.fenetre(x, 2, 13, n=2, volets=True)
    for x in (3, 5, 7, 11, 13, 15):
        v.fenetre(x, 6, 10, h=2)
    for x in (1, 17):
        v.fenetre(x, 6, 4 if x == 1 else 8, axe="z", h=2)
    v.fenetre(17, 2, 4, axe="z", n=2)
    for x in (4, 13):
        v.fenetre(x, 6, 1, h=2)
    v.boitier(12, 2, 14)
    v.alarmes = [(9, 3, 12, "south"), (0, 3, 8, "west"), (18, 3, 8, "east")]
    v.plan, v.plan_interieur = (5, 1, 15, "south"), (8, 2, 8, "south")
    v.etages = [0, 4]
    v.place("coeur", 9, 1, 2, "south")
    for z in (2, 3, 4, 5):
        v.place("rangement", 2, 1, z, "east")
    v.place("etabli", 2, 1, 7, "south")
    v.place("etabli", 2, 1, 10, "east")
    v.place("etagere", 5, 1, 7, "south")
    v.place("etagere", 12, 1, 8, "south")
    v.place("etagere", 14, 1, 8, "south")
    v.place("etagere", 16, 1, 9, "west")
    v.place("etagere", 16, 1, 11, "west")
    for x in (12, 13):
        v.place("rangement", x, 1, 12, "north")
    v.place("rangement", 2, 5, 8, "east")
    v.place("trousse", 8, 5, 2, "south")
    v.place("etabli", 16, 5, 5, "west")
    v.reapparition = (8, 5, 4)
    # décor fixe, en bas
    v.m(16, 1, 6, "refrigerateur", "north")
    v.m(15, 1, 6, "cuisine_evier", "north")
    v.m(14, 1, 6, "cuisine_plaques", "north")
    v.m(13, 1, 6, "cuisine_meuble_bas", "north")
    v.m(14, 3, 6, "cuisine_hotte", "north")
    v.m(11, 1, 6, "plante_pot", "north")
    v.pose(16, 1, 3, "d:table_bistrot[facing=west]")
    v.m(15, 1, 3, "chaise_bois", "east")
    v.m(16, 1, 2, "chaise_bois", "south")
    v.pose(9, 1, 4, "d:tapis_berbere[facing=south]")
    v.m(6, 2, 11, "tableau_liege", "west")
    v.pose(6, 2, 8, "d:extincteur_mural[facing=west]")
    for x, z in ((4, 9), (14, 10), (9, 9), (12, 5), (9, 4)):
        lampe(v, x, 3, z)
    v.pose(4, 3, 4, "d:lampe_urgence")
    v.pose(8, 3, 13, "d:lampe_urgence")
    # en haut : dortoir à gauche, poste de garde à droite
    for x in (2, 4, 6):
        v.m(x, 5, 2, "lit_superpose_bois", "south")
    v.m(4, 5, 6, "tapis_salon", "south")
    v.m(2, 5, 5, "casiers_ecole", "east")
    v.m(2, 5, 6, "casiers_ecole", "east")
    v.m(8, 5, 8, "table_chevet", "west")
    v.m(4, 5, 9, "table_cuisine", "north")
    v.m(6, 5, 9, "chaise_bois", "west")
    v.m(11, 5, 9, "table_tactique", "north")
    v.m(12, 5, 8, "chaise_bureau", "south")
    v.m(14, 5, 9, "pupitre_commande", "north")
    v.pose(16, 5, 9, "d:radio_militaire[facing=west]")
    v.pose(10, 6, 8, "d:carte_murale_tactique[facing=east]")
    v.pose(10, 6, 9, "d:carte_murale_tactique[facing=east]")
    v.m(10, 5, 5, "ratelier_vide", "east")
    for x, z in ((5, 5), (13, 6)):
        lampe(v, x, 7, z)
    # terrasse de tir, toit et abords
    for x in (3, 4, 5, 13, 14, 15):
        v.m(x, 5, 12, "sacs_sable")
    for x in (7, 11):
        v.pose(x, 5, 12, "d:projecteur[facing=south,pose=sol]")
    v.m(13, 9, 3, "cuve_inox")
    v.m(4, 9, 3, "parabole_sol")
    v.m(9, 9, 5, "antenne_mobile")
    v.pose(7, 9, 7, "d:groupe_ventilation[facing=south]")
    for x in (2, 15, 16):
        v.m(x, 1, 14, "sacs_sable")
    return v


MAISONS = {"maison_1": maison_1, "maison_2": maison_2, "maison_3": maison_3}


# ------------------------------------------------------------------------------------------------ dépendances (9 x 9, façade au sud)
def _dependance(nom, mur, sol="d:beton_piste", porte=True):
    v = Batiment(nom, 9, 9, 9, devant=1)
    coque(v, mur, 1, 1, 9, 9, 0, 4, sol, "d:beton_banche")
    toit_plat(v, 1, 1, 9, 9, 4)
    if porte:
        v.huis(5, 1, 9, "d:porte_atelier", "south", "right")
        v.entree(5, 10)
        v.pose(5, 0, 10, ACIER)
        v.boite(4, 4, 10, 6, 4, 10, ACIER + "_slab[type=top]")
        v.boitier(7, 2, 10)
    return v


def garage():
    v = _dependance("garage", "d:tole_grise", porte=False)
    v.boite(3, 0, 9, 7, 0, 9, ACIER)
    v.portail(3, 1, 9, "porte_garage")
    v.entree(5, 10)
    v.boitier(9, 2, 10)
    v.fenetre(1, 3, 4, axe="z", n=3)
    v.fenetre(9, 3, 4, axe="z", n=3)
    v.place("rangement", 2, 1, 2, "south")
    v.place("rangement", 8, 1, 2, "south")
    v.place("etagere", 4, 1, 2, "south")
    v.place("vehicule", 4, 1, 4, "south")
    lampe(v, 3, 3, 6)
    lampe(v, 7, 3, 6)
    v.pose(8, 1, 7, "d:touret_cable[facing=west]")
    v.pose(7, 5, 3, "d:groupe_ventilation[facing=south]")
    return v


def entrepot():
    v = _dependance("entrepot", "d:conteneur_paroi_gris")
    v.fenetre(5, 3, 9)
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
    lampe(v, 5, 3, 4)
    lampe(v, 5, 3, 6)
    v.pose(3, 5, 3, "d:groupe_ventilation[facing=south]")
    v.pose(7, 5, 3, "d:groupe_ventilation[facing=south]")
    return v


def atelier():
    v = _dependance("atelier", "d:beton_banche")
    v.fenetre(2, 3, 9, n=2)
    v.fenetre(7, 3, 9, n=2)
    for x in (3, 6):
        v.place("etabli", x, 1, 2, "south")
    for z in (3, 5):
        v.place("etagere", 2, 1, z, "east")
        v.place("etabli", 8, 1, z, "west")
    for x in (3, 6):
        v.place("etagere", x, 1, 8, "north")
    v.place("rangement", 2, 1, 7, "east")
    v.place("rangement", 8, 1, 7, "west")
    lampe(v, 4, 3, 5)
    lampe(v, 6, 3, 5)
    v.m(6, 5, 3, "cuve_inox")
    v.pose(3, 5, 4, "d:groupe_ventilation[facing=south]")
    return v


def fonderie():
    v = _dependance("fonderie", "stone_bricks", sol=ACIER)
    v.fenetre(3, 3, 9)
    v.fenetre(7, 3, 9)
    for x in (3, 6):
        v.place("four", x, 1, 2, "south")
    for a in (3, 7):                                                 # les deux conduits traversent le toit : on reconnaît la fonderie de loin
        v.boite(a, 3, 2, a, 8, 2, "deepslate_bricks")
    v.place("etagere", 2, 1, 5, "east")
    v.place("etagere", 8, 1, 5, "west")
    v.place("rangement", 2, 1, 7, "east")
    lampe(v, 5, 3, 6)
    return v


DEPENDANCES = {"garage": garage, "entrepot": entrepot, "atelier": atelier, "fonderie": fonderie}


def four(v, q):
    """Un four maçonné de 2 x 2 : foyers allumés devant, ardoise derrière."""
    x0, y, z0 = q["min"]
    for x in (x0, x0 + 1):
        v.boite(x, y, z0, x, y + 1, z0, "deepslate_bricks")
        v.pose(x, y, z0 + 1, "blast_furnace[facing=south,lit=true]")
        v.pose(x, y + 1, z0 + 1, "smooth_stone_slab[type=bottom]")


def modele(nom):
    """Un de nos modèles proposés, posé à la première case de la place."""
    return lambda v, q: v.pose(*q["o"], MOD + nom + "[facing=%s]" % q["face"])


CROIX = {"trousse": [modele("trousse")], "coeur": ["crac:coeur_clan"]}
CHOIX = {1: {"rangement": [modele("rangement_petit"), modele("rangement_moyen")], "etagere": [modele("etagere_petite")], "etabli": ["d:etabli_outils"], **CROIX},
         2: {"rangement": [modele("rangement_moyen"), modele("rangement_grand"), modele("rangement_grand"), modele("rangement_moyen"), modele("coffre_fort_petit"), modele("rangement_petit"), modele("rangement_grand")],
             "etagere": [modele("etagere_moyenne"), modele("etagere_grande")], "etabli": ["d:etabli_outils", "d:etabli_outils"], **CROIX},
         3: {"rangement": [modele("coffre_fort_grand"), modele("coffre_fort_grand"), modele("coffre_fort_moyen"), modele("coffre_fort_petit"), modele("rangement_grand"), modele("rangement_moyen"), modele("rangement_grand")],
             "etagere": [modele("etagere_moyenne"), modele("armoire_securisee_grande"), modele("armoire_securisee_moyenne"), modele("etagere_grande"), modele("etagere_grande")],
             "etabli": ["d:etabli_outils"], **CROIX},
         "garage": {"rangement": [modele("rangement_grand"), modele("rangement_moyen")], "etagere": [modele("etagere_grande")], "vehicule": ["l:vehicules_voiture_civile_1_verte"]},
         "entrepot": {"rangement": [modele("rangement_moyen"), modele("rangement_grand"), modele("rangement_grand"), modele("rangement_petit"), modele("rangement_moyen"), modele("rangement_grand")],
                      "etagere": [modele("etagere_grande"), modele("etagere_grande"), modele("armoire_securisee_grande"), modele("armoire_securisee_moyenne"), modele("etagere_moyenne"), modele("etagere_grande"), modele("etagere_moyenne")]},
         "atelier": {"rangement": [modele("rangement_grand")], "etagere": [modele("etagere_grande"), modele("etagere_moyenne")], "etabli": ["d:etabli_outils"]},
         "fonderie": {"rangement": [modele("rangement_moyen")], "etagere": [modele("etagere_moyenne")], "four": [four]}}


def finir(v):
    """Raccords du jeu, puis le grillage mené jusqu'aux piliers d'acier (à poser sans mise à jour des voisins, sinon il s'arrête au milieu de sa case)."""
    v.raccords()
    import numpy as np
    for y, z, x in np.argwhere(np.isin(v.a, [i for i, n in enumerate(B.NOMS) if n.startswith("heraliz_decors:grillage")])):
        k = {f: True for f, (dx, dz) in {"east": (1, 0), "west": (-1, 0)}.items() if 0 <= x + dx < v.l and B.NOMS[v.a[y, z, x + dx]] == "minecraft:" + ACIER}
        if k:
            v.a[y, z, x] = B.ID(B.avec(B.NOMS[v.a[y, z, x]], **k))
    return v


def batir(nom, meubles=True, montre=True, modele="boitier_peu"):
    """montre : pose aussi boîtier, alarmes, plans et portails (pour les images) ; le fichier du jeu ne les contient pas."""
    v = {**MAISONS, **DEPENDANCES}[nom]()
    if meubles:
        v.meubler(CHOIX[int(nom[-1]) if nom in MAISONS else nom])
    v.boitier_modele = modele
    if montre:
        v.monter()
    return finir(v)


# ------------------------------------------------------------------------------------------------ contours et terrain
COTE, MARGE = 31, 18
AXE = MARGE + COTE // 2                                              # colonne de la porte et du portail
FACADE = MARGE + 14                                                  # ligne de façade des trois maisons
CONTOURS = {"contour_bois": (1, 3), "contour_grillage": (1, 3), "contour_tole": (2, 4), "contour_beton": (2, 4)}        # demi-baie, hauteur


def contour(nom):
    """Contour de 31 x 31 vu comme un bâtiment (repère du terrain), portail au milieu du côté sud."""
    demi, haut = CONTOURS[nom]
    v = Batiment(nom, COTE - 2, haut + 4, COTE - 2, devant=1)        # volume de 31 x 31 tout juste
    n, c, e = COTE - 2, COTE // 2, COTE - 1                          # mur du sud en z = 29 : le boîtier, devant, reste dans le terrain
    a, b = c - demi - 1, c + demi + 1
    for x, z in [(x, z) for x in range(COTE) for z in (0, n)] + [(x, z) for z in range(1, n) for x in (0, e)]:
        pilier = x % 5 == 0 if z in (0, n) else z % 5 == 0 and z < 28
        if z == n and a <= x <= b:
            continue
        if nom == "contour_bois":
            v.boite(x, 1, z, x, 2, z, "spruce_log" if pilier else "spruce_fence")
            v.pose(x, 3, z, "spruce_log" if pilier else "spruce_fence")
        elif nom == "contour_grillage":
            v.pose(x, 1, z, "d:grillage"); v.pose(x, 2, z, "d:grillage"); v.pose(x, 3, z, "d:grillage_haut")
        else:
            v.boite(x, 0, z, x, haut, z, ACIER if pilier else {"contour_tole": "d:conteneur_paroi_gris", "contour_beton": "d:beton_banche"}[nom])
            if nom == "contour_beton":
                v.pose(x, haut + 1, z, "d:barbele[axis=%s]" % ("x" if z in (0, n) else "z"))
    if nom == "contour_bois":
        for x in (a, b):
            v.boite(x, 1, n, x, 3, n, "spruce_fence")
        v.boite(c - 1, 1, n, c + 1, 3, n, "spruce_log")
        v.pose(c, 3, n, "spruce_log[axis=x]")
        v.huis(c, 1, n, "d:porte_grange", "south", "left")
    else:
        h = haut + (2 if nom == "contour_beton" else 1)
        for x in (a, b):
            v.boite(x, 0, n, x, h, n, ACIER)
        if nom == "contour_beton":
            v.boite(a, h, n, b, h, n, ACIER)
            v.boite(a + 1, haut + 1, n, b - 1, haut + 1, n, ACIER)
        for x in (a, b):
            v.pose(x, h + 1, n, "lantern")
        v.boite(a + 1, 0, n, b - 1, 0, n, "d:beton_piste")
        v.portail(a + 1, 1, n, {"contour_grillage": "portail_grillage", "contour_tole": "portail_tole", "contour_beton": "portail_blinde"}[nom])
        v.boitier(b, 2, n + 1)
    v.entree(c, e)
    return v


def terrain_vide():
    """Le terrain libre : une bande de terre le borde, quatre piquets, la place de la pancarte."""
    v = Batiment("terrain_vide", COTE - 2, 5, COTE - 2, devant=1)
    n = COTE - 1
    v.murs(0, 0, 0, n, 0, n, "coarse_dirt")
    for x in (0, n):
        for z in (0, n):
            v.boite(x, 1, z, x, 2, z, "spruce_fence")
    v.boite(COTE // 2 - 2, 0, n, COTE // 2 + 2, 0, n, "gravel")
    v.plan = (COTE // 2 - 1, 1, n - 1, "south")
    v.entree(COTE // 2, n)
    return v


def emplacement(nom):
    """{emplacement: (coin du volume tourné dans le terrain, quarts de tour depuis « façade au sud »)}. Un seul pour une maison, un contour ; deux pour une dépendance."""
    if nom in MAISONS:
        v = MAISONS[nom]()
        return {"": ((COTE // 2 - v.larg // 2 - 1, 0, 14 - v.prof), 0)}
    if nom in DEPENDANCES:                                           # portes face à face sur la cour : gauche vers l'est, droite vers l'ouest
        return {"gauche": ((1, 0, 17), 3), "droite": ((19, 0, 17), 1)}
    return {"": ((0, 0, 0), 0)}


def poser(t, v, nom, lieu=""):
    (x, y, z), q = emplacement(nom)[lieu]
    t.coller(v, MARGE + x, y, MARGE + z, q)


ETATS = {1: ("maison_1", "contour_grillage", {}), 2: ("maison_2", "contour_tole", {"gauche": "garage"}), 3: ("maison_3", "contour_beton", {"gauche": "garage", "droite": "atelier"})}


def terrain(etat, arbres=True, ouvert=False, maison=None, modele="boitier_peu", mur=None):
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
        v = terrain_vide()
        v.pose(*v.plan[:3], MOD + "panneau_terrain[facing=south]")
        poser(t, v, "terrain_vide")
    else:
        nom, c, deps = ETATS[etat]
        c = mur or c
        w = CONTOURS[c][0]
        t.boite(AXE - w, 0, FACADE + 1, AXE + w, 0, b, "gravel")
        if deps:
            t.boite(a + 10, 0, FACADE + 3, b - 10, 0, b - 1, "gravel" if etat == 2 else "d:beton_piste")
        poser(t, maison or batir(nom), nom)
        for lieu, d in deps.items():
            poser(t, batir(d), d, lieu)
        v = contour(c)
        v.boitier_modele, v.ouvert = modele, ouvert
        if v.boitier_en:
            v.monter()
            x, y, z, _ = v.boitier_en
            t.notes["boitier"] = (a + x, y, a + z)
        poser(t, v, c)
    bois = ((4, 5, "epicea"), (10, 10, "pin"), (15, 4, "epicea"), (21, 9, "hetre"), (27, 5, "epicea"), (34, 10, "pin"), (40, 4, "epicea"), (46, 9, "epicea"), (52, 5, "pin"), (60, 8, "epicea"),
            (5, 17, "epicea"), (11, 23, "pin"), (4, 29, "hetre"), (10, 35, "epicea"), (5, 42, "bouleau"), (62, 18, "pin"), (57, 25, "buisson"), (62, 33, "chene"), (13, 30, "arbuste"), (14, 16, "buisson"))
    for k, (x, z, e) in enumerate(bois if arbres else ()):
        AR.arbre(t, x, 1, z, e, 0 if e in ("epicea", "pin") else 1, k % 4)
    return finir(t)
