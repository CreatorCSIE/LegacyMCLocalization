# 案卷㉛ · 文言面批（lzh，v0.2.2 主腿）

> 2026-12-12。用户定案：v0.2.2=补文言这一 zh 语种（官方语码 `lzh`），译制主导权下放（"看你的了"）。
> 本批=供给审计→派生→Z2 自译→agent 接入→收口链全量对账。

## 一、供给面定账（单源面）

- **主源**=26.4 index 36 `minecraft/lang/lzh.json`：objects `fc/fc0ca0f62cda62ff108dc75d6f51bd8e1fee53d1`
  （git blob sha1），**513576B / sha256=`e615bf71d16f45da89ea7f96c006d110c6b776e314b573ea0ef7df108d54fdf6`
  / 8803 键**（=zh_cn 同数）。值=真文言繁体（獨戲/眾戲/置設/行囊/爆斃），非机翻白话。
- **回退梯全空**（否定判定证据行，`out/tmp/probe_lzh_ladder.py` 可复跑）：
  1.11.json / 1.9.json / 1.7.10.json index lang 面 `lzh*` 枚举=**ABSENT**；
  1.1 jar namelist `lzh*`=**ABSENT**（lzh ~1.19.4 才入官方语言表）。→ **单源面**，§4 回退梯不适用。
- **en_us 26.4 在 jar 不在 index**：值桥源=`26.4.jar` 内 `assets/minecraft/lang/en_us.json`。

## 二、三腿桥 + Z2 预算（供给审计 v2 定账）

zh 947 OK 基座 × 三腿（`scripts/lzh_derive.py`，审计蓝本 `out/tmp/lzh_coverage2.py`）：

| 腿 | 机制 | 枚数 |
|---|---|---|
| K 键桥直取 | zh 行 src_keys 剥 era 伪后缀/`[curated]` 尾 → lzh.json 同键有值 | 130（裁后） |
| M 机械改名 | `tile.X.name→block.minecraft.X`、`item.X.name→item.minecraft.X`、`entity.Mob.name→entity.minecraft.mob`（小写）、`potion.eff→effect.minecraft.camel转snake`、`enchantment.*→enchantment.minecraft.*` | 125 |
| V 值桥 | 26.4 en_us 全值扫（norm=压空白+NBSP）反查键 → lzh 该键有值 | 271（裁后） |
| C curated | V/K 误桥与占位尾剥裁定（§三） | 4 |
| Z2 自译 | 残差全量人工文言自译（`scripts/lzh-z2.tsv` 417 行，`curated:z2-lzh`） | **417** |

审计初账 K133/M125/V272=桥 530（56.0%）/Z2=417；C 表 4 枚从 K/V 划入，终账 130+125+271+4+417=**947**。
Z2 残差构成=现代面已删/改 ID 键族（texturePack.*、renderDistance.*、旧 alpha 多人屏、旧方块名、
achievement/stat 系、b1.x 双点形）+ 硬编码轨全族（Classic/Indev/Infdev/PCG demo/OOM 弹窗）。

## 三、curated 裁定表（4 枚，zh PH_FIX 同构先例）

- `will be lost forever! (A long time!)` / 短式：V 腿桥 `selectWorld.deleteWarning`=
  `「%s」世將永世消弭！（甚久！）` → **尾剥**（zh=将会永久失去! 同律），入 `tail-strip`。
- `Your game mode has been changed`：K 腿桥 `gameMode.changed`=`嬉遊之法既更以%s` → **短式剥 `以%s`**
  （zh=您的游戏模式已更改 同律），入 `gm-short`。
- `Save`：V 腿误桥 `key.keyboard.save`=`Save`（键位布局名，值==en）→ 硬编码文件对话框钮裁定=
  **存**（gui 钮系单字律：罷/畢/除/纂）。

## 四、译制文风规范（Z2 417 枚执行口径，文体锚=`out/tmp/lzh-style.md` 采样）

- **术语从主源词系**：世界=生界、选项=置設、标题屏=卷首、服务器=伺服器、单人/多人=獨戲/眾戲、
  材质包=資囊、工作台=製物案、附魔台=淬靈案、圆石=䃮、钻石系=金剛、TNT=灹藥、桶=鞾、成就=勳績、
  唱片播放=方奏、购买=賈、按…键=擊「X」鍵、物品栏=囊（解囊）。
- **药水名词定形=`X劑`**（26.x `item.minecraft.potion.effect.*` 实证：粗劑/力劑/瞬傷劑/水肺劑），
  喷溅=**中缀** `X噴劑`（力噴劑/抗火噴劑）→ agent 拼接腿扩 `劑` 后缀 + `噴` 中缀形（L10n.java ㉛注）。
  效果罗马字变体=`力 II` 形（官方 `potion.withAmplifier`=`%s %s` 同构）。
- **前缀族 32 枚定形**：单/双字文言形容词（凡/淡/渾/漫/樸/薄/粗/拙/脂/滑/雅/逸/濃/秀/媚/健/精/摯/
  熠/猛/穢/腥/烈/辛/噁/臭/清/俏…），独立行=形容词、复合行=`X劑`；`Splash`=噴。
- **点形保形律**（zh Z2 判例同构）：`...`/`..` 尾照抄不转 `⋯`（⋯ 仅官方既有值自带）；SEG 前缀标签
  半角冒号保形（`餘時:`/`存地:`）；全角冒号用于整句（`書生界之名：`）。
- **连读拆行族**（OOM/存档冲突/未授权/PCG demo）：逐行文言短句承接上句句法，拼读成句（㉙重拆制）。
- **DNT 族沿用**：URL（minecraft.net/PCGamer.com）/公司名（Mojang AB/Specifications）保真；
  版权行照 zh 判例译形（`© Mojang AB 慎毋分發。`）。

## 五、agent 面接入

- 词典打包/加载零改动（build.ps1 `en-*.tsv` glob + `lang=` 通用正则天然覆盖）。
- **uni 腿豁免**（L10n.java:192）：`lzh` 并入 zh 族默认不强制（繁体码点=zh_TW 同形制，实屏验收观感一致）；
  烟雾 banner 实证 `uni=native-ascii`。
- **药水拼接腿扩劑系**（L10n.java alias 派生 + 拼接返回值）：`劑` 后缀入 alias；splash 走中缀 `噴`。
  zh 两面 `Potion of *` 值零 `劑` 尾（撞面预检=空集），无回归风险。
- 烟雾扩面：`java/agent/test/…/SmokeLZH.java`（打包典 lang=lzh 直取：精确行/Z2 行/C 行/劑腿/
  II 保形/噴中缀/透传 7 例）。

## 六、账面与验证

- 新账面（class=OK）：**lzh 947**（=zh 基座满覆盖，无缺行）。
- 全量对账（`out/tmp/lzh_recon.py` 可复跑）：行数 947 ✓；桥腿 526 行 target==主源逐行复核
  **mismatch=0** ✓；Z2 417 行==表逐行对榫 **mismatch=0** ✓；典面 ≥0x80 码点全落 unifont hex
  源 **missing=0** ✓；自检（重复键/空值/值==en/占位对榫）**bad=0** ✓。
- 通路证据：unifont_pack **136 页/34765 字形**（+2 页/+512 字形，lzh 新码点）；BUILD-OK；
  ALL-SMOKE-PASS（含 SMOKE-LZH 7 例全 ok，entries=947）。
- 顺带销账（㉚§三挂账）：zh 行 `options.limitFramerate` 注记"梯值=1.7.10官方"**不实句已修**——
  复扫证据行（`out/tmp/probe_framerate*.py`）：1.11.2/1.9.4/1.7.10 zh .lang + 1.5.2/1.2.5 jar +
  26.4 index 全 **ABSENT**（26.4 仅异键 `options.framerateLimit`=最大帧率），注记改"梯值缺…值=自译"，
  值未动。
- **输出侧自问（§5 纪律）**：本批输出可能错在——①Z2 417 枚文言质量未经母语者复核（㉚ SAMEWORD 类
  lzh 面天然为零，CJ 判定=全译面，但**文体地道性**属长期 Z2 复核账）；②era 硬编码面（Indev 阶段串/
  Classic 菜单/PCG demo）为连读拆行，实屏分行对榫未活验；③藥水劑系拼接腿只有烟雾级证据。
  **活测挂账**：b1.x 药水悬停面（劑/噴/II）、alpha 多人公告屏连读、删世界警告短式、Indev/Classic
  菜单面、PCG demo 连读面——挂顺带活验，禁静默销账。

## 七、b1.4 静态补键批（同卷续账，2026-12-12 用户指令）

用户实屏（b1.4 crate 弹窗全英）+ 指令"静态补键（扫 b1.4），看情况自行翻译"。

- **扫描面**：`scripts/ldc_scan.py b1.4-1634`（bare b1.4.jar 不在语料库，b1.4 系四件全探）：
  class=635 strings=1310 CAND=515（G=17）。
- **入账 6 枚（九面同补）**=sv.class crate 弹窗：标题 `Steve Co. Supply Crate`、正文 word-wrap
  三碎片（`You need a Steve Co. Supply Crate Key to` / `open this. You can pick one up at the` /
  `Minecraft store.`——正文系**单词条常量**，`ox.a(String;IIII)`=split+宽度累加逐行回调 `ox.b`，
  钩点=(String,III)V 核 ⇒ 钩侧所见=wrap 碎片，精确形=用户截图行，`out/tmp/probe_wrap.py`+
  `cratecls/sv-javap.txt`+`ox-javap.txt` 取证）、钮 `Not now`/`Go to store`。
  表=`hardcoded_backfill.py B14_TABLE`（zh_CN+八语）+`scripts/lzh-z2.tsv` 6 行，注记
  `curated:b14-static`（入 MARKS 幂等门）。
- **用户裁定两条**：①`Steve Co.`=**Steve公司**（译词非保真品牌，zh/lzh 面落地）；
  ②`Happy birthday, Notch!/ez!`、`Merry X-mas!`、`Happy new year!`（ep 类 toast 常量）
  =**闪烁标语族 DNT**，不入账（missingno 案同制）。
- **不入账记账**：`Score: &e`（bp，b1.4 无可达分数字面）；F3 调试行（`Allocated memory: ` 等，
  infdev 局历史 MISS=调试面既有挂账制）；版本串 `Minecraft Beta 1.4 (`=DNT-version；`?` 大字符
  overlay=DNT 单字符；crateKey 物品名=jar lang 无键+常量池无独立串（1634 build 无供给面）。
  b1.4_01 起弹窗整体移除=面仅 b1.4/b1.4-1/b1.4-1634。
- **新账面**：zh **953** OK / lzh **953** / fr 923 de 924 es 939 pt 939 ru 954 ja 951 ko 953
  th 940（各 +6）；zh_TW 890 不动（TW 面滞后既有挂账）。unifont 136 页/34765 字形**无新增码点**
  （crate 诸字全落既有页）；BUILD-OK+ALL-SMOKE-PASS（entries=953）。
- **工程教训（入戒律）**：`hardcoded_backfill.py` 复跑**非幂等回归**——`build_gap_rows` 以剥前
  文件视图判"已在面"，二次运行 gap 全跳=0 且写盘剥旧 MARKS 行 ⇒ ㉚ gapface 面一度丢失。
  已修：face 视图构造同构剥 MARKS（脚本内注释钉死）。**复跑后 `gap 97~101` 与 ㉚ 账对榫**为
  回归哨兵，后续批次必查此计数行。

## 八、b1.7.3 文言活测收账（2026-12-12，用户裁定通过）

- 构件=**v0.2.2 发布件 e97f75d1**（CI 权威构建，非本地陈旧类 jar）；`run-live.ps1 b1.7.3 -Lang lzh`
  （tag 分流 bug 已修：lzh 含 zh 子串曾误撞 -zh 账）。
- 终账：calls=5.62M / **distinct-miss=2/2 全设计内 DNT**（`Full of stars!` splash、
  `Minecraft Beta 1.7.3` 版本串）；distinct-hit=15（标题屏族+置設屏族+**材质包屏 Z2 面全族**
  +版权行——勘：版权行系典面有行非 DNT，§六前注口径笔误）；SEG=5 形全中
  （Difficulty:/Invert Mouse:/Music:/Sensitivity:/Sound: 标签腿+值腿）；tpl=0 无误触。
- **挂账清账（用户口头裁定"通过，不用再测了"，显式非静默）**：建界屏连读/药水悬停劑·噴·力 II/
  附魔/死亡屏/方奏 SEG/多人屏六面不再补活测；账面=静态对账+烟雾+本局实屏三证。
- **同批 v0.2.3 裁决入账**：uni 强制腿改** inclusion 制**——仅拉丁字母面（fr/de/es/pt）默认开，
  非拉丁面全默认 native-ascii（用户依据：官方 26.4 字体补面=拉丁字母，nonlatin_european.png）；
  `L10n.isLatinFace` 已落，clean 重建+ALL-SMOKE-PASS。
