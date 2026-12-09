# Runs build_set.bat in the logged-in user's session (accoreconsole fails as SYSTEM).
$a = New-ScheduledTaskAction -Execute 'cmd.exe' -Argument '/c C:\Users\Public\BSERT\acad\build_set.bat > C:\Users\Public\BSERT\build.log 2>&1 & echo done > C:\Users\Public\BSERT\build.done'
$p = New-ScheduledTaskPrincipal -UserId 'a' -LogonType Interactive
Register-ScheduledTask -TaskName 'BSERTBuild' -Action $a -Principal $p -Force | Out-Null
Start-ScheduledTask -TaskName 'BSERTBuild'
"task started"
