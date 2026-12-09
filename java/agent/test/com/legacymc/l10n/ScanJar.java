package com.legacymc.l10n;

import java.io.ByteArrayOutputStream;
import java.io.InputStream;
import java.util.Enumeration;
import java.util.jar.JarEntry;
import java.util.jar.JarFile;

import org.objectweb.asm.ClassReader;

/** 扫 jar 全类：FR 形状命中者打印定带/字形腿就绪度（&-带门控离线证据）。 */
public class ScanJar {
    public static void main(String[] a) throws Exception {
        JarFile jf = new JarFile(a[0]);
        Enumeration<JarEntry> en = jf.entries();
        int hits = 0;
        while (en.hasMoreElements()) {
            JarEntry e = en.nextElement();
            if (!e.getName().endsWith(".class") || e.getName().contains("$")) continue;
            ByteArrayOutputStream bo = new ByteArrayOutputStream();
            InputStream in = jf.getInputStream(e);
            byte[] tmp = new byte[8192];
            int n;
            while ((n = in.read(tmp)) > 0) bo.write(tmp, 0, n);
            in.close();
            try {
                FrTransformer.Shape s = new FrTransformer.Shape();
                new ClassReader(bo.toByteArray()).accept(s, 0);
                if (!s.isFr()) continue;
                hits++;
                String band = s.fmtAmp && !s.fmtSection ? "amp(&)" : (s.fmtSection ? "section(§)" : "unknown");
                boolean ready = "amp(&)".equals(band) ? s.glyphReadyAmp() : s.glyphReady();
                System.out.println("FR=" + e.getName() + " band=" + band
                        + " glyphReady=" + ready
                        + " woven=" + s.woven);
            } catch (Throwable t) { /* 非类字节忽略 */ }
        }
        jf.close();
        if (hits == 0) System.out.println("NO-FR-HIT");
    }
}
