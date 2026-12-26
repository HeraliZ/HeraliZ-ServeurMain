# HeralisZ Tactical

Moteur tactique du serveur HeralisZ : armes de mêlée, soins et lancers. Le contenu vit dans les mods
`heralisz_melee`, `heralisz_heal` et `heralisz_grenade`.

Ce mod est une version modifiée de **LesRaisins Tactical Equipments 0.4.3** de **LesRaisins Studio**, distribué sous
licence **GNU GPL 3.0**. Il reste sous la même licence : en cas de distribution, fournir ce code source et la licence
GPL 3.0 (https://www.gnu.org/licenses/gpl-3.0.html).

Modifications HeralisZ (2026-09-27) :
- Renommage : paquet `fr.heralisz.tactical`, identifiant et espace de noms `heralisz_tactical`, textes « HeralisZ ».
- Le contenu d'origine (index et recettes de mêlée, soins, lancers) est retiré du moteur et repris dans nos mods de contenu.
- Les armes de mêlée sont rangées dans l'onglet Heavy Weapon de TaCZ, avec les couteaux ; le Flash Shield n'est plus proposé.
- Les icônes des onglets pointent sur nos objets.

Modifications HeraliZ (2026-10-13) :
- Le coup de mêlée sur une cible (`IMeleeWeapon.performAttack`) est sorti dans `IMeleeWeapon.attackTarget`, sans
  changement, pour donner les mêmes coups aux couteaux TaCZ ; réglages des couteaux dans la config serveur (`[couteaux]`).

Modifications HeraliZ (2026-11-21) :
- Demande de coup de mêlée qui vise trop de cibles (`CMeleeAttackRequest`, seul un jeu modifié l'envoie) : toujours
  refusée, mais notée au journal au plus une fois toutes les 30 s par joueur, avec le nombre de demandes semblables
  ignorées depuis (avant : une ligne par demande).

Modifications HeraliZ (2026-12-24) :
- Fichiers que plus rien ne montre ni ne joue, retirés du jar des joueurs : modèles, textures, icônes et affichages des armes de
  mêlée sans skin (gardés dans les sources, `outils/melee_base/`, pour refaire les skins), marteau, table de forge (son bloc n'existe
  plus), sons de grenades en double de ceux de `heralisz_grenade`, sons de couteau jamais joués.

Sources obtenues en décompilant le jar désobfusqué (Vineflower 1.12), voir `tools/fork_tactical.py`.
