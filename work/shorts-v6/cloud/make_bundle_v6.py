"""Build storyloom-v6-bundle.zip (mirrored repo layout) on the PC.

Includes only what the cloud render needs: v6 scene/core/gates,
storyboard/manifest, signal explainer, human3d loader, student.blend,
the 11 referenced MakeHuman/MPFB textures, cloud worker + Kaggle
runner + benchmark. No voice/music/credentials/.env/renders, no other
shorts, no masters. Writes bundle-manifest.json with hashes/sizes.
"""
from __future__ import annotations
import hashlib, json, zipfile
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
OUT_DIR = REPO / "work/wifi-sensing-v6/cloud"
ZIP = OUT_DIR / "storyloom-v6-bundle.zip"

TEXTURES = [
    "clothes/toigo_ankle_boots_male/BootsAnkle-norm.png",
    "clothes/toigo_ankle_boots_male/BootsAnkle-spec.png",
    "clothes/toigo_ankle_boots_male/BootsAnkleM.png",
    "eyebrows/eyebrow001/eyebrow001.png",
    "eyelashes/eyelashes02/eyelashes02.png",
    "hair/short04/short04_diffuse.png",
    "clothes/toigo_male_suit_tie_and_jacket/Suit-tie-Jacket-bump.png",
    "clothes/toigo_male_suit_tie_and_jacket/Suit-tie-Jacket-diff.png",
    "teeth/teeth_base/teeth.png",
    "skins/young_caucasian_male/young_lightskinned_male_diffuse.png",
]
SSS = Path.home() / ("AppData/Roaming/Blender Foundation/Blender/4.5/"
                     "extensions/user_default/mpfb/data/textures/sss.png")

FILES = [  # (source in repo, arcname)
    ("work/shorts-v6/blender_scene_v6.py",) * 2,
    ("work/shorts-v6/v6_core.py",) * 2,
    ("work/shorts-v6/gates_v6.py",) * 2,
    ("work/shorts-v6/storyboard.json",) * 2,
    ("work/shorts-v6/motivation-manifest.json",) * 2,
    ("work/shorts-v6/framing-probe.json",) * 2,
    ("work/shorts-v6/cloud/render_shots.py",) * 2,
    ("work/shorts-v6/cloud/kaggle_run_v6.py",) * 2,
    ("work/shorts-v6/cloud/README-CLOUD.md",) * 2,
    ("workflow/blender_signal/signal_explainer.py",) * 2,
    ("workflow/blender_signal/signal_spec.py",) * 2,
    ("tools/blender/models/human3d.py",) * 2,
    ("work/wifi-sensing-v5/human3d/student.blend",
     "work/wifi-sensing-v6/human3d/student.blend"),
]


def main():
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    entries = []
    with zipfile.ZipFile(ZIP, "w", zipfile.ZIP_DEFLATED, compresslevel=6) as z:
        for src, arc in FILES:
            p = REPO / src
            if not p.exists():
                raise SystemExit(f"BUNDLE_MISSING {src}")
            z.write(p, arc)
            entries.append((arc, p.stat().st_size))
        for rel in TEXTURES:
            p = REPO / "assets/makehuman" / rel
            if not p.exists():
                raise SystemExit(f"BUNDLE_MISSING texture {rel}")
            arc = f"assets/makehuman/{rel}"
            z.write(p, arc)
            entries.append((arc, p.stat().st_size))
        if not SSS.exists():
            raise SystemExit(f"BUNDLE_MISSING sss.png at {SSS}")
        z.write(SSS, "assets/makehuman/sss.png")
        entries.append(("assets/makehuman/sss.png", SSS.stat().st_size))
    digest = hashlib.sha256(ZIP.read_bytes()).hexdigest()
    manifest = {"zip": ZIP.name, "bytes": ZIP.stat().st_size,
                "sha256": digest, "files": len(entries),
                "entries": [{"path": a, "bytes": b} for a, b in entries],
                "excluded": "voice/music/credentials/.env/renders/other "
                            "shorts/masters"}
    (OUT_DIR / "bundle-manifest.json").write_text(
        json.dumps(manifest, indent=1), encoding="utf-8")
    # Kaggle metadata templates: username filled by Thanasis/account
    (OUT_DIR / "dataset-metadata.json").write_text(json.dumps({
        "title": "Storyloom v6 Wi-Fi render bundle",
        "id": "<KAGGLE_USERNAME>/storyloom-v6-bundle",
        "licenses": [{"name": "CC0-1.0"}]}, indent=1), encoding="utf-8")
    (OUT_DIR / "kernel-metadata.json").write_text(json.dumps({
        "id": "<KAGGLE_USERNAME>/storyloom-v6-render",
        "title": "Storyloom v6 Wi-Fi render",
        "code_file": "kaggle_run_v6.py", "language": "python",
        "kernel_type": "script", "is_private": True,
        "enable_gpu": True, "enable_internet": True,
        "dataset_sources": ["<KAGGLE_USERNAME>/storyloom-v6-bundle"]},
        indent=1), encoding="utf-8")
    print(json.dumps({k: manifest[k] for k in ("zip", "bytes", "sha256",
                                               "files")}, indent=1))


if __name__ == "__main__":
    main()
