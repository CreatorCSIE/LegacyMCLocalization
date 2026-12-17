# 🎉 LegacyMCLocalization v0.2.7 发布！

> [!NOTE]
> 本版主题：**Android 宿主（LW 系）字形腿断链修复（T8）+ FCL 实机双带全通**。v0.2.6 打通了 QCL 上的词典腿，本版把**中文渲染（字形腿）**在 launchwrapper 系宿主（QCL / FCL）上修通并实机验收：**FCL 1.3.4.4 / AVD Beta 1.7.3 与 Alpha 1.2.0_02 两带中文全量上屏、字形无错位**。历史版本变更请看各 Release 页面（本文件只含本版增量）。

---

## ⚠️ 重要说明 / Important Notice

* **这是什么**：老版 Minecraft（**Classic / Indev / Infdev / Alpha / Beta**，官方 1.0 之前历史版本 + 1.0.0-rc）本地化 **javaagent**。启动时运行期注入，**零改游戏文件**——不重写文案、不替换 jar，只在绘制瞬间换字。未命中串按设计原样保留英文。

* **运行前提**：需要 **JDK / JRE 8**（Windows / Linux / macOS / Android-JRE8 壳均可，agent 为纯 Java 构件）。

* **版权与授权**：本 Release **不分发任何 Mojang 资产**。内嵌 **ASM 9.7**（BSD-3-Clause，遮蔽进 `com.legacymc.l10n.shaded.asm.*` 私有副本，与宿主自带 ASM 互不干扰）与 **Unifont 17.0.01** 字形（OFL/GFDL，许可证见 jar 内 `META-INF/licenses/UNIFONT.txt`）。

---

### 🛠️ 修复与更新内容 (Changelog)

* **[修复·高]** **字形腿双副本交棒（T8）**：新案卷实证 launchwrapper 1.5 的 `Launch` 构造器把系统 classloader 的 URL 列表**整体继承**给 `LaunchClassLoader`——任何 `-javaagent` jar 在 LW 系宿主上必然产生第二运行副本，与宿主是谁无关。v0.2.6 只把词典腿交棒到该副本，**字形腿状态（FR_INFO 注册表 / GlyphEngine 开关与资源句柄）仍留在启动侧副本**：被替换的渲染核读空注册表 → 永久停用 + 字形页从未上传 → **全屏文字消失**（FCL 干净宿主实测首发，b1.7.3 与 a1.2.0_02 两带同爆）。本版在交棒时把 FR_INFO 镜像到游戏侧副本（纯 String 形状记录反射重建）并交接 GlyphEngine 态；桌面单副本链行为逐位不变（no-op 哨兵）。

* **[验证]** **FCL 1.3.4.4 / AVD 实机两带复验 PASS**：`T8|mirror` + `T6|bound` + `glyph-bind=` 全链就位，CJK 字形页上传流在场（15~16 页），b1.7.3 局 `calls=327,312 / hits=163,656`、a1.2.0_02 局 `calls=157,738 / hits=83,020`，截图中文全量上屏、字形无错位；alpha 带复局织入输入字节 md5 与首跑逐字节对榫（确定性成立）。

* **[验证]** 七组合成烟雾全绿（SmokeQCL 新增 case6：整包复制形双副本 + 真实 b1.7.3 字形腿织入的镜像对榫断言）；桌面 b1.7.3 活跑哨兵零回归（字节 md5 三点对榫、`glyph-bind=sj` 照常、STAT 腿满负荷）。

* **[结论]** 桌面直跑链（不经 launchwrapper）单副本是结构正常，双副本交棒仅命中 LW 系宿主——「桌面为何静默」悬案同局销案。

---

### 📦 构件下载与使用说明

1. 下载附件中的 **`l10n-agent.jar`**（单文件 fat jar，~1.3MB），放入启动器约定目录（如 `<root>\localization\`）即可。
2. 给游戏启动参数追加（要求 Java 8）：

   ```
   -javaagent:<目录>\l10n-agent.jar=lang=zh_CN,mode=zh,log=<misslog输出路径>
   ```

   `lang=` 支持 **21 面**（entries 928~967，class=OK 口径）。本版**无新增参数键**，`dict=`/`uni=`/`diag=`/`qclfix=`/`config=` 与上版一致。
3. 校验：对照附件 **`pin-table.md`** 的 sha256/size（CI 构建产出）；启动后 banner 出现 `glyph=on`、`entries=<对应面行数>` 与 `FR|<类名>|<profile>|glyph=tex:…` 即注入成功；LW 系壳（QCL/FCL）上另见 `T6|bound|loader=…` + `T8|mirror|loader=…` + `glyph-bind=<类名> uploader=…` 三行=双副本交棒全链生效、中文渲染就位。
4. 卸载：删除该启动参数即恢复原状（游戏文件全程未被修改）。

---

### 💡 小提示

* 本版主要受益面：**FCL / QCL 等 Android 壳玩家**——Beta 与 Alpha 带的中文字形渲染（原版本地化壳常缺的半角/方块问题由内嵌 Unifont 页直补）在 LW 系宿主上首次全通。
* **已知局限（外部成因，沿上版）**：QCL 壳上 Alpha 及以下版本带词典腿无效——该带汉化由 QCL 的 **LegacyChinesePack** 以类覆盖方式把中文烘焙进重编译类，非本项目缺陷；字形腿修复对其无涉（本版改动不影响该面）。
* 已知挂账（后续版处理）：QCL 字形通道合并（LMC 译词超 QCL 字表覆盖面的错字形治理）、QCL 局 distinct-miss 串进词典扩充、十面+文言 Z2 自译面母语者复核（长期账）、in-world demo 计时串断行、附魔屏罗马数字绘制腿交互、classic 带 & 色串实屏低风险验、ru/ja 材质包页实屏。
