"""Découpe d'un zombie des maquettes en faces prêtes pour le jeu : chaque face sait dans quels états du corps elle se dessine.

Le corps a 31 morceaux à 4 états (0 intact, 1 creusé, 2 os à nu, 3 parti), deux bits par morceau dans un seul nombre (« état »), plus un petit
nombre pour les protections (coiffe ou casque, gilet, tête entière partie). Une face porte quatre masques sur l'état :
    zero   : ces bits doivent tous être à 0            un    : ces bits doivent tous être à 1
    sauf   : aucun de ces morceaux ne doit être parti  abime : au moins un de ces bits doit être à 1 (0 = pas de condition)
et trois sur les protections (zeroP, unP, abimeP). Le jeu ne fait que comparer des nombres, une fois, quand l'état d'un zombie change :
tout le reste (quel dessin, quel trou, quel moignon) est décidé ici. Mêmes numéros que fr.heralisz.utils.zombies.Morceaux (Java).
"""
from outils3 import *
from moteur2 import _quads

# os animés par le jeu (les autres, doigts et pieds, sont cuits dans leur parent) ; la mâchoire devient un os
ANIMES = ["bassin", "torse", "tete", "brasD", "avbrasD", "brasG", "avbrasG", "cuisseD", "tibiaD", "cuisseG", "tibiaG", "machoire"]
PARENTS = [-1, 0, 1, 1, 3, 1, 5, 0, 7, 0, 9, 2]

# ------------------------------------------------------------------------------------------------ morceaux et bits
COU = 8
POITRINE, COTES_M, VENTRE = 9, 11, 13                  # + 0 (droite) ou 1 (gauche)
EPAULE, BRAS, AVBRAS, MAIN = 15, 16, 17, 18            # + 4 pour le côté gauche
CUISSE, GENOU, TIBIA, PIED = 23, 24, 25, 26            # + 4 pour le côté gauche
NOMS = (["tete_haut_avant_d", "tete_haut_avant_g", "tete_bas_avant_d", "tete_bas_avant_g", "tete_haut_arriere_d", "tete_haut_arriere_g", "tete_bas_arriere_d", "tete_bas_arriere_g", "cou",
         "poitrine_d", "poitrine_g", "cotes_d", "cotes_g", "ventre_d", "ventre_g"]
        + [f"{n}_{c}" for c in "dg" for n in ("epaule", "bras", "avant_bras", "main")] + [f"{n}_{c}" for c in "dg" for n in ("cuisse", "genou", "tibia", "pied")])
Y_TETE = -3.           # la tête est coupée sous les yeux : en haut le crâne et les yeux (ce qu'un casque protège), en bas le nez et la bouche
Y_RANGS = (-7.6, -3.6)  # poitrine | côtes | ventre
Y_EPAULE, Y_GENOU_C, Y_GENOU_T = 1.6, 4.3, 1.1


def LO(m): return 1 << (2 * m)
def HI(m): return 2 << (2 * m)
def PARTI(m): return 3 << (2 * m)


COIFFE_LO, COIFFE_HI, SANS_TETE = 1, 2, 1 << 10
def G_LO(i): return 4 << (2 * i)                        # gilet : 0 poitrine droite, 1 poitrine gauche, 2 côtes droites, 3 côtes gauches
def G_HI(i): return 8 << (2 * i)


LUEUR, PRES = 1, 2
STYLES = 4
TOUS = (1 << STYLES) - 1
DANS_LA_TETE = ("tete", "fond", "lueur", "machoire", "cervelle", "noyau", "langue")      # tout le reste est posé dessus : coiffe, casque, cheveux, voile
MAINS = ("main", "rang", "d0", "d1", "d2", "d3", "pouce")


class Q:
    """Une face : os animé, coin et deux côtés (repère de l'os), normale, image et part d'image, conditions."""
    __slots__ = ("os", "O", "A", "B", "N", "img", "rect", "dr", "styles", "zero", "un", "sauf", "abime", "zeroP", "unP", "abimeP")

    def visible(self, etat, prot, style=0, lod=0):
        if lod and self.dr & PRES or not self.styles >> style & 1:
            return False
        if etat & self.zero or etat & self.un != self.un or (self.abime and not etat & self.abime):
            return False
        if (etat & (etat >> 1) & 0x1555555555555555) & self.sauf:
            return False
        return not (prot & self.zeroP or prot & self.unP != self.unP or (self.abimeP and not prot & self.abimeP))


def effectif(etat):
    """Un morceau parti emporte ce qui pend dessous (sans coude, ni avant-bras ni main)."""
    for base in (EPAULE, EPAULE + 4, CUISSE, CUISSE + 4):
        for m in range(base, base + 3):
            if etat >> (2 * m) & 3 == 3:
                etat |= PARTI(m + 1)
    return etat


def de_loin(etat, lod):
    """Ce qu'on dessine de loin : à mi-distance plus de « creusé » ; au loin seulement les morceaux partis."""
    hi = etat >> 1 & 0x1555555555555555
    lo = etat & 0x1555555555555555
    if lod == 1:
        return (hi << 1) | (lo & hi)
    if lod >= 2:
        p = lo & hi
        return p | p << 1
    return etat


class Decoupe:
    def __init__(self, B, P, C, casque=False, gilet=False):
        self.B, self.P, self.C, self.casque, self.gilet = B, P, C, casque, gilet
        self.M = reperes(P)
        self.Q, self.initial, self.boites = [], [0] * 31, []
        self.pose = [tuple(P.get(n, (0, 0, 0))) + (0, 0, 0) for n in ANIMES]
        self.pose = [list(p[:6]) for p in self.pose]
        self.pivots = [list(OS[n][1]) if n in OS else [0, 0, 0] for n in ANIMES]
        self.coiffe = False
        self.faire()

    # -------------------------------------------------------------------------------------------- géométrie
    def vers(self, os_):
        a = os_
        while a not in ANIMES:
            a = OS[a][0]
        Ra, oa = self.M[a]
        Rs, os2_ = self.M[os_]
        return ANIMES.index(a), Ra.T @ Rs, Ra.T @ (os2_ - oa)

    def plan(self, os_, O, A, Bv, N, img, rect=(0, 0, 1, 1), piv=None, r=(0, 0, 0), dr=0, styles=TOUS, zero=0, un=0, sauf=0, abime=0, zeroP=0, unP=0, abimeP=0, machoire=False):
        """Ajoute une face posée dans le repère d'un os de la maquette (piv, r : rotation propre de sa boîte)."""
        O, A, Bv, N = [np.asarray(v, float) for v in (O, A, Bv, N)]
        q = Q()
        if machoire:
            q.os, q.O, q.A, q.B, q.N = 11, O - piv, A, Bv, N
        else:
            i, R, o = self.vers(os_)
            L = rot(*r)
            if piv is not None and any(r):
                O = L @ (O - piv) + piv
            q.os, q.O, q.A, q.B, q.N = i, R @ O + o, R @ L @ A, R @ L @ Bv, R @ L @ N
        q.img, q.rect, q.dr, q.styles = img, tuple(float(v) for v in rect), dr, styles
        q.zero, q.un, q.sauf, q.abime, q.zeroP, q.unP, q.abimeP = zero, un, sauf, abime, zeroP, unP, abimeP
        self.Q.append(q)
        return q

    @staticmethod
    def bornes(b):
        x, y, z, w, h, d = b.b
        return np.array([x, y, z], float), np.array([x + w, y + h, z + d], float)

    def face(self, b, f, sub=None, img=None, hors=0., **k):
        """Face f de la boîte b (ou la part de cette face qui borde la sous-boîte sub). img : autre image, même découpage. hors : décalage vers l'extérieur."""
        lo, hi = self.bornes(b)
        for ff, O, A, Bv, N in _quads(b):
            if ff == f:
                break
        O, A, Bv, N = [np.array(v, float) for v in (O, A, Bv, N)]
        rect = (0., 0., 1., 1.)
        if sub is not None:
            slo, shi = np.array(sub[:3], float), np.array(sub[3:], float)
            ax = int(np.argmax(np.abs(N)))
            if abs((shi if N[ax] > 0 else slo)[ax] - (hi if N[ax] > 0 else lo)[ax]) > 1e-6:
                return None
            u = sorted(((c - O) @ A) / (A @ A) for c in (slo, shi))
            v = sorted(((c - O) @ Bv) / (Bv @ Bv) for c in (slo, shi))
            u, v = np.clip(u, 0, 1), np.clip(v, 0, 1)
            if u[1] - u[0] < 1e-6 or v[1] - v[0] < 1e-6:
                return None
            O, A, Bv, rect = O + u[0] * A + v[0] * Bv, (u[1] - u[0]) * A, (v[1] - v[0]) * Bv, (u[0], v[0], u[1], v[1])
        image = (img if img is not None else b.img)[f]
        if not (image[..., 3] > .1).any():
            return None
        if b.nom == "machoire" and b.os == "tete":
            return self.plan(b.os, O + hors * N, A, Bv, N, image, rect, piv=b.piv, machoire=True, **k)
        return self.plan(b.os, O + hors * N, A, Bv, N, image, rect, piv=b.piv, r=b.r, **k)

    def boite(self, b, faces=None, sub=None, img=None, **k):
        for f in (DESSUS, DESSOUS, DROITE, AVANT, GAUCHE, ARRIERE):
            if (b.faces if faces is None else faces) & f:
                self.face(b, f, sub, img, **k)

    def fausse(self, os_, lo, hi, img, faces=COTES, piv=None, r=(0, 0, 0)):
        """Boîte du dedans (image commune) : sert seulement à poser ses faces."""
        lo, hi = np.asarray(lo, float), np.asarray(hi, float)
        return Bt(os_, *lo, *(hi - lo), img, faces, piv=piv if piv is not None else (0, 0, 0), r=r, nom="dedans commun")

    def cellules(self, b, plans, numero):
        """Sous-boîtes d'une boîte coupée par des plans {axe: [positions]} ; numero(centre) donne le morceau."""
        lo, hi = self.bornes(b)
        axes = []
        for a in range(3):
            c = [lo[a]] + [p for p in plans.get(a, ()) if lo[a] + 1e-6 < p < hi[a] - 1e-6] + [hi[a]]
            axes.append(list(zip(c[:-1], c[1:])))
        out = []
        for x in axes[0]:
            for y in axes[1]:
                for z in axes[2]:
                    sub = (x[0], y[0], z[0], x[1], y[1], z[1])
                    out.append((numero((x[0] + x[1]) / 2, (y[0] + y[1]) / 2, (z[0] + z[1]) / 2), sub))
        return out

    def note_boite(self, m, b, sub=None):
        """Garde la boîte de ce morceau pour le serveur (savoir quel morceau la balle touche), dans le repère de l'os animé."""
        lo, hi = self.bornes(b) if sub is None else (np.array(sub[:3], float), np.array(sub[3:], float))
        i, R, o = self.vers(b.os)
        L = rot(*b.r)
        if b.nom == "machoire":
            return
        pts = np.array([[x, y, z] for x in (lo[0], hi[0]) for y in (lo[1], hi[1]) for z in (lo[2], hi[2])])
        pts = (pts - b.piv) @ L.T + b.piv
        pts = pts @ R.T + o
        self.boites.append([m, i] + [round(float(v), 3) for v in (*pts.min(0), *pts.max(0))])

    def decalques(self, b, m, sub, faces, sorte="cratere", taille=3., cond=None, centres=None):
        """Cratères d'un morceau creusé : un dessin par style, sur une ou deux faces, posé juste au-dessus de la surface."""
        cond = cond if cond is not None else dict(zero=HI(m), un=LO(m))
        L = self.C[sorte]
        for s in range(STYLES):
            rg = np.random.default_rng(7919 * m + 31 * s + len(sorte))
            choix = [f for f in faces if b.faces & f or f == DESSUS] or list(faces)
            rg.shuffle(choix)
            for n, f in enumerate(choix[:(2 if s % 2 else 1) if len(choix) > 1 else 1]):
                self.decalque(b, f, sub, L[int(rg.integers(len(L)))], taille * rg.uniform(.85, 1.15), rg, styles=1 << s, centre=(centres or {}).get((s, f)), **cond)

    def decalque(self, b, f, sub, image, taille, rg, centre=None, dr=PRES, **cond):
        lo, hi = self.bornes(b)
        for ff, O, A, Bv, N in _quads(b):
            if ff == f:
                break
        O, A, Bv, N = [np.array(v, float) for v in (O, A, Bv, N)]
        la, lb = np.linalg.norm(A), np.linalg.norm(Bv)
        ua, ub = A / la, Bv / lb
        if sub is not None:                                             # le centre reste dans la part de face du morceau
            slo, shi = np.array(sub[:3], float), np.array(sub[3:], float)
            u = sorted(float((c - O) @ ua) for c in (slo, shi))
            v = sorted(float((c - O) @ ub) for c in (slo, shi))
            u, v = np.clip(u, 0, la), np.clip(v, 0, lb)
        else:
            u, v = (0, la), (0, lb)
        t = min(taille, la, lb * 1.4)
        if centre is None:
            cu, cv = rg.uniform(u[0] + .3 * (u[1] - u[0]), u[1] - .3 * (u[1] - u[0])), rg.uniform(v[0] + .3 * (v[1] - v[0]), v[1] - .3 * (v[1] - v[0]))
        else:
            cu, cv = centre
        cu, cv = float(np.clip(cu, t / 2, max(t / 2, la - t / 2))), float(np.clip(cv, t / 2, max(t / 2, lb - t / 2)))
        return self.plan(b.os, O + (cu - t / 2) * ua + (cv - t / 2) * ub + .04 * N, t * ua, t * ub, N, image, piv=b.piv, r=b.r, dr=dr, **cond)

    def bouchon(self, os_, y, b, img=None, haut=True, **cond):
        """Chair coupée en travers d'un membre, à la hauteur y de l'os (section de la boîte b)."""
        lo, hi = self.bornes(b)
        im = img if img is not None else self.C["coupe"][0]
        self.plan(os_, (lo[0], y, hi[2]), (hi[0] - lo[0], 0, 0), (0, 0, lo[2] - hi[2]), (0, -1 if haut else 1, 0), im, piv=b.piv, r=b.r, **cond)

    def moignon(self, os_, y, b, n=0, sens=1, **cond):
        """Bout d'os cassé dans un bourrelet de chair, sous la hauteur y (sens = -1 : vers le haut, pour le cou)."""
        lo, hi = self.bornes(b)
        cx, cz = (lo[0] + hi[0]) / 2, (lo[2] + hi[2]) / 2
        larg = min(hi[0] - lo[0], hi[2] - lo[2]) - .4
        oc, ch = self.C["moignon"][n]
        l, ho = 1.125, 2.5
        for (lx, h_, img, faces) in ((l, ho, oc, COTES), (larg, .9, ch, COTES | DESSOUS)):
            y0, y1 = (y - .2, y - .2 + h_) if sens > 0 else (y + .2 - h_, y + .2)
            fb = self.fausse(os_, (cx - lx / 2, y0, cz - lx / 2), (cx + lx / 2, y1, cz + lx / 2), img, faces, piv=b.piv, r=b.r)
            for f in (DROITE, AVANT, GAUCHE, ARRIERE, DESSOUS):
                if faces & f:
                    q = self.face(fb, f, **cond)
                    if q is not None and sens < 0:                    # retourné : l'image se lit de bas en haut
                        if f == DESSOUS:
                            q.O = q.O + self.vers(os_)[1] @ rot(*b.r) @ np.array([0, -h_, 0.])
                        else:
                            q.rect = (q.rect[0], q.rect[3], q.rect[2], q.rect[1])

    # -------------------------------------------------------------------------------------------- le zombie
    def faire(self):
        B = self.B
        par_os = {}
        for b in B:
            par_os.setdefault(b.os, []).append(b)
        self.tete([b for b in B if b.os == "tete"])
        self.torse([b for b in B if b.os == "torse"])
        for b in par_os.get("bassin", ()):
            self.boite(b, dr=0 if b.loin else PRES)
        for c, cote in enumerate("DG"):
            self.membre(c, cote, par_os, "bras")
            self.membre(c, cote, par_os, "jambe")
        for b in B:
            if b.os == "monde":
                raise ValueError("boîte posée dans le monde")
        # un morceau absent de la maquette (bras déjà arraché, ventre vide) est « parti » dès le départ ; ce qui pend dessous aussi
        la = {b[0] for b in self.boites}
        for m in range(31):
            if m not in la:
                self.initial[m] = 3
        e = 0
        for m, v in enumerate(self.initial):
            e |= v << (2 * m)
        self.etat0 = effectif(e)

    def dr(self, b):
        return (0 if b.loin else PRES) | (LUEUR if b.lueur else 0)

    # ---- tête
    def tete(self, L):
        T = [b for b in L if b.nom == "tete"]
        hi_tous = sum(HI(m) for m in range(8))
        num = lambda x, y, z: (x > 0) + (y > Y_TETE) * 2 + (z > 0) * 4
        for b in T:
            C = self.cellules(b, {0: [0.], 1: [Y_TETE], 2: [0.]}, num)
            couvert = not b.faces & DESSUS                               # dessus caché par une coiffe : il revient quand elle tombe
            for f in (DESSUS, DESSOUS, DROITE, AVANT, GAUCHE, ARRIERE):
                if not (b.faces | DESSUS) & f:
                    continue
                kp = dict(zeroP=SANS_TETE, unP=(COIFFE_LO | COIFFE_HI) if f == DESSUS and couvert else 0)
                self.face(b, f, zero=hi_tous, **kp)
                for m, sub in C:
                    self.face(b, f, sub, zero=HI(m), abime=hi_tous, **kp)                      # intact ou creusé, tête entamée ailleurs
                    self.face(b, f, sub, img=self.C["crane"], un=HI(m), zero=LO(m), **kp)       # os à nu : le crâne
            noyau_ = self.fausse("tete", (-2.9, -7.3, -3.0), (2.9, -1.2, 3.0), self.C["cervelle"], TOUT)
            for m, sub in C:
                self.note_boite(m, b, sub)
                cx = {(s, AVANT): None for s in range(STYLES)}
                if m in (0, 1):                                          # un dessin sur quatre vise l'orbite
                    lo, hi = self.bornes(b)
                    cx[(1, AVANT)] = ((-1.72 if m == 0 else 1.72) - lo[0], 3.95)
                self.decalques(b, m, sub, [AVANT if m < 4 else ARRIERE, DROITE if m % 2 == 0 else GAUCHE], taille=3.2,
                               cond=dict(zero=HI(m), un=LO(m), zeroP=SANS_TETE), centres={k: v for k, v in cx.items() if v})
                # parti : on voit le dedans (cervelle en haut, chair en bas)
                lo, hi = self.bornes(noyau_)
                ns = tuple(np.maximum(lo, sub[:3])) + tuple(np.minimum(hi, sub[3:]))
                self.boite(noyau_, TOUT, ns, un=PARTI(m), zeroP=SANS_TETE)
            # chair coupée entre un morceau parti et son voisin encore là
            lo, hi = self.bornes(b)
            for m, sub in C:
                for ax, bit in ((0, 1), (1, 2), (2, 4)):
                    v = m ^ bit
                    plan_ = (0., Y_TETE, 0.)[ax]
                    s = list(sub)
                    s[ax] = s[ax + 3] = plan_
                    O, A, Bv, N = self.plan_axe(s, ax, -1 if m & bit else 1)
                    self.plan("tete", O, A, Bv, N, self.C["coupe"][m % 2], piv=b.piv, r=b.r, un=PARTI(v), sauf=LO(m), zeroP=SANS_TETE)
        if not T:
            self.initial[0:8] = [3] * 8
        front = HI(0) | HI(1) | HI(2) | HI(3)
        for b in L:
            if b.nom == "tete":
                continue
            d = self.dr(b)
            lo, hi = self.bornes(b)
            if b.nom == "fond":
                self.face(b, AVANT, zero=front, zeroP=SANS_TETE, dr=d)
                for m, sub in self.cellules(b, {0: [0.], 1: [Y_TETE]}, lambda x, y, z: (x > 0) + (y > Y_TETE) * 2):
                    self.face(b, AVANT, sub, sauf=LO(m), abime=front, zeroP=SANS_TETE, dr=d)
            elif b.nom == "lueur" and lo[2] > -3.9:                     # les yeux, les plaies qui luisent : chaque moitié s'éteint avec son coin de tête
                for m, sub in self.cellules(b, {0: [0.]}, lambda x, y, z: int(x > 0) + 2 * int(y > Y_TETE)):
                    self.boite(b, None, sub, zero=HI(m), zeroP=SANS_TETE, dr=d)
            elif b.nom == "machoire":
                self.pivots[11], self.pose[11] = [float(v) for v in b.piv], [float(v) for v in b.r] + [0., 0., 0.]
                self.boite(b, zero=HI(2) | HI(3), zeroP=SANS_TETE, dr=d)
            elif b.nom in ("cervelle", "noyau"):
                self.boite(b, zeroP=SANS_TETE, dr=d)
            elif self.accroche(b) == "coiffe":
                self.coiffe = True
                self.boite(b, zeroP=SANS_TETE | COIFFE_HI, dr=d)
            else:                                                       # bas du visage : part avec la mâchoire
                self.boite(b, zero=HI(2) | HI(3), zeroP=SANS_TETE, dr=d)
        if self.casque:                                                 # balles arrêtées par le casque : il se cabosse
            cq = max((b for b in L if b.nom.startswith("casque")), key=lambda b: b.b[3] * b.b[4] * b.b[5], default=None)
            if cq is not None:
                rg = np.random.default_rng(5)
                for i, f in enumerate((AVANT, DROITE, GAUCHE, ARRIERE)):
                    self.decalque(cq, f, None, self.C["impact"][i % 3], 1.5, rg, unP=COIFFE_LO, zeroP=SANS_TETE | COIFFE_HI)

    def accroche(self, b):
        return "bas" if b.nom in DANS_LA_TETE and not (b.nom == "lueur" and b.b[2] <= -3.9) else "coiffe"

    @staticmethod
    def plan_axe(s, ax, sens):
        """Rectangle d'une sous-boîte aplatie sur l'axe ax (coin, deux côtés, normale tournée vers sens)."""
        lo, hi = np.array(s[:3], float), np.array(s[3:], float)
        a, b = [i for i in range(3) if i != ax]
        A, Bv, N = np.zeros(3), np.zeros(3), np.zeros(3)
        A[a], Bv[b], N[ax] = hi[a] - lo[a], hi[b] - lo[b], sens
        return lo, A, Bv, N

    # ---- torse
    def torse(self, L):
        T = [b for b in L if b.nom == "torse"]
        gil = [b for b in L if b.nom in ("gilet", "gilet pare-coups")] if self.gilet else []
        rang = lambda y: int(y > Y_RANGS[0]) + int(y > Y_RANGS[1])
        num = lambda x, y, z: POITRINE + 2 * rang(y) + int(x > 0)
        for b in T:
            lo, hi = self.bornes(b)
            C = self.cellules(b, {0: [0.], 1: list(Y_RANGS)}, num)
            hi_tous = sum(HI(m) for m, _ in C)
            self.boite(b, zero=hi_tous)
            w, h, d = hi - lo
            # dedans commun : entrailles (deux rangs du haut), tripes (ventre), en retrait de la surface
            klo, khi = lo + (.7, .5, .6), hi - (.7, 0, .6)
            dedans = self.fausse("torse", klo, (khi[0], min(khi[1], Y_RANGS[1]), khi[2]), self.C["dedans"], TOUT, piv=b.piv, r=b.r)
            tripes = self.fausse("torse", (klo[0], Y_RANGS[1], klo[2]), khi, self.C["tripes"], TOUT, piv=b.piv, r=b.r) if khi[1] > Y_RANGS[1] + .3 else None
            cage = self.fausse("torse", lo, (hi[0], min(hi[1], Y_RANGS[1]), hi[2]), self.C["cotes"], COTES, piv=b.piv, r=b.r)
            for m, sub in C:
                self.note_boite(m, b, sub)
                r_ = (m - POITRINE) // 2
                self.boite(b, None, sub, zero=HI(m), abime=hi_tous)
                self.decalques(b, m, sub, [AVANT, ARRIERE], taille=3.4)
                os_nu = dict(un=HI(m), zero=LO(m))
                if r_ < 2:
                    self.boite(cage, COTES, sub, **os_nu)
                    cl, ch = self.bornes(dedans)
                else:
                    cl, ch = self.bornes(tripes) if tripes is not None else (None, None)
                if cl is not None:
                    ns = tuple(np.maximum(cl, sub[:3])) + tuple(np.minimum(ch, sub[3:]))
                    if all(ns[i + 3] - ns[i] > .05 for i in range(3)):
                        self.boite(dedans if r_ < 2 else tripes, COTES | (DESSUS if r_ == 0 else 0), ns, **os_nu)
            # troué de part en part : chair coupée sur les voisins encore là, colonne au milieu
            for m, sub in C:
                r_, k_ = (m - POITRINE) // 2, (m - POITRINE) % 2
                voisins = [(m ^ 1, 0, 0., -1 if k_ else 1)]                # (voisin, axe, plan, côté du voisin)
                if r_ > 0:
                    voisins.append((m - 2, 1, sub[1], -1))
                if r_ < 2:
                    voisins.append((m + 2, 1, sub[4], 1))
                for v, ax, pl, sens in voisins:
                    if not any(mm == v for mm, _ in C):
                        continue
                    s = list(sub)
                    s[ax] = s[ax + 3] = pl
                    O, A, Bv, N = self.plan_axe(s, ax, sens)
                    self.plan("torse", O, A, Bv, N, self.C["coupe"][m % 2], piv=b.piv, r=b.r, un=PARTI(v), sauf=LO(m))
            col = self.C["colonne"]
            for r_ in range(3):
                y0, y1 = max(lo[1], (lo[1], *Y_RANGS)[r_]), min(hi[1], (*Y_RANGS, hi[1])[r_])
                if y1 - y0 < .2:
                    continue
                D_, G_ = POITRINE + 2 * r_, POITRINE + 2 * r_ + 1
                fb = self.fausse("torse", (-.875, lo[1], .1), (.875, lo[1] + 12., 1.6), col, COTES, piv=b.piv, r=b.r)
                self.boite(fb, COTES, (-.875, y0, .1, .875, y1, 1.6), un=PARTI(D_))
                self.boite(fb, COTES, (-.875, y0, .1, .875, y1, 1.6), un=PARTI(G_), sauf=LO(D_))
            # gilet peint sur le torse : impacts puis trou
            if self.gilet and not gil:
                self.marques_gilet(b, C)
        for b in gil:                                                   # gilet en volume : chaque quart peut être percé
            lo, hi = self.bornes(b)
            ng = lambda x, y, z: 2 * int(y > Y_RANGS[0]) + int(x > 0)
            C = self.cellules(b, {0: [0.], 1: [Y_RANGS[0]]}, ng)
            hi_g = sum(G_HI(i) for i, _ in C)
            self.boite(b, zeroP=hi_g, dr=self.dr(b))
            for i, sub in C:
                m = POITRINE + i
                for f in (DESSUS, DESSOUS, DROITE, AVANT, GAUCHE, ARRIERE):
                    if not b.faces & f:
                        continue
                    if f in (AVANT, ARRIERE):                           # percé et torse ouvert dessous : on voit à travers
                        self.face(b, f, sub, zeroP=G_HI(i), abimeP=hi_g, dr=self.dr(b))
                        self.face(b, f, sub, unP=G_HI(i), zero=HI(m), dr=self.dr(b))
                    else:
                        self.face(b, f, sub, abimeP=hi_g, dr=self.dr(b))
            self.marques_gilet(b, [(POITRINE + i, sub) for i, sub in C])
        for b in L:
            if b in T or b in gil:
                continue
            if b.nom == "cou":
                self.note_boite(COU, b)
                self.boite(b, zero=HI(COU), dr=self.dr(b))
                self.decalques(b, COU, None, [AVANT, ARRIERE, DROITE, GAUCHE], taille=2.2)
                lo, hi = self.bornes(b)
                fb = self.fausse("torse", (-.875, lo[1], -.6), (.875, lo[1] + 12., .9), self.C["colonne"], COTES, piv=b.piv, r=b.r)
                self.boite(fb, COTES, (-.875, lo[1], -.6, .875, hi[1], .9), un=HI(COU), zero=LO(COU))
            else:                                                       # ce qui est posé sur le torse ou vu par ses trous part avec son morceau
                lo, hi = self.bornes(b)
                self.boite(b, sauf=LO(num(float(np.clip((lo[0] + hi[0]) / 2, -3.9, 3.9)), float(np.clip((lo[1] + hi[1]) / 2, -11.5, .3)), 0)), dr=self.dr(b))
        if not any(b.nom == "cou" for b in L):                          # pas de cou dessiné : la tête est posée sur les épaules ; on garde sa place pour les balles
            self.boites.append([COU, 1, -1.4, -12.6, -1.5, 1.4, -11.6, 1.3])
        # tête entière partie : le cou finit en moignon
        cou = next((b for b in L if b.nom == "cou"), None)
        ref = cou if cou is not None else self.fausse("torse", (-1.4, -13., -1.5), (1.4, -11.6, 1.3), None)
        self.moignon("torse", self.bornes(ref)[0][1] + .3, ref, 1, sens=-1, unP=SANS_TETE)

    def marques_gilet(self, b, C):
        rg = np.random.default_rng(11)
        for m, sub in C:
            i = m - POITRINE
            if i > 3:
                continue
            for n in range(2):
                self.decalque(b, AVANT, sub, self.C["impact"][(i + n) % 3], 1.4, rg, unP=G_LO(i), zeroP=G_HI(i))
            self.decalque(b, AVANT, sub, self.C["perce"][i % 2], 3.2, rg, unP=G_HI(i) | G_LO(i), zero=HI(m))

    # ---- bras et jambes
    def membre(self, c, cote, par_os, genre):
        if genre == "bras":
            base, os1, os2, nom1, nom2, coupe1, coupe2 = EPAULE + 4 * c, "bras" + cote, "avbras" + cote, "bras", "avbras", Y_EPAULE, None
            bouts = [b for o in MAINS for b in par_os.get(o + cote, ())]
        else:
            base, os1, os2, nom1, nom2, coupe1, coupe2 = CUISSE + 4 * c, "cuisse" + cote, "tibia" + cote, "cuisse", "tibia", Y_GENOU_C, Y_GENOU_T
            bouts = list(par_os.get("pied" + cote, ()))
        m0, m1, m2, m3 = base, base + 1, base + 2, base + 3
        L1, L2 = par_os.get(os1, []), par_os.get(os2, [])
        b1 = next((b for b in L1 if b.nom == nom1), None)
        b2 = next((b for b in L2 if b.nom == nom2), None)
        nu2 = [b for b in L2 if b.nom in ("gaine", "os")] if b2 is None else []
        # ---- premier os (épaule + bras, ou cuisse + genou)
        if b1 is None:
            self.initial[m0] = 3
        else:
            C1 = self.cellules(b1, {1: [coupe1]}, lambda x, y, z: m0 if y < coupe1 else m1)
            self.segment(b1, C1)
        for b in L1:
            if b is b1:
                continue
            lo, hi = self.bornes(b)
            self.boite(b, sauf=LO(m0 if (lo[1] + hi[1]) / 2 < coupe1 else m1), dr=self.dr(b))
        # ---- deuxième os (avant-bras, ou genou + tibia)
        seg2 = m2
        if b2 is not None:
            if coupe2 is None:
                C2 = [(m2, None)]
            else:
                C2 = self.cellules(b2, {1: [coupe2]}, lambda x, y, z: m1 if y < coupe2 else m2)
            self.segment(b2, C2)
        elif nu2:                                                       # déjà à l'os dans la maquette
            self.initial[m2] = 2
            for b in nu2:
                self.boite(b, sauf=LO(m2), dr=self.dr(b))
            self.note_boite(m2, max(nu2, key=lambda b: b.b[3]))
        else:
            self.initial[m2] = 3
        for b in L2:
            if b is b2 or b in nu2:
                continue
            lo, hi = self.bornes(b)
            self.boite(b, sauf=LO(m1 if coupe2 is not None and (lo[1] + hi[1]) / 2 < coupe2 else m2), dr=self.dr(b))
        # ---- main ou pied
        if not bouts or self.initial[m2] == 3:
            self.initial[m3] = 3
            bouts = []
        gros = max(bouts, key=lambda b: b.b[3] * b.b[4] * b.b[5], default=None)
        for b in bouts:
            if genre == "bras":
                if b.nom == "paume":
                    self.boite(b, sauf=LO(m3), dr=self.dr(b))
                    self.decalques(b, m3, None, [AVANT, ARRIERE], taille=1.8, cond=dict(un=LO(m3), zero=HI(m3)))
                    self.decalques(b, m3, None, [AVANT, ARRIERE], taille=2.4, cond=dict(un=HI(m3), zero=LO(m3)))
                else:
                    self.boite(b, zero=HI(m3), dr=self.dr(b))
            else:
                self.boite(b, zero=HI(m3), dr=self.dr(b))
                if b is gros:
                    self.decalques(b, m3, None, [DESSUS, DROITE if c == 0 else GAUCHE, AVANT], taille=2.2)
                    self.boite(b, COTES | DESSUS, None, self.C["vif"], un=HI(m3), zero=LO(m3))
        if gros is not None:
            lo = np.min([self.bornes(b)[0] for b in bouts], 0)
            hi = np.max([self.bornes(b)[1] for b in bouts], 0)
            if genre == "bras":                                         # toute la main, doigts compris, dans le repère de l'avant-bras
                pts = []
                for b in bouts:
                    i, R, o = self.vers(b.os)
                    l_, h_ = self.bornes(b)
                    pts += [R @ np.array([x, y, z]) + o for x in (l_[0], h_[0]) for y in (l_[1], h_[1]) for z in (l_[2], h_[2])]
                pts = np.array(pts)
                self.boites.append([m3, self.vers(gros.os)[0]] + [round(float(v), 3) for v in (*pts.min(0), *pts.max(0))])
            else:
                self.note_boite(m3, gros)
        # ---- jonctions : chair coupée quand un seul des deux est à l'os, moignon quand le bas est parti
        J = []
        if b1 is not None:
            J.append((m0, m1, os1, coupe1, b1))
            if self.initial[m2] != 3:
                if genre == "bras":
                    J.append((m1, m2, os1, self.bornes(b1)[1][1], b1))
                elif b2 is not None:
                    J.append((m1, m2, os2, coupe2, b2))
        ref2 = b2 if b2 is not None else (max(nu2, key=lambda b: b.b[3]) if nu2 else None)
        if ref2 is not None and self.initial[m3] != 3:
            J.append((m2, m3, os2, self.bornes(ref2)[1][1], ref2))
        for n, (X, Y, os_, y, b) in enumerate(J):
            if self.initial[X] == 0 and self.initial[Y] == 0:
                self.bouchon(os_, y, b, self.C["coupe"][n % 2], un=HI(Y), zero=LO(Y) | HI(X))
                self.bouchon(os_, y, b, self.C["coupe"][n % 2], un=HI(X), zero=LO(X) | HI(Y))
            for s in range(2):
                self.moignon(os_, y, b, s, un=PARTI(Y), sauf=LO(X), styles=0b0101 << s)
        # ---- racine : membre entier arraché
        if b1 is not None:
            lo, hi = self.bornes(b1)
            if genre == "bras":
                tr = next((b for b in self.B if b.os == "torse" and b.nom == "torse"), None)
                if tr is not None:
                    tl, th = self.bornes(tr)
                    x = th[0] + .05 if c else tl[0] - .05
                    py = OS[os1][1][1]
                    self.plan("torse", (x, py - 1.6, -1.75), (0, 0, 3.5), (0, 3.4, 0), (1 if c else -1, 0, 0), self.C["coupe"][c], piv=tr.piv, r=tr.r, un=PARTI(m0))
            else:
                ba = next((b for b in self.B if b.os == "bassin"), None)
                if ba is not None:
                    bl, bh = self.bornes(ba)
                    px = OS[os1][1][0]
                    self.plan("bassin", (px - 1.9, bh[1] + .03, 1.9), (3.8, 0, 0), (0, 0, -3.8), (0, 1, 0), self.C["coupe"][c], piv=ba.piv, r=ba.r, un=PARTI(m0))

    def segment(self, b, C):
        """Boîte principale d'un membre, en un ou deux morceaux : entière, creusée (décalque), à l'os (os et gaine de chair), ou partie (plus rien)."""
        d = self.dr(b)
        hi_tous = sum(HI(m) for m, _ in C)
        self.boite(b, zero=hi_tous, dr=d)
        lo, hi = self.bornes(b)
        for n, (m, sub) in enumerate(C):
            self.note_boite(m, b, sub)
            if len(C) > 1:
                self.boite(b, None, sub, zero=HI(m), abime=hi_tous, dr=d)
            s = sub if sub is not None else (*lo, *hi)
            self.decalques(b, m, sub, [AVANT, DROITE, GAUCHE, ARRIERE], taille=2.6)
            for v in range(2):
                st = 0b0101 << v
                ga = self.fausse(b.os, s[:3], s[3:], self.C["gaine"][v], COTES, piv=b.piv, r=b.r)
                self.boite(ga, un=HI(m), zero=LO(m), styles=st)
                cx, cz, l = (s[0] + s[3]) / 2, (s[2] + s[5]) / 2, (s[3] - s[0]) * .36
                o = self.fausse(b.os, (cx - l / 2, s[1], cz - l * .4), (cx + l / 2, s[4], cz + l * .4), self.C["os"][v], COTES, piv=b.piv, r=b.r)
                self.boite(o, un=HI(m), zero=LO(m), styles=st)
