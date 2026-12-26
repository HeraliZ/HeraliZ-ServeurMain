"""poser_lot.py <correctif>... : pose un correctif sur le dépôt ; les fichiers de textes (lang/*.json) sont fusionnés clé par clé (plusieurs équipes y ajoutent)."""
import json, re, subprocess, sys
from collections import OrderedDict
R = "/home/user/HeraliZ-ServeurMain"
def git(*a, **k): return subprocess.run(["git", "-C", R, *a], capture_output=True, text=True, **k)
def lire(f): return json.loads(open(f, encoding="utf-8").read(), object_pairs_hook=OrderedDict)
ok = True
for f in sys.argv[1:]:
    t = open(f, "rb").read().decode("utf-8", "surrogateescape")
    plus, moins, cour = {}, {}, None
    for l in t.split("\n"):
        m = re.match(r"\+\+\+ b/(.*lang/[a-z_]+\.json)", l)
        if l.startswith("diff --git"): cour = None
        if m: cour = m.group(1); continue
        if cour and l[:1] in "+-" and not l.startswith(("+++", "---")):
            k = re.match(r'[+-]\s*("(?:[^"\\]|\\.)*")\s*:\s*("(?:[^"\\]|\\.)*")\s*,?\s*$', l)
            if k: (plus if l[0] == "+" else moins).setdefault(cour, OrderedDict())[json.loads(k.group(1))] = json.loads(k.group(2))
    r = git("apply", "--whitespace=nowarn", "--exclude=*/lang/*.json", f)
    if r.returncode and "Blocs.java" in r.stderr:      # plusieurs équipes ajoutent leur ligne « BlocsX.enregistrer(); » au même endroit
        r2 = git("apply", "--whitespace=nowarn", "--exclude=*/lang/*.json", "--exclude=*/decors/Blocs.java", f)
        if not r2.returncode:
            q = R + "/modules/monde/src/commun/java/fr/heraliz/decors/Blocs.java"; b = open(q, "rb").read().decode(); nl = "\r\n" if "\r\n" in b else "\n"
            part = re.search(r"\+\+\+ b/\S*decors/Blocs\.java\n(.*?)(?=\ndiff --git|\Z)", t, re.S).group(1)
            aj = [l[1:].rstrip("\r") for l in part.split("\n") if re.match(r"\+\s+Blocs\w+\.enregistrer\(\);", l)]
            reste = [l for l in part.split("\n") if l[:1] in "+-" and not re.match(r"\+\s+Blocs\w+\.enregistrer\(\);", l)]
            for l in aj:
                if l.split(";")[0] not in b: b = b.replace("        BlocsMeubles.enregistrer();", "        BlocsMeubles.enregistrer();" + nl + l, 1)
            open(q, "wb").write(b.encode()); print("  Blocs.java : lignes ajoutées", aj, "| À REPRENDRE À LA MAIN :" if reste else "", reste[:6]); r = r2
    if r.returncode: r = git("apply", "-3", "--whitespace=nowarn", "--exclude=*/lang/*.json", f)
    conf = git("diff", "--name-only", "--diff-filter=U").stdout.split()
    # une pose « à trois » (-3) peut laisser des marques de conflit et sortir du statut « U » : on relit tous les fichiers touchés
    for g in set(git("diff", "--name-only", "HEAD").stdout.split()) - set(conf):
        try: b = open(R + "/" + g, "rb").read()
        except OSError: continue
        if re.search(rb"(?m)^(<<<<<<< |>>>>>>> )", b): conf.append(g)
    if r.returncode or conf: ok = False
    n = 0
    for g in set(plus) | set(moins):
        p = R + "/" + g; b = open(p, "rb").read(); crlf = b"\r\n" in b
        d = lire(p); ind = re.search(rb'\n(\s+)"', b); ind = len(ind.group(1)) if ind else 2
        for k in moins.get(g, {}):
            if k not in plus.get(g, {}): d.pop(k, None)
        for k, v in plus.get(g, {}).items(): d[k] = v; n += 1
        s = json.dumps(d, ensure_ascii=False, indent=ind) + ("\n" if b.endswith(b"\n") else "")
        open(p, "wb").write((s.replace("\n", "\r\n") if crlf else s).encode("utf-8"))
    print(f.split("/")[-1], ":", "posé" if not r.returncode and not conf else "PROBLÈME", "| textes :", n, "|", (r.stderr or "")[:400].replace("\n", " / ") if r.returncode or conf else "", conf[:4])
sys.exit(0 if ok else 1)
