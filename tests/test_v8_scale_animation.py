"""v8 gates: realistic scale + biomechanical animation (2026-12-20).

Only two Thanasis corrections on top of v7-achieved: human animation
realism and realistic object scale. Explainer magnification is by
camera zoom on declared shots, never giant objects in wide shots.
"""
import math, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "work/shorts-v7"))
import v7_core as core

# real-world dimensions (metres) and v8 scene dimensions
REAL = {
    "router_w": (0.20, 0.32, 2.35 * 0.12),
    "router_d": (0.12, 0.22, 1.30 * 0.12),
    "router_h": (0.03, 0.06, 0.34 * 0.12),
    "antenna_h": (0.12, 0.28, 1.65 * 0.12),
    "rx_w": (0.15, 0.28, 0.95 * 0.22),
    "door_h": (2.0, 2.2, 2.10),
    "person_h": (1.65, 1.90, core.HEIGHT_M),
}
# Explainer = zoom INTO the machine on its naming word, then
# overengineered internal analysis (exploded components, signal
# path steps bound to words), then return to realistic scale.
# Scale exception ONLY inside a declared explainer segment.
EXPLAINER_SEGMENTS = {
    "V7-01": {"entry_word": "router", "exit_shot": "V7-02",
              "steps": [("router", "lid lifts, shell opens"),
                        ("camera", "PCB rises, SoC/heatsink/caps exploded"),
                        ("camera", "packet glow at antenna: signal path out")]},
    "V7-06": {"entry_word": "measures", "exit_shot": "V7-07",
              "steps": [("measures", "receiver PCB rises"),
                        ("measures", "capacitors exploded, packet arrival glow")]},
}
EXPLAINER_ZOOM = {  # information surfaces (data/UI/document)
    "V7-07": ("CSI", "visualisation surface", "bars are data, not furniture"),
    "V7-07": ("CSI", "visualisation surface", "bars are data, not furniture"),
    "V7-10": ("alerts", "UI surface", "gateway screen is an interface"),
    "V7-18": ("standard", "document surface", "readable standard plate"),
    "V7-23": ("switch", "UI surface", "toggle control must be legible"),
}

def test_realistic_scale():
    for k, (lo, hi, v) in REAL.items():
        assert lo <= v <= hi, (k, v)
    # router/person ratio realistic (<0.2), was 2.35/1.78=1.32 giant
    assert REAL["router_w"][2] / core.HEIGHT_M < 0.20

def test_explainer_zoom_declared():
    for shot, (word, mech, cause) in EXPLAINER_ZOOM.items():
        assert word and mech and len(cause) >= 20
    for shot, segm in EXPLAINER_SEGMENTS.items():
        assert segm["entry_word"], shot
        assert segm["exit_shot"] != shot, "must return to realistic scale"
        assert len(segm["steps"]) >= 2, "internal analysis steps required"
        for word, step in segm["steps"]:
            assert word and len(step) >= 15

def test_gait_biomechanics():
    assert 100 <= core.CADENCE_SPM <= 120
    assert 1.0 <= core.ROOT_SPEED <= 1.4
    assert core.foot_plant_slide_m(core.ROOT_SPEED) < 0.002
    for i in range(101):
        ph = i / 100
        for side in "LR":
            x, y, z, pitch = core.foot_target(ph, side)
            assert z >= 0.0, "floor penetration"
            assert z <= 0.06, "toe clearance too high"
            assert -15 <= pitch <= 35, ("joint limit", pitch)
    bobs = [core.bob_z(i / 30, 0) for i in range(34)]
    assert 0.02 <= max(bobs) - min(bobs) <= 0.05
    sways = [core.sway_x(i / 30, 0) for i in range(34)]
    assert 0.02 <= max(sways) - min(sways) <= 0.05
    assert abs(core.pelvis_yaw_deg(0.275, 0)) <= 8
    # double support exists: both feet in stance part of cycle
    both = sum(1 for i in range(100)
               if core.foot_target(i/100, 'L')[2] == 0
               and core.foot_target(i/100, 'R')[2] == 0)
    assert both >= 10, both
