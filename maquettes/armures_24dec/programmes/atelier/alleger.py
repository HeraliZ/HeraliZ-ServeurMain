"""Allègement sans changer l'allure : compte ce qu'on voit vraiment de chaque face (images d'identité, 48 vues), enlève le caché et les tranches minuscules."""
import json, sys
from pathlib import Path
from voir import *
import voir
A_ = AVANT; PARTIE_CORPS = True
BL = np.full((4, 4, 4), 255, np.uint8); FRACTION = None
def faces_de(d):
    """[(genre, partie, index, face ou None, coins)] dans l'ordre du fichier."""
    out = []
    for part, cs in d.get("parts", {}).items():
        for i, c in enumerate(cs):
            for nom, (q, uv, n) in zip([f for f in ("DOWN", "UP", "WEST", "NORTH", "EAST", "SOUTH") if f in c["faces"]], pave_mc(c["from"], c["size"], *[int(x) for x in c["uv"]], 128, 128, c["faces"])):
                if "rotation" in c: M = euler(c["rotation"]); o = np.array(c["origin"], float); q = (q - o) @ M.T + o
                out.append(("p", part, i, nom, q))
    for part, fs in d.get("faces", {}).items():
        for i, f in enumerate(fs): out.append(("f", part, i, None, np.array(f["v"], float).reshape(4, 3)))
    return out
def visibles(d, lacets=range(0, 360, 30), hauts=(-28, 0, 22, 52), T=460, h=15.0, masque=(), seul=None):
    """Pixels vus par face, toutes vues ensemble ; le corps du joueur (et « masque » : autres pièces) cache comme en jeu."""
    F_ = faces_de(d); ps = {k: (np.array(v, float), (0, 0, 0)) for k, v in PIVOT.items()}; B = Scene(); corps(B, ps, BL, seul); [piece(B, ps, r, t, p) for r, t, p in masque]; nb = len(B.v); V = [v for v in B.v] + [q @ np.eye(3) * 0 + 0 for q in ()]
    for g, part, i, nom, q in F_: V.append((q + ps[part][0]) * (-1, -1, 1) + (0, 24, 0))
    V = np.array(V); n = len(V); c = V[nb:].reshape(-1, 3); c = (c.min(0) + c.max(0)) / 2; ids = np.arange(n) + 1; co = np.ones((n, 4), np.float32); co[:, 0], co[:, 1], co[:, 2] = (ids % 40) / 40 + .0125, (ids // 40 % 40) / 40 + .0125, (ids // 1600) / 40 + .0125; tot = np.zeros(n + 2, np.int64); vu = np.zeros(n + 2, np.int32); fr = np.zeros(n + 2); UV = np.tile(np.array([(.1, .1), (.9, .1), (.9, .9), (.1, .9)]), (n, 1, 1)); P = lambda a: a.ctypes.data_as(ctypes.c_void_p)
    for la in lacets:
        for ha in hauts:
            a, b = math.radians(la), math.radians(ha); av = np.array([math.sin(a) * math.cos(b), -math.sin(b), math.cos(a) * math.cos(b)]); dr = np.array([-math.cos(a), 0, math.sin(a)]); up = np.cross(av, dr); up = up if up[1] > 0 else -up; q = V - (c - av * 60); dat = np.concatenate([np.stack([q @ dr, q @ up, q @ av], -1), UV, np.ones((n, 4, 1))], -1).astype(np.float32); im = np.ascontiguousarray(BL); ptr = (ctypes.c_void_p * 1)(im.ctypes.data); w = np.array([4], np.int32); rgb = np.zeros((T, T, 3), np.float32); zb = np.full((T, T), -1e9, np.float32); z = np.zeros(n, np.int32); D = np.ones(n, np.int32)
            R_.dessiner(n, P(dat), P(np.ascontiguousarray(co)), P(z), ptr, P(w), P(w), P(D), ctypes.c_float(.1), T, T, ctypes.c_float(T / h), 1, ctypes.c_float(1.0), P(rgb), P(zb), None); k = np.floor(rgb * 40 + .001).astype(int); i_ = np.where(rgb[..., 0] > .005, k[..., 0] + 40 * k[..., 1] + 1600 * k[..., 2], 0); bc = np.bincount(i_.ravel(), minlength=n + 2)[:n + 2]; tot += bc; vu += bc > 3
            x2, y2 = q @ dr * T / h, q @ up * T / h; ar = np.abs(sum(x2[:, k] * y2[:, (k + 1) % 4] - x2[:, (k + 1) % 4] * y2[:, k] for k in range(4))) / 2; fr[1:n + 1] = np.maximum(fr[1:n + 1], bc[1:n + 1])
    global FRACTION; FRACTION = fr[nb + 1:nb + 1 + len(F_)]
    return F_, tot[nb + 1:nb + 1 + len(F_)], vu[nb + 1:nb + 1 + len(F_)]
def compter_(d, loin=False): return sum(len(c["faces"]) for v in d.get("parts", {}).values() for c in v if not (loin and c.get("detail"))) + sum(1 for v in d.get("faces", {}).values() for c in v if not (loin and c.get("detail")))
def grand_(c): return sorted(c["size"])[1] >= 1.5      # sert encore aux mesures du jeu (débord, intérieur du gilet) : gardé sans face
def garder_(d, F_, oui):
    """Même fichier, sans les faces retirées."""
    d = json.loads(json.dumps(d)); gp = {(p, i): [] for g, p, i, n, _ in F_ if g == "p"}; gf = {p: [] for g, p, *_ in F_ if g == "f"}
    for (g, p, i, n, _), k in zip(F_, oui):
        if not k: continue
        if g == "p": gp[(p, i)].append(n)
        else: gf[p].append(i)
    fins = d.get("slim_parts", {})                                  # bras fins : mêmes pavés, un peu plus étroits ; mêmes faces retirées
    for p, cs in fins.items():
        ref = d.get("parts", {}).get(p, [])
        if [str(c.get("name")).replace("_slim", "") for c in cs] == [str(c.get("name")).replace("_slim", "") for c in ref]: fins[p] = [dict(c, faces=[f for f in c["faces"] if f in gp.get((p, i), []) or f not in ref[i]["faces"]]) for i, c in enumerate(cs)]; fins[p] = [c for i, c in enumerate(fins[p]) if c["faces"] or not cs[i]["faces"] or grand_(c)]
    for p, cs in d.get("parts", {}).items(): d["parts"][p] = [dict(c, faces=gp.get((p, i), [])) for i, c in enumerate(cs) if gp.get((p, i)) or not c["faces"] or grand_(c)]
    for p, fs in d.get("faces", {}).items(): d["faces"][p] = [f for i, f in enumerate(fs) if i in set(gf.get(p, []))]
    return d
if __name__ == "__main__":
    for n, p in (("siberie", "head"), ("citadin", "face")):
        d = json.loads((A_ / f"armor/{n}/{p}.json").read_text()); F_, t, v = visibles(d); import collections; S_ = collections.defaultdict(lambda: [0, 0, 0])
        for (g, part, i, nom, q), k in zip(F_, t):
            e = (d["parts"][part][i] if g == "p" else d["faces"][part][i]); m = e.get("name", "?").rstrip("0123456789_"); S_[m][0] += 1; S_[m][1] += int(k > 0); S_[m][2] += int(k)
        s = sum(x[2] for x in S_.values()); print(n, p, len(F_), "vues :", int((t > 0).sum())); [print("   %-24s %4d faces, %4d vues, %5.1f %%" % (m, a, b, 100 * c / s)) for m, (a, b, c) in sorted(S_.items(), key=lambda x: -x[1][2])]
