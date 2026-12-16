package com.legacymc.l10n;

import java.lang.instrument.ClassFileTransformer;
import java.security.ProtectionDomain;

import org.objectweb.asm.ClassReader;
import org.objectweb.asm.ClassVisitor;
import org.objectweb.asm.ClassWriter;
import org.objectweb.asm.Label;
import org.objectweb.asm.MethodVisitor;
import org.objectweb.asm.Opcodes;

/**
 * T2 · QCL alpha 带存活补丁（案卷㉝§案①，opt-in `qclfix=on`）。
 *
 * 目标：QCL `qcl_appletfix.jar` 的 AlphaVanillaTweakInjector 按 launchwrapper 1.12
 * 无参形 `loadIconsOnFrames()V` 编译，运行时喂 launchwrapper-1.5（只有带参形
 * `(Ljava/io/File;)V`）→ 首发 JVM 在 AVTI.startMinecraft 抛 NoSuchMethodError 崩死
 * → QCL 回退进程丢 -javaagent → alpha 带本件彻底缺席。
 *
 * 手法：premain 第二轨（inst.addTransformer）专滤
 * `net/minecraft/launchwrapper/injector/VanillaTweakInjector`（系统 CL 类，LW 链
 * transformer 不可见），load-time 触发补 `loadIconsOnFrames()V` 桩：
 *   try { loadIconsOnFrames(VanillaTweaker.gameDir); } catch (Throwable t) { QCLFIX|stub }
 * 1.5 在场形=(File)V，File=gameDir 语义 javap 实证（icons/icon_16x32.png 由此派生）。
 *
 * 双条件锚（环境策略：漂移检测器非 QCL 特供，纯 LW 环境 no-op）：
 *   ① VTI 缺 ()V 形  ② VTI 有 (File)V 形（=1.5 签名漂移特征；1.12 原生 ()V 在场→锚①否）
 * 二者同真才织；否则原样返回 null。
 */
public final class QclFix implements ClassFileTransformer, Opcodes {

    private static final String VTI = "net/minecraft/launchwrapper/injector/VanillaTweakInjector";
    private static final String TW = "net/minecraft/launchwrapper/VanillaTweaker";

    public byte[] transform(ClassLoader loader, String name, Class<?> beingRedefined,
            ProtectionDomain pd, byte[] buf) {
        if (!VTI.equals(name)) return null;
        try {
            Shape s = new Shape();
            new ClassReader(buf).accept(s, 0);
            if (s.hasNoArg || !s.hasFileArg) {
                if (L10n.diag()) {
                    L10n.banner("QCLFIX|skip|" + name + "|hasNoArg=" + s.hasNoArg
                            + "|hasFileArg=" + s.hasFileArg + "|loader=" + loader);
                }
                return null;  // 非 1.5 漂移形（纯 1.12 原生 / 纯 1.5 无宿主引用）→ no-op
            }
            if (L10n.diag()) L10n.banner("QCLFIX|weave|" + name + "|loader=" + loader);
            Out out = new Out();
            new ClassReader(buf).accept(new ClassVisitor(ASM9, out) {
                @Override
                public void visitEnd() {
                    super.visitEnd();
                    emitStub(cv);
                }
            }, 0);
            return out.toByteArray();
        } catch (Throwable t) {
            L10n.fatal("qclfix", t);
            return null;
        }
    }

    /** 追加 public static void loadIconsOnFrames() { try{(File)V}catch{记账} }。 */
    private static void emitStub(ClassVisitor cv) {
        MethodVisitor mv = cv.visitMethod(ACC_PUBLIC | ACC_STATIC, "loadIconsOnFrames", "()V", null, null);
        mv.visitCode();
        Label start = new Label(), end = new Label(), handler = new Label();
        mv.visitTryCatchBlock(start, end, handler, null);
        mv.visitLabel(start);
        mv.visitFieldInsn(GETSTATIC, TW, "gameDir", "Ljava/io/File;");
        mv.visitMethodInsn(INVOKESTATIC, VTI, "loadIconsOnFrames", "(Ljava/io/File;)V", false);
        mv.visitLabel(end);
        mv.visitInsn(RETURN);
        mv.visitLabel(handler);
        mv.visitFrame(Opcodes.F_SAME1, 0, null, 1, new Object[]{"java/lang/Throwable"});
        mv.visitVarInsn(ASTORE, 0);
        mv.visitTypeInsn(NEW, "java/lang/StringBuilder");
        mv.visitInsn(DUP);
        mv.visitMethodInsn(INVOKESPECIAL, "java/lang/StringBuilder", "<init>", "()V", false);
        mv.visitLdcInsn("QCLFIX|stub|swallowed=");
        mv.visitMethodInsn(INVOKEVIRTUAL, "java/lang/StringBuilder", "append",
                "(Ljava/lang/String;)Ljava/lang/StringBuilder;", false);
        mv.visitVarInsn(ALOAD, 0);
        mv.visitMethodInsn(INVOKEVIRTUAL, "java/lang/Throwable", "toString",
                "()Ljava/lang/String;", false);
        mv.visitMethodInsn(INVOKEVIRTUAL, "java/lang/StringBuilder", "append",
                "(Ljava/lang/String;)Ljava/lang/StringBuilder;", false);
        mv.visitMethodInsn(INVOKEVIRTUAL, "java/lang/StringBuilder", "toString",
                "()Ljava/lang/String;", false);
        mv.visitMethodInsn(INVOKESTATIC, "com/legacymc/l10n/L10n", "qclfixStub",
                "(Ljava/lang/String;)V", false);
        mv.visitInsn(RETURN);
        mv.visitMaxs(0, 0);  // COMPUTE_MAXS 腿填
        mv.visitEnd();
    }

    /** ClassWriter(COMPUTE_MAXS)——只重算栈/局部表深，帧由 F_SAME1 手写（不碰 getCommonSuperClass）。 */
    private static final class Out extends ClassWriter {
        Out() { super(COMPUTE_MAXS); }
    }

    /** 锚探测：扫常量池外方法表记 ()V / (File)V 两形在场否。 */
    private static final class Shape extends ClassVisitor {
        boolean hasNoArg, hasFileArg;
        Shape() { super(ASM9); }
        @Override
        public MethodVisitor visitMethod(int acc, final String name, final String desc,
                String sig, String[] ex) {
            if ("loadIconsOnFrames".equals(name)) {
                if ("()V".equals(desc)) hasNoArg = true;
                else if ("(Ljava/io/File;)V".equals(desc)) hasFileArg = true;
            }
            return null;
        }
    }
}
