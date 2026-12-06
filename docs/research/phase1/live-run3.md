# 案卷⑫ run3+rc1 活跑批：重裁面实屏收口 + 成就 desc 格式化面 + 版权行（Phase 1 · 活跑批）

> 判决对象：案卷⑩欠账"run3 实屏复验"（暂停菜单 4 行+幂等）、案卷⑪"200 行重裁实屏"、⑩挂账"1.0.0-rc1 活跑"三案一次性收口。
> 批状态：**完成（2026-12-06）**；pre2 药水实屏仍挂。
> 工具链：同案卷⑩（run-live.ps1 b1.9-pre6，词典=复审批后 772 行版）。

## 一、实屏复验结果（用户复核完毕）

- run2 欠账四项全过：暂停菜单（回到游戏 / **保存并退回到标题屏幕** / 游戏菜单）、退世界 loading **保存世界中**（L779 新值）、幂等复验（重复开关屏无译文误记 MISS）。
- 复审批重裁面抽查全过：物品栏/台阶系/下界系/标点族（成就屏 打开物品栏/完成/已得到! 正常）。
- 唯一实见缺口：**成就 tooltip 描述行 `Press 'E' to open your inventory.` 未译**（标题行正常）。

## 二、成就 desc 面判决（本批核心发现）

miss-log 129 distinct 定性后，真缺口仅 1 行，其余全落已知 DNT 族。缺口溯源三层：

1. **pre6 成就键整体迁出 en_US.lang**：jar `lang/en_US.lang`（873 键）**零 achievement.\* 键**——成就面串在 sidecar `lang/stats_US.lang`（106 行）。⑨卷"stats_US 缺口 0/71"系 b1.7.3 代结论，pre6 面需独立对账（本批补扫：差集=1 真行）。
2. **键名先格式化再过 translate**：lang 原式 `Press '%1$s' to open your inventory.`（词典 L628 已覆盖原式），但运行时 translate 实收**格式化后**的 `Press 'E' to open your inventory.`（默认键 E）——值桥天然只覆默认绑位面；改绑即脱钩，通用解=Phase 2 translate 腿（与 `Requires 'X'`、pre3 postfix 同族归口）。
3. 落地：curated 1 行 `Press 'E' to open your inventory.→按“E”来打开你的物品栏`（词典 772→**773**）；本行未实屏复验（需再开一局，见§四）。

**同批 DNT 复确认**：`Age of Wonders is better!`=标题屏喷泉字（splashes.txt 在场实锤，非成就 desc——字节码全 jar 扫描零命中）；Getting Wood toast 打字机 substring 族；`Requires 'X'` 5 枚（Phase 2）；按键名/世界名/唱片名/版本串/调试数值面（历次定案）。

## 三、账面

- 词典 773 行（OK 面），完整性过（无 BOM/CR、四列齐）；零代码改动，无需重建 jar（词典运行期加载）。
- run2 miss-log/stdout 已备份 `*-run2.bak`；run3 misslog 129 distinct（vs run2 114——增量全为 Press 'E' 族换行/打字机 substring 与 splash 面，真缺口不增）。

## 四、rc1 局（1.0.0-rc1，本批续）

- **跨代绑定第三代活证**：`L10N|FR|mf|profile=beta-§|...` + `glyph-bind=mf` 在 rc1 全自动命中（形状指纹与 ④ 卷预测对榫），零崩溃。H1/字形层命题= b1.7.3→b1.9-pre6→1.0.0-rc1 三证。jar 系本批首下（AtticCLI 缓存 miss→全件下载完成，后续复跑零下载）。
- **`Press 'E'` 行实屏复验 HIT**（含尾空格变体，trim 腿吸收）——§二 curated 收口。
- 重裁面 1.0 代抽查全过（用户实见：其他没见缺口）。MISS 122 distinct 定性：真缺口仅版权行 1 条。
- **新收 curated：`Copyright Mojang AB. Do not distribute!`→© Mojang AB 请勿二次分发！**（词典 773→**774**）。溯源：历局 MISS 均在、走 translate 可典覆。初判"全梯零对榫=从未 lang 化"**有误**——只扫了回退梯五代漏了主源；用户复核指出后查实 **26.3 已 lang 化：`title.credits`**（en 同串，zh=© Mojang AB 请勿二次分发！），译名按权威=26.3 官方值落表。教训：**"从未 lang 化"判定必须含主源全值扫**（该键名 title.credits 与 legacy 面串名不同，键桥不可达，值桥全扫才可见）。
- **`Requires 'X'` 面复证**（rc1 实见 Benchmarking/Getting Wood/Hot Topic）——用户拍板**维持 Phase 2 translate 腿归口**，SEG 枚举法（逐句式创可贴，postfix 倒装面救不了）不采。
- 其余 MISS=DNT 族复确认：splash 文本（Heaps of hits on YouTube! 等，splashes.txt 实锤）、版本串（Minecraft RC1）、世界名/时间戳、打字机 substring、按键名、调试数值。

## 五、欠账

| 项 | 状态 |
|---|---|
| pre2 药水实屏 | 挂 MCWorldAgent give 通道 |
| `Requires 'X'`/postfix/格式化键名面 | Phase 2 translate 腿归口（用户复确认） |
| 版权行实屏复验 | 挂下局顺带（词典行已收，零代码） |
