"""Liste des nouveaux props : identifiant heraliz_decors:<nom>, encombrement (largeur, hauteur, profondeur) en blocs, qui le fait, vague."""
import json
from pathlib import Path
L = {}
def p(qui, vague, texte):
    for l in texte.strip().split("\n"):
        nom, dim, desc = [x.strip() for x in l.split("|")]
        a, b, c = map(int, dim.split("x"))
        L["heraliz_decors:" + nom] = {"taille": [a, b, c], "note": desc, "qui": qui, "vague": vague, "lum": 13 if "allum" in desc else 0,
                                     "p": {"facing": ["north", "east", "south", "west"], **({"case": [str(i) for i in range(a * b * c)]} if a * b * c > 1 else {})}}
p("interieur", 1, """
cuisine_meuble_bas|1x1x1|plan de travail, deux portes
cuisine_evier|1x1x1|évier et robinet dans le plan de travail
cuisine_plaques|1x1x1|cuisinière : four et plaques
cuisine_meuble_haut|1x1x1|placard mural (en haut de la case)
cuisine_hotte|1x1x1|hotte
cuisine_meuble_casse|1x1x1|porte arrachée, tiroir sorti
refrigerateur|1x2x1|grand frigo fermé
refrigerateur_ouvert|1x2x1|porte ouverte, vide et sale
table_cuisine|2x1x1|table en bois
chaise_bois|1x1x1|chaise
chaise_bois_renversee|1x1x1|la même, couchée
canape_use|2x1x1|canapé deux places
fauteuil_use|1x1x1|fauteuil
table_basse|2x1x1|table basse, magazines
meuble_tele|2x1x1|meuble bas et télé
bibliotheque|1x2x1|livres
bibliotheque_renversee|1x1x2|tombée en avant, livres au sol
lit_simple|1x1x2|lit fait
lit_double|2x1x2|lit fait
lit_defait|2x1x2|draps en boule
table_chevet|1x1x1|chevet avec lampe
armoire_chambre|2x2x1|armoire à deux portes
armoire_renversee|2x1x2|armoire tombée
baignoire|2x1x1|baignoire
douche|1x2x1|bac, paroi, pommeau
lavabo_colonne|1x1x1|lavabo sur colonne
miroir_mural|1x1x1|miroir au-dessus du lavabo
toilettes|1x1x1|cuvette et réservoir
machine_a_laver|1x1x1|lave-linge
porte_serviettes|1x1x1|mural
bureau_travail|2x1x1|bureau, ordinateur, papiers
bureau_metal|2x1x1|bureau vide en métal
bureau_renverse|2x1x1|bureau basculé, écran au sol
chaise_bureau|1x1x1|chaise à roulettes
chaise_bureau_renversee|1x1x1|couchée
classeur_metal|1x2x1|quatre tiroirs
classeur_ouvert|1x2x1|tiroirs sortis, dossiers
classeur_tombe|1x1x2|couché, papiers
etagere_archives|2x2x1|étagère métal pleine de cartons d'archives
etagere_archives_vide|2x2x1|presque vide
etagere_archives_penchee|2x2x1|à moitié tombée, appuyée à droite
etagere_archives_tombee|2x1x2|au sol, cartons éventrés
cartons_archives|1x1x1|pile de cartons
cartons_eventres|1x1x1|cartons ouverts, papiers
papiers_au_sol|1x1x1|feuilles à plat
baie_serveurs|1x2x1|baie avec voyants allumés
baie_serveurs_eteinte|1x2x1|baie morte, poussière
baie_serveurs_ouverte|1x2x1|porte ouverte, câbles
baie_serveurs_tombee|1x1x2|couchée
cables_au_sol|1x1x1|câbles à plat
chemin_cables|1x1x1|goulotte sous le plafond
faux_plafond|1x1x1|dalle blanche fine en haut de la case
faux_plafond_casse|1x1x1|dalle cassée, trou, fils
dalle_plafond_tombee|1x1x1|dalle au sol, de travers
neon_plafonnier|1x1x1|réglette sous le plafond, allumée
neon_plafonnier_eteint|1x1x1|la même, éteinte
neon_decroche|1x1x1|pend d'un côté, éteint
""")
p("interieur", 2, """
refrigerateur_tombe|1x1x2|couché
table_renversee|2x1x1|table sur le côté
tabouret_bar|1x1x1|tabouret haut
lit_enfant|1x1x2|lit coloré
lit_superpose_bois|1x2x2|deux couchettes
bureau_chambre|2x1x1|petit bureau, lampe
lampadaire_salon|1x2x1|lampe sur pied allumée
cadre_mural|1x1x1|photo de famille
horloge_murale|1x1x1|horloge arrêtée
rideau_gauche|1x2x1|rideau tiré à gauche
rideau_droit|1x2x1|rideau tiré à droite
store_venitien|1x1x1|store tordu
tapis_salon|2x1x3|tapis à plat
plante_pot|1x1x1|plante verte
plante_morte|1x1x1|plante sèche
plante_renversee|1x1x1|pot cassé, terre
tableau_blanc|2x1x1|mural
tableau_liege|1x1x1|mural, papiers épinglés
ecran_mural|2x1x1|grand écran éteint
ecran_mural_casse|2x1x1|fendu
photocopieur|1x1x1|photocopieur
fontaine_eau|1x2x1|bonbonne
poubelle_bureau|1x1x1|petite, papiers
comptoir_accueil|1x1x1|comptoir d'accueil
gaine_tombee|1x1x2|gaine d'aération décrochée
lit_hopital|1x1x2|lit à barrières
lit_hopital_renverse|1x1x2|basculé
pied_perfusion|1x2x1|pied et poche
paravent_hopital|2x2x1|rideau sur cadre
moniteur_medical|1x2x1|chariot et écran
lampe_operation|1x1x1|scialytique au plafond
paillasse_labo|2x1x1|paillasse, verrerie
paillasse_labo_cassee|2x1x1|verrerie brisée
armoire_pharmacie|1x2x1|vitrée, flacons
fauteuil_roulant|1x1x1|fauteuil roulant
fauteuil_roulant_renverse|1x1x1|couché
rayon_magasin|1x2x1|rayon garni
rayon_magasin_vide|1x2x1|rayon vide
rayon_magasin_tombe|1x1x2|rayon couché
caisse_supermarche|2x1x1|tapis et caisse
vitrine_refrigeree|2x2x1|armoire froide, vide
chariot_courses|1x1x1|chariot
portant_vetements|2x2x1|cintres
mannequin|1x2x1|mannequin de vitrine
pupitre_ecole|1x1x1|table d'élève
chaise_ecole|1x1x1|chaise d'élève
casiers_ecole|1x2x1|casiers fermés
casiers_ecole_ouverts|1x2x1|portes ouvertes
banc_eglise|2x1x1|banc
bougeoir|1x2x1|bougies
""")
p("exterieur", 1, """
palmier_stipe|1x1x1|tronc de palmier (section ronde, écorce en écailles)
palmier_stipe_penche|1x1x1|tronc qui se décale d'un demi-bloc vers l'avant
palmier_coeur|1x1x1|cœur de la couronne, dattes
palme|1x1x1|palme arquée qui part vers l'avant
palme_diagonale|1x1x1|palme arquée en diagonale avant droite
palme_retombante|1x1x1|bout de palme qui retombe
palme_seche|1x1x1|palme morte pendante
feu_tricolore|1x3x1|feu sur mât
panneau_stop|1x2x1|stop
panneau_virage|1x2x1|virage dangereux
panneau_limite|1x2x1|vitesse 50
panneau_direction|2x3x1|deux flèches, sans nom
panneau_ville|2x2x1|entrée de ville, cadre rouge, sans nom
panneau_gare|1x2x1|gare
glissiere|1x1x1|glissière de sécurité droite
glissiere_bout|1x1x1|extrémité enterrée
glissiere_pliee|1x1x1|enfoncée
borne_incendie|1x1x1|rouge
plaque_egout|1x1x1|à plat dans la chaussée
grille_egout|1x1x1|contre le trottoir
poubelle_ville|1x1x1|corbeille
cabine_telephone|1x3x1|vitres cassées
abribus|3x3x1|abri de verre et banc
parcmetre|1x2x1|parcmètre
jardiniere|1x1x1|bac de fleurs
boite_lettres_pied|1x1x1|sur poteau
poteau_electrique_pied|1x1x1|bas du poteau en bois
poteau_electrique_mat|1x1x1|poteau
poteau_electrique_tete|3x1x1|traverse et isolateurs
transformateur_poteau|1x1x1|transformateur accroché au poteau
""")
p("exterieur", 2, """
corde_linge|2x2x1|linge
balancoire|3x2x1|portique
toboggan|1x2x2|jeu d'enfant
tourniquet|2x1x2|jeu d'enfant
barbecue|1x1x1|barbecue
parasol|1x3x1|fermé, déchiré
transat|1x1x2|bain de soleil
niche_chien|1x1x1|niche
velo_abandonne|2x1x1|vélo couché
tente_igloo|2x1x2|tente de camping
armoire_electrique|1x2x1|portes fermées, voyants
armoire_electrique_ouverte|1x2x1|fils sortis
pupitre_commande|2x1x1|boutons, cadrans, voyants allumés
pupitre_commande_eteint|2x1x1|le même, mort
ecran_controle|1x1x1|moniteur posé sur pupitre
transformateur|2x2x2|gros transformateur à ailettes
moteur_diesel|2x2x1|groupe moteur
pompe_industrielle|1x1x1|pompe et volant
cuve_inox|2x2x2|cuve ronde
vanne_volant|1x1x1|vanne sur tuyau
convoyeur|1x1x1|tapis roulant
touret_cable|1x1x1|touret
table_tactique|2x1x1|carte, radio, jumelles
casier_militaire|1x2x1|casier kaki
ratelier_vide|1x2x1|râtelier sans arme
sacs_sable|1x1x1|sacs empilés
sacs_sable_angle|1x1x1|coin
console_radar|2x2x1|écran rond allumé
antenne_mobile|1x3x1|mât pliant
parabole_sol|2x2x2|parabole au sol
bouee_cardinale|1x2x1|bouée de port
bitte_amarrage|1x1x1|bitte et cordage
casier_peche|1x1x1|casier à homards
filet_peche|2x1x1|filet en tas
""")
# demandés par les équipes au fil de l'eau
p("exterieur", 1, """
auvent_toile_rouge|1x1x1|auvent de toile FINE rayée rouge et écru, en pente : haut de la case contre le mur derrière, mi-hauteur devant, bord festonné ; se met côte à côte
auvent_toile_bleue|1x1x1|le même, rayé bleu et écru
auvent_toile_safran|1x1x1|le même, uni safran passé
toile_tendue|1x1x1|voile écru fin, à plat en haut de la case, léger creux, se raccorde côte à côte
banquette_orientale|1x1x1|matelas bas tissé et coussins contre le mur derrière ; se met côte à côte
banquette_orientale_angle|1x1x1|la même en angle
table_plateau|1x1x1|table basse ronde, plateau de cuivre, théière et verres
sacs_epices|1x1x1|trois sacs de jute ouverts, épices en cônes (rouge brique, ocre, brun)
etagere_poteries|1x2x1|étagère en bois, pots et plats en terre cuite
tour_potier|1x1x1|tour de potier, vase inachevé, seau
metier_a_tisser|2x2x1|métier en bois, tapis à moitié tissé
rouleaux_tapis|1x1x1|tapis roulés debout et couchés
bout_poutre|1x1x1|bout de poutre ronde qui sort du mur derrière, 7/16 de diamètre, 12/16 de long, en haut de la case, sans collision
climatiseur|1x1x1|bloc extérieur accroché au mur, sali
etal_bois|2x1x1|table d'étal en bois, cageots, légumes secs (sans butin)
""")
p("interieur", 2, """
tapis_course|1x1x2|tapis de course
banc_musculation|1x1x2|banc et barre d'haltères
sac_frappe|1x2x1|sac de frappe pendu au plafond
table_scellee|2x1x2|table en métal, quatre tabourets soudés (prison)
telephone_mural|1x1x1|combiné et fil, mural
matelas_brule|1x1x2|matelas noirci, à plat au sol
douche_murale|1x2x1|pommeau et robinet au mur, sans bac
rack_carottes|2x2x1|étagère de carottes de glace en tubes
""")
p("exterieur", 2, """
balise_polaire|1x2x1|piquet et fanion rouge
helice_avion|3x3x1|hélice à trois pales et cône
""")
# vague 3 (24/12, 9 h 25 : « exactement ce type de props pour absolument partout, en rapport avec la zone ») : la charpente des étagères d'archives, avec le contenu de chaque zone
for _t, _d in (("militaire", "caisses de munitions, casques, bidons, sacs kaki"), ("medicale", "boîtes de médicaments, flacons, compresses, bacs blancs"), ("garage", "pneus, bidons d'huile, outils, bacs"),
               ("conserves", "conserves, bocaux, sacs de farine"), ("labo", "caisses à échantillons, verrerie, instruments"), ("scelles", "sacs de scellés, classeurs, objets sous plastique"),
               ("atelier", "pièces de machine, bobines, caisses à outils"), ("polaire", "matériel d'expédition, sacs, bidons givrés"), ("vetements", "piles de linge, chaussures, cartons")):
    p("interieur", 3, "etagere_%s|2x2x1|étagère pleine : %s\netagere_%s_penchee|2x2x1|à moitié tombée, appuyée à droite, contenu qui glisse : %s\netagere_%s_tombee|2x1x2|au sol, contenu répandu : %s" % (_t, _d, _t, _d, _t, _d))
p("interieur", 3, """
caisses_militaires_renversees|2x1x2|caisses kaki ouvertes, munitions et équipement répandus
cartons_medicaux_eventres|1x1x1|cartons blancs ouverts, boîtes et compresses au sol
casier_militaire_ouvert|1x2x1|casier kaki, porte ouverte, affaires pêle-mêle
casier_militaire_tombe|1x1x2|casier kaki couché, porte ouverte
bureau_militaire|2x1x1|bureau kaki, radio, carte, lampe, dossiers
bureau_militaire_renverse|2x1x1|le même basculé, carte et radio au sol
armoire_fusils_ouverte|1x2x1|armoire à fusils forcée, presque vide
etabli_outils|2x2x1|établi, panneau d'outils au mur, étau
chariot_soins_renverse|1x1x2|chariot d'hôpital couché, tiroirs ouverts
""")
# vague 4 (24/12, 10 h) : objets « signature » des grands lieux (police, pompiers, morgue, hôpital, mine, pharmacie, banque, navire)
p("interieur", 4, """
caisse_scelles_ouverte|1x1x1|caisse de scellés de police ouverte, sachets étiquetés, dossiers
ratelier_pompier|2x2x1|râtelier de pompier contre un mur : haches, gaffe, casques, lances, tuyaux roulés
table_autopsie|2x1x1|table en inox à rebords, évier et douchette, plateau d'instruments, drap
brancard_renverse|1x1x2|brancard d'ambulance couché, matelas et sangles défaits, sac de secours ouvert
chariot_linge|1x1x1|chariot à linge en toile, draps en tas
casier_mineur_suspendu|1x2x1|salle des pendus : panier et habits de mineur au bout d'une chaîne ; le haut touche le plafond, on passe dessous
wagonnet_renverse|2x1x1|wagonnet de mine couché, minerai répandu
etagere_mine|2x2x1|étagère à outils de mine : pioches, pelles, lampes, casques, cordes
comptoir_pharmacie_saccage|2x1x1|comptoir de pharmacie, vitrine brisée, caisse et boîtes renversées
coffre_fort_ouvert|2x2x1|coffre-fort de banque à gauche, porte grande ouverte à droite, rayons presque vides, liasses au sol
table_navigation|2x1x1|table à cartes marines : carte, règle, compas, lampe, tiroirs plats
poste_timonerie|2x1x1|barre, compas, cadrans et levier des machines, à poser sous les vitres de la passerelle
couchette_marin|2x2x1|deux couchettes l'une sur l'autre contre un mur, rideau, tiroirs
treuil_pont|2x1x1|treuil de pont : tambour, câble, moteur, manivelle (sans butin)
""")
# vague 5 (24/12, 11 h) : grands véhicules des routes (« face » = l'avant du véhicule, la longueur part vers le fond) et fauteuils des salles
p("exterieur", 5, """
camion_militaire_abime|3x3x7|camion bâché kaki, pneus crevés, bâche déchirée, ridelle arrière ouverte ; plancher de la benne à 18 points du sol
semi_remorque_couche_tracteur|4x3x4|tracteur renversé sur le flanc, dessous à droite pour qui le regarde de face ; la remorque se pose juste derrière (avant à +4, arrière à +9)
semi_remorque_couche_avant|4x3x5|moitié avant de la remorque couchée, creuse : on y marche ; béquilles
semi_remorque_couche_arriere|4x3x5|moitié arrière, trois essieux, portes ouvertes, cartons répandus derrière
autocar_accidente_avant|3x3x5|moitié avant d'un autocar accidenté, pare-brise éclaté, porte arrachée ; l'arrière se pose juste derrière (+5)
autocar_accidente_arriere|3x3x5|moitié arrière de l'autocar, vitres brisées, moteur ouvert
avion_chasse_abime_nez|3x3x5|avion de chasse posé de travers sur le ventre : nez, poste de pilotage, verrière ouverte (à poser avec _grands.poser_grand)
avion_chasse_abime_centre|3x2x5|entrées d'air et milieu du fuselage
avion_chasse_abime_aile_gauche|3x2x5|aile entière, bout au sol
avion_chasse_abime_aile_droite|3x2x5|aile brisée, longerons à nu, bout au sol
avion_chasse_abime_queue|5x4x4|tuyère, dérive entière, empennage
helicoptere_ecrase_cabine|3x4x6|hélicoptère écrasé : cabine éventrée, portes ouvertes, moteur, mât (à poser avec _grands.poser_grand)
helicoptere_ecrase_queue|3x3x5|poutre de queue cassée, dérive, petit rotor
helicoptere_ecrase_pale_gauche|2x3x3|pale pliée qui retombe
helicoptere_ecrase_pale_droite|2x3x3|pale cassée
helicoptere_pose_cabine|3x4x6|hélicoptère entier, abandonné sur son aire (à poser avec _grands.poser_grand, nom helicoptere_pose)
helicoptere_pose_queue|3x4x5|sa queue
helicoptere_pose_pale_gauche|2x1x3|bout de pale, en l'air
helicoptere_pose_pale_droite|2x1x3|bout de pale, en l'air
avion_leger_epave_avant|3x3x4|petit avion à hélice : moteur, hélice tordue, cabine (à poser avec _grands.poser_grand)
avion_leger_epave_arriere|3x3x4|fuselage arrière et dérive
avion_leger_epave_aile_gauche|3x3x3|aile haute encore en place
avion_leger_epave_aile_droite|3x2x3|aile arrachée, au sol
camion_militaire_abime_fouille|1x1x1|(interne : dessin du camion à fouiller, ne pas poser ; posez le conteneur t4_camion_militaire_abime)
semi_remorque_couche_arriere_fouille|1x1x1|(interne : dessin de la remorque à fouiller, ne pas poser ; posez le conteneur t2_semi_remorque_couche_arriere)
""")
p("interieur", 5, """
fauteuil_spectacle|1x1x1|fauteuil de théâtre et de cinéma : velours rouge sombre, assise relevée, accoudoirs ; se met en rangées bord à bord
fauteuil_spectacle_casse|1x1x1|le même, assise arrachée, dossier penché, mousse qui sort
""")
# vague 6 (24/12, 11 h 20) : silo, réfectoires des prisons, bunkers et casernes
p("interieur", 6, """
ogive_berceau|2x2x2|ogive conique kaki debout sur un berceau d'acier jaune à roulettes, timon devant (sans butin)
banc_cantine_fixe|3x1x1|longue table de réfectoire en métal, un banc soudé de chaque côté (dans la même case) ; se met bout à bout
plateau_repas_renverse|1x1x1|plateau en inox retourné, restes, gobelet et cuillère au sol ; on marche dessus
""")
# vague 7 (24/12, 12 h) : ce que les équipes faisaient encore en cubes (rue, campagne, stade, bases)
p("exterieur", 7, """
barriere_levante_baissee|5x2x1|barrière levante baissée, bras rouge et blanc : pied et contrepoids dans la case de gauche (case 0), le bras va vers la droite
barriere_levante_levee|1x5x1|la même, bras levé : même case 0, même face
cible_tir|1x2x1|cible à silhouette percée, sur piquet ; elle montre la silhouette
cheminee_brique|3x4x1|souche de cheminée en brique, trois mitres de terre cuite ; à poser sur la ligne de toit
cheminee_brique_petite|1x4x1|la petite, une mitre
table_pique_nique|3x1x2|table de pique-nique en bois et ses deux bancs ; face = un grand côté
tronc_couche|6x2x2|tronc couché moussu, souche arrachée à gauche ; face = un grand côté
barque_peche|3x2x7|barque de pêcheur à l'endroit, deux bancs, une rame ; face = l'avant, la longueur part vers le fond
barque_retournee|3x1x7|la même retournée, coque en l'air ; face = l'avant
croix_pharmacie_mat|3x6x1|croix de pharmacie blanche sur fond vert, sur mât (mât dans la colonne du milieu)
croix_pharmacie|1x1x1|la même, murale, contre le mur derrière
totem_station|6x11x1|totem de station-service sans marque, panneau de prix éteint et cassé
mat_stade|3x18x1|mât d'éclairage : trois projecteurs en tête, éteints (mât dans la colonne du milieu)
but_football|7x3x2|but et filet déchiré ; face = le terrain
but_football_couche|7x2x3|le même, basculé vers l'avant
panneau_affichage|2x2x1|panneau d'affichage de village, affiches passées
panneau_publicitaire|6x5x1|grand panneau au bord des routes, affiche en lambeaux, sans marque
kiosque_journaux|3x3x3|kiosque à journaux, volets forcés, présentoirs ; face = le comptoir
escabeau_piste|2x3x4|escabeau roulant de hangar : marches devant (face), plate-forme et garde-corps au fond
caravane_abandonnee|3x3x7|vieille caravane, porte entrouverte, un pneu à plat ; on y entre ; face = le timon
charrette_foin|3x2x5|charrette de ferme à deux roues, un peu de foin ; face = les brancards
tracteur_rouille|3x3x5|vieux tracteur rouillé, herbes dans les roues ; face = l'avant
barque_peche_fouille|1x1x1|(interne : dessin de la barque à fouiller, ne pas poser ; posez le conteneur t2_barque_peche ou t3_barque_peche)
caravane_abandonnee_fouille|1x1x1|(interne : dessin de la caravane à fouiller, ne pas poser ; posez le conteneur t1_caravane_abandonnee ou t2_caravane_abandonnee)
voile_parachute_ag|4x4x4|voile de parachute affaissée (à poser avec _grands.poser_grand, nom voile_parachute : 8 x 4 x 8)
voile_parachute_ad|4x4x4|suite
voile_parachute_fg|4x4x4|suite
voile_parachute_fd|4x4x4|suite
""")
# vague 8 (24/12) : le bimoteur en réparation du hangar de l'aérodrome (à poser avec _grands.poser_grand, nom bimoteur_verins : 13 x 5 x 12)
p("exterieur", 8, """
bimoteur_verins_cabine|3x4x8|fuselage, pare-brise, vérins
bimoteur_verins_queue|5x4x4|queue, dérive et empennage (en hauteur : première case un bloc au-dessus du sol)
bimoteur_verins_aile_gauche|4x3x5|aile gauche, moteur capots ouverts
bimoteur_verins_moteur_droit|2x3x5|nacelle vide, moteur droit sur son chariot
bimoteur_verins_aile_deposee|4x2x7|bout d'aile droite sur deux tréteaux
""")
# vague 9 (24/12, 12 h 10) : avion de ligne écrasé
p("exterieur", 9, """
canot_sauvetage|4x2x3|canot gonflable orange et sa capote, un peu dégonflé, une rame ; face = l'ouverture de la capote
toboggan_evacuation|2x3x5|toboggan gonflable jaune ; face = le bas ; le haut est à 3 blocs du sol, dans la rangée du fond
""")
p("interieur", 9, """
masques_oxygene|1x1x1|masques à oxygène jaunes pendus au plafond, tuyaux emmêlés ; le haut de la case touche le plafond
""")
# vague 10 (24/12, 12 h 15) : voilier échoué des plages (à poser avec _grands.poser_grand, nom voilier_echoue : 5 x 4 x 10)
p("exterieur", 10, """
voilier_echoue_avant|5x4x3|voilier couché sur le flanc : proue ; le pont regarde à droite de qui le voit de face
voilier_echoue_milieu|5x4x4|rouf, quille, moignon de mât, mât tombé
voilier_echoue_arriere|5x4x3|cockpit, safran
""")
# vague 11 (24/12, 13 h 20) : la barque sur l'eau (l'autre, faite pour la plage, paraissait posée sur la surface)
p("exterieur", 11, """
barque_a_flot|3x2x7|barque de pêcheur sur l'eau : à poser dans la première case AU-DESSUS de l'eau (y 63 en mer), la coque descend dans l'eau ; face = l'avant
barque_a_flot_fouille|1x1x1|(interne : dessin de la barque à flot à fouiller, ne pas poser ; posez le conteneur t2_barque_a_flot ou t3_barque_a_flot)
""")
json.dump(L, open(Path(__file__).with_name("props_prevus.json"), "w"), ensure_ascii=False, indent=0)
from collections import Counter
print(len(L), Counter((v["qui"], v["vague"]) for v in L.values()))
