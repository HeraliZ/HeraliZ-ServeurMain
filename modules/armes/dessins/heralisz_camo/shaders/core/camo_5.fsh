#version 150
// fichier généré par outils/generer_camos.py depuis outils/camo_gabarit.fsh (dossier du mod) : ne pas modifier ici
uniform sampler2D Sampler0;
uniform sampler2D Sampler3;
uniform sampler2D Sampler4;
uniform sampler2D Sampler6;
uniform vec4 FogColor;
uniform float CamoTime;
uniform int CamoRepos;
uniform mat3 IViewRotMat;
flat in float ombrage;
flat in vec3 lumiere;
flat in float brouillard;
flat in vec3 viewNormal;
flat in float dedans;
flat in vec2 pasRelief;
in vec2 texCoord0;
in vec2 texelCarte;
in vec3 viewPos;
in vec2 quadUV;
in vec3 repos;
flat in float partie;
out vec4 fragColor;
vec3 P = vec3(0.0);
vec3 DPX = vec3(0.0), DPY = vec3(0.0);
float PX = 1e-3;
float PART = 1.0;
vec2 QX = vec2(0.0), QY = vec2(0.0);
vec3 VN = vec3(0.0, 0.0, 1.0);
vec3 OEIL = vec3(0.0, 0.0, -1.0);
float NDV = 1.0;
float LARGE = 1.0;
float RELIEF = 1.0;
float NO_SHADE = 0.0;
vec3 EM = vec3(0.0);
vec3 BASE_COL = vec3(0.0);
void lireCarte() {
    vec2 tc = texelCarte;
    vec2 tx = dFdx(tc), ty = dFdy(tc);
    float det = QX.x * QY.y - QX.y * QY.x;
    float qi = abs(det) > 1e-20 ? 1.0 / det : 0.0;
    vec2 eu = (tx * QY.y - ty * QX.y) * qi, ev = (ty * QX.x - tx * QY.x) * qi;
    vec2 fc = tc - eu * quadUV.x - ev * quadUV.y, fd = 0.5 * (abs(eu) + abs(ev));
    vec2 lo = fc - fd, hi = fc + fd;
    vec2 ia = ceil(lo - 0.02), ib = floor(hi - 0.98);
    ia = vec2(ib.x > ia.x ? ia.x : floor(lo.x), ib.y > ia.y ? ia.y : floor(lo.y));
    ib = vec2(ib.x > ia.x ? ib.x : ceil(hi.x) - 1.0, ib.y > ia.y ? ib.y : ceil(hi.y) - 1.0);
    vec2 sa = clamp(ia + 0.5, lo, hi), ec = clamp(ib + 0.5, lo, hi) - sa;
    vec2 inv = step(vec2(0.25), ec) / max(ec, vec2(0.25));
    vec4 a = texelFetch(Sampler3, ivec2(ia), 0);
    vec4 b = texelFetch(Sampler3, ivec2(ib.x, ia.y), 0);
    vec4 c = texelFetch(Sampler3, ivec2(ia.x, ib.y), 0);
    if (abs(b.a - a.a) + abs(c.a - a.a) > 0.01) {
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
void preparerPoint() {
    vec3 s = abs(DPX) + abs(DPY);
    PX = max(sqrt(dot(s, s)), 1e-6);
    VN = viewNormal;
    OEIL = viewPos * inversesqrt(dot(viewPos, viewPos) + 1e-12);
    NDV = clamp(-dot(OEIL, VN), 0.0, 1.0);
    vec2 g = QX * QX + QY * QY;
    LARGE = clamp(1.35 - 4.0 * sqrt(max(g.x, g.y)) * 0.55, 0.0, 1.0);
}
vec2 cotesPixels() {
    return inversesqrt(QX * QX + QY * QY + 1e-20);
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
vec3 hexc(int h) {
    return vec3(float((h >> 16) & 255), float((h >> 8) & 255), float(h & 255)) / 255.0;
}
float lum3(vec3 c) {
    return dot(c, vec3(0.299, 0.587, 0.114));
}
float sat(float x) {
    return clamp(x, 0.0, 1.0);
}
vec3 ramp5(float t, vec3 a, vec3 b, vec3 c, vec3 d, vec3 e) {
    t *= 4.0;
    return a + (b - a) * sat(t) + (c - b) * sat(t - 1.0) + (d - c) * sat(t - 2.0) + (e - d) * sat(t - 3.0);
}
vec3 refl(vec3 n) {
    return IViewRotMat * reflect(OEIL, n);
}
vec3 decor(vec3 r, float rugo) {
    return textureLod(Sampler6, r.xz * (0.5 * inversesqrt(2.0001 + 2.0 * r.y)) + 0.5, rugo * 5.0).rgb;
}
float reliefMetal(float k) {
    float d = RELIEF - 1.0;
    return 1.0 + k * d * smoothstep(0.2, 0.42, abs(d)) * (d < 0.0 ? 1.0 : 0.35);
}
float reliefTexture(vec3 base) {
    vec2 a = texCoord0 + pasRelief, b = texCoord0 - pasRelief;
    vec4 s = textureLod(Sampler0, a, 0.0) + textureLod(Sampler0, b, 0.0) + textureLod(Sampler0, vec2(a.x, b.y), 0.0)
           + textureLod(Sampler0, vec2(b.x, a.y), 0.0);
    float m = lum3(s.rgb) / max(s.a, 0.5);
    vec2 f = fwidth(texCoord0) / pasRelief;
    float r = clamp((lum3(base) + 0.03) / (m + 0.03), 0.3, 1.8) * clamp(0.86 + 0.9 * m, 0.86, 1.14);
    return mix(r, 1.0, clamp(max(f.x, f.y) * 1.6 - 1.0, 0.0, 1.0));
}
float OMBRE = 1.0;
void reliefPoignee() {
    float k = 1.0 - smoothstep(0.0004, 0.0008, PX);
    if (k <= 0.0) return;
    vec3 u = dFdx(viewPos) * QY.y - dFdy(viewPos) * QX.y;
    u *= inversesqrt(dot(u, u) + 1e-37);
    vec2 q = quadUV * cotesPixels() * (PX * 233.0);
    vec2 S = vec2(1.0, 1.7320508);
    vec2 a = mod(q, S) - 0.5 * S, b = mod(q - 0.5 * S, S) - 0.5 * S;
    vec2 g = (dot(a, a) < dot(b, b) ? a : b) / 0.44;
    float r2 = dot(g, g);
    float bosse = sat(1.0 - r2);
    vec2 s = r2 < 1.0 ? g * 0.85 * k : vec2(0.0);
    VN = normalize(VN + u * s.x + cross(VN, u) * s.y);
    OMBRE = 1.0 - 0.38 * k * sat(1.0 - bosse * 2.5);
}
vec3 orFin(vec3 e) {
    float L = lum3(e);
    L = L * (0.35 + 0.65 * L);
    return ramp5(L / (L + 0.42), hexc(0x1f0f02), hexc(0x8a560c), hexc(0xdb9b22), hexc(0xffd878), hexc(0xfff8e0)) * (0.96 + 0.06 * L);
}
vec2 reseau(vec2 q, out vec2 id) {
    const vec2 S = vec2(1.0, 1.7320508);
    vec2 a = fract(q / S) * S - 0.5 * S, b = fract(q / S - 0.5) * S - 0.5 * S;
    vec2 g = dot(a, a) < dot(b, b) ? a : b;
    id = floor((q - g) * 2.0 + 0.5);
    return g;
}
vec3 bombe(vec3 p, float k) {
    vec3 v = vec3(p.x * 0.16, abs(p.y + 0.03) - 0.100, p.z * 3.0) * k;
    return v / (1.0 + 0.75 * abs(v.y));
}
float arete(float w) {
    vec2 g = inversesqrt(QX * QX + QY * QY + 1e-20) * (PX * (0.707 / w));
    vec2 t = clamp(1.0 - (0.5 - abs(quadUV)) * g, 0.0, 1.0) * clamp(g * 0.7 - 1.0, 0.0, 1.0);
    return max(t.x, t.y) * sat(1.6 - PX * (1.5 / w));
}
vec2 plan(vec3 p, float droit, out vec3 X, out vec3 Y) {
    vec3 a = abs(cross(DPX, DPY)) * 1e4;
    bool bout = a.x > a.y && a.x > a.z, dessus = a.y > a.z * 1.05;
    float k = bout || droit < 0.5 ? 1.0 : sqrt(dot(a.yz, a.yz)) / max(max(a.y, a.z), 1e-12);
    X = bout ? vec3(0.0, 0.0, 1.0) : vec3(1.0, 0.0, 0.0);
    Y = (dessus && !bout ? vec3(0.0, 0.0, 1.0) : vec3(0.0, 1.0, 0.0)) * k;
    return vec2(dot(p, X), dot(p, Y));
}
vec3 incline(vec3 v) {
    vec3 a = dFdx(viewPos), b = dFdy(viewPos);
    vec2 f = vec2(dot(DPX, v), dot(DPY, v));
    float aa = dot(a, a), bb = dot(b, b), g = dot(a, b);
    vec3 t = a * (bb * f.x - g * f.y) + b * (aa * f.y - g * f.x);
    return normalize(VN + t * (sqrt(aa / max(dot(DPX, DPX), 1e-20)) / max(aa * bb - g * g, aa * bb * 1e-4 + 1e-30)));
}
vec2 GEM = vec2(0.0);
vec3 HASARD = vec3(0.0);
vec3 LISSE = vec3(0.0);
float DANS = 0.0, NET = 0.0, FIN = 0.0, TABLE = 0.0, ARETE = 0.0, ECLAT = 0.0, ETOILE = 0.0, LUM = 0.0, MASSE = 0.0, FLECHE = 0.0;
float TAILLE = 1.0;
const float FILET = 0.016;
void pave(float ech, float rayon, float seuil) {
    float t = CamoTime;
    vec3 X, Y;
    vec2 u = plan(P, 1.0, X, Y) * ech, id;
    float px = PX * 0.707 * ech;
    FIN = sat(1.35 - px * 3.6);
    NET = sat((seuil - px) * 34.0);
    u += (textureLod(Sampler4, u * 0.020, 3.0).rg - 0.5) * 0.9;
    vec2 g = reseau(u, id);
    vec3 h = h3(id);
    HASARD = h;
    vec2 q = g / rayon, ga = abs(g);
    GEM = q;
    float r2 = dot(q, q), r = sqrt(r2);
    vec2 o = h.xy - 0.5;
    o *= inversesqrt(dot(o, o) + 1e-4);
    vec2 a = vec2(o.x * q.x + o.y * q.y, o.x * q.y - o.y * q.x);
    vec2 s = vec2(a.x < 0.0 ? -1.0 : 1.0, a.y < 0.0 ? -1.0 : 1.0);
    a = abs(a);
    bool e = a.y > a.x;
    a = e ? a.yx : a;
    float oct = a.x * 0.9239 + a.y * 0.3827;
    bool dehors = r2 > 0.52, demi = a.y > a.x * 0.4142;
    TABLE = sat((0.50 - oct) / max(px / rayon, 0.03) + 0.5);
    vec2 d = dehors ? (demi ? vec2(0.873, 0.583) : vec2(1.03, 0.205)) : vec2(0.573, 0.237);
    ARETE = min(abs(oct - 0.50), min(a.y, dehors ? abs(a.y - a.x * 0.4142) : a.x - a.y));
    FLECHE = TABLE * sat((0.085 - min(a.y, (a.x - a.y) * 0.7071)) * 16.0) * sat(r * 6.0 - 0.8) * sat((0.060 - px) * 40.0);
    float n = (s.x > 0.0 ? 1.0 : 0.0) + (s.y > 0.0 ? 2.0 : 0.0) + (e ? 4.0 : 0.0) + (dehors ? (demi ? 16.0 : 8.0) : 0.0);
    d = (e ? d.yx : d) * s * (1.0 - TABLE);
    d = vec2(o.x * d.x - o.y * d.y, o.x * d.y + o.y * d.x);
    vec2 pt = mix((h.xy - 0.5) * 0.45 + q * 0.35, d + (h.yz - 0.5) * 0.24, NET) * FIN;
    vec3 rv = refl(incline(bombe(P, 3.8))), rf = normalize(rv + vec3(pt.x, pt.y, 0.6 * (pt.x - pt.y)) * 1.5);
    LISSE = decor(rv, 0.40);
    MASSE = min(lum3(LISSE), 1.4);
    LUM = min(lum3(decor(rf, mix(0.30, 0.05, NET))), 1.8);
    float al = dot(NET > 0.5 ? rf : rv, vec3(2.9, 2.1, 2.5)) + (NET > 0.5 ? n * 0.618 * (1.0 - TABLE) : 0.0);
    ECLAT = fract(h.z + t * 0.030 + al);
    DANS = sat(min((1.0 - r) * rayon, 0.5 - max(ga.x, dot(ga, vec2(0.5, 0.8660254))) - FILET) / max(px, 0.02) + 0.5);
    TAILLE = mix(0.30 + 0.62 * sat(dot(q, o) * 2.2 + 0.5), 1.0, sat(1.45 - r2 * 3.4));
    float tw = sat(sin(t * 0.8 + h.x * 60.0) * 3.0 - 2.0) * step(0.90, h.y) * FIN;
    ETOILE = tw * sat(1.05 - r) * (sat(1.0 - ga.x * ga.y * 250.0) + sat(1.0 - r * 3.0));
}
bool pavee() {
    return PART > 0.9925 || PART > 0.9 && PART < 0.955;
}
vec3 camo(vec3 p) {
    NO_SHADE = 0.7;
    if (pavee()) {
        pave(62.0, 0.535, 0.117);
        float r2 = dot(GEM, GEM);
        float feuP = sat(abs(ECLAT - 0.5) * 6.0 - 0.60), mir = sat(LUM * 1.6 - 0.30);
        float clair = mix(TAILLE * (0.55 + 0.50 * feuP), mix(0.04 + 0.70 * feuP + 0.40 * mir, 0.50 + 0.26 * feuP + 0.34 * mir, TABLE), NET);
        clair *= 1.0 - 0.45 * FLECHE;
        vec3 pierre = mix(mix(hexc(0x4a5466), hexc(0x10141d), NET), vec3(1.0), sat(clair));
        float c = fract(HASARD.x * 7.0 + ECLAT * 3.0);
        vec3 feuC = c < 0.10 ? vec3(0.32, 0.56, 1.15) : c < 0.18 ? vec3(0.72, 0.42, 1.15) : vec3(1.15, 0.90, 0.50);
        pierre = mix(pierre, feuC * (0.45 + 0.70 * clair), c < 0.27 ? mix(0.15, 0.80 * (1.0 - TABLE), NET) : 0.0);
        pierre *= (0.82 + 0.40 * MASSE) * (1.0 - 0.50 * NET * sat(1.0 - ARETE * 34.0));
        pierre += 0.35 * sat(LUM - 0.95);
        vec3 serti = hexc(0x1a1003) + LISSE * vec3(0.30, 0.19, 0.06);
        vec3 col = mix(serti, pierre * (1.0 - 0.30 * sat(r2 * 5.0 - 4.0)), DANS);
        vec3 loin = vec3(0.86, 0.89, 0.95) * ((0.50 + 0.50 * MASSE) * (0.80 + 0.40 * HASARD.z));
        EM = (pierre * (0.10 * DANS) + vec3(1.25, 1.22, 1.15) * ETOILE) * FIN;
        return mix(loin, col, FIN);
    }
    RELIEF = reliefTexture(BASE_COL);
    vec3 r = refl(incline(bombe(p, 4.2)));
    return orFin((decor(r, 0.05) * 0.78 + decor(r, 0.5) * 0.26) * (1.0 + 0.75 * arete(0.0036))) * reliefMetal(PART > 0.978 ? 0.30 : 0.85);
}
void main() {
    vec4 base = texture(Sampler0, texCoord0);
    if (base.a < 0.1) {
        discard;
    }
    lirePoint();
    vec3 color = base.rgb;
    const float SEUIL = 0.35;
    if (dedans > 0.5 && PART > SEUIL) {
        preparerPoint();
        if (abs(PART - 0.985) < 0.006) reliefPoignee();
        BASE_COL = base.rgb;
        color = camo(P) * OMBRE;
    }
    color = color * lumiere * mix(ombrage, 1.0, NO_SHADE) + EM;
    fragColor = vec4(mix(color, FogColor.rgb, brouillard), 1.0);
}
