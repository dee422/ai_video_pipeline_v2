# Virtual Anchor Generator v2

**SadTalker + LatentSync** pipeline for generating lip-synced talking head videos from a single image and audio file.

![Architecture](https://img.shields.io/badge/Pipeline-SadTalker%20%E2%86%92%20LatentSync-blue)
![Python](https://img.shields.io/badge/Python-3.10-green)
![License](https://img.shields.io/badge/License-MIT-yellow)

## Features

- **High-quality lip sync**: LatentSync (ByteDance) provides state-of-the-art lip synchronization based on Stable Diffusion
- **Talking head generation**: SadTalker generates natural head motion from a single photo
- **8GB VRAM**: Runs on consumer GPUs (RTX 3070 laptop, RTX 3060, etc.)
- **Gradio UI**: Easy-to-use web interface with Chinese labels
- **Multiple presets**: High quality, natural motion, fast preview, best quality
- **Image support**: PNG, JPG, JPEG, WebP

## Architecture

```
Input Image + Audio
       │
       ▼
┌──────────────┐
│   SadTalker  │  3DMM-based talking head generation
│  (extfull)   │  Freezes head pose, animates expressions
└──────┬───────┘
       │ Generated talking head video
       ▼
┌──────────────┐
│  LatentSync  │  Diffusion-based lip sync refinement
│   (v1.5)     │  256x256, DeepCache acceleration
└──────┬───────┘
       │
       ▼
  Output Video
```

## System Requirements

- **OS**: Windows 10/11
- **Python**: 3.10+
- **GPU**: NVIDIA GPU with 8GB+ VRAM
- **CUDA**: 11.8 or 12.1
- **RAM**: 16GB+

## Installation

### 1. Clone the repository

```bash
git clone https://github.com/YOUR_USERNAME/ai_video_pipeline_v2.git
cd ai_video_pipeline_v2
```

### 2. Install dependencies

```bash
# Core dependencies
pip install torch torchvision --index-url https://download.pytorch.org/whl/cu121
pip install gradio pillow numpy scipy

# SadTalker dependencies
pip install facexlib basicsr gfpgan safetensors imageio-ffmpeg
pip install dlib opencv-python scikit-image librosa pydub

# LatentSync dependencies
pip install diffusers DeepCache mediapipe transformers omegaconf
pip install decord kornia python_speech_features huggingface-hub
```

### 3. Download SadTalker models

Download SadTalker pretrained models from:
- [SadTalker checkpoints](https://github.com/OpenTalker/SadTalker#download-the-pretrained-models)
- Place in `sadtalker/checkpoints/`
- Place GFPGAN models in `sadtalker/gfpgan/`

### 4. Download LatentSync models

Run the download script (requires proxy for HuggingFace):

```bash
# Set proxy if needed
set HTTP_PROXY=http://127.0.0.1:10809
set HTTPS_PROXY=http://127.0.0.1:10809

python download_models.py
```

Or manually download:
- `latentsync_unet.pt` from [ByteDance/LatentSync-1.5](https://huggingface.co/ByteDance/LatentSync-1.5)
  → Place in `LatentSync/checkpoints/latentsync_unet.pt`
- `tiny.pt` from [openai/whisper](https://huggingface.co/openai/whisper)
  → Place in `LatentSync/checkpoints/whisper/tiny.pt`

> **Note**: The SD VAE model (`stabilityai/sd-vae-ft-mse`) will be auto-downloaded on first run.

### 5. Clone LatentSync code

```bash
cd ai_video_pipeline_v2
git clone https://github.com/bytedance/LatentSync.git
```

## Usage

### Start the UI

```bash
# Windows
start.bat

# Or manually
python app.py
```

Open `http://localhost:7860` in your browser.

### Presets

| Preset | Description | LatentSync |
|--------|-------------|------------|
| High Quality (Recommended) | Balanced quality and speed | Enabled |
| Natural Motion | Subtle head movement (fix_head off) | Enabled |
| Fast Preview | Quick generation, no lip sync | Disabled |
| Best Quality (Slow) | Maximum quality, slow | Enabled |

### Key Parameters

#### SadTalker
- **Preprocess Mode**: `extfull` (most stable) recommended
- **Expression Scale**: 1.0-1.5, higher = more expressive
- **Head Pose**: 0-45, controls head motion style
- **Fix Head**: Freezes head pose (recommended to avoid head-body inconsistency)
- **Face Enhancer (GFPGAN)**: Upscales face quality

#### LatentSync
- **Guidance Scale**: 1.0-3.0, higher = more lip movement (may cause jitter)
- **Inference Steps**: 10-50, higher = better quality but slower
- **Seed**: -1 for random, fixed value for reproducible results

## Tips

1. **Head-body consistency**: Use face close-up images to avoid visible body inconsistency
2. **Image format**: Supports PNG, JPG, JPEG, WebP
3. **Fix Head mode**: Only freezes head pose angles, 3DMM rendering may still cause slight displacement - this is a SadTalker limitation
4. **LatentSync speed**: Enable DeepCache for ~2-3x speedup
5. **First run**: SD VAE model auto-downloads (~500MB), subsequent runs are faster

## Project Structure

```
ai_video_pipeline_v2/
├── app.py                  # Gradio UI (Chinese)
├── run.py                  # Pipeline orchestration
├── config.py               # Path configuration
├── start.bat               # Launch script
├── setup.bat               # Install script
├── download_models.py      # Model download helper
├── download_latentsync.bat # LatentSync model download
├── inputs/                 # Input images and audio
├── outputs/                # Generated videos
├── sadtalker/              # SadTalker (submodule)
│   ├── checkpoints/        # SadTalker models (not in git)
│   ├── gfpgan/             # GFPGAN models (not in git)
│   └── src/                # SadTalker source
└── LatentSync/             # LatentSync (submodule)
    ├── checkpoints/        # LatentSync models (not in git)
    ├── scripts/            # LatentSync scripts
    └── configs/            # LatentSync configs
```

## Known Limitations

- **SadTalker**: Cannot 100% eliminate head movement in "fix head" mode (3DMM limitation)
- **SadTalker**: Single image input - no body animation, only head/face
- **LatentSync 1.5**: 256x256 resolution, good for lip sync but not full-frame quality
- **VRAM**: 8GB minimum, LatentSync may OOM on larger videos

## Acknowledgments

- [SadTalker](https://github.com/OpenTalker/SadTalker) - CVPR 2023
- [LatentSync](https://github.com/bytedance/LatentSync) - ByteDance, arXiv 2024
- [GFPGAN](https://github.com/TencentARC/GFPGAN) - Face restoration
- [DeepCache](https://github.com/horslc/DeepCache) - Diffusion acceleration

## License

This project integrates components under various licenses. See individual subprojects for details.
