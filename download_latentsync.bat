@echo off
chcp 65001 >nul
cd /d "%~dp0"
echo ========================================
echo   LatentSync 1.5 Model Downloader
echo ========================================
echo.

set HTTP_PROXY=http://127.0.0.1:10809
set HTTPS_PROXY=http://127.0.0.1:10809

C:\Users\deejo\AppData\Local\Programs\Python\Python310\python.exe _dl.py

echo.
echo ========================================
if exist "LatentSync\checkpoints\latentsync_unet.pt" (
    echo   [OK] latentsync_unet.pt downloaded
) else (
    echo   [FAIL] latentsync_unet.pt not found
)
if exist "LatentSync\checkpoints\whisper\tiny.pt" (
    echo   [OK] whisper tiny.pt downloaded
) else (
    echo   [FAIL] whisper tiny.pt not found
)
echo ========================================
pause
