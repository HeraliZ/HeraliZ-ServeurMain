"""Contrôle sans le jeu : relit les trois fichiers écrits par fabriquer.py (comme le fait le mod) et dessine les zombies avec.

    python modules/monde/outils/zombies_28dec/apercu.py                 les 28 tenues au repos (de près, de loin) : apercu_tenues_N.png
    python modules/monde/outils/zombies_28dec/apercu.py blessures       quelques tenues dans plusieurs états : apercu_blessures.png
    python modules/monde/outils/zombies_28dec/apercu.py gestes [TENUE]  marche, coup, boiterie, à plat ventre, sans tête (jumeau des gestes du jeu) : apercu_gestes.png
Les images vont dans le dossier de travail (variable TRAVAIL), jamais dans Git. Rendus de programme, jamais des captures du jeu.
"""
import gzip, json, struct, sys
from outils3 import *
from decoupe import ANIMES, PARENTS, LUEUR, PRES, COIFFE_LO, COIFFE_HI, SANS_TETE, G_LO, G_HI, effectif, de_loin
from fabriquer import IMAGE, FACES, CORPS

M55 = 0x1555555555555555


def lire():
    d = gzip.decompress(FACES.read_bytes())
    sig, W, H, n = struct.unpack_from(">4siii", d, 0)
    assert sig == b"HZZ2"
    p, T = 16, {}
    for _ in range(n):
        l, = struct.unpack_from(">H", d, p); p += 2
        nom = d[p:p + l].decode(); p += l
        etat0, nq = struct.unpack_from(">qi", d, p); p += 12
        Q = []
        for _ in range(nq):
            os_, dr, st = struct.unpack_from(">BBB", d, p); p += 3
            f = struct.unpack_from(">27f", d, p); p += 108
            z, u, s, a, zp, up, ap = struct.unpack_from(">4Q3i", d, p); p += 44
            Q.append((os_, dr, st, np.array(f[:12]).reshape(4, 3), np.array(f[12:15]), np.array(f[15:]).reshape(3, 4), z, u, s, a, zp, up, ap))
        T[nom] = (etat0, Q)
    return T, np.asarray(Image.open(IMAGE).convert("RGBA"), np.float32) / 255, json.loads(CORPS.read_text(encoding="utf-8"))


def squelette(c):
    """Repères des 12 os d'une tenue au repos : [(rotation, origine)]."""
    M = []
    for i in range(12):
        R, o = M[PARENTS[i]] if PARENTS[i] >= 0 else (np.eye(3), np.zeros(3))
        p = c["pose"][i]
        M.append((R @ rot(*p[:3]), R @ (np.array(c["pivots"][i]) + p[3:6]) + o))
    return M


def gestes(c, etat, prot, phase=0., amp=0., age=0., coup=0., chasse=False, tete=0., regard=0., k=None):
    """Jumeau de RenduZombies28.poser (Java) : les 12 os posés par les gestes du jeu. À changer avec lui. k : part de la pose à plat ventre."""
    X, Y, Z, TY = 0, 1, 2, 4
    BASSIN, TORSE, TETE, BRAS_D, AVANT_D, BRAS_G, AVANT_G, CUISSE_D, TIBIA_D, CUISSE_G, TIBIA_G, MACHOIRE = range(12)
    A = np.array(c["pose"], float)
    ef = effectif(etat)
    st = lambda m: ef >> (2 * m) & 3
    sans_jambe = [any(st(23 + 4 * i + j) == 3 for j in range(3)) for i in (0, 1)]
    sans_pied = [st(26 + 4 * i) == 3 for i in (0, 1)]
    boite = [any(st(23 + 4 * i + j) == 2 for j in range(3)) or sans_pied[i] for i in (0, 1)]
    sin, cos = np.sin(phase), np.cos(phase)
    frappe = np.sin(coup * np.pi) if coup > 0 else 0.
    pas = [.3 if b else 1. for b in boite]
    A[CUISSE_D, X] = A[CUISSE_D, X] * .4 * (1 - amp) + cos * .85 * amp * pas[0]
    A[CUISSE_G, X] = A[CUISSE_G, X] * .4 * (1 - amp) - cos * .85 * amp * pas[1]
    A[TIBIA_D, X] = A[TIBIA_D, X] * .5 * (1 - amp) + max(0, sin) * .9 * amp * pas[0]
    A[TIBIA_G, X] = A[TIBIA_G, X] * .5 * (1 - amp) + max(0, -sin) * .9 * amp * pas[1]
    if boite[0] or boite[1]:
        cote = -1. if boite[0] and not boite[1] else 1. if boite[1] and not boite[0] else 0.
        A[BASSIN, Z] += cote * (.07 + .09 * max(0, -cote * sin)) * (.4 + .6 * amp)
        A[TORSE, Z] -= .05 * cote
    A[TORSE, X] += .06 * amp + np.sin(age * .05) * .02
    A[TORSE, Y] += sin * .07 * amp
    leve = (.22 if chasse else 0.) + frappe * .8
    A[BRAS_D, X] += -cos * .18 * amp + np.sin(age * .06) * .04 - leve
    A[BRAS_G, X] += cos * .18 * amp + np.sin(age * .06 + 1.7) * .04 - leve
    A[AVANT_D, X] *= 1 - frappe * .7
    A[AVANT_G, X] *= 1 - frappe * .7
    A[TETE, X] = A[TETE, X] * .6 + regard
    A[TETE, Y] = A[TETE, Y] * .6 + tete
    bouche = .2 + .45 * frappe if coup > 0 else .3 + .12 * np.sin(age * .35) if chasse else .1 + .12 * max(0, np.sin(age * .07))
    A[MACHOIRE, X] = A[MACHOIRE, X] * .5 + bouche
    if prot & SANS_TETE:
        A[TORSE, Z] += np.sin(age * .45) * .14
        A[TORSE, X] += np.sin(age * .3) * .08
        A[BRAS_D, X] += np.sin(age * .5) * .35
        A[BRAS_G, X] += np.sin(age * .5 + 2) * .35
    if k is None:
        k = 1. if sans_jambe[0] or sans_jambe[1] else 0.
    if k > 0:
        R = np.array(c["pose"], float)
        R[BASSIN, :3] = (1.2, 0, sin * .08 * amp); R[BASSIN, TY] = 9.6
        R[TORSE, :3] = (-.12, sin * .12 * amp, 0)
        R[TETE, X], R[TETE, Y] = -.8 + regard * .5, tete
        R[BRAS_D, X] = -2.8 + cos * .25 * amp - frappe * .3
        R[BRAS_G, X] = -2.8 - cos * .25 * amp - frappe * .3
        R[AVANT_D, X] = -.2 - max(0, sin) * .4 * amp
        R[AVANT_G, X] = -.2 - max(0, -sin) * .4 * amp
        R[CUISSE_D, X], R[CUISSE_G, X], R[TIBIA_D, X], R[TIBIA_G, X] = .22, .3, .08, .05
        R[MACHOIRE, X] = A[MACHOIRE, X]
        A += (R - A) * k
    M = []
    for i in range(12):
        Rm, o = M[PARENTS[i]] if PARENTS[i] >= 0 else (np.eye(3), np.zeros(3))
        M.append((Rm @ rot(*A[i, :3]), Rm @ (np.array(c["pivots"][i]) + A[i, 3:6]) + o))
    bas = [(M[t][0] @ np.array([0, 5. if sans_pied[i] else c["semelles"][i], 0]) + M[t][1])[1] for i, t in ((0, TIBIA_D), (1, TIBIA_G)) if not sans_jambe[i]]
    sol = (24 - max(bas)) * (1 - k) if bas else 0.
    return [(Rm, o + (0, sol, 0)) for Rm, o in M]


def surfaces_jeu(T, grande, corps, nom, etat=None, prot=0, style=0, lod=0, geste=None):
    etat0, Q = T[nom]
    e = de_loin(effectif(etat0 if etat is None else etat), lod)
    partis = e & (e >> 1) & M55
    M, S = squelette(corps["tenues"][nom]) if geste is None else gestes(corps["tenues"][nom], etat0 if etat is None else etat, prot, **geste), []
    H, W = grande.shape[:2]
    for (os_, dr, st, coins, n, uvs, z, u, s, a, zp, up, ap) in Q:
        if (lod and dr & PRES) or not st >> style & 1 or e & z or e & u != u or (a and not e & a) or partis & s or prot & zp or prot & up != up or (ap and not prot & ap):
            continue
        R, o = M[os_]
        u0, v0, u1, v1 = uvs[lod]
        x0, x1, y0, y1 = u0 * W, u1 * W, v0 * H, v1 * H
        im = grande[int(min(y0, y1)):max(int(round(max(y0, y1))), int(min(y0, y1)) + 1), int(min(x0, x1)):max(int(round(max(x0, x1))), int(min(x0, x1)) + 1)]
        if y0 > y1: im = im[::-1]
        if x0 > x1: im = im[:, ::-1]
        O = R @ coins[0] + o
        S.append((O, R @ (coins[1] - coins[0]), R @ (coins[3] - coins[0]), R @ n, np.ascontiguousarray(im), bool(dr & LUEUR), None, 0))
    return S


def mettre(e, **k):
    """mettre(etat, m3=2) : morceau 3 à l'os."""
    for c, v in k.items():
        m = int(c[1:])
        e = (e & ~(3 << 2 * m)) | (v << 2 * m)
    return e


if __name__ == "__main__":
    T, grande, corps = lire()
    noms = list(T)
    if "blessures" in sys.argv:
        choix = [n for n in sys.argv[2:] if n in T] or ["CIVIL", "ANTIEMEUTE", "CASQUE", "BUCHERON"]
        cas = [("au repos", lambda e: e, 0, 0), ("creusé partout", lambda e: e | (M55 & ~(e >> 1) & ~((e & M55) << 0)), COIFFE_LO | sum(G_LO(i) for i in range(4)), 1),
               ("coin du crâne, orbite", lambda e: mettre(e, m1=3, m0=1, m16=2, m24=2), 3, 1), ("moitié de tête, bras parti", lambda e: mettre(e, m0=3, m2=3, m4=3, m6=3, m16=3, m12=2), 3, 2),
               ("mâchoire, jambe partie", lambda e: mettre(e, m2=3, m3=3, m28=3, m13=3), 0, 3), ("gilet percé, à l'os", lambda e: mettre(e, m9=2, m10=2, m11=2, m20=2, m25=2, m29=2), COIFFE_LO | sum(G_LO(i) | G_HI(i) for i in range(4)), 0),
               ("sans tête", lambda e: e | 0xFFFF, 3 | SANS_TETE, 0), ("de loin", lambda e: mettre(e, m1=3, m20=3, m24=3), 3, 0)]
        im = Image.new("RGBA", (260 * len(cas), 420 * len(choix)), (30, 33, 40, 255))
        for j, n in enumerate(choix):
            for i, (t, f, p, st) in enumerate(cas):
                lod = 2 if t == "de loin" else 0
                im.alpha_composite(vue(surfaces_jeu(T, grande, corps, n, f(T[n][0]), p, st, lod), 260, 420, -32, 43, (0, 7.2, 0)), (260 * i, 420 * j))
        im.convert("RGB").save(TRAVAIL / "apercu_blessures.png")
    elif "gestes" in sys.argv:
        n = next((x for x in sys.argv[2:] if x in T), "CIVIL")
        e0 = T[n][0]
        lignes = [("marche", e0, 0, [dict(phase=p, amp=1., age=p * 9) for p in np.linspace(0, 2 * np.pi, 9)[:8]]),
                  ("repos, chasse, coup", e0, 0, [dict(age=0.), dict(age=40.), dict(chasse=True, age=5.), dict(chasse=True, coup=.25), dict(chasse=True, coup=.5), dict(chasse=True, coup=.75), dict(tete=.9, regard=.3), dict(tete=-.9, regard=-.4)]),
                  ("jambe cassée : il boite", mettre(e0, m25=2), 0, [dict(phase=p, amp=1., age=p * 9) for p in np.linspace(0, 2 * np.pi, 9)[:8]]),
                  ("jambe partie : il rampe", mettre(e0, m28=3), 0, [dict(phase=p, amp=1., age=p * 9, k=min(1., i / 2)) for i, p in enumerate(np.linspace(0, 2 * np.pi, 9)[:8])]),
                  ("sans tête : il titube", e0 | 0xFFFF, 3 | SANS_TETE, [dict(phase=p, amp=.6, age=p * 9) for p in np.linspace(0, 2 * np.pi, 9)[:8]])]
        im = Image.new("RGBA", (8 * 250, 400 * len(lignes)), (30, 33, 40, 255))
        for j, (t, e, p, G) in enumerate(lignes):
            for i, g in enumerate(G):
                S = surfaces_jeu(T, grande, corps, n, e, p, 1, 0, g)
                S.append((np.array([-14., 24.02, -14.]), np.array([28., 0, 0]), np.array([0, 0, 28.]), np.array([0, -1., 0]), np.full((2, 2, 4), (.16, .18, .2, 1.), np.float32), False, None, 0))   # le sol
                im.alpha_composite(vue(S, 250, 400, -62 if i % 2 == 0 else -25, 46, (0, 9., 0)), (250 * i, 400 * j))
        im.convert("RGB").save(TRAVAIL / "apercu_gestes.png")
    else:
        for k in range(0, len(noms), 14):
            im = Image.new("RGBA", (14 * 200, 760), (30, 33, 40, 255))
            for i, n in enumerate(noms[k:k + 14]):
                im.alpha_composite(vue(surfaces_jeu(T, grande, corps, n), 200, 330, -32, 43, (0, 7.2, 0)), (200 * i, 0))
                im.alpha_composite(vue(surfaces_jeu(T, grande, corps, n), 200, 330, 150, 43, (0, 7.2, 0)), (200 * i, 300))
                im.alpha_composite(vue(surfaces_jeu(T, grande, corps, n, lod=2), 100, 165, -32, 43, (0, 7.2, 0)), (200 * i + 50, 600))
            im.convert("RGB").save(TRAVAIL / f"apercu_tenues_{k // 14 + 1}.png")
    print("écrit dans", TRAVAIL)
