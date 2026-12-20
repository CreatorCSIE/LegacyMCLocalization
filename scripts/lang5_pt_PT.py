# -*- coding: utf-8 -*-
"""lang5 pt_PT（欧洲葡萄牙语）人工译表：案卷㉜同制附表（LABEL/VALUE/STAGE/Z2/
DEMO/B14/GAPZ2/ERA/DELW/PREFIX_SEP + HBZ2=Z2∪STAGE∪复合钮 119 枚）。

口径：
  - pt_PT 正字：aspeto/facto/detetou（AO90 欧葡形）、ficheiro、ecrã、rato、
    guardar=save、carregar=load、introduzir=enter、transferir=download、
    辅音第二人称 tu 形（precisas/podes/teus）；禁 pt_BR 形（você/salvar/arquivo/tela）。
  - 连读拆行制（㉗ 先例）：OOM/冲突/购买/demo/b14/gap 族逐碎片重拆、上下行连读成句。
  - chunk 保英（es/pt_BR/fr/de 同制）；Steve Co./minecraft.net/PCGamer.com 保形。
  - 截形对（Have some stuff / p.s. Right clic）取全形值（㉙ 先例）。
  - 复合钮 ": " 分隔符照 zh 先例保形；阶段串 ".." 双点形保形。
"""

LANG = 'pt_PT'
PREFIX_SEP = ' '   # 前缀+名词分写（照 pt_BR/es 各欧语先例）
ERA = 'Que susto!'   # "Gasp!" 成就钮题=惊讶感叹（全梯无权威值，自译）
DELW = 'será perdido para sempre!'   # deleteWarning 尾碎片（小写起、保尾 "!"）

LABEL = {
    'Shape': 'Forma',
    'Size': 'Tamanho',
    'Theme': 'Tema',
    'Type': 'Tipo',
}

VALUE = {
    'Normal': 'Normal',
    'Small': 'Pequeno',
    'Huge': 'Enorme',
    'Hell': 'Inferno',
    'Paradise': 'Paraíso',
    'Woods': 'Floresta',
    'Square': 'Quadrado',
    'Long': 'Longo',
    'Deep': 'Profundo',
    'Island': 'Ilha',
    'Original': 'Original',
    'Inland': 'Interior',
    'Floating': 'Flutuante',
    'Flat': 'Plano',
}

STAGE = {
    'Soiling..': 'Aplicando terra..',
    'Lighting..': 'Iluminando..',
    'Carving..': 'Esculpindo..',
    'Raising..': 'Elevando..',
    'Eroding..': 'Erodando..',
    'Growing..': 'Crescendo..',
    'Planting..': 'Plantando..',
    'Watering..': 'Regando..',
    'Melting..': 'Derretendo..',
    'Spawning..': 'Gerando criaturas..',
    'Building..': 'Construindo..',
    'Assembling..': 'Montando..',
    'Post-processing..': 'Pós-processamento..',
    'Calculating light..': 'Calculando luz..',
}

Z2 = {
    'The default look of Minecraft': 'O aspeto predefinido do Minecraft',
    'Saving chunks': 'Guardando chunks',
    'Loading chunks': 'Carregando chunks',
    'Game menu': 'Menu do jogo',
    'Saving level..': 'Guardando mundo..',
    'Now playing': 'Tocando agora',
    'Minecraft has run out of memory.': 'O Minecraft ficou sem memória.',
    'This could be caused by a bug in the game or by the':
        'Isto pode dever-se a um erro no jogo ou ao facto de',
    'Java Virtual Machine not being allocated enough':
        'a Java Virtual Machine não ter memória suficiente.',
    'memory. If you are playing in a web browser, try':
        'Se estiveres a jogar num navegador, tenta',
    'downloading the game and playing it offline.':
        'transferir o jogo e jogá-lo offline.',
    'Please restart the game.': 'Reinicia o jogo.',
    'Level save conflict': 'Conflito ao guardar o mundo',
    'Minecraft detected a conflict in the level save data.':
        'O Minecraft detetou um conflito nos dados de gravação do mundo.',
    'This could be caused by two copies of the game':
        'Isto pode dever-se a duas cópias do jogo',
    'accessing the same level.': 'a aceder ao mesmo mundo.',
    'To prevent level corruption, the current game has quit.':
        'Para evitar a corrupção do mundo, o jogo atual foi encerrado.',
    'Purchase the game to be able': 'Compra o jogo para poderes',
    'to save your levels online.': 'guardar os teus mundos online.',
    'Purchase at minecraft.net': 'Comprar em minecraft.net',
    '(Or logged in from another location)': '(ou iniciaste sessão noutro local)',
    'Bad message': 'Mensagem inválida',
    'Enter level name:': 'Introduz o nome do mundo:',
    'Generate new level...': 'Gerar novo mundo...',
    'Save level': 'Guardar mundo',
    'Save level..': 'Guardar mundo..',
    'Load level..': 'Carregar mundo..',
    'Huge': 'Enorme',
    'Reading..': 'Lendo..',
    'Writing..': 'Escrevendo..',
    'Preparing entities..': 'Preparando entidades..',
    'Client error': 'Erro de cliente',
    'The game broke!': 'O jogo partiu-se!',
    'Singleplayer!': 'Um jogador!',
    'Load file...': 'Carregar ficheiro...',
    'Save file...': 'Guardar ficheiro...',
    'Select block': 'Selecionar bloco',
    '- empty -': '- vazio -',
    'Getting level list..': 'Obtendo lista de mundos..',
    'Selecting file..': 'Selecionando ficheiro..',
    'Failed to load levels': 'Falha ao carregar os mundos',
    'Change world...': 'Mudar de mundo...',
    'Play tutorial level': 'Jogar mundo tutorial',
    'Save': 'Guardar',
    'Limit framerate': 'Limitar FPS',
    'Save location:': 'Local de gravação:',
    'Load location:': 'Local de carregamento:',
    'Grabbing large screenshot': 'Capturando vista isométrica',
    'Rendering': 'Renderizando',
}

DEMO = {
    'Play demo world': 'Jogar mundo demo',
    'Reset demo world': 'Repor mundo demo',
    'The first day dawns!': 'Amanhece o primeiro dia!',
    'The second day dawns!': 'Amanhece o segundo dia!',
    'The third day dawns!': 'Amanhece o terceiro dia!',
    'The fourth day dawns!': 'Amanhece o quarto dia!',
    'The fifth day dawns!': 'Amanhece o quinto dia!',
    'The demo is over (day 6)': 'A demo terminou (dia 6)',
    'there are only two more days remaining!': 'restam apenas mais dois dias!',
    'The final day has dawned, and the demo is': 'O último dia amanheceu, e a demo',
    'about to expire!': 'está quase a expirar!',
    'Buy the full version of Minecraft to continue': 'Compra a versão completa do Minecraft para',
    'playing this world!': 'continuares a jogar neste mundo!',
    'Purchase now!': 'Comprar agora!',
    'Continue playing!': 'Continuar a jogar!',
    'Move by pressing W, A, S, D': 'Move-te com as teclas W, A, S, D',
    'Look around using the mouse': 'Olha em redor usando o rato',
    'Open the inventory by pressing E': 'Abre o inventário premindo E',
    'Press F1 to toggle the GUI': 'Premi F1 para alternar a interface',
    'Press F2 to take a screenshot': 'Premi F2 para uma captura de ecrã',
    'To be able to mine rock or minerals, you need': 'Para poderes minerar pedra ou minerais, precisas',
    'to craft a pickaxe. To do that, you need to': 'de criar uma picareta. Para isso, precisas de',
    'craft a workbench.': 'criar uma bancada de trabalho.',
    'To craft something, try to "draw" the item': 'Para criar algo, tenta "desenhar" o item',
    'in the crafting area in your inventory or on': 'na área de criação do teu inventário ou',
    'a workbench using the correct resources.': 'de uma bancada com os recursos certos.',
    '(A workbench is four blocks of wood)': '(Uma bancada é quatro blocos de madeira)',
    'p.s. Right click': 'p.s. Clique com o botão direito',
    'to open!': 'para abrir!',
    'Have some stuff!': 'Pega em umas coisas!',
    'Have some stuff': 'Pega em umas coisas!',
    'p.s. Right clic': 'p.s. Clique com o botão direito',
    'Large chest': 'Baú grande',
    'In the full version of the game, you can:': 'Na versão completa do jogo, podes:',
    '* Play for more than five days': '* Jogar durante mais de cinco dias',
    '* Play multiplayer with your friends': '* Jogar multijogador com os teus amigos',
    '* Create your own custom player texture': '* Criar a tua própria textura de jogador',
    '* Have multiple saves, and each new world': '* Ter vários mundos guardados, e cada mundo novo',
    '  is randomly generated and unique.': '  é gerado aleatoriamente e é único.',
    'So hurry up and build the best base you can,': 'Então despacha-te e constrói a melhor base que puderes,',
    'This demo will last for five in-game days, or': 'Esta demo durará cinco dias de jogo, ou',
    'about 1 hour and 40 minutes of real time.': 'cerca de 1 hora e 40 minutos de tempo real.',
    'When the time has run out, you will still be able': 'Quando o tempo acabar, ainda poderás',
    'to keep playing this world, keeping everything': 'continuar a jogar neste mundo, mantendo tudo',
    "you've built and all your items.": 'o que construíste e todos os teus itens.',
    'When you purchase the game, you will be able': 'Quando comprares o jogo, poderás',
    'to walk around and look at the world, but you': 'andar pelo mundo e observá-lo, mas não',
    "won't be able to interact with the world.": 'poderás interagir com ele.',
    'You can restart the demo at any time from the': 'Podes reiniciar a demo a qualquer momento',
    'main menu, but you can only have one world': 'no menu principal, mas só pode haver um mundo',
    'active at a time, so doing so will reset your': 'ativo de cada vez, por isso os teus progressos',
    'progress.': 'serão apagados.',
    "Here's what other players have made:": 'Eis o que outros jogadores criaram:',
    'Read about Minecraft on PCGamer.com:': 'Lê sobre o Minecraft em PCGamer.com:',
    'For further hints and spoilers:': 'Para mais dicas e spoilers:',
    'Time remaining:': 'Tempo restante:',
}

B14 = {
    'Steve Co. Supply Crate': 'Caixa de Suprimentos da Steve Co.',
    'You need a Steve Co. Supply Crate Key to': 'Para abrir isto, precisas de uma chave da',
    'open this. You can pick one up at the': 'Caixa de Suprimentos da Steve Co. Podes',
    'Minecraft store.': 'comprá-la na loja da Minecraft.',
    'Not now': 'Agora não',
    'Go to store': 'Ir à loja',
}

GAPZ2 = {
    'is some invite-only testing going on.': 'mas há testes só para convidados a decorrer.',
    'is some very buggy early testing going on.': 'mas há testes iniciais com muitos erros a decorrer.',
    "If you've received an invite code, enter the code below:":
        'Se recebeste um código de convite, introduz o código abaixo:',
    'Limit Framerate': 'Limitar FPS',
    'Public (and buggy) testing is coming in a few weeks or so.':
        'Os testes públicos (e cheios de erros) chegam dentro de umas semanas.',
    'The server is almost never running, but if you want to':
        'O servidor quase nunca está ativo, mas se quiseres',
    'try to connect, enter "%1$s" below:':
        'tentar ligar-te, introduz "%1$s" abaixo:',
}

# HBZ2 = Z2 字面 49 + 阶段串 14 + 复合钮 4×14 = 119 枚
HBZ2 = {}
for _lbl in LABEL:
    for _val in VALUE:
        HBZ2['%s: %s' % (_lbl, _val)] = '%s: %s' % (LABEL[_lbl], VALUE[_val])
HBZ2.update(STAGE)
HBZ2.update(Z2)
