"""Contrôle sans le jeu : relit les trois fichiers écrits par fabriquer_animaux.py (comme le fait le mod) et dessine les animaux avec.

    python modules/monde/outils/zombies_28dec/apercu_animaux.py                  les neuf animaux au repos (face, profil, dos, de loin) : apercu_animaux.png
    python modules/monde/outils/zombies_28dec/apercu_animaux.py blessures        chacun dans plusieurs états (tête à nu, pattes à l'os, parties) : apercu_animaux_blessures.png
    python modules/monde/outils/zombies_28dec/apercu_animaux.py gestes [ESPECE]  marche, chasse, coup, boiterie (jumeau des gestes du jeu) : apercu_animaux_gestes.png
Les images vont dans le dossier de travail (variable TRAVAIL), jamais dans Git. Rendus de programme, jamais des captures du jeu.
"""
import gzip, json, struct, sys
from outils3 import *
from fabriquer_animaux import IMAGE, FACES, FICHE, LUEUR, PRES, TOUJOURS

INTACT, OS_NU, PARTI = 0, 2, 3
OS_N = 13
ACORPS, ACOU, ATETE, AMACH, AQUEUE = range(5)
HAUT = [5, 7, 9, 11]                                                # haut des pattes AVD, AVG, ARD, ARG ; le bas : + 1
COTE = [-1., 1., -1., 1.]                                           # +1 : à gauche (x positif)
AVANT_ = [1., 1., -1., -1.]


def lire():
    d = gzip.decompress(FACES.read_bytes())
    sig, W, H, n = struct.unpack_from(">4siii", d, 0)
    assert sig == b"HZA1"
    p, T = 16, {}
    for _ in range(n):
        l, = struct.unpack_from(">H", d, p); p += 2
        nom = d[p:p + l].decode(); p += l
        etat0, nq = struct.unpack_from(">ii", d, p); p += 8
        Q = []
        for _ in range(nq):
            os_, dr, m, masque = struct.unpack_from(">BBBB", d, p); p += 4
            f = struct.unpack_from(">27f", d, p); p += 108
            Q.append((os_, dr, m, masque, np.array(f[:12]).reshape(4, 3), np.array(f[12:15]), np.array(f[15:]).reshape(3, 4)))
        T[nom] = (etat0, Q)
    return T, np.asarray(Image.open(IMAGE).convert("RGBA"), np.float32) / 255, json.loads(FICHE.read_text(encoding="utf-8"))


def etat_de(e, m):
    return e >> (2 * m) & 3


def gestes(fiche, c, etat, phase=0., amp=0., age=0., coup=0., chasse=False, tete=0., regard=0.):
    """Jumeau de RenduAnimaux.poser (Java) : les 13 os posés par les gestes du jeu. À changer avec lui."""
    X, Y, Z = 0, 1, 2
    A = np.array(c["pose"], float)
    partie = [etat_de(etat, 1 + i) == PARTI for i in range(4)]
    cassee = [etat_de(etat, 1 + i) != INTACT for i in range(4)]     # la patte à l'os de la planche aussi : ces bêtes boitent toutes un peu
    sin, cos = np.sin(phase), np.cos(phase)
    frappe = np.sin(coup * np.pi) if coup > 0 else 0.
    roulis = tangage = 0.
    for i in range(4):
        signe = 1. if i in (0, 3) else -1.                         # les pattes vont en diagonale
        pas = .3 if cassee[i] else 1.
        h, b = HAUT[i], HAUT[i] + 1
        A[h, X] = A[h, X] * (1 - amp) + signe * cos * .7 * amp * pas
        A[b, X] = A[b, X] * (1 - amp) + max(0., signe * sin) * .8 * amp * pas
        if partie[i]:                                               # le moignon reste levé
            A[h, X] = .35 * AVANT_[i] + signe * cos * .25 * amp
        w = .10 if partie[i] else .05 if cassee[i] else 0.
        roulis += COTE[i] * w * (.6 + .4 * amp + .8 * amp * max(0., -signe * cos))
        tangage += AVANT_[i] * w * .6
    A[ACORPS, Z] += roulis
    A[ACORPS, X] += tangage
    A[ACORPS, Y] += sin * .04 * amp
    A[ACOU, X] += (.18 if chasse else 0.) + np.sin(age * .05) * .03 + frappe * .3 - tangage
    A[ACOU, Y] += tete * .4
    A[ATETE, X] += regard * .5 - (.10 if chasse else 0.) - frappe * .15
    A[ATETE, Y] += tete * .6
    bouche = .2 + .45 * frappe if coup > 0 else .3 + .12 * np.sin(age * .35) if chasse else .1 + .12 * max(0, np.sin(age * .07))
    A[AMACH, X] = A[AMACH, X] * .5 + bouche
    A[AQUEUE, X] += np.sin(age * .25) * .10 + .25 * amp
    A[AQUEUE, Z] += np.sin(age * .4) * (.2 if chasse else .08)
    M = []
    for i in range(OS_N):
        par = fiche["parents"][i]
        Rm, o = M[par] if par >= 0 else (np.eye(3), np.zeros(3))
        M.append((Rm @ rot(*A[i, :3]), Rm @ (np.array(c["pivots"][i]) + A[i, 3:6]) + o))
    bas = max((M[HAUT[i]][0] @ np.array([0, c["moignons"][i], 0]) + M[HAUT[i]][1])[1] if partie[i] else (M[HAUT[i] + 1][0] @ np.array([0, c["sabots"][i], 0]) + M[HAUT[i] + 1][1])[1] for i in range(4))
    return [(Rm, o + (0, 24 - bas, 0)) for Rm, o in M]


def surfaces_jeu(T, grande, fiche, nom, etat=None, lod=0, geste=None):
    etat0, Q = T[nom]
    e = etat0 if etat is None else etat
    M, S = gestes(fiche, fiche["especes"][nom], e, **(geste or {})), []
    H, W = grande.shape[:2]
    for (os_, dr, m, masque, coins, n, uvs) in Q:
        if (lod and dr & PRES) or (m != TOUJOURS and not masque >> etat_de(e, m) & 1):
            continue
        R, o = M[os_]
        u0, v0, u1, v1 = uvs[lod]
        x0, x1, y0, y1 = u0 * W, u1 * W, v0 * H, v1 * H
        im = grande[int(y0):max(int(round(y1)), int(y0) + 1), int(x0):max(int(round(x1)), int(x0) + 1)]
        S.append((R @ coins[0] + o, R @ (coins[1] - coins[0]), R @ (coins[3] - coins[0]), R @ n, np.ascontiguousarray(im), bool(dr & LUEUR), None, 0))
    return S


def mettre(e, **k):
    """mettre(etat, m0=2) : la tête à l'os."""
    for c, v in k.items():
        m = int(c[1:])
        e = (e & ~(3 << 2 * m)) | (v << 2 * m)
    return e


SOL_ = lambda r=16.: (np.array([-r, 24.02, -r]), np.array([2 * r, 0, 0]), np.array([0, 0, 2 * r]), np.array([0, -1., 0]), np.full((2, 2, 4), (.16, .18, .2, 1.), np.float32), False, None, 0)


if __name__ == "__main__":
    T, grande, fiche = lire()
    noms = list(T)
    cadre = lambda n: max(34, fiche["especes"][n]["taille"][1] * 16 * 1.9)
    centre = lambda n: (0, 24 - fiche["especes"][n]["taille"][1] * 8 - 1, 0)
    if "blessures" in sys.argv:
        cas = [("au repos", lambda e: e, 0), ("crâne nu", lambda e: mettre(e, m0=2), 0), ("pattes à l'os", lambda e: mettre(e, m1=2, m2=2, m3=2, m4=2), 0),
               ("pattes en poil", lambda e: mettre(e, m1=0, m2=0, m3=0, m4=0), 0), ("une patte partie", lambda e: mettre(e, m2=3), 0), ("deux parties", lambda e: mettre(e, m1=3, m4=3, m0=2), 0),
               ("sans tête", lambda e: mettre(e, m0=3), 0), ("de loin", lambda e: mettre(e, m0=2, m2=3), 2)]
        im = Image.new("RGBA", (300 * len(cas), 300 * len(noms)), (30, 33, 40, 255))
        for j, n in enumerate(noms):
            for i, (t, f, lod) in enumerate(cas):
                im.alpha_composite(vue(surfaces_jeu(T, grande, fiche, n, f(T[n][0]), lod) + [SOL_()], 300, 300, 55 if i % 2 == 0 else -50, cadre(n), centre(n)), (300 * i, 300 * j))
        im.convert("RGB").save(TRAVAIL / "apercu_animaux_blessures.png")
    elif "gestes" in sys.argv:
        choix = [x for x in sys.argv[2:] if x in T] or ["LOUP", "CERF", "MOUTON"]
        marche = lambda a=1.: [dict(phase=p, amp=a, age=p * 9) for p in np.linspace(0, 2 * np.pi, 9)[:8]]
        im = Image.new("RGBA", (8 * 300, 300 * 4 * len(choix)), (30, 33, 40, 255))
        for k, n in enumerate(choix):
            e0 = T[n][0]
            lignes = [(e0, marche()), (e0, [dict(age=0.), dict(age=40.), dict(chasse=True, age=5.), dict(chasse=True, coup=.25), dict(chasse=True, coup=.5), dict(chasse=True, coup=.75), dict(tete=.8, regard=.3), dict(tete=-.8, regard=-.3)]),
                      (mettre(e0, m2=2, m1=0), marche()), (mettre(e0, m1=3, m4=3), marche(.6))]
            for j, (e, G) in enumerate(lignes):
                for i, g in enumerate(G):
                    im.alpha_composite(vue(surfaces_jeu(T, grande, fiche, n, e, 0, g) + [SOL_()], 300, 300, 70 if i % 2 == 0 else 35, cadre(n), centre(n)), (300 * i, 300 * (4 * k + j)))
        im.convert("RGB").save(TRAVAIL / "apercu_animaux_gestes.png")
    else:
        im = Image.new("RGBA", (len(noms) * 330, 1130), (30, 33, 40, 255))
        for i, n in enumerate(noms):
            for j, a in enumerate((40, 90, -150)):
                im.alpha_composite(vue(surfaces_jeu(T, grande, fiche, n), 330, 330, a, cadre(n), centre(n)), (330 * i, 330 * j))
            im.alpha_composite(vue(surfaces_jeu(T, grande, fiche, n, lod=1), 165, 140, 40, cadre(n), centre(n)), (330 * i, 990))
            im.alpha_composite(vue(surfaces_jeu(T, grande, fiche, n, lod=2), 100, 85, 40, cadre(n), centre(n)), (330 * i + 190, 1020))
        im.convert("RGB").save(TRAVAIL / "apercu_animaux.png")
    print("écrit dans", TRAVAIL)
