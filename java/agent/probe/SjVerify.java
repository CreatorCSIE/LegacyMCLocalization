package probe.shadow;

import java.lang.reflect.Field;
import java.lang.reflect.Method;

/** M2b 无头预验证：boot/a 遮蔽后 sj 是否为 QCL 版（特征字段 glyphWidth）且方法面可链接。 */
public class SjVerify {
    public static void main(String[] args) throws Exception {
        Class<?> sj = Class.forName("sj", false, ClassLoader.getSystemClassLoader());
        System.out.println("SJ|loader=" + sj.getClassLoader());
        boolean qcl = false;
        for (Field f : sj.getDeclaredFields()) {
            if ("glyphWidth".equals(f.getName()) || "cjkPageTex".equals(f.getName())) qcl = true;
        }
        System.out.println("SJ|QCL-version=" + qcl + "|fields=" + sj.getDeclaredFields().length);
        for (Method m : sj.getDeclaredMethods()) {
            String n = m.getName();
            if (n.startsWith("getCjk")) System.out.println("SJ|method=" + m);
        }
        // 资源面复核（ji 锚定=游戏类，boot/a 父委托）
        Class<?> ji = Class.forName("ji", false, ClassLoader.getSystemClassLoader());
        System.out.println("RES|glyph_sizes=" + (ji.getResourceAsStream("/font/glyph_sizes.bin") != null)
                + "|glyph_4E=" + (ji.getResourceAsStream("/font/glyph_4E.png") != null)
                + "|font.txt.len=" + (ji.getResourceAsStream("/font.txt") != null));
    }
}
