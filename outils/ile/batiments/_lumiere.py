"""Lumière des bâtiments, calculée comme dans le jeu, et lampes ajoutées là où l'on n'y verrait rien.

    from _lumiere import lumiere, eclairer, pieces
    lampes, jour = lumiere(v)      niveaux 0 à 15, case par case (mêmes indices que v.a) : lampes seules, puis jour à midi (fenêtres, verrières, toits crevés)
    eclairer(v)                    ajoute les lampes manquantes et renvoie leur nombre ; lampe=None : choisie selon le genre du bâtiment et la hauteur de la pièce
    adoucir(v)                     lumière douce et invisible (minecraft:light) dans les pièces encore trop sombres pour voir les meubles ; renvoie le nombre de points
    pieces(v)                      [(cases, niveau moyen à hauteur d'yeux, part des cases sous 5, (x, y, z) d'une case)] pour chaque pièce où l'on peut aller

Règles d'eclairer : une pièce qui a déjà `mini` (jour compris) n'est pas touchée ; jamais deux lampes à moins de 7 blocs l'une de l'autre par le chemin de la lumière ;
jamais de lampe rouge ; rien du tout si v.notes["sombre"] est vrai. Un bâtiment qui pose lui-même ses lampes garde les siennes.
Les niveaux viennent du code des mods (24/12), pas de blocs.DEFS, qui compte 0 pour la plupart de nos lampes."""
import numpy as np
from numba import njit
from scipy import ndimage as nd

import blocs as B
from volume import SANS_CORPS

_D, _U, _C = "heraliz_decors:", "heralisz_utils:", "heralizcasino:"
NIVEAUX = {_D + k: n for k, n in dict(
    console_radar=7, cristaux_mine=10, feu_phare=15, flaque_toxique=5, guirlande=11, lampadaire_salon=13, lampe_mineur=15, lampe_orientale_sol=14, lampe_suspendue=15, lampe_urgence=11,
    lanterne_fer=14, lanterne_orientale=14, lanterne_orientale_murale=13, liquide_toxique=7, lumiere_phare=15, lustre_oriental=14, neon_plafonnier=13, poele_a_bois_arctique=7, projecteur=15,
    pupitre_commande=5, lampe_rouge_fixe=15, lampe_rouge_clignotante=15, gyrophare=15).items()}
NIVEAUX.update({_U + "lampadaire_tete_allumee": 12, _U + "liquide_radioactif": 10})
NIVEAUX.update({_C + k: n for k, n in dict(
    enseigne_casino=12, panneau_ouvert=7, ecran_jackpot=9, fleche_neon=10, neon_mural=11, tele_crt=6, baril_feu=15, lampe_grillagee=13, ampoule_fil=12, touret_table=7, lustre=15, neon_plafond=13,
    graffiti_caisse=6, rechaud=6, radio_cassette=4, graffiti_vip=9, lampe_banquier=10, lingots=3, applique_laiton=11, juke_box=9).items()})
_ALLUMES = {"campfire": 15, "soul_campfire": 10, "furnace": 13, "blast_furnace": 13, "smoker": 13, "redstone_lamp": 15, "redstone_torch": 7, "redstone_wall_torch": 7}
_CLAIRS = ("glass", "verriere", "hublot", "treillis", "barreaux", "grillage", "bars", "glace_claire", "slime_block", "honey_block")
BAS, HAUT, NORD, SUD, OUEST, EST = 1, 2, 4, 8, 16, 32
_COTE = {"north": NORD, "south": SUD, "west": OUEST, "east": EST}
_T = {}


def _table(i):
    """(émis, frein à la lumière 0-15, faces qui l'arrêtent, le jour descend sans perte, on peut pendre une lampe dessous, corps : 0 passe 1 plein 2 demi 3 échelle 4 porte)"""
    if i in _T:
        return _T[i]
    if i < 2:
        r = (0, 0, 0, 1, 0, 0)
    else:
        e = B.NOMS[i]
        b, p = B.decouper(e)
        c, q = b.split(":")[1], B.DEFS[b]
        em = NIVEAUX.get(b)
        if em is None:
            em = q["lum"] if b.startswith("minecraft:") else 0
            if c in _ALLUMES:
                em = _ALLUMES[c] if p.get("lit", "true") == "true" else 0
            elif c == "light":
                em = int(p.get("level", 15))
            elif c.endswith("candle"):
                em = 3 * int(p.get("candles", 1)) if p.get("lit") == "true" else 0
        elif p.get("lit") == "false" or p.get("allume") == "false":
            em = 0
        frein, faces, jour = 0, 0, 1
        if c.endswith(("_slab", "_dalle")):
            t = p.get("type", "bottom")
            frein, faces = (15, 0) if t == "double" else (0, BAS if t == "bottom" else HAUT)
        elif c.endswith(("_stairs", "_escalier")):
            faces = (BAS if p.get("half", "bottom") == "bottom" else HAUT) | _COTE.get(p.get("facing", "north"), 0)
        elif c == "tinted_glass":
            frein = 15
        elif any(t in c for t in _CLAIRS):
            pass
        elif "leaves" in c or c in ("water", "ice", "frosted_ice", "lava", "cobweb"):
            frein, jour = 1, 0
        elif c in ("farmland", "dirt_path", "snow") or c.startswith("couche_"):
            n = int(p.get("layers", p.get("niveau", 1)))
            frein, faces = (15, 0) if n == 8 and c not in ("farmland", "dirt_path") else (0, BAS)
        elif q["plein"]:
            frein = 15
        if frein == 15:
            jour = 0
        pend = 1 if q["plein"] or faces & BAS and c.endswith(("_slab", "_dalle", "_stairs", "_escalier")) or c.endswith(("_slab", "_dalle", "_stairs", "_escalier")) and faces & HAUT else 0
        if "hinge" in q["p"] or "part_role" in q["p"] or c == "universal_machine_part":
            corps = 4
        elif c in SANS_CORPS or c == "gravats" and p.get("taille") == "petit":
            corps = 0
        elif c in ("ladder", "vine") or c.startswith("echelle"):
            corps = 3
        elif c.endswith(("_slab", "_dalle", "_stairs", "_escalier")):
            corps = 2 if p.get("type", p.get("half", "bottom")) == "bottom" else 1
        elif c.endswith(("_carpet", "_button", "_sign", "_banner", "torch", "_trapdoor", "_fence_gate")) or c in ("snow", "couche_neige", "garde_corps", "jonchee", "papiers_au_sol", "cables_au_sol") or c.startswith("tapis_"):
            corps = 0
        else:
            corps = 1 if q["dur"] else 0
        r = (int(em), frein, faces, jour, pend, corps)
    _T[i] = r
    return r


def _tables(v):
    ids = np.unique(v.a)
    t = np.zeros((int(ids[-1]) + 1, 6), np.uint8)
    for i in ids:
        t[int(i)] = _table(int(i))
    return t


@njit(cache=True)
def _diffuser(N, frein, faces, libre, qy, qz, qx, n):
    """Répand la lumière déjà notée dans N depuis les n premières cases de la file. libre : 1 = source, ses propres faces ne l'arrêtent pas."""
    H, P, L = N.shape
    m, i = qy.size, 0
    while i != n:
        y, z, x = qy[i], qz[i], qx[i]
        i = i + 1 if i + 1 < m else 0
        l = N[y, z, x]
        if l < 2:
            continue
        f = 0 if libre[y, z, x] else faces[y, z, x]
        for d in range(6):
            a, b, c = y, z, x
            if d == 0:
                a -= 1; s, o = 1, 2
            elif d == 1:
                a += 1; s, o = 2, 1
            elif d == 2:
                b -= 1; s, o = 4, 8
            elif d == 3:
                b += 1; s, o = 8, 4
            elif d == 4:
                c -= 1; s, o = 16, 32
            else:
                c += 1; s, o = 32, 16
            if a < 0 or b < 0 or c < 0 or a >= H or b >= P or c >= L:
                continue
            k = frein[a, b, c]
            if k == 15 or f & s or faces[a, b, c] & o:
                continue
            w = l - (k if k > 1 else 1)
            if w > N[a, b, c]:
                N[a, b, c] = w
                qy[n], qz[n], qx[n] = a, b, c
                n = n + 1 if n + 1 < m else 0
    return 0


@njit(cache=True)
def _jour(N, frein, faces, jour, sol, couvert, qy, qz, qx):
    """Jour à midi : 15 tant que rien n'arrête la descente ; le bord du volume au-dessus du sol donne dehors. couvert[z, x] = première case sous un toit (en partant du haut)."""
    H, P, L = N.shape
    n = 0
    for z in range(P):
        for x in range(L):
            direct = True
            for y in range(H - 1, -1, -1):
                k, f = frein[y, z, x], faces[y, z, x]
                if direct and (k == 15 or f & 2):
                    direct = False
                    couvert[z, x] = y
                if direct:
                    N[y, z, x] = 15 if jour[y, z, x] else 15 - k
                    if not jour[y, z, x] or f & 1:
                        direct = False
                        couvert[z, x] = y
                elif y > sol and (x == 0 or z == 0 or x == L - 1 or z == P - 1) and k != 15:
                    N[y, z, x] = 14
                if N[y, z, x] > 1:
                    qy[n], qz[n], qx[n] = y, z, x
                    n += 1
            if direct:
                couvert[z, x] = -1
    return n


def _preparer(v):
    """Tout ce qu'il faut pour un volume : tables par case, terrain autour."""
    t = _tables(v)
    A = v.a
    frein, faces = t[A, 1], t[A, 2]
    vide = A == 0
    bas = np.zeros(A.shape[0], bool)
    bas[:v.cave + 1] = True
    terre = vide & bas[:, None, None]
    if v.notes.get("sol") != "eau":
        frein[terre] = 15
    else:
        frein[terre] = 1
    return t, frein, faces, terre


def _file(n):
    return np.zeros(n, np.int32), np.zeros(n, np.int32), np.zeros(n, np.int32)


def _lampes(v, t, frein, faces):
    em = t[v.a, 0]
    N = em.copy()
    q = _file(v.a.size + 8)
    s = np.argwhere(em > 1)
    q[0][:len(s)], q[1][:len(s)], q[2][:len(s)] = s[:, 0], s[:, 1], s[:, 2]
    _diffuser(N, frein, faces, (em > 0).astype(np.uint8), *q, len(s))
    return N, em


def _ciel(v, t, frein, faces):
    N = np.zeros(v.a.shape, np.uint8)
    q = _file(v.a.size + 8)
    couvert = np.zeros(v.a.shape[1:], np.int32)
    n = _jour(N, frein, faces, t[v.a, 3], v.cave, couvert, *q)
    _diffuser(N, frein, faces, np.zeros(v.a.shape, np.uint8), *q, n)
    return N, couvert


def lumiere(v):
    """(lampes, jour à midi) : niveaux 0 à 15, mêmes indices que v.a."""
    t, frein, faces, _ = _preparer(v)
    return _lampes(v, t, frein, faces)[0], _ciel(v, t, frein, faces)[0]


def _marche(v, t, terre, couvert):
    """Cases (pieds) où l'on peut aller, à l'abri ; et numéro de pièce de chacune (portes et marches séparent les pièces)."""
    C = t[v.a, 5]
    C[terre] = 1
    H = C.shape[0]
    S = np.zeros(C.shape, bool)
    tete = np.zeros(C.shape, bool)
    tete[:-1] = (C[1:] != 1) & (C[1:] != 2)
    appui = (C == 2) | (C == 3)
    appui[1:] |= (C[:-1] == 1) | (C[:-1] == 2) | (C[:-1] == 4)
    S = (C != 1) & tete & appui
    lab, n = nd.label(S, np.ones((3, 3, 3), bool))
    yy = np.arange(H)[:, None, None]
    abri = yy < couvert[None]
    g = np.zeros(n + 1, bool)
    dehors = S & ~abri & (yy <= v.cave + 3) & (yy >= v.cave - 1)
    g[np.unique(lab[dehors])] = True
    for e in v.notes.get("entrees", []):
        x, y, z = e["p"]
        y += v.cave
        g[np.unique(lab[max(0, y - 1):y + 2, max(0, z - 1):z + 2, max(0, x - 1):x + 2])] = True
    g[0] = False
    R = S & abri & g[lab]
    k = np.zeros((3, 3, 3), bool)
    k[1] = [[0, 1, 0], [1, 1, 1], [0, 1, 0]]
    P, m = nd.label(R & (C != 4) & (C != 3), k)
    return R, P, m, C


def pieces(v, mini=5, cases=6):
    t, frein, faces, terre = _preparer(v)
    N, _ = _lampes(v, t, frein, faces)
    J, couvert = _ciel(v, t, frein, faces)
    _, P, m, _ = _marche(v, t, terre, couvert)
    E = np.zeros(N.shape, np.uint8)
    E[:-1] = np.maximum(N, J)[1:]
    out = []
    for i, s in enumerate(nd.find_objects(P), 1):
        q = P[s] == i
        n = int(q.sum())
        if n >= cases:
            a = np.argwhere(q)[n // 2] + [k.start for k in s]
            e = E[s][q]
            out.append((n, float(e.mean()), float((e < mini).mean()), (int(a[2]), int(a[0]) - v.cave, int(a[1]))))
    return out


# ------------------------------------------------------------------------------------------------ choix des lampes
SUSPENDUE, LANTERNE, ORIENT = "d:lampe_suspendue[taille=%s]", "d:lanterne_fer[facing=south,pose=plafond]", "d:lanterne_orientale[facing=south,pose=plafond]"
NEON, URGENCE, AMPOULE = "d:neon_plafonnier[facing=%s]", "d:lampe_urgence", "c:ampoule_fil[facing=south,lit=true]"


def choisir(genre, nom, haut, cases, sous_sol):
    """Lampe d'une pièce : genre du bâtiment, hauteur libre (en blocs, pieds compris), nombre de cases, au-dessous du sol ou non."""
    if haut < 3:
        return NEON                                                      # plafond bas : la réglette est la seule assez plate
    if genre in ("maison", "chalet"):
        return AMPOULE if sous_sol else SUSPENDUE % ("petit" if haut == 3 else "moyen")
    if genre in ("ferme", "ruine", "petit"):
        return LANTERNE if genre != "petit" else AMPOULE
    if genre == "desert":
        return ORIENT
    if genre == "immeuble":
        return NEON if sous_sol or cases < 12 else SUSPENDUE % "petit"
    if haut > 5:
        return SUSPENDUE % "grand"
    if genre in ("militaire", "industrie", "bunker", "maritime", "arctique") and (cases < 9 or sous_sol and cases < 24):
        return URGENCE
    return NEON


@njit(cache=True)
def _meilleure(cy, cz, cx, bonus, sy, sz, sx, portee):
    """Candidat qui éclaire le plus de cases sombres (distance en pas), un peu avantagé s'il est loin des murs."""
    best, bi, bg = -1.0, -1, 0
    for i in range(cy.size):
        g = 0
        for j in range(sy.size):
            if abs(cy[i] - sy[j]) + abs(cz[i] - sz[j]) + abs(cx[i] - sx[j]) <= portee:
                g += 1
        s = g * (1.0 + 0.10 * bonus[i])
        if s > best:
            best, bi, bg = s, i, g
    return bi, bg


def eclairer(v, lampe=None, mini=5, maxi=160, ecart=7):
    """Ajoute les lampes manquantes ; renvoie leur nombre. `lampe` : toujours celle-là ; None : selon le genre du bâtiment."""
    if v.notes.get("sombre"):
        return 0
    genre = "maison"
    try:
        import registre
        genre = registre.TOUS[v.nom]["genre"]
    except Exception:  # noqa: BLE001
        pass
    t, frein, faces, terre = _preparer(v)
    N, em = _lampes(v, t, frein, faces)
    J, couvert = _ciel(v, t, frein, faces)
    _, P, m, C = _marche(v, t, terre, couvert)
    if not m:
        return 0
    A, H = v.a, v.a.shape[0]
    air = (A == 1) | (A == 0) & ~terre
    pend = t[A, 4].astype(bool)
    q = _file(A.size + 8)
    libre = (em > 0).astype(np.uint8)
    # distance à la lampe la plus proche, par le chemin de la lumière : 16 - distance
    V = np.where(em >= 9, 16, 0).astype(np.uint8)
    s = np.argwhere(V)
    q[0][:len(s)], q[1][:len(s)], q[2][:len(s)] = s[:, 0], s[:, 1], s[:, 2]
    _diffuser(V, frein, faces, libre, *q, len(s))
    dessus = np.full(A.shape, H, np.int32)                               # première case prise au-dessus de chaque case d'air
    for y in range(H - 1, -1, -1):
        dessus[y] = np.where(air[y], dessus[y + 1] if y + 1 < H else H, y)
    pose = 0
    for i, o in enumerate(nd.find_objects(P), 1):
        oy, oz, ox = (k.start for k in o)
        M = P[o] == i
        c = np.argwhere(M) + [oy, oz, ox]
        if len(c) < 3 or oy + 1 >= H:
            continue
        yeux = (c[:, 0] + 1, c[:, 1], c[:, 2])
        E = np.maximum(N[yeux], J[yeux])
        noir = E < mini
        if noir.mean() <= 0.12 or len(c) < 9 and E.mean() >= mini:
            continue
        # plafond au-dessus de chaque case
        y0 = oy
        plat = nd.distance_transform_cdt(np.pad(M[0], 1), "chessboard")[1:-1, 1:-1]
        hc = dessus[y0 + 1, c[:, 1], c[:, 2]]
        k = (hc < H) & (hc - y0 >= 2)
        k[k] = pend[hc[k], c[k, 1], c[k, 2]]
        if not k.any():
            continue
        cand = np.stack([hc[k] - 1, c[k, 1], c[k, 2]], 1).astype(np.int32)
        haut = hc[k] - y0
        h = int(np.median(haut))
        nom = lampe or choisir(genre, v.nom, h, len(c), y0 < v.cave)
        if "%s" in nom:
            nom = nom % ("south" if M.shape[2] >= M.shape[1] else "east")
        ident = B.ID(nom)
        niveau = _table(ident)[0] or 13
        # jamais plus de 4 blocs au-dessus des pieds : au-delà, une chaîne
        cand[:, 0] = np.minimum(cand[:, 0], y0 + 4)
        ok = (np.abs(haut - h) <= 1) & (cand[:, 0] - y0 >= (2 if h > 2 else 1))
        cand, haut = cand[ok], haut[ok]
        while len(cand) and noir.any() and pose < maxi:
            loin = V[cand[:, 0], cand[:, 1], cand[:, 2]] <= 16 - ecart
            cand, haut = cand[loin], haut[loin]
            if not len(cand):
                break
            d = c[noir]
            bonus = np.minimum(plat[cand[:, 1] - oz, cand[:, 2] - ox], 5).astype(np.float64)
            k, gain = _meilleure(cand[:, 0], cand[:, 1], cand[:, 2], bonus, (d[:, 0] + 1).astype(np.int32), d[:, 1].astype(np.int32), d[:, 2].astype(np.int32), niveau - mini)
            if gain < 3 and gain < noir.sum():
                break
            y, z, x = (int(a) for a in cand[k])
            for yy in range(y + 1, y0 + int(haut[k])):
                A[yy, z, x] = B.ID("chain[axis=y]")
            A[y, z, x] = ident
            pose += 1
            for tab, val in ((N, niveau), (V, 16)):
                if tab[y, z, x] < val:
                    tab[y, z, x] = val
                    libre[y, z, x] = 1
                    q[0][0], q[1][0], q[2][0] = y, z, x
                    _diffuser(tab, frein, faces, libre, *q, 1)
            noir = np.maximum(N[yeux], J[yeux]) < mini
            if noir.mean() <= 0.05:
                break
    return pose


# ------------------------------------------------------------------------------------------------ lumière douce
def adoucir(v, clair=9, maxi=1200):
    """Entre les lampes, un coin de pièce restait à 5 : on n'y voit pas les meubles. Des points de lumière invisibles (minecraft:light, un bloc au-dessus de la tête,
    sans corps et sans image) portent toute la pièce à `clair` au moins ; les lampes gardent leurs taches plus vives. Coût en jeu : rien, la lumière est rangée dans la carte.
    Un point toutes les treize cases (chaque case est à deux pas d'un point), puis les coins oubliés un par un."""
    if v.notes.get("sombre"):
        return 0
    t, frein, faces, terre = _preparer(v)
    N, em = _lampes(v, t, frein, faces)
    J, couvert = _ciel(v, t, frein, faces)
    _, P, m, _ = _marche(v, t, terre, couvert)
    if not m:
        return 0
    A, H = v.a, v.a.shape[0]
    air = (A == 1) | (A == 0) & ~terre
    q = _file(A.size + 8)
    libre = (em > 0).astype(np.uint8)
    niveau = min(15, clair + 3)
    ident = B.ID("minecraft:light[level=%d,waterlogged=false]" % niveau)
    pose = 0

    def point(y, z, x):
        A[y, z, x] = ident
        air[y, z, x] = False
        if N[y, z, x] < niveau:
            N[y, z, x] = niveau
            libre[y, z, x] = 1
            q[0][0], q[1][0], q[2][0] = y, z, x
            _diffuser(N, frein, faces, libre, *q, 1)

    def dessus(y, z, x):
        """Un bloc au-dessus de la tête, sinon à hauteur des yeux (plafond bas)."""
        for yy in (y + 2, y + 1):
            if yy < H and air[yy, z, x]:
                return yy
        return -1

    for i, o in enumerate(nd.find_objects(P), 1):
        oy = o[0].start
        c = np.argwhere(P[o] == i) + [k.start for k in o]
        if len(c) < 3 or oy + 1 >= H:
            continue
        yeux = (c[:, 0] + 1, c[:, 1], c[:, 2])
        noir = np.maximum(N[yeux], J[yeux]) < clair
        if noir.mean() <= 0.08:
            continue
        D = np.zeros(A.shape[1:], bool)
        D[c[noir, 1], c[noir, 2]] = True
        D = nd.binary_dilation(D, nd.generate_binary_structure(2, 1), 2)
        for y, z, x in c[(2 * c[:, 2] + 3 * c[:, 1]) % 13 == 0]:
            if D[z, x] and pose < maxi:
                yy = dessus(y, z, x)
                if yy >= 0:
                    point(yy, z, x)
                    pose += 1
        for y, z, x in c:
            if pose >= maxi:
                break
            if max(N[y + 1, z, x], J[y + 1, z, x]) < clair - 1:
                yy = dessus(y, z, x)
                if yy >= 0:
                    point(yy, z, x)
                    pose += 1
    return pose
