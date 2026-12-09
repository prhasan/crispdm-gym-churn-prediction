@echo off
rem Run a RapidMiner .rmp headlessly:  run_process.bat "C:\path\to\process.rmp"
cd /d "C:\Program Files\RapidMiner\RapidMiner Studio"
call "C:\Program Files\RapidMiner\RapidMiner Studio\scripts\rapidminer-batch.bat" -f "%~1"
echo EXITCODE=%ERRORLEVEL%
