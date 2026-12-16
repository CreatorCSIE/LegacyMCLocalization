# 案卷㉝ · QCL 1.7.0 / Android AVD 共存实测：两案定谳（ASM bootstrap 劫持 + alpha 路径丢旗标）

> 2026-12-16。构件：`out/agent/l10n-agent.jar`（fat jar，md5 `f2682cac`，v0.2.5 构建线）。
> 台架：AVD Pixel_6（API 34 x86_64，`-gpu auto`）× QCL 1.7.0 release（`com.qcl.launcher`）。
> 注入：`qcl.cfg → extraJavaFlags`：`-Dl10n.debug=1 -javaagent:/storage/emulated/0/QCL/l10n-agent.jar=lang=zh_CN,mode=zh,log=<per-version tsv>,diag=on`。
> 前置：QCL 设置「远古版语言」已切 `en_US`（`qcl_lang.txt` + SP `qcl_legacy_cn` 双写）。

## 结论一句话

**LMC 本体在 Android 上加载/探测/遥测链全通，但 QCL 壳上两案挡路：②beta 带被本件 ASM bootstrap 腿崩死（本件缺陷，必修）；①alpha 带被 QCL 自身崩溃+重试丢旗标挡死（QCL 缺陷，可做防御性支持）。**

## 案① a1.2.0（alpha 带）：QCL 重试路静默丢 `-javaagent`

证据链（`pojav_latest_log.txt` + `qcl-launch.log` + `l10n-miss-a120.tsv`）：

1. agent JVM 正常起：`L10N|premain|mode=zh|entries=956`、`QCL|PRESENT@premain(font.txt cjk=3916)|action=glyph-suppress`、`QCL|PRESENT@lg|bytes|COMPATIBLE|action=dict-only`、`FR|lg|profile=beta-§+qcl|draw=a/b|width=a|glyph=off`（526 类全扫，唯一 FR 命中，无重复加载）。
2. 首发即崩：`SEVERE: Unable to launch` ← `NoSuchMethodError: net.minecraft.launchwrapper.injector.VanillaTweakInjector.loadIconsOnFrames()V` @ `AlphaVanillaTweakInjector.startMinecraft:203`——QCL `qcl_appletfix.jar` 按新版 LW 编译，运行时 classpath 是 `launchwrapper-1.5`，方法不存在。
   **（2026-12-16 补强：措辞精化=签名漂移非方法缺失。** 实 jar javap（libraries.minecraft.net `launchwrapper-1.5.jar`，一级）：1.5 只有 `loadIconsOnFrames(Ljava/io/File;)V`，且 1.5 自家 Alpha 注入器字节码即调带参形；姊妹仓参考树 `LegacyLauncher`（build.gradle version=1.12）该方法已改无参形 `loadIconsOnFrames()`（VTI L90/AVTI L159 调用位）。appletfix 按 1.12 无参形编译、运行时喂 1.5 → 名字在场描述符不在场。**）**
3. QCL 回退：**native log 共 5 次 `launchJVM`（argc=80→81×4），全 log 仅 1 次 `L10N|premain`**——重试 argv 由 QCL 自拼，**不含 extraJavaFlags**，agent 在回退进程里根本不存在。
4. 用户实见中文菜单 = 回退 JVM 吃 QCL 类覆盖汉化（alpha 带文案烘焙进重编译类，与 lang 文件无关，切 EN 不救）；`STAT|calls=0|hits=0|misses=0` 与「屏上有中文」不矛盾——两回事在两个进程。

定性：**QCL bug**（appletfix×LW1.5 编译错配 + 重试丢旗标双连）。`UNVERIFIED@30s` 探针首枪即中，设计价值坐实。

LMC 侧可做支持（用户拍板方向）：**织入轨修正（2026-12-16）=alpha 前端链不走 LaunchClassLoader**——AVTI（appletfix，系统 CL 可见）静态解析 VTI 时，VTI 同样由系统 CL 从 classpath 的 launchwrapper-1.5.jar 加载，本件 LW 链 transformer 对其不可见。改走 **premain `inst.addTransformer` 第二轨**（专滤 `net/minecraft/launchwrapper/injector/VanillaTweakInjector`，load-time 触发补 `loadIconsOnFrames()V` 桩：`try { loadIconsOnFrames(VanillaTweaker.gameDir) } catch Throwable → QCLFIX|stub 记账`；1.5 在场形=`(File)V`，gameDir 语义 javap 实证）。落地前置：transformer 触发时打 `loader=` diag，实锤 VTI/AVTI 加载者归属（防 QCL 把 appletfix 塞进 LaunchClassLoader URL 的分叉形，则两轨并挂）。建议 opt-in 键（如 `qclfix=on`）+ 形状锚点取证（VTI 缺 `()V` 且宿主有 `()V` 引用才织），按本仓戒律登记后方可宣示支持。

## 案② b1.7.3（beta 带）：本件 ASM bootstrap 腿劫持 launchwrapper 的 ASM，崩

证据链：

1. agent 局启动即死，栈：
   ```
   TypeNotPresentException: Type ch not present
     at org.objectweb.asm.SymbolTable.addMergedType
     at org.objectweb.asm.ClassWriter.getCommonSuperClass
     at VanillaTweakInjector.transform
     at LaunchClassLoader.runTransformers
   ```
   **`SymbolTable` 是 ASM 9.0+ 才有的类**——VanillaTweakInjector（编译目标 asm-all-4.1，QCL classpath 自带）实际跑在了本件解进 bootstrap 的 asm-9.7 上。
2. 机制：fat jar ASM 腿 `appendToBootstrapClassLoaderSearch(asm-9.7)` → bootstrap 父优先 → 全 JVM `org.objectweb.asm.*` 被 9.7 接管 → LW 的 transformer 链（4.1 语义：`COMPUTE_FRAMES` 默认 `getCommonSuperClass` 用 `Class.forName` 查游戏混淆类）在 9.7 实现下炸 `ch`。
   **（2026-12-16 补强：根因=两代 `getCommonSuperClass` 失败语义分家。** 实 jar javap（launchwrapper-1.5 VTI，一级）：`transform` 用 `new ClassWriter(I)`+COMPUTE_FRAMES 且**未覆写** getCommonSuperClass → 走 ASM 默认实现。4.1 默认=查不到 **catch 静默回退 `java/lang/Object`**（帧退化可跑）；9.7 默认=`SymbolTable.addMergedType` **抛 TypeNotPresentException**（且查类 CL=ASM 加载者=bootstrap，游戏类必不可见）。同字节码 4.1 糊弄、9.7 当场炸；桌面链无此 transformer 帧合并路径故不可见。**）**
3. 反证：**撤 agent 旗标同版本秒起、菜单正常英文**（顺带验证 QCL lang 切 EN 在 beta 带生效——文案走 lang 文件，与 alpha 带类覆盖机制分轨）。

定性：**本件缺陷**。v0.2.1「bootstrap ASM 优先于 legacyfix 系统 CL 副本」的设计在「宿主自带第二份 ASM」的壳上必炸，桌面 AtticCLI 链无第二 ASM 用户故不可见。

**修法（T1，必修）**：ASM relocate/shade 进 `com.legacymc.l10n.shaded.asm.*`——本件自用私有副本，零全局劫持；bootstrap append 整条腿可退役（遮蔽 legacyfix 副本的原始动机随改名消失）。修后 H5「Verified 态」在 Android 才有机会真正验通。**（2026-12-16 已落地：见 §工单 T1 行；补充实证=ASM 9.7 `MethodRemapper` 覆写 `visitFrame→remapFrameTypes`（javap 对榫），帧内旧包名引用随遮蔽全量重映射，`ClassWriter(0)` 直拷安全。）**

## 环境策略（2026-12-16 用户关切定调）

- **双环境焦虑的通用解=T1**：relocate 后本件对宿主 ASM 零接触，纯 LW/appletfix 混搭/任何第二 ASM 壳全免疫；面向未来所有宿主。
- **T2 锚形=漂移检测器非 QCL 特供**：`VTI 缺 ()V ∧ 宿主引用 ()V` 双条件才织——纯 LW 1.5（1.5 自家 AVTI 调带参形，javap 实证）与纯 LW 1.12（原生在场）均 no-op；以后任何壳同型漂移自动救场。
- **不建通用缺方法补桩层**：appletfix 其他潜在 1.12 API 漂移（VanillaTweaker 字段形/Launch API 差异）一案一锚逐案登记，炸新签名再立案。
- **回归主轴**：纯 LW 为 CI/活跑主面（桌面 AtticCLI 三带=主 oracle），QCL/AVD=外部验证壳；T1 验收序=桌面纯 LW 全绿→AVD 复跑本卷三局。

## 工单

| # | 内容 | 优先级 |
|---|---|---|
| T1 | ASM 9.7 relocate（shade 进具名包），废 bootstrap append；回归 Phase 0/1 烟雾 + b1.7.3 活跑 | **已落地（2026-12-16，待收口）**：`java/agent/tools/Relocate.java`（ASM 官方 ClassRemapper，构建期依赖 asm-commons-9.7.jar 不随包）遮蔽进 `com.legacymc.l10n.shaded.asm.*`；L10nAgent bootstrap 腿退役；验形三查过（jar 零 `org/` 零 `lib/`、shaded 40 类、我方类 javap 残引用零）+ 烟雾六组全绿 + b1.7.3 纯 LW 活跑 BANNER 对榫（entries=956/FR 织入成）。待：0223 局+实屏圈+AVD 复跑（=T4） |
| T2 | VTI 补桩走 **premain `inst.addTransformer` 第二轨**（系统 CL 类不经 LW 链，见 §案①织入轨修正；opt-in `qclfix=on`），alpha/classic 带在 QCL 首发路存活 | 支持项（用户拍板做，硬依赖 T1 先行） |
| T3 | 向 QCL 上游通报：重试路丢 `extraJavaFlags`（建议旗标随重试保留） | 记账 |
| T4 | T1 后重跑本卷全部实验（a1.2.0 + b1.7.3 + c0.0.14a_08），补 H5 Android 侧判决 | 收口 |

## 正面战果（Android 首验已通项）

- `/sdcard` FUSE 路径 agent 加载 ✓（§12 GL4ES-Fix 旧疑彻底翻案）
- premain → 三态探测（PRESENT@premain 字表探针 / PRESENT@lg 字节锚）→ COMPATIBLE 决策 → miss 文件全流（52KB 完整诊断流）→ 退出 STAT 汇总，链路全通
- 526 类全扫形状判定零误报（`ih` NBT 类 `(String)I` 撞 width 签名被正确拒）
- 本地复现台可用：`Instrumentation` 假代理直调 `FrTransformer.transform` 验织入（hook 注入 a/b/width 三处，`javap` 对榫）
