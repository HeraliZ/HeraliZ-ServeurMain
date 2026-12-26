"""Images de la page pour la nuit du 24/12 : skins (planches), props et modèles (vrai jeu, avant et après), impacts, ciel et villes (paires déjà faites)."""
import sys
from pathlib import Path
from PIL import Image
S = Path("@ATELIER@"); D = S / "page2/site/img"; M = Path("/home/user/HeraliZ-ServeurMain/maquettes")
JA, JB = S / "jeu27", {"modeles": S / "jeu29/img_modeles", "props": S / "jeu29/img_props"}      # après : dernière série de photos
def ecrire(i, nom, l=1280, q=84):
    i = i.convert("RGB")
    if i.width > l: i = i.resize((l, round(i.height * l / i.width)), Image.LANCZOS)
    i.save(D / nom, quality=q, optimize=True, progressive=True)
# --- skins refaits (24/12 au matin) : planches de l'atelier
F = Path("@ATELIER@/skins2/final")
for k in ("collection_1", "collection_2"): ecrire(Image.open(F / (k + ".jpg")).convert("RGB"), f"sk_{k}.jpg", 2000)
for k in ("commun", "peu_commun", "rare", "epique", "legendaire", "mythique"): ecrire(Image.open(F / f"avant_apres_{k}.jpg").convert("RGB"), f"sk_av_{k}.jpg", 1600)
ecrire(Image.open(F / "sacs.jpg").convert("RGB"), "sk_sacs.jpg", 2400)
# --- props et modèles : même recadrage avant et après (x, y, largeur) dans la photo 1920 x 1080
C = {"m_recycleur_carte": ("modeles", 540, 330, 800), "m_recycleur_spawn": ("modeles", 540, 330, 800), "m_boites_2": ("modeles", 440, 190, 1400), "m_boites_3": ("modeles", 380, 160, 1500),
     "m_main_c4": ("modeles", 560, 650, 760), "m_pose_explosive_charge": ("modeles", 420, 340, 1080), "impact_pierre": ("modeles", 660, 330, 640), "impact_base_droit": ("modeles", 700, 380, 560),
     "p_garde_corps_pres": ("props", 440, 240, 1440), "p_grillage_pres": ("props", 100, 80, 1300), "p_gravats_pres": ("props", 260, 220, 1400), "p_lampe_pres": ("props", 560, 260, 800)}
for n, (s, x, y, l) in C.items():
    h = l * 9 // 16
    for k, d in (("avant", JA / f"img_{s}_avant"), ("apres", JB[s])):
        i = Image.open(d / (n + ".jpg")); y0 = min(y, i.height - h); ecrire(i.crop((x, y0, x + l, y0 + h)), f"{n}_{k}.jpg")
# --- impacts de balle : carrés noirs de TaCZ (essai d'hier) et nouveaux, même mur
for n in ("impacts_mur_droit", "impacts_mur_biais"):
    for k, d in (("avant", S / "jeu21/img_ci_biais"), ("apres", S / "jeu29/img_biais")):
        i = Image.open(d / (n + ".jpg")); W, H = i.size; ecrire(i.crop((int(W * .3), int(H * .3), int(W * .7), int(H * .7))).resize((1280, 720), Image.LANCZOS), f"{n}_{k}.jpg")
# --- lots 8 et 9 des props (vrai jeu, 24/12 01:10), recadrés
for n, (x, y, l) in {"caisse_fermee": (.2, .2, .56), "caisse_ouverte": (.12, .06, .8), "lanternes_nuit": (.22, .12, .6), "futs": (.2, .22, .52), "jarres": (.24, .26, .5),
                     "lustre": (.32, .28, .36), "arcades": (.2, .2, .65), "lit": (.32, .24, .38), "barricade": (.3, .2, .42)}.items():
    for k, d in (("avant", "img_props2_avant"), ("apres", "img_props2")):
        i = Image.open(S / "jeu31" / d / ("q_%s.jpg" % n)); W, H = i.size; ecrire(i.crop((int(x * W), int(y * H), int((x + l) * W), int((y + l) * H))).resize((1280, 720), Image.LANCZOS), f"p2_{n}_{k}.jpg")
for k, d in (("avant", "img_props2_avant"), ("apres", "img_props2")): ecrire(Image.open(S / "jeu31" / d / "p_garde_corps_pres.jpg").resize((1280, 720), Image.LANCZOS), f"p_garde_corps_pres_{k}.jpg")
# --- nature et villes proposées, vraies photos du jeu (24/12 01:15)
for n, f in (("nature_vrai_foret", "n_foret_midi"), ("nature_vrai_pluie", "n_foret_pluie"), ("nature_vrai_riviere", "n_riviere_midi"), ("nature_vrai_pente", "n_pente")):
    ecrire(Image.open(S / "jeu32/img_nature" / (f + ".jpg")).resize((1600, 900), Image.LANCZOS), n + ".jpg")
# --- villes : vraies photos du jeu, même endroit, hier (jeu23) et proposé (jeu33)
for n, b in (("vrai_gv270", "grande_ville_270"), ("vrai_gv180", "grande_ville_180"), ("vrai_vv90", "ville_voisine_90"), ("vrai_vv180", "ville_voisine_180")):
    ecrire(Image.open(S / "jeu23/img_ville_avant" / (b + ".jpg")).resize((1280, 720), Image.LANCZOS), n + "_avant.jpg")
    ecrire(Image.open(S / "jeu33/img_ville24b" / ("w_" + b.replace("ville_voisine", "voisine") + ".jpg")).resize((1280, 720), Image.LANCZOS), n + "_apres.jpg")
for n, f in (("vrai_bureau", "w_bureau"), ("vrai_refectoire", "w_refectoire"), ("vrai_salle", "w_salle_eau"), ("vrai_soir", "w_soir_grande_ville"), ("vrai_radio", "w_radio"), ("vrai_valmont", "w_valmont")):
    ecrire(Image.open(S / "jeu33/img_ville24b" / (f + ".jpg")).resize((1600, 900), Image.LANCZOS), n + ".jpg")
# --- personnages : vraies photos du jeu (24/12 01:40)
for n, f, b in (("vrai_persos_a", "p04_visages_de_pres_a", None), ("vrai_persos_b", "p05_visages_de_pres_b", None), ("vrai_persos_arme", "p07_arme_en_main", (.05, .28, .6))):
    i = Image.open(S / "jeu34/img_persos" / (f + ".jpg")); W, H = i.size
    if b: i = i.crop((int(b[0] * W), int(b[1] * H), int((b[0] + b[2]) * W), int((b[1] + b[2]) * H)))
    ecrire(i.resize((1600, 900), Image.LANCZOS), n + ".jpg")
# --- vision nocturne : vraies photos du jeu
for n in ("nv_cheveche", "nv_ville_hulotte", "nv_effraie", "nv_ville_grand_duc"): ecrire(Image.open(S / "jeu35/img_nocturne" / (n + ".jpg")).resize((1600, 900), Image.LANCZOS), n + ".jpg")
# --- lot 10 des props (vrai jeu, 24/12 02:00), recadrés
for n, (x, y, l) in {"conteneurs": (.12, .1, .7), "echelles_sanitaires": (.14, .22, .66), "mobilier_2": (.06, .2, .7), "lampadaire_tombe_caisse": (.14, .26, .7)}.items():
    for k, d in (("avant", "img_props3_avant"), ("apres", "img_props3")):
        i = Image.open(S / "jeu36" / d / ("r_%s.jpg" % n)); W, H = i.size; ecrire(i.crop((int(x * W), int(y * H), int((x + l) * W), int((y + l) * H))).resize((1280, 720), Image.LANCZOS), f"p3_{n}_{k}.jpg")
# --- hache, pioche : planches du 24/12
for n in ("hache", "pioche", "hache_pioche"):
    f = M / "outils_24dec" / ("planche_%s.jpg" % n)
    if f.exists(): ecrire(Image.open(f), "outil_%s.jpg" % n)
# --- troncs et vraies branches, vraies photos du jeu (24/12 02:15)
for n, f in (("branches_vrai_foret", "b_foret"), ("branches_vrai_haut", "b_foret_haut"), ("branches_vrai_morte", "b_morte")):
    for k, d in (("avant", "img_branches_avant"), ("apres", "img_branches")):
        g = S / "jeu37" / d / (f + ".jpg")
        if g.exists(): ecrire(Image.open(g).resize((1280, 720), Image.LANCZOS), f"{n}_{k}.jpg")
# --- outils : taille et geste de la pioche ; barre de vie validée
import shutil, subprocess
f = M / "outils_24dec/taille_comparee.jpg"
if f.exists(): ecrire(Image.open(f), "outil_taille.jpg", 1600)
for f, n, s in ((M / "outils_24dec/video_pioche.mp4", "outil_pioche_geste", 2), (M / "outils_24dec/video_hache.mp4", "outil_hache_geste", 2), (M / "outils_24dec/video_hache_pioche.mp4", "outil_hache_pioche_geste", 2),
                (M / "kukri/montage_kukri.mp4", "kukri", 6.4), (M / "katana/montage_katana.mp4", "katana", 6.4)):
    if f.exists():
        shutil.copy2(f, D / (n + ".mp4")); subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(s), "-i", str(f), "-frames:v", "1", "-q:v", "3", str(D / (n + ".jpg"))], check=True)
# --- outils dans le vrai jeu (24/12 03:00)
for n, f in (("outil_vrai_pioche", "o02_pioche_repos"), ("outil_vrai_hache", "o11_hache_droite_t07"), ("outil_vrai_hache_pioche", "o23_hache_pioche_pic_t02"), ("outil_vrai_autres", "o40_hache_face")):
    d = next((x for x in (S / "jeu40/img_outils", S / "jeu39/img_outils") if (x / (f + ".jpg")).exists()), None)
    if d:
        i = Image.open(d / (f + ".jpg")); W, H = i.size
        if n == "outil_vrai_autres": i = i.crop((int(W * .27), int(H * .14), int(W * .87), int(H * .74)))
        ecrire(i.resize((1600, 900), Image.LANCZOS), n + ".jpg", 1600)
for n, f in (("arbre_entaille", "a50_abattage_coup_10"), ("arbre_tombe", "a51_chute_03")):
    d = next((x for x in (S / "jeu42/img_abattre", S / "jeu41/img_abattre") if (x / (f + ".jpg")).exists()), None)
    if d: ecrire(Image.open(d / (f + ".jpg")).resize((1600, 900), Image.LANCZOS), n + ".jpg", 1600)
# --- armures : dix tenues, remplaçants
f = M / "outils_24dec/gisements/planche_gisements.jpg"
if f.exists(): i = Image.open(f); ecrire(i.crop((0, 1060, i.width, 2275)), "gisements.jpg", 1500)
for n, l in (("les_dix", 1900), ("les_dix_vrai_jeu", 2400)): ecrire(Image.open(M / "armures_24dec/planches" / (n + ".jpg")), n + ".jpg", l, 86)
f = M / "kukri/lames_vrai_jeu.jpg"
if f.exists(): ecrire(Image.open(f), "lames_vrai_jeu.jpg", 2000, 86)
# --- vraies feuilles : même endroit, même machine, avant et après (essai de fluidité)
for n in ("dedans", "cimes", "lisiere", "neige", "pente", "riviere"):
    b = "f_foret_" + n if n in ("dedans", "cimes", "lisiere") else "f_" + n
    for k in ("avant", "apres"):
        g = next((x for x in (S / "jeu40/img_fluid_05c" / f"{k}_{b}.jpg", S / "jeu39/img_fluid_avec" / f"{k}_{b}.jpg") if x.exists()), None)
        if g: ecrire(Image.open(g).resize((1280, 720), Image.LANCZOS), f"feuilles_vrai_{n}_{k}.jpg")
# --- neige dans les arbres, après correction (24/12 04:10) : même endroit, même partie
for k, q in (("avant", "anciens"), ("apres", "nouveaux")):
    g = S / "jeu44/img_neige" / ("n_arbre_entier_%s.jpg" % q)
    if g.exists(): ecrire(Image.open(g).resize((1280, 720), Image.LANCZOS), "feuilles_vrai_neige_%s.jpg" % k)
f = M / "hud_24dec/barre_craie_quatre_cas.jpg"
if f.exists(): ecrire(Image.open(f), "barre_craie.jpg", 1600)
# --- paires de paysage et de villes, sans texte
for f in sorted((M / "visuel_24dec/page").glob("*.jpg")): ecrire(Image.open(f), f.name)
for d, p in (("perso_24dec", "perso_"), ("armures_24dec", "arm_"), ("outils_24dec", "outil_")):
    for f in sorted((M / d / "page").glob("*.jpg")) if (M / d / "page").is_dir() else (): ecrire(Image.open(f), p + f.name)
print(len(list(D.glob("*.jpg"))), "images,", round(sum(f.stat().st_size for f in D.glob("*.jpg")) / 1e6, 1), "Mo")

# --- écran du coffre T7 (24/12)
J = Path("@ATELIER@/jeu46")
for k, f in (("avant", "img_ec1/g02_coffre_t7_revele.jpg"), ("apres", "img_t7/t7_c_revele.jpg")):
    i = Image.open(J / f); w, h = i.size; ecrire(i.crop((int(w * .2), 0, int(w * .8), h)), f"ecran_t7_{k}.jpg", 1100)

# --- skins dans le vrai jeu
ecrire(Image.open(J / "en_main_choisis.jpg"), "sk_en_main.jpg", 2000)
for k in (1, 2): ecrire(Image.open(J / f"mur_{k}.jpg"), f"sk_mur_{k}.jpg", 1600)
ecrire(Image.open(J / "atelier_skins.jpg"), "sk_atelier.jpg", 2000)
ecrire(Image.open(J / "sacs_portes.jpg"), "sk_sacs_vrai.jpg", 1800)
