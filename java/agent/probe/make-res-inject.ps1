# Phase 0 案卷⑥：生成 res-inject.jar（假字形页 + 假词典文件 + 假词典类）
# 独立可跑；run.ps1 会自动调用本脚本。
$ErrorActionPreference = "Stop"
$ProbeDir = $PSScriptRoot
$RepoRoot = (Resolve-Path "$ProbeDir\..\..\..").Path
$Out = "$RepoRoot\out\phase0\probe"
$Jdk8 = if ($env:JDK8_HOME) { $env:JDK8_HOME } else { "C:\Program Files\Java\jdk1.8.0_202" }
$Javac = "$Jdk8\bin\javac.exe"
$Jar = "$Jdk8\bin\jar.exe"

$ClsDir = "$Out\inject-classes"
New-Item -ItemType Directory -Force "$ClsDir\font", "$ClsDir\l10n", "$ClsDir\probe\injected" | Out-Null

# 1) 假词典类（模拟词典类消费场景）
& $Javac -encoding UTF-8 -source 8 -target 8 -d $ClsDir "$ProbeDir\InjectedDict.java"
if ($LASTEXITCODE -ne 0) { throw "javac InjectedDict failed" }

# 2) 假字形页：1x1 合法 PNG（探针只验可见性+可解码，不验像素内容）
#    路径模拟 1.1 b(int) 的 String.format("/font/glyph_%02X.png", 0xDD) = /font/glyph_DD.png
#    （1.1 官方 jar 缺 D8-F8 页带，DD=真正的"新增 unicode 页"；4E 官方已含，不用）
$png = [Convert]::FromBase64String("iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mNk+M9QDwADhgGAWjR9awAAAABJRU5ErkJggg==")
[IO.File]::WriteAllBytes("$ClsDir\font\glyph_DD.png", $png)

# 3) 假词典文件
Set-Content -Path "$ClsDir\l10n\probe-dict.txt" -Encoding ASCII -Value @(
    "probe.marker=PROBE-INJECTED-DICT-v1",
    "menu.title=Game menu (fake zh entry)"
)

# 4) 打 jar（零签名、根路径条目）
& $Jar cf "$Out\res-inject.jar" -C $ClsDir .
if ($LASTEXITCODE -ne 0) { throw "jar res-inject failed" }
Write-Output "RES-INJECT|$Out\res-inject.jar"
& $Jar tf "$Out\res-inject.jar"
