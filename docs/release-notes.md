# 🎉 LegacyMCLocalization v0.2.3 发布！

> **三批十面入包（案卷㉜）**：新增 **it_IT / pl_PL / nl_NL / tr_TR / vi_VN / cs_CZ / sv_SE / da_DK / uk_UA / el_GR** 十语词典面（键桥派生+全梯回退+硬编码轨十列人工补齐），内置面 **11→21**；`lang=<代码>` 直取，entries 925~964（class=OK 口径）。
>
> **zh_TW 旧债清账**：硬编码轨 63 行回补，TW 面 890→**953** 对齐 zh_CN 基准。
>
> **Unicode 腿新裁决（用户定案 2026-12-12）**：强制 unifont 腿**仅拉丁字母面默认开**（fr/de/es/pt/it/pl/nl/tr/vi/cs/sv/da）；非拉丁面（zh_CN/zh_TW/lzh/ru_RU/ja_JP/ko_KR/th_TH/uk_UA/el_GR）默认 `native-ascii`——依据=官方 26.4 字体补面仅拉丁字母（`nonlatin_european.png` 取证），非拉丁位图页劣于系统字体。`uni=force/on|off` 显式覆盖不变。
>
> unifont 页集 136→**139 页**（35533 字形，vi/el 新码点带）；烟雾六组（+SmokeL10 十面 30 断言）全绿。**十面 b1.7.3 活跑/实屏矩阵已过（㉜§五销账）**：misslog 全史零真缺口、uni 态十局逐面 BANNER 对榫（force×8 + native-ascii×2）；活跑中改判 uk AB 行时代对齐（Studios→AB）。
>
> 案卷㉛ b1.7.3 文言活测**通过收账**（同见 lzh-face.md §八）。

---

# 🎉 LegacyMCLocalization v0.2.2 发布！

> [!NOTE]
> 本版两件事：**新增文言 `lzh` 面（第十一面内置，案卷㉛）**——以 26.4 官方 `lzh.json` 为单源，键桥/机械改名/值桥三腿自动派生 526 行 + curated 裁定 4 行 + **文言自译 423 行**，基座满覆盖；**b1.4 crate 弹窗静态补键批**（同卷§七）——扫 `b1.4-1634` 常量池，锁箱弹窗 6 枚九面同补。其余面词典行为不变（仅 1 行注记修正）。历史版本变更请看各 Release 页面（本文件只含本版增量）。

---

## ⚠️ 重要说明 / Important Notice

* **这是什么**：老版 Minecraft（**Classic / Indev / Infdev / Alpha / Beta**，官方 1.0 之前历史版本 + 1.0.0-rc）本地化 **javaagent**。启动时运行期注入，**零改游戏文件**——不重写文案、不替换 jar，只在绘制瞬间换字。未命中串按设计原样保留英文。

* **运行前提**：需要 **JDK / JRE 8**（Windows / Linux / macOS 均可，agent 为纯 Java 构件）。

* **版权与授权**：本 Release **不分发任何 Mojang 资产**。内嵌 **ASM 9.7**（BSD-3-Clause，随包分发合规）与 **Unifont 17.0.01** 字形（OFL/GFDL，许可证见 jar 内 `META-INF/licenses/UNIFONT.txt`）。

---

### 🛠️ 修复与更新内容 (Changelog)

* **[新增]** **文言 `lzh` 面入包**：官方语码 `lzh`（~1.19.4 起入官方语言表，本仓取 26.4 主源 8803 键单源面；旧梯无供给已实证全空）。派生=zh 基座×三腿：**键桥直取 130**（同键现值）+ **机械改名 125**（`tile.X.name→block.minecraft.X` 系现代改名梯）+ **值桥 271**（26.4 `en_us.json` 全值扫反查）+ curated 裁定 4 + **Z2 文言自译 423**（现代面已删/改 ID 键族 + 硬编码轨全族：Classic/Indev 菜单、alpha 多人公告、OOM/存档冲突弹窗、PCG demo 连读拆行、b1.4 crate 弹窗）。`lang=lzh` 即可用。

* **[新增]** **b1.4 crate 弹窗补键（九面各 +6）**：静态扫 `b1.4-1634` 常量池（`ldc_scan`，CAND=515）命中 `sv.class` 锁箱弹窗——标题/正文 word-wrap 三碎片/`Not now`/`Go to store`。正文系单词条常量经 word-wrap 逐行过钩，碎片精确形按实屏钉死。裁定入账：`Steve Co.`=**Steve公司**（zh/lzh）；birthday/圣诞/新年 toast 常量=**闪烁标语族 DNT** 不译。

* **[新增]** **文言译制口径**（案卷㉛§四）：术语从主源词系（世界=生界、选项=置設、标题屏=卷首、单/多人=獨戲/眾戲、材质包=資囊、工作台=製物案、TNT=灹藥、购买=賈）；**药水名词定形=`X劑`**（粗劑/力劑/瞬傷劑），喷溅=中缀 `X噴劑`（26.x 实证词系），效果变体=`力 II` 形；成就=勳績、成就 toast=`既立功！`。

* **[新增]** **agent 药水拼接腿扩劑系**：`Potion of X`/`Splash Potion of X` 硬编码拼接面识别 `劑` 后缀（zh 两面零撞面预检），喷溅走 `噴` 中缀——烟雾 `SMOKE-LZH` 7 断言全过（`瞬傷劑 II`/`力噴劑 II` 形制钉死）。

* **[变更]** **`uni` 自动腿文言豁免**：`lzh` 并入 zh 族默认不强制 Unicode（繁体码点与 zh_TW 同形制，实屏观感一致）；显式 `uni=force|off` 覆盖不变。

* **[新增]** **字形供给**：unifont 页集 **134→136 页 / 34253→34765 字形**（lzh 面新码点自动入页，缺字=0 全量复核）。

* **[修复]** zh 面 `Limit Framerate` 行注记不实句修正（㉚§三挂账销账）：原注"梯值=1.7.10官方"经五级梯+26.4 全复扫实证该键**全梯无供给**（26.4 仅异键 `options.framerateLimit`），改注"梯值缺，值=自译"——**译值未动**，纯审计注记修正。

---

### 📦 构件下载与使用说明

1. 下载附件中的 **`l10n-agent.jar`**（单文件 fat jar，~1.1MB），放入启动器约定目录（如 `<root>\localization\`）即可。
2. 给游戏启动参数追加（要求 Java 8）：

   ```
   -javaagent:<目录>\l10n-agent.jar=lang=lzh,mode=zh,log=<misslog输出路径>
   ```

   `lang=` 支持 `zh_CN|zh_TW|lzh|fr_FR|de_DE|es_ES|pt_BR|ru_RU|ja_JP|ko_KR|th_TH` 十一面；zh_CN/lzh 面 953 行、zh_TW 面 890 行、其余八语面 923~954 行（class=OK 口径）。其余参数键（`dict=`/`uni=`/`diag=`/`config=`）与上版一致。
3. 校验：对照附件 **`pin-table.md`** 的 sha256/size（CI 构建产出）；启动后 banner 出现 `glyph=on`、`uni=native-ascii`（lzh 默认）或 `uni=force`、`entries=953` 与 `FR|<类名>|<profile>` 即注入成功。
4. 卸载：删除该启动参数即恢复原状（游戏文件全程未被修改）。

---

### 💡 小提示

* 已知挂账（下版处理）：文言 Z2 自译面文体复核（长期账，同 Z2 母语者复核制）、文言面顺带活验（藥水劑系悬停/era 菜单连读/PCG demo 连读）、TW 标题屏「Do not distribute!」圈验、14 唱片面、ru/ja 材质包页实屏、绘制路盒宽截形通用腿、zh_TW 硬编码轨面、八面缺键回补面顺带活验。
