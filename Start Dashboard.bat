@echo off
REM Double-click to launch the wavebreak8 store dashboard.
REM Opens http://localhost:8000 in your browser and keeps running here.
REM Close this window to stop the dashboard.
cd /d "%~dp0"
title wavebreak8 dashboard - close window to stop
python dashboard.py
pause
