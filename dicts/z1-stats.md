# Z1 派生词典统计（1.1 jar lang 派生）

- 源 jar: 1.1（本地工作台 minecraft-client/1.1.jar，SHA1 见案卷①）
- languages.txt 在场核对: zh_CN=True zh_TW=True
- 生成: `python scripts/z1_derive.py`

## en→zh_CN

| 指标 | 值 |
|---|---|
| en_US 键数 | 721 |
| 目标键数 | 721 |
| 键桥配对数 | 721 |
| 去重 en 值数（词典行数） | 675 |
| UNTRANSLATED（值全等，不计覆盖） | 16 |
| AMBIGUOUS 组数 | 3 |
| AMBIGUOUS 涉及键数 | 9 |
| PLACEHOLDER-MISMATCH | 1 |
| DNT 砍除（编辑框初值类，④C4） | 1 |
| OK | 670 |

<details><summary>DNT 砍除清单（1）</summary>

```
New World	新的世界	selectWorld.newWorld
```

</details>

<details><summary>UNTRANSLATED 键清单（16）</summary>

```
disconnect.genericReason
tile.tnt.name
potion.potency.0
potion.potency.1
potion.potency.2
potion.potency.3
enchantment.level.1
enchantment.level.2
enchantment.level.3
enchantment.level.4
enchantment.level.5
enchantment.level.6
enchantment.level.7
enchantment.level.8
enchantment.level.9
enchantment.level.10
```

</details>

## en→zh_TW

| 指标 | 值 |
|---|---|
| en_US 键数 | 721 |
| 目标键数 | 720 |
| 键桥配对数 | 720 |
| 去重 en 值数（词典行数） | 675 |
| UNTRANSLATED（值全等，不计覆盖） | 15 |
| AMBIGUOUS 组数 | 6 |
| AMBIGUOUS 涉及键数 | 15 |
| PLACEHOLDER-MISMATCH | 0 |
| DNT 砍除（编辑框初值类，④C4） | 1 |
| OK | 668 |

<details><summary>DNT 砍除清单（1）</summary>

```
New World	新的世界	selectWorld.newWorld
```

</details>

<details><summary>UNTRANSLATED 键清单（15）</summary>

```
disconnect.genericReason
tile.tnt.name
potion.potency.1
potion.potency.2
potion.potency.3
enchantment.level.1
enchantment.level.2
enchantment.level.3
enchantment.level.4
enchantment.level.5
enchantment.level.6
enchantment.level.7
enchantment.level.8
enchantment.level.9
enchantment.level.10
```

</details>
