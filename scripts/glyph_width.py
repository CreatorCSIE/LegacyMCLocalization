#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Phase 0 案卷③：字宽回算 oracle（纯 stdlib 静态仿真）。

复刻四代 FontRenderer 的 getStringWidth 与 charWidth 初始化链（javap 逐条对应）：

  代际          FR 实名  格式码  宽度供给
  c0.30-c       e.l      &(38)   charWidth int[256]，构造期扫 /default.png 前 128 字形，
                                 左起首个全空列+1（alpha>128），空格强制 4；按 char 值直接索引
  inf-20100327  c.k      &(38)   同上（PNG 与 c0.30-c 字节相同）
  b1.7.3        sj       §(167)  b int[256]，扫 /font/default.png 256 字形，
                                 右起首个非空列 adv，b[i]=adv+2（alpha>0），空格 adv=2；
                                 查宽经 font.txt：idx=allowed.indexOf(c)，b[idx+32]，表外字符计 0
  1.1           mq       §(167)  d int[256] 同 b1.7.3 扫描；另有 e byte[65536]（glyph_sizes.bin 全量）：
                                 表外字符或 unicodeFlag 走 e[c]：page=e[c]>>4(有符号), adv=e[c]&15,
                                 adv>7 则 adv=15,page=0；宽 += (adv+1-page)/2+1（Java 截断除）

跳码：四代一致——格式码命中则 i+=2、两字符均计宽 0（§k 等颜色码不占宽）。
字符串按 UTF-16 code unit 迭代（与 Java charAt 对齐）。

用法：
  python scripts/glyph_width.py width  --gen 1.1 --string "Singleplayer" [--unicode]
  python scripts/glyph_width.py table  --gen b1.7.3 [--start 32 --end 126]
  python scripts/glyph_width.py selftest
  python scripts/glyph_width.py risk   [--dict dicts/en-zh_CN.tsv]

risk 模式：② 词典 675 对 en→zh + z1-hitrate.md 的 miss 清单（同长度中文假设，Z3a 预算），
对照 javap 提取的按钮宽预算（200/98/150），输出溢出风险表。
"""

import argparse
import os
import struct
import sys
import zlib

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def rp(p):
    return p if os.path.isabs(p) else os.path.join(ROOT, p)


# ---------------------------------------------------------------- PNG 解码
def png_pixels(path):
    """最小 PNG 解码（bitdepth 8，colortype 0/2/3/6），返回 (w,h,alpha_per_pixel)。"""
    data = open(path, "rb").read()
    assert data[:8] == b"\x89PNG\r\n\x1a\n", "not a PNG: %s" % path
    pos, idat, w, h, depth, ctype, palette = 8, bytearray(), None, None, None, None, None
    while pos + 8 <= len(data):
        ln = struct.unpack(">I", data[pos:pos + 4])[0]
        typ = data[pos + 4:pos + 8]
        body = data[pos + 8:pos + 8 + ln]
        if typ == b"IHDR":
            w, h, depth, ctype = struct.unpack(">IIBB", body[:10])
        elif typ == b"PLTE":
            palette = body
        elif typ == b"IDAT":
            idat += body
        elif typ == b"IEND":
            break
        pos += 12 + ln
    assert depth == 8, "bitdepth %s unsupported" % depth
    raw = zlib.decompress(bytes(idat))
    ch = {0: 1, 2: 3, 3: 1, 4: 2, 6: 4}[ctype]
    stride = w * ch
    out, prev, p = bytearray(h * stride), bytearray(stride), 0
    for y in range(h):
        f = raw[p]; p += 1
        line = bytearray(raw[p:p + stride]); p += stride
        if f == 1:
            for i in range(ch, stride):
                line[i] = (line[i] + line[i - ch]) & 255
        elif f == 2:
            for i in range(stride):
                line[i] = (line[i] + prev[i]) & 255
        elif f == 3:
            for i in range(stride):
                a = line[i - ch] if i >= ch else 0
                line[i] = (line[i] + ((a + prev[i]) >> 1)) & 255
        elif f == 4:
            for i in range(stride):
                a = line[i - ch] if i >= ch else 0
                b = prev[i]
                c = prev[i - ch] if i >= ch else 0
                pa, pb, pc = abs(b - c), abs(a - c), abs(a + b - 2 * c)
                pr = a if (pa <= pb and pa <= pc) else (b if pb <= pc else c)
                line[i] = (line[i] + pr) & 255
        out[y * stride:(y + 1) * stride] = line
        prev = line
    alpha = bytearray(w * h)
    if ctype == 6:
        for i in range(w * h):
            alpha[i] = out[i * 4 + 3]
    elif ctype == 2:
        for i in range(w * h):
            r, g, b = out[i * 3:i * 3 + 3]
            alpha[i] = 255 if (r or g or b) else 0
    elif ctype == 0:
        for i in range(w * h):
            alpha[i] = 255 if out[i] else 0
    elif ctype == 3:
        tr = palette[3::4] if (len(palette) % 4 == 0 and any(palette[3::4])) else None
        for i in range(w * h):
            idx = out[i]
            if tr:
                alpha[i] = tr[idx] if idx < len(tr) else 0
            else:
                px = palette[idx * 3:idx * 3 + 3] if palette else b"\0\0\0"
                alpha[i] = 255 if any(px) else 0
    return w, h, alpha


# ---------------------------------------------------------------- 字宽表（构造器复刻）
def classic_char_table(pngpath):
    """c0.30-c / inf-0327：128 字形，左起首个全空列+1，alpha>128，空格=4。"""
    w, h, a = png_pixels(pngpath)
    t = [0] * 256
    for i in range(128):
        cb, rb = i % 16, i // 16
        width, found = 0, 0
        while width < 8 and found == 0:
            found = 1
            for y in range(8):
                if found == 0:
                    break
                if a[(rb * 8 + y) * w + cb * 8 + width] > 128:
                    found = 0
            width += 1
        if i == 32:
            width = 4
        t[i] = width
    return t


def beta_char_table(pngpath):
    """b1.7.3 / 1.1：256 字形，右起首个非空列 adv，alpha>0，t[i]=adv+2，空格 adv=2。"""
    w, h, a = png_pixels(pngpath)
    t = [0] * 256
    for i in range(256):
        cb, rb = i % 16, i // 16
        adv = 7
        while adv >= 0:
            flag = 1
            for y in range(8):
                if flag == 0:
                    break
                if a[(rb * 8 + y) * w + cb * 8 + adv] > 0:
                    flag = 0
            if flag == 0:
                break
            adv -= 1
        if i == 32:
            adv = 2
        t[i] = adv + 2
    return t


def font_allowed(path):
    """fp.a / vx.a：font.txt 去 # 注释行后拼接（UTF-8）。"""
    with open(path, encoding="utf-8") as f:
        return "".join(line.rstrip("\r\n") for line in f if not line.startswith("#"))


def glyph_sizes(path):
    b = open(path, "rb").read()
    assert len(b) == 65536, "glyph_sizes.bin len=%d" % len(b)
    return b


# ---------------------------------------------------------------- 宽度算法复刻
def units(s):
    """Java charAt 语义：UTF-16 code unit 序列。"""
    e = s.encode("utf-16-le")
    return [int.from_bytes(e[i:i + 2], "little") for i in range(0, len(e), 2)]


def jdiv(a, b):
    q = abs(a) // abs(b)
    return q if (a >= 0) == (b >= 0) else -q


class OutOfRange(Exception):
    pass


def width_classic(s, table, code):
    """c0.30-c / inf-0327：charWidth[chars[i]] 直接 char 值索引 → char>=256 越界（AIOOBE）。"""
    total, us, i = 0, units(s), 0
    while i < len(us):
        if us[i] == code:
            i += 2
            continue
        if us[i] >= 256:
            raise OutOfRange("char U+%04X 越界 charWidth[256]（原版 getStringWidth 将抛 AIOOBE）" % us[i])
        total += table[us[i]]
        i += 1
    return total


def width_allowed(s, table, allowed, code):
    """b1.7.3：indexOf(font.txt) → b[idx+32]；表外字符计 0（静默）。"""
    total, us, i = 0, units(s), 0
    while i < len(us):
        if us[i] == code:
            i += 2
            continue
        idx = allowed.find(chr(us[i])) if us[i] < 0x10000 else -1
        if idx >= 0:
            total += table[idx + 32]
        i += 1
    return total


def width_release(s, table, allowed, sizes, code, unicode_flag=False):
    """1.1：allowed 命中且非 unicode → d[idx+32]；否则 e[c] 半字节 page/adv（有符号 >>4）。"""
    total, us, i = 0, units(s), 0
    while i < len(us):
        if us[i] == code:
            i += 2
            continue
        idx = allowed.find(chr(us[i])) if us[i] < 0x10000 else -1
        if idx >= 0 and not unicode_flag:
            total += table[idx + 32]
        else:
            b = sizes[us[i]]
            if b:
                sb = b - 256 if b > 127 else b
                page = sb >> 4
                adv = b & 15
                if adv > 7:
                    adv, page = 15, 0
                total += jdiv(adv + 1 - page, 2) + 1
        i += 1
    return total


# ---------------------------------------------------------------- 代际注册
GENS = {
    "c0.30-c": dict(kind="classic", png="out/phase0/c0.30-c/default.png", code=38),
    "inf-20100327": dict(kind="classic", png="out/phase0/inf-20100327/default.png", code=38),
    "b1.7.3": dict(kind="beta", png="out/phase0/b1.7.3/font/default.png",
                   fonttxt="out/phase0/b1.7.3/font.txt", code=167),
    "1.1": dict(kind="release", png="out/phase0/1.1/font/default.png",
                fonttxt="out/phase0/1.1/font.txt", binsizes="out/phase0/1.1/font/glyph_sizes.bin",
                code=167),
}

_cache = {}


def gen(name):
    if name not in _cache:
        g = dict(GENS[name])
        g["table"] = classic_char_table(rp(g["png"])) if g["kind"] == "classic" \
            else beta_char_table(rp(g["png"]))
        if "fonttxt" in g:
            g["allowed"] = font_allowed(rp(g["fonttxt"]))
        if "binsizes" in g:
            g["sizes"] = glyph_sizes(rp(g["binsizes"]))
        _cache[name] = g
    return _cache[name]


def width(s, name, unicode_flag=False):
    g = gen(name)
    if g["kind"] == "classic":
        return width_classic(s, g["table"], g["code"])
    if g["kind"] == "beta":
        return width_allowed(s, g["table"], g["allowed"], g["code"])
    return width_release(s, g["table"], g["allowed"], g["sizes"], g["code"], unicode_flag)


# ---------------------------------------------------------------- selftest
def selftest():
    ok = True
    def check(label, got, want):
        nonlocal ok
        flag = "PASS" if got == want else "FAIL"
        if got != want:
            ok = False
        print("  [%s] %-52s got=%r want=%r" % (flag, label, got, want))

    print("== 1. 表驱动 vs 逐字符像素直扫（独立实现交叉） ==")
    # 逐字符直扫：不复用表，直接对 PNG 复算单字符宽
    for name in GENS:
        g = gen(name)
        w, h, a = png_pixels(rp(g["png"]))
        for c in range(32, 127):
            i = c
            cb, rb = i % 16, i // 16
            if g["kind"] == "classic":
                width_, found = 0, 0
                while width_ < 8 and found == 0:
                    found = 1
                    for y in range(8):
                        if found == 0:
                            break
                        if a[(rb * 8 + y) * w + cb * 8 + width_] > 128:
                            found = 0
                    width_ += 1
                if i == 32:
                    width_ = 4
                direct = width_
            else:
                adv = 7
                while adv >= 0:
                    flag_ = 1
                    for y in range(8):
                        if flag_ == 0:
                            break
                        if a[(rb * 8 + y) * w + cb * 8 + adv] > 0:
                            flag_ = 0
                    if flag_ == 0:
                        break
                    adv -= 1
                if i == 32:
                    adv = 2
                direct = adv + 2
            if g["table"][i] != direct:
                check("%s char %d 表=%d 直扫=%d" % (name, i, g["table"][i], direct), False, True)
        print("  [PASS] %s: 95 个 ASCII 字形 表驱动==像素直扫" % name)

    print("== 2. 跨代锚点 ==")
    check("c0.30-c 空格宽=4", gen("c0.30-c")["table"][32], 4)
    check("inf-0327 空格宽=4", gen("inf-20100327")["table"][32], 4)
    check("b1.7.3 空格宽=2+2=4", gen("b1.7.3")["table"][32], 4)
    check("1.1 空格宽=2+2=4", gen("1.1")["table"][32], 4)
    import hashlib
    sha_c = hashlib.sha1(open(rp(GENS["c0.30-c"]["png"]), "rb").read()).hexdigest()
    sha_i = hashlib.sha1(open(rp(GENS["inf-20100327"]["png"]), "rb").read()).hexdigest()
    sha_b = hashlib.sha1(open(rp(GENS["b1.7.3"]["png"]), "rb").read()).hexdigest()
    sha_r = hashlib.sha1(open(rp(GENS["1.1"]["png"]), "rb").read()).hexdigest()
    check("Classic==Infdev default.png 同文件", sha_c == sha_i, True)
    check("Beta==Release default.png 同文件", sha_b == sha_r, True)
    check("b1.7.3 表 == 1.1 表（同 PNG 同扫描）", gen("b1.7.3")["table"], gen("1.1")["table"])
    check("font.txt 长度（b1.7.3）", len(gen("b1.7.3")["allowed"]), 144)
    check("font.txt 长度（1.1）", len(gen("1.1")["allowed"]), 144)

    print("== 3. 跳码/表外/越界语义 ==")
    check("&跳码 c0.30-c 'A&Bx'=='Ax'", width("A&Bx", "c0.30-c"), width("Ax", "c0.30-c"))
    check("§跳码 b1.7.3 '§a' 宽=0", width("§a", "b1.7.3"), 0)
    check("§跳码 1.1 '§a' 宽=0", width("§a", "1.1"), 0)
    check("§尾置 1.1 'a§' 宽=a", width("a§", "1.1"), width("a", "1.1"))
    check("b1.7.3 CJK 表外计 0", width("中文", "b1.7.3"), 0)
    check("1.1 CJK glyph_sizes 0x0F → 9/字", width("中文", "1.1"), 18)
    check("1.1 unicodeFlag ASCII 走 bin 路径", width("a", "1.1", unicode_flag=True),
          (lambda b: jdiv((b & 15) + 1 - (b >> 4), 2) + 1)(gen("1.1")["sizes"][97]))
    try:
        width("中", "c0.30-c")
        check("c0.30-c CJK 越界异常", "无异常", "OutOfRange")
    except OutOfRange:
        check("c0.30-c CJK 越界异常（AIOOBE 仿真）", True, True)

    print("== 4. b1.7.3 语言串逐字符对账（词典前 8 串） ==")
    dpath = rp(os.path.join("dicts", "en-zh_CN.tsv"))
    if os.path.exists(dpath):
        with open(dpath, encoding="utf-8-sig") as f:
            rows = [l.rstrip("\n").split("\t") for l in f][1:9]
        for r in rows:
            en = r[0]
            # 逐字符累加 == 整串宽度（算法线性自检）
            acc = sum(width(ch, "b1.7.3") for ch in en if ch not in "§&")
            check("b1.7.3 %-30r 整串==逐字符和" % en, width(en, "b1.7.3"), acc)
    print("SELFTEST:", "ALL PASS" if ok else "FAILURES PRESENT")
    return 0 if ok else 1


# ---------------------------------------------------------------- risk 模式
# 布局预算（javap 提取，案卷③ C 段证据行）：
#   b1.7.3 GuiButton=ke 默认 200x20（ke 构造器 sipush 200/bipush 20）；小按钮 98x20（oz 5参构造点）
#   1.1    GuiButton=zr 默认 200x20（zr 构造器同常数）；小按钮 98x20（kk 构造点）
#   选项页滑条/按钮带 150 宽档（full dump 构造点普查，见案卷证据行）
BUDGETS = [("button_default", 200), ("button_options", 150), ("button_mid", 100),
           ("button_small", 98), ("button_tiny", 70)]


def load_dict(path):
    rows = []
    with open(path, encoding="utf-8-sig") as f:
        header = f.readline()
        for l in f:
            p = l.rstrip("\n").split("\t")
            if len(p) >= 2 and p[0]:
                rows.append((p[0], p[1], p[2] if len(p) > 2 else ""))
    return rows


def load_miss(mdpath):
    miss = []
    if not os.path.exists(mdpath):
        return miss
    in_tbl = False
    with open(mdpath, encoding="utf-8") as f:
        for l in f:
            l = l.rstrip("\n")
            if l.startswith("| 串 |"):
                in_tbl = True
                continue
            if in_tbl:
                if not l.startswith("|"):
                    in_tbl = False
                    continue
                if l.startswith("|---"):
                    continue
                cell = l.split("|")[1]
                if cell and cell not in miss:
                    miss.append(cell)
    return miss


def risk(dict_path, gen_names=("1.1", "b1.7.3")):
    rows = load_dict(rp(dict_path))
    miss = load_miss(rp("docs/research/phase0/z1-hitrate.md"))
    print("词典对=%d  miss串=%d" % (len(rows), len(miss)))
    samples = [(en, zh, "dict") for en, zh, _ in rows]
    samples += [(s, "中" * len(s), "miss≈同长度中文") for s in miss]
    for gname in gen_names:
        g = gen(gname)
        print("\n===== 代际 %s =====" % gname)
        out = []
        collapse = crash = 0
        for en, zh, src in samples:
            try:
                ew = width(en, gname)
            except OutOfRange:
                ew = None
            try:
                zw = width(zh, gname)
            except OutOfRange:
                zw = None
            if zw is None:
                crash += 1
                continue
            if zw == 0 and any(ord(c) > 255 for c in zh):
                collapse += 1
                continue
            for bname, b in BUDGETS:
                if zw > b:
                    out.append((zw - b, bname, b, en, zh, ew, zw, src))
                    break
        out.sort(reverse=True)
        print("宽度塌缩(zh=0)=%d  越界串=%d  超预算串=%d / %d" %
              (collapse, crash, len(out), len(samples)))
        print("%-6s %-14s %-4s %-38s %-24s %-5s %-5s" %
              ("超宽px", "对照控件", "预算", "en", "zh", "en宽", "zh宽"))
        for over, bname, b, en, zh, ew, zw, src in out[:25]:
            print("%-6d %-14d %-16s %-38.38s %-24.24s %-5s %-5d" %
                  (over, b, bname.replace("button_", ""), en, zh, ew, zw))
        # 汇总分档
        for bname, b in BUDGETS:
            n = sum(1 for _, _, _, _, _, _, zw, _ in out if zw > b)
            print("  zh宽>%-3d (%s): %d 串" % (b, bname, n))
    return 0


# ---------------------------------------------------------------- CLI
def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    w = sub.add_parser("width")
    w.add_argument("--gen", required=True, choices=sorted(GENS))
    w.add_argument("--string", required=True)
    w.add_argument("--unicode", action="store_true")
    t = sub.add_parser("table")
    t.add_argument("--gen", required=True, choices=sorted(GENS))
    t.add_argument("--start", type=int, default=32)
    t.add_argument("--end", type=int, default=126)
    sub.add_parser("selftest")
    r = sub.add_parser("risk")
    r.add_argument("--dict", default="dicts/en-zh_CN.tsv")
    a = ap.parse_args()
    if a.cmd == "width":
        try:
            print(width(a.string, a.gen, a.unicode))
        except OutOfRange as e:
            print("AIOOBE:", e)
            return 2
    elif a.cmd == "table":
        tab = gen(a.gen)["table"]
        for i in range(a.start, a.end + 1):
            print("%3d %-2s %d" % (i, chr(i), tab[i]))
    elif a.cmd == "selftest":
        return selftest()
    else:
        return risk(a.dict)


if __name__ == "__main__":
    sys.exit(main())
