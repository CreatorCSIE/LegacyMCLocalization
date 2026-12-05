# 案卷⑦ QCL 三态检测与注册序交互（Phase 1 · 实现+受控活验批）

> 判决对象：plan §8.3 三态（Present/Compatible/Verified）检测逻辑落地；§8.4 注册序语义实证；§10.7 共存测试前四行。
> 取证纪律：实跑唯一事实源；产物落 `out/phase1/live/qcl/`（gitignore 区，相对指针）。
> 批状态：**完成（2026-12-06）**。
> 语料：b1.7.3（Attic 原始件）；QCL 补丁件=`out/phase0/live/m2b/staging/sj.class`（7429B）；
> QCL 资源件=`out/phase0/live/m2b/qcl-res.jar`（font.txt 4064 字符+222 页+glyph_sizes.bin）；
> 补丁代理=`out/phase0/live/m2b/qcl-shadow-agent.jar`（`Replace.transform` 反编译实证=对目标类**无条件全量替换**，
> 仅当入参字节与内置件同一引用才放行）。

## 一、三态判据（实现面）

**Present（双通路）**
1. **字节侧（主判据）**：FR 候选类常量池出现 `ldc "/font/glyph_*"` 前缀字面量。
   依据=案卷④ C2 全量反汇编实锤：QCL sj 必含 `/font/glyph_sizes.bin`（#93）与 `/font/glyph_%02X.png`（#154）
   两条 String 常量——资源路径字面量**混淆无关**，不依赖字母锚，符合禁锚纪律。
2. **premain 侧（注册序兜底）**：系统类路径 `font.txt` 解码后码点>255 字符数 >100 → 第三方 CJK 字表在场。
   实测：原版 152 字符纯拉丁（cjk=0，不误报）、QCL 表 cjk=**3916**（活跑横幅实见）。
   本件自产 res jar（`glyph_pack --native`）**不含 font.txt**——自身注入永不触发探针（形状分析隔离）。

**Compatible**：Present ∧ FR 形状指纹照常命中 ∧ §-带 → **只织词典腿、字形腿强制抑制**
（§8.4 禁重复字体手术/禁无谓替换 QCL 件；案卷④"双钩×QCL 正交"地基证据的兑现——QCL 补丁版 sj 保留
原版方法形状，指纹命中在活跑中复证 `draw=a/b|width=a|split=a`）。
Present 但 &-带 → 整类 gated 并点名 `qcl=present`（安全停用优先于投机手术，§8.4）。

**Verified**：Compatible 织成后**首次 `L10n.hook` 真实调用**即转正——补丁版 FR 实跑过本钩=
"预期字体路径确实使用兼容补丁"的运行时确认（§8.3 Verified 定义）。横幅
`QCL|VERIFIED|dict-leg-live-on-patched-FR|calls=1`。

**负态 UNVERIFIED（本批新增诊断）**：Compatible 后 30s 词典零调用 →
`QCL|UNVERIFIED|dict-calls=0@30s|suspect=hooks-overwritten-by-later-transformer|fix=list-this-agent-AFTER-font-agent-on-cmdline`
——全量替换型件后跑吞钩的现场自证（Q2b 活跑实见）。

## 二、注册序语义：**翻案**——先注册者先执行

plan §8.4（案卷④"Transformer 顺序"契约级发现）记"后注册者先执行"。**本批受控双序实验证伪**：

| 实验 | 命令行序 | 实见链 | 读法 |
|---|---|---|---|
| **Q1** | qcl-shadow **先**、l10n 后 | `QCLSHADOW\|REPLACED\|sj\|orig=4757`（原版字节）在前 → 本件收 7429 补丁字节 `PRESENT@sj\|bytes` | QCL 先执行=**先注册先执行** |
| **Q2** | l10n 先、qcl-shadow 后 | 本件先织（`PRESENT@sj\|premain-probe`，4757+钩=4863）→ `QCLSHADOW\|REPLACED\|orig=4863` 收**本件输出**全量替换 → `STAT\|calls=0`、菜单全英文、30s `UNVERIFIED` | 同上互证 |

即 JVMTI `ClassFileLoadHook` 按注册序**正向**链式执行（每个 transformer 收上游输出）。
案卷④当时由三版 co-run 观察推得"反向"系误读；M2b 在正向语义下自洽（run-m2b.ps1 脚本 qcl 先列=安全序，
其头注按反向语义写的描述系陈旧话术）。**修正指引**：与全量替换型字体件共存，**本件必须列在其后**
（收补丁字节织钩）；就地补丁型件（真 QCL javassist 路线）理论上两序皆可，待取证件复证。

## 三、证据

**烟雾（无头，真实件）**：`QCL-STATE=PASS (weave=true dict=true engine=false frInfo=false idem=true)`
——QCL sj 输入→输出含 L10n 门面引用、**无** GlyphEngine 引用、FR_INFO 不注册（字形腿确抑）、幂等二遍 skip。

**Q1 活跑（安全序）**：
- 横幅全链：`PRESENT@premain(font.txt cjk=3916)` → `glyph=on`（资源在但被逐类压过）→ `PRESENT@sj|bytes|COMPATIBLE|action=dict-only` → `FR|sj|profile=beta-§+qcl|glyph=off` → `VERIFIED|calls=1`。
- misslog：`STAT|calls=4261608|hits=1420536|misses=2130804|distinct-hit=4|distinct-miss=4`。
- 截图 `shot-qclA.png`：`单人游戏/多人游戏/选项.../退出游戏` 中文清晰居中（QCL 16x16 页渲染+本件词典腿），
  `Mods and Texture Packs` 英文留白=值漂移 miss 复证；splash/版权 DNT 面正常。

**Q2/Q2b 活跑（危害序，负对照）**：菜单全英文（钩被全量替换吞没）、游戏不崩、字体腿仍工作；
`STAT|calls=0`；30s `UNVERIFIED` 横幅点名修复指引。

## 四、判决

| 对象 | 判决 | 置信 |
|---|---|---|
| QCL 三态桌面侧 | **实现+活证闭环**：Present（字节/premain 双通路）、Compatible（正交复证+dict-only）、Verified（首调用转正）+UNVERIFIED 负态 | **高**（受控双序+负对照） |
| 注册序语义 | **正向（先注册先执行）**——plan §8.4"后注册者先执行"**证伪翻案** | **高**（orig 字节数逐手对账） |
| §10.7 共存测试 | "无 QCL/在场未知/判兼容/运行时验证/既有字体补丁/不同注册序"六行=本批 Q1/Q2/Q2b 覆盖 | 中高 |

## 五、欠账

- **真 QCL agent 本体未取证**：本批用全量替换代理=最坏情形；真件（javassist 就地补丁）在场时
  Compatible 判定路径与两序行为待取原件复证。
- &-带 ∧ QCL 的 gated 活样本（代码路径已备，无该组合实件）。
- `UNVERIFIED` 30s 阈值为经验值（菜单首帧远早于 30s），未做慢启动标定。
