@echo off
set ROOT=C:\Users\Public\BSERT
set ACC=C:\Program Files\Autodesk\AutoCAD 2027\accoreconsole.exe
for %%F in ("%ROOT%\dwg\*.dwg") do "%ACC%" /i "%%F" /s "%ROOT%\acad\to_pdf.scr" /l en-US > "%ROOT%\pdf\%%~nF.log" 2>&1
