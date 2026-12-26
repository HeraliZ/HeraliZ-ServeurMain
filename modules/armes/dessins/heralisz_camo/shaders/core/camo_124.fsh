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
vec2 planFace(vec3 p) {
    vec3 a = abs(cross(DPX, DPY));
    a *= vec3(1.0, 1.05, 1.1);
    return a.x > a.y && a.x > a.z ? p.zy : a.y > a.z ? p.xz : p.xy;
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
float h1(vec2 p) {
    vec3 q = fract(vec3(p.xyx) * 0.1031);
    q += dot(q, q.yzx + 33.33);
    return fract((q.x + q.y) * q.z);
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
vec3 vernis(vec3 col, vec3 n, float rugo, float force) {
    float f = 0.045 + 0.60 * LARGE * fresnel(regard(n));
    return col * (1.0 - 0.7 * f) + ton(decor(refl(n), rugo)) * (f * force);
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
vec3 carbone(vec3 p, float s, vec3 teinte) {
    axesFace();
    vec2 q = planFace(p) * s;
    vec2 c = floor(q), f = q - c - 0.5;
    bool couche = mod(c.x + c.y, 4.0) < 1.5;
    float t = couche ? f.y : f.x;
    float m = couche ? mod(c.x + c.y, 4.0) : mod(c.x + c.y, 4.0) - 2.0;
    float l = (couche ? f.x : f.y) + (m < 0.5 ? 0.5 : -0.5) * 1.0;
    float d = pres(1.0 / s);
    vec3 dT = couche ? TV : TU, dL = couche ? TU : TV;
    vec3 n = normalize(VN + dT * (couche ? 0.42 : -0.34) + (dT * t * 0.42 + dL * l * 0.16) * d);
    float brin = 0.86 + 0.14 * cos(t * TAU * 5.0) * d;
    float creux = 1.0 - (0.42 * smoothstep(0.34, 0.5, abs(t)) + 0.16 * l * l) * d;
    vec3 e = decor(refl(n), 0.42);
    vec3 col = teinte * (0.040 + 0.62 * min(e, vec3(1.0)) * (couche ? 1.0 : 0.50)) * brin * creux;
    return vernis(col, VN, 0.06, 0.85) * mix(1.0, RELIEF, 0.6);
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
    if (kStyle == 8) return carbone(p, 44.0, C0 * 2.6);
    vec3 q = p * vec3(4.4, 11.0, 11.0) + g + (kStyle == 0 ? vec3(t * 0.30, t * 0.12, 0.0) : kStyle == 2 ? vec3(-t * 0.08, t * 0.03, 0.0) : vec3(0.0));
    vec3 w = nuad(q) - 0.5, a = nua(q * 1.1 + 1.9 * w + 2.0), b = nua(q * 3.1 + 0.8 * w + (kStyle == 0 ? vec3(-t * 0.5, 0.0, 0.0) : vec3(5.0)));
    float br = brosse(p);
    if (kStyle == 0) {
        float d = abs(a.x - 0.5), e = abs(b.y - 0.5);
        float arc = sat(1.0 - d * 22.0), fin = sat(1.0 - e * 20.0) * sat(1.0 - d * 7.0), ha = sat(1.0 - d * 5.5);
        float pu = 0.86 + 0.14 * sin(t * 5.0 + p.x * 6.0);
        base = mix(C0 * (0.80 + 0.5 * br), mix(C1, vec3(1.0), 0.5), arc * arc);
        EM = C1 * (arc * arc * 0.95 + fin * fin * 0.7 + ha * ha * 0.22) * pu;
        matiere(0.5, 0.95, 0.18);
    } else if (kStyle == 1) {
        vec2 u = vec2(p.x * 17.0, (p.y + 0.4 * p.z) * 34.0), c = floor(u), f = u - c - 0.5;
        vec3 h = h3(c + 5.0);
        vec2 s = h.x < 0.5 ? f : vec2(-f.x, f.y);
        float px = PX * 20.0, d = h.y < 0.60 ? abs(abs(s.x + s.y) - 0.5) * 0.7071 : min(abs(f.x), abs(f.y));
        float r = length(f), pa = h.z > 0.72 && h.y >= 0.60 ? sat((0.23 - r) / px + 0.5) : 0.0;
        float pi = max(sat((0.065 - d) / px + 0.5), pa);
        float x = fract(p.x * 1.3 - t * 0.38 + h1(floor(c * 0.25)));
        x *= x;
        base = mix(C0 * (0.85 + 0.35 * br), C1, pi);
        EM = C2 * (pi * (0.12 + 0.90 * x * x) + sat(1.0 - d * 4.0) * x * x * 0.25);
        matiere(0.45, 0.85, 0.20);
    } else if (kStyle == 2) {
        NL = normalize(NL + (TU * w.x + TV * w.y) * 1.9 + (TU * (a.x - 0.5) + TV * (a.y - 0.5)) * 0.55);
        RL = refl(NL);
        float cr = crete(a.z, 0.060);
        base = C0 * 0.85 + C1 * cr * 0.35;
        EM = C1 * cr * cr * 0.22;
        matiere(0.95, 1.35, 0.06);
    } else if (kStyle == 3) {
        float v = a.x + 0.16 * (b.x - 0.5);
        base = mix(C0, C1, sat(v * 2.2 - 0.6));
        base = mix(base, C2, sat(v * 6.0 - 3.6) * 0.85);
        base = mix(base, C3, sat((a.y + 0.14 * (b.y - 0.5)) * 9.0 - 5.9)) * (0.92 + 0.28 * br);
        matiere(0.9, 1.0, 0.12);
    } else if (kStyle == 4) {
        float mb = a.x + 0.14 * (b.x - 0.5), mo = a.y + 0.14 * (b.y - 0.5);
        float bl = sat(mb * 9.0 - 4.4), fr = sat(1.0 - abs(mb - 0.47) * 22.0), o = sat(mo * 9.0 - 4.5) * (1.0 - 0.85 * bl);
        base = C2 * (0.80 + 0.40 * br);
        base = mix(base, C1 * (0.72 + 0.6 * b.z), o);
        base = mix(base, hexc(0x8a4a20), sat(1.0 - abs(mo - 0.48) * 20.0) * 0.45 * (1.0 - bl));
        base = mix(base, mix(C0 * 0.70, C0 * 1.30, b.y), bl);
        base = mix(base, hexc(0x6a34b8), fr * 0.60);
        matiere(0.8, 1.0, 0.12);
    } else if (kStyle == 5) {
        float m = a.x * 2.2 + l * 0.8 + 0.16 * (b.x - 0.5), k = fract(m) * 3.0;
        base = k < 1.0 ? mix(C0, C1, smoothstep(0.62, 1.0, k)) : k < 2.0 ? mix(C1, C2, smoothstep(1.58, 2.0, k)) : mix(C2, C0, smoothstep(2.66, 3.0, k));
        base = mix(base, C1, sat(l * 3.6 - 2.7) * 0.5);
        base = mix(base, C3, crete(b.y, 0.040) * 0.7) * 1.08;
        matiere(0.95, 1.0, 0.09);
    } else if (kStyle == 6) {
        float v = a.x + 0.34 * (b.x - 0.5), vg = sat(v * 7.0 - 3.55);
        base = mix(C0 * (0.80 + 0.45 * br), C1 * (0.72 + 0.6 * b.z), vg) * (1.0 - 0.35 * sat(1.0 - abs(v - 0.49) * 16.0));
        matiere(mix(0.95, 0.1, vg), mix(1.05, 0.25, vg), mix(0.14, 0.55, vg));
    } else {
        float v = a.x + 0.34 * (b.x - 0.5), ro = sat(v * 7.0 - 3.3);
        base = mix(C0 * (0.75 + 0.5 * br), C1 * (0.38 + 1.0 * b.z), ro);
        matiere(0.12, mix(0.90, 0.20, ro), mix(0.22, 0.60, ro));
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
