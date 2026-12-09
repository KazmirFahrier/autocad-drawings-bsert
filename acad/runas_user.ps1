# Runs a .bat in the logged-in user's session (user "a") through a one-off scheduled task.
param([string]$Name, [string]$Bat)
$a = New-ScheduledTaskAction -Execute 'cmd.exe' -Argument "/c `"$Bat`""
$p = New-ScheduledTaskPrincipal -UserId 'a' -LogonType Interactive
Register-ScheduledTask -TaskName $Name -Action $a -Principal $p -Force | Out-Null
Start-ScheduledTask -TaskName $Name
"started $Name"
