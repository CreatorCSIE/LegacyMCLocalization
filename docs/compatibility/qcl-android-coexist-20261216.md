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

## 案③ b1.7.3 × shade 新构建 AVD 实测（`4ef77fbc`，2026-12-16 23:15 构建 / 15:26 实跑）：T1 实机通过 + FR 身份悬案

1. **T1 实机验证通过**：同旗标不再崩（案②局同款参数直接 TypeNotPresent），会话完整跑完（BANNER→全类扫描→UNVERIFIED→退出 STAT）；`shaded/asm/` 40 类在包内确认。
2. **屏幕真相（用户复述修正）**：菜单=**英文**（LMC 零介入）；先前「还是QCL词典」= 用户经**游戏内 QclLangScreen 切语言**看到的 QCL 译文——QCL 运行时补丁链活着，且 **javassist 类在 b1.7.3 游戏 JVM 内被加载**（本 jar 静态面无 javassist=QCL 运行时 agent 实锤）。
3. **悬案（新）**：LMC 形状命中并织入 `sj`（`FR|sj|profile=beta-§+qcl|draw=a/b|width=a|split=a`）；jar 静态扫描 GUI 调 `sj.a/b(String,III)V`×20、`width`×12，无子类劫持虚派发，单 JVM、文本正常渲染——**calls=0**。双 L10n 副本假说已否（单 BANNER、零词条记录）。近失：`fd`（33KB，`draw=1|w=true|intTbl=false` 被拒）；`sj` 恰为本件注释的「QCL 补丁标记类名」。**最强解释=运行时字节≠jar 字节**（QCL javassist 运行时 agent 改写调用面或 FR 本体，且其注册序可能在本件之后——`fix=list-this-agent-AFTER-font-agent-on-cmdline` 预言命中）。
4. **T5 探针工单（判死案③）**：UNVERIFIED@30s 增打三行——①`inst.getAllLoadedClasses()` 列方法面含 `(String,III)V` 的类+各自 ClassLoader；②反射读 `Minecraft.fontRenderer` 运行时实际类；③transform 对 `sj`/`fd` 进出口字节 md5 dump（对比 jar 原始值，判定后续改写）。AVD 复跑一局即可定谳。

## 案③ 终审（v3/v4 探针局，2026-12-16 16:0x）：**双 L10n 副本实锤，钩子一直是活的**

v4 探针（L10n 副本清点+反射直调）铁证：

| 副本 | Loader | CALLS | hook("Cancel") |
|---|---|---|---|
| #1 | `LaunchClassLoader@71dac704` | **1,180,490**（12s +20万，持续增长） | `Cancel`（**词典空**） |
| #2 | `AppClassLoader`（premain 那份） | 5（=探针自调次数） | `取消`（词典在这份） |

**真相**：LMC 织入的钩子在 sj 定义字节里、sj 就是游戏 fontRenderer 实例（v3 探针 `FR-field=q|class=sj` 实证）、游戏每帧调它百万次——**但 LaunchClassLoader 是激进子优先**，`com.legacymc.l10n.L10n` 被它从自己的 classpath（agent jar 不知何故进了游戏 -cp/LW URLs）加载成第二份**未 init 的空副本**，钩子全打在空词典上；premain 那份（词典/计数器/miss 流/UNVERIFIED 探针所在）游戏碰不到 → 屏幕英文 + STAT calls=0。此前所有「被改写/抹钩」假说全部推翻（这台 JVM 物理禁 retransformable transformer，见下）。

**附带发现（对 LMC 架构有普适意义）**：
1. **QCL 捆绑 JRE8 禁 retransform**：`addTransformer(...,true)` 抛 `UnsupportedOperationException: adding retransformable transformers is not supported in this environment`，且 **premain 抛异常=JVM abort**（与 GL4ES-Fix 表 miss 同行为）。LMC 的 T2 若含「二道 addTransformer/retransform」方案在此环境直接炸，必须纯 premain 单道。
2. **MioLibPatcher（1.7.0 内置 agent，811KB）**：`Can-Retransform-Classes:true`，16 个 transformer 全为 mod/现代库目标（sodium/smoothfont/TTS…），**对远古 FR 零触碰**——无辜，案③与它无关。
3. probe 教训：`getAllLoadedClasses()` 在 ART+大堆上可能分钟级，探针线程两轮没跑完即此因；v4 用一次性缓存 mcClass 后正常。

**T6 修复工单（案③正解，一行级）**：premain 只存配置；在**首次命中 FR 类的 transform 里**用该次调用的 loader 参数 `l` 做 `Class.forName("com.legacymc.l10n.L10n", true, l)` 并 init（词典/计数器/miss 流/探针全绑到钩子实际解析的那份）。可选加固：查明 agent jar 为何进了 LW URLs（QCL 把 -javaagent 路径也拼进 -cp？），从源头消灭副本。

## H5 Android 判决收口（T6 版 `91a361c1`，2026-12-17 00:19 构建 / 实机首秀 PASS）

`VERIFIED|dict-leg-live-on-patched-FR` + **STAT calls=2,105,831 | hits=879,388 | misses=449,761 | distinct-hit=45 | distinct-miss=161 | seg=204,866 | tpl=940**。词典腿在 QCL 重编译 FR（sj）上满负荷存活；probe 证 LW 副本已正确 init（`hook(Cancel)=取消`），copies=2 属 T6 设计态（init 绑定义 loader）。

遗留两账：
1. **T7·字形策略升级**：现态 `glyph=off`（QCL Present→抑制），屏幕字形全源 QCL 3916 CJK 表——LMC 现代译词超出该表覆盖/存在错位字符，实机可见错字形。候选路线：(a) 运行时把 LMC 派生字形**合并进 QCL 的 font.txt/glyph 通道**（overlay 缺字，保留 QCL 已对部分）；(b) 彻底接管字形腿（QCL Present 也强制上 LMC 1.1 页集，需摸 QCL 重编译 FR 的 glyph 读取路径再织一层，风险高）；(c) 词典输出限长 QCL 覆盖字符集（损翻译质量，否）。建议 (a)。
2. **distinct-miss=161**：本局未覆盖串清单已在 miss 流 `SEG/…` 段，可作词典扩充工单输入。

## T2 alpha 带实机判读（a1.2.0，2026-12-17 00:31）：机制全通，语义撞墙=类常量烘焙

`STAT calls=269,182 | hits=0 | distinct-miss=24 | VERIFIED`——T2 守卫成功（agent 首发存活进菜单，钩子海量执行），**但 alpha 带 QCL 汉化=GUI 类常量池烘焙中文**（非 lang 文件、非运行时可关），LMC 英文键词典对已中文输入必然 0 命中 → 屏幕维持 QCL 措辞。MISS 流样本 `渲染距离：FAR` 等即烘焙串。

**决策菜单（2026-12-17 定稿）**：剥离方向成立，但**责任归启动器侧，不归 LMC**（层级：启动器管「选谁汉化」，agent 管「怎么汉化」；LMC premain 反向覆盖 jar 属倒挂且与 QCL 重打拉锯）。落点：
- **Seashore（自家 QCL 分叉）主路**：设置加「中文引擎」三态 `off / QCL传统 / LMC agent`——选 LMC 时跳过 LegacyChinesePack `applyIfNeeded` + 启动链挂 `-javaagent:l10n-agent.jar`（版本参数传家族名，精确版本号=JVM abort，§12 教训）；即激活此前挂账的 LMC 集成项。
- **QCL 上游工单（并入 T3 报单）**：cn 无真 OFF 档（切 English 仍留烘焙类+字形资产），建议加 OFF=还原 .orig 不注入。
- LMC 侧维持 fail-open 共存现状（Present→glyph-suppress+词典腿），不做剥离。
- 覆盖外版本（无补丁态）LMC 双腿天然全量接管——本卷全部机制验证即其就绪证明。

**支持范围定稿（用户拍板 2026-12-17，随 v0.2.6 发版口径）**：QCL 壳上 LMC 有效面=**Beta 带**（H5 收口实证）；**Alpha 及以下带无效=LegacyChinesePack 所致**（类覆盖烘焙中文，§T2 实机判读：a1.2.0 局 calls=269,182/hits=0——钩子全活在输入面撞墙；classic 带同源推断，未单独实机）。**非本项目缺陷、不计入 LMC 挂账**——修复路=启动器侧「中文引擎」三态开关（T7，Seashore 仓）。

## 工单

| # | 内容 | 优先级 |
|---|---|---|
| T1 | ASM 9.7 relocate（shade 进具名包），废 bootstrap append；回归 Phase 0/1 烟雾 + b1.7.3 活跑 | **已落地（2026-12-16，待收口）**：`java/agent/tools/Relocate.java`（ASM 官方 ClassRemapper，构建期依赖 asm-commons-9.7.jar 不随包）遮蔽进 `com.legacymc.l10n.shaded.asm.*`；L10nAgent bootstrap 腿退役；验形三查过（jar 零 `org/` 零 `lib/`、shaded 40 类、我方类 javap 残引用零）+ 烟雾六组全绿 + b1.7.3 纯 LW 活跑 BANNER 对榫（entries=956/FR 织入成）。待：0223 局+实屏圈；**AVD 复跑已过（案③，2026-12-16：不再崩=T1 实机坐实，但引出 FR 身份悬案）** |
| T2 | VTI 补桩走 **premain `inst.addTransformer` 第二轨**（系统 CL 类不经 LW 链，见 §案①织入轨修正；opt-in `qclfix=on`），alpha/classic 带在 QCL 首发路存活 | **已落地（2026-12-16，待 AVD 实机）**：`QclFix.java` 双条件锚（VTI 缺 `()V` ∧ 有 `(File)V`=1.5 漂移特征；1.12 原生/无带参形均 no-op）+ COMPUTE_MAXS 织桩（帧手写 F_SAME1，不碰 getCommonSuperClass）+ 桩体 `try{(File)V(gameDir)}catch{qclfixStub 记账}` + diag `QCLFIX|weave/skip|loader=`。SmokeQCL 四断言 PASS+六组回归全绿+桌面验腿局 `rail2-attached` 零误织。**AVD a1.2.0 实机圈 ✅（2026-12-17 00:31）**：首发存活进菜单、VERIFIED、calls=269,182——机制层全通；屏幕仍 QCL 措辞属语义层（类常量烘焙，见「T2 alpha 带实机判读」节，接力表并入 T7 决策） |
| T3 | 向 QCL 上游通报：重试路丢 `extraJavaFlags`（建议旗标随重试保留） | **已带回战果（2026-12-16）**：上游回 `fix=list-this-agent-AFTER-font-agent-on-cmdline`——本件 `-javaagent` 须排在 QCL font agent **之后**。此言直接升级案③主嫌=注册序覆盖（QCL javassist 运行时 agent 后跑重写 sj 字节，盖掉本件 load-time hooks→calls=0）。下一步（AVD 零代码实验）：旗标调序复跑 b1.7.3，`calls>0` 即案③销案+H5 beta 带转 Verified；无论成否 T5 探针照跑补定罪链（并验末位注册时 hooks 存活）。 |
| T4 | T1 后重跑本卷全部实验（a1.2.0 + b1.7.3 + c0.0.14a_08），补 H5 Android 侧判决 | **收口（2026-12-17）**：b1.7.3→案③终审→T6 实机 PASS（H5 beta 带 Verified，见收口节）；a1.2.0→T2 机制通/语义撞墙=LegacyChinesePack（支持范围定稿见 §T2 判读末段）；c0.0.14a_08 未单独实机——classic 带与 alpha 同机制（烘焙类），随「Alpha 及以下无效」定稿并入 T7 启动器路，不再单列 |
| T5 | 案③运行时真相探针 | ✅ **定罪完毕（2026-12-16 深夜）**：LMC 版 DIAG 探针 + 我方外挂 v2/v3/v4 探针合证，结论见「案③ 终审」——双 L10n 副本，钩子百万次活调打在空副本上 |
| T6 | **L10n 绑 loader（案③正解）**：首次 FR transform 命中时用定义 loader `Class.forName("com.legacymc.l10n.L10n",true,l)` 解析副本并交棒——词典/计数/miss 流/探针全绑钩子实际解析的那份；可选追查 agent jar 混入 LW URLs/-cp 的来源 | **已落地（2026-12-17，待 AVD 实机圈）**，实现相对工单原案两处修正：**①形态**=非「premain 只存配置」，而是 premain 照表面 init 系统侧副本 + `FrTransformer.transform` 首命中 `L10n.bindLoader(loader)` 交棒——桌面主链零改动（同副本解析=no-op 哨兵），且 FR 万一不命中时启动诊断流仍落 misslog；**②交接面**=不只 init：`emit` 全行转发（banner/recordFr 共用，防 `L10N|L10N|` 双前缀故绑 emit 非 banner）+ `qclCompatible` 转发（Verified 武装腿须落在 CALLS 实际增长的那份，否则判决双哑）+ `fatal` 双侧同步停 + `setInstrumentation` 送探针腿；系统侧 `logSuppressed` 降级（flusher 自杀+snapshot 短路，防双 flusher 同 log= 文件竞争）。纯 load-time 单轨、全程 fail-open（本 JVM 禁 retransformable transformer+premain 抛异常=abort 两硬约束满足）。**验账**：SmokeQCL case5 合成双副本（LwLoader 子优先复制 L10n 包）五断言 PASS（游戏侧 hook=取消/系统侧隔离透传/COMPATIBLE+VERIFIED+FR+历史 marker 全落游戏侧流/logSuppressed 置位/文件面 BANNER+STAT 完整）+ 七组烟雾全绿 + 桌面 b1.7.3 活跑哨兵（md5 三点对榫 sj=`2fa7a450f8b2`/fd=`47294e5329bb`/ji=`614c692f0b5d`、STAT calls=6,085,243/hits=3,045,467、**零 `T6\|bound` 行**=同副本 no-op 实证、DISABLED=0）。已知边界：字形腿不做副本交接（QCL=Present dict-only 不受影响；未来壳若双副本且织 glyph 腿，GlyphEngine/FR_INFO 须同交棒——届时另立案）。**AVD 实机圈 ✅（2026-12-17 00:19 构建 `91a361c1` 首秀）**：VERIFIED+calls=2,105,831/hits=879,388、中文上屏（用户目测措辞为 LMC 译词）、probe 证游戏副本 `hook(Cancel)=取消`。遗留：LW URLs 混入来源追查仍挂账（**案卷㉞发现 A 销案**：LW 1.5 `Launch` 构造器字节码把系统 CL URLs——含 -javaagent jar——整体继承进 LaunchClassLoader，结构性必然，与宿主 cp 拼法无关） |
| T8 | **字形腿 FR_INFO 副本交棒**（案卷㉞发现 C=T6「届时另立案」到期）：bindLoader 交棒时镜像 `FrTransformer.FR_INFO` 到游戏侧（FrInfo 构造器纯 String 可反射重建），修 `glyph-bind-skip→DISABLED@glyph-width→全屏文字消失` | **待开工**（案卷㉞；Seashore 批 6 硬前置。附带发现：本卷发现 A 证桌面纯 LW「同副本 no-op」预期需复核=T9） |
| T7 | **措辞/字形统一（定稿）**：剥离归**启动器侧**——Seashore 加「中文引擎」三态（off/QCL/LMC agent，选 LMC=跳 applyIfNeeded+挂 javaagent）；LMC 保持 fail-open 共存不剥离；配套 distinct-miss 串（b1.7.3 局 161 + a1.2.0 局 24）进 LMC 词典扩充 | **改派·落点在 Seashore 仓**（LMC 侧只剩词典扩充子项） |

## 正面战果（Android 首验已通项）

- `/sdcard` FUSE 路径 agent 加载 ✓（§12 GL4ES-Fix 旧疑彻底翻案）
- premain → 三态探测（PRESENT@premain 字表探针 / PRESENT@lg 字节锚）→ COMPATIBLE 决策 → miss 文件全流（52KB 完整诊断流）→ 退出 STAT 汇总，链路全通
- 526 类全扫形状判定零误报（`ih` NBT 类 `(String)I` 撞 width 签名被正确拒）
- 本地复现台可用：`Instrumentation` 假代理直调 `FrTransformer.transform` 验织入（hook 注入 a/b/width 三处，`javap` 对榫）
