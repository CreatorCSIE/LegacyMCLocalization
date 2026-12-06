# 案卷⑬ 扩版批：静态补带 38 卷 + Beta 代表带活跑五连（Phase 1 · 扩版）

> 判决对象：扩版执行序列前两阶——① 全 Beta 带 verscan 静态补带（38 枚，一版一卷落 `docs/compatibility/verscan/`）；② 代表带活跑批（b1.0 / b1.2 / b1.5 / b1.8 / b1.9-pre4-1434 五枚，用户实屏验收全收口）。
> 批状态：**完成（2026-12-06）**。
> 数据源纪律：`indexes/version-index.md` 唯一清单；jar 语料 `%APPDATA%\.betacraft\versions`；复跑 `python scripts/verscan_font.py <versionId>`。

## 一、静态补带判决（38/38 卷）

**总判**：全 Beta 带 38 版 FontRenderer 形状矩阵逐卷落账，**38/38 均为 §(167) beta-§ 带、置信 A**（原始 jar SHA 对榫 + javap 直接反汇编）；绘制入口/字宽/§ 锚形状与案卷①基线（b1.0/b1.5_01/b1.7.3/pre 系）同型——扩版核心风险不在绘制面形状，在**字形层槽容量与字符表供给面**（分带见下）。

FR 实名分带登记（同族共字母，重映射只发生在换代点）：

| 带 | FR | 覆盖卷 |
|---|---|---|
| b1.0 系 | `mi` | b1.0_01、b1.0.2-0841 |
| b1.1 系 | `mj` | b1.1-1245、b1.1-1255、b1.1_01、b1.1_02 |
| b1.2 系 | `nh` | b1.2、b1.2_01、b1.2_02 |
| b1.3 系 | `oi`/`ok` | b1.3-1713/1733/1750、b1.3_01（oi）、b1.3_01-pcg（ok） |
| b1.4 系 | `ox` | b1.4-1507、b1.4-1634、b1.4_01 |
| b1.5 系 | `rf` | b1.5 |
| b1.6 系 | `se` | b1.6、b1.6.1~b1.6.6 |
| b1.7 系 | `sj` | b1.7、b1.7.2、b1.7_01 |
| b1.8 系 | `kg`/`kh` | b1.8-pre×2（kg）、b1.8、b1.8.1、b1.8-pre2×2（kh） |
| b1.9-pre3/4 | `ls`/`mc` | b1.9-pre3-1350（ls）、b1.9-pre4-1415/1434（mc） |

### 特殊发现（分带判据）

1. **内联字符表族 = b1.0 / b1.0_01 / b1.0.2-0841**：无独立 font.txt 资源、字符表以 ldc 内联字面量存在于 FR 构造腿——字形层注入须走内联捕获分支（§二修复链①）。b1.1 起恢复独立字符表类。
2. **drawSplitString 时间线**：b1.0~b1.4_01 **无**；b1.4-1507/b1.4-1634 **有但无 getLineHeight**；b1.5 起 **有+getLineHeight**。split 钩腿必须版本门控——agent 形状分析对无 split 版自动降级（活跑五局 `split=a`/缺省账面实证，见 §三）。
3. **b1.1 系缺陷带**：字符表类在场但 jar 内 **font.txt 资源缺失**（官方原版即文字不可见缺陷）。本批未活跑 b1.1 系，字形层 res jar 的 bootclasspath 供给面能否吸收该缺口=挂账（§六）。
4. **b1.2_02-20110517 = 可读名 artifact**：FR=`net.minecraft.client.gui.Font`（非混淆字母名）——形状指纹按 `[I` 类型+`sipush 256;newarray`+ldc 模式锚命中、禁类字母锚纪律再次兑现。该件活跑未验（代表带取 b1.2=`nh` 混淆件）。
5. **lang 面分代**：b1.0~b1.3 仅 `en_US.lang` 1 枚；b1.4 起 `en_US+stats_US` 2 枚（成就串 lang 化自 b1.4 入场，与案卷⑫ pre6 成就迁出面构成完整生命周期）。

## 二、代表带活跑五连（用户实屏全收口）

| 局 | FR 织入账面 | misslog STAT（hits/misses·distinct） | 结论 |
|---|---|---|---|
| b1.0 | `mi`·inline 表捕获后 `charset:inline` | 157696/118758·25/17 | 修复链 §三全生效，收口 |
| b1.2 | `nh`·`profile=beta-§` | 370774/239664·11/7 | 收口 |
| b1.5 | `rf`·`profile=beta-§` | 468922/247060·44/30 | 收口（Crafting 改判面实屏复验） |
| b1.8 | `kh`·`profile=beta-§` | 77699/61463·38/66 | 收口（死亡屏 `Game over!` 分代实锤） |
| b1.9-pre4-1434 | `mc`·`profile=beta-§`·`charset:vc.a`·`split=a` | 4960919/136457·213/28 | 收口（唱片机面新收，见 §四） |

- 五局 FR 实名/字符表类/split 判定与 verscan 卷面**逐项对榫**（b1.0 局初验不对榫=内联表缺口，即 §三修复链缘起）。
- 版本 id 教训：AtticCLI 版本 id 须用 betacraft 清单全名（`b1.9-pre4-1434`，非 `pre4-1434`）；启动前探测 `.info` 404 可免夭折。

## 三、字形层修复链（b1.0 局缘起，全带通用）

1. **内联字符表捕获**：FrTransformer CoreScan 新增 ldc 内联表识别（特征=表串以 `" !\"#$"` 开头且含 `"0123456789:;<=>?@"` 序列）→ `FrInfo.charsetInline`；`glyphReady` 门放宽为 charsetName/charsetInline 任一非空；GlyphEngine 侧 `FrState.charset()` 统一取值入口。早期 Beta 带字形层不再静默降级。
2. **ch>0xFF 表腿门**：core()/widthOf() 的 indexOf 表腿仅 `ch<=0xFF` 才走——防非 BMP/乱码字符命中表外假位（`…`→Γ 钩根因）。配套词典纪律：省略号统一三点式 `...`（原版 `...` 即三 ASCII 点=官方形态）。
3. **CJK 阴影结案（1.5.2 官方对齐定案）**：取证 1.5.2 FR（awv）反汇编=自研引擎几何逐式复刻（7.99/w/2/15.98/0.02/adv/2+1 全同）；boolean 形参=italic 非阴影；bidi 0.5 平移与中文无关；**1.5.2 官方阴影遍 CJK quad 与主体同位（被覆盖=无可见阴影）**。最终实现：CJK 阴影遍同位+0.5 单位半影补偿（用户拍板，实屏观感右下约 1px=验收）；ASCII 阴影走原版烘焙列表不变。中途试错（立即模式、6.99 收底）均已回滚。
4. **© 走 unifont 页**（页 0 已加载）；版权行分代双形态 curated（b1.0/b1.7.3=句号式、pre6 起=叹号式，zh 同值）。

## 四、词典改判账（774 → **784** 行）

本批新增/改判行（en→zh，权威=26.x 主源→回退梯）：

| 行 | 判决依据 |
|---|---|
| Copyright… distribute. → © Mojang AB 请勿二次分发！（句号式新行） | b1.0/b1.7.3 硬编码分代实锤 |
| Mods and Texture Packs → 材质包 | 本带术语（现代"外观"不采） |
| Delete world / Delete world... → 删除世界(…) | b1.0 实见 |
| Limit Framerate → 限制帧率 | 26.x options 族对榫 |
| 'X' will be lost forever! (A long time!) → 短式 | SEG 规则2 值段实见 |
| Crafting → 合成 | 26.x `container.crafting` 权威（b1.5 串=合成网格标签；方块名 Crafting Table→工作台另行为独立键） |
| Switching/Generating/Loading level → 转接/生成/加载世界中 | 旧译"关卡"改判；梯=1.7.10（=1.5.2 系）/1.11.2 |
| Title menu → 标题屏幕 | 26.x `deathScreen.titleScreen` 权威（初钉"标题菜单"经梯裁改判） |
| Press 'I' to open your inventory. → 按"I"来打开你的物品栏 | beta 代 I 式形态，值桥同键（案卷⑫ E 式姊妹行） |
| Now playing → 正在播放 | 26.x `record.nowPlaying=正在播放：%s`（值桥）；SEG 规则1 前缀标签锚定，一行覆盖全 11 碟；半角冒号系 SEG 机制保留原分隔符（`Game Mode:` 先例同） |
| Enchant → 附魔 | pre6 回归局新收：附魔屏标题硬编码（jar lang 零 container 键），前局实锤 `MISS\|1619\|Enchant`；权威=26.x `container.enchant=附魔` 值桥（见 §七） |

死亡屏分代实锤：b1.8 标题=`Game over!`（qg 类字面量，HIT 已译）；`You died!` 系 b1.9-pre2 起（既有行覆）。`Score: &e` 字面量=beta 原版历史 bug（`&` 非 `§`），忠实保留不修。

## 五、Phase 2 挂账

| 项 | 状态 |
|---|---|
| `Need to craft and place a ` + 动态名（requires 前缀面，qg 类实锤） | **已翻案（案卷⑭§二）**：该字面量四枚 beta jar 全扫不存在；requires 真身=lang 模板键 `achievement.requires`，绘制腿=drawSplitString 已钩，Requires 复合串历局 misslog 有出场（本卷"从未出现"系单局误查，更正） |
| Limit Framerate: OFF 值联动面 | **已销账（案卷⑭§五）**：label 行扩版批已入典，SEG 规则1b 值半键同译兜住 |
| 单字母键名族（A/D/F/SPACE/LSHIFT） | 键名面 DNT 待 Phase 2 |
| splash 文本 / 版本串 | DNT 定案维持 |
| 唱片名 `C418 - *`（含 `§7` 前导变体） | **忠实透传定案**：官方 zh 从未译唱片名（1.5.2 zh 仅 `item.record.name=音乐唱片`；26.x `jukebox_song.*` 歌名原样保留英文） |
| `Requires 'X'` / postfix / 格式化键名面 | 案卷⑩⑫归口维持（translate 腿） |

## 六、欠账

| 项 | 状态 |
|---|---|
| b1.1 系 font.txt 资源缺失缺陷带 | **供给面已落地（案卷⑭§一：res jar 补 b1.1_01 官方 font.txt，遮蔽三方实证安全）**；活跑未验挂账 |
| b1.2_02-20110517 可读名 artifact | 活跑未验（形状指纹自动命中预期） |
| pre2 药水实屏 | 挂 MCWorldAgent give 通道（案卷⑫旧账） |
| 字面全量机械铺开 | 扩版序列第三阶，Phase 2 之后 |

## 七、pre6 回归局（784 行，2026-12-06 收口）

Enchant 行入典后重拉 pre6 回归局（run3 旧账面已备份 `*-run3.bak`），账面全对榫 verscan 卷面：`entries=784` · `FR|mf|profile=beta-§` · `split=a` · `charset:vf.a` · `glyph-bind=mf`，exit 0 正常关窗。

| 面 | 证据 | 判决 |
|---|---|---|
| Enchant 新行 | misslog `HIT\|269\|Enchant`（附魔屏标题，硬编码面） | 实锤收口（§四新行生效） |
| 字形层修复链回归 | 用户实屏验收：CJK 阴影=右下约 1px 半影（同 b1.8/pre4 定案观感）、省略号/乱码面无 Γ 钩（ch>0xFF 表腿门）、run3 旧面（暂停菜单 / Press 'E' / 保存世界中）复验全过 | 全过 |
| STAT | calls=1267706 · hits=623287 · distinct-hit=166 · distinct-miss=18 · seg=0 | MISS 18 全系已知 DNT（splash×2、版本串、世界名+时间戳×7、截图文件名、唱片 `C418-*`×5 含 `§7` 前导变体）——零新增待译面 |
| Requires 混排面 | seg=0，`Requires 'X'` 复合串本局仍未出场 | 与 §五挂账一致（成就 tooltip 疑有未钩绘制入口）；混排/护栏裁决顺延至成就面开工 |
| 唱片面 | 本局未放碟（Now playing 面未出场）；`C418-*` 透传于物品栏/手持面复验 | 忠实透传定案维持 |

**判决**：pre6 修复链 + Enchant 新行回归局**用户实屏验收通过（2026-12-06）**，扩版批全链收口。
