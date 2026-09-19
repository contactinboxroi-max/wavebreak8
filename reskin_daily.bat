@echo off
REM reskin_daily.bat - the scheduled entry point for the brand re-skin.
REM
REM WHY A WRAPPER RATHER THAN A TASK THAT CALLS PYTHON DIRECTLY: the output has to land
REM somewhere the owner can read afterwards. A task that runs silently and forgot to write
REM anything is indistinguishable from a task that did not run, which is the same
REM "0 aspects" shape this repo keeps catching.
REM
REM IT RUNS THE BATCH IN UNATTENDED MODE. That arms the write gate, which FAILS CLOSED: a write
REM with no declared autonomy context is refused rather than allowed. The scoped MEDIA grant is
REM what lets the re-skin through, and every other class still wants a human.
REM
REM TO STOP IT: schtasks /Delete /TN "wavebreak8-reskin" /F
REM TO SEE WHAT IT DID: type the log, or run  python reskin_apply.py --status

cd /d "%~dp0"
set WAVEBREAK_UNATTENDED=1

echo. >> reskin_daily.log
echo ================ %DATE% %TIME% ================ >> reskin_daily.log
python reskin_batch.py --commit --unattended >> reskin_daily.log 2>&1
echo exit=%ERRORLEVEL% >> reskin_daily.log
