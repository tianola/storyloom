# -*- coding: utf-8 -*-
"""Pipeline supervisor: drive the stages, auto-fix what it can, never pause, notify once.

The pipeline has a habit of dying mid-stage on a *recurring* class of error - a missing
archival clip, a placeholder that ffmpeg refuses to probe, a look-pass report that was never
written. Every one of those costs a human sitting in the terminal, re-reading a traceback and
re-running the same two commands. This tool removes that loop:

    python tools/pipeline_supervisor.py --episode jensen-huang

    python tools/pipeline_supervisor.py --episode jensen-huang ingest assemble gate

For each stage it runs the real tool, scans the combined output for the error signatures it
knows, applies the matching fix from a data-driven catalog, and retries - silently, with no
prompt and no pause (stdin is /dev/null; nothing here ever calls input()). A stage that no
fix in the catalog can clear is *recorded*, not fatal: the run continues where it can, and
the whole outcome lands in one report plus one desktop notification at the very end.

The catalog is the point. Every entry is a (name, detect, fix) triple:

* **detect** returns True when this run's output actually shows that error, so a fix never
  fires on a stage that did not have that problem.
* **fix** does the one concrete thing that clears it and returns a human-readable note.
* a fix that cannot be done automatically (a source-code bug in a beat script) returns
  False, and the supervisor records the finding for a human / the agent instead of guessing.

Nothing here edits production sources: the fixes are all *data* fixes (provision a valid
re-run the finishing pass) - safe on a local-only video and reversible, which is why they may
run unattended. Missing or unreadable archive media is NOT one of them: it is recorded and stops
that stage, because a placeholder would put a black frame in the film.
"""
import argparse
import json
import re
import shutil
import subprocess
import sys
from dataclasses import dataclass, field
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from workflow.episode import resolve  # noqa: E402

# ---------------------------------------------------------------------- catalog

@dataclass
class Fix:
    name: str
    pattern: str

    def detect(self, out: str) -> bool:
        return re.search(self.pattern, out, re.I | re.S) is not None


PLACEHOLDER_RULE = ("missing archive media is never replaced by a placeholder: a black frame in the "
                    "film is worse than a stopped build. Fetch the source or reassign the shot.")


def _rerun_finishing_pass(out: str) -> str | None:
    """The gate's `shared_finish_unreported` finding means the look pass left no evidence.

    The report path comes out of the gate's own finding, which prints it absolute when the
    gate ran on an absolute episode path — but a relative path is resolved against the repo
    root here, never against wherever this process happens to stand, so a relative report
    cannot silently re-grade a different episode's master. And the fix is verified, not
    claimed: the re-run only counts if the report it wrote records the digest of the graded
    file now on disk.
    """
    import hashlib

    m = re.search(r"(?s)shared_finish_unreported.*?(\S+look-pass\.json)", out)
    if not m:
        return None
    report = Path(m.group(1))
    if not report.is_absolute():
        report = ROOT / report
    episode = report.parent.parent  # .../episode/qc/look-pass.json -> episode
    graded = episode / "video-graded.mp4"
    if not graded.exists():
        return None
    import look_pass
    src = episode / "video-only.mp4"
    if not src.exists():
        return None
    look_pass.apply(src, graded)
    if not report.is_file():
        return None
    recorded = json.loads(report.read_text(encoding="utf-8")).get("graded_sha256")
    digest = hashlib.sha256(graded.read_bytes()).hexdigest()
    if recorded != digest:
        return None
    return f"re-ran the finishing pass and wrote its report at {report}"


FIX_CATALOG = [
    Fix("finishing-unreported",
        r"shared_finish_unreported|no finishing-pass report"),
]

# Errors no data fix can clear - the run records them and hands them to a human/agent.
AGENT_ONLY = [
    ("missing-archive-media", r"not on disk at|has no record in|holds no clip for it", PLACEHOLDER_RULE),
    ("corrupt-archive-media", r"moov atom not found|Invalid data found when processing input",
     "an archive file cannot be read; fetch it again (" + PLACEHOLDER_RULE + ")"),
    ("beat-script-source-bug", r"KeyError: .*bpy_prop_collection", "a beat script uses a Blender material input name that no longer exists - needs a source edit"),
    ("missing-tools-module", r"ModuleNotFoundError: No module named '(\w+)'", "a tools/ module failed to import - a sys.path/source issue, not a data one"),
]


# ---------------------------------------------------------------------- running

def run_stage(stage: str, episode: str, py: str) -> tuple[int, str]:
    """Run one rollout stage and return (exit_code, combined_output)."""
    proc = subprocess.run([py, str(HERE / "rollout_render.py"), "--episode", episode, stage],
                          cwd=ROOT, capture_output=True, text=True,
                          stdin=subprocess.DEVNULL, timeout=6 * 3600)
    return proc.returncode, (proc.stdout or "") + "\n" + (proc.stderr or "")


@dataclass
class StageResult:
    stage: str
    ok: bool
    fixes_applied: list = field(default_factory=list)
    findings: list = field(default_factory=list)


def drive_stage(stage: str, episode: str, py: str, max_retries: int = 3) -> StageResult:
    """Run a stage, apply matching catalog fixes, and retry until clean or stuck."""
    result = StageResult(stage, False)
    for attempt in range(max_retries + 1):
        code, out = run_stage(stage, episode, py)
        if code == 0 and not any(f.detect(out) for f in FIX_CATALOG):
            result.ok = True
            return result

        # Apply every catalog fix whose signature this output actually shows.
        acted = False
        for fix in FIX_CATALOG:
            if fix.detect(out):
                note = _CATALOG_FIXERS[fix.name](out)
                if note:
                    result.fixes_applied.append(f"[{fix.name}] {note}")
                    acted = True

        # Anything only a source edit / a human can clear - record, do not retry.
        for name, pattern, desc in AGENT_ONLY:
            if re.search(pattern, out, re.I | re.S):
                result.findings.append(f"[{name}] {desc}")

        if not acted:
            if not result.findings:
                result.findings.append(f"[unclassified] exit {code}; tail:\n{out.strip()[-800:]}")
            break  # retrying a stage no fix clears just repeats the same failure
    return result


# Bind the concrete fixers by catalog name (keeps the data table clean).
_CATALOG_FIXERS = {
    "finishing-unreported": _rerun_finishing_pass,
}


# ---------------------------------------------------------------------- notify

def notify_windows(title: str, body: str) -> None:
    """A system-tray balloon tip: visible, non-blocking, no admin, never fatal."""
    ps = (
        "Add-Type -AssemblyName System.Windows.Forms;"
        "$n = New-Object System.Windows.Forms.NotifyIcon;"
        f"$n.Text = {json.dumps(title)}; "
        f"$n.BalloonTipTitle = {json.dumps(title)}; "
        f"$n.BalloonTipText = {json.dumps(body)}; "
        "$n.Visible = $true; $n.ShowBalloonTip(15000);"
        "Start-Sleep -Seconds 16; $n.Dispose()"
    )
    for launcher in ("powershell.exe", "pwsh"):
        exe = shutil.which(launcher)
        if not exe:
            continue
        try:
            subprocess.run([exe, "-NoProfile", "-Command", ps],
                           capture_output=True, text=True, timeout=25)
            return
        except Exception:
            continue


def write_report(episode: Path, results: list[StageResult]) -> Path:
    qc = episode / "qc"
    qc.mkdir(parents=True, exist_ok=True)
    report = qc / "supervisor-report.md"
    lines = ["# Pipeline supervisor report", ""]
    any_bad = False
    for r in results:
        mark = "OK" if r.ok else "NEEDS ATTENTION"
        lines.append(f"## {r.stage} — {mark}")
        for f in r.fixes_applied:
            lines.append(f"- auto-fixed: {f}")
        for f in r.findings:
            lines.append(f"- finding: {f}")
        if not r.ok:
            any_bad = True
        lines.append("")
    report.write_text("\n".join(lines), encoding="utf-8")
    (qc / "supervisor-report.json").write_text(json.dumps(
        [{"stage": r.stage, "ok": r.ok, "fixes": r.fixes_applied, "findings": r.findings}
         for r in results], indent=2), encoding="utf-8")
    return report


def main():
    ap = argparse.ArgumentParser(description="Drive the pipeline stages, auto-fix, notify once.")
    ap.add_argument("--episode", required=True, help="episode slug under work/")
    ap.add_argument("stages", nargs="*", default=["ingest", "render", "assemble", "gate"],
                   help="stages to drive (default: the full build)")
    ap.add_argument("--python", default=sys.executable)
    args = ap.parse_args()

    episode = resolve(ROOT, args.episode)
    print(f"supervising {args.stages} for {episode.name}", flush=True)
    results = [drive_stage(s, args.episode, args.python) for s in args.stages]

    report = write_report(episode, results)
    bad = [r for r in results if not r.ok]
    if not bad:
        notify_windows("Pipeline", f"{episode.name}: all {len(results)} stages clean, master ready.")
        print(f"ALL CLEAR — {report}")
        return 0
    summary = "; ".join(f"{r.stage}: {len(r.findings)} finding(s)" for r in bad)
    notify_windows("Pipeline needs attention", f"{episode.name} — {summary}")
    print(f"DONE WITH FINDINGS — {summary}\nreport: {report}")
    return 1


if __name__ == "__main__":
    sys.exit(main())
