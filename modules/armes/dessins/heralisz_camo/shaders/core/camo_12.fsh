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
float h1(vec2 p) {
    vec3 q = fract(vec3(p.xyx) * 0.1031);
    q += dot(q, q.yzx + 33.33);
    return fract((q.x + q.y) * q.z);
}
vec2 biais(vec3 q) {
    return q.xy + q.z * vec2(0.62, 0.83);
}
vec3 nuad(vec3 q) {
    return textureLod(Sampler4, biais(q) * 0.125, 3.0).rgb;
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
vec3 ramp5(float t, vec3 a, vec3 b, vec3 c, vec3 d, vec3 e) {
    t *= 4.0;
    return a + (b - a) * sat(t) + (c - b) * sat(t - 1.0) + (d - c) * sat(t - 2.0) + (e - d) * sat(t - 3.0);
}
vec3 ton(vec3 c) {
    float m = max(max(c.r, c.g), c.b);
    return c * (1.0 + 0.10 * m) / (1.0 + 0.36 * m) * 1.12;
}
float pres(float w) {
    return sat(w / PX * 0.5 - 1.0);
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
float hexa(vec2 q, out vec2 id) {
    const vec2 S = vec2(1.0, 1.7320508);
    vec2 a = fract(q / S) * S - 0.5 * S, b = fract(q / S - 0.5) * S - 0.5 * S;
    vec2 g = dot(a, a) < dot(b, b) ? a : b;
    id = q - g;
    g = abs(g);
    return 0.5 - max(g.x, dot(g, vec2(0.5, 0.8660254)));
}
vec3 orFin(vec3 e) {
    float L = lum3(e);
    L = L * (0.35 + 0.65 * L);
    return ramp5(L / (L + 0.42), hexc(0x1f0f02), hexc(0x8a560c), hexc(0xdb9b22), hexc(0xffd878), hexc(0xfff8e0)) * (0.96 + 0.06 * L);
}
vec3 incline(vec3 v) {
    vec3 a = dFdx(viewPos), b = dFdy(viewPos);
    vec2 f = vec2(dot(DPX, v), dot(DPY, v));
    float aa = dot(a, a), bb = dot(b, b), g = dot(a, b);
    vec3 t = a * (bb * f.x - g * f.y) + b * (aa * f.y - g * f.x);
    return normalize(VN + t * (sqrt(aa / max(dot(DPX, DPX), 1e-20)) / max(aa * bb - g * g, aa * bb * 1e-4 + 1e-30)));
}
vec2 plan(vec3 p, float droit, out vec3 X, out vec3 Y) {
    vec3 a = abs(cross(DPX, DPY)) * 1e4;
    bool bout = a.x > a.y && a.x > a.z, dessus = a.y > a.z * 1.05;
    float k = bout || droit < 0.5 ? 1.0 : sqrt(dot(a.yz, a.yz)) / max(max(a.y, a.z), 1e-12);
    X = bout ? vec3(0.0, 0.0, 1.0) : vec3(1.0, 0.0, 0.0);
    Y = (dessus && !bout ? vec3(0.0, 0.0, 1.0) : vec3(0.0, 1.0, 0.0)) * k;
    return vec2(dot(p, X), dot(p, Y));
}
vec3 camo(vec3 p) {
    NO_SHADE = 0.35;
    const float ECH = 19.0;
    vec3 X, Y;
    vec2 u = plan(p, 0.0, X, Y) * ECH, id;
    float h = hexa(u, id);
    vec2 g = u - id;
    float a = h1(floor(id * 2.0 + 0.5));
    float essaim = a * 0.62 + nuad(vec3(id / ECH, 0.0) * vec3(3.4, 4.6, 1.0) + 6.3).x * 1.05;
    float dore = step(1.02, essaim), miel = step(0.945, essaim) * (1.0 - dore);
    float joint = sat((0.045 - h) / max(PX * ECH, 0.02) + 0.5), bis = sat(1.0 - (h - 0.045) * 11.0) * pres(0.012);
    vec2 s = g * (bis * 1.3 + 0.10) + (vec2(a, fract(a * 7.3)) - 0.5) * 0.10;
    vec3 n = incline(X * s.x + Y * s.y), r = refl(n), m = decor(r, 0.55), net = decor(r, 0.14);
    vec3 noir = hexc(0x131417) * (0.80 + 0.35 * a) + m * (0.035 + 0.13 * bis + 0.25 * fresnel(regard(n)));
    float prof = sat(h * 2.4 + 0.10 - 0.55 * g.y);
    vec3 ambre = ramp4(prof, hexc(0x4a1c00), hexc(0xa84e02), hexc(0xef9a10), hexc(0xffd45c)) * (0.62 + 0.40 * lum3(m)) + net * net * 0.14;
    vec3 col = dore > 0.5 ? orFin(net * 0.8 + 0.16 + 0.20 * bis) : miel > 0.5 ? ambre : noir;
    float bat = 0.675 + 0.325 * sin(CamoTime * 0.9 + a * 40.0);
    EM = hexc(0xffa81e) * (dore * (joint * 0.55 + bis * 0.16 + 0.10) * bat + miel * (1.0 - joint) * 0.10 * prof);
    return mix(col * reliefMetal(0.8), hexc(0x050506), joint);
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
