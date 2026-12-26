#!/usr/bin/env python3
"""
Modèles des skins de mêlée (finitions des couteaux, shader camo_<id>) : écrits par ce script, jamais à la main.

    python modules/armes/outils/skins_melee.py

Les finitions des couteaux (Lore, Doppler…) sont dessinées par le shader d'après une carte de positions : pour chaque
point de la texture, la position 3D de la face qui l'utilise (PosMap). Ça demande que chaque face ait SON morceau de
texture. Les modèles des armes de mêlée de LR ne le respectent pas :
  - Lame de Desmoulins (polaris) : beaucoup de faces de la lame partagent un même morceau de texture ou en ont un de
    taille nulle -> elles prenaient en jeu le motif d'une autre face (coupures nettes sur la lame) ;
  - batte (baseball_bat) : un cœur qui court d'un bout à l'autre et des lattes penchées de 1,5 à 3° qui le traversent ->
    faces superposées qui clignotent dès qu'elles n'ont plus la même couleur.
Le modèle de chaque skin est donc une copie propre, avec les mêmes os (mêmes animations, même tenue en main) :
  - polaris_lore_geo : géométrie d'origine, chaque face de la lame (os blade2) reçoit un morceau de texture à elle,
    dans une moitié ajoutée à droite de la texture (polaris_lore_uv.png, deux fois plus large) ; le manche garde ses
    morceaux d'origine (les motifs de la texture servent au manche orné) ;
  - baseball_bat_skin_geo : batte refaite en tronçons à 12 côtés (6 pavés tournés de 30° autour de l'axe, seules leurs
    faces extérieures sont dessinées), même silhouette que celle de LR (pommeau, manche, évasement en 24 marches,
    tonneau, bout arrondi), le manche (pommeau compris) dans l'os « manche » (rôle grip de KnifeType), aucune face qui
    en traverse une autre, chaque face avec son morceau de texture.
"""
import json
import math
import sys
from pathlib import Path

from PIL import Image

MOD = Path(__file__).resolve().parent.parent
MELEE = MOD / "src" / "client" / "resources" / "assets" / "heralisz_melee"
GEO = MELEE / "geo_models" / "melee"
TEX = MELEE / "textures" / "melee"
# lames d'origine de LR et du pack CS2, sans skin : hors du jeu depuis le 24/12 (aucun objet ne les montrait), lues seulement ici
BASE_GEO = MOD / "outils" / "melee_base" / "geo"
BASE_TEX = MOD / "outils" / "melee_base" / "uv"
FACES = ("north", "south", "east", "west", "up", "down")
# repères des mains (jamais dessinés) : leur morceau de texture chevauchait celui de l'arme
REPERES = ("lefthand_pos", "righthand_pos")
# plus petit côté d'un morceau de texture (unités du modèle) : la carte des couteaux fait 1024 texels, il en faut au
# moins 6 par côté de face pour que le filtrage ne mélange pas les faces voisines
MIN_UV = 0.75


def dims(face, size):
    x, y, z = size
    return {"north": (x, y), "south": (x, y), "east": (z, y), "west": (z, y), "up": (x, z), "down": (x, z)}[face]


class Etageres:
    """Rangement des morceaux de texture en étagères, dans un rectangle (unités du modèle)."""

    def __init__(self, x0, y0, largeur, hauteur):
        self.x0, self.y0, self.l, self.h = x0, y0, largeur, hauteur
        self.x, self.y, self.ligne = 0.0, 0.0, 0.0

    def place(self, w, h):
        w, h = math.ceil(w * 4) / 4 + 0.25, math.ceil(h * 4) / 4 + 0.25   # bords de 1/4 d'unité entre morceaux
        if self.x + w > self.l:
            self.x, self.y, self.ligne = 0.0, self.y + self.ligne, 0.0
        if self.y + h > self.h:
            sys.exit("[skins_melee] plus de place dans la texture")
        u, v = self.x0 + self.x, self.y0 + self.y
        self.x += w
        self.ligne = max(self.ligne, h)
        return u, v


def ranger_reperes(g, rang):
    """Les cubes des repères des mains partagent un petit morceau de texture à eux, hors de celui de l'arme."""
    u, v = rang.place(1, 1)
    for b in g["bones"]:
        if b["name"] in REPERES:
            for c in b.get("cubes", []):
                c["uv"] = {f: {"uv": [u, v], "uv_size": [1, 1]} for f in FACES}


def desmoulins():
    src = json.loads((BASE_GEO / "polaris_geo.json").read_text(encoding="utf-8"))
    g = src["minecraft:geometry"][0]
    tw, th = g["description"]["texture_width"], g["description"]["texture_height"]
    g["description"]["identifier"] = "geometry.polaris_lore"
    g["description"]["texture_width"] = tw * 2
    rang = Etageres(tw, 0, tw, th)
    n = 0
    for b in g["bones"]:
        if b["name"] != "blade2":
            continue
        for c in b.get("cubes", []):
            uv = {}
            for f in FACES:
                a, bb = dims(f, c["size"])
                if a < 1e-4 or bb < 1e-4:
                    continue   # face sans épaisseur : jamais dessinée
                w, h = max(a, MIN_UV), max(bb, MIN_UV)
                u, v = rang.place(w, h)
                uv[f] = {"uv": [u, v], "uv_size": [w, h]}
                n += 1
            c["uv"] = uv
    ranger_reperes(g, rang)
    (GEO / "polaris_lore_geo.json").write_text(json.dumps(src, separators=(",", ":")), encoding="utf-8")
    img = Image.open(BASE_TEX / "polaris_uv.png").convert("RGBA")
    px = img.width // tw
    out = Image.new("RGBA", (img.width * 2, img.height), (150, 154, 160, 255))   # acier : moitié des faces de la lame
    out.paste(img, (0, 0))
    out.save(TEX / "polaris_lore_uv.png")
    print("[skins_melee] Desmoulins : %d faces de lame avec leur morceau de texture (%d px par unité)" % (n, px))


# batte : (bas, haut, apothème) des tronçons, en unités du modèle, d'après le modèle de LR ; manche = pommeau + poignée
POMMEAU = (2.72, 3.72, 0.758)
POIGNEE = (3.72, 11.74, 0.541)
EVASEMENT = (11.74, 23.72, 0.541, 0.866, 12)
TONNEAU = (23.72, 32.9, 0.866)
BOUT = [(32.9, 33.35, 0.76), (33.35, 33.7, 0.52)]
# 12 côtés et morceaux de texture 4 fois plus grands que la face (chapeaux 2), texture de 128 unités (32 points de la
# carte par unité du modèle au lieu de 16). Évasement en vrai cône : chaque côté est une face inclinée (pavé tourné
# autour de x dans un os tourné autour de l'axe de la batte), sans aucune marche. Avec des tronçons droits, chaque
# marche avait un petit dessous dans l'ombre : une fine ligne noire tous les tronçons (essais en jeu du 19/10).
COTES = 12
ECHELLE = 4.0
ECHELLE_CHAPEAU = 2.0
# épaisseur des pavés du cône (seule leur face extérieure est dessinée)
EPAISSEUR = 0.01
# sens de l'inclinaison des faces du cône (repère de Blockbench : le haut de chaque face s'écarte de l'axe)
ANGLE_SIGNE = 1


def troncons():
    """Tronçons droits (prismes) : (os, bas, haut, apothème)."""
    t = [("manche",) + POMMEAU, ("manche",) + POIGNEE]
    t.append(("weapon",) + TONNEAU)
    t += [("weapon",) + b for b in BOUT]
    return t


def batte():
    src = json.loads((BASE_GEO / "baseball_bat_geo.json").read_text(encoding="utf-8"))
    g = src["minecraft:geometry"][0]
    g["description"]["identifier"] = "geometry.baseball_bat_skin"
    tw = th = 128
    g["description"]["texture_width"], g["description"]["texture_height"] = tw, th
    rang = Etageres(0, 0, tw, th)
    weapon = next(b for b in g["bones"] if b["name"] == "weapon")
    tan = math.tan(math.pi / COTES)
    t = troncons()
    # rayon du voisin du dessous / du dessus (le cône raccorde la poignée au tonneau sans marche)
    y0, y1, a0, a1, n = EVASEMENT
    rayons = {}
    for i, (_, yb, yh, a) in enumerate(t):
        dessous = [x for x in t if abs(x[2] - yb) < 1e-6] or ([(0, 0, 0, a1)] if abs(yb - y1) < 1e-6 else [])
        dessus = [x for x in t if abs(x[1] - yh) < 1e-6] or ([(0, 0, 0, a0)] if abs(yh - y0) < 1e-6 else [])
        rayons[i] = (dessous[0][3] if dessous else None, dessus[0][3] if dessus else None)
    cubes = {"weapon": [], "manche": []}
    for i, (os_, yb, yh, a) in enumerate(t):
        s = 2 * a * tan   # polygone régulier : côté = 2 x apothème x tan(pi / côtés)
        h = yh - yb
        # chapeaux : seulement là où ce tronçon dépasse son voisin (sinon caché dedans)
        bas = rayons[i][0] is None or rayons[i][0] < a - 1e-6
        haut = rayons[i][1] is None or rayons[i][1] < a - 1e-6
        for rot in range(0, 180, 360 // COTES):
            rot = rot if rot <= 90 else rot - 180
            uv = {}
            for f in ("north", "south"):
                w, hh = max(s * ECHELLE, MIN_UV), max(h * ECHELLE, MIN_UV)
                u, v = rang.place(w, hh)
                uv[f] = {"uv": [u, v], "uv_size": [w, hh]}
            for f, garde in (("down", bas), ("up", haut)):
                if garde:
                    w, hh = max(s * ECHELLE_CHAPEAU, MIN_UV), max(2 * a * ECHELLE_CHAPEAU, MIN_UV)
                    u, v = rang.place(w, hh)
                    uv[f] = {"uv": [u, v], "uv_size": [w, hh]}
            c = {"origin": [-s / 2, yb, -a], "size": [s, h, 2 * a], "uv": uv}
            if rot:
                c["pivot"] = [0, yb, 0]
                c["rotation"] = [0, rot, 0]
            cubes[os_].append(c)
    weapon["cubes"] = cubes["weapon"]
    i = g["bones"].index(weapon)
    g["bones"].insert(i + 1, {"name": "manche", "parent": "weapon", "pivot": weapon["pivot"], "cubes": cubes["manche"]})
    # cône de l'évasement : un os par côté, tourné autour de l'axe ; dedans, n pavés inclinés autour de x (pivot au milieu
    # de leur face), chacun aussi large que le haut de son morceau de cône (pas de fente entre deux côtés)
    pente = (a1 - a0) / (y1 - y0)
    angle = math.degrees(math.atan(pente))
    for k in range(COTES):
        rot = k * 360 / COTES
        cubes_k = []
        for j in range(n):
            yb, yh = y0 + (y1 - y0) * j / n, y0 + (y1 - y0) * (j + 1) / n
            ym = (yb + yh) / 2
            am = a0 + pente * (ym - y0)
            w = 2 * (a0 + pente * (yh - y0)) * tan
            longueur = (yh - yb) / math.cos(math.atan(pente))
            uw, uh = max(w * ECHELLE, MIN_UV), max(longueur * ECHELLE, MIN_UV)
            u, v = rang.place(uw, uh)
            cubes_k.append({"origin": [-w / 2, ym - longueur / 2, -am], "size": [w, longueur, EPAISSEUR],
                            "pivot": [0, ym, -am], "rotation": [ANGLE_SIGNE * angle, 0, 0],
                            "uv": {"north": {"uv": [u, v], "uv_size": [uw, uh]}}})
        os_k = {"name": "evasement_%d" % k, "parent": "weapon", "pivot": [0, y0, 0], "cubes": cubes_k}
        if rot:
            os_k["rotation"] = [0, rot if rot <= 180 else rot - 360, 0]
        g["bones"].insert(i + 2 + k, os_k)
    ranger_reperes(g, rang)
    (GEO / "baseball_bat_skin_geo.json").write_text(json.dumps(src, separators=(",", ":")), encoding="utf-8")
    # texture de secours (si le shader ne marche pas) : manche noir, reste acier bleuté
    px = 4
    # toute la texture opaque : un point transparent est jeté au rendu (trou dans la batte au bord d'une face)
    img = Image.new("RGBA", (tw * px, th * px), (70, 96, 160, 255))
    from PIL import ImageDraw
    d = ImageDraw.Draw(img)
    for b in g["bones"]:
        if b["name"] not in ("weapon", "manche"):
            continue
        if b["name"] != "manche":
            continue
        col = (24, 25, 28, 255)
        for c in b["cubes"]:
            for f in c["uv"].values():
                u, v = f["uv"]
                w, h = f["uv_size"]
                d.rectangle([u * px - 1, v * px - 1, (u + w) * px, (v + h) * px], fill=col)
    img.save(TEX / "baseball_bat_skin_uv.png")
    print("[skins_melee] batte : %d tronçons droits, cône de %d x %d faces" % (len(t), COTES, EVASEMENT[4]))


# armes de LR et marteau : copie propre du modèle (modèle d'origine, texture d'origine, os à garder tels quels, nouveaux noms
# d'os). Les os gardés (effet de coup du marteau) gardent leurs coordonnées de texture : la texture d'origine est recopiée
# dans le quart en haut à gauche d'une texture deux fois plus grande.
PROPRES = [
    ("silencefd", (), {}),
    ("treasure_kn", (), {}),
    ("quenching", (), {}),
    ("executor", (), {}),
    ("mercy", (), {}),
    ("thieve_sea", (), {}),
    # couteaux du pack CS2 (21/10, rendus validés) : pièces découpées en os à elles (voir DECOUPES), rôles dans KnifeType
    ("cs2_skeleton", (), {}),
    ("cs2_push", (), {}),
    # Stiletto : plaquettes et cadre gardent la texture d'origine (bois et métal), seuls les embouts violets prennent le skin
    ("cs2_stiletto", ("a", "a2"), {}),
]


def _skeleton(nom_os, c, img, k):
    """Skeleton : la lame, la corde enroulée et la boucle du pommeau sont dans le même os (bone2) ; coupe le long de
    l'axe (z, pointe vers -z) : lame jusqu'à l'anneau, corde, puis boucle du pommeau."""
    if nom_os != "bone2":
        return None
    z = c["origin"][2] + c["size"][2] / 2
    return None if z < 0.62 else ("corde" if z < 6.1 else "pommeau")


# Push : petits morceaux du manche posés le long du dos de la lame, côté pointe (même rang dans push_r et push_l) ; ils
# prennent le skin comme la lame (sinon 3-4 points gris en haut de la lame)
DOS_PUSH = {73, 74, 75, 77, 78}


def _push(nom_os, c, img, k, _rangs={}):
    if nom_os not in ("push_r", "push_l"):
        return None
    return ("dos_r" if nom_os == "push_r" else "dos_l") if c.get("_rang") in DOS_PUSH else None


def _stiletto(nom_os, c, img, k):
    """Stiletto : embouts et garde violets (couleur moyenne des faces du cube, d'après la texture d'origine)."""
    if nom_os not in ("a", "a2") or not isinstance(c.get("uv"), dict):
        return None
    r = gg = b = n = 0
    for f in c["uv"].values():
        u, v = f["uv"]
        su, sv = f["uv_size"]
        x0, x1 = sorted((u * k, (u + su) * k))
        y0, y1 = sorted((v * k, (v + sv) * k))
        box = (int(x0), int(y0), max(int(x0) + 1, int(math.ceil(x1))), max(int(y0) + 1, int(math.ceil(y1))))
        for px in img.crop(box).convert("RGBA").getdata():
            if px[3] < 26:
                continue
            r, gg, b, n = r + px[0], gg + px[1], b + px[2], n + 1
    if not n:
        return None
    r, gg, b = r / n, gg / n, b / n
    return "embouts" if b > r + 40 and b > gg + 40 else None


DECOUPES = {"cs2_skeleton": _skeleton, "cs2_push": _push, "cs2_stiletto": _stiletto}


def decouper(g, regle, img, k):
    """Range des cubes dans de nouveaux os enfants (même pivot, sans rotation : la géométrie et les animations ne bougent
    pas), pour donner à ces pièces un rôle à elles dans KnifeType."""
    nouveaux = {}
    for b in list(g["bones"]):
        garde = []
        for i, c in enumerate(b.get("cubes", []) or []):
            c["_rang"] = i
            cible = regle(b["name"], c, img, k)
            c.pop("_rang")
            if cible is None:
                garde.append(c)
                continue
            if cible not in nouveaux:
                nouveaux[cible] = {"name": cible, "parent": b["name"], "pivot": b.get("pivot", [0, 0, 0]), "cubes": []}
                g["bones"].insert(g["bones"].index(b) + 1, nouveaux[cible])
            nouveaux[cible]["cubes"].append(c)
        if b.get("cubes") is not None:
            b["cubes"] = garde
# texels de la carte des couteaux (1024 de côté) au moins par côté de face
TEXELS_MIN = 6.0


def faces_a_ranger(g, garder):
    """(cube, face, largeur, hauteur) de chaque face dessinée hors des os gardés."""
    out = []
    for b in g["bones"]:
        if b["name"] in garder:
            continue
        for c in b.get("cubes", []) or []:
            uv = c.get("uv")
            for f in FACES:
                # faces absentes du modèle d'origine (coordonnées par face sans cette face) : jamais dessinées
                if isinstance(uv, dict) and f not in uv:
                    continue
                a, bb = dims(f, c["size"])
                if a < 1e-4 or bb < 1e-4:
                    continue
                out.append((c, f, a, bb))
    return out


def ranger(faces, U, reserve, echelle, m):
    """Range les faces (taille x echelle, au moins m) en étagères dans un carré de U unités, hors du coin réservé
    (reserve x reserve en haut à gauche). Rend [(u, v, w, h)] ou None si ça ne tient pas."""
    pad = m * 0.25
    x = y = ligne = 0.0
    res = []
    for c, f, a, bb in sorted(faces, key=lambda t: -max(t[3] * echelle, m)):
        w, h = max(a * echelle, m), max(bb * echelle, m)
        x0 = reserve if y < reserve else 0.0
        if x < x0:
            x = x0
        if x + w + pad > U:
            y += ligne
            x, ligne = (reserve if y < reserve else 0.0), 0.0
        if y + h + pad > U:
            return None
        res.append((c, f, x, y, w, h))
        x += w + pad
        ligne = max(ligne, h + pad)
    return res


# agrandissement de pièces d'un modèle (21/10, demande du propriétaire : doubles dagues du Push trop petites) : chaque
# os listé et toute sa descendance grandissent autour du milieu de la poignée en T (là où le poing la tient ; moyenne des
# centres des cubes de l'os hors de la lame, relevée sur cs2_push_geo.json)
AGRANDIR = {"cs2_push": {"push_r": (1.35, (1.37, 7.59, 1.74)), "push_l": (1.35, (1.37, 10.09, -5.74))}}


def agrandir(g, os_echelles):
    enfants = {}
    for b in g["bones"]:
        enfants.setdefault(b.get("parent"), []).append(b)
    par_nom = {b["name"]: b for b in g["bones"]}

    def autour(p, P, e):
        return [round(P[i] + e * (p[i] - P[i]), 5) for i in range(3)]

    for nom_os, (e, P) in os_echelles.items():
        pile = [par_nom[nom_os]]
        while pile:
            b = pile.pop()
            b["pivot"] = autour(b["pivot"], P, e)
            for c in b.get("cubes", []):
                c["origin"] = autour(c["origin"], P, e)
                c["size"] = [round(v * e, 5) for v in c["size"]]
                if "pivot" in c:
                    c["pivot"] = autour(c["pivot"], P, e)
                if "inflate" in c:
                    c["inflate"] = round(c["inflate"] * e, 5)
            pile.extend(enfants.get(b["name"], []))


def propre(nom, garder, renommer):
    src = json.loads((BASE_GEO / (nom + "_geo.json")).read_text(encoding="utf-8"))
    g = src["minecraft:geometry"][0]
    tw, th = g["description"]["texture_width"], g["description"]["texture_height"]
    g["description"]["identifier"] = "geometry.%s_skin" % nom
    for b in g["bones"]:
        for k in ("name", "parent"):
            if b.get(k) in renommer:
                b[k] = renommer[b[k]]
    # repères de caméra et de pose (view, camera, positioning et leurs enfants) : jamais dessinés ; le cube d'« idle_view »
    # du Skeleton prenait sinon une place de texture et le skin s'y peignait (cube flottant devant le couteau, 21/10)
    parents = {b["name"]: b.get("parent") for b in g["bones"]}

    def repere(n):
        while n is not None:
            if n in ("view", "camera", "positioning"):
                return True
            n = parents.get(n)
        return False
    for b in g["bones"]:
        if repere(b["name"]) and b.get("cubes"):
            b["cubes"] = []
    if nom in DECOUPES:
        img0 = Image.open(BASE_TEX / (nom + "_uv.png")).convert("RGBA")
        decouper(g, DECOUPES[nom], img0, img0.width / tw)
    if nom in AGRANDIR:
        agrandir(g, AGRANDIR[nom])
    faces = faces_a_ranger(g, garder)
    # texture carrée ; avec des os gardés, la texture d'origine occupe le quart en haut à gauche
    reserve = float(max(tw, th)) if garder else 0.0
    U = 2.0 * reserve if garder else float(max(tw, th))
    m = TEXELS_MIN * U / 1024.0
    # plus grande échelle qui tient (les faces gardent leurs proportions)
    lo, hi = 0.0, 64.0
    for _ in range(40):
        mid = (lo + hi) / 2
        if ranger(faces, U, reserve, mid, m) is None:
            hi = mid
        else:
            lo = mid
    places = ranger(faces, U, reserve, lo, m)
    if places is None:
        sys.exit("[skins_melee] %s : les faces ne tiennent pas dans la texture" % nom)
    img = Image.open(BASE_TEX / (nom + "_uv.png")).convert("RGBA")
    k = img.width / tw
    out = Image.new("RGBA", (int(U * k), int(U * k)), (150, 154, 160, 255))   # acier : toutes les faces rangées
    if garder:
        out.paste(img, (0, 0))
    apx = img.split()[3].load()
    opx = out.load()
    anciens = {id(c): dict(c["uv"]) for c, *_ in places}
    for c in {id(c): c for c, *_ in places}.values():
        c["uv"] = {}
    # points dont le centre est dans une face (jamais rendus transparents à cause d'une face voisine)
    pleins = set()
    trous = set()
    for c, f, u, v, w, h in places:
        # même sens de lecture que l'ancien morceau de texture (tailles négatives = retourné) et même transparence :
        # le jeu ne dessine pas les points transparents (découpes de la lame, faces invisibles)
        old = anciens[id(c)][f]
        ou, ov = old["uv"]
        su, sv = old["uv_size"]
        nu, nsu = (u, w) if su >= 0 else (u + w, -w)
        nv, nsv = (v, h) if sv >= 0 else (v + h, -h)
        c["uv"][f] = {"uv": [round(nu, 4), round(nv, 4)], "uv_size": [round(nsu, 4), round(nsv, 4)]}
        x0, x1 = sorted((ou * k, (ou + su) * k))
        y0, y1 = sorted((ov * k, (ov + sv) * k))
        # chaque point de la nouvelle face, bord compris (point à cheval sur le bord : lu au bord de la face), lit l'ancien
        # point au même endroit relatif de la face ; transparent là où l'ancienne texture l'était. Avant (2.28.2), les
        # points du bord restaient pleins : le jeu les lit au bord d'une face découpée, d'où un liseré carré autour des
        # lames du Credo et du Bourreau
        nx0, nx1, ny0, ny1 = u * k, (u + w) * k, v * k, (v + h) * k
        for py in range(int(math.floor(ny0)), int(math.ceil(ny1))):
            ty = min(max((py + 0.5 - ny0) / (ny1 - ny0), 0.0), 0.999999)
            oy = min(img.height - 1, max(0, int(math.floor(y0 + ty * (y1 - y0)))))
            dedans_y = ny0 < py + 0.5 < ny1
            for px_ in range(int(math.floor(nx0)), int(math.ceil(nx1))):
                tx = min(max((px_ + 0.5 - nx0) / (nx1 - nx0), 0.0), 0.999999)
                ox = min(img.width - 1, max(0, int(math.floor(x0 + tx * (x1 - x0)))))
                dedans = dedans_y and nx0 < px_ + 0.5 < nx1
                if apx[ox, oy] < 26:
                    trous.add((px_, py))
                elif dedans:
                    pleins.add((px_, py))
    for p in trous - pleins:
        opx[p] = (0, 0, 0, 0)
    g["description"]["texture_width"] = g["description"]["texture_height"] = int(U)
    (GEO / (nom + "_skin_geo.json")).write_text(json.dumps(src, separators=(",", ":")), encoding="utf-8")
    out.save(TEX / (nom + "_skin_uv.png"))
    print("[skins_melee] %s : %d faces rangées (échelle %.2f, %d texels au moins)" % (nom, len(places), lo, TEXELS_MIN))


if __name__ == "__main__":
    desmoulins()
    batte()
    for nom, garder, renommer in PROPRES:
        propre(nom, set(garder), renommer)
