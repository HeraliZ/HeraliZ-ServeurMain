"""Caisse des emotes : la loge de cabaret (velours rouge profond, laque prune, laiton poli, enseigne EMOTES nette, treillis d'aluminium
ajouré). À lancer après textures_spectacle.py, dont elle garde les dalles et le fond étoilé.
Écrit textures/crate/spectacle.png et spectacle_glow.png."""
from peinture import *
from evenement import pilier

OR, ROSE = (246, 198, 100), rvb(255, 70, 200)


def enseigne(h, w):
    """Peinte d'un seul tenant (14,4 x 3,3 px), rangée ensuite en deux moitiés."""
    x, y = grille(h, w)
    kx, ky = 14.4, 3.3
    X, Y = x * kx, y * ky
    b = np.minimum(np.minimum(X, kx - X), np.minimum(Y, ky - Y))
    c = laque(h, w, rvb(34, 14, 52), 3, .08)
    c = c * (1.2 - .5 * np.abs(y - .5))[..., None]
    c = pose_relief(c, doux(.52, .49, b), laiton(h, w, 4, OR), 3, .6, .3)
    amp = np.zeros((h, w), np.float32)
    for i in range(25):
        for cy in (.26, ky - .26):
            amp = np.maximum(amp, doux(.155, .120, np.hypot(X - (.30 + i * (kx - .6) / 24), Y - cy)))
    for i in range(1, 5):
        for cx in (.30, kx - .30):
            amp = np.maximum(amp, doux(.155, .120, np.hypot(X - cx, Y - (.26 + i * (ky - .52) / 5))))
    c = mel(c, rvb(255, 244, 206), amp)
    l = rvb(255, 214, 130) * (np.clip(amp * .75 + flou(amp, 4) * .5, 0, 1))[..., None]
    t = Dessin(h, w).texte("EMOTES", .5, .5, .36, .56, .05).m()
    e = Dessin(h, w).etoile(.125, .5, .21).etoile(.875, .5, .21).m()
    halo = np.clip(flou(t, 12) * 1.5, 0, 1)
    c = c + ROSE * (halo * .45 * (1 - t))[..., None]
    c = mel(c, rvb(255, 214, 246), t)
    c = pose_relief(c, e, laiton(h, w, 5, (255, 214, 120)), 2.5, .5, .4)
    return c, l + ROSE * (t * .70 + halo * .28)[..., None] + rvb(255, 200, 90) * (e * .30)[..., None]


def cadenas(h, w):
    x, y = grille(h, w)
    c = laque(h, w, rvb(206, 26, 140), 6, .12)
    b = np.minimum(np.minimum(x, 1 - x), np.minimum(y, 1 - y))
    c = pose_relief(c, doux(.075, .068, b), laiton(h, w, 7, OR), 3, .5, .3)
    e = Dessin(h, w).etoile(.5, .34, .20).m()
    return pose_relief(c, e, laiton(h, w, 8, (255, 214, 120)), 3, .5, .4), rvb(255, 200, 90) * (e * .3)[..., None]


def grille_hp(h, w):
    x, y = grille(h, w)
    r = np.hypot(x - .5, y - .5) * 2
    c = np.ones((h, w, 3), np.float32) * rvb(46, 44, 54)
    m = doux(.42, .30, np.hypot((x * 22) % 1 - .5, (y * 22 + .5 * (np.floor(x * 22) % 2)) % 1 - .5))
    c = c * (1 - .72 * m * (r < .88))[..., None]
    return pose_relief(c, doux(.035, .025, np.abs(r - .92)), rvb(150, 154, 166), 2, .4, .3)


def facettes(h, w):
    """Boule à facettes : vingt miroirs sur le tour, dix de haut, chacun son reflet (blanc, rose, bleu ciel, violet)."""
    x, y = grille(h, w)
    nx, ny = 20, 10
    i, j = np.floor(x * nx).astype(int), np.floor(y * ny).astype(int)
    rg = np.random.default_rng(5)
    tons = np.stack([rvb(232, 238, 250), rvb(232, 238, 250), rvb(255, 176, 230), rvb(176, 226, 255), rvb(206, 188, 255)])
    v, k = rg.uniform(.34, 1.0, (ny, nx)), rg.integers(0, 5, (ny, nx))
    u, t = x * nx - i, y * ny - j
    c = tons[k[j, i]] * (v[j, i] * (1.16 - .42 * t + .10 * u))[..., None]
    e = np.minimum(np.minimum(u, 1 - u), np.minimum(t, 1 - t))
    ec = (rg.random((ny, nx)) > .88)[j, i] * doux(.06, .14, e)
    c = mel(mel(c, rvb(44, 42, 58), doux(.12, .05, e)), 1.0, ec)
    return c, np.ones((h, w, 3), np.float32) * (ec * .7)[..., None]


def main(dossier=None):
    a = Atlas().garde("spectacle", "DECAL_A", "INTERIOR", "DARK", "WHITE")
    h, w = a.taille("MAIN")
    x, y = grille(h, w)
    a.pose("MAIN", drape(h, w, rvb(206, 16, 46), 1, 22, .62, .02, rvb(248, 74, 100)))
    b = np.ones(a.taille("SPECIAL") + (3,), np.float32)                              # néon : rose franc, cœur moins brûlé qu'un blanc pur
    a.pose("SPECIAL", b * rvb(255, 150, 226), lueur=b * rvb(120, 44, 96))
    a.pose("MAIN2", laque(*a.taille("MAIN2"), rvb(58, 22, 88), 2, .10))
    a.pose("TRIM", laiton(*a.taille("TRIM"), 3, OR))
    a.pose("ACCENT", laiton(*a.taille("ACCENT"), 9, (214, 220, 230), .03))
    c, l = enseigne(128 * D, 512 * D)
    a.pose((512, 512, 256, 128), c[:, :256 * D], lueur=l[:, :256 * D])
    a.pose((512, 640, 256, 128), c[:, 256 * D:], lueur=l[:, 256 * D:])
    c, l = facettes(*a.taille("GEM"))
    a.pose("GEM", c, lueur=l)
    c, l = cadenas(*a.taille("LOCK"))
    a.pose("LOCK", c, lueur=l)
    a.pose((256, 768, 128, 128), grille_hp(128 * D, 128 * D))
    c, m = pilier(256 * D, 64 * D)
    a.pose((384, 768, 64, 256), c, m)
    a.ecrire("spectacle", dossier)


if __name__ == "__main__":
    main()
