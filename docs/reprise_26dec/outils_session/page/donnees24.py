"""Ajoute à donnees_v1.js les nouvelles listes (FPS, SKINS, CIEL, PROPS) et refait CHOIX, OK et NON -> donnees.js"""
from pathlib import Path
P = Path("@ATELIER@/page2"); t = (P / "donnees_v1.js").read_text()
def bloc(nom, texte):
    global t
    i = t.index("const %s=[" % nom); j = t.index("];\n", i) + 3; t = t[:i] + texte.strip() + "\n" + t[j:]
bloc("CHOIX", """const CHOIX=[
 ['FPS : armes, skins, autocollants et conteneurs','Conseil : oui','Rien ne change à l’image pour les armes et les conteneurs. En cas de souci avec une arme, un réglage du serveur remet l’ancien affichage tout de suite.'],
 ['Forêt : vraies feuilles et vraies branches','Conseil : oui','Zéro lag, comme demandé : au même endroit, dans la même partie, les nouveaux arbres sont 2 à 12 % plus rapides. Pour comparer sur votre PC : /arbres anciens, puis /arbres nouveaux.'],
 ['10 armures complètes au lieu de 23','Vous avez choisi','Deux par rareté : Citadin et Ranger, Gardien et Cobra, Vipère et Sibérie, Bélier et Blizzard, Ours et Mastodonte. Huit pièces chacune. La Mastodonte devient légendaire et se trouve dans les coffres. Même protection pour une tenue complète, même chance de trouver chaque rareté.'],
 ['Grand tri des fichiers inutiles','Conseil : oui','Tout ce que personne ne peut voir, avoir ni entendre s’en va : 12 lames sans skin, les 13 armures retirées, 46 sacs, 1 297 meubles et 613 vieux objets jamais posés, 1 188 fichiers d’armes. Compté ce matin sur tous vos mondes : rien de posé ne disparaît.'],
 ['Pioche, hache, hache-pioche et rochers','Conseil : oui','Outils plus grands à l’écran, tenus à deux mains, avec de vrais gestes. Les gisements deviennent de vrais rochers. Même vitesse de récolte.'],
 ['Personnages et écran de création','Conseil : oui','Un personnage déjà créé garde tous ses choix. Un tiers de faces en moins par joueur.'],
 ['Barres de vie et de nourriture','Vous avez choisi : craie','Déjà prêtes, dans le style que vous avez gardé.'],
 ['Nouveaux skins d’armes','À vous de dire','Les 64 skins sont refaits, sans aucun morceau en 3D. Si vous en refusez un, il garde son dessin d’aujourd’hui. S’ils ne sont pas validés à temps, le serveur ouvre sans eux et ils arrivent plus tard.'],
 ['Ciel et lumière','Conseil : oui','La nuit reste comme aujourd’hui.'],
 ['Villes, dedans et dehors','Conseil : oui','Rues, façades, toits, intérieurs, bases militaires et usines.'],
 ['Props refaits','Conseil : oui','Recycleurs, C4, petites boîtes, caisse de largage, lampes, lanternes, fûts, jarres, lits, gravats, grillages. Sur la carte, ces props passent de 3,2 à 1,2 million de faces.'],
 ['Vision nocturne','Conseil : oui','Une vue par casque au lieu du même vert pour les quatre. Même clarté qu’aujourd’hui.'],
 ['Matières des murs et objets de base','Conseil : oui','Cinq matières refaites à partir de vraies photos, coffres, armoire et cœur de clan. Mêmes tailles, mêmes couleurs de rareté.'],
 ['Pièces et règles de Rust','Conseil : oui, avant la remise à zéro','Une pièce garde les PV du jour où elle est posée. Et une fois ces pièces posées par des joueurs, on ne pourra plus revenir à une version d’avant sans les perdre.'],
 ['Écrans','Conseil : oui','La fouille d’un corps quitte le gris de Minecraft. Les écrans gardent leurs fonctions.'],
 ['Kukri et Katana','À vous de dire','Les vidéos sont plus bas. Mêmes dégâts et même portée que le Bourreau. Elles sont prêtes, mais dans aucune caisse : seul le staff peut se les donner, pour les essayer.'],
 ['Pour plus tard : trois règles de Rust','Conseil : une ou deux semaines après l’ouverture','Construire 15 pièces avant l’armoire, casser les brindilles à la main tant qu’il n’y a pas d’armoire, et un entretien plus cher pour les très grandes bases.'],
];""")
t = """const OUVRIR=[
 ['Vous dites oui','Je mets en ligne : environ 30 minutes, avec un redémarrage. Je relis ensuite les journaux du serveur.'],
 ['20 minutes d’essai, avec un compte neuf et sans droits','Arriver au spawn, créer un clan, poser l’armoire et quelques pièces, tirer, ouvrir un conteneur, mourir une fois, revenir.'],
 ['La caisse de Noël','Elle n’est posée nulle part : sans elle, les clés de Noël ne servent à rien. Tapez /heraliz givecrate votre_pseudo noel, puis posez-la au spawn.'],
 ['Le Bâtisseur','S’il n’a pas d’apparence, mettez-vous devant lui et tapez /pnj apparence batisseur moi : il prend la vôtre.'],
 ['Un vote sur chaque site de vote','Les hérals et les PB doivent arriver en jeu.'],
 ['Une sauvegarde sur le panneau de l’hébergeur','Juste avant la remise à zéro.'],
 ['La remise à zéro','/wipe reouverture, puis les deux codes affichés. Les PB, les grades, les clés de vote et les clés achetées sont gardés. Les Fondateurs et Admins gardent leurs affaires, mais tous les clans et toutes les bases partent.'],
 ['L’ouverture','/whitelist off. Après ça, je ne touche plus à rien sans votre accord.'],
];
const FPS=[
 ['À télécharger, par joueur','Environ 440 Mo','Environ 380 Mo'],
 ['Mémoire du jeu, calculée','Celle d’aujourd’hui','Environ 200 Mo de moins'],
 ['Mémoire de la carte graphique, calculée','Celle d’aujourd’hui','Environ 65 Mo de moins'],
 ['Grande image qui contient tous les blocs','Remplie à 92 %','Remplie à 60 %'],
 ['Conteneurs de loot, vus de loin','Dessinés en entier à toute distance','Trois fois plus légers à plus de 40 blocs'],
 ['Arbres de la carte, même endroit et même partie','Cubes de feuilles','2 à 12 % plus rapides'],
 ['Toutes les nouvelles images, à 11 endroits de la carte','Images d’aujourd’hui','7 % plus rapides en moyenne'],
 ['Grande ville, sans carte graphique','9 images par seconde','14 images par seconde'],
 ['En marchant en ville, sans carte graphique','8 images par seconde','14 images par seconde'],
 ['RPK avec gros chargeur en main, calcul par image','6,9 ms','0,9 ms'],
 ['12 armes à l’écran, calcul par image','1,9 ms','0,6 ms'],
 ['10 joueurs armés à l’écran, calcul par image','2,1 ms, et plus le PC est rapide, plus ça monte','0,1 ms, quel que soit le PC'],
 ['Visée à la lunette, calcul par image','2,9 ms','1 ms'],
 ['Arme avec 5 autocollants, en tir continu, calcul par image','4,6 ms','0,9 ms'],
 ['Skin Phénix, calcul par image','3,9 ms avec ses flammes en 3D','1,2 ms'],
 ['Skin d’arme, petite carte graphique','5 ms par image en moyenne, jusqu’à 17','1 ms en moyenne, 2 au plus'],
 ['Lampe suspendue (1 695 sur la carte)','590 faces','68 faces'],
 ['Épicéa à abattre','1 936 faces','377 faces'],
 ['Armure complète, vue à plus de 24 blocs','533 faces en moyenne','181 faces en moyenne'],
];
const SKINS=[
 ['Mythiques','=sk_av_mythique','Les ailes, chaînes et flammes en 3D disparaissent : le dessin est dans la matière.'],
 ['Légendaires','=sk_av_legendaire','Avant et après, de côté puis en main.'],
 ['Épiques','=sk_av_epique','Avant et après, de côté puis en main.'],
 ['Rares','=sk_av_rare','Avant et après, de côté puis en main.'],
 ['Peu communs','=sk_av_peu_commun','Avant et après, de côté puis en main.'],
 ['Communs','=sk_av_commun','Ce n’étaient que des couleurs unies.'],
 ['Sur les sacs à dos','=sk_sacs','Chaque skin est recentré au milieu du dos.'],
];
const CIEL=[
 ['Plage, midi','ciel_plage_vrai','Vraies photos du jeu. Un ciel profond en haut, clair à l’horizon.'],
 ['Ville, midi','ciel_ville_vrai','Vraies photos du jeu. Les murs passent du gris au blanc chaud.'],
 ['Rivière, couchant','ciel_riviere_couchant','Les nuages prennent la couleur du soleil.'],
 ['Ville, le soir','ciel_ville_soir','Lumière dorée sur les murs.'],
 ['Rivière, pluie','ciel_riviere_pluie','Un vrai ciel couvert à la place du gris uni.'],
];
const NATURE=[
 ['Dans la forêt','feuilles_vrai_dedans','Des feuilles découpées qu’on voit au travers, de vraies branches, des troncs continus.'],
 ['Sous les arbres','feuilles_vrai_cimes','Le ciel passe entre les feuilles. Avant : des cubes pleins, des portillons et des tranches de pierre.'],
 ['En lisière','feuilles_vrai_lisiere','La silhouette des arbres n’est plus carrée.'],
 ['Dans la neige','feuilles_vrai_neige','La neige tient sur les branches.'],
 ['Pente','feuilles_vrai_pente','Bords d’herbe et terre plus nets, touffes variées.'],
 ['Rivière','feuilles_vrai_riviere','Les mêmes arbres au bord de l’eau.'],
 ['Buissons','feuilles_buissons','Image calculée. De vraies tiges à la place d’un cube.'],
 ['Zone morte','branches_vrai_morte','Des arbres morts avec de vraies branches.'],
 ['Arche de pierre','vegetation_rocher','Image calculée. Pierre plus chaude, avec ses couches.'],
 ['Sous la pluie','=nature_vrai_pluie','La pluie est plus fine et plus claire.'],
];
const PERSO=[
 ['Visages','perso_visages','Mêmes traits et mêmes choix. De vrais regards, de vraies barbes.'],
 ['Tenues','perso_tenues','Mêmes vêtements, deux fois plus fins : plis, coutures, lacets, mains.'],
 ['Coiffures','perso_coiffures','Mêmes coupes, dessinées mèche par mèche.'],
 ['Écran de création, le corps','perso_createur_corps','Un vrai décor à la place du terrain vide. Personnage plus grand, textes plus gros.'],
 ['Écran de création, le visage','perso_createur_visage','On choisit sur des images, avec son teint et ses couleurs. Plus rien à faire défiler.'],
 ['Écran de création, les hauts','perso_createur_haut','Flèche de retour en arrière, et « Tout au hasard » donne une tenue assortie.'],
 ['Dans le vrai jeu','=vrai_persos_a','Quatre personnages vus de près.'],
 ['Dans le vrai jeu, suite','=vrai_persos_b','Quatre autres.'],
 ['Arme en main','=vrai_persos_arme','Les bras et les mains suivent l’arme.'],
];
const VILLES=[
 ['Grande ville, les immeubles','vrai_gv270','Les carrés noirs des façades deviennent de la brique à nu.'],
 ['Ville voisine, la cour','vrai_vv90','L’enduit rouge s’écaille sur la brique.'],
 ['Grande ville, le trottoir','vrai_gv180','Vieille pierre au lieu de blocs noirs, pavés au sol.'],
 ['Ville voisine, l’allée','vrai_vv180','Un vrai mur de pierre usée.'],
 ['Un étage abandonné','=vrai_bureau','Papier peint passé et brique sous l’enduit tombé.'],
 ['Un réfectoire','=vrai_refectoire','Carrelage et murs à nu à la place des blocs noirs.'],
 ['Une salle d’eau','=vrai_salle','Lavabo et toilettes visibles, murs clairs.'],
 ['Base Radio','=vrai_radio','Béton coulé, tôles et bitume.'],
 ['Valmont','=vrai_valmont','Toits d’ardoise et de tuile.'],
 ['Grande ville, le soir','=vrai_soir','La même place au coucher du soleil.'],
];
const OUTILS=[
 ['La pioche en vidéo','>outil_pioche_geste','Prise à deux mains, repos, marche, course, deux coups qui alternent, coup dans le vide, inspection, puis au ralenti.'],
 ['La hache en vidéo','>outil_hache_geste','Un coup de chaque côté, comme un vrai bûcheron.'],
 ['Plus gros à l’écran','=outil_taille','À gauche aujourd’hui, à droite la nouvelle taille.'],
 ['Rochers à miner','=gisements','À gauche aujourd’hui, à droite les nouveaux : pierre, métal et métal rare. Le même rocher se casse un peu plus à chaque coup. 21 à 45 % de faces en moins.'],
 ['La hache-pioche en vidéo','>outil_hache_pioche_geste','La lame sur l’arbre, puis le pic sur le rocher.'],
 ['Vue par les autres','=outil_vrai_autres','Les deux mains tiennent vraiment le manche.'],
 ['Un arbre qu’on abat, vraie photo du jeu','=arbre_entaille','L’entaille s’ouvre à chaque coup. L’épicéa a cinq fois moins de faces qu’aujourd’hui.'],
 ['Il tombe, vraie photo du jeu','=arbre_tombe','Même chute, même récolte.'],
 ['Pioche, vraie photo du jeu','=outil_vrai_pioche','À sa nouvelle taille, devant un gisement de pierre.'],
 ['Hache, vraie photo du jeu','=outil_vrai_hache','Au moment où elle entre dans le tronc.'],
 ['Hache','=outil_hache','Même hache : manche en hickory, ruban noir, tête forgée. 22 % de faces en moins.'],
 ['Pioche','=outil_pioche','Même pioche : manche en frêne, tissu kaki. 28 % de faces en moins.'],
];
const ARMURES=[
 ['Dans le vrai jeu','=les_dix_vrai_jeu','Les 10 armures complètes : de face, de dos, et arme en main.'],
 ['Leurs 8 pièces','=les_dix','Casque, cagoule ou foulard, veste, gilet, gants, pantalon, genouillères et bottes. Un point doré marque les 11 pièces qui manquaient.'],
];
const MELEE=[
 ['Dans le vrai jeu','=lames_vrai_jeu','En main, à l’inspection, et avec un skin.'],
 ['Kukri','>kukri','Tirage, deux coups, coup lourd, inspection, puis avec le skin Fade.'],
 ['Katana','>katana','Même chose, avec le skin Damascus.'],
];
const NUIT=[
 ['Chevêche','=nv_cheveche','Un seul tube, ancienne génération. L’autre œil voit la nuit normale.'],
 ['Hulotte','=nv_ville_hulotte','Deux tubes, vert classique.'],
 ['Effraie','=nv_effraie','Deux tubes récents, plus large et plus propre.'],
 ['Grand-duc','=nv_ville_grand_duc','Quatre tubes, vue panoramique en blanc.'],
];
const PROPS=[
 ['Impacts de balle','impacts_mur_droit','De vrais trous dans la pierre au lieu de carrés noirs.'],
 ['Impacts sur un mur penché','impacts_mur_biais','Dans la tôle, à plat sur le mur, même penché.'],
 ['Recycleur de la carte','m_recycleur_carte','857 faces avant, 286 après.'],
 ['Nourriture, soins et munitions','m_boites_3','De vraies boîtes, reconnaissables de loin : croix blanche pour les soins, bande jaune pour les munitions.'],
 ['C4 en main','m_main_c4','Même taille, même compte à rebours.'],
 ['Charge explosive et C4 posés','m_pose_explosive_charge','La toile, les boîtes et les fils sont refaits.'],
 ['Lampe suspendue','p_lampe_pres','Même lampe verte, l’ampoule éclaire vraiment l’abat-jour.'],
 ['Gravats','p_gravats_pres','Des morceaux de murs et de briques au lieu de blocs gris.'],
 ['Grillage','p_grillage_pres','Vraie maille et barbelé, on voit mieux au travers.'],
 ['Garde-corps','p_garde_corps_pres','Même métal sombre et rouillé, en tubes ronds.'],
 ['Caisse de largage','p2_caisse_fermee','Même kaki, mêmes sangles jaunes. Deux fois moins de faces.'],
 ['Caisse de largage ouverte','p2_caisse_ouverte','Les panneaux tombent comme avant, l’intérieur est en métal.'],
 ['Lanternes, la nuit','p2_lanternes_nuit','134 faces avant, 26 après. La flamme éclaire vraiment le verre.'],
 ['Fûts radioactifs','p2_futs','110 faces avant, 17 après.'],
 ['Jarres','p2_jarres','169 faces avant, 44 après.'],
 ['Lustre','p2_lustre','604 faces avant, 72 après.'],
 ['Arcades','p2_arcades','De vrais arcs ronds à la place des marches.'],
 ['Conteneurs maritimes','p3_conteneurs','Même tôle et mêmes couleurs, sans coutures entre les blocs.'],
 ['Sanitaires et échelles','p3_echelles_sanitaires','Vraies formes de lavabo et de toilettes. Échelle givrée : 100 faces avant, 15 après.'],
 ['Générateur, lit de camp, caisse','p3_mobilier_2','Générateur : 66 faces avant, 10 après.'],
 ['Balustrade, caisse, lampadaire tombé','p3_lampadaire_tombe_caisse','Mêmes places, même gêne au passage.'],
];
""" + t
def ajouter(nom, lignes):
    global t
    a = "const %s=[\n" % nom; assert t.count(a) == 1
    t = t.replace(a, a + "".join(" '%s',\n" % l for l in lignes))
def ligne(titre, neuve=None):
    """Remplace (ou enlève) la ligne d'une liste reconnue à son titre."""
    global t
    i = t.index("\n ['%s'," % titre); j = t.index("\n", i + 1); t = t[:i] + ("\n" + neuve if neuve else "") + t[j:]
ligne("Création du personnage")
ligne("Vie et faim", " ['Vie et faim','=barre_craie','Le style craie que vous avez choisi, dans quatre situations : tout va bien, blessé, très faible, affamé.'],")
i = t.index("const ECRANS=[\n") + len("const ECRANS=[\n")
t = t[:i] + " ['Coffre T7 et caisse de largage','ecran_t7','Vraies photos du jeu. Mêmes « ? » rouges et même suspense, dans le style des autres coffres.'],\n" + t[i:]
ajouter("OK", ["Mise à jour répétée en entier : la version en ligne a démarré puis s’est arrêtée, et la nouvelle a démarré deux fois sur le même monde. Aucune erreur nouvelle.",
               "Un vrai danger pour la carte, trouvé et corrigé : dans Minecraft 1.20.1, un morceau de carte redemandé pendant son enregistrement pouvait devenir illisible, donc laisser un trou. Sur 2 000 essais avec le code du serveur : 715 morceaux abîmés sans la correction, 0 avec. En jeu c’est rare, mais un trou ne se rattrape pas. Votre carte en ligne a été lue en entier cette nuit : rien n’est abîmé.",
               "Relecture finale de tout le code changé, par quatre relecteurs neufs : aucun défaut bloquant, six petits défauts trouvés et corrigés.",
               "Après le grand tri, les 186 armes et couteaux ont été photographiés un par un dans le vrai jeu, et les 880 sortes de blocs posées sur vos mondes aussi : rien ne manque.",
               "Anciens et nouveaux arbres mesurés en alternance dans la même partie, à quatre endroits, neige comprise, quatre fois chacun : les nouveaux gagnent à chaque fois.",
               "La protection d’une armure complète et la chance de trouver chaque rareté ne changent pas, dans les sept niveaux de coffres.",
               "Les 188 armes se dessinent exactement comme avant : 2 632 cas comparés, aucune différence.",
               "Les nouveaux skins, les props, les impacts de balle, le ciel, les feuilles, le créateur de personnage et les outils ont été photographiés dans le vrai jeu, sans aucune erreur."])
ajouter("NON", [
                "Aucun humain n’a encore joué avec les nouveaux skins, les armes allégées, les nouvelles feuilles ni les nouveaux outils."])
(P / "donnees.js").write_text(t)
f = (P / "faire.py").read_text(); f = f.replace("(P/'modele.html')", "(P/'modele24.html')"); f = f.replace("m=m.replace('__BIAIS__'", "m=m.replace('__NOTEFPS__','Images par seconde relevées dans le vrai jeu, sur une machine de test sans carte graphique : les chiffres y sont bas, c’est l’écart qui compte. Le gain sera plus petit sur un bon PC. Le coût des skins est calculé pour une petite carte Intel.'); m=m.replace('__BIAIS__'"); (P / "faire.py").write_text(f)
