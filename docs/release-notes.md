# 🎉 LegacyMCLocalization v0.2.8 发布！

> [!NOTE]
> 本版主题：**Alpha 1.2.2-1617 独有 skin 屏四串补典（纯数据批，零行为变更）**。取证批实证 a1.2.2-1617 的选项屏有一版早期措辞的「skin 屏」（`Skins` / `Select Skin` / `Open skin folder` / `(Place skin zip files here)`，硬编码字节码，a1.2.2-1624 起官方改口 texture pack 形）——该屏即材质包界面的最初表述，**沿用各语言面内既有材质包词族值补齐，21 面 × 4 键 = 84 行，零新增翻译**。历史版本变更请看各 Release 页面（本文件只含本版增量）。

---

## ⚠️ 重要说明 / Important Notice

* **这是什么**：老版 Minecraft（**Classic / Indev / Infdev / Alpha / Beta**，官方 1.0 之前历史版本 + 1.0.0-rc）本地化 **javaagent**。启动时运行期注入，**零改游戏文件**——不重写文案、不替换 jar，只在绘制瞬间换字。未命中串按设计原样保留英文。

* **运行前提**：需要 **JDK / JRE 8**（Windows / Linux / macOS / Android-JRE8 壳均可，agent 为纯 Java 构件）。

* **版权与授权**：本 Release **不分发任何 Mojang 资产**。内嵌 **ASM 9.7**（BSD-3-Clause，遮蔽进 `com.legacymc.l10n.shaded.asm.*` 私有副本，与宿主自带 ASM 互不干扰）与 **Unifont 17.0.01** 字形（OFL/GFDL，许可证见 jar 内 `META-INF/licenses/UNIFONT.txt`）。

---

### 🛠️ 修复与更新内容 (Changelog)

* **[补典]** **a1.2.2-1617 skin 屏四串入典（21 面全量）**：该版本选项钮与子屏的四个硬编码串此前不在词典，实屏露英文。本版按「同屏同词族」口径补齐——每面直接取该面已有的 texture 形四键现值作值桥（`Skins`←`Mods and Texture Packs` 面内值、`Select Skin`←`Select Texture Pack` 面内值、`Open skin folder`←`Open texture pack folder` 面内值、`(Place skin zip files here)`←`(Place texture pack files here)` 面内值），**零新译名**；zh_CN 落值=材质包 / 选择材质包 / 打开材质包文件夹 / (在此放置材质包文件)。zh_TW、文言（lzh）及 18 个外语面同批入行。

* **[验证]** 词典行数对榫：zh_CN class=OK 956→960；21 面 git diff 各 +4 行、无整文件重写。烟雾全绿（QCL 组含双副本交棒 case6 + 文言组），注入 banner `entries=960`。

* **[说明]** 本版为**纯数据批**：agent 代码路径零改动，jar 仅词典资源更新；上版（v0.2.7）的 T8 字形腿交棒修复与 FCL/QCL 实机结论全部沿用。

---

### 📦 构件下载与使用说明

1. 下载附件中的 **`l10n-agent.jar`**（单文件 fat jar，~1.3MB），放入启动器约定目录（如 `<root>\localization\`）即可。
2. 给游戏启动参数追加（要求 Java 8）：

   ```
   -javaagent:<目录>\l10n-agent.jar=lang=zh_CN,mode=zh,log=<misslog输出路径>
   ```

   `lang=` 支持 **21 面**（entries 930~971，class=OK 口径）。本版**无新增参数键**，`dict=`/`uni=`/`diag=`/`qclfix=`/`config=` 与上版一致。
3. 校验：对照附件 **`pin-table.md`** 的 sha256/size（CI 构建产出）；启动后 banner 出现 `glyph=on`、`entries=<对应面行数>` 与 `FR|<类名>|<profile>|glyph=tex:…` 即注入成功；LW 系壳（QCL/FCL）上另见 `T6|bound|loader=…` + `T8|mirror|loader=…` + `glyph-bind=<类名> uploader=…` 三行=双副本交棒全链生效、中文渲染就位。
4. 卸载：删除该启动参数即恢复原状（游戏文件全程未被修改）。

---

### 💡 小提示

* 本版主要受益面：**Alpha 1.2.2-1617 单版玩家**——该版 skin 屏四串中文就位；其余版本行为与 v0.2.7 完全一致。
* **已知局限（外部成因，沿上版）**：QCL 壳上 Alpha 及以下版本带词典腿无效——该带汉化由 QCL 的 **LegacyChinesePack** 以类覆盖方式把中文烘焙进重编译类，非本项目缺陷。
* 已知挂账（后续版处理）：a1.2.2-1617 局活跑实屏复测（本批为 jar 扫描+烟雾通路证据）、QCL 字形通道合并（LMC 译词超 QCL 字表覆盖面的错字形治理）、QCL 局 distinct-miss 串进词典扩充、十面+文言 Z2 自译面母语者复核（长期账）、in-world demo 计时串断行、附魔屏罗马数字绘制腿交互、classic 带 & 色串实屏低风险验、ru/ja 材质包页实屏。
