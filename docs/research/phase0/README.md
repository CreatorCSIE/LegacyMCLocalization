# Phase 0 取证批 · 案卷索引

立项判决与假设清单（H1-H5）见仓根 [README.md](../../../README.md)。本目录六案卷对应 Phase 0 ①-⑥，逐案卷落盘后回写状态。

| 项 | 案卷 | 判决对象 | 状态 |
|---|---|---|---|
| ① | [draw-entry-shape-matrix.md](./draw-entry-shape-matrix.md) | 绘制入口形状矩阵（静态批 13 版完成 2026-12-05：c0.27_st/c0.30-c/inf-0327/b1.0/b1.5_01/b1.7.3/b1.9-pre1~6/1.1；QCL 变体与 1.0 带、活体复核欠账见案卷 §6） | **H1** | 🔶 静态侧暂立，待活体 |
| ② | [z1-hitrate.md](./z1-hitrate.md) | 派生层命中率分代实测（**静态代理初测完成 2026-12-05**：z1_derive/era_corpus/z1_hitrate 三脚本+en-zh_CN/zh_TW 词典 675 行/语料；beta lang ~90%、硬编码 ~30%、四代 miss 去重 83 串；"Game menu" 漂移样本翻案；活体 miss-log 待 ④） | **H2** | 🔶 初测完成 |
| ③ | [glyph-width-recompute.md](./glyph-width-recompute.md) | 字宽回算预研（**静态仿真批完成 2026-12-05**：四代宽度算法同构性=高、oracle 自测 ALL PASS、溢出风险表——zh 平均窄 44%、按钮零溢出、b1.7.3 宽度塌缩/Classic-Infdev AIOOBE 两症状分代；H3 双钩可行性=成立且分层） | **H3** | 🔶 仿真完成，活体待 ④ |
| ④ | [live-verify.md](./live-verify.md) | 验证面（**活体批完成 2026-12-05，含 M2b 返工**：H1/H3 活体 Confirmed、H4 实机双路、RC 带转正、矩阵 6 PASS/0 FAIL、QCL 16x16 页机制桌面活证+正交实锤、8x8/AWT 路线证伪、Transformer 顺序契约；欠账见卷末） | **H5** | ✅ 完成（残留欠账挂 Phase 1） |
| ⑤ | [string-pipeline-fidelity.md](./string-pipeline-fidelity.md) | 字符串管线与格式码保真（**静态批完成 2026-12-05**：占位符时序=实见串已格式化 Confirmed（1.1 31 键/40 %，对策 A/B/C 待拍板）；拆行雷=drawSplitString 硬断 fallback+聊天零拆行，钩集须扩 5 类拆行调用方；格式码保真成立（&-带无 toLowerCase）；代理对 Beta 静默丢/&-带 AIOOBE 须代际门控；阴影幂等 Confirmed；④ 矩阵冻结 16 行；附带翻案 1.1 GuiScreen=ug） | 替换点选位判据 | 🔶 静态完成，④ 执行矩阵 |
| ⑥ | [classloader-visibility.md](./classloader-visibility.md) | 资源可见性探针（**静态+无头实证批完成 2026-12-05**：四代字体链全=Class.getResourceAsStream(绝对)；append 后注入页/词典件/词典类 4/4 代全可见、对照零假阳性、ImageIO 端到端；副产品=签名 jar 默认包混装硬约束【agent 类必须具名包】；Applet 形态挂 ④） | **H4** | ✅ 桌面直跑路径 Confirmed（活体复核待 ④） |
| 补 | [lang-lower-bound.md](./lang-lower-bound.md) | lang 系统 Beta 带下界（**补充批完成 2026-12-05**：下界=**b1.0**、全带在场无缺口；stats_US 新增于 b1.4；b1.0 消费类=平台缺省字符集、String.format 自下界即在场；lang 替换路线仍被字符集封死——Phase 1 profile 三级台阶输入） | 带内 lang 边界 | ✅ 完成 |

## 案卷纪律（续用 MCWorldAgent verscan 格式）

- 每案卷四段式：**现象 / 证据行 / 判决 / 置信级**。证据行必须可复跑：javap 输出（带 jar SHA1 + version id）、miss-log 归档指针、截图落 `out/<run>/` 的相对指针。
- 逐版形状详表归 `docs/compatibility/verscan/`（一版一卷，与案卷索引互链）。
- 结论与 README 假设冲突时，以实 jar javap + 活体双证为准，回写 README 假设表转正/证伪——**不许为保设计而迁就证据**。
- 对外案卷不写本地绝对路径（姊妹仓用 GitHub 链，本地工作台匿名引用）。
