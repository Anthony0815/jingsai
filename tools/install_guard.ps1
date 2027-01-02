# 安装/更新本机守卫生根：把 sync_guard.ps1 放到 %LOCALAPPDATA%\LN-CXCY，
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
