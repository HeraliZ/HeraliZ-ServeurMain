#version 150
// fichier généré par outils/generer_camos.py depuis outils/camo_gabarit.fsh (dossier du mod) : ne pas modifier ici
uniform sampler2D Sampler0;
uniform sampler2D Sampler3;
uniform sampler2D Sampler4;
uniform sampler2D Sampler6;
uniform sampler2D Sampler7;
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
vec3 hexc(int h) {
    return vec3(float((h >> 16) & 255), float((h >> 8) & 255), float(h & 255)) / 255.0;
}
float lum3(vec3 c) {
    return dot(c, vec3(0.299, 0.587, 0.114));
}
float sat(float x) {
    return clamp(x, 0.0, 1.0);
}
vec3 ramp4(float t, vec3 a, vec3 b, vec3 c, vec3 d) {
    t *= 3.0;
    return a + (b - a) * sat(t) + (c - b) * sat(t - 1.0) + (d - c) * sat(t - 2.0);
}
vec3 ton(vec3 c) {
    float m = max(max(c.r, c.g), c.b);
    return c * (1.0 + 0.10 * m) / (1.0 + 0.36 * m) * 1.12;
}
float points(vec2 q, float cs, float r0, float part, float graine, out vec3 h) {
    vec2 g = q * (1.0 / cs);
    vec2 c = floor(g);
    h = h3(c + graine);
    vec2 d = g - c - 0.3 - 0.4 * h.xy;
    float r = max(r0, 0.9 * PX) * (1.0 / cs);
    float k = r0 * (1.0 / cs) / r, x = sat(1.0 - dot(d, d) / (r * r * 3.0));
    return h.z < part ? x * x * x * k * k : 0.0;
}
float lireCase(int canal, int numero, vec2 uv, float px) {
    float e = clamp(px, 0.00390625, 0.25);
    vec2 k = clamp(uv, 0.5 * e, 1.0 - 0.5 * e);
    vec2 c = vec2(float(numero & 3), float((numero >> 2) & 3));
    vec4 s = textureLod(Sampler7, (c + vec2(k.x, 1.0 - k.y)) * 0.25, log2(e) + 7.0);
    float v = canal == 0 ? s.r : canal == 1 ? s.g : canal == 2 ? s.b : s.a;
    return v * 2.007874 - 1.007874;
}
float encrePx(float d, float px) {
    return sat(d * (0.09375 / min(px, 0.1)) + 0.5);
}
vec3 refl(vec3 n) {
    return IViewRotMat * reflect(OEIL, n);
}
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
vec3 reflet(vec3 p, vec3 d) {
    float a = dot(p, vec3(0.0, 8.0, 4.4)) - 0.56;
    vec3 r = refl(VN) + d;
    r.y += a / (1.0 + 0.6 * abs(a));
    return r * inversesqrt(dot(r, r) + 1e-6);
}
vec3 laque(vec3 col, vec3 r, float rugo, float f0, vec3 teinte) {
    float f = f0 + 0.42 * LARGE * fresnel(NDV);
    vec3 e = min(decor(r, rugo), vec3(1.4));
    return col * (1.0 - 0.6 * f) + e * (0.35 + 0.65 * e) * (teinte * f);
}
vec2 profil(vec3 p) {
    vec3 n = abs(cross(DPX, DPY));
    float z = n.y > 2.0 * n.z + n.x ? 1.0 : 0.0;
    return vec2(p.x + 0.22 * p.z * z, p.y - 0.85 * abs(p.z - 0.004) * z);
}
vec3 lisse(vec2 q) {
    return textureLod(Sampler4, q * 0.125, 3.0).rgb;
}
vec3 camo(vec3 p) {
    float t = CamoTime;
    NO_SHADE = 0.5;
    vec2 u = profil(p);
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
bool petitePiece() {
    return PART < 0.55 || PART > 0.955 && PART < 0.9925;
}
vec3 rond(vec3 n, float k) {
    vec3 u, v;
    axesArme(u, v);
    float q = dot(P - vec3(0.0, 0.1134, 0.0), v) * 26.0;
    vec2 a = PART < 0.55 ? vec2(q / (1.0 + 0.5 * q * q), 0.0) : vec2(dot(P - vec3(0.0, 0.070, 0.0), v), dot(P, u) * 0.16) * k;
    return normalize(n + TV * a.x + TU * a.y);
}
vec3 seconde() {
    axesFace();
    float ar;
    vec3 n = chanfrein(0.0036, 0.45, ar);
    if (PART > 0.978) {
        float g = LARGE * fresnel(regard(n));
        return (vec3(0.056, 0.058, 0.064) + ton(decor(refl(n), 0.55)) * (0.085 + 0.28 * g) + vec3(0.060, 0.063, 0.070) * ar) * reliefMetal(0.6);
    }
    vec3 r = refl(rond(n, 3.0)), e = decor(r, mix(0.7, 0.20, LARGE));
    vec3 c = vec3(0.034, 0.036, 0.042) + ton(e * (0.35 + 0.65 * min(e, vec3(1.0)))) * vec3(0.20, 0.215, 0.245);
    c += e * (0.35 * LARGE * fresnel(regard(n))) + vec3(0.11, 0.118, 0.135) * ar;
    return c * reliefMetal(0.85);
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
        RELIEF = mix(1.0, RELIEF, dedans);
        if (abs(PART - 0.985) < 0.006) reliefPoignee();
        BASE_COL = base.rgb;
        color = (petitePiece() ? seconde() : camo(P)) * OMBRE;
    }
    color = color * lumiere * mix(ombrage, 1.0, NO_SHADE) + EM;
    fragColor = vec4(mix(color, FogColor.rgb, brouillard), 1.0);
}
