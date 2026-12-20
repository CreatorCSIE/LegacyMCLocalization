# 🎉 LegacyMCLocalization v0.3.0 发布！

> [!NOTE]
> 本版主题：**新增 5 个语种面（pt_PT / id_ID / hu_HU / fi_FI / bg_BG），词典面 21→26** + 两起实屏/取证缺键补典（Classic 存屏 `Premium only!`、Indev 载入题 `Preparing chunks`/`Preparing lights`）。新语言面 = 权威梯派生（1.5.2~26.4 各级 lang 值）+ 全量 curated 对齐（硬编码族、拆行连读族、复合钮、药水前后缀、skin 屏、Indev 阶段串），**零新增代码路径**——agent 的 `lang=` 本就按词典文件名取面。历史版本变更请看各 Release 页面（本文件只含本版增量）。

---

## ⚠️ 重要说明 / Important Notice

* **这是什么**：老版 Minecraft（**Classic / Indev / Infdev / Alpha / Beta**，官方 1.0 之前历史版本 + 1.0.0-rc）本地化 **javaagent**。启动时运行期注入，**零改游戏文件**——不重写文案、不替换 jar，只在绘制瞬间换字。未命中串按设计原样保留英文。

* **运行前提**：需要 **JDK / JRE 8**（Windows / Linux / macOS / Android-JRE8 壳均可，agent 为纯 Java 构件）。

* **版权与授权**：本 Release **不分发任何 Mojang 资产**。内嵌 **ASM 9.7**（BSD-3-Clause，遮蔽进 `com.legacymc.l10n.shaded.asm.*` 私有副本，与宿主自带 ASM 互不干扰）与 **Unifont 17.0.01** 字形（OFL/GFDL，许可证见 jar 内 `META-INF/licenses/UNIFONT.txt`）。

---

### 🛠️ 修复与更新内容 (Changelog)

* **[新语种]** **五面入列：欧洲葡萄牙语 pt_PT、印尼语 id_ID、匈牙利语 hu_HU、芬兰语 fi_FI、保加利亚语 bg_BG**（每面 entries 963~964）。译名权威=既有梯（1.1→1.2.5→1.5.2→1.7.10→1.9.4→1.11.2→26.x）各级该语 lang 值；硬编码族（弹窗/OOM/连读拆行/复合钮/成就/demo 屏/药水前后缀/skin 屏）按既有面制式逐语补齐。pt_PT 与 pt_BR 刻意拉开面差（ficheiro/ecrã/rato/tu 人称欧葡口径）；bg_BG 为**西里尔文字面**（ru/uk 已验页带，无新增码点页）；hu 的 Ő/Ű（Latin Extended-A）亦在既有页集内。

* **[补典]** **`Premium only!`（Classic 存屏未付费题头）26 面全量入典**：a1.2.2 之前的 Classic/beta 存档屏未付费遮罩题头，实 jar 对榫 c0.26~c0.30 系在场（`drawCenteredString` 绘制腿可达）。zh_CN=**仅限付费用户！**；文言=唯賈者得為！；外语面按各语 premium 词族自译。其下两行 `Purchase…` 族早在 v0.1.x 期入典（案卷⑯），本键即该批「misslog 不在场→候选面漏」盲区的回补。

* **[补典]** **Indev 载入题两键 `Preparing chunks` / `Preparing lights` 26 面全量入典**：实 jar 常量池全扫定案带界=**inf-20100413~inf-20100618**（12 件；0327~0330 无、0624 起换代消失），锚类=Indev 主类，与 `Generating level` 同族。无 lang 键=纯硬编码轨 Z2 自译：zh=准备区块中 / 准备光照中（注意官方串**无 `..` 尾**，保形）；各外语面照该面自身 `Saving chunks` 词形制式对齐（如 de 被动从句形、fi 部分格形、th 音译词族）。

* **[验证]** 词典行数对榫：zh_CN class=OK 956→**963**；26 面 entries 区间 **933~974**。旧 21 面 git diff 各 +3/−0（零整文件重写）；五新面=派生基座（641~675）+ curated 对齐（含 55 键 std 对榫补差表）+ 本批两补典，终账 963~964。烟雾全绿（QCL 组含双副本交棒 case6 + 文言组），注入 banner `entries=963`。

* **[说明]** 本版为**数据批**：agent 代码路径零改动，jar 仅词典资源扩充（26 典入包）；v0.2.7 的 T8 字形腿交棒与 v0.2.8 skin 屏补典全部沿用。

---

### 📦 构件下载与使用说明

1. 下载附件中的 **`l10n-agent.jar`**（单文件 fat jar，~1.3MB），放入启动器约定目录（如 `<root>\localization\`）即可。
2. 给游戏启动参数追加（要求 Java 8）：

   ```
   -javaagent:<目录>\l10n-agent.jar=lang=zh_CN,mode=zh,log=<misslog输出路径>
   ```

   `lang=` 支持 **26 面**（entries 933~974，class=OK 口径）：zh_CN / zh_TW / lzh / fr_FR / de_DE / es_ES / pt_BR / pt_PT / ru_RU / uk_UA / el_GR / ja_JP / ko_KR / th_TH / it_IT / pl_PL / nl_NL / tr_TR / vi_VN / cs_CZ / sv_SE / da_DK / hu_HU / fi_FI / id_ID / bg_BG。本版**无新增参数键**，`dict=`/`uni=`/`diag=`/`qclfix=`/`config=` 与上版一致。
3. 校验：对照附件 **`pin-table.md`** 的 sha256/size（CI 构建产出）；启动后 banner 出现 `glyph=on`、`entries=<对应面行数>` 与 `FR|<类名>|<profile>|glyph=tex:…` 即注入成功；LW 系壳（QCL/FCL）上另见 `T6|bound|loader=…` + `T8|mirror|loader=…` + `glyph-bind=<类名> uploader=…` 三行=双副本交棒全链生效、中文渲染就位。
4. 卸载：删除该启动参数即恢复原状（游戏文件全程未被修改）。

---

### 💡 小提示

* 本版主要受益面：**pt_PT / id_ID / hu_HU / fi_FI / bg_BG 五语玩家首次全量就位**；zh/TW/文言玩家多得 Classic 存屏付费题头与 Indev 载入阶段两串。
* **新五语验证口径（诚实声明）**：五面正确性证据=梯值对榫+键集断言+连读拆行机检，**实屏/活跑回放未做**（挂账至五面接入复跑批）；外语自译面沿用「母语者复核长期账」，五面同入该账。
* **已知局限（外部成因，沿上版）**：QCL 壳上 Alpha 及以下版本带词典腿无效——该带汉化由 QCL 的 **LegacyChinesePack** 以类覆盖方式把中文烘焙进重编译类，非本项目缺陷。
* 已知挂账（后续版处理）：五面实屏/活跑复跑、Indev 0413~0618 局 `Preparing` 两串实屏复测（本批为 jar 扫描+烟雾通路证据）、a1.2.2-1617 局活跑实屏复测、` chunk updates` 拼接碎片与 `Entities` 调试串裁决、SmokeL10 烟雾扩五面、QCL 字形通道合并、QCL 局 distinct-miss 串进词典扩充、十面+文言+五面 Z2 自译母语者复核（长期账）、in-world demo 计时串断行、附魔屏罗马数字绘制腿交互、classic 带 & 色串实屏低风险验、ru/ja 材质包页实屏。
