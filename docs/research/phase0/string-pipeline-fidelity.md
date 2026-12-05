# 案卷⑤（静态批）：字符串管线与格式码保真验证

> 判决对象：**替换后串流经各代字符串管线（格式化→拆行→渲染→阴影）时格式码/占位符/换行/代理对行为是否保真，替换点选位有无隐藏雷**。
> 取证纪律：实 jar javap 唯一事实源；①（draw-entry-shape-matrix + 13 verscan 卷）钉入口形状，③钉宽度算法同构，本卷只补字符串管线时序与字符级行为。活体测试矩阵冻结于 §5，供案卷④直接执行。
> 批状态：静态侧完成（2026-12-05）。jar：`%APPDATA%\betacraft\versions\{b1.7.3,1.1,c0.30-c,inf-20100327}.jar`（**1.1=对照代非注入面**，其 ST/拆行证据作上界对照与词典侧依据；注入面=Classic→Beta/RC 带）；解压目录 `out\phase0\<ver>\`；反汇编缓存 `out\phase0\_work\{sj,mq,el,ck,uq,agq}_disasm.txt`。

---

## 一、现象

1. **占位符在进 drawString 之前已被消费（本批最重，判决成立）**。1.1 ST=`abn` 的 `a(String,Object...)` 与 b1.7.3 ST=`nh` 的 `a(String,Object...)` 均在 ST 内部直接 `invokestatic java/lang/String.format`——调用方拿到的已是格式化后成品串。消费面（全 jar 常量池含 format 描述符 `(Ljava/lang/String;[Ljava/lang/Object;)Ljava/lang/String;` 者）：1.1={abn,cs,dr,gl,gx,hh,mq,qq}，b1.7.3={do,ex,jl,kh,nh,xm}。其中 mq 的 format 仅用于资源路径 `glyph_%02X.png`，与文案无关。另两类同源雷：(a) **StringBuilder 拼接**——1.1 hh（GameSettings）把多个 lang 片段拼成复合串再绘（options.sensitivity.min/max 等），b1.7.3 uq / 1.1 agq 的 HUD 调试行、版本号行同款；(b) **服务端预格式化**——chat/death/join 文案（"Joined Steve"、"%1$s was slain by %2$s" 成品）经网络包直达，客户端 chat 绘制路径零 ST/format 调用（b1.7.3 lang 根本无 multiplayer.join 键，1.1 亦无）。**结论：实见串=已格式化/已拼接串；词典按 1.1 模板值（含 %s）建键将永远 miss 实见串。** 受影响规模：1.1 en_US **31 键 / 40 处** % 占位（722 kv 行）；b1.7.3 en_US **5 键**；派生词典 zh_CN 内 **29 行**含 %（death.* 17 行/18 键、stat.* 4、achievement.* 2、demo.help.* 3、disconnect.loginFailedInfo、key.mouseButton、options.languageWarning 含字面 `100%`；genericReason="%s" 单值未入典）。

2. **拆行链**：b1.7.3 `sj.a(String;IIII)V`（drawSplitString）先 `split("\n")` 后 `split(" ")` 贪心拼词，**单词超宽有字符级硬断 fallback**（substring 逐字符测宽，trim 非空才画，行高 +8）；1.1 `mq.b(String;IIIIIZ)V` 同构，且硬断路径**带 § 跨行延续**（lastIndexOf("§")→"§"+后继码字 前置到余行；宽度跳码保证断点不落在码对中间）。b1.7.3 版**无任何 § 处理**。1.1 ChatAllowedCharacters=`vx` 仅含 allowedCharacters 表——**无 listFormattedStringToWidth**（该形态属 1.3.1+，本采样带不存在，无需接管）。拆行调用点：b1.7.3={vu=GuiUnlicensed, xm=GuiAchievements}；1.1={pg=GuiAchievement toast, qq=GuiStats, ro=GuiEnchanting}。**聊天无客户端拆行**（uq/agq 逐条 List.get→drawString 直绘，服务器 119 字符截行）；悬停文本=List 逐条整条直绘，无宽度拆行。**中文无空格→split(" ") 得单元素→走字符硬断：不溢出，但任意位置断行**。**真雷=钩点选位**：drawSplitString 调用方先拆行、每行片段再进 drawString——若钩只在 drawString 入口，查表拿到的是"拆碎后的行片段"，整句键全 miss。

3. **格式码保真**：§(167)/&(38) 解析全在私有渲染核内（toCharArray/charAt 循环），公共入口拿到的是未解析原串——**替换发生在 § 解析之前，译文保留原码位即行为等价**（码对跳 2、钳 15、shadow 槽 +16、颜色态机逐字节同构于原文路径）。宽度方法 § 跳码与渲染核一致（两 iinc=+2），宽度-绘制自洽。代际差异入判决：(a) Beta+ 码字查表前 `toLowerCase()`（§F≡§f），**Classic/Infdev 无 toLowerCase**（&E→indexOf -1→白）——译文码字大小写必须原样保留，&-带大写码会静默变白；(b) 未知码（§l/§o/§m/§n）两代 Beta 均钳 15 当 §f 白处理（**b1.7.3/1.1 无粗斜体下划线删除线**），b1.7.3 连 §k 都无（码表 16 字符）；(c) 1.1 §k 打乱循环作用于 vx.a 表内字符，**CJK 不在表内→不打乱→字面显示**（§k 段译文行为与英文不同）；(d) 行尾孤立 §：b1.7.3 走普通字符→fp.a miss→跳过；1.1 走 unicode 路径 a(char)→e[167]≠0 时**可能画出 § 字形**（活体判据，见 §5-R4）。

4. **字符级雷**：全代 UTF-16 char 遍历，代理对拆半。Beta 带安全：b1.7.3 半码→fp.a indexOf -1→静默跳过（宽 0）；1.1 半码→`a(char)` 入口 `e[char]==0→return`（glyph_sizes.bin 为 byte[65536] 直索引，D800-DFFF 区全 0）→静默跳过，宽同样 0——**非 BMP 字符=不可见+零宽，不崩溃不乱码**（已知限制，记录）。**&-带是崩溃雷**：c0.30-c `e.l` 的 renderString 与 getStringWidth 均 `a:[I; caload; iaload` **无边界检查**（charWidth=int[256]），char≥256 → **ArrayIndexOutOfBoundsException**；infdev `c.k` 宽度同款崩溃（渲染路径 put(c+char) 走 GL 未定义列表=静默，但布局路径先测宽→仍崩）。**&-带钩点注入任何 char≥256（含全部 CJK）=崩溃**，替换层必须代际门控（&-带仅 ≤255 字符替换，或字形层手术先行——与 QCL 256→4096 补丁同题）。阴影双绘幂等成立：b1.7.3 `a(String;III)V`→renderString(x+1,影)+b(String;III)V 同串；1.1 `a(String;III)V`→bidi 一次→renderString×2 同串——**入口层替换一次、两绘共用**；双钩 a/b 时第二次查表对已译串 miss→透传，幂等（前提：词典值不与任何英文键全等，需构建期查重）。1.1 bidiFlag：中文 requiresBidi=false→透传，钩在入口（重排前）不受影响（①已钉，本批复核字节码成立）。null 语义：渲染核两代均 null→return；**drawSplitString 两代 null→NPE**（split 前无检查）；getStringWidth null→0。

---

## 二、证据行（可复跑）

复跑前置：`out\phase0\{1.1,b1.7.3,c0.30-c,inf-20100327}\` 解压件在位（SHA1 同 verscan 各卷）。

### 2.1 占位符时序（任务1）

```powershell
# ST 内部 format（1.1）
javap -p -c -classpath out\phase0\1.1 abn
#   public java.lang.String a(java.lang.String, java.lang.Object...);
#      6: invokevirtual Properties.getProperty  ← 取模板
#     12: invokestatic  #41 // Method java/lang/String.format:(Ljava/lang/String;[Ljava/lang/Object;)Ljava/lang/String;
#     15: areturn                              ← 返回成品串
# ST 内部 format（b1.7.3，同型）
javap -p -c -classpath out\phase0\b1.7.3 nh
#      0-12: Properties.getProperty → String.format → areturn
#   ctor: ldc "/lang/en_US.lang" + ldc "/lang/stats_US.lang" + Properties.load(InputStream) ← ISO-8859-1 分水岭复核
```

```powershell
# 消费面 = 常量池含 format 描述符的类全集（PowerShell 二进制 grep）
$desc='(Ljava/lang/String;[Ljava/lang/Object;)Ljava/lang/String;'
Get-ChildItem out\phase0\1.1 -Filter *.class | Where-Object {
  [Text.Encoding]::ASCII.GetString([IO.File]::ReadAllBytes($_.FullName)).Contains($desc) }
# → abn, cs, dr, gl, gx, hh, mq, qq
# 同法 b1.7.3 → do, ex, jl, kh, nh, xm
```

```powershell
# 消费点抽样（1.1）
javap -p -c -classpath out\phase0\1.1 hh | Select-String 'cs\.|abn\.' -Context 3,0
#   a(int): 15: iadd; 16: Integer.valueOf; 19: aastore;
#           20: invokestatic cs.a:(Ljava/lang/String;[Ljava/lang/Object;)Ljava/lang/String;  ← "key.mouseButton"→"Button 2"
#   c(xt) 等: StringBuilder.append × abn.b 交替 → 多 lang 片段拼接复合串
javap -p -c -classpath out\phase0\1.1 gl
#   187: invokestatic cs.a("stat.craftItem", Object[]{ww.n()})  ← 成就描述建期即成品
javap -p -c -classpath out\phase0\1.1 dr
#   ctor dr(String,String,Object...): 28: invokevirtual abn.a:(Ljava/lang/String;[Ljava/lang/Object;)  ← GUI 构造期 format
javap -p -c -classpath out\phase0\1.1 qq
#   1626/1630: cs.a(String)+cs.a(String,Object...) → 1698: mq.a:(Ljava/lang/String;IIII)V  ← format→拆行→绘制全链
# mq 自身 format 仅资源路径：
javap -p -c -classpath out\phase0\1.1 mq | Select-String 'glyph_%02X' -Context 6,0
#   13: invokestatic String.format  ← private b(I)V 页纹理路径，非文案
```

```powershell
# 1.1 en_US 占位统计（31 键/40 处）
$kv = (Get-Content out\phase0\1.1\lang\en_US.lang -Encoding UTF8) | Where-Object { $_ -match '^[^#=].*=' }
($kv | Where-Object { ($_ -split '=',2)[1] -match '%' }).Count          # 31
(($kv | ForEach-Object { ([regex]::Matches(($_ -split '=',2)[1],'%')).Count } | Measure-Object -Sum).Sum)  # 40
# 形态：death.* 18 键（%1$s/%2$s，服务端消费）、stat.* 4、achievement.* 2、demo.help.* 3、
#       disconnect.genericReason=%s、disconnect.loginFailedInfo=Failed to login: %s、
#       key.mouseButton=Button %1$s、options.languageWarning 含字面 100%
# b1.7.3 en_US 仅 5 键含 %（demo.help.*3 + disconnect.*2）；无 multiplayer.join 键——
#   "Joined Steve" 类串=服务器成品（chat 包直达，见 2.2 聊天路径零 ST）
# 1.1 lang 亦无 multiplayer.join（Select-String 'multiplayer\.join|Joined' 零命中）
```

### 2.2 拆行链（任务2）

```powershell
# b1.7.3 drawSplitString 算法（FR-sj 行 694-839）
javap -p -c -classpath out\phase0\b1.7.3 sj
#    1: ldc #6 "\n"; 3: String.split → 多行递归 a(String;IIII)V + a(String;I)I 行高推进
#   62: ldc #7 " "; 65: split → 贪心拼词：141: a(String)I 宽度 < iload 4(宽限) 则继续 append
#  196-224: 单词超宽 fallback：substring(0,k+1) 逐字符测宽硬断
#  232: substring(0,k).trim().length()>0 才画 → 254: b(String;III)V → 257: y+=8
#  全法无 ldc "§" —— b1.7.3 拆行不懂格式码
# 1.1 drawSplitString（mq_disasm 行 1198-1405）
javap -p -c -classpath out\phase0\1.1 mq
# 同三段结构 + § 延续：262/367: lastIndexOf("§") → 270-299: var10="§"+charAt(idx+1)
#   → 323/345: 余行 = var10 + substring(k)（跨行颜色延续）
# 公开入口 1149: a(String;IIII)V = m(bidiFlag)→b(String)→b(String;IIII)V
# renderMessage 1179: a(String;IIIIZ)V = bidi→b(String;IIIIZ)V
# 调用点（常量池 grep 描述符 (Ljava/lang/String;IIII)V）：
#   b1.7.3 → sj, vu, xm    1.1 → mq, pg, qq, ro
#   vu=GuiUnlicensed(ldc "Minecraft Beta 1.7.3   Unlicensed Copy :(")
#   xm=GuiAchievements(ldc "Achievements","achievement.requires","/achievement/bg.png")
#   pg=GuiAchievement toast(ldc "achievement.get"→cs.a→234: mq.a(String;IIII)V)
#   ro=GuiEnchanting(ldc "Enchant","/gui/enchant.png")
# 聊天零拆行：
javap -p -c -classpath out\phase0\1.1 agq   # GuiIngame：2613: List.get → 2509: mq.b(String;III)V 直绘；
                                             # 全类无 cs./abn./format 引用（StringBuilder 仅调试行拼接）
javap -p -c -classpath out\phase0\b1.7.3 uq  # 1175-1202: ldc "Minecraft Beta 1.7.3 ( "+…+")"→StringBuilder→sj.a(String;III)V
# 悬停文本（描述符 (Ljava/util/List;II)V 持有类）：
#   b1.7.3 → dv(su.a/ci.a), ft, lg, rq   1.1 → adt(wq.a), cw(mx.a/bq.a), eg, hs, md(il.a)
#   均为 List 逐条整条 drawString，无宽度拆行
# listFormattedStringToWidth 不存在：
javap -p -classpath out\phase0\1.1 vx   # 仅 a:String/b:char[]/a()static——无方法面
```

### 2.3 格式码解析（任务3）

```powershell
# b1.7.3 核心（sj_disasm 行 455-649）
#  166: charAt(i)==167 → 175: ldc "0123456789abcdef"(16 字符,无 k/l/o) → 178: toLowerCase → 188: indexOf
#  193-207: idx<0||idx>15 → idx=15（未知码→白）
#  209-236: IntBuffer.put(c + 256 + idx + (shadow?16:0))（颜色显示列表）
#  273: iinc 6,2（码对跳 2）
#  288-321: 普通字符 fp.a.indexOf → 302: iflt skip → put(c + idx + 32)
# b1.7.3 宽度（行 651-693）：23: §→29+66 双 iinc=+2 跳码；55: b[idx+32] 同表宽
# 1.1 核心（mq_disasm 行 858-991）
#  24: §167 → 41: ldc "0123456789abcdefk"(17) → 44: toLowerCase → 54: indexOf
#  61-67: idx==16 → §k 随机模式；71: 非 k → 模式清 0；85: clamp 15（§l/o/m/n→白）
#  96-133: g[idx(+16 shadow)] → glColor3f；140+258: 双 iinc=+2
#  146-205: vx.a.indexOf；§k 模式且 idx>0 → 165-203: nextInt(vx.a.length()) 等宽打乱(d[idx+32]==d[rand+32])
#  207: 空格 j+=4；228: idx>0&&!unicodeFlag→a(idx+32)；else→a(char) unicode 页
# 1.1 宽度（行 1065-1147）：27: §→33+139=+2；39: vx.a；77-143: e[char] glyph_sizes nibble 公式（③卷）
# Classic/Infdev（&=38，无 toLowerCase）：
javap -p -c -classpath out\phase0\c0.30-c com.mojang.minecraft.e.l
#  66: caload; 67: bipush 38; 81: ldc "0123456789abcdef"; 88: caload; 89: indexOf ← 原字符，无 toLowerCase
#  95-100: idx<0→15；246: iinc 8,2；宽度 24-32: §→双 iinc=+2
javap -p -c -classpath out\phase0\inf-20100327 net.minecraft.client.c.k
#  118-141: 同款无 toLowerCase；225: iinc 6,2；宽度 24-32 同款
```

### 2.4 字符级（任务4）

```powershell
# c0.30-c 无界索引（崩溃雷）：
#  renderString 423-430: getfield a:[I; caload; iaload（char 直索引，无 iflt/if_icmpge 界检）
#  getStringWidth 36-44: 同款 → char≥256 → AIOOBE
# infdev：renderString 231-243: put(c + caload)（GL 未定义列表→静默）；
#  getStringWidth 35-44: a:[I; caload; iaload → char≥256 AIOOBE
# 1.1 a(char)（行 481-653）：0-9: e[char]==0 → return（D800-DFFF 全 0 → 静默跳过，无页加载无崩溃）
# 1.1 宽度 e:[B baload（行 1107-1115）：char 直索引 byte[65536]，恒在界内
# b1.7.3：fp.a.indexOf -1 → 302/325 skip（渲染）；48/66 skip（宽度）
# 阴影双绘同串：
#  b1.7.3 sj_disasm 423-443: a(String;III)V → a(...,iconst_1) + b(String;III)V（同 aload_1）
#  1.1 mq_disasm 655-682: m→b(String) 一次 → a(String;IIIZ)V ×2（同串，x+1/y+1 与 x/y）
# null：sj 455 行核 ifnonnull return；mq 993 行核 ifnull return；
#  sj.a(String;IIII)V 行 694 起 aload_1→split 无 null 检查（NPE）；mq 同（1198）
```

---

## 三、判决

### 3.1 占位符时序（本批最重）

| 项 | 判决 |
|---|---|
| 实见串形态 | **已格式化/已拼接成品串**（ST 内 format、GUI 构造期 format、StringBuilder 复合、服务端 chat 预格式化四路，全部先于 drawString） |
| 模板键命中前景 | 按 1.1 模板值（含 %s）建键 → **实见零命中**（"Wooden Sword Crafted" ≠ 键 "%1$s Crafted"） |
| 受影响键数 | 1.1 en_US **31 键/40 处**；b1.7.3 **5 键**；词典 zh_CN **29 行**；其中客户端 format 消费键仅 ~8（key.mouseButton、stat.*4、achievement.*2、disconnect.loginFailedInfo），其余 18+ 为服务端 death.*（chat 腿）；拼接复合串另计（hh 选项行、HUD 调试行——无 % 但整句键同样 miss） |
| 对策选项（Proposed，待拍板） | **A 模板匹配+重格式化**：含 % 键编译为字面段正则，命中实见串后按中文模板重注入捕获参数（覆盖客户端+服务端 chat 腿）；**B 排除**：% 键不入绘制层词典（接受英文，零成本）；**C 分层**：B 打底 + A 仅对 chat 腿（death/join 高频文案）启用；**D 最长键段译（段译兜底）**：整串查表 MISS 时扫描原串中的最长词典键段并就地替换——须词边界+最小段长防误命中，且替换段宽度与宽度钩同算法防居中歪。**D 的证据=④ C4 活证**：GuiTextField 聚焦态把光标拼进串 `drawString(text+"_")` → `MISS|New World_`(38642 帧) vs `HIT|New World`(19164 帧)；编辑态串逐字符变长+截断（`MISS|Will be saved in: New Worl`）→ **编辑态串无界，整串查表对该面天然不可达**。闪烁面交付拍板=**砍键 DNT**（④ C4：可编辑框初值类键不进出品词典，两态一致显英文）；D 保留给静态拼接面（滑条/提示行——恒显英文无闪烁，属覆盖率问题）。拼接复合串无占位符语义，A/B/C 均不覆盖——占比已由 ④ C4 完成活体量化（原"记 ④ 活体量化其占比"关闭） |

### 3.2 拆行链

| 项 | 判决 |
|---|---|
| drawSplitString 中文行为 | 无空格→字符硬断 fallback→**不溢出**，但任意位断行（标点可置行首，可接受）；1.1 跨行 § 延续、b1.7.3 无（断行后色丢） |
| 真溢出面 | 聊天（无客户端拆行，服务器按字符截→中文 2× 宽溢出）、调试/HUD 单行、按钮单行——**非拆行链问题，是单行直绘问题** |
| 钩点隐藏雷 | **Confirmed**：drawSplitString 调用方拆行后片段才进 drawString——钩点集合必须含 `a(String;IIII)V`(b1.7.3/1.1) + `a(String;IIIIZ)V`(1.1 renderMessage)，在拆行**前**替换；否则整句键（成就描述/统计行/无授权声明）全 miss |
| listFormattedStringToWidth | 本采样带**不存在**（vx 无方法面）——无需接管，判决关闭 |
| 调用点规模 | 5 类：b1.7.3{vu,xm} + 1.1{pg,qq,ro}；tooltip 为 List 整条直绘（无拆行），条目=词典值级，钩 drawString 即覆盖 |

### 3.3 格式码保真

| 项 | 判决 |
|---|---|
| 入口层替换保真 | **成立**：替换在 §/& 解析之前（原串未拆），译文保留码位原样 → 颜色态机/跳 2/钳 15/shadow 槽/宽度跳码全等价；宽度-绘制自洽 |
| 大小写雷 | Beta+ toLowerCase（§F≡§f）；**&-带无 toLowerCase（&E→白）**——译文管线禁改码字大小写；&-带 DNT 规则加一条 |
| 未知码 | b1.7.3/1.1 均无 l/o/m/n（→白）；§k 仅 pre6+；译文若引入 §l 等修饰码在两代都无视觉——词典值侧无 §（1.1 lang 值 § 计数=0，①卷），风险仅来自 chat 输入腿 |
| §k×CJK | 1.1 CJK 不在 vx.a 表→不打乱字面显；b1.7.3 无 §k→白。§k 段译文行为差异记录入矩阵 |
| 行尾孤 § | b1.7.3 跳过；1.1 可能画字面 §（e[167] 活体判据）——矩阵 R4 |

### 3.4 字符级

| 项 | 判决 |
|---|---|
| 代理对/非 BMP | Beta 带：半码静默丢弃（宽 0、不可见、不崩）——**已知限制记录**；**&-带：char≥256 → getStringWidth AIOOBE 崩溃**（c0.30-c 连 renderString 也崩；infdev 渲染静默但布局先测宽仍崩） |
| &-带替换门控 | **Confirmed 硬约束**：Classic/Infdev 替换层必须代际门控——仅 char≤255 的译文可入钩，否则先做字形层手术（目标形状已定=④ C5：backport 1.1 原生 65536 直索引 unicode 路，替代 QCL 256→4096 扩表方案）；CJK 直注=&-带必崩 |
| 阴影双绘幂等 | **Confirmed 可行**：入口替换一次两绘共用（同串引用）；双钩 a/b 时二次查表 miss→透传，天然幂等；前提=词典构建期查重"译文值≠任何英文键" |
| bidi | 中文 requiresBidi=false 透传；钩位置在 b(String) 之前（入口）→ 不受重排影响（①结论复核成立） |
| null | 渲染核 null 安全；drawSplitString null→NPE——钩子替换函数禁返 null（miss 时返回原串） |

### 3.5 ①卷修正记录
- 1.1 **GuiScreen=ug**（extends nr），非 aer（aer 是 nr 直系的某 HUD 子屏）；`dr/qq/c/pg` 均 extends ug。①卷字母表笔误，不影响其入口形状判决。

---

## 四、置信级

**高（静态侧）**。全部判决出自原始 jar javap -c 直接摘录，消费面/调用点用常量池描述符全集 grep 封闭枚举（无遗漏类）；占位统计为 jar 内文件直接计数。折扣项：(1) 静态可见串全集≠活体渲染串集（拼接复合串占比、分支覆盖待 ④ miss-log 量化——编辑态复合串一面已由 ④ C4 兑现并催生对策 D，滑条/HUD 拼接面占比仍未逐类量化）；(2) 1.1 行尾孤 § 字形、§k×CJK 不打乱、硬断标点行首三项为字节码推断，需活体目检转正；(3) 服务端格式化腿（death/chat）以客户端零 ST 引用+lang 无 join 键反证，未拆服务器 jar。

---

## 五、案卷④活体测试矩阵（冻结，16 行）

> 通用前置：javaagent 钩点集 = 各代 FR 公共 `drawStringWithShadow`/`drawString` + `drawSplitString` +（1.1）`renderMessage` + `getStringWidth`；&-带（c0.30-c/inf-20100327）另设 CJK 门控开关（R11 判据）。判据列=通过标准；预期症状列=不通过时的可观测故障。

| # | 输入串 | 注入路径 | 判据 | 预期症状（若不通过） |
|---|---|---|---|---|
| R1 | `""` | drawString/Width/Split 三点 | 不崩；宽=0；无像素 | NPE/空白框 |
| R2 | `null` | drawString（核）；drawSplitString | 核=静默 return；Split=宿主本就 NPE（基线对照，钩不得新增） | 钩子把 miss 译成 null→新崩溃点 |
| R3 | `§a你好`（单码） | drawStringWithShadow | "你"=绿色；§a 不显形；宽=单字宽 | 码字漏显/颜色丢失 |
| R4 | `§a你§b好§`（多码+行尾孤§） | drawString | 前绿后蓝；行尾 §：b1.7.3 不显、1.1 记录是否显字面 §（§3.3） | 行尾 § 乱码块 |
| R5 | `§Ftest` / `&etest` | 分代 | Beta：§F≡§f 红；&-带：&E→白（无 toLowerCase，§3.3） | 大写码行为跨代错位 |
| R6 | `§l粗§o斜§m删§n下` | drawString | 两代 Beta 全白（未知码→15）；无修饰渲染=官方行为，非 bug | 误判为丢失效果 |
| R7 | `§kabcd` / `§k中文` | drawString（pre6/1.1） | 英文等宽打乱；CJK 不打乱字面显（§3.3）；b1.7.3 两段均白静 | §k 段译文被误改 |
| R8 | 模板串实见体 `Wooden Sword Crafted` | 统计屏（1.1 qq） | 对策 A 命中→"合成了木剑"类；对策 B 下保持英文 | 半替换（模板原文漏显 %1$s） |
| R9 | 服务端成品 `Steve joined the game`/death 消息 | 聊天（uq/agq） | chat 腿按对策分层处置；玩家名不被替换 | 玩家名被当键替换 |
| R10 | 中英混排 `保存 Save 退出 Quit` | drawString | 混排宽度=两侧之和；逐 char 无跳变 | 宽度错位/半字截 |
| R11 | 非 BMP `😀你好` | 分代 drawString+Width | Beta：😀两半码均不可见、宽 0、不崩；**&-带：门控关闭时原串透传不崩；门控旁路验证透传路径**（直注应 AIOOBE——仅作负向对照） | &-带崩溃=门控失效 |
| R12 | 超屏宽单行（40+ 汉字无空格） | drawString 直绘（聊天腿） | 溢出屏右缘=官方行为（无客户端拆行，§3.2）；记录溢出像素 | 误期望自动折行 |
| R13 | 同 R12 串 | drawSplitString（成就/统计） | 字符硬断折行、不溢出；1.1 § 跨行延续、b1.7.3 断行后色丢（基线记录）；标点行首出现率 | 溢出/整句不折 |
| R14 | 任意译文串 | drawStringWithShadow | 阴影偏移 (x+1,y+1) 与前景**同文同码**；替换日志计数=每调用 1 次（幂等，§3.4） | 影/前景文字不一致 |
| R15 | 中文长句 | drawSplitString 调用方（如 1.1 pg toast） | **钩在拆行前**：整句一次替换后折行；若日志见行片段查表→钩点漏 Split 入口（§3.2） | 半英半中混排行 |
| R16 | zh_CN 加载后 | 1.1 全链 | `abn.d()`→unicodeFlag=true→CJK 走 a(char) 路径（e[c]=0 时静默不可见，非崩溃）；b1.7.3 无 flag→fp.a miss 静默 | 页纹理缺失崩溃（glyph_D8 类） |

矩阵执行注记：R5/R11 需双 jar 对照跑；R8/R9 判据随 §3.1 对策拍板（A/B/C/D）改写后执行；R13/R15 共用一次截图。
