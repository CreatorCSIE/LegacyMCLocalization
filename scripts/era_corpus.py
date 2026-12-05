# -*- coding: utf-8 -*-
"""
era 语料提取器：从各代原始 jar 提取"era 可见英文串"，供 Z1 命中率测量。

用法（stdlib-only + JDK8 javap 在 PATH，可复跑）：
    python scripts/era_corpus.py [--versions <.betacraft/versions>] [--out data/raw/era-corpus]

产物（data/raw/ 为 gitignore 区，中间件不入库）：
    era-corpus/b1.7.3.tsv        lang value 全集 + 硬编码 GUI 串（分节）
    era-corpus/b1.9-pre1.tsv     同上
    era-corpus/c0.30-c.tsv       Gui 系包 javap ldc 串
    era-corpus/inf-20100327.tsv  同上
列: string \t source \t kind   （kind: lang-value / hardcoded-gui）
"""
import argparse
import os
import re
import shutil
import struct
import subprocess
import sys
import tempfile
import zipfile

# ---------- Java Properties 解析（beta 用 Properties.load，ISO-8859-1） ----------

def _props_unescape(v):
    """Java Properties 值反转义：\\uXXXX、\\n\\t\\r\\\\ 等。"""
    parts = []
    j = 0
    while j < len(v):
        c = v[j]
        if c == '\\' and j + 1 < len(v):
            n = v[j + 1]
            if n == 'u' and j + 6 <= len(v):
                try:
                    parts.append(chr(int(v[j + 2:j + 6], 16)))
                    j += 6
                    continue
                except ValueError:
                    pass
            parts.append({'n': '\n', 't': '\t', 'r': '\r', '\\': '\\',
                          '=': '=', ':': ':', ' ': ' '}.get(n, n))
            j += 2
            continue
        parts.append(c)
        j += 1
    return ''.join(parts)

def properties_load(text):
    """最小 Java Properties 语义：#//! 注释、=/:/空格 分隔、反斜杠续行、\\uXXXX 转义。"""
    out = {}
    lines = text.replace('\r\n', '\n').replace('\r', '\n').split('\n')
    i = 0
    while i < len(lines):
        line = lines[i]
        # 续行：行尾奇数个反斜杠
        while re.search(r'(?:^|[^\\])(?:\\\\)*\\$', line) and i + 1 < len(lines):
            line = re.sub(r'\\$', '', line) + lines[i + 1].lstrip()
            i += 1
        i += 1
        s = line.lstrip()
        if not s or s[0] in '#!':
            continue
        m = re.match(r'^((?:\\.|[^\\=:\s])+)(?:\s*[=:]\s*|\s+)(.*)$', s)
        if m:
            key, val = _props_unescape(m.group(1)), _props_unescape(m.group(2))
        else:
            key, val = _props_unescape(s), ''
        out[key] = val
    return out

# ---------- class 文件解析：取 this/super 类名（定位 GUI 继承族） ----------

def class_names(data):
    """返回 (this_name, super_name)，仅解析常量池头部所需部分。"""
    if data[:4] != b'\xca\xfe\xba\xbe':
        return None, None
    cp_count = struct.unpack_from('>H', data, 8)[0]
    utf8 = {}
    cls = {}
    pos = 10
    idx = 1
    while idx < cp_count:
        tag = data[pos]
        pos += 1
        if tag == 1:  # Utf8
            ln = struct.unpack_from('>H', data, pos)[0]
            utf8[idx] = data[pos + 2:pos + 2 + ln].decode('utf-8', 'replace')
            pos += 2 + ln
        elif tag == 7:  # Class
            cls[idx] = struct.unpack_from('>H', data, pos)[0]
            pos += 2
        elif tag in (8, 16, 19, 20):  # String, MethodType, ...
            pos += 2
        elif tag == 15:  # MethodHandle
            pos += 3
        elif tag in (3, 4, 9, 10, 11, 12, 17, 18):
            pos += 4
        elif tag in (5, 6):  # Long/Double 占两槽
            pos += 8
            idx += 2
            continue
        else:
            return None, None
        idx += 1
    this_i, super_i = struct.unpack_from('>HH', data, pos + 2)
    tn = utf8.get(cls.get(this_i, -1))
    sn = utf8.get(cls.get(super_i, -1)) if super_i else None
    return tn, sn

# ---------- javap ldc 提取 ----------

def javap_ldc(class_file, class_name, workdir):
    """javap -c -p 提取 // String 常量行。返回字符串列表。"""
    try:
        r = subprocess.run(
            ['javap', '-c', '-p', '-classpath', workdir, class_name],
            capture_output=True, text=True, encoding='utf-8', errors='replace', timeout=60)
    except Exception as e:
        print('[WARN] javap 失败 %s: %s' % (class_name, e), file=sys.stderr)
        return []
    out = []
    for m in re.finditer(r'// String (.*)$', r.stdout, re.M):
        s = m.group(1)
        s = re.sub(r'\\u([0-9a-fA-F]{4})', lambda g: chr(int(g.group(1), 16)), s)
        out.append(s)
    return out

# ---------- 非 UI 串过滤 ----------

KEY_RE = re.compile(r'^[a-z][a-zA-Z0-9]*(\.[a-zA-Z0-9]+)+$')        # 翻译键样式 gui.xxx / selectWorld.create
TECH_RE = re.compile(r'^(UTF-8|ASCII|ISO-8859-1|windows-1252|file)$', re.I)
PATH_RE = re.compile(r'^/|\.png$|\.txt$|\.dat$|\.jpg$|\.ogg$')      # 资源路径
URL_RE = re.compile(r'^https?://')
DESC_RE = re.compile(r'^[L\[)|;/(]*\(|^L[a-z]+/|^\(|^<|^\)')        # 方法/字段描述符
CLASSREF_RE = re.compile(r'^[a-z]+(/[a-zA-Z0-9$_]+)+$')             # 类引用

def classify_ldc(s):
    """返回 (keep, kind)：kind in ('ui','key-ref','path','url','descriptor','noise','uncertain')"""
    t = s.strip()
    if not t:
        return False, 'noise'
    if KEY_RE.match(t) and ' ' not in t:
        return False, 'key-ref'
    if PATH_RE.search(t) or '://' in t:
        return False, 'path'
    if TECH_RE.match(t):
        return False, 'noise'
    if URL_RE.match(t):
        return False, 'url'
    if DESC_RE.match(t) or ';' in t and '/' in t:
        return False, 'descriptor'
    if CLASSREF_RE.match(t) and ' ' not in t:
        return False, 'descriptor'
    if len(t) <= 1 or re.fullmatch(r'[%sdfrn.\-]+', t):
        return False, 'noise'
    if re.fullmatch(r'[0-9a-fA-F]+', t) and len(t) > 4:
        return False, 'noise'   # hex 常量（0123456789abcdef 等）
    if 'abcdefghijklmnopqrstuvwxyz' in t:
        return False, 'noise'   # 字体字符集表
    if ' ' not in t and re.match(r'^[a-z]', t):
        return False, 'noise'   # 全小写无空格 → 内部 id 样式（missingno 等）
    if re.search(r'%[sd]|\$\{|\{[01]\}|^\.| $', s):
        return True, 'uncertain'   # 含格式符/可疑边界：保留并标注
    if not re.search(r'[A-Za-z]', t):
        return False, 'noise'
    return True, 'ui'

# ---------- 各代提取 ----------

def extract_beta(zf, era, tmpdir):
    """beta 带：lang/en_US.lang 值全集 + GUI 继承族硬编码串。"""
    entries = {}
    for n in zf.namelist():
        if n.endswith('.class'):
            entries[n] = zf.read(n)
    rows = []
    # 1) lang 值全集（Properties/ISO-8859-1）
    if 'lang/en_US.lang' in zf.namelist():
        props = properties_load(zf.read('lang/en_US.lang').decode('iso-8859-1'))
        for k, v in props.items():
            rows.append((v, 'lang:%s' % k, 'lang-value'))
    # 2) 硬编码 GUI：锚点=含 "Game menu" 的类 → 沿父链上溯到 GUI 根基类 → 收全部后代
    anchor = None
    for n, data in entries.items():
        if b'Game menu' in data:
            tn, sn = class_names(data)
            if tn:
                anchor = tn.split('/')[-1]
                break
    gui_classes = []
    root = None
    if anchor:
        # 上溯 super 链到根（super 不在 jar 内或为 Object 即停）
        supermap = {}
        for n, data in entries.items():
            tn, sn = class_names(data)
            if tn:
                supermap[tn.split('/')[-1]] = sn.split('/')[-1] if sn else None
        cur = supermap.get(anchor)
        chain = [anchor]
        while cur and cur in supermap and cur != 'java.lang.Object':
            chain.append(cur)
            cur = supermap.get(cur)
        root = chain[-1] if chain else anchor
        # BFS 收 root 的全部后代
        frontier = {root}
        seen = set(frontier)
        while frontier:
            nxt = set()
            for short, sn in supermap.items():
                if sn in frontier and short not in seen:
                    seen.add(short)
                    nxt.add(short)
            frontier = nxt
        gui_classes = sorted(seen - {root})
        # 写 class 到 tmpdir（根包，直接文件名）
        for n, data in entries.items():
            if n.split('/')[-1][:-6] in seen:
                with open(os.path.join(tmpdir, n), 'wb') as f:
                    f.write(data)
        for short in gui_classes:
            for s in javap_ldc(None, short, tmpdir):
                keep, kind = classify_ldc(s)
                if keep:
                    rows.append((s, 'class:%s' % short, 'hardcoded-gui' if kind == 'ui' else kind))
    return rows, root, gui_classes

def extract_package_gui(zf, era, tmpdir, pkg_prefix):
    """Classic/Infdev：Gui 系包全部类的 javap ldc 串。"""
    rows = []
    classes = [n for n in zf.namelist() if n.startswith(pkg_prefix) and n.endswith('.class')]
    for n in classes:
        data = zf.read(n)
        dest = os.path.join(tmpdir, n)
        os.makedirs(os.path.dirname(dest), exist_ok=True)
        with open(dest, 'wb') as f:
            f.write(data)
    for n in classes:
        cname = n[:-6].replace('/', '.')
        for s in javap_ldc(None, cname, tmpdir):
            keep, kind = classify_ldc(s)
            if keep:
                rows.append((s, 'class:%s' % cname, 'hardcoded-gui' if kind == 'ui' else kind))
    return rows, classes

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--versions', default=r'C:\Users\GAME\AppData\Roaming\.betacraft\versions')
    ap.add_argument('--out', default=None)
    args = ap.parse_args()
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    outdir = args.out or os.path.join(root, 'data', 'raw', 'era-corpus')
    os.makedirs(outdir, exist_ok=True)

    jobs = [
        ('b1.7.3', 'beta'), ('b1.9-pre1', 'beta'),
        ('c0.30-c', ('com/mojang/minecraft/e/')), ('inf-20100327', ('net/minecraft/client/c/')),
    ]
    for era, spec in jobs:
        jar = os.path.join(args.versions, era + '.jar')
        if not os.path.exists(jar):
            print('[WARN] 缺 jar: %s' % jar, file=sys.stderr)
            continue
        tmpdir = tempfile.mkdtemp(prefix='eracls_')
        with zipfile.ZipFile(jar) as zf:
            if spec == 'beta':
                rows, anchor, guis = extract_beta(zf, era, tmpdir)
                print('%s: GuiScreen 基类=%s 后代 GUI 类 %d 个: %s' % (era, anchor, len(guis), ' '.join(guis)))
            else:
                rows, classes = extract_package_gui(zf, era, tmpdir, spec)
                print('%s: Gui 包类 %d 个' % (era, len(classes)))
        shutil.rmtree(tmpdir, ignore_errors=True)
        # 去重（同串同来源）
        seen = set()
        uniq = []
        for r in rows:
            if r not in seen:
                seen.add(r)
                uniq.append(r)
        dst = os.path.join(outdir, era + '.tsv')
        with open(dst, 'w', encoding='utf-8', newline='') as f:
            f.write('string\tsource\tkind\n')
            for s, src, kind in uniq:
                f.write('%s\t%s\t%s\n' % (s.replace('\t', ' ').replace('\n', '\\n'), src, kind))
        n_lang = sum(1 for r in uniq if r[2] == 'lang-value')
        n_hard = sum(1 for r in uniq if r[2] != 'lang-value')
        print('写出 %s: lang-value=%d, 硬编码/其他=%d' % (dst, n_lang, n_hard))

if __name__ == '__main__':
    main()
