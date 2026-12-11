# 🎉 LegacyMCLocalization v0.2.1 发布！

> [!NOTE]
> 本版四件事：**分发简化（fat jar 单构件）** + **七语裁决批收口（同词歧义/占位符修正全清零）** + **PC Gamer 试玩版硬编码面批（案卷㉙，九语 +56 行）与泰语面入包** + **八语面缺键回补批（案卷㉚，每面 +95~101 行）**。zh 面新增 demo 覆盖，其余行为不变。历史版本变更请看各 Release 页面（本文件只含本版增量）。

---

## ⚠️ 重要说明 / Important Notice

* **这是什么**：老版 Minecraft（**Classic / Indev / Infdev / Alpha / Beta**，官方 1.0 之前历史版本 + 1.0.0-rc）本地化 **javaagent**。启动时运行期注入，**零改游戏文件**——不重写文案、不替换 jar，只在绘制瞬间换字。未命中串按设计原样保留英文。

* **运行前提**：需要 **JDK / JRE 8**（Windows / Linux / macOS 均可，agent 为纯 Java 构件）。

* **版权与授权**：本 Release **不分发任何 Mojang 资产**。内嵌 **ASM 9.7**（BSD-3-Clause，随包分发合规）与 **Unifont 17.0.01** 字形（OFL/GFDL，许可证见 jar 内 `META-INF/licenses/UNIFONT.txt`）。

---

### 🛠️ 修复与更新内容 (Changelog)

* **[变更]** **fat jar 单构件分发**：`asm-9.7.jar` 不再需要单独下载——ASM 以嵌套资源（`/lib/asm-9.7.jar`）并入 `l10n-agent.jar`，premain 运行时注入 bootstrap 类搜索路径（与 LegacyFix 共存优先级和旧双构件方案一致）。**旧版"两 jar 并排"契约作废**：升级时删掉旁边的 `asm-9.7.jar` 亦可，保留亦无害。

* **[新增]** **七语同词歧义（AMBIGUOUS）裁决清零**：22 组（法5/德5/西4/葡3/俄3/日4/韩4，涉及 55 键）全部按中文面案卷⑧/⑫先例做**键级镜像裁决**——如 `Fancy` 取图像品质键、`Normal` 取难度键、`Wool` 取通用羊毛键、西语 `empty` 取 `Vacío` 大写形。各组入行带 `curated:z1-ambig-pick` 审计标记。

* **[新增]** **七语占位符失配（PLACEHOLDER-MISMATCH）修正清零**：3 键族×7 语——删世界警告取官方值剥占位短语的碎片尾行（zh 先例同制）、游戏模式提示取去目标短式（"Votre mode de jeu a été changé" 型）、演示第 6 天提示把官方 `%s` 键位占位符回填为 `F2` 字面。带 `curated:z1-ph-fix` 标记。

* **[新增]** **成就 toast 打字机面多语定案**：中文面案卷⑫/⑭ 的 DNT 裁决（逐帧 substring 天然不可覆、终帧已译=视觉正确）七语同制继承；TPL 模板引擎语无关，七语 desc 行自动建规则生效。

* **[修复]** 硬编码轨补齐器自污染门：era 回填行（`Gasp!`）曾被复读为派生输入产生错误值桥行，已加输入排除标记行（`hardcoded_backfill.py`），七语 `Gasp!` 面回归唯一 era 自译形。

* **[新增]** **PC Gamer 试玩版（b1.3-pcgamer_demo）硬编码面批**：该件全硬编码零 lang 键，本批按活跑 misslog 全钓 6062 条裁决入表——**53 基串 Z2 自译**（日 toast/购面弹窗/帮助连读族，逐语按行宽重拆连读成句）+ **2 截形行**（宝箱弹窗绘制路按盒宽裁尾再过钩的实见形）+ **1 SEG 行**（`Time remaining:` 冒号段译规则），九语面各 +56 行；DNT 9 枚（URL×2/数字碎片×4/标题水印/左上角版本串/标题闪烁标语——后两枚为用户裁定，走 DNT-brand 与 splash 族既有政策）。

* **[新增]** **泰语 `th_TH` 面入包**：键桥派生 + 本批 demo 面同补，`lang=th_TH` 即可用（十面内置）。

* **[新增]** **八语面缺键回补批（案卷㉚）**：以 zh 面 947 行为基准对八面典做全量差集审计，四类缺口回补——**药水强度变体 57 枚/面**（`Blindness II`~`Weakness IV`：1.7.10 效果名梯值+罗马数字）、**药水前缀名族 32 枚/面**（`Acrid Potion` 等：1.1 实 jar 绘制腿实证"前缀+空格+名词"语序，逐面梯值定形复合）、**占位符面 3 枚/面**（成就 desc `%1$s`→E/I 回填、删世界警告短式碎片）+ 连接失败/玩家列表直补、**alpha 多人公告屏族与 `Limit Framerate` Z2 自译**（连读拆行制，TPL 服名锚点保形）。每面入行 95~101 行，带 `curated:gapface-*` 审计标记。

---

### 📦 构件下载与使用说明

1. 下载附件中的 **`l10n-agent.jar`**（单文件，本版起 ~1.1MB），放入启动器约定目录（如 `<root>\localization\`）即可——**不再需要 asm 伴生 jar**。
2. 给游戏启动参数追加（要求 Java 8）：

   ```
   -javaagent:<目录>\l10n-agent.jar=lang=fr_FR,mode=zh,log=<misslog输出路径>
   ```

   `lang=` 支持 `zh_CN|zh_TW|fr_FR|de_DE|es_ES|pt_BR|ru_RU|ja_JP|ko_KR|th_TH` 十面；zh_CN 面 947 行、zh_TW 面 890 行、其余八语面 917~948 行（本版裁决+demo+缺键回补批后，class=OK 口径）。其余参数键（`dict=`/`uni=`/`diag=`/`config=`）与上版一致。
3. 校验：对照附件 **`pin-table.md`** 的 sha256/size（CI 构建产出）；启动后 banner 出现 `glyph=on`、`uni=force|native-ascii`、`entries=<对应面行数>` 与 `FR|<类名>|<profile>` 即注入成功。
4. 卸载：删除该启动参数即恢复原状（游戏文件全程未被修改）。

---

### 💡 小提示

* 已知挂账（下版处理）：Z2 自译面母语者复核（长期账）、六语硬编码轨面顺带活验、八语面缺键回补批的药水悬停/多人公告/删档警告面顺带活验、ru/ja 材质包页实屏、绘制路盒宽截形的通用前缀-fit 腿（任意窗宽截形面，本版只钉实测截形点集）、zh_TW 硬编码轨面。
