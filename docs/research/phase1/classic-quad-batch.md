# 案卷㉒ Classic 带批（c0.0.2a~c0.30 · Quad Profile 直系前身实锤）

> 批次序=⑱§六/⑳定案：Classic 最后批；先行条件="§一 同式实 jar javap 对榫，差异腿成立才放织"——**已成立**（见§一）。

## 一、阶段 A：静态对榫（version-index 原始件口径）

**点位 6 点 ScanJar 全 amp 带**：

| 版本 | FR 类 | 形制 |
|---|---|---|
| c0.24_st_03 / c0.25_05_st / c0.26_st | `com/mojang/minecraft/c/k` | amp，glyphReady=false |
| c0.27 / c0.28 / c0.29_01 / c0.30-c / c0.30-s | `com/mojang/minecraft/e/l` | amp，glyphReady=false |

混淆名两族漂移（禁字母锚续账）；c0.19a_06 前**无 FR**（GUI 前代=天然带界，无翻译面可织）。

**实 jar javap 对榫（c0.30-s，`out/phase1/classic/fr-c030-javap.txt`）= 0.31-dev quad 核直系前身**：
- ctor：`int[256]` 只扫 0-127（8px 格 alpha≤128 截断、char32 特判=4）——逐段同 0202；纹理=`b.a.a(String)I`。
- 核 `a(String,IIIZ)V`：`b.c` Tessellator 单例（b()=begin/a(I)=color/a(FFFFF)=顶点/a()=draw）逐字符**全格 8×8 quad**（UV/128.0f、7.99 裁边、坐标 pen 无 Translate）——与 ㉑§一 0202 账**逐腿同构**。
- 格式码：`bipush 38`（&）✓；色表 191/95 老式+**anaglyph 腿在场**（`k.g` 30/59/70 加权——0202 同有该腿，㉑ 裁决不复制=同案沿用）。
- 阴影：`(color&16579836)>>2` 不保 alpha ✓。
- 宽法：`a(String)I` 直表 `a[ch]` **裸索引**（≥256=AIOOBE 同型，⑰ 崩溃面）。

**判决=差异腿清单为空**（vs ㉑ Quad Profile）：Classic 段直接落 `dev31-quad` 门判据（amp+无 IntBuffer+charsetName 空+唯一 int[]+coreTex 钉死）——**GlyphEngine/FrTransformer 零改动**，㉑ 修复面（GL 状态机纪律+0.5 阴影补偿）自动继承。

## 二、启动链验证+活测账（c0.28_01 首局 2026-12-08）

- c0.30-s 上游 json **404 不可启动**（同 0202 案，收录缺失非本件）；**c0.28_01 可启动=带内活测代表**。
- 织入实见：`FR|com.mojang.minecraft.e.l|profile=dev31-quad`——**㉒ 判决"零改动直推"活证**（com.mojang 包名系+混淆名 e.l 族，门判据/禁字母锚双收益）。
- 账：STAT calls=2.88M/HIT 24/SEG 9/**distinct-miss=129**——**126 形=`N fps, M chunk updates` 调试角标族**（beta F3/⑳ 虚高教训三度续账，DNT-debug）；实面 4 枚裁决：
  | 串 | 判决 |
  |---|---|
  | `0.28_01` | DNT-brand（版本行先例） |
  | `-` | DNT（世界列表空占位，同 `- empty -` 系） |
  | `Huge` | **入典=巨大**（Size 值独立上屏腿，QCL en2zh3 Huge=巨大对榫+难度面同词） |
  | `Reading..` | **入典=读取中..**（存读屏阶段串双点 era 形，Load level 加载系同词） |
- 词典 882→**884**。
- 若不可启动面=带内静态收口+gated 自然保原文（㉑ 教训：上游收录缺失不算本件缺陷）。

## 三、挂账与收口

- **复验局（entries=884）**：`Huge`/`Reading..` 新行 HIT 活验+实屏中文形（Quad 渲染 c0.28 面首验已由首局导航过，字形质量待用户圈）——待跑待圈。
- 带内点位覆盖账：静态 6 点（c0.24_st_03/0.25_05_st/0.26_st/0.27/0.28/0.29_01/0.30-c/0.30-s 系）+活测 c0.28_01 代表；c0.30-s/c0.30-c 上游 json 404=收录缺失（记"待判"不加测）。
- **收口口径（⑳㉑ 同式）**：静态对榫差异腿清单为空（§一）+门判据跨包名活证（`com.mojang.minecraft.e.l` 织成）+活测代表局过=**Classic 带判决收口**（待复验局+用户圈销）；带外新串只走裁决账不加测。
- 早期带段：**原判"GUI 前代无 FR"作废（自纠，§1 全称否定单点外推违规）**——用户 4 点活测令下静态补扫实锤 **c0.0.18a_02=FR `b.j`、c0.0.22a_05=`c.h`、c0.0.23a=`c.l` 全 amp 带在场**（混淆名第三四族，禁字母锚再证）；c0.0.12a_03-200018=ScanJar 零 FR 命中（该点证据行，待活测终证——早期件可能入口/形制特殊）。
- **c0.0.23a betacraft json 404 不可启动**（收录缺失记待判，同 0202/0.30-s 案）；c0.0.18a_02/c0.0.12a_03 待逐点试起。
- **c0.0.22a_05 局实屏两案（用户点名 2026-12-08）**：
  ① **块状字案（取证闭环，修复假设待局验）**：织入行正常+`glyph-page=82 tex=3…` 页纹理**独立 ID 上传正常**（㉑ GL 状态机修复在 c0.0.x 有效）+无 cjk-dead——供给腿无罪。**根因=早期带渲染状态差异**：c0.0.22a_05 游戏 FR 核**零纹理操作**（javap 全量仅 `a.a(String)I` 取纹理+Tessellator 五腿，**无 glBindTexture**=单纹理游戏）；quad 带 CJK 腿需 `bindTexture(pageTex)` 切页——若早期 LWJGL/nvidia 组合下页 bind 无效（GL 1.1 上下文/纹理单元行为差异），采样落游戏 128px 字体纹理=CP437 空白格=**实心块**（与 © 偏移案同族：落错纹理取空白/错位格）。**修复候选=quad 腿免 bind**：CJK 页=256 格全格 quad，UV 换格即可——**游戏字体纹理与页纹理不同源，免 bind 不成立**；真候选=**把 unifont 页画进游戏纹理不可行（128 窄条）→ 唯一稳路=页纹理 bind 失败探测**（上传后 getError/纹理尺寸回读，失败=cjkDead 停 CJK 腿保 ASCII，GlyphEngine 既有降级面同 beta cjkDead 语义）——**待用户圈裁决**：若接受"早期 Classic 带 CJK 面降级保 ASCII"=门控收；若要求上屏=新批做页纹理诊断腿。
  ② **Indev 选关面冒号改半角**（用户令）：15 组合行 `尺寸：/主题：/形状：/类型：`→`XX: `（半角+空格）——**渲染域裁定**：quad/display-list 带半角冒号 4px 紧凑、全角 8px 居中落格间=屏发疏；beta lang 面全角维持（`Edit sign message:` 等 7 行不动，lang 域无此几何约束）。
- **0223 存档链补测已收**（⑳§五）：4 新串入典（保存腿实锤）；**崩溃对话框 static-scan 批**（用户裁定免活测）：`Client error`=客户端错误+`The game broke!`=游戏崩溃了！入典，词典现 **890**。
- **活测欠账清单（收口前置）**：早期三点逐点试起+Classic 复验局（Huge/Reading.. 新行 HIT）。
- **崩溃对话框串 static-scan 批（用户裁定免活测，Classic~Indev 通益）**：`Client error`=**客户端错误**+`The game broke!`=**游戏崩溃了！** 入典（888→**890**）——全带在场实锤（c0.0.18a_02 `d`/c0.0.22a_05 `h`/c0.0.23a `k`/in-20100223+inf-20100327 `net/minecraft/client/d`；c0.0.13a/0.15a 无=崩溃对话框前代，否定证据行=8 件 class 全扫）；26.x 无同文键（全值扫错误/崩溃族核账）→译形=同构面（chat.validation_error 构词+debug.crash 系"崩溃"词）；`The game broke! [` 后接异常栈拼接段=栈面 DNT-raw 先例不译。
- 词典 882→**884**（Huge/Reading..）。
