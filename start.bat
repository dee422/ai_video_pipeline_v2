@echo off
chcp 65001 >nul
cd /d "%~dp0"
echo Starting ai_video_pipeline_v2...
echo.
C:\Users\deejo\AppData\Local\Programs\Python\Python310\python.exe app.py
pause
