# verscan 静态补带批：Beta 全带字体绘制面 javap 形状扫描（扩版批 · 案卷⑬工具腿）
#
# 输入：minecraft-verification-analysis\indexes\version-index.md（三态权威，扫描驱动）
#       + .betacraft\versions jar 池 + MCWorldAgent 锚 registry（仅作 SHA 身份交叉核对）
# 输出：out/phase1/verscan/<v>/scan.txt（证据行）+ out/phase1/verscan/matrix.tsv（汇总矩阵）
# 判据（同案卷① b1.0/b1.7.3 卷取证项）：
#   1. FontRenderer 实名 = Minecraft 构造点 new+ldc(/font/default.png)+invokespecial 三件套
#   2. 方法形状：(String,III)V×2 / (String,IIIZ)V / (String)I / (String,IIII)V? / (String,I)I?
#   3. §(167) 锚：核心与 getStringWidth 内 sipush 167；ldc "0123456789abcdef"
#   4. 字符表形态：b1.0 式内联 ldc 常量 / b1.5+ 式独立类(/font.txt)
#   5. Gui 委托：含 (L<FR>;Ljava/lang/String;III)V 的类；GuiButton=ctor (IIIILjava/lang/String;)V 且 super=Gui
#   6. 资源面：font/default.png、font.txt、lang/*.lang、splashes.txt、stats_US.lang
# 纪律：只读取 jar；解压落 out/（.gitignore）；不写版本 jar。

import hashlib
import json
import re
import subprocess
import sys
from pathlib import Path

REG_DIR = Path(r"E:\4k\github-projects\MCWorldAgent\java\agent\registry\fingerprints")
VINDEX = Path(r"E:\4k\github-projects\minecraft-verification-analysis\indexes\version-index.md")
JAR_DIR = Path.home() / "AppData" / "Roaming" / ".betacraft" / "versions"
OUT = Path(__file__).resolve().parent.parent / "out" / "phase1" / "verscan"
DOSSIER_DIR = Path(__file__).resolve().parent.parent / "docs" / "compatibility" / "verscan"

# 索引 id -> .betacraft 实际文件名（索引备注或历史命名差异）
ALIAS = {
    "b1.0.2-0841": "b1.0.2.jar",
    "b1.2_02-20110517": "b1.2_02-dev-20110517.jar",
    "b1.3_01-pcg": "b1.3-pcgamer-demo.jar",
    "b1.8-pre-081459": "b1.8-pre1-081459.jar",
    "b1.8-pre-091357": "b1.8-pre1-091357.jar",
}
# 索引 id -> 已有卷 stem（Phase 0 命名差异）
DOSSIER_ALIAS = {"b1.9-pre": "b1.9-pre1"}


def parse_index():
    rows = []
    for ln in VINDEX.read_text(encoding="utf-8", errors="replace").splitlines():
        if not re.match(r"^\|\s*b1\.", ln):
            continue
        cols = [c.strip() for c in ln.strip().strip("|").split("|")]
        rows.append({"id": cols[0], "name": cols[1], "state": cols[2], "date": cols[3],
                     "jarnote": cols[4], "srctree": cols[5]})
    return rows

GLYPH_TABLE = " !\"#$%&'()*+,-./0123456789:;<=>?@ABCDEFGHIJKLMNOPQRSTUVWXYZ[\\]^_"


def sha1(p: Path) -> str:
    h = hashlib.sha1()
    h.update(p.read_bytes())
    return h.hexdigest()


def javap(clsdir: Path, cls: str, code=True):
    args = ["javap", "-p"] + (["-c"] if code else []) + ["-classpath", str(clsdir), cls]
    r = subprocess.run(args, capture_output=True, text=True, encoding="utf-8", errors="replace")
    return r.stdout


def find_fr(mc_dump: str):
    # 构造点：new #N // class X ... ldc // String /font/default.png ... invokespecial // Method X."<init>"
    lines = mc_dump.splitlines()
    for i, ln in enumerate(lines):
        m = re.search(r"// class ([\w./$]+)$", ln.strip())
        if not m:
            continue
        window = "\n".join(lines[i:i + 12])
        if "/font/default.png" in window and f'Method {m.group(1)}."<init>"' in window:
            fr = m.group(1)
            fm = re.search(r"// Field (\w+):L%s;" % re.escape(fr), window)
            gs = re.search(r'Method %s\."<init>":\(([^)]*)\)' % re.escape(fr), window)
            return fr, (fm.group(1) if fm else "?"), (gs.group(1) if gs else "?")
    return None, None, None


def sig_set(fr_dump: str):
    out = {}
    for ln in fr_dump.splitlines():
        m = re.match(r"\s+(?:public|private|protected|static|final|\s)*\S+ (\w+)\((.*)\);", ln)
        if m and "class " not in ln:
            out.setdefault(m.group(1) + "(" + m.group(2) + ")", ln.strip())
    return out


def anchors(fr_c: str):
    lines = fr_c.splitlines()
    res = {"s167_core": None, "s167_width": None, "hex16": None, "inline_table": None,
           "charwidth_alloc": None}
    cur = None
    cur_is_width = False
    for i, ln in enumerate(lines):
        mm = re.match(r"^\s*(?:(?:public|private|protected|static|final)\s+)+([\w\[\].]+) (\w+)\((.*)\);", ln)
        if mm:
            ret, name, args = mm.group(1), mm.group(2), mm.group(3)
            cur = name + "(" + args + ")"
            cur_is_width = (ret == "int" and args.strip() == "java.lang.String")
        if "sipush" in ln and "167" in ln:
            key = "s167_width" if cur_is_width else "s167_core"
            if res[key] is None:
                res[key] = f"off~{i}:{cur}"
        if "0123456789abcdef" in ln and res["hex16"] is None:
            res["hex16"] = f"off~{i}:{cur}"
        if re.search(r'// String\s+!.*0123456789:;<=>\?@', ln) and res["inline_table"] is None:
            res["inline_table"] = f"off~{i}:{cur}"
        if "sipush" in ln and "256" in ln and "newarray" in "\n".join(lines[i:i + 2]) and res["charwidth_alloc"] is None:
            res["charwidth_alloc"] = f"off~{i}"
    return res


def raw_find(clsdir: Path, needle: str):
    hits = []
    nb = needle.encode()
    for f in clsdir.rglob("*.class"):
        if nb in f.read_bytes():
            hits.append(f.relative_to(clsdir).as_posix().replace(".class", "").replace("/", "."))
    return hits


def scan_version(v: str, jar: Path, meta=None, regid="-", fam="?", force=False):
    vdir = OUT / v
    scan = vdir / "scan.txt"
    if scan.exists() and not force:
        return scan.read_text(encoding="utf-8")
    vdir.mkdir(parents=True, exist_ok=True)
    import zipfile
    with zipfile.ZipFile(jar) as z:
        z.extractall(vdir)
    rep = []
    rep.append(f"== verscan {v} == jar={jar.name} sha1={sha1(jar)} classes={len(list(vdir.rglob('*.class')))}")
    if meta:
        rep.append(f"index: name={meta['name']} state={meta['state']} date={meta['date']} srctree={meta['srctree']}")
        rep.append(f"registry: id={regid} family={fam}")
    mc = javap(vdir, "net.minecraft.client.Minecraft")
    fr, fontfield, ctor = find_fr(mc)
    frd = fr.replace("/", ".") if fr else None
    rep.append(f"FR={frd} Minecraft.font={fontfield} ctor_desc={ctor}")
    if not fr:
        rep.append("!! FR 构造点未命中 —— 人工介入")
        scan.write_text("\n".join(rep), encoding="utf-8")
        return "\n".join(rep)
    frp = javap(vdir, frd, code=False)
    frc = javap(vdir, frd, code=True)
    sigs = [ln.strip() for ln in frp.splitlines() if "(" in ln and "class" not in ln]
    rep.append("-- FR 方法表 --")
    rep += sigs
    a = anchors(frc)
    rep.append(f"anchors: {a}")
    # 字符表独立类（/font.txt）
    ftcl = [c for c in raw_find(vdir, "font.txt") if c != "net.minecraft.client.Minecraft"]
    rep.append(f"font.txt 引用类: {ftcl}")
    # Gui 委托类：候选中"声明" (L<FR>;String;III)V 的才是 Gui（其余为调用方）
    gui_all = raw_find(vdir, f"(L{fr};Ljava/lang/String;III)V")
    gui = []
    for g in gui_all:
        gd = javap(vdir, g, code=False)
        if re.search(r"\b\w+\(\s*%s,\s*java\.lang\.String,\s*int,\s*int,\s*int\s*\)" % re.escape(frd), gd):
            gui.append(g)
    rep.append(f"Gui 候选(含 drawCenteredString 委托): {gui}")
    for g in gui[:3]:
        gd = javap(vdir, g, code=False)
        gs = [ln.strip() for ln in gd.splitlines() if frd in ln and "(" in ln]
        rep.append(f"  {g}: {gs}")
    # 资源面
    names = [p.relative_to(vdir).as_posix() for p in vdir.rglob("*") if p.is_file()]
    res = {k: next((n for n in names if n.endswith(k)), None) for k in
           ["font/default.png", "font.txt", "lang/en_US.lang", "lang/stats_US.lang", "splashes.txt"]}
    langs = [n for n in names if re.match(r"lang/.*\.lang$", n)]
    rep.append(f"resources: {res} lang_count={len(langs)}")
    scan.write_text("\n".join(rep), encoding="utf-8")
    return "\n".join(rep)


def main():
    only = set(sys.argv[1:])
    rows = parse_index()
    # 已有卷的版跳过（Phase 0 深卷）
    done = {p.stem for p in DOSSIER_DIR.glob("*.md")}
    # SHA 索引：.betacraft 全 b*.jar + registry 交叉表
    sha2jar, jar2sha = {}, {}
    for jar in JAR_DIR.glob("b*.jar"):
        s = sha1(jar)
        sha2jar.setdefault(s, jar)
        jar2sha[jar.name] = s
    reg_by_sha = {}
    for j in REG_DIR.glob("b1.*.json"):
        reg = json.loads(j.read_text(encoding="utf-8"))
        reg_by_sha[reg.get("jarSha1", "").lower()] = (j.stem, reg.get("family", "?"))
    out_rows = []
    for r in rows:
        v = r["id"]
        if only and v not in only:
            continue
        stem = DOSSIER_ALIAS.get(v, v)
        if stem in done and not only:
            out_rows.append([v, "-", "-", "HAS-DOSSIER", r["state"]])
            print(f"[skip] {v}: HAS-DOSSIER")
            continue
        if "无对应jar" in r["jarnote"] or "已丢失" in r["state"]:
            out_rows.append([v, "-", "-", "NO-JAR(已丢失)", r["state"]])
            print(f"[skip] {v}: {r['state']}")
            continue
        jar = JAR_DIR / ALIAS.get(v, v + ".jar")
        if not jar.exists():
            # 名称失配时走 registry SHA 链
            jar = None
            for j in REG_DIR.glob("b1.*.json"):
                reg = json.loads(j.read_text(encoding="utf-8"))
                if reg.get("versionId", j.stem) == v or j.stem == v:
                    jar = sha2jar.get(reg.get("jarSha1", "").lower())
                    break
            if not jar:
                out_rows.append([v, "-", "-", "MISSING-JAR", r["state"]])
                print(f"[miss] {v}: 名称与 registry SHA 双链未落位")
                continue
        s = jar2sha.get(jar.name) or sha1(jar)
        regid, fam = reg_by_sha.get(s, ("-", "?"))
        txt = scan_version(v, jar, meta=r, regid=regid, fam=fam)
        fr = re.search(r"FR=(\S+) ", txt)
        ok = fr and fr.group(1) != "None"
        out_rows.append([v, regid, jar.name, "OK" if ok else "FAIL", r["state"]])
        print(f"[scan] {v}: FR={fr.group(1) if fr else '?'} jar={jar.name} reg={regid}")
    OUT.mkdir(parents=True, exist_ok=True)
    with open(OUT / "matrix.tsv", "w", encoding="utf-8") as f:
        f.write("index_id\tregistry_id\tjar\tstatus\t三态\n")
        for row in out_rows:
            f.write("\t".join(str(x) for x in row) + "\n")
    print(f"matrix -> {OUT / 'matrix.tsv'}")


if __name__ == "__main__":
    main()
