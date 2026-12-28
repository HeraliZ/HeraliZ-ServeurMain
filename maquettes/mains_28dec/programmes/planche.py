"""La planche de choix des mains.   python3 planche.py     -> ../planches/mains.jpg

Variables d'environnement : TRAVAIL (dossier de travail, hors du dépôt ; /tmp/mains_28dec par défaut) et CHROME (navigateur qui dessine les peintures).
Demande Python 3, numpy, Pillow et un Chromium. Ce sont des rendus de programme, pas des captures du jeu.
"""
import sys

sys.dont_write_bytecode = True                                    # aucun fichier compilé laissé dans le dépôt
from mains import *                                               # noqa: E402

SORTIE = ICI.parent / "planches"
FOND, CLAIR, GRIS, OR = (20, 22, 27, 255), (238, 240, 244), (160, 167, 180), (232, 195, 106)
LC, E, M = 560, 20, 40                                                     # largeur d'une colonne, écart, marge
COLS = [("J0", "", "Aujourd'hui dans la maquette", ("Quatre petits doigts découpés, pouce plat.", "La main ne se ferme pas : l'objet est", "posé dessous.")),
        ("J1", "J1", "Le bloc de Minecraft", ("Le bout du bras reste un bloc.", "Doigts, ongles et pouce sont peints.", "Main fermée : seule la peinture change.")),
        ("J2", "J2", "La moufle", ("Un pouce à part. Les quatre doigts font", "un seul bloc, qui se plie.", "Les séparations sont peintes.")),
        ("J3", "J3", "Vrais doigts, courts et épais", ("Quatre doigts serrés les uns contre les", "autres, qui se plient un par un.", "La plus détaillée, la plus lourde.")),
        ("J4", "J4", "La grande main ronde", ("Façon jeu de rôle : main plus grande,", "poignet marqué, index à part,", "trois doigts groupés, gros pouce."))]
REPOS = {"right_arm": (.05, 0, .06), "left_arm": (.05, 0, -.06)}
POINTE = dict(pose={"right_arm": (-1.44, 0, 0), "left_arm": (.08, 0, -.06), "head": (-.04, 0, 0)})


def monde(os_, p, pose=None, buste=None):
    """Où le moteur pose un point d'un os (pour viser la main)."""
    q = tuple((pose or {}).get(os_, (0, 0, 0))) + (0, 0, 0)
    a = np.array(p, float) @ rot(*q[:3]).T + np.array(PIVOTS[os_], float) + q[3:6]
    if buste:
        h = np.array([0, 12., 0])
        a = (a - h) @ rot(*buste).T + h
    return a


def cadre_(im, x, y, w, h, **k):
    im.paste(fond(w, h, **k), (x, y))


def colonne(i):
    return M + i * (LC + E)


def rangee(im, d, y, titre, sous):
    d.text((M, y), titre, font=pol(30, True), fill=CLAIR)
    d.text((M + d.textlength(titre, font=pol(30, True)) + 18, y + 7), sous, font=pol(22), fill=GRIS)
    return y + 48


def planche():
    W = 2 * M + 5 * LC + 4 * E
    im = Image.new("RGBA", (W, 4200), FOND)
    d = ImageDraw.Draw(im)
    d.text((M, 26), "Les mains des PNJ et du joueur : laquelle préférez-vous ?", font=pol(48, True), fill=CLAIR)
    for i, l in enumerate(("Rendus de programme, pas des captures du jeu. Le corps reste en blocs et la peinture reste nette. La main choisie ira sur Varga, Mila, le Guide et sur le personnage du joueur.",
                           "Répondez par une lettre : J1, J2, J3 ou J4. Vous pouvez aussi mélanger (« la forme de J2 avec la taille de J4 »).")):
        d.text((M, 92 + 33 * i), l, font=pol(24), fill=GRIS if i == 0 else OR)
    y = 178
    nb = {}
    for i, (v, lettre, nom, lignes) in enumerate(COLS):
        nb[v] = equiper(varga(), v)[1]
        x = colonne(i)
        d.rounded_rectangle((x, y, x + LC, y + 178), 10, fill=(30, 33, 41), outline=(232, 195, 106) if lettre else (70, 76, 88), width=2)
        if lettre:
            d.rounded_rectangle((x + 16, y + 16, x + 116, y + 86), 10, fill=OR)
            etiquette(d, (x + 66, y + 19), lettre, pol(54, True), (24, 20, 10), True)
            d.text((x + 132, y + 14), nom, font=pol(29, True), fill=CLAIR)
        else:
            d.text((x + 18, y + 14), nom, font=pol(29, True), fill=CLAIR)
        t = f"{nb[v]} faces par main" + ("" if v == "J0" else f" ({abs(nb[v] - nb['J0'])} de {'plus' if nb[v] > nb['J0'] else 'moins'})")
        d.text((x + (132 if lettre else 18), y + 52), t, font=pol(23, True), fill=OR if lettre else GRIS)
        for j, l in enumerate(lignes):
            d.text((x + 18, y + 96 + 26 * j), l, font=pol(21), fill=GRIS)
    y += 178 + 26

    # 1. la main ouverte, de près
    y = rangee(im, d, y, "1. La main ouverte, de près", "le dos de la main, puis la paume (bras nu de Varga)")
    h = 480
    for i, (v, *_) in enumerate(COLS):
        x = colonne(i)
        cadre_(im, x, y, LC, h)
        V, _ = equiper(varga(), v, {"right_arm": "ouverte"})
        A = [q for q in V if q.os == "right_arm" and q.nom != "épaulette"]
        for j, yaw in enumerate((-66, 112)):
            poser_(im, rendre2(A, LC // 2 - 6, h, yaw, 6, 9.3, (-6, 10.05, -.45)), x + j * (LC // 2 + 6), y)
        d.line((x + LC // 2, y + 24, x + LC // 2, y + h - 24), fill=(58, 63, 74), width=2)
        etiquette(d, (x + LC * .25, y + h - 34), "le dos", pol(20, True), GRIS, True)
        etiquette(d, (x + LC * .75, y + h - 34), "la paume", pol(20, True), GRIS, True)
    y += h + 26

    # 2. le PNJ entier
    y = rangee(im, d, y, "2. Sur le PNJ en entier", "Varga à la taille où on lui parle : c'est ce qu'on verra le plus souvent")
    h = 800
    for i, (v, *_) in enumerate(COLS):
        x = colonne(i)
        cadre_(im, x, y, LC, h, ombres=[(LC // 2, h - 52, 150)])
        V, _ = equiper(varga(), v)
        poser_(im, rendre2(V, LC, h, -27, 5, 39.5, (0, 6.9, 0), pose=REPOS), x, y)
        etiquette(d, (x + LC / 2, y + h - 32), f"Varga entier : {faces2(V)} faces", pol(20, True), GRIS, True)
    y += h + 26

    # 3. au repos, à la sortie d'une manche longue
    y = rangee(im, d, y, "3. Au repos, le long du corps", "la main qui sort d'une manche longue (le Guide)")
    h = 440
    for i, (v, *_) in enumerate(COLS):
        x = colonne(i)
        cadre_(im, x, y, LC, h)
        V, _ = equiper(guide(), v)
        poser_(im, rendre2(V, LC, h, 52, 7, 10.4, (5.4, 9.5, 0), pose=REPOS), x, y)
    y += h + 26

    # 4. la radio
    y = rangee(im, d, y, "4. La main tient un objet", "Varga parle à la radio")
    for i, (v, *_) in enumerate(COLS):
        x = colonne(i)
        cadre_(im, x, y, LC, h)
        V, _ = equiper(varga(), v, {"right_arm": "prise"})
        poser_(im, rendre2(V + radio_en_main(v), LC, h, -24, 6, 12.0, (-2.9, 1.3, 0), **VP[2][1]), x, y)
    y += h + 26

    # 5. montrer du doigt
    y = rangee(im, d, y, "5. Il montre du doigt", "vu de côté")
    h = 340
    for i, (v, *_) in enumerate(COLS):
        x = colonne(i)
        cadre_(im, x, y, LC, h)
        V, _ = equiper(varga(), v, {"right_arm": "index"})
        if v == "J0":
            V = V + index("right_arm")()
        c = monde("right_arm", (-1, 7.6, 0), **POINTE)
        poser_(im, rendre2(V, LC, h, -84, 4, 9.7, (c[0], c[1] + .25, c[2] - 2.6), **POINTE), x, y)
    y += h + 22
    for l in ("Une « face » est un petit rectangle que le jeu doit dessiner : moins il y en a, plus c'est léger. Un PNJ entier en compte aujourd'hui environ 150, ses deux mains comprises.",
              "J2, J3 et J4 : les doigts se plient, il faudra donc les animer (deux ou trois articulations de plus par main). J1 : quand il montre du doigt, un petit bloc sort le temps du geste (5 faces).",
              "Rien de tout cela n'a encore été essayé dans le jeu : ni le coût, ni les mains qui tiennent une arme."):
        d.text((M, y), l, font=pol(23), fill=GRIS)
        y += 32
    SORTIE.mkdir(exist_ok=True)
    f = SORTIE / "mains.jpg"
    im.crop((0, 0, W, y + 22)).convert("RGB").save(f, quality=90, subsampling=0)
    print(f.name, (W, y + 22), os.path.getsize(f) // 1024, "ko", nb)


if __name__ == "__main__":
    planche()
