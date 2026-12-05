package com.legacymc.l10n.tools;

import java.awt.Color;
import java.awt.Font;
import java.awt.Graphics2D;
import java.awt.RenderingHints;
import java.awt.image.BufferedImage;
import java.io.File;
import java.io.FileInputStream;
import java.nio.charset.Charset;
import java.nio.file.Files;
import java.util.ArrayList;
import java.util.Collections;
import java.util.Comparator;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.zip.ZipEntry;
import java.util.zip.ZipInputStream;

import javax.imageio.ImageIO;

/**
 * 案卷④ M2 字形手术（b1.7.3 无 unicode 页，中文只能进 8x8 font.txt 槽）。
 * 读原版 /font/default.png + /font.txt → 从词典 zh 值收集高频 CJK → 取字进空槽 → 写回。
 * 槽序规则（实 jar 取证）：fp.a = font.txt 去 # 行拼接；char idx → slot = idx+32；
 * default.png 128x128 = 256 槽，slot s 在 x=(s%16)*8, y=(s/16)*8。
 * 宽度：构造期像素扫描（右→左首个非空列 adv，b[slot]=adv+2）对手术后槽自动成立，无需干预；
 * QCL glyph_sizes.bin 的 CJK 值恒 0x0F（1.1 式 adv=16 语义）超出 8x8 扫描射程，不可直读。
 * 字形源：
 *   --qcl <dir>      首选——从 QCL cn_b173 手工点阵页 glyph_XX.png 拷格（实测页 256x256=16x16 格×16px，
 *                    格索引=字符低字节；16px 格经 2x2 OR 下采样进 8x8 槽，1px 笔画无损保墨；缺页/空格跳过计数）。
 *   --fallback-awt   证伪路径保留（SimSun 8px AWT outline 渲染+二值化——活体目检判乱码，仅留作对照）。
 * 用法：java FontSurgery <gameJar> <dictTsv> <outDir> [maxGlyphs=72] (--qcl <qclAssetsDir> | --fallback-awt)
 */
public final class FontSurgery {

    public static void main(String[] args) throws Exception {
        List<String> pos = new ArrayList<String>();
        String qclDir = null;
        boolean awt = false;
        for (int i = 0; i < args.length; i++) {
            if ("--qcl".equals(args[i]) && i + 1 < args.length) qclDir = args[++i];
            else if ("--fallback-awt".equals(args[i])) awt = true;
            else pos.add(args[i]);
        }
        if (pos.size() < 3) {
            System.out.println("USAGE|<gameJar> <dictTsv> <outDir> [maxGlyphs=72] (--qcl <dir> | --fallback-awt)");
            return;
        }
        String gameJar = pos.get(0), dictTsv = pos.get(1), outDir = pos.get(2);
        int max = pos.size() > 3 ? Integer.parseInt(pos.get(3)) : 72;
        if (!awt && qclDir == null) {
            System.out.println("ERROR|无字形源：必须 --qcl <dir>（首选）或显式 --fallback-awt（证伪对照）");
            return;
        }

        byte[] png = readZip(gameJar, "font/default.png");
        byte[] ftxt = readZip(gameJar, "font.txt");
        BufferedImage img = ImageIO.read(new java.io.ByteArrayInputStream(png));
        System.out.println("SRC|png=" + img.getWidth() + "x" + img.getHeight() + "|font.txt.bytes=" + ftxt.length);

        // fp.a = 去 # 行拼接
        String raw = new String(ftxt, Charset.forName("UTF-8"));
        StringBuilder sb = new StringBuilder();
        for (String line : raw.split("\n")) {
            if (line.startsWith("#")) continue;
            sb.append(line);
        }
        String fpA = sb.toString();
        int usedSlots = 32 + fpA.length();               // 已占 [32, usedSlots)
        System.out.println("FPA|len=" + fpA.length() + "|usedSlots=" + usedSlots + "|freeSlots=" + (256 - usedSlots));

        // 词典 zh 值 CJK 频率
        Map<Character, Integer> freq = new HashMap<Character, Integer>();
        collectFreq(dictTsv, freq);
        List<Map.Entry<Character, Integer>> es = new ArrayList<Map.Entry<Character, Integer>>(freq.entrySet());
        Collections.sort(es, new Comparator<Map.Entry<Character, Integer>>() {
            public int compare(Map.Entry<Character, Integer> a, Map.Entry<Character, Integer> b) {
                return b.getValue() - a.getValue();
            }
        });
        int cap = Math.min(max, 256 - usedSlots);
        List<Character> candidates = new ArrayList<Character>();
        for (int i = 0; i < es.size() && candidates.size() < cap; i++) candidates.add(es.get(i).getKey());
        System.out.println("GLYPHS|cjkDistinct=" + freq.size() + "|candidates=" + candidates.size());

        StringBuilder appended = new StringBuilder();
        int missing = 0;
        List<String> missingList = new ArrayList<String>();
        if (qclDir != null) {
            Map<Integer, BufferedImage> pageCache = new HashMap<Integer, BufferedImage>();
            for (int i = 0; i < candidates.size(); i++) {
                char c = candidates.get(i);
                if (!copyQclCell(img, qclDir, pageCache, usedSlots + appended.length(), c)) {
                    missing++;
                    missingList.add(String.format("%04X", (int) c));
                } else {
                    appended.append(c);
                }
            }
            System.out.println("QCL|copied=" + appended.length() + "|missing=" + missing
                    + (missingList.isEmpty() ? "" : "|missingChars=" + missingList));
        } else {
            // 证伪对照路径：AWT 生成（关抗锯齿+二值化）
            Graphics2D g = img.createGraphics();
            g.setRenderingHint(RenderingHints.KEY_TEXT_ANTIALIASING, RenderingHints.VALUE_TEXT_ANTIALIAS_OFF);
            g.setRenderingHint(RenderingHints.KEY_INTERPOLATION, RenderingHints.VALUE_INTERPOLATION_NEAREST_NEIGHBOR);
            g.setColor(Color.WHITE);
            Font font = new Font("SimSun", Font.PLAIN, 8);
            g.setFont(font);
            for (int i = 0; i < candidates.size(); i++) {
                char c = candidates.get(i);
                int slot = usedSlots + i;
                int x = (slot % 16) * 8, y = (slot / 16) * 8;
                drawGlyph(g, c, x, y, font);
                binarizeCell(img, x, y);
                appended.append(c);
            }
            g.dispose();
            System.out.println("AWT-FALLBACK|copied=" + appended.length() + "（活体已判乱码，仅对照）");
        }

        File od = new File(outDir);
        new File(od, "font").mkdirs();
        ImageIO.write(img, "PNG", new File(od, "font/default.png"));
        // font.txt：保留原注释头 + 追加实际拷入的 CJK 行（去 # 拼接后 = fpA + appended）
        String newFtxt = "# This file NEEDS to be in UTF-8 format!\n" + fpA + "\n" + appended + "\n";
        Files.write(new File(od, "font.txt").toPath(), newFtxt.getBytes(Charset.forName("UTF-8")));
        System.out.println("OUT|default.png + font.txt appended " + appended.length() + " CJK");

        // 预览图（放大 8x 便于目检）
        BufferedImage prev = new BufferedImage(128 * 8, 128 * 8, BufferedImage.TYPE_INT_ARGB);
        Graphics2D pg = prev.createGraphics();
        pg.setRenderingHint(RenderingHints.KEY_INTERPOLATION, RenderingHints.VALUE_INTERPOLATION_NEAREST_NEIGHBOR);
        pg.drawImage(img, 0, 0, 128 * 8, 128 * 8, null);
        pg.dispose();
        ImageIO.write(prev, "PNG", new File(od, "preview-font.png"));
        System.out.println("PREVIEW|" + new File(od, "preview-font.png").getAbsolutePath());
    }

    /**
     * 从 QCL 页拷一字进 default.png 槽：页=glyph_%02X.png(高字节)，格索引=低字节。
     * 页格尺寸自适应（实测 256x256=16 格×16px；若 128x128=16 格×8px 则直拷）。
     * 16px 格 → 2x2 OR 下采样进 8x8 槽（1px 笔画逐像素归块，无丢失；相邻笔画可能并粗）。
     * 缺页或格无墨 → false（跳过）。
     */
    private static boolean copyQclCell(BufferedImage target, String qclDir,
            Map<Integer, BufferedImage> cache, int slot, char c) throws Exception {
        int page = (c >> 8) & 0xFF, cell = c & 0xFF;
        BufferedImage src = cache.get(page);
        if (src == null) {
            File f = new File(qclDir, String.format("glyph_%02X.png", page));
            if (!f.exists()) {
                cache.put(page, EMPTY);
                return false;
            }
            src = ImageIO.read(f);
            cache.put(page, src);
        }
        if (src == EMPTY) return false;
        int cells = 16;                       // 16x16 格（低字节 0-255 全格）
        int cellPx = src.getWidth() / cells;  // 256→16px / 128→8px
        int sx = (cell % cells) * cellPx, sy = (cell / cells) * cellPx;
        // OR 下采样到 8x8
        int tx = (slot % 16) * 8, ty = (slot / 16) * 8;
        int ink = 0;
        for (int y = 0; y < 8; y++)
            for (int x = 0; x < 8; x++) {
                boolean on = false;
                for (int dy = 0; dy < cellPx / 8 && !on; dy++)
                    for (int dx = 0; dx < cellPx / 8 && !on; dx++)
                        on = (src.getRGB(sx + x * (cellPx / 8) + dx, sy + y * (cellPx / 8) + dy) >>> 24) > 100;
                target.setRGB(tx + x, ty + y, on ? 0xFFFFFFFF : 0x00FFFFFF);
                if (on) ink++;
            }
        return ink > 0;
    }

    private static final BufferedImage EMPTY = new BufferedImage(1, 1, BufferedImage.TYPE_INT_ARGB);

    private static void drawGlyph(Graphics2D g, char c, int x, int y, Font font) {
        String s = String.valueOf(c);
        java.awt.FontMetrics fm = g.getFontMetrics(font);
        int w = fm.stringWidth(s);
        int gx = x + (8 - w) / 2;
        int gy = y + (8 - fm.getHeight()) / 2 + fm.getAscent();
        g.drawString(s, gx, gy);
    }

    /** 8x8 格二值化：alpha>100 保留为不透明白，其余清透明（点阵感，供构造期像素扫描测宽）。 */
    private static void binarizeCell(BufferedImage img, int x0, int y0) {
        for (int y = y0; y < y0 + 8; y++)
            for (int x = x0; x < x0 + 8; x++) {
                int argb = img.getRGB(x, y);
                int alpha = argb >>> 24;
                img.setRGB(x, y, alpha > 100 ? 0xFFFFFFFF : 0x00FFFFFF);
            }
    }

    private static void collectFreq(String tsv, Map<Character, Integer> freq) throws Exception {
        List<String> lines = Files.readAllLines(new File(tsv).toPath(), Charset.forName("UTF-8"));
        for (String line : lines) {
            if (line.startsWith("#") || line.startsWith("en_value")) continue;
            String[] p = line.split("\t");
            if (p.length < 2) continue;
            for (char c : p[1].toCharArray()) {
                if (c >= 0x4E00 && c <= 0x9FFF) {
                    Integer n = freq.get(c);
                    freq.put(c, n == null ? 1 : n + 1);
                }
            }
        }
    }

    private static byte[] readZip(String jar, String entry) throws Exception {
        ZipInputStream zis = new ZipInputStream(new FileInputStream(jar));
        try {
            ZipEntry e;
            while ((e = zis.getNextEntry()) != null) {
                if (e.getName().equals(entry)) {
                    java.io.ByteArrayOutputStream bos = new java.io.ByteArrayOutputStream();
                    byte[] buf = new byte[8192];
                    int n;
                    while ((n = zis.read(buf)) > 0) bos.write(buf, 0, n);
                    return bos.toByteArray();
                }
            }
        } finally {
            zis.close();
        }
        throw new IllegalStateException("entry not found: " + entry);
    }

    private FontSurgery() {
    }
}
