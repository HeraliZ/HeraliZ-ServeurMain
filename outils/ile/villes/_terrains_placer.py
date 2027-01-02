"""Choix des places des terrains de clan (02/01) : `python outils/ile/villes/zx_terrains.py placer [combien]`, après
`HZ_TERRAINS=photo python outils/ile/assembler.py plan` (le sol au passage des terrains) et un `jeu.py` (masque des bases, points du jeu).

Règles (demande du propriétaire, par la coordination) :
- carré de 37 × 37 libre et sec (le terrain de 31 et son bord de 3), terrain hors des zones interdites à la construction, 3 blocs de terrassement au plus,
  raccord en pente douce sur du sol libre seulement ;
- jamais à moins de 60 blocs (du bord du terrain) d'un lieu militaire, d'un bunker, d'une gare, d'une extraction, de la zone irradiée, d'une plage du
  cargo, d'une zone d'arrivée de joueurs (tout son disque) ; jamais deux terrains à moins de 90 blocs l'un de l'autre (bord à bord) ;
- pas de place nulle : un sommet voisin qui plonge dans la base (VUE : plus de 12 blocs au-dessus à 70 blocs du milieu, 18 à 110), une cuvette, un accès à
  pied coupé par l'eau ou par un mur de terre ;
- un tiers près d'une ville (80 à 200 blocs de ses maisons), un tiers en campagne au bord d'une voie (chemin de terre de moins de 60 blocs), un tiers
  reculé (forêt, hauteurs, bord de lac, loin de toute voie) ; tous les climats ; d'abord « au plus loin des autres », puis on remplit : pas de grille.
L'entrée regarde la voie la plus proche. Les identifiants (`t01`…) sont figés dès que la carte est en ligne : « placer » refait toute la liste et la
renumérote, il refuse donc de tourner s'il y en a déjà une (`--refaire` pour passer outre, avant la mise en ligne seulement) ; ensuite, on retouche la
liste à la main et un terrain retiré laisse un trou dans les numéros.
Les zones d'arrivée évitées sont celles du dernier `jeu.py` ; `jeu.py`, lui, écarte ensuite extractions et arrivées des terrains (`LOIN_TERRAIN`)."""
import json
import math
from pathlib import Path

import numpy as np
from scipy import ndimage as nd

import zx_terrains as ZT

ICI = ZT.ICI
O, N = 2048, 4096
R = ZT.R
VUE = (12.0, 18.0)                                                 # un sommet à 70 blocs du milieu, puis à 110, ne dépasse pas le terrain de plus que ça
ETALES = 0.2                                                        # part des terrains choisis « au plus loin des autres » avant de remplir
LOIN = 450.0                                                        # au-delà, deux terrains sont « assez loin » : la qualité de la place décide
VILLES = ("tcherno", "clairval", "port", "valmont", "belcourt", "marbois", "mirage", "vertigny")
GARDES = ("prison", "base_sentinelle", "silo", "radio", "aerodrome", "bunkers", "gares", "routes_postes")
CLIMATS = {10: "neige", 11: "neige", 8: "désert", 9: "savane", 14: "terres sèches", 13: "marais", 5: "forêt", 6: "forêt claire", 7: "sapins", 4: "prairie", 2: "plage", 3: "prairie", 15: "hauteurs"}


def _disque(m, x, z, r=0):
    """Un point, ou tout un disque de rayon r (zone d'arrivée : un joueur peut apparaître partout dedans)."""
    a, b, r = int(round(z)) + O, int(round(x)) + O, int(math.ceil(r))
    if r <= 0:
        if 0 <= a < N and 0 <= b < N:
            m[a, b] = True
        return
    a0, a1, b0, b1 = max(0, a - r), min(N, a + r + 1), max(0, b - r), min(N, b + r + 1)
    zz, xx = np.mgrid[a0:a1, b0:b1]
    m[a0:a1, b0:b1] |= np.hypot(zz - a, xx - b) <= r


def sources():
    """Le sol, le masque des bases remis à la taille de l'île, et les cartes de distance dont le choix a besoin."""
    q = np.load(ZT.PHOTO)
    T = {k: q[k] for k in q.files}
    s = T["h"].astype(np.float32) + 1 + T["n"].astype(np.float32) / 8
    occ, sec = T["occupe"], T["eau"] < -90
    J = ICI / "sorties/jeu"
    zc = json.loads((J / "depot/serveur/config/crac/zones_construction.json").read_text(encoding="utf-8"))
    from PIL import Image, ImageDraw
    m = np.asarray(Image.open(J / "depot/serveur/config/crac" / zc["masque"])) != 0
    pas, x0, z0 = zc["pas"], zc["x0"], zc["z0"]
    inter = np.ones((N, N), bool)
    zz, xx = np.mgrid[0:N, 0:N]
    a, b = (zz - O - z0) // pas, (xx - O - x0) // pas
    ok = (a >= 0) & (a < m.shape[0]) & (b >= 0) & (b < m.shape[1])
    inter[ok] = m[a[ok], b[ok]]
    # lieux à tenir à 60 blocs : emprises militaires, bunkers, gares ; points du jeu ; zone irradiée ; plages du cargo
    evite = np.zeros((N, N), bool)
    poses = json.loads((ICI / "sorties/poses.json").read_text(encoding="utf-8"))
    ville = np.zeros((N, N), bool)
    for p in poses:
        l, _, d, _ = p["taille"]
        if not l:
            continue
        c = (slice(max(0, p["z"] + O), p["z"] + O + d), slice(max(0, p["x"] + O), p["x"] + O + l))
        if p["genre"] in ("militaire", "bunker", "gare", "souterrain") or p["ville"] in GARDES:
            evite[c] = True
        if p["ville"] in VILLES and p["genre"] not in ("petit", "ruine"):
            ville[c] = True
    pts = json.loads((J / "points.json").read_text(encoding="utf-8"))
    for e in pts["extractions"]:
        _disque(evite, e[2], e[4])
    for e in pts["arrivees"]:
        _disque(evite, e[1], e[3], e[4])
    for e in pts["bunkers"]:
        _disque(evite, e[1], e[3])
    for e in pts["t7"]:
        _disque(evite, e[2], e[4])
    for e in pts["lieux"]:
        if e[0] == "gare":
            _disque(evite, e[2], e[3])
    f = ICI.parents[1] / "serveur/config/heraliz_evenements/cargo_mouillages.json"
    if f.exists():
        def plages(o):
            if isinstance(o, dict):
                for k, v in o.items():
                    if k == "plage" and isinstance(v, (list, dict)):
                        yield from _points(v)
                    else:
                        yield from plages(v)
            elif isinstance(o, list):
                for v in o:
                    yield from plages(v)
        for x, z in plages(json.loads(f.read_text(encoding="utf-8"))):
            _disque(evite, x, z)
    im = Image.new("1", (N, N))
    dr = ImageDraw.Draw(im)
    for p in zc["polygones"]:
        if p["genre"] == "radiation":
            dr.polygon([(x + O, z + O) for x, z in p["points"]], fill=1)
    evite |= np.asarray(im)
    hameau = np.zeros((N, N), bool)
    for p in poses:
        l, _, d, _ = p["taille"]
        if l and p["ville"] == "hameaux" and p["genre"] not in ("petit", "ruine", "militaire"):
            hameau[max(0, p["z"] + O):p["z"] + O + d, max(0, p["x"] + O):p["x"] + O + l] = True
    return T, s, occ, sec, inter, evite, ville, hameau


def _points(o):
    if isinstance(o, dict):
        if "x" in o and "z" in o:
            yield o["x"], o["z"]
        for v in o.values():
            yield from _points(v)
    elif isinstance(o, list):
        if len(o) in (2, 3) and all(isinstance(q, (int, float)) for q in o):
            yield o[0], o[-1]
        else:
            for v in o:
                yield from _points(v)


def _carre(m, c, plus=True):
    """Vrai au milieu d'un carré de côté c qui contient (plus) ou ne contient que (moins) des cases vraies."""
    f = nd.maximum_filter if plus else nd.minimum_filter
    return f(m.astype(np.uint8), c) > 0


def candidats(dire=print):
    """Toutes les places qui tiennent les règles, examinées une par une : liste de dicts (sans identifiant), et le sol."""
    T, s, occ, sec, inter, evite, ville, hameau = sources()
    f32 = np.float32
    C37, C31 = 2 * R + 1, ZT.COTE
    route = np.isin(occ, (1, 2))
    droute, iroute = nd.distance_transform_edt(~route, return_indices=True)
    libre = (occ == 0) & sec
    ecart = nd.maximum_filter(s, C37) - nd.minimum_filter(s, C37)
    pres_evite = nd.distance_transform_edt(~evite) < ZT.INTERDIT
    dville = nd.minimum_filter(nd.distance_transform_edt(~ville).astype(f32), C31)      # du bord du terrain à la première maison de ville
    dhameau = nd.minimum_filter(nd.distance_transform_edt(~hameau).astype(f32), C31)
    droute31 = nd.minimum_filter(droute.astype(f32), C31)
    quart = s[::4, ::4]
    h70 = np.repeat(np.repeat(nd.maximum_filter(quart, 35), 4, 0), 4, 1)[:N, :N]         # plus haut point à 70 blocs du milieu, puis à 110
    h110 = np.repeat(np.repeat(nd.maximum_filter(quart, 55), 4, 0), 4, 1)[:N, :N]
    moy = nd.uniform_filter(s, 81)
    foret = nd.uniform_filter(T["foret"].astype(f32), 61)
    # lacs et rivières : l'eau qui ne touche pas le bord de la carte
    lab, _ = nd.label(~sec)
    lac = ~sec & (lab != lab[0, 0])
    dlac = nd.minimum_filter(nd.distance_transform_edt(~lac).astype(f32), C31)
    # accès à pied : morceau de terre ferme, sans marche de plus d'un bloc, qui porte le plus de voies
    gz, gx = np.abs(np.diff(s, axis=0, prepend=s[:1])), np.abs(np.diff(s, axis=1, prepend=s[:, :1]))
    marche = sec & (np.maximum(gz, gx) <= 1.01) & (occ != 9)
    lab, _ = nd.label(marche)
    pied = lab == np.bincount(lab[route & marche]).argmax()
    zz, xx = np.mgrid[0:N, 0:N]
    base = _carre(libre, C37, False) & ~_carre(inter, C31) & (ecart <= 2 * ZT.TERRASSEMENT + .01) & ~_carre(pres_evite, C31) & (s >= 65) \
        & (h70 - s <= VUE[0]) & (h110 - s <= VUE[1]) & (s >= moy - 1.5) & (dville >= 80) \
        & (zz > 90) & (xx > 90) & (zz < N - 90) & (xx < N - 90)
    pas = 3
    base[:, np.arange(N) % pas != 1] = False
    base[np.arange(N) % pas != 1] = False
    haut_seuil = float(np.percentile(s[sec & (s >= 65)], 80))
    foret_seuil = float(np.percentile(foret[sec & (s >= 65)], 65))
    d = ZT.dehors(R + ZT.LARGE)
    w = R + ZT.LARGE
    carre = d <= 0
    out = []
    for a, b in zip(*np.nonzero(base)):
        a, b = int(a), int(b)
        c = (slice(a - w, a + w + 1), slice(b - w, b + w + 1))
        loc = s[c]
        med = float(np.median(loc[carre]))
        cible, terr = min(((v, float(np.abs(loc[carre] - v).max())) for v in (np.floor(med), np.ceil(med))), key=lambda e: e[1])
        if terr > ZT.TERRASSEMENT:
            continue
        neuf = ZT.raccord(loc, d, cible)
        if ((np.abs(neuf - loc) > .06) & ~libre[c]).any():
            continue
        if max(np.abs(np.diff(neuf, axis=0)).max(), np.abs(np.diff(neuf, axis=1)).max()) > max(1.0, np.abs(np.diff(loc, axis=0)).max(), np.abs(np.diff(loc, axis=1)).max()):
            continue                                                  # le raccord ferait une marche plus raide que le sol d'avant
        ra, rb = int(iroute[0][a, b]), int(iroute[1][a, b])              # la voie la plus proche : l'entrée la regarde
        vx, vz = rb - b, ra - a
        sens = ("east" if vx > 0 else "west") if abs(vx) >= abs(vz) else ("south" if vz > 0 else "north")
        dx, dz = ZT.VEC[sens]
        ea, eb = a + dz * (R + 1), b + dx * (R + 1)
        if not pied[ea + dz * 2, eb + dx * 2] and not pied[ea + dz * 6, eb + dx * 6]:
            continue                                                  # on n'y arrive pas à pied
        chemin = None
        ra, rb = int(iroute[0][ea, eb]), int(iroute[1][ea, eb])
        if np.hypot(ra - ea, rb - eb) <= ZT.CHEMIN:
            cases = ZT.trace(b - O, a - O, sens, (rb - O, ra - O))
            za, xb = np.array([k[1] + O for k in cases]), np.array([k[0] + O for k in cases])
            o = occ[za, xb]
            hp = s[za, xb]
            if sec[za, xb].all() and np.isin(o, (0, 1, 2, 3)).all() and (np.maximum(np.abs(za - a), np.abs(xb - b)) > R).all() and (len(hp) < 5 or np.abs(hp[4:] - hp[:-4]).max() <= 1.5):
                chemin = [rb - O, ra - O]
        dv, dh = float(dville[a, b]), float(dhameau[a, b])
        if dv <= 200:
            genre, pres = "ville", "ville"
        elif chemin is not None:
            genre, pres = "campagne", ("hameau" if dh <= 200 else "")
        elif droute31[a, b] > ZT.CHEMIN:
            genre, pres = "recule", ""
        else:
            continue                                                  # une voie à côté, mais pas de chemin possible : ni campagne ni reculé
        cadre = "bord de l'eau" if 6 <= dlac[a, b] <= 70 else "forêt" if foret[a, b] >= foret_seuil else "hauteurs" if s[a, b] >= haut_seuil else "pré"
        out.append(dict(x=b - O, y=int(cible) - 1, z=a - O, sens=sens, genre=genre, climat=CLIMATS.get(int(T["bio"][a, b]), "prairie"), cadre=cadre, chemin=chemin,
                        terrassement=round(terr, 2), hameau=round(dh) if dh <= 200 else None, ville=round(dv) if dv <= 200 else None))
    dire("places possibles, examinées de près : %d (%s)" % (len(out), ", ".join("%s %d" % (g, sum(1 for t in out if t["genre"] == g)) for g in ZT.GENRES)))
    return out


def ecart_terrains(x, z, X, Z):
    """Distance bord à bord entre le terrain (x, z) et les terrains (X, Z), carrés de 31."""
    return np.hypot(np.maximum(np.abs(X - x) - ZT.COTE, 0), np.maximum(np.abs(Z - z) - ZT.COTE, 0))


def placer(combien=72, dire=print):
    K = candidats(dire)
    X, Z = np.array([t["x"] for t in K], np.float32), np.array([t["z"] for t in K], np.float32)
    G = np.array([ZT.GENRES.index(t["genre"]) for t in K])
    qual = np.array([(1 - t["terrassement"] / 12) * (1.25 if t["genre"] == "recule" and t["cadre"] != "pré" else 1.0) * (1.1 if t["chemin"] else 1.0) for t in K], np.float32)
    pris = np.full(len(K), 1e9, np.float32)
    L, compte, climats = [], [0, 0, 0], {}
    cible_g = [combien // 3, combien // 3, combien - 2 * (combien // 3)]
    epuise = set()
    while sum(compte) < combien:
        ouverts = [i for i in range(3) if i not in epuise]
        if not ouverts:
            break
        if all(compte[i] >= cible_g[i] for i in ouverts):             # un genre n'a plus de place : les autres prennent le reste
            for i in ouverts:
                cible_g[i] += 1
        g = min((i for i in ouverts if compte[i] < cible_g[i]), key=lambda i: compte[i] / cible_g[i])
        rare = np.array([1.0 / (1 + climats.get(t["climat"], 0)) for t in K], np.float32)
        if len(L) < ETALES * combien:                                   # d'abord les places les plus loin les unes des autres : toute l'île est servie
            v = np.where((G == g) & (pris >= ZT.VOISIN + 2), np.minimum(pris, LOIN) * (1 + .5 * rare) * qual, 0)
        else:                                                         # puis on remplit : la place libre la plus proche d'un terrain déjà pris (c'est ce qui en loge le plus)
            v = np.where((G == g) & (pris >= ZT.VOISIN + 2), (2000 - np.minimum(pris, 1500)) * (1 + .15 * rare) * qual, 0)
        i = int(v.argmax())
        if v[i] <= 0:
            epuise.add(g)
            continue
        t = K[i]
        climats[t["climat"]] = climats.get(t["climat"], 0) + 1
        compte[g] += 1
        L.append(dict(t))
        pris = np.minimum(pris, ecart_terrains(t["x"], t["z"], X, Z))
    L.sort(key=lambda t: ((t["z"] + O) // 512, t["x"]))                 # numéros dans l'ordre de la carte, du nord au sud, d'ouest en est
    for k, t in enumerate(L):
        t["id"] = "t%02d" % (k + 1)
    ecrire_liste(L)
    dire("%d terrains : %s ; climats : %s ; cadres : %s ; avec chemin : %d ; terrassement moyen %.1f, au plus %.1f" % (
        len(L), ", ".join("%s %d" % (g, compte[i]) for i, g in enumerate(ZT.GENRES)), ", ".join("%s %d" % c for c in sorted(climats.items(), key=lambda c: -c[1])),
        ", ".join("%s %d" % (c, sum(1 for t in L if t["cadre"] == c)) for c in sorted({t["cadre"] for t in L})),
        sum(1 for t in L if t["chemin"]), np.mean([t["terrassement"] for t in L]) if L else 0, max([t["terrassement"] for t in L], default=0)))
    return L


def ecrire_liste(L):
    champs = ("id", "x", "y", "z", "sens", "genre", "climat", "cadre", "chemin", "terrassement")
    aide = ("Terrains de clan : id figé (ne jamais renuméroter : un terrain retiré laisse un trou), x y z du bloc de sol au milieu du carré de 31 × 31, sens de l'entrée, "
            "genre (ville, campagne, recule), chemin : case de voie que rejoint le chemin de terre (ou null). Écrit par « villes/zx_terrains.py placer » ; "
            "retouche à la main permise, puis « villes/zx_terrains.py ecrire » et le contrôle revue/c8_terrains.py.")
    ZT.PLACES.write_text('{\n"_aide": %s,\n"terrains": [\n%s\n]\n}\n' % (json.dumps(aide, ensure_ascii=False), ",\n".join(json.dumps({c: t.get(c) for c in champs}, ensure_ascii=False) for t in L)),
                         encoding="utf-8")
