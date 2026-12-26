#!/bin/bash
# fumee_ile.sh : l'île de l'atelier tient debout ? un petit lieu, son plan et un morceau complet avec végétation (compile tout), en 1 minute environ
cd @ATELIER@/ile || exit 1; . ../ville/env.sh
timeout 50 $PY villes/_essai.py barrage plan > @ATELIER@/fumee1.log 2>&1 || { echo "PLAN EN PANNE"; tail -4 @ATELIER@/fumee1.log; exit 1; }
timeout 110 $PY - > @ATELIER@/fumee2.log 2>&1 <<'P'
import sys; sys.path[:0] = [".", "villes"]; sys.argv = ["x", "barrage"]
import _essai as E, assembler as AS, plan as PL
E.regler("barrage"); P = AS.charger_plan(); z = PL.ZONE["barrage"]
A, be = AS.zone(P, int(z["x"]) // 16 * 16, int(z["z"]) // 16 * 16, 64, 64)
print("morceau", A.shape, len(be), "entités de bloc")
P
r=$?; tail -1 @ATELIER@/fumee2.log | cut -c1-200; [ $r = 0 ] && echo "FUMÉE OK" || { echo "MORCEAU EN PANNE"; exit 1; }
