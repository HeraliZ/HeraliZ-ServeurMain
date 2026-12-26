"""Tous les contrôles d'un coup, sur les jars fabriqués par outils/construire.py (à lancer AVANT tout envoi au Ptero).

    python outils/verifier.py                     tous les mods
    python outils/verifier.py events bases        seulement ceux-là
    python outils/verifier.py --rapide            sans verif_reobf
    python outils/verifier.py --sans-split        sans verif_split (machine sans Minecraft en noms SRG, ex. GitHub)
    python outils/verifier.py --images            seulement les contrôles d'images (numpy et Pillow ; ni jars ni secrets)

Contrôles :
  - verif_split      : séparation client / serveur de chaque mod coupé (besoin de outils/chemins_local.json : Minecraft
                       client et serveur en noms SRG ; voir outils/chemins.py) ;
  - check_geckolib   : API de geckolib222 4.4.7 respectée, aucun GeckoLib embarqué ;
  - verif_reobf      : noms de Minecraft réobfusqués (sinon plantage au chargement) ;
  - mention          : LICENCE-HeraliZ.txt dans chaque jar de nos mods (propriété HeraliZ) ;
  - livraison        : chaque jar de livraison/ est bien la copie du jar contrôlé (rien de copié en cours de fabrication) ;
  - lod              : conteneurs allégés à jour avec leurs modèles (module loot, JDK présent ;
                       modules/loot/outils/lod_props.py --controle) ;
  - meubles          : conteneurs au modèle des meubles neufs, à jour avec leur liste et les collisions des meubles (module loot ;
                       modules/loot/outils/meubles_fouillables.py --verifier) ;
  - tenues_loin      : versions lointaines des tenues à jour avec leurs modèles et leurs images (module equipement ;
                       modules/equipement/outils/tenues_loin.py --verifier, sans dépendance) ;
  - structures       : structures du ClashWar sans bloc de meuble absent du jar cfm, ni sable ni gravier au-dessus du vide
                       (24/12 : ils tombaient à la pose et laissaient des trous dans le sol des arènes ; module clashwar ;
                       modules/clashwar/outils/nettoyer_structures.py --verifier) ;
  - caisses         : aucun objet de Minecraft ni objet disparu dans les caisses, et chaque objet annoncé à sa vraie
                       rareté (outils/caisses.py) ;
  - economie         : marchands (revente et recyclage d'un article jamais au-dessus de 50 % de son prix, sans et avec
                       la bêta, outils/marchands.py --controle), recycleur à jour et armes / accessoires un peu sous le
                       prix de Mila (outils/recyclage.py --verifier), boucles d'argent de la bêta
                       (outils/loot_beta.py --economie) ;
  - atlas            : grande texture des blocs dans 8192 x 8192 (au-delà, Minecraft la double : +336 Mo de mémoire
                       graphique le 17/11) et aucune image retirée par nos filtres citée par un modèle
                       (outils/atlas_blocs.py --verifier, sans dépendance : tourne aussi sur GitHub) ;
  - jars             : rien de ce que les copies allégées de cfm et geckolib222 ne livrent pas ne sert encore
                       (outils/jars_inutiles.py --verifier, sans dépendance : tourne aussi sur GitHub) ;
  - matmos           : sons longs de MAtmos lus en continu, à jour avec son jar (outils/sons_matmos.py --verifier) ;
  - raretes          : chaque arme, accessoire, munition, pièce d'armure et composant a sa rareté dans raretes.json
                       (sinon rien dans son infobulle), et aucun nom d'objet ne contient le mot d'une rareté (elle n'est
                       que le badge de l'infobulle) ; outils/raretes_objets.py --verifier ;
  - silencieux       : chaque silencieux des gunpacks (serveur/tacz) a sa portée de son (outils/silencieux.py) ;
  - accessoires      : listes communes d'accessoires TaCZ à jour (gunpack heraliz_accessoires, outils/accessoires.py) ;
  - lod_armes        : versions allégées des armes vues en 3e personne (décision du 20/11) à jour avec les modèles
                       des gunpacks, chaque version citée trouvée, aucune arme sans (outils/lod_armes.py --verifier,
                       sans dépendance : tourne aussi sur GitHub) ;
  - logos            : plus de logo « M » de Max Stuff sur les icônes d'accessoires (outils/icones_sans_logo.py) ;
  - icones           : icônes « carte » des accessoires (chargeurs, munitions spéciales, crosses d'usine) à la couleur
                       de leur rareté (outils/icones_accessoires.py) ;
  - en_main          : table des accessoires TaCZ tenus en main qui sortaient de l'écran, à jour avec les gunpacks
                       (module armes ; modules/armes/outils/accessoires_en_main.py --verifier) ;
  - 3d               : chargeurs en 3D (modèles pris dans les armes, affichages, icônes) à jour avec les gunpacks
                       (outils/accessoires_3d.py --verifier) ;
  - verif_accessoires : chaque accessoire TaCZ bien placé sur chaque arme qui l'accepte, ni flottant, ni traversant,
                       ni invisible (outils/verif_accessoires.py ; défauts acceptés listés dans l'outil) ;
  - trouees          : images trouées des blocs (feuillages, grillages, lettres) sans point « à moitié vide » : le jeu des joueurs
                       (Embeddium) dessine dès 0,1 d'opacité, ces points y font des taches et des liserés sombres
                       (outils/images_trouees.py --verifier) ;
  - bunkers_caches   : les bunkers ne se repèrent ni dans le masque de construction envoyé aux joueurs, ni sur la vue du ciel de
                       la carte M (outils/bunkers_caches.py --verifier) ;
  - polices          : une seule copie des polices DM Sans, Onest et Oswald, dans le noyau ; les polices des modules la
                       citent (outils/polices_partagees.py --verifier) ;
  - synchro          : listes envoyées par différences (liste Tab, tags de clan, liste vocale, 21/11) : les trois copies
                       de Synchro.java identiques et l'essai hors du jeu juste (outils/verif_synchro.py ; essai sauté sans
                       javac) ;
  - authme           : aucun pseudo sans mot de passe (UnrestrictedName vide) dans l'AuthMe du serveur en jeu
                       (serveur/plugins/AuthMe/config.yml ; les bots du banc n'y sont que dans son serveur d'essai) ;
                       mémoire des comptes coupée (« caching: false », 23/12 : sinon des inscriptions restent sans connexion) ;
  - langues          : textes français, anglais et russe avec les mêmes paramètres et codes couleur
                       (outils/verifier_langues.py ; un texte pas encore traduit n'est qu'un avertissement), et chaque
                       clé citée par le code de TOUS les modules présente et appelée avec assez de valeurs (21/11) ;
  - dessins         : dessins des skins (shaders camo* et fx* de heralisz_camo, et heralisz_camo.glsl ; 21/11,
                       docs/SKINS_PROTEGES.md) : la copie des jars -serveur et -complet d'armes est exactement le dossier
                       des sources modules/armes/dessins/ (le serveur l'envoie aux joueurs) ; étape 2 : aucun dessin dans
                       les assets du jar des joueurs (-client) ni du jar -complet, le sticker y reste ;
  - noms perso      : aucun mot de outils/noms_interdits.txt (prénoms, anciens pseudos…, un par ligne, fichier hors Git)
                       dans nos sources ni dans nos jars.
Code de sortie 1 au moindre problème.
"""
import os
import re
import shutil
import subprocess
import sys
import tempfile
import zipfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import chemins  # noqa: E402
import construire  # noqa: E402

D = chemins.DEPOT
O = D / "outils"


def options_split(p, cote):
    """Options en plus pour verif_split, propres à certains mods (contenu embarqué exprès, mod facultatif absent)."""
    o = []
    if p.name == "voix":
        api = sorted(Path.home().glob(".gradle/caches/modules-2/files-2.1/de.maxhenkel.voicechat/voicechat-api/*/*/voicechat-api-*.jar"))
        if api:
            o += ["--ref", str(api[-1])]
        o += ["--embarque", "%s,LICENSE-concentus.txt" % (p / "libs/concentus-1.0.2-caracrea.jar")]
    if p.name == "emotes":
        jj = p / "libs/heraliz_emote-jarjar-2.5.2.jar"
        tmp = Path(tempfile.mkdtemp(prefix="hz_emote_"))
        with zipfile.ZipFile(jj) as z:
            refs = []
            for n in z.namelist():
                if n.endswith(".jar"):
                    t = tmp / Path(n).name
                    t.write_bytes(z.read(n))
                    refs.append(str(t))
        o += ["--embarque", str(jj), "--ref", ",".join(refs)]
    if p.name == "anticheat" and cote == "serveur":
        o += ["--embarque", "META-INF/spartan/client.bin"]   # copie du jar joueur (défi d'intégrité)
    if p.name == "clashwar":
        # Curios facultatif (CuriosCompat : tenue du kit, vidage au Coffre), lu seulement s'il est chargé
        o += ["--ref", ",".join(str(x) for x in sorted(chemins.MODS_TIERS.glob("curios-*.jar")))]
    if p.name == "monde" and cote != "serveur":
        # gestes d'attaque sur les modèles de Mutants & Zombies : config Mixin facultative (heralisz_utils_zombies)
        o += ["--ref", ",".join(str(x) for x in sorted(chemins.MODS_TIERS.glob("MutantsZombies-*.jar")))]
    return o


def lancer(args):
    # sortie des outils en UTF-8 (sinon, sous Windows, les accents arrivent abîmés et les lignes ne se reconnaissent plus)
    env = dict(os.environ, PYTHONIOENCODING="utf-8", PYTHONUTF8="1")
    r = subprocess.run([sys.executable, "-X", "utf8"] + args, cwd=D, capture_output=True, text=True, encoding="utf-8",
                       errors="replace", env=env)
    return r.returncode, r.stdout + r.stderr


def pseudos_sans_mot_de_passe():
    """Pseudos de UnrestrictedName dans l'AuthMe du serveur en jeu (audit du 19/11) : en mode hors ligne, ils entrent sans
    mot de passe. Toujours vide dans le dépôt ; le banc met ses bots dans SON serveur d'essai (serveur_local.py --banc)."""
    f = D / "serveur" / "plugins" / "AuthMe" / "config.yml"
    if not f.exists():
        return []
    lignes = f.read_text(encoding="utf-8", errors="replace").splitlines()
    for i, l in enumerate(lignes):
        m = re.match(r"^\s*UnrestrictedName:\s*(.*?)\s*$", l)
        if not m:
            continue
        if m.group(1) not in ("", "[]"):
            return [x.strip(" '\"") for x in m.group(1).strip("[]").split(",") if x.strip(" '\"")]
        noms = []
        for x in lignes[i + 1:]:
            if x.strip().startswith("#"):
                continue
            mx = re.match(r"^\s*-\s*['\"]?([^'\"]*)['\"]?\s*$", x)
            if not mx:
                break
            noms.append(mx.group(1))
        return noms
    return []


def noms_interdits():
    f = O / "noms_interdits.txt"
    if not f.exists():
        print("[verifier] outils/noms_interdits.txt absent : contrôle des noms perso sauté")
        return None
    mots = [l.strip() for l in f.read_text(encoding="utf-8").splitlines() if l.strip() and not l.startswith("#")]
    return re.compile("(?i)(%s)" % "|".join(re.escape(m) for m in mots)) if mots else None


def controle_dessins():
    """Dessins des skins (docs/SKINS_PROTEGES.md, étape 2 du 21/11) : la copie des jars -serveur et -complet d'armes est
    exactement le dossier des sources modules/armes/dessins/ (comme processServeurResources de modules/armes/build.gradle),
    et aucun dessin n'est resté dans les assets du jar des joueurs (-client) ni du jar -complet : ni camo*, ni fx* dans
    heralisz_camo/shaders/core, ni heralisz_camo.glsl. Le sticker, lui, reste dans les assets."""
    dessins = chemins.MODS / "armes" / "dessins"
    attendus = {"heralisz_camo_dessins/" + f.relative_to(dessins).as_posix() for f in dessins.rglob("*") if f.is_file()}
    erreurs = 0
    if not any(re.fullmatch(r"heralisz_camo_dessins/heralisz_camo/shaders/core/camo_\d+\.fsh", n) for n in attendus):
        print("[dessins]    modules/armes/dessins/ : aucun programme de camo (camo_<n>.fsh) : rien à envoyer aux joueurs")
        erreurs += 1
    jars = construire.jars(chemins.MODS / "armes")
    for cote in ("serveur", "complet"):
        j = jars.get(cote)
        if not j or not j.exists():
            continue
        with zipfile.ZipFile(j) as z:
            vus = {n for n in z.namelist() if n.startswith("heralisz_camo_dessins/") and not n.endswith("/")}
        manque, en_trop = sorted(attendus - vus), sorted(vus - attendus)
        if manque or en_trop:
            print("[dessins]    %s : copie des dessins des skins différente des sources (%d manquant(s) %s, %d en trop %s)"
                  % (j.name, len(manque), manque[:3], len(en_trop), en_trop[:3]))
            erreurs += 1
        else:
            print("[dessins]    %s : %d fichiers des dessins des skins, comme les sources" % (j.name, len(vus)))
    # étape 2 : plus aucun dessin dans les assets (le jeu les reçoit du serveur) ; le sticker y reste
    interdits = re.compile(r"assets/heralisz_camo/shaders/core/(camo|fx)[^/]*|assets/minecraft/shaders/include/heralisz_camo\.glsl")
    for cote in ("client", "complet"):
        j = jars.get(cote)
        if not j or not j.exists():
            continue
        with zipfile.ZipFile(j) as z:
            noms = z.namelist()
        restes = sorted(n for n in noms if interdits.fullmatch(n))
        if restes:
            print("[dessins]    %s : %d dessin(s) des skins encore dans les assets %s : ils ne vont que dans la copie du serveur"
                  % (j.name, len(restes), restes[:3]))
            erreurs += 1
        elif "assets/heralisz_camo/shaders/core/sticker.json" not in noms:
            print("[dessins]    %s : le programme du sticker manque dans les assets (il reste dans le jar des joueurs)" % j.name)
            erreurs += 1
        else:
            print("[dessins]    %s : aucun dessin des skins dans les assets (sticker gardé)" % j.name)
    return erreurs


def controles_images(choisis):
    """Contrôles qui lisent les images avec numpy et Pillow (logos, icônes des accessoires, chargeurs 3D, accessoires
    tenus en main, placement des accessoires, images trouées) ; sans ces bibliothèques, sautés. Rend le nombre de problèmes. Sur GitHub :
    job « images » de branches.yml (21/11), sans aucun secret, avec numpy et Pillow figés (outils/requis_images.txt)."""
    erreurs = 0
    # logo « M » de Max Stuff retiré des icônes (choix du propriétaire, 11/10) : un gunpack remis à neuf le ramènerait.
    # L'outil lit les images avec numpy et Pillow : sans eux (machines de GitHub), contrôle sauté comme verif_reobf.
    import importlib.util
    if not (importlib.util.find_spec("numpy") and importlib.util.find_spec("PIL")):
        print("[logos] numpy ou Pillow absent : contrôle des logos sauté (à faire sur un PC)")
        code = 0
    else:
        code, out = lancer([str(O / "icones_sans_logo.py"), "--verifier"])
    if code != 0:
        for l in out.splitlines():
            if l.startswith("[logos]"):
                print(l.strip())
        print("[logos] relancer : python outils/icones_sans_logo.py")
        erreurs += 1
    # icônes « carte » des accessoires à la couleur de leur rareté (retour du propriétaire du 11/11) : une rareté changée
    # dans raretes.json ou un gunpack ajouté demande de les refaire. numpy et Pillow : sans eux, sauté comme les logos.
    if not (importlib.util.find_spec("numpy") and importlib.util.find_spec("PIL")):
        print("[icones] numpy ou Pillow absent : couleur des icônes d'accessoires non contrôlée (à faire sur un PC)")
    else:
        code, out = lancer([str(O / "icones_accessoires.py"), "--verifier"])
        if code != 0:
            for l in out.splitlines():
                if l.startswith("[icones]") and "carte(s) d'accessoire" not in l:
                    print(l.strip())
            print("[icones] relancer : python outils/icones_accessoires.py")
            erreurs += 1
    # chargeurs en 3D (retour du propriétaire du 11/11, point 2b) : modèles pris dans les armes, affichages et icônes
    # écrits par outils/accessoires_3d.py ; un gunpack mis à jour demande de les refaire. numpy et Pillow : sans eux, sauté.
    if not (importlib.util.find_spec("numpy") and importlib.util.find_spec("PIL")):
        print("[3d] numpy ou Pillow absent : chargeurs 3D non contrôlés (à faire sur un PC)")
    else:
        code, out = lancer([str(O / "accessoires_3d.py"), "--verifier"])
        if code != 0:
            for l in out.splitlines():
                if l.startswith("[3d]") and "fichier(s)" not in l:
                    print(l.strip())
            print("[3d] relancer : python outils/accessoires_3d.py --installer, puis "
                  "python modules/armes/outils/accessoires_en_main.py")
            erreurs += 1
    # accessoires TaCZ tenus en main (silencieux, bipieds qui sortaient de l'écran, retour du propriétaire du 11/11) : la
    # table du module armes suit les modèles des gunpacks ; numpy et Pillow : sans eux, sauté comme les logos
    if any(p.name == "armes" for p in choisis):
        if not (importlib.util.find_spec("numpy") and importlib.util.find_spec("PIL")):
            print("[en_main] numpy ou Pillow absent : table des accessoires tenus en main non contrôlée (à faire sur un PC)")
        else:
            code, out = lancer([str(chemins.MODS / "armes" / "outils" / "accessoires_en_main.py"), "--verifier"])
            if code != 0:
                for l in out.splitlines():
                    if "pas à jour" in l:
                        print(l.strip())
                print("[en_main] puis refabriquer le module armes (jar des joueurs)")
                erreurs += 1
    # placement de chaque accessoire sur chaque arme (ni flottant, ni traversant, ni invisible) : un gunpack ajouté ou
    # changé peut en déplacer. Calcul avec numpy et Pillow (textures) : sans eux, sauté comme les logos.
    if not (importlib.util.find_spec("numpy") and importlib.util.find_spec("PIL")):
        print("[verif_accessoires] numpy ou Pillow absent : placement des accessoires non contrôlé (à faire sur un PC)")
    else:
        code, out = lancer([str(O / "verif_accessoires.py")])
        if code != 0:
            for l in out.splitlines():
                if l.startswith("[verif_accessoires]") and "problème(s)" not in l:
                    print(l.strip())
            print("[verif_accessoires] détail et images : python outils/verif_accessoires.py --rapport --images")
            erreurs += 1
    # images trouées des blocs (24/12) : un point d'opacité entre 0,1 et 0,5 est dessiné plein et sombre par Embeddium (les carrés
    # noirs derrière les feuilles des arbres). numpy et Pillow : sans eux, sauté comme les logos.
    if not (importlib.util.find_spec("numpy") and importlib.util.find_spec("PIL")):
        print("[trouees] numpy ou Pillow absent : images trouées non contrôlées (à faire sur un PC)")
    else:
        code, out = lancer([str(O / "images_trouees.py"), "--verifier"])
        if code != 0:
            print("\n".join(l for l in out.splitlines() if l.strip()))
            erreurs += 1
    # bunkers cachés (24/12, décision du propriétaire) : ni leur contour dans le masque envoyé aux joueurs, ni leurs toits sur la vue du ciel
    if not (importlib.util.find_spec("numpy") and importlib.util.find_spec("PIL")):
        print("[bunkers_caches] numpy ou Pillow absent : bunkers cachés de la carte M non contrôlés (à faire sur un PC)")
    else:
        code, out = lancer([str(O / "bunkers_caches.py"), "--verifier"])
        if code != 0:
            print("\n".join(l for l in out.splitlines() if l.strip()))
            erreurs += 1
    return erreurs


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    choisis = [chemins.MODS / a for a in args] if args else construire.projets()
    if "--images" in sys.argv:
        # seulement les contrôles d'images (21/11) : ni jars ni secrets nécessaires
        import importlib.util
        if not (importlib.util.find_spec("numpy") and importlib.util.find_spec("PIL")):
            print("[images] numpy ou Pillow absent : rien à contrôler (python -m pip install -r outils/requis_images.txt)")
            sys.exit(1)
        n = controles_images(choisis)
        print("[verifier] contrôles d'images : %d problème(s)" % n)
        sys.exit(1 if n else 0)
    # dépendances cherchées du même côté que le jar contrôlé (un -serveur a besoin des classes serveur des autres mods)
    dossier_mods = {"client": chemins.LIVRAISON / "mods client", "serveur": chemins.LIVRAISON / "mods serveur",
                    "complet": chemins.LIVRAISON / "mods solo"}
    erreurs = 0
    jars_a_voir = []
    for p in choisis:
        js = construire.jars(p)
        absents = [j for j in js.values() if not j.exists()]
        if absents:
            print("[verifier] %s : jar absent, lancer d'abord outils/construire.py" % p.name)
            erreurs += 1
            continue
        jars_a_voir += list(js.values())
        if construire.coupe(p) and "--sans-split" not in sys.argv:
            for cote in ("client", "serveur", "complet"):
                code, out = lancer([str(O / "verif_split.py"), str(js[cote]), "--mods", str(dossier_mods[cote]),
                                    "--projet", str(p)] + options_split(p, cote))
                res = [l for l in out.splitlines() if "ERREUR" in l or "au total" in l]
                print("[verif_split] %-22s %-8s %s" % (p.name, cote, res[-1].strip() if res else out[-300:]))
                for l in res[:-1][:15]:
                    print("      " + l.strip())
                erreurs += code != 0
        cible = js.get("complet") or js.get("seul")
        code, out = lancer([str(O / "check_geckolib_api.py"), str(cible), str(chemins.GECKOLIB)])
        dern = [l for l in out.splitlines() if "absentes" in l]
        if not dern or not dern[-1].startswith("0 absentes"):
            print("[geckolib]    %-22s %s" % (p.name, dern[-1] if dern else out[-300:]))
            for l in [l for l in out.splitlines() if l.startswith("   ")][:15]:
                print("      " + l.strip())
            erreurs += 1
        with zipfile.ZipFile(cible) as z:
            emb = [n for n in z.namelist() if n.startswith("META-INF/jarjar/") and "geckolib" in n.lower()]
        if emb:
            print("[geckolib]    %-22s GeckoLib embarqué : %s" % (p.name, emb))
            erreurs += 1
    if "--rapide" not in sys.argv and jars_a_voir:
        import verif_reobf
        if not verif_reobf.minecraft_disponible():
            print("[verif_reobf] Minecraft en noms SRG absent : contrôle sauté (Gradle réobfusque à chaque fabrication)")
        else:
            code, out = lancer([str(O / "verif_reobf.py"), "--minecraft", "--verifier"] + [str(j) for j in jars_a_voir])
            lignes = out.splitlines()
            for k, l in enumerate(lignes):
                if "suspecte" in l and not l.strip().endswith(": 0 référence(s) suspecte(s)"):
                    print("[verif_reobf] " + l.strip())
                    for x in lignes[k + 1:k + 6]:
                        if x.startswith("   "):
                            print("      " + x.strip())
                    erreurs += 1
            if code != 0 and not any("suspecte" in l for l in lignes):
                print("[verif_reobf] " + out[-500:])
                erreurs += 1
    # mention de propriété HeraliZ (LICENCE-HeraliZ.txt à la racine de chaque jar de nos mods)
    for p in choisis:
        for j in construire.jars(p).values():
            if j.exists():
                with zipfile.ZipFile(j) as z:
                    if "LICENCE-HeraliZ.txt" not in z.namelist():
                        print("[mention]     %s : LICENCE-HeraliZ.txt absent (le copier depuis mods/_gabarit/src/commun/resources)" % j.name)
                        erreurs += 1
    # livraison/ = copie exacte des jars contrôlés ci-dessus (25/10 : une copie faite pendant une fabrication encore en
    # cours avait gardé un jar -serveur pas encore réobfusqué ; les contrôles, faits sur build/libs, ne l'avaient pas vu)
    for p in choisis:
        if p.name in construire.MODULES_DE_COTE:
            continue
        for cote, j in construire.jars(p).items():
            if not j.exists():
                continue
            if p.name in construire.MODULES_A_PART:
                copies = [chemins.LIVRAISON / p.name / j.name] if cote == "serveur" else []
            else:
                copies = [dossier_mods[c] / j.name for c in {"serveur": ["serveur"], "client": ["client"],
                                                             "complet": ["complet"], "seul": ["client", "complet"]}[cote]]
            with zipfile.ZipFile(j) as z:
                ref = {i.filename: i.CRC for i in z.infolist() if not i.filename.endswith(construire.MENTION_NOM)}
            for c in copies:
                if not c.exists():
                    print("[livraison]   %s absent de %s : relancer outils/construire.py --sans-build" % (j.name, c.parent.name))
                    erreurs += 1
                    continue
                with zipfile.ZipFile(c) as z:
                    vu = {i.filename: i.CRC for i in z.infolist() if not i.filename.endswith(construire.MENTION_NOM)}
                if vu != ref:
                    print("[livraison]   %s/%s différent du jar fabriqué : relancer outils/construire.py --sans-build"
                          % (c.parent.name, j.name))
                    erreurs += 1
    # dessins des skins (21/11, docs/SKINS_PROTEGES.md) : copie complète dans les jars -serveur et -complet d'armes
    if any(p.name == "armes" for p in choisis):
        erreurs += controle_dessins()
    # conteneurs allégés (loot) : les données écrites par lod_props.py doivent suivre les modèles, sinon le jeu garde
    # les modèles changés moins allégés (pas d'erreur visible, seulement moins d'images par seconde)
    if any(p.name == "loot" for p in choisis) and shutil.which("javac"):
        code, out = lancer([str(chemins.MODS / "loot" / "outils" / "lod_props.py"), "--controle"])
        if code != 0:
            for l in out.splitlines():
                if l.startswith("[lod]"):
                    print(l.strip())
            erreurs += 1
    # meubles à fouiller (24/12) : leur fichier suit la liste de la carte (outils/ile/donnees) et les meubles du module monde
    if any(p.name in ("loot", "monde") for p in choisis):
        code, out = lancer([str(chemins.MODS / "loot" / "outils" / "meubles_fouillables.py"), "--verifier"])
        if code != 0:
            print("\n".join(l for l in out.splitlines() if l.startswith("[meubles]")) or "[meubles] " + out[-500:])
            erreurs += 1
    # grands objets où l'on entre (24/12 : autocar, remorque, caravane…) : un joueur simulé refait chaque passage annoncé
    if any(p.name == "monde" for p in choisis):
        code, out = lancer([str(chemins.MODS / "monde" / "outils" / "meubles2" / "entrees.py")])
        if code != 0:
            print("\n".join("[passages] " + l for l in out.splitlines() if not l.startswith("ok")) or "[passages] " + out[-500:])
            erreurs += 1
    # corrections de la carte (24/12) : listes de blocs posées en jeu par /carte corrections
    if any(p.name == "monde" for p in choisis):
        code, out = lancer([str(chemins.DEPOT / "outils" / "corrections_carte.py")])
        if code != 0:
            print("\n".join(l for l in out.splitlines() if l.startswith("[corrections]")))
            erreurs += 1
    # tenues vues de loin : les faces écrites par tenues_loin.py doivent suivre les modèles et les images des tenues, sinon
    # les joueurs au-delà de 24 blocs gardent l'ancienne allure
    if any(p.name == "equipement" for p in choisis):
        code, out = lancer([str(chemins.MODS / "equipement" / "outils" / "tenues_loin.py"), "--verifier"])
        if code != 0:
            for l in out.splitlines():
                if l.startswith("[tenues_loin]"):
                    print(l.strip())
            erreurs += 1
    # structures du ClashWar : aucun bloc de meuble absent de notre jar cfm (sinon posé en air et un avertissement
    # « bloc(s) inconnu(s) » à chaque démarrage du serveur)
    if any(p.name == "clashwar" for p in choisis):
        code, out = lancer([str(chemins.MODS / "clashwar" / "outils" / "nettoyer_structures.py"), "--verifier"])
        if code != 0:
            for l in out.splitlines():
                if l.startswith("[structures]") and ("nettoyer" in l or "ERREUR" in l):
                    print(l.strip())
            erreurs += 1
    # grande texture des blocs (audit du 19/11) : toutes les images textures/block et textures/item de tous les mods et
    # packs y sont rangées ; au-delà de 8192 x 8192, Minecraft passe à 16384 x 8192 (mémoire graphique doublée, saccades
    # sur les petites cartes graphiques). Une nouvelle texture de bloc ou d'objet en 512 ou 1024 peut suffire à la faire
    # déborder : python outils/atlas_blocs.py montre les plus grosses.
    code, out = lancer([str(O / "atlas_blocs.py"), "--verifier"])
    for l in out.splitlines():
        if l.startswith("[atlas]") and (code != 0 or "attention" in l):
            print(l.strip())
    erreurs += code != 0
    # copies allégées de cfm et geckolib222 (24/12) : rien de ce qui n'est pas livré n'est cité, posé dans nos structures, montré par le
    # menu créatif ni lu par un modèle ; à refaire si un de ces jars change
    code, out = lancer([str(O / "jars_inutiles.py"), "--verifier"])
    if code != 0:
        for l in out.splitlines():
            if l.startswith("[jars]"):
                print(l.strip())
        erreurs += 1
    # sons longs de MAtmos lus en continu (audit du 19/11) : notre sounds.json reprend ses événements, à refaire si son
    # jar change
    code, out = lancer([str(O / "sons_matmos.py"), "--verifier"])
    if code != 0:
        for l in out.splitlines():
            if l.startswith("[matmos]"):
                print(l.strip())
        erreurs += 1
    # caisses : aucun objet de Minecraft ni objet disparu, rareté annoncée = rareté de l'objet (outils/caisses.py)
    code, out = lancer([str(O / "caisses.py"), "--verifier"])
    if code != 0:
        for l in out.splitlines():
            if l.startswith("[caisses]"):
                print(l.strip())
        erreurs += 1
    # économie (audit du 19/11 : ces contrôles ne tournaient pas sur GitHub ; une règle de Mila trop généreuse ou un
    # recyclage.json pas à jour partait sur le Ptero sans alerte) : revente et recyclage des articles des marchands sous
    # 50 % de leur prix, bêta comprise ; recycleur à jour, armes et accessoires un peu sous le prix de Mila ; boucles
    # d'argent de l'économie de la bêta
    for outil, option, quoi, relancer in (
            ("marchands.py", "--controle", "un article des marchands se revend ou se recycle à plus de 50 % de son prix, "
             "ou un échange fait une chaîne", "corriger outils/marchands.py, puis python outils/marchands.py"),
            ("recyclage.py", "--verifier", "recyclage.json n'est pas à jour, ou des armes ou accessoires sortent de la "
             "règle du 19/11 (un peu sous le prix de Mila)",
             "corriger outils/recyclage.py, puis python outils/recyclage.py"),
            ("loot_beta.py", "--economie", "une boucle d'argent avec l'économie de la bêta",
             "voir python outils/loot_beta.py --economie")):
        code, out = lancer([str(O / outil), option])
        if code != 0:
            mots = ("ERREUR", "PAS à jour", "Refusé", "refusé", "Traceback", "Error")
            vues = [l.strip() for l in out.splitlines() if any(m in l for m in mots)]
            for l in vues[:15]:
                print("      " + l)
            if len(vues) > 15:
                print("      ... et %d autre(s) : python outils/%s %s" % (len(vues) - 15, outil, option))
            print("[economie]    %s %s : ÉCHEC, %s ; %s" % (outil, option, quoi, relancer))
            erreurs += 1
    # rareté de chaque arme, accessoire, munition, pièce d'armure et composant (retour du propriétaire du 14/11 : leur
    # infobulle la montre toujours, Commun compris) : un gunpack, une pièce ou un composant ajouté sans relancer l'outil
    # qui écrit sa rareté n'en aurait aucune
    code, out = lancer([str(O / "raretes_objets.py"), "--verifier"])
    if code != 0:
        for l in out.splitlines():
            if l.startswith(("[raretes] SANS", "[raretes] relancer", "[raretes] NOM")):
                print(l.strip())
        erreurs += 1
    # portée du son de chaque silencieux des gunpacks (un gunpack ajouté peut en apporter un nouveau)
    code, out = lancer([str(O / "silencieux.py"), "--verifier"])
    if code != 0:
        for l in out.splitlines():
            if "silencieux sans portée" in l or "pas à jour" in l or "introuvable" in l:
                print(l.strip())
        erreurs += 1
    # accessoires à plat : un gunpack ajouté ou changé demande de refaire les listes communes (outils/accessoires.py)
    code, out = lancer([str(O / "accessoires.py"), "--verifier"])
    if code != 0:
        for l in out.splitlines():
            if l.startswith("[accessoires]") and "problème(s)" not in l:
                print(l.strip())
        print("[accessoires] relancer : python outils/accessoires.py")
        erreurs += 1
    # versions allégées des armes vues chez les autres joueurs (décision du 20/11, outils/lod_armes.py) : une arme ajoutée
    # ou un modèle changé dans un gunpack sans relancer l'outil gardait le modèle complet, ou la version allégée d'un ancien
    # modèle (os déplacés chez les autres joueurs), sans aucune alerte. Sans dépendance : tourne aussi sur GitHub.
    code, out = lancer([str(O / "lod_armes.py"), "--verifier"])
    if code != 0:
        vues = [l.strip() for l in out.splitlines() if l.startswith("[lod]") and "problème(s)" not in l]
        for l in vues[:15]:
            print("[lod_armes] " + l[len("[lod]"):].strip())
        if len(vues) > 15:
            print("[lod_armes] ... et %d autre(s) : python outils/lod_armes.py --verifier" % (len(vues) - 15))
        if not vues:
            print("[lod_armes] " + out[-500:])
        erreurs += 1
    erreurs += controles_images(choisis)
    # polices partagées (audit du 02/11, point 37) : un module qui recopie DM Sans (ancien kit, nouvelle police) la
    # renverrait dans le jar des joueurs autant de fois
    code, out = lancer([str(O / "polices_partagees.py"), "--verifier"])
    if code != 0:
        for l in out.splitlines():
            if "PROBLÈME" in l:
                print(l.strip())
        print("[polices] relancer : python outils/polices_partagees.py")
        erreurs += 1
    # listes envoyées par différences (21/11) : une copie de Synchro changée sans les autres, ou une liste qui pourrait rester
    # fausse chez un joueur, ou un joueur caché envoyé hors du staff, est refusée ici (essai hors du jeu, javac présent)
    code, out = lancer([str(O / "verif_synchro.py")])
    for l in out.splitlines():
        if "ERREUR" in l or "absent" in l or "erreur(s)" in l or "      " in l[:6]:
            print(l.rstrip())
    if code != 0:
        print("[synchro] détail : python outils/verif_synchro.py")
        erreurs += 1
    # AuthMe du serveur en jeu : aucun pseudo sans mot de passe (19/11 : les bots du banc y étaient, HzBot001 à HzBot200)
    libres = pseudos_sans_mot_de_passe()
    if libres:
        print("[authme]      serveur/plugins/AuthMe/config.yml : UnrestrictedName n'est pas vide (%d pseudo(s) qui entrent "
              "sans mot de passe, dont %s) : remettre « UnrestrictedName: [] »" % (len(libres), ", ".join(libres[:3])))
        erreurs += 1
    # mémoire des comptes d'AuthMe (23/12) : allumée, une inscription sur dix restait sans connexion, puis le joueur était expulsé
    f = D / "serveur" / "plugins" / "AuthMe" / "config.yml"
    if f.exists() and re.search(r"(?m)^\s*caching:\s*true\s*$", f.read_text(encoding="utf-8", errors="replace")):
        print("[authme]      serveur/plugins/AuthMe/config.yml : remettre « caching: false » (inscriptions sans connexion)")
        erreurs += 1
    # trois langues : paramètres (%s...) et codes couleur identiques, sinon le joueur voit un texte cassé
    code, out = lancer([str(O / "verifier_langues.py")] + [p.name for p in choisis])
    for l in out.splitlines():
        if "ERREUR" in l or l.startswith("[langues] ") and "erreur(s)" in l:
            print(l.strip())
    erreurs += code != 0
    pat = noms_interdits()
    if pat:
        for p in choisis:
            for f in (p / "src").rglob("*"):
                if f.is_file() and f.suffix in (".java", ".json", ".toml", ".properties", ".txt", ".md", ".mcmeta"):
                    if pat.search(f.read_text(encoding="utf-8", errors="replace")):
                        print("[noms perso]  %s" % f.relative_to(D))
                        erreurs += 1
            # fichiers du projet hors sources (README, docs, scripts du launcher, fabrication)
            for f in p.rglob("*"):
                rel = f.relative_to(p)
                if (f.is_file() and rel.parts[0] not in ("src", "build", "run", ".gradle", "out", "libs", "gradle")
                        and f.suffix in (".md", ".txt", ".js", ".json", ".gradle", ".properties", ".toml", "")):
                    if pat.search(f.read_text(encoding="utf-8", errors="replace")):
                        print("[noms perso]  %s" % f.relative_to(D))
                        erreurs += 1
        for j in jars_a_voir:
            with zipfile.ZipFile(j) as z:
                for n in z.namelist():
                    if not n.endswith((".png", ".ogg", "/")) and pat.search(z.read(n).decode("latin-1")):
                        print("[noms perso]  %s : %s" % (j.name, n))
                        erreurs += 1
                        break
    print("[verifier] %d problème(s)" % erreurs)
    sys.exit(1 if erreurs else 0)


if __name__ == "__main__":
    main()
