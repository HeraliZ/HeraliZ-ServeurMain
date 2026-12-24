"""Peau neutre pour les planches : visage, cheveux courts, t-shirt et pantalon simples (dessinée ici, aucun fichier d'un autre auteur)."""
import numpy as np
from PIL import Image, ImageFilter
K = 8; a = np.zeros((64 * K, 64 * K, 4), np.float32); r = np.random.default_rng(2)
def R(x, y, w, h, c, g=.03, bas=0.0):
    z = a[int(y * K):int((y + h) * K), int(x * K):int((x + w) * K)]; n = r.normal(0, g, z.shape[:2])[..., None]; v = np.linspace(0, bas, z.shape[0])[:, None, None]; z[..., :3] = np.clip(np.array(c) * (1 + n - v), 0, 1); z[..., 3] = 1
P, C, T, J, B = (.80, .60, .47), (.27, .18, .12), (.62, .66, .68), (.30, .35, .44), (.24, .20, .17)
R(0, 8, 32, 8, P); R(8, 0, 8, 8, C, .10); R(16, 0, 8, 8, P)
for x in (0, 16, 24): R(x, 8, 8, 4.2 if x != 24 else 6.6, C, .10)
R(8, 8, 8, 2.0, C, .10); R(8, 10, 1, 1.6, C, .1); R(15, 10, 1, 1.6, C, .1); R(3, 11.6, 1.6, 2.2, (.74, .53, .41)); R(19.4, 11.6, 1.6, 2.2, (.74, .53, .41))
for x in (9.2, 12.8): R(x, 11.0, 2.0, .5, (.22, .15, .10)); R(x, 11.8, 2.0, 1.0, (.93, .93, .91), .01); R(x + .6, 11.8, .9, 1.0, (.24, .40, .38), .01); R(x + .85, 12.0, .4, .55, (.05, .05, .05), .01); R(x, 11.65, 2.0, .18, (.35, .23, .17))
R(11.4, 12.2, 1.2, 1.6, (.76, .55, .43), .02); R(11.4, 13.6, 1.2, .3, (.62, .43, .33), .02); R(8, 13.9, 8, 2.1, (.62, .45, .35), .07); R(10.4, 14.5, 3.2, .5, (.66, .38, .33), .02); R(0, 14, 8, 2, (.70, .52, .41), .05); R(16, 14, 8, 2, (.70, .52, .41), .05)
R(16, 16, 24, 16, T, .03, .15); R(19.5, 20, 9, .7, P)
for x, y in ((40, 16), (32, 48)): R(x, y, 16, 16, P, .03, .08); R(x, y, 16, 8, T, .03); R(x + 8, y, 4, 4, P)
for x, y in ((0, 16), (16, 48)): R(x, y, 16, 16, J, .05, .15); R(x, y + 13.6, 16, 2.4, B, .05); R(x + 8, y, 4, 4, B)
Image.fromarray((a * 255).astype(np.uint8), "RGBA").save("peau.png")
