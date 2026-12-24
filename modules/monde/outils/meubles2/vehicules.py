"""Grands véhicules abandonnés des routes : camion militaire bâché, semi-remorque couchée. Aucune marque, aucune armée réelle.

Repère : celui des meubles ; l'avant du véhicule est le côté montré. Dans ce fichier, « d » est la distance depuis l'avant (z = 16 - d).
Un véhicule est porté par plusieurs cases (« porteuses ») : chaque morceau reste à un bloc de la sienne, sinon il disparaîtrait au bord
de l'écran. Les faces longues sont coupées aux limites de ces morceaux."""
import math

import numpy as np

from dessin import POUSSIERE, ROUILLE, Dessin, soleil
from planches import (BOIS_PEINT, CARTON, CHENE, CHROME, GALVA, NOIR, P, PAPIER, PIN, SKAI, TISSU, TOLE, TOLE_USEE, Planche, Troue, photo, salir, xy)

LISTE = []


def meuble(*a, **k):
    def d(f):
        LISTE.append((f, a, k))
        return f
    return d


vehicules = Planche("vehicules", 1024, 640)


def panneau(nom, L, H, dens, f, S=3, troue=False):
    """Image d'un panneau de L x H points de modèle ; f(dessin, graine) dessine dedans."""
    g = sum(map(ord, nom)) % 900 + 7

    def peintre(h, w):
        return f(h, w, L, H, g)
    return vehicules(nom, int(round(L * dens)), int(round(H * dens)), Troue(lambda h, w: _deux(peintre(h, w))) if troue else peintre, dens, fit=True, S=S)


def _deux(r):
    return r if isinstance(r, tuple) else (r, np.ones(r.shape[:2], np.float32))


# ==================================================================== roues
def _bande(h, w, L, H, g):
    """Pneu tout-terrain : pavés en chevrons, boue sèche dans les creux ; u = tour (se raccorde), v = largeur."""
    D = Dessin(h, w, L, H, (0.080, 0.080, 0.083))
    c = np.abs(D.y - H / 2)
    s = (D.x + c * 0.75) % (L / 4) - L / 8
    D.bosse(np.maximum(np.abs(s) - L / 13, 0.35 - c), 0.55, 0.16)
    s = (D.x + L / 8 + c * 0.75) % (L / 4) - L / 8
    D.z -= 0.18 * P.lisse(0.3, 0.0, np.abs(c - H * 0.30))
    b = P.lisse(0.15, -0.2, D.z - 0.12) * (0.35 + 0.5 * P.bruit(h, w, w / 3, g, 3))
    D.eclairer(0.9, 0.9)
    D.a = P.meler(D.a, np.asarray(POUSSIERE, np.float32) * 0.62, b * 0.75)
    return D.a


def _flanc(jante, trous=8, creve=0.0):
    def f(h, w, L, H, g):
        """Côté d'une roue : gomme, jante emboutie, écrous, moyeu."""
        D = Dessin(h, w, L, H, (0.088, 0.088, 0.090))
        x, y, R = D.x - L / 2, D.y - H / 2, L / 2
        r, t = np.hypot(x, y) / R, np.arctan2(y, x)
        D.z += 0.30 * P.lisse(0.035, 0.0, np.abs(r - 0.93)) + 0.16 * P.lisse(0.03, 0.0, np.abs(r - 0.77)) + 0.5 * P.lisse(1.0, 0.84, r)
        D.z += 0.22 * P.lisse(0.35, 0.10, np.abs((t * 24 / 2 / math.pi) % 1 - 0.5)) * P.lisse(0.93, 0.97, r)
        tole = soleil(h, w, jante, g, 0.30)
        D.a = P.meler(D.a, tole, D.couv((r - 0.62) * R))
        D.z = np.where(r < 0.62, 0.10 + 0.60 * P.lisse(0.52, 0.61, r) - 0.62 * P.lisse(0.54, 0.40, r) + 0.70 * P.lisse(0.30, 0.17, r), D.z)
        q = (t * trous / 2 / math.pi) % 1 - 0.5
        n = np.hypot((r - 0.44) * R, q * 2 * math.pi / trous * 0.44 * R)
        D.a = P.meler(D.a, (0.018, 0.018, 0.02), D.couv(n - 0.085 * R))
        q = (t * 8 / 2 / math.pi + 0.5) % 1 - 0.5
        D.z += 0.30 * P.lisse(0.055 * R, 0.02 * R, np.hypot((r - 0.285) * R, q * 2 * math.pi / 8 * 0.285 * R))
        D.a = P.meler(D.a, (0.10, 0.10, 0.10), D.couv(np.abs(r - 0.625) * R - 0.12) * 0.8)
        D.eclairer(0.75, 0.9)
        m = P.lisse(0.52, 0.62, P.bruit(h, w, w / 6, g + 3, 5)) * (r < 0.62)
        D.a = P.meler(D.a, np.asarray(ROUILLE, np.float32) * 1.05, m * 0.62)
        D.a = P.meler(D.a, np.asarray(POUSSIERE, np.float32) * 0.80, (P.lisse(0.30, 0.95, P.bruit(h, w, w / 3, g + 4, 4) + 0.25 * (r > 0.62)) * 0.55))
        return D.a
    return f


BANDE = panneau("bande", 12, 6, 4, _bande)
FLANC_KAKI = panneau("flanc_kaki", 17, 17, 4, _flanc((0.262, 0.270, 0.180)))


def roue(m, cx, cy, cz, r, l, s, flanc, n=12, braque=0.0, teinte=None, bande=BANDE, dedans=NOIR, plan=0.12, face=False):
    """Roue d'axe x : s = 1 si son côté extérieur regarde vers +x. Le bas du pneu s'écrase sur le sol (y = plan) quand cy < r. face : la bande de roulement se
    voit aussi à l'horizon (tracteur : rien ne la cache)."""
    couche = plan < 0                                                # véhicule sur le flanc : on voit le dessous, donc la bande de roulement
    if m.niveau:
        n = 6 if m.niveau == 1 or not couche else 4
    with m.t(cx, 0, cz, ry=braque):
        pts = []
        for i in range(n):
            t = 2 * math.pi * (i + 0.5) / n
            y, z = cy + r * math.sin(t), r * math.cos(t)
            if y < plan:
                z += math.copysign((plan - y) * 0.45, z)
                y = plan
            pts.append((y, z))
        x1, x0 = s * l / 2, -s * l / 2
        for i in range(n) if m.niveau < 2 or couche else ():
            (ya, za), (yb, zb) = pts[i], pts[(i + 1) % n]
            q, u = [(x1, ya, za), (x0, ya, za), (x0, yb, zb), (x1, yb, zb)], i % 4
            uv = [bande.abs(u / 4, 0), bande.abs(u / 4, 1), bande.abs((u + 1) / 4, 1), bande.abs((u + 1) / 4, 0)]
            if s > 0:
                q, uv = [q[1], q[0], q[3], q[2]], [uv[1], uv[0], uv[3], uv[2]]
            m.q(q, bande, teinte, uv=uv)
        if m.niveau == 2 and face:
            for k in (1, -1):
                m.q([(-k * l / 2, plan, k * r * 0.80), (k * l / 2, plan, k * r * 0.80), (k * l / 2, cy + r * 0.80, k * r * 0.80), (-k * l / 2, cy + r * 0.80, k * r * 0.80)], bande, teinte, garde=True)
        uvd = lambda p: flanc.abs(0.5 + p[1] / 2 / r * 0.985, 0.5 - (p[0] - cy) / 2 / r * 0.985)
        for x, sens, img in ((x1, s, flanc), (x0, -s, dedans)):
            if m.niveau and (img is dedans or m.niveau == 2 and couche):
                if m.niveau == 1:                                    # face cachée : un carré sombre
                    y0, y1, z0 = plan, cy + r * 0.8, r * 0.75
                    q = [(x, max(y0, cy - r * 0.8), z0), (x, max(y0, cy - r * 0.8), -z0), (x, y1, -z0), (x, y1, z0)]
                    m.q(q if sens > 0 else [q[1], q[0], q[3], q[2]], NOIR)
                continue
            i, j = 0, n - 1
            while img and j - i >= 2:
                k = [pts[i], pts[i + 1], pts[j - 1], pts[j]] if j - i >= 3 else [pts[i], pts[i + 1], pts[j], pts[j]]
                if sens > 0:
                    k = [k[1], k[0], k[3], k[2]] if j - i >= 3 else [k[1], k[0], k[2], k[2]]
                m.q([(x, y, z) for y, z in k], img, teinte, uv=[uvd(p) for p in k] if img is flanc else None)
                i, j = i + 1, j - 1


# ==================================================================== camion militaire : images
KAKI = (0.335, 0.338, 0.226)
KAKI_T = (0.412, 0.416, 0.279)                                       # teinte pour les tôles neutres
TOILE = (0.375, 0.365, 0.250)
Z = lambda d: 16.0 - d


def _porte(casse):
    def f(h, w, L, H, g):
        """Côté de la cabine : d de 27 à 48, y de 13,5 à 42 (repère local 0..21, 0..28,5)."""
        D = Dessin(h, w, L, H, soleil(h, w, KAKI, g))
        porte = D.rect(2.6, 1.2, 17.4, 27.2, 1.0)
        vitre = D.poly((4.9, 17.3), (15.6, 17.3), (15.6, 25.7), (6.6, 25.7))
        D.joint(porte, 0.24, 0.40)
        D.bosse(D.rect(4.6, 3.6, 15.4, 12.0, 0.8), -0.30, 0.45)
        D.bosse(D.rect(5.6, 4.6, 14.4, 11.0, 0.5), 0.26, 0.40)
        D.bosse(vitre - 0.55, 0.22, 0.25)
        D.bosse(vitre - 0.12, -0.45, 0.18)
        for y in (4.2, 14.0):
            D.bosse(D.rect(1.9, y, 3.5, y + 2.4, 0.3), 0.42, 0.22)
        D.bosse(D.rect(13.2, 13.9, 16.4, 15.4, 0.6), -0.40, 0.25)
        D.bosse(D.rect(13.5, 14.35, 16.0, 14.95, 0.25), 0.55, 0.18)
        D.joint(np.maximum(np.abs(D.x - 19.0) - 0.02, 0), 0.20, 0.25)
        for y in (2.0, 7.0, 12.0, 17.0, 22.0, 26.5):
            D.rivet(20.1, y)
        D.eclairer()
        D.user(g, 0.45, 0.6, 0.85)
        c = np.zeros((h, w), np.float32)
        c = P.texte(c, "31", w * (0.525 if casse else 0.475), h * (1 - 7.8 / H), D.k * 3.1)
        c = c[:, ::-1] if casse else c                               # cette porte est montrée en miroir
        D.a = P.meler(D.a, (0.66, 0.65, 0.56), P.flouter(c, 1.0) * 0.62 * P.lisse(0.30, 0.55, P.bruit(h, w, D.k * 2.2, g + 30, 4)))
        D.rayer(g + 2, 12, 0.10)
        if casse:
            D.eclats(vitre, g + 9, 0.9)
        else:
            D.verre(vitre, g + 9)
            D.fissures(vitre, 11.3, 22.6, g + 4, 13, 6.5)
        if not casse:
            D.impact(8.2, 14.6, 5)
            D.impact(17.9, 9.2, 6)
        else:
            D.impact(9.7, 8.3, 7)
            D.impact(12.6, 9.6, 8, 0.36)
            D.impact(6.2, 13.1, 9)
        return D.rendu()
    return f


def _pare_brise(h, w, L, H, g):
    """Pare-brise en deux glaces : à gauche brisé, à droite étoilé par deux balles ; balais d'essuie-glace."""
    D = Dessin(h, w, L, H, soleil(h, w, KAKI, g))
    a, b = D.rect(1.5, 1.3, L / 2 - 0.8, H - 1.2, 0.9), D.rect(L / 2 + 0.8, 1.3, L - 1.5, H - 1.2, 0.9)
    D.bosse(np.minimum(a, b) - 0.45, 0.2, 0.2)
    D.bosse(np.minimum(a, b), -0.5, 0.18)
    D.eclairer()
    D.user(g, 0.5, 0.3, 0.3)
    D.verre(b, g + 5)
    D.fissures(b, L / 2 + 6.0, H * 0.60, g + 1, 13, 7.5)
    D.fissures(b, L / 2 + 13.4, H * 0.42, g + 2, 11, 5.5, 0.40)
    D.eclats(a, g + 3, 1.0)
    for x0, x1 in ((4.0, 11.0), (L / 2 + 5, L / 2 + 12)):
        D.peindre(D.seg(x0, 0.9, x1, 5.2) - 0.16, (0.04, 0.04, 0.045))
    return D.rendu()


def _calandre(h, w, L, H, g):
    """Avant du capot : fentes verticales embouties, trou de manivelle."""
    D = Dessin(h, w, L, H, soleil(h, w, KAKI, g))
    n = 9
    for i in range(n):
        x = 3.0 + i * (L - 6.0) / (n - 1)
        d = D.rect(x - 0.62, 4.0, x + 0.62, H - 2.3, 0.6)
        D.bosse(d - 0.30, 0.22, 0.22)
        D.bosse(d, -0.60, 0.16)
    D.bosse(D.rect(1.0, 0.8, L - 1.0, 2.8, 0.4), 0.25, 0.25)
    D.rivet(2.2, 1.8, 0.3)
    D.rivet(L - 2.2, 1.8, 0.3)
    D.eclairer(0.6, 0.9)
    D.user(g, 0.55, 0.5, 0.7)
    for i in range(n):
        x = 3.0 + i * (L - 6.0) / (n - 1)
        D.peindre(D.rect(x - 0.45, 4.3, x + 0.45, H - 2.6, 0.45), (0.022, 0.022, 0.024), 0.92)
    D.peindre(D.rond(L / 2, 1.8, 0.62), (0.02, 0.02, 0.022))
    D.impact(L * 0.30, H * 0.62, 3)
    D.impact(L * 0.71, H * 0.44, 4, 0.36)
    return D.rendu()


def _pare_chocs(h, w, L, H, g):
    """Pare-chocs : poutre d'acier cabossée, boulons, manilles, numéro presque effacé."""
    D = Dessin(h, w, L, H, soleil(h, w, KAKI, g))
    D.bosse(D.rect(0.3, 0.3, L - 0.3, H - 0.3, 0.3), 0.25, 0.3)
    for x in (2.0, L * 0.30, L * 0.70, L - 2.0):
        for y in (1.3, H - 1.3):
            D.rivet(x, y, 0.34)
    D.z += (P.bruit(h, w, D.k * 6, g, 3) - 0.5) * 1.1
    D.eclairer()
    D.user(g, 0.62, 0.3, 0.4, 0.6)
    for x in (L * 0.24, L * 0.76):
        D.peindre(D.rect(x - 1.3, 0.9, x + 1.3, H - 0.9, 0.5), (0.045, 0.045, 0.045))
        D.trait(D.rond(x, H * 0.44, 0.85), 0.42, (0.33, 0.31, 0.28))
    c = np.zeros((h, w), np.float32)
    c = P.texte(c, "31 - 07", w * 0.5, h * 0.5, D.k * 2.1)
    D.a = P.meler(D.a, (0.66, 0.65, 0.56), P.flouter(c, 0.8) * 0.55 * P.lisse(0.32, 0.55, P.bruit(h, w, D.k * 2.2, g + 30, 4)))
    return D.rendu()


def _capot_cote(h, w, L, H, g):
    """Joue du capot : ouïes d'aération, attache."""
    D = Dessin(h, w, L, H, soleil(h, w, KAKI, g))
    for i in range(7):
        x = 4.0 + i * 2.05
        D.z += 0.55 * P.lisse(0.95, 0.0, D.x - x) * (D.x > x) * D.couv(D.rect(x, 3.0, x + 1.2, H - 2.6, 0.2))
    D.joint(D.y - (H - 0.9), 0.20, 0.30)
    D.bosse(D.rect(18.6, H - 3.0, 19.9, H - 0.2, 0.3), 0.5, 0.2)
    D.eclairer(0.65, 0.9)
    D.user(g, 0.5, 0.6, 0.5)
    for i in range(7):
        x = 4.0 + i * 2.05
        D.peindre(D.rect(x - 0.22, 3.2, x + 0.05, H - 2.8, 0.1), (0.03, 0.03, 0.03), 0.8)
    D.rayer(g, 6)
    return D.rendu()


def _capot(h, w, L, H, g):
    """Dessus du capot, vu de haut (avant en bas) : charnière au milieu, nervures, peinture brûlée par le soleil."""
    D = Dessin(h, w, L, H, soleil(h, w, KAKI, g, 0.55))
    D.bosse(np.abs(D.x - L / 2) - 0.45, 0.30, 0.25)
    for x in (L * 0.20, L * 0.80):
        D.bosse(D.rect(x - 1.0, 2.0, x + 1.0, H - 2.0, 0.9), 0.25, 0.5)
    D.joint(D.y - (H - 1.2), 0.22, 0.35)
    D.joint(D.y - 1.0, 0.18, 0.25)
    D.eclairer()
    D.user(g, 0.75, 0.35, 0.0)
    D.a = P.meler(D.a, np.asarray(POUSSIERE, np.float32), P.lisse(0.45, 0.95, P.bruit(h, w, w / 2.5, g + 9, 4)) * 0.35)
    D.rayer(g, 8)
    return D.rendu()


def _toile(dechiree):
    def f(h, w, L, H, g):
        """Côté de la bâche, déroulé : plis entre les arceaux, ourlet, œillets et corde de lacage, une pièce cousue."""
        a = P.plat(h, w, TOILE)
        trame = 0.5 + 0.25 * np.sin(np.arange(w) * 2 * math.pi / 3.0)[None, :] + 0.25 * np.sin(np.arange(h) * 2 * math.pi / 3.0)[:, None]
        a = a * (0.955 + 0.09 * trame)[..., None]
        D = Dessin(h, w, L, H, a)
        D.a = P.meler(D.a, np.asarray(TOILE, np.float32) * 0.6 + 0.20, P.lisse(0.30, 0.95, P.bruit(h, w, w / 5, g, 4) * 0.55 + 0.55 * D.y / H) * 0.60)
        n = 4
        for i in range(n + 1):                                       # arceaux
            D.z += 0.95 * np.exp(-((D.x - i * L / n) / 0.75) ** 2)
        r = np.random.default_rng(g)
        for i in range(n):                                           # plis de tension, en éventail depuis les œillets
            for q in range(6):
                x = (i + (q + 0.5) / 6 + r.normal() * 0.03) * L / n
                b = x + r.normal() * 1.7
                d = self_dist(D, x, 1.0, b, H * (0.45 + 0.5 * r.random()))
                D.z += (0.42 + 0.3 * r.random()) * np.exp(-(d / 0.55) ** 2) * np.clip(1.15 - D.y / H, 0, 1)
        D.z += (P.bruit(h, w, D.k * 4, g + 4, 3, 0.6, 2.2) - 0.5) * 1.5
        D.bosse(D.y - 1.7, 0.30, 0.20)
        D.joint(D.y - (H - 7.3), 0.20, 0.25)
        px, py = (L * 0.16, H * 0.36) if dechiree else (L * 0.83, H * 0.42)
        D.bosse(D.rect(px - 2.6, py - 2.2, px + 2.6, py + 2.2, 0.3), 0.22, 0.2)
        D.eclairer(0.50, 0.60)
        t = np.minimum(np.abs(np.abs(D.x - px) - 2.3), np.abs(np.abs(D.y - py) - 1.9))
        D.a = P.meler(D.a, (0.62, 0.60, 0.46), D.couv(np.maximum(t - 0.06, D.rect(px - 2.4, py - 2.0, px + 2.4, py + 2.0))) * (((D.x + D.y) * 1.6) % 1 > 0.45) * 0.8)
        # œillets et corde
        for i in range(13):
            x = (i + 0.5) * L / 13
            D.peindre(D.rond(x, 0.85, 0.36), (0.50, 0.48, 0.42))
            D.peindre(D.rond(x, 0.85, 0.19), (0.03, 0.03, 0.03))
        # crasse : bas terreux, coulures sombres sous les arceaux
        c = P.lisse(0.55, 0.95, P.bruit(h, w, D.k * 2.0, g + 6, 3, 0.35, 5.0)) * 0.42
        D.a = P.meler(D.a, (0.17, 0.16, 0.11), c)
        D.a = P.meler(D.a, np.asarray(POUSSIERE, np.float32) * 0.72, P.lisse(0.34, 0.0, D.y / H + (P.bruit(h, w, D.k * 5, g + 8, 4) - 0.5) * 0.35) * 0.62)
        if dechiree:                                                 # grande déchirure en L, bords effilochés
            q = (P.bruit(h, w, D.k * 0.9, g + 13, 3) - 0.5) * 1.1
            d = D.poly((L * 0.545, H * 0.30), (L * 0.715, H * 0.22), (L * 0.70, H * 0.60), (L * 0.555, H * 0.66)) + q
            D.a = P.meler(D.a, (0.56, 0.54, 0.41), D.couv(np.abs(d - 0.12) - 0.16) * 0.7)
            D.trou(d)
            d = D.seg(L * 0.33, H * 0.52, L * 0.36, H * 0.16) - 0.28 + q * 0.35
            D.trou(d)
        for k, (x, y) in enumerate(((0.07, 0.55), (0.44, 0.71), (0.80, 0.62), (0.91, 0.30)) if dechiree else ((0.23, 0.60), (0.57, 0.48), (0.62, 0.30))):
            D.trou(D.rond(L * x, H * y, 0.30))
            D.trait(D.rond(L * x, H * y, 0.40), 0.16, (0.17, 0.155, 0.11), 0.7)
        return D.rendu()
    return f


def self_dist(D, x0, y0, x1, y1):
    return D.seg(x0, y0, x1, y1)


def _toit(h, w, L, H, g):
    """Dessus de la bâche : creux d'eau entre les arceaux, feuilles et poussière déposées."""
    a = P.plat(h, w, np.asarray(TOILE) * 0.72 + 0.115)
    trame = 0.5 + 0.25 * np.sin(np.arange(w) * 2 * math.pi / 3.0)[None, :] + 0.25 * np.sin(np.arange(h) * 2 * math.pi / 3.0)[:, None]
    D = Dessin(h, w, L, H, a * (0.955 + 0.09 * trame)[..., None])
    for i in range(5):
        D.z += 1.0 * np.exp(-((D.x - i * L / 4) / 0.8) ** 2)
    D.z += (P.bruit(h, w, D.k * 5, g, 3, 0.6, 1.8) - 0.5) * 1.8
    D.eclairer(0.45, 0.55)
    c = np.abs((D.x / L * 4) % 1 - 0.5)
    e = P.lisse(0.42, 0.06, c + (P.bruit(h, w, D.k * 5, g + 1, 4) - 0.5) * 0.5) * P.lisse(0.0, 0.5, D.y / H)
    D.a = P.meler(D.a, (0.205, 0.185, 0.125), e * 0.55)
    D.a = P.meler(D.a, (0.235, 0.225, 0.115), P.lisse(0.66, 0.78, P.bruit(h, w, D.k * 1.1, g + 2, 3)) * e * 0.85)
    return D.rendu()


def _ridelle(h, w, L, H, g):
    """Côté de la benne : tôle nervurée, crochets, cataphotes."""
    D = Dessin(h, w, L, H, soleil(h, w, KAKI, g))
    n = max(1, int(round(L / 9.5)))
    for i in range(n):
        x0, x1 = i * L / n + 0.9, (i + 1) * L / n - 0.9
        D.bosse(D.rect(x0, 2.2, x1, H - 2.4, 0.5), -0.34, 0.35)
        D.bosse(D.rect(x0 + 1.2, 3.2, x1 - 1.2, H - 3.4, 0.4), 0.26, 0.35)
    D.bosse(np.abs(D.y - (H - 0.8)) - 0.7, 0.32, 0.2)
    D.bosse(np.abs(D.y - 0.8) - 0.7, 0.32, 0.2)
    for i in range(int(L / 4.4)):
        D.rivet(2.2 + i * 4.4, H - 0.85)
    D.eclairer()
    D.user(g, 0.62, 0.7, 0.75)
    for x in (1.0, L - 1.0):
        D.peindre(D.rond(x if L > 50 else x + (1.6 if x < 5 else -1.6), 1.0, 0.62), (0.34, 0.10, 0.045))
        D.trait(D.rond(x if L > 50 else x + (1.6 if x < 5 else -1.6), 1.0, 0.70), 0.16, (0.12, 0.12, 0.11))
    D.rayer(g, 14)
    D.impact(L * 0.37, H * 0.52, 11)
    if L > 50:
        D.impact(L * 0.41, H * 0.66, 12, 0.34)
        D.impact(L * 0.78, H * 0.40, 13)
    return D.rendu()


def _phare(allume):
    def f(h, w, L, H, g):
        """Optique ronde : verre strié, ampoule éteinte ; ou optique brisée."""
        D = Dessin(h, w, L, H, (0.16, 0.165, 0.13))
        r = np.hypot(D.x - L / 2, D.y - H / 2) / (L / 2)
        c = np.clip(0.42 + 0.30 * np.cos(D.x * 2 * math.pi / (L / 7)) * 0.35 + 0.35 * (D.y / H - 0.35), 0, 1)[..., None] * np.asarray((0.86, 0.88, 0.82), np.float32)
        if not allume:
            c = np.asarray((0.10, 0.10, 0.10), np.float32) * (0.6 + 0.9 * P.bruit(h, w, w / 4, g, 3))[..., None]
        D.a = P.meler(D.a, c, D.couv((r - 0.80) * L / 2))
        D.trait((r - 0.84) * L / 2, L * 0.045, (0.42, 0.42, 0.38))
        D.peindre((r - 0.17) * L / 2, (0.62, 0.60, 0.50) if allume else (0.30, 0.29, 0.26))
        if not allume:
            t = np.arctan2(D.y - H / 2, D.x - L / 2)
            e = 0.62 + 0.16 * np.sin(t * 5 + 1) + 0.10 * np.sin(t * 11)
            D.a = P.meler(D.a, (0.52, 0.55, 0.52), D.couv(np.maximum(e - r, r - 0.80) * L / 2) * 0.85)
        return D.a
    return f


def _volant(h, w, L, H, g):
    D = Dessin(h, w, L, H, (0.06, 0.06, 0.062))
    d = np.abs(D.rond(L / 2, H / 2, L / 2 - 0.55)) - 0.42
    for t in (90, 210, 330):
        a = math.radians(t)
        d = np.minimum(d, D.seg(L / 2, H / 2, L / 2 + (L / 2 - 0.6) * math.cos(a), H / 2 + (L / 2 - 0.6) * math.sin(a)) - 0.26)
    d = np.minimum(d, D.rond(L / 2, H / 2, 0.95))
    return D.a, D.couv(d)


def _tableau(h, w, L, H, g):
    """Planche de bord : cadrans, interrupteurs, un fil qui pend."""
    D = Dessin(h, w, L, H, soleil(h, w, (0.20, 0.205, 0.145), g))
    D.bosse(D.rect(L * 0.58, 0.6, L * 0.95, H - 0.5, 0.4), 0.25, 0.25)
    D.eclairer()
    for i, (x, r) in enumerate(((0.64, 1.15), (0.75, 1.45), (0.86, 1.15))):
        D.peindre(D.rond(L * x, H * 0.52, r), (0.035, 0.035, 0.04))
        D.trait(D.rond(L * x, H * 0.52, r), 0.18, (0.40, 0.40, 0.36))
        a = 2.4 - i * 0.8
        D.peindre(D.seg(L * x, H * 0.52, L * x + r * 0.75 * math.cos(a), H * 0.52 + r * 0.75 * math.sin(a)) - 0.07, (0.80, 0.78, 0.68))
    for i in range(5):
        D.peindre(D.rond(L * (0.10 + i * 0.055), H * 0.5, 0.42), (0.10, 0.10, 0.10))
        D.peindre(D.rond(L * (0.10 + i * 0.055), H * 0.55, 0.22), (0.50, 0.49, 0.44))
    return D.user(g, 0.4, 0.0, 0.2).a


def _larmee(h, w, L, H, g):
    a = photo("DiamondPlate008D", h, w, 0, 0, 1000)
    a = a / a.mean() * np.asarray((0.30, 0.30, 0.27), np.float32)
    return salir(a, g, 0.35, 0.0, (0.40, 0.33, 0.22))


PORTE_FENDUE = panneau("porte_fendue", 21, 28.5, 4, _porte(False), troue=True)
PORTE_CASSEE = panneau("porte_cassee", 21, 28.5, 4, _porte(True), troue=True)
PARE_BRISE = panneau("pare_brise_kaki", 38, 13, 4, _pare_brise, troue=True)
for _i in (PORTE_FENDUE, PORTE_CASSEE, PARE_BRISE):
    _i.ajour = True
CALANDRE = panneau("calandre", 25, 14.5, 4, _calandre)
PARE_CHOCS = panneau("pare_chocs", 42, 4.6, 4, _pare_chocs)
CAPOT_COTE = panneau("capot_cote", 22, 12, 3.5, _capot_cote)
CAPOT = panneau("capot", 23, 22, 3.5, _capot)
TOILE_ENTIERE = panneau("toile_entiere", 57, 21.4, 3, _toile(False), troue=True)
TOILE_DECHIREE = panneau("toile_dechiree", 57, 21.4, 3, _toile(True), troue=True)
TOILE_TOIT = panneau("toile_toit", 57, 15.6, 3, _toit)
RIDELLE = panneau("ridelle", 57, 11, 3, _ridelle)
RIDELLE_AR = panneau("ridelle_ar", 40, 10.5, 3, _ridelle)
PHARE = panneau("phare", 5, 5, 5, _phare(True))
PHARE_CASSE = panneau("phare_casse", 5, 5, 5, _phare(False))
VOLANT = panneau("volant", 7, 7, 5, _volant, troue=True)
TABLEAU = panneau("tableau_bord", 36, 4, 3, _tableau)
LARMEE = panneau("larmee", 10, 10, 4, _larmee)


# ==================================================================== camion militaire : formes
_CAMION = [(3, 0, Z(34), 45, 20.2, Z(4)), (11.5, 20.2, Z(27), 36.5, 28.4, Z(5)), (4, 0, Z(48.5), 44, 43.4, Z(27)), (2.5, 0, Z(109.5), 45.5, 18, Z(48.5)),
           (2.5, 18, Z(109), 4.2, 44, Z(52)), (43.8, 18, Z(109), 45.5, 44, Z(52)), (4.2, 18, Z(54), 43.8, 44, Z(52)), (4, 44, Z(109), 44, 46.2, Z(52))]


@meuble("camion_militaire_abime", 3, 3, 7, rendu="cutout_mipped", son="metal", boites=_CAMION, porteuses=[(1, 1, 1), (1, 1, 4), (1, 1, 5)], centre=(1, 0, 3))
def camion_militaire_abime(m):
    """Camion bâché 6 x 6 abandonné : pneus crevés, pare-brise étoilé, bâche déchirée, ridelle arrière ouverte sur des caisses."""
    m.finition = dict(portee=13.0, dur=0.55, souder=True)
    k = KAKI_T
    # ------------------------------------------------ roues : l'avant gauche et l'arrière droit sont à plat, le camion penche
    for s, cx in ((-1, 6.4), (1, 41.6)):
        roue(m, cx, 8.6 - (1.9 if s > 0 else 0.4), Z(20.5), 8.6, 5.4, s, FLANC_KAKI, n=10, braque=13)
        for d, a in ((73, 0.5 if s > 0 else 1.7), (91, 0.4 if s > 0 else 2.0)):
            roue(m, cx - s * 0.7, 8.6 - a, Z(d), 8.6, 7.0, s, FLANC_KAKI, n=10)
    with m.t(rz=1.1, rx=-0.7, pivot=(24, 9, Z(60))):
        _caisse_camion(m, k)
    m.couper(2, *((Z(48), Z(80)) if not m.niveau else (Z(48),)))


def _caisse_camion(m, k):
    ch = (0.20, 0.20, 0.185)
    # ------------------------------------------------ châssis, ponts, pare-chocs
    m.b(14, 11, Z(108), 17.5, 15, Z(3), TOLE, sauf="hdfab", teinte=ch)
    m.b(30.5, 11, Z(108), 34, 15, Z(3), TOLE, sauf="hgfab", teinte=ch)
    for d in (73, 91) if not m.niveau else ():
        m.b(9, 7, Z(d + 2), 39, 10, Z(d - 2), TOLE, sauf="dghb", teinte=ch)
    with m.t(rz=-1.5, pivot=(24, 11, 0)):
        m.b(3, 8.4, Z(3.6), 45, 13, Z(1.4), TOLE_USEE, teinte=k, f=PARE_CHOCS, sauf="" if not m.niveau else "ab")
    # ------------------------------------------------ capot et calandre
    y0, y1, a0, a1 = 27.0, 28.9, Z(5), Z(27.4)
    P5 = lambda y, z: [(11.5, 13, z), (11.5, y - 2.2, z), (13.8, y, z), (34.2, y, z), (36.5, y - 2.2, z), (36.5, 13, z)]
    A, B = P5(y0, a0), P5(y1, a1)
    m.pan([A[0], A[5], A[4], A[1]], CALANDRE, (0, 11.5, 36.5, 1, 13, 27.5))
    m.pan([A[1], A[4], A[3], A[2]], CALANDRE, (0, 11.5, 36.5, 1, 13, 27.5))
    m.pan([A[5], B[5], B[4], A[4]], CAPOT_COTE, (2, Z(5), Z(27.4), 1, 14.8, 26.8))
    m.pan([B[0], A[0], A[1], B[1]], CAPOT_COTE, (2, Z(5), Z(27.4), 1, 14.8, 26.8))
    m.q([A[4], B[4], B[3], A[3]], TOLE, k)
    m.q([B[1], A[1], A[2], B[2]], TOLE, k)
    m.pan([A[2], A[3], B[3], B[2]], CAPOT, (0, 12.5, 35.5, 2, Z(5), Z(27.4)))
    # ------------------------------------------------ ailes : tôles plates pliées ; phares dans leur panier
    for s in (-1, 1):
        X = lambda v: 24 + s * v
        L = [(7.2, 12.0), (10.2, 18.6), (13.4, 20.2), (28.0, 20.2), (34.0, 14.2), (34.6, 9.6)]
        L = L if not m.niveau else [L[0], L[2], L[3], L[5]]
        for (da, ya), (db, yb) in zip(L, L[1:]):
            q = [(X(21.5), ya, Z(da)), (X(21.5), yb, Z(db)), (X(12.4), yb, Z(db)), (X(12.4), ya, Z(da))]
            q = q if s > 0 else [q[1], q[0], q[3], q[2]]
            m.q(q, TOLE_USEE if da in (13.4,) else TOLE, k)
            if da > 27:
                m.q([(x, y - 0.9, z) for x, y, z in (q[1], q[0], q[3], q[2])], TOLE, (0.16, 0.16, 0.13))
            q = [(X(21.5), ya - 0.9, Z(da)), (X(21.5), yb - 0.9, Z(db)), (X(21.5), yb, Z(db)), (X(21.5), ya, Z(da))]
            m.q(q if s > 0 else [q[1], q[0], q[3], q[2]], TOLE, k)
        if not m.niveau:
            with m.t(X(16.4), 22.6, Z(12.6), rx=90):
                m.cyl(0, -1.6, 0, 2.6, 1.6, 8, TOLE, teinte=k, dessus=False, dessous=True)
        c = [(X(16.4) + 2.35 * math.cos(2 * math.pi * (i + 0.5) / 8), 22.6 + 2.35 * math.sin(2 * math.pi * (i + 0.5) / 8), Z(11.15)) for i in range(8)]
        ph = PHARE_CASSE if s > 0 else PHARE
        for a, b, cc, d in ((0, 1, 6, 7), (1, 2, 5, 6), (2, 3, 4, 5)) if not m.niveau else ((0, 3, 4, 7),):
            m.pan([c[d], c[a], c[b], c[cc]], ph, (0, X(16.4) - 2.6, X(16.4) + 2.6, 1, 20.0, 25.2))
        # marchepied et coffre ou réservoir
        m.b(min(X(21), X(14)), 8.2, Z(47), max(X(21), X(14)), 9.4, Z(34.4), TOLE, teinte=k, h=LARMEE, sauf="" if not m.niveau else "abf")
    # ------------------------------------------------ cabine
    F, R = Z(27.2), Z(48)
    for s, img in ((1, PORTE_FENDUE), (-1, PORTE_CASSEE)):
        x = 24 + s * 20
        ax = (2, Z(27), Z(48), 1, 13.5, 42)
        q1 = [(x, 13.5, F), (x, 13.5, R), (x, 30, R), (x, 30, F)]
        q2 = [(x, 30, F), (x, 30, R), (x, 42, R), (x, 42, Z(29.8))]
        xi = 24 + s * 18.9
        for q in (q1, q2):
            m.pan(q if s > 0 else [q[1], q[0], q[3], q[2]], img, ax)
            i = [(xi, y, z) for _, y, z in q]
            m.pan([i[1], i[0], i[3], i[2]] if s > 0 else i, img, ax, teinte=(0.42, 0.42, 0.40), libre=True)
    m.pan([(4.0, 29.4, F), (44, 29.4, F), (43.2, 42, Z(29.8)), (4.8, 42, Z(29.8))], PARE_BRISE, (0, 5, 43, 1, 29.2, 42.2))
    if m.niveau:                                                     # de loin, la cabine est un fond sombre derrière les glaces
        m.q([(5, 29.6, Z(29.4)), (43, 29.6, Z(29.4)), (43, 41.6, Z(31.6)), (5, 41.6, Z(31.6))], NOIR, (1.3, 1.3, 1.2))
        for s in (1, -1):
            q = [(24 + s * 18.6, 30, Z(30)), (24 + s * 18.6, 30, Z(47)), (24 + s * 18.6, 41, Z(47)), (24 + s * 18.6, 41, Z(31))]
            m.q(q if s > 0 else [q[1], q[0], q[3], q[2]], NOIR, (1.3, 1.3, 1.2))
    m.q([(11.5, 26.6, F), (36.5, 26.6, F), (36.5, 29.5, F), (11.5, 29.5, F)], TOLE, k)
    for s in (-1, 1):                                                # auvent de part et d'autre du capot
        a, b = sorted((24 + s * 12.5, 24 + s * 20))
        m.q([(a, 14, F), (b, 14, F), (b, 29.5, F), (a, 29.5, F)], TOLE, k)
    m.coussin(3.6, 41.8, Z(48.6), 44.4, 44.2, Z(28.4), TOLE, r=1.3, teinte=k)
    m.b(4.4, 41.2, Z(28.6), 43.6, 41.9, Z(27.0), TOLE, teinte=k)     # visière
    m.q([(44, 13.5, R), (4, 13.5, R), (4, 42, R), (44, 42, R)], TOLE_USEE, k)
    # intérieur
    m.q([(5, 14, F), (43, 14, F), (43, 14, R), (5, 14, R)], NOIR, libre=True)
    m.q([(5, 14, Z(47.2)), (43, 14, Z(47.2)), (43, 42, Z(47.2)), (5, 42, Z(47.2))], TOLE, (0.17, 0.175, 0.12), libre=True)
    m.q([(4.2, 41.5, Z(48)), (43.8, 41.5, Z(48)), (43.8, 41.5, Z(29.0)), (4.2, 41.5, Z(29.0))], TISSU, (0.20, 0.20, 0.15), libre=True)
    m.b(6.5, 19, Z(46), 41.5, 22.5, Z(37.5), SKAI, sauf="ab", teinte=(0.20, 0.17, 0.115), libre=True)
    with m.t(rx=-8, pivot=(0, 22, Z(46))):
        m.b(6.5, 22.5, Z(46.8), 41.5, 33.5, Z(44.6), SKAI, sauf="ab", teinte=(0.20, 0.17, 0.115), libre=True)
    m.pan([(6, 25.4, Z(31.4)), (42, 25.4, Z(31.4)), (42, 29.4, Z(30.6)), (6, 29.4, Z(30.6))][::-1], TABLEAU, (0, 6, 42, 1, 25.4, 29.4))
    m.q([(6, 29.4, Z(27.4)), (42, 29.4, Z(27.4)), (42, 29.4, Z(30.6)), (6, 29.4, Z(30.6))], NOIR, (1.6, 1.6, 1.5))
    with m.t(33.5, 29.0, Z(34.2), rx=-32):
        m.q([(-3.5, -3.5, 0), (3.5, -3.5, 0), (3.5, 3.5, 0), (-3.5, 3.5, 0)], VOLANT, double=True, libre=True)
    # rétroviseurs : l'un droit, l'autre pend
    m.tube([(44, 31, Z(30)), (46.2, 34, Z(28.6)), (44.1, 38.5, Z(29.4))], 0.22, NOIR, 3)
    m.b(45.3, 31.6, Z(29.0), 47.6, 36.4, Z(28.2), TOLE, teinte=k, f=None, a=CHROME)
    # échappement derrière la cabine
    if m.niveau < 2:
        m.cyl(40.2, 15, Z(50.4), 1.25, 45.4, 6, TOLE_USEE, teinte=(0.34, 0.27, 0.22), dessus=False if m.niveau else NOIR)
    # réservoir d'un côté, coffre à outils de l'autre
    if m.niveau:
        m.b(36.4, 5.4, Z(62), 44.2, 13.8, Z(50.5), TOLE, teinte=k, sauf="ghab")
    else:
        with m.t(40.2, 9.6, Z(50.5), rx=-90):
            m.cyl(0, 0, 0, 4.3, 11.6, 8, TOLE, teinte=k, dessous=True)
    m.b(3.6, 5.2, Z(62), 11.6, 14.6, Z(50.5), TOLE_USEE, teinte=k, sauf="d" if not m.niveau else "dhab")
    # ------------------------------------------------ benne
    a, b = Z(52), Z(109)
    ax = (2, a, b, 1, 17, 28)
    m.pan([(45.5, 17, a), (45.5, 17, b), (45.5, 28, b), (45.5, 28, a)], RIDELLE, ax)
    m.pan([(2.5, 17, b), (2.5, 17, a), (2.5, 28, a), (2.5, 28, b)], RIDELLE, ax)
    m.pan([(44, 18, b), (44, 18, a), (44, 28, a), (44, 28, b)], RIDELLE, ax, teinte=(0.55, 0.55, 0.52))
    m.pan([(4, 18, a), (4, 18, b), (4, 28, b), (4, 28, a)], RIDELLE, ax, teinte=(0.55, 0.55, 0.52))
    m.q([(2.5, 16, a), (45.5, 16, a), (45.5, 28, a), (2.5, 28, a)], TOLE, k)
    m.q([(4, 18, a), (44, 18, a), (44, 18, b), (4, 18, b)], BOIS_PEINT, (0.44, 0.385, 0.30))
    m.q([(2.5, 16, b), (45.5, 16, b), (45.5, 16, a), (2.5, 16, a)], TOLE, ch)
    m.q([(45.5, 16, b), (2.5, 16, b), (2.5, 18, b), (45.5, 18, b)], TOLE_USEE, k)
    # bâche : arceaux tous les 14,25 points, la toile creuse entre eux
    prof = lambda c: [(3.0, 26.0), (3.0, 40.2), (8.6, 45.0 - c * 0.6), (24.0, 46.2 - c), (39.4, 45.0 - c * 0.6), (45.0, 40.2), (45.0, 26.0)]
    ds = [52 + 57 * i / 8 for i in range(9)]
    dev = [0, 14.2, 21.4]
    def pan_bache(P0, P1, u0, u1, j, dedans=False):
        """Un pan de bâche entre deux profils, vu de dehors (ou de dedans, plus sombre) ; la déchirure se voit des deux côtés."""
        if j in (2, 3):
            img, v0, v1 = TOILE_TOIT, *((0, 1) if j == 2 else (1, 0))
        else:
            img = TOILE_ENTIERE if j < 2 else TOILE_DECHIREE
            v0, v1 = (dev[j], dev[j + 1]) if j < 2 else (dev[6 - j], dev[5 - j])
            v0, v1 = v0 / 21.4, v1 / 21.4
        za, zb = Z(52 + 57 * u0), Z(52 + 57 * u1)
        q = [(*P1[j], zb), (*P0[j], za), (*P0[j + 1], za), (*P1[j + 1], zb)]
        uv = [img.abs(u1, 1 - v0), img.abs(u0, 1 - v0), img.abs(u0, 1 - v1), img.abs(u1, 1 - v1)]
        if dedans:
            q, uv = [q[1], q[0], q[3], q[2]], [uv[1], uv[0], uv[3], uv[2]]
        m.q(q, img, (0.50, 0.49, 0.45) if dedans else None, uv=uv, libre=dedans)
    for j in (0, 5):
        pan_bache(prof(0), prof(0), 0, 1, j)
    n = (8, 4, 1)[m.niveau]                                          # de loin, moins de creux entre les arceaux
    for i in range(n):
        for j in (1, 2, 3, 4):
            pan_bache(prof(i % 2 * 0.95 if n > 1 else 0.5), prof((i + 1) % 2 * 0.95 if n > 1 else 0.5), i / n, (i + 1) / n, j)
    I = [(4.1, 26.0), (4.1, 39.8), (9.0, 44.1), (24.0, 45.0), (39.0, 44.1), (43.9, 39.8), (43.9, 26.0)]
    for j in range(6):
        pan_bache(I, I, 0, 1, j, True)
    m.q([(44, 28, a - 0.4), (4, 28, a - 0.4), (4, 44.4, a - 0.4), (44, 44.4, a - 0.4)], TISSU, (0.23, 0.225, 0.155), double=True, libre=True)
    if m.niveau:                                                     # de loin, l'ouverture est un fond sombre
        m.q([(43.5, 18.2, b + 1.5), (4.5, 18.2, b + 1.5), (4.5, 41, b + 1.5), (43.5, 41, b + 1.5)], TISSU, (0.12, 0.12, 0.085))
        m.q([(38.6, 41, b + 1.5), (9.4, 41, b + 1.5), (12, 45, b + 1.5), (36, 45, b + 1.5)], TISSU, (0.12, 0.12, 0.085))
        m.b(4, 7.2, b - 1.3, 44, 17.4, b, TOLE, teinte=k, a=RIDELLE_AR, sauf="fbdg")
        return
    # ourlet de l'ouverture arrière et bâche roulée en haut, retenue par une sangle ; un pan retombe
    E, T = prof(0), (0.36, 0.35, 0.245)
    for j in range(6):
        m.q([(E[j + 1][0], E[j + 1][1], b), (E[j][0], E[j][1], b), (I[j][0], I[j][1], b), (I[j + 1][0], I[j + 1][1], b)], TISSU, T)
    m.tube([(8.6, 43.3, b - 0.7), (23, 41.9, b - 0.9), (39.4, 43.2, b - 0.7)], 1.65, TISSU, 5, teinte=T, bouts=True)
    pan = lambda u, v: TOILE_ENTIERE.abs(0.27 + u * 0.13, 0.30 + v * 0.62)
    for (y0, z0, y1, z1, v0, v1, e0, e1) in ((0, 0, -7.0, -1.3, 0, 0.45, 0, 0.5), (-7.0, -1.3, -14.4, -0.4, 0.45, 1, 0.5, 1.7)):
        m.q([(39.2 - e1, 42 + y1 - e1 * 0.8, b - 0.8 + z1), (31.6 + e1 * 0.6, 42 + y1, b - 0.8 + z1), (31.6 + e0 * 0.6, 42 + y0, b - 0.8 + z0), (39.2 - e0, 42 + y0, b - 0.8 + z0)],
            TOILE_ENTIERE, uv=[pan(1, v1), pan(0, v1), pan(0, v0), pan(1, v0)], double=True)
    # ridelle arrière ouverte : elle pend sur ses charnières, chaînes détendues
    with m.t(rx=-5, pivot=(0, 17.4, b)):
        m.b(4, 7.2, b - 1.3, 44, 17.4, b, TOLE, teinte=k, a=RIDELLE_AR, f=(RIDELLE_AR, (0.8, 0.8, 0.8)))
    for x in (5.0, 35.4):
        m.q([(x + 7.6, 2.6, Z(101.5)), (x, 2.6, Z(101.5)), (x, 13, Z(101.5)), (x + 7.6, 13, Z(101.5))], NOIR, (1.1, 1.1, 1.1))
    # dedans : bancs de bois, une caisse ouverte, deux caisses fermées, un bidon couché
    for x, c in ((4.2, "g"), (37.8, "d")):
        m.b(x, 24.0, Z(105), x + 6, 25.0, Z(56), BOIS_PEINT, teinte=(0.47, 0.42, 0.33), sauf="ab" + c)
    ca = (0.335, 0.350, 0.225)
    with m.t(21, 18, Z(98), ry=197):
        m.b(-6, 0, -4, 6, 6, 4, BOIS_PEINT, sauf="bh", teinte=ca)
        m.q([(-6, 4.6, 4), (6, 4.6, 4), (6, 4.6, -4), (-6, 4.6, -4)], CHENE, (0.20, 0.19, 0.16))
        with m.t(0, 6, -4, rx=-112):
            m.b(-6, -0.4, 0, 6, 0.4, 8, BOIS_PEINT, teinte=ca)
        for i in range(3):
            m.b(-4.6 + i * 3.2, 4.6, -2.6, -2.2 + i * 3.2, 5.7, 2.6, TOLE, sauf="bfg", teinte=(0.27, 0.29, 0.20))
    with m.t(30.6, 18, Z(80), ry=-8):
        m.b(-6.5, 0, -4.5, 6.5, 7, 4.5, PIN, sauf="b", teinte=(0.60, 0.66, 0.70))
        with m.t(0.8, 7, 0.4, ry=14):
            m.b(-6, 0, -4, 6, 6, 4, BOIS_PEINT, sauf="b", teinte=(0.30, 0.315, 0.20))


# ==================================================================== semi-remorque : images
ROUGE = (0.400, 0.120, 0.095)
BLANC = (0.660, 0.655, 0.620)


def _cote_semi(h, w, L, H, g):
    """Panneau de remorque : tôles rivetées, bande bordeaux passée, longues coulures sales, une éraflure. (Repère : bas du panneau en bas.)"""
    D = Dessin(h, w, L, H, soleil(h, w, BLANC, g, 0.25))
    b = np.maximum(np.abs(D.y - H * 0.235) - H * 0.095, 0)
    D.peindre(D.rect(-1, H * 0.14, L + 1, H * 0.33), np.asarray(ROUGE) * 1.05)
    D.peindre(D.rect(-1, H * 0.355, L + 1, H * 0.375), np.asarray(ROUGE) * 1.05)
    n = 6
    for i in range(n + 1):
        x = i * L / n
        D.joint(D.x - x, 0.20, 0.30)
        for k in range(16):
            D.rivet(x + 0.8, (k + 0.5) * H / 16, 0.20)
            D.rivet(x - 0.8, (k + 0.5) * H / 16, 0.20)
    D.bosse(D.y - 1.5, 0.35, 0.2)
    D.bosse(H - 1.5 - D.y, 0.35, 0.2)
    D.z += (P.bruit(h, w, D.k * 9, g + 1, 3) - 0.5) * 1.0
    D.eclairer(0.5, 0.6)
    D.user(g, 0.25, 0.4, 0.55, 1.4)
    c = P.lisse(0.50, 0.95, P.bruit(h, w, D.k * 1.5, g + 3, 3, 0.35, 9.0)) * np.clip(1.25 - D.y / H, 0.35, 1)
    D.a = P.meler(D.a, (0.27, 0.245, 0.20), c * 0.42)
    D.a = P.meler(D.a, (0.235, 0.26, 0.17), P.lisse(0.62, 0.86, P.bruit(h, w, D.k * 5, g + 4, 5)) * 0.28)
    e = D.seg(L * 0.20, H * 0.58, L * 0.66, H * 0.50)
    D.a = P.meler(D.a, (0.40, 0.40, 0.385), D.couv(e - 0.35 * P.bruit(h, w, D.k * 2, g + 6, 2)) * 0.9)
    D.rayer(g, 22, 0.13, 14)
    return D.rendu()


def _toit_semi(h, w, L, H, g):
    """Toit de remorque : grande tôle claire, raidisseurs qui se devinent, mousse et feuilles."""
    D = Dessin(h, w, L, H, soleil(h, w, (0.60, 0.61, 0.585), g, 0.3))
    for i in range(9):
        D.z += 0.45 * np.exp(-((D.x - (i + 0.5) * L / 9) / 0.6) ** 2)
    D.bosse(np.abs(D.y - H / 2) - H / 2 + 1.4, -0.3, 0.25)
    D.eclairer(0.45, 0.6)
    D.user(g, 0.22, 0.2, 0.0, 1.5)
    D.a = P.meler(D.a, (0.22, 0.235, 0.14), P.lisse(0.56, 0.80, P.bruit(h, w, D.k * 6, g + 4, 5)) * 0.60)
    D.a = P.meler(D.a, (0.30, 0.27, 0.21), P.lisse(0.45, 0.9, P.bruit(h, w, D.k * 3, g + 5, 4, 1, 2)) * 0.45)
    D.rayer(g, 18, 0.12, 12)
    return D.rendu()


def _dessous(h, w, L, H, g):
    """Dessous du plancher : traverses d'acier, planches, boue sèche."""
    D = Dessin(h, w, L, H, np.asarray(photo("Wood062", h, w, 60, 40, 900)) * np.asarray((0.62, 0.56, 0.48), np.float32))
    n = int(round(L / 6.8))
    a = soleil(h, w, (0.235, 0.220, 0.200), g + 2)
    for i in range(n):
        d = np.abs(D.x - (i + 0.5) * L / n) - 0.95
        D.a = P.meler(D.a, a, D.couv(d))
        D.bosse(d, 0.9, 0.2)
    for y in (0.7, H - 0.7):
        d = np.abs(D.y - y) - 0.8
        D.a = P.meler(D.a, a, D.couv(d))
        D.bosse(d, 0.9, 0.2)
    D.eclairer(0.7, 1.0)
    m = P.lisse(0.52, 0.70, P.bruit(h, w, D.k * 3, g + 3, 5))
    D.a = P.meler(D.a, np.asarray(ROUILLE, np.float32), m * 0.65)
    D.a = P.meler(D.a, np.asarray(POUSSIERE, np.float32) * 0.85, P.lisse(0.40, 0.88, P.bruit(h, w, D.k * 5, g + 4, 4)) * 0.65)
    return D.rendu()


def _dedans_semi(h, w, L, H, g):
    """Intérieur : panneaux de contreplaqué, deux rails d'arrimage, plinthe rayée."""
    D = Dessin(h, w, L, H, np.asarray(photo("Wood098", h, w, 20, 70, 1100)) * np.asarray((0.66, 0.62, 0.55), np.float32))
    for i in range(5):
        D.joint(D.x - i * L / 4, 0.18, 0.4)
    for y in (H * 0.36, H * 0.68):
        d = np.abs(D.y - y) - 0.75
        D.a = P.meler(D.a, soleil(h, w, (0.44, 0.45, 0.45), g), D.couv(d))
        D.bosse(d, 0.4, 0.2)
        D.a = P.meler(D.a, (0.05, 0.05, 0.05), D.couv(np.maximum(np.abs(D.y - y) - 0.28, np.abs((D.x % 1.6) - 0.8) - 0.32)) * 0.85)
    d = D.y - 3.4
    D.a = P.meler(D.a, soleil(h, w, (0.40, 0.41, 0.41), g + 1), D.couv(d))
    D.bosse(d, 0.3, 0.2)
    D.eclairer(0.5, 0.7)
    D.rayer(g, 26, 0.12, 9)
    return D.user(g, 0.12, 0.2, 0.35, 1.4).rendu()


def _porte_semi(h, w, L, H, g):
    """Porte arrière : deux barres de verrouillage, cames, poignée, trois charnières."""
    D = Dessin(h, w, L, H, soleil(h, w, BLANC, g, 0.25))
    D.bosse(D.rect(0.7, 0.7, L - 0.7, H - 0.7, 0.4), 0.35, 0.3)
    D.eclairer(0.5, 0.6)
    D.z[:] = 0
    for x in (L * 0.40, L * 0.78):
        d = np.abs(D.x - x) - 0.42
        D.a = P.meler(D.a, (0.50, 0.51, 0.51), D.couv(d))
        D.bosse(d, 0.8, 0.3)
        for y in (1.5, H * 0.28, H * 0.62, H - 1.5):
            d = D.rect(x - 1.1, y - 0.8, x + 1.1, y + 0.8, 0.3)
            D.a = P.meler(D.a, (0.33, 0.335, 0.33), D.couv(d))
            D.bosse(d, 0.6, 0.25)
        d = D.rect(x - 5.0, H * 0.33, x + 0.3, H * 0.33 + 1.0, 0.4)
        D.a = P.meler(D.a, (0.42, 0.42, 0.41), D.couv(d))
        D.bosse(d, 0.7, 0.25)
    for y in (H * 0.14, H * 0.5, H * 0.86):
        d = D.rect(0.0, y - 0.9, 2.4, y + 0.9, 0.3)
        D.bosse(d, 0.5, 0.25)
    D.eclairer(0.7, 0.9)
    D.user(g, 0.35, 0.8, 0.8)
    D.rayer(g, 10)
    return D.rendu()


def _bande_route(h, w, L, H, g):
    """Pneu de route : quatre rainures, bords usés."""
    D = Dessin(h, w, L, H, (0.115, 0.113, 0.110))
    for y in (0.24, 0.42, 0.58, 0.76):
        D.z -= 0.5 * P.lisse(0.30, 0.12, np.abs(D.y - y * H + 0.10 * np.sin(D.x * 2 * math.pi / (L / 6))))
    D.z -= 0.3 * P.lisse(0.16, 0.05, np.abs((D.x % (L / 9)) - L / 18)) * (np.abs(D.y - H / 2) > H * 0.30)
    b = P.lisse(0.0, -0.4, D.z) * 0.5
    D.eclairer(0.8, 0.9)
    return P.meler(D.a, np.asarray(POUSSIERE, np.float32) * 0.75, np.clip(b + 0.45 * P.lisse(0.4, 0.9, P.bruit(h, w, w / 3, g, 3)), 0, 1) * 0.6)


def _face_tracteur(h, w, L, H, g):
    """Avant du tracteur : grand pare-brise étoilé, calandre à lames, phares, pare-chocs gris cabossé. Aucun nom."""
    D = Dessin(h, w, L, H, soleil(h, w, ROUGE, g, 0.40))
    v = D.poly((3.2, H * 0.505), (L - 3.2, H * 0.505), (L - 4.2, H * 0.855), (4.2, H * 0.855))
    D.bosse(v - 0.5, 0.25, 0.25)
    D.bosse(v, -0.55, 0.2)
    for i in range(6):
        y = H * 0.245 + i * H * 0.036
        D.bosse(D.rect(9.0, y, L - 9.0, y + H * 0.021, 0.3), -0.65, 0.16)
    D.joint(D.y - H * 0.475, 0.22, 0.35)
    D.joint(D.rect(7.4, H * 0.225, L - 7.4, H * 0.468, 0.6), 0.2, 0.3)
    D.bosse(D.rect(4.0, H * 0.90, L - 4.0, H * 0.985, 0.8), 0.45, 0.4)
    D.eclairer()
    pc = H * 0.20 - D.y                                              # pare-chocs
    D.a = P.meler(D.a, soleil(h, w, (0.27, 0.275, 0.275), g + 4), D.couv(-pc))
    D.z[:] = 0
    D.bosse(-pc, 0.5, 0.3)
    D.bosse(D.rect(12, H * 0.03, L - 12, H * 0.12, 0.5), -0.5, 0.25)
    D.eclairer(0.6, 0.8)
    D.user(g, 0.42, 0.5, 0.55)
    for i in range(6):
        y = H * 0.245 + i * H * 0.036
        D.peindre(D.rect(9.3, y + 0.15, L - 9.3, y + H * 0.021 - 0.15, 0.25), (0.025, 0.025, 0.028), 0.9)
    D.verre(v, g + 5)
    D.fissures(v, L * 0.30, H * 0.70, g + 1, 15, 12.0, 0.7)
    D.fissures(v, L * 0.74, H * 0.62, g + 2, 11, 7.0)
    for x0, ok in ((3.0, True), (L - 8.2, False)):
        d = D.rect(x0, H * 0.075, x0 + 5.2, H * 0.165, 0.7)
        D.peindre(d, (0.60, 0.61, 0.57) if ok else (0.05, 0.05, 0.055))
        D.trait(d, 0.30, (0.13, 0.13, 0.13))
        if ok:
            D.a = P.meler(D.a, (0.86, 0.87, 0.82), D.couv(np.hypot(D.x - x0 - 2.6, (D.y - H * 0.12)) - 1.3) * 0.8)
        d = D.rect(x0 + (0 if ok else 3.6), H * 0.178, x0 + (1.6 if ok else 5.2), H * 0.196, 0.2)
        D.peindre(d, (0.62, 0.32, 0.08))
    d = D.rect(L / 2 - 4.5, H * 0.045, L / 2 + 4.5, H * 0.095, 0.2)   # plaque arrachée : il reste deux trous
    D.peindre(D.rond(L / 2 - 3.2, H * 0.07, 0.3), (0.02, 0.02, 0.02))
    D.peindre(D.rond(L / 2 + 3.2, H * 0.07, 0.3), (0.02, 0.02, 0.02))
    D.peindre(np.abs(D.seg(9, H * 0.50, 20, H * 0.60)) - 0.22, (0.03, 0.03, 0.03))
    D.peindre(np.abs(D.seg(23, H * 0.50, 33, H * 0.585)) - 0.22, (0.03, 0.03, 0.03))
    D.rayer(g, 16, 0.12, 10)
    return D.rendu()


def _cote_tracteur(h, w, L, H, g):
    """Flanc de la cabine : porte, vitre, poignée, marches, passage de roue."""
    D = Dessin(h, w, L, H, soleil(h, w, ROUGE, g, 0.40))
    porte = D.poly((3.0, 9.0), (21.0, 9.0), (21.0, H - 2.6), (6.4, H - 2.6), (3.0, H * 0.60))
    v = D.poly((5.0, H * 0.55), (19.2, H * 0.55), (19.2, H - 4.6), (7.6, H - 4.6))
    D.joint(porte, 0.24, 0.40)
    D.bosse(v - 0.5, 0.25, 0.25)
    D.bosse(v, -0.5, 0.2)
    D.bosse(D.rect(16.6, H * 0.47, 20.0, H * 0.505, 0.4), -0.5, 0.25)
    D.bosse(D.rect(23.2, H * 0.30, 28.4, H * 0.62, 0.5), -0.30, 0.3)
    for i in range(6):
        D.bosse(D.rect(23.8, H * 0.33 + i * 2.1, 27.8, H * 0.33 + i * 2.1 + 0.8, 0.2), -0.4, 0.15)
    D.bosse(np.abs(D.y - H * 0.42) - 0.5, 0.28, 0.25)
    D.eclairer()
    D.user(g, 0.42, 0.6, 0.6)
    D.peindre(D.rect(-1, H * 0.36, L + 1, H * 0.385), np.asarray(BLANC) * 0.9, 0.85)
    D.verre(v, g + 3)
    D.fissures(v, 12.5, H * 0.72, g + 1, 13, 8.0)
    d = D.rond(16.0, 0.5, 10.2)                                      # passage de roue
    D.a = P.meler(D.a, (0.03, 0.03, 0.032), D.couv(d))
    D.trait(d, 0.5, (0.12, 0.12, 0.12))
    D.rayer(g, 14, 0.12, 9)
    return D.rendu()


def _moteur(h, w, L, H, g):
    """Moteur et boîte vus de dessous : carter, durites, graisse."""
    D = Dessin(h, w, L, H, soleil(h, w, (0.205, 0.200, 0.190), g))
    D.bosse(D.rect(L * 0.18, 2, L * 0.82, H * 0.62, 1.2), 0.9, 0.6)
    D.bosse(D.rect(L * 0.28, H * 0.62, L * 0.72, H - 1.0, 1.5), 0.8, 0.6)
    for i in range(7):
        D.bosse(np.abs(D.y - 3.4 - i * H * 0.08) - 0.25, 0.35, 0.2)
    for i in range(8):
        D.rivet(L * 0.18 + 1.0, 3 + i * H * 0.07, 0.42)
        D.rivet(L * 0.82 - 1.0, 3 + i * H * 0.07, 0.42)
    for x0, y0, x1, y1 in ((2, 2, L * 0.16, H * 0.8), (L - 2, 4, L * 0.86, H * 0.9), (L * 0.1, H * 0.7, L * 0.9, H * 0.78)):
        D.z += 0.9 * np.exp(-(D.seg(x0, y0, x1, y1) / 0.5) ** 2)
    D.eclairer(0.75, 1.0)
    D.a = P.meler(D.a, np.asarray(ROUILLE, np.float32), P.lisse(0.52, 0.72, P.bruit(h, w, D.k * 3, g + 1, 5)) * 0.6)
    D.a = P.meler(D.a, (0.028, 0.026, 0.024), P.lisse(0.55, 0.75, P.bruit(h, w, D.k * 4, g + 2, 4)) * 0.7)
    return D.rendu()


def _carton_ferme(h, w, L, H, g):
    """Face de carton : ruban adhésif, flèches « haut », coin enfoncé."""
    a = P.plat(h, w, (0.560, 0.425, 0.285)) * (1 + (P.bruit(h, w, w / 3, g, 4)[..., None] - 0.5) * 0.18)
    D = Dessin(h, w, L, H, a)
    D.a = P.meler(D.a, (0.66, 0.565, 0.40), D.couv(np.abs(D.x - L / 2) - 0.75) * 0.75)
    D.joint(np.maximum(np.abs(D.x - L / 2), D.y - H * 2), 0.12, 0.3)
    for x in (L * 0.74, L * 0.87):
        D.peindre(D.seg(x, H * 0.62, x, H * 0.82) - 0.14, (0.22, 0.15, 0.10), 0.8)
        D.peindre(D.poly((x - 0.55, H * 0.78), (x + 0.55, H * 0.78), (x, H * 0.90)), (0.22, 0.15, 0.10), 0.8)
    D.bosse(D.rect(0.2, 0.2, L - 0.2, H - 0.2, 0.3), 0.2, 0.25)
    D.eclairer(0.4, 0.5)
    return salir(D.a, g + 1, 0.22)


COTE_SEMI = panneau("cote_semi", 68, 43, 3, _cote_semi, S=2)
TOIT_SEMI = panneau("toit_semi", 68, 42, 2, _toit_semi)
DESSOUS = panneau("dessous", 68, 43, 2.5, _dessous, S=2)
DEDANS_SEMI = panneau("dedans_semi", 68, 42, 2, _dedans_semi)
PORTE_SEMI = panneau("porte_semi", 21, 43, 3.5, _porte_semi)
BANDE_ROUTE = panneau("bande_route", 12, 6, 4, _bande_route)
FLANC_ROUTE = panneau("flanc_route", 16, 16, 4, _flanc((0.46, 0.46, 0.44), 10))
FACE_TRACTEUR = panneau("face_tracteur", 40, 50, 4, _face_tracteur, S=2)
COTE_TRACTEUR = panneau("cote_tracteur", 30, 45, 3.5, _cote_tracteur)
MOTEUR = panneau("moteur", 26, 24, 3, _moteur)
CARTON_FERME = panneau("carton_ferme", 9, 9, 5, _carton_ferme)
FEU = panneau("feu", 9, 3, 5, lambda h, w, L, H, g: _feux(h, w, L, H, g))


def _feux(h, w, L, H, g):
    """Bloc de feux arrière : rouge, orange, blanc ; une optique cassée."""
    D = Dessin(h, w, L, H, (0.05, 0.05, 0.052))
    for x0, x1, c in ((0.4, 3.0, (0.42, 0.06, 0.045)), (3.2, 5.8, (0.60, 0.27, 0.06)), (6.0, 8.6, (0.50, 0.50, 0.46))):
        d = D.rect(x0, 0.4, x1, H - 0.4, 0.3)
        D.peindre(d, c)
        D.a = P.meler(D.a, np.asarray(c) * 0.5 + 0.4, D.couv(D.rect(x0 + 0.3, H - 1.1, x1 - 0.3, H - 0.7, 0.1)) * 0.5)
    D.peindre(D.rect(4.2, 0.4, 5.8, 1.6, 0.1), (0.03, 0.03, 0.03))
    return salir(D.a, g, 0.25)


# ==================================================================== semi-remorque : formes
def semi_remorque_couche(m):
    """Semi-remorque renversée sur le flanc, en travers d'une route : remorque creuse où l'on entre par l'arrière, cartons répandus."""
    m.finition = dict(portee=13.0, dur=0.55, souder=True)
    m.dedans = 1                                                       # on voit dans la remorque d’assez loin
    # Véhicule dessiné debout (X largeur 0..42, Y hauteur 0..62, d), puis couché : le toit vers la gauche, le dessous vers la droite.
    with m.t(63, 0.3, 0, rz=90):
        _remorque(m)
        with m.t(0, 3.2, -2.6, rx=5.5, pivot=(2, 30, Z(30))):
            _tracteur(m)
    _cargaison(m)


def _remorque(m):
    a, b, Y0, Y1 = Z(66), Z(202), 19.0, 61.5
    mi = (a + b) / 2
    gris = (0.62, 0.62, 0.60)
    # parois extérieures (le flanc X = 0 est contre le sol)
    for z0, z1, u0, u1 in ((a, mi, 0, 1), (mi, b, 1, 0)):
        cote = lambda z: u0 + (u1 - u0) * (z - z0) / (z1 - z0)
        def p(pts, img, v, teinte=None, libre=False):
            m.q(pts, img, teinte, uv=[img.abs(cote(q[2]), 1 - v(q)) for q in pts], libre=libre)
        demi = (lambda q: q[0] / 42) if u0 == 0 else (lambda q: 1 - q[0] / 42)       # toit : image retournée à la jointure, sans quoi la mousse fait un motif en miroir
        p([(42, Y0, z0), (42, Y0, z1), (42, Y1, z1), (42, Y1, z0)], COTE_SEMI, lambda q: (q[1] - Y0) / (Y1 - Y0))
        p([(0, Y1, z0), (42, Y1, z0), (42, Y1, z1), (0, Y1, z1)], TOIT_SEMI, demi)
        p([(0, Y0, z1), (42, Y0, z1), (42, Y0, z0), (0, Y0, z0)], DESSOUS, lambda q: q[0] / 42)
        # dedans : l'ancien flanc droit sert de sol, le plancher et le toit sont devenus des murs
        e = 1.2
        for pts, v, t in (([(e, Y0 + e, z0), (e, Y0 + e, z1), (e, Y1 - e, z1), (e, Y1 - e, z0)], lambda q: (q[1] - Y0) / 43, (0.80, 0.78, 0.74)),
                          ([(42 - e, Y0 + e, z1), (42 - e, Y0 + e, z0), (42 - e, Y1 - e, z0), (42 - e, Y1 - e, z1)], lambda q: (q[1] - Y0) / 43, (0.62, 0.60, 0.57)),
                          ([(e, Y1 - e, z1), (42 - e, Y1 - e, z1), (42 - e, Y1 - e, z0), (e, Y1 - e, z0)], lambda q: q[0] / 42, (0.86, 0.85, 0.82)),
                          ([(e, Y0 + e, z0), (42 - e, Y0 + e, z0), (42 - e, Y0 + e, z1), (e, Y0 + e, z1)], lambda q: q[0] / 42, (0.70, 0.64, 0.56))):
            p(pts, DEDANS_SEMI, v, t, True)
    m.pan([(0, Y0, a), (42, Y0, a), (42, Y1, a), (0, Y1, a)], COTE_SEMI, (0, -8, 60, 1, Y0, Y1))
    m.pan([(40.8, Y0 + 1.2, a - 1.2), (1.2, Y0 + 1.2, a - 1.2), (1.2, Y1 - 1.2, a - 1.2), (40.8, Y1 - 1.2, a - 1.2)], DEDANS_SEMI, (0, 0, 68, 1, Y0, Y1), teinte=(0.72, 0.70, 0.66), libre=True)
    # cadre de l'ouverture arrière
    for q in ([(42, Y0, b), (0, Y0, b), (1.2, Y0 + 1.2, b), (40.8, Y0 + 1.2, b)], [(0, Y1, b), (42, Y1, b), (40.8, Y1 - 1.2, b), (1.2, Y1 - 1.2, b)],
              [(0, Y0, b), (0, Y1, b), (1.2, Y1 - 1.2, b), (1.2, Y0 + 1.2, b)], [(42, Y1, b), (42, Y0, b), (40.8, Y0 + 1.2, b), (40.8, Y1 - 1.2, b)]):
        m.q(q, GALVA, gris)
    if m.niveau == 2:
        m.q([(40.8, Y0 + 1.2, b + 2), (1.2, Y0 + 1.2, b + 2), (1.2, Y1 - 1.2, b + 2), (40.8, Y1 - 1.2, b + 2)], NOIR, (1.3, 1.1, 0.9))
    # châssis : deux longerons, béquilles, coffre, roue de secours
    ch = (0.30, 0.285, 0.26)
    for x in (12.0, 27.0):
        m.b(x, 13.5, Z(200), x + 3, Y0, Z(74), TOLE_USEE, sauf="h" if m.niveau < 2 else "hgdfa", teinte=ch)
    m.b(16, 17.4, Z(84), 26, Y0, Z(72), GALVA, sauf="h", teinte=(0.42, 0.40, 0.37))        # plaque du pivot d'attelage
    if not m.niveau:
        m.cyl(21, 13.6, Z(78), 1.6, 17.4, 6, CHROME, dessous=True, dessus=False)
    for x in (9.0, 29.6) if m.niveau < 2 else ():
        m.b(x, 4.0, Z(107.4), x + 3.4, Y0, Z(104), TOLE_USEE, sauf="h", teinte=(0.36, 0.35, 0.33))
        if not m.niveau:
            m.b(x - 1.4, 2.6, Z(109), x + 4.8, 4.0, Z(102.4), TOLE_USEE, teinte=(0.36, 0.35, 0.33))
    m.b(12.4, 10.0, Z(106.4), 29.6, 11.6, Z(105), TOLE, sauf="gd", teinte=ch)
    m.b(3.0, 7.0, Z(140), 11.8, 16.0, Z(118), TOLE_USEE, teinte=(0.34, 0.34, 0.33), sauf="h" if m.niveau < 2 else "hg")
    m.b(30.2, 7.0, Z(136), 40.0, 16.0, Z(120), TOLE_USEE, teinte=(0.34, 0.34, 0.33), sauf="h" if m.niveau < 2 else "hg")
    # trois essieux, pneus larges ; un pneu éclaté
    for i, d in enumerate((159, 175.5, 192)):
        m.b(8, 6.0, Z(d + 1.6), 34, 9.2, Z(d - 1.6), TOLE, sauf="gd" if not m.niveau else "gdh", teinte=ch)
        for s, cx in ((-1, 5.0), (1, 37.0)):
            roue(m, cx, 7.8, Z(d), 7.7, 7.4, s, FLANC_ROUTE, n=10, bande=BANDE_ROUTE, plan=-9)
    # barre anti-encastrement et feux
    m.b(2, 7.2, Z(201.6), 40, 10.6, Z(199.6), TOLE_USEE, teinte=(0.46, 0.45, 0.42))
    for x in (3.0, 30.0):
        m.b(x, 14.2, Z(202.4), x + 9, 17.2, Z(201), TOLE, sauf="f", teinte=ch, a=FEU)
    for x in (13, 26.4):
        m.b(x, 10.6, Z(201.2), x + 2.6, 14, Z(199.8), TOLE, sauf="hb", teinte=ch)
    # portes : celle du haut est rabattue sur le flanc, celle du bas est tombée à plat sur la route
    P1 = lambda pts, ax, **k: m.pan(pts, PORTE_SEMI, ax, **k)
    z0, z1 = Z(202), Z(181)
    P1([(43.3, Y0, z1), (43.3, Y0, z0), (43.3, Y1, z0), (43.3, Y1, z1)], (2, z0, z1, 1, Y0, Y1), teinte=(0.80, 0.80, 0.80))
    for q in ([(42, Y0, z1), (42, Y1, z1), (43.3, Y1, z1), (43.3, Y0, z1)], [(42, Y0, z0), (42, Y0, z1), (43.3, Y0, z1), (43.3, Y0, z0)], [(42, Y1, z1), (42, Y1, z0), (43.3, Y1, z0), (43.3, Y1, z1)]):
        m.q(q, GALVA, gris)
    with m.t(0, 0, 0, ry=2.5, pivot=(0, 0, b)):
        z1 = b - 20.6
        P1([(1.4, Y0, b), (1.4, Y0, z1), (1.4, Y1, z1), (1.4, Y1, b)], (2, b, z1, 1, Y0, Y1), teinte=(0.92, 0.92, 0.92))
        for q in ([(0, Y0, z1), (0, Y1, z1), (1.4, Y1, z1), (1.4, Y0, z1)][::-1], [(0, Y0, b), (0, Y0, z1), (1.4, Y0, z1), (1.4, Y0, b)], [(0, Y1, z1), (0, Y1, b), (1.4, Y1, b), (1.4, Y1, z1)]):
            m.q(q, GALVA, gris)
    # collisions, dans le même repère
    m.solide(0, Y0, b, 2, Y1, a)
    m.solide(40, Y0, b, 42, Y1, a)
    m.solide(0, Y1 - 2, b, 42, Y1, a)
    m.solide(0, Y0 - 5, b, 42, Y0 + 2, a)
    m.solide(0, Y0, a - 2, 42, Y1, a)
    m.solide(3, 7, Z(140), 40, 14, Z(118))
    m.solide(8, 2.6, Z(109), 34.4, 14, Z(102.4))
    m.solide(1.3, 0, Z(200), 40.7, 14, Z(151))


def _tracteur(m):
    ch = (0.30, 0.285, 0.26)
    # cabine : profil avant (d, y), deux arêtes adoucies
    PR = [(2.2, 11.0), (0.6, 18.0), (1.2, 32.0), (4.8, 51.5), (8.6, 55.0)]
    ax = (0, 1.0, 41.0, 1, 5.0, 55.0)
    for (da, ya), (db, yb) in zip(PR, PR[1:]):
        m.pan([(3.6, ya, Z(da)), (38.4, ya, Z(da)), (38.4, yb, Z(db)), (3.6, yb, Z(db))], FACE_TRACTEUR, ax)
        for s in (1, -1):
            X = lambda v: 21 + s * v
            q = [(X(17.4), ya, Z(da)), (X(20), ya, Z(da + 2.6)), (X(20), yb, Z(db + 2.6)), (X(17.4), yb, Z(db))]
            m.pan(q if s > 0 else [q[1], q[0], q[3], q[2]], FACE_TRACTEUR, ax)
    m.b(1.4, 4.8, Z(5.6), 40.6, 12.0, Z(0.8), TOLE_USEE, teinte=(0.33, 0.335, 0.335), sauf="a", f=None)
    m.pan([(1.4, 4.8, Z(0.8)), (40.6, 4.8, Z(0.8)), (40.6, 12.0, Z(0.8)), (1.4, 12.0, Z(0.8))], FACE_TRACTEUR, (0, 1.0, 41.0, 1, 5.0, 55.0))
    for s in (1, -1):
        x = 21 + s * 20
        P5 = [(4.8, 11.0), (30, 11.0), (30, 55.0), (11.2, 55.0), (7.4, 51.5), (3.2, 18.0)]
        axc = (2, Z(0), Z(30), 1, 10.0, 55.0)
        for i in ((0, 1, 2, 3), (0, 3, 4, 5)):
            q = [(x, P5[j][1], Z(P5[j][0])) for j in i]
            m.pan(q if s > 0 else [q[1], q[0], q[3], q[2]], COTE_TRACTEUR, axc)
    m.q([(1, 55, Z(11.2)), (41, 55, Z(11.2)), (41, 55, Z(30)), (1, 55, Z(30))], TOLE, (0.50, 0.17, 0.14))
    m.q([(3.6, 55, Z(8.6)), (38.4, 55, Z(8.6)), (41, 55, Z(11.2)), (1, 55, Z(11.2))], TOLE, (0.50, 0.17, 0.14))
    m.q([(41, 11, Z(30)), (1, 11, Z(30)), (1, 55, Z(30)), (41, 55, Z(30))], TOLE_USEE, (0.42, 0.14, 0.12))
    m.q([(1, 11, Z(30)), (41, 11, Z(30)), (41, 11, Z(2.4)), (1, 11, Z(2.4))], MOTEUR, (0.75, 0.75, 0.75))
    m.b(12, 6.2, Z(28), 30, 11, Z(8), TOLE, sauf="h", teinte=ch, b=MOTEUR)
    # rétroviseur du dessus, pare-soleil
    m.b(4.4, 49.6, Z(6.4), 37.6, 51.4, Z(2.7), NOIR, sauf="a", teinte=(1.6, 1.6, 1.6))
    m.tube([(41, 47, Z(8)), (43.4, 46, Z(4.6)), (43.4, 38, Z(4.6)), (41, 37, Z(7))], 0.3, NOIR, 3)
    m.b(42.4, 38, Z(4.4), 45.6, 46.4, Z(3.0), NOIR, teinte=(1.5, 1.5, 1.5), a=CHROME)
    # châssis, ponts, roues
    for x in (12.6, 26.4):
        m.b(x, 11.5, Z(59.5), x + 3, 16, Z(30), TOLE_USEE, sauf="fa", teinte=ch)
    m.b(12.6, 11.5, Z(61.5), 29.4, 16, Z(59.5), TOLE_USEE, sauf="hf", teinte=ch)
    for d, n in ((17.0, 0), (49, 1)):
        m.b(8, 6.4, Z(d + 1.8), 34, 9.6, Z(d - 1.8), TOLE, sauf="gd", teinte=ch)
        for s, cx in ((-1, 4.6), (1, 37.4)):
            roue(m, cx + s * (0.4 if n else 0), 7.8, Z(d), 7.7, 8.6 if n else 5.4, s, FLANC_ROUTE, n=10, bande=BANDE_ROUTE, plan=-9, braque=0 if n else 15)
    if not m.niveau:
        m.coussin(17, 4.4, Z(49) - 4.4, 25, 11.4, Z(49) + 4.4, TOLE_USEE, r=1.6, teinte=ch, sauf="")
    m.tube([(21, 9.5, Z(28)), (21, 8.2, Z(45))], 1.1, TOLE_USEE, 5, teinte=(0.27, 0.26, 0.25))
    m.b(12.0, 16.2, Z(56), 30.0, 17.8, Z(43), GALVA, teinte=(0.36, 0.34, 0.32), sauf="" if not m.niveau else "fagd")            # sellette
    m.q([(19.4, 17.85, Z(56)), (22.6, 17.85, Z(56)), (21.8, 17.85, Z(49)), (20.2, 17.85, Z(49))], NOIR)
    # réservoir et batterie de chaque côté, bouteilles d'air
    if m.niveau:
        m.b(31, 6.2, Z(40.4), 39.6, 15.0, Z(31.2), GALVA, teinte=(0.75, 0.75, 0.74), sauf="hfg")
    else:
        with m.t(35.2, 10.6, Z(31.2), rx=-90):
            m.cyl(0, 0, 0, 4.6, 9.2, 8, GALVA, teinte=(0.75, 0.75, 0.74), dessous=True)
    m.b(2.4, 6.6, Z(39.8), 11.0, 14.6, Z(31.2), TOLE_USEE, teinte=(0.36, 0.36, 0.35), sauf="" if not m.niveau else "hfg")
    # garde-boue arrière
    for s in (1, -1) if not m.niveau else ():
        X = lambda v: 21 + s * v
        for (da, ya), (db, yb) in (((40.2, 12.5), (43.6, 17.0)), ((43.6, 17.0), (54.4, 17.0)), ((54.4, 17.0), (58, 12.5))):
            q = [(X(21), ya, Z(da)), (X(21), yb, Z(db)), (X(11.6), yb, Z(db)), (X(11.6), ya, Z(da))]
            m.q(q if s > 0 else [q[1], q[0], q[3], q[2]], NOIR, (1.35, 1.35, 1.35), double=True)
    m.solide(1, 6, Z(30), 41, 55, Z(1))
    m.solide(1, 0, Z(59), 41, 17.5, Z(6))


def _cargaison(m):
    """Cartons sortis de la remorque et restés dedans."""
    c = CARTON_FERME
    for x, y, z, t, ry, rx, rz in ((30, 1.6, Z(205), 9, 24, 0, 0), (20.5, 1.6, Z(211), 8, -15, 0, 0), (33, 1.6, Z(217), 8.4, 52, 0, 0), (24.2, 9.6, Z(208.5), 7.4, 8, 0, 6), (9.5, 1.5, Z(188), 9.5, 6, 0, 0),
                                   (12, 1.5, Z(176), 9, -22, 0, 0), (10.4, 11.0, Z(186), 8, 20, 0, 0), (31, 1.5, Z(160), 10, 12, 0, 0), (28, 1.5, Z(147), 9, 31, 0, 0))[:(9, 7, 3)[m.niveau]]:
        with m.t(x, y, z, rx=rx, ry=ry, rz=rz):
            h = t / 2
            m.b(-h, 0, -h, h, t * 0.86, h, c, sauf="b" if m.niveau < 2 else "bf")
        if y < 5:                                                 # ceux du dessus ne gênent pas : on enjambe les autres
            m.solide(x - t / 2 + 0.6, y, z - t / 2 + 0.6, x + t / 2 - 0.6, y + t * 0.84, z + t / 2 - 0.6)
    if m.niveau:
        return
    # carton éventré : rabats ouverts
    with m.t(38.5, 1.6, Z(196), ry=-33):
        m.b(-4.5, 0, -4.5, 4.5, 6.5, 4.5, CARTON, sauf="bh")
        m.q([(-4.5, 1.4, 4.5), (4.5, 1.4, 4.5), (4.5, 1.4, -4.5), (-4.5, 1.4, -4.5)], NOIR)
        for ry in (0, 90, 180, 270):
            with m.t(ry=ry):
                m.q([(-4.5, 6.5, 4.5), (4.5, 6.5, 4.5), (4.1, 8.6, 8.2), (-4.1, 8.6, 8.2)], CARTON, double=True)


# ==================================================================== autocar : images
IVOIRE, PETROLE = (0.640, 0.615, 0.545), (0.135, 0.255, 0.290)
# fenêtres (repère du flanc : 0 = avant) ; état : 0 entière, 1 étoilée, 2 brisée (vrai trou)
FEN_DROITE = [(20.5, 34.5, 1), (36, 50, 2), (51.5, 65.5, 0), (67, 81, 2), (82.5, 96.5, 1), (98, 112, 0), (113.5, 127.5, 2), (129, 141, 0)]
FEN_GAUCHE = [(5.5, 18.5, 1), (20.5, 34.5, 0), (36, 50, 1), (51.5, 65.5, 2), (67, 81, 0), (82.5, 96.5, 2), (98, 112, 1), (113.5, 127.5, 0), (129, 141, 2)]


def _glace_brisee(D, d, cx, cy, g, marge):
    """Fenêtre dont il ne reste que des éclats le long du joint : le reste est un vrai trou."""
    a = np.arctan2(D.y - cy, D.x - cx)
    r = np.random.default_rng(g)
    dent = sum(np.abs(((a * q / math.pi + r.random() * 2) % 1) - 0.5) * 2 * c for q, c in ((5, 0.5), (9, 0.32), (17, 0.18)))
    reste = -d - 0.2 - marge * np.clip(dent - 0.29, 0, 1) ** 1.6
    D.verre(d, g, (0.115, 0.140, 0.145), 1.1)
    D.a = P.meler(D.a, (0.74, 0.80, 0.80), D.couv(np.abs(reste) - 0.09) * D.couv(d) * 0.7)
    D.trou(np.maximum(d, -reste))


def _flanc_car(porte):
    def f(h, w, L, H, g):
        """Flanc de l'autocar : deux tons, soutes, passages de roue, fenêtres ; côté porte, l'entrée est ouverte. u : de l'avant (gauche) vers l'arrière."""
        D = Dessin(h, w, L, H, soleil(h, w, IVOIRE, g, 0.25))
        D.a = P.meler(D.a, soleil(h, w, PETROLE, g + 1, 0.35), D.couv(D.y - 9.0))
        D.peindre(np.abs(D.y - 10.6) - 0.55, np.asarray(PETROLE) * 1.1)
        for x0, x1 in ((42, 58), (59, 75), (76, 92)):                 # soutes
            D.joint(D.rect(x0, 1.0, x1, 8.4, 0.5), 0.22, 0.4)
            D.bosse(D.rect((x0 + x1) / 2 - 1.2, 6.6, (x0 + x1) / 2 + 1.2, 7.4, 0.3), -0.5, 0.2)
        fen = FEN_DROITE if porte else FEN_GAUCHE
        for x0, x1, _ in fen:
            D.bosse(D.rect(x0, 15.0, x1, 31.0, 1.2) - 0.45, 0.25, 0.25)
            D.bosse(D.rect(x0, 15.0, x1, 31.0, 1.2), -0.40, 0.18)
        D.bosse(np.abs(D.y - 33.4) - 0.5, 0.3, 0.25)
        for x in range(4, int(L), 9):
            D.rivet(x, 12.6, 0.18)
            D.rivet(x, 32.3, 0.18)
        if porte:
            D.bosse(D.rect(4.0, -2, 17.5, 32.0, 0.8) - 0.5, 0.35, 0.3)
        D.eclairer(0.5, 0.7)
        D.user(g, 0.42, 0.8, 0.75, 1.3)
        for k, (x0, x1, e) in enumerate(fen):
            d = D.rect(x0, 15.0, x1, 31.0, 1.2)
            if e == 2:
                _glace_brisee(D, d, (x0 + x1) / 2, 23, g + 3 + k, 2.2)
                continue
            D.verre(d, g + 3 + k, (0.115, 0.140, 0.145), 1.1)
            if e:
                D.fissures(d, x0 + 5 + (k * 5) % 5, 22 + (k * 3) % 6, g + k, 12, 7.0)
        for x in (29.0, 109.0):                                      # passages de roue
            d = np.maximum(D.rond(x, -0.6, 10.2), D.y - 9.4)
            D.a = P.meler(D.a, (0.028, 0.028, 0.030), D.couv(d))
            D.trait(d, 0.55, (0.10, 0.10, 0.10))
        D.a = P.meler(D.a, (0.235, 0.26, 0.17), P.lisse(0.62, 0.86, P.bruit(h, w, D.k * 6, g + 8, 5)) * 0.35)
        D.rayer(g, 34, 0.12, 14)
        for x, y, q in ((61, 12.0, 1), (64.5, 11.2, 2), (103, 13.2, 3)):
            D.impact(x, y, q, 0.45)
        if porte:
            D.trou(D.rect(4.6, -4.0, 16.9, 31.4, 0.6))
        return D.rendu()
    return f


def _face_car(h, w, L, H, g):
    """Avant : grand pare-brise en deux glaces (une brisée), phares, tôle froissée à gauche, bandeau de destination éteint."""
    D = Dessin(h, w, L, H, soleil(h, w, IVOIRE, g, 0.25))
    D.a = P.meler(D.a, soleil(h, w, PETROLE, g + 1, 0.35), D.couv(D.y - 9.0))
    a, b = D.rect(2.6, 14.5, L / 2 - 0.6, H - 5.2, 1.3), D.rect(L / 2 + 0.6, 14.5, L - 2.6, H - 5.2, 1.3)
    D.bosse(np.minimum(a, b) - 0.5, 0.25, 0.25)
    D.bosse(np.minimum(a, b), -0.45, 0.2)
    D.bosse(D.rect(8, H - 3.9, L - 8, H - 0.9, 0.5), -0.45, 0.25)
    D.joint(D.y - 9.0, 0.2, 0.3)
    D.z += (P.bruit(h, w, D.k * 6, g + 2, 3) - 0.5) * 2.4 * np.clip(1.2 - D.x / (L * 0.55), 0, 1)
    D.eclairer(0.55, 0.75)
    D.user(g, 0.50, 0.6, 0.6)
    D.peindre(D.rect(8.4, H - 3.5, L - 8.4, H - 1.3, 0.4), (0.035, 0.035, 0.038))
    D.verre(b, g + 3, (0.115, 0.140, 0.145), 1.2)
    D.fissures(b, L * 0.72, H * 0.60, g + 4, 15, 12.0, 0.7)
    for x0, ok in ((3.0, False), (L - 9.4, True)):
        d = D.rect(x0, 3.6, x0 + 6.4, 7.0, 0.8)
        D.peindre(d, (0.62, 0.63, 0.59) if ok else (0.06, 0.06, 0.065))
        D.trait(d, 0.32, (0.15, 0.15, 0.15))
        D.peindre(D.rect(x0 + (0 if ok else 5), 7.6, x0 + (1.4 if ok else 6.4), 8.5, 0.2), (0.62, 0.32, 0.08))
    for x in (L / 2 - 3.4, L / 2 + 3.4):
        D.peindre(D.rond(x, 5.0, 0.34), (0.02, 0.02, 0.02))
    D.peindre(D.seg(L * 0.56, 14.4, L * 0.86, 20.5) - 0.2, (0.03, 0.03, 0.03))
    D.rayer(g, 18, 0.12, 9)
    _glace_brisee(D, a, L * 0.27, 24, g + 5, 3.0)
    return D.rendu()


def _arriere_car(h, w, L, H, g):
    """Arrière : lunette fendue, feux, baie du moteur ouverte (fond sombre, courroies, durites)."""
    D = Dessin(h, w, L, H, soleil(h, w, IVOIRE, g, 0.25))
    D.a = P.meler(D.a, soleil(h, w, PETROLE, g + 1, 0.35), D.couv(D.y - 9.0))
    v = D.rect(5.0, 22.0, L - 5.0, H - 6.0, 1.4)
    D.bosse(v - 0.5, 0.25, 0.25)
    D.bosse(v, -0.45, 0.2)
    b = D.rect(7.0, 3.0, L - 7.0, 18.6, 0.8)
    D.bosse(b - 0.5, 0.3, 0.3)
    D.eclairer(0.5, 0.7)
    D.user(g, 0.45, 0.8, 0.7)
    D.verre(v, g + 3, (0.115, 0.140, 0.145), 1.1)
    D.fissures(v, L * 0.36, H * 0.70, g + 4, 13, 10.0)
    m = _moteur(h, w, L, H, g + 5)
    D.a = P.meler(D.a, np.asarray(m) * 0.75, D.couv(b))
    for x in (1.0, L - 5.2):
        for y, c in ((10.0, (0.42, 0.06, 0.045)), (13.2, (0.60, 0.27, 0.06)), (16.4, (0.42, 0.06, 0.045))):
            d = D.rect(x, y, x + 4.2, y + 2.7, 0.4)
            D.peindre(d, c)
            D.trait(d, 0.22, (0.08, 0.08, 0.08))
    D.a = P.meler(D.a, (0.05, 0.05, 0.048), P.lisse(0.55, 0.95, P.bruit(h, w, D.k * 5, g + 7, 4) + 0.25 * (D.y < 22)) * 0.55)
    D.rayer(g, 14, 0.12, 9)
    return D.rendu()


def _siege_car(h, w, L, H, g):
    """Deux places vues de face : tissu à motif passé, têtières."""
    D = Dessin(h, w, L, H, (0.200, 0.215, 0.250))
    m = 0.5 + 0.5 * np.sin(D.x * 2.6) * np.sin(D.y * 2.6 + np.sin(D.x))
    D.a = P.meler(D.a, (0.325, 0.150, 0.130), P.lisse(0.62, 0.80, m) * 0.75)
    D.a = P.meler(D.a, (0.43, 0.38, 0.24), P.lisse(0.86, 0.95, 1 - m) * 0.55)
    for x0 in (0.3, L / 2 + 0.2):
        D.bosse(D.rect(x0, 0.2, x0 + L / 2 - 0.5, H - 0.3, 0.9), 0.8, 0.6)
        D.z -= 0.35 * np.exp(-((D.y - H * 0.70) / 0.4) ** 2)
    D.eclairer(0.6, 0.8)
    for x0 in (0.3, L / 2 + 0.2):
        D.peindre(D.rect(x0 + 0.6, H * 0.74, x0 + L / 2 - 1.1, H - 0.7, 0.5), (0.56, 0.54, 0.47), 0.8)
    return salir(D.a, g, 0.24)


def _glace_porte(h, w, L, H, g):
    """Vantail de porte : cadre pétrole, glace haute fendue."""
    D = Dessin(h, w, L, H, soleil(h, w, PETROLE, g, 0.35))
    v = D.rect(1.0, H * 0.38, L - 1.0, H - 1.4, 0.7)
    D.bosse(v, -0.4, 0.2)
    D.bosse(D.rect(1.2, 1.4, L - 1.2, H * 0.32, 0.5), -0.35, 0.3)
    D.eclairer()
    D.user(g, 0.4, 0.4, 0.4)
    D.verre(v, g + 2, (0.115, 0.140, 0.145), 1.1)
    D.fissures(v, L * 0.4, H * 0.66, g + 3, 11, 6.0)
    return D.rendu()


CAR_DROITE = panneau("car_droite", 144, 36, 2.5, _flanc_car(True), S=2, troue=True)
CAR_GAUCHE = panneau("car_gauche", 144, 36, 2.5, _flanc_car(False), S=2, troue=True)
FACE_CAR = panneau("face_car", 42, 38, 3.5, _face_car, S=2, troue=True)
ARRIERE_CAR = panneau("arriere_car", 42, 38, 3, _arriere_car, S=2)
SIEGE_CAR = panneau("siege_car", 13, 14, 4, _siege_car)
GLACE_PORTE = panneau("glace_porte", 7, 30, 3.5, _glace_porte)
for _i in (CAR_DROITE, CAR_GAUCHE, FACE_CAR):                        # le jour entre par les vitres brisées et la porte
    _i.ajour = True


# ==================================================================== autocar : formes
RANGS = (42, 57, 72, 87, 102, 117, 132)                                # rangées de sièges


def autocar_accidente(m):
    """Autocar abandonné où l'on entre par la porte avant : couloir libre, rangées de sièges, vitres brisées, capot moteur ouvert."""
    m.finition = dict(portee=13.0, dur=0.55, souder=True)
    for s, cx in ((-1, 6.6), (1, 41.4)):
        for d, l, a in ((32, 5.6, 2.2 if s < 0 else 0.5), (112, 8.0, 0.4)):
            roue(m, cx - s * (l - 5.6) / 2, 8.2 - a, Z(d), 8.2, l, s, FLANC_ROUTE, n=10, bande=BANDE_ROUTE)
    with m.t(rz=0.9, rx=0.5, pivot=(24, 8, Z(80))):
        _caisse_car(m)
    # collisions, droites : la caisse penche à peine. Marche de la porte à 6 points, plancher à 12, plafond à 43 : on y tient debout
    x0, x1, da, db = 3.0, 45.0, 3.0, 147.0
    for x, y, d0, X, Y, d1 in ((x0, 4, 20.6, x1, 12.2, db), (13, 4, da, x1, 12.2, 20.6), (x0, 4, da, 13, 12.2, 7.4), (x0, 0, 7.4, 13, 6.2, 20.6),      # plancher, marche
                               (x1 - 1.6, 12, da, x1, 43, db), (x0, 12, 20.6, x0 + 1.6, 43, db), (x0, 12, da - 1, x1, 43, 7.0), (x0, 12, db - 2, x1, 43, db),        # parois
                               (x0, 42.8, da + 2, x1, 45.6, db), (x0 + 2, 0, 102, x1 - 2, 8, 122), (x0 + 2, 0, 23, x1 - 2, 8, 41), (27, 12, 8.5, 43.6, 24, 28.8)):       # toit, essieux, poste de conduite
        m.solide(x, y, Z(d1), X, Y, Z(d0))
    for k, d in enumerate(RANGS):
        for s in (-1, 1):
            if (k, s) not in ((2, 1), (5, -1)):
                a = (4.4, 16.4) if s < 0 else (31.6, 43.6)
                m.solide(a[0], 12.2, Z(d), a[1], 18.4, Z(d - 8.4))
                m.solide(a[0], 12.2, Z(d + 2.6), a[1], 30, Z(d))


def _caisse_car(m):
    x0, x1, da, db, y0, y1, yt = 3.0, 45.0, 3.0, 147.0, 8.0, 42.0, 45.6
    iv, som, e = IVOIRE, (0.56, 0.56, 0.54), 4.4
    fl = lambda s: CAR_DROITE if s < 0 else CAR_GAUCHE
    # flancs, dehors et dedans ; pans coupés du toit
    for s in (-1, 1):
        x = x0 if s < 0 else x1
        ax = (2, Z(da), Z(db), 1, y0, y0 + 36)
        q = [(x, y0, Z(da + 1)), (x, y0, Z(db)), (x, y1, Z(db)), (x, y1, Z(da + 2.6))]
        m.pan(q if s > 0 else [q[1], q[0], q[3], q[2]], fl(s), ax)
        xi = x - s * 1.1
        i = [(xi, 12.2, Z(da + 1)), (xi, 12.2, Z(db - 1)), (xi, y1, Z(db - 1)), (xi, y1, Z(da + 4))]
        if not m.niveau:
            m.pan([i[1], i[0], i[3], i[2]] if s > 0 else i, fl(s), ax, teinte=som, libre=True)
        c = [(x, y1, Z(da + 2.6)), (x, y1, Z(db)), (x - s * e, yt, Z(db)), (x - s * e, yt, Z(da + 7))]
        m.q(c if s > 0 else [c[1], c[0], c[3], c[2]], TOLE, iv)
    # toit et trappes
    mi = Z((da + db) / 2)
    for za, zb, u0, u1 in ((Z(da + 7), mi, 0, 1), (mi, Z(db), 1, 0)):
        m.q([(x0 + e, yt, za), (x1 - e, yt, za), (x1 - e, yt, zb), (x0 + e, yt, zb)], TOIT_SEMI, (1.0, 0.97, 0.90),
            uv=[TOIT_SEMI.abs(u, v) for u, v in ((u0, 0), (u0, 1), (u1, 1), (u1, 0))])
    for d in (44, 104) if m.niveau < 2 else ():
        m.b(18, yt, Z(d + 11), 30, yt + 1.5, Z(d), TOLE_USEE, sauf="b", teinte=(0.55, 0.54, 0.49))
    # avant : bas, pare-brise incliné, bandeau
    PR = [(3.8, 8.0), (2.4, 13.0), (2.6, 22.0), (5.6, 42.0), (10.0, yt)]
    ax = (0, x0, x1, 1, 8.0, 46.0)
    for (d0, a), (d1, b) in zip(PR, PR[1:]):
        xb = x0 if b < yt else x0 + e
        m.pan([(x0, a, Z(d0)), (x1, a, Z(d0)), (x1 - (xb - x0), b, Z(d1)), (xb, b, Z(d1))], FACE_CAR, ax)
    with m.t(rz=6, pivot=(x1, 6, 0)):                                # pare-chocs qui pend d'un côté
        m.b(3.6, 5.0, Z(4.8), 44.6, 9.0, Z(1.4), TOLE_USEE, teinte=(0.30, 0.305, 0.31), sauf="" if not m.niveau else "a")
    # arrière, capot moteur relevé
    m.pan([(x1, y0, Z(db)), (x0, y0, Z(db)), (x0, y1, Z(db)), (x1, y1, Z(db))], ARRIERE_CAR, (0, x1, x0, 1, 8.0, 46.0))
    m.pan([(x1, y1, Z(db)), (x0, y1, Z(db)), (x0 + e, yt, Z(db)), (x1 - e, yt, Z(db))], ARRIERE_CAR, (0, x1, x0, 1, 8.0, 46.0))
    with m.t(0, 26.6, Z(db + 0.2), rx=62):
        m.b(10, -14.6, -0.9, 38, 0, 0, TOLE_USEE, teinte=PETROLE)
    m.b(4.4, 4.6, Z(db + 2.6), 43.6, 8.8, Z(db - 0.4), TOLE_USEE, teinte=(0.30, 0.305, 0.31), sauf="f")
    # dessous
    m.q([(x0, y0, Z(db)), (x1, y0, Z(db)), (x1, y0, Z(da + 2)), (x0, y0, Z(da + 2))], TOLE, (0.17, 0.165, 0.155))
    for d in (32, 112) if not m.niveau else ():
        m.b(10, 6, Z(d + 1.8), 38, 9.4, Z(d - 1.8), TOLE, sauf="gdh", teinte=(0.17, 0.165, 0.155))
    if m.niveau:
        # de loin, on ne voit dans les fenêtres qu'un fond sombre
        for s in (-1, 1):
            x = x0 + 1.4 if s < 0 else x1 - 1.4
            q = [(x, 10, Z(da + 5)), (x, 10, Z(db - 2)), (x, y1, Z(db - 2)), (x, y1, Z(da + 5))]
            m.q(q if s > 0 else [q[1], q[0], q[3], q[2]], TISSU, (0.15, 0.15, 0.145))
        m.q([(x0 + 1, 12, Z(8.5)), (x1 - 1, 12, Z(8.5)), (x1 - 1, y1, Z(8.5)), (x0 + 1, y1, Z(8.5))], TISSU, (0.15, 0.15, 0.145))
        return
    # dedans : plancher, plafond, cloison du fond, rangées de deux places de chaque côté du couloir
    for a, b, d0, d1 in ((x0 + 1, x1 - 1, 20.2, db - 1), (13, x1 - 1, da + 4, 20.2)):
        m.q([(a, 12.2, Z(d0)), (b, 12.2, Z(d0)), (b, 12.2, Z(d1)), (a, 12.2, Z(d1))], NOIR, (1.9, 1.85, 1.75), libre=True)
    # marche de la porte : plateau de tôle, contremarches, nez jaune
    g = (1.7, 1.65, 1.55)
    m.b(x0 + 0.3, 5.2, Z(20.2), 13, 6.2, Z(7.3), TOLE_USEE, teinte=(0.34, 0.34, 0.33), h=LARMEE, sauf="d")
    m.q([(13, 6.2, Z(20.2)), (13, 6.2, Z(7.3)), (13, 12.2, Z(7.3)), (13, 12.2, Z(20.2))], NOIR, g, libre=True)
    for d in (7.3, 20.2):
        m.q([(x0 + 0.3, 6.2, Z(d)), (13, 6.2, Z(d)), (13, 12.2, Z(d)), (x0 + 0.3, 12.2, Z(d))], NOIR, g, double=True, libre=True)
    m.q([(13, 12.26, Z(7.3)), (13.9, 12.26, Z(7.3)), (13.9, 12.26, Z(20.2)), (13, 12.26, Z(20.2))], TOLE_USEE, (0.62, 0.50, 0.15), libre=True)
    m.q([(x0 + 0.8, y1 - 0.2, Z(db - 1)), (x1 - 0.8, y1 - 0.2, Z(db - 1)), (x1 - 0.8, y1 - 0.2, Z(da + 5)), (x0 + 0.8, y1 - 0.2, Z(da + 5))], TISSU, (0.80, 0.76, 0.67), libre=True)
    m.q([(x0 + 1, 12.2, Z(db - 1.2)), (x1 - 1, 12.2, Z(db - 1.2)), (x1 - 1, y1, Z(db - 1.2)), (x0 + 1, y1, Z(db - 1.2))], TISSU, (0.40, 0.375, 0.325), libre=True)
    for k, d in enumerate(RANGS):
        for s in (-1, 1):
            a = (4.4, 16.8) if s < 0 else (31.2, 43.6)
            if (k, s) in ((2, 1), (5, -1)):
                continue                                             # sièges arrachés
            with m.t(0, 12.2, Z(d), rx=-9 if (k, s) != (4, 1) else 34):      # l'un est rabattu vers l'avant
                m.b(a[0], 3.6, -1.9, a[1], 18.6, 0.2, NOIR, teinte=(1.9, 1.95, 2.1), sauf="bgd", f=SIEGE_CAR, libre=True)
            m.b(a[0], 15.4, Z(d), a[1], 18.4, Z(d - 8.4), SKAI, sauf="ab" + ("g" if s < 0 else "d"), teinte=(0.20, 0.21, 0.245), libre=True)
            x = (a[1] - 1.4) if s < 0 else a[0]
            m.b(x, 12.2, Z(d - 1), x + 1.4, 15.4, Z(d - 7), TOLE, sauf="hba", teinte=(0.25, 0.25, 0.25), libre=True)
    # poste de conduite, valises dans le couloir
    m.b(27, 14, Z(13.5), 43.6, 23, Z(8.5), NOIR, sauf="bf", teinte=(1.4, 1.4, 1.4), libre=True)
    with m.t(35.5, 25.4, Z(16.4), rx=-38):
        m.q([(-4.6, -4.6, 0), (4.6, -4.6, 0), (4.6, 4.6, 0), (-4.6, 4.6, 0)], VOLANT, double=True, libre=True)
    m.b(31.4, 12.2, Z(28.6), 39.8, 18.4, Z(20.4), SKAI, sauf="b", teinte=(0.17, 0.17, 0.18), libre=True)
    m.b(31.4, 18.4, Z(28.8), 39.8, 31.5, Z(26.6), SKAI, sauf="b", teinte=(0.17, 0.17, 0.18), libre=True)
    with m.t(24.4, 12.2, Z(50), ry=22):
        m.b(-3.4, 0, -5.2, 3.4, 3.0, 5.2, SKAI, sauf="b", teinte=(0.36, 0.20, 0.13), libre=True)
    with m.t(23.4, 12.2, Z(96), ry=-35):
        m.b(-4.4, 0, -1.8, 4.4, 7.4, 1.8, SKAI, sauf="b", teinte=(0.16, 0.25, 0.27), libre=True)
    # porte : un vantail pend dehors ; rétroviseur
    q = [(x0 - 0.3, 9.2, Z(15.6)), (x0 - 2.3, 9.6, Z(9.4)), (x0 - 1.7, 39.0, Z(9.8)), (x0 - 0.2, 39.4, Z(15.8))]
    m.pan([q[1], q[0], q[3], q[2]], GLACE_PORTE, (2, Z(9), Z(16), 1, 9, 39.5), double=True)
    m.tube([(x1 - 1, 38, Z(6.5)), (x1 + 1.4, 39.6, Z(3.8)), (x1 + 1.4, 36.5, Z(3.4))], 0.36, NOIR, 3)
    m.b(x1 - 0.8, 28.6, Z(4.0), x1 + 2.4, 36.6, Z(2.6), NOIR, teinte=(1.5, 1.5, 1.5), a=CHROME)


SEMI = [("_tracteur", (0, 0, 0), (4, 3, 4), None), ("_avant", (0, 0, 4), (4, 3, 5), None), ("_arriere", (0, 0, 9), (4, 3, 5), (1, 0, 2))]
CAR = [("_avant", (0, 0, 0), (3, 3, 5), None), ("_arriere", (0, 0, 5), (3, 3, 5), None)]
GRANDS = [(semi_remorque_couche, "semi_remorque_couche", (4, 3, 14), SEMI, dict(rendu="cutout_mipped", son="metal")),
          (autocar_accidente, "autocar_accidente", (3, 3, 10), CAR, dict(rendu="cutout_mipped", son="metal"))]

vehicules.ranger()
