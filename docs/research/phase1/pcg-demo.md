# 案卷㉙ · PCG demo 缺键面批（并入 v0.2.1，2026-12-11）

b1.3-pcgamer_demo（PC Gamer 促销试玩件）：全硬编码零 lang 键=纯 Z2 自译轨专批。
工具腿=`hardcoded_backfill.py` 新增 `DEMO_TABLE`/`DEMO_BRIDGE` + 标记
`curated:demo-z2`（自污染门 MARKS 同步，zh 输入面回读隔离+幂等剥行）。

## 一、输入账

- 钓源=demo 局 misslog 全钓 **6062** 条：`Time remaining` 变体 6000=SEG 规则1
  （colonInKey）一行覆盖（L10n.java L344-360）；基串 **62**（`out/tmp/demo-miss-list.txt`）。
- 证据级：实 jar 常量池全扫（`out/tmp/demo_jar_str.py`，已修 u2 长度前缀）×
  misslog 活跑行号双对榫；26.4 九语 `demo.*` 官方值 dump=
  `out/tmp/demo_ladder_dump.py`（语义桥注记供给）。

## 二、裁决账（62 = 53 入表 + 9 DNT）

DNT 九枚：

| 串 | 判据 |
|---|---|
| `http://www.minecraftwiki.net/` / `http://www.pcgamer.com?s=minecraft` | URL 族既有政策 |
| `2` / `3` / `4` / `12` | 数字碎片（拆行残段，无独立语义） |
| `/ PC Gamer` | 标题水印 |
| `Minecraft Demo (PC Gamer)` | **用户裁定**=左上角版本串，DNT-brand ⑲先例续账 |
| `PC Gamer Demo!` | **用户裁定**=标题闪烁标语，splash 族 DNT 既有政策（missingno 案同制） |

入表 53 基串（三轮裁定收口 55→54→53）：日 toast×5+第6天族、购面弹窗族、
帮助连读族（拆行照㉗ OOM 先例逐语重拆、上下行连读成句；
`  is randomly…` 行首双空格=游戏缩进保形）、世界列表钮×2、宝箱弹窗族等。
语义桥注记 7 枚=`DEMO_BRIDGE`（demo.remainingTime/help.buy/help.later/
help.movementShort/movementMouse/inventory/demoExpired，26.4 官方值借用面）。

## 三、截形案（新收机制，实锤）

- demo jar 常量池为**全形**（`cf.class`→`tj.a[]`：`Have some stuff!`/`p.s. Right click`，
  javap 对榫），绘制路按盒宽**裁尾再过钩**→活局只见 `Have some stuff`/`p.s. Right clic`
  （旧局 MISS×2 实锤）。
- 处置：点集钉当前窗宽截形 2 行入表（译文取全形值，标点面差=装饰）；
  **通用面（任意前缀截形）挂账**=钩前缀-fit 腿，下版议。

## 四、SEG 活证

`Time remaining: 0:00` SEG=55616 ✓（规则1 colonInKey；键=带冒号 `Time remaining:`，
zh 值=`剩余时间:` 半角冒号 Game Mode: 先例）。

## 五、账面

- 入表行=53 基串 + 截形 2 + SEG 1 = **56 行/典**（九语全列，zh_TW 除外=硬编码轨
  既有挂账，era 批同制）。
- 定账 entries：zh **947** / fr **821** / de **824** / es **833** / pt **833** /
  ru **848** / ja **845** / ko **847** / th **834**（各 +56）；zh_TW 891 未动。
- unifont 134 页/34253 字形不变；fat jar 重建 BUILD-OK；烟雾四组+TW
  **ALL-SMOKE-PASS**（最终 56 行态复跑，2026-12-11）。
- 全典 grep `PC Gamer` 零命中（DNT 两枚不在任何典面，仅注记留痕）。

## 六、活测

- 旧局（裁决中态包，entries=947 含 DNT 两枚）：
  `out/phase1/live/misslog-b13pcgamerdemo-zh.txt`——HIT 面 17 distinct 全对榫
  （含 DNT 两枚当时在场 HIT）；MISS distinct=3（截形×2+`/ PC Gamer` 水印）；SEG×1 ✓。
- 泰语局（同批注入收口验证）：`misslog-b173-th.txt` entries=833/`glyph=on`/
  零 DISABLED ✓。
- **最终包复验局（diag=on，pid=20124 code=0）**：`PC Gamer Demo!` 转 **MISS 透传** ✓
  （distinct-miss=11 全 DNT=标语+键位字母×10）；SEG×11 续绿 ✓；版本串本局未达钩
  （新局标题屏驻留短，与旧局 HIT 账不矛盾，DNT 典面零行已由 grep 全扫实证）。
- **字缺活弹案（用户点名）**：旧包选项屏 5 页缺字=**页级粒度**
  （缺字 音/静@0x97、视@0x89、鼠@0x9F、难@0x96、按/控@0x63；同屏 键@0x95、
  转@0x8F、频/项@0x98 在场——非位置截形、非翻译腿，`按键控制…`→`键制…`
  跳字实锤）。最终包 diag 活证五页 `glyph-page=99/137/150/151/159` 全加载成功+
  用户实屏无缺字=**销账**。根因账面=旧包（22:5x 态）字形供给面缺页——旧 jar 已被
  23:17 重建覆盖无法静态复现，活证即终证。**教训入账**：复验局必须对榫
  jar 构建时间戳≥典面/资源重放时间戳，废包活测只作裁决输入不作收口证据。
- 截形×2/`to open!` 复验局未达（宝箱弹窗未开）→ 截形行 HIT 活验**留挂**。

## 七、挂账（禁静默销账）

- 钩前缀-fit 腿（任意窗宽截形通用面，§三）。
- zh_TW 硬编码轨面（era/demo 两批同缺，既有账）。
- Z2 自译面母语者复核（长期账，demo 53 串全 Z2 入此账）。
- 截形×2/`to open!` HIT 活验（复验局未达弹窗，§六）。
