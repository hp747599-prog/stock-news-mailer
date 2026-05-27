# 注册 Windows 计划任务：每日定时发送股市新闻邮件
# 使用方法：以管理员身份运行 PowerShell，执行此脚本
#   powershell -ExecutionPolicy Bypass -File setup_task.ps1
#
# 如需修改发送时间，更改下面的 $sendTime（格式 HH:MM）

$sendTime = "08:30"

$python = (Get-Command python).Source
if (-not $python) {
    Write-Error "未找到 Python，请确认已安装并添加到 PATH"
    exit 1
}

$scriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$mainScript = Join-Path $scriptDir "main.py"

if (-not (Test-Path $mainScript)) {
    Write-Error "找不到 main.py: $mainScript"
    exit 1
}

$taskName = "StockNewsMailer"

# 删除旧任务（如果存在）
$existing = Get-ScheduledTask -TaskName $taskName -ErrorAction SilentlyContinue
if ($existing) {
    Write-Host "删除已有的计划任务: $taskName"
    Unregister-ScheduledTask -TaskName $taskName -Confirm:$false
}

$action = New-ScheduledTaskAction -Execute $python `
    -Argument "`"$mainScript`"" `
    -WorkingDirectory $scriptDir

$trigger = New-ScheduledTaskTrigger -Daily -At $sendTime

$principal = New-ScheduledTaskPrincipal -UserId $env:USERNAME -RunLevel Limited

$settings = New-ScheduledTaskSettingsSet `
    -StartWhenAvailable `
    -AllowStartIfOnBatteries `
    -DontStopIfGoingOnBatteries `
    -MultipleInstances IgnoreNew

Register-ScheduledTask -TaskName $taskName `
    -Action $action `
    -Trigger $trigger `
    -Principal $principal `
    -Settings $settings `
    -Description "每日股市新闻邮件 ($sendTime)"

Write-Host ""
Write-Host "计划任务 '$taskName' 已注册，每天 $sendTime 自动运行" -ForegroundColor Green
Write-Host "  脚本路径: $mainScript" -ForegroundColor Gray
Write-Host "  Python:    $python" -ForegroundColor Gray
Write-Host ""
Write-Host "手动测试运行: schtasks /Run /TN '$taskName'" -ForegroundColor Yellow

# 查看已注册的任务
Write-Host ""
Write-Host "已注册的任务详情:" -ForegroundColor Cyan
Get-ScheduledTask -TaskName $taskName | Format-List TaskName, State, Actions, Triggers
