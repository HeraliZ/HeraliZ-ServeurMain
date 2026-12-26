S='TRAVAIL/armures/code/'; J='/b/modules/equipement/src/client/java/fr/heraliz/armory/client/'
def ed(k,f,l):
    p=S+k+J+f; s=open(p,newline='').read()
    for a,b in l:
        assert s.count(a)==1,(f,s.count(a),a[:70]); s=s.replace(a,b,1)
    open(p,'w',newline='').write(s)
ed('2','NvgClient.java',[('''        @SubscribeEvent
        public static void overlays(RegisterGuiOverlaysEvent event) {''','''        @SubscribeEvent
        public static void shaders(net.minecraftforge.client.event.RegisterShadersEvent event) {
            VueNocturne.programmes(event);
        }

        @SubscribeEvent
        public static void overlays(RegisterGuiOverlaysEvent event) {'''),
('''            hums(mc);
        }''','''            hums(mc);
            VueNocturne.tick(mc);
        }'''),
('''    /** Filtre a deux tubes, vert phosphore, quand les lunettes sont baissees (vue a la premiere personne). */''','''    /** Vue a travers les lunettes (premiere personne) : VueNocturne, une image par casque ; a defaut l'ancien filtre vert. */'''),
('''        float p = progress(mc.player, head);
        if (p < 0.9F) return;''','''        float p = progress(mc.player, head);
        if (head.getItem() instanceof PieceItem piece && VueNocturne.INSTANCE.dessiner(graphics, piece.def().set(), p, width, height)) return;
        if (p < 0.9F) return;'''),
('import fr.heraliz.armory.network.ArmoryNetwork;','import fr.heraliz.armory.item.PieceItem;\nimport fr.heraliz.armory.network.ArmoryNetwork;')])
ed('2','ClientSetup.java',[('''        event.registerReloadListener(ArmorModels.INSTANCE);''','''        event.registerReloadListener(ArmorModels.INSTANCE);
        event.registerReloadListener(VueNocturne.INSTANCE);''')])
ed('2','PartieClient.java',[('''        busMod.addListener(PartieClient::hideOldArmorTab);''','''        busMod.addListener(PartieClient::hideOldArmorTab);
        // reglages du joueur (24/12) : interrupteur de la vue nocturne par casque, heraliz_armory-client.toml
        net.minecraftforge.fml.ModLoadingContext.get().registerConfig(net.minecraftforge.fml.config.ModConfig.Type.CLIENT,
                ConfigArmurerieClient.SPEC, "heraliz_armory-client.toml");'''),
('''        GearCurioItem.DISTANCE_CAMERA = Lod::distSqr;
''','''        GearCurioItem.DISTANCE_CAMERA = Lod::distSqr;
        // vision nocturne : les tirs eblouissent un peu les lunettes
        if (net.minecraftforge.fml.ModList.get().isLoaded("tacz")) TirsNocturnes.brancher();
''')])
ed('1','ArmorModels.java',[('''     * Surfaces libres de la piece ("faces" : partie -> quadrilateres {v: 12 coordonnees, uv: [u, v, w, h] en unites de
     * texture, n: 12 normales (surface lisse, facultatif), detail, group, glow}) en tableaux de sommets pour MeshArmorModel.''','''     * Surfaces libres de la piece ("faces" : partie -> quadrilateres {v: 12 coordonnees, uv: [u, v, w, h] en unites de
     * texture, ou les 8 valeurs des quatre coins (24/12 : membres gauches, image du membre droit retournee), n: 12 normales
     * (surface lisse, facultatif), detail, group, glow}) en tableaux de sommets pour MeshArmorModel. Bras fins (24/12) : la
     * moitie exterieure du bras est rentree d'un pixel, comme la peau.'''),
('private static Map<String, float[]> readFaces(JsonObject json, boolean lod, int tw, int th) {','private static Map<String, float[]> readFaces(JsonObject json, boolean slim, boolean lod, int tw, int th) {'),
('''                float u0 = uv.get(0).getAsFloat() / tw, v0 = uv.get(1).getAsFloat() / th;
                float u1 = (uv.get(0).getAsFloat() + uv.get(2).getAsFloat()) / tw, v1 = (uv.get(1).getAsFloat() + uv.get(3).getAsFloat()) / th;
                float[][] st = {{u0, v0}, {u1, v0}, {u1, v1}, {u0, v1}};''','''                float[][] st;
                if (uv.size() == 8) {
                    st = new float[4][2];
                    for (int k = 0; k < 4; k++) {
                        st[k][0] = uv.get(2 * k).getAsFloat() / tw;
                        st[k][1] = uv.get(2 * k + 1).getAsFloat() / th;
                    }
                } else {
                    float u0 = uv.get(0).getAsFloat() / tw, v0 = uv.get(1).getAsFloat() / th;
                    float u1 = (uv.get(0).getAsFloat() + uv.get(2).getAsFloat()) / tw, v1 = (uv.get(1).getAsFloat() + uv.get(3).getAsFloat()) / th;
                    st = new float[][]{{u0, v0}, {u1, v0}, {u1, v1}, {u0, v1}};
                }
                // bras fins : x va de -3..1 a -2..1 (droit), de -1..3 a -1..2 (gauche)
                float bras = !slim ? 0.0F : "right_arm".equals(part) ? 1.0F : "left_arm".equals(part) ? -1.0F : 0.0F;'''),
('''                    q[o] = v.get(3 * k).getAsFloat() - px;''','''                    float x = v.get(3 * k).getAsFloat();
                    if (bras != 0.0F) x += bras * Math.max(0.0F, Math.min(1.0F, (1.0F - bras * x) / 4.0F));
                    q[o] = x - px;'''),
('new MeshArmorModel(baked, readFaces(json, lod, tw, th), bounds, base)','new MeshArmorModel(baked, readFaces(json, slim, lod, tw, th), bounds, base)')])
