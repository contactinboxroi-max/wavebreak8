@echo off
REM reskin_daily.bat - the scheduled entry point for the brand re-skin.
REM
REM ============================ CURRENTLY DEACTIVATED ============================
REM The scheduled task was REMOVED on 2026-09-19 once the work was done: 16 of 18 listings
REM were re-skinned and the remaining 2 (pro-dive, dive-nav) are excluded from the batch and
REM need a human pass. So the task had nothing left to do, and a daily unattended `--commit`
REM job with no work is a standing write capability with no purpose.
REM
REM TO BRING IT BACK, for a future batch:
REM   $a = New-ScheduledTaskAction -Execute "reskin_daily.bat" -WorkingDirectory "%~dp0."
REM   $t = New-ScheduledTaskTrigger -Daily -At 10:00
REM   Register-ScheduledTask -TaskName "wavebreak8-reskin" -Action $a -Trigger $t -Force
REM
REM TO CHECK WHAT IT DID WHEN IT WAS LIVE: the journal, not this log.
REM   python reskin_apply.py --status      what is re-skinned, what is left
REM   python journal.py --tail 20          every action it actually committed
REM ==============================================================================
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

