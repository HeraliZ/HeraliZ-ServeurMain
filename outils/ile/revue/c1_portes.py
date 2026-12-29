"""Contrôle 1 : les portes. Pour chaque porte du monde (moitié basse) et chaque entrée de poses.json : qu'y a-t-il dans les deux cases devant et derrière, aux pieds et à la tête ?

  python3 -I c1_portes.py      -> sorties/c1_portes.json (tous les défauts) et un résumé
"""
import json
import os
import sys
from collections import Counter, defaultdict

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import classes as K  # noqa: E402
import commun as C  # noqa: E402
import lecteur as L  # noqa: E402

NOMF = ["north", "east", "south", "west"]


def main():
    Ct = C.Carte(garde=4)
    M = Ct.M
    porte = np.array([K.CAT[i] == K.PORTE and ("door" in K.BASES[i] or "porte_" in K.BASES[i]) and "trapdoor" not in K.BASES[i] and "half=lower" in n for i, n in enumerate(L.NOMS)])
    haute = np.array([K.CAT[i] == K.PORTE and "half=upper" in n for i, n in enumerate(L.NOMS)])

    def idx(x, y, z):
        R = M.region(x >> 9, z >> 9)
        return int(R[y + 64, z & 511, x & 511]) if R is not None and -64 <= y < 320 else 0

    def juge_cote(x, y, z, dx, dz, s):
        """État d'un côté de la porte : liste de (type, gravité, détail)."""
        out = []
        ax, az = x + s * dx, z + s * dz
        pi, ti = idx(ax, y, az), idx(ax, y + 1, az)
        cp, ct = K.CAT[pi], K.CAT[ti]
        nom = lambda i: L.NOMS[i].split("[")[0].split(":")[1]  # noqa: E731
        # garde-corps : il ne gêne que s'il est du côté de la porte (bit du côté qui regarde la porte)
        vers = [k for k, d in enumerate(K.DIR) if d == (-s * dx, -s * dz)][0]
        for q in (pi, ti):
            if K.BORD[q] & (1 << vers):
                out.append(("garde-corps contre la porte", "grave", "%s fermé du côté de la porte" % nom(q)))
                return out
        if cp == K.OBJET or ct == K.OBJET:
            o = pi if cp == K.OBJET else ti
            # porte double : l'autre battant est-il libre ?
            autre = False
            for lx, lz in ((x + dz, z + dx), (x - dz, z - dx)):
                if porte[idx(lx, y, lz)] and K.PASSE[idx(lx + s * dx, y, lz + s * dz)] and K.PASSE[idx(lx + s * dx, y + 1, lz + s * dz)]:
                    autre = True
            if nom(o).split("_")[-1] in ("toilettes", "sales", "douche") or "toilettes" in nom(o) or "douche" in nom(o):
                out.append(("cabine d'une case (WC, douche)", "leger", "%s juste derrière la porte : cabine d'une seule case" % nom(o)))
            elif autre:
                out.append(("objet contre un battant de porte double", "moyen", "%s contre un battant, l'autre est libre" % nom(o)))
            else:
                out.append(("objet contre la porte", "grave", "%s dans la case %s la porte (%s)" % (nom(o), "devant" if s > 0 else "derrière", "pieds" if cp == K.OBJET else "tête")))
            return out
        if cp in (K.PLEIN, K.CLOTURE) and ct in (K.PLEIN, K.CLOTURE):
            out.append(("porte murée d'un côté", "moyen", "%s et %s collés à la porte" % (nom(pi), nom(ti))))
            return out
        if cp in (K.PLEIN, K.CLOTURE):
            out.append(("seuil d'un bloc contre la porte", "grave", "%s aux pieds, on ne passe pas sous le linteau" % nom(pi)))
            return out
        if ct in (K.PLEIN, K.CLOTURE, K.BAS):
            out.append(("passage d'un bloc de haut", "grave", "%s à hauteur de tête" % nom(ti)))
            return out
        # vide sous les pieds ?
        if cp != K.BAS:
            ch = 0
            while ch < 6 and K.PASSE[idx(ax, y - 1 - ch, az)] and K.CAT[idx(ax, y - 1 - ch, az)] not in (K.EAU, K.ECHELLE):
                ch += 1
            if ch >= 2:
                out.append(("porte sur le vide", "grave" if ch >= 4 else "moyen", "chute de %d blocs %s la porte" % (ch, "devant" if s > 0 else "derrière")))
                return out
        # deuxième case dans l'axe
        bx, bz = x + 2 * s * dx, z + 2 * s * dz
        p2, t2 = idx(bx, y, bz), idx(bx, y + 1, bz)
        if K.CAT[p2] == K.OBJET or K.CAT[t2] == K.OBJET:
            o = p2 if K.CAT[p2] == K.OBJET else t2
            # peut-on contourner ? cases de côté de la première case
            libres = 0
            for lx, lz in ((ax + dz, az + dx), (ax - dz, az - dx)):
                if K.PASSE[idx(lx, y, lz)] and K.PASSE[idx(lx, y + 1, lz)] or (K.CAT[idx(lx, y, lz)] == K.BAS and K.PASSE[idx(lx, y + 1, lz)]):
                    libres += 1
            if libres == 0 and ("toilettes" in nom(o) or "douche" in nom(o) or "lavabo" in nom(o)):
                out.append(("cabine d'une case (WC, douche)", "leger", "%s au fond d'une cabine de deux cases" % nom(o)))
            elif libres == 0:
                out.append(("porte sur un cul-de-sac", "grave", "%s à deux cases dans l'axe, rien de libre sur les côtés" % nom(o)))
            else:
                out.append(("objet dans l'axe à deux cases", "leger", "%s à deux cases %s la porte (on contourne par %d côté(s))" % (nom(o), "devant" if s > 0 else "derrière", libres)))
        return out

    defauts = []
    total = Counter()
    n_portes = 0
    for rx, rz in L.regions():
        W = M.region(rx, rz)
        ys, zs, xs = np.nonzero(porte[W])
        for y, z, x in zip(ys.tolist(), zs.tolist(), xs.tolist()):
            i = int(W[y, z, x])
            X, Y, Z = x + rx * 512, y - 64, z + rz * 512
            f = int(K.FACE[i])
            if f < 0:
                continue
            dx, dz = K.DIR[f]
            p = Ct.pose(X, Z, 1, Y)
            lieu = p["ville"] if p else Ct.lieu(X, Z)
            n_portes += 1
            total[lieu] += 1
            base = dict(controle=1, lieu=lieu, x=X, y=Y, z=Z, bloc=K.BASES[i], batiment=p["nom"] if p else "", sorte=Ct.sorte(p),
                        local=[X - p["x"], Y - p["y"], Z - p["z"], p.get("quarts", 0)] if p else None)
            if not haute[idx(X, Y + 1, Z)]:
                defauts.append(dict(base, type="porte coupée", gravite="moyen", face=NOMF[f], detail="pas de moitié haute (%s au-dessus)" % L.NOMS[idx(X, Y + 1, Z)].split("[")[0]))
            for s in (1, -1):
                for t, g, d in juge_cote(X, Y, Z, dx, dz, s):
                    # d'où regarder : du côté opposé au défaut, vers la porte
                    defauts.append(dict(base, type=t, gravite=g, face=NOMF[f if s < 0 else (f + 2) % 4], detail=d))
    # entrées déclarées
    n_ent = 0
    for p in Ct.bat:
        for e in p["entrees_m"]:
            n_ent += 1
            x, y, z = e["m"]
            f = K.FACES.get(e.get("face"), -1)
            i0 = idx(x, y, z)
            if porte[i0] or f < 0:
                continue                                         # jugée avec les portes
            for yy in (y, y + 1):
                c = K.CAT[idx(x, yy, z)]
                if c in (K.OBJET, K.PLEIN, K.CLOTURE) and not (yy == y and c != K.OBJET and K.PASSE[idx(x, y + 2, z)]):
                    defauts.append(dict(controle=1, lieu=p["ville"], x=x, y=y, z=z, bloc=L.NOMS[idx(x, yy, z)].split("[")[0], batiment=p["nom"], sorte=Ct.sorte(p), local=None,
                                        type="entrée déclarée bouchée", gravite="grave" if c == K.OBJET else "moyen", face=e["face"],
                                        detail="%s dans la case de l'entrée (%s)" % (L.NOMS[idx(x, yy, z)].split("[")[0].split(":")[1], "pieds" if yy == y else "tête")))
                    break
    json.dump(dict(portes=n_portes, entrees=n_ent, par_lieu=dict(total), defauts=defauts), open(C.SORTIE / "c1_portes.json", "w"), ensure_ascii=False, indent=0)
    print(n_portes, "portes,", n_ent, "entrées déclarées,", len(defauts), "défauts")
    print(Counter((d["type"], d["gravite"]) for d in defauts).most_common())
    print(Counter((d["type"], d["sorte"]) for d in defauts).most_common())
    par = defaultdict(Counter)
    for d in defauts:
        par[d["lieu"]][d["type"]] += 1
    for l, c in sorted(par.items(), key=lambda e: -sum(e[1].values())):
        print("  %-18s %4d portes : %s" % (l, total[l], dict(c)))
    print("modèles fautifs :", Counter((d["batiment"], d["type"]) for d in defauts if d["gravite"] == "grave").most_common(25))


if __name__ == "__main__":
    main()
