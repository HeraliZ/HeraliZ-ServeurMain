"""Les écrans du terrain de clan, en images fixes de 1920 x 1080 (maquettes/bases_1jan/v2_ecran_…png). Style des écrans de clan : verre, DM Sans, rouge du clan, or pour les prix.

    python maquettes/bases_1jan/outils/ecrans.py [terrain interieur boitier boitier_apres_raid boitier_raideur ameliorations]

Images des objets et de la maison : nos modèles et nos dessins (modeles.py, bases.py). Mise en page : une page web par écran, photographiée par Chrome."""
import os
import subprocess
import sys
import tempfile
from pathlib import Path

from bases import *  # noqa: F401,F403
from bases import AP, B, COTE, DEPENDANCES, MAISONS, MARGE, RACINE, TYPES, Volume, batir, contour, finir, terrain
from commun import SORTIE, Image
sys.path.insert(0, str(Path(__file__).resolve().parent))                # (un autre « planches » traîne dans les chemins du dépôt)
import planches as PL  # noqa: E402

TMP = Path(os.environ.get("HZ_ECRANS") or tempfile.mkdtemp(prefix="ecrans_"))        # HZ_ECRANS : garder les petites images d'un passage à l'autre
TMP.mkdir(parents=True, exist_ok=True)
POL = RACINE / "modules/noyau/src/client/resources/assets/heraliz_noyau/font"
CHROME = os.environ.get("HZ_CHROME", "google-chrome")
FUS = {"petit": (1, 100, "#5fc04a"), "moyen": (3, 500, "#e0b02c"), "gros": (5, 1250, "#d8483a"), "rare": (20, 5000, "#39a9e8")}

CSS = """
@font-face{font-family:DM;src:url(%s/dmsans_medium.ttf);font-weight:400}@font-face{font-family:DM;src:url(%s/dmsans_bold.ttf);font-weight:700}
:root{--r:#e3201b;--or:#e8c36a;--t:#eceef2;--g:#a3a9b5;--f:#7e8591;--l:#262a33;--ok:#5fd08a;--am:#e8b34a;--d:#ff6b6b;--b:#6fa8ff}
*{box-sizing:border-box;margin:0;padding:0}body{width:1920px;height:1080px;overflow:hidden;font-family:DM;color:var(--t);font-size:20px;background:#0b0c0f}
.fond{position:absolute;inset:-20px;background:url(fond.jpg) center/cover;filter:blur(7px) brightness(.42) saturate(.8)}
.pan{position:absolute;left:120px;top:60px;width:1680px;height:960px;background:rgba(13,15,20,.84);border:1px solid rgba(255,255,255,.10);border-top:2px solid var(--r)}
.tete{height:112px;margin:0 40px;display:flex;align-items:center;gap:26px;border-bottom:1px solid var(--l)}
.ban{width:58px;height:80px;background:linear-gradient(#e3201b,#7d1512);clip-path:polygon(0 0,100%% 0,100%% 100%%,50%% 82%%,0 100%%)}
h1{font-size:32px;font-weight:700}.sous{color:var(--g);font-size:19px;margin-top:5px}.dr{margin-left:auto;display:flex;gap:14px;align-items:center}
.solde{border:1px solid #343944;background:rgba(255,255,255,.03);padding:9px 16px;display:flex;gap:10px;align-items:center}.solde b{font-size:21px}
.p{display:inline-block;width:17px;height:17px;border-radius:50%%;background:radial-gradient(circle at 35%% 35%%,#ffe28a,#c8901f);box-shadow:inset 0 0 0 2px #8a5e12;vertical-align:-2px;margin-left:6px;flex:none}
.x{width:38px;height:38px;border:1px solid #343944;display:grid;place-items:center;color:var(--g)}
.ong{display:flex;gap:46px;margin:0 40px;height:56px;border-bottom:1px solid var(--l);align-items:center;letter-spacing:3px;color:var(--f);font-size:18px}.ong b{color:var(--t);height:56px;display:grid;align-items:center;border-bottom:3px solid var(--r)}
.lab{font-size:16px;letter-spacing:3px;color:var(--g);font-weight:700;text-transform:uppercase}.c{border:1px solid var(--l);background:rgba(255,255,255,.025)}.sel{border-color:rgba(232,195,106,.55);background:rgba(232,195,106,.06)}
.g{color:var(--g)}.f{color:var(--f)}.ok{color:var(--ok)}.am{color:var(--am)}.d{color:var(--d)}.or{color:var(--or)}
.bt{height:50px;display:flex;align-items:center;justify-content:center;font-weight:700;letter-spacing:2px;font-size:17px;padding:0 20px;background:var(--or);color:#1b1608;white-space:nowrap}.bt .p{margin-left:9px}.bt.v{background:none;border:1px solid #4a4f59;color:#d4d7dd}.bt.n{background:none;border:1px solid var(--l);color:var(--f)}.bt.r{background:var(--r);color:#fff}
.pips{display:flex;gap:5px}.pips i{width:26px;height:6px;background:#3a3f4a}.pips i.o{background:var(--or)}
.pied{position:absolute;left:40px;right:40px;bottom:0;height:58px;border-top:1px solid var(--l);display:flex;align-items:center;gap:30px;font-size:18px;color:var(--g)}.k{border:1px solid #555b66;padding:2px 9px;font-size:14px;font-weight:700;color:var(--t);margin-right:9px;letter-spacing:1px}
.corps{position:absolute;left:40px;right:40px;bottom:58px}.a{position:absolute}img{display:block}
""" % (POL.as_uri(), POL.as_uri())


def n(x):
    return f"{x:,}".replace(",", "\u202f")


def prix(x):
    return n(x) + '<span class="p"></span>'


# ------------------------------------------------------------------------------------------ images
_D = {}


def icone(nom, L=160, H=160, ray=None, yaw=24, pitch=18):
    """Objet de modeles.py, fond transparent ; rend le nom du fichier."""
    import modeles as MO
    import modeles_terrain as MT
    import apercu_meubles as AM
    f = TMP / ("%s_%d_%d.png" % (nom, L, H))
    if not f.exists():
        if not _D:
            _D.update(MO.fabriquer(False))
            _D.update(MO.fabriquer(False, MT.GROUPES))
        m, P = _D[nom]
        garde, AM.V.poser = AM.V.poser, lambda fond, im: im
        try:
            im = AM.image([(m.quads(), P.img)], yaw, pitch, L, H, ray=ray)
        finally:
            AM.V.poser = garde
        im = im if isinstance(im, Image.Image) else Image.fromarray(np.asarray(im).astype(np.uint8), "RGBA")
        im.save(f)
    return f.name


def fus(t, grille=False, c=64):
    return icone("fusible_" + t + ("_grille" if grille else ""), c, c, ray={"petit": 4.0, "moyen": 5.4, "gros": 7.8, "rare": 8.8}[t])


def vignette(nom, L=200, H=130):
    """Maison, dépendance, contour ou décor du serveur en petit, fond transparent (le ciel et l'herbe sont remplacés par le verre)."""
    f = TMP / ("v_%s_%d.jpg" % (nom.replace(":", "_"), L))
    if not f.exists():
        if nom.startswith("contour"):
            v = Volume(COTE, 20, COTE + 8, cave=1)
            v.boite(0, 0, 0, COTE - 1, 0, COTE + 7, "grass_block")
            c = contour(nom)
            if c.boitier_en:
                c.monter()
            v.coller(c, 0, 0, 0, 0)
            finir(v)
            b, la, ta = (9, 0, 28, 22, 5.5, 30), 197, 10
        elif nom.startswith("d:") or nom.startswith("crac:"):
            v = Volume(7, 5, 6, cave=1)
            v.boite(0, 0, 0, 6, 0, 5, "d:linoleum_gris")
            v.meuble(2, 1, 2, nom[2:], "south") if nom.startswith("d:") else v.pose(3, 1, 2, nom)
            finir(v)
            b, la, ta = ((1.8, 1, 2, 4.2, 3, 3), 205, 16) if nom.startswith("d:") else ((3, 1, 2, 4, 2.3, 3), 205, 24)
        else:
            v = batir(nom)
            b, la, ta = (0.5, 0, 0.5, v.larg + 1.5, 9 if nom in ("maison_2", "maison_3") else 5, v.prof + 1), 207, 20
        sc = AP.scene(v, rue=False, marge=30)
        AP.vue(sc, AP.cadrer(b, la, ta, 40, L / H, 1.0), la, ta, 3 * L, 3 * H, 40, 6000, 20, 1.5).convert("RGB").resize((2 * L, 2 * H), Image.LANCZOS).save(f, quality=93)
    return f.name


def fond(etat=3):
    f = TMP / "fond.jpg"
    if not f.exists():
        sc = AP.scene(terrain(etat), rue=False, marge=60)
        AP.vue(sc, (MARGE + 15.5, 2.9, MARGE + 40), 184, 2, 1920, 1080, 60, 6000, 20, 1.5).convert("RGB").save(f, quality=90)


def page(nom, corps, titre, sous, droite, onglets="", pied=""):
    fond()
    h = '<!doctype html><meta charset="utf-8"><style>%s</style><div class="fond"></div><div class="pan"><div class="tete"><div class="ban"></div><div><h1>%s</h1><div class="sous">%s</div></div><div class="dr">%s<div class="x">×</div></div></div>%s%s<div class="pied">%s</div></div>' % (
        CSS, titre, sous, droite, '<div class="ong">%s</div>' % onglets if onglets else "", corps, pied)
    f = TMP / (nom + ".html")
    f.write_text(h, encoding="utf8")
    s = SORTIE / ("v2_ecran_%s.png" % nom)
    subprocess.run([CHROME, "--headless=new", "--no-sandbox", "--disable-gpu", "--hide-scrollbars", "--allow-file-access-from-files", "--force-device-scale-factor=1", "--window-size=1920,1080",
                    "--user-data-dir=%s" % (TMP / "chrome"), "--screenshot=%s" % s, f.as_uri()], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    im = Image.open(s).convert("RGB").crop((0, 0, 1920, 1080))
    im.save(s, optimize=True)
    print(s.name, im.size, "%.1f Mo" % (s.stat().st_size / 1e6))


BANQUE = lambda x: '<div class="solde"><span class="g">Banque du clan</span><b>%s</b><span class="p" style="margin:0"></span></div>' % n(x)  # noqa: E731


def touches(*l):
    return "".join('<span><span class="k">%s</span>%s</span>' % q for q in l)


# ------------------------------------------------------------------------------------------ 1. le terrain
def terrain_():
    L, H = 800, 700
    t = terrain(2, arbres=False)
    la, ta, ch = 180, 62, 30
    m = MARGE
    oeil = AP.cadrer((m, 0, m, m + 31, 10, m + 30), la, ta, ch, L / H, .97)
    AP.vue(AP.scene(t, rue=False, marge=60), oeil, la, ta, L, H, ch, 6000, 160, 1.8).convert("RGB").save(TMP / "plan.jpg", quality=93)
    P = lambda x, y, z: PL.projeter((m + x, y, m + z), oeil, la, ta, ch, L, H)  # noqa: E731

    def zone(pts, c, plein=.0, tirets=False):
        return '<polygon points="%s" fill="%s" fill-opacity="%s" stroke="%s" stroke-width="3" %s/>' % (" ".join("%.1f,%.1f" % P(*q) for q in pts), c, plein, c, 'stroke-dasharray="11 8"' if tirets else "")

    def sol(x0, z0, x1, z1, y=1.05):
        return [(x0, y, z0), (x1, y, z0), (x1, y, z1), (x0, y, z1)]
    svg = zone(sol(9, 3, 22, 14, 9.9), "#e8c36a", .16) + zone(sol(0, 0, 31, 30, 5), "#a3a9b5", 0) + zone(sol(2, 18, 11, 27, 5.9), "#6fa8ff", .12) + zone(sol(20, 18, 29, 27), "#6fa8ff", .10, True)

    def etiq(x, y, z, a, b, c="#eceef2"):
        u, v = P(x, y, z)
        return '<div class="a" style="left:%dpx;top:%dpx;transform:translate(-50%%,-50%%);background:rgba(13,15,20,.88);border:1px solid rgba(255,255,255,.14);padding:6px 14px;text-align:center;white-space:nowrap"><b style="color:%s">%s</b><div class="g" style="font-size:16px">%s</div></div>' % (u, v, c, a, b)
    e = etiq(15.5, 9.5, 7, "Maison", "niveau 2", "#e8c36a") + etiq(6.5, 5.8, 22.5, "Garage", "emplacement gauche") + etiq(24.5, 1, 22.5, "Libre", "emplacement droit") + etiq(25.8, 5, .3, "Contour", "tôle")

    def pips(a, b):
        return '<div class="pips">%s</div>' % "".join('<i class="%s"></i>' % ("o" if k < a else "") for k in range(b))

    def gain(l):
        return "".join('<div style="display:flex;justify-content:space-between;padding:3px 0"><span class="g">%s</span><span>%s</span></div>' % (a, '<span class="f">%s</span> → <b class="ok">%s</b>' % (b, c) if b else '<b class="ok">%s</b>' % c) for a, b, c in l)
    r = '<div class="a c sel" style="left:840px;top:0;width:760px;height:308px;padding:20px 22px"><div style="display:flex;gap:20px"><img src="%s" style="width:230px;height:150px"><div style="flex:1"><div style="display:flex;justify-content:space-between;align-items:center"><span class="lab">Maison</span>%s</div><div style="font-size:27px;font-weight:700;margin:8px 0 8px">Renforcée <span class="f">→</span> <span class="or">Fortifiée</span></div>%s</div></div><div style="display:flex;gap:14px;align-items:center;margin-top:22px"><span class="g" style="flex:1;font-size:18px">Les fusibles ne sont pas fournis :<br>ils se trouvent sur la carte.</span><div class="bt">CONSTRUIRE · %s</div></div></div>' % (
        vignette("maison_3", 230, 150), pips(2, 3), gain([("Défense de départ", "15", "30"), ("Places de meubles", "11", "15"), ("Cases de fusibles", "27", "42"), ("Salle forte", "", "4 rangements à l'abri")]), prix(75000))
    r += '<div class="a c" style="left:840px;top:322px;width:760px;height:166px;padding:18px 22px;display:flex;gap:20px;align-items:center"><img src="%s" style="width:190px;height:124px"><div style="flex:1"><div style="display:flex;justify-content:space-between;align-items:center"><span class="lab">Contour</span>%s</div><div style="font-size:23px;font-weight:700;margin:7px 0 4px">Tôle <span class="f">→</span> <span class="or">Béton</span></div><div style="display:flex;align-items:center;gap:16px"><div class="g" style="flex:1;font-size:18px;line-height:1.4;white-space:nowrap">Barbelés, portail blindé<br>Le bâtir : %s</div><div class="bt v">DÉBLOQUER · %s</div></div></div></div>' % (
        vignette("contour_beton", 190, 124), pips(3, 4), prix(25000), prix(10000))
    dep = ""
    for k, (d, nom, p, etat) in enumerate((("garage", "Garage", 0, "posé"), ("entrepot", "Entrepôt", 5000, "libre"), ("atelier", "Atelier", 3750, "libre"), ("fonderie", "Fonderie", 8000, "verrou"))):
        s = {"posé": '<span class="ok">à gauche</span>', "libre": "<b>%s</b>" % prix(p), "verrou": '<span class="am" style="font-size:16px">débloquer %s</span>' % prix(p)}[etat]
        dep += '<div class="c" style="flex:1;padding:8px 8px 10px;%s"><img src="%s" style="width:100%%;height:66px;object-fit:cover;%s"><div style="font-weight:700;margin-top:7px">%s</div><div style="font-size:18px;margin-top:2px">%s</div></div>' % (
            "border-color:rgba(95,208,138,.5)" if etat == "posé" else "", vignette(d, 160, 90), "filter:brightness(.5) saturate(.4)" if etat == "verrou" else "", nom, s)
    r += '<div class="a c" style="left:840px;top:502px;width:760px;height:198px;padding:12px 14px"><div style="display:flex;justify-content:space-between"><span class="lab">Dépendances</span><span class="g" style="font-size:17px">1 sur 2 · choisis celle de droite</span></div><div style="display:flex;gap:10px;margin-top:8px;height:146px">%s</div></div>' % dep
    page("terrain", '<div class="corps" style="top:190px"><div class="a" style="left:0;top:0;width:%dpx;height:%dpx;border:1px solid var(--l)"><img src="plan.jpg"><svg class="a" style="inset:0" width="%d" height="%d">%s</svg>%s</div>%s</div>' % (L, H, L, H, svg, e, r),
         "Terrain du clan", "31 × 31 blocs", BANQUE(86000), "<b>TERRAIN</b><span>AMÉLIORATIONS</span>", touches(("CLIC", "Choisir"), ("CLIC ×2", "Confirmer un achat"), ("ÉCHAP", "Fermer")))


# ------------------------------------------------------------------------------------------ 2. l'intérieur
def interieur():
    L, H = 1010, 700
    v = batir("maison_3", False)
    la, ta, ch = 180, 88, 16
    oeil = AP.cadrer((1, 1, 1, 18, 2, 14.2), la, ta, ch, L / H, 1.0)
    AP.vue(AP.coupe(AP.scene(v, rue=False, marge=14).clair(9), 3), oeil, la, ta, L, H, ch, 6000, 90, 1.8).convert("RGB").save(TMP / "plan_int.jpg", quality=93)
    P = lambda x, z: PL.projeter((x, 1.1, z), oeil, la, ta, ch, L, H)  # noqa: E731
    occ = {"rangement": ["coffre_fort_grand", "coffre_fort_moyen", None, None, "rangement_grand", "rangement_moyen"], "etagere": ["etagere_moyenne", "armoire_securisee_moyenne", None, "etagere_grande", None], "etabli": ["d:etabli_outils", "d:etabli_outils"],
           "trousse": ["trousse"], "coeur": ["crac:coeur_clan"]}
    c, e, rang = {}, "", 0
    for q in v.places:
        t = q["type"]
        k = c[t] = c.get(t, 0) + 1
        if q["y"] > 4:
            continue
        xs, zs = [a for a, _ in q["cases"]], [b for _, b in q["cases"]]
        (x0, y0), (x1, y1) = P(min(xs) + .05, min(zs) + .05), P(max(xs) + .95, max(zs) + .95)
        o = occ[t][k - 1] if k <= len(occ[t]) else None
        col = "rgb(%d,%d,%d)" % TYPES[t][1]
        cible = t == "rangement" and k == 3
        st = "left:%.0fpx;top:%.0fpx;width:%.0fpx;height:%.0fpx;" % (x0, y0, x1 - x0, y1 - y0)
        if o:
            im = vignette(o, 120, 90) if ":" in o else icone(o, 120, 120)
            e += '<div class="a" style="%sbackground:rgba(20,23,29,.94);border:2px solid %s;overflow:hidden"><img src="%s" class="a" style="left:%s;top:%s;width:%s;height:%s;object-fit:%s"></div>' % (st, col, im, *(("0", "0", "100%", "100%", "cover") if ":" in o else ("3%", "3%", "94%", "94%", "contain")))
        else:
            e += '<div class="a" style="%sborder:%s;background:%s;display:grid;place-items:center;font-size:26px;font-weight:700;color:%s">%s</div>' % (
                st, "3px solid #5fd08a" if cible else "3px dashed " + col, "rgba(95,208,138,.35)" if cible else "rgba(13,15,20,.55)", "#5fd08a" if cible else col, "" if cible else "+")
        if cible:
            rang = ((x0 + x1) / 2, (y0 + y1) / 2)
    for x, z, t in ((4.5, 3.6, "Salle forte"), (13, 5.3, "Séjour"), (5, 9.6, "Atelier"), (9.5, 9.6, "Sas"), (13.6, 10.9, "Réserve")):
        a, b = P(x, z)
        e += '<div class="a" style="left:%dpx;top:%dpx;transform:translate(-50%%,-50%%);font-weight:700;font-size:18px;letter-spacing:1px;text-shadow:0 0 6px #000,0 0 3px #000,0 1px 2px #000">%s</div>' % (a, b, t)
    gx, gy = rang[0] + 30, rang[1] + 14
    e += '<div class="a" style="left:%dpx;top:%dpx;width:74px;height:74px;background:rgba(20,23,29,.9);border:2px solid #5fd08a;display:grid;place-items:center;box-shadow:0 8px 20px #000a"><img src="%s" style="width:66px"></div><svg class="a" style="left:%dpx;top:%dpx" width="30" height="38"><path d="M2 2v26l7-6 5 11 5-2-5-11h9z" fill="#fff" stroke="#111" stroke-width="2"/></svg>' % (gx - 20, gy - 20, icone("rangement_grand", 120, 120), gx + 34, gy + 34)

    # à droite : ce que le clan possède, puis la boutique
    def ligne(im, nom, s, d, sel=False, cov=False):
        return '<div class="c%s" style="display:flex;align-items:center;gap:14px;height:62px;padding:0 14px;margin-bottom:7px"><div style="width:58px;height:50px;display:grid;place-items:center;overflow:hidden"><img src="%s" style="max-width:58px;height:50px;object-fit:%s"></div><div style="flex:1;line-height:1.2"><b>%s</b><div class="g" style="font-size:16px">%s</div></div>%s</div>' % (" sel" if sel else "", im, "cover" if cov else "contain", nom, s, d)
    i = lambda o: icone(o, 120, 120)  # noqa: E731
    r = '<div class="lab" style="margin-bottom:10px">Dans la réserve du clan</div>' + ligne(i("rangement_grand"), "Rangement grand", "162 cases · 1 × 1", "<b>×1</b>", True) + ligne(i("etagere_grande"), "Étagère grande", "2 × 1", "<b>×2</b>")
    r += '<div class="lab" style="margin:18px 0 10px">Acheter un meuble</div><div style="display:flex;border:1px solid #343944;margin-bottom:9px;font-size:16px;text-align:center"><div style="flex:1;padding:8px 0;background:rgba(232,195,106,.13)">Rangements</div><div class="g" style="flex:1;padding:8px 0;border-left:1px solid #343944">Étagères</div><div class="g" style="flex:1;padding:8px 0;border-left:1px solid #343944">Autres</div></div>'
    for o, a, s, p in (("rangement_petit", "Rangement petit", "54 cases", 200), ("rangement_moyen", "Rangement moyen", "108 cases", 1450), ("rangement_grand", "Rangement grand", "162 cases", 2250), ("coffre_fort_petit", "Coffre-fort petit", "serrure de sécurité", 1600), ("coffre_fort_moyen", "Coffre-fort moyen", "serrure de sécurité", 3400)):
        r += ligne(i(o), a, s, "<b>%s</b>" % prix(p))
    r += ligne(i("coffre_fort_grand"), '<span class="f">Coffre-fort grand</span>', "à débloquer dans Améliorations", '<span class="am" style="font-size:17px">%s</span>' % prix(7500))
    tot = "".join('<div style="display:flex;align-items:center;gap:7px"><i style="width:13px;height:13px;background:rgb(%d,%d,%d)"></i><span class="g">%s</span><b>%s</b></div>' % (*TYPES[t][1], a, b) for t, a, b in (("rangement", "Rangements", "5/7"), ("etagere", "Étagères", "3/5"), ("etabli", "Établis", "3/3"), ("trousse", "Trousse", "1/1"), ("coeur", "Cœur", "1/1")))
    page("interieur", '<div class="corps" style="top:134px"><div class="a" style="left:0;top:0;display:flex;height:42px;border:1px solid #343944;font-size:18px"><div style="padding:0 24px;display:grid;place-items:center;background:rgba(227,32,27,.22)">Rez-de-chaussée</div><div class="g" style="padding:0 24px;display:grid;place-items:center;border-left:1px solid #343944">Étage</div></div><div class="a" style="left:330px;top:0;height:42px;width:680px;display:flex;justify-content:space-between;align-items:center;font-size:16px">%s</div>'
         '<div class="a" style="left:0;top:56px;width:%dpx;height:%dpx;border:1px solid var(--l);overflow:hidden"><img src="plan_int.jpg">%s</div><div class="a" style="left:1044px;top:0;width:556px">%s</div></div>' % (tot, L, H, e, r),
         "Intérieur", "Maison 3, fortifiée", BANQUE(11000), "", touches(("GLISSER", "Poser un meuble"), ("CLIC DROIT", "Ranger un meuble vide"), ("ÉCHAP", "Fermer")))


# ------------------------------------------------------------------------------------------ 3. le boîtier
def cases_(l, total, h=116):
    """Grille de 14 colonnes : l = fusibles posés, None = case libre. Une case libre est une prise calme, pas une alerte."""
    o = ""
    for k in range(total):
        q = l[k] if k < len(l) else None
        if q:
            t, g = q
            b = FUS[t][2]
            o += '<div style="position:relative;border:1px solid %s;border-bottom:3px solid %s;background:linear-gradient(rgba(255,255,255,.02),%s);display:grid;place-items:center"><img src="%s" style="width:80px;height:80px"><span class="a" style="right:6px;top:3px;font-size:17px;font-weight:700;color:%s">%s</span></div>' % (
                "#6b2a27" if g else b + "88", "#6b2a27" if g else b, "rgba(120,30,25,.20)" if g else b + "2e", fus(t, g, 80), "#ff6b6b" if g else "#eceef2", "0" if g else "+%d" % FUS[t][0])
        else:
            o += '<div style="border:1px solid rgba(255,255,255,.055);background:rgba(255,255,255,.012);display:grid;place-items:center"><div style="width:16px;height:44px;border:1px solid rgba(255,255,255,.09);border-width:5px 1px"></div></div>'
    return '<div style="display:grid;grid-template-columns:repeat(%d,1fr);grid-auto-rows:%dpx;gap:7px">%s</div>' % (11 if total == 42 else 9, h, o)


def chiffre(t, v, s, col="var(--t)"):
    return '<div class="c" style="padding:16px 20px"><div class="lab">%s</div><div style="font-size:46px;font-weight:700;line-height:1.15;color:%s">%s</div><div class="g" style="font-size:17px;line-height:1.3">%s</div></div>' % (t, col, v, s)


def alarmes(l):
    o = ""
    for nom, e, c in l:
        o += '<div style="display:flex;align-items:center;gap:12px;height:54px;border-top:1px solid var(--l)"><img src="%s" style="width:44px;%s"><span style="flex:1">%s</span><span style="color:%s;font-size:18px">%s</span></div>' % (icone("alarme", 90, 90), "filter:grayscale(1) brightness(.5)" if c == "f" else "", nom, {"ok": "#5fd08a", "f": "#7e8591", "d": "#ff6b6b"}[c], e)
    return '<div class="c" style="padding:14px 20px 4px"><div class="lab" style="margin-bottom:8px">Alarmes</div>%s</div>' % o


def sac(l):
    o = ""
    for t, k, s in l:
        o += '<div class="c" style="flex:1;display:flex;align-items:center;gap:12px;padding:10px 14px;height:96px"><img src="%s" style="width:66px;%s"><div style="flex:1;line-height:1.3"><b style="font-size:22px">+%d</b> <span class="g">%s</span><div style="font-size:16px">%s</div></div></div>' % (fus(t, False, 80), "" if k else "filter:brightness(.55)", FUS[t][0], "×%d dans ton sac" % k if k else "", s)
    return '<div style="display:flex;gap:10px">%s</div>' % o


CARTE = '<span class="am">À trouver sur la carte</span>'


def boitier():
    g = [("gros", False), ("moyen", False), ("petit", False)]
    c = '<div class="corps" style="top:134px"><div class="a" style="left:0;top:0;width:1170px"><div style="display:flex;justify-content:space-between;align-items:baseline;margin-bottom:12px"><span class="lab">Collection de fusibles</span><span class="g"><b style="color:var(--t)">3 fusibles</b> · encore de la place pour ceux que tu trouveras</span></div>%s<div class="lab" style="margin:22px 0 12px">Ajouter un fusible</div>%s</div>' % (
        cases_(g, 42), sac([("petit", 2, "<span class='g'>ou acheter</span> <b>%s</b>" % prix(1000)), ("moyen", 0, CARTE), ("gros", 1, CARTE), ("rare", 0, CARTE)]))
    c += '<div class="a" style="left:1204px;top:0;width:396px;display:grid;gap:12px">%s%s%s<div class="bt v">GÉRER LES ALARMES</div></div></div>' % (
        chiffre("Défense", "39", "30 pour la maison, 9 pour les fusibles", "#5fd08a"), chiffre("Pour la forcer", "8 gros décodeurs", "1 min 36 s, ou 39 petits en 7 min 48 s").replace("font-size:46px;font-weight:700;line-height:1.15;color:var(--t)", "font-size:36px;font-weight:700;line-height:1.3;color:var(--t)"), alarmes([("Tout le clan", "en marche", "ok"), ("Sirène", "en marche", "ok"), ("Troisième alarme", "place libre", "f")]))
    page("boitier", c, "Boîtier de la maison", "Maison 3 · 42 cases", BANQUE(11000), "", touches(("GLISSER", "Poser un fusible"), ("CLIC DROIT", "Reprendre un fusible"), ("ÉCHAP", "Fermer")))


def boitier_apres_raid():
    l = ["rare", "gros", "moyen", "moyen", "petit"]
    tot = sum(FUS[t][1] for t in l)
    lig = ""
    for t in l:
        lig += '<div class="c" style="flex:1;padding:10px 10px 12px;text-align:center"><img src="%s" style="width:74px;margin:0 auto"><div style="margin:4px 0 9px"><b>+%d</b> <span class="d">grillé</span></div><div class="bt v" style="height:44px;font-size:15px;letter-spacing:1px;padding:0 6px">RÉPARER · %s</div></div>' % (fus(t, True, 80), FUS[t][0], prix(FUS[t][1]))
    c = '<div class="corps" style="top:134px"><div class="a" style="left:0;top:0;width:1170px"><div style="display:flex;justify-content:space-between;align-items:baseline;margin-bottom:12px"><span class="lab">Collection de fusibles</span><span class="g"><b class="d">5 fusibles grillés</b> · ils sont toujours à toi</span></div>%s<div class="lab" style="margin:18px 0 10px">À réparer</div><div style="display:flex;gap:10px">%s</div></div>' % (cases_([(t, True) for t in l], 42, 108), lig)
    c += '<div class="a" style="left:1204px;top:0;width:396px;display:grid;gap:12px">%s%s%s<div class="bt" style="height:60px">TOUT RÉPARER · %s</div></div></div>' % (
        chiffre("Défense", "30", "La maison seule. 62 une fois tout réparé", "#e8b34a"), chiffre("Forcé il y a 12 min", "Portes refermées", "Un fusible grillé compte 0 jusqu'à sa réparation.").replace("font-size:46px", "font-size:36px"), alarmes([("Tout le clan", "a sonné", "d"), ("Sirène", "a sonné", "d"), ("Troisième alarme", "place libre", "f")]), prix(tot))
    page("boitier_apres_raid", c, "Boîtier de la maison", "Maison 3 · 42 cases", BANQUE(11000), "", touches(("CLIC", "Réparer"), ("ÉCHAP", "Fermer")))


def boitier_raideur():
    barre = lambda a, c, h=16: '<div style="height:%dpx;background:#262a33;margin-top:10px"><div style="height:100%%;width:%d%%;background:%s"></div></div>' % (h, a, c)  # noqa: E731
    c = '<div class="corps" style="top:134px"><div class="a" style="left:0;top:0;width:1170px"><div style="display:flex;justify-content:space-between;align-items:baseline;margin-bottom:12px"><span class="lab">Fusibles en face de toi</span><span class="g">ils ne grillent que si la porte cède</span></div>%s' % cases_([("gros", False), ("moyen", False), ("petit", False)], 42)
    d = ""
    for k in range(8):
        a, b, col = (100, "posé", "#5fd08a") if k < 4 else (62, "7 s", "#e8b34a") if k == 4 else (0, "", "#262a33")
        d += '<div class="c" style="flex:1;padding:9px 8px;text-align:center;%s">%s<div style="font-size:16px;color:%s;height:22px;margin-top:3px">%s</div>%s</div>' % ("border-color:rgba(232,179,74,.6)" if k == 4 else "", '<img src="%s" style="width:72px;margin:0 auto">' % icone("decodeur_gros", 90, 90) if k < 5 else '<div style="height:72px;display:grid;place-items:center;color:#4a4f59;font-size:30px">%d</div>' % (k + 1), col, b, barre(a, col, 6))
    c += '<div style="display:flex;justify-content:space-between;align-items:baseline;margin:20px 0 10px"><span class="lab">Tes décodeurs</span><span class="g">2 encore dans ton sac, il en manque 1</span></div><div style="display:flex;gap:8px">%s</div></div>' % d
    c += '<div class="a" style="left:1204px;top:0;width:396px;display:grid;gap:12px"><div class="c" style="padding:16px 20px 20px"><div class="lab">Défense</div><div style="font-size:46px;font-weight:700;line-height:1.15"><span class="am">19</span> <span class="f" style="font-size:28px">sur 39</span></div>%s</div>%s<div class="c" style="padding:16px 20px;border-color:rgba(227,32,27,.6);background:rgba(227,32,27,.10)"><div class="lab d">Alarme déclenchée</div><div style="margin-top:7px;line-height:1.35">Le clan est prévenu.</div></div><div class="bt r" style="height:60px">POSER UN DÉCODEUR</div></div></div>' % (
        barre(49, "#e8b34a"), chiffre("Encore", "43 s", "7 s, puis 3 décodeurs à 12 s"))
    page("boitier_raideur", c, "Boîtier ennemi", "Maison 3 · 42 cases · 3 fusibles", '<div class="solde"><span class="g">Gros décodeurs</span><b>2</b></div>', "", touches(("ESPACE", "Poser un décodeur"), ("ÉCHAP", "Abandonner")))


# ------------------------------------------------------------------------------------------ 4. les améliorations
def ameliorations():
    T3, A3 = ("petit", "moyen", "grand"), ("petite", "moyenne", "grande")
    ok, dispo, non = 0, 1, 2
    gauche = [("Maison", [("Titre de terrain", [("titre_1", "Terrain 1", 2500, ok), ("titre_2", "Terrain 2", 10000, ok), ("titre_3", "Terrain 3", 50000, ok)]),
                          ("Maison", [("maison_1", "Abri", 0, ok), ("maison_2", "Renforcée", 10000, ok), ("maison_3", "Fortifiée", 25000, ok)])]),
              ("Contour", [("", [("contour_bois", "Bois", 0, ok), ("contour_grillage", "Grillage", 1250, ok), ("contour_tole", "Tôle", 5000, ok), ("contour_beton", "Béton", 10000, dispo)])]),
              ("Dépendances", [("=", [("garage", "Garage", 500, ok), ("entrepot", "Entrepôt", 6500, ok), ("atelier", "Atelier", 6250, ok), ("fonderie", "Fonderie", 8000, dispo)])]),
              ("Sécurité", [("", [("alarme", "Sirène", 750, ok), ("alarme", "Alerte chef", 1250, ok), ("alarme", "Alerte clan", 2500, dispo), ("cle", "Passe-partout", 2500, dispo)]), ("=", [("fus", "", 0, dispo)])])]
    droite = [("Rangements", [("Rangement", [("rangement_" + t, t.capitalize(), p, e) for t, p, e in zip(T3, (750, 1500, 2500), (ok, ok, ok))]), ("Coffre-fort", [("coffre_fort_" + t, t.capitalize(), p, e) for t, p, e in zip(T3, (2500, 5000, 7500), (ok, ok, dispo))]),
                              ("Étagère", [("etagere_" + t, t.capitalize(), p, e) for t, p, e in zip(A3, (600, 1250, 2250), (ok, ok, ok))]), ("Armoire sécurisée", [("armoire_securisee_" + t, t.capitalize(), p, e) for t, p, e in zip(A3, (2000, 4500, 6500), (ok, dispo, non))]),
                              ("=", [("d:etabli_outils", "Établi", 250, ok), ("trousse", "Trousse", 250, ok)])])]

    def noeud(q, w, sel):
        ic, nom, p, e = q
        if ic == "fus":
            return '<div style="display:flex;align-items:center;gap:6px;height:44px;font-size:17px">%s<span style="margin-left:8px"><b>Fusibles</b> <span class="g">: +1 à</span> %s<span class="g">, sans déblocage. Les autres :</span> <span class="am">à trouver sur la carte</span></span></div>' % (
                "".join('<img src="%s" style="width:34px">' % fus(t, False, 80) for t in FUS), prix(1000))
        if ic.startswith("titre"):
            im = '<div style="width:52px;height:60px;display:grid;place-items:center;border:2px solid %s;font-size:25px;font-weight:700;color:%s">%s</div>' % (("#5fd08a55", "#5fd08a") [0:1][0] if e == ok else "#e8c36a88", "#5fd08a" if e == ok else "#e8c36a", ic[-1])
        elif ic == "cle":
            im = '<svg width="48" height="48" viewBox="0 0 58 58"><g fill="none" stroke="#c9b183" stroke-width="5"><circle cx="18" cy="20" r="10"/><path d="M26 27l22 22M40 41l6-6M34 35l5-5"/></g></svg>'
        elif ic in MAISONS or ic in DEPENDANCES or ic.startswith("contour") or ":" in ic:
            im = '<img src="%s" style="width:76px;height:66px;object-fit:cover">' % vignette(ic, 150, 130)
        else:
            im = '<img src="%s" style="width:68px;height:68px">' % icone(ic, 140, 140)
        s = '<span class="ok">acquis</span>' if e == ok else '<b class="or">%s</b>' % prix(p) if e == dispo else '<span class="f">%s</span>' % prix(p)
        return '<div class="c%s" style="width:%dpx;height:86px;display:flex;align-items:center;gap:%dpx;padding:0 8px;%s%s"><div style="width:%dpx;display:grid;place-items:center;flex:none">%s</div><div style="line-height:1.3;white-space:nowrap"><b style="font-size:18px">%s</b><div style="font-size:17px">%s</div></div></div>' % (
            " sel" if sel else "", w, 4 if ic == "cle" else 10, "border-color:rgba(95,208,138,.32);" if e == ok else "border-color:rgba(232,195,106,.45);" if e == dispo else "", "box-shadow:0 0 0 2px #e8c36a;" if sel else "", 50 if ic == "cle" else 76, '<div style="%s">%s</div>' % ("opacity:.45" if e == non else "", im), nom, s)

    def colonne(groupes, w):
        o = ""
        for g, chaines in groupes:
            o += '<div style="display:flex;align-items:center;gap:14px;margin:0 0 7px"><span class="lab" style="color:var(--t)">%s</span><div style="height:1px;flex:1;background:var(--l)"></div></div>' % g
            for t, l in chaines:
                trait = lambda a, b: '<div style="width:16px;height:3px;background:%s;align-self:center"></div>' % ("#5fd08a88" if b[3] == ok else "#e8c36a88" if b[3] == dispo else "#3a3f4a")  # noqa: E731
                s = ""
                for k, q in enumerate(l):
                    s += ("" if not k else '<div style="width:16px"></div>' if t == "=" or q[0] == "cle" else trait(l[k - 1], q)) + noeud(q, w, q[0] == "contour_beton")
                tit = '<div class="g" style="font-size:16px;margin-bottom:3px">%s</div>' % t if t not in ("", "=") and len(chaines) > 1 else ""
                o += '<div style="margin-bottom:%dpx">%s<div style="display:flex">%s</div></div>' % (11, tit, s)
        return o
    det = '<div class="c sel" style="display:flex;align-items:center;gap:20px;padding:14px 18px;margin-top:8px"><div style="flex:1;line-height:1.35"><b style="font-size:22px">Contour en béton</b><div class="g" style="font-size:17px">Mur haut, barbelés, portail blindé.<br>Ensuite, le bâtir coûte %s</div></div><div class="bt">DÉBLOQUER · %s</div></div>' % (prix(25000), prix(10000))
    page("ameliorations", '<div class="corps" style="top:182px"><div class="a" style="left:0;top:0;width:850px">%s</div><div class="a" style="left:890px;top:0;width:710px">%s%s</div></div>' % (colonne(gauche, 198), colonne(droite, 222), det),
         "Terrain du clan", "Un déblocage se paie une fois, pour tout le clan", BANQUE(86000), "<span>TERRAIN</span><b>AMÉLIORATIONS</b>", touches(("CLIC", "Choisir"), ("CLIC ×2", "Débloquer"), ("ÉCHAP", "Fermer")))


TOUS = {"terrain": terrain_, "interieur": interieur, "boitier": boitier, "boitier_apres_raid": boitier_apres_raid, "boitier_raideur": boitier_raideur, "ameliorations": ameliorations}
if __name__ == "__main__":
    for k in sys.argv[1:] or TOUS:
        TOUS[k]()
