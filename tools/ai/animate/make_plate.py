"""A photographic background plate from an empty Blender set frame (static camera), with SDXL img2img.
The strength keeps the doors, windows and steps where they are, so our 3D people still stand right.

  python make_plate.py --png EMPTY_SET.png --out DIR --prompt "..." [--strength 0.5] [--seeds 1 2]
"""
import argparse
import os

import torch
from PIL import Image

ap = argparse.ArgumentParser()
ap.add_argument("--png", required=True)
ap.add_argument("--out", required=True)
ap.add_argument("--prompt", required=True)
ap.add_argument("--negative", default="CGI, 3D render, plastic, clean, smooth, cartoon, painting, people, person, "
                "text, sign, numbers, watermark, modern")
ap.add_argument("--strength", type=float, default=0.5)
ap.add_argument("--seeds", type=int, nargs="+", default=[1, 2])
args = ap.parse_args()

init = Image.open(args.png).convert("RGB")
W, H = init.size
from diffusers import AutoPipelineForImage2Image, AutoencoderKL  # noqa: E402

dev = "cuda" if torch.cuda.is_available() else "cpu"
dtype = torch.float16 if dev == "cuda" else torch.float32
vae = AutoencoderKL.from_pretrained("madebyollin/sdxl-vae-fp16-fix", torch_dtype=dtype)
pipe = AutoPipelineForImage2Image.from_pretrained("stabilityai/stable-diffusion-xl-base-1.0", vae=vae,
                                                  torch_dtype=dtype, variant="fp16").to(dev)
os.makedirs(args.out, exist_ok=True)
for s in args.seeds:
    img = pipe(prompt=args.prompt, negative_prompt=args.negative, image=init, strength=args.strength,
               width=W, height=H, num_inference_steps=40, guidance_scale=6.0,
               generator=torch.Generator(dev).manual_seed(s)).images[0]
    path = os.path.join(args.out, f"plate_seed{s}.png")
    img.save(path)
    print("wrote", path, flush=True)
