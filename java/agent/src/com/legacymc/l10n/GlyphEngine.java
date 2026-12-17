package com.legacymc.l10n;

import java.awt.image.BufferedImage;
import java.io.ByteArrayOutputStream;
import java.io.InputStream;
import java.lang.reflect.Field;
import java.lang.reflect.Method;
import java.nio.ByteBuffer;
import java.nio.IntBuffer;
import java.util.Collections;
import java.util.IdentityHashMap;
import java.util.Map;

import javax.imageio.ImageIO;

import org.lwjgl.BufferUtils;
import org.lwjgl.opengl.GL11;

/**
 * 字形层 backport（plan §7.2 原生 Java 1.1 Unicode 路线，案卷④ C2 定案）：
 * 渲染核/宽法整体替换为本引擎——ASCII 腿复用游戏烘焙的显示列表（base+slot），
 * CJK 腿走 65536 直码点索引：glyph_sizes.bin[ch] 非零→页 ch>>8 按需加载
 * /font/glyph_%02X.png，每码点烘焙一个显示列表（QCL 实测几何：半 scale、
 * 左右裁边、列表自带推进）。缺页/缺字=静默跳过，绝不崩渲染。
 * 纹理上传优先复用游戏 ji.a(BufferedImage)I（ctor 捕获实例+反射记录名，
 * 与 QCL 同路=用户验收基准 M2b）；捕获失败回退自传 GL11（NEAREST——像素字体
 * 过滤基准，amp 带无上传腿恒走此路；LINEAR 在窗口拉伸非整数 scale 下发虚，
 * inf-20100327 实屏 2026-12-08 点名劣化案）。
 * 字段名由 FrTransformer 形状分析得出（禁字母锚），经 FR_INFO 注册表交接。
 * Amp Profile（案卷⑱，GPT 裁决 Infdev 接线批）：复用本引擎字形/排版主体，
 * Infdev 带（&=38）独立描述四条差异腿——格式码引导符、ASCII 直索引（base+ch，
 * 无字符表映射）、阴影遍不保 alpha（α≡1）、宽法直表（charWidth[ch]，无 +32）。
 * 颜色索引/clamp/阴影区+16、CJK quad 腿、缺字前置处理与 Beta 带共用（实 jar javap 对榫）。
 */
public final class GlyphEngine {

    /** premain 资源门控：glyph_sizes.bin 在场才织入替换。 */
    private static volatile boolean enabled;
    private static volatile byte[] glyphWidth;
    private static volatile boolean gwTried;
    private static int pageDiag;   // ㉒ 诊断批：解码面探针限次
    private static int cjkThrowDiag; // ㉒ 诊断批：cjkQuad 异常面限次
    private static final Map<Object, FrState> STATES =
            Collections.synchronizedMap(new IdentityHashMap<Object, FrState>());

    static void setEnabled(boolean v) { enabled = v; }
    public static boolean isEnabled() { return enabled; }

    /** 发版批·unifont 内嵌案（用户裁定 2026-12-09）：agent jar 由 -javaagent **追加**到系统 CL 尾部，
     *  1.1+ 游戏 jar 自带官方 glyph 页会遮蔽内嵌页（CL 首位=游戏 jar）——全替换语义要求
     *  内嵌资源优先，故 premain 直开 agent jar（JarFile），查找序 = agentJar ＞ getResourceAsStream
     *  （后者兜 res=/bootclasspath 注入与烟雾目录 classpath）。禁走 appendToBootstrapClassLoaderSearch
     *  ——boot 侧看不见 app CL 的 org.lwjgl（GlyphEngine 引 GL11=NoClassDefFoundError）。 */
    private static volatile java.util.jar.JarFile agentJar;
    static void setAgentJar(java.util.jar.JarFile jf) { agentJar = jf; }
    /** T8（案卷㉞ 发现C）：bindLoader 交棒读侧——游戏侧副本需同一 JarFile 引用续供页资源。 */
    static java.util.jar.JarFile agentJar() { return agentJar; }

    /** abs="/font/xxx"：内嵌优先的资源读取。缺=null（调用侧静默，plan §7.3 同律）。 */
    static InputStream openRes(String abs) {
        java.util.jar.JarFile jf = agentJar;
        if (jf != null) {
            try {
                java.util.jar.JarEntry e = jf.getJarEntry(abs.substring(1));
                if (e != null) return jf.getInputStream(e);
            } catch (Throwable t) { /* 内嵌读败=退化 CL 查找，不致命 */ }
        }
        return GlyphEngine.class.getResourceAsStream(abs);
    }

    static boolean hasRes(String abs) {
        java.util.jar.JarFile jf = agentJar;
        if (jf != null && jf.getJarEntry(abs.substring(1)) != null) return true;
        return GlyphEngine.class.getResource(abs) != null;
    }

    /** ctor 织入回调：登记 (kv,String,ji) 里传进来的游戏纹理上传器实例。
     *  public 硬约束：被织入的游戏默认包类 INVOKESTATIC 调用，包私有=IllegalAccessError。 */
    public static void bind(Object fr, Object uploader) {
        try {
            FrState st = state(fr);
            st.uploader = uploader;
            FrTransformer.FrInfo info = st.info;
            if (info.uploaderOwner != null && info.uploaderName != null) {
                Class<?> uc = Class.forName(info.uploaderOwner.replace('/', '.'), false,
                        fr.getClass().getClassLoader());
                st.uploadMethod = FrState.findUpload(uc, info.uploaderName);
            }
            L10n.banner("glyph-bind=" + fr.getClass().getName().replace('/', '.')
                    + " uploader=" + (st.uploadMethod != null ? st.uploadMethod.getName() : "gl11-self"));
        } catch (Throwable t) {
            L10n.banner("glyph-bind-skip=" + t); // 上传腿退化自传 GL11，不致命
        }
    }

    /** 渲染核替换入口：a(String;IIIZ)V → 本方法（戒律：绝不抛回游戏）。 */
    public static void render(Object fr, String s, int x, int y, int color, boolean shadow) {
        try {
            core(fr, s, x, y, color, shadow);
        } catch (Throwable t) {
            L10n.fatal("glyph-render", t);
        }
    }

    /** 宽法替换入口：a(String)I → 本方法（ASCII 走原 b 表，CJK 走 65536 直表）。 */
    public static int width(Object fr, String s) {
        try {
            return widthOf(fr, s);
        } catch (Throwable t) {
            L10n.fatal("glyph-width", t);
            return 0;
        }
    }

    // ---------------- 渲染核（原版 b1.7.3 sj 逐段对位移植 + CJK 分支） ----------------

    private static void core(Object fr, String s, int x, int y, int color, boolean shadow) throws Exception {
        if (s == null) return;
        FrState st = state(fr);
        if (st.info.quad) { coreQuad(fr, st, s, x, y, color, shadow); return; } // 案卷㉑ 0.31-dev
        boolean amp = st.info.amp;
        char fmt = amp ? (char) 38 : (char) 167; // Amp Profile：Infdev 引导符=&；Beta=§
        int tex = st.texF.getInt(fr);
        IntBuffer buf = (IntBuffer) st.bufF.get(fr);
        int base = st.baseF.getInt(fr);
        String charset = amp ? null : st.charset(); // amp 核无字符表腿（直索引）
        if (shadow) {
            if (amp) {
                color = (color & 16579836) >> 2; // infdev 原版：阴影遍不保 alpha（实 jar javap 对榫）
            } else {
                int alpha = color & -16777216;
                color = ((color & 16579836) >> 2) + alpha;
            }
        }
        GL11.glBindTexture(GL11.GL_TEXTURE_2D, tex);
        float r = (float) (color >> 16 & 255) / 255.0F;
        float g = (float) (color >> 8 & 255) / 255.0F;
        float b = (float) (color & 255) / 255.0F;
        float a = amp ? 1.0F : (float) (color >> 24 & 255) / 255.0F; // infdev glColor4f α≡1
        if (a == 0.0F) a = 1.0F;
        GL11.glColor4f(r, g, b, a);
        buf.clear();
        GL11.glPushMatrix();
        GL11.glTranslatef(x, y, 0.0F);
        int len = s.length();
        for (int i = 0; i < len; ) {
            if (i < len - 1 && s.charAt(i) == fmt) { // 格式码腿（原版：clamp 15，阴影区 +16）
                int idx = "0123456789abcdef".indexOf(Character.toLowerCase(s.charAt(i + 1)));
                if (idx < 0 || idx > 15) idx = 15;
                buf.put(base + 256 + idx + (shadow ? 16 : 0));
                if (buf.remaining() == 0) flush(buf, tex);
                i += 2;
                continue;
            }
            char ch = s.charAt(i);
            // Amp 直索引腿：display lists 0-255 由原版 ctor 全量烘焙（实 jar 对榫 glGenLists(288)），
            // ch<0x80 即安全；≥0x80 禁走直索引——原版纹理=CP437 位序 256 格表，Unicode 码点≠格号
            // （©=U+00A9 画成 169 格他形=实见偏移，inf-20100327 活屏 2026-12-08），与 beta 表扩展区
            // 乱码同构，一律走 CJK 腿从 unifont 页取正字形（© é 等在 0x00 页）。
            // Beta 表腿只认 ASCII：字符表扩展区（pos≥95）整体 UTF-8→CP1252 乱码位移
            // （… 占 129 画成 ¡ 槽钩形、© 占 103 偏移成 ç 形，b1.0 实屏双实锤）。
            // uni=force 让位 unifont 腿时空格/控制符留守原生腿：unifont U+0020 无位图
            // （宽表 nibble=0，直索引=零宽粘连雷）；原生空格=空格子+正确推进，无风格差。
            int pos = (ch < 0x80 && (!L10n.uniForce() || ch <= ' ')) ? (amp ? ch : charset.indexOf(ch)) : -1;
            if (pos >= 0) {
                buf.put(base + pos + (amp ? 0 : 32));
            } else if (!st.cjkDead) {
                // 1.5.2 官方对齐（awv 取证）：unicode quad 腿阴影遍与主体同位=无可见阴影。
                // 本件取半影折中：阴影遍 CJK quad 偏移 0.5 单位（scale-2 下 1 物理px，
                // 比英文 2px 轻一档）；推进照走保混排 pen 序。有意偏离官方，见案卷⑬。
                if (buf.position() > 0) flush(buf, tex); // 保 pen 序：先清 ASCII 批再画表外字
                if (shadow) {
                    // 调用方阴影遍已带 (x+1,y+1)，此处回退 0.5 → 净偏移 0.5 单位
                    GL11.glTranslatef(-0.5F, -0.5F, 0.0F);
                    cjkDraw(st, ch, tex);
                    GL11.glTranslatef(0.5F, 0.5F, 0.0F);
                } else {
                    cjkDraw(st, ch, tex);
                }
            }
            if (buf.remaining() == 0) flush(buf, tex);
            i++;
        }
        flush(buf, tex);
        GL11.glPopMatrix();
    }

    private static void flush(IntBuffer buf, int tex) {
        buf.flip();
        GL11.glBindTexture(GL11.GL_TEXTURE_2D, tex);
        GL11.glCallLists(buf);
        buf.clear();
    }

    // ---------------- Quad Profile 渲染核（案卷㉑，0.31-dev in-20100202 javap 逐段对位） ----------------

    /** 0.31-dev 核形制：初代 Tessellator 逐字符**全格 8×8 quad**（纹理 128×128=16×16 格×8px，
     *  UV 除数 128.0f、7.99 裁边、z≡0），pen=坐标累加（无 push/Translatef）；色表=191/95 老式
     *  （& 换色 `(idx&8)<<3`+位判×191，anaglyph 腿不复制——r.g 恒 false，⑳带图）；
     *  阴影 (color&16579836)>>2 不保 alpha（amp 同构）。
     *  **GL 状态机纪律（活跑乱码案收口，0201-2227 实屏 2026-12-08）**：begin 开启期禁
     *  glGenTextures/glTexImage2D/glBindTexture（非法=绑定无效+同 ID 虚返，页上传全落 32 的实锤）——
     *  ASCII run 分批 begin/end，CJK 每字自带 begin/end 且 bind 在 begin 前（cjkDraw 同款纪律），
     *  glColor 合法可留 run 外。独立 glBegin 路=与游戏 a.c 单例零状态耦合（㉑§四风险 B 裁决）。 */
    private static void coreQuad(Object fr, FrState st, String s, int x, int y, int color, boolean shadow)
            throws Exception {
        int tex = st.texF.getInt(fr);
        int[] widths = (int[]) st.widthsF.get(fr);
        if (shadow) color = (color & 16579836) >> 2;
        // ㉒ 块字案修复（2026-12-08，用户实屏观察=ASCII 段同块，判决见卷§六）：
        // 早期 Classic 带（c0.0.x~c0.30）原版核自带 texturing 开关腿——核首 glEnable(GL_TEXTURE_2D)
        // （fr-c022/c030-javap L183）+核末 glDisable（L397）；0.0.x 屏代码在核外关断 texturing 的
        // 窗口里调 FR → 0202 形制核（零 enable 腿，fr-0202-javap 实扫核实）画出的 quad=纯 glColor
        // 实心块（ASCII/CJK 同染，与五段探针全绿吻合）。判据=FrTransformer 形状分析
        // coreTexToggle（SIPUSH 3553→glEnable 紧邻序列）→ 仅带内复刻，indev 0.31-dev 零变化。
        boolean texToggle = st.info.texToggle;
        if (texToggle) GL11.glEnable(GL11.GL_TEXTURE_2D);
        GL11.glBindTexture(GL11.GL_TEXTURE_2D, tex);
        GL11.glColor4f((float) (color >> 16 & 255) / 255.0F,
                (float) (color >> 8 & 255) / 255.0F,
                (float) (color & 255) / 255.0F, 1.0F);
        int pen = 0;
        int len = s.length();
        for (int i = 0; i < len; ) {
            if (i < len - 1 && s.charAt(i) == '&') { // 格式码腿：老式色表逐段对位（run 外 glColor 合法）
                int idx = "0123456789abcdef".indexOf(Character.toLowerCase(s.charAt(i + 1)));
                int nc = quadColor(idx, shadow);
                GL11.glColor4f((float) (nc >> 16 & 255) / 255.0F,
                        (float) (nc >> 8 & 255) / 255.0F,
                        (float) (nc & 255) / 255.0F, 1.0F);
                i += 2;
                continue;
            }
            char ch = s.charAt(i);
            if (ch < 0x80 && (!L10n.uniForce() || ch <= ' ')) { // ASCII run：连续段一批 begin/end（原版几何复刻；uni=force 让位 unifont 腿，空格留守=零宽粘连雷）
                GL11.glBegin(GL11.GL_QUADS);
                while (i < len) {
                    char c2 = s.charAt(i);
                    if (c2 >= 0x80 || (L10n.uniForce() && c2 > ' ')) break;
                    if (c2 == '&' && i < len - 1) break;
                    float u = (float) ((c2 % 16) * 8) / 128.0F;
                    float v = (float) ((c2 / 16) * 8) / 128.0F;
                    quadCell(x + pen, y, u, v);
                    pen += widths[c2];
                    i++;
                }
                GL11.glEnd();
            } else if (!st.cjkDead) {
                // 阴影遍 CJK 净偏移 0.5 补偿（⑬折中同 cjkDraw；调用方已带 +1,+1 右下偏移，
                // 此处回退 0.5 → 净 0.5 单位=比英文 2px 轻一档；用户裁定 2026-12-08 quad 带同策）
                float cx = x + pen - (shadow ? 0.5F : 0.0F);
                float cy = y - (shadow ? 0.5F : 0.0F);
                int adv = cjkQuad(st, ch, tex, cx, cy);
                if (adv < 0) st.cjkDead = true; else pen += adv;
                i++;
            } else i++;
        }
        if (texToggle) GL11.glDisable(GL11.GL_TEXTURE_2D); // 原版核末腿复刻（契约：画完关断，见头注）
    }

    /** Quad 带老式色表（0.31 FontRenderer.renderString 位映射复刻，纯算可烟雾断言）：
     *  bit3=亮度基 64；bit2/bit1/bit0=R/G/B ×191；越界码 clamp 15；阴影遍 (c&0xFCFCFC)>>2。
     *  历史雷（2026-12-12 实屏"分数 0 变黑"案）：旧式 `(idx&4)<<6` 在 bit2=1 时=256
     *  溢出 G 字节串染 R，&e(14) 算成 RGB(65,0,64) 暗紫。amp/beta 核走原版烘焙显示
     *  列表零自算=同案免疫（带审计结论，dev31-quad/classic-quad 两带共用本腿）。 */
    static int quadColor(int idx, boolean shadow) {
        if (idx < 0 || idx > 15) idx = 15;
        int bright = (idx & 8) << 3;
        int nc = ((((idx & 4) >> 2) * 191 + bright) << 16)
               | ((((idx & 2) >> 1) * 191 + bright) << 8)
               | (((idx & 1) * 191 + bright));
        if (shadow) nc = (nc & 16579836) >> 2;
        return nc;
    }

    /** 全格 8×8 quad：四顶点照 0202 javap（上边 y+7.99、UV 右/下边 +7.99 裁边）。 */
    private static void quadCell(float px, float py, float u, float v) {
        GL11.glTexCoord2f(u, v + 7.99F / 128.0F);
        GL11.glVertex3f(px, py + 7.99F, 0.0F);
        GL11.glTexCoord2f(u + 7.99F / 128.0F, v + 7.99F / 128.0F);
        GL11.glVertex3f(px + 7.99F, py + 7.99F, 0.0F);
        GL11.glTexCoord2f(u + 7.99F / 128.0F, v);
        GL11.glVertex3f(px + 7.99F, py, 0.0F);
        GL11.glTexCoord2f(u, v);
        GL11.glVertex3f(px, py, 0.0F);
    }

    /** CJK 坐标推进 quad（几何=cjkDraw 同源：半 scale/裁边/推进公式）。
     *  返回推进量（≥0）；-1=腿死信号（缺表/缺页/GL 异常），0=表内缺字静默跳过
     *  （⑱索引前缺字处理同构）。 */
    private static int cjkQuad(FrState st, char ch, int fontTex, float px, float py) {
        try {
            byte[] gw = glyphWidthTable();
            if (gw == null) return -1;
            int v = gw[ch] & 255;
            if (v == 0) return 0; // 缺字=零推进跳过
            int page = (ch >> 8) & 255;
            int pageTex = ensurePage(st, page);
            if (pageTex < 0) return -1;
            int hi = v >> 4;
            int lo = v & 15;
            float u0 = (float) ((ch % 16) * 16 + hi);
            float v0 = (float) ((ch & 255) / 16 * 16);
            float w = (float) (lo + 1 - hi) - 0.02F;
            float adv = advance(v);
            // bind 在 begin 前（cjkDraw 同纪律）；每字独立 begin/end=coreQuad run 外调用
            GL11.glBindTexture(GL11.GL_TEXTURE_2D, pageTex != 0 ? pageTex : fontTex);
            // GL 绑定诊断腿（案卷㉒ 块状字批，GPT 提议 2026-12-08：上传成功≠采样命中——
            // 绑定后回读 GL_TEXTURE_BINDING_2D+glGetError 一次性遥测，区分"绑定未生效"
            // vs"绑定正常仍块=UV/纹理内容/状态冲突"；限 3 条防刷屏，实测线程实测上下文）
            if (L10n.diag() && st.quadDiag < 3) {
                st.quadDiag++;
                int want = pageTex != 0 ? pageTex : fontTex;
                int bound = GL11.glGetInteger(GL11.GL_TEXTURE_BINDING_2D);
                int err = GL11.glGetError();
                // 内容面探针（㉒ 诊断批二段：绑定 OK 仍块→查采样/上传内容）：
                // 读当前绑定（=want）纹理 (8,8) 纹素——非零 RGBA=页上传内容在位（块因缩 UV/混合）；
                // 全零=内容缺失；pxerr=1282(INVALID_OP)=组合下读失败
                // 三段探针（自纠 2：glReadPixels 读的是帧缓冲非绑定纹理=二段探针目标错误作废；
                // glGetTexLevelParameteri/glGetTexEnvi/glGetBoolean=纯 GL1.0 查询——
                // ifmt=6408(RGBA) vs 3(RGB)=alpha 通道在否（RGB 纹理采样恒 α=1→透明区画实块=头号嫌疑）；
                // blend/atest=游戏态残留判据（关混合下透明纹素直接盖黑）；env=8453(MODULATE) 基准）
                int tw = -1, th = -1, ifmt = -1, env = -1, afun = -1, aref = -1;
                boolean blend = false, atest = false, valid = false, texen = false;
                float cr = -1, cg = -1, cb = -1, ca = -1;
                try {
                    valid = GL11.glIsTexture(want);
                    tw = GL11.glGetTexLevelParameteri(GL11.GL_TEXTURE_2D, 0, GL11.GL_TEXTURE_WIDTH);
                    th = GL11.glGetTexLevelParameteri(GL11.GL_TEXTURE_2D, 0, GL11.GL_TEXTURE_HEIGHT);
                    ifmt = GL11.glGetTexLevelParameteri(GL11.GL_TEXTURE_2D, 0, GL11.GL_TEXTURE_INTERNAL_FORMAT);
                    env = GL11.glGetTexEnvi(GL11.GL_TEXTURE_ENV, GL11.GL_TEXTURE_ENV_MODE);
                    blend = GL11.glGetBoolean(GL11.GL_BLEND);
                    atest = GL11.glGetBoolean(GL11.GL_ALPHA_TEST);
                    texen = GL11.glGetBoolean(GL11.GL_TEXTURE_2D);
                    // 四段差分探针：alpha 丢弃真参数（静态=NOT_EQUAL 0 系 h.class 启动腿，
                    // 菜单态实效未验——ALWAYS/GEQUAL 下透明背景全过=实块）+ 当前 glColor
                    afun = GL11.glGetInteger(GL11.GL_ALPHA_TEST_FUNC);
                    aref = GL11.glGetInteger(GL11.GL_ALPHA_TEST_REF);
                } catch (Throwable t2) { tw = -2; }
                // 自纠 3：glGetFloat(GL_CURRENT_COLOR) 在本 LWJGL 抛异常（二段同款连坐教训）——
                // 独立 try，不再覆盖前面已成功的读数
                String colThrow = null;
                try {
                    java.nio.FloatBuffer cc = BufferUtils.createFloatBuffer(16); // LWJGL2 硬要求容量≥16（自纠②）
                    GL11.glGetFloat(GL11.GL_CURRENT_COLOR, cc);
                    cr = cc.get(); cg = cc.get(); cb = cc.get(); ca = cc.get();
                } catch (Throwable t3) { colThrow = String.valueOf(t3); }
                int err3 = GL11.glGetError();
                L10n.banner("glyph-quad-diag ch=" + Integer.toHexString(ch) + " want=" + want
                        + " bound=" + bound + " err=" + err + (bound == want ? " OK" : " MISMATCH")
                        + " valid=" + valid + " lvl0=" + tw + "x" + th
                        + " ifmt=" + ifmt + " env=" + env + " blend=" + blend + " atest=" + atest
                        + " texen=" + texen + " afun=" + afun + " aref=" + aref
                        + " col=" + cr + "," + cg + "," + cb + "," + ca
                        + " err2=" + err3);
                if (colThrow != null) L10n.banner("glyph-quad-colthrow=" + colThrow);
            }
            GL11.glBegin(GL11.GL_QUADS);
            GL11.glTexCoord2d(u0 / 256.0, (v0 + 15.98F) / 256.0);
            GL11.glVertex3f(px, py + 7.99F, 0.0F);
            GL11.glTexCoord2d((u0 + w) / 256.0, (v0 + 15.98F) / 256.0);
            GL11.glVertex3f(px + w / 2.0F, py + 7.99F, 0.0F);
            GL11.glTexCoord2d((u0 + w) / 256.0, v0 / 256.0);
            GL11.glVertex3f(px + w / 2.0F, py, 0.0F);
            GL11.glTexCoord2d(u0 / 256.0, v0 / 256.0);
            GL11.glVertex3f(px, py, 0.0F);
            GL11.glEnd();
            GL11.glBindTexture(GL11.GL_TEXTURE_2D, fontTex); // 回绑（cjkDraw 同款）
            return (int) adv;
        } catch (Throwable t) {
            if (L10n.diag() && cjkThrowDiag < 3) {
                cjkThrowDiag++;
                L10n.banner("glyph-quad-throw ch=" + Integer.toHexString(ch) + " " + t);
            }
            return -1;
        }
    }

    // ---------------- CJK 显示列表（QCL getCjkList 实测几何，直码点） ----------------

    /** CJK 立即模式绘制（免显示列表句柄占用；b1.2 阴影 (+2,+2) 疑云实为 GUI scale 2 下
     *  1 游戏像素——英文段同位移活证，非缺陷）。cjkLists 仅作字形存在缓存：
     *  0=未查，-1=无字形，1=有。几何每次重算，代价可忽略。 */
    private static void cjkDraw(FrState st, char ch, int fontTex) {
        try {
            if (st.cjkLists[ch] < 0) return; // 负缓存
            byte[] gw = glyphWidthTable();
            if (gw == null) { st.cjkDead = true; return; }
            int v = gw[ch] & 255;
            if (v == 0) { st.cjkLists[ch] = -1; return; }
            int page = (ch >> 8) & 255;
            int pageTex = ensurePage(st, page);
            if (pageTex < 0) { st.cjkLists[ch] = -1; return; }
            st.cjkLists[ch] = 1;
            int hi = v >> 4;
            int lo = v & 15;
            float u0 = (float) ((ch % 16) * 16 + hi);
            float v0 = (float) ((ch & 255) / 16 * 16);
            float w = (float) (lo + 1 - hi) - 0.02F;
            GL11.glBindTexture(GL11.GL_TEXTURE_2D, pageTex != 0 ? pageTex : fontTex);
            GL11.glBegin(GL11.GL_QUADS);
            GL11.glTexCoord2d(u0 / 256.0, (v0 + 15.98F) / 256.0);
            GL11.glVertex3d(0.0, 7.99, 0.0);
            GL11.glTexCoord2d((u0 + w) / 256.0, (v0 + 15.98F) / 256.0);
            GL11.glVertex3d(w / 2.0, 7.99, 0.0);
            GL11.glTexCoord2d((u0 + w) / 256.0, v0 / 256.0);
            GL11.glVertex3d(w / 2.0, 0.0, 0.0);
            GL11.glTexCoord2d(u0 / 256.0, v0 / 256.0);
            GL11.glVertex3d(0.0, 0.0, 0.0);
            GL11.glEnd();
            GL11.glBindTexture(GL11.GL_TEXTURE_2D, fontTex); // 回绑字体纹理（QCL 同款）
            GL11.glTranslatef(advance(v), 0.0F, 0.0F);
        } catch (Throwable t) {
            st.cjkDead = true; // CJK 腿永久停用，ASCII 腿继续
            L10n.banner("glyph-cjk-dead=" + t);
        }
    }

    /** 推进量 = QCL ctor b 表预填公式（gw 裁边宽，>0 再 /2+1）。 */
    private static int advance(int gwByte) {
        int adv = (gwByte & 15) + 1 - (gwByte >> 4);
        if (adv > 0) adv = adv / 2 + 1;
        return adv;
    }

    // ---------------- 宽法（ASCII 原 b 表 + CJK 直表，禁 GL 依赖） ----------------

    private static int widthOf(Object fr, String s) throws Exception {
        if (s == null) return 0;
        FrState st = state(fr);
        if (st.info.quad) return widthQuad(st, fr, s); // 案卷㉑：直表+unifont 门，与 coreQuad 同门
        boolean amp = st.info.amp;
        char fmt = amp ? (char) 38 : (char) 167;
        int[] widths = (int[]) st.widthsF.get(fr);
        String charset = amp ? null : st.charset();
        int w = 0;
        for (int i = 0; i < s.length(); i++) {
            char ch = s.charAt(i);
            if (ch == fmt) { i++; continue; } // 跳 2（原版语义）
            // amp 直表：charWidth[256] 仅 0-127 被 ctor 扫纹填充；≥0x80 与 core() 同门走 CJK 腿
            // （CP437 位序≠码点，128-255 直表=原版零宽怪癖不再继承，译文面 ≥0x80 全归 unifont）。
            int pos = (ch < 0x80 && (!L10n.uniForce() || ch <= ' ')) ? (amp ? ch : charset.indexOf(ch)) : -1;
            if (pos >= 0) { w += widths[pos + (amp ? 0 : 32)]; continue; }
            byte[] gw = glyphWidthTable();
            if (gw != null) {
                int v = gw[ch] & 255;
                if (v != 0) w += advance(v);
            }
        }
        return w;
    }

    // ---------------- 页纹理按需加载 ----------------

    /** Quad Profile 宽法（案卷㉑，0202 javap `a(String)I` 对位+⑱ ch<0x80 门继承）：
     *  & 跳 2；ASCII 走 ctor 扫纹直表（仅 0-127 有值，128-255 恒零=CP437 教训同门不喂）；
     *  ≥0x80 unifont advance（与 coreQuad 同门，H3 双钩一致律）。 */
    private static int widthQuad(FrState st, Object fr, String s) throws Exception {
        int[] widths = (int[]) st.widthsF.get(fr);
        int w = 0;
        for (int i = 0; i < s.length(); i++) {
            char ch = s.charAt(i);
            if (ch == '&') { i++; continue; }
            if (ch < 0x80 && (!L10n.uniForce() || ch <= ' ')) { w += widths[ch]; continue; }
            byte[] gw = glyphWidthTable();
            if (gw != null) {
                int v = gw[ch] & 255;
                if (v != 0) w += advance(v);
            }
        }
        return w;
    }

    private static int ensurePage(FrState st, int page) {
        if (st.pageTried[page]) return st.pageTex[page];
        st.pageTried[page] = true;
        try {
            String res = String.format("/font/glyph_%02X.png", page);
            InputStream in = openRes(res);
            if (in == null) return st.pageTex[page] = -1;
            BufferedImage img;
            try { img = ImageIO.read(in); } finally { in.close(); }
            if (img == null) return st.pageTex[page] = -1;
            // 解码面探针（五段：双带 GL 态逐位相同=状态论死，同码同态不同果→余下分差=
            // classic 运行时页纹理实际内容。P 模式+tRNS PNG 靠 ImageIO 保 alpha——
            // hasAlpha=false 或 a0=0（无透明像素）=运行时解码丢 alpha→背景 α=255 全过
            // NOT_EQUAL 0→ADD 下整 quad 文字色=实块，症状吻合）
            if (L10n.diag() && pageDiag < 2) {
                pageDiag++;
                try {
                    int pw = img.getWidth(), ph = img.getHeight();
                    int[] pbuf = new int[pw * ph];
                    img.getRGB(0, 0, pw, ph, pbuf, 0, pw);
                    int a0 = 0;
                    for (int p : pbuf) if ((p >>> 24) == 0) a0++;
                    L10n.banner("glyph-page-decode page=" + page + " type=" + img.getType()
                            + " hasAlpha=" + img.getColorModel().hasAlpha()
                            + " transp=" + img.getTransparency()
                            + " px0=" + Integer.toHexString(pbuf[0])
                            + " a0=" + a0 + "/" + pbuf.length);
                } catch (Throwable td) { L10n.banner("glyph-page-decode-throw=" + td); }
            }
            int id = st.upload(img);
            if (L10n.diag()) L10n.banner("glyph-page=" + page + " tex=" + id);
            return st.pageTex[page] = id;
        } catch (Throwable t) {
            return st.pageTex[page] = -1; // 缺页静默（plan §7.3）
        }
    }

    private static byte[] glyphWidthTable() {
        if (gwTried) return glyphWidth;
        synchronized (GlyphEngine.class) {
            if (!gwTried) {
                gwTried = true;
                try {
                    InputStream in = openRes("/font/glyph_sizes.bin");
                    if (in != null) {
                        ByteArrayOutputStream bo = new ByteArrayOutputStream();
                        byte[] tmp = new byte[8192];
                        int n;
                        while ((n = in.read(tmp)) > 0) bo.write(tmp, 0, n);
                        in.close();
                        byte[] b = bo.toByteArray();
                        if (b.length == 65536) glyphWidth = b;
                    }
                } catch (Throwable t) { /* 缺表=停用 CJK 腿 */ }
            }
        }
        return glyphWidth;
    }

    // ---------------- 实例状态 ----------------

    private static FrState state(Object fr) throws Exception {
        FrState st = STATES.get(fr);
        if (st != null) return st;
        synchronized (STATES) {
            st = STATES.get(fr);
            if (st == null) {
                st = new FrState(fr);
                STATES.put(fr, st);
            }
        }
        return st;
    }

    static final class FrState {
        final FrTransformer.FrInfo info;
        final Field texF, bufF, baseF, widthsF, charsetF;
        Object uploader;
        Method uploadMethod;
        final int[] cjkLists = new int[65536];
        final int[] pageTex = new int[256];
        final boolean[] pageTried = new boolean[256];
        boolean cjkDead;
        /** quad 腿绑定诊断计数（㉒ 块状字批，限 3 条一次性）。 */
        int quadDiag;

        FrState(Object fr) throws Exception {
            String cls = fr.getClass().getName().replace('.', '/');
            FrTransformer.FrInfo fi = FrTransformer.FR_INFO.get(cls);
            if (fi == null) {
                // 烟雾台架兼容：URLClassLoader 复制类与 agent loader 注册同名不同键——
                // 取唯一登记项（烟雾单 FR 类；活跑键必中不走此路）。
                java.util.Iterator<FrTransformer.FrInfo> it = FrTransformer.FR_INFO.values().iterator();
                if (!it.hasNext()) throw new IllegalStateException("no FrInfo for " + cls);
                fi = it.next();
            }
            info = fi;
            Class<?> c = fr.getClass();
            texF = field(c, info.tex);
            bufF = info.buf != null ? field(c, info.buf) : null; // quad 形制无批处理腿（案卷㉑）
            baseF = info.base != null ? field(c, info.base) : null; // quad 形制无 base 腿（案卷㉑）
            widthsF = field(c, info.widths);
            if (info.amp || info.charsetInline != null) {
                charsetF = null; // amp 直索引核无表腿；b1.0 内联表无字段可反射，charset() 直返常量
            } else {
                Class<?> cc = Class.forName(info.charsetOwner.replace('/', '.'), false, c.getClassLoader());
                charsetF = field(cc, info.charsetName);
            }
        }

        /** 字符表统一入口：getstatic 表类走反射字段，内联 ldc 表直返常量。 */
        String charset() throws Exception {
            if (info.charsetInline != null) return info.charsetInline;
            return (String) charsetF.get(null);
        }

        int upload(BufferedImage img) throws Exception {
            if (uploadMethod != null && uploader != null) {
                return ((Integer) uploadMethod.invoke(uploader, img)).intValue();
            }
            return selfUpload(img);
        }

        private static int selfUpload(BufferedImage img) {
            int w = img.getWidth(), h = img.getHeight();
            int[] argb = new int[w * h];
            img.getRGB(0, 0, w, h, argb, 0, w);
            byte[] rgba = new byte[w * h * 4];
            for (int i = 0, k = 0; i < argb.length; i++) {
                int p = argb[i];
                rgba[k++] = (byte) (p >> 16 & 255);
                rgba[k++] = (byte) (p >> 8 & 255);
                rgba[k++] = (byte) (p & 255);
                rgba[k++] = (byte) (p >> 24 & 255);
            }
            ByteBuffer bb = BufferUtils.createByteBuffer(rgba.length);
            bb.put(rgba);
            bb.flip();
            int id = GL11.glGenTextures();
            GL11.glBindTexture(GL11.GL_TEXTURE_2D, id);
            GL11.glTexParameteri(GL11.GL_TEXTURE_2D, GL11.GL_TEXTURE_MIN_FILTER, GL11.GL_NEAREST);
            GL11.glTexParameteri(GL11.GL_TEXTURE_2D, GL11.GL_TEXTURE_MAG_FILTER, GL11.GL_NEAREST);
            GL11.glTexParameteri(GL11.GL_TEXTURE_2D, GL11.GL_TEXTURE_WRAP_S, GL11.GL_CLAMP);
            GL11.glTexParameteri(GL11.GL_TEXTURE_2D, GL11.GL_TEXTURE_WRAP_T, GL11.GL_CLAMP);
            GL11.glTexImage2D(GL11.GL_TEXTURE_2D, 0, GL11.GL_RGBA, w, h, 0,
                    GL11.GL_RGBA, GL11.GL_UNSIGNED_BYTE, bb);
            return id;
        }

        private static Method findUpload(Class<?> uc, String name) {
            try {
                Method m = uc.getMethod(name, BufferedImage.class);
                m.setAccessible(true);
                return m;
            } catch (Throwable t) {
                try {
                    Method m = uc.getDeclaredMethod(name, BufferedImage.class);
                    m.setAccessible(true);
                    return m;
                } catch (Throwable t2) { return null; }
            }
        }
    }

    private static Field field(Class<?> c, String name) throws Exception {
        Field f = c.getDeclaredField(name);
        f.setAccessible(true);
        return f;
    }

    private GlyphEngine() {
    }
}
