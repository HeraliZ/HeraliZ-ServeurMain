#!/bin/bash
# lourd.sh <commande et arguments> : lance un programme lourd (aperçu, plan, compilation, serveur) quand il y a de la place, chacun à son tour.
# Au plus 7 à la fois pour toutes les équipes, et jamais sous 2,5 Go de mémoire libre : la machine a redémarré le 24/12 à 10 h 08 faute de mémoire.
# PRIORITE=1 devant : passe avant les autres (seulement si main l'a dit). Les aperçus : plutôt atelier/github.sh, qui n'attend pas.
D=@ATELIER@/verrous; F=$D/file; mkdir -p "$F"
T="$([ -n "$PRIORITE" ] && echo 0 || echo 1)$(date +%s%N)_$$"; : > "$F/$T"
trap 'unlink "$F/$T" 2>/dev/null' EXIT
while :; do
  tete=
  for t in $(ls "$F"); do
    if kill -0 "${t##*_}" 2>/dev/null; then tete=$t; break; else unlink "$F/$t" 2>/dev/null; fi
  done
  if [ "$tete" = "$T" ] && [ "$(awk '/MemAvailable/{print int($2/1024)}' /proc/meminfo)" -gt 2500 ]; then
    for i in 1 2 3 4 5 6 7; do
      exec 9> "$D/$i"
      if flock -n 9; then unlink "$F/$T" 2>/dev/null; "$@" 9>&-; r=$?; exec 9>&-; exit $r; fi
    done
  fi
  sleep 0.5
done
