"""The render-spec gate: a rendered beat proves it was rendered from the current spec.

    python tools/qc_render_spec.py --episode work/canada-ai-cyber
    python tools/qc_render_spec.py --episode work/canada-ai-cyber --approve
    python tools/qc_render_spec.py --episode work/canada-ai-cyber --out qc/render-spec.json

Two checks, both per beat, both against the spec — not against a file's existence:

1. Application: renders/3d[-en]/<beat>.mp4 must have a <beat>.video-system.json sidecar, the
   sidecar must not be legacy, its spec digests must match the current spec, and everything
   it records as applied (cut, camera move, palette, fonts, label/HUD sizes, grade, canvas,
   frames) must equal what the spec says for that beat. A render from before the spec
   existed, or from a stale spec, fails here — it is not enough that a spec file exists.
   The old luma-only rollout QC could pass a master whose beats were all rendered from
   the previous look; this one cannot, because the sidecar is written by the builder
   while the beat builds.

2. Pixels: renders/3d[-en]/<beat>-mid.png must match the approved reference still for that
   beat (qc/render-spec-reference[-en]/<beat>.png) within the frame-diff threshold, when the
   spec digest is the one the reference was approved under. --approve records the
   current stills as the reference, with the spec digest: an intentional look change is
   approved explicitly, and an unapproved drift — a re-render with different code
   producing different frames under the same spec — fails. A spec change invalidates
   the approval, so the new look is looked at before it ships. The reference stills are
   per language: an English approval lives under render-spec-reference-en and never
   overwrites the Greek one.

The gate never renders anything and never approves its own output: --approve is a human
decision, recorded with the spec digest it was approved under. It runs inside the
rollout `qc` stage, beside the luma table.
"""
import argparse
import json
import shutil
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tools"))

import video_system as vs  # noqa: E402
import qc_frame_diff as fd  # noqa: E402
from blender import video_system_apply as vsa  # noqa: E402
from workflow.config import style_contract  # noqa: E402
from workflow.episode import render_dir  # noqa: E402

REFERENCE_DIRNAME = "render-spec-reference"
MANIFEST = "reference.json"


def _error(beat, code, message):
    return {"severity": "error", "beat": beat, "code": code, "message": message}


def _warn(beat, code, message):
    return {"severity": "warn", "beat": beat, "code": code, "message": message}


def _close(a, b, tol=1e-9):
    if a is None or b is None:
        return a is b
    return abs(float(a) - float(b)) <= tol


def check_application(episode, spec, board, lengths, lang="en", renders=None):
    """Findings for every rendered beat whose sidecar does not prove the current spec."""
    findings = []
    renders = renders if renders is not None else render_dir(episode, "3d", style_contract(ROOT), lang)
    canvas = spec.get("canvas") or {}
    for name, beat_spec in (spec.get("beats") or {}).items():
        mp4 = renders / f"{name}.mp4"
        if not mp4.is_file():
            findings.append(_error(name, "no_render",
                                   f"no render at {mp4}: the beat was never rendered, "
                                   "so there is nothing to check it against"))
            continue
        sidecar_path = renders / f"{name}.video-system.json"
        if not sidecar_path.is_file():
            findings.append(_error(name, "no_sidecar",
                                   f"rendered {name} has no {sidecar_path.name}: it predates "
                                   "the video-system wiring or was built without it — "
                                   "re-render with --video-system"))
            continue
        try:
            sidecar = json.loads(sidecar_path.read_text(encoding="utf-8"))
        except ValueError as exc:
            findings.append(_error(name, "sidecar_unreadable", f"{sidecar_path.name} is not JSON: {exc}"))
            continue
        if sidecar.get("legacy"):
            findings.append(_error(name, "legacy_render",
                                   f"{name} was rendered with --no-video-system: no spec was "
                                   "applied to it"))
            continue
        if sidecar.get("profile") == "draft":
            # A draft is a preview, not the contract look: one finding that says
            # so, instead of a dozen mismatched fields (canvas, pixels) that
            # would each blame the render for being exactly what it was asked
            # to be. Re-render with the full profile for the gate.
            canvas = sidecar.get("canvas") or {}
            findings.append(_error(name, "draft_render",
                                   f"{name} was rendered with the draft profile "
                                   f"({canvas.get('width')}x{canvas.get('height')}, "
                                   f"lite grade): a draft is a preview, not the contract "
                                   "look — re-render with the full profile for the gate"))
            continue
        if sidecar.get("error"):
            findings.append(_error(name, "sidecar_error", f"{name}: {sidecar['error']}"))
            continue
        for key in ("system_sha1", "storyboard_sha1"):
            if sidecar.get(key) != spec.get(key):
                findings.append(_error(name, "stale_render",
                                       f"{name} was rendered from a spec whose {key} is "
                                       f"{str(sidecar.get(key))[:12]}, the current spec's is "
                                       f"{str(spec.get(key))[:12]}: re-render from the current spec"))
        expected = vsa.beat_plan(name, beat_spec, (board.get("beats") or {}).get(name) or {},
                                 fps=canvas.get("fps"))
        checks = [
            ("cut_applied", expected["cut"], "cut"),
            ("camera_move_applied", expected["camera_move"], "camera move"),
            ("grade", list(expected["grade_mapped"]), "grade"),
            ("palette", expected["palette"], "palette"),
            ("label_size", expected["label_size"], "label size"),
            ("hud_size", expected["hud_size"], "HUD size"),
            ("frames", expected["frames"], "frame count"),
            ("canvas", canvas, "canvas"),
        ]
        for field, want, label in checks:
            got = sidecar.get(field)
            same = _close(got, want) if isinstance(want, (int, float)) else got == want
            if not same:
                findings.append(_error(name, f"applied_{field}",
                                       f"{name} was rendered with {label} {got!r}, the spec says "
                                       f"{want!r}: the look on disk is not the look specified"))
        got_fonts = {k: Path(v).name for k, v in (sidecar.get("fonts") or {}).items() if v}
        want_fonts = {k: Path(v).name for k, v in (expected["fonts"] or {}).items() if v}
        if got_fonts != want_fonts:
            findings.append(_error(name, "applied_fonts",
                                   f"{name} was rendered with fonts {got_fonts}, the spec says "
                                   f"{want_fonts}"))
    return findings


def reference_dir(episode, lang="en"):
    """The approved reference stills for one language: Greek keeps the historic
    `qc/render-spec-reference/`, English gets `qc/render-spec-reference-en/`."""
    suffix = "-en" if lang == "en" else ""
    return Path(episode) / "qc" / f"{REFERENCE_DIRNAME}{suffix}"


def load_manifest(episode, lang="en"):
    path = reference_dir(episode, lang) / MANIFEST
    return json.loads(path.read_text(encoding="utf-8")) if path.is_file() else None


def check_pixels(episode, spec, threshold=fd.DEFAULT_THRESHOLD, lang="en", renders=None):
    """Findings for rendered stills that differ from the approved reference stills."""
    findings = []
    renders = renders if renders is not None else render_dir(episode, "3d", style_contract(ROOT), lang)
    refdir = reference_dir(episode, lang)
    manifest = load_manifest(episode, lang)
    stills = sorted(p for p in renders.glob("*-mid.png"))
    if not stills:
        return [_warn(None, "no_stills",
                      f"no mid stills under {renders}: the render owes one per beat "
                      "(-mid.png, written by the builder beside the mp4); the pixel "
                      "check has nothing to compare")]
    if manifest is None:
        return [_error(None, "no_reference",
                       f"no approved reference stills at {refdir}: look at the mid stills "
                       "and record the approved look with --approve")]
    if manifest.get("system_sha1") != spec.get("system_sha1"):
        return [_error(None, "reference_stale",
                       "the spec changed since the reference stills were approved "
                       f"(approved under {str(manifest.get('system_sha1'))[:12]}, the current "
                       f"spec is {str(spec.get('system_sha1'))[:12]}): look at the new stills "
                       "and re-approve with --approve")]
    if manifest.get("storyboard_sha1") != spec.get("storyboard_sha1"):
        return [_error(None, "reference_stale",
                       "the storyboard changed since the reference stills were approved: "
                       "look at the new stills and re-approve with --approve")]
    for still in stills:
        name = still.name[: -len("-mid.png")]
        ref = refdir / f"{name}-mid.png"
        if not ref.is_file():
            findings.append(_error(name, "no_reference_beat",
                                   f"no approved reference still for {name}: approve it with --approve"))
            continue
        report = fd.compare_files(ref, still, threshold)
        if report["verdict"] != "match":
            biggest = report["biggest_difference"]
            findings.append(_error(name, "pixels_drifted",
                                   f"{name} drifted from its approved still (mean abs diff "
                                   f"{report['mean_abs_diff']}, threshold {threshold}; biggest "
                                   f"difference {biggest['name']} {biggest['score']}): the render "
                                   "changed under the same spec — look at the frames, do not "
                                   "just re-approve"))
    return findings


def check_episode(episode, threshold=fd.DEFAULT_THRESHOLD, lang="en"):
    """-> (findings, report). The spec must exist and be fresh, or the gate refuses
    before checking any beat: a gate that checks renders against a stale spec would
    bless the old look."""
    episode = Path(episode)
    spec = vs.load_spec(episode, lang)
    if spec is None:
        findings = [_error(None, "no_spec",
                           f"no video-system spec at {vs.spec_path_for(episode, lang)}: generate it "
                           "with tools/video_system.py --out before gating the render")]
        return findings, {"episode": episode.name, "lang": lang, "spec": None, "errors": len(findings),
                          "warnings": 0, "findings": findings}
    try:
        board, lengths = vs.load_board(episode, lang)
        system, system_path = vs.resolve_system(episode)
    except (OSError, ValueError) as exc:
        findings = [_error(None, "unreadable", f"cannot load the storyboard or system: {exc}")]
        return findings, {"episode": episode.name, "lang": lang, "spec": spec.get("system"),
                          "errors": len(findings), "warnings": 0, "findings": findings}
    try:
        system_file = str(system_path.relative_to(ROOT))
    except ValueError:
        system_file = str(system_path)
    stale = vs.spec_freshness(spec, board, system, episode=episode.name,
                              system_file=system_file)
    if stale:
        findings = [_error(None, "stale_spec",
                           "the spec is stale: " + "; ".join(stale) +
                           " — regenerate it before gating the render")]
        return findings, {"episode": episode.name, "lang": lang, "spec": spec.get("system"),
                          "errors": len(findings), "warnings": 0, "findings": findings}
    renders = render_dir(episode, "3d", style_contract(ROOT), lang)
    findings = check_application(episode, spec, board, lengths, lang, renders)
    findings += check_pixels(episode, spec, threshold, lang, renders)
    report = {"episode": episode.name, "lang": lang, "system": spec.get("system"),
              "system_sha1": spec.get("system_sha1"),
              "storyboard_sha1": spec.get("storyboard_sha1"),
              "errors": sum(1 for f in findings if f["severity"] == "error"),
              "warnings": sum(1 for f in findings if f["severity"] == "warn"),
              "findings": findings}
    return findings, report


def approve(episode, lang="en"):
    """Record the current mid stills as the approved reference, under the current spec.

    Refuses when there are no stills, or when the spec is stale: approving a look under
    a spec that does not describe the storyboard would bless frames the spec never asked
    for. Approval is a human decision after looking at the stills; this only records it."""
    episode = Path(episode)
    spec = vs.load_spec(episode, lang)
    if spec is None:
        raise SystemExit(f"no video-system spec at {vs.spec_path_for(episode, lang)}; generate it first")
    board, _lengths = vs.load_board(episode, lang)
    system, system_path = vs.resolve_system(episode)
    try:
        system_file = str(system_path.relative_to(ROOT))
    except ValueError:
        system_file = str(system_path)
    stale = vs.spec_freshness(spec, board, system, episode=episode.name,
                              system_file=system_file)
    if stale:
        raise SystemExit("the spec is stale: " + "; ".join(stale) +
                         " — regenerate it before approving any stills")
    renders = render_dir(episode, "3d", style_contract(ROOT), lang)
    stills = sorted(p for p in renders.glob("*-mid.png"))
    if not stills:
        raise SystemExit(f"no mid stills under {renders}: nothing to approve — render first")
    refdir = reference_dir(episode, lang)
    refdir.mkdir(parents=True, exist_ok=True)
    approved = []
    for still in stills:
        shutil.copyfile(still, refdir / still.name)
        approved.append(still.name[: -len("-mid.png")])
    manifest = {"system": spec.get("system"), "system_sha1": spec.get("system_sha1"),
                "storyboard_sha1": spec.get("storyboard_sha1"), "lang": lang,
                "approved": datetime.now(timezone.utc).isoformat(timespec="seconds"),
                "beats": approved}
    (refdir / MANIFEST).write_text(json.dumps(manifest, indent=1), encoding="utf-8")
    print(f"approved {len(approved)} reference still(s) under spec "
          f"{str(spec.get('system_sha1'))[:12]} -> {refdir}")
    return 0


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--episode", type=Path, required=True)
    ap.add_argument("--approve", action="store_true",
                    help="record the current mid stills as the approved reference")
    ap.add_argument("--threshold", type=float, default=fd.DEFAULT_THRESHOLD)
    ap.add_argument("--out", type=Path, help="write the JSON report here as well as printing it")
    ap.add_argument("--lang", choices=["el", "en"], default="en",
                    help="language variant to gate (default en: storyboard-en.json, "
                         "video-system-spec-en.json, renders/3d-en/)")
    args = ap.parse_args(argv)
    episode = args.episode if args.episode.is_absolute() else ROOT / args.episode
    if args.approve:
        return approve(episode, args.lang)
    findings, report = check_episode(episode, args.threshold, args.lang)
    for f in findings:
        print(f"{f['severity'].upper():5} {f['beat'] or 'episode':8} {f['code']:16} {f['message']}")
    print(f"{report.get('errors', 0)} error(s), {report.get('warnings', 0)} warning(s)")
    if args.out:
        args.out.write_text(json.dumps(report, indent=1), encoding="utf-8")
    return 1 if report.get("errors") else 0


if __name__ == "__main__":
    sys.exit(main())
