"""Toile plissée des soufflets (image soufflet.png, répétée le long du tube : deux plis par image) et passerelle de tôle en bas."""
import numpy as np
from PIL import Image
import matieres as M


def construire(n=128):
    y, x = np.mgrid[0:n, 0:n] / n
    X = dict(dens=n)
    k = (x * 4) % 1                                                              # quatre plis
    c = np.zeros((n, n, 3)) + M.col(58, 57, 58)
    c = c * (0.45 + 0.95 * np.abs(np.sin(k * np.pi)) ** 0.8)[..., None]
    c = c * (1 + 0.35 * np.exp(-((k - 0.5) / 0.07) ** 2))[..., None]
    per = lambda a, b, t, g: (M.fbm(a, b, t, g) + M.fbm(a - 1, b, t, g)) / 2      # se raccorde en largeur
    c = c * (0.86 + 0.28 * per(x, y, (0.25, 0.4), 5))[..., None]
    c = M.melange(c, M.col(104, 92, 74), 0.35 * M.pas(0.70, 0.98, y) * per(x, y, 0.2, 6))
    c = np.where((y > 0.975)[..., None], M.col(112, 110, 104) * (0.75 + 0.5 * ((x * 16) % 1 < 0.5))[..., None], c)
    return Image.fromarray((np.clip(c, 0, 1) * 255).astype(np.uint8), 'RGB')
