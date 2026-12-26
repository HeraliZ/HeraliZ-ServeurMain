"""Caisse de Noël : sapin aux aiguilles nettes, neige posée sur le bord des branches (peinte : plus de boudins blancs), papiers cadeaux
satinés, laiton poli. Écrit textures/crate/noel.png et noel_glow.png."""
from peinture import *

OR = (246, 198, 96)


def aiguilles(h, w):
    """Bande d'un étage : en haut de l'image le dessous de la branche, à 14 % le bord, en bas le sommet de l'étage. Des rameaux garnis
    d'aiguilles des deux côtés, posés comme des tuiles : la pointe de l'un couvre la base du suivant."""
    im = Image.new("RGB", (w, h), (7, 28, 18))
    d = ImageDraw.Draw(im)
    rg = np.random.default_rng(4)
    rangs = 15
    for r in range(rangs + 2):
        n = 19
        for i in range(n):
            x = (i + .5 * (r % 2) + rg.uniform(-.28, .28)) * w / n
            y = h * (.10 + (r + rg.uniform(-.2, .2)) * .98 / rangs) + 60
            a, L = rg.normal(0, .20), rg.uniform(118, 158)
            q, bleu = rg.uniform(.76, 1.18), rg.uniform(-.5, .5)
            for ox in (-w, 0, w):
                X = x + ox
                if not -90 < X < w + 90:
                    continue
                bout = (X + np.sin(a) * L * .55, y - np.cos(a) * L)
                d.line([(X, y), bout], fill=(int(74 * q), int(58 * q), int(34 * q)), width=4)
                for k in range(15):
                    t = (k + .4) / 15
                    px, py = X + (bout[0] - X) * t, y + (bout[1] - y) * t
                    l = 27 * (1 - .55 * t ** 1.6)
                    for sg in (-1, 1):
                        b_ = a + sg * (.98 - .42 * t)
                        c = np.array([10 + 34 * t, 70 + 82 * t, 38 + 34 * t + 12 * bleu]) * q * (1.12 if sg < 0 else .82)
                        d.line([(px, py), (px + np.sin(b_) * l, py - np.cos(b_) * l * 1.5)], fill=tuple(int(max(0, min(255, z))) for z in c), width=4)
    c = np.asarray(im, np.float32) / 255
    x, y = grille(h, w)
    c = c * (1 - .72 * doux(.13, .05, y))[..., None]                               # dessous de la branche
    c = c * (1 - .50 * doux(.55, .98, y))[..., None]                               # à l'ombre de l'étage du dessus
    m1, m2 = bruit(h, w, 4, 12, 7, 3, .5), bruit(h, w, 3, 5, 8, 3)
    lim = np.clip(.268 + (m1 - .5) * .22 + (m2 - .5) * .22, .205, .40)             # la neige ne s'interrompt jamais
    s = doux(0, .016, lim - y) * doux(.118, .136, y)
    g = bruit(h, w, 40, 40, 9, 3)
    ne = np.ones((h, w, 3), np.float32) * rvb(250, 252, 255) * (1 + (g - .5) * .04)[..., None]
    c = c * (1 - .55 * np.clip(np.roll(flou(s, 8), 12, 0) * (1 - s) * 1.7, 0, 1))[..., None]    # ombre de la neige sur les aiguilles
    ne = relief(ne, flou(s, 9) * 15, .62, lum=(-.35, .72, .85))                    # le haut du sapin est en bas de l'image
    return mel(c, ne, s)


def papier(h, w, fond, motif, couleur, g):
    """Papier cadeau satiné, motif en quinconce net."""
    c = laque(h, w, fond, g, .08)
    n = 4
    D_ = Dessin(h, w)
    for i in range(-1, n + 1):
        for j in range(-1, n + 1):
            x, y = (j + .5 + .5 * (i % 2)) / n, (i + .5) / n
            if motif == "etoile":
                D_.etoile(x, y, .062)
            elif motif == "flocon":
                for k in range(3):
                    a = k * np.pi / 3 + np.pi / 6
                    D_.ligne([(x - np.cos(a) * .070, y - np.sin(a) * .070), (x + np.cos(a) * .070, y + np.sin(a) * .070)], .012)
                    for sg in (-1, 1):
                        for t in (-.6, .6):
                            px, py = x + sg * np.cos(a) * .044, y + sg * np.sin(a) * .044
                            D_.ligne([(px, py), (px + sg * np.cos(a + t) * .024, py + sg * np.sin(a + t) * .024)], .009)
    m = D_.m()
    return mel(c, couleur if np.ndim(couleur) == 3 else np.ones_like(c) * couleur, m)


def rayures(h, w):
    x, y = grille(h, w)
    s = doux(-.10, .10, np.sin(2 * np.pi * (x + y) * 4))
    c = mel(np.ones((h, w, 3), np.float32) * rvb(248, 246, 242), rvb(212, 20, 36), s)
    return c * (1 + (bruit(h, w, 3, 3, 21, 3) - .5) * .08)[..., None]


def cadenas(h, w):
    x, y = grille(h, w)
    r = np.hypot(x - .5, y - .5)
    c = np.ones((h, w, 3), np.float32) * rvb(206, 22, 38) * (1.2 - .6 * r)[..., None]
    c = pose_relief(c, doux(.478, .470, r) * doux(.405, .415, r), laiton(h, w, 22, OR), 3, .5, .3)
    return c


def main(dossier=None):
    a = Atlas()
    a.pose("MAIN", aiguilles(*a.taille("MAIN")))
    h, w = a.taille("MAIN2")
    n, f = bruit(h, w, 3, 3, 11, 5), bruit(h, w, 60, 60, 12, 3)
    c = mel(np.ones((h, w, 3), np.float32) * rvb(224, 234, 248), rvb(250, 252, 255), doux(.35, .65, n))
    a.pose("MAIN2", relief(c, n * 60 + f * 1.5, .55))
    a.pose("TRIM", papier(*a.taille("TRIM"), rvb(206, 18, 34), "etoile", laiton(*a.taille("TRIM"), 13, (255, 212, 112)), 13))
    a.pose("ACCENT", laiton(*a.taille("ACCENT"), 14, OR))
    a.pose("EMBLEM", papier(*a.taille("EMBLEM"), rvb(18, 122, 62), "flocon", rvb(244, 250, 248), 15))
    a.pose("LOCK", cadenas(*a.taille("LOCK")))
    a.pose("DECAL_A", papier(*a.taille("DECAL_A"), rvb(30, 78, 196), "etoile", rvb(236, 242, 255), 16))
    a.pose("DECAL_B", rayures(*a.taille("DECAL_B")))
    a.pose("INTERIOR", photo("Wood060", *a.taille("INTERIOR"), rvb(112, 74, 46), .9, 1.1, tourne=True))
    h, w = a.taille("GEM")
    a.pose("GEM", laque(h, w, rvb(250, 250, 252), 17, .02))
    a.pose("DARK", laque(*a.taille("DARK"), rvb(30, 26, 32), 18, .02))
    a.pose("SPECIAL", velours(*a.taille("SPECIAL"), rvb(250, 248, 246), 19))
    b = np.ones(a.taille("WHITE") + (3,), np.float32)
    a.pose("WHITE", b, lueur=b)
    a.ecrire("noel", dossier, alpha=False)


if __name__ == "__main__":
    main()
