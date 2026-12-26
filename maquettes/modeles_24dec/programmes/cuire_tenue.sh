#!/bin/bash
# cuire_tenue.sh <tenue> [passes] [finesse]
cd TRAVAIL/modeles/atelier
FILS=${FILS:-2} nice -n 6 ../../blender/env/bin/python tenue.py "$@" 2>&1 | grep -v "^Fra\|Saved\|^ Time\|^$" > journal_tenue_$1.txt
