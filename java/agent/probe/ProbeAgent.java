package probe.agent;

import java.lang.instrument.Instrumentation;
import java.util.jar.JarFile;

/**
 * Phase 0 案卷⑥ H4 探针 agent（JDK8）。
 * 注：必须放具名包——游戏 jar 是 Mojang 签名件，探针类若落默认包会与
 * 签名 jar 的默认包类（ji/sj/yz/mq…）触发 signer information 冲突。
 * premain：appendToSystemClassLoaderSearch(res-inject.jar)，并注册一个恒返回 null 的
 * 无害 transformer（证明注册通路，不做任何织入）。
 * 用法：-javaagent:probe-agent.jar=<绝对路径>/res-inject.jar
 */
public final class ProbeAgent {

    public static void premain(String args, Instrumentation inst) throws Exception {
        String jar = (args == null || args.isEmpty()) ? "res-inject.jar" : args;
        inst.addTransformer(new NoopTransformer());
        inst.appendToSystemClassLoaderSearch(new JarFile(jar));
        System.out.println("AGENT|premain|appended=" + new java.io.File(jar).getAbsolutePath());
    }

    static final class NoopTransformer implements java.lang.instrument.ClassFileTransformer {
        public byte[] transform(ClassLoader loader, String className, Class<?> classBeingRedefined,
                java.security.ProtectionDomain protectionDomain, byte[] classfileBuffer) {
            return null;
        }
    }

    private ProbeAgent() {
    }
}
