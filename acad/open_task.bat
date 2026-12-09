@echo off
del /q C:\Users\Public\BSERT\open.log 2>nul
powershell -NoProfile -ExecutionPolicy Bypass -Command "$a=New-ScheduledTaskAction -Execute 'powershell.exe' -Argument '-NoProfile -ExecutionPolicy Bypass -WindowStyle Hidden -File C:\Users\Public\BSERT\acad\open_in_acad.ps1'; $p=New-ScheduledTaskPrincipal -UserId 'a' -LogonType Interactive; Register-ScheduledTask -TaskName 'BSERTOpen' -Action $a -Principal $p -Force | Out-Null; Start-ScheduledTask -TaskName 'BSERTOpen'; 'open task started'"
