"""Storyloom v3 QC engine — καθαρή stdlib, ΟΛΑ hard gates, κανένα warning.

Είσοδος: manifest μετρήσεων (declared audit + qc.measure + asr_gate + word
marks) + template short|long. Έξοδος: report ανά gate, verdict PASS|FAIL.
«Δεν μετρήθηκε» = FAIL (MISSING_MEASUREMENT). Ίδιος κώδικας short/long·
διαφέρουν μόνο τα νούμερα στο template.
"""
from __future__ import annotations

import json
from pathlib import Path

from .gates import GATES, Gate

SCHEMA_VERSION = 3
PROFILE = "final"


class SchemaError(ValueError):
    pass


def load_json(path: str | Path) -> dict:
    with open(path, encoding="utf-8") as fh:
        data = json.load(fh)
    if not isinstance(data, dict):
        raise SchemaError(f"{path}: αναμενόταν JSON object")
    return data


def validate_template(tpl: dict) -> list[str]:
    problems: list[str] = []
    fmt = tpl.get("format")
    if fmt not in ("short", "long"):
        return [f"template.format={fmt!r}, αναμενόταν short|long"]
    if tpl.get("profile") != PROFILE:
        problems.append(f"template.profile={tpl.get('profile')!r}, αναμενόταν {PROFILE!r}")
    thresholds = tpl.get("thresholds")
    if not isinstance(thresholds, dict):
        return problems + ["template.thresholds λείπει ή δεν είναι object"]
    needed = {g.threshold_key for g in GATES if fmt in g.formats}
    for key in sorted(needed - thresholds.keys()):
        problems.append(f"λείπει threshold {key!r} για format {fmt}")
    for key in sorted(thresholds.keys() - needed):
        problems.append(f"ορφανό threshold {key!r} (κανένα gate δεν το διαβάζει)")
    for gate in GATES:
        if fmt not in gate.formats or gate.threshold_key not in thresholds:
            continue
        v = thresholds[gate.threshold_key]
        if gate.kind == "range" and not (
                isinstance(v, list) and len(v) == 2 and v[0] <= v[1]):
            problems.append(f"threshold {gate.threshold_key!r}: αναμενόταν [min,max]")
        if gate.kind == "max_abs_deviation_from" and not (
                isinstance(v, dict) and "target" in v and "tolerance" in v):
            problems.append(f"threshold {gate.threshold_key!r}: αναμενόταν {{target,tolerance}}")
    return problems


def validate_manifest(manifest: dict) -> list[str]:
    problems: list[str] = []
    if manifest.get("schema_version") != SCHEMA_VERSION:
        problems.append(f"schema_version={manifest.get('schema_version')!r}, "
                        f"αναμενόταν {SCHEMA_VERSION}")
    if manifest.get("format") not in ("short", "long"):
        problems.append(f"format={manifest.get('format')!r}, αναμενόταν short|long")
    dur = manifest.get("duration_s")
    if not isinstance(dur, (int, float)) or isinstance(dur, bool) or dur <= 0:
        problems.append("duration_s πρέπει να είναι θετικός αριθμός")
    if not isinstance(manifest.get("metrics"), dict):
        problems.append("metrics λείπει ή δεν είναι object")
    return problems


def _lookup(metrics: dict, dotted: str):
    node = metrics
    for part in dotted.split("."):
        if not isinstance(node, dict) or part not in node:
            return None
        node = node[part]
    return node


# raw count -> per-min metric (ίδια κατηγορία), ώστε ο μετρητής να μη διπλοϋπολογίζει
_DERIVED = (
    ("motion", "scenes_count", "scenes_per_min"),
    ("motion", "cuts_count", "cuts_per_min"),
    ("motion", "events_count", "events_per_min"),
    ("motion", "camera_moves_count", "camera_moves_per_min"),
    ("sound", "sfx_onsets_count", "sfx_onsets_per_min"),
    ("labels", "labels_count", "labels_per_min"),
)


def _derive(manifest: dict) -> dict:
    metrics = json.loads(json.dumps(manifest["metrics"]))
    minutes = manifest["duration_s"] / 60.0
    for section, count_key, per_min_key in _DERIVED:
        node = metrics.setdefault(section, {})
        if per_min_key not in node and isinstance(node.get(count_key), (int, float)):
            node[per_min_key] = node[count_key] / minutes
    return metrics


def _passes(kind: str, value: float, bound) -> bool:
    if kind == "min":
        return value >= bound
    if kind == "max":
        return value <= bound
    if kind == "max_exclusive":
        return value < bound
    if kind == "range":
        return bound[0] <= value <= bound[1]
    if kind == "max_abs_deviation_from":
        return abs(value - bound["target"]) <= bound["tolerance"]
    raise SchemaError(f"άγνωστο gate kind {kind!r}")


def _bound_text(gate: Gate, bound) -> str:
    if gate.kind == "min":
        return f"≥ {bound} {gate.unit}"
    if gate.kind == "max":
        return f"≤ {bound} {gate.unit}"
    if gate.kind == "max_exclusive":
        return f"< {bound} {gate.unit}"
    if gate.kind == "range":
        return f"{bound[0]}–{bound[1]} {gate.unit}"
    return f"{bound['target']} ±{bound['tolerance']} {gate.unit}"


def evaluate(manifest: dict, template: dict) -> dict:
    problems = validate_manifest(manifest) + validate_template(template)
    if problems:
        raise SchemaError("; ".join(problems))
    if manifest["format"] != template["format"]:
        raise SchemaError(f"manifest format={manifest['format']} ≠ "
                          f"template format={template['format']}")
    metrics = _derive(manifest)
    results = []
    for gate in GATES:
        if manifest["format"] not in gate.formats:
            continue
        bound = template["thresholds"][gate.threshold_key]
        value = _lookup(metrics, gate.metric)
        base = {"gate": gate.id, "category": gate.category, "metric": gate.metric,
                "unit": gate.unit, "threshold": _bound_text(gate, bound),
                "source": gate.source, "source_type": gate.source_type}
        if value is None or not isinstance(value, (int, float)) or isinstance(value, bool):
            results.append({**base, "status": "FAIL", "value": None,
                            "code": "MISSING_MEASUREMENT",
                            "message_el": "Δεν μετρήθηκε — κόβεται, δεν θεωρείται PASS.",
                            "fix_el": gate.fix_el})
        elif not _passes(gate.kind, float(value), bound):
            results.append({**base, "status": "FAIL", "value": float(value),
                            "code": "OUT_OF_THRESHOLD",
                            "message_el": gate.rationale_el, "fix_el": gate.fix_el})
        else:
            results.append({**base, "status": "PASS", "value": float(value),
                            "code": "OK", "message_el": gate.rationale_el,
                            "fix_el": gate.fix_el})
    fails = [r for r in results if r["status"] == "FAIL"]
    return {
        "episode_id": manifest.get("episode_id"),
        "format": manifest["format"],
        "duration_s": manifest["duration_s"],
        "profile": PROFILE,
        "verdict": "FAIL" if fails else "PASS",
        "counts": {"pass": len(results) - len(fails), "fail": len(fails),
                   "total": len(results)},
        "failed_gates": [r["gate"] for r in fails],
        "results": results,
    }


def format_report_el(report: dict) -> str:
    lines = [
        f"Storyloom v3 QC (final, όλα hard) — {report['episode_id']} "
        f"({report['format']}, {report['duration_s']}s)",
        f"Verdict: {report['verdict']}  (pass {report['counts']['pass']}, "
        f"fail {report['counts']['fail']} / {report['counts']['total']})",
        "",
    ]
    for r in report["results"]:
        value = "—" if r["value"] is None else f"{r['value']:g}"
        lines.append(f"[{r['status']:<4}] {r['gate']:<34} {value:>8} "
                     f"{r['unit']:<16} όριο {r['threshold']}")
        if r["status"] != "PASS":
            lines.append(f"       {r['message_el']}")
            lines.append(f"       Διόρθωση: {r['fix_el']}")
            lines.append(f"       Πηγή: [{r['source_type']}] {r['source']}")
    return "\n".join(lines)
