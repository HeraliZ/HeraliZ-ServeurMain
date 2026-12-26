"""La cagoule se voit-elle encore sous le casque ? Les vitres (image à demi transparente) laissent voir derrière."""
from alleger2 import *
from dix import SORT
def opaque(d, racine):
    """Le casque sans ses faces vitrées."""
    im = np.asarray(Image.open(racine / d["texture"].split(":")[1]).convert("RGBA"))[..., 3]; tw, th = d["texture_size"]; kx, ky = im.shape[1] / tw, im.shape[0] / th; F_ = faces_de(d); oui = []
    for g, p, i, nom, q in F_:
        if g == "f": u = d["faces"][p][i]["uv"]; x0, x1 = sorted((u[0], u[0] + u[2])) if len(u) == 4 else (min(u[::2]), max(u[::2])); y0, y1 = sorted((u[1], u[1] + u[3])) if len(u) == 4 else (min(u[1::2]), max(u[1::2])); a = im[int(y0 * ky):max(int(y0 * ky) + 1, int(y1 * ky)), int(x0 * kx):max(int(x0 * kx) + 1, int(x1 * kx))]
        else:
            c = d["parts"][p][i]; r = dict(zip([f for f in ("DOWN", "UP", "WEST", "NORTH", "EAST", "SOUTH") if f in c["faces"]], [(uv * (im.shape[1], im.shape[0])) for _, uv, _ in pave_mc(c["from"], c["size"], *[int(x) for x in c["uv"]], tw, th, c["faces"])]))[nom]; a = im[int(r[:, 1].min()):max(int(r[:, 1].min()) + 1, int(r[:, 1].max())), int(r[:, 0].min()):max(int(r[:, 0].min()) + 1, int(r[:, 0].max()))]
        oui.append(a.size == 0 or np.median(a) > 250)
    return garder_(d, F_, oui), len(oui) - sum(oui)
tmp = Path("TRAVAIL/armures/sortie5/tmp/casque")
for n in ("belier", "blizzard", "ours", "mastodonte", "gardien", "meute", "titan", "corbeau", "beton"):
    f = AVANT / f"armor/{n}/face.json"; r = AVANT
    if not f.exists(): f = SORT / f"armor/{n}/face.json"; r = SORT
    if not f.exists(): print(n, "pas de cagoule"); continue
    d = json.loads(f.read_text()); h = json.loads((AVANT / f"armor/{n}/head.json").read_text()); o, nv = opaque(h, AVANT); (tmp / f"armor/{n}").mkdir(parents=True, exist_ok=True); (tmp / f"armor/{n}/head.json").write_text(json.dumps(o)); im_ = tmp / o["texture"].split(":")[1]; im_.parent.mkdir(parents=True, exist_ok=True); im_.write_bytes((AVANT / h["texture"].split(":")[1]).read_bytes())
    _, t0, _ = visibles(d); _, t1, v1 = visibles(d, masque=[(tmp, n, "head")]); print(f"{n:11s} cagoule {compter_(d)} faces, vitres {nv}, translucide {bool(h.get('translucent'))} : {100 * t1.sum() / max(1, t0.sum()):.1f} % encore visible sous le casque ; vues où on la voit : {v1.max()}/48")
