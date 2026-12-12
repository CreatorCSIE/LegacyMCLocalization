# 案卷㉜ · v0.2.3 三批十面批（it/pl/nl/tr/vi/cs/sv/da/uk/el + uni 新规则 + zh_TW 旧债）

> 用户定案（2026-12-12）：v0.2.3=十语新增 + zh_TW 旧债回补 + uni 新规则
> （非拉丁字母面不启用强制 unifont——官方 26.4 字体补面=拉丁字母，
> nonlatin_european.png 取证）。本卷=批收口账。

## 一、管线（复跑序，全 stdlib/幂等）

1. `python scripts/z1_derive_multi.py` —— `LANGS5` 已扩至 18 面；键桥=1.1
   `en_US.lang`，值梯=26.4(index 36)→1.11.2→1.9.4→1.7.10→1.5.2→1.2.5→1.1。
   十面全梯在场（供给审计=lang_ladder.py 矩阵，前窗）；旧 index 码形差异由
   `load_index_level` 大小写不敏感匹配吸收。
2. `python scripts/hardcoded_backfill.py` —— 硬编码轨十九面重放；十面人工译
   单源=**`scripts/lang10_tables.py`**（改译一律走该表，禁手改 tsv）。
3. `python scripts/unifont_pack.py` —— 页集=全典 target 码点自动收（十面零缺页）。
4. `java/agent/build.ps1`（dicts/en-*.tsv glob 打包，无清单改动）→ smoke 六组。

## 二、本批代码裁定与修复

- **uni 新规则落码**（L10n.java `isLatinFace`）：拉丁面=fr/de/es/pt +
  it/pl/nl/tr/vi/cs/sv/da（12 面前缀判，默认 force）；非拉丁=zh 族/ru/ja/ko/th/
  uk/el（默认 native-ascii）。SmokeL10 逐面断言 uni 态（it..da=force、
  uk/el=native-ascii）。
- **Z2 缺列静默丢失盲区修复**（hardcoded_backfill）：`en in Z2_TABLE` 但缺该语列
  时原实现既不产行也不挂账（三批复跑前发现）→ 改为显式 pending 记账；
  修复后 pending 41→761，十面待译集完整=76 枚/面。
- **`_HC_*` 元组越界防护**：旧 7 元组×`enumerate(LANGS)` 扩 18 面必 IndexError
  → 按元组长度截断，十面复合钮/阶段串走 `lang10_tables.LABEL/VALUE/STAGE` 附表
  （_TH_* 先例同制）。
- **AMBIG 裁决入 `AMBIG_PICK`**（全局表仅触 AMBIG 面，旧面单值不受）：
  nl Grass=`tile.tallgrass.grass.name`（tallgrass.name@1.11.2 已漂 Hoog gras）；
  vi Rename=`selectWorld.rename`（Đổi tên，zh 重命名同制）；
  cs/el Hardcore=`options.difficulty.hardcore` 短式（zh 极限先例）；
  cs Boat=`item.boat.name`；el Iron Door=`tile.doorIron.name`（官方小写形）。
- **uk Specifications 版权行**：uk_UA=晚出场面，全梯无 "Mojang AB" 代形
  （26.4 已漂 Mojang Studios，逐层取证实证）→ Specifications 腿走
  Studios-swap 兜底（注记显式 `+Studios-swap,案卷㉜`）。
- **uk AB 行时代对齐（2026-12-12 活跑局用户改判，取代原"AB 行照 26.4 官方形"）**：
  b1.7.3 实屏见 `© Mojang Studios` 与公司名时代语义不符→值桥腿加
  **公司名 era 对齐**：en 源含 "Mojang AB" 而梯值漂 Studios → 换形回 AB
  （`Studios→AB,案卷㉜` 注记，与 Specifications 腿同制）。影响面全典扫描
  **仅 uk 2 行**（el 26.4 官方希值本身保 AB 形；旧八面逐字节不变，
  `git status` 实证）；jar 重建+烟雾六组复跑全绿。
- **GM_SHORT 十面扩列**（gameMode.changed 短式，zh 剥介词先例同制）。

## 三、全量对账账目（AGENTS §3；基准=zh_CN OK 953）

派生腿+硬编码腿复跑后（`git diff --numstat` 实证旧八面+zh_CN **逐字节不变**；
回归哨兵=旧面 gap 97~101 带内）：

| 面 | 典行数=OK | 缺 zh 基准 | 归因（UNTRA 同词 / SW-var 同词变体 / 其他） | 面独有 | 非OK |
|---|---|---|---|---|---|
| it_IT | 937 | 16 | 13 / 3 / **0** | 0 | 0 |
| pl_PL | 941 | 12 | 12 / 0 / **0** | 0 | 0 |
| nl_NL | 926 | 27 | 27 / 0 / **0** | 0 | 0 |
| tr_TR | 946 | 7 | 7 / 0 / **0** | 0 | 0 |
| vi_VN | 951 | 2 | 2 / 0 / **0** | 0 | 0 |
| cs_CZ | 949 | 4 | 4 / 0 / **0** | 0 | 0 |
| sv_SE | 931 | 23 | 20 / 3 / **0** | 1 (TNT) | 0 |
| da_DK | 925 | 28 | 28 / 0 / **0** | 0 | 0 |
| uk_UA | 953 | 1 | 1 / 0 / **0** | 1 (TNT) | 0 |
| el_GR | 964 | 0 | 0 / 0 / **0** | 11 (TNT+罗马数字 I–X 希形) | 0 |

- **缺面全量归因=同词透传制**（官方该语留英=UNTRA 不进典，hook miss 原样；
  SW-var=梯值==en 语根的强度变体，如 it Nausea II）——零真缺口。
- 面独有行=zh 面 UNTRA 而他语有译的合法超集（el 罗马数字=希腊字母形 I→Ι 类）。
- 硬编码轨账：Z2=1368（=76×18 面）| 值桥=684 | 待译=1（既有通配行，
  Specifications 由腿二覆盖非缺口）。
- unifont：139 页（TW 批 136+十面新带 3），十面码点页逐一核账零缺
  （el=03 带、vi=1E 带、uk=04 带并入 ru 先例）。
- 烟雾：六组全绿（beta-sj/amp-ej/dev31-bj/TW/LZH/L10×10 面 30 断言）。

## 四、输出侧自问（AGENTS §5：这批输出错了什么）

通路证据≠正确性证据。本批正确性证据现状：

1. ~~十面零活跑零实屏~~ **已补（2026-12-12 b1.7.3 十局活跑矩阵，见 §五销账注记）**
   ——派生值/自译值经游戏内渲染与语境核验，零真缺口；唯一改判=uk AB 行时代对齐（§二）。
2. demo 56 枚拆行连读=按行宽人工重拆——十局经 **demo 存档屏**（名称/日期串渲染
   正常），**in-world 计时串断行未逐屏核**（低风险，转 1.x 正式版活测顺带）。
3. ~~gapface 前缀公式…实屏挂账~~ **已销**：十局活跑药水悬停腿全过
   （uk `Чудове Зілля` 形、tr/nl/el 语序实屏合法）。
4. GM_SHORT/自译面值=译者判断，无 26.x 官方对应键时不保证官方译系一致。
5. 已知非缺陷记账：UNTRA 同词面（nl/da 27~28 枚最高）=官方留英，透传是
   正确行为不是缺面。

## 五、挂账（禁静默销账）

- ~~十面活跑/实屏矩阵（本卷 §四 1–3）~~ **已销账（2026-12-12 b1.7.3 活跑矩阵）**：
  十面逐局 run-live（dev 旁注腿）实屏全过——tr/vi/cs（变音符带+force 首验）、
  uk/el（native-ascii 出字+`Чудове Зілля` 词序+药水 II 希形交互）、
  it/pl/nl/sv/da（常规拉丁带）。misslog 全史汇总 **零真缺口**（MISS 并集=
  标题版本串/splash/Demo 存档名/单字母键位/`_` 已知噪声带），零 ERR；
  uni 态十局逐面=BANNER 对榫（force×8 + native-ascii×2）。
  活跑中改判一枚：**uk AB 行 Studios→AB 时代对齐**（见 §二，实屏复验通过）。
  残留：demo 连读断行=十局均经 demo 存档屏但**未逐屏核 in-world 计时串断行**
  （低风险带，转下批 1.x 正式版活测顺带）。
- el 罗马数字面（I–X 希形）与附魔屏罗马数字绘制腿的交互核验：b1.7.3 无附魔屏，
  本批实屏已覆盖**药水 II 后缀悬停腿**（用户 el 局过）；**附魔屏腿挂账**至
  1.0+ 正式版活测。
- uni 新规则对旧四语（fr/de/es/pt）行为不变=既有实屏结论沿用；
  ~~新八拉丁面 force 态首次实屏未做~~ **已销账**（上列十局矩阵）。
