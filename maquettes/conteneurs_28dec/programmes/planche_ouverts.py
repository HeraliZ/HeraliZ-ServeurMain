"""Conteneurs qui restent ouverts une fois fouillés (28/12, demande du propriétaire) : planche fermé / ouvert, avec les vrais programmes des modèles du jeu
(modules/monde/outils/rue2), dont seuls les angles des portes et des couvercles changent. Rendu calculé, pas une capture du jeu. Rien n'est installé.

    python maquettes/conteneurs_28dec/programmes/planche_ouverts.py"""
import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

R = Path(__file__).resolve().parents[3]; RUE = R / "modules/monde/outils/rue2"
sys.path[:0] = [str(RUE), str(RUE.parent / "meubles")]
import outils_rue2  # noqa: E402,F401
import atelier_meubles as A  # noqa: E402

A.ombres = lambda m, **k: {}                                    # pas de carte graphique ici : l'ombre est calculée plus bas


def variante(programme, nom, changements):
    """Le modèle « nom » du programme, avec quelques nombres changés dans sa source (portes, couvercles)."""
    s = (RUE / programme).read_text(encoding="utf-8"); i = s.index('@meuble("%s"' % nom); j = s.find("\n@meuble(", i + 5); j = len(s) if j < 0 else j; bloc = s[i:j]
    for a, b in changements:
        assert a in bloc, (nom, a); bloc = bloc.replace(a, b)
    esp = {"__name__": "variante", "__file__": str(RUE / programme)}; exec(compile(s[:i] + bloc + s[j:], programme, "exec"), esp); return A.FACES[nom]()


def voiture(ouverte):
    import vehicules as V
    class B(V.Auto):
        def monter(self):
            vraie = self.q; x0, x1, L = self.G["x"][:3]; b, B_ = self.b, self.B; ya = b(x1)
            def q(pts, p, *a, **k):
                xs, ys = [t[0] for t in pts], [t[1] for t in pts]
                if max(xs) <= L + 0.01 and min(ys) > ya - 0.5 and min(xs) >= x0 and max(ys) < 10.7: return None          # dessus de la malle : posé à part
                return vraie(pts, p, *a, **k)
            self.q = q; super().monter(); self.q = vraie; w = B_ - 1.4; bas = 4.2; e = 0.02
            def feutre(T): V.tissu(T, "#2b2b2e", 5, 0.05, 0.3); T.ombre_bord(0.35, 1.5)
            def bord(T): self.laque(T); T.c *= 0.8
            X0, X1 = x0 + 0.6, L; yb = lambda x: b(x) - 0.05 if x > x1 else b(x1) - 0.2
            if ouverte:
                q = vraie; X0i = X0 + 0.5; X1i = X1 - 0.5
                q([(X0i, bas, -w), (X1i, bas, -w), (X1i, bas, w), (X0i, bas, w)], feutre, D=2)
                q([(X1i, yb(X1), -w), (X1i, yb(X1), w), (X1i, bas, w), (X1i, bas, -w)][::1], feutre, D=2, double=True); q([(X0i, yb(X0), w), (X0i, yb(X0), -w), (X0i, bas, -w), (X0i, bas, w)], feutre, D=2, double=True)
                for s in (-1, 1): q([(X0i, yb(X0), w * s), (X1i, yb(X1), w * s), (X1i, bas, w * s), (X0i, bas, w * s)], feutre, D=2, double=True); q([(X0, yb(X0), w * s), (X1, yb(X1), w * s), (X1, yb(X1), B_ * s), (X0, yb(X0), (B_ - 1.4) * s)][:: s], bord, D=2, double=True)
            # capot de malle : fermé à plat, ouvert levé autour de la lunette
            t = math.radians(68 if ouverte else 0); piv = (X1, b(X1) + e)
            def tour(x, y): dx, dy = x - piv[0], y - piv[1]; return piv[0] + dx * math.cos(t) + dy * math.sin(t), piv[1] - dx * math.sin(t) + dy * math.cos(t)
            pts = [(X0, yb(X0) + e, -w), (X1, b(X1) + e, -w), (X1, b(X1) + e, w), (X0, yb(X0) + e, w)]; T3 = [(*tour(x, y), z) for x, y, z in pts]
            def tole(T): self.laque(T); T.mettre(np.abs(T.rect(0.6, 0.6, T.w - 0.6, T.h_ - 0.6)) - 0.12, "#141516", 0.55)
            def dessous(T): self.laque(T); T.c *= 0.55; T.mettre(np.abs(T.rect(2, 2, T.w - 2, T.h_ - 2, 1.0)) - 0.3, "#141516", 0.7)
            vraie(T3, tole, D=2.6); vraie([(x, y - 0.25, z) for x, y, z in T3[::-1]], dessous, D=2.2); return self
    o = A.Meuble("voiture_" + str(ouverte), (1, 1, 1), matiere="metal"); v = B(o, "#7c372f", "berline", "ssssss", g=2031, centre=(7.5, 0, 7.5)); v.monter().finir((0, 0, 0, 0))
    if ouverte: v.bagage = None; malle_pleine(o, v)
    return o


def malle_pleine(o, v):
    """Coffre vide de butin : un cric et une couverture restent, pour qu'on lise « déjà fouillé »."""
    import vehicules as V
    x0, x1, L = v.G["x"][:3]; q = v.q
    def couv(T): V.tissu(T, "#6a5a3f", 9, 0.05, 0.4)
    x, y = x0 + 2.2, 4.3; q([(x, y + 0.9, -6.5), (x + 2.6, y + 0.9, -6.5), (x + 2.6, y + 0.9, -1.0), (x, y + 0.9, -1.0)], couv, D=2); q([(x, y + 0.9, -1.0), (x, y + 0.9, -6.5), (x, y, -6.5), (x, y, -1.0)][::-1], couv, D=2, double=True)


# ------------------------------------------------------------------------------------------------ rendu
def quads(m):
    P = A.Planche(m.nom, [m], 1024).peindre(); W, H = m.taille; return [(p, n, uv * (W, H), l) for p, n, uv, l in m.quads()], P.img.astype(np.float32) / 255


def tracer(Q, img, proj, W, H, couleur=True):
    z = np.full((H, W), 1e9, np.float32); c = np.zeros((H, W, 3), np.float32); nn = np.zeros((H, W, 3), np.float32); pp = np.zeros((H, W, 3), np.float32); ok = np.zeros((H, W), bool)
    for p, n, uv, _ in Q:
        s, d = proj(p); 
        for t in ((0, 1, 2), (0, 2, 3)):
            a, b, e = s[list(t)]; ar = (b[0] - a[0]) * (e[1] - a[1]) - (b[1] - a[1]) * (e[0] - a[0])
            if ar <= 1e-6: continue                                                # face vue de dos (ou nulle)
            x0, x1, y0, y1 = max(0, int(min(a[0], b[0], e[0]))), min(W - 1, int(max(a[0], b[0], e[0])) + 1), max(0, int(min(a[1], b[1], e[1]))), min(H - 1, int(max(a[1], b[1], e[1])) + 1)
            if x0 > x1 or y0 > y1: continue
            X, Y = np.meshgrid(np.arange(x0, x1 + 1) + .5, np.arange(y0, y1 + 1) + .5); u = ((b[0] - X) * (e[1] - Y) - (b[1] - Y) * (e[0] - X)) / ar; v = ((e[0] - X) * (a[1] - Y) - (e[1] - Y) * (a[0] - X)) / ar; w = 1 - u - v; m = (u >= -1e-4) & (v >= -1e-4) & (w >= -1e-4)
            if not m.any(): continue
            i = 1 / d[list(t)]; iz = u * i[0] + v * i[1] + w * i[2]; Z = 1 / iz; k = np.stack([u * i[0], v * i[1], w * i[2]], -1) / iz[..., None]; q = k @ uv[list(t)]
            col = img[np.clip(q[..., 1].astype(int), 0, img.shape[0] - 1), np.clip(q[..., 0].astype(int), 0, img.shape[1] - 1)]; s_ = (slice(y0, y1 + 1), slice(x0, x1 + 1)); m &= (Z < z[s_]) & (col[..., 3] > .5)
            z[s_][m] = Z[m]; ok[s_][m] = True
            if couleur: c[s_][m] = col[m][:, :3]; nn[s_][m] = n; pp[s_][m] = (k @ p[list(t)])[m]
    return z, c, nn, pp, ok


def rendre(m, W=620, H=560, yaw=32, pitch=17, ss=2):
    Q, img = quads(m); P = np.concatenate([q[0] for q in Q]); lo, hi = P.min(0), P.max(0); return dessin(Q, img, lo, hi, W, H, yaw, pitch, ss)


def dessin(Q, img, lo, hi, W, H, yaw, pitch, ss):
    ctr = (lo + hi) / 2; W, H = W * ss, H * ss; ya, pi = math.radians(yaw), math.radians(pitch); av = -np.array([math.sin(ya) * math.cos(pi), math.sin(pi), math.cos(ya) * math.cos(pi)]); dr = np.cross(av, [0, 1, 0]); dr /= np.linalg.norm(dr); ha = np.cross(dr, av); ray = np.linalg.norm(hi - lo) / 2; dist = ray * 3.6; f = 0.96 * min(W, H) / 2 / (ray / dist)
    oeil = ctr - av * dist
    def proj(p): q = p - oeil; d = q @ av; return np.stack([W / 2 + f * (q @ dr) / d, H / 2 - f * (q @ ha) / d], 1), d
    # sol
    g = ray * 1.45; sol = np.array([(-g, 0, -g), (g, 0, -g), (g, 0, g), (-g, 0, g)], float) + [ctr[0], lo[1] - .02, ctr[2]]; gris = np.ones((4, 4, 4), np.float32); gris[..., :3] = (.33, .34, .33)
    z, c, n, p, ok = tracer(Q, img, proj, W, H); zs, cs, ns, ps, oks = tracer([(sol, np.array([0, 1., 0]), np.zeros((4, 2)), 0)], gris, proj, W, H); k = oks & (zs < z); c[k], n[k], p[k] = cs[k], ns[k], ps[k]; vu = ok | oks
    # ombres douces : 26 directions du ciel
    som = np.zeros((H, W)); poids = np.zeros((H, W)); N = 26; ga = math.pi * (3 - math.sqrt(5)); T = 256; r2 = ray * 1.25; pt, nm = p[vu], n[vu]
    for i in range(N + 1):
        if i < N: y = 1 - (i + .5) / N; r = math.sqrt(1 - y * y); d = np.array([math.cos(ga * i) * r, y, math.sin(ga * i) * r]); w0 = 1.0
        else: d = np.array([-.35, .75, .6]); d /= np.linalg.norm(d); w0 = 11.0
        ex = np.cross([0, 1, .01], d); ex /= np.linalg.norm(ex); ey = np.cross(d, ex)
        def pr(q, ex=ex, ey=ey, d=d): e = q - ctr; return np.stack([T / 2 + (e @ ex) / r2 * T / 2, T / 2 - (e @ ey) / r2 * T / 2], 1), r2 * 2 - (e @ d)
        Z = tracer([(a, b, u, l) for a, b, u, l in Q] + [(a[::-1], b, u[::-1], l) for a, b, u, l in Q], img, pr, T, T, False)[0]; s, dd = pr(pt + nm * .25); ix, iy = s[:, 0].astype(int), s[:, 1].astype(int); m = (ix >= 0) & (iy >= 0) & (ix < T) & (iy < T); lu = np.ones(len(pt)); lu[m] = dd[m] <= Z[iy[m], ix[m]] + .45
        co = np.clip(nm @ d, 0, 1) * w0; som[vu] += lu * co; poids[vu] += co + (0.35 if i < N else 0)
    L = np.where(vu, .30 + 1.05 * som / np.maximum(poids, 1e-6), 1); face = 0.86 + .14 * n[..., 1]; o = np.where(vu[..., None], c * (L * face)[..., None], (.075, .083, .095)); bord = np.clip((np.hypot(p[..., 0] - ctr[0], p[..., 2] - ctr[2]) - ray * 0.95) / (ray * 0.45), 0, 1); fond = np.array((.075, .083, .095)); k = vu & ~(ok & (z <= zs)); o = np.where(k[..., None], o * (1 - bord[..., None]) + fond * bord[..., None], o)
    im = Image.fromarray((np.clip(o, 0, 1) ** (1 / 1.12) * 255).astype(np.uint8)); return im.resize((W // ss, H // ss), Image.LANCZOS)


def main():
    F = R / "modules/noyau/src/client/resources/assets/heraliz_noyau/font"; g, t = (lambda s: ImageFont.truetype(str(F / "dmsans_bold.ttf"), s)), (lambda s: ImageFont.truetype(str(F / "dmsans_bold.ttf"), s))
    drap = 'bande(o, [(10.0, 13.6, 5.4)'
    L = [("Voiture : le coffre se lève", lambda x: voiture(x), dict(yaw=212 - 180 + 0, pitch=20), "une malle vide reste levée"),
         ("Armoire", lambda x: variante("conteneurs.py", "t2_armoire", [("ry=55", "ry=%d" % (112 if x else 0))] + ([] if x else [(drap, 'if False: ' + drap)])), dict(yaw=24, pitch=10), ""),
         ("Réfrigérateur", lambda x: variante("conteneurs_2.py", "t2_frigo", [("ry=17", "ry=%d" % (108 if x else 0))]), dict(yaw=-24, pitch=10), ""),
         ("Coffre de pick-up", lambda x: variante("conteneurs_9.py", "t3_coffre_pickup", [("rx=-11", "rx=%d" % (-82 if x else 0))]), dict(yaw=24, pitch=24), ""),
         ("Malle", lambda x: variante("conteneurs.py", "t2_malle", [("rx=-9.5", "rx=%d" % (-80 if x else 0))]), dict(yaw=24, pitch=22), "")]
    W, H = 440, 420; o = Image.new("RGB", (40 + len(L) * (W + 12), 150 + 2 * (H + 46)), (19, 21, 24)); D = ImageDraw.Draw(o); D.text((20, 14), "Conteneurs qui montrent qu'ils ont été fouillés", font=g(34), fill=(240, 240, 240)); D.text((20, 60), "En haut : plein, fermé. En bas : fouillé, il reste ouvert jusqu'à ce qu'il se remplisse. Rendus calculés avec les vrais modèles du jeu (pas des captures).", font=t(19), fill=(165, 170, 180))
    for i, (nom, f, v, _) in enumerate(L):
        x = 20 + i * (W + 12)
        ms = [f(False), f(True)]; Qs = [quads(m) for m in ms]; P = np.concatenate([q[0] for Q, _ in Qs for q in Q]); lo, hi = P.min(0), P.max(0)
        for j, (Q, img) in enumerate(Qs): o.paste(dessin(Q, img, lo, hi, W, H, v["yaw"], v["pitch"], 2), (x, 104 + j * (H + 46)))
        D.text((x + 8, 104 + H + 6), nom, font=g(21), fill=(245, 200, 90)); D.text((x + 8, 104 + 2 * H + 52), "%d faces fermé, %d ouvert" % (ms[0].compte(), ms[1].compte()), font=t(18), fill=(200, 205, 212)); print(nom, ms[0].compte(), ms[1].compte(), flush=True)
    o.save(R / "maquettes/conteneurs_28dec/conteneurs_ouverts.jpg", quality=90)


if __name__ == "__main__": main()
