package com.legacymc.l10n;

import java.lang.instrument.Instrumentation;
import java.util.HashMap;
import java.util.Map;
import java.util.jar.JarFile;

/**
 * LegacyMCLocalization 原型 agent（Phase 0 案卷④ M1）。
 * 硬约束（案卷⑥ §3.3）：全部类具名包——默认包撞 Mojang 签名件 = SecurityException。
 * 用法：-javaagent:l10n-agent.jar=[config=<properties文件绝对路径>,](dict=<词典tsv>|lang=<语言代码>),
 *       log=<misslog>,mode=shadow|zh[,res=<注入jar>][,glyph=off][,seg=off]
 * 语言选择：lang=<代码>（如 zh_CN/zh_TW）直取 jar 内置 /dicts/en-<代码>.tsv；显式 dict= 路径优先。
 * 配置化（plan §5.2 AgentConfig，Phase 1）：config= 指向 UTF-8 key=value 行文件（键同名，# 注释），
 * 命令行键优先覆盖文件键；值不做转义语义（Windows 路径原样）；文件缺失/损坏=fail-open 停用。
 * 戒律：任何异常 = 永久 fail-open 停用（回退纯英文），绝不崩渲染。
 */
public final class L10nAgent {

    public static void premain(String args, Instrumentation inst) {
        try {
            // fat jar ASM 腿（v0.2.1）：内嵌 /lib/asm-9.7.jar 解temp→appendToBootstrapClassLoaderSearch。
            // 语义=旧双构件方案（bootstrap ASM 优先于 legacyfix 系统 CL 副本）；agent 类自身留
            // 系统 CL 可见游戏类。**禁 Boot-Class-Path 自引用**——那会把整个 agent 落 bootstrap，
            // GlyphEngine→GL11 NoClassDefFoundError 实弹教训（fr 局 2026-12-11）。
            try {
                java.io.InputStream ain = L10nAgent.class.getResourceAsStream("/lib/asm-9.7.jar");
                if (ain != null) {
                    java.io.File tmp = java.io.File.createTempFile("l10n-asm-", ".jar");
                    tmp.deleteOnExit();
                    java.io.FileOutputStream fo = new java.io.FileOutputStream(tmp);
                    try {
                        byte[] b = new byte[65536];
                        int n;
                        while ((n = ain.read(b)) > 0) fo.write(b, 0, n);
                    } finally { fo.close(); ain.close(); }
                    inst.appendToBootstrapClassLoaderSearch(new JarFile(tmp));
                }
            } catch (Throwable a) { /* ASM 注入失败=transformer 构造失败走 fatal fail-open */ }
            Map<String, String> cfg = parse(args);
            String cfgPath = cfg.get("config");
            if (cfgPath != null && !cfgPath.isEmpty()) {
                // 自研行解析（禁 java.util.Properties——其反斜杠转义会吃掉 Windows 路径）
                java.io.BufferedReader r = new java.io.BufferedReader(new java.io.InputStreamReader(
                        java.nio.file.Files.newInputStream(new java.io.File(cfgPath).toPath()),
                        java.nio.charset.Charset.forName("UTF-8")));
                try {
                    String line;
                    while ((line = r.readLine()) != null) {
                        line = line.trim();
                        if (line.isEmpty() || line.startsWith("#") || line.startsWith("!")) continue;
                        int eq = line.indexOf('=');
                        if (eq <= 0) continue;
                        String key = line.substring(0, eq).trim();
                        if (!cfg.containsKey(key)) cfg.put(key, line.substring(eq + 1).trim());
                    }
                } finally { r.close(); }
                L10n.banner("config-file=" + cfgPath);
            }
            L10n.init(cfg);
            if ("on".equals(cfg.get("diag"))) L10n.setDiag(true);
            String res = cfg.get("res");
            if (res != null && !res.isEmpty()) {
                inst.appendToSystemClassLoaderSearch(new JarFile(res));
                L10n.banner("res-appended=" + res);
            }
            // QCL 三态 · Present（plan §8.3/§10.7"既有字体补丁已供给字形资源"）：
            // 注册序兜底——若第三方补丁件先注册（其 transformer 后跑吃我们的输出），
            // 字节侧字面量探测不到，改在 premain 探 font.txt 字表：原版 ~152 字符纯拉丁，
            // QCL=4064（案卷④ C2）；CJK(>255) 字符 >100 即判补丁在场→字形腿全程抑制。
            try {
                java.io.InputStream fin = ClassLoader.getSystemResourceAsStream("font.txt");
                if (fin != null) {
                    java.io.ByteArrayOutputStream bo = new java.io.ByteArrayOutputStream();
                    byte[] tmp = new byte[8192];
                    int r;
                    while ((r = fin.read(tmp)) > 0) bo.write(tmp, 0, r);
                    fin.close();
                    String t = new String(bo.toByteArray(), java.nio.charset.Charset.forName("UTF-8"));
                    int cjk = 0;
                    for (int i = 0; i < t.length(); i++) if (t.charAt(i) > 255) cjk++;
                    if (cjk > 100) L10n.setFontPatchSuspected(cjk);
                }
            } catch (Throwable f) { /* 探针失败不致命：transform 侧 /font/glyph_* 字面量仍是主判据 */ }
            // 内嵌 unifont 页供给腿（发版批 2026-12-09）：直开本 agent jar——-javaagent 追加在
            // 系统 CL 尾部，1.1+ 游戏自带页会遮蔽内嵌页，故 GlyphEngine 走 agentJar 优先查找序。
            try {
                java.net.URL loc = L10nAgent.class.getProtectionDomain()
                        .getCodeSource().getLocation();
                if (loc != null && "file".equals(loc.getProtocol())) {
                    java.io.File f = new java.io.File(new java.net.URI(loc.toString()));
                    if (f.isFile() && f.getName().toLowerCase().endsWith(".jar")) {
                        GlyphEngine.setAgentJar(new JarFile(f));
                    }
                }
            } catch (Throwable j) { /* 目录 classpath（烟雾）/URI 异常=退化 CL 查找 */ }
            // 字形腿门控（plan §7.2/§7.5）：配置可关；资源（内嵌/boot/a/res 注入）在场才替换渲染核
            String g = cfg.get("glyph");
            if (g != null && g.equals("off")) {
                L10n.banner("glyph=off(config)");
            } else if (GlyphEngine.hasRes("/font/glyph_sizes.bin")) {
                GlyphEngine.setEnabled(true);
                L10n.banner("glyph=on");
            } else {
                L10n.banner("glyph=off(glyph_sizes.bin absent)");
            }
            inst.addTransformer(new FrTransformer());
            L10n.banner("agent-attached transformers=1 jvm=" + System.getProperty("java.version")
                    + " lf.version=" + System.getProperty("lf.version", "?"));
        } catch (Throwable t) {
            L10n.fatal("premain", t);
        }
    }

    private static Map<String, String> parse(String args) {
        Map<String, String> m = new HashMap<String, String>();
        if (args == null || args.isEmpty()) return m;
        for (String tok : args.split(",")) {
            int eq = tok.indexOf('=');
            if (eq > 0) m.put(tok.substring(0, eq).trim(), tok.substring(eq + 1).trim());
        }
        return m;
    }

    private L10nAgent() {
    }
}
