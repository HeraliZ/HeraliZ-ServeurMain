"""Écrans des bases, version 3 (images fixes de 1920 x 1080) : une question par écran, de grands dessins, peu de mots, un seul bouton plein.

    python maquettes/bases_1jan/outils/ecrans_v3.py

Meubles, fusibles et décodeurs : nos modèles (modeles.py). Maisons et clôtures : pictogrammes, en attendant les modèles 3D."""
import os
import sys
from pathlib import Path

ICI = Path(os.environ.get("HZ_OUTILS", Path(__file__).resolve().parent))
sys.path.insert(0, str(ICI))
import ecrans as E  # noqa: E402
from ecrans import icone, n  # noqa: E402

SORTIE = Path(os.environ.get("HZ_SORTIE", ICI.parent))
CSS = E.CSS + """
.fond{filter:blur(9px) brightness(.5) saturate(.85)}
.boite{position:absolute;left:50%;top:50%;transform:translate(-50%,-50%);background:rgba(13,15,20,.88);border:1px solid rgba(255,255,255,.10);border-top:3px solid var(--r);padding:44px 52px 48px}
.haut{display:flex;align-items:center;justify-content:space-between;margin-bottom:38px;gap:60px}
.haut h1{font-size:44px;letter-spacing:-.5px}.arg{font-size:30px;font-weight:700}.arg .p{width:24px;height:24px;margin-left:10px;vertical-align:-3px}
.cartes{display:flex;gap:22px}.k3{width:300px;padding:30px 24px 24px;border:1px solid var(--l);background:rgba(255,255,255,.03);text-align:center;display:flex;flex-direction:column;align-items:center}
.k3.on{border-color:var(--or);background:rgba(232,195,106,.07)}
.k3 .im{height:170px;display:grid;place-items:center;width:100%}.k3 b.t{font-size:28px;margin-top:20px}.k3 .s{font-size:21px;color:var(--g);margin-top:6px;height:30px}
.gros{height:70px;font-size:26px;letter-spacing:0;padding:0 34px}.gros .p{width:22px;height:22px;margin-left:12px}
.k3 .bt{width:100%;height:62px;font-size:24px;letter-spacing:0;margin-top:22px}.k3 .bt .p{width:20px;height:20px;margin-left:10px}
.pts{display:flex;gap:9px;justify-content:center;height:30px;align-items:center;margin-top:6px}.pts i{width:12px;height:12px;border-radius:50%;background:#3b404b}.pts i.o{background:var(--or)}
.chif{font-size:120px;font-weight:700;line-height:1}
"""


def svg(d, L=170, c="#dfe3ea", ep=3.2):
    return '<svg width="%d" height="%d" viewBox="0 0 100 100" fill="none" stroke="%s" stroke-width="%s" stroke-linejoin="round" stroke-linecap="round">%s</svg>' % (L, L, c, ep, d)


P = '<rect x="%s" y="%s" width="%s" height="%s" fill="%s"%s/>'
V, O = "#8fb6d8", "#e8c36a"
DESSINS = {
    "caravane": '<path d="M8 34q0-8 8-8h62q12 0 14 12l2 20v10H8z" fill="#dfe3ea22"/><path d="M8 50h85" stroke="%s"/><rect x="18" y="34" width="18" height="12" fill="%s55"/><rect x="66" y="34" width="16" height="12" fill="%s55"/><path d="M44 68V34h14v34" fill="#0d0f14"/><circle cx="30" cy="70" r="7" fill="#0d0f14"/><circle cx="74" cy="70" r="7" fill="#0d0f14"/><path d="M94 68h5M2 77h96"/>' % (O, V, V),
    "maison": '<path d="M6 44L50 14l44 30"/><path d="M14 40v40h72V40" fill="#dfe3ea22"/><path d="M42 80V56h16v24" fill="#0d0f14"/><rect x="21" y="50" width="14" height="13" fill="%s55"/><rect x="65" y="50" width="14" height="13" fill="%s55"/><path d="M70 27V16h8v17M2 80h96"/>' % (V, V),
    "villa": '<path d="M26 26L52 10l26 16"/><path d="M30 24v22h44V24" fill="#dfe3ea22"/><path d="M4 50l8-6h76l8 6"/><path d="M8 50v32h84V50" fill="#dfe3ea22"/><path d="M43 82V58h14v24" fill="#0d0f14"/><rect x="15" y="58" width="20" height="12" fill="%s55"/><rect x="65" y="58" width="20" height="12" fill="%s55"/><rect x="37" y="28" width="11" height="11" fill="%s55"/><rect x="56" y="28" width="11" height="11" fill="%s55"/><path d="M2 82h96"/>' % (V, V, V, V),
    "cloture": '<path d="M8 80V26M92 80V26M50 80V26"/><path d="M8 32h84M8 74h84"/><path d="M8 50l18-18M8 68l36-36M14 74l36-36M30 74l20-20M50 50l18-18M50 68l36-36M56 74l36-36M72 74l20-20M8 50l24 24M8 32l42 42M26 32l24 24M50 50l24 24M50 32l42 42M68 32l24 24" stroke-width="1.5" stroke="#8b93a1"/><path d="M2 80h96"/>',
    "garage": '<path d="M8 82V34l42-16 42 16v48" fill="#dfe3ea22"/><path d="M22 82V46h56v36" fill="#0d0f14"/><path d="M22 54h56M22 62h56M22 70h56" stroke="%s" stroke-width="2.4"/><path d="M2 82h96"/>' % O,
    "entrepot": '<path d="M6 82V40q44-34 88 0v42" fill="#dfe3ea22"/><rect x="18" y="62" width="20" height="20" fill="%s44"/><rect x="40" y="62" width="20" height="20" fill="%s44"/><rect x="29" y="42" width="20" height="20" fill="%s44"/><rect x="62" y="62" width="20" height="20" fill="%s44"/><path d="M2 82h96"/>' % (O, O, O, O),
    "atelier": '<path d="M8 82V40l22-14v14l22-14v14l22-14v14h18v42z" fill="#dfe3ea22"/><path d="M34 72l20-20" stroke="%s" stroke-width="6"/><path d="M50 50a9 9 0 1 1 11 11" stroke="%s" stroke-width="5"/><path d="M2 82h96"/>' % (O, O),
    "fonderie": '<path d="M10 82V44h80v38" fill="#dfe3ea22"/><path d="M62 44V14h14v30"/><path d="M36 82q-16-14 2-34 0 10 7 12 2-8-1-14 18 16 10 36z" fill="%s55" stroke="%s"/><path d="M2 82h96"/>' % (O, O),
    "bouclier": '<path d="M50 8l36 12v26q0 30-36 46Q14 76 14 46V20z" fill="#5fd08a22" stroke="#5fd08a"/><path d="M54 26L36 54h13l-4 22 20-30H52z" fill="#5fd08a" stroke="none"/>',
    "fleche": '<path d="M12 50h72M60 24l26 26-26 26" stroke-width="7"/>',
}


def d(nom, L=170, **k):
    return svg(DESSINS[nom], L, **k)


def o(x):
    return n(x) + '<span class="p"></span>'


def page(nom, corps, larg, argent=None, titre=""):
    E.fond()
    h = '<div class="haut"><h1>%s</h1>%s</div>' % (titre, '<div class="arg">%s</div>' % o(argent) if argent is not None else "") if titre else ""
    f = E.TMP / ("v3_%s.html" % nom)
    f.write_text('<!doctype html><meta charset="utf-8"><style>%s</style><div class="fond"></div><div class="boite" style="width:%dpx">%s%s</div>' % (CSS, larg, h, corps), encoding="utf8")
    s = SORTIE / ("v3_ecran_%s.png" % nom)
    E.subprocess.run([E.CHROME, "--headless=new", "--no-sandbox", "--disable-gpu", "--hide-scrollbars", "--allow-file-access-from-files", "--force-device-scale-factor=1", "--window-size=1920,1080",
                      "--user-data-dir=%s" % (E.TMP / ("chrome_" + nom)), "--screenshot=%s" % s, f.as_uri()], check=True, stdout=E.subprocess.DEVNULL, stderr=E.subprocess.DEVNULL)
    im = E.Image.open(s).convert("RGB").crop((0, 0, 1920, 1080))
    im.save(s, optimize=True)
    print(s.name)


def carte(im, titre, sous, bouton, plein=True, on=False):
    return '<div class="k3%s"><div class="im">%s</div><b class="t">%s</b>%s%s</div>' % (" on" if on else "", im, titre, sous if sous.startswith("<") else '<div class="s">%s</div>' % sous, '<div class="bt%s">%s</div>' % ("" if plein else " v", bouton))


def pts(a, b):
    return '<div class="pts">%s</div>' % "".join('<i class="%s"></i>' % ("o" if k < a else "") for k in range(b))


def im(nom, c=150):
    return '<img src="%s" style="width:%dpx;height:%dpx">' % (icone(nom, 2 * c, 2 * c), c, c)


def fus(t, c=96, grille=False):
    return '<img src="%s" style="width:%dpx;height:%dpx">' % (E.fus(t, grille, 2 * c), c, c)


def base():
    c = carte(d("maison"), "Maison", pts(2, 3), "Améliorer") + carte(d("cloture"), "Clôture", pts(2, 4), "Améliorer") + carte(d("garage"), "Bâtiments", pts(1, 2), "Ajouter") + carte(d("bouclier"), "Défense", "24", "Renforcer")
    page("1_ma_base", '<div class="cartes">%s</div>' % c, 1370, 260000, "Ma base")


def maison():
    g = lambda a, b: '<div style="text-align:center;width:220px"><div style="font-size:52px;font-weight:700;color:var(--ok)">+%s</div><div style="font-size:24px;color:var(--g)">%s</div></div>' % (a, b)  # noqa: E731
    c = '<div style="display:flex;align-items:center;justify-content:center;gap:54px"><div style="opacity:.5">%s</div>%s<div>%s</div></div>' % (d("maison", 210), d("fleche", 74, c="#e8c36a"), d("villa", 290))
    c += '<div style="display:flex;justify-content:center;gap:30px;margin:26px 0 38px">%s%s%s</div>' % (g(3, "étagères"), g(1, "table"), g(15, "places de fusible"))
    c += '<div class="bt gros">Améliorer&nbsp;&nbsp;%s</div>' % o(250000)
    page("2_maison", c, 960, 260000, "Grande maison")


def batiments():
    c = carte(d("garage"), "Garage", "une voiture", o(1750)) + carte(d("entrepot"), "Entrepôt", "beaucoup de place", o(11500)) + carte(d("atelier"), "Atelier", "quatre tables", o(10000)) + carte(d("fonderie"), "Fonderie", "fond les minerais", o(13500))
    page("3_batiments", '<div class="cartes">%s</div>' % c, 1370, 260000, "Ajouter un bâtiment")


def meuble():
    c = carte(im("rangement_petit"), "Petit", "54 cases", o(300)) + carte(im("rangement_moyen"), "Moyen", "108 cases", o(1800)) + carte(im("rangement_grand"), "Grand", "162 cases", o(2800))
    t = '<div style="display:flex;margin-top:26px;font-size:24px;justify-content:center;gap:16px"><div class="c" style="padding:13px 34px;border-color:var(--or);color:var(--or);font-weight:700">Caisse</div><div class="c" style="padding:13px 34px;color:var(--g)">Coffre-fort</div></div>'
    page("4_poser_un_meuble", '<div class="cartes">%s</div>%s' % (c, t), 1048, 11000, "Poser un rangement")


def rang(l, vides, grille=False):
    s = ""
    for t in l:
        v, _, c = E.FUS[t]
        s += '<div style="width:136px;height:170px;border:2px solid %s;background:%s;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:4px">%s<b style="font-size:26px;color:%s">%s</b></div>' % (
            "#6b2a27" if grille else c + "aa", "rgba(120,30,25,.22)" if grille else c + "22", fus(t, 100, grille), "#ff6b6b" if grille else "#eceef2", "grillé" if grille else "+%d" % v)
    s += '<div style="width:136px;height:170px;border:2px dashed #59606c;display:grid;place-items:center;font-size:64px;color:#8b93a1;font-weight:400">+</div>' * vides
    return '<div style="display:flex;gap:16px;justify-content:center">%s</div>' % s


def defense():
    c = '<div style="display:flex;align-items:center;justify-content:center;gap:30px;margin-bottom:36px">%s<div><div class="chif" style="color:var(--ok)">39</div></div></div>%s' % (d("bouclier", 130), rang(["gros", "moyen", "petit"], 1))
    c += '<div style="text-align:center;font-size:25px;color:var(--g);margin-top:22px">3 fusibles sur 42. Les autres se trouvent sur la carte.</div>'
    page("5_defense", c, 900, None, "Défense de la maison")


def grille():
    c = '<div style="display:flex;align-items:center;justify-content:center;gap:30px;margin-bottom:36px">%s<div class="chif" style="color:var(--am)">30</div></div>%s' % (d("bouclier", 130).replace("#5fd08a", "#e8b34a"), rang(["gros", "moyen", "petit"], 0, True))
    c += '<div class="bt gros" style="margin-top:38px">Tout réparer&nbsp;&nbsp;%s</div>' % o(1850)
    page("6_apres_un_raid", c, 900, 11000, "Tes fusibles ont grillé")


def raid():
    r, p = 150, 19 / 39
    tour = 2 * 3.14159 * r
    c = '<div style="display:flex;align-items:center;justify-content:center;gap:90px"><div style="position:relative;width:340px;height:340px"><svg width="340" height="340" style="transform:rotate(-90deg)"><circle cx="170" cy="170" r="%d" stroke="#262a33" stroke-width="22" fill="none"/><circle cx="170" cy="170" r="%d" stroke="#e3201b" stroke-width="22" fill="none" stroke-dasharray="%.1f %.1f"/></svg><div class="a" style="inset:0;display:grid;place-content:center;text-align:center"><div class="chif" style="font-size:110px">19</div><div style="font-size:24px;color:var(--g)">défense</div></div></div>' % (r, r, tour * p, tour)
    c += '<div style="text-align:center">%s<div style="font-size:30px;font-weight:700;margin-top:6px">7 s</div><div style="width:240px;height:12px;background:#262a33;margin:14px auto 0"><div style="width:42%%;height:100%%;background:var(--am)"></div></div><div style="font-size:24px;color:var(--g);margin-top:20px">Encore 3 après celui-ci</div></div></div>' % im("decodeur_gros", 190)
    c += '<div class="bt r gros" style="margin-top:42px">Poser le suivant&nbsp;&nbsp;·&nbsp;&nbsp;2 dans ton sac</div>'
    page("7_raid", c, 960, None, "Tu forces la maison")


if __name__ == "__main__":
    for f in (base, maison, batiments, meuble, defense, grille, raid):
        f()
