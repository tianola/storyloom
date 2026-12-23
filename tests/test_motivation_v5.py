"""v5 motivation gate tests: manifest passes, v3/v4 fixtures fail."""
import json
from pathlib import Path

from storyloom.motivation_v5 import (validate_manifest, fixture_random,
                                     fixture_pastel, validate_measurements)

MANIFEST = Path(__file__).resolve().parents[1] / "work/shorts-v5/motivation-manifest.json"


def test_v5_manifest_passes():
    manifest = json.loads(MANIFEST.read_text("utf-8"))
    result = validate_manifest(manifest)
    assert result["passed"], result["failures"]
    assert result["counts"]["sfx"] == 14
    assert result["counts"]["music"] == 6
    assert result["counts"]["cut"] <= 6


def test_fixture_random_fails():
    result = validate_manifest(fixture_random())
    assert not result["passed"]
    assert any("ui_tick" in f or "gap" in f for f in result["failures"])


def test_fixture_pastel_fails():
    failures = validate_measurements(fixture_pastel())
    assert failures
    assert any("corr" in f for f in failures)
    assert any("REA" in f for f in failures)
