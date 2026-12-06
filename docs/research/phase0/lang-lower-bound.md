# 补充案卷：Beta 带 lang 系统下界定位（Phase 0 · lang 边界批）

> 判决对象：**lang（`/lang/*.lang` + 消费类）在 Beta 带的下界**——④ 只钉了两个端点（c0.30-c/inf=0 lang、b1.7.3=2、1.1=56），"是否所有 Beta 都带 lang 系统"未扫带。本卷按 version-index 索引对榫全带扫描。
> 取证纪律：本地原始 jar zip 扫描 + javap 字节码唯一事实源；索引对榫=姊妹仓 version-index.md（行号入证据）。扫描脚本 `out/phase0/_work/scan_lang*.py`（工作台件，不入库）。
> 批状态：**完成（2026-12-05）**。

## 一、现象与判决

**判决：lang 系统下界 = Beta 1.0（2010-12-20），整个 Beta 带（b1.0 → b1.9-pre6）全部在场且被消费。**"不一定所有 beta 都有"的疑虑不成立——带内无缺口；缺口在带外：Classic/Infdev/Alpha 零 lang（④ 已钉 c0.30-c/inf=0）。

| 分段 | lang 资产 | 消费类（每版恰 1 个） | 备注 |
|---|---|---|---|
| b1.0 / b1.0_01 / b1.0.2 / b1.1 系 | `en_US`（1 件，213 键） | `l` | 无 stats_US |
| b1.2 / b1.2_01 / b1.2_02 / b1.3 系 | `en_US`（259→272 键） | `n` | |
| b1.4-1 / b1.4_01 | `en_US + stats_US`（2 件，287 键） | `kt` | **stats_US.lang 新增于 b1.4**（成就/统计腿） |
| b1.5 / b1.5_01 | 2 件 287 键 | `ml` | |
| b1.6 系（→b1.6.6） | 2 件 293 键 | `nd` | |
| b1.7 / b1.7_01 | 2 件 302 键 | `nh` | ④ 卷的 b1.7.3 ST 实名即此系 |
| b1.7.3 / b1.7.3-EA | 2 件 | `nh` | 与 ④ 一致 |
| b1.8 / b1.8-pre1 | 2 件 338 键 | `wv` / `wu` | |
| b1.9-pre3 / pre4 / pre1 / pre2 / pre5 / pre6 / b1.9 | 2 件 | `zo` / `aan` / …（逐版换字母） | 消费类混淆字母逐版漂移，形状同构 |

## 二、证据行（可复跑）

### 2.1 资产在位 + 消费类扫描

```powershell
python out\phase0\_work\scan_lang.py    # 全带官方名（attic+betacraft 双源）
python out\phase0\_work\scan_lang2.py   # b1.0→b1.9 逐版 + /lang/ 字面量消费类探针
# 消费类探针正则（排除 java/lang/ 描述符假阳性）：
#   (?<![A-Za-z0-9_$])/lang/   ← 资源路径字面量（ldc "/lang/en_US.lang"）
```

### 2.2 b1.0 消费语义（字节码实锤）

```powershell
javap -p -c -classpath out\phase0\b1.0 l
#  29: ldc "/lang/en_US.lang" → 31: Class.getResourceAsStream
#  34: new InputStreamReader(InputStream)      ← 平台缺省字符集（无显式 ISO-8859-1）
#  40: Properties.load(Reader)
#  getProperty(key,default) ×2 + invokestatic String.format  ← ST+占位符形态自 b1.0 即在场
#  StringBuilder.append + ldc ".name" → getProperty          ← item.<id>.name 拼接查键同款
```

### 2.3 索引对榫（version-index.md）

- L341 `b1.0 | 已存档 | 有对应jar，为原始版本` → 下界件=原始件，可作事实依据。
- b0.99 系**无索引行**（索引规则 4=未列出即不存在）→ Beta 带起点即 b1.0，下界无更早候选。
- L345-348（b1.1-1245/1255、b1.1_01/02）、L353-356（b1.3-1713/1733/1750、b1.3_01）、L358-360（b1.4-1507/1634、b1.4_01）全部"有对应jar，为原始版本"——本地 `b1.1.jar`/`b1.3.jar`/`b1.4.jar` 无索引行，系重建/副本命名，**不作事实依据**；带内实证由索引在册件承担（b1.1-1.jar、b1.3-2.jar、b1.4-1.jar 均扫得 lang 在场，与同代一致）。
- L343-344：b1.0.2-0836 已丢失；本地 `b1.0.2.jar` 对应 L344 的 0841 原始件行。

## 三、判决与影响

1. **注入面全 Beta 带 = lang 代**：实见 UI 串来自 lang 值（非硬编码 ldc）——Z1 的 1.1 键桥对照在带内每一版都有 lang 侧依据；②卷"beta lang ~90%"初测的适用面覆盖全带（其采样件 b1.7.3 不代表下界，但下界 b1.0 键集更窄=213，命中率只增不减的判断需 ② 补测确认，见欠账）。
2. **lang 文件替换路线仍被字符集封死**：b1.0 消费类用**平台缺省字符集** InputStreamReader（中文 Windows=GBK，英文=cp1252——跨机不确定），b1.7.3 起显式 ISO-8859-1（⑤ 钉）——两态都无法稳定承载 UTF-8 中文值。绘制钩+boot/a 遮蔽路线不因本卷改变。
3. **代际分层输入（Phase 1 profile）**：lang 带内三级台阶——b1.0-1.1（仅 en_US）/ b1.2-1.3（仅 en_US，键增）/ b1.4+（en_US+stats_US）。Classic/Infdev 带（零 lang）与 Beta 带的词典策略分界**不在 Beta 内部**，就在 Beta 起点。

## 四、置信级与欠账

| 论断 | 置信 | 依据 |
|---|---|---|
| 下界=b1.0、全带在场 | **高** | 45+ 件 zip 全扫 + 每版消费类字面量实见 + b1.0 javap 语义钉死 + 索引对榫 |
| stats_US 新增于 b1.4 | 中高 | b1.3_01 无 / b1.4-1 有（两端点间无更多原始件可测，b1.4 前无半成品） |
| b1.0 命中率≥b1.7.3 初测值 | **未测** | 欠账：②卷补 b1.0 语料行（z1 键桥 × b1.0 213 值集） |

欠账：② 补测 b1.0 侧命中率；Alpha 带是否有任何 lang 痕迹未扫（立项范围=Classic→Beta/RC，Alpha 属 ① 采样欠账顺带）。

**2026-12-06 补充（用户确认 + wiki 实据）**：物品 tooltip 同样 Beta 才有（不止药水，全物品面），Alpha 以前均无——与 lang 系统同下界。实据：minecraft.wiki/w/Tooltip History 表 Java Edition Beta **1.0 行原文 "Added item tooltips."**，表格无 Alpha/Classic 条目（即引入点就是 Beta 1.0，此前无记载面）。旁证链同页相邻行：Beta 1.9-pre2 "tooltips now have an outline and rounded corners"、pre3 "Enchanted!!"、pre4 "物品名移入 tooltip"——与案卷⑨ pre2 药水命名面取证时间线互洽。Alpha 带本地化面因此收窄：无 lang、无 tooltip，剩余面仅 GUI 硬编码串 + 字体/字形。
