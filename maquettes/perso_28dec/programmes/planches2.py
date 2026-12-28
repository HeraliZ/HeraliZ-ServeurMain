"""Les planches de la version 2.   python3 planches2.py [perso] [createur] [pnj]     (variables TRAVAIL et CHROME : voir moteur2.py)"""
from corps2 import *
from planches import exporter, bande, poser_, garder, CLAIR, GRIS, OR, W_

FOND = (20, 22, 27, 255)
MENTION2 = "Rendus de programme, pas des captures du jeu. Textures filtrées (lissées), corps toujours en blocs, tout tient dans une image de 1024 x 1024 par personnage."
T0 = [dict(skin_tone="light", eye_color="blue", hair_style="short_messy", hair_color="chestnut", facial_hair="stubble", brow_style="thick", shirt_style="flannel", shirt_color="red", shirt_color2="black", pants_style="jeans", pants_color="denim", shoes_style="boots", shoes_color="brown"),
      dict(skin_tone="porcelain", eye_color="green", hair_style="slicked_back", hair_color="ginger", facial_hair="none", shirt_style="jacket", shirt_color="forest", shirt_color2="cream", pants_style="ripped_jeans", pants_color="navy", shoes_style="combat_boots", shoes_color="black"),
      dict(skin_tone="brown", eye_color="brown", hair_style="fade", hair_color="black", facial_hair="goatee", brow_style="thick", shirt_style="hoodie", shirt_color="mustard", shirt_color2="white", pants_style="cargo", pants_color="olive", shoes_style="sneakers", shoes_color="navy"),
      dict(skin_tone="sand", eye_color="brown", hair_style="shoulder_length", hair_color="soft_black", facial_hair="none", shirt_style="sweater", shirt_color="burgundy", shirt_color2="white", pants_style="trousers", pants_color="khaki", shoes_style="boots", shoes_color="charcoal")]
QUATRE = [("Le bûcheron", P1), ("La rousse", P2), ("Le sportif", P3), ("La citadine", P4)]


def titre(im, t, sous):
    d = ImageDraw.Draw(im)
    d.text((40, 26), t, font=pol(46, True), fill=CLAIR)
    for i, l in enumerate(sous):
        d.text((40, 88 + 32 * i), l, font=pol(24), fill=GRIS)
    return d


def verif(V, nom, lim=160, larg=1024):
    n = faces2(V)
    peindre_tout(V)
    assert ranger([r for v in V for r in v.regions()], larg, 1024) is not None, nom
    print(nom, n, "faces", "" if n <= lim else "  *** trop")
    return n


def planche_perso():
    W, C = 2480, 600
    im = Image.new("RGBA", (W, 3700), FOND)
    d = titre(im, "Le personnage du joueur, version 2 : aujourd'hui / nouveau", [MENTION2, "Contours nets, yeux et nez dessinés, mèches en volume, doigts séparés, coutures et plis francs. Aujourd'hui : le vrai personnage du jeu, même lumière et même cadrage (il ne propose que des hommes)."])
    y, h = 170, 720
    LJ = {**JOUR2, "lueur": 0}
    A, N = [], []
    for i, a in enumerate(T0):
        exporter(f"v2_{i}", a)
        A.append(perso_du_jeu(W_ / "avant", f"v2_{i}"))
        N.append(personnage2(QUATRE[i][1]))
    bande(im, 40, y + 78, 2400, h, ombres=[(C * i + k, h - 46, r) for i in range(4) for k, r in ((150, 105), (450, 105))])
    for i, (nom, p) in enumerate(QUATRE):
        x = 40 + C * i
        nb = verif(N[i], nom)
        etiquette(d, (x + C / 2, y - 4), nom, pol(30, True), CLAIR, True)
        etiquette(d, (x + 150, y + 38), f"aujourd'hui : {faces(A[i])} faces", pol(21, True), GRIS, True)
        etiquette(d, (x + 450, y + 38), f"nouveau : {nb} faces", pol(21, True), OR, True)
        poser_(im, rendre(A[i], 330, h, -28, 6, 40.5, (0, 6.3, 0), pose=MARCHE, lum=LJ), x - 15, y + 78)
        poser_(im, rendre2(N[i], 330, h, -28, 6, 40.5, (0, 6.3, 0), pose=MARCHE), x + 285, y + 78)
        if i:
            d.line((x, y + 96, x, y + 60 + h), fill=(70, 76, 88), width=2)
    y += 78 + h + 24
    d.text((40, y), "Les visages, de près", font=pol(28, True), fill=CLAIR)
    y += 46
    h = 640
    bande(im, 40, y, 2400, h)
    for i in range(4):
        x = 40 + C * i
        poser_(im, rendre2(N[i], C, h, (-20, -20, 18, 18)[i], 4, 15.6, (-1.2, -4.6, 0)), x, y)
        im.paste(fond(190, 200, (70, 76, 88), (44, 48, 56)), (x + 12, y + 12))
        poser_(im, rendre(A[i], 190, 200, (-20, -20, 18, 18)[i], 4, 13.5, (0, -4.3, 0), lum=LJ), x + 12, y + 12)
        d.text((x + 16, y + 214), "aujourd'hui", font=pol(18, True), fill=GRIS)
        if i:
            d.line((x, y, x, y + h), fill=FOND, width=4)
    y += h + 24
    d.text((40, y), "De dos, et de profil", font=pol(28, True), fill=CLAIR)
    y += 46
    h = 620
    bande(im, 40, y, 2400, h, ombres=[(C * i + k, h - 40, 88) for i in range(4) for k in (165, 440)])
    for i in range(4):
        x = 40 + C * i
        poser_(im, rendre2(N[i], 330, h, 152, 6, 37.5, (0, 6.7, 0)), x, y)
        poser_(im, rendre2(N[i], 330, h, -90, 5, 37.5, (0, 6.7, 0), pose=MARCHE), x + 275, y)
    y += h + 24
    d.text((40, y), "Onze coupes, plus la barbe fournie", font=pol(28, True), fill=CLAIR)
    d.text((620, y + 6), "Des coupes du créateur actuel, redessinées ; toutes prennent toutes les couleurs. Faces comptées pour la coupe seule.", font=pol(22), fill=GRIS)
    y += 46
    K = [("decoiffe", {**H1, "cheveux": "#8a5a34"}, -26), ("degrade", {**H2, "peau": "ambre"}, -26), ("rase", {**H1, "peau": "doree", "cheveux": "#2c2423", "iris": "#6a4a2a", "barbe": None}, -26), ("banane", {**H1, "cheveux": "#c99a55", "barbe": "moustache", "iris": "#5e8f6a"}, -26),
         ("locks", {**H2, "barbe": "courte"}, -26), ("afro", {**F2, "peau": "brune", "cheveux": "#33211c", "levres": "#a8505a"}, -26), ("carre", {**F2, "cheveux": "#5b3a86", "peau": "porcelaine", "iris": "#6b7fb8"}, -26), ("queue", {**F1, "cheveux": "#d9ae62", "marques": (), "iris": "#4a86b8"}, -58),
         ("tresses", {**F2, "peau": "ebene", "cheveux": "#241b1c"}, -20), ("milong", {**F1, "cheveux": "#7a3b22"}, -26), ("chignon", {**F2, "peau": "claire", "cheveux": "#3a2620"}, -26), ("banane", {**H1, "barbe": "pleine", "cheveux": "#8c8f94", "iris": "#6f8fae"}, -26)]
    c, h = 400, 430
    for i, (cp, a, yaw) in enumerate(K):
        x, yy = 40 + c * (i % 6), y + (h + 52) * (i // 6)
        bande(im, x, yy, c - 10, h)
        p = {**P1, "barbe": None, "marques": (), **a, "coupe": cp, "haut": "tshirt", "c1": ("gris", "blanc", "marine", "olive", "blanc", "orange", "noir", "sarcelle", "creme", "foret", "ciel", "brun")[i], "femme": a.get("femme")}
        V = personnage2(p)
        nb = verif(V, cp, 170)
        ch = faces2([v for v in tete_complete(p, cp) if v.nom not in ("tête", "nez", "oreille")])
        poser_(im, rendre2(V, c - 10, h, yaw, 6, 20.5, (0, -3.0, 0)), x, yy)
        etiquette(d, (x + c / 2 - 5, yy + h + 6), ("Barbe fournie" if i == 11 else NOMS[cp]) + f" : {ch} faces", pol(21, True), CLAIR, True)
    y += 2 * (h + 52) + 14
    for l in ("Nombre de faces calculé pour le personnage entier ; le coût dans le vrai jeu n'est pas mesuré. Les femmes demandent de rouvrir le choix « corps » dans le créateur (retiré aujourd'hui).",
              "Le corps reste celui du joueur : mêmes articulations, mêmes proportions, donc armures, sacs et armes gardent leur place."):
        d.text((40, y), l, font=pol(23), fill=GRIS)
        y += 32
    garder(im.crop((0, 0, W, y + 24)), "perso_v2.jpg")


if __name__ == "__main__":
    import sys
    for n in sys.argv[1:] or ["perso", "createur", "pnj"]:
        if n == "createur":
            from createur2 import planche_createur as f
        elif n == "pnj":
            from pnj2 import planche_pnj as f
        else:
            f = planche_perso
        f()
