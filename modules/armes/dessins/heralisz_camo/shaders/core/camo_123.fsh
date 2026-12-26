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
void axesArme(out vec3 u, out vec3 v) {
    u = DPX * AXE.x + DPY * AXE.y;
    v = DPY * AXR.x - DPX * AXR.y;
    u *= inversesqrt(dot(u, u) + 1e-37);
    v *= inversesqrt(dot(v, v) + 1e-37);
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
vec3 nuad(vec3 q) {
    return textureLod(Sampler4, biais(q) * 0.125, 3.0).rgb;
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
vec3 NL = vec3(0.0, 0.0, 1.0);
vec3 RL = vec3(0.0, 1.0, 0.0);
float TEINTE = 0.8, BRILLE = 0.8, RUGO = 0.12;
void preparerLame(vec3 p) {
    repereAxes();
    NL = normalize(VN + TU * (p.x * 0.75) + TV * (p.y * 4.2));
    RL = refl(NL);
}
float longueur(vec3 p) {
    return sat(p.x + 0.5);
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
flat in ivec4 kCoul;
flat in ivec4 kManche;
flat in vec4 kNombre;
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
    vec3 w = nuad(p * vec3(7.0, 16.0, 16.0) + g) - 0.5, b = nua(p * vec3(24.0, 54.0, 54.0));
    float ech = kStyle == 0 ? 11.0 : kStyle == 1 ? 19.0 : kStyle == 3 ? 15.0 : 11.0;
    vec3 qc = p * ech * vec3(1.0, kStyle == 0 ? 1.9 : 1.0, 1.0) + w * (kStyle == 0 ? 1.1 : kStyle == 1 ? 0.8 : 0.3);
    vec3 c = cel(qc), h = celh(qc, 13.0);
    float px = PX * ech * 0.8;
    if (kStyle == 0) {
        float fe = trait(c.x, 0.068, px);
        base = mix(C0 * (0.80 + 0.40 * h.x + 0.2 * (b.x - 0.5)), C1 * 1.1, fe);
        EM = C1 * fe * 0.24;
        matiere(mix(0.2, 1.0, fe), mix(0.75, 1.15, fe), mix(0.10, 0.18, fe));
    } else if (kStyle == 1) {
        float r = 0.30 + 0.10 * h.x, d = c.y + 0.10 * (b.x - 0.5);
        float an = sat((0.085 - abs(d - r)) / max(px, 0.02) + 0.5) * step(0.22, fract(h.y + b.y * 0.9));
        base = mix(mix(C0, C1, sat((r - d) * 9.0)), C2, an) * (0.86 + 0.28 * b.z);
        matiere(0.2, 0.62, 0.32);
    } else if (kStyle == 2) {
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
        float r = 0.10 + 0.24 * h.x * h.x + 0.05 * (b.x - 0.5);
        float go = step(0.32, h.y) * sat((r - c.y) / max(px, 0.02) + 0.5);
        vec3 c2 = cel(qc * 2.3 + 3.0);
        float pe = step(0.55, c2.z) * sat((0.16 - c2.y) / max(px * 2.3, 0.03) + 0.5);
        base = mix(C0 * (0.88 + 0.24 * b.z), h.z < 0.5 ? C1 : C2, go);
        base = mix(base, h.z < 0.5 ? C2 : C1, pe * (1.0 - go));
        matiere(0.25, 0.85, 0.18);
    } else if (kStyle == 4) {
        float bra = crete(w.x + 0.5 + 0.10 * (b.x - 0.5), 0.018);
        base = mix(C0 * 1.3, C2, bra);
        vec2 u = (p.xy + vec2(0.0, p.z * 0.5)) * 10.5, k = floor(u);
        vec3 j = h3(k + 41.0);
        float R = 0.30 + 0.14 * j.z;
        vec2 o = u - k - R - (1.0 - 2.0 * R) * j.xy;
        float a5 = abs(fract(atan(o.y, o.x) * (5.0 / TAU) + j.y) - 0.5) * 2.0, r = length(o) / R;
        float bo = 0.98 - 0.52 * a5 * a5 - 0.16 * sat(1.0 - a5 * 5.0);
        float pt = PX * 10.5 * 0.8 / R, pet = step(0.24, j.x) * sat((bo - r) / pt + 0.5);
        vec3 rose = mix(C1 * 0.62, mix(C1 * 1.05, vec3(1.0), 0.45), sat(r * 2.2 - 0.25)) * (1.0 - 0.25 * a5 * a5);
        base = mix(base, rose, pet);
        matiere(0.35, 1.0 - 0.5 * pet, 0.08 + 0.2 * pet);
    } else if (kStyle == 5) {
        vec3 d = abs(nuad(p * vec3(3.4, 8.0, 8.0) + 0.6 * w + 5.0) - 0.5);
        vec3 fd = max(fwidth(d), vec3(1e-4)), m = clamp((vec3(0.030, 0.024, 0.027) - d) / fd + 0.5, 0.0, 1.0);
        base = mix(mix(mix(C0 * (0.92 + 0.16 * b.x), C1, m.x), C2, m.y), C3, m.z);
        matiere(0.2, 0.75, 0.22);
    } else if (kStyle == 6) {
        vec2 v = vec2(p.x - 0.05, (p.y + p.z * 0.4) * 2.2);
        float r = length(v) + 1e-4, da = (fract(atan(v.y, v.x) * (11.0 / TAU)) - 0.5) * (TAU / 11.0);
        float an = r * cos(da) * (1.0 - 0.09 * cos(da * 11.0)) * 9.5, pt = PX * 1.6;
        float to = max(trait(TAU / 22.0 * r - abs(r * sin(da)), 0.0052, pt), trait((abs(fract(an) - 0.5) - 0.5) / 9.5, 0.0046, pt));
        base = mix(mix(C0, C1, w.y + 0.5) * (0.86 + 0.28 * b.x), C2, to * 0.96);
        matiere(0.55, 0.80 * (1.0 - 0.85 * to), 0.12);
    } else {
        vec2 v = vec2(p.x * 15.0, (p.y + 0.4 * p.z) * 30.0);
        vec2 a = v + 1.5 * sin(v.yx * vec2(0.9, 1.1) + vec2(0.7, 2.1));
        float e = min(abs(sin(a.x + 0.7 * sin(a.y))), abs(sin(a.y + 0.7 * sin(a.x * 1.3)))), fe = max(fwidth(e), 0.04);
        float gr = 1.0 - sat((e - 0.16) / fe + 0.5);
        base = mix(C0 * (0.86 + 0.28 * brosse(p)), C1, gr * 0.92) + sat(1.0 - abs(e - 0.24) * 7.0) * 0.12;
        matiere(0.85, 1.05 - 0.6 * gr, 0.12);
    }
    return polir(base);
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
