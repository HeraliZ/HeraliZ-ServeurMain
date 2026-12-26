"""Les neuf milieux des ghillies : couleurs relevées sur les sols et les feuillages de l'île (photos du jeu), un peu éclaircies pour la lumière des joueurs, et la plante qui
fait reconnaître chacun. Les identifiants viennent de l'ancienne carte et ne changent pas : « cherry » = forêt claire, « badlands » = herbes sèches, « cave » = ruines,
« desert » = sable, « swamp » = rives. Matières : 0, 1, 2 toiles, 3 herbe, 4 feuille, 5 brindille, 6 matière du milieu."""
import colorsys, math, sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'tenues'))
from pix import Rampe
from formes import brin, feuille


def r(h, base=2, doux=1.0):
    """Rampe de six tons autour d'une couleur : les ombres tirent vers le froid et restent colorées, les clairs vers le jaune."""
    c = np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)]) / 255; H, L, S = colorsys.rgb_to_hls(*c); out = []
    for k, d in ((.46, -.02), (.70, -.01), (1, 0), (1.24, .008), (1.47, .014), (1.70, .02)):
        k = 1 + (k - 1) * doux; q = colorsys.hls_to_rgb((H - d) % 1, min(.97, L * k), min(1, S * (1.05 if k < 1 else 1 - .55 * (k - 1)))); out.append('#%02x%02x%02x' % tuple(round(255 * v) for v in q))
    return Rampe(*out, base=base)


# ------------------------------------------------------------------------------------------------ plantes
def point(M, R, x, y, mat, rang=0):
    x, y = int(round(x)), int(round(y))
    if 0 <= x < M.shape[1] and 0 <= y < M.shape[0]: M[y, x] = mat; R[y, x] = rang


def meche(M, R, mats, g):
    """Mèche effilochée : une dizaine de lanières étroites, de longueurs et de hauteurs toutes différentes, qui laissent voir à travers. Jamais de carré."""
    q = np.random.default_rng(g); H, W = M.shape; x = -1.0; i = 0
    while x < W:
        w, y0 = q.uniform(1.4, 3.4), int(q.integers(0, H // 3)); y1 = int(q.integers(H * 6 // 10, H + 6)); d, a, v = q.uniform(-4, 4), q.uniform(0, 6.3), int(q.integers(-1, 2))
        for y in range(y0, min(y1, H)):
            k = (y - y0) / max(1, y1 - y0); l = w * (.45 + .55 * min(1, k * 5)) * (1 - .6 * max(0, k - .6) / .4); u = x + d * k * k + .8 * math.sin(y * .2 + a)
            for j in range(max(1, round(l))): point(M, R, u + j, y, mats[i % len(mats)], v + (1 if j == 0 and l > 1.6 else 0) - (1 if k > .85 else 0))
        x += w * q.uniform(.75, 1.25); i += 1


def touffe_seche(k, M, R):
    """Herbe des milieux clairs : un pied étroit, des brins fins qui s'écartent (la touffe serrée de la forêt y dessine des planches)."""
    q = np.random.default_rng(770 + k)
    for i in range(9): brin(M, R, 8 + i * .7, int(q.integers(0, 16)), 30, (i - 4) * q.uniform(1.0, 2.4), 3 if i % 4 else 5, 1 + (i % 3 == 0), int(q.integers(-1, 2)))


def rameau(M, R, x0, y0, x1, y1, lg, g):
    """Rameau de sapin : tige brune, aiguilles des deux côtés, plus longues au milieu, dessus clair, dessous sombre."""
    n = int(max(abs(x1 - x0), abs(y1 - y0))) + 1; dx, dy = (x1 - x0) / n, (y1 - y0) / n; q = math.hypot(dx, dy) or 1; ux, uy = dx / q, dy / q
    for i in range(n + 1):
        x, y = x0 + dx * i, y0 + dy * i; l = lg * (.55 + .45 * math.sin(math.pi * min(1, .15 + i / n)))
        if (i + g) % 2 == 0:
            for s in (1, -1):
                for j in range(1, int(round(l)) + 1): point(M, R, x + (-uy * s * .85 + ux * .55) * j, y + (ux * s * .85 + uy * .55) * j, 4, (1 if s * ux - uy * s > 0 else 0) - (1 if j == 1 else 0) + (1 if j >= l - .5 else 0))
        point(M, R, x, y, 5, 0)


def sapin_feuilles(k, M, R):
    for a, b, c, d, l in (((11, 28, 11, 3, 5), (4, 24, 1, 8, 3), (18, 25, 21, 10, 3)) if k % 2 == 0 else ((8, 28, 6, 3, 5), (16, 27, 19, 5, 4), (12, 29, 13, 15, 3))): rameau(M, R, a, b, c, d, l, k)


def sapin_tas(k, M, R):
    for i, (a, b, c, d, l) in enumerate(((1, 6, 20, 3 + k, 4), (20, 13, 2, 10 - k, 4), (2, 19, 19, 21 - k, 4))): rameau(M, R, a, b, c, d, l, i + k)


def claire_feuilles(k, M, R):
    """Bouleau : petites feuilles rondes et claires, bien séparées, au bout de tiges fines."""
    q = np.random.default_rng(180 + k)
    for x0, x1 in ((11, 5), (11, 17), (11, 11)):
        for i in range(24): point(M, R, 11 + (x1 - 11) * (1 - i / 24), 4 + i, 5, 0)
    for x, y in ((5, 5), (11, 3), (17, 6), (3, 12), (9, 11), (15, 13), (20, 14), (6, 18), (13, 20), (18, 21), (9, 25)): feuille(M, R, x + q.uniform(-1, 1), y + q.uniform(-1, 1), 5.6, 6.2, q.uniform(-.9, .9), 4 if q.random() < .74 else 6, int(q.integers(-1, 2)), False)


def claire_tas(k, M, R):
    q = np.random.default_rng(190 + k)
    for i in range(13): feuille(M, R, 3 + (i % 4) * 5.4 + q.uniform(-1, 1), 3 + (i // 4) * 5.6 + q.uniform(-1, 1), 5.8, 6.4, q.uniform(-1.4, 1.4), 4 if i % 4 else 6, int(q.integers(-1, 2)), False)


def seche_feuilles(k, M, R):
    """Herbes sèches : épis de paille dressés et feuilles mortes recroquevillées."""
    q = np.random.default_rng(280 + k)
    for i in range(6):
        x, h = 3 + i * 3.1, int(q.integers(0, 9)); brin(M, R, x, h, 29, (x - 10) * q.uniform(.1, .5), 3, 2, int(q.integers(-1, 1))); u = x + (x - 10) * .3
        for j in range(7): point(M, R, u + (j % 2), h + j, 6, 1 - j % 2); point(M, R, u - (j % 2), h + j, 6, 0)
    for x, y, a in ((5, 20, .9), (15, 22, -.7), (10, 26, .2)): feuille(M, R, x, y, 5.5, 8, a + q.uniform(-.2, .2), 4, int(q.integers(-1, 1)), False)


def seche_tas(k, M, R):
    q = np.random.default_rng(290 + k)
    for i in range(7): feuille(M, R, 4 + (i % 3) * 7 + q.uniform(-1, 1), 4 + (i // 3) * 8 + q.uniform(-1, 1), 5.6, 9, q.uniform(-1.4, 1.4), 4 if i % 3 else 6, int(q.integers(-1, 2)), i % 2 == 0)
    for i in range(4): brin(M, R, 3 + i * 5, int(q.integers(0, 6)), 23, q.uniform(-5, 5), 3, 1, 0)


def sable_feuilles(k, M, R):
    """Dunes : touffe d'oyat, brins fins qui partent d'un pied étroit et s'ouvrent en éventail."""
    q = np.random.default_rng(380 + k)
    for i in range(11): brin(M, R, 8.5 + i * .5, int(q.integers(0, 15)), 30, (i - 5) * q.uniform(.9, 2.2), (3, 0, 6, 3, 5)[i % 5], 1 + (i % 3 == 0), int(q.integers(-1, 2)))


def sable_tas(k, M, R):
    meche(M, R, (0, 6, 3, 1), 390 + k)


def rive_feuilles(k, M, R):
    """Rives : longues feuilles de saule qui tombent, et une massette brune une fois sur deux."""
    q = np.random.default_rng(480 + k)
    for x, y, a in ((4, 9, .22), (9, 8, -.05), (14, 10, -.12), (19, 9, -.28), (6, 20, .12), (12, 21, 0), (17, 20, -.15)): feuille(M, R, x + q.uniform(-1, 1), y + q.uniform(-1, 1), 4.2, 16, a, 4, int(q.integers(-1, 2)), False)
    if k % 2 == 0:
        brin(M, R, 11, 9, 30, 0, 3, 1, 0)
        for y in range(0, 10):
            for x in (10, 11, 12): point(M, R, x, y, 6, 1 if x == 10 else (0 if x == 11 else -1))


def rive_tas(k, M, R):
    q = np.random.default_rng(490 + k)
    for i in range(8): feuille(M, R, 3 + i * 2.2, 11 + q.uniform(-4, 4), 4, 15, q.uniform(-.5, .5), 4 if i % 4 else 3, int(q.integers(-1, 2)), False)


def rive_herbe(k, M, R):
    q = np.random.default_rng(470 + k)
    for i in range(8): x = 2 + i * 2.5; brin(M, R, x, int(q.integers(0, 9)), 30, (x - 11) * q.uniform(.05, .35), 3 if i % 3 else 4, 2, int(q.integers(-1, 2)))


def ruine_feuilles(k, M, R):
    """Ruines : chiffons pendus et rameau de lierre ; du brun, du beige et du vert pour ne jamais être tout gris."""
    q = np.random.default_rng(580 + k)
    if k % 2:
        meche(M, R, (6, 0, 1, 2), 580 + k); return
    for i in range(28): point(M, R, 11 + 3 * math.sin(i * .35), i + 1, 5, 0)
    for x, y in ((8, 3), (15, 7), (7, 12), (14, 16), (9, 21), (14, 25)): feuille(M, R, x + q.uniform(-1, 1), y + q.uniform(-1, 1), 8, 7.4, q.uniform(-.5, .5), 4, int(q.integers(-1, 2)), True)


def ruine_tas(k, M, R):
    meche(M, R, ((6, 0, 1, 2), (1, 6, 2, 0), (0, 1, 6, 3))[k], 590 + k); q = np.random.default_rng(599 + k)
    for x, y in ((5, 9), (15, 13)): feuille(M, R, x, y, 7, 6.6, q.uniform(-.5, .5), 4, 0, True)


def neige_tas(k, M, R):
    """Trois rameaux de sapin croisés, neige sur le dessus : on voit à travers, aucune plaque blanche."""
    q = np.random.default_rng(890 + k)
    for i, (a, b, c, d, l) in enumerate(((1, 9, 20, 4 + 2 * k, 5), (20, 16, 3, 11 - k, 5), (3, 22, 18, 19 - k, 4))): rameau(M, R, a, b, c, d, l, i + k)
    for x in range(M.shape[1]):
        y = 0
        while y < M.shape[0]:
            if M[y, x] == 4 and (y == 0 or M[y - 1, x] < 0):
                for j in range(int(q.integers(4, 8))):
                    if y + j < M.shape[0] and M[y + j, x] in (4, 5): M[y + j, x] = 6; R[y + j, x] = 1 if j == 0 else 0
                y += 4
            y += 1


def neige_dessus(k, M, R):
    """Neige posée sur les feuilles et les brindilles : le haut de chaque forme devient blanc."""
    if k[:4] not in ('feui', 'brin'): return
    for x in range(M.shape[1]):
        y = 0
        while y < M.shape[0]:
            if M[y, x] == 4 and (y == 0 or M[y - 1, x] != 4):
                n = 5 + (x * 7 + y) % 4
                for j in range(n):
                    if y + j < M.shape[0] and M[y + j, x] == 4: M[y + j, x] = 6; R[y + j, x] = 1 if j == 0 else (0 if j < n - 1 else -1)
                y += n
            y += 1


# ------------------------------------------------------------------------------------------------ couleurs
MILIEUX = {
    'forest': {0: Rampe("#33290f", "#514218", "#75602c", "#95803f", "#b09a58", "#c7b478"), 1: Rampe("#22300f", "#3a5019", "#577327", "#759437", "#93b14e", "#b0ca6d"), 2: Rampe("#171c0c", "#252d13", "#36411c", "#4a5828", "#617038", "#7c8a50"),
               3: Rampe("#2c4215", "#426020", "#5b802c", "#78a03d", "#98bd58", "#b7d57c"), 4: Rampe("#22380f", "#365618", "#4d7522", "#689431", "#86b148", "#a8cb6c"), 5: Rampe("#2a1d11", "#44301c", "#5e4529", "#7a5d3a", base=1), 6: Rampe("#4a3317", "#6b4b22", "#8c6531", "#a88046")},
    'dark_forest': {0: r("#645235"), 1: r("#5a6c34"), 2: r("#364626"), 3: r("#6c7f40"), 4: r("#3d6036"), 5: r("#4a3524", 1), 6: r("#6d5a34"), 'dessin': {'feuilles': sapin_feuilles, 'tas': sapin_tas}},
    'cherry': {0: r("#8d8040"), 1: r("#6f8638"), 2: r("#55682c"), 3: r("#82a03f"), 4: r("#86a03c"), 5: r("#7d7660", 1), 6: r("#b0a040"), 'dessin': {'feuilles': claire_feuilles, 'tas': claire_tas}},
    'badlands': {0: r("#7a6236"), 1: r("#87793f"), 2: r("#54452a"), 3: r("#a59250"), 4: r("#80602f"), 5: r("#4d3823", 1), 6: r("#bfa764"), 'dessin': {'feuilles': seche_feuilles, 'tas': seche_tas, 'herbe': touffe_seche}},
    'desert': {0: Rampe("#9d8a54", "#c8b270", "#eed999", "#f4e3ae", "#f9edc6", "#fdf6db"), 1: Rampe("#8e7b48", "#b9a264", "#e2cb8c", "#ecd9a2", "#f4e6ba", "#faf0d0"), 2: Rampe("#7b693e", "#a28c55", "#cab276", "#d8c38a", "#e5d3a0", "#f0e2b6"), 3: Rampe("#8d7c42", "#b7a259", "#dec87a", "#e9d791", "#f2e4a9", "#f8edc0"), 4: r("#a89550", doux=.8), 5: r("#8f7443", 1), 6: Rampe("#d2bd86", "#e6d39c", "#f4e5b6", "#fbf2d0"), 'dessin': {'feuilles': sable_feuilles, 'tas': sable_tas, 'herbe': touffe_seche}},
    'swamp': {0: r("#746c3e"), 1: r("#5a602c"), 2: r("#40441c"), 3: r("#a0915a"), 4: r("#65783a"), 5: r("#4f4026", 1), 6: r("#6e4526"), 'dessin': {'feuilles': rive_feuilles, 'tas': rive_tas, 'herbe': rive_herbe}},
    'cave': {0: r("#938d80", doux=.8), 1: r("#776650", doux=.9), 2: r("#524d46"), 3: r("#7f7c50"), 4: r("#64703f"), 5: r("#5a4733", 1), 6: r("#b6aa90", doux=.7), 'dessin': {'feuilles': ruine_feuilles, 'tas': ruine_tas, 'herbe': touffe_seche}},
    'snow': {0: Rampe("#a4a8ae", "#c6cacf", "#e2e4e7", "#f3f3f3", "#fdfcfa", "#ffffff", base=3), 1: Rampe("#97a0aa", "#b9c1c9", "#d5dbe0", "#e9ecef", "#f8f9f9", "#ffffff", base=3), 2: Rampe("#5d635a", "#7a8076", "#9ba095", "#bcc0b5", "#d6d9cf", "#eceee8", base=3),
             3: Rampe("#5c5a44", "#7d7a5f", "#a19d7e", "#c3bfa2", "#dedbc6", "#f1efe3"), 4: Rampe("#1f2c20", "#30412f", "#455a42", "#5e7458", "#78907a", "#9db3a0"), 5: Rampe("#2a2119", "#40342a", "#594a3c", "#77675a", base=1), 6: Rampe("#c9d2da", "#dfe5ea", "#f0f3f5", "#ffffff"), 'apres': neige_dessus, 'dessin': {'tas': neige_tas, 'herbe': touffe_seche}},
    # la lumière de la nuit est bleue : relevé dans le vrai jeu, elle garde 17 % du rouge, 15 % du vert et 24 % du bleu. Un noir neutre y vire donc au marine : peu de bleu ici
    'black': {0: r("#29321d"), 1: r("#202a16"), 2: r("#161c0f"), 3: r("#323d20"), 4: r("#26341a"), 5: r("#26200f", 1), 6: r("#353a22")},
}
