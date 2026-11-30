#!/usr/bin/env python3
"""Smoke test for the technical-diagram beats (circuit, chart, flow).

Copies templates/video + the example circuit into a temp project and renders
templates/video/preview.py at low quality with one beat of every kind:
a circuit with pulses and lit loads, a curve chart with a marker, a live PWM
chart, a bounded queue, a flow, and a second flow beat that restyles the
first in place. Then checks that every beat put real content on screen.

    python templates/diagram_smoke_test.py --venv /path/to/.venv [--keep]
"""

from __future__ import annotations

import argparse
import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

TPL = Path(__file__).resolve().parent

FLOW = {"heading": "A small workflow", "nodes": [
    {"id": "a", "label": "Request", "col": 0, "row": 0, "kind": "pill"},
    {"id": "b", "label": "Validate", "col": 1, "row": 0, "kind": "diamond"},
    {"id": "c", "label": "Queue", "col": 2, "row": 0, "sub": "bounded", "accent": True},
    {"id": "d", "label": "Rejected", "col": 1, "row": 1, "sig": "power"}],
    "edges": [["a", "b"], ["b", "c", "ok"], ["b", "d", "no"]]}

BEATS = [
    {"type": "circuit", "circuit": "example_pwm_stage", "heading": "A PWM output stage",
     "duration": 4, "pulse": ["ch0", "v0"], "on": {"s0": 0.9, "s1": "breathe"},
     "caption": "Example circuit"},
    {"type": "chart", "kind": "curve", "heading": "A curve with a marker", "duration": 4,
     "x_label": "input", "y_label": "output",
     "series": [{"fn": "linear", "dashed": True, "color": "gnd"}, {"fn": "cie", "color": "pwm"}],
     "markers": [{"x": 70, "y": 40.75, "label": "70 → 40.8"}]},
    {"type": "chart", "kind": "pwm", "heading": "Live PWM", "duration": 4, "duties": [0.2, 0.8]},
    {"type": "chart", "kind": "queue", "heading": "A bounded queue", "duration": 3, "fill": "full"},
    {"type": "flow", "flow": "small", "duration": 3, **FLOW},
    {"type": "flow", "flow": "small", "duration": 3, "active": ["b", "d"], "route": ["b>d"], **FLOW},
]


def luma(video: Path, t: float) -> float:
    r = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{t:.2f}", "-i", str(video), "-frames:v",
                        "1", "-vf", "signalstats,metadata=print:key=lavfi.signalstats.YAVG"
                        ":file=/dev/stdout", "-f", "null", "-"], capture_output=True, text=True)
    v = [float(l.split("=")[1]) for l in r.stdout.splitlines() if "YAVG" in l]
    return v[0] if v else -1


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--venv", required=True)
    p.add_argument("--keep", action="store_true")
    a = p.parse_args()
    root = Path(tempfile.mkdtemp(prefix="diagram-smoke-"))
    shutil.copytree(TPL / "video", root / "video")
    shutil.copytree(TPL / "circuits", root / "circuits")
    (root / "video" / "segments.py").write_text("ORDER = []\nSEGMENTS = {}\n")
    (root / ".venv").symlink_to(Path(a.venv).resolve())
    spec = root / "beats.json"
    spec.write_text(json.dumps({"title": "Diagram smoke test", "number": 1, "beats": BEATS}))
    r = subprocess.run([str(root / ".venv" / "bin" / "manim"), "render", "-ql", "--disable_caching",
                        "--media_dir", str(root / "media"), "-v", "ERROR", "video/preview.py",
                        "Preview"], cwd=root, env={**__import__("os").environ,
                                                   "PREVIEW": str(spec)},
                       capture_output=True, text=True)
    out = next((root / "media").rglob("Preview.mp4"), None)
    ok = r.returncode == 0 and out is not None
    checks = {"preview rendered": ok}
    if ok:
        t = 0.0
        for b in BEATS:
            mid = t + b["duration"] * 0.7
            checks[f"{b['type']} {b.get('kind', b.get('circuit', b.get('flow', '')))} "
                   f"@{mid:.1f}s has content"] = luma(out, mid) > 14
            t += b["duration"]
    else:
        sys.stderr.write(r.stderr[-3000:])
    for k, v in checks.items():
        print(f"{'PASS' if v else 'FAIL'}  {k}")
    good = all(checks.values())
    if a.keep or not good:
        print(f"project kept at {root}")
    else:
        shutil.rmtree(root, ignore_errors=True)
    sys.exit(0 if good else 1)


if __name__ == "__main__":
    main()
