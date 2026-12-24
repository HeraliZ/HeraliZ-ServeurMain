#version 150
// fichier généré par outils/generer_camos.py depuis outils/camo_gabarit.fsh (dossier du mod) : ne pas modifier ici
uniform sampler2D Sampler0;
uniform sampler2D Sampler3;
uniform sampler2D Sampler4;
uniform sampler2D Sampler5;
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
vec2 biais(vec3 q) {
    return q.xy + q.z * vec2(0.62, 0.83);
}
vec3 nua(vec2 q) {
    return texture(Sampler4, q * 0.125).rgb;
}
vec3 nua(vec3 q) {
    return nua(biais(q));
}
vec3 cel(vec2 q) {
    return texture(Sampler5, q * 0.125).rgb;
}
vec3 cel(vec3 q) {
    return cel(biais(q));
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
float lireCase(int canal, int numero, vec2 uv, float px) {
    float e = clamp(px, 0.00390625, 0.25);
    vec2 k = clamp(uv, 0.5 * e, 1.0 - 0.5 * e);
    vec2 c = vec2(float(numero & 3), float((numero >> 2) & 3));
    vec4 s = textureLod(Sampler7, (c + vec2(k.x, 1.0 - k.y)) * 0.25, log2(e) + 7.0);
    float v = canal == 0 ? s.r : canal == 1 ? s.g : canal == 2 ? s.b : s.a;
    return v * 2.007874 - 1.007874;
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
vec2 deplie(vec3 p) {
    return p.xy + abs(p.z) * vec2(0.25, -0.3);
}
float motif(int n, vec2 uv, float s) {
    return lireCase(3, n, uv, PX * 0.707 / s) * 0.09375 * s;
}
float net(float d) {
    return sat(d / (0.8 * PX) + 0.5);
}
vec3 bombe(float k) {
    float h = dot(P, vec3(0.0, 1.0, 0.55)) - 0.070;
    vec3 v = OEIL + VN * (2.0 * NDV) + vec3(P.x * k * -0.12, h * k / (1.0 + 3.0 * abs(h)), P.x * k * -0.12);
    return IViewRotMat * (v * inversesqrt(dot(v, v)));
}
float arete(float w) {
    vec2 g = cotesPixels() * (PX * (0.707 / w));
    vec2 t = clamp(1.0 - (0.5 - abs(quadUV)) * g, 0.0, 1.0) * clamp(g * 0.7 - 1.0, 0.0, 1.0);
    return max(t.x, t.y) * clamp(1.6 - PX * (1.5 / w), 0.0, 1.0);
}
vec3 laque(vec3 c, float rugo, float force) {
    NO_SHADE = 0.35;
    vec3 r = bombe(8.0);
    float f = 0.050 + 0.38 * LARGE * fresnel(NDV);
    vec3 col = c * (0.50 + 0.46 * min(lum3(decor(r, 0.85)), 1.1) + 0.40 * arete(0.0040));
    return (col * (1.0 - 0.6 * f) + ton(decor(r, mix(0.6, rugo, LARGE))) * (f * force)) * mix(1.0, RELIEF, 0.8);
}
vec3 camo(vec3 p) {
    float t = CamoTime;
    vec2 u = deplie(p);
    float h = u.y - 0.028, eau = step(h, 0.0);
    float y = abs(h) * (1.0 - 0.25 * eau) + eau * 0.0025 * sin(u.y * 420.0 + 3.0 * sin(u.x * 30.0));
    vec3 c = ramp4(y * 7.5, hexc(0x3f78b8), hexc(0x184385), hexc(0x0a1c4a), hexc(0x040a22));
    float dl = length(vec2(u.x + 0.330, y - 0.070)), ha = sat(1.0 - dl * 13.0);
    c += hexc(0x5c94d8) * ha * ha * 0.75;
    float lune = net(0.0165 - dl);
    c = mix(c, hexc(0xe6e0c8) * (0.72 + 0.45 * nua(vec3(p.xy * 34.0, 0.0)).x), lune);
    float d2 = motif(8, vec2(fract(u.x * (1.0 / 0.118) + 0.37), min(y * (1.0 / 0.118) + 0.02, 0.98)), 0.118);
    vec2 v = vec2(fract(u.x * (1.0 / 0.165) + 0.12), min(y * (1.0 / 0.130) + 0.05, 0.96));
    float d1 = motif(8, v, 0.150), dn = motif(8, v + vec2(0.0, 0.024), 0.150);
    c = mix(c, hexc(0x275a9c), net(d2));
    c = mix(c, mix(hexc(0x040c1e), hexc(0xbfd6f0), net(-dn) * (1.0 - 0.6 * eau)), net(d1));
    c *= 1.0 - eau * vec3(0.55, 0.48, 0.36);
    c = mix(c, hexc(0xc9dcf2), net(0.0022 - abs(h)));
    vec3 n1 = cel(vec2(u.x + 0.004 * sin(t * 0.6 + u.y * 30.0), u.y + t * 0.012) * 27.0), n2 = cel(vec2(u.x + 0.31, u.y + t * 0.008) * 46.0);
    float n = max(net((0.075 * n1.z + 0.02 - n1.y) * (1.0 / 27.0)) * step(0.30, n1.z), net((0.055 - n2.y) * (1.0 / 46.0)) * step(0.45, n2.z) * 0.7) * (1.0 - lune);
    EM = hexc(0xe6e0c8) * lune * 0.30 + vec3(0.8, 0.9, 1.0) * n * 0.25;
    return laque(mix(c, vec3(0.90, 0.94, 1.0), n), 0.05, 1.2);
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
