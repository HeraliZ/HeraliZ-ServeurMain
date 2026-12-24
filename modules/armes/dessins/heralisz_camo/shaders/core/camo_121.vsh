#version 150
// fichier généré par outils/generer_camos.py depuis outils/camo_gabarit.vsh (dossier du mod) : ne pas modifier ici
#moj_import <light.glsl>
#moj_import <fog.glsl>
in vec3 Position;
in vec4 Color;
in vec2 UV0;
in ivec2 UV1;
in ivec2 UV2;
in vec3 Normal;
uniform sampler2D Sampler0;
uniform sampler2D Sampler2;
uniform sampler2D Sampler3;
uniform mat4 ModelViewMat;
uniform mat4 ProjMat;
uniform mat3 IViewRotMat;
uniform vec4 ColorModulator;
uniform float FogStart;
uniform float FogEnd;
uniform vec4 FogColor;
uniform int FogShape;
uniform vec4 CamoUvRect;
uniform int CamoRepos;
uniform vec3 Light0_Direction;
uniform vec3 Light1_Direction;
flat out float ombrage;
flat out vec3 lumiere;
flat out float brouillard;
flat out vec3 viewNormal;
flat out float dedans;
flat out vec2 pasRelief;
out vec2 texCoord0;
out vec2 texelCarte;
out vec3 viewPos;
out vec2 quadUV;
out vec3 repos;
flat out float partie;
uniform int CamoId;
flat out ivec4 kCoul;
flat out ivec4 kManche;
flat out vec4 kNombre;
flat out int kStyle;
void skinPalier() {
    switch (CamoId) {
    case 120:
        kStyle = 2;
        kCoul = ivec4(0x383a41, 0xe02a36, 0x000000, 0x000000);
        kManche = ivec4(-1, 0x000000, 0x000000, 0x383a41);
        kNombre = vec4(0.0, 0.0, 0.0, 0.0);
        break;
    case 121:
        kStyle = 0;
        kCoul = ivec4(0x6a7450, 0x3e4830, 0x9a9a72, 0x22281a);
        kManche = ivec4(-1, 0x000000, 0x000000, 0x6a7450);
        kNombre = vec4(7.0, 1.0, 0.0, 0.0);
        break;
    case 126:
        kStyle = 0;
        kCoul = ivec4(0x8a8e94, 0x4a4e55, 0xc8ccd2, 0x24272b);
        kManche = ivec4(-1, 0x000000, 0x000000, 0x8a8e94);
        kNombre = vec4(6.0, 0.0, 0.0, 0.0);
        break;
    case 128:
        kStyle = 1;
        kCoul = ivec4(0x9a7a52, 0x000000, 0x000000, 0x000000);
        kManche = ivec4(-1, 0x000000, 0x000000, 0x9a7a52);
        kNombre = vec4(0.0, 0.0, 0.0, 0.0);
        break;
    case 139:
        kStyle = 3;
        kCoul = ivec4(0x8a8a5a, 0x4a5a30, 0x16180e, 0x000000);
        kManche = ivec4(0x14160e, 0x3a4228, 0x8a8a5a, 0x8a8a5a);
        kNombre = vec4(0.0, 0.0, 0.0, 0.0);
        break;
    case 146:
        kStyle = 2;
        kCoul = ivec4(0x34353a, 0xe8b850, 0x000000, 0x000000);
        kManche = ivec4(0x0a0a0c, 0x1e1e22, 0xd8a840, 0x34353a);
        kNombre = vec4(0.0, 0.0, 0.0, 0.0);
        break;
    case 158:
        kStyle = 1;
        kCoul = ivec4(0x2e3034, 0x000000, 0x000000, 0x000000);
        kManche = ivec4(0x0e0e10, 0x2a2c30, 0x6a6e74, 0x2e3034);
        kNombre = vec4(0.0, 0.0, 0.0, 0.0);
        break;
    case 163:
        kStyle = 0;
        kCoul = ivec4(0x6a6e74, 0x3a3d42, 0xa8acb2, 0x1c1e22);
        kManche = ivec4(0x141518, 0x3a3d42, 0xa8acb2, 0x6a6e74);
        kNombre = vec4(7.0, 1.0, 0.0, 0.0);
        break;
    case 169:
        kStyle = 0;
        kCoul = ivec4(0xf0f2f4, 0xb8bec6, 0x7a828c, 0xd8dce2);
        kManche = ivec4(0x3a4048, 0xb8bec6, 0xf0f2f4, 0xf0f2f4);
        kNombre = vec4(6.0, 0.0, 0.0, 0.0);
        break;
    case 173:
        kStyle = 1;
        kCoul = ivec4(0x1e2e4a, 0x000000, 0x000000, 0x000000);
        kManche = ivec4(0x0a1020, 0x1e2e4a, 0x6a8ab8, 0x1e2e4a);
        kNombre = vec4(0.0, 0.0, 0.0, 0.0);
        break;
    case 176:
        kStyle = 4;
        kCoul = ivec4(0x0e2a3a, 0x1a8a9a, 0x000000, 0x000000);
        kManche = ivec4(0x081a24, 0x0e2a3a, 0x1a8a9a, 0x0e2a3a);
        kNombre = vec4(8.0, 0.0, 0.0, 0.0);
        break;
    case 300:
        kStyle = 6;
        kCoul = ivec4(0x4a5a3a, 0xb8bcc2, 0x000000, 0x000000);
        kManche = ivec4(-1, 0x000000, 0x000000, 0x4a5a3a);
        kNombre = vec4(0.0, 0.0, 0.0, 0.0);
        break;
    case 306:
        kStyle = 0;
        kCoul = ivec4(0xc8b490, 0x9a7a52, 0x6a5a3a, 0xe0d4b4);
        kManche = ivec4(-1, 0x000000, 0x000000, 0xc8b490);
        kNombre = vec4(6.0, 1.0, 0.0, 0.0);
        break;
    case 308:
        kStyle = 6;
        kCoul = ivec4(0xa83a1a, 0xb0b4ba, 0x000000, 0x000000);
        kManche = ivec4(-1, 0x000000, 0x000000, 0xa83a1a);
        kNombre = vec4(0.0, 0.0, 0.0, 0.0);
        break;
    case 312:
        kStyle = 0;
        kCoul = ivec4(0x4a5a3a, 0x2a3a22, 0x6a7a4a, 0x1a2214);
        kManche = ivec4(-1, 0x000000, 0x000000, 0x2a3a22);
        kNombre = vec4(5.0, 0.0, 0.0, 0.0);
        break;
    case 314:
        kStyle = 5;
        kCoul = ivec4(0xe8ecf0, 0x8aa0b8, 0x000000, 0x000000);
        kManche = ivec4(-1, 0x000000, 0x000000, 0x5a6a80);
        kNombre = vec4(0.0, 0.0, 0.0, 0.0);
        break;
    case 316:
        kStyle = 4;
        kCoul = ivec4(0x101014, 0x30e0a0, 0x000000, 0x000000);
        kManche = ivec4(-1, 0x000000, 0x000000, 0x0e4a36);
        kNombre = vec4(8.0, 0.0, 0.0, 0.0);
        break;
    case 318:
        kStyle = 6;
        kCoul = ivec4(0x3a3e44, 0xb8bcc2, 0x000000, 0x000000);
        kManche = ivec4(0x0a0b0c, 0x1f2225, 0xb8bcc2, 0x3a3e44);
        kNombre = vec4(0.0, 0.0, 0.0, 0.0);
        break;
    case 326:
        kStyle = 0;
        kCoul = ivec4(0x2a3048, 0x1a1e30, 0x3a4460, 0x0e1018);
        kManche = ivec4(0x07080c, 0x171a27, 0x3a4460, 0x2a3048);
        kNombre = vec4(6.0, 0.0, 0.0, 0.0);
        break;
    case 332:
        kStyle = 0;
        kCoul = ivec4(0x5a5a64, 0x3a3a44, 0x7a7a86, 0x24242c);
        kManche = ivec4(-1, 0x000000, 0x000000, 0x5a5a64);
        kNombre = vec4(5.0, 1.0, 0.0, 0.0);
        break;
    case 346:
        kStyle = 6;
        kCoul = ivec4(0x26282c, 0x9aa0a8, 0x000000, 0x000000);
        kManche = ivec4(0x060707, 0x141618, 0x9aa0a8, 0x26282c);
        kNombre = vec4(0.0, 0.0, 0.0, 0.0);
        break;
    case 355:
        kStyle = 6;
        kCoul = ivec4(0x5a6a7a, 0xd0d4da, 0x000000, 0x000000);
        kManche = ivec4(0x101315, 0x313a43, 0xd0d4da, 0x5a6a7a);
        kNombre = vec4(0.0, 0.0, 0.0, 0.0);
        break;
    case 360:
        kStyle = 6;
        kCoul = ivec4(0xd86a50, 0xb8c0c8, 0x000000, 0x000000);
        kManche = ivec4(0x26130e, 0x763a2c, 0xd86a50, 0xd86a50);
        kNombre = vec4(0.0, 0.0, 0.0, 0.0);
        break;
    case 371:
        kStyle = 1;
        kCoul = ivec4(0x34363a, 0x000000, 0x000000, 0x000000);
        kManche = ivec4(0x09090a, 0x1c1d1f, 0x34363a, 0x34363a);
        kNombre = vec4(0.0, 0.0, 0.0, 0.0);
        break;
    case 373:
        kStyle = 4;
        kCoul = ivec4(0xe8e8e4, 0xc01820, 0x000000, 0x000000);
        kManche = ivec4(0x292929, 0x7f7f7d, 0xc01820, 0xe8e8e4);
        kNombre = vec4(6.0, 0.0, 0.0, 0.0);
        break;
    case 394:
        kStyle = 0;
        kCoul = ivec4(0x5a6a4a, 0x3a4a30, 0x8a9a6a, 0x1e2618);
        kManche = ivec4(0x10130d, 0x313a28, 0x8a9a6a, 0x5a6a4a);
        kNombre = vec4(7.0, 1.0, 0.0, 0.0);
        break;
    case 397:
        kStyle = 6;
        kCoul = ivec4(0x1e2a44, 0xb0b6be, 0x000000, 0x000000);
        kManche = ivec4(0x05070c, 0x101725, 0xb0b6be, 0x1e2a44);
        kNombre = vec4(0.0, 0.0, 0.0, 0.0);
        break;
    case 399:
        kStyle = 1;
        kCoul = ivec4(0x3a5070, 0x000000, 0x000000, 0x000000);
        kManche = ivec4(0x0a0e14, 0x1f2c3d, 0x3a5070, 0x3a5070);
        kNombre = vec4(0.0, 0.0, 0.0, 0.0);
        break;
    case 402:
        kStyle = 4;
        kCoul = ivec4(0x0e1428, 0x2a5ad8, 0x000000, 0x000000);
        kManche = ivec4(0x020307, 0x070b16, 0x2a5ad8, 0x0e1428);
        kNombre = vec4(8.0, 0.0, 0.0, 0.0);
        break;
    case 407:
        kStyle = 0;
        kCoul = ivec4(0xc8a878, 0x9a7a4a, 0x7a5a34, 0xe0cca0);
        kManche = ivec4(0x241e15, 0x6e5c42, 0xc8a878, 0xc8a878);
        kNombre = vec4(6.0, 1.0, 0.0, 0.0);
        break;
    case 409:
        kStyle = 6;
        kCoul = ivec4(0x8a1a14, 0xb8bcc2, 0x000000, 0x000000);
        kManche = ivec4(0x180403, 0x4b0e0b, 0x8a1a14, 0x8a1a14);
        kNombre = vec4(0.0, 0.0, 0.0, 0.0);
        break;
    case 422:
        kStyle = 0;
        kCoul = ivec4(0x6a7a52, 0x3a4a2e, 0x9a9a72, 0x22281a);
        kManche = ivec4(-1, 0x000000, 0x000000, 0x6a7a52);
        kNombre = vec4(6.0, 0.0, 0.0, 0.0);
        break;
    case 428:
        kStyle = 0;
        kCoul = ivec4(0xeef2f6, 0xaab4c0, 0x6a7684, 0xd0d8e0);
        kManche = ivec4(-1, 0x000000, 0x000000, 0xeef2f6);
        kNombre = vec4(7.0, 1.0, 0.0, 0.0);
        break;
    }
}
void main() {
    gl_Position = ProjMat * ModelViewMat * vec4(Position, 1.0);
    viewPos = (ModelViewMat * vec4(Position, 1.0)).xyz;
    vec4 couleur = Color;
    repos = vec3(0.0);
    partie = 0.0;
    if (CamoRepos == 1) {
        ivec4 c = ivec4(Color * 255.0 + 0.5);
        repos = vec3(float(c.r + c.g * 256), float(c.b + c.a * 256), float(UV1.x & 0xFFFF)) * (2.0 / 65535.0) - 1.0;
        partie = float(UV1.y & 0xFF) / 255.0;
        couleur = vec4(1.0);
    }
    ombrage = minecraft_mix_light(Light0_Direction, Light1_Direction, Normal, vec4(1.0)).r;
    lumiere = couleur.rgb * ColorModulator.rgb * texelFetch(Sampler2, UV2 / 16, 0).rgb;
    float d = fog_distance(ModelViewMat, IViewRotMat * Position, FogShape);
    brouillard = FogColor.a * (1.0 - linear_fog(vec4(1.0), d, FogStart, FogEnd, vec4(0.0, 0.0, 0.0, 1.0)).r);
    viewNormal = normalize(mat3(ModelViewMat) * Normal);
    texCoord0 = UV0;
    vec2 r = (UV0 - CamoUvRect.xy) / CamoUvRect.zw;
    texelCarte = r * vec2(textureSize(Sampler3, 0));
    dedans = r.x > -0.001 && r.y > -0.001 && r.x < 1.001 && r.y < 1.001 ? (CamoUvRect.z < 0.999 ? 0.6 : 1.0) : 0.0;
    pasRelief = 1.6 / vec2(textureSize(Sampler0, 0));
    int coin = gl_VertexID & 3;
    quadUV = vec2(coin == 1 || coin == 2 ? 0.5 : -0.5, coin >= 2 ? 0.5 : -0.5);
    kStyle = 0;
    kCoul = ivec4(0x808080);
    kManche = ivec4(-1, 0, 0, 0x202020);
    kNombre = vec4(0.0);
    skinPalier();
    kNombre.w = fract(float(CamoId) * 0.3819) * 40.0;
}
