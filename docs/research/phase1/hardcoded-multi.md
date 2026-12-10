# 案卷㉗ · 硬编码轨多语补齐批（v0.2.0 主腿，2026-12-11）

## 一、裁决账（用户定案）

- ko 局"缺翻译键"点名 → 判决=结构缺口（硬编码字节码轨×多语零覆盖，㉖§八）；
  用户裁：**先修七语硬编码轨，下一版=v0.2.0**（非 0.1.3——补齐体量=minor）。
- 复验范围=ko 单局收口（用户选）。

## 二、机制（生成=`python scripts/hardcoded_backfill.py`，幂等可复跑）

zh 典 114 行 `hardcoded:` curated 行（⑩⑫⑬⑯⑰⑱⑲⑳㉑㉒建）为源账，双腿补齐：

1. **值桥腿**（38 行/语）：
   - 注记键锚：正则抽 `xx.yy` 键名（**修正**：尾 `\b` 对紧邻 CJK 失配——
     `title.credits官方译`/`menu.returnToGame官方值` 类全漏，去尾界后命中）；
     候选键在 zh 梯有值即锚（zh 值==目标=硬锚，否则软锚带报告复核）。
   - en 值探针兜底：era 串在旧级 jar lang（1.5.2→1.2.5→1.1）反查键名
     （`Item selection`→container.creative、`FAR`→options.renderDistance.far 等）；
     **probe 锚取同代际级以下值**（era 键现代语义漂移门：container.creative 26.4=
     "创意库存"面，取 1.5.2 级=时代形）。
   - 假门：无值/含换行/长度假门（整段消息误配碎片行）/占位符假门（
     `record.nowPlaying` 含 %s 误配 `Now playing` 碎片面）→ 拒入 Z2。
   - 人工钉锚表：`NORMAL`→options.renderDistance.normal（probe 误配 mapType）、
     句号式版权/双点式退题=同键 era 变体。
2. **Z2 自译腿**（76 行/语）：无梯键 era 专有名——弹窗族按 **26.4 官方 message
   逐段取句+beta 预分行连读重拆**（浏览器段官方已删=自译连读，zh ⑯ 同制）；
   Indev 复合钮行=标签+值组合表（`: ` 分隔符照 zh 先例保形）；阶段串双点 era 形照
   `Save level..` 惯例。行注记 `curated:hardcoded-z2,案卷㉗]`。
3. **派生特例**：`Copyright Mojang Specifications…`=各语 title.credits 官方值
   公司名替换（zh 先例同制）；era-drift `Gasp!`（全梯无时代值=纯自译）**8 面回填含
   zh**（zh 典 890→**891**；ko=헉! fr=Ouah ! de=Keuchen! es=¡Vaya! pt=Uau!
   ru=Ох! ja=ハッ！）。

## 三、账面

| 语 | 硬编码行 | entries（补齐前→后） |
|---|---|---|
| fr_FR | 115 | 642→**757** |
| de_DE | 115 | 644→**759** |
| es_ES | 115 | 654→**769** |
| pt_BR | 115 | 655→**770** |
| ru_RU | 115 | 670→**785** |
| ja_JP | 115 | 667→**782** |
| ko_KR | 115 | 668→**783** |

- 计数账（hc-backfill.md）：值桥=266 Z2=532 UNTRA=0；残余"待译 1"=SPEC 账面噪声
  （实际由派生特例入行）。
- 幂等门：MARKS 行先剥后写；同 en 值旧行去重（curated 覆盖派生面）。
- 码点并集 129→**130 页**；unifont 重打包 **133 页/33997 字形** ink-check PASS；
  jar 775KB/134 font entries；烟雾四组 ALL-SMOKE-PASS。

## 四、活测复验（ko 单局，b1.7.3，entries=783 对榫，code=0）

- **硬编码轨实弹 HIT 全列**：`Crafting`/`Saving chunks`/`Saving level..`/`Game menu`/
  `Back to game`/`Save and quit to title`/`Simulating world for a bit`/版权行（句号式）/
  `Are you sure you want to delete this world?`；成就 toast 链 `Achievement get!`/
  `Getting Wood`/`Taken!`/`Taking Inventory` 全活（`Gasp!` 零 MISS=era 行在场生效）。
- MISS 面全落已知挂账（零新键）：打字机前缀族+韩文碎片（多语 TPL 未建，§五）、
  deleteWarning=PH 行不加载（㉖§七）、世界列表复合行（SEG 面）、splash/brand/DNT。
- skin TLS 栈=旧 Java 已知噪声（skin64 兜底成功）。

## 五、挂账（禁静默销账）

- 多语 TPL/碎片行（成就 toast 打字机+drawSplitString 折行）——zh=⑭ 引擎，
  多语行未建；v0.2.x 裁决批。
- AMBIG 19 组/PH 3 键（㉖§七）续挂；ru/ja 材质包页实屏（㉖§六）续挂。
- 六语（除 ko）硬编码轨面=账面推定+ko 单局实证，其余语顺带下批活测销。
- Z2 自译质量=模型自译（`curated:hardcoded-z2` 全标可审），母语者复核挂长期账。
