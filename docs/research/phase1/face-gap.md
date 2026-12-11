# 案卷㉚ · 非中文面缺键回补批（gapface，v0.2.1 并入）

> 2026-12-11。用户两裁：①四类缺口全并入 v0.2.1 发版批；②NOKEY 类 Z2 自译入表。
> 审计件：`out/tmp/face_gap_audit.py`（zh 典 947 基准 × 八面典 en 侧差集，逐候选查该面
> 权威梯值分类）→ 全量明细 `out/tmp/face-gap-audit.md`（五节×八面）。

## 一、审计账（八面同构）

每面候选缺行 = SAMEWORD（官方值==en，透传非缺口）+ GAP-VB + GAP-PH + STRENGTH + NOKEY：

| 类 | 枚/面 | 处置 |
|---|---|---|
| STRENGTH | 57 | 梯值(potion.X@1.7.10) + 空格 + `II/III/IV`，zh=失明 II 先例形 |
| GAP-VB | 36 | 前缀族 32 定形复合 + `Failed to connect`(connect.failed@26.4 直补) + `List players`(该面 `List Players` 行同值) + info2 碎片 2（**改判 Z2**，见§三） |
| GAP-PH | 3 | Press E/I = achievement.openInventory.desc@1.11.2 `%1$s`→E/I 回填；deleteWarning 短式 = 该面现行全值行剥尾饰括（GAP_DELW 逐语定形表） |
| NOKEY | 5 | alpha 多人屏族 4 + `Limit Framerate`，Z2 自译（serverNote2 保 TPL 锚点形，⑲教训） |
| SAMEWORD | 0~26 | 不入账（官方同词） |

## 二、前缀族定形取证（实 jar 级，1.1 `%APPDATA%\.betacraft\versions\1.1.jar`）

- `ed.class`（ItemPotion）`d(yq)` javap 实证绘制腿 = `trim(cs.a("potion.prefix.X")) + " " + 名词`
  ——**前缀置首、单空格**；`hl.b(I)` 枚举 32 枚 `potion.prefix.*` 键全在场（与审计 32 枚对榫）。
- 各面梯 `potion.prefix.*` 值=纯形容词（无一名含名词，审计全量明细实证）；名词=该面典
  `Potion` 行现值（fr 无行→梯 `item.potion.name@1.11.2`=`Potion`）。
- 定形裁定：欧五语+ko=前缀+空格+名词（`Beißender Trank`）；ja/th=CJK 粘连剥空格照 zh 先例
  （zh 键差集批注记"名=1.1zh前缀+药水(语序同构)"=`辛辣的药水` 无空格形）。
- 同词复合自动跳：fr `Diffuse Potion`（值 Diffuse==en）等 tv==en 面不入行（gapface.md 跳计
  fr4/de6，其余面 0）。

## 三、改判与复核账（审计分类修正）

- **info2 两碎片 GAP-VB→Z2**：值桥直补=各面现行 `is some buggy early testing going on.`
  行同值（1.9.4 官方 info2 只译 buggy-early 变体），alpha invite-only / very-buggy 变体语义
  丢失。zh 先例=逐变体自译碎片（正在进行一些仅限受邀者的测试。）。八面×2 枚连读拆行自译，
  承接各面 info1 行尾语法。
- **`options.limitFramerate` 全梯无供给实证**：十面（含 en）×全梯级 `gap_precheck3.py` 零命中；
  zh 行注记"梯值=1.7.10官方"与本地不符（本地 1.7.10 zh 实为 `options.framerateLimit`=最大帧率，
  异键名）；1.6.4 jar 无内置 lang、本地无 1.6 assets index → Z2 自译维持，zh 注记该句=带内
  不实陈述，挂 zh 面注记修正账（不改值只改注记，下批顺带）。
- deleteWarning 短式：ko `이(가)` 系格助词变体非尾饰括，保留；ja 官方无尾括，全值即碎片。

## 四、账面与验证

- 入行（`curated:gapface-vb/ph/z2`，`scripts/hardcoded_backfill.py` GAP 表+生成腿）：
  fr **97** / de **95** / es·pt·ru·ja·ko·th 各 **101**。
- 新账面（**class=OK 口径**，AGENTS §7）：zh 947 / zh_TW 890 / **fr 917 / de 918 / es 933 /
  pt 933 / ru 948 / ja 945 / ko 947 / th 934**。
- **口径修正账**：㉙ 收口八语面账面（821~848）实为"总行数含头行"口径——本批剥 gapface 行后
  重建旧盘 OK 数=820/823/832/832/847/844/846/833，八面恰各差 1 全对榫，无行丢失。㉚ 起统一
  OK 口径。
- 通路证据：unifont_pack **134 页/34253 字形不变**（新面文字零新码点）；BUILD-OK；
  ALL-SMOKE-PASS。
- 正确性证据（输出侧）：入行全量=审计明细逐类对榫（gapface.md 逐面计数+异常零条）；
  抽查八面代表行形制正确（gap_spot.py）。**活测挂账**：药水悬停面（STRENGTH/前缀族）、
  alpha 多人公告屏（serverNote/inviteCode 连读面）、deleteWarning 短式面、成就 desc 面——
  可达性低，挂顺带活验，禁静默销账。
