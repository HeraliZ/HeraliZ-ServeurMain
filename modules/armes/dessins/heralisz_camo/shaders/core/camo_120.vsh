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
    case 124:
        kStyle = 3;
        kCoul = ivec4(0xc8a865, 0x9a5a3a, 0x5a3aa0, 0x2a5ad8);
        kManche = ivec4(-1, 0x000000, 0x000000, 0x9a5a3a);
        kNombre = vec4(0.0, 0.0, 0.0, 0.0);
        break;
    case 125:
        kStyle = 2;
        kCoul = ivec4(0x2c2ab8, 0x1aa0d8, 0x4ef0d0, 0x000000);
        kManche = ivec4(-1, 0x000000, 0x000000, 0x2c2ab8);
        kNombre = vec4(0.0, 0.0, 0.0, 0.0);
        break;
    case 142:
        kStyle = 1;
        kCoul = ivec4(0xe0306a, 0xffa030, 0x000000, 0x000000);
        kManche = ivec4(0x1a0a10, 0x5a1a30, 0xffa030, 0xe0306a);
        kNombre = vec4(0.0, 0.0, 0.0, 0.0);
        break;
    case 148:
        kStyle = 6;
        kCoul = ivec4(0xe8e8e4, 0x16171a, 0xe02030, 0x000000);
        kManche = ivec4(0x0e0e10, 0x2a2a2e, 0xe02030, 0xe8e8e4);
        kNombre = vec4(0.0, 0.0, 0.0, 0.0);
        break;
    case 149:
        kStyle = 5;
        kCoul = ivec4(0xc0c4cc, 0x000000, 0x000000, 0x000000);
        kManche = ivec4(0x101014, 0x3a3a48, 0x9ad8ff, 0xc0c4cc);
        kNombre = vec4(0.0, 0.0, 0.4, 0.0);
        break;
    case 153:
        kStyle = 1;
        kCoul = ivec4(0xd88a8a, 0xf2c8a0, 0x000000, 0x000000);
        kManche = ivec4(-1, 0x000000, 0x000000, 0xd88a8a);
        kNombre = vec4(0.0, 0.0, 0.0, 0.0);
        break;
    case 165:
        kStyle = 6;
        kCoul = ivec4(0xf0c020, 0x141416, 0xffffff, 0x000000);
        kManche = ivec4(0x0e0e10, 0x2a2a2c, 0xf0c020, 0xf0c020);
        kNombre = vec4(0.0, 0.0, 0.0, 0.0);
        break;
    case 166:
        kStyle = 2;
        kCoul = ivec4(0x1a6a20, 0x7ad020, 0xf0f040, 0x000000);
        kManche = ivec4(0x0a1a0a, 0x1a4a1a, 0x9af030, 0x1a6a20);
        kNombre = vec4(0.0, 0.0, 0.5, 0.0);
        break;
    case 170:
        kStyle = 3;
        kCoul = ivec4(0xd8d0b0, 0x9ac0d8, 0x3a7ad8, 0x1a2a8a);
        kManche = ivec4(0x0e1428, 0x2a4a8a, 0x9ac0d8, 0x9ac0d8);
        kNombre = vec4(0.0, 0.0, 0.0, 0.0);
        break;
    case 178:
        kStyle = 0;
        kCoul = ivec4(0x14000a, 0x5a0628, 0xa0103a, 0xff90b0);
        kManche = ivec4(-1, 0x000000, 0x000000, 0x14000a);
        kNombre = vec4(0.12, 0.0, 0.0, 0.0);
        break;
    case 179:
        kStyle = 0;
        kCoul = ivec4(0x12021e, 0x5a1490, 0xa040e8, 0xe8b0ff);
        kManche = ivec4(0x0a0410, 0x2a0e44, 0xb060ff, 0x12021e);
        kNombre = vec4(0.12, 0.0, 0.5, 0.0);
        break;
    case 311:
        kStyle = 4;
        kCoul = ivec4(0x000000, 0x000000, 0x000000, 0x000000);
        kManche = ivec4(-1, 0x000000, 0x000000, 0x202020);
        kNombre = vec4(0.0, 0.0, 0.0, 0.0);
        break;
    case 331:
        kStyle = 0;
        kCoul = ivec4(0x0a0628, 0x3a2aa0, 0x7a6af0, 0xd0c8ff);
        kManche = ivec4(0x010107, 0x050316, 0x7a6af0, 0x0a0628);
        kNombre = vec4(0.12, 0.0, 0.0, 0.0);
        break;
    case 345:
        kStyle = 0;
        kCoul = ivec4(0x2a1400, 0xa05a00, 0xf0b020, 0xfff0a0);
        kManche = ivec4(0x070300, 0x170b00, 0xf0b020, 0x2a1400);
        kNombre = vec4(0.12, 0.0, 0.0, 0.0);
        break;
    case 352:
        kStyle = 0;
        kCoul = ivec4(0x020203, 0x1a1a20, 0x50545e, 0xc0c8d8);
        kManche = ivec4(0x000000, 0x010101, 0xc0c8d8, 0x020203);
        kNombre = vec4(0.05, 0.0, 0.0, 0.0);
        break;
    case 359:
        kStyle = 0;
        kCoul = ivec4(0x2a0614, 0xa03a6a, 0xf08ab8, 0xffd8ea);
        kManche = ivec4(0x070103, 0x17030b, 0xf08ab8, 0x2a0614);
        kNombre = vec4(0.1, 0.0, 0.0, 0.0);
        break;
    case 366:
        kStyle = 0;
        kCoul = ivec4(0x002a2e, 0x008a90, 0x30e0d8, 0xc0fff8);
        kManche = ivec4(0x000708, 0x001719, 0x30e0d8, 0x002a2e);
        kNombre = vec4(0.12, 0.0, 0.0, 0.0);
        break;
    case 376:
        kStyle = 3;
        kCoul = ivec4(0xd8c890, 0xc07a40, 0x7a3ab0, 0x2a60e0);
        kManche = ivec4(0x262419, 0x766e4f, 0x2a60e0, 0xc07a40);
        kNombre = vec4(0.0, 0.0, 0.0, 0.0);
        break;
    case 377:
        kStyle = 2;
        kCoul = ivec4(0x10103a, 0x6a2ab8, 0xe060c0, 0x000000);
        kManche = ivec4(0x02020a, 0x08081f, 0xe060c0, 0x10103a);
        kNombre = vec4(0.0, 0.0, 0.0, 0.0);
        break;
    case 421:
        kStyle = 3;
        kCoul = ivec4(0xa89880, 0x7a5a8a, 0x4a3a80, 0x2a2c4a);
        kManche = ivec4(-1, 0x000000, 0x000000, 0x7a5a8a);
        kNombre = vec4(0.0, 0.0, 0.0, 0.0);
        break;
    case 427:
        kStyle = 3;
        kCoul = ivec4(0xb0a070, 0x6a5aa0, 0x2a4ad0, 0x1a2a6a);
        kManche = ivec4(-1, 0x000000, 0x000000, 0x6a5aa0);
        kNombre = vec4(0.0, 0.0, 0.0, 0.0);
        break;
    case 433:
        kStyle = 6;
        kCoul = ivec4(0xc0141e, 0x121214, 0xe8e4dc, 0x000000);
        kManche = ivec4(-1, 0x000000, 0x000000, 0xc0141e);
        kNombre = vec4(0.0, 0.0, 0.0, 0.0);
        break;
    case 434:
        kStyle = 1;
        kCoul = ivec4(0x8a3ae0, 0x20d0c8, 0x000000, 0x000000);
        kManche = ivec4(-1, 0x000000, 0x000000, 0x8a3ae0);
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
