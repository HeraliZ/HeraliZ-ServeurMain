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
    case 130:
        kStyle = 6;
        kCoul = ivec4(0xc8743a, 0x3aa088, 0x000000, 0x000000);
        kManche = ivec4(-1, 0x000000, 0x000000, 0xc8743a);
        kNombre = vec4(0.0, 0.0, 0.0, 0.0);
        break;
    case 136:
        kStyle = 8;
        kCoul = ivec4(0x99b8ff, 0x000000, 0x000000, 0x000000);
        kManche = ivec4(-1, 0x000000, 0x000000, 0x1a2a4a);
        kNombre = vec4(0.0, 0.0, 0.0, 0.0);
        break;
    case 177:
        kStyle = 3;
        kCoul = ivec4(0xc89a30, 0xf0d070, 0x8a4a20, 0x3a6ab8);
        kManche = ivec4(0x1a1006, 0x5a3a12, 0xf0d070, 0xc89a30);
        kNombre = vec4(0.0, 0.0, 0.0, 0.0);
        break;
    case 330:
        kStyle = 5;
        kCoul = ivec4(0x8a0a1a, 0xf0d080, 0x2a0a0a, 0x0a0204);
        kManche = ivec4(0x180104, 0x4b050e, 0xf0d080, 0x8a0a1a);
        kNombre = vec4(0.0, 0.0, 0.0, 0.0);
        break;
    case 338:
        kStyle = 2;
        kCoul = ivec4(0xe0b040, 0xff8020, 0x000000, 0x000000);
        kManche = ivec4(-1, 0x000000, 0x000000, 0xe0b040);
        kNombre = vec4(0.0, 0.0, 0.0, 0.0);
        break;
    case 351:
        kStyle = 1;
        kCoul = ivec4(0x0c0a14, 0x6a2aa0, 0xff40e0, 0x000000);
        kManche = ivec4(0x020103, 0x06050b, 0xff40e0, 0x0c0a14);
        kNombre = vec4(0.0, 0.0, 0.0, 0.0);
        break;
    case 365:
        kStyle = 5;
        kCoul = ivec4(0x0a4a8a, 0xf0f4f8, 0x30b0c0, 0x02101c);
        kManche = ivec4(0x010d18, 0x05284b, 0x30b0c0, 0x0a4a8a);
        kNombre = vec4(0.0, 0.0, 0.0, 0.0);
        break;
    case 379:
        kStyle = 2;
        kCoul = ivec4(0xc8ccd4, 0x80c0ff, 0x000000, 0x000000);
        kManche = ivec4(0x242426, 0x6e7074, 0x80c0ff, 0xc8ccd4);
        kNombre = vec4(0.0, 0.0, 0.0, 0.0);
        break;
    case 403:
        kStyle = 1;
        kCoul = ivec4(0x080e1a, 0x2a5a9a, 0x40c0ff, 0x000000);
        kManche = ivec4(0x010204, 0x04070e, 0x40c0ff, 0x080e1a);
        kNombre = vec4(0.0, 0.0, 0.0, 0.0);
        break;
    case 404:
        kStyle = 5;
        kCoul = ivec4(0x2a6ad8, 0xf0f6ff, 0x8ac8f0, 0x04102a);
        kManche = ivec4(0x071326, 0x173a76, 0x2a6ad8, 0x2a6ad8);
        kNombre = vec4(0.0, 0.0, 0.0, 0.0);
        break;
    case 406:
        kStyle = 2;
        kCoul = ivec4(0xd8dee8, 0x80c0ff, 0x000000, 0x000000);
        kManche = ivec4(0x262729, 0x767a7f, 0x80c0ff, 0xd8dee8);
        kNombre = vec4(0.0, 0.0, 0.0, 0.0);
        break;
    case 417:
        kStyle = 1;
        kCoul = ivec4(0x140806, 0x8a2a10, 0xff6020, 0x000000);
        kManche = ivec4(0x030101, 0x0b0403, 0xff6020, 0x140806);
        kNombre = vec4(0.0, 0.0, 0.0, 0.0);
        break;
    case 425:
        kStyle = 0;
        kCoul = ivec4(0x0c0e14, 0x40c8ff, 0x000000, 0x000000);
        kManche = ivec4(-1, 0x000000, 0x000000, 0x0c0e14);
        kNombre = vec4(0.0, 0.0, 0.0, 0.0);
        break;
    case 430:
        kStyle = 7;
        kCoul = ivec4(0x6a6e74, 0xa8501c, 0x000000, 0x000000);
        kManche = ivec4(-1, 0x000000, 0x000000, 0x6a6e74);
        kNombre = vec4(0.0, 0.0, 0.0, 0.0);
        break;
    case 431:
        kStyle = 5;
        kCoul = ivec4(0x0e0e10, 0x2a2a2e, 0xe8e4dc, 0xd8b050);
        kManche = ivec4(-1, 0x000000, 0x000000, 0x0e0e10);
        kNombre = vec4(0.0, 0.0, 0.0, 0.0);
        break;
    case 436:
        kStyle = 4;
        kCoul = ivec4(0x2a5ad8, 0xd8a840, 0xa8b0b8, 0x000000);
        kManche = ivec4(-1, 0x000000, 0x000000, 0x2a5ad8);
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
