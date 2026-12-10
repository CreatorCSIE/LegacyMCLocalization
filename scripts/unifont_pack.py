# -*- coding: utf-8 -*-
"""unifont 页集编译器（发版批·字形供给全替换案，用户裁定 2026-12-09）：
源 = Mojang 26.x 资产注入原件 unifont_all_no_pua-17.0.01.hex（third_party/unifont/，
sha256=3e49ceb8e678317f6a6ea6c915e1a5998ef9c56e5addb7a037766f51b958e5c9，
LICENSE.txt sha256=1e74cb82bf476843e97c2596297b04219b1a7e51f7238944a8c031cb9401fa87）。
授权链：unifont OFL/GFDL 双许可随 LICENSE.txt 分发——**非 Mojang 资产**，
可内嵌发布 jar（对榌 1.1 页集=glyph_pack 本地 dev 专用，不分发）。

产物（格式逐字节对榌 GlyphEngine 消费腿，案卷④ C2 实测几何）：
  font/glyph_XX.png   256×256（16×16 格×16px），P+tRNS 白墨透明底（与 1.1 页同形制）
  font/glyph_sizes.bin 65536B，byte=(hi<<4)|lo：半角(8px)=tight bbox 列区间，
                      全角(16px)=0x0F（1.1 对榌：4E00/4E2D=0x0F、A9=0x07、FF01=0x57）
页集 = 词典 target 码点(≥0x80)页 ∪ --extra 带外页（默认 00,20,21,24,30,32,FF 标点带）。
<0x80 不入表（ASCII 腿走游戏原生，禁 unifont 覆盖——§4 直索引教训）。

用法: python scripts/unifont_pack.py [--out out/phase1/res-uni] [--jar]
"""
import argparse, io, os, sys, zipfile
from PIL import Image

DEFAULT_EXTRA = "00,20,21,24,30,32,FF"

def parse_hex(path):
    """{cp: (rows, width)} rows=16 个 int 行位图（bit 高位=左列）。"""
    glyphs = {}
    with io.open(path, encoding='ascii') as f:
        for ln in f:
            ln = ln.strip()
            if not ln or ':' not in ln:
                continue
            head, _, body = ln.partition(':')
            body = body.strip()
            if len(body) == 32:
                width = 8
                rows = [int(body[i*2:i*2+2], 16) for i in range(16)]
            elif len(body) == 64:
                width = 16
                rows = [int(body[i*4:i*4+2], 16) << 8 | int(body[i*4+2:i*4+4], 16)
                        for i in range(16)]
            else:
                continue
            try:
                cp = int(head, 16)
            except ValueError:
                continue
            if 0 <= cp <= 0xFFFF:
                glyphs[cp] = (rows, width)
    return glyphs

def dict_pages(dicts_dir):
    pages, cps = set(), set()
    for name in sorted(os.listdir(dicts_dir)):
        if not (name.startswith('en-') and name.endswith('.tsv')):
            continue
        for line in io.open(os.path.join(dicts_dir, name), encoding='utf-8'):
            if line.startswith('#') or line.startswith('en_value'):
                continue
            for f in line.rstrip('\n').split('\t')[1:]:
                for c in f:
                    o = ord(c)
                    if o >= 0x80:
                        pages.add(o >> 8); cps.add(o)
    return pages, cps

def bbox(rows, width):
    minx, maxx = width, -1
    for r in rows:
        for x in range(width):
            if r & (1 << (width - 1 - x)):
                if x < minx: minx = x
                if x > maxx: maxx = x
    return minx, maxx

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--hex', default=os.path.join('third_party', 'unifont',
                    'unifont_all_no_pua-17.0.01.hex'))
    ap.add_argument('--dicts', default='dicts')
    ap.add_argument('--out', default=os.path.join('out', 'phase1', 'res-uni'))
    ap.add_argument('--extra', default=DEFAULT_EXTRA,
                    help='带外页号（十六进制，逗号分隔）；空串=只词典页')
    ap.add_argument('--jar', action='store_true',
                    help='另打 l10n-glyph-res-uni.jar（dev res= 注入链用）')
    a = ap.parse_args()
    if not os.path.exists(a.hex):
        sys.exit('unifont hex not found: %s' % a.hex)

    glyphs = parse_hex(a.hex)
    pages, dcps = dict_pages(a.dicts)
    for p in a.extra.split(','):
        p = p.strip()
        if p:
            pages.add(int(p, 16))
    pages = sorted(p for p in pages if 0 <= p <= 255)

    fontdir = os.path.join(a.out, 'font')
    os.makedirs(fontdir, exist_ok=True)
    sizes = bytearray(65536)
    nfilled = 0
    for cp, (rows, width) in glyphs.items():
        if cp < 0x21:
            continue  # 空格/控制符=原生腿例外（unifont 无位图，入表=零宽雷）；
                      # 0x21-0x7E 入表=uni=force 供给面（Phase 2 裁决 2026-12-10，
                      # 非 zh 语言全字符走 unifont 腿；zh 默认不强制时此带不被消费）
        if (cp >> 8) not in pages:
            continue
        minx, maxx = bbox(rows, width)
        if maxx < 0:
            continue
        sizes[cp] = 0x0F if width == 16 else ((minx << 4) | maxx)
        nfilled += 1
    with open(os.path.join(fontdir, 'glyph_sizes.bin'), 'wb') as f:
        f.write(bytes(sizes))

    missing = []
    for page in pages:
        # 调色板对榌 1.1 原件：双白项+tRNS(index0)=透明底/白墨——GL_MODULATE 下
        # 黑墨×顶点色=黑字（实屏 2026-12-09 用户点名案，墨色必须白）
        img = Image.new('P', (256, 256), 0)
        img.putpalette([255, 255, 255, 255, 255, 255])
        img.info['transparency'] = 0
        px = img.load()
        have = 0
        for cell in range(256):
            cp = (page << 8) | cell
            g = glyphs.get(cp)
            if g is None or cp < 0x21 or sizes[cp] == 0:
                continue
            rows, width = g
            col, row = cell % 16, cell // 16
            x0, y0 = col * 16, row * 16
            for y in range(16):
                bits = rows[y]
                for x in range(width):
                    if bits & (1 << (width - 1 - x)):
                        px[x0 + x, y0 + y] = 1
            have += 1
        if have == 0:
            missing.append(page)
        img.save(os.path.join(fontdir, 'glyph_%02X.png' % page), optimize=True)
    for page in missing:
        os.remove(os.path.join(fontdir, 'glyph_%02X.png' % page))
        pages.remove(page)

    print('unifont pack: %d glyphs on %d pages -> %s' % (nfilled, len(pages), fontdir))
    # 收口自检（黑字案防再犯）：重读存盘件，墨像素 RGB 必须全白
    chk = Image.open(os.path.join(fontdir, 'glyph_00.png')).convert('RGBA')
    inks = set(p[:3] for p in chk.getdata() if p[3] > 0)
    if inks != {(255, 255, 255)}:
        sys.exit('FATAL: ink not white: %s' % inks)
    print('ink-check: white PASS (pages=%d)' % len(pages))
    if missing:
        print('empty pages dropped (词典码点带外无字形): %s' %
              ','.join('%02X' % p for p in missing))
    if a.jar:
        jar = os.path.join(a.out, 'l10n-glyph-res-uni.jar')
        with zipfile.ZipFile(jar, 'w', zipfile.ZIP_DEFLATED) as j:
            j.write(os.path.join(fontdir, 'glyph_sizes.bin'), 'font/glyph_sizes.bin')
            for page in pages:
                j.write(os.path.join(fontdir, 'glyph_%02X.png' % page),
                        'font/glyph_%02X.png' % page)
        print('res jar: %s (%dKB)' % (jar, os.path.getsize(jar) // 1024))

if __name__ == '__main__':
    main()
