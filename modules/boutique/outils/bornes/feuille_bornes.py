"""Feuille commune des quatre machines à sous : textures/machine/bornes.png (1024 x 1024) et son calque lumineux (256 x 256).

En haut (256 lignes) : ce que toutes partagent (laiton, chrome, émail noir, ampoule, pupitre, boutons, vinyle des tabourets).
Dessous, une colonne de 256 par machine : flanc, montant, façade éclairée sous le pupitre, enseigne du dessus, matières.
Les rectangles sont ceux de Bornes.java : les changer ensemble.

    python feuille_bornes.py DOSSIER_RENDUS DOSSIER_TEXTURES
"""
import math
import sys

import numpy as np

import dessin2d as d2
from dessin2d import ACIER, LAITON, NOIR, OR, Relief, rgb

# ---- rectangles partagés avec Bornes.java
R = dict(
    laiton=(0, 0, 64, 64), chrome=(64, 0, 64, 64), noir=(128, 0, 64, 64), acier=(192, 0, 64, 64), bande=(0, 64, 256, 16), bande_noire=(0, 80, 256, 16),
    ampoule=(0, 96, 64, 64), petit_a=(64, 96, 48, 48), petit_b=(112, 96, 48, 48), petit_c=(160, 96, 48, 48), cercle=(208, 96, 48, 48),
    pupitre=(256, 0, 512, 80), pupitre_face=(256, 80, 512, 112), bas=(256, 192, 512, 64), haut=(0, 192, 256, 64), vinyle=(768, 0, 128, 128), vinyle_cote=(768, 128, 256, 32),
    liquide=(896, 0, 64, 128), blanc=(960, 0, 64, 64), peinture=(768, 160, 256, 96), sombre=(960, 64, 64, 64),
)
COLONNES = ("rotten", "olympe", "loup", "niche")


def region(i):
    x = 256 * i
    return dict(flanc=(x, 256, 128, 448), montant=(x + 128, 256, 48, 448), mat_a=(x + 176, 256, 80, 224), mat_b=(x + 176, 480, 80, 224), facade=(x, 704, 256, 208), enseigne=(x, 912, 256, 112))


# ====================================================================== pièces communes
def reflets(r, k=0.30):
    """Longs reflets en biais, pour qu'une grande face de métal ne soit jamais plate."""
    u = (r.X / r.w * 0.8 + r.Y / r.h * 0.6)
    r.c *= (1 + k * np.sin(u * 9.0 + 0.6) * np.sin(u * 4.1 + 1.9) + k * 0.5)[..., None]
    return r


def laiton():
    r = Relief(64, 64, 0xEDBE58, 1, 0.25)
    c, g = reflets(r).grain(0.05, 40, 1).rayures(5, 1, 0.04).rendre()
    # laiton poli, assez clair pour rester doré une fois éclairé par le jeu
    k = c[..., :3].mean(-1, keepdims=True)
    c[..., :3] = (rgb(0xFFCB62) * (k / k.mean()) * 0.92).clip(0, 1)
    return c, g


def chrome():
    r = Relief(64, 64, 0xDDE3EA, 1, 0.12)
    return reflets(r, 0.22).grain(0.04, 50, 2).rendre()


def noir():
    r = Relief(64, 64, NOIR, 0, 0.30)
    return r.grain(0.12, 30, 3, 0.2).rendre()


def acier():
    r = Relief(64, 64, 0x6A7076, 0.8, 0.45)
    return r.grain(0.12, 20, 4, 0.3).rayures(10, 2, 0.05).rendre()


def bande(c, metal=1, rug=0.22):
    """Jonc : demi-rond vu de face."""
    r = Relief(256, 16, c, metal, rug)
    r.bosse(r.rect(-4, 1, 260, 15, 6), 7, 7.0, True)
    r.grain(0.05, 40, 5)
    return r.rendre(creux=0.2)


def ampoule():
    """Ampoule ronde chaude dans sa douille de laiton."""
    r = Relief(64, 64, 0xFFD890, 0, 0.05)
    r.alpha(r.rond(32, 32, 30))
    r.bosse(r.rond(32, 32, 30), 5, 5, True, coul=LAITON, metal=1, rug=0.2)
    r.bosse(r.rond(32, 32, 23), -5, 2.5)
    c, _ = r.rendre(0.65, 0.45, 0.2, 0.30)
    y, x = np.mgrid[0:64, 0:64].astype(np.float32)
    q = np.hypot(x - 31.5, y - 31.5) / 22.0
    k = np.clip((1 - q) * 22, 0, 1)[..., None]
    v = np.interp(q, (0, 0.35, 0.75, 1.0), (1.0, 0.95, 0.74, 0.50))[..., None] * np.array([1.0, 0.82, 0.50], np.float32)
    v = v + (np.exp(-(np.hypot(x - 25, y - 24) / 4.5) ** 2) * 0.5)[..., None]
    c[..., :3] = c[..., :3] * (1 - k) + v * 0.80 * k
    g = v * np.interp(q, (0, 0.5, 1.0), (0.95, 0.80, 0.48))[..., None] * k
    # la lumiere chaude deborde un peu sur la douille
    g = g + (np.clip(1 - np.abs(q - 1.10) / 0.22, 0, 1) * 0.16)[..., None] * np.array([1.0, 0.72, 0.34], np.float32) * c[..., 3:]
    return c.clip(0, 1), g.clip(0, 1).astype(np.float32)


def petit(coul, signe):
    """Petit bouton carré éclairé."""
    r = Relief(48, 48, NOIR, 0, 0.3)
    r.bosse(r.rect(1, 1, 47, 47, 6), 3, 3, coul=0xB9BEC4, metal=1, rug=0.2)
    r.bosse(r.rect(5, 5, 43, 43, 5), -3, 2)
    t = r.rect(6.5, 6.5, 41.5, 41.5, 5)
    r.peint(t, coul, 0, 0.15)
    r.bosse(t, 5, 6, True)
    if signe == "i":
        s = np.minimum(r.rond(24, 15.5, 2.8), r.rect(21.6, 20.5, 26.4, 34, 1))
    elif signe == "+":
        s = np.minimum(r.rect(21.6, 14, 26.4, 34, 1), r.rect(14, 21.6, 34, 26.4, 1))
    else:
        s = r.rect(14, 21.6, 34, 26.4, 1)
    r.peint(s, 0xFFFFFF)
    c, _ = r.rendre()
    g = r._k(t)[..., None] * rgb(coul) * 0.55
    k = r._k(s)[..., None]
    g = g * (1 - k) + k * 0.9
    return c, d2.reduire(g.astype(np.float32), 48, 48)


def pupitre():
    """Dessus du pupitre : tôle brossée noire, filet de laiton, fente à capsules éclairée."""
    r = Relief(512, 80, 0x23262A, 0.25, 0.35)
    r.grain(0.10, 60, 7, 0.3)
    e = r.rect(6, 6, 506, 74, 10)
    r.bosse(np.abs(e) - 1.5, 1.6, 1.5, True, coul=LAITON, metal=1, rug=0.2)
    for x, l in ((77, 60), (404, 66)):
        r.bosse(r.rond(x, 44, l * 0.72), -1.2, 2)
    return r.rayures(24, 4, 0.05).usure(0.3).rendre()


def pupitre_face():
    """Face du pupitre : émail noir, cadre de laiton, bande de danger propre au centre, deux serrures."""
    r = Relief(512, 112, 0x1C1F23, 0.1, 0.28)
    r.grain(0.08, 60, 8, 0.3)
    e = r.rect(7, 7, 505, 105, 8)
    r.bosse(np.abs(e) - 2.2, 2.4, 2.2, True, coul=LAITON, metal=1, rug=0.2)
    p = r.rect(150, 34, 362, 78, 6)
    r.bosse(p, -2.0, 1.5)
    s = ((r.X + r.Y) % 26) - 13
    r.peint(np.maximum(p + 2, -s), 0xF2B414, 0, 0.35, doux=0.5)
    r.peint(np.maximum(p + 2, s), 0x17181A, 0, 0.35, doux=0.5)
    r.bosse(np.abs(p) - 1.2, 1.4, 1.2, True, coul=LAITON, metal=1, rug=0.2)
    for x in (70, 442):
        r.bosse(r.rond(x, 56, 17), 3, 3, coul=0xBFC5CB, metal=1, rug=0.2)
        r.bosse(r.rond(x, 56, 11), -2, 1.5)
        r.peint(r.trait(x, 50, x, 62, 1.8), 0x050505, 0, 0.8)
    r.rivets([(26, 22), (26, 90), (486, 22), (486, 90), (130, 56), (382, 56)], 3.6, 2.4, coul=LAITON, metal=1, rug=0.25)
    return r.rayures(20, 5, 0.05).usure(0.35).rendre()


def bas():
    """Traverse sous l'écran : deux haut-parleurs perforés, plaque de laiton gravée d'un as de pique."""
    r = Relief(512, 64, 0x1C1F23, 0.1, 0.26)
    r.grain(0.08, 60, 9, 0.3)
    for x0, x1 in ((24, 196), (316, 432)):
        p = r.rect(x0, 13, x1, 51, 5)
        r.bosse(p, -2, 1.5)
        r.bosse(np.abs(p) - 1.0, 1.3, 1.0, True, coul=LAITON, metal=1, rug=0.2)
        u, v = (r.X - x0) % 8 - 4, (r.Y - 13 + 0.5) % 7.6 - 3.8
        u2 = np.where(((r.Y - 13 + 0.5) // 7.6) % 2 == 0, u, (r.X - x0 + 4) % 8 - 4)
        t = np.maximum(np.hypot(u2, v) - 2.2, p + 4)
        r.bosse(t, -2.0, 1.0)
        r.peint(t, 0x040405, 0, 0.9)
    q = r.rect(222, 11, 290, 53, 5)
    r.bosse(q, 2, 2, coul=LAITON, metal=1, rug=0.25)
    r.bosse(np.abs(q + 4) - 0.6, -0.8, 0.6)
    # as de pique
    cx, cy = 256, 32
    s = np.minimum(r.rond(cx - 5.5, cy + 2.5, 6.2), r.rond(cx + 5.5, cy + 2.5, 6.2))
    tri = np.maximum(np.abs(r.X - cx) * 0.80 + (cy + 3 - r.Y) * 0.62 - 9.4, r.Y - cy - 4)
    s = np.minimum(np.minimum(s, tri), np.maximum(np.abs(r.X - cx) - (r.Y - cy - 3) * 0.55, np.maximum(r.Y - cy - 13, cy + 2 - r.Y)))
    r.bosse(s, -1.6, 1.0)
    r.peint(s, 0x17181A, 0, 0.4)
    r.rivets([(10, 32), (208, 32), (304, 32)], 3.0, 2.0, coul=LAITON, metal=1, rug=0.25)
    return r.rayures(20, 6, 0.05).usure(0.3).rendre()


def haut():
    r = Relief(256, 64, 0x1C1F23, 0.1, 0.26)
    r.grain(0.08, 60, 10, 0.3)
    e = r.rect(-10, 7, 266, 57, 1)
    r.bosse(np.abs(e) - 1.8, 2.2, 1.8, True, coul=LAITON, metal=1, rug=0.2)
    return r.rayures(10, 7, 0.05).usure(0.3).rendre()


CUIR = 0x7A4326


def cuir(r, graine):
    """Cuir brun patiné : grain fin, creux plus sombres."""
    r.c *= (0.86 + 0.28 * d2.bruit(r.z.shape[0], r.z.shape[1], 26 * r.ss, graine, 4))[..., None]
    r.z += 0.20 * d2.bruit(r.z.shape[0], r.z.shape[1], 2.2 * r.ss, graine + 1, 2)
    return r


def vinyle():
    """Assise de tabouret : cuir brun matelassé, passepoil et clous de laiton."""
    r = Relief(128, 128, CUIR, 0, 0.36)
    r.bosse(r.rond(64, 64, 62), 9, 26, True)
    for k in range(8):
        a = math.pi / 4 * k
        r.bosse(r.trait(64 + 9 * math.cos(a), 64 + 9 * math.sin(a), 64 + 50 * math.cos(a), 64 + 50 * math.sin(a), 0.6), -2.6, 4.0)
    r.bosse(np.abs(r.rond(64, 64, 51)) - 1.7, 2.2, 1.7, True, coul=0x4A2412)
    cuir(r, 11)
    r.rivets([(64 + 57 * math.cos(math.radians(a)), 64 + 57 * math.sin(math.radians(a))) for a in range(0, 360, 20)], 2.1, 1.7, coul=LAITON, metal=1, rug=0.2)
    r.rivets([(64, 64)], 5, 4, coul=0x5A2E18)
    return r.rendre()


def vinyle_cote():
    r = Relief(256, 32, CUIR, 0, 0.36)
    r.bosse(r.rect(-9, 1, 265, 24, 10), 6, 9, True)
    cuir(r, 12)
    r.bosse(r.rect(-9, 25, 265, 31, 2), 3, 3, True, coul=LAITON, metal=1, rug=0.2)
    r.rivets([(8 + 16 * i, 21.5) for i in range(16)], 1.7, 1.4, coul=LAITON, metal=1, rug=0.2)
    return r.rendre()


def liquide():
    """Tube de liquide toxique : dégradé cylindrique, bulles, reflet vertical."""
    h, w = 128, 64
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    u = x / w * 2 - 1
    f = np.sqrt(np.clip(1 - (u * 0.92) ** 2, 0, 1))
    n = d2.bruit(h, w, 26, 21, 4)
    c = rgb(0x1F8A12) * (0.10 + 0.90 * f ** 2.0)[..., None] * (0.55 + 0.8 * n)[..., None]
    q = np.random.RandomState(5)
    for _ in range(26):
        bx, by, br = q.uniform(8, 56), q.uniform(4, 124), q.uniform(1.6, 5)
        d = np.hypot(x - bx, y - by)
        a = np.clip(1 - np.abs(d - br) / 1.0, 0, 1) * 0.7 + np.clip(1 - np.hypot(x - bx + br * 0.4, y - by + br * 0.4) / (br * 0.4), 0, 1) * 0.6
        c += a[..., None] * rgb(0xD8FFA0)
    g = c * (0.45 + 0.55 * f)[..., None]
    c = c + (np.exp(-((u + 0.45) / 0.10) ** 2) * 0.55)[..., None] + (np.exp(-((u - 0.62) / 0.06) ** 2) * 0.20)[..., None]
    return c.clip(0, 1), g.clip(0, 1)


def bois_verni(w, h, graine=13, clair=0x8E4A22, fonce=0x4A2110):
    """Bois verni (acajou) : longues veines horizontales, reflet doux."""
    r = Relief(w, h, clair, 0, 0.18)
    H, W = r.z.shape
    n = d2.bruit(H, W, 0.5 * W, graine, 4)
    y, x = np.mgrid[0:H, 0:W].astype(np.float32)
    v = 0.5 + 0.5 * np.sin(y / r.ss * 0.75 + 9 * n + 0.8 * np.sin(x / W * 6))
    f = d2.bruit(H, max(8, W // 14), 5 * r.ss, graine + 5, 4)
    f = np.asarray(d2.Image.fromarray(f).resize((W, H), d2.Image.BICUBIC))
    k = np.clip(0.60 * v + 0.65 * f - 0.18, 0, 1)[..., None]
    r.c = rgb(fonce) + (rgb(clair) - rgb(fonce)) * k
    return r


def peinture():
    r = bois_verni(256, 96)
    for y in (0, 48):
        r.bosse(r.rect(-9, y + 4, 265, y + 44, 4), 3, 4)
    return r.rendre()


# ====================================================================== flanc commun (émail de couleur, cadre de laiton)
def flanc(coul, coul2, motif=None, graine=1, metal=0.0):
    """Grand côté de la borne : tôle peinte emboutie, joncs de laiton, ouïes en bas, motif au centre."""
    r = Relief(128, 448, coul, metal, 0.28)
    r.grain(0.10, 70, graine, 0.5)
    r.bosse(np.abs(r.rect(6, 6, 122, 442, 8)) - 1.5, 1.8, 1.5, True, coul=LAITON, metal=1, rug=0.2)
    p = r.rect(15, 16, 113, 300, 10)
    r.bosse(p, 2.6, 4)
    r.peint(p + 5, coul2, 0, 0.3)
    r.bosse(np.abs(p + 5) - 0.9, 1.2, 0.9, True, coul=LAITON, metal=1, rug=0.2)
    if motif:
        motif(r)
    q = r.rect(15, 312, 113, 432, 8)
    r.bosse(q, 2.2, 3.5)
    for i in range(6):
        o = r.rect(30, 334 + i * 14, 98, 340 + i * 14, 3)
        r.bosse(o, -3.5, 2.5)
        r.peint(o + 1, 0x050506, 0, 0.8)
    r.rivets([(11, 11), (117, 11), (11, 306), (117, 306), (11, 437), (117, 437), (22, 320), (106, 320), (22, 424), (106, 424)], 2.6, 1.9, coul=LAITON, metal=1, rug=0.25)
    return r.rayures(26, graine + 3, 0.05).usure(0.35, graine=graine).rendre()


def montant(coul, graine=1, accent=LAITON):
    """Montant de façade : tôle peinte, jonc de laiton de chaque côté, vis."""
    r = Relief(48, 448, coul, 0, 0.26)
    r.grain(0.10, 60, graine, 0.4)
    r.bosse(r.rect(9, 5, 39, 443, 5), 2.6, 4)
    for x in (4, 44):
        r.bosse(r.rect(x - 2.4, -5, x + 2.4, 453, 2), 2.4, 2.4, True, coul=accent, metal=1, rug=0.2)
    return r.rayures(10, graine, 0.05).usure(0.35, graine=graine).rendre()


def cadre_facade(img, glow, k=1.0):
    """Façade éclairée : l'image derrière une vitre, dans un cadre de laiton riveté."""
    r = Relief(256, 208, 0x1C1F23, 0.1, 0.28)
    r.grain(0.08, 60, 15, 0.3)
    v = r.rect(20, 19, 236, 189, 8)
    r.bosse(np.abs(r.rect(6, 6, 250, 202, 6)) - 1.6, 1.8, 1.6, True, coul=LAITON, metal=1, rug=0.2)
    r.bosse(np.abs(v - 4) - 4.0, 4.5, 4.0, True, coul=LAITON, metal=1, rug=0.22)
    r.rivets([(13, 13), (243, 13), (13, 195), (243, 195), (128, 12.5), (128, 196), (12.5, 104), (243.5, 104)], 3.0, 2.0, coul=LAITON, metal=1, rug=0.25)
    c, _ = r.rendre()
    a = d2.reduire(r._k(v), 256, 208)[..., None]
    im = d2.reduire(img, 220, 174).clip(0, 1)
    gl = d2.reduire(glow, 220, 174).clip(0, 1)
    f, g = np.zeros((208, 256, 3), np.float32), np.zeros((208, 256, 3), np.float32)
    f[17:191, 18:238] = im
    g[17:191, 18:238] = gl
    # ombre du cadre sur la vitre et reflet franc en biais
    om = np.clip(1 - np.abs(d2.reduire(np.clip(-v, 0, 14), 256, 208)) / 14, 0, 1)[..., None]
    f = f * (1 - 0.6 * om)
    y, x = np.mgrid[0:208, 0:256].astype(np.float32)
    s = x + y * 0.55
    f = f + ((np.clip(1 - np.abs(s - 120) / 22, 0, 1) * 0.05) + (np.clip(1 - np.abs(s - 158) / 7, 0, 1) * 0.045))[..., None]
    c[..., :3] = c[..., :3] * (1 - a) + f.clip(0, 1) * a
    return c, (g * a * k).clip(0, 1)


# ====================================================================== Rotten
def rotten(A, reg, rendus):
    import symboles2d as s2
    v1, v2 = 0x3F5A2A, 0x33491F

    def motif(r):
        t = d2.reduire(s2.biohazard_masque(300, 0.94), 92 * r.ss, 92 * r.ss)
        m = np.zeros_like(r.z)
        y, x = int(70 * r.ss), int(18 * r.ss)
        m[y:y + t.shape[0], x:x + t.shape[1]] = t
        e = r.masque(m)
        r.bosse(e, 1.8, 1.6)
        r.peint(e, 0xF2C218, 0, 0.3)
        r.peint(r.texte("ZONE 13", 64, 196, 15), 0xF2E6C0, 0, 0.4)
        b = r.rect(22, 222, 106, 250, 3)
        s = ((r.X + r.Y) % 22) - 11
        r.peint(np.maximum(b, -s), 0xF2B414, 0, 0.35)
        r.peint(np.maximum(b, s), 0x17181A, 0, 0.35)
    A.pose(reg["flanc"], *flanc(v1, v2, motif, 31))
    A.pose(reg["montant"], *montant(v1, 32))
    # matière a : tôle peinte unie ; matière b : bandes de danger
    r = Relief(80, 224, v1, 0, 0.3)
    A.pose(reg["mat_a"], *r.grain(0.10, 40, 33, 0.4).rayures(12, 9, 0.05).rendre())
    r = Relief(80, 224, 0xF2B414, 0, 0.35)
    s = ((r.X + r.Y) % 40) - 20
    r.peint(s, 0x17181A, 0, 0.35)
    A.pose(reg["mat_b"], *r.grain(0.08, 40, 34, 0.3).rayures(14, 10, 0.05).rendre())
    A.pose(reg["facade"], *cadre_facade(*s2.cuve(rendus)))
    # enseigne : disque « danger biologique » en néon vert, et un manomètre
    c, g = np.zeros((112, 256, 4), np.float32), np.zeros((112, 256, 3), np.float32)
    a, b = s2.neon_biohazard(112)
    c[:, :112], g[:, :112] = a, b
    a, b = s2.manometre(64)
    c[4:68, 120:184], g[4:68, 120:184] = a, b
    A.pose(reg["enseigne"], c, g)


# ====================================================================== Olympe
def olympe(A, reg, rendus):
    import symboles2d as s2
    c, g = s2.flanc_marbre()
    A.pose(reg["flanc"], c, g)
    A.pose(reg["montant"], *s2.colonne_cannelee(48, 448))
    A.pose(reg["mat_a"], *s2.marbre(80, 224))
    A.pose(reg["mat_b"], *s2.frise_grecque(80, 224))
    A.pose(reg["facade"], *cadre_facade(*s2.portes(rendus)))
    A.pose(reg["enseigne"], *s2.fronton(256, 112))


def main():
    rendus, textures = sys.argv[1], sys.argv[2]
    A = d2.Atlas(1024)
    A.c[..., :3] = 0.10
    for n, f in (("laiton", laiton), ("chrome", chrome), ("noir", noir), ("acier", acier), ("bande", lambda: bande(LAITON)), ("bande_noire", lambda: bande(0x24272B, 0.1, 0.25)), ("ampoule", ampoule),
                 ("petit_a", lambda: petit(0xE8A81E, "i")), ("petit_b", lambda: petit(0x2F6FE0, "-")), ("petit_c", lambda: petit(0x2F6FE0, "+")), ("pupitre", pupitre), ("pupitre_face", pupitre_face),
                 ("bas", bas), ("haut", haut), ("vinyle", vinyle), ("vinyle_cote", vinyle_cote), ("liquide", liquide), ("peinture", peinture)):
        A.pose(R[n], *f())
    A.c[0:64, 960:1024, :3] = 1
    A.g[0:64, 960:1024] = 1
    A.c[64:128, 960:1024, :3] = 0.035
    fns = dict(rotten=rotten, olympe=olympe)
    try:
        import feuille_bornes_suite as fs
        fns.update(loup=fs.loup, niche=fs.niche)
    except ImportError:
        pass
    for i, n in enumerate(COLONNES):
        if n in fns:
            try:
                fns[n](A, region(i), rendus)
            except FileNotFoundError as e:
                print("colonne %s laissée vide : %s" % (n, e))
    # la lumière du jeu retire un quart à une moitié : la feuille est éclaircie d'autant (fronts à 0,74, côtés à 0,5)
    m = A.c[..., :3]
    A.c[..., :3] = np.where(m < 0.5, m * 1.30, 0.65 + (m - 0.5) * 0.70).clip(0, 1)
    A.ecrire(textures + "/bornes.png", textures + "/bornes_glow.png", (256, 256))


if __name__ == "__main__":
    main()
