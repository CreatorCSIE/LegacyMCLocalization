# -*- coding: utf-8 -*-
"""lang5 批 fi_FI 人工译表（硬编码轨五语补齐腿之一）。

术语基线=dicts/en-fi_FI.tsv 现行梯值：
  world=maailma, Singleplayer=Yksinpeli, Multiplayer=Moninpeli,
  inventory=tavaraluettelo, entity=olento, block=kuutio, chest=arkku,
  Crafting Table(workbench)=työpöytä, pickaxe=hakku, screenshot=kuvakaappaus,
  framerate=kuvataajuus, demo=kokeilu(selectWorld.createDemo=…kokeilumaailma),
  Normal=Normaali, Small=Pieni, empty=tyhjä。
进度串=fi 官方被动进行形（Building terrain=Muovataan maastoa 先例）。
连读拆行族=㉗ 拆行制（OOM/冲突/购买/demo/b14 碎片上下行连读成句）。
chunk 保英（sv chunkar/da chunks 同族借词），Steve Co. 保形（用户裁定）。
"""

LANG = 'fi_FI'

# 药水前缀与名词分隔符（GAP_PREFIX_SEP 先例：非 CJK 粘连面=单空格，同 sv/da）
PREFIX_SEP = ' '

# era 钮题 "Gasp!"（成就钮感叹形，全梯纯自译；sv Herregud!/da Sådan! 同族）
ERA = 'Ai je!'

# deleteWarning 尾碎片 "will be lost forever!"（fi 梯全值 poistetaan lopullisesti!
# (Pitkä aika!) 剥尾饰括，㉚ 全值剥尾制）
DELW = 'poistetaan lopullisesti!'

# ── 复合钮标签 ──
LABEL = {
    'Shape': 'Muoto',
    'Size': 'Koko',
    'Theme': 'Teema',
    'Type': 'Tyyppi',
}

# ── 复合钮值（14 枚）──
VALUE = {
    'Normal': 'Normaali',
    'Small': 'Pieni',
    'Huge': 'Valtava',
    'Hell': 'Helvetti',
    'Paradise': 'Paratiisi',
    'Woods': 'Metsät',
    'Square': 'Neliö',
    'Long': 'Pitkä',
    'Deep': 'Syvä',
    'Island': 'Saari',
    'Original': 'Alkuperäinen',
    'Inland': 'Sisämaa',
    'Floating': 'Kelluva',
    'Flat': 'Laakea',
}

# ── Indev 生成阶段串（14 枚，双点形照惯例，fi 被动进行形）──
STAGE = {
    'Soiling..': 'Multaa lisätään..',
    'Lighting..': 'Valaistaan..',
    'Carving..': 'Kaivetaan..',
    'Raising..': 'Kohotetaan..',
    'Eroding..': 'Kulutetaan..',
    'Growing..': 'Kasvatetaan..',
    'Planting..': 'Istutetaan..',
    'Watering..': 'Kastellaan..',
    'Melting..': 'Sulataan..',
    'Spawning..': 'Luodaan olentoja..',
    'Building..': 'Rakennetaan..',
    'Assembling..': 'Kootaan..',
    'Post-processing..': 'Jälkikäsitellään..',
    'Calculating light..': 'Lasketaan valaistusta..',
}

# ── Z2 字面 49 枚（连读族=㉗ 拆行制）──
Z2 = {
    'The default look of Minecraft': 'Minecraftin oletustekstuuri',
    'Saving chunks': 'Tallennetaan chunkkeja',
    'Loading chunks': 'Ladataan chunkkeja',
    'Game menu': 'Pelin valikko',
    'Saving level..': 'Tallennetaan maailmaa..',
    'Now playing': 'Nyt soi',
    'Minecraft has run out of memory.': 'Minecraftista muisti loppui.',
    'This could be caused by a bug in the game or by the':
        'Syynä voi olla pelin virhe tai se, että',
    'Java Virtual Machine not being allocated enough':
        'Java Virtual Machine -ympäristölle ei ole varattu',
    'memory. If you are playing in a web browser, try':
        'riittävästi muistia. Jos pelaat selaimessa,',
    'downloading the game and playing it offline.':
        'lataa peli ja pelaa sitä offline-tilassa.',
    'Please restart the game.': 'Käynnistä peli uudelleen.',
    'Level save conflict': 'Maailman tallennusristiriita',
    'Minecraft detected a conflict in the level save data.':
        'Minecraft havaitsi ristiriidan maailman tallennustiedoissa.',
    'This could be caused by two copies of the game':
        'Syynä voi olla kaksi saman pelin kopiota,',
    'accessing the same level.': 'jotka käyttävät samaa maailmaa.',
    'To prevent level corruption, the current game has quit.':
        'Maailman vioittumisen estämiseksi nykyinen peli on suljettu.',
    'Purchase the game to be able': 'Osta peli, jotta voit',
    'to save your levels online.': 'tallentaa maailmasi verkossa.',
    'Purchase at minecraft.net': 'Osta osoitteesta minecraft.net',
    '(Or logged in from another location)': '(tai kirjautunut toisesta sijainnista)',
    'Bad message': 'Virheellinen viesti',
    'Enter level name:': 'Anna maailman nimi:',
    'Generate new level...': 'Luo uusi maailma...',
    'Save level': 'Tallenna maailma',
    'Save level..': 'Tallennetaan maailmaa..',
    'Load level..': 'Ladataan maailmaa..',
    'Huge': 'Valtava',
    'Reading..': 'Luetaan..',
    'Writing..': 'Kirjoitetaan..',
    'Preparing entities..': 'Valmistellaan olentoja..',
    'Client error': 'Asiakasvirhe',
    'The game broke!': 'Peli meni rikki!',
    'Singleplayer!': 'Yksinpeli!',
    'Load file...': 'Lataa tiedosto...',
    'Save file...': 'Tallenna tiedosto...',
    'Select block': 'Valitse kuutio',
    '- empty -': '- tyhjä -',
    'Getting level list..': 'Haetaan maailmalistaa..',
    'Selecting file..': 'Valitaan tiedostoa..',
    'Failed to load levels': 'Maailmojen lataaminen epäonnistui',
    'Change world...': 'Vaihda maailmaa...',
    'Play tutorial level': 'Pelaa opetusmaailmaa',
    'Save': 'Tallenna',
    'Limit framerate': 'Rajoita kuvataajuutta',
    'Save location:': 'Tallennuspaikka:',
    'Load location:': 'Latauspaikka:',
    'Grabbing large screenshot': 'Otetaan isometrista kuvakaappausta',
    'Rendering': 'Renderöidään',
}

# ── PCG demo 批（56 枚，拆行连读制；行首双空格=游戏缩进保形）──
DEMO = {
    'Play demo world': 'Pelaa kokeilumaailmaa',
    'Reset demo world': 'Nollaa kokeilumaailma',
    'The first day dawns!': 'Ensimmäinen päivä koittaa!',
    'The second day dawns!': 'Toinen päivä koittaa!',
    'The third day dawns!': 'Kolmas päivä koittaa!',
    'The fourth day dawns!': 'Neljäs päivä koittaa!',
    'The fifth day dawns!': 'Viides päivä koittaa!',
    'The demo is over (day 6)': 'Kokeilu on ohi (päivä 6)',
    'there are only two more days remaining!': 'jäljellä on enää kaksi päivää!',
    'The final day has dawned, and the demo is': 'Viimeinen päivä on koittanut, ja kokeilu',
    'about to expire!': 'on umpeutumassa!',
    'Buy the full version of Minecraft to continue': 'Osta Minecraftin täysversio jatkaaksesi',
    'playing this world!': 'pelaamista tässä maailmassa!',
    'Purchase now!': 'Osta nyt!',
    'Continue playing!': 'Jatka pelaamista!',
    'Move by pressing W, A, S, D': 'Liiku näppäimillä W, A, S, D',
    'Look around using the mouse': 'Katsele ympäriinsä hiirellä',
    'Open the inventory by pressing E': 'Paina E avataksesi tavaraluettelon',
    'Press F1 to toggle the GUI': 'Paina F1 vaihtaaksesi käyttöliittymän näkyvyyden',
    'Press F2 to take a screenshot': 'Paina F2 ottaaksesi kuvakaappauksen',
    'To be able to mine rock or minerals, you need': 'Louhiaksesi kiveä tai malmeja sinun',
    'to craft a pickaxe. To do that, you need to': 'täytyy valmistaa hakku. Sitä varten sinun',
    'craft a workbench.': 'täytyy valmistaa työpöytä.',
    'To craft something, try to "draw" the item': 'Valmistaaksesi jotain, yritä "piirtää"',
    'in the crafting area in your inventory or on': 'esine valmistusalueelle tavaraluettelossa tai',
    'a workbench using the correct resources.': 'työpöydällä käyttäen oikeita raaka-aineita.',
    '(A workbench is four blocks of wood)': '(Työpöytä on neljä puukuutiota)',
    'p.s. Right click': 'ps. Oikeaklikkaa',
    'p.s. Right clic': 'ps. Oikeaklikkaa',
    'to open!': 'avataksesi!',
    'Have some stuff!': 'Tässä vähän tavaraa!',
    'Have some stuff': 'Tässä vähän tavaraa!',
    'Large chest': 'Suuri arkku',
    'In the full version of the game, you can:': 'Pelin täysversiossa voit:',
    '* Play for more than five days': '* Pelaa yli viisi päivää',
    '* Play multiplayer with your friends': '* Pelaa moninpeliä ystävien kanssa',
    '* Create your own custom player texture': '* Luo oma pelaajatekstuuri',
    '* Have multiple saves, and each new world': '* Useita tallennuksia, ja jokainen uusi maailma',
    '  is randomly generated and unique.': '  luodaan satunnaisesti ja on ainutlaatuinen.',
    'So hurry up and build the best base you can,': 'Joten kiirehdi ja rakenna paras tukikohtasi,',
    'This demo will last for five in-game days, or': 'Tämä kokeilu kestää viisi pelipäivää, eli',
    'about 1 hour and 40 minutes of real time.': 'noin 1 tunnin ja 40 minuuttia oikeaa aikaa.',
    'When the time has run out, you will still be able': 'Kun aika on umpeutunut, voit yhä',
    'to keep playing this world, keeping everything': 'jatkaa tämän maailman parissa säilyttäen kaiken',
    "you've built and all your items.": 'rakentamasi ja kaikki tavarasi.',
    'When you purchase the game, you will be able': 'Kun ostat pelin, voit kävellä',
    'to walk around and look at the world, but you': 'ympäriinsä ja ihailla maailmaa, mutta et',
    "won't be able to interact with the world.": 'voi vuorovaikuttaa maailman kanssa.',
    'You can restart the demo at any time from the': 'Voit käynnistää kokeilun uudelleen milloin tahansa',
    'main menu, but you can only have one world': 'päävalikosta, mutta sinulla voi olla vain yksi',
    'active at a time, so doing so will reset your': 'maailma kerrallaan, joten se nollaa',
    'progress.': 'edistymisesi.',
    "Here's what other players have made:": 'Katso, mitä muut pelaajat ovat rakentaneet:',
    'Read about Minecraft on PCGamer.com:': 'Lue Minecraftista osoitteessa PCGamer.com:',
    'For further hints and spoilers:': 'Lisää vinkkejä ja juonipaljastuksia:',
    'Time remaining:': 'Aikaa jäljellä:',
}

# ── b1.4 Steve Co. 补给箱弹窗（6 枚，连读拆行）──
B14 = {
    'Steve Co. Supply Crate': 'Steve Co. -tarvikearkku',
    'You need a Steve Co. Supply Crate Key to': 'Tarvitset Steve Co. -tarvikearkun avaimen',
    'open this. You can pick one up at the': 'avataksesi tämän. Sellaisen saat',
    'Minecraft store.': 'Minecraft-kaupasta.',
    'Not now': 'Ei nyt',
    'Go to store': 'Siirry kauppaan',
}

# ── 案卷㉚ gapface Z2 面（7 枚；info2 碎片=1.1 面 info1…mutta 的续行，
#    取 fi 梯 multiplayer.info2「meneillään on …」同族接法）──
GAPZ2 = {
    'is some invite-only testing going on.': 'meneillään on vain kutsuttujen testausta.',
    'is some very buggy early testing going on.': 'meneillään on erittäin bugista varhaista testausta.',
    "If you've received an invite code, enter the code below:":
        'Jos olet saanut kutsukoodin, syötä se alle:',
    'Limit Framerate': 'Rajoita kuvataajuutta',
    'Public (and buggy) testing is coming in a few weeks or so.':
        'Julkinen (ja buginen) testaus alkaa parin viikon päästä.',
    'The server is almost never running, but if you want to':
        'Palvelin on lähes aina pois päältä, mutta jos haluat',
    'try to connect, enter "%1$s" below:': 'yrittää yhteyttä, syötä "%1$s" alle:',
}

# ── HBZ2 硬编码轨全 119 枚 = Z2(49) + STAGE(14) + 复合钮(4×14=56) ──
HBZ2 = dict(Z2)
HBZ2.update(STAGE)
for _lbl, _lv in LABEL.items():
    for _val, _vv in VALUE.items():
        HBZ2['%s: %s' % (_lbl, _val)] = '%s: %s' % (_lv, _vv)
