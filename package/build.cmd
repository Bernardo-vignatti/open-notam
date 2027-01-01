@echo off
rem Double-click: builds the add-on with the MSFS 2020 SDK and puts it in the Community folder.
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0build.ps1" %*
pause
