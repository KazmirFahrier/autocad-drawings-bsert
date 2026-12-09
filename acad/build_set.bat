@echo off
rem Builds DWG (AutoCAD 2018 format) and PDF sheets from the DXF files, headless.
rem Each run writes to a fresh folder runs\<timestamp>\ so nothing is ever overwritten
rem (accoreconsole waits forever on an overwrite prompt). Needs AutoCAD 2027 installed.
setlocal
set ROOT=%~dp0..
set ACC=
for /d %%D in ("C:\Program Files\Autodesk\AutoCAD 20*") do if exist "%%D\accoreconsole.exe" set ACC=%%D\accoreconsole.exe
if "%ACC%"=="" (echo accoreconsole.exe not found & exit /b 1)
for /f %%T in ('powershell -NoProfile -Command "Get-Date -Format yyyyMMdd-HHmmss"') do set STAMP=%%T
set RUN=%ROOT%\runs\%STAMP%
mkdir "%RUN%\dxf" "%RUN%\dwg" "%RUN%\pdf"
copy /y "%ROOT%\dxf\*.dxf" "%RUN%\dxf\" >nul
echo Using %ACC%
echo Output %RUN%
for %%F in ("%RUN%\dxf\*.dxf") do (
  echo === dwg %%~nF
  "%ACC%" /i "%%F" /s "%ROOT%\acad\to_dwg.scr" /l en-US > "%RUN%\dwg\%%~nF.log" 2>&1
)
for %%F in ("%RUN%\dwg\*.dwg") do (
  echo === pdf %%~nF
  "%ACC%" /i "%%F" /s "%ROOT%\acad\to_pdf.scr" /l en-US > "%RUN%\pdf\%%~nF.log" 2>&1
)
dir /b "%RUN%\dwg\*.dwg" "%RUN%\pdf\*.pdf"
echo %RUN%> "%ROOT%\last_run.txt"
endlocal
