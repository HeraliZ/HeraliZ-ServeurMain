"""L'écran du créateur, version 2 : maquette HTML (style des écrans de clan), vignettes et personnage rendus par notre moteur."""
from planches2 import *

VOIX = RACINE / "modules/voix/src/client/resources/assets/caracrea/textures/gui/createur"
PEAUX = [(247, 224, 208), (241, 211, 189), (232, 196, 170), (222, 184, 152), (210, 170, 136), (196, 156, 118), (182, 137, 100), (160, 114, 78), (140, 96, 64), (116, 78, 52), (92, 60, 40), (66, 42, 30)]
CHEV = [(24, 22, 24), (42, 36, 36), (62, 42, 32), (92, 62, 42), (120, 78, 50), (150, 106, 70), (172, 136, 86), (208, 176, 110), (232, 220, 190), (210, 150, 100), (140, 62, 36), (168, 74, 40), (200, 100, 50), (140, 140, 140), (225, 225, 222), (60, 90, 170), (220, 110, 160), (70, 140, 90), (120, 70, 160)]
TISSU = [(28, 28, 30), (58, 60, 64), (120, 122, 126), (176, 178, 182), (236, 236, 232), (226, 214, 186), (40, 52, 84), (70, 96, 140), (130, 165, 200), (96, 104, 64), (56, 88, 56), (176, 160, 120), (104, 74, 48), (110, 36, 46), (170, 46, 40), (210, 110, 40), (200, 160, 50), (90, 60, 120), (220, 130, 160)]
LUM = {**JOUR2, "contre": (.30, .26, .17)}
D = TRAVAIL / "ecran"

CSS = """
@font-face{font-family:DM;src:url(POL/dmsans_medium.ttf);font-weight:500} @font-face{font-family:DM;src:url(POL/dmsans_bold.ttf);font-weight:700}
*{box-sizing:border-box;margin:0;padding:0} body{font:500 22px DM;color:#efe9da;width:LWpx;height:LHpx;overflow:hidden;background:#111}
.fond{position:absolute;inset:0;background:url(FOND) center/cover} .fond:after{content:"";position:absolute;inset:0;background:radial-gradient(60% 75% at 47% 50%,rgba(10,12,16,.05),rgba(10,12,16,.62))}
.verre{position:absolute;background:rgba(13,15,21,.86);border:1px solid rgba(255,255,255,.17)}
.tete{left:0;right:0;top:0;border-width:0 0 1px;border-top:3px solid #6b9bf2;background:linear-gradient(90deg,rgba(40,62,104,.92),rgba(13,15,21,.88) 60%)}
.ong{position:absolute;display:flex} .ong span{letter-spacing:.12em;color:#a9a79f;position:relative;white-space:nowrap} .ong .on{color:#fff8e6} .ong .on:after{content:"";position:absolute;left:-6px;right:-3px;bottom:-15px;height:5px;background:#6b9bf2}
.sec{display:flex;align-items:center;letter-spacing:.12em;color:#b7b4ab;white-space:nowrap} .sec:after{content:"";flex:1;height:1px;background:rgba(255,255,255,.2);margin:0 14px} .sec b{order:2;letter-spacing:0;color:#fff8e6}
.gr{display:grid} .v{position:relative;background:rgba(255,255,255,.055);border:1px solid rgba(255,255,255,.12);overflow:hidden} .v img{display:block;width:100%;object-fit:cover} .v p{text-align:center;color:#cfcabd;white-space:nowrap}
.v.on{border:3px solid #6b9bf2;background:linear-gradient(rgba(75,115,190,.50),rgba(50,80,145,.35))} .v.on p{color:#fff;font-weight:700} .v.sur{border-color:rgba(255,255,255,.55);background:rgba(255,255,255,.12)}
.coche{position:absolute;right:6px;top:6px;width:26px;height:26px;background:#6b9bf2;display:grid;place-items:center} .past{display:flex;flex-wrap:wrap} .past i{border-radius:50%;box-shadow:inset 0 0 0 1px rgba(255,255,255,.22)} .past i.on{box-shadow:0 0 0 3px #14171f,0 0 0 6px #fff}
.bt{position:absolute;display:flex;align-items:center;justify-content:center;gap:14px;background:rgba(13,15,21,.88);border:1px solid rgba(255,255,255,.22);white-space:nowrap} .or{background:linear-gradient(#f2cf7c,#d9ab4c);color:#1c160a;font-weight:700;letter-spacing:.14em;border-color:#f7dfa0}
.croix{position:absolute;display:grid;place-items:center;border:1px solid rgba(255,255,255,.35);background:rgba(255,255,255,.06)} svg{display:block}
"""
DE = '<svg width="K" height="K" viewBox="0 0 24 24"><rect x="2" y="2" width="20" height="20" rx="3" fill="#efe9da"/><g fill="#14171f"><circle cx="7.5" cy="7.5" r="2"/><circle cx="16.5" cy="7.5" r="2"/><circle cx="12" cy="12" r="2"/><circle cx="7.5" cy="16.5" r="2"/><circle cx="16.5" cy="16.5" r="2"/></g></svg>'
FL = lambda s, k=26: f'<svg width="{k}" height="{k}" viewBox="0 0 24 24"><path d="M{15 if s < 0 else 9},4 L{7 if s < 0 else 17},12 L{15 if s < 0 else 9},20" fill="none" stroke="#efe9da" stroke-width="3"/></svg>'
RET = '<svg width="26" height="26" viewBox="0 0 24 24"><path d="M4,9 H14 a6,6 0 0 1 0,12 H8 M9,3.5 L3.5,9 L9,14.5" fill="none" stroke="#efe9da" stroke-width="2.6"/></svg>'
COCHE = '<div class="coche"><svg width="18" height="18" viewBox="0 0 24 24"><path d="M4,12 L10,18 L20,6" fill="none" stroke="#fff" stroke-width="4"/></svg></div>'
CROIX = '<svg width="18" height="18" viewBox="0 0 24 24"><path d="M4,4 L20,20 M20,4 L4,20" stroke="#efe9da" stroke-width="3.4"/></svg>'


def im_(nom, V, w, h, *a, **k):
    f = D / f"{nom}.png"
    D.mkdir(parents=True, exist_ok=True)
    rendre2(V, w, h, *a, lum=LUM, **k).save(f)
    return f.as_uri()


def pastilles(cs, on, t, e):
    return f'<div class="past" style="gap:{e}px">' + "".join(f'<i class="{"on" if i == on else ""}" style="width:{t}px;height:{t}px;background:rgb{c}"></i>' for i, c in enumerate(cs)) + "</div>"


def grille(L, on, cols, hi, police, g=10, sur=None, noms=True):
    s = f'<div class="gr" style="grid-template-columns:repeat({cols},1fr);gap:{g}px">'
    for i, (n, u) in enumerate(L):
        s += f'<div class="v {"on" if i == on else "sur" if i == sur else ""}"><img src="{u}" height="{hi}">' + (COCHE if i == on and noms else "") + (f'<p style="font-size:{police}px;padding:1px 0 6px">{n}</p>' if noms else "") + "</div>"
    return s + "</div>"


def page(nom, W, H, corps):
    css = CSS.replace("POL", POL.as_uri()).replace("LW", str(W)).replace("LH", str(H)).replace("FOND", (VOIX / "clairiere_floue.png").as_uri())
    f = D / f"{nom}.png"
    chromium(f"<!doctype html><meta charset=utf-8><style>{css}</style><body>{corps}", str(f), W, H, False)
    return Image.open(f).convert("RGBA")


ONG = ["Visage", "Cheveux et barbe", "Haut", "Bas", "Chaussures", "Détails"]


def grand(nom, actif, perso, droite, gauche, hasard, vues):
    o = '<div class="fond"></div>' + f'<img src="{perso}" style="position:absolute;left:{485 if actif == 1 else 500}px;top:118px">'
    o += '<div class="verre tete" style="height:118px"></div><div style="position:absolute;left:52px;top:18px;font:700 30px DM">Création du personnage</div>'
    o += '<div class="ong" style="left:56px;top:72px;gap:62px;font-size:21px">' + "".join(f'<span class="{"on" if i == actif else ""}">{t.upper()}</span>' for i, t in enumerate(ONG)) + "</div>"
    o += f'<div class="croix" style="right:44px;top:32px;width:44px;height:44px">{CROIX}</div>'
    o += f'<div class="verre" style="left:44px;top:158px;width:440px;height:782px;padding:26px 28px">{gauche}</div>'
    o += f'<div class="verre" style="right:44px;top:158px;width:640px;height:782px;padding:26px 28px">{droite}</div>'
    o += f'<div class="bt" style="left:44px;top:966px;width:262px;height:66px">{DE.replace("K", "26")}{hasard}</div><div class="bt" style="left:320px;top:966px;width:240px;height:66px">{DE.replace("K", "26")}Tout au hasard</div>'
    for x, c in ((770, FL(-1)), (846, FL(1)), (922, RET)):
        o += f'<div class="bt" style="left:{x}px;top:966px;width:66px;height:66px">{c}</div>'
    o += '<div class="bt or" style="right:44px;top:966px;width:640px;height:66px;font-size:25px">VALIDER</div>'
    o += '<div style="position:absolute;left:600px;top:1041px;width:560px;text-align:center;font-size:18px;color:#d9d4c6;text-shadow:0 1px 3px #000">Glisser pour tourner, molette pour zoomer</div>'
    return page(nom, 1920, 1080, o)


def petit(nom, actif, perso, droite, hasard):
    o = '<div class="fond"></div>' + f'<img src="{perso}" style="position:absolute;left:0;top:52px">'
    o += '<div class="verre tete" style="height:52px"></div><div class="ong" style="left:24px;top:14px;gap:25px;font-size:14px">' + "".join(f'<span class="{"on" if i == actif else ""}">{t.upper()}</span>' for i, t in enumerate(ONG)) + "</div>"
    o += f'<div class="croix" style="right:16px;top:12px;width:30px;height:30px">{CROIX}</div>'
    o += f'<div class="verre" style="right:16px;top:68px;width:452px;height:398px;padding:14px 16px;font-size:15px">{droite}</div>'
    o += f'<div class="bt" style="left:16px;top:480px;width:172px;height:44px;font-size:15px;gap:9px">{DE.replace("K", "18")}{hasard}</div>'
    for x, c in ((208, FL(-1, 18)), (260, FL(1, 18)), (312, RET.replace('"26"', '"18"'))):
        o += f'<div class="bt" style="left:{x}px;top:480px;width:44px;height:44px">{c}</div>'
    return page(nom, 960, 540, o + '<div class="bt or" style="right:16px;top:480px;width:452px;height:44px;font-size:17px">VALIDER</div>')


def planche_createur():
    base = {**P1, "haut": "henley", "c1": "marine", "bas": "cargo", "c3": "kaki", "coupe": "decoiffe", "cheveux": "#784e32", "barbe": "courte", "oreilles": True}
    V = personnage2(base)
    # vignettes des coupes
    C = [k for k in ("rase", "degrade", "decoiffe", "banane", "afro", "locks", "milong", "carre", "queue", "tresses", "chignon")]
    tete_v = lambda p, n, w, h, yaw=-26, **k: im_(n, tete_complete(p, p["coupe"]) + torse(p), w, h, yaw, 6, k.get("cadre", 18.6), k.get("centre", (0, -4.9, 0)))
    coupes = [("Chauve", tete_v({**base, "coupe": None}, "v_chauve", 272, 352))] + [(NOMS[k].replace("Carré à frange", "Carré").replace("Queue de cheval", "Queue").replace("Court d", "D"), tete_v({**base, "coupe": k}, f"v_{k}", 272, 352, -48 if k == "queue" else -26)) for k in C]
    barbes = [(n, im_(f"b_{i}", tete({**base, "barbe": b}) + (barbe_pleine(tch(base["cheveux"]), lo) if b == "pleine" else []), 240, 180, -16, 3, 7.4, (0, -2.0, 0))) for i, (n, b, lo) in enumerate((("Aucune", None, 0), ("Trois jours", "courte", 0), ("Moustache", "moustache", 0), ("Bouc", "bouc", 0), ("Courte", "pleine", .1), ("Fournie", "pleine", 1.1)))]
    vues = lambda p, n, cadre, c: [(t, im_(f"{n}_{i}", personnage2(p), 240, 200, yaw, 5, cadre, c)) for i, (t, yaw) in enumerate((("Face", 0), ("Profil", -90), ("Dos", 180)))]
    sec = lambda t, v, mt=0, mb=16: f'<div class="sec" style="margin:{mt}px 0 {mb}px;font-size:19px">{t.upper()}<b style="font-size:19px">{v}</b></div>'
    vt = vues(base, "vue_t", 14.5, (0, -4.4, 0))
    g = sec("Couleur", "Châtain") + pastilles(CHEV, 4, 40, 17) + sec("Barbe", "Trois jours", 30) + grille(barbes, 1, 3, 86, 16) + sec("Vues", "", 26, 12) + grille(vt, -1, 3, 98, 16)
    A = grand("a", 1, im_("p_a", V, 900, 850, -20, 4, 23.5, (0, -1.6, 0)), sec("Coupe", "Court décoiffé") + grille(coupes, 3, 4, 178, 18, 12, sur=8), g, "Cheveux au hasard", None)
    # vêtements
    b2 = {**P2, "coupe": "queue", "haut": "veste", "c1": "foret", "c2": "creme"}
    H = [("tshirt", {}), ("colv", {}), ("debardeur", {}), ("henley", {}), ("raye", dict(c2="#ecebe5")), ("polo", {}), ("chemise", {}), ("carreaux", {}), ("camo", dict(c2="noir")), ("pull", {}), ("sweat", {}), ("veste", {})]
    hauts = []
    for k, e in H:
        p = {**b2, "haut": k, "ceinture": True, **e}
        hauts.append((NOMS_HAUTS[k].replace("Chemise à carreaux", "Carreaux").replace("T-shirt camouflage", "Camouflage").replace("Sweat à capuche", "Sweat capuche"), im_(f"h_{k}", torse(p) + bras(p, "d") + bras(p, "g"), 272, 352, -26, 6, 23.2, (0, 5.2, 0), pose=MARCHE)))
    W2 = personnage2(b2)
    vv = [(t, im_(f"vue_h_{i}", W2, 240, 336, yaw, 5, 35.5, (0, 7.3, 0))) for i, (t, yaw) in enumerate((("Face", 0), ("Profil", -90), ("Dos", 180)))]
    g2 = sec("Couleur", "Forêt") + pastilles(TISSU, 10, 40, 17) + sec("Dessous", "Crème", 34) + pastilles(TISSU, 5, 40, 17) + sec("Vues", "", 34) + grille(vv, -1, 3, 168, 16)
    B = grand("b", 2, im_("p_b", W2, 900, 850, -24, 5, 38.5, (0, 7.2, 0), pose=MARCHE), sec("Modèle", "Veste ouverte") + grille(hauts, 11, 4, 178, 18, 12, sur=7), g2, "Haut au hasard", None)
    s2 = lambda t, v, mt=0: f'<div class="sec" style="margin:{mt}px 0 9px;font-size:13px">{t.upper()}<b style="font-size:14px">{v}</b></div>'
    pa = petit("pa", 1, im_("p_pa", V, 490, 488, -20, 4, 21.5, (0, -2.4, 0)), s2("Coupe", "Court décoiffé") + grille(coupes, 3, 6, 64, 12, 7, noms=False) + s2("Couleur", "Châtain", 13) + pastilles(CHEV, 4, 26, 15) + s2("Barbe", "Trois jours", 13) + grille(barbes, 1, 6, 48, 12, 7, noms=False), "Cheveux au hasard")
    pb = petit("pb", 2, im_("p_pb", W2, 490, 488, -24, 5, 40, (0, 8.7, 0), pose=MARCHE), s2("Modèle", "Veste ouverte") + grille(hauts, 11, 6, 62, 12, 6, noms=False) + s2("Couleur", "Forêt", 9) + pastilles(TISSU, 10, 25, 12) + s2("Dessous", "Crème", 9) + pastilles(TISSU, 5, 25, 12), "Haut au hasard")
    X = 2000
    im = Image.new("RGBA", (X, 3100), FOND)
    d = titre(im, "L'écran du créateur, entièrement repensé", ["Maquette dessinée par programme, pas une capture du jeu. Chaque vignette montre le vrai choix sur le personnage en cours, avec sa couleur.", "Six onglets au lieu de huit, le personnage au centre, les modèles à droite, les couleurs à gauche."])
    y = 170
    for t, i_ in (("Cheveux et barbe (1920 x 1080)", A), ("Vêtements : le haut (1920 x 1080)", B)):
        d.text((40, y), t, font=pol(28, True), fill=CLAIR)
        im.paste(i_, (40, y + 44))
        y += 44 + 1080 + 30
    d.text((40, y), "Dans une petite fenêtre (960 x 540) : couleurs sous les vignettes, noms en haut à droite, rien ne déborde", font=pol(28, True), fill=CLAIR)
    im.paste(pa, (20, y + 44))
    im.paste(pb, (1020, y + 44))
    garder(im.crop((0, 0, X, y + 44 + 540 + 30)), "createur_v2.jpg")
    A.convert("RGB").save(TRAVAIL / "A.png"); B.convert("RGB").save(TRAVAIL / "B.png")
