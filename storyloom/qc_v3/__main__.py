"""CLI v3 final profile — όλα hard gates, κανένα warning.

  python -m storyloom.qc_v3 check <manifest.json> [--template templates/short.json] [--json]
  python -m storyloom.qc_v3 registry [--json]
  python -m storyloom.qc_v3 measure <master.mp4>        # τοπικές μετρήσεις (ffmpeg+numpy)

Exit codes: 0 = PASS · 1 = FAIL (το QC έκοψε) · 2 = σφάλμα schema/χρήσης.
Χωρίς --template διαλέγεται templates/<format>.json από το manifest.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from .engine import SchemaError, evaluate, format_report_el, load_json
from .gates import GATES

ROOT = Path(__file__).resolve().parent  # v3 integration: templates/ inside qc_v3


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="qc", description="Storyloom v3 QC gates (final, hard)")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_check = sub.add_parser("check", help="αξιολόγηση manifest μετρήσεων")
    p_check.add_argument("manifest")
    p_check.add_argument("--template", default=None)
    p_check.add_argument("--json", action="store_true", dest="as_json")

    p_reg = sub.add_parser("registry", help="gate registry με πηγές ορίων")
    p_reg.add_argument("--json", action="store_true", dest="as_json")

    p_meas = sub.add_parser("measure", help="τοπική μέτρηση master αρχείου")
    p_meas.add_argument("master")

    args = parser.parse_args(argv)
    try:
        if args.cmd == "registry":
            if args.as_json:
                rows = [{**g.__dict__, "formats": list(g.formats)} for g in GATES]
                print(json.dumps(rows, ensure_ascii=False, indent=2))
            else:
                for g in GATES:
                    print(f"{g.id:<34} {g.category:<10} {'/'.join(g.formats):<11} "
                          f"[{g.source_type}] {g.source}")
            return 0
        if args.cmd == "measure":
            from .measure import measure
            print(json.dumps(measure(args.master), ensure_ascii=False, indent=2))
            return 0
        manifest = load_json(args.manifest)
        template_path = args.template or ROOT / "templates" / f"{manifest.get('format')}.json"
        report = evaluate(manifest, load_json(template_path))
    except (SchemaError, OSError, json.JSONDecodeError) as exc:
        print(f"ΣΦΑΛΜΑ: {exc}", file=sys.stderr)
        return 2
    print(json.dumps(report, ensure_ascii=False, indent=2) if args.as_json
          else format_report_el(report))
    return 1 if report["verdict"] == "FAIL" else 0


if __name__ == "__main__":
    raise SystemExit(main())
