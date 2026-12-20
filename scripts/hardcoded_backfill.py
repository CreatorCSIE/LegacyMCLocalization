# -*- coding: utf-8 -*-
"""
硬编码轨多语补齐器（案卷㉗，Phase 2 v0.2.0 主腿）：zh 典 114 行 `hardcoded:` curated
行的七语（fr/de/es/pt/ru/ja/ko）回填。

双腿：
  值桥腿=注记含 lang 键且**键在 zh 梯面值==zh 目标值（精确校验锚）**→ 各语按 §4 梯
        取该键第一个非空级值入行（curated:hardcoded-backfill）。
  Z2 腿 =校验不过/无键/弹窗族重拆行 → Z2_TABLE 人工自译（curated:hardcoded-z2），
        首跑产 out/tmp/hc-z2.md 待译清单，译毕填表复跑（幂等）。

幂等门：七 tsv 中 src_keys 含 MARKS 的行先剥后写。
UNTRANSLATED（值==en）不入行，记账。

用法（stdlib-only）：python scripts/hardcoded_backfill.py
"""
import io
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import z1_derive_multi as zdm

REPO = zdm.REPO
LANGS = zdm.LANGS5  # 七语
MARKS = ('curated:hardcoded-backfill', 'curated:hardcoded-z2', 'curated:era-backfill',
         'curated:demo-z2', 'curated:gapface-vb', 'curated:gapface-ph', 'curated:gapface-z2',
         'curated:b14-static', 'curated:skinface')

KEY_RE = re.compile(r'[a-z][A-Za-z0-9]*(?:\.[a-zA-Z][A-Za-z0-9]*)+')

# Z2 自译表（案卷㉗，2026-12-10 填表）：
#  - OOM/存档冲突族=26.4 官方 message 逐段取句+beta 预分行连读拆行（浏览器段官方已删=自译）；
#  - era 专有名（Indev/Classic 菜单、阶段串、双点形）=自译，分隔符/点式照 zh 惯例保形。
Z2_TABLE = {
 'The default look of Minecraft': {
  'fr_FR': "Le rendu par défaut de Minecraft", 'de_DE': "Die Standardoptik von Minecraft",
  'es_ES': "El aspecto predeterminado de Minecraft", 'pt_BR': "A aparência padrão do Minecraft",
  'ru_RU': "Стандартный вид Minecraft", 'ja_JP': "Minecraft の標準テクスチャ",
  'ko_KR': "Minecraft의 기본 텍스처"},
 'Saving chunks': {
  'fr_FR': "Sauvegarde des chunks", 'de_DE': "Chunks werden gespeichert",
  'es_ES': "Guardando chunks", 'pt_BR': "Salvando chunks", 'ru_RU': "Сохранение чанков",
  'ja_JP': "チャンクを保存中", 'ko_KR': "청크 저장 중"},
 'Loading chunks': {
  'fr_FR': "Chargement des chunks", 'de_DE': "Chunks werden geladen",
  'es_ES': "Cargando chunks", 'pt_BR': "Carregando chunks", 'ru_RU': "Загрузка чанков",
  'ja_JP': "チャンクを読み込み中", 'ko_KR': "청크 불러오는 중"},
 'Game menu': {
  'fr_FR': "Menu du jeu", 'de_DE': "Spielmenü", 'es_ES': "Menú del juego",
  'pt_BR': "Menu do jogo", 'ru_RU': "Игровое меню", 'ja_JP': "ゲームメニュー",
  'ko_KR': "게임 메뉴"},
 'Saving level..': {
  'fr_FR': "Sauvegarde du monde..", 'de_DE': "Welt wird gespeichert..",
  'es_ES': "Guardando mundo..", 'pt_BR': "Salvando mundo..", 'ru_RU': "Сохранение мира..",
  'ja_JP': "ワールドを保存中..", 'ko_KR': "세계 저장 중.."},
 'Now playing': {
  'fr_FR': "Lecture en cours", 'de_DE': "Jetzt spielt", 'es_ES': "Reproduciendo",
  'pt_BR': "Tocando", 'ru_RU': "Сейчас играет", 'ja_JP': "再生中", 'ko_KR': "재생 중"},
 'Minecraft has run out of memory.': {
  'fr_FR': "La mémoire de Minecraft est insuffisante.",
  'de_DE': "Minecraft hat keinen freien Arbeitsspeicher mehr.",
  'es_ES': "Minecraft se ha quedado sin memoria.",
  'pt_BR': "O Minecraft está sem espaço de memória.",
  'ru_RU': "Недостаточно памяти для Minecraft.",
  'ja_JP': "Minecraftのメモリが不足しました。",
  'ko_KR': "Minecraft 메모리를 모두 사용했습니다."},
 'This could be caused by a bug in the game or by the': {
  'fr_FR': "Cela peut être dû à un bug dans le jeu ou au fait",
  'de_DE': "Dies könnte an einem Fehler im Spiel liegen oder",
  'es_ES': "Esto podría deberse a un error en el juego o a que",
  'pt_BR': "Isso pode ser causado por um erro no jogo ou por",
  'ru_RU': "Возможно, произошла ошибка в игре, либо для",
  'ja_JP': "ゲームのバグか、Java仮想マシンへのメモリ",
  'ko_KR': "게임 버그이거나 Java 가상 머신에 메모리가"},
 'Java Virtual Machine not being allocated enough': {
  'fr_FR': "que la machine virtuelle Java ne dispose pas de",
  'de_DE': "daran, dass der Java Virtual Machine zu wenig",
  'es_ES': "la máquina virtual de Java no tiene suficiente",
  'pt_BR': "não haver espaço suficiente alocado para a Java",
  'ru_RU': "виртуальной машины Java было выделено",
  'ja_JP': "不足が原因と考えられます。ブラウザで",
  'ko_KR': "충분히 할당되지 않았기 때문일 수"},
 'memory. If you are playing in a web browser, try': {
  'fr_FR': "suffisamment de mémoire. Si vous jouez dans un",
  'de_DE': "Arbeitsspeicher zugewiesen wurde. Falls du im",
  'es_ES': "memoria asignada. Si juegas en un navegador,",
  'pt_BR': "Virtual Machine. Se você joga em um navegador,",
  'ru_RU': "недостаточно памяти. Если вы играете в браузере,",
  'ja_JP': "遊ぶ場合は、ダウンロードして",
  'ko_KR': "있습니다. 브라우저에서 플레이한다면"},
 'downloading the game and playing it offline.': {
  'fr_FR': "navigateur, téléchargez le jeu et jouez hors ligne.",
  'de_DE': "Browser spielst, lade das Spiel herunter und spiele offline.",
  'es_ES': "descarga el juego y juega sin conexión.",
  'pt_BR': "baixe o jogo e jogue offline.",
  'ru_RU': "скачайте игру и играйте офлайн.",
  'ja_JP': "オフラインで遊んでください。",
  'ko_KR': "게임을 다운로드해 오프라인으로 하세요."},
 'Please restart the game.': {
  'fr_FR': "Veuillez redémarrer le jeu.", 'de_DE': "Bitte starte das Spiel neu.",
  'es_ES': "Reinicia el juego.", 'pt_BR': "Reinicie o jogo.",
  'ru_RU': "Перезапустите игру.", 'ja_JP': "ゲームを再起動してください。",
  'ko_KR': "게임을 다시 시작해 주세요."},
 'Level save conflict': {
  'fr_FR': "Conflit de sauvegarde du monde", 'de_DE': "Speicherkonflikt der Welt",
  'es_ES': "Conflicto de guardado del mundo", 'pt_BR': "Conflito de salvamento do mundo",
  'ru_RU': "Конфликт сохранения мира", 'ja_JP': "ワールド保存の競合",
  'ko_KR': "세계 저장 충돌"},
 'Minecraft detected a conflict in the level save data.': {
  'fr_FR': "Minecraft a détecté un conflit dans les données de sauvegarde.",
  'de_DE': "Minecraft hat einen Konflikt in den Speicherdaten erkannt.",
  'es_ES': "Minecraft detectó un conflicto en los datos de guardado.",
  'pt_BR': "O Minecraft detectou um conflito nos dados de salvamento.",
  'ru_RU': "Minecraft обнаружил конфликт в данных сохранения.",
  'ja_JP': "Minecraftはワールド保存データの競合を検出しました。",
  'ko_KR': "Minecraft가 세계 저장 데이터 충돌을 감지했습니다."},
 'This could be caused by two copies of the game': {
  'fr_FR': "Cela peut être dû à deux copies du jeu",
  'de_DE': "Dies könnte daran liegen, dass zwei Kopien",
  'es_ES': "Esto podría deberse a dos copias del juego",
  'pt_BR': "Isso pode ter sido causado por duas cópias",
  'ru_RU': "Возможно, две копии игры одновременно",
  'ja_JP': "同じワールドに2つのゲームが",
  'ko_KR': "두 개의 게임이 같은 세계에"},
 'accessing the same level.': {
  'fr_FR': "accédant au même monde.", 'de_DE': "des Spiels auf dieselbe Welt zugreifen.",
  'es_ES': "accediendo al mismo mundo.", 'pt_BR': "do jogo acessando o mesmo mundo.",
  'ru_RU': "обращались к одному миру.", 'ja_JP': "同時にアクセスしたためかもしれません。",
  'ko_KR': "동시에 접근해서일 수 있습니다."},
 'To prevent level corruption, the current game has quit.': {
  'fr_FR': "Pour éviter la corruption du monde, la partie en cours s'est fermée.",
  'de_DE': "Um eine Beschädigung der Welt zu verhindern, wurde das aktuelle Spiel beendet.",
  'es_ES': "Para evitar la corrupción de tu mundo, la partida actual se ha cerrado.",
  'pt_BR': "Para evitar a corrupção do mundo, o jogo atual foi fechado.",
  'ru_RU': "Чтобы предотвратить повреждение мира, текущая игра была завершена.",
  'ja_JP': "ワールドの破損を防ぐため、プレイ中のゲームを終了しました。",
  'ko_KR': "세계 손상을 방지하기 위해 진행 중이던 게임을 중단했습니다."},
 'Purchase the game to be able': {
  'fr_FR': "Achetez le jeu pour pouvoir", 'de_DE': "Kaufe das Spiel, um deine",
  'es_ES': "Compra el juego para poder", 'pt_BR': "Compre o jogo para poder",
  'ru_RU': "Купите игру, чтобы", 'ja_JP': "ゲームを購入すると", 'ko_KR': "게임을 구매하면"},
 'to save your levels online.': {
  'fr_FR': "sauvegarder vos mondes en ligne.",
  'de_DE': "Welten online speichern zu können.",
  'es_ES': "guardar tus mundos en línea.", 'pt_BR': "salvar seus mundos online.",
  'ru_RU': "сохранять миры онлайн.",
  'ja_JP': "ワールドをオンラインで保存できます。",
  'ko_KR': "세계를 온라인으로 저장할 수 있습니다."},
 'Purchase at minecraft.net': {
  'fr_FR': "Acheter sur minecraft.net", 'de_DE': "Auf minecraft.net kaufen",
  'es_ES': "Comprar en minecraft.net", 'pt_BR': "Comprar no minecraft.net",
  'ru_RU': "Купить на minecraft.net", 'ja_JP': "minecraft.net で購入",
  'ko_KR': "minecraft.net에서 구매"},
 '(Or logged in from another location)': {
  'fr_FR': "(ou connecté depuis un autre emplacement)",
  'de_DE': "(oder von einem anderen Ort angemeldet)",
  'es_ES': "(o conectado desde otra ubicación)",
  'pt_BR': "(ou conectado de outro local)",
  'ru_RU': "(или вход с другого местоположения)",
  'ja_JP': "（他の場所からログイン済み）", 'ko_KR': "(다른 위치에서 로그인됨)"},
 'Bad message': {
  'fr_FR': "Message invalide", 'de_DE': "Ungültige Nachricht",
  'es_ES': "Mensaje no válido", 'pt_BR': "Mensagem inválida",
  'ru_RU': "Недопустимое сообщение", 'ja_JP': "不正なメッセージ", 'ko_KR': "잘못된 메시지"},
 'Enter level name:': {
  'fr_FR': "Entrez le nom du monde :", 'de_DE': "Weltnamen eingeben:",
  'es_ES': "Introduce el nombre del mundo:", 'pt_BR': "Digite o nome do mundo:",
  'ru_RU': "Введите название мира:", 'ja_JP': "ワールド名を入力:", 'ko_KR': "세계 이름 입력:"},
 'Generate new level...': {
  'fr_FR': "Générer un nouveau monde...", 'de_DE': "Neue Welt erstellen...",
  'es_ES': "Generar nuevo mundo...", 'pt_BR': "Gerar novo mundo...",
  'ru_RU': "Создать новый мир...", 'ja_JP': "新しいワールドを生成...", 'ko_KR': "새 세계 생성..."},
 'Save level': {
  'fr_FR': "Sauvegarder le monde", 'de_DE': "Welt speichern", 'es_ES': "Guardar mundo",
  'pt_BR': "Salvar mundo", 'ru_RU': "Сохранить мир", 'ja_JP': "ワールドを保存",
  'ko_KR': "세계 저장"},
 'Save level..': {
  'fr_FR': "Sauvegarder le monde..", 'de_DE': "Welt speichern..", 'es_ES': "Guardar mundo..",
  'pt_BR': "Salvar mundo..", 'ru_RU': "Сохранить мир..", 'ja_JP': "ワールドを保存..",
  'ko_KR': "세계 저장.."},
 'Load level..': {
  'fr_FR': "Charger le monde..", 'de_DE': "Welt laden..", 'es_ES': "Cargar mundo..",
  'pt_BR': "Carregar mundo..", 'ru_RU': "Загрузить мир..", 'ja_JP': "ワールドを読み込み..",
  'ko_KR': "세계 불러오기.."},
 'Huge': {
  'fr_FR': "Énorme", 'de_DE': "Riesig", 'es_ES': "Enorme", 'pt_BR': "Enorme",
  'ru_RU': "Огромный", 'ja_JP': "広大", 'ko_KR': "매우 큼"},
 'Reading..': {
  'fr_FR': "Lecture..", 'de_DE': "Lesen..", 'es_ES': "Leyendo..", 'pt_BR': "Lendo..",
  'ru_RU': "Чтение..", 'ja_JP': "読み込み..", 'ko_KR': "읽기.."},
 'Writing..': {
  'fr_FR': "Écriture..", 'de_DE': "Schreiben..", 'es_ES': "Escribiendo..",
  'pt_BR': "Escrevendo..", 'ru_RU': "Запись..", 'ja_JP': "書き込み..", 'ko_KR': "쓰기.."},
 'Preparing entities..': {
  'fr_FR': "Préparation des entités..", 'de_DE': "Entitäten werden vorbereitet..",
  'es_ES': "Preparando entidades..", 'pt_BR': "Preparando entidades..",
  'ru_RU': "Подготовка сущностей..", 'ja_JP': "エンティティを準備中..",
  'ko_KR': "엔티티 준비 중.."},
 'Client error': {
  'fr_FR': "Erreur client", 'de_DE': "Clientfehler", 'es_ES': "Error de cliente",
  'pt_BR': "Erro do cliente", 'ru_RU': "Ошибка клиента", 'ja_JP': "クライアントエラー",
  'ko_KR': "클라이언트 오류"},
 'The game broke!': {
  'fr_FR': "Le jeu est cassé !", 'de_DE': "Das Spiel ist kaputt!",
  'es_ES': "¡El juego se rompió!", 'pt_BR': "O jogo quebrou!",
  'ru_RU': "Игра сломалась!", 'ja_JP': "ゲームが壊れた！", 'ko_KR': "게임이 망가졌습니다!"},
 'Singleplayer!': {
  'fr_FR': "Partie solo !", 'de_DE': "Einzelspieler!", 'es_ES': "¡Un jugador!",
  'pt_BR': "Um jogador!", 'ru_RU': "Одиночная игра!", 'ja_JP': "シングルプレイヤー！",
  'ko_KR': "싱글플레이어!"},
 'Load file...': {
  'fr_FR': "Charger le fichier...", 'de_DE': "Datei laden...",
  'es_ES': "Cargar archivo...", 'pt_BR': "Carregar arquivo...",
  'ru_RU': "Загрузить файл...", 'ja_JP': "ファイルを読み込み...", 'ko_KR': "파일 불러오기..."},
 'Save file...': {
  'fr_FR': "Enregistrer le fichier...", 'de_DE': "Datei speichern...",
  'es_ES': "Guardar archivo...", 'pt_BR': "Salvar arquivo...",
  'ru_RU': "Сохранить файл...", 'ja_JP': "ファイルを保存...", 'ko_KR': "파일 저장..."},
 'Select block': {
  'fr_FR': "Sélectionner un bloc", 'de_DE': "Block auswählen",
  'es_ES': "Seleccionar bloque", 'pt_BR': "Selecionar bloco", 'ru_RU': "Выбрать блок",
  'ja_JP': "ブロックを選択", 'ko_KR': "블록 선택"},
 '- empty -': {
  'fr_FR': "- vide -", 'de_DE': "- leer -", 'es_ES': "- vacío -", 'pt_BR': "- vazio -",
  'ru_RU': "- пусто -", 'ja_JP': "- 空 -", 'ko_KR': "- 비어 있음 -"},
 'Getting level list..': {
  'fr_FR': "Récupération des mondes..", 'de_DE': "Weltliste wird geladen..",
  'es_ES': "Obteniendo lista de mundos..", 'pt_BR': "Obtendo lista de mundos..",
  'ru_RU': "Получение списка миров..", 'ja_JP': "ワールド一覧を取得中..",
  'ko_KR': "세계 목록 가져오는 중.."},
 'Selecting file..': {
  'fr_FR': "Sélection du fichier..", 'de_DE': "Datei wird ausgewählt..",
  'es_ES': "Seleccionando archivo..", 'pt_BR': "Selecionando arquivo..",
  'ru_RU': "Выбор файла..", 'ja_JP': "ファイルを選択中..", 'ko_KR': "파일 선택 중.."},
 'Failed to load levels': {
  'fr_FR': "Échec du chargement des mondes",
  'de_DE': "Welten konnten nicht geladen werden",
  'es_ES': "No se pudieron cargar los mundos", 'pt_BR': "Falha ao carregar os mundos",
  'ru_RU': "Не удалось загрузить миры", 'ja_JP': "ワールドの読み込みに失敗",
  'ko_KR': "세계 불러오기 실패"},
 'Change world...': {
  'fr_FR': "Changer de monde...", 'de_DE': "Welt wechseln...",
  'es_ES': "Cambiar mundo...", 'pt_BR': "Mudar mundo...", 'ru_RU': "Сменить мир...",
  'ja_JP': "ワールドを変更...", 'ko_KR': "세계 변경..."},
 'Play tutorial level': {
  'fr_FR': "Jouer le didacticiel", 'de_DE': "Tutorial-Welt spielen",
  'es_ES': "Jugar tutorial", 'pt_BR': "Jogar tutorial", 'ru_RU': "Играть обучающий мир",
  'ja_JP': "チュートリアルをプレイ", 'ko_KR': "튜토리얼 플레이"},
 'Save': {
  'fr_FR': "Enregistrer", 'de_DE': "Speichern", 'es_ES': "Guardar",
  'pt_BR': "Salvar", 'ru_RU': "Сохранить", 'ja_JP': "保存", 'ko_KR': "저장"},
 'Limit framerate': {
  'fr_FR': "Limiter la fréquence d'images", 'de_DE': "Bildrate begrenzen",
  'es_ES': "Limitar FPS", 'pt_BR': "Limitar FPS", 'ru_RU': "Ограничить FPS",
  'ja_JP': "フレームレート制限", 'ko_KR': "프레임 속도 제한"},
 'Save location:': {
  'fr_FR': "Emplacement de sauvegarde :", 'de_DE': "Speicherort:",
  'es_ES': "Ubicación de guardado:", 'pt_BR': "Local de salvamento:",
  'ru_RU': "Место сохранения:", 'ja_JP': "保存先:", 'ko_KR': "저장 위치:"},
 'Load location:': {
  'fr_FR': "Emplacement de chargement :", 'de_DE': "Ladeort:",
  'es_ES': "Ubicación de carga:", 'pt_BR': "Local de carregamento:",
  'ru_RU': "Место загрузки:", 'ja_JP': "読み込み先:", 'ko_KR': "불러오기 위치:"},
}
# Indev 复合钮行=标签+值组合（": " 分隔符照 zh 先例保形）
_HC_LABEL = {'Size': ('Taille', 'Größe', 'Tamaño', 'Tamanho', 'Размер', 'サイズ', '크기'),
             'Theme': ('Thème', 'Thema', 'Tema', 'Tema', 'Тема', 'テーマ', '주제'),
             'Shape': ('Forme', 'Form', 'Forma', 'Forma', 'Форма', '形状', '모양'),
             'Type': ('Type', 'Typ', 'Tipo', 'Tipo', 'Тип', 'タイプ', '유형')}
_HC_VALUE = {
 'Normal': ('Normal', 'Normal', 'Normal', 'Normal', 'Нормальный', '普通', '보통'),
 'Small': ('Petit', 'Klein', 'Pequeño', 'Pequeno', 'Маленький', '小', '작음'),
 'Huge': ('Énorme', 'Riesig', 'Enorme', 'Enorme', 'Огромный', '広大', '매우 큼'),
 'Hell': ('Enfer', 'Hölle', 'Infierno', 'Inferno', 'Ад', '地獄', '지옥'),
 'Paradise': ('Paradis', 'Paradies', 'Paraíso', 'Paraíso', 'Рай', '楽園', '낙원'),
 'Woods': ('Forêt', 'Wald', 'Bosque', 'Floresta', 'Лес', '森', '숲'),
 'Square': ('Carré', 'Quadrat', 'Cuadrado', 'Quadrado', 'Квадрат', '方形', '정사각형'),
 'Long': ('Long', 'Lang', 'Largo', 'Longo', 'Длинный', '長方形', '긴 형태'),
 'Deep': ('Profond', 'Tief', 'Profundo', 'Profundo', 'Глубокий', '深い', '깊음'),
 'Island': ('Île', 'Insel', 'Isla', 'Ilha', 'Остров', '島', '섬'),
 'Original': ('Original', 'Original', 'Original', 'Original', 'Оригинал', 'オリジナル', '원본'),
 'Inland': ('Intérieur', 'Binnenland', 'Interior', 'Interior', 'Внутри материка', '内陸', '내륙'),
 'Floating': ('Flottant', 'Schwebend', 'Flotante', 'Flutuante', 'Плавучий', '浮遊', '부유'),
 'Flat': ('Plat', 'Flach', 'Plano', 'Plano', 'Ровный', '平坦', '평평함')}
for _lbl, _lv in _HC_LABEL.items():
    for _val, _vv in _HC_VALUE.items():
        Z2_TABLE.setdefault('%s: %s' % (_lbl, _val), {})
        for _i, _lang in enumerate(LANGS):
            if _i >= len(_lv):
                break  # 三批十面不在旧元组内=Phase C 附表扩列（缺面走 pending 记账）
            if _lang == 'th_TH':
                continue  # 泰语走 _TH_* 附表（8 语扩表不改旧元组）
            Z2_TABLE['%s: %s' % (_lbl, _val)][_lang] = '%s: %s' % (_lv[_i], _vv[_i])
# Indev 生成阶段串（era 双点形照 Save level.. 惯例）
_HC_STAGE = {
 'Soiling..': ('Étalage de la terre..', 'Erde auftragen..', 'Aportando tierra..', 'Aplicando terra..', 'Нанесение почвы..', '土盛り..', '흙 깔기..'),
 'Lighting..': ('Éclairage..', 'Beleuchtung..', 'Iluminando..', 'Iluminando..', 'Освещение..', '光照て..', '빛 주기..'),
 'Carving..': ('Creusement..', 'Aushöhlung..', 'Excavando..', 'Esculpindo..', 'Прорезание..', '彫刻..', '파기..'),
 'Raising..': ('Surélévation..', 'Anhebung..', 'Elevando..', 'Elevando..', 'Поднятие..', '隆起..', '융기..'),
 'Eroding..': ('Érosion..', 'Erosion..', 'Erosionando..', 'Erodando..', 'Эрозия..', '侵食..', '침식..'),
 'Growing..': ('Croissance..', 'Wachstum..', 'Crecimiento..', 'Crescimento..', 'Рост..', '成長..', '생장..'),
 'Planting..': ('Plantation..', 'Bepflanzung..', 'Plantación..', 'Plantio..', 'Посадка..', '植生..', '식재..'),
 'Watering..': ('Arrosage..', 'Bewässerung..', 'Regado..', 'Rega..', 'Полив..', '水やり..', '관수..'),
 'Melting..': ('Fonte..', 'Schmelzen..', 'Derretimiento..', 'Derretimento..', 'Плавление..', '融解..', '융해..'),
 'Spawning..': ('Apparition des créatures..', 'Erschaffen..', 'Aparecimiento..', 'Geração de criaturas..', 'Появление существ..', 'スポーン..', '생성..'),
 'Building..': ('Construction..', 'Bauen..', 'Construcción..', 'Construção..', 'Строительство..', '建築..', '건설..'),
 'Assembling..': ('Assemblage..', 'Zusammenbau..', 'Ensamblado..', 'Montagem..', 'Сборка..', '組立..', '조립..'),
 'Post-processing..': ('Post-traitement..', 'Nachbearbeitung..', 'Posprocesado..', 'Pós-processamento..', 'Постобработка..', '後処理..', '후처리..'),
 'Calculating light..': ('Calcul de la lumière..', 'Lichtberechnung..', 'Calculando luz..', 'Calculando luz..', 'Расчёт освещения..', '光計算..', '빛 계산..')}
for _k, _vs in _HC_STAGE.items():
    Z2_TABLE[_k] = {l: _vs[i] for i, l in enumerate(LANGS) if l != 'th_TH' and i < len(_vs)}
# 泰语扩表（8 语批入表，案卷㉘续账）：复合钮标签/值+阶段串+Z2 全列
_TH_LABEL = {'Size': 'ขนาด', 'Theme': 'ธีม', 'Shape': 'รูปทรง', 'Type': 'ประเภท'}
_TH_VALUE = {'Normal': 'ปกติ', 'Small': 'เล็ก', 'Huge': 'มหึมา', 'Hell': 'นรก',
             'Paradise': 'สวรรค์', 'Woods': 'ป่า', 'Square': 'จัตุรัส', 'Long': 'ยาว',
             'Deep': 'ลึก', 'Island': 'เกาะ', 'Original': 'ดั้งเดิม',
             'Inland': 'ในแผ่นดิน', 'Floating': 'ลอย', 'Flat': 'แบน'}
for _lbl in _TH_LABEL:
    for _val in _TH_VALUE:
        Z2_TABLE['%s: %s' % (_lbl, _val)]['th_TH'] = '%s: %s' % (_TH_LABEL[_lbl], _TH_VALUE[_val])
_TH_STAGE = {'Soiling..': 'กำลังกลบหน้าดิน..', 'Lighting..': 'กำลังให้แสง..',
             'Carving..': 'กำลังขุด..', 'Raising..': 'กำลังยกพื้นที่..',
             'Eroding..': 'กำลังกัดเซาะ..', 'Growing..': 'กำลังเติบโต..',
             'Planting..': 'กำลังปลูก..', 'Watering..': 'กำลังรดน้ำ..',
             'Melting..': 'กำลังละลาย..', 'Spawning..': 'กำลังเกิดสิ่งมีชีวิต..',
             'Building..': 'กำลังก่อสร้าง..', 'Assembling..': 'กำลังประกอบ..',
             'Post-processing..': 'กำลังประมวลผลต่อ..', 'Calculating light..': 'กำลังคำนวณแสง..'}
for _k, _v in _TH_STAGE.items():
    Z2_TABLE[_k]['th_TH'] = _v
# Indev F7 等轴截图链两串（v0.2.4，0223 源 EntityRenderer L206/L215；
# zh 权威=等轴截图系用户裁定，方法面 grabLargeScreenshot/mc_map 全图等轴渲染）
Z2_TABLE['Grabbing large screenshot'] = {
    'fr_FR': 'Capture isométrique en cours',
    'de_DE': 'Iso-Screenshot wird erstellt',
    'es_ES': 'Capturando vista isométrica',
    'pt_BR': 'Capturando visão isométrica',
    'ru_RU': 'Создаётся изометрический снимок',
    'ja_JP': 'アイソメスクリーンショットを撮影中',
    'ko_KR': '아이소메트릭 스크린샷 촬영 중',
    'th_TH': 'กำลังจับภาพไอโซเมตริก'}
Z2_TABLE['Rendering'] = {
    'fr_FR': 'Rendu', 'de_DE': 'Rendern', 'es_ES': 'Renderizando',
    'pt_BR': 'Renderizando', 'ru_RU': 'Рендеринг', 'ja_JP': 'レンダリング',
    'ko_KR': '렌더링', 'th_TH': 'กำลังเรนเดอร์'}
_TH_Z2 = {
 'The default look of Minecraft': 'รูปลักษณ์เริ่มต้นของ Minecraft',
 'Saving chunks': 'กำลังบันทึกชังก์', 'Loading chunks': 'กำลังโหลดชังก์',
 'Game menu': 'เมนูเกม', 'Saving level..': 'กำลังบันทึกโลก..', 'Now playing': 'กำลังเล่น',
 'Minecraft has run out of memory.': 'Minecraft ใช้หน่วยความจำหมดแล้ว',
 'This could be caused by a bug in the game or by the':
     'อาจเกิดจากบั๊กในเกม หรือ Java Virtual Machine',
 'Java Virtual Machine not being allocated enough': 'ไม่ได้รับการจัดสรรหน่วยความจำ',
 'memory. If you are playing in a web browser, try': 'เพียงพอ หากคุณเล่นในเบราว์เซอร์ ลอง',
 'downloading the game and playing it offline.': 'ดาวน์โหลดเกมแล้วเล่นออฟไลน์',
 'Please restart the game.': 'โปรดเริ่มเกมใหม่',
 'Level save conflict': 'ความขัดแย้งของการบันทึกโลก',
 'Minecraft detected a conflict in the level save data.':
     'Minecraft ตรวจพบความขัดแย้งในข้อมูลบันทึกของโลก',
 'This could be caused by two copies of the game': 'อาจเกิดจากเกมสองสำเนาเข้าถึง',
 'accessing the same level.': 'โลกเดียวกันพร้อมกัน',
 'To prevent level corruption, the current game has quit.':
     'เพื่อป้องกันข้อมูลโลกเสียหาย เกมปัจจุบันจะถูกปิด',
 'Purchase the game to be able': 'ซื้อเกมเพื่อสามารถ',
 'to save your levels online.': 'บันทึกโลกของคุณออนไลน์ได้',
 'Purchase at minecraft.net': 'ซื้อที่ minecraft.net',
 '(Or logged in from another location)': '(หรือเข้าสู่ระบบจากที่อื่น)',
 'Bad message': 'ข้อความไม่ถูกต้อง',
 'Enter level name:': 'ใส่ชื่อโลก:',
 'Generate new level...': 'สร้างโลกใหม่...',
 'Save level': 'บันทึกโลก', 'Save level..': 'บันทึกโลก..', 'Load level..': 'โหลดโลก..',
 'Huge': 'มหึมา', 'Reading..': 'กำลังอ่าน..', 'Writing..': 'กำลังเขียน..',
 'Preparing entities..': 'กำลังเตรียมสิ่งมีชีวิต..',
 'Client error': 'ข้อผิดพลาดฝั่งไคลเอนต์', 'The game broke!': 'เกมพังแล้ว!',
 'Singleplayer!': 'ผู้เล่นคนเดียว!',
 'Load file...': 'โหลดไฟล์...', 'Save file...': 'บันทึกไฟล์...',
 'Select block': 'เลือกบล็อก', '- empty -': '- ว่าง -',
 'Getting level list..': 'กำลังดึงรายการโลก..', 'Selecting file..': 'กำลังเลือกไฟล์..',
 'Failed to load levels': 'โหลดโลกไม่สำเร็จ', 'Change world...': 'เปลี่ยนโลก...',
 'Play tutorial level': 'เล่นโลกสอน', 'Save': 'บันทึก',
 'Limit framerate': 'จำกัดอัตราเฟรม',
 'Save location:': 'ตำแหน่งบันทึก:', 'Load location:': 'ตำแหน่งโหลด:',
}
for _k, _v in _TH_Z2.items():
    Z2_TABLE.setdefault(_k, {})['th_TH'] = _v

# era-drift 钮题回填（zh 典同缺，8 面同补；全梯无 "Gasp!" 值=纯自译）
ERA_TABLE = {
    'Gasp!': {
        'zh_CN': '喘口气！', 'fr_FR': 'Ouah !', 'de_DE': 'Keuchen!', 'es_ES': '¡Vaya!',
        'pt_BR': 'Uau!', 'ru_RU': 'Ох!', 'ja_JP': 'ハッ！', 'ko_KR': '헉!',
        'th_TH': 'อุ๊ย!'},
}

# PCG demo 缺键批（案卷㉙，2026-12-11 填表）：b1.3-pcgamer_demo 全硬编码零 lang 键
# =纯 Z2 自译轨（demo 局 misslog 全钓 6062：Time remaining 变体 6000=SEG 规则1
# 一行覆盖；基串 62=53 入表+9 DNT：URL×2/数字碎片 2/3/4/12/`/ PC Gamer` 标题水印/
# `Minecraft Demo (PC Gamer)` 左上角版本串=用户裁定 DNT-brand ⑲先例续账/
# `PC Gamer Demo!` 标题闪烁标语=splash 族 DNT 既有政策（missingno 案同制））。
# 拆行族连读制照㉗ OOM 先例（逐语按行宽重拆、上下行连读成句；`  is randomly…`
# 行首双空格=游戏缩进保形）。语义桥行注记见 DEMO_BRIDGE。
DEMO_BRIDGE = {
    'Time remaining:': 'demo.remainingTime',
    'Purchase now!': 'demo.help.buy',
    'Continue playing!': 'demo.help.later',
    'Move by pressing W, A, S, D': 'demo.help.movementShort',
    'Look around using the mouse': 'demo.help.movementMouse',
    'Open the inventory by pressing E': 'demo.help.inventory',
    'The demo is over (day 6)': 'demo.demoExpired',
}
DEMO_TABLE = {
 'Play demo world': {'zh_CN': '进入试玩世界', 'fr_FR': 'Jouer le monde de démo', 'de_DE': 'Demo-Welt spielen', 'es_ES': 'Jugar mundo de la demo', 'pt_BR': 'Jogar mundo da demonstração', 'ru_RU': 'Играть демо-мир', 'ja_JP': '体験版ワールドをプレイ', 'ko_KR': '체험판 세계 플레이', 'th_TH': 'เล่นโลกทดลอง'},
 'Reset demo world': {'zh_CN': '重置试玩世界', 'fr_FR': 'Réinitialiser le monde de démo', 'de_DE': 'Demo-Welt zurücksetzen', 'es_ES': 'Restablecer mundo de la demo', 'pt_BR': 'Redefinir mundo da demonstração', 'ru_RU': 'Сбросить демо-мир', 'ja_JP': '体験版ワールドをリセット', 'ko_KR': '체험판 세계 초기화', 'th_TH': 'รีเซ็ตโลกทดลอง'},
 'The first day dawns!': {'zh_CN': '第一天破晓！', 'fr_FR': 'Le premier jour se lève !', 'de_DE': 'Der erste Tag bricht an!', 'es_ES': '¡Amanece el primer día!', 'pt_BR': 'O primeiro dia amanhece!', 'ru_RU': 'Наступает первый день!', 'ja_JP': '1日目の朝を迎えた！', 'ko_KR': '첫째 날이 밝았습니다!', 'th_TH': 'รุ่งสางวันที่หนึ่งแล้ว!'},
 'The second day dawns!': {'zh_CN': '第二天破晓！', 'fr_FR': 'Le deuxième jour se lève !', 'de_DE': 'Der zweite Tag bricht an!', 'es_ES': '¡Amanece el segundo día!', 'pt_BR': 'O segundo dia amanhece!', 'ru_RU': 'Наступает второй день!', 'ja_JP': '2日目の朝を迎えた！', 'ko_KR': '둘째 날이 밝았습니다!', 'th_TH': 'รุ่งสางวันที่สองแล้ว!'},
 'The third day dawns!': {'zh_CN': '第三天破晓！', 'fr_FR': 'Le troisième jour se lève !', 'de_DE': 'Der dritte Tag bricht an!', 'es_ES': '¡Amanece el tercer día!', 'pt_BR': 'O terceiro dia amanhece!', 'ru_RU': 'Наступает третий день!', 'ja_JP': '3日目の朝を迎えた！', 'ko_KR': '셋째 날이 밝았습니다!', 'th_TH': 'รุ่งสางวันที่สามแล้ว!'},
 'The fourth day dawns!': {'zh_CN': '第四天破晓！', 'fr_FR': 'Le quatrième jour se lève !', 'de_DE': 'Der vierte Tag bricht an!', 'es_ES': '¡Amanece el cuarto día!', 'pt_BR': 'O quarto dia amanhece!', 'ru_RU': 'Наступает четвёртый день!', 'ja_JP': '4日目の朝を迎えた！', 'ko_KR': '넷째 날이 밝았습니다!', 'th_TH': 'รุ่งสางวันที่สี่แล้ว!'},
 'The fifth day dawns!': {'zh_CN': '第五天破晓！', 'fr_FR': 'Le cinquième jour se lève !', 'de_DE': 'Der fünfte Tag bricht an!', 'es_ES': '¡Amanece el quinto día!', 'pt_BR': 'O quinto dia amanhece!', 'ru_RU': 'Наступает пятый день!', 'ja_JP': '5日目の朝を迎えた！', 'ko_KR': '다섯째 날이 밝았습니다!', 'th_TH': 'รุ่งสางวันที่ห้าแล้ว!'},
 'The demo is over (day 6)': {'zh_CN': '试玩已结束（第6天）', 'fr_FR': 'Démo terminée (jour 6)', 'de_DE': 'Die Demo ist vorbei (Tag 6)', 'es_ES': 'Demo terminada (día 6)', 'pt_BR': 'Demonstração encerrada (dia 6)', 'ru_RU': 'Демо завершено (день 6)', 'ja_JP': '体験版は終了です（6日目）', 'ko_KR': '체험판이 끝났습니다 (6일째)', 'th_TH': 'หมดเวลาทดลองเล่นแล้ว (วันที่ 6)'},
 'there are only two more days remaining!': {'zh_CN': '只剩下两天了！', 'fr_FR': 'Il ne reste plus que deux jours !', 'de_DE': 'Es sind nur noch zwei Tage!', 'es_ES': '¡Solo quedan dos días!', 'pt_BR': 'Só restam mais dois dias!', 'ru_RU': 'Осталось всего два дня!', 'ja_JP': '残りわずか2日です！', 'ko_KR': '이제 이틀만 남았습니다!', 'th_TH': 'เหลือเวลาอีกแค่สองวัน!'},
 'The final day has dawned, and the demo is': {'zh_CN': '最后一天到来了，试玩即将', 'fr_FR': "Le dernier jour s'est levé, et la démo", 'de_DE': 'Der letzte Tag ist angebrochen, und die', 'es_ES': 'El último día ha amanecido, y la demo', 'pt_BR': 'O último dia amanheceu, e a demonstração', 'ru_RU': 'Наступил последний день, и демо', 'ja_JP': '最終日を迎え、体験版は', 'ko_KR': '마지막 날이 밝았습니다. 체험판이', 'th_TH': 'รุ่งขึ้นวันสุดท้าย และเวลาทดลองเล่น'},
 'about to expire!': {'zh_CN': '结束！', 'fr_FR': 'va bientôt expirer !', 'de_DE': 'Demo läuft gleich ab!', 'es_ES': 'está a punto de terminar!', 'pt_BR': 'está prestes a acabar!', 'ru_RU': 'скоро завершится!', 'ja_JP': 'もうすぐ終了します！', 'ko_KR': '곧 만료됩니다!', 'th_TH': 'กำลังจะหมดลง!'},
 'Buy the full version of Minecraft to continue': {'zh_CN': '购买 Minecraft 完整版，继续', 'fr_FR': 'Achetez la version complète de Minecraft', 'de_DE': 'Kaufe die Vollversion von Minecraft, um', 'es_ES': 'Compra la versión completa de Minecraft', 'pt_BR': 'Compre a versão completa do Minecraft para', 'ru_RU': 'Купите полную версию Minecraft,', 'ja_JP': 'Minecraftの製品版を購入して、このワールドで', 'ko_KR': 'Minecraft 정식 버전을 구매하면 이 세계를', 'th_TH': 'ซื้อ Minecraft ฉบับเต็มเพื่อเล่นโลกนี้'},
 'playing this world!': {'zh_CN': '游玩此世界！', 'fr_FR': 'pour continuer à jouer dans ce monde !', 'de_DE': 'diese Welt weiterspielen zu können!', 'es_ES': 'para seguir jugando en este mundo!', 'pt_BR': 'continuar jogando neste mundo!', 'ru_RU': 'чтобы продолжить игру в этом мире!', 'ja_JP': 'プレイを続けましょう！', 'ko_KR': '계속 플레이할 수 있습니다!', 'th_TH': 'ต่อได้เลย!'},
 'Purchase now!': {'zh_CN': '即刻购买！', 'fr_FR': 'Acheter maintenant !', 'de_DE': 'Jetzt kaufen!', 'es_ES': '¡Cómpralo ya!', 'pt_BR': 'Comprar!', 'ru_RU': 'Купить!', 'ja_JP': '今すぐ購入！', 'ko_KR': '지금 구매하기!', 'th_TH': 'ซื้อเลย!'},
 'Continue playing!': {'zh_CN': '继续游戏！', 'fr_FR': 'Continuer à jouer !', 'de_DE': 'Weiterspielen!', 'es_ES': '¡Seguir jugando!', 'pt_BR': 'Continuar jogando!', 'ru_RU': 'Играть!', 'ja_JP': 'プレイを続行！', 'ko_KR': '계속 플레이하기!', 'th_TH': 'เล่นต่อ!'},
 'Move by pressing W, A, S, D': {'zh_CN': '通过按下 W、A、S、D 来移动', 'fr_FR': 'Bougez en appuyant sur W, A, S et D', 'de_DE': 'Bewege dich mit W, A, S, D', 'es_ES': 'Muévete con W, A, S y D', 'pt_BR': 'Ande com W, A, S e D', 'ru_RU': 'Передвигайтесь, нажимая W, A, S, D', 'ja_JP': 'W、A、S、Dキーを押すと移動できます', 'ko_KR': 'W, A, S, D 키를 눌러 이동할 수 있습니다', 'th_TH': 'เคลื่อนที่โดยการกดปุ่ม W, A, S, D'},
 'Look around using the mouse': {'zh_CN': '使用鼠标来环顾四周', 'fr_FR': 'Regardez autour de vous grâce à la souris', 'de_DE': 'Sieh dich mithilfe der Maus um', 'es_ES': 'Usa el ratón para mirar a tu alrededor', 'pt_BR': 'Olhe ao redor usando o mouse', 'ru_RU': 'Осматривайтесь, используя мышь', 'ja_JP': 'マウスを使って見渡してください', 'ko_KR': '마우스를 써서 주위를 둘러봅니다', 'th_TH': 'มองไปรอบ ๆ โดยใช้เมาส์'},
 'Open the inventory by pressing E': {'zh_CN': '按下 E 键打开物品栏', 'fr_FR': 'Utilisez E pour ouvrir votre inventaire', 'de_DE': 'Mit E öffnest du dein Inventar', 'es_ES': 'Pulsa E para abrir el inventario', 'pt_BR': 'Pressione E para abrir o inventário', 'ru_RU': 'Используйте E для просмотра инвентаря', 'ja_JP': 'Eキーで所持品を確認できます', 'ko_KR': 'E 키를 눌러 보관함을 열 수 있습니다', 'th_TH': 'ใช้คีย์ E เพื่อเปิดช่องเก็บของของคุณ'},
 'Press F1 to toggle the GUI': {'zh_CN': '按 F1 切换界面显示', 'fr_FR': "Appuyez sur F1 pour afficher ou masquer l'interface", 'de_DE': 'Mit F1 blendest du die Oberfläche ein/aus', 'es_ES': 'Pulsa F1 para mostrar u ocultar la interfaz', 'pt_BR': 'Pressione F1 para mostrar ou ocultar a interface', 'ru_RU': 'Нажмите F1, чтобы показать или скрыть интерфейс', 'ja_JP': 'F1キーで画面表示を切り替えられます', 'ko_KR': 'F1 키를 눌러 GUI를 표시하거나 숨길 수 있습니다', 'th_TH': 'ใช้คีย์ F1 เพื่อแสดงหรือซ่อน GUI'},
 'Press F2 to take a screenshot': {'zh_CN': '按 F2 来截图留念', 'fr_FR': "Appuyez sur F2 pour prendre une capture d'écran", 'de_DE': 'Mit F2 machst du einen Screenshot', 'es_ES': 'Pulsa F2 para hacer una captura de pantalla', 'pt_BR': 'Pressione F2 para tirar uma captura de tela', 'ru_RU': 'Нажмите F2, чтобы сделать снимок экрана', 'ja_JP': 'F2キーでスクリーンショットを撮れます', 'ko_KR': 'F2 키를 눌러 스크린샷을 찍을 수 있습니다', 'th_TH': 'ใช้คีย์ F2 เพื่อจับภาพหน้าจอ'},
 'To be able to mine rock or minerals, you need': {'zh_CN': '要挖掘岩石或矿物，你需要合成', 'fr_FR': 'Pour pouvoir miner la pierre ou les minerais,', 'de_DE': 'Um Stein oder Erze abbauen zu können, brauchst', 'es_ES': 'Para poder picar piedra o minerales, necesitas', 'pt_BR': 'Para poder minerar pedra ou minérios, você', 'ru_RU': 'Чтобы добывать камень или руду, вам нужно', 'ja_JP': '岩や鉱石を掘るにはツルハシが必要ですが、', 'ko_KR': '돌이나 광물을 캐려면 곡괭이가 필요하고,', 'th_TH': 'จะขุดหินหรือแร่ได้ต้องมีขวานเหมือง แต่'},
 'to craft a pickaxe. To do that, you need to': {'zh_CN': '一把镐。而要合成镐，你需要', 'fr_FR': 'vous devez fabriquer une pioche. Pour cela,', 'de_DE': 'du eine Spitzhacke. Dafür musst du zuerst', 'es_ES': 'fabricar un pico. Para eso, necesitas', 'pt_BR': 'precisa criar uma picareta. Para isso,', 'ru_RU': 'создать кирку. Для этого нужно создать', 'ja_JP': 'ツルハシを作るには作業台が', 'ko_KR': '곡괭이를 만들려면 목공', 'th_TH': 'จะสร้างขวานเหมืองได้ต้องมี'},
 'craft a workbench.': {'zh_CN': '先合成一个工作台。', 'fr_FR': 'il faut fabriquer un établi.', 'de_DE': 'eine Werkbank herstellen.', 'es_ES': 'fabricar una mesa de trabajo.', 'pt_BR': 'você precisa criar uma bancada de trabalho.', 'ru_RU': 'верстак.', 'ja_JP': '必要です。', 'ko_KR': '작업대가 필요합니다.', 'th_TH': 'โต๊ะคราฟต์'},
 'To craft something, try to "draw" the item': {'zh_CN': '想合成物品，试着在物品栏或工作台的', 'fr_FR': "Pour fabriquer un objet, essayez de « dessiner »", 'de_DE': 'Um etwas herzustellen, „zeichne" den Gegenstand', 'es_ES': 'Para fabricar algo, intenta "dibujar" el objeto', 'pt_BR': 'Para criar algo, tente "desenhar" o item', 'ru_RU': 'Чтобы создать предмет, «нарисуйте» его', 'ja_JP': 'アイテムを作るには、所持品か作業台の', 'ko_KR': '물건을 만들려면 보관함이나 작업대의', 'th_TH': 'อยากสร้างของ ลอง "วาด" รูปของชิ้นนั้น'},
 'in the crafting area in your inventory or on': {'zh_CN': '合成区里，用正确的材料"画"出', 'fr_FR': "l'objet dans la zone de fabrication de votre", 'de_DE': 'im Herstellungsfeld deines Inventars oder', 'es_ES': 'en el área de fabricación de tu inventario o', 'pt_BR': 'na área de criação do seu inventário ou', 'ru_RU': 'в области создания в инвентаре или', 'ja_JP': 'クラフト欄に正しい素材で', 'ko_KR': '제작 칸에 올바른 자재로 물건을', 'th_TH': 'ในช่องสร้างในช่องเก็บของหรือโต๊ะคราฟต์'},
 'a workbench using the correct resources.': {'zh_CN': '该物品。', 'fr_FR': "inventaire ou d'un établi avec les bonnes ressources.", 'de_DE': 'einer Werkbank mit den richtigen Ressourcen.', 'es_ES': 'de una mesa de trabajo con los recursos correctos.', 'pt_BR': 'de uma bancada usando os recursos corretos.', 'ru_RU': 'на верстаке из нужных ресурсов.', 'ja_JP': 'アイテムを「描いて」みてください。', 'ko_KR': '"그려" 보세요.', 'th_TH': 'ด้วยทรัพยากรที่ถูกต้อง'},
 '(A workbench is four blocks of wood)': {'zh_CN': '（工作台由四块木材合成）', 'fr_FR': '(Un établi est quatre blocs de bois)', 'de_DE': '(Eine Werkbank sind vier Holzblöcke)', 'es_ES': '(Una mesa de trabajo son cuatro bloques de madera)', 'pt_BR': '(Uma bancada é quatro blocos de madeira)', 'ru_RU': '(Верстак — это четыре деревянных блока)', 'ja_JP': '（作業台は木材4個で作れます）', 'ko_KR': '(작업대는 나무 블록 4개로 만듭니다)', 'th_TH': '(โต๊ะคราฟต์ทำจากท่อนไม้ 4 บล็อก)'},
 'p.s. Right click': {'zh_CN': '附注：点击右键', 'fr_FR': 'P.-S. Clic droit', 'de_DE': 'P.S. Rechtsklick', 'es_ES': 'P.D.: clic derecho', 'pt_BR': 'P.S.: clique com o botão direito', 'ru_RU': 'P.S. Щёлкните правой', 'ja_JP': '追記：右クリックで', 'ko_KR': '추신: 우클릭하면', 'th_TH': 'ปล. คลิกขวา'},
 'to open!': {'zh_CN': '即可打开！', 'fr_FR': 'pour ouvrir !', 'de_DE': 'zum Öffnen!', 'es_ES': 'para abrirlo!', 'pt_BR': 'para abrir!', 'ru_RU': 'кнопкой, чтобы открыть!', 'ja_JP': '開けます！', 'ko_KR': '열립니다!', 'th_TH': 'เพื่อเปิด!'},
 'Have some stuff!': {'zh_CN': '送你点好东西！', 'fr_FR': 'Voici quelques objets !', 'de_DE': 'Hier, ein paar Sachen!', 'es_ES': '¡Toma unas cosillas!', 'pt_BR': 'Pegue umas coisas!', 'ru_RU': 'Держите, кое-что есть!', 'ja_JP': 'ちょっと物をあげよう！', 'ko_KR': '몇 가지 드릴게요!', 'th_TH': 'รับของไปหน่อยสิ!'},
 # 截形对（㉙活复验实锤）：宝箱弹窗行绘制前按盒宽裁尾再过钩（cf→tj.a[] 常量全形、
 # 实屏只见尾截形）；点集钉当前窗宽截形=裁 1 字符，译文取全形值（标点面差=装饰）。
 'Have some stuff': {'zh_CN': '送你点好东西！', 'fr_FR': 'Voici quelques objets !', 'de_DE': 'Hier, ein paar Sachen!', 'es_ES': '¡Toma unas cosillas!', 'pt_BR': 'Pegue umas coisas!', 'ru_RU': 'Держите, кое-что есть!', 'ja_JP': 'ちょっと物をあげよう！', 'ko_KR': '몇 가지 드릴게요!', 'th_TH': 'รับของไปหน่อยสิ!'},
 'p.s. Right clic': {'zh_CN': '附注：点击右键', 'fr_FR': 'P.-S. Clic droit', 'de_DE': 'P.S. Rechtsklick', 'es_ES': 'P.D.: clic derecho', 'pt_BR': 'P.S.: clique com o botão direito', 'ru_RU': 'P.S. Щёлкните правой', 'ja_JP': '追記：右クリックで', 'ko_KR': '추신: 우클릭하면', 'th_TH': 'ปล. คลิกขวา'},
 'Large chest': {'zh_CN': '大箱子', 'fr_FR': 'Grand coffre', 'de_DE': 'Große Truhe', 'es_ES': 'Cofre grande', 'pt_BR': 'Baú grande', 'ru_RU': 'Большой сундук', 'ja_JP': '大型のチェスト', 'ko_KR': '큰 상자', 'th_TH': 'หีบใหญ่'},
 'In the full version of the game, you can:': {'zh_CN': '在完整版游戏中，你可以：', 'fr_FR': 'Dans la version complète du jeu, vous pouvez :', 'de_DE': 'In der Vollversion des Spiels kannst du:', 'es_ES': 'En la versión completa del juego puedes:', 'pt_BR': 'Na versão completa do jogo, você pode:', 'ru_RU': 'В полной версии игры вы можете:', 'ja_JP': '製品版では、次のことができます：', 'ko_KR': '정식 버전에서는 다음을 할 수 있습니다:', 'th_TH': 'ในเกมฉบับเต็ม คุณสามารถ:'},
 '* Play for more than five days': {'zh_CN': '* 游玩超过五天', 'fr_FR': '* Jouer pendant plus de cinq jours', 'de_DE': '* Länger als fünf Tage spielen', 'es_ES': '* Jugar durante más de cinco días', 'pt_BR': '* Jogar por mais de cinco dias', 'ru_RU': '* Играть больше пяти дней', 'ja_JP': '* 5日以上プレイできる', 'ko_KR': '* 닷새 넘게 플레이하기', 'th_TH': '* เล่นได้เกินห้าวัน'},
 '* Play multiplayer with your friends': {'zh_CN': '* 与好友联机游玩', 'fr_FR': '* Jouer en multijoueur avec vos amis', 'de_DE': '* Mit Freunden im Mehrspielermodus spielen', 'es_ES': '* Jugar en multijugador con tus amigos', 'pt_BR': '* Jogar multiplayer com seus amigos', 'ru_RU': '* Играть по сети с друзьями', 'ja_JP': '* 友達とマルチプレイできる', 'ko_KR': '* 친구와 멀티플레이하기', 'th_TH': '* เล่นมัลติเพลเยอร์กับเพื่อน'},
 '* Create your own custom player texture': {'zh_CN': '* 制作自定义玩家皮肤', 'fr_FR': '* Créer votre propre texture de joueur', 'de_DE': '* Eigene Spieler-Textur erstellen', 'es_ES': '* Crear tu propia textura de jugador', 'pt_BR': '* Criar sua própria textura de jogador', 'ru_RU': '* Создать собственную текстуру игрока', 'ja_JP': '* プレイヤーテクスチャを自作できる', 'ko_KR': '* 나만의 플레이어 텍스처 만들기', 'th_TH': '* สร้างเท็กซ์เจอร์ผู้เล่นของคุณเอง'},
 '* Have multiple saves, and each new world': {'zh_CN': '* 拥有多个存档，每个新世界', 'fr_FR': '* Avoir plusieurs sauvegardes, et chaque nouveau', 'de_DE': '* Mehrere Speicherstände, und jede neue Welt', 'es_ES': '* Tener varias partidas, y cada mundo nuevo', 'pt_BR': '* Ter vários salvamentos, e cada mundo novo', 'ru_RU': '* Иметь несколько сохранений, и каждый новый мир', 'ja_JP': '* 複数のセーブデータが作れる。新しいワールドは', 'ko_KR': '* 여러 개의 세이브, 새 세계마다', 'th_TH': '* มีหลายเซฟ และโลกใหม่ทุกโลก'},
 '  is randomly generated and unique.': {'zh_CN': '  都是随机生成、独一无二的。', 'fr_FR': '  monde est généré aléatoirement, unique.', 'de_DE': '  wird zufällig erstellt und ist einzigartig.', 'es_ES': '  se genera al azar y es único.', 'pt_BR': '  é gerado aleatoriamente e é único.', 'ru_RU': '  создаётся случайно и неповторим.', 'ja_JP': '  すべてランダム生成で世界に一つだけ。', 'ko_KR': '  랜덤으로 생성돼 각각 다릅니다.', 'th_TH': '  ถูกสุ่มสร้างไม่ซ้ำกันเลย'},
 'So hurry up and build the best base you can,': {'zh_CN': '所以抓紧造出你最好的基地吧，', 'fr_FR': 'Alors dépêchez-vous et construisez la meilleure base,', 'de_DE': 'Also beeil dich und baue die beste Basis, die du kannst,', 'es_ES': 'Así que date prisa y construye la mejor base que puedas,', 'pt_BR': 'Então se apresse e construa a melhor base que puder,', 'ru_RU': 'Так что поторопитесь и постройте лучшую базу,', 'ja_JP': '急いで最高の拠点を建てましょう、', 'ko_KR': '그러니 서둘러 최고의 기지를 지어 보세요,', 'th_TH': 'รีบไปสร้างฐานให้ดีที่สุดเลย,'},
 'This demo will last for five in-game days, or': {'zh_CN': '本试玩版将持续游戏内五天，', 'fr_FR': 'Cette démo dure cinq jours en jeu, soit', 'de_DE': 'Diese Demo dauert fünf Spieltage, also', 'es_ES': 'Esta demo durará cinco días de juego,', 'pt_BR': 'Esta demonstração dura cinco dias de jogo,', 'ru_RU': 'Демо длится пять игровых дней,', 'ja_JP': 'この体験版はゲーム内5日間、', 'ko_KR': '이 체험판은 게임 내 닷새,', 'th_TH': 'เดโมนี้จะอยู่ได้ห้าวันในเกม'},
 'about 1 hour and 40 minutes of real time.': {'zh_CN': '约合现实时间 1 小时 40 分钟。', 'fr_FR': 'environ 1 heure et 40 minutes de temps réel.', 'de_DE': 'etwa 1 Stunde und 40 Minuten Echtzeit.', 'es_ES': 'es decir, 1 hora y 40 minutos de tiempo real.', 'pt_BR': 'ou cerca de 1 hora e 40 minutos de tempo real.', 'ru_RU': 'или около 1 часа 40 минут реального времени.', 'ja_JP': 'リアル時間では約1時間40分続きます。', 'ko_KR': '실제 시간으로 약 1시간 40분 동안 이어집니다.', 'th_TH': 'หรือราว 1 ชั่วโมง 40 นาทีในโลกจริง'},
 'When the time has run out, you will still be able': {'zh_CN': '时间用完后，你仍可继续游玩此世界，', 'fr_FR': 'Une fois le temps écoulé, vous pourrez encore', 'de_DE': 'Nach Ablauf der Zeit kannst du diese Welt', 'es_ES': 'Cuando se acabe el tiempo, podrás seguir', 'pt_BR': 'Quando o tempo acabar, você ainda poderá', 'ru_RU': 'Когда время выйдет, вы всё ещё сможете', 'ja_JP': '時間が過ぎてもこのワールドでプレイを', 'ko_KR': '시간이 지나도 이 세계를 계속 플레이할', 'th_TH': 'เมื่อหมดเวลา คุณยังเล่นโลกนี้ต่อได้'},
 'to keep playing this world, keeping everything': {'zh_CN': '保留你所建造的', 'fr_FR': 'jouer dans ce monde, en gardant tout ce', 'de_DE': 'weiter spielen und behältst alles,', 'es_ES': 'jugando en este mundo, conservando todo lo', 'pt_BR': 'continuar neste mundo, mantendo tudo', 'ru_RU': 'играть в этом мире, сохранив всё,', 'ja_JP': '続けられ、作ったものと', 'ko_KR': '수 있으며, 지은 것과', 'th_TH': 'พร้อมเก็บทุกอย่างที่สร้าง'},
 "you've built and all your items.": {'zh_CN': '一切和所有物品。', 'fr_FR': 'que vous avez construit et tous vos objets.', 'de_DE': 'was du gebaut hast, und alle deine Items.', 'es_ES': 'que has construido y todos tus objetos.', 'pt_BR': 'que construiu e todos os seus itens.', 'ru_RU': 'что построили, и все свои предметы.', 'ja_JP': '持ち物はすべて残ります。', 'ko_KR': '소지품은 모두 남습니다.', 'th_TH': 'และของทั้งหมดไว้'},
 'When you purchase the game, you will be able': {'zh_CN': '购买游戏后，你将能够', 'fr_FR': 'Quand vous achèterez le jeu, vous pourrez', 'de_DE': 'Wenn du das Spiel kaufst, kannst du', 'es_ES': 'Cuando compres el juego, podrás', 'pt_BR': 'Quando comprar o jogo, você poderá', 'ru_RU': 'После покупки игры вы сможете', 'ja_JP': 'ゲームを購入すると、世界を', 'ko_KR': '게임을 구매하면 세계를', 'th_TH': 'เมื่อซื้อเกมแล้ว คุณจะเดิน'},
 'to walk around and look at the world, but you': {'zh_CN': '在世界各地漫步观光，但你', 'fr_FR': 'vous promener et admirer le monde, mais vous', 'de_DE': 'durch die Welt laufen und sie ansehen, aber du', 'es_ES': 'caminar y mirar el mundo, pero no', 'pt_BR': 'caminhar e observar o mundo, mas não', 'ru_RU': 'гулять и осматривать мир, но не', 'ja_JP': '歩き回ったり見たりできますが、', 'ko_KR': '거닐며 둘러볼 수 있지만', 'th_TH': 'เที่ยวชมโลกได้ แต่'},
 "won't be able to interact with the world.": {'zh_CN': '无法与世界互动。', 'fr_FR': 'ne pourrez pas interagir avec le monde.', 'de_DE': 'kannst nicht mit der Welt interagieren.', 'es_ES': 'podrás interactuar con él.', 'pt_BR': 'poderá interagir com ele.', 'ru_RU': 'сможете взаимодействовать с ним.', 'ja_JP': 'ワールドに干渉はできません。', 'ko_KR': '세계에 상호작용은 못 합니다.', 'th_TH': 'มีปฏิสัมพันธ์กับโลกไม่ได้'},
 'You can restart the demo at any time from the': {'zh_CN': '你可以随时从主菜单重启试玩，', 'fr_FR': 'Vous pouvez relancer la démo à tout moment depuis', 'de_DE': 'Du kannst die Demo jederzeit im Hauptmenü', 'es_ES': 'Puedes reiniciar la demo cuando quieras desde', 'pt_BR': 'Você pode reiniciar a demonstração a qualquer', 'ru_RU': 'Вы можете перезапустить демо в любой момент', 'ja_JP': 'メインメニューからいつでも体験版を再開できますが、', 'ko_KR': '메인 메뉴에서 언제든 체험판을 다시 시작할', 'th_TH': 'เริ่มเดโมใหม่เมื่อไหร่ก็ได้จากเมนูหลัก'},
 'main menu, but you can only have one world': {'zh_CN': '但同时只能有一个世界', 'fr_FR': 'le menu principal, mais un seul monde', 'de_DE': 'neu starten, aber nur eine Welt', 'es_ES': 'el menú principal, pero solo puede', 'pt_BR': 'momento pelo menu principal, mas só', 'ru_RU': 'из главного меню, но только один мир', 'ja_JP': 'アクティブなワールドは', 'ko_KR': '수 있지만, 동시에 하나의 세계만', 'th_TH': 'แต่มีโลกใช้งานได้'},
 'active at a time, so doing so will reset your': {'zh_CN': '处于活动状态，所以这样做会重置', 'fr_FR': 'peut être actif à la fois, donc cela réinitialisera', 'de_DE': 'kann gleichzeitig aktiv sein, dein Fortschritt', 'es_ES': 'haber un mundo activo a la vez, así que', 'pt_BR': 'um mundo pode estar ativo por vez, então', 'ru_RU': 'может быть активен одновременно, поэтому', 'ja_JP': '1つだけなので、再開すると', 'ko_KR': '활성화되므로 다시 시작하면', 'th_TH': 'ทีละหนึ่ง ดังนั้นการเริ่มใหม่'},
 'progress.': {'zh_CN': '你的进度。', 'fr_FR': 'votre progression.', 'de_DE': 'wird dabei zurückgesetzt.', 'es_ES': 'perderás tu progreso.', 'pt_BR': 'isso reiniciará seu progresso.', 'ru_RU': 'прогресс будет сброшен.', 'ja_JP': '進行状況はリセットされます。', 'ko_KR': '진행 상황이 초기화됩니다.', 'th_TH': 'จะรีเซ็ตความคืบหน้า'},
 "Here's what other players have made:": {'zh_CN': '来看看其他玩家的杰作：', 'fr_FR': "Voici ce que d'autres joueurs ont créé :", 'de_DE': 'So haben andere Spieler gebaut:', 'es_ES': 'Esto es lo que han creado otros jugadores:', 'pt_BR': 'Veja o que outros jogadores criaram:', 'ru_RU': 'Вот что построили другие игроки:', 'ja_JP': '他のプレイヤーの作品はこちら：', 'ko_KR': '다른 플레이어들이 만든 작품:', 'th_TH': 'นี่คือสิ่งที่ผู้เล่นอื่นสร้างไว้:'},
 'Read about Minecraft on PCGamer.com:': {'zh_CN': '在 PCGamer.com 上阅读 Minecraft 报道：', 'fr_FR': 'Lisez des articles sur Minecraft sur PCGamer.com :', 'de_DE': 'Lies über Minecraft auf PCGamer.com:', 'es_ES': 'Lee sobre Minecraft en PCGamer.com:', 'pt_BR': 'Leia sobre Minecraft em PCGamer.com:', 'ru_RU': 'Читайте о Minecraft на PCGamer.com:', 'ja_JP': 'PCGamer.com でMinecraftの記事をチェック：', 'ko_KR': 'PCGamer.com에서 Minecraft 기사를 읽어보세요:', 'th_TH': 'อ่านเรื่อง Minecraft ได้ที่ PCGamer.com:'},
 'For further hints and spoilers:': {'zh_CN': '更多提示与剧透请见：', 'fr_FR': "Pour d'autres astuces et révélations :", 'de_DE': 'Für weitere Tipps und Spoiler:', 'es_ES': 'Para más pistas y spoilers:', 'pt_BR': 'Para mais dicas e spoilers:', 'ru_RU': 'Больше подсказок и спойлеров:', 'ja_JP': 'ヒントやネタバレはこちら：', 'ko_KR': '추가 힌트와 스포일러:', 'th_TH': 'เคล็ดลับและเรื่องราวล่วงหน้า:'},
 'Time remaining:': {'zh_CN': '剩余时间:', 'fr_FR': 'Temps restant :', 'de_DE': 'Verbleibende Zeit:', 'es_ES': 'Tiempo restante:', 'pt_BR': 'Tempo restante:', 'ru_RU': 'Оставшееся время:', 'ja_JP': '残り時間:', 'ko_KR': '남은 시간:', 'th_TH': 'เวลาที่เหลืออยู่:'},
}


# ============================================================
# 案卷㉚：非中文面缺键回补（zh 947 基准×八面差集，审计=out/tmp/face-gap-audit.md）
# ============================================================
# 前缀族定形（1.1 实 jar 取证：ed.d(yq)=trim(translate(potion.prefix.X))+" "+名词，
# 前缀置首单空格；hl.b(I) 枚举 32 枚 prefix 键全在场）。CJK 粘连面照 zh 先例剥空格
# （zh=辛辣的药水，键差集批注记"名=1.1zh前缀+药水(语序同构)"）；ko 分写保空格。
GAP_PREFIX_SEP = {'fr_FR': ' ', 'de_DE': ' ', 'es_ES': ' ', 'pt_BR': ' ', 'ru_RU': ' ',
                  'ja_JP': '', 'ko_KR': ' ', 'th_TH': '',
                  'it_IT': ' ', 'pl_PL': ' ', 'nl_NL': ' ', 'tr_TR': ' ', 'vi_VN': ' ',
                  'cs_CZ': ' ', 'sv_SE': ' ', 'da_DK': ' ', 'uk_UA': ' ', 'el_GR': ' '}

# deleteWarning 短式碎片逐语定形：从各面现行全值行剥尾饰括（ko 이(가) 系格助词变体非
# 尾括，保留；ja 官方无尾括）；zh 先例=将会永久失去!（b1.0 局活证短式无尾括+名前置融合）。
GAP_DELW = {
    'fr_FR': 'sera perdu pour toujours !',
    'de_DE': 'wird für immer verloren sein!',
    'es_ES': 'desaparecerá... ¡para siempre!',
    'pt_BR': 'será perdido para sempre!',
    'ru_RU': 'будет удалён навсегда!',
    'ja_JP': 'は完全に削除され、復元ができなくなります。',
    'ko_KR': '이(가) 영원히 사라지게 됩니다!',
    'th_TH': 'จะหายไปตลอดกาล!',
}

# Z2 面：①info2 两碎片（审计误归 GAP-VB——值桥直补=现行 is some buggy early testing
# going on. 行同值，alpha invite-only/very buggy 变体语义丢失，改 Z2 连读拆行自译，
# 承接各面 info1 行尾）；②NOKEY 5 枚（alpha 多人屏族+Limit Framerate，用户裁定 Z2；
# options.limitFramerate 全梯含 en 无供给实证，zh 注记"梯值=1.7.10官方"与本地不符）。
# serverNote2 行保 TPL 锚点形（%1$s 占位禁钉死服名，⑲教训）。
GAP_Z2 = {
 'is some invite-only testing going on.': {
  'fr_FR': "mais des tests sur invitation sont en cours.",
  'de_DE': "laufen bereits Tests nur mit Einladung.",
  'es_ES': "pero ya hay pruebas solo con invitación.",
  'pt_BR': "mas há testes apenas com convite acontecendo.",
  'ru_RU': "идёт тестирование по приглашениям.",
  'ja_JP': "招待者のみのテストが実施されています。",
  'ko_KR': "초대자만 참여할 수 있는 테스트가 진행 중입니다.",
  'th_TH': "แต่มีการทดสอบเฉพาะผู้ได้รับเชิญ"},
 'is some very buggy early testing going on.': {
  'fr_FR': "mais des premiers tests très bogués sont en cours.",
  'de_DE': "laufen bereits sehr fehlerhafte frühe Tests.",
  'es_ES': "aún hay pruebas iniciales con muchos errores.",
  'pt_BR': "mas há testes iniciais bem cheios de bugs acontecendo.",
  'ru_RU': "идёт раннее тестирование, полное багов.",
  'ja_JP': "非常にバグの多い初期テストが実施されています。",
  'ko_KR': "버그가 매우 많은 초기 테스트가 진행 중입니다.",
  'th_TH': "จึงมีการทดสอบระยะแรกที่มีบั๊กมากมาย"},
 "If you've received an invite code, enter the code below:": {
  'fr_FR': "Si vous avez reçu un code d'invitation, saisissez-le ci-dessous :",
  'de_DE': "Wenn du einen Einladungscode erhalten hast, gib ihn unten ein:",
  'es_ES': "Si has recibido un código de invitación, escríbelo abajo:",
  'pt_BR': "Se você recebeu um código de convite, digite-o abaixo:",
  'ru_RU': "Если вы получили код приглашения, введите его ниже:",
  'ja_JP': "招待コードを受け取った方は、以下に入力してください：",
  'ko_KR': "초대 코드를 받으셨다면 아래에 입력하세요:",
  'th_TH': "หากคุณได้รับรหัสเชิญ กรุณากรอกรหัสด้านล่าง:"},
 'Limit Framerate': {
  'fr_FR': "Limiter la fréquence d'images",
  'de_DE': "Bildrate begrenzen",
  'es_ES': "Limitar tasa de fotogramas",
  'pt_BR': "Limitar taxa de quadros",
  'ru_RU': "Ограничить частоту кадров",
  'ja_JP': "フレームレートを制限",
  'ko_KR': "프레임 속도 제한",
  'th_TH': "จำกัดอัตราเฟรม"},
 'Public (and buggy) testing is coming in a few weeks or so.': {
  'fr_FR': "Les tests publics (et bogués) arriveront dans quelques semaines environ.",
  'de_DE': "Öffentliche (und fehlerhafte) Tests kommen in ein paar Wochen.",
  'es_ES': "Las pruebas públicas (y con errores) llegarán en unas semanas.",
  'pt_BR': "Os testes públicos (e cheios de bugs) chegam em mais ou menos algumas semanas.",
  'ru_RU': "Публичное (и с багами) тестирование начнётся примерно через несколько недель.",
  'ja_JP': "数週間ほどで公開（かつバグありの）テストが始まります。",
  'ko_KR': "몇 주 안에 공개(버그가 있는) 테스트가 시작됩니다.",
  'th_TH': "การทดสอบสาธารณะ (ที่มีบั๊ก) จะมาในอีกไม่กี่สัปดาห์"},
 'The server is almost never running, but if you want to': {
  'fr_FR': "Le serveur tourne presque jamais, mais si vous voulez",
  'de_DE': "Der Server läuft so gut wie nie, aber wenn du dich",
  'es_ES': "El servidor casi nunca está activo, pero si quieres",
  'pt_BR': "O servidor quase nunca está ativo, mas se você quiser",
  'ru_RU': "Сервер почти никогда не запущен, но если вы хотите",
  'ja_JP': "サーバーはほぼ起動していませんが、接続したくて",
  'ko_KR': "서버는 거의 켜져 있지 않지만, 접속하고 싶다면",
  'th_TH': "เซิร์ฟเวอร์แทบไม่ได้เปิดเลย แต่ถ้าคุณต้องการ"},
 'try to connect, enter "%1$s" below:': {
  'fr_FR': 'essayer de vous connecter, entrez "%1$s" ci-dessous :',
  'de_DE': 'verbinden möchtest, gib unten "%1$s" ein:',
  'es_ES': 'intentar conectar, introduce "%1$s" abajo:',
  'pt_BR': 'se conectar, digite "%1$s" abaixo:',
  'ru_RU': 'попробовать подключиться, введите ниже "%1$s":',
  'ja_JP': '下に「%1$s」と入力してください：',
  'ko_KR': '시도하려면 아래에 "%1$s"을(를) 입력하세요:',
  'th_TH': 'ลองเชื่อมต่อ ให้พิมพ์ "%1$s" ด้านล่าง:'},
}

# Z2 行 keys 列（镜像 zh 行 era 标记；serverNote2 保 TPL 注记）
GAP_Z2_KEYS = {
 'is some invite-only testing going on.': 'multiplayer.info2-alpha',
 'is some very buggy early testing going on.': 'multiplayer.info2-a1014',
 "If you've received an invite code, enter the code below:": 'multiplayer.inviteCode-alpha',
 'Limit Framerate': 'options.limitFramerate',
 'Public (and buggy) testing is coming in a few weeks or so.': 'multiplayer.info3-alpha',
 'The server is almost never running, but if you want to': 'multiplayer.serverNote-a1014',
 'try to connect, enter "%1$s" below:':
     'multiplayer.serverNote2-a1014[TPL:随机组合服名(Dr+Boom类fs词表)禁钉死,捕获miss=透传',
}

STRENGTH_RE = re.compile(r'^(.*) (II|III|IV)$')

# b1.4 crate 弹窗静态补键批（案卷㉛续账，2026-12-12 用户裁定）：
#  - 面=sv.class（b1.4/b1.4-1/b1.4-1634 在场，b1.4_01 起移除；用户实屏截图=live 证据）；
#  - 正文=单词条常量经 ox.a(String;IIII) word-wrap 逐行回调 ox.b（钩点=(String,III)V 核，
#    钩侧所见=截图三碎片精确形，钉死）；
#  - `Steve Co.` 判词=**Steve公司**（用户裁定，非保真品牌）；
#  - 不入账裁定：`Happy birthday, Notch!/ez!`、`Merry X-mas!`、`Happy new year!`
#    =**闪烁标语族 DNT**（用户裁定 2026-12-12，missingno 案同制）；`Score: &e`（bp 无
#    可达面）、F3 调试行（Allocated/Used memory，infdev 局历史 MISS=调试面既有挂账制）、
#    版本串 DNT、`?` 单字符 overlay=DNT:empty/1ch。
B14_TABLE = {
 'Steve Co. Supply Crate': {
  'zh_CN': 'Steve公司补给箱',
  'fr_FR': 'Caisse de ravitaillement Steve Co.', 'de_DE': 'Steve Co.-Nachschubkiste',
  'es_ES': 'Caja de suministros de Steve Co.', 'pt_BR': 'Caixa de Suprimentos da Steve Co.',
  'ru_RU': 'Ящик припасов Steve Co.', 'ja_JP': 'Steve社 補給クレート',
  'ko_KR': 'Steve사 보급 상자', 'th_TH': 'หีบเสบียง Steve Co.'},
 'You need a Steve Co. Supply Crate Key to': {
  'zh_CN': '打开此箱需要一把Steve公司补给箱',
  'fr_FR': 'Pour ouvrir ceci, il vous faut une clé de',
  'de_DE': 'Du brauchst einen Nachschubkisten-',
  'es_ES': 'Necesitas una llave de caja de suministros',
  'pt_BR': 'Você precisa de uma chave da caixa de',
  'ru_RU': 'Чтобы открыть это, нужен ключ от ящика',
  'ja_JP': 'これを開放するにはSteve社補給クレートの',
  'ko_KR': '이것을 열려면 Steve사 보급 상자 열쇠가',
  'th_TH': 'คุณต้องกุญแจหีบเสบียง Steve Co. เพื่อ'},
 'open this. You can pick one up at the': {
  'zh_CN': '钥匙。你可以前往',
  'fr_FR': 'caisse de ravitaillement Steve Co. Vous',
  'de_DE': 'schlüssel von Steve Co., um dies zu öffnen.',
  'es_ES': 'de Steve Co. para abrir esto. Puedes',
  'pt_BR': 'suprimentos da Steve Co. para abrir isto.',
  'ru_RU': 'припасов Steve Co. Вы можете получить',
  'ja_JP': '鍵が必要です。Minecraftストアで',
  'ko_KR': '필요합니다. 마인크래프트 상점에서',
  'th_TH': 'เปิดสิ่งนี้ คุณสามารถหากุญแจได้'},
 'Minecraft store.': {
  'zh_CN': 'Minecraft商店获取。',
  'fr_FR': 'pouvez en obtenir une à la boutique Minecraft.',
  'de_DE': 'Du kannst einen im Minecraft-Shop bekommen.',
  'es_ES': 'conseguir una en la tienda de Minecraft.',
  'pt_BR': 'Consiga uma na loja do Minecraft.',
  'ru_RU': 'его в магазине Minecraft.',
  'ja_JP': '入手できます。',
  'ko_KR': '구할 수 있습니다.',
  'th_TH': 'ที่ร้านค้า Minecraft'},
 'Not now': {
  'zh_CN': '暂不',
  'fr_FR': 'Pas maintenant', 'de_DE': 'Nicht jetzt', 'es_ES': 'Ahora no',
  'pt_BR': 'Agora não', 'ru_RU': 'Не сейчас', 'ja_JP': 'あとで',
  'ko_KR': '나중에', 'th_TH': 'ทีหลัง'},
 'Go to store': {
  'zh_CN': '前往商店',
  'fr_FR': 'Aller à la boutique', 'de_DE': 'Zum Shop gehen', 'es_ES': 'Ir a la tienda',
  'pt_BR': 'Ir à loja', 'ru_RU': 'Перейти в магазин', 'ja_JP': 'ストアへ移動',
  'ko_KR': '상점으로 이동', 'th_TH': 'ไปร้านค้า'},
}


# 案卷㉜：三批十面人工译表（单源=scripts/lang10_tables.py，复跑改译一律走该表）
import lang10_tables
lang10_tables.apply(Z2_TABLE, ERA_TABLE, DEMO_TABLE, B14_TABLE, GAP_Z2, GAP_DELW, GAP_PREFIX_SEP)


def zh_all_rows():
    p = os.path.join(REPO, 'dicts', 'en-zh_CN.tsv')
    rows = []
    with io.open(p, encoding='utf-8') as f:
        next(f)
        for line in f:
            parts = line.rstrip('\n').split('\t')
            if len(parts) >= 4:
                rows.append(parts)
    return rows


def build_gap_rows(ladders, gap_report):
    """八面缺键回补行：zh 行×(候选=该面缺行)逐规则产目标，返回 {lang: rows}。"""
    out = {lang: [] for lang in LANGS}
    zh_rows = zh_all_rows()
    face_rows = {}
    for lang in LANGS:
        p = os.path.join(REPO, 'dicts', 'en-%s.tsv' % lang)
        d = {}
        with io.open(p, encoding='utf-8') as f:
            next(f)
            for line in f:
                parts = line.rstrip('\n').split('\t')
                # 幂等门：写盘段会先剥 MARKS 旧行，此处视图必须同构（㉛复跑教训：
                # 剥前视图会把本批将产行当"已在面"全跳→gap=0 假账+旧行被剥丢失）
                if len(parts) >= 4 and not any(m in parts[2] for m in MARKS):
                    d[parts[0]] = parts
        face_rows[lang] = d
    for lang in LANGS:
        d = face_rows[lang]
        noun_row = d.get('Potion')
        if noun_row:
            noun = noun_row[1]
        else:
            lv, noun = ladder_get(ladders[lang], 'item.potion.name')
        lp = d.get('List Players')
        n_add = n_untra = 0
        for parts in zh_rows:
            en = parts[0]
            if en in d:
                continue
            base = parts[2].split('[')[0].strip()
            mk = KEY_RE.match(base)
            key = mk.group(0) if mk else None
            tv = note = None
            if en in GAP_Z2:
                tv = GAP_Z2[en].get(lang)
                if tv is None:
                    gap_report.append('- %s | `%s` | GAP-Z2 待译（Phase C）' % (lang, en))
                    n_untra += 1
                    continue
                if '[TPL:' in GAP_Z2_KEYS[en]:
                    keys = GAP_Z2_KEYS[en] + ',curated:gapface-z2,连读拆行,案卷㉚]'
                else:
                    keys = '%s[curated:gapface-z2,连读拆行,案卷㉚]' % GAP_Z2_KEYS[en]
            elif en == 'List players':
                if not lp:
                    lv, tv = ladder_get(ladders[lang], 'key.playerlist')
                else:
                    lv, tv = None, lp[1]
                keys = 'key.playerlist[curated:gapface-vb,b1.7.3大小写漂移同值,案卷㉚]'
            elif en == 'Failed to connect':
                lv, tv = ladder_get(ladders[lang], 'connect.failed')
                keys = 'connect.failed[curated:gapface-vb,%s,案卷㉚]' % lv
            elif en == 'will be lost forever!':
                tv = GAP_DELW.get(lang)
                if tv is None:
                    gap_report.append('- %s | `%s` | GAP-DELW 待译（Phase C）' % (lang, en))
                    n_untra += 1
                    continue
                keys = 'selectWorld.deleteWarning[curated:gapface-ph,全值剥尾括碎片,案卷㉚]'
            elif en.startswith("Press 'E' to") or en.startswith("Press 'I' to"):
                lv, v = ladder_get(ladders[lang], 'achievement.openInventory.desc')
                if v:
                    tv = v.replace('%1$s', 'E' if en.startswith("Press 'E'") else 'I')
                keys = 'achievement.openInventory.desc[curated:gapface-ph,%s占位回填,案卷㉚]' % lv
            else:
                m = STRENGTH_RE.match(en)
                if m and key and key.startswith('potion.') and not key.startswith('potion.prefix.'):
                    lv, v = ladder_get(ladders[lang], key)
                    if v:
                        tv = v + ' ' + m.group(2)
                    keys = '%s[curated:gapface-vb,梯值+罗马数字,%s,案卷㉚]' % (key, lv)
                elif en.endswith(' Potion') and key and key.startswith('potion.prefix.'):
                    lv, v = ladder_get(ladders[lang], key)
                    if v:
                        tv = v.strip() + GAP_PREFIX_SEP[lang] + noun
                    keys = '%s[curated:gapface-vb,前缀@%s+面名词定形,案卷㉚]' % (key, lv)
                else:
                    continue  # SAMEWORD/未分类——残差报告兜底
            if tv is None:
                gap_report.append('- %s | `%s` | 梯无值' % (lang, en))
                n_untra += 1
                continue
            if tv == en:
                n_untra += 1  # 官方同词（如 fr Diffuse Potion/de Hunger II）=透传非缺口
                continue
            out[lang].append((en, tv, keys, 'OK'))
            n_add += 1
        gap_report.append('## %s：入行 %d | 同词/无值跳过 %d | noun=%r' % (lang, n_add, n_untra, noun))
    return out


# 案卷㉞附批：a1.2.2-1617 skin 屏四串（dh/di 硬编码字节码）。用户定案：该屏=材质包屏
# 早期措辞（a1.2.2-1624 起改 texture 形），zh 落值沿用材质包词族，全 21 面走**面内值桥**
# （源=该面 texture 形四键现值），零新译名。texture 形四键 21 面已在典（矩阵实测）。
SKINFACE_MAP = [
    ('Skins', 'Mods and Texture Packs', 'menu.mods', 'a1.2.2-1617选项钮=材质包屏'),
    ('Select Skin', 'Select Texture Pack', 'texturePack.title', 'a1.2.2-1617屏题'),
    ('Open skin folder', 'Open texture pack folder', 'texturePack.openFolder', 'a1.2.2-1617按钮'),
    ('(Place skin zip files here)', '(Place texture pack files here)', 'texturePack.folderInfo',
     'a1.2.2-1617提示行'),
]


def build_skinface_rows(skin_report):
    """21 面×4 行面内值桥；源值取剥 MARKS 后视图（幂等门同 build_gap_rows）。"""
    faces = list(LANGS) + ['zh_CN', 'zh_TW', 'lzh']
    out = {lang: [] for lang in faces}
    for lang in faces:
        p = os.path.join(REPO, 'dicts', 'en-%s.tsv' % lang)
        d = {}
        with io.open(p, encoding='utf-8') as f:
            next(f)
            for line in f:
                parts = line.rstrip('\n').split('\t')
                if len(parts) >= 4 and not any(m in parts[2] for m in MARKS):
                    d[parts[0]] = parts
        n = 0
        for en, src_en, key, desc in SKINFACE_MAP:
            if en in d:
                skin_report.append('- %s | `%s` | 面内已有非本批行，跳' % (lang, en))
                continue
            src = d.get(src_en)
            if not src:
                skin_report.append('- %s | `%s` | 源 `%s` 不在面 → 挂账' % (lang, en, src_en))
                continue
            tv = src[1]
            if tv == en:
                skin_report.append('- %s | `%s` | 面值==en 同词透传，跳' % (lang, en))
                continue
            out[lang].append((en, tv, '%s[curated:skinface,%s,值桥=面内%s,案卷㉞附批]'
                              % (key, desc, src_en), 'OK'))
            n += 1
        skin_report.append('## %s：入行 %d' % (lang, n))
    return out


def face_append_rows(p, rows):
    """zh_TW/lzh 专用：逐行保原行尾剥 MARKS 旧行 + 追写（lzh=CRLF 史形，禁整文件换行重写）。"""
    with io.open(p, 'rb') as f:
        raw = f.read()
    chunks = raw.splitlines(True)
    kept, dom = [], 0
    for chunk in chunks:
        body = chunk.rstrip(b'\r\n')
        term = chunk[len(body):]
        if term == b'\r\n':
            dom += 1
        if any(m.encode('utf-8') in body for m in MARKS):
            continue
        kept.append((body, term))
    eol = b'\r\n' if dom * 2 > len(chunks) else b'\n'
    if kept and not kept[-1][1]:
        kept[-1] = (kept[-1][0], eol)  # 末行无行尾时补齐再追
    buf = b''.join(body + (term or eol) for body, term in kept)
    for ev, tv, keys, cls in rows:
        buf += (ev.replace('\t', ' ') + '\t' + tv.replace('\t', ' ') + '\t'
                + keys + '\t' + cls).encode('utf-8') + eol
    with io.open(p, 'wb') as f:
        f.write(buf)


# 人工钉锚（probe 误配/注记无键但同族同键的 era 变体）
MANUAL_ANCHOR = {
    'NORMAL': 'options.renderDistance.normal',  # 能见度值面，非 mapType
    'Copyright Mojang AB. Do not distribute.': 'title.credits',  # 句号式=叹号式同键 era 变体
    'Save and quit to title..': 'menu.returnToMenu',  # 双点式同键变体
}


def load_ladder(lang):
    ds = []
    for lv_name, kind, args in zdm.LADDER:
        if kind == 'index':
            d = zdm.load_index_level(args[0], args[1], args[2], lang)
        else:
            d = zdm.load_jar_level(args[0], args[1], lang)
        ds.append((lv_name, d))
    return ds


def ladder_get(ds, key, floor=0):
    for lv, d in ds[floor:]:
        if d and d.get(key) not in (None, ''):
            return lv, d[key].strip()
    return None, None


def zh_hardcoded_rows():
    p = os.path.join(REPO, 'dicts', 'en-zh_CN.tsv')
    rows = []
    with io.open(p, encoding='utf-8') as f:
        next(f)
        for line in f:
            parts = line.rstrip('\n').split('\t')
            if len(parts) >= 4 and 'hardcoded:' in parts[2] \
                    and not any(m in parts[2] for m in MARKS):
                rows.append(parts)
    return rows


def main():
    ladders = {'zh_CN': load_ladder('zh_CN')}
    for lang in LANGS:
        ladders[lang] = load_ladder(lang)

    # en 值探针：era 串在旧级 jar lang 的键名反查（1.1→1.2.5→1.5.2 序，先旧后新）
    en_dicts = []
    for lv_name, kind, args in zdm.LADDER:
        if kind == 'jar':
            d = zdm.load_jar_level(args[0], args[1], 'en_US')
            if d:
                en_dicts.append((lv_name, d))
    def en_probe(en_val):
        for lv, d in en_dicts:
            for k, v in d.items():
                if v.strip().lower() == en_val.strip().lower():
                    return lv, k
        return None, None

    report = ['# 硬编码轨多语补齐账（hc-backfill，案卷㉗）', '']
    z2_pending = []
    new_rows = {lang: [] for lang in LANGS}
    n_bridge = n_z2 = n_untra = n_noz2 = 0

    for parts in zh_hardcoded_rows():
        en, zh_val, src = parts[0], parts[1], parts[2]
        face = src.split('[')[0]
        cands = KEY_RE.findall(src)
        if en in MANUAL_ANCHOR:
            anchor, hard, anchor_src, floor = MANUAL_ANCHOR[en], True, 'manual', 0
        else:
            # 锚=候选键在 zh 梯有值；zh 值==目标=硬锚，否则软锚（带术语变体面，报告复核）
            anchor, hard, floor = None, False, 0
            for k in cands:
                lv, v = ladder_get(ladders['zh_CN'], k)
                if v is not None:
                    if anchor is None:
                        anchor = k
                    if v == zh_val:
                        anchor, hard = k, True
                        break
            anchor_src = 'note'
            if anchor is None:
                # en 值探针兜底（era 键名反查；仅旧级 jar，防现代改名键误配）
                lv, k = en_probe(en)
                if k:
                    anchor, anchor_src = k, 'probe@%s' % lv
                    # probe 锚取同代际级以下值（era 键现代语义漂移门）
                    floor = zdm.LADDER_NAMES.index(lv)
        row_note = []
        for lang in LANGS:
            if en in Z2_TABLE:
                if lang in Z2_TABLE[en]:
                    tv = Z2_TABLE[en][lang]
                    new_rows[lang].append((en, tv, '%s[curated:hardcoded-z2,案卷㉗]' % face, 'OK'))
                    n_z2 += 1
                else:
                    # Z2 面=人工轨（桥不可靠定案）：缺语列禁走值桥兜底，显式挂账
                    z2_pending.append((en, zh_val, face, src, lang, 'Z2 缺语列（Phase C）'))
                    n_noz2 += 1
                continue
            if anchor:
                lv, tv = ladder_get(ladders[lang], anchor, floor=floor)
                if (tv is None or '\n' in tv or len(tv) > max(len(en) + 30, 60)
                        or (zdm.PLACEHOLDER_RE.search(tv) and not zdm.PLACEHOLDER_RE.search(en))):
                    # 无级/整段消息误配碎片行（长度假门）/占位符假门 → Z2
                    row_note.append('%s:NO_LEVEL' % lang)
                    z2_pending.append((en, zh_val, face, src, lang, '锚键该语无值或长度假门'))
                    n_noz2 += 1
                elif tv == en:
                    row_note.append('%s:UNTRA' % lang)
                    n_untra += 1
                else:
                    # ㉜用户裁决：公司名时代对齐——en硬编码=Mojang AB代形而梯值漂Studios
                    # （晚出场面，如uk全梯无AB形）→ 换形回AB，与版本硬编码语义一致
                    # （Specifications腿同制）；注记显式换形。
                    tag = '案卷㉗'
                    if 'Mojang AB' in en and 'Mojang Studios' in tv:
                        tv = tv.replace('Mojang Studios', 'Mojang AB')
                        tag = 'Studios→AB,案卷㉜'
                    new_rows[lang].append((en, tv, '%s[curated:hardcoded-backfill,%s@%s,%s]'
                                           % (face, anchor, lv, tag), 'OK'))
                    row_note.append('%s:OK@%s' % (lang, lv))
                    n_bridge += 1
            else:
                if en not in Z2_TABLE:
                    row_note.append('%s:Z2-PEND' % lang)
                    if not any(x[0] == en for x in z2_pending):
                        z2_pending.append((en, zh_val, face, src, '*', '无校验锚键'))
                        n_noz2 += 1
        report.append('- `%s` | 锚=%s%s(%s) | %s' % (en if len(en) <= 40 else en[:37] + '...',
                                                     anchor or '-', '=硬' if hard else ('~软' if anchor else ''),
                                                     anchor_src if anchor else '-',
                                                     ' '.join(row_note)))

    # Specifications 变体=各语 title.credits 官方值公司名替换（zh 先例同制）
    SPEC_EN = 'Copyright Mojang Specifications. Do not distribute.'
    for lang in LANGS:
        lv, tv = ladder_get(ladders[lang], 'title.credits')
        if not (tv and 'Mojang AB' in tv):
            # ㉜ uk：26.4 官方已漂为 Mojang Studios=时代漂移，AB 代形回梯级逐层搜
            for _lv, _d in ladders[lang]:
                _v = (_d or {}).get('title.credits', '').strip()
                if 'Mojang AB' in _v:
                    lv, tv = _lv, _v
                    break
        if tv and 'Mojang AB' in tv:
            sv = tv.replace('Mojang AB', 'Mojang Specifications')
            new_rows[lang].append((SPEC_EN, sv,
                'hardcoded:标题屏版权行[curated:hardcoded-backfill,title.credits@%s+AB-swap,案卷㉗]' % lv, 'OK'))
            n_bridge += 1
        elif tv and 'Mojang Studios' in tv:
            # ㉜ uk：全梯无 AB 代形（晚出场面）=现代官方形换公司名兜（换形注记显式）
            sv = tv.replace('Mojang Studios', 'Mojang Specifications')
            new_rows[lang].append((SPEC_EN, sv,
                'hardcoded:标题屏版权行[curated:hardcoded-backfill,title.credits@%s+Studios-swap,案卷㉜]' % lv, 'OK'))
            n_bridge += 1

    # era-drift 回填（zh 典无此行，单表驱动；zh 面同补）
    era_rows = {lang: [] for lang in list(LANGS) + ['zh_CN']}
    for en, per_lang in ERA_TABLE.items():
        for lang, tv in per_lang.items():
            era_rows.setdefault(lang, [])
            tag = 'curated:era-backfill,achievement.openInventory 时代形,案卷㉗'
            if lang == 'zh_CN':
                era_rows['zh_CN'].append((en, tv, 'hardcoded:成就钮题[%s]' % tag, 'OK'))
            else:
                era_rows[lang].append((en, tv, 'hardcoded:成就钮题[%s]' % tag, 'OK'))

    # PCG demo 批（案卷㉙，九面单表驱动；zh 面同补，DEMO-HIT=0 实证九面同缺）
    demo_rows = {lang: [] for lang in list(LANGS) + ['zh_CN']}
    for en, per_lang in DEMO_TABLE.items():
        if en == 'Time remaining:':
            face = 'hardcoded:PCG演示计时'
            note = ('curated:demo-z2,SEG规则1前缀标签(Game Mode:先例),一行覆盖全计时变体')
        else:
            face = 'hardcoded:PCG演示'
            note = 'curated:demo-z2'
        if en in DEMO_BRIDGE:
            note += ',语义桥=%s' % DEMO_BRIDGE[en]
        for lang, tv in per_lang.items():
            demo_rows[lang].append((en, tv, '%s[%s,案卷㉙]' % (face, note), 'OK'))

    # b1.4 crate 弹窗批（案卷㉛续账，九面单表驱动；zh 面同补）
    b14_rows = {lang: [] for lang in list(LANGS) + ['zh_CN']}
    for en, per_lang in B14_TABLE.items():
        for lang, tv in per_lang.items():
            b14_rows[lang].append((en, tv, 'hardcoded:sv弹窗[curated:b14-static,'
                                           'b1.4 crate弹窗,案卷㉛]', 'OK'))

    # 案卷㉚：八面缺键回补行（值桥/前缀定形/占位回填/Z2）
    gap_report = ['# 案卷㉚ 八面缺键回补账（gapface；逐面入行统计行 + 异常明细行混排）', '']
    gap = build_gap_rows(ladders, gap_report)
    with io.open(os.path.join(REPO, 'out', 'tmp', 'gapface.md'), 'w',
                 encoding='utf-8', newline='\n') as f:
        f.write('\n'.join(gap_report))

    # 案卷㉞附批：a1.2.2-1617 skin 屏四串×21 面（全为面内值桥，零新译名）
    skin_report = ['# 案卷㉞附批 skinface 补典账（a1.2.2-1617 四串×21 面，面内值桥）', '']
    skin = build_skinface_rows(skin_report)
    with io.open(os.path.join(REPO, 'out', 'tmp', 'skinface.md'), 'w',
                 encoding='utf-8', newline='\n') as f:
        f.write('\n'.join(skin_report))

    # 写盘：剥旧 MARKS 行 + 追加新行（含 era、demo、gapface、skinface）
    for lang in LANGS:
        p = os.path.join(REPO, 'dicts', 'en-%s.tsv' % lang)
        with io.open(p, encoding='utf-8') as f:
            lines = f.read().splitlines()
        header, keep = lines[0], [l for l in lines[1:]
                                  if not any(m in l for m in MARKS)]
        # 同 en 值旧行去重（backfill 行覆盖派生/回填同键面）
        new_ens = {r[0] for r in new_rows[lang] + era_rows[lang] + demo_rows[lang] + gap[lang]
                   + b14_rows[lang] + skin[lang]}
        keep = [l for l in keep if l.split('\t')[0] not in new_ens]
        with io.open(p, 'w', encoding='utf-8', newline='\n') as f:
            f.write(header + '\n')
            for l in keep:
                f.write(l + '\n')
            for ev, tv, keys, cls in (new_rows[lang] + era_rows[lang] + demo_rows[lang]
                                       + gap[lang] + b14_rows[lang] + skin[lang]):
                f.write('%s\t%s\t%s\t%s\n' % (
                    ev.replace('\t', ' '), tv.replace('\t', ' '), keys, cls))
        print('写出 en-%s.tsv: +%d 行（保留 %d，gap %d，b14 %d，skin %d）' % (
            lang, len(new_rows[lang]) + len(era_rows[lang]) + len(demo_rows[lang])
            + len(gap[lang]) + len(b14_rows[lang]) + len(skin[lang]), len(keep),
            len(gap[lang]), len(b14_rows[lang]), len(skin[lang])))

    # zh era+demo 行追加（era=Gasp! 类+demo=㉙ 批，其余不动）
    zh_extra = era_rows['zh_CN'] + demo_rows['zh_CN'] + b14_rows['zh_CN'] + skin['zh_CN']
    if zh_extra:
        p = os.path.join(REPO, 'dicts', 'en-zh_CN.tsv')
        with io.open(p, encoding='utf-8') as f:
            lines = f.read().splitlines()
        keep = [l for l in lines[1:] if not any(m in l for m in MARKS)]
        with io.open(p, 'w', encoding='utf-8', newline='\n') as f:
            f.write(lines[0] + '\n')
            for l in keep:
                f.write(l + '\n')
            for ev, tv, keys, cls in zh_extra:
                f.write('%s\t%s\t%s\t%s\n' % (ev, tv, keys, cls))
        print('zh_CN: +%d era+demo+skin 行' % len(zh_extra))

    # zh_TW/lzh：本批仅 skinface 行（逐行保行尾追写，lzh=CRLF 史形禁整文件重写）
    for lang in ('zh_TW', 'lzh'):
        p = os.path.join(REPO, 'dicts', 'en-%s.tsv' % lang)
        face_append_rows(p, skin[lang])
        print('%s: +%d skinface 行' % (lang, len(skin[lang])))

    # Z2 待译清单
    with io.open(os.path.join(REPO, 'out', 'tmp', 'hc-z2.md'), 'w',
                 encoding='utf-8', newline='\n') as f:
        f.write('# 硬编码轨 Z2 待译清单（案卷㉗）\n\n')
        f.write('值桥失败面（en / zh 参考 / 面 / 语 / 因）：\n\n')
        for en, zh_val, face, src, lang, why in z2_pending:
            f.write('- `%s` | zh=%s | %s | %s | %s\n' % (en, zh_val, face, lang, why))
    report += ['', '## 计数', '',
               '- 值桥入行: %d | Z2 入行: %d | UNTRA: %d | 待译缺口: %d' % (n_bridge, n_z2, n_untra, n_noz2),
               '- Z2 待译清单: out/tmp/hc-z2.md（%d 条）' % len(z2_pending), '']
    with io.open(os.path.join(REPO, 'out', 'tmp', 'hc-backfill.md'), 'w',
                 encoding='utf-8', newline='\n') as f:
        f.write('\n'.join(report))
    print('账目: 值桥=%d Z2=%d UNTRA=%d 待译=%d' % (n_bridge, n_z2, n_untra, n_noz2))
    return 0


if __name__ == '__main__':
    sys.exit(main())
