# OKLCH gradients, Unlimited SVG Works and Effekseer

Audited 2026-12-08. Nothing in this file adds a dependency: both tools below are
audited-not-added. The gradient guidance applies to the repo's web and CSS graphics; Blender
and PIL keep using the hex values in `workflow/style.json`.

## OKLCH gradients

Mix gradients in OKLCH, not sRGB, so the colour survives the midpoint. In sRGB a gradient
between two saturated colours passes through a grey, muddy middle; in OKLCH the lightness and
chroma stay even across the blend, so the middle still reads as a colour.

```css
/* sRGB (the default): the midpoint goes grey between saturated endpoints */
background: linear-gradient(#d9822b, #2f6f9f);

/* OKLCH: the same endpoints, the midpoint keeps its colour */
background: linear-gradient(in oklch, #d9822b, #2f6f9f);
```

Hex endpoints stay valid inside an `oklch` gradient; only the interpolation space changes,
so no palette value has to be re-typed. The house palette in OKLCH (computed from the hex
values in `workflow/style.json`, same file the video system reads) is:

| name | hex | OKLCH |
|---|---|---|
| ink | `#14181f` | `oklch(0.208 0.015 261.6)` |
| paper | `#f4efe6` | `oklch(0.954 0.013 82.4)` |
| accent | `#d9822b` | `oklch(0.686 0.144 60.4)` |
| warm | `#e0a458` | `oklch(0.761 0.117 70.9)` |
| cool | `#2f6f9f` | `oklch(0.523 0.100 244.2)` |
| data_b | `#b84a30` | `oklch(0.551 0.148 34.6)` |
| danger | `#b3261e` | `oklch(0.501 0.178 28.7)` |
| mat | `#15171c` | `oklch(0.205 0.010 268.2)` |

Ready gradients from the video system (`workflow/video_system.json`, `gradients.examples`):

```css
background: linear-gradient(in oklch, #d9822b, #e0a458);   /* accent to warm */
background: linear-gradient(in oklch, #2f6f9f, #f4efe6);   /* cool to paper */
background: linear-gradient(in oklch, #14181f, #15171c);   /* ink to mat */
```

Rules:

- One accent per shot, never as the largest area (the house palette rule still applies).
- OKLCH is a CSS colour space. It does not apply inside Blender or PIL: those read the hex.
- OKLCH gradients need a modern browser. Where a gradient is part of a shipped page, check it
  renders there; a flat hex fallback behind it costs one line.

## Audit: Unlimited SVG Works and Effekseer

Both tools were checked against their own repos and pages on 2026-12-08. Status for both is
**audited-not-added**: the audit is the deliverable, and no new dependency was added.

| tool | what it does | licence | local-only? | status |
|---|---|---|---|---|
| Unlimited SVG Works (`baidu/Unlimited-SVG`) | redraws a photo as structured, editable SVG code (shapes, text, layers), 2048px input, tiny text preserved (creator claim) | MIT, code and weights | Yes, via Transformers or vLLM on x86-64 Linux with a BF16-capable NVIDIA GPU; weights are one 6.7 GB file from Hugging Face (`baidu/Unlimited-SVG`) | audited-not-added |
| Effekseer (`effekseer/Effekseer`) | particle effect editor and runtime for games and film (fire, explosions, hits) | MIT for the tool and runtime; CC0 for sample effects and textures | Yes, a desktop editor; runtimes exist for Unity, Unreal, Godot and WebGL, none for Blender | audited-not-added |

### Unlimited SVG Works

- Repo: `baidu/Unlimited-SVG` on GitHub, MIT licence (confirmed on the repo page).
- Built on DeepSeek-OCR: a 3.3B parameter model, about 0.5B active per token, compressing a
  2048x2048 image into 1024 vision tokens.
- Local run needs `trust_remote_code` and a BF16-capable NVIDIA GPU. One independent write-up
  flagged an `eval()` in its remote code; inspect the code before running it, and do not run
  remote code blind.
- Not usable on this machine: the RX 580 (Polaris) has no ROCm support for this stack, and the
  documented setup is NVIDIA-only. The online demo is the only way to try it here, and nothing
  is uploaded on the owner's behalf.
- The "2048px, tiny text preserved" claim is the creator's, not verified here: no benchmark
  numbers were published with the release. **UNVERIFIED** as a quality claim.
- Transferable use, if ever added: turn a raster diagram or a photographed document into
  editable SVG for a title or label, instead of tracing it by hand. It does not replace the
  graphics primitives in `tools/graphics/`.

### Effekseer

- Repo: `effekseer/Effekseer` on GitHub, MIT licence; the official site states the same, and
  that texture and effect data are CC0. Sample effects from elsewhere carry their own
  licences, so check each one.
- No Blender runtime exists, so Effekseer cannot play particles inside a Blender beat. The
  transferable path is to author an effect in the Effekseer editor and export it as a 2D
  animation (image sequence or video) to composite over a beat, the way archive footage is
  composited. That path is documented, not built: no effect has been exported and no file
  has been added to the repo.
- Version noted at audit time: 1.80.8. Use a tagged release, not the master branch, which the
  README marks as development.

## What was not verified

- Neither tool has been installed or run here. The licences above were read from the tools'
  own repo pages and their documentation, not from a local install.
- Unlimited SVG Works quality claims (fidelity, small text, speed) are creator claims with no
  published benchmarks. **UNVERIFIED**.
- Bencho and TypeUI free tiers are covered in `tools/sound_design.py`, not here.
