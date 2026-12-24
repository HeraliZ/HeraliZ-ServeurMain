# Aperçu des camos

Images des camos sur de vraies armes du serveur, **sans lancer le jeu**, pour les faire valider par le propriétaire
avant de toucher au mod (règle des rendus d'abord). Depuis le 24/12 ce sont les **vrais programmes du jeu**
(`dessins/heralisz_camo/shaders/core/`), dessinés avec OpenGL : `rendre.py` remplace l'ancienne page web.

Ce qui diffère du jeu : pas de brouillard, pas de lumière du monde (plein jour), pas de mains ni d'animation. Les textures
partagées (nuages, cellules, décor des reflets) sont calculées par le code même du jeu (`CalculTextures.java`, compilé et
lancé par l'outil). La position sur l'arme vient des sommets, comme pour les armes en main ; le jeu la lit dans la carte de
positions pour les icônes et les sacs (même image, sauf sur les faces qui partagent leur texture). Toujours dire au
propriétaire que ce n'est pas testé en jeu.

## 1. Préparer des armes (une fois)

```
python3 prep.py <modèle *_geo.json> <texture uv .png> <dossier> <nom>
```

Exemples pris dans les gunpacks du dépôt (`serveur/tacz/`) :

| nom | modèle | texture |
|---|---|---|
| xm177 | `heraliz_6_armes_maxstuff/assets/maxstuff/geo_models/gun/xm177_geo.json` | `.../maxstuff/textures/gun/uv/xm177.png` |
| an94 | `heraliz_2_armes_nitrogen/assets/arkaniaz/geo_models/gun/an94_geo.json` | `.../arkaniaz/textures/gun/uv/an94.png` |
| glock_18c | `heraliz_6_armes_maxstuff/assets/maxstuff/geo_models/gun/glock_18c_geo.json` | `.../maxstuff/textures/gun/uv/glock_18c.png` |

Le dossier des armes préparées ne va pas dans Git (gros fichiers refaits à la demande).

Repère d'une arme (`cam` dans le fichier préparé, `P` dans les dessins) : x vers la bouche (la longueur vaut 1), y vers le haut,
l'axe du canon toujours à y = 0.1134 (`AXE_CANON`, comme `PosMap`). `prep.py` corrige aussi, comme `PosMap.frontiere`, le partage
entre le dessin et la seconde matière (canon, poignée, petites pièces) d'après la place et la taille des pièces : si l'une des
règles change, changer l'autre (comparées face par face sur les 120 armes le 24/12 : aucune différence).

`prep.py` reproduit aussi le repérage de la **carcasse** du mod (`PosMap.RECEIVER`, partie 0.94 : pavé de diamants du
Diamond) : pièces nommées upper / lower / receiver / body / frame / slide…, sinon la zone entre la crosse et le
garde-main autour du haut du chargeur. Si l'une des deux règles change, changer l'autre (elles sont comparées pièce par
pièce sur les 147 modèles des gunpacks : 0 différence le 08/10). Même chose pour les **petites pièces** (`PosMap.ACCENT`,
partie 0.97 : poignée, détente, sûreté, leviers, vis, culasse, tube de crosse, bagues…), qui restent en or sur le
Diamond pendant que le reste du corps prend le pavé.

## 2. Rendre

Python avec `moderngl`, `numpy` et `Pillow` (sans écran : Mesa, EGL), et le JDK de la fabrication :

```
python3 rendre.py travaux.json
```

`travaux.json` :

```json
{"donnees": "/tmp/armes",
 "passes": [{"rendus": [{"arme": "xm177", "camo": 1, "vue": "orbite", "yaw": 80, "pitch": 10, "zoom": 1.3,
                         "w": 1280, "h": 720, "temps": 2.0, "sortie": "gold.png"}]}]}
```

- `vue: "orbite"` : l'arme posée, la caméra autour (`yaw`, `pitch`, `zoom`) ;
- `vue: "fps"` : l'arme tenue en vue du joueur, qui regarde vers `envYaw` / `envPitch` (degrés) : faire varier `envYaw`
  de 0 à 360 donne l'animation « le joueur se retourne » (les reflets liés au monde glissent sur l'arme) ;
- `vue: "icone"` : icône d'inventaire (profil droit penché de `roule` degrés, -34 par défaut, sans perspective, cadrée
  sur l'arme, fond transparent ; `camo: 0` = sans camo) : rendre en 512 px puis réduire (moyenne) pour une icône lisse ;
- `temps` : `CamoTime` (camos animés) ;
- `"defines": ["APERCU_GIVRE"]` sur une passe du Givre Vivant (camo 99) : cycle gel / dégel de 12 s piloté par `temps`
  (dans le jeu, l'état vient de l'arme : uniforme `CamoEtat`) ; sans lui, `"etat": [1, 1]` sur le rendu montre l'arme givrée ;
- couteaux par paliers : `"programme": 122` en plus du numéro du skin (`camo`), comme `KnifeFinish.programme()` ;
- `"uv_rect"` : rectangle de la texture dans l'atlas (sac ; `CamoUvRect`) ;
- `"sommets": [[texte, remplacement], ...]` sur une passe : morceaux de `camo.vsh` remplacés, pour une autre lumière
  (`outils/video_vitrine/video.py`).

Pour une animation : une image par pas, puis `ffmpeg -framerate 12 -i %03d.png ... anim.gif`.

## 3. Vérifier que les shaders compilent

```
pip install moderngl
python3 verif_glsl.py
```

Compile tous les programmes (`camo_<id>`) avec un vrai compilateur OpenGL de bureau (Mesa) en `#version 150`, comme le jeu.
À lancer après chaque `python3 ../generer_camos.py`.
