# -*- coding: utf-8 -*-
"""zh_TW 面 63 行旧债回补（案卷㉜，v0.2.3）：
缺口构成（out/tmp/tw_gap.py 对账）=PCG 演示 55 + b1.4 crate 弹窗 6 + 成就钮题 1 + 计时 SEG 1。
译制口径=zh 值繁体化 + 26.x zh_tw.json 主源词形对榫（試玩/物品欄/滑鼠/擷圖/連線/
自訂/選單/「」引号制；demo.help.buy=立即購買！/later=繼續進行遊戲！直取）。
连读碎片行保持 zh 同位断句（en 碎片边界=绘制侧钉死，不随语言变）。
幂等门：剥 'curated:tw-backfill' 行后重写。用法：python scripts/tw_backfill.py
"""
import io
import os

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TW = os.path.join(REPO, 'dicts', 'en-zh_TW.tsv')
MARK = 'curated:tw-backfill'

# (en, tw, src_keys注记)
ROWS = [
 ('Gasp!', '喘口氣！', 'hardcoded:成就钮题[%s,时代形对榫zh,案卷㉜]' % MARK),
 ('Play demo world', '進入試玩世界', 'hardcoded:PCG演示[%s,案卷㉜]' % MARK),
 ('Reset demo world', '重置試玩世界', 'hardcoded:PCG演示[%s,案卷㉜]' % MARK),
 ('The first day dawns!', '第一天破曉！', 'hardcoded:PCG演示[%s,案卷㉜]' % MARK),
 ('The second day dawns!', '第二天破曉！', 'hardcoded:PCG演示[%s,案卷㉜]' % MARK),
 ('The third day dawns!', '第三天破曉！', 'hardcoded:PCG演示[%s,案卷㉜]' % MARK),
 ('The fourth day dawns!', '第四天破曉！', 'hardcoded:PCG演示[%s,案卷㉜]' % MARK),
 ('The fifth day dawns!', '第五天破曉！', 'hardcoded:PCG演示[%s,案卷㉜]' % MARK),
 ('The demo is over (day 6)', '試玩已結束（第6天）',
  'hardcoded:PCG演示[%s,语义桥=demo.demoExpired,案卷㉜]' % MARK),
 ('there are only two more days remaining!', '只剩下兩天了！',
  'hardcoded:PCG演示[%s,案卷㉜]' % MARK),
 ('The final day has dawned, and the demo is', '最後一天到來，試玩即將',
  'hardcoded:PCG演示[%s,案卷㉜]' % MARK),
 ('about to expire!', '結束！', 'hardcoded:PCG演示[%s,案卷㉜]' % MARK),
 ('Buy the full version of Minecraft to continue', '購買 Minecraft 完整版，繼續',
  'hardcoded:PCG演示[%s,案卷㉜]' % MARK),
 ('playing this world!', '遊玩此世界！', 'hardcoded:PCG演示[%s,案卷㉜]' % MARK),
 ('Purchase now!', '立即購買！',
  'hardcoded:PCG演示[%s,语义桥=demo.help.buy=立即購買！直取,案卷㉜]' % MARK),
 ('Continue playing!', '繼續進行遊戲！',
  'hardcoded:PCG演示[%s,语义桥=demo.help.later=繼續進行遊戲！直取,案卷㉜]' % MARK),
 ('Move by pressing W, A, S, D', '按下 W、A、S、D 鍵移動',
  'hardcoded:PCG演示[%s,语义桥=demo.help.movementShort TW词形,案卷㉜]' % MARK),
 ('Look around using the mouse', '使用滑鼠以查看四周',
  'hardcoded:PCG演示[%s,语义桥=demo.help.movementMouse=滑鼠直取,案卷㉜]' % MARK),
 ('Open the inventory by pressing E', '按下 E 鍵開啟物品欄',
  'hardcoded:PCG演示[%s,语义桥=demo.help.inventory=物品欄,案卷㉜]' % MARK),
 ('Press F1 to toggle the GUI', '按 F1 切換介面顯示', 'hardcoded:PCG演示[%s,案卷㉜]' % MARK),
 ('Press F2 to take a screenshot', '按 F2 保存擷圖留念',
  'hardcoded:PCG演示[%s,擷图=demo.day.6 TW词形,案卷㉜]' % MARK),
 ('To be able to mine rock or minerals, you need', '要挖掘岩石或礦物，你需要',
  'hardcoded:PCG演示[%s,案卷㉜]' % MARK),
 ('to craft a pickaxe. To do that, you need to', '一把鎬。而要合成鎬，你需要',
  'hardcoded:PCG演示[%s,案卷㉜]' % MARK),
 ('craft a workbench.', '先合成一個工作台。', 'hardcoded:PCG演示[%s,案卷㉜]' % MARK),
 ('To craft something, try to "draw" the item', '想合成物品，試著在物品欄或工作台的',
  'hardcoded:PCG演示[%s,案卷㉜]' % MARK),
 ('in the crafting area in your inventory or on', '合成區裡，用正確的材料「畫」出',
  'hardcoded:PCG演示[%s,引号TW制,案卷㉜]' % MARK),
 ('a workbench using the correct resources.', '該物品。', 'hardcoded:PCG演示[%s,案卷㉜]' % MARK),
 ('(A workbench is four blocks of wood)', '（工作台由四塊木材合成）',
  'hardcoded:PCG演示[%s,案卷㉜]' % MARK),
 ('p.s. Right click', '附註：點擊右鍵', 'hardcoded:PCG演示[%s,案卷㉜]' % MARK),
 ('to open!', '即可打開！', 'hardcoded:PCG演示[%s,案卷㉜]' % MARK),
 ('Have some stuff!', '送你點好東西！', 'hardcoded:PCG演示[%s,案卷㉜]' % MARK),
 ('Have some stuff', '送你點好東西！', 'hardcoded:PCG演示[%s,案卷㉜]' % MARK),
 ('p.s. Right clic', '附註：點擊右鍵', 'hardcoded:PCG演示[%s,截形,案卷㉜]' % MARK),
 ('Large chest', '大箱子', 'hardcoded:PCG演示[%s,案卷㉜]' % MARK),
 ('In the full version of the game, you can:', '在完整版遊戲中，你可以：',
  'hardcoded:PCG演示[%s,案卷㉜]' % MARK),
 ('* Play for more than five days', '* 遊玩超過五天', 'hardcoded:PCG演示[%s,案卷㉜]' % MARK),
 ('* Play multiplayer with your friends', '* 與好友連線遊玩',
  'hardcoded:PCG演示[%s,联机=連線TW制,案卷㉜]' % MARK),
 ('* Create your own custom player texture', '* 製作自訂玩家皮膚',
  'hardcoded:PCG演示[%s,自定义=自訂TW制,案卷㉜]' % MARK),
 ('* Have multiple saves, and each new world', '* 擁有多個儲存檔，每個新世界',
  'hardcoded:PCG演示[%s,案卷㉜]' % MARK),
 ('  is randomly generated and unique.', '  都是隨機生成、獨一無二的。',
  'hardcoded:PCG演示[%s,案卷㉜]' % MARK),
 ('So hurry up and build the best base you can,', '所以抓緊蓋出你最好的基地吧，',
  'hardcoded:PCG演示[%s,案卷㉜]' % MARK),
 ('This demo will last for five in-game days, or', '本試玩版將持續遊戲內五天，',
  'hardcoded:PCG演示[%s,案卷㉜]' % MARK),
 ('about 1 hour and 40 minutes of real time.', '約為現實時間 1 小時 40 分鐘。',
  'hardcoded:PCG演示[%s,案卷㉜]' % MARK),
 ('When the time has run out, you will still be able', '時間結束後，你仍可繼續遊玩此世界，',
  'hardcoded:PCG演示[%s,案卷㉜]' % MARK),
 ('to keep playing this world, keeping everything', '保留你所蓋的',
  'hardcoded:PCG演示[%s,案卷㉜]' % MARK),
 ('you\'ve built and all your items.', '一切與所有物品。',
  'hardcoded:PCG演示[%s,案卷㉜]' % MARK),
 ('When you purchase the game, you will be able', '購買遊戲後，你將能夠',
  'hardcoded:PCG演示[%s,案卷㉜]' % MARK),
 ('to walk around and look at the world, but you', '在世界各地漫步觀光，但你',
  'hardcoded:PCG演示[%s,案卷㉜]' % MARK),
 ('won\'t be able to interact with the world.', '無法與世界互動。',
  'hardcoded:PCG演示[%s,案卷㉜]' % MARK),
 ('You can restart the demo at any time from the', '你可以隨時從主選單重新開始試玩，',
  'hardcoded:PCG演示[%s,主菜单=主選單TW制,案卷㉜]' % MARK),
 ('main menu, but you can only have one world', '但同時只能有一個世界',
  'hardcoded:PCG演示[%s,案卷㉜]' % MARK),
 ('active at a time, so doing so will reset your', '處於活動狀態，這樣做會重置',
  'hardcoded:PCG演示[%s,案卷㉜]' % MARK),
 ('progress.', '你的進度。', 'hardcoded:PCG演示[%s,案卷㉜]' % MARK),
 ('Here\'s what other players have made:', '來看看其他玩家的傑作：',
  'hardcoded:PCG演示[%s,案卷㉜]' % MARK),
 ('Read about Minecraft on PCGamer.com:', '在 PCGamer.com 上閱讀 Minecraft 報導：',
  'hardcoded:PCG演示[%s,案卷㉜]' % MARK),
 ('For further hints and spoilers:', '更多提示與劇透請見：',
  'hardcoded:PCG演示[%s,案卷㉜]' % MARK),
 ('Time remaining:', '剩餘時間:',
  'hardcoded:PCG演示计时[%s,SEG标签腿,语义桥=demo.remainingTime=剩餘時間：直取,案卷㉜]' % MARK),
 ('Steve Co. Supply Crate', 'Steve公司補給箱',
  'hardcoded:sv弹窗[%s,b1.4 crate弹窗,案卷㉜]' % MARK),
 ('You need a Steve Co. Supply Crate Key to', '打開此箱需要一把Steve公司補給箱',
  'hardcoded:sv弹窗[%s,b1.4 crate弹窗连读1,案卷㉜]' % MARK),
 ('open this. You can pick one up at the', '鑰匙。你可以前往',
  'hardcoded:sv弹窗[%s,b1.4 crate弹窗连读2,案卷㉜]' % MARK),
 ('Minecraft store.', 'Minecraft商店獲取。',
  'hardcoded:sv弹窗[%s,b1.4 crate弹窗连读3,案卷㉜]' % MARK),
 ('Not now', '暫不', 'hardcoded:sv弹窗[%s,案卷㉜]' % MARK),
 ('Go to store', '前往商店', 'hardcoded:sv弹窗[%s,案卷㉜]' % MARK),
]


def main():
    with io.open(TW, encoding='utf-8') as f:
        lines = f.read().split('\n')
    header = lines[0]
    keep = [l for l in lines[1:] if l.strip() and MARK not in l]
    ens = {l.split('\t')[0] for l in keep}
    add = [r for r in ROWS if r[0] not in ens]
    with io.open(TW, 'w', encoding='utf-8', newline='\n') as f:
        f.write(header + '\n')
        for l in keep:
            f.write(l + '\n')
        for en, tv, keys in add:
            f.write('%s\t%s\t%s\tOK\n' % (en, tv, keys))
    ok = sum(1 for l in keep if len(l.split('\t')) >= 4 and l.split('\t')[3] == 'OK')
    print('tw_backfill: +%d 行（表=%d，已在面=%d）OK 总=%d' % (
        len(add), len(ROWS), len(ROWS) - len(add), ok + len(add)))


if __name__ == '__main__':
    main()
