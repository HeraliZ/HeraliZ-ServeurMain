"""Bâtiments de l'ancienne carte à la place des bâtiments fabriqués (28/12, 22 h ; par défaut depuis le 29/12, HZ_ANCIENS=0 pour revenir aux fabriqués).

Le propriétaire : « je veux vraiment juste les bâtiments, et après on met nos routes et tout ». Nos rues, nos places et nos parcelles restent ; chaque bâtiment
fabriqué (maison, immeuble, commerce, bâtiment public, ferme, atelier) laisse la place à un ancien bâtiment du même genre et du milieu du lieu, choisi avec sa
vraie emprise, porte tournée vers la rue. Restent fabriqués : ce qui porte du jeu (salle à carte, gare, quai, moulin, marché, fontaine…) et les petites scènes.
Si aucun ancien bâtiment ne convient, la parcelle reste vide (jardin, cour) : compté dans `v.anciens["vides"]`, avec la raison.

Jamais choisis : un modèle à cases à ciel ouvert au milieu du toit (`trous` du catalogue), un bâtiment militaire ou une prison hors de sa zone, un bâtiment
d'industrie dans une rue d'habitation. Village et hameau : seulement des maisons, fermes, granges et petits commerces à toit en pente, sans fenêtres grillagées
ni toit encombré. Désert : ses modèles, plus les bâtiments à toit plat des villes, que la table des couleurs fond dans le sable.

Deux branchements :
- villes dessinées par le moteur (villes/_urbain.py : Ville.sur, Ville.poser, Ville.remplir, sauver ; villes/_jardins.py : annexes) ;
- lieux écrits à la main (aérodrome, base, silo, prison, raffinerie, Radio, Vertigny…) : `zones()`, appelé par l'assembleur à la lecture des lieux, glisse un
  ancien bâtiment du même genre dans l'emprise de chaque bâtiment fabriqué quand il y tient ; sinon le fabriqué reste, et se compte.
"""
import json
import os
import sys
from pathlib import Path

ICI = Path(__file__).resolve().parent
# genre du registre -> genres du catalogue, par préférence, selon le milieu du lieu
GENRES = {
    "ville": {"maison": ("maison",), "chalet": ("maison",), "ferme": ("ferme", "maison"), "immeuble": ("immeuble",), "commerce": ("commerce", "public"),
              "public": ("public", "commerce", "immeuble"), "industrie": ("hangar", "industriel")},
    "village": {"maison": ("maison",), "chalet": ("maison",), "ferme": ("ferme", "hangar", "maison"), "immeuble": ("maison",), "commerce": ("commerce", "maison"),
                "public": ("commerce", "maison", "ferme"), "industrie": ("hangar", "ferme")},
    "desert": {"maison": ("maison", "annexe", "commerce"), "desert": ("maison", "annexe", "commerce", "public"), "chalet": ("maison", "annexe"), "ferme": ("ferme", "hangar", "annexe"),
               "immeuble": ("public", "commerce", "maison"), "commerce": ("commerce", "public", "annexe"), "public": ("public", "commerce"), "industrie": ("hangar",)},
    "militaire": {"militaire": ("militaire", "hangar")},
    "prison": {"militaire": ("prison", "militaire")},
    "industriel": {"industrie": ("industriel", "hangar"), "immeuble": ("immeuble",), "public": ("public", "commerce"), "commerce": ("commerce",)},
    "neige": {"arctique": ("militaire", "maison", "hangar")},
}
RANGS = {"desert": 2}                                                  # le long d'une rue : jusqu'à quel rang de préférence on pioche (0 : seulement le premier genre)
GARDES = ("petit_", "urbain_", "jardin_", "hameau_puits", "hameau_fontaine", "hameau_porte", "hameau_tour", "gare", "bunker", "quai", "jetee", "voilier", "feu_", "ancien_",
          "ville_stade", "ville_marche_couvert", "ville_station_service", "sanatorium")      # lieux que l'on reconnaît de loin : ils restent
# milieu de chaque lieu (ses couleurs en viennent), hauteur et largeur de façade les plus grandes ; les autres : un village
LIEUX = {"clairval": ("ville", 26, 40), "valmont": ("ville", 40, 60), "tcherno": ("ville", 60, 64), "port": ("ville", 40, 60), "belcourt": ("ville", 30, 48), "marbois": ("ville", 30, 48),
         "mirage": ("desert", 30, 48)}
VILLAGE = ("village", 16, 30)
# lieux écrits à la main : leur milieu. Vertigny (ville en ruine) et la prison (rotonde, ailes et enceinte d'un seul tenant) restent comme elles sont.
ZONES = {"aerodrome": "militaire", "base_sentinelle": "militaire", "silo": "militaire", "prison": "prison", "gaz": "industriel", "radio": "industriel", "industrie_lieux": "industriel",
         "carriere": "industriel", "casse": "industriel", "ferme_vent": "industriel", "arctique": "neige"}
# dans ces lieux, seuls les bâtiments ordinaires laissent leur place (casernement, mess, bureaux, atelier, poste de garde…) : genres du catalogue permis.
# Tout le reste est un ouvrage du lieu (tente, mirador, hangar d'avions, cuve, tour, enceinte, manège…) et reste fabriqué.
ORDINAIRES = {
    "aero_baraquement": ("militaire",), "aero_mess": ("militaire",), "aero_meteo": ("militaire",), "aero_radio": ("militaire",), "aero_pompiers": ("militaire", "hangar"),
    "militaire_poste_garde": ("militaire",), "sentinelle_baraquement_coursives": ("militaire",), "sentinelle_baraquement_pavillon": ("militaire",), "sentinelle_armurerie": ("militaire",),
    "sentinelle_infirmerie": ("militaire",), "sentinelle_refectoire": ("militaire",), "sentinelle_etat_major": ("militaire",), "sentinelle_generateurs": ("militaire", "hangar"),
    "sentinelle_abri_radio": ("militaire",),
    "gaz_atelier": ("industriel", "hangar"), "gaz_bureaux": ("industriel",), "gaz_controle": ("industriel",), "gaz_garde": ("industriel",), "gaz_vestiaires": ("industriel",),
    "carriere_bureau": ("industriel",), "casse_bureau": ("industriel",), "radio_administration": ("industriel",), "radio_labo": ("industriel",), "eolienne_poste": ("industriel",),
    "arctique_vie": ("militaire",), "arctique_garage": ("militaire",),
}
FOIS = 2                                                               # un même modèle, au plus deux fois dans un lieu
GARDES_ZONES = ICI.parent / "anciennes" / "gardes.json"                # bâtiments de ces lieux qui restent fabriqués après contrôle (porte, objets du lieu) : [lieu, x, z, raison]


def actif():
    return os.environ.get("HZ_ANCIENS", "1") not in ("", "0", "non")


def _cat():
    if str(ICI.parent / "anciennes") not in sys.path:
        sys.path.insert(0, str(ICI.parent / "anciennes"))
    import catalogue
    import reprise
    return catalogue, reprise


def lieu(s):
    return LIEUX.get(s.id, VILLAGE)


def famille(nom):
    """Pour compter les répétitions : un ancien bâtiment et son jumeau (le même, découpé deux fois) ne font qu'un."""
    return _cat()[0].famille(nom) if nom.startswith("ancien_") else nom


def convient(f, m, gc):
    """Ce modèle du catalogue peut-il tenir le rôle `gc` dans un lieu du milieu `m` ?"""
    if f["genre"] != gc or f["trous"] or f["aire"] < 60:
        return False
    de = set(f["milieux"])
    if m == "village":
        return bool(de & {"village", "ville"}) and f["toit_pente"] >= .6 and f["grilles"] <= 4 and f["toit_objets"] <= 3
    if m == "ville":
        if gc in ("hangar", "industriel"):
            return bool(de & {"ville", "industriel", "village"})
        return bool(de & {"ville", "village"}) and (gc != "maison" or f["grilles"] <= 12)
    if m == "desert":
        return "desert" in de or (bool(de & {"ville", "village"}) and f["toit_pente"] < .25 and f["h"] <= 14 and f["grilles"] <= 8 and f["toit_objets"] <= 12)
    if m == "militaire":
        return "militaire" in de
    if m == "prison":
        return bool(de & {"prison", "militaire"})
    if m == "industriel":
        return bool(de & {"industriel", "ville"}) if gc in ("industriel", "hangar") else "ville" in de
    if m == "neige":
        return "neige" in de
    return False


# Mirage : médina, souk, remparts et palais sont d'un seul tenant et restent ; seules ses maisons et bâtiments isolés laissent leur place
ISOLES = ("desert_maison_riche", "desert_maison_patio", "desert_maison_potier", "desert_ferme_oasis", "desert_cafe", "desert_hammam", "desert_dispensaire", "desert_ecole")


def tenu(R, nom, m):
    """Sans ancien bâtiment à sa taille, ce bâtiment-là reste fabriqué plutôt que de laisser un vide : bâtiment public (mairie, école, église), maison isolée du désert."""
    return m == "desert" or R.TOUS[nom]["genre"] == "public"


def remplacable(R, nom, style, o, m="ville", verifier=True, ident=None):
    """None si ce bâtiment fabriqué laisse sa place à un ancien bâtiment ; sinon la raison pour laquelle il reste."""
    if nom.startswith("ancien_"):
        return "ancien"
    if "o_salle" in o or "salle" in o:
        return "salle à carte"
    if ident is not None:
        import recycleurs
        if (nom, ident) in recycleurs.LIEUX:
            return "recycleur de terrain"
    if m == "desert" and style == "rien":
        return None if nom in ISOLES and verifier and R.TOUS[nom]["genre"] in GENRES[m] else "médina, souk, rempart ou scène d'un seul tenant"
    if style in ("rien", "annexe") or nom.startswith(GARDES):
        return "scène, équipement ou lieu de jeu"
    if R.TOUS[nom]["genre"] not in GENRES[m]:
        return "genre « %s »" % R.TOUS[nom]["genre"]
    return None


def _candidats(m, haut, facade, genres):
    C, P = _cat()
    out = {}                                                           # le meilleur rang de chaque modèle : une maison vue d'abord comme « à défaut de ferme » (rang 2)
    for g in genres:                                                   # reste une maison de premier rang quand la rue demande aussi des maisons (Pont-Rouge, 29/12)
        for k, gc in enumerate(GENRES[m].get(g, ())):
            for f in C.fiches().values():
                if out.get(f["id"], 99) <= k or not convient(f, m, gc):
                    continue
                if f["h"] <= haut and P.taille(f)[0] <= facade:
                    out[f["id"]] = k
    return list(out.items())


def candidats(s, genres):
    """Anciens bâtiments de ces genres du registre qui conviennent à ce lieu : [(nom, rang du genre)]."""
    return _candidats(*lieu(s), genres)


def liste(s, R, noms, style, ecart, o):
    """Pour Ville.remplir : la liste des anciens bâtiments du genre de ceux demandés, l'écart entre voisins (jamais mur contre mur) et les options de pose."""
    m = lieu(s)[0]
    genres, ruines = [], []
    for n in noms:
        g = R.TOUS[n]["genre"] if n in R.TOUS else None
        if g in GENRES[m] and g not in genres and not n.startswith(GARDES):
            genres.append(g)
        elif g == "ruine":                                             # une ruine voulue (hameau brûlé) reste une ruine
            ruines.append(n)
    rang = RANGS.get(m, 0)
    l = [n for n, k in candidats(s, genres) if k <= rang or len(genres) == 1 and k <= 1 and genres[0] == "ferme"]
    if ruines and not l:
        return list(noms), ecart, o
    l += ruines
    if (ecart[0] if isinstance(ecart, tuple) else ecart) < 2:
        ecart = (2, 4)
    return l, ecart, dict(o, o_milieu=m)


def _proches(s, R, nom):
    """Candidats pour remplacer un bâtiment nommé : d'abord son genre, puis l'emprise la plus proche de la sienne, les modèles déjà posés dans la ville en dernier."""
    L, _, P = R.TOUS[nom]["taille"]
    deja = {b["nom"] for b in s.b}
    c = candidats(s, [R.TOUS[nom]["genre"]])
    return [n for n, k in sorted(c, key=lambda t: ((t[0] in deja) * 3 + t[1], abs(R.TOUS[t[0]]["taille"][0] - L) + abs(R.TOUS[t[0]]["taille"][2] - P), t[0]))
            if R.TOUS[n]["taille"][0] <= L + 6 and R.TOUS[n]["taille"][2] <= P + 6]


def sur(s, R, nom, rue, d, cote, retrait, ecart, o):
    """Pour Ville.sur : le premier ancien bâtiment qui tient à cet endroit de la rue ; sinon la parcelle reste vide."""
    for n in _proches(s, R, nom)[:24]:
        b = s.sur(n, rue, d, cote, retrait=retrait, ecart=ecart, strict=True, o_milieu=lieu(s)[0], **{k: v for k, v in o.items() if not k.startswith("o_")})
        if b is not None:
            b["remplace"] = nom
            s.anciens["poses"].append((nom, n))
            return b
    s.anciens["vides"].append((nom, "aucun ancien bâtiment de ce genre ne tient à cet endroit de la rue"))
    return None


def poser(s, R, U, nom, x, z, q, style, o):
    """Pour Ville.poser (place donnée au bloc près) : l'ancien bâtiment est calé sur la même façade, centré ; sinon la parcelle reste vide."""
    f0 = U.fiche(nom, 0, q)
    for n in _proches(s, R, nom)[:24]:
        f = U.fiche(n, 0, q, {"milieu": lieu(s)[0]})
        if q % 2 == 0:
            a, b = int(round(x + f0.l / 2 - f.l / 2)), (z + f0.p - f.p if q == 0 else z)
        else:
            a, b = (x if q == 1 else x + f0.l - f.l), int(round(z + f0.p / 2 - f.p / 2))
        if s.rect_ok(a, b, f.l, f.p, 1, 1, 99) is None:
            d = s.poser(n, a, b, q, style=style, verifier=False, o_milieu=lieu(s)[0], **{k: v for k, v in o.items() if not k.startswith("o_")})
            d["remplace"] = nom
            s.anciens["poses"].append((nom, n))
            return d
    if not tenu(R, nom, lieu(s)[0]):
        s.anciens["vides"].append((nom, "aucun ancien bâtiment de ce genre ne tient sur cette place"))
    return None


_AUTRES = None


def autres_lieux(R):
    """Emprises (x0, z0, x1, z1) des bâtiments des lieux écrits à la main (caves, bunkers, gares, Vertigny, petits lieux…). Un bâtiment fabriqué tenait à côté d'eux
    au bloc près ; un ancien bâtiment n'a pas la même taille : le moteur des villes leur garde la place (Ville.__init__)."""
    global _AUTRES
    if _AUTRES is None:
        import importlib.util
        out = []
        for f in sorted(ICI.glob("*.py")):
            if f.name.startswith("_") or f.stem in LIEUX or f.stem == "hameaux":
                continue
            try:
                sp = importlib.util.spec_from_file_location("autre_" + f.stem, f)
                m = importlib.util.module_from_spec(sp)
                sp.loader.exec_module(m)
            except Exception:  # noqa: BLE001
                continue
            for q in getattr(m, "POSES", []):
                b = R.TOUS.get(q[0])
                if b is None or (len(q) > 5 and q[5].get("chevauche")):
                    continue
                L, _, D = b["taille"]
                if q[4] % 2:
                    L, D = D, L
                out.append((int(q[2]), int(q[3]), int(q[2]) + L, int(q[3]) + D))
        _AUTRES = out
    return _AUTRES


def reserver(s, R, marge=2):
    """Marque dans la ville les emprises des autres lieux qui tombent dans sa fenêtre : aucun bâtiment automatique dessus."""
    for x0, z0, x1, z1 in autres_lieux(R):
        a, b, c, d = x0 - marge - s.x0, z0 - marge - s.z0, x1 + marge - s.x0, z1 + marge - s.z0
        if c > 0 and d > 0 and a < s.W and b < s.H:
            s.ailleurs[max(0, b):max(0, d), max(0, a):max(0, c)] = True


def couloir(x, z, f, loin=5):
    """Cases à garder libres devant la porte d'entrée d'un ancien bâtiment posé en (x, z) : `loin` cases dans l'axe, trois de large sur les trois premières
    (un objet large d'à côté ne déborde pas devant)."""
    c = set()
    for ex, ez, face, _ in f.entrees[:1]:
        dx, dz = {"south": (0, 1), "north": (0, -1), "west": (-1, 0), "east": (1, 0)}[face]
        for k in range(1, loin + 1):
            for w in ((-1, 0, 1) if k <= 3 else (0,)):
                c.add((x + int(ex) + dx * k + dz * w, z + int(ez) + dz * k + dx * w))
    return c


def couloirs(poses, U):
    """Les mêmes cases pour toutes les poses d'un plan (dictionnaires de l'assembleur) : aucun objet n'y glisse quand le sol est fini."""
    c = set()
    for p in poses:
        if p["nom"].startswith("ancien_"):
            c |= couloir(p["x"], p["z"], U.fiche(p["nom"], p["graine"], p["quarts"], {k: o for k, o in p["opts"].items() if k not in ("chevauche", "route", "y", "recycleur")}))
    return c


def degager_portes(s, loin=5):
    """Rien devant la porte d'entrée d'un ancien bâtiment : tout objet de rue ou de jardin (poubelle, boîte aux lettres, banc, arbre, voiture…) posé dans le
    couloir qui part de la porte est retiré. Les portes en retrait sous un auvent comptent depuis la porte elle-même. Rend le nombre d'objets ôtés."""
    import _urbain as U
    c = set()
    for b in s.b:
        if b["nom"].startswith("ancien_"):
            c |= couloir(b["x"], b["z"], U.fiche(b["nom"], b["graine"], b["q"], {k: o for k, o in b["opts"].items() if k not in ("chevauche", "route", "y")}), loin)
    avant = len(s.des.obj)
    s.des.obj[:] = [o for o in s.des.obj if not (o[0] in ("m", "c", "b", "arbre", "voiture") and (int(o[1]), int(o[2])) in c)]
    s.anciens["degages"] = avant - len(s.des.obj)
    return s.anciens["degages"]


# ------------------------------------------------------------------------------------------------ lieux écrits à la main
BILAN = {}                                                             # {lieu: {"poses": [(fabriqué, ancien, x, z)], "gardes": [(fabriqué, raison)]}}, rempli par zones()
QUARTS = {"south": 0, "west": 1, "north": 2, "east": 3}


def zones(villes, R):
    """Pour l'assembleur : [(lieu, voies, poses)] où, dans les lieux de ZONES, chaque bâtiment ordinaire (ORDINAIRES) laisse sa place à un ancien bâtiment du même
    genre qui tient dans son emprise : porte du même côté, à la même place que celle du bâtiment fabriqué quand l'emprise le permet (les allées y mènent déjà).
    Les autres restent fabriqués : BILAN dit pourquoi."""
    BILAN.clear()
    if not actif():
        return villes
    import _urbain as U
    C, P = _cat()
    F = C.fiches()
    gardes = {(g[0], g[1], g[2]): g[3] for g in json.loads(GARDES_ZONES.read_text())} if GARDES_ZONES.exists() else {}
    out = []
    for ville, voies, poses in villes:
        m = ZONES.get(ville)
        if m is None:
            out.append((ville, voies, poses))
            continue
        bil = BILAN.setdefault(ville, {"poses": [], "gardes": []})
        neuves, pris = [], []
        for q in poses:
            nom, graine, x, z, quarts = q[:5]
            opts = q[5] if len(q) > 5 else {}
            if nom not in R.TOUS or nom.startswith(GARDES):
                neuves.append(q)
                continue
            x, z = int(x), int(z)
            raison, choisi = None, None
            if "salle" in opts or "recycleur" in opts:
                raison = "salle à carte ou recycleur"
            elif nom not in ORDINAIRES:
                raison = "ouvrage du lieu (tente, mirador, hangar, cuve, tour, enceinte, manège…)"
            elif (ville, x, z) in gardes:
                raison = gardes[(ville, x, z)]
            if raison is None:
                f0 = U.fiche(nom, graine, quarts, {k: v for k, v in opts.items() if k not in ("chevauche", "route", "y")})
                if f0.notes.get("salle") or not f0.entrees:
                    raison = "salle à carte ou bâtiment sans porte"
            if raison is None:
                ex, ez, face, _ = sorted(f0.entrees, key=lambda e: not e[3])[0]
                qa = QUARTS[face]                                        # un ancien bâtiment a sa porte au sud : tourné, elle regarde du même côté que celle du fabriqué
                l0, p0 = f0.l, f0.p
                c = []
                for g in ORDINAIRES[nom]:
                    for f in F.values():
                        if not convient(f, m, g) or pris.count(f["famille"]) >= FOIS:
                            continue
                        fa = U.fiche(f["id"], graine, qa, {"milieu": m})
                        if fa.l <= l0 and fa.p <= p0 and fa.l * fa.p >= .22 * l0 * p0:
                            c.append((pris.count(f["famille"]), ORDINAIRES[nom].index(g), -fa.l * fa.p, f["id"]))
                if c:
                    n = min(c)[3]
                    fa = U.fiche(n, graine, qa, {"milieu": m})
                    ax, az = sorted(fa.entrees, key=lambda e: not e[3])[0][:2]
                    a = min(max(x + int(ex) - int(ax), x), x + l0 - fa.l)      # porte sur la porte ; sinon au plus près, sans sortir de l'emprise
                    d = min(max(z + int(ez) - int(az), z), z + p0 - fa.p)
                    o = {k: v for k, v in opts.items() if k in ("chevauche", "route")}
                    o.update(milieu=m, remplace=[nom, x, z, int(l0), int(p0)])
                    choisi = [n, graine, int(a), int(d), qa, o]
                    pris.append(F[n]["famille"])
                else:
                    raison = "aucun ancien bâtiment de ce genre ne tient dans son emprise"
            if choisi:
                neuves.append(choisi)
                bil["poses"].append((nom, choisi[0], x, z))
            else:
                neuves.append(q)
                bil["gardes"].append((nom, raison))
        out.append((ville, voies, neuves))
    return out
