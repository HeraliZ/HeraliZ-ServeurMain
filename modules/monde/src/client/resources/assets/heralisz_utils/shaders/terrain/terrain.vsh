#version 330 core
// Terrain HeraliZ : prend la place du programme du terrain d'Embeddium 0.3.31 (fr.heralisz.utils.ambiance.Terrain). Tout est calculé par sommet, brume
// comprise. Interrupteur : /lumiere, heraliz_affichage-server.toml.

// sommets d'Embeddium : 20 octets (position, morceau et matière, couleur, image, lumière), ou le format large de Minecraft
#ifdef USE_VERTEX_COMPRESSION
in uvec4 a_PosId;
in vec4 a_Color;
in vec2 a_TexCoord;
in ivec2 a_LightCoord;
#else
in vec3 a_PosId;
in vec4 a_Color;
in vec2 a_TexCoord;
in uint a_LightCoord;
#endif

uniform mat4 u_ProjectionMatrix;
uniform mat4 u_ModelViewMatrix;
uniform vec3 u_RegionOffset;
uniform sampler2D u_LightTex;
uniform int u_FogShape;
uniform float u_FogStart;
uniform float u_FogEnd;
uniform vec4 u_FogColor;

// facteur de lumière des 32 sortes de faces selon l'heure (TableFaces) ; 1 partout : l'image d'avant
uniform vec4 u_Faces[32];
#ifndef PASSE_PLEINE
// place de la caméra dans une boucle de 256 blocs
uniform vec3 u_Camera;
#endif
#ifdef USE_FRAGMENT_DISCARD
// vent : poussée est-ouest et nord-sud, puis où en sont les deux vagues (0 à 1)
uniform vec4 u_Vent;
#endif

out vec4 v_Lumiere;    // ce qui multiplie l'image du bloc, et part de la brume
out vec2 v_TexCoord;
#ifdef USE_FRAGMENT_DISCARD
out vec2 v_Matiere;    // finesse de l'image (0 ou -4), opacité sous laquelle un point n'est pas dessiné
const float COUPURE[4] = float[4](0.0, 0.1, 0.5, 1.0);
#endif
#ifdef PASSE_TRANSPARENTE
uniform float u_Eau;   // 0 : eau d'avant ; 1 : eau vivante
out float v_Opacite;
out vec3 v_Vue;        // du regard vers ce point
out vec4 v_Eau;        // dessus de l'eau : place (est-ouest, nord-sud), profondeur 0 à 1, bord 1 à 0 ; profondeur -1 : autre chose (vitre, côté)
// profondeur écrite par EauTerrain dans les trois derniers bits de la hauteur (moins de 4 mm) : 0 au bord, puis 1, 2, 3, 5, 8, 13, 14 blocs et plus
const float PROFONDEUR[8] = float[8](0.0, 0.10, 0.20, 0.32, 0.48, 0.66, 0.85, 1.0);
#endif

void main() {
#ifdef USE_VERTEX_COMPRESSION
    vec3 p = vec3(a_PosId.xyz) * VERT_POS_SCALE + VERT_POS_OFFSET;
    v_TexCoord = a_TexCoord * VERT_TEX_SCALE;
    ivec2 clair = a_LightCoord;
    uint morceau = (a_PosId.w >> 8u) & 0xFFu, matiere = a_PosId.w & 0xFFu;
#else
    vec3 p = a_PosId;
    v_TexCoord = a_TexCoord;
    uint morceau = (a_LightCoord >> 8u) & 0xFFu, matiere = a_LightCoord & 0xFFu;
    ivec2 clair = ivec2((uvec2(a_LightCoord >> 16u) >> uvec2(0u, 8u)) & uvec2(0xFFu));
#endif
    p += u_RegionOffset + vec3((uvec3(morceau) >> uvec3(5u, 0u, 2u)) & uvec3(7u, 3u, 7u)) * 16.0;

#ifdef USE_FRAGMENT_DISCARD
    // feuillages et herbes : la souplesse du sommet est rangée dans son opacité (1 : ne bouge pas), qui ne sert pas dans cette passe
    vec3 lieu = p + u_Camera;
    vec2 vague = abs(fract(vec2(dot(lieu.xz, vec2(30.0, 17.0) / 256.0), dot(lieu, vec3(-52.0, 41.0, 84.0) / 256.0)) + u_Vent.zw) * 2.0 - 1.0);
    vague *= vague * (3.0 - 2.0 * vague);                                            // presque un sinus, pour bien moins cher
    p.xz += u_Vent.xy * ((1.0 - a_Color.a) * (vague.x * 2.0 + vague.y * 1.2 - 1.1));
#endif
    gl_Position = u_ProjectionMatrix * (u_ModelViewMatrix * vec4(p, 1.0));

    // lumière d'avant (carte de lumière x couleur du sommet), puis le côté face au soleil : seulement là où le ciel arrive (tout à partir du niveau 14, rien à 12).
    // Pareil à 14 et à 15 : sinon une bande restée à 15 le long d'un mur sous corniche ressortirait plus qu'avant
    vec3 c = a_Color.rgb * texture(u_LightTex, clamp(vec2(clair) / 256.0, vec2(0.5 / 16.0), vec2(15.5 / 16.0))).rgb;
#ifdef PASSE_TRANSPARENTE
    v_Vue = p;
    v_Eau = vec4(0.0, 0.0, -1.0, 0.0);
#ifdef USE_VERTEX_COMPRESSION
    if (matiere >= 128u && u_Eau > 0.0) {
        uint n = a_PosId.y & 7u;
        v_Eau = vec4(p.xz + u_Camera.xz, PROFONDEUR[n], n == 0u ? 1.0 : 0.0);
        c = texture(u_LightTex, clamp(vec2(clair) / 256.0, vec2(0.5 / 16.0), vec2(15.5 / 16.0))).rgb;      // sans la teinte bleue du biome
    }
#endif
#else
    c += c * (u_Faces[matiere >> 3u].rgb - 1.0) * clamp(float(clair.y) * (1.0 / 32.0) - 6.0, 0.0, 1.0);
#endif

    // brume : même début, même fin et même courbe qu'avant, mais calculée ici
#ifdef USE_FOG
    float loin = u_FogShape == 1 ? max(length(p.xz), abs(p.y)) : length(p);
    v_Lumiere = vec4(c, smoothstep(u_FogStart, u_FogEnd, loin) * u_FogColor.a);
#else
    v_Lumiere = vec4(c, 0.0);
#endif

#ifdef USE_FRAGMENT_DISCARD
    v_Matiere = vec2((matiere & 1u) != 0u ? 0.0 : -4.0, COUPURE[(matiere >> 1u) & 3u]);
#endif
#ifdef PASSE_TRANSPARENTE
    v_Opacite = a_Color.a;
#endif
}
