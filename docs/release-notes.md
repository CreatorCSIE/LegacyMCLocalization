# 🎉 LegacyMCLocalization v0.1.1 发布！

> [!NOTE]
> 本版修复 v0.1.0 游戏日志泄漏调试行问题（见 Changelog 首条）；构件与 v0.1.0 **功能等价**（除日志面），直接覆盖替换即可，无数据迁移。

---

## ⚠️ 重要说明 / Important Notice

* **这是什么**：老版 Minecraft（**Classic / Indev / Infdev / Alpha / Beta**，官方 1.0 之前历史版本 + 1.0.0-rc）中文本地化 **javaagent**。启动时运行期注入，**零改游戏文件**——不重写文案、不替换 jar，只在绘制瞬间换字。未命中串按设计原样保留英文。

* **运行前提**：需要 **JDK / JRE 8**（Windows / Linux / macOS 均可，agent 为纯 Java 构件）。Java 9+ 无 Java Web Start 时代的远古版本启动链不在支持面。

* **版权与授权**：本 Release **不分发任何 Mojang 资产**（jar / lang / 字体均不含）。字形供给为内嵌 **Unifont 17.0.01**（OFL/GFDL 授权，许可证全文见本 Release 附件 `LICENSE.txt` 与 jar 内 `META-INF/licenses/UNIFONT.txt`）。

---

### 🛠️ 修复与更新内容 (Changelog)

* **[修复]** **v0.1.0 游戏日志泄漏调试行**（用户实见，本条=v0.1.1 唯一功能差异）：字形层取证期诊断遥测（页上传账 `glyph-page=`、GL 绑定四段探针 `glyph-quad-diag`、解码面探针 `glyph-page-decode`、异常限次账）此前默认打印；现全部收进 **`diag=on`** 参数键——**默认静默**，排查注入/字形问题时显式开启。启动校验行（`glyph=on`、`FR|<类名>|<profile>` 等）与错误面不受门，保持可见。

* **[新增]** 运行期注入引擎：ASM **形状分析**自动识别各版本 FontRenderer（不依赖逐版硬编码混淆名表），按代际分三个渲染 Profile——`beta-§`（Beta/RC）、`amp-infdev`（Infdev~b1.5 / Alpha 早期）、`dev31-quad`（Classic / 0.31-dev）——**Classic→Beta 全带接线+活跑+实屏收口**。

* **[新增]** 双语词典面：`zh_CN` 与 `zh_TW` 各 **890 行**，译名以官方现代 `zh_cn/zh_tw.json`（26.4）为主源、五级回退梯派生 + 逐批取证裁决；含占位模板（TPL）与段译（SEG）腿，药水名等拼接串同步翻译。

* **[新增]** 字形层：jar 内嵌 Unifont 17.0.01 页集（89 页，词典码点面全量对账）**全替换**官方 1.1 页集；ASCII 段走游戏原生字体；缺字静默跳过不崩渲染。

* **[新增]** 未命中遥测：`log=` 参数输出 miss 账（供词典迭代），`mode=zh` 启用翻译腿，`glyph=off`/`seg=off`/`tpl=off` 支持分腿关闭。

* **[新增]** 发布工程：CI 钉版 SHA1 断言下载 + 烟雾五组（三 Profile + beta 回归 + TW）全绿才出包；Release 附 `pin-table.md`（构件 sha256+size 钉版表）。

---

### 💡 小提示

* 本项目立项受 **Quanta Craft Launcher（QCL）** 中文补丁启发（独立实现，不依赖 QCL）；与 **LegacyFix** 共存已多局实测通过（织入/渲染/退出码零异常）。
* 想核对翻译是否生效/收集缺面：带 `log=` 跑一局，misslog 即缺面账。
* 词典未覆盖面（splash 彩蛋、版本水印、F3 调试面等）**按设计保留英文**；非 BMP 字符（emoji 等）不支持（游戏 UTF-16 管线限制）。

---

### 📦 构件下载与使用说明

1. 下载附件中的 **`l10n-agent.jar`** 与 **`asm-9.7.jar`**，**并排放入同一目录**（启动器约定 `<root>\localization\`）——agent 的 manifest `Boot-Class-Path: asm-9.7.jar` 按同目录解析；⚠️ **勿把 asm 放进启动器库池**，也不要只下载单个 jar。
2. 给游戏启动参数追加（要求 Java 8）：

   ```
   -javaagent:<目录>\l10n-agent.jar=lang=zh_CN,mode=zh,log=<misslog输出路径>
   ```

   繁体用 `lang=zh_TW`；自有词典文件走 `dict=<tsv路径>`（优先于 `lang`）；`diag=on` 开启字形层诊断遥测（默认关）；亦可 `config=<文件>` 键值配置（命令行参数优先）。
3. 校验：对照附件 **`pin-table.md`** 的 sha256/size（CI 构建产出）；启动后 banner 出现 `glyph=on` 与 `FR|<类名>|<profile>` 即注入成功。
4. 卸载：删除该启动参数即恢复原状（游戏文件全程未被修改）。
