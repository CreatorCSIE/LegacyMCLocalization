# 案卷㉔ 发版批·unifont 全替换供给腿（2026-12-09，实屏收口）

> 用户裁定链：字体面直接内嵌 agent jar；字形供给**全替换**——unifont 取代 1.1 页集（非双层兜底）；
> © 走 unicode 腿（⑱ 既有码路，禁回退 default.png 直索引）。本卷=该裁定的实施+两案自纠+实屏收口。

## §一 供给源定案（证据行）

- 源=Mojang 26.x 资产 `minecraft/font/unifont.zip`（index 34 与 36 **同哈希** object
  `ccd5ac4767ce0a9c71d1dd62f2dc25449789b5dd`，1559654B）——即现代 MC 注入原件，件内
  `unifont_all_no_pua-17.0.01.hex`（7722308B，sha256=`3e49ceb8e678317f6a6ea6c915e1a5998ef9c56e5addb7a037766f51b958e5c9`）
  + `LICENSE.txt`（24142B，sha256=`1e74cb82bf476843e97c2596297b04219b1a7e51f7238944a8c031cb9401fa87`）。
- 授权链：unifont OFL/GFDL 双许可随 LICENSE.txt 分发，**非 Mojang 资产**→可内嵌发布 jar
  （对榌 1.1 页集/glyph_sizes.bin/font.txt=Mojang 字节，只可本地 dev 链，不分发）。
- 入库位=`third_party/unifont/`（.gitignore 无涉，git check-ignore 零命中实锤）。

## §二 打包腿（scripts/unifont_pack.py）

- 页集=词典 target 码点（≥0x80）页 ∪ 标点带 {00,20,21,24,30,32,FF}：**89 页、22638 字形、res 507KB**
  （旧 1.1 res jar 925KB）；空页自动摘除（零命中证据行：本次 0 枚）。
- 格式逐字节对榌 GlyphEngine 消费腿：页=256×256（16×16 格×16px）P+tRNS 白墨透明底；
  宽表 65536B，byte=(hi<<4)|lo——半角(8px)=tight bbox、全角(16px)=0x0F。
- 宽表对榌账（vs 1.1 原件）：`4E00/4E2D=0x0F`、`©=0x07`、`…=0x17` 逐字节同值；
  `！0x57→0x0F`=unifont 全角属性修正（有意偏离，随形制定案）。
- 形制旁证：1.1 页 © 格与 unifont 17.0.01 U+00A9 **逐像素全同**（Mojang 1.1 页集即 unifont 衍生）
  ——用户"default.png 太旧"判断的载体差异在 default.png，不在页集腿。

## §三 遮蔽案与 agentJar 优先查找序（实锤修复）

- 风险实锤：`-javaagent` jar 由 JVM **追加**到系统 CL 尾部→1.1+ 游戏 jar 自带官方页在搜索序上
  **遮蔽内嵌页**（旧 dev 链靠 `-Xbootclasspath/a` 取胜，内嵌方案不可续用该腿）。
- 禁走 `appendToBootstrapClassLoaderSearch`：boot CL 看不见 app CL 的 org.lwjgl
  （GlyphEngine 引 GL11=NoClassDefFoundError）。
- 定案=premain 直开 agent jar（`setAgentJar`），`GlyphEngine.openRes` 查找序 **agentJar ＞ CL 兜底**
  （res=/bootclasspath/烟雾目录零改动兼容）。
- 证据行（EmbedProbe，1.1.jar 置 CP 首位模拟遮蔽局）：CL 查找=`FF01:0x57`（官方页字节）vs
  agentJar=`FF01:0x0F`（内嵌页）→ **EMBED-PRIORITY=PASS**。

## §四 黑字案（本批自纠，AGENTS §5 入账）

- 现象（用户实屏点名 2026-12-09）：换 unifont 后中文渲染**黑色**（原白）。
- 根因：pack 调色板序写反（`putpalette([白,黑])`，墨=index1=黑）→ GL_MODULATE 下黑墨×顶点色=黑。
- 收口验漏账：批收口只验 alpha 面（P+tRNS、a0 计数）**未验墨色 RGB**=通路证据充正确性证据的
  变体，§5 纪律再犯入账。修复=双白项+tRNS（对榌 1.1 原件）+脚本内建**墨色断言**
  （`ink-check: white PASS` 复跑实锤）。

## §五 © 案（推断自纠+provider 复核）

- 前判**作废**："26.3 ascii.png cell169 空→现代 © 由 unifont 画"——只查 ascii.png 未查 provider 链，
  全称否定无证据行（§1 违例）。
- 26.4 实锤（`assets/minecraft/font/include/default.json` 解析，chars=`\uXXXX` 转义串**每字符一格**——
  裸 grep 假阴性教训入账）：
  - `textures/font/ascii.png` cell169=**空**（128×128 全格复核）；
  - **`nonlatin_european.png` cell237=粗框圆 C**（与用户 26.4 截图红箭头 © 逐像素对榌）=现代 © 真身；
  - `accented.png`（144×900）全格扫描**无 © 形**，provider chars 仅重音字母带（C0-FF 51 格+è-ë 252-255）
    ——用户"©在 accented.png"复核不成立（两图同目录易混）。
- 供给裁定（用户 2026-12-09）：**维持 unifont 形**（细框，=1.1 页同源），不改链；现代形差异账归
  Mojang 手绘件不分发口径。

## §六 index 36 更新账（26.4 落地）

- zh_cn 主源哈希变：`a89aca01fd0955d28441b062821040acb7233902`(572710B) →
  `de1ae476a280886cd270351333c1f05e4ee9c5a5`(572722B)。
- 全键对账：8803 键**零增减**；改值 2 枚=`key.repeatRecipeOrTrade`（重复配方/交易→重复上一配方/交易）、
  `commands.function.success.single`（补引号）——**均不在 1.x 供给面，词典零冲击**；
  译名权威主源 pin 可平移 36（unifont.zip 同哈希=字形面无代漂移）。

## §七 内嵌与验证账

- build.ps1：dev/-Release 均嵌 `font/`（-Release 缺页=硬失败）；dist jar 实测 91 项 font 条目、
  **零 font.txt**（遮蔽件留 dev res= 腿）、589KB；manifest `Boot-Class-Path: asm-9.7.jar` 同目录验实。
- ci.yml/release.yml：补 `unifont_pack.py` 步（hex 在仓，CI 免下载）；烟雾 CP 切 res-uni。
- 烟雾：四组+SMOKE-TW 全 PASS（unifont 表下 ©=5≠6、选项=18、U+8C17=9 逐位对榌）。
- 活测：b1.7.3 两局——首局=黑字案发案局；复跑局 `glyph=on`（纯内嵌，boot/a 腿已摘）、47 页按需上传、
  干净退出 code=0，**用户实屏"回白"定案=收口**（2026-12-09）。
- 挂账（禁静默销账）：~~inf 带/c0.28 带 unifont 局未跑~~ **用户裁定免跑销账（2026-12-09）**——供给腿=b1.7.3 同物对榌、渲染腿=烟雾 amp/dev31 组覆盖，不加测；run-live.ps1 已摘 boot/a 注入，b1.1 缺陷带
  测试须临时回挂 res jar（font.txt 遮蔽件唯一剩余理由，脚本注记在场）。
