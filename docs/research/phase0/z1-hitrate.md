# 案卷②（初稿）：Z1 派生层命中率分代实测（静态代理）

> 状态：初步探索。静态代理测量（jar 内可见串 × 1.1 派生词典），**活体 miss-log 待案卷④**。判决对象 H2。

## 一、现象

- 1.1 jar `lang/` 实测 **56 个 .lang**（基线记 55，差 1）；en_US 非空行 **722**（基线口径）但含重复键 `entity.Arrow.name`（=Arrow / =arrow，Properties 后值覆盖），有效唯一键 **721**。
- zh_TW 在 1.1 在场，但缺 `potion.potency.0` 一键（720 键）。
- **基线修正**：beta 与 1.1 的暂停菜单标题均为硬编码 `"Game menu"`（小写 m，b1.7.3 `oz.class` / 1.1 `kk.class` javap ldc 实证）；1.1 jar（lang+字节码）**不存在** `"Pause Menu"` 串。任务基线"beta Game Menu vs 1.1 Pause Menu"的漂移样本前提不成立，改用真实漂移样本 `menu.mods`：b1.7.3 `"Mods and Texture Packs"` → 1.1 `"Texture Packs"`。
- 基线修正：c0.30-c Gui 系实名在 `com/mojang/minecraft/e/` 包（非 font 包）；inf-0327 在 `net/minecraft/client/c/` 包。`e.m/e.h`、`c.l/c.m` 类文件存在但包路径与基线所述不同。

## 二、证据行（可复跑）

```
python scripts/z1_derive.py            # 1.1 jar -> dicts/en-zh_{CN,TW}.tsv + z1-stats.md
python scripts/era_corpus.py           # 4 代 jar -> data/raw/era-corpus/*.tsv
python scripts/z1_hitrate.py           # 本卷：语料 × 词典 -> 分代命中账
```

（jar 来源：1.1=本地取证工作台 minecraft-client/1.1.jar；其余=.betacraft/versions 原始件。SHA1 指针同案卷①。）

### 分代命中率（Unique 串口径）

**en→zh_CN**

| 代带 | 语料串 | Exact | Normalized | Ambiguous 命中 | 占位符异常命中 | miss | 命中率 |
|---|---|---|---|---|---|---|---|
| c0.30-c | 34 | 8 (23.5%) | 1 (2.9%) | 1 | 0 | 24 (70.6%) | 26.5% |
| inf-20100327 | 38 | 15 (39.5%) | 3 (7.9%) | 0 | 0 | 20 (52.6%) | 47.4% |
| b1.7.3 | 370 | 325 (87.8%) | 4 (1.1%) | 3 | 0 | 38 (10.3%) | 88.9% |
| b1.9-pre1 | 477 | 427 (89.5%) | 3 (0.6%) | 3 | 1 | 43 (9.0%) | 90.1% |

**en→zh_TW**

| 代带 | 语料串 | Exact | Normalized | Ambiguous 命中 | 占位符异常命中 | miss | 命中率 |
|---|---|---|---|---|---|---|---|
| c0.30-c | 34 | 8 (23.5%) | 1 (2.9%) | 1 | 0 | 24 (70.6%) | 26.5% |
| inf-20100327 | 38 | 15 (39.5%) | 3 (7.9%) | 0 | 0 | 20 (52.6%) | 47.4% |
| b1.7.3 | 370 | 324 (87.6%) | 4 (1.1%) | 4 | 0 | 38 (10.3%) | 88.6% |
| b1.9-pre1 | 477 | 426 (89.3%) | 3 (0.6%) | 5 | 0 | 43 (9.0%) | 89.9% |

### beta 带 lang-value / 硬编码 分层（zh_CN）

| 代带 | 层 | 串数 | 命中 | miss |
|---|---|---|---|---|
| b1.7.3 | lang-value | 319 | 315 | 4 |
| b1.7.3 | hardcoded | 51 | 17 | 34 |
| b1.9-pre1 | lang-value | 421 | 417 | 4 |
| b1.9-pre1 | hardcoded | 56 | 17 | 39 |

### 漂移样本自检

| 样本 | 出处 | 判定 | 预期 |
|---|---|---|---|
| "Game menu" | b1.7.3 | MISS | MISS(1.1 lang 无此值,硬编码) |
| "Mods and Texture Packs" | b1.7.3 | MISS | MISS(值漂移) |
| "Done" | b1.7.3 | HIT | HIT |
| "Back to title screen" | b1.7.3 | HIT | HIT |

### miss 全清单（=Z2/Z3a 自译预算）

**en→zh_CN**

<details><summary>c0.30-c（24 条）</summary>

| 串 | 来源 | 层 |
|---|---|---|
| Enter level name: | class:com.mojang.minecraft.e.a | hardcoded-gui |
| Save | class:com.mojang.minecraft.e.a | hardcoded-gui |
| Select block | class:com.mojang.minecraft.e.d | hardcoded-gui |
| Huge | class:com.mojang.minecraft.e.g | hardcoded-gui |
| Generate new level | class:com.mojang.minecraft.e.g | hardcoded-gui |
| Save level | class:com.mojang.minecraft.e.k | hardcoded-gui |
| Save file... | class:com.mojang.minecraft.e.k | hardcoded-gui |
| Premium only! | class:com.mojang.minecraft.e.k | hardcoded-gui |
| Purchase the game to be able | class:com.mojang.minecraft.e.k | hardcoded-gui |
| to save your levels online. | class:com.mojang.minecraft.e.k | hardcoded-gui |
| .mine | class:com.mojang.minecraft.e.k | uncertain |
| Score: &e | class:com.mojang.minecraft.e.m | hardcoded-gui |
| Arrows: | class:com.mojang.minecraft.e.m | hardcoded-gui |
| Connected players: | class:com.mojang.minecraft.e.m | hardcoded-gui |
| Generate new level... | class:com.mojang.minecraft.e.n | hardcoded-gui |
| Save level.. | class:com.mojang.minecraft.e.n | hardcoded-gui |
| Load level.. | class:com.mojang.minecraft.e.n | hardcoded-gui |
| Game menu | class:com.mojang.minecraft.e.n | hardcoded-gui |
| Minecraft levels | class:com.mojang.minecraft.e.p | hardcoded-gui |
| Load level | class:com.mojang.minecraft.e.q | hardcoded-gui |
| Getting level list.. | class:com.mojang.minecraft.e.q | hardcoded-gui |
| Failed to load levels | class:com.mojang.minecraft.e.q | hardcoded-gui |
| Load file... | class:com.mojang.minecraft.e.q | hardcoded-gui |
| Selecting file.. | class:com.mojang.minecraft.e.q | hardcoded-gui |

</details>

<details><summary>inf-20100327（20 条）</summary>

| 串 | 来源 | 层 |
|---|---|---|
| ' will be lost forever! | class:net.minecraft.client.c.b | hardcoded-gui |
| Change world... | class:net.minecraft.client.c.c | hardcoded-gui |
| Game menu | class:net.minecraft.client.c.c | hardcoded-gui |
| Title menu | class:net.minecraft.client.c.e | hardcoded-gui |
| Score: &e | class:net.minecraft.client.c.e | hardcoded-gui |
| - empty - | class:net.minecraft.client.c.j | hardcoded-gui |
| SizeOnDisk | class:net.minecraft.client.c.j | hardcoded-gui |
|  MB) | class:net.minecraft.client.c.j | hardcoded-gui |
| Delete world... | class:net.minecraft.client.c.j | hardcoded-gui |
| Minecraft Infdev ( | class:net.minecraft.client.c.m | hardcoded-gui |
| P: | class:net.minecraft.client.c.m | hardcoded-gui |
| . T: | class:net.minecraft.client.c.m | uncertain |
| Free memory: | class:net.minecraft.client.c.m | hardcoded-gui |
| % of | class:net.minecraft.client.c.m | hardcoded-gui |
| MB | class:net.minecraft.client.c.m | hardcoded-gui |
| Allocated memory: | class:net.minecraft.client.c.m | hardcoded-gui |
| MB) | class:net.minecraft.client.c.m | hardcoded-gui |
| Minecraft Infdev | class:net.minecraft.client.c.m | hardcoded-gui |
| Crafting | class:net.minecraft.client.c.a.a | hardcoded-gui |
| Result | class:net.minecraft.client.c.a.h | hardcoded-gui |

</details>

<details><summary>b1.7.3（38 条）</summary>

| 串 | 来源 | 层 |
|---|---|---|
| Mods and Texture Packs | lang:menu.mods | lang-value |
| %s | lang:disconnect.genericReason | lang-value |
|  | lang:tile.stone.desc | lang-value |
| TNT | lang:tile.tnt.name | lang-value |
| Title menu | class:ch | hardcoded-gui |
| Score: &e | class:ch | hardcoded-gui |
| Happy birthday, ez! | class:fu | hardcoded-gui |
| Happy birthday, Notch! | class:fu | hardcoded-gui |
| Merry X-mas! | class:fu | hardcoded-gui |
| Happy new year! | class:fu | hardcoded-gui |
| Minecraft Beta 1.7.3 | class:fu | hardcoded-gui |
| Copyright Mojang AB. Do not distribute. | class:fu | hardcoded-gui |
| Crafting | class:oo | hardcoded-gui |
| Saving level.. | class:oz | hardcoded-gui |
| Game menu | class:oz | hardcoded-gui |
| Level save conflict | class:qh | hardcoded-gui |
| Minecraft detected a conflict in the level save data. | class:qh | hardcoded-gui |
| This could be caused by two copies of the game | class:qh | hardcoded-gui |
| accessing the same level. | class:qh | hardcoded-gui |
| To prevent level corruption, the current game has quit. | class:qh | hardcoded-gui |
| Minecraft Beta 1.7.3 ( | class:uq | hardcoded-gui |
| Used memory: | class:uq | hardcoded-gui |
| MB) of | class:uq | hardcoded-gui |
| MB | class:uq | hardcoded-gui |
| Allocated memory: | class:uq | hardcoded-gui |
| MB) | class:uq | hardcoded-gui |
| Now playing: | class:uq | hardcoded-gui |
| Minecraft Beta 1.7.3   Unlicensed Copy :( | class:vu | hardcoded-gui |
| Purchase at minecraft.net | class:vu | hardcoded-gui |
| Connecting to | class:vx | hardcoded-gui |
| Out of memory! | class:x | hardcoded-gui |
| Minecraft has run out of memory. | class:x | hardcoded-gui |
| This could be caused by a bug in the game or by the | class:x | hardcoded-gui |
| Java Virtual Machine not being allocated enough | class:x | hardcoded-gui |
| memory. If you are playing in a web browser, try | class:x | hardcoded-gui |
| downloading the game and playing it offline. | class:x | hardcoded-gui |
| Please restart the game. | class:x | hardcoded-gui |
| Edit sign message: | class:yc | hardcoded-gui |

</details>

<details><summary>b1.9-pre1（43 条）</summary>

| 串 | 来源 | 层 |
|---|---|---|
| Mods and Texture Packs | lang:menu.mods | lang-value |
| %s | lang:disconnect.genericReason | lang-value |
|  | lang:tile.stone.desc | lang-value |
| TNT | lang:tile.tnt.name | lang-value |
| Level save conflict | class:aan | hardcoded-gui |
| Minecraft detected a conflict in the level save data. | class:aan | hardcoded-gui |
| This could be caused by two copies of the game | class:aan | hardcoded-gui |
| accessing the same level. | class:aan | hardcoded-gui |
| To prevent level corruption, the current game has quit. | class:aan | hardcoded-gui |
| Crafting | class:acx | hardcoded-gui |
| Minecraft Beta 1.9 Prerelease ( | class:add | hardcoded-gui |
| Used memory: | class:add | hardcoded-gui |
| MB) of | class:add | hardcoded-gui |
| MB | class:add | hardcoded-gui |
| Allocated memory: | class:add | hardcoded-gui |
| MB) | class:add | hardcoded-gui |
| Seed: | class:add | hardcoded-gui |
| Minecraft Beta 1.9 Prerelease | class:add | hardcoded-gui |
| Now playing: | class:add | hardcoded-gui |
| Connecting to | class:ady | hardcoded-gui |
| Edit sign message: | class:afn | hardcoded-gui |
| Saving level.. | class:jf | hardcoded-gui |
| Game menu | class:jf | hardcoded-gui |
| ��f> ��e??? ��f< | class:mj | hardcoded-gui |
| ��c | class:mj | hardcoded-gui |
| Item selection | class:pq | hardcoded-gui |
| Out of memory! | class:qc | hardcoded-gui |
| Minecraft has run out of memory. | class:qc | hardcoded-gui |
| This could be caused by a bug in the game or by the | class:qc | hardcoded-gui |
| Java Virtual Machine not being allocated enough | class:qc | hardcoded-gui |
| memory. If you are playing in a web browser, try | class:qc | hardcoded-gui |
| downloading the game and playing it offline. | class:qc | hardcoded-gui |
| Please restart the game. | class:qc | hardcoded-gui |
| Title menu | class:rl | hardcoded-gui |
| Score: &e | class:rl | hardcoded-gui |
| .line1 | class:tg | uncertain |
| .line2 | class:tg | uncertain |
| Happy birthday, ez! | class:tn | hardcoded-gui |
| Happy birthday, Notch! | class:tn | hardcoded-gui |
| Merry X-mas! | class:tn | hardcoded-gui |
| Happy new year! | class:tn | hardcoded-gui |
| Copyright Mojang AB. Do not distribute! | class:tn | hardcoded-gui |
| Bad message | class:xo | hardcoded-gui |

</details>

**en→zh_TW**

<details><summary>c0.30-c（24 条）</summary>

| 串 | 来源 | 层 |
|---|---|---|
| Enter level name: | class:com.mojang.minecraft.e.a | hardcoded-gui |
| Save | class:com.mojang.minecraft.e.a | hardcoded-gui |
| Select block | class:com.mojang.minecraft.e.d | hardcoded-gui |
| Huge | class:com.mojang.minecraft.e.g | hardcoded-gui |
| Generate new level | class:com.mojang.minecraft.e.g | hardcoded-gui |
| Save level | class:com.mojang.minecraft.e.k | hardcoded-gui |
| Save file... | class:com.mojang.minecraft.e.k | hardcoded-gui |
| Premium only! | class:com.mojang.minecraft.e.k | hardcoded-gui |
| Purchase the game to be able | class:com.mojang.minecraft.e.k | hardcoded-gui |
| to save your levels online. | class:com.mojang.minecraft.e.k | hardcoded-gui |
| .mine | class:com.mojang.minecraft.e.k | uncertain |
| Score: &e | class:com.mojang.minecraft.e.m | hardcoded-gui |
| Arrows: | class:com.mojang.minecraft.e.m | hardcoded-gui |
| Connected players: | class:com.mojang.minecraft.e.m | hardcoded-gui |
| Generate new level... | class:com.mojang.minecraft.e.n | hardcoded-gui |
| Save level.. | class:com.mojang.minecraft.e.n | hardcoded-gui |
| Load level.. | class:com.mojang.minecraft.e.n | hardcoded-gui |
| Game menu | class:com.mojang.minecraft.e.n | hardcoded-gui |
| Minecraft levels | class:com.mojang.minecraft.e.p | hardcoded-gui |
| Load level | class:com.mojang.minecraft.e.q | hardcoded-gui |
| Getting level list.. | class:com.mojang.minecraft.e.q | hardcoded-gui |
| Failed to load levels | class:com.mojang.minecraft.e.q | hardcoded-gui |
| Load file... | class:com.mojang.minecraft.e.q | hardcoded-gui |
| Selecting file.. | class:com.mojang.minecraft.e.q | hardcoded-gui |

</details>

<details><summary>inf-20100327（20 条）</summary>

| 串 | 来源 | 层 |
|---|---|---|
| ' will be lost forever! | class:net.minecraft.client.c.b | hardcoded-gui |
| Change world... | class:net.minecraft.client.c.c | hardcoded-gui |
| Game menu | class:net.minecraft.client.c.c | hardcoded-gui |
| Title menu | class:net.minecraft.client.c.e | hardcoded-gui |
| Score: &e | class:net.minecraft.client.c.e | hardcoded-gui |
| - empty - | class:net.minecraft.client.c.j | hardcoded-gui |
| SizeOnDisk | class:net.minecraft.client.c.j | hardcoded-gui |
|  MB) | class:net.minecraft.client.c.j | hardcoded-gui |
| Delete world... | class:net.minecraft.client.c.j | hardcoded-gui |
| Minecraft Infdev ( | class:net.minecraft.client.c.m | hardcoded-gui |
| P: | class:net.minecraft.client.c.m | hardcoded-gui |
| . T: | class:net.minecraft.client.c.m | uncertain |
| Free memory: | class:net.minecraft.client.c.m | hardcoded-gui |
| % of | class:net.minecraft.client.c.m | hardcoded-gui |
| MB | class:net.minecraft.client.c.m | hardcoded-gui |
| Allocated memory: | class:net.minecraft.client.c.m | hardcoded-gui |
| MB) | class:net.minecraft.client.c.m | hardcoded-gui |
| Minecraft Infdev | class:net.minecraft.client.c.m | hardcoded-gui |
| Crafting | class:net.minecraft.client.c.a.a | hardcoded-gui |
| Result | class:net.minecraft.client.c.a.h | hardcoded-gui |

</details>

<details><summary>b1.7.3（38 条）</summary>

| 串 | 来源 | 层 |
|---|---|---|
| Mods and Texture Packs | lang:menu.mods | lang-value |
| %s | lang:disconnect.genericReason | lang-value |
|  | lang:tile.stone.desc | lang-value |
| TNT | lang:tile.tnt.name | lang-value |
| Title menu | class:ch | hardcoded-gui |
| Score: &e | class:ch | hardcoded-gui |
| Happy birthday, ez! | class:fu | hardcoded-gui |
| Happy birthday, Notch! | class:fu | hardcoded-gui |
| Merry X-mas! | class:fu | hardcoded-gui |
| Happy new year! | class:fu | hardcoded-gui |
| Minecraft Beta 1.7.3 | class:fu | hardcoded-gui |
| Copyright Mojang AB. Do not distribute. | class:fu | hardcoded-gui |
| Crafting | class:oo | hardcoded-gui |
| Saving level.. | class:oz | hardcoded-gui |
| Game menu | class:oz | hardcoded-gui |
| Level save conflict | class:qh | hardcoded-gui |
| Minecraft detected a conflict in the level save data. | class:qh | hardcoded-gui |
| This could be caused by two copies of the game | class:qh | hardcoded-gui |
| accessing the same level. | class:qh | hardcoded-gui |
| To prevent level corruption, the current game has quit. | class:qh | hardcoded-gui |
| Minecraft Beta 1.7.3 ( | class:uq | hardcoded-gui |
| Used memory: | class:uq | hardcoded-gui |
| MB) of | class:uq | hardcoded-gui |
| MB | class:uq | hardcoded-gui |
| Allocated memory: | class:uq | hardcoded-gui |
| MB) | class:uq | hardcoded-gui |
| Now playing: | class:uq | hardcoded-gui |
| Minecraft Beta 1.7.3   Unlicensed Copy :( | class:vu | hardcoded-gui |
| Purchase at minecraft.net | class:vu | hardcoded-gui |
| Connecting to | class:vx | hardcoded-gui |
| Out of memory! | class:x | hardcoded-gui |
| Minecraft has run out of memory. | class:x | hardcoded-gui |
| This could be caused by a bug in the game or by the | class:x | hardcoded-gui |
| Java Virtual Machine not being allocated enough | class:x | hardcoded-gui |
| memory. If you are playing in a web browser, try | class:x | hardcoded-gui |
| downloading the game and playing it offline. | class:x | hardcoded-gui |
| Please restart the game. | class:x | hardcoded-gui |
| Edit sign message: | class:yc | hardcoded-gui |

</details>

<details><summary>b1.9-pre1（43 条）</summary>

| 串 | 来源 | 层 |
|---|---|---|
| Mods and Texture Packs | lang:menu.mods | lang-value |
| %s | lang:disconnect.genericReason | lang-value |
|  | lang:tile.stone.desc | lang-value |
| TNT | lang:tile.tnt.name | lang-value |
| Level save conflict | class:aan | hardcoded-gui |
| Minecraft detected a conflict in the level save data. | class:aan | hardcoded-gui |
| This could be caused by two copies of the game | class:aan | hardcoded-gui |
| accessing the same level. | class:aan | hardcoded-gui |
| To prevent level corruption, the current game has quit. | class:aan | hardcoded-gui |
| Crafting | class:acx | hardcoded-gui |
| Minecraft Beta 1.9 Prerelease ( | class:add | hardcoded-gui |
| Used memory: | class:add | hardcoded-gui |
| MB) of | class:add | hardcoded-gui |
| MB | class:add | hardcoded-gui |
| Allocated memory: | class:add | hardcoded-gui |
| MB) | class:add | hardcoded-gui |
| Seed: | class:add | hardcoded-gui |
| Minecraft Beta 1.9 Prerelease | class:add | hardcoded-gui |
| Now playing: | class:add | hardcoded-gui |
| Connecting to | class:ady | hardcoded-gui |
| Edit sign message: | class:afn | hardcoded-gui |
| Saving level.. | class:jf | hardcoded-gui |
| Game menu | class:jf | hardcoded-gui |
| ��f> ��e??? ��f< | class:mj | hardcoded-gui |
| ��c | class:mj | hardcoded-gui |
| Item selection | class:pq | hardcoded-gui |
| Out of memory! | class:qc | hardcoded-gui |
| Minecraft has run out of memory. | class:qc | hardcoded-gui |
| This could be caused by a bug in the game or by the | class:qc | hardcoded-gui |
| Java Virtual Machine not being allocated enough | class:qc | hardcoded-gui |
| memory. If you are playing in a web browser, try | class:qc | hardcoded-gui |
| downloading the game and playing it offline. | class:qc | hardcoded-gui |
| Please restart the game. | class:qc | hardcoded-gui |
| Title menu | class:rl | hardcoded-gui |
| Score: &e | class:rl | hardcoded-gui |
| .line1 | class:tg | uncertain |
| .line2 | class:tg | uncertain |
| Happy birthday, ez! | class:tn | hardcoded-gui |
| Happy birthday, Notch! | class:tn | hardcoded-gui |
| Merry X-mas! | class:tn | hardcoded-gui |
| Happy new year! | class:tn | hardcoded-gui |
| Copyright Mojang AB. Do not distribute! | class:tn | hardcoded-gui |
| Bad message | class:xo | hardcoded-gui |

</details>

## 三、判决（H2 静态侧初判）

- **zh_CN**：命中率量级=分带（beta带≈90%；infdev带≈47%；classic带≈26%）；代际排序 b1.9-pre1(90%) > b1.7.3(89%) > inf-20100327(47%) > c0.30-c(26%)
- **zh_TW**：命中率量级=分带（beta带≈89%；infdev带≈47%；classic带≈26%）；代际排序 b1.9-pre1(90%) > b1.7.3(89%) > inf-20100327(47%) > c0.30-c(26%)
- **zh_CN 自译预算**：四代 miss 去重共 **83 串**（跨代重叠后；分代明细见 §二）。
- **zh_TW 自译预算**：四代 miss 去重共 **83 串**（跨代重叠后；分代明细见 §二）。
- 派生层（Z1）对 beta 带 lang-value 覆盖极高，miss 集中在**值漂移**与**硬编码串**；Classic/Infdev 带无 lang 桥，命中率即"1.1 lang 恰好同值"的巧合率，硬编码串是 Z3a 主战场。
- 本卷为**静态代理测量**，活体 miss-log（真实渲染路径串集）待案卷④复核。

## 四、置信级

- **中**。理由：词典派生与语料提取均可复跑、数字确定；但语料=静态可见串全集，非活体实际渲染串（条件分支/动态拼接未覆盖），且 Ambiguous 判定基于 1.1 单代键桥。
