package com.legacymc.l10n;

import java.lang.instrument.ClassFileTransformer;
import java.security.ProtectionDomain;
import java.util.HashSet;
import java.util.Map;
import java.util.Set;
import java.util.concurrent.ConcurrentHashMap;

import org.objectweb.asm.ClassReader;
import org.objectweb.asm.ClassVisitor;
import org.objectweb.asm.ClassWriter;
import org.objectweb.asm.FieldVisitor;
import org.objectweb.asm.MethodVisitor;
import org.objectweb.asm.Opcodes;

/**
 * FR 织入 transformer（案卷① 形状指纹，禁字母锚）：
 * 类级判据 = int[] 字段 + 2×public (String,III)V 绘制对 + public (String)I 宽度
 *          + (String,IIIZ)V 渲染核 + ldc "0123456789abcdef" 格式码表串。
 * 词典腿（案卷⑤ 冻结钩点）：drawStringWithShadow/drawString (String,III)V、
 *   getStringWidth (String)I、drawSplitString (String,IIII)V——方法头插
 *   ALOAD 1 / INVOKESTATIC L10n.hook / ASTORE 1（直链改写，帧不动）。
 * 字形腿（plan §7.2 backport，Phase 1 新增）：渲染核与宽法方法体整体替换为
 *   INVOKESTATIC GlyphEngine.render/width；替换前置条件=字段形状分析全绿：
 *   buf=唯一 IntBuffer 字段；tex=渲染核内紧邻 glBindTexture 的 int getfield；
 *   base=核内另一个 int getfield（唯一）；widths=唯一 int[] 字段；
 *   charset=核内喂给 String.indexOf(I) 的 getstatic String 字段，
 *   或内联 ldc 表常量（b1.0 系：startsWith " !\"#$" 且含 "0123456789:;<=>?@"，无表类）；
 *   uploader=ctor 内 invokevirtual (BufferedImage)I 的 owner.name，
 *   ji 形参槽位由 ctor desc 定位，ctor 在 super() 后注入 GlyphEngine.bind。
 *   任一判据缺失 → 只织词典腿（Beta 带 fail-open，原版渲染核原样保留）。
 * Amp 带联合门控（案卷⑱，GPT 裁决）：词典腿在 display-list 裸索引核上不安全——
 *   amp 形状命中但 Adapter（glyphReadyAmp 判据+资源在场）织不成 → 整类返回 null
 *   （翻译入口关闭保原文）；织成 → 渲染核+宽法双方法整体替换（不可拆单元），词典腿方放行。
 *   amp ctor 无 BufferedImage 上传腿（getTexture(String) 系）→ CtorBinder 自然跳过，
 *   CJK 页纹理走 GlyphEngine selfUpload 回退。
 * QCL 共存（plan §8.3/§8.4 三态）：字节含 /font/glyph_* 字面量=Present（QCL 字体腿已在，
 *   注册序=后注册者先织，我们看到补丁字节）→ 强制只织词典腿（Compatible，禁重复字体手术）；
 *   首调用转正 Verified 在 L10n.hook；premain 字表探针兜另一注册序侧（L10nAgent）。
 */
public final class FrTransformer implements ClassFileTransformer {

    private static final String FMT_TABLE = "0123456789abcdef";
    private static final String FACADE = "com/legacymc/l10n/L10n";
    private static final String ENGINE = "com/legacymc/l10n/GlyphEngine";

    /** 类名 → 形状分析结果（GlyphEngine 反射取字段用）。 */
    static final ConcurrentHashMap<String, FrInfo> FR_INFO = new ConcurrentHashMap<String, FrInfo>();

    // T8（案卷㉞ 发现C）：字形腿双副本交棒。FR_INFO.put 落系统侧静态表，但运行时被织入
    // FR 调用的是游戏侧 GlyphEngine 副本——它读本侧空表 → FrState 构造抛 "no FrInfo" →
    // GlyphEngine.width fatal=永久 fail-open 停用，而渲染核已整体替换+页未上传 →
    // 全屏文字消失（比不织更糟，b1.7.3+a1.2.0_02 两带实锤）。bindLoader 调 mirrorLoader
    // 解析游戏侧 FrTransformer$FrInfo/FR_INFO 持引用，每次 put 镜像重建一份。
    // FrInfo 字段=纯 String/boolean（String、原始类型均 boot 类），反射重建无类身份问题。
    // 桌面同副本（mirrorLoader 解析回同类）→ peerMap 恒 null = no-op 哨兵。
    private static volatile Map<String, Object> peerMap;
    private static volatile java.lang.reflect.Constructor<?> peerCtor;
    private static volatile java.lang.reflect.Field peerQuad, peerToggle;
    private static volatile boolean mirrorTried;

    /** T8：解析游戏侧副本的 FR_INFO 登记面（bindLoader 调用，幂等；失败只记账不崩）。 */
    static synchronized void mirrorLoader(ClassLoader l) {
        if (mirrorTried) return;
        mirrorTried = true;
        try {
            Class<?> ft = Class.forName("com.legacymc.l10n.FrTransformer", true, l);
            if (ft == FrTransformer.class) return; // 桌面链同副本：无交棒面
            java.lang.reflect.Field fm = ft.getDeclaredField("FR_INFO");
            fm.setAccessible(true);
            @SuppressWarnings("unchecked")
            Map<String, Object> map = (Map<String, Object>) fm.get(null);
            Class<?> fic = Class.forName("com.legacymc.l10n.FrTransformer$FrInfo", true, l);
            java.lang.reflect.Constructor<?> ctor = fic.getDeclaredConstructor(
                    String.class, String.class, String.class, String.class, String.class,
                    String.class, String.class, String.class, String.class, boolean.class);
            ctor.setAccessible(true);
            java.lang.reflect.Field q = fic.getDeclaredField("quad");
            q.setAccessible(true);
            java.lang.reflect.Field tg = fic.getDeclaredField("texToggle");
            tg.setAccessible(true);
            peerMap = map; peerCtor = ctor; peerQuad = q; peerToggle = tg;
            backfill(); // 兜底：bind 前已有登记项（异常时序）一并同步
            L10n.banner("T8|mirror|loader=" + l);
        } catch (Throwable t) {
            L10n.banner("T8|mirror-fail|" + t);
        }
    }

    /** T8：单条镜像（失败=游戏侧缺该条，记账；本侧织入照常）。 */
    static void mirrorPut(String name, FrInfo fi) {
        Map<String, Object> m = peerMap;
        if (m == null) return;
        try {
            Object pf = peerCtor.newInstance(fi.tex, fi.buf, fi.base, fi.widths, fi.charsetOwner,
                    fi.charsetName, fi.charsetInline, fi.uploaderOwner, fi.uploaderName, fi.amp);
            peerQuad.setBoolean(pf, fi.quad);
            peerToggle.setBoolean(pf, fi.texToggle);
            m.put(name, pf);
        } catch (Throwable t) {
            L10n.banner("T8|mirror-put-fail|" + name + "|" + t);
        }
    }

    private static void backfill() {
        for (Map.Entry<String, FrInfo> e : FR_INFO.entrySet()) mirrorPut(e.getKey(), e.getValue());
    }

    static final class FrInfo {
        final String tex, buf, base, widths, charsetOwner, charsetName, charsetInline,
                uploaderOwner, uploaderName;
        /** Amp Profile（案卷⑱）：Infdev 带 & 核——直索引 ASCII、无表腿、阴影不保 alpha。 */
        final boolean amp;
        /** Quad Profile（案卷㉑）：0.31-dev 带初代 Tessellator 逐字符全格 quad 核——
         *  无 display-list/IntBuffer 腿，纹理=128×128，pen 坐标累加。 */
        boolean quad;
        /** ㉒ 块字案修复：Classic 早期带核自管 texturing 开关腿——coreQuad 须复刻
         *  glEnable(核首)/glDisable(核末)，否则游戏关断窗口内画字=纯 glColor 实心块。 */
        boolean texToggle;

        FrInfo(String tex, String buf, String base, String widths,
               String charsetOwner, String charsetName, String charsetInline,
               String uploaderOwner, String uploaderName, boolean amp) {
            this.tex = tex; this.buf = buf; this.base = base; this.widths = widths;
            this.charsetOwner = charsetOwner; this.charsetName = charsetName;
            this.charsetInline = charsetInline;
            this.uploaderOwner = uploaderOwner; this.uploaderName = uploaderName;
            this.amp = amp;
        }
    }

    public byte[] transform(ClassLoader loader, String name, Class<?> beingRedefined,
            ProtectionDomain pd, byte[] buf) {
        if (L10n.isDisabled() || loader == null || name == null) return null;
        if (name.startsWith("com/legacymc/") || name.startsWith("java/") || name.startsWith("javax/")
                || name.startsWith("sun/") || name.startsWith("org/") || name.startsWith("net/minecraft/redstone")) {
            return null;
        }
        try {
            Shape shape = new Shape();
            new ClassReader(buf).accept(shape, 0);
            // T5③ 探针（案卷㉝案③）：diag 下凡 draw-pair 候选类记入口字节 md5，
            // 对比 jar 原始值即判"运行时字节≠jar 字节"（QCL javassist 改写定罪腿）。
            if (L10n.diag() && (shape.drawPair > 0 || shape.width)) {
                L10n.banner("DIAG|bytes|" + name + "|md5in=" + L10n.md5(buf)
                        + "|draw=" + shape.drawPair + "|w=" + shape.width);
            }
            if (!shape.isFr()) {
                if (System.getProperty("l10n.debug") != null) {
                    L10n.banner("shape-miss|" + name + "|intTbl=" + shape.intTable + "|intCnt=" + shape.intTableCount
                            + "|buf=" + shape.bufCount + "|draw=" + shape.drawPair
                            + "|w=" + shape.width + "|core=" + shape.core + "|tbl=" + shape.fmtTable);
                }
                return null;
            }
            // 幂等（plan §8.4）：字节已引用本件门面=已织入过（重转换/双注册场景）→ 跳过防双钩双译
            if (shape.woven) {
                L10n.banner("already-woven skip=" + name.replace('/', '.'));
                return null;
            }
            // T6（案卷㉝案③正解，织前必绑）：词典/计数/日志绑到定义 loader 实际解析的
            // L10n 副本——QCL LaunchClassLoader 子优先从泄漏的 agent jar 复制第二份，
            // 钩子全打在那份空副本上（案③ calls=0 根因）；桌面纯 LW 链解析回同一份=no-op。
            L10n.bindLoader(loader);
            // 兼容 profile（plan §4.2/§6.7）：渲染核引导符探测定带。
            // Amp 带（Classic/Infdev，&=38）接线史（案卷⑰→⑱）：
            // 首试只织词典腿实锤崩溃（2010-12-07 前批 inf-20100327 局）——译文 CJK 直灌原版核
            // → display-list 裸 char 索引 AIOOBE(35831)（renderString `fontDisplayLists + c[i]`、
            // getStringWidth `charWidth[c]` 均无掩码；实 jar javap 对榫：bipush 38×2、无 167、
            // glGenLists(288)、唯一 int[]/IntBuffer 字段）。
            // GPT 裁决（案卷⑱架构前置）：翻译 Hook 安全性不能脱离目标版原生渲染输入域判定——
            // amp 带采用联合门控：Adapter（渲染核+宽法双方法整体替换，GlyphEngine Amp Profile）
            // 织不成 → 翻译入口整体关闭保原文；织成 → 绘制/字宽统一走新引擎，词典腿方放行。
            boolean ampBand = shape.fmtAmp && !shape.fmtSection;
            boolean qcl = shape.qcl || L10n.fontPatchSuspected();
            // 案卷㉑：amp 带内再分 display-list 形制（⑱）与 0.31-dev quad 形制（无 IntBuffer 腿）。
            boolean quadBand = ampBand && shape.glyphReadyQuad();
            if (System.getProperty("l10n.debug") != null && shape.isFr()) {
                L10n.banner("shape|" + name + "|amp=" + ampBand + "|quad=" + quadBand
                        + "|readyAmp=" + shape.glyphReadyAmp() + "|qcl=" + qcl);
            }
            if (ampBand && !(GlyphEngine.isEnabled() && (shape.glyphReadyAmp() || quadBand) && !qcl)) {
                L10n.banner("PROFILE|" + name.replace('/', '.')
                        + "|band=amp(Classic/Infdev)|action=gated|reason=adapter-unweavable"
                        + (qcl ? "|qcl=present" : "")
                        + (GlyphEngine.isEnabled() ? "" : "|glyph-res=absent")
                        + "|shape=partial");
                return null;
            }
            // QCL 三态（plan §8.3）Present+Compatible：字节含 QCL 字体字面量（或 premain 字表探针
            // 疑有第三方字体补丁）且 FR 形状照常命中（案卷④ 双钩×QCL 正交实锤）→ 只织词典腿，
            // 字形腿抑制（§8.4 禁重复字体手术/禁无谓替换 QCL 件）；首调用时转正 Verified（L10n.hook）。
            if (qcl && !ampBand) L10n.qclCompatible(name, shape.qcl ? "bytes" : "premain-probe");
            String profile = (quadBand ? "dev31-quad" : ampBand ? "infdev-&" : shape.fmtSection ? "beta-§" : "unknown")
                    + (qcl ? "+qcl" : "");
            boolean glyph = GlyphEngine.isEnabled()
                    && (ampBand || (shape.fmtSection && shape.glyphReady())) && !qcl;
            ClassWriter cw = new ClassWriter(null, ClassWriter.COMPUTE_MAXS);
            HookWeaver hw = new HookWeaver(cw, name, shape, glyph);
            new ClassReader(buf).accept(hw, 0);
            if (glyph) {
                FrInfo fi = shape.frInfo();
                FR_INFO.put(name, fi);
                mirrorPut(name, fi); // T8（案卷㉞ 发现C）：镜像进游戏侧副本注册表
            }
            L10n.recordFr(name, hw.drawA, hw.drawB, hw.width, hw.split, glyph, shape, profile);
            return cw.toByteArray();
        } catch (Throwable t) {
            L10n.fatal("transform:" + name, t);
            return null;
        }
    }

    /** 第一遍：形状探测 + 字形腿字段分析。 */
    static final class Shape extends ClassVisitor {
        boolean intTable;
        int intTableCount;
        String intTableName;
        int drawPair;
        boolean width;
        boolean core;
        boolean fmtTable;
        String coreName;
        // 字形腿分析
        int bufCount;
        String bufName;
        final Set<String> coreIntFields = new HashSet<String>();
        String coreTex;
        String coreBaseAmbiguous;
        String charsetOwner, charsetName;
        String charsetInline; // b1.0 系：字符表为核内 ldc 常量（案卷① b1.0 卷§2.5），无表类
        String uploaderOwner, uploaderName;
        String ctorDesc;
        private String lastGetfieldI;
        private String lastGetstaticStrOwner, lastGetstaticStrName;
        // profile/幂等探测
        boolean woven;
        boolean fmtSection; // 核内 SIPUSH 167（§-带：Beta/RC）
        boolean fmtAmp;     // 核内 BIPUSH 38（&-带：Classic/Infdev）
        /** ㉒ 块字案：核内 glEnable(GL_TEXTURE_2D) 开关腿在场（早期 Classic 带 c0.0.x~c0.30 独有，
         *  fr-c022/c030-javap 对榫；0202 核零 enable 腿=fr-0202-javap 实扫核实）。 */
        boolean coreTexToggle;
        boolean qcl;        // QCL Present：字节含 /font/glyph_* 资源字面量（案卷④ C2 反汇编实锤，混淆无关）

        Shape() { super(Opcodes.ASM9); }

        public FieldVisitor visitField(int acc, String name, String desc, String sig, Object val) {
            if ("[I".equals(desc)) { intTable = true; intTableCount++; intTableName = name; }
            if ("Ljava/nio/IntBuffer;".equals(desc)) { bufCount++; bufName = name; }
            return null;
        }

        public MethodVisitor visitMethod(int acc, String name, String desc, String sig, String[] ex) {
            boolean pub = (acc & Opcodes.ACC_PUBLIC) != 0;
            if (pub && "(Ljava/lang/String;III)V".equals(desc)) drawPair++;
            if (pub && "(Ljava/lang/String;)I".equals(desc)) width = true;
            if ("(Ljava/lang/String;IIIZ)V".equals(desc)) { core = true; coreName = name; return new CoreScan(); }
            if ("<init>".equals(name)) { ctorDesc = desc; return new CtorScan(); }
            return new Scan();
        }

        /** 通用面：幂等标记 + 格式码表 ldc。 */
        class Scan extends MethodVisitor {
            Scan() { super(Opcodes.ASM9); }

            void noteInvoke(int op, String owner) {
                if (op == Opcodes.INVOKESTATIC
                        && (owner.equals(FACADE) || owner.equals(ENGINE))) woven = true;
            }

            public void visitLdcInsn(Object cst) {
                if (FMT_TABLE.equals(cst)) fmtTable = true;
                else if (cst instanceof String && ((String) cst).startsWith("/font/glyph_")) qcl = true;
            }

            public void visitMethodInsn(int op, String owner, String name, String desc, boolean itf) {
                noteInvoke(op, owner);
            }
        }

        /** ㉒ 自纠⑤（12a_03 缺面案，用户点名）：drawPair>=2 系 beta/indev 双 public 画腿形制外推——
         *  早期件（c0.0.12a_03 e.a 实证）shadow 腿缺席=单 public 画方法，双判据整类漏检=翻译面全缺
         *  （活跑 calls=0 三度、屏上有字）。五腿组合（intTable+width+core+fmtTable+draw>=1）已 FR-特异，
         *  放宽至 >=1 无误阳面。 */
        boolean isFr() { return intTable && drawPair >= 1 && width && core && fmtTable; }

        /** 字形腿织入前置：五项字段全钉 + 唯一 int[]/IntBuffer 字段。 */
        boolean glyphReady() {
            return core && coreTex != null && coreBase() != null && bufCount == 1 && bufName != null
                    && intTable && intTableCount == 1 && (charsetName != null || charsetInline != null);
        }

        /** Amp Adapter 织入前置（案卷⑱）：同 glyphReady 但去字符表面——
         *  直索引核无表腿（charset indexOf 面是 Beta 专属），其余字段判据一致。 */
        boolean glyphReadyAmp() {
            return core && coreTex != null && coreBase() != null && bufCount == 1 && bufName != null
                    && intTable && intTableCount == 1;
        }

        String coreBase() {
            if (coreTex == null || coreIntFields.isEmpty()) return null;
            String found = null;
            for (String f : coreIntFields) if (!f.equals(coreTex)) { if (found != null) return null; found = f; }
            return found;
        }

        /** ctor desc 里 uploader 类型形参的槽位（this=0，long/double 不在此形状出现）。 */
        int jiSlot() {
            if (ctorDesc == null || uploaderOwner == null) return -1;
            String want = "L" + uploaderOwner + ";";
            int close = ctorDesc.indexOf(')');
            if (close < 0) return -1;
            int slot = 1;
            int i = 1; // 跳过 '('
            while (i < close) {
                char c = ctorDesc.charAt(i);
                if (c == 'L') {
                    int end = ctorDesc.indexOf(';', i);
                    if (end < 0 || end > close) return -1;
                    if (ctorDesc.substring(i, end + 1).equals(want)) return slot;
                    slot++;
                    i = end + 1;
                } else if (c == '[') {
                    int j = i;
                    while (j < close && ctorDesc.charAt(j) == '[') j++;
                    if (j >= close) return -1;
                    if (ctorDesc.charAt(j) == 'L') {
                        int end = ctorDesc.indexOf(';', j);
                        if (end < 0 || end > close) return -1;
                        i = end + 1;
                    } else if ("BCDFIS".indexOf(ctorDesc.charAt(j)) >= 0) {
                        i = j + 1;
                    } else {
                        return -1;
                    }
                    slot++;
                } else if ("BCDFIS".indexOf(c) >= 0) {
                    slot++;
                    i++;
                } else { // J/D 占双槽——本形状不应出现，保守放弃
                    return -1;
                }
            }
            return -1;
        }

        FrInfo frInfo() {
            FrInfo fi = new FrInfo(coreTex, bufName, coreBase(), intTableName, charsetOwner, charsetName,
                    charsetInline, uploaderOwner, uploaderName, fmtAmp && !fmtSection);
            if (fi.amp && bufCount == 0) {
                fi.quad = true; // 0.31-dev quad 核（案卷㉑）：amp 带无批处理腿
                fi.texToggle = coreTexToggle; // ㉒：早期 Classic 带开关腿形状判据
            }
            return fi;
        }

        /** Quad Adapter 织入前置（案卷㉑）：amp 带+**无** IntBuffer+唯一 int[]+核内纹理字段钉死
         *  （0202 javap：bind 前最后 getfield int=纹理 ID 槽，无 base 腿）。
         *  注：b1.0 内联表类同有 charsetInline 字段——须排除，防 beta 带误路由 quad 分派。 */
        boolean glyphReadyQuad() {
            return core && coreTex != null && bufCount == 0 && charsetName == null
                    && intTable && intTableCount == 1;
        }

        /** 渲染核扫描：tex/buf/charset 钉位 + 格式码表 ldc + §/& 引导符定带。 */
        final class CoreScan extends Scan {

            boolean tex2dPending;

            public void visitLdcInsn(Object cst) {
                super.visitLdcInsn(cst);
                // 内联字符表捕获（b1.0 系无 getstatic 表类，表=核内 ldc 常量）
                if (charsetName == null && charsetInline == null && cst instanceof String) {
                    String s = (String) cst;
                    if (s.startsWith(" !\"#$") && s.indexOf("0123456789:;<=>?@") >= 0) charsetInline = s;
                }
            }

            public void visitIntInsn(int op, int val) {
                if (op == Opcodes.SIPUSH && val == 167) fmtSection = true;
                if (op == Opcodes.BIPUSH && val == 38) fmtAmp = true;
                tex2dPending = op == Opcodes.SIPUSH && val == 3553; // ㉒ 开关腿判据：SIPUSH 3553 紧邻 glEnable
            }

            public void visitFieldInsn(int op, String owner, String name, String desc) {
                tex2dPending = false; // 非紧邻序列作废
                if (op == Opcodes.GETFIELD && owner.equals(ctorOwner())) {
                    if ("I".equals(desc)) { lastGetfieldI = name; coreIntFields.add(name); }
                    else if ("Ljava/lang/String;".equals(desc)) { /* 核内无 String 字段读 */ }
                }
                if (op == Opcodes.GETSTATIC && "Ljava/lang/String;".equals(desc)) {
                    lastGetstaticStrOwner = owner; lastGetstaticStrName = name;
                }
            }

            public void visitMethodInsn(int op, String owner, String name, String desc, boolean itf) {
                super.visitMethodInsn(op, owner, name, desc, itf);
                if (op == Opcodes.INVOKESTATIC && "org/lwjgl/opengl/GL11".equals(owner)
                        && "glEnable".equals(name) && "(I)V".equals(desc) && tex2dPending) {
                    coreTexToggle = true; // ㉒：SIPUSH 3553→glEnable=核自管 texturing 开腿
                }
                tex2dPending = false;
                if (op == Opcodes.INVOKESTATIC && "org/lwjgl/opengl/GL11".equals(owner)
                        && "glBindTexture".equals(name) && "(II)V".equals(desc)) {
                    if (coreTex == null && lastGetfieldI != null) coreTex = lastGetfieldI;
                }
                if (op == Opcodes.INVOKEVIRTUAL && "java/lang/String".equals(owner)
                        && "indexOf".equals(name) && "(I)I".equals(desc)) {
                    if (charsetName == null && lastGetstaticStrName != null
                            && !FMT_TABLE.equals(lastGetstaticStrName)) {
                        charsetOwner = lastGetstaticStrOwner; charsetName = lastGetstaticStrName;
                    }
                }
            }
        }

        String ctorOwner() { return ownerName; }
        String ownerName;

        /** ctor 扫描：纹理上传器方法钉位。 */
        final class CtorScan extends Scan {

            public void visitMethodInsn(int op, String owner, String name, String desc, boolean itf) {
                super.visitMethodInsn(op, owner, name, desc, itf);
                if (op == Opcodes.INVOKEVIRTUAL && "(Ljava/awt/image/BufferedImage;)I".equals(desc)
                        && uploaderName == null) {
                    uploaderOwner = owner; uploaderName = name;
                }
            }
        }

        public void visit(int version, int acc, String name, String sig, String superName, String[] interfaces) {
            ownerName = name;
            super.visit(version, acc, name, sig, superName, interfaces);
        }
    }

    /** 第二遍：词典钩 + 字形腿替换 + ctor bind 注入。 */
    static final class HookWeaver extends ClassVisitor {
        final String cls;
        final Shape shape;
        final boolean glyph;
        String drawA, drawB, width, split;

        HookWeaver(ClassVisitor cv, String cls, Shape shape, boolean glyph) {
            super(Opcodes.ASM9, cv);
            this.cls = cls; this.shape = shape; this.glyph = glyph;
        }

        public MethodVisitor visitMethod(final int acc, final String name, final String desc,
                String sig, String[] ex) {
            MethodVisitor mv = super.visitMethod(acc, name, desc, sig, ex);
            boolean pub = (acc & Opcodes.ACC_PUBLIC) != 0;
            if (glyph && "<init>".equals(name) && shape.uploaderOwner != null) {
                int slot = shape.jiSlot();
                if (slot > 0) return new CtorBinder(mv, slot, cls);
                return mv;
            }
            if (glyph && name.equals(shape.coreName) && "(Ljava/lang/String;IIIZ)V".equals(desc)) {
                return new BodyReplacer(mv, false, true);
            }
            final boolean target;
            if (pub && "(Ljava/lang/String;III)V".equals(desc)) {
                target = true;
                if (drawA == null) drawA = name; else drawB = name;
            } else if (pub && "(Ljava/lang/String;)I".equals(desc)) {
                target = true; width = name;
            } else if (pub && "(Ljava/lang/String;IIII)V".equals(desc)) {
                target = true; split = name;
            } else {
                target = false;
            }
            if (!target) return mv;
            final boolean widthLeg = pub && "(Ljava/lang/String;)I".equals(desc);
            if (glyph && widthLeg) return new BodyReplacer(mv, true, false);
            return new MethodVisitor(Opcodes.ASM9, mv) {
                public void visitCode() {
                    super.visitCode();
                    super.visitVarInsn(Opcodes.ALOAD, 1);
                    super.visitMethodInsn(Opcodes.INVOKESTATIC, FACADE, "hook",
                            "(Ljava/lang/String;)Ljava/lang/String;", false);
                    super.visitVarInsn(Opcodes.ASTORE, 1);
                }
            };
        }

        /** super() 之后注入 GlyphEngine.bind(this, ji)。 */
        static final class CtorBinder extends MethodVisitor {
            private final int jiSlot;
            private final String cls;
            private boolean done;

            CtorBinder(MethodVisitor mv, int jiSlot, String cls) {
                super(Opcodes.ASM9, mv); this.jiSlot = jiSlot; this.cls = cls;
            }

            public void visitMethodInsn(int op, String owner, String name, String desc, boolean itf) {
                super.visitMethodInsn(op, owner, name, desc, itf);
                if (!done && op == Opcodes.INVOKESPECIAL && "<init>".equals(name)
                        && !owner.equals(cls)) {
                    done = true;
                    super.visitVarInsn(Opcodes.ALOAD, 0);
                    super.visitVarInsn(Opcodes.ALOAD, jiSlot);
                    super.visitMethodInsn(Opcodes.INVOKESTATIC, ENGINE, "bind",
                            "(Ljava/lang/Object;Ljava/lang/Object;)V", false);
                }
            }
        }

        /** 方法体整体替换：hook 前置（可选）+ GlyphEngine 静态调用。 */
        static final class BodyReplacer extends MethodVisitor {
            private final MethodVisitor out;
            private final boolean hook;
            private final boolean render;

            BodyReplacer(MethodVisitor out, boolean hook, boolean render) {
                super(Opcodes.ASM9);
                this.out = out; this.hook = hook; this.render = render;
            }

            public void visitCode() {
                out.visitCode();
                if (hook) {
                    out.visitVarInsn(Opcodes.ALOAD, 1);
                    out.visitMethodInsn(Opcodes.INVOKESTATIC, FACADE, "hook",
                            "(Ljava/lang/String;)Ljava/lang/String;", false);
                    out.visitVarInsn(Opcodes.ASTORE, 1);
                }
                out.visitVarInsn(Opcodes.ALOAD, 0);
                out.visitVarInsn(Opcodes.ALOAD, 1);
                if (render) {
                    out.visitVarInsn(Opcodes.ILOAD, 2);
                    out.visitVarInsn(Opcodes.ILOAD, 3);
                    out.visitVarInsn(Opcodes.ILOAD, 4);
                    out.visitVarInsn(Opcodes.ILOAD, 5);
                    out.visitMethodInsn(Opcodes.INVOKESTATIC, ENGINE, "render",
                            "(Ljava/lang/Object;Ljava/lang/String;IIIZ)V", false);
                    out.visitInsn(Opcodes.RETURN);
                    out.visitMaxs(6, 6);
                } else {
                    out.visitMethodInsn(Opcodes.INVOKESTATIC, ENGINE, "width",
                            "(Ljava/lang/Object;Ljava/lang/String;)I", false);
                    out.visitInsn(Opcodes.IRETURN);
                    out.visitMaxs(2, 2);
                }
                out.visitEnd();
            }
            // 原方法体指令全部吞掉（无委托父类=默认 no-op）
        }
    }
}
