# 🎉 LegacyMCLocalization v0.1.2 发布！

> [!NOTE]
> 本版为功能增量版（Unicode 强制腿，见 Changelog）；升级=同目录**覆盖替换两个 jar** 即可，无数据迁移。历史版本变更请看各 Release 页面（本文件只含本版增量）。

---

## ⚠️ 重要说明 / Important Notice

* **这是什么**：老版 Minecraft（**Classic / Indev / Infdev / Alpha / Beta**，官方 1.0 之前历史版本 + 1.0.0-rc）中文本地化 **javaagent**。启动时运行期注入，**零改游戏文件**——不重写文案、不替换 jar，只在绘制瞬间换字。未命中串按设计原样保留英文。

* **运行前提**：需要 **JDK / JRE 8**（Windows / Linux / macOS 均可，agent 为纯 Java 构件）。

* **版权与授权**：本 Release **不分发任何 Mojang 资产**。字形供给为内嵌 **Unifont 17.0.01**（OFL/GFDL 授权，许可证见本 Release 附件 `LICENSE.txt` 与 jar 内 `META-INF/licenses/UNIFONT.txt`）。

---

### 🛠️ 修复与更新内容 (Changelog)

* **[新增]** **Unicode 强制腿**（对位原版 1.5~1.12 `forceUnicodeFont` 遗制）：开启后**全部字符**（含 ASCII）统一走内嵌 Unifont 字形，消除原生点阵与变音符字形并排的风格混面，规避各版本 default.png/CP437 表逐带差异——**面向法/德/俄等多语扩展的稳态供给**。默认策略：`lang=` 非 zh 语言**自动开启**；`zh_CN`/`zh_TW` 默认关闭（保留原生 ASCII 观感），可 `uni=force` 显式开启、任意语言 `uni=off` 显式关闭。空格/控制符恒走原生腿（Unifont 空格无位图=零宽粘连规避）。

* **[修复]** Unifont 供给面 ASCII 带缺失：字形页集/宽表此前按"ASCII 恒走原生腿"旧设计整体剔除 `cp<0x80`，导致强制态下英文静默不显；本版将可打印 ASCII（0x21-0x7E）入宽表入页（89 页 22733 字形，ink-check 全过）。

---

### 💡 小提示

* 中文用户**无需任何改动**——本版对 zh 面默认行为为零变化（自动判仅对非 zh 语言生效）。
* 本项目立项受 **Quanta Craft Launcher（QCL）** 中文补丁启发（独立实现，不依赖 QCL）；与 **LegacyFix** 共存已多局实测通过。
* 词典未覆盖面（splash 彩蛋、版本水印、F3 调试面等）按设计保留英文；非 BMP 字符（emoji 等）不支持（游戏 UTF-16 管线限制）。

---

### 📦 构件下载与使用说明

1. 下载附件中的 **`l10n-agent.jar`** 与 **`asm-9.7.jar`**，**并排放入同一目录**（启动器约定 `<root>\localization\`）——agent 的 manifest `Boot-Class-Path: asm-9.7.jar` 按同目录解析；⚠️ **勿把 asm 放进启动器库池**，也不要只下载单个 jar。
2. 给游戏启动参数追加（要求 Java 8）：

   ```
   -javaagent:<目录>\l10n-agent.jar=lang=zh_CN,mode=zh,log=<misslog输出路径>
   ```

   繁体用 `lang=zh_TW`；自有词典文件走 `dict=<tsv路径>`（优先于 `lang`）；`uni=force|off` 覆盖 Unicode 强制腿默认判；`diag=on` 开启字形层诊断遥测（默认关）；亦可 `config=<文件>` 键值配置（命令行参数优先）。
3. 校验：对照附件 **`pin-table.md`** 的 sha256/size（CI 构建产出）；启动后 banner 出现 `glyph=on`、`uni=force|native-ascii` 与 `FR|<类名>|<profile>` 即注入成功。
4. 卸载：删除该启动参数即恢复原状（游戏文件全程未被修改）。
