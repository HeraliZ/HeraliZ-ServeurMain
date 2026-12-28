"""Les trois planches.   python planches2.py [zombies] [gros] [demembrement]   (PETIT=1 : aperçu dans TRAVAIL)"""
import os
import sys
from demembre import *
from essai import vue, W_

PETIT = os.environ.get("PETIT")
OUT = ICI.parent / "planches"
CLAIR, GRIS, OR = (238, 240, 244), (160, 167, 180), (232, 195, 106)
MENTION = "Rendus de programme (pas des captures du jeu). Toujours des blocs de Minecraft, textures en pixels non lissés."
INFO = [("Le Détenu", "Ventre vide, on voit la colonne"), ("Le Policier", "Nuque brisée, bras arraché"), ("Le Soldat", "Demi-crâne, avant-bras décharné"), ("La Patiente", "Bras trop longs, flanc ouvert"),
        ("Le Mécano", "Troué de part en part, sans mâchoire"), ("Le Randonneur", "Tibia à nu, mâchoire démise"), ("Le Chasseur", "Visage arraché, flanc et bras à l'os"), ("Le Civil", "Scalpé, tripes dehors")]


def page(W, H, titre, sous):
    im = Image.new("RGBA", (W, H), (20, 22, 27, 255))
    d = ImageDraw_(im)
    d.text((40, 26), titre, font=pol(46, True), fill=CLAIR)
    for i, l in enumerate(sous):
        d.text((40, 90 + 32 * i), l, font=pol(24), fill=GRIS)
    return im, d


def ImageDraw_(im):
    from PIL import ImageDraw
    return ImageDraw.Draw(im)


def garder(im, nom):
    im = im.convert("RGB")
    if PETIT:
        im.resize((im.width * 5 // 8, im.height * 5 // 8), Image.LANCZOS).save(W_ / nom.replace(".jpg", ".png")); return
    OUT.mkdir(exist_ok=True)
    im.save(OUT / nom, quality=90, subsampling=0)
    print(nom, im.size, (OUT / nom).stat().st_size // 1024, "ko")


def decor(im, x, y, w, h, nuit=False, ombres=()):
    im.paste(fond(w, h, ombres=ombres, **(dict(haut=(17, 20, 30), bas=(9, 10, 15)) if nuit else {})), (x, y))


def montre(im, B, P, x, y, w, h, yaw, **k):
    r = vue(B, P, w, h, yaw, fnd=False, **k)
    im.alpha_composite(r, (x, y)) if x >= 0 else None


def tous():
    L = []
    for t, f in TOUS:
        B, P = f()
        P = au_sol(B, P)
        cuire(B)
        L.append((t, B, P))
    return L


def zombies(L):
    from zombies import eventre
    CW, CH, G = 640, 700, 300
    W, H = 40 + G + 20 + 4 * CW + 40, 180 + 2 * (CH + 110) + 40 + 560 + 90
    im, d = page(W, H, "Zombies : la famille de L'Éventré, huit nouveaux", [MENTION, "Chacun : trois quarts et face. À gauche, L'Éventré que vous aviez choisi, pour comparer. Aujourd'hui en jeu : 78 faces par zombie."])
    y = 180
    Bo, k = eventre()
    from moteur import rendre as ancien, faces as nf
    d.text((40, y), "TÉMOIN : L'Éventré", font=pol(26, True), fill=GRIS); d.text((40, y + 36), f"le modèle aimé, {nf(Bo)} faces", font=pol(20), fill=GRIS)
    decor(im, 40, y + 74, G, 2 * CH + 110, ombres=[(G / 2, 536, 80), (G / 2, 1236, 80)])
    for i, a in enumerate((-30, 0)):
        im.alpha_composite(ancien(Bo, G, 560, a, 6, 43, (0, 7.6, 0), ss=2, **k), (40, y + 74 + 70 + i * 700))
    for i, (t, B, P) in enumerate(L):
        x, yy = 40 + G + 20 + (i % 4) * CW, y + (i // 4) * (CH + 110)
        d.text((x + 8, yy), t, font=pol(28, True), fill=OR); d.text((x + 8, yy + 38), f"{INFO[i][1]}  ·  {faces(B)} faces", font=pol(20), fill=GRIS)
        decor(im, x, yy + 74, CW - 10, CH, ombres=[(162, CH - 78, 95), (454, CH - 78, 90)])
        F = vue(B, P, 500, CH, -32, 43, (0, 7.6, 0), fnd=False); im.alpha_composite(F, (x - 88, yy + 74))
        F = vue(B, P, 400, CH, 0, 43, (0, 7.6, 0), fnd=False); im.alpha_composite(F, (x + 254, yy + 74))
    y += 2 * (CH + 110) + 10
    d.text((40, y), "La nuit, lune seule : on voit d'abord les yeux", font=pol(28, True), fill=CLAIR)
    y += 44
    pas = (W - 80) // 8
    decor(im, 40, y, W - 80, 560, True, [(pas * (i + .5), 510, 100) for i in range(8)])
    for i, (t, B, P) in enumerate(L):
        im.alpha_composite(vue(B, P, pas + 60, 560, -18, 39, (0, 7.6, 0), NUIT, fnd=False), (10 + pas * i, y))
    d.text((40, y + 576), "Faces calculées de près ; au-delà d'une dizaine de blocs, une version sans doigts séparés (10 à 20 faces de moins par zombie). Le coût en jeu n'est pas encore mesuré.", font=pol(22), fill=GRIS)
    garder(im, "planche_zombies_v2.jpg")


def gros(L):
    D = {t: (B, P) for t, B, P in L}
    ch = [("Le Détenu", "D", -24, 12), ("Le Policier", "G", -28, 10), ("Le Chasseur", "D", 26, 26), ("La Patiente", "D", -20, 0)]
    CW, CH = 610, 560
    im, d = page(80 + 4 * CW, 170 + 3 * (CH + 56) + 30, "De près : têtes, mains, cages thoraciques", [MENTION, "Orbites, nez et espaces entre les côtes sont de vrais trous : on voit le fond sombre derrière."])
    for i, (t, c, yt, yc) in enumerate(ch):
        B, P = D[t]
        M = reperes(P)
        for j, (n, os, loc, cadre, yaw, pit) in enumerate((("tête", "tete", (0, -3.6, -2), 12.5, yt, 3), ("main", "rang" + c, (0, .6, 0), 7.2, yt + 4, 24), ("thorax", "torse", (.3 if t != "La Patiente" else -1.6, -6.6, -2), 13, yc, 0))):
            R, o = M[os]
            x, y = 40 + i * CW, 170 + j * (CH + 56)
            d.text((x + 6, y), f"{t}, {n}", font=pol(25, True), fill=OR)
            decor(im, x, y + 38, CW - 10, CH)
            sel = B
            if j == 2:
                sel = [b for b in B if b.os.startswith(("torse", "bassin", "cuisse", "tete"))]
            if j == 1:
                sel = [b for b in B if b.os[-1] == c and not b.os.startswith(("cuisse", "tibia", "pied"))]
            im.alpha_composite(vue(sel, P, CW - 10, CH, yaw, cadre, tuple(R @ np.array(loc, float) + o), pitch=pit, fnd=False), (x, y + 38))
    garder(im, "gros_plans.jpg")


def demembrement():
    W, H1, HP, H2 = 2560, 600, 440, 640
    im, d = page(W, 170 + 80 + H1 + HP + 110 + H2 + 80, "Le démembrement, étape par étape", [MENTION, "Le même zombie du début à la fin. Chaque partie s'abîme à part : jambe, bras, tête. Sang sombre, presque brun."])
    y = 170
    d.text((40, y), "ON TIRE DANS LA JAMBE", font=pol(28, True), fill=OR)
    x, w, wr = 40, 440, 720
    for i, (t, k, e) in enumerate(JAMBE):
        B, P, E_ = etat(k, e)
        print(t, faces(B), "faces")
        M = reperes(P)
        S = B + E_
        d.text((x + 6, y + 42), f"{i + 1}. {t}", font=pol(23, True), fill=CLAIR)
        if i < 4:
            decor(im, x, y + 80, w - 8, H1, ombres=[((w - 8) / 2, H1 - 66, 105)])
            im.alpha_composite(vue(S, P, w - 8, H1, (-30, -30, -30, -14)[i], 42, (0, 7.8, 0), fnd=False), (x, y + 80))
            decor(im, x, y + 88 + H1, w - 8, HP)
            c = M["tibiaG"][1] + (0, 2.2, 0)
            im.alpha_composite(vue([b for b in S if not b.os.startswith(("bras", "avb", "main", "d", "rang", "pouce"))], P, w - 8, HP, (-30, -30, -30, -14)[i], 13.5, tuple(c), pitch=8, fnd=False), (x, y + 88 + H1))
        else:
            decor(im, x, y + 80, wr, H1, ombres=[(wr / 2 + 90, H1 - 165, 250)])
            im.alpha_composite(vue(S, P, wr, H1, 56, 34, (0, 15.5, -3.4), pitch=12, fnd=False), (x, y + 80))
            decor(im, x, y + 88 + H1, wr, HP)
            im.alpha_composite(vue(S, P, wr, HP, 112, 15, tuple(M["cuisseG"][1] + (0, .4, 2.5)), pitch=16, fnd=False), (x, y + 88 + H1))
        x += w
    y += 88 + H1 + HP + 26
    d.text((40, y), "DANS LE BRAS", font=pol(28, True), fill=OR); d.text((40 + 2 * 496 + 20, y), "DANS LA TÊTE", font=pol(28, True), fill=OR)
    for i, (t, k, e) in enumerate(BRAS + TETE):
        B, P, E_ = etat(k, e, 78)
        print(t, faces(B), "faces")
        x = 40 + i * 496 + (0 if i < 2 else 20)
        w = 488 if i < 4 else 476
        decor(im, x, y + 80, w, H2, ombres=[(w / 2, H2 - 58, 120)])
        d.text((x + 6, y + 42), f"{i + 1 if i < 2 else i - 1}. {t}", font=pol(23, True), fill=CLAIR)
        im.alpha_composite(vue(B + E_, P, w, H2, -30 if i >= 2 else 24, 40, (0, 6.8 if i >= 2 else 7.6, 0), fnd=False), (x, y + 80))
    d.text((40, y + 80 + H2 + 14), "Une partie abîmée est remplacée par une autre, déjà dessinée : 84 à 108 faces selon l'état. Les morceaux de chair disparaissent en deux secondes.", font=pol(22), fill=GRIS)
    garder(im, "planche_demembrement.jpg")


if __name__ == "__main__":
    q = sys.argv[1:] or ["zombies", "gros", "demembrement"]
    if "demembrement" in q:
        demembrement()
    if set(q) & {"zombies", "gros"}:
        L = tous()
        for t, B, P in L:
            a = atlas(B)
            print(t, faces(B), "faces, de loin", faces(B, True), ", texture 512 :", "non" if a is None else f"{a[1]:.0%}")
        if "zombies" in q:
            zombies(L)
        if "gros" in q:
            gros(L)
