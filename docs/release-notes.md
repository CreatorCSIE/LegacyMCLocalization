# 🎉 LegacyMCLocalization v0.2.6 发布！

> [!NOTE]
> 本版主题：**宿主共存加固 + Android（QCL）首验通过**。四件工程腿：ASM 遮蔽（T1，对宿主自带 ASM 零劫持）、QCL 双 classloader 绑定修复（T6，词典/日志绑到游戏实际解析的副本）、alpha 带签名漂移补桩（T2，opt-in）、运行时诊断探针（T5）。**QCL 1.7.0 / Android 实机 Beta 带词典腿满负荷存活**（calls=2,105,831 / hits=879,388，中文上屏）。历史版本变更请看各 Release 页面（本文件只含本版增量）。

---

## ⚠️ 重要说明 / Important Notice

* **这是什么**：老版 Minecraft（**Classic / Indev / Infdev / Alpha / Beta**，官方 1.0 之前历史版本 + 1.0.0-rc）本地化 **javaagent**。启动时运行期注入，**零改游戏文件**——不重写文案、不替换 jar，只在绘制瞬间换字。未命中串按设计原样保留英文。

* **运行前提**：需要 **JDK / JRE 8**（Windows / Linux / macOS / Android-JRE8 壳均可，agent 为纯 Java 构件）。

* **版权与授权**：本 Release **不分发任何 Mojang 资产**。内嵌 **ASM 9.7**（BSD-3-Clause，本版起遮蔽进 `com.legacymc.l10n.shaded.asm.*` 私有副本，与宿主自带 ASM 互不干扰）与 **Unifont 17.0.01** 字形（OFL/GFDL，许可证见 jar 内 `META-INF/licenses/UNIFONT.txt`）。

---

### 🛠️ 修复与更新内容 (Changelog)

* **[修复·高]** **ASM 遮蔽（T1）**：旧版把 ASM 解进 bootstrap classloader，会劫持全 JVM `org.objectweb.asm.*`——在自带第二份 ASM 的宿主（如 QCL×launchwrapper 的 asm-4.1 transformer 链）上直接崩游戏（`TypeNotPresentException`）。本版 ASM 整库重映射进具名私有包，bootstrap 注入腿整条退役；对任何宿主 ASM 副本零接触。

* **[修复·高]** **双 classloader 绑定（T6）**：子优先委派的游戏 classloader（QCL LaunchClassLoader）会把本件复制成第二份运行副本，旧版词典/计数全留在启动参数侧副本上 → 钩子百万次空转、屏幕零翻译。本版首次命中 FontRenderer 时按定义 loader 交棒：词典/miss 日志/遥测计数/探针全部绑定钩子实际调用的副本。桌面单副本链行为逐位不变。

* **[新增]** **alpha 带存活补桩（T2，opt-in `qclfix=on`）**：针对「补丁按新版 launchwrapper 编译、运行时喂 1.5」的签名漂移（`loadIconsOnFrames()V` NoSuchMethodError），load-time 双条件锚补桩救首发进程。锚形=通用漂移检测器（纯 1.5/纯 1.12 环境均 no-op），非壳特供。

* **[新增]** **运行时诊断探针（T5，`diag=on`）**：draw 候选类进出口字节 md5、`(String,III)V` 方法面持有者+loader 归属、`fontRenderer` 运行时实际类反查——「织入成但零调用」类悬案一局定谳。

* **[验证]** 七组合成烟雾（beta/amp/dev31/TW/LZH/L10/QCL，含合成双副本场景五断言）全绿；桌面 b1.7.3 活跑哨兵回归（字节 md5 三点对榫、STAT calls=6,085,243 零退化）；**QCL 1.7.0 / AVD 实机**：b1.7.3 局 `VERIFIED` + 中文上屏（Android 首验）。

---

### 📦 构件下载与使用说明

1. 下载附件中的 **`l10n-agent.jar`**（单文件 fat jar，~1.3MB），放入启动器约定目录（如 `<root>\localization\`）即可。
2. 给游戏启动参数追加（要求 Java 8）：

   ```
   -javaagent:<目录>\l10n-agent.jar=lang=zh_CN,mode=zh,log=<misslog输出路径>
   ```

   `lang=` 支持 **21 面**：`zh_CN|zh_TW|lzh|fr_FR|de_DE|es_ES|pt_BR|ru_RU|ja_JP|ko_KR|th_TH|it_IT|pl_PL|nl_NL|tr_TR|vi_VN|cs_CZ|sv_SE|da_DK|uk_UA|el_GR`（entries 928~967，class=OK 口径）。新增参数键 `qclfix=on`（QCL alpha 带补桩，默认关）；其余键（`dict=`/`uni=`/`diag=`/`config=`）与上版一致。
3. 校验：对照附件 **`pin-table.md`** 的 sha256/size（CI 构建产出）；启动后 banner 出现 `glyph=on`、`uni=native-ascii|force`（拉丁面默认 force，非拉丁默认 native-ascii）、`entries=<对应面行数>` 与 `FR|<类名>|<profile>` 即注入成功；QCL 类壳上另见 `T6|bound|loader=…` 行=双副本交棒生效。
4. 卸载：删除该启动参数即恢复原状（游戏文件全程未被修改）。

---

### 💡 小提示

* 本版主要受益面：**QCL/Android 玩家**（Beta 带词典腿实机打通）与**一切自带第二份 ASM 的启动器壳**（T1 免疫）。
* **已知局限（外部成因）**：QCL 壳上 **Alpha 及以下版本带无效（仅 Beta 带生效）**——该带汉化由 QCL 的 **LegacyChinesePack** 以类覆盖方式把中文烘焙进重编译类（非 lang 文件、运行时不可关），本件词典对已中文化的输入天然零命中。**非本项目缺陷**；根治路在启动器侧「中文引擎」开关（已立项姊妹仓 Seashore）。
* 已知挂账（后续版处理）：QCL 字形通道合并（LMC 译词超 QCL 字表覆盖面的错字形治理）、QCL 局 distinct-miss 串进词典扩充、十面+文言 Z2 自译面母语者复核（长期账）、in-world demo 计时串断行、附魔屏罗马数字绘制腿交互、classic 带 & 色串实屏低风险验、ru/ja 材质包页实屏。
