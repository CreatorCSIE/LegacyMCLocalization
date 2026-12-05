# -*- coding: utf-8 -*-
"""
Z1 命中率测量（静态代理）：era 语料逐串查 Z1 en→XX 词典，分代出账。

用法（stdlib-only，可复跑，需先跑 z1_derive.py 与 era_corpus.py）：
    python scripts/z1_hitrate.py

产物：docs/research/phase0/z1-hitrate.md（案卷②初稿）
分类：Exact（全等）/ Normalized（strip+空白折叠+大小写归一后等）/ miss；
     命中 AMBIGUOUS 词典行单列 Ambiguous；命中 PLACEHOLDER-MISMATCH 行单列。
"""
import os
import re
import sys
from collections import OrderedDict

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DICTS = os.path.join(ROOT, 'dicts')
CORPUS = os.path.join(ROOT, 'data', 'raw', 'era-corpus')
OUTMD = os.path.join(ROOT, 'docs', 'research', 'phase0', 'z1-hitrate.md')

ERAS = ['c0.30-c', 'inf-20100327', 'b1.7.3', 'b1.9-pre1']
TARGETS = ['zh_CN', 'zh_TW']

WS_RE = re.compile(r'\s+')

def norm(s):
    """归一：strip + 内部空白折叠 + 大小写归一。"""
    return WS_RE.sub(' ', s.strip()).casefold()

def load_dict(path):
    exact = OrderedDict()   # en_value -> (target, class)
    for line in open(path, encoding='utf-8'):
        if line.startswith('en_value'):
            continue
        parts = line.rstrip('\n').split('\t')
        if len(parts) < 4:
            continue
        ev, tv, keys, cls = parts[0], parts[1], parts[2], parts[3]
        exact[ev] = (tv, cls, keys)
    return exact

def load_corpus(path):
    rows = []
    for line in open(path, encoding='utf-8'):
        if line.startswith('string'):
            continue
        parts = line.rstrip('\n').split('\t')
        if len(parts) < 3:
            continue
        rows.append((parts[0], parts[1], parts[2]))
    return rows

def measure(corpus, dic):
    """返回统计 dict + miss 清单。"""
    # 归一索引：norm(en) -> 该 norm 键下所有词典行
    norm_index = {}
    for ev, (tv, cls, keys) in dic.items():
        norm_index.setdefault(norm(ev), []).append((ev, tv, cls, keys))

    st = {k: 0 for k in ('total', 'exact', 'exact_amb', 'exact_phm',
                         'norm', 'norm_amb', 'norm_multi', 'miss')}
    misses = []
    seen = set()
    for s, src, kind in corpus:
        if s in seen:
            continue
        seen.add(s)
        st['total'] += 1
        if s in dic:
            tv, cls, keys = dic[s]
            if cls == 'AMBIGUOUS':
                st['exact_amb'] += 1
            elif cls == 'PLACEHOLDER-MISMATCH':
                st['exact_phm'] += 1
            else:
                st['exact'] += 1
            continue
        cand = norm_index.get(norm(s))
        if cand:
            targets = {c[1] for c in cand if c[2] not in ('AMBIGUOUS', 'PLACEHOLDER-MISMATCH')}
            has_amb = any(c[2] == 'AMBIGUOUS' for c in cand)
            has_phm = any(c[2] == 'PLACEHOLDER-MISMATCH' for c in cand)
            if len(cand) > 1:
                st['norm_multi'] += 1     # 归一后撞多个词典行
            elif has_amb:
                st['norm_amb'] += 1
            elif has_phm:
                st['norm_amb'] += 1       # 占位符异常并入"需人工"桶
            else:
                st['norm'] += 1
            continue
        st['miss'] += 1
        misses.append((s, src, kind))
    return st, misses

def pct(n, d):
    return '%.1f%%' % (100.0 * n / d) if d else '-'

def main():
    dicts = {t: load_dict(os.path.join(DICTS, 'en-%s.tsv' % t)) for t in TARGETS}
    corpora = {}
    for era in ERAS:
        p = os.path.join(CORPUS, era + '.tsv')
        if os.path.exists(p):
            corpora[era] = load_corpus(p)

    results = {}   # (era, target) -> (st, misses)
    for era in ERAS:
        if era not in corpora:
            continue
        for t in TARGETS:
            results[(era, t)] = measure(corpora[era], dicts[t])

    # ---- 漂移样本自检 ----
    checks = []
    for probe, era in (('Game menu', 'b1.7.3'), ('Mods and Texture Packs', 'b1.7.3'),
                       ('Done', 'b1.7.3'), ('Back to title screen', 'b1.7.3')):
        st, misses = results.get((era, 'zh_CN'), (None, []))
        hit = any(m[0] == probe for m in misses)
        checks.append((probe, era, 'MISS' if hit else 'HIT'))

    # ---- 写案卷 ----
    md = []
    md.append('# 案卷②（初稿）：Z1 派生层命中率分代实测（静态代理）')
    md.append('')
    md.append('> 状态：初步探索。静态代理测量（jar 内可见串 × 1.1 派生词典），'
              '**活体 miss-log 待案卷④**。判决对象 H2。')
    md.append('')
    md.append('## 一、现象')
    md.append('')
    md.append('- 1.1 jar `lang/` 实测 **56 个 .lang**（基线记 55，差 1）；en_US 非空行 **722**（基线口径）'
              '但含重复键 `entity.Arrow.name`（=Arrow / =arrow，Properties 后值覆盖），有效唯一键 **721**。')
    md.append('- zh_TW 在 1.1 在场，但缺 `potion.potency.0` 一键（720 键）。')
    md.append('- **基线修正**：beta 与 1.1 的暂停菜单标题均为硬编码 `"Game menu"`（小写 m，'
              'b1.7.3 `oz.class` / 1.1 `kk.class` javap ldc 实证）；1.1 jar（lang+字节码）**不存在** '
              '`"Pause Menu"` 串。任务基线"beta Game Menu vs 1.1 Pause Menu"的漂移样本前提不成立，'
              '改用真实漂移样本 `menu.mods`：b1.7.3 `"Mods and Texture Packs"` → 1.1 `"Texture Packs"`。')
    md.append('- 基线修正：c0.30-c Gui 系实名在 `com/mojang/minecraft/e/` 包（非 font 包）；'
              'inf-0327 在 `net/minecraft/client/c/` 包。`e.m/e.h`、`c.l/c.m` 类文件存在但包路径与基线所述不同。')
    md.append('')
    md.append('## 二、证据行（可复跑）')
    md.append('')
    md.append('```')
    md.append('python scripts/z1_derive.py            # 1.1 jar -> dicts/en-zh_{CN,TW}.tsv + z1-stats.md')
    md.append('python scripts/era_corpus.py           # 4 代 jar -> data/raw/era-corpus/*.tsv')
    md.append('python scripts/z1_hitrate.py           # 本卷：语料 × 词典 -> 分代命中账')
    md.append('```')
    md.append('')
    md.append('（jar 来源：1.1=本地取证工作台 minecraft-client/1.1.jar；其余=.betacraft/versions 原始件。'
              'SHA1 指针同案卷①。）')
    md.append('')
    md.append('### 分代命中率（Unique 串口径）')
    md.append('')
    for t in TARGETS:
        md.append('**en→%s**' % t)
        md.append('')
        md.append('| 代带 | 语料串 | Exact | Normalized | Ambiguous 命中 | 占位符异常命中 | miss | 命中率 |')
        md.append('|---|---|---|---|---|---|---|---|')
        for era in ERAS:
            if (era, t) not in results:
                continue
            st, _ = results[(era, t)]
            tot = st['total']
            hit = st['exact'] + st['norm'] + st['norm_multi']
            md.append('| %s | %d | %d (%s) | %d (%s) | %d | %d | %d (%s) | %s |' % (
                era, tot,
                st['exact'], pct(st['exact'], tot),
                st['norm'] + st['norm_multi'], pct(st['norm'] + st['norm_multi'], tot),
                st['exact_amb'] + st['norm_amb'],
                st['exact_phm'],
                st['miss'], pct(st['miss'], tot),
                pct(hit, tot)))
        md.append('')
    md.append('### beta 带 lang-value / 硬编码 分层（zh_CN）')
    md.append('')
    md.append('| 代带 | 层 | 串数 | 命中 | miss |')
    md.append('|---|---|---|---|---|')
    for era in ('b1.7.3', 'b1.9-pre1'):
        if (era, 'zh_CN') not in results:
            continue
        st, misses = results[(era, 'zh_CN')]
        corpus = corpora[era]
        uniq = OrderedDict((s, k) for s, _, k in corpus)
        missset = {m[0] for m in misses}
        for layer in ('lang-value', 'hardcoded'):
            n = sum(1 for k in uniq.values() if (k == 'lang-value') == (layer == 'lang-value'))
            m = sum(1 for s, k in uniq.items() if ((k == 'lang-value') == (layer == 'lang-value')) and s in missset)
            md.append('| %s | %s | %d | %d | %d |' % (era, layer, n, n - m, m))
    md.append('')
    md.append('### 漂移样本自检')
    md.append('')
    md.append('| 样本 | 出处 | 判定 | 预期 |')
    md.append('|---|---|---|---|')
    expect = {'Game menu': 'MISS(1.1 lang 无此值,硬编码)', 'Mods and Texture Packs': 'MISS(值漂移)',
              'Done': 'HIT', 'Back to title screen': 'HIT'}
    for probe, era, verdict in checks:
        md.append('| "%s" | %s | %s | %s |' % (probe, era, verdict, expect[probe]))
    md.append('')
    md.append('### miss 全清单（=Z2/Z3a 自译预算）')
    md.append('')
    for t in TARGETS:
        md.append('**en→%s**' % t)
        for era in ERAS:
            if (era, t) not in results:
                continue
            st, misses = results[(era, t)]
            md.append('')
            md.append('<details><summary>%s（%d 条）</summary>' % (era, len(misses)))
            md.append('')
            md.append('| 串 | 来源 | 层 |')
            md.append('|---|---|---|')
            for s, src, kind in misses:
                md.append('| %s | %s | %s |' % (s.replace('|', '\\|'), src, kind))
            md.append('')
            md.append('</details>')
        md.append('')
    md.append('## 三、判决（H2 静态侧初判）')
    md.append('')
    lines = []
    for t in TARGETS:
        order = []
        for era in ERAS:
            if (era, t) in results:
                st, _ = results[(era, t)]
                tot = st['total']
                hit = st['exact'] + st['norm'] + st['norm_multi']
                order.append((era, hit / tot if tot else 0))
        rank = ' > '.join('%s(%.0f%%)' % (e, h * 100) for e, h in sorted(order, key=lambda x: -x[1]))
        bands = {'b1.7.3': 'beta', 'b1.9-pre1': 'beta', 'inf-20100327': 'infdev', 'c0.30-c': 'classic'}
        by_band = {}
        for e, h in order:
            by_band.setdefault(bands[e], []).append(h)
        mag = '；'.join('%s带≈%.0f%%' % (b, sum(v) / len(v) * 100)
                        for b, v in (('beta', by_band.get('beta', [])),
                                     ('infdev', by_band.get('infdev', [])),
                                     ('classic', by_band.get('classic', []))) if v)
        lines.append('- **%s**：命中率量级=分带（%s）；代际排序 %s' % (t, mag, rank))
    md += lines
    for t in TARGETS:
        allmiss = set()
        for era in ERAS:
            if (era, t) in results:
                allmiss |= {m[0] for m in results[(era, t)][1]}
        md.append('- **%s 自译预算**：四代 miss 去重共 **%d 串**（跨代重叠后；分代明细见 §二）。' % (t, len(allmiss)))
    md.append('- 派生层（Z1）对 beta 带 lang-value 覆盖极高，miss 集中在**值漂移**与**硬编码串**；'
              'Classic/Infdev 带无 lang 桥，命中率即"1.1 lang 恰好同值"的巧合率，硬编码串是 Z3a 主战场。')
    md.append('- 本卷为**静态代理测量**，活体 miss-log（真实渲染路径串集）待案卷④复核。')
    md.append('')
    md.append('## 四、置信级')
    md.append('')
    md.append('- **中**。理由：词典派生与语料提取均可复跑、数字确定；但语料=静态可见串全集，'
              '非活体实际渲染串（条件分支/动态拼接未覆盖），且 Ambiguous 判定基于 1.1 单代键桥。')
    md.append('')

    with open(OUTMD, 'w', encoding='utf-8') as f:
        f.write('\n'.join(md))
    # 控制台摘要
    print('写出 %s' % OUTMD)
    for t in TARGETS:
        for era in ERAS:
            if (era, t) in results:
                st, misses = results[(era, t)]
                tot = st['total']
                hit = st['exact'] + st['norm'] + st['norm_multi']
                print('%s × en→%s: total=%d exact=%d norm=%d amb=%d miss=%d hitrate=%s' % (
                    era, t, tot, st['exact'], st['norm'] + st['norm_multi'],
                    st['exact_amb'] + st['norm_amb'], st['miss'], pct(hit, tot)))
    print('漂移自检:', checks)

if __name__ == '__main__':
    main()
