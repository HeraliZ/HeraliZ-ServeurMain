"""Planches et script de captures des anciens bâtiments posés sur toute l'île (29/12), à partir du plan commun (après `assembler.py plan`). À lancer depuis outils/ile.

    python anciennes/planches_ile.py planches [lieu…]     une planche par grande ville (vue de dessus et deux rues), une pour les hameaux, une pour les zones
    python anciennes/planches_ile.py photos               écrit outils/capture/scripts/ci_batiments_anciens.json (vrai jeu : une vue haute et une rue par lieu, six portes)
    python anciennes/planches_ile.py points               dit seulement les points de vue choisis

Les points de vue sont choisis par le programme sur le plan du moment : une rue = la chaussée devant la porte d'un ancien bâtiment, regard dans le sens où la rue en
aligne le plus. Rien n'est écrit à la main : après tout changement du plan, relancer.
"""
import json
import math
import sys
from pathlib import Path

ICI = Path(__file__).resolve().parent
ILE = ICI.parent
sys.path[:0] = [str(ILE), str(ILE / "villes"), str(ICI)]
SORTIE = ILE.parent.parent / "maquettes" / "batiments_anciens_28dec"
SCRIPT = ILE.parent / "capture" / "scripts" / "ci_batiments_anciens.json"
VILLES = ("clairval", "valmont", "tcherno", "port", "belcourt", "marbois", "mirage")
ZONES = ("base_sentinelle", "aerodrome", "silo", "gaz")
VEC = {"south": (0, 1), "north": (0, -1), "west": (-1, 0), "east": (1, 0)}
_P = {}


def plan():
    if not _P:
        import assembler as AS
        import _essai as E
        import _urbain as U
        AS.R.charger()
        P = AS.charger_plan()
        _P.update(AS=AS, E=E, U=U, P=P, s=AS.surface(P["T"]))
    return _P


from essai_lieux import lieu_de  # noqa: E402,F401


def nom_de(lieu):
    import plan as PL
    return PL.ZONE[lieu]["nom"] if lieu in PL.ZONE else lieu.replace("_", " ").title()


def lacet(vx, vz):
    return round(math.degrees(math.atan2(-vx, vz))) % 360


def portes():
    """Par lieu : [(pose, x, z, face)] de la porte d'entrée de chaque ancien bâtiment."""
    q = plan()
    out = {}
    for p in q["P"]["poses"]:
        if p["nom"].startswith("ancien_"):
            f = q["U"].fiche(p["nom"], p["graine"], p["quarts"], {k: v for k, v in p["opts"].items() if k not in ("chevauche", "route", "y", "recycleur")})
            ex, ez, face, _ = f.entrees[0]
            out.setdefault(lieu_de(p), []).append((p, p["x"] + int(ex), p["z"] + int(ez), face))
    return out


def rues(lieu, combien=2, ecart=70):
    """Points de vue dans une rue du lieu : [(x, z, lacet, nombre d'anciens bâtiments devant)]. La chaussée devant une porte, regard le long de la rue."""
    q = plan()
    occ, D = q["P"]["T"]["occupe"], q["AS"].DEMI
    l = portes().get(lieu, [])
    cand = []
    for p, x, z, face in l:
        dx, dz = VEC[face]
        k = next((k for k in range(3, 14) if occ[z + dz * k + D, x + dx * k + D] == 1), None)
        if k is None:
            continue
        u, v = x + dx * (k + 1), z + dz * (k + 1)
        for tx, tz in ((-dz, dx), (dz, -dx)):
            n = 0
            for _, a, b, _ in l:
                av, cote = (a - u) * tx + (b - v) * tz, abs((a - u) * dx + (b - v) * dz)
                n += 8 < av < 75 and cote < 22
            libre = all(occ[v + tz * j + D, u + tx * j + D] in (1, 2) for j in range(1, 14))      # la rue continue devant soi
            cand.append((n + 3 * libre, u, v, lacet(tx, tz)))
    cand.sort(reverse=True)
    out = []
    for n, u, v, la in cand:
        if all((u - a) ** 2 + (v - b) ** 2 >= ecart ** 2 for a, b, _, _ in out):
            out.append((u, v, la, n))
        if len(out) == combien:
            break
    return out


def fenetre(lieu, maxi=430):
    """Fenêtre vue de dessus : autour des anciens bâtiments du lieu, carrée, bornée."""
    import plan as PL
    l = portes().get(lieu, [])
    z = PL.ZONE[lieu]
    if not l:
        return z["x"] - 100, z["z"] - 100, z["x"] + 100, z["z"] + 100
    xs, zs = sorted(x for _, x, _, _ in l), sorted(v for _, _, v, _ in l)
    cx, cz = (xs[len(xs) // 10] + xs[-1 - len(xs) // 10]) // 2, (zs[len(zs) // 10] + zs[-1 - len(zs) // 10]) // 2
    c = min(maxi, max(xs[-1] - xs[0], zs[-1] - zs[0], 110) + 50)
    return cx - c // 2, cz - c // 2, cx + c // 2, cz + c // 2


def photo_rue(x, z, la, tangage=-2, L=960, H=540):
    q = plan()
    r = 95
    a = math.radians(la)
    cx, cz = int(x - math.sin(a) * 55), int(z + math.cos(a) * 55)    # la scène est centrée devant l'œil
    sc = q["E"].scene(q["P"], cx - r, cz - r, cx + r, cz + r)
    y = float(q["s"][int(z) + 2048, int(x) + 2048]) + 1.7
    return q["E"].photo(sc, (x + .5, y, z + .5), la, tangage, L, H)


def photo_dessus(x0, z0, x1, z1, cote=1080):
    q = plan()
    sc = q["E"].scene(q["P"], x0, z0, x1, z1, haut=130)
    c = max(x1 - x0, z1 - z0)
    ch = max(24.0, 2 * math.degrees(math.atan(c / (2.0 * (1080 - c)))))      # le moteur d'images ne suit un regard que sur 1 200 cases : au-delà de 340 de côté, l'œil descend
    d = (z1 - z0) / 2 / math.tan(math.radians(ch / 2))
    y = float(q["s"][(z0 + z1) // 2 + 2048, (x0 + x1) // 2 + 2048])
    return q["E"].photo(sc, ((x0 + x1) / 2, y + d, (z0 + z1) / 2 + .01), 180, 89.9, cote, int(cote * (z1 - z0) / (x1 - x0)), ch, 1.4, vue=int(d / 16 * 3) + 20)


def chiffres(lieu):
    q = plan()
    n = sum(1 for p in q["P"]["poses"] if p["nom"].startswith("ancien_") and lieu_de(p) == lieu)
    m = len({p["nom"] for p in q["P"]["poses"] if p["nom"].startswith("ancien_") and lieu_de(p) == lieu})
    return "%d ancien%s bâtiment%s, %d modèle%s différent%s" % (n, "s" * (n > 1), "s" * (n > 1), m, "s" * (m > 1), "s" * (m > 1))


def planche_ville(lieu, numero):
    from PIL import Image, ImageDraw
    import apercu as AP
    d = photo_dessus(*fenetre(lieu))
    r = rues(lieu)
    im = Image.new("RGB", (d.width + 12 + 960, max(d.height, 2 * 540 + 12) + 60), (24, 24, 26))
    g = ImageDraw.Draw(im)
    g.text((12, 10), "%s : nos rues, les bâtiments de l'ancienne carte recolorés (%s)" % (nom_de(lieu), chiffres(lieu)), fill=(255, 255, 255), font=AP.police(26))
    im.paste(d, (0, 60))
    for k, (x, z, la, _) in enumerate(r):
        im.paste(photo_rue(x, z, la), (d.width + 12, 60 + k * 552))
    f = SORTIE / ("%d_%s.jpg" % (numero, lieu if lieu != "tcherno" else "bellerive"))
    im.save(f, quality=88)
    print(f, im.size, flush=True)


def planche_groupe(lieux, numero, nom, titre, colonnes=3):
    """Par lieu : une petite vue de dessus et une rue."""
    from PIL import Image, ImageDraw
    import apercu as AP
    c, h = 360, 360
    L = c + 6 + 640
    lignes = (len(lieux) + colonnes - 1) // colonnes
    im = Image.new("RGB", (colonnes * (L + 14) - 14, 60 + lignes * (h + 34)), (24, 24, 26))
    g = ImageDraw.Draw(im)
    g.text((12, 10), titre, fill=(255, 255, 255), font=AP.police(26))
    for i, lieu in enumerate(lieux):
        x, y = (i % colonnes) * (L + 14), 60 + (i // colonnes) * (h + 34)
        im.paste(photo_dessus(*fenetre(lieu, 150), cote=c).resize((c, h)), (x, y))
        r = rues(lieu, 1)
        if r:
            im.paste(photo_rue(*r[0][:3], L=640, H=360), (x + c + 6, y))
        g.text((x + 6, y + h + 5), "%s : %s" % (nom_de(lieu), chiffres(lieu)), fill=(235, 235, 235), font=AP.police(18, False))
    f = SORTIE / ("%d_%s.jpg" % (numero, nom))
    im.save(f, quality=88)
    print(f, im.size, flush=True)


def planches(lieux):
    import hameaux as H0
    SORTIE.mkdir(parents=True, exist_ok=True)
    for n, lieu in enumerate(VILLES):
        if not lieux or lieu in lieux:
            planche_ville(lieu, 2 + n)
    if not lieux or "hameaux" in lieux:
        planche_groupe(list(H0.IDS), 9, "hameaux", "Les douze hameaux : maisons, fermes et granges à toit en pente de l'ancienne carte, sur nos rues")
    if not lieux or "valdoree" in lieux:
        planche_ville("valdoree", 10)
    if not lieux or "zones" in lieux:
        planche_groupe(list(ZONES), 11, "zones_militaires_et_industrie", "Zones militaires et industrie : les bâtiments ordinaires viennent de l'ancienne carte, les ouvrages du lieu restent", 2)


# ------------------------------------------------------------------------------------------------ vrai jeu
def photos():
    """Script de captures en deux temps (premier tp à hauteur fixe, attente 150, puis tp posé au sol) : par lieu une vue haute et une rue, plus six portes variées."""
    import hameaux as H0
    q = plan()
    s = q["s"]
    e = [{"attendre": 60}, {"fermer": True}, {"attendre": 20}, {"console": "gamemode spectator @j"}, {"cacher_hud": True}, {"console": "cycle pause"},
         {"console": "cycle heure 12:00"}, {"console": "weather clear 100000"}]

    def vue(nom, x, z, la, ta, dy):
        y = float(s[int(z) + 2048, int(x) + 2048]) + dy + (12 if dy > 5 else 1.6)
        e.extend([{"console": "execute in minecraft:overworld run tp @j %.1f %.2f %.1f %d %d" % (x + .5, y, z + .5, la, ta)}, {"attendre": 150},
                  {"console": "execute in minecraft:overworld positioned %.1f 0 %.1f positioned over motion_blocking_no_leaves run tp @j ~ ~%.2f ~ %d %d" % (x + .5, z + .5, dy, la, ta)},
                  {"attendre": 20}, {"regard": [la, ta]}, {"attendre": 14}, {"capture": nom}])
    P = portes()
    lieux = [l for l in VILLES + tuple(H0.IDS) + ZONES if P.get(l)]
    for lieu in lieux:
        x0, z0, x1, z1 = fenetre(lieu, 200)
        vue(lieu + "_haut", x0 + 20, z1 - 20, 225, 32, 34.0)             # du coin sud-ouest, regard vers le nord-est
        for x, z, la, _ in rues(lieu, 1):
            vue(lieu + "_rue", x, z, la, 2, 0.10)
    import numpy as np
    D = q["AS"].DEMI
    pris = np.zeros((4096, 4096), bool)                                 # emprises de tout ce qui est posé : l'œil se met dehors, à 7 cases de la porte
    for p in q["P"]["poses"]:
        pris[p["z"] + D:p["z"] + D + p["p"], p["x"] + D:p["x"] + D + p["l"]] = True
    for lieu, genre in (("tcherno", "immeuble"), ("clairval", "maison"), ("port", "commerce"), ("mirage", None), ("valdoree", None), ("base_sentinelle", None)):
        l = [t for t in P.get(lieu, []) if genre is None or q["AS"].R.TOUS[t[0]["nom"]]["genre"] == genre] or P.get(lieu, [])
        for p, x, z, face in sorted(l, key=lambda t: (t[0]["x"] * 7 + t[0]["z"] * 13) % 101):
            dx, dz = VEC[face]
            if not any(pris[z + dz * k + D, x + dx * k + D] for k in range(4, 9)):
                vue("porte_%s" % lieu, x + dx * 7, z + dz * 7, lacet(-dx, -dz), 4, 0.10)
                break
    d = {"_lisez_moi": ["Bâtiments de l'ancienne carte posés un par un sur les rues de la nouvelle île (29/12) : pour chaque ville, hameau et zone, une vue haute de biais",
                        "et une rue à hauteur de joueur, plus six portes d'entrée variées (immeuble, maison, commerce, désert, hameau, militaire). Carte de la Release « carte-ile ».",
                        "Écrit par un programme sur le plan du moment : python outils/ile/anciennes/planches_ile.py photos (à relancer après tout changement du plan)."],
         "options": {"vue": 8, "largeur": 1600, "carte": "carte-ile"}, "depart": 120, "etapes": e}
    SCRIPT.write_text(json.dumps(d, ensure_ascii=False, indent=1) + "\n")
    print(SCRIPT, "%d captures" % sum("capture" in x for x in e))


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[:1] == ["planches"]:
        planches(a[1:])
    elif a[:1] == ["photos"]:
        photos()
    elif a[:1] == ["points"]:
        import hameaux as H0
        for lieu in VILLES + tuple(H0.IDS) + ZONES:
            print(lieu, fenetre(lieu), rues(lieu))
    else:
        sys.exit(__doc__)
