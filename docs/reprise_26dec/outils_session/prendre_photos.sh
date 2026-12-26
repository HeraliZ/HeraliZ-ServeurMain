#!/bin/bash
# prendre_photos.sh <dossier jeuN> <run> [nom] : photos d'un essai fini, rangées et mises en planches (nom : numéro de la partie par défaut)
S=@ATELIER@; D=$1; mkdir -p $S/$D; J=$(gh api repos/HeraliZ/HeraliZ-ServeurMain/actions/runs/$2/jobs --jq '.jobs[] | select(.name|startswith("jeu")) | "\(.id) \(.name)"')
id=${J%% *}; n=${3:-$(echo "$J" | grep -oE '[a-z_]+_?[0-9]*\.json' | sed 's/^ci_//; s/\.json//')}
bash $S/recuperer.sh $id $n $D > /dev/null; python3 $S/mosaique.py $D $n | sed "s/^/$n /"
