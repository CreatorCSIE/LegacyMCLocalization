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
 *   L10N|STAT|calls=..|hits=..|misses=..|distinct=..
 *   L10N|HIT|<count>|<en>
 *   L10N|MISS|<count>|<observed>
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
            bump(MISSES, s);
            return s;
        } catch (Throwable e) {
            fatal("hook", e);
            return s;
        }
    }

    static void init(Map<String, String> cfg) throws Exception {
        mode = cfg.get("mode") == null ? "shadow" : cfg.get("mode");
        String dictPath = cfg.get("dict");
        String logPath = cfg.get("log");
        if (dictPath == null || dictPath.isEmpty()) throw new IllegalArgumentException("dict= missing");
        Map<String, String> m = new HashMap<String, String>();
        BufferedReader r = new BufferedReader(
                new InputStreamReader(Files.newInputStream(new File(dictPath).toPath()), Charset.forName("UTF-8")));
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
        BANNER.add("L10N|BANNER|mode=" + mode + "|dict=" + new File(dictPath).getAbsolutePath()
                + "|entries=" + m.size()
                + "|version=" + System.getProperty("lf.version", "?")
                + "|java=" + System.getProperty("java.version"));
        if (logPath != null && !logPath.isEmpty()) {
            logFile = new File(logPath);
            File dir = logFile.getParentFile();
            if (dir != null) dir.mkdirs();
            final File f = logFile;
            Thread t = new Thread(new Runnable() {
                public void run() {
                    while (!disabled) {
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

    static void recordFr(String cls, String drawA, String drawB, String width, String split,
            boolean glyph, FrTransformer.Shape shape, String profile) {
        String line = "L10N|FR|" + cls.replace('/', '.') + "|profile=" + profile
                + "|draw=" + drawA + "/" + drawB
                + "|width=" + width + (split == null ? "" : "|split=" + split)
                + (glyph ? "|glyph=tex:" + shape.coreTex + ",buf:" + shape.bufName
                        + ",base:" + shape.coreBase() + ",widths:" + shape.intTableName
                        + ",charset:" + shape.charsetOwner + "." + shape.charsetName
                        + ",uploader:" + shape.uploaderOwner + "." + shape.uploaderName
                        : "|glyph=off");
        BANNER.add(line);
        System.out.println(line);
    }

    /** premain 字表探针判得第三方 CJK 字体补丁在场（注册序"补丁件后跑"侧的 Present 兜底）。 */
    static void setFontPatchSuspected(int cjkChars) {
        fontPatchSuspected = true;
        banner("QCL|PRESENT@premain(font.txt cjk=" + cjkChars + ")|action=glyph-suppress");
    }

    static boolean fontPatchSuspected() { return fontPatchSuspected; }

    /** Present+Compatible：QCL 字体腿在场且 FR 形状命中→本件只织词典腿；武装首调用转正。 */
    static void qclCompatible(String cls, String via) {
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
    }

    private static synchronized void verifyQcl() {
        if (!qclPendingVerify) return;
        qclPendingVerify = false;
        banner("QCL|VERIFIED|dict-leg-live-on-patched-FR|calls=" + CALLS.get());
    }

    static void banner(String msg) {
        String line = "L10N|" + msg;
        BANNER.add(line);
        System.out.println(line);
    }

    static boolean isDisabled() { return disabled; }

    /** fail-open：任何异常=永久停用，回退纯英文，System.err 一行。 */
    static void fatal(String where, Throwable t) {
        if (!disabled) {
            disabled = true;
            System.err.println("L10N|DISABLED@" + where + ": " + t);
        }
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
        Writer w = new OutputStreamWriter(new FileOutputStream(f), Charset.forName("UTF-8"));
        try {
            for (String b : BANNER) { w.write(b); w.write("\n"); }
            long hc = 0, mc = 0;
            for (AtomicLong a : HITS.values()) hc += a.get();
            for (AtomicLong a : MISSES.values()) mc += a.get();
            w.write("L10N|STAT|calls=" + CALLS.get() + "|hits=" + hc + "|misses=" + mc
                    + "|distinct-hit=" + HITS.size() + "|distinct-miss=" + MISSES.size() + "\n");
            dump(w, "HIT", HITS);
            dump(w, "MISS", MISSES);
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
