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
uniform vec2 CamoEtat;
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
float crete(float n, float l) {
    return sat(1.0 - abs(n - 0.5) * (1.0 / l));
}
vec2 deplie(vec3 p) {
    return p.xy + abs(p.z) * vec2(0.25, -0.3);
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
void givreEtat(float t, out float etat, out float sens) {
    etat = clamp(CamoEtat.x, 0.0, 1.0);
    sens = CamoEtat.y < 0.0 ? -1.0 : 1.0;
}
vec3 camo(vec3 p) {
    float etat, sens;
    givreEtat(CamoTime, etat, sens);
    NO_SHADE = 0.40;
    vec2 u = deplie(p);
    vec3 a = nua(p * vec3(9.0, 13.0, 13.0) + 3.0), b = nua(p * 52.0);
    const float S = 0.250;
    float x = -0.262 - u.x;
    vec2 w1 = vec2(x - floor(x * (1.0 / 0.25)) * 0.25, u.y + 0.028), w2 = vec2(u.y + 0.150, u.x + 0.118);
    bool bas = u.y < -0.020;
    float d = lireCase(3, 6, (bas ? w2 : w1) * (1.0 / S), PX * 0.707 / S) * 0.09375 * S;
    vec2 c1 = vec2(w1.x, w1.y - 0.112), c2 = vec2(w2.x, w2.y - 0.112);
    float l1 = dot(c1, c1), l2 = dot(c2, c2), flou = 0.030 * (a.x - 0.5);
    float front = 0.128 + etat * 0.215 - sqrt(bas ? l2 : l1) - flou;
    float cristal = net(min(d, front * 0.35)), brume = sat(1.0 + d * 95.0) * sat(front * 22.0);
    c1.x = 0.25 - c1.x;
    float ve = etat * 0.270 - 0.020 - sqrt(min(min(l1, l2), dot(c1, c1))) - flou + 0.030 * (b.x - 0.5), voile = sat(ve * 45.0);
    vec3 r = bombe(9.0), eA = decor(r, 0.06);
    float ar = arete(0.0105), f = LARGE * fresnel(NDV);
    float L = lum3(eA);
    L = L * (0.25 + 0.55 * L) + 0.25 * f;
    vec3 glace = ramp4(L / (L + 0.90) + 0.16 * (a.y - 0.5), hexc(0x020a1c), hexc(0x0a2c64), hexc(0x2f74bc), hexc(0xd8ecfc));
    glace += hexc(0x2c78c8) * crete(a.z, 0.035) * 0.22;
    float bordure = sat((ar * (0.35 + 1.25 * b.y) - 0.34) * 2.2);
    float dense = max(voile * sat(0.10 + 1.00 * (a.y - 0.36) + 0.35 * (b.y - 0.3) + 0.5 * ar), max(bordure * 0.85, brume * (0.30 + 0.35 * b.x)));
    float l = 0.60 + 0.42 * min(lum3(decor(r, 0.85)), 1.1);
    vec3 col = mix(glace, mix(hexc(0x4488cc), hexc(0xdcebf8), dense) * l, max(voile * 0.78, sat(dense * 1.1)));
    col = mix(col * (1.0 - 0.22 * voile * sat(1.0 + d * 240.0)), vec3(0.94, 0.98, 1.0) * l, cristal);
    float bo = sat(1.0 - abs(ve) * 60.0) * step(0.001, etat) * step(etat, 0.999);
    EM = hexc(0x8fdcff) * (bo * 0.55 + cristal * 0.07) + hexc(0xd8f0ff) * sat(b.z * 9.0 - 6.6) * max(voile, brume) * 0.30;
    return col * mix(1.0, RELIEF, 0.6);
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
