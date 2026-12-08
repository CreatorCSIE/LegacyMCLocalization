# 案卷⑱ Infdev Amp-Band GlyphEngine Adapter 接线批（联合门控落地 · 词典 839→842 · Infdev 带判决收口）

> 架构前置=GPT 裁决（2026-12-07，Infdev 接线批批准件）：**翻译 Hook 的安全性不能脱离目标版本原生渲染输入域单独判定**——Beta 词典腿独立安全是 Beta 渲染核特性，不可继承。
> 工程定义=**Infdev Amp-Band GlyphEngine Adapter**：复用 GlyphEngine Core，独立实现 Amp Era Profile，整体替换 Infdev `renderString`+`getStringWidth`（不可拆接线单元）。
> 否决歧路（裁决钉死）：①"复制 Beta GlyphEngine 改两个格式码参数"；②只织词典腿（⑰批实锤 AIOOBE(35831)）。
> 批状态（2026-12-08 收口）：A-F 全链闭合——静态 6 点全带对榫+烟雾全绿+活跑双代表（0327 三笔实屏全过、带尾 0630-1835 零新欠）=**Infdev 带判决收口**（§八）；带外新串只走裁决账不加测。下一批=Indev（0227~0325 并入），Classic 其后。

## 一、阶段 A：Amp Profile 静态建模（实 jar javap 对榫，§2 升实 jar 级）

取证件：`out/phase1/amp/fr-javap.txt`（inf-20100327.jar `net.minecraft.client.c.k` 全量反汇编）。

| 判据 | 实 jar 证据行 |
|---|---|
| 字段形制 | `private int[] a`（唯一 int[]）、`private int b/c`、`private IntBuffer d`（唯一） |
| 方法形制 | `public final a(String,III)V`=阴影入口、`b(String,III)V`=普通、`private a(String,IIIZ)V`=渲染核、`public final a(String)I`=宽法 |
| amp 定带 | 核+宽法 `bipush 38` ×2，**无 sipush 167**；`ldc "0123456789abcdef"`；`sipush 288 + glGenLists` |
| ctor 上传面 | 仅 `getTexture(String)I`——**无 BufferedImage 上传腿**（beta=ji.a 系）→ CJK 页纹理走 selfUpload 回退（既有 GL11 LINEAR 路，非新面） |

**Amp Profile 四差异腿**（vs Beta，全部实 jar/工作台双对榫）：
1. 格式码引导符 `&`=38（Beta=§167）；颜色索引/clamp15/阴影区+16 语义**同构**（共用 Core）。
2. ASCII 腿=display-list **直索引** `base+ch`（288 列表原版 ctor 全烘焙）；无 charset 映射、无 +32 偏移。
3. 阴影遍 `(color&16579836)>>2` **不保 alpha**，glColor4f α≡1（Beta 保 alpha）。
4. 宽法=`charWidth[ch]` 直表（Beta=charset.indexOf→widths[pos+32]）。

**关键修正（活屏实锤，本批自纠 1 案）**：直索引安全域初判 `ch<256` **过宽**——原版纹理=CP437 位序 256 格表，Unicode 码点≠格号（©=U+00A9 画成 169 格他形=偏移，用户实屏点名）。收口=与 beta 表扩展区乱码判决同构：**ASCII 腿只认 `ch<0x80`，≥0x80 一律 CJK 腿取 unifont 正字形**（core/width 同门，H3 双钩一致律不破）。128-255 原版零宽怪癖不再继承（该域原版永不喂串，喂入方=译文面）。

## 二、联合门控实现（GPT 风险 C 落地）

`FrTransformer.transform()` amp 分支：
- `ampBand && !(GlyphEngine.isEnabled() && glyphReadyAmp() && !qcl)` → **整类返回 null**（词典腿同闭，保原文）——fail-open 语义废除，改能力门控。
- 织成 → 渲染核+宽法 BodyReplacer 整体替换（双方法不可拆）+ 绘制对词典钩放行；`glyphReadyAmp()`=glyphReady 去表腿判据。
- 运行时降级只在 GlyphEngine 内部（cjkDead 停 CJK 腿、ASCII 续），**绝不退回原版整串路径**。
- QCL 面：amp 带 qcl=present → 同样整类 gated（禁在裸索引核上只织词典）。

遥测口径：`PROFILE|...|action=gated|reason=adapter-unweavable|glyph-res=absent|shape=partial`（gated 局自证缺项）；`FR|...|profile=infdev-&|...charset:amp-direct,uploader:self`（织成局）。

## 三、烟雾账（全绿，`Smoke` amp 断言组）

- **AMP-WIRE**（ASM 按 desc 匹配，禁混淆实名锚）：核→`GlyphEngine.render`、宽→`L10n.hook`+`GlyphEngine.width`、绘制对→`L10n.hook`。
- **AMP-WIDTH**（Unsafe 免 ctor 实例化织成类+合成 charWidth 表，GPT 渲染验收集宽度面）：`Options`=42、`&9Options`=42（& 跳2 原版语义）、混排=42+4+CJK、`&`/`&&`/空串=0、**U+8C17**（首试崩溃原字符）=9 不崩、**©-width=5**（走 unifont 非 169 格直索引=偏移案回归锚）。
- **AMP-GATE**（F 故障注入断言化）：`setEnabled(false)` → 整类 null+FR_INFO 不注册。
- GLYPH-WEAVE/IDEMPOTENT/SEG-D/TPL-D 全过；**beta sj 回归全绿**（charset/uploader 面零变化）。

## 四、活测账（阶段 E）

- 局 1（崩溃复验）：`profile=infdev-&` 织成，CJK 页批量上传（0x8B/0x52/0x4E…），**无 AIOOBE/无 glyph-cjk-dead/无 fatal**——首试崩溃面消失。
- 局 2（© 修复复验）：**`glyph-page=0` 首现**（© 所在 Latin-1 页经 CJK 腿上传=修复活证）；导航面全过：主菜单/选项/Controls/存读屏/世界列表（HIT 12 枚：Done/Controls/Cancel/Select world/Delete world.../Options…/版权行/单人多人/教学世界）。
- misslog 12 distinct 裁决（词典 839→**841**）：
  | 面 | 枚数 | 判决 |
  |---|---|---|
  | `Save location:`/`Load location:` | 2 | **入典**（SEG 规则1 前缀标签，Z2 自译，era=Save/Load level 保存/加载系；键名提示透传） |
  | `When it's finished!`/`All inclusive!` | 2 | DNT-splash 既有政策（⑯§一 103 枚批量判续账） |
  | `Allocated memory: %`/`Free memory: % of %MB` | 11 形 | DNT-debug 续账——**屏归属改记**：⑯§六撤行案针对 beta F3 overlay 腿；infdev 同串坐 **GuiMainMenu 常驻角标**（workbench L70-73+实 jar 串面），政策结论同型（调试数值面忠实保留），屏级定性已按戒律分账 |
  | `World N (X MB)` | 5 | DNT 漂移保护（世界名+数据行族，expand-beta 先例；R2 8 字符阈设计内透传） |
- **误判自纠 1 案**：局间曾疑 `Generating level...`/`Saving chunks` 旁路（截图见英文+misslog 无账）——实为**另一项目活测窗+截图不全**（用户判明）；实 jar/LegacyFix 26.10/26.11 三向字节扫零命中为旁证。教训入纪律：**旁路判定前先核窗口归属与截图全幅**。

## 五、输出侧验证（§5 戒律：这批输出错了什么）

- 错了：① amp 直索引安全域初判 `ch<256` 过宽（© 偏移上屏才收口——静态对榫未预见 CP437 位序面，实屏 oracle 再证不可替代）；② 旁路虚警耗一轮三向 jar 扫。
- 通路证据：烟雾全绿+两局活跑无异常+HIT 12 面=织入/门控/渲染通路。
- 未证面（挂账）：① 实屏 © 字形终验（末跑局用户目验）；② 存读屏 R1 输出形（`保存位置: RETURN`）待末跑局 HIT/SEG 账；③ 游戏内面（聊天/签名/F3 式串）infdev 局未导航；④ Classic 带（c0.30 系）同 Profile 适用性未静态对榫——ampBand 已覆盖其定带，但 Classic FR 形制差异（如字符表/列表数）未逐版核。

## 六、挂账与后续

- ~~末跑局实屏复验~~ **三笔全过销案**（用户复验 2026-12-08：拉伸锐度=NEAREST 修复活证、`Loading chunks` HIT、© 终验）。
- **Infdev 带试点面定案（用户口径+代表带方法论）**：0227~0325=Indev 键多，**并入 Indev 批**（键差集走裁决账）；0327=合理第一测试面（已收口）。静态形制探针**全带 6 点闭合**（version-index 原始件口径：0327/0420/0616/0629/0630-1340/0630-1835 全 band=amp+glyphReadyAmp=true；混淆名漂移三族 `c.k`/`ef`/`ej`——禁字母锚纪律直接命中）→ **中带免活测**，活面=**带尾 1 局 inf-20100630-1835**（Notch 更名 Alpha v1.0.0 边界件，alpha 带 a1.2.6 对照局同构；顺带=ej 族跨混淆名活证）→ 过则 Infdev 带收口宣告。
- **批次序（用户定案 2026-12-08）**：下一批=**Indev**（0227~0325 并入面+Indev 带本体键差集），Classic 带其后（先 §一 同式实 jar javap 对榫 c0.30 系，差异腿成立才放织）。
- Infdev 游戏内面（聊天/签名/调试串）常规窗。

## 七、用户复核圈（同日追加，实屏点名两案+末跑账）

- **末跑局全账（misslog 终版）**：STAT calls=2.06M/HIT 22/**SEG 21**——① **R1 活证销 §五②**：`SEG|Save location: RETURN` ×22694（前缀行入典生效，键名透传形实见）；② **游戏内面活证销 §六**：HIT 含 Game menu/Quit game/Back to game/Change world.../Are you sure you want to delete this world?/Yes/No/- empty -/Delete world（用户实屏图=暂停菜单四键全中文上屏）；③ distinct-miss=3046 **虚高**=`C: n/6272. F: n, O: n` 区块调试角标族逐变体记账（beta F3 misses 虚高教训续账，DNT-debug 同政策，非欠账）。
- **新键 1 枚（用户点名，词典 841→842）**：`Loading chunks`→`加载区块中`（0327 形态=Saving chunks 前形态，javap 实 jar 串面在场；镜像 L784 Saving chunks 同族+Load level 加载系同词；`Loading level` 已在典 HIT 活证）。
- **字体劣化案（用户实屏点名，本批自纠 2）**：窗口拉伸后 CJK 字**边缘发虚**（实屏图：世界像素锐利、仅译文软=同源判据）。根因=selfUpload 回退腿 **LINEAR 过滤**——Beta 带主路=游戏 `ji.a`（NEAREST，QCL 基准），回退腿在 beta 从未活跑暴露；amp 带 ctor 无上传腿**恒走 selfUpload**，非整数 GUI scale 下采样落 texel 间→糊。修复=NEAREST 对齐权威基准（GlyphEngine selfUpload+类注记）；复验局=拉伸窗口看字形锐度。教训入纪律：**回退腿=未验面，带切换改变其触发频度时必须重审**（§五"输出错了什么"活例）。
- 复验局账（待跑，旧局占用 stdout 需先关窗）：劣化销案与否、`Loading chunks` HIT、© 终验（§五①）一并收。

## 八、带尾对照局收口宣告（inf-20100630-1835，2026-12-08）——**Infdev 带判决收口**

- 织入：`FR|ej|profile=infdev-&`（**跨混淆名注入活证**：0327=`c.k` 族→带尾=`ej` 族，字段形制 b/d/c/a 同构，禁字母锚纪律收益实锤，alpha 带 `FR=ls` 教训同型再证）。
- 账：STAT calls=13.5M/HIT 12/SEG 21（`Save location:` R1 前缀腿跨名活跑）/distinct-miss=12 **全 DNT 零新欠**（`Uses LWJGL!`=splash 族、Allocated/Free memory=DNT-debug、World N=漂移保护）；`glyph-page=0` 再现=© 腿带尾活证；全程无异常。
- **收口口径（alpha 带同构）**：静态 6 点全带对榫（§六）+ 活跑双代表（0327 首面三笔全过+0630-1835 带尾零欠）=**Infdev 带判决收口，带外新串只走裁决账不加测**。
- **带尾局面账更正（⑲批用户点名，2026-12-08）**：0630 局导航止于主菜单/选项/世界列表=**暂停菜单面未达**——`Save and quit to title..` 系带内 0630 已在场串（0327 同腿=`Quit game`，带内按钮串漂移），零欠判决只在可达面内成立。该面由 ⑲ a1.0.5 局活证补销（入典），0630 补测暂停菜单=可选复验（⑲§四④）。教训=带尾对照局导航必须与首面同深（含游戏内面），否则带内漂移面盲区。
- 下一批=**Indev**（用户定案）：0227~0325 Infdev 前段并入+Indev 本体键差集；Classic 其后。
