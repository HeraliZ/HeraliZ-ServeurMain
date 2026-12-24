#version 150
// fichier généré par outils/generer_camos.py depuis outils/camo_gabarit.fsh (dossier du mod) : ne pas modifier ici
#define CAMO_ID 57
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
vec3 ramp4(float t, vec3 a, vec3 b, vec3 c, vec3 d) {
    t *= 3.0;
    return a + (b - a) * sat(t) + (c - b) * sat(t - 1.0) + (d - c) * sat(t - 2.0);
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
float crete(float n, float l) {
    return sat(1.0 - abs(n - 0.5) * (1.0 / l));
}
vec2 reseau(vec2 q, out vec2 id) {
    const vec2 S = vec2(1.0, 1.7320508);
    vec2 a = fract(q / S) * S - 0.5 * S, b = fract(q / S - 0.5) * S - 0.5 * S;
    vec2 g = dot(a, a) < dot(b, b) ? a : b;
    id = floor((q - g) * 2.0 + 0.5);
    return g;
}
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
    vec3 col = base * (0.50 + 0.62 * lum3(e)) + ton(v) * mix(clair, vec3(1.0), 0.5) * (0.055 + 0.50 * f);
    vec3 g = cel(q * 26.0);
    float al = fract(g.z * 9.0 + dot(r, vec3(3.1, 2.3, 2.7)));
    col += clair * step(0.90, al) * sat(1.0 - g.y * 2.4) * pres(0.004) * (0.25 + base * 0.9);
    EM = base * lueur * (0.85 + 0.15 * sin(t * 0.7 + nuage * 8.0));
    return col;
}
vec3 NL = vec3(0.0, 0.0, 1.0);
vec3 RL = vec3(0.0, 1.0, 0.0);
float TEINTE = 0.8, BRILLE = 0.8, RUGO = 0.12;
void preparerLame(vec3 p) {
    repereAxes();
    NL = normalize(VN + TU * (p.x * 0.75) + TV * (p.y * 4.2));
    RL = refl(NL);
}
vec3 polir(vec3 base) {
    vec3 e = decor(RL, RUGO) * 0.62 + decor(RL, RUGO + 0.40) * 0.40;
    float f = fresnel(regard(NL)) * LARGE;
    return base * (0.40 + 0.40 * min(lum3(e), 1.25)) + ton(min(e, vec3(2.2))) * mix(vec3(1.0), clamp(base * 1.7, 0.0, 1.35), TEINTE) * (BRILLE * (0.30 + 0.45 * f));
}
float brosse(vec3 p) {
    return nua(vec2(p.x * 5.0, (p.y + p.z * 0.6) * 130.0)).x;
}
vec3 caoutchouc(vec3 p) {
    vec2 id, g = reseau(repereAxes() * 105.0, id);
    float d = pres(0.012), r2 = dot(g, g) * 5.5;
    vec3 n = normalize(VN + (TU * g.x + TV * g.y) * (r2 < 1.0 ? 1.3 : 0.0) * d);
    vec3 e = decor(refl(n), 0.62);
    return mix(hexc(0x0b0b0d), hexc(0x2a2c32), mix(0.62, sat(1.35 - r2), d)) * (0.70 + 0.6 * lum3(e)) + e * 0.03;
}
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
vec3 lameGemme(vec3 p) {
    preparerLame(p);
    vec3 pf = (TU * 0.0 + vec3(dot(OEIL, TU), dot(OEIL, TV), 0.0)) * 0.30;
    vec3 q = p * vec3(3.6, 9.0, 9.0);
    return gemme(q + vec3(61.5, 11.3, 0.0), pf, NL, hexc(0x05020c), hexc(0x201048), hexc(0x6242c8), hexc(0xc0b0ff), 0.09);
}
const vec3 INSERT = CAMO_ID == 55 ? vec3(0.40, 0.055, 0.10) : CAMO_ID == 56 ? vec3(0.063, 0.19, 0.47) : CAMO_ID == 57 ? vec3(0.18, 0.11, 0.35) : vec3(0.08, 0.37, 0.26);
vec3 lame(vec3 p) {
    return lameGemme(p);
}
vec3 manche(vec3 p) {
    return caoutchouc(p);
}
vec3 camo(vec3 p) {
    NO_SHADE = 0.30;
    if (PART > 0.71 && PART < 0.78) return manche(p);
    if (PART > 0.78 && PART < 0.88) return corde(p, INSERT);
    if (PART < 0.46 || PART > 0.53 && PART < 0.60) {
        preparerLame(p * vec3(0.6, 0.5, 1.0));
        bool mat_ = PART > 0.53, bras = PART < 0.28, insert = PART > 0.28 && PART < 0.36;
        vec3 a = mat_ ? hexc(0x1b1c1f) : bras ? hexc(0x0c0d10) : insert ? INSERT * 0.88 : hexc(0x0d0e11);
        vec3 b = mat_ ? hexc(0x232428) : bras ? hexc(0x212329) : insert ? INSERT * 1.10 : hexc(0x1e2026);
        TEINTE = insert ? 0.7 : 0.0;
        BRILLE = mat_ ? 0.28 : bras ? 0.55 : insert ? 0.80 : 0.85;
        RUGO = 0.22;
        return polir(mix(a, b, brosse(p)));
    }
    vec3 c = lame(p);
    if (abs(PART - 0.68) < 0.02) {
        EM = vec3(0.0);
        float s = max(max(BASE_COL.r, BASE_COL.g), BASE_COL.b) - min(min(BASE_COL.r, BASE_COL.g), BASE_COL.b);
        vec3 e = decor(refl(VN), 0.35);
        c = mix(hexc(0x121317) * (0.7 + 0.5 * lum3(e)) + e * 0.05, c * (0.8 + 0.4 * lum3(BASE_COL)), sat(s * 7.0 - 0.85));
    }
    return c;
}
void main() {
    vec4 base = texture(Sampler0, texCoord0);
    if (base.a < 0.1) {
        discard;
    }
    lirePoint();
    vec3 color = base.rgb;
    const float SEUIL = 0.15;
    if (dedans > 0.5 && PART > SEUIL) {
        preparerPoint();
        RELIEF = reliefTexture(base.rgb);
        BASE_COL = base.rgb;
        color = camo(P) * OMBRE;
    }
    color = color * lumiere * mix(ombrage, 1.0, NO_SHADE) + EM;
    fragColor = vec4(mix(color, FogColor.rgb, brouillard), 1.0);
}
