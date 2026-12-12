# 🎉 LegacyMCLocalization v0.2.4 发布！

> [!NOTE]
> 本版为热修：**quad 带 `&` 色码公式复刻原版**（用户 0.31-20091231 实屏报案：游戏结束屏 `分数: 0` 的 0 呈黑色）。0.31-dev/classic 带（dev31-quad/classic-quad profile）字形核的色码系自算移植错——`(idx&4)<<6` 在 bit2=1 时溢出 G 字节串染 R（`&e` 黄被算成 RGB(65,0,64) 暗紫）。已按原版 0.31 `FontRenderer.renderString` 位映射复刻（bit3=亮度基 64、bit2/bit1/bit0=R/G/B×191、阴影 `(c&0xFCFCFC)>>2`、越界 clamp 15），公式抽纯函数 `GlyphEngine.quadColor` 并新增烟雾 **QUAD-COLOR 6 断言**回归哨兵。
>
> **受损带审计**：beta-§（b1.0~1.x）与 infdev-&（Infdev/Alpha/Indev 0206+）两带色码走**原版烘焙显示列表**（`base+256+idx(+16)`，`glGenLists(288)` 布局实 jar 对榫），零自算公式=机制免疫（rc1 `Score: §e0` SEG 活证+b1.7.3 十局实屏旁证）；本修仅 dev31-quad/classic-quad 两带受益，词典/其他腿零改动。烟雾六组全绿；0.31-20091231-2255 复跑局实屏复验通过。历史版本变更请看各 Release 页面（本文件只含本版增量）。

---

## ⚠️ 重要说明 / Important Notice

* **这是什么**：老版 Minecraft（**Classic / Indev / Infdev / Alpha / Beta**，官方 1.0 之前历史版本 + 1.0.0-rc）本地化 **javaagent**。启动时运行期注入，**零改游戏文件**——不重写文案、不替换 jar，只在绘制瞬间换字。未命中串按设计原样保留英文。

* **运行前提**：需要 **JDK / JRE 8**（Windows / Linux / macOS 均可，agent 为纯 Java 构件）。

* **版权与授权**：本 Release **不分发任何 Mojang 资产**。内嵌 **ASM 9.7**（BSD-3-Clause，随包分发合规）与 **Unifont 17.0.01** 字形（OFL/GFDL，许可证见 jar 内 `META-INF/licenses/UNIFONT.txt`）。

---

### 🛠️ 修复与更新内容 (Changelog)

* **[修复]** **quad 带老式色表**：`&0`~`&f` 十六色位映射复刻原版（旧公式 bit2/bit0 混染致 `&e`/`&c` 等暗色系全错）；beta/infdev 带经审计不受影响。

* **[新增]** **烟雾 QUAD-COLOR 6 断言**：色表公式抽纯函数入组断言（`&e`=0xFFFF40、`&c`=0xFF4040、`&f`/`&0`/阴影遍/越界 clamp），防回归哨兵。

---

### 📦 构件下载与使用说明

1. 下载附件中的 **`l10n-agent.jar`**（单文件 fat jar，~1.3MB），放入启动器约定目录（如 `<root>\localization\`）即可。
2. 给游戏启动参数追加（要求 Java 8）：

   ```
   -javaagent:<目录>\l10n-agent.jar=lang=zh_CN,mode=zh,log=<misslog输出路径>
   ```

   `lang=` 支持 **21 面**：`zh_CN|zh_TW|lzh|fr_FR|de_DE|es_ES|pt_BR|ru_RU|ja_JP|ko_KR|th_TH|it_IT|pl_PL|nl_NL|tr_TR|vi_VN|cs_CZ|sv_SE|da_DK|uk_UA|el_GR`（entries 925~964，class=OK 口径）。其余参数键（`dict=`/`uni=`/`diag=`/`config=`）与上版一致。
3. 校验：对照附件 **`pin-table.md`** 的 sha256/size（CI 构建产出）；启动后 banner 出现 `glyph=on`、`uni=native-ascii|force`（拉丁面默认 force，非拉丁默认 native-ascii）、`entries=<对应面行数>` 与 `FR|<类名>|<profile>` 即注入成功。
4. 卸载：删除该启动参数即恢复原状（游戏文件全程未被修改）。

---

### 💡 小提示

* 已知挂账（下版处理）：十面+文言 Z2 自译面母语者复核（长期账）、in-world demo 计时串断行、附魔屏罗马数字绘制腿交互、classic 带 & 色串实屏低风险验、14 唱片面、ru/ja 材质包页实屏。
