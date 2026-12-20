# -*- coding: utf-8 -*-
"""bg_BG 人工译表（lang5 一批五面 Phase C 腿，案卷㉜附表同制）。

覆盖面=lang5-keys.json 全量：LABEL 4 + VALUE 14 + STAGE 14 + Z2 49 + DEMO 56 +
B14 6 + GAPZ2 7 + HBZ2 119（=Z2+STAGE+复合钮 4×14，程序化派生保对榫）+ ERA/DELW。
制式：
  - OOM/冲突/购买/demo/b14 族=连读拆行（逐语按行宽重拆、上下行连读成句）；
  - `  is randomly…` 行首双空格=游戏缩进保形；截形对取全形值；
  - `Steve Co.` 保英（用户裁定）；minecraft.net/PCGamer.com 字面保形；
  - GAPZ2 两 info2 碎片承接本面 multiplayer.info1 现值尾 `но има`（名词形续句）；
  - 钮题=вие 命令式/动名词形，照本面梯值惯例（Create New World=Създаване на нов свят、
    Singleplayer=Самостоятелна игра、Inventory=инвентар、Potion=Отвара）。
"""

LANG = 'bg_BG'
PREFIX_SEP = ' '   # 非 CJK 粘连面=单空格（GAP_PREFIX_SEP 先例，前缀+名词分写）
ERA = 'Ох!'        # Gasp!（成就钮题；ru/uk=Ох! 同形=通用感叹词，合法同值）
DELW = 'ще бъде загубен завинаги!'  # "will be lost forever!" 尾碎片（свят 阳性配合）

LABEL = {
    'Shape': 'Форма',
    'Size': 'Размер',
    'Theme': 'Тема',
    'Type': 'Тип',
}

VALUE = {
    'Normal': 'Нормален',
    'Small': 'Малък',
    'Huge': 'Огромен',
    'Hell': 'Ад',
    'Paradise': 'Рай',
    'Woods': 'Гори',
    'Square': 'Квадратен',
    'Long': 'Дълъг',
    'Deep': 'Дълбок',
    'Island': 'Остров',
    'Original': 'Оригинален',
    'Inland': 'Вътрешен',
    'Floating': 'Плаващ',
    'Flat': 'Равен',
}

STAGE = {
    'Soiling..': 'Нанасяне на почва..',
    'Lighting..': 'Осветяване..',
    'Carving..': 'Прорязване..',
    'Raising..': 'Повдигане..',
    'Eroding..': 'Ерозия..',
    'Growing..': 'Растеж..',
    'Planting..': 'Засаждане..',
    'Watering..': 'Напояване..',
    'Melting..': 'Топене..',
    'Spawning..': 'Появяване на създания..',
    'Building..': 'Строене..',
    'Assembling..': 'Сглобяване..',
    'Post-processing..': 'Последваща обработка..',
    'Calculating light..': 'Изчисляване на светлината..',
}

Z2 = {
    'The default look of Minecraft': 'Стандартният вид на Minecraft',
    'Saving chunks': 'Запазване на чанове',
    'Loading chunks': 'Зареждане на чанове',
    'Game menu': 'Игрално меню',
    'Saving level..': 'Запазване на света..',
    'Now playing': 'В момента звучи',
    'Minecraft has run out of memory.': 'Minecraft остана без памет.',
    'This could be caused by a bug in the game or by the':
        'Това може да се дължи на грешка в играта или на',
    'Java Virtual Machine not being allocated enough':
        'това, че на Java Virtual Machine не е отделена',
    'memory. If you are playing in a web browser, try':
        'достатъчно памет. Ако играете в браузър,',
    'downloading the game and playing it offline.':
        'опитайте да изтеглите играта и да играете офлайн.',
    'Please restart the game.': 'Моля, рестартирайте играта.',
    'Level save conflict': 'Конфликт при запазване на света',
    'Minecraft detected a conflict in the level save data.':
        'Minecraft откри конфликт в данните за запазване на света.',
    'This could be caused by two copies of the game':
        'Това може да се дължи на две копия на играта,',
    'accessing the same level.': 'които достъпват един и същ свят.',
    'To prevent level corruption, the current game has quit.':
        'За да се предотврати повреда на света, текущата игра приключи.',
    'Purchase the game to be able': 'Купете играта, за да',
    'to save your levels online.': 'можете да запазвате световете си онлайн.',
    'Purchase at minecraft.net': 'Купете от minecraft.net',
    '(Or logged in from another location)': '(или влизане от друго местоположение)',
    'Bad message': 'Невалидно съобщение',
    'Enter level name:': 'Въведете име на света:',
    'Generate new level...': 'Създаване на нов свят...',
    'Save level': 'Запазване на свят',
    'Save level..': 'Запазване на света..',
    'Load level..': 'Зареждане на света..',
    'Huge': 'Огромен',
    'Reading..': 'Четене..',
    'Writing..': 'Запис..',
    'Preparing entities..': 'Подготвяне на създания..',
    'Client error': 'Грешка в клиента',
    'The game broke!': 'Играта се счупи!',
    'Singleplayer!': 'Самостоятелна игра!',
    'Load file...': 'Зареждане на файл...',
    'Save file...': 'Запазване на файл...',
    'Select block': 'Избор на блок',
    '- empty -': '- празно -',
    'Getting level list..': 'Получаване на списъка със световете..',
    'Selecting file..': 'Избиране на файл..',
    'Failed to load levels': 'Неуспешно зареждане на световете',
    'Change world...': 'Смяна на свят...',
    'Play tutorial level': 'Играйте обучителен свят',
    'Save': 'Запазване',
    'Limit framerate': 'Ограничи FPS',
    'Save location:': 'Място за запазване:',
    'Load location:': 'Място за зареждане:',
    'Grabbing large screenshot': 'Създава се изометрична снимка',
    'Rendering': 'Изобразяване',
}

DEMO = {
    'Play demo world': 'Играйте демо-свят',
    'Reset demo world': 'Нулирайте демо-свят',
    'The first day dawns!': 'Настъпва първият ден!',
    'The second day dawns!': 'Настъпва вторият ден!',
    'The third day dawns!': 'Настъпва третият ден!',
    'The fourth day dawns!': 'Настъпва четвъртият ден!',
    'The fifth day dawns!': 'Настъпва петият ден!',
    'The demo is over (day 6)': 'Демото приключи (ден 6)',
    'there are only two more days remaining!': 'остават само още два дни!',
    'The final day has dawned, and the demo is': 'Настъпи последният ден и демото',
    'about to expire!': 'наближава края си!',
    'Buy the full version of Minecraft to continue': 'Купете пълната версия на Minecraft, за да',
    'playing this world!': 'продължите да играете в този свят!',
    'Purchase now!': 'Купете сега!',
    'Continue playing!': 'Продължете да играете!',
    'Move by pressing W, A, S, D': 'Движете се с W, A, S, D',
    'Look around using the mouse': 'Огледайте се с мишката',
    'Open the inventory by pressing E': 'Отворете инвентара с E',
    'Press F1 to toggle the GUI': 'F1 превключва интерфейса',
    'Press F2 to take a screenshot': 'F2 прави снимка на екрана',
    'To be able to mine rock or minerals, you need': 'За да добивате камък или минерали,',
    'to craft a pickaxe. To do that, you need to': 'трябва да изработите кирка. За целта трябва',
    'craft a workbench.': 'да изработите работна маса.',
    'To craft something, try to "draw" the item': 'За да изработите нещо, опитайте да „нарисувате“',
    'in the crafting area in your inventory or on': 'предмета в зоната за изработка в инвентара или',
    'a workbench using the correct resources.': 'на работната маса с правилните материали.',
    '(A workbench is four blocks of wood)': '(Работната маса са четири дървени блока)',
    'p.s. Right click': 'P.S. Щракнете с десния',
    'to open!': 'бутон, за да отворите!',
    'Have some stuff!': 'Ето ви малко неща!',
    'Have some stuff': 'Ето ви малко неща!',
    'p.s. Right clic': 'P.S. Щракнете с десния',
    'Large chest': 'Голям сандък',
    'In the full version of the game, you can:': 'В пълната версия на играта можете:',
    '* Play for more than five days': '* Да играете повече от пет дни',
    '* Play multiplayer with your friends': '* Да играете заедно с приятели',
    '* Create your own custom player texture': '* Да създадете своя текстура на играча',
    '* Have multiple saves, and each new world': '* Да имате много запазвания, и всеки нов свят',
    '  is randomly generated and unique.': '  се генерира на случаен принцип и е уникален.',
    'So hurry up and build the best base you can,': 'Затова побързайте и поставете най-добрата база,',
    'This demo will last for five in-game days, or': 'Това демо трае пет игрови дни, или',
    'about 1 hour and 40 minutes of real time.': 'около 1 час и 40 минути реално време.',
    'When the time has run out, you will still be able': 'Когато времето изтече, все още ще можете',
    'to keep playing this world, keeping everything': 'да играете в този свят, запазвайки всичко,',
    "you've built and all your items.": 'което сте построили, и всички ви предмети.',
    'When you purchase the game, you will be able': 'След като купите играта, ще можете',
    'to walk around and look at the world, but you': 'да се разхождате и оглеждате света, но няма',
    "won't be able to interact with the world.": 'да взаимодействате с него.',
    'You can restart the demo at any time from the': 'Можете да рестартирате демото по всяко време от',
    'main menu, but you can only have one world': 'главното меню, но само един свят може да е',
    'active at a time, so doing so will reset your': 'активен едновременно, затова това нулира',
    'progress.': 'напредъка ви.',
    "Here's what other players have made:": 'Ето какво са създали други играчи:',
    'Read about Minecraft on PCGamer.com:': 'Прочетете за Minecraft на PCGamer.com:',
    'For further hints and spoilers:': 'Още съвети и спойлери:',
    'Time remaining:': 'Оставащо време:',
}

B14 = {
    'Steve Co. Supply Crate': 'Сандък с припаси на Steve Co.',
    'You need a Steve Co. Supply Crate Key to': 'Трябва ви ключ от сандъка с припаси на',
    'open this. You can pick one up at the': 'Steve Co., за да отворите това. Вземете такъв',
    'Minecraft store.': 'от магазина на Minecraft.',
    'Not now': 'Не сега',
    'Go to store': 'Към магазина',
}

GAPZ2 = {
    # info2 两碎片承接本面 info1 现值尾 `но има`（名词形续句，连读成句）
    'is some invite-only testing going on.': 'тестване само по покани.',
    'is some very buggy early testing going on.': 'ранно тестване, пълно с бъгове.',
    "If you've received an invite code, enter the code below:":
        'Ако сте получили код за покана, въведете го по-долу:',
    'Limit Framerate': 'Ограничи FPS',
    'Public (and buggy) testing is coming in a few weeks or so.':
        'Публичното (и бъгаво) тестване идва след няколко седмици.',
    'The server is almost never running, but if you want to':
        'Сървърът почти никога не работи, но ако искате',
    'try to connect, enter "%1$s" below:': 'да пробвате връзка, въведете "%1$s" по-долу:',
}

# HBZ2 = Z2 字面 49 + 阶段串 14 + 复合钮 4×14=56（复合钮值=LABEL:VALUE 拼接，
# 与 hardcoded_backfill apply() 的 '%s: %s' 制式同构，程序化派生禁手抄）
HBZ2 = {}
HBZ2.update(Z2)
HBZ2.update(STAGE)
for _lbl in LABEL:
    for _val in VALUE:
        HBZ2['%s: %s' % (_lbl, _val)] = '%s: %s' % (LABEL[_lbl], VALUE[_val])
