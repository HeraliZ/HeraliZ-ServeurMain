"""Mitaines : les doigts sont nus, donc pas de plaque noire au bout de la main (face UP du gant). Écrit dans la livraison et dans final."""
import json
from pathlib import Path
A = Path('TRAVAIL/armures/avant_repo/modules/equipement/src/client/resources/assets/heraliz_armory')
for D in ('TRAVAIL/armures/dix/livraison/assets/heraliz_armory', 'TRAVAIL/armures/dix/final/heraliz_armory'):
    for n in ("citadin", "cobra", "rescape"):
        q = Path(D) / f"armor/{n}/hands.json"; d = json.loads((q if q.exists() else A / f"armor/{n}/hands.json").read_text()); k = 0
        for cle in ("parts", "slim_parts"):
            for cs in d.get(cle, {}).values():
                for c in cs: k += "UP" in c["faces"]; c["faces"] = [x for x in c["faces"] if x != "UP"]
        q.parent.mkdir(parents=True, exist_ok=True); q.write_text(json.dumps(d, indent=1, ensure_ascii=False), encoding="utf-8"); print(q.parent.name, k, "faces retirées (bras larges et fins)")
