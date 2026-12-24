#version 150

#moj_import <light.glsl>
#moj_import <fog.glsl>

// Sommets des skins (refonte du 24/12). outils/generer_camos.py en tire camo.vsh (camos des armes et des sacs, finitions des
// couteaux) et camo_120.vsh à camo_124.vsh (PALIERS : skins de couteaux par paliers, avec leur table de couleurs). Tout ce qui est pareil sur
// une face (normale, lumière, brouillard, partie de l'arme) se calcule ici et passe en « flat » : rien à refaire au pixel.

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
// 1 : la position au repos et la partie de l'arme arrivent avec chaque sommet (tampon des armes) ; 0 : carte de positions
uniform int CamoRepos;

uniform vec3 Light0_Direction;
uniform vec3 Light1_Direction;

// ombrage des entités de Minecraft (0,4 à 1) ; lumière du monde x teinte
flat out float ombrage;
flat out vec3 lumiere;
// part de brouillard
flat out float brouillard;
flat out vec3 viewNormal;
// 1 : texture de l'arme, 0.6 : celle du sac (dans l'atlas ; le grain de sa toile est atténué sous un skin), 0 : autre texture du même modèle,
// jamais camouflée
flat out float dedans;
// écart des lectures du relief, en coordonnées de texture
flat out vec2 pasRelief;
out vec2 texCoord0;
// point sur la carte de positions, en texels
out vec2 texelCarte;
// position dans le repère de la vue : reflets en perspective (voir camo_gabarit.fsh)
out vec3 viewPos;
// position du point dans sa face (quad du modèle) : (-0.5, -0.5) au coin 0, (0.5, -0.5) au coin 1, (0.5, 0.5) au coin 2,
// (-0.5, 0.5) au coin 3 ; interpolée, la même dans les deux triangles du quad
out vec2 quadUV;
// position au repos (repère de l'arme, comme la carte) et partie de l'arme, si CamoRepos vaut 1
out vec3 repos;
flat out float partie;

#ifdef PALIERS
uniform int CamoId;
// skin de couteau par paliers dessiné (camo_gabarit.fsh, lame()) : style, quatre couleurs, manche, nombres
flat out ivec4 kCoul;
flat out ivec4 kManche;
flat out vec4 kNombre;
flat out int kStyle;

// <skins_couteaux> : écrit par outils/skins_couteaux.py (catalogue des skins), ne pas modifier à la main
#if PALIERS == 120
void skinPalier() {
    switch (CamoId) {
    case 124:   // m9 | Blue Steel (Raffiné) : kTempered
        kStyle = 3;
        kCoul = ivec4(0xc8a865, 0x9a5a3a, 0x5a3aa0, 0x2a5ad8);
        kManche = ivec4(-1, 0x000000, 0x000000, 0x9a5a3a);
        kNombre = vec4(0.0, 0.0, 0.0, 0.0);
        break;
    case 125:   // m9 | Ocean Fade (Prestige) : kFade
        kStyle = 2;
        kCoul = ivec4(0x2c2ab8, 0x1aa0d8, 0x4ef0d0, 0x000000);
        kManche = ivec4(-1, 0x000000, 0x000000, 0x2c2ab8);
        kNombre = vec4(0.0, 0.0, 0.0, 0.0);
        break;
    case 142:   // tac_dagger | Sunset (Raffiné) : kAnodFade
        kStyle = 1;
        kCoul = ivec4(0xe0306a, 0xffa030, 0x000000, 0x000000);
        kManche = ivec4(0x1a0a10, 0x5a1a30, 0xffa030, 0xe0306a);
        kNombre = vec4(0.0, 0.0, 0.0, 0.0);
        break;
    case 148:   // creed | Twin Tone (Raffiné) : kTwoTone
        kStyle = 6;
        kCoul = ivec4(0xe8e8e4, 0x16171a, 0xe02030, 0x000000);
        kManche = ivec4(0x0e0e10, 0x2a2a2e, 0xe02030, 0xe8e8e4);
        kNombre = vec4(0.0, 0.0, 0.0, 0.0);
        break;
    case 149:   // creed | Prism (Prestige) : kPrism
        kStyle = 5;
        kCoul = ivec4(0xc0c4cc, 0x000000, 0x000000, 0x000000);
        kManche = ivec4(0x101014, 0x3a3a48, 0x9ad8ff, 0xc0c4cc);
        kNombre = vec4(0.0, 0.0, 0.4, 0.0);
        break;
    case 153:   // desmoulins_edge | Rose Gold (Raffiné) : kAnodFade
        kStyle = 1;
        kCoul = ivec4(0xd88a8a, 0xf2c8a0, 0x000000, 0x000000);
        kManche = ivec4(-1, 0x000000, 0x000000, 0xd88a8a);
        kNombre = vec4(0.0, 0.0, 0.0, 0.0);
        break;
    case 165:   // executor | Hazard (Raffiné) : kTwoTone
        kStyle = 6;
        kCoul = ivec4(0xf0c020, 0x141416, 0xffffff, 0x000000);
        kManche = ivec4(0x0e0e10, 0x2a2a2c, 0xf0c020, 0xf0c020);
        kNombre = vec4(0.0, 0.0, 0.0, 0.0);
        break;
    case 166:   // executor | Toxic Fade (Prestige) : kFade
        kStyle = 2;
        kCoul = ivec4(0x1a6a20, 0x7ad020, 0xf0f040, 0x000000);
        kManche = ivec4(0x0a1a0a, 0x1a4a1a, 0x9af030, 0x1a6a20);
        kNombre = vec4(0.0, 0.0, 0.5, 0.0);
        break;
    case 170:   // mercy | Azure Temper (Raffiné) : kTempered
        kStyle = 3;
        kCoul = ivec4(0xd8d0b0, 0x9ac0d8, 0x3a7ad8, 0x1a2a8a);
        kManche = ivec4(0x0e1428, 0x2a4a8a, 0x9ac0d8, 0x9ac0d8);
        kNombre = vec4(0.0, 0.0, 0.0, 0.0);
        break;
    case 178:   // desmoulins_edge | Garnet (Ultime) : gemDoppler
        kStyle = 0;
        kCoul = ivec4(0x14000a, 0x5a0628, 0xa0103a, 0xff90b0);
        kManche = ivec4(-1, 0x000000, 0x000000, 0x14000a);
        kNombre = vec4(0.12, 0.0, 0.0, 0.0);
        break;
    case 179:   // executor | Amethyst (Ultime) : gemDoppler
        kStyle = 0;
        kCoul = ivec4(0x12021e, 0x5a1490, 0xa040e8, 0xe8b0ff);
        kManche = ivec4(0x0a0410, 0x2a0e44, 0xb060ff, 0x12021e);
        kNombre = vec4(0.12, 0.0, 0.5, 0.0);
        break;
    case 311:   // karambit | Titanium (Prestige) : kTitanium
        kStyle = 4;
        kCoul = ivec4(0x000000, 0x000000, 0x000000, 0x000000);
        kManche = ivec4(-1, 0x000000, 0x000000, 0x202020);
        kNombre = vec4(0.0, 0.0, 0.0, 0.0);
        break;
    case 331:   // creed | Tanzanite (Ultime) : gemDoppler
        kStyle = 0;
        kCoul = ivec4(0x0a0628, 0x3a2aa0, 0x7a6af0, 0xd0c8ff);
        kManche = ivec4(0x010107, 0x050316, 0x7a6af0, 0x0a0628);
        kNombre = vec4(0.12, 0.0, 0.0, 0.0);
        break;
    case 345:   // dragons_fang | Citrine (Ultime) : gemDoppler
        kStyle = 0;
        kCoul = ivec4(0x2a1400, 0xa05a00, 0xf0b020, 0xfff0a0);
        kManche = ivec4(0x070300, 0x170b00, 0xf0b020, 0x2a1400);
        kNombre = vec4(0.12, 0.0, 0.0, 0.0);
        break;
    case 352:   // executor | Onyx (Ultime) : gemDoppler
        kStyle = 0;
        kCoul = ivec4(0x020203, 0x1a1a20, 0x50545e, 0xc0c8d8);
        kManche = ivec4(0x000000, 0x010101, 0xc0c8d8, 0x020203);
        kNombre = vec4(0.05, 0.0, 0.0, 0.0);
        break;
    case 359:   // mercy | Rose Quartz (Ultime) : gemDoppler
        kStyle = 0;
        kCoul = ivec4(0x2a0614, 0xa03a6a, 0xf08ab8, 0xffd8ea);
        kManche = ivec4(0x070103, 0x17030b, 0xf08ab8, 0x2a0614);
        kNombre = vec4(0.1, 0.0, 0.0, 0.0);
        break;
    case 366:   // sea_gleam | Aquamarine (Ultime) : gemDoppler
        kStyle = 0;
        kCoul = ivec4(0x002a2e, 0x008a90, 0x30e0d8, 0xc0fff8);
        kManche = ivec4(0x000708, 0x001719, 0x30e0d8, 0x002a2e);
        kNombre = vec4(0.12, 0.0, 0.0, 0.0);
        break;
    case 376:   // baseball_bat | Tempered Alloy (Raffiné) : kTempered
        kStyle = 3;
        kCoul = ivec4(0xd8c890, 0xc07a40, 0x7a3ab0, 0x2a60e0);
        kManche = ivec4(0x262419, 0x766e4f, 0x2a60e0, 0xc07a40);
        kNombre = vec4(0.0, 0.0, 0.0, 0.0);
        break;
    case 377:   // baseball_bat | Midnight Fade (Prestige) : kFade
        kStyle = 2;
        kCoul = ivec4(0x10103a, 0x6a2ab8, 0xe060c0, 0x000000);
        kManche = ivec4(0x02020a, 0x08081f, 0xe060c0, 0x10103a);
        kNombre = vec4(0.0, 0.0, 0.0, 0.0);
        break;
    case 421:   // cs2_skeleton | Stained (Raffiné) : kTempered
        kStyle = 3;
        kCoul = ivec4(0xa89880, 0x7a5a8a, 0x4a3a80, 0x2a2c4a);
        kManche = ivec4(-1, 0x000000, 0x000000, 0x7a5a8a);
        kNombre = vec4(0.0, 0.0, 0.0, 0.0);
        break;
    case 427:   // cs2_push | Blued Steel (Raffiné) : kTempered
        kStyle = 3;
        kCoul = ivec4(0xb0a070, 0x6a5aa0, 0x2a4ad0, 0x1a2a6a);
        kManche = ivec4(-1, 0x000000, 0x000000, 0x6a5aa0);
        kNombre = vec4(0.0, 0.0, 0.0, 0.0);
        break;
    case 433:   // cs2_stiletto | Rosso (Raffiné) : kTwoTone
        kStyle = 6;
        kCoul = ivec4(0xc0141e, 0x121214, 0xe8e4dc, 0x000000);
        kManche = ivec4(-1, 0x000000, 0x000000, 0xc0141e);
        kNombre = vec4(0.0, 0.0, 0.0, 0.0);
        break;
    case 434:   // cs2_stiletto | Mirage (Raffiné) : kAnodFade
        kStyle = 1;
        kCoul = ivec4(0x8a3ae0, 0x20d0c8, 0x000000, 0x000000);
        kManche = ivec4(-1, 0x000000, 0x000000, 0x8a3ae0);
        kNombre = vec4(0.0, 0.0, 0.0, 0.0);
        break;
    }
}
#endif
#if PALIERS == 121
void skinPalier() {
    switch (CamoId) {
    case 120:   // m9 | Night Ops (Classique) : kNightOps
        kStyle = 2;
        kCoul = ivec4(0x383a41, 0xe02a36, 0x000000, 0x000000);
        kManche = ivec4(-1, 0x000000, 0x000000, 0x383a41);
        kNombre = vec4(0.0, 0.0, 0.0, 0.0);
        break;
    case 121:   // m9 | Forest DDPAT (Classique) : kCamo
        kStyle = 0;
        kCoul = ivec4(0x6a7450, 0x3e4830, 0x9a9a72, 0x22281a);
        kManche = ivec4(-1, 0x000000, 0x000000, 0x6a7450);
        kNombre = vec4(7.0, 1.0, 0.0, 0.0);
        break;
    case 126:   // karambit | Urban Masked (Classique) : kCamo
        kStyle = 0;
        kCoul = ivec4(0x8a8e94, 0x4a4e55, 0xc8ccd2, 0x24272b);
        kManche = ivec4(-1, 0x000000, 0x000000, 0x8a8e94);
        kNombre = vec4(6.0, 0.0, 0.0, 0.0);
        break;
    case 128:   // karambit | Coyote (Classique) : kCerakote
        kStyle = 1;
        kCoul = ivec4(0x9a7a52, 0x000000, 0x000000, 0x000000);
        kManche = ivec4(-1, 0x000000, 0x000000, 0x9a7a52);
        kNombre = vec4(0.0, 0.0, 0.0, 0.0);
        break;
    case 139:   // tac_dagger | Tiger Stripe (Classique) : kTigerStripe
        kStyle = 3;
        kCoul = ivec4(0x8a8a5a, 0x4a5a30, 0x16180e, 0x000000);
        kManche = ivec4(0x14160e, 0x3a4228, 0x8a8a5a, 0x8a8a5a);
        kNombre = vec4(0.0, 0.0, 0.0, 0.0);
        break;
    case 146:   // creed | Blackout (Classique) : kNightOps
        kStyle = 2;
        kCoul = ivec4(0x34353a, 0xe8b850, 0x000000, 0x000000);
        kManche = ivec4(0x0a0a0c, 0x1e1e22, 0xd8a840, 0x34353a);
        kNombre = vec4(0.0, 0.0, 0.0, 0.0);
        break;
    case 158:   // dragons_fang | Charcoal (Classique) : kCerakote
        kStyle = 1;
        kCoul = ivec4(0x2e3034, 0x000000, 0x000000, 0x000000);
        kManche = ivec4(0x0e0e10, 0x2a2c30, 0x6a6e74, 0x2e3034);
        kNombre = vec4(0.0, 0.0, 0.0, 0.0);
        break;
    case 163:   // executor | Urban Digital (Classique) : kCamo
        kStyle = 0;
        kCoul = ivec4(0x6a6e74, 0x3a3d42, 0xa8acb2, 0x1c1e22);
        kManche = ivec4(0x141518, 0x3a3d42, 0xa8acb2, 0x6a6e74);
        kNombre = vec4(7.0, 1.0, 0.0, 0.0);
        break;
    case 169:   // mercy | Snow Camo (Classique) : kCamo
        kStyle = 0;
        kCoul = ivec4(0xf0f2f4, 0xb8bec6, 0x7a828c, 0xd8dce2);
        kManche = ivec4(0x3a4048, 0xb8bec6, 0xf0f2f4, 0xf0f2f4);
        kNombre = vec4(6.0, 0.0, 0.0, 0.0);
        break;
    case 173:   // sea_gleam | Navy (Classique) : kCerakote
        kStyle = 1;
        kCoul = ivec4(0x1e2e4a, 0x000000, 0x000000, 0x000000);
        kManche = ivec4(0x0a1020, 0x1e2e4a, 0x6a8ab8, 0x1e2e4a);
        kNombre = vec4(0.0, 0.0, 0.0, 0.0);
        break;
    case 176:   // sea_gleam | Tide Stripe (Raffiné) : kStripes
        kStyle = 4;
        kCoul = ivec4(0x0e2a3a, 0x1a8a9a, 0x000000, 0x000000);
        kManche = ivec4(0x081a24, 0x0e2a3a, 0x1a8a9a, 0x0e2a3a);
        kNombre = vec4(8.0, 0.0, 0.0, 0.0);
        break;
    case 300:   // m9 | Battle Worn (Classique) : kBattleWorn
        kStyle = 6;
        kCoul = ivec4(0x4a5a3a, 0xb8bcc2, 0x000000, 0x000000);
        kManche = ivec4(-1, 0x000000, 0x000000, 0x4a5a3a);
        kNombre = vec4(0.0, 0.0, 0.0, 0.0);
        break;
    case 306:   // karambit | Arid Digital (Classique) : kCamo
        kStyle = 0;
        kCoul = ivec4(0xc8b490, 0x9a7a52, 0x6a5a3a, 0xe0d4b4);
        kManche = ivec4(-1, 0x000000, 0x000000, 0xc8b490);
        kNombre = vec4(6.0, 1.0, 0.0, 0.0);
        break;
    case 308:   // karambit | Ember Worn (Classique) : kBattleWorn
        kStyle = 6;
        kCoul = ivec4(0xa83a1a, 0xb0b4ba, 0x000000, 0x000000);
        kManche = ivec4(-1, 0x000000, 0x000000, 0xa83a1a);
        kNombre = vec4(0.0, 0.0, 0.0, 0.0);
        break;
    case 312:   // butterfly | Forest Camo (Classique) : kCamo
        kStyle = 0;
        kCoul = ivec4(0x4a5a3a, 0x2a3a22, 0x6a7a4a, 0x1a2214);
        kManche = ivec4(-1, 0x000000, 0x000000, 0x2a3a22);
        kNombre = vec4(5.0, 0.0, 0.0, 0.0);
        break;
    case 314:   // butterfly | Polar Spray (Classique) : kSpray
        kStyle = 5;
        kCoul = ivec4(0xe8ecf0, 0x8aa0b8, 0x000000, 0x000000);
        kManche = ivec4(-1, 0x000000, 0x000000, 0x5a6a80);
        kNombre = vec4(0.0, 0.0, 0.0, 0.0);
        break;
    case 316:   // butterfly | Neon Stripe (Raffiné) : kStripes
        kStyle = 4;
        kCoul = ivec4(0x101014, 0x30e0a0, 0x000000, 0x000000);
        kManche = ivec4(-1, 0x000000, 0x000000, 0x0e4a36);
        kNombre = vec4(8.0, 0.0, 0.0, 0.0);
        break;
    case 318:   // tac_dagger | Urban Worn (Classique) : kBattleWorn
        kStyle = 6;
        kCoul = ivec4(0x3a3e44, 0xb8bcc2, 0x000000, 0x000000);
        kManche = ivec4(0x0a0b0c, 0x1f2225, 0xb8bcc2, 0x3a3e44);
        kNombre = vec4(0.0, 0.0, 0.0, 0.0);
        break;
    case 326:   // creed | Midnight Camo (Classique) : kCamo
        kStyle = 0;
        kCoul = ivec4(0x2a3048, 0x1a1e30, 0x3a4460, 0x0e1018);
        kManche = ivec4(0x07080c, 0x171a27, 0x3a4460, 0x2a3048);
        kNombre = vec4(6.0, 0.0, 0.0, 0.0);
        break;
    case 332:   // desmoulins_edge | Night Digital (Classique) : kCamo
        kStyle = 0;
        kCoul = ivec4(0x5a5a64, 0x3a3a44, 0x7a7a86, 0x24242c);
        kManche = ivec4(-1, 0x000000, 0x000000, 0x5a5a64);
        kNombre = vec4(5.0, 1.0, 0.0, 0.0);
        break;
    case 346:   // executor | Charcoal Worn (Classique) : kBattleWorn
        kStyle = 6;
        kCoul = ivec4(0x26282c, 0x9aa0a8, 0x000000, 0x000000);
        kManche = ivec4(0x060707, 0x141618, 0x9aa0a8, 0x26282c);
        kNombre = vec4(0.0, 0.0, 0.0, 0.0);
        break;
    case 355:   // mercy | Steel Worn (Classique) : kBattleWorn
        kStyle = 6;
        kCoul = ivec4(0x5a6a7a, 0xd0d4da, 0x000000, 0x000000);
        kManche = ivec4(0x101315, 0x313a43, 0xd0d4da, 0x5a6a7a);
        kNombre = vec4(0.0, 0.0, 0.0, 0.0);
        break;
    case 360:   // sea_gleam | Coral Worn (Classique) : kBattleWorn
        kStyle = 6;
        kCoul = ivec4(0xd86a50, 0xb8c0c8, 0x000000, 0x000000);
        kManche = ivec4(0x26130e, 0x763a2c, 0xd86a50, 0xd86a50);
        kNombre = vec4(0.0, 0.0, 0.0, 0.0);
        break;
    case 371:   // baseball_bat | Graphite (Classique) : kCerakote
        kStyle = 1;
        kCoul = ivec4(0x34363a, 0x000000, 0x000000, 0x000000);
        kManche = ivec4(0x09090a, 0x1c1d1f, 0x34363a, 0x34363a);
        kNombre = vec4(0.0, 0.0, 0.0, 0.0);
        break;
    case 373:   // baseball_bat | Slugger Stripes (Raffiné) : kStripes
        kStyle = 4;
        kCoul = ivec4(0xe8e8e4, 0xc01820, 0x000000, 0x000000);
        kManche = ivec4(0x292929, 0x7f7f7d, 0xc01820, 0xe8e8e4);
        kNombre = vec4(6.0, 0.0, 0.0, 0.0);
        break;
    case 394:   // ct_knife | Ranger Digital (Classique) : kCamo
        kStyle = 0;
        kCoul = ivec4(0x5a6a4a, 0x3a4a30, 0x8a9a6a, 0x1e2618);
        kManche = ivec4(0x10130d, 0x313a28, 0x8a9a6a, 0x5a6a4a);
        kNombre = vec4(7.0, 1.0, 0.0, 0.0);
        break;
    case 397:   // ct_knife | Navy Worn (Classique) : kBattleWorn
        kStyle = 6;
        kCoul = ivec4(0x1e2a44, 0xb0b6be, 0x000000, 0x000000);
        kManche = ivec4(0x05070c, 0x101725, 0xb0b6be, 0x1e2a44);
        kNombre = vec4(0.0, 0.0, 0.0, 0.0);
        break;
    case 399:   // ct_knife | Steel Blue (Classique) : kCerakote
        kStyle = 1;
        kCoul = ivec4(0x3a5070, 0x000000, 0x000000, 0x000000);
        kManche = ivec4(0x0a0e14, 0x1f2c3d, 0x3a5070, 0x3a5070);
        kNombre = vec4(0.0, 0.0, 0.0, 0.0);
        break;
    case 402:   // ct_knife | Blue Stripe (Raffiné) : kStripes
        kStyle = 4;
        kCoul = ivec4(0x0e1428, 0x2a5ad8, 0x000000, 0x000000);
        kManche = ivec4(0x020307, 0x070b16, 0x2a5ad8, 0x0e1428);
        kNombre = vec4(8.0, 0.0, 0.0, 0.0);
        break;
    case 407:   // t_knife | Desert Digital (Classique) : kCamo
        kStyle = 0;
        kCoul = ivec4(0xc8a878, 0x9a7a4a, 0x7a5a34, 0xe0cca0);
        kManche = ivec4(0x241e15, 0x6e5c42, 0xc8a878, 0xc8a878);
        kNombre = vec4(6.0, 1.0, 0.0, 0.0);
        break;
    case 409:   // t_knife | Red Worn (Classique) : kBattleWorn
        kStyle = 6;
        kCoul = ivec4(0x8a1a14, 0xb8bcc2, 0x000000, 0x000000);
        kManche = ivec4(0x180403, 0x4b0e0b, 0x8a1a14, 0x8a1a14);
        kNombre = vec4(0.0, 0.0, 0.0, 0.0);
        break;
    case 422:   // cs2_skeleton | Boreal Forest (Classique) : kCamo
        kStyle = 0;
        kCoul = ivec4(0x6a7a52, 0x3a4a2e, 0x9a9a72, 0x22281a);
        kManche = ivec4(-1, 0x000000, 0x000000, 0x6a7a52);
        kNombre = vec4(6.0, 0.0, 0.0, 0.0);
        break;
    case 428:   // cs2_push | Arctic Camo (Classique) : kCamo
        kStyle = 0;
        kCoul = ivec4(0xeef2f6, 0xaab4c0, 0x6a7684, 0xd0d8e0);
        kManche = ivec4(-1, 0x000000, 0x000000, 0xeef2f6);
        kNombre = vec4(7.0, 1.0, 0.0, 0.0);
        break;
    }
}
#endif
#if PALIERS == 122
void skinPalier() {
    switch (CamoId) {
    case 122:   // m9 | Satin (Classique) : kSatin
        kStyle = 0;
        kCoul = ivec4(0xb9bec6, 0x000000, 0x000000, 0x000000);
        kManche = ivec4(-1, 0x000000, 0x000000, 0xb9bec6);
        kNombre = vec4(1.0, 0.0, 0.0, 0.0);
        break;
    case 123:   // m9 | Damascus Steel (Raffiné) : kDamascus
        kStyle = 1;
        kCoul = ivec4(0xd4d8de, 0x3a3e46, 0x000000, 0x000000);
        kManche = ivec4(-1, 0x000000, 0x000000, 0xd4d8de);
        kNombre = vec4(90.0, 0.0, 0.0, 0.0);
        break;
    case 127:   // karambit | Stonewash (Classique) : kStonewash
        kStyle = 3;
        kCoul = ivec4(0xb8bcc2, 0x5a5e64, 0x000000, 0x000000);
        kManche = ivec4(-1, 0x000000, 0x000000, 0xb8bcc2);
        kNombre = vec4(0.0, 0.0, 0.0, 0.0);
        break;
    case 133:   // butterfly | Scorched (Classique) : kScorched
        kStyle = 4;
        kCoul = ivec4(0xc0c4ca, 0x2a2420, 0x000000, 0x000000);
        kManche = ivec4(-1, 0x000000, 0x000000, 0x2a2420);
        kNombre = vec4(0.0, 0.0, 0.0, 0.0);
        break;
    case 140:   // tac_dagger | Satin Bronze (Classique) : kSatin
        kStyle = 0;
        kCoul = ivec4(0xb07a40, 0x000000, 0x000000, 0x000000);
        kManche = ivec4(0x1a120a, 0x5a3e22, 0xc89050, 0xb07a40);
        kNombre = vec4(1.0, 0.0, 0.0, 0.0);
        break;
    case 152:   // desmoulins_edge | Ash (Classique) : kScorched
        kStyle = 4;
        kCoul = ivec4(0xa8aab0, 0x3a3a3e, 0x000000, 0x000000);
        kManche = ivec4(-1, 0x000000, 0x000000, 0xa8aab0);
        kNombre = vec4(0.0, 0.0, 0.0, 0.0);
        break;
    case 159:   // dragons_fang | Forged Damascus (Raffiné) : kDamascus
        kStyle = 1;
        kCoul = ivec4(0xe0d0b8, 0x2e221a, 0x000000, 0x000000);
        kManche = ivec4(0x140e0a, 0x4a3628, 0xd8c8b0, 0xe0d0b8);
        kNombre = vec4(120.0, 0.0, 0.0, 0.0);
        break;
    case 307:   // karambit | Black Satin (Classique) : kSatin
        kStyle = 0;
        kCoul = ivec4(0x3a3d44, 0x000000, 0x000000, 0x000000);
        kManche = ivec4(-1, 0x000000, 0x000000, 0x3a3d44);
        kNombre = vec4(1.0, 0.0, 0.0, 0.0);
        break;
    case 325:   // creed | Hammered Steel (Classique) : kHammered
        kStyle = 2;
        kCoul = ivec4(0x8a9098, 0x000000, 0x000000, 0x000000);
        kManche = ivec4(0x18191b, 0x4b4f53, 0x8a9098, 0x8a9098);
        kNombre = vec4(0.0, 0.0, 0.0, 0.0);
        break;
    case 334:   // desmoulins_edge | Gilded (Classique) : kSatin
        kStyle = 0;
        kCoul = ivec4(0xd8b060, 0x000000, 0x000000, 0x000000);
        kManche = ivec4(-1, 0x000000, 0x000000, 0xd8b060);
        kNombre = vec4(0.8, 0.0, 0.0, 0.0);
        break;
    case 340:   // dragons_fang | Volcanic (Classique) : kStonewash
        kStyle = 3;
        kCoul = ivec4(0x5a4a44, 0x1a1210, 0x000000, 0x000000);
        kManche = ivec4(0x100d0c, 0x312825, 0x5a4a44, 0x5a4a44);
        kNombre = vec4(0.0, 0.0, 0.0, 0.0);
        break;
    case 362:   // sea_gleam | Deep Hammered (Classique) : kHammered
        kStyle = 2;
        kCoul = ivec4(0x3a5a7a, 0x000000, 0x000000, 0x000000);
        kManche = ivec4(0x0a1015, 0x1f3143, 0x3a5a7a, 0x3a5a7a);
        kNombre = vec4(0.0, 0.0, 0.0, 0.0);
        break;
    case 368:   // baseball_bat | Walnut (Classique) : kWood
        kStyle = 5;
        kCoul = ivec4(0x8a5a34, 0x3a2214, 0x000000, 0x000000);
        kManche = ivec4(0x181009, 0x4b311c, 0x8a5a34, 0x3a2214);
        kNombre = vec4(0.0, 0.0, 0.0, 0.0);
        break;
    case 395:   // ct_knife | Blue Satin (Classique) : kSatin
        kStyle = 0;
        kCoul = ivec4(0x4a6aa8, 0x000000, 0x000000, 0x000000);
        kManche = ivec4(0x0d131e, 0x283a5c, 0x4a6aa8, 0x4a6aa8);
        kNombre = vec4(1.0, 0.0, 0.0, 0.0);
        break;
    case 400:   // ct_knife | Cobalt Damascus (Raffiné) : kDamascus
        kStyle = 1;
        kCoul = ivec4(0x8ab0f0, 0x0e1a3a, 0x000000, 0x000000);
        kManche = ivec4(0x181f2b, 0x4b6084, 0x8ab0f0, 0x8ab0f0);
        kNombre = vec4(100.0, 0.0, 0.0, 0.0);
        break;
    case 423:   // cs2_skeleton | Black Laminate (Raffiné) : kWood
        kStyle = 5;
        kCoul = ivec4(0x5a3a30, 0x120c0c, 0x000000, 0x000000);
        kManche = ivec4(-1, 0x000000, 0x000000, 0x120c0c);
        kNombre = vec4(0.0, 0.0, 0.0, 0.0);
        break;
    case 429:   // cs2_push | Damascus Steel (Raffiné) : kDamascus
        kStyle = 1;
        kCoul = ivec4(0xd8dce2, 0x2e3238, 0x000000, 0x000000);
        kManche = ivec4(-1, 0x000000, 0x000000, 0xd8dce2);
        kNombre = vec4(110.0, 0.0, 0.0, 0.0);
        break;
    }
}
#endif
#if PALIERS == 123
void skinPalier() {
    switch (CamoId) {
    case 143:   // tac_dagger | Emerald Web (Prestige) : kWeb
        kStyle = 6;
        kCoul = ivec4(0x0a4a24, 0x16903c, 0x020604, 0x000000);
        kManche = ivec4(0x020604, 0x0a3a1c, 0x16c04c, 0x0a4a24);
        kNombre = vec4(0.0, 0.0, 0.0, 0.0);
        break;
    case 147:   // creed | Freehand (Raffiné) : kFreehand
        kStyle = 5;
        kCoul = ivec4(0xe8e4dc, 0x1a1a1a, 0xe02a2a, 0x2a6ae0);
        kManche = ivec4(0x141414, 0x3a3a3a, 0xe02a2a, 0xe8e4dc);
        kNombre = vec4(0.0, 0.0, 0.0, 0.0);
        break;
    case 155:   // desmoulins_edge | Silver Arabesque (Prestige) : kEngraved
        kStyle = 7;
        kCoul = ivec4(0xd0d6de, 0x1a3a8a, 0x000000, 0x000000);
        kManche = ivec4(-1, 0x000000, 0x000000, 0xd0d6de);
        kNombre = vec4(0.0, 0.0, 0.0, 0.0);
        break;
    case 303:   // m9 | Leopard (Raffiné) : kLeopard
        kStyle = 1;
        kCoul = ivec4(0xd8b070, 0xa86a2a, 0x1a1208, 0x000000);
        kManche = ivec4(-1, 0x000000, 0x000000, 0xd8b070);
        kNombre = vec4(0.0, 0.0, 0.0, 0.0);
        break;
    case 304:   // m9 | Shard (Raffiné) : kFacets
        kStyle = 2;
        kCoul = ivec4(0x1a3a6a, 0x2a6ab8, 0x8ab8e8, 0x000000);
        kManche = ivec4(-1, 0x000000, 0x000000, 0x1a3a6a);
        kNombre = vec4(0.0, 0.0, 0.0, 0.0);
        break;
    case 305:   // m9 | Sakura (Prestige) : kSakura
        kStyle = 4;
        kCoul = ivec4(0x120c10, 0xf0a0c0, 0x3a2418, 0x000000);
        kManche = ivec4(-1, 0x000000, 0x000000, 0x120c10);
        kNombre = vec4(0.0, 0.0, 0.0, 0.0);
        break;
    case 309:   // karambit | Splatter (Raffiné) : kSplatter
        kStyle = 3;
        kCoul = ivec4(0x16171a, 0xe02a6a, 0x30c0e0, 0x000000);
        kManche = ivec4(-1, 0x000000, 0x000000, 0x16171a);
        kNombre = vec4(0.0, 0.0, 0.0, 0.0);
        break;
    case 321:   // tac_dagger | Ember Shard (Raffiné) : kFacets
        kStyle = 2;
        kCoul = ivec4(0x6a1a0a, 0xc04018, 0xf0a040, 0x000000);
        kManche = ivec4(0x130401, 0x3a0e05, 0xf0a040, 0x6a1a0a);
        kNombre = vec4(0.0, 0.0, 0.0, 0.0);
        break;
    case 322:   // tac_dagger | Snow Leopard (Raffiné) : kLeopard
        kStyle = 1;
        kCoul = ivec4(0xe8e8ea, 0xb8bcc4, 0x2a2c30, 0x000000);
        kManche = ivec4(0x29292a, 0x7f7f80, 0xe8e8ea, 0xe8e8ea);
        kNombre = vec4(0.0, 0.0, 0.0, 0.0);
        break;
    case 328:   // creed | Ink Splatter (Raffiné) : kSplatter
        kStyle = 3;
        kCoul = ivec4(0xe8e4dc, 0x101012, 0xc01820, 0x000000);
        kManche = ivec4(0x292927, 0x7f7d79, 0xc01820, 0xe8e4dc);
        kNombre = vec4(0.0, 0.0, 0.0, 0.0);
        break;
    case 336:   // desmoulins_edge | Crimson Shard (Raffiné) : kFacets
        kStyle = 2;
        kCoul = ivec4(0x3a0610, 0x8a1020, 0xd02040, 0x000000);
        kManche = ivec4(-1, 0x000000, 0x000000, 0x3a0610);
        kNombre = vec4(0.0, 0.0, 0.0, 0.0);
        break;
    case 337:   // desmoulins_edge | Obsidian Sakura (Prestige) : kSakura
        kStyle = 4;
        kCoul = ivec4(0x08080a, 0xe02040, 0x2a2a2e, 0x000000);
        kManche = ivec4(-1, 0x000000, 0x000000, 0x08080a);
        kNombre = vec4(0.0, 0.0, 0.0, 0.0);
        break;
    case 349:   // executor | Toxic Splatter (Raffiné) : kSplatter
        kStyle = 3;
        kCoul = ivec4(0x141614, 0x9af030, 0xf0e040, 0x000000);
        kManche = ivec4(0x030303, 0x0b0c0b, 0x9af030, 0x141614);
        kNombre = vec4(0.0, 0.0, 0.0, 0.0);
        break;
    case 350:   // executor | Violet Shard (Raffiné) : kFacets
        kStyle = 2;
        kCoul = ivec4(0x2a1048, 0x5a2a90, 0xa060e0, 0x000000);
        kManche = ivec4(0x07020c, 0x170827, 0xa060e0, 0x2a1048);
        kNombre = vec4(0.0, 0.0, 0.0, 0.0);
        break;
    case 356:   // mercy | Celestial Shard (Raffiné) : kFacets
        kStyle = 2;
        kCoul = ivec4(0xd8e4f0, 0x8ab0d8, 0xf0d8a0, 0x000000);
        kManche = ivec4(0x26292b, 0x767d84, 0xf0d8a0, 0xd8e4f0);
        kNombre = vec4(0.0, 0.0, 0.0, 0.0);
        break;
    case 363:   // sea_gleam | Reef Splatter (Raffiné) : kSplatter
        kStyle = 3;
        kCoul = ivec4(0x0e2a3a, 0xf08a50, 0x40e0d0, 0x000000);
        kManche = ivec4(0x02070a, 0x07171f, 0x40e0d0, 0x0e2a3a);
        kNombre = vec4(0.0, 0.0, 0.0, 0.0);
        break;
    case 374:   // baseball_bat | Graffiti (Raffiné) : kSplatter
        kStyle = 3;
        kCoul = ivec4(0x1a1a1c, 0xf0e020, 0x20c0f0, 0x000000);
        kManche = ivec4(0x040405, 0x0e0e0f, 0xf0e020, 0x1a1a1c);
        kNombre = vec4(0.0, 0.0, 0.0, 0.0);
        break;
    case 378:   // baseball_bat | Red Crackle (Prestige) : kKintsugi
        kStyle = 0;
        kCoul = ivec4(0x8a1018, 0xf0c050, 0x000000, 0x000000);
        kManche = ivec4(0x180204, 0x4b080d, 0xf0c050, 0x8a1018);
        kNombre = vec4(0.0, 0.0, 0.0, 0.0);
        break;
    case 401:   // ct_knife | Ice Shard (Raffiné) : kFacets
        kStyle = 2;
        kCoul = ivec4(0x8ab8e8, 0xd8ecff, 0x3a6ab8, 0x000000);
        kManche = ivec4(0x182129, 0x4b657f, 0x3a6ab8, 0x8ab8e8);
        kNombre = vec4(0.0, 0.0, 0.0, 0.0);
        break;
    case 413:   // t_knife | Sunburst (Raffiné) : kFacets
        kStyle = 2;
        kCoul = ivec4(0xf0a030, 0xe05a20, 0xffd060, 0x000000);
        kManche = ivec4(0x2b1c08, 0x84581a, 0xf0a030, 0xf0a030);
        kNombre = vec4(0.0, 0.0, 0.0, 0.0);
        break;
    case 415:   // t_knife | Red Splatter (Raffiné) : kSplatter
        kStyle = 3;
        kCoul = ivec4(0xd8d0c0, 0xc01818, 0x101010, 0x000000);
        kManche = ivec4(0x262522, 0x767269, 0xc01818, 0xd8d0c0);
        kNombre = vec4(0.0, 0.0, 0.0, 0.0);
        break;
    case 418:   // t_knife | Desert Sakura (Prestige) : kSakura
        kStyle = 4;
        kCoul = ivec4(0x2a1a10, 0xf0b080, 0x0e0806, 0x000000);
        kManche = ivec4(0x070402, 0x170e08, 0xf0b080, 0x2a1a10);
        kNombre = vec4(0.0, 0.0, 0.0, 0.0);
        break;
    case 424:   // cs2_skeleton | Ossuary (Prestige) : kEngraved
        kStyle = 7;
        kCoul = ivec4(0xe4dcc8, 0x1a1412, 0x000000, 0x000000);
        kManche = ivec4(-1, 0x000000, 0x000000, 0xe4dcc8);
        kNombre = vec4(0.0, 0.0, 0.0, 0.0);
        break;
    case 432:   // cs2_stiletto | Vendetta (Prestige) : kKintsugi
        kStyle = 0;
        kCoul = ivec4(0x1a181a, 0xe01c2c, 0x000000, 0x000000);
        kManche = ivec4(-1, 0x000000, 0x000000, 0x1a181a);
        kNombre = vec4(0.0, 0.0, 0.0, 0.0);
        break;
    }
}
#endif
#if PALIERS == 124
void skinPalier() {
    switch (CamoId) {
    case 130:   // karambit | Copper Patina (Raffiné) : kPatina
        kStyle = 6;
        kCoul = ivec4(0xc8743a, 0x3aa088, 0x000000, 0x000000);
        kManche = ivec4(-1, 0x000000, 0x000000, 0xc8743a);
        kNombre = vec4(0.0, 0.0, 0.0, 0.0);
        break;
    case 136:   // butterfly | Blue Carbon (Raffiné) : kCarbon
        kStyle = 8;
        kCoul = ivec4(0x99b8ff, 0x000000, 0x000000, 0x000000);
        kManche = ivec4(-1, 0x000000, 0x000000, 0x1a2a4a);
        kNombre = vec4(0.0, 0.0, 0.0, 0.0);
        break;
    case 177:   // sea_gleam | Gold Hardened (Prestige) : kCaseHard
        kStyle = 3;
        kCoul = ivec4(0xc89a30, 0xf0d070, 0x8a4a20, 0x3a6ab8);
        kManche = ivec4(0x1a1006, 0x5a3a12, 0xf0d070, 0xc89a30);
        kNombre = vec4(0.0, 0.0, 0.0, 0.0);
        break;
    case 330:   // creed | Imperial Marble (Prestige) : kMarble
        kStyle = 5;
        kCoul = ivec4(0x8a0a1a, 0xf0d080, 0x2a0a0a, 0x0a0204);
        kManche = ivec4(0x180104, 0x4b050e, 0xf0d080, 0x8a0a1a);
        kNombre = vec4(0.0, 0.0, 0.0, 0.0);
        break;
    case 338:   // desmoulins_edge | Molten Gold (Ultime) : kMolten
        kStyle = 2;
        kCoul = ivec4(0xe0b040, 0xff8020, 0x000000, 0x000000);
        kManche = ivec4(-1, 0x000000, 0x000000, 0xe0b040);
        kNombre = vec4(0.0, 0.0, 0.0, 0.0);
        break;
    case 351:   // executor | Neon Circuit (Prestige) : kCircuit
        kStyle = 1;
        kCoul = ivec4(0x0c0a14, 0x6a2aa0, 0xff40e0, 0x000000);
        kManche = ivec4(0x020103, 0x06050b, 0xff40e0, 0x0c0a14);
        kNombre = vec4(0.0, 0.0, 0.0, 0.0);
        break;
    case 365:   // sea_gleam | Tidal Marble (Prestige) : kMarble
        kStyle = 5;
        kCoul = ivec4(0x0a4a8a, 0xf0f4f8, 0x30b0c0, 0x02101c);
        kManche = ivec4(0x010d18, 0x05284b, 0x30b0c0, 0x0a4a8a);
        kNombre = vec4(0.0, 0.0, 0.0, 0.0);
        break;
    case 379:   // baseball_bat | Molten Steel (Ultime) : kMolten
        kStyle = 2;
        kCoul = ivec4(0xc8ccd4, 0x80c0ff, 0x000000, 0x000000);
        kManche = ivec4(0x242426, 0x6e7074, 0x80c0ff, 0xc8ccd4);
        kNombre = vec4(0.0, 0.0, 0.0, 0.0);
        break;
    case 403:   // ct_knife | Blue Circuit (Prestige) : kCircuit
        kStyle = 1;
        kCoul = ivec4(0x080e1a, 0x2a5a9a, 0x40c0ff, 0x000000);
        kManche = ivec4(0x010204, 0x04070e, 0x40c0ff, 0x080e1a);
        kNombre = vec4(0.0, 0.0, 0.0, 0.0);
        break;
    case 404:   // ct_knife | Glacier Marble (Prestige) : kMarble
        kStyle = 5;
        kCoul = ivec4(0x2a6ad8, 0xf0f6ff, 0x8ac8f0, 0x04102a);
        kManche = ivec4(0x071326, 0x173a76, 0x2a6ad8, 0x2a6ad8);
        kNombre = vec4(0.0, 0.0, 0.0, 0.0);
        break;
    case 406:   // ct_knife | Molten Silver (Ultime) : kMolten
        kStyle = 2;
        kCoul = ivec4(0xd8dee8, 0x80c0ff, 0x000000, 0x000000);
        kManche = ivec4(0x262729, 0x767a7f, 0x80c0ff, 0xd8dee8);
        kNombre = vec4(0.0, 0.0, 0.0, 0.0);
        break;
    case 417:   // t_knife | Inferno Circuit (Prestige) : kCircuit
        kStyle = 1;
        kCoul = ivec4(0x140806, 0x8a2a10, 0xff6020, 0x000000);
        kManche = ivec4(0x030101, 0x0b0403, 0xff6020, 0x140806);
        kNombre = vec4(0.0, 0.0, 0.0, 0.0);
        break;
    case 425:   // cs2_skeleton | Volt (Prestige) : kElectric
        kStyle = 0;
        kCoul = ivec4(0x0c0e14, 0x40c8ff, 0x000000, 0x000000);
        kManche = ivec4(-1, 0x000000, 0x000000, 0x0c0e14);
        kNombre = vec4(0.0, 0.0, 0.0, 0.0);
        break;
    case 430:   // cs2_push | Rust Veil (Classique) : kRustCoat
        kStyle = 7;
        kCoul = ivec4(0x6a6e74, 0xa8501c, 0x000000, 0x000000);
        kManche = ivec4(-1, 0x000000, 0x000000, 0x6a6e74);
        kNombre = vec4(0.0, 0.0, 0.0, 0.0);
        break;
    case 431:   // cs2_stiletto | Nero Marble (Prestige) : kMarble
        kStyle = 5;
        kCoul = ivec4(0x0e0e10, 0x2a2a2e, 0xe8e4dc, 0xd8b050);
        kManche = ivec4(-1, 0x000000, 0x000000, 0x0e0e10);
        kNombre = vec4(0.0, 0.0, 0.0, 0.0);
        break;
    case 436:   // cs2_skeleton | Case Hardened (Ultime) : kCaseHardCS
        kStyle = 4;
        kCoul = ivec4(0x2a5ad8, 0xd8a840, 0xa8b0b8, 0x000000);
        kManche = ivec4(-1, 0x000000, 0x000000, 0x2a5ad8);
        kNombre = vec4(0.0, 0.0, 0.0, 0.0);
        break;
    }
}
#endif
// </skins_couteaux>
#endif

void main() {
    // même calcul qu'avant pour la position à l'écran (profondeur identique : décors et stickers posés dessus)
    gl_Position = ProjMat * ModelViewMat * vec4(Position, 1.0);
    viewPos = (ModelViewMat * vec4(Position, 1.0)).xyz;

    vec4 couleur = Color;
    repos = vec3(0.0);
    partie = 0.0;
    if (CamoRepos == 1) {
        // 64 bits de la couleur et de UV1 : x, y, z sur 16 bits (-1 à 1), partie sur 8 bits ; l'arme est blanche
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
    // rendu en quads (CamoRenderType : VertexFormat.Mode.QUADS) : 4 sommets à la suite par face, dans l'ordre du tour
    int coin = gl_VertexID & 3;
    quadUV = vec2(coin == 1 || coin == 2 ? 0.5 : -0.5, coin >= 2 ? 0.5 : -0.5);
#ifdef PALIERS
    kStyle = 0;
    kCoul = ivec4(0x808080);
    kManche = ivec4(-1, 0, 0, 0x202020);
    kNombre = vec4(0.0);
    skinPalier();
    kNombre.w = fract(float(CamoId) * 0.3819) * 40.0;
#endif
}
