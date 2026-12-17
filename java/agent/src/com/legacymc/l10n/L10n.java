package com.legacymc.l10n;

import java.io.BufferedReader;
import java.io.File;
import java.io.FileOutputStream;
import java.io.InputStreamReader;
import java.io.OutputStreamWriter;
import java.io.Writer;
import java.nio.charset.Charset;
import java.nio.file.Files;
import java.util.ArrayList;
import java.util.Collections;
import java.util.Comparator;
import java.util.HashMap;
import java.util.HashSet;
import java.util.List;
import java.util.Map;
import java.util.Set;
import java.util.concurrent.ConcurrentHashMap;
import java.util.concurrent.atomic.AtomicLong;

/**
 * 静态门面：绘制入口回调 + 词典查表 + miss 遥测 + fail-open 停用。
 * 戒律：hook() 绝不抛、绝不返 null（miss=原样通过）；任何异常=永久停用。
 * miss-log 格式冻结（案卷④ M1）：
 *   L10N|BANNER|mode=..|dict=..|entries=..|version=<lf.version>|java=..
 *   L10N|FR|<class>|<draw..>|<width>|<split>
 *   L10N|STAT|calls=..|hits=..|misses=..|distinct=..|seg=..|distinct-seg=..|tpl=..|distinct-tpl=..   （⑧扩 seg，⑭扩 tpl）
 *   L10N|HIT|<count>|<en>
 *   L10N|MISS|<count>|<observed>
 *   L10N|SEG|<count>|<observed>   （对策 D 段译命中面；MISS 语义不变=整串查表 miss 原样计数）
 *   L10N|TPL|<count>|<observed>   （Phase 2 translate 腿命中面，案卷⑭）
 */
public final class L10n {

    private static volatile boolean disabled;
    private static volatile Map<String, String> dict = Collections.emptyMap();
    private static volatile Set<String> dictValues = Collections.emptySet();
    private static final ConcurrentHashMap<String, AtomicLong> HITS = new ConcurrentHashMap<String, AtomicLong>();
    private static final ConcurrentHashMap<String, AtomicLong> MISSES = new ConcurrentHashMap<String, AtomicLong>();
    private static final AtomicLong CALLS = new AtomicLong();
    private static final List<String> BANNER = Collections.synchronizedList(new ArrayList<String>());
    private static volatile File logFile;
    private static volatile String mode = "?";
    // QCL 三态（plan §8.3）：premain 字表探针疑值 + Compatible→Verified 转正臂
    private static volatile boolean fontPatchSuspected;
    private static volatile boolean qclPendingVerify;
    private static volatile long qclVerifyDeadline;
    // 对策 D 段译（⑤卷 §3.1 落点，案卷⑧）：整串查表 miss 时的拼接复合串兜底。
    // 规则1 前缀标签：s=`K+": "+rest` 且 K 为精确键→只译 K（滑条行，锚定零误命中）。
    // 规则2 值段最长键：s 含复合分隔符（": "/" ("/", "/"' "）才允许扫描 ≥8 字符键段，
    // 词边界（前后非字母数字）+ 最长优先；无分隔符原子串永不触碰（值漂移保护——
    // b1.7.3 "Mods and Texture Packs" 含 13 字符键 "Texture Packs"，段译=半英半中按钮）。
    // 每唯一 miss 串记忆化一次（活证 miss 调用 2.3M 帧 vs distinct=17，扫描成本=去重面）；
    // 段译输出入 SEG_OUTS 透传面（阴影双绘幂等，不记 miss 不重扫）。
    private static volatile boolean segEnabled = true;
    private static volatile String[][] SEG_KEYS = new String[0][0];
    private static final ConcurrentHashMap<String, String> SEG_CACHE = new ConcurrentHashMap<String, String>();
    private static final ConcurrentHashMap<String, Boolean> SEG_OUTS = new ConcurrentHashMap<String, Boolean>();
    private static final ConcurrentHashMap<String, AtomicLong> SEGS = new ConcurrentHashMap<String, AtomicLong>();
    // Phase 2 translate 腿（案卷⑭）：实见串已格式化（案卷⑤时序钉），词典 %N$s/%s 模板行 exact 永不可达
    // →模板匹配=en 字面锚（前缀+中间段有序+后缀）捕获变量段→捕获 exact 查典（miss=透传，人名/数字面 DNT）
    // →按 zh 模板占位编号重组。药水拼接腿=硬编码拼接面（无 lang 模板）：alias 从既有 "Potion of X"→"Y药水"
    // 行派生（零新增词典行），Potion of X II / Splash Potion of X 语序倒装走此腿。
    private static volatile boolean tplEnabled = true;
    private static volatile TplRule[] TPL_RULES = new TplRule[0];
    private static volatile Map<String, String[]> POTION_ALIAS = Collections.emptyMap();
    private static final ConcurrentHashMap<String, String> TPL_CACHE = new ConcurrentHashMap<String, String>();
    private static final ConcurrentHashMap<String, AtomicLong> TPLS = new ConcurrentHashMap<String, AtomicLong>();

    // T6 双副本绑定（案卷㉝案③终审）：QCL 上 agent jar 泄漏进游戏 classpath，
    // LaunchClassLoader 激进子优先把本类复制成第二份——织进 FR 的钩子全打在
    // 那份未 init 的空副本上（案③ calls=0 根因）。bindLoader 在首次 FR 命中时
    // 用定义 loader 解析副本：≠本份 → 词典/flusher/log 归属游戏侧（钩子实际
    // 调用的那份），本份降级为诊断壳：logSuppressed 短路本份文件写（防双 flusher
    // 同文件竞争），banner/fatal/qclCompatible 绑定后反射转发 peer（诊断流完整
    // 落 misslog）。桌面纯 LW 链解析回同一份 = no-op 哨兵，行为与 v0.2.5 逐位一致。
    // 本 JVM（QCL 捆绑 JRE8）禁 retransformable transformer + premain 抛异常=JVM abort
    // → 全程 load-time 单轨、fail-open，不碰 retransform。
    private static volatile boolean bound;
    private static volatile boolean logSuppressed;
    private static volatile Class<?> peer;
    private static volatile java.lang.reflect.Method peerBanner;
    private static volatile java.lang.reflect.Method peerQclCompat;
    private static volatile java.lang.reflect.Method peerFatal;
    private static volatile Map<String, String> stashedCfg;

    static void stashConfig(Map<String, String> cfg) { stashedCfg = cfg; }

    /** 模板规则：anchors=en 字面段（nums.length+1）；outs=zh 字面段（ph.length+1）；
     *  nums=en 占位编号序；ph=zh 占位编号序（重组时按编号回指捕获）。 */
    static final class TplRule {
        final String[] anchors;
        final String[] outs;
        final int[] nums;
        final int[] ph;
        final int anchorChars;
        TplRule(String[] anchors, String[] outs, int[] nums, int[] ph, int anchorChars) {
            this.anchors = anchors; this.outs = outs; this.nums = nums; this.ph = ph; this.anchorChars = anchorChars;
        }
    }

    /** 绘制入口回调：命中→译文；miss/停用/null→原样。 */
    public static String hook(String s) {
        if (disabled || s == null || s.isEmpty()) return s;
        try {
            CALLS.incrementAndGet();
            if (qclPendingVerify) verifyQcl(); // QCL Verified（plan §8.3）：补丁版 FR 实跑过本钩=共存运行时确认
            String t = dict.get(s);
            if (t != null) {
                bump(HITS, s);
                return t;
            }
            if (dictValues.contains(s)) return s; // 阴影双绘幂等：已译串二次过钩透传，不记 miss
            // § 格式码腿（活跑批 pre6 实见）：pre4+ tooltip 名行带码直绘（§fSugar），词典键=裸名——
            // 剥前导格式码序列再查，命中回贴前缀；芯已译/已段译=透传（幂等）。
            int pc = leadingCodes(s);
            if (pc > 0) {
                String core = s.substring(pc);
                String tc = dict.get(core);
                if (tc != null) { bump(HITS, s); return s.substring(0, pc) + tc; }
                if (dictValues.contains(core) || SEG_OUTS.containsKey(core)) return s;
            }
            // 尾空格腿（pre6 "Must be converted! " 16k calls 实见）：trim 重查，命中回填尾空格；
            // 译文+尾空格=透传（run2 实见漏：成就 toast 译串带尾空格被记 MISS——幂等补漏）。
            int et = s.length();
            while (et > 0 && s.charAt(et - 1) == ' ') et--;
            if (et < s.length() && et > 0) {
                String coreT = s.substring(0, et);
                String tt = dict.get(coreT);
                if (tt != null) { bump(HITS, s); return tt + s.substring(et); }
                if (dictValues.contains(coreT) || SEG_OUTS.containsKey(coreT)) return s;
            }
            if (tplEnabled) {
                if (SEG_OUTS.containsKey(s)) return s; // 模板输出幂等透传（split 内层逐行重绘面）
                String tr = tplTranslate(pc > 0 ? s.substring(pc) : s);
                if (tr != null) {
                    bump(TPLS, s);
                    return pc > 0 ? s.substring(0, pc) + tr : tr;
                }
            }
            if (segEnabled) {
                if (SEG_OUTS.containsKey(s)) return s; // 段译输出幂等透传（同上不记 miss）
                String r = segTranslate(pc > 0 ? s.substring(pc) : s);
                if (r != null) {
                    bump(SEGS, s);
                    return pc > 0 ? s.substring(0, pc) + r : r;
                }
            }
            bump(MISSES, s);
            return s;
        } catch (Throwable e) {
            fatal("hook", e);
            return s;
        }
    }

    /** 前导 § 格式码序列长度（0=无码）。码集=0-9a-fA-F、k-oK-o、rR。 */
    private static int leadingCodes(String s) {
        int p = 0;
        while (p + 1 < s.length() && s.charAt(p) == '§' && isFormatCode(s.charAt(p + 1))) p += 2;
        return p;
    }

    private static boolean isFormatCode(char c) {
        return (c >= '0' && c <= '9') || (c >= 'a' && c <= 'f') || (c >= 'A' && c <= 'F')
                || (c >= 'k' && c <= 'o') || (c >= 'K' && c <= 'O') || c == 'r' || c == 'R';
    }

    static void init(Map<String, String> cfg) throws Exception {
        mode = cfg.get("mode") == null ? "shadow" : cfg.get("mode");
        String dictPath = cfg.get("dict");
        String lang = cfg.get("lang");
        String logPath = cfg.get("log");
        // 语言选择（㉓后批）：lang=<代码> 直取 jar 内置 /dicts/en-<LANG>.tsv（build.ps1 打包
        // dicts/en-*.tsv）；显式 dict= 路径优先（取证批未入库词典走此腿）。
        java.io.InputStream din;
        String dictLabel;
        if (dictPath != null && !dictPath.isEmpty()) {
            din = Files.newInputStream(new File(dictPath).toPath());
            dictLabel = new File(dictPath).getAbsolutePath();
        } else if (lang != null && !lang.isEmpty()) {
            if (!lang.matches("[A-Za-z0-9_]{2,8}")) throw new IllegalArgumentException("bad lang=" + lang);
            din = L10n.class.getResourceAsStream("/dicts/en-" + lang + ".tsv");
            if (din == null) throw new IllegalArgumentException("bundled dict absent for lang=" + lang);
            dictLabel = "bundled:en-" + lang + ".tsv";
        } else {
            throw new IllegalArgumentException("dict=/lang= missing");
        }
        Map<String, String> m = new HashMap<String, String>();
        BufferedReader r = new BufferedReader(new InputStreamReader(din, Charset.forName("UTF-8")));
        try {
            String line;
            while ((line = r.readLine()) != null) {
                if (line.isEmpty() || line.startsWith("#") || line.startsWith("en_value")) continue;
                String[] p = line.split("\t");
                // class 列门控：仅 OK/SHADOW 进实表——AMBIGUOUS 值是 "A | B" 拼接垃圾、
                // PLACEHOLDER-MISMATCH 含坏占位（如 %1$），交付面必须过滤（④C4 顺带钉）。
                if (p.length >= 4 && !p[3].isEmpty() && !p[3].equals("OK") && !p[3].equals("SHADOW")) continue;
                if (p.length >= 2 && !p[0].isEmpty() && !p[1].isEmpty()) m.put(p[0], p[1]);
            }
        } finally {
            r.close();
        }
        dict = m;
        dictValues = new HashSet<String>(m.values());
        segEnabled = !"off".equals(cfg.get("seg"));
        // uni 腿解析（字段注释=Phase 2 裁决账）：dict= 显式路径无 lang 时按 zh 默认处理
        // v0.2.3 裁决（用户定案 2026-12-12）：强制 unifont 腿仅拉丁字母面默认开——
        // 官方 26.4 字体补面=拉丁字母（nonlatin_european.png 取证），非拉丁面
        // （zh 族/ru/ja/ko/th/uk/el）位图页劣于系统字体，默认 native-ascii。
        String uni = cfg.get("uni");
        boolean force = "force".equals(uni) || "on".equals(uni)
                || (uni == null && lang != null && isLatinFace(lang));
        if ("off".equals(uni)) force = false;
        uniForce = force;
        banner("uni=" + (force ? "force" : "native-ascii"));
        List<String[]> segs = new ArrayList<String[]>();
        for (Map.Entry<String, String> en : m.entrySet()) {
            String k = en.getKey();
            if (k.length() >= 8 && k.indexOf('%') < 0) segs.add(new String[] { k, en.getValue() });
        }
        Collections.sort(segs, new Comparator<String[]>() {
            public int compare(String[] a, String[] b) { return b[0].length() - a[0].length(); }
        });
        SEG_KEYS = segs.toArray(new String[0][]);
        // translate 腿规则表（案卷⑭）：词典占位模板行 + 药水 alias 派生；构建期校验=占位数≤2、
        // 字面锚总长≥6（防过松）、en/zh 编号集相等。锚长降序=最具体先配。
        List<TplRule> rules = new ArrayList<TplRule>();
        Map<String, String[]> palias = new HashMap<String, String[]>();
        for (Map.Entry<String, String> en : m.entrySet()) {
            String k = en.getKey(), v = en.getValue();
            // ㉓ 简繁双形：药水后缀按词典字形（zh_CN=药水 / zh_TW=藥水），alias 携后缀交接拼接腿
            // ㉛ 文言面：lzh 词系=劑（26.x X劑/X噴劑），同腿纳入。
            String psuf = v.endsWith("藥水") ? "藥水" : (v.endsWith("药水") ? "药水"
                    : (v.endsWith("劑") ? "劑" : null));
            if (k.startsWith("Potion of ") && psuf != null && k.length() > 10)
                palias.put(k.substring(10), new String[]{v.substring(0, v.length() - psuf.length()), psuf});
            if (k.indexOf('%') < 0 || v.indexOf('%') < 0) continue;
            Object[] pe = parseTpl(k), pv = parseTpl(v);
            if (pe == null || pv == null) continue;
            String[] anchors = (String[]) pe[0];
            int[] nums = (int[]) pe[1];
            String[] outs = (String[]) pv[0];
            int[] ph = (int[]) pv[1];
            int ac = 0;
            for (int i = 0; i < anchors.length; i++) ac += anchors[i].length();
            if (ac < 6 || nums.length != ph.length || !sameNumSet(nums, ph)) continue;
            rules.add(new TplRule(anchors, outs, nums, ph, ac));
        }
        Collections.sort(rules, new Comparator<TplRule>() {
            public int compare(TplRule a, TplRule b) { return b.anchorChars - a.anchorChars; }
        });
        TPL_RULES = rules.toArray(new TplRule[0]);
        POTION_ALIAS = palias;
        tplEnabled = !"off".equals(cfg.get("tpl"));
        BANNER.add("L10N|TPL|rules=" + TPL_RULES.length + "|alias=" + palias.size() + "|enabled=" + tplEnabled);
        BANNER.add("L10N|BANNER|mode=" + mode + "|dict=" + dictLabel
                + "|entries=" + m.size()
                + "|version=" + System.getProperty("lf.version", "?")
                + "|java=" + System.getProperty("java.version"));
        // T6：diag 随副本自配（游戏侧 UNVERIFIED 探针腿 qclVerifyTimeout→qclProbe 需要）
        if ("on".equals(cfg.get("diag"))) setDiag(true);
        if (logPath != null && !logPath.isEmpty()) {
            logFile = new File(logPath);
            File dir = logFile.getParentFile();
            if (dir != null) dir.mkdirs();
            final File f = logFile;
            Thread t = new Thread(new Runnable() {
                public void run() {
                    while (!disabled) {
                        if (logSuppressed) return; // T6：本份被绑定降级=文件归属交棒，线程自杀
                        sleep(1500);
                        try { snapshot(f); } catch (Throwable e) { /* 遥测失败不崩游戏 */ }
                        try { qclVerifyTimeout(); } catch (Throwable e) { }
                    }
                    try { snapshot(f); } catch (Throwable e) { }
                }
            }, "L10N-flusher");
            t.setDaemon(true);
            t.start();
            Runtime.getRuntime().addShutdownHook(new Thread(new Runnable() {
                public void run() { try { snapshot(f); } catch (Throwable e) { } }
            }, "L10N-flush-shutdown"));
        }
        System.out.println("L10N|premain|mode=" + mode + "|entries=" + m.size());
    }

    /** T6（案卷㉝案③正解）：首次 FR 命中时由 FrTransformer 以定义 loader 调用（幂等）。
     *  解析出不同副本 → 历史转发 + 反射 init 游戏侧（词典/flusher/shutdown hook/探针全在
     *  钩子实际调用的那份）+ 本份 logSuppressed 降级；同一份（桌面链）→ no-op。
     *  任何异常 = 本份继续（premain 已 init，流照常），只记账不崩。 */
    static synchronized void bindLoader(ClassLoader l) {
        if (bound) return;
        bound = true;
        try {
            Class<?> c = Class.forName("com.legacymc.l10n.L10n", true, l);
            if (c == L10n.class) return; // 同一份：premain init 的就是钩子目标副本
            // 转发面=emit（收全行，含前缀）；绑 banner 会双 "L10N|" 前缀
            java.lang.reflect.Method mBanner = c.getDeclaredMethod("emit", String.class);
            mBanner.setAccessible(true);
            for (String b : new ArrayList<String>(BANNER)) mBanner.invoke(null, b); // premain 历史先进游戏侧流
            java.lang.reflect.Method mInit = c.getDeclaredMethod("init", Map.class);
            mInit.setAccessible(true);
            mInit.invoke(null, stashedCfg); // 词典/flusher/log 归属游戏侧副本
            java.lang.reflect.Method mInst = c.getDeclaredMethod("setInstrumentation",
                    java.lang.instrument.Instrumentation.class);
            mInst.setAccessible(true);
            mInst.invoke(null, inst); // T5 探针腿（qclProbe 需 inst）随副本交接
            java.lang.reflect.Method mQc = c.getDeclaredMethod("qclCompatible", String.class, String.class);
            mQc.setAccessible(true);
            java.lang.reflect.Method mFatal = c.getDeclaredMethod("fatal", String.class, Throwable.class);
            mFatal.setAccessible(true);
            peerBanner = mBanner; peerQclCompat = mQc; peerFatal = mFatal;
            peer = c;
            logSuppressed = true; // 本份文件腿下线（同一 log= 归游戏侧 flusher，防双写竞争）
            // T8（案卷㉞ 发现C）：字形腿双副本交棒——FR_INFO 镜像登记 + GlyphEngine
            // 态（enabled/agentJar）交接。缺此腿=游戏侧 GlyphEngine 读空表抛 "no FrInfo"
            // → fatal 永久停用+渲染核已换 = 全屏文字消失（QCL b1.7.3/a1.2.0_02 实锤）。
            FrTransformer.mirrorLoader(l);
            glyphHandoff(l);
            banner("T6|bound|loader=" + l);
        } catch (Throwable t) {
            banner("T6|bind-fail|" + t + "|fallback=premain-copy");
        }
    }

    /** T8（案卷㉞ 发现C）：GlyphEngine 游戏侧副本态交接——premain 的
     *  setEnabled/setAgentJar 只落系统侧；游戏侧 openRes 靠 agentJar 走内嵌 unifont
     *  页优先查找序，enabled 一并交接保一致（现游戏侧无运行时读面，防漂移）。
     *  boolean/JarFile=boot 类，跨界传递安全。 */
    private static void glyphHandoff(ClassLoader l) {
        try {
            Class<?> ge = Class.forName("com.legacymc.l10n.GlyphEngine", true, l);
            if (ge == GlyphEngine.class) return; // 桌面链同副本：no-op
            java.lang.reflect.Method se = ge.getDeclaredMethod("setEnabled", boolean.class);
            se.setAccessible(true);
            se.invoke(null, GlyphEngine.isEnabled());
            java.util.jar.JarFile aj = GlyphEngine.agentJar();
            if (aj != null) {
                java.lang.reflect.Method sa = ge.getDeclaredMethod("setAgentJar", java.util.jar.JarFile.class);
                sa.setAccessible(true);
                sa.invoke(null, aj);
            }
        } catch (Throwable t) {
            banner("T8|glyph-handoff-fail|" + t);
        }
    }

    static void recordFr(String cls, String drawA, String drawB, String width, String split,
            boolean glyph, FrTransformer.Shape shape, String profile) {
        String line = "L10N|FR|" + cls.replace('/', '.') + "|profile=" + profile
                + "|draw=" + drawA + "/" + drawB
                + "|width=" + width + (split == null ? "" : "|split=" + split)
                + (glyph ? "|glyph=tex:" + shape.coreTex + ",buf:" + shape.bufName
                        + ",base:" + shape.coreBase() + ",widths:" + shape.intTableName
                        + ",charset:" + (shape.charsetName != null
                                ? shape.charsetOwner + "." + shape.charsetName
                                : (shape.fmtAmp && !shape.fmtSection) ? "amp-direct" : "inline")
                        + ",uploader:" + (shape.uploaderOwner == null ? "self"
                                : shape.uploaderOwner + "." + shape.uploaderName)
                        + (shape.coreTexToggle ? ",texToggle=1" : "") // ㉒ 开关腿活证
                        : "|glyph=off");
        emit(line); // T6：FR 记账行走转发面（recordFr 由系统侧 transform 调用）
    }

    /** v0.2.3 uni 裁决（案卷㉜十面批扩列）：拉丁面=fr/de/es/pt+it/pl/nl/tr/vi/cs/sv/da
     *  （前缀判）；非拉丁（zh 族/ru/ja/ko/th/uk/el）=native-ascii。 */
    private static boolean isLatinFace(String lang) {
        return lang.startsWith("fr") || lang.startsWith("de")
                || lang.startsWith("es") || lang.startsWith("pt")
                || lang.startsWith("it") || lang.startsWith("pl")
                || lang.startsWith("nl") || lang.startsWith("tr")
                || lang.startsWith("vi") || lang.startsWith("cs")
                || lang.startsWith("sv") || lang.startsWith("da");
    }

    /** Unicode 强制腿（Phase 2 裁决 2026-12-10，对位原版 forceUnicodeFont 遗制）：
     *  开=打印字符（含 ASCII）全走 unifont 65536 直索引腿，风格统一零缺字；
     *  关=ASCII 走原生 charset/直索引腿。自动态：非 zh 语言默认强制（欧语变音符
     *  混风格/CP437 逐带差异规避），zh 默认不强制（用户实屏验收观感保持）。
     *  参数键 uni=force/on 显式开、uni=off 显式关，覆盖自动判。 */
    private static volatile boolean uniForce;
    public static boolean uniForce() { return uniForce; }

    /** 诊断遥测门（发版纪律 2026-12-10：v0.1.0 泄漏调试行实锤——㉒ 诊断腿/页上传账
     *  默认静默，agent 参数 `diag=on` 显式开启；启动 banner 不受门（用户校验注入用）。 */
    private static volatile boolean diag;
    static void setDiag(boolean v) { diag = v; if (v) banner("diag=on"); }
    public static boolean diag() { return diag; }

    /** premain 字表探针判得第三方 CJK 字体补丁在场（注册序"补丁件后跑"侧的 Present 兜底）。 */
    static void setFontPatchSuspected(int cjkChars) {
        fontPatchSuspected = true;
        banner("QCL|PRESENT@premain(font.txt cjk=" + cjkChars + ")|action=glyph-suppress");
    }

    static boolean fontPatchSuspected() { return fontPatchSuspected; }

    /** Present+Compatible：QCL 字体腿在场且 FR 形状命中→本件只织词典腿；武装首调用转正。
     *  T6：Verified 武装腿必须落在钩子实际调用的副本（否则 CALLS 在游戏侧、
     *  pendingVerify 在系统侧=VERIFIED/UNVERIFIED 判决双哑）。 */
    static void qclCompatible(String cls, String via) {
        Class<?> p = peer;
        java.lang.reflect.Method m = peerQclCompat;
        if (p != null && m != null) {
            try { m.invoke(null, cls, via); return; } catch (Throwable ignore) { }
        }
        qclPendingVerify = true;
        qclVerifyDeadline = System.currentTimeMillis() + 30000;
        banner("QCL|PRESENT@" + cls.replace('/', '.') + "|" + via + "|COMPATIBLE|action=dict-only");
    }

    /** 注册序危害自证（Q2 负对照钉）：Compatible 织成但 30s 无调用=钩被后跑的全量替换件吞了。 */
    private static void qclVerifyTimeout() {
        if (!qclPendingVerify || System.currentTimeMillis() < qclVerifyDeadline) return;
        qclPendingVerify = false;
        banner("QCL|UNVERIFIED|dict-calls=0@30s|suspect=hooks-overwritten-by-later-transformer"
                + "|fix=list-this-agent-AFTER-font-agent-on-cmdline");
        if (diag) qclProbe();
    }

    /** T5 探针（案卷㉝案③定罪腿，diag=on 才跑）：①全 loaded 类扫 (String,III)V 方法面
     *  持有者+各自 loader；②Minecraft.fontRenderer 运行时实际类（字段类型反查）。 */
    private static void qclProbe() {
        try {
            java.lang.instrument.Instrumentation i = inst;
            if (i == null) { banner("DIAG|probe|no-inst"); return; }
            int shown = 0;
            Class<?> mc = null;
            for (Class<?> c : i.getAllLoadedClasses()) {
                String n = c.getName();
                if (n.equals("net.minecraft.client.Minecraft")) mc = c;
                if (!n.startsWith("net.minecraft.")) continue;
                try {
                    java.lang.reflect.Method[] ms = c.getDeclaredMethods();
                    for (java.lang.reflect.Method m : ms) {
                        Class<?>[] p = m.getParameterTypes();
                        if (p.length == 4 && p[0] == String.class && p[1] == Integer.TYPE
                                && p[2] == Integer.TYPE && p[3] == Integer.TYPE
                                && m.getReturnType() == Void.TYPE) {
                            banner("DIAG|draw4|" + n + "#" + m.getName()
                                    + "|loader=" + c.getClassLoader());
                            if (++shown >= 8) break;
                        }
                    }
                } catch (Throwable ignore) { /* 反射面异常=跳过该类 */ }
            }
            banner("DIAG|probe|draw4-shown=" + shown);
            if (mc != null) {
                try {
                    for (java.lang.reflect.Field f : mc.getDeclaredFields()) {
                        Class<?> t = f.getType();
                        if (t.getName().startsWith("net.minecraft.")) {
                            banner("DIAG|mc-field|" + f.getName() + ":" + t.getName()
                                    + "|loader=" + t.getClassLoader());
                        }
                    }
                } catch (Throwable f2) { banner("DIAG|mc-field|err=" + f2); }
            } else {
                banner("DIAG|mc-field|net.minecraft.client.Minecraft not loaded");
            }
        } catch (Throwable t) {
            banner("DIAG|probe|err=" + t);
        }
    }

    /** T2 桩记账入口（QclFix 织出的 ()V 桩跨包静态调用，必须 public）。 */
    public static void qclfixStub(String msg) { banner(msg); }

    /** 进出口字节 md5（T5③：对比 jar 原始值，判定运行时改写）。 */
    static String md5(byte[] b) {
        try {
            byte[] d = java.security.MessageDigest.getInstance("MD5").digest(b);
            StringBuilder sb = new StringBuilder();
            for (int i = 0; i < 6; i++) {
                sb.append(Character.forDigit((d[i] >> 4) & 0xF, 16));
                sb.append(Character.forDigit(d[i] & 0xF, 16));
            }
            return sb.toString();
        } catch (Throwable t) { return "?"; }
    }

    private static volatile java.lang.instrument.Instrumentation inst;
    static void setInstrumentation(java.lang.instrument.Instrumentation v) { inst = v; }

    private static synchronized void verifyQcl() {
        if (!qclPendingVerify) return;
        qclPendingVerify = false;
        banner("QCL|VERIFIED|dict-leg-live-on-patched-FR|calls=" + CALLS.get());
    }

    static void banner(String msg) {
        emit("L10N|" + msg);
    }

    /** T6：绑定后诊断行单向下注游戏侧副本（其 BANNER+stdout+文件腿全活），
     *  本份不再留副本（省内存+防双份 stdout 重复）；peer 写失败=退化本地。 */
    private static void emit(String line) {
        java.lang.reflect.Method pb = peerBanner;
        if (pb != null) {
            try { pb.invoke(null, line); return; } catch (Throwable ignore) { }
        }
        BANNER.add(line);
        System.out.println(line);
    }

    static boolean isDisabled() { return disabled; }

    /** fail-open：任何异常=永久停用，回退纯英文，System.err 一行。
     *  T6：系统侧 transform 炸=游戏侧钩子同步停用（双侧同退纯英文）。 */
    static void fatal(String where, Throwable t) {
        Class<?> p = peer;
        java.lang.reflect.Method m = peerFatal;
        if (p != null && m != null) { try { m.invoke(null, where, t); } catch (Throwable ignore) { } }
        if (!disabled) {
            disabled = true;
            System.err.println("L10N|DISABLED@" + where + ": " + t);
        }
    }

    /** 段译兜底：唯一 miss 串记忆化（""=负缓存"无段可译"，活证主成本面）。缓存满 8192=停写不扫描降级。 */
    private static String segTranslate(String s) {
        String c = SEG_CACHE.get(s);
        if (c != null) return c.length() == 0 ? null : c;
        String r = null;
        int sep = s.indexOf(": ");
        if (sep > 0) { // 规则1：前缀标签锚定；值半=精确键时同译（1b，案卷⑧用户拍板"先看行为"）
            // 冒号变体（活跑批 pre6 实见）：词典键自身可含冒号（"Game Mode:"→"游戏模式:"），
            // 无冒号 label 查不到→按 label+":" 重查；值已含冒号则输出直拼（不重复冒号）。
            String label = s.substring(0, sep);
            String t = dict.get(label);
            boolean colonInKey = false;
            if (t == null) {
                t = dict.get(label + ":");
                colonInKey = t != null;
            }
            if (t != null) {
                String rest = s.substring(sep + 2);
                String tv = dict.get(rest);
                if (colonInKey) r = tv != null ? t + " " + tv : t + " " + rest;
                else r = tv != null ? t + ": " + tv : t + ": " + rest;
            }
        }
        if (r == null && (sep > 0 || s.indexOf(" (") > 0 || s.indexOf(", ") > 0 || s.indexOf("' ") > 0)) { // 规则2：值段最长键（引号名融合式=删世界警告 b1.0 实锤）
            String[][] keys = SEG_KEYS;
            for (int k = 0; k < keys.length; k++) {
                int at = findBounded(s, keys[k][0]);
                if (at >= 0) {
                    r = s.substring(0, at) + keys[k][1] + s.substring(at + keys[k][0].length());
                    break;
                }
            }
        }
        if (SEG_CACHE.size() <= 8192) { // 编辑态串无界：满额停写（仍扫描，量有界=按键速率）
            SEG_CACHE.putIfAbsent(s, r == null ? "" : r);
            if (r != null) SEG_OUTS.putIfAbsent(r, Boolean.TRUE);
        }
        return r;
    }

    /** 模板串拆段：%s/%d/%f=顺序编号，%N$s 系=显式编号。返 [String[] 字面段, int[] 编号序]；
     *  0 占位或 >2 占位=不支持（返 null）。 */
    private static Object[] parseTpl(String tpl) {
        List<String> segs = new ArrayList<String>();
        List<Integer> nums = new ArrayList<Integer>();
        int seq = 0, i = 0;
        StringBuilder cur = new StringBuilder();
        while (i < tpl.length()) {
            char c = tpl.charAt(i);
            if (c == '%' && i + 1 < tpl.length()) {
                int j = i + 1, num = 0;
                while (j < tpl.length() && Character.isDigit(tpl.charAt(j))) { num = num * 10 + (tpl.charAt(j) - '0'); j++; }
                boolean numbered = num > 0;
                if (j < tpl.length() && tpl.charAt(j) == '$') j++;
                if (j < tpl.length() && (tpl.charAt(j) == 's' || tpl.charAt(j) == 'd' || tpl.charAt(j) == 'f')) {
                    if (numbered) nums.add(num);
                    else { seq++; nums.add(seq); }
                    segs.add(cur.toString());
                    cur.setLength(0);
                    i = j + 1;
                    continue;
                }
            }
            cur.append(c);
            i++;
        }
        segs.add(cur.toString());
        if (nums.isEmpty() || nums.size() > 2) return null;
        int[] na = new int[nums.size()];
        for (int k = 0; k < na.length; k++) na[k] = nums.get(k).intValue();
        return new Object[] { segs.toArray(new String[0]), na };
    }

    private static boolean sameNumSet(int[] a, int[] b) {
        if (a.length != b.length) return false;
        outer:
        for (int i = 0; i < a.length; i++) {
            for (int j = 0; j < b.length; j++) if (b[j] == a[i]) continue outer;
            return false;
        }
        return true;
    }

    /** translate 腿：唯一串记忆化（同 SEG 纪律，""=负缓存）；输出入 SEG_OUTS 透传面。 */
    private static String tplTranslate(String s) {
        String c = TPL_CACHE.get(s);
        if (c != null) return c.length() == 0 ? null : c;
        String r = null;
        try {
            r = tplMatch(s);
        } catch (Throwable e) {
            r = null; // 局部 fail-open：模板腿异常不触发整机停用，落回 SEG/MISS
        }
        if (TPL_CACHE.size() <= 8192) {
            TPL_CACHE.putIfAbsent(s, r == null ? "" : r);
            if (r != null) SEG_OUTS.putIfAbsent(r, Boolean.TRUE);
        }
        return r;
    }

    private static String tplMatch(String s) {
        TplRule[] rules = TPL_RULES;
        for (int k = 0; k < rules.length; k++) {
            TplRule r = rules[k];
            int n = r.nums.length;
            if (!s.startsWith(r.anchors[0])) continue;
            int pos = r.anchors[0].length();
            String[] caps = new String[n];
            boolean ok = true;
            for (int i = 0; i < n; i++) {
                String a = r.anchors[i + 1];
                int at = a.isEmpty() ? s.length() : s.indexOf(a, pos);
                if (at < 0) { ok = false; break; }
                caps[i] = s.substring(pos, at);
                if (caps[i].isEmpty() || caps[i].length() > 48) { ok = false; break; }
                pos = at + a.length();
            }
            if (!ok || pos != s.length()) continue;
            // 捕获 exact 查典；miss=透传（人名/数字/未收录名面 DNT 天然成立）
            String[] tc = new String[n];
            for (int i = 0; i < n; i++) {
                String t = dict.get(caps[i]);
                tc[i] = t != null ? t : caps[i];
            }
            StringBuilder out = new StringBuilder(r.outs[0]);
            for (int i = 0; i < n; i++) {
                int ci = -1;
                for (int j = 0; j < n; j++) if (r.nums[j] == r.ph[i]) { ci = j; break; }
                out.append(tc[ci]).append(r.outs[i + 1]);
            }
            String o = out.toString();
            if (!o.equals(s)) return o;
        }
        // 药水拼接腿（ItemPotion 硬编码 "Potion of "+效果名[+" II"]，无 lang 模板在场）
        // ㉓ 简繁双形：喷溅前缀随字形（简体=喷溅型 / 繁体=飛濺，26.x splash_potion.effect 词系）。
        int cut = -1;
        if (s.startsWith("Potion of ")) cut = 10;
        else if (s.startsWith("Splash Potion of ")) cut = 17;
        if (cut > 0) {
            String base = s.substring(cut);
            String lvl = "";
            if (base.endsWith(" II")) { lvl = " II"; base = base.substring(0, base.length() - 3); }
            String[] al = POTION_ALIAS.get(base);
            if (al != null) {
                boolean splash = cut == 17;
                // ㉛ lzh 词系=中缀：X噴劑（26.x splash_potion.effect 值形 力噴劑/抗火噴劑）
                if (splash && "劑".equals(al[1])) return al[0] + "噴" + al[1] + lvl;
                String pfx = !splash ? "" : ("藥水".equals(al[1]) ? "飛濺" : "喷溅型");
                return pfx + al[0] + al[1] + lvl;
            }
        }
        return null;
    }

    /** 词边界匹配：前后非字母数字（串界=界）。 */
    private static int findBounded(String s, String key) {
        int at = -1;
        while ((at = s.indexOf(key, at + 1)) >= 0) {
            if (at > 0 && Character.isLetterOrDigit(s.charAt(at - 1))) continue;
            int end = at + key.length();
            if (end < s.length() && Character.isLetterOrDigit(s.charAt(end))) continue;
            return at;
        }
        return -1;
    }

    private static void bump(ConcurrentHashMap<String, AtomicLong> map, String s) {
        AtomicLong a = map.get(s);
        if (a == null) {
            a = new AtomicLong();
            AtomicLong prev = map.putIfAbsent(s, a);
            if (prev != null) a = prev;
        }
        a.incrementAndGet();
    }

    private static void sleep(long ms) {
        try { Thread.sleep(ms); } catch (InterruptedException e) { }
    }

    private static synchronized void snapshot(File f) throws Exception {
        if (logSuppressed) return; // T6：绑定后本份不再写文件（游戏侧 flusher 接管同一 log=）
        Writer w = new OutputStreamWriter(new FileOutputStream(f), Charset.forName("UTF-8"));
        try {
            for (String b : BANNER) { w.write(b); w.write("\n"); }
            long hc = 0, mc = 0, sc = 0, tpc = 0;
            for (AtomicLong a : HITS.values()) hc += a.get();
            for (AtomicLong a : MISSES.values()) mc += a.get();
            for (AtomicLong a : SEGS.values()) sc += a.get();
            for (AtomicLong a : TPLS.values()) tpc += a.get();
            w.write("L10N|STAT|calls=" + CALLS.get() + "|hits=" + hc + "|misses=" + mc
                    + "|distinct-hit=" + HITS.size() + "|distinct-miss=" + MISSES.size()
                    + "|seg=" + sc + "|distinct-seg=" + SEGS.size()
                    + "|tpl=" + tpc + "|distinct-tpl=" + TPLS.size() + "\n");
            dump(w, "HIT", HITS);
            dump(w, "MISS", MISSES);
            dump(w, "SEG", SEGS);
            dump(w, "TPL", TPLS);
        } finally {
            w.close();
        }
    }

    private static void dump(Writer w, String tag, Map<String, AtomicLong> m) throws Exception {
        List<Map.Entry<String, AtomicLong>> es = new ArrayList<Map.Entry<String, AtomicLong>>(m.entrySet());
        Collections.sort(es, new Comparator<Map.Entry<String, AtomicLong>>() {
            public int compare(Map.Entry<String, AtomicLong> a, Map.Entry<String, AtomicLong> b) {
                return Long.compare(b.getValue().get(), a.getValue().get());
            }
        });
        for (Map.Entry<String, AtomicLong> e : es) {
            w.write("L10N|" + tag + "|" + e.getValue().get() + "|" + e.getKey().replace('\n', ' ').replace('\r', ' ') + "\n");
        }
    }

    private L10n() {
    }
}
