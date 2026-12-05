# 案卷① 绘制入口形状矩阵（Phase 0 · 静态批）

> 判决对象：**H1**（各代存在跨代指纹可命中的"完整可见串最早观测点"）+ **H3**（布局期宽度风险）。
> 取证纪律：实 jar javap 唯一事实源；可读树仅结构对照（映射偏移已实锤，见 §4）；逐版详证见 [`docs/compatibility/verscan/`](../../compatibility/verscan/)（13 件）。
> 批状态：**静态侧完成（2026-12-05，三批并行取证）**；活体复核与 QCL 排除变体采样欠账（§6）。

## 1. 采样集与证据基线

13 版全为**原始件**（SHA1 对榫 version-index.md 索引行，逐件记录于 verscan 详卷）：

| 代带 | 版本 | FR 实名 | drawString 核心 | 宽度方法 | 字宽表来源 | 格式码 |
|---|---|---|---|---|---|---|
| Classic | c0.27_st | `c.k` | `a(...IIIZ)V` 私有核 | `a(String)I` | ctor 扫 `/default.png` 128 字形 | **`&`(38)** |
| Classic | c0.30-c | `e.l` | 同上（方法体逐字节同 c0.27_st） | 同上 | 同上 | **`&`(38)** |
| Infdev | inf-20100327 | `c.k` | 同上 | 同上 | 同上（+显示列表 288 项，仅覆盖 0-255） | **`&`(38)** |
| Beta | b1.0 | `mi` | `a(String;IIIZ)V` 核 | `a(String)I` | ctor 扫 `/font/default.png` 256 | **§(167)** |
| Beta | b1.5_01 | `rf` | 同型 + split/行高新面 | 同上 | 同上（字符表外提 `fe.a`←`/font.txt`） | §(167) |
| Beta | b1.7.3 | `sj`（复核 MCWorldAgent 钉**成立**） | 同 b1.5_01 | 同上 | 同上（表类 `fp.a`） | §(167) |
| Beta pre | b1.9-pre1 | `lc` | `a(String;IIIZ)V` | 同上 | ctor 扫 `/font/default.png` | §(167) |
| Beta pre | b1.9-pre2 | `lf` | 同上 | 同上 | 同上 | §(167) |
| Beta pre | b1.9-pre3-1402 | `ls` | 同上 + `(String;IIIIZ)V` 重载入世 | 同上 | 同上 | §(167) |
| Beta pre | b1.9-pre4-1435 | `mc`（≡pre4-1434 别名件） | 同 pre3 | 同上 | 同上 | §(167) |
| Beta pre | b1.9-pre5 | `mb` | 同 pre3 | 同上 | 同上 | §(167) |
| Beta pre | b1.9-pre6 | `mf` | 同 pre3 | 同上 | 同上（**字段字母 b→d**） | §(167) + **§k 首现** |
| 对照† | 1.1 | `mq`（核方法私有化） | 同型 | 同上 | **三源**：`d` 像素扫描 + `e`←`glyph_sizes.bin` + `f` 页纹理缓存 | §(167) + bidiFlag 入口重排 |

† **1.1=对照代非注入面**（注入面止于 Beta/RC 带；1.1 官方自带 unicode 页+lang 体系，本仓取其作 Z1 资产源与语义锚）。采样集内 1.1 各行证据仍有效——作上界对照与词典侧依据。

"1.0_17"**判噪声销案**（2026-12-05 用户判决）：version-index.md 无此版本行（索引规则 4=未列出即不存在），疑似 a1.0.17 系讹写混入立项采样表——release 代表=1.1 已在册，1.0.0 带如需取证走本地 `1.0.0.jar` 或 MCWorldAgent RC 案卷续证，不欠"1.0_17"的账。

## 2. H1 判决：静态侧**暂立**（13/13 全命中，待活体转正）

- 每代绘制入口公共方法（`a/b(String,III)V` 系）**均拿到完整 String**——null 检查后才进 charAt/循环，§/& 未拆。"最早可观测完整串"钩点跨代存在性成立。
- 跨代形状共性（指纹特征集候选）：① `int[]` 字宽表字段 + 构造期 `sipush 256; newarray int` 模式；② `(Ljava/lang/String;III)V` 双方法（shadow/plain 对）；③ `(Ljava/lang/String;)I` 宽度方法；④ 方法体 `sipush 167`（或 38）+ `ldc "0123456789abcdef"`。
- **代际差异必须入指纹**（否则假命中/漏钩）：
  - **格式码断代**：Classic/Infdev 用 `&`(38)，b1.0 起 §(167)——**单一 § 判据在 Classic/Infdev 全盲**（本卷最重要判决之一，直接改写 Phase 0 ⑤ 测试矩阵与 DNT 层措辞：格式码族=`&`/§ 双代）。
  - **返回型断代**：Beta 全带 drawString 系 **void**（b1.7.3 实测证伪"b1.7 代返回 int"说——int 返回属 1.2+）；1.1 核方法私有化。
  - **显示列表上限**：infdev 0327 字形列表仅覆盖 0-255，CJK 越界须先走字形层手术（与 QCL 256→4096 补丁同题）。
  - **§k 随机码 pre6 起**：等宽打乱循环（`vf.a` 字符池 + `d[idx+32]` 等宽约束）——译文过 §k 段语义=官方"打乱"效果，DNT 名单须含 §k 段。

## 3. H3 判决：**风险坐实**（13/13 布局期先算宽全版实锤）

Gui 系（`drawCenteredString` 等价物）与按钮绘制在调用 drawString **之前**先调 `a(String)I` 算宽再定 x（`width→x-=w/2→drawStringWithShadow`）。**只钩绘制入口修不了居中偏移**——钩点选型必须双钩：绘制方法 + getStringWidth，且 width 内 §/& 跳码逻辑与译文保持一致（译文含 § 码原样保留时宽度自洽；纯 CJK 串宽度由字形层 glyph_sizes 供给）。
→ 状态：H3 从 To Verify 转 **Confirmed（风险成立）**，对策=双钩方案记 Proposed（待活体）。

## 4. 映射偏移实锤（MCWorldAgent 纪律兑现）

- **同字母跨版撞车**：`mb`=pre1 的 Gui、pre5 的 FontRenderer；b1.7.3 jar 内另有无关类 `mi`/`rf`（恰是 b1.0/b1.5_01 的 FR 字母）——**按字母跨版沿用必错钩**，逐版独立钉兑现纪律。
- **pre5→pre6 整体重映射带**：FR mb→mf、字宽表**字段字母 b→d**、Gui nb→nf、CAC vb→vf、ST aam→aaq、根类数 927→933（与 MCWorldAgent 927/930 判决量级吻合）——**字段定位必须按 `[I` 类型+初始化模式，禁按字母**。
- **c0.27_st→c0.30-c**：方法体逐字节相同但类字母整体偏移（`c.k`→`e.l`）——形状指纹（方法体模式）天然免疫，字母表不免疫。
- 别名件实锤：b1.9-pre4-1435 ≡ pre4-1434（SHA1 同）——索引规则 11 兑现，SHA1 门禁先行有效。

## 5. 钩点选型建议（Proposed，待活体批转正）

1. **主钩**：FR 公共 `drawStringWithShadow`/`drawString` 包装层（`(String,III)V` 对）——完整串在手，shadow 委托的同串双绘在此层天然幂等（译文替换一次、两绘共用）。
2. **副钩**：`getStringWidth(String)I`——H3 布局期宽度一致性。
3. **指纹**：类级=`[I` 字宽表 + `sipush 256;newarray` + `ldc "012345669..."` 格式码表串 + 绘制方法对描述符；**禁字母锚**（§4 三条实锤）。与 MCWorldAgent 契约 C1 的 SHA 键挂接：本件字体槽指纹 JSON 按 jarSha1 独立成表，不与其世界腿钩表混存。
4. **代际分带**：`&` 带（Classic/Infdev）与 § 带（Beta+）两套格式码常量进词典层配置，非两套钩。

## 6. 欠账清单

| 项 | 说明 |
|---|---|
| 活体复核 | 静态 13/13 ≠ 活体——钩点实跑（b1.7.3/1.1/inf-0327 三档起步）挂 Phase 0 ④ |
| QCL 排除变体采样 | README ①要求的 1~2 个 QCL 排除清单变体未采（需先抽 Seashore `LegacyChinesePack` 排除表） |
| 1.0 带补采 | 1.0.0/1.0.0.0 语料在库未采（1.0_17 已判噪声销案，见 §1），下批补钉或续用姊妹仓 RC 案卷 |
| pre2 对账 | MCWorldAgent `b1.9-pre2.md` **实际在场**（取证 agent 全盘检索误报缺失）——本批自钉 `lf` 与其对账后记 |
| Alpha 带 | 采样跳带（Beta 直钉），a1.x 字体面形状由 MCWorldAgent verscan 案卷补录或下批自钉 |
