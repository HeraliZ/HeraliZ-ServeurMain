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
vec3 normaleFace() {
    vec3 n = cross(DPX, DPY);
    float l = dot(n, n);
    return l > 1e-24 ? n * inversesqrt(l) : vec3(0.0, 0.0, 1.0);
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
vec3 ton(vec3 c) {
    float m = max(max(c.r, c.g), c.b);
    return c * (1.0 + 0.10 * m) / (1.0 + 0.36 * m) * 1.12;
}
float trait(float d, float w, float px) {
    float ww = max(w, 0.5 * px);
    return sat((ww - abs(d)) / px + 0.5) * (w / ww);
}
vec3 pente(vec3 f, float mini) {
    return clamp(fwidth(f) * (1.414 / PX), vec3(mini), vec3(mini * 8.0));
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
vec2 etoiles(vec3 p, float ech, float r, float seuil) {
    vec3 c = cel(p * ech);
    float rr = max(r, PX * ech * 0.8);
    float s = sat(1.0 - c.y / rr) * (r / rr);
    return vec2(c.z > seuil ? s * s * 2.0 : 0.0, c.z);
}
vec3 profondeur() {
    vec3 u, v;
    axesArme(u, v);
    return (u * dot(OEIL, TU) + v * dot(OEIL, TV)) / max(NDV, 0.35);
}
vec4 meduse(vec2 u, vec2 c, float R, float t, float ph, float px) {
    float bat = 0.5 + 0.5 * sin(t * 1.8 + ph);
    vec2 q = (u - c) / R;
    q -= vec2(0.05 * sin(t * 0.3 + ph * 2.0), 0.12 * sin(t * 0.45 + ph));
    float pR = px / R;
    vec2 b = vec2(q.x / (1.0 - 0.12 * bat), (q.y + 0.12) / (0.70 + 0.12 * bat));
    float r = length(b), y0 = -0.12 - 0.05 * bat + 0.05 * cos(q.x * 13.0 + ph);
    float dome = sat((1.0 - r) / pR + 0.5) * sat((q.y - y0) / pR + 0.5);
    float bo = sat(r * 2.2 - 1.2) * dome * 0.8 + trait(q.y - y0, 0.016, pR) * step(abs(q.x), 0.94) * 0.45;
    float gon = sat(1.0 - q.x * q.x * 5.0) * sat(1.0 - (q.y - 0.08) * (q.y - 0.08) * 34.0) * dome * 0.85;
    float s = y0 - q.y;
    float x = q.x / (1.0 - 0.12 * s) - 0.16 * s * sin(s * 2.3 - t * 1.25 + ph);
    float k = floor(x * 4.4 + 0.5), h = h1(vec2(k, ph));
    float dt = abs(x * 4.4 - k + 0.18 * s * sin(s * 3.1 - t * 1.1 + k * 1.7)) / 4.4, L = 1.3 + 1.7 * h;
    float ten = step(0.0, s) * sat(1.0 - s / L) * step(abs(k), 4.0) * (trait(dt, 0.018, pR) + 0.22 * sat(1.0 - dt * 11.0));
    float bras = step(0.0, s) * sat(1.0 - s * 0.8) * sat(1.0 - abs(q.x - 0.12 * sin(s * 3.0 - t * 1.1 + ph)) * 4.5) * 0.65;
    float aura = sat(1.6 - r) * (1.0 - dome) * sat(q.y + 0.75);
    const vec3 c1 = vec3(0.50, 0.97, 1.0), c2 = vec3(0.66, 0.55, 1.0), c3 = vec3(1.0, 0.48, 0.84), c4 = vec3(0.24, 1.0, 0.85);
    vec3 col = c1 * bo * 1.3 + mix(c1, c2, 0.55) * dome * 0.26 + c3 * gon * 0.60 + mix(c2, c3, 0.3) * bras * 0.36 + c4 * ten * 0.85 + c1 * aura * aura * 0.06;
    return vec4(col * (0.8 + 0.35 * bat), sat(dome * 0.45 + ten + bo));
}
vec3 camo(vec3 p) {
    float t = CamoTime;
    NO_SHADE = 0.5;
    axesFace();
    vec3 pf = profondeur();
    vec3 pD = p + pf * 0.030;
    vec3 w = nuad(pD * vec3(4.0, 6.0, 6.0) + vec3(t * 0.02, 0.0, 0.0));
    float haut = sat((pD.y + 0.3 * pD.z) * 4.4 + 0.42);
    vec3 col = mix(hexc(0x010409), hexc(0x0c3d57), haut * (0.55 + 0.45 * w.x));
    vec3 ca = nuad(pD * vec3(9.0, 13.0, 13.0) + vec3(t * 0.09, t * 0.05, 0.0));
    float cau = crete(ca.x, 0.20) * crete(ca.y, 0.28) * haut;
    float ray = sat(ca.z * 2.2 - 0.9) * haut;
    col += hexc(0x127a8c) * cau * 0.30 + hexc(0x0b4a60) * ray * 0.40;
    EM = hexc(0x06303c) * (cau + ray) * 0.16;
    vec2 s1 = etoiles(p + pf * 0.018 + vec3(t * 0.004, t * 0.003, 0.0), 78.0, 0.085, 0.35), s2 = etoiles(p + pf * 0.005 + vec3(t * 0.002, t * 0.005, 0.4), 48.0, 0.080, 0.45);
    EM += hexc(0x4fa4ff) * s1.x * 0.55 + hexc(0xbff8ff) * s2.x * 0.80;
    vec3 f1 = nuad((p + pf * 0.008) * vec3(5.0, 8.5, 8.5) + 0.9 * w + vec3(t * 0.040, t * 0.025, 0.0)), f2 = nuad((p + pf * 0.022) * vec3(6.0, 10.0, 10.0) + 0.9 * w + vec3(3.7, -t * 0.030, 0.0));
    vec2 v = vec2(f1.x, f2.y), dv = abs(v - 0.5) / pente(vec3(v, 0.0), 0.7).xy;
    vec2 br = clamp(vec2(f1.y, f2.x) * 3.2 - 1.15, 0.0, 1.0) * (0.70 + 0.30 * sin(t * 1.3 + p.x * 18.0 + vec2(0.0, 2.0)));
    vec2 fi = (vec2(trait(dv.x, 0.0009, PX * 0.707), trait(dv.y, 0.0008, PX * 0.707)) + 0.30 / (1.0 + dv * dv * 90000.0)) * br;
    EM += hexc(0x14f7d2) * fi.x * 0.85 + hexc(0x2aa8ff) * fi.y * 0.60;
    vec3 pj = p + pf * 0.020;
    float g = (pj.x + 0.5) / 0.21, ci = floor(g);
    vec3 h = h3(vec2(ci, 8.0));
    float flanc = abs(dot(normaleFace(), vec3(0.0, 0.0, 1.0)));
    if (h.x > 0.04 && flanc > 0.55) {
        vec4 md = meduse(pj.xy, vec2((ci + 0.42 + 0.16 * h.y) * 0.21 - 0.5, 0.018 * h.z), 0.050 + 0.018 * h.z, t, h.y * 20.0, PX * 0.707);
        float k = sat(flanc * 3.0 - 1.65);
        col *= 1.0 - 0.35 * md.a * k;
        EM += md.rgb * k;
    }
    vec3 e = decor(refl(VN), 0.05);
    return (col + ton(e * e * 0.5) * (0.055 + 0.6 * LARGE * fresnel(NDV))) * reliefMetal(0.6);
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
