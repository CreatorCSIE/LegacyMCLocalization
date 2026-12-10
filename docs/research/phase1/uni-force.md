# 案卷㉕ · Unicode 强制腿批（uni=force，2026-12-10）

## 一、裁决账（用户定案）

Phase 2 多语前哨：法德等欧语老版原生字形面（default.png/CP437 逐带差异、
font.txt 表扩展区乱码案）不可靠，**唯一稳路=强制 Unicode 字形**（对位原版
1.5~1.12 `options.txt` `forceUnicodeFont` 遗制）。默认策略裁定：

- **zh 面默认不强制**（用户偏好原生 ASCII 观感；注：1.1 时代中文补丁史=先强制后放开），保留 `uni=force` 开关；
- **非 zh 语言自动强制**（`lang=` 非 zh 前缀缺省即 force，Phase 2 全语继承，避免逐带验证）。

## 二、实现

- `L10n`：`uniForce` 静态腿；init 解析 `uni=force|on|off`，缺省按 lang 自动判；
  banner `L10N|uni=force|native-ascii` 校验行。
- `GlyphEngine` 五处路由门（beta/amp 渲染核+宽法、quad 核 run+宽）：force 态
  打印字符让位 unifont 直索引腿；**空格/控制符（ch<=0x20）留守原生腿**——
  unifont U+0020 无位图（宽表 nibble=0），直索引=零宽粘连雷（实现期排掉）。
- 格式码腿（§/&）不受门：那是颜色状态不是字形。

## 三、供给面自纠（packer ASCII 剔除线）

首测"没生效"根因≠开关，=**供给缺口**：`unifont_pack.py` 当年按"ASCII 恒走
原生腿"设计把 `cp<0x80` 整体剔除宽表与页图（探针实锤 glyph_sizes.bin
A/a/e nibble 全 0）→ force 态英文静默跳过=视觉无变化。剔除线改 `cp<0x21`
（空格仍除外，与引擎例外同门）。重打包 22733 字形/89 页/ink-check PASS。

## 四、活跑三雷（launcher 注入遮蔽案，AGENTS §5 输出面教训）

"改了没生效"真根因链（dry-run/双 premain 取证）：

1. AtticCLI  quirks 表尾条目自动注入 `-javaagent:<root>/localization/
   l10n-agent-0.1.1.jar=lang=zh_CN,mode=zh` **排在** run-live 的 -javaagent 前
   → 同名类 app-CL 先注册先得 = **installed 发布件类遮蔽 dev 类**（签名=日志
   双份 `L10N|premain` 块）。
2. move-aside 让位**钉版自动补下载**：文件缺失→重下（断网即启动失败）；
   覆盖同步→哈希不符同样触发重下。
3. `--l10n false` CLI 旗标未接线 context（cli.cjs props 键存在、launch 不读），
   dry-run 实证无效。

**终态=实例旁注腿**（用户方案，2026-12-10 实证优于直启）：run-live.ps1 每次启动前
写临时实例 `launcher/instances/l10n-dev.txt`（`version=<id>`+`l10n=false`），
`launch l10n-dev` 走 `context.l10n===false` 过滤 L10N quirk mount——**legacyfix
链完整保留**（proxy/补丁/进局内登录可用），无重下载竞争。活跑验实：单 premain、
`L10N|uni=force` banner、exit=0。`run-direct.ps1` 降级为无启动器兜底腿
（剥两 agentMount；s3 死链无害、进局需手补代理参数）。

## 五、验证账

- build OK + 烟雾四组 exit=0（默认态=zh native，零回归实锤）；
- 直启活跑 `L10N|uni=force` banner 在场、单 premain、干净退出；
- 用户实屏收口（2026-12-10"收口"点名）。
- 挂账：amp/quad 带 force 态实屏未跑（本轮只 b1.7.3）；Phase 2 语言批首局顺带验。

## 六、批注（㉖ 开局顺带账，2026-12-10）

- run-live 日志/misslog 分语后缀（b173-fr 等）——此前欧语全落 -zh 混装账。
- **agentJar 优先序红利实证**：旧进程=旧字节码，重跑即新（无 launcher 遮蔽时 dev 迭代
  免拷贝）；"改了没变"先查进程新旧，再查代码。
- fr 局两疑点判决：`Mods and Texture Packs`=漂移回填行（menu.mods 梯值×五语，zh 同制
  已有行）；`Options...`=fr 官方同词 UNTRANSLATED 判定，显示即正确，非缺账。
  **教训**：截图判读须重读原件，禁凭会话记忆构形（本窗"页签条"幻觉案）。
