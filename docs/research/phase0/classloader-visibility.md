# 案卷⑥ 资源可见性探针（Phase 0 · 静态+无头实证批）

> 判决对象：**H4**（`Instrumentation.appendToSystemClassLoaderSearch()` 追加搜索后，游戏自身字体加载代码能否发现注入的 glyph 页/glyph_sizes/词典件与词典类）。
> 取证纪律：A 段=实 jar `javap -c` 唯一事实源（钉 API 形状）；B 段=JDK8 无头探针实证（零 GL、零 Applet、游戏 jar 原样上 `-cp`），实验组/对照组双跑排假阳性。
> 批状态：**静态+无头侧完成（2026-12-05）**；Applet 容器形态与活体实跑归 Phase 0 ④（§5 边界）。

## 1. 现象 / 问题

本件字形层与词典层全靠**零写版本 jar** 的资源注入：agent premain 把含 `font/glyph_XX.png`、`glyph_sizes.bin`、派生词典的 jar 追加进 system ClassLoader 搜索路径。H4 问的是：**追加之后，游戏构造 FontRenderer 时那次 `getResourceAsStream` 到底看不看得到注入件**——不同 API 走不同搜索路径（Class 锚定走"该类定义者 CL"，getSystemResource 走 system CL，相对路径还叠包名前缀），不许默认成立。

拆两腿：
- **A 腿（静态）**：逐代钉字体资源读取点用的是哪条 API、路径是绝对还是相对——决定"system CL 追加"是否在它的搜索链上。
- **B 腿（实证）**：无头探针按 A 腿钉出的同款 API 组合查注入件，对照组（不挂 agent）排除既有资源假阳性。

## 2. 证据行 · A 段：加载链静态钉版（逐代 javap -c）

语料（原始签名件，SHA1=本批 `Get-FileHash` 实测）：

| 版本 | SHA1 | 字体链锚类（ldc 实名） | FR 实名 |
|---|---|---|---|
| c0.30-c | `51BC951530207B538596941A6F353F87DFC24233` | `com.mojang.minecraft.b.a` | `com.mojang.minecraft.e.l` |
| inf-20100327 | `47B1B32430A211520993552BA0A5E00C1AF44724` | `net.minecraft.client.a.i` | `net.minecraft.client.c.k` |
| b1.7.3 | `43DB9B498CB67058D2E12D394E6507722E71BB45` | `ji`（+表类 `fp` 自锚） | `sj` |
| 1.1 | `F690D4136B0026D452163538495B9B0E8513D718` | `yz`（+表类 `vx` 自锚） | `mq` |

> 锚类修正注记：立项背景里"c0.30-c 锚类 b/a=Textures"落空——该 jar 无顶层 `b.a` 字体类；全件字符串扫描（`Select-String "default.png"`）实锤引用方为 `com.mojang.minecraft.l`（Minecraft 主类，传路径）与 FR `e.l`（读流），ldc 锚=`com.mojang.minecraft.b.a`。**逐版独立钉兑现纪律**（案卷① §4 同款）。

### 2.1 c0.30-c —— `Class.getResourceAsStream(绝对)` + `ImageIO.read(InputStream)`

FR 构造器（`out/phase0/javap/c030_FR.txt` L22-25）：

```text
public com.mojang.minecraft.e.l(com.mojang.minecraft.k, java.lang.String, com.mojang.minecraft.b.a);
  23: ldc  #6   // class com/mojang/minecraft/b/a
  25: aload_2                       ← 路径实参 "/default.png"
  26: invokevirtual #36 // Method java/lang/Class.getResourceAsStream:(Ljava/lang/String;)Ljava/io/InputStream;
  29: invokestatic  #45 // Method javax/imageio/ImageIO.read:(Ljava/io/InputStream;)Ljava/awt/image/BufferedImage;
```

调用方 `com.mojang.minecraft.l`（`c030_l.txt` L670-686）：`679: ldc #70 // String /default.png` → `686: invokespecial e.l."<init>"`。纹理管理器 `com.mojang.minecraft.k`（`c030_k.txt` L375-387）同型：`ldc class b/a` → `Class.getResourceAsStream` → `ImageIO.read`（`##` 前缀=纹理包路径剥标头，仍绝对）。**全 jar 零 `getSystemResource` 引用**（字符串扫描）。

### 2.2 inf-20100327 —— 同型

FR 构造器（`inf_FR.txt` L28-34）：

```text
public net.minecraft.client.c.k(net.minecraft.client.o, java.lang.String, net.minecraft.client.a.i);
  28: ldc  #15  // class net/minecraft/client/a/i
  31: invokevirtual #31 // Method java/lang/Class.getResourceAsStream:(...)Ljava/io/InputStream;
  34: invokestatic  #40 // Method javax/imageio/ImageIO.read:(...)Ljava/awt/image/BufferedImage;
```

调用方 `net.minecraft.client.d`（`inf_d.txt` L731-737）：`ldc "/default.png"` → `c.k.<init>`。`a.i` 自身纹理加载同 API（`inf_a_i.txt` 六处）。**全 jar 零 `getSystemResource`**。

### 2.3 b1.7.3 —— 同款 + font.txt 表类

FR 构造器（`b173_sj.txt` L28-34）：`ldc class ji` → `ji.class.getResourceAsStream(aload_2)` → `ImageIO.read`；路径实参 `"/font/default.png"` 由 `net.minecraft.client.Minecraft` 传入（全件字符串扫描命中该类）。

字符表类 `fp`（`b173_fp.txt` L21-24）：

```text
  11: ldc_w #5  // class fp
  14: ldc       #3  // String /font.txt
  16: invokevirtual #20 // Method java/lang/Class.getResourceAsStream:(...)Ljava/io/InputStream;
  19: ldc       #4  // String UTF-8        ← InputStreamReader，非 ImageIO
```

**全 jar 零 `getSystemResource`**。

### 2.4 1.1 —— 三源全同款，含**按需绑页**（对照场景，非注入面——1.1+ 不在注入射程，此代证据用于上界对照与探针形状设计）

FR 构造器（`11_mq.txt` L71-97）：

```text
  71: ldc  #37 // class yz
  74: invokevirtual #58 // Class.getResourceAsStream(aload_2="/font/default.png")
  77: invokestatic #88 // ImageIO.read(InputStream)
  82: ldc  #37 // class yz
  84: ldc  #17 // String /font/glyph_sizes.bin
  86: invokevirtual #58 // Class.getResourceAsStream
  97: invokevirtual #57 // InputStream.read([B)      ← byte[65536] 一次灌入（案卷③ 已钉）
```

按需绑页 `mq.b(int)`（`11_mq.txt` L439-453）——**新增 unicode 页的运行时读取点**：

```text
   0: ldc  #16 // String /font/glyph_%02X.png
  13: invokestatic #64 // String.format
  17: ldc  #37 // class yz
  23: invokevirtual #58 // Class.getResourceAsStream
  26: invokestatic #88 // ImageIO.read
```

表类 `vx`：`ldc class vx` → `getResourceAsStream("/font.txt")`。**全 jar 零 `getSystemResource`**。

### 2.5 A 段结论表

| 代 | 读取点 | API | 路径形态 | system CL 追加在搜索链上？ |
|---|---|---|---|---|
| c0.30-c | FR ctor / 纹理 | `Class.getResourceAsStream` → `ImageIO.read(InputStream)` | **绝对** | ✅（锚类=游戏类=app CL） |
| inf-0327 | 同上 | 同上 | 绝对 | ✅ |
| b1.7.3 | FR ctor + `fp`/font.txt | 同上 + `InputStreamReader` | 绝对 | ✅ |
| 1.1 | FR ctor 三源（default.png / glyph_sizes.bin / **glyph_%02X.png 按需**） | 同上 | 绝对 | ✅ |

四代**无一使用** `ClassLoader.getSystemResourceAsStream`、相对路径或 `getResource(URL)` 变体——全部 `某游戏类.class.getResourceAsStream("/绝对路径")`。桌面直跑（`-cp`）时游戏类由 `sun.misc.Launcher$AppClassLoader`（=system CL）定义，`Class.getResourceAsStream` 委托定义者 CL → **追加的 jar 天然在其搜索链上**。静态侧 H4 成立；差异仅在消费端（ImageIO vs 字节数组读）。

## 3. 证据行 · B 段：无头探针实证

### 3.1 探针系统（可复跑）

代码入库 `java/agent/probe/`：`ProbeAgent.java`（premain：`appendToSystemClassLoaderSearch(res-inject.jar)` + 恒 null 无害 transformer）、`ProbeMain.java`（18 项 API 检查矩阵）、`InjectedDict.java`（注入词典类）、`make-res-inject.ps1`（造 `res-inject.jar`：假页 `font/glyph_DD.png`+假词典 `l10n/probe-dict.txt`+假类）、`run.ps1`（JDK8 全链：编译→造件→四代×实验/对照双跑）、`SignerRepro.java`（§3.4 约束复现）。

- 产物与原始输出：`out/phase0/probe/results-experiment.txt`、`results-control.txt`（各 72 行=4 代×18 检查）、`results-signer-repro.txt`。
- 注入页选 **DD 不选 4E**：1.1 官方 jar 实含 `font/glyph_4E.png`（4894B，对照 run V2 意外 HIT 暴露）——4E 是官方已供页，**DD 属官方缺失页带 D8-F8**，才是"新增 unicode 页"真场景。此坑本身即证据：探针路径必须与 jar 既有资产零交集。
- 游戏侧模拟=真实签名 jar 原样上 `-cp`（`-javaagent` 时 agent jar 与追加件同入 system CL），`Class.forName(name, false, sysCL)` 取锚类后逐 API 查询。

### 3.2 命中矩阵（四代结果完全一致，合并呈现；逐代原始行见 results 文件）

| 检查 | API 形态 | 路径 | 实验组 | 对照组 |
|---|---|---|---|---|
| S1/S2 | `锚类/FR.getResourceAsStream(abs)`（sanity：既有资源） | `/font/default.png`、`/default.png` | HIT | HIT |
| **K1** | **`锚类.getResourceAsStream(abs)`（A 段钉出的真实形状）** | `/font/glyph_DD.png` | **HIT 70B** | MISS |
| K2 | FR 类.getResourceAsStream(abs) | 同上 | HIT | MISS |
| K3 | 锚类.getResourceAsStream(abs)（词典件） | `/l10n/probe-dict.txt` | HIT 75B | MISS |
| K4 | 锚类.getResourceAsStream(`String.format("/font/glyph_%02X.png",0xDD)`)（1.1 `b(int)` 同款） | 同 K1 | HIT | MISS |
| V1 | `Class.getResource(abs)` URL 变体 | 同 K1 | HIT | MISS |
| V2 | `ClassLoader.getSystemResourceAsStream(无前导斜杠)` | `font/glyph_DD.png` | HIT | MISS |
| V3 | `ClassLoader.getSystemResourceAsStream(带前导斜杠)` | `/font/glyph_DD.png` | **MISS** | MISS |
| V4 | `getSystemClassLoader().getResource(相对)` | `font/glyph_DD.png` | HIT | MISS |
| V5 | 带包名游戏类 `getResourceAsStream(相对)`（包名前缀） | `font/glyph_DD.png` | **MISS** | MISS |
| V6 | 带包名游戏类 `getResourceAsStream(abs)` | `/font/glyph_DD.png` | HIT | MISS |
| D1 | `ImageIO.read(注入流)` 端到端解码 | 同 K1 | **OK 1x1** | MISS(no-stream) |
| C1 | 游戏侧 `Class.forName(注入 jar 类)` | `probe.injected.InjectedDict` | **HIT**（MARKER 可读） | MISS:CNFE |
| C2 | 游戏侧 `Class.forName(agent jar 类)` | `probe.agent.ProbeAgent` | HIT | MISS:CNFE |

对照组注入路径全 MISS、sanity 全 HIT → **假阳性排除**；实验组除 V3/V5（形态学必然 miss，见 §5）全 HIT，且 b1.7.3 与 1.1 的默认包锚类（`ji/sj/yz/mq`）在注入件在场时照常加载（`LOAD-*=OK cl=AppClassLoader`）。

### 3.3 签名 jar 默认包混装约束（本批最重要工程副产品）

首版探针把 agent/main 类放**默认包**，对照组即翻车（原始输出已录）：

```text
RESULT|b1.7.3|LOAD-ji|...|ERROR:java.lang.SecurityException: class "ji"'s signer information
does not match signer information of other classes in the same package
```

复现件 `SignerRepro.java`（默认包，故意）+ 签名 b1.7.3 上 `-cp`：加载 `ji`/`sj` 均 THROWN（`results-signer-repro.txt`）。机制：Mojang 签名 jar 的默认包类带 signer，探针无签名默认包类先占包 → 同包签名校验冲突。**推论（硬约束）**：真 agent 的 premain 类、注入 jar 内任何类**必须具名包**——b1.7.3 `sj`、1.1 `mq` 就在默认包，agent 类若混入默认包会让游戏 FR 类直接加载失败（启动即崩）。探针类迁具名包后四代全绿即反证。

### 3.4 词典类消费场景

C1 HIT：注入 jar 的类经 `Class.forName`（system CL）可见且静态字段可读——"词典以类形态随注入 jar 供给、游戏侧或 agent 侧按名消费"通路成立；且与 §3.3 联读：**具名包是前提**。

## 4. 判决

- **H4 = Confirmed（桌面直跑路径，静态+无头双证）**：四代字体链全部走 `Class.getResourceAsStream(绝对路径)`（锚类=游戏类=system/app CL 定义），`appendToSystemClassLoaderSearch` 后注入的**字形页（含 1.1 按需绑页 `glyph_%02X.png`）、`glyph_sizes.bin` 位、词典文件、词典类**四类载荷全可见，`ImageIO.read` 端到端可消费；四代行为一致，对照组零假阳性。资源注入层**无需替代通路**，README H4 行可转正（活体 ④ 复核后）。
- **边界（不在本判决射程内，挂 ④ 观察项）**：
  1. **Applet 容器形态**：Classic 经浏览器/启动器 applet 跑时游戏类由容器 CL（非 system CL）定义，`Class.getResourceAsStream` 委托的是那个 CL——**追加不传导**，H4 在该形态预期不成立。BetaCraft 桌面启动器对 Classic 档的实际启动形态（直跑 `-cp` vs applet 包装）待 ④ 活体点名；若为 applet 形态，替代通路候选（**Proposed**，未实现）：retransform FR ctor 改资源读取表达式为 agent 注入流，或 agent 自建 CL 注入口。
  2. **V3 教训**：agent 自身若用 `ClassLoader.getSystemResourceAsStream` 读词典，路径**不得带前导斜杠**（URLClassLoader 语义）。
  3. **V5 教训**：注入件必须放 jar **根路径**（与游戏字体路径 `/font/...` 对齐）；带包名前缀的相对查找本代链不存在，无影响。
  4. **§3.3 具名包硬约束**入 Phase 1 agent 骨架设计门禁（agent jar 与 res jar 的类一律具名包；资源条目不受签名约束）。
  5. 1.1 官方已含 4E 等 CJK 页（探针 V2 意外 HIT 暴露）——**1.1+ 不在注入面**，此坑转化为探针/工具纪律：注入面内代（Beta 及以前无 unicode 页）任何页皆为新增，但台架/探针资源路径必须与 jar 既有资产零交集防假阳性；若未来扩面，既有页三态探测归字形层设计。

## 5. 置信级

| 论断 | 置信 | 依据 |
|---|---|---|
| 四代字体链 API 形状=Class.getResourceAsStream(绝对) | **高** | 4 件原始 jar javap -c 逐指令摘录（§2 四段），全件 getSystemResource 零引用扫描 |
| 桌面直跑 append 后注入资源/类可见 | **高** | 无头探针 4/4 代 × 16 项全命中 + 对照 4/4 全零命中 + ImageIO 端到端解码 |
| 默认包混装必炸（具名包硬约束） | **高** | SecurityException 实锤 + 最小复现件双类复跑 |
| Applet 形态不可见（预期） | **中** | 仅 CL 层级推理（JLS/JDK 语义），未活体——归 ④，不许提前转正 |
| 活体游戏内字体页实际吃注入 | **未判** | 需 ④ 实跑截图（本批零 GL 无头） |

### 欠账

| 项 | 去向 |
|---|---|
| 活体：b1.7.3/b1.9-pre6 挂真 agent 实跑，glyph 页上屏；1.1 作面外对照（agent 在场应零必要动作） | Phase 0 ④ |
| BetaCraft 启动器 Classic 档启动形态（applet vs 直跑）点名 | Phase 0 ④ |
| 既有页探测与覆盖三态策略（4E 已含坑的正式对策） | 字形层设计批 |
