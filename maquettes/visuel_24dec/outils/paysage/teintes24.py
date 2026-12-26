"""Cartes de couleurs du 24/12 : herbe et feuilles selon le climat (chaud et sec : doré ; tempéré : vert vivant ; froid : vert-bleu).
Le jeu lit la couleur à (température, humidité) du biome : ces images n'entrent pas dans la grande texture des blocs."""
import numpy as np

from commun import octets

# (température, humidité x température) -> couleur ; le jeu ne lit que la moitié en bas à gauche de l'image
HERBE = [(0.00, 0.00, (142, 184, 128)), (0.05, 0.02, (142, 184, 126)), (0.25, 0.20, (140, 188, 112)), (0.50, 0.25, (138, 186, 103)), (0.80, 0.32, (150, 187, 97)),
         (0.80, 0.70, (130, 186, 92)), (1.00, 0.00, (182, 181, 98)), (1.00, 0.50, (148, 187, 90)), (1.00, 1.00, (114, 187, 84))]
FEUILLES = [(0.00, 0.00, (140, 178, 120)), (0.05, 0.02, (140, 178, 118)), (0.25, 0.20, (144, 182, 106)), (0.50, 0.25, (150, 184, 98)), (0.80, 0.32, (158, 186, 92)),
            (0.80, 0.70, (138, 184, 86)), (1.00, 0.00, (176, 176, 96)), (1.00, 0.50, (152, 184, 84)), (1.00, 1.00, (118, 184, 76))]


def carte(points):
    y, x = np.mgrid[0:256, 0:256] / 255.0
    t, h = 1 - x, 1 - y                                                  # x = 1 - température, y = 1 - humidité x température
    s, w = np.zeros((256, 256, 3)), np.zeros((256, 256))
    for a, b, c in points:
        k = 1 / ((t - a) ** 2 + (h - b) ** 2 + 0.004) ** 1.6
        s, w = s + k[..., None] * np.array(c, float), w + k
    return octets(s / w[..., None])


def dessiner(lot):
    lot.image("minecraft/textures/colormap/grass", carte(HERBE))
    lot.image("minecraft/textures/colormap/foliage", carte(FEUILLES))
