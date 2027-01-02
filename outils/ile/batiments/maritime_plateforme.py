"""La plateforme pétrolière (y = 0 : pont principal, à poser à y 80 ; dernier bloc d'eau à y -18, fond vers y -44).

Trois ponts : le pont bas (salle des pompes, groupes, têtes de puits, module blindé = salle à carte rouge), le pont principal (quartier de vie à l'ouest derrière un mur
pare-feu, procédé, atelier), le pont supérieur (tiges, bacs à boue, plancher de forage et derrick). Hélisurface sur le toit du quartier de vie, torchère à l'est.
Histoire : le séparateur nord a explosé (pont crevé, tôles noircies), la grue sud s'est couchée sur l'atelier, l'équipage est parti avec une chaloupe sur deux ; l'armée a
installé un module blindé au pont bas, puis plus personne n'a répondu.
On arrive par l'accostage au sud (échelle et escalier) ou par l'échelle de la pile nord-est."""
import math

from diagonales import cable, poutre, treillis
from registre import batiment
from _maritime import AIR, VEC, Repere, combles, mouiller, rond
from _lumiere import eclairer as completer
from _maritime_meubles import eclairer, ranger
from _salles import porte_a_carte, salle

JAUNE, SOMBRE, PONT, CAILL, TOLE, FER = "yellow_terracotta", "smooth_red_sandstone", "light_blue_wool", "obsidian", "d:tole_larmee", "d:tole_larmee_mur"
BLANC, GRIS, ROUGE, ORANGE = "d:panneau_polaire_blanc", "d:panneau_polaire_gris", "d:panneau_polaire_rouge", "cut_red_sandstone"
TA, TR = "d:treillis_acier", "d:treillis_rouge"
MARCHE, DALLE = "d:tole_larmee_escalier", "d:tole_larmee_dalle"
BRULE, SUIE = "d:panneau_carlingue_brule", "smooth_basalt"
TG, TJ = "d:gros_tuyau_gris", "d:gros_tuyau_jaune"
EAU, FOND = -18, -44
X0, X1, Z0, Z1 = 13, 73, 14, 59                                         # pont principal
U0, U1, W0, W1 = 19, 70, 17, 56                                         # pont bas
B, H, P, SOMMET = -8, 10, 15, 53                                        # planchers : pont bas, pont supérieur, plancher de forage ; haut du derrick
JX, JZ = (24, 65), (22, 51)                                             # axes des piles
CX, CZ = 50, 34                                                         # axe du puits
QX0, QX1, QZ0, QZ1 = 17, 34, 18, 55                                     # quartier de vie


def rect(a, b, c, d):
    return {(x, z) for x in range(a, c + 1) for z in range(b, d + 1)}


def bord_pont(v, cases, y, sauf=()):
    """Garde-corps sur le bord d'un ensemble de cases ; sauf : cases laissées ouvertes."""
    for x, z in cases:
        q = [f for f, (a, b) in VEC.items() if (x + a, z + b) not in cases]
        if q and (x, z) not in sauf and v.libre(x, y, z):
            v.pose(x, y, z, "d:garde_corps[%s]" % ",".join("%s=true" % f for f in q))


def ballon(v, x0, x1, y, z, r, e, sol=0, bague=None):
    """Ballon horizontal d'ouest en est, axe à (y, z), fonds bombés, posé sur deux selles."""
    for x in range(x0, x1 + 1):
        k = min(x - x0, x1 - x)
        for a, b in rond(y, z, r if k else r - 1.0):
            v.pose(x, a, b, bague if bague and k in (1, 5) else e)
    for x in (x0 + 2, x1 - 2):
        for b in range(z - int(r) + 1, z + int(r)):
            for q in range(sol + 1, y):
                if v.libre(x, q, b):
                    v.pose(x, q, b, SOMBRE)


def colonne(v, x, z, y0, y1, r, e, bague=None, pas=5):
    """Ballon vertical à dôme, cerclé."""
    for y in range(y0, y1 + 1):
        for a, b in rond(x, z, r if y < y1 else max(0.6, r - 1)):
            v.pose(a, y, b, bague if bague and (y - y0) % pas == pas - 1 else e)


# ------------------------------------------------------------------------------------------------ structure
def piles(v):
    for cx in JX:
        for cz in JZ:
            for y in range(-46, 0):
                for x, z in rond(cx, cz, 2.4):
                    v.pose(x, y, z, JAUNE if y >= -17 else SUIE if y >= -22 else "deepslate")
            for y in (-1, B - 1, -17):
                for x, z in rond(cx, cz, 3.3) - rond(cx, cz, 2.4):
                    v.pose(x, y, z, SOMBRE if y > -17 else JAUNE)

    def face(axe, c, a0, a1):
        def p(a, y, e):
            v.pose(*((a, y, c) if axe == "x" else (c, y, a)), e)
        for a in range(a0, a1 + 1):
            p(a, -16, JAUNE); p(a, B - 1, SOMBRE); p(a, -21, "deepslate")
        plus, moins = ("east", "west") if axe == "x" else ("south", "north")
        q = lambda a, y: (a, y, c) if axe == "x" else (c, y, a)  # noqa: E731
        for k in range((a1 - a0 + 1) // 6):                                 # contreventements en W au-dessus de l'eau : six cases d'avance, six de haut
            poutre(v, *q(a0 + 6 * k + (0 if k % 2 == 0 else 5), -15), plus if k % 2 == 0 else moins, "1x1", 6, "jaune")
        m = (a0 + a1 + 1) // 2                                              # sous l'eau : deux grands jambages par étage
        for haut in range(-22, -44, -(m - a0)):
            if haut - (m - a0) + 1 >= -46:
                poutre(v, *q(m, haut - (m - a0) + 1), plus, "1x1", m - a0, "rouille"); poutre(v, *q(m - 1, haut - (m - a0) + 1), moins, "1x1", m - a0, "rouille")
    for c in JZ:
        face("x", c, JX[0] + 3, JX[1] - 3)
    for c in JX:
        face("z", c, JZ[0] + 3, JZ[1] - 3)
    for x in (CX - 3, CX, CX + 3):                                          # conducteurs du forage, tenus par un cadre
        for z in (CZ - 3, CZ + 3):
            v.boite(x, -46, z, x, B - 1, z, "polished_basalt")
    v.murs(CX - 4, -14, CZ - 4, CX + 4, -14, CZ + 4, JAUNE)
    v.boite(JX[0] + 3, -14, CZ, CX - 5, -14, CZ, JAUNE); v.boite(CX + 5, -14, CZ, JX[1] - 3, -14, CZ, JAUNE)


def ponts(v):
    v.boite(U0, B + 1, W0, U1, -1, W1, AIR)
    v.boite(U0, B, W0, U1, B, W1, CAILL); v.murs(U0, B, W0, U1, B, W1, TOLE)
    for z in range(W0, W1 + 1, 13):
        v.boite(U0, B - 1, z, U1, B - 1, z, SOMBRE)
    for x in range(U0, U1 + 1, 17):
        v.boite(x, B - 1, W0, x, B - 1, W1, SOMBRE)
    v.boite(X0, 0, Z0, X1, 0, Z1, PONT); v.murs(X0, 0, Z0, X1, 0, Z1, TOLE)
    for z in range(Z0, Z1 + 1, 9):
        v.boite(X0, -1, z, X1, -1, z, SOMBRE)
    for x in (X0, 28, 43, 58, X1):
        v.boite(x, -1, Z0, x, -1, Z1, SOMBRE)
    for y in (B, 0):                                                        # puits central
        v.boite(CX - 2, y, CZ - 2, CX + 2, y, CZ + 2, AIR)
    # pont supérieur : allée le long du pare-feu, bacs au nord, tiges au sud ; poutres et poteaux
    for a, b, c, d in ((38, 14, 41, 59), (42, 14, 72, 24), (42, 43, 56, 59)):
        v.boite(a, H, b, c, H, d, PONT)
        for x in range(a, c + 1):
            for z in range(b, d + 1):
                if x % 7 == 0 or z in (b, d):
                    v.pose(x, H - 1, z, DALLE + "[type=top]")
    for x, z in ((42, 15), (57, 15), (71, 15), (42, 24), (71, 24), (56, 44), (42, 58), (56, 58)):
        v.boite(x, 1, z, x, H - 1, z, SOMBRE)


def accostage(v):
    """Ponton d'accostage au sud, escalier extérieur jusqu'au pont principal, échelle de la pile nord-est."""
    v.boite(33, -16, 57, 63, -2, 59, AIR); v.boite(33, -16, 60, 63, 0, 65, AIR)
    v.boite(34, -17, 57, 47, -17, 62, CAILL); v.murs(34, -17, 57, 47, -17, 62, JAUNE)
    for x in (34, 41, 47):
        v.boite(x, -21, 62, x, -18, 62, JAUNE); v.boite(x, -17, 52, x, -17, 56, JAUNE); v.boite(x, -21, 57, x, -18, 57, JAUNE)
    for x in (36, 38, 44, 46):
        v.boite(x, -18, 63, x, -17, 63, "d:pneu[axis=z]")
    v.boite(39, -21, 62, 40, -18, 62, JAUNE)
    for x in (39, 40):
        for y in range(-21, -16):
            v.pose(x, y, 63, "d:echelle_jaune[facing=south]")
    # volée A : ponton -> pont bas (vers l'est) ; palier ; volée B : pont bas -> pont principal (vers l'ouest)
    v.volee(48, -16, 60, "east", 9, MARCHE, 2)
    v.boite(57, B, 57, 60, B, 63, CAILL)
    for z in (60, 61):                                                      # limons sous les deux volées
        poutre(v, 48, -17, z, "east", "1x1", 9, "acier")
    for z in (62, 63):
        poutre(v, 56, B, z, "west", "1x1", 8, "acier")
    v.volee(56, B + 1, 63, "west", 8, MARCHE, 2)
    v.boite(45, 0, 60, 48, 0, 63, CAILL)
    for x, z in ((57, 63), (60, 63)):
        v.boite(x, B + 1, z, x, -1, z, FER)
    v.boite(57, 0, 60, 60, 0, 63, DALLE + "[type=bottom]")                     # auvent du palier
    v.boite(45, -1, 60, 45, -1, 63, SOMBRE); v.boite(48, -1, 60, 48, -1, 63, SOMBRE)
    bas, pal, haut = rect(34, 57, 47, 62), rect(57, 57, 60, 63) | rect(U0, W0, U1, W1), rect(45, 60, 48, 63) | rect(X0, Z0, X1, Z1)
    A = {(48, 60), (48, 61)}                                                # premières et dernières marches : jamais de garde-corps dessus
    bord_pont(v, bas | A, -16, A | {(39, 62), (40, 62)})
    A = {(56, z) for z in range(60, 64)}
    bord_pont(v, pal | A, B + 1, A)
    A = {(49, 62), (49, 63)}
    bord_pont(v, haut | A, 1, A)
    for y in range(-21, B + 1):                                             # échelle de secours, pile nord-est
        v.pose(68, y, 22, "d:echelle_jaune[facing=east]")


# ------------------------------------------------------------------------------------------------ forage, levage, torchère
def demi_tour(y):
    """Demi-largeur du derrick à la hauteur y."""
    return 6 - int((y - P - 1) * 5 / (SOMMET - P - 1) + 0.35)


def derrick(v):
    v.boite(CX - 10, P, CZ - 10, CX + 10, P, CZ + 10, PONT); v.murs(CX - 10, P, CZ - 10, CX + 10, P, CZ + 10, TOLE)
    for c in (CX - 10, CX - 4, CX + 4, CX + 10):
        v.boite(c, P - 1, CZ - 10, c, P - 1, CZ + 10, SOMBRE)
    for z in (CZ - 10, CZ + 10):
        v.boite(CX - 10, P - 1, z, CX + 10, P - 1, z, SOMBRE)
    for x in (CX - 8, CX + 7):                                              # substructure : quatre pieds et contreventements
        for z in (CZ - 8, CZ + 7):
            v.boite(x, 1, z, x + 1, P - 2, z + 1, JAUNE)
    for c in (-8, 8):                                                       # croix de Saint-André entre les pieds, sur les quatre faces
        poutre(v, CX - 6, 2, CZ + c, "east", "1x1", 12, "jaune"); poutre(v, CX + 6, 2, CZ + c, "west", "1x1", 12, "jaune")
        poutre(v, CX + c, 2, CZ - 6, "south", "1x1", 12, "jaune"); poutre(v, CX + c, 2, CZ + 6, "north", "1x1", 12, "jaune")
    for y in range(P + 1, SOMMET + 1):
        h = demi_tour(y)
        ceint = demi_tour(y + 1) != h or y == SOMMET or y == P + 6
        e = TR if y > SOMMET - 13 else TA
        for x, z in rect(CX - h, CZ - h, CX + h, CZ + h) - rect(CX - h + 1, CZ - h + 1, CX + h - 1, CZ + h - 1):
            coin = abs(x - CX) == h and abs(z - CZ) == h
            if not coin and y < P + 6 and min(abs(x - CX), abs(z - CZ)) <= 3:
                continue                                                     # baies du bas
            if not coin and y < P + 13 and z == CZ + h and abs(x - CX) <= 2:
                continue                                                     # baie haute, côté tiges
            v.pose(x, y, z, SOMBRE if (coin or ceint) and y <= SOMMET - 13 else "red_concrete" if coin or ceint else e)
    v.boite(CX - 2, SOMMET + 1, CZ - 2, CX + 2, SOMMET + 1, CZ + 2, TOLE)
    bord_pont(v, rect(CX - 2, CZ - 2, CX + 2, CZ + 2), SOMMET + 2)
    v.boite(CX, SOMMET + 2, CZ, CX, SOMMET + 4, CZ, FER); v.pose(CX, SOMMET + 5, CZ, "d:lampe_mineur[facing=south,pose=sol]")
    # mouflage, tige, table de rotation
    v.boite(CX, P + 16, CZ, CX, SOMMET, CZ, "chain"); v.boite(CX - 1, P + 14, CZ, CX + 1, P + 15, CZ, JAUNE); v.pose(CX, P + 13, CZ, "d:crochet_grue")
    v.boite(CX, B - 38, CZ, CX, P + 12, CZ, TG)
    for x, z in rect(CX - 1, CZ - 1, CX + 1, CZ + 1) - {(CX, CZ)}:
        v.pose(x, P, z, SOMBRE)
    # passerelle de l'accrocheur et longueurs de tiges rangées debout
    y = P + 20
    h = demi_tour(y)
    pl = rect(CX - h + 1, CZ - h + 1, CX + h - 1, CZ + h - 1) - rect(CX - 1, CZ - 1, CX + 1, CZ + 1)
    for x, z in pl:
        v.pose(x, y, z, CAILL)
    for x in range(CX - 4, CX - 1):
        for z in range(CZ - 4, CZ - 1):
            if (x + z) % 2 == 0 and abs(x - CX) < demi_tour(y - 1) and abs(z - CZ) < demi_tour(y - 1):
                v.boite(x, P + 1, z, x, y - 1, z, "u:tuyau[axis=y]")
    for q in range(P + 1, y + 2):                                           # échelle de l'accrocheur, contre son montant
        if v.libre(CX + h, q, CZ + 2):
            v.pose(CX + h, q, CZ + 2, SOMBRE)
        v.pose(CX + h - 1, q, CZ + 2, "d:echelle_jaune[facing=west]")
    for q in (y + 2, y + 3):                                                # le treillis du derrick, qui se resserre, passait juste au-dessus du haut de l'échelle :
        v.pose(CX + h - 1, q, CZ + 2, "air")                               # on ne prenait jamais pied sur la passerelle (caisse d'optiques hors de portée, revue du 29/12)


def fut(v, x, z, y0, y1, porte):
    """Fût de grue : creux au-dessus du pont supérieur, échelle dedans, ouverture au pied, trappe dans la cabine."""
    for y in range(y0, y1):
        for a, b in rond(x, z, 1.5):
            v.pose(a, y, b, JAUNE)
    for y in range(H + 1, y1 + 2):
        v.pose(x, y, z, "d:echelle_jaune[facing=south]")
    dx, dz = VEC[porte]
    v.boite(x + dx, H + 1, z + dz, x + dx, H + 2, z + dz, AIR)


def grue_nord(v):
    """Grue debout : fût, cabine, flèche en treillis vers l'est, au-dessus du séparateur éventré ; câble et crochet."""
    x, z = 40, 17
    fut(v, x, z, 1, 19, "east")
    for a, b in rond(x, z, 2.5):
        v.pose(a, 19, b, SOMBRE)
    cabine(v, x, z, 20)
    for k in (-1, 0):
        treillis(v, x + 3, 21, z + k, "east", "1x2", 30, "acier"); cable(v, x, 28, z + k, "east", "1x4", 32)
    v.boite(x + 32, 24, z, x + 32, 34, z, "chain"); v.pose(x + 32, 23, z, "d:crochet_grue")


def cabine(v, x, z, y, casse=False):
    v.boite(x - 2, y, z - 2, x + 2, y + 4, z + 2, AIR)
    v.boite(x - 2, y, z - 2, x + 2, y, z + 2, TOLE); v.murs(x - 2, y + 1, z - 2, x + 2, y + 3, z + 2, BLANC)
    v.boite(x + 2, y + 2, z - 1, x + 2, y + 3, z + 1, "d:verriere"); v.boite(x - 1, y + 2, z - 2, x + 1, y + 3, z - 2, "d:verriere"); v.boite(x - 1, y + 2, z + 2, x + 1, y + 3, z + 2, "d:verriere")
    v.boite(x - 2, y + 4, z - 2, x + 2, y + 4, z + 2, TOLE); v.boite(x, y - 1, z, x, y, z, "d:echelle_jaune[facing=south]")
    v.boite(x - 1, y + 5, z, x - 1, y + 7, z, JAUNE)
    v.pose(x, y, z, "d:echelle_jaune[facing=south]")


def grue_sud(v):
    """Grue couchée : la flèche a cassé sur l'arête de l'atelier, le bout pend au-dessus de la mer."""
    x, z = 58, 56
    fut(v, x, z, 1, 17, "west")
    for a, b in rond(x, z, 2.5):
        v.pose(a, 17, b, SOMBRE)
    cabine(v, x, z, 18)
    for k in (-1, 0):                                                       # premier tronçon jusqu'à l'arête du toit, second qui pend dans le vide
        treillis(v, x + 13, 9, z + k, "west", "1x1", 11, "acier", True); treillis(v, x + 22, -9, z + k, "west", "2x1", 18, "acier", True)
    v.boite(x + 22, -16, z, x + 22, -10, z, "chain")


def torchere(v):
    """Bras de torchère vers l'est, éteint et noirci."""
    for z in (28, 29):
        for k in (0, 1):                                                    # deux membrures l'une sur l'autre, rouillées vers le brûleur
            a, b, c = treillis(v, X1 + 1, 6 + k, z, "east", "1x2", 18, "acier"); treillis(v, a, b, c, "east", "1x2", 8, "rouille")
        poutre(v, X1 + 1, 1, z, "east", "1x1", 11, "acier")
    v.boite(X1, 1, 28, X1, 7, 29, SOMBRE); v.boite(X1 - 1, 0, 28, X1, 0, 29, SOMBRE)
    x, y = X1 + 27, 19
    v.boite(x, y - 1, 28, x + 1, y + 1, 29, SUIE); v.boite(x, y + 2, 28, x + 1, y + 2, 29, "blackstone_slab"); v.boite(x, y + 2, 28, x, y + 4, 28, SUIE)


# ------------------------------------------------------------------------------------------------ procédé
def procede(v):
    # séparateur en service, séparateur éventré
    ballon(v, 43, 56, 4, 19, 2.4, BLANC, bague=GRIS)
    for x in (46, 53):
        v.boite(x, 7, 19, x, 8, 19, TG)
    ballon(v, 59, 71, 4, 19, 2.4, BLANC, bague=GRIS)
    # colonnes et leur passerelle
    colonne(v, 63, 30, 1, 14, 1.5, "d:panneau_carlingue", SOMBRE)
    colonne(v, 69, 31, 1, 19, 2.4, BLANC, GRIS, 6)
    colonne(v, 69, 38, 1, 12, 1.5, "d:panneau_carlingue", SOMBRE)
    v.boite(65, H, 25, 67, H, 41, CAILL)
    bord_pont(v, rect(65, 24, 67, 41) | rect(42, 14, 72, 24), H + 1)
    v.boite(66, 1, 41, 66, H - 1, 41, SOMBRE)
    # râtelier de tuyaux entre les ballons et le forage
    for x in range(42, 60, 6):
        v.boite(x, 1, 26, x, 6, 26, SOMBRE)
    v.boite(40, 6, 25, 60, 6, 25, TJ); v.boite(40, 7, 26, 62, 7, 26, TG)
    v.boite(60, 1, 25, 60, 5, 25, TJ); v.boite(40, 1, 25, 40, 5, 25, TJ)
    # bloc obturateur sous le plancher de forage
    for y, r, e in ((1, 1.5, SOMBRE), (2, 1.5, ROUGE), (3, 1.0, JAUNE), (4, 1.5, ROUGE), (5, 1.5, ROUGE), (6, 1.0, JAUNE), (7, 1.5, SOMBRE)):
        for x, z in rond(CX, CZ, r):
            if (x, z) != (CX, CZ):
                v.pose(x, y, z, e)
    v.boite(CX + 2, 3, CZ, CX + 9, 3, CZ, TJ); v.boite(CX - 9, 6, CZ, CX - 2, 6, CZ, TG)
    # compresseurs : deux groupes sur châssis
    for z in (33, 38):
        v.boite(58, 1, z, 62, 1, z + 2, SOMBRE); v.boite(58, 2, z, 60, 3, z + 2, "lime_wool"); v.boite(61, 2, z, 62, 2, z + 2, GRIS)
        v.boite(61, 3, z + 1, 61, 4, z + 1, TG); v.pose(59, 4, z + 1, DALLE); v.pose(60, 4, z + 1, DALLE)


def explosion(v, alea):
    """Séparateur nord-est éventré : ponts crevés l'un au-dessus de l'autre, tôles noircies, un panneau tombé fait rampe."""
    cx, cz = 63, 19
    for x in range(56, 74):
        for z in range(13, 27):
            d = math.hypot((x - cx) / 1.25, z - cz) + 0.6 * math.sin(x * 1.9 + z * 1.3)
            for y in range(-1, H + 2):
                n = v.nom_de(x, y, z)
                if n in ("", "minecraft:air"):
                    continue
                if d < 3.3 and (y in (-1, 0) or y >= 5):
                    v.pose(x, y, z, AIR)
                elif d < 2.2 and y < 5:
                    v.pose(x, y, z, AIR)
                elif d < 4.3 and ("polaire" in n or "light_blue_wool" in n or "smooth_red" in n):
                    v.pose(x, y, z, BRULE)
                elif d < 5.6 and ("polaire" in n or "light_blue_wool" in n):
                    v.pose(x, y, z, "d:panneau_carlingue_use" if "polaire" in n else SUIE)
    v.boite(59, B + 1, 17, 67, -1, 22, AIR)
    v.volee(67, B + 1, 19, "west", 8, MARCHE, 2)
    for i in range(1, 8):                                                    # dessous de la rampe : la tôle tombée
        v.boite(67 - i, B + 1, 18, 67 - i, B + i, 19, BRULE if i % 3 else SOMBRE) if i < 5 else None
    for x, y, z, e in ((62, B + 1, 22, BRULE), (63, B + 1, 22, SOMBRE), (63, B + 2, 22, BRULE), (61, B + 1, 23, DALLE), (64, B + 1, 23, DALLE), (68, B + 1, 18, BRULE), (59, B + 1, 21, "d:gravats[taille=moyen]"),
                       (65, B + 1, 23, "d:gravats[taille=petit]"), (58, B + 1, 18, "d:gravats[taille=grand]")):
        if v.libre(x, y, z):
            v.pose(x, y, z, e)


def atelier(v):
    """Atelier mécanique, écrasé d'un côté par la flèche de la grue."""
    a, b, c, d = 61, 46, 72, 58
    v.boite(a, 1, b, c, 7, d, AIR); v.murs(a, 1, b, c, 7, d, "pink_wool"); v.murs(a, 1, b, c, 1, d, GRIS)
    for x, z in ((a, b), (c, b), (a, d), (c, d)):
        v.boite(x, 1, z, x, 7, z, SOMBRE)
    v.boite(a, 8, b, c, 8, d, "d:tole_grise"); v.boite(a + 1, 0, b + 1, c - 1, 0, d - 1, "d:beton_piste")
    v.boite(64, 1, b, 67, 4, b, AIR); v.boite(63, 5, b, 68, 5, b, SOMBRE)
    v.porte(a, 1, 51, "d:porte_atelier", "west")
    for z in (49, 53):
        v.boite(c, 3, z, c, 4, z + 1, "glass_pane")
    # toit crevé sous la flèche
    for x in range(67, 73):
        for z in range(53, 59):
            r = math.hypot(x - 71, z - 56)
            if r < 3.1:
                for y in range(5, 9):
                    n = v.nom_de(x, y, z)
                    if "tole_grise" in n or ("pink_wool" in n and r < 2.4) or "smooth_red" in n:
                        v.pose(x, y, z, AIR)
    combles(v, 72, 5, 54, 72, 8, 58)
    for x, y, z, e in ((69, 1, 55, "d:tole_grise"), (70, 1, 55, "d:tole_grise"), (70, 1, 56, "d:tole_grise_dalle"), (69, 1, 54, "d:tole_grise_dalle"), (70, 2, 55, "d:tole_grise_dalle"), (71, 1, 57, "d:gravats[taille=moyen]")):
        v.pose(x, y, z, e)


def pont_haut(v, alea):
    """Bacs à boue, tiges couchées, rampe et escalier vers le plancher de forage, cabine du foreur, treuil."""
    for x in (44, 51):
        v.murs(x, H + 1, 15, x + 5, H + 3, 20, "d:tole_blanche"); v.boite(x + 1, H + 1, 16, x + 4, H + 2, 19, "mud"); v.murs(x, H + 3, 15, x + 5, H + 3, 20, SOMBRE)
        v.boite(x + 2, H + 3, 16, x + 2, H + 3, 19, CAILL)
    v.boite(43, H + 1, 21, 57, H + 1, 21, TG)
    for x in range(43, 47):                                                 # tiges de forage sur leurs berceaux
        for z in range(48, 57):
            for y in range(H + 1, H + (4 if x in (44, 45) else 3)):
                v.pose(x, y, z, "u:tuyau[axis=z]")
    for z in (47, 57):
        for x in (42, 47):
            v.boite(x, H + 1, z, x, H + 3, z, SOMBRE)
    for k in range(10):                                                     # rampe des tiges, du pont jusqu'à la baie haute
        y = H + 1 + k // 2
        for x in range(CX - 1, CX + 2):
            v.pose(x, y, 54 - k, DALLE + "[type=%s]" % ("bottom" if k % 2 == 0 else "top"))
            for q in range(H + 1, y):
                if k >= 6 and x == CX and v.libre(x, q, 54 - k):
                    v.pose(x, q, 54 - k, SOMBRE)
    v.volee(54, H + 1, 49, "north", 5, MARCHE, 2)
    v.boite(CX - 1, P, 44, CX + 1, P, 44, PONT)
    sol = rect(CX - 10, CZ - 10, CX + 10, CZ + 10)
    bord_pont(v, sol | {(54, 45), (55, 45)} | rect(CX - 1, 45, CX + 1, 45), P + 1, {(54, 45), (55, 45)})
    for x in (54, 55, CX - 1, CX, CX + 1):
        if "garde_corps" in v.nom_de(x, P + 1, 44) or "garde_corps" in v.nom_de(x, P + 1, 45):
            v.pose(x, P + 1, 45, AIR); v.pose(x, P + 1, 44, AIR)
    # cabine du foreur
    v.boite(40, P + 1, 27, 43, P + 4, 35, AIR); v.murs(40, P + 1, 27, 43, P + 3, 35, BLANC); v.boite(40, P + 4, 27, 43, P + 4, 35, TOLE); v.boite(41, P, 28, 42, P, 34, "d:linoleum_gris")
    v.boite(43, P + 2, 29, 43, P + 3, 33, "d:verriere"); v.porte(41, P + 1, 35, "d:porte_atelier", "south"); v.boite(40, P + 2, 30, 40, P + 2, 32, "d:hublot")
    # treuil de forage
    v.boite(57, P + 1, 30, 59, P + 1, 38, SOMBRE)
    for z in range(32, 37):
        for x, y in rond(58, P + 3, 1.5):
            v.pose(x, y, z, "polished_basalt[axis=z]" if z in (33, 34, 35) else JAUNE)
    # allée du pont supérieur : garde-corps, trémie de l'escalier
    cases = rect(38, 14, 41, 59) | rect(42, 14, 72, 24) | rect(42, 43, 56, 59)
    bord_pont(v, cases | {(x, z) for x in (35, 36, 37) for z in (33, 34)} | rect(65, 25, 67, 41), H + 1)
    v.volee(38, 1, 54, "north", 10, MARCHE, 2)
    R = Repere(v, 0, 0, 0)
    R.rambarde({(40, H + 1, z): "w" for z in range(46, 55)}); R.rambarde({(38, H + 1, 55): "n", (39, H + 1, 55): "n"})


# ------------------------------------------------------------------------------------------------ hélisurface, chaloupes
def helisurface(v, cx, cz, y, r=13):
    """Octogone sombre, cercle jaune, H blanc, filet de bord ; consoles en treillis vers le large."""
    def dans(x, z, r):
        a, b = abs(x - cx), abs(z - cz)
        return a <= r and b <= r and a + b <= r * 1.42
    for x in range(cx - r - 1, cx + r + 2):
        for z in range(cz - r - 1, cz + r + 2):
            if dans(x, z, r):
                d = math.hypot(x - cx, z - cz)
                h = abs(x - cx) == 3 and abs(z - cz) <= 4 or z == cz and abs(x - cx) <= 3
                v.pose(x, y, z, TOLE if not all(dans(x + a, z + b, r) for a, b in VEC.values()) else "d:marquage_blanc" if h else "d:marquage_jaune" if 7.6 <= d < 8.7 else SOMBRE)
            elif dans(x, z, r + 1):
                v.pose(x, y, z, "iron_bars")
    for z in (cz - 8, cz, cz + 8):
        for k in (-1, 0):
            poutre(v, QX0 - 1, y - 7, z + k, "west", "1x1", 6, "acier")
        v.boite(cx - r + 2, y - 1, z, QX0, y - 1, z, SOMBRE)
    for x in (18, 25, 33):
        for z in (cz - 9, cz + 9) if x != 25 else (cz - 12, cz + 12):
            v.boite(x, 21, z, x, y - 1, z, SOMBRE)


def chaloupe(v, x, z, y, long=8):
    """Chaloupe fermée orange, pendue à ses bossoirs."""
    E = "red_sandstone_stairs"
    for i in range(long):
        bout = i in (0, long - 1)
        for a in (-1, 0, 1):
            if bout and a:
                continue
            v.pose(x + a, y + 1, z + i, ORANGE if not bout else E + "[facing=%s,half=bottom]" % ("south" if i == 0 else "north"))
            if not bout:
                v.pose(x + a, y, z + i, ORANGE if a == 0 else E + "[facing=%s,half=top]" % ("east" if a < 0 else "west"))
                v.pose(x + a, y + 2, z + i, "d:verriere" if a == 0 and i in (2, 5) else ORANGE if a == 0 else E + "[facing=%s,half=bottom]" % ("east" if a < 0 else "west"))
            else:
                v.pose(x, y, z + i, E + "[facing=%s,half=top]" % ("south" if i == 0 else "north"))


def bossoirs(v, z0, z1, long):
    for z in (z0, z1):
        v.boite(14, 1, z, 14, 6, z, JAUNE); v.boite(9, 7, z, 14, 7, z, JAUNE); v.pose(9, 6, z, "chain")
        if long:
            v.boite(9, -5 if z == z0 else 1, z, 9, 5, z, "chain")


# ------------------------------------------------------------------------------------------------ quartier de vie
CLO, BLA, LINO, LINV, MOQ = "d:enduit_gris", "d:carrelage_blanc", "d:linoleum_gris", "d:linoleum_vert", "d:moquette_grise"
PI, PE, PF = "d:porte_motel", "d:porte_atelier", "d:porte_chambre_froide"


def quartier(v):
    a, b, c, d = QX0, QX1, QZ0, QZ1
    v.vide(a, 1, c, b, 19, d)
    v.murs(a, 1, c, b, 14, d, BLANC); v.murs(a, 16, c, b, 19, d, GRIS)
    for y, sol in ((0, LINO), (5, LINV), (10, MOQ), (15, "d:sol_technique"), (20, PONT)):
        v.boite(a + 1, y, c + 1, b - 1, y, d - 1, sol); v.murs(a, y, c, b, y, d, GRIS)
        if y:
            v.boite(a + 1, y - 1, c + 1, b - 1, y - 1, d - 1, "d:plafond_dalles")
    for x in (a, b):
        for z in (c, d):
            v.boite(x, 1, z, x, 19, z, GRIS)

    def cloison(x0, z0, x1, z1, y, e=CLO):
        v.boite(x0, y + 1, z0, x1, y + 3, z1, e)
    # niveau 0 : vestiaire, réserve, cuisine à l'ouest ; infirmerie et escalier à l'est ; réfectoire au sud
    cloison(24, 19, 24, 41, 0); cloison(27, 19, 27, 41, 0); cloison(18, 42, 33, 42, 0); cloison(18, 27, 23, 27, 0); cloison(18, 32, 23, 32, 0); cloison(28, 31, 33, 31, 0)
    v.boite(18, 0, 28, 23, 0, 41, BLA); v.boite(28, 0, 19, 33, 0, 30, LINV); v.boite(18, 0, 43, 33, 0, 54, "d:carrelage_damier")
    v.boite(25, 1, 42, 26, 3, 42, AIR); v.boite(19, 2, 42, 21, 2, 42, AIR); v.pose(18, 2, 42, CLO)
    # niveau 1 : cabines, lingerie, sanitaires
    for x in (24, 27):
        cloison(x, 19, x, 54, 5)
    for z in (23, 28, 33, 38, 43, 48):
        cloison(18, z, 23, z, 5)
    for z in (23, 28, 31, 42, 47):
        cloison(28, z, 33, z, 5)
    for z0, z1, x0, x1 in ((19, 22, 18, 23), (24, 27, 18, 23), (29, 32, 18, 23), (34, 37, 18, 23), (39, 42, 18, 23), (44, 47, 18, 23), (19, 22, 28, 33), (24, 27, 28, 33), (43, 46, 28, 33), (48, 54, 28, 33)):
        v.boite(x0, 5, z0, x1, 5, z1, MOQ)
    v.boite(18, 5, 49, 23, 5, 54, BLA); v.boite(18, 6, 51, 20, 8, 51, BLA)
    # niveau 2 : archives et bureau à l'ouest, salle de sport et escalier à l'est, salle de repos au sud
    cloison(24, 19, 24, 41, 10); cloison(27, 19, 27, 41, 10); cloison(18, 42, 33, 42, 10, "d:lambris_blanc"); cloison(18, 32, 23, 32, 10); cloison(28, 31, 33, 31, 10)
    v.boite(18, 10, 19, 23, 10, 31, LINO); v.boite(28, 10, 19, 33, 10, 30, LINO); v.boite(18, 10, 43, 33, 10, 54, "d:parquet_clair"); v.boite(28, 10, 32, 33, 10, 41, LINO)
    v.boite(25, 11, 42, 26, 13, 42, AIR)
    # niveau 3 : salle de commande au nord, radio, serveurs, salle des opérations
    cloison(18, 31, 33, 31, 15, "d:panneau_cadrans"); cloison(24, 32, 24, 41, 15); cloison(27, 32, 27, 41, 15); cloison(18, 42, 33, 42, 15); cloison(24, 43, 24, 54, 15, "d:mur_serveurs")
    v.boite(25, 16, 31, 26, 18, 31, AIR); v.boite(25, 15, 43, 33, 15, 54, MOQ)
    # escalier intérieur : une volée par niveau, l'une au-dessus de l'autre, jusqu'à l'édicule du toit
    v.vide(28, 21, 32, 33, 23, 41); v.murs(28, 21, 32, 33, 23, 41, BLANC)
    for f in (0, 5, 10, 15):
        v.volee(29, f + 1, 39, "north", 5, MARCHE, 2)
        v.boite(27, f + 1, 33, 27, f + 2, 34, AIR)
    R = Repere(v, 0, 0, 0)
    for f in (5, 10, 15, 20):
        R.rambarde({(31, f + 1, z): "w" for z in range(35, 39)})
        R.rambarde({(29, f + 1, 39): "n", (30, f + 1, 39): "n"}) if f == 20 else None
    # portes
    v.porte_double(25, 1, c, PE, "north"); v.porte_double(26, 1, d, PE, "south", ouverte=True); v.porte_double(b, 1, 33, PE, "east", ouverte=True); v.porte_double(b, 11, 33, PE, "east")
    for x, y, z, f, p, o in ((24, 1, 23, "west", PI, False), (24, 1, 30, "west", PF, True), (21, 1, 32, "south", PI, True), (24, 1, 37, "west", PI, False), (27, 1, 24, "east", PI, True),
                             (24, 11, 25, "west", PI, True), (24, 11, 37, "west", PI, False), (27, 11, 24, "east", PI, False), (24, 16, 36, "west", PE, True), (21, 16, 42, "south", PE, False), (24, 16, 50, "west", PE, True),
                             (31, 21, 41, "south", PE, False), (27, 6, 29, "east", PI, False)):
        v.porte(x, y, z, p, f, ouverte=o)
    v.porte_double(26, 16, 42, PI, "south", ouverte=True); v.porte_double(26, 6, d, PE, "south")
    for i, z in enumerate((21, 26, 31, 36, 41, 46, 52)):
        v.porte(24, 6, z, PI, "west", ouverte=i in (1, 4, 5))
    for i, z in enumerate((21, 26, 45, 50)):
        v.porte(27, 6, z, PI, "east", ouverte=i in (0, 3))
    # fenêtres et hublots
    W = "d:verriere"
    for z in (21, 24, 30):
        v.pose(a, 2, z, "d:hublot")
    v.boite(a, 2, 35, a, 3, 37, W)
    for x in (a, b):
        v.boite(x, 2, 45, x, 3, 47, W); v.boite(x, 2, 50, x, 3, 52, W); v.boite(x, 12, 44, x, 13, 48, W); v.boite(x, 12, 51, x, 13, 53, W)
        v.boite(x, 17, 20, x, 18, 24, W); v.boite(x, 17, 26, x, 18, 29, W)
    for z0, z1 in ((21, 23), (26, 28)):
        v.boite(b, 2, z0, b, 3, z1, W); v.boite(b, 12, z0, b, 13, z1, W)
    for y, l in ((2, ((19, 22), (29, 32))), (12, ((19, 23), (28, 32)))):
        for x0, x1 in l:
            v.boite(x0, y, d, x1, y + 1, d, W)
    v.boite(27, 17, d, 32, 18, d, W); v.boite(19, 17, c, 24, 18, c, W); v.boite(27, 17, c, 32, 18, c, W); v.boite(a, 12, 35, a, 13, 38, W)
    for z in (20, 22, 25, 30, 35, 37, 40, 45, 52):
        v.pose(a, 7, z, "d:hublot")
    for z in (21, 25, 27, 45, 50, 53):
        v.pose(b, 7, z, "d:hublot")
    for x in (20, 22, 29, 31):
        v.pose(x, 7, c, "d:hublot"); v.pose(x, 12, c, "d:hublot")
    v.pose(a, 17, 34, "d:hublot"); v.pose(a, 17, 39, "d:hublot"); v.pose(30, 22, 41, "d:hublot"); v.pose(33, 22, 36, "d:hublot")
    # escalier de secours dehors, au sud : du couloir des cabines au pont principal
    v.boite(25, 5, 56, 27, 5, 57, CAILL); v.volee(32, 1, 56, "west", 5, MARCHE, 1); v.boite(27, 1, 57, 27, 4, 57, FER)
    # galerie du sud, volée et coursive de l'ouest, échelle jusqu'au toit : l'autre chemin
    v.boite(15, 5, 56, 24, 5, 57, CAILL); v.boite(15, 5, 55, 16, 5, 55, CAILL); v.volee(16, 6, 54, "north", 5, MARCHE, 1); v.boite(15, 10, 31, 16, 10, 49, CAILL)
    g, w = rect(15, 56, 27, 57) | {(15, 55), (16, 55)}, rect(15, 31, 16, 49)
    bord_pont(v, g | {(28, 56), (16, 54)} | {(x, 55) for x in range(17, 28)}, 6, {(28, 56), (16, 54)})
    bord_pont(v, w | {(16, 50)} | {(17, z) for z in range(31, 50)}, 11, {(16, 50)} | {(17, z) for z in range(31, 50)})
    for z in (32, 40, 48):
        v.pose(16, 9, z, SOMBRE); v.pose(15, 9, z, SOMBRE)
    for x in (15, 20):
        v.boite(x, 1, 57, x, 4, 57, FER)
    v.porte(a, 11, 49, PE, "west", ouverte=True)
    for y in range(11, 21):
        v.pose(16, y, 32, "d:echelle_jaune[facing=west]")
    for y in range(1, 20):                                                   # gaines le long de la façade
        v.pose(23, y, 56, "d:gaine_calorifugee") if y != 5 else None
    # toit : bastingage, gaines, antennes ; hélisurface et son escalier
    bord_pont(v, rect(a, c, b, d) | {(16, 32)}, 21, {(16, 32)})
    helisurface(v, 21, 36, 24)
    v.volee(31, 21, 50, "west", 4, MARCHE, 2)
    v.boite(25, 24, 48, 27, 24, 50, TOLE); v.boite(25, 21, 50, 25, 23, 50, FER)
    for x, z, q in ((25, 50, "sw"), (26, 50, "s"), (27, 50, "s"), (25, 49, "w")):
        R.rambarde({(x, 25, z): q})
    treillis(v, 33, 21, 20, "east", "droite", 13, "rouille")
    v.pose(33, 34, 20, "d:lampe_mineur[facing=south,pose=sol]"); v.meuble(32, 21, 23, "parabole_sol", "south") if v.libre(32, 21, 23) and v.libre(33, 21, 22) else None
    v.pose(34, 31, 20, "d:antenne_parabolique[facing=east]"); v.pose(32, 28, 20, "d:antenne_parabolique[facing=west]")
    for x, z in ((20, 21), (23, 21), (21, 52)):
        for dx, dz, q in ((0, 0, "no"), (1, 0, "ne"), (0, 1, "so"), (1, 1, "se")):
            v.pose(x + dx, 21, z + dz, "d:grand_groupe_ventilation[partie=%s]" % q)
    v.pose(7, 25, 36, "u:manche_a_air[facing=west]") if v.dedans(7, 25, 36) else None


def pare_feu(v):
    """Mur pare-feu entre le quartier de vie et le procédé ; passage au milieu, on le contourne au nord et au sud ; passerelle au-dessus."""
    v.boite(37, 1, 16, 37, H - 1, 54, "d:beton_banche")
    for z in range(16, 55, 6):
        v.boite(36, 1, z, 36, H - 1, z, SOMBRE) if z not in (34,) else None
    v.porte_double(37, 1, 33, PE, "east", ouverte=True)
    v.boite(37, 3, 32, 37, 3, 35, SOMBRE)
    v.boite(35, H, 33, 37, H, 34, CAILL)


# ------------------------------------------------------------------------------------------------ pont bas
def pont_bas(v):
    A = B + 1                                                             # là où l'on marche
    # magasin, salle des pompes, groupes électrogènes
    for x0, z0, x1, z1, mur, sol in ((21, 18, 40, 24, "pink_wool", "d:beton_piste"), (21, 27, 40, 44, GRIS, "d:beton_piste"), (21, 47, 40, 55, "pink_wool", "d:beton_banche")):
        v.murs(x0, A, z0, x1, -2, z1, mur); v.boite(x0, -2, z0, x1, -2, z1, TOLE); v.boite(x0 + 1, B, z0 + 1, x1 - 1, B, z1 - 1, sol)
        for x in (x0, x1):
            for z in (z0, z1):
                v.boite(x, A, z, x, -2, z, SOMBRE)
    v.murs(21, -4, 27, 40, -4, 44, JAUNE)
    v.porte_double(30, A, 24, PE, "south", ouverte=True); v.porte_double(40, A, 34, PE, "east", ouverte=True); v.porte(21, A, 36, PE, "west"); v.porte_double(30, A, 44, PE, "south")
    v.porte(26, A, 47, PE, "north", ouverte=True); v.porte(40, A, 51, PE, "east")
    for x in (25, 34):
        v.boite(x, -5, 18, x + 1, -5, 18, "glass_pane"); v.boite(x, -5, 55, x + 1, -5, 55, "glass_pane")
    for z in (30, 40):
        v.boite(21, -5, z, 21, -4, z + 1, "d:verriere")
    # trois pompes sur massif, collecteurs jaunes et gris
    for x in (24, 30, 36):
        v.boite(x, A, 32, x + 2, A, 36, SOMBRE); v.boite(x, A + 1, 32, x + 2, A + 2, 34, "lime_wool"); v.boite(x, A + 1, 35, x + 2, A + 1, 36, GRIS)
        v.pose(x + 1, A + 3, 33, TJ); v.pose(x + 1, A + 2, 35, "d:pneu[axis=z]"); v.pose(x + 1, A + 3, 35, DALLE); combles(v, x, A + 2, 32, x + 2, A + 3, 36)
    v.boite(23, -3, 33, 38, -3, 33, TJ); v.boite(23, A, 30, 23, -3, 30, TJ); v.boite(23, -3, 30, 23, -3, 33, TJ)
    v.boite(38, A, 30, 38, -4, 30, TG); v.boite(24, A + 1, 30, 37, A + 1, 30, TG)
    # têtes de puits : une vanne et son arbre sur chaque conducteur, garde-corps du puits central
    for x in (CX - 3, CX, CX + 3):
        for z in (CZ - 3, CZ + 3):
            v.pose(x, B, z, SOMBRE); v.pose(x, A, z, JAUNE); v.pose(x, A + 1, z, TJ); v.pose(x, A + 2, z, ROUGE); v.pose(x, A + 3, z, TJ)
            v.pose(x + (1 if x >= CX else -1), A + 1, z, TJ)
    v.boite(CX - 5, A + 1, CZ - 4, CX - 5, A + 1, CZ + 4, TG); v.boite(CX + 5, A + 1, CZ - 4, CX + 5, A + 1, CZ + 4, TG)
    bord = rect(U0, W0, U1, W1) - rect(CX - 2, CZ - 2, CX + 2, CZ + 2)
    bord_pont(v, bord, A)
    v.boite(CX, B, CZ, CX, 7, CZ, TG)
    # ballons de décantation
    ballon(v, 58, 68, B + 3, 28, 1.5, "d:panneau_carlingue", B, SOMBRE); ballon(v, 58, 68, B + 3, 34, 1.5, BLANC, B, SOMBRE)
    v.boite(63, B + 5, 28, 63, B + 5, 34, TG); combles(v, 58, B + 4, 26, 68, -1, 30); combles(v, 58, B + 4, 32, 68, -1, 36)


def caisson(v, x0, y, z0, long, axe, teinte, ouvert=None):
    """Conteneur de mer de 3 x 3, le long de x ou de z ; ouvert : côté dont les portes sont rabattues (l'intérieur se visite)."""
    PA, PO = "d:conteneur_paroi_" + teinte, "d:conteneur_porte_" + teinte
    x1, z1 = (x0 + long - 1, z0 + 2) if axe == "x" else (x0 + 2, z0 + long - 1)
    if not ouvert:
        v.boite(x0, y, z0, x1, y + 2, z1, PA)
        for f, b in (("west", (x0, z0, x0, z1)), ("east", (x1, z0, x1, z1))) if axe == "x" else (("north", (x0, z0, x1, z0)), ("south", (x0, z1, x1, z1))):
            if f in ("west", "north"):
                v.boite(b[0], y, b[1], b[2], y + 2, b[3], PO)
        return
    v.boite(x0, y, z0, x1, y + 2, z1, PA)
    i = (x0 + 1, z0 + 1, x1 - 1, z1 - 1)
    v.boite(i[0], y, i[1], i[2], y + 1, i[3], AIR)
    dx, dz = VEC[ouvert]
    c = (x1 if dx > 0 else x0 if dx < 0 else x0 + 1, z1 if dz > 0 else z0 if dz < 0 else z0 + 1)
    v.boite(c[0], y, c[1], c[0], y + 1, c[1], AIR)


def module_blinde(v):
    """Salle à carte rouge : module de l'armée soudé au pont bas, porte de coffre à l'ouest, sacs de sable devant."""
    A, N = B + 1, "netherite_block"
    v.boite(55, A, 40, 69, -2, 55, N); v.boite(56, A, 41, 68, -3, 54, AIR); v.boite(56, B, 41, 68, B, 54, "d:sol_technique"); v.boite(55, B, 40, 55, B, 55, N)
    v.boite(56, -3, 41, 68, -3, 54, "d:plafond_dalles")
    v.boite(68, A, 42, 68, -4, 53, "d:mur_serveurs"); v.boite(58, A, 54, 66, -4, 54, "d:panneau_synoptique"); v.boite(56, A, 54, 57, -4, 54, N); v.boite(67, A, 54, 67, -4, 54, N)
    v.boite(62, A, 41, 62, -4, 45, "d:mur_serveurs")                       # cloison de la salle des machines
    porte_a_carte(v, 55, B, 47, "vault_door", "west")
    return (56, A, 41, 67, -4, 53)


# ------------------------------------------------------------------------------------------------ mobilier et butin
def meubler(v):
    M, K, R = v.meuble, v.conteneur, Repere(v, 0, 0, 0)
    lampe = lambda x, y, z: v.pose(x, y, z, "d:lampe_urgence") if v.libre(x, y, z) else None  # noqa: E731
    neon = lambda x, y, z, k="d:neon_plafonnier": v.pose(x, y, z, k) if v.libre(x, y, z) else None  # noqa: E731
    # ---- niveau 0
    ranger(v, (18, 1, 19, 23, 26), ["casiers_ecole@south", "t2_casiers_ecole_ouverts@south", "casiers_ecole@south", "t3_tenue_feu", "bouee_sauvetage"]); ranger(v, (19, 1, 21, 22, 25), ["banc_eglise"], milieu=True)
    ranger(v, (18, 1, 28, 23, 31), ["etagere_conserves", "nourriture3_etagere_conserves_penchee"]); ranger(v, (18, 1, 28, 23, 31), ["nourriture2_etagere_conserves_tombee"], milieu=True)
    for z, n in ((34, "cuisine_meuble_bas"), (35, "cuisine_evier"), (36, "cuisine_plaques"), (37, "cuisine_plaques"), (38, "cuisine_meuble_bas"), (39, "cuisine_meuble_casse")):
        M(18, 1, z, n, "east")
    M(18, 3, 38, "cuisine_hotte", "east"); K(18, 1, 41, "nourriture3_refrigerateur_ouvert", "east"); M(20, 1, 36, "table_metal", "east"); M(20, 1, 37, "table_metal", "east"); M(20, 1, 39, "chariot_repas", "south"); M(22, 1, 34, "chaise_bois_renversee", "south")
    ranger(v, (28, 1, 19, 33, 30), ["soins4_armoire_pharmacie", "soins3_etagere_medicale_penchee", "lavabo_colonne", "bureau_travail", "lit_hopital", "lit_hopital"]); ranger(v, (28, 1, 20, 33, 29), ["soins3_chariot_soins_renverse"], milieu=True)
    for z in (45, 48, 51):                                                  # réfectoire : tables de quatre, une rangée renversée
        for x in (19, 29):
            if (x, z) == (29, 48):
                M(x, 1, z, "table_renversee", "south"); M(x + 2, 1, z + 1, "chaise_bois_renversee", "west"); continue
            M(x, 1, z, "table_cuisine", "south"); M(x + 2, 1, z, "table_cuisine", "south") if x == 19 else None
            for k, dx in enumerate((0, 1, 2, 3) if x == 19 else (0, 1)):
                M(x + dx, 1, z + 1, "chaise_bois", "north") if (x + dx + z) % 5 else None
                M(x + dx, 1, z - 1, "chaise_bois", "south") if (dx + z) % 4 else None
    K(23, 1, 43, "t1_distributeur_snacks", "south"); M(31, 2, 43, "ecran_mural_casse", "south"); M(24, 1, 47, "papiers_au_sol", "south"); M(30, 1, 43, "poubelle_bureau", "south")
    neon(20, 3, 46); neon(20, 3, 51, "d:neon_plafonnier_eteint"); neon(30, 3, 46, "d:neon_decroche"); neon(30, 3, 51); neon(25, 3, 22); neon(25, 3, 38); neon(30, 3, 24); lampe(20, 3, 23); lampe(20, 3, 30); neon(20, 3, 36); neon(32, 3, 36)
    M(26, 1, 40, "plante_renversee", "north"); M(25, 1, 27, "papiers_au_sol", "south"); M(26, 1, 29, "gaine_tombee", "south") if v.libre(26, 1, 29) and v.libre(26, 1, 28) else None
    # ---- niveau 1 : cabines ; chacune son lit, son casier et une histoire
    def cabine2(x0, z0, x1, z1, butin, ouest, suite=()):
        zl = z1 if (z0 // 5) % 2 else z0
        R.couchette(x1 - 1 if not ouest else x0 + 1, 6, zl, "west" if not ouest else "east")
        ranger(v, (x0, 6, z0, x1, z1), list(butin) + list(suite))
    cabine2(18, 19, 23, 22, ["t2_casiers_ecole_ouverts"], True, ["bureau_chambre"])
    cabine2(18, 24, 23, 27, ["t1_valise_ouverte"], True, ["table_chevet", "casiers_ecole"])
    cabine2(18, 29, 23, 32, ["t2_bureau_chambre"], True, ["casiers_ecole"])
    cabine2(18, 34, 23, 37, ["t3_casier_militaire_ouvert"], True, ["bureau_renverse"])
    cabine2(18, 39, 23, 42, ["table_chevet"], True, ["casiers_ecole_ouverts"])
    cabine2(18, 44, 23, 47, [], True, ["bureau_chambre", "casiers_ecole"])
    cabine2(28, 19, 33, 22, ["t2_armoire_chambre"], False, ["chaise_bureau_renversee"])
    cabine2(28, 24, 33, 27, [], False, ["casiers_ecole_ouverts", "table_chevet"])
    cabine2(28, 43, 33, 46, ["t4_sac_marin"], False, ["bureau_chambre"])
    ranger(v, (28, 6, 29, 33, 30), ["machine_a_laver", "machine_a_laver", "t1_panier_linge"])
    M(31, 6, 53, "lit_simple", "west") if v.libre(31, 6, 53) and v.libre(32, 6, 53) else None
    ranger(v, (28, 6, 48, 33, 54), ["t3_bureau_travail", "armoire_chambre", "fauteuil_use", "plante_morte"])
    for x in (18, 20):
        M(x, 6, 54, "douche", "north")
    M(18, 6, 50, "toilettes", "east"); M(18, 6, 52, "lavabo_colonne", "east"); M(23, 6, 54, "lavabo_colonne", "west"); M(23, 6, 49, "lavabo_colonne", "west"); M(22, 6, 54, "miroir_mural", "north")
    for z in (21, 27, 38, 47):
        neon(25, 8, z, "d:neon_plafonnier" if z != 27 else "d:neon_decroche")
    M(26, 6, 23, "papiers_au_sol", "south"); M(25, 6, 42, "chaise_bois_renversee", "east"); M(26, 6, 48, "matelas_brule", "south") if v.libre(26, 6, 48) and v.libre(26, 6, 47) else None
    # ---- niveau 2 : archives (pièce « signature »), bureau, sport, salle de repos
    ranger(v, (18, 11, 19, 23, 31), ["t3_etagere_archives@south", "etagere_archives@east", "t4_classeur_ouvert", "classeur_metal", "bureau_travail"])
    M(19, 11, 24, "etagere_archives", "south"); K(21, 11, 24, "t3_etagere_archives_penchee", "south") if v.libre(21, 11, 24) else None
    ranger(v, (18, 11, 25, 23, 31), ["t3_etagere_archives_tombee"], milieu=True); M(20, 11, 23, "papiers_au_sol", "south") if v.libre(20, 11, 23) else None; ranger(v, (18, 11, 19, 23, 31), ["cartons_eventres", "cartons_archives"])
    ranger(v, (18, 11, 33, 23, 41), ["t4_classeur_metal", "bibliotheque", "fauteuil_use", "plante_morte"]); K(20, 11, 37, "t4_bureau_travail", "south"); M(20, 11, 36, "chaise_bureau", "south"); M(18, 12, 34, "carte_murale_tactique", "east") if v.libre(18, 12, 34) else None
    ranger(v, (28, 11, 19, 33, 30), ["banc_musculation", "tapis_course", "tapis_course", "t2_casiers_ecole_ouverts", "fontaine_eau"]); M(30, 11, 25, "sac_frappe", "south")
    M(19, 11, 46, "canape_use", "east"); M(21, 11, 46, "table_basse", "east"); M(26, 11, 45, "canape_use", "south"); M(26, 11, 49, "tapis_salon", "south"); M(23, 11, 53, "plante_morte", "north"); M(19, 11, 52, "fauteuil_use", "east"); M(24, 11, 54, "meuble_tele", "north"); M(22, 11, 51, "table_renversee", "south")
    M(28, 11, 48, "table_bistrot", "south"); M(29, 11, 48, "chaise_bistrot", "west"); M(28, 11, 49, "chaise_bois_renversee", "north"); M(31, 11, 51, "table_bistrot", "south"); M(32, 11, 51, "chaise_bistrot", "west")
    ranger(v, (18, 11, 43, 33, 54), ["bibliotheque", "t2_bibliotheque_renversee", "nourriture2_refrigerateur"])
    neon(21, 13, 22); neon(21, 13, 28, "d:neon_decroche"); neon(21, 13, 37); neon(30, 13, 24); neon(25, 13, 30); neon(20, 13, 47); neon(30, 13, 47); neon(26, 13, 51, "d:neon_plafonnier_eteint"); neon(32, 13, 36)
    # ---- niveau 3 : salle de commande face au forage, radio, serveurs, salle des opérations
    for z in (20, 22, 24, 27):
        (K if z == 22 else M)(33, 16, z + 1, "t4_pupitre_commande" if z == 22 else "pupitre_commande" if z != 27 else "pupitre_commande_eteint", "west")
        M(31, 16, z, "chaise_bureau" if z != 24 else "chaise_bureau_renversee", "east")
    for x in (28, 30):
        M(x, 16, 19, "console_radar", "south") if x == 28 else M(x, 16, 19, "pupitre_commande", "south")
    M(26, 16, 25, "table_tactique", "south"); M(26, 16, 24, "chaise_bureau", "south"); M(29, 17, 30, "ecran_mural", "north"); M(32, 17, 30, "ecran_mural_casse", "north"); M(23, 16, 30, "classeur_ouvert", "north"); M(20, 17, 30, "ecran_mural", "north")
    for z in (20, 23):
        M(18, 16, z, "pupitre_commande", "east") if z == 20 else K(18, 16, z, "t4_bureau_metal", "east")
    for z in (21, 24):                                                      # îlot de pupitres au milieu de la salle
        (K if z == 24 else M)(23, 16, z, "t4_pupitre_commande" if z == 24 else "pupitre_commande", "west"); M(24, 16, z, "pupitre_commande" if z == 21 else "pupitre_commande_eteint", "east")
    M(22, 16, 23, "chaise_bureau", "east")
    M(20, 16, 21, "chaise_bureau", "west"); K(18, 16, 28, "t5_baie_serveurs_ouverte", "east"); M(18, 16, 27, "baie_serveurs", "east"); M(18, 16, 26, "baie_serveurs_eteinte", "east"); M(22, 16, 27, "papiers_au_sol", "south"); M(27, 16, 22, "cables_au_sol", "south")
    ranger(v, (18, 16, 32, 23, 41), ["t4_poste_radio", "bureau_metal", "baie_serveurs", "classeur_ouvert", "chaise_bureau_renversee"]); M(18, 16, 37, "table_metal", "east"); M(18, 17, 37, "radio_militaire", "east")
    for z in (45, 48, 51):                                                  # serveurs : trois rangées, une baie tombée
        for x in (19, 20, 21):
            n = "t5_baie_serveurs_ouverte" if (x, z) == (20, 48) else "baie_serveurs" if (x + z) % 3 else "baie_serveurs_eteinte"
            if (x, z) != (21, 51):
                (K if n[0] == "t" else M)(x, 16, z, n, "south")
    K(22, 16, 53, "t5_baie_serveurs_tombee", "south"); M(20, 16, 46, "cables_au_sol", "south"); M(19, 16, 49, "cables_au_sol", "east"); lampe(20, 18, 44); lampe(22, 18, 52)
    M(28, 16, 48, "table_tactique", "south"); M(30, 16, 48, "table_tactique", "south"); K(28, 16, 50, "t5_table_tactique", "south")
    for x, z, f, n in ((27, 48, "east", "chaise_bureau"), (28, 47, "south", "chaise_bureau"), (30, 47, "south", "chaise_bureau_renversee"), (32, 48, "west", "chaise_bureau"), (29, 51, "north", "chaise_bureau")):
        M(x, 16, z, n, f) if v.libre(x, 16, z) else None
    M(33, 17, 46, "carte_murale_tactique", "west"); M(25, 17, 46, "tableau_blanc", "east") if v.libre(25, 17, 46) and v.libre(25, 17, 45) else None; ranger(v, (25, 16, 43, 33, 54), ["casier_militaire", "t5_casier_militaire_ouvert", "cartons_eventres"])
    for x, z in ((22, 23), (30, 23), (30, 46), (30, 52), (21, 36), (32, 36)):
        neon(x, 18, z, "d:neon_plafonnier" if (x + z) % 4 else "d:neon_decroche")
    # ---- toit, hélisurface
    K(14, 25, 40, "t4_sac_a_dos", "east"); K(17, 25, 31, "t4_caisse_medicale", "south"); M(16, 25, 32, "sacs_sable", "south"); M(17, 25, 32, "sacs_sable", "south"); M(18, 25, 32, "sacs_sable", "south"); M(15, 25, 41, "caisse_materiel_polaire", "east") if v.libre(15, 25, 41) else None
    # ---- pont principal : poste d'abandon, atelier, procédé
    K(15, 1, 33, "t3_malle_balisage", "east")
    ranger(v, (62, 1, 47, 71, 57), ["t3_etabli_outils", "t3_etagere_atelier", "t3_etagere_atelier_penchee", "touret_cable", "pompe_industrielle"]); ranger(v, (62, 1, 47, 68, 54), ["t2_etagere_atelier_tombee"], milieu=True)
    lampe(65, 7, 51); K(45, 1, 23, "t3_extincteurs", "south")
    caisson(v, 42, 1, 52, 7, "x", "gris"); caisson(v, 43, 4, 52, 6, "x", "rouge"); caisson(v, 49, 1, 47, 6, "x", "blanc", "west"); K(53, 1, 48, "t3_caisse_douane", "west")
    for x, y, z, e in ((41, 1, 47, "orange_wool"), (42, 1, 47, "terracotta"), (42, 1, 48, "orange_wool"), (42, 2, 47, "orange_wool"), (57, 1, 50, "orange_wool"), (57, 1, 51, "iron_block"), (57, 2, 51, "orange_wool")):
        v.pose(x, y, z, e) if v.libre(x, y, z) else None
    M(46, 1, 44, "touret_cable", "south"); M(59, 1, 44, "touret_cable", "east") if v.libre(59, 1, 44) else None
    # ---- pont supérieur, plancher de forage, cabines de grue, passerelle de l'accrocheur
    K(51, H + 1, 57, "t2_caisse_outils", "north"); K(66, H + 1, 38, "t4_caisse_explosifs", "north")
    M(43 - 1, P + 1, 29, "pupitre_commande", "west"); K(41, P + 1, 28, "t4_classeur_ouvert", "south"); M(41, P + 1, 33, "chaise_bureau_renversee", "north"); lampe(41, P + 3, 31)
    M(48, P + 1, 43, "touret_cable", "south"); K(42, P + 1, 43, "t3_etagere_atelier_penchee", "north") if v.libre(42, P + 1, 43) else None
    K(39, 21, 16, "t4_sac_a_dos", "south"); K(57, 19, 57, "t3_casier_militaire_ouvert", "north")
    K(CX + 1, P + 21, CZ - 2, "t5_caisse_optiques", "south") if v.libre(CX + 1, P + 21, CZ - 2) else None; K(CX - 1, P + 21, CZ + 2, "munitions5_loot_munitions_7", "north") if v.libre(CX - 1, P + 21, CZ + 2) else None
    # ---- pont bas : magasin, pompes, groupes, abords
    A = B + 1
    ranger(v, (22, A, 19, 39, 23), ["t3_etagere_atelier@south", "t3_etagere_atelier_penchee@south", "etagere_atelier@south", "etagere_garage@south", "etabli_outils"]); ranger(v, (22, A, 20, 39, 23), ["t3_etagere_atelier_tombee"], milieu=True)
    ranger(v, (22, A, 28, 39, 43), ["t3_pupitre_commande", "armoire_electrique", "t3_armoire_electrique_ouverte", "pompe_industrielle", "pompe_industrielle", "vanne_volant"]); M(28, A, 40, "touret_cable", "south"); M(33, A, 41, "cables_au_sol", "south")
    for x in (24, 29, 34):
        M(x, A, 52, "moteur_diesel", "south")
    M(38, A, 53, "transformateur", "west") if v.libre(38, A, 53) and v.libre(39, A, 53) and v.libre(38, A, 52) else None
    ranger(v, (22, A, 48, 39, 54), ["armoire_electrique", "armoire_electrique_ouverte", "t3_jerricans_essence"])
    for x, z in ((25, 21), (35, 21), (27, 40), (36, 29), (28, 50), (36, 50)):
        lampe(x, -3, z)
    caisson(v, 43, A, 47, 6, "z", "gris", "north"); combles(v, 43, A + 3, 47, 45, -1, 52); K(44, A, 51, "t4_caisse_munitions_bois", "north")
    for x, y, z, e in ((47, A, 53, "orange_wool"), (48, A, 53, "iron_block"), (47, A + 1, 53, "orange_wool"), (47, A, 52, "spruce_slab"), (44, A, 20, "orange_wool"), (45, A, 20, "terracotta"), (45, A, 21, "orange_wool"), (52, A, 19, "iron_block"), (53, A, 19, "orange_wool"), (53, A + 1, 19, "terracotta")):
        v.pose(x, y, z, e)
    M(50, A, 53, "touret_cable", "north"); M(48, A, 20, "pompe_industrielle", "south"); M(50, A, 20, "pompe_industrielle", "south"); M(43, A, 23, "table_metal", "west")
    v.boite(41, -3, 25, 41, -3, 46, TG)
    for x, z, n in ((30, 38, "d:neon_plafonnier"), (30, 30, "d:neon_plafonnier_eteint"), (37, 38, "d:neon_decroche"), (24, 39, "d:neon_plafonnier"), (30, 21, "d:neon_plafonnier"), (31, 50, "d:neon_plafonnier")):
        v.pose(x, -3, z, n) if v.libre(x, -3, z) else None
    for x, z in ((48, 44), (48, 24), (60, 24), (62, 38)):
        v.pose(x, -1 if v.libre(x, -1, z) else -2, z, "d:lampe_urgence")
    M(53, A, 43, "sacs_sable", "west"); M(53, A, 44, "sacs_sable", "west"); M(53, A, 51, "sacs_sable", "west"); M(53, A, 52, "sacs_sable", "west"); K(53, A, 53, "t4_gilets_pare_balles", "west")
    K(68, A, 25, "t3_caisse_pieges", "west") if v.libre(68, A, 25) else None


def meubler_module(v, boite):
    """Module blindé : table de crise au centre, serveurs derrière la cloison, archives secrètes et râteliers contre les murs."""
    A = B + 1
    M, K = v.meuble, v.conteneur
    for x in (57, 58, 59, 60):
        (K if x == 58 else M)(x, A, 41, "t6_baie_serveurs_ouverte" if x == 58 else "baie_serveurs" if x != 60 else "baie_serveurs_eteinte", "south")
    K(63, A, 41, "t5_etagere_militaire", "south"); K(65, A, 41, "t5_etagere_militaire_penchee", "south"); K(67, A, 43, "t5_casier_militaire_ouvert", "west"); K(67, A, 44, "munitions5_casier_militaire", "west")
    M(59, A, 47, "table_tactique", "south"); K(61, A, 47, "t6_table_tactique", "south"); M(60, A, 46, "chaise_bureau", "south"); M(62, A, 48, "chaise_bureau_renversee", "west"); M(59, A, 49, "papiers_au_sol", "south")
    K(58, A, 53, "t6_etagere_archives", "north"); K(61, A, 53, "t6_etagere_archives_penchee", "north"); K(65, A, 53, "t6_bureau_metal", "north"); K(64, A, 50, "t6_etagere_archives_tombee", "south"); K(67, A, 50, "t6_caisse_scellee", "west"); K(67, A, 48, "t5_armoire_armes", "west")
    M(66, A, 51, "cartons_eventres", "south"); M(64, A, 45, "cables_au_sol", "south")
    for x, z in ((59, 44), (65, 47), (60, 51)):
        v.pose(x, -4, z, "d:lampe_urgence")
    salle(v, "Module blindé de la plateforme", boite)


@batiment("plateforme", "maritime", (104, 64, 66), niveau=3, zones=("plateforme",), cave=46, unique=True, variantes=1,
          note="plateforme pétrolière : accostage, trois ponts, derrick, hélisurface, torchère, quartier de vie de quatre niveaux ; salle à carte rouge au pont bas")
def plateforme(v, alea, o):
    piles(v); ponts(v); accostage(v)
    procede(v); pont_haut(v, alea); derrick(v); grue_nord(v); atelier(v); grue_sud(v); torchere(v)
    pare_feu(v); quartier(v); pont_bas(v); boite = module_blinde(v)
    bossoirs(v, 23, 28, False); chaloupe(v, 9, 22, 2); bossoirs(v, 44, 49, True)
    explosion(v, alea)
    meubler(v); meubler_module(v, boite)
    # lampes de secours là où le jour n'arrive pas (le pont bas garde des coins sombres)
    # la porte de la salle rouge se voit de loin : deux projecteurs au-dessus, une lampe devant le lecteur, un projecteur de chantier au sol
    for z in (44, 50):
        v.pose(54, -3, z, "d:projecteur[facing=west,pose=mur]")
    v.pose(53, -1, 47, "d:lampe_urgence"); v.pose(50, -1, 44, "d:lampe_urgence"); v.pose(50, B + 1, 49, "d:projecteur[facing=east,pose=sol]") if v.libre(50, B + 1, 49) else None
    eclairer(v, [((18, 1, 19, 33, 3, 54), "d:neon_plafonnier", 9), ((18, 6, 19, 33, 8, 54), "d:neon_plafonnier", 16), ((18, 11, 19, 33, 13, 54), "d:neon_plafonnier", 9), ((18, 16, 19, 33, 18, 54), "d:neon_plafonnier", 9), ((28, 21, 32, 33, 23, 41), "d:lampe_urgence", 1),
                 ((20, B + 1, 19, 39, -3, 54), "d:neon_plafonnier", 16, 3), ((56, B + 1, 41, 67, -4, 53), "d:neon_plafonnier", 4), ((41, 16, 28, 42, 18, 34), "d:lampe_urgence", 1)], seuil=7)
    eclairer(v, [((20, B + 1, 18, 69, -1, 55), "d:projecteur[facing=south,pose=plafond]", 12), ((38, 1, 15, 60, 13, 58), "d:projecteur[facing=south,pose=plafond]", 5)], seuil=5)
    completer(v, mini=6)
    v.entree(40, 61, "south", y=-16)
    v.notes["sol"] = "eau"
    mouiller(v, EAU)
    v.notes["pose"] = {"y_monde": 80, "texte": "Posée sur ses piles : fond de la mer vers y -44 du volume, dernier bloc d'eau à y -18. Rien n'est aplani, l'eau passe entre les piles."}
