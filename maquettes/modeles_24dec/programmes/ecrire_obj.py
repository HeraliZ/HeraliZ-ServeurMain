"""Modèle OBJ (chargeur de Forge) à partir d'un objet à facettes : positions en blocs, UV lues depuis le haut (flip_v faux), une matière éteinte et une
matière lumineuse (Ka 1 1 1 : plein éclairage, avec emissive_ambient)."""


def texte_obj(facettes, uv, cote, mtl):
    """facettes : [(nom, 4 points en px de modèle, lumineux)] ; uv : {nom: 4 x (x, y) en points de texture} ; cote : (largeur, hauteur)."""
    W, H = cote
    vs, vts, L = {}, {}, []

    def ind(d, t):
        return d.setdefault(t, len(d) + 1)
    mat = None
    corps = []
    for nom, pts, lum in facettes:
        m = "lumiere" if lum else "corps"
        if m != mat:
            corps.append(f"usemtl {m}")
            mat = m
        f = []
        for p, t in zip(pts, uv[nom]):
            a = ind(vs, tuple(f"{c / 16:.5f}" for c in p))
            b = ind(vts, (f"{t[0] / W:.6f}", f"{t[1] / H:.6f}"))
            f.append(f"{a}/{b}")
        corps.append("f " + " ".join(f))
    L.append(f"mtllib {mtl}")
    L += ["v " + " ".join(k) for k in vs]
    L += ["vt " + " ".join(k) for k in vts]
    return "\n".join(L + corps) + "\n"


def texte_mtl(tex):
    return f"newmtl corps\nmap_Kd {tex}\nKa 0 0 0\nnewmtl lumiere\nmap_Kd {tex}\nKa 1 1 1\n"


def json_obj(chemin_obj, particule, rendu="minecraft:solid", ombre=False, affichage=None):
    d = {"credit": "HeraliZ, atelier des modèles du 24/12", "loader": "forge:obj", "model": chemin_obj, "flip_v": False, "automatic_culling": False, "shade_quads": ombre,
         "emissive_ambient": True, "ambientocclusion": False, "render_type": rendu, "textures": {"particle": particule}}
    if affichage:
        d["display"] = affichage
    return d
