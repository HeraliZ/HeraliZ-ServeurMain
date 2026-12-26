#!/bin/bash
# tout_tenues.sh "<tenues>" <passes cuisson> <finesse> <vues> <passes rendu> <largeur>
cd TRAVAIL/modeles/atelier
for n in $1; do
  ./cuire_tenue.sh $n $2 $3
  FILS=2 nice -n 6 ../../blender/env/bin/python rendre_tenue.py $n $4 $5 $6 2>&1 | grep "rendu\|Error\|Traceback\|line" >> journal_tenue_$n.txt
  echo "$(date -u +%T) $n" >> journal_tenues.txt
done
