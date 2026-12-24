"""
Petits contenants de loot (24/12) : nourriture, soins, munitions. Modèles neufs, à nous (les anciens venaient d'un vieux pack).
Chaque famille : des pièces types (« moules »), photographiées une fois, dans une seule texture de 128 points ; les modèles les posent aux
places d'aujourd'hui (même encombrement), tournées par pas de 22,5°. Devant = sud (+z). Aucun texte, aucune marque.
Couleurs lues de loin : nourriture = boîtes rondes aux étiquettes vives, couvercle brillant ; soins = rouge et blanc, croix blanche sur fond rouge ; munitions = kaki, laiton.
"""
import math

from aides import alea, boulons, cadre, noir, sur
from base import CUIT, Objet, mat

PAS = 40.0                      # écart entre les moules dans la scène


# =============================================================================================== étiquettes (dessins à plat, sans texte)
def _toile(w, h, fond):
    from PIL import Image, ImageDraw
    im = Image.new("RGB", (w, h), fond)
    return im, ImageDraw.Draw(im)


def _ovale(d, x, y, rx, ry, c):
    d.ellipse([x - rx, y - ry, x + rx, y + ry], fill=c)


def etiquette(nom):
    """Dessin d'une étiquette de boîte ronde : 1024 x 480 (le tour x la hauteur), motif répété devant et derrière."""
    from PIL import ImageFilter
    W, H = 1024, 480
    CREME, OR = (240, 226, 192), (222, 176, 76)
    f = {"tomate": (190, 30, 22), "mais": (38, 112, 48), "pois": (26, 92, 118), "peche": (214, 104, 18), "soda_r": (196, 26, 26), "soda_b": (24, 72, 176)}[nom]
    im, d = _toile(W, H, f)
    if nom.startswith("soda"):
        for k in (0, 1):
            x0 = k * 512
            pts = [(x0 + t * 512 / 40, 285 - 95 * math.sin(2 * math.pi * t / 40 + 0.6) - 40) for t in range(41)]
            d.polygon(pts + [(x, y + 92) for x, y in reversed(pts)], fill=(244, 244, 240))
            pts2 = [(x, y + 118) for x, y in pts]
            d.polygon(pts2 + [(x, y + 22) for x, y in reversed(pts2)], fill=(250, 190, 60) if nom == "soda_r" else (140, 200, 250))
        d.rectangle([0, 0, W, 34], fill=(206, 208, 210))
        d.rectangle([0, H - 40, W, H], fill=(206, 208, 210))
        return im
    d.rectangle([0, 0, W, 30], fill=OR)
    d.rectangle([0, 30, W, 52], fill=CREME)
    d.rectangle([0, H - 30, W, H], fill=OR)
    d.rectangle([0, H - 52, W, H - 30], fill=CREME)
    for k in (0, 1):
        cx, cy = 512 * k + 256, 236
        _ovale(d, cx, cy, 176, 150, OR)
        _ovale(d, cx, cy, 164, 138, CREME)
        if nom == "tomate":
            for x, y, r in ((cx - 62, cy + 22, 74), (cx + 58, cy + 12, 84)):
                _ovale(d, x, y, r, r * 0.92, (168, 20, 14))
                _ovale(d, x - r * 0.10, y - r * 0.08, r * 0.86, r * 0.78, (214, 38, 24))
                _ovale(d, x - r * 0.38, y - r * 0.36, r * 0.20, r * 0.14, (250, 170, 150))
                for a in range(5):
                    t = math.radians(-90 + (a - 2) * 38)
                    d.polygon([(x - 10, y - r * 0.80), (x + 10, y - r * 0.80), (x + r * 0.62 * math.cos(t), y - r * 0.80 + r * 0.42 * (1 + math.sin(t)))], fill=(44, 120, 40))
        elif nom == "mais":
            for s, dx in ((-1, -46), (1, 46)):
                pts = [(cx + dx + s * 52 * math.cos(t) + s * 18 * math.sin(t), cy + 10 - 112 * math.sin(t)) for t in [math.pi * k_ / 20 for k_ in range(41)]]
                d.polygon(pts, fill=(222, 160, 22))
                for j in range(-7, 8):
                    for i in range(-2, 3):
                        x, y = cx + dx + i * 18 + (j % 2) * 9, cy + 10 + j * 14
                        if (i * 18 / 50) ** 2 + (j * 14 / 106) ** 2 < 0.92:
                            _ovale(d, x, y, 8, 6, (252, 214, 74))
                d.polygon([(cx + dx - s * 60, cy + 126), (cx + dx + s * 74, cy + 118), (cx + dx + s * 70, cy - 30), (cx + dx + s * 26, cy + 60), (cx + dx - s * 52, cy + 20)], fill=(70, 150, 52))
        elif nom == "pois":
            r = alea("pois")
            for i in range(30):
                a, q = r.uniform(0, 6.28), math.sqrt(r.random())
                x, y = cx + 120 * q * math.cos(a), cy + 26 + 84 * q * math.sin(a)
                _ovale(d, x, y, 28, 28, (48, 112, 30))
                _ovale(d, x - 3, y - 4, 24, 23, (104, 176, 52))
                _ovale(d, x - 10, y - 11, 7, 6, (206, 238, 160))
        else:
            for x, y, r in ((cx - 66, cy + 6, 78), (cx + 62, cy + 18, 80)):
                _ovale(d, x, y, r, r * 0.94, (206, 84, 14))
                _ovale(d, x - 3, y - 4, r * 0.90, r * 0.84, (250, 158, 48))
                _ovale(d, x + 2, y + 4, r * 0.40, r * 0.46, (150, 62, 18))
                _ovale(d, x - r * 0.46, y - r * 0.44, r * 0.16, r * 0.11, (255, 226, 170))
    return im.filter(ImageFilter.GaussianBlur(1.0))


def panneau(nom):
    """Dessins à plat des boîtes rectangulaires : dessus de sardines, dessus de pâté, paquet de biscuits (devant)."""
    from PIL import ImageFilter
    if nom == "sardines":                                                             # 300 x 500 (3 x 5 px)
        im, d = _toile(300, 500, (22, 74, 134))
        d.rounded_rectangle([14, 14, 286, 486], 40, outline=(226, 184, 84), width=12)
        for y, c in ((170, (206, 214, 220)), (300, (182, 194, 204))):
            d.polygon([(38, y), (92, y - 44), (190, y - 40), (228, y - 6), (268, y - 48), (266, y + 48), (228, y + 8), (190, y + 40), (92, y + 44)], fill=c)
            d.line([(60, y), (222, y)], fill=(120, 140, 156), width=8)
            _ovale(d, 74, y - 10, 9, 9, (20, 30, 40))
        return im.filter(ImageFilter.GaussianBlur(0.8))
    if nom == "pate":
        im, d = _toile(300, 500, (168, 26, 22))
        d.rounded_rectangle([14, 14, 286, 486], 40, outline=(240, 226, 192), width=12)
        d.rounded_rectangle([52, 120, 248, 380], 60, fill=(240, 226, 192))
        for y in (190, 250, 310):
            d.rounded_rectangle([78, y - 24, 222, y + 24], 22, fill=(176, 106, 70))
            d.rounded_rectangle([88, y - 18, 212, y + 4], 12, fill=(206, 140, 100))
        return im.filter(ImageFilter.GaussianBlur(0.8))
    im, d = _toile(700, 400, (232, 150, 24))                                           # biscuits : 7 x 4 px
    d.rectangle([0, 0, 700, 60], fill=(172, 32, 24))
    d.rectangle([0, 60, 700, 76], fill=(244, 230, 196))
    d.rectangle([0, 350, 700, 400], fill=(172, 32, 24))
    _ovale(d, 350, 214, 300, 128, (244, 230, 196))
    for x, y, r in ((210, 226, 88), (350, 206, 98), (494, 228, 88)):
        _ovale(d, x + 4, y + 8, r, r, (120, 66, 22))
        _ovale(d, x, y, r, r, (206, 142, 66))
        _ovale(d, x - 4, y - 6, r * 0.86, r * 0.84, (224, 166, 92))
        for k in range(8):
            a = 2 * math.pi * k / 8 + x
            _ovale(d, x + r * 0.52 * math.cos(a), y + r * 0.52 * math.sin(a), 11, 11, (92, 46, 18))
        _ovale(d, x, y, 11, 11, (92, 46, 18))
    return im.filter(ImageFilter.GaussianBlur(0.8))


def image_de(nom, fab):
    CUIT.mkdir(parents=True, exist_ok=True)
    f = CUIT / f"dessin_{nom}.png"
    fab(nom).save(f)
    return f


# =============================================================================================== nourriture
CONSERVES = {"tomate": (2.0, 6.0), "mais": (2.0, 6.0), "pois": (2.0, 6.0), "peche": (2.0, 6.0), "soda_r": (1.05, 4.0), "soda_b": (1.05, 4.0)}


def nourriture():
    o = Objet("boites_nourriture", cote=128)

    def fer_blanc(A):
        return mat(A, "fer_blanc", "acier", val=1.55, sat=0.08, rouille=0.10, usure=1.0, usure_c=(0.92, 0.92, 0.90), metal=0.45, rug=0.26, grain=0.25, relief=0.2, crasse=0.75)

    def conserve(nom, cx):
        R, H = CONSERVES[nom]

        def faire(A):
            soda = nom.startswith("soda")
            m = fer_blanc(A)
            e = mat(A, "et_" + nom, "etiquette_ronde", image_de(nom, etiquette), cx, 0.0, 0.0 if soda else 0.35, H if soda else H - 0.35, 0.30 if not soda else 0.16)
            A.cylindre((cx, 0.0, 0), (cx, H - (0.35 if soda else 0.05), 0), R - 0.06, m, 48)
            A.cylindre((cx, 0.30, 0), (cx, H - 0.35, 0), R, e, 64, 0.03)
            if not soda:
                for y in (0.13, H - 0.13):                                              # bords roulés
                    A.tube([(cx + (R - 0.06) * math.cos(2 * math.pi * k / 40), y, (R - 0.06) * math.sin(2 * math.pi * k / 40)) for k in range(40)], 0.15, m, 12, ferme=True)
            else:
                A.cylindre((cx, H - 0.36, 0), (cx, H, 0), R, m, 48, r2=R * 0.84)
            # dessus : gorge, cercles emboutis, anneau à tirer
            q = R * (0.84 if soda else 0.86)
            A.cylindre((cx, H - 0.3, 0), (cx, H - 0.10, 0), q, m, 48)
            sombre_ = mat(A, "gorge", "acier", val=0.42, sat=0.08, rouille=0.0, usure=0.0, grain=0.2)
            for r in ((0.70,) if soda else (0.80, 0.55)):                                # gorges embouties
                A.cylindre((cx, H - 0.2, 0), (cx, H - 0.095, 0), q * r + 0.09, sombre_, 48)
                A.cylindre((cx, H - 0.2, 0), (cx, H - 0.09, 0), q * r - 0.09, m, 48)
            tir = mat(A, "tirette", "acier", val=2.1, sat=0.05, rouille=0.0, usure=1.0, usure_c=(0.95, 0.95, 0.95), grain=0.15)
            A.boite((cx - 0.26 * R, H - 0.12, -0.10 * R), (cx + 0.26 * R, H - 0.01, 0.62 * R), sombre_, 0.05, 3)
            A.boite((cx - 0.20 * R, H - 0.12, -0.04 * R), (cx + 0.20 * R, H + 0.0, 0.56 * R), tir, 0.05, 3)
            A.boite((cx - 0.09 * R, H - 0.12, 0.24 * R), (cx + 0.09 * R, H + 0.005, 0.46 * R), sombre_, 0.03, 3)
        return faire
    o.moules = {}
    k = 0
    for nom, (R, H) in CONSERVES.items():
        cx = k * PAS
        k += 1
        o.D("d_" + nom, conserve(nom, cx))
        haut = nom if nom in ("tomate", "soda_r") else None                             # tous les couvercles sont pareils
        o.octogone(nom, "y", (cx, 0.0), R, 0.0, H, "d_" + nom, "up" if haut else "", double=True)
        if not haut:
            ref = "soda_r_up" if nom.startswith("soda") else "tomate_up"
            o.P(f"{nom}_up", (cx - R, H - 0.02, -R), (cx + R, H, R), None, "up", decoupe="octogone", pareil=ref)
        o.moules[nom] = cx

    def boite_plate(nom, cx):
        def faire(A, c):
            (x0, y0, z0), (x1, y1, z1) = c.a, c.b
            m = fer_blanc(A)
            t = mat(A, "tour_" + nom, "tole_peinte", (0.012, 0.075, 0.25) if nom == "sardines" else (0.36, 0.014, 0.010), ecaille=0.35, usure=1.0, rouille=0.05, bosses=0.0, coulures=0.1, crasse=0.6)
            A.boite((x0 + 0.05, y0, z0 + 0.05), (x1 - 0.05, y1 - 0.1, z1 - 0.05), t, 0.55, 5, "z")
            A.boite((x0, y1 - 0.34, z0), (x1, y1 - 0.06, z1), m, 0.12, 4)
            A.boite((x0, y0, z0), (x1, y0 + 0.24, z1), m, 0.10, 4)
            A.boite((x0 + 0.16, y1 - 0.2, z0 + 0.16), (x1 - 0.16, y1 - 0.02, z1 - 0.16), mat(A, "des_" + nom, "dessin_plat", image_de(nom, panneau), x0, x1, z0, z1, "y", 0.25), 0.10, 3)
            A.boite((cx - 0.42, y1 - 0.06, z1 - 1.35), (cx + 0.42, y1 + 0.06, z1 - 0.35), mat(A, "tirette", "acier", val=0.9, sat=0.1, rouille=0.0, usure=1.0, grain=0.2), 0.06, 3)
            A.boite((cx - 0.20, y1 - 0.05, z1 - 0.95), (cx + 0.20, y1 + 0.075, z1 - 0.52), noir(A), 0.05, 2)
        return faire
    for nom in ("sardines", "pate"):
        cx = k * PAS
        k += 1
        o.P(nom, (cx - 1.5, 0, -2.5), (cx + 1.5, 2.0, 2.5), boite_plate(nom, cx), "north south east west up")
        o.moules[nom] = cx

    cx = k * PAS

    def biscuits(A, c):
        (x0, y0, z0), (x1, y1, z1) = c.a, c.b
        d = image_de("biscuits", panneau)
        cote = mat(A, "cote_b", "carton", (0.34, 0.018, 0.012), usure=0.7, taches=0.1)
        A.boite((x0 + 0.02, y0, z0 + 0.02), (x1 - 0.02, y1 - 0.02, z1 - 0.02), cote, 0.05, 2)
        A.boite((x0, y0 + 0.02, z1 - 0.2), (x1, y1, z1), mat(A, "bi_s", "dessin_plat", d, x0, x1, y0, y1, "z", 0.30), 0.06, 2)
        A.boite((x0, y0 + 0.02, z0), (x1, y1, z0 + 0.2), mat(A, "bi_n", "dessin_plat", d, x1, x0, y0, y1, "z", 0.30), 0.06, 2)
        A.boite((x0, y1 - 0.2, z0), (x1, y1, z1), mat(A, "bi_h", "dessin_plat", d, x0, x1, z0, z1, "y", 0.30), 0.06, 2)
        A.boite((x0 - 0.0, y0 + 1.95, z0 + 0.1), (x0 + 0.3, y0 + 2.05, z1 - 0.1), noir(A), 0.02, 1)
    o.P("biscuits", (cx - 3.5, 0, -2.0), (cx + 3.5, 4.0, 2.0), biscuits, "north south east west up")
    o.moules["biscuits"] = cx
    o.reglage = {"accent": 0.6}
    # places d'aujourd'hui : (moule, x, z, tour)
    o.modeles = {"loot_food_1": [("tomate", 3.51, 12.0, 0), ("sardines", 10.5, 5.5, 0)],
                 "loot_food_2": [("mais", 7.51, 12.0, 0), ("pate", 9.04, 5.17, 22.5)],
                 "loot_food_3": [("pois", 7.51, 12.0, 0), ("biscuits", 8.5, 4.0, 0)],
                 "loot_food_4": [("peche", 12.75, 4.16, -22.5)],
                 "loot_food_10": [("soda_r", 13.29, 5.47, -22.5), ("soda_b", 2.47, 9.29, 22.5)]}
    return o


# =============================================================================================== soins
def croix(A, cu, cv, prof, r, m, ep=0.05, e=0.35, plan="y"):
    """Croix d'une seule pièce, en relief de ep (négatif : vers les petites coordonnées) sur la face de normale « plan » ; (cu, cv) comme A.profil."""
    q = r * e
    pts = [(-q, -r), (q, -r), (q, -q), (r, -q), (r, q), (q, q), (q, r), (-q, r), (-q, q), (-r, q), (-r, -q), (-q, -q)]
    a, b = sorted((prof - math.copysign(0.03, ep), prof + ep))
    A.profil([(cu + u, cv + v) for u, v in pts], plan, a, b - a, m, biseau=0.008)


def carre(A, cu, cv, prof, r, m, ep=0.03, plan="y"):
    """Pastille carrée à coins arrondis : fond rouge des croix blanches."""
    c = r * 0.22
    pts = [(cu + sx * (r - c) + c * math.cos(t), cv + sy * (r - c) + c * math.sin(t)) for sx, sy, t0 in ((1, 1, 0), (-1, 1, 90), (-1, -1, 180), (1, -1, 270)) for t in [math.radians(t0 + 22.5 * k) for k in range(5)]]
    a, b = sorted((prof - math.copysign(0.03, ep), prof + ep))
    A.profil(pts, plan, a, b - a, m, biseau=0.008)


def soins():
    o = Objet("boites_soins", cote=128)
    o.moules = {}
    BLANC, ROUGE = (0.66, 0.655, 0.62), (0.46, 0.012, 0.012)

    def rouge(A):
        return mat(A, "rouge", "toile", (0.40, 0.013, 0.012), 0.22, usure=0.6, crasse=0.75, trame=0.12, tache=0.12)

    def blanc(A):
        return mat(A, "blanc", "uni", BLANC, 0.6, crasse=0.6, usure=0.3, usure_c=(0.8, 0.8, 0.78), grain=0.06)

    # trousse souple rouge : corps, rabat à fermeture éclair, poignée, croix blanche sur le dessus et devant
    cx = 0.0

    def trousse(A, cx=cx):
        r = rouge(A)
        A.boite((cx - 5.0, 0, -3.5), (cx + 5.0, 1.55, 3.5), r, 0.42, 5, "x", bosse=[(2.0, 0.08)])
        A.boite((cx - 5.0, 1.35, -3.5), (cx + 5.0, 3.0, 3.5), r, 0.55, 6, "x", bosse=[(2.2, 0.10)])
        zip_ = mat(A, "zip", "uni", (0.022, 0.022, 0.024), 0.6, crasse=0.4, usure=0.6, usure_c=(0.2, 0.2, 0.2))
        for a, b in (((cx - 4.7, 1.36, 3.38), (cx + 4.7, 1.60, 3.54)), ((cx - 5.04, 1.36, -3.2), (cx - 4.88, 1.60, 3.2)), ((cx + 4.88, 1.36, -3.2), (cx + 5.04, 1.60, 3.2)),
                     ((cx - 4.7, 1.36, -3.54), (cx + 4.7, 1.60, -3.38))):
            A.boite(a, b, zip_, 0.04, 2)
        for k in range(38):
            x = cx - 4.6 + k * 0.248
            A.boite((x, 1.42, 3.5), (x + 0.12, 1.54, 3.58), mat(A, "dents", "acier", val=1.3, rouille=0.0, usure=1.0), 0.01, 1)
        A.boite((cx + 3.2, 1.25, 3.5), (cx + 3.5, 1.75, 3.66), mat(A, "dents", "acier", val=1.3, rouille=0.0, usure=1.0), 0.05, 2)
        croix(A, cx, 0.0, 3.0, 1.9, blanc(A))
        croix(A, cx, 2.18, 3.48, 0.66, blanc(A), 0.08, plan="z")
        for z in (-2.9, 2.9):                                                            # passepoil clair
            A.boite((cx - 4.5, 2.93, z - 0.07), (cx + 4.5, 3.03, z + 0.07), blanc(A), 0.04, 2)
        for x in (cx - 1.9, cx + 1.9):
            A.boite((x - 0.45, 1.75, -3.62), (x + 0.45, 2.75, -3.4), mat(A, "sangle_s", "toile", (0.022, 0.022, 0.024), 0.2, usure=0.6, tache=0.0), 0.06, 2)
    o.D("d_trousse", trousse)
    o.P("trousse_bas", (cx - 5.0, 0, -3.5), (cx + 5.0, 1.45, 3.5), None, "north south east west", avec=("d_trousse",))
    o.P("trousse_haut", (cx - 4.8, 1.45, -3.3), (cx + 4.8, 3.0, 3.3), None, "north south east west up", avec=("d_trousse",))

    o.moules["trousse"] = cx

    # rouleau de gaze couché, bande de papier, croix blanche sur carré rouge
    cx = PAS

    def rouleau(A, cx=cx):
        g = mat(A, "gaze", "toile", (0.60, 0.58, 0.52), 0.16, usure=0.3, crasse=0.7, trame=0.22, tache=0.15, tache_c=(0.30, 0.24, 0.15))
        A.cylindre((cx, 1.0, -2.45), (cx, 1.0, 2.45), 0.98, g, 48, 0.08)
        for r in (0.30, 0.46, 0.62, 0.78):
            for z in (-2.46, 2.46):
                A.tube([(cx + r * math.cos(2 * math.pi * k / 30), 1.0 + r * math.sin(2 * math.pi * k / 30), z) for k in range(30)], 0.045, g, 6, ferme=True)
        A.cylindre((cx, 1.0, -2.55), (cx, 1.0, 2.55), 0.16, noir(A), 16)
        A.cylindre((cx, 1.0, -1.25), (cx, 1.0, 1.25), 1.0, mat(A, "papier", "uni", (0.70, 0.70, 0.68), 0.6, crasse=0.5, grain=0.04), 48)
        for z in (-1.25, 1.25):
            A.cylindre((cx, 1.0, z - 0.14), (cx, 1.0, z + 0.14), 1.005, mat(A, "rouge_p", "uni", ROUGE, 0.5, crasse=0.5), 48)
        rp = mat(A, "rouge_p", "uni", ROUGE, 0.5, crasse=0.5)
        w = mat(A, "papier", "uni", (0.70, 0.70, 0.68), 0.6, crasse=0.5, grain=0.04)
        carre(A, cx, 0.0, 1.97, 0.80, rp, 0.035)                                          # croix blanche sur carré rouge : dessus et côtés
        croix(A, cx, 0.0, 2.0, 0.56, w, 0.02)
        for s in (-1, 1):
            carre(A, 0.0, 1.0, cx + s * 0.97, 0.80, rp, s * 0.035, "x")
            croix(A, 0.0, 1.0, cx + s * 1.0, 0.56, w, s * 0.02, plan="x")
    o.D("d_rouleau", rouleau)
    o.octogone("rouleau", "z", (cx, 1.0), 1.0, -2.5, 2.5, "d_rouleau", "south north")
    o.moules["rouleau"] = cx

    # boîte de comprimés : carton blanc, bande rouge, croix, plaquette qui dépasse
    cx = 2 * PAS

    def comprimes(A, c):
        (x0, y0, z0), (x1, y1, z1) = c.a, c.b
        b = mat(A, "carton_b", "carton", (0.66, 0.655, 0.62), usure=0.4, taches=0.08, crasse=0.6, coulures=0.05)
        A.boite(c.a, c.b, b, 0.05, 2)
        rp = mat(A, "rouge_p", "uni", ROUGE, 0.5, crasse=0.5)
        A.boite((x0 - 0.01, y0 + 0.02, z1 - 1.55), (x1 + 0.01, y1 + 0.012, z1 - 1.05), rp, 0.0)
        A.boite((x0 - 0.01, y0 + 0.02, z1 - 0.90), (x1 + 0.01, y1 + 0.012, z1 - 0.72), mat(A, "bleu_p", "uni", (0.020, 0.10, 0.34), 0.5, crasse=0.5), 0.0)
        carre(A, (x0 + x1) / 2, z0 + 1.60, y1, 1.30, rp, 0.010)
        croix(A, (x0 + x1) / 2, z0 + 1.60, y1 + 0.004, 0.92, b, 0.014)
    o.P("comprimes", (cx - 2.0, 0, -2.5), (cx + 2.0, 1.0, 2.5), comprimes, "north south east west up")
    o.moules["comprimes"] = cx

    cx = 3 * PAS

    def pommade(A, c, cx=cx):
        """Petite boîte ronde de comprimés : bouchon rouge."""
        A.cylindre((cx, 0, 0), (cx, 0.62, 0), 0.98, blanc(A), 40, 0.05)
        A.cylindre((cx, 0.55, 0), (cx, 1.0, 0), 1.0, mat(A, "bouchon", "uni", ROUGE, 0.4, crasse=0.5, usure=0.4, usure_c=(0.7, 0.2, 0.18)), 40, 0.08)
        croix(A, cx, 0.0, 1.0, 0.55, blanc(A), 0.03)
    o.D("d_pommade", lambda A: pommade(A, None))
    o.octogone("pommade", "y", (cx, 0.0), 1.0, 0.0, 1.0, "d_pommade", "up")
    o.moules["pommade"] = cx
    o.reglage = {"accent": 0.6}
    o.modeles = {"loot_medical_3": [("trousse", 7.95, 8.69, -22.5)],
                 "loot_medical_1": [("rouleau", 4.43, 10.6, 0), ("comprimes", 9.0, 7.5, 0), ("pommade", 9.21, 0.85, -22.5)]}
    return o


def soins_mallette():
    """Mallette médicale blanche (deux, empilées de travers) : coque rigide, joint, deux attaches, poignée, croix blanche sur carré rouge."""
    o = Objet("mallette_soins", cote=128)
    o.moules = {"mallette": 0.0}

    def coque(A):
        return mat(A, "coque", "tole_peinte", (0.60, 0.60, 0.575), ecaille=0.35, usure=0.8, rouille=0.12, bosses=0.06, coulures=0.3, crasse=0.75, metal_c=(0.20, 0.20, 0.20))

    def mallette(A):
        b = coque(A)
        rp = mat(A, "rouge_p", "tole_peinte", (0.46, 0.012, 0.010), ecaille=0.45, usure=0.8, rouille=0.0, bosses=0.0, coulures=0.1, crasse=0.5, metal_c=(0.45, 0.44, 0.42))
        gris = mat(A, "gris", "acier", val=0.9, sat=0.1, rouille=0.08, usure=1.0, grain=0.3)
        A.boite((-8.0, 0, -6.0), (8.0, 4.8, 6.0), b, 0.55, 5)
        A.boite((-8.0, 5.0, -6.0), (8.0, 8.0, 6.0), b, 0.60, 5)
        A.boite((-7.8, 4.6, -5.8), (7.8, 5.2, 5.8), noir(A), 0.1, 2)
        for x in (-5.0, 5.0):                                                            # attaches
            A.boite((x - 0.9, 3.7, 5.9), (x + 0.9, 6.2, 6.25), gris, 0.14, 4)
            A.boite((x - 0.55, 4.1, 6.2), (x + 0.55, 5.2, 6.32), mat(A, "attache", "uni", (0.030, 0.030, 0.032), 0.5, usure=0.7), 0.06, 3)
        for x in (-2.6, 2.6):
            A.boite((x - 0.5, 5.7, 5.9), (x + 0.5, 6.7, 6.2), gris, 0.12, 3)
        carre(A, 0.0, 2.35, 5.99, 1.95, rp, 0.03, "z")
        croix(A, 0.0, 2.35, 6.01, 1.38, b, 0.03, plan="z")
        carre(A, 0.0, 0.0, 7.99, 4.25, rp, 0.03)
        croix(A, 0.0, 0.0, 8.01, 3.05, b, 0.03)
        for x in (-6.6, 6.6):
            for z in (-4.6, 4.6):
                A.boite((x - 0.9, 7.95, z - 0.9), (x + 0.9, 8.05, z + 0.9), b, 0.05, 2)
    o.D("d_mallette", mallette)
    o.P("mallette_bas", (-8.0, 0, -6.0), (8.0, 4.9, 6.0), None, "north south east west", avec=("d_mallette",), densite={"north": 0.8, "east": 0.8, "west": 0.8})
    o.P("mallette_haut", (-8.0, 4.9, -6.0), (8.0, 8.0, 6.0), None, "north south east west up", avec=("d_mallette",), densite={"north": 0.8, "east": 0.8, "west": 0.8})
    o.P("mallette_anse", (-2.9, 5.5, 6.0), (2.9, 6.6, 6.9), lambda A, c: A.boite(c.a, c.b, mat(A, "anse", "uni", (0.028, 0.028, 0.030), 0.5, usure=0.8, usure_c=(0.14, 0.14, 0.14)), 0.28, 5),
        "south east west up down")
    o.reglage = {"accent": 0.55}
    o.modeles = {"loot_medical_2": [("mallette", 9.41, 6.59, -45), ("mallette", 8.77, 6.15, -22.5, 8.0)]}
    return o


# =============================================================================================== munitions
def munitions():
    o = Objet("boites_munitions", cote=128)
    o.moules = {}
    KAKI = (0.070, 0.078, 0.028)

    def laiton(A):
        return mat(A, "laiton", "laiton", usure=0.9, crasse=0.6)

    def cartouches(cx, sorte):
        """Boîte de carton ouverte : rangs de cartouches debout, rabat relevé derrière."""
        def faire(A):
            r = alea("cart", sorte)
            coul = {"pistolet": (0.33, 0.205, 0.095), "fusil": (0.085, 0.092, 0.036), "calibre12": (0.040, 0.040, 0.044)}[sorte]
            m = mat(A, "carton_" + sorte, "carton", coul, usure=0.6, taches=0.15)
            d = mat(A, "dedans_" + sorte, "carton", tuple(v * 0.45 for v in coul), usure=0.2)
            x0, x1, z0, z1 = cx - 2.0, cx + 2.0, -1.5, 1.5
            for a, b in (((x0, 0, z0), (x1, 1.55, z0 + 0.14)), ((x0, 0, z1 - 0.14), (x1, 1.55, z1)), ((x0, 0, z0), (x0 + 0.14, 1.55, z1)), ((x1 - 0.14, 0, z0), (x1, 1.55, z1))):
                A.boite(a, b, m, 0.05, 2)
            A.boite((x0 + 0.1, 0.05, z0 + 0.1), (x1 - 0.1, 0.8, z1 - 0.1), d, 0)
            bande = mat(A, "bande_" + sorte, "uni", {"pistolet": (0.70, 0.43, 0.022), "fusil": (0.66, 0.43, 0.030), "calibre12": (0.70, 0.36, 0.016)}[sorte], 0.6, crasse=0.35, usure=0.0)
            for z in (z0 - 0.01, z1 - 0.02):
                A.boite((x0 + 0.02, 0.38, z), (x1 - 0.02, 1.02, z + 0.03), bande, 0.0)
            for x in (x0 - 0.01, x1 - 0.02):
                A.boite((x, 0.38, z0 + 0.02), (x + 0.03, 1.02, z1 - 0.02), bande, 0.0)
            cuivre = mat(A, "cuivre", "uni", (0.52, 0.185, 0.070), 0.30, 0.55, crasse=0.5, usure=0.8, usure_c=(0.9, 0.5, 0.3))
            rg = mat(A, "etui_r", "uni", (0.46, 0.016, 0.012), 0.35, crasse=0.55, usure=0.4, usure_c=(0.8, 0.3, 0.25))

            def couchee(x, z0_, z1_, R, y):
                """Une cartouche couchée, culot au nord (z petit) : étui de laiton, balle de cuivre ; calibre 12 : culot de laiton, tube rouge."""
                L = z1_ - z0_
                if sorte == "calibre12":
                    A.cylindre((x, y, z0_), (x, y, z0_ + 0.34 * L), R, laiton(A), 24, 0.03)
                    A.cylindre((x, y, z0_ + 0.30 * L), (x, y, z1_), R * 0.96, rg, 24, 0.05)
                    return
                A.cylindre((x, y, z0_), (x, y, z0_ + 0.06 * L), R, laiton(A), 24, 0.02)
                A.cylindre((x, y, z0_ + 0.05 * L), (x, y, z0_ + 0.62 * L), R * 0.95, laiton(A), 24, 0.02)
                if sorte == "fusil":
                    A.cylindre((x, y, z0_ + 0.62 * L), (x, y, z0_ + 0.70 * L), R * 0.95, laiton(A), 24, r2=R * 0.62)
                    A.cylindre((x, y, z0_ + 0.70 * L), (x, y, z1_), R * 0.60, cuivre, 24, r2=R * 0.12)
                else:
                    A.cylindre((x, y, z0_ + 0.62 * L), (x, y, z1_ - 0.12 * L), R * 0.84, cuivre, 24, r2=R * 0.66)
                    A.cylindre((x, y, z1_ - 0.12 * L), (x, y, z1_), R * 0.66, cuivre, 24, r2=R * 0.24)
            n = {"pistolet": 5, "fusil": 5, "calibre12": 4}[sorte]
            pas = (x1 - x0 - 0.40) / n
            for i in range(n):
                x = x0 + 0.20 + (i + 0.5) * pas
                if sorte == "pistolet":
                    couchee(x, z0 + 0.20, -0.04, pas * 0.47, 1.06)
                    if i != 3:
                        couchee(x, 0.04, z1 - 0.20, pas * 0.47, 1.06)
                else:
                    couchee(x, z0 + 0.20 + r.uniform(0, 0.06), z1 - 0.20, pas * 0.47, 1.02)
        return faire

    def rabat(cx, sorte):
        def faire(A, c):
            coul = {"pistolet": (0.33, 0.205, 0.095), "fusil": (0.085, 0.092, 0.036), "calibre12": (0.040, 0.040, 0.044)}[sorte]
            A.boite(c.a, c.b, mat(A, "carton_" + sorte, "carton", coul, usure=0.6, taches=0.15), 0.03, 2)
            xm, ym = cx, (c.a[1] + c.b[1]) / 2 + 0.1
            clair = mat(A, "clair_" + sorte, "uni", (0.68, 0.45, 0.045), 0.6, crasse=0.4)
            for k in (-1, 0, 1):                                                          # trois balles dessinées sur le rabat
                x = xm + k * 0.85
                for z in (c.a[2] - 0.01, c.b[2] + 0.01):
                    A.boite((x - 0.20, ym - 0.62, z - 0.005), (x + 0.20, ym + 0.18, z + 0.005), clair, 0.0)
                    A.profil([(x - 0.20, ym + 0.22), (x + 0.20, ym + 0.22), (x + 0.12, ym + 0.55), (x, ym + 0.68), (x - 0.12, ym + 0.55)], "z", z - 0.006, 0.012, clair, biseau=0.001)
        return faire
    k = 0
    for sorte in ("pistolet", "fusil", "calibre12"):
        cx = k * PAS
        k += 1
        o.D("d_" + sorte, cartouches(cx, sorte))
        o.P(sorte, (cx - 2.0, 0, -1.5), (cx + 2.0, 1.5, 1.5), None, "north south east west up", avec=("d_" + sorte,), devant=0.2, sans=(sorte + "_rabat",))
        o.P(sorte + "_rabat", (cx - 2.0, 1.5, -1.5), (cx + 2.0, 3.2, -1.36), rabat(cx, sorte), "south north up")
        o.moules[sorte] = cx

    # boîte de carton fermée : kraft à bande jaune, balle dessinée sur le dessus
    cx = k * PAS
    k += 1

    def fermee(A, c, cx=cx):
        (x0, y0, z0), (x1, y1, z1) = c.a, c.b
        m = mat(A, "carton_f", "carton", (0.095, 0.102, 0.040), usure=0.7, taches=0.15)
        A.boite(c.a, c.b, m, 0.06, 2)
        j = mat(A, "bande_f", "uni", (0.66, 0.43, 0.030), 0.6, crasse=0.4, usure=0.2)
        A.boite((x0 - 0.01, 0.55, z0 - 0.01), (x1 + 0.01, 1.20, z1 + 0.01), j, 0.02, 1)
        for i in (-1, 0, 1):
            x = cx + i * 1.05
            A.boite((x - 0.25, y1 - 0.02, -0.35), (x + 0.25, y1 + 0.012, 0.95), j, 0.0)
            A.profil([(x - 0.25, -0.42), (x + 0.25, -0.42), (x + 0.15, -0.85), (x, -1.02), (x - 0.15, -0.85)], "y", y1 - 0.0, 0.012, j, biseau=0.001)
        A.boite((x0 + 0.1, y1 - 0.02, z1 - 0.30), (x1 - 0.1, y1 + 0.008, z1 - 0.26), noir(A), 0.0)
    o.P("fermee", (cx - 2.0, 0, -1.5), (cx + 2.0, 2.0, 1.5), fermee, "north south east west up")
    o.moules["fermee"] = cx

    # caisse à munitions en acier : corps à nervures, couvercle, poignée, loquet
    cx = k * PAS
    k += 1

    def kaki(A):
        return mat(A, "kaki", "tole_peinte", KAKI, ecaille=0.65, usure=1.0, rouille=0.35, bosses=0.12, coulures=0.35, crasse=0.75, sol=(0.0, 1.0))

    def caisse(A, cx=cx):
        m = kaki(A)
        A.boite((cx - 4.0, 0, -2.0), (cx + 4.0, 4.05, 2.0), m, 0.22, 4)
        jaune = mat(A, "jaune_c", "tole_peinte", (0.60, 0.40, 0.045), ecaille=0.6, usure=0.6, rouille=0.0, bosses=0.0, coulures=0.15, crasse=0.6)
        for s, z in ((-1, -2.0), (1, 2.0)):
            cadre(A, "south" if s > 0 else "north", z, cx - 3.6, 0.5, cx + 3.6, 3.7, 0.28, -0.05, 0.10, m, 0.10)
            for i in (-1, 0, 1):                                                          # trois balles au pochoir
                x = cx + i * 1.35
                z0_, z1_ = sorted((z, z + s * 0.012))
                A.boite((x - 0.33, 1.15, z0_), (x + 0.33, 2.35, z1_), jaune, 0.0)
                A.profil([(x - 0.33, 2.45), (x + 0.33, 2.45), (x + 0.20, 2.95), (x, 3.16), (x - 0.20, 2.95)], "z", z0_, 0.012, jaune, biseau=0.001)
        for x in (cx - 4.0, cx + 4.0):
            for z in (-1.0, 1.0):
                A.boite((x - 0.08, 0.5, z - 0.16), (x + 0.08, 3.6, z + 0.16), m, 0.07, 3)
        A.boite((cx - 4.1, 4.0, -2.1), (cx + 4.1, 4.7, 2.1), m, 0.20, 4)
        A.boite((cx - 3.4, 4.62, -1.5), (cx + 3.4, 4.76, 1.5), m, 0.07, 3)
        g = mat(A, "gris_c", "acier", val=0.7, sat=0.15, rouille=0.25, usure=1.0, grain=0.5)
        A.boite((cx + 3.95, 2.2, -0.75), (cx + 4.30, 4.55, 0.75), g, 0.12, 3)
        A.boite((cx + 4.2, 2.5, -0.45), (cx + 4.36, 3.4, 0.45), noir(A), 0.05, 2)
    o.D("d_caisse", caisse)
    o.P("caisse_corps", (cx - 4.0, 0, -2.0), (cx + 4.0, 4.0, 2.0), None, "north south east west", avec=("d_caisse",), sans=("caisse_anse", "caisse_loquet"))
    o.P("caisse_couv", (cx - 4.1, 4.0, -2.1), (cx + 4.1, 4.7, 2.1), None, "north south east west up", avec=("d_caisse",), sans=("caisse_anse",))

    def anse(A, c):
        A.boite((c.a[0], c.b[1] - 0.26, c.a[2]), c.b, mat(A, "gris_c", "acier", val=0.7, sat=0.15, rouille=0.25, usure=1.0, grain=0.5), 0.10, 4)
        A.boite((c.a[0], c.a[1], c.a[2] + 0.1), (c.a[0] + 0.3, c.b[1], c.b[2] - 0.1), mat(A, "gris_c", "acier"), 0.06, 2)
        A.boite((c.b[0] - 0.3, c.a[1], c.a[2] + 0.1), (c.b[0], c.b[1], c.b[2] - 0.1), mat(A, "gris_c", "acier"), 0.06, 2)
    o.P("caisse_anse", (cx - 1.75, 4.7, -0.32), (cx + 1.75, 5.35, 0.32), anse, "north south up", ajour=True)
    o.P("caisse_loquet", (cx + 4.0, 2.2, -0.75), (cx + 4.35, 4.55, 0.75), None, "east north south", avec=("d_caisse",), devant=0.3)
    o.moules["caisse"] = cx

    # caisse de bois à poignées de corde (sous les trois caisses d'acier du plus gros lot)
    cx = k * PAS

    def bois(A, c):
        r = alea("caisse_bois")
        (x0, y0, z0), (x1, y1, z1) = c.a, c.b
        ms = [mat(A, f"planche{i}", "bois_peint", tuple(v * f for v in KAKI), ecaille=e) for i, (f, e) in enumerate(((1.0, 0.7), (0.82, 0.85), (1.2, 0.6)))]
        fer = mat(A, "fer_b", "acier", val=0.5, rouille=0.45, usure=1.0)
        for i in range(3):
            y = y0 + i * 1.40
            for a, b in (((x0, y + 0.03, z0), (x1, y + 1.36, z0 + 0.4)), ((x0, y + 0.03, z1 - 0.4), (x1, y + 1.36, z1))):
                A.boite(a, b, ms[r.randrange(3)], 0.10, 3, "x")
            for a, b in (((x0, y + 0.03, z0 + 0.3), (x0 + 0.4, y + 1.36, z1 - 0.3)), ((x1 - 0.4, y + 0.03, z0 + 0.3), (x1, y + 1.36, z1 - 0.3))):
                A.boite(a, b, ms[r.randrange(3)], 0.10, 3, "z")
        A.boite((x0 + 0.2, 0.1, z0 + 0.2), (x1 - 0.2, 4.0, z1 - 0.2), noir(A), 0)
        for i in range(5):
            z = z0 - 0.1 + i * (z1 - z0 + 0.2) / 5
            A.boite((x0 - 0.1, 4.05, z + 0.03), (x1 + 0.1, y1, z + (z1 - z0 + 0.2) / 5 - 0.03), ms[i % 3], 0.10, 3, "x")
        for x in (x0 + 1.6, x1 - 1.6):
            for f, z in (("north", z0), ("south", z1)):
                A.boite(*sur(f, z, x - 0.42, 0.05, x + 0.42, 4.6, -0.1, 0.08), fer, 0.05, 2, "y")
                boulons(A, f, z, (x,), (0.7, 2.1, 3.5), 0.17, fer, 0.12, "rond", e=0.08)
            A.boite((x - 0.42, y1 - 0.05, z0 - 0.08), (x + 0.42, y1 + 0.06, z1 + 0.08), fer, 0.05, 2, "z")
        co = mat(A, "corde", "corde", (0.36, 0.235, 0.115))
        for f, x in (("w", x0), ("e", x1)):
            s = -1 if f == "w" else 1
            A.tube([(x, 3.0, -1.3), (x + s * 0.25, 2.5, -1.1), (x + s * 0.3, 2.0, 0), (x + s * 0.25, 2.5, 1.1), (x, 3.0, 1.3)], 0.2, co, 12)
    o.P("cbois", (cx - 6.1, 0, -4.1), (cx + 6.1, 4.7, 4.1), bois, "north south east west up", densite={"north": 0.75, "west": 0.75, "east": 0.75, "up": 0.8, "south": 0.8})
    o.moules["cbois"] = cx
    o.reglage = {"accent": 0.6}
    SANS_ANSE = ("caisse_anse",)
    o.modeles = {"loot_ammo_1": [("pistolet", 8.56, 4.36, 22.5)],
                 "loot_ammo_2": [("fusil", 8.35, 4.77, -22.5)],
                 "loot_ammo_3": [("fusil", 9.77, 3.35, 45), ("fermee", 3.35, 12.77, -22.5)],
                 "loot_ammo_4": [("pistolet", 10.0, 11.5, -22.5), ("fermee", 10.0, 6.5, 0), ("fusil", 4.77, 5.35, 45)],
                 "loot_ammo_5": [("calibre12", 10.65, 8.77, -45), ("calibre12", 6.77, 7.35, 45)],
                 "loot_ammo_6": [("caisse", 8.46, 8.3, 22.5)],
                 "loot_ammo_7": [("caisse", 5.5, 12.0, -22.5), ("caisse", 10.5, 4.0, 0, 0.0, ("caisse_anse", "caisse_loquet")), ("caisse", 10.5, 4.0, 0, 4.7)],
                 "loot_ammo_8": [("cbois", 4.89, 13.31, -22.5), ("caisse", 11.11, 7.09, 0, 0.0, ("caisse_loquet",)), ("caisse", 8.81, 2.69, 0, 0.0, ("caisse_anse", "caisse_loquet")),
                                 ("caisse", 8.27, 3.99, 22.5, 4.7, ("caisse_loquet",))]}
    return o
