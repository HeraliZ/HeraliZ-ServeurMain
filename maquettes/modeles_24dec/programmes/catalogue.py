"""Tous les objets : nom -> fonction (faite à la demande, sans Blender)."""
import importlib

OBJETS = {"recycleur": ("recycleur", "recycleur", ("spawn",)), "recycleur_carte": ("recycleur", "recycleur", ("carte",)),
          "c4": ("explosifs3d", "c4", ()), "explosive_charge": ("explosifs3d", "charge", ()),
          "boites_nourriture": ("boites", "nourriture", ()), "boites_soins": ("boites", "soins", ()), "mallette_soins": ("boites", "soins_mallette", ()),
          "boites_munitions": ("boites", "munitions", ()), "supply_crate": ("largage", "supply_crate", ()), "lampe_suspendue": ("decors", "lampe", ()), "garde_corps": ("decors", "garde_corps", ()), "garde_corps_sombre": ("decors", "garde_corps", ("sombre",)), "grillage": ("decors", "grillage", ()), "echelle": ("echelle", "echelle", ()), "gravats": ("decors", "gravats", ()), "fenetre_claustra": ("decors2", "fenetre", ("claustra",)), "fenetre_moucharabieh": ("decors2", "fenetre", ("moucharabieh",)),
          "fenetre_moucharabieh_blanc": ("decors2", "fenetre", ("moucharabieh_blanc",)), "fut": ("decors2", "fut", ()), "jarres": ("decors2", "jarres", ()), "lanterne_fer": ("decors3", "lanterne_fer", ()), "lanterne_orientale": ("decors3", "lanterne_orientale", ()), "lustre_oriental": ("decors3", "lustre", ()),
          "lit_superpose": ("decors3", "lit", ()), "barricade": ("decors3", "barricade", ()), "icones": ("icones", "icones", ()), "echelles_fixes": ("decors5", "echelles", ()), "coussin": ("decors5", "coussin", ("coussin",)), "coussin_bleu": ("decors5", "coussin", ("coussin_bleu",)),
          "coussin_rouge": ("decors5", "coussin", ("coussin_rouge",)), "lavabo_sale": ("decors5", "lavabo", ()), "radiateur_mural": ("decors5", "radiateur", ()), "balustrade_bois": ("decors5", "balustrade", ()), "pylone_montagnes_russes": ("decors5", "pylone", ()), "barbeles": ("decors6", "barbeles", ()), "conduits": ("decors6", "conduits", ()), "fenetre_arc": ("decors6", "fenetre_arc", ()), "lampadaire": ("decors6", "lampadaire", ()), "conteneurs": ("decors7", "conteneurs", ()), "barrage_routier": ("decors8", "barrage_routier", ()), "banc_parc": ("decors8", "banc_parc", ()), "siege_gare": ("decors8", "siege_gare", ()), "lit_camp_militaire": ("decors8", "lit_camp", ()),
          "table_metal": ("decors8", "table_metal", ()), "chaise_metal": ("decors8", "chaise_metal", ()), "comptoir_caisse": ("decors8", "comptoir_caisse", ()), "generateur": ("decors8", "generateur", ()), "rocher": ("decors4", "rocher", ()), "toilettes_sales": ("decors4", "toilettes", ()), "lampadaire_tombe": ("decors4", "lampadaire", ()),
          "tas_fer": ("decors4", "tas_fer", ()), "supply_crate_bloc": ("decors4", "caisse_bloc", ())}


def faire(nom):
    m, f, a = OBJETS[nom]
    return getattr(importlib.import_module(m), f)(*a)
