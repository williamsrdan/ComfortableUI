@echo off
title ComfortableUI setup
cd /d "%~dp0"
if not exist "%~dp0app\scripts\setup.ps1" (
  echo Please extract the whole zip file first ^(right-click it, Extract All^), then run Install.bat from the extracted folder.
  pause
  exit /b 1
)
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0app\scripts\setup.ps1"
if errorlevel 1 pause
