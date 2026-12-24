"""Reachability of the key places of each ClashWar map (A half; the B half is the mirror) and the path from spawn A to spawn B. Usage: python zones_xl.py [map id ...] (all four by default)"""
import sys

import acces_xl

ZONES = {
    "clashwar_2v2_kombinat": [
        ("toits des garages (nord-ouest)", 2, 30, 2, 24, 9, True),
        ("barre A : étage 1 (par l'escalier)", 31, 98, 31, 39, 9, True),
        ("barre A : étage 2", 31, 98, 31, 39, 13, True),
        ("barre A : étage 3 (fermé)", 31, 98, 31, 39, 17, False),
        ("barre A : toit (fermé)", 30, 99, 30, 40, 21, False),
        ("balcons, cour (z 41..42)", 31, 88, 41, 42, 13, True),
        ("auvents des entrées", 31, 88, 41, 42, 9, True),
        ("petite aile : étage 2", 90, 98, 42, 71, 13, True),
        ("sous-station : toit", 68, 78, 47, 54, 10, True),
        ("toboggan (plateforme)", 51, 53, 48, 50, 8, True),
        ("pigeonnier", 118, 121, 33, 36, 10, True),
        ("baraque : étage", 3, 12, 48, 59, 9, True),
        ("baraque : toit (fermé)", 2, 13, 46, 61, 15, False),
        ("chaufferie : passerelle", 78, 91, 4, 4, 9, True),
        ("chaufferie : toit (fermé)", 77, 92, 3, 12, 14, False),
        ("cheminée (fermée)", 94, 96, 4, 6, 12, False),
        ("magasin : toit", 105, 124, 3, 13, 10, True),
        ("butte du chantier", 2, 4, 30, 34, 8, True),
        ("fond de la fosse", 5, 14, 31, 39, 2, True),
        ("bus couché (dessus)", 39, 49, 15, 17, 8, True),
        ("hangar du spawn : toit (fermé)", 55, 74, 2, 12, 11, False),
    ],
    "clashwar_1v1_depot": [
        ("halle : galerie ouest", 21, 23, 36, 52, 9, True),
        ("halle : pont", 24, 36, 43, 45, 9, True),
        ("halle : galerie est (escalier B)", 37, 39, 36, 52, 9, True),
        ("halle : rez-de-chaussée", 21, 39, 36, 52, 5, True),
        ("halle : toit (fermé)", 20, 40, 35, 53, 13, False),
        ("départ : toit (fermé)", 23, 37, 2, 9, 10, False),
        ("wagons : dessus (fermé)", 8, 10, 15, 23, 10, False),
    ],
    "clashwar_2v2_kombinat": [
        ("chantier : dalle", 26, 48, 44, 62, 9, True),
        ("chantier : rez-de-chaussée", 26, 48, 44, 62, 5, True),
        ("départ : toit (fermé)", 29, 45, 2, 9, 10, False),
        ("grue (fermée)", 58, 62, 25, 29, 8, False),
        ("cabane : toit (fermé)", 8, 11, 17, 23, 8, False),
    ],
    "clashwar_3v3_port": [
        ("péniche : pont", 22, 62, 54, 62, 9, True),
        ("péniche : passage ouest", 31, 35, 54, 62, 5, True),
        ("péniche : passage est", 49, 53, 54, 62, 5, True),
        ("péniche : cale (fermée)", 37, 47, 54, 62, 5, False),
        ("cabine ouest", 26, 29, 57, 59, 9, True),
        ("départ : toit (fermé)", 32, 52, 2, 11, 10, False),
        ("conteneurs : dessus (fermé)", 36, 47, 21, 23, 8, False),
    ],
    "clashwar_4v4_garnison": [
        ("caserne : hall", 35, 65, 51, 73, 5, True),
        ("caserne : étage", 35, 65, 51, 73, 10, True),
        ("caserne : toit (fermé)", 34, 66, 50, 74, 15, False),
        ("départ : toit (fermé)", 38, 62, 2, 11, 10, False),
        ("mirador (fermé)", 84, 88, 28, 32, 16, False),
        ("hangar", 7, 19, 27, 38, 5, True),
    ],
}


def main(ident):
    m, st, vu = acces_xl.accessibles(ident)
    pb = 0
    for nom, x0, x1, z0, z1, y, voulu in ZONES.get(ident, []):
        n = int(vu[x0:x1 + 1, y, z0:z1 + 1].sum())
        ok = (n > 0) == voulu
        pb += 0 if ok else 1
        print(f"{'ok ' if ok else 'PB '} {nom:40s} pieds y={y:2d} : {n:4d} cases atteignables ({'voulu' if voulu else 'interdit'})")
    # the two teams reach each other (flood fill from spawn A alone reaches every spawn B)
    _m, _st, vu_a = acces_xl.accessibles(ident, departs=("spawn_a",))
    sb = [tuple(int(v) for v in (q[0], round(q[1]), q[2])) for q in m["meta"]["points"]["spawn_b"]]
    ok = all(vu_a[p] for p in sb)
    pb += 0 if ok else 1
    print(f"{'ok ' if ok else 'PB '} depuis le spawn A on atteint le spawn B à pied")
    print(pb, "problème(s)")
    return pb


if __name__ == "__main__":
    sys.exit(1 if sum(main(c) for c in (sys.argv[1:] or list(ZONES))) else 0)
