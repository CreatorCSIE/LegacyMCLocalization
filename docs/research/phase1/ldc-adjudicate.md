# 案卷⑯ ldc G 候选 212 裁决批（真译面入典 40 行 · 词典 784→824）

> 判决对象：案卷⑮ G 族候选 212 枚逐桶裁决——真译面入典 **40 行**（初判 41，`Allocated memory:` 屏归属取证撤行见§六）、已覆盖 3 行零新增、DNT 族 169 枚（splash 既有政策批量判）。
> 批状态：**静态/账面收口（2026-12-06）**；入典 41 行全数**未经活跑/实屏**（活测挂账，§2 证据级=实 jar 静态+梯对榫）。
> 复跑：`python scripts/ldc_scan.py` → `python scripts/ldc_agg.py` → `python scripts/ldc_adjudicate.py`（裁决账嵌入脚本=账目即代码，UNREVIEWED 残差必须清零）。

## 一、裁决总账（212 全量对账，§3）

| 桶 | 枚数 | 判决 |
|---|---|---|
| DNT-splash | 103 | Classic/Infdev 硬编码 splash 族（versions≤2 且 `!` 收尾）——**DNT 层既有政策**（"splash 全族"）批量判，免逐条 |
| TRANSLATE | 40 | 真译面入典（§二表；初判 41 含 `Allocated memory:` →§六改判撤行） |
| DNT-watermark | 29 | `Minecraft Beta 1.7.3`/`… (`/`… Unlicensed Copy :(` 全族——版本标识面官方 zh 从不译；水印串历局 MISS 账 DNT 先例（案卷⑬ pre6 回归局 MISS18 含版本串） |
| DNT-nocontent | 18 | `§8???`/`§f> §e??? §f<`/`% (`/`MB)`/`.line1`/`potion.potency.`/星野 5 行/`.mine`(目录名拼接件)/`[C]`(括注单字符)——无英文内容或键碎片 |

对账口径：本卷 §一表=初判账（212=41T+3C+168DNT）；§六改判后终账=**40T+3C+169DNT**（`scripts/ldc_adjudicate.py` 复跑 UNREVIEWED=0 为榫）。
| DNT-debug | 11 | F3 调试面忠实保留：`Boss health`/`Connected players:`/`Free memory: `/`Used memory: `/`Allocated memory: `(§六改判案二)/`Arrows: `/`P: `/`. T: `/`% of `/`Huge`(To Verify 暂归)/`Seed: `(F3 行非建屏标签，**改判案**见§三3) |
| DNT-egg | 6 | `Happy birthday, Notch!/ez!`/`Merry X-mas!`/`Happy new year!`/`Notch <3 Ez!`/`Happy birthday! I love you! Alex x`——DNT 层"彩蛋串"既有政策 |
| COVERED | 3 | 零新增（§三1） |
| DNT-frametitle | 1 | `Select world`——框题案（案卷⑮§三定案续卷） |
| DNT-bug | 1 | `Score: &e`——案卷⑭§一历史 bug 忠实保留定案 |

对账证据行：`scripts/ldc_adjudicate.py` 全表输出 **UNREVIEWED=0**；入典后复跑链 G-CAND distinct **212→173**（40 行转 DICT：b1.7.3 DICT 62→76、pre6 69→84、c0.30-c 22→38），残 2 枚 TRANSLATE 桶=带尾空格串形（`Allocated memory: `/`Connecting to `），其中 `Connecting to ` 运行时尾空格腿兜住（静态 exact 不可表达），`Allocated memory: ` §六改判 DNT-debug。

## 二、入典 41 行（族目；全行含权威注记见词典 `# 案卷⑯ ldc 裁决批` 节）

- **OOM 弹窗族 7**：`Out of memory!`→内存溢出！（26.x `outOfMemory.title` 值桥）；正文 4 行按 26.x `outOfMemory.message` **同文重拆**对齐 beta 预分行（现代 message 已删浏览器段→该 2 行 Z2 自译连读）；~~`Allocated memory:` 标签行~~（§六改判撤行=F3 调试面）。
- **存档冲突弹窗族 5**：level→世界现代基线 Z2；`To prevent level corruption…` 行=26.x message **同句值桥**。
- **未授权弹窗族 3**：连读两行+`Purchase at minecraft.net`（URL 保真）。
- **HUD/交互 6**：`Edit sign message:`/`Deleting world`/`Bad message`/`Play tutorial level`/`Connecting to`（26.x `connect.connecting` 词头，SEG 规则1）/`Copyright Mojang Specifications…`（案卷⑫版权行同式，Specifications=旧公司名保真）。
- **era casing 变体 3**：`Single player`/`Multi player`/`Quit game`——1.5.2 `menu.singleplayer/multiplayer/quit` 值桥（与既有现代形同译不同键，exact 面各需一行）。
- **Classic/Infdev/alpha 菜单与文件对话框 16**：`Generate new level(…)`/`Save level(..)`/`Load level(..)`/`Enter level name:`/`Save/Load file…`/`Select block`/`- empty -`/`Getting level list..`/`Selecting file..`/`Failed to load levels`/`Change world...`/`Save`（值桥歧义裁定=保存）。

连读完整性注记：beta 预分行=开发者按 ~58 列硬拆，zh 译文按原行界重拆并保持跨行连读（如 OOM 三行连读=26.x 官方整句"原因可能是游戏存在漏洞，或分配给Java虚拟机的内存不足"+Z2 续句）。

## 三、裁决改判与覆盖账

1. **COVERED 3 枚零新增**：`Now playing: `（既有 `Now playing` 行 SEG 规则1 兜全唱片面）、`World `（既有 `World` 行尾空格腿兜）、`' will be lost forever!`（既有 `will be lost forever!` 行 R2 值段腿桥接，b1.0 局活证先例）。
2. **框题案维持**：`Select world` 不入典（不过绘制钩，入典反有 exact 误伤面风险）。
3. **`Seed` 改判案**：初裁入典（26.x `commands.seed.success` 值桥）→ 复核 G 源类=**F3 调试行**非建屏标签 → 改判 DNT-debug 不入典。教训=auth 命中≠译面成立，**屏归属先于梯对榫**（与框题案同类：静态枚举须配屏级定性）。
4. **拼接挂账 1 枚**：删世界警告 `Level <name>' will be lost forever!` 整串拼接面既有 R2 桥（见 3.1 注），无新增。

## 四、输出侧验证（§5：本批错了什么/未证什么）

- **通路证据**：词典 OK 计数 784→**824**（agent 门后实表对榫；§六撤行后终账）；复扫 DICT 增量与入典行逐版吻合；UNREVIEWED=0。
- **正确性证据（静态面）**：41 行逐行权威注记（26.x 值桥/1.5.2 梯/Z2+连读理由）；连读拆行人工复核。
- **未证面（全挂账）**：① 入典 40 行**无一经过活跑/实屏**——三弹窗面可达性已由§六静态闭合，**上屏正确性**走强制触发 Proposed 案；`Play tutorial level`、早期菜单族=常规活测窗可行（正常局可达）；② `Connecting to` 标签行的 SEG 规则1 触发形=运行时拼接串，台架未回放（既有 TplCorpus 语料无此面出场史）；③ `[C]`/`Huge`/星野 3 枚 To Verify 细目未取证。
- 本批自纠 1 案（Seed 改判）+ 上批 FMT 过宽案续账：分桶启发须逐桶人工过目+**屏归属定性**。

## 五、销账与挂账

| 项 | 判决 |
|---|---|
| 案卷⑮§五"212 逐条裁决" | **销账**（本卷，UNREVIEWED=0） |
| 案卷⑮§五"non-G×TPL/SEG 覆盖差集" | 挂账（续批） |
| 案卷⑮§五"星野面取证" | 挂账（To Verify） |
| 案卷⑮§五"回退梯接入 auth 列" | 挂账（本批仅 1.5.2 手查三值桥，工具未接） |
| 41 行活测（OOM/冲突/未授权弹窗实屏、早期菜单局、告示牌/唱片/连接屏） | **改道**：三弹窗可达性§六静态闭合，上屏正确性=强制触发 Proposed（-Xmx 小堆/双实例/离线会话）；早期菜单+告示牌/连接屏维持常规活测窗 |
| TPL 拼接腿扩展候选（删世界警告整串） | 挂账（既有 R2 兜住，暂不动腿） |

## 六、弹窗面绘制路取证与活测改道（2026-12-06 补，用户点破"三弹窗无法正常游玩触发"）

**静态绘制路取证（实 jar javap，b1.7.3，一级证据）**——活测不可达面的可达性替代证明：

- `sj` 类方法形制（`a(String,III)V`/`b(…)`/`a(String,I)I`…）= **FontRenderer 本体**（案卷④ `sj_transformed` 同物）——钩面类实锤。
- **`vu`（未授权屏）**：render 直调 `sj.a(String,III)V` ×3——**钩可达直证**；`Purchase at minecraft.net` 上屏必过钩。
- **`x`（OOM 屏）/`qh`（冲突屏）**：render 调继承 helper `a/b(sj,String,III)V`；声明类=**`ub`（GuiScreen 根基，da extends ub）**，体内 `sj.a` 实锤——**链闭合：串→ub helper→sj 钩面**。
- **改判案二（本批自纠）**：`Allocated memory: `/`Used memory: ` 同坐 `uq.a(float,boolean,int,int)`=**F3 调试 overlay 腿**——`Allocated memory: ` 初判 OOM 屏标签入典，取证撤行（**词典 825→824**）；OOM 屏正文不含内存统计行（与 26.x message 结构吻合）。教训与 Seed 案同型：**auth/语感命中≠屏归属，串级取证先于入典**。
- 取证探针：`out/phase2/ldc/probe_dialogs.py`~`probe5.py`+da/ub 追查链（中间件不入库，判据已录本卷）。

**活测账改道（Proposed，非挂常规活测窗）**：

| 面 | 常规可触发？ | 替代方案 |
|---|---|---|
| OOM 弹窗 | ✗ | 小堆强触：`-Xmx32m`（或 48m）起局逼出 OutOfMemoryError 屏——AtticCLI JVM 参数腿待验 |
| 存档冲突弹窗 | ✗ | 双实例同世界并发（第二保存者触发）或游戏中外部覆盖 `level.dat`——触发条件需 `qh` 写入腿补取证 |
| 未授权弹窗 | ✗（历局皆正版会话） | 离线会话起局（水印 `Unlicensed Copy :(` 面同来）——AtticCLI 离线模式待验 |
| 早期菜单/文件对话框（alpha/Classic） | ✓ 正常局可达 | 维持活测窗口批原案 |

即：三弹窗的**可达性已由本节静态闭合**（串必过钩），**译文上屏正确性**降级为强制触发 Proposed 案——不再占常规活测窗口的不可行账。
