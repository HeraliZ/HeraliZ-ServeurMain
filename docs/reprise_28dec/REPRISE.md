# Reprise du 28/12 (crédit du propriétaire épuisé en plein travail)
Branche : `claude/busy-gauss-u3htp4`. Rien n'est en ligne ; `main` intact. Goûts et choix : `CLAUDE.md` (« Demandes du 28/12 », « Personnages (28/12) »).
## Fait et vu dans le vrai jeu
Barre 1 à 9 d'avant, onglet créatif sans violet, conteneurs fouillés qui restent ouverts (casiers, frigos), jour et sols moins clairs.
## Codé, compilé, essai GitHub lancé : résultats à lire (« Vrai jeu », images gardées 7 jours)
- `ci_coeurs` : capsules de vie et de nourriture (style 2, « excellent »). - `ci_ecrans_28dec` : cadres, dialogue PNJ, clans.
- `ci_cinematique_28dec`, `ci_cinematique_mesure` : tête sur la vitre, sang sombre, cabine ; vérifier le shader `cine_mort.fsh` et la fluidité.
- `ci_casino_fps` : comparer les « sans_peinture » à la salle vide. Le « 1,5 Go par seconde » était une erreur de mesure ; vrai réglage : `SNAPSHOT_DISTANCE` 4,5, gain non mesuré.
## Équipes arrêtées en plein travail : dossiers partiels, à relire
- `maquettes/zombies_28dec` : huit zombies façon Éventré, planche des blessures, `PLAN_DEMEMBREMENT.md`.
- `maquettes/perso_28dec` : `perso_v2`, `createur_v2` (créateur refait), `pnj_v2` (vraie bulle, gestes).
- `maquettes/train_28dec` : `interieur.jpg`, deux jeux de VRAIES nouvelles matières (il a refusé de simples recolorations).
Un fichier absent = pas commencé ou pas fini.
## Réponses attendues du propriétaire
Montagnes C (conseillée) ou D (`maquettes/relief_28dec`), extérieur du train A ou B, conteneurs ouverts (`maquettes/conteneurs_28dec`) et voitures fouillables ou non, armures à refaire (jamais masque à gaz, ghillies, brassards).
## Ensuite
Poser ce qui est validé, `outils/construire.py` puis `outils/verifier.py` (pas lancés), mesurer la fluidité, demander son accord avant `main`.
