# 案卷③：字宽回算预研（H3 对策验证 · 静态仿真）

> 判决对象：H3 双钩（绘制+宽度）对策的 width 侧可行性——宽度回算链完整性 + 溢出风险规模。
> 状态：**纯静态 javap + 可计算仿真，零活体运行；活体对账待案卷④**。
> 前置：逐版字体面详卷 docs/compatibility/verscan/（c0.30-c、inf-20100327、b1.7.3、1.1）、案卷② dicts/en-zh_CN.tsv（675 对）与 z1-hitrate.md（83 miss 串）。

## 一、现象

H3 已坐实各代 GUI 先调 getStringWidth 算宽再定居中/按钮布局。本卷回答三问：
1. 各代宽度算法是否同构（双钩 width 侧复刻成本）；
2. 译文（CJK）宽度从哪来——字宽表初始化链与 CJK 供给断代；
3. 哪些串会撑爆原版布局预算（按钮 200/150/98/70 档）。

## 二、证据行（可复跑）

复跑命令（JDK8 javap，1.8.0_202；类目录=out\phase0\<ver>\，jar 语料 SHA1 同案卷①）：
```powershell
javap -p -c "out\phase0\c0.30-c\com\mojang\minecraft\e\l.class"          # → out\phase0\width\fr-c0.30c.txt
javap -p -c "out\phase0\inf-20100327\net\minecraft\client\c\k.class"     # → fr-inf0327.txt
javap -p -c -classpath out\phase0\b1.7.3 sj                              # → fr-b1.7.3.txt
javap -p -c -classpath out\phase0\1.1 mq                                 # → fr-1.1.txt
javap -p -c -classpath out\phase0\b1.7.3 ke   # GuiButton 默认宽
javap -p -c -classpath out\phase0\1.1 zr      # GuiButton 默认宽
javap -p -c -classpath out\phase0\1.1 vx      # ChatAllowedCharacters(/font.txt 加载)
python scripts/glyph_width.py selftest       # oracle 自测（§B）
python scripts/glyph_width.py risk           # 溢出风险表（§C）
python out\phase0\width\scan_budgets.py out\phase0\full-b1.7.3.txt ke    # 按钮宽普查
python out\phase0\width\scan_budgets.py out\phase0\width\full-1.1.txt zr # 同上 1.1 全量 javap
```

### A. 宽度算法链（逐代字节码摘录）

**四代 getStringWidth 骨架同构**：null→0；逐 char（UTF-16 code unit）循环；格式码命中→`iinc idx,1; goto 尾iinc`（跳 2 字符、**码对计宽 0**）；否则查表累加；返回 int。差异全在"查表供给层"：

**c0.30-c `e.l.a(String)I`**（fr-c0.30c.txt L446-482）：
```
24: bipush 38 / 26: if_icmpne 35      ← & 跳码
37: getfield a:[I / 42: caload / 43: iaload / 44: iadd   ← charWidth[chars[i]] 按 char 值直接索引
```
**charWidth=int[256]，char≥256 直接 AIOOBE**（绘制核同：`423: getfield a:[I; 429: caload; 430: iaload`——测宽与渲染双越界）。

**inf-20100327 `c.k.a(String)I`**（fr-inf0327.txt L569-605）：与 c0.30-c **逐指令同构**（bipush 38、同索引式）。

**b1.7.3 `sj.a(String)I`**（fr-b1.7.3.txt L651-692）：
```
23: sipush 167 / 26: if_icmpne 35     ← § 跳码
35: getstatic fp.a (font.txt) / 43: indexOf(I) / 50: iflt 66   ← 表外字符静默计 0
55: getfield b:[I / 60: bipush 32 / 62: iadd / 63: iaload     ← b[idx+32]
```
**无 unicode 分支**：CJK indexOf=-1 → 宽度 0（渲染核同判：`302: istore 7 / 304: iflt 325` 跳过入列）。

**1.1 `mq.a(String)I`**（fr-1.1.txt L1065-1147）：
```
27: sipush 167 / 30: if_icmpne 39     ← § 跳码
39: getstatic vx.a / 44: indexOf / 51: iflt 77 / 55: getfield l:Z unicodeFlag ifne 77
63-71: d[idx+32]                       ← ASCII 扫描表路径
77-84: getfield e:[B baload ifeq 139   ← 否则 glyph_sizes[c]==0 计 0
94-96: iconst_4 ishr → page=e[c]>>4（有符号！）; 105-107: &15 → adv
112-122: adv>7 → adv=15,page=0
124-136: width += (adv+1-page)/2 + 1（截断除）
```
与绘制核 a(char) 的推进式 `j += (advance-p)/2+1`（fr-1.1.txt L641-652，iushr 无符号）**CJK 区一致**；仅 e[c] 高 nibble≥8 的字节（纹理列≥8 的字形）因有/无符号移位不对称而与绘制推进有偏差（原版 quirk，本批 zh 串未命中）。§k 随机打乱（`vx.a` 等宽替换，L38-39）不改宽度。

### A2. 字宽表初始化链

**default.png 像素扫描**（全部 128x128 RGBA8，PNG SHA1：Classic==Infdev `739E68010859…`，Beta==Release `D8230210A62B…`——两对同文件，表自然同值）：
- c0.30-c/inf-0327 构造器（fr-c0.30c.txt L55-128）：扫 **128** 字形；列**左→右**，格 alpha>128 判"非空"；**首个全空列索引+1** 为宽（连续非空前缀+1；全空=8）；`if_icmpne` 特判 i==32→**强制 4**；`a[i]=w`（无 +2）。
- b1.7.3 构造器（fr-b1.7.3.txt L60-131）：扫 **256** 字形；列**右→左**，alpha>0 判非空；首个非空列 adv（全空=-1）；`i==32→adv=2`；**`b[i]=adv+2`**。
- 1.1 构造器（fr-1.1.txt L108-180）：与 b1.7.3 **逐指令同构**（同 PNG 同算法）。

**1.1 glyph_sizes.bin**：构造器 `36: ldc 65536 / 38: newarray byte`——**e=byte[65536]**（修正 verscan/1.1.md "byte[256]" 记载），`InputStream.read(e)` 一次灌入 65536B 全表。语义：`e[c] = (纹理列<<4) | (advance-1)`；绘制页号 = **c/256**（a(char) `11: sipush 256 idiv`，非 e[c] 高字节）→ glyph_%02X.png 按需绑页（f[256] 缓存）。实测分布：
```
U+4E00-9FFF（CJK 汉字）: 0x0F 占 20932/21504 → 宽 9px/字（60 个 0=无字形）
U+3000-30FF（CJK 标点 。，、）: 0x0F 占 253/256 → 9px
U+FF00-FF5F（全角形式）: 混合(0x3C/0x4B/0x57…) → 多为 2px（原版按半角绘制）
```
jar 内 glyph_00-9F、A0-BF、C0-D7、F9-FF 页在位（**含 4E/4F/50-9F CJK 页**）→ 1.1 的 CJK 宽度与字形供给**自带且闭环**（getStringWidth 9px、a(char) 推进 9px、页纹理存在）。

**b1.7.3 字符表**：`fp.a` ← /font.txt 去 `#` 行拼接=**144 字符**（槽 32..175，ASCII 段 idx+32==char 值）；表外字符宽 0。font.txt 与 1.1 版**同哈希**。

### B. 宽度 oracle（scripts/glyph_width.py，纯 stdlib）

复刻路径：zlib+手工 IHDR/IDAT/unfilter(0-4) 最小 PNG 解码 → 逐代扫描表 → 逐代宽度函数（UTF-16 code unit 迭代、Java 截断除、有符号 baload>>4 精确对齐）。**取舍**：未退化为"常数表"，像素扫描全量复刻（成本可接受：4 张 PNG 各 128²）。
自测结果（`python scripts/glyph_width.py selftest`）：**ALL PASS**——
- 4 代 × 95 ASCII 字形：表驱动==逐字符像素直扫交叉；
- 锚点：四代空格=4；b1.7.3 表==1.1 表；font.txt 长 144；
- 语义：`&`/`§` 码对宽 0、尾置 § 不吞、b1.7.3 CJK=0、1.1 CJK=9/字、c0.30-c CJK 抛 OutOfRange（AIOOBE 仿真）；
- b1.7.3 词典前 8 串整串宽==逐字符和（线性对账）。
样本宽（b1.7.3/1.1 同表）：`Singleplayer`=62、`Done`=24、`Back to title screen`=100、`Cancel`=33。

### C. 布局预算与溢出风险表

**预算常数**（javap 实测）：GuiButton 默认宽——b1.7.3 `ke` 构造器 `4: sipush 200 / 7: bipush 20`；1.1 `zr` 同（`sipush 200/bipush 20`）。五参构造点宽度普查（scan_budgets.py）：
```
b1.7.3 ke(IIIII…): {150:6, 100:3, 98:4, 70:2}   oz=主菜单98×2, dv/rq=选项页150/70
1.1    zr(IIIII…): {150:12, 100:6, 98:4, 70:5}  wc=主菜单98×2, kk=暂停菜单98×2, vt=选项页150×6
```
→ 预算档：200（主菜单/默认）、150（选项/确认）、100、98（成对小按钮）、70（滑条行内小按钮）。

**风险表**（`python scripts/glyph_width.py risk`，词典 675 对真值 + 83 miss 串"同长度中文"上界模型，758 样本）：

代际 **1.1**：en 宽 mean=67.5/max=405；zh 宽 mean=37.5/max=278（**译文平均比原文窄 44%**）。
- 词典真值超预算：zh>200 仅 **3/675**、>150 **10**、>98 **33**。Top 样本：

| en | en宽 | zh | zh宽 | 超 | 控件语境 |
|---|---|---|---|---|---|
| The demo time has expired, buy the game… | 375 | 您的试玩游戏时间已经结束, 购买游戏来继续… | 278 | +78/200 | demo 弹窗（drawSplitString 换行域） |
| You have passed your fifth day… | 405 | 你已经度过了你试玩游戏的5天时间… | 213 | +13/200 | 同上（en 本就超宽） |
| Minecraft Multiplayer is currently not finished… | 287 | Minecraft的多人游戏目前并没制作完成… | 202 | +2/200 | 多人游戏提示 |
| Use %1$s, %2$s, %3$s, %4$s and the mouse… | 294 | 按%1$s、%2$s、%3$s、%4$s以及鼠标… | 195 | +45/150 | 帮助文本 |

- miss 串同长度上界（83 条）：>200 共 **27**（Top：`To prevent level corruption…` 58字→513px、`Minecraft detected a conflict…` 55字→495px——均为崩溃/对话框**多行文案**，非按钮）；>150 共 51。
- **按钮类控件实际零溢出**：词典 zh 无一条超 200 的按钮标签（超宽 3 条全是弹窗/提示文本）。

代际 **b1.7.3**：**宽度塌缩主导**——674/758 样本 zh 宽=0（CJK 不在 font.txt 144 表内），溢出仅 1 条（含 ASCII 占位符的 96px）。症状预期：居中委托 `x-w/2` 中 w=0 → 文本**左端钉在中心点**、右溢出；按钮标签全部偏右半个文本宽。
代际 **Classic/Infdev**：CJK 测宽/渲染**双 AIOOBE**（charWidth[256] 直接 char 值索引）——注入 CJK 不手术即崩。

## 三、判决

**H3 双钩 width 侧：可行，且各代成本分层明确**（静态仿真结论，活体待④）：

1. **算法同构性：高**。四代共享"跳码对宽 0 + 逐 char 累加"骨架，双钩的 width 钩只需一个循环壳 + 每代一个"表供给"适配器（&/§ 码值、索引方式、表外语义三参数）。1.1 的 unicodeFlag 分支与 §k 等宽打乱不破坏回算（打乱不改宽、flag 默认 false 且 zh 串走同一 e[c] 路径）。
2. **CJK 宽度供给断代（依赖链核心）**：
   - **1.1/b1.9+**：供给自带（glyph_sizes.bin 65536 全表 + CJK 页纹理，9px/字闭环）→ 双钩直接成立，**无需字形手术**；
   - **b1.7.3**：getStringWidth 对 CJK 恒 0 → 宽度钩必须**同时**注 font.txt 字符 + 扩 b[] 表（或反射改表为 65536 宽索引），且显示列表仅 288（字形几何烘焙在 GL 侧）→ **依赖字形层手术**（新显示列表段或改走纹理直绘），否则"居中钉中心点"症状全量出现；
   - **Classic/Infdev**：charWidth[256] 按 char 值直接索引，测宽与渲染**先崩后谈** → 依赖链=扩表(≥65536)→供字形（逐字符 quad 路径需新纹理页+UV 映射）→双钩才有意义。**字宽回算在这两代不是布局问题而是生存问题**。
3. **溢出风险规模：小**。真实词典 zh 平均比 en 窄（37.5 vs 67.5px），zh>200 仅 3/675 且全为多行弹窗文本（drawSplitString 域，非按钮预算）；按钮预算档（200/150/98/70）下词典真值零按钮溢出。风险集中在：①miss 串若按"同长度中文"直译会超 98/70 小按钮档（96/758 条 >98）——Z3a 自译预算应控制 **≤10 个 CJK 字**（98px）/小按钮 **≤7 字**（70px）、默认按钮 **≤22 字**（200px）；②1.1 全角标点（，！：FF 区）仅 2px 宽但 zh_CN lang 实际用半角标点，不受影响。
4. **症状预期**（若只钩绘制不钩宽度）：居中/右对齐按 en 宽定坐标、按 zh 宽绘制 → 偏移 (w_en−w_zh)/2，均值约 15px 左偏；b1.7.3 反向（w_zh=0）→ 全量右溢出；Classic/Infdev → 崩溃。**双钩必要性量化成立**。

**修正记录**：verscan/1.1.md "e byte[256]" → 实为 **byte[65536]**（ldc 65536 newarray byte + 65536B 资源实文件双证）；该修正使"1.1 CJK 宽度供给完整"成立（256 表将 AIOOBE）。

## 四、置信级

- **A/A2 宽度算法链：高**。四代原始 jar javap -c 逐指令摘录，PNG 同哈希对、font.txt 同哈希对交叉锁死；1.1 有符号移位 quirk 已标注边界。
- **B oracle：高**。自测 ALL PASS；表驱动==像素直扫双实现互证；对账锚点（空格=4、跳码=0、CJK 9px/0px/越界）逐代命中。
- **C 风险表：中**。宽度计算可信，但①83 miss 串的"同长度中文"是上界模型（真实 Z3a 译文通常短得多）；②串→控件预算为档位粗映射（未逐串定位到具体 Gui 调用点）；③b1.7.3/Classic 的塌缩与崩溃结论依赖"不注表"前提。活体截图/miss-log 验证留案卷④。
