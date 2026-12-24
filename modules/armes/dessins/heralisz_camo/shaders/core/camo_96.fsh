#version 150
// fichier généré par outils/generer_camos.py depuis outils/camo_gabarit.fsh (dossier du mod) : ne pas modifier ici
uniform sampler2D Sampler0;
uniform sampler2D Sampler3;
uniform sampler2D Sampler4;
uniform sampler2D Sampler5;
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
const float TAU = 6.2831853;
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
vec3 nuad(vec3 q) {
    return textureLod(Sampler4, biais(q) * 0.125, 3.0).rgb;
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
vec3 ramp5(float t, vec3 a, vec3 b, vec3 c, vec3 d, vec3 e) {
    t *= 4.0;
    return a + (b - a) * sat(t) + (c - b) * sat(t - 1.0) + (d - c) * sat(t - 2.0) + (e - d) * sat(t - 3.0);
}
float trait(float d, float w, float px) {
    float ww = max(w, 0.5 * px);
    return sat((ww - abs(d)) / px + 0.5) * (w / ww);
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
vec3 rampeOr(vec3 e) {
    float L = lum3(e);
    L = L * (0.22 + 0.80 * L);
    return ramp5(L / (L + 0.38), hexc(0x4a2604), hexc(0xb0700a), hexc(0xeeaa1c), hexc(0xffd558), hexc(0xfff4c4)) * (0.94 + 0.10 * L);
}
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
