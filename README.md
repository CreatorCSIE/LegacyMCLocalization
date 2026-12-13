# LegacyMCLocalization - 远古 Minecraft 运行期本地化 Java Agent (Legacy Minecraft Localization Agent)

`LegacyMCLocalization` 是一个**面向 Minecraft Java 版历史版本（Classic → Beta/RC 带）的运行期本地化 javaagent**——绘制期查表翻译 + 官方 lang 资产派生词典 + 覆盖遥测。独立 agent jar、独立 premain，与姊妹项目 `MCWorldAgent` 零代码依赖。**注入面=Classic → Beta/RC 带**；1.1 及其快照/正式版**不在注入面**（官方自带 unicode 字形页+lang 体系，本地化另有其道），1.1 在本仓只作 Z1 词典资产源与**键桥对照锚**（译名权威另见下）。

> **译名对照点（2026-12-06 三轮定案；2026-12-09 主源平移 26.4）**：1.1 官方 zh 定位=**只看键不看译名**（键桥/UNTRANSLATED 判定用 1.1，质量参差如"半砂岩块n"笔误不作译名权威）；**译名权威=现代 26.4 `zh_cn.json` 主源（index 36）**，缺面回退梯 **1.11.2→1.9.4→1.7.10→1.5.2→1.2.5**（每级=该面译系定型的裁定源，与内容引入版本解耦）。历史裁决于 26.3 期完成，26.4 更新对账=零冲击（8803 键零增减、2 值改均不在 1.x 供给面，见[案卷㉔](./docs/research/phase1/unifont-supply.md)§六）。详见[案卷⑩](./docs/research/phase1/live-pre6.md)§五。

它的核心理念是**不重写引擎文案、不写版本 jar，只在绘制瞬间换字**：词典不靠人工键表白名单，而是从官方 Java 1.1 的 56 语言资产里机械派生——只有实见串过表，可见性过滤天然成立。

```text
词典侧                              运行时侧
官方 1.1 lang 资产（56 语快照）      绘制入口钩（行为指纹，含调用关系）
├── Z1 派生层：逐 lang 用 en_US     ├── 绘制时查词典替换，miss=原样通过
│   值→目标值机械派生 en→XX         ├── 字形层：QCL 官方中文点阵 + unicode 页
├── Z2/Z3a 自译层：miss-log         └── appendToSystemClassLoaderSearch 挂载
│   逐版点名，只翻实见串               （零写版本 jar）
└── Z3b DNT 层：splash/%s/URL 不译
            ↓
   只做三件事：派生 · 查表 · 遥测——覆盖率以实见串为准，不以键表为准
```

> **戒律**：词典 miss=原样通过，**绝不崩渲染**（任何异常=永久惰性停用，回退纯英文，MCWorldAgent `GUI_HIJACK_DISABLED` 先例）；行为必须来自源码取证、字节码扫描或可复现实跑，未登记即不支持；不分发任何官方 jar 与 Mojang 资产（glyph/lang 由本地 Attic/Betacraft 数据链或官方 assets 落位，1.1 jar 直借本地取证工作台件，本仓只存派生词典与工具）。

> [!IMPORTANT]
> **当前状态：Phase 0 与 Phase 1 均已收口，Phase 2 首批五语+二批 ja/ko+硬编码轨专批+七语裁决批（fat jar 单构件）+PCG demo 缺键面批+八语面缺键回补批+文言 lzh 面批（案卷㉛）已收口、v0.2.2 已发版；**三批十面批（it/pl/nl/tr/vi/cs/sv/da/uk/el）+zh_TW 旧债回补+uni 新规则（案卷㉜ [lang10-batch.md](./docs/research/phase1/lang10-batch.md)）已收口，**v0.2.4 热修已发版；v0.2.5 已发版（Indev F7 等轴截图链三面补齐，2026-12-13，CI 全绿）**。** 案卷①-⑥ 全落（H1-H5 判决见假设表），agent 主体+构建+烟雾链已落地；Phase 1 已收键差集批（案卷⑨，+92 行）、b1.9-pre6 活跑批（案卷⑩，三腿修复+8 行 curated，MISS 255→114）、复审批批（案卷⑪，全典现代对照梯对账，200 行译名重裁）、run3+rc1 活跑批（案卷⑫，重裁面实屏收口+Press 'E' 格式化面+版权行 curated）、扩版批（案卷⑬，静态补带 38 卷全 A + Beta 代表带活跑五连收口+字形层内联表/表腿门/CJK 阴影结案三修复+pre6 回归局实屏收口）、Phase 2 translate 腿批（案卷⑭，模板引擎+药水拼接腿+成就悬案翻案+b1.1 font.txt 供给面，烟雾/语料台架全验、活测挂账）、ldc 全量机械铺开工具批（案卷⑮，扩版序列第三阶建成：代表带 14 版常量池全扫 unparsed=0 + G 族候选 212×活跑全史对榫 LIVE=10，硬编码轨结构盲区销账、裁决批挂账）、ldc G 候选裁决批（案卷⑯，212 全量对账 UNREVIEWED=0：真译面入典 40 行（OOM/存档冲突/未授权弹窗族+HUD/早期菜单族）+DNT 族 169+已覆盖 3，Seed/Allocated memory 两枚屏归属改判案+三弹窗绘制路静态闭合，上屏正确性=回放台架收口（§八：17 串 15T/2P 连读宽度全过+坑账三 DESC_RE 吞真 UI 补裁 1 行））、常规活测窗批（案卷⑰，b1.1 缺件局实屏全 PASS+件名账对榫更正为两 distinct build、a1.0.15 alpha 菜单 PASS、b1.2_02 可读名件 PASS+选项 SEG 值联动活证；Infdev/Classic 局改判门控未接线出局；era-casing 补行批=§六：a1.0.15 复跑导航实锤选项/键位屏 casing 漂移 9 行+`Select world` 框题案改判入典，词典 825→**835**，裁决账 UNREVIEWED=0；复验局翻正实锤+值面大写形补 4 枚→**839**（§六之补，FAR=高 经 1.7.10 梯级复核，终验四跑局实屏销账）；a1.2.6 对照局零新欠（HIT 35/SEG 21/MISS 9 全 DNT）=**alpha 带判决收口**（静态双代表全扫+活跑双对照，带外新串只走裁决账）；交互面挂用户手玩批）——Infdev/Alpha 补验/Indev/0.31-dev Quad/Classic 带批（案卷⑱-㉒）已全判决收口（2026-12-08~09，词典 842→890）——词典现 **zh 953 行 / zh_TW 953 行 / lzh 953 行 + 十八语面 925~964 行**（现代官方译名基线，㉗~㉜批后）；发版批+unifont 全替换供给批（案卷㉔）已收口：双语面 zh_CN/zh_TW 各 890 行（㉔时点）、字形 jar 内嵌 Unifont 17.0.01、CI runner 全绿（run 48338409998）、**v0.1.0 首发 tag**；Phase 2 挂账区见开发状态表。[plan.md](./plan.md)=Draft 0.3（GPT 起草、未冻结，随取证迭代修订）。已 push GitHub。

> **免责声明**：本项目是独立开发的第三方开源工具，并非 Minecraft 官方产品，未获 Microsoft、Mojang Studios 或任何第三方平台的赞助、认可或背书。
> *Independently developed third-party open-source toolkit. Not an official Minecraft product; not approved or endorsed by Microsoft or Mojang Studios.*

---

## 🌟 核心能力特性（Phase 0 已判决，Phase 1 已收口）

### 架构（三层词典 + 绘制期查表）

- **钩子层**：行为指纹定位各代绘制入口——**入口判据=最早能稳定拿到完整可见串的位置，而非名为 drawString 的方法**（drawString/drawStringWithShadow/renderString/字符级绘制各代流程不一，进字符级即失完整串上下文）；指纹含**调用关系**不只方法签名（含字宽表 + 读字体资源特征的类/方法）。绘制时查词典替换——只有实见串过表，可见性过滤天然成立，无需键白名单。
- **词典层**：
  - **派生层（Z1）**：Java 1.1 = 56 语言快照（zh_CN/zh_TW/ru_RU/ja_JP/ko_KR/ar/he/th 全在其中），逐 lang 用 en_US 值 → 目标语值机械派生 en→XX 词典。键迁移（`item.23.name`→`tile.tnt.name`）不杀覆盖，值匹配天然绕开。**zh 译名裁定走现代对照梯（26.4 主源+回退梯，见顶部对照点框），1.1 zh 只作键桥**（案卷⑩三轮定案，主源 26.4 平移见案卷㉔§六）。匹配结果三分类入档：**Exact**（英文值全等）/ **Normalized**（空白·格式符归一后等）/ **Ambiguous**（同英文值映射多键且目标译文不一致）——Ambiguous **不自动取第一条**，挂 Z2 人工裁决队列；防"命中但翻错"这类比 miss 更难发现的问题。
  - **自译层（Z2/Z3a）**：值漂移串（`menu.mods`：b1.7.3 "Mods and Texture Packs" → 1.1 "Texture Packs"，案卷②实证；立项时的 "Game Menu"→"Pause Menu" 样本已翻案——两代实为同串硬编码 `"Game menu"`）与 era 独有功能文案（"Generate new level..."）人工补译；术语沿用派生层官方译名（撞概念先查 glossary）。miss-log 逐版点名，只翻实见串。
  - **DNT 层（Z3b）**：splash 全族、彩蛋串、格式串（%s）、纹理路径、URL——不译且不进 backlog（官方惯例 splash 不翻；legacy_cn 把 splash 塞进词典系画蛇添足，本件以 DNT 名单治理）。格式码按代分族：**`&`(38)=Classic/Infdev 带、§(167)=Beta+ 带**（案卷① 断代实锤，单一 § 判据在早期带全盲）；§k 随机码段（pre6 起）不译。
- **字形层**：主路线=**官方 1.1 页集剥页编译器 + 全 16px 渲染**（案卷④：QCL 页与官方逐页像素全同；官方 `mq` 半 scale 8px 病根不抄，quad 按 16px——QCL 同款做法）；glyph_XX.png + glyph_sizes.bin（nibble 宽），字模上限 256→4096；缺口 16 字走 Unifont 编译器/自制点阵（远期全量=Unifont，Deferred）；双向文字（ar/he）不承诺。字体手术走规则化字节码（按语义定位 256 常量及使用点），非逐版预编译补丁。
- **资源注入**：`Instrumentation.appendToSystemClassLoaderSearch()` 挂载，零写版本 jar。**资源可见性不作默认假设**：agent 类与游戏字体资源各走哪个 ClassLoader、追加搜索后 `getResourceAsStream()`/`getResource()` 能否发现新增 unicode 页——单列 Phase 0 ⑥ 探针验证。
- **幂等共存**：QCL 补丁检测分三态，不合并：**Present**（`sj.class` 在场）/ **Compatible**（补丁语义与本件字形层兼容）/ **Verified**（活体确认字体路径实际走了补丁）——Present≠已打生效（存在只改字模上限、不同字形加载路径、二次修改版等边界）。Android 端 QCL 照旧，桌面端 + QCL 未覆盖版本全吃本件。

### 核心假设判决表（H1-H5，Phase 0 判决 + Phase 1 活跑复核）

| # | 假设 | 若证伪的后果 | 验证项 |
|---|---|---|---|
| H1 | 各代存在跨代指纹可命中的"完整可见串最早观测点" | 钩子层选型重做（可能退到资源层或多点钩） | Phase 0 ①④——**✅ Confirmed**（[案卷①](./docs/research/phase0/draw-entry-shape-matrix.md) 静态 13/13+禁字母锚；[案卷④](./docs/research/phase0/live-verify.md) 活体 b1.7.3/pre6/rc1 三代形状指纹命中真实调用流，中文/影子串上屏） |
| H2 | Z1 派生词典对 era 文案实际命中率足够高 | 自译工作量失控，Z2/Z3a 预算重排 | Phase 0 ②④——**✅ Confirmed（活跑坐实）**（[案卷②](./docs/research/phase0/z1-hitrate.md) beta lang ~90%/硬编码 ~30%；[案卷⑩](./docs/research/phase1/live-pre6.md) b1.9-pre6 活跑三腿修复后 MISS distinct **255→114 全量定性 DNT**——派生+curated 覆盖见底，自译预算可控） |
| H3 | 替换后宽度可全链生效——**含调用方先算 `getStringWidth` 再居中的场景**（按钮/标题居中偏移即此风险，只钩绘制参数修不了布局期宽度） | 需连宽度入口一起接管，钩面扩大 | Phase 0 ③④——**✅ Confirmed**（[案卷③](./docs/research/phase0/glyph-width-recompute.md) 四代算法同构+zh 窄 44% 按钮零溢出；[案卷④](./docs/research/phase0/live-verify.md) 活体双钩实锤：居中线随影子宽度移动、中文按钮居中无歪。⚠️ 新钉事实：**注入面全带（Beta/RC）jar 无 unicode 页**，字形手术=必选项，72 空槽≪735 字集→按屏选字归 Phase 1 字形层） |
| H4 | 追加 ClassLoader 搜索后游戏字体加载可见新资源 | 资源注入通路重做 | Phase 0 ⑥——**✅ Confirmed（无头+实机双路）**（[案卷⑥](./docs/research/phase0/classloader-visibility.md)：四代字体链全走 `Class.getResourceAsStream(绝对)`；[案卷④](./docs/research/phase0/live-verify.md) M0 补关键语义：append=可见**不遮蔽**，资源覆盖走 `-Xbootclasspath/a` 前位遮蔽（AtticCLI 可达，多 flag 叠加共存）；硬约束=agent 类必须具名包（默认包撞 Mojang 签名件→SecurityException）；Applet 形态欠账） |
| H5 | QCL 已覆盖版本与本件共存零干扰 | 幂等策略重做 | Phase 0 ④——**✅ Confirmed（三态已实现）**（[案卷⑧](./docs/research/phase0/live-verify.md)：Present/Compatible/Verified 三态+注册序双序活验落地，烟雾 QCL-STATE 断言；[案卷⑩](./docs/research/phase1/live-pre6.md) pre6 活跑 GlyphEngine backport 全自动命中 `glyph-bind=mf`；Android 侧仍欠） |

> 状态标记沿用 MCWorldAgent 纪律：**Confirmed**（源码/实跑已证）/ **To Verify**（已提出未验证）/ **Proposed**（设计未实现）/ **Deferred**（暂缓）。本文档所有架构条目默认 To Verify/Proposed，Phase 0 结论落案卷后逐项转正。双文档体系：README=立项卷，[plan.md](./plan.md)=Draft 0.3（**未冻结**，GPT 依案卷证据起草，随取证判决迭代修订，避免把未验证设计写成不可改路线）。

### 姊妹仓索引（取证必须）

本仓取证**必须**引用以下姊妹仓；断代/形状/活测结论凡与下表冲突，以实 jar javap + 活体双证为准，案卷格式续用 MCWorldAgent verscan 纪律。

| 仓 | 远端 | 本仓用途（取证必须项） |
|---|---|---|
| **MCWorldAgent** | [CreatorCSIE/MCWorldAgent](https://github.com/CreatorCSIE/MCWorldAgent) | ① **契约 C1 上游**：`java/agent/registry/fingerprints/*.json`（68 锚/转正 54 版，jarSha1+版本清单）——本仓字体槽指纹挂同一 SHA 键，版本带零重建；② **契约 C2**：注入串 manifest `mca-injected-strings.tsv`（MCWorldAgent 台架导出腿，规划中）——词条+字集双守卫防联动露馅；**C2 为长期契约，不作 Phase 0 前置**；③ HUD 案卷的字体面类字母（`hudFontF`、c.j/c.l 系）为 Phase 0 形状矩阵**续卷**非开卷；④ 结构发现/行为指纹/fake-class 台架方法论与 verscan 案卷格式（`docs/compatibility/verscan/`）原样移植 |
| **Seashore-Launcher** | [CreatorCSIE/Seashore-Launcher](https://github.com/CreatorCSIE/Seashore-Launcher) | 移动端启动器（含 `LegacyChinesePack` 装机写 jar 机制=本仓幂等共存检测对象）；其 `reference/Quanta-Craft-Launcher` 目录托管 QCL 上游参考件，`tools/legacy_cn`（`extract_keys.py`/`en2zh3.tsv`）既有词典资产经此通路取证（Z3a 人工词条可回收，splash 词条剔除进 DNT）；白名单键集的两头缺陷（该翻的漏、不该翻的翻）为本仓反面教材 |
| **QCL（Quanta-Craft-Launcher）** | [ALLEN201123/Quanta-Craft-Launcher](https://github.com/ALLEN201123/Quanta-Craft-Launcher) | **独立上游项目**（非 Seashore 所属，Seashore 仓内以 reference 托管）——本仓继承其部分资产：点阵字形资产与 QCL 补丁三态共存检测（Present/Compatible/Verified）、`legacy_cn` 词典资产（`en2zh3.tsv` 含 Indev 选关面译形，案卷⑳对榫源）、QCL 渲染件实测几何（getCjkList=M2b 验收基准） |
| **Attic-Corner-Launcher / legacyfix-attic** | [CreatorCSIE/Attic-Corner-Launcher](https://github.com/CreatorCSIE/Attic-Corner-Launcher)、[CreatorCSIE/legacyfix-attic](https://github.com/CreatorCSIE/legacyfix-attic) | 活测窗启动链（`%APPDATA%\.attic` 数据根、版本 jar 落位、legacyfix 挂载）——本件活测实例与 MCWorldAgent 共用同一数据根 |

> **本地取证工作台（非 git 仓，不入索引、对外文档不写其路径）**：① 0327+ 可读源码树与字节码取证工作台——drawString/FontRenderer 语义基准（可读名对照混淆件）由此供给；② 官方 Java 1.1 client jar 本地已落位（实测 `lang/*.lang` 56 个 + languages.txt + `font/glyph_XX.png` 原生 unicode 页）——Z1 派生层 lang 资产源、字体槽/字形层原生基准取证件中文点阵主路线=官方 1.1 页集剥页编译器+全 16px 渲染，QCL 件同源共存），免走下载链。两者均为**本机取证通路**：取证结论对外一律以实 jar 字节码 + 公开版本标识（version id / SHA1）为准，工作台缺席不影响结论可复现（jar 可由 Attic/Betacraft 下载链重建）。

---

## 🧭 开发状态

| 阶段 | 内容 | 状态 |
|---|---|---|
| Phase 0 | 取证批（立项验证）：① 绘制入口形状矩阵（Classic/Infdev/b1.0/b1.5/b1.7.3/b1.9-pre×5/1.1（"1.0_17"系早期立项噪声，索引无此行判不存在，release 代表=1.1） + 1~2 个 QCL 排除清单变体，证"完整可见串最早观测点"钩特征集跨代全命中，指纹含调用关系）；② 派生层命中率分代实测（拉 1.1 jar lang 56 语派生词典，挂原型钩跑 Classic/Infdev/b1.0/b1.7.3/b1.9-pre，miss-log 出 Z1/Z2/Z3 占比表 + Exact/Normalized/Ambiguous 三分类账=自译工作量真实预算+代际转正排序依据）；③ 字宽回算预研（替换后中文串宽度走 glyph_sizes，防裁字/错位；**含 H3 布局期宽度风险**：调用方先 `getStringWidth` 再居中的场景实测）；④ 验证面（桌面 JDK 跑 b1.7.3/b1.9-pre6/RC 带代表各一发，1.1 仅作面外对照→中文渲染截图→未收录变体验证自动命中红利→Android 侧确认 QCL 已覆盖版本零变化）；⑤ **字符串管线与格式码保真验证**（测试矩阵：普通文本/空串/`§a` 单格式码/`§l§n` 多格式码/`%s`·`%1$s`·`%d` 占位符/中英混排/非 BMP/超屏宽长文本/多行换行/阴影+普通重复绘制——§ 格式码行为零破坏是替换点选位的核心判据）；⑥ **资源可见性探针**（agent ClassLoader vs 游戏资源搜索路径，`getResourceAsStream()`/`getResource()` 双路，验证 H4） | 🔶 收口（案卷①-⑥ 全落，2026-12-05~06；索引见 [docs/research/phase0/](./docs/research/phase0/README.md)） |
| Phase 1 | 钩子层/词典层/字形层实现与代际转正（排序依据=Phase 0 miss-log 占比表） | ✅ **收口（2026-12-09 用户确认）**（agent 主体+构建+烟雾链落地；QCL 三态已实现（案卷⑧）；段译批（案卷⑧欠账）、键差集批（案卷⑨，+92 行）、b1.9-pre6 活跑批（案卷⑩，三腿修复+8 curated，MISS 255→114）已收，词典 772 行；复审批批已收（案卷⑪，键桥优先+值桥回退+族护栏三层法，200 行重裁达成现代官方译名基线）；run3 实屏复验已收（案卷⑫，暂停菜单欠账+重裁面全过，Press 'E' 行 rc1 局复验 HIT）；rc1 活跑已收（案卷⑫§四，跨代绑定第三代活证+版权行新收）；扩版批已收（案卷⑬：全 Beta 带 verscan 38 卷落卷+代表带 b1.0/b1.2/b1.5/b1.8/b1.9-pre4-1434 五连实屏收口，字形层修复链+词典 784 行；pre6 回归局已收（案卷⑬§七：Enchant 行 HIT 实锤、修复链实屏全过、MISS 18 全 DNT、Requires 混排面顺延成就面）；b1.1 缺陷带与 b1.2_02-20110517 可读名件活跑挂账）；pre2 药水实屏挂 MCWorldAgent give 通道；Phase 2 translate 腿已落地（案卷⑭：词典占位模板行运行时激活+药水拼接腿+TPL 遥测，TPL-D 9/9+历史 MISS 语料 1090→143 changed 零误伤；成就"未钩入口"悬案翻案、Limit Framerate 值联动销账；b1.1 font.txt 供给面入 res jar，活测全挂账）；ldc 全量机械铺开工具已建成（案卷⑮：`scripts/ldc_scan.py`/`ldc_agg.py`，代表带 14 版常量池全扫+词典/lang/26.x 值桥三向对账+GUI 族标记，G 候选 212 中活跑全史仅见 10=盲区实锤；splash/彩蛋族 DNT 既有政策覆盖，OOM/存档冲突/未授权弹窗+HUD 真译面与逐条裁决挂裁决批）；G 候选裁决已收口（案卷⑯：真译面 41 行入典 784→825——OOM 弹窗按 26.x `outOfMemory.message` 同文重拆、era casing 变体走 1.5.2 值桥、`Seed`/`Allocated memory` 两枚屏归属改判案；DNT 169+COVERED 4，`scripts/ldc_adjudicate.py` 账目即代码 UNREVIEWED=0；三弹窗绘制路静态闭合=ub helper→sj 钩面实锤，上屏正确性=回放台架收口（17 串 15T/2P，坑账三 DESC_RE 吞真 UI 补裁 `(Or logged in…)` 行））；常规活测窗批已收口（案卷⑰：b1.1 缺件局两 distinct build 实屏全 PASS（`charset:dm.a` 供给腿活证，件名四枚账 SHA1 对榫更正）、a1.0.15 alpha 菜单 PASS（早期菜单族入典行活证）、b1.2_02 可读名件 PASS（选项 SEG 值联动面活跑实锤+行为指纹跨命名形态活证）；Infdev/Classic 局改判门控未接线出局（`action=gated` calls=0 实锤）；a1.0.15 初判 PASS 经用户点名复核作废——复跑导航实锤 era-casing 漂移面补行 10 枚入典（含 `Select world` 框题案改判=窗题腿+绘面腿并存串），词典 825→**835**、裁决账 UNREVIEWED=0；复验局翻正实锤+值面大写形补 4 枚（TINY/SHORT/NORMAL/FAST，1.7.10 梯级；FAR=高 经梯级复核），词典 835→**839**（案卷⑰§六之补，终验四跑局实屏销账）；a1.2.6 对照局零新欠（HIT 35/SEG 21/MISS 9 全 DNT，`FR=ls` 跨混淆形态注入活证+版权句号式分代行活证）=**alpha 带判决收口**（案卷⑰§七：静态双代表全扫+活跑双对照，带外新串只走裁决账不加测）；交互面六项挂用户手玩批）；Infdev Amp-Band GlyphEngine Adapter 接线批已收口（案卷⑱：GPT 裁决架构前置=翻译 Hook 安全性不脱离目标版渲染输入域判定；实 jar javap 对榫 Amp Profile 四差异腿（&38/直索引/阴影不保 alpha/宽法直表）+联合门控落地（Adapter 织不成→词典腿同闭保原文，fail-open 废除）；双方法整体替换不可拆单元，烟雾 AMP-WIRE/AMP-WIDTH/AMP-GATE 全绿+beta 无回归；活测两局无异常，CP437 位序坑实屏收口（© 偏移→ASCII 腿收紧 ch<0x80，glyph-page=0 活证），misslog 12 枚裁决=入典 2（Save/Load location R1 前缀）、splash/内存角标/世界行 10 枚 DNT 续账（内存面屏归属改记 GuiMainMenu），词典 839→**842**（复核圈：`Loading chunks` 用户点名入典+字体劣化案 selfUpload LINEAR→NEAREST 修复，回退腿=未验面教训入账）；带尾对照局 inf-20100630-1835 零新欠收口（`FR|ej` 跨混淆名注入活证、SEG R1 腿跨名活跑、MISS 12 全 DNT）+静态 6 点全带对榫=**Infdev 带判决收口**（案卷⑱§八，带外新串只走裁决账不加测）；下一批=Indev（0227~0325 并入），Classic 其后）；Alpha 补验收批已收口（案卷⑲：用户点名 a1.0.5/a1.0.12/a1.0.14 三局活跑全过无异常——**早期 Alpha（a1.0.1~09）=amp(&) 带实锤**（ScanJar 全带图，边界 a1.0.9→10，⑱ Adapter 跨代首局活证 `FR|id|infdev-&`+新形制数据点=amp 带+原生上传腿 dy.a 混合，两形制通吃零改动），era≠band 教训入账；缺口命中=MP 面入典 6 行（12 邀请码族+14 公告族——其中 `enter "DoctorBoom" below:` 经用户复核纠偏改 **TPL 锚点模板行**，随机组合服名禁钉死单例、捕获 miss=透传，烟雾 TPL-D 加断言全过）、05 双点变体 `Save and quit to title..` 入典（该串 0630 带内已在场=⑱带尾局暂停菜单面未达之漏测，带尾局导航须与首面同深纪律入账⑲§五/⑱§八更正），词典 842→**851**（复验三局全销新行活验：12 局 MP 面 3 行 HIT×21802、14 局 **TPL 活验实锤**（随机服名换形 `SheepPeople` 捕获透传×37881=钉死纠偏上屏证明）+公告 2 行 HIT、05 局双点行 HIT×120 暂停菜单补销；`Connection timed out: connect` 经用户三轮复核终判入典 `无法连接至服务器`=面归属**建连失败≠已连接后断开**（disconnect.*）纠偏+26.x 权威锚，梯级 1.2.5/1.5.2 同文互证；**connect 系批量入典**=`Failed to connect`（c0.30 短式）+`Connecting to`（b1.x/RC 前缀拼接形，SEG 词界腿无尾空格形机制账——该行系 ⑯ 已入典重复加行经⑳删重归一，账面 842→**851**），现代专属 p2p/transfer 族不入⑲§三之补）；`missingno`=GuiMainMenu splash 默认/`_`=RenderPlayer 用户名名牌腿经 javap 类归属实锤归 DNT；版本行 DNT-brand 全史先例核账；ldc 补扫三版 G=175/28/52×全史 LIVE=10 全 splash；挂账=14 唱片面未达+新行 HIT 活验顺带销）；**Indev 批已收口（案卷⑳**：静态 19 点定带=**0.31-dev（0104~0202）amp 带 quad 核（无批处理腿）→gated 保原文，Quad Profile 另批（用户裁决）**；Indev 本体（0206-1437~0223）11 点+并入面（infdev 0227~0325）6 点全 amp+ready `c.j` 族=⑱ Adapter **零改动直推**，边界=0202→0206 换 display-list 核；活跑双局头尾全过（尾 0223 HIT 16/miss 42、首 0206-2103 HIT 36 **新行活验实锤**/miss 4），并入面免活跑（静态同形+键面双端已活验）；裁决账 +30 行入典=选关循环钮 15（全组合精确行，标签 <SEG 8 字符阈机制账）+生成阶段串 14（双点 era 形+带内漂移对 `Calculating light..`↔`Lighting..`）+`Create`/`Singleplayer!`，DNT=版本行/fps 头/内存角标/调试三行/`OpenGL 1.1!`，词典 851→**881**；自纠=`Connecting to` 重复行删重（grep 精确键+agent entries= 账面 oracle 细则入⑳§四），6 行活验挂账下局顺带销→**复验局 entries=881 全 HIT 销+QCL 改齐行上屏，miss 6 全 DNT（含 Indev splash 首现 `700+ hits on YouTube!`）=Indev 带判决收口**；0.31-dev 建模另开**案卷㉑ Quad Profile 批**（初代 Tessellator 全格 8×8 quad/128 纹理/坐标 pen，六腿设计已落；**㉑ 判决收口**：活测代表=in-20100201-2227（0202 上游 json 404），三局链=乱码首案→GL 状态机自纠（begin 期禁 tex 操作，run 分批+每字 begin/end 修复）→0.5 阴影补偿终验用户通过，miss 全 DNT 零新欠；带内值族漂移=`Type: Original` 补行（0106 系首发值，带尾消亡；词典 881→**882**，教训=带内补扫逐段取样））；**Classic 带判决收口（案卷㉒ classic-quad-batch.md §十一，2026-12-09 用户裁定）**：静态=c0.30-s 实 jar javap 对榫 0.31-dev quad 核直系前身+新判据全带复扫 **Classic 全带有 FR**（旧"GUI 前代无 FR"账作废，c0.0.1a~c0.30 全点命中）；**块字案判决翻转定案**=差异腿为 **texturing 开关腿**（早期核自带 glEnable/Disable(3553)、0202 基准无→FrTransformer coreTexToggle 判据+coreQuad 门控复刻，实屏全数修好=最终 oracle）；isFr 双画腿误杀自纠（>=2→>=1，12a_03 织成活证）；活跑=织入 **8 族 texToggle=1 全绿**（e.a/c.g/b.j/b.k/b.l/c.h/c.l/e.l，跨 com.mojang 包名系+未混淆名族谱）、历局 miss 零新键、Huge/Reading.. HIT 活验销账；用户裁定免补=gui/Font 族/b.h/mp 变体不加测（同门判据覆盖）、14 唱片面归 ⑲ beta 账不阻塞、诊断腿保留待清理批；c0.0.17a 件损论死（SHA1 同 -2014，空行=批循环偶发）；取点纪律固化=**`attic-cli versions` 清单权威**（16a 系"带外 404"误判自纠）；词典 **890 行**不变；带外新串只走裁决账不加测。**注入面 Classic→Beta/RC 三 profile（§-beta/amp-infdev/dev31-quad）全带接线收口完毕**）；`Spawning..` 用户裁定=出生中..）；**TW 统合批已收口（案卷㉓ tw-unify.md，2026-12-09）**：`dicts/en-zh_TW.tsv` 从 674 行（② 1.1 派生）重建为 **890 行对齐 zh_CN 面**——26.3 zh_tw 主源 8803 键+五级梯（1.11.2/1.9.4/1.7.10 piston-meta 补拉）键桥法三层重裁，全量对账账目 823 行级裁决（tw-changes.tsv，AGENTS §3）；L10n 药水腿简繁双形（藥水/飛濺随词典字形，CN 三组烟雾回归+SMOKE-TW 六断言全 PASS）；TW 活测样局 2 枚（b1.7.3/c0.28_01，entries=890 对榫、miss 仅 DNT 面）；挂账=「Do not distribute!」标题屏第二行双面缺行待用户圈+两局实屏字形圈验待用户）；**发版批·unifont 全替换供给腿已收口（案卷㉔ unifont-supply.md，2026-12-09 用户实屏"回白"定案）**：字形供给=unifont_all_no_pua-17.0.01（OFL/GFDL，Mojang 26.x index34/36 同哈希注入原件，`third_party/unifont/` sha256 记账）**全替换** 1.1 页集并**内嵌 agent jar**（`scripts/unifont_pack.py`：89 页/22638 字形/507KB；发布 jar 零 Mojang 字节）；遮蔽案修复=agentJar 优先查找序（-javaagent 追加 CL 尾部→1.1+ 自带页遮蔽，EmbedProbe 实证）；自纠两笔=黑字案（调色板墨序反，ink-check 断言入脚本）+© 案（现代 © 实为 nonlatin_european.png cell237 手绘形，非 unifont；供给裁定维持 unifont 形）；index 36 zh_cn 更新=2 值改均不在 1.x 面零冲击；烟雾四组+TW 全绿、b1.7.3 活测局 code=0（inf/c0.28 unifont 局用户裁定免跑销账）；**CI 面 runner 实跑收口（2026-12-09，run 48338409998 GREEN）**：首两轮红各钉一枚 CI 面独有雷——mojang objects 下载腿 blob 名固定 `client.jar`（2871324）、build.ps1 JDK8 解析序去本机路径硬依赖（c2acd11）；下载断言/unifont_pack/build/res/烟雾全腿 runner 首验通过，教训固化=本机预验不覆盖 CI 面、首跑当验收腿；**发版待 tag（v0.1.0 触发 release.yml 首发，tag 绿后本行定账）**；zh 面长尾四项移交 Phase 2 挂账区（下行） |
| Phase 2 | 多语扩展与自译管线（translate 腿已落地=案卷⑭：SEG/TPL/拼接+遥测，zh 面全量验证；**Unicode 强制腿已落地=案卷㉕**：`uni=force`/非 zh 自动强制，zh 默认不强制+实屏收口，直启活测腿 run-direct.ps1；**首批五语派生批已收口=案卷㉖ lang5-batch.md**：fr/de/es/pt/ru 键桥派生+Mods 回填×5+btn-fit 裁决×2+七典入 jar+活测五局全圈形收口，entries 口径自纠=OK 行数；**二批 ja/ko 派生批已收口（㉖§八）**：ja 667/ko 668 entries、谚文 ac–d7 42 页首入包、ja `Advanced OpenGL`=官方 UNTRANSLATED 四级实读定案） | 🔶 **v0.2.5 已发版（2026-12-13，Indev F7 等轴截图链三面×21 面补齐；v0.2.0~v0.2.4 递次已发）**——**硬编码轨多语补齐专批已收口=案卷㉗ [hardcoded-multi.md](./docs/research/phase1/hardcoded-multi.md)**：zh 轨 114 行→七语各 115 行（值桥 38/语+Z2 自译 76/语+SPEC 派生+`Gasp!` era 8 面回填含 zh 890→**891**），七典 entries fr757/de759/es769/pt770/ru785/ja782/ko783、unifont 133 页/33997 字形、烟雾全绿、**ko 复验局硬编码轨实弹全 HIT**（Crafting/Saving chunks/暂停屏/版权行/成就 toast 链）；**七语裁决批+fat jar 单构件批已收口=案卷㉘ [adjudication-batch.md](./docs/research/phase1/adjudication-batch.md)**（AMBIG 22 组/PH 3 键族清零+TPL 面再判决+自污染门修复+ASM 嵌套 jar 单构件分发，fr 实弹局×2 回炉收口）；**PCG demo 缺键面批已收口=案卷㉙ [pcg-demo.md](./docs/research/phase1/pcg-demo.md)**（b1.3-pcgamer_demo 全硬编码 53 基串 Z2+截形 2+SEG 1=56 行×九语入典，DNT 9 枚含用户两裁；截形机制=绘制路盒宽裁尾再过钩实锤）；**八语面缺键回补批已收口=案卷㉚ [face-gap.md](./docs/research/phase1/face-gap.md)**（zh 947 基准×八面全量差集审计四类缺口：药水强度 57/面+前缀名族 32/面（1.1 实 jar 绘制腿实证"前缀+空格+名词"定形）+占位符 3/面+alpha 多人屏族/Limit Framerate/info2 碎片 Z2，每面入行 95~101，`curated:gapface-*`）；**文言 lzh 面批已收口=案卷㉛ [lzh-face.md](./docs/research/phase1/lzh-face.md)**（26.4 `lzh.json` 单源面 8803 键（回退梯全空实证），zh 947 基座×三腿桥 526+curated 裁定 4+Z2 文言自译 417=**947 满覆盖**；药水劑系拼接腿扩面（X劑/X噴劑 中缀形）+uni 腿 zh 族豁免；顺带销 ㉚ limitFramerate 注记挂账）；**b1.4 静态补键批已收口=同卷§七**（`ldc_scan b1.4-1634` CAND=515，crate 弹窗 6 枚九面同补——正文 word-wrap 碎片钉形；用户裁定 `Steve Co.`=Steve公司、birthday/季节 toast 族=闪烁标语 DNT；复跑幂等回归哨兵已钉）；**泰语 th_TH 面入包**（十面内置，㉛ 起 +lzh 十一面）；**三批十面批已收口=案卷㉜ [lang10-batch.md](./docs/research/phase1/lang10-batch.md)**（it/pl/nl/tr/vi/cs/sv/da/uk/el 键桥派生+硬编码轨十列（`scripts/lang10_tables.py` 单源）+zh_TW 63 行旧债回补（890→953）+uni 新规则落码（拉丁 12 面 force 默认/非拉丁 9 面 native）+Z2 缺列静默丢失盲区自纠+uk Studios-swap+AMBIG 6 枚裁决清零；十面缺 zh 基准全量归因=同词透传制零真缺口）；**定账 entries（class=OK 口径，㉚ 起统一；㉙ 账面 821~848 系含头行口径、八面各差 1 重建对榫无丢失）：zh 953/zh_TW 953/lzh 953/fr 923/de 924/es 939/pt 939/ru 954/ja 951/ko 953/th 940/it 937/pl 941/nl 926/tr 946/vi 951/cs 949/sv 931/da 925/uk 953/el 964**、unifont 139 页/35533 字形、fat jar BUILD-OK+烟雾六组 ALL-SMOKE-PASS；挂账区（承接 Phase 1 长尾，禁静默销账）：TW 标题屏「Do not distribute!」2 行圈验（㉓）、14 唱片面（⑲）、Android 面（H5）、ru/ja 材质包页实屏（㉖§六）、**多语 TPL 碎片行=㉘§四裁决完成、Z2 自译母语者复核+六语硬编码面顺带活验（㉗§五）**、**钩前缀-fit 腿（任意窗宽截形通用面）+zh_TW 硬编码轨面+最终包 demo 复验局（㉙§七）**、**八面缺键回补面顺带活验（㉚§四：药水悬停/多人公告屏/删档警告短式/成就 desc）**、**文言面活测挂账（㉛§六：劑系悬停/era 菜单连读/PCG demo 连读）+文言 Z2 自译文体复核**、**十面 b1.7.3 活跑/实屏矩阵已销账（㉜§五：2026-12-12 十局全绿——变音符带 tr/vi/cs、uk/el native 态、demo 存档屏、前缀公式词序全过，misslog 全史零真缺口；残留 in-world 计时断行+附魔屏罗马数字腿转 1.x 活测）+十面 Z2 自译复核**、启动器 quirks 表单构件同步（㉘§六连带）；主线=其他语子集批（续批，复用键桥/值桥/梯法+烟雾+活测链）、56 语入库 |

---

## 🚀 怎么跑（发版面）

- **JDK 8**：远古版本运行时与 agent 编译目标（与 MCWorldAgent 同带）。
- **单构件 fat jar**（v0.2.1 起）：只需 `l10n-agent.jar` 一个文件——ASM 以嵌套 `/lib/asm-9.7.jar` 入包，premain 解临时件后 `appendToBootstrapClassLoaderSearch` 注入 bootstrap（与 LegacyFix 共存优先级同旧双构件方案；agent 类自身留系统 CL 可见游戏类）。v0.2.0 及更早的 `asm-9.7.jar` 并排契约已废。
- **JVM 参数**：

  ```
  -javaagent:<目录>/l10n-agent.jar=lang=zh_CN,mode=zh,log=<misslog路径>
  ```

  键：`lang=<zh_CN|zh_TW|lzh|fr_FR|de_DE|es_ES|pt_BR|ru_RU|ja_JP|ko_KR|th_TH|it_IT|pl_PL|nl_NL|tr_TR|vi_VN|cs_CZ|sv_SE|da_DK|uk_UA|el_GR>`（v0.2.3 起二十一面内置；zh_CN/zh_TW/lzh 面各 953 行、其余十八语面 925~964 行（class=OK 口径））或 `dict=<tsv路径>`（显式词典优先）；`log=` 未命中串回灌账；`mode=zh` 启用翻译腿；`diag=on` 开启字形层诊断遥测（默认静默，v0.1.1 起）；`uni=force|off` Unicode 强制腿覆盖（对位原版 forceUnicodeFont：开=全字符走 unifont，空格留守原生；**v0.2.3 起仅拉丁字母面（fr/de/es/pt/it/pl/nl/tr/vi/cs/sv/da）自动开，非拉丁面（zh 族/ru/ja/ko/th/uk/el）默认关**——官方 26.4 字体补面=拉丁字母，用户裁决 2026-12-12；Phase 2 初裁 2026-12-10）；可选 `glyph=off`/`seg=off`/`tpl=off` 分腿关闭、`config=<文件>` 键值配置（命令行优先）。
- **构建**（本仓开发用，无 Maven/Gradle，javac+jar 纪律）：`python scripts/unifont_pack.py` → `powershell -File java/agent/build.ps1`（`-Release` 出 `out/dist/` 双构件+钉版行）。发版说明正文=[docs/release-notes.md](./docs/release-notes.md)。

## ✅ 支持矩阵（注入面=Classic/Indev/Infdev/Alpha/Beta 五带，代际表述与 MCWorldAgent 对齐）

| 带 | 范围 | 代表件 | 渲染 Profile | 状态 |
|---|---|---|---|---|
| Classic | c0.0.1a~c0.30 | c0.28_01 | dev31-quad（texToggle 门控腿） | 接线+活跑收口（案卷㉒） |
| Indev | 0.31-dev（in-20100104~0202） | in-20100201-2227 | dev31-quad | 接线+活跑收口（案卷㉑） |
| Indev | in-20100206~0223 | in-20100223 | amp-infdev | 接线+活跑收口（案卷⑳） |
| Infdev | inf-20100227~0630 | inf-20100630-1835 | amp-infdev | 接线+活跑收口（案卷⑱） |
| Alpha | a1.0.1~a1.2.6（a1.0.x=amp 带，a1.0.10+ 起 § 带） | a1.0.5 / a1.2.6 | amp / beta-§ | 接线+活跑收口（案卷⑲/⑰） |
| Beta | b1.0~b1.9-pre 系 + 1.0.0-rc | b1.7.3、b1.9-pre6、1.0.0-rc1 | beta-§ | 接线+活跑收口（案卷④⑩⑫⑬） |
| 1.1 及以后 | — | — | **不在注入面**（官方自带 zh 体系） | 仅作词典/对照锚 |

字形面：ASCII 段游戏原生；≥0x80 走 jar 内嵌 Unifont 17.0.01 页集（OFL/GFDL，许可证随 jar 与 Release 附件，案卷㉔）。

### 仓库结构（Phase 0 骨架，2026-12-05）

```text
LegacyMCLocalization
├── README.md               立项卷（本文件）：判决、架构、假设表 H1-H5、姊妹仓索引
├── plan.md                 Draft 0.3（未冻结）：12 章全卷，随取证判决迭代修订
├── docs/
│   ├── release-notes.md    发版说明正文（release.yml -F 接线）
│   ├── research/phase0/    Phase 0 ①-⑥ 案卷索引（四段式：现象/证据行/判决/置信级）
│   ├── research/phase1/    Phase 1 案卷（⑧活跑续卷/⑨键差集批/⑩pre6 活跑批）
│   └── compatibility/verscan/  逐版绘制入口形状详表（一版一卷，续 MCWorldAgent 格式）
├── third_party/unifont/    Unifont 17.0.01 hex+LICENSE（OFL/GFDL，字形供给源，入库）
├── java/agent/             原型钩→agent 主体（Phase 0 ② 起用，现占位）
├── scripts/                取证/派生工具（Z1 派生器、miss-log 分析，Python）
├── dicts/                  派生词典产物（Z1 输出，文本入库；官方资产一律不入库）
├── data/raw/               本地落位资产（1.1 jar/lang/glyph——.gitignore，不分发）
├── out/                    实跑归档与证据链（.gitignore，本地留档）
└── LICENSE                 GPL v3
```

---

## ❓ 常见问题（FAQ）

### Q1：为什么是独立 agent，不并进 MCWorldAgent？

1. **主旨纯度**：MCWorldAgent 定义为"世界探索、分析、编辑与运行时控制"，本地化不碰世界数据面——不共仓不共 jar。
2. **戒律与故障域**：MCWorldAgent 守"渲染面零注入"戒律；本件的腿恰好打在 FontRenderer 绘制路径上。两者失效半径不同（世界腿坏=响亮降级；绘制腿坏=全屏黑），故障域必须分离。
3. **版本带同源但数据面零共享**：本件消费 MCWorldAgent 的锚 registry 作为上游数据（契约 C1），不复制其指纹 JSON。

### Q2：和 QCL（[ALLEN201123/Quanta-Craft-Launcher](https://github.com/ALLEN201123/Quanta-Craft-Launcher)）什么关系？

共存不竞争：QCL 补丁检测三态化（Present/Compatible/Verified，见架构节），Present 不自动等于跳过合法——`sj.class` 在场但补丁只改了字模上限、或字形加载路径与本件预期不符时，仍需本件接管字形面。Android 端 QCL 照旧，桌面端 + QCL 未覆盖版本全吃本件。其 `legacy_cn` 既有词典资产可回收进 Z3a 人工词条（splash 词条剔除进 DNT）；其白名单键集的两头缺陷（该翻的漏、不该翻的翻）是本仓的反面教材——本件以绘制期查表替代键表准入。

### Q3：为什么"绘制期查表"而不是"资源替换/键白名单"？

远古版本的可见文案与官方 lang 键存在代际漂移（键迁移、值漂移、era 独有文案），任何静态键表都会两头漏。绘制期查表让**只有实见串过表**：可见性过滤天然成立，miss-log 又天然成为覆盖率遥测与自译工作量的真实预算来源——词典质量由实际渲染面说话，不由键表行数说话。

### Q4：支持哪些语言？

以 Java 1.1 官方 56 语言快照为派生上限，逐 lang 派生 en→XX 词典；中文为主攻带（QCL 点阵字形供给），双向文字（ar/he）不承诺。实际覆盖以 Phase 0 miss-log 占比表为准。

---

## 📄 许可证与版权声明 (License & Copyright)

- 本项目仅供 Minecraft 历史版本研究、怀旧与技术交流使用。
- 源码采用 **[GNU General Public License v3 (GPL v3)](LICENSE)** 进行强制开源（与姊妹仓 MCWorldAgent 同口径，2026-12-05 骨架批落定）。
- **第三方内容免责声明**：
  - 本仓库**不包含、不分发任何官方 Minecraft 游戏 `.jar` 客户端包与 Mojang 官方资产**；版本 jar 由 Attic/Betacraft 数据链落位本地数据目录，glyph/lang 资产由本地数据链或官方 assets 落位，本仓只存派生词典与工具。
  - 本项目所涉及的 Minecraft 游戏资产、商标与品牌版权均归 **Mojang Studios / Microsoft** 所有。
