"""
ai_video_pipeline_v2 - run.py
Pipeline: SadTalker (talking head) -> LatentSync (lip sync)
"""
import os
import shutil
import subprocess
import sys
import time

sys.stdout.reconfigure(encoding='utf-8')
sys.stderr.reconfigure(encoding='utf-8')

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, BASE_DIR)
from config import *

try:
    import imageio_ffmpeg
    _ffmpeg_bin_dir = os.path.dirname(imageio_ffmpeg.get_ffmpeg_exe())
    os.environ["PATH"] = _ffmpeg_bin_dir + os.pathsep + os.environ.get("PATH", "")
except ImportError:
    pass

SAD_OUTPUT_DIR = os.path.join(OUTPUT_DIR, "sadtalker_runs")
FINAL_VIDEO = os.path.join(OUTPUT_DIR, "output.mp4")
os.makedirs(INPUT_DIR, exist_ok=True)
os.makedirs(OUTPUT_DIR, exist_ok=True)
os.makedirs(SAD_OUTPUT_DIR, exist_ok=True)

def _get_env_int(key, default):
    try: return int(os.environ.get(key, str(default)))
    except: return default

def _get_env_float(key, default):
    try: return float(os.environ.get(key, str(default)))
    except: return default

def _get_env_bool(key, default):
    val = os.environ.get(key, "1" if default else "0").strip().lower()
    return val in {"1", "true", "yes", "on"}

RESIZE = _get_env_int("RESIZE", 1)
FACE_BS = _get_env_int("FACE_BS", 4)
POSE_STYLE = _get_env_int("POSE_STYLE", 6)
EXPRESSION_SCALE = _get_env_float("EXPRESSION_SCALE", 1.2)
FIX_HEAD = _get_env_bool("FIX_HEAD", True)
PREPROCESS = os.environ.get("PREPROCESS", "extfull")
SMOOTH_FACE = _get_env_bool("SMOOTH_FACE", True)
USE_ENHANCER = _get_env_bool("USE_ENHANCER", True)
SAD_BATCH_SIZE = _get_env_int("SAD_BATCH_SIZE", 8)
RUN_LATENTSYNC = _get_env_bool("RUN_LATENTSYNC", True)
LS_GUIDANCE = _get_env_float("LS_GUIDANCE", 2.0)
LS_STEPS = _get_env_int("LS_STEPS", 20)
LS_SEED = _get_env_int("LS_SEED", 1247)

# extfull/extcrop: still=True in croper (stable crop region)
# full/crop: still=False in croper (dynamic crop based on face)
SAD_POSE = 0 if FIX_HEAD else POSE_STYLE

print("=" * 50)
print("ai_video_pipeline_v2: SadTalker + LatentSync")
print("=" * 50)
print(f"PREPROCESS: {PREPROCESS}")
print(f"FIX_HEAD: {FIX_HEAD} -> pose_style={SAD_POSE}")
print(f"Expression Scale: {EXPRESSION_SCALE}")
print(f"RUN_LATENTSYNC: {RUN_LATENTSYNC}")
if RUN_LATENTSYNC:
    print(f"LS: guidance={LS_GUIDANCE}, steps={LS_STEPS}, seed={LS_SEED}")

def _first_existing(paths):
    for p in paths:
        if os.path.exists(p):
            return p
    return None

AUDIO_PATH = _first_existing([
    os.path.join(INPUT_DIR, "audio.wav"),
    os.path.join(INPUT_DIR, "input_audio.wav"),
])
IMAGE_PATH = _first_existing([
    os.path.join(INPUT_DIR, "image.png"),
    os.path.join(INPUT_DIR, "image.jpg"),
    os.path.join(INPUT_DIR, "image.jpeg"),
    os.path.join(INPUT_DIR, "image.webp"),
])
if not AUDIO_PATH: raise FileNotFoundError("Audio not found")
if not IMAGE_PATH: raise FileNotFoundError("Image not found")
if os.path.exists(FINAL_VIDEO): os.remove(FINAL_VIDEO)

def _run_and_stream(cmd, cwd, python_exe=None):
    if python_exe: cmd = [python_exe] + cmd
    print(f"\n[RUN] {' '.join(cmd)}")
    print(f"[CWD] {cwd}\n" + "-" * 40)
    proc = subprocess.Popen(cmd, cwd=cwd,
        stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
        text=True, encoding="utf-8", errors="replace")
    for line in proc.stdout:
        try: print(line, end="", flush=True)
        except: pass
    rc = proc.wait()
    print("-" * 40)
    return rc

def _latest_mp4(folder):
    videos = [os.path.join(folder, f) for f in os.listdir(folder) if f.lower().endswith(".mp4")]
    return max(videos, key=os.path.getmtime) if videos else None

# ===== Step 1: SadTalker =====
print("\n[Step 1/2] SadTalker - Talking head generation")
cmd_sad = [
    "inference.py",
    "--driven_audio", AUDIO_PATH,
    "--source_image", IMAGE_PATH,
    "--result_dir", SAD_OUTPUT_DIR,
    "--preprocess", PREPROCESS,
    "--batch_size", str(SAD_BATCH_SIZE),
    "--pose_style", str(SAD_POSE),
    "--expression_scale", str(EXPRESSION_SCALE),
]
if FIX_HEAD: cmd_sad.append("--still")
if USE_ENHANCER: cmd_sad.extend(["--enhancer", "gfpgan"])

sad_python = get_sadtalker_python()
print(f"Python: {sad_python}")
t0 = time.time()
sad_rc = _run_and_stream(cmd_sad, cwd=SADTALKER_DIR, python_exe=sad_python)
sad_time = time.time() - t0

sad_video_path = _latest_mp4(SAD_OUTPUT_DIR)
if not sad_video_path:
    raise RuntimeError(f"SadTalker failed (rc={sad_rc})")
print(f"SadTalker: {sad_time:.1f}s -> {sad_video_path}")

# ===== Step 2: LatentSync =====
if not RUN_LATENTSYNC:
    shutil.copy2(sad_video_path, FINAL_VIDEO)
    print(f"\nSkip LatentSync. Output: {FINAL_VIDEO}")
    sys.exit(0)

print(f"\n[Step 2/2] LatentSync - Lip sync refinement")
ls_python = get_latentsync_python()
print(f"Python: {ls_python}")

cmd_ls = [
    "-m", "scripts.inference",
    "--unet_config_path", "configs/unet/stage2.yaml",
    "--inference_ckpt_path", "checkpoints/latentsync_unet.pt",
    "--inference_steps", str(LS_STEPS),
    "--guidance_scale", str(LS_GUIDANCE),
    "--enable_deepcache",
    "--video_path", sad_video_path,
    "--audio_path", AUDIO_PATH,
    "--video_out_path", FINAL_VIDEO,
    "--seed", str(LS_SEED),
    "--temp_dir", os.path.join(OUTPUT_DIR, "latentsync_temp"),
]

t0 = time.time()
ls_rc = _run_and_stream(cmd_ls, cwd=LATENTSYNC_DIR, python_exe=ls_python)
ls_time = time.time() - t0

if not os.path.exists(FINAL_VIDEO):
    print("[WARN] LatentSync failed, using SadTalker output")
    shutil.copy2(sad_video_path, FINAL_VIDEO)

print(f"\n{'=' * 50}")
print(f"Done! Output: {FINAL_VIDEO}")
print(f"SadTalker: {sad_time:.1f}s | LatentSync: {ls_time:.1f}s")
print(f"{'=' * 50}")
