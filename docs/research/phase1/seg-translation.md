# 案卷⑧ 对策 D 落点：段译兜底（Phase 1 · 实现+活验批）

> 判决对象：⑤卷 §3.1 遗留的拼接复合串覆盖率问题——对策 D（最长键段译）落点拍板与实现。
> 前置纪律（⑤卷已钉）：编辑态闪烁面=砍键 DNT（不走 D）；D 保留给**静态拼接面**（滑条/提示行）。
> 批状态：**完成（2026-12-06）**。落点=**L10n.hook miss 路径**（唯一钩点=宽度/绘制同算法自动满足，⑤卷"替换段宽度与宽度钩同算法防居中歪"要件由此结构成立）。

## 一、落点决策

**规则1 前缀标签**：整串 miss 且 s=`K+": "+rest`、左半 K 为精确键 → 只译 K。
锚定=零误命中风险（"Game Mode: Survival" 不会命中 "Game"——"Game" 后非 ": "）。
目标面=滑条行（词典实测在场键：Music/Sound/Graphics/Controls 等短标签，规则1 不设最小长度）。

**规则2 值段最长键**：整串 miss 且 s 含复合分隔符（`": "` / `" ("` / `", "`）→
按长度降序扫描合格键（≥8 字符、无 % 占位）做词边界匹配（前后非字母数字），首个命中就地替换。
分隔符在场门控=**漂移原子串保护**——活证依据：b1.7.3 实见 "Mods and Texture Packs"
（值漂移样本）含 13 字符在场键 "Texture Packs"，若无门控直接段扫=半英半中按钮（⑤卷 R8 症状）。

**记忆化**：每唯一 miss 串扫一次（SEG_CACHE，""=负缓存；上限 8192 停写=编辑态无界串降级不扩散）。
活证成本面：calls 19.4M vs distinct 19+1——扫描量=去重面，帧热路径仅一次 map 查。
**幂等**：段译输出入 SEG_OUTS 透传面（阴影双绘不记 miss 不重扫，与 dictValues 同款）。
**遥测**（miss-log 格式 Phase 1 第二次修订，④M1 冻结面加段）：`L10N|SEG|<count>|<observed>` +
STAT 尾 `|seg=..|distinct-seg=..`；**MISS 语义不变**（整串查表 miss 原样计数，基线可比性保留）。
**开关**：`seg=off`（config/命令行同款，默认开）。

## 二、证据

**烟雾（真实词典形状，6 断言全过）**：`SEG-D=PASS`
值段（`Will be saved in: New World`→`…新世界`）/前缀（`Music: 100%`→`音乐: 100%`）/
漂移保护（`Mods and Texture Packs` 原样）/无键复合（`World4 (…)` 原样）/整串优先/负缓存幂等。

**活验（b1.7.3 创建世界屏，用户手导导航——合成输入被 DirectInput 吞，Robot/SendInput 均不可达，
工具链欠账见下）**：
- 上屏实见 `将会保存于: New World`（`shot-seg2.png`）——规则2 命中 17 字符键 "Will be saved in:"，
  值 "New World"=用户世界名非键，保留英文=正确语义；无宽度错位。
- 同屏整串面全中（创建新的世界/世界名称/留空以生成随机种子/取消）——D 不抢整串（查表优先）。
- 编辑框初值 "New World" 原样透传（无 ": " 分隔符→规则2 门控外）——④ C4 DNT 判决一致性实锤，无闪烁。
- 遥测：`SEG|9441|Will be saved in: New World`、`STAT|…|seg=9441|distinct-seg=1`。

**活验补样（选项屏，规则1 面）**：SEG 六行实见——`音乐: OFF`/`音效: 100%`/`鼠标反转!: OFF`/
`鼠标灵敏度: 100%`/`难度: Normal`（`shot-seg3.png`；标签半译、值半保留=规则1 设计边界；
OFF/ON 系在场键但 3 字符<规则2 门槛且规则1 只译左半；Normal=AMBIGUOUS 多义已过滤出交付表）。

**规则1b 值半同译（用户拍板"先看行为"→行为验收"其他都没问题"）**：
`": "` 右半为精确键时一并译（`音乐: 关`/`难度: 普通`/`可视距离: 普通`）。
活证（`shot-seg4.png`+`misslog-seg4`，distinct-seg=36）：视频设置全行中文化，
唯 `Graphics: Fancy` 值半未译——`Fancy` 系 AMBIGUOUS 碰撞（graphics.fancy=高品质 vs
potion.prefix.fancy=花俏的，1.1 zh_CN.lang 官方对榫）。
**curated 人工补行**（plan"Manually maintained supplements"通道首例）：
`Normal→普通`（options.difficulty.normal，b1.7.3 消费面仅难度）、
`Fancy→高品质`（options.graphics.fancy，potion 面系 1.1）——AMBIGUOUS 行保留原位
（派生器再生不互踩），class=OK 入交付表。
风险面实测：值半键碰撞在 b1.7.3 面为零（四键 curate 判据=该代消费面封闭枚举）。

## 三、判决

| 对象 | 判决 | 置信 |
|---|---|---|
| 对策 D 落点 | **拍板+实现+活证**：hook miss 路径双规则+分隔符门控+记忆化+SEG 遥测+seg=off | **高** |
| 漂移原子串保护 | 活证面兑现（"Mods and Texture Packs" 在 distinct-miss 在场、SEG 面零污染） | 高 |
| ⑤卷 §3.1 D 项 | **关闭**（双规则活样本齐：规则2=创建世界屏、规则1=选项屏；烟雾 6 断言全过） | — |

## 四、欠账

- **规则1b 终验（curated Fancy 后）**：`Graphics: Fancy`→`图像品质: 高品质` 用户目检上屏实见
  （`shot-seg5.png`+`SEG|89166|Graphics: Fancy`）——批收口。
- **值漂移面（"Mods and Texture Packs"）**：用户拍板**后补**（本批不做）——候选对策=代际值补键
  （miss-log 实见串回灌词典），挂 Phase 2 词典维护批。
- **GUI 自动导航工具链**：Robot/SendInput 级点击对 LWJGL DirectInput 全不可达——
  M2b 时代 Click.java 可达性判决**失效**（疑 legacyfix mouse 补丁/驱动层差异），Phase 1 活跑批
  凡需界面导航改**用户手导**或重做工具（raw input 注入级）。
- §k/大写码等矩阵 SKIP 行与本批无关，仍挂 ④ 欠账。
