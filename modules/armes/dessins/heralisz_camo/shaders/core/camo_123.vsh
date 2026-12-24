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
    case 143:
        kStyle = 6;
        kCoul = ivec4(0x0a4a24, 0x16903c, 0x020604, 0x000000);
        kManche = ivec4(0x020604, 0x0a3a1c, 0x16c04c, 0x0a4a24);
        kNombre = vec4(0.0, 0.0, 0.0, 0.0);
        break;
    case 147:
        kStyle = 5;
        kCoul = ivec4(0xe8e4dc, 0x1a1a1a, 0xe02a2a, 0x2a6ae0);
        kManche = ivec4(0x141414, 0x3a3a3a, 0xe02a2a, 0xe8e4dc);
        kNombre = vec4(0.0, 0.0, 0.0, 0.0);
        break;
    case 155:
        kStyle = 7;
        kCoul = ivec4(0xd0d6de, 0x1a3a8a, 0x000000, 0x000000);
        kManche = ivec4(-1, 0x000000, 0x000000, 0xd0d6de);
        kNombre = vec4(0.0, 0.0, 0.0, 0.0);
        break;
    case 303:
        kStyle = 1;
        kCoul = ivec4(0xd8b070, 0xa86a2a, 0x1a1208, 0x000000);
        kManche = ivec4(-1, 0x000000, 0x000000, 0xd8b070);
        kNombre = vec4(0.0, 0.0, 0.0, 0.0);
        break;
    case 304:
        kStyle = 2;
        kCoul = ivec4(0x1a3a6a, 0x2a6ab8, 0x8ab8e8, 0x000000);
        kManche = ivec4(-1, 0x000000, 0x000000, 0x1a3a6a);
        kNombre = vec4(0.0, 0.0, 0.0, 0.0);
        break;
    case 305:
        kStyle = 4;
        kCoul = ivec4(0x120c10, 0xf0a0c0, 0x3a2418, 0x000000);
        kManche = ivec4(-1, 0x000000, 0x000000, 0x120c10);
        kNombre = vec4(0.0, 0.0, 0.0, 0.0);
        break;
    case 309:
        kStyle = 3;
        kCoul = ivec4(0x16171a, 0xe02a6a, 0x30c0e0, 0x000000);
        kManche = ivec4(-1, 0x000000, 0x000000, 0x16171a);
        kNombre = vec4(0.0, 0.0, 0.0, 0.0);
        break;
    case 321:
        kStyle = 2;
        kCoul = ivec4(0x6a1a0a, 0xc04018, 0xf0a040, 0x000000);
        kManche = ivec4(0x130401, 0x3a0e05, 0xf0a040, 0x6a1a0a);
        kNombre = vec4(0.0, 0.0, 0.0, 0.0);
        break;
    case 322:
        kStyle = 1;
        kCoul = ivec4(0xe8e8ea, 0xb8bcc4, 0x2a2c30, 0x000000);
        kManche = ivec4(0x29292a, 0x7f7f80, 0xe8e8ea, 0xe8e8ea);
        kNombre = vec4(0.0, 0.0, 0.0, 0.0);
        break;
    case 328:
        kStyle = 3;
        kCoul = ivec4(0xe8e4dc, 0x101012, 0xc01820, 0x000000);
        kManche = ivec4(0x292927, 0x7f7d79, 0xc01820, 0xe8e4dc);
        kNombre = vec4(0.0, 0.0, 0.0, 0.0);
        break;
    case 336:
        kStyle = 2;
        kCoul = ivec4(0x3a0610, 0x8a1020, 0xd02040, 0x000000);
        kManche = ivec4(-1, 0x000000, 0x000000, 0x3a0610);
        kNombre = vec4(0.0, 0.0, 0.0, 0.0);
        break;
    case 337:
        kStyle = 4;
        kCoul = ivec4(0x08080a, 0xe02040, 0x2a2a2e, 0x000000);
        kManche = ivec4(-1, 0x000000, 0x000000, 0x08080a);
        kNombre = vec4(0.0, 0.0, 0.0, 0.0);
        break;
    case 349:
        kStyle = 3;
        kCoul = ivec4(0x141614, 0x9af030, 0xf0e040, 0x000000);
        kManche = ivec4(0x030303, 0x0b0c0b, 0x9af030, 0x141614);
        kNombre = vec4(0.0, 0.0, 0.0, 0.0);
        break;
    case 350:
        kStyle = 2;
        kCoul = ivec4(0x2a1048, 0x5a2a90, 0xa060e0, 0x000000);
        kManche = ivec4(0x07020c, 0x170827, 0xa060e0, 0x2a1048);
        kNombre = vec4(0.0, 0.0, 0.0, 0.0);
        break;
    case 356:
        kStyle = 2;
        kCoul = ivec4(0xd8e4f0, 0x8ab0d8, 0xf0d8a0, 0x000000);
        kManche = ivec4(0x26292b, 0x767d84, 0xf0d8a0, 0xd8e4f0);
        kNombre = vec4(0.0, 0.0, 0.0, 0.0);
        break;
    case 363:
        kStyle = 3;
        kCoul = ivec4(0x0e2a3a, 0xf08a50, 0x40e0d0, 0x000000);
        kManche = ivec4(0x02070a, 0x07171f, 0x40e0d0, 0x0e2a3a);
        kNombre = vec4(0.0, 0.0, 0.0, 0.0);
        break;
    case 374:
        kStyle = 3;
        kCoul = ivec4(0x1a1a1c, 0xf0e020, 0x20c0f0, 0x000000);
        kManche = ivec4(0x040405, 0x0e0e0f, 0xf0e020, 0x1a1a1c);
        kNombre = vec4(0.0, 0.0, 0.0, 0.0);
        break;
    case 378:
        kStyle = 0;
        kCoul = ivec4(0x8a1018, 0xf0c050, 0x000000, 0x000000);
        kManche = ivec4(0x180204, 0x4b080d, 0xf0c050, 0x8a1018);
        kNombre = vec4(0.0, 0.0, 0.0, 0.0);
        break;
    case 401:
        kStyle = 2;
        kCoul = ivec4(0x8ab8e8, 0xd8ecff, 0x3a6ab8, 0x000000);
        kManche = ivec4(0x182129, 0x4b657f, 0x3a6ab8, 0x8ab8e8);
        kNombre = vec4(0.0, 0.0, 0.0, 0.0);
        break;
    case 413:
        kStyle = 2;
        kCoul = ivec4(0xf0a030, 0xe05a20, 0xffd060, 0x000000);
        kManche = ivec4(0x2b1c08, 0x84581a, 0xf0a030, 0xf0a030);
        kNombre = vec4(0.0, 0.0, 0.0, 0.0);
        break;
    case 415:
        kStyle = 3;
        kCoul = ivec4(0xd8d0c0, 0xc01818, 0x101010, 0x000000);
        kManche = ivec4(0x262522, 0x767269, 0xc01818, 0xd8d0c0);
        kNombre = vec4(0.0, 0.0, 0.0, 0.0);
        break;
    case 418:
        kStyle = 4;
        kCoul = ivec4(0x2a1a10, 0xf0b080, 0x0e0806, 0x000000);
        kManche = ivec4(0x070402, 0x170e08, 0xf0b080, 0x2a1a10);
        kNombre = vec4(0.0, 0.0, 0.0, 0.0);
        break;
    case 424:
        kStyle = 7;
        kCoul = ivec4(0xe4dcc8, 0x1a1412, 0x000000, 0x000000);
        kManche = ivec4(-1, 0x000000, 0x000000, 0xe4dcc8);
        kNombre = vec4(0.0, 0.0, 0.0, 0.0);
        break;
    case 432:
        kStyle = 0;
        kCoul = ivec4(0x1a181a, 0xe01c2c, 0x000000, 0x000000);
        kManche = ivec4(-1, 0x000000, 0x000000, 0x1a181a);
        kNombre = vec4(0.0, 0.0, 0.0, 0.0);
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
