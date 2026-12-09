@echo off
rem Builds DWG (AutoCAD 2018 format) and PDF sheets from the DXF files, headless.
rem Usage: double-click, or run from any folder. Needs AutoCAD Electrical 2027 installed.
setlocal
set ROOT=%~dp0..
set ACC=
for /d %%D in ("C:\Program Files\Autodesk\AutoCAD 20*") do if exist "%%D\accoreconsole.exe" set ACC=%%D\accoreconsole.exe
if "%ACC%"=="" (echo accoreconsole.exe not found & exit /b 1)
echo Using %ACC%
if not exist "%ROOT%\dwg" mkdir "%ROOT%\dwg"
if not exist "%ROOT%\pdf" mkdir "%ROOT%\pdf"
for %%F in ("%ROOT%\dxf\*.dxf") do (
  echo === %%~nF
  "%ACC%" /i "%%F" /s "%ROOT%\acad\to_dwg.scr" /l en-US > "%ROOT%\dwg\%%~nF.log" 2>&1
)
for %%F in ("%ROOT%\dwg\*.dwg") do (
  "%ACC%" /i "%%F" /s "%ROOT%\acad\to_pdf.scr" /l en-US > "%ROOT%\pdf\%%~nF.log" 2>&1
)
dir /b "%ROOT%\dwg\*.dwg" "%ROOT%\pdf\*.pdf"
endlocal
