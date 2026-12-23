@echo off
cd /d "%~dp0"
where py >nul 2>nul && (py -3 studio.py & goto end)
where python >nul 2>nul && (python studio.py & goto end)
echo Python is not installed. Get it from https://www.python.org/downloads/ and tick "Add Python to PATH".
:end
pause
