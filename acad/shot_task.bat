@echo off
del /q C:\Users\Public\BSERT\acad_screen.png 2>nul
powershell -NoProfile -ExecutionPolicy Bypass -Command "$a=New-ScheduledTaskAction -Execute 'powershell.exe' -Argument '-NoProfile -ExecutionPolicy Bypass -WindowStyle Hidden -File C:\Users\Public\BSERT\acad\shot.ps1'; $p=New-ScheduledTaskPrincipal -UserId 'a' -LogonType Interactive; Register-ScheduledTask -TaskName 'BSERTShot' -Action $a -Principal $p -Force | Out-Null; Start-ScheduledTask -TaskName 'BSERTShot'"
