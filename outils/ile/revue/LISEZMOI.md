# Revue de logique de la carte fabriquée

Programmes du juge du 29/12 (demande du propriétaire : objets devant les portes, meubles au mur, objets à la bonne échelle, grillages des zones militaires hauts de
3 blocs). Ils relisent le monde écrit par `assembler.py regions`, bloc par bloc, et rendent un rapport chiffré. À relancer après chaque fabrication.

```
cd outils/ile
python3 assembler.py plan && python3 assembler.py regions      # la carte à juger (sorties/monde, sorties/poses.json)
python3 revue/tout.py                                          # les sept contrôles, puis revue/rapport.md et revue/constats.json
python3 revue/grillages.py [lieu…]                             # contrôle rapide sur le plan seul : hauteur des grillages d'enceinte
python3 revue/captures.py                                      # réécrit outils/capture/scripts/ci_revue_corrections.json sur les poses du plan
```

Une autre carte (téléchargée, par exemple) : `HZ_CARTE=<dossier du monde, avec poses.json>` ; un autre dossier de travail : `HZ_REVUE=<dossier>`
(`cache/`, `sorties/` et `rapport.md` y vont ; ils ne sont jamais envoyés dans le dépôt).

| Contrôle | Ce qu'il juge |
|---|---|
| `c1_portes.py` | objets, murs, vide ou marche d'un bloc devant et derrière chaque porte |
| `c2_acces.py` | pièces et conteneurs qu'un joueur à pied n'atteint pas |
| `c3_meubles.py` | meubles dos au mur, objets muraux accrochés à un mur, meubles coupés ou en l'air |
| `c4_echelle.py` | taille des véhicules et des objets (une voiture fait au moins 3 à 4 blocs) |
| `c5_clotures.py` | hauteur des grillages et clôtures, trous hors portail |
| `c6_dehors.py` | objets de rue : coupés par un mur, en l'air, dans la chaussée, lampadaires incomplets |
| `c7_terrain.py`, `c7b_chutes.py` | marches du terrain, falaises, eau tenue par rien, sable ou gravier sur le vide |

Regarder à la main : `voir.py x y z [rayon]`, `coupe.py x0 z0 x1 z1 y0 y1 -v`, `essai_acces.py nom_du_batiment`.

Fausse alerte corrigée le 29/12 : les arcades orientales (`arcade_…`, `grande_arcade_…`) étaient comptées comme des murs, alors qu'on passe dessous
(`ArcadeFormes` du mod) ; elles fermaient à tort presque toute la médina de Mirage (225 défauts d'accès, 11 après correction). `classes.py` les laisse passer.

Les règles de pose qui tiennent ces contrôles à zéro sont dans `outils/ile` : `enceinte.py` (grillage d'enceinte de 3 blocs au moins), `epaves.py` (plus aucune
épave d'une case), `regles.py` (jamais de gravier ni de sable sur le vide, rien contre une porte, meubles dos au mur, lampadaires et panneaux),
`anciennes/couleurs.py` (une seule matière par mur) et `anciennes/ecartes.json` (modèles sortis du catalogue).
