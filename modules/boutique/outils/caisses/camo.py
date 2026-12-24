"""Caisse Camos : le mur de graffiti (briques franches, fresque « CAMO » aux quatre camouflages, béton propre, cage galvanisée,
bombes de peinture vives). Écrit textures/crate/camo.png et camo_glow.png."""
from peinture import *

FILL, OUTLINE, SHINE = (512, 0, 512, 256), (0, 768, 512, 256), (512, 256, 512, 256)
SOURCE = Path(__file__).resolve().parent / "camo_lettres.png"     # contours des lettres (dessin d'origine de la caisse)


def lettres():
    """Masques des quatre lettres, du contour noir et de son épaisseur violette, des reflets et des coulures."""
    a = Image.open(SOURCE).convert("RGBA")
    r = {}
    for n, (y0, y1) in (("fill", (0, 256)), ("trait", (256, 512)), ("reflet", (512, 768))):
        r[n] = np.asarray(a.crop((0, y0, 512, y1)).resize((512 * D, 256 * D), Image.LANCZOS), np.float32) / 255
    return r


def tigre(h, w):
    x, y = grille(h, w)
    n = bruit(h, w, 4, 6, 3, 4)
    s = np.sin(2 * np.pi * (x * 11 + (n - .5) * 1.5 + .25 * np.sin(y * 9)))
    e = .30 + .55 * bruit(h, w, 5, 9, 4, 2)
    c = mel(np.ones((h, w, 3), np.float32) * rvb(255, 150, 28), np.ones((h, w, 3), np.float32) * rvb(255, 202, 74), doux(.35, .75, n))
    return mel(c, rvb(26, 18, 16), doux(e + .22, e + .32, s))


def arctique(h, w):
    q = 14 * h // 512
    H, W_ = h // q + 1, w // q + 1
    n = bruit(H, W_, 4, 8, 7, 3)
    r = np.random.default_rng(2).uniform(-.07, .07, (H, W_)) + n
    pal = np.stack([rvb(246, 250, 255), rvb(170, 208, 232), rvb(84, 140, 182), rvb(40, 74, 112)])
    k = np.digitize(r, [.44, .53, .62])
    return np.repeat(np.repeat(pal[k], q, 0), q, 1)[:h, :w]


def galaxie(h, w):
    n1, n2 = bruit(h, w, 3, 6, 9, 5, .55), bruit(h, w, 4, 7, 10, 5, .55)
    c = mel(np.ones((h, w, 3), np.float32) * rvb(44, 16, 104), np.ones((h, w, 3), np.float32) * rvb(150, 52, 240), doux(.40, .66, n1))
    c = mel(c, rvb(40, 170, 255), doux(.56, .74, n2) * .85)
    c = mel(c, rvb(255, 120, 220), doux(.64, .78, n1) * .8)
    e = np.random.default_rng(5).random((h, w))
    et = np.clip(flou((e > .9988).astype(np.float32), 1.3) * 22, 0, 1)
    return mel(c, rvb(255, 255, 255), et)


def lave(h, w):
    x, y = grille(h, w)
    rg = np.random.default_rng(8)
    P = rg.random((46, 2))
    q = w / h
    d1, d2 = np.full((h, w), 9.0, np.float32), np.full((h, w), 9.0, np.float32)
    wx, wy = x + (bruit(h, w, 8, 16, 11, 3) - .5) * .05, y + (bruit(h, w, 8, 16, 12, 3) - .5) * .10
    for a, b in P:
        d = np.hypot((wx - a) * q, wy - b)
        d2 = np.where(d < d1, d1, np.minimum(d2, d))
        d1 = np.minimum(d1, d)
    f = d2 - d1
    c = np.ones((h, w, 3), np.float32) * rvb(44, 18, 22) * (.7 + .7 * bruit(h, w, 16, 32, 13, 4))[..., None]
    c = mel(c, rvb(226, 44, 16), np.exp(-(f / .070) ** 1.4))
    return mel(c, rvb(255, 206, 70), np.exp(-(f / .024) ** 1.6))


def fresque(a):
    """Trois couches sur le mur : halo de bombe, liseré blanc et lettres ; contour noir et épaisseur ; reflets et coulures."""
    L = lettres()
    h, w = 256 * D, 512 * D
    x, y = grille(h, w)
    f = L["fill"]
    let = doux(.80, .97, f[..., 3])
    # quelle lettre : la couleur d'origine et la place
    r, g, b = f[..., 0], f[..., 1], f[..., 2]
    px = x * 1024
    k = np.where(px < 288, 0, np.where(px < 488, 1, np.where(px < 744, 2, 3)))
    bleu = (g > r + .04) & (g > .25)
    k = np.where((px >= 480) & (px < 512), np.where(bleu, 1, 2), k)
    k = np.where((px >= 736) & (px < 776), np.where((b > r + .10), 2, 3), k)
    M = (tigre(h, w), arctique(h, w), galaxie(h, w), lave(h, w))
    c = np.zeros((h, w, 3), np.float32)
    for i in range(4):
        c[k == i] = M[i][k == i]
    c = relief(c, flou(let, 9) * 30, .55, brille=.18)                               # lettres bombées
    c = c * (1.10 - .30 * y)[..., None]
    trait = L["trait"]
    tout = np.maximum(let, doux(.4, .8, trait[..., 3]))
    bord = doux(.10, .30, flou(tout, 3.2)) * (1 - tout)                             # liseré blanc
    halo = np.clip(flou(tout, 34) * 1.5, 0, 1) ** 1.3
    grain = np.random.default_rng(3).random((h, w))
    ha = np.clip(halo * .85 - (grain * .30) * (halo < .75), 0, 1) * doux(0, .05, np.minimum(np.minimum(x, 1 - x), np.minimum(y, 1 - y)))
    teinte = mel(np.ones((h, w, 3), np.float32) * rvb(255, 40, 170), np.ones((h, w, 3), np.float32) * rvb(30, 214, 255), doux(.30, .72, x))
    col = mel(teinte, rvb(252, 252, 255), bord)
    al = np.maximum(ha * .80, bord)
    col = mel(col, c, let)
    al = np.maximum(al, let)
    a.pose(FILL, col, al, col * (np.maximum(ha * .55, bord * .35) * (1 - let) + let * .30)[..., None])
    # contour : noir franc, épaisseur violet vif
    lum = trait[..., :3].max(-1)
    ep = mel(np.ones((h, w, 3), np.float32) * rvb(14, 10, 20), np.ones((h, w, 3), np.float32) * rvb(120, 30, 210), doux(.16, .26, lum) * (trait[..., 2] > trait[..., 1] + .08))
    a.pose(OUTLINE, ep, doux(.35, .75, trait[..., 3]))
    # reflets blancs et coulures, sans signature ni flèches jaunes
    s = L["reflet"].copy()
    jaune = (s[..., 0] > .8) & (s[..., 1] > .7) & (s[..., 2] < .55)
    m = s[..., 3] * (1 - np.clip(flou(jaune.astype(np.float32), 3) * 6, 0, 1))
    a.pose(SHINE, s[..., :3], m, s[..., :3] * (m * .5)[..., None])


def grillage(h, w):
    """Mailles galvanisées fines : on voit les bombes derrière."""
    x, y = grille(h, w)
    n = 14
    def fil(t):
        d = np.abs((t * n) % 1 - .5)
        return doux(.075, .045, d), np.sqrt(np.clip(1 - (d / .075) ** 2, 0, 1))
    m1, r1 = fil(x + y)
    m2, r2 = fil(x - y)
    m = np.maximum(m1, m2)
    c = np.ones((h, w, 3), np.float32) * rvb(206, 212, 220) * (.45 + .60 * np.maximum(r1, r2))[..., None]
    return c, m


def panneau(h, w):
    c = laque(h, w, rvb(255, 204, 20), 4, .06)
    x, y = grille(h, w)
    b = np.minimum(np.minimum(x, 1 - x), np.minimum(y, 1 - y))
    noir = rvb(20, 18, 18)
    c = mel(c, noir, doux(.045, .040, b) + doux(.060, .065, b) * doux(.080, .075, b))
    t = Dessin(h, w).texte("PEINTURE", .5, .30, .17, .76, .02).texte("SOUS CLÉ", .5, .56, .13, .62, .03).m()
    c = mel(c, noir, t)
    x0, x1 = .10, .90
    bande = doux(.72, .725, y) * doux(.895, .89, y) * doux(x0, x0 + .005, x) * doux(x1, x1 - .005, x)
    ray = doux(.47, .53, .5 + .5 * np.sin(2 * np.pi * (x * 5 + y * 5)))
    c = mel(c, noir, bande * ray)
    return c * (1 - .16 * bruit(h, w, 5, 5, 9, 4))[..., None]


def cadenas(h, w):
    x, y = grille(h, w)
    c = mel(np.ones((h, w, 3), np.float32) * rvb(255, 40, 160), np.ones((h, w, 3), np.float32) * rvb(110, 60, 255), y)
    r = np.hypot(x - .5, y - .5)
    an = doux(.465, .455, r) * doux(.395, .405, r)
    c = pose_relief(c, an, rvb(240, 242, 248), 3, .5, .35)
    b = Dessin(h, w).rect(.41, .36, .59, .74, .03).rect(.455, .27, .545, .36, .01).m()
    c = pose_relief(c, b, rvb(250, 250, 252), 3, .55, .3)
    for i, t in enumerate((rvb(255, 122, 26), rvb(32, 232, 255), rvb(154, 92, 255))):
        c = mel(c, t, Dessin(h, w).rect(.41, .45 + i * .08, .59, .495 + i * .08).m())
    l = c * (an * .30)[..., None]
    return c, l


def trottoir(h, w):
    """Dalles de béton (8 points par unité, x et z décalés de 8) et taches de peinture au pied de la cage."""
    c = beton(h, w, 3, (186, 186, 184), 4, .004)
    y, x = (np.mgrid[0:h, 0:w] + .5) / D / 8 - 8
    for i, (px, pz, r, t) in enumerate(((14.6, 11.0, 1.15, (255, 43, 214)), (2.4, 14.2, .95, (32, 232, 255)), (13.2, 15.6, .75, (255, 200, 30)), (3.2, 9.0, .55, (154, 92, 255)))):
        d = np.hypot(x - px, y - pz) / r
        an = np.arctan2(y - pz, x - px)
        n = bruit(h, w, 40, 40, 30 + i, 3)
        d = d + (n - .5) * .55 + .16 * np.sin(an * 7 + i) + .12 * np.sin(an * 13 + i * 2)
        m = doux(1.02, .94, d)
        for j in range(7):
            q = np.random.default_rng(50 + i * 10 + j)
            t_, l = q.uniform(0, 6.28), q.uniform(1.3, 2.1) * r
            m = np.maximum(m, doux(.22, .16, np.hypot(x - px - np.cos(t_) * l, y - pz - np.sin(t_) * l) / q.uniform(.6, 1.2)))
        c = mel(c, relief(np.ones_like(c) * rvb(*t), flou(m, 2) * 3, .9, brille=.25), m)
    return c


def main(dossier=None):
    a = Atlas()
    a.pose("MAIN", briques(*a.taille("MAIN"), 5, 24, 10, ((176, 66, 44), (150, 52, 38), (196, 86, 56), (128, 44, 36)), (200, 194, 184), .070))
    fresque(a)
    a.pose("TRIM", beton(*a.taille("TRIM"), 1, (196, 194, 188)))
    c, m = grillage(*a.taille("ACCENT"))
    a.pose("ACCENT", c, m)
    a.pose("EMBLEM", panneau(*a.taille("EMBLEM")))
    c, l = cadenas(*a.taille("LOCK"))
    a.pose("LOCK", c, lueur=l)
    a.pose("INTERIOR", trottoir(*a.taille("INTERIOR")))
    h, w = a.taille("GEM")
    a.pose("GEM", laiton(h, w, 6, (246, 247, 250), .02, 1))
    a.pose("DARK", laque(*a.taille("DARK"), rvb(70, 74, 86), 7, .10))
    h, w = a.taille("SPECIAL")
    x, y = grille(h, w)
    c = laque(h, w, rvb(26, 110, 240), 8, .08)
    f = doux(.30, .24, np.abs((y * 6) % 1 - .5)) * doux(.40, .36, np.abs((x * 4) % 1 - .5))
    a.pose("SPECIAL", relief(c, -flou(f, 2) * 6, .9) * (1 - .55 * f)[..., None])
    b = np.ones(a.taille("WHITE") + (3,), np.float32)
    a.pose("WHITE", b, lueur=b)
    a.ecrire("camo", dossier)


if __name__ == "__main__":
    main()
