"""Outils communs des modèles d'extérieur : faces, planche d'images, écriture des fichiers OBJ de Forge, choix des cases qui portent les faces.

Repère : pixels de modèle (16 = 1 bloc), x est, y haut, z sud ; la face avant regarde le sud (+z)."""
import math

import numpy as np


class Face:
    """pts : 3 ou 4 points (px), dans l'ordre inverse des aiguilles d'une montre vu de dehors ; uv : autant de points de la planche (points)."""
    __slots__ = ("p", "uv", "vc", "n", "lum", "mat", "touffe", "vers")

    def __init__(self, p, uv, vc=None, n=None, lum=False):
        self.p = np.array(p, float)
        self.uv = np.array(uv, float)
        k = len(self.p)
        self.vc = np.ones((k, 3)) if vc is None else np.array(vc, float).reshape(-1, 3) * np.ones((k, 3))
        self.n = None if n is None else np.array(n, float)
        self.lum = lum
        self.mat = None                                                  # « bois » : ne prend pas la teinte des feuilles
        self.touffe = self.vers = None                                   # numéro de la touffe de feuilles, et direction du ciel vue de là (arbres.touffe)

    def normale(self):
        if self.n is not None:
            return self.n / np.linalg.norm(self.n)
        n = np.zeros(3)
        for i in range(len(self.p)):
            n += np.cross(self.p[i], self.p[(i + 1) % len(self.p)])
        l = np.linalg.norm(n)
        return n / l if l > 1e-9 else np.array([0, 1.0, 0])

    def aire(self):
        n = np.zeros(3)
        for i in range(len(self.p)):
            n += np.cross(self.p[i], self.p[(i + 1) % len(self.p)])
        return np.linalg.norm(n) / 2

    def copie(self):
        f = Face(self.p.copy(), self.uv.copy(), self.vc.copy(), None if self.n is None else self.n.copy(), self.lum)
        f.mat = self.mat
        return f

    def verso(self, uv=None, vc=None):
        """La même face vue de derrière."""
        f = Face(self.p[::-1], (self.uv if uv is None else np.array(uv, float))[::-1], (self.vc if vc is None else np.array(vc, float))[::-1], None, self.lum)
        return f


def deplacer(faces, d):
    out = []
    for f in faces:
        g = f.copie()
        g.p = g.p + np.array(d, float)
        out.append(g)
    return out


def tourner(faces, quarts=0, angle=None, centre=(8, 8, 8)):
    """Rotation autour de l'axe vertical ; quarts dans le sens des aiguilles vu d'en haut (nord -> est), comme les états de bloc."""
    a = math.radians(90 * quarts if angle is None else angle)
    c, s = math.cos(a), math.sin(a)
    o = np.array(centre, float)
    out = []
    for f in faces:
        g = f.copie()
        q = g.p - o
        g.p = np.stack([q[:, 0] * c - q[:, 2] * s, q[:, 1], q[:, 0] * s + q[:, 2] * c], 1) + o
        if g.n is not None:
            x, y, z = g.n
            g.n = np.array([x * c - z * s, y, x * s + z * c])
        out.append(g)
    return out


class Planche:
    """Une image commune : on y range des morceaux, avec une marge copiée du bord (les petites versions ne prennent pas la couleur du voisin)."""

    def __init__(self, nom, L, H, marge=2):
        self.nom, self.L, self.H, self.marge = nom, L, H, marge
        self.a = np.zeros((H, L, 4))
        self.pris = np.zeros((H, L), bool)
        self.lieux = {}
        self.x = self.y = self.h = 0

    def poser(self, cle, im, x=None, y=None, tour=False, seuil=0.5):
        """Range l'image (H, L, 4) ; tour : se raccorde à gauche et à droite. Renvoie son coin en points. Chaque point est plein ou vide (opacité d'au moins seuil), jamais entre
        les deux : le jeu des joueurs (Embeddium) dessine dès 0,1 d'opacité, un point « à moitié vide » y devient une tache pleine et sombre."""
        im = im.copy()
        im[..., 3] = im[..., 3] >= seuil
        h, l = im.shape[:2]
        m = self.marge
        if x is None:
            if self.x + l + 2 * m > self.L:
                self.x, self.y, self.h = 0, self.y + self.h, 0
            x, y = self.x, self.y
            self.x += l + 2 * m
            self.h = max(self.h, h + 2 * m)
        if y + h + 2 * m > self.H or x + l + 2 * m > self.L:
            raise SystemExit("planche %s pleine : %s (%d x %d)" % (self.nom, cle, l, h))
        if self.pris[y:y + h + 2 * m, x:x + l + 2 * m].any():
            raise SystemExit("planche %s : %s chevauche un autre morceau" % (self.nom, cle))
        b = np.pad(im, ((m, m), (0, 0), (0, 0)), mode="edge")
        b = np.pad(b, ((0, 0), (m, m), (0, 0)), mode="wrap" if tour else "edge")
        self.a[y:y + h + 2 * m, x:x + l + 2 * m] = b
        self.pris[y:y + h + 2 * m, x:x + l + 2 * m] = True
        self.lieux[cle] = (x + m, y + m, l, h)
        return x + m, y + m

    def loger(self, l, h, toit):
        """Coin de la place la plus basse où un morceau (l, h) tient, marges comprises, sous le profil « toit » (mis à jour)."""
        m = np.lib.stride_tricks.sliding_window_view(toit, l).max(1)
        x = int(np.argmin(m))
        y = int(m[x])
        toit[x:x + l] = y + h
        return x, y

    def ranger(self):
        """Range de nouveau toutes les images au plus serré, les plus hautes d'abord : à appeler avant de dessiner quoi que ce soit avec elles. Une grande image de moins à garder
        en mémoire pour la carte graphique."""
        m = self.marge
        l = [(cle, self.a[y - m:y + h + m, x - m:x + b + m].copy()) for cle, (x, y, b, h) in self.lieux.items()]
        self.a[:], self.pris[:], self.toit = 0, False, np.zeros(self.L, int)
        for cle, b in sorted(l, key=lambda q: (-q[1].shape[0], -q[1].shape[1], q[0])):
            h, c = b.shape[:2]
            x, y = self.loger(c, h, self.toit)
            if y + h > self.H:
                raise SystemExit("planche %s pleine : %s" % (self.nom, cle))
            self.a[y:y + h, x:x + c], self.pris[y:y + h, x:x + c] = b, True
            self.lieux[cle] = (x + m, y + m, c - 2 * m, h - 2 * m)
        self.x, self.y, self.h = 0, int(self.toit.max()), 0

    def image(self):
        from PIL import Image
        a = np.clip(self.a, 0, 1)
        return Image.fromarray((a * 255 + 0.5).astype(np.uint8), "RGBA")


# ------------------------------------------------------------------------------------------------ fichiers
def texte_obj(faces, planche, mtl):
    """Fichier OBJ de Forge : v, vt, vn, vc (couleur des sommets, reconnue par Forge)."""
    d = [{}, {}, {}, {}]
    corps, mat = [], None

    def ind(k, t):
        return d[k].setdefault(t, len(d[k]) + 1)

    def n_(v, p):                                                        # nombres courts : des milliers de petits fichiers
        s = ("%.*f" % (p, v)).rstrip("0").rstrip(".")
        return "0" if s in ("-0", "") else s
    for f in sorted(faces, key=lambda q: (q.lum, q.mat or "")):
        m = "lumiere" if f.lum else f.mat or "corps"
        if m != mat:
            corps.append("usemtl " + m)
            mat = m
        n = f.normale()
        nn = ind(2, " ".join(n_(v, 2) for v in n))
        l = []
        for p, t, c in zip(f.p, f.uv, f.vc):
            l.append("%d/%d/%d/%d" % (ind(0, " ".join(n_(v, 4) for v in p / 16)), ind(1, n_(t[0] / planche.L, 5) + " " + n_(t[1] / planche.H, 5)), nn,
                                      ind(3, " ".join(n_(v, 3) for v in np.clip(c, 0, 1)) + " 1")))
        corps.append("f " + " ".join(l))
    out = ["mtllib " + mtl]
    for nom, q in zip(("v", "vt", "vn", "vc"), d):
        out += [nom + " " + k for k in q]
    return "\n".join(out + corps) + "\n"


def texte_mtl(tex):
    """corps : tintindex 0 (celui de Forge, sans effet si le bloc n'a pas de teinte) ; bois : jamais teinté ; lumiere : plein éclairage."""
    return "newmtl corps\nmap_Kd %s\nKa 0 0 0\nnewmtl bois\nmap_Kd %s\nKa 0 0 0\nforge_TintIndex -1\nnewmtl lumiere\nmap_Kd %s\nKa 1 1 1\n" % (tex, tex, tex)


def binaire(pieces, planches, dossier):
    """Toutes les pièces dans un seul fichier, lu d'un coup par le jeu (ModelesArbres.java) : des milliers de petits fichiers coûtaient plusieurs secondes au démarrage.
    pieces : [(nom, [[faces de près, de loin, d'horizon] par case])] ; chaque version : [(face dans le repère de sa case, planche)]. Entiers gros-boutistes ;
    par face : planche (+ 16 si elle prend la teinte), normale (3 octets), puis 4 sommets : x, y, z en 1/2048 de bloc, u, v en 1/65535 de l'image, rouge, vert, bleu."""
    import struct
    texte = lambda s: struct.pack(">H", len(s.encode())) + s.encode()  # noqa: E731
    noms = [p.nom for p in planches]
    tete, corps, total = [struct.pack(">IH", 0x41524231, len(noms))] + [texte("%s:block/%s" % (dossier, n)) for n in noms] + [struct.pack(">H", len(pieces))], [], 0
    for nom, cases in pieces:
        tete.append(texte(nom) + struct.pack(">H", len(cases)))
        for versions in cases:
            tete.append(struct.pack(">3H", *(len(v) for v in versions)))
            for v in versions:
                for f, pl in v:
                    n = np.trunc(f.normale() * 127).astype(int)
                    o = [struct.pack(">B3b", noms.index(pl.nom) + (0 if f.mat == "bois" else 16), *n)]
                    for i in (0, 1, 2, len(f.p) - 1):                    # un triangle répète son dernier point
                        p, u, c = np.round(f.p[i] / 16 * 2048).astype(int), f.uv[i], (np.clip(f.vc[i], 0, 1) * 255).astype(int)
                        o.append(struct.pack(">3h2H3B", *p, int(round(u[0] / pl.L * 65535)), int(round(u[1] / pl.H * 65535)), *c))
                    corps.append(b"".join(o))
                    total += 1
    return b"".join(tete) + struct.pack(">I", total) + b"".join(corps)


# ------------------------------------------------------------------------------------------------ quelles cases portent les faces
def repartir(faces, interdites=(), portee=16.0, coeur=(0, 0, 0), dabord=(), seulement=None, essais=60, large=0.0):
    """{case: faces} : chaque face va à une case dont elle ne s'écarte pas de plus d'un bloc (limite du jeu : au-delà, le morceau de carte peut
    être masqué trop tôt). Le moins de cases possible, la case du cœur d'abord. Les points restent dans le repère du cœur.
    dabord : cases qui existent de toute façon (tronc), servies en premier ; seulement : ne se servir que de ces cases (versions de loin)."""
    possibles = []
    for f in faces:
        lo, hi = f.p.min(0), f.p.max(0)
        for e in (portee + 1e-6, large + 1e-6):                         # « large » : la portée des rares faces qui ne tiennent nulle part autrement (voir arbres.tenir)
            a = np.ceil((hi - 16 - e) / 16).astype(int)
            b = np.floor((lo + e) / 16).astype(int)
            s = {(i, j, k) for i in range(a[0], b[0] + 1) for j in range(a[1], b[1] + 1) for k in range(a[2], b[2] + 1)} - set(interdites)
            if seulement is not None:
                s &= set(seulement)
            if s:
                break
        if not s:
            raise SystemExit("face trop grande ou hors de portée : %s %s" % (lo.round(1), hi.round(1)))
        possibles.append(s)
    def essai(alea):
        reste, out = set(range(len(faces))), {}
        for i in sorted(reste):
            q = [c for c in dabord if c in possibles[i]]
            if q:                                                       # la case du tronc la plus proche du milieu de la face
                m = faces[i].p.mean(0) / 16 - 0.5
                out.setdefault(min(q, key=lambda c: (abs(c[0] - m[0]) + abs(c[1] - m[1]) + abs(c[2] - m[2]), c)), []).append(i)
                reste.discard(i)
        while reste:
            n = {}
            for i in reste:
                for c in possibles[i]:
                    n[c] = n.get(c, 0) + 1
            if not out and coeur in n and not dabord:
                c = coeur
            else:                                                       # la case qui sert le plus, avec un peu de hasard pour trouver mieux
                c = max(n, key=lambda q: (n[q] * (1 + (alea.uniform(-0.35, 0.35) if alea else 0)), -abs(q[0]) - abs(q[2]) - 0.5 * abs(q[1]), q))
            pris = [i for i in reste if c in possibles[i]]
            out[c] = sorted(pris)
            reste -= set(pris)
        for c in sorted(out, key=lambda q: len(out[q])):               # une case dont toutes les faces tiennent ailleurs disparaît
            if c == coeur or c in dabord:
                continue
            ailleurs = {}
            for i in out[c]:
                k = [q for q in out if q != c and q in possibles[i]]
                if not k:
                    break
                ailleurs[i] = max(k, key=lambda q: len(out[q]))
            else:
                for i, q in ailleurs.items():
                    out[q].append(i)
                del out[c]
        return out
    out = min([essai(None)] + [essai(np.random.default_rng(g)) for g in range(essais)], key=lambda o: (len(o), -len(o.get(coeur, ()))))
    return {c: [faces[i] for i in l] for c, l in out.items()}
