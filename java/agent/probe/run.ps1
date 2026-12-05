# Phase 0 案卷⑥ H4 探针全流程：JDK8 编译 → 造 res-inject.jar → 实验组(-javaagent) + 对照组(无 agent)
# 产物与结果落 out/phase0/probe/。可复跑。
$ErrorActionPreference = "Stop"
$ProbeDir = $PSScriptRoot
$RepoRoot = (Resolve-Path "$ProbeDir\..\..\..").Path
$Out = "$RepoRoot\out\phase0\probe"
$Jdk8 = if ($env:JDK8_HOME) { $env:JDK8_HOME } else { "C:\Program Files\Java\jdk1.8.0_202" }
$Javac = "$Jdk8\bin\javac.exe"
$Java = "$Jdk8\bin\java.exe"
$Jar = "$Jdk8\bin\jar.exe"
$V = "$env:APPDATA\.betacraft\versions"

New-Item -ItemType Directory -Force $Out | Out-Null
New-Item -ItemType Directory -Force "$Out\agent-classes", "$Out\main-classes" | Out-Null

# --- 编译探针 agent / main（-source/-target 8，防 PATH 高版本 JDK 污染）---
& $Javac -encoding UTF-8 -source 8 -target 8 -d "$Out\agent-classes" "$ProbeDir\ProbeAgent.java"
if ($LASTEXITCODE -ne 0) { throw "javac ProbeAgent failed" }
& $Javac -encoding UTF-8 -source 8 -target 8 -d "$Out\main-classes" "$ProbeDir\ProbeMain.java"
if ($LASTEXITCODE -ne 0) { throw "javac ProbeMain failed" }

# --- agent jar：MANIFEST 声明 Premain-Class ---
Set-Content -Path "$Out\agent-manifest.txt" -Encoding ASCII -Value @(
    "Manifest-Version: 1.0",
    "Premain-Class: probe.agent.ProbeAgent"
)
& $Jar cfm "$Out\probe-agent.jar" "$Out\agent-manifest.txt" -C "$Out\agent-classes" .
if ($LASTEXITCODE -ne 0) { throw "jar probe-agent failed" }

# --- 注入件 ---
& "$ProbeDir\make-res-inject.ps1"
$ResInject = "$Out\res-inject.jar"
$Agent = "$Out\probe-agent.jar"
$Main = "$Out\main-classes"

# --- 四代配置：锚类= A 段字节码 ldc 的真实类；existing= jar 内既有字体资源 ---
$Runs = @(
    @{ Label = "b1.7.3";       Jar = "$V\b1.7.3.jar";       Anchor = "ji";                        Fr = "sj";                        Packaged = "net.minecraft.client.Minecraft"; Existing = "/font/default.png" },
    @{ Label = "1.1";          Jar = "$V\1.1.jar";          Anchor = "yz";                        Fr = "mq";                        Packaged = "net.minecraft.client.Minecraft"; Existing = "/font/default.png" },
    @{ Label = "c0.30-c";      Jar = "$V\c0.30-c.jar";      Anchor = "com.mojang.minecraft.b.a";  Fr = "com.mojang.minecraft.e.l";    Packaged = "com.mojang.minecraft.l";         Existing = "/default.png" },
    @{ Label = "inf-20100327"; Jar = "$V\inf-20100327.jar"; Anchor = "net.minecraft.client.a.i";  Fr = "net.minecraft.client.c.k";    Packaged = "net.minecraft.client.d";         Existing = "/default.png" }
)

$expLog = "$Out\results-experiment.txt"
$ctlLog = "$Out\results-control.txt"
Remove-Item $expLog, $ctlLog -ErrorAction SilentlyContinue

foreach ($r in $Runs) {
    $args0 = @($r.Label, $r.Anchor, $r.Fr, $r.Packaged, $r.Existing)
    "=== EXPERIMENT $($r.Label) $($r.Jar) ===" | Tee-Object -Append $expLog
    & $Java "-javaagent:$Agent=$ResInject" -cp "$($r.Jar);$Main" probe.main.ProbeMain @args0 2>&1 | Tee-Object -Append $expLog
    "=== CONTROL $($r.Label) $($r.Jar) ===" | Tee-Object -Append $ctlLog
    & $Java -cp "$($r.Jar);$Main" probe.main.ProbeMain @args0 2>&1 | Tee-Object -Append $ctlLog
}
Write-Output "DONE|$expLog|$ctlLog"
