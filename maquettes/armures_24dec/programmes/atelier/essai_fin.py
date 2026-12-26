from alleger2 import *
import alleger2 as A2, sys
for n, p in [x.split("/") for x in sys.argv[1].split(",")]:
    d = json.loads((AVANT / f"armor/{n}/{p}.json").read_text()); d["_piece"] = p; r = [f"{n}/{p} {compter_(d)}/{compter_(d, True)}"]
    for m, t in ((.12, .012), (.2, .02)):
        A2.PART_MINCE, A2.PART_TOUT = m, t; e = alleger(d); a, c, im = ecart(d, e, n, p); r.append(f"[{m}] {compter_(e)}/{compter_(e, True)} écart {a:.2f} pire {c:.2f} %")
        Image.fromarray(np.vstack([np.hstack(im[:4]), np.hstack(im[4:])]).astype(np.uint8)).save(ICI.parent / f"sortie5/fin_{n}_{p}_{int(m * 100)}.png")
    print(" | ".join(r), flush=True)
