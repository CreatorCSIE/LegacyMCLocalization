package com.legacymc.l10n;

import java.lang.instrument.ClassFileTransformer;
import java.security.ProtectionDomain;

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
 * 钩法 = 方法头插 ALOAD 1 / INVOKESTATIC L10n.hook / ASTORE 1（直链改写，帧不动）。
 * 钩点集（案卷⑤ 冻结）：drawStringWithShadow/drawString (String,III)V、
 * getStringWidth (String)I、drawSplitString (String,IIII)V。
 */
public final class FrTransformer implements ClassFileTransformer {

    private static final String FMT_TABLE = "0123456789abcdef";
    private static final String FACADE = "com/legacymc/l10n/L10n";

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
            if (!shape.isFr()) return null;
            ClassWriter cw = new ClassWriter(null, ClassWriter.COMPUTE_MAXS);
            HookWeaver hw = new HookWeaver(cw, name);
            new ClassReader(buf).accept(hw, 0);
            L10n.recordFr(name, hw.drawA, hw.drawB, hw.width, hw.split);
            return cw.toByteArray();
        } catch (Throwable t) {
            L10n.fatal("transform:" + name, t);
            return null;
        }
    }

    /** 第一遍：形状探测。 */
    static final class Shape extends ClassVisitor {
        boolean intTable;
        int drawPair;
        boolean width;
        boolean core;
        boolean fmtTable;

        Shape() { super(Opcodes.ASM9); }

        public FieldVisitor visitField(int acc, String name, String desc, String sig, Object val) {
            if ("[I".equals(desc)) intTable = true;
            return null;
        }

        public MethodVisitor visitMethod(int acc, String name, String desc, String sig, String[] ex) {
            boolean pub = (acc & Opcodes.ACC_PUBLIC) != 0;
            if (pub && "(Ljava/lang/String;III)V".equals(desc)) drawPair++;
            if (pub && "(Ljava/lang/String;)I".equals(desc)) width = true;
            if ("(Ljava/lang/String;IIIZ)V".equals(desc)) core = true;
            if (fmtTable) return null;
            return new MethodVisitor(Opcodes.ASM9) {
                public void visitLdcInsn(Object cst) {
                    if (FMT_TABLE.equals(cst)) fmtTable = true;
                }
            };
        }

        boolean isFr() { return intTable && drawPair >= 2 && width && core && fmtTable; }
    }

    /** 第二遍：入口插钩。 */
    static final class HookWeaver extends ClassVisitor {
        final String cls;
        String drawA, drawB, width, split;

        HookWeaver(ClassVisitor cv, String cls) { super(Opcodes.ASM9, cv); this.cls = cls; }

        public MethodVisitor visitMethod(final int acc, final String name, final String desc,
                String sig, String[] ex) {
            MethodVisitor mv = super.visitMethod(acc, name, desc, sig, ex);
            boolean pub = (acc & Opcodes.ACC_PUBLIC) != 0;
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
    }
}
