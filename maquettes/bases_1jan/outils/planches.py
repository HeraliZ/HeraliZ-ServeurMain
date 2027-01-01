"""Les cinq planches de la proposition « bases de clan » (1/01), en JPG dans maquettes/bases_1jan/.

    python maquettes/bases_1jan/outils/planches.py [1 2 3 4 5]"""
import math
import sys

import numpy as np

from bases import *  # noqa: F401,F403
from bases import AP, AXE, B, CHOIX, COTE, DEPENDANCES, FACADE, FUSIBLES, MARGE, MOD, TYPES, Volume, batir, contour, poser, terrain
from commun import CLAIR, FOND, GRIS, SORTIE, Image, ImageDraw, police

E_ = 10                                                              # écart entre deux images
NOMS = {"maison_1": "Maison 1, la cabane", "maison_2": "Maison 2, renforcée", "maison_3": "Maison 3, fortifiée", "garage": "Garage", "entrepot": "Entrepôt", "atelier": "Atelier", "fonderie": "Fonderie"}


# ------------------------------------------------------------------------------------------ mise en page
def page(largeur, hauteur, titre, sous):
    im = Image.new("RGB", (largeur, hauteur), FOND)
    d = ImageDraw.Draw(im)
    d.text((30, 40), titre, font=police(40), fill=CLAIR, anchor="lm")
    d.text((30, 84), sous, font=police(23, False), fill=GRIS, anchor="lm")
    return im, d


def legende(im, t, sous=""):
    """Bandeau SOUS l'image (78 points) : une phrase en gros, une en petit."""
    h = 78
    o = Image.new("RGB", (im.width, im.height + h), (33, 35, 41))
    o.paste(im, (0, 0))
    im, d = o, ImageDraw.Draw(o)
    d.text((18, im.height - h + 25), t, font=police(25), fill=CLAIR, anchor="lm")
    if sous:
        d.text((18, im.height - 24), sous, font=police(19, False), fill=(200, 205, 212), anchor="lm")
    return im


def enregistrer(im, nom):
    q = 92
    while True:
        im.save(SORTIE / nom, quality=q, optimize=True, progressive=True, subsampling=0)
        if (SORTIE / nom).stat().st_size < 3_500_000 or q <= 70:
            break
        q -= 4
    print(nom, im.size, "%.1f Mo" % ((SORTIE / nom).stat().st_size / 1e6))


# ------------------------------------------------------------------------------------------ places coloriées
def projeter(p, oeil, la, ta, champ, L, H):
    av, dr, ht = AP._dir(la, ta)
    q = np.asarray(p, float) - np.asarray(oeil, float)
    a, ty = q @ av, math.tan(math.radians(champ) / 2)
    return L / 2 + (q @ dr) / (a * ty * L / H) * L / 2, H / 2 - (q @ ht) / (a * ty) * H / 2


def niveau(v, y, L, H, places):
    """Un niveau vu d'en haut, toit et plafond ôtés ; places : dessine les emplacements coloriés et leurs numéros (les mêmes partout)."""
    sc = AP.coupe(AP.scene(v, rue=False, marge=14).clair(9), y + 3)
    la, ta, champ = 180, 66, 30
    # le boîtier est dehors, à droite de la porte : la marge du bas le montre
    oeil = AP.cadrer((1, y + 1, 1, v.larg + 1, y + 2, v.prof + (2.2 if y == 0 else 1)), la, ta, champ, L / H, 1.04)
    im = AP.vue(sc, oeil, la, ta, L, H, champ, 6000, 60)
    if not places:
        return im
    im = im.convert("RGB")
    d = ImageDraw.Draw(im, "RGBA")
    P = lambda x, yy, z: projeter((x, yy, z), oeil, la, ta, champ, L, H)
    n, pastilles = {}, []
    for q in v.places:
        n[q["type"]] = n.get(q["type"], 0) + 1
        if not y <= q["y"] - 1 < y + 3:
            continue
        c = TYPES[q["type"]][1]
        xs, zs = [a for a, _ in q["cases"]], [b for _, b in q["cases"]]
        x0, x1, z0, z1, e = min(xs) + .06, max(xs) + .94, min(zs) + .06, max(zs) + .94, q["y"] + .03
        h = e + (.55 if q["type"] != "vehicule" else .3)
        bas, haut = [(x0, z0), (x1, z0), (x1, z1), (x0, z1)], None
        d.polygon([P(a, e, b) for a, b in bas], fill=c + (255,))
        for (a, b), (a2, b2) in zip(bas, bas[1:] + bas[:1]):
            d.polygon([P(a, e, b), P(a2, e, b2), P(a2, h, b2), P(a, h, b)], fill=tuple(int(k * .72) for k in c) + (255,))
        haut = [P(a, h, b) for a, b in bas]
        d.polygon(haut, fill=c + (255,))
        d.line(haut + haut[:1], fill=(255, 255, 255, 190), width=2)
        pastilles.append((P((x0 + x1) / 2, h, (z0 + z1) / 2), str(n[q["type"]])))
    for (x, yy), t in pastilles:
        d.text((x, yy), t, font=police(round(H / 22)), fill=(18, 20, 24), anchor="mm")
    if y == 0:
        x, yy, z, _ = v.boitier_en
        a, b = P(x + .5, yy + .5, z + .3)
        r = H / 34
        d.ellipse((a - r, b - r, a + r, b + r), fill=TYPES["boitier"][1] + (255,), outline=(18, 20, 24), width=2)
        d.text((a, b), "B", font=police(round(r * 1.25)), fill=(18, 20, 24), anchor="mm")
    return im


def cle(d, x, y, types, taille=22):
    for t in types:
        nom, c = TYPES[t]
        if t == "boitier":
            d.ellipse((x, y - 13, x + 26, y + 13), fill=c)
            d.text((x + 13, y), "B", font=police(17), fill=(18, 20, 24), anchor="mm")
        else:
            d.rectangle((x, y - 12, x + 26, y + 12), fill=c)
        d.text((x + 36, y), nom, font=police(taille), fill=CLAIR, anchor="lm")
        x += 36 + d.textlength(nom, font=police(taille)) + 34


def compte(nom):
    n = {}
    for q in batir(nom, False).places:
        n[q["type"]] = n.get(q["type"], 0) + 1
    mots = {"rangement": ("rangement", "rangements"), "etagere": ("étagère", "étagères"), "table": ("table", "tables"), "four": ("four", "fours"), "vehicule": ("véhicule", "véhicules")}
    return ", ".join("%d %s" % (n[k], mots[k][n[k] > 1]) for k in ("vehicule", "rangement", "etagere", "table", "four") if k in n)


# ------------------------------------------------------------------------------------------ 1
def planche_1():
    L, H = 1190, 880
    boite = (MARGE, 0, MARGE + 1, MARGE + COTE, 20, MARGE + COTE + 1)
    la, ta, champ = 157, 29, 36
    oeil = AP.cadrer(boite, la, ta, champ, L / (H - 78), 1.0)
    textes = [("1. Le terrain est libre", "31 x 31 blocs, toujours à la même place. Une pancarte le dit."), ("2. Maison 1 et grillage", "Cabane de bois, 9 x 7. 4 places. 9 fusibles."),
              ("3. Maison 2, tôle et garage", "Maison de pierre, 13 x 11, 2 niveaux. 11 places. 27 fusibles."), ("4. Maison 3, béton, garage et atelier", "Maison de béton, 17 x 13, 2 niveaux et salle forte. 15 places. 42 fusibles.")]
    im, d = page(2 * L + 3 * E_, 110 + 2 * (H + E_) + 60 + 400, "Le même terrain, du premier jour à la grosse base", "La maison reste au même endroit, l'entrée du même côté. Ce qui change se voit de loin.")
    for e in range(4):
        sc = AP.scene(terrain(e), rue=False, marge=60)
        im.paste(legende(AP.vue(sc, oeil, la, ta, L, H - 78, champ, 6000, 24, 1.8), *textes[e]), (E_ + (e % 2) * (L + E_), 110 + (e // 2) * (H + E_)))
    y = 110 + 2 * (H + E_)
    d.text((30, y + 28), "Les quatre contours, vus de la route", font=police(28), fill=CLAIR, anchor="lm")
    l = (2 * L + E_ - 3 * E_) // 4
    for k, (n, t, s) in enumerate((("bois", "Clôture de bois", "Aucune défense, pas de boîtier"), ("grillage", "Grillage", "3 blocs et pointes, portail à pied"), ("tole", "Tôle", "4 blocs, portail pour véhicule"), ("beton", "Béton", "4 blocs et barbelés, portail blindé"))):
        v = Volume(40, 20, 40, cave=1)
        v.boite(0, 0, 0, 39, 0, 39, "grass_block")
        v.boite(17, 0, 26, 21, 0, 39, "gravel")
        contour(v, n, 4, 2, 34, 30)
        v.raccords()
        sc = AP.scene(v, rue=False, marge=40)
        i = AP.vue(sc, AP.cadrer((11, 0, 29, 27, 7, 31), 163, 12, 40, l / 312, 1.0), 163, 12, l, 312, 40, 6000, 14, 1.8)
        im.paste(legende(i, t, s), (E_ + k * (l + E_), y + 60))
    enregistrer(im, "1_le_terrain_grandit.jpg")


# ------------------------------------------------------------------------------------------ 2
def planche_2():
    L, H = 1190, 850
    rangs = [("maison_1", 0), ("maison_2", 0), ("maison_2", 1), ("maison_3", 0), ("maison_3", 1)]
    im, d = page(2 * L + 3 * E_, 170 + 5 * (H + E_) + 3 * 56, "Les places de chaque maison", "À gauche : la maison vide, chaque place est un emplacement à meubler. À droite : la même, avec des meubles du serveur. Toit ôté, la porte est en bas.")
    cle(d, 30, 136, ("rangement", "etagere", "table", "boitier"), 24)
    y, avant = 170, None
    for nom, k in rangs:
        vide, plein = batir(nom, False), batir(nom)
        if nom != avant:
            d.text((30, y + 28), "%s : %s, %d fusibles" % (NOMS[nom], compte(nom), FUSIBLES[nom]), font=police(30), fill=CLAIR, anchor="lm")
            y, avant = y + 56, nom
        e = vide.etages[k]
        t = "Plain-pied" if len(vide.etages) == 1 else ("Rez-de-chaussée", "Étage")[k]
        im.paste(AP.cartouche(niveau(vide, e, L, H, True), t + ", vide", 22), (E_, y))
        im.paste(AP.cartouche(niveau(plein, e, L, H, False), t + ", meublé", 22), (L + 2 * E_, y))
        y += H + E_
    enregistrer(im, "2_les_places.jpg")


# ------------------------------------------------------------------------------------------ 3
def planche_3():
    L, H = 640, 560
    im, d = page(4 * L + 5 * E_, 170 + 62 + 3 * (H + E_), "Les quatre dépendances, deux au plus par terrain", "Toutes ont la même taille au sol, 9 x 9 : elles se posent à gauche ou à droite de la cour. En haut dehors, au milieu les places, en bas meublées.")
    cle(d, 30, 136, ("rangement", "etagere", "table", "four", "vehicule", "boitier"), 24)
    for k, nom in enumerate(DEPENDANCES):
        x, y = E_ + k * (L + E_), 170
        d.text((x + 6, y + 18), NOMS[nom], font=police(28), fill=CLAIR, anchor="lm")
        d.text((x + 6, y + 47), compte(nom), font=police(20, False), fill=GRIS, anchor="lm")
        v = batir(nom)
        sc = AP.scene(v, rue=False, marge=30)
        im.paste(AP.vue(sc, AP.cadrer((0.5, 0, 0.5, 10.5, 11, 10.5), 148, 20, 40, L / H, .97), 148, 20, L, H, 40, 6000, 14, 1.8), (x, y + 62))
        im.paste(niveau(batir(nom, False), 0, L, H, True), (x, y + 62 + H + E_))
        im.paste(niveau(v, 0, L, H, False), (x, y + 62 + 2 * (H + E_)))
    enregistrer(im, "3_dependances.jpg")


# ------------------------------------------------------------------------------------------ 4
def planche_4():
    import modeles as MO
    import apercu_meubles as AM
    D = MO.fabriquer(False)
    fond = (122, 128, 136)
    rangs = [(560, [("boitier_vide", "Boîtier vide", "posé au mur, la base n'est pas protégée", -28, 12, 11.5), ("boitier_plein", "Boîtier plein", "les fusibles tiennent portes et rangements", -28, 12, 11.5),
                    ("boitier_attaque", "Boîtier attaqué", "le pilleur a accroché son décodeur", -28, 12, 11.5), ("panneau_terrain", "Terrain à prendre", "3 blocs de large, sur le terrain vide", 24, 8, 27)]),
             (420, [("fusible_petit", "Petit fusible", "bague verte", 24, 18, 7.9), ("fusible_moyen", "Fusible moyen", "bague jaune", 24, 18, 7.9), ("fusible_gros", "Gros fusible", "bague rouge, pattes de cuivre", 24, 18, 7.9), ("alarme", "Alarme", "gyrophare et sirène, au-dessus de la porte", 28, 10, 8.5)]),
             (460, [("decodeur_petit", "Petit décodeur", "bande verte, tient dans la main", 26, 20, 12), ("decodeur_moyen", "Décodeur moyen", "bande jaune, coins renforcés", 26, 20, 12), ("decodeur_gros", "Gros décodeur", "bande rouge, valise à clavier", 26, 20, 12)])]
    LT = 2400
    im, d = page(LT, 110 + sum(h + E_ for h, _ in rangs), "La sécurité : boîtier, fusibles, décodeurs", "La couleur dit la taille, sur le fusible comme sur le décodeur : vert petit, jaune moyen, rouge gros. Petits modèles légers, nombre de faces indiqué.")
    y = 110
    for h, l in rangs:
        w = (LT - E_ * (len(l) + 1)) // len(l)
        for k, (n, t, s, a, b, ray) in enumerate(l):
            m, P = D[n]
            i = AM.image([(m.quads(), P.img)], a, b, w, h - 78, ray=ray, fond=fond).convert("RGB")
            im.paste(legende(i, t, "%s  (%d faces)" % (s, m.compte())), (E_ + k * (w + E_), y))
        y += h + E_
    enregistrer(im, "4_securite.jpg")


# ------------------------------------------------------------------------------------------ 5
def planche_5():
    L, H = 790, 900
    im, d = page(4 * L + 5 * E_, 110 + H + E_, "Le raid en quatre images", "Plus le clan a mis de fusibles, plus il faut de décodeurs. D'abord le portail, puis la maison.")
    m = batir("maison_3")
    x, y, z, f = m.boitier_en
    m.boitier(x, y, z, f, "boitier_attaque")
    t = terrain(3, maison=m, modele="boitier_attaque")
    q = t.notes["boitier"]
    o = terrain(3, maison=m, ouvert=True, modele="boitier_grille")
    bx, bz = AXE - m.larg // 2 - 1 + x, FACADE - m.prof + z
    S1, S2 = AP.scene(t, rue=False, marge=40), AP.scene(o, rue=False, marge=40)
    v1 = AP.vue(S1, (q[0] - .9, 2.9, q[2] + 4.0), 199, 7, L, H - 78, 46, 6000, 14, 1.8)
    v2 = AP.vue(S2, (AXE - .8, 2.8, q[2] + 8.5), 184, 1, L, H - 78, 58, 6000, 14, 1.8)
    v3 = AP.vue(S1, (bx - 1.0, 2.9, bz + 4.0), 197, 7, L, H - 78, 48, 6000, 14, 1.8)
    # la salle forte, rangements ouverts, porte ouverte
    garde = dict(CHOIX[3])
    CHOIX[3] = dict(garde, rangement=["l:t5_armoire_fusils_ouverte", "l:t5_casier_militaire_ouvert", "l:t5_armoire_fusils_ouverte", "l:t4_cantine_ouverte"] + garde["rangement"][4:])
    s = batir("maison_3")
    CHOIX[3] = garde
    print("avis :", s.avis)
    for a, b, c in [(a, b, c) for a in (7,) for b in (1, 2, 3) for c in (3, 4, 5)]:
        s.pose(a, b, c, "air")
    s.pose(7, 1, 4, "b:qe_containment_door_ouverte[facing=east]")
    v4 = AP.vue(AP.scene(s, rue=False, marge=14).clair(13), (6.9, 2.7, 4.6), 96, 11, L, H - 78, 60, 6000, 30, 1.8)
    for k, (i, a, b) in enumerate(((v1, "1. Le portail", "Le pilleur accroche ses décodeurs au boîtier du contour."), (v2, "2. Le portail s'ouvre", "Tout le terrain est à découvert."), (v3, "3. La maison", "Elle a son propre boîtier, l'alarme sonne."),
                                   (v4, "4. La salle forte", "Porte ouverte, rangements ouverts."))):
        im.paste(legende(i, a, b), (E_ + k * (L + E_), 110))
    enregistrer(im, "5_le_raid.jpg")


if __name__ == "__main__":
    for k in sys.argv[1:] or "12345":
        globals()["planche_" + k]()
