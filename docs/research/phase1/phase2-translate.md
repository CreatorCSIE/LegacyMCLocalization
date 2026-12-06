# 案卷⑭ Phase 2 translate 腿批 + b1.1 font.txt 供给面（Phase 1 · Phase 2 开工）

> 判决对象：① b1.1 缺陷带 font.txt 供给面（取证+产线落地，**活测挂账**）；② 成就 tooltip 悬案翻案（静态取证）；③ translate 腿实现（通用模板引擎+药水拼接腿，烟雾+历史语料台架全验，**活测挂账**）。
> 批状态：**静态/烟雾收口（2026-12-06）**；活测面全挂（用户指令"活测挂着不动"）。
> 复跑：`python scripts/glyph_pack.py --native --out out/phase1/res`；烟雾=标准链（Smoke TPL-D）；语料台架 `out/phase2/TplCorpus.java`（真实词典×历局 misslog MISS 全量回放）。

## 一、b1.1 缺陷带取证与供给面

**缺陷形态实锤**（b1.1-1245 全 jar 扫描 + `dm` 反汇编）：

- 字符表类 `dm` 静态初始化腿读**默认包根** `font.txt`（`Class.getResourceAsStream("font.txt")`、UTF-8、跳 `#` 行、余行拼接→`dm.a`）。
- 资源缺件时 `getResourceAsStream` 返 null → InputStreamReader 构造 NPE → **被异常表吞掉 → `dm.a=""`** → 全字符表空 → 文字不可见=官方原版固有缺陷。
- 缺件 jar=b1.1-1 / b1.1-1245 / b1.1-1255 / b1.1-2 四枚；**b1.1_01=官方修复版**（只补资源零代码改动，用户拍板直接取其为供给源）。
- 供给内容=**b1.1_01 font.txt 字节原样**（252B、sha1 前缀 `5C8CA6345268`、注释头+9×16=144 字符原表层，与 M2c "原版 144" 账同源）。

**遮蔽安全性三方实证**：

| 带 | 判据 | 结论 |
|---|---|---|
| b1.1_01→rc1 全带 | font.txt 逐 jar 哈希=**全同**（252B 同 sha1） | res jar 遮蔽=零行为变化 |
| b1.0 / b1.0_01 / b1.0.2 | 全 jar 扫描无 `font.txt` 字面量消费类 | 供给纯惰性 |
| Classic / Infdev / alpha（c0.30/inf-20100327/a1.2.5 抽样） | 同上无消费腿 | 惰性 |

- 通路=与 M0 字形遮蔽同机制：`-Xbootclasspath/a` res jar 根位 `font.txt`，dm 由 app CL 加载、`getResourceAsStream` 先委托 boot CL → 缺件版命中供给、在场版遮蔽同字节。
- QCL 三态 premain 探针复核：探针数 font.txt 内 CJK(>255) 字符、阈值 >100；补带件 CJK=**0** → 零误报（"自产 res jar 不含 font.txt"旧前提作废，改判"含但 CJK=0"）。
- 产线：`glyph_pack.py --native` 新增 `--b11`（默认 `%APPDATA%\.betacraft\versions\b1.1_01.jar`），font.txt 字节原样入 res jar（223→224 项）；b11 件缺席时 WARN 降级不阻断。
- **活测挂账**：b1.1 四枚缺件局（预期=文字恢复+字形层正常）待下批。
- **范围定位注记（2026-12-06 用户拍板）**：本供给=**注入面先决条件**（空 charset 同杀本件 ASCII 腿——core()/widthOf() indexOf 表腿依赖 charset，不补则该带根本不可注入）+ **官方修复回灌**（b1.1_01 即纯补资源零代码，本件同形态），**非通用 bug 修复责任**——游戏自身历史 bug（`Score: &e` 等）维持忠实保留定案不变，不因本先例扩权。

## 二、成就 tooltip 悬案翻案（案卷⑬§五"疑未钩绘制入口"证伪）

静态取证（b1.9-pre6 全 jar 扫描 + `qa` 反汇编）：

1. **`Need to craft and place a ` 字面量不存在**——pre6/b1.8.1/b1.7.3/rc1 四枚 jar 的 class+lang+txt 全扫零命中；"qg 类硬编码实锤"旧判**翻案**（该串系可读源码工作台记忆噪声）。
2. requires 面真身=**lang 模板键**：`stats_US.lang` `achievement.requires=Requires '%1$s'`（b1.7.3 起在场）。
3. 消费腿：`qa`（成就屏）→ `cn.a("achievement.requires", [abc.f])` 运行时格式化（案卷⑤时序同律：实见串已格式化）→ 宽度腿 `mf.a(String,I)` → 绘制腿 **`mf.a(String,IIII)V`=drawSplitString=split 钩已覆盖**。"未钩绘制入口"嫌疑**证伪**。
4. 出场史复核：misslog 历局 **Requires 有出场**（pre6-run1 16 行 / b1.8 9 行 / rc1 13 行）——"复合串从未出现"系只查了单局（案卷⑬§五误记，本卷更正）。
5. 内层名=`abc.f` 原英文（格式化 args 不递归翻译）→ 需捕获段内译=translate 腿职责。

## 三、translate 腿实现（L10n.java，`tpl=off` 可关）

**通用模板引擎**（词典 `%N$s`/`%s` 占位行→运行时规则）：

- 构建：init 时解析 en 模板为字面锚序列（前缀+中间段有序+后缀）+ zh 模板为重组段；占位数 ≤2、**字面锚总长 ≥6**（防过松）、en/zh 占位编号集相等才入表；锚长降序=最具体先配。
- 匹配：前缀锚 startsWith、中间锚 indexOf 顺序推进、后缀锚收口（pos==len）；捕获段 1..48 字符。
- 捕获策略：exact 查典，**miss=透传**（人名/数字/未收录名面 DNT 天然成立：`Requires 'Unknown Thing'`→`需要"Unknown Thing"`）。
- 时序位：尾空格腿后、**SEG 前**（模板=精确规则，优先于启发式段译）；§ 前导码复用 pc 芯。
- 幂等：输出入 SEG_OUTS 透传面（split 内层逐行重绘/阴影双绘不重翻不记 miss）；唯一串记忆化 8192 上限（同 SEG 纪律）。
- 局部 fail-open：模板腿自身异常=返 null 落回 SEG/MISS，不触发整机停用。

**药水拼接腿**（ItemPotion 硬编码 `"Potion of "+效果名[+" II"]`，无 lang 模板在场）：

- alias **从既有 18 行 `Potion of X`→`Y药水` 词典行派生**（零新增词典行）；`X II` 剥级查表、`Splash Potion of X`→`喷溅型X药水`（1.9.4 裁定源 D3 喷溅型）。
- 未知效果名不套（alias miss→落回原样），全字面行 exact 天然优先。

**遥测**：STAT 扩 `tpl=`/`distinct-tpl=` 两段；misslog 新增 `L10N|TPL|<count>|<observed>` 段（格式冻结续卷）。

## 四、验证（全静态/无头，活测挂账）

- 烟雾：BUILD-OK；SEG-D 13 全过（回归无损）；**TPL-D 9/9 PASS**（Requires 内译/名透传/死亡模板/断尾片段保护/药水 II/喷溅/未知效果不套/全字面优先/输出幂等）。
- 历史语料台架：14 枚 misslog 全量 MISS distinct=**1090** 串 × 真实 784 词典回放 → changed=**143 全数定性合理**（Requires 模板面全译、历批新词典行回补面、§f 剥码面、SEG 既有面），**零误伤**（世界名/唱片/时间戳/URL 面全数原样）。
- 断尾片段 `Requires 'Monster `（split 换行产物）=后缀锚不配、SEG 无键不配 → 原样保护实锤。

## 五、销账与挂账

| 项 | 判决 |
|---|---|
| Limit Framerate: OFF 值联动面（案卷⑬§五） | **销账**：`Limit Framerate`→`限制帧率` 扩版批已入典，SEG 规则1b 值半键同译腿兜住（烟雾 `Music: OFF`→`音乐: 关` 同形实锤）；历局 SEG 账（b1.0/b1.2/b1.5）即此腿 |
| `Requires 'X'` 混排裁决 | 模板腿整译 `需要"X"`（26.x 权威值），SEG 规则2 `' ` 腿降为**兜底面**（仅断尾/无尾锚形态触发）——半英半中混排面消除 |
| 死亡模板面 | 引擎就位（`%1$s drowned` 等 18 行激活），实屏挂账 |
| b1.1 供给面活测 / pre2 药水 / 喷溅实屏 / 成就屏实屏 | 全挂账（用户指令：活测挂着不动） |

## 六、复盘固化（四案合并，2026-12-06 用户拍板落 AGENT.md）

漏抓字符串常量翻译点/复核面全靠用户点名的四案根因：**A 结构性盲区**（硬编码轨静态枚举工具未建，ldc 全量铺开=既定第三阶）、**B 证据纪律**（否定账未走穷尽扫描：`Need to craft`/单局误判全史/漏扫主源）、**C 来源不分层**（工作台噪声入判决位）、**D 目标假设未审**（1.1 zh 默认=译名权威，通路验证严、目标验证缺——派生保真≠译名正确）。总偏差=把"管线正常"当"输出正确"。

对策 1-4 已固化为仓根 **AGENTS.md**（否定判定证据行/证据分层标签/定案必带全量对账/输出侧验证+工程纪律摘要；含本地取证路径附录 A=禁提交，已入 `.git/info/exclude`），对后续全部会话自动生效；本卷为其判例源。
