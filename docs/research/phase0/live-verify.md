# 案卷④ 活体验证批（Phase 0 · 最小原型 javaagent 实跑）

> 判决对象：**H1 活体转正**（绘制入口命中真实调用流）、**H3 宽度腿活体**、**H4 实机复核**、QCL 三态桌面侧、shadow→真词典链路、⑤ 16 行矩阵执行。
> 取证纪律：实跑唯一事实源；agent 原型件入库 `java/agent/`，产物与截图落 `out/phase0/live/`（gitignore 区，案卷用相对指针）。
> 批状态：**完成（2026-12-05，含 M2b 返工批）**。M0/M1/M2(证伪→C2 重做)/M3(部分)/M4 全收口；欠账见文末。
> 语料：Attic 数据链 `%APPDATA%\.attic\versions\{b1.7.3, b1.9-pre6, 1.0.0-rc1}.jar`；JDK8 `1.8.0_202`；启动链 AtticCLI `launch --version <id> --jvm-arg ...`（第三方 agent 追加在 legacyfix 之后，顺序即所需）。

## 0. 环境事实修正（本批实测，立项背景勘误）

| 项 | 实测结论 |
|---|---|
| `--java` 参数 | **必须传 java.exe 全路径**；传 JDK 目录 = `spawn ... ENOENT`（exit -4058，首轮翻车实录 `out/phase0/live/stdout-b173-shadow.log` 前一版） |
| 多条 `-Xbootclasspath/a` | **叠加不互斥**（双 jar 双 marker 各 true）——本件 boot/a 遮蔽与 MCWorldAgent 既有 asm boot/a 条目共存成立 |
| AtticCLI classpath | 固定组装（游戏 jar 首位），CLI 无前置注入位——`-cp` 前置遮蔽语义虽真（§1-B）但**启动链不可达**，可用遮蔽通路=boot/a |
| b1.7.3 splash 资源 | `/title/splashes.txt`（非根路径；根 `splashes.txt` 不存在） |
| b1.7.3 font.txt | raw 202 字符；去 `#` 行拼接 **fp.a 实长 152（144 unique，8 重复）**——③卷"144 字符"系把 unique 数当长度；槽占用 32..183，**空槽 184..255=72**（非 111） |
| 缺省实例 jvmArgs | 已含 MCWorldAgent agent + asm boot/a（用户既有配置，未动）——本批顺带观察双 agent 共存零干扰 |

## 一、现象

Phase 0 静态五卷把 H1-H4 钉到"静态暂立/仿真成立"，全部欠一句"活体待④"。本批把最小原型 agent（具名包 `com.legacymc.l10n`，premain+ASM transformer，形状指纹禁字母锚）挂上远古 Minecraft 桌面直跑，回答四件事：

1. **遮蔽语义**（M0）：⑥ 只证 append"可见"；注入 jar 放前位时游戏能否拿到注入版 `/font/default.png`——决定 M2 通路。
2. **管线证明**（M1）：ASCII 影子表活跑——绘制入口是否命中真实调用流、宽度腿是否随译文宽移动、miss-log 能否冻结格式。
3. **中文上屏**（M2）：Beta/RC 带 jar 全族无 unicode 页（本批前已钉），中文必须字形手术进 8x8 槽——手术件能否被游戏实际消费。
4. **代际扩展**（M3）：同一形状指纹跨 pre6/RC1 自动命中与否 + ⑤ 16 行矩阵活体执行。

## 二、证据行（可复跑）

### A. M0 遮蔽语义探针（无头四通路）

复跑：`powershell -File java/agent/probe/run-m0.ps1` → `out/phase0/live/m0/results.txt`。锚类 `ji`（b1.7.3 字体链真实读取方），对照原版 size（default.png 3667B / sha1 前缀 `D8230210A62B`=③卷 Beta PNG 哈希；font.txt 252B）。

| 通路 | default.png | font.txt | 新路径件 | 判读 |
|---|---|---|---|---|
| A 对照 | ORIGINAL | ORIGINAL | MISS | 基线 |
| B `-cp` 前位注入 jar | **INJECTED-SHADOW** | **INJECTED-SHADOW** | HIT | 前位遮蔽=URLClassLoader 顺序语义，真 |
| C `appendToSystemClassLoaderSearch`（⑥通路） | ORIGINAL | ORIGINAL | HIT | **追加=可见不遮蔽**（后位败于游戏 jar 前位） |
| D `-Xbootclasspath/a` | **INJECTED-SHADOW** | **INJECTED-SHADOW** | HIT | **boot/a 遮蔽**（AppCL 资源查找父先委托 boot） |

→ **M0 判决**：遮蔽可行通路 = B/D；启动链可达 = **D**（`--jvm-arg "-Xbootclasspath/a:<resjar>"`，多条叠加已实测）。M2 走 boot/a，transformer 改读取点降为备选。

### B. M1 原型 agent 与 shadow 活跑（b1.7.3）

构建：`powershell -File java/agent/build.ps1` → `out/agent/l10n-agent.jar`（manifest：`Premain-Class: com.legacymc.l10n.L10nAgent` + `Can-Retransform-Classes` + `Boot-Class-Path: ../../java/agent/libs/asm-9.7.jar`——按 agent jar 位置相对解析 ASM，零拷贝自包含；重建复跑已验证）。织入=方法头插 `ALOAD 1 / INVOKESTATIC L10n.hook / ASTORE 1`（钩集=⑤ 冻结：`(String,III)V`×2 + `(String)I` + `(String,IIII)V`）。影子表 `dicts/shadow-en-en.tsv`（30 条 ASCII→ASCII，键=②卷实 jar 核对串）。

无头烟雾（`out/phase0/live/smoke-misslog.txt`）：`L10N|FR|sj|draw=a/b|width=a|split=a`——形状指纹（`[I` 字段+2×public`(String,III)V`+public`(String)I+`(String,IIIZ)V` 核+ldc `"0123456789abcdef"`）命中 sj，方法字母与 verscan 预测逐一对榫。查表语义：`Singleplayer→[SP]`、miss 原样、`null→null`、`""→""`。

**fail-open 实锤**（首版 ASM 不在位）：stderr 一行 `L10N|DISABLED@premain: java.lang.NoClassDefFoundError: org/objectweb/asm/ClassVisitor`，游戏照常跑纯英文——戒律活体成立。

活跑命令（stdout 落 `out/phase0/live/stdout-b173-shadow.log`）：

```powershell
node <AtticCLI> launch --version b1.7.3 --java "C:\Program Files\Java\jdk1.8.0_202\bin\java.exe" `
  --jvm-arg "-javaagent:<repo>\out\agent\l10n-agent.jar=dict=<repo>\dicts\shadow-en-en.tsv,log=<repo>\out\phase0\live\misslog-b173-shadow.txt,mode=shadow"
```

进程起、无 SecurityException（具名包硬约束兑现）、无崩溃；主菜单截图 `out/phase0/live/shot-b173-shadow-1.png`：按钮全部变 `[SP] [MP] [MODS] [OPT] [QUIT]`，**且居中线随影子宽移动**（短串居中于 200px 按钮——宽度腿活体证据）。

miss-log 终块（`out/phase0/live/misslog-b173-shadow.txt`，格式冻结）：

```text
L10N|BANNER|mode=shadow|dict=...shadow-en-en.tsv|entries=30|version=b1.7.3|java=1.8.0_202
L10N|FR|sj|draw=a/b|width=a|split=a
L10N|STAT|calls=4351872|hits=1813280|misses=1631952|distinct-hit=5|distinct-miss=3
L10N|HIT|362656|Singleplayer   （×5 按钮，各 2×帧数）
L10N|MISS|725312|Inspirational!
L10N|MISS|543984|Copyright Mojang AB. Do not distribute.
L10N|MISS|362656|Minecraft Beta 1.7.3
```

**调用流算术对账**（帧数 F=181,328，全部计数=整数倍）：每帧 24 calls = 5 按钮×(width 命中 + shadow 入口命中 + b 透传) + splash×4 + 版权×3 + 标题×2。→ ①每帧宽度腿被真实调用（命中含 width 腿）②阴影双绘幂等：b 收到已译 `[SP]`→词典值集透传（不记 miss 不双译）③miss 面=DNT 天然面（splash/版权/版本行）。

### C. M2 字形手术（b1.7.3 中文上屏）

工具 `java/agent/tools/FontSurgery.java`（JDK8 java.awt，可复跑）：

```powershell
javac -source 8 -target 8 -d out\phase0\live\m2-cls java\agent\tools\FontSurgery.java
java -Djava.awt.headless=true -cp out\phase0\live\m2-cls com.legacymc.l10n.tools.FontSurgery <b1.7.3.jar> dicts\en-zh_CN.tsv out\phase0\live\m2
```

- 词典 zh 值 CJK 去重 **735**，频率取前 **72**（=空槽数）；SimSun 8px 关抗锯齿+二值化进槽 184..255（`preview-dark.png` 目检：点阵结构可辨，墨量 32-51px/槽）。
- font.txt 追加 72 字符行（fp.a=152+72=224，CJK idx→slot=idx+32 自动落 184..255）；宽度=构造期像素扫描自洽（满格→adv=7→**9px/字，与 1.1 官方 CJK 同宽**）。
- 打包 `out/phase0/live/m2/l10n-font.jar`；无头复核 boot/a 遮蔽：default.png=2550B / font.txt=461B 均 **INJECTED-SHADOW**。
- **⚠️ 本路线判决已撤回（2026-12-05 用户目检）**：SimSun 8px 无内嵌位图，AWT outline 退化+二值化糊成一团，实机**乱码**（`shot-b173-zh-1-menu.png` 近看为白噪声块）。三层证伪：(a) **运行时 AWT 生成字形证伪**——8px CJK 必然糊；(b) **8x8 槽路线证伪**——8x8 CJK 先天不可读（16x16 才是中文点阵标准尺寸），与生成方法无关；(c) 正确字形源=**手工点阵资产**（见 C2）。本节其余算术/遮蔽复核/miss 面观察仍有效（值漂移、复合串点名与字形源无关）。

真词典活跑（命令同 B，`mode=zh,dict=en-zh_CN.tsv` + `--jvm-arg "-Xbootclasspath/a:...l10n-font.jar"`；stdout `stdout-b173-zh.log`）：**主菜单中文上屏** `shot-b173-zh-1-menu.png`——`单人游戏/多人游戏/选项.../退出游戏` 居中无歪、零崩溃；`Mods and Texture Packs` 原样英文（值漂移 miss）。

miss-log（`misslog-b173-zh.txt`，用户配合目检期间多屏导航后终块）：

```text
L10N|STAT|calls=1719439|hits=580234|misses=847895|distinct-hit=12|distinct-miss=10
HIT×12：Singleplayer/Multiplayer/Options.../Quit Game/Done/Options/Controls.../
        Select Texture Pack/(Place texture pack files here)/Open texture pack folder/...
MISS×10：Cogito ergo sum!(splash) | Copyright Mojang AB. Do not distribute. |
        Mods and Texture Packs(值漂移) | Minecraft Beta 1.7.3 |
        Music: OFF | Sound: 100% | Sensitivity: 100% | Difficulty: Normal |
        Invert Mouse: OFF | The default look of Minecraft
```

→ ⑤ §3.1 拼接复合串预言活体兑现：滑条行 `标签: 值` 复合串全 miss（5/10）；值漂移 Z2 样本 `Mods and Texture Packs` 点名（②卷翻案的 b1.7.3 侧实见）；H3 宽度塌缩症状（CJK 宽 0→居中钉中心点）在手术后**消失**——中文居中即宽度腿+字形层双活证。

### C2. M2b QCL 16x16 页机制桌面活证（主路线，替代 C1 被证伪的 8x8 槽路线）

**QCL 机制拆解**（`sj.class` 1383 行 javap 全量反汇编，`out/phase0/live/m2b/sj-verbose.txt`）：
- 索引=沿用原版 font.txt 槽域：绘制循环 `char→fp.a.indexOf→slot→虚拟码=slot+32`（≤4350）；虚拟码<256 走原版 default.png 显示列表，≥256 走 CJK 腿 `getCjkList(虚拟码)`→真码点→`glyphWidth[真码点]`（ctor 读 `/font/glyph_sizes.bin` 65536B，**1.1 nibble 编码 宽=(gw&15)+1**）→页=`char>>8` 按需 `loadCjkPage`（`Class.getResourceAsStream("/font/glyph_%02X.png")`，H4 通路同款）→显示列表缓存 `cjkLists[虚拟码]`。
- 资产：页 **256x256=16x16 格×16x16 像素**；font.txt stripped **4064 字符**（2026-12-05 复测修正——原记 4318 系把槽域理论上限（虚拟码≤4350−32）误当实测字数；脚本分布见 C5 表，~92% CJK 码点，无重映射层）；b 表 256→**4096**（ctor 按 glyph_sizes 预填 CJK 宽）。
- **字源归属更正（2026-12-05 像素 diff 实锤）**：QCL 222 页与 1.1 官方 `font/glyph_XX.png` **逐页像素一致（4px 采样全同）——QCL 系官方页整搬零重绘**。
- **渲染 scale 表述勘误（2026-12-05 Phase 1 全量反汇编实锤，`out/phase0/_work/qcl_sj_full.txt`）**：前文"QCL 按 16px 全尺寸画"**有误**。QCL `getCjkList` 实测 quad 高 **7.99 单位、UV 高 15.98 texel——与官方 mq 同为半 scale（8px）**。QCL 对官方 CJK 腿的真实改动=**glyphWidth nibble 左右裁边**：`u0=(ch%16)*16+(gw>>4)`、`w=(gw&15)+1-(gw>>4)-0.02f`、quad 宽 `w/2`、推进 `((gw&15)+1-(gw>>4))/2+1`——裁掉 16px 格内左右留白后按半 scale 画，M2b"中文清晰"的病灶解药是**裁边+紧凑推进**而非全尺寸。Phase 1 backport 按 QCL 实测几何抄（M2b 截图=用户验收基准）。官方"1.0/1.1 unicode 小糊"病根表述（半 scale 渲染 8px）维持。
- **测宽 `a(String)I`=纯原版形状**（§跳码+indexOf→b[slot+32]）→ 推论：本件双钩形状指纹对 QCL 补丁 FR 照样命中，词典钩与字体层**正交**。
- ctor 签名 `sj(kv,String,ji)` 与桌面原版同型（ji/fp/kv=桌面 verscan 实名，移动 LegacyAndroid 与桌面 beta 同名混淆）→ QCL sj.class 桌面**免适配**。

**遮蔽通路修正**（重要，⑥ 卷补账）：类遮蔽走 boot/a **跨 CL 断链**（boot 定义的 sj 看不见游戏域类/签名域冲突）、cp 前位撞 signer——最终走 **transformer 字节替换**（QclShadowAgent 把 sj.class 字节注入游戏 sj，定义于签名域内，两坑全绕）。**Transformer 顺序契约**：注册序=先 l10n 后 qcl → 倒序执行时 qcl 先换 sj 字节、l10n 再把钩织进 QCL 版字节——**第三方 agent 与本件共存时注册顺序即语义**，Phase 1 幂等层设计输入。资源（页/sizes/font.txt）仍走 boot/a（M0 已证）。

**活证结果**（`run-m2b.ps1` 复跑；QCL 资产=本地姊妹仓取证件，不入仓不分发）：
- 截图 `shot-b173-zh-4-menu.png`/`-options`/`-step*`：`单人游戏/多人游戏/选项.../退出游戏` **16x16 点阵清晰可读、居中无歪**；`Mods and Texture Packs` 英文留白=值漂移 miss 复证。
- **正交推论实锤**（`misslog-b173-zh4.txt`）：`L10N|FR|sj|draw=a/b|width=a|split=a`——形状指纹在 QCL 补丁版 sj 上照常命中；`STAT|calls=4615296|hits=2265452|distinct-hit=19|distinct-miss=17`。
- **字库覆盖率**：词典 zh 值 unique CJK **741**，QCL 字库覆盖 **725**，缺 **16**（`哞娴曜沖無煲燧疣蕨蠹阱骷髅` + 全角 `！，：`——正命中哞菇/骷髅/成就标点面）。缺字症状=indexOf<0 静默跳字（不崩）。

### C3. M2c 剥页编译器对比活测（字形层主路线产线验证，2026-12-05）

**假设先行证伪**：像素 diff 实测 QCL 222 页与 1.1 官方 `font/glyph_XX.png` **逐页全同**（4px 采样 same=222/diff=0）、`glyph_sizes.bin` **0/65536 字节差**——QCL 系官方件整搬零重绘。故 M2c 与 M2b 的活测差异被隔离到唯一变量：**字表组织方**（QCL 4064 字表 vs 剥页编译器自生成表）。

**剥页编译器**（`scripts/glyph_pack.py`，纯 stdlib 可复跑）：官方 jar 直抽页集+sizes（字节原样，产物只落本地 out/，不分发）+ **font.txt 自生成**=原版 144（去重）+补位 80 至 slot 224+词典驱动 CJK 1116（en-zh_CN/TW+shadow 值域 >255 去重，首 CJK slot=224 守卫过）。基表 b1.7.3↔1.1 逐字相同（152 stripped），无代际适配问题。

**活测**（`out/phase0/live/m2c/run-m2c.ps1`；渲染器暂借 QCL sj.class，Phase 1 换自制 backport 后本工具输出即成品资产侧）：主菜单 `单人游戏/多人游戏/选项.../退出游戏` 上屏，与 M2b 基准**逐字一致、居中无歪**（`shot-b173-zhc-menu.png`）；miss-log `misslog-b173-zhc.txt`。→ **剥页编译器产物可直接上产线**，字形层主路线（剥页+QCL 实测几何=半 scale 裁边，见 C2 勘误）从定案走到活证。

**首跑翻车与槽位纪律（重要补充，2026-12-05 同日返工）**：首版编译器对原版 152 字符做了**去重**（→144），活测出现 ASCII 全体**槽位 -1 移位**（水印 "Minecraft Beta 1.7.3"→"Mhmdbq`es Bds` 1.7.3"、版权行/Mods 按钮同症状；词典 HIT 的 CJK 全对——两腿解耦暴露病灶）。根因：**font.txt 的字符位置本身就是 default.png 格号**（`indexOf(char)+32`=显示列表号），原版表含 8 个重复字符（合法——`indexOf` 取首个，重复位是死格），**任何去重/重排=全表字模错位**。修复=原表层逐字节保序（`orig=152` 不碰），复跑水印/版权/Mods 按钮全部转正（`shot-b173-zhc-fixed.png`）。→ 产线纪律入档：**剥页编译器的原表层禁变换，CJK 追加层只能加在尾部**。

**工程教训（本批新钉）**：PS5 读无 BOM UTF-8 中文注释 .ps1 → 续节字节落 cp1252 未定义区成 C1 控制字符 → parser 断行错乱（param 默认值静默丢失、报错行号漂移）——**仓内 .ps1 注释一律 ASCII**（run-m2b 英文注释无恙即旁证）。

### C4. 编辑态复合串闪烁（用户活测发现，2026-12-05，miss-log 实锤）

**现象**：GuiCreateWorld 世界名输入框**失焦显示 `新的世界`、聚焦显示 `New World_`**——用户称"交替显示"。聚焦瞬间文字翻英文、失焦翻中文，闪烁。

**机制**（b1.7.3 GuiTextField 绘制腿）：聚焦态把光标当字符串拼接——`drawString(text + "_")` → 实见串变复合串 → 整串查表 MISS 原样通过。miss-log 铁证：`HIT|New World`(19164 帧，失焦原子串) vs `MISS|New World_`(38642 帧，聚焦拼接)。同族：`MISS|Will be saved in: New World`（提示行 label+value 拼接）、`MISS|Will be saved in: New Worl`（跟随输入逐字符+substring(0,31) 截断——**编辑中串无界，词典永远不可能整串覆盖**）。

**架构边界定案**：绘制期整串查表只覆盖**原子显示串**；编辑态/拼接态天然 miss。这不是 bug 是边界——但输入框是全游戏最高频控件，闪烁不可接受，Phase 1 必须解。

**对策 D（段译，活证驱动新增，并入⑤ A/B/C 拍板）**：整串 MISS 时做最长键段替换（词边界+最小段长门槛防误命中，如世界名 "The End"）。`New World_` → `新的世界_`（光标保留）；`Will be saved in: New World` → 段 `Will be saved in:`（Z3a 硬编码串，era_corpus 已采）+ `New World` 双命中 → 全中文。格式码天然安全（段替换仍在解析前）。风险=误命中与宽度腿一致性（段译结果须与宽度钩同算法，否则居中歪——H3 双钩联动约束）。

**交付拍板（2026-12-05 用户定案，已落产线）**：本闪烁面不靠 D 兜底，**直接砍键**——`selectWorld.newWorld` 入 z1_derive.py `DNT_KEYS`（值流向可编辑 GuiTextField 初值的键不进出品词典，两态一致显原文英文）。砍前核实零连带：全 lang 值恰为 "New World" 的键仅此一个（b1.7.3/1.1 双验），消费面常量池封闭枚举仅 GuiCreateWorld（fj/vt）的 `ro`=GuiTextField 初位（种子框初值 `""` 不经词典）。D 保留给静态拼接面（滑条 `Music: OFF`、提示行 `Will be saved in:`——现状恒显英文、无闪烁，属覆盖率问题非正确性问题）。**顺带新钉雷**：agent 词典装载器原不看 class 列，AMBIGUOUS 行值=`"A | B"` 拼接垃圾、PLACEHOLDER-MISMATCH 行含坏占位（`%1$饿死了`）共 4 行会进实表——已加门控（仅 OK/SHADOW 入典）并重建验证；泛化规则：**出品词典=class 过滤后子集，DNT 是其中键级一类**。

### C5. 字形层机制选型：1.1 原生 unicode 路 优于 QCL 槽表（用户拍板，2026-12-05）

**动因**：多语言覆盖面（1.1 lang=56 语 vs QCL 只中文）。本批三方字符分布实测（复跑=常量池/表扫描）：

| 件 | font.txt | 机制 |
|---|---|---|
| QCL cn_b173 | **4064 字符**（复测）：CJK 表意 3755 + 通用符号 123 + ASCII 94 + 拉丁 1-2 区 56 + CJK 标点/部首 21 + 全角/带圈 15；**希腊/西里尔/谚文音节/希伯来/阿拉伯/泰 = 0** | char→indexOf→**槽虚拟码**（≤4350，b 表 4096 上限）→真码点→页 |
| 1.1 官方 | **152**（纯拉丁） | CJK **不进 font.txt**：unicodeFlag→`a(char)` 直索引 glyph_sizes.bin[65536] + `char>>8` 按需页（⑤ §2.3/2.4 字节码已钉；R16 活体判据同款） |
| 页集 | 双方 222 页逐页全同（C3） | 页域=56 语全脚本域（03 希腊/04 西里尔/05 希伯来/06 阿拉伯/0E 泰/AC-D7 谚文在场） |

**判决**：QCL 的"只中文"两层成立——数据层：出品选集即中文族（分布表实测，其余脚本零字符）；机制层：槽域上限 4318 已被中文用掉 **94%**（4064），剩 ~254 槽——塞得进小脚本（西里尔 ~100），**塞不进日语汉字/谚文音节（千级）**，多语扩展结构性锁死；1.1 原生直码点机制无此预算（65536 直索引），天然多语。故字形层主路线定为 **backport 1.1 原生 unicode 路进 Beta/&-带**（Phase 1 自制渲染器目标形状），QCL 保留价值收窄为两项：全 16px 渲染修正（官方 quad 半 scale 病根，M2b 活证——backport 采同款）+ 共存检测面（H5）。

**工程红利**：①M2c 槽位错位雷类整体消失（CJK 不再进 font.txt，"原表层禁变换"纪律收缩到 152 拉丁层——本就不动）；②槽预算 4350/4096 上限消失；③glyph_pack.py 简化——CJK 追加层与 slot≥224 守卫可删，产物=原 font.txt 原样 + 222 页 + sizes（页/sizes 字节原样剥取不变）。**覆盖面天花板如实记录**：页域无 D8-DF（代理）/E0-F8（私用），非 BMP 不可达；阿/希 RTL  shaping 仍属 plan §7.7 限制，页在≠排版可用。

**扩展边界（QCL 依赖清零，2026-12-05 用户确认）**：全面扩展的天花板没有一项来自 QCL——**语言轴**：页集所有权归本件（`glyph_XX.png` 16×16 格公开格式，1.1 的 222 页只是起步资产，BMP 内任意脚本区可自制页追加进 boot/a 资源 jar；直码点索引天然覆盖 65536 全 BMP 域，无槽预算）；**版本轴**：代际扩展靠形状指纹+分代 profile（①④已建），QCL 只活在 cn_b173 一族，不构成路径上的门；**词典轴**：Z1-Z3 全自产（QCL sj.class 零 lang/翻译引用，C2+本批常量池扫描双证）。真实限制均与 QCL 无关：非 BMP（per-char 管线拆代理对，⑤ §3.4）、阿/希"页在≠排版可用"（plan §7.7 非目标）、&-带 char≥256 崩溃门控（⑤ §3.4）、1.1 缺页脚本需自制字模（缺页静默跳字）。**遗留 QCL 相关仅一条产品政策**（Phase 1 拍板，非架构约束）：检测到用户已装 QCL 时，复用其字形层（省资产但锁中文）vs 强制换本件 1.1 原生路（多语一致）——transformer 顺序契约 M2b 已活证，两态皆可实现。

**状态**：机制选型定案（静态+活证链完整）；backport 实现=Phase 1。⑤ §3.4 "&-代表手术"目标形状随之改为 65536 直索引（同 1.1 e[]），替代 QCL 256→4096 扩表方案。

### D. M3 代际扩展与矩阵

**b1.9-pre6 shadow**（`stdout-b19pre6-shadow.log` / `misslog-b19pre6-shadow.txt` / `shot-b19pre6-shadow-2.png`）：同一形状指纹**自动命中 `mf`**（`L10N|FR|mf|draw=a/b|width=a|split=a`）；主菜单 `[SP][MP][OPT][QUIT]` 上屏居中。miss 面代际漂移实锤：`Texture Packs`（pre6 按钮已改名，影子表只有 b1.7.3 形态→miss）、版权行带 `!`、版本串 `Minecraft Beta 1.9 Prerelease 6`。

**1.0.0-rc1**（AtticCLI 现场下载装成，`misslog-rc1-shadow.txt` / `shot-rc1-shadow-1.png`）：形状指纹命中 **`mf`（RC 带与 pre6 同字母同形态）**，4 按钮影子命中、miss 面同款（`Minecraft RC1`/`Texture Packs`/splash）。**注入面 RC 带活体转正**（verscan 卷未钉 rc1 字母表——本批活体顺带钉 FR=mf）。

**⑤ 16 行矩阵活体执行**（b1.7.3 为主；注入通路=splash 遮蔽 `/title/splashes.txt`，测试串 `§a你好§bWorld§` 经 boot/a 注入，真词典模式下 miss→透传→原版管线渲染；截图 `shot-b173-matrix-splash-2.png` + 放大 `shot-b173-matrix-splash-zoom2.png`）：

| # | 行 | 判 | 活体依据 |
|---|---|---|---|
| R1 | 空串三点 | **PASS** | 烟雾 `""→""` 不计数；全程零崩溃 |
| R2 | null | **PASS** | 烟雾 `hook(null)=null`（禁返 null 戒律兑现）；活跑零 NPE |
| R3 | `§a你好` 单码 | **PASS** | splash 绿段 CJK 上屏（zoom2 图绿色点阵字） |
| R4 | 多码+行尾孤§ | **PASS** | 前绿后水蓝；行尾 `§` 不显形（b1.7.3 跳过判据成立） |
| R5 | `§F`/`&e` 大写码 | SKIP | 未注入（需双 jar 对照；&-带本批未跑） |
| R6 | `§l§o§m§n` | SKIP | 未注入（静态⑤=钳 15 白） |
| R7 | `§k` 打乱 | SKIP | pre6 未注入 §k 串（b1.7.3 无 §k 静态已钉） |
| R8 | 模板实见体 | SKIP | 统计屏=1.1 面外；对策 A/B/C 未拍板 |
| R9 | 服务端 chat | SKIP | 未联机 |
| R10 | 中英混排 | **PASS** | `你好`+`World` 同行混排无跳变（同 splash 行） |
| R11 | 非 BMP/&-带门控 | SKIP | 未注入；&-带未跑（门控=Phase 1 设计项） |
| R12 | 超屏宽聊天腿 | SKIP | 未联机 |
| R13 | split 中文硬断 | SKIP | split 钩在场，miss-log 未见带词典键的 split 串（成就/无授权屏未触发到译面） |
| R14 | 阴影双绘幂等 | **PASS** | §2-B 算术对账：b 收已译串透传，每帧每串命中恰 2（width+a） |
| R15 | 拆行前替换 | SKIP | 同 R13（钩已就位，活体样本缺席） |
| R16 | 1.1 zh_CN 对照 | SKIP | 1.1=面外对照代，本批未跑 |

**通过率：6 PASS / 10 SKIP（逐行有因）/ 0 FAIL。**

### E. QCL 三态与共存观察

- 桌面侧 QCL 补丁件（`sj.class` 类资源）在本批三版 jar 中**不在场**（Attic 原始件）——Present 态未遇，三态检测逻辑未实现未验证。
- 顺带观察：**双 agent 共存零干扰**——缺省实例既有 MCWorldAgent agent（世界腿）+ 本件 agent（绘制腿）同挂三版，双方 transformer 各自命中各自面，本件 miss-log/HIT 面纯净、MCWorldAgent 正常退出（其 `log open failed` 系自身路径空格问题，与本件无关）。

## 三、判决

| 项 | 判决 | 状态变化 |
|---|---|---|
| **H1** | **活体 Confirmed**：形状指纹（禁字母锚）跨 b1.7.3/pre6/rc1 三代自动命中真实 FR（sj/mf/mf，字母与 verscan 对榫）；绘制入口拿完整串进真实调用流（miss-log 算术逐帧对账）；shadow 替换肉眼上屏 | 静态暂立 → **Confirmed（活体）** |
| **H3 宽度腿** | **活体 Confirmed**：width 钩每帧被真实调用（HIT 计数=2×帧=width+draw 双命中）；居中/按钮布局随译文宽移动（[SP] 居中截图）；b1.7.3 真词典模式中文居中不歪=font.txt+字形手术双要件闭环 | Proposed → **Confirmed（对策成立）** |
| **H4** | **实机复核**：boot/a 遮蔽通路活体 Confirmed（游戏字体加载实际消费注入 default.png+font.txt——中文上屏即证）；⑥ append 通路本件 agent 类实机可见（transformer+门面全程工作）；**Applet 形态仍欠** | Confirmed（桌面直跑）→ **Confirmed（实机，boot/a 遮蔽+append 类可见双路）** |
| QCL 三态桌面侧 | **Present 态已实证**（M2b：QCL sj.class 经 transformer 字节替换上桌面 b1.7.3，字体层工作、与本件词典钩正交零互扰）；Compatible/Verified 判定逻辑与"原版+QCL 预装件"场景仍欠 | To Verify → **🔶 Present 素材已获** |
| shadow→真词典链路 | **成立**：同一 agent 二进制仅换 dict/log/mode 参数即切真词典；字形手术件经 boot/a 注入即中文上屏——管线全链无断点 | 新钉 |
| miss-log 格式 | **冻结**：`BANNER/FR/STAT/HIT/MISS` 五段式（实见串+调用计数+版本标记 lf.version）；DNT 面（splash/版权/版本行）与值漂移、复合串在 miss 面天然点名 | 新钉 |
| 注入面 RC 带 | **活体转正**：rc1 装成跑成，FR=mf 与 pre6 同形态自动命中 | 新钉（verscan rc1 卷仍欠） |
| 字形手术（b1.7.3） | **C1 8x8 槽路线证伪**（用户目检乱码：AWT 运行时生成+8x8 CJK 先天不可读双重证伪）→ **C2 QCL 16x16 页机制活证成立**：sj.class 桌面免适配、transformer 字节替换遮蔽、中文清晰可读居中无歪；字库覆盖 725/741，缺 16 字静默跳字不崩 | 新钉（替代前判决） |
| 双钩×QCL 正交 | **实锤**：形状指纹命中 QCL 补丁版 sj（width/draw/split 三腿全中），词典层与字体层零互扰——共存架构的地基证据 | 新钉 |
| Transformer 顺序 | **契约级发现**：注册序决定织入序（后注册者先执行）——本件与第三方 agent 共存的顺序语义须进 Phase 1 幂等层设计 | 新钉 |
| 代际值漂移 | **活体实锤**：同键跨代异值（b1.7.3 `Mods and Texture Packs` ↔ pre6/rc1 `Texture Packs`）在 miss-log 两侧互补点名——绘制期查表天然吃到实见串，键表白名单必漏的现场版 | 新钉（②卷补强） |

## 四、置信级

| 论断 | 置信 | 依据 |
|---|---|---|
| H1/H3 活体判决 | **高** | 三版实跑 + 逐帧算术对账 + 截图双证；形状指纹三版一致命中且字母与静态卷对榫 |
| H4 boot/a 遮蔽实机 | **高** | 无头四通路矩阵 + 中文上屏（消费端实见） |
| miss-log 格式冻结 | **高** | 五段式全字段实见，计数可复算 |
| 矩阵 6 PASS | **中高** | R3/R4/R10 共用一次 splash 注入截图（旋转黄底+色段判读，放大图字素级）；R1/R2/R14 烟雾+算术双证 |
| 8x8 CJK 可读性 | **证伪**（撤回"点阵级"中置信判决） | 用户实机目检=乱码；根因 AWT 8px outline 退化+8x8 先天不可读；QCL 16x16 手工点阵为唯一活证通路 |
| M2b QCL 通路 | **高** | 反汇编全量拆解+活跑截图+miss-log 三腿命中计数；覆盖率算术可复算 |
| 双 agent 共存零干扰 | **中** | 三版各一次同挂观察，非受控实验 |

### 欠账

| 项 | 去向 |
|---|---|
| Classic/Infdev（&-带）活跑：AIOOBE 负向对照 + CJK 门控（R11）+ BetaCraft Classic 启动形态（applet vs 直跑，⑥ 遗留） | Phase 1 早期带批 |
| 矩阵 R5-R9/R11-R13/R15/R16（10 行）：§k/大写码/未知码视觉、chat 腿、split 腿活体样本、1.1 面外对照 | Phase 1 转正批随钩集扩展补跑 |
| QCL 桌面三态检测（Present/Compatible/Verified） | Phase 1 幂等层 |
| verscan `1.0.0-rc1.md` 卷（本批活体钉了 FR=mf，方法表未成卷） | verscan 续卷 |
| 字集供给策略：字库覆盖 725/741，缺 16 字（哞娴曜沖無煲燧疣蕨蠹阱骷髅+全角！，：）——**系官方页集自身缺口**（QCL 与官方逐页全同，剥 1.1 不自动补），补字走 Unifont 编译器或自制点阵 | 字形层设计批 |
| 拼接复合串对策（⑤ §3.1 已并入 D 段译兜底，A/B/C/D 四选项待拍板；闪烁面由 C4 DNT 砍键解决，静态拼接面=滑条 5 串/miss 面 10 条 覆盖率问题） | 词典层设计批 |
| 1.1 面外对照活跑（agent 在场应零必要动作） | 下批顺带 |

### 入库件索引（本批产物）

- `java/agent/src/com/legacymc/l10n/`：`L10nAgent.java`（premain）/`L10n.java`（门面+遥测+fail-open）/`FrTransformer.java`（形状指纹+插钩）
- `java/agent/build.ps1`；`java/agent/libs/asm-9.7.jar`（gitignore 挡 jar）
- `java/agent/tools/FontSurgery.java`（M2 字形手术）
- `java/agent/probe/ShadowProbeMain.java` + `run-m0.ps1`（M0 遮蔽矩阵）
- `dicts/shadow-en-en.tsv`（影子表 30 条）
- 证据原件（gitignore 区）：`out/phase0/live/{m0/results.txt, smoke-misslog.txt, misslog-b173-shadow.txt, misslog-b173-zh.txt, misslog-b19pre6-shadow.txt, misslog-rc1-shadow.txt, misslog-b173-matrix.txt, shot-*.png, m2/, m3/, stdout-*.log}`
