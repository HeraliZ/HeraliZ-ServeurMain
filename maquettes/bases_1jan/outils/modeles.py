"""Proposition de petits modèles 3D pour la sécurité des bases (1/01) : boîtier mural, fusibles, décodeurs, alarme, panneau « Terrain à prendre ».

Formes et peinture : l'atelier du dépôt (modules/monde/outils/rue2). Repère : x à droite, y en haut, z vers celui qui regarde, en points (16 = 1 bloc).
Une seule règle à retenir pour le joueur : la bague de couleur dit la taille, sur le fusible comme sur le décodeur (vert petit, jaune moyen, rouge gros).

    python maquettes/bases_1jan/outils/modeles.py         écrit les modèles dans maquettes/bases_1jan/modeles (lus par nos aperçus seulement, pas par le jeu)"""
import json
import sys
from pathlib import Path

ICI = Path(__file__).resolve().parent
RACINE = ICI.parents[2]
sys.path[:0] = [str(RACINE / "modules/monde/outils/rue2"), str(RACINE / "modules/monde/outils/meubles")]
from outils_rue2 import *  # noqa: E402,F401,F403
import atelier_meubles as A  # noqa: E402

ICI = Path(__file__).resolve().parent                                  # (le nom vient aussi de l atelier importé)
ASSETS = ICI.parent / "modeles"
MOD = "maquette_bases"
VERT, JAUNE_, ROUGE_ = "#4f9a3d", "#d8a41c", "#b93226"
TAILLES = {"petit": VERT, "moyen": JAUNE_, "gros": ROUGE_}
COFFRET = "#5e6550"                                                    # vert armée passé, comme nos meubles militaires
MIENS = []


def modele(nom, cases=(1, 1, 1), **k):
    def deco(f):
        MIENS.append(nom)
        return A.meuble(nom, cases, matiere="metal", noms=(nom, nom, nom), **k)(f)
    return deco


def bande_danger(T, y0, y1, pas=1.7):
    d = T.rect(0, y0, T.w, y1)
    T.mettre(d, "#c9982a", 1, haut=0.02)
    T.c = np.where(((d < 0) & (((T.s + T.t) / pas) % 2 < 1))[..., None], hexa("#1b1b1c"), T.c)


# ------------------------------------------------------------------------------------------------ fusibles
def fusible(o, taille, C, L, r, N=8, D=10, cle=None, axe=(0, 1, 0), pose=False):
    """Cartouche : corps de céramique crème, deux bouts de laiton, une bague de couleur ; un seul tube, tout est peint."""
    coul = TAILLES[taille]

    def corps(T):
        T.fond("#ddd4bf"); voile(T, 0.10, 31); T.grain(0.03, 7, 32, 2)
        b = L * 0.20
        for y0, y1 in ((0, b), (T.h_ - b, T.h_)):
            T.mettre(T.rect(-1, y0, T.w + 1, y1), "#b98a45", 1, haut=0.05, rond=0.05, brillant=0.6)
            for k in (0.25, 0.75): T.mettre(np.abs(T.t - (y0 + (y1 - y0) * k)) - 0.05 * r, "#6d4a1e", 0.8)
        T.mettre(T.rect(-1, L * 0.40, T.w + 1, L * 0.60), coul, 1, haut=0.03)
        T.mettre(np.abs(np.abs(T.t - L * 0.5) - L * 0.10) - 0.04 * r, "#1c1c1c", 0.5)
        T.crasse(0.16, 33, 1.1, 0.4)

    def bout(T):
        T.fond("#c4974f"); voile(T, 0.12, 34); d = T.disque(T.w / 2, T.h_ / 2, r * 0.45); T.mettre(np.abs(d) - 0.06 * r, "#6d4a1e", 0.9); T.b += 0.4
    C, a = np.asarray(C, float), np.asarray(axe, float)
    o.cylindre(C, a, [(r, L), (r, 0)], N, corps, D=D, cle=cle or ("corps", taille), haut=bout, bas=None if pose else bout, garder=(lambda k: k in (0, 1, N - 1)) if pose else None)


def gros_lames(o, x, y, z, L, r):
    """Le gros fusible a deux lames de cuivre, comme un fusible d'usine."""
    def lame(T): acier(T, "#b5773f", 41, "t", 0.5); T.mettre(T.disque(T.w / 2, T.h_ / 2, 0.45), "#2a1c10", 1, haut=-0.05)
    for y0, y1 in ((y + L, y + L + 2.2), (y - 2.2, y)):
        o.boite((x - 1.1, y0, z - 0.3), (x + 1.1, y1, z + 0.3), lame, "agdrhb", D=8, cle="lame")


@modele("fusible_petit")
def fusible_petit(o): fusible(o, "petit", (8, 0.1, 8), 5.2, 1.15, 6)


@modele("fusible_moyen")
def fusible_moyen(o): fusible(o, "moyen", (8, 0.1, 8), 8.0, 1.9, 8)


@modele("fusible_gros")
def fusible_gros(o): fusible(o, "gros", (8, 2.3, 8), 9.6, 2.7, 8); gros_lames(o, 8, 2.3, 8, 9.6, 2.7)


# ------------------------------------------------------------------------------------------------ boîtier de sécurité
def boitier(o, plein=(), ouvert=True):
    """Coffret mural de 12 x 14 x 5 : porte ouverte, neuf porte-fusibles. plein : taille de chaque fusible posé (None : place vide)."""
    m = avec(peinture, COFFRET, 51, 0.30, 0.14); x0, x1, y0, y1, z1, e = 1.6, 14.4, 1.0, 15.2, 5.0, 0.7
    ok = any(plein)

    def cote(T): m(T); contour(T, 0.45, 0.10, 0.25)
    def dessus(T): m(T); poussiere(T, 0.35, 52)
    def cadre(T):
        m(T); T.a = np.minimum(T.a, 1 - T.m(T.rect(e, e, T.w - e, T.h_ - e), 0.1))

    def platine(T):
        tole(T, "#4c5355", 53, 0.1); T.ombre_bord(0.5, 1.0)
        # bandeau du haut : titre et trois voyants
        T.mettre(T.rect(0.5, 0.5, T.w - 0.5, 2.7, 0.15), "#c6c0ae", 1, haut=0.05, rond=0.05)
        T.texte("SÉCURITÉ", 3.7, 1.62, 0.85, "#1d1f20")
        for k in range(3):
            voyant(T, T.w - 1.5 - 1.1 * (2 - k), 1.6, 0.32, "#63d45c" if ok else "#d23a2c", ok or k == 0)
        # neuf porte-fusibles : une gouttière noire, deux griffes de laiton
        for i in range(9):
            cx, cy = T.w / 2 + (i % 3 - 1) * 3.5, 4.7 + (i // 3) * 3.25
            T.mettre(T.rect(cx - 1.15, cy - 1.4, cx + 1.15, cy + 1.4, 0.15), "#101112", 1, haut=-0.10, rond=0.1)
            for s in (-1, 1): T.mettre(T.rect(cx - 0.75, cy + s * 1.08 - 0.25, cx + 0.75, cy + s * 1.08 + 0.25, 0.05), "#a87d3e", 1, haut=0.08, rond=0.08, brillant=0.5)
        bande_danger(T, T.h_ - 0.9, T.h_)
    # caisse : flancs, dessus, dessous, bord percé, dedans
    o.boite((x0, y0, 0), (x1, y1, z1), m, "gdhb", g=(cote, {"D": 5}), d=(cote, {"D": 5}), h=(dessus, {"D": 5}), b=(m, {"D": 2}), D=4)
    ajouree(o.plan([(x0, y1, z1), (x1, y1, z1), (x1, y0, z1), (x0, y0, z1)], cadre, D=7))
    n = len(o.faces)
    o.boite((x0 + e, y0 + e, 1.2), (x1 - e, y1 - e, z1), (avec(tole, "#4a4f45", 54, 0.1), {"ao": 0.6}), "gdhb", D=3, cle="dedans")
    for f in o.faces[n:]: f.tl = f.tl + f.eu * f.w; f.eu = -f.eu; f.n = -f.n
    o.plan([(x0 + e, y1 - e, 1.2), (x1 - e, y1 - e, 1.2), (x1 - e, y0 + e, 1.2), (x0 + e, y0 + e, 1.2)], platine, D=12)
    L = x1 - x0 - 2 * e
    for i, t in enumerate(plein):
        if t:
            cx, cy = x0 + e + L / 2 + (i % 3 - 1) * 3.5, y1 - e - 4.7 - (i // 3) * 3.25
            fusible(o, t, (cx, cy - 1.3, 2.15), 2.6, 0.95, 6, 11, cle=("petit_" + t,), pose=True)
    # porte battante, ouverte à gauche
    def porte(T):
        m(T); contour(T, 0.45, 0.12, 0.35); danger(T, T.w / 2, 4.4, 2.8); plaque(T, 2.4, 8.0, T.w - 2.4, 10.2, 55)
        T.mettre(T.rect(T.w - 1.5, 6.0, T.w - 0.8, 8.0, 0.2), "#1e2021", 1, haut=0.2, rond=0.2); bande_danger(T, T.h_ - 1.7, T.h_ - 0.5)
    def dos(T):
        tole(T, "#4b5042", 56, 0.1); contour(T, 0.6, 0.12, 0.35); T.mettre(T.rect(2.2, 2.0, T.w - 2.2, 7.6, 0.1), "#ddd6c2", 0.95, haut=0.02); lignes(T, 2.7, 2.6, T.w - 2.7, 7.2, 0.7, g=57)
    with o.place(x0, 0, z1, ry=-112 if ouvert else 0):
        w = x1 - x0
        o.boite((0, y0, 0), (w, y1, 0.6), m, "argdhb", a=(porte, {"D": 7}), r=(dos, {"D": 6}), D=3, cle="battant")
    # gaine du câble vers le sol
    tube(o, (8, -0.05, 1.5), (8, y0, 1.5), 0.7, avec(caoutchouc), 4, 4)


@modele("boitier_vide")
def boitier_vide(o): boitier(o)


@modele("boitier_plein")
def boitier_plein(o): boitier(o, ["petit", "petit", "petit", "moyen", "moyen", "moyen", "gros", "gros", "gros"])


# ------------------------------------------------------------------------------------------------ décodeurs
def coque(T, coul="#2c2f31", g=61):
    plastique(T, coul, g, 0.2, 0.6); contour(T, 0.25, 0.08, 0.3)


def ecran(T, x0, y0, x1, y1, lignes_, teinte="#7dff8a", h=0.9):
    T.mettre(T.rect(x0 - 0.3, y0 - 0.3, x1 + 0.3, y1 + 0.3, 0.2), "#0c0d0d", 1, haut=0.06, rond=0.1)
    T.mettre(T.rect(x0, y0, x1, y1, 0.08), "#11301c", 1, haut=-0.05, rond=0.05)
    for i, t in enumerate(lignes_): T.texte(t, (x0 + x1) / 2, y0 + (y1 - y0) * (i + 0.5) / len(lignes_), h, teinte)


def touches(T, x0, y0, x1, y1, nx, ny, coul="#6d7272"):
    for i in range(nx):
        for j in range(ny):
            a, b = x0 + (x1 - x0) * i / nx, y0 + (y1 - y0) * j / ny
            T.mettre(T.rect(a + 0.15, b + 0.15, a + (x1 - x0) / nx - 0.15, b + (y1 - y0) / ny - 0.15, 0.12), coul, 1, haut=0.12, rond=0.15)


def decodeur(o, taille, dx=0, dy=0, dz=0, branche=False):
    """Décodeurs. branche : pinces tirées vers le coffret derrière lui (pour le raid)."""
    c = TAILLES[taille]
    with o.place(dx, dy, dz):
        if taille == "petit":
            def face(T):
                coque(T); ecran(T, 0.8, 1.0, T.w - 0.8, 3.2, ["47••"], h=1.05); T.mettre(T.rect(0, 3.9, T.w, 4.5), c, 1); touches(T, 0.7, 5.0, T.w - 0.7, T.h_ - 0.7, 3, 3)
            o.boite((5.4, 0.2, 6.6), (10.6, 9.4, 8.8), coque, "agdrhb", a=(face, {"D": 11}), D=5); tube(o, (9.6, 9.4, 7.6), (9.6, 12.2, 7.6), 0.35, avec(caoutchouc), 4, 5, "b")
            pinces = ((6.6, 0.4, 7.4), (8.8, 0.4, 7.4))
        elif taille == "moyen":
            def face(T):
                coque(T, "#3a3d33", 62); ecran(T, 1.0, 1.0, T.w - 1.0, 5.0, ["47 13", "62 %"], "#ffc94d", 1.1); T.mettre(T.rect(0, 5.9, T.w, 6.7), c, 1); touches(T, 0.9, 7.3, T.w - 3.4, T.h_ - 0.8, 3, 3)
                voyant(T, T.w - 1.9, 8.2, 0.45, "#63d45c"); voyant(T, T.w - 1.9, 9.9, 0.45, "#d23a2c")
            def coin(T): caoutchouc(T, "#1b1c1d", 63)
            o.boite((3.6, 0.3, 6.0), (12.4, 12.0, 9.0), lambda T: coque(T, "#3a3d33", 62), "agdrhb", a=(face, {"D": 10}), D=5)
            for x in (3.2, 11.4):
                for y in (0.0, 11.2): o.boite((x, y, 5.7), (x + 1.4, y + 1.2, 9.3), coin, "agdh", D=4, cle="coin")
            for x in (4.8, 6.6): tube(o, (x, 12.0, 7.2), (x, 15.4, 7.2), 0.35, avec(caoutchouc), 4, 5, "b", cle="antenne")
            pinces = ((5.4, 0.3, 7.0), (10.2, 0.3, 7.0))
        else:
            def dedans(T):
                coque(T, "#26292b", 64); ecran(T, 1.0, 0.9, T.w - 1.0, 5.1, ["47 13 88 ••", "DÉCODAGE"], "#ff8f5a", 1.15); T.mettre(T.rect(0, 5.9, T.w, 6.7), c, 1)
            def table(T):
                coque(T, "#26292b", 65); touches(T, 0.8, 1.0, 6.4, 5.6, 4, 3); T.mettre(T.rect(7.2, 1.0, T.w - 0.8, 5.6, 0.2), "#3f4a2d", 1, haut=0.25, rond=0.2); T.texte("12 V", (7.2 + T.w - 0.8) / 2, 3.3, 1.1, "#e9dfb6")
                for k in range(3): voyant(T, 1.6 + 1.5 * k, 6.5, 0.38, ("#63d45c", "#ffb347", "#d23a2c")[k])
            def flanc(T): coque(T, "#4c5140", 66); T.usure("#8b8d80", 0.5, 0.15, 67, 1.2)
            def avant(T): flanc(T); [T.mettre(T.rect(x - 0.7, 0.3, x + 0.7, 1.6, 0.15), "#a9aba3", 1, haut=0.15, rond=0.1) for x in (3.0, T.w - 3.0)]; T.mettre(np.abs(T.rect(T.w / 2 - 2.2, 0.9, T.w / 2 + 2.2, 2.2, 0.4)) - 0.28, "#17181a", 1, haut=0.2, rond=0.2)
            o.boite((1.2, 0, 4.0), (14.8, 3.0, 12.0), flanc, "agdrb", a=(avant, {"D": 7}), D=4)
            o.plan([(1.2, 3.0, 4.0), (14.8, 3.0, 4.0), (14.8, 3.0, 12.0), (1.2, 3.0, 12.0)], table, D=9)
            with o.place(0, 3.0, 4.0, rx=-12):
                o.boite((1.2, 0, -1.5), (14.8, 7.8, 0), flanc, "argdh", a=(dedans, {"D": 9}), D=4)
            tube(o, (13.6, 10.0, 2.4), (13.9, 15.2, 2.0), 0.35, avec(caoutchouc), 4, 5, "b")
            pinces = ((4.0, 1.2, 12.0), (11.0, 1.2, 12.0))
        for i, (p, q) in enumerate(zip(pinces, ("#a5342b", "#1f2123"))):
            x, y, z = p; s = -1 if i == 0 else 1
            b = (x + s * 2.6, 0.4 if not branche else y + 5, z + 3.6 if not branche else z - 5)
            fil(o, [(x, y, z), (x + s * 1.1, y * 0.5 if not branche else y - 1.0, z + 2.2 if not branche else z + 0.6), b], 0.28, avec(caoutchouc, q, 68 + i), 3, 4, cle=("fil", i))
            o.barre(b, (b[0] + s * 1.9, b[1], b[2] + 0.5), 0.9, 0.7, avec(acier, "#b98a45", 70), "agdh", D=6, cle="pince")


for _t in TAILLES:
    modele("decodeur_" + _t)(lambda o, t=_t: decodeur(o, t))


@modele("boitier_attaque")
def boitier_attaque(o):
    """Pour la planche du raid : le moyen décodeur accroché devant le boîtier plein."""
    boitier(o, ["petit", "petit", "petit", "moyen", "moyen", "moyen", "gros", "gros", "gros"]); decodeur(o, "moyen", 3.4, 1.2, -0.6, True)


@modele("boitier_grille")
def boitier_grille(o):
    """Après le raid : tous les fusibles ont sauté."""
    boitier(o)


# ------------------------------------------------------------------------------------------------ alarme
@modele("alarme", lumiere=6)
def alarme(o):
    """Sirène murale : pavillon de tôle et feu rouge."""
    m = avec(peinture, COFFRET, 71, 0.3, 0.12)
    def plaque_(T): m(T); contour(T, 0.4, 0.1, 0.3); [T.vis(x, y, 0.35, "#a2a49c") for x in (1.0, T.w - 1.0) for y in (1.0, T.h_ - 1.0)]
    def boite_(T): m(T); contour(T, 0.4, 0.1, 0.3); bande_danger(T, T.h_ - 1.5, T.h_ - 0.4, 1.2)
    o.boite((3.2, 2.0, 0), (12.8, 14.0, 0.8), m, "agdh", a=(plaque_, {"D": 6}), D=3)
    o.boite((4.6, 3.4, 0.8), (11.4, 9.0, 4.4), m, "agdhb", a=(boite_, {"D": 7}), D=4)
    def rouge(T): plastique(T, "#8f2018", 72, 0.3); T.mettre(np.abs(T.t - T.h_ * 0.55) - 0.12, "#4e0f0b", 0.8)
    def evase(T): peinture(T, "#9b3026", 73, 0.3, 0.15)
    def trou(T): T.fond("#15100f"); d = np.hypot(T.s - T.w / 2, T.t - T.h_ / 2); T.mettre(np.abs(d - T.w * 0.44) - 0.35, "#c0473a", 1); T.mettre(d - 0.9, "#8b8d88", 1, haut=0.3, rond=0.9); T.c *= (0.55 + 0.45 * lisse(0, T.w / 2, d))[..., None]
    o.cylindre((8, 6.3, 4.4), (0, 0, 1), [(3.3, 4.6), (1.3, 0)], 8, evase, D=5, haut=trou, avant=(0, 1, 0))
    def feu(T): T.fond("#ff4a2e"); T.c = mel(T.c, hexa("#ffc9a6"), 0.7 * lisse(T.w * 0.5, 0, np.abs(T.s - T.w * 0.5))); T.mettre(np.abs(T.t - T.h_ * 0.5) - 0.06, "#8d1a10", 0.7)
    o.cylindre((8, 9.0, 2.6), (0, 1, 0), [(1.2, 3.6), (1.7, 2.9), (1.7, 0)], 6, feu, D=6, lum=True, haut=feu)


# ------------------------------------------------------------------------------------------------ panneau « Terrain à prendre »
@modele("panneau_terrain", (3, 3, 1))
def panneau_terrain(o):
    """Deux piquets, trois planches peintes : se lit de la route."""
    b = avec(bois, "#7c6249", "#4d3826", 81, "t")
    for x in (5.0, 40.6):
        with o.place(rz=1.2 if x < 9 else -0.8, pivot=(x, 0, 8)): o.boite((x, 0, 6.6), (x + 2.4, 38.5, 9.0), b, "agdrh", D=3, cle="piquet")
    def planche(T, k):
        bois(T, "#b9a583", "#8a7453", 83 + k, "s", 0, 0.45, 0.5); T.crasse(0.22, 90 + k, 0.5)
        for x in (2.2, T.w - 2.2) if k % 4 == 2 else (4.2, T.w - 4.2):
            for y in (1.6, T.h_ - 1.6): T.mettre(T.disque(x, y, 0.34), "#3b3a38", 1, haut=0.06, rond=0.2)
    def p0(T): planche(T, 0); T.texte("TERRAIN", T.w / 2, T.h_ / 2, 4.9, "#9c2a1e", gras=0.15, force=0.95)
    def p1(T): planche(T, 1); T.texte("À PRENDRE", T.w / 2, T.h_ / 2, 4.9, "#9c2a1e", gras=0.15, force=0.95)
    def p2(T): planche(T, 2); T.texte("31 × 31 BLOCS, POUR UN CLAN", T.w / 2, T.h_ / 2, 1.45, "#2a2420", force=0.9)
    for k, (y0, y1, p, a) in enumerate(((27.6, 35.6, p0, 0.9), (19.0, 27.0, p1, -0.6), (14.0, 18.4, p2, 0.5))):
        with o.place(rz=a, pivot=(24, y0, 9)):
            o.boite((1.0 + k * 0.6, y0, 9.0), (47.0 - k * 0.5, y1, 10.0), lambda T, k=k: planche(T, k), "argdhb", a=(p, {"D": 6}), r=(lambda T, k=k: planche(T, k + 4), {"D": 2}), D=2)


# ------------------------------------------------------------------------------------------------ écriture (pour l'aperçu)
GROUPES = {"securite": [m for m in MIENS if m != "panneau_terrain"], "panneau": ["panneau_terrain"]}


def fabriquer(ecrire=True):
    """{nom: (meuble, planche)} ; écrit maillages, modèles, états de bloc et images dans modeles/."""
    out = {}
    for image, noms in GROUPES.items():
        L = [A.FACES[n]() for n in noms]
        P = A.Planche(image, L, 512).peindre()
        print("[modèles] %s : image 512 x 512 remplie à %.0f %% (finesse x %.2f)" % (image, P.plein * 100, P.k))
        for m in L:
            out[m.nom] = (m, P)
        if not ecrire: continue
        R = ASSETS / MOD
        for q in ("blockstates", "models/block", "textures/block"): (R / q).mkdir(parents=True, exist_ok=True)
        A.Image.fromarray(P.img, "RGBA").save(R / f"textures/block/{image}.png", optimize=True)
        t = f"{MOD}:block/{image}"
        (R / f"models/block/{image}.mtl").write_text(f"newmtl corps\nmap_Kd {t}\nKa 0 0 0\nnewmtl lumiere\nmap_Kd {t}\nKa 1 1 1\n")
        for m in L:
            (R / f"models/block/{m.nom}.obj").write_text(m.obj(image))
            (R / f"models/block/{m.nom}.json").write_text(json.dumps({"loader": "forge:obj", "model": f"{MOD}:models/block/{m.nom}.obj", "flip_v": False, "automatic_culling": False, "shade_quads": True,
                                                                      "emissive_ambient": True, "ambientocclusion": False, "render_type": "minecraft:cutout", "textures": {"particle": t}}, indent=1) + "\n")
            (R / f"blockstates/{m.nom}.json").write_text(json.dumps({"variants": {"facing=" + f: {"model": f"{MOD}:block/{m.nom}", **({"y": y} if y else {})} for f, y in (("south", 0), ("west", 90), ("north", 180), ("east", 270))}}, indent=1) + "\n")
    return out


if __name__ == "__main__":
    for n, (m, _) in fabriquer().items():
        print("  %-18s %4d faces" % (n, m.compte()))
