package com.legacymc.l10n;

import java.util.HashMap;
import java.util.Map;

/** ㉛ 文言面烟雾：lang=lzh 直取打包典；劑 系药水拼接腿（X劑 / X噴劑 中缀形）。 */
public class SmokeLZH {
    static int fails = 0;
    static void eq(String label, String got, String want) {
        boolean ok = want.equals(got);
        System.out.println((ok ? "  ok " : "  FAIL ") + label + ": [" + got + "] want [" + want + "]");
        if (!ok) fails++;
    }
    public static void main(String[] args) throws Exception {
        Map<String, String> cfg = new HashMap<String, String>();
        cfg.put("lang", "lzh");
        L10n.init(cfg);
        // 精确行（Z2 表腿 + K/M/V 桥腿各取样）
        eq("LZH-exact-z2", L10n.hook("Generating level"), "方成生界");
        eq("LZH-exact-bridge", L10n.hook("Wooden Planks"), "板材");
        eq("LZH-curated-tail", L10n.hook("will be lost forever! (A long time!)"), "世將永世消弭！（甚久！）");
        // 药水腿：劑 后缀 alias，II 罗马字保形；喷溅=中缀 噴（26.x 力噴劑 词系）
        eq("LZH-potion-II", L10n.hook("Potion of Harming II"), "瞬傷劑 II");
        eq("LZH-splash", L10n.hook("Splash Potion of Harming"), "瞬傷噴劑");
        eq("LZH-splash-II", L10n.hook("Splash Potion of Strength II"), "力噴劑 II");
        // 无 alias 透传
        eq("LZH-passthru", L10n.hook("Potion of Zonularity"), "Potion of Zonularity");
        System.out.println(fails == 0 ? "SMOKE-LZH=PASS" : "SMOKE-LZH=FAIL(" + fails + ")");
        System.exit(fails == 0 ? 0 : 4);
    }
}
