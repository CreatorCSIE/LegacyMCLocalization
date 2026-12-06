# 案卷⑮ ldc 全量机械铺开工具批（扩版序列第三阶 · 硬编码轨盲区治理落地）

> 判决对象：① ldc 全量静态枚举工具建成（AGENTS.md §6 结构性盲区"未建"→**已建**，本卷销账）；② 代表带 14 版常量池全扫账（unparsed=0 全量证据行）；③ G 族候选 212 × 活跑全史对榫（LIVE 仅 10/212=盲区实锤）+ 首轮分桶。
> 批状态：**工具+账目收口（2026-12-06）**；逐条裁决=裁决批挂账（§五）。
> 复跑：`python scripts/ldc_scan.py`（缺省代表带 14 版）→ `python scripts/ldc_agg.py`；权威桥源路径走本机未跟踪配置 `out/phase2/ldc-auth.cfg`（3 行=26.3 jar / 26.x index34 / objects 根，见 AGENTS.md 附录 A1，禁入库）。

## 一、工具设计（scripts/ldc_scan.py，stdlib-only）

与二阶前驱 era_corpus.py 的差异：**全量**（全部 .class 的全部 CONSTANT_String，非 GUI 族 javap 抽样）× **三向对账**（词典×本版 lang 值面×26.x 权威值桥）× **GUI 族近侧标记**。

- **抽取腿**：纯 Python 常量池解析（`class_strings`），未知 tag=显式计 unparsed **不静默吞**；14 版 **unparsed=0**（全量证据行，AGENTS.md §1）。
- **分类判据**（顺序即优先级）：

| kind | 判据 | 语义 |
|---|---|---|
| DICT | ∈词典 exact 键（与 L10n.init 同门：class 列 OK/SHADOW/空） | exact 腿已覆盖（过钩即译） |
| ZHOUT | =词典某 zh 值 | 译文输出面（幂等透传） |
| FRAG | 含 `%N$s/%s/%d` | 模板/拼接碎片（translate 腿账） |
| LANGVAL | =本版 en_US.lang 值（且不在词典） | lang 供给缺口账 |
| DNT:* | 启发式（键引用/路径/URL/描述符/字符表/hex/内部 id/驼峰/正则/纯格式码…，era_corpus 续卷收紧） | 噪声面，分桶可复核 |
| CAND | 其余人读串 | 硬编码候选，待裁决 |

- **GUI 族锚点法**：beta 带="Game menu" 类→super 链上溯根基→BFS 后代（b 带 38~44 类，与案卷② 族账同量级）；Classic/Infdev 无该锚→回退="Generate new level" 锚类所在包全体（era_corpus 包前缀法定案续用）。
- **权威值桥**：26.3 jar `en_us.json` × index34 `zh_cn.json`（hash `a89aca01…`）同键对榫，**7915 条**；CAND/LANGVAL 行填 auth26 列。
- **聚合腿**（scripts/ldc_agg.py）：跨版 G 族 CAND 去重 × misslog **全史 16 枚** grep（MISS|SEG|TPL 段，§1 禁单局）。

## 二、代表带全量账（14 版，2026-12-06 复跑实锤）

```text
c0.30-c        class=181   unparsed=0 GUI族=16   strings=266   DICT=22  ZHOUT=0 FRAG=0 LANGVAL=0   DNT=129   CAND=115 (G=22,  auth 1)
inf-20100327   class=303   unparsed=0 GUI族=19   strings=765   DICT=53  ZHOUT=0 FRAG=0 LANGVAL=0   DNT=229   CAND=483 (G=124, auth 10)
a1.0.15        class=459   unparsed=0 GUI族=26   strings=856   DICT=83  ZHOUT=0 FRAG=0 LANGVAL=0   DNT=307   CAND=466 (G=34,  auth 12)
a1.2.6         class=527   unparsed=0 GUI族=28   strings=942   DICT=91  ZHOUT=0 FRAG=0 LANGVAL=0   DNT=351   CAND=500 (G=30,  auth 20)
b1.0           class=542   unparsed=0 GUI族=28   strings=1117  DICT=60  ZHOUT=0 FRAG=0 LANGVAL=0   DNT=576   CAND=481 (G=28,  auth 19)
b1.2_01        class=580   unparsed=0 GUI族=29   strings=1189  DICT=63  ZHOUT=0 FRAG=0 LANGVAL=0   DNT=630   CAND=496 (G=27,  auth 19)
b1.5_01        class=711   unparsed=0 GUI族=37   strings=1475  DICT=61  ZHOUT=0 FRAG=0 LANGVAL=0   DNT=816   CAND=598 (G=20,  auth 19)
b1.6.6         class=738   unparsed=0 GUI族=38   strings=1516  DICT=61  ZHOUT=0 FRAG=0 LANGVAL=0   DNT=842   CAND=613 (G=30,  auth 21)
b1.7.3         class=747   unparsed=0 GUI族=38   strings=1532  DICT=62  ZHOUT=0 FRAG=0 LANGVAL=0   DNT=857   CAND=613 (G=30,  auth 21)
b1.8.1         class=881   unparsed=0 GUI族=41   strings=1699  DICT=67  ZHOUT=0 FRAG=0 LANGVAL=0   DNT=998   CAND=634 (G=35,  auth 22)
b1.9-pre1      class=932   unparsed=0 GUI族=41   strings=1756  DICT=69  ZHOUT=0 FRAG=0 LANGVAL=0   DNT=1045  CAND=642 (G=35,  auth 23)
b1.9-pre6      class=1005  unparsed=0 GUI族=44   strings=2074  DICT=69  ZHOUT=0 FRAG=0 LANGVAL=2   DNT=1323  CAND=680 (G=39,  auth 23)
1.0.0-rc1      class=1005  unparsed=0 GUI族=44   strings=2086  DICT=69  ZHOUT=0 FRAG=0 LANGVAL=2   DNT=1335  CAND=680 (G=39,  auth 23)
1.0.0          class=999   unparsed=0 GUI族=44   strings=2077  DICT=69  ZHOUT=0 FRAG=0 LANGVAL=2   DNT=1333  CAND=673 (G=39,  auth 23)
```

- **LANGVAL≈0 定性**：pre6+ 仅 `X`/`III` 两枚（罗马数字=附魔等级/序号面，天然 DNT）——**lang 值在字节码无重复硬编码**，与案卷⑨ 键差集账吻合，非漏抓（证据行=本版 lang 值集×常量池集交，逐版全扫）。
- **DICT 62~91**：字节码硬编码且已在词典的面（`Game menu` 案卷① 立项样本=b1.7.3 DICT 实锤）——派生词典对硬编码轨的既有覆盖基线。
- **FRAG=0**：beta 带字节码无 `%` 格式化串（模板全在 lang 侧，案卷⑭ 时序律吻合）。

## 三、G 族 212 候选：盲区实锤 + 首轮分桶

聚合账：**G-CAND distinct=212；misslog 全史 16 枚对榫 LIVE=仅 10；fresh=202**——活跑从未见过的硬编码面占 95%，AGENTS.md §6"硬编码面漏抓是系统行为、活跑是该面唯一完备 oracle"由本批**工具补全**（静态枚举首次可穷尽）。

| 桶 | 规模 | 代表串 | 判向（裁决批确认制） |
|---|---|---|---|
| splash 族（Classic/Infdev 硬编码） | ~150 | `100% pure!` `As seen on TV!` 全带 | **DNT 既有政策**（DNT 层"splash 全族"），逐条免复核 |
| 版本水印族 | ~22 | `Minecraft Beta 1.7.3` `Minecraft Alpha v1.2.6 (` `… Unlicensed Copy :(` | 判向 DNT（版本标识面；水印串已有 LIVE MISS 账=过钩实锤，裁决批终判） |
| **OOM 弹窗族** | ~10 | `Out of memory!`(auth=内存溢出！) `Allocated memory: ` `Used memory: ` `% (` `MB)` | **真译面**，Z2 预算；auth 桥命中走 §4 梯复核后入典 |
| **存档冲突弹窗族** | ~5 | `Level save conflict` `Minecraft detected a conflict…` `To prevent level corruption…` | 真译面 |
| 未授权弹窗族 | ~3 | `Purchase the game to be able` `to save your levels online.` | 真译面 |
| HUD/交互面 | ~15 | `Now playing: ` `Edit sign message:` `Seed: ` `Boss health` `Deleting world` `' will be lost forever!` `Single player` `Multi player` `Generate new level...` `Quit game` | 真译面（含 alpha/Classic 菜单族） |
| 彩蛋族 | ~7 | `Happy birthday, Notch!` `Merry X-mas!` `Notch <3 Ez!` | **DNT 既有政策**（"彩蛋串"） |
| 拼接/调试碎片 | ~15 | `.line1` `potion.potency.` `% of ` `: §e` `P: ` ` cm` ` km` | SEG/TPL 覆盖账或 DNT，逐条 |
| 版权行变体 | 3 版 | `Copyright Mojang Specifications. Do not distribute.` | 案卷⑫ rc1 版权行同形，梯复核后入典 |
| 星野文字画 | 5 行 | ` ** ** * **  * *   *   * * * * *    *` 等（a1.x `ct`/`dj` 类） | **To Verify**（疑标题屏像素文字画，裁决批取证） |
| 无名占位 | ~3 | `§8???` `§f> §e??? §f<` | 判向 DNT（无英文内容） |

**框题混入案（G≠绘面实锤首例）**：`Select world`×13 版=**窗口标题拼接件**（`Minecraft Beta 1.7.3 (` + `Select world` + `)`），不过绘制钩——GUI 族锚点=近侧标记非 draw 可达证明，分桶时须内容级复核。

## 四、输出侧验证（AGENTS.md §5：本批错了什么）

- **已修事故案**：FMT 规则初版过宽（把纯字母 a-f/k-o 串当格式码），吞真 UI `Alban`（语言名）/`flame` 类——修为"含 §/& 且剥码后空才判 fmt"重扫（b1.7.3 DNT 863→857）。教训入纪律：**DNT 启发是必要非充分，DNT 桶本身要抽目复核**（本批六桶全数人工过目）。
- **未修面（挂账见 §五）**：① non-G CAND（各版 ~450-600）未对账 TPL/SEG 腿覆盖（例：ItemPotion `Potion of ` 拼接面在 non-G CAND、案卷⑭ 腿已覆盖——静态枚举与运行时腿的覆盖差集未产账）；② 回退梯（1.11.2→1.2.5）未接入 auth 列，仅 26.x 值桥；③ 代表带外（dev/变体/b1.1 四枚缺件/1.0.0-rc2/b1.9-pre2~5）未扫；④ G 标记近侧性缺陷（框题案）。
- 通路证据=unparsed=0×14 版+桥 7915+聚合复跑对榫；正确性证据=§三 分桶人工过目+框题案反证。**未产账目前，本卷一切"判向"均非定案**。

## 五、挂账

| 项 | 去向 |
|---|---|
| 212 G 候选逐条裁决（入典/DNT/梯复核） | 裁决批 |
| non-G CAND × TPL/SEG 覆盖差集账 | 裁决批 |
| 星野文字画面取证（a1.x ct/dj） | 裁决批 |
| 回退梯接入 auth 列 | 裁决批（§4 口径） |
| 代表带外补扫（变体/缺件带） | 扩版序列续批 |
| AGENTS.md §6 "静态枚举工具未建" | **销账**（本批建成，盲区治理转入裁决账） |
