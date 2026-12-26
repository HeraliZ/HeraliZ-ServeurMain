# Nouvelle île : ce qu'il reste à essayer en jeu (24/12)

Tout ce qui suit a été vérifié par des programmes et par un joueur automatique (photos, mesures, serveur d'essai). **Aucun humain
n'a encore marché sur l'île.** À faire par les propriétaires avant l'ouverture, si possible avec un compte sans droits.

Pour se déplacer vite : `/warp <lieu>` (staff seulement), par exemple `/warp valmont`, `/warp vertigny`, `/warp bunker_du_pic`. La liste
complète est dans `serveur/commandes/ile_24dec.txt` (lignes « warp nom »).

## 1. Se promener (une heure)

- [ ] Les six villes, les hameaux, la prison, l'Arctique, le désert, les bunkers : noter ce qui ne plaît pas **avec l'endroit** (touche M).
- [ ] Entrer dans une dizaine de bâtiments au hasard : rien ne bloque, on voit clair, les meubles sont à leur place.
- [ ] Monter dans les immeubles de Vertigny et passer de l'un à l'autre par le haut (arbre tombé, grue, passerelles).
- [ ] La nuit : une ville, une forêt, un bunker.
- [ ] La carte M : noms des lieux, fond de carte, position.

## 2. Conduire

- [ ] Fourgon et moto sur une route en pente (Belcourt, le Pic) : la voiture suit la pente, sans sauter ni rouler en l'air.
- [ ] Traverser l'île d'une ville à l'autre : aucun bout de route bouché.
- [ ] À bord, en bas de l'écran : vitesse, essence et état du véhicule ; se lisent d'un coup d'œil, au volant et en
  passager à deux ; rien du véhicule ne reste affiché une fois descendu.
- [ ] Une arme en main, viser une voiture et appuyer sur **O** : on monte. Au clic droit, l'arme vise comme d'habitude.
- [ ] Un ami au volant, vous à côté, puis vous à pied qui le regardez passer : la voiture roule bien sur la route, sans trembler (jamais essayé à deux).
- [ ] Le train : monter, faire un tour, descendre à une gare.

## 3. Loot et salles à carte

- [ ] Fouiller une vingtaine de meubles et de conteneurs refaits : le clic les attrape bien, l'écran s'ouvre, le butin est du bon niveau.
- [ ] Ouvrir une salle avec sa carte d'accès : lecteur à côté de la porte, porte qui s'ouvre, loot de la bonne couleur.
- [ ] S'extraire, puis revenir.
- [ ] Un largage : la caisse tombe sur un terrain dégagé.
- [ ] Un compte neuf trouve de quoi s'armer en dix minutes, sans être plein en deux (moins de loot au km² qu'avant, mais conteneurs plus
  souvent pleins ; réglage : `heraliz_loot-server.toml`, sans refaire l'île).

## 4. Se battre

- [ ] Tirer sur quelqu'un caché derrière une voiture ou un mur de base : la balle s'arrête (rochers et troncs : déjà prouvé, 0 touche sur 10).
- [ ] Regarder une rue à la lunette, à 60 ou 80 blocs : les meubles y sont en version allégée ; dire si l'un paraît trop grossier (jamais regardé à la lunette).
- [ ] Se cacher dans un buisson ou des roseaux : on y est moins visible, mais les balles passent (prouvé, 10 sur 10).
- [ ] Un combat à plusieurs dans une rue de Vertigny : pas de saccade.

## 5. Bois et base

- [ ] Couper cinq arbres différents : l'arbre tombe, la souche reste, le bois arrive ; il repousse un peu à côté (45 minutes), jamais sous les yeux d'un joueur, et la vieille souche disparaît.
- [ ] Raser un bout de forêt, y bâtir : aucun arbre ne repousse dans la base ni contre elle ; la forêt repousse autour.
- [ ] Poser une armoire et quelques pièces dans une clairière, sur une pente, dans la neige et sur le sable.
- [ ] Essayer de construire en ville et sur une route : refusé, avec un message clair.

## 6. FPS

- [ ] Noter les images par seconde (F3) sur votre PC : une ville, une forêt, la neige, le désert. Comparer à l'ancienne carte si vous
  les aviez notées.
- [ ] Même chose sur un petit PC portable, si quelqu'un en a un.

## Réglages utiles, sans nouvelle version

| Quoi | Où |
|---|---|
| Quantité de loot | `heraliz_loot-server.toml`, puis `/recharger` |
| Vue des joueurs (6 aujourd'hui, 8 possible : environ 16 % de travail en plus par image) | `vue_joueurs` de `heraliz_distances-server.toml` |
| Voitures : revenir à l'ancienne façon de rouler | section `physique` de `heraliz_vehicules-server.toml` |
| Meubles et arbres allégés de loin, pour un joueur | `/legers oui` ou `/legers non` |
| Un meuble disparaît, clignote ou se voit changer de loin : tous en entier, pour tout le monde | `meubles_legers = false`, dans `heraliz_affichage-server.toml`, puis redémarrage |
| À bord d'un véhicule : revenir à l'affichage vert d'origine | `tableau_vehicules = false`, dans `heraliz_affichage-server.toml`, puis redémarrage |
| À bord d'un véhicule : montrer la vie et la faim (cachées à l'ouverture : environ 1 ms de plus par image, mesuré sans carte graphique) | `jauges_a_bord = true`, dans `heraliz_affichage-server.toml`, puis redémarrage |
| Monter en voiture au clic droit, arme en main | `monter_arme_en_main = true`, dans `heraliz_affichage-server.toml`, puis redémarrage |
| Cacher aux ennemis l'icône « micro coupé » sur la carte | `noms_carte = "CLAN"`, dans `heraliz_affichage-server.toml`, puis redémarrage |
| En ville, un bout de mur, de sol ou d'immeuble disparaît | `morceaux_caches = false`, dans `heraliz_affichage-server.toml`, puis redémarrage ; chez un seul joueur, tout de suite : `/lumiere caches non` |
| Une foule s'affiche mal (tenue qui disparaît ou clignote) | `foule_groupee = false`, dans `heraliz_affichage-server.toml`, puis redémarrage |
| Revenir à l'ancienne carte | `docs/NOUVELLE_CARTE.md`, section 8 (elle est mise de côté, jamais effacée) |
