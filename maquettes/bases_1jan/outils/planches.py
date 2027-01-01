"""Les planches de la proposition « bases de clan », version 2, en JPG dans maquettes/bases_1jan/ (v2_…).

    python maquettes/bases_1jan/outils/planches.py [0 1 2 3 4 5 6]"""
import math
import sys

import numpy as np

from bases import *  # noqa: F401,F403
from bases import AP, AXE, B, COTE, DEPENDANCES, FACADE, FUSIBLES, MARGE, MOD, TYPES, Volume, batir, contour, finir, terrain
from commun import CLAIR, FOND, GRIS, SORTIE, Image, ImageDraw, police

E_ = 10                                                              # écart entre deux images
NOMS = {"maison_1": "Maison 1, l'abri", "maison_2": "Maison 2, renforcée", "maison_3": "Maison 3, fortifiée", "garage": "Garage", "entrepot": "Entrepôt", "atelier": "Atelier", "fonderie": "Fonderie"}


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
    mots = {"rangement": ("rangement", "rangements"), "etagere": ("étagère", "étagères"), "etabli": ("établi", "établis"), "trousse": ("trousse de soins", ""), "coeur": ("cœur", ""), "four": ("four", "fours"), "vehicule": ("véhicule", "véhicules")}
    return ", ".join("%d %s" % (n[k], mots[k][n[k] > 1]) for k in ("vehicule", "rangement", "etagere", "etabli", "four", "trousse", "coeur") if k in n)


# ------------------------------------------------------------------------------------------ 0
def planche_0():
    L, H = 1190, 800
    im, d = page(2 * L + 3 * E_, 110 + 3 * (H + E_), "Les trois maisons", "Une seule famille : des murs d'une matière, des poteaux et un bandeau d'acier sombre, des toits plats. De l'abri au fortin.")
    textes = [("Maison 1, l'abri", "Module de chantier aménagé, 9 x 7, une pièce de vie."), ("Maison 2, renforcée", "Pierre, 13 x 11. Séjour, atelier et stockage en bas ; chambre et salle d'eau en haut."),
              ("Maison 3, fortifiée", "Béton, 17 x 13. Sas, séjour, atelier, réserve et salle forte en bas ; dortoir et poste de garde en haut.")]
    for k in range(3):
        v = batir("maison_%d" % (k + 1))
        sc = AP.scene(v, rue=False, marge=60)
        haut = (6, 10, 10)[k]
        for c, (la, ta, t) in enumerate(((207, 9, textes[k]), (146, 24, ("", "")))):
            i = AP.vue(sc, AP.cadrer((0, 0, 1, v.larg + 2, haut + 1.5 * c, v.prof + 2.5), la, ta, 42, L / (H - 78 * (c == 0)), 1.0), la, ta, L, H - 78 * (c == 0), 42, 6000, 14, 1.8)
            im.paste(legende(i, *t) if c == 0 else i, (E_ + c * (L + E_), 110 + k * (H + E_)))
    enregistrer(im, "v2_0_les_maisons.jpg")


# ------------------------------------------------------------------------------------------ 1
def planche_1():
    L, H = 1190, 880
    la, ta, champ = 205, 31, 36
    oeil = AP.cadrer((MARGE, 0, MARGE + 1, MARGE + COTE, 9, MARGE + COTE + 1), la, ta, champ, L / (H - 78), 1.0)
    textes = [("1. Le terrain est libre", "31 x 31 blocs, toujours à la même place. Une pancarte le dit, en trois langues."), ("2. Maison 1 et grillage", "L'abri de chantier, 9 x 7. 4 places de meubles. 9 cases de fusibles."),
              ("3. Maison 2, tôle et garage", "Maison de pierre, 13 x 11, 2 niveaux. 11 places de meubles. 27 cases de fusibles."), ("4. Maison 3, béton, garage et atelier", "Maison de béton, 17 x 13, 2 niveaux et salle forte. 15 places de meubles. 42 cases de fusibles.")]
    im, d = page(2 * L + 3 * E_, 110 + 2 * (H + E_) + 60 + 400, "Le même terrain, du premier jour à la grosse base", "La maison reste au même endroit, l'entrée du même côté. Ce qui change se voit de loin.")
    for e in range(4):
        sc = AP.scene(terrain(e), rue=False, marge=60)
        im.paste(legende(AP.vue(sc, oeil, la, ta, L, H - 78, champ, 6000, 160, 1.8), *textes[e]), (E_ + (e % 2) * (L + E_), 110 + (e // 2) * (H + E_)))
    y = 110 + 2 * (H + E_)
    d.text((30, y + 28), "Les quatre contours, vus de la route", font=police(28), fill=CLAIR, anchor="lm")
    l = (2 * L + E_ - 3 * E_) // 4
    for k, (n, t, s) in enumerate((("bois", "Clôture de bois", "Aucune défense, pas de boîtier"), ("grillage", "Grillage", "3 blocs, portail à pied"), ("tole", "Tôle", "4 blocs, portail pour véhicule"), ("beton", "Béton", "4 blocs et barbelés, portail blindé"))):
        v = Volume(COTE, 20, COTE + 14, cave=1)
        v.boite(0, 0, 0, COTE - 1, 0, COTE + 13, "grass_block")
        v.boite(13, 0, 18, 17, 0, COTE + 13, "gravel")
        c = contour("contour_" + n)
        if c.boitier_en:
            c.monter()
        v.coller(c, 0, 0, 0, 0)
        finir(v)
        sc = AP.scene(v, rue=False, marge=40)
        i = AP.vue(sc, AP.cadrer((7.5, 0, 28, 23.5, 7, 30), 197, 12, 40, l / 312, 1.0), 197, 12, l, 312, 40, 6000, 14, 1.8)
        im.paste(legende(i, t, s), (E_ + k * (l + E_), y + 60))
    enregistrer(im, "v2_1_le_terrain_grandit.jpg")


# ------------------------------------------------------------------------------------------ 2
def planche_2():
    L, H = 1190, 850
    rangs = [("maison_1", 0), ("maison_2", 0), ("maison_2", 1), ("maison_3", 0), ("maison_3", 1)]
    im, d = page(2 * L + 3 * E_, 170 + 5 * (H + E_) + 3 * 56, "Les places de chaque maison", "À gauche : la maison vide, chaque place est un emplacement à meubler. À droite : la même, avec des meubles achetés. Toit ôté, la porte est en bas.")
    cle(d, 30, 136, ("rangement", "etagere", "etabli", "trousse", "coeur", "boitier"), 24)
    y, avant = 170, None
    for nom, k in rangs:
        vide, plein = batir(nom, False), batir(nom)
        if nom != avant:
            d.text((30, y + 28), "%s : %s, boîtier de %d cases" % (NOMS[nom], compte(nom), FUSIBLES[nom]), font=police(30), fill=CLAIR, anchor="lm")
            y, avant = y + 56, nom
        e = vide.etages[k]
        t = "Plain-pied" if len(vide.etages) == 1 else ("Rez-de-chaussée", "Étage")[k]
        im.paste(AP.cartouche(niveau(vide, e, L, H, True), t + ", vide", 22), (E_, y))
        im.paste(AP.cartouche(niveau(plein, e, L, H, False), t + ", meublé", 22), (L + 2 * E_, y))
        y += H + E_
    enregistrer(im, "v2_2_les_places.jpg")


# ------------------------------------------------------------------------------------------ 3
def planche_3():
    L, H = 640, 560
    im, d = page(4 * L + 5 * E_, 170 + 62 + 3 * (H + E_), "Les quatre dépendances, deux au plus par terrain", "Toutes ont la même taille au sol, 9 x 9 : elles se posent à gauche ou à droite de la cour. En haut dehors, au milieu les places, en bas meublées.")
    cle(d, 30, 136, ("rangement", "etagere", "etabli", "four", "vehicule", "boitier"), 24)
    for k, nom in enumerate(DEPENDANCES):
        x, y = E_ + k * (L + E_), 170
        d.text((x + 6, y + 18), NOMS[nom], font=police(28), fill=CLAIR, anchor="lm")
        d.text((x + 6, y + 47), compte(nom), font=police(20, False), fill=GRIS, anchor="lm")
        v = batir(nom)
        sc = AP.scene(v, rue=False, marge=30)
        im.paste(AP.vue(sc, AP.cadrer((0.5, 0, 0.5, 10.5, 11, 10.5), 148, 20, 40, L / H, .97), 148, 20, L, H, 40, 6000, 14, 1.8), (x, y + 62))
        im.paste(niveau(batir(nom, False), 0, L, H, True), (x, y + 62 + H + E_))
        im.paste(niveau(v, 0, L, H, False), (x, y + 62 + 2 * (H + E_)))
    enregistrer(im, "v2_3_dependances.jpg")


# ------------------------------------------------------------------------------------------ 4
FOND_OBJET = (122, 128, 136)


def _objets(im, d, D, rangs, LT, y):
    import apercu_meubles as AM
    for titre, h, l in rangs:
        if titre:
            d.text((30, y + 28), titre, font=police(28), fill=CLAIR, anchor="lm")
            y += 56
        w = (LT - E_ * (len(l) + 1)) // len(l)
        for k, (n, t, s, a, b, ray) in enumerate(l):
            m, P = D[n]
            i = AM.image([(m.quads(), P.img)], a, b, w, h - 78, ray=ray, fond=FOND_OBJET).convert("RGB")
            im.paste(legende(i, t, "%s  (%d faces)" % (s, m.compte()) if s else "%d faces" % m.compte()), (E_ + k * (w + E_), y))
        y += h + E_
    return y


def planche_4():
    import modeles as MO
    import apercu_meubles as AM
    D = MO.fabriquer(False)
    F = [("petit", "+1"), ("moyen", "+3"), ("gros", "+5"), ("rare", "+20, très rare")]
    rangs = [("Le boîtier au mur : quatre états, lisibles de loin", 560, [("boitier_vide", "Vide", "feu rouge, rien ne protège la base", -28, 12, 11.5), ("boitier_peu", "Peu rempli", "un feu vert : le cas courant", -28, 12, 11.5),
                                                ("boitier_plein", "Rempli", "trois feux verts", -28, 12, 11.5), ("boitier_force", "Forcé", "après un raid : les fusibles sont grillés", -28, 12, 11.5)]),
             ("Les fusibles : la couleur dit la force, la cage dit le trésor", 440, [("fusible_" + n, t, "", 24, 18, 9.2) for n, t in F]),
             ("Les mêmes, grillés : suie, verre fendu, plus de lumière. Ils comptent 0 et se réparent", 440, [("fusible_%s_grille" % n, t.split(",")[0] + " grillé", "", 24, 18, 9.2) for n, t in F]),
             ("Décodeurs, alarme, pancarte", 460, [("decodeur_petit", "Petit décodeur", "", 26, 20, 12), ("decodeur_moyen", "Décodeur moyen", "", 26, 20, 12), ("decodeur_gros", "Gros décodeur", "", 26, 20, 12),
                                                   ("alarme", "Alarme", "", 28, 10, 8.5), ("panneau_terrain", "Terrain libre", "", 24, 8, 27)])]
    LT = 2400
    H = 110 + sum(h + E_ + 56 for _, h, _ in rangs)
    im, d = page(LT, H + 250, "La sécurité : boîtier, fusibles, décodeurs", "Aucun mot peint sur les objets, des dessins. Seule la pancarte écrit, en français, anglais et russe.")
    y = _objets(im, d, D, rangs, LT, 110)
    d.text((30, y + 28), "En case d'inventaire (vraie taille, puis doublée) et posés au sol", font=police(28), fill=CLAIR, anchor="lm")
    x = 30
    for g in ("", "_grille"):
        for n, _ in F:
            m, P = D["fusible_" + n + g]
            for c in (54, 108):
                i = AM.image([(m.quads(), P.img)], 24, 18, c - 4, c - 4, ray=(4.2, 5.6, 8.0, 9.0)[[a for a, _ in F].index(n)], fond=(26, 29, 35)).convert("RGB")
                d.rectangle((x, y + 62, x + c - 1, y + 62 + c - 1), fill=(26, 29, 35), outline=(74, 80, 92))
                im.paste(i, (x + 2, y + 64))
                x += c + 6
            x += 8
    v = Volume(9, 6, 7, cave=1)
    v.boite(0, 0, 0, 8, 0, 6, "d:linoleum_gris")
    for k, (n, _) in enumerate(F):
        v.pose(1 + 2 * k, 1, 2, MOD + "fusible_%s[facing=south]" % n)
        v.pose(1 + 2 * k, 1, 3, MOD + "fusible_%s_grille[facing=south]" % n)
    im.paste(AP.vue(AP.scene(v, rue=False, marge=8), (4.5, 3.6, 7.4), 180, 30, LT - x - 20, 180, 30, 6000, 6, 1.8), (x + 10, y + 62))
    enregistrer(im, "v2_4_securite.jpg")


# ------------------------------------------------------------------------------------------ 5
def planche_5():
    L, H = 790, 900
    im, d = page(4 * L + 5 * E_, 110 + H + E_, "Le raid en quatre images", "Plus le boîtier contient de fusibles, plus il faut de décodeurs. D'abord le portail, puis la maison.")
    m = batir("maison_3", modele="boitier_attaque")
    x, y, z, f = m.boitier_en
    t = terrain(3, maison=m, modele="boitier_attaque")
    q = t.notes["boitier"]
    o = terrain(3, maison=m, ouvert=True, modele="boitier_force")
    bx, bz = AXE - m.larg // 2 - 1 + x, MARGE + 14 - m.prof + z
    S1, S2 = AP.scene(t, rue=False, marge=40), AP.scene(o, rue=False, marge=40)
    v1 = AP.vue(S1, (q[0] - .9, 2.9, q[2] + 4.0), 199, 7, L, H - 78, 46, 6000, 14, 1.8)
    v2 = AP.vue(S2, (AXE - .8, 2.8, q[2] + 7.0), 184, 1, L, H - 78, 58, 6000, 14, 1.8)
    v3 = AP.vue(S1, (bx - 1.4, 2.9, bz + 4.0), 199, 5, L, H - 78, 50, 6000, 14, 1.8)
    s = batir("maison_3")
    s.porte(7, 1, 4, "b:door_bunker", "east", "left", True)
    s.raccords()
    print("avis :", s.avis)
    v4 = AP.vue(AP.scene(s, rue=False, marge=14).clair(13), (9.6, 2.75, 4.7), 96, 8, L, H - 78, 62, 6000, 30, 1.8)
    for k, (i, a, b) in enumerate(((v1, "1. Le portail", "Le pilleur accroche ses décodeurs au boîtier du contour."), (v2, "2. Le portail s'ouvre", "Son boîtier est forcé, ses fusibles sont grillés."), (v3, "3. La maison", "Elle a son propre boîtier. L'alarme sonne."),
                                   (v4, "4. La salle forte", "La porte cède, les coffres sont à portée."))):
        im.paste(legende(i, a, b), (E_ + k * (L + E_), 110))
    enregistrer(im, "v2_5_le_raid.jpg")


# ------------------------------------------------------------------------------------------ 6
def planche_6():
    import modeles as MO
    import modeles_terrain as MT
    D = MO.fabriquer(False, MT.GROUPES)
    T3, rangs = ("petit", "moyen", "grand"), []
    rangs.append(("Rangement : une, deux ou trois caisses. Coffre-fort : il grandit", 460, [("rangement_" + t, "Rangement " + t, "%d cases" % c, 26, 16, 20) for t, c in zip(T3, (54, 108, 162))] + [("coffre_fort_" + t, "Coffre-fort " + t, "", 26, 16, 20) for t in T3]))
    rangs.append(("Étagère : un, deux ou trois rayons. Armoire sécurisée : un, deux ou trois étages de portes", 420, [("etagere_%se" % t if t != "petit" else "etagere_petite", "Étagère %se" % t if t != "petit" else "Étagère petite", "", 24, 14, 25) for t in ("petit", "moyenn", "grand")]
                  + [("armoire_securisee_%se" % t if t != "petit" else "armoire_securisee_petite", "Armoire sécurisée %se" % t if t != "petit" else "Armoire sécurisée petite", "", 24, 14, 25) for t in ("petit", "moyenn", "grand")]))
    rangs.append(("Trousse et plans", 400, [("trousse", "Trousse de soins", "on réapparaît là", 26, 18, 13), ("table_plan", "Plan du terrain", "dehors, près de la porte", 20, 34, 15), ("plan_mural", "Plan de la maison", "dedans, au mur", 16, 6, 11)]))
    rangs.append(("Portails et porte de garage, à créer dans le jeu (fermés, puis ouverts)", 400, [(n, t, s, 24, 12, r) for n, t, s, r in (("portail_grillage", "Portail de grillage", "3 x 3", 31), ("portail_tole", "Portail de tôle", "5 x 4", 44), ("portail_blinde", "Portail blindé", "5 x 4", 44), ("porte_garage", "Porte de garage", "5 x 3", 42))]))
    rangs.append(("", 400, [(n + "_ouvert", "Ouvert", "", 24, 16, r) for n, r in (("portail_grillage", 33), ("portail_tole", 50), ("portail_blinde", 50), ("porte_garage", 42))]))
    LT = 2400
    im, d = page(LT, 110 + sum(h + E_ + 56 * bool(t) for t, h, _ in rangs), "Les meubles à acheter, et les portails", "Pour les tailles, on compte : une, deux, trois. L'établi est celui du serveur, il ne change pas.")
    _objets(im, d, D, rangs, LT, 110)
    enregistrer(im, "v2_6_meubles.jpg")


if __name__ == "__main__":
    for k in sys.argv[1:] or "0123456":
        globals()["planche_" + k]()
