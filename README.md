# LegacyMCLocalization

面向 Minecraft Java 版历史版本（Classic → Beta/RC 带）的**运行期本地化 javaagent**：绘制期查表翻译 + 官方 lang 资产派生词典 + 覆盖遥测。独立 agent jar，独立 premain，与 `MCWorldAgent` 零代码依赖。

## 立项判决（为什么是独立 agent）

1. **主旨纯度**：MCWorldAgent 定义为"世界探索、分析、编辑与运行时控制"，本地化不碰世界数据面——不共仓不共 jar。
2. **戒律与故障域**：MCWorldAgent 守"渲染面零注入"戒律；本件的腿恰好打在 FontRenderer 绘制路径上。两者失效半径不同（世界腿坏=响亮降级；绘制腿坏=全屏黑），故障域必须分离。
3. **版本带同源但数据面零共享**：本件消费 MCWorldAgent 的锚 registry 作为上游数据（契约 C1），不复制其指纹 JSON。

## 架构（三层词典 + 绘制期查表）

- **钩子层**：行为指纹定位各代 drawString 入口（含字宽表 + 读字体资源特征的类/方法），绘制时查词典替换——只有实见串过表，可见性过滤天然成立，无需键白名单。
- **词典层**：
  - **派生层（Z1）**：Java 1.1 = 56 语言快照（zh_CN/zh_TW/ru_RU/ja_JP/ko_KR/ar/he/th 全在其中），逐 lang 用 en_US 值 → 目标语值机械派生 en→XX 词典。键迁移（`item.23.name`→`tile.tnt.name`）不杀覆盖，值匹配天然绕开。
  - **自译层（Z2/Z3a）**：值漂移串（beta "Game Menu" vs 1.1 "Pause Menu"）与 era 独有功能文案（"Generate new level..."）人工补译；术语沿用派生层官方译名（撞概念先查 glossary）。miss-log 逐版点名，只翻实见串。
  - **DNT 层（Z3b）**：splash 全族、彩蛋串、格式串（%s）、纹理路径、URL——不译且不进 backlog（官方惯例 splash 不翻；legacy_cn 把 splash 塞进词典系画蛇添足，本件以 DNT 名单治理）。
- **字形层**：QCL 官方中文点阵（glyph_XX.png + glyph_sizes.bin，字模上限 256→4096 补丁）+ 各文字 unicode 页；双向文字（ar/he）不承诺。字体手术走规则化字节码（按语义定位 256 常量及使用点），非逐版预编译补丁。
- **资源注入**：`Instrumentation.appendToSystemClassLoaderSearch()` 挂载，零写版本 jar。
- **幂等共存**：transform 前检测版本 jar 是否已有 QCL 补丁（sj.class 在场=已打）→ 跳过；Android 端 QCL 照旧，桌面端 + QCL 未覆盖版本全吃本件。

## 姊妹仓索引（取证必须）

本仓取证**必须**引用以下姊妹仓；断代/形状/活测结论凡与下表冲突，以实 jar javap + 活体双证为准，案卷格式续用 MCWorldAgent verscan 纪律。

| 仓 | 路径 | 本仓用途（取证必须项） |
|---|---|---|
| **MCWorldAgent** | `e:\4k\github-projects\MCWorldAgent` | ① **契约 C1 上游**：`java\agent\registry\fingerprints\*.json`（68 锚/转正 54 版，jarSha1+版本清单）——本仓字体槽指纹挂同一 SHA 键，版本带零重建；② **契约 C2**：注入串 manifest `mca-injected-strings.tsv`（MCWorldAgent 台架导出腿，规划中）——词条+字集双守卫防联动露馅；③ HUD 案卷的字体面类字母（`hudFontF`、c.j/c.l 系）为 Phase 0 形状矩阵**续卷**非开卷；④ 结构发现/行为指纹/fake-class 台架方法论与 verscan 案卷格式（`docs\compatibility\verscan\`）原样移植 |
| **minecraft-verification-analysis** | `e:\4k\github-projects\minecraft-verification-analysis` | 0327+ 可读源码树与字节码取证工作台——drawString/FontRenderer 语义基准（可读名对照混淆件）由此供给 |
| **Seashore-Launcher** | `e:\4k\github-projects\Seashore-Launcher` | QCL 移动端 `LegacyChinesePack`（1031 行装机写 jar 机制）=本仓的移动端对应物与幂等共存检测对象；`legacy_cn` 工具（`extract_keys.py`/`en2zh3.tsv`）=既有词典资产（Z3a 人工词条可回收，splash 词条剔除进 DNT）；白名单键集的两头缺陷（该翻的漏、不该翻的翻）为本仓反面教材 |
| **Attic-Minecraft-Launcher / legacyfix-attic** | `e:\4k\github-projects\Attic-Minecraft-Launcher`、`legacyfix-attic` | 活测窗启动链（`%APPDATA%\.attic` 数据根、版本 jar 落位、legacyfix 挂载）——本件活测实例与 MCWorldAgent 共用同一数据根 |

## Phase 0（取证批，立项验证）

1. **drawString 形状矩阵**：Classic/Infdev/b1.0/b1.5/b1.7.3/b1.9-pre×5/1.0_17 + 1~2 个 QCL 排除清单变体——证绘制入口钩特征集跨代全命中。
2. **派生层命中率分代实测**：拉 1.1 assets lang（56 语）派生词典，挂原型钩跑 Classic/Infdev/b1.0/b1.7.3/b1.9-pre，miss-log 出 Z1/Z2/Z3 占比表=自译工作量真实预算+代际转正排序依据。
3. **字宽回算预研**：绘制期替换后中文串宽度走 glyph_sizes，防裁字/错位。
4. **验证面**：桌面 JDK 跑 b1.7.3/1.0_17/b1.9-pre 各一发（agent 日志看指纹命中）→ 中文渲染截图 → 未收录变体验证自动命中红利 → Android 侧确认 QCL 已覆盖版本零变化。

## 戒律

- 词典 miss=原样通过，**绝不崩渲染**（任何异常=永久惰性停用，回退纯英文，MCWorldAgent GUI_HIJACK_DISABLED 先例）。
- 行为必须来自源码取证/字节码扫描/可复现实跑；未登记即不支持。
- 不分发任何官方 jar 与 Mojang 资产（glyph/lang 由本地 Attic/Betacraft 数据链或官方 assets 落位，本仓只存派生词典与工具）。
