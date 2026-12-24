"""Règles d'allègement des pièces et contrôle par images."""
import re, collections
from alleger import *
import alleger as A1
MINCE = re.compile(r"ghillie_laniere|harnais_(av|ar)_|sous_menton|harnais_menton|perche|sangle|laniere|bout_[dg]")
def fusion(d):
    """Colle deux facettes voisines du même plan dont l'image se suit (aucun changement à l'écran)."""
    k = 0
    for part, fs in d.get("faces", {}).items():
        encore = True
        while encore:
            encore = False; idx = {}
            for i, f in enumerate(fs):
                if len(f["uv"]) == 4: q = np.array(f["v"], float).reshape(4, 3); idx.setdefault((tuple(np.round(q[0], 2)), tuple(np.round(q[3], 2)), "g"), []).append(i); idx.setdefault((tuple(np.round(q[0], 2)), tuple(np.round(q[1], 2)), "h"), []).append(i)
            for i, f in enumerate(fs):
                if len(f["uv"]) != 4: continue
                q = np.array(f["v"], float).reshape(4, 3); u = f["uv"]
                for cle, sens in (((tuple(np.round(q[1], 2)), tuple(np.round(q[2], 2)), "g"), 0), ((tuple(np.round(q[3], 2)), tuple(np.round(q[2], 2)), "h"), 1)):
                    for j in idx.get(cle, []):
                        g = fs[j]
                        if j == i or f.get("detail") != g.get("detail") or f.get("group") != g.get("group") or f.get("glow") != g.get("glow"): continue
                        r, w = np.array(g["v"], float).reshape(4, 3), g["uv"]; n1, n2 = np.cross(q[1] - q[0], q[3] - q[0]), np.cross(r[1] - r[0], r[3] - r[0]); l1, l2 = np.linalg.norm(n1), np.linalg.norm(n2)
                        if l1 < 1e-6 or l2 < 1e-6 or n1 @ n2 / l1 / l2 < .9995: continue
                        if sens == 0: ok = abs(u[0] + u[2] - w[0]) < .02 and abs(u[1] - w[1]) < .02 and abs(u[3] - w[3]) < .02; a, b = np.linalg.norm(q[1] - q[0]) / max(u[2], 1e-6), np.linalg.norm(r[1] - r[0]) / max(w[2], 1e-6); droit = np.linalg.norm(np.cross(q[1] - q[0], r[1] - r[0])) < .02 * np.linalg.norm(q[1] - q[0]) * np.linalg.norm(r[1] - r[0]) + 1e-6 and np.linalg.norm(np.cross(q[2] - q[3], r[2] - r[3])) < .02 * max(1e-6, np.linalg.norm(q[2] - q[3]) * np.linalg.norm(r[2] - r[3])) + 1e-6
                        else: ok = abs(u[1] + u[3] - w[1]) < .02 and abs(u[0] - w[0]) < .02 and abs(u[2] - w[2]) < .02; a, b = np.linalg.norm(q[3] - q[0]) / max(u[3], 1e-6), np.linalg.norm(r[3] - r[0]) / max(w[3], 1e-6); droit = np.linalg.norm(np.cross(q[3] - q[0], r[3] - r[0])) < .02 * np.linalg.norm(q[3] - q[0]) * np.linalg.norm(r[3] - r[0]) + 1e-6 and np.linalg.norm(np.cross(q[2] - q[1], r[2] - r[1])) < .02 * max(1e-6, np.linalg.norm(q[2] - q[1]) * np.linalg.norm(r[2] - r[1])) + 1e-6
                        if not ok or not droit or abs(a / b - 1) > .04: continue
                        nv = np.array([q[0], r[1], r[2], q[3]]) if sens == 0 else np.array([q[0], q[1], r[2], r[3]]); h = dict(f); h["v"] = [round(float(x), 4) for x in nv.ravel()]; h["uv"] = [u[0], u[1], round(u[2] + w[2], 4), u[3]] if sens == 0 else [u[0], u[1], u[2], round(u[3] + w[3], 4)]
                        if "n" in f and "n" in g: a_, b_ = np.array(f["n"], float).reshape(4, 3), np.array(g["n"], float).reshape(4, 3); h["n"] = [round(float(x), 4) for x in (np.array([a_[0], b_[1], b_[2], a_[3]]) if sens == 0 else np.array([a_[0], a_[1], b_[2], b_[3]])).ravel()]
                        fs[i] = h; del fs[j]; k += 1; encore = True; break
                    if encore: break
                if encore: break
    return k
def par_membre(d, masque=()):
    """Chaque membre jugé seul : une face cachée par un AUTRE membre peut se montrer quand il bouge, elle est gardée."""
    F_ = faces_de(d); t, v = np.zeros(len(F_), np.int64), np.zeros(len(F_), np.int32); ix = {}; global FR; FR = np.zeros(len(F_))
    for j, x in enumerate(F_): ix.setdefault(x[1], []).append(j)
    for part, js in ix.items():
        e = dict(d, parts={part: d.get("parts", {}).get(part, [])}, faces={part: d.get("faces", {}).get(part, [])}); G, a, b = visibles(e, masque=masque, seul=part); assert len(G) == len(js); t[js], v[js] = a, b; FR[js] = A1.FRACTION
    return F_, t, v
MINCE_ = .42; PART_MINCE = .12; PART_TOUT = .012; CACHE = 12; CACHE_MINCE = 20; FR = None
def tranche_(c, nom): x, y, z = c["size"]; return min({"DOWN": (x, z), "UP": (x, z), "WEST": (y, z), "EAST": (y, z), "NORTH": (x, y), "SOUTH": (x, y)}[nom]) <= MINCE_
def alleger(d, regles=None, seuil=0, masque=(), fin=True):
    """regles : [(motif du nom, nombre de faces gardées par pavé, les plus vues)] ; None : seulement les faces jamais vues."""
    F_, t, v = par_membre(d, masque); oui = t > seuil; R = [(re.compile(m), n) for m, n in (regles or [])]; par = collections.defaultdict(list)
    for j, (g, p, i, nom, q) in enumerate(F_):
        e = d["parts"][p][i] if g == "p" else d["faces"][p][i]; m = e.get("name", "")
        for r, n in R:
            if r.search(m):
                if g == "p": par[(p, i, n)].append(j)
                elif n == 0: oui[j] = False
                break
    if fin:                                                          # pavé par pavé : une face qui ne montre presque rien de son pavé ne sert à rien
        blocs = collections.defaultdict(list)
        for j, (g, p, i, nom, q) in enumerate(F_):
            if g == "p": blocs[(p, i)].append(j)
        for (p, i), js in blocs.items():
            c = d["parts"][p][i]; tot = float(sum(t[j] for j in js)); m = min(c["size"]) <= MINCE_
            for j in js:
                if tot and FR[j] < (CACHE_MINCE if m else CACHE): oui[j] = False
    for (p, i, n), js in list(par.items()):                          # n = -1, ruban : la face large la plus vue et la longue tranche la plus vue (dessinées des deux côtés, elles suffisent de partout)
        if n != -1: continue
        x, y, z = d["parts"][p][i]["size"]; aire = {"DOWN": x * z, "UP": x * z, "WEST": y * z, "EAST": y * z, "NORTH": x * y, "SOUTH": x * y}; axe = {"DOWN": 1, "UP": 1, "WEST": 0, "EAST": 0, "NORTH": 2, "SOUTH": 2}
        large = max(js, key=lambda j: (round(aire[F_[j][3]], 3), t[j])); reste = [j for j in js if axe[F_[j][3]] != axe[F_[large][3]]]; long_ = max(reste, key=lambda j: (round(aire[F_[j][3]], 3), t[j]))
        for j in js: oui[j] = j in (large, long_)
        del par[(p, i, n)]
    for (p, i, n), js in par.items(): bons = set(sorted(js, key=lambda j: -t[j])[:n]); [oui.__setitem__(j, oui[j] and j in bons) for j in js]
    e = garder_(d, F_, oui); fusion(e); m0, m1 = interieur(d), interieur(e)
    if "vest" in str(d.get("_piece", "")) and max(abs(a - b) for a, b in zip(m0, m1)) > .001:
        for ax, v in enumerate(m0):
            if v and abs(v - m1[ax]) > .001: e["parts"].setdefault("body", []).append(dict(name="mesure", uv=[0, 0], **({"from": [v, 3, -1], "size": [.5, 6, 2]} if ax == 0 else {"from": [-1.5, 3, -v - .5], "size": [3, 6, .5]}), faces=[]))
        assert max(abs(a - b) for a, b in zip(m0, interieur(e))) < .001
    return e
def interieur(d):
    """Même calcul que ArmorModels.vestInner : intérieur du gilet, lu pour les ghillies."""
    ix = iz = 1e9
    for c in d.get("parts", {}).get("body", []):
        if "rotation" in c: continue
        (x0, _, z0), (sx, sy, sz) = c["from"], c["size"]; x1, z1 = x0 + sx, z0 + sz
        if sx >= 2 and sy >= 2 and z1 <= -1.99: iz = min(iz, -z1)
        if sx >= 2 and sy >= 2 and z0 >= 1.99: iz = min(iz, z0)
        if sz >= 1.5 and sy >= 2 and x1 <= -3.99: ix = min(ix, -x1)
        if sz >= 1.5 and sy >= 2 and x0 >= 3.99: ix = min(ix, x0)
    for f in d.get("faces", {}).get("body", []):
        for k in range(4):
            x, z = f["v"][3 * k], f["v"][3 * k + 2]
            if abs(x) < 3 and abs(z) >= 1.99: iz = min(iz, abs(z))
    return (0 if ix == 1e9 else ix, 0 if iz == 1e9 else iz)
def ecart(d0, d1, n, p):
    """Écart moyen à l'écran (0 à 255) et part des points qui changent nettement, vus à 3 blocs, sur 8 vues."""
    import tempfile; W = H = 360; r = []
    for d, sous in ((d0, "x0"), (d1, "x1")): q = Path("TRAVAIL/armures/sortie5/tmp") / sous; (q / "armor/x").mkdir(parents=True, exist_ok=True); e = dict(d); f = AVANT / d["texture"].split(":")[1]; t_ = q / "textures/models/armor/x.png"; t_.parent.mkdir(parents=True, exist_ok=True); t_.write_bytes(f.read_bytes()); e["texture"] = "heraliz_armory:textures/models/armor/x.png"; (q / f"armor/x/{p}.json").write_text(json.dumps(e))
    voir._ims.clear(); L = []
    for la, ha in ((0, 5), (45, 10), (90, 5), (135, 25), (180, 5), (225, 10), (270, 40), (315, -15)):
        im = []
        for sous in ("x0", "x1"): sc = Scene(); ps = pose("debout"); corps(sc, ps, image(ICI / "peau_neuve.png")); piece(sc, ps, Path("TRAVAIL/armures/sortie5/tmp") / sous, "x", p); im.append(np.asarray(dessiner(sc, W, H, la, ha, 60, fov=17, cible=(0, 27 if p in ("head", "face") else 14, 0), fond=Image.new("RGB", (W, H), (90, 95, 100)), ss=2)).astype(float))
        e = np.abs(im[0] - im[1]).max(2); L.append((e.mean(), (e > 40).mean() * 100)); r.append(np.hstack(im))
    L = np.array(L); return L[:, 0].mean(), L[:, 1].max(), r
