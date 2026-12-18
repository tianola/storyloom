"""Config-driven modes. One core, two modes (short / long), numbers in config.json.

The accent is cross-checked against workflow/style.json (the Blender house
contract) when that file is present: two sources stating two accents is the
exact drift the round-2 palette reconciliation had to fix, so it is an error.
"""
from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CONFIG_PATH = Path(__file__).with_name("config.json")


def load_config(path=None) -> dict:
    return json.loads(Path(path or CONFIG_PATH).read_text(encoding="utf-8"))


@dataclass(frozen=True)
class Mode:
    name: str
    raw: dict
    config: dict

    @property
    def canvas(self) -> tuple[int, int]:
        w, h = self.raw["canvas"]
        return int(w), int(h)

    @property
    def fps(self) -> int:
        return int(self.raw["fps"])

    @property
    def hook(self) -> dict:
        return self.raw["hook"]

    @property
    def rhythm(self) -> dict:
        return self.raw["rhythm"]

    @property
    def moves(self) -> dict:
        return self.config["moves"]

    @property
    def sound(self) -> dict:
        return self.config["sound"]

    @property
    def palette(self) -> dict:
        return self.config["palette"]

    @property
    def qc(self) -> dict:
        return self.config["qc"]


def mode(name: str, config: dict | None = None) -> Mode:
    cfg = config or load_config()
    if name not in cfg["modes"]:
        raise ValueError(f"unknown mode {name!r}; expected {sorted(cfg['modes'])}")
    return Mode(name=name, raw=cfg["modes"][name], config=cfg)


def validate_config(config: dict | None = None, root: Path = ROOT) -> list[str]:
    """Return problems; empty means the config is internally consistent."""
    cfg = config or load_config()
    problems = []
    for name in ("short", "long"):
        if name not in cfg.get("modes", {}):
            problems.append(f"mode {name} missing")
    accent = cfg.get("palette", {}).get("accent_hidden_layer", "").lower()
    if accent != "#d9822b":
        problems.append(f"hidden-layer accent must stay canonical #d9822b, got {accent!r}")
    style = Path(root) / "workflow" / "style.json"
    if style.is_file():
        try:
            house = json.loads(style.read_text(encoding="utf-8"))
            house_accent = str(house.get("palette", {}).get("accent", {}).get("hex", "")).lower()
            if house_accent and house_accent != accent:
                problems.append(
                    f"accent drift: storyloom {accent} vs workflow/style.json {house_accent}")
        except (ValueError, OSError) as exc:
            problems.append(f"workflow/style.json unreadable: {exc}")
    short, long = cfg["modes"]["short"], cfg["modes"]["long"]
    if short["canvas"][0] >= short["canvas"][1]:
        problems.append("short canvas must be vertical")
    if long["canvas"][0] <= long["canvas"][1]:
        problems.append("long canvas must be horizontal")
    if short["wpm"][0] <= long["wpm"][1]:
        problems.append("short wpm must sit above long wpm (210-230 vs ~165 measured)")
    if cfg["sound"]["true_peak_max_dbtp"] > -1.0:
        problems.append("true peak ceiling must stay at or below -1 dBTP")
    return problems
