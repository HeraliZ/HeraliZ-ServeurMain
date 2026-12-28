"""Véhicules à fouiller et de décor (blocs de heraliz_loot, identifiants et collisions d'origine) : voitures, police, pick-up, fourgons, ambulance, bus, camions-citernes.
Voitures d'aujourd'hui, sans marque, abandonnées depuis des années : peinture passée, boue, vitres sales ou brisées, pneus à plat.
Repère d'un véhicule : x vers l'avant, y en haut, z vers sa droite, une unité = ECH points ; dans le bloc (« facing=south »), l'avant regarde le nord."""
from outils_rue2 import *

FOUILLEES = {"civilian_vehicle_%d" % i for i in range(1, 10)} | {"van_blue"}                                                 # les neuf voitures à fouiller (blocs t1_vehicule_civil_1 à 9) : elles ont un modèle « coffre ouvert »
# ce qui s'ouvre, par silhouette, et de combien : « malle » (le dessus du coffre, charnière au pied de la lunette), « hayon » (la lunette seule, charnière au toit),
# « grand_hayon » (lunette et dessus du coffre ensemble), « ridelle » (rabattue vers l'arrière). Tout reste dans les cases de la voiture.
OUVERTURES = {"berline": ("malle", 78), "grande": ("malle", 78), "coupe": ("grand_hayon", 33), "compacte": ("hayon", 58), "break": ("hayon", 76), "pickup": ("ridelle", -86)}
ECH = 1.957                                                                                                   # une voiture longue de 46 unités fait 90 points : l'encombrement d'origine
NOIR = "#141516"

# silhouettes : arrière, angle arrière, pied de lunette, pied de pare-brise, aile avant, bout du capot, pare-chocs ; pavillon ; essieux ; portières (avant, milieu, arrière)
FORMES = {
    "berline": dict(x=(-15.0, -12.8, -10.6, 18.2, 26.5, 29.4, 31.0), toit=((10.6, 14.6), (3.0, 15.2), (-3.6, 14.6)), ess=(-7.4, 22.2), por=(16.6, 6.0, -4.2), b=(10.0, 9.0), malle=True),
    "grande": dict(x=(-15.2, -13.2, -9.4, 17.0, 26.6, 30.2, 31.2), toit=((9.4, 14.3), (3.0, 14.8), (-3.0, 14.3)), ess=(-7.8, 22.4), por=(15.4, 5.6, -4.0), b=(9.7, 9.2), malle=True),
    "coupe": dict(x=(-15.0, -13.0, -12.2, 17.4, 26.5, 29.6, 31.0), toit=((9.0, 14.0), (2.4, 14.6), (-2.6, 14.0)), ess=(-7.4, 22.2), por=(15.8, 2.4, 2.4), b=(9.9, 8.8), malle=True),
    "compacte": dict(x=(-10.6, -9.0, -8.7, 16.4, 23.8, 26.4, 27.7), toit=((9.4, 14.6), (3.0, 15.0), (-5.6, 14.2)), ess=(-4.9, 19.8), por=(14.8, 5.2, -2.6), b=(9.8, 9.0), malle=False),
    "pickup": dict(x=(-16.4, -14.8, 0.4, 17.6, 26.5, 29.8, 31.0), toit=((10.4, 15.4), (6.4, 15.8), (1.2, 15.4)), ess=(-8.0, 22.2), por=(15.8, 3.0, 3.0), b=(10.2, 9.6), malle=True),
    "break": dict(x=(-15.2, -13.4, -13.2, 18.0, 26.5, 29.6, 31.0), toit=((10.6, 15.4), (1.0, 15.9), (-11.4, 15.2)), ess=(-7.6, 22.2), por=(16.6, 6.2, -4.0), b=(10.4, 9.4), malle=False),
}


class Vehicule:
    """Ce que tous les véhicules partagent : repère, faces, peinture, vitres, roues."""

    def __init__(self, o, coul, g, D=2.2, milieu=8.0, centre=(7.5, 0.0, 7.5), tole_=None, brulee=False, W=11.0, B=10.5, T=8.2, ech=ECH):
        self.ech = ech; self.o, self.coul, self.g, self.D, self.milieu, self.c, self.tole, self.brulee = o, coul, g, D, milieu, np.asarray(centre, float), tole_ or (lambda p: p), brulee; self.W, self.B, self.T = W, B, T

    def P(self, x, y, z): x, y, z = self.tole(np.array([x, y, z], float)); return self.c + np.array([z, y, self.milieu - x]) * self.ech

    ouverture = None                                                                                          # (genre, angle) si ce n'est pas celui de la silhouette (OUVERTURES)
    ouvert = False                                                                                            # voiture fouillée : malle, hayon ou ridelle ouverts (modèle « _ouvert »)

    @contextlib.contextmanager
    def leve(self, xh, yh, angle):
        """Ce qui est monté dedans tourne autour d'une charnière en travers de la voiture, en (xh, yh) : angle > 0 lève ce qui est derrière elle (malle, hayon), < 0 le rabat (ridelle).
        Voiture fermée (ou angle nul) : rien ne bouge. Les faces gardent leurs images : celles de la voiture fermée."""
        if not self.ouvert or not angle: yield; return
        av = self.tole; a = math.radians(angle); c, s = math.cos(a), math.sin(a)
        def tourne(p): x, y, z = av(p); dx, dy = x - xh, y - yh; return np.array([xh + dx * c + dy * s, yh - dx * s + dy * c, z])
        self.tole = tourne; yield; self.tole = av

    def lire(self, T):
        """Coordonnées de la toile dans le repère du véhicule, et sa normale."""
        Q = (T.P - self.c) / self.ech; return self.milieu - Q[..., 2], Q[..., 1], Q[..., 0], np.array([-T.n[2], T.n[1], T.n[0]])

    def q(self, pts, p, cle=None, D=None, double=False, ajour=False):
        """Face à quatre points (haut gauche, haut droit, bas droit, bas gauche vus de dehors) ; coupée en deux triangles si elle est gauchie."""
        P = [self.P(*a) for a in pts]; n = np.cross(P[2] - P[0], P[3] - P[1]); n = n / max(1e-9, np.linalg.norm(n)); plane = all(abs((P[i] - P[0]) @ n) < 0.18 for i in (1, 2, 3))
        for l in ([P] if plane else [[P[0], P[1], P[2], P[2]], [P[0], P[2], P[3], P[3]]]):
            if np.linalg.norm(np.cross(l[1] - l[0], l[2] - l[0])) < 1e-6: continue
            f = self.o.plan(l, p, cle, D or self.D, double=double)
            if ajour: ajouree(f)

    def cote(self, s, pts, p, **k):
        """Face d'un flanc : points donnés vus de la droite (s = 1), retournés pour la gauche."""
        L = [(x, y, z * s) for x, y, z in pts]; self.q(L if s > 0 else [L[1], L[0], L[3], L[2]], p, **k)

    def poly(self, pts, p, D=None, cle=None, double=False, ajour=False):
        """Polygone plat et convexe (points donnés dans l'ordre, vus de dehors dans le sens des aiguilles d'une montre), coupé en faces à quatre points qui lisent la même image."""
        V = [self.P(*a) for a in pts]; n = -np.sum([np.cross(V[i], V[(i + 1) % len(V)]) for i in range(len(V))], 0); n /= np.linalg.norm(n); h = np.array([0, 1.0, 0]) if abs(n[1]) < 0.9 else np.array([0, 0, -1.0]); ev = -(h - n * (h @ n)); ev /= np.linalg.norm(ev); eu = np.cross(-ev, n); A = np.array(V)
        s, t = A @ eu, A @ ev; tl = A[0] + eu * (s.min() - s[0]) + ev * (t.min() - t[0]); w, H = np.ptp(s), np.ptp(t); cle = cle or self.o._cle(); N = len(V)
        for i in range((N - 1) // 2):
            I = [i, i + 1, N - 2 - i, N - 1 - i] if N - 2 - i > i + 1 else [i, i + 1, N - 1 - i, N - 1 - i]; f = Face(tl, eu, ev, w, H, p, D=D or self.D, rond=0.0); f.pts = np.stack([(A[I] - tl) @ eu, (A[I] - tl) @ ev], 1); self.o._ajoute(f, cle, False, double, False)
            if ajour: ajouree(f)

    # ------------------------------------------------------------------------ peinture
    def laque(self, T, coul=None, poussiereux=1.0):
        """Peinture passée par le soleil, poussière dessus, boue en bas, rouille rare aux ailes et aux bas de caisse."""
        X, Y, Z, n = self.lire(T); g = self.g; coul = coul or self.coul
        if self.brulee: self.cendre(T, Y); return
        T.fond(coul); T.c *= (0.93 + 0.12 * bruit3(T.P, 0.10, g, 3))[..., None]; T.b += 0.25; dessus = abs(n[1]) > 0.6
        if dessus: T.c = mel(T.c, hexa("#a29a88"), poussiereux * (0.18 + 0.22 * bruit3(T.P, 0.09, g + 1, 3)))
        else: T.c *= (0.82 + 0.26 * lisse(2.4, 8.4, Y))[..., None]
        ro = lisse(0.70, 0.79, bruit3(T.P, 0.17, g + 3, 4) + 0.22 * lisse(5.0, 2.4, Y)); T.c = mel(T.c, hexa("#6e4429") * (0.75 + 0.5 * bruit3(T.P, 0.6, g + 4, 3))[..., None], 0.85 * ro)
        if not dessus: T.c = mel(T.c, hexa("#6d604b"), 0.60 * lisse(5.0, 2.2, Y + 2 * (bruit3(T.P, 0.22, g + 5, 3) - 0.5)))

    def cendre(self, T, Y):
        g = self.g; q, r = bruit3(T.P, 0.10, g, 4), bruit3(T.P, 0.28, g + 1, 4); T.fond("#5f4232"); T.c = mel(T.c, hexa("#80543a"), lisse(0.45, 0.65, r)); T.c = mel(T.c, hexa("#77716a"), 0.85 * lisse(0.52, 0.66, q)); T.c = mel(T.c, hexa("#2a2421"), 0.85 * lisse(0.52, 0.36, q)); T.c = mel(T.c, hexa("#1d1916"), 0.6 * lisse(8.6, 11.0, Y) * lisse(0.3, 0.6, r)); T.grain(0.10, 1.2, g + 2, 2); T.h += 0.3 * r

    def feuilles(self, T, densite=60):
        a = np.random.default_rng(self.g + 77)
        for i in range(0 if self.brulee else int(T.w * T.h_ / densite)): x, y, t = a.uniform(0, T.w), a.uniform(0, T.h_), a.uniform(0, 3.1); u, w = (T.s - x) * math.cos(t) + (T.t - y) * math.sin(t), -(T.s - x) * math.sin(t) + (T.t - y) * math.cos(t); T.mettre((np.hypot(u / 0.95, w / 0.45) - 1) * 0.4, ("#6d4a26", "#84602f", "#5b5a2c")[i % 3], 0.95)

    def trait_(self, T, d, coul=NOIR, force=0.85, ep=0.10): T.mettre((d - ep) * self.ech, coul, force)

    plein = False                                                                                             # rien de construit derrière les vitres : une vitre brisée montre du noir
    loin = False                                                                                              # version de loin : roues peintes, vitres fermées, ni intérieur ni relief

    def ou(self, T, X, Y, x, y):
        """Place, sur la toile, du point (x, y) du véhicule."""
        i = np.unravel_index(np.argmin(np.hypot(X - x, Y - y)), X.shape); return float(T.s[i]), float(T.t[i])

    def roues_peintes(self, T, X, Y, xs, r, jante="#8b8f8e"):
        """De loin, les roues sont peintes sur le flanc, qui descend jusqu'au sol."""
        T.a = np.where(Y > 2.4, T.a, 0.0)
        for x in xs: d = np.hypot(X - x, Y - r); T.a = np.where(d < r, 1.0, T.a); T.c = np.where((d < r)[..., None], hexa("#232426" if not self.brulee else "#14110f"), T.c); T.c = np.where((d < r * 0.62)[..., None], hexa(jante if not self.brulee else "#6b4a35"), T.c); T.c = np.where((d < r * 0.2)[..., None], hexa("#33363a"), T.c)

    def arches(self, T, X, Y, Z, xs, r, W0=6.5):
        for x in xs: d = np.hypot(X - x, Y - r); T.mettre(np.where(np.abs(Z) > W0, d - r * 1.20, 9) * self.ech, "#0b0c0c", 1); T.mettre(np.where(np.abs(Z) > W0, np.abs(d - r * 1.25) - 0.13, 9) * self.ech, "#6f7274" if not self.brulee else "#5d4a3a", 0.45)

    def verre_sombre(self, T, U, Y):
        """Vitre entière vue du dehors : sombre, reflets, poussière, coulures."""
        T.fond("#1b2226"); t = (U * 0.55 + Y) % 7.4; T.c = mel(T.c, hexa("#4d5f67"), 0.50 * lisse(1.0, 1.6, t) * lisse(3.4, 2.8, t) + 0.30 * lisse(4.0, 4.2, t) * lisse(4.9, 4.7, t)); T.c = mel(T.c, hexa("#8d8674"), 0.34 * lisse(0.42, 0.8, bruit3(T.P, 0.22, self.g + 11, 3))); T.b += 0.4; return T.c.copy()

    def vitres(self, T, U, V, L):
        """Vitres : [(distance signée, état)] ; « s » sombre et sale, « f » étoilée, « c » brisée (éclats au bord), « v » vide. U, V : coordonnées sur la face."""
        g = self.g
        for i, (d, e) in enumerate(L):
            if self.loin: e = "s"
            T.mettre((np.abs(d) - 0.20) * self.ech, "#101112", 0.95); k = d < -0.10
            if not k.any(): continue
            cx, cy = U[k].mean(), V[k].mean(); r, an = np.hypot(U - cx, V - cy), np.arctan2(V - cy, U - cx)
            if e in "sf":
                c0 = T.c.copy(); v = self.verre_sombre(T, U, V); T.c = np.where(k[..., None], v, c0)
                if e == "f": w = np.abs(((an + 0.18 * np.sin(r * 1.9 + i)) * 15 / (2 * math.pi)) % 1 - 0.5); m = (w * r * 0.42 < 0.07) | (np.abs((r + 0.25 * np.sin(an * 7)) % 1.6 - 0.4) < 0.07) & (r < 5.6); T.c = np.where((k & m)[..., None], hexa("#a9b8bb") * np.clip(1.12 - 0.09 * r, 0.32, 1)[..., None], T.c); T.c = np.where((k & (r < 0.4))[..., None], hexa("#c0cbca"), T.c)
            else:
                z = 0.0 if e == "v" else 0.18 + 1.4 * np.abs(((an * 6.5 / math.pi + 0.3 * np.sin(an * 3 + g)) % 1) - 0.5) * (0.5 + 0.9 * (np.sin(an * 5 + g + i) > 0)); ec = -d < z + 0.10; T.c = np.where((k & ec)[..., None], np.where((-d > z - 0.06)[..., None], hexa("#9fb0ae"), hexa("#46555a")), T.c)
                if self.plein: T.c = np.where((k & ~ec)[..., None], hexa("#0d0f10") * (0.8 + 0.9 * bruit3(T.P, 0.12, g + 12, 3))[..., None], T.c)
                else: T.a = np.where(k & ~ec, 0.0, T.a)

    # ------------------------------------------------------------------------ roues et dessous
    def roue(self, x, s, r=3.7, l=2.6, plat=0.0, jante="#8f9393", N=12, z=None, D=None):
        """Roue ; plat : pneu crevé, en unités."""
        C = self.c + np.array([(z if z is not None else self.W + 0.1) * s, r - plat, self.milieu - x]) * self.ech; roue_vehicule(self.o, C, np.array([float(s), 0, 0]), r * self.ech, l * self.ech, N, plat * self.ech, jante, self.brulee, D or self.D + 0.4)

    def plancher(self, x0, x1, y=2.4, w=None, xs=()):
        w = w or self.W
        def f(T): fonte(T, "#35342f", self.g + 31, 0.6)
        self.q([(x0, y, w), (x1, y, w), (x1, y, -w), (x0, y, -w)], f, D=0.7)


def d_rect(U, V, x0, y0, x1, y1, r=0.0):
    """Distance signée à un rectangle, dans des coordonnées quelconques."""
    a, b = np.abs(U - (x0 + x1) / 2) - abs(x1 - x0) / 2 + r, np.abs(V - (y0 + y1) / 2) - abs(y1 - y0) / 2 + r; return np.hypot(np.maximum(a, 0), np.maximum(b, 0)) + np.minimum(np.maximum(a, b), 0) - r


def d_poly(T, U, V, pts):
    s, t = T.s, T.t; T.s, T.t = U, V; d = T.poly(pts); T.s, T.t = s, t; return d


def d_seg(U, V, x0, y0, x1, y1):
    k = np.clip(((U - x0) * (x1 - x0) + (V - y0) * (y1 - y0)) / max(1e-9, (x1 - x0) ** 2 + (y1 - y0) ** 2), 0, 1); return np.hypot(U - x0 - (x1 - x0) * k, V - y0 - (y1 - y0) * k)


def roue_vehicule(o, C, Z, r, l, N, plat, jante, brulee, D):
    """Roue (points du monde) : bande de roulement, flanc, jante à cinq branches ; plat : écrasée au sol."""
    A, B = np.array([0, -1.0, 0]), np.cross(Z, np.array([0, -1.0, 0]))
    def pt(k, z):
        t = 2 * math.pi * (k - 0.5) / N; p = A * math.cos(t) * r + B * math.sin(t) * r
        if plat and -p[1] > r - plat: e = -p[1] - (r - plat); p = p + np.array([0, e, 0]) + B * np.sign(p @ B) * e * 0.5
        return C + p + Z * z
    def gomme(T): T.fond("#26272a" if not brulee else "#5a4030"); q = np.abs((T.t / T.h_ * 4) % 1 - 0.5); T.c *= (0.72 + 0.38 * (q < 0.34))[..., None]; T.h += 0.3 * (q < 0.34); T.c = mel(T.c, hexa("#6f5f47"), 0.35 * lisse(0.45, 0.8, bruit3(T.P, 0.4, 51, 3))); T.grain(0.08, 2, 52, 2)
    def flanc(T):
        x, y = T.s - T.w / 2, T.t - T.h_ / 2; d = np.hypot(x, y); R = T.w / 2; a = np.arctan2(y, x); T.fond("#232426" if not brulee else "#4d382b"); T.c *= (0.90 + 0.18 * np.sin(d / R * 26) ** 2)[..., None]; T.h += 0.5 * lisse(R * 0.64, R * 0.74, d) * lisse(R, R * 0.9, d); T.c = np.where((d < R * 0.64)[..., None], hexa(jante) * (0.78 + 0.36 * bruit3(T.P, 0.5, 53, 3))[..., None], T.c); T.mettre(np.abs(d - R * 0.64) - R * 0.035, "#0e0f10", 0.9)
        t = np.abs(((a * 5 / (2 * math.pi)) % 1) - 0.5); T.mettre(np.where((d > R * 0.22) & (d < R * 0.56), 0.22 - t, 9), "#101112", 0.95, haut=-0.6, rond=0.1); T.mettre(d - R * 0.14, "#6b6e6e" if not brulee else "#3d2c22", 1, haut=0.3, rond=0.3); [T.mettre(T.disque(T.w / 2 + R * 0.19 * math.cos(q), T.h_ / 2 + R * 0.19 * math.sin(q), R * 0.028), "#2a2c2e", 0.9) for q in np.arange(5) * 2 * math.pi / 5 + 0.3]
        T.c = mel(T.c, hexa("#6e4429"), (0.30 if not brulee else 0.6) * lisse(0.5, 0.75, bruit3(T.P, 0.4, 54, 3))); T.c = mel(T.c, hexa("#6f5f47"), 0.30 * lisse(0.5, 0.85, bruit3(T.P, 0.3, 55, 3)))
    with o.piece("roue_%d_%d_%d_%s" % (round(r * 10), round(l * 10), round(plat * 10), jante)):
        for k in range(N): o.plan([pt(k, 0), pt(k + 1, 0), pt(k + 1, -l), pt(k, -l)], gomme, "gomme", D * 0.6)
        V = [pt(k, 0) for k in range(N)]
        for i in range((N - 2) // 2 + (N % 2)): q = [V[i], V[i + 1], V[N - 2 - i], V[N - 1 - i]] if N - 2 - i > i + 1 else [V[i], V[i + 1], V[N - 1 - i], V[N - 1 - i]]; o._bout(q, V, flanc, "flanc", D, Z, A, C, r, False)


# ------------------------------------------------------------------------------------------------ voitures
class Auto(Vehicule):
    """Voiture : silhouette de FORMES ; vitres : pare-brise, lunette, gauche avant et arrière, droite avant et arrière."""

    r, texte_ = 3.7, None                                                                                     # rayon des roues ; mot peint sur les flancs : (texte, x, y, hauteur, couleur)

    def __init__(self, o, coul, forme, vitres="ssssss", livree=None, calandre="barres", galerie=False, **k):
        G = FORMES[forme]; k.setdefault("milieu", (G["x"][0] + G["x"][6]) / 2); super().__init__(o, coul, **k); self.G, self.v, self.livree, self.calandre, self.galerie, self.forme = G, vitres, livree, calandre, galerie, forme; x = G["x"]; self.pente = (G["b"][0], (G["b"][1] - G["b"][0]) / (x[4] - x[1]))

    def b(self, x): return self.pente[0] + (x - self.G["x"][1]) * self.pente[1]

    def caisse(self, T):
        """Carrosserie : tout est dessiné par sa place sur la voiture (portières, passages de roue, phares, feux, calandre, plaques)."""
        X, Y, Z, n = self.lire(T); G = self.G; x0, x1, lun, cow, ail, nez, pc = G["x"]; A = np.abs; mi = X.mean(); br = self.brulee; clair = mel(hexa(self.coul), [1, 1, 1], 0.35) if not br else hexa("#5a4a3c")
        self.laque(T)
        if self.livree:                                                                                      # deuxième couleur : (teinte, fonction qui dit où)
            base = T.c.copy(); m = self.livree[1](X, Y, Z, n); self.laque(T, self.livree[0]); T.c = np.where(np.broadcast_to(m, X.shape)[..., None], T.c, base)
        flanc, dessus = A(n[2]) > 0.72, A(n[1]) > 0.72; b = self.b(X)
        if flanc:
            pa, pm, pr = G["por"]; [self.trait_(T, np.where(Y > 3.3, A(X - x), 9)) for x in {pa, pm}]
            if pr != pm: self.trait_(T, np.minimum(d_seg(X, Y, pr, 10.4, pr + 0.4, 7.6), d_seg(X, Y, pr + 0.4, 7.6, pr + 1.8, 3.3)))
            self.trait_(T, np.where((X > pr + 1.6) & (X < pa), A(Y - 3.3), 9)); self.trait_(T, np.where((X > pr + 1.8) & (X < pa + 0.6), A(Y - 5.6), 9), "#212325", 0.9, 0.26); self.trait_(T, np.where(X > x1 - 0.5, A(Y - 7.5), 9), clair, 0.30, 0.10)
            for x in {pa - 8.4, pr + 2.2} if pr != pm else {pa - 11.0}: self.trait_(T, np.maximum(A(X - x) - 0.85, A(Y - 8.3) - 0.26), "#191a1c", 0.95, 0.0); self.trait_(T, np.maximum(A(X - x) - 0.7, A(Y - 8.45) - 0.09), "#8b8d8b", 0.8, 0.0)
            if Z.mean() > 0: self.trait_(T, A(np.hypot(X - G["ess"][0] + 2.6, Y - 8.4) - 0.75), NOIR, 0.7, 0.07)
        if flanc or (A(n[0]) > 0.4 and not dessus): self.arches(T, X, Y, Z, G["ess"], self.r)
        if flanc and self.loin and Y.min() < 1: self.roues_peintes(T, X, Y, G["ess"], self.r)
        if flanc and self.texte_: s, t = self.ou(T, X, Y, *self.texte_[1:3]); T.texte(self.texte_[0], s, t, self.texte_[3] * self.ech, self.texte_[4], force=0.92)
        if not dessus and A(n[0]) > 0.25: self.avant(T, X, Y, Z, n) if mi > cow else self.arriere(T, X, Y, Z, n) if mi < lun + 1 else None
        if dessus and mi > cow - 0.5:
            self.trait_(T, np.where(X < nez - 0.6, A(A(Z) - (self.B - 1.4)), 9)); self.trait_(T, A(A(Z) - (3.4 + (nez - X) * 0.16)), mel(hexa(self.coul), [0, 0, 0], 0.35), 0.40, 0.12); self.trait_(T, np.where(A(Z) < self.B - 1.4, A(X - nez + 0.7), 9)); self.trait_(T, np.where(A(Z) < self.B - 1, A(X - cow - 0.8), 9), "#17181a", 0.85, 0.34)
            for s in (-1, 1): self.trait_(T, d_seg(X, Z, cow + 0.9, 1.0 * s + 3.0, cow + 0.6, 8.0 * s + 1.0), "#0e0f10", 0.9, 0.11)
        elif dessus and mi < lun and G["malle"]: self.trait_(T, np.where(X < lun - 0.5, A(A(Z) - (self.B - 1.8)), 9))
        if dessus: self.feuilles(T)

    def avant(self, T, X, Y, Z, n):
        A = np.abs; br = self.brulee; pc = self.G["x"][6]; self.trait_(T, np.where(Y < 5.7, 0.0, 9.0), "#2a2c2e", 0.92 if not br else 0.0, 0.5); self.trait_(T, A(Y - 5.7), NOIR, 0.9, 0.08); ph = np.maximum(4.7 - A(Z), A(Y - 7.1) - 0.85)
        cal = np.maximum(A(Z) - (4.0 if self.calandre != "large" else 4.4), A(Y - 7.1) - 0.80); self.trait_(T, cal, "#0e0f10", 1, 0.0)
        self.trait_(T, np.where(cal < -0.12, A((Y - 7.1) % 0.52 - 0.26) if self.calandre == "barres" else A((Z * 1.0) % 0.9 - 0.45), 9), "#74787a", 0.75, 0.07); self.trait_(T, A(cal), "#80847f", 0.7, 0.10); self.trait_(T, np.maximum(A(Z) - 4.8, A(Y - 3.4) - 0.6), "#0c0d0e", 0.95, 0.0)
        self.trait_(T, ph, "#bfc6c3" if not br else "#15120f", 1, 0.0); self.trait_(T, np.where(ph < -0.12, np.minimum(A((A(Z) - 6.0) % 2.3), A(Y - 7.0)), 9), "#7f888a", 0.7, 0.09); self.trait_(T, np.where((ph < 0) & (A(Z) > 8.7) & (A(n[0]) > 0.5), 0, 9), "#8f5a22" if not br else "#15120f", 0.9, 0.1); self.trait_(T, A(ph), NOIR, 0.85, 0.11)
        for s in (-1, 1): self.trait_(T, np.hypot(Z - 7.2 * s, Y - 3.6) - 0.62, "#8b9290", 0.85, 0.0); self.trait_(T, A(np.hypot(Z - 7.2 * s, Y - 3.6) - 0.70), NOIR, 0.9, 0.10)
        self.plaque_(T, Z, Y, 4.75)

    def arriere(self, T, X, Y, Z, n):
        A = np.abs; br = self.brulee; ys = 8.15 if self.G["malle"] else 8.4; self.trait_(T, np.where(Y < 6.1, 0.0, 9.0), "#2a2c2e", 0.9 if not br else 0.0, 0.5); self.trait_(T, A(Y - 6.1), NOIR, 0.9, 0.08); fe = np.maximum(5.8 - A(Z), A(Y - ys) - 1.05)
        self.trait_(T, fe, "#771c17" if not br else "#17110e", 1, 0.0); self.trait_(T, np.where((fe < 0) & (A(n[0]) > 0.7), np.maximum(A(Y - ys + 0.45) - 0.24, A(A(Z) - 7.4) - 1.0), 9), "#b0793a" if not br else "#17110e", 0.9, 0.0); self.trait_(T, np.where((fe < 0) & (A(n[0]) > 0.7), np.maximum(A(Y - ys + 0.45) - 0.24, A(A(Z) - 6.1) - 0.3), 9), "#c9c5b6" if not br else "#17110e", 0.9, 0.0); self.trait_(T, A(fe), NOIR, 0.85, 0.10)
        if not self.G["malle"]: self.trait_(T, np.where(Y > 6.2, A(A(Z) - (self.B - 1.2)), 9))
        self.trait_(T, np.maximum(A(Z) - 0.9, A(Y - ys - 1.05) - 0.18), "#191a1c", 0.95, 0.0); self.plaque_(T, Z, Y, ys - 0.2)
        if self.livree and self.livree[2:]: self.livree[2](self, T, X, Y, Z, n)

    def plaque_(self, T, Z, Y, y):
        A = np.abs; pl = np.maximum(A(Z) - 2.4, A(Y - y) - 0.62); br = self.brulee; self.trait_(T, pl, "#c4c0ae" if not br else "#3a322b", 1, 0.0); self.trait_(T, np.where(pl < -0.2, np.maximum(A((Z * 1.25 + self.g) % 1 - 0.5) - 0.28, 0.14 - A(np.sin(np.floor(Z * 1.25 + self.g) * 12.9 + self.g)) * 0.4 * (Y > y)), 9), "#24262a", 0.8, 0.0); self.trait_(T, A(pl), NOIR, 0.6, 0.07)

    def parechocs(self):
        """Pare-chocs en relief, devant et derrière."""
        x0, pc = self.G["x"][0], self.G["x"][6]; w = self.B - 2.2; e = 0.8
        def p(T): X, Y, Z, n = self.lire(T); plastique(T, "#2b2d2f" if not self.brulee else "#2a211b", self.g + 61, 0.12, 0.3); T.c = mel(T.c, hexa("#6d604b"), 0.45 * lisse(0.45, 0.8, bruit3(T.P, 0.2, self.g + 62, 3)))
        def devant(T):
            p(T); X, Y, Z, n = self.lire(T); self.trait_(T, np.maximum(np.abs(np.abs(Z) - 4.6) - 1.0, np.abs(Y - 3.7) - 0.45), "#0c0d0e", 0.9, 0.0); self.plaque_(T, Z, Y, 4.35)
            for s in (-1, 1): self.trait_(T, np.hypot(Z - 7.0 * s, Y - 4.2) - 0.72, "#8b9290" if not self.brulee else "#15120f", 0.9, 0.0); self.trait_(T, np.abs(np.hypot(Z - 7.0 * s, Y - 4.2) - 0.80), NOIR, 0.9, 0.12)
        for x, s in ((pc - 0.2, 1), (x0 + 0.2, -1)):
            a, b, y0, y1 = x, x + e * s, 3.0, 5.4; R = lambda L: L if s > 0 else [L[1], L[0], L[3], L[2]]
            self.q(R([(b, y1, w - 0.5), (b, y1, 0.5 - w), (b, y0, 0.5 - w), (b, y0, w - 0.5)]), devant if s > 0 else p); self.q(R([(a - 3.2 * s, y1, w + 1.9), (b, y1, w - 0.5), (b, y0, w - 0.5), (a - 3.2 * s, y0, w + 1.9)])[::1], p) if s > 0 else self.q([(b, y1, w - 0.5), (a - 3.2 * s, y1, w + 1.9), (a - 3.2 * s, y0, w + 1.9), (b, y0, w - 0.5)][::1], p)
            self.q([(b, y1, 0.5 - w), (a - 3.2 * s, y1, -w - 1.9), (a - 3.2 * s, y0, -w - 1.9), (b, y0, 0.5 - w)], p) if s > 0 else self.q([(a - 3.2 * s, y1, -w - 1.9), (b, y1, 0.5 - w), (b, y0, 0.5 - w), (a - 3.2 * s, y0, -w - 1.9)], p)
            self.q([(a - 0.4 * s, y1, 0.5 - w), (b, y1, 0.5 - w), (b, y1, w - 0.5), (a - 0.4 * s, y1, w - 0.5)] if s > 0 else [(b, y1, 0.5 - w), (a - 0.4 * s, y1, 0.5 - w), (a - 0.4 * s, y1, w - 0.5), (b, y1, w - 0.5)], p)

    def monter_loin(self):
        """Une douzaine de grandes faces."""
        self.loin = True; G = self.G; x0, x1, L, cow, ail, nez, pc = G["x"]; q, cote, b, c, B, T_ = self.q, self.cote, self.b, self.caisse, self.B, self.T; (xa, ya), (xm, ym), (xr, yr) = G["toit"]; self.tole = lambda p: p; bas = 2.4; xp, xt = pc - 0.6, x0 + 0.4; L = max(L, xt) if G["malle"] else xt + 0.6; ouvert = self.forme == "pickup"
        pm = G["por"][1]; bb = lambda x: b(x) + 0.6; pol = [(cow - 2.4, bb(cow)), (xa - 0.2, ya - 0.9), (xr + 0.8, yr - 0.9), (xr + (L - xr) * 0.8 + 1.0, bb(L))]
        def vf(T): c(T); X, Y, Z, n = self.lire(T); self.vitres(T, X, Y, [(d_poly(T, X, Y, pol), "s")])
        def vt(T, y0, y1): c(T); X, Y, Z, n = self.lire(T); self.vitres(T, Z, Y, [(d_poly(T, Z, Y, [(1.6 - B, y0), (B - 1.6, y0), (T_ - 1.0, y1), (1.0 - T_, y1)]), "s")])
        for s in (-1, 1): cote(s, [(xt, b(xt), B), (xp, b(xp), B), (xp, 0, B), (xt, 0, B)], c); cote(s, [(xr, yr, T_), (xa, ya, T_), (cow, b(cow), B), (L, b(L), B)], vf)
        q([(xp, b(xp), B), (xp, b(xp), -B), (xp, bas, -B), (xp, bas, B)], c); q([(xt, b(xt), -B), (xt, b(xt), B), (xt, bas, B), (xt, bas, -B)], c); q([(cow, b(cow), -B), (xp, b(xp), -B), (xp, b(xp), B), (cow, b(cow), B)], c)
        o2 = self.ouvert; genre, angle = self.ouverture or OUVERTURES[self.forme]; malle = genre in ("malle", "grand_hayon") and L > xt + 1; noir = lambda T: T.fond("#17181a" if not self.brulee else "#120f0d"); ch = (xr, yr, angle) if "hayon" in genre else (L, b(L), angle)
        if L > xt + 1:
            with self.leve(*(ch if malle else (0, 0, 0))): q([(xt, b(xt) - 0.1, -B), (L, b(L) - 0.1, -B), (L, b(L) - 0.1, B), (xt, b(xt) - 0.1, B)], c if not ouvert else lambda T: self.fond_benne(T), double=o2 and malle)
            if o2 and malle: q([(xt, b(xt) - 1.6, -B), (L, b(L) - 1.6, -B), (L, b(L) - 1.6, B), (xt, b(xt) - 1.6, B)], noir, "coffre_loin")
        q([(xr, yr, -T_), (xa, ya, -T_), (xa, ya, T_), (xr, yr, T_)], c); q([(xa, ya, T_), (xa, ya, -T_), (cow, b(cow), -B), (cow, b(cow), B)], lambda T: vt(T, b(cow) + 0.6, ya - 0.8))
        with self.leve(*(ch if "hayon" in genre else (0, 0, 0))): q([(xr, yr, -T_), (xr, yr, T_), (L, b(L), B), (L, b(L), -B)], lambda T: vt(T, b(L) + 0.7, yr - 0.8), double=o2 and "hayon" in genre)
        if o2 and "hayon" in genre: q([(xr - 0.6, yr - 1.2, 0.6 - T_), (xr - 0.6, yr - 1.2, T_ - 0.6), (L + 0.4, b(L), B - 0.6), (L + 0.4, b(L), 0.6 - B)], noir, "coffre_loin")
        if o2 and ouvert: q([(xt - 3.4, 7.0, B - 1.9), (xt - 3.4, 7.0, 1.9 - B), (xt, 6.9, 1.9 - B), (xt, 6.9, B - 1.9)], c, "ridelle_loin", double=True)
        return self

    def fond_benne(self, T): fonte(T, "#3d3c37", self.g + 71, 0.5); T.mettre(np.abs((T.t / T.h_ * 9) % 1 - 0.5) * 2 - 0.4, None); poussiere(T, 0.45, self.g + 72)

    def benne(self):
        """Benne ouverte du pick-up : plancher nervuré, parois intérieures, rebords."""
        x1, L = self.G["x"][1] + 0.2, self.G["x"][2] - 0.4; q, b, B = self.q, self.b, self.B; w, y = B - 1.5, 6.0; xt = x1 - 0.4
        def f(T): X, Y, Z, n = self.lire(T); fonte(T, "#45443f", self.g + 71, 0.5); T.mettre((np.abs((Z % 2.0) - 1.0) - 0.35) * self.ech, "#2f2e2b", 0.6, haut=0.6, rond=0.3); poussiere(T, 0.40, self.g + 72); self.feuilles(T, 45)
        def paroi(T): self.laque(T, "#4a4a45")
        q([(x1, y, -w), (L, y, -w), (L, y, w), (x1, y, w)], f)
        for s in (-1, 1): q([(L, b(L), w), (x1, b(x1), w), (x1, y, w), (L, y, w)] if s > 0 else [(x1, b(x1), -w), (L, b(L), -w), (L, y, -w), (x1, y, -w)], paroi, D=1.6); q([(x1, b(x1), w * s), (L, b(L), w * s), (L, b(L), B * s), (x1, b(x1), B * s)] if s > 0 else [(x1, b(x1), -B), (L, b(L), -B), (L, b(L), -w), (x1, b(x1), -w)], self.laque, D=1.6)
        q([(L, b(L), -w), (L, b(L), w), (L, y, w), (L, y, -w)][::1], paroi, D=1.6)
        with self.leve(*self.ridelle): q([(x1, b(x1), w), (x1, b(x1), -w), (x1, y, -w), (x1, y, w)], paroi, D=1.6)

    def monter(self, capot=True):
        G = self.G; x0, x1, L, cow, ail, nez, pc = G["x"]; q, cote, b, c, B, W, T_ = self.q, self.cote, self.b, self.caisse, self.B, self.W, self.T; yq = b(x1) - 0.2; (xa, ya), (xm, ym), (xr, yr) = G["toit"]; bas = 2.4
        for s in (-1, 1):
            cote(s, [(x1, b(x1), B), (ail, b(ail), B), (ail, bas, W), (x1, bas, W)], c); cote(s, [(ail, b(ail), B), (nez, 8.1, B - 2.0), (pc, 6.2, B - 2.3), (pc, 6.2, B - 2.3)], c); cote(s, [(ail, b(ail), B), (pc, 6.2, B - 2.3), (pc - 0.4, bas, B - 2.3), (ail, bas, W)], c)
            cote(s, [(x0 + 0.6, yq, B - 1.5), (x1, b(x1), B), (x0, 6.8, B - 1.9), (x0, 6.8, B - 1.9)], c); cote(s, [(x0, 6.8, B - 1.9), (x1, b(x1), B), (x1, bas, W), (x0 + 0.4, bas, B - 1.9)], c)
        q([(nez, 8.1, B - 2.0), (nez, 8.1, 2.0 - B), (pc, 6.2, 2.3 - B), (pc, 6.2, B - 2.3)], c); q([(pc, 6.2, B - 2.3), (pc, 6.2, 2.3 - B), (pc - 0.4, bas, 2.3 - B), (pc - 0.4, bas, B - 2.3)], c)
        genre, angle = self.ouverture or OUVERTURES[self.forme]; pick = genre == "ridelle"; rien = (0, 0, 0); o2 = self.ouvert; self.genre = genre
        self.ridelle = (x0 + 0.3, 6.9, angle) if pick else rien; self.malle = (L, b(L), angle) if genre == "malle" else (xr, yr, angle) if genre == "grand_hayon" else rien; self.hayon = (xr, yr, angle) if "hayon" in genre else rien
        with self.leve(*self.ridelle): q([(x0 + 0.6, yq, 1.5 - B), (x0 + 0.6, yq, B - 1.5), (x0, 6.8, B - 1.9), (x0, 6.8, 1.9 - B)], c, double=o2 and pick)
        q([(x0, 6.8, 1.9 - B), (x0, 6.8, B - 1.9), (x0 + 0.4, bas, B - 1.9), (x0 + 0.4, bas, 1.9 - B)], c)
        if capot: q([(cow, b(cow), -B), (ail, b(ail), -B), (ail, b(ail), B), (cow, b(cow), B)], c); q([(ail, b(ail), -B), (nez, 8.1, 2.0 - B), (nez, 8.1, B - 2.0), (ail, b(ail), B)], c)
        if self.forme == "pickup": self.benne()
        elif L > x1 + 0.5:
            with self.leve(*self.malle): q([(x1, b(x1), -B), (L, b(L), -B), (L, b(L), B), (x1, b(x1), B)], c, double=o2)
        with self.leve(*(self.ridelle if pick else self.malle)): q([(x0 + 0.6, yq, 1.5 - B), (x1, b(x1), -B), (x1, b(x1), B), (x0 + 0.6, yq, B - 1.5)], c, double=o2 and genre != "hayon")
        self.parechocs()
        if L <= x1 + 0.5: self.L = L = x1
        # pavillon et vitres
        q([(xm, ym, -T_), (xa, ya, -T_), (xa, ya, T_), (xm, ym, T_)], c); q([(xr, yr, -T_), (xm, ym, -T_), (xm, ym, T_), (xr, yr, T_)], c); pm = G["por"][1]; v = self.v; bb = lambda x: b(x) + 0.42
        t = lambda x: np.interp(x, (xr, xm, xa), (yr, ym, ya)) - 0.75; pa = [(cow - 2.2, bb(cow)), (xa - 0.2, t(xa)), (pm + 0.8, t(pm)), (pm + 0.8, bb(pm))]; x2 = xr + (L - xr) * 0.80; pr_ = [(pm - 0.6, bb(pm)), (pm - 0.6, t(pm)), (xr + 0.9, t(xr)), (x2 + 1.0, bb(x2))]
        for s, (e0, e1) in ((-1, v[2:4]), (1, v[4:6])):
            def p(T, e0=e0, e1=e1):
                c(T); X, Y, Z, n = self.lire(T); self.vitres(T, X, Y, [(d_poly(T, X, Y, pa), e0), (d_poly(T, X, Y, pr_), e1)])
            cote(s, [(xm, ym, T_), (xa, ya, T_), (cow, b(cow), B), (xm, b(xm), B)], p, ajour=True, double=True); cote(s, [(xr, yr, T_), (xm, ym, T_), (xm, b(xm), B), (L, b(L), B)], p, ajour=True, double=True)
        def pb(T): c(T); X, Y, Z, n = self.lire(T); y0, y1 = b(cow) + 0.5, ya - 0.65; self.vitres(T, Z, Y, [(d_poly(T, Z, Y, [(1.3 - B, y0), (B - 1.3, y0), (T_ - 0.9, y1), (0.9 - T_, y1)]), v[0])])
        def lu(T): c(T); X, Y, Z, n = self.lire(T); y0, y1 = b(L) + 0.6, yr - 0.65; self.vitres(T, Z, Y, [(d_poly(T, Z, Y, [(1.7 - B, y0), (B - 1.7, y0), (T_ - 1.1, y1), (1.1 - T_, y1)]), v[1])])
        q([(xa, ya, T_), (xa, ya, -T_), (cow, b(cow), -B), (cow, b(cow), B)], pb, ajour=True, double=True); 
        with self.leve(*self.hayon): q([(xr, yr, -T_), (xr, yr, T_), (L, b(L), B), (L, b(L), -B)], lu, ajour=True, double=True)
        if o2 and not pick: xb = (L if genre == "malle" else min(xr, L + 4.6)) - 0.1; self.coffre(x0 + 0.9, xb, yq, None if genre == "malle" else min(yr - 0.5, yr + (b(L) - yr) * (xr - xb) / (xr - L) - 0.3))
        self.plancher(x0 + 0.4, pc - 0.4); return self

    def coffre(self, xa, xb, yq, haut=None, y=5.6):
        """Coffre ouvert, vide : la cuve (plancher de feutre, fond côté sièges, deux flancs, seuil), vue par la malle ou le hayon levés."""
        q, b, w, g = self.q, self.b, self.B - 0.25, self.g
        def feutre(T):
            if self.brulee: self.cendre(T, self.lire(T)[1]); T.c *= 0.6; return
            tissu(T, "#2f3033", g + 81, 0.05, 0.4); T.c = mel(T.c, hexa("#6b5f4c"), 0.35 * lisse(0.45, 0.8, bruit3(T.P, 0.2, g + 82, 3))); T.ombre_bord(0.45, 1.6)
        def flanc(T):
            if self.brulee: self.cendre(T, self.lire(T)[1]); T.c *= 0.45; return
            self.laque(T, "#3a3b3d"); T.c *= (0.55 + 0.3 * lisse(T.h_, 0.0, T.t))[..., None]
        def sol(T): feutre(T); None if self.brulee else fond_fouille("#2f3033", g + 83, 3, "#8a7a58")(T)
        h = haut or b(xb) - 0.1; q([(xa, y, -w), (xb, y, -w), (xb, y, w), (xa, y, w)], sol, "coffre_sol", 1.6); q([(xb, h, w), (xb, h, -w), (xb, y, -w), (xb, y, w)], flanc, "coffre_fond", 1.4); q([(xa, yq - 0.1, -w), (xa, yq - 0.1, w), (xa, y, w), (xa, y, -w)], flanc, "coffre_seuil", 1.4)
        for s in (-1, 1): q([(xa, yq - 0.1, w), (xb, b(xb) - 0.1, w), (xb, y, w), (xa, y, w)] if s > 0 else [(xb, b(xb) - 0.1, -w), (xa, yq - 0.1, -w), (xa, y, -w), (xb, y, -w)], flanc, "coffre_flanc%d" % s, 1.4)

    def dedans(self):
        """Habitacle : caisson sombre, sièges, planche de bord (seulement si une vitre est ouverte)."""
        G = self.G; cow = G["x"][3]; L = max(G["x"][2], G["x"][1]) + 1.2; w = self.B - 0.6; q = self.q
        def nu(T): T.fond("#26262a" if not self.brulee else "#231d19"); T.grain(0.12, 0.8, self.g + 21, 3); T.c = mel(T.c, hexa("#6b5f4c"), 0.25 * lisse(0.5, 0.8, bruit3(T.P, 0.15, self.g + 22, 3)))
        x = cow - 0.8; q([(L, 3.4, -w), (x, 3.4, -w), (x, 3.4, w), (L, 3.4, w)], nu, D=1); q([(x, 9.0, -w), (x, 9.0, w), (x, 3.4, w), (x, 3.4, -w)], nu, D=1); q([(L, 9.6, w), (L, 9.6, -w), (L, 3.4, -w), (L, 3.4, w)], nu, D=1)
        for s in (-1, 1): q([(x, 9.0, w), (L, 9.6, w), (L, 3.4, w), (x, 3.4, w)] if s > 0 else [(L, 9.6, -w), (x, 9.0, -w), (x, 3.4, -w), (L, 3.4, -w)], nu, D=1)
        def bord(T): plastique(T, "#2b2c2f" if not self.brulee else "#1c1815", self.g + 23); poussiere(T, 0.35, self.g + 24)
        q([(cow - 3.4, 9.6, -w), (cow - 0.4, 9.2, -w), (cow - 0.4, 9.2, w), (cow - 3.4, 9.6, w)], bord, D=1.3); q([(cow - 3.4, 9.6, w), (cow - 3.4, 9.6, -w), (cow - 2.6, 6.4, -w), (cow - 2.6, 6.4, w)], bord, D=1.3)
        def housse(T):
            if self.brulee: T.fond("#4a3a2f"); T.a = np.where((np.abs((T.s / 1.7) % 1 - 0.5) < 0.16) | (np.abs((T.t / 1.7) % 1 - 0.5) < 0.16), 1.0, 0.0); T.grain(0.2, 1, 5, 2)
            else: tissu(T, "#4a4a4d", self.g + 25, 0.05, 0.3); T.c = mel(T.c, hexa("#c0a25e"), 0.9 * (bruit3(T.P, 0.25, self.g + 26, 3) > 0.72))
        for z in (-5.2, 5.2):
            x, w = cow - 9.8, 3.4; q([(x - 3.6, 6.4, z - w), (x + 2.4, 6.8, z - w), (x + 2.4, 6.8, z + w), (x - 3.6, 6.4, z + w)], housse, "assise", 1.5); q([(x + 2.4, 6.8, z + w), (x + 2.4, 6.8, z - w), (x + 2.4, 3.6, z - w), (x + 2.4, 3.6, z + w)], housse, "devant", 1.2)
            q([(x - 4.6, 12.4, z + w * 0.8), (x - 4.6, 12.4, z - w * 0.8), (x - 2.4, 6.4, z - w), (x - 2.4, 6.4, z + w)], housse, "dossier", 1.5); q([(x - 5.6, 12.4, z - w * 0.8), (x - 5.6, 12.4, z + w * 0.8), (x - 3.9, 6.0, z + w), (x - 3.9, 6.0, z - w)], housse, "dos", 1.2); q([(x - 5.6, 12.4, z - w * 0.8), (x - 4.6, 12.4, z - w * 0.8), (x - 4.6, 12.4, z + w * 0.8), (x - 5.6, 12.4, z + w * 0.8)], housse, "tete", 1.2)
        x, w = L + 3.8, self.B - 1.6; q([(x, 6.6, -w), (x + 4.8, 6.8, -w), (x + 4.8, 6.8, w), (x, 6.6, w)], housse, D=1.2); q([(x - 1.8, 11.8, w), (x - 1.8, 11.8, -w), (x + 0.4, 6.6, -w), (x + 0.4, 6.6, w)], housse, D=1.2)

    def finir(self, plats=(0, 0, 0, 0), jante=None, retros=(-1, 1), dedans=None):
        """Roues (avant gauche, avant droite, arrière gauche, arrière droite), rétroviseurs, galerie, habitacle."""
        for i, (x, s) in enumerate(((self.G["ess"][1], -1), (self.G["ess"][1], 1), (self.G["ess"][0], -1), (self.G["ess"][0], 1))): self.roue(x, s, r=self.r if not self.brulee else 2.4, plat=plats[i] if not self.brulee else -1.3, jante=jante or ("#8b8f8e" if not self.brulee else "#5d4433"))
        for s in retros: retro(self, self.G["por"][0] - 1.4, self.b(self.G["por"][0]) + 0.5, self.B + 0.1, s)
        if self.galerie:
            y = max(p[1] for p in self.G["toit"]); m = avec(acier, "#4a4d4e", self.g + 41)
            for s in (-1, 1): x0, x1 = self.G["toit"][2][0] + 1.2, self.G["toit"][0][0] - 1.0; barre_(self, (x0, y + 0.3, 6.6 * s), (x1, y + 0.1, 6.6 * s), 0.7, 0.5, m, "ahrgd")
            for x in (self.G["toit"][2][0] + 4.0, self.G["toit"][0][0] - 4.0): barre_(self, (x, y + 0.6, -7.0), (x, y + 0.6, 7.0), 0.8, 0.4, m, "ahr")
        if dedans if dedans is not None else any(e in "cv" for e in self.v): self.dedans()
        return self


def barre_(v, a, b, l, h, p, faces="ahrb", D=None): v.o.barre(v.P(*a), v.P(*b), l * v.ech, h * v.ech, p, faces, D=D or v.D * 0.8)


def retro(v, x, y, z, s, l=1.9, h=1.3):
    def p(T): plastique(T, "#232527", 41)
    for c in ([(x + 0.9, y + h, z), (x + 0.9, y + h, z + l), (x + 0.9, y, z + l), (x + 0.9, y, z)], [(x - 0.6, y + h, z + l), (x - 0.6, y + h, z), (x - 0.6, y, z), (x - 0.6, y, z + l)], [(x - 0.6, y + h, z), (x + 0.9, y + h, z), (x + 0.9, y + h, z + l), (x - 0.6, y + h, z + l)], [(x - 0.6, y + h, z + l), (x + 0.9, y + h, z + l), (x + 0.9, y, z + l), (x - 0.6, y, z + l)]):
        L = [(a, b, e * s) for a, b, e in c]; v.q(L if s > 0 else [L[1], L[0], L[3], L[2]], p, "retro", 1.6)



# ------------------------------------------------------------------------------------------------ fourgons, ambulance, bus
class Caisson(Vehicule):
    """Véhicule en caisson (fourgon, ambulance, bus, cabine de camion) : un contour vu de côté, des flancs qui se resserrent un peu vers le haut."""
    r, w0, w1, y1, plein = 3.9, 11.0, 10.1, 19.4, True

    def w(self, y): return self.w0 + (self.w1 - self.w0) * np.clip((y - 2.4) / (self.y1 - 2.4), 0, 1)

    def coque(self, contour, flanc, tours, coupe=None):
        """contour : du bas de l'avant au bas de l'arrière, par le toit ; tours : un peintre par segment ; coupe : abscisse où le flanc est coupé en deux (creux du capot)."""
        L = [contour] if coupe is None else [[p for p in contour if p[0] >= coupe - 1e-6] + [(coupe, contour[0][1])], [(coupe, contour[-1][1])] + [p for p in contour if p[0] <= coupe + 1e-6]]
        for s in (-1, 1):
            for l in L:
                pts = [(x, y, self.w(y) * s) for x, y in l]; self.poly(pts[::-1] if s > 0 else pts, flanc, ajour=False)
        for (a, b), p in zip(zip(contour[:-1], contour[1:]), tours):
            a, b = (a[0], max(a[1], 2.4)), (b[0], max(b[1], 2.4)); wa, wb = self.w(a[1]), self.w(b[1]); self.q([(b[0], b[1], wb), (b[0], b[1], -wb), (a[0], a[1], -wa), (a[0], a[1], wa)], p)

    def face_avant(self, T, X, Y, Z, yp=7.4, h=1.0, z0=5.6, bas=5.0, cal=(4.6, 7.4, 0.9)):
        A = np.abs; self.trait_(T, np.where(Y < bas, 0.0, 9.0), "#2a2c2e", 0.95, 0.5); self.trait_(T, A(Y - bas), NOIR, 0.9, 0.09); c = np.maximum(A(Z) - cal[0], A(Y - cal[1]) - cal[2]); self.trait_(T, c, "#0e0f10", 1, 0.0); self.trait_(T, np.where(c < -0.12, A((Y - cal[1]) % 0.6 - 0.3), 9), "#74787a", 0.7, 0.08); self.trait_(T, A(c), "#7a7e7a", 0.6, 0.10)
        ph = np.maximum(A(A(Z) - z0 - 1.9) - 1.9, A(Y - yp) - h); self.trait_(T, ph, "#bfc6c3", 1, 0.0); self.trait_(T, np.where(ph < -0.12, np.minimum(A((A(Z) - z0) % 1.9), A(Y - yp)), 9), "#7f888a", 0.7, 0.09); self.trait_(T, np.where((ph < 0) & (A(Z) > z0 + 3.0), 0, 9), "#8f5a22", 0.9, 0.1); self.trait_(T, A(ph), NOIR, 0.85, 0.12); self.plaque_(T, Z, Y, 3.7)

    plaque_, brulee = Auto.plaque_, False

    def feux_arriere(self, T, Z, Y, y0, y1, z0=8.4, z1=10.0):
        A = np.abs; f = np.maximum(A(A(Z) - (z0 + z1) / 2) - (z1 - z0) / 2, A(Y - (y0 + y1) / 2) - (y1 - y0) / 2); self.trait_(T, f, "#771c17", 1, 0.0); self.trait_(T, np.where(f < 0, A(Y - y0 - (y1 - y0) * 0.30) - 0.5, 9), "#b0793a", 0.9, 0.0); self.trait_(T, np.where(f < 0, A(Y - y0 - 0.4) - 0.35, 9), "#c9c5b6", 0.9, 0.0); self.trait_(T, A(f), NOIR, 0.85, 0.11)

    def quatre(self, ess, plats=(0, 0, 0, 0), jante="#7d8180"):
        for i, (x, s) in enumerate(((ess[1], -1), (ess[1], 1), (ess[0], -1), (ess[0], 1))): self.roue(x, s, r=self.r, l=2.8, plat=plats[i], jante=jante, z=self.w0 + 0.15)


class Fourgon(Caisson):
    """Fourgon tôlé à capot court ; genre « ambulance » : blanc, bandes orange et bleu passées, rampe de gyrophares."""
    ESS = (-8.0, 23.4)

    def __init__(self, o, coul, genre="tole", vitres="sss", **k): k.setdefault("centre", (8.0, 0, 13.0)); super().__init__(o, coul, milieu=8.0, **k); self.genre, self.v = genre, vitres

    def flanc(self, T):
        X, Y, Z, n = self.lire(T); A = np.abs; self.laque(T); amb = self.genre == "ambulance"
        if amb:
            for y, h, c in ((9.6, 0.95, "#a8602c"), (7.9, 0.38, "#3f5a7c")): av = T.c.copy(); self.trait_(T, A(Y - y) - h, c, 0.85, 0.0); T.c = mel(T.c, av, 0.55 * lisse(0.55, 0.75, bruit3(T.P, 0.12, self.g + 9, 4)))
        else: self.trait_(T, A(Y - 6.4), "#25282a", 0.9, 0.32)
        por = (23.6, 15.2); [self.trait_(T, np.where((Y > 3.4) & (Y < 18.0), A(X - x), 9)) for x in por]; self.trait_(T, np.where((X < por[0]) & (X > por[1]), A(Y - 3.4), 9))
        [self.trait_(T, np.where((Y > 3.4) & (Y < 18.2), A(X - x), 9)) for x in (14.4, 5.6)]; self.trait_(T, np.where((X < 14.4) & (X > 5.6), np.minimum(A(Y - 18.2), A(Y - 3.4)), 9)); self.trait_(T, np.where((X < 5.6) & (X > -6.0), A(Y - 11.4), 9), "#2a2c2e", 0.7, 0.14)       # porte coulissante et son rail
        if not amb:
            for x in (4.6, -4.6, -13.8): self.trait_(T, np.where((Y > 7.6) & (Y < 17.6), A(X - x), 9), mel(hexa(self.coul), [0, 0, 0], 0.4), 0.5, 0.14)
        for x in (16.2, 7.0): self.trait_(T, np.maximum(A(X - x) - 0.85, A(Y - 9.9) - 0.28), "#191a1c", 0.95, 0.0)
        L = [(d_poly(T, X, Y, [(22.6, 12.2), (18.4, 17.0), (15.9, 17.0), (15.9, 12.2)]), self.v[1] if Z.mean() < 0 else self.v[2])]
        if amb: L.append((d_rect(X, Y, -1.0, 12.6, 4.4, 16.6, 0.4), "s"))
        self.vitres(T, X, Y, L); self.arches(T, X, Y, Z, self.ESS, self.r)
        if amb and X.min() < 0: s, t = self.ou(T, X, Y, -8.6, 14.2); T.texte("AMBULANCE", s, t, 1.72 * self.ech, "#3f5a7c", force=0.85); T.c = mel(T.c, hexa(self.coul), 0.35 * lisse(0.55, 0.75, bruit3(T.P, 0.14, self.g + 10, 4)))
        if self.loin: self.roues_peintes(T, X, Y, self.ESS, self.r)

    def avant_(self, T): X, Y, Z, n = self.lire(T); self.laque(T); self.face_avant(T, X, Y, Z)
    def capot_(self, T): X, Y, Z, n = self.lire(T); self.laque(T); self.trait_(T, np.abs(np.abs(Z) - 7.6)); self.feuilles(T)
    def toit_(self, T): self.laque(T, poussiereux=1.4); X, Y, Z, n = self.lire(T); self.trait_(T, np.abs((X % 7.4) - 3.7), mel(hexa(self.coul), [0, 0, 0], 0.4), 0.45, 0.16); self.feuilles(T, 70)
    def brise(self, T): X, Y, Z, n = self.lire(T); self.laque(T); y0, y1 = self.PB; self.vitres(T, Z, Y, [(d_poly(T, Z, Y, [(-9.4, y0), (9.4, y0), (8.8, y1), (-8.8, y1)]), self.v[0])])
    PB = (12.4, 18.3)

    def dos(self, T):
        X, Y, Z, n = self.lire(T); A = np.abs; self.laque(T); self.trait_(T, np.where(Y > 4.4, A(Z), 9), NOIR, 0.9, 0.12); self.trait_(T, np.where(Y > 4.4, A(A(Z) - 7.9), 9)); self.trait_(T, A(Y - 4.4), NOIR, 0.85, 0.12); self.trait_(T, np.where(Y < 4.2, 0, 9), "#2a2c2e", 0.9, 0.5)
        self.vitres(T, Z, Y, [(d_rect(A(Z), Y, 1.2, 11.8, 6.8, 16.6, 0.5), "s")]); self.feux_arriere(T, Z, Y, 5.4, 10.4, 8.4, 9.8); self.trait_(T, np.maximum(A(Z - 1.0) - 0.35, A(Y - 9.0) - 1.0), "#191a1c", 0.95, 0.0); self.plaque_(T, Z + 4.4, Y, 6.2)
        for y in (7.0, 13.6): self.trait_(T, np.maximum(A(A(Z) - 8.0) - 0.3, A(Y - y) - 0.6), "#3a3c3d", 0.9, 0.0)
        if self.genre == "ambulance": self.trait_(T, np.where(A(Z) < 7.9, A(Y - 9.6) - 0.95, 9), "#a8602c", 0.8, 0.0)

    def monter(self, plats=(0, 0.7, 0, 0)):
        C = [(31.4, 2.4), (32.0, 6.4), (30.4, 10.0), (25.0, 11.6), (18.4, 18.9), (15.4, 19.4), (-15.6, 19.4), (-16.4, 18.6), (-16.8, 2.4)]
        if self.loin: C[0], C[-1] = (31.4, 0.0), (-16.8, 0.0)
        self.coque(C, self.flanc, (self.avant_, self.avant_, self.capot_, self.brise, self.toit_, self.toit_, self.toit_, self.dos), 25.0)
        if self.ouvert: self.o.faces.pop(); self.portes_ouvertes()                                           # camionnette fouillée : plus de face arrière, les deux portes rabattues, la caisse vide
        if self.loin: return self
        self.quatre(self.ESS, plats); self.plancher(-16.4, 31.0); [retro(self, 22.6, 11.6, self.w(12) + 0.05, s, 2.4, 2.2) for s in (-1, 1)]; pa = lambda T: plastique(T, "#2b2d2f", self.g + 61, 0.12, 0.3)
        self.boite_((31.6, 2.8, -9.8), (33.0, 5.2, 9.8), pa, "aghdb"); self.boite_((-17.8, 2.8, -9.8), (-16.6, 4.6, 9.8), pa, "rghdb");
        if self.genre == "ambulance":
            def base(T): plastique(T, "#b9b5a8", 63, 0.2)
            def dome(T): plastique(T, "#2f4f86", 64, 0.4); T.mettre(np.abs((T.s / T.w * 4) % 1 - 0.5) - 0.44, "#a9bcd8", 0.4); T.mettre(T.h_ - T.t - 0.6, "#2a2c2e", 0.9)
            self.boite_((15.8, 19.4, -7.6), (17.8, 20.0, 7.6), base, "agdr"); self.boite_((15.9, 20.0, -7.4), (17.7, 21.2, -1.6), dome, "agdrh"); self.boite_((15.9, 20.0, 1.6), (17.7, 21.2, 7.4), dome, "agdrh"); self.boite_((-14.8, 18.6, -9.6), (-13.2, 19.9, -7.2), dome, "agdrh"); self.boite_((-14.8, 18.6, 7.2), (-13.2, 19.9, 9.6), dome, "agdrh")
        else: self.boite_((-6.0, 19.4, -3.0), (0.0, 20.0, 3.0), lambda T: self.laque(T), "agdrh") if self.g % 2 else None
        return self

    def vers(self, pts, vers, p, cle, D):
        """Face à quatre points (les deux du haut d'abord) tournée vers « vers » (repère du véhicule) : l'ordre est retourné s'il le faut. Image à part (cle) : le rang des autres ne bouge pas."""
        d = self.P(*vers) - self.P(0, 0, 0); n = len(self.o.faces); self.q(pts, p, cle, D)
        if self.o.faces[-1].n @ d < 0: del self.o.faces[n:]; self.q([pts[1], pts[0], pts[3], pts[2]], p, cle, D)

    def portes_ouvertes(self):
        """Camionnette fouillée : les deux portes arrière ouvertes en grand, rabattues le long des flancs (on voit leur dedans), et la caisse vide vue par l'arrière.
        Rien ne sort du gabarit : les portes restent à 0,3 du flanc, moins que les rétroviseurs. De loin : un fond sombre et les deux portes."""
        g, w, e = self.g, self.w, self.ech; xa, xb, y0, y1, l = -16.6, -1.8, 4.4, 18.9, 10.2; fonce = mel(hexa(self.coul), [0, 0, 0], 0.45)
        def porte(T):
            self.laque(T); T.c *= 0.78; U, V = T.s / e, T.t / e; self.trait_(T, np.abs(d_rect(U, V, 0.5, 0.5, T.w / e - 0.5, T.h_ / e - 0.5, 0.4)), fonce, 0.7, 0.14); self.trait_(T, np.maximum(np.abs(U - T.w / e / 2) - 3.6, np.abs(V - 8.6) - 0.3), "#191a1c", 0.9, 0.0)
            self.vitres(T, U, V, [(d_rect(U, V, T.w / e / 2 - 2.8, 1.9, T.w / e / 2 + 2.8, 6.6, 0.5), "s")])
        for s in (-1, 1): self.vers([(xa, y1 - 0.3, (w(y1) + 0.3) * s), (xa + l, y1 - 0.3, (w(y1) + 0.3) * s), (xa + l, y0, (w(y0) + 0.3) * s), (xa, y0, (w(y0) + 0.3) * s)], (0, 0, s), porte, "porte_ouverte%d" % s, self.D)
        def nue(T): self.laque(T); X, Y, Z, n = self.lire(T); self.trait_(T, np.abs((X % 4.8) - 2.4), fonce, 0.55, 0.2); T.c *= (0.34 + 0.36 * lisse(xb, xa, X))[..., None]
        if self.loin: self.vers([(xa, y1, -w(y1)), (xa, y1, w(y1)), (xa, y0, w(y0)), (xa, y0, -w(y0))], (-1, 0, 0), lambda T: (T.fond("#17181a"), T.grain(0.08, 1.5, g + 95, 2)), "soute_loin", self.D); return
        for s in (-1, 1): self.vers([(xa, y1, (w(y1) - 0.05) * s), (xb, y1, (w(y1) - 0.05) * s), (xb, y0, (w(y0) - 0.05) * s), (xa, y0, (w(y0) - 0.05) * s)], (0, 0, -s), nue, "soute_flanc%d" % s, 1.3)
        self.vers([(xa, y1, -w(y1)), (xb, y1, -w(y1)), (xb, y1, w(y1)), (xa, y1, w(y1))], (0, -1, 0), nue, "soute_toit", 1.0)
        def sol(T): fond_fouille("#3a3833", g + 92, 4, "#8a7a58")(T); X, Y, Z, n = self.lire(T); T.mettre((np.abs((Z % 2.4) - 1.2) - 0.16) * e, "#262522", 0.5); T.c *= (0.45 + 0.55 * lisse(xb, xa, X))[..., None]
        self.vers([(xb, y0, -w(y0)), (xb, y0, w(y0)), (xa - 0.15, y0, w(y0)), (xa - 0.15, y0, -w(y0))], (0, 1, 0), sol, "soute_sol", 1.6)
        def cloison(T): T.fond("#6a5638"); T.grain(0.10, 2.0, g + 93, 3); X, Y, Z, n = self.lire(T); self.trait_(T, np.abs(Z), "#2c2418", 0.7, 0.12); T.c *= 0.42; T.ombre_bord(0.4, 1.6)
        self.vers([(xb, y1, -w(y1)), (xb, y1, w(y1)), (xb, y0, w(y0)), (xb, y0, -w(y0))], (-1, 0, 0), cloison, "soute_cloison", 1.2)
        self.vers([(xa - 0.15, y0, -w(y0)), (xa - 0.15, y0, w(y0)), (xa - 0.2, 2.4, w(2.4)), (xa - 0.2, 2.4, -w(2.4))], (-1, 0, 0), lambda T: (T.fond("#2a2c2e"), T.grain(0.08, 1.5, g + 94, 2)), "soute_seuil", 1.2)

    def boite_(self, a, b, p, faces, D=None):
        """Caisson dans le repère du véhicule ; faces : a avant, r arrière, g gauche, d droite, h dessus, b dessous."""
        (x0, y0, z0), (x1, y1, z1) = np.minimum(a, b), np.maximum(a, b)
        F = {"a": [(x1, y1, z1), (x1, y1, z0), (x1, y0, z0), (x1, y0, z1)], "r": [(x0, y1, z0), (x0, y1, z1), (x0, y0, z1), (x0, y0, z0)], "d": [(x0, y1, z1), (x1, y1, z1), (x1, y0, z1), (x0, y0, z1)], "g": [(x1, y1, z0), (x0, y1, z0), (x0, y0, z0), (x1, y0, z0)], "h": [(x0, y1, z0), (x1, y1, z0), (x1, y1, z1), (x0, y1, z1)], "b": [(x0, y0, z1), (x1, y0, z1), (x1, y0, z0), (x0, y0, z0)]}
        for f in faces: self.q(F[f], p, D=D or self.D * 0.8)


class Bus(Fourgon):
    """Autobus : rangée de vitres, deux portes à droite, girouette « HORS SERVICE », trappes de toit."""
    ESS, w0, w1, y1, r, PB = (-8.6, 23.0), 11.0, 10.4, 17.0, 3.9, (8.9, 14.6)

    def __init__(self, o, coul, vitres="sssssssssssss", **k): Fourgon.__init__(self, o, coul, "bus", vitres, centre=(8.0, 0, 7.0), **k)

    def flanc(self, T):
        X, Y, Z, n = self.lire(T); A = np.abs; dr = Z.mean() > 0; self.laque(T); av = T.c.copy(); self.trait_(T, np.where(Y > 8.4, 0, 9), "#c1bba6", 0.85, 0.5); T.c = mel(T.c, av, 0.35 * lisse(0.6, 0.8, bruit3(T.P, 0.10, self.g + 9, 4))); self.trait_(T, A(Y - 8.4), NOIR, 0.6, 0.12); self.trait_(T, A(Y - 5.6), "#25282a", 0.85, 0.24)
        L = []; xs = [29.6, 22.6, 15.6, 8.6, 1.6, -5.4, -12.4]
        for i, x in enumerate(xs):
            if dr and i in (0, 3): continue
            L.append((d_rect(X, Y, max(x - 5.9, -16.2), 9.2, x if i else 31.0, 14.6, 0.6), self.v[1 + i + (6 if dr else 0)] if 1 + i + (6 if dr else 0) < len(self.v) else "s"))
        if dr:
            for x in (29.8, 8.6):
                self.trait_(T, A(d_rect(X, Y, x - 5.4, 3.0, x + 0.2, 14.9, 0.3)), NOIR, 0.9, 0.16); self.trait_(T, np.where((Y > 3.0) & (Y < 14.9), A(X - x + 2.6), 9), NOIR, 0.9, 0.16)
                for a, b in ((x - 5.0, x - 2.9), (x - 2.3, x - 0.2)): L.append((d_rect(X, Y, a, 4.0, b, 14.3, 0.3), "s"))
        self.vitres(T, X, Y, L); [self.trait_(T, np.where((d_ < -0.3), A(Y - 12.7), 9), "#2a2c2e", 0.9, 0.14) for d_, _ in L[:5]]
        for x in (15.6, 4.6, -2.4): self.trait_(T, np.where((Y > 2.8) & (Y < 5.4), A(X - x), 9), NOIR, 0.5, 0.09)
        self.arches(T, X, Y, Z, self.ESS, self.r)
        if self.loin: self.roues_peintes(T, X, Y, self.ESS, self.r)

    def avant_(self, T): X, Y, Z, n = self.lire(T); self.laque(T); self.face_avant(T, X, Y, Z, 6.6, 0.9, 5.8, 4.8, (3.6, 6.6, 0.6))

    def brise(self, T):
        X, Y, Z, n = self.lire(T); A = np.abs; self.laque(T); L = [(d_rect(Z, Y, -9.7, 8.9, -0.4, 14.2, 0.5), self.v[0]), (d_rect(Z, Y, 0.4, 8.9, 9.7, 14.2, 0.5), "s")]; self.vitres(T, Z, Y, L)
        for s in (-1, 1): self.trait_(T, d_seg(Z, Y, 1.2 * s + 4.0, 8.7, 6.0 * s + 2.0, 11.4), "#0e0f10", 0.9, 0.12)

    def girouette(self, T): X, Y, Z, n = self.lire(T); self.laque(T); self.trait_(T, d_rect(Z, T.t / self.ech, -7.4, 0.1, 7.4, T.h_ / self.ech - 0.1), "#101211", 1, 0.0); T.texte("HORS SERVICE", T.w / 2, T.h_ / 2, 1.0 * self.ech, "#c98f3a", force=0.8)

    def dos(self, T):
        X, Y, Z, n = self.lire(T); A = np.abs; self.laque(T); self.vitres(T, Z, Y, [(d_rect(Z, Y, -7.6, 9.4, 7.6, 14.4, 0.6), "s")] if Y.max() > 14 else []); g = np.maximum(A(Z) - 6.4, A(Y - 5.6) - 1.9); self.trait_(T, g, "#17181a", 0.95, 0.0); self.trait_(T, np.where(g < -0.1, A(Y % 0.62 - 0.31), 9), "#4a4d4e", 0.8, 0.10); self.trait_(T, np.where(Y < 3.4, 0, 9), "#2a2c2e", 0.9, 0.5); self.feux_arriere(T, Z, Y, 4.4, 9.4, 8.2, 9.8); self.plaque_(T, Z, Y, 8.4)

    def monter(self, plats=(0.8, 0, 0, 0.8)):
        C = [(33.4, 2.4), (33.8, 8.0), (32.8, 14.9), (31.4, 17.0), (-16.2, 17.0), (-17.4, 15.8), (-17.9, 8.0), (-17.6, 2.4)]
        if self.loin: C[0], C[-1] = (33.4, 0.0), (-17.6, 0.0)
        self.coque(C, self.flanc, (self.avant_, self.brise, self.girouette, self.toit_, self.toit_, self.dos, self.dos))
        if self.loin: return self
        self.quatre(self.ESS, plats); self.plancher(-17.4, 33.2); pa = lambda T: plastique(T, "#2b2d2f", self.g + 61, 0.12, 0.3)
        self.boite_((33.4, 2.8, -10.2), (34.7, 5.0, 10.2), pa, "aghdb"); self.boite_((-18.9, 2.8, -10.2), (-17.7, 4.6, 10.2), pa, "rghdb")
        for x in (19.0, -4.0): self.boite_((x, 17.0, -3.2), (x + 5.2, 17.8, 3.2), lambda T: self.laque(T, "#8d8a7c"), "agdrh")
        for s in (-1, 1): z = (self.w(14) + 0.1) * s; barre_(self, (32.6, 15.2, z), (34.2, 14.2, z + 1.3 * s), 0.4, 0.4, pa, "ahrb"); self.boite_((33.9, 10.6, z + 0.6 * s), (34.6, 14.2, z + 2.6 * s), pa, "agdrh")
        return self


# ------------------------------------------------------------------------------------------------ camion-citerne
class Citerne(Fourgon):
    """Porteur à cabine avancée et sa citerne : passerelle, trous d'homme, échelle, coffre de flexible, trois essieux."""
    w0, w1, y1, r, PB = 10.8, 10.2, 18.6, 4.0, (10.4, 16.8)

    def __init__(self, o, coul, vitres="sss", **k): Fourgon.__init__(self, o, coul, "citerne", vitres, centre=(8.0, 0, 9.0), **k); self.ESS = (-12.6, -4.0, 25.2)

    def flanc(self, T):
        X, Y, Z, n = self.lire(T); A = np.abs; self.laque(T); self.trait_(T, np.where((Y > 5.0) & (Y < 17.6), np.minimum(A(X - 29.6), A(X - 20.8)), 9)); self.trait_(T, np.where((X < 29.6) & (X > 20.8), A(Y - 17.6), 9)); self.trait_(T, A(Y - 9.6), "#25282a", 0.5, 0.14); self.trait_(T, np.maximum(A(X - 21.9) - 0.7, A(Y - 9.0) - 0.28), "#191a1c", 0.95, 0.0)
        self.vitres(T, X, Y, [(d_poly(T, X, Y, [(29.0, 10.8), (28.4, 16.8), (21.6, 16.8), (21.6, 10.8)]), self.v[1] if Z.mean() < 0 else self.v[2])]); self.arches(T, X, Y, Z, (25.2,), self.r)
        for y in (3.4, 4.6): self.trait_(T, np.where((X > 20.6) & (X < 21.6 + 0.4), A(Y - y), 9), "#8d8f8b", 0.6, 0.1)
        if self.loin: self.roues_peintes(T, X, Y, (25.2,), self.r)

    def avant_(self, T): X, Y, Z, n = self.lire(T); self.laque(T); self.face_avant(T, X, Y, Z, 6.6, 0.9, 5.4, 4.6, (5.0, 8.4, 0.7))
    def dos(self, T): self.laque(T)

    def monter(self, plats=(0, 0.8, 0, 0)):
        C = [(32.4, 2.4), (32.9, 9.6), (31.6, 17.4), (30.4, 18.6), (19.4, 18.6), (18.4, 17.6), (18.0, 2.4)]
        if self.loin: C[0], C[-1] = (32.4, 0.0), (18.0, 0.0)
        self.coque(C, self.flanc, (self.avant_, self.brise, self.toit_, self.toit_, self.toit_, self.dos)); N = 8 if self.loin else 12; x0, x1, yc, ry, rz = -16.2, 16.8, 13.0, 6.4, 9.6
        P = lambda k, e=1.0: (yc + ry * e * math.cos(2 * math.pi * (k + 0.5) / N), rz * e * math.sin(2 * math.pi * (k + 0.5) / N))
        def tole_(T):
            X, Y, Z, n = self.lire(T); self.laque(T, "#a7a497"); [self.trait_(T, np.abs(X - x), "#6d6b62", 0.6, 0.22) for x in (-14.6, -4.4, 5.8, 15.4)]; self.trait_(T, np.where(np.abs(n[2]) > 0.3, np.abs(Y - yc) - 1.1, 9), self.coul, 0.85, 0.0)
            T.c = mel(T.c, hexa("#4a4238"), 0.55 * lisse(0.56, 0.80, bruit3(P3(T.P[..., 2] * 0.5, T.P[..., 1] * 0.05, T.P[..., 0] * 0.05), 1, self.g + 81, 3)))
        def fond(T): X, Y, Z, n = self.lire(T); self.laque(T, "#9d9a8d"); d = np.hypot((Y - yc) / ry, Z / rz); self.trait_(T, np.abs(d - 0.82) * 6, "#6d6b62", 0.5, 0.2); self.trait_(T, d_rect(Z, Y, -4.6, yc - 2.2, 1.6, yc + 1.6), "#a8602c", 0.9, 0.0); self.trait_(T, np.abs(d_rect(Z, Y, -4.6, yc - 2.2, 1.6, yc + 1.6)), NOIR, 0.8, 0.14); self.trait_(T, np.where(np.abs(Z + 1.5) < 3.1, np.abs(Y - yc + 0.3), 9), NOIR, 0.8, 0.14)
        for k in range(N): (ya, za), (yb, zb) = P(k), P(k + 1); self.q([(x0, ya, za), (x1, ya, za), (x1, yb, zb), (x0, yb, zb)], tole_, D=self.D)
        self.poly([(x0, *P(k)) for k in range(N)], fond); self.poly([(x1, *P(k)) for k in range(N)][::-1], fond, D=1.0)
        fe = avec(fonte, "#33332f", self.g + 83, 0.5)
        if self.loin:
            def bas(T): X, Y, Z, n = self.lire(T); fonte(T, "#2c2c29", 7, 0.4); T.a = np.where(Y > 4.4, 1.0, 0.0); self.roues_peintes_bas(T, X, Y)
            for s in (-1, 1): self.cote(s, [(-17.0, 7.4, 9.0), (18.0, 7.4, 9.0), (18.0, 0, 9.0), (-17.0, 0, 9.0)], bas)
            return self
        self.boite_((-17.0, 5.0, -4.6), (18.0, 7.0, 4.6), fe, "rgdb"); m = avec(acier, "#77797a", self.g + 84)
        self.boite_((-15.0, 19.3, -2.4), (15.6, 19.7, 2.4), m, "agdrh")
        for x in (-9.6, 0.6, 10.6): self.o.cylindre(self.P(x, 19.6, 0), (0, 1, 0), [(1.9 * self.ech, 1.0 * self.ech), (2.1 * self.ech, 0)], 8, m, D=self.D, haut=m)
        for z in (-1.4, 1.4): barre_(self, (-16.9, 4.4, z), (-16.9, 19.4, z), 0.35, 0.35, m, "ahrb")
        for y in np.arange(5.6, 19.0, 2.6): barre_(self, (-16.9, y, -1.4), (-16.9, y, 1.4), 0.3, 0.3, m, "arh")
        def coffre(T): self.laque(T, "#6d6b62"); contour(T, 0.8, 0.3, 0.6)
        for s in (-1, 1): self.boite_((2.6, 3.0, 6.2 * s), (15.8, 6.6, 9.8 * s), coffre, "gdarhb"); self.boite_((-17.2, 8.0, 5.4 * s), (-0.2, 8.5, 10.6 * s), fe, "agdrh")
        def feux(T): fonte(T, "#33332f", self.g + 85, 0.3); X, Y, Z, n = self.lire(T); self.feux_arriere(T, Z, Y, 3.8, 5.4, 6.0, 9.4); self.plaque_(T, Z, Y, 4.6)
        self.boite_((-18.2, 3.4, -10.0), (-17.2, 5.8, 10.0), feux, "raghb"); pa = lambda T: plastique(T, "#2b2d2f", self.g + 61, 0.12, 0.3); self.boite_((32.2, 2.6, -10.0), (33.6, 4.8, 10.0), pa, "aghdb"); [retro(self, 31.6, 11.4, self.w(13) + 0.05, s, 2.4, 3.0) for s in (-1, 1)]
        for i, x in enumerate((25.2, -4.0, -12.6)):
            for s in (-1, 1): self.roue(x, s, r=self.r, l=3.0 if i == 0 else 4.6, plat=plats[0 if s < 0 else 1] if i == 0 else 0, jante="#6f7270", z=self.w0 + 0.1, N=10)
        self.plancher(18.2, 32.2); return self

    def roues_peintes_bas(self, T, X, Y):
        for x in self.ESS[:2]: d = np.hypot(X - x, Y - self.r); T.a = np.where(d < self.r, 1.0, T.a); T.c = np.where((d < self.r)[..., None], hexa("#232426"), T.c); T.c = np.where((d < self.r * 0.55)[..., None], hexa("#6f7270"), T.c)


# ------------------------------------------------------------------------------------------------ la liste
def vehicule(modele, fabrique, monter, *noms):
    """Déclare un véhicule (et sa version de loin) : modele, fichier de modèle remplacé."""
    def pres(o): v = fabrique(o); v.ouvert = o.ouvert; monter(v)
    def loin(o): v = fabrique(o); v.ouvert = o.ouvert; v.D = 0.85; v.loin = True; (v.monter_loin if isinstance(v, Auto) else v.monter)()
    meuble(modele, (1, 1, 1), matiere="metal")(pres); meuble(modele + "_loin", (1, 1, 1), matiere="metal")(loin)
    if modele in FOUILLEES:                                                                                   # voiture à fouiller : la même, coffre ouvert, de près et de loin (mêmes images que la voiture fermée)
        def ouverte(nom, images, fn):
            def f(): o = Meuble(nom, (1, 1, 1), matiere="metal"); o.ouvert, o.images = True, images; fn(o); return o
            FACES[nom] = f
        ouverte(modele + "_ouvert", modele, pres); ouverte(modele + "_ouvert_loin", modele + "_loin", loin); OUVRABLES[modele] = modele + "_ouvert"


class Cabriolet(Auto):
    """Coupé sans toit : cadre de pare-brise, capote repliée derrière les sièges."""

    ouverture = ("malle", 80)                                                                                 # pas de lunette : seule la malle se lève

    def monter(self, capot=True):
        t = self.G["toit"]; q, b, B, T_ = self.q, self.b, self.B, self.T; cow, L = self.G["x"][3], self.G["x"][2]; pose = self.cote; vraie = self.q; saut = lambda pts, *a, **k: None if min(p[1] for p in pts) > 13.4 or (max(p[1] for p in pts) > 13.4 and "ajour" in k) else vraie(pts, *a, **k); self.q = saut; Auto.monter(self, capot); self.q = vraie; xa, ya = t[0]; y0, y1 = b(cow) + 0.5, ya - 0.65
        def pb(T): self.caisse(T); X, Y, Z, n = self.lire(T); self.vitres(T, Z, Y, [(d_poly(T, Z, Y, [(1.3 - B, y0), (B - 1.3, y0), (T_ - 0.9, y1), (0.9 - T_, y1)]), self.v[0])])
        self.q([(xa, ya, T_), (xa, ya, -T_), (cow, b(cow), -B), (cow, b(cow), B)], pb, ajour=True, double=True)
        def toile(T): tissu(T, "#2e2b28", self.g + 45, 0.04, 0.5); T.c = mel(T.c, hexa("#6d604b"), 0.4 * lisse(0.45, 0.8, bruit3(T.P, 0.2, self.g + 46, 3)))
        Fourgon.boite_(self, (L + 0.2, 9.4, -8.4), (L + 4.6, 11.4, 8.4), toile, "agdrh"); return self

    def monter_loin(self): Auto.monter_loin(self); return self


PLATS = {0: (0, 0, 0, 0), 1: (0.7, 0, 0, 0), 2: (0, 0.7, 0, 0.7), 3: (0, 0, 0.7, 0), 4: (0.7, 0.7, 0.7, 0.7)}       # pneus crevés : avant gauche, avant droite, arrière gauche, arrière droite


def auto(modele, coul, forme, vitres="ssssss", plats=0, g=1, **k):
    f, genre = k.pop("fin", None), k.pop("genre", Auto)
    def monter(v):
        v.monter().finir(PLATS[plats])
        if f: f(v)
    def fabrique(o):
        v = genre(o, coul, forme, vitres, g=g, **{q: x for q, x in k.items() if q not in ("r", "texte_")})
        for q in ("r", "texte_"):
            if q in k: setattr(v, q, k[q])
        return v
    vehicule(modele, fabrique, monter)


C1 = dict(forme="compacte", centre=(7.5, 0, 7.5)); C5 = dict(forme="break", centre=(7.5, 0, 8.5), galerie=True)
auto("civilian_vehicle_1", "#48687e", g=2011, **C1); auto("civilian_vehicle_1_red", "#7c372f", vitres="fsssss", plats=3, g=2031, **C1); auto("civilian_vehicle_1_yellow", "#978657", vitres="ssscss", g=2041, calandre="large", **C1)
auto("civilian_vehicle_1_orange", "#8b573a", vitres="ssssfs", plats=2, g=2051, **C1); auto("civilian_vehicle_1_green", "#586b4c", plats=1, g=2061, calandre="large", **C1)


def bagages(v):
    """Valises et bâche ficelées sur la galerie."""
    y = max(p[1] for p in v.G["toit"]) + 0.9
    def valise(c):
        def f(T): plastique(T, c, 91, 0.12, 0.4); contour(T, 0.9, 0.35, 0.5); T.mettre(np.minimum(np.abs(T.s - T.w * 0.25), np.abs(T.s - T.w * 0.75)) - 0.5, "#2b2620", 0.8)
        return f
    boite_(v, (-8.4, y, -5.8), (-1.6, y + 2.6, 0.2), valise("#5b4230")); boite_(v, (-1.0, y, -5.2), (4.6, y + 2.0, 1.4), valise("#46545c")); boite_(v, (-7.4, y, 1.0), (3.6, y + 2.3, 5.8), valise("#6b6a4a"))


def boite_(v, a, b, p, faces="agdrh"): Fourgon.boite_(v, a, b, p, faces)


auto("civilian_vehicle_5", "#46563f", g=2021, vitres="sssssc", **C5); auto("civilian_vehicle_5_blue", "#4a6179", plats=1, g=2071, fin=bagages, **C5); auto("civilian_vehicle_5_yellow", "#93845a", vitres="fsssss", g=2081, **C5)
auto("civilian_vehicle_5_orange", "#86563c", vitres="sscsss", plats=2, g=2091, **C5); auto("civilian_vehicle_5_red", "#7f3a31", plats=3, g=2101, fin=bagages, **C5)
auto("civilian_vehicle_2", "#6f7678", "berline", "fscccs", 1, 2111, centre=(7.5, 0, 9.0)); auto("civilian_vehicle_3", "#5a4335", "berline", "vvvvvv", 0, 2121, centre=(7.5, 0, 9.2), brulee=True); auto("civilian_vehicle_4", "#303439", "grande", "sssssf", 4, 2131, centre=(7.5, 0, 9.0), calandre="large")
auto("civilian_vehicle_6", "#74372f", "grande", "ssssss", 2, 2141, centre=(7.5, 0, 9.0)); auto("civilian_vehicle_7", "#3f5a74", "pickup", "ssssss", 1, 2151, centre=(7.5, 0, 8.0)); auto("civilian_vehicle_8", "#5c4e60", "coupe", "sfssss", 3, 2161, centre=(7.5, 0, 8.5)); auto("civilian_vehicle_9", "#7a3a3b", "coupe", "fvvvvv", 1, 2165, centre=(7.5, 0, 8.0), genre=Cabriolet)


def rampe(v):
    """Rampe de gyrophares, l'un des deux globes cassé."""
    y = max(p[1] for p in v.G["toit"]) - 0.1
    def base(T): plastique(T, "#b9b5a8", 93, 0.2)
    def globe(T): plastique(T, "#2f4f86", 94, 0.4); T.mettre(np.abs((T.s / T.w * 4) % 1 - 0.5) - 0.44, "#a9bcd8", 0.4); T.mettre(T.h_ - T.t - 0.7, "#2a2c2e", 0.9)
    boite_(v, (3.4, y, -7.4), (6.0, y + 0.8, 7.4), base); boite_(v, (3.6, y + 0.8, -7.2), (5.8, y + 2.6, -1.4), globe); boite_(v, (3.6, y + 0.8, 1.4), (5.8, y + 1.6, 7.2), avec(plastique, "#3a3f46", 95))


auto("police_car", "#2f3d52", "berline", "ssfsss", 2, 2171, centre=(7.5, 0, 8.5), calandre="large", fin=rampe, texte_=("POLICE", 6.2, 7.0, 2.0, "#2b3a50"), livree=("#c1bdb0", lambda X, Y, Z, n: (X < 16.6) & (X > -3.8) & (abs(n[2]) > 0.5)))


def equiper(v):
    """Pick-up tout-terrain : pare-buffle, rampe de phares, arceau, jerrican et roue dans la benne."""
    m = avec(peinture, "#2b2d2c", 2182, 0.5, 0.3); b = v.b; B = v.B; pc = v.G["x"][6]
    for z in (-5.4, 5.4): barre_(v, (pc + 1.2, 3.0, z), (pc + 0.6, 9.8, z), 0.8, 0.8, m, "ahrb")
    for y in (6.4, 9.6): barre_(v, (pc + 1.1 - (y - 3) * 0.08, y, -8.2), (pc + 1.1 - (y - 3) * 0.08, y, 8.2), 0.7, 0.7, m, "ahrbgd")
    for s in (-1, 1): barre_(v, (-1.4, b(0), 8.4 * s), (-1.4, 16.4, 7.2 * s), 0.9, 0.9, m, "ahrb"); barre_(v, (-1.4, 16.0, 7.2 * s), (-9.4, b(-9), 8.4 * s), 0.8, 0.8, m, "ahrb")
    barre_(v, (-1.4, 16.4, -7.6), (-1.4, 16.4, 7.6), 0.9, 0.9, m, "ahrbgd"); barre_(v, (8.2, 16.2, -7.2), (8.2, 16.2, 7.2), 0.7, 0.6, m, "ahrgd")
    def phare(T): T.fond("#b9bfba"); d = np.hypot(T.s - T.w / 2, T.t - T.h_ / 2); T.mettre(T.w * 0.40 - d, "#1b1c1d", 1); T.mettre(np.minimum(np.abs(T.s - T.w / 2), np.abs(T.t - T.h_ / 2)) - 0.2, "#4a4d4e", 0.7)
    for z in (-5.4, -1.8, 1.8, 5.4): boite_(v, (8.0, 16.6, z - 1.3), (9.6, 19.0, z + 1.3), avec(plastique, "#1f2122", 2183), "grhd"); v.q([(9.6, 19.0, z + 1.3), (9.6, 19.0, z - 1.3), (9.6, 16.6, z - 1.3), (9.6, 16.6, z + 1.3)], phare, "phare", 2.4)
    def jerrican(T): peinture(T, "#5b5d3e", 2184, 0.6, 0.3); T.mettre(np.minimum(T.trait(1.4, 2.0, T.w - 1.4, T.h_ - 2.0), T.trait(T.w - 1.4, 2.0, 1.4, T.h_ - 2.0)) - 0.45, "#474a2e", 0.9, haut=0.4, rond=0.3)
    boite_(v, (-5.2, 6.0, 3.4), (-2.2, 11.0, 8.6), jerrican); C = v.P(-10.4, 6.2, -2.6)
    with v.o.piece("secours"): v.o.cylindre(C, (0, 1, 0), [(3.9 * v.ech, 2.4 * v.ech), (3.9 * v.ech, 0)], 10, avec(caoutchouc, "#26272a", 2185), D=1.6, haut=lambda T: (T.fond("#26272a"), T.mettre(np.hypot(T.s - T.w / 2, T.t - T.h_ / 2) - T.w * 0.30, "#7d8180", 1), T.mettre(np.hypot(T.s - T.w / 2, T.t - T.h_ / 2) - T.w * 0.10, "#33363a", 1)))


auto("pickup", "#7a6a52", "pickup", "ssscss", 0, 2181, centre=(8.0, 0, 9.5), calandre="large", fin=equiper, r=4.1)
for _n, _c, _v, _p, _g in (("van_blue", "#40566b", "sss", 1, 2201), ("van_red", "#7f3a31", "fss", 2, 2210), ("van_green", "#55654a", "ssc", 0, 2221), ("van_yellow", "#93834e", "sss", 3, 2230)): vehicule(_n, lambda o, c=_c, v=_v, g=_g: Fourgon(o, c, vitres=v, g=g), lambda v, p=_p: v.monter(PLATS[p]))
vehicule("ambulance", lambda o: Fourgon(o, "#c4c0b3", "ambulance", "ssf", g=2241), lambda v: v.monter(PLATS[2]))
for _n, _c, _v, _g in (("bus_green", "#5b6b48", "sssfssscsssss", 2251), ("bus_yellow", "#97824b", "fsscssssssfss", 2261), ("bus_blue", "#466079", "ssssscssssscs", 2271), ("bus_red", "#80392f", "ssfssssssssss", 2281)): vehicule(_n, lambda o, c=_c, v=_v, g=_g: Bus(o, c, v, g=g), lambda v: v.monter())
for _n, _c, _g in (("tanker_orange", "#8d5839", 2291), ("tanker_green", "#55674a", 2301), ("tanker_purple", "#5e5063", 2311)): vehicule(_n, lambda o, c=_c, g=_g: Citerne(o, c, g=g), lambda v: v.monter())


# ------------------------------------------------------------------------------------------------ tracteurs
class Tracteur(Vehicule):
    """Tracteur agricole, une unité = un point : 1 récent, cabine et quatre grosses roues ; 2 le même à arceau ; 3 ancien, petites roues devant, siège à l'air."""

    def __init__(self, o, coul, genre, centre, **k): super().__init__(o, coul, milieu=0.0, centre=centre, W=20.0, B=6.5, T=6.0, ech=1.0, **k); self.genre = genre

    boite_ = Fourgon.boite_

    def fer(self, T): fonte(T, "#3c3f3e", self.g + 11, 0.5); T.c = mel(T.c, hexa("#6d604b"), 0.45 * lisse(0.45, 0.8, bruit3(T.P, 0.12, self.g + 12, 3)))

    def tole_c(self, T):
        """Tôle peinte : passée, éraflée, boueuse en bas."""
        X, Y, Z, n = self.lire(T); g = self.g; T.fond(self.coul); T.c *= (0.92 + 0.14 * bruit3(T.P, 0.10, g, 3))[..., None]; T.b += 0.2
        if n[1] > 0.6: T.c = mel(T.c, hexa("#a29a88"), 0.22 + 0.25 * bruit3(T.P, 0.09, g + 1, 3))
        ro = lisse(0.66, 0.77, bruit3(T.P, 0.17, g + 3, 4) + 0.10 * lisse(20, 8, Y)); T.c = mel(T.c, hexa("#6e4429") * (0.75 + 0.5 * bruit3(T.P, 0.6, g + 4, 3))[..., None], 0.85 * ro); T.c = mel(T.c, hexa("#6d604b"), 0.5 * lisse(16, 6, Y + 6 * (bruit3(T.P, 0.2, g + 5, 3) - 0.5)))

    def pneu(self, x, z, s, r, l, D=2.0):
        """Pneu à crampons, jante peinte."""
        C = self.P(x, r, z * s); Z = np.array([float(s), 0, 0]); N = 14; A, B = np.array([0, -1.0, 0]), np.cross(Z, np.array([0, -1.0, 0])); pt = lambda k, w: C + (A * math.cos(2 * math.pi * (k - 0.5) / N) + B * math.sin(2 * math.pi * (k - 0.5) / N)) * r + Z * w; jante = {"#7d8180": "#8d8a7c"}.get(self.coul, "#b9b2a0")
        def gomme(T): T.fond("#1f2022"); u = (T.s / T.w + np.abs(T.t / T.h_ - 0.5) * 0.9) % 0.5; c = u < 0.24; T.c = np.where(c[..., None], hexa("#2f3133"), T.c); T.h += 1.2 * c; T.c = mel(T.c, hexa("#75654c"), 0.45 * lisse(0.45, 0.8, bruit3(T.P, 0.2, 2401, 3)) + 0.22 * ~c); T.grain(0.08, 1.5, 2402, 2)
        def flanc(T):
            d = np.hypot(T.s - T.w / 2, T.t - T.h_ / 2); a = np.arctan2(T.t - T.h_ / 2, T.s - T.w / 2); T.fond("#222325"); T.c *= (0.90 + 0.16 * np.sin(d * 2.2) ** 2)[..., None]; T.mettre(np.where(d > r * 0.80, np.abs((a * N / math.pi) % 1 - 0.5) * 3 - 0.75, 9), "#303234", 0.9, haut=0.6, rond=0.3); k = d < r * 0.56; T.c = np.where(k[..., None], hexa(jante) * (0.72 + 0.4 * bruit3(T.P, 0.3, 2403, 3))[..., None], T.c); T.mettre(np.abs(d - r * 0.56) - r * 0.03, "#101112", 0.9)
            T.mettre(np.where((d > r * 0.24) & (d < r * 0.46), 0.17 - np.abs(((a * 8 / (2 * math.pi)) % 1) - 0.5), 9), "#17181a", 0.75, haut=-0.6, rond=0.2); T.mettre(d - r * 0.17, "#55585a", 1, haut=0.5, rond=0.5); T.c = mel(T.c, hexa("#6e4429"), 0.45 * lisse(0.5, 0.75, bruit3(T.P, 0.25, 2404, 4))); T.c = mel(T.c, hexa("#75654c"), 0.40 * lisse(0.45, 0.85, bruit3(T.P, 0.15, 2405, 3)))
        with self.o.piece("tracteur_%d_%d_%s" % (round(r * 10), round(l * 10), jante)):
            for k in range(N): self.o.plan([pt(k, 0), pt(k + 1, 0), pt(k + 1, -l), pt(k, -l)], gomme, "gomme", D * 0.8)
            for w, p in ((0, flanc), (-l, gomme)):
                V = [pt(k if w == 0 else -k, w) for k in range(N)]
                for i in range((N - 2) // 2): q = [V[i], V[i + 1], V[N - 2 - i], V[N - 1 - i]] if N - 2 - i > i + 1 else [V[i], V[i + 1], V[N - 1 - i], V[N - 1 - i]]; self.o._bout(q, V, p if w == 0 else avec(uni("#1b1c1d")), ("flanc", w), D if w == 0 else 0.4, Z if w == 0 else -Z, A, C + Z * w, r, False)

    def monter(self):
        q, bo, fer, c, gen = self.q, self.boite_, self.fer, self.tole_c, self.genre; ha = 28.0 if gen != 3 else 25.5; nez, ar = (34.0, -34.0) if gen == 1 else (31.0, -31.0) if gen == 2 else (33.0, -30.0)
        if self.loin: return self.loin_(ha, nez, ar)
        # moteur et capot
        def flanc(T): c(T); X, Y, Z, n = self.lire(T); persiennes_(T, X, Y, nez - 15, 17.5, nez - 4, ha - 3.0); self.trait_(T, np.abs(d_rect(X, Y, 1.6, 15.6, nez - 0.8, ha - 0.8)), NOIR, 0.5, 0.14); self.trait_(T, np.abs(Y - ha + 1.6) - 0.5, "#c3bca8", 0.65, 0.0)
        def nezp(T):
            c(T); X, Y, Z, n = self.lire(T); g = d_rect(Z, Y, -5.0, 14.6, 5.0, ha - 5.2, 0.6); self.trait_(T, g, "#0e0f10", 1, 0.0); self.trait_(T, np.where(g < -0.3, np.abs(Y % 1.5 - 0.75), 9), "#5d605e", 0.8, 0.22); self.trait_(T, np.abs(g), "#8a8c86", 0.7, 0.2)
            for s in (-1, 1): d = np.hypot(Z - 3.6 * s, Y - ha + 2.9); self.trait_(T, d - 1.5, "#c3c8c0", 1, 0.0); self.trait_(T, np.abs(d - 1.6), NOIR, 0.9, 0.18)
        def dessus(T): c(T); X, Y, Z, n = self.lire(T); self.trait_(T, np.abs(Z), NOIR, 0.4, 0.14); self.feuilles(T, 60)
        self.cote(1, [(1.0, ha, 6.6), (nez, ha - 1.4, 6.0), (nez, 14.0, 6.0), (1.0, 14.0, 6.6)], flanc); self.cote(-1, [(1.0, ha, 6.6), (nez, ha - 1.4, 6.0), (nez, 14.0, 6.0), (1.0, 14.0, 6.6)], flanc); q([(nez, ha - 1.4, 6.0), (nez, ha - 1.4, -6.0), (nez, 14.0, -6.0), (nez, 14.0, 6.0)], nezp, D=3); q([(1.0, ha, -6.6), (nez, ha - 1.4, -6.0), (nez, ha - 1.4, 6.0), (1.0, ha, 6.6)], dessus)
        def bloc(T): fonte(T, "#4a4c48", self.g + 21, 0.6); b = bruit3(T.P, 0.22, self.g + 22, 3); T.h += 1.6 * b; T.c *= (0.62 + 0.7 * b)[..., None]
        bo((-2.0, 8.0, -4.6), (nez - 3, 14.0, 4.6), bloc, "agdb"); bo((-26.0, 8.6, -5.4), (-1.0, 19.0, 5.4), bloc, "argdh"); tube(self.o, self.P(12.0, ha - 1, 4.0), self.P(12.0, ha + 15.0, 4.0), 1.0, avec(fonte, "#5b4a3c", self.g + 23, 0.8), 6, 1.6); tube(self.o, self.P(12.0, ha + 4, 4.0), self.P(12.0, ha + 11.0, 4.0), 1.7, avec(fonte, "#4a4541", self.g + 24, 0.7), 6, 1.6, "ab")
        if gen != 3: tube(self.o, self.P(4.0, ha - 1, 4.4), self.P(4.0, ha + 9.0, 4.4), 1.3, fer, 6, 1.6, "b")
        # roues, essieux, ailes
        xr, rr, lr, zr = (-19.0, 13.5, 8.6, 20.6) if gen != 3 else (-17.0, 13.0, 7.6, 19.6); xf, rf, lf, zf = (22.0, 11.0, 7.4, 19.8) if gen == 1 else (20.0, 10.0, 7.0, 18.4) if gen == 2 else (23.0, 7.4, 5.0, 17.4); tube(self.o, self.P(xr, rr, -14), self.P(xr, rr, 14), 2.4, fer, 6, 1.2); tube(self.o, self.P(xf, rf, -13), self.P(xf, rf, 13), 1.6, fer, 6, 1.2)
        for s in (-1, 1):
            self.pneu(xr, zr, s, rr, lr); self.pneu(xf, zf, s, rf, lf); G = [(xr - 14.6, 15.0), (xr - 11.0, 24.4), (xr - 2.0, 29.2), (xr + 8.6, 26.6), (xr + 13.4, 19.4)]
            for (a, b), (d, e) in zip(G[:-1], G[1:]): P_ = [(a, b, 10.4 * s), (d, e, 10.4 * s), (d, e, 20.4 * s), (a, b, 20.4 * s)]; q(P_ if s > 0 else [P_[3], P_[2], P_[1], P_[0]], c, double=True)
            self.poly([(x, y, 10.4 * s) for x, y in (G if s > 0 else G[::-1])], c, double=True, D=1.4)
        # poste de conduite
        no = avec(caoutchouc, "#26282a", self.g + 31); bo((-24.0, 19.0, -5.0), (-1.0, 20.0, 5.0), fer, "ahrgd"); bo((-1.0, 19.0, -6.2), (1.0, ha + 2.0, 6.2), avec(tole, "#33363a", self.g + 32, 0.5), "arhgd")
        def housse(T): tissu(T, "#3a3632", self.g + 33, 0.05, 0.4); T.c = mel(T.c, hexa("#b59a5c"), 0.9 * (bruit3(T.P, 0.3, self.g + 34, 3) > 0.70))
        self.boite_((-20.0, 22.0, -4.4), (-11.6, 24.2, 4.4), housse, "agdhrb"); self.boite_((-21.6, 23.6, -4.2), (-19.6, 32.0, 4.2), housse, "agdhr"); tube(self.o, self.P(-15.6, 20, 0), self.P(-15.6, 22, 0), 1.2, fer, 5, 1.4); tube(self.o, self.P(-1.0, ha, 0), self.P(-5.4, ha + 4.4, 0), 0.6, fer, 5, 1.6)
        C = self.P(-5.6, ha + 4.6, 0); volant(self.o, tuple(C), 4.4, no, 8, 0.9, 3, (0, 0.80, 0.60))
        # attelage, masses avant
        for s in (-1, 1): barre_(self, (ar + 9, 10.0, 4.6 * s), (ar - 1.0, 7.0, 6.4 * s), 1.4, 1.2, fer, "ahrbg"); barre_(self, (ar + 9, 17.0, 3.0 * s), (ar + 1.6, 12.0, 6.0 * s), 0.8, 0.8, fer, "ahrb")
        bo((nez, 8.6, -6.4), (nez + 2.6, 13.4, 6.4), fer, "aghdb")
        if gen == 1: self.cabine(c)
        elif gen == 2:
            for s in (-1, 1): barre_(self, (-23.0, 19.0, 9.2 * s), (-23.0, 40.0, 9.2 * s), 1.6, 1.6, fer, "ahrb")
            barre_(self, (-23.0, 40.0, -9.9), (-23.0, 40.0, 9.9), 1.6, 1.6, fer, "ahrbgd")
        return self

    def cabine(self, c):
        """Montants, vitres sales, toit, deux gyrophares orange."""
        x0, x1, z, y0, y1 = -27.0, 0.6, 9.6, 19.4, 44.0; q = self.q
        def verre_c(T):
            X, Y, Z, n = self.lire(T); self.fer(T); U = X if abs(n[2]) > 0.5 else Z; a, b = U.min(), U.max(); self.vitres(T, U, Y, [(d_rect(U, Y, a + 1.5, y0 + 1.4, b - 1.5, y1 - 1.2, 0.8), "f" if n[2] < -0.5 else "s")]); d = d_rect(U, Y, a + 1.5, y0 + 1.4, b - 1.5, y1 - 1.2, 0.8)
            if abs(n[2]) > 0.5: self.trait_(T, np.where(d < 0, np.abs(X + 8.0), 9), "#2b2e2d", 1, 0.5)
        self.plein = True
        q([(x0, y1, z), (x1, y1, z), (x1, y0, z), (x0, y0, z)], verre_c); q([(x1, y1, -z), (x0, y1, -z), (x0, y0, -z), (x1, y0, -z)], verre_c); q([(x1, y1, z), (x1, y1, -z), (x1, 30.0, -z), (x1, 30.0, z)], verre_c); q([(x0, y1, -z), (x0, y1, z), (x0, y0, z), (x0, y0, -z)], verre_c)
        self.boite_((x0 - 1.4, y1, -z - 1.2), (x1 + 1.8, y1 + 2.4, z + 1.2), c, "argdhb")
        for s in (-1, 1): self.boite_((x0 + 2, y1 + 2.4, 7.0 * s - 1.2), (x0 + 4.4, y1 + 4.4, 7.0 * s + 1.2), avec(plastique, "#a8682c", self.g + 41, 0.4), "argdh"); retro(self, x1 + 0.6, 33.0, z + 0.4, s, 4.2, 6.0)

    def loin_(self, ha, nez, ar):
        """De loin : capot et châssis en boîtes, roues et ailes découpées dans deux plans, cabine en boîte."""
        c = self.tole_c; gen = self.genre; xr, rr = (-19.0, 13.5) if gen != 3 else (-17.0, 13.0); xf, rf = (22.0, 11.0) if gen == 1 else (20.0, 10.0) if gen == 2 else (23.0, 7.4)
        def flanc(T):
            c(T); X, Y, Z, n = self.lire(T); T.a = np.where((np.hypot((X - xr) / 14.6, (Y - 14.0) / 15.0) < 1) & (Y > 15), 1.0, 0.0)
            for x, r in ((xr, rr), (xf, rf)): d = np.hypot(X - x, Y - r); T.a = np.where(d < r, 1.0, T.a); T.c = np.where((d < r)[..., None], hexa("#242527"), T.c); T.c = np.where((d < r * 0.56)[..., None], hexa("#a39d8d"), T.c); T.c = np.where((d < r * 0.2)[..., None], hexa("#55585a"), T.c)
        def nez_(T): c(T); X, Y, Z, n = self.lire(T); self.trait_(T, d_rect(Z, Y, -4.6, 14.6, 4.6, ha - 4.6), "#0e0f10", 1, 0.0)
        for s in (-1, 1): self.cote(s, [(-34, 30, 17.0), (36, 30, 17.0), (36, 0, 17.0), (-34, 0, 17.0)], flanc, double=True); self.q([(xr - 9, 27.6, 10.0 * s), (xr + 8, 27.6, 10.0 * s), (xr + 8, 27.6, 20.0 * s), (xr - 9, 27.6, 20.0 * s)][::s] if s > 0 else [(xr - 9, 27.6, -20.0), (xr + 8, 27.6, -20.0), (xr + 8, 27.6, -10.0), (xr - 9, 27.6, -10.0)], c)
        self.boite_((1.0, 13.0, -6.4), (nez, ha - 0.6, 6.4), c, "gdh"); self.q([(nez, ha - 0.6, 6.4), (nez, ha - 0.6, -6.4), (nez, 9.0, -6.4), (nez, 9.0, 6.4)], nez_); self.boite_((-26.0, 9.0, -5.4), (nez - 2, 13.0 if gen == 1 else 19.0, 5.2), self.fer, "rgdh")
        if gen == 1:
            def v(T): self.verre_sombre(T, *self.lire(T)[:2]); T.mettre(-T.rect(0, 0, T.w, T.h_) - 1.2, "#2b2e2d", 1)
            self.boite_((-27.0, 20.0, -9.6), (0.6, 44.0, 9.6), v, "argd"); self.boite_((-28.0, 44.0, -10.8), (2.4, 46.4, 10.8), c, "argdh")
        else: self.boite_((-21.6, 20.0, -4.2), (-19.0, 32.0, 4.2), avec(uni("#3a3632")), "agdrh")
        return self


def persiennes_(T, X, Y, x0, y0, x1, y1):
    d = d_rect(X, Y, x0, y0, x1, y1); T.mettre(np.where(d < 0, np.abs(Y % 1.8 - 0.9) - 0.45, 9), "#101112", 0.9, haut=-0.5, rond=0.2)


TRACTEURS = {1: ("gray", "green", "orange", "red"), 2: ("gray", "green", "orange", "red", "yellow"), 3: ("gray", "green", "orange", "red", "yellow")}; TEINTES = {"gray": "#7d8180", "green": "#4f6442", "orange": "#a0603a", "red": "#86382f", "yellow": "#ab9148"}; PLACE = {1: (8.0, 0, 7.0), 2: (8.0, 0, 7.0), 3: (8.0, 0, 6.0)}
for _k, _l in TRACTEURS.items():
    for _i, _n in enumerate(_l): vehicule("tractor_%d_%s" % (_k, _n), lambda o, k=_k, n=_n, i=_i: Tracteur(o, TEINTES[n], k, PLACE[k], g=2500 + 40 * k + 7 * i), lambda v: v.monter())


# ------------------------------------------------------------------------------------------------ voiture accidentée de heraliz_decors (2 x 4 blocs)
def choc_avant(p):
    x, y, z = p; c = lambda v, a, b: float(np.clip((v - a) / (b - a), 0, 1)); t = c(x, 18.2, 31); k = 0.35 + 0.65 * c(z, -8, 8); return np.array([x - 4.8 * t * t * k, y - 0.7 * t * k * (y < 7), z + 1.0 * t * k * np.sign(-z) * (abs(z) > 5)])


def accidentee(v):
    """Berline emboutie de face, capot plié, moteur à l'air."""
    v.monter(capot=False); b, c = v.b, v.caisse; v.q([(18.2, b(18.2) + 0.3, -9.4), (23.0, 12.4, -8.8), (23.6, 13.8, 8.8), (18.2, b(18.2) + 0.3, 9.4)], c, double=True); v.q([(23.0, 12.4, -8.8), (29.6, 8.8, -8.0), (29.6, 9.2, 8.0), (23.6, 13.8, 8.8)], c, double=True)
    def moteur(T): fonte(T, "#3b3c3b", 2702, 0.6); q = bruit3(T.P, 0.30, 2703, 3); T.c *= (0.5 + 0.9 * q)[..., None]; T.h += 1.4 * q
    v.q([(18.2, 7.6, -10.0), (29.6, 7.0, -8.4), (29.6, 7.0, 8.4), (18.2, 7.6, 10.0)], moteur, D=2.0); boite_(v, (19.6, 7.0, -4.0), (25.0, 10.0, 3.4), moteur); v.finir((0, 1.2, 0, 0), retros=(-1,))
    def eclats(T): T.fond("#a9b8b6"); d = np.hypot((T.s - T.w / 2) / (T.w / 2), (T.t - T.h_ / 2) / (T.h_ / 2)); T.c *= (0.55 + 0.7 * bruit3(T.P, 2.0, 2705, 2))[..., None]; T.a = np.where((bruit3(T.P, 1.1, 2704, 3) > 0.60 + 0.16 * d) & (d < 1), 1.0, 0.0)
    ajouree(v.o.plan([(0, 0.12, -6), (32, 0.12, -6), (32, 0.12, 14), (0, 0.12, 14)], eclats, D=3))


vehicule("voiture_accidentee", lambda o: Auto(o, "#7f7a6c", "berline", "fsscss", g=2701, D=3.0, centre=(16.0, 0, 33.0), ech=1.39, tole_=choc_avant), accidentee)
