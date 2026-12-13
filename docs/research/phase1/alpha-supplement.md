# 案卷⑲ Alpha 补验收批（a1.0.5 / a1.0.12 / a1.0.14 · 早期 Alpha amp 带确认 · 词典 842→852）

> 触发=用户点名补验收（2026-12-08）：Alpha 带收口（⑰§七）后遗留三版；重点=12/14 疑似缺口、05 infdev 键偏多面。
> 带口径=姊妹仓 version-index 原始件行（AGENTS.md 戒律，非目录扫描）；`a1.0.5-2133`/`a1.0.8` 系 mod 还原件不作事实依据。

## 一、静态带图（ScanJar 全 Alpha 面，本批核心发现）

**Alpha era 横跨两个渲染带**——⑰ 收口时未显式分带，本批补账：

| 带 | 版本段 | FR 混淆名链（全 glyphReady=true） |
|---|---|---|
| **amp(&)** | a1.0.1_01~a1.0.9 | em（01/02/03 同件名）→ eo（04）→ id（05-2149）→ ie（05_01）→ iu（06）→ iw（07）→ iy（08_01）→ iz（09） |
| **§(167)** | a1.0.10~a1.0.17 | jd（10）→ jl（11）→ jm（12）→ jn（13）→ jp（14）→ js（15）→ jt（16）→ kb（17） |

- **边界=a1.0.9→a1.0.10**（2010-07-21→22）。
- 判决衔接：⑰ § 带收口（代表 a1.0.15=js/a1.2.6=ls）覆盖 a1.0.10+；**早期 Alpha（a1.0.1~09）落 ⑱ amp Adapter 路**——两收口在边界咬合，无冲突，但"era≠band"教训入账（§五）。
- 小坑：PS foreach 循环连跑 ScanJar 时 07/08 stdout 竞态空输出，单跑复核正常（07=iw amp）——循环批量 java 输出需逐条复核再入账。

## 二、三局活跑账（misslog 全量，无异常无 fatal）

### a1.0.12（FR=jm|beta-§，charset:inline，uploader:eo.a 绑定）
- STAT calls=1.62M / HIT 15 / SEG 10 / distinct-miss **15**。
- 缺口命中=**多人屏邀请码面**（用户预判成立）：
  | 串 | 裁决 |
  |---|---|
  | `If you've received an invite code, enter the code below:` | **入典**（110504 活证，Z2 自译，auth26 桥空=era 专属） |
  | `is some invite-only testing going on.` | **入典**（info1 HIT 行的续行，同族样式对齐 beta `is some buggy early testing going on.`→正在进行一些早期测试。） |
  | `Public (and buggy) testing is coming in a few weeks or so.` | **入典**（同上续账） |
  | `missingno` ×42308 | DNT-splash——**cs=GuiMainMenu 实锤**（javap：`ldc "missingno"→putfield l` + splashes.txt 加载腿在场，splash 默认值） |
  | `_` ×54708 | DNT——**bq=RenderPlayer 实锤**（javap：`df.g` 用户名阴影+主体双绘=名牌腿，用户名面永不译） |
  | Free/Allocated memory ×5、World N ×5 | DNT-debug / 漂移保护（既有政策） |

### a1.0.14-1659（FR=jp|beta-§，uploader:eq.a 绑定）
- STAT calls=487K / HIT 12 / SEG 11 / distinct-miss **10**。
- 缺口命中=**MP 服务器公告面**：
  | 串 | 裁决 |
  |---|---|
  | `is some very buggy early testing going on.` | **入典**（14 版变体，与 beta/12 版同族不同文） |
  | `The server is almost never running, but if you want to` | **入典**（DoctorBoom 公告行 1） |
  | `try to connect, enter "DoctorBoom" below:` | **TPL 模板行**（用户复核纠偏：`DoctorBoom`=fs 类随机组合词表单例（Doctor+Boom），禁钉死——改锚点模板 `try to connect, enter "%1$s" below:`，捕获 miss=透传=服名面 DNT 天然成立；烟雾 TPL-服名透传×2+断尾保护×2 全过） |
  | `Free dental!` | DNT-splash |
  | `_`、memory 角标 ×5 | DNT（同 12 局） |
- **唱片面未达**（挂账 §四②，**2026-12-13 验收销**）：`Now playing: ` 系 G 候选（lf 类）但本局未放唱片，14 新增内容面（jukebox/唱片名 13/Cat）未活验。

### a1.0.5-2149（**FR=id|profile=infdev-&**——amp 带跨代首局）
- STAT calls=302K / HIT 24 / SEG 11 / distinct-miss **14**。全程无异常。
- **⑱ Adapter 跨代适用性活证**：amp 联合门控织成（charset:amp-direct），infdev 键面 HIT 全活=Game menu/Back to game/Saving level../Generating level/Building terrain/Crafting/Saving chunks/Simulating world for a bit/删档确认框族/- empty -；SEG 前缀腿 `'World4' will be lost forever!` 活证；MP 连服腿在场（`Player count: 1`）。
- **新形制数据点**：a1.0.5 FR **有游戏原生上传腿**（`uploader:dy.a` 绑定活证）——infdev=ctor 无上传腿恒 selfUpload，早期 alpha=amp 带+上传腿混合形制；Adapter 两形制通吃（CtorBinder 自然分派，零改动）。
- 裁决：
  | 串 | 裁决 |
  |---|---|
  | `Save and quit to title..` | **入典**（双点 era 变体，zh 同 L793 `保存并退回到标题屏幕`，点式归一照 `Saving level..`→保存世界中 先例） |
  | `Minecraft Alpha v1.0.5` | DNT-brand/version——**全史先例核账**：misslog 全史该系（含 fps 变体族）从未入典，版本标识行保原文 |
  | `150% hyperbole!`/`l33t!` | DNT-splash |
  | memory 角标 ×5、World N ×5 | DNT（既有政策） |

## 三、ldc 补扫账（三版不在 ⑮ BAND 面）

- `ldc_scan.py a1.0.5-2149 a1.0.12 a1.0.14-1659`：unparsed=0；G 候选 175/28/52；`ldc_agg` 全史对榫 **LIVE=10 全 splash**（DNT 既有政策覆盖），fresh=244=未活跑面静态候选，活跑三局后按上表出账。
- `fs` 族词表（Boom/Horse/Lime/Thorns…，部分有 26.x 值桥）=三局 MISS 零出场=未上屏，维持 CAND 静态账不加测（G 锚=近侧标记律）。

## 三之补：复验局账（同日三局，用户导航）

- **a1.0.12**（entries=849）：新 3 行 **HIT ×21802 全活验**（invite-code/invite-only/Public-and-buggy）；MISS 17 全既有 DNT 族（+`Minecraft Alpha v1.0.12` 版本行同案）。
- **a1.0.14-1659**（entries=849）：**TPL 活验实锤**——本局随机服名=`SheepPeople`（≠DoctorBoom），模板行捕获透传 ×37881（`L10N|TPL|37881|try to connect, enter "SheepPeople" below:`）=钉死纠偏的上屏正确性证明；`is some very buggy...`/`The server is almost never running...` **HIT ×37881 活验**。新面孔裁决：`#`/`#_` 族=连服进度条字符画（DNT 漂移族，beta F3 教训同型）；`Cow Tools!`/`The bee's knees!`=splash DNT；`Connection timed out: connect`=**入典 `无法连接至服务器`**（用户三轮复核终判，本批自纠 3；裁决链：初判 `连接超时：connect` 混排不妥→改判 `连接超时` 踩**面归属错链**（disconnect.*=已连接后断开面≠本串建连失败面）→撤行 DNT→梯级取证（1.2.5/1.5.2 `connect.failed`=无法连接至服务器，与 26.x 同文互证）后终判=**翻译+26.x 权威锚**，面归属=无法连接面）。**connect 系批量入典（用户令"基本全入"）**：ldc 全史在场性核账=alpha 三连（`Connecting to the server...`/`Logging in...`/`Failed to connect to the server`）已在典 L107-109；补入 **`Failed to connect`**（c0.30 短式，同 connect.failed 值）+ **`Connecting to`**（b1.x/RC 前缀拼接形 `Connecting to `+host——SEG 词界腿取**无尾空格形**，尾空格形会被 findBounded 字母数字界拒配，本批机制账）；现代专属 p2p/transfer/reconfig 族=注入面永不出现，不入典。词典 849→**852**。
- **a1.0.5-2149**（entries=850）：`Save and quit to title..` **HIT ×120 活验**（暂停菜单面补销）；`20 GOTO 10!`/`Representing Edsbyn!`=splash DNT；余 MISS 全既有族。

## 四、挂账

1. ~~新 7 行 HIT 活验~~ **复验三局全销**（12 局 ×21802 / 14 局 ×37881+TPL / 05 局 ×120，见§三之补）。
2. **a1.0.14 唱片面**（`Now playing: ` + 唱片名）未达——用户方便时补一局：放唱片看 HUD。**（2026-12-13 用户验收通过，销账：SEG 前缀面+唱片名忠实透传实屏已验，⑲ 系账同步清）****（2026-12-13 用户验收通过，销账：SEG 前缀面+唱片名忠实透传实屏已验，⑲ 系账同步清）**
3. a1.0.6_01/06_03/13_13 等带内件未逐扫（带图已在代表点闭合，带外新串只走裁决账——⑱ 同律）。
4. （可选）inf-20100630-1835 补一局进世界开暂停菜单=新行 `Save and quit to title..` HIT 复验+0630 带尾游戏内面补账（⑱§八导航深度欠账销）。

## 五、输出侧验证（§5 戒律：这批错了什么）

- **⑰ 收口叙事的带盲区**：alpha 带收口以 a1.0.15/a1.2.6 为代表，隐含"alpha=§ 带"，早期 alpha（a1.0.1~09）实为 amp 带——**era≠band，收口宣告必须带内分带映射**。本批由用户点名才暴露，非自纠。
- **DoctorBoom 单例钉死案（用户复核纠偏，本批自纠 1）**：初判把含运行时随机组合名的整串入典=永不复现死行——随机名族（fs 词表 Doctor/Boom/Horse/Lime… 两两组合）应走 **TPL 锚点模板+捕获透传**（⑭ 机制现成）。教训入纪律：**入典前先核串的运行时组装来源**（ldc src 类词表形态=组合名信号，本批 fs 族其实已在 G 候选面预警）。
- **`Save and quit to title..` 缺面=⑱带尾局漏测实锤（用户点名，本批自纠 2）**：ldc 补扫 `inf-20100630-1835` 证该串**带内已在场**（bm 类，GUI 族；0327 同腿=`Quit game`→0630 改串=带内按钮字符串漂移），但 ⑱§八带尾局导航止于主菜单/选项/世界列表（HIT 12 无 Game menu 族），**串未上屏→misslog 无账**——"零新欠"判决在可达面内成立，但带尾局导航深度未覆盖暂停菜单面=通路证据≠正确性证据活例。05 局 MISS 1584 活证+入典=本面补销；0630 局补测暂停菜单 HIT 新行=可选复验（§四④）。
- 12/14 缺口预判成立（MP 面 6 行），但 `missingno`/`_` 两枚虚警候选经 javap 类归属实锤归 DNT——静态启发桶（DNT:internal-id）与活跑上屏（42K/54K calls）冲突时，**类腿取证定案**，不靠桶名硬判。
- 通路证据：三局织入全成、无 fatal/AIOOBE；正确性证据=HIT 面实屏（用户导航）+新行 exact-match 机制账。
