"""Reprise fidèle des tenues d'aujourd'hui (24/12) : mêmes formes, mêmes couleurs, mêmes accessoires. On relit le modèle et l'image du dépôt, on
adoucit les arêtes, on retire les faces que personne ne voit, on fait passer les petits pavés plats dans l'image, puis on moule une image neuve :
couleur d'origine nettoyée et agrandie, vraie matière, coutures en relief, ombres douces."""
import json, re, math
import numpy as np
from PIL import Image
from coupe import *
from coupe import _p
import monter as mo, matieres as mt
from matieres import M, hx, lisse, mix
from voir import AVANT, pave_mc, euler
K = 3                                                              # agrandissement de l'ancienne image

MEMBRE = {"right_arm": "left_arm", "right_leg": "left_leg"}
CORPS = {"head": ((-4, -8, -4), (4, 0, 4)), "body": ((-4, 0, -2), (4, 12, 2)), "right_arm": ((-3, -2, -2), (1, 10, 2)), "left_arm": ((-1, -2, -2), (3, 10, 2)), "right_leg": ((-2, 0, -2), (2, 12, 2)), "left_leg": ((-2, 0, -2), (2, 12, 2))}
def boite_quads(a, b): return [q for q, _, _ in pave_mc(a, np.array(b, float) - a, 0, 0, 64, 64)]

class Elem:
    """Un pavé ou une famille de surfaces du modèle d'origine."""
    def __init__(s, nom, part, quads, uv, pave=None, detail=False, groupe=None, lueur=False): s.nom, s.part, s.quads, s.uv, s.pave, s.detail, s.groupe, s.lueur = nom, part, quads, uv, pave, detail, groupe, lueur

class Ancienne:
    def __init__(s, tenue):
        s.tenue = tenue; s.pieces = {}; s.img = None
        for f in sorted((AVANT / "armor" / tenue).glob("*.json")):
            d = json.loads(f.read_text()); s.d = d; tw, th = d["texture_size"]
            if s.img is None: s.img = np.asarray(Image.open(AVANT / d["texture"].split(":")[1]).convert("RGBA"), np.float32) / 255; s.H, s.W = s.img.shape[:2]
            E = []; fam = {}
            for part, cs in d.get("parts", {}).items():
                for c in cs:
                    M_ = euler(c["rotation"]) if "rotation" in c else np.eye(3); o = np.array(c.get("origin", (0, 0, 0)), float); a = np.array(c["from"], float); t = np.array(c["size"], float); Q, U = [], []
                    for q, uv, _ in pave_mc(a, t, *[int(x) for x in c["uv"]], tw, th, c["faces"]): Q.append((q - o) @ M_.T + o); U.append(uv)
                    E.append(Elem(c["name"], part, Q, U, ((a + t / 2 - o) @ M_.T + o, t / 2, M_), bool(c.get("detail")), c.get("group")))
            for part, cs in d.get("faces", {}).items():
                for c in cs:
                    q = np.array(c["v"], float).reshape(4, 3); u = np.array(c["uv"], float); uv = np.array([(u[0], u[1]), (u[0] + u[2], u[1]), (u[0] + u[2], u[1] + u[3]), (u[0], u[1] + u[3])]) / (tw, th)
                    k = (part, re.sub(r"(_-?\d+)+$|(?<=tr_[hbdg])\d+$", "", c["name"]), c.get("group"), bool(c.get("glow")))
                    if k not in fam: fam[k] = Elem(k[1], part, [], [], None, bool(c.get("detail")), c.get("group"), bool(c.get("glow"))); E.append(fam[k])
                    fam[k].quads.append(q); fam[k].uv.append(uv)
            s.pieces[f.stem] = (d, E)
        s.pix, s.deb, s.dim, s.n = [], {}, {}, 0
    def tuile(s, uv, arrondir=False):
        """Image nettoyée et agrandie d'une face, rangée une fois."""
        u0, v0 = uv.min(0) * (s.W, s.H); u1, v1 = uv.max(0) * (s.W, s.H); k = (round(u0), round(v0), round(u1), round(v1))
        if k not in s.deb:
            x0, y0 = min(k[0], s.W - 1), min(k[1], s.H - 1); t = np.ascontiguousarray(s.img[y0:max(k[3], y0 + 1), x0:max(k[2], x0 + 1)]); h, w = t.shape[:2]; o = np.empty((h * K, w * K, 3), F)
            if (s.arrondir or arrondir) and min(w, h) > 4: z = np.pad(t[..., :3], ((1, 1), (1, 1), (0, 0)), mode="edge"); q = (z[1:-1, 1:-1] * 4 + (z[:-2, 1:-1] + z[2:, 1:-1] + z[1:-1, :-2] + z[1:-1, 2:]) * 2 + z[:-2, :-2] + z[2:, 2:] + z[:-2, 2:] + z[2:, :-2]) / 16; t = np.concatenate([q, t[..., 3:]], -1).astype(F)
            L.nettoyer(w, h, _p(np.ascontiguousarray(t[..., :3])), ctypes.c_float(s.sr), s.passes, K, s.chocs, _p(o)); al = np.repeat(np.repeat(t[..., 3:], K, 0), K, 1); s.pix.append(np.concatenate([o, al], -1).reshape(-1, 4)); s.deb[k] = s.n; s.dim[k] = (w * K, h * K); s.n += w * h * K * K
        return s.deb[k], *s.dim[k]
    sr, passes, chocs, arrondir = .055, 1, 7, False
    def lecteur(s, e):
        """fonction (P, N) -> couleur d'origine (n x 4) : la face d'origine la plus proche, tournée du même côté."""
        Q = np.array(e.quads); n = -np.cross(Q[:, 1] - Q[:, 0], Q[:, 3] - Q[:, 0]) - np.cross(Q[:, 3] - Q[:, 2], Q[:, 1] - Q[:, 2]); n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-9
        if e.pave: c = e.pave[0]; n = np.where((((Q.mean(1) - c) * n).sum(1) < 0)[:, None], -n, n)
        T = [s.tuile(u, bool(e.pave is None and re.search(r"coque|calotte|ssh|casque|bandana|cheche", e.nom)) or bool(re.search(r"^bandana", e.nom))) for u in e.uv]; deb, tw, th = (np.array(x) for x in zip(*T)); sens = []
        for u in e.uv:                                             # place des coins dans l'image : a va de coin 0 à 1, b de coin 0 à 3
            lo, hi = u.min(0), u.max(0); sens.append([(u[k] - lo) / np.maximum(hi - lo, 1e-9) for k in range(4)])
        sens = np.array(sens)
        Qc, nc, sc = np.ascontiguousarray(Q.reshape(-1, 12), F), np.ascontiguousarray(n, F), sens.astype(F); deb, tw, th = deb.astype(np.int32), tw.astype(np.int32), th.astype(np.int32)
        def f(P, N):
            m = len(P); A = np.empty((m, 2), F); I = np.empty(m, np.int32); L.proche(m, _p(np.ascontiguousarray(P, F)), _p(np.ascontiguousarray(N, F)), len(Qc), _p(Qc), _p(nc), _p(I), _p(A))
            a, b = A[:, :1], A[:, 1:]; S_ = sc[I]; uv = S_[:, 0] * (1 - a) * (1 - b) + S_[:, 1] * a * (1 - b) + S_[:, 2] * a * b + S_[:, 3] * (1 - a) * b; o = np.empty((m, 4), F)
            if not isinstance(s.pix, np.ndarray): s.pix = np.ascontiguousarray(np.concatenate(s.pix), F)
            if moy is None and doux: px = s.pix; moyennes()
            L.lire(m, _p(s.pix), _p(np.ascontiguousarray(deb[I])), _p(np.ascontiguousarray(tw[I])), _p(np.ascontiguousarray(th[I])), _p(np.ascontiguousarray(uv[:, 0], F)), _p(np.ascontiguousarray(uv[:, 1], F)), _p(o))
            if doux:
                d = np.exp(-((P[:, None, :] - cen[None]) ** 2).sum(2) / (2 * 1.35 ** 2)) * poids[None] + 1e-9; o[:, :3] = np.clip(o[:, :3] * ((d @ moy / d.sum(1, keepdims=True)) / np.maximum(moy[I], .02)), 0, 1)
            return o
        moy, cen, poids = None, Q.mean(1), np.array([np.linalg.norm(np.cross(q[1] - q[0], q[3] - q[0])) + .05 for q in Q]); doux = e.pave is None and len(Q) >= 8 and re.search(r"coque|calotte|dome|visiere(?!_)|casque|ssh|plateau", e.nom)
        def moyennes():
            nonlocal moy
            moy = np.array([np.median(s.pix[d_:d_ + a_ * b_, :3], 0) for d_, a_, b_ in zip(deb, tw, th)], F)
        return f

# ---------------------------------------------------------------- faces vues, fusion des facettes presque plates
def visibles(quads, gene, corps, seuil=.05, n=4, nr=26):
    """Part de ciel vue par chaque quadrilatère (gene : tout ce qui peut cacher, corps compris)."""
    if not len(quads): return np.zeros(0)
    g = (np.arange(n) + .5) / n; s, t = (x.ravel() for x in np.meshgrid(g, g)); P, N, S_ = [], [], []
    for i, q in enumerate(quads):
        nn = -np.cross(q[1] - q[0], q[3] - q[0]) - np.cross(q[3] - q[2], q[1] - q[2]); nn /= np.linalg.norm(nn) + 1e-9
        P.append(q[0] + s[:, None] * (q[1] - q[0]) + t[:, None] * (q[3] - q[0]) + (s * t)[:, None] * (q[0] - q[1] + q[2] - q[3])); N.append(np.repeat(nn[None], len(s), 0)); S_.append(np.full(len(s), i))
    G = np.array(list(quads) + list(gene) + list(corps), F).reshape(-1, 12); P, N, S_ = np.concatenate(P).astype(F), np.concatenate(N).astype(F), np.concatenate(S_).astype(np.int32); v = np.empty(len(P), F)
    L.voir(len(P), _p(np.ascontiguousarray(P)), _p(np.ascontiguousarray(N)), len(G), _p(np.ascontiguousarray(G)), _p(S_), ctypes.c_float(60), nr, _p(v)); return v.reshape(len(quads), -1).max(1) * .5 + v.reshape(len(quads), -1).mean(1) * .5
def fusionner(Q, tol=.10, angle=24):
    """Réunit deux quadrilatères voisins tant que la forme bouge de moins de tol (les normales douces gardent l'arrondi)."""
    Q = [np.array(q, float) for q in Q]; ca = math.cos(math.radians(angle)); no = lambda q: norm(-np.cross(q[1] - q[0], q[3] - q[0]) - np.cross(q[3] - q[2], q[1] - q[2]))
    while True:
        cle = lambda p: tuple(np.round(p * 50).astype(int)); A = {}
        for i, q in enumerate(Q):
            for k in range(4):
                if np.linalg.norm(q[k] - q[(k + 1) % 4]) > .02: A.setdefault(tuple(sorted((cle(q[k]), cle(q[(k + 1) % 4])))), []).append((i, k))
        best = None
        for l in A.values():
            if len(l) != 2: continue
            (i, a), (j, b) = l
            if i == j: continue
            p, q = Q[i], Q[j]
            if no(p) @ no(q) < ca: continue
            # bord commun : p[a], p[a+1] ; q[b], q[b+1] à l'envers
            r = [p[(a + 2) % 4], p[(a + 3) % 4], q[(b + 2) % 4], q[(b + 3) % 4]]; d = 0
            for m, u, v in ((p[a], r[1], r[2]), (p[(a + 1) % 4], r[0], r[3])): w = v - u; d = max(d, np.linalg.norm((m - u) - w * np.clip((m - u) @ w / (w @ w + 1e-9), 0, 1)))
            s = d + .02 * np.linalg.norm(np.array(r).max(0) - np.array(r).min(0))
            if d <= tol and (best is None or s < best[0]):
                z = [None] * 4; k0 = (a + 2) % 4; z[k0], z[(k0 + 1) % 4], z[(k0 + 2) % 4], z[(k0 + 3) % 4] = r; best = (s, i, j, np.array(z))
        if best is None: return Q
        _, i, j, z = best; Q[i] = z; Q.pop(j)

# ---------------------------------------------------------------- matières d'après le nom des éléments
CLASSES = [
    ("lumiere", r"lampe(?!_tete)|balise|lueur|feu"), ("verre", r"visiere(?!.*(charniere|pivot|lisere|montant|arcade|dessous|dessus|tranche|menton|moyeu|renfort))|fenetre|verres|oculaire|ecran"),
    ("gomme", r"semelle(?<!chargeur_semelle)|masque_(jupe|joue)|palme|tuyau|flexible|joint|soufflet"), ("metal", r"vis$|_vis_|rivet|boucle|montant|charniere|pivot|chaine|menottes|lame|outil|bouteille|robinet|pare_pierres|came|anneau|cadre|grille"),
    ("laine", r"bonnet|cagoule|poignet(?!.*gant)|jute|ghillie|touffe|laniere|fourrure"), ("cuir", r"botte_(tige|bas|bout|talon|col|embout)|gant|cuisse_(etui|plateforme)|ceinturon|etui"),
    ("sangle", r"sangle|bretelle|brin|harnais|attache|jugulaire|sandow|ceinture|menton|lisere|ourlet|cordon|traverse|poignee|ruban|branche"),
    ("plastique", r"plaque|cuissard|jambiere_bord|radio(?!.*poche)|capot|coquille|rail|support|bouton|boitier|ventilation|prise|oreillette|jvn|afficheur|camera|contrepoids|chargeur_chargeur|bras_chargeur|genouillere_coque|coque_(d|g|haut|bas)|crosse|antenne|mandibule|perche|micro|filtre|cartouche|valve|gant_coque|aerosol|baton|integral|visiere|moyeu|eod_(col|arcade)|gourde|flash_corps|semelle"),
    ("casque", r"coque|calotte|ssh|recon|ghost|renfort"), ("cordura", r"^(pc_|iotv|korund|ratnik|assaut|demineur|emeute|intervention|operateur|brelage|rig|flak|gilet|bretelles|cartouchiere|vest_|couvre|velcro)|jambiere|genouillere_mousse"), ("toile", r".")]
def classe(nom):
    for c, r in CLASSES:
        if re.search(r, nom): return c
P2 = lambda P: P
def _tisse(U, a, b): return np.sin(U[:, 0] * 2 * np.pi / a) * np.sin(U[:, 1] * 2 * np.pi / b)
def micro(genre, P, U):
    """Grain de la matière : (multiplicateur - 1) de la couleur et petite hauteur."""
    n = lambda f, o=1, g=0, k=1, s=11: bruit(P, f, o, .6, g, s) * k; U3 = np.column_stack([U, np.zeros(len(U))]).astype(F)
    if genre == "toile": w = _tisse(U, .26, .26) * .030 + bruit(U3, (8.5, 2.2, 1), 2, .6, 0, 3) * .075 + bruit(U3, (2.2, 8.5, 1), 2, .6, 0, 4) * .065 + bruit(P, .55, 3, .55, 0, 31) * .05; return w, 0 * w
    if genre == "cordura": q = np.sign(np.sin(U[:, 0] * np.pi / .19) * np.sin(U[:, 1] * np.pi / .19)); return .040 * q * (.6 + .4 * n(2.0, 2, 0, 1, 5)) + n(6, 2, 0, .045, 6), .010 * q
    if genre == "sangle": t = np.sin((U[:, 0] + U[:, 1]) * 2 * np.pi / .22); return .050 * t + n(7, 1, 0, .04, 8), .012 * t
    if genre == "laine": c = np.abs(np.sin(U[:, 0] * np.pi / .40)); return bruit(U3, (3.2, 8.5, 1), 2, .6, 0, 9) * .085 + (c - .6) * .10, .055 * c
    if genre == "cuir": w = bruit(P, 4.2, 1, .5, 2, 12); c = bruit(P, .9, 3, .6, 0, 13); return -.055 * (1 - lisse(w, .02, .20)) + .060 * c, -.009 * (1 - lisse(w, .02, .20)) + .02 * bruit(P, 1.1, 2, .5, 1, 14)
    if genre == "matelas": h = h_losange(P, U) / .13; return bruit(U3, (8.5, 2.2, 1), 2, .6, 0, 3) * .06 + bruit(U3, (2.2, 8.5, 1), 2, .6, 0, 4) * .05 - .15 * (1 - lisse(h, .0, .5)) + .04 * h, 0 * P[:, 0]
    if genre == "matelas2": h = h_losange(P, U) / .13; q = np.sign(np.sin(U[:, 0] * np.pi / .19) * np.sin(U[:, 1] * np.pi / .19)); return .030 * q + bruit(P, 6, 2, .6, 0, 6) * .04 - .075 * (1 - lisse(h, .0, .4)), 0 * P[:, 0]
    if genre == "metal": return bruit(P, (1.4, 6.0, 1.4), 3, .6, 0, 15) * .060 + n(9, 1, 0, .02, 16), 0 * P[:, 0]
    if genre == "casque": return n(5.0, 2, 0, .050, 17) + n(.8, 3, 0, .055, 18), .006 * n(5, 2, 0, 1, 17)
    if genre == "gomme": return n(6, 2, 0, .06, 19), 0 * P[:, 0]
    if genre == "plastique": return n(8, 1, 0, .030, 20) + n(1.1, 2, 0, .035, 21), 0 * P[:, 0]
    return 0 * P[:, 0], 0 * P[:, 0]
def h_losange(P, U, pas=1.5, e=.13): return e * np.minimum(np.abs(np.sin((U[:, 0] + U[:, 1]) * np.pi / pas)), np.abs(np.sin((U[:, 0] - U[:, 1]) * np.pi / pas))) ** .45
REGL = dict(matelas2=dict(usure=.10, crasse=.24, relief=.8, lignes=.02, hauteur=lambda P, U: h_losange(P, U, 1.5, .040)), matelas=dict(usure=.10, crasse=.24, relief=.8, lignes=.02, hauteur=h_losange),                                                       # réglages d'ombre et d'usure par matière : sobres
    toile=dict(usure=.16, seuil=.10, crasse=.26, relief=.85), cordura=dict(usure=.18, seuil=.10, crasse=.30, relief=.85), sangle=dict(usure=.16, crasse=.30, relief=.8), laine=dict(usure=.05, crasse=.30, relief=.9),
    cuir=dict(usure=.38, seuil=.05, uc=None, ulum=1.45, crasse=.35, brillant=.14, dur=14, relief=.9, aretes=.55), metal=dict(usure=.55, seuil=.04, ulum=1.9, crasse=.35, brillant=.30, dur=26, metal=.22, relief=.9, aretes=.8),
    casque=dict(usure=.26, seuil=.05, ulum=1.35, crasse=.22, brillant=.10, dur=16, relief=.7), gomme=dict(usure=.20, seuil=.06, crasse=.30, brillant=.05, relief=.8), plastique=dict(usure=.32, seuil=.05, ulum=1.55, crasse=.32, brillant=.22, dur=24, relief=.9, aretes=.5),
    verre=dict(usure=0, crasse=0, brillant=0, relief=.2), lumiere=dict(usure=.10, crasse=.1, relief=.6))
def verre(anc, e):
    """Vitre : teinte et transparence d'origine, reflets obliques nets et doux à la place des escaliers de points."""
    Z = []
    for u in e.uv: U_ = u * (anc.W, anc.H); x0, y0 = U_.min(0).round().astype(int); x1, y1 = U_.max(0).round().astype(int); Z.append(anc.img[y0:max(y1, y0 + 1), x0:max(x1, x0 + 1)].reshape(-1, 4))
    Z = np.concatenate(Z); Z = Z[Z[:, 3] > .02]; te = np.median(Z, 0) if len(Z) else np.array([.1, .1, .1, .5]); Q = np.array(e.quads).reshape(-1, 3); y0, y1 = Q[:, 1].min(), Q[:, 1].max()
    def f(P, N):
        t = (P[:, 1] - y0) / max(y1 - y0, .1); s = P[:, 0] + P[:, 1] * .95; c = np.tile(te, (len(P), 1)).astype(F); r = np.zeros(len(P), F)
        for a, l, k in ((-.6, .55, .50), (.75, .16, .42), (-6.6, .30, .30)): r = np.maximum(r, k * np.exp(-((s - a - (y0 + y1) * .475) / l) ** 4))
        r = r * lisse(np.abs(N[:, 2]), .2, .7) * (1 - .45 * t); b = np.exp(-((t - .02) / .10) ** 2) * .35 + np.exp(-((1.0 - t) / .08) ** 2) * .25; c[:, :3] = c[:, :3] * (1 + .25 * (1 - t))[:, None]; al = c[:, 3] + (1 - c[:, 3]) * b; c[:, :3] = c[:, :3] * (1 - r)[:, None] + np.array([.86, .92, .97], F) * r[:, None]; c[:, 3] = np.clip(al + (1 - al) * r * .55, 0, 1); return c
    return f
def matiere(anc, e, genre, **k):
    """Matière d'un élément : sa couleur d'origine + le grain de sa matière."""
    lec = anc.lecteur(e); r = dict(grain=.008, tache=.012, cc="#17130f"); r.update(REGL[genre]); r.update(k); pave = e.pave
    def UL(P, N, U):
        if not pave: return P[:, :2].astype(F) if genre.startswith("matelas") else U
        c, h, R = pave; q = (P - c) @ R; n = np.abs(N @ R); a = n.argmax(1); return np.where((a == 0)[:, None], q[:, [2, 1]], np.where((a == 1)[:, None], q[:, [0, 2]], q[:, [0, 1]]))
    if genre == "verre": lec = verre(anc, e)
    m = M(None, **r); m.genre, m.elem, m.lec, m.UL = genre, e, lec, UL; return m

GRAND = r"haut_(torse|manche|poignet|pan$)|pantalon_(jambe|ceinture)|botte_(tige|bas)|gant_main|jambe_jambe|chest_(torse|manche|blouse)|flak_torse|gantelet_main"
MATELAS = {"titan": r"haut_(torse|manche)", "mastodonte": r"haut_(torse|manche)"}
PLIS = {"manche$": ("manche", .085), "torse$|blouse$": ("torse", .055), "jambe$": ("jambe", .085), "pan$": ("drape", .05), "bandana_pan|cheche": ("tour", .06)}
MOU = r"^(bandana|cheche|bonnet|cagoule|turban)"
JAMAIS = r"_int$|_col_int$|_tr_?b\d*$|_trb$|(coque|lisere|visiere|mandibule|ghost|recon|integral\w*)_dessous$"      # dessous et dedans des coques : personne ne les voit
IMPRIME = {"bandana|cheche|masque_feuilles": dict(lignes=0.0)}                    # motif imprimé : aucun relief
def reprendre(tenue, cote=(1024, 512), coin=.42, tol=.13, seuil=.075, plat=.33, plis_=PLIS, regl=None, sauf=(), garder=(), piq=None, clarte=1.0):
    anc = Ancienne(tenue); t = mo.Tenue(tenue, cote, {}); t.anc = anc; t.clarte = clarte; regl = {**IMPRIME, **(regl or {})}; bilan = {}
    for nomp, (d, E) in anc.pieces.items():
        p = t.piece(nomp, cache_cheveux=bool(d.get("hide_hat"))); p.groupes = d.get("groups", {}); p.orig = d; E = [e for e in E if not any(re.search(s, e.nom) for s in sauf)]
        # membres : la gauche est le miroir de la droite si elle porte la même chose
        for dr, ga in MEMBRE.items():
            a, b = [sorted((e.nom, tuple(np.round(e.pave[1], 2)) if e.pave else len(e.quads)) for e in E if e.part == q) for q in (dr, ga)]; p.sym_ = getattr(p, "sym_", {}); net = lambda l: sorted((re.sub(r"_(m|g|d|-?1)(?=_|$)", "", n), s) for n, s in l); A_, B_ = net(a), net(b); p.sym_[dr] = [n for n, _ in A_] == [n for n, _ in B_] and all(np.allclose(x, y, atol=.32) for (_, x), (_, y) in zip(A_, B_))
        E = [e for e in E if not (e.part in MEMBRE.values() and p.sym_[{v: k for k, v in MEMBRE.items()}[e.part]])]
        for part in dict.fromkeys(e.part for e in E):
            Ep = [e for e in E if e.part == part]
            for e in Ep:                                           # faces des pavés tournées vers l'extérieur (l'image suit)
                if e.pave:
                    for i, q in enumerate(e.quads):
                        r = retourner(q, e.pave[0])
                        if r is not q: e.quads[i], e.uv[i] = r, e.uv[i][[1, 0, 3, 2]]
            p.sur(part, p.sym_.get(part, False)); corps_ = boite_quads(*CORPS[part]); pv = [e for e in Ep if e.pave]
            # pavés plats posés contre un autre : ils passent dans l'image
            def plat_(e):
                if any(re.search(s, e.nom) for s in garder) or e.groupe or not pv: return False
                c, h, R = e.pave; k = int(np.argmin(h)); 
                if 2 * h[k] > plat + .45: return False
                for o in pv:
                    if o is e or o.pave[1].min() < h.min() + .05 or np.prod(o.pave[1]) < 2 * np.prod(h): continue
                    c2, h2, R2 = o.pave; q = np.array([c + R @ (h * s) for s in np.array(np.meshgrid((-1, 1), (-1, 1), (-1, 1))).T.reshape(-1, 3)]); l = (q - c2) @ R2; de = np.maximum(np.abs(l) - h2, 0)
                    if de.max() <= plat and (np.abs(l) - h2).max(1).min() < .06 and np.sort(de.max(0))[1] <= .30: return True
                return False
            plats = {id(e) for e in pv if plat_(e)}; gros = [e for e in pv if id(e) not in plats]
            for e in Ep:                                           # une matière par élément, une forme arrondie par pavé
                g = next((v for k, v in regl.items() if re.search(k, e.nom) and isinstance(v, str)), None) or ("matelas" if re.search(MATELAS.get(tenue, "^$"), e.nom) else "matelas2" if tenue == "titan" and re.search(r"demineur_(plastron|dossiere|tablier)$", e.nom) else classe(e.nom)); kw = {}
                for k, v in regl.items():
                    if isinstance(v, dict) and re.search(k, e.nom): kw.update(v)
                e.mat = t.matiere(f"{nomp}/{part}/{e.nom}/{len(t.mats)}", matiere(anc, e, g, **{k: v for k, v in kw.items() if k not in ("arrondi", "coin")})); e.genre = g; e.kw = kw
            tous = [q for e in gros for q in e.quads] + [q for e in Ep if not e.pave and not re.search(r"_int$|_tr", e.nom) for q in e.quads]
            for e in pv:
                c, h, R = e.pave; grand = re.search(GRAND, e.nom) and np.allclose(R, np.eye(3)) and e in gros
                if not grand: r = e.kw.get("arrondi", min(.22, .55 * h.min())); p.boite(c, h, r, e.mat, R=R)
                if e not in gros: continue
                autres = [q for q in tous if not any(q is z for z in e.quads)]; v = visibles(e.quads, autres, corps_) if not e.groupe else np.ones(len(e.quads))
                if grand:
                    k = e.kw.get("coin", coin); a, b = c - h, c + h; an = [rect(y, h[0], h[2], k, c[0], c[2]) for y in (a[1], b[1])]
                    n = [-np.cross(q[1] - q[0], q[3] - q[0]) for q in e.quads]; dessus = any(z[1] * (q.mean(0) - c)[1] != 0 and (q.mean(0) - c)[1] < -h[1] * .9 and w > seuil for z, q, w in zip(n, e.quads, v)); dessous = any((q.mean(0) - c)[1] > h[1] * .9 and w > seuil for q, w in zip(e.quads, v))
                    pl = next((x for k_, x in (plis_ or {}).items() if re.search(k_, e.nom)), None); p.fourreau(e.nom, an, e.mat, haut=dessus or bool(re.search(r"manche|jambe", e.nom)), bas=dessous, pli=None if e.genre.startswith("matelas") else pl, dev=1.2, prof=.5)
                    if nomp == "chest" or nomp == "suit": p.mesure(part, a, b); (p.mesure(MEMBRE[part], (-b[0], a[1], a[2]), (-a[0], b[1], b[2])) if p.sym_.get(part) else None)
                else:
                    if nomp == "vest" and np.allclose(R, np.eye(3)) and min(h[0] + h[2], h[1]) > 1: p.mesure(part, c - h, c + h)
                    for q, w in zip(e.quads, v):
                        q = remettre(q, c)
                        if w <= seuil or min(np.linalg.norm(q[1] - q[0]), np.linalg.norm(q[3] - q[0])) < .37: continue        # tranches fines : personne ne les voit
                        p.F(f"{e.nom}_{len(p.f)}", q, e.mat, detail=e.detail, dev=.35, base=-min(.18, h.min() * .8), prof=.5, groupe=e.groupe, uc=None)
            for e in Ep:                                           # surfaces libres : casques, coques, visières, plaques
                if e.pave or (re.search(JAMAIS, e.nom) and (nomp in ("head", "face", "suit") or e.nom.endswith("_col_int")) and not re.search(r"bord|plastron|tablier", e.nom)) or (re.search(MOU, e.nom) and re.search(r"_int$|_tr_?[bdg]?$|_trh$", e.nom)): continue
                if re.search(r"_pole$", e.nom): Q = pole(e.quads)
                else: Q = fusionner(e.quads, e.kw.get("tol", tol)) if e.genre != "verre" else list(e.quads)
                g = re.sub(r"(_tr_?[hbdg]?|_pole|_int)$", "", e.nom); autres = [q for q in tous if not any(q is z for z in e.quads)]
                v = visibles(Q, autres + [z for o in Ep if o.pave is None and o is not e and not re.search(r"_int$|_tr", o.nom) for z in o.quads] * 0, corps_) if not (e.groupe or e.lueur) else np.ones(len(Q))
                bord = re.search(r"_tr_?[hbdg]?$|_int$|dessous$", e.nom)
                for q, w in zip(Q, v):
                    if w <= (.42 if bord else seuil): continue
                    p.F(f"{e.nom}_{len(p.f)}", q, e.mat, detail=e.detail, dev=.9 if not bord else .1, prof=.4, groupe=e.groupe, lueur=e.lueur, uc=([(x[0] if abs(nz_(q)) > .5 else x[2], x[1]) for x in q] if e.genre.startswith("matelas") else None), lisse=(None if bord and not e.nom.endswith("_int") else g) if e.genre != "x" else None, nu=bool(e.lueur), pli=next((x for k_, x in (plis_ or {}).items() if re.search(k_, e.nom)), None))
        if nomp not in [None]: import recettes; (recettes.matieres_communes(t) if "chrome" not in t.noms else None); recettes.appliquer(t, anc, p, nomp, E)
        bilan[nomp] = sum(2 if f.miroir else 1 for f in p.f)
    return t
def nz_(q): n = -np.cross(q[1] - q[0], q[3] - q[0]) - np.cross(q[3] - q[2], q[1] - q[2]); return n[2] / (np.linalg.norm(n) + 1e-9)
def retourner(q, c): n = -np.cross(q[1] - q[0], q[3] - q[0]); return q if n @ (q.mean(0) - c) > 0 else q[[1, 0, 3, 2]]
def remettre(q, c):
    """Coins d'une face de pavé dans notre ordre : normale vers l'extérieur, haut en haut."""
    n = -np.cross(q[1] - q[0], q[3] - q[0]); q = q if n @ (q.mean(0) - c) > 0 else q[[1, 0, 3, 2]]
    if abs(q[0][1] - q[3][1]) < 1e-6 and abs(q[0][1] - q[1][1]) < 1e-6: return q
    k = min(range(4), key=lambda k: q[k][1] + q[(k + 1) % 4][1]); return np.roll(q, -k, 0)
def pole(Q):
    """Dessus d'un dôme : l'éventail de triangles devient quelques quadrilatères."""
    P = []; c = np.mean([q.mean(0) for q in Q], 0)
    for q in Q:
        for x in q:
            if np.linalg.norm((x - c)[[0, 2]]) > .25 and not any(np.linalg.norm(x - y) < .02 for y in P): P.append(x)
    P.sort(key=lambda x: math.atan2(x[2] - c[2], x[0] - c[0])); n = len(P); R = []
    for i in range((n - 1) // 2):
        q = [P[i], P[i + 1], P[n - 2 - i], P[n - 1 - i]] if n - 2 - i != i + 1 else [P[i], P[i + 1], P[i + 1], P[n - 1 - i]]; q = np.array(q); m = -np.cross(q[1] - q[0], q[3] - q[0]) - np.cross(q[3] - q[2], q[1] - q[2]); R.append(q if m[1] < 0 else q[[1, 0, 3, 2]])
    return R
