"""Aides du thème militaire : rangées de meubles, escaliers en U, portes à carte, engins en plusieurs cases, toits plats, clôtures, sacs de sable."""
import math
import sys
from pathlib import Path

_ILE = Path(__file__).resolve().parent.parent
if str(_ILE) not in sys.path:
    sys.path.insert(0, str(_ILE))
import blocs as B  # noqa: E402
from blocs import avec, DEFS  # noqa: E402
from registre import batiment  # noqa: E402,F401
from volume import Volume, VEC, OPP, DROITE, GAUCHE, CONT, PROPS, cellule  # noqa: E402,F401

# ------------------------------------------------------------------------------------------------ matières (texture de côté du pack)
BETON, BETON_P, BETON_G, BETON_N = "d:beton_banche", "d:beton_piste", "d:beton_polaire", "c:beton_bunker"
CREPI, CREPI_U = "d:enduit_blanc", "d:enduit_blanc_use"
SABLE, SABLE_U = "d:enduit_sable", "d:enduit_sable_use"
SOMBRE = "polished_deepslate"                 # gris foncé uni
ARDOISE = "deepslate_tiles"
KAKI, GRIS = "d:carlingue_kaki", "d:carlingue_grise"
TOLE = "d:tole_larmee"
VITRE, VITRE_G, VITRE_N = "glass_pane", "gray_stained_glass_pane", "black_stained_glass_pane"
BRIQUE_B = "white_terracotta"                 # brique blanche
CARREAU = "quartz_block"                      # grands carreaux beiges
LINO = "smooth_stone"                         # dalles gris clair
AIR = "air"


def teinte(o):
    """(mur, mur usé, appui) d'un bâtiment de la base : sable, ou gris avec l'option {"teinte": "gris"} (montagne, côte)."""
    return ("d:enduit_gris", BETON, "d:beton_banche_dalle") if o.get("teinte") == "gris" else (SABLE, SABLE_U, "d:enduit_sable_dalle")


def colle(*blocs):
    """Plans mis côte à côte : même nombre de lignes, collés de gauche à droite."""
    if len({len(b) for b in blocs}) > 1:
        raise ValueError("plans de hauteurs différentes : %s lignes" % [len(b) for b in blocs])
    return ["".join(l) for l in zip(*blocs)]


def alea_choix(v, l):
    return l[int(v.alea.integers(len(l)))]


# ------------------------------------------------------------------------------------------------ meubles en rang
def est_cont(n):
    return n in CONT


def boite_cont(n):
    c = CONT[n]["cellules"]
    return [(min(k[i] for k in c), max(k[i] for k in c)) for i in range(3)]


def taille(n):
    """(largeur, hauteur, profondeur) d'un conteneur ou d'un prop."""
    if est_cont(n):
        return tuple(b - a + 1 for a, b in boite_cont(n))
    f = "heraliz_decors:" + n
    return tuple((B.PREVUS.get(f) or PROPS.get(f) or {}).get("taille") or (1, 1, 1))


def objet(v, x, y, z, nom, face="south", **k):
    """Pose un objet dont (x, z) est la case au fond à gauche (contre le mur) pour celui qui le regarde ; `face` : le côté qu'il montre."""
    fx, fz = VEC[face]
    rx, rz = VEC[GAUCHE[face]]
    if est_cont(nom):
        (x0, _), _, (z0, _) = boite_cont(nom)
        return v.conteneur(x - rx * x0 - fx * z0, y, z - rz * x0 - fz * z0, nom, face, **k)
    if "heraliz_decors:" + nom in DEFS and ":" not in nom:
        p = taille(nom)[2] - 1
        return v.meuble(x + fx * p, y, z + fz * p, nom, face, **k)
    e = nom
    d = DEFS[B.decouper(nom)[0]]["p"]
    if "facing" in d and "facing=" not in nom:
        e = avec(nom, facing=face)
    if not v.libre(x, y, z):
        v.avis.append("%s ne tient pas en %s : %s" % (nom, (x, y, z), v.nom_de(x, y, z)))
        return False
    v.pose(x, y, z, e)
    return True


def rang(v, x, y, z, face, *items):
    """Range des objets côte à côte le long d'un mur, de gauche à droite pour celui qui les regarde. (x, z) : première case, contre le mur.
    None : une case vide ; un entier : plusieurs ; "-nom" : ne pas avancer (objet posé au-dessus…). Renvoie la case suivante."""
    rx, rz = VEC[GAUCHE[face]]
    for it in items:
        n = 1
        if isinstance(it, int):
            n = it
        elif it is not None:
            objet(v, x, y, z, it, face)
            n = taille(it)[0] if ":" not in it and "[" not in it else 1
        x, z = x + rx * n, z + rz * n
    return x, z


def pose_si_libre(v, x, y, z, e):
    if v.dedans(x, y, z) and v.libre(x, y, z):
        v.pose(x, y, z, e)
        return True
    return False


# ------------------------------------------------------------------------------------------------ lumière
def lampes(v, y, pts, eteintes=(), cassees=(), face="south"):
    """Réglettes sous le plafond ; y : la case juste sous le plafond."""
    for i, (x, z) in enumerate(pts):
        n = "neon_plafonnier_eteint" if i in eteintes else "neon_decroche" if i in cassees else "neon_plafonnier"
        if v.libre(x, y, z):
            v.meuble(x, y, z, n, face)


# ------------------------------------------------------------------------------------------------ ouvertures
def baie(v, x0, y0, z0, x1, y1, z1, vitre=VITRE_G, casses=0):
    """Fenêtre : vitre dans le mur ; casses : nombre de carreaux manquants."""
    v.boite(x0, y0, z0, x1, y1, z1, vitre)
    pts = [(x, y, z) for x in range(min(x0, x1), max(x0, x1) + 1) for y in range(min(y0, y1), max(y0, y1) + 1) for z in range(min(z0, z1), max(z0, z1) + 1)]
    for i in v.alea.permutation(len(pts))[:casses]:
        v.pose(*pts[i], AIR)


def rangee_baies(v, face, plan, debuts, l, y0, h, vitre=VITRE_G, appui=None, linteau=None, casses=0.0, saillie=True):
    """Fenêtres alignées sur une façade. face : côté dehors ; plan : z (nord/sud) ou x (est/ouest) du mur ; debuts : première case de chacune, l : largeur.
    appui : dalle ou escalier posé dehors sous la fenêtre ; linteau : bloc du mur au-dessus."""
    dx, dz = VEC[face]
    for d in debuts:
        for k in range(l):
            x, z = (d + k, plan) if dz else (plan, d + k)
            for y in range(y0, y0 + h):
                v.pose(x, y, z, AIR if v.alea.random() < casses else vitre)
            if linteau:
                v.pose(x, y0 + h, z, linteau)
            if appui and saillie:
                e = avec(appui, facing=OPP[face], half="top") if "facing" in DEFS[B.decouper(appui)[0]]["p"] else avec(appui, type="top")
                v.pose(x + dx, y0 - 1, z + dz, e)


def parement(v, x0, z0, x1, z1, y0, y1, mat, appui=None, linteau=None, base=None, hbase=0, cotes="nsew"):
    """Peau extérieure d'un bloc autour des murs (x0..z1 : contour de la peau, un bloc hors du mur intérieur) : les baies, portes et vides du mur sont laissés
    ouverts, donc vitres en retrait d'un bloc. appui : dalle ou escalier sous chaque baie ; linteau : matière au-dessus ; base, hbase : soubassement."""
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            for z in range(z0, z1 + 1):
                f = [k for k, t in (("w", x == x0), ("e", x == x1), ("n", z == z0), ("s", z == z1)) if t]
                if not f or (len(f) == 1 and f[0] not in cotes):
                    continue
                m = base if base and y < y0 + hbase else mat
                if len(f) == 2:
                    v.pose(x, y, z, m)
                    continue
                a, b = {"w": (1, 0), "e": (-1, 0), "n": (0, 1), "s": (0, -1)}[f[0]]
                n = v.nom_de(x + a, y, z + b)
                creux = n == "minecraft:air" or "_pane" in n or "iron_bars" in n or "hinge=" in n or "glass" in n
                if creux:
                    v.pose(x, y, z, AIR)
                    d = v.nom_de(x + a, y - 1, z + b)
                    if appui and "_pane" in n and "_pane" not in d:
                        face = {"w": "east", "e": "west", "n": "south", "s": "north"}[f[0]]
                        e = avec(appui, facing=face, half="top") if "facing" in DEFS[B.decouper(appui)[0]]["p"] else avec(appui, type="top")
                        v.pose(x, y - 1, z, e)
                else:
                    d = v.nom_de(x + a, y - 1, z + b)
                    v.pose(x, y, z, linteau if linteau and "_pane" in d and "_pane" not in n else m)


def ouverture(v, x0, y0, z0, x1, y1, z1):
    v.vide(x0, y0, z0, x1, y1, z1)


def porte(v, x, y, z, bloc="b:metal_door", face="south", charniere="left", ouverte=False, sol=None):
    v.porte(x, y, z, bloc, face, charniere, ouverte)
    if sol:
        v.pose(x, y - 1, z, sol)


# ------------------------------------------------------------------------------------------------ escaliers
def escalier_u(v, x, y, z, h, vers="north", l=2, bloc="stone_stairs", dalle="smooth_stone", noyau="smooth_stone", garde="d:balustrade_fer", quart_haut=True, paliers=2):
    """Escalier en U dans une cage : part du plancher y (on marche à y+1) et arrive au plancher y+h. (x, z) : case de départ à gauche de celui qui monte ;
    il monte de h/2 vers `vers`, tourne à DROITE sur un palier de `paliers` cases, redescend le plan vers l'arrière. Encombrement : largeur 2*l+1, longueur h/2+paliers.
    La case d'arrivée est à droite, à côté du départ."""
    a, b = h - h // 2, h // 2
    dx, dz = VEC[vers]
    rx, rz = VEC[DROITE[vers]]

    def p(i, j):
        """i : avance ; j : vers la droite."""
        return x + dx * i + rx * j, z + dz * i + rz * j
    # dégage la cage
    for i in range(0, a + paliers):
        for j in range(2 * l + 1):
            q = p(i, j)
            for k in range(1, h + 3):
                if v.dedans(q[0], y + k, q[1]):
                    v.pose(q[0], y + k, q[1], AIR)
    # première volée
    for i in range(a):
        for j in range(l):
            q = p(i, j)
            v.pose(q[0], y + 1 + i, q[1], avec(bloc, facing=vers, half="bottom"))
            for k in range(1, i + 1):
                v.pose(q[0], y + k, q[1], noyau)
    # palier
    for i in range(a, a + paliers):
        for j in range(2 * l + 1):
            q = p(i, j)
            v.pose(q[0], y + a, q[1], dalle)
    # seconde volée (vers l'arrière)
    for i in range(b):
        for j in range(l + 1, 2 * l + 1):
            q = p(a - 1 - i, j)
            v.pose(q[0], y + a + 1 + i, q[1], avec(bloc, facing=OPP[vers], half="bottom"))
            if i and v.lire(q[0], y + a + i - 2, q[1]) < 2:          # dessous de la volée, s'il reste la place de passer dessous
                v.pose(q[0], y + a + i, q[1], avec(bloc, facing=vers, half="top"))
    if a > b:                                                        # hauteur impaire : la dernière case est déjà le plancher du dessus
        for j in range(l + 1, 2 * l + 1):
            q = p(0, j)
            v.pose(q[0], y + h, q[1], dalle)
    # mur du milieu : mince
    for i in range(0, a):
        q = p(i, l)
        for k in range(1, h + 1):
            v.pose(q[0], y + k, q[1], noyau)
        if garde and quart_haut:
            v.pose(q[0], y + h + 1, q[1], garde)


# ------------------------------------------------------------------------------------------------ portes à carte (plusieurs cases)
def porte_salle(v, x, y, z, porte_, face, nom, boite, lecteur=None):
    """Porte à carte de plusieurs cases dans un mur déjà fait, avec son lecteur, et la salle derrière (aides communes : _salles.py)."""
    from _salles import porte_a_carte, salle
    porte_a_carte(v, x, y, z, porte_, face, lecteur=lecteur)
    salle(v, nom, boite)


# ------------------------------------------------------------------------------------------------ engins et décors en plusieurs cases (blocs à nous)
def engin(v, x, y, z, nom, face="south"):
    """Pose un de nos décors à « partie ». (x, y, z) : case avant gauche (gauche de l'engin lui-même : x va vers la droite de `face`)."""
    dx, dz = VEC[DROITE[face]]
    bx, bz = VEC[OPP[face]]
    M = {"chariot_elevateur": {"avant_bas": (0, 0, 0), "avant_haut": (0, 1, 0), "arriere_bas": (0, 0, 1), "arriere_haut": (0, 1, 1)},
         "tracteur_portuaire": {"avant_gauche": (0, 0, 0), "avant_droite": (1, 0, 0), "arriere_gauche": (0, 0, 1), "arriere_droite": (1, 0, 1)},
         "voiture_accidentee": {"r%d_%s" % (r, c): (k, 0, r) for r in range(4) for k, c in enumerate("gd")},
         "lit_superpose": {"pied": (0, 0, 0), "tete": (0, 0, 1)},
         "lampadaire_tombe": {"pied": (0, 0, 0), "fut": (0, 0, -1), "tete": (0, 0, -2)},
         "camion_porte_conteneur": {**{"r%d_%s" % (r, c): (k, 0, r) for r in range(8) for k, c in enumerate("gd")},
                                    **{"h%d_%s" % (r, c): (k, 1, r) for r in range(2) for k, c in enumerate("gd")}}}[nom]
    for p, (a, b, c) in M.items():
        q = (x + dx * a + bx * c, y + b, z + dz * a + bz * c)
        if not v.libre(*q):
            v.avis.append("%s ne tient pas en %s : %s" % (nom, q, v.nom_de(*q)))
        v.pose(*q, "d:%s[facing=%s,partie=%s]" % (nom, face, p))


def lit_superpose(v, x, y, z, face="south"):
    """Lit superposé en métal, tête contre le mur : (x, z) = case du mur, `face` = vers l'allée."""
    fx, fz = VEC[face]
    engin(v, x + fx, y, z + fz, "lit_superpose", face)


def ventilation(v, x, y, z):
    """Gros groupe de toit de 2 x 2."""
    for p, (a, c) in {"no": (0, 0), "ne": (1, 0), "so": (0, 1), "se": (1, 1)}.items():
        v.pose(x + a, y, z + c, "d:grand_groupe_ventilation[partie=%s]" % p)


# ------------------------------------------------------------------------------------------------ toits plats, dehors
def terrasse(v, x0, z0, x1, z1, y, dalle="smooth_stone", acrotere=BETON, h=1, gravier="gravel", couvertine=None, saillie=0):
    """Toit plat : dalle à y, gravier dessus à l'intérieur de l'acrotère (murets de h)."""
    v.boite(x0 - saillie, y, z0 - saillie, x1 + saillie, y, z1 + saillie, dalle)
    v.murs(x0 - saillie, y + 1, z0 - saillie, x1 + saillie, y + h, z1 + saillie, acrotere)
    if couvertine:
        for x in range(x0 - saillie, x1 + saillie + 1):
            for z in (z0 - saillie, z1 + saillie):
                v.pose(x, y + h + 1, z, couvertine)
        for z in range(z0 - saillie, z1 + saillie + 1):
            for x in (x0 - saillie, x1 + saillie):
                v.pose(x, y + h + 1, z, couvertine)
    if gravier:
        v.boite(x0 - saillie, y, z0 - saillie, x1 + saillie, y, z1 + saillie, dalle)
        v.boite(x0 - saillie + 1, y, z0 - saillie + 1, x1 + saillie - 1, y, z1 + saillie - 1, gravier)
        v.boite(x0 - saillie + 1, y - 1, z0 - saillie + 1, x1 + saillie - 1, y - 1, z1 + saillie - 1, dalle)


def fondations(v, x0, z0, x1, z1, e, prof=3):
    """Murs extérieurs descendus sous le sol."""
    v.murs(x0, -prof, z0, x1, -1, z1, e)


def garde_corps(v, x, y, z, *cotes):
    """Garde-corps en métal au bord d'une case (côtés : north, east, south, west)."""
    v.pose(x, y, z, "d:garde_corps[%s]" % ",".join("%s=%s" % (c, "true" if c in cotes else "false") for c in ("north", "east", "south", "west")))


def rail(v, x0, z0, x1, z1, y, cote, e="d:garde_corps"):
    """Ligne de garde-corps au bord `cote` des cases de (x0, z0) à (x1, z1)."""
    for x in range(min(x0, x1), max(x0, x1) + 1):
        for z in range(min(z0, z1), max(z0, z1) + 1):
            anc = v.nom_de(x, y, z)
            c = [cote] + ([k for k in ("north", "east", "south", "west") if "garde_corps" in anc and k + "=true" in anc])
            garde_corps(v, x, y, z, *c)


def rampe(v, x, y, z, vers, n, cote):
    """Garde-corps fin le long d'une volée de n marches : (x, y, z) première marche, `cote` : bord de la marche."""
    dx, dz = VEC[vers]
    for i in range(n):
        garde_corps(v, x + dx * i, y + 1 + i, z + dz * i, cote)


def retirer(v, *cases):
    """Enlève en entier ce qui est posé en (x, y, z) (meuble, conteneur et son butin) : place libre."""
    from _degats import enlever
    for x, y, z in cases:
        enlever(v, x, y, z)


def changer(v, nom, *cases):
    """Remplace ce qui est posé en (x, y, z) par `nom`, tourné pareil, dans la même emprise."""
    from _degats import enlever
    for x, y, z in cases:
        f = B.decouper(v.nom_de(x, y, z))[1].get("facing", "south")
        enlever(v, x, y, z)
        (v.conteneur if est_cont(nom) else v.meuble)(x, y, z, nom, f)


def part_neuve(v):
    """Part du butin posée dans les meubles neufs (de 0 à 1)."""
    return sum("prop" in CONT[l[3]] for l in v.loot) / max(1, len(v.loot))


def echelle(v, x, y0, y1, z, face, bloc="ladder"):
    """Échelle contre le mur derrière elle ; face : côté d'où l'on grimpe."""
    for y in range(y0, y1 + 1):
        v.pose(x, y, z, avec(bloc, facing=face))


def hors_jeu(v, x0, y0, z0, x1, y1, z1):
    """Dessus d'objets où personne ne monte (poutres, ponts roulants, avions) : l'air posé juste au-dessus redevient « rien », le contrôle ne les prend plus pour des pièces."""
    for y in range(max(y0, 2 - v.cave), y1 + 1):
        for z in range(z0, z1 + 1):
            for x in range(x0, x1 + 1):
                if v.lire(x, y, z) == 1 and v.lire(x, y - 1, z) > 1:
                    v.pose(x, y, z, 0)


def sacs(v, pts, y=1, h=1):
    """Murets de sacs de sable (blocs pleins) : pts = [(x, z), …]."""
    for x, z in pts:
        for k in range(h):
            v.pose(x, y + k, z, "c:sacs_sable")


def ligne(x0, z0, x1, z1):
    """Cases d'une droite (Bresenham)."""
    n = max(abs(x1 - x0), abs(z1 - z0))
    return [(round(x0 + (x1 - x0) * i / max(n, 1)), round(z0 + (z1 - z0) * i / max(n, 1))) for i in range(n + 1)]


def disque(cx, cz, r, creux=False, e=0.35):
    """Cases d'un disque (ou de son bord)."""
    R = int(math.ceil(r)) + 1
    pts = [(x, z) for x in range(int(cx) - R, int(cx) + R + 1) for z in range(int(cz) - R, int(cz) + R + 1) if math.hypot(x - cx, z - cz) <= r + e - 0.35 + 1e-9]
    if creux:
        s = set(pts)
        pts = [(x, z) for x, z in pts if any((x + a, z + b) not in s for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)))]
    return pts


def cylindre(v, cx, cz, r, y0, y1, e, creux=True, fond=None, haut=None):
    for y in range(y0, y1 + 1):
        for x, z in disque(cx, cz, r, creux):
            v.pose(x, y, z, e)
    if fond:
        for x, z in disque(cx, cz, r):
            v.pose(x, y0, z, fond)
    if haut:
        for x, z in disque(cx, cz, r):
            v.pose(x, y1, z, haut)


def cuve_couchee(v, a0, a1, y, c, axe="x", mat=GRIS, esc=GRIS + "_escalier", frettes=(), fmat=SOMBRE, creux=()):
    """Cylindre couché de 5 de diamètre, arrondi par des escaliers : de a0 à a1 le long de `axe`, axe du cylindre à la hauteur y et à la position c en travers.
    frettes : tranches cerclées de fmat ; creux : tranches vidées de l'intérieur (cuve ouverte)."""
    for a in range(a0, a1 + 1):
        for d in range(-2, 3):
            for h in range(-2, 3):
                x, z = (a, c + d) if axe == "x" else (c + d, a)
                coin_ = abs(d) == 2 and abs(h) == 2
                if a in creux and abs(d) < 2 and abs(h) < 2:
                    v.pose(x, y + h, z, AIR)
                elif coin_:
                    f = ("south" if d < 0 else "north") if axe == "x" else ("east" if d < 0 else "west")
                    v.pose(x, y + h, z, "%s[facing=%s,half=%s]" % (esc, f, "bottom" if h > 0 else "top"))
                else:
                    v.pose(x, y + h, z, fmat if a in frettes else mat)


def cone(v, x, y, z, haut=5, mat=GRIS, base=SOMBRE):
    """Coiffe ou ogive debout, 3 de large à la base, arrondie par des escaliers ; (x, y, z) : case du milieu en bas."""
    v.boite(x - 1, y, z - 1, x + 1, y, z + 1, base)
    v.boite(x - 1, y + 1, z - 1, x + 1, y + haut - 3, z + 1, mat)
    k = y + haut - 2
    for dx in (-1, 0, 1):
        for dz in (-1, 0, 1):
            f = {(-1, 0): "east", (1, 0): "west"}.get((dx, dz), "south" if dz < 0 else "north")
            v.pose(x + dx, k, z + dz, mat if (dx, dz) == (0, 0) else "%s_escalier[facing=%s,half=bottom]" % (mat, f))
    v.pose(x, k + 1, z, mat)
    v.pose(x, k + 2, z, mat + "_dalle[type=bottom]")


def ogive(v, x, y, z, mat=KAKI, base=SOMBRE):
    """Ogive effilée de quatre blocs de haut sur son plateau : corps en croix, arrondi par quatre escaliers ; (x, y, z) : case du milieu en bas."""
    for a, b, f in ((-1, 0, "east"), (1, 0, "west"), (0, -1, "south"), (0, 1, "north")):
        v.pose(x + a, y, z + b, "%s[facing=%s,half=top]" % ("polished_deepslate_stairs", f))
        v.pose(x + a, y + 1, z + b, "%s_escalier[facing=%s,half=bottom]" % (mat, f))
    v.pose(x, y, z, base)
    v.boite(x, y + 1, z, x, y + 2, z, mat)
    v.pose(x, y + 3, z, mat + "_dalle[type=bottom]")


def hazard(v, x0, y, z0, x1, z1):
    """Bande de sol jaune et noire."""
    v.boite(x0, y, z0, x1, y, z1, "magenta_concrete")


# ------------------------------------------------------------------------------------------------ étages dessinés en texte
SENS = {"n": "north", "s": "south", "e": "east", "w": "west"}
_ENGINS = ("chariot_elevateur", "tracteur_portuaire", "voiture_accidentee", "lit_superpose", "lampadaire_tombe", "camion_porte_conteneur")
_PARTIES = {"chariot_elevateur": (1, 2, 2), "tracteur_portuaire": (2, 1, 2), "voiture_accidentee": (2, 1, 4), "lit_superpose": (1, 1, 2), "camion_porte_conteneur": (2, 2, 8)}


def coin(v, x, y, z, nom, face="south", **k):
    """Pose un objet dont (x, z) est le coin nord-ouest de l'emprise au sol, quel que soit son sens."""
    if nom in _ENGINS:
        l, _, p = _PARTIES[nom]
        dx, dz = VEC[DROITE[face]]
        bx, bz = VEC[OPP[face]]
        pts = [(dx * a + bx * c, dz * a + bz * c) for a in range(l) for c in range(p)]
        engin(v, x - min(q[0] for q in pts), y, z - min(q[1] for q in pts), nom, face)
        return True
    if est_cont(nom):
        pts = [cellule(c, face) for c in CONT[nom]["cellules"]]
        return v.conteneur(x - min(q[0] for q in pts), y, z - min(q[2] for q in pts), nom, face, **k)
    if ":" not in nom and "[" not in nom and "heraliz_decors:" + nom in DEFS:
        t = taille(nom)
        pts = [cellule((i, j, -q), face) for i in range(t[0]) for j in range(t[1]) for q in range(t[2])]
        return v.meuble(x - min(q[0] for q in pts), y, z - min(q[2] for q in pts), nom, face, **k)
    return objet(v, x, y, z, nom, face)


def semer(v, y, liste):
    """Pose une liste (x, z, nom, sens) à la hauteur y, seulement là où la place est libre."""
    for x, z, n, f in liste:
        if v.dedans(x, y, z) and v.libre(x, y, z):
            coin(v, x, y, z, n, f)


def _objets(v, x, y, z, desc):
    """desc : « nom sens [hauteur] ; … » (sens n s e w ; hauteur : au-dessus du plancher, 1 par défaut)."""
    for d in desc.split(";"):
        m = d.split()
        if not m:
            continue
        coin(v, x, y + (int(m[2]) if len(m) > 2 else 1), z, m[0], SENS[m[1]] if len(m) > 1 else "south")


def _facade(lignes, murs):
    """Un bout de cloison (« + ») pris dans le mur du pourtour devient du mur, sinon la matière de la cloison ressort en façade."""
    if len({len(q) for q in lignes}) != 1:
        return lignes                                                # etage() dira quelle ligne est trop courte
    g, H, W = [list(q) for q in lignes], len(lignes), len(lignes[0])
    for j in range(H):
        for i in range(W):
            if lignes[j][i] != "+":
                continue
            if i in (0, W - 1) and 0 < j < H - 1 and lignes[j - 1][i] in murs and lignes[j + 1][i] in murs:
                g[j][i] = "#"
            elif j in (0, H - 1) and 0 < i < W - 1 and lignes[j][i - 1] in murs and lignes[j][i + 1] in murs:
                g[j][i] = "#"
    return ["".join(q) for q in g]


def etage(v, y, h, lignes, leg=None, x0=0, z0=0, mur=CREPI, cloison=None, sol=LINO, sols=(), vitre=VITRE_G, porte="b:door_office", portes=None, allege=1, hv=2,
          plafond=None, lum=0.6, pas=5, casse=0.0, linteau=None, passage=None, bas=None, hbas=1):
    """Un étage dessiné en texte : une lettre par case. y : plancher ; h : hauteur libre (le plafond est à y+h+1).
    « # » mur dehors, « + » cloison, « = » fenêtre (allège, hv de haut), « % » vitrage de plein pied, « ^v<> » porte (sens de sortie), « o » passage ouvert,
    « . » et « , » sol, espace : rien. bas : matière du bas des cloisons (hbas rangées), pour un mur peint en deux tons. Les autres signes sont expliqués par leg : « nom sens [hauteur] ; … » (coin nord-ouest de l'objet)."""
    leg, portes = leg or {}, portes or {}
    cloison = cloison or mur
    lignes = _facade(lignes, "#=%^v<>" + "".join(portes))
    W = len(lignes[0])
    for j, l in enumerate(lignes):
        if len(l) != W:
            raise ValueError("%s, plancher %d, ligne %d : %d signes au lieu de %d : %s" % (v.nom, y, j, len(l), W, l))
    carte = {(x0 + i, z0 + j): c for j, l in enumerate(lignes) for i, c in enumerate(l)}
    plein = "#+=%"
    PO = "^v<>"
    ouvert = "" if "o" in leg else "o"                               # « o » dans la légende : un objet, pas un passage
    passage = passage or min(h, 3)
    for (x, z), c in carte.items():
        if c == " ":
            continue
        if c in "#=%":
            v.boite(x, y, z, x, y + h, z, mur)
        elif c == "+":
            v.boite(x, y, z, x, y + h, z, cloison)
            if bas:
                v.boite(x, y + 1, z, x, y + hbas, z, bas)
        elif c in PO or c in portes or c == ouvert:
            voisins = [carte.get((x + a, z + b), " ") for a, b in VEC.values()]
            m = mur if sum(q in "#=%" for q in voisins) >= 1 and "+" not in voisins else cloison
            v.boite(x, y, z, x, y + h, z, m)
            v.pose(x, y, z, sol)
            v.vide(x, y + 1, z, x, y + (passage if c == ouvert else 2), z)
        else:
            v.pose(x, y, z, sol)
            v.vide(x, y + 1, z, x, y + h, z)
        if c == "=":
            for k in range(allege, allege + hv):
                v.pose(x, y + 1 + k, z, AIR if v.alea.random() < casse else vitre)
            if linteau and allege + hv < h:
                v.pose(x, y + 1 + allege + hv, z, linteau)
        elif c == "%":
            for k in range(0, min(h, allege + hv)):
                v.pose(x, y + 1 + k, z, AIR if v.alea.random() < casse else vitre)
    for a in sols:                                                   # (x0, z0, x1, z1, matière) : cases de sol seulement
        for x in range(a[0], a[2] + 1):
            for z in range(a[1], a[3] + 1):
                if carte.get((x, z), " ") not in plein + " ":
                    v.pose(x, y, z, a[4])
    if plafond:
        for (x, z), c in carte.items():
            if c != " ":
                v.pose(x, y + h + 1, z, plafond)
    # portes
    for (x, z), c in carte.items():
        if c in PO or c in portes:
            if c in portes:
                bloc, face = portes[c].split()[:2]
                face = SENS[face]
                ouv = portes[c].endswith("ouverte")
            else:
                bloc, face, ouv = porte, {"^": "north", "v": "south", "<": "west", ">": "east"}[c], False
            dx, dz = VEC[DROITE[face]]
            dr, ga = carte.get((x + dx, z + dz)) == c, carte.get((x - dx, z - dz)) == c
            v.porte(x, y + 1, z, bloc, face, "right" if ga and not dr else "left", ouv)
    # lampes : par pièce, alignées
    if lum is not None:
        vus = set()
        for d, c in carte.items():
            if d in vus or c in plein + " " or c in PO or c in portes:
                continue
            pile, pc = [d], []
            vus.add(d)
            while pile:
                q = pile.pop()
                pc.append(q)
                for a, b in VEC.values():
                    n = (q[0] + a, q[1] + b)
                    cc = carte.get(n, " ")
                    if n not in vus and cc not in plein + " " and cc not in PO and cc not in portes:
                        vus.add(n)
                        pile.append(n)
            if len(pc) < 3:
                continue
            s = set(pc)
            xs, zs = [q[0] for q in pc], [q[1] for q in pc]
            a0, a1, b0, b1 = min(xs), max(xs), min(zs), max(zs)
            nx, nz = max(1, round((a1 - a0 + 1) / pas)), max(1, round((b1 - b0 + 1) / pas))
            for i in range(nx):
                for k in range(nz):
                    p = (int(a0 + (a1 - a0 + 1) * (i + .5) / nx), int(b0 + (b1 - b0 + 1) * (k + .5) / nz))
                    if p in s and v.lire(p[0], y + h, p[1]) == 1:
                        r = v.alea.random()
                        n = "neon_plafonnier" if r < lum else "neon_decroche" if r > 0.93 else "neon_plafonnier_eteint"
                        v.meuble(p[0], y + h, p[1], n, "south" if a1 - a0 >= b1 - b0 else "east")
    # objets
    for (x, z), c in carte.items():
        if c in leg:
            _objets(v, x, y, z, leg[c])
    return carte


# ------------------------------------------------------------------------------------------------ voûtes en tôle (hangars, abris)
def profil(R, H, n=2.0):
    """Hauteur de la voûte (rangée du haut, à partir de 1) pour chaque écart à l'axe de 0 à R."""
    return [max(1, int(round(H * (1 - min(1.0, (d / (R + 0.35)) ** n)) ** (1 / n)))) for d in range(R + 1)]


def arche(v, cx, y0, z0, z1, R, H, mat, n=2.0, axe="z", vide=True, ajour=None):
    """Voûte (coque d'un bloc, angles adoucis en escaliers) : cx axe, y0 sol (la voûte part de y0+1), R demi-largeur, H hauteur. axe : sens du faîtage.
    ajour(d, y, z) -> matière de remplacement (verrière, trou) ou None."""
    h = profil(R, H, n)
    esc = DEFS.get(B.decouper(mat + ("_escalier" if mat.startswith("d:") else "_stairs"))[0]) is not None
    e = mat + ("_escalier" if mat.startswith("d:") else "_stairs")

    def q(a, z):
        return (a, z) if axe == "z" else (z, a)
    for z in range(z0, z1 + 1):
        for d in range(-R, R + 1):
            a = abs(d)
            ht = h[a]
            hv = h[a + 1] if a < R else 0                            # hauteur du voisin vers le dehors
            for y in range(1, ht + 1):
                x_, z_ = q(cx + d, z)
                if y > hv or y == ht:
                    m = mat
                    if y == ht and hv < ht and esc and a:
                        f = ("west" if d > 0 else "east") if axe == "z" else ("north" if d > 0 else "south")
                        m = avec(e, facing=f, half="bottom")
                    if ajour:
                        m = ajour(d, y, z) or m
                    v.pose(x_, y0 + y, z_, m)
                elif vide:
                    v.pose(x_, y0 + y, z_, AIR)
    return h


def pignon(v, cx, y0, z, R, H, mat, n=2.0, axe="z", bord=None):
    """Mur plein qui ferme la voûte ; bord : matière de la rangée du tour."""
    h = profil(R, H, n)
    for d in range(-R, R + 1):
        a = abs(d)
        for y in range(1, h[a] + 1):
            hv = h[a + 1] if a < R else 0
            m = bord if bord and (y > hv or y == h[a]) else mat
            v.pose(*((cx + d, y0 + y, z) if axe == "z" else (z, y0 + y, cx + d)), m)
    return h


def nervure(v, cx, y0, z, R, H, mat, n=2.0, axe="z"):
    """Arc en saillie d'un bloc par-dessus la voûte."""
    h, g = profil(R, H, n), profil(R + 1, H + 1, n)
    e = mat + ("_escalier" if mat.startswith("d:") else "_stairs")
    for d in range(-R - 1, R + 2):
        a = abs(d)
        hv = g[a + 1] if a < R + 1 else 0
        for y in range((h[a] if a <= R else 0) + 1, g[a] + 1):
            m = mat
            if y == g[a] and hv < y and a:
                m = avec(e, facing=("west" if d > 0 else "east") if axe == "z" else ("north" if d > 0 else "south"), half="bottom")
            v.pose(*((cx + d, y0 + y, z) if axe == "z" else (z, y0 + y, cx + d)), m)


def butte(v, x0, z0, x1, z1, h, pente=0.8, mat="d:sable_tasse", couche="d:couche_sable_tasse", garder=lambda x, z: False, bosses=0.7, dessus=None):
    """Butte de terre autour et par-dessus un ouvrage : plateau x0..z1 à la hauteur h (en blocs, peut être fractionnaire), pente douce autour (couches fines).
    Ne remplit que les cases jamais posées ; garder(x, z) : cases laissées telles quelles ; dessus : dernier bloc plein (herbe sur terre)."""
    g = v.alea.normal(size=(12, 12))
    for z in range(v.p):
        for x in range(v.l):
            if garder(x, z):
                continue
            d = math.hypot(max(x0 - x, 0, x - x1), max(z0 - z, 0, z - z1))
            u, w = x / 8.0, z / 8.0
            i, j = int(u) % 11, int(w) % 11
            b = (g[j, i] * (1 - u % 1) + g[j, i + 1] * (u % 1)) * (1 - w % 1) + (g[j + 1, i] * (1 - u % 1) + g[j + 1, i + 1] * (u % 1)) * (w % 1)
            t = h - max(0.0, d - 0.5) * pente + b * bosses * min(1.0, d / 3.0) + 1            # dessus du sol
            if t <= 1.05:
                continue
            n = int(math.floor(t))
            for y in range(0, n):
                if v.dedans(x, y, z) and v.lire(x, y, z) == 0:
                    v.pose(x, y, z, dessus if dessus and y == n - 1 else mat)
            q = int(round((t - n) * 8))
            if q and v.dedans(x, n, z) and v.lire(x, n, z) == 0 and v.lire(x, n - 1, z) == B.ID(dessus or mat):
                v.pose(x, n, z, "%s[niveau=%d]" % (couche, min(q, 7)) if q < 8 else dessus or mat)


def nervures(v, x0, z0, x1, z1, y, h, pas=6, axe="z", e=BETON, debut=None):
    """Poutres sous plafond et pilastres engagés d'une grande salle (intérieur donné, coins compris ; y : plancher, h : hauteur libre), tous les `pas` blocs.
    axe : sens des poutres. Ne prend que les cases vides ; une travée où pend une lampe est décalée d'un bloc."""
    a0, a1 = (x0, x1) if axe == "z" else (z0, z1)
    b0, b1 = (z0, z1) if axe == "z" else (x0, x1)
    c = lambda a, b: (a, b) if axe == "z" else (b, a)  # noqa: E731
    k = a0 + (pas - 1 if debut is None else debut)
    while k < a1:
        for a in (k, k + 1, k - 1):
            if all(v.lire(c(a, b)[0], y + h, c(a, b)[1]) == 1 for b in range(b0, b1 + 1)):
                for b in range(b0, b1 + 1):
                    v.pose(c(a, b)[0], y + h, c(a, b)[1], e)
                for b in (b0, b1):
                    x, z = c(a, b)
                    if all(v.lire(x, yy, z) == 1 for yy in range(y + 1, y + h)) and not any("hinge" in v.nom_de(x + dx, y + 1, z + dz) or v.lire(x + dx, y + 1, z + dz) == 1 and v.lire(x + dx, y + h, z + dz) > 1 for dx, dz in VEC.values()):
                        v.boite(x, y + 1, z, x, y + h - 1, z, e)
                break
        k += pas


def loger(v, w, dx, dy, dz):
    """Colle un Volume entier (blocs, butin, données, notes) dans un plus grand, coin en (dx, dy, dz)."""
    v.coller(w, dx, dy, dz)
    v.avis += w.avis
    d = (dx, dy, dz)
    for k, n in w.notes.items():
        if isinstance(n, list):
            v.notes.setdefault(k, []).extend([{**e, "p": [a + b for a, b in zip(e["p"], d)]} if isinstance(e, dict) and "p" in e else e for e in n])
        elif k == "salle":
            m = dict(n)
            for q in ("porte", "lecteur"):
                if q in m:
                    m[q] = [a + b for a, b in zip(m[q], d)]
            if "boite" in m:
                m["boite"] = [a + b for a, b in zip(m["boite"], d + d)]
            v.notes[k] = m
        else:
            v.notes[k] = n


# ------------------------------------------------------------------------------------------------ dégâts au choix, ceintures, soubassements
def abimer(v, o, *actions):
    """o["degats"] de 0 à 3 : lance autant d'actions de la liste (fonctions sans argument), dans l'ordre."""
    for f in actions[:int(o.get("degats", 0))]:
        f()


def bandeau(v, x0, z0, x1, z1, y, e):
    """Ceinture de blocs (contour donné) à la hauteur y."""
    v.murs(x0, y, z0, x1, y, z1, e)


def socle(v, x0, z0, x1, z1, e, haut=1, prof=3, de=None):
    """Soubassement : remplace la matière `de` (celle du mur) par `e` sur les rangées 0 à haut, et descend les fondations."""
    v.murs(x0, -prof, z0, x1, -1, z1, e)
    pareil = None if de is None else {B.etat(k).split("[")[0] for k in ([de] if isinstance(de, str) else de)}
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            if x in (x0, x1) or z in (z0, z1):
                for y in range(0, haut + 1):
                    if v.lire(x, y, z) > 1 and (pareil is None or B.base(v.lire(x, y, z)) in pareil):
                        v.pose(x, y, z, e)
