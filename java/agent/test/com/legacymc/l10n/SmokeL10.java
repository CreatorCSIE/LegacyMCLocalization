package com.legacymc.l10n;

import java.util.HashMap;
import java.util.Map;

/** ㉜ 三批十面烟雾：lang=<code> 直取打包典（Z2  curated 行取样）+ uni 新规则断言
 *  （拉丁面 it/pl/nl/tr/vi/cs/sv/da=force；非拉丁 uk/el=native-ascii）。 */
public class SmokeL10 {
    static int fails = 0;
    static void eq(String label, Object got, Object want) {
        boolean ok = want.equals(got);
        System.out.println((ok ? "  ok " : "  FAIL ") + label + ": [" + got + "] want [" + want + "]");
        if (!ok) fails++;
    }
    public static void main(String[] args) throws Exception {
        String[][] faces = {
            {"it_IT", "Menu di gioco", "true"},
            {"pl_PL", "Menu gry", "true"},
            {"nl_NL", "Spelmenu", "true"},
            {"tr_TR", "Oyun menüsü", "true"},
            {"vi_VN", "Menu trò chơi", "true"},
            {"cs_CZ", "Herní menu", "true"},
            {"sv_SE", "Spelmeny", "true"},
            {"da_DK", "Spilmenu", "true"},
            {"uk_UA", "Ігрове меню", "false"},
            {"el_GR", "Μενού παιχνιδιού", "false"},
        };
        for (String[] f : faces) {
            Map<String, String> cfg = new HashMap<String, String>();
            cfg.put("lang", f[0]);
            L10n.init(cfg);
            eq(f[0] + "-exact", L10n.hook("Game menu"), f[1]);
            eq(f[0] + "-uni", L10n.uniForce(), Boolean.valueOf(f[2]));
            eq(f[0] + "-passthru", L10n.hook("zonularity " + f[0] + " probe"),
                    "zonularity " + f[0] + " probe");
        }
        System.out.println(fails == 0 ? "SMOKE-L10=PASS" : "SMOKE-L10=FAIL(" + fails + ")");
        System.exit(fails == 0 ? 0 : 4);
    }
}
