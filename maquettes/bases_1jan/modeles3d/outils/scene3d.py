"""Met les fichiers fabriqués (bases.png, bases3d.bin, fiches .json) dans un décor du serveur, pour les images. Rien d'autre que ce que lira le jeu."""
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from vue3d import Maillage, image, Image  # noqa: E402,F401
import formes3d as F  # noqa: E402

ICI = Path(__file__).resolve().parents[1]
_f = {}
FICHES = ("caravane", "maison_2", "garage", "cloture", "cloture_bois", "cloture_tole", "cloture_beton")
# les meubles montrés sur chaque place (les joueurs choisiront les leurs)
MEUBLES = {"caravane": {"r1": "rangement_petit", "r2": "rangement_moyen", "e1": "etagere_moyenne"},
           "maison_2": {"r1": "rangement_grand", "r2": "rangement_moyen", "r3": "rangement_grand", "r4": "rangement_moyen", "r5": "rangement_grand", "r6": "rangement_petit", "r7": "coffre_fort_petit", "e1": "etagere_grande", "e2": "etagere_moyenne"},
           "garage": {"r1": "rangement_moyen", "r2": "rangement_grand", "e1": "etagere_grande"}}
VOITURE = "heraliz_loot:vehicules_voiture_civile_1_verte[facing=%s]"
TOURNE = {"south": "west", "west": "north", "north": "east", "east": "south"}


def fichiers(dos=ICI):
    """(image, pièces, {fiche: contrat})"""
    if dos not in _f:
        _f[dos] = (np.asarray(Image.open(dos / "bases.png")), F.lire((dos / "bases3d.bin").read_bytes())[1], {n: json.loads((dos / (n + ".json")).read_text()) for n in FICHES})
    return _f[dos]


def tourne(q, t, centre=None):
    """q quarts de tour autour de l'axe vertical, sur des coordonnées de modèle."""
    for _ in range(q % 4):
        t = np.stack([-t[..., 2], t[..., 1], t[..., 0]], -1)
    return t


def piece(m, nom, dec=(0, 0, 0), version=0, q=0, dos=ICI, coupe=99):
    """Pose une pièce du fichier : dec = place de son repère dans le monde, q quarts de tour ; coupe : hauteur au-dessus de laquelle rien n'est montré (plan vu de dessus)."""
    a, P, _ = fichiers(dos)
    t = m.image("bases", a)
    for c, v in P[nom].items():
        d = v[version]
        n = len(d["p"])
        if not n:
            continue
        cc = np.floor(tourne(q, np.array([[c[0] + .5, c[1] + .5, c[2] + .5]])) + np.array(dec)).astype(int)
        for g in np.unique(d["genre"]):
            k = (d["genre"] == g) & (d["p"][..., 1].mean(1) < coupe)
            if not k.any():
                continue
            m.ajouter(tourne(q, d["p"][k]) + np.array(dec, float), d["uv"][k], d["vc"][k], t, np.repeat(cc, k.sum(), 0), 1 if g == 2 else 0, d["lum"][k], d["lumiere"][k], mip=g != 3)


def coin(o, q):
    """Décalage à donner à une pièce tournée pour que sa case (0, 0, 0) tombe sur la case o."""
    return tuple(np.array(o, float) + .5 - tourne(q, np.array((.5, .5, .5))))


def pose(m, fiche, o, version=0, stores="ouvert", battants="ferme", portes="fermee", meubles=True, dos=ICI, q=0, sans=(), coupe=99):
    """Un bâtiment entier, sa case (0, 0, 0) en o, q quarts de tour ; stores, battants, portes : un mot pour tous, ou {nom: mot}. sans : rangements et autres meubles à ne pas montrer."""
    J = fichiers(dos)[2][fiche]
    d = coin(o, q)
    dit = lambda v, i, defaut: v if isinstance(v, str) else v.get(i, defaut)  # noqa: E731
    face = lambda f: f if q % 4 == 0 else tourne_face(f, q)  # noqa: E731
    piece(m, J["corps"], d, version, q, dos, coupe)
    if version == 0:
        for p in J["portes"]:
            piece(m, p["pieces"][dit(portes, p["id"], "fermee") == "ouverte"], d, 0, q, dos)
        for f in J["fenetres"]:
            piece(m, f["pieces"]["store_" + dit(stores, f["id"], "ouvert")], d, 0, q, dos, coupe)
            piece(m, f["pieces"]["battant_" + dit(battants, f["id"], "ferme")], d, 0, q, dos, coupe)
    case = lambda c: tuple(np.floor(tourne(q, np.array(c, float) + .5) + d).astype(int))  # noqa: E731
    for k, v in J["collisions"]["cases"].items():
        c = case([int(i) for i in k.split(",")])
        s = v[1]
        for _ in range(q % 4):                                           # nord 4, sud 8, ouest 16, est 32 : un quart de tour
            s = s & 3 | (32 if s & 4 else 0) | (16 if s & 8 else 0) | (4 if s & 16 else 0) | (8 if s & 32 else 0)
        m.murs[m.i(c)] |= s
        m.lampes[m.i(c)] = max(m.lampes[m.i(c)], v[2])
        if len(v) > 3:
            m.absorbe[m.i(c)] = 5
    if not meubles:
        return
    M, b = "maquette_bases:", {}
    noms = MEUBLES[fiche]
    for p in J["places"]:
        if p["id"] in sans:
            continue
        x, y, z = p["pos"]
        n = noms.get(p["id"]) or {"trousse": M + "trousse[facing=%s]", "etabli": "heraliz_decors:etabli_outils[facing=%s,case=0]", "coeur": "crac:coeur_clan", "vehicule": "%s"}[p["type"]]
        if p["type"] == "vehicule":                                      # la voiture est tenue par le milieu de sa place
            c = tourne(q, np.array((x + p["taille"][0] / 2, y, z + p["taille"][1] / 2))) + d
            b[tuple(np.floor(c).astype(int))] = VOITURE % face(p["face"])
            continue
        l = p["taille"][0] - 1                                           # première case : à gauche quand on regarde le meuble
        x, z = x + l * (p["face"] == "north"), z + l * (p["face"] == "east")
        n = n if ":" in n else M + n + "[facing=%s]"
        b[case((x, y, z))] = n % face(p["face"]) if "%s" in n else n
    for n, t in (("boitier", "boitier_peu"), ("plan", "table_plan"), ("plan_interieur", "plan_mural")):
        if J[n]:
            b[case(J[n]["pos"])] = M + "%s[facing=%s]" % (t, face(J[n]["face"]))
    for a in J["alarmes"]:
        b[case(a["pos"])] = M + "alarme[facing=%s]" % face(a["face"])
    m.blocs(b)


def tourne_face(f, q):
    for _ in range(q % 4):
        f = TOURNE[f]
    return f


def tour(m, sorte, o, version=0, ouvert=False, dos=ICI):
    """Le tour complet, coin nord-ouest du terrain en o."""
    J = fichiers(dos)[2]["cloture" if sorte == "grillage" else "cloture_" + sorte]
    ferme, ouv = J["portail"]["pieces"]
    for n, x, z, q in J["poses"]:
        n = ouv if ouvert and not version and n == ferme else n
        piece(m, n, coin((o[0] + x, o[1], o[2] + z), q), version, q, dos)


def survivant(m, x, y, z, lacet=0, arme=False):
    """Un joueur en blocs, 1,8 de haut, peint à 8 points par morceau comme une peau du jeu : sert d'échelle."""
    g = np.random.default_rng(3)
    import math

    def toile(l, h, c, motif=None):
        a = np.ones((h, l, 4), np.uint8) * 255
        a[..., :3] = np.clip(np.array(c) * (1 + .10 * (g.random((h, l, 1)) - .5)), 0, 255)
        if motif:
            motif(a)
        return a
    PEAU, CHEV, VESTE, PANT, BOT, SAC = (196, 148, 112), (62, 42, 28), (86, 92, 56), (62, 66, 74), (48, 38, 30), (122, 84, 48)

    def visage(a):
        a[:2, :, :3] = CHEV
        a[2, [0, 7], :3] = CHEV
        a[4, [1, 6], :3], a[4, [2, 5], :3] = (236, 232, 222), (54, 78, 84)
        a[5, 3:5, :3] = (176, 126, 94)
        a[6:, :, :3] = (112, 84, 64)
        a[6, 3:5, :3] = (140, 82, 70)

    def torse(a):
        a[:, 3:5, :3] = (60, 64, 40)
        a[:2, 3:5, :3] = (150, 60, 44)
        a[7, [1, 2, 5, 6], :3] = (66, 70, 44)
        a[10, :, :3] = (54, 38, 26)
        a[10, 3:5, :3] = (176, 160, 110)

    def tete(a):
        a[:4, :, :3] = CHEV
    u = 1 / 16 * .9375
    R = F.rot("y", -lacet)

    def boite(c, l, h, p, coul, faces=None, axe=None, ang=0, bas=None):
        """c : centre du bas, en points ; l largeur, h hauteur, p profondeur."""
        faces = faces or {}
        for f, (w, k) in {"s": (l, h), "n": (l, h), "e": (p, h), "o": (p, h), "h": (l, p), "b": (l, p)}.items():
            def mot(a, f=f):
                if bas is not None and f in "sneo":
                    a[-3:, :, :3] = np.array(bas) * .97
                if f in faces:
                    faces[f](a)
            X0, X1, Y0, Y1, Z0, Z1 = c[0] - l / 2, c[0] + l / 2, c[1], c[1] + h, c[2] - p / 2, c[2] + p / 2
            q = {"s": ((X0, Y1, Z1), (X0, Y0, Z1), (X1, Y0, Z1), (X1, Y1, Z1)), "n": ((X1, Y1, Z0), (X1, Y0, Z0), (X0, Y0, Z0), (X0, Y1, Z0)), "e": ((X1, Y1, Z1), (X1, Y0, Z1), (X1, Y0, Z0), (X1, Y1, Z0)),
                 "o": ((X0, Y1, Z0), (X0, Y0, Z0), (X0, Y0, Z1), (X0, Y1, Z1)), "h": ((X0, Y1, Z0), (X0, Y1, Z1), (X1, Y1, Z1), (X1, Y1, Z0)), "b": ((X0, Y0, Z1), (X0, Y0, Z0), (X1, Y0, Z0), (X1, Y0, Z1))}[f]
            q = np.array(q, float)
            if axe is not None:
                q = (q - axe) @ F.rot("x", ang).T + axe
            q = q @ R.T * u + np.array((x, y, z))
            n = len(m.tex)
            sh = {"h": 1, "b": .5, "s": .85, "n": .85, "e": .66, "o": .66}[f]
            m.ajouter(q[None], np.array([[(0, 0), (0, 1), (1, 1), (1, 0)]], float), np.full((1, 4, 3), sh), m.image("perso%d" % n, toile(int(w), int(k), coul, mot)), [(math.floor(x), math.floor(y + 1), math.floor(z))])
    boite((0, 24, 0), 8, 8, 8, PEAU, {"s": visage, "n": tete, "e": tete, "o": tete, "h": lambda a: a.__setitem__((..., slice(0, 3)), CHEV)})
    boite((0, 12, 0), 8, 12, 4, VESTE, {"s": torse})
    boite((0, 13, -4), 7, 9, 4, SAC)
    for s in (-1, 1):
        boite((s * 2, 0, 0), 3.99, 12, 4, PANT, bas=BOT, axe=np.array((0, 12, 0)), ang=s * 9)
        boite((s * 6, 12, 0), 4, 12, 4, VESTE, bas=PEAU, axe=np.array((0, 22, 0)), ang=-s * 11)
