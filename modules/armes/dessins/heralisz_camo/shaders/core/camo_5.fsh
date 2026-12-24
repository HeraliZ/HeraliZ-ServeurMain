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
vec3 TU = vec3(1.0, 0.0, 0.0), TV = vec3(0.0, 1.0, 0.0);
vec2 AXE = vec2(1.0, 0.0), AXR = vec2(1.0, 0.0);
void axesFace() {
    vec3 a = dFdx(viewPos), b = dFdy(viewPos);
    AXR = vec2(DPX.x + 0.02 * DPX.z, DPY.x + 0.02 * DPY.z);
    float g = dot(a, b);
    AXE = vec2(dot(b, b) * AXR.x - g * AXR.y, dot(a, a) * AXR.y - g * AXR.x);
    a = a * AXE.x + b * AXE.y;
    TU = a * inversesqrt(dot(a, a) + 1e-37);
    TV = cross(VN, TU);
}
void axesArme(out vec3 u, out vec3 v) {
    u = DPX * AXE.x + DPY * AXE.y;
    v = DPY * AXR.x - DPX * AXR.y;
    u *= inversesqrt(dot(u, u) + 1e-37);
    v *= inversesqrt(dot(v, v) + 1e-37);
}
vec2 cotesPixels() {
    return inversesqrt(QX * QX + QY * QY + 1e-20);
}
vec3 chanfrein(float w, float force, out float ar) {
    vec2 g = cotesPixels() * (PX * (0.707 / w));
    vec2 t = clamp(1.0 - (0.5 - abs(quadUV)) * g, 0.0, 1.0) * clamp(g * 0.7 - 1.0, 0.0, 1.0);
    t *= clamp(1.6 - PX * (1.5 / w), 0.0, 1.0);
    ar = max(t.x, t.y);
    vec2 s = t * t * quadUV * (2.0 * force);
    vec3 a = dFdx(viewPos) * QY.y - dFdy(viewPos) * QX.y;
    a *= inversesqrt(dot(a, a) + 1e-37);
    return (VN + a * s.x + cross(VN, a) * s.y) * inversesqrt(1.0 + dot(s, s));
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
vec2 biais(vec3 q) {
    return q.xy + q.z * vec2(0.62, 0.83);
}
vec3 nua(vec2 q) {
    return texture(Sampler4, q * 0.125).rgb;
}
vec3 nua(vec3 q) {
    return nua(biais(q));
}
vec3 hexc(int h) {
    return vec3(float((h >> 16) & 255), float((h >> 8) & 255), float(h & 255)) / 255.0;
}
float lum3(vec3 c) {
    return dot(c, vec3(0.299, 0.587, 0.114));
}
vec3 spectre(float h) {
    return clamp(abs(fract(h + vec3(0.0, 0.6667, 0.3333)) * 6.0 - 3.0) - 1.0, 0.0, 1.0);
}
float sat(float x) {
    return clamp(x, 0.0, 1.0);
}
vec3 ramp5(float t, vec3 a, vec3 b, vec3 c, vec3 d, vec3 e) {
    t *= 4.0;
    return a + (b - a) * sat(t) + (c - b) * sat(t - 1.0) + (d - c) * sat(t - 2.0) + (e - d) * sat(t - 3.0);
}
vec3 ton(vec3 c) {
    float m = max(max(c.r, c.g), c.b);
    return c * (1.0 + 0.10 * m) / (1.0 + 0.36 * m) * 1.12;
}
vec3 refl(vec3 n) {
    return IViewRotMat * reflect(OEIL, n);
}
vec3 decor(vec3 r, float rugo) {
    return textureLod(Sampler6, r.xz * (0.5 * inversesqrt(2.0001 + 2.0 * r.y)) + 0.5, rugo * 5.0).rgb;
}
vec3 ondule(vec3 n, float f, float force) {
    vec2 w = (nua(P * f + vec3(3.7, 1.9, 0.0)).xy - 0.5) * force;
    return normalize(n + TU * w.x + TV * w.y);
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
vec2 repereMotif() {
    axesFace();
    vec3 u, v;
    axesArme(u, v);
    float s = dot(v, vec3(0.13, 1.0, 0.41)) < 0.0 ? -1.0 : 1.0;
    TV *= s;
    return vec2(dot(P, u), dot(P, v) * s);
}
vec2 reseau(vec2 q, out vec2 id) {
    const vec2 S = vec2(1.0, 1.7320508);
    vec2 a = fract(q / S) * S - 0.5 * S, b = fract(q / S - 0.5) * S - 0.5 * S;
    vec2 g = dot(a, a) < dot(b, b) ? a : b;
    id = floor((q - g) * 2.0 + 0.5);
    return g;
}
vec3 rampeOr(vec3 e) {
    float L = lum3(e);
    L = L * (0.22 + 0.80 * L);
    return ramp5(L / (L + 0.38), hexc(0x4a2604), hexc(0xb0700a), hexc(0xeeaa1c), hexc(0xffd558), hexc(0xfff4c4)) * (0.94 + 0.10 * L);
}
vec2 GEM = vec2(0.0);
vec3 HASARD = vec3(0.0);
vec3 RV = vec3(0.0);
float DANS = 0.0, NET = 0.0, FIN = 0.0, TABLE = 0.0, ARETE = 0.0, ECLAT = 0.0, GRIFFE = 0.0, ETOILE = 0.0, LUM = 0.0;
float TAILLE = 1.0;
void pave(float ech, float rayon, float seuil) {
    float t = CamoTime;
    vec2 u = repereMotif() * ech, id;
    float px = PX * 0.707 * ech;
    FIN = sat(1.35 - px * 3.6);
    NET = sat((seuil - px) * 34.0);
    vec2 g = reseau(u, id);
    vec3 h = h3(id);
    HASARD = h;
    vec2 q = g / rayon;
    GEM = q;
    float r2 = dot(q, q), r = sqrt(r2);
    vec2 o = h.xy - 0.5;
    o *= inversesqrt(dot(o, o) + 1e-4);
    vec2 f = q - vec2(dot(OEIL, TU), dot(OEIL, TV)) * (0.22 / max(NDV, 0.4));
    vec2 a = vec2(o.x * f.x + o.y * f.y, o.x * f.y - o.y * f.x);
    vec2 s = vec2(a.x < 0.0 ? -1.0 : 1.0, a.y < 0.0 ? -1.0 : 1.0);
    a = abs(a);
    bool e = a.y > a.x;
    a = e ? a.yx : a;
    float oct = a.x * 0.9239 + a.y * 0.3827;
    bool dehors = r2 > 0.50, demi = a.y > a.x * 0.4142;
    float aa = px / rayon;
    TABLE = sat((0.46 - oct) / max(aa, 0.03) + 0.5);
    vec2 d = dehors ? (demi ? vec2(0.873, 0.583) : vec2(1.03, 0.205)) : vec2(0.573, 0.237);
    ARETE = min(abs(oct - 0.46), min(a.y, dehors ? abs(a.y - a.x * 0.4142) : a.x - a.y));
    float n = (s.x > 0.0 ? 1.0 : 0.0) + (s.y > 0.0 ? 2.0 : 0.0) + (e ? 4.0 : 0.0) + (dehors ? (demi ? 16.0 : 8.0) : 0.0);
    d = (e ? d.yx : d) * s * (1.0 - TABLE);
    d = vec2(o.x * d.x - o.y * d.y, o.x * d.y + o.y * d.x);
    vec2 pt = mix((h.xy - 0.5) * 0.55 + q * 0.35, d, NET) * FIN;
    vec3 rf = refl(normalize(VN + TU * pt.x + TV * pt.y));
    RV = refl(VN);
    LUM = min(lum3(decor(rf, mix(0.30, 0.05, NET))), 1.8);
    const vec3 K = vec3(2.9, 2.1, 2.5);
    ECLAT = fract(h.z + t * 0.045 + mix(dot(RV, K), dot(rf, K) + n * 0.618 * (1.0 - TABLE), step(0.5, NET)));
    DANS = sat((1.0 - r) * rayon / max(px, 0.02) + 0.5);
    TAILLE = mix(0.30 + 0.62 * sat(dot(q, o) * 2.2 + 0.5), 1.0, sat(1.45 - r2 * 3.4));
    vec2 ga = abs(g), k = ga.y > ga.x * 1.7320508 ? vec2(0.0, 0.57735) : vec2(0.5, 0.288675);
    vec2 b = (ga - k) * 10.5;
    GRIFFE = sat((1.0 - dot(b, b)) * 1.8) * sat(1.7 - px * 9.0) * (0.35 + 0.75 * sat(dot(b, vec2(-0.5, 0.7)) * (g.y < 0.0 ? -1.0 : 1.0) + 0.3));
    float tw = sat(sin(t * 1.6 + h.x * 60.0 + dot(rf, vec3(4.0))) * 5.0 - 3.7) * step(0.86, h.y) * FIN;
    vec2 st = abs(g) * 2.0;
    ETOILE = tw * (sat(1.0 - st.x * st.y * 60.0) * sat(1.0 - max(st.x, st.y)) + sat(1.0 - r * 2.2));
}
bool pavee() {
    return PART > 0.9925 || PART > 0.9 && PART < 0.955;
}
vec3 camo(vec3 p) {
    NO_SHADE = 0.5;
    if (pavee()) {
        pave(150.0, 0.46, 0.128);
        float r2 = dot(GEM, GEM);
        float feuP = sat(abs(ECLAT - 0.5) * 8.0 - 1.2);
        float clair = mix(TAILLE * (0.66 + 0.50 * feuP), mix(0.30 + 0.70 * feuP, 0.78 + 0.22 * feuP, TABLE), NET);
        vec3 pierre = mix(mix(hexc(0x2c333f), hexc(0x4c5666), NET), vec3(1.0), clair) * (0.92 + 0.36 * LUM);
        pierre = mix(pierre, pierre * (0.45 + 1.10 * spectre(ECLAT * 2.0 + HASARD.x)), step(0.62, fract(HASARD.x * 7.0 + ECLAT * 3.0)) * mix(0.10, 0.50 * (1.0 - TABLE), NET));
        pierre *= 1.0 - 0.20 * NET * sat(1.0 - ARETE * 26.0);
        vec3 orB = ton(decor(RV, 0.35)) * vec3(0.86, 0.87, 0.90);
        vec3 serti = orB * mix(0.24, 0.34, NET) + GRIFFE * (orB * 0.8 + 0.15);
        vec3 col = mix(serti, pierre * (1.0 - 0.40 * sat(r2 * 4.0 - 3.0)), DANS);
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
        RELIEF = reliefTexture(base.rgb);
        if (abs(PART - 0.985) < 0.006) reliefPoignee();
        BASE_COL = base.rgb;
        color = camo(P) * OMBRE;
    }
    color = color * lumiere * mix(ombrage, 1.0, NO_SHADE) + EM;
    fragColor = vec4(mix(color, FogColor.rgb, brouillard), 1.0);
}
