"""Salles à carte : la porte de plusieurs blocs, ses pièces invisibles, son lecteur, et la note pour l'assembleur.

    from _salles import porte_a_carte, salle
    porte_a_carte(v, 12, 1, 8, "water_door", "south")            # maître en (12, 1, 8), on arrive par le sud, lecteur posé tout seul à droite
    salle(v, "Cale arrière", (8, 1, 2, 16, 4, 7))                # l'intérieur de la salle : coins compris, air et meubles seulement

SEULES ces portes obéissent à une carte (KeycardDoors.java) ; metal_door, door_bunker et door_office n'en ont que l'air.
Tailles vues de DEHORS, `x` compté depuis le maître vers la DROITE de la porte dans son repère (voir cases()) ; murs pleins tout autour du cadre.

  porte                 carte    cadre (large x haut)   maître             passage une fois ouverte            on pose le maître à
  qe_sliding_door       verte    2 x 2 (x 0..1)         coin du bas        2 x 2                               hauteur où l'on marche
  cargo_door            verte    3 x 3 (x -1..1)        milieu du bas      3 x 2                               hauteur où l'on marche
  fire_door             verte    4 x 3 (x -1..2)        2e du bas          2 au milieu, 2 de haut              hauteur où l'on marche
  water_door            bleue    3 x 3 (x -1..1)        milieu du bas      1,7 au milieu, 2,8 de haut          hauteur où l'on marche
  qe_containment_door   bleue    3 x 3 (x -1..1)        milieu du bas      2,5 x 2,2                           hauteur où l'on marche
  secure_access_door    bleue    5 x 5 (x -2..2)        milieu du bas      5 x 3, rangée du bas PLEINE         hauteur du PLANCHER (on marche dessus)
  vault_door            rouge    5 x 5 (x -2..2)        milieu du bas      3 x 3, rangée du bas PLEINE         hauteur du PLANCHER
  large_vehicle_door    rouge    7 x 6 (x -3..3)        milieu du bas      5 x 4                               hauteur où l'on marche
  round_airlock_door    aucune   4 x 4 (x -1..2)        2e du bas          2 au milieu, 2,5 de haut            hauteur où l'on marche (portes des bunkers)

Les pièces sont des blocs « b:universal_machine_part » : leurs données gardent la place du maître. Elle est écrite ici en RELATIF, clé
"ControllerRel" [dx, dy, dz] (volume.tourne la tourne, l'assembleur en fait "ControllerPos" en position du monde).
Lecteur : à 2 blocs au plus d'une case de la porte, sur chaque axe, accroché à un bloc plein, tourné vers celui qui arrive."""
import blocs as B
from blocs import avec
from volume import VEC, OPP

#  nom : (carte, x0, x1, hauteur, rangée du bas pleine ?)
PORTES = {"qe_sliding_door": ("verte", 0, 1, 2, False), "cargo_door": ("verte", -1, 1, 3, False), "fire_door": ("verte", -1, 2, 3, False),
          "water_door": ("bleue", -1, 1, 3, False), "qe_containment_door": ("bleue", -1, 1, 3, False), "secure_access_door": ("bleue", -2, 2, 5, True),
          "vault_door": ("rouge", -2, 2, 5, True), "large_vehicle_door": ("rouge", -3, 3, 6, False), "round_airlock_door": (None, -1, 2, 4, False)}
LECTEURS = {"verte": "card_reader_green", "bleue": "card_reader_blue", "rouge": "card_reader_red", "bois": "card_reader_bunker_bois", "pic": "card_reader_bunker_pic"}
# contrôle de circulation : une porte se franchit (dans volume.controler, un bloc « dur » arrête la marche)
for _n in list(PORTES) + ["universal_machine_part"]:
    if "heralisz_bunker:" + _n in B.DEFS:
        B.DEFS["heralisz_bunker:" + _n]["dur"] = False


def tourner(x, z, face):
    """Case du repère de la porte (dessinée face au nord : -z est devant) -> décalage dans le monde (MultiblockStructureHelper.rotate)."""
    return {"south": (-x, -z), "west": (z, -x), "east": (-z, x)}.get(face, (x, z))


def cases(porte, face):
    """Toutes les cases de la porte (décalages depuis le maître, lui compris)."""
    _, x0, x1, h, _ = PORTES[porte]
    return [(*tourner(x, 0, face)[:1], y, tourner(x, 0, face)[1]) for y in range(h) for x in range(x0, x1 + 1)]


def porte_a_carte(v, x, y, z, porte, face, couleur=None, lecteur=None):
    """Pose la porte (maître en x, y, z), qui se regarde depuis le côté `face`, ses pièces, leurs données et le lecteur.
    couleur : verte, bleue, rouge (celle de la porte par défaut), bois ou pic (portes de bunker : round_airlock_door).
    lecteur : (dx, dy, dz) depuis le maître ; par défaut contre le mur, à gauche de celui qui arrive, à hauteur d'œil."""
    nom = porte.split(":")[-1]
    if nom not in PORTES:
        raise B.BlocInconnu("porte à carte inconnue : %s ; permises : %s" % (porte, ", ".join(PORTES)))
    c, x0, x1, h, plein = PORTES[nom]
    couleur = couleur or c
    if c and couleur != c:
        v.avis.append("%s n'obéit qu'à une carte %s (demandé : %s)" % (nom, c, couleur))
    lieux = cases(nom, face)
    for d in lieux:
        p = (x + d[0], y + d[1], z + d[2])
        if not v.dedans(*p):
            v.avis.append("%s dépasse du volume en %s" % (nom, p))
            continue
        if d == (0, 0, 0):
            v.pose(*p, "b:%s[facing=%s]" % (nom, face))
            v.donnees[p] = {"id": "heralisz_bunker:door", "state": 0, "doorDeclId": nom, "locked": 0}
            if nom != "vault_door":                         # sans ces deux données, le jeu prend l'ancien modèle : porte dessinée de travers (24/12)
                v.donnees[p].update(modelType="modern", skin="default")
        else:
            v.pose(*p, "b:universal_machine_part")
            v.donnees[p] = {"id": "heralisz_bunker:universal_machine_part_be", "ControllerRel": [-d[0], -d[1], -d[2]], "PartRole": "DEFAULT"}
    # tout autour du cadre : du plein (sinon on contourne la porte ou on voit la salle)
    bords = [(a, b) for b in range(h) for a in (x0 - 1, x1 + 1)] + [(a, h) for a in range(x0, x1 + 1)]
    trous = []
    for a, b in bords:
        dx, dz = tourner(a, 0, face)
        p = (x + dx, y + b, z + dz)
        if v.dedans(*p) and v.lire(*p) < 2:
            trous.append(p)
    if trous:
        v.avis.append("%s : rien autour du cadre en %s" % (nom, trous[:4]))
    if couleur:
        if lecteur is None:
            # la « droite » du repère est à gauche de celui qui arrive ; essaie les deux côtés
            yl, essais = (2 if plein else 1), []
            for a in (x1 + 1, x0 - 1, x1 + 2, x0 - 2):
                m, d = tourner(a, 0, face), tourner(a, -1, face)
                essais.append(((d[0], yl, d[1]), (x + m[0], y + yl, z + m[1])))
            lecteur = next((d for d, m in essais if v.dedans(x + d[0], y + d[1], z + d[2]) and v.libre(x + d[0], y + d[1], z + d[2]) and v.lire(*m) > 1), essais[0][0])
        p = (x + lecteur[0], y + lecteur[1], z + lecteur[2])
        dx, dz = VEC[OPP[face]]
        if not v.dedans(*p) or v.lire(p[0] + dx, p[1], p[2] + dz) < 2:
            v.avis.append("lecteur de carte en %s : pas de bloc plein derrière lui" % (p,))
        if not any(max(abs(p[0] - x - d[0]), abs(p[1] - y - d[1]), abs(p[2] - z - d[2])) <= 2 for d in lieux):
            v.avis.append("lecteur de carte en %s : à plus de 2 blocs de la porte, il ne l'ouvrira pas" % (p,))
        v.pose(*p, "b:%s[facing=%s]" % (LECTEURS[couleur], face))
        s = v.notes.setdefault("salle", {})
        s.update({"couleur": couleur, "porte": [x, y, z], "bloc": nom, "lecteur": list(p)})
    return lieux


def porte_bunker(v, x, y, z, face, lequel):
    """Écluse ronde d'un des deux grands bunkers (« bois » ou « pic ») : maître en x, y, z (y : hauteur où l'on marche), vue de DEHORS par le côté `face` ;
    cadre de 4 x 4, du maître +1 à sa gauche à -2 à sa droite pour celui qui arrive. Un lecteur dehors et un dedans, à hauteur d'œil, contre le même mur.
    Donnée « bunker » du maître : la porte n'obéit qu'à la carte du bunker (/salle bunker ajouter n'est plus à taper), ouverte 20 min, annoncée à tout le serveur.
    Ce n'est PAS une salle à carte : note à part, v.notes["porte_bunker"]."""
    nom = {"bois": "Bunker des Bois", "pic": "Bunker du Pic"}[lequel]
    avant = v.notes.get("salle")
    lieux = porte_a_carte(v, x, y, z, "round_airlock_door", face, lequel)
    dehors = v.notes.pop("salle")["lecteur"]
    if avant is not None:
        v.notes["salle"] = avant
    v.donnees[(x, y, z)]["bunker"] = nom
    dx, dz = VEC[OPP[face]]
    d = [dehors[0] + 2 * dx, dehors[1], dehors[2] + 2 * dz]               # de l'autre côté du même mur
    if not v.dedans(*d) or not v.libre(*d):
        v.avis.append("lecteur du dedans : place prise en %s" % (d,))
    else:
        v.pose(*d, "b:%s[facing=%s]" % (LECTEURS[lequel], OPP[face]))
    v.notes["porte_bunker"] = {"nom": nom, "porte": [x, y, z], "lecteurs": [dehors, d]}
    return lieux


def salle(v, nom, boite):
    """Note l'intérieur de la salle (x0, y0, z0, x1, y1, z1, coins compris) : là où l'on se tient et où sont les conteneurs, sans les murs."""
    x0, y0, z0, x1, y1, z1 = boite
    b = [min(x0, x1), min(y0, y1), min(z0, z1), max(x0, x1), max(y0, y1), max(z0, z1)]
    v.notes.setdefault("salle", {}).update({"nom": nom, "boite": b})
    n = sum(b[0] <= l[0] <= b[3] and b[1] <= l[1] <= b[4] and b[2] <= l[2] <= b[5] for l in v.loot)
    if not 6 <= n <= 12:
        v.avis.append("salle à carte « %s » : %d conteneurs (6 à 12 voulus)" % (nom, n))
    return n


def exemple(v, alea=None, o=None):
    """Un petit poste en béton : couloir, porte étanche, salle bleue de huit conteneurs."""
    v.boite(0, -1, 0, 14, -1, 14, "stone")
    v.piece(0, 0, 0, 14, 5, 14, mur="d:beton_banche", sol="d:beton_piste", plafond="d:beton_banche")
    v.boite(1, 1, 8, 13, 4, 8, "d:beton_banche")
    v.porte(7, 1, 14, "iron_door", "south"); v.entree(7, 14)
    for i, n in enumerate(("t4_cantine", "t3_armoire_fusils", "t4_caisse_munitions_bois", "t5_caisse_optiques")):
        v.conteneur(2 + i * 3, 1, 1, n, "south")
    for z in (3, 5):
        v.conteneur(1, 1, z, "t4_cantine_ouverte", "east"); v.conteneur(13, 1, z, "t4_caisse_radio", "west")
    porte_a_carte(v, 7, 1, 8, "water_door", "south")
    salle(v, "Exemple", (1, 1, 1, 13, 4, 7))
    v.pose(7, 4, 4, "d:lampe_urgence"); v.pose(7, 4, 11, "d:lampe_urgence")


if __name__ == "__main__":
    import sys
    from pathlib import Path
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
    from volume import Volume
    import apercu
    w = Volume(15, 6, 15, cave=1, nom="exemple de salle à carte")
    exemple(w)
    for f in ("north", "east", "west"):                                # toutes les portes, tous les sens : aucun trou, aucune pièce hors du volume
        for n, (c, x0, x1, h, _) in PORTES.items():
            q = Volume(21, 9, 21)
            q.boite(0, 0, 0, 20, 8, 20, "stone")
            dx, dz = VEC[f]
            q.vide(*((1, 1, 1, 19, 7, 9) if f == "north" else (11, 1, 1, 19, 7, 19) if f == "east" else (1, 1, 1, 9, 7, 19)))
            porte_a_carte(q, 10, 1, 10, n, f, None if c else "bois")
            assert not q.avis, (n, f, q.avis)
    print("défauts :", w.controler())
    apercu.planche(w, str(Path(__file__).resolve().parents[1] / "planches/salles_exemple.jpg"))
    print(w.notes)
