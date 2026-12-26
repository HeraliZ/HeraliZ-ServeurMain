"""Planches du thème militaire : une par bâtiment (dehors, étages, pièces) et une récapitulative (deux ou trois vues par bâtiment).
  $PY batiments/_militaire_recap.py planche fichier nom [biome]        -> planches/militaire/<nom>.jpg
  $PY batiments/_militaire_recap.py recap sortie.jpg "Titre" fichier:nom[:vue,vue] …   (numéros des vues choisies de VUES)"""
import sys
from pathlib import Path
S = "atelier"
sys.path[:0] = [S + "/ile", S + "/ile/batiments"]
import _militaire_vue as V  # noqa: E402
import apercu as A  # noqa: E402
import registre as R  # noqa: E402

SORTIE = Path(S + "/ile/planches/militaire")


def charge(f, nom, g=0):
    R.charger([Path(S + "/ile/batiments") / f])
    v = R.construire(nom, g)
    m = sys.modules["batiments_" + Path(f).stem]
    return v, getattr(m, "VUES", {}).get(nom, ()), R.TOUS[nom]["note"]


def main():
    q = sys.argv[1]
    if q == "planche":
        v, vues, note = charge(*sys.argv[2:4])
        b = sys.argv[4] if len(sys.argv) > 4 else "plains"
        V.planche(v, SORTIE / (sys.argv[3] + ".jpg"), ("dehors", "etages", "vues") if vues else ("dehors", "etages", "pieces"), vues, sys.argv[3] + " : " + note, b, 18)
        return
    lignes, biome = [], "plains"
    for a in sys.argv[4:]:
        if a.startswith("biome="):
            biome = a[6:]
            continue
        f, nom, *n = a.split(":")
        v, vues, note = charge(f, nom)
        d = v.controler(False)
        sc = A.scene(v, biome)
        b = v.bilan()
        im = [("%s (%d butins%s)" % (nom, b["conteneurs"], "" if not d else ", %d défauts" % len(d)), A.vue(sc, A.cadrer(A.utile(v), 215, 17, 55, 528 / 330, 1.04), 215, 17, 528, 330, 55, 6000, 14))]
        ch = [vues[int(k)] for k in n[0].split(",")] if n and n[0] else list(vues[:2])
        if len(ch) < 2:
            pts = sorted(V.points(v, 6), key=lambda e: -e[4])
            ch += [("Dedans", *o, la, ta) for _, o, la, ta, _ in pts[:2 - len(ch)]]
        s = sc.clair(8)
        im += [(t[0], A.vue(s, t[1:4], t[4], t[5], 528, 330, t[6] if len(t) > 6 else 80, 6000, 10)) for t in ch[:2]]
        while len(im) < 3:
            im.append(("Angle arrière", A.vue(sc, A.cadrer(A.utile(v), 40, 22, 55, 528 / 330, 1.04), 40, 22, 528, 330, 55, 6000, 14)))
        lignes.append(im)
        print(nom, b, "aucun défaut" if not d else d[:4])
    A.assembler(lignes, SORTIE / sys.argv[2], sys.argv[3], "Nouvelle île, thème militaire")


main()
