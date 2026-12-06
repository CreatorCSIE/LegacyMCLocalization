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
 * 与 QCL 同路=用户验收基准 M2b）；捕获失败回退自传 GL11（LINEAR）。
 * 字段名由 FrTransformer 形状分析得出（禁字母锚），经 FR_INFO 注册表交接。
 */
public final class GlyphEngine {

    /** premain 资源门控：glyph_sizes.bin 在场才织入替换。 */
    private static volatile boolean enabled;
    private static volatile byte[] glyphWidth;
    private static volatile boolean gwTried;
    private static final Map<Object, FrState> STATES =
            Collections.synchronizedMap(new IdentityHashMap<Object, FrState>());

    static void setEnabled(boolean v) { enabled = v; }
    public static boolean isEnabled() { return enabled; }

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
        int tex = st.texF.getInt(fr);
        IntBuffer buf = (IntBuffer) st.bufF.get(fr);
        int base = st.baseF.getInt(fr);
        String charset = st.charset();
        if (shadow) {
            int alpha = color & -16777216;
            color = ((color & 16579836) >> 2) + alpha;
        }
        GL11.glBindTexture(GL11.GL_TEXTURE_2D, tex);
        float r = (float) (color >> 16 & 255) / 255.0F;
        float g = (float) (color >> 8 & 255) / 255.0F;
        float b = (float) (color & 255) / 255.0F;
        float a = (float) (color >> 24 & 255) / 255.0F;
        if (a == 0.0F) a = 1.0F;
        GL11.glColor4f(r, g, b, a);
        buf.clear();
        GL11.glPushMatrix();
        GL11.glTranslatef(x, y, 0.0F);
        int len = s.length();
        for (int i = 0; i < len; ) {
            if (i < len - 1 && s.charAt(i) == 167) { // § 格式码腿（原版：clamp 15，阴影区 +16）
                int idx = "0123456789abcdef".indexOf(Character.toLowerCase(s.charAt(i + 1)));
                if (idx < 0 || idx > 15) idx = 15;
                buf.put(base + 256 + idx + (shadow ? 16 : 0));
                if (buf.remaining() == 0) flush(buf, tex);
                i += 2;
                continue;
            }
            char ch = s.charAt(i);
            // 表腿只认 ASCII：beta 系字符表扩展区（pos≥95）整体 UTF-8→CP1252 乱码位移
            // （… 占 129 画成 ¡ 槽钩形、© 占 103 偏移成 ç 形，b1.0 实屏双实锤），
            // ≥0x80 一律走 CJK 腿从 unifont 页取正字形（© é 等在 0x00 页）。
            int pos = ch < 0x80 ? charset.indexOf(ch) : -1;
            if (pos >= 0) {
                buf.put(base + pos + 32);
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
        int[] widths = (int[]) st.widthsF.get(fr);
        String charset = st.charset();
        int w = 0;
        for (int i = 0; i < s.length(); i++) {
            char ch = s.charAt(i);
            if (ch == 167) { i++; continue; } // § 跳 2（原版语义）
            int pos = ch < 0x80 ? charset.indexOf(ch) : -1; // 同 core() 表腿门
            if (pos >= 0) { w += widths[pos + 32]; continue; }
            byte[] gw = glyphWidthTable();
            if (gw != null) {
                int v = gw[ch] & 255;
                if (v != 0) w += advance(v);
            }
        }
        return w;
    }

    // ---------------- 页纹理按需加载 ----------------

    private static int ensurePage(FrState st, int page) {
        if (st.pageTried[page]) return st.pageTex[page];
        st.pageTried[page] = true;
        try {
            String res = String.format("/font/glyph_%02X.png", page);
            InputStream in = GlyphEngine.class.getResourceAsStream(res);
            if (in == null) return st.pageTex[page] = -1;
            BufferedImage img;
            try { img = ImageIO.read(in); } finally { in.close(); }
            if (img == null) return st.pageTex[page] = -1;
            int id = st.upload(img);
            L10n.banner("glyph-page=" + page + " tex=" + id);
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
                    InputStream in = GlyphEngine.class.getResourceAsStream("/font/glyph_sizes.bin");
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

        FrState(Object fr) throws Exception {
            String cls = fr.getClass().getName().replace('.', '/');
            info = FrTransformer.FR_INFO.get(cls);
            if (info == null) throw new IllegalStateException("no FrInfo for " + cls);
            Class<?> c = fr.getClass();
            texF = field(c, info.tex);
            bufF = field(c, info.buf);
            baseF = field(c, info.base);
            widthsF = field(c, info.widths);
            if (info.charsetInline == null) {
                Class<?> cc = Class.forName(info.charsetOwner.replace('/', '.'), false, c.getClassLoader());
                charsetF = field(cc, info.charsetName);
            } else {
                charsetF = null; // b1.0 内联表：无字段可反射，charset() 直返常量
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
            GL11.glTexParameteri(GL11.GL_TEXTURE_2D, GL11.GL_TEXTURE_MIN_FILTER, GL11.GL_LINEAR);
            GL11.glTexParameteri(GL11.GL_TEXTURE_2D, GL11.GL_TEXTURE_MAG_FILTER, GL11.GL_LINEAR);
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
