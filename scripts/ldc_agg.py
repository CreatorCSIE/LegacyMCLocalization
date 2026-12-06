# -*- coding: utf-8 -*-
"""
ldc 候选聚合腿（案卷⑮）：跨版 G 族 CAND 去重 × 活跑 misslog 全史对榫。
前置=scripts/ldc_scan.py 已跑（out/phase2/ldc/*-cand.tsv）。

用法：python scripts/ldc_agg.py [--ldc out/phase2/ldc] [--live out/phase1/live]
产物：ldc/agg-g-cand.tsv  列: versions \t hist \t string \t auth26
"""
import argparse
import glob
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--ldc', default=os.path.join(ROOT, 'out', 'phase2', 'ldc'))
    ap.add_argument('--live', default=os.path.join(ROOT, 'out', 'phase1', 'live'))
    args = ap.parse_args()
    rows = {}  # string -> [versions, auth26]
    for f in glob.glob(os.path.join(args.ldc, '*-cand.tsv')):
        ver = os.path.basename(f)[:-9]
        with open(f, encoding='utf-8') as fh:
            next(fh)
            for line in fh:
                p = line.rstrip('\n').split('\t')
                if len(p) < 5 or p[3] != 'G':
                    continue
                r = rows.setdefault(p[0], [set(), p[4]])
                r[0].add(ver)
                if p[4] and not r[1]:
                    r[1] = p[4]
    # 活跑全史（AGENTS.md §1：misslog*.txt 全量 grep，禁单局）
    live = set()
    pat = re.compile(r'^L10N\|(?:MISS|SEG|TPL)\|\d+\|(.*)$')
    nfiles = 0
    for f in glob.glob(os.path.join(args.live, 'misslog*.txt')):
        nfiles += 1
        with open(f, encoding='utf-8', errors='replace') as fh:
            for line in fh:
                m = pat.match(line.rstrip('\n'))
                if m:
                    live.add(m.group(1))
    out = os.path.join(args.ldc, 'agg-g-cand.tsv')
    with open(out, 'w', encoding='utf-8', newline='') as f:
        f.write('versions\thist\tstring\tauth26\n')
        for s, (vs, auth) in sorted(rows.items(), key=lambda x: (-len(x[1][0]), x[0])):
            f.write('%d\t%s\t%s\t%s\n' % (len(vs), 'LIVE' if s in live else '-',
                                          s.replace('\t', ' '), auth))
    n_live = sum(1 for s, r in rows.items() if s in live)
    print('misslog 全史=%d 枚；G-CAND distinct=%d  live-observed=%d  fresh=%d  -> %s'
          % (nfiles, len(rows), n_live, len(rows) - n_live, out))

if __name__ == '__main__':
    main()
