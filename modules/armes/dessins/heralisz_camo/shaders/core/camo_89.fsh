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
const float PI = 3.14159265;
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
vec3 ramp5(float t, vec3 a, vec3 b, vec3 c, vec3 d, vec3 e) {
    t *= 4.0;
    return a + (b - a) * sat(t) + (c - b) * sat(t - 1.0) + (d - c) * sat(t - 2.0) + (e - d) * sat(t - 3.0);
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
const float PAS_ROUE = 0.064;
float roue(vec2 d, float R, float N, float K, float phi, float px, out float aj, out vec2 pt) {
    float r = length(d) + 1e-6;
    vec2 rad = d / r;
    float th = (atan(d.y, d.x) - phi) * (1.0 / TAU);
    float Ht = 0.5 * TAU * R / N, Ri = R - 0.5 * Ht;
    float per = TAU * r / N;
    float dent = (0.27 - 0.12 * sat((r - Ri) / Ht) - abs(fract(th * N + 0.5) - 0.5)) * per;
    dent = min(dent, R + 0.5 * Ht - r);
    float ext = max(sat(dent / px + 0.5), sat((Ri - r) / px + 0.5));
    float a = (fract(th * K + 0.5) - 0.5) * (TAU / K);
    float t1 = Ri - 0.19 * R - r, t2 = r - 0.25 * R, t3 = r * abs(sin(a)) - 0.10 * R;
    float vide = min(min(t1, t2), t3);
    aj = ext * sat(vide / px + 0.5);
    float b = sat(1.0 + vide / (0.07 * R)) * step(vide, 0.0);
    pt = (t1 < t2 && t1 < t3 ? -rad : t2 < t3 ? rad : vec2(-rad.y, rad.x) * (a < 0.0 ? 1.0 : -1.0)) * b;
    float bx = sat(1.0 - (r < Ri ? Ri - r : dent) / (0.07 * R));
    pt = bx > b ? rad * bx : pt;
    return ext - aj;
}
vec3 camo(vec3 p) {
    float t = CamoTime;
    NO_SHADE = 0.4;
    vec2 u = repereMotif();
    float px = PX * 0.8;
    vec2 g = u / PAS_ROUE, c = floor(g), f = g - c - 0.5;
    vec2 v = abs(f.x) > abs(f.y) ? vec2(f.x > 0.0 ? 1.0 : -1.0, 0.0) : vec2(0.0, f.y > 0.0 ? 1.0 : -1.0);
    float grande = mod(c.x + c.y, 2.0) < 0.5 ? 1.0 : 0.0;
    float w = PI / 12.0 * t;
    float R1 = mix(0.4, 0.6, grande) * PAS_ROUE, R2 = PAS_ROUE - R1;
    vec2 d1 = f * PAS_ROUE, d2 = (f - v) * PAS_ROUE;
    float a1, a2;
    vec2 e1, e2;
    float phiG = w, phiP = -1.5 * w + PI / 16.0;
    float m1 = roue(d1, R1, mix(16.0, 24.0, grande), mix(4.0, 6.0, grande), mix(phiP, phiG, grande), px, a1, e1);
    float m2 = roue(d2, R2, mix(24.0, 16.0, grande), mix(6.0, 4.0, grande), mix(phiG, phiP, grande), px, a2, e2);
    float lod = sat(PAS_ROUE / PX * 0.09 - 0.8);
    float cov = mix(0.6, max(m1, m2), lod);
    vec2 pt = (m1 > m2 ? e1 : e2) * lod * 0.75;
    float rr = min(length(d1) / R1, length(d2) / R2);
    float puits = sat(4.0 - rr * 5.0);
    float omb = sat(1.0 - (length(d1 - vec2(0.002, -0.003)) / R1 - 0.93) * 7.0);
    float cg = fract(dot(u, vec2(0.876, 0.482)) * 90.0) - 0.5;
    vec3 fond = hexc(0x0a0b0d) + decor(refl(normalize(VN + TU * cg * 0.22 * pres(0.008))), 0.40) * 0.12 * vec3(0.9, 0.95, 1.0);
    vec3 a = nua(vec3(p.x * 34.0, p.y * 40.0 + t * 0.5, p.z * 30.0));
    float vague = 0.5 + 0.5 * sin(TAU * (p.x * 1.5 - t * 0.25));
    vague *= vague;
    vec3 nrj = mix(hexc(0x01100f), hexc(0x16e6c4), sat(a.x * 2.2 - 0.6)) * (0.45 + 0.9 * vague * vague) * (1.25 - rr);
    vec3 col = mix(fond, nrj * 0.5, puits) * (1.0 - 0.5 * omb * (1.0 - cov));
    vec3 n = normalize(VN + TU * pt.x + TV * pt.y);
    vec3 e = decor(refl(n), 0.14);
    float L = lum3(e) * (0.55 + 0.45 * lum3(e));
    vec3 laiton = ramp5(L / (L + 0.60), hexc(0x241809), hexc(0x7a5a20), hexc(0xc79c46), hexc(0xf0d891), hexc(0xfff6dc));
    vec2 dc = m1 >= m2 ? d1 : d2;
    float gr = m1 >= m2 ? grande : 1.0 - grande;
    laiton = mix(laiton, gr > 0.5 ? hexc(0x23262c) + 0.3 * e : hexc(0xb00a24) * (0.5 + 0.8 * L) + 0.25 * e, sat((0.0042 - length(dc)) / px + 0.5) * lod);
    EM = nrj * puits * (1.0 - cov) * 0.85;
    return mix(col, laiton, cov) * reliefMetal(0.5);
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
