# 案卷㉑ 0.31-dev Quad Profile 批（in-20100104~in-20100202 · 第三种核形制）

> 前置=⑳§一用户裁决：0.31-dev 段 quad 核本批不接（gated 保原文）→ 本批=Quad Profile 实现批。
> 架构延续 GPT 裁决（⑱）：翻译 Hook 安全性不脱离目标版渲染输入域；联合门控框架不动，新增 profile 判据+核实现。
> 批状态：阶段 A 静态建模已落（in-20100202 实 jar javap 全量，`out/phase1/dev31/fr-0202-javap.txt`+`helper-ac-javap.txt`）；实现待批。

## 一、实 jar javap 对榫（in-20100202，`net.minecraft.client.c.j`）

| 判据 | 实 jar 证据行 |
|---|---|
| 字段形制 | `private int[] a`（宽表 256）、`private int b`（纹理 ID）、`private net.minecraft.client.r c`（anaglyph 宿主 `r.g:Z`）——**无 IntBuffer**（⑳定带实锤） |
| ctor | `new int[256]`；纹理 `ImageIO.read(getResourceAsStream)`；宽表**只扫 0-127**（`i<128` 循环，格=8px 列扫 alpha≤128 截断；char32 特判=4）；`b=a.i.a(String)I`（纹理名加载） |
| 纹理几何 | **128×128**（UV 除数 `128.0f`，16×16 格×8px）——非后带 256 纹理 |
| 绘制腿 | 初代 Tessellator 单例 `a.c`：`b()`=begin/reset、`a(I)`=color、`a(FFFFF)`=vertex(x,y,z,u,v)、`a()`=draw（glInterleavedArrays+glDrawArrays 客户端数组）——**全链零 display-list** |
| 每字形 quad | **全格 8×8**（四顶点 `7.99f` 裁边，UV=(ch%16)*8/128、(ch/16)*8/128 起）；**pen=坐标累加**（`x+pen` 直算，无 push/Translatef）；推进 `pen += a[ch]` |
| 格式码 | `bipush 38`（&）✓；色表=**191/95 老式**（`(idx&8)<<3`、位判 `*191`、`/100` 混合）+anaglyph 腿（`r.g` 时 30/59/70 加权）；阴影 `(color&16579836)>>2` 不保 alpha（amp 同构） |
| 宽法 | `a(String)I`：& 跳 2；`w += a[ch]` **裸索引**（≥256=AIOOBE，⑰崩溃面同型） |

## 二、Quad Profile 设计（vs ⑱ Amp Profile 差异腿）

1. **门判据**（FrTransformer）：amp 带（bipush 38 无 167）+ **无 IntBuffer 字段** + 唯一 int[] + ldc "0123456789abcdef" → `profile=dev31-quad`（现 glyphReadyAmp=false 路径改分派新判据；旧 gated 语义保留给"两形制都不像"的类）。
2. **ASCII 腿**：display-list 直索引 → **全格 quad**（bind b 纹理、UV/128、四顶点 7.99 裁边、pen 坐标累加）——复用原版几何逐段对位（禁自创）。
3. **CJK 腿**：现 `cjkDraw` 是 translate 推进系——**需坐标推进变体**（quad 顶点直算 x+pen，页纹理 bind/回绑 b），半 scale/裁边几何与 ⑱ 同源（QCL 实测基准不变）。
4. **宽法腿**：`ch<0x80` 走 a[ch]（128-255 ctor 恒零=CP437 教训同构，≥0x80 unifont advance——⑱§一收口判决直接继承）；& 跳 2。
5. **格式码/色表腿**：191/95 老式色表+anaglyph 腿**原样保留**（本件只换字形面，颜色语义=原生渲染输入域一部分，⑱裁决律）——现 GlyphEngine core 的 clamp15 色表系不适用本带，Quad Profile 需自带老式色表计算。
6. **上传面**：纹理=游戏 `a.i.a(String)I`（ctor 已取）；CJK 页走 selfUpload（NEAREST，⑱自纠 2 基准）。

## 三、带内点位（⑳ 已扫 7 点全 false=quad 形制）

in-20100110/0122/0124-2310/0129/0130/0201-2227/0202——混淆名 `b.i/b.k/b.n/b/j` 族漂移（禁字母锚续账）。带尾=0202（形制最接近 Indev，取为建模件）；带首 0104 待补扫确认同形。

## 四、风险与验收

- **风险 A**：0104~0110 更早段是否同 quad 形制未全扫（0110 已扫 false=同形，0104/0106 待补）。
- **风险 B**：Tessellator 单例状态机（b()/a()配对）与现 GUI 帧循环的嵌套——织入件若自画 quad 需与 `a.c` 复用同一单例或独立 glBegin 路（**独立 GL 路=零状态耦合，首选**）。
- 烟雾：DEV31-WIRE（双方法替换锚）/DEV31-WIDTH（宽表+unifont 门）/DEV31-GATE（门控三态）；beta/infdev/alpha-amp 回归全绿硬条件。
- 烟雾代表：带尾 **in-20100202** 首面（主菜单/选关屏/生成阶段/暂停菜单同深导航，⑲带尾同深纪律）+带首 in-20100110 对照局；实屏 oracle=Quad 形 ASCII 不回归+© 类 ≥0x80 走 unifont。

## 五、实现与烟雾账（2026-12-08，阶段 B-D 收口）

- **FrTransformer**：`glyphReadyQuad()`=core+coreTex+**无 IntBuffer**+charsetName 空+唯一 int[]（0202 形制）；ampBand 门=`enabled && (glyphReadyAmp || quadBand) && !qcl`；`FrInfo.quad` 旗标（buf/base=null 交接）；profile 名=`dev31-quad`。
- **GlyphEngine**：`coreQuad` 分派——ASCII 全格 8×8 quad（UV/128、7.99 裁边、坐标 pen，0202 javap 逐段复刻）；**独立 glBegin(GL_QUADS) 路**（风险 B 裁决=零 `a.c` 单例耦合）；格式码 & 老式色表（191/95 腿照抄，anaglyph 不复制=r.g 恒 false）；`cjkQuad`=坐标推进变体（返回 adv，-1=腿死信号）；`widthQuad` 同门（ch<0x80 直表/≥0x80 unifont advance）；`FrState` bufF/baseF 判空化（quad 无腿）。
- **烟雾（0202 首跑）**：`transformed=true`、`FrInfo=amp:true QUAD tex:b buf:null base:null widths:a`、**DEV31-SHAPE/WIDTH/WIRE/GATE 全 PASS**（宽面：Options=42、&9Options=42、&&=0、CJK/U+8C17>0 不崩、©≠表值走 unifont 门）、AMP-GATE 续绿。烟雾台架两处适配入账：织成类字段解析需源 jar 上 classpath（`smoke.srcjar`）+FR_INFO 烟雾单登记项回退（活跑键必中不走）。
- **全带回归**：b1.7.3 `sj`（charset:fp.a）/b1.5 `rf`/b1.0 `mi`（charset:inline）beta 三型 GLYPH-WEAVE/IDEMPOTENT/SEG-D/TPL-D 全绿；inf-20100327 AMP-WIRE/WIDTH/GATE 全绿——**beta/amp 带零变化**。
- **取证纠偏 1 案**：`sj.class` 系 b1.7.3 烟雾件名，**b1.0/b1.5 jar 内无 sj**（FR=mi/rf）——此前"sj 回归"口径实为 b1.7.3 单点；本轮按 ScanJar 实名补跑三点。教训：烟雾件名=历史锚，跨版回归须先 ScanJar 定名（禁字母锚同族教训）。
- 调试腿（l10n.debug：shape/shape-miss 行）为台架件，保留。

## 六、活测账（阶段 E）

- **带尾 in-20100202 启动不可达**：betacraft 上游 `in-20100202.info` HTTP 404（多构建日件未收录 version-json，jar 在场但启动链断）——**活测代表改带内次尾 in-20100201-2227**（⑳已扫=quad 形制）；0202 维持静态建模件（javap 对榫不依赖启动链）。
- in-20100201-2227 首面（实屏 2026-12-08）：**织成 ✓（`FR|b.j|profile=dev31-quad`）但中文全乱码**——
  **根因=GL 状态机违规（本批自纠 1）**：初版 coreQuad 全串单 `glBegin(GL_QUADS)` 不关，CJK 腿的
  `ensurePage`（glGenTextures/glTexImage2D）+`glBindTexture` 全落在 begin 开启期=非法——
  实锤=`glyph-page=* tex=32` **全页同 ID**（begin 期 glGenTextures 虚返）+绑定无效→采样落
  128px 字体纹理 CP437 格=符号乱形。amp/beta 无此面=glCallLists 核无开启态+cjkDraw 每字
  自带 begin/end 且 bind 在 begin 前。
  **修复**=coreQuad 重写：ASCII run 分批 begin/end、CJK 每字独立 begin/end（bind 前置）、
  glColor 留 run 外（begin 期合法调用保留）；烟码回归全绿（0202 DEV31 组+b1.7.3/inf-0327 双锚）。
  教训入纪律：**复刻新版渲染几何时，GL 调用状态机纪律（begin 期白名单）与几何同等强制**——
  静态对榫只覆盖"画什么"，不覆盖"在什么 GL 态下画"。
- **GL 修复复验局（2026-12-08）**：`glyph-page=* tex=5~29` **各自独立 ID**=begin 期违规修复活证；HIT 12/distinct-miss=**1**（`Pre-beta!`=0201 splash 首现→DNT-splash 续账，零新欠）；无本件栈。局尾 exit=-1 **待判**——日志内唯一异常=LF fetchSkin SSL（已知网络噪声），其后无栈直落 close，疑 0.31 原生退出崩/手动关窗，与本件无涉（无证据不销不判）。
- **阴影 0.5 补偿腿（用户裁定 2026-12-08）**：coreQuad 阴影遍 CJK 在调用方 +1,+1 下回退 0.5→净半影（⑬折中同 cjkDraw 语义，quad 带 ASCII 保持原版 +1 全偏移不动）。
- **0.5 补偿复验局通过（用户裁定 2026-12-08，code=0 全程无异常）**：miss 4 全 DNT（`0.31`=brand/`Pre-beta!`=splash/fps 头×2=debug）**零新欠**；页 tex 5~63 独立 ID 续证。→ **Quad Profile 判决收口**（静态 8 点+活跑三局：乱码首案/GL 修复复验/0.5 补偿终验）。
- **`Type: Original` 补行（用户点名，词典 881→882）**：带内值族漂移实锤——**0106 系 `b.m` 串面=Original/Island/Floating 循环（Original 首发值）**，0201-2227 `b.n`=Island/Inland/Floating/Flat（Original 腿消亡）。教训入纪律：**带内补扫须逐段取样**（我首扫取带尾 0201/0202 得"Original 不在场"全称否定——按 §1 该结论仅覆盖带尾段，带首值族漏判，用户借 0106 jar 点破）。QCL en2zh3 无 Original 面→Z2=原始。
- exit=-1 前案随三局全绿**销案**（0.5 补偿局同版 code=0=原生稳定面复现正常，前局疑手动关窗）。
