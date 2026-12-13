# 🎉 LegacyMCLocalization v0.2.5 发布！

> [!NOTE]
> 本版一件事：**Indev F7 等轴截图链三面补齐（21 面全量）**——0223 实屏发现的缺面批：`Grabbing large screenshot`（zh 权威=**正在截取等轴截图**，方法面 `grabLargeScreenshot`/`mc_map` 全图等轴渲染实证）、`Rendering` 副行（=正在渲染）、`Saving as <路径>`（=正在保存为，走既有 TPL 锚腿 `Saving as %s`，路径捕获查典 miss 原样透传=路径天然不译）。**零代码改动**（纯词典 21 文件），TPL rules 26→27。历史版本变更请看各 Release 页面（本文件只含本版增量）。

---

## ⚠️ 重要说明 / Important Notice

* **这是什么**：老版 Minecraft（**Classic / Indev / Infdev / Alpha / Beta**，官方 1.0 之前历史版本 + 1.0.0-rc）本地化 **javaagent**。启动时运行期注入，**零改游戏文件**——不重写文案、不替换 jar，只在绘制瞬间换字。未命中串按设计原样保留英文。

* **运行前提**：需要 **JDK / JRE 8**（Windows / Linux / macOS 均可，agent 为纯 Java 构件）。

* **版权与授权**：本 Release **不分发任何 Mojang 资产**。内嵌 **ASM 9.7**（BSD-3-Clause，随包分发合规）与 **Unifont 17.0.01** 字形（OFL/GFDL，许可证见 jar 内 `META-INF/licenses/UNIFONT.txt`）。

---

### 🛠️ 修复与更新内容 (Changelog)

* **[新增]** **F7 链两精确串×21 面**：`Grabbing large screenshot`/`Rendering`（硬编码轨 Z2，1368→1404；七语/泰走 backfill 附表、十面走 lang10_tables 附表、zh 族直填、lzh=方捕等軸畫/方渲、TW=等軸擷圖词形）。

* **[新增]** **`Saving as %s` TPL 前缀腿×21 面**：动态路径串走既有模板锚机制（零新代码），前缀逐面翻译（ja/ko/tr/uk 语序前置形），路径部分查典 miss 原样透传。全树取证：`Saving as` 仅 0.31-dev/Indev 带 F7 链在场（19 处），b1.7.3 零命中=无冲突面。

* **[验证]** in-20100223 zh_CN 活跑两局实屏矩阵：`HIT|Grabbing large screenshot`/`HIT|Rendering`/`TPL|Saving as <路径>` 三腿日志双证，零 ERR；zh_CN entries 953→**956**。

---

### 📦 构件下载与使用说明

1. 下载附件中的 **`l10n-agent.jar`**（单文件 fat jar，~1.3MB），放入启动器约定目录（如 `<root>\localization\`）即可。
2. 给游戏启动参数追加（要求 Java 8）：

   ```
   -javaagent:<目录>\l10n-agent.jar=lang=zh_CN,mode=zh,log=<misslog输出路径>
   ```

   `lang=` 支持 **21 面**：`zh_CN|zh_TW|lzh|fr_FR|de_DE|es_ES|pt_BR|ru_RU|ja_JP|ko_KR|th_TH|it_IT|pl_PL|nl_NL|tr_TR|vi_VN|cs_CZ|sv_SE|da_DK|uk_UA|el_GR`（entries 928~967，class=OK 口径）。其余参数键（`dict=`/`uni=`/`diag=`/`config=`）与上版一致。
3. 校验：对照附件 **`pin-table.md`** 的 sha256/size（CI 构建产出）；启动后 banner 出现 `glyph=on`、`uni=native-ascii|force`（拉丁面默认 force，非拉丁默认 native-ascii）、`entries=<对应面行数>` 与 `FR|<类名>|<profile>` 即注入成功。
4. 卸载：删除该启动参数即恢复原状（游戏文件全程未被修改）。

---

### 💡 小提示

* 本版主要受益面：**Indev/0.31-dev 带玩家**（F7 等轴全图截图链全屏中文）。
* 已知挂账（后续版处理）：十面+文言 Z2 自译面母语者复核（长期账）、in-world demo 计时串断行、附魔屏罗马数字绘制腿交互、classic 带 & 色串实屏低风险验、14 唱片面、ru/ja 材质包页实屏。
