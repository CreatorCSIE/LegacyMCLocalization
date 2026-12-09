# LegacyMCLocalization 原型 agent 构建（JDK8 javac+jar，无 Maven/Gradle，续 MCWorldAgent 纪律）
# 产物：out/agent/l10n-agent.jar（out/ 为 gitignore 区）。可复跑。
# -Release: plan-B dual-artifact layout -- manifest Boot-Class-Path resolves asm-9.7.jar
#   from the SAME dir (launcher drops agent + asm side by side under <root>/localization/),
#   stages out/dist/{l10n-agent.jar,asm-9.7.jar} and prints sha256+size pin rows.
#   Dev layout (no switch) keeps the repo-relative path; NEVER ship the dev jar.
param([switch]$Release)
$ErrorActionPreference = "Stop"
$AgentDir = $PSScriptRoot
$RepoRoot = (Resolve-Path "$AgentDir\..\..").Path
# JDK8 resolution order: explicit JDK8_HOME > local dev-box default (if present, keeps
# this machine pinned to 8 even when JAVA_HOME points elsewhere) > JAVA_HOME (CI leg:
# setup-java temurin@8 exports JAVA_HOME; run 48337812435 hardcode miss).
$Jdk8 = if ($env:JDK8_HOME) { $env:JDK8_HOME }
        elseif (Test-Path "C:\Program Files\Java\jdk1.8.0_202\bin\javac.exe") { "C:\Program Files\Java\jdk1.8.0_202" }
        elseif ($env:JAVA_HOME) { $env:JAVA_HOME }
        else { throw "no JDK8 found: set JDK8_HOME or JAVA_HOME" }
$Javac = "$Jdk8\bin\javac.exe"; $Jar = "$Jdk8\bin\jar.exe"
if (-not (Test-Path $Javac)) { throw "javac missing under $Jdk8" }
$Asm = "$AgentDir\libs\asm-9.7.jar"
if (-not (Test-Path $Asm)) { throw "ASM missing: $Asm" }
# LWJGL only referenced at compile time (runtime shares system CL with the game).
# Repo-tracked build dep (BSD lib, not a Mojang asset) -- CI and local use the same bytes.
$Lwjgl = "$AgentDir\libs\lwjgl.jar"
if (-not (Test-Path $Lwjgl)) { throw "LWJGL missing: $Lwjgl" }
$Src = Get-ChildItem "$AgentDir\src\com\legacymc\l10n\*.java" | ForEach-Object { $_.FullName }
$Out = "$RepoRoot\out\agent"
New-Item -ItemType Directory -Force "$Out\classes" | Out-Null

& $Javac -encoding UTF-8 -source 8 -target 8 -cp "$Asm;$Lwjgl" -d "$Out\classes" $Src
if ($LASTEXITCODE -ne 0) { throw "javac failed" }

# ASM supply = plan B (dual artifact). Dev jar: repo-relative Boot-Class-Path (no copy).
# Release jar: Boot-Class-Path "asm-9.7.jar" (same-dir), asm staged beside it in out/dist.
if ($Release) { $Bcp = "asm-9.7.jar" } else { $Bcp = "../../java/agent/libs/asm-9.7.jar" }
Set-Content -Path "$Out\manifest.txt" -Encoding ASCII -Value @(
    "Manifest-Version: 1.0",
    "Premain-Class: com.legacymc.l10n.L10nAgent",
    "Can-Retransform-Classes: true",
    "Boot-Class-Path: $Bcp"
)
# Bundle dicts into jar resources: agent arg lang=<code> loads /dicts/en-<code>.tsv (L10n.init)
$DictSrc = "$RepoRoot\dicts"
if (Test-Path "$Out\classes\dicts") { Remove-Item -Recurse -Force "$Out\classes\dicts" }
New-Item -ItemType Directory -Force "$Out\classes\dicts" | Out-Null
Copy-Item "$DictSrc\en-*.tsv" "$Out\classes\dicts\"
# Embed unifont glyph pages (user ruling 2026-12-09: full replacement of the 1.1 page set,
# shipped INSIDE the agent jar). Supply = scripts/unifont_pack.py output (OFL/GFDL hex in
# third_party/unifont -- NOT a Mojang asset, so it may ship; the 1.1 pages must never embed).
# GlyphEngine lookup order = agentJar first, then CL fallback (openRes/setAgentJar,
# 案卷㉔§三: -javaagent APPENDS to system CL, so 1.1+ in-game pages would shadow
# embedded ones without the explicit jar-first lookup). font.txt mask (b1.1_01, Mojang
# bytes) stays OUT of the jar -- dev res= injection only.
$UniFont = "$RepoRoot\out\phase1\res-uni\font"
if (Test-Path "$Out\classes\font") { Remove-Item -Recurse -Force "$Out\classes\font" }
if (Test-Path $UniFont) {
    Copy-Item -Recurse $UniFont "$Out\classes\font"
    Write-Output "glyph-embed=unifont ($(( Get-ChildItem "$UniFont\*.png").Count) pages)"
    # OFL/GFDL attribution: license text MUST accompany the derived glyph pages in every
    # distributed copy (案卷㉔§一 授权链) -- embedded so a bare jar download stays compliant.
    $UniLic = "$RepoRoot\third_party\unifont\LICENSE.txt"
    if (-not (Test-Path $UniLic)) { throw "unifont LICENSE missing: $UniLic" }
    New-Item -ItemType Directory -Force "$Out\classes\META-INF\licenses" | Out-Null
    Copy-Item $UniLic "$Out\classes\META-INF\licenses\UNIFONT.txt"
} elseif ($Release) {
    throw "release build requires unifont pages: run python scripts/unifont_pack.py first"
} else {
    Write-Output "glyph-embed=absent (dev jar: use res= injection)"
}
# Release mode writes ONLY to out/dist (dev jar in out/agent keeps its repo-relative manifest;
# shipping a dev-manifest jar = Boot-Class-Path breaks off-repo, and overwriting the dev jar
# with a release manifest breaks local live-run chains -- same bytes must not serve both layouts).
$Dist = "$RepoRoot\out\dist"
$TargetJar = if ($Release) { New-Item -ItemType Directory -Force $Dist | Out-Null; "$Dist\l10n-agent.jar" } else { "$Out\l10n-agent.jar" }
& $Jar cfm "$TargetJar" "$Out\manifest.txt" -C "$Out\classes" .
if ($LASTEXITCODE -ne 0) { throw "jar failed" }
Write-Output "BUILD-OK|$TargetJar"
& $Jar tf "$TargetJar"

if ($Release) {
    Copy-Item $Asm "$Dist\asm-9.7.jar" -Force
    Write-Output "=== plan-B dist pin rows (sha256 + size) ==="
    foreach ($f in @("$Dist\l10n-agent.jar","$Dist\asm-9.7.jar")) {
        $h = (Get-FileHash $f -Algorithm SHA256).Hash.ToLower()
        $sz = (Get-Item $f).Length
        Write-Output ("{0}`tsha256={1}`tsize={2}" -f (Split-Path $f -Leaf), $h, $sz)
    }
    Write-Output "=== verify release manifest Boot-Class-Path ==="
    Push-Location $Out
    & $Jar xf "$Dist\l10n-agent.jar" "META-INF/MANIFEST.MF"
    Pop-Location
    $tmp = "$Out\META-INF\MANIFEST.MF"
    if (Test-Path $tmp) { Get-Content $tmp | Select-String "Boot-Class-Path"; Remove-Item -Recurse -Force "$Out\META-INF" }
}
