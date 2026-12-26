"""Port-Margot, le bord de l'eau : quai (module de 16), conteneurs, grue de quai, portique, feu de jetée.

Repère du quai : le bord (l'eau) est au SUD ; la grue de quai se pose sur les deux rails du quai (8 blocs d'écart)."""

from diagonales import cable, poutre, treillis
from registre import batiment
from _maritime import AIR, VEC, OPP, Repere, anneau, canot, garde_ronde, mouiller, rond

JAUNE, OXYDE, OXE = "yellow_terracotta", "d:roche_rouge", "d:roche_rouge_escalier"
FER, TOLE, DALLE = "d:tole_larmee_mur", "d:tole_larmee", "d:tole_larmee_dalle"


def lampadaire(v, x, z, face, y=1, haut=5, allume=True):
    v.pose(x, y, z, "u:lampadaire_pied[facing=%s]" % face)
    for k in range(1, haut - 1):
        v.pose(x, y + k, z, "u:lampadaire_mat[facing=%s]" % face)
    v.pose(x, y + haut - 1, z, "u:lampadaire_tete%s[facing=%s]" % ("_allumee" if allume else "", face))


@batiment("quai_module", "maritime", (16, 7, 14), niveau=1, zones=("port", "tcherno", "gaz"), cave=12, variantes=6,
          note="quai de 16 de long (bord et eau au sud), se répète bout à bout ; rails de grue à z 2 et z 10 ; options : echelle, lampe, vide")
def quai_module(v, alea, o):
    for z in range(0, 13):
        v.boite(0, -12, z, 15, -1, z, "stone")
        v.boite(0, 0, z, 15, 0, z, "smooth_stone" if z == 12 else "polished_deepslate" if z in (2, 10) else "d:beton_piste" if z > 6 else "black_wool")
    v.boite(0, -12, 12, 15, -1, 12, "stone_bricks")                        # mur du quai : pierre, verdie sous la marque des hautes eaux
    v.boite(0, -12, 12, 15, -3, 12, "mossy_stone_bricks")
    v.usure(0, -2, 12, 15, -1, 12, "stone_bricks", "mossy_stone_bricks", 0.35)
    v.usure(0, 0, 0, 15, 0, 6, "black_wool", "green_wool", 0.25)
    for x in range(0, 16):
        for z in range(0, 13):
            v.vide(x, 1, z, x, 4, z)
    for x in (3, 11):
        v.meuble(x, 1, 11, "bitte_amarrage", "south")
    for x in (1, 6, 9):                                                    # pneus de défense
        v.pose(x, -1, 13, "d:cable_pente[facing=north,pente=1x1,suspente=false]")      # noué à l'arête du quai
        v.pose(x, -2, 13, "d:pneu[axis=z]")
        v.pose(x, -3, 13, "d:pneu[axis=z]")
    if o.get("echelle", True):
        for y in range(-6, 1):
            v.pose(14, y, 13, "d:echelle_jaune[facing=south]")
        v.pose(14, 0, 12, "magenta_concrete")
        v.pose(13, 0, 12, "magenta_concrete")
    if o.get("lampe", True):
        lampadaire(v, 8, 4, "south", 1, 5, alea.random() < 0.6)
    if not o.get("vide"):
        k = int(alea.integers(0, 6))
        if k == 0:
            v.meuble(4, 1, 8, "casier_peche", "south"); v.meuble(5, 1, 8, "casier_peche", "south"); v.meuble(5, 2, 8, "casier_peche", "south"); v.meuble(1, 1, 8, "filet_peche", "south")
            v.conteneur(12, 1, 8, "t2_caisse_peche", "south")
        elif k == 1:
            v.boite(4, 1, 6, 5, 2, 7, "orange_wool"); v.pose(4, 3, 6, "orange_wool"); v.pose(6, 1, 7, "terracotta")
            v.conteneur(12, 1, 6, "t1_palette_cartons", "south")
        elif k == 2:
            v.meuble(4, 1, 7, "touret_cable", "south"); v.meuble(11, 1, 7, "touret_cable", "east"); v.meuble(12, 1, 8, "tas_fer", taille="moyen")
        elif k == 3:
            v.meuble(3, 1, 7, "caisse_materiel_polaire", "south"); v.conteneur(5, 1, 7, "t1_jerricans", "south"); v.conteneur(12, 1, 6, "t2_glaciere", "south")
        elif k == 4:
            v.meuble(10, 1, 6, "barrage_routier", "south"); v.meuble(12, 1, 6, "barrage_routier", "south"); v.pose(5, 1, 7, "d:gravats[taille=petit]")
    v.notes["sol"] = "eau"                                                 # massif complet : rien à aplanir, sinon le terrain relevé cache le mur, les pneus et l'échelle
    v.entree(8, 0, "north")
    mouiller(v, -3)


# ------------------------------------------------------------------ conteneurs maritimes
def caisson(v, x, y, z, axe, couleur, long=10, ouvert=0, sens=1, epave=False):
    """Conteneur de 4 x 4 x long posé en (x, y, z) (coin nord-ouest, bas) ; ouvert : 0 fermé, 1 un battant, 2 les deux ; sens : bout des portes (+1 est ou sud, -1 ouest ou nord).
    Renvoie les cases du plancher intérieur."""
    P, D = "d:conteneur_paroi_" + couleur, "d:conteneur_porte_" + couleur
    def q(i, j, k):                                                        # i en long, j en large, k en haut
        return (x + i, y + k, z + j) if axe == "x" else (x + j, y + k, z + i)
    lat = ("north", "south") if axe == "x" else ("west", "east")
    bout = ("west", "east") if axe == "x" else ("north", "south")
    for i in range(long):
        for j in range(4):
            for k in range(4):
                m = i in (0, long - 1) or j in (0, 3) or k in (0, 3)
                f = lat[0] if j == 0 else lat[1] if j == 3 else bout[0] if i == 0 else bout[1] if i == long - 1 else lat[0]
                e = (AIR if ouvert else "") if not m else "spruce_planks" if k == 0 and 0 < j < 3 and 0 < i < long - 1 else "%s[facing=%s]" % (P, f)
                v.pose(*q(i, j, k), e)
    b, f = (long - 1, bout[1]) if sens > 0 else (0, bout[0])
    for j in range(4):
        for k in range(4):
            v.pose(*q(b, j, k), "%s[facing=%s]" % (D, f))
    if ouvert:
        for j in ((1, 2) if ouvert == 2 else (1,)):
            v.pose(*q(b, j, 1), AIR)
            v.pose(*q(b, j, 2), AIR)
        for j, g in (((0, 0), (3, 1)) if ouvert == 2 else ((0, 0),)):      # battants rabattus vers l'extérieur
            for i in (1, 2):
                for k in range(0, 3):
                    p = q(b + i * sens, j, k)
                    if v.dedans(*p) and v.lire(*p) == 0:
                        v.pose(*p, "%s[facing=%s]" % (D, lat[g]))
        p = q(b, 1, 0)
        v.pose(*p, "spruce_planks")
        v.pose(*q(b, 2, 0), "spruce_planks")
    return [q(i, j, 1) for i in range(1, long - 1) for j in (1, 2)]


COULEURS = ["rouge", "bleu", "gris", "blanc", "vert", "rouge", "bleu"]


@batiment("conteneurs_pile", "maritime", (32, 14, 32), niveau=2, zones=("port", "gaz"), cave=10, variantes=5,
          note="parc à conteneurs (deux terre-pleins sur deux) : trois rangées, jusqu'à trois de haut, deux ouverts avec butin, un tombé de travers")
def conteneurs_pile(v, alea, o):
    _dalle(v, 32, 32)
    v.boite(2, 0, 2, 29, 0, 29, "d:beton_piste")
    v.usure(2, 0, 2, 29, 0, 29, "d:beton_piste", "smooth_stone", 0.2)
    tirage = [COULEURS[i] for i in alea.permutation(len(COULEURS))] * 3    # jamais trois de suite de la même couleur
    c = lambda: tirage.pop()  # noqa: E731
    L, X, Z = 10, 2, 3
    # rangée nord : deux files, jusqu'à trois de haut ; milieu : une pile et un conteneur ouvert ; sud : un ouvert, un en travers, un tombé de la grue
    for i, h in enumerate((3, int(alea.integers(1, 3)))):
        for k in range(h):
            caisson(v, X + 1 + i * 14, 1 + 4 * k, Z + 1, "x", c(), L)
    for k in range(2):
        caisson(v, X + 1, 1 + 4 * k, Z + 9, "x", c(), L)
    caisson(v, X + 15, 1, Z + 9, "x", c(), L, 2, 1)
    caisson(v, X + 3, 1, Z + 18, "x", c(), L, 1, -1)
    caisson(v, X + 17, 1, Z + 17, "z", c(), 8, 0)
    caisson(v, X + 12, 5, Z + 16, "x", c(), L)
    for y in range(1, 5):                                                  # une échelle pour monter sur les toits
        if v.libre(X + 14, y, Z + 11):
            v.pose(X + 14, y, Z + 11, "d:echelle_jaune[facing=west]")
    C = lambda x, y, z, n, f: v.conteneur(X + x, y, Z + z, n, f)  # noqa: E731
    C(16, 2, 11, "t4_caisses_militaires_renversees", "south"); C(18, 2, 10, "t3_caisse_douane", "south"); C(20, 2, 11, "t3_cartons_eventres", "north"); C(22, 2, 10, "t1_cartons_ecrases", "south")
    C(11, 2, 19, "t2_bac_rangement", "west"); C(11, 2, 20, "t3_caisse_cartouches", "west"); C(8, 2, 20, "t2_sac_randonnee", "north"); C(26, 1, 20, "t1_fut_brule", "west")
    v.meuble(X + 6, 2, Z + 19, "lit_camp_militaire", "west"); v.pose(X + 24, 1, Z + 21, "d:gravats[taille=petit]"); v.meuble(X + 26, 1, Z + 4, "touret_cable", "west")
    v.notes["sol"] = ""
    v.entree(28, 31, "south"); v.entree(0, 11, "west", principale=False)


# ------------------------------------------------------------------ grues
@batiment("grue_quai", "maritime", (13, 38, 36), niveau=2, zones=("port",), cave=0, variantes=1, unique=False,
          note="grue de quai à flèche, sur portique (pieds sur les rails du quai, à z 2 et z 10) ; la flèche passe au-dessus de l'eau, au sud")
def grue_quai(v, alea, o):
    X0, X1, Z0, Z1 = 2, 10, 2, 10
    for x in (X0, X1):                                                     # quatre pieds, bogies sur les rails
        for z in (Z0, Z1):
            v.boite(x, 2, z, x, 9, z, OXYDE)
            for a in (-1, 0, 1):
                v.pose(x + a, 1, z, "d:tole_larmee")
            for f, (dx, dz) in VEC.items():
                p = (x + dx, 9, z + dz)
                if X0 <= p[0] <= X1 and Z0 <= p[2] <= Z1:
                    v.pose(*p, "%s[facing=%s,half=top]" % (OXE, OPP[f]))
    for y in (10,):                                                        # tablier du portique
        v.boite(X0 - 1, y, Z0 - 1, X1 + 1, y, Z1 + 1, TOLE)
        v.murs(X0, y, Z0, X1, y, Z1, OXYDE)
    R = Repere(v, 0, 0, 0)
    R.tour(X0 - 1, Z0 - 1, X1 + 1, Z1 + 1, 11)
    for x, z, s in ((X0, 6, 1), (X1, 6, 1)):                               # entretoises
        v.boite(x, 6, Z0 + 1, x, 6, Z1 - 1, FER)
    # accès : échelle le long du pied nord-ouest
    for y in range(1, 11):
        v.pose(X0 + 1, y, Z0, "d:echelle_jaune[facing=east]")
    # couronne et tourelle
    for x, z in rond(6, 6, 2.4):
        v.pose(x, 11, z, "polished_deepslate")
    v.boite(3, 12, 1, 9, 12, 10, TOLE)
    v.boite(3, 13, 1, 9, 16, 6, OXYDE); v.vide(4, 13, 2, 8, 15, 5)          # chambre des treuils
    v.boite(3, 17, 1, 9, 17, 6, DALLE)
    for x in (4, 6, 8):
        v.pose(x, 14, 1, "iron_bars")
    v.pose(3, 14, 4, "d:verriere"); v.pose(9, 14, 4, "d:verriere")
    v.porte(6, 13, 6, "d:porte_atelier", "south")
    # cabine du grutier : vitrée, en avant à droite
    v.boite(8, 13, 8, 10, 16, 10, "d:verriere"); v.vide(9, 13, 9, 9, 15, 9)
    v.boite(8, 12, 8, 10, 12, 10, TOLE); v.boite(8, 16, 8, 10, 16, 10, TOLE)
    v.porte(9, 13, 8, "d:porte_phare", "north")
    # échelle du tablier à la tourelle
    v.pose(2, 11, 8, AIR); v.pose(2, 12, 8, TOLE)
    for y in (11, 12):
        v.pose(3, y, 11, "d:echelle_jaune[facing=south]")
    v.pose(3, 11, 10, OXYDE)
    R.rambarde({(3, 13, 7): "w", (3, 13, 8): "w", (3, 13, 9): "w", (4, 13, 10): "s", (5, 13, 10): "s", (7, 13, 10): "s", (7, 13, 9): "e"})
    # chevalet et flèche
    for x in (5, 6, 7):
        treillis(v, x, 13, 11, "south", "1x1", 20, "rouille", True)
    for x in (5, 7):
        v.boite(x, 18, 3, x, 26, 3, OXYDE)
        for k in range(0, 5):
            v.pose(x, 18 + k, 8 - k, "%s[facing=north]" % OXE)
    v.boite(5, 26, 3, 7, 26, 3, OXYDE)
    for x in (5, 7):                                                        # tirants : du haut du chevalet à la flèche, à la même hauteur
        cable(v, x, 26, 4, "south", "plate", 20)
    v.boite(5, 33, 31, 7, 33, 31, OXYDE); v.pose(6, 32, 31, "d:tole_larmee_dalle[type=top]")
    # câbles : du chevalet à la flèche (haubans verticaux), palan et charge
    for y in range(17, 32):
        v.pose(6, y, 31, "chain")
    v.pose(6, 16, 31, "d:crochet_grue")
    v.boite(5, 12, 30, 7, 14, 32, "orange_wool"); v.pose(6, 15, 31, "chain")
    v.pose(6, 27, 3, FER); v.pose(6, 28, 3, "d:lampe_mineur[facing=south,pose=sol]")
    # contrepoids
    v.boite(4, 13, 0, 8, 15, 0, "d:beton_banche")
    # dedans
    v.meuble(4, 13, 2, "treuil_cable", "south"); v.meuble(6, 13, 2, "treuil_cable", "south"); v.meuble(8, 13, 3, "armoire_electrique", "west")
    v.conteneur(4, 13, 5, "t2_caisse_outils", "north"); v.conteneur(8, 13, 5, "t3_caisse_cartouches", "north")
    v.conteneur(10, 11, 3, "t2_sac_randonnee", "west")
    v.notes["sol"] = "eau"
    v.entree(3, 0, "north")


@batiment("portique_conteneurs", "maritime", (32, 24, 32), niveau=2, zones=("port",), cave=0, variantes=1, note="portique jaune au-dessus d'un parc (mêmes x, z que conteneurs_pile, option chevauche) ; échelle et passerelle")
def portique_conteneurs(v, alea, o):
    G, S = JAUNE, "d:tole_larmee"
    XA, XB = 1, 29
    for z in (4, 27):                                                      # deux palées de deux pieds
        for x in (XA, XB):
            v.boite(x, 1, z, x + 1, 1, z, S)
            v.boite(x, 2, z, x + 1, 2, z, "magenta_concrete")
            v.boite(x, 3, z, x + 1, 16, z, G)
        v.boite(XA, 17, z, XB + 1, 18, z, G)
        poutre(v, XA + 2, 13, z, "east", "1x1", 4, "jaune"); poutre(v, XB - 1, 13, z, "west", "1x1", 4, "jaune")   # jambes de force
    for x in (11, 19):                                                     # poutres principales, nord-sud, passerelles dehors
        v.boite(x, 19, 0, x, 20, 31, G)
    for x in (10, 20):
        v.boite(x, 19, 0, x, 19, 31, "d:tole_larmee_dalle[type=top]")
    for z in (0, 31):
        v.boite(11, 20, z, 19, 20, z, G)
    R = Repere(v, 0, 0, 0)
    R.rambarde({(10, 20, z): "w" for z in range(0, 32)}); R.rambarde({(20, 20, z): "e" for z in range(0, 32)})
    z = 14                                                                 # chariot, cabine, palonnier, un conteneur accroché
    v.boite(11, 21, z - 2, 19, 21, z + 2, S)
    v.boite(13, 22, z - 1, 17, 22, z + 1, "d:carlingue_grise")
    v.boite(16, 16, z - 5, 18, 19, z - 3, "d:verriere"); v.boite(17, 17, z - 4, 17, 18, z - 4, ""); v.boite(16, 16, z - 5, 18, 16, z - 3, S); v.boite(16, 19, z - 5, 18, 19, z - 3, S)
    for x in (13, 17):
        for zz in (z - 1, z + 1):
            v.boite(x, 14, zz, x, 20, zz, "chain")
    v.boite(12, 13, z - 1, 18, 13, z + 1, "d:tole_larmee_dalle")
    caisson(v, 10, 9, z - 2, "x", "blanc", 10)
    for y in range(1, 19):                                                 # échelle le long d'un pied, palier, passerelle
        v.pose(XA + 2, y, 4, "d:echelle_jaune[facing=east]")
    v.boite(XA + 2, 18, 5, 9, 18, 5, S)
    R.rambarde({(x, 19, 5): "s" for x in range(XA + 2, 10)})
    v.notes["sol"] = "pilotis"
    v.entree(4, 2, "north")


@batiment("feu_jetee", "maritime", (9, 17, 9), niveau=1, zones=("port", "tcherno"), cave=8, variantes=2, note="petit feu de bout de jetée, rouge ou vert selon o['couleur']")
def feu_jetee(v, alea, o):
    c = {"vert": "lime_wool", "rouge": "purple_concrete"}[o.get("couleur", "rouge")]
    for y in range(-8, 1):
        for x, z in rond(4, 4, 4.3):
            v.pose(x, y, z, "smooth_stone" if y == 0 else "stone_bricks")
    for y in range(1, 11):
        r = 2.4 if y < 4 else 2.0 if y < 11 else 1.5
        for x, z in rond(4, 4, r):
            v.pose(x, y, z, ("stone_bricks" if y == 1 else c if 2 <= y <= 8 else "d:enduit_blanc") if (x, z) in anneau(4, 4, r) else AIR)
    for x, z in rond(4, 4, 3.2):
        v.pose(x, 10, z, "smooth_stone")
    garde_ronde(v, rond(4, 4, 3.2), 11)
    for x, z in anneau(4, 4, 1.5):
        v.boite(x, 11, z, x, 12, z, "d:verriere")
        v.pose(x, 13, z, "polished_deepslate")
    v.vide(4, 11, 4, 4, 12, 4)
    v.pose(4, 11, 4, "d:feu_phare")
    v.pose(4, 13, 4, "polished_deepslate"); v.pose(4, 14, 4, "polished_deepslate_slab"); v.pose(4, 15, 4, "lightning_rod[facing=up]")
    v.porte(4, 1, 6, "d:porte_phare", "south")
    for y in range(1, 11):
        v.pose(4, y, 3, "d:echelle_jaune[facing=south]")
    v.pose(4, 3, 6, c)
    v.conteneur(5, 1, 4, "t2_caisse_outils", "west")
    v.entree(4, 8, "south"); v.notes["sol"] = "eau"
    mouiller(v, -3)


@batiment("jetee_module", "maritime", (16, 6, 13), niveau=1, zones=("port", "tcherno"), cave=14, variantes=4, note="jetée de 16 de long, eau des deux côtés ; parapet au nord, enrochements au pied, bittes au sud ; se répète bout à bout (se termine par feu_jetee)")
def jetee_module(v, alea, o):
    for y in range(-14, 1):                                                # fruit du mur : plus large en bas
        e = 0 if y > -4 else 1 if y > -9 else 2
        v.boite(0, y, 3 - e, 15, y, 9 + e, "stone" if y < 0 else "smooth_stone")
        for z in (3 - e, 9 + e):
            v.boite(0, y, z, 15, y, z, "stone_bricks" if y > -3 else "mossy_stone_bricks")
    v.usure(0, -2, 3, 15, 0, 9, "stone_bricks", "mossy_stone_bricks", 0.3)
    v.boite(0, 0, 5, 15, 0, 7, "cobblestone")
    v.boite(0, 1, 3, 15, 1, 3, "stone_bricks")
    v.boite(0, 2, 3, 15, 2, 3, "stone_brick_slab")
    v.boite(0, 1, 4, 15, 1, 4, "stone_brick_slab")                         # banquette derrière le parapet
    v.vide(0, 1, 5, 15, 4, 9); v.vide(0, 2, 4, 15, 4, 4)
    for x in range(0, 16):                                                 # enrochements
        for z, h in ((2, -3), (1, -4), (0, -6)):
            if alea.random() < 0.75:
                hh = h - int(alea.integers(0, 3))
                v.boite(x, -14, z, x, hh, z, "cobblestone" if alea.random() < 0.6 else "stone")
        if alea.random() < 0.4:
            v.boite(x, -14, 10, x, -5 - int(alea.integers(0, 4)), 10, "cobblestone")
    v.meuble(4, 1, 9, "bitte_amarrage", "south"); v.meuble(12, 1, 9, "bitte_amarrage", "south")
    k = int(alea.integers(0, 4))
    if k == 0:
        v.meuble(8, 1, 8, "casier_peche", "south"); v.meuble(9, 1, 8, "casier_peche", "south"); v.conteneur(6, 1, 8, "t2_caisse_peche", "south")
    elif k == 1:
        v.meuble(7, 1, 5, "banc_parc", "south")
    if o.get("lampe", True):
        lampadaire(v, 2, 5, "south", 1, 5, alea.random() < 0.5)
    for y in range(-6, 1):
        v.pose(14, y, 10, "d:echelle_jaune[facing=south]")
    v.notes["sol"] = "eau"
    v.entree(0, 6, "west")
    mouiller(v, -3)


def _dalle(v, l, p, cave=10):
    """Terre-plein : massif de pierre, murs de quai sur les bords, asphalte dessus."""
    v.boite(0, -cave, 0, l - 1, -1, p - 1, "stone")
    v.murs(0, -cave, 0, l - 1, -1, p - 1, "stone_bricks")
    v.boite(0, 0, 0, l - 1, 0, p - 1, "black_wool")
    v.usure(0, 0, 0, l - 1, 0, p - 1, "black_wool", "green_wool", 0.22)


@batiment("terre_plein", "maritime", (16, 6, 16), niveau=1, zones=("port", "gaz"), cave=10, variantes=8, note="cour de port en asphalte et dalles de béton, 16 x 16, plate, se répète ; petit encombrement (options : vide)")
def terre_plein(v, alea, o):
    _dalle(v, 16, 16)
    if o.get("vide"):
        if o.get("sol") == "eau":                                          # au bout du quai : le mur descend dans la mer, couronné de pierre à l'ouest et au sud
            v.boite(0, 0, 0, 0, 0, 15, "smooth_stone"); v.boite(0, 0, 15, 15, 0, 15, "smooth_stone")
        v.notes["sol"] = o.get("sol", ""); v.entree(8, 15); return
    k = int(alea.integers(0, 8))
    if k == 0:
        for z in range(2, 14, 4):                                          # places de stationnement
            v.boite(2, 0, z, 6, 0, z, "d:marquage_blanc")
    elif k == 1:
        v.boite(5, 1, 5, 7, 2, 7, "orange_wool"); v.pose(6, 3, 6, "orange_wool"); v.pose(8, 1, 6, "terracotta"); v.conteneur(9, 1, 9, "t2_cartons", "south")
    elif k == 2:
        v.meuble(4, 1, 10, "touret_cable", "south"); v.meuble(5, 1, 12, "touret_cable", "east"); v.meuble(10, 1, 4, "tas_fer", taille="grand"); v.conteneur(11, 1, 6, "t1_jerricans", "south")
    elif k == 3:
        v.conteneur(12, 1, 3, "t1_palette_cartons", "south"); v.boite(12, 1, 5, 13, 1, 6, "iron_block"); v.pose(12, 2, 5, "iron_block")
    elif k == 4:
        v.conteneur(4, 1, 4, "t1_benne", "south"); v.pose(6, 1, 5, "d:gravats[taille=petit]")
    lampadaire(v, 14, 1, "west", 1, 5, alea.random() < 0.5) if k % 2 else None
    v.notes["sol"] = ""
    v.entree(8, 15)


@batiment("darse_pecheurs", "maritime", (32, 8, 76), niveau=1, zones=("port",), cave=12, unique=True, variantes=1,
          note="darse des pêcheurs, eau au nord : chenal dragué, quais de pierre à l'ouest et à l'est, pontons de bois flottants avec leurs barques, au sud la cale de l'atelier naval (x 9 à 18), à l'ouest celle de la remise à bateaux (z 56 à 62)")
def darse_pecheurs(v, alea, o):
    M, K = v.meuble, v.conteneur
    eau = -3
    for z in range(0, 76):                                                  # bassin et chenal : fond de sable en cuvette, l'eau est posée (le terrain ici est presque à fleur)
        x0, x1 = (3, 28) if z >= 35 else (3, 31) if z >= 21 else (7, 24)
        for x in range(x0, x1 + 1):
            b = min(x - x0, x1 - x)
            f = -9 if b > 3 else -8 if b > 1 else -7
            if z > 68:
                f = max(f, -9 + (z - 68) // 2)
            v.boite(x, -10, z, x, f, z, "sand")
            v.boite(x, f + 1, z, x, eau, z, "water")
            v.vide(x, eau + 1, z, x, 3, z)
    # quais de pierre
    def quai(x0, x1, z0, z1, bord):
        v.boite(x0, -12, z0, x1, -1, z1, "stone_bricks"); v.boite(x0, -12, z0, x1, -4, z1, "mossy_stone_bricks"); v.boite(x0, 0, z0, x1, 0, z1, "cobblestone")
        v.usure(x0, -3, z0, x1, -1, z1, "stone_bricks", "mossy_stone_bricks", 0.35)
        v.boite(bord, 0, z0, bord, 0, z1, "smooth_stone"); v.vide(x0, 1, z0, x1, 4, z1)
    quai(0, 2, 21, 75, 2); quai(29, 31, 35, 75, 29)
    v.boite(3, -12, 73, 8, 0, 75, "stone_bricks"); v.boite(19, -12, 73, 28, 0, 75, "stone_bricks"); v.boite(3, 0, 73, 8, 0, 75, "cobblestone"); v.boite(19, 0, 73, 28, 0, 75, "cobblestone"); v.vide(3, 1, 73, 28, 4, 75)
    for x in list(range(3, 9)) + list(range(19, 29)):
        v.pose(x, 0, 73, "smooth_stone")
    for z in range(73, 76):                                                 # la cale descend sous l'eau, rails dans l'axe
        y = -4 - (75 - z) // 2
        for x in range(9, 19):
            v.boite(x, -10, z, x, y, z, "d:beton_banche" if x not in (11, 16) else "polished_deepslate"); v.boite(x, y + 1, z, x, eau, z, "water")
    for x, y in ((0, -3), (1, -3), (2, -4)):                                # la cale de la remise traverse le quai ouest
        for z in range(56, 63):
            v.vide(x, y + 1, z, x, 4, z); v.pose(x, y, z, "cobblestone")
            if y < eau:
                v.pose(x, eau, z, "water")
            elif z in (58, 60):
                v.pose(x, y + 1, z, "polished_deepslate_slab")
    # pontons flottants : une allée depuis le quai ouest, trois doigts vers le nord, un vers le sud
    P = "spruce_slab[type=bottom]"
    def bois(x0, z0, x1, z1):
        v.boite(x0, eau + 1, z0, x1, eau + 1, z1, P)
    bois(3, 46, 25, 47)
    for x in (9, 16, 23):
        bois(x, 35 if x != 23 else 39, x + 1, 45)
    bois(12, 48, 13, 57)
    for x, z in ((3, 45), (8, 48), (11, 45), (18, 45), (25, 45), (25, 48), (9, 34), (16, 34), (23, 38), (12, 58), (18, 48)):   # pieux
        v.boite(x, -10, z, x, 0, z, "stripped_dark_oak_log[axis=y]") if v.nom_de(x, eau + 1, z) in ("", "minecraft:air") else None
    for k, x in enumerate((3, 4)):                                          # marches du quai au ponton
        v.pose(x, -k, 46, "spruce_stairs[facing=west]"); v.pose(x, -k, 47, "spruce_stairs[facing=west]")
        for y in range(eau + 1, -k):
            v.pose(x, y, 46, "spruce_planks"); v.pose(x, y, 47, "spruce_planks")
    # barques
    for x, z, n, c in ((12, 36, 6, "spruce"), (19, 37, 6, "acacia"), (7, 38, 5, "dark_oak"), (10, 50, 6, "spruce")):
        canot(v, x, eau + 1, z, n, "z", c, None if n == 6 else "d:bache_kaki_dalle")
    # sur les quais
    for x, z, f in ((1, 26, "east"), (1, 38, "east"), (1, 54, "east"), (1, 66, "east"), (30, 40, "west"), (30, 52, "west"), (30, 64, "west")):
        M(x, 1, z, "bitte_amarrage", f)
    M(0, 1, 42, "casier_peche", "east"); M(0, 1, 43, "casier_peche", "east"); M(0, 2, 42, "casier_peche", "east"); M(0, 1, 69, "filet_peche", "east"); M(31, 1, 46, "filet_peche", "west"); M(31, 1, 58, "casier_peche", "west"); M(31, 1, 59, "casier_peche", "west"); M(30, 1, 74, "touret_cable", "west")
    M(22, 1, 75, "banc_parc", "north");
    K(0, 1, 49, "t2_caisse_peche", "east"); K(31, 1, 70, "t2_casier_peche", "west"); K(17, -1, 36, "t2_glaciere", "south") if v.libre(17, -1, 36) else None
    lampadaire(v, 0, 32, "east", 1, 5, True); lampadaire(v, 0, 52, "east", 1, 5, False); lampadaire(v, 31, 50, "west", 1, 5, True); lampadaire(v, 25, 75, "north", 1, 5, True)
    for y in range(-7, 1):
        v.pose(3, y, 65, "d:echelle_jaune[facing=east]"); v.pose(28, y, 56, "d:echelle_jaune[facing=west]")
    v.boite(3, 1, 65, 3, 2, 65, AIR)
    # balises du chenal
    for x, z in ((6, 4), (25, 12)):
        M(x, eau + 1, z, "bouee_cardinale", "north")
    v.notes["sol"] = "eau"
    v.entree(1, 75, "south"); v.entree(30, 75, "south", principale=False); v.entree(0, 40, "west", principale=False)
    mouiller(v, eau)
