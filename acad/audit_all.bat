@echo off
rem Runs AutoCAD AUDIT (no fixes) on every DWG of the last build; one log per sheet.
set ACC=C:\Program Files\Autodesk\AutoCAD 2027\accoreconsole.exe
set /p RUN=<C:\Users\Public\BSERT\last_run.txt
if not exist C:\Users\Public\BSERT\auditlogs mkdir C:\Users\Public\BSERT\auditlogs
for %%F in ("%RUN%\dwg\*.dwg") do "%ACC%" /i "%%F" /s C:\Users\Public\BSERT\acad\audit.scr /l en-US /readonly > "C:\Users\Public\BSERT\auditlogs\%%~nF.log" 2>&1
echo done> C:\Users\Public\BSERT\auditlogs\done.txt
