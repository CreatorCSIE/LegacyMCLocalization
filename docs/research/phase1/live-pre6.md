# 案卷⑩ pre6 活跑批：三腿修复 + ③硬编码面实收（Phase 1 · 活跑批，部分挂起）

> 判决对象：案卷⑨挂账"③硬编码面靠活跑 miss-log 顺带收"的首次执行；GlyphEngine backport 跨代绑定（b1.7.3 外第二代）。
> 批状态：**pre6 两局收口（2026-12-06）；rc1 局与 run3 实屏复验挂起（用户拍板"先停活测"）**。
> 工具链：AtticCLI `launch --version b1.9-pre6 --java <JDK8 全路径>` + `-javaagent:l10n-agent.jar=dict=...,log=...,mode=zh` + `-Xbootclasspath/a:<out>\phase1\res\l10n-glyph-res.jar`（复跑脚本 `out/phase1/live/run-live.ps1`，gitignore 区）。

## 一、跨代绑定活证

`L10N|FR|mf|profile=beta-§|draw=a/b|width=a|split=a|glyph=tex:a,buf:f,base:e,widths:d,charset:vf.a,uploader:ye.a` + `glyph-bind=mf`——形状指纹与字形 backport 在 pre6 全自动命中（字母与 verscan/④ 卷预测对榫），页上传正常、零崩溃。H1/字形层跨代命题由 b1.7.3 独证扩到 pre6 双证。

## 二、miss-log 差集：255→114 与三腿修复

run1（764 词典）distinct-miss 255，定性三类：

| 类 | 实例 | 修复 |
|---|---|---|
| **§ 前导码面**（~90 行） | pre4+ tooltip 名行带色码直绘 `§fSugar`/`§bMusic Disc`/`§dGolden Apple`，词典键=裸名 | hook 剥前导 §X 序列重查、命中回贴前缀；芯已译=透传（幂等） |
| **冒号 label 面** | `Game Mode: Creative`/`Generate Structures: ON`/`World Type: Normal`——词典键自身含冒号（`Game Mode:`），R1 取无冒号 label 查不到 | R1 补 `label+":"` 变体；值已含冒号则直拼不重复 |
| **尾空格面** | `Must be converted! `（16k calls，pre6 实见带尾空格） | trim 重查、命中回填尾空格 |

run2（768 词典+三腿）复验：用户实屏确认四处中文化（创建世界三行/tooltip 名行/材质包默认描述/创造背包标题），MISS distinct **114**。剩余 114 全量定性=DNT 天然面（F3 调试数值、成就 toast 打字机前缀串、splash、用户世界名、唱片名 C418-*、按键名 SPACE/TAB/Button N）+ 本批新收 ③面（下节）。

**顺带钉出的幂等漏**（run2 实见）：译文+尾空格（成就描述 `摧毁树木直到跳出一个原木方块 `）二次过钩被误记 MISS——尾空格腿补 dictValues/SEG_OUTS 透传。烟雾扩至 13 断言（§剥/§码幂等/R1冒号/尾空格/尾空格幂等）全过。

## 三、③硬编码面实收（8 行 curated，词典 764→772）

miss-log 实见 + 字节码定位（全 jar 串扫+类身份核实）：

- **暂停菜单面换代实锤**：`Back to game`/`Save and quit to title`/`Game menu`（31851 calls）在 pre6 **lang 无键**——`kb.class`（GuiInGameMenu）硬编码直绘，且值系 b1.7.3 lang 值的小写变体（`Back to Game`→`Back to game`）。**b1.7.3 走 lang、b1.8+ 改硬编码**——键差集通道对这类面结构性失明（⑨ 卷判决的实证注脚）。zh 复用 1.1 官方同键值（回到游戏/保存并退回到标题画面）；`Game menu` 无官方 lang 对榫，借现代官方 zh=游戏菜单。
- **加载/保存腿**：`Saving chunks`/`Simulating world for a bit`（=menu.simulating 去 the 硬编码变体）/`Saving level..`（同族 Loading level=加载关卡 风格，尾两点保留）。
- **创造背包标题**：`Item selection`（4640 calls，`rd.class`=`/gui/allitems.png` 背景件）→物品选择。
- **材质包默认描述**：`The default look of Minecraft`→Minecraft 的默认材质（本带术语=材质，现代官方"外观"不采）。

## 四、成就面判决

- 全文 `Attack a tree until a block of wood pops out` **HIT**（tooltip 正常中文化）；用户所见"部分描述未译"=成就弹窗 **打字机动画**逐帧喂 substring（中英前缀串各 372 计数）——C4 编辑态同类，词典天然不可覆、终帧已中文化，DNT。
- `Requires 'Getting Wood'` 前置行=嵌套复合（`"Requires '" + 名 + "'"` 硬编码拼接），中文语序"需要『获得木头』"纯值替换无解——**归 Phase 2 translate 腿（与 pre3 postfix 同族）**。

## 五、1.1 zh 对照点判决（政策级，2026-12-06 用户拍板）

`半砂岩块n` 查实为 **1.1 官方 zh_CN.lang 自身笔误**（`tile.stoneSlab.sand.name=半砂岩块n`），且"半X块"系译法整体生硬——用户给出成熟译名基准：**砂岩台阶**。**判决：1.1 zh 对照的定位=只看键、不看翻译名**——键桥/UNTRANSLATED 判定继续用 1.1，译名权威=**成熟现代官方中文**（台阶系首例）。

首例落地：台阶族 6 行改 石台阶/砂岩台阶/木台阶/圆石台阶/砖台阶/石砖台阶（curated 注记入表）。

**对照点二轮定案（2026-12-06，26.x 主源+缺面回退）**：
- **主源=26.x `zh_cn.json`**（用户合集 26.x 目录）。index 归属经用户补全版本后定钉：**30=26.1/26.1.1、32=26.2、33=26.3-s1~s9 快照系、34=26.3（最新 release）、36=26.4-rc1（发布候选，json type 标 snapshot 但系 rc）**；34/36 zh_cn.json 同哈希（8803 键）=**RC 资产冻结常态**（不引入新内容只修 bug）。**稳定性实证：探针译例在 30/32/33/34/36 全代索引同值**（只增键不改值）——**复审批取 index 34=26.3 release 为主源**。
- **缺面回退梯（三轮修正版，2026-12-06 用户拍板）**：**1.11.2**（成就面最后裁定，合集 asset 1.11.json 在场 139KB）→ **1.9.4**（**喷溅药水命名译系的裁定源**——`喷溅型X药水` 方案在此定型；注意与内容引入期区分：喷溅酿造系 b1.9-pre4 入场，⑨卷已钉；合集 asset 1.9.json 在场 129KB；piston-meta `7f40b382…/1.9.4.json`）→ **1.7.10**（.minecraft asset 1.7.10.json 在场 68KB）→ **1.5.2**（源 A jar 内置 1220 键；piston-meta `b2c923ac…/1.5.2.json`）→ **1.2.5**（源 A jar 内置 737 键，台阶系首发；piston-meta `10d52c2d…/1.2.5.json`）。全梯离线可执行，piston-meta URL 作出处/补拉凭证。
- **翻案预告**：awkward 现代官方=**粗制的**（⑨卷"别扭的"按 1.1 lang 定夺将被翻案）；Stone Slab=**石头台阶**、Bricks Slab=**红砖台阶**（本批台阶 6 行中 2 行需再修）。
- 键桥工程：1.1 lang 键→现代扁平键（`tile.X.name`→`block/item.minecraft.<id>`）需映射层（era_corpus 逐版键表作桥）；1.13 为扁平化分界。
- 源系谱备查：1.0 jar 无 zh（1.1 首次内置）；1.1→1.5.2 jar 内置 `lang/zh_CN.lang`（1.2.5 已用"台阶"、1.4.7 修掉"半砂岩块n"笔误）；**13w16a（1.6.1 系）起 jar 只留 en_us、zh 交 asset**（wiki Java_Edition_1.6.1/13w16a 双页佐证）。
- 既典 672+ 行系 1.1 zh 值直搬，全典术语复审批=下一批（含映射层+对账+翻案面清单）。

## 六、挂起与欠账

| 项 | 状态 |
|---|---|
| 1.0.0-rc1 活跑 | **挂起**（用户拍板先停） |
| run3 实屏复验（暂停菜单 4 行+幂等修复） | **挂起**——烟雾已过，实屏欠 |
| i18n 对照点决策（1.1 zh 替代/混合源） | **已定案（§五）：1.1=键桥-only，译名=现代官方**；全典术语复审批=下一候选批 |
| `Requires 'X'` 面 + pre3 postfix 面 | Phase 2 translate 腿归口 |
| 打字机/编辑态 substring 面 | DNT 定案（C4 家族扩容：成就 toast 入列） |
