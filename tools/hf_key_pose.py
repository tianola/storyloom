"""Ask a public Hugging Face Space (FLUX.1 Kontext) for ONE new key pose of Scruff, from the user's drawing.

THIS UPLOADS THE DRAWING to https://huggingface.co/spaces/mcp-tools/FLUX.1-Kontext-Dev (a third-party public Space,
anonymous, uploads may be stored). Run it only if you are fine with that.

    python tools/hf_key_pose.py --pose "left leg lifted mid-step, body leaning slightly forward" --out work/hf-keys/walk1.png

It composites reference.png on white, crops the character, sends it with a prompt that asks for the same crayon style,
and saves the result next to the input so you can compare. Nothing else is sent.
"""
import argparse
import os
import shutil
from pathlib import Path

import cv2
import numpy as np

ROOT = Path(__file__).resolve().parents[1]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--pose", default="left leg lifted mid-step, body leaning slightly forward")
    ap.add_argument("--out", default=str(ROOT / "work/hf-keys/walk1.png"))
    ap.add_argument("--seed", type=int, default=7)
    ap.add_argument("--strict", action="store_true", help="ask for a minimal change: keep the drawing and change only the pose")
    ap.add_argument("--steps", type=int, default=28)
    a = ap.parse_args()
    out = Path(a.out)
    out.parent.mkdir(parents=True, exist_ok=True)

    o = cv2.imread(str(ROOT / "workflow/characters/scruff/reference.png"), cv2.IMREAD_UNCHANGED)
    al = o[..., 3:4] / 255.0
    white = (o[..., :3] * al + 255 * (1 - al)).astype(np.uint8)
    inp = out.parent / "input.png"
    cv2.imwrite(str(inp), white[150:900, 100:640])

    from gradio_client import Client, handle_file
    if a.strict:
        prompt = ("Keep this exact crayon drawing: same character, same black scribbled crayon lines, same grey fill, same spiky hair, "
                  f"same plate with red lines, same proportions and the same drawing style. Change ONLY this: {a.pose}. "
                  "Do not redraw or clean up the style. White background.")
    else:
        prompt = ("Same character, same hand-drawn black crayon scribble style, same grey fill, same spiky black hair, "
                  f"same shorts and plate with red lines. Redraw him with: {a.pose}. "
                  "Keep the exact crayon texture and line quality. White background.")
    token = os.environ.get("HF_TOKEN")
    envf = ROOT / ".env.local"
    if not token and envf.exists():                       # the user's own token, kept out of git
        for line in envf.read_text(encoding="utf-8").splitlines():
            if line.startswith("HF_TOKEN="):
                token = line.split("=", 1)[1].strip()
    c = Client("mcp-tools/FLUX.1-Kontext-Dev", token=token, verbose=False)   # a signed-in free account gets a larger ZeroGPU quota
    res = c.predict(input_image=handle_file(str(inp)), prompt=prompt, seed=a.seed, randomize_seed=False,
                    guidance_scale=2.5, steps=a.steps, api_name="/infer")
    shutil.copy(res[0], out.with_suffix(Path(res[0]).suffix))
    print("saved", out.with_suffix(Path(res[0]).suffix))


main()
