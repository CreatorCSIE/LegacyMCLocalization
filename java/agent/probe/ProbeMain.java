package probe.main;

import java.io.ByteArrayOutputStream;
import java.io.InputStream;
import java.lang.reflect.Field;
import javax.imageio.ImageIO;

/**
 * Phase 0 案卷⑥ H4 无头探针 main（JDK8，零 LWJGL/零 GL/零 Applet）。
 * 游戏 jar 放 -cp（=system/app ClassLoader，桌面直跑同型），逐条用案卷⑥ A 段
 * 钉出的同款 API 组合查询注入资源与既有资源，输出 RESULT 矩阵行。
 *
 * 用法：java ProbeMain <label> <anchorClass> <frClass> <packagedClass> <existingResPath>
 *   anchorClass  = A 段字节码里 ldc 的真实锚类（b1.7.3=ji、1.1=yz、c030=com.mojang.minecraft.b.a）
 *   frClass      = 该代 FontRenderer 实名
 *   packagedClass= 带包名的游戏类（相对路径变体测试用，如 net.minecraft.client.Minecraft）
 *   existingResPath = jar 内既有字体资源（sanity 对照，如 /font/default.png）
 */
public final class ProbeMain {

    /** 注入件：模拟 1.1 b(int) 按需绑页 String.format("/font/glyph_%02X.png", 0xDD)。
     *  选 DD 而非 4E：1.1 官方 jar 已含 4E（CJK 页，实测 4894B），DD 属官方缺失页带 D8-F8，
     *  才是真正的"新增 unicode 页"场景。 */
    static final String INJ_PAGE = "/font/glyph_DD.png";
    /** 注入件：模拟 agent 派生词典文件。 */
    static final String INJ_DICT = "/l10n/probe-dict.txt";

    static String label;

    public static void main(String[] argv) {
        if (argv.length < 5) {
            System.out.println("USAGE|ProbeMain <label> <anchor> <fr> <packaged> <existingRes>");
            System.exit(2);
        }
        label = argv[0];
        Class<?> anchor = load(argv[1]);
        Class<?> fr = load(argv[2]);
        Class<?> packaged = load(argv[3]);
        String existing = argv[4];

        // --- sanity：既有资源必须 HIT，否则本 run 的 API 基线不成立 ---
        stream("S1-anchor-existing", "Class.getResourceAsStream(abs)", anchor, existing);
        stream("S2-fr-existing", "Class.getResourceAsStream(abs)", fr, existing);

        // --- 核心：A 段钉出的真实调用形状（锚类 + 绝对路径）查注入页/词典 ---
        stream("K1-anchor-inj-page", "Class.getResourceAsStream(abs)", anchor, INJ_PAGE);
        stream("K2-fr-inj-page", "Class.getResourceAsStream(abs)", fr, INJ_PAGE);
        stream("K3-anchor-inj-dict", "Class.getResourceAsStream(abs)", anchor, INJ_DICT);
        String formatted = String.format("/font/glyph_%02X.png", Integer.valueOf(0xDD));
        stream("K4-anchor-format-page", "Class.getResourceAsStream(String.format)", anchor, formatted);

        // --- API 变体矩阵 ---
        url("V1-anchor-url", "Class.getResource(abs)!=null", anchor, INJ_PAGE);
        sysStream("V2-syscl-noslash", "ClassLoader.getSystemResourceAsStream(rel)", "font/glyph_DD.png");
        sysStream("V3-syscl-slash", "ClassLoader.getSystemResourceAsStream(/abs)", "/font/glyph_DD.png");
        sysUrl("V4-syscl-url", "getSystemClassLoader().getResource(rel)!=null", "font/glyph_DD.png");
        stream("V5-packaged-rel", "Class.getResourceAsStream(relative)", packaged, "font/glyph_DD.png");
        stream("V6-packaged-abs", "Class.getResourceAsStream(abs)", packaged, INJ_PAGE);

        // --- 端到端：注入流能否被 ImageIO 解码（游戏 ctor 同款消费） ---
        decode(anchor, INJ_PAGE);

        // --- 类互见性：游戏侧(system CL)能否 Class.forName 注入 jar 里的类 ---
        cls("C1-injected-class", "probe.injected.InjectedDict");
        cls("C2-agent-class", "probe.agent.ProbeAgent");
    }

    static Class<?> load(String name) {
        try {
            Class<?> c = Class.forName(name, false, ClassLoader.getSystemClassLoader());
            out("LOAD-" + name, "Class.forName(false,sysCL)", name, "OK cl=" + c.getClassLoader());
            return c;
        } catch (Throwable t) {
            out("LOAD-" + name, "Class.forName(false,sysCL)", name, "ERROR:" + t);
            return null;
        }
    }

    static void stream(String id, String api, Class<?> owner, String path) {
        if (owner == null) {
            out(id, api, path, "SKIP(owner-load-failed)");
            return;
        }
        try {
            InputStream in = owner.getResourceAsStream(path);
            if (in == null) {
                out(id, api, path, "MISS");
            } else {
                int n = drain(in);
                out(id, api, path, "HIT bytes=" + n);
            }
        } catch (Throwable t) {
            out(id, api, path, "ERROR:" + t);
        }
    }

    static void url(String id, String api, Class<?> owner, String path) {
        if (owner == null) {
            out(id, api, path, "SKIP(owner-load-failed)");
            return;
        }
        try {
            out(id, api, path, owner.getResource(path) != null ? "HIT" : "MISS");
        } catch (Throwable t) {
            out(id, api, path, "ERROR:" + t);
        }
    }

    static void sysStream(String id, String api, String path) {
        try {
            InputStream in = ClassLoader.getSystemResourceAsStream(path);
            out(id, api, path, in == null ? "MISS" : ("HIT bytes=" + drain(in)));
        } catch (Throwable t) {
            out(id, api, path, "ERROR:" + t);
        }
    }

    static void sysUrl(String id, String api, String path) {
        try {
            out(id, api, path, ClassLoader.getSystemClassLoader().getResource(path) != null ? "HIT" : "MISS");
        } catch (Throwable t) {
            out(id, api, path, "ERROR:" + t);
        }
    }

    static void decode(Class<?> anchor, String path) {
        if (anchor == null) {
            out("D1-imageio", "ImageIO.read(getResourceAsStream)", path, "SKIP");
            return;
        }
        try {
            InputStream in = anchor.getResourceAsStream(path);
            if (in == null) {
                out("D1-imageio", "ImageIO.read(getResourceAsStream)", path, "MISS(no-stream)");
                return;
            }
            java.awt.image.BufferedImage img = ImageIO.read(in);
            out("D1-imageio", "ImageIO.read(getResourceAsStream)", path,
                    img == null ? "NULL-DECODE" : ("OK " + img.getWidth() + "x" + img.getHeight()));
        } catch (Throwable t) {
            out("D1-imageio", "ImageIO.read(getResourceAsStream)", path, "ERROR:" + t);
        }
    }

    static void cls(String id, String name) {
        try {
            Class<?> c = Class.forName(name, true, ClassLoader.getSystemClassLoader());
            String extra = "";
            try {
                Field f = c.getField("MARKER");
                extra = " MARKER=" + f.get(null);
            } catch (NoSuchFieldException ignore) {
                // ProbeAgent 无 MARKER
            }
            out(id, "Class.forName(true,sysCL)", name, "HIT cl=" + c.getClassLoader() + extra);
        } catch (Throwable t) {
            out(id, "Class.forName(true,sysCL)", name, "MISS:" + t.getClass().getSimpleName());
        }
    }

    static int drain(InputStream in) throws Exception {
        ByteArrayOutputStream bos = new ByteArrayOutputStream();
        byte[] buf = new byte[4096];
        int r;
        int total = 0;
        while ((r = in.read(buf)) > 0) {
            bos.write(buf, 0, r);
            total += r;
        }
        in.close();
        return total;
    }

    static void out(String id, String api, String path, String status) {
        System.out.println("RESULT|" + label + "|" + id + "|" + api + "|" + path + "|" + status);
    }

    private ProbeMain() {
    }
}
