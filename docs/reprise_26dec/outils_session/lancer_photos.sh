#!/bin/bash
# lancer_photos.sh <jeuN> <run fabrication|0> <motif des scripts> : attend que la carte éclairée soit rangée (tâche lumiere), lance chaque script et écrit $S/<jeuN>/parties.txt (« id nom »)
S=@ATELIER@; R=repos/HeraliZ/HeraliZ-ServeurMain; J=$1; RUN=$2; mkdir -p $S/$J; cd /home/user/HeraliZ-ServeurMain
if [ "$RUN" != 0 ]; then for k in $(seq 1 60); do
  e=$(gh api $R/actions/runs/$RUN/jobs --jq '.jobs[] | select(.name=="lumiere") | .steps[] | select(.name=="Ranger la carte éclairée") | .conclusion // "attend"' 2>/dev/null)
  case "$e" in success) echo "CARTE ÉCLAIRÉE RANGÉE $(date -u +%H:%M:%S)"; break;; failure|cancelled|skipped) echo "LUMIÈRE EN ÉCHEC ($e) : photos sur la carte non éclairée"; break;; esac; sleep 12
done; fi
for f in $(ls outils/capture/scripts/$3 | sort -V); do n=$(basename $f); grep -q " $n\$" $S/$J/parties.txt 2>/dev/null && continue
  avant=$(gh api "$R/actions/workflows/jeu_essai.yml/runs?per_page=1" --jq '.workflow_runs[0].id')
  gh api -X POST $R/actions/workflows/jeu_essai.yml/dispatches -f ref=claude/gifted-thompson-n29t1o -f "inputs[script]=$n" >/dev/null || { echo "REFUSÉ $n"; continue; }
  for k in 1 2 3 4 5 6 7 8; do sleep 3; id=$(gh api "$R/actions/workflows/jeu_essai.yml/runs?per_page=12" --jq "[.workflow_runs[] | select(.display_title==\"Vrai jeu : $n\" and .id > $avant) | .id][0] // empty"); [ -n "$id" ] && break; done; [ -z "$id" ] && { echo "INTROUVABLE $n"; continue; }
  echo "$id $n" >> $S/$J/parties.txt
done
echo "PARTIES LANCÉES : $(wc -l < $S/$J/parties.txt)"
