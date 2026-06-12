"""
ai_video_pipeline_v2 - app.py
Gradio UI: SadTalker + LatentSync
"""
import os
import shutil
import subprocess
import sys
from PIL import Image
import gradio as gr

BASE = os.path.dirname(os.path.abspath(__file__))
INPUT_DIR = os.path.join(BASE, "inputs")
OUTPUT_VIDEO = os.path.join(BASE, "outputs", "output.mp4")
RUN_PY = os.path.join(BASE, "run.py")

os.makedirs(INPUT_DIR, exist_ok=True)

PRESETS = {
    "high_quality": {
        "resize_factor": 1.25, "face_bs": 4, "sad_batch_size": 8,
        "preprocess": "extfull", "pose_style": 6,
        "expression_scale": 1.2, "fix_head": True,
        "smooth_face": True, "use_enhancer": True,
        "run_latentsync": True, "ls_guidance": 2.0,
        "ls_steps": 20, "ls_seed": 1247,
    },
    "natural_motion": {
        "resize_factor": 1.25, "face_bs": 4, "sad_batch_size": 8,
        "preprocess": "extfull", "pose_style": 3,
        "expression_scale": 1.2, "fix_head": False,
        "smooth_face": True, "use_enhancer": True,
        "run_latentsync": True, "ls_guidance": 2.0,
        "ls_steps": 20, "ls_seed": 1247,
    },
    "fast_preview": {
        "resize_factor": 1.0, "face_bs": 8, "sad_batch_size": 16,
        "preprocess": "extfull", "pose_style": 6,
        "expression_scale": 1.0, "fix_head": True,
        "smooth_face": True, "use_enhancer": False,
        "run_latentsync": False, "ls_guidance": 2.0,
        "ls_steps": 20, "ls_seed": 1247,
    },
    "best_quality": {
        "resize_factor": 1.5, "face_bs": 4, "sad_batch_size": 4,
        "preprocess": "extfull", "pose_style": 6,
        "expression_scale": 1.3, "fix_head": True,
        "smooth_face": True, "use_enhancer": True,
        "run_latentsync": True, "ls_guidance": 2.5,
        "ls_steps": 30, "ls_seed": 1247,
    },
}

PRESET_LABELS = {
    "high_quality": "\u9ad8\u8d28\u91cf\uff08\u63a8\u8350\uff09",
    "natural_motion": "\u81ea\u7136\u5fae\u52a8",
    "fast_preview": "\u5feb\u901f\u9884\u89c8",
    "best_quality": "\u6700\u9ad8\u8d28\u91cf\uff08\u6162\u901f\uff09",
}

PRESET_OUTPUT_KEYS = [
    "resize_factor", "face_bs", "sad_batch_size",
    "preprocess", "pose_style", "expression_scale",
    "fix_head", "smooth_face", "use_enhancer",
    "run_latentsync", "ls_guidance", "ls_steps", "ls_seed",
]

def _to_path(file_obj):
    if file_obj is None: return None
    if isinstance(file_obj, str): return file_obj
    if isinstance(file_obj, dict): return file_obj.get("name") or file_obj.get("path")
    return getattr(file_obj, "name", None)

def resize_if_needed(path):
    try:
        img = Image.open(path)
        if max(img.size) > 1024:
            img.thumbnail((1024, 1024))
            img.save(path)
    except: pass

def apply_preset(name):
    p = PRESETS[name]
    return tuple(p[k] for k in PRESET_OUTPUT_KEYS)

def run_pipeline(
    image, audio,
    resize_factor, face_bs, sad_batch_size,
    pose_style, expression_scale,
    fix_head, preprocess, smooth_face,
    use_enhancer, run_latentsync,
    ls_guidance, ls_steps, ls_seed,
):
    try:
        image_src = _to_path(image)
        audio_src = _to_path(audio)
        if not image_src or not os.path.exists(image_src):
            return None, None, "\u9519\u8bef\uff1a\u65e0\u6548\u7684\u56fe\u7247"
        if not audio_src or not os.path.exists(audio_src):
            return None, None, "\u9519\u8bef\uff1a\u65e0\u6548\u7684\u97f3\u9891"
        image_path = os.path.join(INPUT_DIR, "image.png")
        audio_path = os.path.join(INPUT_DIR, "audio.wav")
        for p in (image_path, audio_path, OUTPUT_VIDEO):
            if os.path.exists(p): os.remove(p)
        shutil.copy(image_src, image_path)
        shutil.copy(audio_src, audio_path)
        resize_if_needed(image_path)
        env = os.environ.copy()
        env["RESIZE"] = str(float(resize_factor))
        env["FACE_BS"] = str(int(face_bs))
        env["POSE_STYLE"] = str(int(pose_style))
        env["EXPRESSION_SCALE"] = str(float(expression_scale))
        env["FIX_HEAD"] = "1" if fix_head else "0"
        env["PREPROCESS"] = preprocess
        env["SMOOTH_FACE"] = "1" if smooth_face else "0"
        env["USE_ENHANCER"] = "1" if use_enhancer else "0"
        env["RUN_LATENTSYNC"] = "1" if run_latentsync else "0"
        env["SAD_BATCH_SIZE"] = str(int(sad_batch_size))
        env["LS_GUIDANCE"] = str(float(ls_guidance))
        env["LS_STEPS"] = str(int(ls_steps))
        env["LS_SEED"] = str(int(ls_seed))
        proc = subprocess.Popen(
            [sys.executable, RUN_PY],
            cwd=BASE, env=env,
            stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
            text=True, encoding="utf-8", errors="replace",
        )
        lines = []
        for line in proc.stdout:
            lines.append(line.rstrip())
        code = proc.wait()
        log = "\n".join(lines)
        if code != 0:
            return None, None, f"\u8fd0\u884c\u5931\u8d25\n{log}"
        if not os.path.exists(OUTPUT_VIDEO):
            return None, None, "\u672a\u627e\u5230\u8f93\u51fa\u89c6\u9891"
        return OUTPUT_VIDEO, OUTPUT_VIDEO, log
    except Exception as e:
        return None, None, str(e)

PIPELINE_INPUTS = [
    "resize_factor", "face_bs", "sad_batch_size",
    "pose_style", "expression_scale",
    "fix_head", "preprocess", "smooth_face", "use_enhancer",
    "run_latentsync", "ls_guidance", "ls_steps", "ls_seed",
]

PRESET_DISPLAY = [(PRESET_LABELS[k], k) for k in PRESET_LABELS]

with gr.Blocks(title="\u865a\u62df\u4e3b\u64ad\u751f\u6210\u5668 v2") as demo:
    gr.Markdown("# \U0001f3a4 \u865a\u62df\u4e3b\u64ad\u751f\u6210\u5668 v2")
    gr.Markdown("SadTalker + LatentSync | \u4e0a\u4f20\u56fe\u7247 + \u97f3\u9891\uff0c\u751f\u6210\u53e3\u578b\u540c\u6b65\u89c6\u9891")

    with gr.Row():
        image_input = gr.File(label="\u4eba\u7269\u56fe\u7247\uff08PNG/JPG/WebP\uff09")
        audio_input = gr.File(label="\u8bed\u97f3\uff08WAV\uff09")

    gr.Markdown("\u2139\ufe0f **\u63d0\u793a**: \u56fa\u5b9a\u5934\u90e8\u53ea\u80fd\u51bb\u7ed3\u5934\u90e8\u59ff\u6001\u89d2\u5ea6\uff0c3DMM\u6e32\u67d3\u4ecd\u4f1a\u6709\u8f7b\u5fae\u4f4d\u79fb\u3002\u5efa\u8bae\u4f7f\u7528\u8138\u90e8\u7279\u5199\u56fe\uff0c\u907f\u514d\u5934\u8eab\u4e0d\u4e00\u81f4\u3002")

    with gr.Row():
        preset = gr.Dropdown(PRESET_DISPLAY, value="high_quality", label="\u9884\u8bbe\u6a21\u5f0f")
        apply_btn = gr.Button("\u5e94\u7528\u9884\u8bbe")

    with gr.Accordion("\u8868\u60c5\u4e0e\u59ff\u6001\u53c2\u6570 (SadTalker)", open=True):
        with gr.Row():
            preprocess = gr.Dropdown(["crop", "extcrop", "full", "extfull"], value="extfull", label="\u5904\u7406\u6a21\u5f0f\uff08extfull\u6700\u7a33\u5b9a\uff09")
            expression_scale = gr.Slider(0.5, 1.5, value=1.2, step=0.1, label="\u8868\u60c5\u5f3a\u5ea6")
            pose_style = gr.Slider(0, 45, value=6, label="\u5934\u90e8\u52a8\u4f5c\u5e45\u5ea6")
        with gr.Row():
            resize_factor = gr.Slider(1.0, 2.0, value=1.25, step=0.25, label="\u9762\u90e8\u653e\u5927\u500d\u7387")
            sad_batch_size = gr.Slider(1, 32, value=8, label="\u6e32\u67d3\u6279\u6b21")
            face_bs = gr.Slider(1, 16, value=4, label="\u4eba\u8138\u68c0\u6d4b\u6279\u6b21")
        with gr.Row():
            fix_head = gr.Checkbox(True, label="\u56fa\u5b9a\u5934\u90e8\uff08\u51bb\u7ed3\u59ff\u6001\uff0c\u4f46\u4e0d\u80fd100%\u6d88\u9664\u79fb\u52a8\uff09")
            smooth_face = gr.Checkbox(True, label="\u5634\u578b\u5e73\u6ed1")
            use_enhancer = gr.Checkbox(True, label="\u4eba\u8138\u589e\u5f3a(GFPGAN)")

    with gr.Accordion("\u53e3\u578b\u540c\u6b65 (LatentSync)", open=True):
        run_latentsync = gr.Checkbox(True, label="\u542f\u7528 LatentSync \u53e3\u578b\u4f18\u5316")
        with gr.Row():
            ls_guidance = gr.Slider(1.0, 3.0, value=2.0, step=0.1, label="\u5f15\u5bfc\u5f3a\u5ea6\uff08\u9ad8=\u53e3\u578b\u660e\u663e\u4f46\u53ef\u80fd\u6296\u52a8\uff09")
            ls_steps = gr.Slider(10, 50, value=20, step=1, label="\u63a8\u7406\u6b65\u6570\uff08\u9ad8=\u8d28\u91cf\u597d\u4f46\u6162\uff09")
            ls_seed = gr.Number(value=1247, label="\u968f\u673a\u79cd\u5b50\uff08-1=\u968f\u673a\uff09", precision=0)

    run_btn = gr.Button("\U0001f680 \u751f\u6210\u89c6\u9891", variant="primary")
    video_out = gr.Video(label="\u7ed3\u679c")
    file_out = gr.File(label="\u4e0b\u8f7d")
    log_out = gr.Textbox(lines=15, label="\u65e5\u5fd7")

    ui_map = {
        "resize_factor": resize_factor, "face_bs": face_bs, "sad_batch_size": sad_batch_size,
        "pose_style": pose_style, "expression_scale": expression_scale,
        "fix_head": fix_head, "preprocess": preprocess,
        "smooth_face": smooth_face, "use_enhancer": use_enhancer,
        "run_latentsync": run_latentsync, "ls_guidance": ls_guidance,
        "ls_steps": ls_steps, "ls_seed": ls_seed,
    }

    apply_btn.click(apply_preset, inputs=[preset], outputs=[ui_map[k] for k in PRESET_OUTPUT_KEYS])
    run_btn.click(run_pipeline,
        inputs=[image_input, audio_input] + [ui_map[k] for k in PIPELINE_INPUTS],
        outputs=[video_out, file_out, log_out])

demo.launch(server_name="0.0.0.0", server_port=7860)
