"""Militaire et industrie : béton banché, panneaux, tôles ondulées, tôles larmées, plaques rivetées, prison, base polaire.

Mêmes matières qu'aujourd'hui, plus claires et sans gris neutre. La tôle ondulée et la tôle rouillée sont mélangées dans les mêmes murs : elles ont donc
les mêmes ondes."""
from pathlib import Path

import numpy as np
import scipy.ndimage as nd
from PIL import Image

from atelier import (K, appareil, champ, coulures, creux, degrade, eclat, entaille, fenetre, grain, lin, lisse, melange, net, oklab, ombre, rampe, reduire, regler,
                     rvb, srgb, tons)
from facades import enduit, fissure, graver
from interieurs import lames
from toits import tole

N = 32
G = N * K


def salir(img, t, force, ton=(0.80, 0.74, 0.64)):
    """Coulures brunes de pluie et de rouille."""
    return srgb(lin(img) * (1 - force * t[..., None] * (1 - np.array(ton))))


# ------------------------------------------------------------------------------------------------ béton
def banche(g, couleur, planches=4, trous_=False, traits=0, coule=0.6, gr=0.016, nb=30):
    """Béton coulé entre des planches : une nuance par planche, veines du bois imprimées, bavures aux joints, coulures."""
    num, d, u, v, bord = appareil(G, planches, 1, 0.0, 5, 2, 0.0, 80, None, 0.9, 1.2)
    r, c = np.random.default_rng(g), np.random.default_rng(81)
    rang = np.minimum((np.mgrid[0:G, 0:G][0] * planches) // G, planches - 1)
    q = np.zeros((G, G, 3)) + oklab(np.array(couleur, float))
    q[..., 0] += 0.016 * c.normal(0, 1, planches)[rang]
    q[..., 2] += 0.003 * c.normal(0, 1, planches)[rang]
    fil = champ(r, G, 1.5, 30)
    q[..., 0] += gr * (0.55 * fil + 0.6 * grain("Concrete048", G, 0.5, (r.random(), r.random()), rayon=16) + 0.45 * champ(r, G, 3.4) + 0.8 * champ(r, G, 22) * fenetre(G, 60))
    img = rvb(q)
    y = (np.mgrid[0:G, 0:G][0] + 0.5) / G * planches % 1.0 * G / planches
    y = y + 1.1 * champ(82, G, 9)
    img = eclat(img, 1 - 0.36 * np.exp(-((y - 3.5) / 2.6) ** 2) + 0.13 * np.exp(-((y - 10) / 3.0) ** 2) - 0.10 * np.exp(-((y - 60) / 4.0) ** 2))
    bulles = lisse(2.1, 2.6, champ(r, G, 2.8))
    img = eclat(img, 1 - 0.30 * bulles)
    if coule:
        img = salir(img, coulures(r, G, 4, (80, 170), (6, 16)) * fenetre(G, 30), coule)
    if trous_:                                                           # trous de serrage du coffrage
        yy, xx = np.mgrid[0:G, 0:G] + 0.5
        for a, b in ((0.375, 0.25), (0.375, 0.75)):
            e = np.hypot(yy - a * G, xx - b * G)
            img = eclat(img, (1 - 0.32 * lisse(8.5, 5.0, e)) * (1 + 0.16 * np.exp(-((np.hypot(yy - a * G - 2, xx - b * G - 2) - 9) / 2) ** 2)))
    for _ in range(traits):
        img = graver(img, fissure(r, G, (r.uniform(20, 60), r.uniform(60, 190)), np.pi / 2 + r.uniform(-0.5, 0.5), r.uniform(150, 200), 2.6, 0.28, 1), 0.42)
    return tons(net(reduire(img, N), 0.35), nb)


def panneaux(g, couleur, rangs=2, par_rang=1, joint=4, vis=0, traits=0, coule=0.5, gr=0.014, matiere=("Concrete036", 0.5), nb=28, rouille=0.0, haut=5, ecart=0.008, arrondi=3, reflet=0.0,
             lisses=False, ombre_joint=0.40):
    """Grandes plaques (béton, tôle peinte) : joints fins, arêtes usées, vis ou rivets, coulures, un peu de rouille. lisses : pas de joint vertical
    (les plaques filent d'un bloc à l'autre, comme aujourd'hui)."""
    num, d, u, v, bord = (np.roll(q, (K // 2, K // 2), (0, 1)) for q in appareil(G, rangs, par_rang, 0.0, joint, arrondi, 0.0, 84))
    if lisses:
        d = np.minimum(v, 1 - v) * G / rangs - joint / 2
    d = d - 0.7 * champ(86, G, 9)
    r, c = np.random.default_rng(g), np.random.default_rng(85)
    k = int(num.max()) + 1
    q = np.zeros((G, G, 3)) + oklab(np.array(couleur, float))
    q[..., 0] += ecart * c.normal(0, 1, k)[num]
    q[..., 0] += gr * (0.6 * grain(matiere[0], G, matiere[1], (r.random(), r.random()), rayon=18) + 0.5 * champ(r, G, 4) + 0.8 * champ(r, G, 24) * fenetre(G, 60)) - reflet * (v - 0.5)
    img = eclat(rvb(q), ombre(haut * lisse(0, 7, d), 0.5, 1.0))
    img = eclat(img, 1 - ombre_joint * lisse(1.0, -1.5, d))
    if vis:
        pw, ph = G / par_rang, G / rangs
        yy, xx = np.mgrid[0:G, 0:G] + 0.5
        for a in (np.arange(vis) + 0.5) / vis if vis > 1 else (0.5,):
            for bb in (0.10, 0.90):
                for i in range(rangs):
                    for j in range(par_rang):
                        cy, cx = (i + a) * ph + K / 2, (j + bb) * pw + K / 2
                        e = np.hypot((yy - cy + G / 2) % G - G / 2, (xx - cx + G / 2) % G - G / 2)
                        img = eclat(img, 1 - 0.16 * lisse(8.5, 6.0, e) + 0.44 * lisse(6.0, 4.0, np.hypot((yy - cy + 1.3 + G / 2) % G - G / 2, (xx - cx + 1.3 + G / 2) % G - G / 2)))
    if coule:
        img = salir(img, coulures(r, G, 4, (60, 140), (5, 13)) * fenetre(G, 20), coule)
    if rouille:
        f = champ(r, G, 14, 8) + 0.6 * champ(r, G, 4) + 1.3 * lisse(10, 0, d)
        f = f / f.std()
        img = melange(img, rampe(0.8 * champ(r, G, 4), degrade((140, 88, 58), 0.10, 0.012)), lisse(-0.2, 0.3, f - np.quantile(f, 1 - rouille)) * 0.85)
    for _ in range(traits):
        img = graver(img, fissure(r, G, (r.uniform(20, 60), r.uniform(60, 190)), np.pi / 2 + r.uniform(-0.5, 0.5), 170, 2.4, 0.28, 1), 0.38)
    return tons(net(reduire(img, N), 0.35), nb)


# ------------------------------------------------------------------------------------------------ métal
def larmee(g, couleur, force=1.0, usure=0.5, nb=26, rouille=0.0):
    """Tôle larmée : longues larmes croisées et serrées, même lumière dans les deux sens (sinon une larme sur deux disparaît et le sol paraît semé de confettis)."""
    r = np.random.default_rng(g)
    yy, xx = np.mgrid[0:G, 0:G] + 0.5
    h = np.zeros((G, G))
    pas = G / 4
    for i in range(4):
        for j in range(4):
            a = np.pi / 4 if (i + j) % 2 else -np.pi / 4
            dy, dx = (yy - (i + 0.5) * pas + G / 2) % G - G / 2, (xx - (j + 0.5) * pas + G / 2) % G - G / 2
            p, q = dx * np.cos(a) + dy * np.sin(a), -dx * np.sin(a) + dy * np.cos(a)
            h = np.maximum(h, np.sqrt(np.maximum(1 - (p / 32) ** 2 - (q / 7.5) ** 2, 0)))
    q = np.zeros((G, G, 3)) + oklab(np.array(couleur, float))
    q[..., 0] += 0.012 * (0.7 * champ(r, G, 3) + 0.2 * champ(r, G, 20) * fenetre(G, 50)) + 0.030 * usure * h
    creux_ = nd.gaussian_filter(np.roll(h, 5, 0), 3, mode="wrap") * (h < 0.05)
    img = eclat(rvb(q), ombre(7.0 * h, 0.30 * force, 1.4, angle=(0.0, -1.0)) * (1 - 0.34 * force * creux_) * (1 + 0.13 * force * lisse(0.3, 0.9, h)))
    if rouille:
        f = champ(r, G, 12) + 0.5 * champ(r, G, 4) - 0.8 * h
        f = f / f.std()
        img = melange(img, rampe(0.8 * champ(r, G, 4), degrade((136, 90, 62), 0.09, 0.010)), lisse(-0.2, 0.3, f - np.quantile(f, 1 - rouille)) * 0.7)
    return tons(net(reduire(img, N), 0.3), nb)


def tole_neuve(nom):
    """Image neuve de la carlingue (celle du mod) : les versions abîmées partent d'elle, avec les mêmes joints, les mêmes rivets et le même ton."""
    p = Path(__file__).resolve().parents[4] / "modules/monde/src/client/resources/assets/heraliz_decors/textures/block" / (nom + ".png")
    return np.asarray(Image.open(p).convert("RGB")).astype(float)


def carlingue_terne(g, nom="carlingue", rayures=((9, 12, 1, 9), (18, 23, -1, 6)), terni=0.0):
    """Panneau de carlingue terni : la tôle neuve sous un voile gris, deux rayures fines, deux rivets un peu rouillés. terni : couleurs passées (bandes peintes)."""
    r = np.random.default_rng(g)
    a = tole_neuve(nom)
    a = a + (a.mean(-1, keepdims=True) * 0.97 + 6 - a) * terni
    voile = reduire(np.repeat(champ(r, G, 34)[..., None], 3, 2), N)[..., 0] * fenetre(N, 7)
    a = a * (1 - 0.040 * lisse(-0.4, 1.6, voile))[..., None]
    for x, y, dx, n in rayures:                                          # un point un peu plus clair, un point d'ombre dessous
        for k in range(n):
            i, j = y + k // 3, x + dx * k
            a[i, j] = a[i, j] * 0.62 + np.minimum(a[i, j] * 1.16 + 12, 214) * 0.38
            a[i + 1, j] *= 0.94
    for y, x in ((9, 3), (21, 3)):
        a[y:y + 2, x:x + 1] = a[y:y + 2, x:x + 1] * 0.72 + np.array((142, 104, 78.0)) * 0.28
    return tons(a, 30)


def carlingue_noircie(g):
    """Panneau de carlingue passé au feu : la même tôle à rivets, noircie par la suie en dégradé doux, plus sombre en haut. Jamais de blanc ni de plaques au hasard."""
    r = np.random.default_rng(g)
    a = tole_neuve("carlingue") / 194.0
    y = (np.arange(N) + 0.5) / N
    nappe = reduire(np.repeat((0.5 * champ(r, G, 40) + 0.3 * champ(r, G, 16) + 0.6 * champ(r, G, 46, 7))[..., None], 3, 2), N)[..., 0]      # suie en longues traînées
    f = 0.368 + 0.100 * lisse(0.05, 1.0, y)[:, None] + 0.026 * np.clip(nappe, -1.6, 1.6)      # part de clarté qui reste
    roussi = lisse(0.2, 1.8, reduire(np.repeat(champ(r, G, 30)[..., None], 3, 2), N)[..., 0]) * 0.55
    ton = np.array((190, 186, 180.0)) * (1 - roussi[..., None]) + np.array((198, 172, 146.0)) * roussi[..., None]
    a = np.clip(0.30 + 0.70 * a, 0, 1.10) * ton * f[..., None]            # joints et rivets restent lisibles sous la suie
    return tons(a, 24)


def blinde(g, couleur):
    """Plaque d'acier blindé (chambres fortes, salles à carte) : cadre rapporté, plaque du milieu en retrait, quatre gros boulons. Acier brossé, sans tache."""
    r = np.random.default_rng(g)
    yy, xx = np.mgrid[0:G, 0:G] + 0.5
    bord = np.minimum(np.minimum(yy, G - yy), np.minimum(xx, G - xx))
    h = 7.0 * lisse(0, 7, bord) - 6.0 * lisse(44, 52, bord)
    q = np.zeros((G, G, 3)) + oklab(np.array(couleur, float))
    q[..., 0] += 0.009 * champ(r, G, 2.2, 34) + 0.006 * champ(r, G, 30) - 0.034 * lisse(46, 52, bord) - 0.012 * (yy / G - 0.5)
    img = eclat(rvb(q), ombre(h, 0.62, 1.2, angle=(-0.25, -1.0)) * (1 - 0.34 * lisse(5, 0, bord)))
    for cy in (25, G - 25):
        for cx in (25, G - 25):
            d = np.hypot(yy - cy, xx - cx)
            tete = lisse(14, 10.5, d)
            img = eclat(img, 1 - 0.30 * lisse(19, 13, np.hypot(yy - cy - 3, xx - cx)) * (1 - tete))
            img = melange(img, eclat(np.zeros((G, G, 3)) + np.array(couleur, float), 1.34 - 0.026 * (yy - cy)), tete)
    return tons(net(reduire(img, N), 0.3), 26)


# ------------------------------------------------------------------------------------------------ blocs de la carte
H = "heraliz_decors"


def betons(lot):
    b = (156, 151, 139)
    lot.bloc("beton_banche", [(7, banche(701, b)), (7, banche(702, b)), (3, banche(703, b, trous_=True)), (1, banche(704, b, traits=1)), (1, banche(705, b, coule=1.2))], espace=H)
    k = (139, 131, 114)                                                  # grands panneaux de béton kaki des bâtiments militaires
    lot.bloc("orange_terracotta", [(5, panneaux(711, k, lisses=True)), (5, panneaux(712, k, lisses=True)), (1, panneaux(713, k, lisses=True, traits=1)), (1, panneaux(714, k, coule=1.1))])
    lot.image("minecraft/textures/block/light_gray_concrete", reduire16(enduit(721, (149, 145, 131), 0.026)))
    p = (160, 164, 166)
    lot.bloc("beton_polaire", [(1, panneaux(731, p, coule=0.3, lisses=True)), (1, panneaux(732, p, coule=0.3, lisses=True))], espace=H)
    lot.image("minecraft/textures/block/polished_deepslate", reduire16(panneaux(741, (104, 102, 97), 1, 1, joint=10, coule=0)))


def reduire16(a):
    return reduire(a, 16)


def toles(lot):
    t, ro = (139, 141, 139), (134, 82, 54)
    o = dict(ondes=4, sens="h", vis=False, ecart=0.085)
    lot.bloc("pink_wool", [(7, tole(751, t, ro, part=0.0005, **o)), (7, tole(752, t, ro, part=0.002, doux=0.6, **o)), (1, tole(753, t, ro, part=0.016, coule=0.8, doux=1.0, plein=0.5, **o))])
    r_ = (156, 94, 58)
    lot.bloc("lime_terracotta", [(1, tole(755, r_, (116, 66, 42), part=0.45, coule=1.2, doux=1.2, delave=0.2, **o)), (1, tole(756, r_, (116, 66, 42), part=0.5, coule=1.2, doux=1.2, delave=0.2, **o))])
    v = (150, 158, 151)                                                  # bardage de tôle peinte, gris-vert
    lot.bloc("prismarine_bricks", [(6, panneaux(761, v, 4, 1, gr=0.010, coule=0.3, reflet=0.05, ombre_joint=0.30, haut=4, lisses=True)), (6, panneaux(762, v, 4, 1, gr=0.010, coule=0.3, reflet=0.05, ombre_joint=0.30, haut=4, lisses=True)),
                                   (1, panneaux(763, v, 4, 1, gr=0.010, coule=0.4, reflet=0.05, rouille=0.008, ombre_joint=0.30, haut=4, lisses=True))])
    lot.bloc("carlingue_grise", [(6, panneaux(771, (132, 137, 138), 2, 2, joint=3.2, haut=2.4, ombre_joint=0.36, vis=3, gr=0.009, coule=0.3)), (6, panneaux(772, (132, 137, 138), 2, 2, joint=3.2, haut=2.4, ombre_joint=0.36, vis=3, gr=0.009, coule=0.4)),
                                 (1, panneaux(773, (132, 137, 138), 2, 2, joint=3.2, haut=2.4, ombre_joint=0.36, vis=3, gr=0.009, coule=0.6))], espace=H)
    lot.bloc("panneau_polaire_gris", [(1, panneaux(781, (136, 141, 143), 1, 2, joint=3.2, haut=2.4, ombre_joint=0.36, vis=4, gr=0.008, coule=0.25)), (1, panneaux(782, (136, 141, 143), 1, 2, joint=3.2, haut=2.4, ombre_joint=0.36, vis=4, gr=0.008, coule=0.35))], espace=H)
    lot.image("minecraft/textures/block/sponge", panneaux(785, (110, 109, 104), 2, 1, vis=1, gr=0.009, coule=0.4))
    lot.bloc("tole_larmee", [(1, larmee(791, (130, 133, 133))), (1, larmee(792, (130, 133, 133)))], espace=H)
    # tôle de carlingue usée et tuyau peint : ternis et un peu cabossés, sans les entailles ni les plaques de rouille qui revenaient à chaque bloc
    lot.image("heraliz_decors/textures/block/carlingue_usee", carlingue_terne(776))
    lot.image("heraliz_decors/textures/block/carlingue_bande_usee", carlingue_terne(777, "carlingue_bande", ((8, 12, 1, 8), (22, 16, -1, 7)), 0.16))
    lot.image("heraliz_decors/textures/block/carlingue_brulee", carlingue_noircie(778))
    lot.image("heralisz_utils/textures/block/tuyau_peint", enduit(845, (105, 119, 95), 0.030, delave=0.7, coule=0.5))
    lot.bloc("light_blue_wool", [(1, larmee(795, (104, 102, 97), 0.9)), (1, larmee(796, (104, 102, 97), 0.9))])


def coffres(lot):
    lot.image("minecraft/textures/block/netherite_block", blinde(851, (94, 100, 105)))


def bardages(lot):
    c = [(181, 168, 149), (172, 160, 142), (189, 177, 158), (165, 151, 132)]
    o = dict(photo=("WoodSiding011", 0.4), ecart=0.018)
    lot.bloc("coal_block", [(1, lames(801, c, plan=21, **o)), (1, lames(802, c, plan=21, **o))])
    s = [(116, 103, 87), (107, 95, 81), (125, 111, 94)]
    lot.image("minecraft/textures/block/netherrack", lames(805, s, plan=22, **o))


def prison(lot):
    c, v, s = (201, 194, 173), (82, 111, 90), (122, 129, 131)
    lot.bloc("mur_prison", [(5, enduit(811, c, 0.026)), (5, enduit(812, c, 0.026)), (1, enduit(813, c, 0.026, eclats=0.035, couche=(184, 177, 159))), (1, enduit(814, c, 0.026, traits=1))], espace=H)
    lot.bloc("mur_prison_bas", [(5, enduit(821, v, 0.032)), (5, enduit(822, v, 0.032)), (1, enduit(823, v, 0.032, eclats=0.035, couche=(116, 132, 116)))], espace=H)
    lot.bloc("sol_prison", [(3, panneaux(831, s, 1, 1, joint=3.4, gr=0.010, ombre_joint=0.30, coule=0)), (3, panneaux(832, s, 1, 1, joint=3.4, gr=0.010, ombre_joint=0.30, coule=0)), (1, panneaux(833, s, 1, 1, joint=3.4, gr=0.010, ombre_joint=0.30, coule=0, traits=1))], espace=H)


def bandes(lot):
    lot.image("minecraft/textures/block/yellow_terracotta", reduire16(enduit(841, (194, 146, 62), 0.034)))
    lot.bloc("lapis_block", [(1, enduit(842, (127, 138, 146), 0.030)), (1, enduit(843, (127, 138, 146), 0.030, traits=1))])


def dessiner(lot):
    betons(lot)
    toles(lot)
    coffres(lot)
    bardages(lot)
    prison(lot)
    bandes(lot)
