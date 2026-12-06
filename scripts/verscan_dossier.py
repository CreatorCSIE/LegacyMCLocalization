# 扩版静态补带：scan.txt -> verscan 案卷草稿生成器（案卷⑬工具腿）
# 产物为草稿（docs/compatibility/verscan/<v>.md），人工复核"现象/判决"措辞后定稿。
# 判据基线：b1.0 卷（早期带形状）与 b1.7.3 卷（后期带形状），同型=钩点判据直接沿用。

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
VS = ROOT / "out" / "phase1" / "verscan"
REG_DIR = Path(r"E:\4k\github-projects\MCWorldAgent\java\agent\registry\fingerprints")
DOSSIER = ROOT / "docs" / "compatibility" / "verscan"

BASE = {
    "b1.0": {"FR": "mi", "core": "a(String,III,Z)", "w2": "a(String,III)V+b(String,III)V",
             "width": "a(String)I", "split": None, "line": None, "table": "inline-ldc",
             "gui": "np", "fontfield": "o"},
    "b1.7.3": {"FR": "sj", "core": "a(String,III,Z)", "w2": "a(String,III)V+b(String,III)V",
               "width": "a(String)I", "split": "a(String,IIII)V", "line": "a(String,I)I",
               "table": "class:/font.txt", "gui": "ub", "fontfield": "q"},
}


def parse_scan(v):
    txt = (VS / v / "scan.txt").read_text(encoding="utf-8")
    d = {"raw": txt}
    m = re.search(r"== verscan (\S+) == jar=(\S+) sha1=(\w+) classes=(\d+)", txt)
    d["jar"], d["sha"], d["nclass"] = m.group(2), m.group(3), m.group(4)
    mi = re.search(r"index: name=(.+?) state=(.+?) date=(.+?) srctree=(.*)", txt)
    d["name"], d["state"], d["date"], d["srctree"] = (mi.groups() if mi else ("?", "?", "?", "-"))
    mr = re.search(r"registry: id=(\S+) family=(\S+)", txt)
    d["regid"], d["fam"] = (mr.groups() if mr else ("-", "?"))
    d["fr"] = re.search(r"FR=(\S+) Minecraft\.font=(\w+)", txt).group(1)
    d["fontfield"] = re.search(r"FR=(\S+) Minecraft\.font=(\w+)", txt).group(2)
    d["methods"] = re.findall(r"^(public|private|protected).*\(.*\);", 
                              txt.split("-- FR 方法表 --")[1].split("anchors:")[0], re.M)
    d["methods"] = [ln.strip() for ln in txt.split("-- FR 方法表 --")[1].split("anchors:")[0].splitlines() if "(" in ln]
    a = re.search(r"anchors: (\{.*\})", txt)
    d["anchors"] = eval(a.group(1)) if a else {}
    d["fonttxt_cls"] = re.search(r"font\.txt 引用类: \[([^\]]*)\]", txt).group(1)
    g = re.search(r"Gui 候选\(含 drawCenteredString 委托\): \[([^\]]*)\]", txt)
    d["gui"] = [x.strip().strip("'") for x in g.group(1).split(",") if x.strip()] if g else []
    r = re.search(r"resources: (\{.*?\}) lang_count=(\d+)", txt)
    d["res"] = eval(r.group(1)) if r else {}
    d["lang_count"] = r.group(2) if r else "?"
    return d


def shape(d):
    sig = " ".join(d["methods"])
    s = {
        "core": "(java.lang.String, int, int, int, boolean)" in sig,
        "draw2": sig.count("(java.lang.String, int, int, int)") >= 2,
        "width": bool(re.search(r"public int \w+\(java\.lang\.String\);", sig)),
        "split": "(java.lang.String, int, int, int, int)" in sig,
        "line": bool(re.search(r"public int \w+\(java\.lang\.String, int\);", sig)),
        "s167": bool(d["anchors"].get("s167_core")),
        "s167w": bool(d["anchors"].get("s167_width")),
        "hex16": bool(d["anchors"].get("hex16")),
        "inline": bool(d["anchors"].get("inline_table")),
    }
    return s


def gen(v):
    d = parse_scan(v)
    s = shape(d)
    fam = d["fam"]
    table = ("独立类 " + d["fonttxt_cls"]) if d["fonttxt_cls"] else ("内联 ldc 常量" if s["inline"] else "font.txt 缺失（历史缺陷版）" if not s["inline"] else "?")
    if s["split"] and d["fonttxt_cls"]:
        near = "b1.7.3 同型（后期带基线）"
    elif not s["split"] and s["inline"]:
        near = "b1.0 同型（早期带基线）"
    elif not s["split"] and d["fonttxt_cls"]:
        if not d["res"].get("font.txt"):
            near = "b1.1 同型·缺陷版（表类在场但 font.txt 资源缺失，文字不可见）"
        else:
            near = "b1.1 同型（中期带：无 split、font.txt 表类在场）"
    elif not s["split"] and not d["fonttxt_cls"] and not s["inline"]:
        near = "b1.1 缺陷版（font.txt 资源缺失致文字不可见，形状同中期带）"
    else:
        near = "混合/漂移"
    body = f"""# verscan: {v} — 字体绘制面字节码取证（Phase 1 · 扩版静态补带）

- **jar**: `%APPDATA%\\.betacraft\\versions\\{d['jar']}`
- **SHA1**: `{d['sha'].upper()}`（锚 registry 交叉：id=`{d['regid']}`，family={fam}，契约 C1 同键）
- **三态**: version-index.md：`{v} | {d['name']} | {d['state']} | {d['date']} | {d['srctree']}`
- **取证工具**: `javap 1.8.0_202`；复跑 `python scripts/verscan_font.py {v}`（解压目录 `out\\phase1\\verscan\\{v}\\`，{d['nclass']} class）
- **定位**: 扩版批指纹命中核验+混淆实名登记。深度形状论证见案卷① b1.0/b1.5_01/b1.7.3/pre 系各卷；本卷判据基线=**{near}**。

## 一、现象

FontRenderer=`{d['fr']}`（Minecraft.font=`{d['fontfield']}`）；核心 renderString={'有' if s['core'] else '无'}、drawString 双入口={'有' if s['draw2'] else '无'}、getStringWidth={'有' if s['width'] else '无'}、drawSplitString={'有' if s['split'] else '无'}、getLineHeight={'有' if s['line'] else '无'}；§(167) 锚=核心 {d['anchors'].get('s167_core')} / 宽度 {d['anchors'].get('s167_width')}；格式码表 ldc {'命中' if s['hex16'] else '未命中'}；字符表={table}；Gui 委托类=`{'/'.join(d['gui']) or '未命中'}`；资源面 font/default.png={'✓' if d['res'].get('font/default.png') else '✗'}、font.txt={'✓' if d['res'].get('font.txt') else '✗'}、en_US.lang={'✓' if d['res'].get('lang/en_US.lang') else '✗'}、stats_US.lang={'✓' if d['res'].get('lang/stats_US.lang') else '✗'}、splashes={'✓' if d['res'].get('splashes.txt') else '✗'}（lang 共 {d['lang_count']} 枚）。

## 二、证据行（可复跑）

```text
{chr(10).join(d['methods'])}
anchors: {d['anchors']}
font.txt 引用类: [{d['fonttxt_cls']}]
Gui 候选: {d['gui']}
resources: {d['res']}
```

## 三、判决

| 项 | {v} 实名/事实 |
|---|---|
| FontRenderer | `{d['fr']}` |
| 核心 renderString | `{d['fr']}.a(String,III,Z)`{'（void）' if s['core'] else ''} |
| drawStringWithShadow/drawString | 双 `(String,III)V` 入口{'成立' if s['draw2'] else '不成立'} |
| getStringWidth | `(String)I` {'成立' if s['width'] else '不成立'} |
| drawSplitString / getLineHeight | {'有/有' if s['split'] and s['line'] else ('无/无' if not s['split'] and not s['line'] else ('有' if s['split'] else '无') + '/' + ('有' if s['line'] else '无'))} |
| § 解析锚 | 核心 {d['anchors'].get('s167_core')}；宽度 {d['anchors'].get('s167_width')}；hex16 {d['anchors'].get('hex16')} |
| 字符表 | {table} |
| Gui | `{'/'.join(d['gui']) or '?'}` |
| 钩点判据 | {'基线同型，沿用案卷①：入口 (String,III)V 拿完整串+必配 (String)I；§ 码保留' if near != '混合/漂移' else '⚠ 漂移面需人工论证'} |

## 四、置信级

**高（A）**——原始 jar（锚 registry SHA 对榫）+ javap 直接反汇编，证据行可复跑。{'同型版，判决沿用基线卷。' if near != '混合/漂移' else '⚠ 存在形状漂移，需人工补论证后方可转正。'}
"""
    out = DOSSIER / f"{v}.md"
    out.write_text(body, encoding="utf-8")
    return near, str(out)


def main():
    DEEP = {"b1.0", "b1.5_01", "b1.7.3", "b1.9-pre1", "b1.9-pre2", "b1.9-pre3-1402",
            "b1.9-pre4-1435", "b1.9-pre5", "b1.9-pre6"}  # Phase 0 深卷不覆盖
    vs = sys.argv[1:] or sorted(p.name for p in VS.iterdir() if (p / "scan.txt").exists())
    for v in vs:
        if v in DEEP:
            print(f"{v}: 深卷在场，跳过")
            continue
        try:
            near, path = gen(v)
            print(f"{v}: {near} -> {path}")
        except Exception as e:
            print(f"{v}: ERROR {e}")


if __name__ == "__main__":
    main()
