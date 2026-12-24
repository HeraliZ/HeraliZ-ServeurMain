"""Moulin à eau et sa roue (posée à part, dans le bief). Le moulin a sa face ouest contre le bief : l'arbre de la roue entre dans la salle des meules."""
from registre import batiment
from blocs import avec


def _vitre(v, x, y, z, al):
    v.pose(x, y, z, "air" if al.random() < .16 else "glass_pane")


@batiment("urbain_moulin", "maison", (19, 21, 17), niveau=2, zones=("clairval", "valmont"), cave=4, variantes=3, note="moulin à eau : meules et rouets en bas, logement du meunier à l'étage, grenier à grain et palan ; la roue se pose contre sa face ouest")
def moulin(v, al, o):
    pierre = ["d:pierre_seche", "stone_bricks"][o.get("pierre", int(al.integers(2)))]
    bois = ["d:bardage_gris", "white_concrete"][o.get("bois", int(al.integers(2)))]
    poutre, toit = "stripped_dark_oak_log", ["d:tuile_brune", "d:tuile_grise"][int(al.integers(2))]
    X0, X1, Z0, Z1 = 1, 16, 2, 13                                     # contour des murs
    v.boite(X0, -4, Z0, X1, -1, Z1, "stone_bricks")
    v.piece(X0, 0, Z0, X1, 5, Z1, mur=pierre, sol="stone_bricks", plafond="spruce_planks")
    v.murs(X0, 0, Z0, X1, 0, Z1, "stone_bricks")
    v.piece(X0, 5, Z0, X1, 10, Z1, mur=bois, sol="spruce_planks", plafond="spruce_planks")
    # chaînages et pans de bois
    for x, z in ((X0, Z0), (X1, Z0), (X0, Z1), (X1, Z1)):
        v.boite(x, 1, z, x, 4, z, "stone_bricks")
        v.boite(x, 5, z, x, 10, z, poutre + "[axis=y]")
    for y in (5, 10):
        v.boite(X0, y, Z1, X1, y, Z1, poutre + "[axis=x]")
        v.boite(X0, y, Z0, X1, y, Z0, poutre + "[axis=x]")
        v.boite(X0, y, Z0 + 1, X0, y, Z1 - 1, poutre + "[axis=z]")
        v.boite(X1, y, Z0 + 1, X1, y, Z1 - 1, poutre + "[axis=z]")
    for x in (6, 11):
        v.boite(x, 6, Z1, x, 9, Z1, poutre + "[axis=y]")
        v.boite(x, 6, Z0, x, 9, Z0, poutre + "[axis=y]")
    # toit
    v.toit_pentes(X0, Z0, X1, Z1, 10, toit + "_escalier", axe="x", pignon=bois, debord=1)
    # lucarne de levage au-dessus de la porte
    v.boite(7, 10, Z1, 10, 13, Z1, bois)
    v.vide(8, 10, Z1, 9, 12, Z1)
    v.boite(7, 13, Z1 - 3, 10, 13, Z1 + 1, toit)
    v.boite(8, 14, Z1 - 3, 9, 14, Z1 + 1, toit + "_dalle[type=bottom]")
    v.vide(8, 10, Z1 - 3, 9, 12, Z1 - 1)
    v.pose(8, 13, Z1 + 2, "spruce_fence")
    v.pose(8, 12, Z1 + 2, "chain[axis=y]")
    v.pose(8, 11, Z1 + 2, "chain[axis=y]")
    # portes et fenêtres
    v.porte_double(9, 1, Z1, "d:porte_grange", face="south", ouverte=al.random() < .5)
    v.entree(8, Z1 + 1)
    v.porte(X1, 1, 4, "dark_oak_door", face="east")
    v.entree(X1 + 1, 4, "east", principale=False)
    for x in (3, 4, 13, 14):
        for y in (2, 3):
            _vitre(v, x, y, Z1, al)
    for x in (4, 5, 12, 13):
        for y in (2, 3):
            _vitre(v, x, y, Z0, al)
    for x in (3, 4, 13, 14, 8, 9):
        for y in (7, 8):
            _vitre(v, x, y, Z1, al)
            _vitre(v, x, y, Z0, al)
    for z in (6, 9):
        for y in (7, 8):
            _vitre(v, X1, y, z, al)
            _vitre(v, X0, y, z, al)
    _vitre(v, X1, 2, 9, al)
    _vitre(v, X1, 3, 9, al)
    _vitre(v, X0, 12, 7, al)
    _vitre(v, X0, 12, 8, al)
    _vitre(v, X1, 12, 7, al)
    _vitre(v, X1, 12, 8, al)
    # --- rez-de-chaussée : l'arbre, le rouet, deux paires de meules sur leur beffroi
    v.boite(0, 4, 7, 4, 4, 7, "dark_oak_log[axis=x]")
    for y in range(1, 5):
        for z in range(5, 10):
            d = abs(y + .5 - 4) + abs(z - 7)
            if 1.6 < ((y - 4) ** 2 + (z - 7) ** 2) ** .5 < 3.2 and v.libre(4, y, z):
                v.pose(4, y, z, "spruce_planks" if (y + z) % 2 else "stripped_spruce_log[axis=x]")
    v.boite(5, 1, 6, 7, 1, 8, "spruce_planks")
    v.boite(5, 2, 6, 7, 2, 8, "smooth_stone_slab[type=bottom]")
    v.pose(6, 2, 7, "smooth_stone")
    v.pose(6, 3, 7, "spruce_fence")
    v.pose(6, 4, 7, "spruce_fence")
    v.pose(5, 2, 7, "smooth_stone_slab[type=bottom]")
    # escalier à l'est, le long du mur nord
    v.volee(10, 1, 4, "east", 5, "spruce_stairs", sous=None, degager=4)
    for i in range(5):
        v.pose(9 + i + 1, 1 + i, 3, "air") if False else None
    v.vide(11, 5, 4, 14, 5, 4)
    v.volee(10, 1, 4, "east", 5, "spruce_stairs", sous="spruce_planks", degager=4)
    v.conteneur(13, 1, 12, "t2_sacs_grain", "north")
    v.conteneur(14, 1, 12, "t2_sacs_grain", "north")
    v.conteneur(3, 1, 12, "t2_sacs_engrais", "north")
    # seconde paire de meules, démontée ; bluterie et balance
    v.boite(5, 1, 10, 6, 1, 11, "smooth_stone_slab[type=bottom]")
    v.pose(8, 1, 3, "barrel[facing=up]") if False else v.conteneur(8, 1, 3, "t2_caisse_ferme", "south")
    v.meuble(6, 1, 3, "table_metal", "south")
    v.conteneur(4, 1, 3, "t2_sacs_grain", "south")
    v.conteneur(12, 1, 8, "t2_etabli", "west") if al.random() < .6 else v.conteneur(14, 1, 8, "t2_caisse_outils", "west")
    v.conteneur(2, 1, 3, "t2_tonneau", "south")
    v.pose(9, 4, 8, "d:lampe_suspendue")
    v.meuble(15, 1, 11, "cartons_eventres", "west")
    # --- étage : cuisine-séjour à l'ouest, chambre à l'est
    v.boite(9, 6, Z0 + 1, 9, 9, Z1 - 1, "white_concrete")
    v.vide(10, 6, 3, 15, 9, 5)
    v.vide(9, 6, 5, 9, 7, 5)
    v.porte(9, 6, 9, "bamboo_door", face="west")
    v.porte(9, 6, 5, "bamboo_door", face="west", ouverte=True)
    for x in (3, 4, 5):
        pass
    v.meuble(2, 6, 3, "cuisine_meuble_bas", "south")
    v.conteneur(3, 6, 3, "t1_cuisiniere", "south")
    v.meuble(4, 6, 3, "cuisine_evier", "south")
    v.conteneur(5, 6, 3, "t2_vaisselier", "south")
    v.meuble(4, 6, 7, "table_cuisine", "south")
    v.meuble(4, 6, 8, "chaise_bois", "north")
    v.meuble(5, 6, 6, "chaise_bois_renversee", "south")
    v.conteneur(2, 6, 11, "t1_canape", "east") or v.conteneur(2, 6, 12, "t1_fauteuil", "north")
    v.pose(5, 9, 7, "d:lampe_suspendue")
    v.meuble(14, 6, 11, "lit_double", "north") or v.meuble(14, 6, 12, "lit_simple", "north")
    v.conteneur(10, 6, 12, "t2_armoire", "north")
    v.conteneur(12, 6, 12, "t1_table_chevet", "north")
    v.pose(12, 9, 9, "d:lampe_suspendue")
    # échelle de meunier vers le grenier
    v.volee(11, 6, 8, "east", 4, "spruce_stairs", sous=None, degager=4)
    v.boite(11, 10, 8, 14, 10, 8, "air")
    v.volee(11, 6, 8, "east", 5, "spruce_stairs", sous=None, degager=4)
    # --- grenier : sacs, trémie, un matelas de guetteur
    v.conteneur(3, 11, 7, "t2_sacs_grain", "east")
    v.conteneur(3, 11, 8, "t2_bac_rangement", "east")
    v.conteneur(5, 11, 6, ["t3_sac_chasse", "t2_malle", "t3_caisse_cartouches"][int(al.integers(3))], "south")
    # berge : dalles devant la porte
    for x in range(6, 12):
        v.pose(x, 0, Z1 + 1, "stone_bricks")
        if 7 <= x <= 10:
            v.pose(x, 0, Z1 + 2, "stone_bricks")
    v.usure(X0, 1, Z0, X1, 4, Z1, pierre, "mossy_stone_bricks" if pierre == "stone_bricks" else "mossy_cobblestone", .10)


@batiment("urbain_roue", "petit", (5, 13, 11), niveau=1, zones=("clairval", "valmont"), cave=2, variantes=1, note="grande roue de moulin, à l'arrêt, dans l'axe nord-sud ; son arbre sort à l'est à y = 5 ; y = 0 : premier bloc d'eau")
def roue(v, al, o):
    import math
    v.notes["sol"] = "eau"
    cy, cz, R = 5, 5, 5
    for x in (1, 3):                                                   # deux couronnes
        for a in range(0, 360, 4):
            y, z = round(cy + R * math.sin(math.radians(a))), round(cz + R * math.cos(math.radians(a)))
            v.pose(x, y, z, "stripped_dark_oak_log[axis=x]")
        for a in (0, 45, 90, 135, 180, 225, 270, 315):
            for r in range(1, R):
                y, z = round(cy + r * math.sin(math.radians(a))), round(cz + r * math.cos(math.radians(a)))
                if v.lire(x, y, z) == 0:
                    v.pose(x, y, z, "spruce_fence" if a % 90 else "stripped_spruce_log[axis=%s]" % ("z" if a in (0, 180) else "y"))
    for a in range(0, 360, 30):                                         # pales
        y, z = round(cy + R * math.sin(math.radians(a))), round(cz + R * math.cos(math.radians(a)))
        if al.random() < .9:
            v.pose(2, y, z, "spruce_planks")
    for x in range(0, 5):
        v.pose(x, cy, cz, "dark_oak_log[axis=x]")
    v.entree(2, 5, y=1)
