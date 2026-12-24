from alleger2 import *
L = Path('TRAVAIL/armures/dix/livraison/assets/heraliz_armory'); Q = Path("TRAVAIL/armures/sortie5/tmp/mit"); W = H = 400; R = []
for n in ("citadin", "cobra"):
    f = L / f"armor/{n}/hands.json"; r = L if f.exists() else AVANT; d = json.loads((r / f"armor/{n}/hands.json").read_text()); i_ = r / d["texture"].split(":")[1]; i_ = i_ if i_.exists() else AVANT / d["texture"].split(":")[1]
    for v in (0, 1):
        e = json.loads(json.dumps(d)); g = Q / f"v{v}"; (g / f"armor/{n}").mkdir(parents=True, exist_ok=True); t = g / d["texture"].split(":")[1]; t.parent.mkdir(parents=True, exist_ok=True); t.write_bytes(i_.read_bytes())
        if v:
            for cle in ("parts", "slim_parts"):
                for cs in e.get(cle, {}).values():
                    for c in cs: c["faces"] = [x for x in c["faces"] if x != "UP"]
        (g / f"armor/{n}/hands.json").write_text(json.dumps(e))
    for po, la, ha, cible in (("tire", -30, 8, (-3, 19, 6)), ("debout", 28, -25, (-6, 12, 0)), ("course", 60, 6, (0, 14, 6))):
        for v in (0, 1):
            sc = Scene(); ps = pose(po); corps(sc, ps, image(ICI / "peau_neuve.png")); a = AVANT / f"armor/{n}/chest.json"; piece(sc, ps, AVANT, n, "chest"); piece(sc, ps, Q / f"v{v}", n, "hands"); R.append(np.asarray(dessiner(sc, W, H, la, ha, 80, fov=11, cible=cible, fond=Image.new("RGB", (W, H), (150, 155, 160)), ss=2)))
Image.fromarray(np.vstack([np.hstack(R[:6]), np.hstack(R[6:])])).save("../sortie5/mit.png")
