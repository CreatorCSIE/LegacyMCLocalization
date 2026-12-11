# -*- coding: utf-8 -*-
"""
文言面派生器（案卷㉛，v0.2.2 主腿）：zh 947 基座 × 三腿桥 + Z2 自译表 → dicts/en-lzh.tsv。

三腿（与 out/tmp/lzh_coverage2.py 审计同构，2026-12-12 定账 K=133/M=125/V=272）：
  K 键桥直取   = zh 行 src_keys 剥 era 伪后缀/[curated] 尾后，lzh.json 同键有值；
  M 机械改名   = tile./item./entity./potion./enchantment. 现代改名梯映射后有值；
  V 值桥       = 26.4 en_us 全值扫反查键 → lzh.json 该键有值。
Z2 残差 = scripts/lzh-z2.tsv 人工自译表（en \t lzh \t 注记），缺行→out/tmp/lzh-z2-pending.md
待译清单（幂等：译毕补表复跑）。

lzh 供给=26.4 index 36 单源（回退梯全空，~1.19.4 才入官方表；案卷㉛§一）。
用法（stdlib-only）：python scripts/lzh_derive.py
"""
import io
import json
import os
import re
import sys
import zipfile

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ROOT = r'F:\WSC本人做的麦块合集！！！\26.x\.minecraft'
IDX = json.load(io.open(os.path.join(ROOT, r'assets\indexes\36.json'), encoding='utf-8'))


def obj(langfile):
    for name, o in IDX['objects'].items():
        if name.endswith('minecraft/lang/' + langfile):
            p = os.path.join(ROOT, 'assets', 'objects', o['hash'][:2], o['hash'])
            return json.load(io.open(p, encoding='utf-8'))
    raise SystemExit('missing ' + langfile)


LZH = obj('lzh.json')
zj = zipfile.ZipFile(os.path.join(ROOT, r'versions\26.4\26.4.jar'))
EN = json.loads(zj.read('assets/minecraft/lang/en_us.json').decode('utf-8'))


def norm(s):
    return ' '.join(s.replace(u'\u00a0', ' ').split())


en_val_map = {}
for k, v in EN.items():
    en_val_map.setdefault(norm(v), []).append(k)

KEY_RE = re.compile(r'[a-z][A-Za-z0-9]*(?:\.[a-zA-Z][A-Za-z0-9]*)+')

# curated 裁定表（案卷㉛，zh PH_FIX/歧义裁定同构先例）：V 腿误桥/占位尾剥行。
#  - deleteWarning 系=键值 `「%s」世將永世消弭！（甚久！）` 尾剥（zh=将会永久失去! 同律）；
#  - gameMode.changed=短式剥 `以%s`（zh=您的游戏模式已更改 同律）；
#  - Save=V 腿误桥 key.keyboard.save（键位布局名）→ 硬编码文件对话框钮，取单字（gui 钮系=罷/畢/除/纂同律）。
CURATED = {
    'will be lost forever! (A long time!)': (
        u'世將永世消弭！（甚久！）', 'selectWorld.deleteWarning[curated:tail-strip,案卷㉛]'),
    'will be lost forever!': (
        u'世將永世消弭！', 'selectWorld.deleteWarning[curated:tail-strip,案卷㉛]'),
    'Your game mode has been changed': (
        u'嬉遊之法既更', 'gameMode.changed[curated:gm-short,案卷㉛]'),
    'Save': (
        u'存', 'hardcoded:文件对话框按钮[curated:V歧义裁定,案卷㉛]'),
}


def mech_keys(old):
    out = []
    if old.startswith('tile.') and old.endswith('.name'):
        out.append('block.minecraft.' + old[5:-5])
    elif old.startswith('item.') and old.endswith('.name'):
        out.append('item.minecraft.' + old[5:-5])
    elif old.startswith('entity.') and old.endswith('.name'):
        out.append('entity.minecraft.' + old[7:-5].lower())
    elif old.startswith('potion.') and old != 'potion.potency.1':
        suf = old[7:]
        if not suf.startswith('prefix.') and not suf.startswith('potency'):
            out.append('effect.minecraft.' + re.sub(r'([A-Z])', lambda m: '_' + m.group(1).lower(), suf))
    elif old.startswith('enchantment.'):
        out.append('enchantment.minecraft.' + old[12:])
    return out


def read_zh_base():
    rows = []
    with io.open(os.path.join(REPO, 'dicts', 'en-zh_CN.tsv'), encoding='utf-8') as f:
        next(f)
        for line in f:
            p = line.rstrip('\n').split('\t')
            if len(p) >= 4 and p[3] == 'OK':
                rows.append(p)
    return rows


def read_z2():
    """scripts/lzh-z2.tsv: en \t lzh \t note（首列 en 原文，含制表符转义 \\t 还原）。"""
    t = {}
    p = os.path.join(REPO, 'scripts', 'lzh-z2.tsv')
    if not os.path.exists(p):
        return t
    with io.open(p, encoding='utf-8') as f:
        for line in f:
            line = line.rstrip('\n')
            if not line or line.startswith('#'):
                continue
            q = line.split('\t')
            if len(q) >= 2 and q[1].strip():
                t[q[0]] = (q[1], q[2] if len(q) > 2 else 'z2-lzh')
    return t


def main():
    rows = read_zh_base()
    z2tab = read_z2()
    out_rows = []
    pending = []
    leg = {'K': 0, 'M': 0, 'V': 0, 'C': 0, 'Z': 0, 'Zmiss': 0}
    for en, zhv, keys, cls in rows:
        if en in CURATED:
            leg['C'] += 1
            v, sk = CURATED[en]
            out_rows.append((en, v, sk, 'OK'))
            continue
        ks = []
        for seg in keys.split(';'):
            seg = re.sub(r'-(alpha|a\d+)$', '', seg.strip().split('[')[0].strip())
            m = KEY_RE.match(seg)
            if m:
                ks.append(m.group(0))
        got = None
        for k in ks:
            if LZH.get(k, '').strip():
                got = ('K:' + k, LZH[k].strip())
                break
        if not got:
            for k in ks:
                for mk in mech_keys(k):
                    if LZH.get(mk, '').strip():
                        got = ('M:' + mk, LZH[mk].strip())
                        break
                if got:
                    break
        if not got:
            for k2 in en_val_map.get(norm(en), []):
                if LZH.get(k2, '').strip():
                    got = ('V:' + k2, LZH[k2].strip())
                    break
        if got:
            leg[got[0][0]] += 1
            out_rows.append((en, got[1], got[0], 'OK'))
        elif en in z2tab:
            leg['Z'] += 1
            v, note = z2tab[en]
            out_rows.append((en, v, keys.split('[')[0].strip() + '[curated:' + note + ']', 'OK'))
        else:
            leg['Zmiss'] += 1
            pending.append((en, zhv, keys))

    with io.open(os.path.join(REPO, 'dicts', 'en-lzh.tsv'), 'w', encoding='utf-8') as f:
        f.write(u'en_value\ttarget\tsrc_keys\tclass\n')
        for en, v, sk, cls in out_rows:
            f.write(u'%s\t%s\t%s\t%s\n' % (en, v, sk, cls))
    with io.open(os.path.join(REPO, 'out', 'tmp', 'lzh-z2-pending.md'), 'w', encoding='utf-8') as f:
        f.write(u'# lzh Z2 待译清单（%d 行）\n\n' % len(pending))
        for en, zhv, keys in pending:
            f.write(u'- `%s` | zh=`%s` | `%s`\n' % (en, zhv, keys[:70]))
    print('K=%d M=%d V=%d C=%d Z2表=%d 待译=%d / %d 基座' %
          (leg['K'], leg['M'], leg['V'], leg['C'], leg['Z'], leg['Zmiss'], len(rows)))
    print('入典行数=%d' % len(out_rows))


if __name__ == '__main__':
    main()
