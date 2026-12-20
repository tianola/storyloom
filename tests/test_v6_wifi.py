"""Storyloom v6 Wi-Fi gates: framing, signal, gait/contacts.
Pure Python (no bpy); Blender probes are separate scripts."""
import json, math, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] /
                       "work/shorts-v6"))
import v6_core as core
import gates_v6


def test_storyboard_23_contiguous_5_cuts():
    assert gates_v6.validate_storyboard() == []
    assert len(core.SHOTS) == 23
    assert len(core.hard_cuts()) == 5
    total = sum(core.frame_range(s)[1] - core.frame_range(s)[0] + 1
                for s in core.SHOTS)
    assert abs(total - int(core.DUR * core.FPS)) <= 23


def test_framing_gate_passes_probe_and_rejects_missing():
    probe = Path(__file__).resolve().parents[1] / \
        "work/shorts-v6/framing-probe.json"
    rows = json.loads(probe.read_text("utf-8"))
    assert gates_v6.validate_framing_measurements(rows) == []
    assert gates_v6.validate_framing_measurements([])  # missing = fail
    bad = [dict(r) for r in rows]
    bad[0]["cy"] = 0.65  # v5-style low subject
    assert gates_v6.validate_framing_measurements(bad)
    flat = [dict(r, size_frac=0.62) for r in rows]  # no scale ladder
    assert any("scale ratio" in f
               for f in gates_v6.validate_framing_measurements(flat))


def test_signal_gate_bands():
    rows = [{"shot": s[0], "share": 0.04, "paths": 1,
             "core_px_1080": 6, "circular": False} for s in core.SHOTS]
    assert gates_v6.validate_signal_measurements(rows) == []
    rows[0]["circular"] = True
    assert gates_v6.validate_signal_measurements(rows)
    rows[0]["circular"] = False
    rows[0]["share"] = 0.008  # v5 invisible signal
    assert gates_v6.validate_signal_measurements(rows)


def test_gait_constants_and_slide():
    assert gates_v6.validate_gait() == []
    assert 1.70 <= core.HEIGHT_M <= 1.85
    assert 100 <= core.CADENCE_SPM <= 120
    assert core.foot_plant_slide_m(core.ROOT_SPEED) <= 0.008
    # v5 skating speed must fail the same formula
    assert core.foot_plant_slide_m(0.31) > 0.008


def test_ik_foot_target_stance_constant_speed():
    # stance foot moves backward at exactly root speed (local units)
    for side in "LR":
        pts = []
        for i in range(41):
            ph = i / 40
            u = (ph + core.FOOT_PHASE_OFFSET +
                 (0 if side == "L" else 0.5)) % 1.0
            if 0.05 < u < core.STANCE_FRAC - 0.05:
                pts.append((ph, core.foot_target(ph, side)))
        for (p0, a), (p1, b) in zip(pts, pts[1:]):
            if p1 - p0 > 0.03:
                continue
            v = abs(b[1] - a[1]) / ((p1 - p0) * core.WALK_CYCLE_S)
            assert abs(v - core.ROOT_SPEED / core.RIG_SCALE) < 0.02
            assert a[2] == 0.0  # planted: no lift in stance
    # swing clearance in research band
    lifts = [core.foot_target(i / 100, "L")[2] for i in range(100)]
    assert 0.01 <= max(lifts) <= 0.08


def test_walk_continuity_no_teleport():
    for seg in core.WALK_SEGMENTS:
        name, t0, t1, x0, direction = seg
        dist = abs(core.walk_end_x(seg) - x0)
        assert abs(dist - core.ROOT_SPEED * (t1 - t0)) < 0.02
        assert abs(core.walk_x(seg, t0) - x0) < 1e-6


def test_signal_model_attenuation_and_csi():
    assert gates_v6.validate_signal_model() == []
    rays = core.ray_paths((-1.45, 0.62, 2.42), (1.98, 0.95, 1.95),
                          (0.45, 0.95, 0.9), {"walls": (0.3, 2.6, 1.5),
                          "furniture": (2.15, 1.8, 0.8),
                          "floors": (0.3, 0.9, 0.0)})
    amps = [r["amplitude"] for r in rays]
    assert all(0 < a <= 1.0 for a in amps)
    still_a = core.csi_bars(rays, breath=0.0, walk_amp=0.0, t=10.0)
    still_b = core.csi_bars(rays, breath=0.0, walk_amp=0.0, t=10.5)
    assert still_a == still_b or max(
        abs(a - b) for a, b in zip(still_a, still_b)) < 0.05


def test_breath_csi_correlation():
    rays = core.ray_paths((-1.45, 0.62, 2.42), (1.98, 0.95, 1.95),
                          (0.45, 0.95, 0.9), {"walls": (0.3, 2.6, 1.5),
                          "furniture": (2.15, 1.8, 0.8),
                          "floors": (0.3, 0.9, 0.0)})
    breaths, levels = [], []
    for i in range(120):
        t = i * 0.25
        b = core.breath_curve(t)
        breaths.append(b)
        levels.append(sum(core.csi_bars(rays, breath=b, walk_amp=0.0, t=t)))
    ma = sum(breaths) / len(breaths)
    mb = sum(levels) / len(levels)
    corr = (sum((a - ma) * (b - mb) for a, b in zip(breaths, levels)) /
            math.sqrt(sum((a - ma) ** 2 for a in breaths) *
                      sum((b - mb) ** 2 for b in levels)))
    assert abs(corr) >= 0.85


def test_validate_all_passes_with_probe():
    probe = Path(__file__).resolve().parents[1] / \
        "work/shorts-v6/framing-probe.json"
    rows = json.loads(probe.read_text("utf-8"))
    result = gates_v6.validate_all(framing_rows=rows)
    assert result["passed"], result["failures"]
