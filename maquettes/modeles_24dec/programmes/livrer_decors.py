"""Livraison des décors de la carte (heraliz_decors) : modèles OBJ ou JSON, texture cuite, planche avant / après, compte des faces sur la carte."""
import json
import math

import livrer as lv
from livrer import *  # noqa: F401,F403
import ecrire_obj
from facettes import MonteF

NS = "heraliz_decors"
A_DECORS = DEPOT / "modules/monde/src/client/resources/assets/heraliz_decors"


def vieux_json(n):
    return json.loads((A_DECORS / f"models/block/{n}.json").read_text(encoding="utf-8-sig"))


def ecrire_obj_bloc(nom, pts, mm, tex, mtl, rendu="minecraft:solid", ombre=False, garder=("display", "gui_light")):
    """pts : {nom: (points, lumineux)}"""
    D = ASSETS / NS / "models/block"
    D.mkdir(parents=True, exist_ok=True)
    liste = sorted(((n, p, l) for n, (p, l) in pts.items()), key=lambda t: t[2])
    (D / f"{nom}.obj").write_text(ecrire_obj.texte_obj(liste, mm.uv, mm.image.size, mtl), encoding="utf-8", newline="\n")
    (D / mtl).write_text(ecrire_obj.texte_mtl(tex), encoding="utf-8", newline="\n")
    v = vieux_json(nom)
    d = ecrire_obj.json_obj(f"{NS}:models/block/{nom}.obj", tex, rendu, ombre)
    for k in garder:
        if k in v:
            d[k] = v[k]
    monter.ecrire_json(D / f"{nom}.json", d)
    print(f"[livrer] {NS}:{nom} : {len(L.modele(f'{NS}:block/{nom}'))} faces avant, {len(liste)} après")
    return len(liste)


def salle(haut=16, sol=-48, r=80, plafond="minecraft:block/spruce_planks", mur="minecraft:block/stripped_spruce_log"):
    """Plafond bas et murs sombres pour montrer une lampe."""
    m = Maille()
    tp, tm = L.R.image(plafond), L.R.image(mur)
    for x in range(-r, r, 16):
        for z in range(-r, r, 16):
            m.face([(x, haut, z + 16), (x, haut, z), (x + 16, haut, z), (x + 16, haut, z + 16)], [(0, 1), (0, 0), (1, 0), (1, 1)], tp, 0.62)
            m.face([(x, sol, z), (x, sol, z + 16), (x + 16, sol, z + 16), (x + 16, sol, z)], [(0, 0), (0, 1), (1, 1), (1, 0)], tp, 0.75)
    for x in range(-r, r, 16):
        for y in range(sol, haut, 16):
            m.face([(x, y + 16, -r), (x, y, -r), (x + 16, y, -r), (x + 16, y + 16, -r)], [(0, 0), (0, 1), (1, 1), (1, 0)], tm, 0.55)
            m.face([(-r, y + 16, x + 16), (-r, y, x + 16), (-r, y, x), (-r, y + 16, x)], [(0, 0), (0, 1), (1, 1), (1, 0)], tm, 0.5)
            m.face([(r, y + 16, x), (r, y, x), (r, y, x + 16), (r, y + 16, x + 16)], [(0, 0), (0, 1), (1, 1), (1, 0)], tm, 0.5)
    return m


def lampe_suspendue():
    import decors
    ob = catalogue.faire("lampe_suspendue")
    mm = MonteF(ob)
    tex = f"{NS}:block/lampe_suspendue"
    ecrire_image(mm.image, NS, "textures/block/lampe_suspendue.png")
    print(f"[livrer] densité {mm.D}, texture {mm.image.size} remplie {mm.remplissage:.0%}")
    for t in decors.TAILLES:
        ecrire_obj_bloc(f"lampe_suspendue_{t}", decors.lampe_points(t), mm, tex, "lampe_suspendue.mtl")
    P = Lecteur([ASSETS])
    T = (790, 520)
    S = salle()

    def trio(Lx):
        o = Maille()
        for i, t in enumerate(("petit", "moyen", "grand")):
            o.ajouter(Lx.modele(f"{NS}:block/lampe_suspendue_{t}"), None, ((i - 1) * 26 - 8, 0, -8))
        return o

    def une(Lx, t="moyen"):
        o = Maille()
        o.ajouter(Lx.modele(f"{NS}:block/lampe_suspendue_{t}"), None, (-8, 0, -8))
        return o
    V = [("les trois tailles, vues d'en dessous", *(vue([S, trio(q)], (0, -22, 52), (0, 5, 0), T, 60, 3) for q in (L, P))),
         ("de près", *(vue([S, une(q)], (-9, -4, 24), (0, 7.6, 0), T, 40, 3) for q in (L, P))),
         ("à hauteur d'œil, depuis un étage", *(vue([S, une(q, "grand")], (14, 12, 34), (0, 8, 0), T, 40, 3) for q in (L, P)))]
    planche_ab("lampe_suspendue.jpg", "Lampe suspendue", "462, 590 et 718 faces avant ; 68 après, pour les trois tailles", V, T)


OBJETS = {"lampe_suspendue": lampe_suspendue}


# ------------------------------------------------------------------------------------------- éléments JSON à partir de facettes
def uv16(mm, nom, a=0.0, b=1.0, c=0.0, d=1.0):
    """[u0, v0, u1, v1] sur 16 de la facette « nom » ; a..b : part de la largeur, c..d : part de la hauteur (depuis le haut)."""
    W, H = mm.image.size
    q = mm.uv[nom]
    x0, y0, x1, y1 = q[0][0], q[0][1], q[2][0], q[2][1]
    return [round(v, 4) for v in ((x0 + (x1 - x0) * a) / W * 16, (y0 + (y1 - y0) * c) / H * 16, (x0 + (x1 - x0) * b) / W * 16, (y0 + (y1 - y0) * d) / H * 16)]


def element(a, b, faces, rot=None, ombre=None):
    """faces : {côté: uv}"""
    e = {"from": [round(v, 4) for v in a], "to": [round(v, 4) for v in b]}
    if rot:
        e["rotation"] = rot
    if ombre is not None:
        e["shade"] = ombre
    e["faces"] = {f: {"uv": uv, "texture": "#0"} for f, uv in faces.items()}
    return e


def ecrire_json_bloc(nom, els, tex, rendu="minecraft:cutout", garder=("display", "gui_light", "ambientocclusion")):
    n, faces = monter.controler(els, nom)
    if n:
        raise SystemExit(f"{nom} : {n} faces confondues")
    v = vieux_json(nom)
    d = {"credit": CREDIT, "render_type": rendu, "textures": {"0": tex, "particle": tex}, "elements": els}
    for k in garder:
        if k in v:
            d[k] = v[k]
    monter.ecrire_json(ASSETS / NS / f"models/block/{nom}.json", d)
    print(f"[livrer] {NS}:{nom} : {len(L.modele(f'{NS}:block/{nom}'))} faces avant, {faces} après")
    return faces


def garde_corps():
    ob = catalogue.faire("garde_corps_sombre")                                   # version retenue ; la bleu-vert est dans variantes/
    mm = MonteF(ob)
    tex = f"{NS}:block/garde_corps"
    ecrire_image(mm.image, NS, "textures/block/garde_corps.png")
    u = lambda n, *k: uv16(mm, n, *k)
    els = [element((0, 0, 0), (16, 16, 1), {"north": u("avant"), "south": u("arriere")}),
           element((0, 15, 0), (16, 16, 1), {"up": u("main_h"), "down": u("main_b")}),
           element((0, 12, 0.1), (16, 12.8333, 0.9), {"up": u("lisse_h"), "down": u("lisse_b")}),
           element((0, 5, 0.1), (16, 6, 0.9), {"up": u("basse_h"), "down": u("basse_b")}),
           element((0, 0, 0.1), (0.6667, 15, 0.9), {"east": u("poteau"), "west": u("poteau")}),
           element((15.3333, 0, 0.1), (16, 15, 0.9), {"east": u("poteau"), "west": u("poteau")})]
    ecrire_json_bloc("garde_corps", els, tex)
    P = Lecteur([ASSETS])
    T = (790, 520)
    fond = decor(-64, 80, -64, 80, sol="minecraft:block/smooth_stone")

    def balcon(Lx):
        """Trois côtés d'un balcon de 4 blocs sur 2."""
        m = Lx.modele(f"{NS}:block/garde_corps")
        o = Maille()

        def cote(bx, bz, y):
            c = Maille()
            c.ajouter(m, None, (-8, 0, -8))
            o.ajouter(c, rot("y", -y), (bx * 16 + 8, 0, bz * 16 + 8))
        for x in range(4):
            cote(x - 1, 0, 0)
        for z in range(2):
            cote(-1, z, 270)
            cote(2, z, 90)
        return o
    V = [("un balcon", *(vue([fond, balcon(q)], (-34, 30, -46), (17, 7, 10), T, 42, 3) for q in (L, P))),
         ("de près", *(vue([fond, balcon(q)], (10, 17, -22), (17, 9, 2), T, 48, 3) for q in (L, P))),
         ("à 15 blocs, pixels de l'écran agrandis 3 fois", *(de_loin([fond, balcon(q)], -14.5, 16) for q in (L, P)))]
    planche_ab("garde_corps.jpg", "Garde-corps", "30 faces par côté avant, 12 après", V, T)


def grillage():
    ob = catalogue.faire("grillage")
    mm = MonteF(ob)
    tex = f"{NS}:block/grillage"
    ecrire_image(mm.image, NS, "textures/block/grillage.png")
    u = lambda n, *k: uv16(mm, n, *k)
    m = lambda q: [q[2], q[1], q[0], q[3]]                                     # même dessin vu de l'autre côté
    D0 = 8 - 8 * math.sqrt(2)
    R = {"origin": [8, 8, 8], "axis": "y", "angle": -45}
    # la planche porte quatre losanges de large : trois pour une demi-branche droite, quatre pour une demi-diagonale
    for n, z0, part, rt in (("grillage_bras", 0.0, 0.75, None), ("grillage_bras_diag", D0, 1.0, R)):
        a = u("maille", 1 - part, 1)
        ecrire_json_bloc(n, [element((8, 0, z0), (8, 16, 8), {"east": a, "west": m(a)}, rt)], tex)
        b = u("barbele", 1 - part, 1)
        h = n.replace("grillage_", "grillage_haut_")
        els = [element((8, 0, z0), (8, 16, 8), {"east": a, "west": m(a)}, rt)]
        if rt:
            for x in (6.7, 9.3):
                els.append(element((x, 15, z0), (x, 25, 8), {"east": b, "west": m(b)}, rt))
        else:
            for ang in (-22.5, 22.5):
                els.append(element((8, 15, z0), (8, 25, 8), {"east": b, "west": m(b)}, {"origin": [8, 20, 4.0], "axis": "z", "angle": ang}))
        ecrire_json_bloc(h, els, tex)
    q = lambda n: {"north": u(n + "_a"), "south": u(n + "_a"), "east": u(n + "_b"), "west": u(n + "_b"), "up": u("coiffe")}
    ecrire_json_bloc("grillage_poteau", [element((7.25, 0, 7.25), (8.75, 16, 8.75), q("poteau_bas"))], tex)
    ecrire_json_bloc("grillage_haut_poteau", [element((7.25, 0, 7.25), (8.75, 23.6, 8.75), q("poteau_haut"))], tex)
    P = Lecteur([ASSETS])
    T = (790, 520)
    fond = decor(-128, 160, -128, 160, teinte=HERBE)

    def cloture(Lx):
        """Une ligne de 9 blocs sur deux de haut, un angle et une diagonale."""
        o = Maille()
        G = {n: Lx.modele(f"{NS}:block/{n}") for n in ("grillage_poteau", "grillage_bras", "grillage_bras_diag", "grillage_haut_poteau", "grillage_haut_bras", "grillage_haut_bras_diag")}

        def pose(bx, bz, bras, poteau):
            for y, p in ((0, "grillage"), (16, "grillage_haut")):
                if poteau:
                    o.ajouter(G[p + "_poteau"], None, (bx * 16, y, bz * 16))
                for nb, ang in bras:
                    c = Maille()
                    c.ajouter(G[f"{p}_{nb}"], None, (-8, 0, -8))
                    o.ajouter(c, rot("y", -ang), (bx * 16 + 8, y, bz * 16 + 8))
        E, W, SW, NE = ("bras", 90), ("bras", 270), ("bras_diag", 180), ("bras_diag", 0)
        for i in range(-3, 5):
            pose(i, 0, [E, W] if i > -3 else [E, SW], i % 3 == 0 or i in (-3, 4))
        for k in range(1, 4):
            pose(-3 - k, k, [NE, SW], k % 2 == 1)
        return o
    V = [("une clôture", *(vue([fond, cloture(q)], (-4, 24, 74), (0, 19, 0), T, 60, 3) for q in (L, P))),
         ("de près", *(vue([fond, cloture(q)], (10, 26, 30), (6, 24, 0), T, 62, 3) for q in (L, P))),
         ("à 20 blocs, pixels de l'écran agrandis 3 fois", *(de_loin([fond, cloture(q)], 20, 0) for q in (L, P)))]
    planche_ab("grillage.jpg", "Grillages", "poteau 6 et 12 faces avant, 5 après ; panneau haut 10 avant, 6 après", V, T)


def de_loin(mailles, blocs, x=0.0, h=1.62, T=(790, 520), k=3):
    from livrer_suite import de_loin as f
    return f(mailles, blocs, x, h, T, k)


OBJETS.update(garde_corps=garde_corps, grillage=grillage)


def couverture(mm, nom):
    """Part opaque de l'image sous une facette (échantillons dans le quadrilatère)."""
    q = mm.uv[nom]
    H, W = mm.tex.shape[:2]
    s = []
    for a in np.linspace(0.05, 0.95, 9):
        for b in np.linspace(0.05, 0.95, 9):
            p = (1 - a) * ((1 - b) * q[0] + b * q[1]) + a * ((1 - b) * q[3] + b * q[2])
            s.append(mm.tex[min(H - 1, int(p[1])), min(W - 1, int(p[0])), 3])
    return float(np.mean(s))


def points_objet(ob, mm, seuil=0.04):
    """{nom: (points, lumineux)} des facettes à écrire : ni les photos cachées, ni les facettes presque vides."""
    d = {}
    for f in ob.facettes:
        if f.cache or ((f.ajour or f.projete) and couverture(mm, f.nom) < seuil):
            continue
        d[f.nom] = (f.p, f.lumineux)
    return d


def gravats():
    import decors
    ob = catalogue.faire("gravats")
    mm = MonteF(ob)
    tex = f"{NS}:block/gravats_tas"
    ecrire_image(mm.image, NS, "textures/block/gravats_tas.png")
    print(f"[livrer] densité {mm.D}, remplie {mm.remplissage:.0%}")
    ap = {}
    for t in ("petit", "moyen", "grand"):
        pts = decors.tas_points(t)
        uv = {}
        for n, (p, img, _) in pts.items():
            if img:
                uv[n] = mm.uv[img]
            else:                                                              # butte : le même sol, vu du dessus
                s = mm.uv["sol"]
                uv[n] = np.array([s[0] + (s[2] - s[0]) * (q[0] / 16, q[2] / 16) for q in p])
        faux = type("M", (), {"uv": uv, "image": mm.image})()
        ap[t] = ecrire_obj_bloc(f"gravats_{t}", {n: (p, l) for n, (p, _, l) in pts.items()}, faux, tex, "gravats.mtl", "minecraft:cutout_mipped", True)
    P = Lecteur([ASSETS])
    T = (790, 520)
    fond = decor(-96, 112, -96, 112, sol="minecraft:block/smooth_stone")

    def pose(Lx, liste):
        o = Maille()
        for t, bx, bz, r in liste:
            c = Maille()
            c.ajouter(Lx.modele(f"{NS}:block/gravats_{t}"), None, (-8, 0, -8))
            o.ajouter(c, rot("y", r), (bx * 16 + 8, 0, bz * 16 + 8))
        return o
    trois = [("petit", -1.3, 0, 0), ("moyen", 0, 0, 0), ("grand", 1.3, 0, 0)]
    h = lambda i: (i * 2654435761 >> 7) % 97
    tapis = [(("petit", "petit", "moyen", "petit", "grand", "moyen")[h(6 * z + x + 3) % 6], x - 2, z - 2, 90 * (h(7 * z + x) % 4)) for z in range(5) for x in range(6)]
    herbe = decor(-96, 112, -96, 112, teinte=HERBE)
    champ = [("grand", 0, 0, 90), ("moyen", 1, 0, 180), ("petit", 2, 0, 0), ("moyen", -1, 0, 0), ("petit", -1, 1, 270), ("petit", 0, 1, 90), ("moyen", 1, 1, 90), ("petit", 0, -1, 180), ("grand", 1, -1, 0), ("petit", 2, 1, 180), ("petit", -2, 0, 90)]
    V = [("les trois tailles", *(vue([fond, pose(q, trois)], (8, 27, 52), (8, 2, 6), T, 46, 3) for q in (L, P))),
         ("un éboulis, comme sur la carte", *(vue([fond, pose(q, champ)], (-14, 32, 66), (12, 2, 8), T, 46, 3) for q in (L, P))),
         ("tapis de 6 sur 5 blocs, sur l'herbe", *(vue([herbe, pose(q, tapis)], (-34, 58, 112), (8, 0, 14), T, 46, 3) for q in (L, P))),
         ("à 15 blocs, pixels de l'écran agrandis 3 fois", *(de_loin([fond, pose(q, champ)], 15.5, 8) for q in (L, P)))]
    planche_ab("gravats.jpg", "Gravats", f"59, 53 et 71 faces avant ; {ap['petit']}, {ap['moyen']} et {ap['grand']} après", V, T)


OBJETS.update(gravats=gravats)


# =============================================================================================== échelle de raid (crac)
def echelle():
    ob = catalogue.faire("echelle")
    mm = monter.Monte(ob)
    ecrire_image(mm.image, "crac", "textures/block/echelle.png")
    tex = "crac:block/echelle"
    D = {"bas": -16.0, "milieu": 0.0, "haut": 16.0}
    tous, n0, n1 = {}, 0, 0
    for n, dx in D.items():
        els = []
        for e in mm.elements(None, n):
            e = json.loads(json.dumps(e))
            for k in ("from", "to"):
                e[k][0] = round(e[k][0] - dx, 4)
            els.append(e)
        c, f = monter.controler(els, n)
        if c:
            raise SystemExit(f"echelle_{n} : {c} faces confondues")
        tous[n] = els
        n1 += f
        n0 += len(L.modele(f"crac:block/echelle_{n}"))
        monter.ecrire_json(ASSETS / f"crac/models/block/echelle_{n}.json", {"credit": CREDIT, "textures": {"0": tex, "particle": tex}, "elements": els})
    obj = []
    for k, n in enumerate(D):                                                  # objet : les trois parties, moitié taille, comme echelle_modele.py
        for e in tous[n]:
            p = lambda v: [round(v[0] * 0.5 + 4.0, 4), round((v[1] + 16.0 * k - 24.0) * 0.5 + 8.0, 4), round((v[2] - 12.5) * 0.5 + 8.0, 4)]
            obj.append(dict(e, **{"from": p(e["from"]), "to": p(e["to"])}))
    v = json.loads((DEPOT / "modules/bases/src/client/resources/assets/crac/models/item/echelle.json").read_text())
    monter.ecrire_json(ASSETS / "crac/models/item/echelle.json", {"credit": CREDIT, "textures": {"0": tex, "particle": tex}, "elements": obj, "display": v["display"]})
    print(f"[livrer] crac:echelle : {n0} faces avant, {n1} après, densité {mm.D}, texture {mm.image.size}")
    P = Lecteur([ASSETS])
    T = (790, 620)
    fond = decor(-64, 80, -112, 30, teinte=HERBE)

    def scene(Lx):
        o = Maille()
        im = L.R.image("crac:block/building/wood/wall")
        k = 48
        for x in range(-48, 64, 48):
            o.face([(x + k, 48, 14.02), (x + k, 0, 14.02), (x, 0, 14.02), (x, 48, 14.02)], [(0, 0), (0, 1), (1, 1), (1, 0)], im, 0.8)
        for i, n in enumerate(("bas", "milieu", "haut")):
            o.ajouter(Lx.modele(f"crac:block/echelle_{n}"), None, (0, 16 * i, 0))
        return o
    V = [("posée contre un mur de base", *(vue([fond, scene(q)], (-34, 34, -64), (8, 23, 12), T, 46, 3) for q in (L, P))),
         ("de près, en montant", *(vue([fond, scene(q)], (1, 31, -12), (8, 35, 12), T, 60, 3) for q in (L, P)))]
    planche_ab("echelle.jpg", "Échelle de raid", f"{n0} faces avant, {n1} après ; texture 512 → {mm.image.size[0]}", V, T)


OBJETS.update(echelle=echelle)


# =============================================================================================== terminal d'extraction
def terminal():
    import terminal as te
    im = te.planche().convert("RGBA")
    f = ecrire_image(im, "heraliz_extraction", "textures/entity/extraction_terminal.png")
    P = Lecteur([ASSETS])
    D = ICI.parent / "tmp/divers"
    T = (790, 560)
    fond = decor(-48, 64, -48, 64, sol="minecraft:block/spruce_planks")

    def m(Lx, n):
        o = Maille()
        o.ajouter(Lx.lots_java(D / n, "heraliz_extraction", "entity"), None, (0, 0.05, 0))
        return o
    a, b = m(L, "terminal_tenu").boite()
    print("[livrer] terminal", f, im.size, "boîte", a.round(1), b.round(1), len(m(L, "terminal_tenu")), "faces")
    c = (a + b) / 2
    V = [("ouvert", *(vue([fond, m(q, "terminal_tenu")], (c[0] - 13, 25, c[2] + 34), (c[0], c[1] - 1.5, c[2]), T, 38, 3) for q in (L, P))),
         ("le dos et la caisse", *(vue([fond, m(q, "terminal_tenu")], (c[0] + 34, 20, c[2] - 26), (c[0] + 1, c[1] - 2.0, c[2]), T, 38, 3) for q in (L, P))),
         ("fumigène allumé", *(vue([fond, m(q, "terminal_actif")], (c[0] + 25, 24, c[2] + 28), (c[0] + 1, c[1] - 1.0, c[2]), T, 42, 3) for q in (L, P)))]
    planche_ab("terminal.jpg", "Terminal d'extraction", "même géométrie, image quatre fois plus fine, plus aucun texte", V, T)


OBJETS.update(terminal=terminal)


# =============================================================================================== objets à images partagées (lanternes, fûts, jarres, lustre, lits)
def uv_images(mm, pts):
    """{nom: uv} quand une facette emprunte l'image d'une autre ; « image:miroir » : retournée de gauche à droite."""
    uv = {}
    for n, (p, img, _) in pts.items():
        i, _, m = img.partition(":")
        q = mm.uv[i]
        if i == "amas":                                                        # flancs du tas : morceaux différents de la même photo
            a_, b_, c_, d_ = (float(v) for v in m.split(","))
            p4 = np.array(p, float)
            r_ = (1 - np.linalg.norm(p4[3] - p4[0]) / max(1e-6, np.linalg.norm(p4[2] - p4[1]))) / 2          # haut plus étroit que le bas : l'image n'est pas étirée
            r_ = float(np.clip(r_, -0.45, 0.48))
            P_ = lambda s, t: q[0] + (q[3] - q[0]) * np.clip(a_ + (b_ - a_) * s, 0, 1) + (q[1] - q[0]) * np.clip(c_ + (d_ - c_) * t, 0, 1)
            uv[n] = np.array([P_(r_, 0), P_(0, 1), P_(1, 1), P_(1 - r_, 0)])
            continue
        if m:
            q = q[[3, 2, 1, 0]]
        uv[n] = q
    return uv


def ecrire_partage(nom, pts, mm, tex, mtl, rendu, ombre):
    faux = type("M", (), {"uv": uv_images(mm, pts), "image": mm.image})()
    return ecrire_obj_bloc(nom, {n: (p, l) for n, (p, _, l) in pts.items()}, faux, tex, mtl, rendu, ombre)


def poses(Lx, liste):
    """[(modèle, dx, dy, dz, tour)] en pixels -> maille."""
    o = Maille()
    for n, x, y, z, r in liste:
        c = Maille()
        c.ajouter(Lx.modele(f"{NS}:block/{n}"), None, (-8, 0, -8))
        o.ajouter(c, rot("y", r), (x + 8, y, z + 8))
    return o


def mur_de(z=16.0, x0=-64, x1=96, y1=64, tex="minecraft:block/bricks", lum=0.8):
    m = Maille()
    im = L.R.image(tex)
    for x in range(x0, x1, 16):
        for y in range(0, y1, 16):
            m.face([(x + 16, y + 16, z), (x + 16, y, z), (x, y, z), (x, y + 16, z)], [(0, 0), (0, 1), (1, 1), (1, 0)], im, lum)
    return m


def planche_std(nom, titre, sous, scenes, T=(790, 520)):
    """scenes : [(légende, liste de poses, décor, oeil, cible, champ)]"""
    P = Lecteur([ASSETS])
    V = [(leg, *(vue([*deco, poses(q, liste)], o, c, T, ch, 3) for q in (L, P))) for leg, liste, deco, o, c, ch in scenes]
    planche_ab(f"{nom}.jpg", titre, sous, V, T)


def lanternes():
    import decors3 as d3
    SOL = decor(-64, 96, -64, 96, sol="minecraft:block/smooth_stone")
    MUR = mur_de(16.0)
    n = {}
    for sorte, pts in (("lanterne_fer", d3.lanterne_fer_points), ("lanterne_orientale", d3.lanterne_orientale_points)):
        ob = catalogue.faire(sorte)
        mm = MonteF(ob)
        ecrire_image(mm.image, NS, f"textures/block/{sorte}.png")
        for p in ("sol", "mur", "plafond"):
            n[sorte, p] = ecrire_partage(f"{sorte}_{p}", pts(p), mm, f"{NS}:block/{sorte}", f"{sorte}.mtl", "minecraft:cutout", False)
    S = [("lanterne_fer_sol", -20, 0, 0, 20), ("lanterne_orientale_sol", 4, 0, 0, 10), ("lanterne_fer_mur", -20, 22, 0, 0), ("lanterne_orientale_mur", 4, 22, 0, 0)]
    planche_std("lanternes", "Lanternes", "fer : 134 à 146 faces avant, 25 à 33 après ; orientale : 128 à 140 avant, 36 à 46 après",
                [("au sol et au mur", S, (SOL, MUR), (16, 26, -44), (0, 19, 8), 46), ("de près", S, (SOL,), (12, 15, -20), (0, 6.5, 8), 44)])


def fenetres():
    for sorte in ("claustra", "moucharabieh", "moucharabieh_blanc"):
        ob = catalogue.faire("fenetre_" + sorte)
        mm = MonteF(ob)
        tex = f"{NS}:block/fenetre_{sorte}"
        ecrire_image(mm.image, NS, f"textures/block/fenetre_{sorte}.png")
        u = lambda nn, *k: uv16(mm, nn, *k)
        mi = lambda q: [q[2], q[1], q[0], q[3]]
        for p in ("seule", "bas", "milieu", "haut"):
            t, o_ = u("treillis"), u("ombre")
            els = [element((0, 0, 6.5), (16, 16, 6.54), {"north": t, "south": mi(o_)}), element((0, 0, 9.46), (16, 16, 9.5), {"south": mi(t), "north": o_})]
            m, c = u("montant"), u("chant")
            for x in (0, 15):
                els.append(element((x, 0, 6), (x + 1, 16, 10), {"north": m, "south": m, "west": c, "east": c}))
            tr, de = u("traverse"), u("dessus")
            if p in ("seule", "haut"):
                els.append(element((1, 15, 6), (15, 16, 10), {"north": tr, "south": tr, "down": de}))
                els.append(element((0, 15.99, 6), (16, 16, 10), {"up": de}))
            if p in ("seule", "bas"):
                els.append(element((1, 0, 6), (15, 1, 10), {"north": tr, "south": tr, "up": de}))
            ecrire_json_bloc(f"fenetre_{sorte}_{p}", els, tex)
    MU = lambda: []
    li = lambda s, x: [(f"fenetre_{s}_bas", x, 0, 0, 0), (f"fenetre_{s}_milieu", x, 16, 0, 0), (f"fenetre_{s}_haut", x, 32, 0, 0)]
    SOL = decor(-64, 96, -64, 96, sol="minecraft:block/sand")
    S = li("claustra", -22) + li("moucharabieh", 0) + li("moucharabieh_blanc", 22)
    planche_std("fenetres", "Fenêtres ajourées", "pierre 227 à 236 faces avant, 12 à 19 après ; bois 276 à 356 avant, 12 à 19 après",
                [("trois blocs de haut", S, (SOL,), (30, 34, -58), (8, 23, 8), 46), ("de près", S, (SOL,), (-2, 27, -20), (5, 24, 8), 60)])
    del MU


def futs():
    import decors2 as d2
    ob = catalogue.faire("fut")
    mm = MonteF(ob)
    tex = f"{NS}:block/fut_jaune"
    ecrire_image(mm.image, NS, "textures/block/fut_jaune.png")
    tr = rot("y", -60)                                                         # sigles devant et derrière (nord et sud), comme avant ; sur le dessus une fois renversé
    base = {k: [tuple((np.array(p, float) - (8, 0, 8)) @ tr.T + (8, 0, 8)) for p in q] for k, q in d2.fut_points().items()}
    ecrire_partage("fut_radioactif", {k: (q, k, False) for k, q in base.items()}, mm, tex, "fut_jaune.mtl", "minecraft:solid", True)
    P = {}
    a = math.radians(-9)                                                       # renversé : axe le long de z, un peu de travers
    t = lambda x, y, z: (8 + (x - 8) * math.cos(a) + (y - 8.2) * math.sin(a), 6.2 + (z - 8) * 0.97, 5.2 - (y - 8.2) * math.cos(a) + (x - 8) * math.sin(a))
    for k, q in base.items():
        P[k] = ([t(*v) for v in q], k, False)
        if k.startswith("h_"):
            P["b" + k] = ([t(x, 0.0, z) for x, y, z in q][::-1], k, False)
    P["flaque"] = ([(1.2, 0.35, -6), (1.2, 0.35, 5), (14.8, 0.35, 5), (14.8, 0.35, -6)], "flaque", False)
    ecrire_partage("fut_renverse", P, mm, tex, "fut_jaune.mtl", "minecraft:cutout", True)
    SOL = decor(-64, 96, -64, 96, sol="minecraft:block/smooth_stone")
    S = [("fut_radioactif", -16, 0, 6, 25), ("fut_renverse", 6, 0, 4, 20)]
    planche_std("futs", "Fûts jaunes", "debout 110 faces avant, 17 après ; renversé 105 avant, 23 après", [("debout et renversé", S, (SOL,), (12, 24, -42), (2, 6, 6), 42), ("de dos", S, (SOL,), (-22, 22, 46), (0, 6, 4), 42)])


def jarres():
    import decors2 as d2
    ob = catalogue.faire("jarres")
    mm = MonteF(ob)
    tex = f"{NS}:block/jarres"
    ecrire_image(mm.image, NS, "textures/block/jarres.png")
    for t in d2.JARRES:
        ecrire_partage(f"jarre_{t}", {k: (q, k, False) for k, q in d2.jarre_points(t).items()}, mm, tex, "jarres.mtl", "minecraft:solid", True)
    ecrire_partage("petite_jarre", {k: (q, k, False) for k, q in d2.jarre_points(None).items()}, mm, tex, "jarres.mtl", "minecraft:cutout", True)
    SOL = decor(-64, 96, -64, 96, sol="minecraft:block/sand")
    S = [("jarre_grand", -20, 0, 6, 0), ("jarre_moyen", -3, 0, 2, 30), ("jarre_petit", 9, 0, 0, 0), ("petite_jarre", 20, 0, 0, 15)]
    planche_std("jarres", "Jarres", "169 faces avant (les trois tailles), 44 après ; petite jarre 324 avant, 48 après", [("les quatre", S, (SOL,), (12, 24, -40), (8, 6, 6), 42), ("la petite, de près", S, (SOL,), (30, 12, -12), (27, 4, 8), 40)])


def lustre():
    import decors3 as d3
    ob = catalogue.faire("lustre_oriental")
    mm = MonteF(ob)
    ecrire_image(mm.image, NS, "textures/block/lustre_oriental.png")
    n = ecrire_partage("lustre_oriental", d3.lustre_points(), mm, f"{NS}:block/lustre_oriental", "lustre_oriental.mtl", "minecraft:cutout", False)
    S = [("lustre_oriental", -8, 0, -8, 0)]
    planche_std("lustre_oriental", "Lustre oriental", f"604 faces avant, {n} après", [("d'en dessous", S, (salle(),), (6, -26, 40), (0, 6, 0), 44), ("à sa hauteur", S, (salle(),), (18, 10, 36), (0, 7, 0), 40)])


def lit():
    import decors3 as d3
    ob = catalogue.faire("lit_superpose")
    mm = MonteF(ob)
    ecrire_image(mm.image, NS, "textures/block/lit_superpose.png")
    n = [ecrire_partage(f"lit_superpose_{p}", d3.lit_points(p), mm, f"{NS}:block/lit_superpose", "lit_superpose.mtl", "minecraft:cutout", True) for p in ("tete", "pied")]
    SOL = decor(-64, 96, -64, 96, sol="minecraft:block/spruce_planks")
    S = [("lit_superpose_tete", 0, 0, -8, 0), ("lit_superpose_pied", 0, 0, 8, 0)]
    planche_std("lit_superpose", "Lits superposés", f"59 et 80 faces avant, {n[0]} et {n[1]} après", [("le pied", S, (SOL,), (46, 38, 50), (8, 15, 8), 42), ("la tête, de près", S, (SOL,), (34, 26, -26), (8, 16, 4), 52)])


def barricade():
    import decors3 as d3
    ob = catalogue.faire("barricade")
    mm = MonteF(ob)
    ecrire_image(mm.image, NS, "textures/block/barricade.png")
    n = ecrire_partage("barricade", {k: (q, k, False) for k, q in d3.barricade_points().items()}, mm, f"{NS}:block/barricade", "barricade.mtl", "minecraft:solid", True)
    SOL = decor(-64, 96, -64, 96, sol="minecraft:block/smooth_stone")
    S = [("barricade", -8, 0, 0, 0), ("barricade", 8, 0, 0, 0), ("barricade", -8, 16, 0, 0), ("barricade", 8, 16, 0, 0)]
    planche_std("barricade", "Barricade", f"24 faces avant, {n} après", [("fenêtre barricadée", S, (SOL,), (22, 22, -44), (8, 15, 8), 42), ("de dos", S, (SOL,), (-6, 20, 46), (8, 15, 8), 42)])


OBJETS.update(lanternes=lanternes, fenetres=fenetres, futs=futs, jarres=jarres, lustre=lustre, lit=lit, barricade=barricade)


# =============================================================================================== caisse de largage (entité et bloc)
def _tourner(p, axe, piv, deg):
    p = np.array(p, float) - piv
    return p @ rot(axe, deg).T + piv


def _maille_facettes(ob, mm, ouvert=False, cacher=()):
    """Maille à partir des facettes (lumière d'entité), fermée ou grande ouverte comme SupplyCrateRenderer."""
    im = np.asarray(mm.image.convert("RGBA")).copy()
    W, H = mm.image.size
    m = Maille()
    for f in ob.facettes:
        if f.cache or f.os.startswith(tuple(cacher)) or (ouvert and f.os == "straps") or f.os == "emit_strobe":
            continue
        p, n = np.array(f.p, float), np.array(f.normales if f.normales is not None else [f.n] * 4, float)
        if ouvert:
            for os_, axe, piv, deg in (("body/panel_f", "x", (0, 4, -23), -97.9), ("body/panel_l", "z", (-23, 4, 0), 97.9), ("body/panel_r", "z", (23, 4, 0), -97.9), ("body/lid", "x", (0, 33, 23.3), 118)):
                if f.os.startswith(os_):
                    p = _tourner(p, axe, piv, deg)
                    n = n @ rot(axe, deg).T
        m.face(p, mm.uv[f.nom] / (W, H), im, 1.0)
        m.lum[-1] = np.minimum(1, 0.4 + 0.6 * (np.maximum(0, n @ (np.array(mo.L0) * (-1, -1, 1))) + np.maximum(0, n @ (np.array(mo.L1) * (-1, -1, 1))))) if False else np.full(4, 1.0)
        nn = _nrm(p)
        m.lum[-1] = np.full(4, 0.62 + 0.38 * max(0, nn @ np.array((-0.35, 0.80, -0.48))) + 0.10 * max(0, nn @ np.array((0.5, 0.3, 0.8))))
    return m


def _nrm(p):
    n = np.cross(p[1] - p[0], p[2] - p[1])
    if np.linalg.norm(n) < 1e-9:
        n = np.cross(p[2] - p[1], p[3] - p[2])
    return n / max(np.linalg.norm(n), 1e-9)


def caisse():
    import ecrire_frappe
    ob = catalogue.faire("supply_crate")
    mm = MonteF(ob)
    t, n = ecrire_frappe.texte_geo(ob, mm.uv, mm.image.size)
    f = ASSETS / "airstrike/geo/supply_crate.geo"
    f.parent.mkdir(parents=True, exist_ok=True)
    f.write_text(t, encoding="utf-8", newline="\n")
    ecrire_image(mm.image.convert("RGBA"), "airstrike", "textures/entity/supply_crate.png")
    v = lv.actuel("airstrike", "geo/supply_crate.geo")
    lire = lambda q: [l.split()[1:5] for l in q.splitlines() if l.startswith("part ")]
    a, b = {l[0]: [float(x) for x in l[1:]] for l in lire(v.read_text())}, {l[0]: [float(x) for x in l[1:]] for l in lire(t)}
    if set(a) != set(b) or any(abs(x - y) > 1e-3 for k in a for x, y in zip(a[k], b[k])):
        raise SystemExit(f"caisse : pièces ou charnières différentes {set(a) ^ set(b)} {[k for k in a if k in b and a[k] != b[k]]}")
    vieux = lambda cacher=(): L.geo_frappe(v, "airstrike:entity/supply_crate", cacher=("emit_strobe", *cacher))
    print(f"[livrer] caisse de largage : {len(L.geo_frappe(v, 'airstrike:entity/supply_crate'))} faces avant, {n} après, densité {mm.D}, texture {mm.image.size}")
    fond = decor(-160, 176, -160, 176, teinte=HERBE)
    T = (790, 560)
    ferme, ouvert = _maille_facettes(ob, mm), _maille_facettes(ob, mm, True)
    OU = ("straps", "body/panel_f", "body/panel_l", "body/panel_r", "body/lid")
    V = [("fermée", vue([fond, vieux()], (-70, 46, -92), (0, 17, 0), T, 36, 3), vue([fond, ferme], (-70, 46, -92), (0, 17, 0), T, 36, 3)),
         ("de dos", vue([fond, vieux()], (84, 34, 74), (0, 17, 0), T, 36, 3), vue([fond, ferme], (84, 34, 74), (0, 17, 0), T, 36, 3)),
         ("ouverte (avant : panneaux ôtés)", vue([fond, vieux(OU)], (-74, 78, -112), (0, 9, -6), T, 40, 3), vue([fond, ouvert], (-74, 78, -112), (0, 9, -6), T, 40, 3))]
    planche_ab("caisse_largage.jpg", "Caisse de largage", f"690 faces avant, {n} après ; mêmes pièces mobiles, même taille", V, T)


def caisse_bloc():
    import decors4 as d4
    ob = catalogue.faire("supply_crate_bloc")
    mm = MonteF(ob)
    ecrire_image(mm.image, "airstrike", "textures/block/supply_crate.png")
    P = {k: ([(8 + x * d4.SB, y * 0.352, 8 + z * d4.SB) for x, y, z in q], False) for k, q in d4.caisse_bloc_points().items()}
    D = ASSETS / "airstrike/models/block"
    D.mkdir(parents=True, exist_ok=True)
    (D / "supply_crate.obj").write_text(ecrire_obj.texte_obj([(n, p, l) for n, (p, l) in P.items()], mm.uv, mm.image.size, "supply_crate.mtl"), encoding="utf-8", newline="\n")
    (D / "supply_crate.mtl").write_text(ecrire_obj.texte_mtl("airstrike:block/supply_crate"), encoding="utf-8", newline="\n")
    d = ecrire_obj.json_obj("airstrike:models/block/supply_crate.obj", "airstrike:block/supply_crate", "minecraft:cutout_mipped", True)
    d["parent"] = "minecraft:block/block"
    monter.ecrire_json(D / "supply_crate.json", d)
    print("[livrer] airstrike:supply_crate (bloc) : 144 faces avant,", len(P), "après")
    Q = Lecteur([ASSETS])
    fond = decor(-48, 64, -48, 64, teinte=HERBE)
    V = [("le bloc", *(vue([fond, q.modele("airstrike:block/supply_crate")], (-20, 22, -30), (8, 7, 8), (790, 520), 40, 3) for q in (L, Q)))]
    planche_ab("caisse_largage_bloc.jpg", "Caisse de largage (bloc)", f"144 faces avant, {len(P)} après", V, (790, 520))


def rochers():
    import decors4 as d4
    ob = catalogue.faire("rocher")
    mm = MonteF(ob)
    ecrire_image(mm.image, NS, "textures/block/rocher_mousse.png")
    n = {t: ecrire_partage(f"rocher_{t}", d4.rocher_points(t), mm, f"{NS}:block/rocher_mousse", "rocher.mtl", "minecraft:solid", True) for t in d4.ROCHERS}
    SOL = decor(-64, 96, -64, 96, teinte=HERBE)
    S = [("rocher_petit", -26, 0, 4, 0), ("rocher_moyen", -8, 0, 2, 0), ("rocher_grand", 16, 0, 4, 0)]
    planche_std("rochers", "Rochers", "24, 36 et 48 faces avant ; " + ", ".join(str(v) for v in n.values()) + " après", [("les trois tailles", S, (SOL,), (4, 30, -56), (4, 5, 8), 44), ("le grand, de près", S, (SOL,), (48, 24, -18), (24, 7, 12), 44)])


def toilettes():
    import decors4 as d4
    ob = catalogue.faire("toilettes_sales")
    mm = MonteF(ob)
    ecrire_image(mm.image, NS, "textures/block/toilettes_sales.png")
    n = ecrire_partage("toilettes_sales", {k: (q, k, False) for k, q in d4.toilettes_points().items()}, mm, f"{NS}:block/toilettes_sales", "toilettes_sales.mtl", "minecraft:solid", True)
    SOL = decor(-64, 96, -64, 96, sol="minecraft:block/smooth_stone")
    S = [("toilettes_sales", 0, 0, 0, 0)]
    planche_std("toilettes_sales", "Toilettes sales", f"38 faces avant, {n} après", [("de face", S, (SOL,), (26, 28, 40), (8, 9, 7), 40), ("de dessus", S, (SOL,), (-8, 38, 24), (8, 9, 7), 40)])


def lampadaire():
    import decors4 as d4
    ob = catalogue.faire("lampadaire_tombe")
    mm = MonteF(ob)
    ecrire_image(mm.image, NS, "textures/block/lampadaire_tombe.png")
    n = {p: ecrire_partage(f"lampadaire_tombe_{p}", {k: (q, k, False) for k, q in d4.lampadaire_points(p).items()}, mm, f"{NS}:block/lampadaire_tombe", "lampadaire_tombe.mtl", "minecraft:solid", True) for p in ("pied", "fut", "tete")}
    SOL = decor(-64, 96, -96, 96, sol="minecraft:block/smooth_stone")
    S = [("lampadaire_tombe_pied", 0, 0, 24, 0), ("lampadaire_tombe_fut", 0, 0, 8, 0), ("lampadaire_tombe_fut", 0, 0, -8, 0), ("lampadaire_tombe_tete", 0, 0, -24, 0)]
    planche_std("lampadaire_tombe", "Lampadaire tombé", "pied, fût et tête : 78, 72 et 54 faces avant ; " + ", ".join(str(v) for v in n.values()) + " après",
                [("entier", S, (SOL,), (62, 34, 0), (6, 2, 7), 46), ("la tête, de près", S, (SOL,), (-14, 20, -40), (8, 4, -18), 44), ("le pied, de près", S, (SOL,), (-22, 20, 18), (8, 4, 30), 44)])


def ferraille():
    import decors4 as d4
    ob = catalogue.faire("tas_fer")
    mm = MonteF(ob)
    ecrire_image(mm.image, NS, "textures/block/ferraille.png")
    n = {t: ecrire_partage(f"tas_fer_{t}", d4.tas_fer_points(t), mm, f"{NS}:block/ferraille", "tas_fer.mtl", "minecraft:cutout_mipped", True) for t in d4.TAS_F}
    SOL = decor(-64, 96, -64, 96, sol="minecraft:block/smooth_stone")
    S = [("tas_fer_petit", -24, 0, 0, 0), ("tas_fer_moyen", 0, 0, 0, 0), ("tas_fer_grand", 24, 0, 0, 0)]
    planche_std("tas_fer", "Tas de ferraille", "234, 396 et 510 faces avant ; " + ", ".join(str(v) for v in n.values()) + " après", [("les trois tailles", S, (SOL,), (8, 34, -62), (8, 4, 8), 48), ("le grand, de près", S, (SOL,), (54, 26, -20), (32, 6, 8), 44)])


OBJETS.update(caisse=caisse, caisse_bloc=caisse_bloc, rochers=rochers, toilettes=toilettes, lampadaire=lampadaire, ferraille=ferraille)


def garde_corps_sombre():
    """Variante métal sombre rouillé : seule l'image change (même nom, même modèle)."""
    ob = catalogue.faire("garde_corps_sombre")
    mm = MonteF(ob)
    V_ = SORTIE / "variantes/garde_corps_sombre/assets"
    f = V_ / NS / "textures/block/garde_corps.png"
    f.parent.mkdir(parents=True, exist_ok=True)
    mm.image.save(f, optimize=True)
    d = V_ / NS / "models/block/garde_corps.json"
    d.parent.mkdir(parents=True, exist_ok=True)
    d.write_text((ASSETS / NS / "models/block/garde_corps.json").read_text(encoding="utf-8"), encoding="utf-8", newline="\n")
    fond = decor(-64, 80, -64, 80, sol="minecraft:block/smooth_stone")
    T = (790, 520)

    def balcon(Lx):
        m = Lx.modele(f"{NS}:block/garde_corps")
        o = Maille()
        c = Maille()
        c.ajouter(m, None, (-8, 0, -8))
        for bx, bz, y in [(x - 1, 0, 0) for x in range(4)] + [(-1, z, 270) for z in range(2)] + [(2, z, 90) for z in range(2)]:
            o.ajouter(c, rot("y", -y), (bx * 16 + 8, 0, bz * 16 + 8))
        return o
    trois = [("aujourd'hui", L), ("nouveau, métal sombre rouillé", Lecteur([V_])), ("nouveau, bleu-vert", Lecteur([ASSETS]))]
    W, H = 528, 400
    im = Image.new("RGB", (3 * W + 8, 2 * H + 56), FOND)
    d = ImageDraw.Draw(im)
    for i, (n, q) in enumerate(trois):
        b = balcon(q)
        im.paste(vue([fond, b], (-34, 30, -46), (17, 7, 10), (W - 4, H - 4), 46, 3), (i * W + 4, 48))
        im.paste(vue([fond, b], (10, 17, -22), (17, 9, 2), (W - 4, H - 4), 54, 3), (i * W + 4, 48 + H))
        d.text((i * W + 14, 12), n, font=police(22), fill=(236, 236, 236))
    f = SORTIE / "planches/garde_corps_choix.jpg"
    im.save(f, quality=90)
    print("[planche]", f, im.size)


OBJETS.update(garde_corps_sombre=garde_corps_sombre)


# =============================================================================================== icônes d'objets
def _contour(im, coul=(30, 25, 22)):
    """Un point de contour sombre autour de l'objet : lisible sur le fond foncé de l'inventaire, comme les anciennes icônes."""
    a = np.asarray(im.convert("RGBA")).copy()
    p = a[..., 3] > 127
    q = p.copy()
    q[1:] |= p[:-1]
    q[:-1] |= p[1:]
    q[:, 1:] |= p[:, :-1]
    q[:, :-1] |= p[:, 1:]
    a[..., 3] = np.where(q, 255, 0)
    a[q & ~p] = (*coul, 255)
    a[~q] = 0
    return Image.fromarray(a, "RGBA")


def icones():
    import icones as ic
    ob = catalogue.faire("icones")
    mm = MonteF(ob)
    T = np.asarray(mm.image)
    W, H = 150, 176
    n = len(ic.ICONES)
    pl = Image.new("RGB", (8 * W + 16, 2 * (2 * H + 40) + 8), FOND)
    d = ImageDraw.Draw(pl)
    for i, nom in enumerate(ic.ICONES):
        q = mm.uv[nom]
        x, y = int(round(q[0][0])), int(round(q[0][1]))
        im = Image.fromarray(T[y:y + 64, x:x + 64], "RGBA")
        cadre = Image.new("RGBA", (64, 64))
        cadre.paste(im.crop((1, 1, 63, 63)), (1, 1))
        im = _contour(cadre)
        e = "heraliz_usure" if nom.startswith("kit_") else "heraliz_quetes"
        f = ASSETS / e / f"textures/item/{nom}.png"
        f.parent.mkdir(parents=True, exist_ok=True)
        im.save(f, optimize=True)
        v = Image.open(lv.actuel(e, f"textures/item/{nom}.png")).convert("RGBA")
        c, l = i % 8, i // 8
        for k, g in enumerate((v, im)):
            X, Y = 8 + c * W, 30 + l * (2 * H + 40) + k * H
            d.rounded_rectangle((X, Y, X + W - 8, Y + W - 8), 8, fill=(44, 48, 54), outline=(66, 71, 78))
            z = g.resize((128, 128), Image.NEAREST)
            pl.paste(z, (X + 7, Y + 7), z)
            p = g.resize((32, 32), Image.BOX if g.size[0] > 32 else Image.NEAREST)
            pl.paste(p, (X + W - 44, Y + W - 8 - 2), p) if False else None
        d.text((8 + c * W, 30 + l * (2 * H + 40) + W - 4), nom, font=police(14, True), fill=(180, 184, 190))
    d.text((8, 4), "Objets d'inventaire : avant (en haut), après (en bas)", font=police(18), fill=(236, 236, 236))
    f = SORTIE / "planches/icones.jpg"
    pl.save(f, quality=92)
    print("[planche]", f, pl.size, n, "icônes de 64 points")


OBJETS.update(icones=icones)


# =============================================================================================== arcades
def arcades():
    import arcades as ar
    D = ASSETS / NS / "models/block"
    D.mkdir(parents=True, exist_ok=True)
    tx = A_DECORS / "textures/block"
    a = np.asarray(Image.open(tx / "arcade_sable_piedroit.png").convert("RGB"), float)                # enduit de sable du mur : celui du piédroit, au ton de la face
    ref = np.asarray(Image.open(tx / "arcade_sable_haut.png").convert("RGB"), float)[0:3, 0:8].reshape(-1, 3).mean(0)
    mur = Image.fromarray(np.clip(a * (ref / a.reshape(-1, 3).mean(0)), 0, 255).round().astype(np.uint8))
    ecrire_image(mur.convert("RGBA"), NS, "textures/block/arcade_sable_mur.png")
    n = {}
    for c in ("blanc", "sable"):
        m = f"{NS}:block/enduit_blanc" if c == "blanc" else f"{NS}:block/arcade_sable_mur"
        mats = {"mur": (m, (0, 0)), "listel": (f"{NS}:block/arcade_{c}_milieu", (0, 0)), "dessous": (f"{NS}:block/arcade_{c}_piedroit", (0, 0))}
        g = {k: v for k, v in vieux_json(f"arcade_{c}_haut").items() if k in ("display", "gui_light")}
        n["petite"] = ar.ecrire(ar.petite_haut(), D, f"arcade_{c}_haut", f"arcade_{c}.mtl", mats, CREDIT, g)
        for r in ("haut", "milieu"):
            P = ar.grande(r)
            for cote, q in (("gauche", P), ("droite", P.miroir())):
                g = {k: v for k, v in vieux_json(f"grande_arcade_{c}_{r}_{cote}").items() if k in ("display", "gui_light")}
                mt = dict(mats, jambe=(f"{NS}:block/grande_arcade_{c}_milieu_{cote}", (0, 0)))
                n["grande " + r] = ar.ecrire(q, D, f"grande_arcade_{c}_{r}_{cote}", f"grande_arcade_{c}_{cote}.mtl", mt, CREDIT, g)
    print("[livrer] arcades :", n, "(avant : 56, 46 et 16)")
    S = []
    for i, c in enumerate(("sable", "blanc")):
        x0 = -58 + i * 74
        for y, r in enumerate(("bas", "milieu", "haut")):
            S.append((f"arcade_{c}_{r}", x0, 16 * y, 0, 0))
            S.append((f"grande_arcade_{c}_{r}_gauche", x0 + 20, 16 * y, 0, 0))
            S.append((f"grande_arcade_{c}_{r}_droite", x0 + 36, 16 * y, 0, 0))
    SOL = decor(-96, 112, -96, 112, sol="minecraft:block/sand")
    planche_std("arcades", "Arcades", "56, 46 et 16 faces avant ; " + ", ".join(str(v) for v in n.values()) + " après ; images d'aujourd'hui", [("sable et blanc, petite et grande", S, (SOL,), (-22, 34, 92), (4, 24, 8), 60), ("de près", S, (SOL,), (-26, 24, 58), (-22, 34, 8), 60)])


OBJETS.update(arcades=arcades)


# =============================================================================================== échelles fixes, coussins, lavabo, radiateur, balustrade, pylône
def echelles():
    import decors5 as d5
    ob = catalogue.faire("echelles_fixes")
    mm = MonteF(ob)
    tex = f"{NS}:block/echelles_fixes"
    ecrire_image(mm.image, NS, "textures/block/echelles_fixes.png")
    u = lambda n, *k: uv16(mm, n, *k)
    mi = lambda q: [q[2], q[1], q[0], q[3]]
    n = {}
    for e in d5.ECH:
        x0, x1 = d5.ECH_X[e]
        zf = {"echelle_jaune": 14.0, "echelle_givree": 14.1, "echelle_bois_brut": 13.6}[e]
        c, d = u(e + "_cote"), u(e + "_dessus")
        els = [element((0, 0, zf), (16, 16, zf + 0.04), {"north": u(e)})]
        k = 0.4 if e == "echelle_bois_brut" else 0.0                                         # branches tordues : joues et dessus un peu rentrés
        for a, b in ((x0 + k, x1 - k), (16 - x1 + k, 16 - x0 - k)):
            els.append(element((a, 0, zf + 0.1), (b, 16, 15.9), {"east": c, "west": mi(c), "up": [round(v, 4) for v in (c[0], c[1], c[2], c[1] + (c[3] - c[1]) * 0.12)]}))
        r = 0.28 if k else d5.ECH_R[e]
        for y in d5.ECH_Y[e]:
            els.append(element((x1, y - r, zf + 0.15), (16 - x1, y + r, 15.4), {"up": d, "down": d}))
        n[e] = ecrire_json_bloc(e, els, tex)
    M = mur_de(16.0)
    SOL = decor(-64, 96, -64, 96, sol="minecraft:block/smooth_stone")
    S = [(e, -22 + 20 * i, 16 * j, 0, 0) for i, e in enumerate(d5.ECH) for j in range(2)]
    planche_std("echelles_fixes", "Échelles fixes", "36, 100 et 132 faces avant ; " + ", ".join(str(v) for v in n.values()) + " après",
                [("jaune, givrée, en branches", S, (SOL, M), (10, 26, -44), (6, 16, 14), 48), ("de près", S, (SOL, M), (18, 27, -12), (8, 24, 14), 62)])


def coussins():
    import decors5 as d5
    for c in d5.COUSSINS:
        ob = catalogue.faire(c)
        mm = MonteF(ob)
        ecrire_image(mm.image, NS, f"textures/block/{c}.png")
        P = {k: (q, "gland" if k.startswith("gland") else k, False) for k, q in d5.coussin_points().items()}
        n = ecrire_partage(c, P, mm, f"{NS}:block/{c}", f"{c}.mtl", "minecraft:cutout", True)
    SOL = decor(-64, 96, -64, 96, sol="minecraft:block/spruce_planks")
    S = [("coussin", -20, 0, 0, 0), ("coussin_bleu", 0, 0, 0, 0), ("coussin_rouge", 20, 0, 0, 0)]
    planche_std("coussins", "Coussins", f"93 faces avant, {n} après", [("les trois", S, (SOL,), (8, 26, -44), (8, 1, 8), 44), ("de près", S, (SOL,), (18, 15, -14), (12, 2, 8), 52)])


def _simple(nom, titre, faire_points, rendu, faces_avant, scenes, ombre=True):
    ob = catalogue.faire(nom)
    mm = MonteF(ob)
    ecrire_image(mm.image, NS, f"textures/block/{nom}.png")
    n = ecrire_partage(nom, {k: (q, k, False) for k, q in faire_points().items()}, mm, f"{NS}:block/{nom}", f"{nom}.mtl", rendu, ombre)
    planche_std(nom, titre, f"{faces_avant} faces avant, {n} après", scenes)


def lavabo():
    import decors5 as d5
    SOL = decor(-64, 96, -64, 96, sol="minecraft:block/smooth_stone")
    M = mur_de(0.0, tex="minecraft:block/white_terracotta")
    for f in M.v:
        f[:, 0] = f[::-1, 0].copy()
    S = [("lavabo_sale", 0, 0, 0, 0)]
    _simple("lavabo_sale", "Lavabo sale", d5.lavabo_points, "minecraft:cutout", 42, [("de face", S, (SOL,), (24, 26, 36), (8, 11, 5), 38), ("de dessus", S, (SOL,), (-6, 33, 22), (8, 12, 5), 38)])


def radiateur():
    ob = catalogue.faire("radiateur_mural")
    mm = MonteF(ob)
    tex = f"{NS}:block/radiateur_mural"
    ecrire_image(mm.image, NS, "textures/block/radiateur_mural.png")
    u = lambda n, *k: uv16(mm, n, *k)
    mi = lambda q: [q[2], q[1], q[0], q[3]]
    els = [element((0, 2, 12.6), (16, 14, 12.64), {"north": u("face")}), element((1.4, 2.8, 12.66), (14.5, 13.2, 15.5), {"up": u("haut"), "west": u("cote"), "east": mi(u("cote")), "down": u("haut")})]
    n = ecrire_json_bloc("radiateur_mural", els, tex)
    SOL = decor(-64, 96, -64, 96, sol="minecraft:block/spruce_planks")
    S = [("radiateur_mural", 0, 0, 0, 0)]
    planche_std("radiateur_mural", "Radiateur", f"96 faces avant, {n} après", [("au mur", S, (SOL, mur_de(16.0, tex="minecraft:block/white_terracotta")), (-10, 20, -20), (8, 8, 14), 42)])


def balustrade():
    ob = catalogue.faire("balustrade_bois")
    mm = MonteF(ob)
    tex = f"{NS}:block/balustrade_bois"
    ecrire_image(mm.image, NS, "textures/block/balustrade_bois.png")
    u = lambda n, *k: uv16(mm, n, *k)
    mi = lambda q: [q[2], q[1], q[0], q[3]]
    b = u("balustres")
    els = [element((7.95, 2.4, 0), (8.05, 13.1, 6), {"east": b, "west": mi(b)}), element((6.6, 13, 0), (9.4, 15, 6), {"east": u("main_c"), "west": mi(u("main_c")), "up": u("main_h"), "down": u("main_h")}),
           element((7, 1, 0), (9, 2.5, 6), {"east": u("lisse_c"), "west": mi(u("lisse_c")), "up": u("lisse_h")})]
    a = ecrire_json_bloc("balustrade_bois_cote", els, tex)
    c = lambda n, *k: {f: u(n, *k) for f in ("north", "south", "east", "west")}
    els = [element((6.25, 1.5, 6.25), (9.75, 13, 9.75), c("pot_f")), element((6.55, 15.1, 6.55), (9.45, 16, 9.45), dict(c("pomme_c"), up=u("pomme_h"))),
           element((6, 0, 6), (10, 1.5, 10), dict(c("pot_b"), up=u("pot_bh"))), element((5.5, 13, 5.5), (10.5, 15.1, 10.5), dict(c("chap_c"), up=u("chap_h"), down=u("chap_h")))]
    d = ecrire_json_bloc("balustrade_bois_poteau", els, tex)
    P = Lecteur([ASSETS])
    SOL = decor(-64, 96, -64, 96, sol="minecraft:block/spruce_planks")

    def rang(Lx):
        o = Maille()
        for i in range(3):
            o.ajouter(Lx.modele(f"{NS}:block/balustrade_bois_poteau"), None, (i * 16 - 16, 0, 0))
            for s in (90, 270):
                k = Maille()
                k.ajouter(Lx.modele(f"{NS}:block/balustrade_bois_cote"), None, (-8, 0, -8))
                o.ajouter(k, rot("y", s), (i * 16 - 8, 0, 8))
        return o
    T = (790, 520)
    planche_ab("balustrade_bois.jpg", "Balustrade de bois", f"poteau 36 faces avant, {d} après ; côté 48 avant, {a} après", [("trois blocs", *(vue([SOL, rang(q)], (-22, 24, -34), (8, 7, 8), T, 46, 3) for q in (L, P)))], T)


def pylone():
    import decors5 as d5
    ob = catalogue.faire("pylone_montagnes_russes")
    mm = MonteF(ob)
    ecrire_image(mm.image, NS, "textures/block/pylone_montagnes_russes.png")
    n = ecrire_partage("pylone_montagnes_russes", d5.pylone_points(), mm, f"{NS}:block/pylone_montagnes_russes", "pylone_montagnes_russes.mtl", "minecraft:solid", True)
    SOL = decor(-64, 96, -64, 96, teinte=HERBE)
    S = [("pylone_montagnes_russes", 0, 16 * i, 0, 0) for i in range(3)]
    planche_std("pylone_montagnes_russes", "Pylône de montagnes russes", f"168 faces avant, {n} après", [("trois blocs", S, (SOL,), (-30, 34, -46), (8, 22, 8), 46), ("de près", S, (SOL,), (-8, 26, -18), (8, 24, 8), 52)])


OBJETS.update(echelles=echelles, coussins=coussins, lavabo=lavabo, radiateur=radiateur, balustrade=balustrade, pylone=pylone)


# =============================================================================================== barbelés, conduits, fenêtres en arc, lampadaires de rue
A_UTILS = DEPOT / "modules/monde/src/client/resources/assets/heralisz_utils"


def ecrire_obj_de(ns, nom, pts, uv, cote, tex, mtl, rendu, ombre):
    """Modèle OBJ d'un autre de nos espaces (heralisz_utils...), mêmes réglages d'affichage qu'avant."""
    D = ASSETS / ns / "models/block"
    D.mkdir(parents=True, exist_ok=True)
    liste = sorted(((n, p, l) for n, (p, l) in pts.items()), key=lambda t: t[2])
    (D / f"{nom}.obj").write_text(ecrire_obj.texte_obj(liste, uv, cote, mtl), encoding="utf-8", newline="\n")
    (D / mtl).write_text(ecrire_obj.texte_mtl(tex), encoding="utf-8", newline="\n")
    base = DEPOT / "modules/monde/src/client/resources/assets" / ns / "models/block" / f"{nom}.json"
    v = json.loads(base.read_text(encoding="utf-8-sig")) if base.exists() else {}
    d = ecrire_obj.json_obj(f"{ns}:models/block/{nom}.obj", tex, rendu, ombre)
    for k in ("display", "gui_light"):
        if k in v:
            d[k] = v[k]
    monter.ecrire_json(D / f"{nom}.json", d)
    print(f"[livrer] {ns}:{nom} : {len(L.modele(f'{ns}:block/{nom}'))} faces avant, {len(liste)} après")
    return len(liste)


def poses_de(Lx, liste):
    """Comme poses(), avec « espace:nom »."""
    o = Maille()
    for n, x, y, z, r in liste:
        c = Maille()
        c.ajouter(Lx.modele(f"{n.split(':')[0]}:block/{n.split(':')[1]}"), None, (-8, 0, -8))
        o.ajouter(c, rot("y", r), (x + 8, y, z + 8))
    return o


def planche_de(nom, titre, sous, scenes, T=(790, 520)):
    P = Lecteur([ASSETS])
    planche_ab(f"{nom}.jpg", titre, sous, [(leg, *(vue([*deco, poses_de(q, liste)], o, c, T, ch, 3) for q in (L, P))) for leg, liste, deco, o, c, ch in scenes], T)


def barbeles():
    import decors6 as d6
    ns = "heralisz_utils"
    mm = MonteF(catalogue.faire("barbeles"))
    ecrire_image(mm.image, ns, "textures/block/barbeles.png")
    n = []
    for nom, q in (("barbeles", False), ("barbeles_piquet", True)):
        P = d6.barbeles_points(q)
        n.append(ecrire_obj_de(ns, nom, {k: (p, l) for k, (p, _, l) in P.items()}, uv_images(mm, P), mm.image.size, f"{ns}:block/barbeles", "barbeles.mtl", "minecraft:cutout", False))
    SOL = decor(-64, 96, -64, 96, teinte=HERBE)
    S = [(f"{ns}:barbeles_piquet" if i % 2 == 0 else f"{ns}:barbeles", -40 + 16 * i, 0, 0, 0) for i in range(6)]
    planche_de("barbeles", "Barbelés", f"216 et 228 faces avant, {n[0]} et {n[1]} après", [("en ligne", S, (SOL,), (10, 26, -52), (6, 6, 8), 48), ("en enfilade", S, (SOL,), (-62, 20, -10), (-10, 6, 8), 42)])


def conduits():
    ob = catalogue.faire("conduits")
    mm = MonteF(ob)
    tex = f"{NS}:block/conduits"
    ecrire_image(mm.image, NS, "textures/block/conduits.png")
    u = lambda n, *k: uv16(mm, n, *k)
    mi, ho = (lambda q: [q[2], q[1], q[0], q[3]]), (lambda q: [q[0], q[3], q[2], q[1]])          # retournée de gauche à droite, de haut en bas
    n = {}
    c = u("c_coeur")
    n["cc"] = ecrire_json_bloc("conduit_coeur", [element((5, 5, 5), (11, 11, 11), {f: c for f in ("north", "south", "east", "west", "up", "down")})], tex, "minecraft:solid")
    a, h, t, th = u("c_cote"), u("c_coteh"), u("c_tranche"), u("c_trancheh")
    n["cb"] = ecrire_json_bloc("conduit_bras", [element((5.5, 5.5, 0), (10.5, 10.5, 5), {"east": a, "west": mi(a), "up": h, "down": ho(h)}), element((4.5, 4.5, 0), (11.5, 11.5, 1), {"south": u("c_bride"), "east": t, "west": mi(t), "up": th, "down": ho(th)})], tex, "minecraft:solid")
    c, b = u("g_coeur"), u("g_haut")
    n["gc"] = ecrire_json_bloc("gaine_coeur", [element((4, 4, 4), (12, 12, 12), {"north": c, "south": c, "east": c, "west": c, "up": b, "down": b})], tex, "minecraft:solid")
    a, h = u("g_cote"), u("g_coteh")
    n["gb"] = ecrire_json_bloc("gaine_bras", [element((4.5, 4.5, 0), (11.5, 11.5, 4), {"east": a, "west": mi(a), "up": h, "down": ho(h)})], tex, "minecraft:solid")
    # objets dans la main : un tronçon droit, mêmes images
    a, h, t_, th, br, ce = u("c_cote"), u("c_coteh"), u("c_tranche"), u("c_trancheh"), u("c_bride"), u("c_coeur")
    ecrire_json_bloc("conduit_objet", [element((5.5, 5.5, 0), (10.5, 10.5, 8), {"north": ce, "east": mi(a), "west": a, "up": ho(h), "down": h}), element((5.5, 5.5, 8), (10.5, 10.5, 16), {"south": ce, "east": a, "west": mi(a), "up": h, "down": ho(h)}),
                                       element((4.5, 4.5, 7), (11.5, 11.5, 9), {"north": br, "south": br, "east": t_, "west": mi(t_), "up": th, "down": ho(th)})], tex, "minecraft:solid")
    a, h, b = u("g_cote"), u("g_coteh"), u("g_haut")
    ecrire_json_bloc("gaine_objet", [element((4.5, 4.5, 0), (11.5, 11.5, 8), {"north": b, "east": a, "west": mi(a), "up": h, "down": ho(h)}), element((4.5, 4.5, 8), (11.5, 11.5, 16), {"south": b, "east": mi(a), "west": a, "up": ho(h), "down": h})], tex, "minecraft:solid")
    SOL = decor(-64, 96, -64, 96, sol="minecraft:block/smooth_stone")
    S = []
    for y, g in ((22, "conduit"), (4, "gaine")):
        for i in range(-2, 4):
            S.append((f"{g}_coeur", 16 * i, y, 0, 0))
            S += [(f"{g}_bras", 16 * i, y, 0, r) for r in ((90, 270) if i != 1 else (90, 270, 0))]
        S += [(f"{g}_coeur", 16, y, -16, 0), (f"{g}_bras", 16, y, -16, 180), (f"{g}_bras", 16, y, -16, 0), (f"{g}_coeur", 16, y, -32, 0), (f"{g}_bras", 16, y, -32, 180)]
    planche_std("conduits", "Conduits et gaines", f"conduit : 8 et 11 faces avant, {n['cc']} et {n['cb']} après ; gaine : 10 et 10 avant, {n['gc']} et {n['gb']} après",
                [("en haut le conduit, en bas la gaine", S, (SOL,), (-22, 34, -50), (10, 18, 2), 50), ("de près", S, (SOL,), (-14, 30, -26), (2, 20, 6), 52)])


def fenetres_arc():
    import decors6 as d6
    ob = catalogue.faire("fenetre_arc")
    mm = MonteF(ob)
    ecrire_image(mm.image, NS, "textures/block/fenetre_arc.png")
    n = {}
    for p in ("seule", "bas", "milieu", "haut"):
        P = d6.fenetre_arc_points(p)
        uv = {}
        for k, (q, img, _) in P.items():
            if img.startswith("plan_"):
                r = mm.uv[img]
                uv[k] = np.array([r[0] + (r[3] - r[0]) * (16 - x) / 16 + (r[1] - r[0]) * (16 - y) / 16 for x, y, z in q])
            elif img.startswith("joue@"):
                l0, l1 = (float(v) for v in img[5:].split(","))
                r = mm.uv["joue"]
                f = lambda s, t, r=r: r[0] + (r[3] - r[0]) * s + (r[1] - r[0]) * t
                uv[k] = np.array([f(0, l0), f(1, l0), f(1, l1), f(0, l1)])
            else:
                uv[k] = mm.uv[img]
        faux = type("M", (), {"uv": uv, "image": mm.image})()
        n[p] = ecrire_obj_bloc(f"fenetre_arc_{p}", {k: (q, l) for k, (q, _, l) in P.items()}, faux, f"{NS}:block/fenetre_arc", "fenetre_arc.mtl", "minecraft:cutout", True)
    SOL = decor(-64, 96, -64, 96, sol="minecraft:block/sand")
    S = [("fenetre_arc_bas", 18, 0, 0, 0), ("fenetre_arc_milieu", 18, 16, 0, 0), ("fenetre_arc_haut", 18, 32, 0, 0), ("fenetre_arc_seule", -8, 8, 0, 0)]
    planche_std("fenetre_arc", "Fenêtres en arc", f"130, 97, 82 et 123 faces avant, {n['seule']}, {n['bas']}, {n['milieu']} et {n['haut']} après",
                [("trois blocs, et seule", S, (SOL,), (-22, 34, -58), (12, 21, 8), 44), ("de près", S, (SOL,), (-14, 24, -18), (4, 16, 8), 54)])


def lampadaires():
    import decors6 as d6
    ns = "heralisz_utils"
    mm = MonteF(catalogue.faire("lampadaire"))
    ecrire_image(mm.image, ns, "textures/block/lampadaire.png")
    n = {}
    for p in ("pied", "mat", "tete", "tete_allumee"):
        P = d6.lampadaire_points(p)
        n[p] = ecrire_obj_de(ns, f"lampadaire_{p}", {k: (q, l) for k, (q, _, l) in P.items()}, uv_images(mm, P), mm.image.size, f"{ns}:block/lampadaire", "lampadaire.mtl", "minecraft:solid", True)
    SOL = decor(-64, 96, -64, 96, sol="minecraft:block/smooth_stone")
    S = [(f"{ns}:lampadaire_{p}", -14 + 40 * i, 16 * j, 4, 0) for i, t in enumerate(("tete", "tete_allumee")) for j, p in enumerate(("pied", "mat", "mat", t))]
    planche_de("lampadaires", "Lampadaires de rue", f"pied 18 faces avant, {n['pied']} après ; mât 12, {n['mat']} ; tête 42, {n['tete']}",
               [("éteint et allumé", S, (SOL,), (62, 40, -78), (8, 34, 2), 50), ("la tête", S, (SOL,), (-46, 60, -44), (-8, 66, -4), 40), ("le pied", S, (SOL,), (-32, 18, -20), (-6, 7, 10), 46)])


OBJETS.update(barbeles=barbeles, conduits=conduits, fenetres_arc=fenetres_arc, lampadaires=lampadaires)


# =============================================================================================== conteneurs maritimes
def conteneurs():
    import decors7 as d7
    ob = catalogue.faire("conteneurs")
    mm = MonteF(ob)
    T = np.asarray(mm.image.convert("RGB"))

    def morceau(n):
        q = mm.uv[n]
        x0, y0, x1, y1 = (int(round(v)) for v in (q[:, 0].min(), q[:, 1].min(), q[:, 0].max(), q[:, 1].max()))
        return T[y0:y1, x0:x1]
    for (k, c) in d7.C_X:
        a = morceau(f"{k}_{c}")
        ecrire_image(Image.fromarray(a).convert("RGBA"), NS, f"textures/block/conteneur_{k}_{c}.png")
    b, p = morceau("barre"), morceau("poignee")                                 # barres de fermeture, communes aux six couleurs : 16 x 64
    im = np.zeros((64, 16, 3), np.uint8) + np.array(b.reshape(-1, 3).mean(0), np.uint8)
    im[:b.shape[0], 1:1 + b.shape[1]] = b
    im[:, 0] = im[:, 1]
    im[:, 1 + b.shape[1]] = im[:, b.shape[1]]
    im[2:2 + p.shape[0], 7:7 + p.shape[1]] = p
    im[1, 7:7 + p.shape[1]], im[2 + p.shape[0], 7:7 + p.shape[1]] = im[2, 7:7 + p.shape[1]], im[1 + p.shape[0], 7:7 + p.shape[1]]
    im[1:3 + p.shape[0], 6], im[1:3 + p.shape[0], 7 + p.shape[1]] = im[1:3 + p.shape[0], 7], im[1:3 + p.shape[0], 6 + p.shape[1]]
    ecrire_image(Image.fromarray(im).convert("RGBA"), NS, "textures/block/conteneur_barre.png")
    w = 16 / 16
    ub = [1 * w, 0, (1 + b.shape[1]) * w, 16]
    up = [7 * w, 2 / 64 * 16, (7 + p.shape[1]) * w, (2 + p.shape[0]) / 64 * 16]
    D = ASSETS / NS / "models/block"
    D.mkdir(parents=True, exist_ok=True)
    for c in d7.C_COUL:
        v = vieux_json(f"conteneur_porte_{c}")
        t = {"f": f"{NS}:block/conteneur_paroi_{c}", "t": f"{NS}:block/conteneur_toit_{c}", "p": f"{NS}:block/conteneur_porte_{c}", "b": f"{NS}:block/conteneur_barre", "particle": f"{NS}:block/conteneur_paroi_{c}"}
        cube = {f: {"uv": [0, 0, 16, 16], "texture": {"north": "#p", "up": "#t", "down": "#t"}.get(f, "#f"), "cullface": f} for f in ("north", "south", "east", "west", "up", "down")}
        els = [{"from": [0, 0, 0], "to": [16, 16, 16], "faces": cube}]
        for x in (4.5, 10.5):
            els.append({"from": [x, 0, -0.8], "to": [x + 1, 16, 0], "faces": {f: {"uv": ub, "texture": "#b"} for f in ("north", "east", "west")}})
            els.append({"from": [x + 1, 7, -1.5], "to": [x + 3, 8, -0.7], "faces": {f: {"uv": up, "texture": "#b"} for f in ("north", "up", "down", "east", "south")}})
        n, faces = monter.controler(els, f"conteneur_porte_{c}")
        d = {"credit": CREDIT, "textures": t, "elements": els}
        for k in ("display", "gui_light", "ambientocclusion", "render_type", "parent"):
            if k in v:
                d[k] = v[k]
        monter.ecrire_json(D / f"conteneur_porte_{c}.json", d)
    print(f"[livrer] conteneurs : porte {len(L.modele(f'{NS}:block/conteneur_porte_orange'))} faces avant, {faces} après ; parois : modèles inchangés")
    SOL = decor(-96, 128, -96, 128, sol="minecraft:block/smooth_stone")
    S = []
    for i, c in enumerate(d7.C_COUL):
        x0 = -70 + (i % 3) * 56
        y0 = 0 if i < 3 else 48
        for x in range(2):
            for y in range(3):
                S.append((f"conteneur_porte_{c}" if y < 3 else "", x0 + 16 * x, y0 + 16 * y, 0, 0))
        for z in range(1, 5):
            for x in range(2):
                for y in range(3):
                    S.append((f"conteneur_paroi_{c}", x0 + 16 * x, y0 + 16 * y, 16 * z, 0))
    planche_std("conteneurs", "Conteneurs maritimes", f"mêmes blocs ; porte 50 faces avant, {faces} après", [("les six couleurs", S, (SOL,), (-74, 62, -150), (6, 46, 20), 52), ("de près", S, (SOL,), (-50, 30, -46), (-18, 22, 20), 60)])


OBJETS.update(conteneurs=conteneurs)


# =============================================================================================== objets à pavés (barrage, banc, sièges, lit de camp, table, chaise, comptoir, générateur)
PAVES = {"barrage_routier": (NS, "Barrage routier"), "banc_parc": (NS, "Banc de parc"), "siege_gare": (NS, "Sièges de gare"), "lit_camp_militaire": (NS, "Lit de camp"), "table_metal": (NS, "Table de métal"), "chaise_metal": (NS, "Chaise de métal"),
         "comptoir_caisse": (NS, "Comptoir de caisse"), "generateur": ("heralisz_utils", "Générateur")}


def paves():
    n = {}
    for nom, (ns, _) in PAVES.items():
        ob = catalogue.faire(nom)
        mm = monter.Monte(ob)
        ecrire_image(mm.image, ns, f"textures/block/{nom}.png")
        els = mm.elements()
        q, faces = monter.controler(els, nom)
        if q:
            raise SystemExit(f"{nom} : {q} faces confondues")
        base = DEPOT / "modules/monde/src/client/resources/assets" / ns / f"models/block/{nom}.json"
        v = json.loads(base.read_text(encoding="utf-8-sig"))
        d = {"credit": CREDIT, "textures": {"0": f"{ns}:block/{nom}", "particle": f"{ns}:block/{nom}"}, "elements": els}
        for k in ("display", "gui_light", "ambientocclusion"):
            if k in v:
                d[k] = v[k]
        monter.ecrire_json(ASSETS / ns / f"models/block/{nom}.json", d)
        n[nom] = (sum(len(e["faces"]) for e in v["elements"]), faces, mm.image.size[0])
        print(f"[livrer] {ns}:{nom} : {n[nom][0]} faces avant, {faces} après, image {mm.image.size[0]}")
    SOL = decor(-96, 128, -96, 128, sol="minecraft:block/smooth_stone")
    p = lambda x: f"{PAVES[x][0]}:{x}"
    planche_de("mobilier", "Mobilier et chantier", " ; ".join(f"{PAVES[k][1].lower()} {a} -> {b}" for k, (a, b, _) in n.items() if k in ("barrage_routier", "banc_parc", "siege_gare", "comptoir_caisse")),
               [("barrage, banc", [(p("barrage_routier"), 14, 0, 0, 0), (p("barrage_routier"), 30, 0, 0, 0), (p("banc_parc"), -12, 0, 2, 0)], (SOL,), (30, 26, -42), (10, 7, 6), 46),
                ("sièges de gare, table et chaise", [(p("siege_gare"), 20, 0, 0, 0), (p("table_metal"), 0, 0, 0, 0), (p("chaise_metal"), -18, 0, -2, 20)], (SOL,), (22, 30, -42), (8, 7, 6), 46),
                ("comptoir de caisse, lit de camp", [(p("comptoir_caisse"), 16, 0, 0, 0), (p("lit_camp_militaire"), -12, 0, 0, 0)], (SOL,), (28, 32, -42), (6, 8, 6), 48),
                ("générateur", [(p("generateur"), 0, 0, 0, 0)], (SOL,), (58, 42, -62), (8, 13, 8), 44)])


OBJETS.update(paves=paves)
