# Phase 0 取证批 · 案卷索引

立项判决与假设清单（H1-H5）见仓根 [README.md](../../../README.md)。本目录六案卷对应 Phase 0 ①-⑥，逐案卷落盘后回写状态。

| 项 | 案卷 | 判决对象 | 状态 |
|---|---|---|---|
| ① | [draw-entry-shape-matrix.md](./draw-entry-shape-matrix.md) | 绘制入口形状矩阵（静态批 13 版完成 2026-12-05：c0.27_st/c0.30-c/inf-0327/b1.0/b1.5_01/b1.7.3/b1.9-pre1~6/1.1；QCL 变体与 1.0 带、活体复核欠账见案卷 §6） | **H1** | 🔶 静态侧暂立，待活体 |
| ② | [z1-hitrate.md](./z1-hitrate.md) | 派生层命中率分代实测（**静态代理初测完成 2026-12-05**：z1_derive/era_corpus/z1_hitrate 三脚本+en-zh_CN/zh_TW 词典 675 行/语料；beta lang ~90%、硬编码 ~30%、四代 miss 去重 83 串；"Game menu" 漂移样本翻案；活体 miss-log 待 ④） | **H2** | 🔶 初测完成 |
| ③ | [glyph-width-recompute.md](./glyph-width-recompute.md) | 字宽回算预研（**静态仿真批完成 2026-12-05**：四代宽度算法同构性=高、oracle 自测 ALL PASS、溢出风险表——zh 平均窄 44%、按钮零溢出、b1.7.3 宽度塌缩/Classic-Infdev AIOOBE 两症状分代；H3 双钩可行性=成立且分层） | **H3** | 🔶 仿真完成，活体待 ④ |
| ④ | `live-verify.md` | 验证面（b1.7.3/1.1/b1.9-pre 实跑→中文渲染截图→未收录变体自动命中→Android 侧 QCL 已覆盖版本零变化） | **H5** | ⏳ |
| ⑤ | `string-pipeline-fidelity.md` | 字符串管线与格式码保真（测试矩阵：空串/§单·多格式码/%s·%1$s·%d/中英混排/非 BMP/超屏宽/多行/阴影重复绘制） | 替换点选位判据 | ⏳ |
| ⑥ | `classloader-visibility.md` | 资源可见性探针（agent ClassLoader vs 游戏资源搜索路径，getResourceAsStream/getResource 双路） | **H4** | ⏳ |

## 案卷纪律（续用 MCWorldAgent verscan 格式）

- 每案卷四段式：**现象 / 证据行 / 判决 / 置信级**。证据行必须可复跑：javap 输出（带 jar SHA1 + version id）、miss-log 归档指针、截图落 `out/<run>/` 的相对指针。
- 逐版形状详表归 `docs/compatibility/verscan/`（一版一卷，与案卷索引互链）。
- 结论与 README 假设冲突时，以实 jar javap + 活体双证为准，回写 README 假设表转正/证伪——**不许为保设计而迁就证据**。
- 对外案卷不写本地绝对路径（姊妹仓用 GitHub 链，本地工作台匿名引用）。
