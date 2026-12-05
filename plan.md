# LegacyMCLocalization 开发计划（挂账卷·未冻结）

> [!WARNING]
> **本卷现为骨架挂账状态，非冻结路线。** 按立项纪律（README 假设表 H1-H5 + 状态标记），完整路线图待 Phase 0 ①-⑥ 出证后起草冻结——绘制入口、命中率、字宽、共存边界四项判决直接决定模块划分与阶段排序，先写即推测。已定基线（戒律/姊妹仓契约/Phase 0 计划）以 [README.md](./README.md) 为准，本卷不重复。

## 1. Project Overview（已定）

目标：Classic → Beta/RC 带运行期本地化 javaagent（绘制期查表 + 派生词典 + 覆盖遥测）。非目标：不重写引擎文案、不写版本 jar、不做启动器、双向文字（ar/he）不承诺。

## 2. Design Principles（已定，见 README 戒律）

Fail-open（miss=原样通过，异常=永久惰性停用）· 零写版本 jar · 取证先行（未登记即不支持）· 不分发官方资产。

## 3. Reference Documents（已定）

README 姊妹仓索引（GitHub 链）+ 本地取证工作台（匿名引用）；Phase 0 案卷索引 [docs/research/phase0/README.md](./docs/research/phase0/README.md)。

## 4-12. 待 Phase 0 判决后起草

| 章节 | 挂起原因（依赖判决项） |
|---|---|
| 4. Compatibility Strategy（版本分代/支持等级） | ① 形状矩阵 H1 + ② 命中率排序 H2 |
| 5. System Architecture（模块关系） | ① 替换点选位 + ⑤ 格式码保真 |
| 6. Dictionary Pipeline（Z1/Z2/Z3 生成治理） | ② 三分类账（Ambiguous 裁决流程） |
| 7. Glyph System（QCL/unicode 页/字宽） | ③ 字宽回算 H3 + ④ QCL 三态边界 H5 |
| 8. Runtime Integration（premain/ClassLoader/agent 共存） | ⑥ 资源可见性 H4 + Transformer 顺序实跑 |
| 9. Development Roadmap（Phase 1+ 阶段） | 全部依赖 Phase 0 结案 |
| 10. Validation Strategy（转正条件/验收标准） | ② miss-log 占比表 = 转正排序依据 |
| 11. Risks and Open Questions | H1-H5 结案后重写（证伪项转教训档） |
| 12. Future Extensions | Deferred，不预写 |
