# LegacyMCLocalization 原型 agent 构建（JDK8 javac+jar，无 Maven/Gradle，续 MCWorldAgent 纪律）
# 产物：out/agent/l10n-agent.jar（out/ 为 gitignore 区）。可复跑。
$ErrorActionPreference = "Stop"
$AgentDir = $PSScriptRoot
$RepoRoot = (Resolve-Path "$AgentDir\..\..").Path
$Jdk8 = if ($env:JDK8_HOME) { $env:JDK8_HOME } else { "C:\Program Files\Java\jdk1.8.0_202" }
$Javac = "$Jdk8\bin\javac.exe"; $Jar = "$Jdk8\bin\jar.exe"
$Asm = "$AgentDir\libs\asm-9.7.jar"
if (-not (Test-Path $Asm)) { throw "ASM missing: $Asm" }
# LWJGL 仅供 GlyphEngine 编译期引用（运行期与游戏同 system CL），jar 不入库
$Lwjgl = Join-Path ([Environment]::GetFolderPath('ApplicationData')) ".attic\bin\lwjgl.jar"
if (-not (Test-Path $Lwjgl)) { throw "LWJGL missing: $Lwjgl" }
$Src = Get-ChildItem "$AgentDir\src\com\legacymc\l10n\*.java" | ForEach-Object { $_.FullName }
$Out = "$RepoRoot\out\agent"
New-Item -ItemType Directory -Force "$Out\classes" | Out-Null

& $Javac -encoding UTF-8 -source 8 -target 8 -cp "$Asm;$Lwjgl" -d "$Out\classes" $Src
if ($LASTEXITCODE -ne 0) { throw "javac failed" }

# ASM 不拷副本：manifest Boot-Class-Path 按 agent jar 位置相对解析直指 java/agent/libs/
Set-Content -Path "$Out\manifest.txt" -Encoding ASCII -Value @(
    "Manifest-Version: 1.0",
    "Premain-Class: com.legacymc.l10n.L10nAgent",
    "Can-Retransform-Classes: true",
    "Boot-Class-Path: ../../java/agent/libs/asm-9.7.jar"
)
# Bundle dicts into jar resources: agent arg lang=<code> loads /dicts/en-<code>.tsv (L10n.init)
$DictSrc = "$RepoRoot\dicts"
if (Test-Path "$Out\classes\dicts") { Remove-Item -Recurse -Force "$Out\classes\dicts" }
New-Item -ItemType Directory -Force "$Out\classes\dicts" | Out-Null
Copy-Item "$DictSrc\en-*.tsv" "$Out\classes\dicts\"
& $Jar cfm "$Out\l10n-agent.jar" "$Out\manifest.txt" -C "$Out\classes" .
if ($LASTEXITCODE -ne 0) { throw "jar failed" }
Write-Output "BUILD-OK|$Out\l10n-agent.jar"
& $Jar tf "$Out\l10n-agent.jar"
