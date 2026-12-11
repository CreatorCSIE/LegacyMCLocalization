# 案卷㉘ · 七语裁决批+fat jar 分发批（v0.2.1，2026-12-11）

## 一、裁决账（用户定案链）

- AMBIG 组西语 `empty`：**用户点名=Vacío**（selectWorld.empty 大写形）；
  其余 AMBIG/PH/TPL **用户裁=自裁**（"其余就你自己看着办"）。
- **fat jar 路线**：用户点名"asm 随分发感觉不太好"→ ASM 并入 agent jar，
  单构件分发。

## 二、AMBIG 键级镜像裁决（z1_derive_multi.py `AMBIG_PICK`）

原则=zh 典⑧/⑫先例的**首选键**逐语同取（值↔键归属由派生器 kv 表精确定位，
非候选串面猜测）。22 组全清（fr5/de5/es4/pt3/ru3/ja4/ko4）：

| en 面 | 首选键 | zh 先例依据 |
|---|---|---|
| Fancy | options.graphics.fancy | ⑧活证 b1.7.3 消费面=图像品质（potion 面系 1.1） |
| Normal | options.difficulty.normal | ⑧活证=难度面（其余四键 1.1 面） |
| Wool | tile.cloth.name | 通用形（white 键=白色羊毛细分面） |
| Painting | item.painting.name | 背包标签面 |
| Clay / Melon | tile.clay.name / tile.melon.name | 方块主名（zh=黏土/西瓜） |
| Wooden Door | tile.doorWood.name | 方块名（ko 空格变体面） |
| empty | selectWorld.empty | 世界列表面；es=Vacío 用户定案 |
| %1$s was slain by %2$s | death.mob | ⑫死亡面主键 |
| will be lost forever!…（ja 组） | selectWorld.deleteWarning | 并入 PH 尾行制（下节） |

入行注记 `curated:z1-ambig-pick,案卷㉘]`。

## 三、PH 占位符修正（`PH_FIX` 三模式）

zh 先例形逐族镜像，注记 `curated:z1-ph-fix,案卷㉘]`：

1. **tail**（`selectWorld.deleteWarning`）：官方值剥引号+%s 短语→碎片尾行
   （zh=将会永久失去! 同制；ko `이(가) 영원히…`/ja `は完全に削除され…` 连读续形）。
2. **gm**（`gameMode.changed`）：介词位置逐语人工剥（`GM_SHORT` 表，
   zh=您的游戏模式已更改 短式先例）。
3. **f2**（`demo.day.6`）：官方 `%s` 键位占位符回填 `F2` 字面
   （en 串含 F2 实形；**教训账**=PH_FIX 键名首跑用短形失配，实际 en 串尾为
   `…screenshot of your creation`，全串对榫后清零）。

## 四、TPL 面再判决（㉗§五挂账改销）

- 打字机前缀族=**zh ⑫/⑭ DNT 定案七语同制继承**（逐帧 substring 天然不可覆、
  终帧已译=视觉正确）——非缺口，不建行。
- drawSplitString 碎片 MISS（ko 局 `한 개의…` 类）=已译文再拆，**良性 DNT**。
- TPL 引擎语无关：规则从词典含 %s 行自动建（L10n.java TPL_RULES），
  七语 achievement desc 行已在场即生效。**挂账改销=裁决完成**。

## 五、自污染门修复（实弹新收）

zh 典 era 回填行 `Gasp!`（注记含 achievement.openInventory 键名）被补齐器
复读为派生输入→七语错误值桥行 `Gasp!→现代译名`×7 入典（ko 局 790/792 双行实锤）。
修复=`zh_hardcoded_rows()` 排除含 MARKS 行；重放后七语 Gasp! 面回归唯一 era 自译形。
**教训**：curated 注记键名对生成器是数据也是指令，回读输入必须按标记隔离。

## 六、fat jar 机制（含实弹回炉案）

- **首版自引用方案回炉**：ASM 类顶层并包+`Boot-Class-Path: l10n-agent.jar` 自引用——
  实弹 fr 局 `DISABLED@glyph-render: NoClassDefFoundError GL11`：自引用把**整个 agent**
  落 bootstrap（父委托），bootstrap 看不见游戏侧 LWJGL/Mojang 类。**教训**：
  Boot-Class-Path 是"整包入 bootstrap"粒度，做不了选择性注入。
- **终态=嵌套 jar 模式**：`build.ps1` 把 asm-9.7.jar 原样复制入 `classes/lib/`
  （资源非类路径）；manifest 无 Boot-Class-Path；`L10nAgent.premain` 首段
  `getResourceAsStream("/lib/asm-9.7.jar")`→临时件→`inst.appendToBootstrapClassLoaderSearch`
  ——**仅 ASM 入 bootstrap**（旧双构件优先级语义保留：bootstrap ASM 压过 legacyfix
  系统 CL 副本），agent 类留系统 CL 可见游戏类。fail-open：注入失败=transformer
  构造失败走 fatal 停用，不崩游戏。
- dev/release 同构（嵌套资源与布局无关）。
- `release.yml`：资产腿去 asm-9.7.jar（pin 表+上传两处）。
- **连带挂账**：AtticCLI/QCL 侧 quirks 表若仍下载/挂载 asm 伴生件需同步单构件制
  （姊妹仓跟进，对外 GitHub 链引用）。

## 七、账面

- 裁决后 entries：fr **764** / de **767** / es **776** / pt **776** / ru **791** /
  ja **788** / ko **790**（AMBIG=0 PH=0 全七语；dup=none）。
- unifont 重打包 133 页/33997 字形（裁决值未增新页）；fat jar 重建 BUILD-OK、
  jar 内含 org/objectweb/asm/**；烟雾四组 ALL-SMOKE-PASS。
- release-notes.md 已重写 v0.2.1 增量体；README 双构件契约段改单构件。

## 八、活测（fr 实弹局×2，fat jar 首验+回炉复验）

- 首局（自引用废包）：`entries=764`+FR 挂载 ✓ 但渲染期 GL11 案（§六回炉）。
- 复验局（嵌套终态）：`entries=764`+`uni=force`+`glyph=on`+`glyph-bind=sj`
  **零 DISABLED** ✓——ASM bootstrap 注入与游戏类可见性两全，实弹收口。
- 关局后 misslog 核账（`misslog-b173-fr.txt`，entries=764 对榫）：HIT distinct=8 全对；
  **MISS distinct=4** 全判：`Finger-licking!`=splash DNT 既有政策、
  `Minecraft Beta 1.7.3`=版本行 DNT-brand ⑲先例、`Options...`/`Options`=
  **法语官方同词**（`options.title` 法值即 Options、`menu.options`=Options… 省略号形，
  派生侧 UNTRANSLATED 不入行=v0.2.0 既有账，非本批新漏）；SEG×5（Music/Sound/
  Sensitivity/Difficulty/Invert Mouse）值联动活证 ✓。零新欠。

## 九、挂账（禁静默销账）

- Z2 自译面母语者复核（长期）；六语硬编码面顺带活验；ru/ja 材质包页实屏（㉖§六）。
- 启动器 quirks 表单构件同步（§六连带）。
- th 等续语批（th 面已随 v0.2.1 入包=㉙账面，泰局注入活证见 ㉙§六）、QCL #6 回帖跟进。
- demo 批挂账（钩前缀-fit 腿/zh_TW 硬编码轨/最终包复验局）见 ㉙§七。
