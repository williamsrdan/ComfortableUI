@echo off
rem Opens ComfortableUI without Claude (no internet needed). See OFFLINE.md.
powershell -NoProfile -ExecutionPolicy Bypass -WindowStyle Hidden -File "%~dp0offline.ps1"
