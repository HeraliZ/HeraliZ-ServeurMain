#version 330 core
// Terrain HeraliZ, par point de l'écran : l'image du bloc, sa lumière, une courbe de couleur douce, la brume. Voir terrain.vsh.

in vec4 v_Lumiere;
in vec2 v_TexCoord;
#ifdef USE_FRAGMENT_DISCARD
in vec2 v_Matiere;
#endif
#ifdef PASSE_TRANSPARENTE
in float v_Opacite;
#endif

uniform sampler2D u_BlockTex;
uniform vec4 u_FogColor;
// courbe de couleur, la même que celle des entités (ProgrammesEntites) : contraste, saturation ; 0 : l'image d'avant (la nuit)
uniform vec2 u_Courbe;

out vec4 fragColor;

void main() {
#ifdef USE_FRAGMENT_DISCARD
    vec4 c = texture(u_BlockTex, v_TexCoord, v_Matiere.x);
    if (c.a < v_Matiere.y) {
        discard;
    }
#else
    vec4 c = texture(u_BlockTex, v_TexCoord);
#endif
#ifdef PASSE_TRANSPARENTE
    c.a *= v_Opacite;
#endif
    c.rgb *= v_Lumiere.rgb;
    float clarte = dot(c.rgb, vec3(0.2126, 0.7152, 0.0722));                          // la courbe : les clairs montent, les noirs restent, jamais plus sombre
    c.rgb = c.rgb * (1.0 + u_Courbe.y + u_Courbe.x * clarte * (1.0 - clarte)) - u_Courbe.y * clarte;
    fragColor = vec4(mix(c.rgb, u_FogColor.rgb, v_Lumiere.a), c.a);
}
