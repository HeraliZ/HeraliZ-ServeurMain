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
    case 122:
        kStyle = 0;
        kCoul = ivec4(0xb9bec6, 0x000000, 0x000000, 0x000000);
        kManche = ivec4(-1, 0x000000, 0x000000, 0xb9bec6);
        kNombre = vec4(1.0, 0.0, 0.0, 0.0);
        break;
    case 123:
        kStyle = 1;
        kCoul = ivec4(0xd4d8de, 0x3a3e46, 0x000000, 0x000000);
        kManche = ivec4(-1, 0x000000, 0x000000, 0xd4d8de);
        kNombre = vec4(90.0, 0.0, 0.0, 0.0);
        break;
    case 127:
        kStyle = 3;
        kCoul = ivec4(0xb8bcc2, 0x5a5e64, 0x000000, 0x000000);
        kManche = ivec4(-1, 0x000000, 0x000000, 0xb8bcc2);
        kNombre = vec4(0.0, 0.0, 0.0, 0.0);
        break;
    case 133:
        kStyle = 4;
        kCoul = ivec4(0xc0c4ca, 0x2a2420, 0x000000, 0x000000);
        kManche = ivec4(-1, 0x000000, 0x000000, 0x2a2420);
        kNombre = vec4(0.0, 0.0, 0.0, 0.0);
        break;
    case 140:
        kStyle = 0;
        kCoul = ivec4(0xb07a40, 0x000000, 0x000000, 0x000000);
        kManche = ivec4(0x1a120a, 0x5a3e22, 0xc89050, 0xb07a40);
        kNombre = vec4(1.0, 0.0, 0.0, 0.0);
        break;
    case 152:
        kStyle = 4;
        kCoul = ivec4(0xa8aab0, 0x3a3a3e, 0x000000, 0x000000);
        kManche = ivec4(-1, 0x000000, 0x000000, 0xa8aab0);
        kNombre = vec4(0.0, 0.0, 0.0, 0.0);
        break;
    case 159:
        kStyle = 1;
        kCoul = ivec4(0xe0d0b8, 0x2e221a, 0x000000, 0x000000);
        kManche = ivec4(0x140e0a, 0x4a3628, 0xd8c8b0, 0xe0d0b8);
        kNombre = vec4(120.0, 0.0, 0.0, 0.0);
        break;
    case 307:
        kStyle = 0;
        kCoul = ivec4(0x3a3d44, 0x000000, 0x000000, 0x000000);
        kManche = ivec4(-1, 0x000000, 0x000000, 0x3a3d44);
        kNombre = vec4(1.0, 0.0, 0.0, 0.0);
        break;
    case 325:
        kStyle = 2;
        kCoul = ivec4(0x8a9098, 0x000000, 0x000000, 0x000000);
        kManche = ivec4(0x18191b, 0x4b4f53, 0x8a9098, 0x8a9098);
        kNombre = vec4(0.0, 0.0, 0.0, 0.0);
        break;
    case 334:
        kStyle = 0;
        kCoul = ivec4(0xd8b060, 0x000000, 0x000000, 0x000000);
        kManche = ivec4(-1, 0x000000, 0x000000, 0xd8b060);
        kNombre = vec4(0.8, 0.0, 0.0, 0.0);
        break;
    case 340:
        kStyle = 3;
        kCoul = ivec4(0x5a4a44, 0x1a1210, 0x000000, 0x000000);
        kManche = ivec4(0x100d0c, 0x312825, 0x5a4a44, 0x5a4a44);
        kNombre = vec4(0.0, 0.0, 0.0, 0.0);
        break;
    case 362:
        kStyle = 2;
        kCoul = ivec4(0x3a5a7a, 0x000000, 0x000000, 0x000000);
        kManche = ivec4(0x0a1015, 0x1f3143, 0x3a5a7a, 0x3a5a7a);
        kNombre = vec4(0.0, 0.0, 0.0, 0.0);
        break;
    case 368:
        kStyle = 5;
        kCoul = ivec4(0x8a5a34, 0x3a2214, 0x000000, 0x000000);
        kManche = ivec4(0x181009, 0x4b311c, 0x8a5a34, 0x3a2214);
        kNombre = vec4(0.0, 0.0, 0.0, 0.0);
        break;
    case 395:
        kStyle = 0;
        kCoul = ivec4(0x4a6aa8, 0x000000, 0x000000, 0x000000);
        kManche = ivec4(0x0d131e, 0x283a5c, 0x4a6aa8, 0x4a6aa8);
        kNombre = vec4(1.0, 0.0, 0.0, 0.0);
        break;
    case 400:
        kStyle = 1;
        kCoul = ivec4(0x8ab0f0, 0x0e1a3a, 0x000000, 0x000000);
        kManche = ivec4(0x181f2b, 0x4b6084, 0x8ab0f0, 0x8ab0f0);
        kNombre = vec4(100.0, 0.0, 0.0, 0.0);
        break;
    case 423:
        kStyle = 5;
        kCoul = ivec4(0x5a3a30, 0x120c0c, 0x000000, 0x000000);
        kManche = ivec4(-1, 0x000000, 0x000000, 0x120c0c);
        kNombre = vec4(0.0, 0.0, 0.0, 0.0);
        break;
    case 429:
        kStyle = 1;
        kCoul = ivec4(0xd8dce2, 0x2e3238, 0x000000, 0x000000);
        kManche = ivec4(-1, 0x000000, 0x000000, 0xd8dce2);
        kNombre = vec4(110.0, 0.0, 0.0, 0.0);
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
