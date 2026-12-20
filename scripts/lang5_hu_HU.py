# -*- coding: utf-8 -*-
"""hu_HU 人工译表（lang5 扩面，案卷㉜附表制镜像 lang10_tables.py）。

覆盖面=lang5-keys.json 全量：LABEL 4 + VALUE 14 + STAGE 14 + Z2 49 +
DEMO 56 + B14 6 + GAPZ2 7 + HBZ2 119（=Z2+STAGE+复合钮 4×14，代码合成）
+ ERA/DELW/PREFIX_SEP 单串。
制式：连读拆行族逐语重拆、上下行连读成句（㉗先例）；行首双空格=游戏缩进保形；
截形对（`Have some stuff`/`p.s. Right clic`）取全形值（㉙先例）；
`Steve Co.` 保英（用户裁定）；minecraft.net/PCGamer.com 字面保形；
chunk 不译（照 pl/cs/nl 面词干+匈牙利黏着变格）；全篇 Informálozás(tegeződés)人称一致。
"""

LANG = 'hu_HU'
PREFIX_SEP = ' '   # 药水前缀与名词分隔（GAP_PREFIX_SEP 欧洲面惯例=单空格）
ERA = 'Húha!'      # Gasp! 成就钮题感叹
DELW = 'örökre el fog veszni!'   # will be lost forever! 续行碎片（世界名后置,保留尾 !）

LABEL = {'Shape': 'Alak', 'Size': 'Méret', 'Theme': 'Téma', 'Type': 'Típus'}

VALUE = {'Normal': 'Normál', 'Small': 'Kicsi', 'Huge': 'Hatalmas', 'Hell': 'Pokol',
         'Paradise': 'Paradicsom', 'Woods': 'Erdő', 'Square': 'Négyzet', 'Long': 'Hosszú',
         'Deep': 'Mély', 'Island': 'Sziget', 'Original': 'Eredeti',
         'Inland': 'Szárazföldi', 'Floating': 'Lebegő', 'Flat': 'Lapos'}

STAGE = {'Soiling..': 'Talaj lerakása..', 'Lighting..': 'Megvilágítás..',
         'Carving..': 'Faragás..', 'Raising..': 'Emelés..', 'Eroding..': 'Erozió..',
         'Growing..': 'Növekedés..', 'Planting..': 'Beültetés..', 'Watering..': 'Öntözés..',
         'Melting..': 'Olvasztás..', 'Spawning..': 'Lények idézése..',
         'Building..': 'Építés..', 'Assembling..': 'Összeállítás..',
         'Post-processing..': 'Utófeldolgozás..', 'Calculating light..': 'Fény számítása..'}

Z2 = {
 'The default look of Minecraft': 'A Minecraft alapértelmezett megjelenése',
 'Saving chunks': 'Chunkok mentése', 'Loading chunks': 'Chunkok betöltése',
 'Game menu': 'Játékmenü', 'Saving level..': 'Világ mentése..',
 'Now playing': 'Most szól',
 'Minecraft has run out of memory.': 'A Minecraftból elfogyott a memória.',
 'This could be caused by a bug in the game or by the':
     'Ennek oka lehet a játék egyik hibája, vagy az,',
 'Java Virtual Machine not being allocated enough':
     'hogy a Java Virtual Machine nem kapott elég',
 'memory. If you are playing in a web browser, try':
     'memóriát. Ha webböngészőben játszol, töltsd',
 'downloading the game and playing it offline.':
     'le a játékot, és játssz offline.',
 'Please restart the game.': 'Indítsd újra a játékot.',
 'Level save conflict': 'Világmentési ütközés',
 'Minecraft detected a conflict in the level save data.':
     'A Minecraft ütközést észlelt a világ mentési adataiban.',
 'This could be caused by two copies of the game':
     'Ennek oka lehet, hogy a játék két példánya',
 'accessing the same level.': 'ugyanahhoz a világhoz fér hozzá.',
 'To prevent level corruption, the current game has quit.':
     'A világ sérülésének megakadályozása érdekében a játék kilépett.',
 'Purchase the game to be able': 'Vásárold meg a játékot, hogy',
 'to save your levels online.': 'online elmenthesd a világaidat.',
 'Purchase at minecraft.net': 'Vásárlás a minecraft.net-en',
 '(Or logged in from another location)': '(vagy másik helyről bejelentkezve)',
 'Bad message': 'Érvénytelen üzenet',
 'Enter level name:': 'Add meg a világ nevét:',
 'Generate new level...': 'Új világ generálása...',
 'Save level': 'Világ mentése', 'Save level..': 'Világ mentése..',
 'Load level..': 'Világ betöltése..', 'Huge': 'Hatalmas',
 'Reading..': 'Olvasás..', 'Writing..': 'Írás..',
 'Preparing entities..': 'Entitások előkészítése..',
 'Client error': 'Klienshiba', 'The game broke!': 'A játék elromlott!',
 'Singleplayer!': 'Egyjátékos!',
 'Load file...': 'Fájl betöltése...', 'Save file...': 'Fájl mentése...',
 'Select block': 'Blokk kiválasztása', '- empty -': '- üres -',
 'Getting level list..': 'Világlista lekérése..', 'Selecting file..': 'Fájl kiválasztása..',
 'Failed to load levels': 'Nem sikerült betölteni a világokat',
 'Change world...': 'Világ váltása...',
 'Play tutorial level': 'Oktatóvilág lejátszása', 'Save': 'Mentés',
 'Limit framerate': 'Képfrekvencia korlátozása',
 'Save location:': 'Mentés helye:', 'Load location:': 'Betöltés helye:',
 'Grabbing large screenshot': 'Izometrikus képernyőkép készítése',
 'Rendering': 'Renderelés',
}

DEMO = {
 'Play demo world': 'Demóvilág lejátszása', 'Reset demo world': 'Demóvilág visszaállítása',
 'The first day dawns!': 'Megvirradt az első nap!',
 'The second day dawns!': 'Megvirradt a második nap!',
 'The third day dawns!': 'Megvirradt a harmadik nap!',
 'The fourth day dawns!': 'Megvirradt a negyedik nap!',
 'The fifth day dawns!': 'Megvirradt az ötödik nap!',
 'The demo is over (day 6)': 'A demó véget ért (6. nap)',
 'there are only two more days remaining!': 'már csak két nap van hátra!',
 'The final day has dawned, and the demo is': 'Eljött az utolsó nap, és a demó',
 'about to expire!': 'lejáróban van!',
 'Buy the full version of Minecraft to continue':
     'Vedd meg a Minecraft teljes változatát, hogy',
 'playing this world!': 'folytatni tudd a játékot ebben a világban!',
 'Purchase now!': 'Vásárold meg most!', 'Continue playing!': 'Játék folytatása!',
 'Move by pressing W, A, S, D': 'Mozogj a W, A, S, D billentyűkkel',
 'Look around using the mouse': 'Nézelődj az egérrel',
 'Open the inventory by pressing E': 'Nyomd meg az E-t a leltár megnyitásához',
 'Press F1 to toggle the GUI': 'Nyomd meg az F1-et a GUI váltásához',
 'Press F2 to take a screenshot': 'Nyomd meg az F2-t képernyőképhez',
 'To be able to mine rock or minerals, you need':
     'A kő vagy ércek bányászásához szükséged van',
 'to craft a pickaxe. To do that, you need to': 'egy csákányra. Ehhez először egy',
 'craft a workbench.': 'barkácsasztalt kell készítened.',
 'To craft something, try to "draw" the item':
     'Valami készítéséhez próbáld meg "lerajzolni" a',
 'in the crafting area in your inventory or on':
     'tárgyat a leltárad barkácsmezőjében, vagy a',
 'a workbench using the correct resources.': 'barkácsasztalon a megfelelő alapanyagokból.',
 '(A workbench is four blocks of wood)': '(A barkácsasztal négy fablokk)',
 'p.s. Right click': 'U.I.: jobb kattintás', 'to open!': 'a megnyitáshoz!',
 'Have some stuff!': 'Itt egy kis holmi!', 'Have some stuff': 'Itt egy kis holmi!',
 'p.s. Right clic': 'U.I.: jobb kattintás', 'Large chest': 'Nagy láda',
 'In the full version of the game, you can:': 'A játék teljes változatában:',
 '* Play for more than five days': '* Öt napnál tovább játszani',
 '* Play multiplayer with your friends': '* Többjátékosan játszani a barátaiddal',
 '* Create your own custom player texture': '* Egyedi játékos-textúrát készíteni',
 '* Have multiple saves, and each new world':
     '* Több mentéssel rendelkezni, és minden új világ',
 '  is randomly generated and unique.': '  véletlenszerűen generált és egyedi.',
 'So hurry up and build the best base you can,':
     'Szóval siess, és építsd meg a legjobb bázist,',
 'This demo will last for five in-game days, or':
     'Ez a demó öt játékbéli napig tart, azaz',
 'about 1 hour and 40 minutes of real time.': 'kb. 1 óra 40 perc valós időben.',
 'When the time has run out, you will still be able':
     'Ha lejár az idő, akkor is folytathatod',
 'to keep playing this world, keeping everything':
     'a játékot ebben a világban, megőrizve mindent,',
 "you've built and all your items.": 'amit építettél, és az összes tárgyadat.',
 'When you purchase the game, you will be able':
     'Ha megveszed a játékot, már járkálhatsz és',
 'to walk around and look at the world, but you':
     'szemlélődhetsz a világban, de nem léphetsz',
 "won't be able to interact with the world.": 'interakcióba a világgal.',
 'You can restart the demo at any time from the':
     'A demót bármikor újraindíthatod a',
 'main menu, but you can only have one world': 'főmenüből, de csak egy világ lehet',
 'active at a time, so doing so will reset your': 'aktív egyszerre, így ez törli a',
 'progress.': 'haladásodat.',
 "Here's what other players have made:": 'Íme, mit építettek más játékosok:',
 'Read about Minecraft on PCGamer.com:': 'Olvass a Minecraftról a PCGamer.com-on:',
 'For further hints and spoilers:': 'További tippek és spoilerek:',
 'Time remaining:': 'Hátralévő idő:',
}

B14 = {
 'Steve Co. Supply Crate': 'Steve Co. ellátmányos láda',
 'You need a Steve Co. Supply Crate Key to': 'Ezt csak egy Steve Co. ellátmányos láda',
 'open this. You can pick one up at the': 'kulcsával nyithatod ki. Szerezz egyet a',
 'Minecraft store.': 'Minecraft boltban.',
 'Not now': 'Később', 'Go to store': 'Ugrás a boltba',
}

GAPZ2 = {
 'is some invite-only testing going on.': 'folyik némi tesztelés kizárólag meghívottaknak.',
 'is some very buggy early testing going on.': 'folyik egy nagyon bugos, korai tesztelés.',
 "If you've received an invite code, enter the code below:":
     'Ha kaptál meghívózkodot, írd be alul:',
 'Limit Framerate': 'Képfrekvencia korlátozása',
 'Public (and buggy) testing is coming in a few weeks or so.':
     'Pár héten belül jön a nyilvános (és bugos) tesztelés.',
 'The server is almost never running, but if you want to':
     'A szerver szinte sosem fut, de ha szeretnél',
 'try to connect, enter "%1$s" below:': 'csatlakozni, írd be alul "%1$s":',
}

# HBZ2 = Z2(49) + STAGE(14) + 复合钮 LABEL×VALUE(56) = 119，代码合成保对榫
HBZ2 = dict(Z2)
HBZ2.update(STAGE)
for _lbl, _lv in LABEL.items():
    for _val, _vv in VALUE.items():
        HBZ2['%s: %s' % (_lbl, _val)] = '%s: %s' % (_lv, _vv)
