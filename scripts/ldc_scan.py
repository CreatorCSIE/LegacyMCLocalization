# -*- coding: utf-8 -*-
"""
ldc 全量机械铺开扫描器（扩版序列第三阶，案卷⑮）：
目标版 jar 全部 .class 的常量池字符串（CONSTANT_String 全量，非抽样、非 GUI 族限定）
× 词典 × 本版 lang 值面 × 26.x 权威值桥 三向对账 → 分版硬编码候选清单。

用法（stdlib-only，可复跑）：
    python scripts/ldc_scan.py [--out out/phase2/ldc] [versionId ...]
    缺省 versionId = 代表带清单（Classic→RC 主干，禁 dev/变体）。

产物（out/ 为 gitignore 区，账目进案卷⑮）：
    ldc/<version>.tsv   列: string \t kind \t refs \t src \t auth26
    ldc/summary.txt     分版×分类计数 + 候选×权威桥命中账

kind 判据（顺序即优先级）：
    DICT     =词典 exact 键（OK/SHADOW 门后实表）→ exact 腿已覆盖
    ZHOUT    =等于词典某 zh 值 → 译文输出面（幂等透传）
    FRAG     =含 % 占位 → 模板/拼接碎片（translate 腿/挂账面）
    LANGVAL  =等于本版 en_US.lang 值（且不在词典）→ lang 供给缺口账
    DNT      =启发式噪声（键引用/路径/URL/描述符/字符表/内部 id/纯格式码…）
    CAND     =其余人读英文串 → 硬编码候选，待裁决（auth26 列=26.x 值桥命中）
"""
import argparse
import json
import os
import re
import struct
import sys
import zipfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from era_corpus import properties_load, class_names  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
VERSIONS = os.path.expandvars(r'%APPDATA%\.betacraft\versions')
# 权威桥源（26.3 jar + 26.x assets index，AGENTS.md 附录 A1=本机取证通路）：
# 路径不落仓——从本机未跟踪文件 out/phase2/ldc-auth.cfg 读（3 行：jar / index / objects 根），
# 缺席=桥空并 WARN，其余账目不受影响。
AUTH_CFG = os.path.join(ROOT, 'out', 'phase2', 'ldc-auth.cfg')

# 代表带主干（Classic→RC，与活跑/verscan 带对齐；1.1 不在注入面）
BAND = ['c0.30-c', 'inf-20100327', 'a1.0.15', 'a1.2.6',
        'b1.0', 'b1.2_01', 'b1.5_01', 'b1.6.6', 'b1.7.3', 'b1.8.1',
        'b1.9-pre1', 'b1.9-pre6', '1.0.0-rc1', '1.0.0']

# ---------- 词典（与 L10n.init 同门：class 列仅 OK/SHADOW/空 入实表） ----------

def load_dict(path):
    keys, vals = set(), set()
    with open(path, encoding='utf-8') as f:
        for line in f:
            line = line.rstrip('\n')
            if not line or line.startswith('#') or line.startswith('en_value'):
                continue
            p = line.split('\t')
            if len(p) >= 4 and p[3] and p[3] not in ('OK', 'SHADOW'):
                continue
            if len(p) >= 2 and p[0] and p[1]:
                keys.add(p[0])
                vals.add(p[1])
    return keys, vals

# ---------- 26.x 权威值桥（en_us 值 → zh_cn 值，同键对榫） ----------

def load_auth(cfg_path):
    """en(26.3 jar) × zh(26.x index34 主源) 同键值桥。配置缺席/读败=桥空并 WARN。"""
    if not os.path.exists(cfg_path):
        print('[WARN] 权威源配置缺席 %s（auth26 列全空）' % cfg_path, file=sys.stderr)
        return {}
    lines = [l.strip() for l in open(cfg_path, encoding='utf-8') if l.strip()]
    if len(lines) < 3:
        print('[WARN] 权威源配置不足 3 行', file=sys.stderr)
        return {}
    jar, index, assets = lines[0], lines[1], lines[2]
    en = {}
    if os.path.exists(jar):
        with zipfile.ZipFile(jar) as zf:
            if 'assets/minecraft/lang/en_us.json' in zf.namelist():
                en = json.loads(zf.read('assets/minecraft/lang/en_us.json').decode('utf-8', 'replace'))
            else:
                print('[WARN] jar 无 en_us.json', file=sys.stderr)
    else:
        print('[WARN] 权威 jar 缺席: %s' % jar, file=sys.stderr)
    zh = {}
    try:
        idx = json.load(open(index, encoding='utf-8'))
        obj = idx['objects']['minecraft/lang/zh_cn.json']
        h = obj['hash']
        zh = json.load(open(os.path.join(assets, h[:2], h), encoding='utf-8'))
    except Exception as e:
        print('[WARN] zh 主源读取失败: %s' % e, file=sys.stderr)
    if not en or not zh:
        return {}
    bridge = {}
    for k, v in en.items():
        if k in zh and isinstance(v, str):
            bridge.setdefault(v.strip(), set()).add(zh[k].strip())
    return bridge

# ---------- class 常量池全量字符串 ----------

def class_strings(data):
    """返回该 class 常量池全部 CONSTANT_String 值（modified UTF-8，容错替换）。"""
    if len(data) < 10 or data[:4] != b'\xca\xfe\xba\xbe':
        return None
    cp_count = struct.unpack_from('>H', data, 8)[0]
    utf8 = {}
    str_idx = []
    pos = 10
    idx = 1
    try:
        while idx < cp_count:
            tag = data[pos]
            pos += 1
            if tag == 1:  # Utf8
                ln = struct.unpack_from('>H', data, pos)[0]
                utf8[idx] = data[pos + 2:pos + 2 + ln].decode('utf-8', 'replace')
                pos += 2 + ln
            elif tag == 8:  # String
                str_idx.append(struct.unpack_from('>H', data, pos)[0])
                pos += 2
            elif tag in (7, 16, 19, 20):
                pos += 2
            elif tag == 15:
                pos += 3
            elif tag in (3, 4, 9, 10, 11, 12, 17, 18):
                pos += 4
            elif tag in (5, 6):  # Long/Double 占两槽
                pos += 8
                idx += 2
                continue
            else:
                return None  # 未知 tag：判解析失败（该 class 计入 unparsed，不静默吞）
            idx += 1
    except struct.error:
        return None
    return [utf8.get(i, '') for i in str_idx]

# ---------- DNT 启发（era_corpus.classify_ldc 续卷，噪声面收紧） ----------

KEY_RE = re.compile(r'^[a-z][a-zA-Z0-9]*(\.[a-zA-Z0-9_]+)+$')            # gui.xxx / options.foo
TECH_RE = re.compile(r'^(UTF-8|ASCII|ISO-8859-1|windows-1252|file|C\+\+|LWJGL.*|OpenGL.*'
                     r'|java[a-zA-Z0-9_.]*|javax[a-zA-Z0-9_.]*)$', re.I)
PATH_RE = re.compile(r'^/|\.png$|\.txt$|\.dat$|\.jpg$|\.ogg$|\.wav$|\.zip$|\.json$|\.xml$'
                     r'|\.class$|\.java$|\.properties$|/gui/|/terrain|/background')
URL_RE = re.compile(r'^https?://|www\.')
DESC_RE = re.compile(r'^\([A-Za-z0-9_\[\]/;.]*\)[A-Za-z0-9_\[\]/;]+$')   # JVM 描述符形（无空格，案卷⑯坑账三：前导括号吞真 UI）
CLASSREF_RE = re.compile(r'^[a-z]+(/[a-zA-Z0-9$_]+)+$')
FMT_RE = re.compile(r'^[\s§&]*$')                                        # 纯空白/码引子
CODE_STRIP = re.compile(r'[§&][0-9a-fA-FkKlLmMnNoOrR]|[\s§&]')

def is_fmt_only(t):
    """仅当含 §/& 且剥码后为空才判格式码面（防吞 'Alban'/'flame' 类纯字母串）。"""
    return ('§' in t or '&' in t) and not CODE_STRIP.sub('', t)
NUM_RE = re.compile(r'^[0-9.,:%\-+xX/ ]+$')
PLACE_RE = re.compile(r'^\{[01]\}$|^\{.*\}$')                            # {0} 类占位
EXT_NOISE = {'online-mode', 'username', 'sessionid', 'fullscreen', 'server-name'}
REGEX_RE = re.compile(r'\[[a-zA-Z]')  # [mM] 类字符组 + 锚点/通配 → 正则面

def is_dnt(s):
    t = s.strip()
    if not t or len(t) <= 1:
        return 'empty/1ch'
    if FMT_RE.match(t) or is_fmt_only(t):
        return 'fmt-only'
    if NUM_RE.match(t):
        return 'numeric'
    if PLACE_RE.match(t):
        return 'brace-placeholder'
    if KEY_RE.match(t) and ' ' not in t:
        return 'key-ref'
    if PATH_RE.search(t):
        return 'path'
    if URL_RE.search(t):
        return 'url'
    if DESC_RE.match(t) or (';' in t and '/' in t):
        return 'descriptor'
    if CLASSREF_RE.match(t) and ' ' not in t:
        return 'class-ref'
    if TECH_RE.match(t):
        return 'tech'
    if t in EXT_NOISE:
        return 'config-key'
    if re.fullmatch(r'[0-9a-fA-F]+', t) and len(t) > 4:
        return 'hex'
    if 'abcdefghijklmnopqrstuvwxyz' in t or 'ABCDEFGHIJKLMNOPQRSTUVWXYZ' in t:
        return 'charset-table'
    if REGEX_RE.search(t) and (t.startswith('^') or t.endswith('$') or '.*' in t):
        return 'regex'
    if 'JsonNode' in t:
        return 'json-lib'
    if re.fullmatch(r'[A-Z][a-z0-9]+(?:[A-Z][a-z0-9]*)+[A-Za-z0-9]*', t):
        return 'pascal-ident'      # 多峰驼峰无空格=标识符样式（SpawnX/RandomLevelSource）
    if ' ' not in t and re.match(r'^[a-z]', t) and not t.endswith('.'):
        return 'internal-id'          # 全小写无空格 → 内部 id/字段名样式
    if re.match(r'^[a-z][a-zA-Z0-9]*[A-Z]', t) and ' ' not in t:
        return 'camelCase'            # 驼峰单词=代码标识符样式
    if re.search(r'^[A-Z][A-Z_0-9]+$', t):
        return 'CONST_NAME'
    return None

# ---------- GUI 族近侧标记（era_corpus 锚点法续卷：含 "Game menu" 类→上溯根基→BFS 后代） ----------

def gui_family(classes):
    """classes: {entry: (this_full, super_full_or_None, raw)}。
    beta 带锚点="Game menu" 类→上溯根基→BFS 后代；
    Classic/Infdev 无该锚→回退="Generate new level" 锚类所在包全体（era_corpus 包前缀法定案）。
    返回 GUI 族 entry 集。"""
    supermap = {t: s for t, (t, s, b) in classes.items()}
    anchor = next((tt for t, (tt, s, b) in classes.items() if b'Game menu' in b), None)
    if anchor is not None:
        cur = supermap.get(anchor)
        chain = [anchor]
        while cur and cur in supermap and cur != 'java/lang/Object':
            chain.append(cur)
            cur = supermap.get(cur)
        root = chain[-1]
        frontier, seen = {root}, {root}
        while frontier:
            nxt = {t for t, s in supermap.items() if s in frontier and t not in seen}
            seen |= nxt
            frontier = nxt
        inv = {t: e for e, (t, s, b) in classes.items()}
        return {inv[t] for t in seen if t in inv}
    anchor2 = next((e for e, (t, s, b) in classes.items() if b'Generate new level' in b), None)
    if anchor2 is not None:
        pkg = anchor2.rsplit('/', 1)[0] + '/' if '/' in anchor2 else ''
        return {e for e in classes if (e.rsplit('/', 1)[0] + '/' if '/' in e else '') == pkg}
    return set()

# ---------- 分版扫描 ----------

def scan_jar(jar, dict_keys, dict_vals, auth):
    rows = {}        # string -> [kind, refs, src, fam, auth26]
    classes = {}     # entry -> (this_full, super_full, raw)
    unparsed = 0
    lang_vals = set()
    with zipfile.ZipFile(jar) as zf:
        names = zf.namelist()
        if 'lang/en_US.lang' in names:
            props = properties_load(zf.read('lang/en_US.lang').decode('iso-8859-1'))
            lang_vals = {v.strip() for v in props.values() if v and v.strip()}
        for n in names:
            if not n.endswith('.class') or n.startswith('META-INF'):
                continue
            data = zf.read(n)
            tn, sn = class_names(data)
            classes[n] = (tn or n[:-6], sn, data)
    guis = gui_family(classes)
    for entry, (tn, sup, data) in classes.items():
        ss = class_strings(data)
        if ss is None:
            unparsed += 1
            continue
        g = entry in guis
        short = entry[:-6].split('/')[-1]
        for s in ss:
            r = rows.get(s)
            if r is not None:
                r[1] += 1
                if g and r[3] != 'G':
                    r[3] = 'G'
                continue
            rows[s] = [None, 1, short, 'G' if g else '', '']
    for s, r in rows.items():
        t = s.strip()
        if s in dict_keys:
            kind = 'DICT'
        elif s in dict_vals or t in dict_vals:
            kind = 'ZHOUT'
        elif '%' in s and re.search(r'%[0-9]*\$?[sdf]', s):
            kind = 'FRAG'
        elif s in lang_vals:
            kind = 'LANGVAL'
        else:
            d = is_dnt(s)
            kind = 'DNT:' + d if d else 'CAND'
        r[0] = kind
        if kind in ('CAND', 'LANGVAL') and auth:
            hit = auth.get(t)
            if hit:
                r[4] = ' | '.join(sorted(hit))
    return rows, lang_vals, len(classes), unparsed, guis

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--out', default=os.path.join(ROOT, 'out', 'phase2', 'ldc'))
    ap.add_argument('--dict', default=os.path.join(ROOT, 'dicts', 'en-zh_CN.tsv'))
    ap.add_argument('--versions-dir', default=VERSIONS)
    ap.add_argument('--auth-cfg', default=AUTH_CFG)
    ap.add_argument('versions', nargs='*', default=None)
    args = ap.parse_args()
    os.makedirs(args.out, exist_ok=True)
    dict_keys, dict_vals = load_dict(args.dict)
    auth = load_auth(args.auth_cfg)
    print('词典键=%d zh值=%d 权威桥=%d' % (len(dict_keys), len(dict_vals), len(auth)))
    vers = args.versions or BAND
    summary = []
    for v in vers:
        jar = os.path.join(args.versions_dir, v + '.jar')
        if not os.path.exists(jar):
            print('[WARN] 缺 jar: %s' % jar, file=sys.stderr)
            continue
        rows, lang_vals, nclass, unparsed, guis = scan_jar(jar, dict_keys, dict_vals, auth)
        cand = sorted(((s, r) for s, r in rows.items() if r[0] == 'CAND'),
                      key=lambda x: (x[1][3] != 'G', -x[1][1], x[0]))
        lang_gap = sorted(((s, r) for s, r in rows.items() if r[0] == 'LANGVAL'),
                          key=lambda x: (-x[1][1], x[0]))
        frag = sum(1 for r in rows.values() if r[0] == 'FRAG')
        dnt = sum(1 for r in rows.values() if r[0].startswith('DNT:'))
        cand_g = sum(1 for r in rows.values() if r[0] == 'CAND' and r[3] == 'G')
        dst = os.path.join(args.out, v + '.tsv')
        with open(dst, 'w', encoding='utf-8', newline='') as f:
            f.write('string\tkind\trefs\tsrc\tfam\tauth26\n')
            for s, r in sorted(rows.items(), key=lambda x: (x[1][0], x[1][3] != 'G', -x[1][1], x[0])):
                f.write('%s\t%s\t%d\t%s\t%s\t%s\n' % (
                    s.replace('\t', ' ').replace('\n', '\\n').replace('\r', ''),
                    r[0], r[1], r[2], r[3], r[4]))
        hits = sum(1 for _, r in cand if r[4])
        lhits = sum(1 for _, r in lang_gap if r[4])
        summary.append('%-14s class=%-5d unparsed=%d GUI族=%-4d strings=%-5d DICT=%-4d ZHOUT=%-4d '
                       'FRAG=%-4d LANGVAL=%-3d(auth %d) DNT=%-5d CAND=%-4d(G=%d, auth %d) lang值面=%d'
                       % (v, nclass, unparsed, len(guis), len(rows),
                          sum(1 for r in rows.values() if r[0] == 'DICT'),
                          sum(1 for r in rows.values() if r[0] == 'ZHOUT'),
                          frag, len(lang_gap), lhits, dnt, len(cand), cand_g, hits, len(lang_vals)))
        print(summary[-1])
        # 候选细目单独再落一份便于裁决（G 面在前）
        with open(os.path.join(args.out, v + '-cand.tsv'), 'w', encoding='utf-8', newline='') as f:
            f.write('string\trefs\tsrc\tfam\tauth26\n')
            for s, r in cand:
                f.write('%s\t%d\t%s\t%s\t%s\n' % (s.replace('\t', ' ').replace('\n', '\\n'), r[1], r[2], r[3], r[4]))
    with open(os.path.join(args.out, 'summary.txt'), 'w', encoding='utf-8') as f:
        f.write('\n'.join(summary) + '\n')
    print('写出 %d 版 → %s' % (len(summary), args.out))

if __name__ == '__main__':
    main()
