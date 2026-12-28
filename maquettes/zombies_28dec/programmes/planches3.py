"""Planches du 28/12, deuxième lot : les zombies par zone, les animaux zombies, le démembrement « on détruit l'endroit précis ».

    python planches3.py            tout
    python planches3.py zones      les deux planches des zombies par zone
    python planches3.py animaux    les animaux
    python planches3.py demembre   le démembrement

Le dossier de travail (images d'essai, calculs gardés) est donné par la variable TRAVAIL.
"""
import pickle
import sys
from outils3 import *
import importlib.util
from pathlib import Path

_s = importlib.util.spec_from_file_location("planches2_zombies", Path(__file__).resolve().parent / "planches2.py")    # le dossier des personnages a aussi un planches2.py
_p2 = importlib.util.module_from_spec(_s); _s.loader.exec_module(_p2)
page, garder, decor, MENTION, CLAIR, GRIS, OR = _p2.page, _p2.garder, _p2.decor, _p2.MENTION, _p2.CLAIR, _p2.GRIS, _p2.OR

ROUGE, VERT, BLEU = (214, 96, 80), (130, 196, 120), (120, 170, 230)


def garde(nom, f):
    """Un calcul long gardé dans le dossier de travail (effacer le fichier pour le refaire)."""
    p = TRAVAIL / f"garde_{nom}.pkl"
    if p.exists() and os.environ.get("GARDE"):
        return pickle.loads(p.read_bytes())
    r = f()
    p.write_bytes(pickle.dumps(r))
    return r


def lignes(d, texte, font, larg):
    out, l = [], ""
    for m in texte.split():
        if d.textlength((l + " " + m).strip(), font=font) > larg and l:
            out.append(l); l = m
        else:
            l = (l + " " + m).strip()
    return out + [l]


def pastille(d, x, y, texte, col, font=None):
    font = font or pol(17, True)
    w = int(d.textlength(texte, font=font)) + 18
    d.rounded_rectangle((x, y, x + w, y + 26), 6, fill=tuple(int(c * .28) for c in col), outline=col)
    d.text((x + 9, y + 3), texte, font=font, fill=col)
    return x + w + 8


# ================================================================================================ zombies par zone
def un_zombie(f):
    from zones import au_sol, loin
    B, P = f()
    P = au_sol(B, P)
    cuire(B)
    return surfaces(B, P), surfaces(loin(B), P), faces(B), faces(loin(B))


def zones():
    from zones import ZONES
    CW, CH, TXT = 326, 500, 132
    plans = [("zombies_par_zone_1.jpg", "Zombies par zone (1 sur 2) : côte, désert, zone radioactive, police, militaire, prison, gardiens",
              [["CÔTE ET RIVIÈRES", "DÉSERT", "ZONE RADIOACTIVE", "POLICE"], ["ZONE MILITAIRE", "PRISON", "GARDIENS"]]),
             ("zombies_par_zone_2.jpg", "Zombies par zone (2 sur 2) : forêt, ville, hôpital, ateliers et chantiers",
              [["FORÊT", "VILLE"], ["HÔPITAL", "ATELIERS ET CHANTIERS"]])]
    Z = {z[0]: z for z in ZONES}
    total, bilan = 0, []
    for fichier, titre, rangs in plans:
        W, H = 40 + 8 * CW + 40, 176 + len(rangs) * (54 + CH + TXT + 26) + 250
        im, d = page(W, H, titre, [MENTION, "28 zombies, 11 zones. Sous chaque nom : le signe qui le fait reconnaître de loin, son nombre de faces (de près, puis de loin), et sa protection."])
        y = 176
        for r, rang in enumerate(rangs):
            x = 40
            for zn in rang:
                _, col, L = Z[zn]
                n = len(L)
                d.rounded_rectangle((x, y, x + n * CW - 10, y + 44), 8, fill=tuple(int(c * .55) for c in col))
                d.text((x + 14, y + 6), zn, font=pol(26, True), fill=(255, 255, 255))
                decor(im, x, y + 54, n * CW - 10, CH, ombres=[(CW * (i + .5) - 5, CH - 52, 78) for i in range(n)])
                for i, (nom, f, signe, prot) in enumerate(L):
                    S, Sl, nf, nl = garde(f.__name__, lambda: un_zombie(f))
                    total += 1; bilan.append((zn, nom, nf, nl, prot))
                    xx = x + i * CW
                    im.alpha_composite(vue(S, CW + 60, CH, -30, 42, (0, 5.6, 0)), (xx - 35, y + 54))
                    yy = y + 54 + CH + 8
                    d.text((xx + 6, yy), nom, font=pol(25, True), fill=OR)
                    for k, l in enumerate(lignes(d, signe, pol(18), CW - 24)[:2]):
                        d.text((xx + 6, yy + 33 + 22 * k), l, font=pol(18), fill=CLAIR)
                    d.text((xx + 6, yy + 80), f"{nf} faces · {nl} de loin", font=pol(18), fill=GRIS)
                    px = xx + 6
                    if prot:
                        for p in prot.split(", "):
                            px = pastille(d, px, yy + 104, p.upper(), BLEU)
                    else:
                        d.text((px, yy + 106), "sans protection", font=pol(16), fill=(110, 116, 128))
                x += n * CW
            if x < W - 100:                                                    # place libre à droite : les mêmes vus de loin, la nuit
                wl = W - 40 - x
                d.rounded_rectangle((x, y, x + wl, y + 44), 8, fill=(48, 52, 62))
                d.text((x + 14, y + 6), "LES 12 DE CETTE PLANCHE, DE LOIN (version légère) : le jour, puis la nuit", font=pol(24, True), fill=CLAIR)
                decor(im, x, y + 54, wl, CH + TXT, True)
                tous = [(nom, f) for rr in rangs for zn in rr for nom, f, *_ in Z[zn][2]]
                pas = wl // 12
                for i, (nom, f) in enumerate(tous):
                    S, Sl, nf, nl = garde(f.__name__, lambda: un_zombie(f))
                    for k in (0, 1):
                        cx, cy = x + i * pas, y + 54 + k * ((CH + TXT) // 2)
                        im.alpha_composite(vue(Sl, pas + 50, (CH + TXT) // 2 - 20, -30, 62, (0, 5.6, 0), NUIT if k else JOUR, ss=2), (cx - 25, cy + 10))
            y += 54 + CH + TXT + 26
        # bas de planche
        d.text((40, y + 4), "Comment lire", font=pol(28, True), fill=CLAIR)
        t = ["Chaque zone a ses zombies : on sait où l'on est rien qu'en les voyant, et les équipes placent les zones en jeu comme aujourd'hui (/zombies zone ajouter).",
             "CASQUE, GILET : ces zombies encaissent d'abord sur leur protection (voir la planche du démembrement). Les autres n'ont rien : chaque balle abîme l'endroit touché.",
             "Faces : entre 93 et 120 de près, 79 à 100 de loin (sans doigts séparés ni petits détails). Aujourd'hui en jeu : 78 faces par zombie. Le coût réel n'est pas mesuré : il le sera dans le vrai jeu avant toute mise en ligne.",
             "Les huit de la première planche (Détenu, Policier, Soldat, Patiente, Mécano, Randonneur, Chasseur, Civil) sont repris tels quels, rangés dans leur zone."]
        for i, l in enumerate(t):
            d.text((40, y + 48 + 34 * i), "•  " + l, font=pol(21), fill=GRIS)
        garder(im, fichier)
    print(total, "zombies")
    for b in bilan:
        print("  ", *b, sep=" | ")


# ================================================================================================ animaux
def boite(S):
    P = np.array([p for o, a, b, *_ in S for p in (o, o + a, o + b, o + a + b)])
    return P.min(0), P.max(0)


def animaux():
    from animaux import ANIMAUX, fabriquer
    CW, CH = 880, 500
    W, H = 40 + 3 * CW + 40, 176 + 3 * (CH + 96) + 600
    im, d = page(W, H, "Animaux sauvages zombies : neuf bêtes décharnées", [MENTION, "Chaque bête : trois quarts et profil, du côté abîmé (côtes à l'air, crâne à moitié nu, une patte à l'os). L'autre côté garde son poil : voir la bande du bas."])
    L = []
    for i, (nom, f, signe, _) in enumerate(ANIMAUX):
        S, Sl, nf, nl, ht = garde("a_" + f.__name__, lambda: fabriquer(f))
        lo, hi = boite(S)
        L.append((nom, S, Sl, nf, nl, ht, lo, hi))
        x, y = 40 + (i % 3) * CW, 176 + (i // 3) * (CH + 96)
        d.text((x + 8, y), nom, font=pol(30, True), fill=OR)
        d.text((x + 8 + d.textlength(nom + "  ", font=pol(30, True)), y + 8), signe, font=pol(20), fill=CLAIR)
        d.text((x + 8, y + 40), f"{nf} faces · {nl} de loin · {ht / 16:.1f} bloc de haut".replace(".", ","), font=pol(20), fill=GRIS)
        decor(im, x, y + 74, CW - 12, CH, ombres=[(215, CH - 46, 120), (650, CH - 46, 150)])
        c = (0, (lo[1] + hi[1]) / 2, (lo[2] + hi[2]) / 2)
        long_, haut = hi[2] - lo[2], hi[1] - lo[1]
        k = max(haut * 1.16, (long_ + 2) * CH / 440)
        im.alpha_composite(vue(S, 440, CH, 42, max(haut * 1.2, k * .97), c), (x - 6, y + 74))
        im.alpha_composite(vue(S, 440, CH, 90, k, c), (x + 428, y + 74))
    y = 176 + 3 * (CH + 96) + 6
    d.text((40, y), "Tous à la même échelle, à côté d'un zombie (vus de l'autre côté : le poil est encore là)", font=pol(28, True), fill=CLAIR)
    decor(im, 40, y + 44, W - 80, 420)
    from zombies2 import civil
    Sz = garde("civil", lambda: un_zombie(civil))[0]
    CAD = 50.
    ech = 420 / CAD                                                             # points par unité
    x = 50
    r = vue(Sz, 200, 420, -160, CAD, (0, 3, 0), ss=2); im.alpha_composite(r, (x, y + 44)); x += 190
    for nom, S, Sl, nf, nl, ht, lo, hi in L:
        long_ = hi[2] - lo[2]
        wv = int((long_ + 3) * ech)
        c = (0, 3, (lo[2] + hi[2]) / 2)
        im.alpha_composite(vue(S, wv, 420, -90, CAD, c, ss=2), (x, y + 44))
        d.text((x + wv / 2, y + 44 + 390), nom, font=pol(18), fill=GRIS, anchor="ma")
        x += wv + 4
    t = ["Toujours des boîtes de Minecraft : un corps, un cou, une tête, un museau, quatre pattes en deux morceaux, une queue. Les cornes et les bois sont des barres ou des plans découpés.",
         "Les yeux luisent la nuit, comme ceux des zombies. De loin : sans oreilles, ni côtes en relief, ni mâchoire séparée (environ 15 faces de moins).",
         "Ce ne sont que des modèles : ni déplacement, ni attaque, ni butin ne sont écrits. Le coût en jeu n'est pas mesuré."]
    for i, l in enumerate(t):
        d.text((40, y + 478 + 30 * i), "•  " + l, font=pol(21), fill=GRIS)
    garder(im, "animaux_zombies.jpg")
    for nom, S, Sl, nf, nl, ht, lo, hi in L:
        print("  ", nom, nf, nl, round(ht / 16, 2))


if __name__ == "__main__":
    quoi = sys.argv[1:] or ["zones", "animaux", "demembre"]
    if "zones" in quoi:
        zones()
    if "animaux" in quoi:
        animaux()
    if "demembre" in quoi:
        from demembre2 import planche
        planche()
