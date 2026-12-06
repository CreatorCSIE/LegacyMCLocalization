# -*- coding: utf-8 -*-
"""剥页编译器（字形层主路线工具，案卷④定案）：从官方 1.1 jar 直抽 glyph 页集 +
glyph_sizes.bin（字节原样拷贝，不分发——产物只落本地 out/），并**自生成 font.txt**：
原版 152 字符 + 补位 + 词典驱动 CJK 集（en-zh_CN/en-zh_TW + shadow 值域去重）。
渲染器暂借 QCL sj.class（Phase 1 换自制 backport 后本工具输出即成品资产侧）。

font.txt 槽算术（QCL sj 实码）：虚拟码=indexOf(char)+32；<256 走 default.png，
>=256 走 CJK 腿（页=char>>8 从页集取，缺页/缺字=indexOf<0 静默跳）。
CJK 必须落在 slot>=224 区。

用法: python glyph_pack.py [--jar <1.1.jar>] [--dicts dicts] [--out out/phase0/live/m2c] [--qcl-sj <cn_b173 dir>]
"""
import argparse, io, os, sys, zipfile

def read_font_txt(zf):
    raw = zf.read('font.txt').decode('utf-8')
    keep = [ln for ln in raw.split('\n') if ln.startswith('#')]
    body = ''.join(ln for ln in raw.split('\n') if not ln.startswith('#'))
    return keep, body

def dict_chars(dicts_dir):
    chars = set()
    for name in ('en-zh_CN.tsv', 'en-zh_TW.tsv', 'shadow-en-en.tsv'):
        p = os.path.join(dicts_dir, name)
        if not os.path.exists(p):
            continue
        for line in io.open(p, encoding='utf-8'):
            if line.startswith('#') or line.startswith('en_value'):
                continue
            parts = line.rstrip('\n').split('\t')
            for f in parts[1:]:
                for c in f:
                    if ord(c) > 255:
                        chars.add(c)
    return chars

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--jar', default=os.path.expandvars(r'%APPDATA%\.betacraft\versions\1.1.jar'))
    ap.add_argument('--dicts', default='dicts')
    ap.add_argument('--out', default=os.path.join('out', 'phase0', 'live', 'm2c'))
    ap.add_argument('--qcl-sj', default=None, help='QCL cn_b173 资产目录（sj.class 渲染器暂借）')
    ap.add_argument('--native', action='store_true',
                    help='Phase 1 原生路线：res jar 含 glyph 页+sizes+官方 font.txt 补带（不借 sj.class）')
    ap.add_argument('--b11', default=os.path.expandvars(r'%APPDATA%\.betacraft\versions\b1.1_01.jar'),
                    help='b1.1_01（font.txt 修复版）jar：其 font.txt 字节原样进 native res jar，'
                         '吸收 b1.1-1/1245/1255/2 缺陷带（dm 读缺件→charset 空串→文字不可见）；'
                         'b1.1_01+ 全带同哈希=遮蔽零行为变化，b1.0/早期带无消费腿=静默（案卷⑭§一）')
    a = ap.parse_args()
    if not os.path.exists(a.jar):
        sys.exit('1.1 jar not found: %s' % a.jar)

    zf = zipfile.ZipFile(a.jar)
    pages = [n for n in zf.namelist() if n.startswith('font/glyph_') and n.endswith('.png')]
    sizes = zf.read('font/glyph_sizes.bin')
    if a.native:
        # Phase 1 原生路线（plan §7.2/§7.4）：直码点索引，无 font.txt 槽位层、无 QCL sj 借道
        os.makedirs(os.path.join(a.out, 'font'), exist_ok=True)
        with open(os.path.join(a.out, 'font', 'glyph_sizes.bin'), 'wb') as f:
            f.write(sizes)
        for n in pages:
            with open(os.path.join(a.out, n), 'wb') as f:
                f.write(zipfile.ZipFile(a.jar).read(n))
        resjar = os.path.join(a.out, 'l10n-glyph-res.jar')
        b11font = None
        if os.path.exists(a.b11):
            with zipfile.ZipFile(a.b11) as z11:
                b11font = z11.read('font.txt')
            with open(os.path.join(a.out, 'font.txt'), 'wb') as f:
                f.write(b11font)
        else:
            print('WARN: b1.1_01 jar absent, res jar without font.txt (b1.1 缺陷带不吸收): %s' % a.b11)
        with zipfile.ZipFile(resjar, 'w', zipfile.ZIP_DEFLATED) as j:
            j.write(os.path.join(a.out, 'font', 'glyph_sizes.bin'), 'font/glyph_sizes.bin')
            if b11font is not None:
                j.writestr('font.txt', b11font)
            for n in pages:
                j.write(os.path.join(a.out, n), n)
        print('native res jar: %d pages + sizes + font.txt(%s) -> %s (%dKB)' %
              (len(pages), '%dB' % len(b11font) if b11font is not None else 'absent',
               resjar, os.path.getsize(resjar) // 1024))
        zf.close()
        return
    keep, orig_body = read_font_txt(zf)
    zf.close()

    cjk = sorted(dict_chars(a.dicts), key=ord)
    def dedup(s):
        seen = set(); out = []
        for ch in s:
            if ch not in seen:
                seen.add(ch); out.append(ch)
        return ''.join(out)
    # 原版层逐字节保序（禁去重！ASCII 腿 indexOf+32 即 default.png 格号，
    # 原版 152 含 8 个重复字符，去重=全体槽位错位——M2c 首跑水印 -1 移位实锤）
    orig_set = set(orig_body)
    pad_needed = max(0, 224 - len(orig_body))
    pad_src = [chr(c) for c in range(0xA0, 0x180)]
    pad = ''.join(ch for ch in pad_src if ch not in orig_set and ch not in cjk)[:pad_needed]
    pad_set = set(pad)
    cjk_extra = [ch for ch in cjk if ch not in orig_set and ch not in pad_set]
    body = orig_body + pad + ''.join(cjk_extra)
    extra_set = set(cjk_extra)
    cjk_pos = [i for i, ch in enumerate(body) if ch in extra_set]
    print('font.txt: orig=%d pad=%d cjk=%d total=%d (first cjk slot=%d)' %
          (len(orig_body), len(pad), len(cjk), len(body), cjk_pos[0] if cjk_pos else -1))
    if cjk_pos and cjk_pos[0] < 224:
        sys.exit('FATAL: CJK 落进 ASCII 腿区（slot<224），补位逻辑有误')

    os.makedirs(os.path.join(a.out, 'font'), exist_ok=True)
    with open(os.path.join(a.out, 'font.txt'), 'wb') as f:
        f.write(('\n'.join(keep) + '\n' + body + '\n').encode('utf-8'))
    with open(os.path.join(a.out, 'font', 'glyph_sizes.bin'), 'wb') as f:
        f.write(sizes)
    for n in pages:
        with open(os.path.join(a.out, n), 'wb') as f:
            f.write(zipfile.ZipFile(a.jar).read(n))
    print('staged: %d pages + sizes + font.txt -> %s' % (len(pages), a.out))

    # 注入 jar（资源侧）
    resjar = os.path.join(a.out, 'l10n-glyph-res.jar')
    with zipfile.ZipFile(resjar, 'w', zipfile.ZIP_DEFLATED) as j:
        j.write(os.path.join(a.out, 'font.txt'), 'font.txt')
        j.write(os.path.join(a.out, 'font', 'glyph_sizes.bin'), 'font/glyph_sizes.bin')
        for n in pages:
            j.write(os.path.join(a.out, n), n)
    print('res jar: %s (%dKB)' % (resjar, os.path.getsize(resjar) // 1024))

    if a.qcl_sj:
        sj = os.path.join(a.qcl_sj, 'sj.class')
        if os.path.exists(sj):
            import shutil
            shutil.copy(sj, os.path.join(a.out, 'sj.class'))
            print('renderer borrowed: QCL sj.class -> %s (Phase1 换自制 backport)' % a.out)
        else:
            print('WARN: sj.class not found in %s' % a.qcl_sj)

if __name__ == '__main__':
    main()
