#version 150
#define CAMO_ID @CAMO_ID@
// fichier généré par outils/generer_camos.py depuis outils/camo_gabarit.fsh (dossier du mod) : ne pas modifier ici

// Camouflages HeralisZ. Gabarit : outils/camo_gabarit.fsh, dont outils/generer_camos.py tire un programme par camo (CAMO_ID).
// Règle d'or : la couleur ne dépend que de la position 3D sur l'arme au repos, jamais de la pièce -> motif continu, pas de
// mosaïque. CamoTime anime les camos.
//
// Refonte du 24/12 (performance) : un skin coûtait de 1,5 à 17 ms par image sur une carte intégrée (UHD 620, l'arme sur un
// quart d'écran 1080p). Le bruit, les cellules et le décor des reflets, calculés à chaque pixel, sont maintenant trois petites
// textures partagées par tous les programmes (TexturesPartagees : 3 Mo en tout, faites par le code, aucun fichier) : une
// lecture au lieu de plusieurs centaines d'instructions, et leurs réductions (mipmaps) effacent le fourmillement de loin.
// Budget d'un programme : environ 350 instructions et 12 lectures (1 ms) ; 2 ms au plus pour les plus riches. Mesuré sur le code
// natif du compilateur Intel (Mesa) ; avant : 4,95 ms en moyenne, jusqu'à 17 ; maintenant 1,04, au plus 1,98.
//
// Refonte des 64 dessins d'armes le même jour (niveau CS2 et Call of Duty) : grandes formes et zones calmes, un point fort sur la carcasse, trois
// couleurs au plus, tout dans la surface (plus de morceaux en 3D autour de l'arme). Le dessin habille le corps, la carcasse et le chargeur ;
// canon, poignée et petites pièces ont une seconde matière sobre (seconde(), fin du fichier). Les formes nettes viennent d'une planche de
// dessins (Sampler7, une image du mod : outils/dessins_skins). Le repère est le même sur toutes les armes : x vers la bouche (longueur 1), y
// vers le haut, axe du canon à y = 0.1134, carcasse d'un fusil autour de (-0.08, 0.08).
//
// La position vient de la carte de positions (Sampler3) ou, si CamoRepos vaut 1, du sommet (camo.vsh). Dans les deux cas elle
// est exacte jusqu'au bord de chaque face et ses dérivées écran aussi : plus de pointillés le long des arêtes.

uniform sampler2D Sampler0;     // texture d'origine de l'arme
uniform sampler2D Sampler3;     // carte de positions
uniform sampler2D Sampler4;     // nuages : trois bruits lisses indépendants (r, v, b), 8 cellules par carreau
uniform sampler2D Sampler5;     // cellules : distance au bord (r), au centre (v), numéro (b), 8 cellules par carreau
uniform sampler2D Sampler6;     // décor reflété (disque), du net (niveau 0) au flou (niveau 5)
uniform sampler2D Sampler7;     // planche de dessins (textures/decor/dessins.png) : 16 cases par canal, distance au bord du dessin

uniform vec4 FogColor;
uniform float CamoTime;
// 1 : position au repos et partie données par le sommet (repos, partie) ; 0 : lues dans la carte
uniform int CamoRepos;
// Givre vivant (99) : (état du givre, 0 dégivrée .. 1 givrée ; sens, +1 gèle / -1 fond), posé par le mod pour chaque arme
// (une inspection bascule l'état : GivreVivant) ; les autres programmes ne le déclarent pas
#if CAMO_ID == 99
uniform vec2 CamoEtat;
#endif
// rotation du repère de la vue vers celui du monde (posée par Minecraft) : reflets liés au monde
uniform mat3 IViewRotMat;

// pareils sur toute la face (camo.vsh) : ombrage des entités, lumière du monde, part de brouillard, normale dans la vue...
flat in float ombrage;
flat in vec3 lumiere;
flat in float brouillard;
flat in vec3 viewNormal;
flat in float dedans;
flat in vec2 pasRelief;
in vec2 texCoord0;
in vec2 texelCarte;       // point sur la carte de positions, en texels
// position du fragment dans le repère de la vue (reflets en perspective)
in vec3 viewPos;
// position exacte du fragment dans sa face (quad du modèle), de (-0.5, -0.5) au coin 0 à (0.5, 0.5) au coin 2 (camo.vsh)
in vec2 quadUV;
in vec3 repos;
flat in float partie;

out vec4 fragColor;

// === CAMO LIB BEGIN ===
const float TAU = 6.2831853;
const float PI = 3.14159265;
// direction du soleil du décor (repère du monde) : la même que CalculTextures.SOLEIL
const vec3 SOLEIL = vec3(0.42025, 0.68041, -0.60036);

// ================================================================== le point dessiné
vec3 P = vec3(0.0);                       // position dans le repère de l'arme (1 = sa longueur ; x vers la bouche, y vers le haut)
vec3 DPX = vec3(0.0), DPY = vec3(0.0);    // ses dérivées écran, exactes jusqu'au bord de la face
float PX = 1e-3;                          // taille d'un pixel à l'écran, en unités de l'arme
// partie de l'arme : 1 corps, 0.985 poignée, 0.97 petites pièces, 0.94 carcasse, 0.75 chargeur, 0.5 canon (couteaux : KnifeType)
float PART = 1.0;
vec2 QX = vec2(0.0), QY = vec2(0.0);      // dérivées écran de quadUV
vec3 VN = vec3(0.0, 0.0, 1.0);            // normale dans la vue
vec3 OEIL = vec3(0.0, 0.0, -1.0);         // direction du regard (vers le point), unitaire
float NDV = 1.0;                          // 1 face à l'oeil, 0 de biais
// 1 : la face couvre plusieurs pixels dans les deux sens, 0 : elle n'est qu'un trait à l'écran (son reflet s'adoucit : un
// miroir d'un pixel de haut fait des pointillés)
float LARGE = 1.0;
// creux et arêtes de la texture d'origine : 1 au ton moyen du voisinage, moins dans les gravures, plus sur les arêtes claires
float RELIEF = 1.0;
// part de l'ombrage des entités de Minecraft que le camo retire (un métal poli vit de ses reflets) ; nuit et grottes gardées
float NO_SHADE = 0.0;
vec3 EM = vec3(0.0);                      // lumière propre (visible la nuit)
vec3 BASE_COL = vec3(0.0);                // couleur de la texture d'origine au point dessiné (manches ornés des couteaux)

// Position lue dans la carte : une face de bloc est plaquée en rectangle droit, la position y varie en ligne droite. Son
// rectangle est retrouvé par quadUV (exact au bord comme au milieu), la position lue sur trois texels de la face et prolongée.
// Avant (moyenne de quatre texels au pixel), les pixels du bord prenaient la position de la face d'à côté sur la texture :
// dérivées fausses, donc pointillés le long de toutes les arêtes. Alpha de la carte = partie + 2 x numéro de face.
void lireCarte() {
    vec2 tc = texelCarte;
    vec2 tx = dFdx(tc), ty = dFdy(tc);
    float det = QX.x * QY.y - QX.y * QY.x;
    float qi = abs(det) > 1e-20 ? 1.0 / det : 0.0;
    vec2 eu = (tx * QY.y - ty * QX.y) * qi, ev = (ty * QX.x - tx * QY.x) * qi;     // côtés de la face, en texels
    vec2 fc = tc - eu * quadUV.x - ev * quadUV.y, fd = 0.5 * (abs(eu) + abs(ev));
    vec2 lo = fc - fd, hi = fc + fd;
    // texels entiers les plus écartés de la face ; à défaut ceux du bord, à leur position rabattue dans la face (PosMap)
    vec2 ia = ceil(lo - 0.02), ib = floor(hi - 0.98);
    ia = vec2(ib.x > ia.x ? ia.x : floor(lo.x), ib.y > ia.y ? ia.y : floor(lo.y));
    ib = vec2(ib.x > ia.x ? ib.x : ceil(hi.x) - 1.0, ib.y > ia.y ? ib.y : ceil(hi.y) - 1.0);
    vec2 sa = clamp(ia + 0.5, lo, hi), ec = clamp(ib + 0.5, lo, hi) - sa;
    vec2 inv = step(vec2(0.25), ec) / max(ec, vec2(0.25));
    vec4 a = texelFetch(Sampler3, ivec2(ia), 0);
    vec4 b = texelFetch(Sampler3, ivec2(ib.x, ia.y), 0);
    vec4 c = texelFetch(Sampler3, ivec2(ia.x, ib.y), 0);
    if (abs(b.a - a.a) + abs(c.a - a.a) > 0.01) {
        // un de ces texels est repris par une face voisine sur la texture : retrouvé par le quatrième (parallélogramme)
        vec4 d = texelFetch(Sampler3, ivec2(ib), 0);
        if (abs(b.a - d.a) + abs(c.a - d.a) < 0.01) a = vec4(b.xyz + c.xyz - d.xyz, d.a);
        else if (abs(a.a - d.a) + abs(c.a - d.a) < 0.01) b = vec4(a.xyz + d.xyz - c.xyz, d.a);
        else if (abs(a.a - d.a) + abs(b.a - d.a) < 0.01) c = vec4(a.xyz + d.xyz - b.xyz, d.a);
        else {
            a = texelFetch(Sampler3, ivec2(clamp(tc, lo, hi)), 0);
            b = a;
            c = a;
        }
    }
    vec3 jx = (b.xyz - a.xyz) * inv.x, jy = (c.xyz - a.xyz) * inv.y;
    vec2 o = tc - sa;
    P = a.xyz + jx * o.x + jy * o.y;
    DPX = jx * tx.x + jy * tx.y;
    DPY = jx * ty.x + jy * ty.y;
    PART = clamp(a.a - 2.0 * floor(a.a * 0.5 + 0.01), 0.0, 1.0);
}

void lirePoint() {
    QX = dFdx(quadUV);
    QY = dFdy(quadUV);
    if (CamoRepos == 1) {
        P = repos;
        PART = partie;
        DPX = dFdx(repos);
        DPY = dFdy(repos);
    } else {
        lireCarte();
    }
}

// à appeler avant un camo : normale, regard, taille d'un pixel
void preparerPoint() {
    vec3 s = abs(DPX) + abs(DPY);
    PX = max(sqrt(dot(s, s)), 1e-6);
    VN = viewNormal;
    OEIL = viewPos * inversesqrt(dot(viewPos, viewPos) + 1e-12);
    NDV = clamp(-dot(OEIL, VN), 0.0, 1.0);
    vec2 g = QX * QX + QY * QY;
    LARGE = clamp(1.35 - 4.0 * sqrt(max(g.x, g.y)) * 0.55, 0.0, 1.0);
}

// normale de la face dans le repère de l'arme
vec3 normaleFace() {
    vec3 n = cross(DPX, DPY);
    float l = dot(n, n);
    return l > 1e-24 ? n * inversesqrt(l) : vec3(0.0, 0.0, 1.0);
}

// plan du motif sur la face (motifs dessinés : hexagones, carbone, pavé) : projection sur le plan des axes le plus proche de
// la normale ; égalités toujours tranchées pareil (côtés, puis dessus, puis avant)
vec2 planFace(vec3 p) {
    vec3 a = abs(cross(DPX, DPY));
    a *= vec3(1.0, 1.05, 1.1);
    return a.x > a.y && a.x > a.z ? p.zy : a.y > a.z ? p.xz : p.xy;
}

// axes de la face dans la vue (unitaires, droits) : TU le long de l'arme (projection de sa longueur sur la face), TV en travers.
// Ils ne dépendent que du plan de la face, jamais de son découpage : reflets continus d'une face à sa voisine, et deux faces
// posées l'une sur l'autre (fréquent dans les modèles) ont la même couleur (rien ne clignote quand elles se disputent un pixel)
vec3 TU = vec3(1.0, 0.0, 0.0), TV = vec3(0.0, 1.0, 0.0);
// combinaisons de DPX et DPY qui donnent les mêmes axes dans le repère de l'arme (axesArme())
vec2 AXE = vec2(1.0, 0.0), AXR = vec2(1.0, 0.0);
void axesFace() {
    vec3 a = dFdx(viewPos), b = dFdy(viewPos);
    AXR = vec2(DPX.x + 0.02 * DPX.z, DPY.x + 0.02 * DPY.z);     // un soupçon de z : faces des bouts, perpendiculaires à l'arme
    float g = dot(a, b);
    AXE = vec2(dot(b, b) * AXR.x - g * AXR.y, dot(a, a) * AXR.y - g * AXR.x);
    a = a * AXE.x + b * AXE.y;
    TU = a * inversesqrt(dot(a, a) + 1e-37);
    TV = cross(VN, TU);
}

// les mêmes axes dans le repère de l'arme (unitaires). Après axesFace()
void axesArme(out vec3 u, out vec3 v) {
    u = DPX * AXE.x + DPY * AXE.y;
    v = DPY * AXR.x - DPX * AXR.y;
    u *= inversesqrt(dot(u, u) + 1e-37);
    v *= inversesqrt(dot(v, v) + 1e-37);
}

// côtés de la face en pixels d'écran
vec2 cotesPixels() {
    return inversesqrt(QX * QX + QY * QY + 1e-20);
}

// arêtes de la face adoucies : la normale s'arrondit sur la largeur w (unités de l'arme) au bord, comme un chanfrein poli ;
// ar : 1 au bord, 0 au-delà de w. S'efface quand w passe sous deux pixels et sur les faces trop étroites
vec3 chanfrein(float w, float force, out float ar) {
    vec2 g = cotesPixels() * (PX * (0.707 / w));                       // côtés de la face, en largeurs de chanfrein
    vec2 t = clamp(1.0 - (0.5 - abs(quadUV)) * g, 0.0, 1.0) * clamp(g * 0.7 - 1.0, 0.0, 1.0);
    t *= clamp(1.6 - PX * (1.5 / w), 0.0, 1.0);
    ar = max(t.x, t.y);
    vec2 s = t * t * quadUV * (2.0 * force);
    vec3 a = dFdx(viewPos) * QY.y - dFdy(viewPos) * QX.y;              // le long de quadUV.x
    a *= inversesqrt(dot(a, a) + 1e-37);
    return (VN + a * s.x + cross(VN, a) * s.y) * inversesqrt(1.0 + dot(s, s));
}

// ================================================================== hasard, bruit, cellules (textures partagées)
// hasards sans sinus
float h1(vec2 p) {
    vec3 q = fract(vec3(p.xyx) * 0.1031);
    q += dot(q, q.yzx + 33.33);
    return fract((q.x + q.y) * q.z);
}

vec3 h3(vec2 p) {
    vec3 q = fract(vec3(p.xyx) * vec3(0.1031, 0.1030, 0.0973));
    q += dot(q, q.yxz + 33.33);
    return fract((q.xxy + q.yzz) * q.zyx);
}

vec3 h3(vec3 p) {
    p = fract(p * vec3(0.1031, 0.1030, 0.0973));
    p += dot(p, p.yxz + 33.33);
    return fract((p.xxy + p.yxx) * p.zyx);
}

// le motif est dessiné dans un plan et traverse l'arme en biais : continu d'une face à l'autre (côtés, dessus, bouts)
vec2 biais(vec3 q) {
    return q.xy + q.z * vec2(0.62, 0.83);
}

// trois nuages indépendants (0..1, moyenne 0,5, écart 0,17), 5 octaves ; une unité de q = une cellule de la plus grande
vec3 nua(vec2 q) {
    return texture(Sampler4, q * 0.125).rgb;
}

vec3 nua(vec3 q) {
    return nua(biais(q));
}

// les mêmes sans leurs détails fins : pour tordre un motif (volutes douces, pas de bords hachés)
vec3 nuad(vec3 q) {
    return textureLod(Sampler4, biais(q) * 0.125, 3.0).rgb;
}

// cellules irrégulières : (distance au bord, distance au centre, numéro 0..1), en côtés de cellule
vec3 cel(vec2 q) {
    return texture(Sampler5, q * 0.125).rgb;
}

vec3 cel(vec3 q) {
    return cel(biais(q));
}

// numéro de la cellule, exact jusqu'à son bord (cel() le mélange à celui de la voisine sur un texel : bon pour une teinte, pas
// pour tirer des hasards au sort) ; rend trois hasards de la cellule
vec3 celh(vec3 q, float graine) {
    float n = texelFetch(Sampler5, ivec2(floor(fract(biais(q) * 0.125) * 512.0)), 0).b;
    return h3(vec2(floor(n * 1023.0 + 0.5), graine));
}

// ================================================================== couleurs
vec3 hexc(int h) {
    return vec3(float((h >> 16) & 255), float((h >> 8) & 255), float(h & 255)) / 255.0;
}

float lum3(vec3 c) {
    return dot(c, vec3(0.299, 0.587, 0.114));
}

// 0 et 1 rapprochés du rouge, 1/3 vert, 2/3 bleu
vec3 spectre(float h) {
    return clamp(abs(fract(h + vec3(0.0, 0.6667, 0.3333)) * 6.0 - 3.0) - 1.0, 0.0, 1.0);
}

// arc-en-ciel doux (cosinus) : irisations, sans les bandes du précédent
vec3 iris(float h) {
    return 0.5 + 0.5 * cos(TAU * (h + vec3(0.0, 0.33, 0.67)));
}

float sat(float x) {
    return clamp(x, 0.0, 1.0);
}

// dégradés à couleurs régulières (0, 1/3, 2/3, 1) et (0, 1/4, 1/2, 3/4, 1)
vec3 ramp4(float t, vec3 a, vec3 b, vec3 c, vec3 d) {
    t *= 3.0;
    return a + (b - a) * sat(t) + (c - b) * sat(t - 1.0) + (d - c) * sat(t - 2.0);
}

vec3 ramp5(float t, vec3 a, vec3 b, vec3 c, vec3 d, vec3 e) {
    t *= 4.0;
    return a + (b - a) * sat(t) + (c - b) * sat(t - 1.0) + (d - c) * sat(t - 2.0) + (e - d) * sat(t - 3.0);
}

vec3 ramp6(float t, vec3 a, vec3 b, vec3 c, vec3 d, vec3 e, vec3 f) {
    t *= 5.0;
    return a + (b - a) * sat(t) + (c - b) * sat(t - 1.0) + (d - c) * sat(t - 2.0) + (e - d) * sat(t - 3.0) + (f - e) * sat(t - 4.0);
}

// une lumière forte pâlit au lieu de saturer d'un coup (éclats des métaux)
vec3 ton(vec3 c) {
    float m = max(max(c.r, c.g), c.b);
    return c * (1.0 + 0.10 * m) / (1.0 + 0.36 * m) * 1.12;
}

// ================================================================== traits et points : jamais plus fins qu'un pixel
// trait de demi-largeur w autour de d = 0 (mêmes unités que px), adouci sur un pixel ; plus fin qu'un demi-pixel : estompé
float trait(float d, float w, float px) {
    float ww = max(w, 0.5 * px);
    return sat((ww - abs(d)) / px + 0.5) * (w / ww);
}

// 1 de près, 0 quand un détail de taille w (unités de l'arme) passe sous quelques pixels
float pres(float w) {
    return sat(w / PX * 0.5 - 1.0);
}

// pente d'un champ par unité d'arme, vue à l'écran, tenue entre mini et 8 fois mini : sur une face d'un pixel de large ou sans
// position propre sur la carte, elle tombe à zéro ou s'emballe, et tout y deviendrait trait (pointillés le long des arêtes)
vec3 pente(vec3 f, float mini) {
    return clamp(fwidth(f) * (1.414 / PX), vec3(mini), vec3(mini * 8.0));
}

// points lumineux ronds : au plus un par case de côté cs, rayon r0 (au moins un pixel, énergie gardée) ; part : part des
// cases qui en ont un ; h : hasards de la case, pour la couleur et le rythme
float points(vec2 q, float cs, float r0, float part, float graine, out vec3 h) {
    vec2 g = q * (1.0 / cs);
    vec2 c = floor(g);
    h = h3(c + graine);
    vec2 d = g - c - 0.3 - 0.4 * h.xy;
    float r = max(r0, 0.9 * PX) * (1.0 / cs);
    float k = r0 * (1.0 / cs) / r, x = sat(1.0 - dot(d, d) / (r * r * 3.0));
    return h.z < part ? x * x * x * k * k : 0.0;
}

// ================================================================== planche de dessins (24/12)
// textures/decor/dessins.png : 1024 x 1024, chaque canal (0 rouge, 1 vert, 2 bleu, 3 alpha) porte 16 dessins, des cases de 256 texels (4 x 4,
// la case 0 en haut à gauche), rangés en distance à leur bord : nets à toute distance, sans fourmillement. Dans une case, uv va de (0, 0) en bas à
// gauche à (1, 1) en haut à droite : le dessin est droit quand uv.y suit p.y.
// Une distance d : 1 au coeur du dessin (24 texels du bord ou plus), 0 sur son bord, -1 loin dehors ; 24 texels = 0,094 côté de case.

// taille d'un pixel d'écran, en côtés de case (dérivées : jamais dans un if) ; de biais, le milieu entre son petit et son grand côté
float pixelCase(vec2 uv) {
    vec2 a = dFdx(uv), b = dFdy(uv);
    return sqrt(abs(a.x * b.y - a.y * b.x) + 1e-12);
}

// lecture d'une case, uv tenu dans la case (la voisine ne déborde jamais, même de loin) ; px : taille d'un pixel, en côtés de case
float lireCase(int canal, int numero, vec2 uv, float px) {
    float e = clamp(px, 0.00390625, 0.25);
    vec2 k = clamp(uv, 0.5 * e, 1.0 - 0.5 * e);
    vec2 c = vec2(float(numero & 3), float((numero >> 2) & 3));
    vec4 s = textureLod(Sampler7, (c + vec2(k.x, 1.0 - k.y)) * 0.25, log2(e) + 7.0);
    float v = canal == 0 ? s.r : canal == 1 ? s.g : canal == 2 ? s.b : s.a;
    return v * 2.007874 - 1.007874;
}

// dessin posé une fois : distance signée à son bord ; uv hors de 0..1 : dehors. « Px » : la taille d'un pixel est donnée (PX * 0.707 / taille de la
// case en unités de l'arme) : permis dans un if, ou quand uv saute d'un endroit à l'autre (cases tirées au sort)
float dessinPx(int canal, int numero, vec2 uv, float px) {
    vec2 o = abs(uv - 0.5) - 0.5;
    return min(lireCase(canal, numero, uv, px), -10.6667 * max(o.x, o.y));
}

// dessin minuscule à l'écran, ou face vue par la tranche : 0 .. 1, retiré à la distance (il s'efface au lieu de faire des points)
float efface(vec2 uv) {
    vec2 a = dFdx(uv), b = dFdy(uv);
    return sat(max(dot(a, a), dot(b, b)) * 30.0 - 0.3);
}

float dessin(int canal, int numero, vec2 uv) {
    return dessinPx(canal, numero, uv, pixelCase(uv)) - efface(uv);
}

// dessin qui se répète sans fin (bords raccordés)
float dessinRepete(int canal, int numero, vec2 uv) {
    return lireCase(canal, numero, fract(uv), pixelCase(uv));
}

// encre d'un dessin : 1 dedans, 0 dehors, bord net adouci sur un pixel ; de très loin il se fond en sa teinte moyenne. d peut être décalé
// (d + 0.1 : plus gras ; 0.06 - abs(d) : seulement son contour)
float encrePx(float d, float px) {
    return sat(d * (0.09375 / min(px, 0.1)) + 0.5);
}

// la même, aussi nette de biais : la largeur du bord suit la pente de d à l'écran, tenue autour de la taille d'un pixel
float encre(float d, vec2 uv) {
    float e = min(pixelCase(uv), 0.1) * 10.6667;
    vec2 g = vec2(dFdx(d), dFdy(d));
    return sat(d / clamp(sqrt(dot(g, g)), 0.5 * e, 2.0 * e) + 0.5);
}

// dessin avec sa pente, pour le graver (biseau()) : x distance, y et z sa variation le long de uv.x et uv.y. TROIS lectures
vec3 dessinPente(int canal, int numero, vec2 uv, bool repete) {
    float px = pixelCase(uv), e = max(px, 0.0098);
    vec2 a = vec2(e, 0.0), q = repete ? fract(uv) : uv;
    float d = lireCase(canal, numero, q, px);
    vec2 g = vec2(lireCase(canal, numero, repete ? fract(uv + a.xy) : uv + a.xy, px), lireCase(canal, numero, repete ? fract(uv + a.yx) : uv + a.yx, px)) - d;
    vec2 o = abs(uv - 0.5) - 0.5;
    return vec3(repete ? d : min(d, -10.6667 * max(o.x, o.y)) - efface(uv), g * (0.09375 / e));
}

// biseau : penche la normale n sur la bande 0 < d < l du dessin (d : dessinPente()) ; force > 0 : dessin en relief, < 0 : dessin creusé ;
// 0.4 doux, 1.0 franc. l : 0.25 = 6 texels. Le biseau brille d'un côté et s'assombrit de l'autre, comme une gravure. Jamais dans un if
vec3 biseau(vec3 n, vec3 d, vec2 uv, float l, float force) {
    vec3 a = dFdx(viewPos), b = dFdy(viewPos);
    vec2 s = dFdx(uv), t = dFdy(uv);
    vec3 u = a * t.y - b * s.y, v = b * s.x - a * t.x;                 // axes de uv dans la vue
    u *= inversesqrt(dot(u, u) + 1e-37);
    v *= inversesqrt(dot(v, v) + 1e-37);
    float k = sat(d.x * (4.0 / l)) * sat((l - d.x) * (4.0 / l)) * (s.x * t.y - s.y * t.x < 0.0 ? -1.0 : 1.0);
    return normalize(n - (u * d.y + v * d.z) * (k * force * LARGE));
}

// ================================================================== matières
// reflet du regard sur la normale n (repère du monde), unitaire
vec3 refl(vec3 n) {
    return IViewRotMat * reflect(OEIL, n);
}

// décor reflété dans la direction r (repère du monde, unitaire) ; rugo : 0 miroir .. 1 mat. Carte à surfaces égales (projection
// de Lambert) : le haut du monde au centre, le bas sur le bord du disque
vec3 decor(vec3 r, float rugo) {
    return textureLod(Sampler6, r.xz * (0.5 * inversesqrt(2.0001 + 2.0 * r.y)) + 0.5, rugo * 5.0).rgb;
}

float fresnel(float ndv) {
    float x = 1.0 - ndv, x2 = x * x;
    return x2 * x2 * x;
}

float regard(vec3 n) {
    return clamp(-dot(OEIL, n), 0.0, 1.0);
}

// vernis transparent posé sur une couleur : reflet surtout de biais
vec3 vernis(vec3 col, vec3 n, float rugo, float force) {
    float f = 0.045 + 0.60 * LARGE * fresnel(regard(n));
    return col * (1.0 - 0.7 * f) + ton(decor(refl(n), rugo)) * (f * force);
}

// creux de la texture d'origine gardés (gravures, vis, jours), points clairs isolés atténués
float reliefMetal(float k) {
    float d = RELIEF - 1.0;
    return 1.0 + k * d * smoothstep(0.2, 0.42, abs(d)) * (d < 0.0 ? 1.0 : 0.35);
}

// rampe de feu : 0 rouge sombre -> orange -> jaune -> 1 blanc chaud
vec3 feu(float x) {
    return ramp5(x, hexc(0x2a0300), hexc(0xb01c00), hexc(0xff5a08), hexc(0xffb52a), hexc(0xfff3c8));
}

// ================================================================== relief de l'arme
// Texture d'origine : écart d'un texel à la moyenne de ses quatre voisins en diagonale (gravures, vis, jours) ; un voisin
// transparent (0, 0, 0, 0) ne compte pas
float reliefTexture(vec3 base) {
    vec2 a = texCoord0 + pasRelief, b = texCoord0 - pasRelief;
    vec4 s = textureLod(Sampler0, a, 0.0) + textureLod(Sampler0, b, 0.0) + textureLod(Sampler0, vec2(a.x, b.y), 0.0)
           + textureLod(Sampler0, vec2(b.x, a.y), 0.0);
    float m = lum3(s.rgb) / max(s.a, 0.5);
    // détail fin : écart au voisinage ; pièces claires ou sombres : très atténuées. De loin, dès que plusieurs texels se partagent
    // un pixel, il s'efface (sinon il fourmille)
    vec2 f = fwidth(texCoord0) / pasRelief;
    float r = clamp((lum3(base) + 0.03) / (m + 0.03), 0.3, 1.8) * clamp(0.86 + 0.9 * m, 0.86, 1.14);
    return mix(r, 1.0, clamp(max(f.x, f.y) * 1.6 - 1.0, 0.0, 1.0));
}

// Poignée des armes à feu : grain antidérapant (petites bosses rondes en réseau hexagonal) ; penche la normale et assombrit
// les creux ; s'efface avant que les bosses passent sous six pixels
float OMBRE = 1.0;
void reliefPoignee() {
    float k = 1.0 - smoothstep(0.0004, 0.0008, PX);
    if (k <= 0.0) return;
    vec3 u = dFdx(viewPos) * QY.y - dFdy(viewPos) * QX.y;
    u *= inversesqrt(dot(u, u) + 1e-37);
    vec2 q = quadUV * cotesPixels() * (PX * 233.0);        // 330 bosses par longueur d'arme
    vec2 S = vec2(1.0, 1.7320508);
    vec2 a = mod(q, S) - 0.5 * S, b = mod(q - 0.5 * S, S) - 0.5 * S;
    vec2 g = (dot(a, a) < dot(b, b) ? a : b) / 0.44;
    float r2 = dot(g, g);
    float bosse = sat(1.0 - r2);
    vec2 s = r2 < 1.0 ? g * 0.85 * k : vec2(0.0);
    VN = normalize(VN + u * s.x + cross(VN, u) * s.y);
    OMBRE = 1.0 - 0.38 * k * sat(1.0 - bosse * 2.5);
}

// ================================================================== outils des motifs
// crête : 1 là où un nuage passe par 0,5 (veines, arcs, filaments), 0 à l'écart l
float crete(float n, float l) {
    return sat(1.0 - abs(n - 0.5) * (1.0 / l));
}

// pavage d'hexagones (côté à côté 1) : distance au bord (0 au bord, 0,5 au centre), centre de la case
float hexa(vec2 q, out vec2 id) {
    const vec2 S = vec2(1.0, 1.7320508);
    vec2 a = fract(q / S) * S - 0.5 * S, b = fract(q / S - 0.5) * S - 0.5 * S;
    vec2 g = dot(a, a) < dot(b, b) ? a : b;
    id = q - g;
    g = abs(g);
    return 0.5 - max(g.x, dot(g, vec2(0.5, 0.8660254)));
}

// étoiles rondes : une par cellule (part de cellules sans étoile : seuil), rayon r en côtés de cellule, au moins un pixel ;
// ech : cellules par longueur d'arme ; rend (éclat, numéro)
vec2 etoiles(vec3 p, float ech, float r, float seuil) {
    vec3 c = cel(p * ech);
    float rr = max(r, PX * ech * 0.8);
    float s = sat(1.0 - c.y / rr) * (r / rr);
    return vec2(c.z > seuil ? s * s * 2.0 : 0.0, c.z);
}

// galbe : la normale se bombe doucement autour de l'axe de l'arme, comme une carrosserie : l'horizon du décor court le long de l'arme au lieu de
// donner une teinte unie par face. Jamais par face : aucune couture. Après repereMotif() ; k : 4 un métal poli, 5 un chrome, 2 un satiné
vec3 galbe(vec3 n, vec3 p, float k) {
    vec2 a = vec2(dot(p, vec3(0.0, 1.0, 0.55)) - 0.070, p.x) * vec2(k, k * 0.16);
    a /= 1.0 + 0.75 * abs(a);
    return normalize(n + TV * a.x + TU * a.y);
}

// or fin poli : e, le décor reflété ; du brun profond au blanc chaud, sans jaune citron
vec3 orFin(vec3 e) {
    float L = lum3(e);
    L = L * (0.35 + 0.65 * L);
    return ramp5(L / (L + 0.42), hexc(0x1f0f02), hexc(0x8a560c), hexc(0xdb9b22), hexc(0xffd878), hexc(0xfff8e0)) * (0.96 + 0.06 * L);
}

// réseau hexagonal de pastilles (voisines à distance 1) : écart au centre de la plus proche, numéro de la case
vec2 reseau(vec2 q, out vec2 id) {
    const vec2 S = vec2(1.0, 1.7320508);
    vec2 a = fract(q / S) * S - 0.5 * S, b = fract(q / S - 0.5) * S - 0.5 * S;
    vec2 g = dot(a, a) < dot(b, b) ? a : b;
    id = floor((q - g) * 2.0 + 0.5);
    return g;
}

// comme repereMotif(), mais uv est la projection sur le plan des axes de l'arme le plus proche (planFace) : le motif reste
// continu entre des faces un peu penchées l'une par rapport à l'autre (treillis, tricot, glaçage)
vec2 repereAxes() {
    axesFace();
    vec3 u, v;
    axesArme(u, v);
    vec3 a = abs(cross(u, v)) * vec3(1.0, 1.05, 1.1);
    vec3 X = TU * u.x + TV * v.x, Y = TU * u.y + TV * v.y, Z = TU * u.z + TV * v.z;
    if (a.x > a.y && a.x > a.z) {
        TU = Z;
        TV = Y;
        return P.zy;
    }
    TU = X;
    TV = a.y > a.z ? Z : Y;
    return a.y > a.z ? P.xz : P.xy;
}

#if CAMO_ID == 13 || CAMO_ID == 124
// carbone : sergé 2/2 (chaque mèche passe sur deux autres), fibres qui renvoient la lumière selon leur sens, vernis épais ;
// s : mèches par longueur d'arme ; teinte : couleur des fibres
vec3 carbone(vec3 p, float s, vec3 teinte) {
    axesFace();
    vec2 q = planFace(p) * s;
    vec2 c = floor(q), f = q - c - 0.5;
    bool couche = mod(c.x + c.y, 4.0) < 1.5;              // mèche du dessus : le long de l'arme, ou en travers
    // place dans la mèche visible : en travers (-0.5..0.5) et le long du passage sur deux mailles (-1..1)
    float t = couche ? f.y : f.x;
    float m = couche ? mod(c.x + c.y, 4.0) : mod(c.x + c.y, 4.0) - 2.0;
    float l = (couche ? f.x : f.y) + (m < 0.5 ? 0.5 : -0.5) * 1.0;
    float d = pres(1.0 / s);
    // fibres : toutes les mèches d'un même sens renvoient le même point du décor (penché en travers d'elles), l'autre sens un
    // autre : le sergé s'éclaire d'un côté puis de l'autre quand l'arme tourne ; la mèche est un peu bombée et plonge à ses bouts
    vec3 dT = couche ? TV : TU, dL = couche ? TU : TV;
    vec3 n = normalize(VN + dT * (couche ? 0.42 : -0.34) + (dT * t * 0.42 + dL * l * 0.16) * d);
    float brin = 0.86 + 0.14 * cos(t * TAU * 5.0) * d;
    float creux = 1.0 - (0.42 * smoothstep(0.34, 0.5, abs(t)) + 0.16 * l * l) * d;
    vec3 e = decor(refl(n), 0.42);
    vec3 col = teinte * (0.040 + 0.62 * min(e, vec3(1.0)) * (couche ? 1.0 : 0.50)) * brin * creux;
    return vernis(col, VN, 0.06, 0.85) * mix(1.0, RELIEF, 0.6);
}
#endif

// ================================================================== métaux et gemmes
// or jaune poli : la lumière reflétée passe par une rampe d'or (creux brun profond, or saturé, jaune pâle, éclats blancs)
vec3 rampeOr(vec3 e) {
    float L = lum3(e);
    L = L * (0.22 + 0.80 * L);
    return ramp5(L / (L + 0.38), hexc(0x4a2604), hexc(0xb0700a), hexc(0xeeaa1c), hexc(0xffd558), hexc(0xfff4c4)) * (0.94 + 0.10 * L);
}

vec3 rampeArgent(vec3 e) {
    float L = lum3(e);
    L = L * (0.55 + 0.45 * L);
    return ramp5(L / (L + 0.62), hexc(0x141a24), hexc(0x56657a), hexc(0xa4b4c8), hexc(0xe0eaf6), hexc(0xffffff));
}

#if CAMO_ID == 35 || CAMO_ID == 49 || (CAMO_ID >= 55 && CAMO_ID <= 58) || CAMO_ID == 113 || CAMO_ID == 120
// ------------------------------------------------------------------ gemme (Genesis, Améthyste, Doppler des couteaux) : fumées de couleur saturée sous un vernis
// épais sur métal poli ; nuages clairs, volutes sombres fines, couche profonde qui glisse avec l'angle, poussière de métal.
// q : point du motif ; pf : décalage de la couche profonde ; n : normale du vernis
vec3 gemme(vec3 q, vec3 pf, vec3 n, vec3 profond, vec3 moyen, vec3 vif, vec3 clair, float lueur) {
    float t = CamoTime;
    vec3 w = nuad(q * 0.9 + vec3(t * 0.030, -t * 0.022, 0.0)) - 0.5;
    vec3 a = nua(q * 1.05 + 1.9 * w), b = nua(q * 1.9 + 1.5 * w + pf + vec3(4.0, 7.0, 0.0));
    float nuage = sat((a.x - 0.5) * 1.55 + 0.46 + 0.30 * (b.x - 0.5));
    float vol = crete(a.y, 0.085), fin = crete(b.y, 0.05);
    vol = max(vol * vol, 0.55 * fin * fin) * sat(1.35 - nuage);
    vec3 base = ramp4(nuage, profond, moyen, vif, mix(vif, clair, 0.55));
    base = mix(base, profond * 0.55, vol * 0.85);
    vec3 r = refl(n);
    float ndv = regard(n), f = fresnel(ndv) * LARGE;
    vec3 e = decor(r, 0.30), v = decor(r, 0.04);
    // le métal du dessous renvoie la lumière teintée ; le vernis la renvoie blanche
    vec3 col = base * (0.50 + 0.62 * lum3(e)) + ton(v) * mix(clair, vec3(1.0), 0.5) * (0.055 + 0.50 * f);
    vec3 g = cel(q * 26.0);
    float al = fract(g.z * 9.0 + dot(r, vec3(3.1, 2.3, 2.7)));
    col += clair * step(0.90, al) * sat(1.0 - g.y * 2.4) * pres(0.004) * (0.25 + base * 0.9);
    EM = base * lueur * (0.85 + 0.15 * sin(t * 0.7 + nuage * 8.0));
    return col;
}
#endif

// ================================================================== camos de novembre (dessins validés par le propriétaire)

#if CAMO_ID == 85 || CAMO_ID == 122
// cuvettes de martelage : écart au centre de la frappe la plus proche (en côtés de case), hasard de la frappe
vec2 cuvette(vec2 q, out float h) {
    vec2 b = floor(q - 0.5);
    vec3 m = vec3(9.0);
    float dm = 9.0;
    for (int k = 0; k < 4; k++) {
        vec2 c = b + vec2(float(k & 1), float(k >> 1));
        vec2 e = h3(c + 31.0).xy;
        vec2 d = q - c - 0.5 - 0.80 * (e - 0.5);
        float dd = dot(d, d);
        m = dd < dm ? vec3(d, e.x) : m;
        dm = min(dm, dd);
    }
    h = m.z;
    return m.xy;
}
#endif

// ================================================================== collection de Noël (dessins validés par le propriétaire)
#if (CAMO_ID >= 91 && CAMO_ID <= 99) || CAMO_ID == 113
// distance d'un point du plan au segment ab
float seg(vec2 q, vec2 a, vec2 b) {
    vec2 pa = q - a, ba = b - a;
    vec2 d = pa - ba * sat(dot(pa, ba) / dot(ba, ba));
    return sqrt(dot(d, d));
}

// flocon à six branches (centre 0, rayon 1) : distance aux traits ; g : graine (longueur des branches). Repli par symétrie,
// sans angle ni sinus : un douzième de flocon suffit
float flocon(vec2 q, vec3 g) {
    q = abs(q);
    q = q.x * 0.5 + q.y * 0.8660254 > dot(q, q) * 0.0 && q.y > q.x * 0.57735 ? vec2(q.x * 0.5 + q.y * 0.8660254, abs(q.x * 0.8660254 - q.y * 0.5)) : q;
    float d = seg(q, vec2(0.0), vec2(0.97, 0.0));
    vec2 v = vec2(0.5, 0.8660254);
    float x1 = 0.30 + 0.06 * g.x, x2 = 0.54 + 0.06 * g.z, x3 = 0.76;
    d = min(d, seg(q, vec2(x1, 0.0), vec2(x1, 0.0) + v * (0.24 + 0.16 * g.y)));
    d = min(d, seg(q, vec2(x2, 0.0), vec2(x2, 0.0) + v * (0.16 + 0.14 * g.x)));
    d = min(d, seg(q, vec2(x3, 0.0), vec2(x3, 0.0) + v * 0.13));
    return min(d, abs(q.x + q.y * 0.57735 - 0.17) + max(q.y - 0.12, 0.0));
}

#endif

// ================================================================== skins : métaux et joyaux
#if CAMO_ID == 5 || CAMO_ID == 84
// ------------------------------------------------------------------ pavé de pierres taille brillant (Diamant, Rubis) : grandes pierres de tailles un peu inégales ;
// chacune a sa table, sa couronne à facettes, son orientation et son éclat ; entre elles, un mince serti. Le reflet d'ensemble suit le galbe de l'arme
// (24/12) : le corps garde son volume, de près comme de loin.
// Trois niveaux selon la taille d'une pierre à l'écran : facettes (plus de 12 pixels), taille simplifiée en quartiers clairs et sombres
// (plus de 3 pixels), puis teinte moyenne : jamais de grain d'un pixel à l'autre, rien ne grésille en mouvement
#define SANS_RELIEF
// inclinaison de la surface, dans le repère de l'arme : bombée autour du canon comme une carrosserie (ciel en haut, horizon au milieu, sol en bas) ;
// k : force. Elle remonte au bas du chargeur : il garde un horizon
vec3 bombe(vec3 p, float k) {
    vec3 v = vec3(p.x * 0.16, abs(p.y + 0.03) - 0.100, p.z * 3.0) * k;
    return v / (1.0 + 0.75 * abs(v.y));
}

// arêtes vives de la face : 1 au bord, 0 au-delà de w (unités de l'arme) ; s'efface sur les faces étroites et de loin
float arete(float w) {
    vec2 g = inversesqrt(QX * QX + QY * QY + 1e-20) * (PX * (0.707 / w));
    vec2 t = clamp(1.0 - (0.5 - abs(quadUV)) * g, 0.0, 1.0) * clamp(g * 0.7 - 1.0, 0.0, 1.0);
    return max(t.x, t.y) * sat(1.6 - PX * (1.5 / w));
}

// motif à plat : (x, y) sur les côtés, (x, z) sur le dessus, (z, y) aux bouts ; X et Y : ses axes dans le repère de l'arme. droit = 1 : redressé sur
// les faces penchées (jamais étiré) ; 0 : continu d'une face à sa voisine
vec2 plan(vec3 p, float droit, out vec3 X, out vec3 Y) {
    vec3 a = abs(cross(DPX, DPY)) * 1e4;
    bool bout = a.x > a.y && a.x > a.z, dessus = a.y > a.z * 1.05;
    float k = bout || droit < 0.5 ? 1.0 : sqrt(dot(a.yz, a.yz)) / max(max(a.y, a.z), 1e-12);
    X = bout ? vec3(0.0, 0.0, 1.0) : vec3(1.0, 0.0, 0.0);
    Y = (dessus && !bout ? vec3(0.0, 0.0, 1.0) : vec3(0.0, 1.0, 0.0)) * k;
    return vec2(dot(p, X), dot(p, Y));
}

// normale de la face, penchée du vecteur v (repère de l'arme) : galbe, vagues et gravures s'additionnent dans v pour presque rien
vec3 incline(vec3 v) {
    vec3 a = dFdx(viewPos), b = dFdy(viewPos);
    vec2 f = vec2(dot(DPX, v), dot(DPY, v));
    float aa = dot(a, a), bb = dot(b, b), g = dot(a, b);
    vec3 t = a * (bb * f.x - g * f.y) + b * (aa * f.y - g * f.x);
    // face vue par la tranche : la pente reste bornée (jamais de point blanc sur le contour)
    return normalize(VN + t * (sqrt(aa / max(dot(DPX, DPX), 1e-20)) / max(aa * bb - g * g, aa * bb * 1e-4 + 1e-30)));
}

vec2 GEM = vec2(0.0);          // écart au centre de la pierre (rayon 1)
vec3 HASARD = vec3(0.0);       // hasards de la pierre
vec3 LISSE = vec3(0.0);        // décor flou reflété par l'ensemble (volume de l'arme, serti)
float DANS = 0.0, NET = 0.0, FIN = 0.0, TABLE = 0.0, ARETE = 0.0, ECLAT = 0.0, ETOILE = 0.0, LUM = 0.0, MASSE = 0.0, FLECHE = 0.0;

float TAILLE = 1.0;
// demi-largeur du serti entre deux pierres (côté d'une pierre : 1)
const float FILET = 0.016;

void pave(float ech, float rayon, float seuil) {
    float t = CamoTime;
    vec3 X, Y;
    vec2 u = plan(P, 1.0, X, Y) * ech, id;
    float px = PX * 0.707 * ech;                              // un pixel, en pierres
    FIN = sat(1.35 - px * 3.6);
    NET = sat((seuil - px) * 26.0);
    // réseau doucement tordu : les pierres n'ont ni la même taille ni la même place
    u += (textureLod(Sampler4, u * 0.020, 3.0).rg - 0.5) * 0.9;
    vec2 g = reseau(u, id);
    vec3 h = h3(id);
    HASARD = h;
    vec2 q = g / rayon, ga = abs(g);
    GEM = q;
    float r2 = dot(q, q), r = sqrt(r2);
    // facettes : orientation de la pierre, puis repli sur un huitième de tour (32 facettes sans angle ni sinus)
    vec2 o = h.xy - 0.5;
    o *= inversesqrt(dot(o, o) + 1e-4);
    vec2 a = vec2(o.x * q.x + o.y * q.y, o.x * q.y - o.y * q.x);
    float croix = a.x * a.y;                                  // quatre quartiers, alternés
    vec2 s = vec2(a.x < 0.0 ? -1.0 : 1.0, a.y < 0.0 ? -1.0 : 1.0);
    a = abs(a);
    bool e = a.y > a.x;
    a = e ? a.yx : a;
    float oct = a.x * 0.9239 + a.y * 0.3827;                  // table octogonale
    bool dehors = r2 > 0.52, demi = a.y > a.x * 0.4142;
    TABLE = sat((0.50 - oct) / max(px / rayon, 0.03) + 0.5);
    vec2 d = dehors ? (demi ? vec2(0.873, 0.583) : vec2(1.03, 0.205)) : vec2(0.573, 0.237);
    ARETE = min(abs(oct - 0.50), min(a.y, dehors ? abs(a.y - a.x * 0.4142) : a.x - a.y));
    // flèches sombres sous la table : le dos de la pierre vu à travers elle
    FLECHE = TABLE * sat((0.085 - min(a.y, (a.x - a.y) * 0.7071)) * 16.0) * sat(r * 6.0 - 0.8) * sat((0.060 - px) * 40.0);
    float n = (s.x > 0.0 ? 1.0 : 0.0) + (s.y > 0.0 ? 2.0 : 0.0) + (e ? 4.0 : 0.0) + (dehors ? (demi ? 16.0 : 8.0) : 0.0);
    d = (e ? d.yx : d) * s * (1.0 - TABLE);
    d = vec2(o.x * d.x - o.y * d.y, o.x * d.y + o.y * d.x);
    // reflet de l'arme galbée ; celui de la facette (de près) ou de la pierre penchée au hasard et bombée (de plus loin) s'en écarte selon sa pente
    vec2 pt = mix((h.xy - 0.5) * 0.45 + q * 0.35, d + (h.yz - 0.5) * 0.24, NET) * FIN;
    vec3 rv = refl(incline(bombe(P, 3.8))), rf = normalize(rv + vec3(pt.x, pt.y, 0.6 * (pt.x - pt.y)) * 1.5);
    LISSE = decor(rv, 0.40);
    MASSE = min(lum3(LISSE), 1.4);
    LUM = min(lum3(decor(rf, mix(0.30, 0.05, NET))), 1.8);
    // éclat : une facette (ou la pierre) s'allume ou s'éteint selon l'angle
    float al = dot(NET > 0.5 ? rf : rv, vec3(2.9, 2.1, 2.5)) + (NET > 0.5 ? n * 0.618 * (1.0 - TABLE) : 0.0);
    ECLAT = fract(h.z + t * 0.030 + al);
    // contour : hexagone aux coins ronds, séparé du voisin par un filet de métal
    DANS = sat(min((1.0 - r) * rayon, 0.5 - max(ga.x, dot(ga, vec2(0.5, 0.8660254))) - FILET) / max(px, 0.02) + 0.5);
    // de plus loin, quartiers de la couronne et de la table en deux tons, à l'opposé l'un de l'autre
    TAILLE = mix(0.36 + 0.60 * sat(croix * 5.0 + 0.5), 0.58 + 0.42 * sat(0.5 - croix * 10.0), sat(1.6 - r2 * 5.0));
    // quelques pierres scintillent en croix : elles s'allument lentement, puis s'éteignent
    float tw = sat(sin(t * 0.8 + h.x * 60.0) * 3.0 - 2.0) * step(0.90, h.y) * FIN;
    ETOILE = tw * sat(1.05 - r) * sat(1.3 - ga.x * ga.y * 250.0);
}

// le pavé couvre les codes 1 (corps) et 0.94 (carcasse), pas 0.97 et 0.985 (petites pièces, poignées)
bool pavee() {
#ifdef PAVE_SEUL
    return true;
#endif
    return PART > 0.9925 || PART > 0.9 && PART < 0.955;
}
#endif

#if CAMO_ID == 1 || CAMO_ID == 35 || CAMO_ID == 41 || CAMO_ID == 43 || CAMO_ID == 44 || CAMO_ID == 49 || (CAMO_ID >= 80 && CAMO_ID <= 82) || (CAMO_ID >= 85 && CAMO_ID <= 87) || CAMO_ID == 97
// inégales qui ondulent et tournent autour de quelques yeux ; dessus de l'arme presque uni ; un seul reflet pour les deux aciers
// inclinaison de la surface, dans le repère de l'arme : bombée autour du canon comme une carrosserie (ciel en haut, horizon au milieu, sol en bas) ;
// k : force. Elle remonte au bas du chargeur : il garde un horizon
vec3 bombe(vec3 p, float k) {
    vec3 v = vec3(p.x * 0.16, abs(p.y + 0.03) - 0.100, p.z * 3.0) * k;
    return v / (1.0 + 0.75 * abs(v.y));
}
#endif

#if CAMO_ID == 1 || CAMO_ID == 12 || CAMO_ID == 35 || CAMO_ID == 41 || CAMO_ID == 43 || CAMO_ID == 44 || CAMO_ID == 49 || (CAMO_ID >= 80 && CAMO_ID <= 82) || (CAMO_ID >= 85 && CAMO_ID <= 87) || CAMO_ID == 97
// et s'allument doucement, deux ou trois sont pleines de miel
// normale de la face, penchée du vecteur v (repère de l'arme) : galbe, vagues et gravures s'additionnent dans v pour presque rien
vec3 incline(vec3 v) {
    vec3 a = dFdx(viewPos), b = dFdy(viewPos);
    vec2 f = vec2(dot(DPX, v), dot(DPY, v));
    float aa = dot(a, a), bb = dot(b, b), g = dot(a, b);
    vec3 t = a * (bb * f.x - g * f.y) + b * (aa * f.y - g * f.x);
    // face vue par la tranche : la pente reste bornée (jamais de point blanc sur le contour)
    return normalize(VN + t * (sqrt(aa / max(dot(DPX, DPX), 1e-20)) / max(aa * bb - g * g, aa * bb * 1e-4 + 1e-30)));
}
#endif

#if CAMO_ID == 1 || CAMO_ID == 41 || CAMO_ID == 44 || CAMO_ID == 81 || CAMO_ID == 82 || CAMO_ID == 87
// arêtes vives de la face : 1 au bord, 0 au-delà de w (unités de l'arme) ; s'efface sur les faces étroites et de loin
float arete(float w) {
    vec2 g = inversesqrt(QX * QX + QY * QY + 1e-20) * (PX * (0.707 / w));
    vec2 t = clamp(1.0 - (0.5 - abs(quadUV)) * g, 0.0, 1.0) * clamp(g * 0.7 - 1.0, 0.0, 1.0);
    return max(t.x, t.y) * sat(1.6 - PX * (1.5 / w));
}
#endif

#if CAMO_ID == 1 || CAMO_ID == 12 || CAMO_ID == 35 || CAMO_ID == 41 || CAMO_ID == 85 || CAMO_ID == 97
// motif à plat : (x, y) sur les côtés, (x, z) sur le dessus, (z, y) aux bouts ; X et Y : ses axes dans le repère de l'arme. droit = 1 : redressé sur
// les faces penchées (jamais étiré) ; 0 : continu d'une face à sa voisine
vec2 plan(vec3 p, float droit, out vec3 X, out vec3 Y) {
    vec3 a = abs(cross(DPX, DPY)) * 1e4;
    bool bout = a.x > a.y && a.x > a.z, dessus = a.y > a.z * 1.05;
    float k = bout || droit < 0.5 ? 1.0 : sqrt(dot(a.yz, a.yz)) / max(max(a.y, a.z), 1e-12);
    X = bout ? vec3(0.0, 0.0, 1.0) : vec3(1.0, 0.0, 0.0);
    Y = (dessus && !bout ? vec3(0.0, 0.0, 1.0) : vec3(0.0, 1.0, 0.0)) * k;
    return vec2(dot(p, X), dot(p, Y));
}
#endif

#if CAMO_ID == 1 || CAMO_ID == 35 || CAMO_ID == 86
// modelé d'un dessin gravé (dessinPente()) sur la bande 0 < d < l : 1 sur le bord éclairé, -1 dans l'ombre. Il éclaire la matière sans pencher le
// reflet : rien ne grésille en mouvement. La lumière vient d'en haut et tourne avec le regard (r : refl())
float modele(vec3 d, vec3 r, float l) {
    float x = sat(d.x / l);
    return -dot(d.yz, vec2(0.6 * (r.x + r.z), 0.75)) * (4.0 * x * (1.0 - x));
}
#endif

#if CAMO_ID == 35 || CAMO_ID == 49 || CAMO_ID == 80 || CAMO_ID == 81 || CAMO_ID == 86 || CAMO_ID == 87
// laque polie : reflet net du décor, discret de face, miroir de biais ; les noirs restent noirs
vec3 laque(vec3 col, vec3 n, vec3 r, float force) {
    float f = 0.055 + 0.75 * LARGE * fresnel(regard(n));
    vec3 e = decor(r, mix(0.5, 0.03, LARGE));
    return col * (1.0 - 0.8 * f) + ton(e * min(e, vec3(1.4))) * (f * force);
}
#endif

#if CAMO_ID == 43 || CAMO_ID == 49
// trois hasards de la cellule de cel(q), exacts jusqu'à son bord (moins cher que celh())
vec3 tirage(vec3 q, float graine) {
    return fract(texelFetch(Sampler5, ivec2(floor(fract(biais(q) * 0.125) * 512.0)), 0).b * vec3(37.13, 61.71, 97.37) + graine);
}
#endif

#if CAMO_ID == 1
// ------------------------------------------------------------------ 1 Or (épique) : or massif poli miroir ; carcasse et crosse gravées de rinceaux d'armurier sur fond
vec3 camo(vec3 p) {
    NO_SHADE = 0.70;
    vec3 X, Y;
    vec2 u = plan(p, 1.0, X, Y) * 6.6 + vec2(0.12, 0.42);
    // gravure : volutes polies, modelées en relief, sur fond sablé à peine plus sombre
    vec3 d = dessinPente(0, 0, u, true);
    float ici = max(step(0.9, PART) * step(PART, 0.955), sat((-0.235 - p.x) * 60.0)) * sat(1.8 - PX * 700.0);
    float fond = ici * (1.0 - encrePx(d.x, pixelCase(u) * 1.4));
    vec3 r = refl(incline(bombe(p, 4.2)));
    vec3 e = decor(r, mix(0.5, 0.05, LARGE)) * 0.78 + decor(r, 0.5) * 0.26;
    float m = modele(d, r, 0.45) * ici;
    // bord éclairé des volutes, ombre du fond à leur pied
    e = mix(e, decor(r, 0.55) * 0.62, fond * 0.85) * (1.0 + 0.35 * arete(0.0036) + 1.3 * m - 0.50 * fond * sat(1.0 + d.x * 7.0)) + 0.7 * sat(m * 1.4 - 0.25);
    return orFin(e) * (1.0 - vec3(0.10, 0.14, 0.20) * fond) * reliefMetal(0.50);
}
#endif

#if CAMO_ID == 5
#define PIECES 0
// ------------------------------------------------------------------ 5 Diamant façon Call of Duty : tout le corps (carcasse, garde-main, crosse, rails) pavé de
// grands diamants : facettes franches, blanches ou presque noires, éclats bleus, violets et or pâle, scintillements en croix ; mince serti d'or sombre ;
// canon, chargeur, poignée et petites pièces en or poli
vec3 camo(vec3 p) {
    NO_SHADE = 0.7;
    if (pavee()) {
        pave(62.0, 0.535, 0.086);
        float r2 = dot(GEM, GEM);
        // chaque facette est un petit miroir : blanche, grise ou presque noire ; la table garde un voile du ciel
        float feuP = sat(abs(ECLAT - 0.5) * 6.0 - 0.60), mir = sat(LUM * 1.6 - 0.30);
        float vif = 0.64 * feuP + 0.38 * mir;
        float clair = mix(TAILLE * (0.78 + 0.16 * feuP), mix(0.04 + 1.08 * vif, 0.50 + 0.50 * vif, TABLE), NET) * (1.0 - 0.45 * FLECHE);
        vec3 pierre = mix(mix(hexc(0x5c677b), hexc(0x10141d), NET), vec3(1.0), sat(clair));
        // feu : bleu, violet ou or pâle dans quelques facettes de la couronne
        float c = fract(HASARD.x * 7.0 + (NET > 0.5 ? ECLAT * 3.0 : 0.0));
        vec3 feuC = c < 0.10 ? vec3(0.32, 0.56, 1.15) : c < 0.18 ? vec3(0.72, 0.42, 1.15) : vec3(1.15, 0.90, 0.50);
        pierre = mix(pierre, feuC * (0.45 + 0.70 * clair), c < 0.27 ? mix(0.10, 0.80 * (1.0 - TABLE), NET) : 0.0);
        pierre *= (0.82 + 0.40 * MASSE) * (1.0 - 0.50 * NET * sat(1.0 - ARETE * 34.0));
        vec3 serti = hexc(0x1a1003) + LISSE * vec3(0.30, 0.19, 0.06);
        vec3 col = mix(serti, pierre * (1.06 - 0.16 * r2), DANS);
        // de loin : argent scintillant, qui garde le volume de l'arme
        vec3 loin = vec3(0.86, 0.89, 0.95) * (0.50 + 0.50 * MASSE);
        EM = (pierre * (0.10 * DANS) + vec3(1.25, 1.22, 1.15) * ETOILE) * FIN;
        return mix(loin, col, FIN);
    }
    RELIEF = reliefTexture(BASE_COL);
    vec3 r = refl(incline(bombe(p, 4.2)));
    return orFin((decor(r, 0.10) * 0.78 + decor(r, 0.5) * 0.26) * (1.0 + 0.55 * arete(0.0036))) * reliefMetal(PART > 0.978 ? 0.30 : 0.60);
}
#endif

#if CAMO_ID == 12
// ------------------------------------------------------------------ 12 Nid d'abeille (épique) : tuiles hexagonales de céramique noire mate ; quelques-unes sont en or
vec3 camo(vec3 p) {
    NO_SHADE = 0.35;
    const float ECH = 19.0;
    vec3 X, Y;
    vec2 u = plan(p, 0.0, X, Y) * ECH, id;
    float h = hexa(u, id);
    vec2 g = u - id;
    float a = h1(floor(id * 2.0 + 0.5));
    // essaim : les tuiles d'or se groupent autour de deux ou trois foyers, le miel à côté
    float essaim = a * 0.62 + nuad(vec3(id / ECH, 0.0) * vec3(3.4, 4.6, 1.0) + 6.3).x * 1.05;
    float dore = step(1.02, essaim), miel = step(0.945, essaim) * (1.0 - dore);
    float joint = sat((0.045 - h) / max(PX * ECH, 0.02) + 0.5), bis = sat(1.0 - (h - 0.045) * 11.0) * pres(0.012);
    vec2 s = g * (bis * 1.3 + 0.10) + (vec2(a, fract(a * 7.3)) - 0.5) * 0.10;
    vec3 n = incline(X * s.x + Y * s.y), r = refl(n), m = decor(r, 0.55), net = decor(r, 0.14);
    vec3 noir = hexc(0x131417) * (0.80 + 0.35 * a) + m * (0.035 + 0.13 * bis + 0.25 * fresnel(regard(n)));
    // miel : ambre translucide, plus clair au fond et vers le bas de l'alvéole, bombé et brillant
    float prof = sat(h * 2.4 + 0.10 - 0.55 * g.y);
    vec3 ambre = ramp4(prof, hexc(0x4a1c00), hexc(0xa84e02), hexc(0xef9a10), hexc(0xffd45c)) * (0.62 + 0.40 * lum3(m)) + net * net * 0.14;
    vec3 col = dore > 0.5 ? orFin(net * 0.8 + 0.16 + 0.20 * bis) : miel > 0.5 ? ambre : noir;
    float bat = 0.675 + 0.325 * sin(CamoTime * 0.9 + a * 40.0);
    EM = hexc(0xffa81e) * (dore * (joint * 0.55 + bis * 0.16 + 0.10) * bat + miel * (1.0 - joint) * 0.10 * prof);
    return mix(col * reliefMetal(0.8), hexc(0x050506), joint);
}
#endif

#if CAMO_ID == 35
// ------------------------------------------------------------------ 35 Genesis (épique) : émeraude polie, veines claires prises dans la profondeur ; un feuillage d'or
// en relief court sur la crosse, l'avant et le chargeur et s'efface au milieu ; petites pièces en or
#define PIECES 3
vec3 camo(vec3 p) {
    NO_SHADE = 0.45;
    vec3 X, Y;
    vec2 u = plan(p, 1.0, X, Y) * 5.4 + vec2(0.62, 0.28);
    // feuillage : aminci jusqu'à disparaître vers le milieu de l'arme
    vec3 d = dessinPente(0, 1, u, true);
    d.x -= 1.3 * (1.0 - max(sat((abs(p.x + 0.085) - 0.085) * 14.0), sat((0.005 - p.y) * 16.0)));
    float or_ = encrePx(d.x, pixelCase(u) * 1.6);
    vec3 n = incline(bombe(p, 3.8)), r = refl(n), e = decor(r, 0.24);
    vec3 b = nua(p * vec3(4.4, 7.0, 7.0) + 3.0);
    // veines : traits menthe au fond de la pierre (l'angle les décale : profondeur)
    float dv = crete(b.y + 0.03 * r.x, 0.040);
    vec3 col = ramp4(sat(0.05 + 1.15 * (b.x - 0.5) + 0.40 * lum3(e)), hexc(0x000c07), hexc(0x00351f), hexc(0x017d49), hexc(0x35d68c));
    col += hexc(0x3fe6a0) * (dv * dv * 0.55 * b.z);
    col = laque(col * (1.0 - 0.55 * sat(1.0 + d.x * 4.0)), n, r, 1.0);
    // or bombé : plus sombre au contact de la pierre, éclairé d'un côté
    float m = modele(d, r, 0.45);
    return mix(col, orFin(e * (0.60 + 1.2 * m + sat(d.x * 6.0)) + 1.1 * sat(m * 1.4 - 0.25)), or_) * mix(1.0, RELIEF, 0.4);
}
#endif

#if CAMO_ID == 41
// ------------------------------------------------------------------ 41 Damascus : acier plié et replié, gris satiné sur gris clair : fines couches de largeurs
vec3 camo(vec3 p) {
    NO_SHADE = 0.65;
    vec3 X, Y;
    vec2 uv = plan(p, 1.0, X, Y);
    // pliage : un plan strié tordu trois fois ; rien que des sinus : courbes lisses à toute distance
    vec2 s = uv * vec2(12.0, 17.0) + vec2(4.9, 0.6);
    s += 1.10 * sin(s.yx * vec2(0.95, 0.85) + vec2(1.7, 0.4));
    s += 0.58 * sin(s.yx * vec2(1.90, 1.70) + vec2(0.2, 2.9));
    s += 0.18 * sin(s.yx * vec2(4.70, 4.10) + vec2(4.1, 1.3));
    float v = (s.y + 0.30 * s.x) * 7.2;
    v += 1.5 * sin(v * 0.31 + 1.0);                                        // couches serrées ici, larges là
    float fw = fwidth(v), k = floor(v), x = v - k, h = h1(vec2(k, 6.0));
    float la = 0.24 + 0.46 * h, d = la - abs(x - 0.5) * 2.0;
    float claire = mix(sat(d / max(fw * 2.0, 0.10) + 0.5), la, sat(fw * 1.6 - 0.35));
    // dessus de l'arme : presque uni
    claire = mix(claire, 0.45, 0.65 * step(0.5, Y.z));
    // un miroir satiné un peu ondulé, le même pour les deux aciers
    vec3 b = bombe(p, 5.0);
    b.xy += (nuad(p * vec3(3.0, 5.0, 5.0)).xy - 0.5) * 0.9;
    vec3 r = refl(incline(b));
    float e = min(lum3(decor(r, 0.11)), 1.5), m = lum3(decor(r, 0.5));
    // deux gris, deux polis ; filet clair au bord des couches, comme une gravure à l'acide
    float bo = sat(1.0 - abs(d) * 6.0) * sat(1.2 - fw * 4.0);
    float c = mix(0.200, 0.410, claire) * (0.88 + 0.22 * h) * (0.36 + 0.62 * e + 0.50 * m) + (0.105 + 0.040 * claire) * e * e + 0.09 * bo * m;
    // lueur satinée au ras de l'horizon : un long trait doux court sur l'acier
    float ras = sat(1.0 - abs(r.y - 0.05) * 2.0);
    c += (0.10 + 0.10 * claire) * ras * ras;
    c -= 0.45 * max(c - 0.52, 0.0);
    return vec3(0.975, 0.99, 1.02) * c * reliefMetal(0.8) + arete(0.0040) * 0.10 * m;
}
#endif

#if CAMO_ID == 43
// ------------------------------------------------------------------ 43 Obsidienne (épique) : verre volcanique noir et profond, larges cassures en coquille aux ondes
vec3 camo(vec3 p) {
    NO_SHADE = 0.60;
    vec3 w = nuad(p * vec3(5.0, 7.5, 7.5));
    vec3 q = p * vec3(6.2, 8.6, 8.6) + vec3(2.0, 5.0, 0.0);
    q.xy += (w.xy - 0.5) * 0.8;
    vec3 c = cel(q), h = tirage(q, 0.3);
    // cassure en coquille : creusée en s'éloignant du point frappé, ondes de plus en plus serrées vers le bord
    float onde = sin(c.y * c.y * 46.0 + h.x * 6.0) * pres(0.008) * sat(c.y * 2.5);
    vec3 v = bombe(p, 2.6);
    v.xy += (h.xy - 0.5) * 0.60 + (h.yz - 0.5) * (c.y * 1.8 + onde * 0.46);
    vec3 n = incline(v), r = refl(n);
    float L = min(lum3(decor(r, mix(0.5, 0.05, LARGE))), 1.15), f = fresnel(regard(n)) * LARGE;
    // le décor ne s'y voit qu'en gris violet sombre, jamais blanc ; de biais, il s'éclaire
    vec3 col = hexc(0x050407) + mix(hexc(0x4a2f86), hexc(0xb9adda), sat(L - 0.35)) * (L * L * (0.175 + 0.55 * f));
    // bord des coquilles : violet vif d'un côté, dans l'épaisseur du verre, sous un fil clair
    float px = PX * 6.4, bo = sat(1.0 - c.x * 6.5) * (0.25 + 0.75 * step(0.42, h.x));
    col += hexc(0x6a2ce0) * (bo * bo * (0.42 + 0.30 * onde)) + hexc(0xc9b4ff) * (trait(c.x, 0.010, px) * 0.40 * (0.3 + 0.7 * L));
    float or_ = trait(c.x, 0.0115, px) * smoothstep(0.50, 0.53, w.z);
    return mix(col, orFin(vec3(0.42 + 0.75 * L + 0.35 * onde)), or_) * reliefMetal(0.8);
}
#endif

#if CAMO_ID == 44
// ------------------------------------------------------------------ 44 Chrome liquide (légendaire, animé) : miroir parfait ; l'horizon court le long de l'arme
vec3 camo(vec3 p) {
    float t = CamoTime;
    NO_SHADE = 0.75;
    // houle : deux bruits lents qui glissent vers la bouche
    vec3 q = p * vec3(2.6, 3.8, 3.8);
    vec3 w = nuad(q + vec3(-t * 0.05, t * 0.012, 0.0)) - 0.5;
    vec3 a = nuad(q * 1.9 + 1.8 * w + vec3(-t * 0.09, 0.0, 0.0)) - 0.5;
    vec3 v = bombe(p, 4.8) + w * vec3(1.6, 2.0, 1.4) + a * vec3(0.70, 1.0, 0.7);
    vec3 r = refl(incline(v));
    vec3 e = decor(r, mix(0.55, 0.015, LARGE));
    e = mix(vec3(lum3(e)), e, 0.45);                                       // argent : le bleu du ciel à peine
    vec3 m = min(e, vec3(1.0));
    // miroir : noirs profonds, blancs francs
    return ton(e * (0.34 + 0.62 * m) + hexc(0x0c0e13)) * reliefMetal(0.8) + arete(0.0032) * 0.14 * m;
}
#endif

#if CAMO_ID == 49
// ------------------------------------------------------------------ 49 Améthyste (épique) : géode ouverte sur le chargeur et la carcasse, une autre dans la crosse :
vec3 camo(vec3 p) {
    NO_SHADE = 0.50;
    vec3 w = nua(p * vec3(5.0, 7.5, 7.5) + 2.0) - 0.5;
    // distance au bord des géodes (négative dedans)
    vec2 c0 = (p.xy - vec2(-0.015, -0.035)) * vec2(1.0, 0.72), c1 = (p.xy - vec2(-0.365, 0.075)) * vec2(0.62, 1.25);
    float d = min(length(c0) - 0.105, length(c1) - 0.040) + w.x * 0.055 + w.y * 0.02;
    float fd = max(fwidth(d), 1e-5), dans = sat(0.5 - d / fd);
    // cristaux : grands éclats penchés, retaillés de facettes plus petites
    vec3 q = p * vec3(33.0, 27.0, 27.0) + 4.0, c = cel(q), h = tirage(q, 0.4), k = tirage(q * 1.9 + 5.0, 0.7);
    vec3 v = bombe(p, 3.4);
    v.xy += ((h.xy - 0.5) * 1.5 + (k.xy - 0.5) * 0.8) * dans;
    vec3 n = incline(v), r = refl(n), e = decor(r, 0.10);
    float L = min(lum3(e), 1.5);
    vec3 cristal = ramp5(sat(0.34 * L + 0.16 * k.z + 0.26 * (h.z - 0.5) + 0.34 * sat(1.0 - c.y * 1.9)), hexc(0x0e0224), hexc(0x43119a), hexc(0x7f30ea), hexc(0xb98cff), hexc(0xf3e8ff));
    cristal = cristal * (1.0 - 0.60 * trait(c.x, 0.034, PX * 31.0)) * (0.50 + 0.50 * sat(-d * 70.0)) + e * e * 0.06;
    // agate : anneaux inégaux qui suivent le bord, de moins en moins marqués dans la pierre
    float a = d / 0.0085 + w.z * 1.4, id = floor(a), hb = h1(vec2(id, 4.0));
    float filet = sat((0.16 + 0.22 * hb - abs(a - id - 0.5)) / max(fd * 118.0, 0.02) + 0.5);
    vec3 agate = mix(hexc(0x8a6ac8), hexc(0xf3edfa), sat(1.15 - 0.30 * id + 0.35 * (hb - 0.5)));
    agate = mix(agate, hexc(0x4a2496), filet * (0.35 + 0.5 * hb));
    // pierre lisse : violet nuit, couches de plus en plus discrètes
    vec3 pierre = mix(hexc(0x120529), hexc(0x35117a), sat(0.45 + 1.7 * w.x)) + hexc(0x7a4fd6) * (filet * sat(1.0 - d * 6.0) * (0.10 + 0.22 * hb));
    vec3 col = mix(laque(d > 0.027 ? pierre : agate, n, r, 1.1), cristal, dans);
    EM = cristal * dans * 0.10;
    return col * reliefMetal(0.7);
}
#endif

#if CAMO_ID == 80
// ------------------------------------------------------------------ 80 Opale (épique) : nacre laiteuse et polie ; de grands feux calmes (bleu, vert d'eau, rose)
// flottent sous la surface et changent avec l'angle ; petites pièces en or
#define PIECES 3
vec3 camo(vec3 p) {
    NO_SHADE = 0.45;
    vec3 n = incline(bombe(p, 3.4)), r = refl(n);
    // l'angle décale les feux : ils sont sous la surface
    vec3 q = p * vec3(2.8, 4.6, 4.6) + vec3(3.0, 0.0, 0.0) + r * 0.05;
    vec3 w = nuad(q + vec3(CamoTime * 0.006, 0.0, 0.0)) - 0.5, a = nua(q * 1.5 + 2.0 * w);
    float L = lum3(decor(r, 0.45));
    vec3 lait = mix(hexc(0xbfcbe0), hexc(0xf4efe9), sat(0.25 + 0.55 * L + 0.7 * (a.y - 0.5)));
    // feux : grandes plages aux bords francs d'un côté, fondus de l'autre
    float feux = smoothstep(0.42, 0.56, a.x) * (0.55 + 0.45 * smoothstep(0.80, 0.56, a.x));
    vec3 teinte = ramp6(fract(a.z * 1.7 + 0.45 * r.y + 0.30 * r.x + 1.2 * w.y), hexc(0x2f5cff), hexc(0x10b4f4), hexc(0x2fe0a8), hexc(0xf7e07a), hexc(0xff86b4), hexc(0x7a5cff));
    EM = teinte * feux * 0.08;
    return laque(mix(lait, teinte, feux * 0.62) * (0.62 + 0.36 * L), n, r, 1.2) * reliefMetal(0.75);
}
#endif

#if CAMO_ID == 81
// ------------------------------------------------------------------ 81 Marbre noir (légendaire) : Nero Marquina poli miroir ; de grandes veines blanches qui s'ouvrent
// puis se perdent en ramifications grises, une veine d'or incrustée ; canon, poignée et petites pièces en or
#define PIECES 3
vec3 camo(vec3 p) {
    NO_SHADE = 0.60;
    vec3 a = nua(p * vec3(3.0, 5.0, 5.0) + 2.0);
    vec2 q = biais(p) + (a.xy - 0.5) * 0.030;
    vec2 u1 = q * 2.6 + vec2(0.10, 0.62), u2 = q * 1.9 + vec2(0.42, 0.30);
    float d1 = dessinRepete(0, 3, u1), d2 = dessinRepete(0, 4, u2);
    // fond : noir à nuages gris, plus clair près des veines (halo laiteux)
    float halo = sat(1.0 + d1), or_ = encrePx(d2 - 0.008, pixelCase(u2));
    vec3 col = mix(hexc(0x040405), hexc(0x24252b), a.y * a.y * 1.3) + hexc(0xb8b5ae) * (halo * halo * halo * 0.10 * a.x);
    // plus la veine est large, plus elle est blanche ; les fines restent grises
    col = mix(col, mix(vec3(0.53), vec3(1.12, 1.10, 1.06), sat(d1 * 15.0 + 0.10)), encrePx(d1 + 0.01, pixelCase(u1)));
    vec3 n = incline(bombe(p, 4.0)), r = refl(n);
    col = laque(col, n, r, 1.5) * (1.0 - 0.5 * sat(1.0 + d2 * 5.0));
    vec3 e = decor(r, 0.18);
    return (mix(col, orFin(e + 0.12), or_) + arete(0.0036) * 0.09 * e) * reliefMetal(0.7);
}
#endif

#if CAMO_ID == 82
// ------------------------------------------------------------------ 82 Patine (rare) : acier jaspé (trempe à cœur) : grandes flammes bleu cobalt, ourlées de violet,
vec3 camo(vec3 p) {
    NO_SHADE = 0.65;
    // chaleur de la trempe : grandes plages aux bords fins et déchiquetés
    vec3 q = p * vec3(3.1, 5.0, 5.0) + vec3(0.4, 5.2, 0.0);
    vec3 w = nuad(q) - 0.5;
    vec3 a = nua(q * 1.15 + 1.5 * w), b = nua(q * 5.0 + 2.6 * w + 5.0);
    float h = sat((a.x + 0.26 * (b.x - 0.5) - 0.265) * 2.2);
    vec3 teinte = ramp6(h, hexc(0xcdd2da), hexc(0xe8b552), hexc(0xb35a30), hexc(0x642398), hexc(0x1535bd), hexc(0x3a93f2)) * (0.80 + 0.40 * b.z);
    // voile d'or pâle qui traverse les bleus
    teinte = mix(teinte, hexc(0xf0d28a), 0.65 * sat(b.y * 4.0 - 2.55));
    vec3 r = refl(incline(bombe(p, 4.4)));
    float e = min(lum3(decor(r, 0.10)), 1.5), m = lum3(decor(r, 0.5));
    // le métal teinte son reflet ; seuls les éclats du soleil restent blancs
    vec3 col = teinte * (0.17 + 0.66 * e + 0.32 * m) + max(e - 0.95, 0.0) * 0.35 + arete(0.0036) * (0.10 + 0.25 * teinte) * m;
    return ton(col) * reliefMetal(0.8);
}
#endif

#if CAMO_ID == 84
#define PIECES 0
// ------------------------------------------------------------------ 84 Rubis : frère du Diamant : corps pavé de grands rubis aux facettes contrastées, sertis d'or
// noir ; canon, chargeur, poignée et petites pièces en or noir poli. Les rubis rougeoient un peu à l'ombre (fluorescence)
vec3 camo(vec3 p) {
    NO_SHADE = 0.6;
    if (pavee()) {
        pave(68.0, 0.535, 0.086);
        float r2 = dot(GEM, GEM);
        float vie = sat(abs(ECLAT - 0.5) * 6.0 - 0.95), mir = sat(LUM * 1.5 - 0.35);
        // chaque facette va du grenat presque noir au rouge vif puis au rose
        float v = mix(0.20 + 0.27 * TAILLE * (0.80 + 0.20 * vie), mix(0.01 + 0.44 * vie + 0.36 * mir, 0.30 + 0.20 * vie + 0.16 * mir, TABLE), NET);
        v = v * (1.0 - 0.40 * FLECHE) + 0.14 * (MASSE - 0.5);
        vec3 pierre = ramp5(sat(v), hexc(0x1a0004), hexc(0x7d0014), hexc(0xe0102e), hexc(0xff5570), hexc(0xffe3e8));
        pierre *= (0.60 + 0.46 * MASSE) * (1.0 - 0.50 * NET * sat(1.0 - ARETE * 34.0));
        vec3 serti = hexc(0x060504) + LISSE * vec3(0.16, 0.12, 0.085);
        vec3 col = mix(serti, pierre * (1.0 - 0.35 * sat(r2 * 5.0 - 4.0)), DANS);
        vec3 loin = hexc(0xc40c2a) * (0.45 + 0.62 * MASSE);
        EM = (pierre * (0.16 * DANS) + vec3(1.25, 1.03, 1.08) * ETOILE) * FIN;
        return mix(loin, col, FIN);
    }
    // or noir : miroir sombre à reflets chauds
    RELIEF = reliefTexture(BASE_COL);
    vec3 n = incline(bombe(p, 4.2)), e = decor(refl(n), 0.06);
    return (hexc(0x0c0908) + ton(e * (0.30 + 0.70 * e)) * vec3(1.0, 0.84, 0.66) * (0.30 + 0.60 * LARGE * fresnel(regard(n))) + hexc(0x5a4028) * arete(0.0036) * 0.8) * reliefMetal(PART > 0.978 ? 0.30 : 0.7);
}
#endif

#if CAMO_ID == 85
// ------------------------------------------------------------------ 85 Forge (rare) : acier noir martelé, plaques assemblées par de gros cordons de soudure encore
vec3 camo(vec3 p) {
    NO_SHADE = 0.45;
    vec3 X, Y;
    vec2 u = plan(p, 1.0, X, Y) * vec2(24.0, 28.0) + 2.3;
    // martelage : chaque coup de marteau creuse une cuvette (cellules) ; sa pente, la variation de la distance à son centre
    vec3 c = cel(u);
    vec2 d = (vec2(cel(u + vec2(0.06, 0.0)).y, cel(u + vec2(0.0, 0.06)).y) - c.y) * (16.0 * c.y);
    float creux = sat(c.x * 5.0), fin = sat(1.7 - PX * 290.0);
    vec2 s = d * (0.90 * fin * creux);
    // cordons en travers de l'arme, un peu penchés
    const float W = 0.0085;
    float k = p.x * 6.2 + p.y * 1.6 - 0.02, ds = (k - floor(k + 0.5)) / 6.40, x = ds / W, cor = sat((1.0 - abs(x)) * W / PX + 0.5);
    float vague = fract((p.y + 0.5 * p.z) / 0.0075 + x * x * 0.8);
    vec3 v = bombe(p, 3.0) + (cor > 0.5 ? vec3(x * 1.1, (0.5 - vague) * 0.9 * pres(0.006), 0.0) : X * s.x + Y * s.y);
    vec3 r = refl(incline(v)), e = decor(r, 0.20) * 0.65 + decor(r, 0.5) * 0.35;
    vec3 acier = hexc(0x14161a) + e * min(e, vec3(0.9)) * vec3(0.30, 0.315, 0.34) * (0.70 + 0.38 * creux);
    // teintes de revenu de part et d'autre du cordon : bleu, violet, paille
    float z = abs(ds) / 0.034, chaud = smoothstep(0.44, 0.62, nuad(p * vec3(5.0, 7.0, 7.0) + 3.0).x);
    vec3 rev = ramp4(sat(z), hexc(0x4a74e0), hexc(0x8a4fb0), hexc(0xd8a45c), vec3(0.45));
    acier = mix(acier, acier * rev * 2.6 + rev * 0.025, sat(1.7 - z * 1.4) * 0.9);
    EM = feu(0.24 + 0.46 * chaud - 0.20 * vague) * (cor * chaud * 0.95) + hexc(0xff4a08) * (chaud * sat(1.0 - z * 1.6) * 0.14);
    return mix(acier, hexc(0x2a2624) + e * 0.26, cor) * reliefMetal(0.7);
}
#endif

#if CAMO_ID == 86
// ------------------------------------------------------------------ 86 Or craquelé (épique) : porcelaine blanche brisée puis réparée à l'or (kintsugi) : larges
vec3 camo(vec3 p) {
    NO_SHADE = 0.60;
    vec3 b = nua(p * vec3(4.0, 6.0, 6.0));
    vec2 u = biais(p) * 3.3 + vec2(0.42, 0.95);
    vec3 d = dessinPente(0, 5, u, true);
    d.x += 0.02 + 0.10 * b.z;
    float or_ = encrePx(d.x, pixelCase(u) * 1.7);
    vec3 n = incline(bombe(p, 3.8)), r = refl(n), e = decor(r, 0.30);
    // l'émail s'assombrit au bord de la couture ; craquelures très fines
    vec3 email = hexc(0xdedbd6) * (0.88 + 0.16 * b.x) * (1.0 - 0.36 * sat(1.0 + d.x * 3.0)) * (0.80 + 0.22 * lum3(e));
    email *= 1.0 - 0.15 * sat(1.4 - cel(p * vec3(30.0, 44.0, 44.0)).x * 32.0) * sat(b.y * 8.0 - 3.9);
    float m = modele(d, r, 0.36);
    return mix(laque(email, n, r, 1.7), orFin(e * (0.65 + 1.3 * m + 1.5 * sat(d.x * 6.0)) + 0.06 + 1.1 * sat(m * 1.4 - 0.25)), or_) * reliefMetal(0.30);
}
#endif

#if CAMO_ID == 87
// ------------------------------------------------------------------ 87 Dichroïque (épique) : laque caméléon : la teinte glisse du bleu profond au violet puis au magenta
vec3 camo(vec3 p) {
    NO_SHADE = 0.60;
    vec3 v = vec3(p.x * 0.16, p.y - 0.070, p.z * 3.0) * 4.2;
    v /= 1.0 + 0.75 * abs(v.y);
    v.xy += (nuad(p * vec3(1.7, 2.8, 2.8) + 2.0).xy - 0.5) * 0.7;
    vec3 n = incline(v), r = refl(n);
    float ar = arete(0.0036);
    float h = 0.42 + 0.46 * r.y + 0.10 * r.x + 0.55 * (0.62 - regard(n)) + 0.14 * ar;
    vec3 film = ramp6(sat(h), hexc(0x050b52), hexc(0x0b3df0), hexc(0x4a2cf6), hexc(0xa31df0), hexc(0xf522a8), hexc(0xffa27a));
    return laque(film * (0.20 + 0.85 * lum3(decor(r, 0.35)) + 0.18 * ar), n, r, 1.15) * reliefMetal(0.75);
}
#endif

#if CAMO_ID == 97
// ------------------------------------------------------------------ 97 Joyau impérial (légendaire) : émail rouge translucide sur un guilloché en soleil, treillis
// d'or fin, une perle à chaque croisement ; canon, poignée et petites pièces en or
#define PIECES 3
vec3 camo(vec3 p) {
    NO_SHADE = 0.45;
    vec3 X, Y;
    vec2 uv = plan(p, 0.0, X, Y);
    // losanges couchés le long de l'arme ; vc : écart au croisement le plus proche, vm : écart au cœur du losange
    const float T = 0.105, W = 0.0022, RP = 0.0048;
    vec2 g = vec2(uv.x + uv.y * 1.35, uv.x - uv.y * 1.35) / T, f = g - floor(g + 0.5), m = fract(g) - 0.5;
    vec2 vc = vec2(f.x + f.y, (f.x - f.y) * 0.7407) * (0.5 * T), vm = vec2(m.x + m.y, (m.x - m.y) * 0.7407) * (0.5 * T);
    float px = PX * 0.8, db = min(abs(f.x), abs(f.y)) * (T * 0.595), dc = length(vc), rm = length(vm) + 1e-5;
    // fil rond entre deux filets, perle sertie
    float fil = trait(db, W, px), or_ = max(max(fil, 0.9 * trait(db - 0.0052, 0.0006, px)), sat((RP + 0.0015 - dc) / px + 0.5)), perle = sat((RP - dc) / px + 0.5);
    vec2 s = (abs(f.x) < abs(f.y) ? vec2(0.64, 0.48) * sign(f.x) : vec2(0.64, -0.48) * sign(f.y)) * (fil * sat(db / W));
    s = perle > 0.5 ? vc * (1.5 / RP) : s;
    vec3 n = incline(bombe(p, 3.4) + X * s.x + Y * s.y), r = refl(n);
    vec3 e = decor(r, mix(0.5, 0.05, LARGE)), mat_ = decor(r, 0.5);
    // guilloché : le soleil s'allume dans deux secteurs opposés, qui tournent avec le regard ; ondes à peine marquées
    float ecl = dot(vm, vec2(r.x + r.z, r.y)) / rm, on = clamp(dessinPx(0, 6, vm / T + 0.5, PX * (0.707 / T)) * 3.0, -1.0, 1.0);
    vec3 email = ramp4(sat(0.04 + 0.30 * lum3(mat_) + 0.36 * ecl * ecl + 0.085 * on), hexc(0x2c0006), hexc(0x8e0416), hexc(0xd8142c), hexc(0xff5a5e));
    email *= (0.62 + 0.50 * sat(rm * 26.0)) * (1.0 - 0.45 * sat(1.0 - (db - W) * 260.0));
    float fr = 0.05 + 0.70 * LARGE * fresnel(regard(n));
    email += ton(e * min(e, vec3(1.4))) * fr;
    vec3 blanc = mix(vec3(0.62, 0.58, 0.60), vec3(1.0, 0.985, 0.96), sat(0.35 + 0.65 * lum3(mat_))) + e * e * 0.12;
    return mix(mix(email, orFin(e * 0.8 + mat_ * 0.25), or_), blanc, perle) * mix(1.0, RELIEF, 0.6);
}
#endif

// ================================================================== skins : énergies et espace
#if CAMO_ID == 6 || CAMO_ID == 8 || CAMO_ID == 9 || (CAMO_ID >= 30 && CAMO_ID <= 34) || (CAMO_ID >= 37 && CAMO_ID <= 40) || CAMO_ID == 42 || CAMO_ID == 45 || CAMO_ID == 70
// fin et très lumineux, un soleil qui se lève en un point et glisse lentement ; au-dessus, le noir et quelques étoiles
// l'arme dépliée : x le long du canon, y en travers depuis le dessus ; continu des côtés aux biseaux et au dessus (pas de traînées)
vec2 deplie(vec3 p) {
    return vec2(p.x + 0.22 * p.z, p.y - 0.85 * abs(p.z - 0.004));
}
#endif

#if CAMO_ID == 6 || CAMO_ID == 32 || CAMO_ID == 33 || CAMO_ID == 39
// coulées : le plan plié par des sinus emboîtés ; formes lisses, sans grain ni répétition visible
vec2 coulee(vec2 q, float t) {
    q += 0.62 * sin(q.yx * vec2(1.27, 1.63) + vec2(t, 1.3 - t));
    q += 0.46 * sin(q.yx * vec2(2.31, 1.93) + vec2(2.1 - t, 0.7 * t));
    return q + 0.22 * sin(q.yx * vec2(4.3, 3.7) + vec2(0.6 * t, 4.0));
}
#endif

#if CAMO_ID == 6 || CAMO_ID == 8 || CAMO_ID == 9 || (CAMO_ID >= 31 && CAMO_ID <= 34) || (CAMO_ID >= 36 && CAMO_ID <= 40) || CAMO_ID == 42 || CAMO_ID == 45 || CAMO_ID == 70
// tranche qui s'étire vers la crosse et la bouche, étoiles déviées ; tout le reste est noir
// direction reflétée, courbée selon la hauteur sur l'arme : l'horizon du décor court le long d'elle, comme sur une carrosserie (même effet que galbe(),
// sans calculer les axes de chaque face) ; d : ondulation de la surface
vec3 reflet(vec3 p, vec3 d) {
    float a = dot(p, vec3(0.0, 8.0, 4.4)) - 0.56;
    vec3 r = refl(VN) + d;
    r.y += a / (1.0 + 0.6 * abs(a));
    return r * inversesqrt(dot(r, r) + 1e-6);
}
#endif

#if CAMO_ID == 6 || CAMO_ID == 8 || CAMO_ID == 9 || CAMO_ID == 31 || CAMO_ID == 33 || CAMO_ID == 34 || CAMO_ID == 36 || CAMO_ID == 37 || CAMO_ID == 39 || CAMO_ID == 45 || CAMO_ID == 70
// vernis épais sur une couleur : reflet net, plus fort de biais ; f0 : part vue de face
vec3 laque(vec3 col, vec3 r, float rugo, float f0, vec3 teinte) {
    float f = f0 + 0.42 * LARGE * fresnel(NDV);
    vec3 e = min(decor(r, rugo), vec3(1.4));
    return col * (1.0 - 0.6 * f) + e * (0.35 + 0.65 * e) * (teinte * f);
}
#endif

#if CAMO_ID == 6 || CAMO_ID == 8 || CAMO_ID == 9 || CAMO_ID == 36 || CAMO_ID == 37 || CAMO_ID == 39
// point vu à la profondeur 1 sous la surface : son déplacement dans le repère de l'arme (vraie parallaxe), borné de biais
vec3 dessous() {
    vec3 a = dFdx(viewPos), b = dFdy(viewPos);
    float aa = dot(a, a) + 1e-20;
    vec3 d = DPX * (dot(OEIL, a) / aa) + DPY * (dot(OEIL, b) / (dot(b, b) + 1e-20));
    return d * (sqrt(aa / (dot(DPX, DPX) + 1e-20)) / max(NDV, 0.35));
}
#endif

#if CAMO_ID == 32 || CAMO_ID == 34 || CAMO_ID == 70
// l'arme vue de côté, sans décalage entre les reliefs (un trait fin ne s'y casse pas) ; seuls le dessus et le dessous sont dépliés
vec2 profil(vec3 p) {
    vec3 n = abs(cross(DPX, DPY));
    float z = n.y > 2.0 * n.z + n.x ? 1.0 : 0.0;
    return vec2(p.x + 0.22 * p.z * z, p.y - 0.85 * abs(p.z - 0.004) * z);
}
#endif

#if CAMO_ID == 34 || CAMO_ID == 70
// nuages sans leurs détails : grandes formes
vec3 lisse(vec2 q) {
    return textureLod(Sampler4, q * 0.125, 3.0).rgb;
}
#endif

#if CAMO_ID == 6
// ------------------------------------------------------------------ 6 Dark Matter : liquide violet et noir ; grandes coulées de soie au bord lumineux, noir profond entre elles,
vec3 camo(vec3 p) {
    // le liquide va et vient autour de sa plus belle forme : il ne s'en éloigne jamais
    float t = 0.32 + 0.34 * sin(CamoTime * 0.21);
    NO_SHADE = 0.5;
    vec3 bas = dessous();
    vec2 a = coulee(deplie(p) * vec2(4.2, 9.0) + vec2(0.4, 0.0), t);
    float v = a.y * 0.82 + a.x * 0.26, k = floor(v), b = v - k, fv = max(fwidth(v), 1e-4);
    // une coulée : bord net et clair, corps de soie qui s'assombrit, un peu de lueur devant le bord
    float fil = nua(vec2(a.x * 0.45, v * 4.5)).x;
    float x = exp2(-5.4 * b), x2 = x * x;
    float nappe = (0.95 * x * (0.45 + 1.1 * fil) + 0.34 * x2 * x2 * x) * sat(b / fv) * (0.55 + 0.45 * fract(k * 0.618 + 0.35)) + 0.16 * exp2(16.0 * b - 16.0);
    nappe = sat(nappe * 1.10 - 0.06) * sat(fv / PX * 0.22);
    // la nappe du dessous : les mêmes plis pris dans l'autre sens, plus bas (ils glissent sous la première quand l'arme bouge)
    float w = a.x * 0.46 - a.y * 0.38 + dot(bas, vec3(0.16, 0.34, 0.20)), bw = w - floor(w), fond = exp2(-9.0 * bw) * sat(bw * 30.0);
    vec3 col = ramp5(nappe, hexc(0x000001), hexc(0x2a0680), hexc(0x8a1cf0), hexc(0xff4ef0), hexc(0xfff0ff));
    col += hexc(0x2430d8) * (fond * sat(1.0 - nappe * 3.0) * 0.34);
    vec2 s = etoiles(p + bas * 0.07, 34.0, 0.046, 0.62);
    EM = col * 0.52 + s.x * sat(1.0 - nappe * 4.0);
    // la surface du liquide est bombée : le reflet suit les coulées
    return laque(col * 0.8, reflet(p, vec3(0.20, 0.30, 0.24) * sin(a.x + a.y)), 0.04, 0.035, vec3(0.92, 0.86, 1.0)) * reliefMetal(0.7);
}
#endif

#if CAMO_ID == 8
// ------------------------------------------------------------------ 8 Galaxie : une spirale vue de biais, coeur d'or sur la carcasse, bras bleus qui s'étirent vers la crosse et la
vec3 camo(vec3 p) {
    NO_SHADE = 0.5;
    vec3 bas = dessous(), q = p + bas * 0.020;
    vec2 u = deplie(q), d = vec2(q.x + 0.090, q.y - 0.086 - 0.06 * q.x);
    vec3 f = nua(u * vec2(5.5, 9.0) + vec2(6.3, 1.0)), g = nua(u * vec2(15.0, 24.0) + f.xy * 1.6);
    // spirale aplatie : l'angle recule avec le logarithme de la distance ; elle tourne à peine
    vec2 e = d * vec2(1.0, 2.7) + (f.xy - 0.5) * 0.060;
    float r = length(e) + 1e-3, w = 3.5 * log2(r) - CamoTime * 0.05;
    // cos(2 x angle + w) sans arc tangente
    vec2 o = e / r;
    float bras = 0.5 + 0.5 * dot(vec2(o.x * o.x - o.y * o.y, -2.0 * o.x * o.y), vec2(cos(w), sin(w)));
    float disque = exp2(-r * 5.2) * sat(r * 16.0 - 0.15), coeur = exp2(-r * r * 900.0);
    float gaz = disque * (0.10 + 1.0 * bras * bras) * (0.35 + 1.15 * g.x) + 0.60 * sat(f.z * 2.6 - 1.20) * (0.4 + g.x) * (1.0 - coeur);
    vec3 col = ramp5(sat(gaz * 0.80), hexc(0x000106), hexc(0x041440), hexc(0x1448b0), hexc(0x4e98f0), hexc(0xbcd8ff));
    col = mix(col, hexc(0xff3f8e) * (0.35 + 0.9 * gaz), sat(g.z * 7.0 - 3.85) * sat(gaz * 2.6 - 0.45) * 0.70);
    col *= 1.0 - 0.80 * sat(g.y * 5.5 - 2.6) * sat(1.6 * disque + 0.35);
    col += hexc(0xffcf80) * (coeur * 0.66) + hexc(0xff7a28) * (exp2(-r * 26.0) * 0.46);
    vec2 s1 = etoiles(p + bas * 0.085, 60.0, 0.055, 0.62), s2 = etoiles(p + bas * 0.050 + 0.3, 21.0, 0.040, 0.55);
    EM = col * 0.45 + mix(vec3(0.72, 0.86, 1.0), vec3(1.0, 0.92, 0.82), s2.y) * ((s1.x * 0.35 + s2.x * 1.1) * (1.0 - coeur));
    return laque(col * 0.8, reflet(p, vec3(0.0)), 0.04, 0.035, vec3(0.90, 0.95, 1.0)) * reliefMetal(0.7);
}
#endif

#if CAMO_ID == 9
// ------------------------------------------------------------------ 9 Plasma : arcs électriques nets, blancs à coeur et bleus autour, figés sous un vernis noir profond ; un seul
vec3 camo(vec3 p) {
    NO_SHADE = 0.45;
    vec2 u = deplie(p) / 0.40 + vec2(0.30, 0.335), w = deplie(p + dessous() * 0.020) / 0.27 + vec2(0.1, 0.62);
    float px = PX * 1.77, d = lireCase(1, 1, fract(u), px);
    float coeur = encrePx(d - 0.02, px), halo = sat(1.0 + d), fond = sat(1.0 + lireCase(1, 1, fract(w), px * 1.5));
    halo *= halo;
    halo *= halo;
    float foyer = exp2(-(p.x + 0.08) * (p.x + 0.08) * 34.0);
    vec3 bleu = mix(hexc(0x1a7cff), hexc(0x9a3cff), foyer);
    vec3 col = mix(hexc(0x01030a) + bleu * (halo * 0.85 + fond * fond * fond * 0.14), hexc(0xd4f4ff), coeur);
    EM = (bleu * (halo * 0.55) + vec3(0.80, 0.95, 1.0) * (coeur * 0.75)) * (0.55 + 0.45 * foyer);
    return laque(col * 0.8, reflet(p, vec3(0.0)), 0.05, 0.05, vec3(0.84, 0.92, 1.0)) * reliefMetal(0.7);
}
#endif

#if CAMO_ID == 30
// ------------------------------------------------------------------ 30 Solaire : la surface du soleil sur la crosse, grain fin et une grande tache sombre, plus rouge vers son bord ;
vec3 camo(vec3 p) {
    NO_SHADE = 0.5;
    vec2 u = deplie(p), d = vec2(p.x + 0.86, p.y - 0.060);
    float h = length(d) - 0.725;                                         // hauteur au-dessus du bord
    // surface : grandes coulées de plasma, grain fin par-dessus
    vec3 g = nua(u * vec2(6.0, 11.0) + vec2(CamoTime * 0.012, 0.0));
    float sol = 0.52 + 1.15 * (g.x - 0.5) + 0.55 * (nua(u * vec2(34.0, 46.0) + g.xy * 5.0).y - 0.5);
    // tache : coeur noir, pénombre
    float ta = 0.0175 - length(u - vec2(-0.365, 0.096)) + 0.014 * (g.y - 0.5);
    sol *= 1.0 - 0.50 * sat(1.0 + ta * 95.0) - 0.42 * sat(ta * 170.0);
    sol *= 0.62 + 0.38 * sat(-h * 6.0);
    // au-dessus du bord : couronne et boucles
    vec2 q = vec2(d.y / d.x * 2.42 + 0.46, h / 0.30);
    float px = PX * 2.357, e = lireCase(1, 3, q, px), halo = sat(1.0 + e);
    float ciel = exp2(-max(h, 0.0) * 42.0) * 0.46 + halo * halo * 0.30 * sat(1.3 - q.y) + encrePx(e, px) * (0.60 - 0.28 * q.y);
    vec3 col = ramp4(sat(mix(ciel, sol, sat(0.5 - h / (PX + 0.004)))), hexc(0x020001), hexc(0xb82400), hexc(0xff8410), hexc(0xffeca8));
    EM = col * 0.52;
    // sur un soleil, le vernis ne se voit que dans le noir : reflet simple
    return (col * 0.55 + min(decor(refl(VN), 0.08), vec3(1.4)) * (0.045 + 0.40 * LARGE * fresnel(NDV))) * reliefMetal(0.7);
}
#endif

#if CAMO_ID == 31
// ------------------------------------------------------------------ 31 Borealis : grands rideaux d'aurore au bord net, vert vif en bas et violets en haut, qui ondulent au-dessus
vec3 camo(vec3 p) {
    // les rideaux vont et viennent autour de leur plus belle forme
    float t = 1.8 + 2.4 * sin(CamoTime * 0.17);
    NO_SHADE = 0.45;
    vec2 u = deplie(p);
    // pli du rideau, puis ses rayons serrés dans les plis
    float s1 = u.x * 8.0 + 0.9 * sin(u.x * 11.0 + t * 0.16) + t * 0.05, s2 = u.x * 6.0 + 1.1 * sin(u.x * 8.0 - t * 0.13 + 2.0);
    float r1 = nua(vec2(s1 * 1.9, u.y * 1.3)).x, r2 = nua(vec2(s2 * 2.2 + 3.0, u.y * 1.3 + 4.0)).y;
    float ha = u.y - 0.040 - 0.030 * sin(s1 * 1.15) - 0.010 * sin(s1 * 2.9), hb = u.y - 0.075 - 0.028 * sin(s2 * 1.3 + 1.0);
    float larg = 0.76 + 0.24 * sin(u.x * 9.0 + 3.8);
    float a = sat(ha * 250.0) * exp2(-max(ha, 0.0) * 17.0) * (0.36 + 1.65 * r1 * r1) * larg, b = sat(hb * 170.0) * exp2(-max(hb, 0.0) * 22.0) * (0.15 + 1.5 * r2 * r2) * (1.35 - larg);
    vec3 au = ramp4(sat(ha * 11.0), hexc(0x74ffa8), hexc(0x08f070), hexc(0x0aa8c0), hexc(0x7a1ef0)) * (a * 1.32) + mix(hexc(0x30e8c0), hexc(0x9a30f0), sat(hb * 13.0)) * (b * 0.55);
    au *= 1.0 / (1.0 + 0.30 * au.g * au.g);                               // le bord ne brûle pas
    vec3 nuit = mix(hexc(0x000208), hexc(0x030c28), sat(0.9 - u.y * 7.0));
    vec2 s = etoiles(p, 40.0, 0.050, 0.60);
    EM = au * 0.62 + s.x * sat(1.0 - lum3(au) * 3.0);
    return laque(nuit + au * 0.45, reflet(p, vec3(0.0)), 0.04, 0.035, vec3(0.90, 0.96, 1.0)) * reliefMetal(0.7);
}
#endif

#if CAMO_ID == 32
// ------------------------------------------------------------------ 32 Orion : métal liquide teint d'un long dégradé, bleu nuit à la crosse, violet, puis rose à la bouche, plis de
vec3 camo(vec3 p) {
    float t = CamoTime;
    NO_SHADE = 0.6;
    vec2 u = deplie(p), a = coulee(u * vec2(3.6, 7.5) + vec2(2.6, 1.2), t * 0.05);
    // plis du métal : grandes vagues qui prennent la lumière d'un côté
    float pli = 0.5 + 0.5 * sin(a.y * 2.1 + a.x * 0.8);
    vec3 r = reflet(p * 1.7 - vec3(0.0, 0.055, 0.0), vec3(0.42, 0.60, 0.42) * sin(a.yxy * vec3(1.6, 1.0, 1.6)));
    vec3 e = decor(r, 0.09);
    float L = lum3(e), D = lum3(decor(r, 0.55));
    vec3 teinte = ramp6(sat(u.x * 1.10 + 0.54 + (u.y - 0.07) * 0.9 + 0.10 * pli), hexc(0x030a3c), hexc(0x1226d6), hexc(0x4a20ff), hexc(0x9420f4), hexc(0xd824b4), hexc(0xff4a86));
    vec3 col = teinte * ((0.035 + 0.26 * D * D + 1.05 * min(L * L, 1.2)) * (0.42 + 0.75 * pli * pli)) + min(e, vec3(1.4)) * (0.03 + 0.34 * LARGE * fresnel(NDV));
    // lame de lumière : bord net vers la bouche, longue traîne derrière
    float s = u.x * 1.15 - u.y * 1.5 - t * 0.055, b = 1.0 - fract(s);
    float bande = exp2(-13.0 * b) * sat(b / max(fwidth(s), 1e-4));
    // constellation : traits fins, étoiles à quatre branches
    vec2 q = (profil(p) - vec2(-0.392, 0.082)) / 0.19 + 0.5;
    float px = PX * 0.707 / 0.19, d = dessinPx(1, 8, q, px), halo = sat(1.0 + d * 1.4);
    float trace = encrePx(d - 0.02, px);
    col += teinte * (bande * (0.16 + 0.34 * D));
    EM = mix(teinte, vec3(1.0, 0.92, 1.0), 0.10 + 0.45 * bande) * (bande * 0.34) + vec3(0.88, 0.93, 1.0) * (trace * 0.62) + hexc(0x5a78ff) * (halo * halo * 0.16) + teinte * 0.03;
    return col * reliefMetal(0.65);
}
#endif

#if CAMO_ID == 33
// ------------------------------------------------------------------ 33 Afterlife : fumée d'âme blanche et bleue sur laque noire ; voiles de soie pliés au bord net, fils fins dans
vec3 camo(vec3 p) {
    // la fumée va et vient autour de sa plus belle forme
    float t = 0.28 + 0.34 * sin(CamoTime * 0.19);
    NO_SHADE = 0.5;
    vec2 u = deplie(p);
    vec2 a = coulee(u * vec2(5.0, 12.0) + vec2(1.4, 0.4 - t * 0.6), t), c = coulee(u * vec2(3.6, 9.0) + vec2(8.4, 1.0 - t * 0.4), -t);
    vec2 v = vec2(a.y * 0.50 + 0.22 * a.x, c.y * 0.46 - 0.20 * c.x), b = v - floor(v), fv = max(fwidth(v), vec2(1e-4));
    // voile : bord net, fondu long ; là où la fumée s'étale, elle pâlit au lieu de brûler
    vec2 vo = exp2(-3.4 * b) * clamp(b / fv, 0.0, 1.0) * 1.0;
    vec2 pente_ = clamp(fv / PX * 0.19, 0.0, 1.0);
    vo *= pente_ * pente_;
    float f1 = vo.x * (0.20 + 1.45 * nua(vec2(a.x * 0.6 + 2.0, a.y * 7.0)).x), f2 = vo.y * (0.15 + 1.35 * nua(vec2(c.x * 0.6, c.y * 6.0)).y) * 0.66;
    float f = max(f1, f2) + 0.30 * min(f1, f2);
    vec3 col = ramp5(sat(f * f / (0.30 + f) * 1.12), hexc(0x000104), hexc(0x0a2c68), hexc(0x3f82d4), hexc(0xb0dcff), hexc(0xffffff));
    EM = col * 0.52;
    return laque(col * 0.7, reflet(p, vec3(0.14) * sin(a.yxy)), 0.05, 0.035, vec3(0.92, 0.96, 1.0)) * reliefMetal(0.7);
}
#endif

#if CAMO_ID == 34
// ------------------------------------------------------------------ 34 Bioluminescence : fond marin noir ; veines vivantes qui se ramifient et finissent en perles de lumière,
vec3 camo(vec3 p) {
    float t = CamoTime;
    NO_SHADE = 0.5;
    vec2 u = profil(p);
    // les filaments ondulent à peine
    vec2 o = (lisse(u * 9.0 + vec2(t * 0.05, 0.0)).xy - 0.5) * 0.04, a = u / 0.40 + vec2(0.30, 0.30) + o;
    float px = PX * 0.707 / 0.40, d = lireCase(1, 10, fract(a), px);
    float trace = encrePx(d - 0.040, px), halo = sat(1.0 + d), perle = sat(d * 4.6 - 0.12);
    halo *= halo * halo;
    perle *= perle;
    vec3 teinte = ramp4(sat(p.x * 1.35 + 0.62 + (p.y - 0.06) * 1.2), hexc(0x00f0c0), hexc(0x00a8ff), hexc(0x4a5cff), hexc(0xb03cff));
    float onde = 0.5 + 0.5 * sin(p.x * 7.0 + p.y * 6.0 - t * 0.6);
    onde = 0.50 + 0.70 * onde * onde;
    vec3 hq;
    float pl = points(u, 0.038, 0.0013, 0.40, 7.0, hq);
    EM = (teinte * (halo * (0.20 + 0.45 * halo) + trace * 0.34) + vec3(0.75, 0.97, 1.0) * (trace * 0.14 + perle * 0.90)) * onde + mix(teinte, vec3(1.0), 0.3) * (pl * 0.75 * hq.x);
    vec3 col = teinte * (0.028 * sat(p.y * 5.0 + 0.3));
    return laque(col + EM * 0.12, reflet(p, vec3(0.0)), 0.04, 0.035, vec3(0.88, 0.96, 1.0)) * reliefMetal(0.7);
}
#endif

#if CAMO_ID == 36
// ------------------------------------------------------------------ 36 Singularité : trou noir sur la carcasse ; anneau de lumière courbée autour, disque brûlant vu par la
vec3 camo(vec3 p) {
    float t = CamoTime;
    NO_SHADE = 0.5;
    const float R = 0.037;
    vec2 d = p.xy - vec2(-0.090, 0.096);                                // au milieu du corps : relevé sur les 119 armes du serveur
    float r = length(d) + 1e-4, x = abs(d.x);
    vec2 u = d / r;
    float ca = cos(t * 0.12), sa = sin(t * 0.12);
    // anneau : le disque vu au-dessus et au-dessous du trou ; stries qui tournent, un côté plus vif
    float st = nua(vec2(u.x * ca - u.y * sa, u.x * sa + u.y * ca) * 0.55 + r * vec2(62.0, 37.0)).x;
    float he = r - R * 1.14;
    float anneau = sat(he / PX + 0.5) * exp2(-max(he, 0.0) * 78.0) * (0.35 + 1.0 * st) * (1.0 + 0.40 * u.x);
    // disque par la tranche : il passe devant le trou, s'affine et s'étire loin ; l'espace se courbe : il remonte vers les deux bouts
    float y = abs(d.y + 0.013 * exp2(-x * x * 520.0) - 0.24 * x * x);
    float fi = nua(vec2(d.x * 5.0 - t * 0.05, d.y * 170.0)).y, loin = exp2(-max(x - R, 0.0) * 4.6);
    float tranche = exp2(-y * (260.0 + 120.0 * x)) * loin, voile_ = exp2(-y * (44.0 + 20.0 * x)) * loin * (0.35 + 0.9 * fi);
    float trou = sat((R - r) / PX + 0.5) * sat(1.0 - tranche * 1.6);
    float lum = max(tranche * 1.0 + voile_ * 0.49 * sat(r / R - 0.6) + anneau * 0.91 - 0.055, 0.0) * (1.0 - trou);
    // au-delà de l'orange, la lumière blanchit tard : les hautes lumières gardent leur couleur
    vec3 col = ramp6(lum / (lum * 0.42 + 0.72), hexc(0x000003), hexc(0x2a0a78), hexc(0xb8321c), hexc(0xff7a1e), hexc(0xffc05c), hexc(0xfff6e4));
    // étoiles : leur lumière contourne le trou
    vec2 s = etoiles(vec3(d * (1.0 - R * R * 1.5 / (r * r)), p.z) + dessous() * 0.05, 36.0, 0.048, 0.55);
    EM = col * 0.58 + vec3(1.0, 0.90, 0.74) * (trait(r - R * 1.05, 0.0011, PX) * 0.65) + s.x * sat(1.0 - lum * 4.0) * step(R, r);
    return laque(col * 0.5, reflet(p, vec3(0.0)), 0.04, 0.035 * (1.0 - trou), vec3(0.90, 0.88, 1.0)) * reliefMetal(0.7);
}
#endif

#if CAMO_ID == 37
// ------------------------------------------------------------------ 37 Nexus Horizon : le bord d'une planète vu de l'espace, de la crosse à la bouche ; un seul arc d'atmosphère,
vec3 camo(vec3 p) {
    float t = CamoTime;
    NO_SHADE = 0.5;
    vec2 u = deplie(p), d = vec2(u.x - 0.02, u.y - 0.073);
    float h = d.y + d.x * (0.14 * d.x + 0.052);                          // hauteur au-dessus du bord
    float xs = d.x + 0.10 - 0.05 * sin(t * 0.13);                        // écart au soleil levant
    float jour = exp2(-abs(xs) * 7.0), haut = max(h, 0.0), bas = max(-h, 0.0);
    // planète : nuit noire, nuages éclairés de biais au ras du bord
    float nuages = smoothstep(0.42, 0.72, nua(u * vec2(8.0, 30.0) + vec2(2.0, 5.0)).x);
    float sol = exp2(-bas * 40.0) * (0.14 + 0.85 * nuages) + 0.06 * nuages;
    float air = exp2(-haut * 125.0) * 0.80 + exp2(-haut * 40.0) * 0.22;
    float lum = mix(sol, air, sat(h / PX + 0.5)) * (0.30 + 0.90 * jour);
    vec3 col = ramp5(sat(lum), hexc(0x000105), hexc(0x03236e), hexc(0x0a66ea), hexc(0x62c8ff), hexc(0xf0fbff));
    float ligne = trait(h - 0.0006, 0.0014, PX) * (0.50 + 0.75 * jour);
    float soleil = exp2(-length(vec2(xs, h * 1.3)) * 120.0) * 1.5 + exp2(-abs(h) * 520.0 - abs(xs) * 13.0) * 0.9;
    vec3 feuS = vec3(1.0, 0.96, 0.88) * soleil + vec3(0.72, 0.92, 1.0) * ligne;
    vec2 s = etoiles(p + dessous() * 0.07, 34.0, 0.050, 0.50);
    EM = col * 0.50 + feuS * 0.85 + s.x * (sat(h * 60.0 - 1.0) * sat(1.0 - lum * 4.0));
    return laque(col * 0.7 + feuS * 0.3, reflet(p, vec3(0.0)), 0.04, 0.035, vec3(0.88, 0.93, 1.0)) * reliefMetal(0.7);
}
#endif

#if CAMO_ID == 38
// ------------------------------------------------------------------ 38 Dark Aether : cristal violet presque noir, taillé en grands éclats aux joints noirs ; une grande fente
vec3 camo(vec3 p) {
    NO_SHADE = 0.5;
    vec2 u = deplie(p) * vec2(8.5, 12.0) + vec2(1.7, 2.6);
    vec3 c = cel(u);
    float id = texelFetch(Sampler5, ivec2(floor(fract(u * 0.125) * 512.0)), 0).b;
    vec3 h = h3(vec2(floor(id * 1023.0 + 0.5), 11.0));
    // chaque éclat est un petit miroir penché à sa façon
    vec3 e = decor(reflet(p, (h - 0.5) * 1.9), mix(0.6, 0.12, LARGE));
    float L = min(lum3(e), 1.15);
    vec3 teinte = ramp4(h.z * 0.70 + 0.22 * L, hexc(0x0c0218), hexc(0x320a64), hexc(0x7020c4), hexc(0xb45cff));
    vec3 col = teinte * (0.13 + 0.80 * L * L) + e * (0.02 + 0.40 * LARGE * fresnel(NDV));
    // joints noirs entre les éclats, un filet clair sur leur arête
    float joint = sat(c.x * 34.0 - 0.75);
    col = col * joint + teinte * (sat(1.0 - abs(c.x - 0.075) * 40.0) * 0.30);
    // fente : les joints qui suivent une grande ligne sinueuse
    float ligne = p.y - 0.088 - 0.042 * sin(p.x * 9.0 + 0.6) - 0.018 * sin(p.x * 23.0);
    float zone = sat(1.35 - abs(ligne) * 30.0), pouls = 0.62 + 0.30 * sin(p.x * 7.0 - CamoTime * 0.8);
    float fente = sat((0.034 * zone - c.x) / (PX * 10.0) + 0.5) * sat(zone * 9.0);
    EM = hexc(0xff4a08) * (exp2(-c.x * 11.0) * zone * 0.50 * pouls) + hexc(0xff8a28) * (fente * 0.55 * (0.6 + pouls)) + teinte * 0.05;
    return mix(col, hexc(0xe04404), fente) * reliefMetal(0.6);
}
#endif

#if CAMO_ID == 39
// ------------------------------------------------------------------ 39 Dark Matter Nucléaire : or et noir liquides, en fusion ; coulées au bord blanc, coeur le plus chaud
vec3 camo(vec3 p) {
    // le liquide va et vient autour de sa plus belle forme : il ne s'en éloigne jamais
    float t = 0.36 + 0.34 * sin(CamoTime * 0.23);
    NO_SHADE = 0.5;
    vec3 bas = dessous();
    vec2 a = coulee(deplie(p) * vec2(4.2, 10.5) + vec2(2.4, 1.6), t);
    float v = a.y * 0.80 - a.x * 0.28, k = floor(v), b = v - k, fv = max(fwidth(v), 1e-4);
    float coeur = exp2(-(p.x + 0.09) * (p.x + 0.09) * 26.0);
    float fil = nua(vec2(a.x * 0.45, v * 4.5)).x;
    float nappe = (0.92 * exp2(-5.4 * b) * (0.45 + 1.1 * fil) + 0.36 * exp2(-26.0 * b)) * sat(b / fv) * (0.56 + 0.44 * fract(k * 0.618 + 0.10)) * (0.80 + 0.30 * coeur)
                + 0.14 * exp2(16.0 * b - 16.0);
    nappe = sat(nappe * 1.12 - 0.07) * sat(fv / PX * 0.22);
    // la nappe du dessous : les mêmes plis pris dans l'autre sens, plus bas (ils glissent sous la première quand l'arme bouge)
    float w = a.x * 0.46 - a.y * 0.38 + dot(bas, vec3(0.16, 0.34, 0.20)), bw = w - floor(w), fond = exp2(-9.0 * bw) * sat(bw * 30.0);
    vec3 col = ramp5(nappe, hexc(0x010000), hexc(0x7c1400), hexc(0xf05600), hexc(0xffb428), hexc(0xfff8dc));
    col += hexc(0xa01a00) * (fond * sat(1.0 - nappe * 3.0) * 0.34);
    EM = col * 0.56;
    return laque(col * 0.8, reflet(p, vec3(0.20, 0.30, 0.24) * sin(a.x + a.y)), 0.04, 0.032, vec3(1.0, 0.66, 0.36)) * reliefMetal(0.7);
}
#endif

#if CAMO_ID == 40
// ------------------------------------------------------------------ 40 Infestation : chair sombre et luisante, grosses veines rouges qu'une vague de lumière parcourt lentement,
vec3 camo(vec3 p) {
    NO_SHADE = 0.45;
    vec2 u = deplie(p) / 0.37 + vec2(0.16, 0.50);
    // d.x : distance au bord de la veine, d.yz : sa pente ; section ronde : penchée au bord, droite sur la crête
    vec3 d = dessinPente(1, 2, u, true);
    float px = PX * 1.911, dans = encrePx(d.x, px), x = sat(1.0 - d.x * 1.7);
    float o = lireCase(1, 11, fract(u), px), bulbe = encrePx(o, px);
    vec3 g = nua(u * vec2(9.0, 22.0));
    vec2 s = dFdx(u), t = dFdy(u);
    vec3 c = dFdx(viewPos) * (t.y * d.y - t.x * d.z) + dFdy(viewPos) * (s.x * d.z - s.y * d.y);
    c *= (s.x * t.y < s.y * t.x ? -1.0 : 1.0) * inversesqrt(dot(c, c) + 1e-30);
    vec3 r = reflet(p, IViewRotMat * c * (-1.6 * x * x * dans) + (g - 0.5) * 0.8);
    vec3 e = min(decor(r, 0.15), vec3(1.7));
    float L = lum3(decor(r, 0.6));
    // la vague : elle remonte l'arme, la veine s'éclaire de l'intérieur à son passage
    float v = fract(p.x * 0.85 + p.y * 0.4 - CamoTime * 0.11) - 0.5, onde = exp2(-26.0 * v * v);
    // creux : chair vineuse, vert maladif au plus loin des veines, noir à leur pied
    float creux = sat(-d.x * 1.35);
    vec3 col = mix(hexc(0x3a0812), hexc(0x54680e), sat(creux * 1.5 - 0.35) * g.y * 1.3) * (creux * (0.35 + 0.75 * L));
    vec3 veine = mix(hexc(0x30020a), hexc(0xa40e1c), sat(1.12 - x)) * (0.26 + 0.74 * L);
    // bulbe : peau rouge sombre au bord, liquide orange lumineux au coeur
    float coeur = sat(o * 2.3);
    vec3 jus = ramp4(coeur, hexc(0x5a0c04), hexc(0xd63a04), hexc(0xff8a18), hexc(0xffcf6a));
    col = mix(mix(col, veine, dans), jus * (0.35 + 0.35 * L), bulbe);
    EM = hexc(0xff1c14) * (dans * (1.0 - bulbe) * (0.06 + 0.70 * onde) * sat(1.1 - x)) + jus * (bulbe * coeur * (0.30 + 0.35 * onde)) + hexc(0x7a9a10) * (creux * creux * g.y * 0.16);
    return (col + e * e * (0.070 + 0.35 * LARGE * fresnel(NDV)) * (0.45 + 0.85 * dans)) * reliefMetal(0.5);
}
#endif

#if CAMO_ID == 42
// ------------------------------------------------------------------ 42 Atomique : grandes facettes de métal pourpre, taillées au hasard, arêtes d'or fin ; quelques facettes en or
vec3 camo(vec3 p) {
    NO_SHADE = 0.6;
    vec2 u = deplie(p) / 0.34 + vec2(0.10, 0.44);
    float px = PX * 2.079, arete = encrePx(lireCase(1, 5, fract(u), px), px);
    // numéro de la facette : lu sans lissage (mélangé à celui de la voisine, il tirait un hasard nouveau à chaque image : scintillement de loin)
    vec2 w = floor(fract(u) * 256.0);
    float v = texelFetch(Sampler7, ivec2(int(w.x) + 512, 511 - int(w.y)), 0).g;
    vec3 h = 0.5 + (fract(v * vec3(37.0, 53.0, 71.0)) - 0.5) * sat(1.7 - px * 30.0);
    // chaque facette penche à sa façon ; les arêtes d'or suivent l'arme
    vec3 r = reflet(p, (h - 0.5) * (1.7 - 1.7 * arete)), e = decor(r, mix(0.6, 0.10, LARGE)), m = decor(r, 0.5);
    float L = lum3(e), D = lum3(m), dore = max(step(0.86, v), arete);
    vec3 pourpre = ramp4(sat(0.06 + 0.62 * h.y + 0.34 * D), hexc(0x0c0014), hexc(0x2e0648), hexc(0x6a0e80), hexc(0xb82ca4));
    vec3 col = pourpre * (0.11 + 0.34 * min(D * D, 1.2) + 0.34 * min(L * L, 1.0)) + min(e, vec3(1.3)) * vec3(1.0, 0.86, 0.98) * (0.025 + 0.40 * LARGE * fresnel(NDV));
    EM = pourpre * (0.03 - 0.03 * dore);
    return mix(col, orFin(e * 0.42 + m * 0.34) * vec3(0.92, 0.84, 0.74), dore) * reliefMetal(0.65);
}
#endif

#if CAMO_ID == 45
// ------------------------------------------------------------------ 45 Glitch : signal brisé sur laque noire ; barres nettes, cyan d'un côté et magenta de l'autre, blanches
vec3 camo(vec3 p) {
    NO_SHADE = 0.45;
    vec2 u = deplie(p) / 0.46 + vec2(0.68, 0.34);
    // le décalage des couleurs respire lentement
    vec2 s = vec2(0.030 + 0.012 * sin(CamoTime * 0.5 + u.y * 9.0), 0.0);
    float px = PX * 1.537, c = encrePx(lireCase(1, 4, fract(u - s), px), px), m = encrePx(lireCase(1, 4, fract(u + s), px), px);
    vec2 o = p.xy - vec2(-0.09, 0.10);
    float foyer = exp2(-dot(o * o, vec2(70.0, 260.0)));
    vec3 lum = hexc(0x00dcff) * (c * (1.0 - m)) + hexc(0xff10a0) * (m * (1.0 - c)) + mix(hexc(0x2a1a78), vec3(0.90, 0.95, 1.0), foyer) * (c * m);
    EM = lum * (0.34 + 0.30 * foyer);
    return laque(mix(hexc(0x030409), lum * 0.62, max(c, m)), reflet(p, vec3(0.0)), 0.05, 0.04, vec3(0.92, 0.94, 1.0)) * reliefMetal(0.7);
}
#endif

#if CAMO_ID == 70
// ------------------------------------------------------------------ 70 Tempête : nuages d'orage gris bleu presque noirs, sculptés par la lumière ; un seul grand éclair fin et
vec3 camo(vec3 p) {
    float t = CamoTime;
    NO_SHADE = 0.45;
    vec2 q = deplie(p) * vec2(6.0, 9.5) + vec2(-t * 0.02, 0.0);
    q += (lisse(q * 0.55).xy - 0.5) * 1.6;
    float a = nua(q).x, b = nua(q + vec2(-0.05, 0.26)).x;                  // le même nuage, vu un peu plus haut : son volume
    float vol = sat(0.30 + (a - b) * 3.2) * (0.35 + 0.65 * smoothstep(0.32, 0.66, a));
    vec2 e = profil(p) / 0.44 + vec2(0.86, 0.545);
    float px = PX * 1.607, d = lireCase(1, 0, fract(e), px), eclair = encrePx(d, px) * LARGE, halo = sat(1.0 + d);
    float f = fract(p.x * 0.55 - t * 0.075) - 0.5, onde = 0.40 + 0.80 * exp2(-14.0 * f * f);
    float lueur = halo * halo * halo * onde;
    vec3 col = ramp4(vol, hexc(0x020307), hexc(0x0c121e), hexc(0x222c40), hexc(0x56647e));
    col += hexc(0x4a78ff) * (lueur * (0.08 + 0.90 * vol));
    EM = hexc(0xe6f0ff) * (eclair * (0.50 + 0.50 * onde)) + hexc(0x3a68f0) * (lueur * (0.08 + 0.40 * vol));
    return laque(col, reflet(p, vec3(0.0)), 0.06, 0.035, vec3(0.90, 0.95, 1.0)) * reliefMetal(0.7);
}
#endif

// ================================================================== skins : mythiques et éléments
#if CAMO_ID == 7 || CAMO_ID == 10 || CAMO_ID == 11 || CAMO_ID == 46 || CAMO_ID == 47 || CAMO_ID == 71 || CAMO_ID == 83 || CAMO_ID == 88 || (CAMO_ID >= 208 && CAMO_ID <= 212)
// fines comme un fil où se décompose tout l'arc-en-ciel ; deux facettes au plus s'allument, une lumière lente court dans les arêtes
// repère du dessin : l'arme vue de côté (x, y) ; dessus et bouts prolongent le flanc, en miroir autour du milieu. Pose TU et TV (vers la bouche, vers le haut)
vec2 flanc(vec3 p) {
    axesFace();
    vec3 c = cross(DPX, DPY), f = abs(c) * vec3(1.0, 1.05, 1.12);      // à égalité (45 degrés) : flanc, puis dessus, puis bout ; jamais au hasard
    float b = 0.022 - abs(p.z), m = max(f.x, f.y);
    bool cote = f.z >= m, dessus = f.y > f.x;
    TV *= (cote ? c.z : dessus ? -c.y : -c.x) < 0.0 ? -1.0 : 1.0;
    return cote ? p.xy : dessus ? vec2(p.x, p.y + b) : vec2(p.x - b, p.y);
}
#endif

#if CAMO_ID == 7 || CAMO_ID == 10 || CAMO_ID == 11 || CAMO_ID == 47 || CAMO_ID == 71
// arêtes de la face : 1 au bord, 0 au-delà de w (unités de l'arme)
float arete(float w) {
    vec2 g = cotesPixels() * (PX * (0.707 / w)), t = clamp(1.0 - (0.5 - abs(quadUV)) * g, 0.0, 1.0) * clamp(g * 0.7 - 1.0, 0.0, 1.0);
    return max(t.x, t.y);
}
#endif

#if CAMO_ID == 7 || CAMO_ID == 46 || CAMO_ID == 209 || CAMO_ID == 210
// rampe de feu : noir rougi, orange, or, blanc chaud
vec3 flamme(float x) {
    return clamp(x * vec3(2.6, 1.55, 2.6) + vec3(0.12, -0.42, -1.82), 0.0, 1.0);
}
#endif

#if CAMO_ID == 46 || CAMO_ID == 47
// or fin d'après la lumière reflétée (la teinte d'orFin(), moins chère)
vec3 dore(float L) {
    L *= 0.35 + 0.65 * L;
    float x = L / (L + 0.42);
    return vec3(0.12 + x * (1.95 - 1.05 * x), 0.06 + x * (1.20 - 0.28 * x), 0.01 + x * x * (0.25 + 0.62 * x));
}
#endif

#if CAMO_ID == 7
#define PIECES 1
// ------------------------------------------------------------------ 7 Lave (épique, animé) : dalles de basalte noir ; de larges rivières de lave passent entre elles et avancent vers la bouche, des
vec3 camo(vec3 p) {
    float t = CamoTime;
    NO_SHADE = 0.15;
    vec2 q = flanc(p);
    vec3 w = nuad(vec3(q * vec2(5.0, 7.0), 0.0)) - 0.5, g = nua(q * vec2(26.0, 32.0));
    // dalles : grandes cellules ; la rivière est leur joint, plus ou moins large
    vec3 c = cel(q * vec2(5.2, 7.4) + w.xy * 1.5 + vec2(0.35, 0.62)), l = nuad(vec3(q * vec2(3.0, 4.0) + 7.0, 0.0));
    float s = 0.018 + 0.155 * sat(l.x * 2.6 - 0.95) + 0.020 * (g.x - 0.5) - c.x;      // dedans : positif
    float dedans_ = sat(s * 70.0 + 0.5), coeur = sat(s * 7.5);
    vec3 cr = cel(q * vec2(21.0, 27.0) + w.yz * 3.0 - vec2(t * 0.35, t * 0.03));
    float croute = smoothstep(0.06, 0.15, cr.x) * sat(cr.z * 30.0 - 14.5) * sat(1.25 - coeur * 0.9) * sat(s * 40.0);
    vec3 lave = mix(flamme(0.36 + 0.52 * coeur + 0.26 * (g.y - 0.5)), hexc(0x2a0803), croute * 0.88);
    // basalte : grain, éclats, arêtes qui accrochent
    vec2 pe = (g.xz - 0.5) * 0.9;
    vec3 e = decor(refl(normalize(VN + TU * pe.x + TV * pe.y)), 0.45);
    vec3 roche = hexc(0x171312) * (0.40 + 1.1 * g.z) + min(e * e, vec3(0.9)) * 0.15 + hexc(0x6a5a50) * arete(0.0045) * 0.20;
    float bord_ = sat(1.0 + s * 11.0), loin = sat(1.0 + s * 4.5);
    EM = lave * dedans_ * (0.95 - 0.60 * croute) + (1.0 - dedans_) * (hexc(0xff4208) * bord_ * bord_ * 0.55 + hexc(0xff2a04) * loin * loin * 0.09);
    return mix(roche * mix(1.0, RELIEF, 0.7) * (1.0 - 0.5 * bord_), lave * 0.22, dedans_);
}
#endif

#if CAMO_ID == 10
#define PIECES 1
// ------------------------------------------------------------------ 10 Toxique 115 (rare) : acier noir satiné ; un liquide vert épais déborde du dessus et coule en longues gouttes brillantes, bombées,
vec3 camo(vec3 p) {
    NO_SHADE = 0.20;
    vec2 q = flanc(p);
    vec2 uv = vec2(q.x / 0.30 + 0.47, (q.y + 0.142) / 0.30);
    uv.x += floor(uv.y) * 0.31;
    vec3 d = dessinPente(2, 10, uv, true);
    vec3 b = nua(vec3(q * vec2(14.0, 18.0), 0.0));
    float dedans_ = encrePx(d.x, pixelCase(uv)), ombre_ = sat(1.0 + d.x * 5.0);
    // le bord du liquide est bombé : la pente du dessin suffit (le dessin est droit sur l'arme)
    vec2 pe = d.yz * (0.95 * sat(d.x * 5.5) * sat((0.75 - d.x) * 5.5));
    vec3 r = refl(galbe(VN - TU * pe.x - TV * pe.y, p, 2.2)), e = decor(r, 0.32);
    vec3 fer = (hexc(0x0e1112) * (0.75 + 0.5 * b.x) + min(e * e, vec3(0.9)) * 0.19 + hexc(0x4a5552) * arete(0.0045) * 0.28) * mix(1.0, RELIEF, 0.8) * (1.0 - 0.55 * ombre_);
    // liquide : clair au coeur, sombre au bord, reflet net
    float x = min(0.30 + 1.30 * max(d.x, 0.0) + 0.30 * (b.y - 0.5), 0.80 + 0.30 * (b.y - 0.5));
    vec3 vert = vec3(0.03 + 0.70 * x * x, 0.22 + x * (1.30 - 0.52 * x), 0.02 + 0.25 * x * x);
    vec3 liq = vert * (0.62 + 0.40 * lum3(e)) + ton(decor(r, 0.03)) * (0.14 + 0.5 * fresnel(NDV));
    EM = vert * dedans_ * 0.30 + hexc(0x3fe010) * ombre_ * ombre_ * (1.0 - dedans_) * 0.16;
    return mix(fer, liq, dedans_);
}
#endif

#if CAMO_ID == 11
#define PIECES 4
// ------------------------------------------------------------------ 11 Ice (rare) : arme prise dans une glace claire : bleu profond au coeur, blanc sur le bord des plaques ; fractures blanches fines,
vec3 camo(vec3 p) {
    NO_SHADE = 0.25;
    vec2 q = flanc(p);
    vec3 n = galbe(VN, p, 2.4);
    vec2 uv = vec2(q.x, -q.y) / 0.44 + vec2(0.63, 0.29);
    float px = pixelCase(uv), d = lireCase(2, 6, fract(uv), px), o = lireCase(2, 7, fract(uv), px) * 0.498 + 0.502;
    float fond = lireCase(2, 6, fract(q.yx / 0.33 + vec2(0.12, 0.40)), px);
    vec3 b = nua(vec3(q * vec2(15.0, 22.0), 0.0));
    // glace : du bleu profond au blanc, par plaque
    float v = sat(-0.06 + 0.92 * o + 0.26 * (b.x - 0.5) + 0.18 * (1.0 - NDV));
    vec3 col = vec3(0.02 + v * (0.08 + 0.85 * v), 0.16 + v * (0.98 - 0.15 * v), 0.39 + v * (1.12 - 0.51 * v));
    float ligne = encrePx(d - 0.045, px), lueur = sat(1.0 + d * 1.8);
    col += hexc(0xb4eaff) * ((encrePx(fond, px) * 0.24 + sat(1.0 + fond * 3.0) * 0.07) * (1.0 - v) + lueur * lueur * 0.20);
    // givre : arêtes et poudre
    col = mix(col, hexc(0xf6fcff), sat(arete(0.0045) * 0.8 + (b.y - 0.60) * 2.4) * 0.55);
    col = mix(col, hexc(0xfdffff), ligne * 0.95);
    EM = hexc(0xcdefff) * ligne * 0.10;
    col = col * 0.86 + ton(decor(refl(n), 0.04)) * (0.085 + 0.60 * LARGE * fresnel(regard(n)));
    return col * mix(1.0, RELIEF, 0.65);
}
#endif

#if CAMO_ID == 46
#define PIECES 1
// ------------------------------------------------------------------ 46 Souffle du dragon (légendaire, animé) : l'oeil d'un dragon s'ouvre sur la carcasse ; autour, ses écailles d'or sombre, de plus en
// angle du vecteur c (atan à 0,3 degré près, deux fois moins cher)
float angle(vec2 c) {
    vec2 a = abs(c);
    float m = min(a.x, a.y) / (max(a.x, a.y) + 1e-6), s = m * m, r = m * (0.9954 + s * (-0.2885 + 0.0790 * s));
    r = a.y > a.x ? 0.5 * PI - r : r;
    r = c.x < 0.0 ? PI - r : r;
    return c.y < 0.0 ? -r : r;
}

vec3 camo(vec3 p) {
    float t = CamoTime;
    NO_SHADE = 0.30;
    vec2 q = flanc(p), c = q - vec2(-0.105, 0.097);
    // oeil : au-dessus de 0 l'iris, au-dessous la distance aux paupières
    const float TA = 0.170;
    float px = PX * 0.707, oe = dessinPx(2, 11, c / TA + 0.5, px / TA);
    float dans_ = sat(oe * 60.0 + 0.5), pau = sat(1.0 + oe * 1.15) * (1.0 - dans_);
    // écailles en éventail autour de l'oeil : angle et logarithme du rayon
    vec2 co = c * vec2(0.80, 1.15);
    float r2 = dot(co, co) + 1e-5, ir_ = inversesqrt(r2);
    const float K = 12.0 / TAU;
    vec2 uv = vec2(angle(c), -0.5 * log(r2)) * K;
    float o = lireCase(2, 15, fract(uv), px * K * ir_) * 0.498 + 0.502;
    vec2 pe = c * (ir_ * (o - 0.45) * 0.9 * (1.0 - dans_));
    vec3 r = refl(galbe(VN + TU * pe.x + TV * pe.y, p, 3.0));
    float so = sat(o * 1.316 - 0.21);
    so *= so * (3.0 - 2.0 * so);
    vec3 ecaille = dore(lum3(decor(r, 0.16)) * (0.44 + 1.36 * o)) * mix(vec3(0.70, 0.34, 0.20), vec3(1.0, 0.86, 0.66), so) * so * mix(1.0, RELIEF, 0.5);
    ecaille *= 1.0 - pau * pau * 0.92;
    // souffle : feu qui part de l'oeil vers la bouche
    vec2 fl = vec2(q.x * 7.0 - t * 0.55, q.y * 26.0);
    vec3 w = nuad(vec3(fl * 0.7, 0.0)) - 0.5, m = nua(fl + w.xy * 2.2);
    float T = sat((c.x - 0.12 - 0.9 * abs(c.y - 0.002)) * 2.6 + (m.x - 0.5) * 2.2 + 0.12), al = sat(T * 3.2);
    // une seule rampe de feu pour le souffle et l'iris
    vec3 fc = flamme(dans_ > 0.5 ? 0.10 + 0.86 * max(oe, 0.0) : T * 0.80 + 0.30 * (m.y - 0.5));
    vec3 iris_ = fc * max(oe, 0.0) * 1.15;
    EM = mix(fc * al * 0.72, iris_ * 0.86, dans_);
    return mix(mix(ecaille, fc * 0.40, al), iris_ * 0.35, dans_);
}
#endif

#if CAMO_ID == 47
#define PIECES 1
// ------------------------------------------------------------------ 47 Circuit néon (rare) : carte noire vernie, pistes d'or gravées ; un processeur sur la carcasse ; des impulsions cyan suivent les
vec3 camo(vec3 p) {
    float t = CamoTime;
    NO_SHADE = 0.25;
    vec2 q = flanc(p), c = abs(q - vec2(-0.100, 0.095));
    vec3 n = galbe(VN, p, 2.6);
    float m = max(c.x, c.y), pq = pixelCase(q);
    // le processeur, posé une fois ; ailleurs les pistes, qui se répètent : une seule lecture
    bool pu = m < 0.099;
    vec2 uv = pu ? (q - vec2(-0.100, 0.095)) / 0.200 + 0.5 : fract(q / 0.235 + vec2(0.20, 0.45));
    float px = pq / (pu ? 0.200 : 0.235), d = lireCase(2, pu ? 13 : 12, uv, px), piste = encrePx(d + 0.01, px);
    vec3 r = refl(n), e = decor(r, 0.16);
    vec3 carte = mix(hexc(0x07090c), hexc(0x10161b), nua(p * 34.0).x) + hexc(0x3c4a52) * arete(0.0045) * 0.22;
    carte += ton(e) * (0.045 + 0.55 * LARGE * fresnel(regard(n)));
    // impulsions : anneaux qui s'écartent du processeur en suivant les pistes
    float imp = sat(1.0 - abs(fract((c.x + 0.6 * c.y) * 3.4 - t * 0.22) - 0.5) * 9.0), lueur = sat(1.0 + d * 1.6);
    imp *= imp;
    EM = hexc(0x18f0d8) * (piste * (imp * 0.85 + sat(1.0 - m * 22.0) * 0.8) + lueur * lueur * (0.05 + 0.32 * imp));
    return mix(carte, dore(lum3(e) * 1.1), piste) * mix(1.0, RELIEF, 0.6);
}
#endif

#if CAMO_ID == 71
#define PIECES 1
// ------------------------------------------------------------------ 71 Black Ice (épique) : glace noire, polie comme un verre ; longues fractures blanches au liseré cyan qui traversent l'arme, d'autres en
vec3 camo(vec3 p) {
    NO_SHADE = 0.30;
    vec2 q = flanc(p);
    vec3 n = galbe(VN, p, 2.4);
    vec2 pf = vec2(dot(OEIL, TU), dot(OEIL, TV)) / max(NDV, 0.35);          // glissement des fêlures du fond
    vec2 uv = q / 0.40 + vec2(0.17, 0.44);
    float px = pixelCase(uv), d = lireCase(2, 6, fract(uv), px), o = lireCase(2, 7, fract(uv), px) * 0.498 + 0.502;
    float fond = lireCase(2, 6, fract((q + pf * 0.022).yx * vec2(3.2258, -3.2258) + vec2(0.37, 0.71)), px);
    vec3 b = nua(vec3(q * vec2(16.0, 22.0), 0.0));
    // la masse : noir, bleu nuit, puis bleu glacier du côté clair des plaques
    float v = sat(o * 1.10 - 0.20 + 0.20 * (b.x - 0.5));
    float v2 = v * v;
    vec3 col = vec3(v2 * v2 * v2 * 0.77, v2 * (0.22 + 0.74 * v), 0.016 + 1.10 * v2);
    // fractures : blanches, liseré cyan ; au large, on voit le plan de la cassure, strié
    float ligne = encrePx(d - 0.005, px), lueur = sat(1.0 + d * 1.9), ep = sat(d * 5.0 - 0.15);
    lueur *= lueur;
    col += hexc(0x38c0ff) * ((encrePx(fond - 0.05, px) * 0.26 + sat(1.0 + fond * 3.0) * 0.06) * (1.0 - 0.6 * v) + lueur * (0.10 + 0.34 * b.y));
    col = mix(col, hexc(0xe4f7fc), sat(arete(0.0045) * 0.5 + (b.z - 0.66) * 2.2 * v) * 0.50);
    col = mix(col, mix(hexc(0xf6ffff), hexc(0x5fcdf0) * (0.60 + 0.85 * b.x), ep * 0.80), ligne * 0.97);
    col += min(decor(refl(n), 0.04), vec3(1.3)) * (0.070 + 0.60 * LARGE * fresnel(regard(n)));
    EM = hexc(0x1f9fe0) * lueur * 0.05 + hexc(0xc4f0ff) * ligne * 0.13;
    return col * mix(1.0, RELIEF, 0.6);
}
#endif

#if CAMO_ID == 83
#define PIECES 1
// ------------------------------------------------------------------ 83 Néon (épique, animé) : nuit synthétique : grand soleil rayé rose et or sur la carcasse, palmiers en silhouette, horizon et grille
vec3 camo(vec3 p) {
    float t = CamoTime;
    NO_SHADE = 0.25;
    vec2 q = flanc(p), c = q - vec2(-0.105, 0.055);                    // horizon à la hauteur 0,055 ; au-dessous, la grille en perspective
    vec3 n = galbe(VN, p, 2.6);
    float px = PX * 0.707, ciel = sat(c.y / px + 0.5), pr = max(-c.y, 0.0) + 0.0035, ip = 1.0 / pr;
    float hy = sat(1.0 - c.y * 9.5), hy2 = hy * hy;                      // rose à l'horizon, violet, presque noir
    vec3 nuit = vec3(hy2 * hy2, hy2, hy) * vec3(0.48, 0.11, 0.95) + vec3(0.02 + 0.35 * hy2, 0.01, 0.09 - 0.50 * hy2 * hy);
    // soleil : disque à dégradé, fentes qui s'élargissent vers le bas
    float r = length(c - vec2(0.0, 0.030)) - 0.056, disque = sat(0.5 - r / px);
    float fente = sat((abs(fract(c.y * 150.0) - 0.5) - 0.36 * sat(1.25 - c.y * 17.0)) / (px * 150.0) + 0.5);
    float soleil = disque * (c.y < 0.062 ? fente : 1.0), halo = sat(1.0 - r * 11.0) * (1.0 - disque);
    // grille : lignes fondues avant de se toucher
    vec2 g = vec2(c.x * ip * 2.6, 0.18 * ip + t * 0.20), fg = vec2(2.6 * ip * (1.0 + abs(c.x) * ip), 0.18 * ip * ip) * px;
    vec2 li = abs(fract(g + 0.5) - 0.5), se = clamp(fg * 3.6 - 0.25, 0.0, 1.0), lg = clamp((0.035 - li) / max(fg, vec2(1e-4)) + 0.8, 0.0, 1.0) * (1.0 - se);
    float grille = max(lg.x, lg.y), serre = max(se.x, se.y) * 0.20;
    // palmiers en silhouette devant le ciel
    float pal = encrePx(lireCase(2, 14, vec2(fract(c.x * 2.5 + 0.75) * 2.0 - 0.5, c.y * 5.0 + 0.255), px * 5.0), px * 5.0);
    vec3 cyan = hexc(0x19e6ff), rose = hexc(0xff2fb4);
    vec3 ce = cel(q * 42.0);
    float et = sat(1.0 - ce.y * 14.0) * step(0.66, ce.z);
    float h = sat(0.80 - abs(c.y) * 45.0);
    EM = (nuit * 0.30 + mix(hexc(0xff1f8f), hexc(0xffc93c), sat(c.y * 13.0)) * soleil * 0.95 + hexc(0xff4498) * halo * halo * 0.34 + et * sat(c.y * 16.0 - 0.9) * (1.0 - disque)) * ((1.0 - pal) * ciel);
    EM += mix(cyan, rose, sat(7.0 * pr)) * (grille * 0.85 + serre) * (1.0 - ciel) + vec3(0.51, 0.95, 1.0) * sat((0.0016 - abs(c.y)) / px + 0.5) + rose * (h * 0.30);
    vec3 col = mix(hexc(0x0a0420), nuit * (0.8 * (1.0 - soleil) * (1.0 - pal)), ciel);
    return (col + decor(refl(n), 0.10) * (0.045 + 0.55 * LARGE * fresnel(NDV))) * mix(1.0, RELIEF, 0.5);
}
#endif

#if CAMO_ID == 88
#define PIECES 1
// ------------------------------------------------------------------ 88 Vipère (légendaire) : vraie peau de serpent : petites écailles carénées satinées, noires et or vieilli, grands losanges cernés de
vec3 camo(vec3 p) {
    NO_SHADE = 0.30;
    vec2 q = flanc(p);
    vec3 n = galbe(VN, p, 3.0);
    float o = dessinRepete(2, 15, vec2(q.y, q.x) / 0.066) * 0.498 + 0.502;
    vec3 b = nua(vec3(q * vec2(9.0, 14.0), 0.0));
    // losanges : noirs, coeur brun, cerne crème ; bords un peu en marches d'écailles
    float v = q.y - 0.090, x = abs(fract(q.x / 0.150 + 0.13) - 0.5) * 2.0;
    float e = (1.0 - x) - abs(v) / 0.056 + (b.x - 0.5) * 0.18 + (o - 0.5) * 0.10;
    float los = smoothstep(-0.03, 0.03, e), cerne = smoothstep(-0.20, -0.14, e), coeur = smoothstep(0.36, 0.44, e);
    float ventre = 1.0 - smoothstep(-0.125, -0.055, v + (b.y - 0.5) * 0.03);
    vec3 c = mix(mix(hexc(0x9a6a1c), hexc(0xd9a034), b.z), hexc(0xffe6ac), max(cerne * 0.95, ventre * 0.70));
    c = mix(mix(c, hexc(0x0c0a08), los), hexc(0x6b4312), coeur * 0.85);
    vec3 ec = decor(refl(normalize(n + TU * (o - 0.5) * 0.9)), 0.24);
    vec3 col = c * (0.18 + 1.10 * o) * (0.70 + 0.46 * lum3(ec));
    // satin : la lumière accroche la carène de chaque écaille
    col += ton(ec * ec) * (0.10 + 0.30 * LARGE * fresnel(regard(n))) * smoothstep(0.35, 0.95, o) * mix(vec3(1.0), c * 1.4, 0.4);
    col *= 0.25 + 0.75 * smoothstep(0.08, 0.34, o);
    return col * mix(1.0, RELIEF, 0.5);
}
#endif

#if CAMO_ID == 208
#define PIECES 3
// ------------------------------------------------------------------ 208 Séraphin (mythique, animé) : nacre blanche où repose une aile repliée, quelques grandes plumes couchées vers la crosse :
vec3 camo(vec3 p) {
    float t = CamoTime;
    NO_SHADE = 0.30;
    vec2 q = flanc(p);
    float ar;
    vec3 n = galbe(chanfrein(0.0040, 0.5, ar), p, 2.6);
    // éventail autour de l'épaule de l'aile : angle et logarithme du rayon ; les plumes gardent leur forme et grandissent
    vec2 c = q - vec2(0.30, 0.200);
    float r2 = dot(c, c), lr = 0.5 * log(r2 + 1e-5), K = 12.0 / TAU;
    vec2 uv = vec2(atan(c.y, c.x), -lr) * K + vec2(0.13, 0.30);
    vec3 d = dessinPente(2, 0, uv, true);
    float o = dessinRepete(2, 1, uv) * 0.498 + 0.502;
    // bord d'attaque de l'aile : au-dessus, la nacre lisse
    float b = q.x + 0.10, lim = 0.108 - 0.17 * b + 0.30 * b * b, h = (lim - q.y) * 0.97;
    float aile = sat(h * 90.0), nerf = trait(h, 0.0036, PX * 0.707);
    vec3 ng = biseau(n, d, uv, 0.14, 0.9 * aile);
    vec3 r = refl(n);
    // nacre, puis plumes : blanc au bout, bleu très pâle à la racine et sous la plume voisine
    vec3 col = mix(hexc(0xe9e4dd), ramp4(sat(o * 1.18 - 0.10), hexc(0x33476f), hexc(0x7f97bf), hexc(0xd3dcea), hexc(0xfbf8f2)), aile);
    col *= 0.66 + 0.34 * lum3(decor(r, 0.20));
    float x = 1.0 - regard(n), x2 = x * x;
    col += iris(x * 1.1 + p.x * 1.2 + 0.3 * o) * x2 * 0.16 * LARGE;
    float fr = 0.045 + 0.60 * LARGE * x2 * x2 * x;
    col = (col * (1.0 - 0.7 * fr) + ton(decor(r, 0.05)) * fr * 0.9) * mix(1.0, RELIEF, 0.6);
    // or
    float tr = max(encre(d.x + 0.05, uv) * aile, nerf);
    col = mix(col, orFin(decor(refl(ng), 0.10) * 1.2) * reliefMetal(0.5), tr);
    // lumière qui remonte l'aile
    float onde = sat(1.0 - abs(fract(lr * 0.62 - t * 0.09) - 0.5) * 6.0);
    onde *= onde;
    EM = hexc(0xffc45a) * tr * (0.04 + 0.70 * onde) + hexc(0xfff0d0) * (onde * o * aile * 0.10);
    return col;
}
#endif

#if CAMO_ID == 209
#define PIECES 1
// ------------------------------------------------------------------ 209 Chaînes de l'Enfer (mythique, animé) : fer noir forgé, deux grosses chaînes en plein relief s'y croisent ; la braise craquelée
// une chaîne : q (le long, en travers) en maillons ; rend la pente du métal (xy), sa hauteur (z) et l'écart au fer (w, en demi-barres, 0 au bord)
vec4 chaine(vec2 q) {
    vec2 x = vec2(q.x - floor(q.x + 0.5), q.x - floor(q.x) - 0.5);     // au centre du maillon de face, du maillon de chant (par-dessus)
    vec2 m = sign(x) * max(abs(x) - vec2(0.270, 0.215), 0.0);
    vec2 v = vec2(m.x, q.y), w = vec2(m.y, q.y) / 0.105;
    float l = sqrt(dot(v, v) + 1e-6), u = (l - 0.215) / 0.092, h = dot(w, w), e = sqrt(h) - 1.0, b = min(abs(u) - 1.0, e);
    return e < 0.0 ? vec4(w.x * 0.95 + x.y * 0.9, w.y * 0.95, 1.0 - h, b) : vec4(v * (u / l), 1.0 - u * u, b);
}

vec3 camo(vec3 p) {
    float t = CamoTime;
    NO_SHADE = 0.30;
    vec2 q = flanc(p) - vec2(-0.095, 0.079);
    // deux familles de chaînes en X, un croisement tous les 0,31 ; la première passe dessus
    const float M = 0.070, C = 0.6000, S = 0.8000, PAS = 0.310 * S;
    vec4 u = vec4(q.x * C, q.y * S, q.x * S, q.y * C);
    vec2 da = vec2(u.z - u.w, u.z + u.w), k = floor(da / PAS + 0.5);
    da = (da - k * PAS) / M;
    bool haut = abs(da.x) < 0.335;
    vec2 a = haut ? vec2((u.x + u.y) / M + 0.25, da.x) : vec2((u.x - u.y) / M + 0.75, da.y);
    vec4 c = chaine(a);
    vec2 g = vec2(C * c.x + S * c.y, (S * c.x - C * c.y) * (haut ? 1.0 : -1.0));
    float fer_ = sat(0.5 - c.w * (M * 0.095 * 1.25) / PX), dist = max(c.w, 0.0) * 0.095;
    dist = haut ? dist : min(dist, abs(da.x) - 0.300);
    // fer de la chaîne : barres rondes, dessus poli par le frottement ; corps : fer noir martelé
    vec3 f1 = nua(p * vec3(20.0, 31.0, 31.0)), ce = cel(p * vec3(11.0, 15.0, 15.0) + (f1 - 0.5) * 0.35);
    bool fer = c.w < 0.0;
    vec2 pe = (fer ? g : vec2(0.0)) + (f1.xy - 0.5) * 0.22;
    vec3 n = galbe(VN * (fer ? 0.30 + 0.70 * sqrt(max(c.z, 0.0)) : 1.0) + TU * pe.x + TV * pe.y, p, fer ? 0.9 : 2.0);
    vec3 e = decor(refl(n), fer ? 0.14 : 0.34);
    vec3 acier = hexc(0x1a1a1f) + min(e, vec3(1.25)) * ((0.34 + 0.52 * sat(c.z * 1.5 - 0.35)) * (0.62 + 0.5 * f1.z));
    vec3 corps = (hexc(0x0e0c0d) + min(e * e, vec3(0.75)) * 0.14) * (0.75 + 0.5 * ce.z) * (1.0 - 0.70 * sat(1.0 - dist * 6.0)) * mix(1.0, RELIEF, 0.7);
    // le point très chaud suit sa chaîne
    float ch = abs(fract((haut ? a.x : -a.x) / 9.0 - t * 0.045 + (haut ? k.x * 0.41 + 0.42 : k.y * 0.41 + 0.95)) - 0.5) * 9.0;
    float cc = sat(1.0 - ch / 1.35), chaud = cc * sat(1.3 - max(c.w, 0.0) * 0.11);
    // braise : les fentes du fer s'allument près des maillons
    float pr = sat(1.0 - dist * 1.30), fente = trait(ce.x, 0.022, min(PX * 13.0, 0.10)), lueur = sat(1.0 - ce.x * 4.5);
    float br = pr * pr * (0.28 + 0.28 * ce.z) + chaud * 0.9;
    vec3 rouge = flamme(fer ? 0.22 + 0.55 * cc : 0.16 + 0.46 * br + 0.30 * fente * br);
    float bas = sat(1.0 - c.z * 1.35);
    EM = fer ? hexc(0xff3c06) * bas * bas * 0.22 + rouge * (cc * cc * 0.95)
             : rouge * (fente * br * 1.1 + lueur * lueur * br * 0.38 + sat(1.0 - dist * 9.0) * (0.22 + chaud));
    return mix(corps, acier * (1.0 - 0.6 * cc), fer_);
}
#endif

#if CAMO_ID == 210
#define PIECES 1
// ------------------------------------------------------------------ 210 Phénix (mythique, animé) : laque de braise presque noire ; la tête d'un phénix gravée en or incandescent sur la carcasse, le bec vers la
vec3 camo(vec3 p) {
    float t = CamoTime;
    NO_SHADE = 0.35;
    vec2 q = flanc(p), h = (q - vec2(-0.108, 0.096)) / 0.205 + 0.5;
    // plumes couchées vers la crosse : éventail dont le centre est devant la bouche (angle, logarithme du rayon)
    vec2 c = q - vec2(0.80, 0.150);
    float an = c.y / c.x, px = pixelCase(q), ir = inversesqrt(dot(c, c));
    const float K = 34.0 / TAU;
    float dp = lireCase(2, 2, fract(vec2(an * (1.0 - 0.33 * an * an), log(ir)) * K + vec2(0.02, 0.62)), px * K * ir);
    // tête : posée une fois sur la carcasse ; les plumes passent derrière, à distance de son contour
    vec2 o = abs(h - 0.5);
    float dt = max(o.x, o.y) < 0.5 ? lireCase(2, 3, h, px / 0.205) : -1.0;
    bool tete = dt > -0.50;
    float d = tete ? dt : min(dp, -0.50 - dt), pd = tete ? px / 0.205 : px * K * ir;
    // la case porte la forme (de 0 à 0,25) puis la chaleur ; liseré d'au moins un pixel
    float dedans_ = encrePx(d, pd), ch = sat((d - 0.25) * 1.39), bord_ = dedans_ * sat((clamp(pd * 14.0, 0.15, 0.24) - d) * 14.0);
    float av = p.x + 0.5, onde = sat(1.0 - abs(fract(av * 0.8 + t * 0.10) - 0.5) * 4.0);
    onde *= onde;
    vec3 r = refl(galbe(VN, p, 3.0)), e = decor(r, 0.20);
    // fond : braise éteinte, rougie contre les plumes
    vec3 b = nua(vec3(q * vec2(9.0, 13.0), 0.0) + vec3(0.0, -t * 0.03, 0.0));
    float lueur = sat(1.0 + d * 1.4) * (1.0 - dedans_);
    vec3 fond = vec3(0.034, 0.016, 0.014) + min(e * e, vec3(1.0)) * 0.05;
    // plumes : pied noir, coeur orange, pointe et tige d'or, liseré presque blanc
    vec3 feu_ = flamme(1.24 * ch - 0.02), blanc = vec3(1.0, 0.86, 0.50);
    vec3 col = mix(fond, feu_ * (0.50 + 0.50 * min(lum3(e), 1.1)), dedans_) + min(decor(r, 0.05), vec3(1.3)) * (0.045 + 0.55 * LARGE * fresnel(NDV));
    col = mix(col, blanc * 0.55, bord_);
    EM = feu_ * dedans_ * ch * (0.18 + 0.30 * onde) + mix(vec3(1.0, 0.50, 0.12), blanc, bord_) * bord_ * (0.40 + 0.35 * onde) + vec3(0.62, 0.10, 0.01) * lueur * lueur * (0.16 + 0.30 * onde + 0.20 * b.x);
    // braises qui montent
    vec3 s = cel(q * vec2(34.0, 30.0) - vec2(b.y * 0.6, t * 0.30));
    EM += vec3(1.0, 0.46, 0.10) * sat(1.0 - s.y * 8.5) * sat(s.z * 30.0 - 23.5) * (1.0 - dedans_) * 1.3;
    return col * mix(1.0, RELIEF, 0.6);
}
#endif

#if CAMO_ID == 211
#define PIECES 1
// ------------------------------------------------------------------ 211 Abysses (mythique, animé) : eau noire et bleue sous un verre poli ; la lumière tombe en rayons de la surface ; une grande méduse
vec3 camo(vec3 p) {
    float t = CamoTime;
    NO_SHADE = 0.45;
    vec2 q = flanc(p);
    vec3 n = galbe(VN, p, 2.6);
    vec3 w = nuad(vec3(q * vec2(4.0, 6.0) + vec2(t * 0.02, 0.0), 0.0));
    float haut = sat(q.y * 5.4 - 0.06 + 0.24 * (w.x - 0.5));
    vec3 col = ramp4(haut, hexc(0x010206), hexc(0x010917), hexc(0x031a35), hexc(0x083a5c));
    // rayons qui tombent de la surface, penchés
    float rx = q.x + 0.55 * q.y;
    float ray = nua(vec2(rx * 13.0 + t * 0.05, 3.0 + t * 0.02)).x * 0.62 + nua(vec2(rx * 33.0 - t * 0.06, 7.0)).y * 0.38;
    ray = sat(ray * 4.2 - 1.95);
    col += hexc(0x2f9fd0) * ray * haut * 0.55;
    EM = hexc(0x0d5f8c) * ray * haut * haut * 0.35;
    // plancton
    vec2 s1 = etoiles(vec3(q + vec2(t * 0.003, t * 0.004), 0.0), 46.0, 0.075, 0.70);
    EM += mix(hexc(0x54e8ff), hexc(0x9affc8), fract(s1.y * 13.0)) * s1.x * (0.35 + 0.25 * sin(t * 0.9 + s1.y * 80.0));
    // méduses : la grande sur la carcasse, une petite au loin sur la crosse
    bool loin = q.x < -0.235;
    vec2 c = loin ? vec2(-0.392, 0.078) : vec2(-0.034, 0.052);
    float ta = loin ? 0.115 : 0.190, ph = loin ? 2.1 : 0.0, bat = sin(t * 0.9 + ph), px = PX * 0.707 / ta;
    vec2 u = (q - c) / ta - vec2(0.02 * sin(t * 0.4 + ph), 0.025 * sin(t * 0.5 + ph));
    u += vec2(u.y, -u.x) * (loin ? -0.30 : 0.10);
    vec2 ub = vec2(u.x * (1.0 + 0.045 * bat), u.y * (1.0 - 0.035 * bat)) + 0.5;
    float v = (0.53 - ub.y) * 0.80;
    float clo = sat(dessinPx(2, 4, ub, px) * 0.498 + 0.502);
    float fil = sat(dessinPx(2, 5, vec2(ub.x + 0.05 * sat(v * 3.0) * sin(v * 7.0 - t * 0.9 + ph), 1.0 - v), px) * 0.498 + 0.502) * step(0.0, v);
    float coeur = sat(1.15 - 4.6 * length((u - vec2(0.0, 0.17)) * vec2(0.8, 1.2)));
    vec3 lum = mix(hexc(0x58cfff), hexc(0xff86dc), coeur * 0.85) * clo + mix(hexc(0x3fe6e0), hexc(0x9a86ff), sat(v * 1.4)) * fil * 0.80;
    lum += vec3(0.60, 0.85, 1.0) * clo * clo * clo * 0.9;
    col *= 1.0 - 0.55 * sat(clo * 2.2);
    EM += lum * (loin ? 0.42 : 0.92 + 0.12 * bat);
    return vernis(col, n, 0.04, 0.9) * mix(1.0, RELIEF, 0.5);
}
#endif

#if CAMO_ID == 212
#define PIECES 1
// ------------------------------------------------------------------ 212 Prisme (mythique, animé) : cristal sombre taillé à grandes facettes droites, du violet de la crosse au cyan du garde-main ; arêtes
vec3 camo(vec3 p) {
    float t = CamoTime;
    NO_SHADE = 0.50;
    vec2 q = flanc(p);
    vec2 pf = vec2(dot(OEIL, TU), dot(OEIL, TV)) / max(NDV, 0.35);          // glissement d'un dessin posé au fond du verre
    const float TA = 0.44;
    vec2 uv = q / TA + vec2(0.10, 0.36);
    float g = dessinRepete(2, 8, uv) * 0.498 + 0.502, d = dessinRepete(2, 9, uv);
    float g2 = dessinRepete(2, 8, (q + pf * 0.024) / 0.31 + vec2(0.61, 0.17)) * 0.498 + 0.502;
    // écart à l'arête la plus proche, en longueurs d'arme
    float ec = max(0.030 - d, 0.0) * (0.09375 * TA), px = PX * 0.707;
    // chaque facette penche d'un côté tiré de son numéro
    float an = g * 23.0;
    vec3 n = normalize(VN + (TU * cos(an) + TV * sin(an)) * (0.16 + 0.34 * fract(g * 7.3)));
    vec3 r = refl(n), e = decor(r, mix(0.5, 0.03, LARGE));
    float L = min(lum3(e), 1.4), ndv = regard(n);
    // une seule famille : violet, bleu, cyan, une pointe de rose ; la teinte glisse le long de l'arme et saute un peu d'une facette à l'autre
    float te = sat(0.12 + 0.80 * (p.x + 0.5) + 0.42 * (g - 0.5));
    vec3 teinte = ramp5(te, hexc(0xc23cff), hexc(0x6a28ff), hexc(0x2a4cff), hexc(0x10a4ff), hexc(0x35f0ff));
    vec3 col = teinte * (0.035 + 0.24 * g2 * g2 + 0.50 * L * L) + ton(e * (0.25 + 0.75 * e)) * (0.10 + 0.60 * LARGE * fresnel(ndv));
    // la facette qui s'allume : son reflet s'aligne ; dégradé lisse dans la même famille
    float al = fract(g * 5.7 + dot(r, vec3(0.9, 0.7, 0.8)) + t * 0.018), vif = smoothstep(0.86, 0.92, al) * smoothstep(1.0, 0.97, al);
    vec3 clair = mix(mix(teinte, hexc(0xff7ae0), sat(0.5 + 3.0 * r.x)), hexc(0xdcf4ff), sat(L * 0.7 - 0.1));
    col = mix(col, clair * (0.60 + 0.55 * L), vif * 0.80);
    // arêtes : un fil blanc, et de part et d'autre tout l'arc-en-ciel dans leur épaisseur
    float onde = sat(1.0 - abs(fract(p.x * 0.8 + 0.3 * p.y - t * 0.08) - 0.5) * 4.0);
    onde *= onde;
    float ras = sat(1.0 - ec / 0.0050), fil = trait(ec, 0.00065, px);
    vec3 sp = spectre(0.92 - ec * 165.0) * ras;
    col = mix(col, sp * (0.45 + 0.45 * L), ras * 0.55);
    EM = clair * vif * 0.14 + sp * (0.05 + 0.40 * onde) + vec3(0.80, 0.90, 1.0) * fil * (0.18 + 0.60 * onde) + teinte * onde * g2 * 0.08;
    col = mix(col, vec3(0.90, 0.95, 1.0) * (0.50 + 0.50 * L), fil * 0.88);
    return col * reliefMetal(0.6);
}
#endif

// ================================================================== skins : peintures, camouflages et Noël
// OUTILS DES PEINTURES (communs aux skins 13 à 16, 20 à 25, 48, 89 et de Noël) : dessins de la planche partagée (canal 3), lumière des laques
#if CAMO_ID >= 13 && CAMO_ID <= 16 || CAMO_ID >= 20 && CAMO_ID <= 25 || CAMO_ID == 48 || CAMO_ID == 89 || CAMO_ID >= 91 && CAMO_ID <= 99 && CAMO_ID != 97
// l'arme dépliée : x vers la bouche, y vers le haut ; les pans penchés et le dessus continuent les côtés, sans étirer le dessin
vec2 deplie(vec3 p) {
    return p.xy + abs(p.z) * vec2(0.25, -0.3);
}

// distance au bord d'un dessin de la planche, en unités de l'arme (positive dedans) ; s : côté de la case sur l'arme ; uv dans la case
float motif(int n, vec2 uv, float s) {
    return lireCase(3, n, uv, PX * 0.707 / s) * 0.09375 * s;
}

// couverture d'une forme, bord net adouci sur un pixel (d : distance au bord en unités de l'arme)
float net(float d) {
    return sat(d / (0.8 * PX) + 0.5);
}

// reflet du regard (repère du monde) sur une arme bombée comme une carrosserie autour de son axe : l'horizon court d'un bout à l'autre ; k : force du
// bombé (8 laque, 5 mat). Beaucoup moins cher que galbe() : le bombé suit le haut de la vue, pas les axes de chaque face
vec3 bombe(float k) {
    float h = dot(P, vec3(0.0, 1.0, 0.55)) - 0.070;
    vec3 v = OEIL + VN * (2.0 * NDV) + vec3(P.x * k * -0.12, h * k / (1.0 + 3.0 * abs(h)), P.x * k * -0.12);
    return IViewRotMat * (v * inversesqrt(dot(v, v)));
}

// arêtes de la face : 1 au bord, 0 au-delà de w (unités de l'arme) ; s'efface sur les faces étroites et de loin
float arete(float w) {
    vec2 g = cotesPixels() * (PX * (0.707 / w));
    vec2 t = clamp(1.0 - (0.5 - abs(quadUV)) * g, 0.0, 1.0) * clamp(g * 0.7 - 1.0, 0.0, 1.0);
    return max(t.x, t.y) * clamp(1.6 - PX * (1.5 / w), 0.0, 1.0);
}

// peinture vernie : couleur éclairée par le décor (ciel dessus, sol dessous), vernis lisse par-dessus, arêtes claires, gravures lisibles ;
// rugo : 0,05 laque .. 0,4 satin ; force : éclat du vernis
vec3 laque(vec3 c, float rugo, float force) {
    NO_SHADE = 0.35;
    vec3 r = bombe(8.0);
    float f = 0.050 + 0.38 * LARGE * fresnel(NDV);
    vec3 col = c * (0.50 + 0.46 * min(lum3(decor(r, 0.85)), 1.1) + 0.40 * arete(0.0040));
    return (col * (1.0 - 0.6 * f) + ton(decor(r, mix(0.6, rugo, LARGE))) * (f * force)) * mix(1.0, RELIEF, 0.8);
}

// peinture mate ou tissu : ni vernis ni miroir, une lumière douce qui dessine le volume
vec3 mate(vec3 c) {
    NO_SHADE = 0.25;
    return c * (0.62 + 0.38 * min(lum3(decor(bombe(5.0), 0.95)), 1.1) + 0.30 * arete(0.0045)) * mix(1.0, RELIEF, 0.85);
}
#endif
// FIN DES OUTILS DES PEINTURES

#if CAMO_ID == 13
// ------------------------------------------------------------------ 13 Carbone : vraie toile de carbone sergée, fine et presque noire, dont une mèche sur deux s'allume quand
// l'angle change ; vernis épais ; pan noir mat bordé d'un double liseré rouge
vec3 camo(vec3 p) {
    NO_SHADE = 0.35;
    vec2 u = deplie(p);
    const float S = 380.0;
    vec2 q = u * S, c = floor(q), f = q - c - 0.5;
    bool couche = mod(c.x + c.y, 4.0) < 1.5;               // mèche du dessus : le long de l'arme, ou en travers
    float t = couche ? f.y : f.x;
    float d = pres(1.0 / S);                               // de loin : un noir profond et uni
    vec3 r = bombe(8.0);
    // toutes les mèches d'un même sens renvoient le même point du décor : le sergé s'éclaire d'un côté puis de l'autre quand l'arme tourne
    vec3 e = r + (couche ? vec3(0.0, 0.75, 0.0) : vec3(0.55, -0.15, 0.35)) * d;
    e = min(decor(e * inversesqrt(dot(e, e)), 0.45), vec3(1.0));
    float brin = mix(0.62, (couche ? 1.0 : 0.34) * (1.0 - 0.55 * smoothstep(0.22, 0.5, abs(t))), d);
    vec3 fibre = hexc(0x090a0c) + vec3(0.90, 0.95, 1.02) * e * e * 0.17 * brin;
    float s = u.x + 0.55 * u.y, b = abs(s + 0.075) - 0.034;
    fibre = mix(hexc(0x0b0c0e), fibre, net(b));
    fibre = mix(fibre, hexc(0xb00c14), max(net(0.0026 - abs(b - 0.006)), net(0.0012 - abs(b - 0.0135))));
    float fr = 0.060 + 0.60 * LARGE * fresnel(NDV);
    return (fibre + ton(decor(r, 0.05)) * fr * 1.25 + arete(0.0040) * 0.03) * mix(1.0, RELIEF, 0.7);
}
#endif

#if CAMO_ID == 14
// ------------------------------------------------------------------ 14 Woodland : le camouflage de forêt quatre tons : grandes taches nettes couchées le long de l'arme, toile mate
vec3 camo(vec3 p) {
    vec2 u = deplie(p) * (1.0 / 0.40);
    float a = motif(7, fract(u + vec2(0.13, 0.31)), 0.40), b = motif(7, fract(vec2(0.62 - u.x, u.y + 0.77)), 0.40), n = motif(7, fract(vec2(u.x * 1.25 + 0.41, 0.18 - u.y * 1.25)), 0.32);
    vec3 c = hexc(0x7c7650);
    c = mix(c, hexc(0x3c4b2a), net(a + 0.012));
    c = mix(c, hexc(0x4f3724), net(b));
    c = mix(c, hexc(0x15160f), net(n - 0.006));
    // toile antidéchirure : petits carreaux, visibles de près
    vec2 t = abs(fract(deplie(p) * 95.0) - 0.5);
    c *= 1.0 - 0.16 * smoothstep(0.40, 0.5, max(t.x, t.y)) * pres(0.007);
    return mate(c * (0.92 + 0.16 * nua(p * 60.0).x));
}
#endif

#if CAMO_ID == 15
// ------------------------------------------------------------------ 15 Digital : camouflage urbain pixellisé : grands amas couchés, bords en escalier, quatre gris francs, toile
// mate ; de loin les petits carrés se fondent, les amas restent
vec3 camo(vec3 p) {
    vec2 u = deplie(p);
    const float N = 112.0;
    float pr = pres(1.0 / N);
    bool pixels = pr > 0.0;
    vec2 k = floor(u * N), q = (pixels ? (k + 0.5) / N : u) * (1.0 / 0.40);
    float br = ((h1(k + 7.0) - 0.5) + (h1(floor(k * 0.5) + 19.0) - 0.5)) * 0.016 * sat(pr * 2.0);
    float a = motif(7, fract(q + vec2(0.13, 0.31)), 0.40) + 0.012 + br, b = motif(7, fract(vec2(0.62 - q.x, q.y + 0.77)), 0.40) - 0.004 + br,
          n = motif(7, fract(vec2(q.x * 1.3 + 0.41, 0.18 - q.y * 1.3)), 0.31) - 0.004 + br;
    vec3 c = hexc(0x8b9096);
    c = mix(c, hexc(0x565c65), pixels ? step(0.0, a) : net(a));
    c = mix(c, hexc(0xc3c8cc), pixels ? step(0.0, b) : net(b));
    c = mix(c, hexc(0x1d2024), pixels ? step(0.0, n) : net(n));
    return mate(c * (0.94 + 0.12 * nua(p * 60.0).x));
}
#endif

#if CAMO_ID == 16
// ------------------------------------------------------------------ 16 Tigre : fauve mat, rayures noires au pinceau nettes et effilées, ventre crème
vec3 camo(vec3 p) {
    vec2 u = deplie(p);
    float n = nua(p * vec3(4.0, 6.0, 6.0)).x - 0.5;
    vec2 q = u * vec2(1.0 / 0.36, 1.0 / 0.32) + vec2(0.35 * u.y / 0.32, 0.10 * n);
    float d = motif(9, fract(q + vec2(0.0, 0.52)), 0.34), e = motif(9, fract(q * vec2(-1.0, 1.0) + vec2(0.31, 0.05)), 0.34);
    float t = sat(0.42 + 2.6 * (u.y - 0.05) + n * 0.6);
    vec3 c = ramp4(t, hexc(0xd9bd8a), hexc(0xd77f22), hexc(0xbd5510), hexc(0x9a3c08));
    c = mix(c, c * hexc(0xb8703c), net(e - 0.004));
    c = mix(c, hexc(0x0e0a08), net(d));
    return mate(c * (0.92 + 0.16 * nua(p * 60.0).x));
}
#endif

#if CAMO_ID == 20
// ------------------------------------------------------------------ 20 Carmin : livrée de course : crosse carmin barrée de blanc, puis des bandes penchées qui
// s'affinent vers la bouche sur noir satiné
vec3 camo(vec3 p) {
    vec2 u = deplie(p);
    float s = u.x + 0.55 * u.y;
    float t = (s + 0.215) / 0.082, k = floor(t);
    float plein = 0.86 - 0.125 * k;
    float bande = k < 0.0 ? 1.0 : net(min(t - k, plein - (t - k)) * 0.082 * 0.876);
    vec3 c = mix(hexc(0x0f1013), hexc(0x9c0817), bande);
    c = mix(c, hexc(0xe9e9e6), net(0.0036 - abs(s + 0.262) * 0.876));
    return laque(c, 0.10, 1.0);
}
#endif

#if CAMO_ID == 21
// ------------------------------------------------------------------ 21 Bleu nuit : bleu métallisé verni, chevrons blancs pointés vers la bouche, avant plus clair ;
// deux filets clairs courent dans l'axe entre les chevrons
vec3 camo(vec3 p) {
    vec2 u = deplie(p);
    float y = fract((u.y + 0.015) / 0.19) * 0.19 - 0.095;
    float s = u.x + 0.80 * abs(y) + 0.02;
    const float L = 0.33;
    float m = s - floor(s / L + 0.38) * L;
    vec3 c = m > 0.0 ? hexc(0x0b2456) : hexc(0x060d20);
    // métallisé : grains fins qui s'allument
    c *= 0.86 + 0.34 * nua(p * 95.0).x * pres(0.004) + 0.17 * (1.0 - pres(0.004));
    float b = max(net(0.0074 - abs(m) * 0.78), max(net(0.0050 - abs(m - 0.028) * 0.78), net(0.0025 - abs(m - 0.048) * 0.78)));
    c = mix(c, hexc(0xe2e8f2), b);
    c = mix(c, hexc(0x6f97dc), net(0.0014 - abs(abs(y) - 0.012)) * step(0.075, m));
    return laque(c, 0.06, 1.3);
}
#endif

#if CAMO_ID == 22
// ------------------------------------------------------------------ 22 Arctique : blanc nacré imprimé de signes techniques noirs entre de grands blancs, un seul filet orange
vec3 camo(vec3 p) {
    vec2 u = deplie(p);
    const float S = 0.17;
    float cote = p.z > 0.0 ? -1.0 : 1.0;
    // corps : la planche de signes ; chargeur (sous le corps) : un numéro
    bool bas = u.y < -0.024;
    vec2 uv = vec2(fract(p.x * cote * (1.0 / 0.30) + 0.36) * (0.30 / S), (u.y + 0.0160) * (1.0 / S));
    vec2 un = vec2((fract((p.x + 0.01) * (1.0 / 0.2155) + 0.5) - 0.5) * cote * (0.2155 / 0.080), (u.y + 0.092) * (1.0 / 0.080)) + 0.5;
    vec2 b = abs((bas ? un : uv) - 0.5);
    float d = motif(bas ? 5 : 4, bas ? un * 0.5 + 0.5 : uv, S);
    d = max(b.x, b.y) < 0.49 && abs(normaleFace().z) > 0.6 ? d : -0.1;
    // pans noirs : bout de la crosse, avant du garde-main
    float s = u.x + 0.55 * u.y;
    float pan = max(net(-0.445 - s), net(s - 0.205));
    vec3 c = mix(hexc(0xc9cdd4), hexc(0x14161a), max(net(d) * step(abs(s + 0.125), 0.315), pan));
    c = mix(c, hexc(0xf0480c), net(0.0040 - abs(s - 0.192)));
    // nacre : le blanc tire au bleu ou au rose selon l'angle
    float ir = NDV * 1.3 + p.x * 0.9 + VN.y * 0.5;
    c *= vec3(1.0 + 0.05 * sin(TAU * ir), 1.0, 1.0 - 0.05 * sin(TAU * ir));
    return laque(c, 0.10, 0.95);
}
#endif

#if CAMO_ID == 23
// ------------------------------------------------------------------ 23 Olive : peinture militaire mate, étoile et numéro au pochoir, bande ocre, arêtes usées par endroits
vec3 camo(vec3 p) {
    vec2 u = deplie(p);
    vec3 a = nua(p * vec3(5.0, 7.0, 7.0)), g = nua(p * 42.0);
    vec3 c = mix(hexc(0x343a21), hexc(0x444b27), sat(a.x * 1.6 - 0.3)) * (0.92 + 0.16 * g.x);
    float s = u.x + 0.45 * u.y;
    c = mix(c, hexc(0xa87a1c), max(net(0.0085 - abs(s - 0.040)), net(0.0030 - abs(s - 0.060))));
    // étoiles sur la carcasse et la crosse, numéro sur le chargeur (cases partagées en quatre)
    float cote = p.z > 0.0 ? -1.0 : 1.0;
    bool bas = u.y < -0.024;
    vec2 q = (bas ? vec2((fract((p.x + 0.01) * (1.0 / 0.2155) + 0.5) - 0.5) * cote * (0.2155 / 0.080), (u.y + 0.092) * (1.0 / 0.080))
                  : p.x < -0.24 ? vec2((p.x + 0.400) * cote, u.y - 0.046) * (1.0 / 0.100) : vec2((p.x + 0.105) * cote, u.y - 0.090) * (1.0 / 0.082)) + 0.5;
    vec2 b = abs(q - 0.5);
    float d = max(b.x, b.y) < 0.49 ? motif(5, q * 0.5 + vec2(bas ? 0.5 : 0.0, 0.5), 0.20) : -0.1;
    // pochoir à la bombe : grains manquants
    c = mix(c, hexc(0xcbc5aa), net(d) * sat(3.6 * g.y - 0.30));
    // usure : l'acier paraît par endroits sur les arêtes, jamais en trait continu
    float use = sat((arete(0.0026) * sat(4.6 * g.z + 2.2 * a.y - 3.35) - 0.25) * 4.0);
    return mate(mix(c, hexc(0x666b63), use * 0.7));
}
#endif

#if CAMO_ID == 24
// ------------------------------------------------------------------ 24 Sable : deux tons désert posés à la bombe à travers un filet, deux sangles de toile nouées autour de l'arme,
// arêtes usées par endroits
vec3 camo(vec3 p) {
    vec2 u = deplie(p), id;
    vec3 a = nua(p * vec3(5.0, 7.0, 7.0) + 5.0), g = nua(p * 42.0);
    // bandes penchées, bord vaporisé
    float s = (u.x + 0.62 * u.y) / 0.235 + (a.x - 0.5) * 0.55;
    float f = 1.0 - smoothstep(0.17, 0.33, abs(fract(s) - 0.5));
    // filet : le brun ne passe que dans ses mailles, au bord des bandes
    float h = hexa(u / 0.0135, id);
    float brun = max(sat(f * 3.0 - 2.0), sat(f * 5.0) * net((h - 0.085) * 0.0135));
    vec3 c = mix(hexc(0xb59a6c), hexc(0x64492f), brun) * (0.93 + 0.14 * g.x);
    float use = sat((arete(0.0026) * sat(4.6 * g.z + 2.2 * a.y - 3.35) - 0.25) * 4.0);
    c = mix(c, hexc(0x6a665f), use * 0.8);
    // sangles : toile tissée en chevrons, bords cousus, ombre dessous
    float x = u.x - 0.10 * u.y, e = 0.0165 - min(abs(x + 0.350), abs(x - 0.095));
    float tisse = 0.80 + 0.32 * sat(sin((abs(fract(u.y * 60.0) - 0.5) * 0.9 + x * 150.0) * TAU) + 0.4) * pres(0.006);
    float cousu = net(0.0011 - abs(e - 0.0035)) * step(0.35, fract(u.y * 130.0));
    vec3 toile = mix(hexc(0x3b3325) * tisse, hexc(0xa08c62), cousu * pres(0.004));
    c *= 1.0 - 0.40 * sat(1.0 + e * 220.0);
    c = mix(c, toile, net(e));
    return mate(c);
}
#endif

#if CAMO_ID == 25
// ------------------------------------------------------------------ 25 Sakura : une branche de cerisier noire court de la crosse au garde-main sur laque blanc cassé,
// fleurs roses entières ; le chargeur reste calme
vec3 camo(vec3 p) {
    vec2 u = deplie(p);
    const float S = 0.25;
    vec2 q = vec2(u.x + 0.52, u.y + 0.036) / S;
    float rang = floor(q.y);
    q.x += rang * 0.9;
    float k = floor(q.x);
    int moitie = int(mod(k, 2.0));
    vec2 uv = q - vec2(k, rang);
    float br = motif(moitie, uv, S), fl = motif(2 + moitie, uv, S);
    float dessus = step(-0.5, rang);
    vec3 c = hexc(0xcdc3bb);
    c = mix(c, hexc(0x1a1215), net(br + 0.0008) * dessus);
    // contour cerise, pétales du rose à la pointe pâle
    c = mix(c, hexc(0x8e1c42), net(fl + 0.0019) * dessus);
    c = mix(c, mix(hexc(0xd95f86), hexc(0xefabbf), sat(fl * 130.0)), net(fl) * dessus);
    return laque(c, 0.12, 0.9);
}
#endif

#if CAMO_ID == 48
// ------------------------------------------------------------------ 48 Rouille : acier bleui poli, rongé par plaques et par les arêtes : liseré cuivré au bord, croûte écaillée du
// brun sombre à l'orange, coulures et petits points autour ; le flanc de la carcasse reste d'acier
vec3 camo(vec3 p) {
    NO_SHADE = 0.30;
    vec3 a = nua(p * vec3(3.8, 6.0, 6.0) + 7.0), f = nua(p * vec3(22.0, 30.0, 30.0)), g = nua(p * 120.0);
    float ar = arete(0.0055);
    // la rouille gagne les bouts et le bas ; des coulures descendent
    float coul = nua(vec2(p.x * 42.0 + p.z * 20.0, p.y * 3.5)).y;
    float v = (a.x - 0.5) * 0.95 + (f.x - 0.5) * 0.42 + (coul - 0.5) * 0.30 + ar * (0.05 + 0.42 * (f.y - 0.40)) - 0.13 * cos((p.x + 0.10) * 13.0) - 0.070 - 0.35 * (p.y - 0.07);
    v = max(v, (f.z - 0.78) * 0.9);
    float croute = sat(v * 42.0 + 0.5), tache = smoothstep(-0.09, 0.0, v);
    vec3 r = bombe(8.0);
    float raie = nua(vec2(p.x * 6.0, (p.y + p.z * 0.8) * 170.0)).x;
    float L = lum3(decor(r, 0.12)) * (0.75 + 0.50 * raie) + 0.16 * LARGE * fresnel(NDV);
    vec3 acier = ramp4(L / (L + 0.80), hexc(0x0c1018), hexc(0x2a3444), hexc(0x66768c), hexc(0xd4deea)) + ar * 0.05;
    acier = mix(acier, acier * hexc(0xb86a34) + hexc(0x1a0b04), tache * 0.8);
    // croûte : écailles sombres, creux orange vif, bord éclairé
    vec3 ec = cel(p * vec3(34.0, 40.0, 40.0) + f * 0.35);
    float t = sat(0.42 + (f.z - 0.5) * 1.1 + (g.x - 0.5) * 0.55 + (ec.z - 0.5) * 0.45 - 0.30 * sat(1.0 - v * 16.0));
    vec3 rouille = ramp4(t, hexc(0xa85a26), hexc(0x7a3b1b), hexc(0x4c2614), hexc(0x24120b)) * (0.76 + 0.42 * g.y);
    rouille *= (0.62 + 0.40 * min(lum3(decor(r, 0.95)), 1.1)) * (0.62 + 0.38 * sat(ec.x * 7.0));
    return mix(acier, rouille, croute) * mix(1.0, RELIEF, 0.7);
}
#endif

#if CAMO_ID == 89
#define PIECES 3
// ------------------------------------------------------------------ 89 Rouages (légendaire, animé) : mouvement d'horlogerie sous verre noir : grandes roues de laiton ajourées
// et leurs pignons, qui s'engrènent vraiment et tournent lentement ; rubis aux axes ; platine sombre à côtes de Genève
vec3 camo(vec3 p) {
    vec2 u = deplie(p);
    // une grande roue (30 dents) toutes les 0,36 et un pignon (15 dents) de chaque côté ; le chargeur a sa roue en son milieu
    bool bas = u.y < -0.022;
    vec2 q = bas ? vec2(u.x, u.y + 0.076) : vec2(u.x + 0.095, u.y - 0.073);
    q.x -= floor(q.x * (1.0 / 0.36) + 0.5) * 0.36;
    float cote = q.x > 0.0 ? 1.0 : -1.0;
    // axe du pignon : 0,1161 du centre, 20 degrés au-dessus de l'horizontale ; phases calculées pour que ses dents tombent entre celles de la roue
    vec2 q2 = q - vec2(0.1091 * cote, 0.0397);
    float w = CamoTime * 0.20, w2 = (cote > 0.0 ? 3.97935 : 5.02655) - 2.0 * w;
    vec2 c1 = vec2(cos(w), sin(w)), c2 = vec2(cos(w2), sin(w2));
    float d1 = dessinPx(3, 12, vec2(q.x * c1.x + q.y * c1.y, q.y * c1.x - q.x * c1.y) * (1.0 / 0.170) + 0.5, PX * 0.707 / 0.170) * 0.09375 * 0.170;
    float d2 = dessinPx(3, 13, vec2(q2.x * c2.x + q2.y * c2.y, q2.y * c2.x - q2.x * c2.y) * (1.0 / 0.090) + 0.5, PX * 0.707 / 0.090) * 0.09375 * 0.090;
    float d = max(d1, d2);
    q = d1 > d2 ? q : q2;
    // platine : côtes de Genève, ombre portée des roues
    vec3 col = hexc(0x15171c) * (0.65 + 0.75 * fract(dot(u, vec2(0.80, 0.60)) * 62.0)) * (1.0 - 0.72 * sat(1.0 + d * 110.0));
    // laiton brossé en rond autour de l'axe, tranche claire
    float l2 = dot(q, q) + 1e-9, s = (2.0 * q.x * q.y) / l2;
    float L = 0.22 + 0.62 * s * s + 0.22 * sat(1.0 - d * 900.0);
    col = mix(col, ramp5(L, hexc(0x2a1a08), hexc(0x7a5418), hexc(0xc08a34), hexc(0xeec878), hexc(0xfff0cc)), net(d));
    // rubis serti à chaque axe
    float l = sqrt(l2) * (d1 > d2 ? 1.0 : 1.35);
    col = mix(col, hexc(0xf0cc80), net(0.0078 - l));
    col = mix(col, hexc(0xc0061e) * (0.55 + 0.9 * sat(1.0 + (q.y - q.x - 0.0045) * 160.0)), net(0.0054 - l));
    return laque(col, 0.05, 1.35);
}
#endif

#if CAMO_ID == 91
// ------------------------------------------------------------------ 91 Guirlande (légendaire, animé) : laque vert sapin ; un fil doré court en festons le long de l'arme, chargé
// d'ampoules de quatre couleurs qui respirent par vagues lentes et éclairent la laque
vec3 ampoule(float k) {
    k = mod(k, 4.0);
    return k < 0.5 ? hexc(0xff2a1c) : k < 1.5 ? hexc(0xffc23a) : k < 2.5 ? hexc(0x35b4ff) : hexc(0x4dff7a);
}

vec3 camo(vec3 p) {
    float t = CamoTime;
    vec2 u = deplie(p);
    const float L = 0.216, B = 0.027;
    float rang = floor((u.y + 0.035) / 0.19);
    u.x += rang * 0.108;
    float y = u.y - rang * 0.19;
    // feston : parabole entre deux points d'accroche ; ampoules au pas B, pendues au fil
    float x = u.x / L, a = 2.0 * (x - floor(x)) - 1.0;
    float yf = 0.088 + 0.045 * a * a, pente = 0.180 * a / L;
    float df = abs(y - yf) * inversesqrt(1.0 + pente * pente);
    float k = floor(u.x / B), xk = (k + 0.5) * B;
    float ak = 2.0 * fract(xk / L) - 1.0;
    vec2 q = vec2(u.x - xk, y - (0.088 + 0.045 * ak * ak) + 0.0125);
    float d = (1.0 - length(q / vec2(0.0068, 0.0092))) * 0.0072;
    vec3 c = ampoule(k + 2.0 * rang);
    float vague = 0.5 + 0.5 * sin(TAU * (t * 0.22 - k * 0.11));
    float on = 0.45 + 0.55 * vague;
    float halo = sat(1.0 + d * 30.0);
    halo *= halo;
    vec3 fond = mix(hexc(0x04180d), hexc(0x0d3a20), sat(u.y * 3.0 + 0.45));
    fond = mix(fond, hexc(0xe0aa48), net(0.0016 - df));
    fond = mix(fond, hexc(0xe8c070), net(min(0.0030 - abs(q.x), 0.0030 - abs(q.y - 0.0095))));
    float b = net(d);
    vec3 col = laque(mix(fond + c * halo * on * 0.20, c * 0.35, b), 0.06, 1.15);
    float coeur = sat(1.0 - length((q - vec2(0.0, -0.0015)) / vec2(0.0052, 0.0072)));
    EM = b * (c * (0.25 + 0.75 * on) + coeur * on * 0.55) * 0.9 + c * halo * halo * on * 0.16 * (1.0 - b);
    return col;
}
#endif

#if CAMO_ID == 92
#define PIECES 4
// ------------------------------------------------------------------ 92 Flocon royal (épique) : laque bleu roi ; de grands flocons d'argent ciselés, posés un par un, et quelques
// petites étoiles de glace ; canon et petites pièces argentés
vec3 camo(vec3 p) {
    NO_SHADE = 0.35;
    vec2 u = deplie(p);
    // un grand flocon toutes les 0,25 ; le chargeur en porte un plus petit, en son milieu
    bool bas = u.y < -0.022;
    float S = bas ? 0.112 : 0.152;
    vec2 q = bas ? vec2(u.x + 0.010, u.y + 0.074) : vec2(u.x + 0.105, u.y - 0.073);
    q.x -= floor(q.x * (1.0 / 0.25) + 0.5) * 0.25;
    // petites étoiles entre les grands
    vec2 g = (u + vec2(0.031, 0.012)) * (1.0 / 0.066), c = floor(g);
    vec3 h = h3(c + 5.0);
    bool grand = dot(q, q) < 0.2564 * S * S || h.x < 0.45;
    float s = grand ? S : 0.026 + 0.022 * h.z;
    float d = dessinPx(3, grand ? 10 : 11, (grand ? q : (g - c - 0.5) * 0.066) / s + 0.5, PX * 0.707 / s) * 0.09375 * s;
    float a = net(d);
    // laque : dégradé bleu roi, ombre fine autour de l'argent
    vec3 r = bombe(8.0);
    float f = 0.050 + 0.38 * LARGE * fresnel(NDV);
    vec3 bleu = mix(hexc(0x04103c), hexc(0x12349a), sat(0.5 + 3.2 * (u.y - 0.06))) * (1.0 - 0.45 * sat(1.0 + d * 260.0));
    bleu = bleu * (0.50 + 0.46 * min(lum3(decor(r, 0.85)), 1.1) + 0.40 * arete(0.0040)) * (1.0 - 0.6 * f) + ton(decor(r, 0.05)) * (f * 1.3);
    // argent : bombé, plus clair au milieu du trait
    vec3 arg = rampeArgent(decor(r, 0.20) * 0.9 + 0.30 + 0.35 * sat(d * 900.0));
    return mix(bleu, arg, a) * mix(1.0, RELIEF, 0.65);
}
#endif

#if CAMO_ID == 93
// ------------------------------------------------------------------ 93 Nuit d'hiver (légendaire, animé) : sous une laque, une forêt de sapins enneigés devant la pleine lune, son
// reflet dans un lac gelé (bas de l'arme, chargeur), et la neige qui tombe doucement
vec3 camo(vec3 p) {
    float t = CamoTime;
    vec2 u = deplie(p);
    // rive du lac à y = 0,028 : dessus la forêt, dessous son reflet étiré et ridé
    float h = u.y - 0.028, eau = step(h, 0.0);
    float y = abs(h) * (1.0 - 0.25 * eau) + eau * 0.0025 * sin(u.y * 420.0 + 3.0 * sin(u.x * 30.0));
    // ciel : lueur froide à l'horizon, bleu nuit en haut ; pleine lune sur la crosse
    vec3 c = ramp4(y * 7.5, hexc(0x3f78b8), hexc(0x184385), hexc(0x0a1c4a), hexc(0x040a22));
    float dl = length(vec2(u.x + 0.330, y - 0.070)), ha = sat(1.0 - dl * 13.0);
    c += hexc(0x5c94d8) * ha * ha * 0.75;
    float lune = net(0.0165 - dl);
    c = mix(c, hexc(0xe6e0c8) * (0.72 + 0.45 * nua(vec3(p.xy * 34.0, 0.0)).x), lune);
    // forêt lointaine, puis la proche ; neige sur le dessus des branches
    float d2 = motif(8, vec2(fract(u.x * (1.0 / 0.118) + 0.37), min(y * (1.0 / 0.118) + 0.02, 0.98)), 0.118);
    vec2 v = vec2(fract(u.x * (1.0 / 0.165) + 0.12), min(y * (1.0 / 0.130) + 0.05, 0.96));
    float d1 = motif(8, v, 0.150), dn = motif(8, v + vec2(0.0, 0.024), 0.150);
    c = mix(c, hexc(0x275a9c), net(d2));
    c = mix(c, mix(hexc(0x040c1e), hexc(0xbfd6f0), net(-dn) * (1.0 - 0.6 * eau)), net(d1));
    c *= 1.0 - eau * vec3(0.55, 0.48, 0.36);
    c = mix(c, hexc(0xc9dcf2), net(0.0022 - abs(h)));
    // neige qui tombe, deux profondeurs
    vec3 n1 = cel(vec2(u.x + 0.004 * sin(t * 0.6 + u.y * 30.0), u.y + t * 0.012) * 27.0), n2 = cel(vec2(u.x + 0.31, u.y + t * 0.008) * 46.0);
    float n = max(net((0.075 * n1.z + 0.02 - n1.y) * (1.0 / 27.0)) * step(0.30, n1.z), net((0.055 - n2.y) * (1.0 / 46.0)) * step(0.45, n2.z) * 0.7) * (1.0 - lune);
    EM = hexc(0xe6e0c8) * lune * 0.30 + vec3(0.8, 0.9, 1.0) * n * 0.25;
    return laque(mix(c, vec3(0.90, 0.94, 1.0), n), 0.05, 1.2);
}
#endif

#if CAMO_ID == 95
#define PIECES 0
// ------------------------------------------------------------------ 95 Pain d'épices (rare) : biscuit doré décoré à la poche : festons, bonshommes, sapins, coeurs rouges, perles de
// sucre ; canon, poignée et petites pièces en chocolat noir
vec3 camo(vec3 p) {
    if (PART < 0.55 || PART > 0.955 && PART < 0.9925) return laque(hexc(0x2b150a), 0.12, 1.0);
    NO_SHADE = 0.30;
    vec2 u = deplie(p);
    const float S = 0.19;
    vec2 uv = vec2(u.x * (1.0 / S) + 0.62, (u.y + 0.036) * (1.0 / S));
    uv.x += floor(uv.y) * 0.42;
    vec2 f = fract(uv);
    // cordon de sucre bombé : éclairé d'en haut (distance au bord ici et un peu plus haut)
    float d = motif(14, f, S), dh = motif(14, fract(uv + vec2(0.0, 0.016)), S);
    float g = net(d), jour = clamp((d - dh) * 420.0, -1.0, 1.0);
    // biscuit : cuisson inégale, bords plus grillés, petites bulles, ombre du sucre
    vec3 a = nua(p * 12.0), b = nua(p * 70.0);
    vec3 bis = ramp4(sat(a.x * 0.8 + 0.30 * b.x - 0.02 - 0.28 * arete(0.0060)), hexc(0x5a290d), hexc(0x93511e), hexc(0xb8722f), hexc(0xd29348));
    bis *= (0.82 + 0.34 * b.y) * (1.0 - 0.45 * sat(1.0 + d * 200.0));
    // sucre : blanc ; coeurs rouges, sapins verts, perles rouges et vertes du feston
    vec3 sucre = hexc(0xe9e2d6);
    sucre = f.y < 0.285 && abs(fract(f.x * 2.0) - 0.5) < 0.27 ? hexc(0xc01526) : sucre;
    sucre = f.y > 0.405 && f.y < 0.80 && abs(f.x - 0.70) < 0.18 ? hexc(0x1f8a44) : sucre;
    sucre = abs(f.y - 0.940) < 0.025 && abs(fract(f.x * 4.0) - 0.5) < 0.12 ? (f.x < 0.25 || abs(f.x - 0.625) < 0.125 ? hexc(0xc01526) : hexc(0x1f8a44)) : sucre;
    vec3 r = bombe(5.0);
    float l = 0.60 + 0.42 * min(lum3(decor(r, 0.95)), 1.1);
    return (mix(bis, sucre * (0.80 + 0.26 * jour), g) * l + g * sat(jour * 2.0 - 1.1) * 0.12) * mix(1.0, RELIEF, 0.45);
}
#endif

#if CAMO_ID == 96
#define PIECES 3
// ------------------------------------------------------------------ 96 Boule de Noël (légendaire, animé) : verre rouge soufflé qui reflète le décor ; une frise d'or peinte à la main
// court d'un bout à l'autre : étoiles de glace entre deux filets ; un éclat glisse sur l'or
vec3 camo(vec3 p) {
    NO_SHADE = 0.55;
    vec2 u = deplie(p);
    float bas = step(u.y, -0.022);                          // le chargeur porte la même frise, plus bas et décalée
    float y = u.y - 0.073 + bas * 0.19, x = u.x + 0.105 - bas * 0.105;
    const float L = 0.115, S = 0.092;
    vec2 q = vec2(x - floor(x / L + 0.5) * L, y);
    float d = dessinPx(3, 11, q * (1.0 / S) + 0.5, PX * 0.707 / S) * 0.09375 * S;
    // losanges entre les étoiles, filets de la frise
    d = max(d, 0.0085 - (L * 0.5 - abs(q.x)) * 1.1 - abs(y) * 0.62);
    d = max(d, max(0.0020 - abs(abs(y) - 0.0560), 0.0009 - abs(abs(y) - 0.0615)));
    float a = net(d);
    vec3 r = bombe(10.0);
    r += (nua(p * 1.6 + vec3(3.7, 1.9, 0.0)) - 0.5) * 0.22;
    r *= inversesqrt(dot(r, r));
    float Lu = lum3(decor(r, 0.04)) * 0.85 + lum3(decor(r, 0.45)) * 0.18 + 0.12 * LARGE * fresnel(NDV) + 0.15 * arete(0.0040);
    Lu *= Lu;
    vec3 col = ramp5(Lu / (Lu + 1.35), hexc(0x1c0007), hexc(0x74020e), hexc(0xb80819), hexc(0xd81c30), hexc(0xffb8b8));
    col *= 1.0 - 0.35 * sat(1.0 + d * 260.0) * (1.0 - a);
    vec3 orr = orFin(decor(r, 0.16) + 0.10 + 0.25 * sat(d * 500.0));
    float w = fract(CamoTime * 0.11 - u.x * 0.8 - y * 0.5), ec = sat(1.0 - abs(w - 0.5) * 16.0);
    EM = hexc(0xffd890) * a * ec * ec * 0.55;
    return mix(col, orr, a) * mix(1.0, RELIEF, 0.6);
}
#endif

#if CAMO_ID == 98
// ------------------------------------------------------------------ 98 Pull de Noël (épique) : vrai tricot jacquard : rennes, sapins et coeurs en laine blanche sur rouge, frises
// sur vert ; mailles en V bombées, laine duveteuse
vec3 camo(vec3 p) {
    vec2 g = (deplie(p) + vec2(0.186, 0.036)) * vec2(1.0 / 0.0068, 1.0 / 0.0058);
    vec2 ij = floor(g), a = g - ij;
    float blanc = step(0.0, lireCase(3, 15, fract((ij + 0.5) * (1.0 / 32.0)), 0.004));
    float j = 31.0 - mod(ij.y, 32.0);                               // rang depuis le haut du dessin
    bool frise = j < 4.5 || j > 17.5 && j < 21.5;
    // maille en V : deux brins en biais, symétriques, qui se rejoignent en bas
    float x = abs(a.x - 0.5);
    float u = (x * 0.926 - a.y * 0.377 + 0.03) * (1.0 / 0.30);
    float brin = sqrt(sat(1.0 - u * u)), pr = sat(1.9 - PX * 800.0);
    float tors = 0.5 + 0.5 * sin((a.y * 3.2 + x * 2.2) * TAU);
    float h = mix(0.74, brin * (0.82 + 0.18 * tors), pr);
    vec3 laine = blanc > 0.5 ? hexc(0xe6dfd2) : frise ? hexc(0x0f4a2a) : hexc(0x9e0d22);
    float duvet = nua(p * 210.0).x - 0.5;
    float l = 0.52 + 0.50 * min(lum3(decor(bombe(5.0), 0.95)), 1.15) - 0.16 * u * pr;
    float f = 1.0 - NDV;
    NO_SHADE = 0.25;
    return (laine * (0.36 + 0.68 * h) * (1.0 + 0.40 * duvet * pr) * l + laine * 0.22 * f * f) * mix(1.0, RELIEF, 0.25);
}
#endif

#if CAMO_ID == 99
// ------------------------------------------------------------------ 99 Givre vivant (légendaire, deux skins en un) : glace bleue profonde ; au repos, un givre blanc et fin tient aux
// arêtes et de grandes fougères de givre ont poussé à moitié ; une inspection les fait grandir jusqu'à tout couvrir (2,5 s,
// front qui luit), la suivante les fait reculer. État (0 dégivrée .. 1 givrée) et sens (+1 gèle, -1 fond) : donnés par le mod à
// chaque inspection ; dans l'aperçu (APERCU_GIVRE), une scène de 12 s
void givreEtat(float t, out float etat, out float sens) {
#ifdef APERCU_GIVRE
    float s = mod(t, 12.0);
    sens = s < 7.5 ? 1.0 : -1.0;
    etat = s < 1.5 ? 0.0 : s < 4.0 ? (s - 1.5) / 2.5 : s < 7.5 ? 1.0 : s < 10.0 ? 1.0 - (s - 7.5) / 2.5 : 0.0;
#else
    etat = clamp(CamoEtat.x, 0.0, 1.0);
    sens = CamoEtat.y < 0.0 ? -1.0 : 1.0;
#endif
}

vec3 camo(vec3 p) {
    float etat, sens;
    givreEtat(CamoTime, etat, sens);
    NO_SHADE = 0.40;
    vec2 u = deplie(p);
    vec3 a = nua(p * vec3(9.0, 13.0, 13.0) + 3.0), b = nua(p * 52.0);
    // une fougère toutes les 0,25 : racine devant, elle pousse vers la crosse ; sur le chargeur elle monte du talon ; w1, w2 : le long de la tige, en travers
    const float S = 0.250;
    float x = -0.262 - u.x;
    vec2 w1 = vec2(x - floor(x * (1.0 / 0.25)) * 0.25, u.y + 0.028), w2 = vec2(u.y + 0.150, u.x + 0.118);
    bool bas = u.y < -0.020;
    float d = lireCase(3, 6, (bas ? w2 : w1) * (1.0 / S), PX * 0.707 / S) * 0.09375 * S;
    // front du gel : à moitié poussées au repos, puis plus loin que leur pointe
    vec2 c1 = vec2(w1.x, w1.y - 0.112), c2 = vec2(w2.x, w2.y - 0.112);
    float l1 = dot(c1, c1), l2 = dot(c2, c2), flou = 0.030 * (a.x - 0.5);
    float front = 0.128 + etat * 0.215 - sqrt(bas ? l2 : l1) - flou;
    float cristal = net(min(d, front * 0.35)), brume = sat(1.0 + d * 95.0) * sat(front * 22.0);
    // voile : tout blanchit autour des racines, puis partout, quand l'arme gèle
    c1.x = 0.25 - c1.x;
    float ve = etat * 0.270 - 0.020 - sqrt(min(min(l1, l2), dot(c1, c1))) - flou + 0.030 * (b.x - 0.5), voile = sat(ve * 45.0);
    vec3 r = bombe(9.0), eA = decor(r, 0.06);
    float ar = arete(0.0105), f = LARGE * fresnel(NDV);
    // glace : bleu profond, veines claires prises dedans, reflet net
    float L = lum3(eA);
    L = L * (0.25 + 0.55 * L) + 0.25 * f;
    vec3 glace = ramp4(L / (L + 0.90) + 0.16 * (a.y - 0.5), hexc(0x020a1c), hexc(0x0a2c64), hexc(0x2f74bc), hexc(0xd8ecfc));
    glace += hexc(0x2c78c8) * crete(a.z, 0.035) * 0.22;
    // givre : fin aux arêtes, en brume autour des fougères, laiteux et bleuté sous le voile
    float bordure = sat((ar * (0.35 + 1.25 * b.y) - 0.34) * 2.2);
    float dense = max(voile * sat(0.10 + 1.00 * (a.y - 0.36) + 0.35 * (b.y - 0.3) + 0.5 * ar), max(bordure * 0.85, brume * (0.30 + 0.35 * b.x)));
    float l = 0.60 + 0.42 * min(lum3(decor(r, 0.85)), 1.1);
    vec3 col = mix(glace, mix(hexc(0x4488cc), hexc(0xdcebf8), dense) * l, max(voile * 0.78, sat(dense * 1.1)));
    col = mix(col * (1.0 - 0.22 * voile * sat(1.0 + d * 240.0)), vec3(0.94, 0.98, 1.0) * l, cristal);
    float bo = sat(1.0 - abs(ve) * 60.0) * step(0.001, etat) * step(etat, 0.999);
    EM = hexc(0x8fdcff) * (bo * 0.55 + cristal * 0.07) + hexc(0xd8f0ff) * sat(b.z * 9.0 - 6.6) * max(voile, brume) * 0.30;
    return col * mix(1.0, RELIEF, 0.6);
}
#endif

// ================================================================== couteaux
// Repère : x le long de la lame (-0.5 garde .. 0.5 pointe), y en travers, z épaisseur ; 1 = longueur de la lame. PART = rôle de
// la pièce (KnifeType) : 1 lame, 0.82 corde, 0.75 manche, 0.68 manche orné, 0.56 noir mat, 0.5 garde et pommeau (finition de
// la lame), 0.42 métal noir poli, 0.31 insert, 0.25 manche en métal noir
#if (CAMO_ID >= 55 && CAMO_ID <= 66) || (CAMO_ID >= 100 && CAMO_ID <= 129)
#define COUTEAU
vec3 NL = vec3(0.0, 0.0, 1.0);        // normale de la lame, un peu creusée (émouture) : les reflets y glissent
vec3 RL = vec3(0.0, 1.0, 0.0);        // reflet du regard sur elle (repère du monde)
// matière du point : teinte du reflet (0 acier blanc .. 1 anodisé), brillance, rugosité
float TEINTE = 0.8, BRILLE = 0.8, RUGO = 0.12;

void preparerLame(vec3 p) {
    repereAxes();
    NL = normalize(VN + TU * (p.x * 0.75) + TV * (p.y * 4.2));
    RL = refl(NL);
}

float longueur(vec3 p) {
    return sat(p.x + 0.5);
}

// métal poli sous la finition : corps teinté éclairé par le décor, reflet net par-dessus, bords plus clairs
vec3 polir(vec3 base) {
    vec3 e = decor(RL, RUGO) * 0.62 + decor(RL, RUGO + 0.40) * 0.40;
    float f = fresnel(regard(NL)) * LARGE;
    return base * (0.40 + 0.40 * min(lum3(e), 1.25)) + ton(min(e, vec3(2.2))) * mix(vec3(1.0), clamp(base * 1.7, 0.0, 1.35), TEINTE) * (BRILLE * (0.30 + 0.45 * f));
}

// brossage dans le sens de la lame (0..1)
float brosse(vec3 p) {
    return nua(vec2(p.x * 5.0, (p.y + p.z * 0.6) * 130.0)).x;
}

// poussière de métal dans le vernis : chaque grain a son angle
float poussiere(vec3 p) {
    vec3 g = cel(p * 170.0);
    return step(0.88, fract(g.z * 9.0 + dot(RL, vec3(3.1, 2.3, 2.7)))) * sat(1.0 - g.y * 2.4) * pres(0.008);
}

// manche en caoutchouc : grain pointillé mat
vec3 caoutchouc(vec3 p) {
    vec2 id, g = reseau(repereAxes() * 105.0, id);
    float d = pres(0.012), r2 = dot(g, g) * 5.5;
    vec3 n = normalize(VN + (TU * g.x + TV * g.y) * (r2 < 1.0 ? 1.3 : 0.0) * d);
    vec3 e = decor(refl(n), 0.62);
    return mix(hexc(0x0b0b0d), hexc(0x2a2c32), mix(0.62, sat(1.35 - r2), d)) * (0.70 + 0.6 * lum3(e)) + e * 0.03;
}

// manche enroulé : bandes de cuir en biais, bombées, filet d'accent au creux ; lueur : le filet luit
vec3 enroule(vec3 p, vec3 sombre, vec3 clair, vec3 accent, float lueur) {
    vec2 q = repereAxes();
    float b = fract(p.x * 27.0 + (p.y + p.z * 0.5) * 38.0), x = b - 0.5;
    float d = pres(0.022), creux = sat(1.0 - min(b, 1.0 - b) * 9.0);
    vec3 n = normalize(VN + (TU * 0.6 + TV * 0.8) * x * 1.5 * d);
    vec3 e = decor(refl(n), 0.50);
    vec3 col = mix(sombre, clair, 0.06 + 0.62 * sat(1.0 - x * x * 4.0) + 0.55 * (nua(p * vec3(60.0, 90.0, 90.0)).x - 0.5));
    col = col * (0.55 + 0.62 * lum3(e)) + e * 0.040;
    EM = accent * creux * 0.35 * lueur * (0.8 + 0.2 * sin(CamoTime * 2.0 + p.x * 20.0)) * d;
    return mix(col, accent * (0.5 + 0.5 * lum3(e)), creux * 0.55 * d);
}

// corde tressée enroulée en spires serrées, teinte de la finition (Skeleton)
vec3 corde(vec3 p, vec3 teinte) {
    repereAxes();
    float m = max(max(teinte.r, teinte.g), teinte.b);
    vec3 c = teinte / max(m, 0.05) * mix(0.30, 0.55, sat(m * 1.6));
    float t = p.x * 62.0, k = floor(t), f = t - k - 0.5, d = pres(0.012);
    float tr = fract(p.x * 248.0 + (p.y + p.z) * 210.0 * (mod(k, 2.0) * 2.0 - 1.0));
    vec3 n = normalize(VN + TU * f * 1.7 * d);
    vec3 e = decor(refl(n), 0.75);
    float brin = 0.76 + 0.24 * sat(1.4 - abs(tr - 0.5) * 3.2);
    return c * mix(0.8, brin * sat(1.25 - f * f * 4.0), d) * (0.45 + 0.75 * lum3(e));
}

#endif

// ------------------------------------------------------------------ 55 à 58 Doppler (Ruby, Sapphire, Black Pearl) et Gamma Doppler Emerald ; 113 Saphir givré
#if (CAMO_ID >= 55 && CAMO_ID <= 58) || CAMO_ID == 113
vec3 lameGemme(vec3 p) {
    preparerLame(p);
    vec3 pf = (TU * 0.0 + vec3(dot(OEIL, TU), dot(OEIL, TV), 0.0)) * 0.30;
    vec3 q = p * vec3(3.6, 9.0, 9.0);
#if CAMO_ID == 55
    return gemme(q + vec3(41.2, 7.7, 0.0), pf, NL, hexc(0x2e0008), hexc(0xb4000f), hexc(0xff1433), hexc(0xffa2ac), 0.13);
#elif CAMO_ID == 56
    return gemme(q + vec3(3.3, 29.1, 0.0), pf, NL, hexc(0x000a38), hexc(0x0030c4), hexc(0x1e6cff), hexc(0xaed0ff), 0.13);
#elif CAMO_ID == 57
    return gemme(q + vec3(61.5, 11.3, 0.0), pf, NL, hexc(0x05020c), hexc(0x201048), hexc(0x6242c8), hexc(0xc0b0ff), 0.09);
#elif CAMO_ID == 113
    return gemme(q + vec3(12.7, 3.3, 0.0), pf, NL, hexc(0x041040), hexc(0x1850c4), hexc(0x5cc0ff), hexc(0xeef9ff), 0.11);
#else
    return gemme(q + vec3(13.7, 2.1, 0.0), pf, NL, hexc(0x00280e), hexc(0x00963a), hexc(0x14e868), hexc(0xb6ffcc), 0.13);
#endif
}
#endif

#if CAMO_ID >= 55 && CAMO_ID <= 58
const vec3 INSERT = CAMO_ID == 55 ? vec3(0.40, 0.055, 0.10) : CAMO_ID == 56 ? vec3(0.063, 0.19, 0.47) : CAMO_ID == 57 ? vec3(0.18, 0.11, 0.35) : vec3(0.08, 0.37, 0.26);
vec3 lame(vec3 p) {
    return lameGemme(p);
}
vec3 manche(vec3 p) {
    return caoutchouc(p);
}
#endif

#if CAMO_ID >= 59 && CAMO_ID <= 66
// ------------------------------------------------------------------ finitions CS classiques, sur métal poli
#if CAMO_ID == 59
const vec3 INSERT = vec3(0.42, 0.20, 0.76);
#elif CAMO_ID == 60
const vec3 INSERT = vec3(0.61, 0.063, 0.125);
#elif CAMO_ID == 61
const vec3 INSERT = vec3(0.70, 0.37, 0.05);
#elif CAMO_ID == 62
const vec3 INSERT = vec3(0.36, 0.03, 0.07);
#elif CAMO_ID == 63
const vec3 INSERT = vec3(0.56, 0.063, 0.095);
#elif CAMO_ID == 64
const vec3 INSERT = vec3(0.10, 0.27, 0.66);
#elif CAMO_ID == 65
const vec3 INSERT = vec3(0.48, 0.35, 0.13);
#else
const vec3 INSERT = vec3(0.48, 0.055, 0.07);
#endif

vec3 manche(vec3 p) {
    return caoutchouc(p);
}

vec3 lame(vec3 p) {
    preparerLame(p);
    float l = longueur(p);
    vec3 base;
#if CAMO_ID == 59
    // 59 Fade : de la garde à la pointe, bleu violet, magenta, rose, orange, jaune ; peinture transparente sur chrome
    vec3 n = nuad(p * vec3(4.0, 14.0, 14.0));
    float f = l + 0.10 * (n.x - 0.5) + p.y * 0.5;
    base = ramp6(sat(f * 1.04 - 0.02), hexc(0x2f4ae0), hexc(0x7a34e0), hexc(0xd032c0), hexc(0xff4a86), hexc(0xff9a3c), hexc(0xffdc48));
    base = base * 1.12 + poussiere(p) * base * 0.6;
    TEINTE = 1.0;
    BRILLE = 1.0;
    RUGO = 0.08;
#elif CAMO_ID == 60
    // 60 Marble Fade : volutes de marbre rouge, bleu et jaune, pointe dorée, fines veines sombres
    vec3 q = p * vec3(3.2, 7.0, 7.0);
    vec3 w = nuad(q) - 0.5, a = nuad(q * 0.7 + 1.5 * w + 3.0), b = nua(q * 2.6 + 1.6 * w);
    float m = a.x * 2.3 + l * 1.1 + 0.10 * (b.x - 0.5), k = fract(m) * 3.0;
    vec3 rouge = hexc(0xe8182e), bleu = hexc(0x1a50f4), jaune = hexc(0xffd12a);
    base = k < 1.0 ? mix(bleu, rouge, smoothstep(0.62, 1.0, k)) : k < 2.0 ? mix(rouge, jaune, smoothstep(1.58, 2.0, k)) : mix(jaune, bleu, smoothstep(2.66, 3.0, k));
    base = mix(base, jaune, sat(l * 3.6 - 2.7) * 0.75);
    base *= 1.12 - 0.45 * crete(b.y, 0.05);
    base += poussiere(p) * base * 0.6;
    TEINTE = 1.0;
    BRILLE = 1.0;
    RUGO = 0.08;
#elif CAMO_ID == 61
    // 61 Tiger Tooth : or orangé poli, rayures de tigre brunes effilées, en travers de la lame
    vec3 n = nuad(p * vec3(2.4, 6.0, 6.0));
    float s = p.x * 11.0 + (n.x - 0.5) * 1.5 + p.y * 4.0 + 0.22 * sin(p.y * 42.0 + n.y * 6.0), k = floor(s), d = abs(s - k - 0.5);
    float h = h1(vec2(k, 5.0));
    // chaque rayure part d'un bord et s'effile vers l'autre
    float bt = sat(0.72 + (h < 0.5 ? 1.0 : -1.0) * p.y * 5.0);
    float w = 0.34 * bt * (0.65 + 0.6 * h);
    float raie = sat((w - d) / max(fwidth(s) * 1.2, 0.02) + 0.5);
    base = mix(mix(hexc(0xffb92e), hexc(0xffe48c), 0.45 * brosse(p) + 0.3 * n.z), hexc(0xb04a04), raie * 0.92);
    TEINTE = 1.0;
    BRILLE = 1.05;
    RUGO = 0.10;
#elif CAMO_ID == 62
    // 62 Crimson Web : laque rouge sang, toile d'araignée noire tendue (rayons et anneaux polygonaux creusés)
    vec2 c = vec2(p.x - 0.05, (p.y + p.z * 0.4) * 2.2);
    float r = length(c) + 1e-4, a = atan(c.y, c.x) * (11.0 / TAU);
    float da = (fract(a) - 0.5) * (TAU / 11.0);
    float px = PX * 1.6;
    float y = r * sin(da), x = r * cos(da);
    // anneaux tirés vers le centre entre deux rayons
    float an = x * (1.0 - 0.09 * cos(da * 11.0)) * 9.5;
    float toile = max(trait(TAU / 22.0 * r - abs(y), 0.0052, px), trait((abs(fract(an) - 0.5) - 0.5) / 9.5, 0.0046, px));
    vec3 n = nua(p * vec3(7.0, 20.0, 20.0));
    base = mix(hexc(0x6a040c), hexc(0xb4101e), n.x) * (0.86 + 0.28 * brosse(p));
    base = mix(base, hexc(0x050304), toile * 0.96);
    TEINTE = 0.55;
    BRILLE = 0.70 * (1.0 - 0.85 * toile);
    RUGO = 0.10;
#elif CAMO_ID == 63
    // 63 Slaughter : rouge anodisé, marbrures rose pâle cernées de rouge sombre, comme découpées
    vec3 w = nuad(p * vec3(5.0, 13.0, 13.0)) - 0.5, n = nuad(p * vec3(7.5, 19.0, 19.0) + 1.6 * w + 3.0);
    float v = n.x + 0.10 * (n.y - 0.5), fv = max(fwidth(v), 0.004);
    float tache = sat((v - 0.620) / fv + 0.5), cerne = sat((v - 0.565) / 0.05) * (1.0 - tache);
    base = mix(hexc(0xd4141f), hexc(0xf8d2d4), tache);
    base = mix(base, hexc(0x5c050c), cerne * 0.85) * (0.88 + 0.24 * brosse(p));
    TEINTE = 0.85;
    BRILLE = 0.95;
    RUGO = 0.10;
#elif CAMO_ID == 64
    // 64 Case Hardened « Blue Gem » : trempe bleue dominante, violet, touches d'or et d'acier
    vec3 w = nuad(p * vec3(4.0, 11.0, 11.0) + 7.0) - 0.5, n = nua(p * vec3(5.0, 13.0, 13.0) + 1.8 * w + 2.0), m = nua(p * vec3(12.0, 30.0, 30.0) + 5.0);
    float v = n.x + 0.18 * (m.x - 0.5);
    base = mix(hexc(0x0b34b4), hexc(0x4a92ff), sat(v * 1.9 - 0.45));
    base = mix(base, hexc(0x7a3cc8), sat(v * 5.0 - 3.1) * 0.85);
    base = mix(base, hexc(0xe8b850), sat((n.y + 0.14 * (m.y - 0.5)) * 9.0 - 6.2));
    base = mix(base, hexc(0xaab4be), sat((n.z + 0.14 * (m.z - 0.5)) * 9.0 - 6.6) * 0.8);
    base *= 0.92 + 0.26 * brosse(p);
    TEINTE = 0.9;
    BRILLE = 0.95;
    RUGO = 0.12;
#elif CAMO_ID == 65
    // 65 Lore : or poli gravé d'entrelacs, creux bruns
    vec2 u = vec2(p.x * 15.0, (p.y + 0.4 * p.z) * 30.0);
    vec2 a = u + 1.5 * sin(u.yx * vec2(0.9, 1.1) + vec2(0.7, 2.1));
    float e1 = abs(sin(a.x + 0.7 * sin(a.y))), e2 = abs(sin(a.y + 0.7 * sin(a.x * 1.3)));
    float g = min(e1, e2), fg = max(fwidth(g), 0.04);
    float grav = 1.0 - sat((g - 0.16) / fg + 0.5), pente = sat(1.0 - abs(g - 0.24) * 7.0);
    base = mix(hexc(0xf3bd48) * (0.86 + 0.28 * brosse(p)), hexc(0x4a2a0c), grav * 0.92);
    base += hexc(0xfff2c0) * pente * 0.22;
    TEINTE = 1.0;
    BRILLE = 1.05 - 0.7 * grav;
    RUGO = 0.12;
#else
    // 66 Autotronic : rouge anodisé, panneaux de carbone noir, joints gravés, rivets d'acier
    vec2 g = vec2(p.x * 6.0 + p.y * 3.0, (p.y + 0.5 * p.z) * 14.0), c = floor(g), f = g - c;
    float noir = step(0.62, h1(c + 11.0));
    vec2 b = min(f, 1.0 - f) / vec2(6.0, 14.0);
    float px = PX * 0.8, joint = trait(min(b.x, b.y), 0.0042, px);
    vec2 o = (f - vec2(0.14, 0.24)) / vec2(6.0, 14.0);
    float rivet = sat((0.0065 - length(o)) / px + 0.5);
    float serge = 0.65 + 0.35 * step(0.5, fract((floor(p.x * 90.0) + floor(p.y * 90.0)) * 0.5));
    base = mix(hexc(0xd4121c) * (0.84 + 0.32 * brosse(p)), hexc(0x17181b) * serge, noir);
    base = mix(base, hexc(0x060608), joint);
    base = mix(base, hexc(0xc4cad2), rivet);
    TEINTE = 0.85 * (1.0 - rivet);
    BRILLE = 1.0 - 0.6 * noir - 0.5 * joint;
    RUGO = 0.10 + 0.15 * noir;
#endif
    return polir(base);
}
#endif

#if CAMO_ID == 101 || CAMO_ID == 105 || CAMO_ID == 107 || CAMO_ID == 109
// ------------------------------------------------------------------ finitions exclusives (une par couteau)
#if CAMO_ID == 101
const vec3 INSERT = vec3(0.24, 0.42, 0.53);
vec3 manche(vec3 p) {
    return enroule(p, hexc(0x0e0714), hexc(0x3a1c5c), hexc(0x8a4dff), 0.0);
}
#elif CAMO_ID == 105
const vec3 INSERT = vec3(0.24, 0.42, 0.53);
vec3 manche(vec3 p) {
    return enroule(p, hexc(0x3e6f8e), hexc(0xd8eef8), hexc(0xffffff), 0.0);
}
#elif CAMO_ID == 107
const vec3 INSERT = vec3(0.54, 0.37, 0.11);
vec3 manche(vec3 p) {
    return enroule(p, hexc(0x2a1a06), hexc(0x8a5e1c), hexc(0xf2c040), 0.0);
}
#else
const vec3 INSERT = vec3(0.48, 0.10, 0.05);
vec3 manche(vec3 p) {
    return enroule(p, hexc(0x2a0604), hexc(0x7a1a0c), hexc(0xffb03a), 0.5);
}
#endif

vec3 lame(vec3 p) {
    float t = CamoTime, l = longueur(p);
    preparerLame(p);
    vec3 base;
#if CAMO_ID == 101
    // 101 Ultraviolet : violet profond presque noir, usure satinée plus claire sur les reliefs
    vec3 a = nua(p * vec3(8.0, 24.0, 24.0)), b = nua(p * vec3(30.0, 80.0, 80.0));
    base = mix(hexc(0x140920), hexc(0x4a1c80), sat(a.x * 1.7 - 0.45));
    base += hexc(0x9a5cff) * 0.45 * sat(a.y * 4.0 - 2.5) * (0.5 + b.x);
    TEINTE = 0.9;
    BRILLE = 0.75;
    RUGO = 0.22;
#elif CAMO_ID == 105
    // 105 Frostbite : glace bleutée à facettes, givre ramifié, éclats
    vec3 q = p * vec3(14.0, 32.0, 32.0);
    vec3 c = cel(q), h = celh(q, 9.0), a = nua(p * vec3(12.0, 34.0, 34.0));
    NL = normalize(NL + (TU * (h.x - 0.5) + TV * (h.y - 0.5)) * 0.65);
    RL = refl(NL);
    float givre = crete(a.x, 0.13), ar = trait(c.x, 0.020, PX * 20.0);
    givre = max(givre * givre, sat(a.y * 3.0 - 1.9));
    base = mix(hexc(0x4c9ae0), hexc(0xd8f0ff), h.z * 0.55 + l * 0.25);
    base = mix(base, vec3(1.0), sat(givre * 0.75 + ar * 0.6));
    EM = vec3(0.6, 0.85, 1.0) * poussiere(p) * 0.6 + hexc(0x2a80d8) * 0.05;
    TEINTE = 0.75;
    BRILLE = 1.0;
    RUGO = 0.06 + 0.3 * givre;
#elif CAMO_ID == 107
    // 107 Dragon Gold : écailles d'or en relief, bords sombres, reflet qui balaie la lame
    vec2 u = vec2(p.x * 21.0, (p.y + 0.5 * p.z) * 30.0);
    u.y += 0.5 * mod(floor(u.x), 2.0);
    vec2 f = fract(u) - 0.5;
    float d = abs(f.y) + max(-f.x, 0.0) * 0.8, bo = sat((d - 0.36) * 9.0);
    float dt = pres(0.03);
    NL = normalize(NL + (TU * (f.x + 0.3) + TV * f.y * 1.8) * 0.55 * dt);
    RL = refl(NL);
    base = mix(hexc(0xf8c244), hexc(0x5a3408), bo * dt) * (0.85 + 0.3 * h1(floor(u)));
    float bal = sat(1.0 - abs(p.x - (fract(t * 0.15) * 1.8 - 0.9)) * 9.0);
    base += hexc(0xfff2b0) * bal * bal * 0.45;
    TEINTE = 1.0;
    BRILLE = 1.1;
    RUGO = 0.12;
#else
    // 109 Phoenix : du rouge sombre à l'or, langues de feu qui montent vers la pointe
    vec3 w = nuad(vec3(p.x * 5.0 - t * 0.55, p.y * 9.0, p.z * 9.0)) - 0.5, n = nua(vec3(p.x * 7.0 - t * 0.95, p.y * 13.0, p.z * 13.0) + 1.3 * w);
    float f = sat((n.x - 0.5) * 1.6 + 0.34 + l * 0.42);
    vec3 fc = feu(sat(f * 0.95));
    base = mix(hexc(0x4a0705), fc, sat(f * 2.0 - 0.45));
    EM = fc * sat(f * 2.2 - 0.9) * 0.42;
    TEINTE = 1.0;
    BRILLE = 0.75;
    RUGO = 0.16;
#endif
    return polir(base);
}
#endif

#if CAMO_ID >= 112 && CAMO_ID <= 116
// ------------------------------------------------------------------ finitions de Noël : Sucre d'orge, Saphir givré, Guirlande, Or givré, Glace sculptée
#if CAMO_ID == 112
const vec3 INSERT = vec3(0.69, 0.063, 0.165);
vec3 manche(vec3 p) {
    return caoutchouc(p);
}
vec3 lame(vec3 p) {
    // bandes en biais (une large rouge entre deux filets, un filet menthe) sur sucre blanc, verni comme un bonbon
    preparerLame(p);
    float s = (p.x + p.y * 1.7) / 0.16 - CamoTime * 0.04, f = fract(s), fw = max(fwidth(s), 1e-4);
    vec4 a = vec4(0.10, 0.19, 0.505, 0.74), b = vec4(0.135, 0.45, 0.54, 0.775);
    vec4 m = clamp((f - a) / fw + 0.5, 0.0, 1.0) * clamp((b - f) / fw + 0.5, 0.0, 1.0);
    vec3 base = mix(hexc(0xfbf5ea), hexc(0x12a85a), m.w);
    base = mix(base, hexc(0xde142f), sat(m.x + m.y + m.z));
    vec3 e = decor(RL, 0.30), v = decor(RL, 0.03);
    return base * (0.66 + 0.34 * lum3(e)) + ton(v) * (0.10 + 0.55 * LARGE * fresnel(regard(NL)));
}
#elif CAMO_ID == 113
const vec3 INSERT = vec3(0.063, 0.19, 0.54);
vec3 manche(vec3 p) {
    return enroule(p, hexc(0x050c24), hexc(0x1c3a7a), hexc(0x8ad8ff), 0.6);
}
vec3 lame(vec3 p) {
    // gemme bleu glace ; flocons de cristal pris dans la masse, un peu sous la surface
    vec3 c = lameGemme(p);
    vec2 g = (p.xy + vec2(dot(OEIL, TU), dot(OEIL, TV)) * 0.025) / 0.13, k = floor(g);
    vec3 h = h3(k + 61.0);
    float R = 0.32 + 0.12 * h.z;
    vec2 q = (g - k - R - (1.0 - 2.0 * R) * h.xy) / R;
    float d = h.z > 0.25 && dot(q, q) < 1.15 ? flocon(q, h) * R * 0.13 : 1.0;
    float fl = trait(d, 0.0016, PX * 0.8);
    EM += vec3(0.7, 0.88, 1.0) * fl * (0.22 + 0.14 * sin(CamoTime * 2.0 + p.x * 40.0));
    return mix(c, vec3(0.86, 0.95, 1.0), fl * 0.7);
}
#elif CAMO_ID == 114
const vec3 INSERT = vec3(0.047, 0.29, 0.14);
vec3 manche(vec3 p) {
    return enroule(p, hexc(0x03120a), hexc(0x0f3a1e), hexc(0xffc040), 1.0);
}
vec3 couleurAmpoule(float h) {
    return h < 0.2 ? hexc(0xff2626) : h < 0.4 ? hexc(0xffb01a) : h < 0.6 ? hexc(0x2cff70) : h < 0.8 ? hexc(0x3c80ff) : hexc(0xff48d0);
}
vec3 lame(vec3 p) {
    // guirlande enroulée autour de la lame d'acier sombre : fil vert en biais (biais inverse sur l'autre face), ampoules de verre
    // bombées de part et d'autre, allumées par vagues ; elles éclairent l'acier
    float t = CamoTime;
    preparerLame(p);
    // garde et pommeau : l'acier sombre seul
    float nu = PART < 0.9 ? 0.0 : 1.0;
    float face = normaleFace().z >= 0.0 ? 1.0 : -1.0;
    const float PF = 0.27, S = 0.6, SB = 0.135;
    vec2 q = p.xy, dW = vec2(face * 0.5145, 0.8575), aW = vec2(0.8575, -face * 0.5145);
    float u = (q.x - face * S * q.y) / PF + (face < 0.0 ? 0.5 : 0.0), k = floor(u + 0.5);
    float dl = (u - k) * PF * 0.8575;                              // écart au fil, en travers
    float lg = dot(q, dW), ph = h1(vec2(k, 9.0)) * SB;
    float j = floor((lg - ph) / SB + 0.5), al = lg - ph - j * SB;  // le long du fil, depuis l'attache
    float cote = mod(j + k, 2.0) < 1.0 ? 1.0 : -1.0;
    vec2 v = vec2(dl * cote - 0.043, al) / vec2(0.030, 0.021);     // ampoule : ellipse à côté du fil
    float r2 = dot(v, v), px = PX * 0.8;
    float amp = nu * sat((1.0 - r2) * 0.012 / px + 0.5), dou = step(abs(al), 0.0105) * step(0.0, dl * cote) * step(dl * cote, 0.022) * (1.0 - amp) * nu;
    float fil = nu * sat((0.009 - abs(dl)) / px + 0.5) * (1.0 - amp);
    float bh = h1(vec2(k * 7.0, j) + 5.3);
    vec3 c = couleurAmpoule(fract(0.1 + 0.2 * (j + 2.0 * k)));
    float vague = 0.5 + 0.5 * sin(TAU * (t / 2.2 - q.x * 1.6 - bh * 0.3));
    float on = (0.18 + 0.82 * sat(vague * 1.8 - 0.55)) * (0.88 + 0.12 * sin(t * 3.0 + bh * 40.0));
    float lueur = 1.0 / (1.0 + r2 * 0.16);
    // relief : fil rond, ampoule bombée
    vec2 s = mix(aW * dl / 0.009 * 0.9, (aW * cote * v.x + dW * v.y) * 0.9, amp) * max(fil, amp);
    vec3 n = normalize(NL + TU * s.x + TV * s.y), e = decor(refl(n), 0.12);
    vec3 acierS = mix(hexc(0x262b33), hexc(0x454b57), brosse(p));
    TEINTE = 0.0;
    BRILLE = 0.85;
    RUGO = 0.20;
    vec3 col = polir(acierS);
    col = mix(col, hexc(0x0e3a1c) * (0.5 + 0.7 * lum3(e)) + ton(e) * 0.14, fil);
    col = mix(col, rampeOr(e), dou);
    col = mix(col, c * (0.22 + 0.25 * lum3(e)) + ton(e) * 0.30, amp);
    EM = c * (on * nu) * (amp * (0.45 + 1.1 * sat(1.0 - r2)) + lueur * lueur * lueur * (1.0 - amp) * 0.75);
    return col;
}
#elif CAMO_ID == 116
const vec3 INSERT = vec3(0.165, 0.42, 0.69);
vec3 manche(vec3 p) {
    return enroule(p, hexc(0x060c1c), hexc(0x1a2c52), hexc(0x9fdcff), 0.6);
}
vec3 lame(vec3 p) {
    // lame taillée dans un bloc de glace claire : facettes nettes, arêtes vives, fêlures et bulles prises dans la masse, coeur bleu
    preparerLame(p);
    vec3 q = p * vec3(8.0, 17.0, 17.0);
    vec3 c = cel(q), h = celh(q, 4.0);
    NL = normalize(NL + (TU * (h.x - 0.5) + TV * (h.y - 0.5)) * 0.85);
    RL = refl(NL);
    vec3 pf = vec3(dot(OEIL, TU), dot(OEIL, TV), 0.0) * 0.05;
    vec3 m = nua((p + pf) * vec3(7.0, 15.0, 15.0)), b = nua((p + pf * 1.6) * vec3(20.0, 40.0, 40.0));
    vec3 e = decor(RL, 0.05);
    float L = lum3(e), ar = trait(c.x, 0.018, PX * 11.0);
    vec3 col = mix(hexc(0x0b3f8c), hexc(0x62c2ff), sat(m.x * 1.3 - 0.1 + 0.35 * (h.z - 0.5))) * (0.55 + 0.45 * L);
    col += ton(e) * (0.22 + 0.40 * h.y) * vec3(0.85, 0.95, 1.0);
    col += vec3(0.85, 0.95, 1.0) * (ar * (0.30 + 0.35 * L) + 0.35 * crete(b.x, 0.05) * m.y + 0.45 * sat(b.y * 7.0 - 5.2));
    float pointe = sat((longueur(p) + 0.22 * (b.z - 0.5)) * 4.4 - 3.2);
    col = mix(col, vec3(0.92, 0.97, 1.0) * (0.80 + 0.25 * L), pointe * 0.85);
    EM = hexc(0x2a90ff) * (0.12 + 0.05 * sin(CamoTime * 1.3 + p.x * 6.0)) * (1.0 - pointe) + vec3(0.9, 0.96, 1.0) * poussiere(p) * 0.6;
    return col;
}
#else
const vec3 INSERT = vec3(0.72, 0.54, 0.165);
vec3 manche(vec3 p) {
    return enroule(p, hexc(0x1a120a), hexc(0x5a4020), hexc(0xd8f0ff), 0.5);
}
vec3 lame(vec3 p) {
    // or poli miroir ; le givre part de la garde et gagne la lame en fougères blanches
    preparerLame(p);
    float l = longueur(p);
    vec3 a = nua(p * vec3(14.0, 34.0, 34.0)), b = nua(p * vec3(34.0, 80.0, 80.0) + 4.0);
    float front = sat(1.22 - l * 1.55 + 0.9 * (a.z - 0.5));
    float f1 = crete(a.x, 0.075), f2 = crete(b.y, 0.10);
    float givre = sat(max(f1 * 1.5, f2 * 1.1) * front + sat(1.0 - l * 4.0) * 0.55 + sat(front * 2.0 - 1.3) * 0.35);
    NL = normalize(NL + (TU * (b.x - 0.5) + TV * (b.z - 0.5)) * 0.7 * givre);
    RL = refl(NL);
    vec3 gold = rampeOr(decor(RL, 0.10) * (0.86 + 0.28 * brosse(p)) + 0.05);
    vec3 e = decor(RL, 0.55);
    vec3 col = mix(gold, mix(hexc(0xcfe2f6), vec3(1.0), b.x) * (0.70 + 0.35 * lum3(e)), givre * 0.92);
    EM = vec3(0.85, 0.93, 1.0) * poussiere(p) * givre * 1.1;
    return col;
}
#endif
#endif

#if CAMO_ID >= 120 && CAMO_ID <= 124
// ------------------------------------------------------------------ skins par paliers : style et couleurs du skin dessiné, choisis par sommet d'après CamoId
// (table écrite par outils/skins_couteaux.py) ; un programme par famille de styles
flat in ivec4 kCoul;          // quatre couleurs (0xRRVVBB)
flat in ivec4 kManche;        // manche enroulé : sombre, clair, accent (-1 : caoutchouc) ; insert
flat in vec4 kNombre;         // deux nombres du style, lueur du manche, graine du motif
flat in int kStyle;
#define C0 hexc(kCoul.x)
#define C1 hexc(kCoul.y)
#define C2 hexc(kCoul.z)
#define C3 hexc(kCoul.w)
#define INSERT hexc(kManche.w)

vec3 manche(vec3 p) {
    return kManche.x < 0 ? caoutchouc(p) : enroule(p, hexc(kManche.x), hexc(kManche.y), hexc(kManche.z), kNombre.z);
}

void matiere(float teinte, float brille, float rugo) {
    TEINTE = teinte;
    BRILLE = brille;
    RUGO = rugo;
}

vec3 lame(vec3 p) {
    float t = CamoTime, l = longueur(p), g = kNombre.w;
    preparerLame(p);
    vec3 base = vec3(0.5);
    // lectures communes aux styles de la famille (hors des branches)
#if CAMO_ID == 120
    // ---------------- dégradés et gemmes : 0 gemme Doppler, 1 anodisé en dégradé, 2 fondu, 3 revenu, 4 titane, 5 prisme, 6 bicolore
    vec3 q = p * vec3(4.0, 10.0, 10.0) + g;
    vec3 w = nuad(q) - 0.5, a = nuad(q * 1.1 + 1.6 * w + 3.0);
    float br = brosse(p);
    if (kStyle == 0) {
        vec3 pf = vec3(dot(OEIL, TU), dot(OEIL, TV), 0.0) * 0.30;
        return gemme(p * vec3(3.6, 9.0, 9.0) + g, pf, NL, C0, C1, C2, C3, kNombre.x) * 1.22;
    }
    if (kStyle == 1) {
        base = mix(C0, C1, smoothstep(0.18, 0.86, l + 0.12 * (a.x - 0.5) + p.y * 0.4)) * (1.02 + 0.22 * br);
        matiere(1.0, 1.0, 0.09);
    } else if (kStyle == 2) {
        float f = l + 0.14 * (a.x - 0.5) + p.y * 0.4;
        base = (f > 0.62 ? mix(C1, C2, smoothstep(0.62, 0.94, f)) : mix(C0, C1, smoothstep(0.10, 0.62, f))) * (1.08 + 0.20 * br);
        matiere(1.0, 1.0, 0.09);
    } else if (kStyle == 3) {
        base = ramp4(sat(l + 0.32 * (a.x - 0.5) + 0.7 * p.y), C0, C1, C2, C3) * (0.94 + 0.34 * br);
        matiere(0.95, 1.0, 0.12);
    } else if (kStyle == 4) {
        float f = fract(l * 1.3 + 0.8 * a.x + 1.8 * p.y);
        base = ramp6(f, hexc(0xc89a50), hexc(0x9a3cb8), hexc(0x2a5cf0), hexc(0x36d0e0), hexc(0xecc840), hexc(0xc89a50)) * (0.92 + 0.36 * br);
        matiere(1.0, 1.05, 0.10);
    } else if (kStyle == 5) {
        // vernis holographique : l'arc-en-ciel glisse avec l'angle, fin réseau de diffraction
        float h = p.x * 2.3 + p.y * 5.0 + RL.x * 0.35 + RL.y * 0.45 + 0.25 * a.x;
        base = mix(C0, iris(h) * 1.05, 0.62 + 0.16 * sin((p.x * 0.6 + p.y) * 520.0) * pres(0.02));
        EM = iris(h) * 0.04;
        matiere(1.0, 1.05, 0.07);
    } else {
        float d = p.x - 0.02 + p.y * 2.2, px = PX * 1.7;
        base = mix(C0, C1, sat(d / px + 0.5)) * (0.90 + 0.22 * br);
        float li = trait(d + 0.036, 0.0105, px);
        base = mix(base, C2, li);
        EM = C2 * li * 0.22;
        matiere(0.6, 0.9, 0.16);
    }
#elif CAMO_ID == 121
    // ---------------- peintures : 0 camouflage, 1 céramique, 2 nuit (éraflures), 3 tigre du Vietnam, 4 rayé, 5 pulvérisé, 6 usé au combat
    float px = kStyle == 0 && kNombre.y > 0.5 ? 1.0 : 0.0;
    vec3 q = p * vec3(1.0, 2.2, 2.2) * (kStyle == 0 ? kNombre.x : 6.0) + g;
    vec2 u = biais(q);
    vec3 a = px > 0.5 ? textureLod(Sampler4, (floor(u * 6.0) + 0.5) / 48.0, 1.0).rgb : kStyle == 3 ? textureLod(Sampler4, u * 0.060, 3.0).rgb : nua(u), b = nua(p * vec3(40.0, 90.0, 90.0));
    vec3 c = nua(u * 3.7 + 3.0);
    if (kStyle == 0) {
        vec3 v = px > 0.5 ? a : a + (c - 0.5) * 0.20, fv = px > 0.5 ? vec3(1e-4) : max(fwidth(v), vec3(1e-4));
        vec3 m = clamp((v - vec3(0.50, 0.57, 0.64)) / fv + 0.5, 0.0, 1.0);
        base = mix(mix(mix(C0, C1, m.x), C2, m.y), C3, m.z) * (0.88 + 0.24 * b.x);
        matiere(0.15, 0.55, 0.42);
    } else if (kStyle == 1) {
        base = C0 * (1.10 + 0.30 * (b.x - 0.5) + 0.20 * (a.x - 0.5));
        matiere(0.2, 0.55, 0.40);
    } else if (kStyle == 2) {
        vec3 d = nua(vec2(p.x * 7.0 + p.y * 30.0, p.y * 60.0 - p.x * 16.0));
        float er = crete(d.x, 0.030) * sat(a.y * 4.0 - 1.9);
        base = mix(C0 * (0.80 + 0.45 * b.x), C1, er);
        EM = C1 * er * 0.06;
        matiere(0.3, 0.55 + 0.5 * er, 0.36);
    } else if (kStyle == 3) {
        float s = p.x * 6.4 + (a.x - 0.5) * 2.6 + p.y * 5.0, s2 = p.x * 3.4 - (a.y - 0.5) * 2.2 - p.y * 3.4;
        float m1 = abs(fract(s2) - 0.5) * 2.0 + 0.16 * (c.x - 0.5), m2 = abs(fract(s) - 0.5) * 2.0 + 0.9 * (a.z - 0.5) + 0.14 * (c.y - 0.5);
        base = mix(C0, C1, sat((m1 - 0.50) / max(fwidth(m1), 0.01) + 0.5));
        base = mix(base, C2, sat((m2 - 0.62) / max(fwidth(m2), 0.01) + 0.5)) * (0.88 + 0.24 * b.x);
        matiere(0.12, 0.50, 0.44);
    } else if (kStyle == 4) {
        float s = (p.x + p.y * 1.9) * kNombre.x, f = fract(s), fs = max(fwidth(s), 1e-4);
        base = mix(C0, C1, sat((0.25 - abs(f - 0.5)) / fs + 0.5)) * (0.90 + 0.20 * b.x);
        matiere(0.4, 0.80, 0.22);
    } else if (kStyle == 5) {
        float v = a.x + (b.y - 0.5) * 0.55 + (c.z - 0.5) * 0.2;
        base = mix(C0, C1, sat(v * 4.5 - 1.75)) * (0.92 + 0.16 * b.x);
        matiere(0.3, 0.60, 0.36);
    } else {
        // peinture écaillée : liseré sombre au bord de l'éclat, acier brossé dessous
        float v = a.x + 0.30 * (c.x - 0.5) + 0.10 * (b.y - 0.5) + 0.14 * sat(abs(p.y) * 9.0 - 0.25), fv = max(fwidth(v), 0.004);
        float nu = sat((v - 0.655) / fv + 0.5), li = sat((v - 0.615) * 22.0) * (1.0 - nu);
        base = mix(C0 * (0.88 + 0.24 * b.x) * (1.0 - 0.45 * li), C1 * (0.82 + 0.36 * brosse(p)), nu);
        matiere(0.15, mix(0.50, 1.05, nu), mix(0.42, 0.16, nu));
    }
#elif CAMO_ID == 122
    // ---------------- aciers et bois : 0 satiné, 1 damas, 2 martelé, 3 pierre, 4 brûlé, 5 bois
    float br = brosse(p);
    vec3 a = nuad(p * vec3(4.0, 10.0, 10.0) + g), b = nua(p * vec3(16.0, 38.0, 38.0) + 2.0);
    if (kStyle == 0) {
        base = C0 * (0.80 + 0.42 * br * kNombre.x) + 0.02;
        matiere(0.45, 1.0, 0.20);
    } else if (kStyle == 1) {
        float v = p.y * 5.0 + p.x * 1.0 + (a.x - 0.5) * 1.15 + (a.y - 0.5) * 0.55 + 0.05 * (b.x - 0.5);
        v *= 1.6 + kNombre.x * 0.060;
        float fv = fwidth(v), k = abs(fract(v) - 0.5) * 2.0;
        float cl = mix(0.5, sat((k - 0.48) / max(fv * 1.6, 0.12) + 0.5), sat(1.5 - fv * 1.6));
        base = mix(C1, C0, 0.18 + 0.66 * cl) * (0.86 + 0.28 * br);
        matiere(0.3, mix(0.55, 1.1, cl), mix(0.34, 0.14, cl));
    } else if (kStyle == 2) {
        float h;
        vec2 d = cuvette(vec2(p.x + 0.3 * p.y, p.y + 0.4 * p.z) * 27.0, h);
        float fin = pres(0.03);
        NL = normalize(NL + (TU * d.x + TV * d.y) * (0.40 + 0.3 * h) * fin);
        RL = refl(NL);
        base = C0 * (0.86 + 0.26 * h) * (1.0 - 0.28 * sat(dot(d, d) * 3.0 - 0.5) * fin);
        matiere(0.45, 1.05, 0.14);
    } else if (kStyle == 3) {
        vec3 c = cel(p * vec3(46.0, 120.0, 120.0));
        base = mix(C1, C0, sat(0.25 + 0.55 * sat(c.x * 4.0) + 0.35 * (c.z - 0.5) + 0.7 * (b.x - 0.5)));
        matiere(0.2, 0.75, 0.30);
    } else if (kStyle == 4) {
        float v = a.x + 0.30 * (b.x - 0.5) + (0.52 - l) * 0.40, bru = sat(v * 5.0 - 2.05), li = sat(1.0 - abs(v - 0.42) * 15.0);
        base = mix(C0 * (0.84 + 0.32 * br), C1 * (0.7 + 0.7 * b.y), bru);
        base = mix(base, ramp4(sat((v - 0.34) * 6.0), hexc(0xb89458), hexc(0x8a4a2c), hexc(0x553070), hexc(0x2c4a98)), li * 0.65);
        matiere(0.8, mix(0.22 + 0.85 * lum3(C0), 0.28, bru), mix(0.16, 0.45, bru));
    } else {
        float r = length(p.yz) * 26.0 + (a.x - 0.5) * 5.0 + 0.4 * sin(p.x * 18.0 + a.y * 6.0);
        float an = abs(fract(r) - 0.5) * 2.0, po = nua(vec2(p.x * 12.0, (p.y + p.z) * 180.0)).y;
        base = mix(C1, C0, sat(an * 1.4 - 0.15) * (0.75 + 0.5 * po)) * 1.25;
        matiere(0.25, 0.75, 0.16);
    }
#elif CAMO_ID == 123
    // ---------------- motifs : 0 kintsugi, 1 léopard, 2 facettes, 3 éclaboussures, 4 sakura, 5 main levée, 6 toile, 7 gravure
    vec3 w = nuad(p * vec3(7.0, 16.0, 16.0) + g) - 0.5, b = nua(p * vec3(24.0, 54.0, 54.0));
    float ech = kStyle == 0 ? 11.0 : kStyle == 1 ? 19.0 : kStyle == 3 ? 15.0 : 11.0;
    vec3 qc = p * ech * vec3(1.0, kStyle == 0 ? 1.9 : 1.0, 1.0) + w * (kStyle == 0 ? 1.1 : kStyle == 1 ? 0.8 : 0.3);
    vec3 c = cel(qc), h = celh(qc, 13.0);
    float px = PX * ech * 0.8;
    if (kStyle == 0) {
        // céramique fêlée réparée à l'or, l'or en léger relief
        float fe = trait(c.x, 0.068, px);
        base = mix(C0 * (0.80 + 0.40 * h.x + 0.2 * (b.x - 0.5)), C1 * 1.1, fe);
        EM = C1 * fe * 0.24;
        matiere(mix(0.2, 1.0, fe), mix(0.75, 1.15, fe), mix(0.10, 0.18, fe));
    } else if (kStyle == 1) {
        // rosettes ouvertes autour d'un coeur plus chaud
        float r = 0.30 + 0.10 * h.x, d = c.y + 0.10 * (b.x - 0.5);
        float an = sat((0.085 - abs(d - r)) / max(px, 0.02) + 0.5) * step(0.22, fract(h.y + b.y * 0.9));
        base = mix(mix(C0, C1, sat((r - d) * 9.0)), C2, an) * (0.86 + 0.28 * b.z);
        matiere(0.2, 0.62, 0.32);
    } else if (kStyle == 2) {
        // triangles « basse définition » de trois teintes, chacun son angle
        vec2 s = vec2(p.x * 9.0 + (p.y + 0.4 * p.z) * 10.0, (p.y + 0.4 * p.z) * 20.0), id = floor(s), f = s - id;
        float tr = f.y > f.x ? 1.0 : 0.0;
        vec3 k = h3(id * 2.0 + tr + 11.0);
        float e = min(min(min(f.x, f.y), min(1.0 - f.x, 1.0 - f.y)), abs(f.x - f.y) * 0.7071);
        NL = normalize(NL + (TU * (k.x - 0.5) + TV * (k.y - 0.5)) * 0.55);
        RL = refl(NL);
        base = (k.z < 0.33 ? C0 : k.z < 0.66 ? C1 : C2) * (0.80 + 0.45 * k.x);
        base *= 1.0 - 0.45 * trait(e / 12.0, 0.0012, PX);
        matiere(0.6, 1.0, 0.10);
    } else if (kStyle == 3) {
        // gouttes de peinture rondes, une couleur sur deux
        float r = 0.10 + 0.24 * h.x * h.x + 0.05 * (b.x - 0.5);
        float go = step(0.32, h.y) * sat((r - c.y) / max(px, 0.02) + 0.5);
        vec3 c2 = cel(qc * 2.3 + 3.0);
        float pe = step(0.55, c2.z) * sat((0.16 - c2.y) / max(px * 2.3, 0.03) + 0.5);
        base = mix(C0 * (0.88 + 0.24 * b.z), h.z < 0.5 ? C1 : C2, go);
        base = mix(base, h.z < 0.5 ? C2 : C1, pe * (1.0 - go));
        matiere(0.25, 0.85, 0.18);
    } else if (kStyle == 4) {
        // fleurs de cerisier à cinq pétales échancrés, coeur plus foncé, branches fines, fond laqué
        float bra = crete(w.x + 0.5 + 0.10 * (b.x - 0.5), 0.018);
        base = mix(C0 * 1.3, C2, bra);
        vec2 u = (p.xy + vec2(0.0, p.z * 0.5)) * 10.5, k = floor(u);
        vec3 j = h3(k + 41.0);
        float R = 0.30 + 0.14 * j.z;
        vec2 o = u - k - R - (1.0 - 2.0 * R) * j.xy;
        float a5 = abs(fract(atan(o.y, o.x) * (5.0 / TAU) + j.y) - 0.5) * 2.0, r = length(o) / R;
        // a5 : 0 au milieu d'un pétale, 1 entre deux
        float bo = 0.98 - 0.52 * a5 * a5 - 0.16 * sat(1.0 - a5 * 5.0);
        float pt = PX * 10.5 * 0.8 / R, pet = step(0.24, j.x) * sat((bo - r) / pt + 0.5);
        vec3 rose = mix(C1 * 0.62, mix(C1 * 1.05, vec3(1.0), 0.45), sat(r * 2.2 - 0.25)) * (1.0 - 0.25 * a5 * a5);
        base = mix(base, rose, pet);
        matiere(0.35, 1.0 - 0.5 * pet, 0.08 + 0.2 * pet);
    } else if (kStyle == 5) {
        // traits de feutre de trois couleurs
        vec3 d = abs(nuad(p * vec3(3.4, 8.0, 8.0) + 0.6 * w + 5.0) - 0.5);
        vec3 fd = max(fwidth(d), vec3(1e-4)), m = clamp((vec3(0.030, 0.024, 0.027) - d) / fd + 0.5, 0.0, 1.0);
        base = mix(mix(mix(C0 * (0.92 + 0.16 * b.x), C1, m.x), C2, m.y), C3, m.z);
        matiere(0.2, 0.75, 0.22);
    } else if (kStyle == 6) {
        // toile d'araignée sur fond de deux teintes
        vec2 v = vec2(p.x - 0.05, (p.y + p.z * 0.4) * 2.2);
        float r = length(v) + 1e-4, da = (fract(atan(v.y, v.x) * (11.0 / TAU)) - 0.5) * (TAU / 11.0);
        float an = r * cos(da) * (1.0 - 0.09 * cos(da * 11.0)) * 9.5, pt = PX * 1.6;
        float to = max(trait(TAU / 22.0 * r - abs(r * sin(da)), 0.0052, pt), trait((abs(fract(an) - 0.5) - 0.5) / 9.5, 0.0046, pt));
        base = mix(mix(C0, C1, w.y + 0.5) * (0.86 + 0.28 * b.x), C2, to * 0.96);
        matiere(0.55, 0.80 * (1.0 - 0.85 * to), 0.12);
    } else {
        // métal gravé d'entrelacs, creux remplis
        vec2 v = vec2(p.x * 15.0, (p.y + 0.4 * p.z) * 30.0);
        vec2 a = v + 1.5 * sin(v.yx * vec2(0.9, 1.1) + vec2(0.7, 2.1));
        float e = min(abs(sin(a.x + 0.7 * sin(a.y))), abs(sin(a.y + 0.7 * sin(a.x * 1.3)))), fe = max(fwidth(e), 0.04);
        float gr = 1.0 - sat((e - 0.16) / fe + 0.5);
        base = mix(C0 * (0.86 + 0.28 * brosse(p)), C1, gr * 0.92) + sat(1.0 - abs(e - 0.24) * 7.0) * 0.12;
        matiere(0.85, 1.05 - 0.6 * gr, 0.12);
    }
#else
    // ---------------- vivants et patines : 0 foudre, 1 circuit, 2 métal liquide, 3 trempe, 4 trempe CS, 5 marbre, 6 patine, 7 rouille, 8 carbone
    if (kStyle == 8) return carbone(p, 44.0, C0 * 2.6);
    vec3 q = p * vec3(4.4, 11.0, 11.0) + g + (kStyle == 0 ? vec3(t * 0.30, t * 0.12, 0.0) : kStyle == 2 ? vec3(-t * 0.08, t * 0.03, 0.0) : vec3(0.0));
    vec3 w = nuad(q) - 0.5, a = nua(q * 1.1 + 1.9 * w + 2.0), b = nua(q * 3.1 + 0.8 * w + (kStyle == 0 ? vec3(-t * 0.5, 0.0, 0.0) : vec3(5.0)));
    float br = brosse(p);
    if (kStyle == 0) {
        float d = abs(a.x - 0.5), e = abs(b.y - 0.5);
        float arc = sat(1.0 - d * 22.0), fin = sat(1.0 - e * 20.0) * sat(1.0 - d * 7.0), ha = sat(1.0 - d * 5.5);
        float pu = 0.86 + 0.14 * sin(t * 5.0 + p.x * 6.0);
        base = mix(C0 * (0.80 + 0.5 * br), mix(C1, vec3(1.0), 0.5), arc * arc);
        EM = C1 * (arc * arc * 0.95 + fin * fin * 0.7 + ha * ha * 0.22) * pu;
        matiere(0.5, 0.95, 0.18);
    } else if (kStyle == 1) {
        // pistes continues : tuiles raccordées, droites ou coudes à 45 degrés, pastilles, impulsions
        vec2 u = vec2(p.x * 17.0, (p.y + 0.4 * p.z) * 34.0), c = floor(u), f = u - c - 0.5;
        vec3 h = h3(c + 5.0);
        vec2 s = h.x < 0.5 ? f : vec2(-f.x, f.y);
        float px = PX * 20.0, d = h.y < 0.60 ? abs(abs(s.x + s.y) - 0.5) * 0.7071 : min(abs(f.x), abs(f.y));
        float r = length(f), pa = h.z > 0.72 && h.y >= 0.60 ? sat((0.23 - r) / px + 0.5) : 0.0;
        float pi = max(sat((0.065 - d) / px + 0.5), pa);
        float x = fract(p.x * 1.3 - t * 0.38 + h1(floor(c * 0.25)));
        x *= x;
        base = mix(C0 * (0.85 + 0.35 * br), C1, pi);
        EM = C2 * (pi * (0.12 + 0.90 * x * x) + sat(1.0 - d * 4.0) * x * x * 0.25);
        matiere(0.45, 0.85, 0.20);
    } else if (kStyle == 2) {
        NL = normalize(NL + (TU * w.x + TV * w.y) * 1.9 + (TU * (a.x - 0.5) + TV * (a.y - 0.5)) * 0.55);
        RL = refl(NL);
        float cr = crete(a.z, 0.060);
        base = C0 * 0.85 + C1 * cr * 0.35;
        EM = C1 * cr * cr * 0.22;
        matiere(0.95, 1.35, 0.06);
    } else if (kStyle == 3) {
        float v = a.x + 0.16 * (b.x - 0.5);
        base = mix(C0, C1, sat(v * 2.2 - 0.6));
        base = mix(base, C2, sat(v * 6.0 - 3.6) * 0.85);
        base = mix(base, C3, sat((a.y + 0.14 * (b.y - 0.5)) * 9.0 - 5.9)) * (0.92 + 0.28 * br);
        matiere(0.9, 1.0, 0.12);
    } else if (kStyle == 4) {
        float mb = a.x + 0.14 * (b.x - 0.5), mo = a.y + 0.14 * (b.y - 0.5);
        float bl = sat(mb * 9.0 - 4.4), fr = sat(1.0 - abs(mb - 0.47) * 22.0), o = sat(mo * 9.0 - 4.5) * (1.0 - 0.85 * bl);
        base = C2 * (0.80 + 0.40 * br);
        base = mix(base, C1 * (0.72 + 0.6 * b.z), o);
        base = mix(base, hexc(0x8a4a20), sat(1.0 - abs(mo - 0.48) * 20.0) * 0.45 * (1.0 - bl));
        base = mix(base, mix(C0 * 0.70, C0 * 1.30, b.y), bl);
        base = mix(base, hexc(0x6a34b8), fr * 0.60);
        matiere(0.8, 1.0, 0.12);
    } else if (kStyle == 5) {
        float m = a.x * 2.2 + l * 0.8 + 0.16 * (b.x - 0.5), k = fract(m) * 3.0;
        base = k < 1.0 ? mix(C0, C1, smoothstep(0.62, 1.0, k)) : k < 2.0 ? mix(C1, C2, smoothstep(1.58, 2.0, k)) : mix(C2, C0, smoothstep(2.66, 3.0, k));
        base = mix(base, C1, sat(l * 3.6 - 2.7) * 0.5);
        base = mix(base, C3, crete(b.y, 0.040) * 0.7) * 1.08;
        matiere(0.95, 1.0, 0.09);
    } else if (kStyle == 6) {
        float v = a.x + 0.34 * (b.x - 0.5), vg = sat(v * 7.0 - 3.55);
        base = mix(C0 * (0.80 + 0.45 * br), C1 * (0.72 + 0.6 * b.z), vg) * (1.0 - 0.35 * sat(1.0 - abs(v - 0.49) * 16.0));
        matiere(mix(0.95, 0.1, vg), mix(1.05, 0.25, vg), mix(0.14, 0.55, vg));
    } else {
        float v = a.x + 0.34 * (b.x - 0.5), ro = sat(v * 7.0 - 3.3);
        base = mix(C0 * (0.75 + 0.5 * br), C1 * (0.38 + 1.0 * b.z), ro);
        matiere(0.12, mix(0.90, 0.20, ro), mix(0.22, 0.60, ro));
    }
#endif
    return polir(base);
}
#endif

#ifdef COUTEAU
vec3 camo(vec3 p) {
    NO_SHADE = 0.30;
#ifndef LAME_SEULE
    if (PART > 0.71 && PART < 0.78) return manche(p);
    if (PART > 0.78 && PART < 0.88) return corde(p, INSERT);
    if (PART < 0.46 || PART > 0.53 && PART < 0.60) {
        // pièces unies : manche noir mat (Push), manche en métal noir (Butterfly), insert (teinte plus sombre de la finition),
        // pivots et loquet en métal noir poli
        preparerLame(p * vec3(0.6, 0.5, 1.0));
        bool mat_ = PART > 0.53, bras = PART < 0.28, insert = PART > 0.28 && PART < 0.36;
        vec3 a = mat_ ? hexc(0x1b1c1f) : bras ? hexc(0x0c0d10) : insert ? INSERT * 0.88 : hexc(0x0d0e11);
        vec3 b = mat_ ? hexc(0x232428) : bras ? hexc(0x212329) : insert ? INSERT * 1.10 : hexc(0x1e2026);
        TEINTE = insert ? 0.7 : 0.0;
        BRILLE = mat_ ? 0.28 : bras ? 0.55 : insert ? 0.80 : 0.85;
        RUGO = 0.22;
        return polir(mix(a, b, brosse(p)));
    }
#endif
    vec3 c = lame(p);
    // manche orné (Lame de Desmoulins) : les motifs colorés de la texture d'origine prennent la finition, le reste est noir
    if (abs(PART - 0.68) < 0.02) {
        EM = vec3(0.0);
        float s = max(max(BASE_COL.r, BASE_COL.g), BASE_COL.b) - min(min(BASE_COL.r, BASE_COL.g), BASE_COL.b);
        vec3 e = decor(refl(VN), 0.35);
        c = mix(hexc(0x121317) * (0.7 + 0.5 * lum3(e)) + e * 0.05, c * (0.8 + 0.4 * lum3(BASE_COL)), sat(s * 7.0 - 0.85));
    }
    return c;
}
#endif
// ================================================================== seconde matière (24/12)
// Comme dans CS ou Call of Duty, le dessin habille les grandes surfaces (corps, carcasse, chargeur) ; canon, poignée et petites pièces gardent une
// matière sobre qui le fait ressortir. PIECES, défini par un camo dans son bloc : 0 le camo couvre tout (il s'en occupe lui-même), 1 acier noir (sans
// rien écrire), 2 acier bruni, 3 or, 4 chrome, 5 laque blanche nacrée. La poignée est toujours en polymère noir mat, sauf avec 5 (blanche).
// Le partage des pièces : PosMap.frontiere
#ifndef PIECES
#define PIECES 1
#endif
#if PIECES > 0 && !defined(COUTEAU)
bool petitePiece() {
    return PART < 0.55 || PART > 0.955 && PART < 0.9925;
}

// normale des pièces sobres : le canon, fait de faces plates, s'arrondit autour de son axe (y 0.1134 sur toutes les armes, PosMap.AXE_CANON) :
// un trait de lumière court d'un bout à l'autre ; les autres pièces suivent le galbe de l'arme (k). Après axesFace()
vec3 rond(vec3 n, float k) {
    vec3 u, v;
    axesArme(u, v);
    float q = dot(P - vec3(0.0, 0.1134, 0.0), v) * 26.0;
    vec2 a = PART < 0.55 ? vec2(q / (1.0 + 0.5 * q * q), 0.0) : vec2(dot(P - vec3(0.0, 0.070, 0.0), v), dot(P, u) * 0.16) * k;
    return normalize(n + TV * a.x + TU * a.y);
}

// (LARGE : une face vue comme un trait renvoie un reflet flou, un miroir d'un pixel de large ferait des points qui sautent)
vec3 seconde() {
    axesFace();
    float ar;
    vec3 n = chanfrein(0.0036, 0.45, ar);
#if PIECES == 5
    // laque blanche nacrée : reflet net, une pointe d'arc-en-ciel de biais
    n = rond(n, 2.5);
    float f = LARGE * fresnel(regard(n));
    vec3 r = refl(n);
    vec3 c = vec3(0.70, 0.71, 0.735) * (0.74 + 0.40 * min(lum3(decor(r, 0.75)), 1.0)) + (iris(regard(n) * 0.9 + P.x * 0.7) - 0.5) * 0.035;
    c += ton(decor(r, 0.10)) * (0.06 + 0.45 * f) + 0.10 * ar;
    return (c - 0.55 * max(c - 0.80, vec3(0.0))) * mix(1.0, reliefMetal(0.8), PART > 0.978 ? 0.15 : 1.0);
#else
    if (PART > 0.978) {
        // poignée : polymère noir mat, grain antidérapant (reliefPoignee), un peu de lumière sur les arêtes et de biais
        float g = LARGE * fresnel(regard(n));
        return (vec3(0.056, 0.058, 0.064) + ton(decor(refl(n), 0.55)) * (0.085 + 0.28 * g) + vec3(0.060, 0.063, 0.070) * ar) * reliefMetal(0.6);
    }
#if PIECES == 1
    // acier noirci satiné : fond presque noir, reflet froid et net
    vec3 r = refl(rond(n, 3.0)), e = decor(r, mix(0.7, 0.20, LARGE));
    vec3 c = vec3(0.034, 0.036, 0.042) + ton(e * (0.35 + 0.65 * min(e, vec3(1.0)))) * vec3(0.20, 0.215, 0.245);
    c += e * (0.35 * LARGE * fresnel(regard(n))) + vec3(0.11, 0.118, 0.135) * ar;
    return c * reliefMetal(0.85);
#elif PIECES == 2
    // acier bruni brossé : gris fusil, fines rayures dans la longueur, reflet étiré
    float b = nua(vec2(P.x * 5.0, (P.y + 0.6 * P.z) * 190.0)).x - 0.5;
    vec3 r = refl(rond(n + TV * (b * 0.16 * pres(0.004)), 3.0));
    vec3 e = decor(r, mix(0.7, 0.24, LARGE)) * 0.72 + decor(r, 0.6) * 0.30;
    return ton(e * (0.40 + 0.60 * min(e, vec3(1.0)))) * vec3(0.50, 0.525, 0.575) * (1.0 + 0.24 * b) * (1.0 + 0.6 * ar) * reliefMetal(0.85) + 0.012;
#elif PIECES == 3
    vec3 r = refl(rond(n, 4.0));
    return orFin((decor(r, mix(0.7, 0.06, LARGE)) * 0.78 + decor(r, 0.5) * 0.26) * (1.0 + 0.55 * ar)) * reliefMetal(0.85);
#else
    vec3 e = decor(refl(rond(n, 4.0)), mix(0.7, 0.03, LARGE));
    return ton(e * (0.30 + 0.62 * min(e, vec3(1.0)))) * vec3(0.94, 0.97, 1.02) * reliefMetal(0.8) + ar * 0.06;
#endif
#endif
}
#endif
// === CAMO LIB END ===

void main() {
    vec4 base = texture(Sampler0, texCoord0);
    if (base.a < 0.1) {
        discard;
    }
    lirePoint();
    vec3 color = base.rgb;
    // parties jamais camouflées (mains, balles, verres, pièces lumineuses) : 0 ; les couteaux couvrent aussi leur manche (0.25)
#ifdef COUTEAU
    const float SEUIL = 0.15;
#else
    const float SEUIL = 0.35;
#endif
    if (dedans > 0.5 && PART > SEUIL) {
        preparerPoint();
#ifndef SANS_RELIEF
        RELIEF = reliefTexture(base.rgb);
#ifndef COUTEAU
        RELIEF = mix(1.0, RELIEF, dedans);          // sac : le grain de sa toile est atténué (camo.vsh)
#endif
#endif
#if !defined(SANS_POIGNEE) && !defined(COUTEAU)
        if (abs(PART - 0.985) < 0.006) reliefPoignee();
#endif
        BASE_COL = base.rgb;
#if PIECES > 0 && !defined(COUTEAU)
        color = (petitePiece() ? seconde() : camo(P)) * OMBRE;
#else
        color = camo(P) * OMBRE;
#endif
    }
    color = color * lumiere * mix(ombrage, 1.0, NO_SHADE) + EM;
    fragColor = vec4(mix(color, FogColor.rgb, brouillard), 1.0);
}
