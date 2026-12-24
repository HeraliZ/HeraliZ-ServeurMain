#!/bin/bash
# file d'attente des cuissons : une ligne = arguments de lancer.sh ; une seule à la fois
cd TRAVAIL/modeles/atelier
touch attente.txt fait.txt
while pgrep -f "cuire.py|facettes.py" >/dev/null; do sleep 1; done
while [ ! -e stop ]; do
  l=$(head -1 attente.txt)
  if [ -z "$l" ]; then sleep 1; continue; fi
  sed -i 1d attente.txt
  echo "$(date -u +%T) début $l" >> fait.txt
  ./lancer.sh $l >/dev/null 2>&1
  echo "$(date -u +%T) fin $l : $(grep cuire journal_$(echo $l | cut -d' ' -f1).txt | tail -1)" >> fait.txt
done
