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
MARKS = ('curated:hardcoded-backfill', 'curated:hardcoded-z2', 'curated:era-backfill')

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
    Z2_TABLE[_k] = {l: _vs[i] for i, l in enumerate(LANGS)}

# era-drift 钮题回填（zh 典同缺，8 面同补；全梯无 "Gasp!" 值=纯自译）
ERA_TABLE = {
    'Gasp!': {
        'zh_CN': '喘口气！', 'fr_FR': 'Ouah !', 'de_DE': 'Keuchen!', 'es_ES': '¡Vaya!',
        'pt_BR': 'Uau!', 'ru_RU': 'Ох!', 'ja_JP': 'ハッ！', 'ko_KR': '헉!'},
}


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
            if len(parts) >= 4 and 'hardcoded:' in parts[2]:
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
            if en in Z2_TABLE and lang in Z2_TABLE[en]:
                tv = Z2_TABLE[en][lang]
                new_rows[lang].append((en, tv, '%s[curated:hardcoded-z2,案卷㉗]' % face, 'OK'))
                n_z2 += 1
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
                    new_rows[lang].append((en, tv, '%s[curated:hardcoded-backfill,%s@%s,案卷㉗]'
                                           % (face, anchor, lv), 'OK'))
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
        if tv and 'Mojang AB' in tv:
            sv = tv.replace('Mojang AB', 'Mojang Specifications')
            new_rows[lang].append((SPEC_EN, sv,
                'hardcoded:标题屏版权行[curated:hardcoded-backfill,title.credits@%s+AB-swap,案卷㉗]' % lv, 'OK'))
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

    # 写盘：剥旧 MARKS 行 + 追加新行（含 era）
    for lang in LANGS:
        p = os.path.join(REPO, 'dicts', 'en-%s.tsv' % lang)
        with io.open(p, encoding='utf-8') as f:
            lines = f.read().splitlines()
        header, keep = lines[0], [l for l in lines[1:]
                                  if not any(m in l for m in MARKS)]
        # 同 en 值旧行去重（backfill 行覆盖派生/回填同键面）
        new_ens = {r[0] for r in new_rows[lang] + era_rows[lang]}
        keep = [l for l in keep if l.split('\t')[0] not in new_ens]
        with io.open(p, 'w', encoding='utf-8', newline='\n') as f:
            f.write(header + '\n')
            for l in keep:
                f.write(l + '\n')
            for ev, tv, keys, cls in new_rows[lang] + era_rows[lang]:
                f.write('%s\t%s\t%s\t%s\n' % (
                    ev.replace('\t', ' '), tv.replace('\t', ' '), keys, cls))
        print('写出 en-%s.tsv: +%d 行（保留 %d）' % (lang, len(new_rows[lang]) + len(era_rows[lang]), len(keep)))

    # zh era 行追加（仅 Gasp! 类，不动其余）
    if era_rows['zh_CN']:
        p = os.path.join(REPO, 'dicts', 'en-zh_CN.tsv')
        with io.open(p, encoding='utf-8') as f:
            lines = f.read().splitlines()
        keep = [l for l in lines[1:] if not any(m in l for m in MARKS)]
        with io.open(p, 'w', encoding='utf-8', newline='\n') as f:
            f.write(lines[0] + '\n')
            for l in keep:
                f.write(l + '\n')
            for ev, tv, keys, cls in era_rows['zh_CN']:
                f.write('%s\t%s\t%s\t%s\n' % (ev, tv, keys, cls))
        print('zh_CN: +%d era 行' % len(era_rows['zh_CN']))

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
