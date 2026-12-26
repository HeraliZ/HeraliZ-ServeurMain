"""Étagères par thème, sur la charpente des étagères d'archives : pleine, penchée (à moitié tombée, appuyée à droite), tombée (contenu répandu)."""
from articles import *
from salon import habit

NIVEAUX = (1.4, 9.5, 16.7, 23.6, 30.4)          # hauteurs des tablettes : la place la plus haute en bas
NIVEAUX_P = (1.4, 9.5, 17.4, 27.4)              # penchée : une tablette de moins
# places autour de l'étagère tombée : x, z, pivot, tangage
PLACES = ((26.0, 16.6, 78, 0), (20.0, 21.4, 118, 6), (13.2, 14.0, 96, 0), (8.0, 26.2, -20, 0), (26.2, 27.0, 34, 0), (16.8, 28.2, -34, 0), (2.8, 20.6, -62, 0), (21.6, 29.6, 15, 0))
SOL = ((5.2, 11.2, 24, 0), (12.2, 12.6, -16, 0), (19.6, 12.8, 38, 0))
POSE = {"": (0, 0, "aghdr"), "cote": (0, 90, "adhrb"), "dos": (-90, 0, "agdhb"), "face": (90, 0, "rgdhb"), "env": (0, 180, "agdrb")}          # tangage, roulis, faces visibles

# thème : couleur, retouche, noms (fr, en, ru), pleine (du bas vers le haut), penchée (idem), au sol à gauche, répandu autour de l'étagère tombée ;
# « nom:variante/pose » (cote, dos, face : couché ; env : à l'envers) ; « *couleur » : un vêtement en tas
THEMES = {
    "militaire": ("#4f5742", None, ("militaire", "Military", "военный"), ("jerrican jerrican sac_marin mun:2", "grenades mun:0 mun:1 grenades", "ration radio casque musette", "treillis mun:0 mun:1 ration musette"),
                  ("sac_marin grenades", "mun:0 mun:1 radio", "casque ration"), "jerrican/dos mun:2/cote casque/env", "grenades ration radio jerrican/dos mun:0/cote casque/env treillis mun:1"),
    "medicale": ("#aab1b2", None, ("médicale", "Medical", "медицинский"), ("perfusions perfusions trousse gants", "medocs:0 medocs:1 flacons", "bac:0 bac:1 compresses compresses", "draps gants flacons bac:0"),
                 ("perfusions trousse", "medocs:0 bac:1", "flacons draps"), "bac:0/face compresses trousse/dos", "perfusions medocs:0 trousse/dos bac:1/face gants/cote compresses draps bac:0"),
    "garage": ("#7a4234", None, ("de garage", "Garage", "гаражный"), ("pneu pneu pneu jerrican_rouge", "outils:0 huile batterie batterie", "bacs:0 bacs:0 pots", "huile cable:0 cable:1 outils:1"),
               ("pneu pneu", "outils:0 batterie", "bacs:0 huile"), "pneu/dos pots/cote jerrican_rouge/dos", "outils:0 bacs:0/face pneu jerrican_rouge/dos pneu/dos batterie cable:0 pots/cote"),
    "conserves": ("#868a85", None, ("de conserves", "Canned Food", "продуктовый"), ("farine:0 bouteilles farine:1 farine:0", "conserves_r conserves_v conserves_r", "bocaux bocaux pates", "pates conserves_v sardines sardines"),
                  ("bouteilles farine:0", "conserves_r conserves_v", "bocaux pates"), "farine:1/face conserves_v/cote boite_seule:0/cote", "conserves_r farine:0 bouteilles conserves_v/face pates/dos farine:1/face boite_seule:1/cote boite_seule:0/cote"),
    "labo": ("#b2b8b8", None, ("de laboratoire", "Laboratory", "лабораторный"), ("bio bio fut fut", "microscope appareil verrerie", "boites_lab tubes tubes classeurs_lab", "verrerie boites_lab classeurs_lab"),
             ("bio fut", "appareil boites_lab", "verrerie classeurs_lab"), "bio/face fut/dos boites_lab/cote", "bio appareil fut boites_lab/face fut/dos microscope/cote classeurs_lab/dos boites_lab"),
    "scelles": ("#5f6b78", None, ("des scellés", "Evidence", "с вещдоками"), ("carton_scelle:0 carton_scelle:1 carton_scelle:0 carton_scelle:1", "sachets kraft:0 kraft:1 coffret", "classeurs_n ordi sachets", "carton_scelle:1 coffret kraft:0 carton_scelle:0"),
                ("carton_scelle:0 carton_scelle:1", "sachets coffret", "classeurs_n kraft:0"), "carton_scelle:1/cote kraft:1/dos ordi", "carton_scelle:0 carton_scelle:1 coffret sachets carton_scelle:0/face kraft:0/dos kraft:1/cote ordi"),
    "atelier": ("#41597a", None, ("d'atelier", "Workshop", "для мастерской"), ("moteur bobine:0 bobine:1 engrenages", "barres perceuse outils:1", "bacs:1 bacs:1 pots", "outils:1 bobine:2 perceuse"),
                ("moteur bobine:0", "perceuse engrenages", "bacs:1 bobine:2"), "bobine:1/dos outils:1/cote barres", "moteur outils:1 bobine:0/dos bacs:1/face perceuse/dos barres bobine:2 cable:1"),
    "polaire": ("#a9b6bd", "givre", ("polaire", "Polar", "полярный"), ("bidon_givre bidon_givre raquettes caisse_polaire", "caisse_polaire caisse_polaire gaz", "sac_orange sac_marine corde", "parkas glaciere parkas gaz"),
                ("caisse_polaire bidon_givre", "sac_orange gaz", "glaciere parkas"), "caisse_polaire/face corde bidon_givre/dos", "caisse_polaire glaciere sac_orange bidon_givre/dos caisse_polaire/face parkas corde gaz/cote"),
    "vetements": ("#8d8676", None, ("à vêtements", "Clothes", "для одежды"), ("boites_ch panier boites_ch chaussures:0", "pulls jeans chemises pulls", "couvertures carton_v couvertures chaussures:1", "jeans boites_ch pulls chemises"),
                  ("panier boites_ch", "pulls jeans chemises", "couvertures carton_v"), "boites_ch/cote *#4a5a6e chaussures:0", "carton_v/face panier couvertures boites_ch/cote *#7a3a32 chaussures:0 pulls *#8d8570"),
}


def lire_article(t):
    """« nom:variante/pose » -> (nom, variante, pose)."""
    t, _, pose = t.partition("/"); n, _, v = t.partition(":"); return n, int(v or 0), pose


def poser(o, t, x, z, ry=0, rx=0, y=0.0):
    """Article posé au sol, centré en (x, z), éventuellement couché."""
    if t[0] == "*": habit(o, x, y, z, t[1:], 20 + sum(map(ord, t)) % 40, ry, 8.0, 6.5, 1.5); return
    n, v, pose = lire_article(t); w, h, d, fn = ARTICLES[n]; px, pz, faces = POSE[pose]
    with o.place(x, 0, z, ry=ry, rx=rx, sol=y):
        with o.place(0, 0, 0, rx=px, rz=pz):
            with o.place(-w / 2, -h / 2, d / 2): fn(o, faces, v)


def garnir(o, y, rangee, x0, x1, prof, alea, droite=False, penche=False):
    """Pose une rangée d'articles sur une tablette, serrés vers la droite (étagère penchée) ou répartis ; ne dessine que les flancs visibles."""
    L = [lire_article(t) for t in rangee.split()]; W_ = [ARTICLES[n][0] for n, _, _ in L]; jeu = x1 - x0 - sum(W_)
    if jeu < -0.01: raise SystemExit("rangée trop large de %.1f : %s" % (-jeu, rangee))
    g = [0.25] * (len(L) - 1) if droite else [jeu / (len(L) + 0.6) * q for q in alea.uniform(0.6, 1.1, len(L) - 1)]; x = x1 - sum(W_) - sum(g) - 0.1 if droite else x0 + (jeu - sum(g)) * alea.uniform(0.25, 0.6)
    for i, (n, v, _) in enumerate(L):
        w, h, d, fn = ARTICLES[n]; hg = ARTICLES[L[i - 1][0]][1] if i else 0; hd = ARTICLES[L[i + 1][0]][1] if i < len(L) - 1 else 0; f = "ahr" + ("g" if h > hg + 0.5 or i == 0 or g[i - 1] > 1.0 else "") + ("d" if h > hd + 0.5 or i == len(L) - 1 or g[i] > 1.0 else "")
        with o.place(x, y, -0.5 - alea.uniform(0, 0.7) - max(0, (prof - 4.0 - d) * 0.25), ry=alea.uniform(-3, 3), pivot=(w / 2, 0, -d / 2)): fn(o, f, v)
        x += w + (g[i] if i < len(g) else 0)


def cadre(o, theme, etat, w, h, p, ys, dessous=26.0, faces="ar"):
    from articles import givre
    c, ap, *_ = THEMES[theme]; rayonnage(o, w, h, p, ys, dessous, etat, faces, c, 2.4, givre(0.9) if ap else None)


def pleine(o, theme):
    with o.place(0.4, 0, 14.4):
        cadre(o, theme, "plein", 31.2, 31.4, 13.0, NIVEAUX); al = np.random.default_rng(len(theme) * 7 + ord(theme[0]))
        for y, r in zip(NIVEAUX, THEMES[theme][3]): garnir(o, y, r, 1.3, 29.9, 13.0, al)
    o.solide((0.4, 0, 1.4, 31.6, 31.6, 14.4))


def penchee(o, theme):
    al = np.random.default_rng(len(theme) * 5 + ord(theme[1]))
    with o.place(0.6, 0, 13.6, rz=-11, pivot=(25.6, 0, 0)):
        cadre(o, theme, "penche", 25.4, 28.0, 12.0, NIVEAUX_P, 20.0)
        for y, r in zip(NIVEAUX_P, THEMES[theme][4]): garnir(o, y, r, 1.3, 24.1, 12.0, al, True)
    for i, ((x, z, ry, rx), t) in enumerate(zip(SOL, THEMES[theme][5].split())): poser(o, t, x, z, ry, rx, 0.03 * i)
    o.solide((1.0, 0, 6, 9.0, 6.0, 15.6), (4, 5, 1.6, 27.0, 16, 13.6), (8, 16, 1.6, 31.6, 31.5, 13.6), (12, 0, 1.6, 26.5, 5, 13.6))


def tombee(o, theme):
    c, ap, *_ = THEMES[theme]; from articles import givre
    with o.place(3.4, 0, 25.6, ry=85, sol=0):                              # tombée sur sa face, la tête à droite, soulevée par son contenu ; tablette du haut arrachée
        with o.place(0, 0, 0, rx=74): cadre(o, theme, "tombe", 21.4, 24.6, 10.4, (1.4, 8.4, 15.4, 22.4), 0.0)
    m = avec(tole, c, 80, 0.7, sale=0.10, apres=givre(0.9) if ap else None)
    with o.place(27.6, 0, 8.0, ry=66, rx=-62, sol=0): o.boite((-9.0, 0, -4.4), (9.0, 0.8, 4.4), m, "argdh", b=(m, {"D": 1.6}), D=2.4)
    for i, ((x, z, ry, rx), t) in enumerate(zip(PLACES, THEMES[theme][6].split())): poser(o, t, x, z, ry, rx, 0.03 * i)
    o.solide((3, 0, 4, 16, 11.0, 26.4), (16, 0, 4, 28.4, 14.5, 26.4), (4.6, 0, 23, 12, 5, 30.4), (22.8, 0, 21, 29.8, 5.4, 30.4))


def _declarer():
    for t, (_, _, (fr, en, ru), *_) in THEMES.items():
        r = ru + " стеллаж" if ru.endswith("й") else "стеллаж " + ru; g = lambda q: q[0].upper() + q[1:]
        for suf, cases, fn, noms in (("", (2, 2, 1), pleine, ("Étagère " + fr, en + " Shelf", g(r))), ("_penchee", (2, 2, 1), penchee, ("Étagère " + fr + " penchée", "Leaning " + en + " Shelf", "Накренившийся " + r)),
                                     ("_tombee", (2, 1, 2), tombee, ("Étagère " + fr + " tombée", "Fallen " + en + " Shelf", "Упавший " + r))):
            meuble("etagere_" + t + suf, cases, matiere="metal", noms=noms)(lambda o, t=t, fn=fn: fn(o, t))


_declarer()
