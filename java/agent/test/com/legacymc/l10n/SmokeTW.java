package com.legacymc.l10n;

import java.nio.file.Files;
import java.nio.file.Path;
import java.util.HashMap;
import java.util.Map;

/** ㉓ TW 烟雾：简繁双形药水腿——alias 携 藥水 后缀、喷溅前缀随字形（飛濺）。 */
public class SmokeTW {
    static int fails = 0;
    static void eq(String label, String got, String want) {
        boolean ok = want.equals(got);
        System.out.println((ok ? "  ok " : "  FAIL ") + label + ": [" + got + "] want [" + want + "]");
        if (!ok) fails++;
    }
    public static void main(String[] args) throws Exception {
        Path dict = Files.createTempFile("l10n-smoke-tw", ".tsv");
        Files.write(dict, ("Cancel\t取消\t\tOK\n"
                + "Game menu\t遊戲選單\t\tOK\n"
                + "Potion of Harming\t傷害藥水\t\tOK\n"
                + "Potion of Strength\t力量藥水\t\tOK\n"
                + "Strength\t力量\tpotion.damageBoost\tOK\n"
                + "%1$s drowned\t%1$s溺死了\t\tOK\n").getBytes("UTF-8"));
        Map<String, String> cfg = new HashMap<String, String>();
        cfg.put("dict", dict.toString());
        L10n.init(cfg);
        // 精确行
        eq("TW-exact", L10n.hook("Game menu"), "遊戲選單");
        // 药水腿：Potion of <alias> 未列全字面（II 形）→ 飛濺+alias+藥水+II
        eq("TW-potion-II", L10n.hook("Potion of Harming II"), "傷害藥水 II");
        eq("TW-splash", L10n.hook("Splash Potion of Harming"), "飛濺傷害藥水");
        eq("TW-splash-II", L10n.hook("Splash Potion of Strength II"), "飛濺力量藥水 II");
        // 无 alias 透传
        eq("TW-passthru", L10n.hook("Potion of Levitation"), "Potion of Levitation");
        // TPL 腿 TW 模板
        eq("TW-tpl", L10n.hook("Steve drowned"), "Steve溺死了");
        System.out.println(fails == 0 ? "SMOKE-TW=PASS" : "SMOKE-TW=FAIL(" + fails + ")");
        System.exit(fails == 0 ? 0 : 4);
    }
}
