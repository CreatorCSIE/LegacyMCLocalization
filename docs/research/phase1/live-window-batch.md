# 案卷⑰ 常规活测窗批（b1.1 缺件局 + alpha 菜单 + b1.2_02 可读名件实屏收口）

> 判决对象：案卷⑭§五/⑯活测挂账清单中的**窗批面**——b1.1 缺件四枚局、a1.0.15 早期菜单、b1.2_02 可读名件、Infdev/Classic 局（本批改判出局）。
> 批状态：**实屏收口（2026-12-07）**。交互面（成就屏/死亡模板/喷溅药水/pre2 药水/告示牌/连接屏）=需手玩或 GUI 自动化，**挂用户手玩批**。
> 复跑：`powershell -File out\phase1\live\run-live.ps1 <versionId>` + Computer Use 截图；账目=`out\phase1\live\misslog-<Tag>-zh.txt`（Tag=id 去非字母数字）。

## 一、b1.1 缺件局（font.txt 供给面活证，案卷⑭挂账销账）

**四枚=两个 distinct build（本批对榫更正）**：

| 件名 | SHA1 | 局 | 屏证 |
|---|---|---|---|
| b1.1-1245 | `366AF727…` | 已跑 **PASS** | 中文按钮四枚+版权行 `© Mojang AB 请勿二次分发!`；splash `Finally beta!`+水印英文（DNT） |
| b1.1-1 | `366AF727…`（同上一枚） | 已跑 **PASS** | 同形；已知噪声 `Failed to load options AIOOBE`（无害，官方 options 件旧账） |
| b1.1-1255 | `E6499CD7…` | 本批 **PASS** | 同形；misslog：HIT 5×85830 帧、MISS 仅 splash+水印、`FR=mj charset:dm.a` |
| b1.1-2 | `E6499CD7…`（同上一枚） | **免跑对榫销账** | betacraft 清单无此 id（version-json 404）；`.info` 实锤其 url 即服务端 `b1.1-2.jar`=b1.1-1255 取件文件名；本地 jar SHA1 与 b1.1-1255 全同 |

- 判据链：缺件版文字恢复=**供给腿活证**（`charset:dm.a` 非空，案卷⑭ §一 NPE→`dm.a=""` 缺陷被 res jar 遮蔽修复回灌）；字形层 glyph-page 全载。
- **更正账**：案卷⑭"缺件 jar=四枚"系**件名账非 distinct-build 账**——实为两 build，本卷 SHA1 对榫闭合。

## 二、a1.0.15（alpha 带早期菜单）——**初判 PASS 作废，改判见 §六**

- 首局只截主菜单一帧即判 PASS=**输出侧验证缺位**（AGENTS.md §五违例：单帧截图≠批收口）。用户点名复跑导航后实锤缺口。
- 主菜单面本身成立：HIT 5（含 alpha 独有 `Play tutorial level`——案卷⑯早期菜单族入典行活证）、版权行 `© Mojang Specifications 请勿二次分发!` 整行 HIT、splash 英文（**公司名分代注记**：Specifications=Notch 工作室旧名，beta 上线前注册 Mojang AB 换字面量；全史 13 枚 misslog grep：a1.0.15=Specifications、b1.0+=AB，分界实锤；译法=专名保真，两形两行均在场）。
- `FR=js charset:inline`：alpha 带字符表**内联**、无 font.txt 消费腿——与案卷⑭"早期带无消费腿、供给纯惰性"判一致。

## 三、Infdev/Classic 局改判出局（用户拍板，2026-12-07）

- inf-20100327 局实跑：`L10N|PROFILE|…|band=amp(Classic/Infdev)|action=gated`、`STAT calls=0`——该带**门控未接线**，屏全英=门控预期态而非缺陷。
- 判决：**挂账清单错列**（把未接线带的局列入活测窗批无正确性信号，只验到"门是关的"）。Classic 代表局同理撤销。接线批（amp 带字形/绘制路）另立，不属本批。

## 四、b1.2_02 可读名件（PASS）

- 屏证：主菜单四键+版权行中文、splash `Not linear!`/水印英文。
- 账：HIT 8（含 `Options`/`Controls...`/`Done`——会话内选项/控制屏有绘制路过，本批截图只抓主屏）；**SEG 10 行=选项值联动面活跑实锤**（`Music: OFF`/`Sensitivity: 100%`/`Render Distance: Far`/`Limit Framerate: OFF` 等，案卷⑭§五销账面的活证补全）；MISS 2 全 DNT。
- `FR=nh charset:dw.a`：可读名件混淆形态不同（`hq`/`dw`/`gs` 系）注入通路照样命中=**行为指纹跨命名形态活证**（H1 早期带再实锤）。

## 五、输出侧验证（§五戒律：这批输出错了什么）

- 账面错误三处并已更正：**⑭"缺件四枚"件名账**（实两 build，本卷 SHA1 闭合）；**挂账清单错列未接线带局**（Infdev/Classic 出局，用户点名）；**a1.0.15 单帧截图即判 PASS**（用户点名"活测期间没看"——选项屏 6 行 casing MISS 等全部漏收，本卷 §六改判补行）。
- 结构性教训入账：**命中率沿年代梯度衰减是常态**（案卷②实测 26.5%→47.4%→88.9%→90.1%），词典锚=1.1 lang 值+beta 系采集形，越早期漂移越大——每接线一带必自带"起局→多屏导航→misslog 回灌"闭环，单帧主菜单不构成覆盖证据。
- 挂账续存：交互面六项（成就屏/死亡模板/喷溅/pre2 药水/告示牌/连接屏）=用户手玩批；b1.2_02 选项屏**实屏截图**未抓（账目有绘制路证据，屏证缺一张，随手玩批补）；建世界屏/更多世界选项面 alpha 局未点达（§六补行仅覆盖已实见串）。

## 六、era-casing 补行批（a1.0.15 复跑导航实锤，词典 825→835）

复跑局（用户手点选项屏/键位屏/世界列表/删档确认/多人屏/进世界）misslog 实锤缺口与处置：

| 实见串（MISS/SEG 证据行） | 成因 | 处置 |
|---|---|---|
| `Invert mouse: OFF/ON`、`Render distance: FAR`、`View bobbing: ON`、`3d anaglyph: OFF`、`Limit framerate: OFF` | 典内=beta casing（`Invert Mouse` 等），SEG 标签腿 exact 大小写敏感不配 | 5 枚标签变体行，zh 同词素原行（⑯ era-casing 先例） |
| `Show FPS: OFF` | alpha 独有行，beta 选项屏已删、全梯 lang 无对应键 | Z2 自译 `显示 FPS`（FPS 字面按 1.5.2 `performance.max=最大 FPS` 保真先例） |
| `Toggle fog: F`（键位屏） | 同族 casing（典行 `Toggle Fog` L174） | 变体行同词素 |
| 值 `FAR`/`FANCY` 大写形（`Graphics: FANCY` SEG 半配） | 值半键 exact 不配 | `FAR`→高、`FANCY`→高品质（同词素 L137/L148） |
| **`Select world` ×21288**（世界列表屏标题） | **⑯框题案改判**：该串=窗题拼接腿+绘面腿**并存**，⑯只见窗题腿误判纯拼接件 DNT——G 锚近侧标记律的反向教训（可达性证据同样须双腿穷尽） | 入典 `选择世界`（selectWorld.title 同词，L29 `Select World` casing 变体）；裁决脚本 DNT-frametitle→TRANSLATE |

- 对账复跑：`ldc_adjudicate.py` **UNREVIEWED=0**，终账 173=DNT 168+COVERED 4+TRANSLATE 1（Select world 转）；TRANSLATE 42 全数在典。词典总行 844、**OK=835**（agent entries 对榫口径）。
- 值面 ON/OFF/Normal 既有行兜住（`Music: 关`/`难度: 普通` 同局活证）；世界名 `World N (x MB)`/`Player71`/数字/`_`=DNT 用户内容面，零处置。
- 活验回环：casing 行=exact 查表确定性翻转，**实屏复验挂下局**（同局导航选项屏，HIT 翻正即销）。

### 六之补·复验局收口（2026-12-07 同日三跑，用户导航值全循环）

- **翻正实锤**：`Select world` 转 HIT；6 casing 标签+`Toggle fog`+`Show FPS` 全走 SEG 腿；`FAR`→高经 **1.7.10 梯级复核确认**（`options.renderDistance.far=高`，能见度阶梯 很低/低/中等/高 官方口径；26.x/1.11.2/1.9.4 无此键逐级回退命中——"远/遥远"系键面直觉误猜，值词权威=高）。
- **值面新欠账 4 枚**（用户点遍值循环暴露，§六首裁只见屏上首形之过）：`TINY`/`SHORT`/`NORMAL`/`FAST` 大写形（典内只有 beta 小写形；难度值 Easy/Peaceful/Hard 已在典零欠）→补 4 行（1.7.10 梯级值：很低/低/中等/流畅；`NORMAL`=中等与难度面 `Normal`=普通异串不撞）。词典 **835→839**。
- 教训续账：**值半键与标签同权**——casing 批首裁只补了实见首屏形（FAR/FANCY），未把同族值全循环扫一遍；复验局以"值全循环导航"为销账判据。

### 六之补·终验（四跑局，2026-12-07 夜；4 枚值行实屏复验**销账**）

- 起局账面对榫：`L10N|premain|entries=839`（新典加载实锤）；局正常退出 code=0。
- **值全循环导航实锤**（用户手点）：misslog SEG 腿在场 `Render distance: TINY/SHORT/NORMAL/FAR` 四形全出（L3398/3408/3410/3411）+`Graphics: FANCY`；选项屏截图目视值面全中文零英文残留——`渲染距离: 高`、`图像品质: 高品质`、`难度: 和平`、`显示 FPS: 开`（Z2 行活证）、`视角摇晃: 开`、`限制帧率: 关`；键位屏截图 `切换视野距离: F`（Toggle fog casing 行活证）。SEG 行记原串，翻正判据=截图目视（本局已抓）。
- MISS 面残留扫账（排除性正则三向核）：非 debug 噪声仅剩 splash `Uninflammable!`、`NP is not in P!`、`Player606`、`World N (x MB)`、F3 overlay/内存行——**全 DNT 用户内容/调试面，UI 英文串零残留**。
- STAT 总账：calls=4433110 hits=1193469 seg=809060；misses=1435854/distinct-miss=3311 虚高=F3 调试 overlay 逐帧动态串（百分比/fps 全异串）入 MISS 账，非 UI 欠账。
- **§六"实屏复验挂再跑局"挂账至此闭合**；⑰值面批全案收口。

## 七、a1.2.6 对照局（alpha 带收口批，2026-12-07）

稀疏路线下 alpha 带第二代表活跑对照（用户导航：值全循环+键位屏+世界列表+删档确认+多人屏+材质包屏+暂停菜单+退世界保存）。局正常退出 code=0，`entries=839` 对榫。账（`misslog-a126-zh.txt`）：

- **HIT 35 枚**：⑯/⑮批所备 alpha 独有行集中活证——`Select world`/`Delete world...`（绘面+窗题双腿）、`Delete world`（L497）、`Game menu`（L788）、`Saving chunks`（L784）、`Simulating world for a bit`（L785，去 the 变体行）、`Mods and Texture Packs`（值漂移回填行）、`- empty -`、材质包三件、版权行**句号式** `Copyright Mojang Specifications. Do not distribute.` HIT=L19 分代行（§二公司名分代注记再实锤：alpha=Specifications+句号式）。
- **SEG 21 行零新欠**：casing 族全复打 a1.0.15 同形（`Invert mouse`/`Render distance: FAR`/`Graphics: FANCY` 等）；新形仅 `Sneak: LSHIFT`（标签腿典行 L175 在场，值=键名 DNT）。
- **MISS distinct=9 全 DNT**：splash×2、版本水印、`World N (x MB)`、`_`——**UI 英文串零残留**（本局无 F3 长驻，misses 无虚高）。
- `FR=ls charset:inline`：a1.0.15=`js`、a1.2.6=`ls` 两混淆形态注入通路照样命中=H1 行为指纹跨命名形态 alpha 带再实锤；charset inline 与 §二"alpha 带字符表内联"判一致。

**alpha 带收口判决**：静态全扫双代表（a1.0.15/a1.2.6，案卷⑮§二）+活跑双对照（本卷§六系列+本节）均零欠账——**alpha 带收口**，后续带外新串只走裁决账治理不再加测活跑局；交互面六项挂账维持用户手玩批（跨带共用，不阻收口）。

**§七之补·Alpha 稀疏测试收口宣告（2026-12-07，用户拍板"提交后 Alpha 稀疏测试收口"）**：alpha 带稀疏测试路线**整体关闭**——本带活测窗批全部出账（a1.0.15 四跑+复验+终验、a1.2.6 对照），词典 839 行对本带已知 UI 面闭合；下一批不属 alpha 带（挂账=交互面手玩批/amp 带接线批/裁决账带外治理，各按自家批次走）。
