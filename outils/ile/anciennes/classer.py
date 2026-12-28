"""Genre et milieu d'un ancien bâtiment, d'après sa fiche du catalogue (lieu d'origine, taille, hauteur, meubles à fouiller, matières).

Genres : maison, immeuble, commerce, public, ferme, hangar, industriel, militaire, prison, annexe (abri, cabanon, garage, kiosque : trop petit pour une parcelle
de maison). Milieux : ville, village, desert, neige, militaire, industriel, prison.
"""
import re

MILIEUX = {"ville": ("tcherno", "port", "valmont", "belcourt", "marbois", "clairval", "vertigny"), "desert": ("mirage",), "neige": ("arctique",),
           "militaire": ("aerodrome", "base_sentinelle"), "industriel": ("gaz", "silo", "radio"), "prison": ("prison",)}        # les autres lieux : village
MILIEU = {l: m for m, ls in MILIEUX.items() for l in ls}

COMMERCE = re.compile(r"distributeur|frigo_boissons|etagere_conserves|cagettes|caisse_bouteilles|caisses_biere|sacs_courses|boites_pizza|presentoir|caisse_enregistreuse|rayon|"
                      r"congelateur_coffre|palette_cartons|boites_chaussures|machine_coudre|comptoir|vitrine|bac_roulant")
FERME = re.compile(r"sacs_grain|loot_campagne|caisses_pommes|tonneau|botte|fourche|bidon_lait|auge|abreuvoir|caisse_legumes|ruche")
PUBLIC = re.compile(r"police|pompier|tenue_feu|brancard|bureau_ecolier|cartable|motopompe|extincteur_chariot|securite_civile|douane|medical|sac_secours|trousse_soins|"
                    r"valise_scientifique|malle_balisage|sac_infirmier|classeur_metal")
MAISON = re.compile(r"table_chevet|matelas|commode|canape|fauteuil|meuble_tv|panier_linge|coffre_jouets|meuble_vasque|element_cuisine|lave_linge|range_chaussures|"
                    r"tas_vetements|armoire$|frigo$|micro_ondes|cuisiniere|vaisselier|buffet|bibliotheque|valise")
ATELIER = re.compile(r"etagere_garage|caisse_outils|etabli|servante|pneus|jerricans|pots_peinture|futs|bobine_cable|bloc_batteries")
ARMEE = re.compile(r"^t[45]_|munitions|armoire_fusils|housse_fusil|sac_tactique")


def milieu(f):
    return MILIEU.get(f["lieu"], "village")


def _compte(f, motif):
    return sum(n for nom, n in f["loot"] if motif.search(nom))


def genre(f):
    m = milieu(f)
    grand = max(f["l"], f["p"])
    petit = f["couvert"] < 20 or f["aire"] < 36 or min(f["l"], f["p"]) < 5 or (f["ouvert"] and f["aire"] < 120) or (f["h"] >= 1.6 * max(f["l"], f["p"]) and f["aire"] < 90)
    if m == "prison":
        return "annexe" if petit else "prison"
    if m == "militaire":
        if petit:
            return "annexe"
        return "hangar" if f["ouvert"] and f["aire"] >= 150 else "militaire"
    if m == "industriel":
        if petit:
            return "annexe"
        return "hangar" if f["ouvert"] and f["aire"] >= 150 else "industriel"
    if petit:
        return "annexe"
    co, fe, pu, ma, at, ar = (_compte(f, r) for r in (COMMERCE, FERME, PUBLIC, MAISON, ATELIER, ARMEE))
    blocs = dict((a, b) for a, b in f["blocs"])
    foin = blocs.get("minecraft:hay_block", 0)
    if f["etages"] >= 4 or (f["etages"] == 3 and f["aire"] >= 150):
        return "immeuble"
    if (fe >= 2 and fe >= ma) or foin >= 6:
        return "ferme"
    if f["ouvert"] and f["aire"] >= 120:
        return "hangar"
    if ar >= 4 and ar > ma:
        return "militaire"
    if pu >= 3 and pu > ma and pu >= co:
        return "public"
    if co >= 3 and co > ma:
        return "commerce"
    if at >= 3 and at > ma and at > co:
        return "hangar" if grand >= 14 else "annexe"
    if any("station_service" in x for x in f["portes"]):
        return "commerce"
    if f["aire"] >= 450 and ma < 6 or f["aire"] >= 700:
        return "commerce" if co > pu else "public"
    if m in ("ville", "village") and f.get("pente", 1) < 0.35 and f["etages"] < 2:      # boîte à toit plat d'un seul niveau : local technique, poste, garage
        return "annexe" if f["aire"] < 150 else ("commerce" if co > pu else "public")
    return "maison"
