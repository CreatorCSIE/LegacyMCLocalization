package com.legacymc.l10n;

import java.lang.instrument.Instrumentation;
import java.util.HashMap;
import java.util.Map;
import java.util.jar.JarFile;

/**
 * LegacyMCLocalization 原型 agent（Phase 0 案卷④ M1）。
 * 硬约束（案卷⑥ §3.3）：全部类具名包——默认包撞 Mojang 签名件 = SecurityException。
 * 用法：-javaagent:l10n-agent.jar=dict=<词典tsv绝对路径>,log=<misslog绝对路径>,mode=shadow|zh[,res=<注入jar>]
 * 戒律：任何异常 = 永久 fail-open 停用（回退纯英文），绝不崩渲染。
 */
public final class L10nAgent {

    public static void premain(String args, Instrumentation inst) {
        try {
            Map<String, String> cfg = parse(args);
            L10n.init(cfg);
            String res = cfg.get("res");
            if (res != null && !res.isEmpty()) {
                inst.appendToSystemClassLoaderSearch(new JarFile(res));
                L10n.banner("res-appended=" + res);
            }
            // 字形腿门控（plan §7.2/§7.5）：配置可关；资源（boot/a 或 res 注入）在场才替换渲染核
            String g = cfg.get("glyph");
            if (g != null && g.equals("off")) {
                L10n.banner("glyph=off(config)");
            } else if (GlyphEngine.class.getResource("/font/glyph_sizes.bin") != null) {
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
