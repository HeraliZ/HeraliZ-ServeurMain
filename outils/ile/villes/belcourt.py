"""Belcourt : station de montagne sous la neige, en terrasses entre la mer et les sommets. Grand-rue à flanc de coteau, place de la gare au-dessus, grand hôtel sur sa terrasse,
pompiers, cinéma et commissariat dans la plaine du nord, chapelle sur son cap, téléphérique arrêté vers les crêtes, sanatorium abandonné sur le plateau."""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import _urbain as U  # noqa: E402

ID = "belcourt"
U.REMPLACE.setdefault("sapin_neige", ("epicea_neige", "sapin_neige", "epicea"))          # modèle enneigé dès qu'il existe
VOIES, POSES = U.lire(ID)
POSES = POSES + [["telepherique_haut", 0, -971, -704, 0, {"y": 118, "neige": 1}]]          # sur la crête, hors de la fenêtre de la ville
VUES = [["grande_rue_est", -640, "+1.7", -977, 95, 0], ["centre", -812, "+1.7", -938, 80, 0], ["escalier_de_la_gare", -790, "+1.7", -939, 0, -12], ["centre_ouest", -874, "+1.7", -944, 280, 0], ["grand_hotel", -724, "+1.7", -950, 200, -6], ["place_de_la_gare", -793, "+1.7", -881, 0, -4],
        ["promenade", -905, "+1.7", -1016, 80, 0], ["pompiers", -930, "+1.7", -1014, 170, -4], ["rue_des_cretes", -700, "+1.7", -1040, 60, 2], ["chapelle", -690, "+1.7", -1060, 215, -2], ["rue_du_col", -683, "+1.7", -936, 0, -4],
        ["plateau", -774, "+1.7", -764, 90, 0], ["telepherique", -948, "+1.7", -925, 20, -8], ["quai_du_telepherique", -961, 85.7, -898, 0, -2], ["hall_du_telepherique", -951, 80.7, -907, 50, 2], ["rue_de_la_gare", -868, "+1.7", -893, 270, 0], ["ligne", -934, "+1.7", -800, 60, -16], ["pont_de_glace", -874, "+1.7", -1052, 330, 0], ["sanatorium", -885, "+1.7", -748, 200, -10], ["sanatorium_hall", -877, "+1.7", -780, 230, 0], ["survol", -800, "+38", -1010, 0, 24]]
O = 2048
# limite sud de la neige : au pied des crêtes ; la neige va jusqu'à la mer des trois autres côtés
LIMITE = [(-1130, -1165), (-520, -1165), (-520, -860), (-570, -812), (-625, -778), (-675, -758), (-720, -738), (-780, -720), (-845, -712), (-905, -722), (-960, -746), (-1005, -772), (-1050, -800), (-1100, -815), (-1130, -820)]
X0, Z0, L, H = -1130, -1165, 610, 520                                    # fenêtre où l'on travaille
MELE, RECUL = 5.0, 16                                                    # bord de la neige : force du mélange en plaques ; recul devant le bord de la fenêtre


def masque_neige(T):
    """Cases sous la neige [z, x] de la fenêtre : dans la limite, avec un bord irrégulier et des plaques isolées sur une trentaine de blocs. Jamais de trait net (29/12, revue
    de la carte) : sur une dizaine de blocs, neige et herbe se mêlent en plaques de quelques cases (`fin`, sans case isolée ni damier), et la limite recule de RECUL blocs devant
    le bord de la fenêtre, où elle était coupée au cordeau."""
    from PIL import Image, ImageDraw
    from scipy import ndimage as nd
    im = Image.new("L", (L, H))
    ImageDraw.Draw(im).polygon([(x - X0, z - Z0) for x, z in LIMITE], fill=1)
    m = np.asarray(im).astype(bool)
    d = nd.distance_transform_edt(np.pad(m, 1, mode="edge"))[1:-1, 1:-1] - nd.distance_transform_edt(~m)
    zz, xx = np.mgrid[:H, :L]
    d = np.minimum(d, np.minimum(np.minimum(zz, H - 1 - zz), np.minimum(xx, L - 1 - xx)) - RECUL)
    rg = np.random.default_rng(24)
    b = sum(k * (lambda q: q / q.std())(nd.gaussian_filter(rg.normal(size=(H, L)), s)) for k, s in ((13, 16), (7, 6), (4, 2)))
    c = (slice(Z0 + O, Z0 + O + H), slice(X0 + O, X0 + O + L))
    h = T["h"][c]
    g = np.hypot(*np.gradient(nd.gaussian_filter(h.astype(np.float32), 1.0)))
    fin = (lambda q: q / q.std())(nd.gaussian_filter(np.random.default_rng(29).normal(size=(H, L)), 1.3))
    m = nd.median_filter((d + b + MELE * fin - 14 * np.clip(g - 0.9, 0, 2) > 0).astype(np.uint8), 3) > 0
    return m & (T["eau"][c] <= h) & (h > 62), c, b


ETE = ("grass", "fern", "tall_grass", "large_fern", "poppy", "dandelion", "oxeye_daisy", "azure_bluet", "cornflower", "rose_bush", "lilac", "peony", "allium", "white_tulip", "red_tulip", "wheat", "carrots", "potatoes", "beetroots",
       "pumpkin", "sweet_berry_bush", "vine", "oak_leaves", "azalea_leaves", "flowering_azalea_leaves", "birch_leaves", "moss_carpet")


def amenager(T, poses):
    import blocs as B
    from scipy import ndimage as nd
    parvis(T)
    pts, loot = U.amenager(ID, T, poses)
    import _ouest as W
    pts, _ = W.marches(T, pts)
    pts = np.concatenate([np.asarray(pts, np.int64).reshape(-1, 4), murs_parvis(T, B)])
    m, c, b = masque_neige(T)
    mat, bio, n, h, occ, eau = (T[k][c] for k in ("mat", "bio", "n", "h", "occupe", "eau"))
    mer = nd.distance_transform_edt(eau <= h)
    sable = np.isin(mat, (5, 12))                                        # sable et galets : la neige s'arrête à deux ou trois pas de l'eau
    m &= ~sable | (mer > 3.2 + .12 * b)
    sol = m & np.isin(mat, (0, 1, 2, 3, 5, 8, 9, 11, 12, 15))            # les matières des voies ont leurs propres codes (40 et plus) : elles restent
    z = np.load(Path(__file__).with_name("_belcourt.npz"))               # allées, cours et parkings déneigés : on n'y touche pas
    x0, z0 = VILLE0()
    s = np.zeros(m.shape, np.uint8)
    a, e = z["sol"].shape
    i0, i1, j0, j1 = max(Z0, z0), min(Z0 + H, z0 + a), max(X0, x0), min(X0 + L, x0 + e)
    s[i0 - Z0:i1 - Z0, j0 - X0:j1 - X0] = z["sol"][i0 - z0:i1 - z0, j0 - x0:j1 - x0]
    sol &= ~np.isin(s, [U.SOL[k] for k in ("gravier", "dalles", "paves", "beton", "asphalte", "pave_rond", "pierre", "planches")])
    mat[sol] = 6
    bio[m] = 10
    bio[(mer <= 6) & (eau <= h) & ~m & sable] = 11
    conge = sol & (n < 7) & (occ != 9) & (nd.gaussian_filter(np.random.default_rng(7).normal(size=m.shape), 3.0) > .06)       # congères : un huitième de plus par plaques
    n[conge] += 1
    mat[rues_blanches(occ, mat)] = 6                                     # rues enneigées : neige tassée d'un bout à l'autre, bord net contre la rue déneigée
    mat[m & (mat == 46)] = 6                                             # bas-côtés : aucun rectangle de gravier brun dans la neige
    a, e = slice(-886 - Z0, -878 - Z0), slice(-806 - X0, -772 - X0)      # entre le parvis et la place de la gare : des pavés, pas une bande de neige
    mat[a, e][np.isin(mat[a, e], (0, 6)) & ~np.isin(occ[a, e], (1, 2, 4, 5))] = 42
    pts = np.concatenate([np.asarray(pts, np.int64).reshape(-1, 4), bord_place(T, B), cables(B)])
    noms = np.array([B.NOMS[i].split("[")[0].split(":")[-1] in ETE if B.NOMS[i] else False for i in range(len(B.NOMS))])
    terre = np.array([B.NOMS[i].split("[")[0].split(":")[-1] == "farmland" if B.NOMS[i] else False for i in range(len(B.NOMS))])
    p = np.asarray(pts, np.int64)
    i, j = p[:, 2] - Z0, p[:, 0] - X0
    dans = (i >= 0) & (i < H) & (j >= 0) & (j < L)
    ne = np.zeros(len(p), bool)
    ne[dans] = m[i[dans], j[dans]]
    p[ne & terre[p[:, 3]], 3] = B.ID("snow_block")
    for k in range(1, 9):                                                # nos couches de neige, sans côté sombre
        p[p[:, 3] == B.ID("snow[layers=%d]" % k), 3] = B.ID("d:couche_neige[niveau=%d]" % k)
    return p[~(ne & noms[p[:, 3]])], loot


def rues_blanches(occ, mat):
    """Cases de chaussée des rues de matière « neige » (sans l'emprise des rues goudronnées qu'elles rejoignent)."""
    import json
    from scipy.spatial import cKDTree
    voies = json.loads(Path(__file__).with_name("_belcourt.json").read_text())["voies"]
    ax = {}
    for blanc in (True, False):
        l = [np.asarray(q["points"], float) for q in voies if (q.get("mat") == "neige") == blanc]
        ax[blanc] = cKDTree(np.concatenate([a + (b - a) * t for p in l for a, b in [(p[:-1], p[1:])] for t in (0, .25, .5, .75)] + [p[-1:] for p in l]))
    j, i = np.nonzero((occ == 1) & np.isin(mat, (40, 41, 46, 50, 51)))
    c = np.stack([i + X0 + .5, j + Z0 + .5], 1)
    db, dg = ax[True].query(c)[0], ax[False].query(c)[0]
    m = np.zeros(occ.shape, bool)
    t = (db < 6.5) & (dg > 4.6)
    m[j[t], i[t]] = True
    return m


def _parvis(T):
    x0, z0, x1, z1 = PARVIS
    c = (slice(z0 + O, z1 + O + 1), slice(x0 + O, x1 + O + 1))
    return c, ~np.isin(T["occupe"][c], (1, 2, 4, 5))


def parvis(T):
    """Le parvis de la gare, à 88 partout où il n'y a pas de voie : plus de fossé entre les deux rues et la place."""
    c, m = _parvis(T)
    T["h"][c][m], T["n"][c][m] = 87, 0


def bord_place(T, B):
    """Là où la place de la gare domine les deux rues : mur de pierre et balustrade, au lieu d'une tranche de pavés ou de neige."""
    x0, z0, x1, z1 = -836, -896, -744, -846
    c = (slice(z0 + O, z1 + O + 1), slice(x0 + O, x1 + O + 1))
    h, n, occ, mat = (T[k][c] for k in ("h", "n", "occupe", "mat"))
    s = h + 1 + n / 8.0
    voie = np.isin(occ, (1, 2))
    out = []
    for j, i in np.argwhere(~voie & ~np.isin(occ, (4, 5, 8, 9)) & np.isin(mat, (42, 6))):
        if not (0 < j < h.shape[0] - 1 and 0 < i < h.shape[1] - 1):
            continue
        v = [(j + a, i + b) for a, b in ((0, 1), (0, -1), (1, 0), (-1, 0)) if voie[j + a, i + b]]
        if not v:
            continue
        bas = min(s[q] for q in v)
        if s[j, i] - bas < .9:
            continue
        if n[j, i] >= 4:
            h[j, i] += 1
        n[j, i] = 0
        x, z, y = int(i) + x0, int(j) + z0, int(h[j, i])
        out += [(x, q, z, B.ID("stone_bricks")) for q in range(int(bas) - 1, y + 1)]
        if mat[j, i] == 42:
            out.append((x, y + 1, z, B.ID("d:balustrade_fer")))
    return np.array(out, np.int64).reshape(-1, 4)


def murs_parvis(T, B):
    """Mur de soutènement en pierre là où le parvis domine le terrain."""
    c, m = _parvis(T)
    x0, z0 = PARVIS[:2]
    out = []
    for j, i in np.argwhere(m):
        z, x = j + z0, i + x0
        bas = min(int(T["h"][z + b + O, x + a + O]) for a, b in ((0, 1), (0, -1), (1, 0), (-1, 0)))
        for y in range(max(70, bas - 1), 87):
            out.append((x, y, z, B.ID("stone_bricks")))
    return np.array(out, np.int64).reshape(-1, 4)


def ligne(n, ya, yb):
    """Câble bien tendu sur n cases de ya à yb (il monte) : une seule pente de 1 pour 4, à plat seulement contre les appuis. [(case, y, pente)]."""
    d = yb - ya
    plat = n - 4 * d
    a = plat // 2
    return [(i, ya, "plate") for i in range(a)] + [(a + 4 * k + u, ya + k, "1x4_%d" % (u + 1)) for k in range(d) for u in range(4)] + [(n - plat + a + i, yb, "plate") for i in range(plat - a)]


def cables(B):
    """Les deux câbles du téléphérique, lisses, tendus d'appui en appui."""
    out = []
    for (_, za, ya), (zb, _, yb) in zip(APPUIS, APPUIS[1:]):
        for i, y, p in ligne(zb - za - 1, ya, yb):
            out += [(x, y, za + 1 + i, B.ID("d:cable_pente[facing=south,pente=%s,suspente=false]" % p)) for x in (-954, -966)]
    return np.array(out, np.int64)


def VILLE0():
    import json
    d = json.loads(Path(__file__).with_name("_belcourt.json").read_text())
    return d["x0"], d["z0"]


CHALETS = ["chalet_montagne", "chalet_rondins", "chalet_pointu", "maison_bois_galerie", "villa_tour", "maison_bucheron", "neige_petit_refuge", "neige_petit_cabane_chevron"]
CENTRE = ["mitoyenne_brique", "neige_ville_immeuble_cafe", "mitoyenne_redents", "neige_ville_immeuble_boulangerie", "mitoyenne_oriel", "neige_ville_immeuble_vetements", "neige_ville_immeuble_librairie", "neige_ville_immeuble_pharmacie"]


PARVIS = (-807, -893, -771, -881)                                       # x0, z0, x1, z1 : sol à 88, comme les quais
PYLONES = {-806: (92, 15), -743: (97, 21)}                                # z du pylône : (hauteur du sol, hauteur du câble au-dessus)
APPUIS = [(-898, -878, 92), (-810, -802, 108), (-747, -739, 119), (-704, -698, 126)]     # câbles : première et dernière case de chaque appui, hauteur


def rues(v):
    g2, d2, n11, d4 = (v.porte(q)[0] for q in ("G2", "D2", "N11", "D4"))
    v.rue("grande_rue", "rue", [n11, (-636, -977), (-668, -978), (-700, -964), (-732, -949), (-764, -946), (-796, -936), (-828, -940), (-858, -949), (-888, -939), (-918, -926), (-950, -926), (-978, -917), d2], R=26, onde=(1.8, 66))
    v.rue("rue_du_col", "rue", [d4, (-661, -868), (-668, -892), (-680, -916), (-684, -940), ("grande_rue", -676, -974)], R=22)
    v.rue("rue_de_la_gare", "rue", [("grande_rue", -902, -932), (-893, -908), (-868, -893), (-840, -889), (-816, -882), (-800, -879)], R=22, pente=.13)
    v.rue("rue_du_telepherique", "rue", [("rue_du_col", -669, -896), (-700, -899), (-728, -892), (-756, -883), (-778, -879)], R=22, pente=.13)
    v.rue("rue_du_pont", "rue", [g2, (-854, -1024), (-846, -998), (-854, -970), ("grande_rue", -862, -948)], R=26)
    v.rue("promenade", "rue", [("rue_du_pont", -853, -1020), (-884, -1014), (-918, -1020), (-950, -1015), (-982, -1008), (-1008, -988), (-1012, -962), (-994, -944), (-964, -937), ("grande_rue", -938, -926)], R=22,
          onde=(1.4, 66), pente=.12, mat="neige")
    v.rue("rue_des_cretes", "rue", [("grande_rue", -668, -977), (-664, -1002), (-678, -1028), (-706, -1041), (-738, -1036), (-768, -1016), (-796, -1000), (-822, -990), ("rue_du_pont", -847, -994)], R=22, onde=(1.6, 60), mat="neige")
    v.rue("allee_du_sanatorium", "chemin", [(-664, -800), (-690, -796), (-716, -785), (-744, -773), (-776, -766), (-808, -756), (-838, -759), (-868, -756)], R=20, mat="neige", onde=(1.6, 58))
    v.rue("chemin_de_la_chapelle", "chemin", [("rue_des_cretes", -702, -1041), (-694, -1058), (-680, -1070), (-664, -1076)], R=14, mat="neige")


def jardin_neige(v, J, b):
    """Jardin sous la neige : allée déneigée entre deux bourrelets, boîte aux lettres, un ou deux sapins, parfois une voiture, un bonhomme de neige, un banc."""
    lo, al = U.Lot(v, b), J.seme(v, b, "neige")
    w, p = lo.w, lo.p
    mat = al.choice(("gravier", "gravier", "dalles", "planches"))
    devant = [e for e in J.entrees_locales(lo) if e[2] == "south"]
    for i, j, f, pr in devant:
        g = -1 if i > w / 2 else 1
        J.allee(lo, i, j, mat, 2 if pr else 3, g)
        for k in range(j + 1, j + 9):                                    # bourrelets de neige de chaque côté
            for c in ((i - g, i + 2 * g) if pr else ()):
                if lo.ok(c, k) and lo.ok(c, k + 1):
                    lo.objet("b", c, k, "d:couche_neige[niveau=%d]" % al.choice((3, 4, 5, 3)))
    pr = [e for e in devant if e[3]]
    if pr:
        i, j = pr[0][0], pr[0][1]
        for k in range(j + 1, j + 40):
            x, z = lo.m(i, k + 1)
            if v.zv[min(v.H - 1, max(0, z - v.z0)), min(v.W - 1, max(0, x - v.x0))]:
                for c in (i - 2, i + 3, i - 3, i + 4):
                    if lo.ok(c, k):
                        lo.prop(c, k, "boite_lettres_pied", "south")
                        break
                break
    if al.random() < .45:
        for i0 in (-5, w + 1):
            if lo.rect(i0, -8, i0 + 3, -2):
                J.voiture(lo, i0, -8, al, al.choice(("south", "north")), .4)
                break
    if al.random() < .2:
        c = lo.chercher(1, 1, 1, w - 2, 3, 8, 1, al=al)
        if c:
            lo.objet("b", c[0], c[1], "snow_block|snow_block|carved_pumpkin[facing=%s]", "south")
    for _ in range(al.choice((1, 2, 2, 3))):
        c = lo.chercher(1, 1, -8, w + 7, -p - 12, 9, 2, al=al)
        if c:
            x, z = lo.m(*c)
            if v.D[z - v.z0, x - v.x0] > 3 and not v.pris[max(0, z - v.z0 - 3):z - v.z0 + 4, max(0, x - v.x0 - 3):x - v.x0 + 4].any():
                lo.arbre(c[0], c[1], "sapin_neige", al.randrange(1, 7), 4)
    if al.random() < .3:
        c = lo.chercher(2, 1, -6, w + 5, -p - 8, 6, 0, al=al)
        if c:
            lo.loot(c[0], c[1], al.choice(("t2_coffre_jardin", "t2_outils_jardin", "t2_materiel_camping")), "south")
    b["clot"] = dict(rue=al.choice(("cloture_bois", "muret_mousse", "cloture_bois", None, "mur_grille")), cote=al.choice((None, "cloture_bois", "muret_mousse", None)), fond=None)


def dessiner():
    import _jardins as J
    import _ouest as W
    v = U.Ville(ID, marge=50, graine=9)
    rues(v)
    v.tracer()
    # téléphérique : départ au bout de la grand-rue, deux pylônes, cabine bloquée, gare d'en haut sur la crête (le câble monte de 0,2 bloc par bloc)
    v.poser("telepherique", -974, -914, 2, style="rien", y=78, o_neige=2, route=1)
    for z in (-806, -743):
        v.poser("telepherique_pylone", -968, z - 4, 0, style="rien", verifier=False, y=PYLONES[z][0] - 1, o_haut=PYLONES[z][1])
    v.poser("telepherique_cabine", -969, -754, 0, style="rien", verifier=False, y=110, chevauche=1)
    v.poser("sanatorium", -906, -797, 0, style="public", o_neige=2)
    # grand escalier de la grand-rue au parvis de la gare ; le parvis lui-même, à plat entre les deux rues
    v.poser("escalier_gare", -797, -932, 0, style="rien", verifier=False, y=73, o_neige=1, route=1)
    # réservé : abords du téléphérique et du sanatorium ; vue dégagée de la gare sur la mer ; la gare elle-même
    for p in ([(-982, -914), (-938, -914), (-938, -872), (-982, -872)], [(-916, -806), (-826, -806), (-826, -758), (-916, -758)], [(-806, -930), (-774, -930), (-774, -884), (-806, -884)],
              [(-881, -871), (-699, -871), (-699, -837), (-881, -837)]):                       # la gare, sur toute la longueur de ses quais
        J.reserver(v, J.cases(v, p))
    v.sur("neige_ville_hotel", "grande_rue", (-722, -955), "d", retrait=3, style="public")
    v.sur("neige_ville_pompiers", "promenade", (-920, -1019), "d", retrait=3, style="public")
    v.sur("neige_ville_commissariat", "promenade", (-968, -1012), "d", retrait=3, style="public")
    v.sur("neige_ville_cinema", "rue_des_cretes", (-812, -993), "d", retrait=3, style="public")
    v.poser("neige_petit_chapelle", -668, -1106, 0, style="rien")
    v.poser("neige_petit_belvedere", -930, -806, 2, style="rien")
    k = dict(style="neige", dmax=6.5, o_neige=2)
    v.remplir("grande_rue", "g", 168, 288, CENTRE, "mitoyen", ecart=0, retrait=1, dmax=7, o_neige=2, etendue=(4, 9, 0))
    v.remplir("grande_rue", "d", 176, 232, CENTRE, "mitoyen", ecart=0, retrait=1, dmax=7, o_neige=2, etendue=(4, 9, 0))
    for r in ("grande_rue", "rue_du_pont", "promenade", "rue_des_cretes"):
        for c in ("g", "d"):
            v.remplir(r, c, 10, -8, CHALETS, ecart=(9, 15), etendue=(8, 8, 6), **k)
    for r in ("rue_du_col", "rue_de_la_gare", "rue_du_telepherique"):
        for c in ("g", "d"):
            v.remplir(r, c, 10, -14, CHALETS, ecart=(10, 18), etendue=(8, 7, 6), **k)
    v.remplir("allee_du_sanatorium", "g", 16, 110, ["chalet_pointu", "neige_petit_refuge", "neige_petit_cabane_chevron", "chalet_rondins"], ecart=(18, 30), etendue=(8, 8, 6), **k)
    J.annexes(v, styles=("neige",), part_garage=.3, part_abri=.45, part_serre=.0, part_bucher=.5)
    import registre as R
    for b in v.b:                                                        # les annexes aussi sont sous la neige
        if b.get("parent") is not None and "neige_" + b["nom"] in R.TOUS:
            b["nom"] = "neige_" + b["nom"]
    print(W.sans_rouge(v), "maisons rouges changées")
    # couleurs franches : ocre rouge, vert sapin, bois foncé, dans la grande rue (jamais deux pareilles côte à côte ni face à face) et sur deux villas
    ROUGE, VERT, BOIS = "light_gray_terracotta", "d:beton_peint_vert", "brown_terracotta"      # ocre rouge sourd : une maison toute rouge ne plaît pas
    TOURS = {("centre", 2): (ROUGE, VERT, None, None, BOIS), ("centre", 0): (ROUGE, None, VERT), ("villa", 0): (VERT, None, ROUGE), ("villa", 2): (ROUGE, None, VERT)}
    rangs = {}
    for b in sorted((b for b in v.b if b.get("parent") is None), key=lambda b: b["x"]):
        t = "centre" if b["style"] in ("mitoyen", "centre") else "villa" if b["nom"] == "villa_tour" else None
        if t is None:
            continue
        k = (t, 2 if b["q"] in (1, 2) else 0)
        c = TOURS[k][rangs.get(k, 0) % len(TOURS[k])]
        rangs[k] = rangs.get(k, 0) + 1
        if c and b["nom"] != "mitoyenne_brique":
            b["opts"]["facade"] = c
    W.hauteurs(v)
    J.annexes_au_sec(v)
    W.garages_accessibles(v, J)
    v.parcelles()
    x0, z0, x1, z1 = PARVIS                                              # parvis plat devant la gare (mis à niveau dans amenager) ; rien au pied ni en haut du grand escalier
    J.etaler(v, J.cases(v, x0=x0, z0=z0, x1=x1, z1=z1), "paves", True)
    for x in range(x0, x1 + 1):
        if not -797 <= x <= -783:
            J.objet(v, "b", x, z0, "d:balustrade_fer")
    for x, n in ((-804, "banc_parc"), (-801, "jardiniere"), (-779, "jardiniere"), (-775, "banc_parc")):
        J.objet(v, "m", x, z0 + 2, n, "south")
    v.des.libre[-940 - v.z0:-930 - v.z0, -798 - v.x0:-781 - v.x0] = False
    J.tout_amenager(v)
    print(W.cours_en_pente(v), "cases de cour rendues à la pente")
    for b in v.b:
        if b["style"] == "neige":
            jardin_neige(v, J, b)
    print(len(W.details(v, J, 36, True)), "maisons avec leur détail à elles")
    print(W.allees(v, mats=("gravier", "gravier", "planches"), styles=("neige", "public")), "allées ajoutées")
    W.adoucir(v)
    n = W.bosquets(v, J, [("sapin_neige", 1)], seuil=.25, taille=(3.4, 1.0), mer=10, zmin=-1150)
    hiver = {"haie": "mur_grille", "haie_claire": "cloture_bois", "haie_sombre": "cloture_bois", "haie_basse": "muret_mousse", "haie_folle": "cloture_bois"}        # pas de haie verte sous la neige
    v.cloturer(lambda b: b.get("clot") and {k: hiver.get(q, q) for k, q in b["clot"].items()})
    J.poteaux(v)
    J.signalisation(v, feux=False, bus=2)
    J.pignons(v)
    J.lampadaires(v, pas=30)
    J.trottoirs(v, rues=("grande_rue", "rue_du_pont", "rue_de_la_gare", "rue_du_telepherique"))
    J.garees(v, part=.22)
    J.scenes_de_rue(v, 3)
    J.vie_de_rue(v)
    v.des.obj = [e for e in v.des.obj if not (e[0] == "arbre" and str(e[3]).startswith("buisson"))]
    for e in v.des.obj:                                                  # que des sapins ici, et quelques arbres morts : aucun feuillu vert, quelle que soit l'espèce demandée
        if e[0] == "arbre" and e[3] not in ("sapin_neige", "mort"):
            e[3], e[4] = "sapin_neige", int(e[4]) % 8
    J.arbres_modeles(v)
    v.sauver()
    print(n, "sapins ajoutés")
    return v


if __name__ == "__main__":
    import time
    t = time.time()
    v = dessiner()
    print("%.1f s" % (time.time() - t), sum(b.get("parent") is None for b in v.b), "bâtiments", len(v.b), "avec annexes", [(r.nom, round(r.L), "droit", r.droit()) for r in v.rues.values()])
    print("\n".join(v.avis))
    print(v.image(str(U.ILE / "planches/villes/belcourt_plan.jpg"), 3, noms="noms" in sys.argv))
