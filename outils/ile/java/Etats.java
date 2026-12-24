import net.minecraft.SharedConstants;
import net.minecraft.core.BlockPos;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.server.Bootstrap;
import net.minecraft.world.level.EmptyBlockGetter;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.properties.Property;
import java.io.PrintStream;
import java.util.*;

/** Tous les blocs de Minecraft : propriétés, valeur d'origine, lumière, plein ou pas. */
public class Etats {
    @SuppressWarnings({"unchecked", "rawtypes"})
    public static void main(String[] a) throws Exception {
        PrintStream out = new PrintStream(a[0], "UTF-8");
        SharedConstants.tryDetectVersion();
        try { Bootstrap.bootStrap(); } catch (Throwable t) { System.err.println("bootstrap : " + t); }
        int n = 0;
        out.println("{");
        for (Block b : BuiltInRegistries.BLOCK) {
            BlockState d = b.defaultBlockState();
            StringBuilder s = new StringBuilder();
            if (n++ > 0) s.append(",\n");
            s.append("\"").append(BuiltInRegistries.BLOCK.getKey(b)).append("\":{\"p\":{");
            int k = 0;
            for (Property p : d.getProperties()) {
                if (k++ > 0) s.append(",");
                s.append("\"").append(p.getName()).append("\":[");
                List<String> v = new ArrayList<>();
                v.add(p.getName((Comparable) d.getValue(p)));
                for (Object o : p.getPossibleValues()) { String t = p.getName((Comparable) o); if (!v.contains(t)) v.add(t); }
                for (int i = 0; i < v.size(); i++) s.append(i > 0 ? "," : "").append("\"").append(v.get(i)).append("\"");
                s.append("]");
            }
            boolean plein = false, cache = false, coll = false; int opa = -1;
            try { plein = d.isCollisionShapeFullBlock(EmptyBlockGetter.INSTANCE, BlockPos.ZERO); } catch (Throwable t) { }
            try { cache = d.isSolidRender(EmptyBlockGetter.INSTANCE, BlockPos.ZERO); } catch (Throwable t) { }
            try { coll = !d.getCollisionShape(EmptyBlockGetter.INSTANCE, BlockPos.ZERO).isEmpty(); } catch (Throwable t) { }
            try { opa = d.getLightBlock(EmptyBlockGetter.INSTANCE, BlockPos.ZERO); } catch (Throwable t) { }
            s.append("},\"lum\":").append(d.getLightEmission()).append(",\"plein\":").append(plein).append(",\"opaque\":").append(cache)
             .append(",\"dur\":").append(coll).append(",\"opacite\":").append(opa).append(",\"be\":").append(d.hasBlockEntity()).append("}");
            out.print(s);
        }
        out.println("\n}");
        out.close();
        System.err.println(n + " blocs");
        System.exit(0);
    }
}
