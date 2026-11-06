@echo off
title Mawang Return - Sync Latest Prices

echo ========================================================
echo    Mawang Return - Sync Latest Prices from Logistics DB
echo ========================================================
echo.
cd /d "%~dp0"
echo [1/3] Reading latest prices from N: CollagenLab DB...
python sync_latest_prices_from_db.py
if %ERRORLEVEL% NEQ 0 (
    echo [ERROR] Failed to read DB from N: drive!
    pause
    exit /b
)

echo.
echo [2/3] Building index.html...
python build_index.py

echo.
echo [3/3] Success! Latest prices synced.
echo.
echo ========================================================
echo    Sync completed successfully! Press any key.
echo ========================================================
pause
