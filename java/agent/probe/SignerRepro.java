/**
 * Phase 0 案卷⑥ 工程约束复现件（默认包，故意如此）。
 * 证明：探针/agent 类若落**默认包**，与 Mojang 签名 jar 的默认包类（ji/sj/yz/mq…）
 * 同包混装会触发 SecurityException: signer information does not match。
 * 复现：javac SignerRepro.java && java -cp "<签名游戏jar>;." SignerRepro ji
 */
public final class SignerRepro {
    public static void main(String[] a) {
        try {
            Class<?> c = Class.forName(a[0], false, ClassLoader.getSystemClassLoader());
            System.out.println("SIGNER-REPRO|LOADED|" + a[0] + "|" + c.getClassLoader());
        } catch (Throwable t) {
            System.out.println("SIGNER-REPRO|THROWN|" + a[0] + "|" + t);
        }
    }

    private SignerRepro() {
    }
}
