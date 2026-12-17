package com.legacymc.l10n;

import java.io.File;
import java.lang.reflect.Method;

import org.objectweb.asm.ClassWriter;
import org.objectweb.asm.MethodVisitor;
import org.objectweb.asm.Opcodes;

/**
 * SmokeQCL（案卷㉝ T2+T6）：QclFix 双条件锚 + 桩语义 + 负例 no-op；
 * 合成 launchwrapper-1.5 形 VTI（只有 (File)V）→ transform 应补 ()V 桩；
 * defineClass 实调用：桩须转调 (File)V（flag 置位）。负例：原生 ()V 在场
 * （1.12 形）→ null；(File)V 缺席 → null（非漂移形不织）。
 * case5（T6，案③合成复现）：子优先 loader 复制 L10n 包（模拟 agent jar 泄漏进
 * LW URLs）→ 首次 FR 命中 bindLoader 须把词典/flusher/Verified 武装腿绑到游戏侧
 * 副本、系统侧 logSuppressed 降级、premain 历史+后续诊断行全落 log= 文件。
 * case6（T8，案卷㉞ 发现C）：整包复制形 loader + 真 b1.7.3 sj 字形腿织入——
 * FR_INFO 镜像须落游戏侧副本（消 "no FrInfo" fatal 链）+ GlyphEngine.enabled/
 * agentJar 交接 + 游戏侧流面 T8|mirror 行在场。
 */
public final class SmokeQCL {

    public static void main(String[] a) throws Exception {
        int fails = 0;

        // case1: 1.5 漂移形 → 织桩
        byte[] vti15 = synthVti(false);
        byte[] out = new QclFix().transform(SmokeQCL.class.getClassLoader(),
                "net/minecraft/launchwrapper/injector/VanillaTweakInjector", null, null, vti15);
        if (out == null) { System.out.println("FAIL|case1 no-op on drift shape"); fails++; }
        else {
            ChildLoader cl = new ChildLoader();
            Class<?> tw = cl.define("net.minecraft.launchwrapper.VanillaTweaker", synthTweaker());
            tw.getField("gameDir").set(null, new File("."));
            Class<?> vti = cl.define("net.minecraft.launchwrapper.injector.VanillaTweakInjector", out);
            Method m = vti.getMethod("loadIconsOnFrames");
            m.invoke(null);  // 桩 → (File)V → qclfileleg=1
            if (!"1".equals(System.getProperty("qclfileleg"))) {
                System.out.println("FAIL|case1 stub did not delegate"); fails++;
            }
            vti.getMethod("loadIconsOnFrames", File.class);  // 原方法保真
            System.out.println("ok|case1 stub-weave+delegate");
        }

        // case2: 1.12 原生 ()V 在场 → 锚①否 → null
        byte[] vti112 = synthVti(true);
        byte[] o2 = new QclFix().transform(SmokeQCL.class.getClassLoader(),
                "net/minecraft/launchwrapper/injector/VanillaTweakInjector", null, null, vti112);
        if (o2 != null) { System.out.println("FAIL|case2 wove on native 1.12"); fails++; }
        else System.out.println("ok|case2 native no-op");

        // case3: (File)V 缺席（非 1.5 形）→ 锚②否 → null
        ClassWriter cw = new ClassWriter(ClassWriter.COMPUTE_MAXS);
        cw.visit(Opcodes.V1_6, Opcodes.ACC_PUBLIC, "net/minecraft/launchwrapper/injector/VanillaTweakInjector",
                null, "java/lang/Object", null);
        cw.visitEnd();
        byte[] o3 = new QclFix().transform(SmokeQCL.class.getClassLoader(),
                "net/minecraft/launchwrapper/injector/VanillaTweakInjector", null, null, cw.toByteArray());
        if (o3 != null) { System.out.println("FAIL|case3 wove without (File)V"); fails++; }
        else System.out.println("ok|case3 non-drift no-op");

        // case4: 非 VTI 类名 → null
        byte[] o4 = new QclFix().transform(SmokeQCL.class.getClassLoader(),
                "net/minecraft/launchwrapper/SomeOther", null, null, vti15);
        if (o4 != null) { System.out.println("FAIL|case4 wove non-VTI name"); fails++; }
        else System.out.println("ok|case4 name-filter");

        // case5: T6 双副本绑定（案卷㉝案③）——子优先复制 L10n，首命中 FR 交棒
        {
            boolean c5 = true;
            File tlog = File.createTempFile("l10n-t6-", ".tsv");
            java.util.Map<String, String> cfg = new java.util.HashMap<String, String>();
            cfg.put("lang", "zh_CN"); cfg.put("mode", "zh"); cfg.put("log", tlog.getAbsolutePath());
            L10n.stashConfig(cfg);
            L10n.banner("T6|marker"); // premain 历史：bind 时须先进游戏侧流
            LwLoader lw = new LwLoader(SmokeQCL.class.getClassLoader());
            byte[] fr = synthFr();
            byte[] out5 = new FrTransformer().transform(lw, "sj", null, null, fr);
            if (out5 == null) { System.out.println("FAIL|case5 no weave"); c5 = false; }
            Class<?> game = Class.forName("com.legacymc.l10n.L10n", false, lw);
            if (game == L10n.class) { System.out.println("FAIL|case5 loader resolved same copy"); c5 = false; }
            // 游戏侧词典活（钩目标副本直调返译文）；系统侧保持空（隔离证明=案③症状不复现于本份）
            Method gh = game.getDeclaredMethod("hook", String.class);
            Object zh = gh.invoke(null, "Cancel");
            if (!"取消".equals(zh)) { System.out.println("FAIL|case5 game-copy hook=" + zh); c5 = false; }
            if (!"Cancel".equals(L10n.hook("Cancel"))) { System.out.println("FAIL|case5 system copy not isolated"); c5 = false; }
            if (!Boolean.TRUE.equals(getStatic(L10n.class, "logSuppressed"))) { System.out.println("FAIL|case5 system copy not suppressed"); c5 = false; }
            // 历史+COMPATIBLE+FR 记账+T6|bound 全进游戏侧 BANNER；本份绑定后不再增长。
            // Verified 判决链：武装腿经转发落在游戏侧（COMPATIBLE 在游戏侧流），
            // 上面游戏侧 hook 首调即转正（VERIFIED 行=武装确在游戏侧的铁证）。
            java.util.List<?> gb = (java.util.List<?>) getStatic(game, "BANNER");
            StringBuilder gj = new StringBuilder();
            for (Object o : gb) gj.append(o).append('\n');
            String gs = gj.toString();
            if (!gs.contains("L10N|T6|marker") || !gs.contains("COMPATIBLE|action=dict-only")
                    || !gs.contains("L10N|FR|sj") || !gs.contains("L10N|T6|bound|loader=")
                    || !gs.contains("QCL|VERIFIED")) {
                System.out.println("FAIL|case5 game BANNER missing forwarded lines:\n" + gs); c5 = false;
            }
            java.util.List<?> sb = (java.util.List<?>) getStatic(L10n.class, "BANNER");
            if (sb.size() != 1) { System.out.println("FAIL|case5 system BANNER grew post-bind: " + sb); c5 = false; }
            // 幂等：已织字节再过 → null（bound 已置，不重复绑定）
            if (new FrTransformer().transform(lw, "sj", null, null, out5) != null) { System.out.println("FAIL|case5 re-wove woven bytes"); c5 = false; }
            // 游戏侧 flusher 1.5s tick：文件面须有 BANNER|mode + 历史 marker + STAT
            Thread.sleep(1700);
            String txt = new String(java.nio.file.Files.readAllBytes(tlog.toPath()),
                    java.nio.charset.Charset.forName("UTF-8"));
            if (!txt.contains("L10N|BANNER|mode=zh") || !txt.contains("L10N|T6|marker")
                    || !txt.contains("L10N|STAT|calls=")) {
                System.out.println("FAIL|case5 log file incomplete:\n" + txt); c5 = false;
            }
            tlog.delete();
            if (c5) System.out.println("ok|case5 t6-loader-bind+dual-copy-isolation");
            else fails++;
        }

        // case6: T8 字形腿双副本交棒（案卷㉞ 发现C）——整包复制 + 真 b1.7.3 sj 字形腿织入：
        // FR_INFO 镜像须落游戏侧副本（消 "no FrInfo" fatal 链）+ GlyphEngine.enabled 交接。
        {
            boolean c6 = true;
            String srcjar = System.getProperty("smoke.srcjar");
            java.io.File jf6 = srcjar == null ? null : new java.io.File(srcjar);
            if (jf6 == null || !jf6.isFile()) {
                System.out.println("ok|case6 skipped (smoke.srcjar absent)");
            } else {
                // case5 已置 bound/mirrorTried——复位 T6/T8 静态面，令 bindLoader 对整包 loader 重跑
                resetDualCopy();
                GlyphEngine.setEnabled(true); // premain 资源门等价（烟雾走 CL 回退，无 agentJar）
                java.util.jar.JarFile jar = new java.util.jar.JarFile(jf6);
                java.util.jar.JarEntry je = jar.getJarEntry("sj.class");
                if (je == null) { System.out.println("FAIL|case6 sj.class absent in " + jf6); c6 = false; }
                byte[] sj = null;
                if (je != null) {
                    java.io.InputStream sin = jar.getInputStream(je);
                    java.io.ByteArrayOutputStream bo = new java.io.ByteArrayOutputStream();
                    byte[] tmp = new byte[8192];
                    int r;
                    while ((r = sin.read(tmp)) > 0) bo.write(tmp, 0, r);
                    sin.close();
                    sj = bo.toByteArray();
                }
                jar.close();
                File tlog6 = File.createTempFile("l10n-t8-", ".tsv");
                java.util.Map<String, String> cfg6 = new java.util.HashMap<String, String>();
                cfg6.put("lang", "zh_CN"); cfg6.put("mode", "zh"); cfg6.put("log", tlog6.getAbsolutePath());
                L10n.stashConfig(cfg6);
                LwLoader lw6 = new LwLoader(SmokeQCL.class.getClassLoader(), true);
                byte[] out6 = sj == null ? null : new FrTransformer().transform(lw6, "sj", null, null, sj);
                if (out6 == null) { System.out.println("FAIL|case6 no weave on real sj"); c6 = false; }
                Class<?> gft = Class.forName("com.legacymc.l10n.FrTransformer", false, lw6);
                if (gft == FrTransformer.class) { System.out.println("FAIL|case6 loader resolved same copy"); c6 = false; }
                @SuppressWarnings("unchecked")
                java.util.Map<String, Object> gmap =
                        (java.util.Map<String, Object>) getStatic(gft, "FR_INFO");
                Object gfi = gmap == null ? null : gmap.get("sj");
                Object sfi = FrTransformer.FR_INFO.get("sj");
                if (sfi == null) { System.out.println("FAIL|case6 system FR_INFO empty (glyph leg off?)"); c6 = false; }
                if (gfi == null) { System.out.println("FAIL|case6 FR_INFO not mirrored to game copy"); c6 = false; }
                if (gfi != null && sfi != null) {
                    String[] keys = {"tex", "buf", "base", "widths", "charsetOwner", "charsetName",
                            "charsetInline", "uploaderOwner", "uploaderName"};
                    for (String k : keys) {
                        Object sv = ifield(sfi, k), gv = ifield(gfi, k);
                        if (sv == null ? gv != null : !sv.equals(gv)) {
                            System.out.println("FAIL|case6 mirror field " + k + ": " + sv + " vs " + gv); c6 = false;
                        }
                    }
                    for (String k : new String[]{"amp", "quad", "texToggle"}) {
                        if (!String.valueOf(ifield(sfi, k)).equals(String.valueOf(ifield(gfi, k)))) {
                            System.out.println("FAIL|case6 mirror flag " + k + ": "
                                    + ifield(sfi, k) + " vs " + ifield(gfi, k)); c6 = false;
                        }
                    }
                }
                Class<?> gge = Class.forName("com.legacymc.l10n.GlyphEngine", false, lw6);
                if (gge == GlyphEngine.class) { System.out.println("FAIL|case6 GlyphEngine same copy"); c6 = false; }
                if (!Boolean.TRUE.equals(getStatic(gge, "enabled"))) {
                    System.out.println("FAIL|case6 game GlyphEngine not enabled"); c6 = false;
                }
                if (getStatic(gge, "agentJar") != GlyphEngine.agentJar()) {
                    System.out.println("FAIL|case6 agentJar handoff mismatch"); c6 = false;
                }
                // 游戏侧流面：T8|mirror 行 + FR 记账行须带 glyph=tex（字形腿确织）
                Class<?> gl = Class.forName("com.legacymc.l10n.L10n", false, lw6);
                java.util.List<?> gb6 = (java.util.List<?>) getStatic(gl, "BANNER");
                StringBuilder g6 = new StringBuilder();
                for (Object o : gb6) g6.append(o).append('\n');
                if (!g6.toString().contains("L10N|T8|mirror") || !g6.toString().contains("glyph=tex:")) {
                    System.out.println("FAIL|case6 game BANNER missing T8 lines:\n" + g6); c6 = false;
                }
                // 幂等：已织字节再过 → null（bound/mirrorTried 均已置，不重复交棒）
                if (out6 != null && new FrTransformer().transform(lw6, "sj", null, null, out6) != null) {
                    System.out.println("FAIL|case6 re-wove woven bytes"); c6 = false;
                }
                tlog6.delete();
                if (c6) System.out.println("ok|case6 t8-glyph-frinfo-mirror+state-handoff");
                else fails++;
            }
        }

        System.out.println(fails == 0 ? "SMOKE-QCL=PASS" : "SMOKE-QCL=FAIL|" + fails);
        System.exit(fails == 0 ? 0 : 1);
    }

    /** case6 前置：复位 T6/T8 静态交棒面（单 JVM 内两段双副本场景互不污染）。 */
    static void resetDualCopy() throws Exception {
        setStatic(L10n.class, "bound", false);
        setStatic(L10n.class, "logSuppressed", false);
        setStatic(L10n.class, "peer", null);
        setStatic(L10n.class, "peerBanner", null);
        setStatic(L10n.class, "peerQclCompat", null);
        setStatic(L10n.class, "peerFatal", null);
        ((java.util.List<?>) getStatic(L10n.class, "BANNER")).clear();
        setStatic(FrTransformer.class, "peerMap", null);
        setStatic(FrTransformer.class, "peerCtor", null);
        setStatic(FrTransformer.class, "peerQuad", null);
        setStatic(FrTransformer.class, "peerToggle", null);
        setStatic(FrTransformer.class, "mirrorTried", false);
        FrTransformer.FR_INFO.clear();
    }

    static void setStatic(Class<?> c, String f, Object v) throws Exception {
        java.lang.reflect.Field fd = c.getDeclaredField(f);
        fd.setAccessible(true);
        fd.set(null, v);
    }

    static Object ifield(Object o, String f) throws Exception {
        java.lang.reflect.Field fd = o.getClass().getDeclaredField(f);
        fd.setAccessible(true);
        return fd.get(o);
    }

    static Object getStatic(Class<?> c, String f) throws Exception {
        java.lang.reflect.Field fd = c.getDeclaredField(f);
        fd.setAccessible(true);
        return fd.get(null);
    }

    /** 合成 FR（案卷①形状五判据全绿）+ QCL 字体字面量（Present→dict-only 腿）。 */
    static byte[] synthFr() {
        ClassWriter cw = new ClassWriter(ClassWriter.COMPUTE_MAXS);
        cw.visit(Opcodes.V1_6, Opcodes.ACC_PUBLIC, "sj", null, "java/lang/Object", null);
        cw.visitField(Opcodes.ACC_PUBLIC, "charWidth", "[I", null, null).visitEnd();
        for (String n : new String[]{"a", "b"}) {
            MethodVisitor mv = cw.visitMethod(Opcodes.ACC_PUBLIC, n, "(Ljava/lang/String;III)V", null, null);
            mv.visitCode(); mv.visitInsn(Opcodes.RETURN); mv.visitMaxs(0, 0); mv.visitEnd();
        }
        MethodVisitor w = cw.visitMethod(Opcodes.ACC_PUBLIC, "c", "(Ljava/lang/String;)I", null, null);
        w.visitCode(); w.visitInsn(Opcodes.ICONST_0); w.visitInsn(Opcodes.IRETURN); w.visitMaxs(0, 0); w.visitEnd();
        MethodVisitor core = cw.visitMethod(Opcodes.ACC_PUBLIC, "d", "(Ljava/lang/String;IIIZ)V", null, null);
        core.visitCode();
        core.visitLdcInsn("0123456789abcdef");
        core.visitInsn(Opcodes.POP);
        core.visitLdcInsn("/font/glyph_pages.png"); // QCL Present 字面量（案卷④ C2 判据）
        core.visitInsn(Opcodes.POP);
        core.visitInsn(Opcodes.RETURN);
        core.visitMaxs(0, 0); core.visitEnd();
        cw.visitEnd();
        return cw.toByteArray();
    }

    /** 模拟 LaunchClassLoader 激进子优先：com.legacymc.l10n.L10n 及其嵌套类
     *  （L10n$TplRule / 匿名类）从 classpath 字节重定义=第二运行时副本；其余委托父。
     *  full 形（case6/T8）：整包 agent 运行时类全复制（QCL 泄漏 jar 真实形态），
     *  烟雾台架类（Smoke*）除外——游戏侧副本不应拖入测试类。 */
    static final class LwLoader extends ClassLoader {
        private final boolean full;
        LwLoader(ClassLoader p) { this(p, false); }
        LwLoader(ClassLoader p, boolean full) { super(p); this.full = full; }

        private boolean mine(String name) {
            if (full) return name.startsWith("com.legacymc.l10n.") && !name.contains("Smoke");
            return name.equals("com.legacymc.l10n.L10n") || name.startsWith("com.legacymc.l10n.L10n$");
        }

        protected Class<?> loadClass(String name, boolean resolve) throws ClassNotFoundException {
            if (mine(name)) {
                Class<?> c = findLoadedClass(name);
                if (c == null) {
                    java.io.InputStream in = getParent().getResourceAsStream(name.replace('.', '/') + ".class");
                    if (in == null) throw new ClassNotFoundException(name);
                    try {
                        java.io.ByteArrayOutputStream bo = new java.io.ByteArrayOutputStream();
                        byte[] tmp = new byte[8192];
                        int r;
                        while ((r = in.read(tmp)) > 0) bo.write(tmp, 0, r);
                        byte[] b = bo.toByteArray();
                        c = defineClass(name, b, 0, b.length);
                    } catch (java.io.IOException io) {
                        throw new ClassNotFoundException(name, io);
                    } finally {
                        try { in.close(); } catch (java.io.IOException ignore) { }
                    }
                }
                if (resolve) resolveClass(c);
                return c;
            }
            return super.loadClass(name, resolve);
        }
    }

    /** VTI：static void loadIconsOnFrames(File)（置 flag）[+可选 static void () 原生形]。 */
    static byte[] synthVti(boolean withNoArg) {
        ClassWriter cw = new ClassWriter(ClassWriter.COMPUTE_MAXS);
        cw.visit(Opcodes.V1_6, Opcodes.ACC_PUBLIC, "net/minecraft/launchwrapper/injector/VanillaTweakInjector",
                null, "java/lang/Object", null);
        MethodVisitor mv = cw.visitMethod(Opcodes.ACC_PUBLIC | Opcodes.ACC_STATIC,
                "loadIconsOnFrames", "(Ljava/io/File;)V", null, null);
        mv.visitCode();
        // flag via System property: ChildLoader delegates java.lang.* to parent, so this
        // is the SAME Properties map as main() reads. (A SmokeQCL static would NOT be:
        // the defineClass'd VTI resolves com/legacymc/l10n/SmokeQCL through the parent
        // loader = a different class instance than the one running main.)
        mv.visitLdcInsn("qclfileleg");
        mv.visitLdcInsn("1");
        mv.visitMethodInsn(Opcodes.INVOKESTATIC, "java/lang/System", "setProperty",
                "(Ljava/lang/String;Ljava/lang/String;)Ljava/lang/String;", false);
        mv.visitInsn(Opcodes.POP);
        mv.visitInsn(Opcodes.RETURN);
        mv.visitMaxs(0, 0);
        mv.visitEnd();
        if (withNoArg) {
            mv = cw.visitMethod(Opcodes.ACC_PUBLIC | Opcodes.ACC_STATIC,
                    "loadIconsOnFrames", "()V", null, null);
            mv.visitCode();
            mv.visitInsn(Opcodes.RETURN);
            mv.visitMaxs(0, 0);
            mv.visitEnd();
        }
        cw.visitEnd();
        return cw.toByteArray();
    }

    /** VanillaTweaker：public static File gameDir。 */
    static byte[] synthTweaker() {
        ClassWriter cw = new ClassWriter(0);
        cw.visit(Opcodes.V1_6, Opcodes.ACC_PUBLIC, "net/minecraft/launchwrapper/VanillaTweaker",
                null, "java/lang/Object", null);
        cw.visitField(Opcodes.ACC_PUBLIC | Opcodes.ACC_STATIC, "gameDir",
                "Ljava/io/File;", null, null).visitEnd();
        cw.visitEnd();
        return cw.toByteArray();
    }

    static final class ChildLoader extends ClassLoader {
        Class<?> define(String name, byte[] b) { return defineClass(name, b, 0, b.length); }
    }
}
