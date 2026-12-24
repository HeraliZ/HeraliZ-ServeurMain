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
vec3 cel(vec2 q) {
    return texture(Sampler5, q * 0.125).rgb;
}
vec3 cel(vec3 q) {
    return cel(biais(q));
}
vec3 celh(vec3 q, float graine) {
    float n = texelFetch(Sampler5, ivec2(floor(fract(biais(q) * 0.125) * 512.0)), 0).b;
    return h3(vec2(floor(n * 1023.0 + 0.5), graine));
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
vec3 ton(vec3 c) {
    float m = max(max(c.r, c.g), c.b);
    return c * (1.0 + 0.10 * m) / (1.0 + 0.36 * m) * 1.12;
}
float pres(float w) {
    return sat(w / PX * 0.5 - 1.0);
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
float crete(float n, float l) {
    return sat(1.0 - abs(n - 0.5) * (1.0 / l));
}
float paillettes(vec3 p, float ech, vec3 r, float part) {
    vec3 c = cel(p * ech);
    float al = fract(c.z * 7.0 + dot(r, vec3(2.7, 3.3, 2.1)));
    return sat((al - 1.0 + part) / part) * sat(1.0 - c.y * 2.6) * pres(1.0 / ech);
}
void givreEtat(float t, out float etat, out float sens) {
    etat = clamp(CamoEtat.x, 0.0, 1.0);
    sens = CamoEtat.y < 0.0 ? -1.0 : 1.0;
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
    vec3 acier = mix(hexc(0x0a1a3a), hexc(0x28589e), sat(a.y * 0.6 + 0.45 * lum3(eA))) * (0.55 + 0.6 * lum3(eA)) + ton(eA) * hexc(0x9cc8ff) * (0.10 + 0.55 * LARGE * fresnel(regard(n0)));
    acier += hexc(0x8ac4ff) * paillettes(p, 240.0, r0, 0.05) * 0.6 + hexc(0x9cc8ff) * ar * 0.12;
    vec3 c = cel(p * vec3(6.0, 8.0, 8.0));
    float e = etat * etat * (3.0 - 2.0 * etat);
    float plume = max(crete(b.x, 0.10), crete(d.y, 0.09));
    float front = e * 1.35 - 0.12 - c.y + 0.16 * (b.x - 0.5) + 0.12 * (d.x - 0.5);
    float givre = sat(front * 24.0);
    float mince = sens > 0.0 ? 1.0 : sat(etat * 1.7);
    float epais = sat(front * 4.0) * mince * (0.45 + 0.75 * a.x);
    float bo = givre * sat(1.0 - front * 8.0) * step(0.0, sens) * step(etat, 0.999);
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
    if (sens < 0.0) {
        vec3 h = vec3(0.0);
        float g = points(biais(p), 0.0085, 0.0022, 0.55, 9.0, h) * sat(-front * 6.0) * sat(1.6 + front * 2.6) * sat(etat * 3.0);
        col = mix(col, acier * 0.55 + eA * 0.55, sat(g * 1.6));
    }
    EM = vec3(0.88, 0.96, 1.0) * paillettes(p + 0.21, 280.0, refl(n), 0.07) * givre * (0.6 + 0.8 * epais) + hexc(0x8fd8ff) * bo * 0.75 + hexc(0x5ab8ff) * givre * (1.0 - epais) * 0.05;
    return col * reliefMetal(0.5);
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
