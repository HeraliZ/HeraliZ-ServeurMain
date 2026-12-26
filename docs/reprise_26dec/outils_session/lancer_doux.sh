#!/bin/bash
# lancer_doux.sh <jeuN> <actives max> <numéros...> : lance les séries ci_ile_<n> une à une, jamais plus de <actives max> parties en même temps dans le dépôt (les mesures et le film passent devant)
S=@ATELIER@; R=repos/HeraliZ/HeraliZ-ServeurMain; J=$1; MAX=$2; shift 2
for n in "$@"; do
  while :; do
    a=$(gh api "$R/actions/runs?status=in_progress&per_page=50" --jq '.total_count' 2>/dev/null); q=$(gh api "$R/actions/runs?status=queued&per_page=50" --jq '.total_count' 2>/dev/null); p=$(gh api "$R/actions/runs?status=pending&per_page=50" --jq '.total_count' 2>/dev/null)
    [ -n "$a" ] && [ -n "$q" ] && [ $((a+q+${p:-0})) -lt "$MAX" ] && break
    sleep 15
  done
  bash $S/lancer_photos.sh $J 0 "ci_ile_$n.json" | tail -1
done
echo "TOUTES LANCÉES $(date -u +%H:%M:%S)"
