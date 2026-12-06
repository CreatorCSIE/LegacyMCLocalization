# 案卷⑨ 键差集批：lang 面对账 + b1.9-pre2 药水命名面（Phase 1 · 静态摸底+curated 批）

> 判决对象：案卷⑧欠账"值漂移面补键"的机制定形——lang 键差集能否替代 miss-log 回灌成为缺口主发现通道。
> 批状态：**完成（2026-12-06）**，实屏验证一项挂起（见 §四）。
> 方法：逐代 jar `lang/en_US.lang` 值 ∉ 交付词典 OK/SHADOW 键集 = 静态缺口；键桥（同名键）借 1.1 zh_CN 对账定性。

## 一、三类面定形（本批核心判决）

| 类 | 实例 | 静态可枚举性 | 通道 |
|---|---|---|---|
| ① lang 纯值 | item.*.name 122 键、tile.*.name 100 键（b1.7.3 均非空、差集零缺口） | **键差集全覆** | 派生器 |
| ② lang 复合 | 药水 `«Adj» Potion`、`Speed II (8:00)`、pre3 `Potion+of X` postfix | 可枚举，需按拼接规则造行 | curated 派生 |
| ③ 字节码硬编码 | 容器标题（GuiFurnace "Furnace" 直画不过 lang） | **不可靠**（全 jar 串扫混入键后缀噪声，如 Block localizedName "Stone"） | miss-log 回灌（遥测现成，历次 distinct 面仅 17~36） |

判决：**键差集=①+②的下界发现通道，③留给活跑遥测**——不需要单独立"回灌机制"批，扩展活跑顺手收集。

## 二、b1.7.3→b1.9-pre6 差集实数

9 代 jar 扫描（脚本 out/phase1/keydiff/，报告同目录）：b1.7.3~b1.9-pre1 缺口值 5-6 个/代，pre2 +3（potency 罗马数字，官方未译=非缺口），pre3 突增 20（`potion.*.postfix` 面），pre4-6 再 +10（`enchantment.level` 罗马数字，同非缺口）。stats_US 面缺口 **0/71**（en_US 派生按值顺带全覆盖，无需独立腿）。

真缺口 curated 三行（本批入库）：
- `List players→玩家列表`（仅 b1.7.3，1.1=List Players 大小写漂移，b1.8+ 即 1.1 值）
- `%1$s starved to death→%1$s饿死了`（b1.8+；词典账上 PLACEHOLDER-MISMATCH 系 **1.1 官方 zh 占位断链** `%1$` 缺 `s`，curated 修复值）
- `will be lost forever! (A long time!)→将会永久失去!`（AMBIGUOUS 两可定夺：b1.7~pre6 消费面仅 selectWorld 删世界确认，selectServer 面系 1.1）

## 三、b1.9-pre2 药水命名面（三方取证一致）

**结构**（字节码 dn/go/vt ↔ 可读树 ItemPotion/PotionHelper/Item/Potion ↔ minecraft.wiki 双语页）：
- 物品名行 = `trim(translate(potion.prefix.X)) + " " + translateNamedKey(item.potion.name)` = **`«32形容词之一» Potion`**——名字不含效果（wiki 原话 "always given one of 32 generic names, effects listed in their tooltip"）；形容词表 `PotionHelper.potionPrefixes` 系 lang 键（非硬编码），meta 位打分选表。
- tooltip 效果行 = `translate(效果名) + " " + translate("potion.potency."+N) + " («时长»)"`；效果名/形容词/名词/强度 **全 lang**，硬编码仅剩连接件与数字格式。
- pre2 无喷溅药水（ItemPotion 零 splash 分支；wiki 证实 splash 酿造 pre4 加入）。
- pre3 起改 `Potion + «of X»` postfix 拼接（差集 20 行来源）——**中文语序反转，纯值替换原理无解**，完整解=Phase 2 translate 腿（钩 LanguageMap，让游戏语序自组已译部件）。本批不补。

**89 行派生入库**（32 名面 + 19×3 强度面，键桥=pre2 en 值 → 1.1 zh 同键值剥尾"药水"）：
- 名面 `<zh前缀>药水` 语序同构零妥协（花俏的药水/别扭的药水…）。
- 强度面取 1.1 官方 zh **裸键值剥尾**（力量增强 II/挖掘加速 II）——与 1.1 官方 zh 自身效果条同款；wiki 编辑译名（力量 II）不采。碰撞核：1.0+ 附魔面拼的是已译部件（力量 II），英文复合串 `Strength II` 仅 pre2 代效果条在场，安全。
- wiki 与 lang 两处分歧按 lang 定夺：`无聊的`（wiki 作"无趣的"）、`别扭的药水`（wiki 用现代名"粗制的"）。
- 交付面 672→**764**（+3 curated +89 药水），BUILD-OK，烟雾 IDEMPOTENT/QCL-STATE/SEG-D 全 PASS。

## 四、判决与欠账

| 对象 | 判决 | 置信 |
|---|---|---|
| 键差集通道 | **定形**：①+②下界发现器，替代"z1_derive 加按键对榫腿"的机制化方案（b1.7.3~pre6 面键桥救场仅个位数，手工/派生行更便宜） | 高 |
| pre2 药水面 | 89 行入库，静态面见底 | 高（结构三方对账）/ **中（未实屏）** |
| pre3 postfix 面 | 挂 Phase 2 translate 腿，本批不补 | — |

- **pre2 药水实屏验证：挂起**——b1.9-pre2 无酿造台、生存无原生获取途径，需 **MCWorldAgent 侧 give/注入通道**协助造带效果 ItemStack；验证点=物品名"花俏的药水"类 + tooltip 效果行 + 状态条 `迅捷 II`。
- zh wiki 反爬墙：WebFetch 不可达，浏览器代理可达但图片文件名反推英文名不可靠（8 图循环复用）——引用 wiki 时以页面文字为准。
- ③ 硬编码面（容器标题类）收集=后续各代活跑批顺带收 miss-log，无独立机制。
