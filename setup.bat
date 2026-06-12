@echo off
chcp 65001 >nul
setlocal enabledelayedexpansion

set PYTHON=C:\Users\deejo\AppData\Local\Programs\Python\Python310\python.exe
set BASE=%~dp0
set PROXY=http://127.0.0.1:10809

echo ========================================
echo   V2 一键安装脚本
echo   SadTalker + LatentSync 1.5
echo ========================================
echo.

:: ========== 1. 复制 SadTalker ==========
echo [1/6] 检查 SadTalker...
if not exist "%BASE%sadtalker" (
    if exist "D:\PixelSmile\ai_video_pipeline\sadtalker" (
        echo   从 v1 复制 SadTalker...
        xcopy "D:\PixelSmile\ai_video_pipeline\sadtalker" "%BASE%sadtalker" /E /I /Q /Y
        echo   完成
    ) else (
        echo   [ERROR] 找不到 v1 的 SadTalker！
        pause
        exit /b 1
    )
) else (
    echo   SadTalker 已存在，跳过
)

:: ========== 2. 创建 SadTalker venv ==========
echo.
echo [2/6] 创建 SadTalker 虚拟环境...
if not exist "%BASE%sadtalker_env\Scripts\python.exe" (
    "%PYTHON%" -m venv "%BASE%sadtalker_env"
    "%BASE%sadtalker_env\Scripts\python.exe" -m pip install --upgrade pip -q
    echo   安装 SadTalker 依赖...
    "%BASE%sadtalker_env\Scripts\python.exe" -m pip install -q numpy==1.23.4 face_alignment==1.3.5 "imageio==2.19.3" imageio-ffmpeg==0.4.7 "librosa==0.9.2" numba resampy==0.3.1 pydub==0.25.1 "scipy==1.10.1" "kornia==0.6.8" tqdm yacs==0.1.8 pyyaml joblib==1.1.0 "scikit-image==0.19.3" "basicsr==1.4.2" facexlib==0.3.0 gradio gfpgan av safetensors
    echo   SadTalker 依赖安装完成
) else (
    echo   SadTalker venv 已存在，跳过
)

:: ========== 3. 创建 LatentSync venv ==========
echo.
echo [3/6] 创建 LatentSync 虚拟环境...
if not exist "%BASE%latentsync_env\Scripts\python.exe" (
    "%PYTHON%" -m venv "%BASE%latentsync_env"
    "%BASE%latentsync_env\Scripts\python.exe" -m pip install --upgrade pip -q
    echo   安装 LatentSync 依赖...
    "%BASE%latentsync_env\Scripts\python.exe" -m pip install -q torch==2.5.1 torchvision==0.20.1 --extra-index-url https://download.pytorch.org/whl/cu121
    "%BASE%latentsync_env\Scripts\python.exe" -m pip install -q diffusers==0.32.2 transformers==4.48.0 decord==0.6.0 accelerate==0.26.1 einops==0.7.0 omegaconf==2.3.0 opencv-python==4.9.0.80 mediapipe==0.10.11 python_speech_features==0.6 librosa==0.10.1 scenedetect==0.6.1 ffmpeg-python==0.2.0 imageio==2.31.1 imageio-ffmpeg==0.5.1 lpips==0.1.4 face-alignment==1.4.1 gradio==5.24.0 huggingface-hub==0.30.2 numpy==1.26.4 kornia==0.8.0 insightface==0.7.3 onnxruntime-gpu==1.21.0 DeepCache==0.1.1
    echo   LatentSync 依赖安装完成
) else (
    echo   LatentSync venv 已存在，跳过
)

:: ========== 4. 安装主 venv 依赖 ==========
echo.
echo [4/6] 安装主程序依赖...
"%PYTHON%" -m pip install -q gradio Pillow imageio-ffmpeg

:: ========== 5. 下载 LatentSync 模型 ==========
echo.
echo [5/6] 下载 LatentSync 1.5 模型...

:: 创建下载脚本
set DL_SCRIPT=%BASE%_download_ls.py
(
echo import os, sys
echo sys.path.insert(0, r"%BASE%latentsync_env\Lib\site-packages"^)
echo from huggingface_hub import hf_hub_download
echo 
echo LS_DIR = r"%BASE%LatentSync"
echo CKPT_DIR = os.path.join(LS_DIR, "checkpoints"^)
echo WHISPER_DIR = os.path.join(CKPT_DIR, "whisper"^)
echo os.makedirs(WHISPER_DIR, exist_ok=True^)
echo 
echo # LatentSync 1.5 UNet checkpoint
echo print("[1/2] Downloading latentsync_unet.pt (v1.5^)...")
echo try:
echo     path = hf_hub_download(repo_id="ByteDance/LatentSync-1.5", filename="latentsync_unet.pt", local_dir=CKPT_DIR^)
echo     print(f"  OK: {path}"^)
echo except Exception as e:
echo     print(f"  FAIL: {e}"^)
echo     print("  Trying alternate URL...")
echo     # Fallback: try downloading from the general LatentSync repo
echo     path = hf_hub_download(repo_id="ByteDance/LatentSync", filename="latentsync_unet.pt", local_dir=CKPT_DIR^)
echo     print(f"  OK: {path}"^)
echo 
echo # Whisper tiny model
echo print("[2/2] Downloading whisper/tiny.pt...")
echo try:
echo     path = hf_hub_download(repo_id="openai/whisper", filename="tiny.pt", local_dir=WHISPER_DIR^)
echo     print(f"  OK: {path}"^)
echo except Exception as e:
echo     print(f"  FAIL: {e}"^)
echo 
echo print("Done!"^)
) > "%DL_SCRIPT%"

set HF_ENDPOINT=https://hf-mirror.com
"%BASE%latentsync_env\Scripts\python.exe" "%DL_SCRIPT%"

:: ========== 6. 验证 ==========
echo.
echo [6/6] 验证安装...
echo.

if exist "%BASE%sadtalker\inference.py" (
    echo   [OK] SadTalker
) else (
    echo   [FAIL] SadTalker
)

if exist "%BASE%sadtalker\checkpoints\SadTalker_V0.0.2_256.safetensors" (
    echo   [OK] SadTalker models
) else (
    echo   [FAIL] SadTalker models
)

if exist "%BASE%sadtalker_env\Scripts\python.exe" (
    echo   [OK] SadTalker venv
) else (
    echo   [FAIL] SadTalker venv
)

if exist "%BASE%LatentSync\scripts\inference.py" (
    echo   [OK] LatentSync code
) else (
    echo   [FAIL] LatentSync code
)

if exist "%BASE%LatentSync\checkpoints\latentsync_unet.pt" (
    echo   [OK] LatentSync model
) else (
    echo   [FAIL] LatentSync model
)

if exist "%BASE%LatentSync\checkpoints\whisper\tiny.pt" (
    echo   [OK] Whisper tiny model
) else (
    echo   [FAIL] Whisper tiny model
)

if exist "%BASE%latentsync_env\Scripts\python.exe" (
    echo   [OK] LatentSync venv
) else (
    echo   [FAIL] LatentSync venv
)

echo.
echo ========================================
echo   安装完成!
echo   启动方式: python app.py
echo   或双击 start.bat
echo ========================================
pause
