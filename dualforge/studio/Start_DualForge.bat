@echo off
title DualForge Studio
cd /d "%~dp0"
where node >nul 2>nul
if errorlevel 1 (
  echo Node is not installed on this computer. Get it from https://nodejs.org and start this again.
  pause
  exit /b 1
)
node server.js
pause
