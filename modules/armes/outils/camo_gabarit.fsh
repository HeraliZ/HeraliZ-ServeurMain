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
// La position vient de la carte de positions (Sampler3) ou, si CamoRepos vaut 1, du sommet (camo.vsh). Dans les deux cas elle
// est exacte jusqu'au bord de chaque face et ses dérivées écran aussi : plus de pointillés le long des arêtes.

uniform sampler2D Sampler0;     // texture d'origine de l'arme
uniform sampler2D Sampler3;     // carte de positions
uniform sampler2D Sampler4;     // nuages : trois bruits lisses indépendants (r, v, b), 8 cellules par carreau
uniform sampler2D Sampler5;     // cellules : distance au bord (r), au centre (v), numéro (b), 8 cellules par carreau
uniform sampler2D Sampler6;     // décor reflété (disque), du net (niveau 0) au flou (niveau 5)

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

// montée droite de a à b
float pas(float a, float b, float x) {
    return clamp((x - a) / (b - a), 0.0, 1.0);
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

// bord net adouci sur un pixel : 0 avant a, 1 après (v et a dans la même unité, fv = variation de v sur un pixel)
float bord(float a, float v, float fv) {
    return sat((v - a) / max(fv, 1e-5) + 0.5);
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

// surface polie très légèrement ondulée (rien n'est plat en vrai) : les reflets se courbent sur les grandes faces
vec3 ondule(vec3 n, float f, float force) {
    vec2 w = (nua(P * f + vec3(3.7, 1.9, 0.0)).xy - 0.5) * force;
    return normalize(n + TU * w.x + TV * w.y);
}

// métal poli teinté (F0) : reflet du décor lié au monde, bords plus clairs
vec3 metal(vec3 n, vec3 F0, float rugo) {
    vec3 F = F0 + (vec3(1.0) - F0) * (0.75 * LARGE * fresnel(regard(n)));
    return ton(decor(refl(n), mix(0.75, rugo, LARGE)) * F);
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

// vraie profondeur sous la surface : déplacement (repère de l'arme) du point vu à la profondeur 1 ; borné de biais.
// Après axesFace()
vec3 profondeur() {
    vec3 u, v;
    axesArme(u, v);
    return (u * dot(OEIL, TU) + v * dot(OEIL, TV)) / max(NDV, 0.35);
}

// repère d'un motif dessiné sur la face : coordonnées uv (unités de l'arme) dans le plan de la face, sans aucune déformation
// même sur les faces penchées : u le long de l'arme, v en travers (vers le haut) ; TU et TV deviennent ces axes dans la vue. Le
// motif se raccorde entre toutes les faces d'un même plan.
vec2 repereMotif() {
    axesFace();
    vec3 u, v;
    axesArme(u, v);
    float s = dot(v, vec3(0.13, 1.0, 0.41)) < 0.0 ? -1.0 : 1.0;
    TV *= s;
    return vec2(dot(P, u), dot(P, v) * s);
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

// ================================================================== peintures et motifs de camouflage (commun, peu commun)
// peinture satinée posée sur l'arme : gravures d'origine lisibles, reflet doux du décor, arêtes qui accrochent la lumière
vec3 peinture(vec3 c, float grain, float rugo, float brillance) {
    axesFace();
    float ar;
    vec3 n = chanfrein(0.0042, 0.6, ar);
    vec3 e = decor(refl(n), rugo);
    float f = fresnel(regard(n));
    vec3 col = c * (0.90 + 0.20 * grain) * mix(1.0, RELIEF, 0.85);
    col = col * (1.0 + 0.30 * ar) + e * (brillance * (0.055 + 0.5 * f) + 0.05 * ar) * mix(vec3(1.0), c, 0.4) * min(RELIEF, 1.1);
    // les teintes claires ne brûlent pas en plein soleil : les gravures restent lisibles
    return col - 0.55 * max(col - 0.70, vec3(0.0));
}

#if CAMO_ID >= 20 && CAMO_ID <= 25
// ------------------------------------------------------------------ 20 à 25 couleurs simples (Carmin, Bleu nuit, Arctique, Olive,
// Sable, Sakura) : céramique satinée, grain très fin
vec3 camo(vec3 p) {
    vec3 c = CAMO_ID == 20 ? hexc(0x8e1119) : CAMO_ID == 21 ? hexc(0x14234a) : CAMO_ID == 22 ? hexc(0xc9d0d6)
           : CAMO_ID == 23 ? hexc(0x4b5330) : CAMO_ID == 24 ? hexc(0xb89a6a) : hexc(0xdb97ac);
    return peinture(c, nua(p * 30.0).x, 0.55, 1.0);
}
#endif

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

#if CAMO_ID == 13
vec3 camo(vec3 p) {
    NO_SHADE = 0.25;
    return carbone(p, 88.0, vec3(0.86, 0.92, 1.04));
}
#endif

#if CAMO_ID == 14
// ------------------------------------------------------------------ 14 Woodland : le camouflage quatre tons (vert clair, vert, brun, noir), taches
// étirées aux bords nets et découpés
vec3 camo(vec3 p) {
    vec3 q = p * vec3(6.2, 10.0, 10.0);
    vec3 a = nua(q) + (nua(q * 4.3 + 2.0) - 0.5) * 0.24;
    vec3 fa = fwidth(a);
    vec3 col = hexc(0x6f7044);
    col = mix(col, hexc(0x3a4a26), bord(0.50, a.x, fa.x));
    col = mix(col, hexc(0x583c22), bord(0.56, a.y, fa.y));
    col = mix(col, hexc(0x15170f), bord(0.64, a.z, fa.z));
    return peinture(col, nua(p * 60.0).x, 0.7, 0.55);
}
#endif

#if CAMO_ID == 15
// ------------------------------------------------------------------ 15 Digital : pixels gris de deux tailles, bords nets, qui se fondent de loin
vec3 camo(vec3 p) {
    vec2 u = planFace(p);
    vec2 a = (floor(u * 62.0) + 0.5) / 62.0, b = (floor(u * 124.0) + 0.5) / 124.0;
    vec3 n = textureLod(Sampler4, a * vec2(0.95, 1.5), 1.0).rgb, m = textureLod(Sampler4, b * vec2(1.9, 3.0) + 0.37, 1.0).rgb;
    vec3 v = n * 0.72 + m * 0.28;
    vec3 col = hexc(0x84898f);
    col = mix(col, hexc(0x565b62), step(0.50, v.x));
    col = mix(col, hexc(0x24272b), step(0.565, v.y));
    col = mix(col, hexc(0xb2b7bc), step(0.605, v.z));
    // pixels sous trois pixels d'écran : teinte moyenne
    col = mix(hexc(0x6c7076), col, pres(1.0 / 40.0));
    return peinture(col, nua(p * 60.0).x, 0.62, 0.65);
}
#endif

#if CAMO_ID == 16
// ------------------------------------------------------------------ 16 Tigre : pelage orange, plus clair en bas, rayures noires effilées et fourchues
vec3 camo(vec3 p) {
    vec3 n = nua(p * vec3(5.0, 9.0, 9.0));
    vec3 g = nua(vec2(p.x * 150.0 + p.z * 60.0, (p.y + p.z * 0.6) * 22.0));         // poils, de haut en bas
    float s = p.x * 17.0 + (n.x - 0.5) * 4.4 + (p.y + 0.4 * p.z) * 9.0;
    float k = floor(s);
    float d = abs(s - k - 0.5);                                                     // 0 au milieu de la rayure
    // épaisse sur le dos, elle s'effile vers le ventre ; une sur trois se dédouble
    float haut = sat(p.y * 4.2 + 0.62 + (n.y - 0.5) * 1.5);
    float w = 0.27 * haut * (0.55 + 0.9 * h1(vec2(k, 3.0)));
    float fourche = h1(vec2(k, 7.0)) > 0.62 ? 0.16 * (1.0 - haut) : 0.0;
    float r = w - abs(d - fourche) + (g.x - 0.5) * 0.10;
    float raie = bord(0.0, r, max(fwidth(s) * 1.2, 0.03)) * step(0.02, w);
    float t = sat(0.52 + 2.2 * p.y + (n.z - 0.5) * 0.6);
    vec3 poil = ramp4(t, hexc(0xf3d9ac), hexc(0xf0912c), hexc(0xcf5a0c), hexc(0x8a3205)) * (0.74 + 0.52 * g.y);
    return peinture(mix(poil, hexc(0x0d0806) * (0.7 + 0.8 * g.x), raie), 0.5, 0.75, 0.5);
}
#endif

#if CAMO_ID == 48
// ------------------------------------------------------------------ 48 Rouille : peinture militaire écaillée ; acier nu au bord des éclats, rouille en
// croûte creusée, coulures ; l'usure part des arêtes
vec3 camo(vec3 p) {
    vec3 q = p * vec3(6.0, 9.5, 9.5);
    vec3 n = nua(q), f = nua(q * 5.1 + 4.0), r = nua(p * 95.0);
    axesFace();
    float ar;
    vec3 nn = chanfrein(0.008, 0.4, ar);
    float v = n.x + (f.x - 0.5) * 0.30 - ar * (0.12 + 0.35 * f.y);
    float fv = fwidth(v);
    float peint = bord(0.45, v, fv), nu = bord(0.405, v, fv) * (1.0 - peint);
    // croûte : du brun noir à l'orange, grains et creux
    float t = sat(0.15 + 0.75 * f.z + 0.35 * (r.x - 0.5));
    vec3 rouille = ramp4(t, hexc(0x1c0c06), hexc(0x5e260c), hexc(0xa24c16), hexc(0xd4883c)) * (0.62 + 0.76 * r.y);
    float coul = smoothstep(0.60, 0.80, nua(vec2(p.x * 60.0 + p.z * 25.0, p.y * 5.0)).y) * smoothstep(0.75, 0.45, v);
    vec3 vert = mix(hexc(0x33392a), hexc(0x4c573a), n.y) * (0.90 + 0.20 * r.z);
    vert = mix(vert, hexc(0x5a2a10), coul * 0.6);
    vec3 e = decor(refl(nn), 0.5);
    vec3 col = mix(rouille, vert + e * (0.03 + 0.25 * fresnel(regard(nn))), peint);
    col = mix(col, vec3(0.55, 0.56, 0.58) * (0.25 + 0.75 * e), nu);
    return col * mix(1.0, RELIEF, 0.8);
}
#endif

// ================================================================== camos animés : nébuleuses, feux, énergies
#if CAMO_ID == 6
// ------------------------------------------------------------------ 6 Dark Matter (dessin validé par le propriétaire : crosse très claire, milieu
// sombre, canon plus clair, bouche sombre ; volutes violettes qui bougent partout, filaments, étoiles)
vec3 camo(vec3 p) {
    float t = CamoTime;
    vec3 q = p * 9.0;
    vec3 w = nuad(q * 0.7 + vec3(t * 0.10, -t * 0.07, 0.0)) - 0.5;
    vec3 v = nuad(q * 1.4 + 1.9 * w - vec3(t * 0.09, -t * 0.06, 0.0)) - 0.5;
    vec3 n = nua(q * 0.92 + 1.3 * w + 0.55 * v + vec3(t * 0.03, t * 0.05, 0.0));
    vec3 m = nua(q * 1.5 - 0.9 * w + vec3(3.1, -t * 0.09, 0.0));
    float grand = nua(q * 0.35 + vec3(17.0, t * 0.03, 0.0)).z;
    // lumière le long de l'arme
    float u = p.x + 0.5;
    float prof = 0.55 - 1.5 * u + 0.5 * max(u - 0.10, 0.0) + 0.65 * max(u - 0.28, 0.0) + 0.70 * max(u - 0.45, 0.0)
               + 0.32 * max(u - 0.62, 0.0) - 2.06 * max(u - 0.80, 0.0) - 2.3 * max(u - 0.93, 0.0);
    float tn = sat((n.x - 0.5) * 1.35 + 0.53 + 0.30 * (grand - 0.5) + prof);
    vec3 col = ramp6(tn, hexc(0x04010c), hexc(0x0a0428), hexc(0x210c5e), hexc(0x4a1499), hexc(0x9c2ed8), hexc(0xffb6f6));
    col += sat(0.5 - tn) * sat(grand * 2.6 - 1.4) * hexc(0x0b2a7a);
    float fil = crete(m.y, 0.085);
    fil *= fil * sat(n.x * 2.4 - 0.7);
    EM = fil * mix(hexc(0x4a72ff), hexc(0xff5ce0), m.z) * 0.75;
    vec2 s1 = etoiles(p + vec3(t * 0.0022, 0.0, 0.0), 92.0, 0.13, 0.55), s2 = etoiles(p + vec3(t * 0.0045, 0.0005 * t, 0.3), 44.0, 0.085, 0.45);
    EM += (s1.x * (0.45 + 0.35 * sin(t * 4.5 + s1.y * 90.0)) + s2.x * (0.75 + 0.35 * sin(t * 2.6 + s2.y * 70.0))) * vec3(0.92, 0.94, 1.0);
    return col * mix(1.0, RELIEF, 0.35);
}
#endif

#if CAMO_ID == 8
// ------------------------------------------------------------------ 8 Galaxie : nébuleuse bleue à bras, étoiles en profondeur, étoiles filantes
vec3 camo(vec3 p) {
    float t = CamoTime;
    axesFace();
    vec3 pr = profondeur();
    vec3 q = (p + pr * 0.012) * 7.5;
    vec3 w = nuad(q * 0.7 + vec3(-t * 0.045, t * 0.015, 0.0)) - 0.5;
    vec3 n = nua(q * 0.9 + 1.7 * w);
    vec3 m = nua(q * 1.6 + 1.1 * w + vec3(t * 0.03, 0.0, 0.0));
    float bras = 0.5 + 0.5 * sin(p.x * 11.0 + 2.6 * n.x - t * 0.2);
    float tn = sat((n.x - 0.5) * 1.6 + 0.50 + 0.26 * (bras - 0.5) + 0.12 * (m.x - 0.5));
    vec3 col = ramp5(tn, hexc(0x01040f), hexc(0x041a4a), hexc(0x0b49a8), hexc(0x1f8fe8), hexc(0xa6efff));
    col = mix(col, hexc(0x5a2fd0) * (0.3 + tn), sat(m.z * 2.4 - 1.45) * 0.55);
    float fil = crete(m.y, 0.07);
    EM = fil * fil * sat(n.x * 2.4 - 0.7) * mix(hexc(0x49e4ff), hexc(0xa98bff), m.z) * 0.65 + col * tn * 0.18;
    // étoiles : deux profondeurs
    vec2 s1 = etoiles(p + pr * 0.05, 85.0, 0.12, 0.5), s2 = etoiles(p + pr * 0.022 + 0.3, 40.0, 0.085, 0.45);
    EM += (s1.x * 0.55 + s2.x * (0.85 + 0.3 * sin(t * 2.3 + s2.y * 80.0))) * mix(vec3(0.75, 0.88, 1.0), vec3(1.0, 0.93, 0.85), s2.y);
    // étoile filante : départ, sens et vitesse tirés à chaque passage
    float c = t * 0.23, k = floor(c), f = c - k;
    vec3 h = h3(vec2(k, 7.0));
    vec2 d = vec2(h.z > 0.5 ? 0.985 : -0.985, h.x * 0.34 - 0.17);
    vec2 r = p.xy - vec2(h.y - 0.5, h.x * 0.12 - 0.06) + d * (0.45 - f * 1.1);
    float l = dot(r, d), e = abs(r.x * d.y - r.y * d.x);
    EM += sat(1.0 - e / max(0.0016, PX)) * sat(1.0 + l * 7.0) * step(l, 0.0) * sat(1.0 + l * 7.0) * sat(8.0 * f * (1.0 - f)) * vec3(0.8, 0.95, 1.0) * 1.5;
    return vernis(col, VN, 0.05, 0.7) * mix(1.0, RELIEF, 0.3);
}
#endif

#if CAMO_ID == 7
// ------------------------------------------------------------------ 7 Lave : croûte de basalte en plaques, fissures et flaques de lave qui coule et respire
vec3 camo(vec3 p) {
    float t = CamoTime;
    vec3 q = p * vec3(6.0, 10.5, 10.5);
    vec3 w = nuad(q * 0.8 + vec3(-t * 0.06, t * 0.02, 0.0)) - 0.5;
    vec3 n = nua(q * 1.05 + 1.2 * w + vec3(-t * 0.13, 0.0, 0.0));
    vec3 g = nua(q * 5.5 + vec3(-t * 0.25, 0.0, 0.0));
    vec3 c = cel(q * 1.9 + 0.55 * w), c2 = cel(q * 5.2 + 3.0);
    float chaud = sat((n.x - 0.5) * 1.6 + 0.5);
    float fis = sat(1.0 - c.x * (16.0 - 8.0 * chaud));
    fis = max(fis * fis, sat(1.0 - c2.x * 11.0) * sat(chaud * 2.4 - 1.1) * 0.7);
    float flaque = sat(chaud * 3.6 - 2.35);
    float feuA = max(fis * sat(chaud * 3.0 - 0.35), flaque);
    float bat = 0.80 + 0.20 * sin(t * 1.7 + chaud * 11.0);
    vec3 lave = feu(sat((0.18 + 0.34 * chaud + 0.42 * (g.x - 0.5) + 0.20 * fis + 0.36 * flaque) * bat));
    // basalte : grain, plaques inégales, bord rougi par la chaleur
    axesFace();
    float ar;
    vec3 nn = chanfrein(0.004, 0.5, ar);
    vec3 roche = hexc(0x150e0d) * (0.45 + 1.1 * g.y) * (0.7 + 0.6 * c.z) + decor(refl(nn), 0.75) * (0.025 + 0.06 * ar);
    roche += hexc(0xff4208) * sat(1.0 - c.x * 5.0) * chaud * 0.14;
    EM = lave * feuA * (0.55 + 0.35 * bat);
    return mix(roche, lave * 0.8, feuA) * mix(1.0, RELIEF, 0.4);
}
#endif

#if CAMO_ID == 9
// ------------------------------------------------------------------ 9 Plasma : coque bleu nuit à trame hexagonale, arcs électriques qui courent et battent
vec3 camo(vec3 p) {
    float t = CamoTime;
    vec2 id;
    float h = hexa(planFace(p) * 46.0, id);
    vec3 q = p * vec3(5.6, 10.0, 10.0);
    vec3 w = nuad(q * 0.5 + vec3(t * 0.10, 0.0, 0.0)) - 0.5;
    vec3 a = nua(q * 0.8 + w * 1.6 + vec3(t * 0.42, t * 0.05, 0.0)), b = nua(q * 1.25 - w * 1.4 + vec3(-t * 0.33, 4.0, 0.0));
    float e1 = abs(a.x - 0.5), e2 = abs(a.y - 0.5), e3 = abs(b.x - 0.5);
    vec3 d = vec3(e1, e2, e3);
    vec3 arc = clamp(1.0 - d * 21.0, 0.0, 1.0), halo = clamp(1.0 - d * 5.0, 0.0, 1.0);
    arc *= arc;
    halo *= halo;
    vec3 bat = 0.62 + 0.38 * sin(t * vec3(6.1, 7.7, 5.3) + p.x * vec3(9.0, -7.0, 12.0));
    vec3 l = hexc(0x54e6ff) * (arc.x * 1.5 + halo.x * 0.26) * bat.x + hexc(0xb866ff) * (arc.y * 1.5 + halo.y * 0.26) * bat.y
           + hexc(0x4f7dff) * (arc.z * 1.3 + halo.z * 0.26) * bat.z;
    float vis = pres(1.0 / 46.0);
    float ligne = sat(1.0 - h * 13.0) * vis;
    vec3 col = mix(hexc(0x0a1026), hexc(0x243468), b.z * 0.7 + 0.3 * sat(h * 2.0)) * (0.75 + 0.4 * h);
    EM = l * 0.95 + ligne * (hexc(0x3fbcff) * 0.10 + l * 0.35);
    return vernis(col + l * 0.10, VN, 0.12, 0.8) * mix(1.0, RELIEF, 0.35);
}
#endif

#if CAMO_ID == 10
// ------------------------------------------------------------------ 10 Toxique 115 : métal noir rongé, liquide lumineux qui coule dans les veines et les
// flaques, bulles qui montent
vec3 camo(vec3 p) {
    float t = CamoTime;
    vec3 q = p * vec3(5.6, 10.0, 10.0);
    vec3 w = nuad(q * 0.7 + vec3(0.0, -t * 0.06, 0.0)) - 0.5;
    vec3 n = nua(q + 1.35 * w + vec3(-t * 0.10, 0.0, 0.0)), m = nua(q * 2.4 + 0.7 * w + vec3(0.0, -t * 0.09, 0.0));
    float veine = max(crete(n.x, 0.10), 0.60 * crete(m.x, 0.05));
    float flaque = sat((n.x - 0.64) * 10.0);
    float liq = max(veine * veine, flaque);
    vec3 b = cel(q * 3.4 + vec3(0.0, -t * 0.55, 0.0));
    float bulle = sat(1.0 - abs(b.y - 0.24) * 14.0) * step(0.5, b.z) * flaque;
    float bat = 0.80 + 0.20 * sin(t * 2.2 + n.x * 14.0);
    vec3 lum = mix(hexc(0x3dff18), hexc(0x00ffc4), sat(n.x * 2.6 - 1.15));
    axesFace();
    float ar;
    vec3 nn = chanfrein(0.004, 0.6, ar);
    vec3 fer = hexc(0x16251c) * (0.35 + 1.0 * m.y) + decor(refl(nn), 0.35) * (0.05 + 0.12 * ar + 0.3 * fresnel(regard(nn))) * hexc(0xb8ffd2);
    fer += lum * sat(1.0 - abs(n.x - 0.5) * 7.0) * 0.06;
    EM = lum * (liq * bat * (0.62 + 0.45 * m.z) + bulle * 0.6);
    return mix(fer, lum * 0.35, liq) * mix(1.0, RELIEF, 0.45);
}
#endif

#if CAMO_ID == 12
// ------------------------------------------------------------------ 12 Nid d'abeille : bouclier d'énergie hexagonal, verre fumé bombé, vagues de lumière
vec3 camo(vec3 p) {
    float t = CamoTime;
    vec2 id;
    float h = hexa(planFace(p) * 31.0, id);
    float a = h1(floor(id * 2.0 + 0.5));
    float vague = 0.5 + 0.5 * sin(id.x * 0.10 + id.y * 0.04 - t * 1.6);
    vague *= vague;
    vague *= vague;
    float seul = sin(t * (0.6 + a) + a * 40.0);
    float allume = max(vague, seul * seul * seul * seul * step(0.72, a));
    vec3 lum = mix(hexc(0x22d8ff), hexc(0xa94dff), 0.5 + 0.5 * sin(t * 0.35 + id.x * 0.05));
    float px = PX * 31.0;
    float ligne = sat((0.045 - h) / max(px * 0.7, 0.02) + 0.5);
    float lueur = sat(1.0 - h * 4.5);
    // chaque alvéole est un petit verre bombé : il penche le reflet vers son bord
    axesFace();
    float bomb = pres(1.0 / 31.0);
    vec3 n = normalize(VN + (TU * (a - 0.5) + TV * (h1(floor(id * 2.0 + 9.5)) - 0.5)) * 0.32 * bomb);
    vec3 verre = mix(hexc(0x0b1122), hexc(0x263860), sat(h * 2.2)) * (0.75 + 0.5 * a) + lum * allume * 0.16 * sat(h * 2.0);
    vec3 col = vernis(verre, n, 0.10, 0.65) + decor(refl(n), 0.16) * 0.028;
    col = mix(col, mix(hexc(0x2a3658), lum, 0.35 + 0.5 * allume), ligne);
    EM = lum * (ligne * (0.10 + 0.75 * allume) + lueur * lueur * allume * 0.30);
    return col * mix(1.0, RELIEF, 0.35);
}
#endif

#if CAMO_ID == 30
// ------------------------------------------------------------------ 30 Solaire : surface du Soleil, granulation, filaments de plasma, taches sombres
vec3 camo(vec3 p) {
    float t = CamoTime;
    vec3 q = p * vec3(6.5, 11.0, 11.0);
    vec3 w = nua(q * 0.6 + vec3(t * 0.03, -t * 0.025, 0.0)) - 0.5;
    vec3 n = nua(q * 1.1 + 1.5 * w + vec3(-t * 0.10, 0.0, 0.0)), m = nua(q * 2.6 + 2.0 * w + vec3(t * 0.14, 0.0, 0.0));
    vec3 g = cel(q * 3.6 + 1.6 * w + vec3(0.0, t * 0.10, 0.0));
    float grain = sat(g.x * 4.5 + 0.15);
    float fil = crete(m.y, 0.10);
    fil *= fil * sat(n.y * 2.4 - 0.75);
    float v = 0.20 + 0.50 * grain * (0.35 + 1.1 * n.x) + 0.26 * (m.x - 0.5) + 0.34 * fil;
    vec3 col = ramp5(sat(v), hexc(0x3a0600), hexc(0xb52200), hexc(0xff7412), hexc(0xffbe3a), hexc(0xfff4d0));
    float tache = n.z + 0.08 * (m.z - 0.5);
    float omb = sat((tache - 0.80) * 14.0), pen = sat((tache - 0.72) * 10.0);
    col *= 1.0 - 0.55 * pen;
    col = mix(col, hexc(0x140400), omb);
    EM = col * (0.42 * (1.0 - omb)) + hexc(0xffd070) * fil * 0.35;
    return col * 0.85 * mix(1.0, RELIEF, 0.35);
}
#endif

#if CAMO_ID == 31
// ------------------------------------------------------------------ 31 Borealis : nuit étoilée sur la neige, rideaux d'aurore verts et violets qui ondulent
vec3 camo(vec3 p) {
    float t = CamoTime;
    float y = p.y + 0.35 * p.z;
    vec3 col = mix(hexc(0x0a0a26), hexc(0x16305e), sat(0.5 - y * 3.2));
    vec3 a = nua(vec2(p.x * 3.4 - t * 0.06, t * 0.030)), b = nua(vec2(p.x * 2.3 + t * 0.045, 3.0 - t * 0.025));
    vec3 r = nua(vec2(p.x * 40.0 + a.x * 5.0 + t * 0.25, y * 1.5));
    // bord bas de chaque rideau, ses rayons montent et s'éteignent
    vec3 bas = vec3(-0.085, -0.030, 0.028) + 0.20 * (vec3(a.x, a.y, b.x) - 0.5);
    vec3 h = y - bas;
    vec3 rid = clamp(h * 90.0 + 0.5, 0.0, 1.0) * clamp(1.0 - h * vec3(5.2, 6.0, 7.5), 0.0, 1.0);
    rid *= clamp(vec3(b.y, b.z, a.z) * 2.4 - 0.32, 0.0, 1.0) * (0.30 + 1.05 * r.x * r.x * 1.6);
    vec3 m = clamp(h * 8.5, 0.0, 1.0);
    const vec3 V = vec3(0.10, 1.0, 0.50), M = vec3(0.62, 0.28, 1.0);
    vec3 au = mix(V, M, m.x) * rid.x + mix(vec3(0.05, 0.9, 0.75), M, m.y) * rid.y + mix(V, vec3(1.0, 0.25, 0.75), m.z) * rid.z;
    vec2 s = etoiles(p, 70.0, 0.11, 0.62);
    EM = au * 0.85 + s.x * (0.55 + 0.35 * sin(t * 2.0 + s.y * 90.0)) * vec3(0.85, 0.92, 1.0) * sat(1.0 - lum3(au) * 2.0);
    return vernis(col + au * 0.30, VN, 0.06, 0.8) * mix(1.0, RELIEF, 0.35);
}
#endif

#if CAMO_ID == 32
// ------------------------------------------------------------------ 32 Orion : violet profond verni, voiles irisés (bleu, violet, rose) qui glissent avec
// l'angle, poussière d'étoiles
vec3 camo(vec3 p) {
    float t = CamoTime;
    vec3 q = p * vec3(5.2, 8.5, 8.5);
    vec3 w = nua(q * 0.8 + vec3(t * 0.05, -t * 0.035, 0.0)) - 0.5;
    vec3 n = nua(q + 1.8 * w), m = nua(q * 2.1 - 1.6 * w + vec3(-t * 0.05, 2.0, 0.0));
    float bande = n.x * 2.6 + 0.35 * m.x + 0.5 * (1.0 - NDV) + t * 0.03;
    // teintes d'Orion : du bleu électrique au rose en passant par le violet
    float s = 0.5 + 0.5 * sin(bande * TAU);
    vec3 voile = mix(mix(hexc(0x2036ff), hexc(0x8a22ff), sat(s * 2.0)), hexc(0xff3cc8), sat(s * 2.0 - 1.0));
    float v = sat(n.y * 2.6 - 0.95) * (0.45 + 0.9 * m.y);
    vec3 col = mix(hexc(0x0c0420), hexc(0x3c1378), sat(n.x * 1.8 - 0.4));
    col = mix(col, voile, v * 0.62);
    float fil = crete(m.x, 0.05);
    vec2 e = etoiles(p, 95.0, 0.12, 0.55), g = etoiles(p + 0.37, 46.0, 0.08, 0.6);
    EM = voile * v * 0.20 + voile * fil * fil * v * 0.35 + (e.x * (0.5 + 0.4 * sin(t * 3.0 + e.y * 90.0)) + g.x * 0.9) * vec3(1.0, 0.92, 1.0);
    axesFace();
    float ar;
    vec3 nn = chanfrein(0.004, 0.5, ar);
    return (vernis(col, nn, 0.05, 1.0) + hexc(0xc9a4ff) * ar * 0.10) * mix(1.0, RELIEF, 0.35);
}
#endif

#if CAMO_ID == 33
// ------------------------------------------------------------------ 33 Afterlife : ardoise sombre, flammes spectrales bleues qui montent, âmes en volutes
vec3 camo(vec3 p) {
    float t = CamoTime;
    vec3 q = vec3(p.x * 8.0, p.y * 13.0, p.z * 10.0);
    vec3 w = nua(q * 0.7 + vec3(0.0, -t * 0.45, 0.0)) - 0.5;
    vec3 n = nua(q + 1.5 * w + vec3(0.0, -t * 0.80, 0.0)), m = nua(q * 1.9 + 1.2 * w + vec3(1.0, -t * 0.95, 0.0));
    vec3 r = nua(p * 24.0);
    float f = (n.x - 0.5) * 1.5 + 0.5 + (0.03 - p.y - 0.3 * p.z) * 1.4;
    float flamme = sat(f * 4.0 - 2.0), coeur = sat(f * 4.5 - 3.3);
    vec3 fc = ramp4(sat(flamme * 0.55 + coeur * 0.5), hexc(0x04103c), hexc(0x0b46ff), hexc(0x35b8ff), hexc(0xd8fbff));
    float ame = crete(m.y, 0.085);
    ame *= ame * sat(n.z * 2.6 - 0.8);
    axesFace();
    float ar;
    vec3 nn = chanfrein(0.004, 0.6, ar);
    vec3 ardoise = hexc(0x232b3a) * (0.35 + 0.75 * r.x) + decor(refl(nn), 0.55) * (0.04 + 0.12 * ar + 0.3 * fresnel(regard(nn)));
    EM = fc * flamme * (0.62 + 0.14 * sin(t * 2.0 + n.x * 9.0)) + hexc(0x74e2ff) * ame * 0.60;
    return mix(ardoise, fc * 0.45, flamme) * mix(1.0, RELIEF, 0.45);
}
#endif

#if CAMO_ID == 34
// ------------------------------------------------------------------ 34 Bioluminescence : fonds marins, organismes qui s'allument par vagues, réseau de veines
vec3 camo(vec3 p) {
    float t = CamoTime;
    vec3 q = p * vec3(8.0, 13.0, 13.0);
    vec3 w = nuad(q * 0.5 + vec3(t * 0.04, -t * 0.03, 0.0)) - 0.5;
    vec3 n = nua(q * 0.9 + 1.2 * w), g = nua(q * 3.1 + vec3(0.0, t * 0.05, 0.0));
    vec3 c = cel(q * 2.0 + 0.5 * w), d = cel(q * 5.6 + 2.0);
    float vag = 0.5 + 0.5 * sin(p.x * 9.0 + n.y * 5.0 - t * 1.1);
    float vie = sat(0.42 + 0.9 * vag * vag);
    // corps : coeur lumineux, anneau fin ; petits points autour ; veines entre eux
    float r = 0.22 + 0.17 * c.z;
    float corps = sat(1.0 - c.y / r), anneau = sat(1.0 - abs(c.y - r * 1.6) * 24.0) * 0.60;
    float existe = step(0.36, c.z);
    float pt = sat(1.0 - d.y / 0.20) * step(0.55, d.z);
    float veine = crete(n.x, 0.075);
    vec3 teinte = mix(mix(hexc(0x00f5d8), hexc(0x2f86ff), n.z), hexc(0xb060ff), step(0.88, c.z));
    float lum = (corps * corps * 1.7 + anneau) * existe * (0.35 + 0.65 * sin(t * (1.0 + c.z) + c.z * 60.0) * 0.5 + 0.33) + pt * pt * 0.90 + veine * veine * 0.90;
    EM = teinte * lum * vie;
    vec3 fond = mix(hexc(0x01060a), hexc(0x072832), sat(n.x * 1.3 - 0.2)) * (0.6 + 0.8 * g.x);
    return vernis(fond + teinte * lum * vie * 0.15, VN, 0.08, 0.6) * mix(1.0, RELIEF, 0.4);
}
#endif

#if CAMO_ID == 36
// ------------------------------------------------------------------ 36 Singularité : nébuleuse aspirée en spirale, trou noir, anneau de photons, disque brûlant
vec3 camo(vec3 p) {
    float t = CamoTime;
    vec2 d = (p.xy - vec2(-0.05, 0.0)) * vec2(1.0, 2.1);
    float r = length(d) + 1e-4;
    vec2 u = d / r;
    // spirale : l'angle tourne d'autant plus que l'on est près du centre
    float a = 0.8 / (r + 0.08) - t * 0.25;
    float ca = cos(a), sa = sin(a);
    vec2 s = vec2(u.x * ca - u.y * sa, u.x * sa + u.y * ca);
    vec3 n = nua(s * (r * 7.0 + 0.6) + vec2(p.z * 5.0, t * 0.05)), m = nua(s * (r * 16.0 + 1.0) + vec2(4.0, p.z * 9.0));
    float v = (n.x - 0.5) * 1.5 + 0.42 + 0.20 * (m.x - 0.5) + 0.30 * sat(1.0 - r * 4.5);
    vec3 col = ramp5(sat(v), hexc(0x05020f), hexc(0x2a0f66), hexc(0x7a26b8), hexc(0xff7a3a), hexc(0xffe6bc));
    float dis = (r - 0.115) / 0.05, len = (r - 0.073) / max(0.008, PX);
    float disque = 1.0 / (1.0 + dis * dis * dis * dis * 3.0) * (0.55 + 0.45 * sin(3.0 * (atan(u.y, u.x) - t) + n.x * 5.0));
    float anneau = sat(1.0 - abs(len));
    float trou = sat((0.066 - r) / max(0.006, PX) + 0.5);
    vec3 chaud = mix(hexc(0xfff2d2), hexc(0xff6a14), sat((r - 0.08) * 16.0));
    float fil = crete(m.y, 0.06);
    vec2 e = etoiles(vec3(p.xy, p.z), 75.0, 0.11, 0.55);
    EM = (disque * chaud * 0.55 + anneau * vec3(1.0, 0.93, 0.82) * 1.5 + fil * fil * hexc(0x9a5cff) * 0.30 * sat(v * 1.5) + e.x * 0.6) * (1.0 - trou);
    col = mix(col + disque * chaud * 0.35, vec3(0.0), trou);
    return vernis(col, VN, 0.06, 0.7 * (1.0 - trou)) * mix(1.0, RELIEF, 0.3);
}
#endif

#if CAMO_ID == 37
// ------------------------------------------------------------------ 37 Nexus Horizon : nébuleuse violette et bleu électrique, traînées de lumière à grande
// vitesse, horizon noir à halo pulsant
vec3 camo(vec3 p) {
    float t = CamoTime;
    vec3 q = p * 7.0;
    vec3 w = nuad(q * 0.7 + vec3(t * 0.07, -t * 0.05, 0.0)) - 0.5;
    vec3 n = nua(q + 1.6 * w), m = nua(q * 2.2 - 1.2 * w + vec3(-t * 0.10, 1.0, 0.0));
    float v = sat((n.x - 0.5) * 1.6 + 0.42 + 0.18 * (m.x - 0.5));
    vec3 col = ramp5(v, hexc(0x04020f), hexc(0x230c66), hexc(0x5a22d0), hexc(0x2c7dff), hexc(0xa8ecff));
    // traînées : une voie sur six, longueurs et vitesses propres
    float y = (p.y + 0.5 * p.z) * 74.0;
    float voie = floor(y);
    vec3 h = h3(vec2(voie, 4.0));
    float x = fract(p.x * (2.0 + 2.0 * h.y) - t * (0.45 + 0.7 * h.z) + h.z * 7.0);
    float tr = step(0.80, h.x) * x * x * sat((1.0 - x) * 40.0) * sat(1.6 - 3.6 * abs(y - voie - 0.5)) * pres(1.0 / 60.0);
    vec2 d = (p.xy - vec2(0.05, 0.0)) * vec2(1.0, 2.2);
    float r = length(d);
    float trou = sat((0.040 - r) / max(0.005, PX) + 0.5), halo = sat(1.0 - abs(r - 0.047) * 38.0);
    float fil = crete(m.y, 0.055);
    EM = (tr * mix(hexc(0xa6ecff), hexc(0xd894ff), h.y) * 1.3 + halo * halo * hexc(0x92d4ff) * (0.95 + 0.30 * sin(t * 2.0))
        + fil * fil * sat(v * 2.0 - 0.4) * hexc(0x8a6cff) * 0.55) * (1.0 - trou);
    return vernis(mix(col, vec3(0.0), trou), VN, 0.05, 0.8) * mix(1.0, RELIEF, 0.3);
}
#endif

#if CAMO_ID == 38
// ------------------------------------------------------------------ 38 Dark Aether : fumée violette qui tourbillonne, failles rouges incandescentes, braises
vec3 camo(vec3 p) {
    float t = CamoTime;
    vec3 q = p * vec3(6.5, 10.5, 10.5);
    vec3 w = nuad(q * 0.8 + vec3(t * 0.10, -t * 0.08, 0.0)) - 0.5;
    vec3 n = nua(q + 1.9 * w + vec3(0.0, -t * 0.09, 0.0)), m = nua(q * 1.5 + 1.4 * w + vec3(-t * 0.06, 3.0, 0.0));
    float f = sat((n.x - 0.5) * 1.55 + 0.40 + 0.16 * (m.z - 0.5));
    vec3 col = ramp5(f, hexc(0x050109), hexc(0x210839), hexc(0x5d1c96), hexc(0xa650e0), hexc(0xeccbff));
    float faille = crete(m.x, 0.050);
    faille *= faille;
    float lueur = crete(m.x, 0.16) * sat(n.y * 2.0 - 0.5);
    vec3 b = cel(q * 3.0 + vec3(0.0, -t * 0.35, 0.0));
    float braise = sat(1.0 - b.y / 0.16) * step(0.72, b.z) * (0.5 + 0.5 * sin(t * 2.0 + b.z * 90.0));
    col = mix(col, hexc(0xff5a22), faille * 0.8);
    float bord_ = crete(n.x, 0.10);
    EM = hexc(0xff4412) * (faille * 1.0 + lueur * lueur * 0.22) + hexc(0xff6a2a) * braise + hexc(0x9a54ff) * bord_ * bord_ * 0.28;
    return vernis(col, VN, 0.10, 0.6) * mix(1.0, RELIEF, 0.4);
}
#endif

#if CAMO_ID == 39
// ------------------------------------------------------------------ 39 Dark Matter Nucléaire : fumée orange et rouge, taches noires, picots brûlants
vec3 camo(vec3 p) {
    float t = CamoTime * 1.5;
    vec3 q = p * 8.5;
    vec3 w = nuad(q * 0.7 + vec3(t * 0.07, -t * 0.05, 0.0)) - 0.5;
    vec3 n = nua(q + 1.6 * w + vec3(-t * 0.03, 0.0, 0.0)), m = nua(q * 1.8 - 1.1 * w + vec3(2.0, -t * 0.05, 0.0));
    float f = sat((n.x - 0.5) * 1.6 + 0.40 + 0.16 * (m.x - 0.5));
    vec3 col = ramp5(f, hexc(0x0b0200), hexc(0x521000), hexc(0xc23400), hexc(0xff8a14), hexc(0xffe9a8));
    vec3 c = cel(q * 2.2 + vec3(t * 0.12, -t * 0.06, 0.0));
    float rond = sat((0.165 - c.y) * 16.0);
    float tache = rond * step(0.58, c.z), pic = rond * step(c.z, 0.20) * (0.65 + 0.35 * sin(t * 3.0 + c.z * 300.0));
    float fil = crete(m.y, 0.065);
    fil *= fil * sat(n.x * 2.4 - 0.7);
    vec2 e = etoiles(p + vec3(t * 0.002, 0.0, 0.0), 80.0, 0.10, 0.6);
    col = mix(col, hexc(0x060100), tache * 0.95);
    col = mix(col, hexc(0xffe9a8), pic);
    EM = hexc(0xff8420) * fil * 0.75 + hexc(0xffb84a) * pic * 1.0 + col * 0.10 + e.x * hexc(0xffd9a0) * 0.8;
    return vernis(col, VN, 0.08, 0.6) * mix(1.0, RELIEF, 0.35);
}
#endif

#if CAMO_ID == 40
// ------------------------------------------------------------------ 40 Infestation : métal souillé, veines organiques qui rampent, pustules qui battent
vec3 camo(vec3 p) {
    float t = CamoTime;
    vec3 q = p * vec3(7.5, 12.5, 12.5);
    vec3 w = nuad(q * 0.45 + vec3(t * 0.03, 0.0, 0.0)) - 0.5;
    vec3 n = nua(q * 0.9 + 1.2 * w + vec3(-t * 0.05, t * 0.03, 0.0)), m = nua(q * 2.3 + 0.8 * w + vec3(t * 0.06, 0.0, 0.0));
    vec3 c = cel(q * 1.7 + 0.5 * w), g = nua(p * 40.0);
    float etend = sat(0.50 + (w.x + w.y) * 3.4 + 0.25 * sin(t * 0.35 + p.x * 5.0));
    vec3 teinte = mix(spectre(t * 0.08 + 0.25), spectre(t * 0.08 + 0.55), 0.5 + 0.5 * sin(t * 0.9 + w.z * 5.0 + p.x * 2.5));
    float v1 = crete(n.x, 0.075), v2 = crete(m.x, 0.055);
    float veine = max(v1 * v1, v2 * v2 * 0.6);
    float bat = 0.62 + 0.38 * sin(t * 2.2 + c.z * 60.0);
    float pus = sat(1.0 - c.y / 0.26) * step(0.62, c.z);
    axesFace();
    float ar;
    vec3 nn = chanfrein(0.005, 0.5, ar);
    vec3 fer = mix(hexc(0x1d1712), hexc(0x57463a), g.x) * (0.55 + 0.6 * m.y) + decor(refl(nn), 0.55) * (0.035 + 0.10 * ar);
    vec3 chair = mix(hexc(0x120f0d), teinte * 0.34, sat(m.z * 1.6 - 0.3));
    // la zone infestée luit d'elle-même, de plus en plus vers son coeur ; veines et pustules y battent
    EM = teinte * (veine * 1.05 + pus * pus * bat * 1.2 + 0.30 * etend * m.z) * etend;
    return mix(fer, chair, etend * 0.75) * mix(1.0, RELIEF, 0.5) + teinte * pus * etend * 0.12;
}
#endif

#if CAMO_ID == 45
// ------------------------------------------------------------------ 45 Glitch : écran brisé : blocs de données, lignes décalées, couleurs séparées, balayage
vec3 camo(vec3 p) {
    float t = CamoTime;
    vec2 u = vec2(p.x, p.y + 0.8 * p.z);
    float cran = floor(t * 9.0);
    // bandes qui sautent sur le côté par à-coups
    float rang = floor(u.y * 34.0);
    float sa = h1(vec2(floor(rang * 0.34), cran));
    u.x += (sa > 0.82 ? (sa - 0.91) * 0.5 : 0.0);
    vec2 g = u * vec2(24.0, 50.0), c = floor(g), f = g - c;
    vec3 h = h3(c), k = h3(vec2(floor(c.x * 0.25), c.y) + 40.0);
    float vie = h1(c + floor(t * (1.0 + 3.0 * h.x)) * 7.0);
    // caractères faits de pixels
    vec2 px = floor(f * vec2(5.0, 6.0));
    float car = step(0.5, h1(px + c * 7.0 + floor(vie * 4.0))) * step(px.x, 3.5) * step(px.y, 4.5) * pres(1.0 / 42.0);
    float bloc = step(0.86, vie);
    vec3 cy = hexc(0x16f0ff), ma = hexc(0xff2ad0);
    vec3 lc = k.x < 0.5 ? cy : ma;
    float ligne = 0.80 + 0.20 * sin((p.y + p.z) * 900.0 + t * 20.0) * pres(1.0 / 140.0);
    float bal = fract(t * 0.25) * 1.5 - 0.25 - (p.x + 0.5);
    float b = sat(1.0 - abs(bal) * 36.0);
    vec3 col = mix(hexc(0x0d1224), hexc(0x262f56), k.y) + lc * car * 0.16;
    // bloc allumé : bords rouge et bleu séparés
    col = mix(col, lc * 0.45, bloc * 0.9);
    EM = (lc * (car * (0.10 + 0.62 * step(0.72, k.z)) + bloc * 0.62) + bloc * vec3(step(f.x, 0.12), 0.0, step(0.88, f.x)) * 0.4 + cy * b * b * 0.75) * ligne;
    return vernis(col * ligne, VN, 0.10, 0.7) * mix(1.0, RELIEF, 0.4);
}
#endif

#if CAMO_ID == 46
// ------------------------------------------------------------------ 46 Souffle du dragon : laque cramoisie à écailles, langues de feu qui filent vers la bouche
vec3 camo(vec3 p) {
    float t = CamoTime;
    vec3 q = vec3(p.x * 5.2 - t * 0.95, p.y * 11.0, p.z * 9.0);
    vec3 w = nua(q * vec3(0.7, 0.8, 0.8) + vec3(0.0, t * 0.12, 0.0)) - 0.5;
    vec3 n = nua(q + 1.5 * w), m = nua(q * 2.1 + 1.2 * w + vec3(-t * 0.6, 0.0, 0.0));
    float large = nua(vec2(p.x * 2.2 - t * 0.33, p.y * 5.0 + 3.0)).z;
    float f = (n.x - 0.5) * 1.6 + 0.24 + 0.55 * (large - 0.5) * 2.0 + 0.20 * p.x + 0.16 * (m.x - 0.5);
    float flamme = sat(f * 2.2 - 0.55);
    vec3 fc = feu(sat(flamme * 0.72));
    // écailles du dragon sous la laque, en quinconce
    vec2 e = planFace(p) * vec2(34.0, 52.0);
    e.y += 0.5 * mod(floor(e.x), 2.0);
    vec2 r = fract(e) - 0.5;
    // losange arrondi, pointe vers la crosse : la rangée d'avant passe dessus
    float dp = abs(r.y) + max(-r.x, 0.0) * 0.9 - 0.42;
    float bomb = pres(1.0 / 40.0);
    float ec = sat(dp * 7.0 + 0.7);
    r = vec2(r.x + 0.25, r.y * (1.0 + ec));
    axesFace();
    vec3 nn = normalize(VN + (TU * r.x + TV * r.y) * 0.55 * bomb);
    vec3 laque = mix(hexc(0x2a0206), hexc(0x7a0a12), 0.4 + 0.5 * m.y) * (1.0 - 0.62 * ec * bomb);
    laque = vernis(laque, nn, 0.12, 1.0) + decor(refl(nn), 0.30) * hexc(0xffb060) * 0.10;
    float al = sat(flamme * 1.5);
    EM = fc * al * (0.62 + 0.10 * sin(t * 9.0 + n.x * 14.0)) + hexc(0xff5a10) * sat(f * 2.2 - 0.1) * 0.10;
    return mix(laque, fc * 0.55, al) * mix(1.0, RELIEF, 0.4);
}
#endif

#if CAMO_ID == 47
// ------------------------------------------------------------------ 47 Circuit néon : carte électronique, pistes cuivrées continues, pastilles, impulsions
vec3 camo(vec3 p) {
    float t = CamoTime;
    vec2 u = planFace(p) * 30.0;
    vec2 c = floor(u), f = u - c - 0.5;
    vec3 h = h3(c);
    // tuiles raccordées : chaque bord porte une piste en son milieu ; droites qui se croisent, ou deux coudes à 45 degrés
    float px = PX * 30.0 * 0.7;
    vec2 g = h.x < 0.5 ? f : vec2(-f.x, f.y);
    float coude = min(abs(abs(g.x + g.y) - 0.5) * 0.7071, 9.0);
    float droit = min(abs(f.x), abs(f.y));
    float d = h.y < 0.62 ? coude : droit;
    float s = h.y < 0.62 ? (g.x - g.y) * 0.5 + (g.x + g.y > 0.0 ? 0.5 : 0.0) : (abs(f.x) < abs(f.y) ? f.y : f.x);
    float pastille = length(f);
    float ron = h.z > 0.80 && h.y >= 0.62 ? 1.0 : 0.0;
    float dp = ron > 0.5 ? abs(pastille - 0.17) : 9.0;
    float piste = sat((0.055 - d) / max(px, 0.02) + 0.5) * (ron > 0.5 ? step(0.17, pastille) : 1.0);
    float anneau = sat((0.055 - dp) / max(px, 0.02) + 0.5);
    float vis = pres(1.0 / 30.0);
    float met = max(piste, anneau) * vis;
    // impulsion qui court le long de l'arme, chaque quartier à son rythme
    float zone = h1(floor(c * 0.25));
    float x = fract((c.x + c.y * 0.35 + s) * 0.055 - t * 0.35 + zone);
    float imp = x * x;
    imp *= imp * imp * sat((1.0 - x) * 12.0);
    vec3 carte = mix(hexc(0x04140d), hexc(0x0d3322), nua(p * 22.0).x) * (0.85 + 0.3 * h.x);
    axesFace();
    vec3 cuivre = metal(normalize(VN + (TU * f.x + TV * f.y) * 0.3), hexc(0x55d8a0), 0.35);
    vec3 lum = hexc(0x2dffb8);
    EM = lum * (met * (0.10 + 1.05 * imp) + sat(1.0 - min(d, dp) * 5.0) * imp * 0.28 * vis);
    return mix(vernis(carte, VN, 0.15, 0.7), cuivre * 0.8, met) * mix(1.0, RELIEF, 0.45);
}
#endif

#if CAMO_ID == 70
// ------------------------------------------------------------------ 70 Tempête : ciel d'orage qui défile, éclairs qui zèbrent l'arme et allument les nuages
vec3 camo(vec3 p) {
    float t = CamoTime;
    vec3 q = p * vec3(5.2, 9.0, 9.0);
    vec3 w = nua(q * 0.7 + vec3(-t * 0.09, 0.0, 0.0)) - 0.5;
    vec3 n = nua(q + 1.6 * w + vec3(-t * 0.13, t * 0.01, 0.0)), m = nua(q * 2.4 + 1.2 * w + vec3(-t * 0.20, 2.0, 0.0));
    float nuage = sat((n.x - 0.5) * 1.5 + 0.48 + 0.24 * (m.x - 0.5));
    vec3 col = ramp4(nuage, hexc(0x0a0e18), hexc(0x222c42), hexc(0x55658a), hexc(0xaab8d6));
    // deux orages décalés : à chaque passage un endroit, une forme et un double éclat
    vec2 cyc = t * vec2(0.55, 0.42) + vec2(0.0, 0.5), k = floor(cyc), ph = cyc - k;
    vec2 ec = step(ph, vec2(0.16)) * (0.45 + 0.55 * step(vec2(0.5), fract(ph * 25.0)));
    vec2 x0 = vec2(h1(vec2(k.x, 3.0)), h1(vec2(k.y, 8.0))) * 0.8 - 0.4;
    vec2 lieu = clamp(1.0 - abs(p.x - x0) * 3.6, 0.0, 1.0);
    vec3 b = nua(vec2(p.x * 3.0, (p.y + p.z) * 12.0) + k.x * 2.7), b2 = nua(vec2(p.x * 3.0, (p.y - p.z) * 12.0) + k.y * 3.9 + 5.0);
    vec2 arc = clamp(1.0 - abs(vec2(b.x, b2.y) - 0.5) * 24.0, 0.0, 1.0);
    vec2 e = ec * lieu;
    float lum = e.x + e.y;
    float eclair = dot(arc * arc, e);
    col += nuage * lum * hexc(0x9fb8ff) * 0.45;
    EM = eclair * hexc(0xe2ecff) * 1.7 + nuage * nuage * lum * 0.16 * hexc(0x9fb8ff) + hexc(0x4a68d8) * 0.05 * sat(nuage * 2.0 - 1.0);
    return vernis(col, VN, 0.12, 0.7) * mix(1.0, RELIEF, 0.4);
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

#if CAMO_ID == 1
// ------------------------------------------------------------------ 1 Or : or jaune poli façon Call of Duty ; reflets francs du décor, liés au monde,
// arêtes chanfreinées qui brillent, micro-rayures dans le sens de l'arme, gravures d'origine
vec3 camo(vec3 p) {
    NO_SHADE = 0.55;
    axesFace();
    float ar;
    vec3 n = ondule(chanfrein(0.0034, 0.30, ar), 2.1, 0.42);
    vec3 r = refl(n);
    vec3 e = decor(r, 0.07) * 0.66 + decor(r, mix(0.6, 0.45, LARGE)) * 0.44;
    float raie = nua(vec2(p.x * 5.0, (p.y + p.z * 0.8) * 190.0)).x;
    e *= 1.02 + 0.16 * raie + 0.40 * LARGE * fresnel(regard(n)) + 0.10 * ar;
    EM = vec3(0.0);
    // éclats adoucis : le soleil reste doré, jamais une plage blanche
    return rampeOr(e - 0.55 * max(e - 0.75, vec3(0.0))) * reliefMetal(0.8);
}
#endif

#if CAMO_ID == 44
// ------------------------------------------------------------------ 44 Chrome liquide : mercure qui coule vers la bouche ; houle lente, vaguelettes, miroir
vec3 camo(vec3 p) {
    float t = CamoTime;
    NO_SHADE = 0.65;
    axesFace();
    vec3 q = p * vec3(2.6, 7.0, 7.0);
    vec3 w = nuad(q * 0.8 + vec3(-t * 0.12, 0.0, 0.0)) - 0.5;
    vec3 a = nuad(q * 1.2 + 1.5 * w + vec3(-t * 0.24, t * 0.02, 0.0)) - 0.5;
    vec3 b = nuad(q * 3.4 + 2.0 * w + vec3(-t * 0.55, 0.0, 0.0)) - 0.5;
    vec2 s = a.xy * 2.1 + b.xy * 0.55;
    vec3 n = normalize(VN + TU * s.x + TV * s.y);
    vec3 r = refl(n);
    float f = fresnel(regard(n));
    vec3 e = decor(r, mix(0.6, 0.03, LARGE));
    // légère irisation (film d'huile) au creux des coulées
    vec3 ir = iris(a.z * 2.0 + r.y * 0.4 + t * 0.03);
    vec3 col = min(e, vec3(1.5)) * (0.80 + 0.12 * f) + vec3(0.085, 0.095, 0.120);
    col *= mix(vec3(1.0), 0.72 + 0.62 * ir, sat(0.42 - abs(a.x) * 2.4));
    return ton(col * vec3(0.95, 0.97, 1.0)) * reliefMetal(0.7);
}
#endif

#if CAMO_ID == 43
// ------------------------------------------------------------------ 43 Obsidienne : verre volcanique noir taillé en éclats, ondes concentriques, arêtes vives,
// reflet violet profond de biais, paillettes prises dans la masse
vec3 camo(vec3 p) {
    float t = CamoTime;
    NO_SHADE = 0.4;
    axesFace();
    vec3 q = p * vec3(6.5, 10.5, 10.5);
    vec3 c = cel(q);
    vec3 h = celh(q, 3.0);
    float onde = sin(c.y * 22.0 + h.x * 6.0) * 0.09 * pres(0.012);
    vec2 s = (h.xy - 0.5) * 0.85 + (h.yz - 0.5) * (c.y * 0.9 + onde);
    vec3 n = normalize(VN + TU * s.x + TV * s.y);
    float ndv = regard(n), f = 0.34 + 0.60 * LARGE * fresnel(ndv);
    vec3 e = min(decor(refl(n), 0.05), vec3(1.15));
    vec3 d = nua(p * vec3(5.0, 8.0, 8.0));
    vec3 col = mix(hexc(0x050308), hexc(0x1c1030), d.x * d.x * 1.4);
    // le gris du décor s'efface, ses panneaux et son horizon restent
    col += ton(e * e * 0.80) * f * vec3(0.93, 0.90, 1.0) + hexc(0x6a34c0) * (1.0 - ndv) * (0.25 + 0.75 * h.y) * 0.34;
    float arete = trait(c.x, 0.016, PX * 8.0), lisere = sat(1.0 - c.x * 9.0);
    col += (arete * 0.55 + lisere * lisere * 0.16) * hexc(0xb48cff) * (0.35 + 0.65 * min(lum3(e), 1.2));
    vec2 pa = etoiles(p + 0.21, 120.0, 0.11, 0.80);
    EM = hexc(0xa86cff) * pa.x * (0.30 + 0.30 * sin(t * 1.3 + pa.y * 90.0));
    return col * reliefMetal(0.8);
}
#endif

#if CAMO_ID == 41
// ------------------------------------------------------------------ 41 Damascus : acier feuilleté forgé, couches fines qui ondulent autour des noeuds, gravées à
// l'acide (couches claires polies, sombres mates) ; de près, couches fines ; de loin, deux fois et demie plus larges
float couches(float v, float fw, float f) {
    return mix(0.5, sat((abs(fract(v * f) - 0.5) * 2.0 - 0.46) / max(fw * f * 1.6, 0.14) + 0.5), sat(1.5 - fw * f * 1.6));
}

vec3 camo(vec3 p) {
    NO_SHADE = 0.35;
    axesFace();
    float ar;
    vec3 n = chanfrein(0.0045, 0.7, ar);
    vec3 a = nuad(p * vec3(3.6, 7.5, 7.5)), b = nua(p * vec3(9.0, 18.0, 18.0) + 2.0);
    // couches : lignes de niveau d'un relief lent ; noeuds : le relief se referme sur lui-même
    float v = (p.y + 0.7 * p.z) * 9.0 + p.x * 3.4 + (a.x - 0.5) * 7.5 + (b.y - 0.5) * 0.9 + (a.y - 0.5) * 3.0;
    float fw = fwidth(v), fines = sat(1.9 - fw * 17.6);
    float nuance = 0.82 + 0.36 * h1(vec2(floor(v * 8.0), 6.0)), claire = mix(couches(v, fw, 3.2), couches(v, fw, 8.0), fines);
    vec3 e = decor(refl(n), 0.30) * 0.6 + decor(refl(normalize(n + TV * 0.16)), 0.5) * 0.4;
    float brosse = 0.86 + 0.28 * nua(vec2(p.x * 9.0, (p.y + p.z) * 230.0)).x;
    e = min(e, vec3(1.0));
    vec3 acier = hexc(0xc6ccd4) * (0.20 + 0.70 * e) * brosse * mix(1.0, nuance, fines), noir = hexc(0x6a707c) * (0.20 + 0.56 * e);
    return ton(mix(noir, acier, claire) * (1.0 + 0.5 * ar)) * reliefMetal(0.7);
}
#endif

#if CAMO_ID == 42
// ------------------------------------------------------------------ 42 Atomique : laque nacrée à plusieurs couches, rouge, magenta et orange selon l'angle,
// paillettes métalliques
vec3 camo(vec3 p) {
    float t = CamoTime;
    NO_SHADE = 0.35;
    axesFace();
    float ar;
    vec3 n = ondule(chanfrein(0.0045, 0.6, ar), 2.2, 0.30);
    vec3 r = refl(n);
    float ndv = regard(n);
    vec3 a = nuad(p * vec3(4.5, 7.5, 7.5) + vec3(t * 0.03, 0.0, 0.0));
    float h = 0.52 + 1.15 * (a.x - 0.5) + 0.38 * r.y + 0.26 * r.x + 0.45 * (0.6 - ndv) + 0.05 * sin(t * 0.4);
    vec3 col = ramp6(sat(h), hexc(0x5c0070), hexc(0xc400a4), hexc(0xf0064e), hexc(0xff2410), hexc(0xff7c10), hexc(0xffcf3c));
    vec3 e = decor(r, 0.40);
    col *= 0.42 + 0.76 * lum3(e);
    // paillettes : chacune a son angle
    vec3 g = cel(p * 105.0);
    float al = fract(g.z * 7.0 + dot(r, vec3(2.3, 3.1, 1.7)));
    col += col * step(0.86, al) * sat(1.0 - g.y * 2.2) * pres(0.004) * 1.6;
    return vernis(col, n, 0.05, 1.0) * reliefMetal(0.6);
}
#endif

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

#if CAMO_ID == 35 || CAMO_ID == 49
vec3 camo(vec3 p) {
    NO_SHADE = 0.35;
    axesFace();
    float ar;
    vec3 n = ondule(chanfrein(0.0045, 0.6, ar), 2.0, 0.16);
    vec3 pf = profondeur() * 0.35;
    vec3 q = p * vec3(4.6, 8.4, 8.4);
#if CAMO_ID == 35
    // 35 Genesis : émeraude profonde
    vec3 col = gemme(q + vec3(7.1, 3.9, 0.0), pf, n, hexc(0x001e0b), hexc(0x007a30), hexc(0x10d860), hexc(0xb4ffcc), 0.12);
#else
    // 49 Améthyste
    vec3 col = gemme(q + vec3(19.3, 8.7, 0.0), pf, n, hexc(0x14002a), hexc(0x4f15a4), hexc(0xa850ff), hexc(0xe8ccff), 0.12);
#endif
    return col * reliefMetal(0.55);
}
#endif

#if CAMO_ID == 11
// ------------------------------------------------------------------ 11 Ice : arme prise dans la glace bleue : métal sombre dessous, fêlures blanches en
// profondeur, givre en fougères sur le dessus, cristaux qui scintillent
vec3 camo(vec3 p) {
    float t = CamoTime;
    NO_SHADE = 0.2;
    axesFace();
    vec3 pf = profondeur();
    vec3 q = p * vec3(7.0, 11.5, 11.5);
    vec3 a = nua(q * 0.8), b = nua(q * 3.1 + 5.0), d = nua(q * 1.1 + pf * 0.16 + 9.0);
    vec3 c = cel(q * 0.9 + pf * 0.09 + (d - 0.5) * 0.9);
    float haut = sat((IViewRotMat * VN).y);
    float givre = sat((a.x - 0.5) * 3.2 + 0.30 + 0.45 * haut + 0.5 * (b.x - 0.5));
    vec3 col = mix(hexc(0x06121f), hexc(0x2d79b0), sat(d.x * 1.5 - 0.25)) * (0.7 + 0.5 * d.y);
    float fel = trait(c.x, 0.012, PX * 8.0) + 0.35 * sat(1.0 - c.x * 9.0) * d.z;
    col += hexc(0xbfe8ff) * fel * 0.50;
    float foug = crete(b.y, 0.09);
    foug *= foug;
    vec3 blanc = mix(hexc(0xa8d4ee), hexc(0xf6fdff), b.z);
    col = mix(col, blanc, givre * (0.55 + 0.35 * b.x));
    col += foug * (0.12 + 0.34 * givre) * hexc(0xe6f7ff);
    vec3 r = refl(normalize(VN + (TU * (b.x - 0.5) + TV * (b.y - 0.5)) * 0.5 * givre));
    col = col * 0.92 + ton(decor(r, 0.06 + 0.45 * givre)) * (0.06 + 0.5 * LARGE * fresnel(NDV));
    vec2 s = etoiles(p, 110.0, 0.12, 0.70);
    float sc = sin(t * 2.0 + s.y * 200.0) * 0.5 + 0.5;
    EM = s.x * sc * sc * (0.35 + givre) * vec3(0.9, 0.97, 1.0) + hexc(0x2a80c0) * 0.05 * (1.0 - givre);
    return col * mix(1.0, RELIEF, 0.5);
}
#endif

#if CAMO_ID == 71
// ------------------------------------------------------------------ 71 Black Ice (épique) : glace blanc-bleu très claire, plaques de givre en relief, poudre,
// cristaux qui scintillent
vec3 camo(vec3 p) {
    float t = CamoTime;
    NO_SHADE = 0.15;
    axesFace();
    vec3 pf = profondeur();
    vec3 q = p * vec3(8.0, 13.0, 13.0);
    vec3 a = nua(q * 0.75 + pf * 0.10), b = nua(q * 4.2 + 3.0), c = cel(q * 1.05 + (a - 0.5) * 1.1);
    vec3 col = mix(hexc(0x7fb9d2), hexc(0xe6f4fa), sat(a.x * 1.9 - 0.45));
    col = mix(col, hexc(0x4c93b8), sat(a.y * 3.0 - 1.75) * 0.65);
    float plaque = step(0.35, c.z) * sat(c.x * 3.6);
    col = mix(col, mix(hexc(0xeaf7fc), vec3(1.0), c.z), plaque * 0.42);
    col = mix(col, hexc(0x5fa6c6), trait(c.x, 0.016, PX * 8.0) * 0.45);
    float poudre = sat((b.x - 0.56) * 6.0), foug = crete(b.y, 0.06);
    col = mix(col, vec3(1.0), poudre * 0.55);
    col = mix(col, hexc(0xf6fdff), foug * foug * 0.45);
    // relief des plaques et du givre
    vec2 s = (vec2(fract(c.z * 7.0), fract(c.z * 13.0)) - 0.5) * 0.34 + (b.xz - 0.5) * 0.35 * (0.4 + poudre);
    vec3 n = normalize(VN + TU * s.x + TV * s.y);
    vec3 r = refl(n);
    col = col * (0.80 + 0.30 * n.y) + ton(decor(r, 0.18 + 0.3 * poudre)) * (0.07 + 0.45 * LARGE * fresnel(regard(n)));
    vec2 e = etoiles(p + 0.11, 125.0, 0.12, 0.72);
    float sc = sin(t * 2.0 + e.y * 200.0) * 0.5 + 0.5;
    EM = e.x * sc * sc * vec3(0.95, 1.0, 1.0) + col * 0.05;
    return col * mix(1.0, RELIEF, 0.45);
}
#endif

#if CAMO_ID == 5 || CAMO_ID == 84
// ------------------------------------------------------------------ pavé de pierres taille brillant (Diamant, Rubis) : réseau hexagonal serré ; chaque pierre a sa
// table, sa couronne à facettes, son orientation et son éclat ; serti creux, griffes rondes entre trois pierres.
// Trois niveaux selon la taille d'une pierre à l'écran : facettes (plus de 15 pixels), pierre bombée qui s'allume d'un bloc
// (plus de 3 pixels), puis teinte moyenne : jamais de grain d'un pixel à l'autre
vec2 GEM = vec2(0.0);          // écart au centre de la pierre (rayon 1)
vec3 HASARD = vec3(0.0);       // hasards de la pierre
vec3 RV = vec3(0.0);           // reflet sur la face
float DANS = 0.0, NET = 0.0, FIN = 0.0, TABLE = 0.0, ARETE = 0.0, ECLAT = 0.0, GRIFFE = 0.0, ETOILE = 0.0, LUM = 0.0;

float TAILLE = 1.0;

void pave(float ech, float rayon, float seuil) {
    float t = CamoTime;
    vec2 u = repereMotif() * ech, id;
    float px = PX * 0.707 * ech;                              // un pixel, en pierres
    FIN = sat(1.35 - px * 3.6);
    NET = sat((seuil - px) * 34.0);
    vec2 g = reseau(u, id);
    vec3 h = h3(id);
    HASARD = h;
    vec2 q = g / rayon;
    GEM = q;
    float r2 = dot(q, q), r = sqrt(r2);
    // facettes : orientation de la pierre, puis repli sur un huitième de tour (32 facettes sans angle ni sinus)
    vec2 o = h.xy - 0.5;
    o *= inversesqrt(dot(o, o) + 1e-4);
    // la table dépasse du serti : les facettes glissent un peu avec l'angle
    vec2 f = q - vec2(dot(OEIL, TU), dot(OEIL, TV)) * (0.22 / max(NDV, 0.4));
    vec2 a = vec2(o.x * f.x + o.y * f.y, o.x * f.y - o.y * f.x);
    vec2 s = vec2(a.x < 0.0 ? -1.0 : 1.0, a.y < 0.0 ? -1.0 : 1.0);
    a = abs(a);
    bool e = a.y > a.x;
    a = e ? a.yx : a;
    float oct = a.x * 0.9239 + a.y * 0.3827;                  // table octogonale
    bool dehors = r2 > 0.50, demi = a.y > a.x * 0.4142;
    float aa = px / rayon;
    TABLE = sat((0.46 - oct) / max(aa, 0.03) + 0.5);
    vec2 d = dehors ? (demi ? vec2(0.873, 0.583) : vec2(1.03, 0.205)) : vec2(0.573, 0.237);
    ARETE = min(abs(oct - 0.46), min(a.y, dehors ? abs(a.y - a.x * 0.4142) : a.x - a.y));
    float n = (s.x > 0.0 ? 1.0 : 0.0) + (s.y > 0.0 ? 2.0 : 0.0) + (e ? 4.0 : 0.0) + (dehors ? (demi ? 16.0 : 8.0) : 0.0);
    d = (e ? d.yx : d) * s * (1.0 - TABLE);
    d = vec2(o.x * d.x - o.y * d.y, o.x * d.y + o.y * d.x);
    // normale : facette de près, pierre penchée au hasard et bombée de plus loin
    vec2 pt = mix((h.xy - 0.5) * 0.55 + q * 0.35, d, NET) * FIN;
    vec3 rf = refl(normalize(VN + TU * pt.x + TV * pt.y));
    RV = refl(VN);
    LUM = min(lum3(decor(rf, mix(0.30, 0.05, NET))), 1.8);
    // éclat : une facette (ou la pierre) s'allume ou s'éteint selon l'angle
    const vec3 K = vec3(2.9, 2.1, 2.5);
    ECLAT = fract(h.z + t * 0.045 + mix(dot(RV, K), dot(rf, K) + n * 0.618 * (1.0 - TABLE), step(0.5, NET)));
    DANS = sat((1.0 - r) * rayon / max(px, 0.02) + 0.5);
    // de plus loin, taille en deux tons : table claire, couronne moitié éclairée, moitié sombre
    TAILLE = mix(0.30 + 0.62 * sat(dot(q, o) * 2.2 + 0.5), 1.0, sat(1.45 - r2 * 3.4));
    // griffes
    vec2 ga = abs(g), k = ga.y > ga.x * 1.7320508 ? vec2(0.0, 0.57735) : vec2(0.5, 0.288675);
    vec2 b = (ga - k) * 10.5;
    GRIFFE = sat((1.0 - dot(b, b)) * 1.8) * sat(1.7 - px * 9.0) * (0.35 + 0.75 * sat(dot(b, vec2(-0.5, 0.7)) * (g.y < 0.0 ? -1.0 : 1.0) + 0.3));
    // éclats en étoile : quelques pierres s'allument un instant
    float tw = sat(sin(t * 1.6 + h.x * 60.0 + dot(rf, vec3(4.0))) * 5.0 - 3.7) * step(0.86, h.y) * FIN;
    vec2 st = abs(g) * 2.0;
    ETOILE = tw * (sat(1.0 - st.x * st.y * 60.0) * sat(1.0 - max(st.x, st.y)) + sat(1.0 - r * 2.2));
}

// le pavé couvre les codes 1 (corps) et 0.94 (carcasse), pas 0.97 et 0.985 (petites pièces, poignées)
bool pavee() {
#ifdef PAVE_SEUL
    return true;
#endif
    return PART > 0.9925 || PART > 0.9 && PART < 0.955;
}
#endif

#if CAMO_ID == 5
// ------------------------------------------------------------------ 5 Diamant façon Call of Duty : tout le corps (carcasse, garde-main, crosse, rails) pavé de
// petits diamants blancs sertis d'or blanc ; canon, chargeur, poignée et petites pièces en or jaune poli
vec3 camo(vec3 p) {
    NO_SHADE = 0.5;
    if (pavee()) {
        pave(150.0, 0.46, 0.128);
        float r2 = dot(GEM, GEM);
        float feuP = sat(abs(ECLAT - 0.5) * 8.0 - 1.2);
        // de près : table claire, couronne qui alterne facettes blanches et sombres ; de plus loin : coeur blanc, bord gris
        float clair = mix(TAILLE * (0.66 + 0.50 * feuP), mix(0.30 + 0.70 * feuP, 0.78 + 0.22 * feuP, TABLE), NET);
        vec3 pierre = mix(mix(hexc(0x2c333f), hexc(0x4c5666), NET), vec3(1.0), clair) * (0.92 + 0.36 * LUM);
        // feu : couleurs du spectre dans une partie des éclats
        pierre = mix(pierre, pierre * (0.45 + 1.10 * spectre(ECLAT * 2.0 + HASARD.x)), step(0.62, fract(HASARD.x * 7.0 + ECLAT * 3.0)) * mix(0.10, 0.50 * (1.0 - TABLE), NET));
        pierre *= 1.0 - 0.20 * NET * sat(1.0 - ARETE * 26.0);
        vec3 orB = ton(decor(RV, 0.35)) * vec3(0.86, 0.87, 0.90);
        vec3 serti = orB * mix(0.24, 0.34, NET) + GRIFFE * (orB * 0.8 + 0.15);
        vec3 col = mix(serti, pierre * (1.0 - 0.40 * sat(r2 * 4.0 - 3.0)), DANS);
        // de loin : argent scintillant
        vec3 loin = mix(orB * 0.7, vec3(0.90, 0.92, 0.97), 0.70) * (0.84 + 0.30 * HASARD.z);
        EM = (pierre * 0.16 * DANS + vec3(1.0, 0.98, 0.94) * ETOILE * 1.2) * FIN;
        return mix(loin, col, FIN);
    }
    axesFace();
    float ar;
    vec3 n = ondule(chanfrein(0.0034, 0.30, ar), 2.6, 0.24);
    vec3 r = refl(n);
    return rampeOr(decor(r, 0.07) * 0.70 + decor(r, 0.45) * (0.42 + 0.3 * ar)) * reliefMetal(0.6);
}
#endif

#if CAMO_ID == 84
// ------------------------------------------------------------------ 84 Rubis : frère du Diamant : corps pavé de rubis sertis d'or noir ; canon, chargeur, poignée
// et petites pièces en or noir poli. Les rubis rougeoient un peu à l'ombre (fluorescence)
vec3 orNoir(vec3 n, float rugo) {
    vec3 e = decor(refl(n), rugo);
    return hexc(0x0f0a08) + ton(e * (0.35 + 0.65 * e)) * vec3(1.0, 0.86, 0.72) * (0.26 + 0.60 * LARGE * fresnel(regard(n)));
}

vec3 camo(vec3 p) {
    NO_SHADE = 0.5;
    if (pavee()) {
        pave(88.0, 0.47, 0.110);
        float r2 = dot(GEM, GEM);
        float vie = sat(abs(ECLAT - 0.5) * 4.6 - 0.70);
        // chaque pierre va du grenat presque noir au rouge vif puis au rose, selon l'angle
        float v = mix((0.10 + 0.50 * vie) * TAILLE + 0.09, 0.08 + 0.62 * vie + 0.14 * TABLE, NET) + 0.15 * (LUM - 0.45);
        vec3 pierre = ramp5(sat(v), hexc(0x1c0004), hexc(0x7a0014), hexc(0xd80c28), hexc(0xff4a64), hexc(0xffdfe4));
        pierre *= 1.0 - 0.32 * NET * sat(1.0 - ARETE * 26.0);
        vec3 e = decor(RV, 0.30), orN = hexc(0x0f0a08) + e * vec3(0.22, 0.19, 0.16);
        vec3 serti = orN * 0.55 + GRIFFE * vec3(0.34, 0.28, 0.22);
        vec3 col = mix(serti, pierre * (1.0 - 0.45 * sat(r2 * 4.0 - 3.0)), DANS);
        vec3 loin = mix(orN, hexc(0xb80c28) * (0.60 + 0.75 * HASARD.z), 0.80);
        EM = (pierre * 0.20 * DANS + vec3(1.0, 0.86, 0.90) * ETOILE * 1.2) * FIN;
        return mix(loin, col, FIN);
    }
    axesFace();
    float ar;
    vec3 n = ondule(chanfrein(0.0034, 0.30, ar), 2.6, 0.24);
    return (orNoir(n, 0.08) + hexc(0x4a3626) * ar * 0.5) * reliefMetal(0.6);
}
#endif

// ================================================================== camos de novembre (dessins validés par le propriétaire)
#if CAMO_ID == 80
// ------------------------------------------------------------------ 80 Opale (épique) : corps laiteux translucide ; plages vives (bleu, vert, orange) qui
// s'allument ensemble quand le regard s'y aligne ; nacre et plages un peu sous la surface ; vernis poli
vec3 camo(vec3 p) {
    float t = CamoTime;
    NO_SHADE = 0.3;
    axesFace();
    vec3 pf = profondeur();
    vec3 q = (p + pf * 0.006) * vec3(3.5, 7.0, 7.0);
    vec3 w = nuad(q) - 0.5, a = nua(q * 1.2 + 1.1 * w + 3.0);
    vec3 r = refl(VN);
    float film = a.x * 2.2 + 0.5 * r.y + 0.35 * (1.0 - NDV);
    vec3 lait = mix(hexc(0xcfd9e4), hexc(0xfaf8f3), a.y);
    vec3 col = lait * (0.80 + 0.34 * iris(film));
    // plages d'opale : chacune a son angle, autour d'un champ lent (les voisines s'allument ensemble)
    vec3 c = cel((p + pf * 0.004) * vec3(24.0, 38.0, 38.0) + (a - 0.5) * 2.4);
    float al = c.z * 0.9 + 1.7 * (w.x + w.z) + dot(r, vec3(0.62, 0.55, 0.38)) * 0.9 + t * 0.012;
    float k = abs(fract(al) - 0.5) * 2.0;
    float feuO = sat(k * 4.6 - 2.9) + 0.18 * sat(k * 2.0 - 0.9);
    float zone = sat(nuad(p * vec3(3.0, 5.0, 5.0) + 4.0).y * 3.4 - 1.1);
    vec3 teinte = ramp5(fract(c.z * 5.0 + al * 0.6), hexc(0x2f4bff), hexc(0x0cc0ff), hexc(0x22e884), hexc(0xffb42e), hexc(0xff4a2e));
    feuO *= sat(c.x * 14.0) * (0.35 + 0.65 * zone);
    col = mix(col, teinte * 1.08, feuO * 0.90);
    EM = teinte * feuO * 0.20;
    col = vernis(col, VN, 0.05, 0.9) + hexc(0x6f9cff) * (1.0 - NDV) * (1.0 - NDV) * 0.08 * LARGE;
    return col * mix(1.0, RELIEF, 0.35);
}
#endif

#if CAMO_ID == 81
// ------------------------------------------------------------------ 81 Marbre noir (légendaire) : marbre Nero Marquina poli miroir : nuages gris très sombres,
// veines blanches sinueuses à halo laiteux, quelques veines d'or poli où court un éclat
vec3 camo(vec3 p) {
    float t = CamoTime;
    NO_SHADE = 0.45;
    vec3 q = p * vec3(2.4, 4.6, 4.6) + vec3(4.0, 1.0, 0.0);
    vec3 w = nuad(q) - 0.5;
    vec3 a = nuad(p * vec3(3.4, 5.6, 5.6) + 1.5 * w), b = nua(p * vec3(6.0, 9.0, 9.0) + 2.0 * w + 7.0);
    // trois familles de veines : lignes où une phase passe par un entier
    vec3 ph = vec3(dot(p, vec3(6.2, 3.9, 2.2)) + 2.6 * (a.x - 0.5), dot(p, vec3(-4.6, 9.0, 5.4)) + 2.4 * (a.y - 0.5), dot(p, vec3(3.3, -1.6, 1.8)) + 2.2 * (a.z - 0.5));
    ph += vec3(0.42, 0.40, 0.30) * (b - 0.5);
    vec3 k = floor(ph + 0.5), d = abs(ph - k) / pente(ph, 2.5);   // distance à la veine, unités de l'arme
    // elles apparaissent, s'affinent et disparaissent le long de leur cours
    vec3 m = clamp(vec3(b.y, b.z, b.x) * 3.0 - vec3(1.10, 1.15, 0.70), 0.0, 1.0);
    m.z *= step(0.35, h1(vec2(k.z, 5.0)));
    float px = PX * 0.707;
    float v = trait(d.x, 0.0016 * (0.4 + 0.8 * m.x), px) * m.x + 0.8 * trait(d.y, 0.0008, px) * m.y;
    vec3 col = mix(hexc(0x040405), hexc(0x1d1e24), a.y * a.y * 1.3);
    vec3 h = 1.0 / (1.0 + d * vec3(260.0, 420.0, 520.0));
    col += hexc(0xbcb9b2) * (h.x * h.x * m.x * 0.20 + h.y * h.y * m.y * 0.08);
    col = mix(col, hexc(0xf0ede6), sat(v));
    float or_ = trait(d.z, 0.0021, px) * sat(m.z * 1.6);
    axesFace();
    float ar;
    vec3 n = ondule(chanfrein(0.0045, 0.5, ar), 3.0, 0.10);
    vec3 r = refl(n), e = decor(r, 0.04);
    float ec = sin(p.x * 46.0 + p.y * 30.0 + dot(r, vec3(6.0, 4.0, 5.0)) + t * 0.6);
    ec = sat(ec * 3.0 - 2.0);
    vec3 gold = rampeOr(decor(r, 0.25) + 0.35 * ec) * (1.0 + 0.7 * ec);
    col += ton(e * e * 0.55) * (0.055 + 0.55 * LARGE * fresnel(regard(n)) + 0.05 * ar) * (1.0 - or_);
    col = mix(col, gold, or_) + hexc(0xffb43a) * h.z * h.z * m.z * 0.05;
    EM = hexc(0xffc24a) * or_ * (0.08 + 0.55 * ec);
    return col * reliefMetal(0.6);
}
#endif

#if CAMO_ID == 82
// ------------------------------------------------------------------ 82 Patine (rare) : plaques de cuivre vieilli rivetées ; vert-de-gris crayeux dans les creux,
// au bord des joints et en coulures ; cuivre poli là où l'arme s'use
vec3 camo(vec3 p) {
    NO_SHADE = 0.15;
    vec2 uv = repereMotif();
    vec3 q = p * vec3(9.0, 14.5, 14.5);
    vec3 a = nua(q + 3.0), b = nua(q * 3.7 + 6.0);
    // joints des plaques en travers de l'arme, rivets de part et d'autre
    float s = p.x * 8.5 + 0.31, dS = abs(fract(s) - 0.5);
    dS = (0.5 - dS) / 8.5;
    const float SP = 0.0150, RR = 0.0034;
    vec2 o = vec2(fract(s) < 0.5 ? dS - 0.0072 : 0.0072 - dS, (fract(uv.y / SP) - 0.5) * SP);
    float dR = length(o), vis = sat(RR / PX - 1.2);
    float riv = sat((RR - dR) / PX + 0.5) * vis, coll = sat(1.0 - abs(dR - RR * 1.35) / (RR * 0.7)) * (1.0 - riv) * vis;
    float joint = trait(dS, 0.0010, PX);
    // coulures vers le bas de l'arme
    float voie = p.x * 170.0 + p.z * 40.0, kv = floor(voie);
    float hv = h1(vec2(kv, 3.0));
    float coul = sat(1.0 - abs(voie - kv - 0.5) * 3.2) * step(0.62, hv) * sat(a.z * 3.2 - 1.2 - 5.0 * abs(fract(p.y * 5.0 + hv) - 0.5));
    float creux = sat((1.0 - RELIEF) * 2.4 - 0.4);
    float v = a.x + 0.20 * (b.x - 0.5) + 0.16 * creux + 0.30 * sat(1.0 - dS * 160.0);
    float vdg = max(max(sat(v * 6.5 - 3.75), coll * 0.9), coul * 0.85);
    float lis = sat(v * 6.5 - 3.0) * (1.0 - vdg);
    // cuivre : tête de rivet bombée ; poli sur les arêtes, brun marbré ailleurs
    float ar;
    vec3 n = chanfrein(0.0050, 0.7, ar);
    vec2 g = o / RR;
    n = normalize(mix(n, VN * 0.75 + TU * g.x + TV * g.y, riv));
    vec3 r = refl(n);
    float use = max(sat(b.y * 3.2 - 1.75 + ar * 0.9 + 2.0 * sat(RELIEF - 1.15)), riv);
    float L = lum3(decor(r, mix(0.55, 0.20, use)));
    vec3 poli = ramp5(L / (L + 0.55), hexc(0x2a0e05), hexc(0x7d3417), hexc(0xc76a3a), hexc(0xf0a878), hexc(0xffe6d4));
    vec3 terne = mix(hexc(0x26140c), hexc(0x744026), a.y) * (0.55 + 0.6 * L);
    vec3 cuivre = mix(terne, poli, 0.18 + 0.72 * use);
    vec3 vert = ramp4(sat(b.z * 1.3 - 0.1), hexc(0x235f56), hexc(0x3f9180), hexc(0x72bfa4), hexc(0xb2e4cd)) * (0.72 + 0.36 * L);
    vec3 col = mix(cuivre, vert, vdg) * (1.0 - 0.45 * lis);
    col = mix(col, hexc(0x120804), joint * 0.85);
    return col * (0.80 + 0.20 * sat(p.y * 6.0 + 0.7)) * reliefMetal(0.55);
}
#endif

#if CAMO_ID == 83
// ------------------------------------------------------------------ 83 Néon (épique) : noir mat, pistes de néon rose et cyan le long de l'arme, coudes à 45
// degrés, pastilles aux bouts ; les voies respirent, des impulsions de lumière y glissent (boucle de 4 s)
float occupe(vec2 c) {
    return h1(c + 41.0) < 0.60 ? 1.0 : 0.0;
}

vec3 camo(vec3 p) {
    float t = CamoTime;
    NO_SHADE = 0.1;
    const float CL = 0.050, CH = 0.0165;
    vec2 u = repereMotif() / vec2(CL, CH);
    vec2 c = floor(u), f = u - c;
    // une piste passe (ou non) au milieu du bord gauche (g) et du bord droit (d) de la case, de celle du dessus, du dessous
    float g0 = occupe(c), d0 = occupe(c + vec2(1.0, 0.0)), gh = occupe(c + vec2(0.0, 1.0)), dh = occupe(c + vec2(1.0, 1.0));
    float gb = occupe(c - vec2(0.0, 1.0)), db = occupe(c + vec2(1.0, -1.0));
    // coude : la voie s'arrête à droite de cette case et reprend une rangée plus haut (ou plus bas)
    float mont = g0 * (1.0 - d0) * dh * (1.0 - gh), desc = g0 * (1.0 - d0) * db * (1.0 - gb) * (1.0 - mont);
    float montD = d0 * (1.0 - g0) * gb * (1.0 - db), descD = d0 * (1.0 - g0) * gh * (1.0 - dh) * (1.0 - montD);
    vec2 o = vec2((f.x - 0.5) * CL, (f.y - 0.5) * CH);
    bool gauche = f.x < 0.5;
    float la = gauche ? g0 : d0, x = abs(o.x);
    float sens = gauche ? mont - desc : descD - montD;           // coude de cette moitié : +1 vers le haut, -1 vers le bas
    // droite jusqu'au coude, puis 45 degrés vers le bord haut ou bas ; bout libre : pastille
    float yc = sens * max(0.5 * CH - x, 0.0);
    float d = abs(o.y - yc) * (abs(sens) > 0.5 && x < 0.5 * CH ? 0.7071 : 1.0);
    float bout = la * (1.0 - g0 * d0) * (1.0 - abs(sens));
    d = bout > 0.5 && x < 0.0121 ? abs(length(vec2(x - 0.0085, o.y)) - 0.0030) : d;
    d = la > 0.5 ? d : 1.0;
    vec3 rose = hexc(0xff2bd0), cyan = hexc(0x18eaff);
    float quart = h1(floor(vec2(c.x / 3.0, c.y / 3.0)) + 47.0);
    vec3 nc = mix(cyan, rose, sat((quart - 0.5) * 30.0 + 0.5));
    float ph = h1(vec2(c.y, 9.0));
    float souffle = 0.72 + 0.28 * sin(TAU * (t * 0.25 + ph));
    float imp = sat(1.0 - abs(fract(p.x * 3.1 - t * 0.25 + ph) - 0.5) * 9.0);
    float px = PX * 0.8;
    float tube = trait(d, 0.0011, px), coeur = trait(d, 0.0004, px), sillon = trait(d, 0.0026, px) * (1.0 - tube);
    float halo = 1.0 / (1.0 + d * d * 90000.0);
    vec3 col = hexc(0x0e0e12) * (0.85 + 0.30 * nua(p * 50.0).x);
    vec3 r = decor(refl(VN), 0.7);
    col = (col + r * (0.025 + 0.18 * LARGE * fresnel(NDV))) * (1.0 - 0.6 * sillon);
    EM = nc * (tube * (0.55 + 0.45 * souffle + 0.8 * imp) + halo * (0.10 + 0.14 * souffle + 0.24 * imp)) + coeur * (0.35 + 0.5 * imp) * souffle;
    return mix(col, nc * 0.35, tube) * mix(1.0, RELIEF, 0.35);
}
#endif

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

#if CAMO_ID == 85
// ------------------------------------------------------------------ 85 Forge (rare) : acier forgé au marteau (cuvettes qui renvoient chacune le décor), calamine
// bleu-noir par plaques, auréoles de revenu (paille, bronze, pourpre, bleu) là où le métal a chauffé
vec3 camo(vec3 p) {
    NO_SHADE = 0.35;
    vec2 u = repereMotif();
    float h, fin = sat(1.7 - PX * 330.0);
    vec2 d = cuvette(vec2(u.x + 0.3 * u.y, u.y) * 58.0, h);
    vec2 s = d * (0.36 + 0.30 * h) * fin;
    vec3 n = normalize(VN + TU * s.x + TV * s.y);
    vec3 a = nua(p * vec3(7.0, 12.0, 12.0) + 3.0), b = nuad(p * vec3(3.4, 5.0, 5.0) + 8.0);
    // chauffe : grandes auréoles
    float ch = sat((b.x - 0.52) * 4.4 + 0.18 * (a.z - 0.5));
    vec3 revenu = ramp6(ch, vec3(1.0), hexc(0xf6dca0), hexc(0xd8924a), hexc(0xa84a80), hexc(0x4250d0), hexc(0x8ab8ea));
    float creux = sat((1.0 - RELIEF) * 3.0 - 0.5);
    float cal = sat((a.x + 0.16 * creux - 0.60) * 9.0) * (1.0 - sat(ch * 4.0));
    float use = sat((RELIEF - 1.12) * 3.0);
    revenu = mix(revenu, vec3(1.0), use * 0.7);
    vec3 r = refl(n);
    vec3 e = decor(r, 0.14) * 0.62 + decor(r, 0.45) * 0.38;
    vec3 acier = ton(e * (0.62 + 0.3 * LARGE * fresnel(regard(n))) + 0.05) * revenu;
    vec3 calamine = mix(hexc(0x0f1217), hexc(0x2b323c), a.y) * (0.55 + 0.75 * lum3(e));
    vec3 col = mix(acier, calamine, cal * (1.0 - 0.5 * use));
    return col * (1.0 - 0.25 * sat(dot(d, d) * 3.0 - 0.6) * fin) * reliefMetal(0.6);
}
#endif

#if CAMO_ID == 86
// ------------------------------------------------------------------ 86 Or craquelé (épique) : or poli brisé puis recollé : plaques penchées qui s'allument tour à
// tour, joints de laque noire, bords arrondis, quelques plaques mates ou rosées
vec3 camo(vec3 p) {
    NO_SHADE = 0.45;
    axesFace();
    vec3 q = p * vec3(20.0, 27.0, 27.0) + 1.3;
    vec3 c = cel(q), h = celh(q, 11.0);
    vec2 s = (h.xy - 0.5) * 0.62;
    float bo = sat(1.0 - c.x * 9.0) * pres(0.004);              // bord arrondi : le métal plonge vers le joint
    vec3 n = normalize(VN + TU * s.x + TV * s.y);
    vec3 e = min(decor(refl(n), h.z < 0.22 ? 0.34 : mix(0.6, 0.06, LARGE)), vec3(1.05));
    float raie = nua(vec2(p.x * 9.0 + h.x * 7.0, (p.y + p.z * 0.8) * 170.0)).x;
    vec3 gold = rampeOr(e * (0.86 + 0.28 * raie) * (1.0 - 0.35 * bo) + 0.42 * bo * clamp(e * 1.4 - 0.5, 0.0, 1.0));
    gold *= h.y < 0.16 ? vec3(1.06, 0.84, 0.78) : h.y > 0.88 ? vec3(1.04, 1.02, 0.92) : vec3(1.0);
    float joint = trait(c.x, 0.030, PX * 16.0);
    EM = gold * sat(lum3(e) * 0.5 - 0.6) * 0.18 * (1.0 - joint);
    return mix(gold, hexc(0x0a0705), joint * 0.94) * reliefMetal(0.6);
}
#endif

#if CAMO_ID == 87
// ------------------------------------------------------------------ 87 Dichroïque (épique) : panneaux de verre dichroïque sertis d'argent brossé : la teinte glisse
// du vert d'eau au bleu, au violet et au rose avec l'angle ; dessous, un fond nuit pailleté
vec3 camo(vec3 p) {
    NO_SHADE = 0.4;
    vec2 u = repereMotif();
    // colonnes irrégulières, rangées décalées ; un panneau sur trois couvre deux rangées
    float x = u.x / 0.085, k = floor(x);
    float bg = k + 0.26 * (h1(vec2(k, 1.0)) - 0.5), bd = k + 1.0 + 0.26 * (h1(vec2(k + 1.0, 1.0)) - 0.5);
    if (x < bg) {
        k -= 1.0;
        bd = bg;
        bg = k + 0.26 * (h1(vec2(k, 1.0)) - 0.5);
    } else if (x > bd) {
        k += 1.0;
        bg = bd;
        bd = k + 1.0 + 0.26 * (h1(vec2(k + 1.0, 1.0)) - 0.5);
    }
    float y = u.y / 0.072 + h1(vec2(k, 5.0)), j = floor(y);
    float dem = h1(vec2(k, j + 0.5)) < 0.66 ? 1.0 : 0.0;           // rangée coupée en deux
    float yy = fract(y) * (1.0 + dem);
    float hp = h1(vec2(k * 3.0 + floor(yy), j));
    vec2 dv = vec2(min(x - bg, bd - x) * 0.085, (0.5 - abs(fract(yy) - 0.5)) * 0.072 / (1.0 + dem)) - 0.0032;
    float sd = min(dv.x, dv.y);                                    // > 0 dans le verre
    float verre = sat(sd / PX + 0.5);
    // couche mince : de biais le chemin raccourcit, la teinte glisse vers le bleu puis le violet
    float cosT = sqrt(0.762 + 0.238 * NDV * NDV);
    vec3 tr = nua(vec2(u.x * 14.0, u.y * 60.0) + hp * 9.0);
    float ep = (0.945 + 0.13 * (hp - 0.5) + 0.05 * (tr.x - 0.5)) * cosT;
    vec3 film = 0.5 + 0.5 * cos(TAU * ep / vec3(0.65, 0.53, 0.45));
    vec3 r = refl(normalize(VN + (TU * (hp - 0.5) + TV * (fract(hp * 7.0) - 0.5)) * 0.10));
    vec3 e = decor(r, 0.05);
    vec2 s1 = etoiles(p, 150.0, 0.13, 0.5);
    float vif = fract(s1.y * 9.0 + dot(r, vec3(3.0, 2.0, 2.5)));
    float lis = sat(1.0 - sd * 480.0);
    vec3 glace = film * (0.40 + 0.62 * lum3(e)) * (1.0 + 0.6 * lis) + ton(e) * (0.05 + 0.5 * LARGE * fresnel(NDV))
               + (hexc(0x07141f) + s1.x * vif * vec3(0.75, 0.95, 1.0)) * (1.0 - 0.6 * film);
    // cadre d'argent brossé, chanfrein poli autour du verre
    float ch = sat(1.0 + sd * 480.0) * (1.0 - verre);
    float strie = nua(vec2(u.x * 24.0, u.y * 420.0)).y;
    vec3 arg = ton(decor(refl(VN), 0.40) * (0.62 + 0.30 * strie) + ch * 0.5 * clamp(e, 0.0, 1.0)) * vec3(0.90, 0.93, 0.96);
    EM = s1.x * vif * vec3(0.5, 0.85, 1.0) * 0.35 * verre + film * 0.03 * verre;
    return mix(arg, glace, verre) * reliefMetal(0.55);
}
#endif

#if CAMO_ID == 88
// ------------------------------------------------------------------ 88 Vipère (légendaire) : écailles d'or poli en quinconce qui se recouvrent, carène au milieu ;
// selles d'écailles noires irisées bordées d'or pâle, coeur bronze
vec3 camo(vec3 p) {
    NO_SHADE = 0.45;
    vec2 u = repereMotif() / vec2(0.021, 0.0150);
    // écaille : arrondie vers la crosse ; celle qui est le plus vers la bouche passe dessus
    float fin = sat(1.9 - PX * 260.0);
    vec2 c = vec2(0.0), q = vec2(0.0);
    float kx = floor(u.x), F = 9.0;
    for (int i = 1; i >= 0; i--) {
        float cx = kx + float(i);
        float dec = 0.5 * mod(cx, 2.0);
        float cy = floor(u.y - dec) + 0.5 + dec;
        vec2 d = vec2(u.x - cx, u.y - cy);
        float g = d.y * d.y * 4.0 + (d.x < 0.0 ? d.x * d.x : 0.0);
        if (F > 1.0) {
            F = g;
            q = d;
            c = vec2(cx, cy);
        }
    }
    F = sqrt(F);
    // relief : bombée, bord libre relevé, carène
    vec2 s = vec2(0.13 + 0.23 * q.x, 0.97 * q.y + 0.135 * q.y / sqrt(q.y * q.y + 0.004)) * fin;
    vec3 n = normalize(VN + TU * s.x + TV * s.y);
    // robe lue au centre de l'écaille
    vec2 uc = (c - u) * vec2(0.021, 0.015) * fin;
    float rb = (nuad((p + vec3(uc, 0.0)) * vec3(5.6, 9.0, 9.0) + vec3(3.0, 7.0, 0.0)).x - 0.5) * 1.7 + 0.34;
    float noir = sat((0.075 - abs(rb - 0.62)) * 60.0), coeur = sat((rb - 0.66) * 60.0) * (1.0 - noir);
    float pale = sat((0.05 - abs(rb - 0.50)) * 60.0) * (1.0 - noir);
    float h = h1(c);
    vec3 r = refl(n);
    float ndv = regard(n);
    vec3 e = decor(r, mix(0.6, 0.10, LARGE));
    vec3 gold = rampeOr(min(e, vec3(1.2)) * (0.66 + 0.42 * h));
    vec3 col = mix(gold, vec3(lum3(gold)) * vec3(1.12, 1.05, 0.86), pale * 0.45);
    col = mix(col, gold * vec3(0.55, 0.34, 0.20), coeur);
    vec3 nr = hexc(0x070605) + ton(e * e * 0.35) * (0.12 + 0.5 * LARGE * fresnel(ndv)) + iris(0.55 + 1.5 * (1.0 - ndv) + 0.2 * r.y) * (1.0 - ndv) * 0.22;
    col = mix(col, nr, noir);
    // bord libre sombre, ombre portée sur l'écaille d'en dessous
    float ombre = sat((F - 0.80) * 4.5) * fin;
    col *= 1.0 - 0.72 * ombre * ombre;
    EM = gold * sat(lum3(e) * 0.5 - 0.6) * 0.15 * (1.0 - noir) * (1.0 - ombre);
    return col * reliefMetal(0.55);
}
#endif

#if CAMO_ID == 89
// ------------------------------------------------------------------ 89 Rouages (légendaire, animé) : mouvement d'horlogerie : roues de laiton ajourées, grandes et
// petites en damier, qui s'engrènent et tournent ; platine à côtes de Genève ; lueur vert d'eau qui pulse sous les ajours
const float PAS_ROUE = 0.064;
// roue dentée au point d (écart au centre) : rayon R, N dents, K bras, angle phi ; rend la couverture du métal ; aj : jour ;
// pt : pente du chanfrein
float roue(vec2 d, float R, float N, float K, float phi, float px, out float aj, out vec2 pt) {
    float r = length(d) + 1e-6;
    vec2 rad = d / r;
    float th = (atan(d.y, d.x) - phi) * (1.0 / TAU);
    float Ht = 0.5 * TAU * R / N, Ri = R - 0.5 * Ht;
    float per = TAU * r / N;
    float dent = (0.27 - 0.12 * sat((r - Ri) / Ht) - abs(fract(th * N + 0.5) - 0.5)) * per;
    dent = min(dent, R + 0.5 * Ht - r);
    float ext = max(sat(dent / px + 0.5), sat((Ri - r) / px + 0.5));
    // ajours entre moyeu, bras et jante
    float a = (fract(th * K + 0.5) - 0.5) * (TAU / K);
    float t1 = Ri - 0.19 * R - r, t2 = r - 0.25 * R, t3 = r * abs(sin(a)) - 0.10 * R;
    float vide = min(min(t1, t2), t3);
    aj = ext * sat(vide / px + 0.5);
    float b = sat(1.0 + vide / (0.07 * R)) * step(vide, 0.0);
    pt = (t1 < t2 && t1 < t3 ? -rad : t2 < t3 ? rad : vec2(-rad.y, rad.x) * (a < 0.0 ? 1.0 : -1.0)) * b;
    float bx = sat(1.0 - (r < Ri ? Ri - r : dent) / (0.07 * R));
    pt = bx > b ? rad * bx : pt;
    return ext - aj;
}

vec3 camo(vec3 p) {
    float t = CamoTime;
    NO_SHADE = 0.4;
    vec2 u = repereMotif();
    float px = PX * 0.8;
    // la roue de la case, et sa voisine du côté du point (les dents de l'une passent entre celles de l'autre)
    vec2 g = u / PAS_ROUE, c = floor(g), f = g - c - 0.5;
    vec2 v = abs(f.x) > abs(f.y) ? vec2(f.x > 0.0 ? 1.0 : -1.0, 0.0) : vec2(0.0, f.y > 0.0 ? 1.0 : -1.0);
    float grande = mod(c.x + c.y, 2.0) < 0.5 ? 1.0 : 0.0;
    float w = PI / 12.0 * t;                                      // boucle exacte de 4 s
    float R1 = mix(0.4, 0.6, grande) * PAS_ROUE, R2 = PAS_ROUE - R1;
    vec2 d1 = f * PAS_ROUE, d2 = (f - v) * PAS_ROUE;
    float a1, a2;
    vec2 e1, e2;
    float phiG = w, phiP = -1.5 * w + PI / 16.0;
    float m1 = roue(d1, R1, mix(16.0, 24.0, grande), mix(4.0, 6.0, grande), mix(phiP, phiG, grande), px, a1, e1);
    float m2 = roue(d2, R2, mix(24.0, 16.0, grande), mix(6.0, 4.0, grande), mix(phiG, phiP, grande), px, a2, e2);
    float lod = sat(PAS_ROUE / PX * 0.09 - 0.8);
    float cov = mix(0.6, max(m1, m2), lod);
    vec2 pt = (m1 > m2 ? e1 : e2) * lod * 0.75;
    float rr = min(length(d1) / R1, length(d2) / R2);
    float puits = sat(4.0 - rr * 5.0);
    float omb = sat(1.0 - (length(d1 - vec2(0.002, -0.003)) / R1 - 0.93) * 7.0);
    // fond : platine anthracite à côtes de Genève, puits d'énergie
    float cg = fract(dot(u, vec2(0.876, 0.482)) * 90.0) - 0.5;
    vec3 fond = hexc(0x0a0b0d) + decor(refl(normalize(VN + TU * cg * 0.22 * pres(0.008))), 0.40) * 0.12 * vec3(0.9, 0.95, 1.0);
    vec3 a = nua(vec3(p.x * 34.0, p.y * 40.0 + t * 0.5, p.z * 30.0));
    float vague = 0.5 + 0.5 * sin(TAU * (p.x * 1.5 - t * 0.25));
    vague *= vague;
    vec3 nrj = mix(hexc(0x01100f), hexc(0x16e6c4), sat(a.x * 2.2 - 0.6)) * (0.45 + 0.9 * vague * vague) * (1.25 - rr);
    vec3 col = mix(fond, nrj * 0.5, puits) * (1.0 - 0.5 * omb * (1.0 - cov));
    // laiton : rampe d'or un peu plus pâle, chanfreins polis
    vec3 n = normalize(VN + TU * pt.x + TV * pt.y);
    vec3 e = decor(refl(n), 0.14);
    float L = lum3(e) * (0.55 + 0.45 * lum3(e));
    vec3 laiton = ramp5(L / (L + 0.60), hexc(0x241809), hexc(0x7a5a20), hexc(0xc79c46), hexc(0xf0d891), hexc(0xfff6dc));
    // axe d'acier sombre, rubis serti sur les petites roues
    vec2 dc = m1 >= m2 ? d1 : d2;
    float gr = m1 >= m2 ? grande : 1.0 - grande;
    laiton = mix(laiton, gr > 0.5 ? hexc(0x23262c) + 0.3 * e : hexc(0xb00a24) * (0.5 + 0.8 * L) + 0.25 * e, sat((0.0042 - length(dc)) / px + 0.5) * lod);
    EM = nrj * puits * (1.0 - cov) * 0.85;
    return mix(col, laiton, cov) * reliefMetal(0.5);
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

// poudre qui scintille : chaque grain s'allume quand le reflet passe par son propre angle ; ech : grains par longueur d'arme
float paillettes(vec3 p, float ech, vec3 r, float part) {
    vec3 c = cel(p * ech);
    float al = fract(c.z * 7.0 + dot(r, vec3(2.7, 3.3, 2.1)));
    return sat((al - 1.0 + part) / part) * sat(1.0 - c.y * 2.6) * pres(1.0 / ech);
}
#endif

#if CAMO_ID == 91
// ------------------------------------------------------------------ 91 Guirlande (légendaire, animé) : laque sapin presque noire ; un fil d'or enroule l'arme,
// chargé d'ampoules de cinq couleurs qui s'allument par vagues et éclairent la laque autour d'elles
vec3 ampoule(float h) {
    return h < 0.2 ? hexc(0xff2626) : h < 0.4 ? hexc(0xffb01a) : h < 0.6 ? hexc(0x2cff70) : h < 0.8 ? hexc(0x3c80ff) : hexc(0xff48d0);
}

vec3 camo(vec3 p) {
    float t = CamoTime;
    NO_SHADE = 0.2;
    // le fil : plans penchés qui coupent l'arme (P : écart entre deux tours), un peu lâches ; ampoules : seconde famille de plans
    const float PF = 0.095, D2 = 0.030, RB = 0.0074;
    vec3 dir = vec3(0.864, 0.432, 0.259);
    float s = dot(p, dir) / PF + 0.12 * sin((p.x * 0.45 - p.y * 0.89) * 30.0 + 1.3);
    float k = floor(s + 0.5);
    float s2 = dot(p, vec3(0.0, 0.7071, 0.7071)) / D2, off = h1(vec2(k, 3.1));
    float j = floor(s2 + off + 0.5) - off;
    // distance vraie sur l'arme aux points où s = k et s2 = j (dérivées écran des deux champs)
    vec2 fx = vec2(dFdx(s), dFdx(s2)), fy = vec2(dFdy(s), dFdy(s2)), e = vec2(k - s, j - s2);
    float det = fx.x * fy.y - fy.x * fx.y;
    float iq = abs(det) > 1e-12 ? 1.0 / det : 0.0;
    vec3 vd = (DPX * (e.x * fy.y - fy.x * e.y) + DPY * (fx.x * e.y - e.x * fx.y)) * iq;
    // pentes du fil et des ampoules : folles sur une face d'un pixel de large (carte de positions), rien n'y est dessiné
    vec2 pt = vec2(length(vec2(fx.x, fy.x)), length(vec2(fx.y, fy.y))) * (1.414 / PX);
    bool sain = pt.x < 40.0 && pt.y < 110.0 && iq != 0.0;
    float d = sain ? length(vd) : 1.0;
    float dfil = sain ? abs(e.x) / max(pt.x, 4.0) : 1.0;
    float bh = h1(vec2(k * 3.0, j + off));
    vec3 c = ampoule(fract(bh + 0.37 * mod(j + off + 2.0 * k, 5.0)));
    float vague = 0.5 + 0.5 * sin(TAU * (t / 2.4 - k * 0.21 - (j + off) * 0.13));
    float on = (0.22 + 0.78 * sat(vague * 1.8 - 0.55)) * (0.85 + 0.15 * sin(t * (2.0 + 3.0 * bh) + bh * 40.0));
    float px = PX * 0.8, bulbe = sat((RB - d) / px + 0.5), fil = trait(dfil, 0.0013, px) * (1.0 - bulbe);
    float x = d / RB, coeur = sat(1.0 - x * 1.5), lueur = sat(1.3 - x * 0.13) / (1.0 + x * x * 0.30);
    vec3 r = refl(VN), en = min(decor(r, 0.16), vec3(1.1));
    vec3 laque = mix(hexc(0x03130a), hexc(0x0d3520), nua(p * vec3(40.0, 90.0, 90.0)).x) + en * en * 0.07 + en * (0.02 + 0.45 * LARGE * fresnel(NDV));
    vec3 or_ = mix(hexc(0x7a5016), hexc(0xffdc90), sat(lum3(en) * 1.1));
    vec3 col = mix(laque, or_, fil);
    vec3 verre = c * (0.28 + 0.72 * on) + coeur * on * 0.9;
    col = mix(col, c * 0.18 + en * 0.16, bulbe);
    EM = verre * bulbe * (1.15 - 0.45 * sat(x)) + c * on * lueur * (1.0 - bulbe) * 0.80 + hexc(0xffc860) * paillettes(p, 190.0, r, 0.05) * 0.9;
    return col * reliefMetal(0.5);
}
#endif

#if CAMO_ID == 92
// ------------------------------------------------------------------ 92 Flocon royal (épique) : laque bleu roi métallisée semée de grands flocons d'argent ciselés,
// tous différents ; poussière de diamant, un éclat traverse lentement les flocons
vec3 camo(vec3 p) {
    float t = CamoTime;
    NO_SHADE = 0.25;
    vec2 uv = repereAxes();
    // grands et petits flocons : un au plus par case, qui ne déborde pas (une seule case à lire)
    vec2 g1 = uv / 0.105, c1 = floor(g1), g2 = uv / 0.060 + vec2(17.3, 5.1), c2 = floor(g2);
    vec3 h = h3(c1 + 31.0), k = h3(c2 + 77.0);
    float R1 = 0.34 + 0.10 * h.z, R2 = 0.24 + 0.12 * k.z;
    vec2 q1 = (g1 - c1 - R1 - (1.0 - 2.0 * R1) * h.xy) / R1, q2 = (g2 - c2 - R2 - (1.0 - 2.0 * R2) * k.xy) / R2;
    float a1 = step(0.18, h.x), a2 = step(0.52, k.y);
    float ca = 1.0 - h.y * 0.5, sa = sqrt(1.0 - ca * ca);
    q1 = vec2(q1.x * ca - q1.y * sa, q1.x * sa + q1.y * ca);
    q2 = vec2(q2.y, q2.x);
    bool grand = a1 > 0.5 && dot(q1, q1) < 1.15;
    vec2 q = grand ? q1 : q2;
    float R = grand ? R1 * 0.105 : R2 * 0.060;
    float d = grand || a2 > 0.5 && dot(q2, q2) < 1.15 ? flocon(q, grand ? h : k) * R : 1.0;
    float w = max(R * 0.040, 0.0008), px = PX * 0.8;
    float tr = trait(d, w, px), bo = trait(d, w * 2.6, px) * (1.0 - tr);
    vec3 r = refl(VN), e = min(decor(r, 0.28), vec3(1.0)), v = decor(r, 0.05);
    vec3 laque = mix(hexc(0x0a1f5a), hexc(0x2350c4), 0.15 + 0.45 * nuad(p * 5.0).x + 0.35 * lum3(e)) * (0.62 + 0.55 * lum3(e));
    laque += hexc(0x7aa6ff) * paillettes(p, 240.0, r, 0.12) * 0.45;
    vec3 col = laque + ton(v) * (0.05 + 0.55 * LARGE * fresnel(NDV));
    // argent ciselé : bombé en travers du trait
    vec3 arg = rampeArgent(e * 0.9 + 0.35 * sat(1.0 - d / w) + 0.10);
    col = mix(col * (1.0 - 0.55 * bo), arg, tr);
    float ec = sat(1.0 - abs(fract(t * 0.12 + h.y + uv.x * 1.5) - 0.5) * 9.0);
    EM = hexc(0xd6ebff) * (tr * (0.06 + 0.55 * ec * ec) + paillettes(p + 0.3, 120.0, r, 0.03) * 1.2);
    return col * reliefMetal(0.55);
}
#endif

#if CAMO_ID == 93
// ------------------------------------------------------------------ 93 Nuit d'hiver (légendaire, animé) : nuit bleue sous un vernis de verre, voile d'aurore,
// étoiles, neige qui tombe en trois profondeurs ; neige fraîche posée sur les faces tournées vers le ciel
float neige(vec3 p, float ech, float r0, float vit, float graine) {
    vec3 q = p * ech + vec3(sin(CamoTime * 0.5 + p.y * 9.0) * 0.12 + graine, CamoTime * vit * ech, 0.0);
    vec3 c = cel(q);
    float r = max(r0 * (0.6 + 0.8 * c.z), PX * ech * 0.8);
    float s = sat(1.0 - c.y / r);
    return step(0.30, c.z) * s * s * 1.5 * r0 / r;
}

vec3 camo(vec3 p) {
    float t = CamoTime;
    NO_SHADE = 0.35;
    axesFace();
    vec3 pf = profondeur();
    vec3 a = nuad(p * vec3(4.0, 5.5, 5.5) + pf * 0.12 + vec3(t * 0.015, 0.0, 0.0)), b = nua(p * 22.0);
    float y = p.y + 0.3 * p.z;
    vec3 nuit = mix(hexc(0x3268bf), hexc(0x0a1746), sat(y * 4.0 + 0.55)) + hexc(0x4a74bf) * 0.45 * sat(a.x * 2.6 - 1.2);
    float ya = y + 0.10 * (a.y - 0.5) + 0.04 * sin(p.x * 9.0 + t * 0.2);
    float aur = sat(1.0 - abs(ya) * 9.0);
    nuit += hexc(0x22e8a4) * aur * aur * (0.05 + 0.22 * a.z);
    vec2 s = etoiles(p + pf * 0.05, 82.0, 0.09, 0.55);
    float n1 = neige(p + pf * 0.03, 50.0, 0.11, 0.030, 1.0), n2 = neige(p + pf * 0.014, 34.0, 0.12, 0.045, 2.3), n3 = neige(p + pf * 0.004, 21.0, 0.13, 0.065, 5.1);
    vec3 col = vernis(nuit + (n1 * 0.45 + n2 * 0.75 + n3), VN, 0.05, 0.9);
    // neige posée : faces tournées vers le ciel du monde
    float haut = sat((IViewRotMat * VN).y * 3.0 - 1.5);
    float tas = haut * sat(b.x * 3.6 - 0.95);
    vec3 poudre = mix(hexc(0xc2d5ee), vec3(1.0), b.y);
    vec3 r = refl(VN);
    col = mix(col, poudre * 0.96, tas);
    EM = vec3(0.93, 0.97, 1.0) * (n3 * 0.42 + n2 * 0.24 + n1 * 0.10) * (1.0 - tas) + s.x * (0.5 + 0.35 * sin(t * 2.0 + s.y * 90.0)) * (1.0 - tas) + paillettes(p, 260.0, r, 0.06) * tas * 1.3;
    return col * reliefMetal(0.5);
}
#endif

#if CAMO_ID == 95
// ------------------------------------------------------------------ 95 Pain d'épices (rare) : biscuit doré au four, glaçage royal blanc en zigzags et en points,
// bonbons rouges et verts
vec3 camo(vec3 p) {
    vec2 uv = repereAxes();
    vec3 a = nua(p * 13.0), b = nua(p * 60.0), c = cel(p * 95.0);
    vec3 bis = ramp4(sat(a.x * 0.9 + 0.35 * (b.x - 0.5) + 0.05), hexc(0x4a1f0a), hexc(0x8a4a1c), hexc(0xb9722f), hexc(0xd9a05a));
    bis *= 1.0 - 0.38 * step(0.62, c.z) * sat(1.0 - c.y * 3.6) * pres(0.008);
    // glaçage : zigzag par bande, points une bande sur deux
    const float B = 0.075;
    float v = uv.y / B, rang = floor(v), yl = (v - rang - 0.5) * B;
    float z = abs(fract(uv.x / 0.030 + rang * 0.5) - 0.5) * 2.0;
    float dz = abs(yl - (z - 0.5) * B * 0.42) * 0.70;
    vec2 cp = vec2((fract(uv.x / 0.030 + rang * 0.5 + 0.5) - 0.5) * 0.030, yl + B * 0.34);
    float dp = mod(rang, 2.0) > 0.5 ? length(cp) * 0.62 : 1.0;
    float dg = min(dz, dp), px = PX * 0.8;
    float glace = sat((0.0032 - dg) / px + 0.5);
    // bonbons
    vec2 gb = uv / 0.058, cb = floor(gb);
    vec3 h = h3(cb + 13.0);
    vec2 o = (gb - cb - 0.25 - 0.5 * h.xy) * 0.058;
    float db = length(o), bonbon = sat((0.0054 - db) / px + 0.5) * step(0.62, h.z) * (1.0 - glace);
    // relief : cordon de glaçage et bonbons bombés
    float pg = sat(dg / 0.0032) * glace;
    vec2 s = o / 0.0054 * 0.9 * bonbon + vec2(0.35, (yl - (z - 0.5) * B * 0.42) > 0.0 ? 0.8 : -0.8) * pg * glace * (1.0 - bonbon);
    vec3 n = normalize(VN + TU * s.x + TV * s.y);
    float lum = 0.72 + 0.42 * sat((IViewRotMat * n).y * 0.5 + 0.5);
    vec3 col = mix(bis, hexc(0xfdf6ea) * lum, glace);
    col = mix(col, (h.x < 0.5 ? hexc(0xd8152e) : hexc(0x16a352)) * lum, bonbon);
    float br = max(glace * 0.6, bonbon);
    vec3 e = decor(refl(n), 0.16);
    col += ton(e) * br * (0.05 + 0.5 * LARGE * fresnel(regard(n)));
    return col * mix(1.0, RELIEF, 0.35);
}
#endif

#if CAMO_ID == 96
// ------------------------------------------------------------------ 96 Boule de Noël (légendaire, animé) : verre rouge miroir, volutes de paillettes d'or posées
// une par panneau, poudre d'or tombée au fond de la boule
vec3 camo(vec3 p) {
    float t = CamoTime;
    NO_SHADE = 0.6;
    axesFace();
    float ar;
    vec3 n = ondule(chanfrein(0.0040, 0.5, ar), 1.7, 0.62);
    vec3 r = refl(n);
    float L = lum3(decor(r, 0.05)) * 0.85 + lum3(decor(r, 0.40)) * 0.20;
    L += 0.35 * LARGE * fresnel(regard(n));
    L = L * L * 1.15;
    vec3 col = ramp5(L / (L + 0.50), hexc(0x300005), hexc(0x9a0614), hexc(0xe41a2e), hexc(0xff7886), hexc(0xffeef0));
    // volute au centre de chaque grande face (repérée par quadUV), une par case sur les panneaux longs
    vec2 dim = cotesPixels() * (PX * 0.707);
    float m = min(dim.x, dim.y), l = max(dim.x, dim.y);
    vec2 o = quadUV * dim;
    if (dim.y > dim.x) o = o.yx;
    float cs = l / max(1.0, floor(l / (m * 1.15) + 0.5));
    float k = floor((o.x + 0.5 * l) / cs);
    o.x -= (k + 0.5) * cs - 0.5 * l;
    float R = min(0.42 * min(m, cs), 0.055), rr = length(o);
    float th = atan(o.y, mod(k, 2.0) < 0.5 ? o.x : -o.x) / TAU;
    float K = R / 2.4, d = abs(fract(rr / K - th) - 0.5) * K;
    d = rr > R ? max(d, rr - R) : d;
    float bande = trait(d, 0.0012, PX * 0.8) * sat((m - 0.038) * 200.0);
    vec3 g = cel(p * 230.0);
    float poudre = step(1.0 - 0.75 * sat(-p.y * 7.0 - 0.15 + 0.5 * (nuad(p * 9.0).x - 0.5)), g.z);
    bande = max(bande, poudre * pres(0.004));
    float pa = fract(g.z * 7.0 + dot(refl(VN), vec3(2.7, 3.3, 2.1)));
    vec3 or_ = rampeOr(vec3(0.18 + 1.0 * pa * pa));
    col = mix(col, or_, bande * 0.92);
    EM = hexc(0xffd27a) * bande * sat(pa * 6.0 - 5.0) * (0.75 + 0.35 * sin(t * 3.0 + g.z * 200.0));
    return col * reliefMetal(0.45);
}
#endif

#if CAMO_ID == 97
// ------------------------------------------------------------------ 97 Joyau impérial (légendaire) : émail rouge translucide sur un guilloché d'argent, treillis de
// fils d'or perlés en relief, un diamant serti à chaque croisement
vec3 camo(vec3 p) {
    float t = CamoTime;
    NO_SHADE = 0.3;
    vec2 uv = repereAxes();
    const float T = 0.074, K = 0.70710678, WB = 0.0031, RG = 0.0062;
    vec2 g = vec2(uv.x + uv.y, uv.x - uv.y) / T, id = floor(g), f = g - id - 0.5;
    vec2 a = abs(f), sg = vec2(f.x < 0.0 ? -1.0 : 1.0, f.y < 0.0 ? -1.0 : 1.0);
    float db = (0.5 - max(a.x, a.y)) * T * K;                        // distance au fil
    vec2 vc = (0.5 - a) * sg * T * K;                                // écart au croisement
    float dc = length(vc), px = PX * 0.8;
    // axes du treillis dans la vue
    vec3 A = (TU + TV) * K, B = (TU - TV) * K;
    float along = (a.x > a.y ? f.y : f.x) * T * K;
    float perle = sin(along / 0.0034 * PI);
    float fil = sat((WB - db) / px + 0.5), gem = sat((RG - dc) / px + 0.5), serti = sat((RG + 0.0014 - dc) / px + 0.5) * (1.0 - gem);
    // guilloché sous l'émail : vagues concentriques autour du centre du losange
    float rr = length(f);
    vec2 rad = f / (rr + 1e-4);
    float on = cos((rr * 13.0 + 0.8 * rad.x * rad.y * rad.x * rad.y) * TAU) * pres(0.010);
    vec3 nG = normalize(VN + (A * rad.x + B * rad.y) * on * 0.34);
    vec3 RVG = refl(nG);
    float lg = lum3(decor(RVG, 0.14));
    vec3 email = mix(hexc(0x4a0210), hexc(0xd0122e), sat(lg * 0.85)) * (0.45 + 0.65 * lg);
    vec3 v = decor(refl(VN), 0.05);
    email += ton(v) * (0.05 + 0.55 * LARGE * fresnel(NDV));
    email *= 0.45 + 0.55 * sat(db / (WB * 3.0) - 0.2) * sat(dc / (RG * 2.2) - 0.25);
    // or : fil rond perlé, sertissure
    float bx = sat(1.0 - db / WB);
    vec3 dir = a.x > a.y ? A * sg.x : B * sg.y, le = a.x > a.y ? B : A;
    vec3 nO = normalize(VN * (0.35 + bx) - dir * (1.0 - bx) * 0.9 + le * perle * 0.5);
    vec3 or_ = rampeOr(decor(refl(nO), 0.14) * 1.1 + 0.05) * (0.72 + 0.28 * (1.0 - abs(perle)));
    vec3 col = mix(email, or_, max(fil, serti));
    // diamant : dôme à facettes, feux
    vec2 q = vc / RG;
    vec2 fq = floor(q * 2.2 + 0.5) / 2.2;
    vec3 nD = normalize(VN - (A * fq.x + B * fq.y) * 0.75);
    vec3 rD = refl(nD);
    float ld = lum3(decor(rD, 0.04)), c = fract(dot(rD, vec3(2.1, 1.3, 0.7)) * 1.5 + h1(id + 3.0));
    vec3 diam = mix(vec3(0.30, 0.34, 0.42), vec3(1.0), sat(ld * 0.8 + 0.35 * step(0.6, c))) * (0.8 + 0.35 * ld);
    diam = mix(diam, diam * (0.5 + 0.9 * spectre(c)), 0.35);
    col = mix(col, diam, gem);
    EM = vec3(1.0) * gem * sat(ld * 1.4 - 1.0) * (0.35 + 0.30 * sin(t * 3.0 + c * 30.0)) + diam * gem * 0.10;
    return col * reliefMetal(0.4);
}
#endif

#if CAMO_ID == 98
// ------------------------------------------------------------------ 98 Pull de Noël (épique) : tricot : mailles en V en relief, laine duveteuse ; flocons, sapins et
// frises en rouge, blanc et vert
float maille(vec2 ij) {
    float j = mod(ij.y, 30.0), i = ij.x;
    if (j < 2.0 || j == 3.0) return 2.0;
    if (j < 3.0) return mod(i, 2.0) < 1.0 ? 1.0 : 2.0;
    if (j < 5.0) return 0.0;
    if (j < 14.0) {
        float x = mod(i, 12.0) - 5.0, y = j - 9.0;
        float ax = abs(x), ay = abs(y);
        bool on = ax <= 4.0 && ay <= 4.0 && (x == 0.0 || y == 0.0 || (ax == ay && ax <= 3.0) || (ax <= 1.0 && ay <= 1.0));
        return on ? 1.0 : 0.0;
    }
    if (j < 15.0) return 0.0;
    if (j < 18.0) return (j - 15.0) == abs(mod(i, 4.0) - 2.0) ? 1.0 : 0.0;
    if (j < 19.0) return 0.0;
    if (j < 21.0) return 2.0;
    if (j < 28.0) {
        float x = mod(i + 3.0, 10.0) - 4.0, y = j - 21.0;
        bool tronc = y < 1.0 && abs(x) < 0.5;
        bool cime = y >= 1.0 && abs(x) <= floor((5.0 - y) * 0.75 + 0.01);
        return (tronc || cime) && y < 6.0 ? 1.0 : 2.0;
    }
    return 2.0;
}

vec3 camo(vec3 p) {
    NO_SHADE = 0.05;
    vec2 g = repereAxes() / vec2(0.0088, 0.0074);
    vec2 ij = floor(g), a = g - ij;
    // maille en V : deux brins en biais, symétriques, qui se rejoignent en bas
    float x = abs(a.x - 0.5);
    vec2 n = vec2(0.926, -0.377);                                  // en travers du brin
    float d = x * n.x + a.y * n.y;
    float u = d / 0.30;
    float brin = sqrt(sat(1.0 - u * u));
    float pr = sat(1.9 - PX * 640.0);
    float tors = 0.5 + 0.5 * sin((a.y * 3.2 + x * 2.2) * TAU);
    float h = mix(0.72, brin * (0.80 + 0.20 * tors), pr);
    float c = maille(ij);
    vec3 laine = c < 0.5 ? hexc(0xb8122c) : c < 1.5 ? hexc(0xf3eee4) : hexc(0x186c3e);
    float duvet = nua(p * 210.0).x - 0.5;
    vec3 col = laine * (0.48 + 0.56 * h) * (1.0 + 0.45 * duvet * pr);
    float sx = (a.x < 0.5 ? -1.0 : 1.0) * u * n.x, sy = u * n.y;
    vec3 nn = normalize(VN + (TU * sx + TV * sy) * 0.75 * pr);
    col *= 0.70 + 0.50 * sat(dot(nn, vec3(-0.35, 0.6, 0.72)));
    float f = 1.0 - regard(nn);
    return (col + laine * 0.20 * f * f) * mix(1.0, RELIEF, 0.25);
}
#endif

#if CAMO_ID == 99
// ------------------------------------------------------------------ 99 Givre vivant (légendaire, deux skins en un) : acier polaire bleu profond ; une inspection
// fait geler l'arme (le givre part de germes et gagne tout en 2,5 s, front qui luit), la suivante la dégivre (il recule, des
// gouttes restent un instant). État (0 dégivrée .. 1 givrée) et sens (+1 gèle, -1 fond) : donnés par le mod à chaque
// inspection ; dans l'aperçu (APERCU_GIVRE), une scène de 12 s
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
    float t = CamoTime;
    NO_SHADE = 0.25;
    axesFace();
    float etat, sens;
    givreEtat(t, etat, sens);
    float ar;
    vec3 n0 = ondule(chanfrein(0.0045, 0.6, ar), 2.4, 0.18);
    vec3 r0 = refl(n0), eA = decor(r0, 0.10);
    vec3 a = nua(p * vec3(8.0, 11.0, 11.0) + 3.0), b = nua(p * vec3(48.0, 26.0, 26.0)), d = nua(p * vec3(26.0, 48.0, 40.0) + 7.0);
    // acier polaire
    vec3 acier = mix(hexc(0x0a1a3a), hexc(0x28589e), sat(a.y * 0.6 + 0.45 * lum3(eA))) * (0.55 + 0.6 * lum3(eA)) + ton(eA) * hexc(0x9cc8ff) * (0.10 + 0.55 * LARGE * fresnel(regard(n0)));
    acier += hexc(0x8ac4ff) * paillettes(p, 240.0, r0, 0.05) * 0.6 + hexc(0x9cc8ff) * ar * 0.12;
    // front : distance aux germes, bord dentelé par les plumes de glace
    vec3 c = cel(p * vec3(6.0, 8.0, 8.0));
    float e = etat * etat * (3.0 - 2.0 * etat);
    float plume = max(crete(b.x, 0.10), crete(d.y, 0.09));
    float front = e * 1.35 - 0.12 - c.y + 0.16 * (b.x - 0.5) + 0.12 * (d.x - 0.5);
    float givre = sat(front * 24.0);
    float mince = sens > 0.0 ? 1.0 : sat(etat * 1.7);
    float epais = sat(front * 4.0) * mince * (0.45 + 0.75 * a.x);
    float bo = givre * sat(1.0 - front * 8.0) * step(0.0, sens) * step(etat, 0.999);
    // aiguilles : chaque domaine a son sens ; elles s'effacent de loin
    vec3 qd = p * vec3(19.0, 24.0, 24.0) + 2.0;
    vec3 dm = cel(qd);
    vec2 di = celh(qd, 5.0).xy - 0.5;
    di *= inversesqrt(dot(di, di) + 1e-4);
    float aig = sat(1.0 - abs(fract(dot(biais(p), di) * 75.0) - 0.5) * 4.5) * pres(0.007);
    float blanc = sat(plume * plume * 1.05 + 0.42 * aig * epais + 0.25 * sat(1.0 - dm.x * 10.0) * epais);
    vec2 s = (vec2(b.y, d.z) - 0.5) * 0.95 * givre;
    vec3 n = normalize(VN + TU * s.x + TV * s.y);
    vec3 laiteux = mix(hexc(0x86aed6), hexc(0xd4e6f7), epais) * (0.84 + 0.30 * b.z);
    vec3 glace = mix(laiteux, vec3(1.0), blanc) * (0.70 + 0.42 * sat((IViewRotMat * n).y * 0.5 + 0.5)) + ton(decor(refl(n), 0.22)) * hexc(0xcfe6ff) * (0.06 + 0.35 * LARGE * fresnel(regard(n)));
    vec3 col = mix(acier, glace, givre * sat(0.50 + 0.45 * epais + 0.4 * blanc));
    // gouttes d'eau là où le givre vient de partir
    if (sens < 0.0) {
        vec3 h = vec3(0.0);
        float g = points(biais(p), 0.0085, 0.0022, 0.55, 9.0, h) * sat(-front * 6.0) * sat(1.6 + front * 2.6) * sat(etat * 3.0);
        col = mix(col, acier * 0.55 + eA * 0.55, sat(g * 1.6));
    }
    EM = vec3(0.88, 0.96, 1.0) * paillettes(p + 0.21, 280.0, refl(n), 0.07) * givre * (0.6 + 0.8 * epais) + hexc(0x8fd8ff) * bo * 0.75 + hexc(0x5ab8ff) * givre * (1.0 - epais) * 0.05;
    return col * reliefMetal(0.5);
}
#endif

// ================================================================== skins X (mythiques) : surfaces sous leurs effets 3D (CamoFx)
#if CAMO_ID == 208
// ------------------------------------------------------------------ 208 Séraphin : marbre de Carrare, veines grises fines, larges veines d'or poli, nacre de biais
vec3 camo(vec3 p) {
    float t = CamoTime;
    NO_SHADE = 0.25;
    vec3 w = nuad(p * vec3(3.4, 6.4, 6.4)) - 0.5;
    vec3 a = nuad(p * vec3(4.0, 7.0, 7.0) + 1.7 * w + 2.0), b = nua(p * vec3(8.0, 12.0, 12.0) + 2.2 * w + 5.0), c = nua(p * 26.0);
    vec3 ph = vec3(dot(p, vec3(5.6, 3.6, 2.0)) + 3.0 * (a.x - 0.5), dot(p, vec3(-3.9, 7.6, 4.6)) + 2.8 * (a.y - 0.5), dot(p, vec3(9.0, 8.0, -5.0)) + 3.6 * (a.z - 0.5));
    ph += vec3(0.40, 0.44, 0.60) * (b - 0.5);
    vec3 d = abs(ph - floor(ph + 0.5)) / pente(ph, 2.5);
    float px = PX * 0.707;
    vec3 m = clamp(b.yzx * 3.0 - vec3(0.45, 0.85, 0.95), 0.0, 1.0);
    float or_ = max(trait(d.x, 0.0026 * (0.35 + 0.9 * m.x), px) * sat(m.x * 2.4), trait(d.x - 0.0085, 0.0010, px) * sat(m.y * 1.6 + 0.2));
    or_ = max(or_, trait(d.y - 0.0030, 0.0011, px) * sat(m.z * 1.5));
    float gris = trait(d.y, 0.0016, px) * m.y * 0.60 + trait(d.z, 0.0008, px) * m.z * 0.45 + 0.16 * sat(1.0 - d.y * 90.0) * m.y;
    axesFace();
    float ar;
    vec3 n = ondule(chanfrein(0.0045, 0.5, ar), 2.6, 0.14);
    vec3 r = refl(n), e = decor(r, 0.25);
    vec3 col = mix(hexc(0xe2ddd6), hexc(0xfffefb), c.x) * (0.90 + 0.12 * lum3(e));
    col = mix(col, hexc(0x7d7973), sat(gris) * (1.0 - or_));
    float ec = sat(sin(p.x * 9.0 - t * 1.1 + a.x * 6.0) * 2.5 - 1.5);
    col = mix(col, rampeOr(e + 0.30 * ec), or_);
    float x = 1.0 - regard(n);
    col = vernis(col, n, 0.05, 1.0) + iris(x * 0.8 + p.x) * x * x * 0.12 * (1.0 - or_) * LARGE;
    EM = hexc(0xffd56a) * or_ * (0.05 + 0.30 * ec);
    return col * mix(1.0, RELIEF, 0.35);
}
#endif

#if CAMO_ID == 209
// ------------------------------------------------------------------ 209 Chaînes de l'Enfer : fer noirci forgé, plaques fendues, fissures incandescentes qui respirent
vec3 camo(vec3 p) {
    float t = CamoTime;
    vec3 a = nua(p * vec3(12.0, 18.0, 18.0)), b = nua(p * 46.0 + vec3(-t * 0.25, t * 0.6, 0.0));
    vec3 q = p * 9.5 + (nuad(p * 9.0) - 0.5) * 0.55;
    vec3 c = cel(q), h = celh(q, 7.0);
    float chaud = 0.55 + 0.45 * sin(t * 1.6 + h.x * TAU + p.x * 4.0);
    float fis = trait(c.x, 0.026, min(PX * 7.5, 0.05)) * sat(1.7 - PX * 60.0), braise = sat(1.0 - c.x * 6.5);
    // plaques de fer penchées, bords écrasés
    axesFace();
    vec2 s = (h.yz - 0.5) * 0.42 + (a.xy - 0.5) * 0.30;
    vec3 n = normalize(VN + TU * s.x + TV * s.y);
    vec3 e = decor(refl(n), 0.42);
    vec3 fer = hexc(0x2a2422) * (0.35 + 0.75 * a.z) * (0.45 + 0.9 * e) + ton(e) * 0.05;
    vec3 f = feu(sat(0.22 + 0.36 * chaud + 0.26 * fis + 0.34 * (b.x - 0.5)));
    EM = f * (fis * (0.45 + 0.75 * chaud)) + hexc(0xff3a06) * braise * braise * chaud * (0.18 + 0.30 * b.y);
    return mix(fer, f * 0.4, fis) * mix(1.0, RELIEF, 0.45);
}
#endif

#if CAMO_ID == 210
// ------------------------------------------------------------------ 210 Phénix (animé) : or en fusion qui coule vers la crosse ; plages chauffées à blanc, filets
// incandescents qui filent le long de l'arme ; il luit dans le noir
vec3 camo(vec3 p) {
    float t = CamoTime;
    NO_SHADE = 0.45;
    axesFace();
    float adv = t * 0.05;
    vec3 q = vec3(p.x + adv, p.y, p.z) * vec3(3.0, 6.6, 6.6);
    vec3 w = nuad(q * 0.8) - 0.5, a = nuad(q * 1.1 + 1.6 * w + vec3(0.0, t * 0.03, 0.0)), b = nua(q * 2.6 + 1.8 * w + vec3(t * 0.10, -t * 0.12, 0.0));
    // houle et vaguelettes : le reflet du décor ondule
    vec2 s = (a.xy - 0.5) * 1.9 + (b.xy - 0.5) * 0.35;
    s.x += cos((p.x + adv * 1.6) * 75.0 + a.x * 8.0) * 0.10 * pres(0.012);
    vec3 n = normalize(VN + TU * s.x + TV * s.y);
    vec3 gold = rampeOr(min(decor(refl(n), mix(0.6, 0.10, LARGE)), vec3(0.95)) * 0.82);
    // métal chauffé à blanc qui affleure
    float T = a.z + 0.30 * (b.z - 0.5), chaud = sat(T * 4.4 - 2.45), coeur = sat(T * 3.6 - 2.9);
    vec3 fc = feu(sat(0.40 + 0.26 * (b.x - 0.5) + 0.24 * coeur));
    // filets : lignes de coulée
    vec3 f = nua(vec3((p.x + adv * 1.3) * 2.2, (p.y + p.z * 0.6) * 9.0, 0.0) + w * 0.5);
    float fl = (p.y + p.z * 0.6) * 34.0 + 5.5 * (f.x - 0.5), k = floor(fl + 0.5);
    float dl = abs(fl - k) / pente(vec3(fl), 10.0).x;
    float on = sat(f.y * 3.4 - 1.10) * step(0.18, h1(vec2(k, 4.0)));
    float filet = trait(dl, 0.0010, PX * 0.707) * on, halo = on / (1.0 + dl * dl * 40000.0);
    vec3 col = mix(gold, fc * 0.9, chaud * 0.85);
    col = mix(mix(col, hexc(0xff8a18), halo * 0.45), hexc(0xffe9b8), filet * 0.85);
    float bat = 0.86 + 0.14 * sin(t * 2.2 + a.x * 9.0);
    EM = fc * chaud * (0.24 + 0.16 * coeur) * bat + hexc(0xffd488) * filet * 0.60 + hexc(0xff6a08) * halo * 0.30;
    return col * reliefMetal(0.35);
}
#endif

#if CAMO_ID == 211
// ------------------------------------------------------------------ 211 Abysses (animé) : verre noir des grands fonds, vraie profondeur : lueur de la surface,
// neige marine, filaments bioluminescents, méduses qui pulsent sur les flancs
vec4 meduse(vec2 u, vec2 c, float R, float t, float ph, float px) {
    float bat = 0.5 + 0.5 * sin(t * 1.8 + ph);
    vec2 q = (u - c) / R;
    q -= vec2(0.05 * sin(t * 0.3 + ph * 2.0), 0.12 * sin(t * 0.45 + ph));
    float pR = px / R;
    vec2 b = vec2(q.x / (1.0 - 0.12 * bat), (q.y + 0.12) / (0.70 + 0.12 * bat));
    float r = length(b), y0 = -0.12 - 0.05 * bat + 0.05 * cos(q.x * 13.0 + ph);
    float dome = sat((1.0 - r) / pR + 0.5) * sat((q.y - y0) / pR + 0.5);
    float bo = sat(r * 2.2 - 1.2) * dome * 0.8 + trait(q.y - y0, 0.016, pR) * step(abs(q.x), 0.94) * 0.45;
    float gon = sat(1.0 - q.x * q.x * 5.0) * sat(1.0 - (q.y - 0.08) * (q.y - 0.08) * 34.0) * dome * 0.85;
    // tentacules : fils régulièrement espacés sous l'ombrelle, qui ondulent
    float s = y0 - q.y;
    float x = q.x / (1.0 - 0.12 * s) - 0.16 * s * sin(s * 2.3 - t * 1.25 + ph);
    float k = floor(x * 4.4 + 0.5), h = h1(vec2(k, ph));
    float dt = abs(x * 4.4 - k + 0.18 * s * sin(s * 3.1 - t * 1.1 + k * 1.7)) / 4.4, L = 1.3 + 1.7 * h;
    float ten = step(0.0, s) * sat(1.0 - s / L) * step(abs(k), 4.0) * (trait(dt, 0.018, pR) + 0.22 * sat(1.0 - dt * 11.0));
    float bras = step(0.0, s) * sat(1.0 - s * 0.8) * sat(1.0 - abs(q.x - 0.12 * sin(s * 3.0 - t * 1.1 + ph)) * 4.5) * 0.65;
    float aura = sat(1.6 - r) * (1.0 - dome) * sat(q.y + 0.75);
    const vec3 c1 = vec3(0.50, 0.97, 1.0), c2 = vec3(0.66, 0.55, 1.0), c3 = vec3(1.0, 0.48, 0.84), c4 = vec3(0.24, 1.0, 0.85);
    vec3 col = c1 * bo * 1.3 + mix(c1, c2, 0.55) * dome * 0.26 + c3 * gon * 0.60 + mix(c2, c3, 0.3) * bras * 0.36 + c4 * ten * 0.85 + c1 * aura * aura * 0.06;
    return vec4(col * (0.8 + 0.35 * bat), sat(dome * 0.45 + ten + bo));
}

vec3 camo(vec3 p) {
    float t = CamoTime;
    NO_SHADE = 0.5;
    axesFace();
    vec3 pf = profondeur();
    vec3 pD = p + pf * 0.030;
    vec3 w = nuad(pD * vec3(4.0, 6.0, 6.0) + vec3(t * 0.02, 0.0, 0.0));
    float haut = sat((pD.y + 0.3 * pD.z) * 4.4 + 0.42);
    vec3 col = mix(hexc(0x010409), hexc(0x0c3d57), haut * (0.55 + 0.45 * w.x));
    // caustiques et rayons très doux
    vec3 ca = nuad(pD * vec3(9.0, 13.0, 13.0) + vec3(t * 0.09, t * 0.05, 0.0));
    float cau = crete(ca.x, 0.20) * crete(ca.y, 0.28) * haut;
    float ray = sat(ca.z * 2.2 - 0.9) * haut;
    col += hexc(0x127a8c) * cau * 0.30 + hexc(0x0b4a60) * ray * 0.40;
    EM = hexc(0x06303c) * (cau + ray) * 0.16;
    // neige marine en deux profondeurs
    vec2 s1 = etoiles(p + pf * 0.018 + vec3(t * 0.004, t * 0.003, 0.0), 78.0, 0.085, 0.35), s2 = etoiles(p + pf * 0.005 + vec3(t * 0.002, t * 0.005, 0.4), 48.0, 0.080, 0.45);
    EM += hexc(0x4fa4ff) * s1.x * 0.55 + hexc(0xbff8ff) * s2.x * 0.80;
    // filaments bioluminescents (deux profondeurs)
    vec3 f1 = nuad((p + pf * 0.008) * vec3(5.0, 8.5, 8.5) + 0.9 * w + vec3(t * 0.040, t * 0.025, 0.0)), f2 = nuad((p + pf * 0.022) * vec3(6.0, 10.0, 10.0) + 0.9 * w + vec3(3.7, -t * 0.030, 0.0));
    vec2 v = vec2(f1.x, f2.y), dv = abs(v - 0.5) / pente(vec3(v, 0.0), 0.7).xy;
    vec2 br = clamp(vec2(f1.y, f2.x) * 3.2 - 1.15, 0.0, 1.0) * (0.70 + 0.30 * sin(t * 1.3 + p.x * 18.0 + vec2(0.0, 2.0)));
    vec2 fi = (vec2(trait(dv.x, 0.0009, PX * 0.707), trait(dv.y, 0.0008, PX * 0.707)) + 0.30 / (1.0 + dv * dv * 90000.0)) * br;
    EM += hexc(0x14f7d2) * fi.x * 0.85 + hexc(0x2aa8ff) * fi.y * 0.60;
    // méduse de la tranche (repère des flancs : la même vue des deux côtés)
    vec3 pj = p + pf * 0.020;
    float g = (pj.x + 0.5) / 0.21, ci = floor(g);
    vec3 h = h3(vec2(ci, 8.0));
    float flanc = abs(dot(normaleFace(), vec3(0.0, 0.0, 1.0)));
    if (h.x > 0.04 && flanc > 0.55) {
        vec4 md = meduse(pj.xy, vec2((ci + 0.42 + 0.16 * h.y) * 0.21 - 0.5, 0.018 * h.z), 0.050 + 0.018 * h.z, t, h.y * 20.0, PX * 0.707);
        float k = sat(flanc * 3.0 - 1.65);
        col *= 1.0 - 0.35 * md.a * k;
        EM += md.rgb * k;
    }
    vec3 e = decor(refl(VN), 0.05);
    return (col + ton(e * e * 0.5) * (0.055 + 0.6 * LARGE * fresnel(NDV))) * reliefMetal(0.6);
}
#endif

#if CAMO_ID == 212
// ------------------------------------------------------------------ 212 Prisme (animé) : cristal taillé : éclats en petits miroirs teintés de joyau, dispersion,
// arêtes de lumière ; une onde parcourt l'arme de l'intérieur ; petites pièces en verre noir
vec3 camo(vec3 p) {
    float t = CamoTime;
    NO_SHADE = 0.5;
    axesFace();
    vec3 q1 = p * vec3(17.0, 25.0, 25.0) + 4.0, q2 = p * vec3(31.0, 42.0, 42.0) + 9.0;
    vec3 c = cel(q1), c2 = cel(q2), h = celh(q1, 19.0), k = celh(q2, 23.0);
    // grand éclat penché, retaillé de facettes plus petites
    vec2 s = (h.xy - 0.5) * 1.05 + (k.xy - 0.5) * 0.45;
    vec3 n = normalize(VN + TU * s.x + TV * s.y);
    vec3 r = refl(n), e = decor(r, mix(0.6, 0.05, LARGE));
    float L = min(lum3(e), 1.5);
    float zone = nuad(p * vec3(2.0, 3.2, 3.2) + 5.0).x;
    float te = sat(0.45 + 1.9 * (zone - 0.5) + 0.46 * (h.z - 0.5) + 0.30 * r.y);
    vec3 gem = ramp6(te, hexc(0x1c0c90), hexc(0x5a1ee0), hexc(0x9a2cf2), hexc(0xd42cc8), hexc(0x2a48ff), hexc(0x16c4ff));
    gem = h.x > 0.93 ? mix(hexc(0xff9a1a), hexc(0xffd86a), k.x) : gem;
    vec3 col = gem * (0.14 + 0.85 * L * (0.4 + 0.6 * L)) + ton(e) * (0.05 + 0.5 * LARGE * fresnel(regard(n)));
    // dispersion sur les reflets forts
    col += spectre(dot(r, vec3(1.7, 2.3, 1.1)) * 1.4 + h.y) * sat(L * 1.1 - 0.8) * 0.55;
    float ar = trait(c.x, 0.016, min(PX * 14.0, 0.08)), a2 = trait(c2.x, 0.012, min(PX * 26.0, 0.10)) * 0.45;
    col = mix(col, mix(gem, vec3(0.88, 0.94, 1.0), 0.60) * (0.62 + 0.45 * L), max(ar, a2) * 0.80);
    float onde = 0.5 + 0.5 * sin(p.x * 8.0 - TAU * t / 4.0 + h.z * 2.0);
    onde *= onde * onde;
    float tw = sat(sin(TAU * t / 4.0 + k.y * 60.0 + dot(r, vec3(4.0))) * 6.0 - 5.0) * step(0.62, k.z);
    EM = gem * (0.08 + 0.42 * onde) * (0.6 + 0.4 * h.y) + ar * vec3(0.55, 0.8, 1.0) * (0.16 + 0.34 * onde) + tw * mix(gem, vec3(1.0), 0.6) * 0.8;
    // petites pièces et poignée : verre noir poli
    if (PART > 0.955 && PART < 0.9925) {
        vec3 v = decor(refl(VN), 0.05);
        EM = vec3(0.0);
        return (hexc(0x07060c) + ton(v * v * 0.5) * (0.10 + 0.6 * LARGE * fresnel(NDV)) + hexc(0x3a1a80) * (1.0 - NDV) * 0.25) * reliefMetal(0.55);
    }
    return col * reliefMetal(0.55);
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
#endif
#if !defined(SANS_POIGNEE) && !defined(COUTEAU)
        if (abs(PART - 0.985) < 0.006) reliefPoignee();
#endif
        BASE_COL = base.rgb;
        color = camo(P) * OMBRE;
    }
    color = color * lumiere * mix(ombrage, 1.0, NO_SHADE) + EM;
    fragColor = vec4(mix(color, FogColor.rgb, brouillard), 1.0);
}
