# -*- coding: utf-8 -*-
"""
Z1 派生器：从 1.1 jar 的 lang/*.lang 派生 en→XX 词典（以 1.1 键为桥）。

用法（stdlib-only，可复跑）：
    python scripts/z1_derive.py [--jar <1.1.jar路径>] [--out dicts/]

产物：
    dicts/en-zh_CN.tsv   列: en_value \t target \t src_keys \t class
    dicts/en-zh_TW.tsv   同上
    dicts/z1-stats.md    键数/去重值数/Ambiguous/占位符异常/UNTRANSLATED 统计

分类账语义（案卷②约定）：
    - UNTRANSLATED        目标值==en 值（未翻译），不计覆盖，不进词典主表（单列 class 标注）。
    - AMBIGUOUS           多个 1.1 键的 en_US 值全等（归一化前）但目标值不同——不自动选。
    - PLACEHOLDER-MISMATCH 值含 %s/%d/%1$s 类占位符，且 en 与目标的占位符集合不一致。
    - OK                  正常一对一词条。
"""
import argparse
import os
import re
import sys
import zipfile
from collections import OrderedDict

# 占位符：经典 String.format 风格 %s/%d/%f/%x，含位置式 %1$s
PLACEHOLDER_RE = re.compile(r'%(\d+\$)?[sdfx]')

# DNT（do-not-translate）键表：值流向可编辑 GuiTextField 初值的键不进出品词典。
# 依据案卷④ C4 活证：GuiTextField 聚焦态 drawString(text+"_") 把光标拼进串——
# 同串失焦 HIT/聚焦 MISS → 中英交替闪烁（New World 实锤）。静态面无法从绘制层
# 区分编辑态，交付侧最简解=键不入典（两态一致显原文英文，零闪烁零成本）。
# 核实（2026-12-05）：selectWorld.newWorld 全 lang 唯一值"New World"键，消费面
# 仅 GuiCreateWorld 输入框初值（b1.7.3 fj / 1.1 vt，常量池封闭枚举），砍之零连带。
DNT_KEYS = {
    'selectWorld.newWorld',  # "New World" = GuiCreateWorld 世界名输入框初值
}


def read_lang(zf, name):
    """读 1.1 的 lang 文件：UTF-8、CRLF、key=value、无注释语义（防御性跳过 # 行）。"""
    with zf.open(name) as f:
        text = f.read().decode('utf-8', errors='replace')
    out = OrderedDict()
    for line in text.splitlines():
        line = line.strip('\ufeff')
        if not line or line.startswith('#'):
            continue
        if '=' not in line:
            continue
        key, val = line.split('=', 1)
        out[key.strip()] = val
    return out


def ph_tokens(s):
    """占位符 token 列表，用于 en/target 计数比对。"""
    return [m.group(0) for m in PLACEHOLDER_RE.finditer(s)]


def derive(zf, target_name):
    """以 1.1 键为桥派生 en→target，返回 (rows, stats)。"""
    en = read_lang(zf, 'lang/en_US.lang')
    try:
        tg = read_lang(zf, 'lang/%s.lang' % target_name)
    except KeyError:
        return None, None

    # 键桥配对
    pairs = []  # (key, en_val, tgt_val)
    for k, ev in en.items():
        if k in tg:
            pairs.append((k, ev, tg[k]))

    # 先标记 UNTRANSLATED（值全等）
    translated = [(k, ev, tv) for (k, ev, tv) in pairs if ev != tv]
    untranslated_keys = [k for (k, ev, tv) in pairs if ev == tv]

    # 按 en 值分组，找 Ambiguous（同 en 值、不同目标值）
    by_en = OrderedDict()
    for k, ev, tv in translated:
        by_en.setdefault(ev, []).append((k, tv))

    rows = []
    dnt_dropped = []
    n_ambiguous_groups = 0
    n_ambiguous_keys = 0
    n_ph_mismatch = 0
    for ev, lst in by_en.items():
        if all(k in DNT_KEYS for k, _ in lst):
            # 该 en 值的全部来源键都是 DNT → 不进出品词典（记审计账）
            dnt_dropped.append('%s\t%s\t%s' % (ev, lst[0][1], ';'.join(k for k, _ in lst)))
            continue
        targets = {tv for _, tv in lst}
        keys = ';'.join(k for k, _ in lst)
        if len(targets) > 1:
            # 多个键 en 值相同但译文不同 → 不自动选，单列
            cls = 'AMBIGUOUS'
            n_ambiguous_groups += 1
            n_ambiguous_keys += len(lst)
            tv_show = ' | '.join(sorted(targets))  # 并列展示，不选
        else:
            tv_show = lst[0][1]
            if PLACEHOLDER_RE.search(ev) or PLACEHOLDER_RE.search(tv_show):
                if sorted(ph_tokens(ev)) != sorted(ph_tokens(tv_show)):
                    cls = 'PLACEHOLDER-MISMATCH'
                    n_ph_mismatch += 1
                else:
                    cls = 'OK'
            else:
                cls = 'OK'
        rows.append((ev, tv_show, keys, cls))

    stats = {
        'target': target_name,
        'en_keys': len(en),
        'target_keys': len(tg),
        'bridged_keys': len(pairs),
        'untranslated': len(untranslated_keys),
        'untranslated_keys': untranslated_keys,
        'distinct_en_values': len(by_en),
        'ambiguous_groups': n_ambiguous_groups,
        'ambiguous_keys': n_ambiguous_keys,
        'placeholder_mismatch': n_ph_mismatch,
        'dnt_dropped': dnt_dropped,
        'ok': sum(1 for r in rows if r[3] == 'OK'),
    }
    return rows, stats


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--jar', default=os.path.expandvars(r'%APPDATA%\.betacraft\versions\1.1.jar'))
    ap.add_argument('--out', default=os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'dicts'))
    args = ap.parse_args()

    os.makedirs(args.out, exist_ok=True)
    with zipfile.ZipFile(args.jar) as zf:
        langs = sorted(n[5:-5] for n in zf.namelist() if n.startswith('lang/') and n.endswith('.lang'))
        print('jar 内 .lang 语言数: %d' % len(langs))
        all_stats = []
        for tgt in ('zh_CN', 'zh_TW'):
            if tgt not in langs:
                print('[WARN] %s 不在 1.1 lang 中' % tgt, file=sys.stderr)
                continue
            rows, st = derive(zf, tgt)
            all_stats.append(st)
            out_tsv = os.path.join(args.out, 'en-%s.tsv' % tgt)
            with open(out_tsv, 'w', encoding='utf-8', newline='') as f:
                f.write('en_value\ttarget\tsrc_keys\tclass\n')
                for ev, tv, keys, cls in rows:
                    # TSV 防串列：制表/换行转空格
                    f.write('%s\t%s\t%s\t%s\n' % (
                        ev.replace('\t', ' '), tv.replace('\t', ' '), keys, cls))
            print('写出 %s (%d 行)' % (out_tsv, len(rows)))

        # languages.txt 在场性核对（zh_TW 在 1.1 是否存在）
        langstxt = zf.read('lang/languages.txt').decode('utf-8', errors='replace')

    # 统计文档
    md = ['# Z1 派生词典统计（1.1 jar lang 派生）', '',
          '- 源 jar: 1.1（本地工作台 minecraft-client/1.1.jar，SHA1 见案卷①）',
          '- languages.txt 在场核对: zh_CN=%s zh_TW=%s' % (
              'zh_CN=' in langstxt, 'zh_TW=' in langstxt),
          '- 生成: `python scripts/z1_derive.py`', '']
    for st in all_stats:
        md += [
            '## en→%s' % st['target'], '',
            '| 指标 | 值 |', '|---|---|',
            '| en_US 键数 | %d |' % st['en_keys'],
            '| 目标键数 | %d |' % st['target_keys'],
            '| 键桥配对数 | %d |' % st['bridged_keys'],
            '| 去重 en 值数（词典行数） | %d |' % st['distinct_en_values'],
            '| UNTRANSLATED（值全等，不计覆盖） | %d |' % st['untranslated'],
            '| AMBIGUOUS 组数 | %d |' % st['ambiguous_groups'],
            '| AMBIGUOUS 涉及键数 | %d |' % st['ambiguous_keys'],
            '| PLACEHOLDER-MISMATCH | %d |' % st['placeholder_mismatch'],
            '| DNT 砍除（编辑框初值类，④C4） | %d |' % len(st['dnt_dropped']),
            '| OK | %d |' % st['ok'],
            '',
        ]
        if st['dnt_dropped']:
            md += ['<details><summary>DNT 砍除清单（%d）</summary>' % len(st['dnt_dropped']), '',
                   '```', '\n'.join(st['dnt_dropped']), '```', '', '</details>', '']
        if st['untranslated_keys']:
            md += ['<details><summary>UNTRANSLATED 键清单（%d）</summary>' % len(st['untranslated_keys']), '',
                   '```', '\n'.join(st['untranslated_keys']), '```', '', '</details>', '']
    out_md = os.path.join(args.out, 'z1-stats.md')
    with open(out_md, 'w', encoding='utf-8') as f:
        f.write('\n'.join(md))
    print('写出 %s' % out_md)


if __name__ == '__main__':
    main()
