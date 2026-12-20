# -*- coding: utf-8 -*-
"""
Z1 多语派生器（Phase 2 一批五语+二批 ja/ko）：以 1.1 键为桥，按 §4 译名权威回退梯派生 en→XX 词典。

用法（stdlib-only，幂等可复跑）：
    python scripts/z1_derive_multi.py

梯级（每语逐级回退，键精确匹配，取第一个有值级的值）：
    26.4 主源(index 36) → 1.11.2 → 1.9.4 → 1.7.10 → 1.5.2 → 1.2.5 → 1.1(梯底旧译)

分类账语义与 z1_derive.py 一致（OK/AMBIGUOUS/PLACEHOLDER-MISMATCH/UNTRANSLATED、
DNT_KEYS 同表沿用）；另增 NO_SUPPLY（全梯无该键，不进词典）。

产物（禁改任何既有文件）：
    dicts/en-{fr_FR,de_DE,es_ES,pt_BR,ru_RU}.tsv   列: en_value \t target \t src_keys \t class
    out/tmp/lang5-recon.md    对账账目（各梯级供给计数 + 码点带清单）
    out/tmp/lang5-sample.txt  每语抽 5 行人工可读样例
"""
import json
import os
import re
import sys
import zipfile
from collections import OrderedDict

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# 占位符：与 z1_derive 同正则
PLACEHOLDER_RE = re.compile(r'%(\d+\$)?[sdfx]')

# DNT 表：与 z1_derive 同表沿用（案卷④ C4）
DNT_KEYS = {
    'selectWorld.newWorld',
}

LANGS5 = ['fr_FR', 'de_DE', 'es_ES', 'pt_BR', 'ru_RU', 'ja_JP', 'ko_KR', 'th_TH',
          'it_IT', 'pl_PL', 'nl_NL', 'tr_TR', 'vi_VN', 'cs_CZ', 'sv_SE', 'da_DK',
          'uk_UA', 'el_GR', 'pt_PT', 'id_ID', 'hu_HU', 'fi_FI', 'bg_BG']

# 裁决表（案卷㉘，2026-12-11）：AMBIG=zh ⑫ 先例键级镜像（首选键定上屏值）；
# es empty=Vacío 用户点名定案。PH=占位符修正行（zh 先例形：deleteWarning=碎片尾行、
# gameMode.changed=去目标短式、demo.day.6=%s→F2）。
AMBIG_PICK = {
    'Fancy': 'options.graphics.fancy',
    'Normal': 'options.difficulty.normal',
    'Wool': 'tile.cloth.name',
    'Painting': 'item.painting.name',
    'Clay': 'tile.clay.name',
    'Melon': 'tile.melon.name',
    'Wooden Door': 'tile.doorWood.name',
    'empty': 'selectWorld.empty',
    '%1$s was slain by %2$s': 'death.mob',
    'will be lost forever! (A long time!)': 'selectWorld.deleteWarning',
    # ㉜ 三批十面裁决（仅触 AMBIG 面，旧面单值不受）：nl Gras=grass.name 键形
    # （tallgrass.name@1.11.2 已漂 Hoog gras）；vi 钮题=Đổi tên（zh 重命名同制）；
    # cs/el Hardcore=难度屏短式（zh 极限先例）；cs Boat=物品名键；el 门=tile 官方小写形。
    'Grass': 'tile.tallgrass.grass.name',
    'Rename': 'selectWorld.rename',
    'Hardcore': 'options.difficulty.hardcore',
    'Boat': 'item.boat.name',
    'Iron Door': 'tile.doorIron.name',
}
PH_FIX = {
    'will be lost forever! (A long time!)': ('selectWorld.deleteWarning', 'tail'),
    'Your game mode has been changed': ('gameMode.changed', 'gm'),
    'You have passed your fifth day, use F2 to save a screenshot of your creation': ('demo.day.6', 'f2'),
}
# gm 短式=介词位置逐语人工剥（zh=您的游戏模式已更改 先例）
GM_SHORT = {
    'fr_FR': 'Votre mode de jeu a été changé',
    'de_DE': 'Dein Spielmodus wurde geändert',
    'es_ES': 'Tu modo de juego ha cambiado',
    'pt_BR': 'Seu modo de jogo foi alterado',
    'ru_RU': 'Ваш режим игры изменён',
    'ja_JP': 'ゲームモードが変更されました',
    'ko_KR': '게임 모드가 갱신되었습니다',
    'th_TH': 'โหมดเกมของคุณได้รับการอัปเดตแล้ว',
    'it_IT': 'La modalità di gioco è stata modificata',
    'pl_PL': 'Tryb gry został zmieniony',
    'nl_NL': 'Je spelmodus is gewijzigd',
    'tr_TR': 'Oyun modun değiştirildi',
    'vi_VN': 'Chế độ chơi của bạn đã thay đổi',
    'cs_CZ': 'Režim hry byl změněn',
    'sv_SE': 'Ditt spelläge har ändrats',
    'da_DK': 'Din spilletilstand er ændret',
    'uk_UA': 'Ваш режим гри змінено',
    'el_GR': 'Η λειτουργία παιχνιδιού σας άλλαξε',
    'pt_PT': 'O teu modo de jogo foi alterado',
    'id_ID': 'Mode permainanmu telah diubah',
    'hu_HU': 'A játékmodo megváltozott',
    'fi_FI': 'Pelitilasi muutettiin',
    'bg_BG': 'Режимът на игра е променен',
}
TAIL_STRIP_RE = re.compile(r'^["\'«「”„]?\s*%s\s*["\'»」”„]?\s*')

# ── curated 裁决表（案卷㈖）：派生后、写盘前套用；复跑禁手改 tsv，一律走此表 ──
# btn-fit：定宽按钮溢出裁定（2026-12-10 fr 实屏 texturePack.openFolder 222px>200px 按钮）。
#   fr=跨级裁定取 1.2.5 短式（保 textures 语义）；es=梯内无短值，值桥 26.4 pack.openFolder。
BTN_FIT = {
    ('fr_FR', 'Open texture pack folder'): (
        'Dossier des textures',
        'texturePack.openFolder[curated:btn-fit,1.2.5,案卷㈖]'),
    ('es_ES', 'Open texture pack folder'): (
        'Abrir carpeta de paquetes',
        'texturePack.openFolder[curated:btn-fit,value-bridge:26.4 pack.openFolder,案卷㈖]'),
}
# drift-backfill：b1.6~b1.7 标题屏字面 "Mods and Texture Packs"（1.1 桥键 menu.mods，
# 值现取梯面，禁手抄）。
BACKFILL_EN = 'Mods and Texture Packs'
BACKFILL_KEY = 'menu.mods'
BACKFILL_NOTE = 'menu.mods[curated:drift-backfill,b1.6~b1.7 literal,案卷㈖]'

JAR_11 = os.path.expandvars(r'%APPDATA%\.betacraft\versions\1.1.jar')
CLIENT_OLD = r'E:\4k\github-projects\minecraft-release-bug-analysis\minecraft-client'

# 每语值梯定义：(级名, 类型, 参数)
#   index: (assets_root, index_relpath, 期望对象基名小写模板)
#   jar:   (jar路径, jar内文件名模板)
LADDER = [
    ('26.4', 'index', (r'F:\WSC本人做的麦块合集！！！\26.x\.minecraft',
                       r'assets\indexes\36.json', '{lc}.json')),
    ('1.11.2', 'index', (r'F:\WSC本人做的麦块合集！！！\1.11.2\.minecraft',
                         r'assets\indexes\1.11.json', '{lc}.lang')),
    ('1.9.4', 'index', (r'F:\WSC本人做的麦块合集！！！\1.9.4\.minecraft',
                        r'assets\indexes\1.9.json', '{lc}.lang')),
    ('1.7.10', 'index', (r'F:\WSC本人做的麦块合集！！！\1.7.10\.minecraft',
                         r'assets\indexes\1.7.10.json', '{lc}.lang')),
    ('1.5.2', 'jar', (os.path.join(CLIENT_OLD, '1.5.2.jar'), 'lang/{uc}.lang')),
    ('1.2.5', 'jar', (os.path.join(CLIENT_OLD, '1.2.5.jar'), 'lang/{uc}.lang')),
    ('1.1', 'jar', (JAR_11, 'lang/{uc}.lang')),
]

LADDER_NAMES = [lv[0] for lv in LADDER]

MISSING_SOURCES = []  # 审计：加载失败/缺失的梯级源


def parse_lang_text(text):
    """.lang 文本 → OrderedDict（同 z1_derive.read_lang 语义）。"""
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


def sniff_parse(data):
    """按内容嗅探：以 { 开头=JSON，否则按 .lang 行解析（UTF-8）。"""
    text = data.decode('utf-8-sig', errors='replace')
    stripped = text.lstrip()
    if stripped.startswith('{'):
        obj = json.loads(stripped)
        return OrderedDict((k, v) for k, v in obj.items() if isinstance(v, str))
    return parse_lang_text(text)


def load_index_level(assets_root, index_rel, fname_tpl, lang):
    """从 assets index 定位 lang 对象并按 hash 读 objects 文件。返回 dict 或 None。"""
    idx_path = os.path.join(assets_root, index_rel)
    if not os.path.exists(idx_path):
        MISSING_SOURCES.append('index 缺失: %s' % idx_path)
        return None
    with open(idx_path, encoding='utf-8-sig') as f:
        idx = json.load(f)
    want_base = fname_tpl.format(lc=lang.lower(), uc=lang)
    obj_key = None
    for k in idx.get('objects', {}):
        if k.startswith('minecraft/lang/') and k.rsplit('/', 1)[-1].lower() == want_base.lower():
            obj_key = k
            break
    if obj_key is None:
        MISSING_SOURCES.append('index %s 内无 %s' % (index_rel, want_base))
        return None
    h = idx['objects'][obj_key]['hash']
    obj_path = os.path.join(assets_root, 'assets', 'objects', h[:2], h)
    if not os.path.exists(obj_path):
        MISSING_SOURCES.append('objects 文件缺失: %s (%s)' % (obj_path, obj_key))
        return None
    with open(obj_path, 'rb') as f:
        return sniff_parse(f.read())


def load_jar_level(jar_path, name_tpl, lang):
    if not os.path.exists(jar_path):
        MISSING_SOURCES.append('jar 缺失: %s' % jar_path)
        return None
    want = name_tpl.format(lc=lang.lower(), uc=lang)
    with zipfile.ZipFile(jar_path) as zf:
        names = {n.lower(): n for n in zf.namelist()}
        actual = names.get(want.lower())
        if actual is None:
            MISSING_SOURCES.append('jar %s 内无 %s' % (os.path.basename(jar_path), want))
            return None
        return parse_lang_text(zf.read(actual).decode('utf-8-sig', errors='replace'))


def ph_tokens(s):
    return [m.group(0) for m in PLACEHOLDER_RE.finditer(s)]


def derive_one(lang, en, ladder_dicts):
    """返回 (rows, stats)。rows=(en_val,target,src_keys,class)。"""
    supply = []          # (key, en_val, tgt_val, level)
    no_supply = 0
    untranslated = 0
    untranslated_keys = []
    per_level = OrderedDict((lv, 0) for lv in LADDER_NAMES)
    for k, ev in en.items():
        tgt_val = None
        level = None
        for lv_name, d in ladder_dicts:
            if d is None:
                continue
            v = d.get(k)
            if v is not None and v != '':
                tgt_val, level = v, lv_name
                break
        if tgt_val is None:
            no_supply += 1
            continue
        if tgt_val == ev:
            untranslated += 1
            untranslated_keys.append(k)
            continue
        per_level[level] += 1
        supply.append((k, ev, tgt_val, level))

    by_en = OrderedDict()
    for k, ev, tv, lv in supply:
        by_en.setdefault(ev, []).append((k, tv))

    rows = []
    dnt_dropped = []
    n_amb_groups = 0
    n_amb_keys = 0
    n_ph = 0
    for ev, lst in by_en.items():
        if all(k in DNT_KEYS for k, _ in lst):
            dnt_dropped.append('%s\t%s\t%s' % (ev, lst[0][1], ';'.join(k for k, _ in lst)))
            continue
        targets = {tv for _, tv in lst}
        keys = ';'.join(k for k, _ in lst)
        kv = dict(lst)
        # PH 修正行（案卷㉘）：源键值按模式剥/换占位符→OK
        if ev in PH_FIX:
            pkey, pmode = PH_FIX[ev]
            src_v = kv.get(pkey)
            if src_v is not None:
                if pmode == 'tail':
                    tv_fix = TAIL_STRIP_RE.sub('', src_v)
                elif pmode == 'gm':
                    tv_fix = GM_SHORT[lang]
                else:  # f2
                    tv_fix = src_v.replace('%s', 'F2')
                rows.append((ev, tv_fix,
                             '%s[curated:z1-ph-fix,案卷㉘]' % pkey, 'OK'))
                continue
        if len(targets) > 1:
            pick = AMBIG_PICK.get(ev)
            if pick is not None and pick in kv:
                rows.append((ev, kv[pick],
                             '%s[curated:z1-ambig-pick,案卷㉘]' % pick, 'OK'))
                continue
            cls = 'AMBIGUOUS'
            n_amb_groups += 1
            n_amb_keys += len(lst)
            tv_show = ' | '.join(sorted(targets))
        else:
            tv_show = lst[0][1]
            if PLACEHOLDER_RE.search(ev) or PLACEHOLDER_RE.search(tv_show):
                if sorted(ph_tokens(ev)) != sorted(ph_tokens(tv_show)):
                    cls = 'PLACEHOLDER-MISMATCH'
                    n_ph += 1
                else:
                    cls = 'OK'
            else:
                cls = 'OK'
        rows.append((ev, tv_show, keys, cls))

    stats = {
        'target': lang,
        'en_keys': len(en),
        'bridged_keys': len(supply) + untranslated,
        'per_level': per_level,
        'untranslated': untranslated,
        'untranslated_keys': untranslated_keys,
        'no_supply': no_supply,
        'ambiguous_groups': n_amb_groups,
        'ambiguous_keys': n_amb_keys,
        'placeholder_mismatch': n_ph,
        'dnt_dropped': dnt_dropped,
        'ok': sum(1 for r in rows if r[3] == 'OK'),
        'rows': rows,
    }
    return stats


def codepoint_pages(chars):
    return sorted({(ord(c) >> 8) for c in chars})


def main():
    if not os.path.exists(JAR_11):
        print('[FATAL] 1.1 jar 缺失: %s' % JAR_11, file=sys.stderr)
        return 1
    with zipfile.ZipFile(JAR_11) as zf:
        en = parse_lang_text(zf.read('lang/en_US.lang').decode('utf-8-sig', errors='replace'))

    out_dicts = os.path.join(REPO, 'dicts')
    out_tmp = os.path.join(REPO, 'out', 'tmp')
    os.makedirs(out_dicts, exist_ok=True)
    os.makedirs(out_tmp, exist_ok=True)

    all_stats = []
    per_lang_pages = OrderedDict()
    samples = []
    # 子集模式（v0.3.0 五语批）：argv 给 lang 清单时只派生+写这些面。
    # 全量重写=雷：既有面的非 MARKS curated 行（直填先例行）会被派生重写吞掉。
    only = set(a for a in sys.argv[1:] if a in LANGS5)
    langs = [l for l in LANGS5 if l in only] if only else list(LANGS5)
    for lang in langs:
        ladder_dicts = []
        for lv_name, kind, args in LADDER:
            if kind == 'index':
                d = load_index_level(args[0], args[1], args[2], lang)
            else:
                d = load_jar_level(args[0], args[1], lang)
            ladder_dicts.append((lv_name, d))
        st = derive_one(lang, en, ladder_dicts)
        # 自验：行数 = OK + AMBIGUOUS组 + PH-MISMATCH（curated 套用前）
        expect = st['ok'] + st['ambiguous_groups'] + st['placeholder_mismatch']
        assert len(st['rows']) == expect, '%s 行数对榫失败: %d != %d' % (lang, len(st['rows']), expect)

        # curated: btn-fit 原位替换（不加行，entries 不变）
        for i, (ev, tv, keys, cls) in enumerate(st['rows']):
            if (lang, ev) in BTN_FIT:
                tv2, keys2 = BTN_FIT[(lang, ev)]
                st['rows'][i] = (ev, tv2, keys2, cls)
        # curated: Mods 漂移回填行（menu.mods 梯值现取；同 en 值已在典则跳过防重）
        bf_val = None
        for lv_name, d in ladder_dicts:
            if d and d.get(BACKFILL_KEY) not in (None, ''):
                bf_val = d[BACKFILL_KEY]
                break
        if bf_val and not any(ev == BACKFILL_EN for ev, _, _, _ in st['rows']):
            st['rows'].append((BACKFILL_EN, bf_val, BACKFILL_NOTE, 'OK'))
            st['ok'] += 1
        all_stats.append(st)

        # 写 TSV（仅新建五语典，禁碰既有文件）
        tsv = os.path.join(out_dicts, 'en-%s.tsv' % lang)
        with open(tsv, 'w', encoding='utf-8', newline='') as f:
            f.write('en_value\ttarget\tsrc_keys\tclass\n')
            for ev, tv, keys, cls in st['rows']:
                f.write('%s\t%s\t%s\t%s\n' % (
                    ev.replace('\t', ' ').replace('\n', ' '),
                    tv.replace('\t', ' ').replace('\n', ' '), keys, cls))

        # 码点带：该典 target 列去重字符
        chars = set()
        for ev, tv, keys, cls in st['rows']:
            chars.update(tv)
        per_lang_pages[lang] = codepoint_pages(chars)

        # 抽样 5 行（优先 OK，跨类补足）
        pick = [r for r in st['rows'] if r[3] == 'OK'][:3]
        pick += [r for r in st['rows'] if r[3] != 'OK'][:2]
        samples.append('== en-%s.tsv 抽样 %d 行 ==' % (lang, len(pick)))
        for ev, tv, keys, cls in pick:
            samples.append('%s\t%s\t%s\t%s' % (ev, tv, keys, cls))
        samples.append('')
        print('写出 %s (%d 行, OK=%d)' % (tsv, len(st['rows']), st['ok']))

    # 码点带并集（五语 + zh 两典 target 列）
    zh_pages = OrderedDict()
    union_pages = set()
    for lang, pages in per_lang_pages.items():
        union_pages.update(pages)
    # 子集模式：未在内存的面从盘上读 target 列并入并集（只读，禁重写）
    for lang in LANGS5:
        if lang in per_lang_pages:
            continue
        p = os.path.join(out_dicts, 'en-%s.tsv' % lang)
        chars = set()
        if os.path.exists(p):
            with open(p, encoding='utf-8') as f:
                next(f, None)
                for line in f:
                    parts = line.rstrip('\n').split('\t')
                    if len(parts) >= 2:
                        chars.update(parts[1])
        union_pages.update(codepoint_pages(chars))
    for zh in ('zh_CN', 'zh_TW'):
        p = os.path.join(out_dicts, 'en-%s.tsv' % zh)
        chars = set()
        if os.path.exists(p):
            with open(p, encoding='utf-8') as f:
                next(f, None)
                for line in f:
                    parts = line.rstrip('\n').split('\t')
                    if len(parts) >= 2:
                        chars.update(parts[1])
            zh_pages[zh] = codepoint_pages(chars)
            union_pages.update(zh_pages[zh])
        else:
            zh_pages[zh] = None

    # 对账账目
    md = ['# Phase 2 多语词典派生对账账目（lang5-recon，一批五语+二批 ja/ko/th+三批十面 it/pl/nl/tr/vi/cs/sv/da/uk/el）', '',
          '- 桥与 en 源: 1.1 jar `lang/en_US.lang`（%d 键）' % len(en),
          '- 值梯: 26.4(index 36) → 1.11.2 → 1.9.4 → 1.7.10 → 1.5.2 → 1.2.5 → 1.1(梯底旧译)',
          '- 生成: `python scripts/z1_derive_multi.py`（幂等）',
          '- 分类账语义同 z1_derive（DNT 表沿用）；NO_SUPPLY=全梯无该键', '']
    if MISSING_SOURCES:
        md += ['## 梯级源异常', ''] + ['- %s' % m for m in MISSING_SOURCES] + ['']
    else:
        md += ['## 梯级源异常', '', '- 无（各梯级五语对象/文件全部在场）', '']
    for st in all_stats:
        md += ['## en→%s' % st['target'], '',
               '| 指标 | 值 |', '|---|---|',
               '| 1.1 en_US 键数 | %d |' % st['en_keys'],
               '| 键桥配对数（梯上命中） | %d |' % st['bridged_keys'],
               ] + ['| 供给级 %s | %d |' % (lv, st['per_level'][lv]) for lv in LADDER_NAMES] + [
               '| UNTRANSLATED（值==en，不进词典） | %d |' % st['untranslated'],
               '| AMBIGUOUS 组数 | %d |' % st['ambiguous_groups'],
               '| AMBIGUOUS 涉及键数 | %d |' % st['ambiguous_keys'],
               '| PLACEHOLDER-MISMATCH | %d |' % st['placeholder_mismatch'],
               '| NO_SUPPLY（全梯无键） | %d |' % st['no_supply'],
               '| DNT 砍除 | %d |' % len(st['dnt_dropped']),
               '| OK（=词典 class OK 数） | %d |' % st['ok'],
               '| 词典行数（OK+AMB组+PH） | %d |' % len(st['rows']),
               '',
               ]
    md += ['## curated 裁决行（案卷㈖，派生后套用）', '',
           '- drift-backfill ×5: `%s` ← menu.mods 梯值（现取，禁手抄）' % BACKFILL_EN]
    for (lang, ev), (tv, note) in sorted(BTN_FIT.items()):
        md += ['- btn-fit %s: `%s` → `%s`（%s）' % (lang, ev, tv, note)]
    md += ['']
    md += ['## 码点带清单（target 值去重字符，页=ch>>8 hex）', '']
    for lang in LANGS5:
        if lang not in per_lang_pages:
            continue
        md += ['- %s: %d 页 → %s' % (lang, len(per_lang_pages[lang]),
                                      ' '.join('%02x' % p for p in per_lang_pages[lang]))]
    for zh in ('zh_CN', 'zh_TW'):
        if zh_pages[zh] is not None:
            md += ['- %s（既有典）: %d 页 → %s' % (zh, len(zh_pages[zh]),
                                                    ' '.join('%02x' % p for p in zh_pages[zh]))]
        else:
            md += ['- %s（既有典）: 文件缺失，未并入' % zh]
    md += ['', '- **全典并集总页数: %d**（供 unifont 扩页核账）' % len(union_pages),
           '- 并集页清单: %s' % ' '.join('%02x' % p for p in sorted(union_pages)), '']
    with open(os.path.join(out_tmp, 'lang5-recon.md'), 'w', encoding='utf-8', newline='') as f:
        f.write('\n'.join(md))
    with open(os.path.join(out_tmp, 'lang5-sample.txt'), 'w', encoding='utf-8', newline='') as f:
        f.write('\n'.join(samples))
    print('写出 lang5-recon.md / lang5-sample.txt, 并集码点页数=%d' % len(union_pages))
    return 0


if __name__ == '__main__':
    sys.exit(main())
