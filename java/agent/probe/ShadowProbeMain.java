package probe.shadow;

import java.io.ByteArrayOutputStream;
import java.io.InputStream;
import java.security.MessageDigest;

/**
 * Phase 0 案卷④ M0：资源遮蔽语义探针（JDK8，无头零 GL）。
 * ⑥ 证了 appendToSystemClassLoaderSearch 的"追加可见"，本探针钉"遮蔽"语义：
 * 对 b1.7.3 字体链真实读取形状（锚类 ji = RenderEngine，FR ctor 同款 Class.getResourceAsStream(绝对)），
 * 在四种通路下查 /font/default.png 与 /font.txt，报 size+SHA1 前缀判定拿到的是原版还是注入版。
 * 用法：java [-javaagent|-Xbootclasspath/a] -cp <...> probe.shadow.ShadowProbeMain <LABEL>
 */
public final class ShadowProbeMain {

    public static void main(String[] args) throws Exception {
        String label = args.length > 0 ? args[0] : "RUN";
        Class<?> anchor = Class.forName("ji", false, ClassLoader.getSystemClassLoader());
        probe(label, anchor, "/font/default.png", 3667);   // b1.7.3 原版 3667B
        probe(label, anchor, "/font.txt", 252);            // b1.7.3 原版 252B
        // 注入件新路径（零冲突路径，append 通路应可见）
        probe(label, anchor, "/l10n/probe-shadow-marker.txt", -1);
    }

    private static void probe(String label, Class<?> anchor, String path, int origSize) throws Exception {
        InputStream in = anchor.getResourceAsStream(path);
        if (in == null) {
            System.out.println("SHADOW|" + label + "|" + path + "|MISS");
            return;
        }
        ByteArrayOutputStream bos = new ByteArrayOutputStream();
        byte[] buf = new byte[8192];
        int n;
        while ((n = in.read(buf)) > 0) bos.write(buf, 0, n);
        in.close();
        byte[] data = bos.toByteArray();
        String sha = hex(data).substring(0, 12);
        String cls = anchor.getResource(path) == null ? "?" : anchor.getResource(path).getProtocol();
        String verdict;
        if (origSize < 0) verdict = "INJECTED-NEW";
        else if (data.length == origSize) verdict = "ORIGINAL";
        else verdict = "INJECTED-SHADOW";
        System.out.println("SHADOW|" + label + "|" + path + "|size=" + data.length
                + "|sha1=" + sha + "|proto=" + cls + "|" + verdict);
    }

    private static String hex(byte[] b) throws Exception {
        MessageDigest md = MessageDigest.getInstance("SHA-1");
        byte[] d = md.digest(b);
        StringBuilder sb = new StringBuilder();
        for (byte x : d) sb.append(String.format("%02X", x));
        return sb.toString();
    }

    private ShadowProbeMain() {
    }
}
