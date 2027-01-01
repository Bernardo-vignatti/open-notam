@echo off
rem Double-click: makes what changed, tests it and puts the add-on in the simulator. See scripts/play.mjs.
cd /d "%~dp0"
where node >nul 2>nul || (echo Install Node.js first: winget install OpenJS.NodeJS.LTS & pause & exit /b 1)
if not exist node_modules call npm install
node scripts\play.mjs %*
pause
