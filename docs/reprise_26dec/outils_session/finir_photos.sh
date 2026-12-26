#!/bin/bash
# finir_photos.sh <dossier jeuN> <fichier « id nom »> [minutes] : suit les parties pas encore prises, prend leurs photos dès qu'elles finissent, une ligne par partie
S=@ATELIER@; R=repos/HeraliZ/HeraliZ-ServeurMain; FIN=$(( $(date +%s) + ${3:-28}*60 )); mkdir -p "$S/$1"
while [ "$(date +%s)" -lt "$FIN" ]; do reste=0
  while read -r id nom; do
    [ -f "$S/$1/pris_$id" ] && continue
    s=$(gh api $R/actions/runs/$id --jq '.status+" "+(.conclusion//"")' 2>/dev/null)
    case "$s" in
      completed*) bash $S/prendre_photos.sh "$1" "$id" > "$S/$1/pris_$id.txt" 2>&1; touch "$S/$1/pris_$id"; echo "$nom $s : $(cut -c1-120 "$S/$1/pris_$id.txt" | head -1)";;
      *) reste=$((reste+1));;
    esac
  done < "$2"
  [ $reste = 0 ] && { echo "TOUT EST PRIS"; exit 0; }
  sleep 30
done
echo "reste $reste parties"
