#!/bin/bash
# apres_final.sh : l'île finale est dans la Release : tracés, fond de carte, points de vue, puis réglages du jour J (bascule) dans la branche. Rien n'est enregistré.
S=@ATELIER@; cd /home/user/HeraliZ-ServeurMain || exit 1
bash $S/apres_ile.sh 2>&1 | tail -12
. $S/ville/env.sh
$PY outils/reglages_carte.py --bascule 2>&1 | tail -40
git status --short | awk '{print $1}' | sort | uniq -c
git status --short | grep -v "ci_ile_\|^ M modules/monde/src/client/resources/assets/heraliz_carte" | head -50
