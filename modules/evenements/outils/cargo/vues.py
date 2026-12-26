"""Ce qu'on voit de chaque endroit du bord : pour chaque case de 2 blocs où l'oeil d'un joueur peut être, la liste des paquets de faces (navire.bin) qui s'y voient. Le jeu ne dessine qu'eux :
rien derrière une cloison. Écrit vues.bin (lu par VuesCargo). Demande moderngl et un OpenGL 4.3 (Mesa suffit). À refaire après fabriquer.py et grille.py.
  python vues.py <coque.bin> <dossier assets/heraliz_evenements/cargo>
  python vues.py <coque.bin> <dossier> 3000     contrôle : autant de regards au sort, avec et sans la table, comparés point par point
  python vues.py <coque.bin> <dossier> 20000 completer     le même, et ce qui manquait est ajouté (à faire deux fois après la table, avec deux nombres différents)

Prudent : l'oeil est essayé en dix-huit points de la case (debout, accroupi, en saut), dans les six directions, et chaque case prend aussi tout ce que voient
ses voisines où l'on peut aller d'un pas.
Ailleurs (à l'eau, en l'air) : pas de liste, le jeu retombe sur les distances."""
import gzip
import struct
import sys
import time
from pathlib import Path

import numpy as np

import marche
from vrai_dessin import DECALQUE, TROUE, VERRE, ecart, lire_navire, lire_vues, matrices

TAILLE, POINTS, ECRAN = 2.0, 18, 384
PRES, VOLUMES = 4.0, ("machines", "cale1", "cale2", "passerelle", "barre", "gaillard")
YEUX = (1.62, 1.27, .45, 2.3, 2.85)                                    # debout, accroupi, à la nage, en saut

VSH = """#version 430
in vec3 Position; uniform mat4 M; uniform vec3 oeil; flat out int num;
void main() { gl_Position = M * vec4(Position - oeil, 1.0); num = gl_VertexID / 4; }"""
FSH_VIDE = "#version 430\nvoid main() {}"
FSH = """#version 430
layout(early_fragment_tests) in;
layout(std430, binding = 0) buffer Vues { uint vues[]; };
flat in int num;
void main() { vues[num] = 1u; }"""


def cases_des_yeux(coque):
    """{case: points} : partout où un joueur peut aller à pied, par les échelles ou en sautant."""
    b = marche.Bord(coque)
    C = {}
    for x, y, z in b.depuis(-20.5, 6.1, 3.5):
        X, Y, Z = x / 8 + b.ox, y / 8 + b.oy, z / 8 + b.oz
        for h in YEUX:
            if h > 1.62 and not b.tient(x, y + round((h - 1.62) * 8), z):
                continue                                              # plafond trop bas pour sauter
            C.setdefault((int(X // TAILLE), int((Y + h) // TAILLE), int(Z // TAILLE)), set()).add((X, Y + h, Z))
    return C


def dessinables(N, c):
    """Paquets que cette case peut dessiner : les parties assez proches (distance de boîte à boîte, la même pour tous ses points), les ouvertures bouchées des autres, les détails à leur distance."""
    boite = np.array(c) * TAILLE, (np.array(c) + 1) * TAILLE
    noms = [q["nom"] for q in N["parties"]]
    e = [float(np.linalg.norm(np.maximum(0, np.maximum(q["boite"][0] - boite[1], boite[0] - q["boite"][1])))) for q in N["parties"]]
    p = np.array([q["nom"] not in ("loin", "details") and not q["nom"].startswith("volets_") and x < q["a"] for q, x in zip(N["parties"], e)])
    for j, m in enumerate(noms):
        if m.startswith("volets_"):
            p[j] = not p[noms.index(m[7:])]
    partie = np.array([b["partie"] for b in N["blocs"]])
    k = noms.index("details")
    proche = np.array([ecart(np.clip((b["boite"][0] + b["boite"][1]) / 2, *boite), b["boite"]) for b in N["blocs"]])
    return p[partie] | (partie == k) & (proche < N["parties"][k]["a"])


def alentours(N, c):
    """Toujours gardé, vu ou non : la pièce entière dans les grands volumes, ce qui est à moins de PRES blocs ailleurs. L'oeil collé à un objet peut passer dedans et voir au travers : il doit
    rester quelque chose derrière."""
    boite = np.array(c) * TAILLE, (np.array(c) + 1) * TAILLE
    loin = [float(np.linalg.norm(np.maximum(0, np.maximum(b["boite"][0] - boite[1], boite[0] - b["boite"][1])))) for b in N["blocs"]]
    dedans = [q["nom"] in VOLUMES and bool((q["boite"][0] < boite[1]).all() and (q["boite"][1] > boite[0]).all()) for q in N["parties"]]
    return np.array([l < PRES or dedans[b["partie"]] for l, b in zip(loin, N["blocs"])])


def proches(A, B):
    """Deux places de ces listes à moins d'un demi-bloc : on passe de l'une à l'autre d'un pas."""
    A, B = np.array(list(A)), np.array(list(B))
    return any((np.abs(B - a).sum(1) < .5).any() for a in A)


def etaler(L, n):
    """n points de la liste, les plus loin les uns des autres."""
    P = np.array(sorted(L))
    if len(P) <= n:
        return P
    k = [int(np.argmin(P.sum(1)))]
    d = np.linalg.norm(P - P[k[0]], axis=1)
    while len(k) < n:
        k.append(int(np.argmax(d)))
        d = np.minimum(d, np.linalg.norm(P - P[k[-1]], axis=1))
    return P[k]


def main(coque, assets):
    import moderngl
    N = lire_navire(assets / "navire.bin")
    g = moderngl.create_standalone_context(backend="egl", require=430)
    fond, marque = g.program(vertex_shader=VSH, fragment_shader=FSH_VIDE), g.program(vertex_shader=VSH, fragment_shader=FSH)
    vb = g.buffer(N["sommets"].tobytes())
    n = len(N["sommets"]) // 4
    nb = len(N["blocs"])
    faces = np.concatenate([np.full(b["nombre"], i) for i, b in enumerate(N["blocs"])])
    genre = np.array([b["genre"] for b in N["blocs"]])
    f = g.framebuffer(depth_attachment=g.depth_renderbuffer((ECRAN, ECRAN)))
    S = g.buffer(reserve=n * 4)
    S.bind_to_storage_buffer(0)
    P = np.array([[1, 0, 0, 0], [0, 1, 0, 0], [0, 0, -1, -.06], [0, 0, -1, 0]], float)
    cotes = []
    for d, h in (((1, 0, 0), (0, 1, 0)), ((-1, 0, 0), (0, 1, 0)), ((0, 0, 1), (0, 1, 0)), ((0, 0, -1), (0, 1, 0)), ((0, 1, 0), (1, 0, 0)), ((0, -1, 0), (1, 0, 0))):
        d, h = np.array(d, float), np.array(h, float)
        M = np.eye(4)
        M[:3, :3] = np.cross(d, h), h, -d
        cotes.append(tuple((P @ M).T.ravel()))
    C = cases_des_yeux(coque)
    print("%d cases où l'oeil peut être" % len(C), flush=True)
    t, vus, actives = time.time(), {}, {}

    def liste(blocs):
        k = np.where(np.isin(faces, np.where(blocs)[0]))[0]
        return g.buffer((k[:, None] * 4 + np.array((0, 1, 2, 2, 3, 0))).astype("u4").tobytes()) if len(k) else None

    for i, (c, L) in enumerate(sorted(C.items())):
        a = actives[c] = dessinables(N, c)
        plein = liste(a & (genre == 0))
        LB = [(liste(a & (genre == 0)), True, False), (liste(a & (genre == TROUE)), True, False), (liste(a & (genre == DECALQUE)), True, True), (liste(a & (genre == VERRE)), False, False)]
        va = g.vertex_array(fond, [(vb, "3f4 20x", "Position")], plein)
        VA = [(g.vertex_array(marque, [(vb, "3f4 20x", "Position")], b), cull, decale) for b, cull, decale in LB if b]
        S.clear()
        f.use()
        for o in etaler(L, POINTS):
            fond["oeil"].value = marque["oeil"].value = tuple(o)
            for M in cotes:
                fond["M"].value = marque["M"].value = M
                f.depth_mask = True
                f.clear(depth=1.0)
                g.enable_only(moderngl.DEPTH_TEST | moderngl.CULL_FACE)
                g.depth_func = "<="
                g.polygon_offset = 0, 0
                va.render()
                f.depth_mask = False
                for v, cull, decale in VA:
                    g.enable_only(moderngl.DEPTH_TEST | (moderngl.CULL_FACE if cull else 0))
                    g.polygon_offset = (-1, -8) if decale else (0, 0)
                    v.render()
        m = np.frombuffer(S.read(), "u4") > 0
        q = np.zeros(nb, bool)
        q[np.unique(faces[m])] = True
        vus[c] = q
        for v in [va, *[v[0] for v in VA], plein, *[b[0] for b in LB if b[0]]]:
            v.release()
        if i % 200 == 199:
            print("  %d cases, %.0f s" % (i + 1, time.time() - t), flush=True)
    # ce que voient les voisines où l'on peut aller d'un pas (jamais à travers une cloison ou un plancher), dans la limite de ce que cette case dessine
    fin = {}
    for c, q in vus.items():
        r = q.copy()
        for d in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)):
            v = tuple(np.array(c) + d)
            if v in vus and proches(C[c], C[v]):
                r |= vus[v]
        fin[c] = (r | alentours(N, c)) & actives[c]
    ecrire(assets, N, fin, t, actives)


def ecrire(assets, N, fin, t, actives):
    nb = len(N["blocs"])
    lo, hi = np.min(list(fin), 0), np.max(list(fin), 0)
    T = hi - lo + 1
    ix, E, cases = {}, [], np.full(T[::-1], -1, "<i2")
    for c, q in sorted(fin.items()):
        b = np.packbits(q, bitorder="little").tobytes()
        if b not in ix:
            ix[b] = len(E)
            E.append(b)
        cases[tuple(np.array(c)[::-1] - lo[::-1])] = ix[b]
    b = struct.pack("<I4f3iii", 0x31565A48, *(lo * TAILLE), TAILLE, *T, nb, len(E)) + b"".join(E) + cases.tobytes()
    (assets / "vues.bin").write_bytes(gzip.compress(b, 9, mtime=0))
    taille = np.array([b["nombre"] for b in N["blocs"]])
    k = [int(taille[q].sum()) for q in fin.values()]
    print("%d cases, %d listes différentes sur %d paquets : %d faces gardées en moyenne, %d au plus (%d dessinables) ; %.0f Ko dans le jar, %.0f Ko en mémoire ; %.0f s" % (
        len(fin), len(E), nb, np.mean(k), max(k), max(int(taille[a].sum()) for a in actives.values()), (assets / "vues.bin").stat().st_size / 1e3, len(b) / 1e3, time.time() - t))


def controler(coque, assets, combien, completer=False):
    """Des regards tirés au sort, partout où l'oeil peut être : l'image faite avec la table et celle faite avec tout le navire doivent être la même, point par point.
    completer : ce qui manquait à une case lui est ajouté, à elle et à ses voisines d'un pas, et la table est réécrite."""
    import moderngl
    N = lire_navire(assets / "navire.bin")
    vues = lire_vues(assets / "vues.bin", len(N["blocs"]))
    g = moderngl.create_standalone_context(backend="egl", require=430)
    p = g.program(vertex_shader=VSH, fragment_shader="""#version 430
flat in int num; out vec4 o; void main() { int k = num + 1; o = vec4(k & 255, k >> 8 & 255, k >> 16, 255) / 255.0; }""")
    vb = g.buffer(N["sommets"].tobytes())
    faces = np.concatenate([np.full(b["nombre"], i) for i, b in enumerate(N["blocs"])])
    genre = np.array([b["genre"] for b in N["blocs"]])
    L, H = 640, 360
    f = g.framebuffer([g.renderbuffer((L, H), 4)], g.depth_renderbuffer((L, H)))
    d = np.random.default_rng((26, combien, completer))
    t, manque = time.time(), {}
    C = cases_des_yeux(coque)
    cles = sorted(C)
    pire, faux, points = [], 0, 0
    for _ in range(combien):
        c = cles[d.integers(len(cles))]
        o = np.array(sorted(C[c])[d.integers(len(C[c]))]) + d.uniform(-.12, .12, 3)
        q = vues(o)
        if q is None or tuple(int(v // TAILLE) for v in o) != c:
            continue
        a, h = d.uniform(0, 2 * np.pi), d.uniform(-.9, .9)
        M, P = matrices(o, o + (np.cos(a), h, np.sin(a)), 70, L, H)
        p["oeil"].value, p["M"].value = tuple(o), tuple((P @ M).T.ravel())
        im = []
        for blocs in (dessinables(N, c), q):
            f.use()
            f.depth_mask = True
            f.clear()
            for g_ in (0, TROUE, VERRE):                               # vitres : ici sans épaisseur sur la profondeur, comme en jeu
                k = np.where((blocs & (genre == g_))[faces])[0]
                if not len(k):
                    continue
                b = g.buffer((k[:, None] * 4 + np.array((0, 1, 2, 2, 3, 0))).astype("u4").tobytes())
                v = g.vertex_array(p, [(vb, "3f4 20x", "Position")], b)
                g.enable_only(moderngl.DEPTH_TEST | (0 if g_ == VERRE else moderngl.CULL_FACE))
                f.depth_mask = g_ == 0
                v.render()
                v.release()
                b.release()
            f.depth_mask = True
            im.append(np.frombuffer(f.read(components=3), "u1").reshape(H, L, 3))
        faux_ici = (im[0] != im[1]).any(2)
        n = int(faux_ici.sum())
        if n and completer:
            k = im[0][faux_ici].astype(int)
            k = np.unique(k[:, 0] + k[:, 1] * 256 + k[:, 2] * 65536)
            manque.setdefault(c, set()).update(faces[k[k > 0] - 1])
        points += L * H
        faux += n
        pire.append((n, tuple(o.round(2)), round(np.degrees(a)), int(q.sum())))
    pire.sort(reverse=True)
    print("%d regards : %d points faux sur %d millions ; %d regards parfaits ; les pires : %s" % (len(pire), faux, points // 10**6, sum(n == 0 for n, *_ in pire), pire[:6]))
    if completer:
        actives = {c: dessinables(N, c) for c in cles}
        fin = {c: vues((np.array(c) + .5) * TAILLE).copy() for c in cles}
        for c, q in manque.items():
            for e in [c] + [tuple(np.array(c) + v) for v in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1))]:
                if e in fin and (e == c or proches(C[c], C[e])):
                    fin[e][list(q)] = True
                    fin[e] &= actives[e]
        ecrire(assets, N, fin, t, actives)


if __name__ == "__main__":
    if len(sys.argv) > 3:
        controler(Path(sys.argv[1]), Path(sys.argv[2]), int(sys.argv[3]), len(sys.argv) > 4)
    else:
        main(Path(sys.argv[1]), Path(sys.argv[2]))
