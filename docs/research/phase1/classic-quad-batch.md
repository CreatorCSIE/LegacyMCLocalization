# 案卷㉒ Classic 带批（c0.0.2a~c0.30 · Quad Profile 直系前身实锤）

> 批次序=⑱§六/⑳定案：Classic 最后批；先行条件="§一 同式实 jar javap 对榫，差异腿成立才放织"——**已成立**（见§一）。

## 一、阶段 A：静态对榫（version-index 原始件口径）

**点位 6 点 ScanJar 全 amp 带**：

| 版本 | FR 类 | 形制 |
|---|---|---|
| c0.24_st_03 / c0.25_05_st / c0.26_st | `com/mojang/minecraft/c/k` | amp，glyphReady=false |
| c0.27 / c0.28 / c0.29_01 / c0.30-c / c0.30-s | `com/mojang/minecraft/e/l` | amp，glyphReady=false |

混淆名两族漂移（禁字母锚续账）；~~c0.19a_06 前**无 FR**（GUI 前代=天然带界，无翻译面可织）~~ **已翻案（§十一自纠⑤：160 件全扫 c0.0.1a~c0.30 全带 FR 在场）**；版本名账面修正=index 行名 **c0.0.19a_06**（双建条目 -0132 无 jar / -0137 已存档，"c0.19a_06"系脱前缀误写）。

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
- **对照局 c0.0.23a_01（用户令，2026-12-08）**：启动点自纠=我前试裸名 `c0.0.23a` 404、**带后缀 `c0.0.23a_01` 可启动**（version-index 原始件名 c0.0.23a_01-190943，取点失手）。织入 `FR|com.mojang.minecraft.c.l|profile=dev31-quad`；账：HIT 16/**miss 实面仅版本行 1 枚 DNT-brand**（fps 族 29 形虚高五度续账）；**受损面比 0.22a_05 更小但块字仍在**（用户实屏）——**关键差分**：0.23a_01 miss 零新键=**词典面全命中但渲染仍块**→**排除供给/匹配腿，纯页纹理采样面**（bind 无效论增强：两局块形差异=带内纹理状态差，非串差）。
- **c0.0.22a_05 局实屏两案（用户点名 2026-12-08）**：
  ① **块状字案（取证闭环，修复假设待局验）**：织入行正常+`glyph-page=82 tex=3…` 页纹理**独立 ID 上传正常**（㉑ GL 状态机修复在 c0.0.x 有效）+无 cjk-dead——供给腿无罪。**根因=早期带渲染状态差异**：c0.0.22a_05 游戏 FR 核**零纹理操作**（javap 全量仅 `a.a(String)I` 取纹理+Tessellator 五腿，**无 glBindTexture**=单纹理游戏）；quad 带 CJK 腿需 `bindTexture(pageTex)` 切页——若早期 LWJGL/nvidia 组合下页 bind 无效（GL 1.1 上下文/纹理单元行为差异），采样落游戏 128px 字体纹理=CP437 空白格=**实心块**（与 © 偏移案同族：落错纹理取空白/错位格）。**修复候选=quad 腿免 bind**：CJK 页=256 格全格 quad，UV 换格即可——**游戏字体纹理与页纹理不同源，免 bind 不成立**；真候选=**把 unifont 页画进游戏纹理不可行（128 窄条）→ 唯一稳路=页纹理 bind 失败探测**（上传后 getError/纹理尺寸回读，失败=cjkDead 停 CJK 腿保 ASCII，GlyphEngine 既有降级面同 beta cjkDead 语义）——**待用户圈裁决**：若接受"早期 Classic 带 CJK 面降级保 ASCII"=门控收；若要求上屏=新批做页纹理诊断腿。
  ② **Indev 选关面冒号改半角**（用户令）：15 组合行 `尺寸：/主题：/形状：/类型：`→`XX: `（半角+空格）——**渲染域裁定**：quad/display-list 带半角冒号 4px 紧凑、全角 8px 居中落格间=屏发疏；beta lang 面全角维持（`Edit sign message:` 等 7 行不动，lang 域无此几何约束）。
- **0223 存档链补测已收**（⑳§五）：4 新串入典（保存腿实锤）；**崩溃对话框 static-scan 批**（用户裁定免活测）：`Client error`=客户端错误+`The game broke!`=游戏崩溃了！入典，词典现 **890**。
- **活测欠账清单（收口前置）**：早期三点逐点试起+Classic 复验局（Huge/Reading.. 新行 HIT）。
- **崩溃对话框串 static-scan 批（用户裁定免活测，Classic~Indev 通益）**：`Client error`=**客户端错误**+`The game broke!`=**游戏崩溃了！** 入典（888→**890**）——全带在场实锤（c0.0.18a_02 `d`/c0.0.22a_05 `h`/c0.0.23a `k`/in-20100223+inf-20100327 `net/minecraft/client/d`；c0.0.13a/0.15a 无=崩溃对话框前代，否定证据行=8 件 class 全扫）；26.x 无同文键（全值扫错误/崩溃族核账）→译形=同构面（chat.validation_error 构词+debug.crash 系"崩溃"词）；`The game broke! [` 后接异常栈拼接段=栈面 DNT-raw 先例不译。
- 词典 882→**884**（Huge/Reading..）。

## 四、块字 GL 诊断批（c0.0.22a_05 实屏实心块，五段链 2026-12-08）

> **⚠ 本§判决已被 §六 翻转**（用户 ASCII 同块观察驱动）：五段链证据有效，但"唯一候选=ADD-alpha"结论错在探针采样面局限——元凶=texturing 开关腿缺失。本§保留为取证过程账。

> 背景：c0.0.22a_05 实屏 CJK=实心块（0.23a_01 受损面更小但同症）。GPT 提议裁决=先做最小 GL 诊断批；A（cjkDead 降级保 ASCII）仅兜底，证实绑定/采样不可绕过才启动 B（修复上屏）。
> 证据级=**活跑**（GlyphEngine 诊断腿限次探针，`out/phase1/live/stdout-c0022a05-zh.log`、`stdout-in201002012227-zh.log`）。

**五段链**：

| 段 | 探针 | 证据行 | 判决 |
|---|---|---|---|
| 一 绑定 | `glyph-quad-diag want/bound/err` | c0022a05：到(52a0) want=3 bound=3 err=0；要(8f7d) want=4 bound=4；世(4e16) want=5 bound=5 | **绑定无罪**（3/3 对榫 err=0） |
| 二 采样回读 | glReadPixels | BufferUnderflow | **探针目标错（读帧缓冲非纹理）→作废**（自纠①） |
| 三 纹理对象 | valid/level0 参数回读 | valid=true lvl0=256x256 ifmt=6408(RGBA) | **上传分配活**（页纹理真实存在且形制正确） |
| 四 双带 GL 态差分 | env/blend/atest/afun/aref | c0022a05（块）vs in-20100201-2227（同 jar 同码、实屏正常）：env=8448(GL_ADD) blend=false atest=true texen=true afun=516(NOT_EQUAL) aref=0 **逐位相同** | **游戏态差异论死** |
| 五 局内解码+异常面 | `glyph-page-decode` / cjkQuad catch | page=82 type=12 hasAlpha=true transp=2 px0=ffffff a0=46153/65536（与离线 PIL 逐位一致）；全 log 无 glyph-quad-throw | **解码/内容面死、异常面死** |

**自纠账**（§1 纪律）：
- 自纠①：二段探针目标错误（glReadPixels 读的是帧缓冲）→该段作废，不作证据。
- 自纠②：`glyph-quad-colthrow=IllegalArgumentException: … must be at least 16`——LWJGL2 `glGetFloatv` 要求 FloatBuffer 容量≥16，探针只给 4=**探针瑕疵非游戏问题**；col 面未取到，但 ASCII 面实屏正常=颜色腿间接活。
- 自纠③：四段 201-2227 组 `lvl0=-2x256`（宽回读 -2）=该上下文探针瑕疵，不影响五项 GL 态逐位相同结论。

**判决**：绑定/上传/解码/异常/游戏态五面全排除后，**唯一剩余候选机制（未证实）=该驱动 env=GL_ADD 下 alpha 语义非规范（A_result≡A_frag≡1 而非 A_tex×A_frag）→透明背景全过 afun=NOT_EQUAL 0→整 quad 以文字色着色=实心块**。indev 同态正常系未解之谜（㉑ 复核时 CJK 面较窄未细察，挂账）。

- 静态补账：c0.0.22a_05 jar **全扫**（非抽样）glAlphaFunc 仅 1 处（`com/mojang/minecraft/h.class`：glAlphaFunc(516,0.0f)+glEnable(3008)+glDepthFunc(515)）——游戏自身状态无异常。
- 烟雾件名勘误（教训续账）：in-20100202 原始件 FR=`net/minecraft/client/c/j`（非 0201-2227 的 b/j）——ScanJar 实扫定名，件名禁字母锚。

**待裁决（GPT 提议口径）**：
- **A 兜底**=cjkDead 降级：早期 Classic 带 CJK 面上屏放弃、保 ASCII。
- **B 最小实验**=cjkQuad 期间强制 `glTexEnvi(GL_TEXTURE_ENV, GL_TEXTURE_ENV_MODE, GL_MODULATE)`、画完还原 ADD（只动 CJK 腿）；块消=元凶证实为 ADD 语义→落卷+评估固化最小状态集；块不消=回 A。
- 诊断腿代码处置（保留/删除/sysprop 开关）随 B 裁决一并定。

## 五、活测欠账补跑局（2026-12-08 夜，三局）

| 局 | 结果 | 账 |
|---|---|---|
| **c0.0.18a_02** | 可启动；织入 `FR\|com.mojang.minecraft.b.j\|profile=dev31-quad`（混淆名 b.j 族实锤，静态账对榫）；诊断行与 c0.0.22a_05 **逐位相同**（bind err=0、256x256、env=ADD、afun=516）——块症三点（18a_02/22a_05/23a_01）GL 态同构，§四判决面再加一点 | miss 实面零新键（版本行 DNT-brand + fps 族 7 形虚高六度续账）；**`Reading..` HIT 活验**。收尾=探针局强杀（exit=1 为操作所致，非游戏崩溃） |
| **c0.0.12a_03** | 裸名 404、**带后缀 `c0.0.12a_03-200018` 可启动**（0.23a 取点教训三度续账）；**秒退 exit=-1，calls=0，无 FR 织入行**——活跑面=游戏本体不可玩（前代形制/LegacyFix 环境），不算本件缺陷 | "该点无 FR 翻译面"判决=**双证据行**：ScanJar 全 class 零命中（静态）+活跑 calls=0 零织入（活跑）；收口口径同 c0.30-s 案（上游/本体不可启动=带内静态收口+gated 自然保原文） |
| **复验局 c0.28_01**（entries=890） | 正常局（code=0）；`Reading..` **HIT=2 销账** ✓；诊断行同构再证 | **`Huge` 未在场**（本局未开建关屏，HIT/MISS 双零）——**Huge 活验仍挂账**，待下局开 Generate new level 屏圈验；fps 族 37 形虚高七度续账 |

- 复验局另实见：`Generate new level.../Save level../Game menu/Options.../Load level../Back to game/Generating level/Raising../Eroding../Carving../Soiling../Growing../Planting../Loading level` 全 HIT——Classic 带主菜单+生成阶段词族通路正常（Quad 渲染带中文形已由用户前局圈过）。

## 六、块字案判决翻转：texturing 开关腿缺失（用户观察驱动，2026-12-08 深夜）

**触发**：用户实屏观察——**纯 ASCII 串（版本行 `0.0.22a_05`、`xxx fps, xxx chunk updates`）同样块化**。ASCII 腿走游戏自己的字体纹理（bind st.tex+UV/128），根本不碰 unifont 页 → §四"页纹理 ADD-alpha"候选机制**不足以解释**，嫌疑收拢到"quad 画在 texturing 关断的窗口里"（关断态下 glBegin/glEnd quad=纯 glColor 实心块，ASCII/CJK 同染=症状全合）。

**静态取证（实 jar javap，判决位证据）**：
- `fr-c022-javap.txt`（c0.0.22a_05 FR 核 `c.h.a(String,IIIZ)`）：**核首 `glEnable(3553)`（GL_TEXTURE_2D）+ 核末 `glDisable(3553)`**——原版核自管 texturing 开关腿；`fr-c030-javap.txt` 同形（带内通性）。
- `caller-c022-javap.txt`（h.class 启动腿）：`glEnable(3553)`+shadeModel+`glEnable(2929 LIGHT0)`+`glDepthFunc(515)`+`glEnable(3008 DEPTH_TEST)`+`glAlphaFunc(516,0)`+cullFace；**FR ctor=`new c.h("/default.png", texmgr)`**=字体纹理资源实钉。
- `texmgr-c022-javap.txt`（a.a）：glTexImage2D 内部格式 6408 RGBA、打包 byte3=rgb>>>24=**真 alpha 保留**；`default.png` PIL 实扫=128×128 RGBA、透明背景 11438px α=0——**纹理内容无罪**（§四头号嫌疑排除续账）。
- `fr-0202-javap.txt`（㉑ 移植基准）**零 glEnable/glDisable**——0.31-dev 起核不再自管 texturing（游戏全局恒开）。**㉑ 移植以 0202 为形制基准、㉒ §一"c0.30-s 逐腿同构"只对了 tessellator 几何腿，漏了开关腿**——§一"差异腿清单为空"判决**作废（自纠④）**：Classic 带差异腿=texturing 开关腿一对。

**为何五段探针全绿仍漏**：探针在 cjkQuad 内读 `texen=true`——该瞬间恰在 texturing 开启窗口（游戏世界渲染腿残留态）；ASCII 串/部分画序落在关断窗口（原版核末腿 disable 后、游戏下一处 enable 前）——**探针采样面≠全画序**（§5 输出侧验证教训续账：通路证据≠正确性证据，实屏观察才是 oracle）。

**修复（已实施，GlyphEngine/FrTransformer）**：
- FrTransformer 形状判据 `coreTexToggle`：CoreScan 侦 `SIPUSH 3553` 紧邻 `INVOKESTATIC GL11.glEnable(I)V`（glBindTexture 前同为 3553——以"紧邻 glEnable"区分，getfield 介入即作废 pending）；经 `FrInfo.texToggle` 交接；FR banner 活证 `,texToggle=1`。
- GlyphEngine.coreQuad：`texToggle` 门控——核首 `glEnable(GL_TEXTURE_2D)`、核末 `glDisable`（逐腿复刻原版核契约：画完关断，游戏屏代码按此写）。**indev 0.31-dev 带判据=0 零变化**（0202 无该序列，烟雾回归待跑）。
- 附带：col 探针 FloatBuffer 容量 4→16（自纠②修复，活跑 col=0.247,0.247,0.247,1.0 阴影遍灰=读数正常，colthrow 绝迹）。

**局验（c0.0.22a_05，修复后首局）**：织入行 `texToggle=1` ✓；诊断行全绿同前。**该局 exit=-1=用户脚本杀进程所致（用户 2026-12-09 澄清，非游戏崩溃——无 hs_err/无 Java 栈与之一致）**，局面数据有效。**待用户实屏反馈**：块消否（ASCII 行+中文）。若开关腿与游戏画序冲突（如游戏屏代码假定 FR 核不关断的变体），退一步=只 enable 不 disable（保游戏态单调开）再验。

**实屏定案（2026-12-09，用户截图=最终 oracle）**：**全数修好**——菜单 CJK（游戏菜单/生成新世界…/保存世界…/加载世界…/回到游戏）字形干净、ASCII 调试角标 `139 fps, 29 chunk updates`+窗口标题版本行正常，**块字绝迹**。判决=**texturing 开关腿缺失为元凶，定案**；退一步方案作废。**0.0.x 早期带（c0.0.18a_02/c0.0.22a_05/c0.0.23a_01）块字案随此销案**；c0.28_01/0.30 系同门判据=同修覆盖（复验局待圈）。§四"ADD-alpha 候选机制"账目=探针采样面局限（cjkQuad 瞬间恰处开启窗口），五段链其余结论（绑定/上传/解码/异常无罪）不受翻——本案由 §5 输出侧验证纪律救回：**通路证据全绿≠输出正确，实屏观察优先**。

**烟雾回归（修复后三组全 PASS，exit=0）**：
- in-20100202（dev31-quad 基准）：AMP-WIRE/WIDTH/GATE+DEV31-SHAPE/WIDTH 全 PASS；织入行**无 texToggle 标记=判据 0=indev 带零变化活证**（0202 核无 3553→glEnable 序列，门控精确）。
- inf-20100327（infdev-&）：AMP-WIRE/WIDTH/GATE 全 PASS。
- b1.7.3（beta-§）：TPL-D=PASS。
- 操作教训续账：0202/0327 烟雾须挂 `-Dsmoke.srcjar=<jar>`（织成类字段引用游戏依赖类解析）——首跑漏参误现 125 行异常，非回归。

**诊断腿处置（案销后）**：quadDiag/pageDiag/cjkThrowDiag 三探针+`glyph-page-decode` 限次诊断=案卷证据采集器，判决已定→**建议摘除**（保留 col 容量 16 修正与 texToggle 判据/开关腿本体）；待用户圈定。

## 七、修复后带内复验局（2026-12-09 凌晨，用户令四点）

| 局 | 织入/账 | 判决 |
|---|---|---|
| **c0.28_01**（Huge 收口局） | `e.l` 织入行**无 texToggle 标记**（0.28 核无 3553→glEnable 序列=判据精确不误触，与"0.28 带本无块症"互证）；**`Huge` HIT=2548 ✓ 销账**；SEG 世界名族 8 形活验（`生成新世界：xxx` 系） | Huge/Reading.. 两新行活验全销 |
| **c0.0.23a_01** | `c.l` **texToggle=1** ✓；miss 实面零新键（fps 族+版本行外全清）；局 code=0 | 块症点位复验局过（实屏=用户圈窗） |
| **c0.0.18a_02** | `b.j` **texToggle=1** ✓；miss 实面仅 `-`（既有 DNT 裁决）零新键；code=0 | 同上 |
| **c0.0.12a_03-200018** | **无 FR 织入行、calls=0**（本局可玩至世界生成=LavaCount/Flood 实跑，三度活证）；exit=-1=脚本杀 | "该点无 FR 翻译面"=静态全扫零命中+三次活跑 calls=0 双证据钉死；带内静态收口口径维持 |

- **Classic 带收口账刷新**：块字案销 ✓、Huge/Reading.. 活验销 ✓、早期三点复验 ✓；余挂账=**14 唱片面**（⑳系，**2026-12-13 用户验收销**）+实屏块消否的用户终圈（23a_01/18a_02）。

## 八、12a_03 缺面案：isFr 双画腿判据误杀（自纠⑤，用户点名 2026-12-09）

**症状（用户圈出）**：12a_03 局屏上有字而 misslog **calls=0 零行**=翻译面全缺——我前账记"无 FR 面（静态零命中+活跑双证据）"**判决作废**。

**实 jar 取证（[fr-c012-ea-javap.txt](file:///e:/4k/github-projects/LegacyMCLocalization/out/phase1/classic/fr-c012-ea-javap.txt)）**：`com/mojang/minecraft/e/a`=完整 FR——ctor 自读字体+`b.a.a(String,I)I` 上传（**双参带 filter 9728=新形制**，uploader 腿不匹配→self 路，无害）；核 `a(String,IIIZ)V`（glEnable 3553→bind→bipush 38→191 色表→glDisable 3553=开关腿在场）；宽法 `a(String)I` 直表。**public 画方法仅 1 个**（`a(String,III)`，无 shadow 腿=该版无阴影文本）。

**根因**：`FrTransformer.isFr()` 要 `drawPair>=2`——beta/indev 双画腿形制的**全称外推**（§1 违规实录：判据把"存在双画腿"当 FR 必要条件，早期件单腿形制整类漏检）。ScanJar 委托同函数=取证工具同盲（"零命中"证据行由此污染，教训=**工具判据也是待验假设**）。

**修复**：`drawPair>=2 → >=1`（五腿组合 intTable+width+core+fmtTable+draw≥1 已 FR-特异，无误阳面）；HookWeaver 天然支持单腿（draw=a/null）。**修复后 12a_03 活跑织成**：`FR|com.mojang.minecraft.e.a|profile=dev31-quad|draw=a/null|...|texToggle=1` ✓。

**带内影响账**：c0.0.12a_03 前所有"ScanJar 零 FR 命中"的点（c0.0.13a/0.15a 崩溃对话框前代账、c0.0.12a_03-200018 原判）**全部降级 To Verify**——单/双画腿形制分界未钉，待带内逐点静态复扫（判据=五腿+draw>=1）+可启动点活测补账。

**修复后 12a_03 局账（2026-12-09）**：织入 `e.a|dev31-quad|draw=a/null|texToggle=1`；CJK 页实加载（到/要/世 诊断全绿）；**calls=21857 distinct-hit=7**（Generating level/Carving../Melting../Raising../Watering../Reading../Loading level——全存量行活 HIT，无新键）；miss 实面=版本行 DNT-brand+fps 族 12 形 DNT-debug——**该点翻译面=存量全覆盖，无需入典**。exit=-1=脚本杀（用户口径）。

## 九、新判据全带复扫：Classic 全带有 FR（旧"零命中"账整体作废）

**账目**：`out/phase1/classic/scan-c00x-newgate.txt`（isFr 修复后，c0.0.x 92 件全扫）——**91 命中/1 空行**（c0.0.17a.jar 输出空，疑件损，待查→**§十复查销：件未损，空行=批循环偶发**）。

**FR 类名族谱（混淆名第五~九族，禁字母锚九度续账）**：

| 段 | FR 类 | 备注 |
|---|---|---|
| c0.0.1a~c0.0.11a、12a-dev、13a、14a-dev 系、15a-dev1 | `com/mojang/minecraft/gui/Font` | **未混淆类名**（混淆前形制） |
| c0.0.12a/01/02/03 系 | `e.a` | 12a_03 活证=quad 形制+开关腿+单画腿 |
| c0.0.12a_03-mp-v1.0.0_01 | `c.a` | mp 变体 |
| c0.0.13a_03 | `c.g` | |
| c0.0.14a_08 系、15a 系、16a 系、17a-2014、18a 系 | `b.h`/`b.j` | 18a_02 活证 texToggle=1 |
| c0.0.19a 系 | `b.k` | |
| c0.0.20a/21a 系 | `b.l` | |
| c0.0.22a 系 | `c.h` | 活证 texToggle=1 |
| c0.0.23a 系 | `c.l` | 活证 texToggle=1 |

**判决更新**：
- §三"早期带段 GUI 前代无 FR"及一切"c0.0.x 无翻译面"账**作废（自纠⑤扩大）**——Classic **全带有 FR**，翻译面自 c0.0.1a 起在场。
- 表内 `glyphReady=false`=ScanJar 打印的是 **glyphReadyAmp**（display-list 判据）——早期件多为 quad 形制（bufCount=0），该列**不充作不可织证据**（工具输出面缺陷挂账：ScanJar 应补 glyphReadyQuad 列）。
- 单/双画腿分界未钉（e.a=单腿、c.h/c.l/b.j=双腿活证）——形制分界待逐点织入活证或静态补扫。
- **活测面**：早期可启动点（c0.0.13a、c0.0.16a、c0.0.19a、c0.0.20a/21a 系）织入+实屏待跑；"崩溃对话框前代"旧账（c0.0.13a/0.15a 无对话框）系串面全扫另证，**不随本案翻**，但其推理链"无 FR=无翻译面"已死。

## 十、早期带活测补账（2026-12-09，三代表局 + 16a 带外 404 + c0.0.17a 复查销账）

**c0.0.17a.jar 空行复查（§九挂账销）**：**件损论死**——SHA1 `CA840460A6589552C9D1978CA121BF3E7C16A010` 与 c0.0.17a-2014.jar **逐字节同**，`jar tf` 正常（b/a..b/j 全在场）；ScanJar 单件复跑命中 `FR=com/mojang/minecraft/b/j.class band=amp(&)`——与 -2014 行全同。空行=批循环偶发（该次进程零输出，连 NO-FR-HIT 都无），与 glyphReady 列缺陷同族挂账（**工具输出面**，非游戏面）。扫描账已补注（scan-c00x-newgate.txt 尾注）。

**启动点取定（自纠⑥，用户点名）**：我初版用 jar 裸名 HEAD 探针判"16a 系全 404 带外收口"——**错**：探针 ID 取自本地 jar 文件名，非 betacraft 清单真 id。**权威取点=CLI `attic-cli versions` 清单**（裸名 404 教训四度续账的根治法）。真清单早期段在场点：12a-dev、**12a_03-200018(已装)**、13a-dev、**13a_03(已装)**、13a_03-renew、14a_08、**15a-05311904(已装)**、**16a_02-081047(已装)**、17a-2014、**18a_02(已装)**、**19a_04(已装)**、19a_06-0137(已装)、20a_01、20a_02、21a-2008、**21a_01(已装)**——**16a 系有可启动代表，带外论作废**。取系代表四点：13a_03（c/g）、16a_02-081047（b/j）、19a_04（b/k）、21a_01（b/l）。

**四局账**（entries=890，日志 `stdout-c0013a03/c0016a02081047/c0019a04/c0021a01-zh.log` + 同名 misslog）：

| 局 | 织入行 | miss 实面 | HIT | 退出 |
|---|---|---|---|---|
| c0.0.13a_03 | `FR\|com.mojang.minecraft.c.g\|dev31-quad\|draw=a/null\|texToggle=1` | **零新键**（fps 族 29 形虚高八度续账+版本行 DNT-brand） | 12 形全存量（Reading.. 在场） | code=0 |
| c0.0.16a_02-081047 | `FR\|com.mojang.minecraft.b.j\|dev31-quad\|draw=a/b\|texToggle=1` | **零新键**（fps 族 18 形+版本行 DNT-brand+`-`/`_` 裁 DNT-field：世界列表空占位 `-` 先例（§二）+输入框光标/占位下划线，同 c0.28_01 `-` 案） | 24 形全存量（Enter level name:/Getting level list../Load level/Save/Save level 等 16a 输入面族全 HIT） | code=0 |
| c0.0.19a_04 | `FR\|com.mojang.minecraft.b.k\|dev31-quad\|draw=a/b\|texToggle=1` | **零新键**（fps 族 18 形+版本行） | 20 形：**Huge**/Normal/Small/Cancel/Watering../Growing.. 全 HIT | exit=-1（**无异常栈/无 hs_err**=非游戏崩溃，用户口径） |
| c0.0.21a_01 | `FR\|com.mojang.minecraft.b.l\|dev31-quad\|draw=a/b\|texToggle=1` | **零新键**（fps 族 16 形+版本行） | 20 形（**Huge 三度再验**） | code=0 |

**判决**：
- texToggle=1 四族活证（c.g/b.j/b.k/b.l）+ e.a（12a_03）+ c.h/c.l（前局）=**早期带织入通路全绿，带内无 404 缺口**；b.j 族双点（16a_02-081047/18a_02）形制一致。
- **单/双画腿分界首活证**：13a_03=draw=a/null（单腿形制，§九"e.a 单腿"外第二个单腿活证点）；16a_02-081047/19a_04/21a_01=draw=a/b（双腿）。gui/Font 未混淆族（可启动点 13a-dev/12a-dev）、mp 变体 c.a 仍无活证点（待圈）。
- **Huge 建关屏 HIT 活验销账**（§三挂账）：16a_02-081047+19a_04+21a_01 三局实见；实屏字形面=同门判据（22a_05 修复局已圈，quad 渲染一致）。
- 词典面：四局零新键，**890 不变**。
- **取点纪律固化**：活测选点一律 `attic-cli versions` 清单（含已装标记），禁 jar 裸名 HEAD 探针——"上游收录缺失"判决只可出自该清单缺位。
- §九"活测面待跑"账**销**；Classic 收口前置仅剩 诊断腿摘除裁决 + c0.28/0.30 复验局实屏圈（可选，同门判据）（原列 **14 唱片面挂账**已于 2026-12-13 用户验收销，见 §九注）。

## 十一、Classic 带判决收口（2026-12-09，用户裁定"这些不补了，直接可以作为 Classic 收口"）

**收口依据（⑳㉑ 同式三面）**：
- **静态**：c0.30-s 实 jar javap 对榫=0.31-dev quad 核直系前身（§一）；§六更正差异腿=**texturing 开关腿**（已修复+实屏定案）；新判据全带复扫 **c0.0.1a~c0.30 全点命中**（§九 101 点账，c0.0.17a 空行复查销账 §十）——"GUI 前代无 FR"旧账彻底作废。
- **活跑**：织入 **8 族 texToggle=1 全绿**——e.a（12a_03，§八）、c.g（13a_03）、b.j（16a_02-081047/18a_02）、b.k（19a_04）、b.l（21a_01）、c.h（22a_05）、c.l（23a_01）、e.l（c0.28_01）；历局 miss 实面**零新键**（fps 族/版本行/占位符全 DNT 治理）。
- **实屏**：块字案定案销案（§六，用户截图=最终 oracle）；Huge/Reading.. HIT 活验销账（§五/§十）。
- 词典面：**890 行不变**。

**用户裁定免补项（收口判决，非静默销账）**：
- gui/Font 未混淆族（12a-dev/13a-dev）、b.h 族、mp 变体 c.a、17a-2014、20a/21a 系余点=**静态命中+同门判据覆盖，不加活测**（⑱ 中带免活测同式：门判据形状驱动、不依赖混淆名）。
- 14 唱片面=⑲ beta 带账（Classic 无唱片机面），**不阻塞本收口**。
- c0.28/0.30 复验局实屏圈=**豁免**（同门判据+22a_05 实屏定案+Huge 三局 HIT）。
- 诊断腿（quadDiag/pageDiag/cjkThrowDiag）=**保留**，不阻塞收口；摘除归后续清理批再圈。

**宣告**：**Classic 带（c0.0.1a~c0.30）判决收口**。带外新串（含 c0.30-s/c0.30-c 等不可启动点）只走裁决账不加测。至此注入面 Classic→Beta/RC 三 profile（§-beta/amp-infdev/dev31-quad）全带接线收口完毕。
