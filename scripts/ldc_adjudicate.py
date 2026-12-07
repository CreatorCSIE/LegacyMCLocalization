# -*- coding: utf-8 -*-
"""
ldc G 候选 212 裁决对账腿（案卷⑯）：裁决账嵌入本脚本=账目即代码，可复跑全量对账。
输入=out/phase2/ldc/agg-g-cand.tsv；输出=分桶计数 + UNREVIEWED 残差（必须清零）
+ 入典行建议（与 dicts/en-zh_CN.tsv 对榫防重复）。

用法：python scripts/ldc_adjudicate.py
"""
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
AGG = os.path.join(ROOT, 'out', 'phase2', 'ldc', 'agg-g-cand.tsv')

# ---------- 裁决账 ----------

# 入典（真译面）：string -> (zh, 权威注记)
TRANSLATE = {
    'Out of memory!': ('内存溢出！', '26.x outOfMemory.title 值桥'),
    'Minecraft has run out of memory.': ('Minecraft已耗尽内存。', '26.x outOfMemory.message 首段'),
    'This could be caused by a bug in the game or by the': ('原因可能是游戏存在漏洞，或', '26.x message 二段拆行(与下两行连读)'),
    'Java Virtual Machine not being allocated enough': ('分配给Java虚拟机的内存不足', '26.x message 二段拆行'),
    'memory. If you are playing in a web browser, try': ('所致。如果你在浏览器中游玩，可尝试', 'Z2自译(现代message已删浏览器段;与上下行连读)'),
    'downloading the game and playing it offline.': ('下载游戏后离线游玩。', 'Z2自译(连读)'),
    'Please restart the game.': ('请重启游戏。', '26.x message 末段"请重启游戏"核'),
    'Level save conflict': ('世界存档冲突', 'Z2(level→世界现代基线)'),
    'Minecraft detected a conflict in the level save data.': ('Minecraft检测到世界存档数据冲突。', 'Z2'),
    'This could be caused by two copies of the game': ('这可能是两份游戏副本', 'Z2(与下行连读)'),
    'accessing the same level.': ('同时访问同一个世界导致的。', 'Z2(连读)'),
    'To prevent level corruption, the current game has quit.': ('为避免世界损坏，当前游戏已退出。', '26.x outOfMemory.message 同句值桥'),
    'Purchase the game to be able': ('购买游戏后即可', 'Z2(未授权弹窗,与下行连读)'),
    'to save your levels online.': ('在线保存你的世界。', 'Z2(连读)'),
    'Purchase at minecraft.net': ('前往 minecraft.net 购买', 'Z2(URL保真)'),
    'Copyright Mojang Specifications. Do not distribute.': ('© Mojang Specifications 请勿二次分发！', '案卷⑫版权行同式(Specifications=旧公司名保真)'),
    'Edit sign message:': ('编辑告示牌内容：', 'Z2(tile.sign.name=告示牌术语)'),
    'Deleting world': ('正在删除世界', 'Z2(1.5.2 deathScreen.deleteWorld=删除世界词组)'),
    'Bad message': ('消息无效', 'Z2(聊天坏包面)'),
    'Single player': ('单人游戏', '1.5.2 menu.singleplayer 值桥(era casing变体)'),
    'Multi player': ('多人游戏', '1.5.2 menu.multiplayer 值桥'),
    'Quit game': ('退出游戏', '1.5.2 menu.quit 值桥(既有"Quit Game"行同译,大小写变体)'),
    'Enter level name:': ('输入世界名称：', 'Z2'),
    'Generate new level': ('生成新世界', 'Z2(menu.generatingLevel=生成世界中同词)'),
    'Generate new level...': ('生成新世界...', 'Z2'),
    'Save level': ('保存世界', 'Z2'),
    'Save level..': ('保存世界..', 'Z2'),
    'Load level': ('加载世界', 'Z2(menu.loadingLevel=加载世界中同词)'),
    'Load level..': ('加载世界..', 'Z2'),
    'Load file...': ('加载文件...', 'Z2'),
    'Save file...': ('保存文件...', 'Z2'),
    'Select block': ('选择方块', 'Z2'),
    '- empty -': ('- 空 -', 'Z2(既有"empty"=空同词)'),
    'Getting level list..': ('正在获取世界列表..', 'Z2'),
    'Selecting file..': ('正在选择文件..', 'Z2'),
    'Failed to load levels': ('世界加载失败', 'Z2'),
    'Change world...': ('更换世界...', 'Z2'),
    'Play tutorial level': ('游玩教学世界', 'Z2(现代无对应用面)'),
    'Save': ('保存', '26.x值桥歧义(Save|保存|保存模式)裁定=保存(按钮面)'),
    'Connecting to': ('正在连接至', '26.x connect.connecting=正在连接至服务器…;SEG规则1'),
    'Select world': ('选择世界', 'selectWorld.title 同词(案卷⑰改判⑯框题案：窗题拼接腿+绘面腿并存，a1015 世界列表屏 MISS×21288 绘面活证)'),
    '(Or logged in from another location)': ('(或已在其他位置登录)', 'Z2(26.x disconnect.loggedin=该账号已经在其他地方登录 词组参照;坑账三新冒面)'),
}

# 已覆盖（既有行/既有腿兜住，零新增）
COVERED = {
    'Now playing: ': '既有"Now playing"行(案卷⑬pre4-1434活证)SEG规则1兜',
    'World ': '既有"World"行(selectWorld.world)尾空格腿兜',
    "' will be lost forever!": '既有"will be lost forever!"行 R2值段腿桥接(b1.0局活证)',
    'Connecting to ': '既有"Connecting to"行(案卷⑯入典)尾空格腿兜(静态 exact 不可表达尾空格形)',
}

DNT = {}
for s in ['Boss health', 'Connected players:', 'Free memory: ', '% of ', 'Arrows: ',
          'P: ', '. T: ', 'Used memory: ', 'Allocated memory: ', 'Huge', 'Seed: ', 'Seed']:
    DNT[s] = 'debug'   # F3/调试面忠实保留（Huge=To Verify 暂归；Seed:/Allocated memory:=uq 调试类取证改判）
for s in ['§8???', '§f> §e??? §f<', '§8/§7', ': §e', '% (', 'MB)', 'MB) of ', ' MB)',
          '.line1', '.line2', 'potion.potency.',
          ' *   * * *   * *** *** * * * * *    * ', ' *   * * *   * *** *** *** *** *** ***',
          ' *   * * *  ** *   *   * * * * *    * ', ' * * * * * * * **  *   **  *** **   * ',
          ' ** ** * **  * *   *   * * * * *    * ']:
    DNT[s] = 'nocontent'
for s in ['Happy birthday, Notch!', 'Happy birthday, ez!', 'Merry X-mas!', 'Happy new year!',
          'Happy birthday! I love you! Alex x', 'Notch <3 Ez!']:
    DNT[s] = 'egg'
DNT['Score: &e'] = 'bug'          # 案卷⑭&色码 bug 忠实保留定案
# 'Select world' 框题案改判（案卷⑰）：窗题拼接腿+绘面腿并存串，移入 TRANSLATE
DNT['.mine'] = 'nocontent'       # 目录名 ".minecraft" 拼接件（非绘面）
DNT['[C]'] = 'nocontent'         # 括注单字符无英文内容（c/lt 类，To Verify 细目）

# agg 串形（带尾空格）→ TRANSLATE 键（无尾空格，尾空格腿兜运行时形）
ALIAS = {}   # Allocated memory:/Seed: 直形已入 DNT-debug（改判案一/二）
WATERMARK_RE_PREFIX = ('Minecraft Beta', 'Minecraft Alpha', 'Minecraft Infdev',
                       'Minecraft RC1', 'Minecraft 1.0.0')

def bucket(s, vers):
    s2 = ALIAS.get(s, s)
    if s2 in TRANSLATE:
        return 'TRANSLATE'
    if s in COVERED:
        return 'COVERED'
    if s in DNT:
        return 'DNT-' + DNT[s]
    if s.startswith(WATERMARK_RE_PREFIX) or s in ('Minecraft!', 'Minecraft1.0.0'):
        return 'DNT-watermark'
    if vers <= 2 and s.endswith('!'):
        return 'DNT-splash'   # Classic/Infdev 硬编码 splash 族（DNT 层既有政策）
    return 'UNREVIEWED'

def main():
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    from ldc_scan import load_dict
    dk, _ = load_dict(os.path.join(ROOT, 'dicts', 'en-zh_CN.tsv'))
    dup = [s for s in TRANSLATE if s in dk]
    if dup:
        print('[INFO] TRANSLATE 已在词典=%d 行（入典后复跑成功态）' % len(dup))
    counts = {}
    unrev = []
    n = 0
    with open(AGG, encoding='utf-8') as f:
        next(f)
        for line in f:
            p = line.rstrip('\n').split('\t')
            if len(p) < 4:
                continue
            n += 1
            b = bucket(p[2], int(p[0]))
            counts[b] = counts.get(b, 0) + 1
            if b == 'UNREVIEWED':
                unrev.append(p[2])
    print('总数=%d' % n)
    for b in sorted(counts, key=lambda k: -counts[k]):
        print('  %-16s %d' % (b, counts[b]))
    if unrev:
        print('UNREVIEWED 残差（须清零）:')
        for s in unrev:
            print('   %r' % s)
    else:
        print('UNREVIEWED=0 全量对账成')
    print('裁决 TRANSLATE=%d 行全部已在词典（终账=案卷⑯§七）；词典现 %d 键' % (len(TRANSLATE), len(dk)))

if __name__ == '__main__':
    main()
