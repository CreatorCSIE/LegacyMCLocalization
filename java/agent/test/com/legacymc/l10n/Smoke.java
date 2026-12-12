package com.legacymc.l10n;

import java.io.ByteArrayOutputStream;
import java.io.InputStream;
import java.nio.file.Files;
import java.nio.file.Path;
import java.nio.file.Paths;
import java.util.HashMap;
import java.util.Map;
import java.util.jar.JarEntry;
import java.util.jar.JarFile;

/** 无头烟雾：真实 b1.7.3 sj.class 跑 FrTransformer——形状分析/织入 + 幂等二遍 + profile 探测。 */
public class Smoke {
    public static void main(String[] args) throws Exception {
        Path dict = Files.createTempFile("l10n-smoke", ".tsv");
        Files.write(dict, ("Options\t选项\t\tOK\n"
                + "New World\t新世界\t\tOK\n"
                + "Music\t音乐\t\tOK\n"
                + "Texture Packs\t材质包\t\tOK\n"
                + "Difficulty\t难度\t\tOK\n"
                + "Normal\t普通\t\tOK\n"
                + "OFF\t关\t\tOK\n"
                + "Sugar\t糖\t\tOK\n"
                + "Game Mode:\t游戏模式:\t\tOK\n"
                + "Creative\t创造\t\tOK\n"
                + "Must be converted!\t必须进行转换！\t\tOK\n"
                // TPL 腿料（案卷⑭）：lang 模板行 + 成就名行 + 药水全字面行（alias 派生源）
                + "Requires '%1$s'\t需要“%1$s”\t\tOK\n"
                + "Monster Hunter\t怪物猎人\t\tOK\n"
                + "%1$s drowned\t%1$s淹死了\t\tOK\n"
                + "Potion of Strength\t力量药水\t\tOK\n"
                + "Potion of Fire Resistance\t抗火药水\t\tOK\n"
                // 案卷⑲：随机组合服名面=TPL 中段捕获，禁钉死单例（DoctorBoom 纠偏）
                + "try to connect, enter \"%1$s\" below:\t试着连接，请在下方输入\"%1$s\"：\t\tOK\n").getBytes("UTF-8"));
        Map<String, String> cfg = new HashMap<String, String>();
        cfg.put("dict", dict.toString());
        L10n.init(cfg);
        GlyphEngine.setEnabled(true);

        String cls = System.getProperty("smoke.cls", "sj");
        JarFile jf = new JarFile(args[0]);
        JarEntry e = jf.getJarEntry(cls + ".class");
        if (e == null) { System.out.println("NO " + cls + ".class"); System.exit(2); }
        ByteArrayOutputStream bo = new ByteArrayOutputStream();
        InputStream in = jf.getInputStream(e);
        byte[] tmp = new byte[8192];
        int n;
        while ((n = in.read(tmp)) > 0) bo.write(tmp, 0, n);
        in.close();
        jf.close();

        FrTransformer t = new FrTransformer();
        byte[] out = t.transform(Smoke.class.getClassLoader(), cls, null, null, bo.toByteArray());
        System.out.println("transformed=" + (out != null));
        if (out == null) System.exit(3);
        FrTransformer.FrInfo info = FrTransformer.FR_INFO.get(cls);
        System.out.println("FrInfo=" + (info == null ? "NULL" :
                ("amp:" + info.amp + (info.quad ? " QUAD" : "") + " tex:" + info.tex + " buf:" + info.buf + " base:" + info.base
                        + " widths:" + info.widths + " charset:"
                        + (info.amp ? "amp-direct" : info.charsetInline != null
                                ? "inline(len=" + info.charsetInline.length() + ")"
                                : info.charsetOwner + "." + info.charsetName)
                        + " uploader:" + (info.uploaderOwner == null ? "self"
                                : info.uploaderOwner + "." + info.uploaderName))));
        // 字形腿织入断言：织出字节必须引用 GlyphEngine（渲染核/宽法替换）
        System.out.println("GLYPH-WEAVE=" + (contains(out, "com/legacymc/l10n/GlyphEngine") ? "PASS" : "FAIL"));
        Files.write(Paths.get(args[1]), out);
        System.out.println("written=" + args[1]);

        // 幂等二遍：已织入字节再过 transformer 必须原样放行（null）
        byte[] again = t.transform(Smoke.class.getClassLoader(), cls, null, null, out);
        System.out.println("IDEMPOTENT=" + (again == null ? "PASS" : "FAIL"));

        // ---- Amp 带（Infdev, &=38）接线批断言（案卷⑱，GPT 裁决双方法不可拆单元） ----
        if (info != null && info.amp) {
            // 1) 接线拓扑：按 desc 匹配（禁混淆实名锚）——
            //    核 (String,IIIZ)V → GlyphEngine.render；宽 (String)I → L10n.hook+GlyphEngine.width；
            //    绘制对 (String,III)V ×2 → L10n.hook。
            final Map<String, String> wire = new HashMap<String, String>();
            new org.objectweb.asm.ClassReader(out).accept(new org.objectweb.asm.ClassVisitor(org.objectweb.asm.Opcodes.ASM9) {
                public org.objectweb.asm.MethodVisitor visitMethod(int acc, String name, final String desc,
                        String sig, String[] ex) {
                    wire.put(desc, "");
                    return new org.objectweb.asm.MethodVisitor(org.objectweb.asm.Opcodes.ASM9) {
                        public void visitMethodInsn(int op, String owner, String n2, String d2, boolean itf) {
                            if (op == org.objectweb.asm.Opcodes.INVOKESTATIC
                                    && (owner.equals("com/legacymc/l10n/GlyphEngine")
                                            || owner.equals("com/legacymc/l10n/L10n"))) {
                                wire.put(desc, wire.get(desc) + " "
                                        + owner.substring(owner.lastIndexOf('/') + 1) + "." + n2);
                            }
                        }
                    };
                }
            }, 0);
            boolean ampWire = (" GlyphEngine.render").equals(wire.get("(Ljava/lang/String;IIIZ)V"))
                    && (" L10n.hook GlyphEngine.width").equals(wire.get("(Ljava/lang/String;)I"));
            // 绘制对：两方法同 desc，wire map 按 desc 合并——hook 在场即可
            boolean drawHooked = wire.get("(Ljava/lang/String;III)V").contains("L10n.hook");
            System.out.println("AMP-WIRE=" + (ampWire && drawHooked ? "PASS" : "FAIL")
                    + " core=[" + wire.get("(Ljava/lang/String;IIIZ)V") + "]"
                    + " width=[" + wire.get("(Ljava/lang/String;)I") + "]"
                    + " draw=[" + wire.get("(Ljava/lang/String;III)V") + "]");
            if (!ampWire || !drawHooked) System.exit(7);

            // 2) 宽法语义验收集（合成 charWidth 表：ASCII=6、空格=4、128-255=0 系原版 ctor 行为）。
            //    Unsafe 免 ctor 实例化织成类，直打 GlyphEngine.width——原版 charWidth[c] 裸索引
            //    崩溃点（首试局 AIOOBE 35831）必须消失，ASCII/& 语义与原版公式逐位一致。
            java.io.File dir = new java.io.File(System.getProperty("java.io.tmpdir"),
                    "smoke-amp-" + System.nanoTime());
            java.io.File target = new java.io.File(dir, cls + ".class");
            target.getParentFile().mkdirs();
            Files.copy(Paths.get(args[1]), target.toPath());
            java.net.URLClassLoader ucl = new java.net.URLClassLoader(
                    new java.net.URL[]{dir.toURI().toURL(),
                            // 0.31-dev 织成类字段引用游戏依赖类（net/minecraft/client/r 系）——
                            // getDeclaredField 触发解析，须把源 jar 挂上（案卷㉑烟雾批）
                            new java.io.File(System.getProperty("smoke.srcjar", "")).toURI().toURL()},
                    Smoke.class.getClassLoader());
            Class<?> kc = Class.forName(cls.replace('/', '.'), false, ucl);
            java.lang.reflect.Field uf = sun.misc.Unsafe.class.getDeclaredField("theUnsafe");
            uf.setAccessible(true);
            Object fr = ((sun.misc.Unsafe) uf.get(null)).allocateInstance(kc);
            java.lang.reflect.Field wf = kc.getDeclaredField(info.widths);
            wf.setAccessible(true);
            int[] cw = new int[256];
            java.util.Arrays.fill(cw, 6);
            cw[32] = 4;
            wf.set(fr, cw);
            int wfFail = 0;
            int cjk = GlyphEngine.width(fr, "选项");
            System.out.println((cjk > 0 ? "  ok " : "  FAIL ") + "CJK-width(选项): " + cjk);
            if (cjk <= 0) wfFail++;
            wfFail += wcheck(fr, "Options", 42);
            wfFail += wcheck(fr, "&9Options", 42);      // & 跳2=原版 getStringWidth 语义
            wfFail += wcheck(fr, "Options 选项", 42 + 4 + cjk);
            wfFail += wcheck(fr, "&9选项", cjk);
            wfFail += wcheck(fr, "", 0);
            wfFail += wcheck(fr, "&", 0);
            wfFail += wcheck(fr, "&&", 0);
            int cc = GlyphEngine.width(fr, "\u8C17"); // 首试局 AIOOBE(35831) 原字符：必须走 CJK 直表不崩
            System.out.println((cc > 0 ? "  ok " : "  FAIL ") + "U+8C17-width: " + cc);
            if (cc <= 0) wfFail++;
            int cp = GlyphEngine.width(fr, "\u00A9"); // ©：CP437 位序坑（活屏实见偏移）——
            // 必须走 CJK 腿取 unifont 正字形，不得再落 169 格直索引（合成表下 ASCII 腿恒=6）
            System.out.println((cp > 0 && cp != 6 ? "  ok " : "  FAIL ") + "copyright(\u00A9)-width: " + cp);
            if (cp <= 0 || cp == 6) wfFail++;
            System.out.println("AMP-WIDTH=" + (wfFail == 0 ? "PASS" : "FAIL(" + wfFail + ")"));
            if (wfFail != 0) System.exit(8);

            // 3) 故障注入（GPT 风险 C 联合门控）：glyph 资源缺席 → Adapter 织不成 →
            //    整类放行 null——词典腿同闭，CJK 永不进 display-list 裸索引。
            GlyphEngine.setEnabled(false);
            FrTransformer.FR_INFO.remove(cls);
            byte[] gated = t.transform(Smoke.class.getClassLoader(), cls, null, null, bo.toByteArray());
            boolean gateOk = gated == null && !FrTransformer.FR_INFO.containsKey(cls);
            System.out.println("AMP-GATE=" + (gateOk ? "PASS" : "FAIL") + " (weave=" + (gated != null) + ")");
            GlyphEngine.setEnabled(true);
            if (!gateOk) System.exit(9);

            // ---- Quad Profile（案卷㉑，0.31-dev 形制）断言组 ----
            if (info.quad) {
                // DEV31-SHAPE：门判据形制=无 buf/base 腿+唯一 int[]（⑳定带分派正确性）
                boolean shapeOk = info.buf == null && info.base == null && info.widths != null && info.tex != null;
                System.out.println("DEV31-SHAPE=" + (shapeOk ? "PASS" : "FAIL")
                        + " (buf=" + info.buf + " base=" + info.base + " widths=" + info.widths + ")");
                if (!shapeOk) System.exit(10);
                // DEV31-WIDTH：合成宽表（ASCII=6、空格=4、128-255=0=ctor 行为）——
                // & 跳2、ASCII 直表、≥0x80 unifont 门（©≠6）、U+8C17 不崩（a[ch] 裸索引崩溃点消失）。
                int qf = 0;
                int qcjk = GlyphEngine.width(fr, "选项");
                if (qcjk <= 0) qf++;
                qf += wcheck(fr, "Options", 42);
                qf += wcheck(fr, "&9Options", 42);
                qf += wcheck(fr, "&&", 0);
                int qu = GlyphEngine.width(fr, "\u8C17");
                if (qu <= 0) qf++;
                int qc = GlyphEngine.width(fr, "\u00A9");
                if (qc <= 0 || qc == 6) qf++;
                System.out.println("DEV31-WIDTH=" + (qf == 0 ? "PASS" : "FAIL(" + qf + ")")
                        + " (cjk=" + qcjk + " U8C17=" + qu + " copy=" + qc + ")");
                if (qf != 0) System.exit(11);
                // QUAD-COLOR：老式色表位映射断言（2026-12-12 "分数 0 变黑"案回归哨兵，
                // 0.31 FontRenderer.renderString 对榫值：&e=0xFFFF40、&c=0xFF4040、
                // &f=0xFFFFFF、&0=0、阴影 (c&0xFCFCFC)>>2、越界 clamp 15）。
                int qcf = 0;
                qcf += GlyphEngine.quadColor(14, false) == 0xFFFF40 ? 0 : 1;
                qcf += GlyphEngine.quadColor(12, false) == 0xFF4040 ? 0 : 1;
                qcf += GlyphEngine.quadColor(15, false) == 0xFFFFFF ? 0 : 1;
                qcf += GlyphEngine.quadColor(0, false) == 0 ? 0 : 1;
                qcf += GlyphEngine.quadColor(14, true) == 0x3F3F10 ? 0 : 1;
                qcf += GlyphEngine.quadColor(-1, false) == 0xFFFFFF ? 0 : 1;
                System.out.println("QUAD-COLOR=" + (qcf == 0 ? "PASS" : "FAIL(" + qcf + ")")
                        + " (e=" + Integer.toHexString(GlyphEngine.quadColor(14, false))
                        + " eSh=" + Integer.toHexString(GlyphEngine.quadColor(14, true)) + ")");
                if (qcf != 0) System.exit(12);
            }
        }

        // QCL 三态烟雾（plan §8.3/§8.4）：QCL 补丁版 sj → Present/Compatible=dict-only，
        // 字形腿必须抑制（无 GlyphEngine 引用、无 FR_INFO 注册），首 hook 转正 Verified，幂等照旧。
        if (args.length >= 3) {
            byte[] qclBytes = Files.readAllBytes(Paths.get(args[2]));
            FrTransformer.FR_INFO.remove("sj");
            byte[] out2 = t.transform(Smoke.class.getClassLoader(), "sj", null, null, qclBytes);
            boolean dictHit = out2 != null && contains(out2, "com/legacymc/l10n/L10n");
            boolean engineHit = out2 != null && contains(out2, "com/legacymc/l10n/GlyphEngine");
            boolean infoHit = FrTransformer.FR_INFO.containsKey("sj");
            L10n.hook("Options"); // 首调用 → QCL|VERIFIED 横幅
            byte[] again2 = t.transform(Smoke.class.getClassLoader(), "sj", null, null, out2);
            boolean pass = out2 != null && dictHit && !engineHit && !infoHit && again2 == null;
            System.out.println("QCL-STATE=" + (pass ? "PASS" : "FAIL")
                    + " (weave=" + (out2 != null) + " dict=" + dictHit
                    + " engine=" + engineHit + " frInfo=" + infoHit + " idem=" + (again2 == null) + ")");
            if (!pass) System.exit(4);
        }

        // 对策 D 段译断言（案卷⑧）：规则1 前缀标签 / 规则2 值段最长键 / 漂移原子串保护 /
        // 分隔符无键 / 整串优先 / 负缓存幂等。
        int fails = 0;
        fails += check("R2 值段", "Will be saved in: New World", "Will be saved in: 新世界");
        fails += check("R1 前缀", "Music: 100%", "音乐: 100%");
        fails += check("R1b 值半键", "Music: OFF", "音乐: 关");
        fails += check("R1b 难度", "Difficulty: Normal", "难度: 普通");
        fails += check("漂移保护", "Mods and Texture Packs", "Mods and Texture Packs");
        fails += check("无键复合", "World4 (26-12-5 下午8:04, 0.0 MB)", "World4 (26-12-5 下午8:04, 0.0 MB)");
        fails += check("整串优先", "New World", "新世界");
        fails += check("负缓存", "Mods and Texture Packs", "Mods and Texture Packs");
        // 活跑批 pre6 三腿：§ 剥码重查+幂等透传 / R1 冒号变体 / 尾空格回填
        fails += check("§码剥", "§fSugar", "§f糖");
        fails += check("§码幂等", "§f糖", "§f糖");
        fails += check("R1冒号变体", "Game Mode: Creative", "游戏模式: 创造");
        fails += check("尾空格", "Must be converted! ", "必须进行转换！ ");
        fails += check("尾空格幂等", "必须进行转换！ ", "必须进行转换！ ");
        System.out.println("SEG-D=" + (fails == 0 ? "PASS" : "FAIL(" + fails + ")"));
        if (fails != 0) System.exit(5);

        // Phase 2 translate 腿断言（案卷⑭）：模板匹配/捕获内译+透传/断尾片段保护/
        // 药水拼接倒装（II 级+喷溅）/未知效果不套/输出幂等。
        int tf = 0;
        tf += check("TPL-Requires", "Requires 'Monster Hunter'", "需要“怪物猎人”");
        tf += check("TPL-名透传", "Requires 'Unknown Thing'", "需要“Unknown Thing”");
        tf += check("TPL-死亡", "Steve drowned", "Steve淹死了");
        tf += check("TPL-断尾保护", "Requires 'Monster", "Requires 'Monster");
        tf += check("TPL-药水II", "Potion of Strength II", "力量药水 II");
        tf += check("TPL-喷溅", "Splash Potion of Fire Resistance", "喷溅型抗火药水");
        tf += check("TPL-未知效果", "Potion of Levitation", "Potion of Levitation");
        tf += check("TPL-全字面优先", "Potion of Strength", "力量药水");
        tf += check("TPL-服名透传", "try to connect, enter \"DoctorBoom\" below:", "试着连接，请在下方输入\"DoctorBoom\"：");
        tf += check("TPL-服名透传2", "try to connect, enter \"HorseLime\" below:", "试着连接，请在下方输入\"HorseLime\"：");
        tf += check("TPL-断尾保护2", "try to connect, enter \"Doctor", "try to connect, enter \"Doctor");
        tf += check("TPL-输出幂等", "需要“怪物猎人”", "需要“怪物猎人”");
        System.out.println("TPL-D=" + (tf == 0 ? "PASS" : "FAIL(" + tf + ")"));
        if (tf != 0) System.exit(6);
    }

    static int check(String name, String in, String want) {
        String got = L10n.hook(in);
        boolean ok = want.equals(got);
        System.out.println((ok ? "  ok " : "  FAIL ") + name + ": [" + got + "]");
        return ok ? 0 : 1;
    }

    /** Amp 宽法断言：GlyphEngine.width == 期望值（合成 charWidth 表下逐位对榫原版公式）。 */
    static int wcheck(Object fr, String in, int want) {
        int got = GlyphEngine.width(fr, in);
        boolean ok = got == want;
        System.out.println((ok ? "  ok " : "  FAIL ") + "width[" + in + "]: " + got + " want " + want);
        return ok ? 0 : 1;
    }

    /** 常量池 UTF8 项为裸字节，类字节里直接搜门面/引擎内部名即可判引用有无。 */
    static boolean contains(byte[] b, String s) {
        byte[] p = s.getBytes(java.nio.charset.StandardCharsets.UTF_8);
        outer:
        for (int i = 0; i + p.length <= b.length; i++) {
            for (int j = 0; j < p.length; j++) if (b[i + j] != p[j]) continue outer;
            return true;
        }
        return false;
    }
}
