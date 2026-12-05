# Phase 0 案卷④ M0：资源遮蔽语义探针——四通路对照（可复跑）
# A 对照(无注入) / B -cp 前置注入 jar / C appendToSystemClassLoaderSearch(⑥通路) / D -Xbootclasspath/a
# 产物落 out/phase0/live/m0/。判定词：ORIGINAL=拿到原版字节 / INJECTED-SHADOW=拿到注入版(遮蔽成立) / MISS。
$ErrorActionPreference = "Stop"
$ProbeDir = $PSScriptRoot
$RepoRoot = (Resolve-Path "$ProbeDir\..\..\..").Path
$Out = "$RepoRoot\out\phase0\live\m0"
$Jdk8 = if ($env:JDK8_HOME) { $env:JDK8_HOME } else { "C:\Program Files\Java\jdk1.8.0_202" }
$Javac = "$Jdk8\bin\javac.exe"; $Java = "$Jdk8\bin\java.exe"; $Jar = "$Jdk8\bin\jar.exe"
$Game = "$env:APPDATA\.attic\versions\b1.7.3.jar"
if (-not (Test-Path $Game)) { throw "b1.7.3 jar missing: $Game" }

New-Item -ItemType Directory -Force $Out, "$Out\classes", "$Out\agent-classes", "$Out\inject" | Out-Null

# --- 编译 ---
& $Javac -encoding UTF-8 -source 8 -target 8 -d "$Out\classes" "$ProbeDir\ShadowProbeMain.java"
if ($LASTEXITCODE -ne 0) { throw "javac ShadowProbeMain failed" }
& $Javac -encoding UTF-8 -source 8 -target 8 -d "$Out\agent-classes" "$ProbeDir\ProbeAgent.java"
if ($LASTEXITCODE -ne 0) { throw "javac ProbeAgent failed" }
Set-Content -Path "$Out\agent-manifest.txt" -Encoding ASCII -Value @("Manifest-Version: 1.0", "Premain-Class: probe.agent.ProbeAgent")
& $Jar cfm "$Out\probe-agent.jar" "$Out\agent-manifest.txt" -C "$Out\agent-classes" .
if ($LASTEXITCODE -ne 0) { throw "jar probe-agent failed" }

# --- 遮蔽注入件：与游戏既有路径同路径(default.png/font.txt)+零冲突新路径 ---
New-Item -ItemType Directory -Force "$Out\inject\font", "$Out\inject\l10n" | Out-Null
$png = [Convert]::FromBase64String("iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mNk+M9QDwADhgGAWjR9awAAAABJRU5ErkJggg==")
[IO.File]::WriteAllBytes("$Out\inject\font\default.png", $png)   # 1x1=70B ≠ 原版 3667B
Set-Content -Path "$Out\inject\font.txt" -Encoding ASCII -Value "SHADOW-PROBE-FONT-TXT-v1"
Set-Content -Path "$Out\inject\l10n\probe-shadow-marker.txt" -Encoding ASCII -Value "l10n-shadow-marker"
& $Jar cf "$Out\shadow-inject.jar" -C "$Out\inject" .
if ($LASTEXITCODE -ne 0) { throw "jar shadow-inject failed" }

$Res = "$Out\shadow-inject.jar"
$Agent = "$Out\probe-agent.jar"
$Results = "$Out\results.txt"
Remove-Item $Results -ErrorAction SilentlyContinue

# A 对照组：无注入
"=== A control ===" | Tee-Object -Append $Results
& $Java -cp "$Game;$Out\classes" probe.shadow.ShadowProbeMain A-CONTROL 2>&1 | Tee-Object -Append $Results
# B -cp 前置注入 jar
"=== B cp-front ===" | Tee-Object -Append $Results
& $Java -cp "$Res;$Game;$Out\classes" probe.shadow.ShadowProbeMain B-CPFRONT 2>&1 | Tee-Object -Append $Results
# C ⑥通路：agent appendToSystemClassLoaderSearch（追加在后位）
"=== C append ===" | Tee-Object -Append $Results
& $Java "-javaagent:$Agent=$Res" -cp "$Game;$Out\classes" probe.shadow.ShadowProbeMain C-APPEND 2>&1 | Tee-Object -Append $Results
# D bootclasspath 追加（父先委托）
"=== D boot-a ===" | Tee-Object -Append $Results
& $Java "-Xbootclasspath/a:$Res" -cp "$Game;$Out\classes" probe.shadow.ShadowProbeMain D-BOOT 2>&1 | Tee-Object -Append $Results

Write-Output "DONE|$Results"
