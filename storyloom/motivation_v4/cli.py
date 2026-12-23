"""CLI: validate a motivation manifest file.

Usage:
    python -m storyloom.motivation_v4.cli MANIFEST.json [--json]

Exit codes: 0 = PASS, 1 = gate FAIL, 2 = unreadable/invalid JSON file.
A gate FAIL is a production stop, not a warning: wire this into the
pipeline so a non-zero exit blocks render/publish exactly like the v3
QC gates do.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from .validator import validate_manifest


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="storyloom.motivation_v4", description="Validate a Storyloom v4 motivation manifest")
    parser.add_argument("manifest", help="path to manifest JSON")
    parser.add_argument("--json", action="store_true",
                        help="emit the machine-readable report")
    args = parser.parse_args(argv)

    try:
        manifest = json.loads(Path(args.manifest).read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        print(f"ERROR: cannot read manifest {args.manifest!r}: {exc}",
              file=sys.stderr)
        return 2

    result = validate_manifest(manifest)
    if args.json:
        print(json.dumps(result.to_dict(), indent=2, ensure_ascii=False))
    else:
        print(result.format_text())
    return 0 if result.passed else 1


if __name__ == "__main__":
    raise SystemExit(main())
