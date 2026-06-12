"""
Download LatentSync 1.5 models with proxy support
"""
import os
import sys

BASE = os.path.dirname(os.path.abspath(__file__))
LS_DIR = os.path.join(BASE, "LatentSync")
CKPT_DIR = os.path.join(LS_DIR, "checkpoints")
WHISPER_DIR = os.path.join(CKPT_DIR, "whisper")
os.makedirs(WHISPER_DIR, exist_ok=True)

# Try to import huggingface_hub
try:
    from huggingface_hub import hf_hub_download
except ImportError:
    print("Installing huggingface_hub...")
    import subprocess
    subprocess.check_call([sys.executable, "-m", "pip", "install", "huggingface_hub"])
    from huggingface_hub import hf_hub_download

# Use mirror if needed
os.environ.setdefault("HF_ENDPOINT", "https://hf-mirror.com")

print("=" * 50)
print("LatentSync 1.5 Model Downloader")
print("=" * 50)

# 1. LatentSync UNet checkpoint
print("\n[1/2] Downloading latentsync_unet.pt (v1.5)...")
target = os.path.join(CKPT_DIR, "latentsync_unet.pt")
if os.path.exists(target) and os.path.getsize(target) > 100 * 1024 * 1024:
    print(f"  [SKIP] Already exists ({os.path.getsize(target) / 1024 / 1024:.0f} MB)")
else:
    for repo in ["ByteDance/LatentSync-1.5", "ByteDance/LatentSync"]:
        try:
            path = hf_hub_download(repo_id=repo, filename="latentsync_unet.pt", local_dir=CKPT_DIR)
            print(f"  [OK] {path}")
            break
        except Exception as e:
            print(f"  [FAIL from {repo}]: {e}")
    else:
        print("  All download attempts failed!")

# 2. Whisper tiny model
print("\n[2/2] Downloading whisper/tiny.pt...")
target = os.path.join(WHISPER_DIR, "tiny.pt")
if os.path.exists(target) and os.path.getsize(target) > 10 * 1024 * 1024:
    print(f"  [SKIP] Already exists ({os.path.getsize(target) / 1024 / 1024:.0f} MB)")
else:
    try:
        path = hf_hub_download(repo_id="openai/whisper", filename="tiny.pt", local_dir=WHISPER_DIR)
        print(f"  [OK] {path}")
    except Exception as e:
        print(f"  [FAIL]: {e}")
        # Fallback: direct download
        print("  Trying direct download...")
        import urllib.request
        url = "https://openaipublic.azureedge.net/main/whisper/models/65147644a518d12f04e32d6f3b15436363bddce7/tiny.pt"
        try:
            urllib.request.urlretrieve(url, target)
            print(f"  [OK] Direct download")
        except Exception as e2:
            print(f"  [FAIL]: {e2}")

# 3. VAE model (will be auto-downloaded by diffusers, but we pre-download)
print("\n[3/3] Pre-downloading SD VAE...")
try:
    from diffusers import AutoencoderKL
    vae = AutoencoderKL.from_pretrained("stabilityai/sd-vae-ft-mse")
    del vae
    print("  [OK] VAE cached")
except Exception as e:
    print(f"  [WARN] VAE pre-download failed (will retry at runtime): {e}")

print("\n" + "=" * 50)
print("Model download complete!")
print("=" * 50)
