"""SCAIL-2 14B through WanGP on a free Kaggle T4: replace the three mothers in our clip with photographic
people, keeping our Blender motion, camera and set.

Inputs (private dataset): beat06-mothers-10s.mp4, mask_colors.mp4 (one colour per mother from the
Blender alphas: blue = middle, red = right, green = left), ref_mid.png, ref_right.png, ref_left.png.
Speed: the Wan2.1 14B lightx2v step-distill LoRA, 4 steps, CFG 1. T4: fp16, memory profile 4.
WanGP: https://github.com/deepbeepmeep/Wan2GP (free, open source). Its API terms ask that tools built on it
say so; this script is for our own renders.

  python wangp_scail2_t4.py [--res 832x480] [--steps 4] [--frames 10s]
"""
import argparse
import glob
import os
import subprocess
import sys
from pathlib import Path

ap = argparse.ArgumentParser()
ap.add_argument("--res", default="832x480")
ap.add_argument("--steps", type=int, default=4)
ap.add_argument("--frames", default="10s")
ap.add_argument("--model", default="scail2_14B")
ap.add_argument("--out", default="/kaggle/working/scail2_out" if os.path.isdir("/kaggle") else "/content/scail2_out")
ap.add_argument("--keyword", default="person", help="SAM3 keyword that finds the person in each reference image")
ap.add_argument("--profile", default="4", help="WanGP memory profile; 5 for little RAM (Colab free)")
ap.add_argument("--guide", default="control_plate.mp4", help="control video name; falls back to the raw clip")
ap.add_argument("--mask", default="mask_colors_420.mp4", help="colour mask video (4:2:0 H.264: some readers return no frames for 4:4:4)")
ap.add_argument("--upscale", default="", help='WanGP spatial upsampling after generation, e.g. "flashvsr*2" (empty: none)')
ap.add_argument("--int8-kernels", default="pytorch", choices=["pytorch", "auto"], help="pytorch: skip WanGP's Triton INT8 kernels")
args = ap.parse_args()

W = Path("/tmp/Wan2GP")          # models go under it: /tmp is larger than /kaggle/working
if not W.exists():
    subprocess.run(["git", "clone", "--depth", "1", "https://github.com/deepbeepmeep/Wan2GP.git", str(W)], check=True)
    reqs = [l for l in (W / "requirements.txt").read_text().splitlines()
            if l.strip() and not l.lstrip().startswith("#")
            and not l.split("==")[0].split(">=")[0].split(";")[0].strip() in {"torchcodec", "jax", "decord"}]
    (W / "req_kaggle.txt").write_text("\n".join(reqs))
    pip = [sys.executable, "-m", "pip", "install", "-q"]
    subprocess.run(pip + ["torch==2.7.1", "torchvision==0.22.1", "torchaudio==2.7.1",
                          "--index-url", "https://download.pytorch.org/whl/cu126"], check=True)
    subprocess.run(pip + ["-r", str(W / "req_kaggle.txt")], check=False)


def find(name, fallback=None):
    hits = glob.glob(f"/kaggle/input/**/{name}", recursive=True) + glob.glob(f"/content/**/{name}", recursive=True)
    if not hits and fallback:
        return find(fallback)
    return hits[0]


os.makedirs(args.out, exist_ok=True)
os.chdir(W)

import torch  # noqa: E402
import torch.nn.functional as F  # noqa: E402

sys.path.insert(0, str(W))
from shared.kernels import scaled_fp16  # noqa: E402

_scaled = scaled_fp16._scaled


def _scaled_or_plain(fn, input, weight, bias, stride, padding, dilation, groups, padding_mode, reversed_padding, owner, key):
    # On Turing (T4) WanGP sends every BF16 convolution through scaled_fp16, which takes torch.aminmax of the input: an empty
    # input (SAM3's box features when a frame has no box) raises "cannot compute aminmax over an empty dimension". The plain
    # convolution of an empty input is empty.
    if input.numel() == 0:
        if padding_mode != "zeros":
            input, padding = F.pad(input, reversed_padding, mode=padding_mode), 0
        return fn(input, weight, bias, stride, padding, dilation, groups)
    return _scaled(fn, input, weight, bias, stride, padding, dilation, groups, padding_mode, reversed_padding, owner, key)


scaled_fp16._scaled = _scaled_or_plain

if args.int8_kernels == "pytorch":
    # WanGP's Triton INT8 matmul does not compile on Turing (T4: "PassManager::run failed" in make_llir); quanto's PyTorch path
    from shared.kernels import int8_backend  # noqa: E402
    int8_backend.resolve_backend = lambda selection, precision: ("pytorch", None)
    # the same for WanGP's other fused Triton kernels (LoRA output, norms...): every dispatch.choose() takes the PyTorch path
    from shared.kernels import kernel_policy  # noqa: E402
    kernel_policy.first = lambda candidates: None
from shared.api import init  # noqa: E402

session = init(root=W, cli_args=["--attention", "sdpa", "--profile", args.profile, "--fp16", "--output-dir", args.out,
                                 "--verbose", "2"])

settings = {
    "model_type": args.model,
    "prompt": ("Vienna 1846, dawn, a cobbled street before the heavy oak door of a hospital. Three poor young "
               "women in plain linen dresses, white aprons and bonnets. Photorealistic 35 mm film, natural skin "
               "with pores, soft overcast light, muted colours."),
    "negative_prompt": "cartoon, CGI, 3D render, plastic skin, doll, porcelain, deformed hands, extra fingers, "
                       "blurry, text, watermark, flicker",
    "image_prompt_type": "T",              # replacement starts from the text prompt, not a start image
    "video_prompt_type": "IV03A",          # image refs, control video, replace 3 persons, masked area
    "video_guide": find(args.guide, "beat06-mothers-10s.mp4"),
    "video_mask": find(args.mask, "mask_colors.mp4"),
    "image_refs": [find("ref_mid.png"), find("ref_right.png"), find("ref_left.png")],
    "resolution": args.res,
    "video_length": args.frames,
    "num_inference_steps": args.steps,
    "guidance_scale": 1.0,
    "flow_shift": 3,
    "activated_loras": ["https://huggingface.co/DeepBeepMeep/Wan2.1/resolve/main/loras_accelerators/"
                        "Wan21_I2V_14B_lightx2v_cfg_step_distill_lora_rank64.safetensors"],
    "loras_multipliers": "1",
    "sliding_window_size": 81,
    "sliding_window_overlap": 5,
    "seed": 1846,
    "spatial_upsampling": args.upscale,
    "custom_settings": {"image_ref_keyword_content": args.keyword, "scail2_inject_ref_frames_in_video": "No"},
}
job = session.submit_task(settings)
for event in job.events.iter(timeout=1.0):
    if event.kind == "progress":
        p = event.data
        print(f"[progress] {p.phase} {p.current_step}/{p.total_steps}", flush=True)
    elif event.kind == "stream":
        print(event.data.text, flush=True)
result = job.result()
print("success:", result.success, result.generated_files, [e.message for e in (result.errors or [])], flush=True)
