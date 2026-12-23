"""Proposition A : feuillages des arbres et des buissons (32 points).

Pourquoi : le profil Performance (celui de tous les joueurs au départ) dessine les feuilles « pleines », sans trous. Le jeu
montre alors la couleur des points transparents de la texture ; dans le pack d'aujourd'hui elle est NOIRE (39 % des points du
bouleau et du chêne, 35 % de l'épicéa) : tout le feuillage est piqué de noir. Ici, derrière les feuilles au soleil, il y a
des feuilles à l'ombre.

Comment : chaque feuille est dessinée en grand (un côté au jour, l'autre à l'ombre, une ombre portée), puis réduite à
32 points et ramenée à quelques tons. Presque gris : le jeu teinte ces textures de la couleur du biome (sauf l'azalée).
Deux à quatre dessins par arbre, tirés au hasard d'un bloc à l'autre : l'œil ne voit plus la même image se répéter. (Essayé et
écarté : les images en miroir, qui dessinent des axes de symétrie sur les haies.) Aucun coût : mêmes faces, mêmes tailles.

Le chemin des dessins DOIT contenir « leaves » : sinon Embeddium remplace la couleur des trous par une couleur moyenne et le
feuillage devient plat (SpriteContentsMixin)."""
import math

import numpy as np
import scipy.ndimage as nd

from commun import K, N, NS, octets, palier, reduire, semis

PLAT = 0.45                # part des grandes taches retirée (0 : même dessin visible partout ; 1 : tout plat au loin)
# tons au soleil et à l'ombre des feuillages teintés par le biome : ombres froides, lumières chaudes
SOLEIL = [(0.12, (64, 77, 82)), (0.28, (93, 105, 103)), (0.44, (122, 130, 121)), (0.60, (153, 156, 138)), (0.76, (186, 184, 153)), (0.92, (220, 213, 172))]
OMBRE = [(0.18, (42, 52, 57)), (0.38, (54, 64, 68)), (0.56, (68, 78, 78)), (0.76, (85, 94, 89))]
CHALEUR = np.array((16.0, 5.0, -18.0))
# azalée : jamais teintée par le jeu, sa couleur est dans l'image
AZ_SOLEIL = [(0.14, (52, 75, 36)), (0.30, (69, 95, 42)), (0.45, (88, 115, 49)), (0.60, (109, 136, 58)), (0.76, (133, 158, 72)), (0.92, (160, 181, 92))]
AZ_OMBRE = [(0.18, (32, 48, 27)), (0.38, (40, 59, 31)), (0.56, (50, 71, 36)), (0.76, (62, 84, 41))]
AZ_CHALEUR = np.array((9.0, 4.0, -6.0))
ROSE = [(0.2, (160, 80, 132)), (0.45, (193, 106, 160)), (0.65, (218, 138, 188)), (0.9, (240, 182, 215))]


class Toile:
    """Carré qui se raccorde d'un bord à l'autre, peint du fond vers le devant."""

    def __init__(self, n=N * K):
        self.n = n
        self.v, self.c, self.a, self.f = (np.zeros((n, n)) for _ in range(4))      # clarté, chaleur, couvert, fleur

    def forme(self, cx, cy, ang, L, W, ton, chaud=0.0, relief=0.30, nervure=0.12, bout=0.10, dents=0.0, pointe=0.8, ombre=0.34, fleur=0.0):
        """Une feuille (ou une aiguille, un pétale) : assombrit d'abord ce qu'elle couvre en bas à droite, puis se pose."""
        n = self.n
        r = int(max(L, W) / 2 + 5)
        i, j = np.arange(int(cy) - r, int(cy) + r + 1), np.arange(int(cx) - r, int(cx) + r + 1)
        dy, dx = np.meshgrid(i + 0.5 - cy, j + 0.5 - cx, indexing="ij")
        ix = np.ix_(i % n, j % n)
        ca, sa = math.cos(ang), math.sin(ang)

        def masque(dx, dy):
            u, w = dx * ca + dy * sa, -dx * sa + dy * ca
            t = np.clip(2 * u / L, -1, 1)
            demi = W / 2 * (1 - t * t) ** pointe * (1 - 0.25 * t)
            if dents:
                demi = demi * (1 + dents * np.sin(u * 2 * math.pi / (L / 5.0)))
            return np.clip(demi - np.abs(w) + 0.5, 0, 1) * (np.abs(2 * u / L) <= 1), t, w
        if ombre:
            s = max(1.2, W * 0.28)
            self.v[ix] *= 1 - ombre * masque(dx - s * 0.6, dy - s)[0]
        m, t, w = masque(dx, dy)
        val = ton + relief * 0.5 * np.clip(-(dx * 0.55 + dy * 0.83) / (0.5 * (W + 0.35 * (L - W))), -1, 1) + bout * t
        val = val - 0.06 * np.sign(w) * (-1 if (-sa * 0.55 + ca * 0.83) > 0 else 1)
        if nervure:
            val = val - nervure * np.clip(1.1 - np.abs(w), 0, 1)
        for z, x in ((self.v, val), (self.c, chaud), (self.f, fleur)):
            z[ix] = z[ix] * (1 - m) + x * m
        self.a[ix] = np.maximum(self.a[ix], m)


def bouquets(rng, nb, ecart, feuilles, L, W, ton=0.56, ray=0.50, chaud=0.45, etale=0.16, sens=None, **opt):
    """Petits bouquets de feuilles en rosette (ou qui retombent : sens = angle moyen), du plus loin au plus près."""
    T, lot = Toile(), []
    for cx, cy in semis(rng, N, nb, ecart):
        base, hb, cb = rng.uniform(0, 2 * math.pi), rng.uniform(0, 1), float(np.clip(rng.normal(0, 0.5), -0.45, 0.8))
        nf = int(rng.integers(feuilles[0], feuilles[1] + 1))
        for q in range(nf):
            a = base + q * 2 * math.pi / nf + rng.normal(0, 0.25) if sens is None else sens + rng.normal(0, 0.55)
            l, w = rng.uniform(*L), rng.uniform(*W)
            d = l * ray + rng.uniform(-0.3, 0.4)
            e = rng.uniform(-2.2, 2.2) if sens is not None else 0.0
            lot.append((hb + 0.5 * rng.random(), cx + math.cos(a) * d + e, cy + math.sin(a) * d, a, l, w, cb + rng.normal(0, 0.4)))
    lot.sort()
    h = np.array([o[0] for o in lot])
    for o in lot:
        rang = (o[0] - h.min()) / (np.ptp(h) + 1e-9)
        T.forme(o[1] * K, o[2] * K, o[3], o[4] * K, o[5] * K, ton + etale * (rang - 0.5) + rng.normal(0, 0.03), chaud * o[6], **opt)
    return T


def rameaux(rng, nb, ecart, L=(10, 15), aig=(3.0, 4.4), pas=0.85, ton=0.5, chaud=0.3, ep=1.25):
    """Rameaux d'épicéa qui retombent : une tige, des aiguilles des deux côtés, bouts plus clairs."""
    T = Toile()
    ram = [(rng.random(), cx, cy, rng.choice([-1, 1]), rng.uniform(0.5, 1.15), rng.uniform(*L), rng.normal(0, 0.5)) for cx, cy in semis(rng, N, nb, ecart)]
    ram.sort()
    for h, cx, cy, cote, pente, l, cb in ram:
        a0 = math.pi / 2 - cote * pente
        x, y, s = cx - math.cos(a0) * l / 2, cy - math.sin(a0) * l / 2, 0.0
        while s < l:
            t = s / l
            a = a0 + cote * 0.45 * t
            for c in (-1, 1):
                la = rng.uniform(*aig) * (1 - 0.5 * t)
                an = a + c * rng.uniform(0.55, 0.85)
                T.forme((x + math.cos(an) * la / 2) * K, (y + math.sin(an) * la / 2) * K, an, la * K, ep * K,
                        ton + 0.12 * (h - 0.5) + 0.10 * t + rng.normal(0, 0.05), chaud * (cb + 0.4), relief=0.10, nervure=0, bout=0.20, pointe=0.35, ombre=0.16)
            T.forme(x * K, y * K, a, 2.0 * K, 0.9 * K, ton - 0.12, 0.6, relief=0.0, nervure=0, bout=0, pointe=0.2, ombre=0.0)
            x, y, s = x + math.cos(a) * pas, y + math.sin(a) * pas, s + pas
    return T


def finir(devant, derriere, couvert, moyenne, soleil=SOLEIL, ombre=OMBRE, nettete=1.5, contraste=1.35, chaleur=CHALEUR):
    """Feuillage complet : devant opaque (part « couvert »), trous transparents dont la couleur est celle des feuilles à l'ombre."""
    def net(v, f):
        return v + f * (v - nd.gaussian_filter(v, 0.8, mode="wrap"))

    def plat(v):
        return v - PLAT * (nd.gaussian_filter(v, N / 5.0, mode="wrap") - v.mean())
    al = reduire(devant.a)
    vis = al >= max(np.quantile(al, 1 - couvert), 0.35)
    v, c, f = (reduire(z * devant.a) / np.maximum(al, 1e-3) for z in (devant.v, devant.c, devant.f))
    fleur = vis & (f > 0.5)
    vert = vis & ~fleur
    v = plat(net(np.where(vis, v, v[vis].mean()), nettete))
    v = 0.52 + (v - v[vert].mean()) / v[vert].std() * 0.19 * contraste
    img = palier(v, soleil) + c[..., None] * chaleur
    img += moyenne - img[vert].mean()
    if fleur.any():
        img[fleur] = palier(0.55 + (v - v[fleur].mean()) / (v[fleur].std() + 1e-6) * 0.2, ROSE)[fleur]
    d = plat(net(reduire(derriere.v), nettete * 0.6))
    fond = palier(0.5 + (d - d.mean()) / d.std() * 0.20, ombre) + reduire(derriere.c)[..., None] * 0.4 * chaleur
    return octets(np.dstack([np.where(vis[..., None], img, fond), np.where(vis, 255, 0)]))


# ------------------------------------------------------------------------------------------------ une fonction par arbre
def bouleau(g):
    r = np.random.default_rng(g)
    return finir(bouquets(r, 22, 6.2, (3, 4), (5.0, 6.6), (3.4, 4.2), etale=0.22, relief=0.45, ombre=0.5, nervure=0.0),
                 bouquets(r, 30, 5.0, (5, 7), (5.0, 6.6), (3.4, 4.2)), 0.66, 144)


def chene(g):
    r = np.random.default_rng(g)
    return finir(bouquets(r, 12, 8.4, (5, 6), (6.2, 8.0), (4.0, 5.2), etale=0.14, relief=0.45, ombre=0.45, nervure=0.10, dents=0.12),
                 bouquets(r, 20, 6.2, (5, 7), (6.2, 8.0), (4.0, 5.2)), 0.66, 150, nettete=1.2, contraste=1.3)


def chene_noir(g):
    r = np.random.default_rng(g)
    return finir(bouquets(r, 14, 7.6, (4, 6), (5.4, 7.2), (3.6, 4.6), etale=0.12, relief=0.42, ombre=0.45, nervure=0.12),
                 bouquets(r, 24, 5.6, (5, 7), (5.4, 7.2), (3.6, 4.6)), 0.67, 146, nettete=1.2, contraste=1.3)


def epicea(g):
    r = np.random.default_rng(g)
    return finir(rameaux(r, 17, 6.0), rameaux(r, 30, 4.6), 0.68, 142, nettete=1.1, contraste=1.25)


def jungle(g):
    r = np.random.default_rng(g)
    return finir(bouquets(r, 24, 5.6, (3, 4), (8.5, 12.0), (2.3, 3.0), etale=0.30, relief=0.50, ombre=0.55, nervure=0.0, pointe=0.60, sens=math.pi / 2, bout=0.10),
                 bouquets(r, 26, 5.2, (4, 5), (8.0, 11.0), (2.4, 3.2), sens=math.pi / 2), 0.80, 146)


def acacia(g):
    r = np.random.default_rng(g)
    return finir(bouquets(r, 26, 5.6, (5, 7), (3.6, 4.8), (2.0, 2.8), etale=0.2, relief=0.35, ombre=0.45, nervure=0.0),
                 bouquets(r, 34, 4.8, (5, 7), (3.6, 4.8), (2.0, 2.8)), 0.80, 146)


def azalee(g, fleurs=0):
    r = np.random.default_rng(g)
    T = bouquets(r, 24, 5.8, (4, 5), (4.6, 6.0), (3.0, 3.8), etale=0.2, chaud=0.35, relief=0.45, ombre=0.5, nervure=0.0)
    for x, y in semis(r, N, fleurs, 7.0):
        b = r.uniform(0, 2 * math.pi)
        for q in range(5):
            a = b + q * 2 * math.pi / 5
            T.forme((x + 1.7 * math.cos(a)) * K, (y + 1.7 * math.sin(a)) * K, a, 3.5 * K, 2.7 * K, 0.62, relief=0.3, nervure=0, bout=0.12,
                    ombre=0.35 if q < 2 else 0.12, fleur=1.0)
        T.forme(x * K, y * K, 0, 1.2 * K, 1.2 * K, 0.95, relief=0, nervure=0, bout=0, ombre=0, fleur=1.0)
    return finir(T, bouquets(r, 32, 4.8, (5, 7), (4.6, 6.0), (3.0, 3.8)), 0.78, 90, AZ_SOLEIL, AZ_OMBRE, chaleur=AZ_CHALEUR)


# bloc -> (nom court, dessin, graines : la première fait la texture du bloc, les suivantes des variantes, teinté par le biome)
ESPECES = {
    "birch_leaves": ("bouleau", bouleau, (3, 11, 5, 8), True), "spruce_leaves": ("epicea", epicea, (1, 2, 5, 7), True),
    "oak_leaves": ("chene", chene, (3, 5, 7, 9), True), "azalea_leaves": ("azalee", azalee, (4, 9, 2, 6), False),
    "flowering_azalea_leaves": ("azalee_fleurs", lambda g: azalee(g, 6), (4, 7, 14), False), "dark_oak_leaves": ("chene_noir", chene_noir, (2, 8, 5), True),
    "jungle_leaves": ("jungle", jungle, (3, 6, 9), True), "acacia_leaves": ("acacia", acacia, (3, 7), True),
    "mangrove_leaves": ("paletuvier", chene_noir, (11, 14), True)}


def dessiner(lot):
    for bloc, (court, dessin, graines, teinte) in ESPECES.items():
        tirages = []
        for k, g in enumerate(graines):
            nom, modele = "block/leaves/%s_%d" % (court, k + 1), "minecraft:block/" + bloc
            lot.image("minecraft/textures/block/" + bloc if k == 0 else NS + "/textures/" + nom, dessin(g))
            if k:
                modele = NS + ":" + nom
                lot.json("%s/models/%s.json" % (NS, nom), {"parent": "minecraft:block/leaves" if teinte else "minecraft:block/cube_all", "textures": {"all": modele}})
            tirages += [{"model": modele, "y": y} if y else {"model": modele} for y in (0, 90, 180, 270)]
        lot.json("minecraft/blockstates/%s.json" % bloc, {"variants": {"": tirages}})
