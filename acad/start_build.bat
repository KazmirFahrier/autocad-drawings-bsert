@echo off
del /q C:\Users\Public\BSERT\build.done 2>nul
powershell -NoProfile -ExecutionPolicy Bypass -File C:\Users\Public\BSERT\acad\run_build_task.ps1
