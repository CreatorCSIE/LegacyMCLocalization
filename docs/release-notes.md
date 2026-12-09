# 发版说明

**这是什么**：老版 Minecraft（**Classic / Indev / Infdev / Alpha / Beta**，官方 1.0 之前历史版本 + 1.0.0-rc）中文本地化 agent。`-javaagent` 注入，**零改游戏文件**——翻译词典 + 字形引擎在 JVM 启动时织入 FontRenderer，未命中串原样透传。

**首发语言面**：简体中文（`lang=zh_CN`）与繁体中文（`lang=zh_TW`），词典各 890 行（官方现代译名主源派生 + 取证裁决批补行）。

## 安装（双构件契约）

下载 `l10n-agent.jar` 与 `asm-9.7.jar`，**并排放入同一目录**（启动器约定 `<root>/localization/`）——agent jar 的 manifest `Boot-Class-Path: asm-9.7.jar` 按同目录解析，**勿把 asm 放进启动器库池**。

JVM 参数（要求 **JDK 8**）：

```
-javaagent:<目录>/l10n-agent.jar=lang=zh_CN,mode=zh,log=<misslog输出路径>
```

参数键：`lang=<zh_CN|zh_TW>`（jar 内置词典）或 `dict=<tsv路径>`（显式词典，优先于 lang）；`log=` 记录未命中串（供词典迭代）；`mode=zh` 启用翻译腿；可选 `glyph=off` / `seg=off` / `tpl=off` 分腿关闭，`config=<文件>` 走键值配置文件（命令行优先）。

## 字形面

≥0x80 字形由 jar 内嵌 **Unifont 17.0.01** 页集供给（89 页，词典码点面全量对账），取代官方 1.1 页集；ASCII 段走游戏原生字体。Unifont 以 OFL/GFDL 分发——许可证全文随 jar（`META-INF/licenses/UNIFONT.txt`）与本 Release 附件（`LICENSE.txt`）提供。

## 兼容性

- **LegacyFix**：共存实测通过（多局活跑织入/渲染全绿）。
- 本项目立项受 Quanta Craft Launcher（QCL）中文补丁启发；本 agent 独立实现，不依赖 QCL。
- 未打补丁的原版 jar 直接可跑，无需预置资源包。

## 已知限制

- 词典未覆盖的串（splash 彩蛋、版本水印、F3 调试面等）按设计**保留英文**。
- 非 BMP 字符（emoji 等）不支持（游戏 UTF-16 管线限制）。
- 仅面向 Classic/Indev/Infdev/Alpha/Beta 五带（含 1.0.0-rc）；1.1 及以后官方已自带中文体系，不在注入面。

## 构件校验

`pin-table.md` 附本 Release：两构件 sha256+size 钉版表（CI 构建产出）。
