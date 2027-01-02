# -*- coding: utf-8 -*-
"""写出守卫脚本与安装脚本（带 UTF-8 BOM，Windows PowerShell 5.1 才能正确读中文）。"""
from pathlib import Path

ROOT = Path(r"D:\大肥鱼\jingsai")

guard = r'''param([switch]$Force, [switch]$LogonGuard)

# 本机同步守卫：计划任务与开机补跑都调它。
# 项目目录（D:\大肥鱼\jingsai）被删或残缺时，先从 GitHub 拉回整包再跑同步；
# 日志写到 %LOCALAPPDATA%\LN-CXCY\guard.log，不在项目目录里，删了也还在。

$ErrorActionPreference = "Stop"
$repo = "Anthony0815/jingsai"
$project = "D:\大肥鱼\jingsai"
$guardDir = Join-Path $env:LOCALAPPDATA "LN-CXCY"
if (-not (Test-Path $guardDir)) { New-Item -ItemType Directory -Path $guardDir -Force | Out-Null }
$guardLog = Join-Path $guardDir "guard.log"

function Write-GuardLog($msg) {
  $line = "[" + (Get-Date -Format "yyyy-MM-dd HH:mm:ss") + "] " + $msg
  Add-Content -Path $guardLog -Value $line -Encoding UTF8 -ErrorAction SilentlyContinue
}

function Get-GitHubToken {
  if ($env:GH_TOKEN) { return $env:GH_TOKEN }
  try {
    $cred = "protocol=https`nhost=github.com`n`n" | git credential fill 2>$null
    $raw = ($cred | Where-Object { $_ -like "password=*" } | Select-Object -First 1)
    if ($raw) { return $raw.Substring(9) }
  } catch { }
  $f = Join-Path $guardDir "gh_token.txt"
  if (Test-Path $f) { return (Get-Content $f -Raw).Trim() }
  return ""
}

function Restore-Project {
  $token = Get-GitHubToken
  if (-not $token) { throw "拿不到 GitHub 令牌（git credential 与 gh_token.txt 都不可用）" }
  $headers = @{
    Authorization = "Bearer $token"
    "User-Agent"  = "ln-cxcy-guard"
    Accept        = "application/vnd.github+json"
  }
  $zip = Join-Path $guardDir "repo.zip"
  $tmp = Join-Path $guardDir "extract"
  if (Test-Path $tmp) { Remove-Item $tmp -Recurse -Force -ErrorAction SilentlyContinue }
  if (Test-Path $zip) { Remove-Item $zip -Force -ErrorAction SilentlyContinue }
  Invoke-WebRequest -Uri ("https://api.github.com/repos/" + $repo + "/zipball/main") -Headers $headers -OutFile $zip -UseBasicParsing -TimeoutSec 180
  Expand-Archive -Path $zip -DestinationPath $tmp -Force
  $inner = Get-ChildItem $tmp -Directory | Select-Object -First 1
  if (-not $inner) { throw "压缩包解压后没有目录" }
  New-Item -ItemType Directory -Path $project -Force | Out-Null
  robocopy $inner.FullName $project /E /NFL /NDL /NJH /NJS /NP | Out-Null
  Remove-Item $tmp -Recurse -Force -ErrorAction SilentlyContinue
  Remove-Item $zip -Force -ErrorAction SilentlyContinue
  $count = (Get-ChildItem $project -Recurse -File -Force | Where-Object { $_.FullName -notmatch "\\logs\\" }).Count
  Write-GuardLog ("已从 GitHub 恢复项目（{0} 个文件）" -f $count)
}

$mutex = New-Object System.Threading.Mutex($false, "LN_CXCY_SYNC_GUARD_MUTEX")
$owned = $false
try { $owned = $mutex.WaitOne(0) } catch { $owned = $true }
if (-not $owned) { Write-GuardLog "已有同步实例在运行，跳过本次"; exit 0 }

try {
  $entry = Join-Path $project "每日同步并推送.ps1"
  $scraper = Join-Path $project "scraper\scrape.py"
  if (-not (Test-Path $entry) -or -not (Test-Path $scraper)) {
    Write-GuardLog "检测到项目文件缺失，开始自愈"
    Restore-Project
  }
  if (-not (Test-Path $entry)) { throw "恢复后仍未找到同步脚本" }

  $argStr = '-NoProfile -WindowStyle Hidden -ExecutionPolicy Bypass -File "' + $entry + '"'
  if ($Force) { $argStr += " -Force" }
  if ($LogonGuard) { $argStr += " -LogonGuard" }
  $p = Start-Process -FilePath "powershell.exe" -ArgumentList $argStr -WindowStyle Hidden -Wait -PassThru
  Write-GuardLog ("同步结束，退出码 {0}" -f $p.ExitCode)
  exit $p.ExitCode
} catch {
  Write-GuardLog ("同步失败: " + $_.Exception.Message)
  exit 1
} finally {
  if ($owned) { try { $mutex.ReleaseMutex() } catch { } }
  try { $mutex.Dispose() } catch { }
}
'''

installer = r'''# 安装/更新本机守卫生根：把 sync_guard.ps1 放到 %LOCALAPPDATA%\LN-CXCY，
# 让两个计划任务与开机启动项都改调守卫（守卫内部会自愈项目并转发给同步脚本）。
$ErrorActionPreference = "Stop"
$guardDir = Join-Path $env:LOCALAPPDATA "LN-CXCY"
New-Item -ItemType Directory -Path $guardDir -Force | Out-Null
$guard = Join-Path $guardDir "guard.ps1"
Copy-Item (Join-Path $PSScriptRoot "sync_guard.ps1") $guard -Force
Write-Output ("守卫已安装: " + $guard)

# 1) 开机补跑启动项
$vbs = Join-Path $env:APPDATA "Microsoft\Windows\Start Menu\Programs\Startup\开机补跑.vbs"
$cmd = 'powershell.exe -NoProfile -WindowStyle Hidden -ExecutionPolicy Bypass -File "' + $guard + '" -LogonGuard'
$vbsText = "Set sh = CreateObject(""WScript.Shell"")`r`nsh.Run """ + $cmd.Replace('"', '""') + """, 0, False`r`n"
[IO.File]::WriteAllText($vbs, $vbsText, [Text.Encoding]::GetEncoding(936))
Write-Output ("启动项已更新: " + $vbs)

# 2) 两个每日计划任务
$argStr = '-NoProfile -WindowStyle Hidden -ExecutionPolicy Bypass -File "' + $guard + '"'
$act = New-ScheduledTaskAction -Execute "powershell.exe" -Argument $argStr
$set = New-ScheduledTaskSettingsSet -StartWhenAvailable -ExecutionTimeLimit (New-TimeSpan -Minutes 40) -MultipleInstances IgnoreNew
$descs = @{
  "LN-CXCY-GitHubSync"    = "辽宁省创新创业大赛：每天 08:00 同步（守卫自愈 + 备份发布）"
  "LN-CXCY-GitHubSync-20" = "辽宁省创新创业大赛：每天 20:00 同步（守卫自愈 + 备份发布）"
}
foreach ($pair in @(@{n="LN-CXCY-GitHubSync"; t="08:00"}, @{n="LN-CXCY-GitHubSync-20"; t="20:00"})) {
  $trg = New-ScheduledTaskTrigger -Daily -At $pair.t
  Register-ScheduledTask -TaskName $pair.n -Action $act -Trigger $trg -Settings $set -Force -Description $descs[$pair.n] | Out-Null
  $info = Get-ScheduledTaskInfo -TaskName $pair.n
  Write-Output ("计划任务已更新: {0} 下次 {1}" -f $pair.n, $info.NextRunTime)
}
'''

for name, text in (("sync_guard.ps1", guard), ("install_guard.ps1", installer)):
    path = ROOT / "tools" / name
    path.write_bytes(b"\xef\xbb\xbf" + text.replace("\n", "\r\n").encode("utf-8"))
    print("written", path, path.stat().st_size)
