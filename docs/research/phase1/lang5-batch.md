# 案卷㉖ · Phase 2 首批五语派生批（fr/de/es/pt/ru，2026-12-10）

## 一、裁决账（用户定案）

- Phase 2 首批=五语（fr_FR/de_DE/es_ES/pt_BR/ru_RU），键桥法+§4 译名权威梯派生，
  复用 zh 全链（派生→tsv→unifont→jar→烟雾→活测）。
- **Mods 漂移回填**：b1.6~b1.7 标题屏字面 `Mods and Texture Packs` 不在 1.1 桥值面，
  按 `menu.mods` 梯值×五语回填各 1 行（curated 标记入 src_keys）。
- **btn-fit 裁决（本批新增机制）**：fr 活测实屏 `texturePack.openFolder` 按钮溢出
  （"Ouvrir le dossier des packs de textures" 估 222px > 200px 定宽按钮，用户实屏圈定）。
  裁=跨级裁定+值桥：**fr 取 1.2.5 级短式 "Dossier des textures"**（保 textures 语义，
  124px）；**es 取 26.4 值桥 "Abrir carpeta de paquetes"**（`pack.openFolder`，144px，
  梯内 1.2.5=1.5.2 同长文无短式）。de/pt/ru 该键 ≤200px 免裁。
- 活测日志命名=misslog-<版本>-<语言码>（㉕§六承接）。

## 二、派生账（生成=`python scripts/z1_derive_multi.py`，幂等可复跑）

桥=1.1 jar `lang/en_US.lang`（721 键）；值梯=26.4(index 36)→1.11.2→1.9.4→1.7.10→
1.5.2→1.2.5→1.1(梯底)。全量对账账目=[lang5-recon.md](../../../out/tmp/lang5-recon.md)
（AGENTS §3：梯级供给计数×五语全量，非抽样）。

| 语 | OK | UNTRA | AMB组 | PH | NO_SUPPLY | DNT | 词典行数 | entries(OK+回填) |
|---|---|---|---|---|---|---|---|---|
| fr_FR | 642 | 44 | 4 | 3 | 1 | 1 | 649 | 642 |
| de_DE | 644 | 43 | 5 | 3 | 1 | 1 | 652 | 644 |
| es_ES | 654 | 33 | 4 | 3 | 1 | 1 | 661 | 654 |
| pt_BR | 655 | 31 | 3 | 3 | 1 | 1 | 661 | 655 |
| ru_RU | 670 | 14 | 3 | 3 | 1 | 1 | 676 | 670 |

- OK 列已含回填行（派生原值 641/643/653/654/669 +1）。
- **entries 口径自纠**：agent banner `entries=`=**OK 行数**（非词典总行数）——fr 首局
  实弹 642=641+1 定案；此前预估表（651/660/660/675）系总行数口径，作废。
- NO_SUPPLY 唯一=`potion.potency.0`（全梯无键；其值本为空串，良性）。
- 供给主力=1.11.2 级（420~439），26.4 供 137~145；梯级源异常=无（五语对象全在场，
  recon「梯级源异常」节空账为证）。

## 三、curated 裁决行（固化在派生器 BTN_FIT/BACKFILL 表，复跑必重现）

- drift-backfill ×5：`Mods and Texture Packs` ← menu.mods 梯值现取
  （fr=Packs de textures / de=Texturpakete / es=Paquetes de texturas /
  pt=Pacotes de Textura / ru=Текстуры）。
- btn-fit ×2：见§一。证据腿：1.5.2 jar 实读=fr 长文出处；1.2.5 jar 实读=短式出处；
  26.4 index36 es 对象实读=`pack.openFolder='Abrir carpeta de paquetes'`
  （26.x 无 texturePack.openFolder/resourcePack.openFolder 键，folder 系全值扫实锤）。
- 静态溢出审计（en≤200px 而 target>200px，ASCII 6px/空格 4px 粗估）五语命中 53 行，
  但**定宽按钮约束面仅 texturePack.openFolder 一处**：其余为 drawSplitString 折行面
  （achievement.*.desc/demo.help.*/selectWorld.gameMode.*.line2）、全屏居中单行
  （death.*/connect.connecting）、按钮下小字（texturePack.folderInfo）——非缺陷。

## 四、UNTRANSLATED 判决（值==en，官方同词，不进词典=显示英文即正确）

- 计数：fr 44 / de 43 / es 33 / pt 31 / ru 14（recon 账目）。
- 代表案：fr `Options...`——梯面 fr 值==en（官方未译），活屏显示英文为**正确行为**，
  非缺账（de/es/pt/ru 有行：Optionen …/Opciones.../Opções.../Настройки...）。
  同案二批：ja `Advanced OpenGL`——26.4/1.11.2 无键、1.9.4 起 ja 官方值=英文原词
  （四级实读证据行），判 UNTRANSLATED，用户裁定维持（2026-12-10"不管他了"）。
  本批教训入账：截图判读须重读原件（㉕§六"页签条"幻觉案）。

## 五、码点账

- 七典并集 87 页（recon 码点节全列）；相对 zh 面新增页仅 **04**（俄文西里尔）。
- unifont 重打包 90 页/22989 字形（packer 页集=并集+既有冗余，ink-check PASS），
  七典入 jar（build.ps1 自动 glob `dicts/en-*.tsv`）。

## 六、活测五局记录（b1.7.3，run-live 实例旁注腿，全部 code=0）

| 局 | banner | 关键实屏 | 关局 misslog 判决 |
|---|---|---|---|
| fr（回填前） | 641 | Mods 显旧值→触发回填批 | 两疑点判决见㉕§六 |
| fr（btn-fit 后） | 642+force | `Open texture pack folder` HIT=短式上屏收口，用户圈定 | MISS 全已知账 |
| de | 644+force | Texturpakete/Optionen …/Texturenpaketordner öffnen 全过，用户圈定 | MISS 全已知账+`_` 噪声 |
| es（首局） | 654+force | 未达材质包页 | 账面干净（挂 btn-fit 行活验） |
| es（补跑） | 654+force | 材质包页三件套 HIT=Abrir carpeta de paquetes 实屏收口 | 销上挂 |
| pt | 655+force | Pacotes de Textura/Opções.../Abrir pasta 全过，用户圈定 | MISS 全已知账 |
| ru | 670+force | Tekstuры 回填行 HIT×27624，西里尔整页字形正常，用户圈定 | **挂账：材质包页未进**，`Открыть папку с текстурами`（估 156px）未实屏 |

- 五局 MISS 面同形账：splash（逐局随机）、物理键名字符（A/D/…/SPACE）、`_`（ping 占位）
  =良性；**版权行/标题版本行/`The default look of Minecraft` 原判"已知良性"自纠（ko 局点名）
  =实为硬编码轨零覆盖 MISS（zh 典 100 行 `hardcoded:` curated 腿多语未建）**，见§八挂账。
- force 态字形：变音（fr/de/es/pt）+西里尔（ru page 04）实屏全过；空格留守原生腿无粘连。

## 七、待裁决账（运行时不加载，英文原样通过，禁静默销账）

- **AMBIGUOUS 19 组**（fr4/de5/es4/pt3/ru3，词典行现值 `a | b` 并列）：
  高频面=`Fancy`（graphics 选项 vs 药水前缀性别形×五语）、`Wool`（块名 vs 白色变体）、
  `Normal`（ru 五键四形）、`Clay`/`Melon`（de/es 块 vs 物品）、`Painting`（fr）、
  death.mob/player 双键组（fr/de/pt）。裁决方向=按 src_keys 拆行（键级定向）或择一，
  挂二批后裁决批。
- **PLACEHOLDER-MISMATCH 3 键×5 语**：`selectWorld.deleteWarning`/`gameMode.changed`/
  `demo.day.6`——1.1 en 字面无占位符而梯值含 %s（en 串在运行时拼接名/键），
  需格式化面裁决（SEG/TPL 腿候选）。

## 八、输出侧验证（AGENTS §5）

- 通路证据：build OK+烟雾四组 exit=0+五局 banner entries 全对榫。
- 正确性证据：五局实屏圈形（用户）+misslog 逐局核账+btn-fit 行实弹 HIT×2（fr/es）。
- 本批输出错了什么：**fr 长文按钮溢出 1 处**（实屏发现→裁决→复验销账）；
  entries 预估口径错 1 处（总行数 vs OK 行，fr 实弹自纠）；es 首局圈形覆盖漏 1 页（补跑销）。
- 活测挂账：ru 材质包页（§六）；force 态 amp/quad 带实屏（㉕§五续挂，本批仍只 b1.7.3）。
- **结构缺口挂账（ko 局点名，用户裁=挂账先收活测）**：硬编码字节码轨×多语=零覆盖——
  zh 典 ~100 行 `hardcoded:` curated（⑩⑫⑬⑯⑰⑱⑲⑳㉑㉒ 建）未入七语面。
  补齐路径=值桥腿（注记含 lang 键者自动取梯值）+Z2 自译腿，**已收口=案卷㉗
  hardcoded-multi.md（2026-12-11，七语各 +115 行）**。
  连带面=成就 toast 拆行/打字机前缀串（drawSplitString 折行后逐段 MISS，
  zh 面=⑭ TPL 引擎裁决，多语 TPL 行未建）。
- **era-drift 钮题面挂账（ko 局新收）**：`Gasp!`（b1.7.3 成就 openInventory 钮题，
  jar 自 lang 时代形；1.1 桥同键已改名 "Taking Inventory"=桥不可达）。
  zh 全史 misslog 零命中实锤=zh 局未达成就 toast 面，**zh 典同缺此行**。
  修复路=key 级 curated 回填×8 面（梯值取 achievement.openInventory 时代级），入㉗。
