"""Planche du Titan : pièces séparées comme des fiches d'objet, puis tenue portée, arme en main, à côté de celle d'aujourd'hui (même pose, même lumière)."""
import sys
from planche_dz import *
from vue_titan import habille
import arme
import planche_dz; planche_dz.CLARTE = 1.22
def bas_(v): v = np.asarray(v, float); return np.stack([-v[..., 0], -v[..., 1], v[..., 2]], -1) + np.array((0, 24.0, 0))
def pose_arme():
    p = pose("debout"); p["right_arm"] = (p["right_arm"][0], (-40, -20, 4)); p["left_arm"] = (p["left_arm"][0], (-47, 27, -3)); p["right_leg"] = (p["right_leg"][0], (-9, 0, 4)); p["left_leg"] = (p["left_leg"][0], (11, 0, -4)); p["head"] = (p["head"][0], (5, 24, 0)); return p
def main_(ps, cote): pv, r = ps[cote]; return rot(*r) @ np.array((-1.0 if cote[0] == "r" else 1.0, 12.0, -.7)) + pv
def armer(sc, ps, nom="m249", poignee=(0, 2.4, 8.0), garde=(0, 4.6, -5.6), ech=.47):
    """Pose l'arme entre les deux mains : la poignée dans la droite, le canon vers la gauche."""
    a, b = bas_(main_(ps, "right_arm")), bas_(main_(ps, "left_arm")); f = norm(b - a); up = np.array((0, 1.0, 0)) + np.array((0, 0, -.18)); u = norm(up - f * (up @ f)); g = np.array(garde, float) - np.array(poignee, float); g0 = norm(g); 
    Mg = np.stack([np.cross(norm(np.array((0, 1.0, 0)) - g0 * g0[1]), -g0), norm(np.array((0, 1.0, 0)) - g0 * g0[1]), -g0], 1); Mw = np.stack([np.cross(u, -f), u, -f], 1); M = Mw @ Mg.T; Q, U = arme.lire(nom); tex = image(arme.TZ / f"textures/gun/lod/{nom}.png")
    for q, uv in zip(Q, U): v = (q - np.array(poignee)) * ech @ M.T + a; n = np.cross(v[1] - v[0], v[3] - v[0]); n = n / (np.linalg.norm(n) + 1e-9); sc.add(v, uv, np.repeat(n[None], 4, 0), tex)
    return sc
def fiche(racine, nom, pieces, W, H, tour, haut, marge=1.10, ps=None):
    """Une pièce seule, cadrée au plus juste."""
    ps = ps or pose("debout"); sc = Scene(); [piece(sc, ps, racine, nom, p) for p in pieces]; v = np.array(sc.v).reshape(-1, 3); M = rot(0, tour, 0); q = v @ M.T; c = (q.min(0) + q.max(0)) / 2; ex = q.max(0) - q.min(0); h = max(ex[1] + .35 * math.sin(math.radians(abs(haut))) * ex[2], ex[0] * H / W) * marge; sc.v = [x - np.array((c @ M)) * 1.0 for x in sc.v]; return jour(sc, W, H, tour, 0, h, haut)
def main(sortie, noms=("titan", "titan")):
    W, H, P = 470, 500, 650; TT = 92; HP = 2 * H + 2 * 46; im = Image.new("RGB", (2 * W + 2 * P + 14, TT + HP), (24, 26, 30)); d = ImageDraw.Draw(im); d.text((28, 22), "Titan", font=police(42), fill=(240, 240, 238)); w = d.textlength("Titan", font=police(42)); d.text((28 + w + 22, 40), "les pièces une par une, puis la tenue portée", font=police(23, False), fill=(164, 170, 180)); d.text((im.width - 28, 46), "rendu hors du jeu, même lumière et même pose des deux côtés", font=police(18, False), fill=(130, 137, 148), anchor="ra")
    ouv = pose("debout"); ouv["right_arm"] = (ouv["right_arm"][0], (0, 0, 30)); ouv["left_arm"] = (ouv["left_arm"][0], (0, 0, -30)); ja = pose("debout"); ja["right_leg"] = (ja["right_leg"][0], (0, 0, 5)); ja["left_leg"] = (ja["left_leg"][0], (0, 0, -5)); bo = pose("debout"); bo["right_leg"] = (np.array((-3.0, 12, 0)), (0, 14, 0)); bo["left_leg"] = (np.array((3.0, 12, -1.2)), (0, -10, 0))
    for i, (t, ps, pcs, a, h) in enumerate((("Casque", None, ("head", "face"), 33, 7), ("Haut : combinaison, gilet, gants", ouv, ("chest", "vest", "hands"), 24, 7), ("Pantalon et genouillères", ja, ("legs", "knees"), 26, 7), ("Bottes", bo, ("feet",), 32, 20))):
        x, y = (i % 2) * W, TT + (i // 2) * (H + 46); im.paste(fiche(S5, noms[0], pcs, W - 4, H, a, h, ps=ps, marge=1.16), (x, y)); d.text((x + 16, y + H + 10), t, font=police(21), fill=(224, 226, 228))
    X0 = 2 * W + 10; ps = pose_arme()
    for i, (rac, t, c) in enumerate(((AVANT, "Aujourd'hui", (196, 200, 206)), (S5, "Proposition", (240, 240, 238)))):
        sc = habille(rac, "titan", ps); n = sc.faces; armer(sc, ps); im.paste(jour(sc, P - 4, HP - 46, 26, 16.6, 39.5, 6), (X0 + i * P, TT)); d.text((X0 + i * P + 16, TT + HP - 36), t, font=police(24), fill=c); w = d.textlength(t, font=police(24)); d.text((X0 + i * P + 16 + w + 14, TT + HP - 32), f"{n} faces", font=police(19, False), fill=(164, 170, 180))
    im.save(sortie, quality=91, optimize=True); print(sortie, im.size, os.path.getsize(sortie) // 1024, "Ko")
if __name__ == "__main__": main(sys.argv[1])
