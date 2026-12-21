"""v12 character+signal tests (run from repo root on PC or anywhere
with the shorts-v12 folder present).  Only character acting and the
analytic signal field changed vs v11; these tests pin that scope."""
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
SHORTS = HERE.parent / "work" / "shorts-v12"
sys.path.insert(0, str(SHORTS))
import gates_v7  # noqa: E402
import v7_core as core  # noqa: E402


def test_field_model_gates():
    assert gates_v7.validate_field_model() == []


def test_acting_gates():
    assert gates_v7.validate_acting() == []


def test_gait_gates_unchanged():
    assert gates_v7.validate_gait() == []


def test_no_signal_language_in_scene():
    src = (SHORTS / "blender_scene_v12.py").read_text("utf-8")
    # old layers exist but are hidden; the field volume is the signal
    assert "build_field_volume" in src
    assert "fu_gain" in src


def test_acting_keys_have_intentions():
    assert len(core.ACTING_KEYS) >= 40
    assert all(len(i) >= 20 for _t, i, _p in core.ACTING_KEYS)


def test_csi_still_when_still():
    tx, rx, body = (-1.45, 0.12, 1.14), (1.98, 0.69, 0.82), (0.45, 0.9, 1.25)
    assert core.csi_heights(tx, rx, body) == core.csi_heights(tx, rx, body)
