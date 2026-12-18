# 案卷㉞ · LMC × FCL 1.3.4.4 Android 实机对照：LW 1.5 结构性双副本 + 字形腿断链（glyph=on 处女地首爆报告）

> 2026-12-17。构件：`out/agent/l10n-agent.jar`（v0.2.6 线，1225512B，与案卷㉝ T6 实机件同构建）。
> 台架：AVD Pixel_6（API 34 x86_64）× FCL 1.3.4.4 release（x86_64 APK，`com.tungsten.fcl`，Seashore 仓 `reference/FCL-release-1.3.4.4-x86_64.apk`）。
> 注入：`config.json → 公有目录.global.javaArgs`：`-javaagent:/storage/emulated/0/FCL/l10n-agent.jar=lang=zh_CN,mode=zh,log=/storage/emulated/0/FCL/lmc-miss.tsv,diag=on`。FCL 不丢旗标，argv 实录在位（且排在 MioLibPatcher 的 `-javaagent` 之前——后者案卷㉝已证无辜，序无害）。
> 取证现场：Seashore 仓 `build/fcl-avd/`（截图/日志/miss 表/LW jar javap，scratch 不入库）。

## 结论一句话

**FCL 宿主面全活（两带首发即成，无 QCL appletfix 漂移案），但 LMC 字形腿的双副本断链首次在干净宿主上暴露：T6 交棒只搬 L10n 词典态、不搬 `FrTransformer.FR_INFO` → `glyph-bind-skip(no FrInfo)` → `DISABLED@glyph-width` → 渲染核已换 LMC 页集而页从未上传 + width 返 0 → 全屏文字消失（b1.7.3 与 a1.2.0_02 两带同爆）。** 案卷㉝未见此爆=QCL 态 glyph=off（Present 抑制），字形腿从未在实机跑过——本卷即预警应验。

## 发现 A（案卷㉝案③「可选加固」销案）：双副本是 LW 1.5 结构性必然

案③悬案「agent jar 为何进了 LW URLs（QCL 把 -javaagent 拼进 -cp？）」——**都不是，真凶在 LW 自己身上**。实 jar javap（launchwrapper-1.5.jar，FCL libraries 目录，一级）`Launch` 构造器：

```
new LaunchClassLoader(((URLClassLoader) getClass().getClassLoader()).getURLs())
```

Java 8 把 `-javaagent` jar 追加进系统 URLClassLoader 的 URL 列表 → LW 构造时**整体继承** → 任何 `-javaagent` jar 必在 LaunchClassLoader 子优先面产生第二副本，**与宿主是谁、`-cp` 多干净无关**（本局 FCL `-cp` 已核验不含 agent jar，`T6|bound|loader=LaunchClassLoader@…` 两带照样打出）。

推论：①T6 交棒不是 QCL 特供防御，是 LW 1.5 链的普适必需；②桌面纯 LW 链「解析回同一份=no-op」的注释需复核（AtticCLI 链 LW 版本/构造路径可能不同——另案，不影响本卷判决）。

## 发现 B：FCL 宿主面实机画像（批 6 集成预演的对照组）

1. **基线局（无 agent）b1.7.3**：菜单=纯原文英文（Singleplayer/Multiplayer/Mods and Texture Packs）+ 瑞典语 splash「Jag känner en bot!」+ 字形干净——FCL「本地化弃权」形态实机坐实，与静态扫描一致；`-Duser.language=zh` 传了也无视（远古版不吃 JVM locale）。
2. **两带首发即活**：`VTI.loadIconsOnFrames` 在 FCL 也有 NPE（GLFWImage$Buffer @ LWJGL3 shim `Display.setIcon`），但被 LW 捕获不致命、游戏继续——**案①的 appletfix×LW1.5 编译错配崩是 QCL 特供**，T2 补桩在 FCL 无价值（锚形本为漂移检测器，FCL 无漂移=no-op，设计自洽）。
3. **a1.2.0_02**：FCL 自弹「当前渲染器 Krypton Wrapper 不支持该游戏版本，继续使用可能导致渲染错误或游戏崩溃」需「无视风险!」才放行——FCL 官方 alpha 带覆盖=不支持。Seashore 的 258 版清单长尾在 FCL 系根本没有对应物。
4. 启动链：`mio.Wrapper.main → Launch.main → LW 1.5 + VanillaTweaker`，MainClass/织入面与 QCL beta 带同族（sj=FR、lg=alpha FR、ji/fm=上传器、fp=字符表）——LMC 形状探测在 FCL 字节上照常命中（`FR|sj|profile=beta-§`、`FR|lg|profile=beta-§|charset:inline`）。

## 发现 C（LMC 新缺陷 → T8 工单）：字形腿双副本断链

证据链（b1.7.3 局，a1.2.0_02 局同型）：

1. `L10N|FR|sj|profile=beta-§|draw=a/b|width=a|split=a|glyph=tex:a,buf:d,base:c,widths:b,charset:fp.a,uploader:ji.a`——transform 侧分析/织入全对，`FR_INFO.put` 落在**执行 transform 的 system 侧 FrTransformer**（FrTransformer.java L143）。
2. `L10N|T6|bound|loader=net.minecraft.launchwrapper.LaunchClassLoader@2a33fae0`——词典腿交棒成功（案③修复照常生效，miss 表见 `STAT`/`MISS` 腿活）。
3. `L10N|glyph-bind-skip=java.lang.IllegalStateException: no FrInfo for sj`——织入的 sj 运行时调 `GlyphEngine.bind`，子优先解析到**游戏侧副本**，其 `FrTransformer.FR_INFO` 是另一份空 static map（GlyphEngine.java L560/L565）。**T6 只交接了 L10n（词典/flusher/inst），没交接 FR_INFO/GlyphEngine 态。**
4. `L10N|DISABLED@glyph-width: no FrInfo for sj` → 永久 fail-open。但此时渲染核已被换成 LMC 页集（glyph=on 在 premain 即生效）且页从未上传、`width()` 返 0 → **实屏菜单按钮/版权行/splash 全部文字消失**（两带截图一致），英文回退也回不来——比「不织」更糟，fail-open 语义在字形腿上是破的。
5. 词典腿连带陪葬：`STAT|calls=1|misses=1`（`Whoa, dude!`）——DISABLED 后词典下线。

**修法（T8，批 6 集成前置）**：bindLoader 交棒时把 `FR_INFO` 镜像到游戏侧 FrTransformer——`FrInfo` 构造器收纯 String 字段（L63），反射重建无对象跨界问题；put 时机在 bind 之后（L106 bind → L143 put），需在 put 处对 peer 侧同步镜像（或把字形腿状态整体挪到钩子实际解析的那份）。验收=同型双带复跑：`glyph-bind=` + 中文上屏 + `VERIFIED` + `calls>0` + 字形无错位。**修前 Seashore 批 6 集成不可开闸**（干净宿主=必爆本卷形态）。

## T8 实施实录（2026-12-17 同日批）

**落点**（v0.2.6 线上，未提交）：

1. `FrTransformer.mirrorLoader(l)`：bindLoader 交棒时解析游戏侧 `FrTransformer$FrInfo`/`FR_INFO`
   持引用（构造器=9×String+boolean，反射重建无跨界类身份问题；`quad`/`texToggle` 后置字段
   经 Field 补写）；含 backfill 兜底（bind 前已有登记项的异常时序）。
2. `transform` 的 `FR_INFO.put` 处同步 `mirrorPut(name, fi)` 镜像进游戏侧 map——即发现 C
   修法的第一选（put 时机在 bind 后，案卷预判成立），游戏侧 GlyphEngine `state()` 不再空表。
3. `L10n.bindLoader` 增调 `FrTransformer.mirrorLoader` + `glyphHandoff`：游戏侧
   `GlyphEngine.setEnabled(isEnabled())` + `setAgentJar` 交接（案卷漏列项：enabled 只落系统侧；
   JarFile/boolean=boot 类传递安全）。桌面同副本 → 全链 no-op 哨兵不变。

**烟雾**：SmokeQCL 扩 case6（整包复制形 LwLoader + 真 b1.7.3 sj 字形腿织入）：FR_INFO 镜像
12 字段对榫 + 游戏侧 enabled=t + 游戏侧流面 `T8|mirror`/`glyph=tex:` 行 + 已织字节幂等。
七组（beta-sj/amp-ej/dev31-bj/TW/LZH/L10/QCL）exit=0 全绿。

**桌面活跑哨兵**（b1.7.3，`diag=on,qclfix=on`，新构建 jar 1227207B）：
`FR|sj|profile=beta-§|glyph=tex:a,...` + `glyph-bind=sj uploader=a` + 页上传流照常 +
`STAT|calls=922846|hits=483792` 腿活、无 DISABLED；md5 三点基线对榫（sj=2fa7a450f8b2 /
fd=47294e5329bb / ji=614c692f0b5d）。**主链零回归。**

**T9 同局销案**：本局 misslog 无 `T6|bound`/`T8|mirror` 行（bindLoader 已随 FR 命中运行，
静默=同副本），argv 取证 `-cp ... net.minecraft.client.Minecraft`——**桌面 AtticCLI 直跑链
不经 launchwrapper**（无 LaunchClassLoader，agent jar 只在系统 CL），单副本是结构正常而非
反预期；发现 A 的 LW1.5 getURLs 继承仅命中带 LW 的宿主（QCL/FCL 系）。推论 ② 复核完成。

**AVD 双带复验（待用户上机）**：验收=同型 b1.7.3+a1.2.0_02 复跑见 `glyph-bind=` + 中文上屏 +
`VERIFIED` + `calls>0` + 字形无错位；通过前 Seashore 批 6 集成仍不开闸。

**版本归属（用户裁定 2026-12-17）**：T8 批（commit 9ced83c）= **v0.2.7** 内容；
FCL 完整实测（双带复验）通过即发版。

## AVD 双带复验实录（2026-12-17 22:3x，T8 件实机 PASS）

**构件**：`out/agent/l10n-agent.jar` 1227207B，md5=6df9e733cfda75a009ea7ae89d18c0e7，
推送覆盖 `/storage/emulated/0/FCL/l10n-agent.jar`（旧 T6 件 1225512B 退役）。注入旗标/台架同卷首。
取证现场：Seashore 仓 `build/fcl-avd/t8-*.png` + `t8-b173-miss.tsv`/`t8-a120-miss.tsv`（scratch）。

**b1.7.3 带**：`T8|mirror|loader=LaunchClassLoader@2a33fae0` + `T6|bound` 同 loader +
`glyph-bind=sj uploader=a`（上卷 `glyph-bind-skip(no FrInfo)` 消失）+
`STAT|calls=327312|hits=163656|misses=81828` + **glyph-page 上传流 15 页**（含 CJK 页
139/141/144/152——上卷此流为零）+ 无 DISABLED。截图：菜单「单人游戏/多人游戏/材质包/
选项…/退出游戏」+ 版权行「© Mojang AB 请勿二次分发！」全部中文上屏、字形无错位。
HIT 6 条全对，MISS 仅 splash「Scientific!」与版本名（词典覆盖外，非字形问题）。
md5 三点基线对榫：sj=2fa7a450f8b2 / fd=47294e5329bb / ji=614c692f0b5d。

**a1.2.0_02 带**：`T8|mirror` + `T6|bound`（loader=…@123772c4）+ `glyph-bind=lg uploader=a`
（alpha 带 lg 形状照常命中）+ `STAT|calls=157738|hits=83020` + 页上传 16 页 + 无 DISABLED。
截图：「单人游戏/多人游戏/游玩教学世界/选项…」+「© Mojang Specifications 请勿二次分发！」
中文全上屏。HIT 5 条含 alpha 特有 `Play tutorial level`；MISS 仅 splash「Inspirational!」。

**判据改判**：验收五项中 `VERIFIED` 行**不适用 FCL 宿主**——`QCL|VERIFIED` 只在 QCL
Compatible 路径（`qclPendingVerify`，L10n.java L487）打，FCL 局 LMC 全量自织字形腿
（glyph=on），结构上不走该判决；FCL 等价证据=`glyph-bind=` + 页上传流 + hits>0，两带全绿。
**T8 AVD 复验=PASS。Seashore 批 6 集成开闸条件满足（字形腿在干净宿主已修通）。**

**a1.2.0_02 复局（用户复核后追加，同日晚）**：force-stop 清场重跑——`T8|mirror`+`T6|bound`
（loader 同址 @123772c4）+ `glyph-bind=lg uploader=a` + `STAT|calls=115368|hits=60720` +
页上传 16 页 + 无 DISABLED；截图中文全上屏（splash 随机换「Hampsterdance!」仍 MISS，词典
覆盖外正常）；**DIAG md5 全行与首跑逐字节对榫**（lg=c21b9d74516f 等，织入输入确定性成立）。
复局 PASS，本卷收局。取证：`build/fcl-avd/t8r-*`。

## 工单

| # | 内容 | 状态 |
|---|---|---|
| T8 | 字形腿 FR_INFO 交棒镜像（本卷发现 C） | **PASS 销案**（代码+case6+桌面哨兵+AVD 双带复验全绿，见实录） |
| T9 | 桌面纯 LW 链副本复核（发现 A 推论 ②：AtticCLI 为何 no-op） | **本卷 T9 同局销案**（直跑链无 LW=单副本正常） |
| — | 案卷㉝案③「查明 agent jar 为何进 LW URLs」 | **本卷发现 A 销案** |

## 附批 · a1.2.2-1617 skin 屏缺键补典（skinface，2026-12-18）

**背景**：a1.2.2-1617 独有 skin 屏四串（硬编码字节码轨，实 jar 一级扫描取证）：
`Skins`（选项钮类）、`Select Skin`（屏题类）、`Open skin folder`、`(Place skin zip files here)`。
a1.2.2-1624 起官方措辞改 texture pack 形；a1.2.0/a1.2.1 无 skin 屏（同扫描带对照）。

**用户裁定（本批口径）**：该屏即材质包界面的早期措辞（最初表述与后续表述不一致而已），
**不需要额外翻译**——zh 落值沿用材质包词族（材质包/选择材质包/打开材质包文件夹/
(在此放置材质包文件)，与 1.5.2 texturePack.* 梯对齐）。

**覆盖矩阵（21 面全扫，非抽样；证据=逐面剥 MARKS 视图键检）**：

| 判定 | 结果 |
|---|---|
| texture 形四键（`Mods and Texture Packs`/`Open texture pack folder`/`Select Texture Pack`/`(Place texture pack files here)`） | **21/21 面已在典**（z1 派生 texturePack.title/openFolder/folderInfo + menu.mods，b1.7.3 lang 同值）→ beta 带无缺口 |
| skin 形四键 | **21/21 面全缺**，且各面 4 源值桥键均在位 → 零源缺挂账、零同词透传 |

**入行账**：4 键×21 面=**84 行，全为面内值桥，零新译名**。值桥映射（每面取该面现值）：
`Skins`←`Mods and Texture Packs`（锚 menu.mods）、`Select Skin`←`Select Texture Pack`
（texturePack.title）、`Open skin folder`←`Open texture pack folder`（texturePack.openFolder）、
`(Place skin zip files here)`←`(Place texture pack files here)`（texturePack.folderInfo）。
注记标记=`curated:skinface`。

**通路**：`scripts/hardcoded_backfill.py` 扩 `build_skinface_rows()`（幂等门同 gapface：
剥 MARKS 后视图取源值）；zh_TW/lzh 走逐行保行尾追写（lzh=CRLF 史形，禁整文件换行重写）。
账目=`out/tmp/skinface.md`（21 面入行统计，零异常明细行）。

**验证**：git diff 21 面各 +4 行（18 语面 5/1=`Saving as %s` 行幂等重排位，前后逐字节同文，
非本批内容差）；zh_CN class=OK 956→960 对榫；jar 重打 BUILD-OK；SmokeQCL（含 case6 全形）
+SmokeLZH exit=0 双绿，premain `entries=960`。

**输出侧自查（§5）**：本批为纯数据面内值桥，落值=各面已实屏验证过的材质包词族现值，
无新译风险敞口；挂账=a1.2.2-1617 局活跑实屏未复测（硬编码串走词典全等腿，通路证据=
jar 扫描+烟雾；实屏覆盖排期到下一次 alpha 带活测批）。

**版本归属**：随下一版（v0.2.8）；提交/发版等用户点名。
