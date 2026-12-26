#!/bin/bash
# lancer.sh <objet> [options] : cuisson avec 2 fils, priorité basse, journal court (facettes.py pour les objets à facettes)
cd TRAVAIL/modeles/atelier
prog=cuire.py
grep -q "^$1$" facettes.txt 2>/dev/null && prog=facettes.py
FILS=2 nice -n 12 ../../blender/env/bin/python $prog "$@" 2>&1 | grep -v "^Fra\|Saved\|^ Time\|^$\|Fra:" > journal_$1.txt
tail -4 journal_$1.txt
