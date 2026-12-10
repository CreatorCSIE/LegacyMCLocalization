# 🎉 LegacyMCLocalization v0.2.0 发布！

> [!NOTE]
> 本版为**多语大版**：Phase 2 首批七语（法/德/西/葡/俄/日/韩）入库 + 硬编码字节码轨多语补齐。升级=同目录**覆盖替换两个 jar** 即可，无数据迁移；zh 面行为不变（仅 +1 成就钮题行）。历史版本变更请看各 Release 页面（本文件只含本版增量）。

---

## ⚠️ 重要说明 / Important Notice

* **这是什么**：老版 Minecraft（**Classic / Indev / Infdev / Alpha / Beta**，官方 1.0 之前历史版本 + 1.0.0-rc）本地化 **javaagent**。启动时运行期注入，**零改游戏文件**——不重写文案、不替换 jar，只在绘制瞬间换字。未命中串按设计原样保留英文。

* **运行前提**：需要 **JDK / JRE 8**（Windows / Linux / macOS 均可，agent 为纯 Java 构件）。

* **版权与授权**：本 Release **不分发任何 Mojang 资产**。字形供给为内嵌 **Unifont 17.0.01**（OFL/GFDL 授权，许可证见本 Release 附件 `LICENSE.txt` 与 jar 内 `META-INF/licenses/UNIFONT.txt`）。

---

### 🛠️ 修复与更新内容 (Changelog)

* **[新增]** **七种语言**：`lang=fr_FR|de_DE|es_ES|pt_BR|ru_RU|ja_JP|ko_KR` 直接可选。派生=1.1 键桥 + 官方译名权威回退梯（26.4→1.11.2→1.9.4→1.7.10→1.5.2→1.2.5），全梯对账见仓库 `docs/research/phase1/lang5-batch.md`。词典规模（entries）：fr 757 / de 759 / es 769 / pt 770 / ru 785 / ja 782 / ko 783。官方未译面（如 fr `Options...`、ja `Advanced OpenGL`）按官方口径保留英文=正确行为。

* **[新增]** **硬编码字节码轨多语化**：老版大量 UI 串不走 lang 文件（字节码/jar 自 lang 硬编码）——物品栏合成标签、退世界保存腿、暂停屏、OOM/存档冲突/未授权弹窗族、Indev 生成阶段串、Classic 菜单族等 zh 轨 115 行，本版为七语全量补齐：**值桥腿**（官方梯同键值）+**自译腿**（弹窗族按官方消息逐段连读重拆对齐 beta 预分行）。成就钮题时代形 `Gasp!`（b1.7.3 面，1.1 后已改名）8 面回填（含 zh，zh 面 890→891）。

* **[新增]** **字形供给 133 页 / 33997 字形**：谚文整段（ac–d7 共 42 页）、西里尔（04 页）、假名（30 页）全量入包；agent jar 775KB。

* **[新增]** **定宽按钮溢出裁决（btn-fit）**：法/西语"打开材质包文件夹"按钮官方长文超框——fr 取 1.2.5 级官方短式、es 取 26.4 官方值桥，实屏复验收框。

* **[修复]** 活测链：misslog 按语言分文件（`misslog-<版本>-<语码>.txt`）；七语×b1.7.3 实屏全量圈形收口（全部干净退出）。

---

### 💡 小提示

* 中文用户**无需任何改动**——zh 面默认行为零变化（`uni=force` 仍默认关）。
* 非 zh 语言 **Unicode 强制字形自动开启**（v0.1.2 机制），全字符统一 Unifont 风格；`uni=off` 可显式关闭。
* 本项目立项受 **Quanta Craft Launcher（QCL）** 中文补丁启发（独立实现，不依赖 QCL）；与 **LegacyFix** 共存已多局实测通过。
* 已知挂账（下版处理）：多语成就 toast 打字机逐帧碎片面、同词歧义组（AMBIGUOUS 19 组）逐键裁决、词典未覆盖面（splash 彩蛋、版本水印、F3 调试面等）按设计保留英文；非 BMP 字符（emoji 等）不支持。

---

### 📦 构件下载与使用说明

1. 下载附件中的 **`l10n-agent.jar`** 与 **`asm-9.7.jar`**，**并排放入同一目录**（启动器约定 `<root>\localization\`）——agent 的 manifest `Boot-Class-Path: asm-9.7.jar` 按同目录解析；⚠️ **勿把 asm 放进启动器库池**，也不要只下载单个 jar。
2. 给游戏启动参数追加（要求 Java 8）：

   ```
   -javaagent:<目录>\l10n-agent.jar=lang=ko_KR,mode=zh,log=<misslog输出路径>
   ```

   `lang=` 现支持 `zh_CN|zh_TW|fr_FR|de_DE|es_ES|pt_BR|ru_RU|ja_JP|ko_KR` 九面；自有词典文件走 `dict=<tsv路径>`（优先于 `lang`）；`uni=force|off` 覆盖 Unicode 强制腿默认判；`diag=on` 开启字形层诊断遥测（默认关）；亦可 `config=<文件>` 键值配置（命令行参数优先）。
3. 校验：对照附件 **`pin-table.md`** 的 sha256/size（CI 构建产出）；启动后 banner 出现 `glyph=on`、`uni=force|native-ascii`、`entries=<对应面行数>` 与 `FR|<类名>|<profile>` 即注入成功。
4. 卸载：删除该启动参数即恢复原状（游戏文件全程未被修改）。
