# 案卷㉓ zh_TW 词典统合（对齐 zh_CN 890 面）

> 批次缘起：三 profile 注入面收口后，用户裁定统合批第一步="把 dicts 的 TW 词典先弄好再说其他语言"；其他语优先子集（ru/ja/ko/th 等 8-10 语）与 56 语入库=后续批。

## 一、梯源验实（AGENTS §1 证据行）

| 梯级 | 源 | 键数 | sha1(前12) | 形态 |
|---|---|---|---|---|
| **26.3 主源** | 26.x index34 `minecraft/lang/zh_tw.json` | **8803**（与 zh_cn 同键数） | 6153a238e491 | json |
| 1.11.2 | 合集 index1.11 `zh_tw.lang` | 3038 | b16943c6cf90 | lang（旧索引大小写键=zh_tw.lang，非 .json——探针双后缀修正） |
| 1.9.4 | **补拉** piston-meta 全索引 | 2851 | d1ddbda6e226 | jar 无 zh_TW（13w16a 后 assets 分离）、合集索引=音频子集无 lang 键 |
| 1.7.10 | **补拉** piston-meta 全索引 | 1603 | d2f3c9c340a5 | 同上 |
| 1.5.2 / 1.2.5 / 1.1 | minecraft-client jar `lang/zh_TW.lang` | 1220 / 737 / 720 | 见 twsrc-survey | jar 内置 |

- 补拉凭证=`out/phase2/tw/ladder/*__credential.txt`（version_manifest→assetIndex.url→object sha1 断言→本地件），zh 案 1.9.4 补拉先例同式。
- 1.1 zh_TW=只键桥（同 §4 律，禁译名权威）。
- 旧 jar 语料 en 表大小写坑：1.6.4+ jar 内=`assets/minecraft/lang/en_US.lang`（大写），1.5.2 系=`lang/en_US.lang`——装载候选须双形（自纠⑦）。

## 二、三层法对账（全量账=AGENTS §3 达标）

`out/phase2/tw/tw_unify.py` → `tw-reaudit-report.md`（S1 全 TW 典 674 行分桶：SAME 301/PUNCT 18/DRIFT 129/KEYCHANGE 30/CONFLATE 6/LADDER-DRIFT 58/LADDER-SAME 122/NO-SOURCE 4/SKIP(AMBIG) 6；S2 zh_CN 缺面 216=桥到 10+Z2 206；S3 AMBIG 6 组梯上全有果）。
`out/phase2/tw/tw_apply.py --write` → 新 `dicts/en-zh_TW.tsv` **890 行**（890 对榫 zh_CN 面、零残留）+ `tw-changes.tsv` **823 行级裁决账**。

**教训（自纠⑧）**：tw_apply 非幂等——二次运行读已覆写 tsv 致行序/键污染（"Jump"行 keys 漂移实见）。重跑必先 `git checkout -- dicts/en-zh_TW.tsv` 复原再单次 --write。最终盘=干净单跑。

## 三、裁决账

- **DRIFT(129)→26.3 主源**（键桥值；药水族除外走 CN 映射）。
- **LADDER→只键桥法**（禁值桥盲采）：Far 案实证——TW 1.7.10 renderDistance.far=**遠**（CN 同键=高），梯值不可从简体账照抄；值桥曾把 "Far" 接到 fov.max=高（异键同值 conflate），键桥法根治。
- **药水族=CN 驱动映射 26 行**：CN 面形制（基名=效果名/藥水名、罗马形=名+空格+II）逐行镜像——CN 值→26.3 zh_cn `effect.minecraft.*`/`item.minecraft.potion.effect.*` 同名键→zh_tw 值。TW 现代形=飛濺治療藥水 系（splash_potion.effect.*）。
- **AMBIG 6 组**：deleteWarning=將會永遠消失！（非常久！）（26.3 去「%s」前缀=SEG 值段形）；Normal=普通（难度面主屏，同 CN 裁定系）；Fancy=精緻；Clay=黏土；Cauldron=鍋釜；death.mob/player=%1$s 被 %2$s 殺死了。
- **UNTRANSLATED 15**（z1-stats 账）=potency/enchantment.level 数字族+TNT+genericReason——全 identity/数值面，**无需入行**，账闭。
- **KEYCHANGE(30)/CONFLATE(6)/NO-SOURCE(4)=保留**（⑪ 同式：键漂移面现代值指新 UI）。
- **Z2 206 行构成**：药水前缀全名 29（1.7.10 前缀+藥水，的保留形同 CN）、效果+罗马 54（公式）、OOM 6+1 行重拆（26.3 outOfMemory.message 分段对榫）、casing 大写形 6（FANCY=精緻/FAR=遠/NORMAL=一般/SHORT=近/TINY=最近/FAST=流暢——TW 自身梯值）、Indev 选关钮 15（冒号半角渲染域裁定继承）、版权行分代双形、唱片 13、多人信息段、文件对话框、弹窗族——逐行 `;tw㉓` 标记 + Z2-tw 账在 changes 表。

## 四、代码面（L10n 简繁双形）

- `POTION_ALIAS` 改 `Map<String,String[]>`（alias+后缀随词典字形）；拼接腿喷溅前缀=药水→喷溅型 / 藥水→飛濺。
- 重建 agent jar；**CN 三组烟雾回归全 PASS**（in-20100202/inf-20100327/b1.7.3，TPL-D=PASS 含 喷溅型抗火药水/力量药水 II 原行为零变化）；**SmokeTW 六断言 PASS**（TW-exact/藥水 II/飛濺双形/透传/TPL）。
- 烟雾模板坑补账：Smoke 需 `-Dsmoke.srcjar=<jar>` **且源 jar 上 -cp**（织入类反射解析依赖，缺=NoClassDefFoundError）。

## 五、活测样局（TW 面首两局，窗口=用户实屏圈验中）

| 局 | 账 |
|---|---|
| **b1.7.3**（dict=TW，beta § 面） | entries=890；HIT 21 形（标题菜单/材质包屏/多人信息段全 TW 行）；miss=3：`_`（DNT-field 先例）、版本行（DNT-brand）、**`Do not distribute!`**（见§七挂账） |
| **c0.28_01**（dict=TW，Classic quad 面） | entries=890；织入 `e.l|dev31-quad|draw=a/b`（texToggle=0 同 ㉒§二 判据账）；HIT 16 形（Game menu/生成阶段词族全 TW）；miss=版本行 only **零新键** |

**复验批（2026-12-09，`lang=` 内置表首跑活证）**：三局 b1.7.3×TW、b1.7.3×CN、c0.28_01×TW（premain entries=891，双面补行后）+ 复验中翻案——见 §七挂账①自纠。旧 run1 证据账已存 `misslog-b173-tw-run1.txt`/`misslog-c02801-tw-run1.txt`。终账（三局 code=0 收）：
>
> | 局 | STAT 尾账 | MISS distinct | 判 |
> |---|---|---|---|
> | b173-tw | calls=1.12M / hits=554k / distinct-hit=10 / seg=8030 | 2：版本行（DNT-brand）+ `NP is not in P!`（**splash L100，DNT**） | 零新键；splash 翻案活证=本局随机 splash 换形而独立行不再现 |
> | b173-zh | calls=1.29M / hits=646k / distinct-hit=6 | 2：版本行 + `Hot tamale, hot hot tamale!`（**vanilla splash，DNT**） | 回归无扰动 |
> | c02801-tw | calls=3.2M / hits=1.65M / distinct-hit=18 / seg=95360 | 181：**180 全 `N fps, M chunk updates` 帧变体（DNT）** + 版本行 | 零新键（深游局长跑面） |
>
> 补行回滚后重建 jar=890/890 内置表；下局起 premain 应回 `entries=890`。

## 六、字形覆盖账（用户点名"新版 default.png"勘察）

- **现代 26.x 字体资产**：`textures/font/ascii.png`（=default.png 改名，810B 仅拉丁）+ `accented.png` + `nonlatin_european.png` + `ascii_sga.png`；`font/uniform.json`→`include/unifont.json`（**空 providers=启动器运行时注入 unifont**，jar 内无 png）——**现代无可采 CJK 图集**。
- **1.12.2 jar**=unicode_page_XX 全量 222 页，**与现页集逐页同**（同源，无供给增量）。
- **TW 码点账**：词典 target 列非 ASCII 码点 834，**页级零缺口**；~~格级缺字 9~~——**自纠⑩（2026-12-09 发版批）：缺字 9 账=扫描腿误报，实为格级零缺口**。逐格像素对榫（`out/tmp/missing8_probe.py` 可复跑，输出存档于下）：©=34px(page00)、…=6px(20)、。=8px(30)、三=39px、且=62px(4E)、永=47px(6C)、耕=84px(80)、！=24px、？=18px(FF)——**9/9 全 PRESENT**。误因=扫描腿只查 unicode_page 带未含 page00 CP437 带+页名/格坐标口径出入，修正轮仍未剔净；教训入账：**覆盖账必须逐格 getdata 非零断言，禁以"页在场≈字在场"或目录级比对代格级**。
- **ascii.png vs default.png 差异账（用户观察，©例）**：现代 26.x `textures/font/ascii.png` 系**重绘形**（非 default.png 改名同字节）——era 口径下本仓供给=default.png CP437 形（8×8，©=19px）+1.1 页集 16px 形（©=34px），⑱ 已活屏定 © 走页集腿。发版双层案（1.1 主层+unifont 兜底）中兜底腿**只作未来语面保险**，不覆盖既有 era 形。
- 处置=**Unifont 批降级**：双语面（zh_CN+zh_TW）无补页需求（格级零缺口），unifont 兜底腿仅挂其他语批（ru/ja/ko/th 8-10 语）勘察；Deferred 定性不变、触发条件改=新语面实测缺口。

## 七、挂账

1. **`Do not distribute!` 独立行=改判 splash 族 DNT，销账（自纠⑨）**——原判"标题屏版权第二行段"系归属误判：复验局 b1.7.3×TW splash 换为 `NP is not in P!`（MISS 129096=版权行 64548 的 2× 同签名）而独立行消失=逐局随机化对照组；实 jar 对榫 `title/splashes.txt`（b1.7.3，226 条）L135=`Do not distribute!`、L100=`NP is not in P!` 双双在场。**Z3b splash 全族 DNT 既有政策覆盖→补行违反政策已回滚（891→890 双面）**，run1 MISS=正常 splash 未译面，非词典缺口。教训入账：misslog 计数签名（2×=阴影双绘）只证绘点类型，**串归属必须对 jar 资源/字节码实榫后才可定"版权段"类结构性归属**（AGENTS §1/§2 再犯账）。
2. **TW 实屏圈**——复验批三窗口在场（b1.7.3×TW/CN + c0.28_01×TW），待用户圈繁体字形质量+缺字 9 字上屏面。
3. ~~缺字 9 字补页=Unifont 批~~——**销账（自纠⑩）**：逐格验实 9/9 在场，双语面格级零缺口；unifont 兜底腿改挂其他语批保险（见§六）。
4. 其他语优先子集（ru/ja/ko/th 等 8-10 语）=下批；56 语入库政策之后再说（用户原话）。
5. 唱片 14 面（⑲ 账）仍挂。

## 八、收口口径

词典 890 对榫 + 全量对账账目（report+changes 823 行）+ 烟雾（CN 回归+TW 专断）+ 活测样局两枚零新键=**㉓ 批账面收口**；实屏圈+挂账①裁决=收口尾款。
