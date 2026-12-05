package com.legacymc.l10n.qcl;

import java.io.File;
import java.io.IOException;
import java.lang.instrument.ClassFileTransformer;
import java.lang.instrument.Instrumentation;
import java.nio.file.Files;
import java.security.ProtectionDomain;

/**
 * M2b 证据级 QCL FR 遮蔽 agent（独立小件，不动 l10n agent 本体）。
 * 类遮蔽正确通路：transformer 把游戏 jar 的 sj 字节换成 QCL sj.class——
 *   定义 CL=AppCL、域=游戏 jar 签名域（ji 同包同域签名校验通过），跨 CL 断链与
 *   签名冲突两坑（boot/a CNFE、cp 前置 SecurityException）天然绕开。
 * 资源（font.txt/glyph 页/glyph_sizes.bin）另走 -Xbootclasspath/a（M0 已证资源遮蔽，无签名问题）。
 * 用法：-javaagent:qcl-shadow-agent.jar=<QCL sj.class 绝对路径>
 */
public final class QclShadowAgent {

    public static void premain(String args, Instrumentation inst) {
        File sj = new File(args);
        byte[] bytes;
        try {
            bytes = Files.readAllBytes(sj.toPath());
        } catch (IOException e) {
            System.err.println("QCLSHADOW|DISABLED|cannot read " + sj + ": " + e);
            return;
        }
        inst.addTransformer(new Replace("sj", bytes));
        System.out.println("QCLSHADOW|premain|replace=sj|src=" + sj.getAbsolutePath()
                + "|bytes=" + bytes.length);
    }

    static final class Replace implements ClassFileTransformer {
        private final String target;
        private final byte[] replacement;

        Replace(String target, byte[] replacement) {
            this.target = target;
            this.replacement = replacement;
        }

        public byte[] transform(ClassLoader loader, String className, Class<?> beingRedefined,
                ProtectionDomain pd, byte[] classfileBuffer) {
            if (target.equals(className) && classfileBuffer != replacement) {
                System.out.println("QCLSHADOW|REPLACED|" + className + "|orig=" + classfileBuffer.length
                        + "|new=" + replacement.length);
                return replacement;
            }
            return null;
        }
    }

    private QclShadowAgent() {
    }
}
